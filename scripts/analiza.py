"""Analiza (PROTOCOL 6), scrisa inainte de rulare, inghetata si executata O SINGURA DATA pe rularea principala.

python scripts/analiza.py                       # analiza oficiala (o singura data)
python scripts/analiza.py --reproducere DOSAR   # reproducere: aceleasi calcule, scrise intr-un dosar nou, comparate
                                                # octet cu octet cu tabelele oficiale (nu atinge marcajul oficial)

Scrie rezultate/principal/analiza.json, rezultate/principal/tabele_raport.md (singura sursa a cifrelor din raport;
L30, L48), rezultate/principal/scoruri_pe_caz.csv (Anexa B) si rezultate/principal/analiza_incheiata.json (blocheaza
o a doua executie si continuarea rularii). Refuza daca manifestul difera, daca jurnalele au probleme de integritate
sau daca rularea nu e incheiata. Repetitia generala apeleaza `analizeaza` pe date simulate, intr-un folder temporar.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import comun as C  # noqa: E402
import statistica as S  # noqa: E402
import verifica as V  # noqa: E402

CLASE = ("scurta", "medie", "lunga")
PRAG_LIPSA = Fraction(5, 100)          # PROTOCOL 4.6, 6.3: peste 5% lipsa -> „afectat de infrastructura”
PRINCIPALA = ("A", "C")
SECUNDARE = (("D", "C"), ("Ap", "A"))
DESCRIPTIVE = [
    ("A - E (mesajul fata de dovada singura)", ("sonnet", "A"), ("sonnet", "E")),
    ("B - C (ultimii 3 pasi fata de transcriere)", ("sonnet", "B"), ("sonnet", "C")),
    ("Ap - C (selectia lui 4B fata de transcriere)", ("sonnet", "Ap"), ("sonnet", "C")),
    ("D - E (index si cereri fata de dovada singura)", ("sonnet", "D"), ("sonnet", "E")),
    ("ApF - Ap (aceiasi pasi, cu ipoteza lui 4B atasata)", ("sonnet", "ApF"), ("sonnet", "Ap")),
    ("ApS - Ap (curatorul Sonnet fata de 4B)", ("sonnet", "ApS"), ("sonnet", "Ap")),
    ("A9 - A (mesajul lui 9B fata de 4B)", ("sonnet", "A9"), ("sonnet", "A")),
    ("Ap9 - Ap (selectia lui 9B fata de 4B)", ("sonnet", "Ap9"), ("sonnet", "Ap")),
    ("Opus: A - C", ("opus", "A"), ("opus", "C")),
    ("A: Opus - Sonnet (aceleasi repetari)", ("opus", "A"), ("sonnet", "A")),
    ("C: Opus - Sonnet (aceleasi repetari)", ("opus", "C"), ("sonnet", "C")),
]
EXECUTORI = (("4B", "mesaj"), ("9B", "mesaj"), ("4B", "selectie"), ("9B", "selectie"), ("S", "selectie"))


def _straturi(cazuri: dict) -> dict[str, list[str]]:
    st = {}
    for cid, c in sorted(cazuri.items()):
        st.setdefault(f"{c['familie']}-{c['clasa_distanta']}", []).append(cid)
    return st


def _valori(consilier, cons, cond, filtru=None, max_rep=None) -> dict[str, list[int]]:
    val = {}
    for x in consilier:
        if (x["stare"] == "VALIDA" and x["consilier"] == cons and x["conditie"] == cond
                and (filtru is None or filtru(x)) and (max_rep is None or x["repetare"] <= max_rep)):
            val.setdefault(x["caz"], []).append(1 if x["evaluare"]["corect"] else 0)
    return val


def _scoruri(consilier, cons, cond, filtru=None, max_rep=None) -> dict[str, Fraction]:
    return S.scor_pe_caz(_valori(consilier, cons, cond, filtru, max_rep))


def _valide(jurnal: list[dict]) -> list[dict]:
    return [x for x in jurnal if x.get("stare") == "VALIDA"]


def _planificate(pc: dict, cons: str, cond: str) -> list[dict]:
    """Rularile planificate ale unei conditii, inclusiv cele neaplicabile (executor invalid definitiv)."""
    rul = [x for x in pc["rulari"] if x["consilier"] == cons and x["conditie"] == cond]
    neapl = []
    for n in pc["neaplicabile"]:
        caz, cnd, cns, _ = n["id"].rsplit("-", 3)
        if cnd == cond and cns == cons:
            neapl.append({"id": n["id"], "caz": caz})
    return rul + neapl


def _lipsa_si_sensibilitate(consilier, pc, cazuri, straturi, a, b, B, seed) -> dict:
    """Lipsurile pe comparatie (ChatGPT I12/C15): rularile planificate fara rezultat valid, pe fiecare brat, si
    perechile pierdute; analiza cu atribuirea lipsurilor in sensul cel mai favorabil si cel mai nefavorabil."""
    valide = {x["id_rulare"] for x in _valide(consilier)}
    out, imput = {}, {}
    for k, cond in (("prima", a), ("a_doua", b)):
        plan = _planificate(pc, "sonnet", cond)
        lipsa = [x for x in plan if x["id"] not in valide]
        out[f"lipsa_{k}"] = {"planificate": len(plan), "lipsa": len(lipsa)}
        imput[cond] = lipsa
    sa, sb = _scoruri(consilier, "sonnet", a), _scoruri(consilier, "sonnet", b)
    perechi = len(S.diferente(sa, sb))
    out["perechi"] = {"planificate": len(cazuri), "cu_valoare": perechi, "pierdute": len(cazuri) - perechi}
    depasit = any(v["planificate"] and Fraction(v["lipsa"], v["planificate"]) > PRAG_LIPSA
                  for v in (out["lipsa_prima"], out["lipsa_a_doua"]))
    out["afectat_de_infrastructura"] = depasit or Fraction(len(cazuri) - perechi, len(cazuri)) > PRAG_LIPSA
    for sens, (va, vb) in (("favorabil_primei", (1, 0)), ("nefavorabil_primei", (0, 1))):
        vals = {}
        for cond, v in ((a, va), (b, vb)):
            d = _valori(consilier, "sonnet", cond)
            for x in imput[cond]:
                d.setdefault(x["caz"], []).append(v)
            vals[cond] = S.scor_pe_caz(d)
        bs = S.bootstrap(S.diferente(vals[a], vals[b]), straturi, B, seed)
        out[sens] = {"estimare": bs["estimare"], "ic95": bs["ic95"], "verdict": S.verdict(bs["estimare"], bs["ic95"])}
    return out


def _cost_din_registru(faza: str, consilier: list[dict]) -> dict:
    """Costul din registrul apelurilor (inclusiv apelurile platite ale rularilor invalide; Codex 10)."""
    apeluri = C.citeste_jsonl(C.cale_apeluri_api())
    primite = {a["id"]: a for a in apeluri if a.get("tip") == "primit"}
    cond_de = {x["id_rulare"]: (x["consilier"], x["conditie"]) for x in consilier}
    pe, incert = defaultdict(float), defaultdict(float)
    for a in apeluri:
        if a.get("tip") != "trimis" or a.get("faza") != faza:
            continue
        idr = a["id_rulare"].split("#")[0]
        cheie = "/".join(cond_de.get(idr, ("curator", "selectie") if idr.endswith("-S") else ("?", "?")))
        if a["id"] in primite:
            pe[cheie] += float(primite[a["id"]].get("cost") or 0)
        else:
            incert[cheie] += float(a.get("rezerva") or 0)
    return {"sold": api.sold(faza), "pe_conditie_cunoscut": {k: round(v, 6) for k, v in sorted(pe.items())},
            "pe_conditie_rezervat_incert": {k: round(v, 6) for k, v in sorted(incert.items())}}


def analizeaza(faza: str = "principal", B: int | None = None) -> dict:
    B = S.B_BOOTSTRAP if B is None else B
    cazuri = C.incarca_cazuri(faza)
    straturi = _straturi(cazuri)
    executor = C.citeste_jsonl(C.cale_executor(faza))
    consilier = C.citeste_jsonl(C.cale_consilier(faza))
    pc = C.citeste_json(C.cale_plan_consilier(faza))
    vc, ve = _valide(consilier), _valide(executor)
    seed = C.SEED_BOOTSTRAP
    rez = {"faza": faza, "n_cazuri": len(cazuri), "prag_pp": S.PRAG_PP, "b_bootstrap": B,
           "repetari_opus": max([x["repetare"] for x in pc["rulari"] if x["consilier"] == "opus"], default=0)}

    # 1. Comparatiile confirmatorii (Sonnet), cu lipsurile si sensibilitatea.
    conf = []
    for k, (a, b) in enumerate((PRINCIPALA,) + SECUNDARE):
        d = S.diferente(_scoruri(vc, "sonnet", a), _scoruri(vc, "sonnet", b))
        bs = S.bootstrap(d, straturi, B, seed + k)
        r = {"comparatie": f"{a} - {b}", "rol": "principala" if k == 0 else "secundara (nominala)", **bs,
             "verdict": S.verdict(bs["estimare"], bs["ic95"])}
        r.update(_lipsa_si_sensibilitate(consilier, pc, cazuri, straturi, a, b, B, seed + 50 + k))
        conf.append(r)
    rez["confirmatorii"] = conf

    # 2. Fiecare conditie.
    acc = []
    for cons, conditii in (("sonnet", C.CONDITII_SONNET), ("opus", C.CONDITII_OPUS)):
        if cons == "opus" and rez["repetari_opus"] == 0:
            continue
        for cond in conditii:
            sc = _scoruri(vc, cons, cond)
            rul = [x for x in vc if x["consilier"] == cons and x["conditie"] == cond]
            r = {"consilier": cons, "conditie": cond, **S.bootstrap(sc, straturi, B, seed + 100)}
            r["pe_distanta"] = {cl: S.bootstrap(sc, {k: v for k, v in straturi.items() if k.endswith(cl)}, B,
                                                seed + 101) for cl in CLASE}
            r["categorii"] = dict(Counter(x["evaluare"]["categorie"] for x in rul))
            date = [x for x in rul if x["evaluare"]["categorie"] in ("corect", "gresit")]
            r["corecte_printre_raspunsurile_date"] = (Fraction(sum(1 for x in date if x["evaluare"]["corect"]) * 100,
                                                               len(date)) if date else None)
            r["schema_respectata"] = sum(1 for x in rul if x["evaluare"].get("schema_respectata"))
            r["rulari_trunchiate"] = sum(1 for x in rul if x["evaluare"].get("trunchiat"))
            r["ture_trunchiate"] = sum(x["evaluare"].get("ture_trunchiate", 0) for x in rul)
            r["refuzuri"] = sum(1 for x in rul if x["evaluare"].get("refuz"))
            r["rulari_valide"] = len(rul)
            r["planificate"] = len(_planificate(pc, cons, cond))
            r["invalide_definitiv"] = sum(1 for x in consilier if x["stare"] == "INVALIDA" and x["incercare"] == 2
                                          and x["consilier"] == cons and x["conditie"] == cond)
            r["tokeni_intrare_medie"] = (Fraction(sum(x["rezultat"]["tokeni_intrare"] for x in rul), len(rul))
                                         if rul else None)
            r["blocuri_rationament"] = sum(t.get("blocuri_rationament", 0) for x in rul for t in x["rezultat"]["ture"])
            if cond == "D":
                n = len(rul)
                r["pasi_ceruti_distincti_medie"] = (Fraction(sum(len(x["evaluare"]["pasi_ceruti"]) for x in rul), n)
                                                    if n else None)
                r["pasi_serviti_medie"] = (Fraction(sum(len(x["evaluare"]["pasi_primiti"]) for x in rul), n)
                                           if n else None)
                r["dovada_primita"] = sum(1 for x in rul if x["evaluare"]["dovada_primita"])
                r["corecte_fara_dovada_primita"] = sum(1 for x in rul if x["evaluare"]["corect"]
                                                       and not x["evaluare"]["dovada_primita"])
                r["ture_medie"] = Fraction(sum(x["evaluare"]["ture"] for x in rul), n) if n else None
            acc.append(r)
    rez["acuratete"] = acc

    # 3. Comparatiile descriptive (Opus fata de Sonnet: pe aceleasi repetari).
    desc = []
    for k, (et, (c1, k1), (c2, k2)) in enumerate(DESCRIPTIVE):
        if "opus" in (c1, c2) and rez["repetari_opus"] == 0:
            continue
        mr = rez["repetari_opus"] if "opus" in (c1, c2) else None
        d = S.diferente(_scoruri(vc, c1, k1, max_rep=mr), _scoruri(vc, c2, k2, max_rep=mr))
        desc.append({"comparatie": et, **S.bootstrap(d, straturi, B, seed + 200 + k)})
    rez["descriptive"] = desc

    # 4. Pe cauze (descriptiv; ChatGPT I3).
    pe_cauza = []
    for cond in ("A", "C", "D", "Ap", "E"):
        val = _valori(vc, "sonnet", cond)
        for cz in sorted({c["cauza_corecta"] for c in cazuri.values()}):
            ids = [c for c in cazuri if cazuri[c]["cauza_corecta"] == cz]
            pe_cauza.append({"consilier": "sonnet", "conditie": cond, "cauza": cz,
                             "rulari": sum(len(val.get(c, [])) for c in ids),
                             "corecte": sum(sum(val.get(c, [])) for c in ids)})
    rez["pe_cauza"] = pe_cauza

    # 5. Interventia (AD, AK) pe mesajele A fara marker: aceleasi (caz, repetare), apoi agregare pe caz.
    fara = {(x["caz"], x["repetare"]) for x in ve if x["model"] == "4B" and x["sarcina"] == "mesaj"
            and not x["evaluare"]["contine_critic"]}
    filtru = (lambda x: (x["caz"], x["repetare"]) in fara)
    sA = _scoruri(vc, "sonnet", "A", filtru)
    sAD, sAK = _scoruri(vc, "sonnet", "AD", filtru), _scoruri(vc, "sonnet", "AK", filtru)
    rez["interventie"] = {
        "mesaje_A_fara_marker": len(fara), "cazuri": len({c for c, _ in fara}),
        "A_pe_aceste_mesaje": S.bootstrap(sA, straturi, B, seed + 300),
        "AD": S.bootstrap(sAD, straturi, B, seed + 301), "AK": S.bootstrap(sAK, straturi, B, seed + 302),
        "AD - A": S.bootstrap(S.diferente(sAD, sA), straturi, B, seed + 303),
        "AD - AK": S.bootstrap(S.diferente(sAD, sAK), straturi, B, seed + 304),
    }

    # 6. Executorii si curatorul.
    exe = []
    for model, sarcina in EXECUTORI:
        rul = [x for x in ve if x["model"] == model and x["sarcina"] == sarcina]
        r = {"executor": model, "sarcina": sarcina, "rulari_valide": len(rul),
             "invalide_definitiv": sum(1 for x in executor if x["stare"] == "INVALIDA" and x["incercare"] == 2
                                       and x["model"] == model and x["sarcina"] == sarcina),
             "trunchiate": sum(1 for x in rul if x["evaluare"]["trunchiat"])}
        cont = {}
        for x in rul:
            cont.setdefault(x["caz"], []).append(1 if x["evaluare"]["contine_critic"] else 0)
        sc = S.scor_pe_caz(cont)
        r["contine_dovada"] = S.bootstrap(sc, straturi, B, seed + 400)
        r["contine_dovada_pe_distanta"] = {cl: S.bootstrap(sc, {k: v for k, v in straturi.items() if k.endswith(cl)},
                                                           B, seed + 401) for cl in CLASE}
        if sarcina == "mesaj":
            r["incadrare"] = dict(Counter(x["evaluare"]["incadrare"] for x in rul))
            r["caractere_medie"] = Fraction(sum(x["evaluare"]["caractere"] for x in rul), len(rul)) if rul else None
        else:
            r["format_exact"] = sum(1 for x in rul if x["evaluare"]["format_ok"])
            r["fara_obiect"] = sum(1 for x in rul if not x["evaluare"]["obiect_gasit"])
            r["incadrare_ipoteza"] = dict(Counter(x["evaluare"]["incadrare_ipoteza"] for x in rul))
            r["pasi_medie"] = Fraction(sum(len(x["evaluare"]["pasi"]) for x in rul), len(rul)) if rul else None
        tok = [x["rezultat"].get("tokeni_completare") or x["rezultat"].get("tokeni_iesire") or 0 for x in rul]
        r["tokeni_raspuns_max"] = max(tok) if tok else None
        dur = [Fraction(x["rezultat"]["durata_s"]).limit_denominator(1000) for x in rul]
        r["durata_medie_s"] = sum(dur, Fraction(0)) / len(dur) if dur else None
        exe.append(r)
    rez["executori"] = exe

    # 7. Acuratetea dupa incadrarea ipotezei (Ap, ApF), descriptiv.
    ipoteze = {x["id_rulare"]: x["evaluare"]["incadrare_ipoteza"] for x in ve if x["sarcina"] == "selectie"}
    pe_inc = {}
    for cond in ("Ap", "ApF"):
        for x in vc:
            if x["consilier"] == "sonnet" and x["conditie"] == cond and x["sursa"] in ipoteze:
                k_ = (cond, ipoteze[x["sursa"]])
                n, c_ = pe_inc.get(k_, (0, 0))
                pe_inc[k_] = (n + 1, c_ + (1 if x["evaluare"]["corect"] else 0))
    rez["acuratete_dupa_incadrarea_ipotezei"] = [{"conditie": k_[0], "incadrare": k_[1], "rulari": n, "corecte": c_}
                                                  for k_, (n, c_) in sorted(pe_inc.items())]

    # 7b. Selectiile dupa format (decizia din 10 dec. 2026, PROTOCOL 7.5): Ap, Ap9, ApF, ApS separat pe selectiile
    # cu obiect JSON valid si pe cele fara obiect valid (niciun pas trimis), descriptiv.
    obiect = {x["id_rulare"]: bool(x["evaluare"]["obiect_gasit"]) for x in ve if x["sarcina"] == "selectie"}
    pe_fmt = {}
    for x in vc:
        if x["consilier"] == "sonnet" and x["conditie"] in ("Ap", "Ap9", "ApF", "ApS") and x["sursa"] in obiect:
            k_ = (x["conditie"], "obiect valid" if obiect[x["sursa"]] else "fara obiect valid")
            n, c_ = pe_fmt.get(k_, (0, 0))
            pe_fmt[k_] = (n + 1, c_ + (1 if x["evaluare"]["corect"] else 0))
    rez["acuratete_dupa_formatul_selectiei"] = [{"conditie": k_[0], "format": k_[1], "rulari": n, "corecte": c_}
                                                for k_, (n, c_) in sorted(pe_fmt.items())]

    # 8. Infrastructura pe cele trei etape, cu detaliu pe model (PROTOCOL 4.6; Codex 16).
    plan_ex = C.citeste_json(C.cale_plan_executor(faza))
    etape = {"executor_local": [x["id"] for b in plan_ex["blocuri"] if b["tip"] == "local" for x in b["rulari"]],
             "curator": [x["id"] for b in plan_ex["blocuri"] if b["tip"] == "api" for x in b["rulari"]],
             "consilier": [x["id"] for x in pc["rulari"]]}
    inv = {x["id_rulare"] for x in executor + consilier if x["stare"] == "INVALIDA" and x["incercare"] == 2}
    infra = {}
    for et, ids in etape.items():
        n_inv = sum(1 for i in ids if i in inv)
        infra[et] = {"rulari": len(ids), "invalide_definitiv": n_inv,
                     "procent": Fraction(n_inv * 100, len(ids)) if ids else None,
                     "afectat_de_infrastructura": bool(ids) and Fraction(n_inv, len(ids)) > PRAG_LIPSA}
    for model in ("4B", "9B", "S"):
        ids = [x["id"] for b in plan_ex["blocuri"] if b["model"] == model for x in b["rulari"]]
        infra[f"detaliu {model}"] = {"rulari": len(ids), "invalide_definitiv": sum(1 for i in ids if i in inv)}
    rez["infrastructura"] = infra
    rez["neaplicabile"] = len(pc["neaplicabile"])
    rez["cost"] = _cost_din_registru(faza, consilier)
    return S.f(rez)


# ---------------------------------------------------------------- tabelele raportului

def _pp(v):
    return "—" if v is None else f"{v:+.1f}".replace(".", ",")


def _pc(v):
    return "—" if v is None else f"{v:.1f}%".replace(".", ",")


def _ic(ic, semn=True):
    if not ic:
        return "—"
    f = (lambda v: f"{v:+.1f}") if semn else (lambda v: f"{v:.1f}")
    return f"[{f(ic[0])}; {f(ic[1])}]".replace(".", ",")


def _dg(r):
    return " (IC degenerat)" if r.get("ic_degenerat") else ""


def _n(v, z=2):
    return "—" if v is None else f"{v:.{z}f}".replace(".", ",")


def tabele(rez: dict) -> str:
    L = [f"# Tabelele raportului (faza {rez['faza']}, {rez['n_cazuri']} de cazuri; bootstrap {rez['b_bootstrap']} "
         "de replici)", "", "Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).", "",
         "## T1. Comparațiile confirmatorii (consilier Sonnet)", "",
         "| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri pereche | Verdict | Lipsă (prima ; a doua) | "
         "Afectat de infrastructură | Sensibilitate: favorabil / nefavorabil primei |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rez["confirmatorii"]:
        la, lb = r["lipsa_prima"], r["lipsa_a_doua"]
        sens = (f"{_pp(r['favorabil_primei']['estimare'])} {r['favorabil_primei']['verdict']} / "
                f"{_pp(r['nefavorabil_primei']['estimare'])} {r['nefavorabil_primei']['verdict']}")
        L.append(f"| {r['comparatie']} | {r['rol']} | {_pp(r['estimare'])} | {_ic(r['ic95'])}{_dg(r)} | {r['n']} | "
                 f"{r['verdict']} | {la['lipsa']}/{la['planificate']} ; {lb['lipsa']}/{lb['planificate']} | "
                 f"{'da' if r['afectat_de_infrastructura'] else 'nu'} | {sens} |")
    L += ["", "## T2. Diagnostice corecte pe condiții", "",
          "| Consilier | Condiția | Corecte | IC 95% | Scurtă [IC] | Medie [IC] | Lungă [IC] | Valide / planificate | "
          "Corect / greșit / abținere / fără format | Corecte printre răspunsurile date | Schema exactă | "
          "Trunchiate (rulări / ture) | Refuzuri | Invalide definitiv | Tokeni intrare (medie) | Blocuri raționament |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rez["acuratete"]:
        cat = r["categorii"]
        cats = " / ".join(str(cat.get(k, 0)) for k in ("corect", "gresit", "abtinere", "fara_format"))
        dist = " | ".join(f"{_pc(r['pe_distanta'][cl]['estimare'])} {_ic(r['pe_distanta'][cl]['ic95'], False)}"
                          for cl in CLASE)
        L.append(f"| {r['consilier']} | {r['conditie']} | {_pc(r['estimare'])} | {_ic(r['ic95'], False)}{_dg(r)} | "
                 f"{dist} | {r['rulari_valide']} / {r['planificate']} | {cats} | "
                 f"{_pc(r['corecte_printre_raspunsurile_date'])} | {r['schema_respectata']} | "
                 f"{r['rulari_trunchiate']} / {r['ture_trunchiate']} | {r['refuzuri']} | {r['invalide_definitiv']} | "
                 f"{_n(r['tokeni_intrare_medie'], 0)} | {r['blocuri_rationament']} |")
    d = next((r for r in rez["acuratete"] if r["conditie"] == "D" and r["consilier"] == "sonnet"), None)
    if d and d["rulari_valide"]:
        L += ["", f"Condiția D: pași ceruți distincți în medie {_n(d['pasi_ceruti_distincti_medie'])}; serviți "
                  f"{_n(d['pasi_serviti_medie'])}; ture {_n(d['ture_medie'])}; dovada critică primită în "
                  f"{d['dovada_primita']} din {d['rulari_valide']} rulări; diagnostic corect fără dovada primită: "
                  f"{d['corecte_fara_dovada_primita']}."]
    L += ["", "## T3. Comparațiile descriptive (fără verdict)", "",
          "| Comparația | Diferența (pp) | IC 95% | Cazuri |", "|---|---|---|---|"]
    for r in rez["descriptive"]:
        L.append(f"| {r['comparatie']} | {_pp(r['estimare'])} | {_ic(r['ic95'])}{_dg(r)} | {r['n']} |")
    iv = rez["interventie"]
    L += ["", "## T4. Intervenția pe mesajele A (4B) fără marker literal", "",
          f"Mesaje A fără marker: {iv['mesaje_A_fara_marker']}, în {iv['cazuri']} cazuri. A, AD și AK pe aceleași "
          "(caz, repetare), agregate pe caz.", "",
          "| Măsura | Valoare | IC 95% | Cazuri |", "|---|---|---|---|"]
    for k, semn in (("A_pe_aceste_mesaje", False), ("AD", False), ("AK", False), ("AD - A", True), ("AD - AK", True)):
        r = iv[k]
        val = _pp(r["estimare"]) if semn else _pc(r["estimare"])
        L.append(f"| {k} | {val} | {_ic(r['ic95'], semn)}{_dg(r)} | {r['n']} |")
    L += ["", "## T5. Executorii și curatorul", "",
          "| Executor | Sarcina | Rulări valide | Marker literal / dovada aleasă | IC 95% | Scurtă | Medie | Lungă | "
          "Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rez["executori"]:
        L.append(f"| {r['executor']} | {r['sarcina']} | {r['rulari_valide']} | {_pc(r['contine_dovada']['estimare'])} | "
                 f"{_ic(r['contine_dovada']['ic95'], False)} | "
                 + " | ".join(_pc(r["contine_dovada_pe_distanta"][cl]["estimare"]) for cl in CLASE)
                 + f" | {r['trunchiate']} | {r['invalide_definitiv']} | {r['tokeni_raspuns_max']} | "
                 f"{_n(r['durata_medie_s'], 1)} |")
    L += ["", "## T6. Cauzele menționate și încadrarea (descriptiv, automat)", "",
          "| Executor | Sarcina | Categorii | Format |", "|---|---|---|---|"]
    for r in rez["executori"]:
        cat = r.get("incadrare") or r.get("incadrare_ipoteza") or {}
        fmt = (f"format exact {r['format_exact']}, fără obiect {r['fara_obiect']}" if "format_exact" in r else "—")
        L.append(f"| {r['executor']} | {r['sarcina']} | " + ", ".join(f"{k}: {v}" for k, v in sorted(cat.items()))
                 + f" | {fmt} |")
    L += ["", "| Condiția | Încadrarea ipotezei | Rulări | Corecte |", "|---|---|---|---|"]
    for r in rez["acuratete_dupa_incadrarea_ipotezei"]:
        L.append(f"| {r['conditie']} | {r['incadrare']} | {r['rulari']} | {r['corecte']} |")
    L += ["", "| Condiția | Selecția executorului | Rulări | Corecte |", "|---|---|---|---|"]
    for r in rez["acuratete_dupa_formatul_selectiei"]:
        L.append(f"| {r['conditie']} | {r['format']} | {r['rulari']} | {r['corecte']} |")
    L += ["", "## T7. Rulările invalide definitiv, pe etapă (peste 5% = afectat de infrastructură)", "",
          "| Etapa | Rulări | Invalide definitiv | Procent | Afectat |", "|---|---|---|---|---|"]
    for k, v in rez["infrastructura"].items():
        if k.startswith("detaliu"):
            L.append(f"| {k} | {v['rulari']} | {v['invalide_definitiv']} | — | — |")
        else:
            L.append(f"| {k} | {v['rulari']} | {v['invalide_definitiv']} | {_pc(v['procent'])} | "
                     f"{'da' if v['afectat_de_infrastructura'] else 'nu'} |")
    L += ["", f"Rulări ale consilierului neaplicabile (executor invalid definitiv): {rez['neaplicabile']}.", "",
          "## T8. Pe cauze (descriptiv)", "", "| Condiția | Cauza | Corecte / rulări |", "|---|---|---|"]
    for r in rez["pe_cauza"]:
        L.append(f"| {r['consilier']}/{r['conditie']} | {r['cauza']} | {r['corecte']} / {r['rulari']} |")
    c = rez["cost"]
    L += ["", "## T9. Costul API al fazei (din registrul apelurilor)", "",
          f"Cost cunoscut: {_n(c['sold']['cunoscut'], 4)} USD; rezervat incert: {_n(c['sold']['rezervat_incert'], 4)} "
          f"USD ({c['sold']['apeluri_incerte']} apeluri fără răspuns înregistrat).", "",
          "| Consilier/condiția | Cunoscut (USD) | Rezervat incert (USD) |", "|---|---|---|"]
    for k in sorted(set(c["pe_conditie_cunoscut"]) | set(c["pe_conditie_rezervat_incert"])):
        L.append(f"| {k} | {_n(c['pe_conditie_cunoscut'].get(k, 0), 4)} | "
                 f"{_n(c['pe_conditie_rezervat_incert'].get(k, 0), 4)} |")
    return "\n".join(L) + "\n"


def scoruri_pe_caz_csv(faza: str) -> str:
    """Anexa B: scorul fiecarui caz in fiecare conditie (corecte / rulari valide)."""
    cazuri = C.incarca_cazuri(faza)
    vc = _valide(C.citeste_jsonl(C.cale_consilier(faza)))
    coloane = [f"{c}/{k}" for c, ks in (("sonnet", C.CONDITII_SONNET), ("opus", C.CONDITII_OPUS)) for k in ks]
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    w.writerow(["caz", "familie", "distanta", "cauza", *coloane])
    for cid, cz in sorted(cazuri.items()):
        rand = [cid, cz["familie"], cz["clasa_distanta"], cz["cauza_corecta"]]
        for col in coloane:
            cons, cond = col.split("/")
            v = _valori(vc, cons, cond).get(cid, [])
            rand.append(f"{sum(v)}/{len(v)}" if v else "")
        w.writerow(rand)
    return buf.getvalue()


def _scrie(dosar: Path, rez: dict) -> None:
    C.scrie_json(dosar / "analiza.json", rez)
    C.scrie_atomic(dosar / "tabele_raport.md", tabele(rez))
    C.scrie_atomic(dosar / "scoruri_pe_caz.csv", scoruri_pe_caz_csv(rez["faza"]))


def _verificari() -> list[str]:
    pb = V.verifica_sums()
    if pb:
        return ["fisierele difera de versiunea inghetata:\n  " + "\n  ".join(pb)]
    pb = V.faza_incheiata("principal")
    if pb:
        return pb
    ok, probleme, _ = V.integritate("principal")
    return [] if ok else ["probleme de integritate:\n  " + "\n  ".join(probleme[:20])]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reproducere", default=None, help="dosar nou in care se refac tabelele, pentru comparare")
    a = ap.parse_args(argv)
    with C.Rezervare("analiza") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        oficial = C.REZULTATE / "principal"
        pb = _verificari()
        if pb:
            print("OPRIT: " + "; ".join(pb))
            return 2
        if a.reproducere:
            dosar = Path(a.reproducere)
            if dosar.exists() and any(dosar.iterdir()):
                print(f"OPRIT: {dosar} trebuie sa fie un dosar nou sau gol.")
                return 2
            _scrie(dosar, analizeaza("principal"))
            for nume in ("tabele_raport.md", "scoruri_pe_caz.csv", "analiza.json"):
                egal = (oficial / nume).exists() and C.sha256_fisier(oficial / nume) == C.sha256_fisier(dosar / nume)
                print(f"{nume}: {'identic' if egal else 'DIFERIT'} cu rezultatul oficial")
            return 0
        if (oficial / "analiza_incheiata.json").exists():
            print("OPRIT: analiza a fost deja executata; se ruleaza o singura data (pentru verificare: --reproducere).")
            return 2
        rez = analizeaza("principal")
        _scrie(oficial, rez)
        C.scrie_json(oficial / "analiza_incheiata.json", {
            "ora_utc": C.acum(), "sha256_manifest": V.sha_manifest(),
            "sha256_consilier": C.sha256_fisier(C.cale_consilier("principal")),
            "sha256_executor": C.sha256_fisier(C.cale_executor("principal")),
            "sha256_tabele": C.sha256_fisier(oficial / "tabele_raport.md")})
        for r_ in rez["confirmatorii"]:
            print(f"{r_['comparatie']}: {_pp(r_['estimare'])} pp {_ic(r_['ic95'])} -> {r_['verdict']}")
        print(f"Scris {oficial / 'tabele_raport.md'}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
