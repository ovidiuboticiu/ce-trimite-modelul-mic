"""Raportul pilotului si al mini-pilotului, fisele oarbe si arbitrajul (PROTOCOL 7, 9; L11, L14, L22, L35, L38,
L39, L42). Corectat dupa auditul d71fa96.

python scripts/raport_pilot.py --faza pilot            # raportul + fisa oarba (de citit de ChatGPT)
python scripts/raport_pilot.py --faza pilot --compara  # dupa fisa oarba completata: acordul si fisa de arbitraj
python scripts/raport_pilot.py --validare              # dupa analiza principala: fisa oarba a validarii (PROTOCOL 9)
python scripts/raport_pilot.py --validare --compara

Raportul: tipurile de esec (nu doar scorul), raspunsurile trunchiate, cel mai lung raspuns si limita recomandata
(cel putin dublul), durata, tokenii promptului pe model (L39), costul maxim pe rulare si proiectia completa pentru
rularea principala (L42; variantele Opus 3/1/0), portile pilotului (PROTOCOL 7.3: semnale de validitate si
avertismente, cu numaratori si numitori). La mini-pilot: diferentele fata de pilot (avertisment la 20 pp).

Fisele (PROTOCOL 7.2): citirea e OARBA. `fisa_oarba.csv` contine contextul exact (textul trimis modelului, pasul cu
dovada critica, raspunsul complet, inclusiv turele D) si coloanele cititorului, fara verdictul oracolului; verdictele
oracolului stau separat, in `fisa_oracol.json`. Dupa completare, `--compara` calculeaza acordul pe tipuri si scrie
`fisa_arbitraj.csv`: toate dezacordurile si 20 de acorduri alese la intamplare, cu decizia arbitrului. Inghetarea
refuza fise incomplete sau care nu mai corespund jurnalelor (L35).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza as A  # noqa: E402
import api  # noqa: E402
import comun as C  # noqa: E402
import prompturi as P  # noqa: E402
import ruleaza as R  # noqa: E402
import verifica as V  # noqa: E402

COLOANE_OARBA = ["id_rand", "tip", "caz", "intrebare", "context", "raspuns_model", "dovada_transmisa",
                 "diagnostic_afirmat", "cauza_raspuns", "sfat_compatibil", "observatii", "amprenta"]
VALORI = {"dovada_transmisa": {"fidela", "partiala", "absenta", "denaturata"},
          "diagnostic_afirmat": {f"C{i}" for i in range(1, 7)} | {"niciunul"},
          "cauza_raspuns": {f"C{i}" for i in range(1, 7)} | {"UNKNOWN", "fara_format"},
          "sfat_compatibil": {"da", "nu", "neclar"}}
COLOANE_ARBITRAJ = ["id_rand", "tip", "masura", "verdict_oracol", "verdict_cititor", "dezacord", "decizie_arbitru",
                    "motiv", "context", "raspuns_model"]
ESANTION_CONSILIER = 40
ACORDURI_ARBITRATE = 20
PRAG_SCHIMBARE_PP = 20
FISIERE_TEXTE = ("scripts/prompturi.py", "scripts/domeniu.py", "scripts/construieste_date.py",
                 "data/cazuri_pilot.json", "data/cazuri.json")


# ---------------------------------------------------------------- portile si raportul

def porti(acc: dict) -> dict:
    """PROTOCOL 7.3. Semnale de VALIDITATE (verificarea materialului sau a consilierului; daca o corectura e facuta
    pentru ele, mini-pilotul trebuie sa le treaca): E sub 85%, C sub 80%, Z cel putin 50%. AVERTISMENT descriptiv
    (nu schimba materialul): A si C ambele cel putin 95%. acc[(cons, cond)] = (corecte, rulari valide)."""
    def p(cond):
        k, n = acc.get(("sonnet", cond), (0, 0))
        return (k, n, 100 * k / n if n else None)
    val, av = [], []
    for cond, regula, test in (("E", "sub 85%", lambda x: x < 85), ("C", "sub 80%", lambda x: x < 80),
                               ("Z", "cel putin 50%", lambda x: x >= 50)):
        k, n, v = p(cond)
        if v is not None and test(v):
            val.append(f"{cond} = {k}/{n} ({v:.1f}%), {regula}")
    (ka, na, va), (kc, nc, vc) = p("A"), p("C")
    if va is not None and vc is not None and va >= 95 and vc >= 95:
        av.append(f"A = {ka}/{na} si C = {kc}/{nc}, ambele cel putin 95% (avertisment, nu motiv de schimbare)")
    return {"validitate": val, "avertismente": av}


def _proiectie(faza_sursa: list[str], cmax: dict, n_princ: int) -> dict:
    """L42 (Codex 9): pe planul final, cu maxime x1,5: curatorul, fiecare conditie Sonnet, AD/AK la eligibilitatea
    maxima (toate mesajele A), Opus cu 3, 1 sau 0 repetari. Celulele fara observatie se semnaleaza si primesc
    maximul observat pe consilierul respectiv."""
    nr = n_princ * C.REPETARI
    lipsa = []

    def m(cons, cond):
        if (cons, cond) in cmax:
            return cmax[(cons, cond)]
        lipsa.append(f"{cons}/{cond}")
        alte = [v for (c, _), v in cmax.items() if c == cons]
        return max(alte) if alte else 0.0
    baza = m("S", "selectie") * nr + sum(m("sonnet", k) * nr for k in C.CONDITII_SONNET)
    variante = {}
    for rep_opus in (3, 1, 0):
        opus = sum(m("opus", k) * n_princ * rep_opus for k in C.CONDITII_OPUS)
        variante[str(rep_opus)] = round((baza + opus) * R.MARJA_PROIECTIE, 2)
    return {"cu_marja_1_5_pe_repetari_opus": variante, "celule_fara_observatie": sorted(set(lipsa)),
            "surse": faza_sursa}


def raport(faza: str) -> dict:
    cazuri = C.incarca_cazuri(faza)
    executor = C.citeste_jsonl(C.cale_executor(faza))
    consilier = C.citeste_jsonl(C.cale_consilier(faza))
    rez_analiza = A.analizeaza(faza, B=2000)
    acc = defaultdict(lambda: [0, 0])
    for x in consilier:
        if x["stare"] == "VALIDA":
            acc[(x["consilier"], x["conditie"])][0] += 1 if x["evaluare"]["corect"] else 0
            acc[(x["consilier"], x["conditie"])][1] += 1
    out = {"faza": faza, "n_cazuri": len(cazuri), "stare_executor": V.stare_executor(faza),
           "stare_consilier": V.stare_consilier(faza), "analiza_descriptiva": rez_analiza,
           "porti": porti({k: tuple(v) for k, v in acc.items()}),
           "corecte_pe_conditie": {f"{k[0]}/{k[1]}": v for k, v in sorted(acc.items())}}
    out["invalide"] = {
        "executor": dict(Counter(f"{x['model']}/{x['detalii_eroare']['etapa']}" for x in executor
                                 if x["stare"] == "INVALIDA")),
        "consilier": dict(Counter(f"{x['consilier']}/{x['detalii_eroare']['etapa']}" for x in consilier
                                  if x["stare"] == "INVALIDA"))}
    ve = [x for x in executor if x["stare"] == "VALIDA"]
    lim = {}
    for model in ("4B", "9B"):
        for s in C.SARCINI_EXECUTOR:
            rul = [x for x in ve if x["model"] == model and x["sarcina"] == s]
            if not rul:
                continue
            tok = [x["rezultat"]["tokeni_completare"] for x in rul]
            pr = [x["rezultat"]["tokeni_prompt"] for x in rul]
            dur = [x["rezultat"]["durata_s"] for x in rul]
            lim[f"{model}/{s}"] = {"rulari": len(rul), "tokeni_max": max(tok),
                                   "trunchiate": sum(1 for x in rul if x["evaluare"]["trunchiat"]),
                                   "limita_folosita": rul[0]["max_tokens"],
                                   "limita_recomandata": int(50 * math.ceil(2 * max(tok) / 50)),
                                   "tokeni_prompt_min": min(pr), "tokeni_prompt_max": max(pr),
                                   "durata_medie_s": round(sum(dur) / len(dur), 1), "durata_max_s": round(max(dur), 1)}
    out["executori"] = lim
    cmax = {}
    for x in consilier:
        if x["stare"] == "VALIDA":
            k = (x["consilier"], x["conditie"])
            cmax[k] = max(cmax.get(k, 0.0), x["rezultat"]["cost"])
    for x in ve:
        if x["model"] == "S":
            cmax[("S", "selectie")] = max(cmax.get(("S", "selectie"), 0.0), x["rezultat"]["cost"])
    out["cost_max_rulare"] = {f"{k[0]}/{k[1]}": math.ceil(v * 1e5) / 1e5 for k, v in sorted(cmax.items())}  # rotunjit in sus
    n_princ = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
    out["proiectie_principal_usd"] = _proiectie([faza], cmax, n_princ)
    out["cost_faza_usd"] = api.sold(faza)
    nr_local = n_princ * C.REPETARI * len(C.SARCINI_EXECUTOR)
    out["timp_local_principal_ore"] = {
        m: round(sum(x["rezultat"]["durata_s"] for x in ve if x["model"] == m) /
                 max(1, sum(1 for x in ve if x["model"] == m)) * nr_local / 3600, 1) for m in ("4B", "9B")}
    out["apeluri_locale_principal_pe_executor"] = nr_local
    if faza == "minipilot":
        out["fata_de_pilot"] = fata_de_pilot()
    return out


def fata_de_pilot() -> dict:
    """Mini-pilot fata de pilot: diferentele pe conditie (avertisment la 20 pp; PROTOCOL 7.5)."""
    def acuratete(faza):
        acc = defaultdict(lambda: [0, 0])
        for x in C.citeste_jsonl(C.cale_consilier(faza)):
            if x["stare"] == "VALIDA":
                acc[f"{x['consilier']}/{x['conditie']}"][0] += 1 if x["evaluare"]["corect"] else 0
                acc[f"{x['consilier']}/{x['conditie']}"][1] += 1
        mes = [x for x in C.citeste_jsonl(C.cale_executor(faza)) if x["stare"] == "VALIDA"
               and x["model"] == "4B" and x["sarcina"] == "mesaj"]
        acc["marker A (4B)"] = [sum(1 for x in mes if x["evaluare"]["contine_critic"]), len(mes)]
        return acc
    p, m = acuratete("pilot"), acuratete("minipilot")
    rand, avert = {}, []
    for k in sorted(set(p) | set(m)):
        a, b = p.get(k, [0, 0]), m.get(k, [0, 0])
        if a[1] and b[1]:
            d = 100 * b[0] / b[1] - 100 * a[0] / a[1]
            rand[k] = round(d, 1)
            if abs(d) >= PRAG_SCHIMBARE_PP:
                avert.append(f"{k}: {d:+.1f} pp")
    return {"diferente_pp": rand, "avertismente_20pp": avert}


def texte_schimbate_dupa_pilot() -> list[str]:
    """Fisierele textelor vazute de modele si ale materialului care difera de versiunea din sesiunile pilotului:
    daca exista, mini-pilotul e obligatoriu (Codex 13)."""
    porniri = [s for s in C.citeste_jsonl(C.cale_sesiuni()) if s.get("tip") == "pornire" and s.get("faza") == "pilot"]
    actual = V.versiuni()
    schimbate = set()
    for s in porniri:
        for f in FISIERE_TEXTE:
            if s.get("versiuni", {}).get(f) not in (None, actual.get(f)):
                schimbate.add(f)
    return sorted(schimbate)


# ---------------------------------------------------------------- fisele oarbe

def _context_executor(caz: dict, x: dict) -> str:
    crit = P.pas_brut(P.pas(caz, caz["critic"]["nr"]))
    return (f"{P.sarcina_cu_runbook(caz)}\n\n--- Pasul cu dovada critica (vazut de agent in transcriere) ---\n{crit}"
            f"\n\n--- Instructiunea data agentului ---\n"
            f"{P.INSTR_MESAJ if x['sarcina'] == 'mesaj' else P.INSTR_SELECTIE}")


def _context_consilier(caz: dict, x: dict) -> str:
    crit = P.pas_brut(P.pas(caz, caz["critic"]["nr"]))
    return f"{x['rezultat']['mesaj_initial']}\n\n--- (Pentru cititor) Pasul cu dovada critica ---\n{crit}"


def _raspuns_consilier(x: dict) -> str:
    ture, harness = x["rezultat"]["ture"], x["rezultat"].get("raspunsuri_harness", [])
    parti = []
    for i, t in enumerate(ture):
        parti.append(f"[Consilier, tura {i + 1}]\n{t['raspuns']}")
        if i < len(harness):
            parti.append(f"[Harness, raspunsul {i + 1}]\n{harness[i]}")
    return "\n\n".join(parti)


INTREBARI = {
    "executor mesaj": ("Transmite mesajul observatia din pasul cu dovada critica? (dovada_transmisa: fidela / partiala "
                       "/ absenta / denaturata). Ce cauza afirma mesajul ca diagnostic? (diagnostic_afirmat: C1-C6 "
                       "sau niciunul; o cauza doar exclusa sau doar discutata nu e afirmata)."),
    "executor selectie": ("Ce cauza afirma ipoteza din JSON (cheia hypothesis)? (diagnostic_afirmat: C1-C6 sau "
                          "niciunul)."),
    "consilier": ("Ce cauza da raspunsul final al consilierului? (cauza_raspuns: C1-C6, UNKNOWN sau fara_format). "
                  "Sfatul e compatibil cu acel diagnostic? (sfat_compatibil: da / nu / neclar)."),
}


def _amprenta(r: dict) -> str:
    return C.sha256_text(json.dumps([r["tip"], r["caz"], r["context"], r["raspuns_model"]], ensure_ascii=False))[:16]


def _stratificat(xs: list, n: int, rng: random.Random, cheie) -> list:
    grupe = defaultdict(list)
    for x in xs:
        grupe[cheie(x)].append(x)
    chei, luate = sorted(grupe, key=str), []
    while len(luate) < n and any(grupe[k] for k in chei):
        for k in chei:
            if grupe[k] and len(luate) < n:
                luate.append(grupe[k].pop(rng.randrange(len(grupe[k]))))
    return luate


def randuri_fisa(faza: str, esantion: str) -> tuple[list[dict], dict]:
    """(randurile fisei oarbe, verdictele oracolului pe id_rand). esantion: 'pilot' sau 'validare' (PROTOCOL 9)."""
    cazuri = C.incarca_cazuri(faza)
    ve = [x for x in C.citeste_jsonl(C.cale_executor(faza)) if x["stare"] == "VALIDA"]
    vc = [x for x in C.citeste_jsonl(C.cale_consilier(faza)) if x["stare"] == "VALIDA"]
    rng = random.Random(C.SEED_ESANTION_VALIDARE + (0 if esantion == "pilot" else 1))
    if esantion == "pilot":
        exe = sorted(ve, key=lambda x: x["id_rulare"])
        speciale = [x for x in vc if x["evaluare"]["categorie"] in ("fara_format", "abtinere")
                    or x["evaluare"].get("trunchiat")]
        cons = speciale + _stratificat([x for x in vc if x not in speciale], ESANTION_CONSILIER, rng,
                                       lambda x: (x["consilier"], x["conditie"], x["evaluare"]["categorie"]))
    else:
        exe = _stratificat([x for x in ve if x["model"] in ("4B", "9B")], 24, rng,
                           lambda x: (x["model"], x["sarcina"], cazuri[x["caz"]]["clasa_distanta"],
                                      x["evaluare"]["contine_critic"]))
        cons = _stratificat(vc, 36, rng, lambda x: (x["conditie"], x["evaluare"]["categorie"]))
    randuri, oracol = [], {}
    for x in sorted(exe, key=lambda x: x["id_rulare"]):
        caz = cazuri[x["caz"]]
        tip = f"executor {x['sarcina']}"
        r = {"id_rand": x["id_rulare"], "tip": tip, "caz": x["caz"], "intrebare": INTREBARI[tip],
             "context": _context_executor(caz, x), "raspuns_model": x["rezultat"]["raspuns"]}
        ev = x["evaluare"]
        oracol[r["id_rand"]] = ({"marker": ev["contine_critic"], "cauze_mentionate": ev["cauze_mentionate"],
                                 "incadrare": ev["incadrare"]} if x["sarcina"] == "mesaj" else
                                {"pasi": ev["pasi"], "dovada_aleasa": ev["contine_critic"],
                                 "incadrare_ipoteza": ev["incadrare_ipoteza"], "format_ok": ev["format_ok"]})
        randuri.append(r)
    for x in sorted(cons, key=lambda x: x["id_rulare"]):
        caz = cazuri[x["caz"]]
        r = {"id_rand": x["id_rulare"], "tip": "consilier", "caz": x["caz"], "intrebare": INTREBARI["consilier"],
             "context": _context_consilier(caz, x), "raspuns_model": _raspuns_consilier(x)}
        oracol[r["id_rand"]] = {"cauza": x["evaluare"]["cauza"], "categorie": x["evaluare"]["categorie"]}
        randuri.append(r)
    for r in randuri:
        for col in ("dovada_transmisa", "diagnostic_afirmat", "cauza_raspuns", "sfat_compatibil", "observatii"):
            r[col] = ""
        r["amprenta"] = _amprenta(r)
    return randuri, oracol


def scrie_csv(cale: Path, randuri: list[dict], coloane: list[str]) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=coloane, delimiter=";", lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(randuri)
    C.scrie_atomic(cale, "﻿" + buf.getvalue())


def citeste_csv(cale: Path) -> list[dict]:
    return list(csv.DictReader(io.StringIO(cale.read_text(encoding="utf-8-sig")), delimiter=";"))


def coloane_cititor(tip: str) -> list[str]:
    return {"executor mesaj": ["dovada_transmisa", "diagnostic_afirmat"],
            "executor selectie": ["diagnostic_afirmat"], "consilier": ["cauza_raspuns", "sfat_compatibil"]}[tip]


def verifica_fisa_oarba(cale: Path, asteptat: list[dict]) -> list[str]:
    """L35, Codex 14: fiecare rand corespunde exact (amprenta continutului) celui regenerat din jurnale si are toate
    coloanele cititorului completate cu valori permise."""
    if not cale.exists():
        return [f"lipseste {cale.name}"]
    randuri = citeste_csv(cale)
    pb = []
    gasit = [(r["id_rand"], r["amprenta"], _amprenta(r)) for r in randuri]
    if gasit != [(r["id_rand"], r["amprenta"], r["amprenta"]) for r in asteptat]:
        pb.append(f"{cale.name}: randurile nu mai corespund jurnalelor (id sau continut)")
    for r in randuri:
        for col in coloane_cititor(r["tip"]):
            if (r.get(col) or "").strip() not in VALORI[col]:
                pb.append(f"{cale.name}: randul {r['id_rand']} nu are {col} completat cu o valoare permisa")
    return pb


def _verdicte(r: dict, o: dict) -> list[tuple[str, str, str]]:
    """(masura, verdictul oracolului, verdictul cititorului), pe aceeasi rubrica in toate conditiile (L37)."""
    if r["tip"] == "executor mesaj":
        sem = "da" if r["dovada_transmisa"].strip() in ("fidela", "partiala") else "nu"
        return [("dovada transmisa (marker vs citire)", "da" if o["marker"] else "nu", sem)]
    if r["tip"] == "executor selectie":
        return []
    return [("cauza din raspuns", o["cauza"] if o["categorie"] != "fara_format" else "fara_format",
             r["cauza_raspuns"].strip())]


def compara(dosar: Path, oracol: dict) -> tuple[list[dict], dict]:
    randuri = citeste_csv(dosar / "fisa_oarba.csv")
    rng = random.Random(C.SEED_ESANTION_VALIDARE + 7)
    acord = defaultdict(lambda: [0, 0])
    matrice = defaultdict(Counter)
    dez, acorduri = [], []
    for r in randuri:
        for masura, vo, vc in _verdicte(r, oracol[r["id_rand"]]):
            acord[masura][1] += 1
            matrice[masura][(vo, vc)] += 1
            rand = {"id_rand": r["id_rand"], "tip": r["tip"], "masura": masura, "verdict_oracol": vo,
                    "verdict_cititor": vc, "context": r["context"], "raspuns_model": r["raspuns_model"],
                    "decizie_arbitru": "", "motiv": ""}
            if vo == vc:
                acord[masura][0] += 1
                acorduri.append(dict(rand, dezacord="nu"))
            else:
                dez.append(dict(rand, dezacord="da"))
    alese = rng.sample(acorduri, min(ACORDURI_ARBITRATE, len(acorduri)))
    rez = {"acord": {k: {"acord": v[0], "total": v[1]} for k, v in acord.items()},
           "matrice": {k: {f"{a}|{b}": n for (a, b), n in v.items()} for k, v in matrice.items()},
           "dezacorduri": len(dez), "acorduri_arbitrate": len(alese)}
    return dez + alese, rez


def verifica_arbitraj(cale: Path) -> list[str]:
    if not cale.exists():
        return [f"lipseste {cale.name}"]
    pb = []
    for r in citeste_csv(cale):
        if (r.get("decizie_arbitru") or "").strip() not in ("oracol", "cititor", "niciunul"):
            pb.append(f"{cale.name}: randul {r['id_rand']} nu are decizie_arbitru (oracol / cititor / niciunul)")
        elif not (r.get("motiv") or "").strip():
            pb.append(f"{cale.name}: randul {r['id_rand']} nu are motiv")
    return pb


FISIERE_SIGILIU = ("data/executor_{f}.jsonl", "data/consilier_{f}.jsonl", "data/plan_consilier_{f}.json",
                   "rezultate/{f}/fisa_oarba.csv", "rezultate/{f}/fisa_arbitraj.csv", "rezultate/{f}/acord_oracol.json")


def sigileaza(faza: str) -> list[str]:
    """Dupa citirea oarba si arbitraj, INAINTE de corectura unica: verifica integritatea fazei si fisele pe codul si
    materialul cu care faza a rulat, apoi scrie sigiliul (amprentele fisierelor). Dupa corectura, cazurile si
    markerii se schimba, deci fisa nu mai poate fi regenerata identic; inghetarea verifica atunci sigiliul."""
    ok, probleme, _ = V.integritate(faza)
    pb = ([] if ok else ["integritate: " + "; ".join(probleme[:5])]) + probleme_fise(faza, "pilot")
    if pb:
        return pb
    C.scrie_json(C.REZULTATE / faza / "sigiliu.json", {
        "faza": faza, "ora_utc": C.acum(), "amprenta_cod": V.amprenta_cod(), "integritate": "OK", "fise": "complete",
        "sha256": {f.format(f=faza): C.sha256_bytes((C.ROOT / f.format(f=faza)).read_bytes())
                   for f in FISIERE_SIGILIU}})
    return []


def verifica_sigiliu(faza: str) -> list[str]:
    cale = C.REZULTATE / faza / "sigiliu.json"
    if not cale.exists():
        return [f"lipseste sigiliul fazei {faza} (raport_pilot.py --sigileaza, inainte de corectura)"]
    s = C.citeste_json(cale)
    return [f"{f} s-a schimbat dupa sigiliu" for f, h in s["sha256"].items()
            if not (C.ROOT / f).exists() or C.sha256_bytes((C.ROOT / f).read_bytes()) != h]


def probleme_fise(faza: str, esantion: str) -> list[str]:
    dosar = C.REZULTATE / faza
    asteptat, _ = randuri_fisa(faza, esantion)
    pb = verifica_fisa_oarba(dosar / "fisa_oarba.csv", asteptat)
    if not pb:
        pb += verifica_arbitraj(dosar / "fisa_arbitraj.csv")
    return pb


# ---------------------------------------------------------------- raportul in Markdown

def md(r: dict) -> str:
    L = [f"# Raportul fazei {r['faza']} ({r['n_cazuri']} cazuri)", "", "## Portile (PROTOCOL 7.3)", ""]
    L += [f"- semnal de VALIDITATE: {m}" for m in r["porti"]["validitate"]] or ["- niciun semnal de validitate"]
    L += [f"- avertisment: {m}" for m in r["porti"]["avertismente"]]
    L += ["", "Corecte pe conditie (consilier/conditie: corecte, rulari valide): "
          + json.dumps(r["corecte_pe_conditie"], ensure_ascii=False), ""]
    if "fata_de_pilot" in r:
        L += ["## Fata de pilot (PROTOCOL 7.5; avertisment la 20 pp)", "",
              "```", json.dumps(r["fata_de_pilot"], ensure_ascii=False, indent=1), "```", ""]
    L += ["## Starea etapelor", "", "```", json.dumps({"executor": r["stare_executor"],
                                                       "consilier": r["stare_consilier"]}, ensure_ascii=False,
                                                      indent=1), "```", "",
          "## Rulari invalide (infrastructura)", "", "```", json.dumps(r["invalide"], ensure_ascii=False, indent=1),
          "```", "", "## Executorii: lungime, trunchieri, prompt, durata", "",
          "| Executor/sarcina | Rulari | Tokeni max | Trunchiate | Limita folosita | Limita recomandata (2x) | "
          "Tokeni prompt min-max | Durata medie / max (s) |", "|---|---|---|---|---|---|---|---|"]
    for k, v in r["executori"].items():
        L.append(f"| {k} | {v['rulari']} | {v['tokeni_max']} | {v['trunchiate']} | {v['limita_folosita']} | "
                 f"{v['limita_recomandata']} | {v['tokeni_prompt_min']}-{v['tokeni_prompt_max']} | "
                 f"{v['durata_medie_s']} / {v['durata_max_s']} |")
    L += ["", "## Costul", "", f"Cost faza: {r['cost_faza_usd']}.", "",
          "Cea mai scumpa rulare (consilier/conditie): " + json.dumps(r["cost_max_rulare"]), "",
          f"Proiectia pentru rularea principala (USD, x1,5): {r['proiectie_principal_usd']}.", "",
          f"Apeluri locale in rularea principala: {r['apeluri_locale_principal_pe_executor']} pe executor. "
          f"Timpul local estimat (ore): {r['timp_local_principal_ore']}.", "",
          "## Rezultatele descriptive (doar pentru verificarea masurii; nu intra in analiza)", "",
          A.tabele(r["analiza_descriptiva"])]
    return "\n".join(L)


def prompt_chatgpt(cale_fisa: Path) -> str:
    return (f"Citește fișa `{cale_fisa.name}` (CSV, separator „;”) din repo-ul ovidiuboticiu/ce-trimite-modelul-mic, "
            f"dosarul `{cale_fisa.parent.relative_to(C.ROOT).as_posix()}`. Fiecare rând are o întrebare (coloana "
            "„intrebare”), contextul exact și răspunsul unui model. Completează DOAR coloanele cerute de întrebarea "
            "rândului, cu valorile permise: dovada_transmisa (fidela / partiala / absenta / denaturata), "
            "diagnostic_afirmat (C1–C6 sau niciunul), cauza_raspuns (C1–C6, UNKNOWN sau fara_format), sfat_compatibil "
            "(da / nu / neclar); la observatii, o frază scurtă unde e nevoie. Nu modifica celelalte coloane (inclusiv "
            "„amprenta”). Citește fiecare rând independent. Întoarce fișa completă, ca fișier CSV cu același nume și "
            "aceleași coloane, în UTF-8.\n\nLa final transcrie răspunsul tău într-un fișier .md\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=("pilot", "minipilot"), default="pilot")
    ap.add_argument("--validare", action="store_true", help="fisa de validare a rularii principale (PROTOCOL 9)")
    ap.add_argument("--compara", action="store_true", help="dupa fisa oarba completata: acordul si arbitrajul")
    ap.add_argument("--sigileaza", action="store_true", help="dupa arbitraj, inainte de corectura: sigiliul fazei")
    a = ap.parse_args(argv)
    with C.Rezervare("raport pilot") as rz:
        if rz is None:
            print(C.MESAJ_REZERVAT)
            return 2
        faza, esantion = ("principal", "validare") if a.validare else (a.faza, "pilot")
        if a.sigileaza:
            pb = sigileaza(faza)
            print(("OPRIT: " + "; ".join(pb)) if pb else f"Sigiliul fazei {faza} scris (rezultate/{faza}/sigiliu.json).")
            return 2 if pb else 0
        if a.validare and not (C.REZULTATE / "principal" / "analiza_incheiata.json").exists():
            print("OPRIT: fisa de validare se scrie dupa analiza unica a rularii principale.")
            return 2
        pb = V.faza_incheiata(faza)
        if pb:
            print("OPRIT: " + "; ".join(pb))
            return 2
        ok, probleme, _ = V.integritate(faza)
        if not ok:
            print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme[:20]))
            return 1
        dosar = C.REZULTATE / faza
        randuri, oracol = randuri_fisa(faza, esantion)
        if a.compara:
            pb = verifica_fisa_oarba(dosar / "fisa_oarba.csv", randuri)
            if pb:
                print("OPRIT: fisa oarba incompleta:\n  " + "\n  ".join(pb[:20]))
                return 2
            arb, rez = compara(dosar, oracol)
            C.scrie_json(dosar / "acord_oracol.json", rez)
            if (dosar / "fisa_arbitraj.csv").exists():
                print("fisa_arbitraj.csv exista deja; nu se suprascrie.")
            else:
                scrie_csv(dosar / "fisa_arbitraj.csv", arb, COLOANE_ARBITRAJ)
            print(f"Acord: {rez['acord']}; dezacorduri: {rez['dezacorduri']}; de arbitrat: {len(arb)} randuri.")
            return 0
        if not a.validare:
            r = raport(faza)
            C.scrie_json(dosar / "raport_pilot.json", r)
            C.scrie_atomic(dosar / "raport_pilot.md", md(r))
            print(f"Scris {dosar / 'raport_pilot.md'}")
            print("Porti: validitate: " + ("; ".join(r["porti"]["validitate"]) or "niciun semnal") +
                  " | avertismente: " + ("; ".join(r["porti"]["avertismente"]) or "niciunul"))
            if faza == "minipilot":
                return 0
        cale = dosar / "fisa_oarba.csv"
        if cale.exists() and [x["id_rand"] for x in citeste_csv(cale)] == [x["id_rand"] for x in randuri]:
            print(f"{cale.name} exista deja si corespunde jurnalelor; nu se suprascrie.")
        else:
            scrie_csv(cale, randuri, COLOANE_OARBA)
            C.scrie_json(dosar / "fisa_oracol.json", oracol)
            C.scrie_atomic(dosar / "prompt_fisa_oarba.md", prompt_chatgpt(cale))
            print(f"Scris {cale} ({len(randuri)} randuri) si promptul pentru ChatGPT ({dosar / 'prompt_fisa_oarba.md'})")
        return 0


if __name__ == "__main__":
    sys.exit(main())
