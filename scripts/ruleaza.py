"""Rularea pe etape si sesiuni, cu reluare automata (PROTOCOL 4). Singurul punct de pornire al rularilor (L17).

python scripts/ruleaza.py --faza pilot --etapa executor --model 4B    # LM Studio, modelul 4B incarcat
python scripts/ruleaza.py --faza pilot --etapa executor --model 9B    # LM Studio, modelul 9B incarcat
python scripts/ruleaza.py --faza pilot --etapa curator                # API: Sonnet alege pasii (ApS)
python scripts/ruleaza.py --faza pilot --etapa consilier              # API: toate conditiile, Sonnet si Opus

Ordinea etapelor e fixa: executorii (in orice ordine), curatorul, apoi consilierul. Etapa consilier porneste doar
cand executorii si curatorul sunt incheiati (fiecare rulare valida sau invalida definitiv). O sesiune poate fi
oprita oricand cu Ctrl+C; rularea in curs se reface la sesiunea urmatoare, cu acelasi seed. Rularile invalide se
reiau o data, la finalul etapei (PROTOCOL 4.5). Coduri de iesire: 0 = normal, 1 = integritate, 2 = oprit inainte de
pornire, 3 = oprit din cauza infrastructurii, 4 = oprit la plafonul de cost.
"""
from __future__ import annotations

import argparse
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402
import verifica as V  # noqa: E402

MAX_INVALIDE_CONSECUTIVE = 2
MESAJ_INCALZIRE = [{"role": "user", "content": "Reply only with: OK"}]

# Plafoanele de cost pe faza (USD) si costul maxim pe rulare, pe (consilier, conditie). PROVIZORII la pilot; cele
# finale se fixeaza dupa pilot, din cea mai scumpa rulare observata (L42), inainte de inghetare. PLAFON_FINAL
# devine True la corectura de dupa pilot.
PLAFON_USD = {"pilot": 15.0, "minipilot": 8.0, "principal": 60.0}   # L47: 60 doar pentru principal (exceptie, PROTOCOL 12)
PLAFON_FINAL = True
MARJA_PROIECTIE = 1.5
# Fixate la inghetare (10 dec. 2026): cea mai scumpa rulare valida din pilot si mini-pilot, rotunjita in sus; la A,
# A9, AD si AK, plus costul a 1.800 de tokeni de intrare in plus (limita mesajului creste de la 1.800 la 3.600).
COST_MAX_RULARE = {
    ('S', 'selectie'): 0.0057,
    ('opus', 'A'): 0.0274,
    ('opus', 'C'): 0.0246,
    ('sonnet', 'A'): 0.0113,
    ('sonnet', 'A9'): 0.0114,
    ('sonnet', 'AD'): 0.0074,
    ('sonnet', 'AK'): 0.0082,
    ('sonnet', 'Ap'): 0.0043,
    ('sonnet', 'Ap9'): 0.0039,
    ('sonnet', 'ApF'): 0.0045,
    ('sonnet', 'ApS'): 0.0039,
    ('sonnet', 'B'): 0.0046,
    ('sonnet', 'C'): 0.0061,
    ('sonnet', 'D'): 0.0099,
    ('sonnet', 'E'): 0.0033,
    ('sonnet', 'Z'): 0.0037,
}
COST_MAX_IMPLICIT = 0.01           # nu se foloseste: toate conditiile au valoare proprie

# Mediul declarat de autor la fiecare sesiune locala (PROTOCOL 4.1): (cheie, intrebare, valoarea din protocol).
# Runtime-ul NU se declara: se citeste din `lms runtime ls` si din fiecare raspuns (L32).
MEDIU_PROTOCOL = [
    ("lm_studio", "Versiunea LM Studio", "0.4.30"),
    ("cpu_threads", "CPU Thread Pool Size", "8"),
    ("gpu_offload", "GPU Offload", "0"),
    ("loturi", "Evaluation Batch Size / Physical Batch Size", "512/512"),
    ("concurente", "Max Concurrent Predictions", "1"),
    ("context_setat", "Context Length setat pentru model", str(C.CONTEXT)),
    ("thinking_oprit", "„Enable Thinking” este oprit (da/nu)", "da"),
    ("depasire", "Context Overflow", "Stop at Limit"),
    ("decodare_speculativa", "Decodarea speculativa (Draft Model) este oprita (da/nu)", "da"),
    ("un_singur_model", "Un singur model este incarcat (da/nu)", "da"),
    ("alte_programe", "Celelalte programe mari sunt închise (da/nu)", "da"),
]


def cost_max(consilier: str, conditie: str) -> float:
    return COST_MAX_RULARE.get((consilier, conditie), COST_MAX_IMPLICIT)


# ---------------------------------------------------------------- evaluarea iesirilor executorului

def evalueaza_executor(caz: dict, sarcina: str, rez: dict) -> dict:
    trunchiat = rez.get("finish_reason") == "length" or rez.get("stop_reason") == "max_tokens"
    if sarcina == "mesaj":
        return {**oracol.evalueaza_mesaj(rez["raspuns"], caz), "trunchiat": trunchiat}
    ev = oracol.evalueaza_selectie(rez["raspuns"], caz)
    ev["incadrare_ipoteza"] = oracol.incadrare(ev["ipoteza"], caz) if ev["ipoteza"] else "fara"
    ev["trunchiat"] = trunchiat
    return ev


def sursa_pentru(x: dict | None) -> dict | None:
    """Ce trece de la executor la consilier: mesajul (A) sau pasii si ipoteza (Ap)."""
    if x is None:
        return None
    if x["sarcina"] == "mesaj":
        return {"mesaj": x["rezultat"]["raspuns"]}
    return {"pasi": x["evaluare"]["pasi"], "ipoteza": x["evaluare"]["ipoteza"]}


# ---------------------------------------------------------------- sesiunea

def ruleaza(faza: str, etapa: str, model: str | None, max_rulari: int | None = None, *,
            apel_local: Callable = lmstudio.apel, get_json: Callable = lmstudio.get_json,
            runtime_ls: Callable = lmstudio.lms_runtime_ls, intrare: Callable[[str], str] = input,
            client_api=None) -> int:
    with C.Rezervare(f"rulare {faza} {etapa} {model or ''}") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return _sesiune(faza, etapa, model, max_rulari, apel_local, get_json, runtime_ls, intrare, client_api)


def _verificari_initiale(faza: str, etapa: str) -> list[str]:
    pb = []
    for p in (C.cale_sesiuni(), C.cale_executor(faza), C.cale_consilier(faza), C.cale_apeluri_api()):
        rep = C.repara_ultima_linie(p)
        if rep:
            print("Atentie: " + rep)
    sums = V.verifica_sums()
    if sums:
        if faza == "principal":
            return ["fisierele difera de versiunea inghetata:\n  " + "\n  ".join(sums)]
        print("Atentie: experimentul nu este (inca) inghetat.")
    if faza == "principal":
        pb += V.precondii_principal()
    ok, probleme, _ = V.integritate(faza)
    if not ok:
        pb.append("probleme de integritate inainte de sesiune:\n  " + "\n  ".join(probleme[:20]))
    pb += V.verifica_prefixe(faza)                                # jurnalele incep cu ce s-a inchis (Codex 8)
    st = V.stare_executor(faza)
    if etapa == "curator":                                        # ordinea etapelor (Codex 7)
        neincheiate = [b for b in ("4B", "9B") if not st[b]["incheiat"]]
        if neincheiate:
            pb.append("etapa curator cere executorii locali incheiati; neincheiate: " + ", ".join(neincheiate))
    if etapa == "consilier":
        neincheiate = [b for b, s in st.items() if not s["incheiat"]]
        if neincheiate:
            pb.append("etapa consilier cere executorii si curatorul incheiati; neincheiate: " + ", ".join(neincheiate))
    return pb


def _sesiune(faza, etapa, model, max_rulari, apel_local, get_json, runtime_ls, intrare, client_api) -> int:
    sesiune = datetime.now(timezone.utc).strftime("S%Y%m%d_%H%M%S_%f")
    print(f"=== Sesiunea {sesiune} | faza {faza} | etapa {etapa} {model or ''} ===\nFolder: {C.ROOT}")   # L17
    pb = _verificari_initiale(faza, etapa)
    if pb:
        print("OPRIT: " + "\n".join(pb))
        return 2
    manifest = V.sha_manifest()
    versiuni0 = V.versiuni()
    cazuri = C.incarca_cazuri(faza)
    pornire = {"tip": "pornire", "sesiune": sesiune, "faza": faza, "etapa": etapa, "model": model,
               "ora_utc": C.acum(), "sha256_manifest": manifest, "versiuni": versiuni0,
               "python": platform.python_version(), "sistem": platform.platform()}
    if etapa == "executor":
        cod = _pregateste_local(faza, model, sesiune, pornire, get_json, runtime_ls, intrare)
        if cod:
            return cod
        cod, efectuate, oprire = _executor_local(faza, model, sesiune, cazuri, apel_local, get_json, max_rulari)
    else:
        if client_api is None:
            try:
                client_api = api.Client(api.cheie(), api.Registru(faza, sesiune))
            except api.EroareConfigurare as exc:
                print(f"OPRIT: {exc}")
                return 2
        client_api.garda = garda_plafon(faza)
        if etapa == "consilier":
            cod = _pregateste_consilier(faza)
            if cod:
                return cod
        pb = _proiectie_cost(faza, etapa)
        pornire["sold_initial"] = api.sold(faza)
        pornire["plafon_usd"] = PLAFON_USD[faza]
        if pb:
            print("OPRIT: " + pb)
            C.adauga_linie(C.cale_sesiuni(), {**pornire, "tip": "refuz", "motiv": pb})
            return 4
        C.adauga_linie(C.cale_sesiuni(), pornire)
        efectuate = 0
        try:
            if etapa == "curator":
                cod, efectuate, oprire = _curator(faza, sesiune, cazuri, client_api, max_rulari)
            else:
                cod, efectuate, oprire = _consilier(faza, sesiune, cazuri, client_api, max_rulari)
        except api.EroareConfigurare as exc:                     # inchisa curat si jurnalizata (Codex 11)
            cod, oprire = 2, f"eroare de configurare API: {exc}"
            efectuate = _numara_sesiune(faza, sesiune)
    return _inchide(faza, etapa, model, sesiune, manifest, versiuni0, efectuate, oprire, cod)


def garda_plafon(faza: str):
    """Garda inaintea fiecarei transmisii API: sold + rezerva maxima a cererii <= plafonul fazei (Codex 3)."""
    def garda(rezerva: float) -> None:
        if api.sold(faza)["total"] + rezerva > PLAFON_USD[faza]:
            raise api.EroarePlafon(f"plafonul fazei {faza} ({PLAFON_USD[faza]} USD) ar putea fi depasit")
    return garda


def _numara_sesiune(faza: str, sesiune: str) -> int:
    return sum(1 for p in (C.cale_executor(faza), C.cale_consilier(faza))
               for x in C.citeste_jsonl(p) if x.get("sesiune") == sesiune)


def _inchide(faza, etapa, model, sesiune, manifest, versiuni0, efectuate, oprire, cod) -> int:
    for p in (C.cale_executor(faza), C.cale_consilier(faza)):
        C.repara_ultima_linie(p)
    ok, probleme, numar = V.integritate(faza)
    schimbate = [f for f, h in V.versiuni().items() if versiuni0.get(f) != h]
    if schimbate:
        ok = False
        probleme += [f"{f}: s-a schimbat in timpul sesiunii" for f in schimbate]
    if V.sha_manifest() != manifest:
        ok = False
        probleme.append("manifestul SHA256SUMS s-a schimbat in timpul sesiunii")
    inchidere = {"tip": "inchidere", "sesiune": sesiune, "faza": faza, "etapa": etapa, "model": model,
                 "ora_utc": C.acum(), "rulari_efectuate": efectuate, "oprire": oprire, "integritate_ok": ok,
                 "probleme": probleme[:50], "stare": numar, "sha256_manifest": V.sha_manifest()}
    for nume, p in (("executor", C.cale_executor(faza)), ("consilier", C.cale_consilier(faza))):
        b = p.read_bytes() if p.exists() else b""
        inchidere[f"sha256_{nume}"], inchidere[f"octeti_{nume}"] = C.sha256_bytes(b), len(b)
    if etapa != "executor":
        inchidere["sold"] = api.sold(faza)
    C.adauga_linie(C.cale_sesiuni(), inchidere)
    print(f"\nSesiune incheiata: {efectuate} rulari. Motiv: {oprire or 'etapa este completa'}")
    print(f"Stare: {numar}")
    if etapa != "executor":
        print(f"Cost faza {faza}: {api.sold(faza)} (plafon {PLAFON_USD[faza]} USD)")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme[:20]))
    return 1 if not ok else cod


def _de_facut(rulari: list[dict], jurnal: Path):
    """Prima trecere: rularile neincepute; a doua: cele de reluat (o singura reluare, acelasi seed), cu starea
    recitita din jurnal intre treceri, deci si rularile invalide din prima trecere a acestei sesiuni."""
    ids = [x["id"] for x in rulari]
    stare = V.stare_rulari(C.citeste_jsonl(jurnal), ids)
    for x in rulari:
        if stare[x["id"]] == "neinceputa":
            yield x, 1
    stare = V.stare_rulari(C.citeste_jsonl(jurnal), ids)
    for x in rulari:
        if stare[x["id"]] == "de_reluat":
            yield x, 2


# ---------------------------------------------------------------- executorul local

def _pregateste_local(faza, model, sesiune, pornire, get_json, runtime_ls, intrare) -> int:
    if model not in C.MODELE_LOCALE:
        print(f"OPRIT: --model trebuie sa fie unul din {list(C.MODELE_LOCALE)}")
        return 2
    declarat, abateri = {}, []
    for cheie, intrebare, implicit in MEDIU_PROTOCOL:
        v = intrare(f"{intrebare} (Enter = {implicit or 'gol'}): ").strip() or implicit
        declarat[cheie] = v
        if v != implicit:
            abateri.append(f"{cheie}: declarat {v!r}, protocolul cere {implicit!r}")
    rt = runtime_ls()
    model_id = C.MODELE_LOCALE[model]
    v1, e1 = get_json("/v1/models")
    v0, e0 = get_json("/api/v0/models")
    pornire["mediu"] = {"declarat": declarat, "abateri": abateri, "lms_runtime_ls": rt,
                        "api": {"v1_models": v1, "v1_eroare": e1, "api_v0_models": v0, "api_v0_eroare": e0},
                        "esantionare": lmstudio.ESANTIONARE_PE_FAMILIE, "max_tokens": lmstudio.MAX_TOKENS}
    motive = []
    if abateri:
        print("Atentie: abateri de la mediul din protocol:\n  " + "\n  ".join(abateri))
        if faza == "principal":
            motive.append("rularea principala cere mediul din protocol")
    if not rt.get("runtime_gasit"):
        m = (f"`lms runtime ls` nu arata runtime-ul din protocol ({C.RUNTIME['name']} {C.RUNTIME['version']}) "
             f"selectat: {rt.get('eroare') or 'vezi iesirea in data/sesiuni.jsonl'}")
        if faza == "principal":
            motive.append(m + ". Revino cu `lms runtime select` la versiunea din protocol (L32)")
        else:
            print("Atentie: " + m)
    lista = (v1 or {}).get("data") if isinstance(v1, dict) else None
    disp = [m.get("id") for m in lista if isinstance(m, dict)] if isinstance(lista, list) else []
    if model_id not in disp:
        motive.append(f"modelul {model_id} nu apare in /v1/models ({e1 or disp})")
    if motive:
        print("OPRIT: " + "; ".join(motive))
        C.adauga_linie(C.cale_sesiuni(), {**pornire, "tip": "refuz", "motiv": motive})
        return 2
    C.adauga_linie(C.cale_sesiuni(), pornire)
    return 0


def _executor_local(faza, model, sesiune, cazuri, apel_local, get_json, max_rulari) -> tuple[int, int, str | None]:
    plan = C.citeste_json(C.cale_plan_executor(faza))
    bloc = next(b for b in plan["blocuri"] if b["model"] == model)
    model_id = bloc["model_id"]
    print(f"Model {model_id} | jurnal {C.cale_executor(faza)}")
    # Incalzirea si verificarea modelului incarcat (L05, L06), dupa incalzire.
    pb, incalzire, incalzire_eroare = [], None, None
    try:
        incalzire = apel_local(MESAJ_INCALZIRE, model_id, 1, 16)
    except lmstudio.EroareInfrastructura as exc:
        incalzire_eroare = exc.detalii                     # corpul complet al erorii (Codex 11)
        pb.append(f"incalzirea a esuat: {exc.detalii['mesaj']}")
    v0, e0 = get_json("/api/v0/models")                    # dovada folosita pentru decizie, dupa incalzire
    if not pb:
        pb += lmstudio.verifica_model_incarcat(model_id, v0, e0)
    C.adauga_linie(C.cale_sesiuni(), {"tip": "bloc", "sesiune": sesiune, "faza": faza, "model": model,
                                      "model_id": model_id, "ora_utc": C.acum(), "acceptat": not pb, "probleme": pb,
                                      "incalzire": incalzire, "incalzire_eroare": incalzire_eroare,
                                      "api_v0_models_dupa_incalzire": v0, "api_v0_eroare": e0})
    if pb:
        return 3, 0, "verificarea modelului a esuat: " + "; ".join(pb)
    efectuate, invalide, precedent = 0, 0, "incalzire"
    try:
        for x, incercare in _de_facut(bloc["rulari"], C.cale_executor(faza)):
            if max_rulari is not None and efectuate >= max_rulari:
                return 0, efectuate, "limita de rulari pe sesiune"
            caz = cazuri[x["caz"]]
            mesaje = P.mesaje_executor(caz, x["sarcina"])
            mt = lmstudio.MAX_TOKENS[x["sarcina"]]
            ora = C.acum()
            try:
                rez = apel_local(mesaje, model_id, x["seed"], mt)
                ev, st, det = evalueaza_executor(caz, x["sarcina"], rez), "VALIDA", None
                invalide = 0
            except lmstudio.EroareInfrastructura as exc:                                       # L15
                rez, ev, st = None, None, "INVALIDA"
                det = {**exc.detalii, "fisier_iesire": str(C.cale_executor(faza))}
                invalide = MAX_INVALIDE_CONSECUTIVE if exc.opreste else invalide + 1
            C.adauga_linie(C.cale_executor(faza), {
                "id_rulare": x["id"], "faza": faza, "model": model, "model_id": model_id, "caz": x["caz"],
                "repetare": x["repetare"], "sarcina": x["sarcina"], "seed": x["seed"], "incercare": incercare,
                "stare": st, "detalii_eroare": det, "sesiune": sesiune, "ora_utc": ora, "max_tokens": mt,
                "sha256_prompt": V.sha_mesaje(mesaje), "precedent": precedent, "rezultat": rez, "evaluare": ev})
            precedent = x["id"]
            efectuate += 1
            if st == "VALIDA":
                rez_scurt = (f"dovada {'DA' if ev['contine_critic'] else 'nu'} | {ev.get('incadrare', '')}"
                             if x["sarcina"] == "mesaj" else f"pasi {ev['pasi']} | critic {ev['contine_critic']}")
                print(f"  {x['id']}: {rez_scurt} | {rez['tokeni_completare']} tok | {rez['durata_s']:.0f} s")
            else:
                print(f"  {x['id']}: INVALIDA ({det['etapa']}: {det['mesaj']})")
            if invalide >= MAX_INVALIDE_CONSECUTIVE:
                return 3, efectuate, "runtime/cuantizare diferite sau doua rulari invalide la rand: verifica LM Studio"
    except KeyboardInterrupt:
        return 0, efectuate, "oprita de utilizator (Ctrl+C)"
    return 0, efectuate, None


# ---------------------------------------------------------------- etapele prin API

def _proiectie_cost(faza: str, etapa: str) -> str | None:
    """L42: costul ramas, proiectat pe cea mai scumpa rulare (x1,5), plus costul deja facut, sub plafon."""
    if etapa == "curator":
        plan = C.citeste_json(C.cale_plan_executor(faza))
        rulari = next(b for b in plan["blocuri"] if b["model"] == "S")["rulari"]
        stare = V.stare_rulari(C.citeste_jsonl(C.cale_executor(faza)), [x["id"] for x in rulari])
        ramase = [("S", "selectie") for x in rulari if stare[x["id"]] in ("neinceputa", "de_reluat")]
    else:
        pc = C.citeste_json(C.cale_plan_consilier(faza))
        stare = V.stare_rulari(C.citeste_jsonl(C.cale_consilier(faza)), [x["id"] for x in pc["rulari"]])
        ramase = [(x["consilier"], x["conditie"]) for x in pc["rulari"]
                  if stare[x["id"]] in ("neinceputa", "de_reluat")]
    proiectie = sum(cost_max(c, k) for c, k in ramase) * MARJA_PROIECTIE + api.sold(faza)["total"]
    print(f"Proiectia costului (faza {faza}, {len(ramase)} rulari ramase): {proiectie:.2f} USD; "
          f"plafon {PLAFON_USD[faza]:.2f} USD")
    if faza == "principal" and proiectie > PLAFON_USD[faza]:
        return f"proiectia costului ({proiectie:.2f} USD) depaseste plafonul ({PLAFON_USD[faza]} USD)"
    return None


def _plafon_atins(faza: str, consilier: str, conditie: str) -> bool:
    """Nicio rulare nu porneste daca, la costul ei maxim (x1,5), ar putea depasi plafonul fazei."""
    return api.sold(faza)["total"] + cost_max(consilier, conditie) * MARJA_PROIECTIE > PLAFON_USD[faza]


def _curator(faza, sesiune, cazuri, client, max_rulari) -> tuple[int, int, str | None]:
    plan = C.citeste_json(C.cale_plan_executor(faza))
    bloc = next(b for b in plan["blocuri"] if b["model"] == "S")
    model_id = bloc["model_id"]
    efectuate, invalide = 0, 0
    try:
        for x, incercare in _de_facut(bloc["rulari"], C.cale_executor(faza)):
            if max_rulari is not None and efectuate >= max_rulari:
                return 0, efectuate, "limita de rulari pe sesiune"
            if _plafon_atins(faza, "S", "selectie"):
                return 4, efectuate, "plafonul de cost al fazei"
            caz = cazuri[x["caz"]]
            mesaje = P.mesaje_executor(caz, "selectie")
            system, conversatie = mesaje[0]["content"], mesaje[1:]
            ora = C.acum()
            try:
                rez = client.apel(model_id, system, conversatie, x["id"])
                ev, st, det = evalueaza_executor(caz, "selectie", rez), "VALIDA", None
                invalide = 0
            except api.EroareInfrastructura as exc:
                rez, ev, st, det = None, None, "INVALIDA", exc.detalii
                invalide += 1
            except api.EroarePlafon as exc:
                return 4, efectuate, str(exc)
            C.adauga_linie(C.cale_executor(faza), {
                "id_rulare": x["id"], "faza": faza, "model": "S", "model_id": model_id, "caz": x["caz"],
                "repetare": x["repetare"], "sarcina": "selectie", "seed": None, "incercare": incercare, "stare": st,
                "detalii_eroare": det, "sesiune": sesiune, "ora_utc": ora, "max_tokens": api.MAX_TOKENS[model_id],
                "sha256_prompt": V.sha_mesaje(mesaje), "precedent": None, "rezultat": rez, "evaluare": ev})
            efectuate += 1
            print(f"  {x['id']}: " + (f"pasi {ev['pasi']} | critic {ev['contine_critic']} | {rez['cost']:.4f} USD"
                                      if st == "VALIDA" else f"INVALIDA ({det['etapa']}: {det['mesaj']})"))
            if invalide >= 3:
                return 3, efectuate, "trei rulari invalide la rand: verifica conexiunea si API-ul"
    except KeyboardInterrupt:
        return 0, efectuate, "oprita de utilizator (Ctrl+C)"
    return 0, efectuate, None


def _pregateste_consilier(faza: str) -> int:
    nou = PL.plan_consilier(faza)
    cale = C.cale_plan_consilier(faza)
    if cale.exists():
        if C.citeste_json(cale) != nou:
            print("OPRIT: planul consilierului salvat difera de cel regenerat din jurnalul executorului.")
            return 2
    else:
        C.scrie_json(cale, nou)
        print(f"Scris {cale.relative_to(C.ROOT)}: {len(nou['rulari'])} rulari; "
              f"{len(nou['neaplicabile'])} neaplicabile")
    return 0


def pas_harness_d(caz: dict, primiti: list[int], text: str) -> tuple[list[int], list[int], str] | None:
    """Raspunsul harness-ului la o tura D: None daca tura nu e o cerere (raspuns final); altfel (pasi ceruti valizi,
    pasi serviti acum, textul trimis inapoi). Functie pura: folosita la rulare si la reconstituirea din jurnal."""
    cerere = oracol.cerere_d(text)
    if cerere is None:
        return None
    bune, rele = oracol.numere_valide(cerere, len(caz["pasi"]))
    ramase = P.MAX_PASI_D - len(primiti)
    noi = [n for n in bune if n not in primiti]
    deja = [n for n in bune if n in primiti]
    servite, peste = noi[:max(ramase, 0)], noi[max(ramase, 0):]
    raspuns = P.raspuns_harness_d(caz, servite, rele, deja, peste, P.MAX_PASI_D - len(primiti) - len(servite))
    return bune, servite, raspuns


def reconstituie_d(caz: dict, texte: list[str]) -> dict:
    """Din textele turelor D: cererile, pasii serviti si raspunsurile harness-ului (Codex 8)."""
    primiti, ceruti, raspunsuri = [], [], []
    for i, t in enumerate(texte):
        if i == len(texte) - 1:
            break
        r = pas_harness_d(caz, primiti, t)
        if r is None:
            break
        bune, servite, raspuns = r
        ceruti += [n for n in bune if n not in ceruti]
        primiti += servite
        raspunsuri.append(raspuns)
    return {"pasi_ceruti": ceruti, "pasi_primiti": primiti, "raspunsuri_harness": raspunsuri,
            "dovada_primita": caz["critic"]["nr"] in primiti}


def evalueaza_consilier_rulare(caz: dict, conditie: str, ture: list[dict]) -> dict:
    ev = oracol.evalueaza_consilier(ture[-1]["raspuns"], caz)
    ev["trunchiat"] = ture[-1]["stop_reason"] == "max_tokens"
    ev["refuz"] = ture[-1]["stop_reason"] == "refusal"
    ev["ture_trunchiate"] = sum(1 for t in ture if t["stop_reason"] == "max_tokens")
    ev["ture_refuz"] = sum(1 for t in ture if t["stop_reason"] == "refusal")
    ev["ture"] = len(ture)
    if conditie == "D":
        d = reconstituie_d(caz, [t["raspuns"] for t in ture])
        ev.update(pasi_ceruti=d["pasi_ceruti"], pasi_primiti=d["pasi_primiti"], dovada_primita=d["dovada_primita"])
    return ev


def executa_consilier(client, caz: dict, x: dict, sursa: dict | None) -> tuple[dict, dict]:
    """O rulare a consilierului: un apel, sau pana la MAX_TURE_D apeluri in conditia D."""
    model = C.CONSILIERI[x["consilier"]]
    text0 = P.mesaj_consilier(caz, x["conditie"], sursa)
    mesaje = [{"role": "user", "content": text0}]
    ture, primiti, harness = [], [], []
    for tura in range(1, (P.MAX_TURE_D if x["conditie"] == "D" else 1) + 1):
        r = client.apel(model, P.SYSTEM_CONSILIER, mesaje, f"{x['id']}#t{tura}")
        ture.append(r)
        if x["conditie"] != "D" or tura == P.MAX_TURE_D:
            break
        pas = pas_harness_d(caz, primiti, r["raspuns"])
        if pas is None:
            break
        _, servite, raspuns = pas
        primiti += servite
        harness.append(raspuns)
        mesaje = mesaje + [{"role": "assistant", "content": r["raspuns"]}, {"role": "user", "content": raspuns}]
    ev = evalueaza_consilier_rulare(caz, x["conditie"], ture)
    return {"mesaj_initial": text0, "raspunsuri_harness": harness, "ture": ture,
            "cost": round(sum(t["cost"] for t in ture), 6),
            "tokeni_intrare": sum(t["tokeni_intrare"] or 0 for t in ture),
            "tokeni_iesire": sum(t["tokeni_iesire"] or 0 for t in ture)}, ev


def _consilier(faza, sesiune, cazuri, client, max_rulari) -> tuple[int, int, str | None]:
    pc = C.citeste_json(C.cale_plan_consilier(faza))
    executor = {x["id_rulare"]: x for x in C.citeste_jsonl(C.cale_executor(faza)) if x.get("stare") == "VALIDA"}
    efectuate, invalide = 0, 0
    try:
        for x, incercare in _de_facut(pc["rulari"], C.cale_consilier(faza)):
            if max_rulari is not None and efectuate >= max_rulari:
                return 0, efectuate, "limita de rulari pe sesiune"
            if _plafon_atins(faza, x["consilier"], x["conditie"]):
                return 4, efectuate, "plafonul de cost al fazei"
            caz = cazuri[x["caz"]]
            sursa = sursa_pentru(executor.get(x["sursa"])) if x["sursa"] else None
            ora = C.acum()
            try:
                rez, ev = executa_consilier(client, caz, x, sursa)
                st, det = "VALIDA", None
                invalide = 0
            except api.EroareInfrastructura as exc:
                rez, ev, st, det = None, None, "INVALIDA", exc.detalii
                invalide += 1
            except api.EroarePlafon as exc:                # rularea D inceputa se reface integral la reluare
                return 4, efectuate, str(exc)
            C.adauga_linie(C.cale_consilier(faza), {
                "id_rulare": x["id"], "faza": faza, "caz": x["caz"], "conditie": x["conditie"],
                "consilier": x["consilier"], "repetare": x["repetare"], "sursa": x["sursa"], "incercare": incercare,
                "stare": st, "detalii_eroare": det, "sesiune": sesiune, "ora_utc": ora,
                "sha256_prompt": C.sha256_text(P.mesaj_consilier(caz, x["conditie"], sursa)),
                "rezultat": rez, "evaluare": ev})
            efectuate += 1
            print(f"  {x['id']}: " + (f"{ev['categorie']} ({ev['cauza']}) | {rez['cost']:.4f} USD"
                                      if st == "VALIDA" else f"INVALIDA ({det['etapa']}: {det['mesaj']})"))
            if invalide >= 3:
                return 3, efectuate, "trei rulari invalide la rand: verifica conexiunea si API-ul"
    except KeyboardInterrupt:
        return 0, efectuate, "oprita de utilizator (Ctrl+C)"
    return 0, efectuate, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=C.FAZE, required=True)
    ap.add_argument("--etapa", choices=("executor", "curator", "consilier"), required=True)
    ap.add_argument("--model", choices=tuple(C.MODELE_LOCALE), default=None)
    ap.add_argument("--max-rulari", type=int, default=None)
    a = ap.parse_args()
    if a.etapa == "executor" and not a.model:
        ap.error("etapa executor cere --model 4B sau --model 9B")
    return ruleaza(a.faza, a.etapa, a.model, a.max_rulari)


if __name__ == "__main__":
    sys.exit(main())
