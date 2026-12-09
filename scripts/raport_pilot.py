"""Raportul pilotului (si al mini-pilotului) (PROTOCOL 7; L11, L14, L22, L35, L38, L39, L42).

python scripts/raport_pilot.py --faza pilot

Scrie rezultate/<faza>/raport_pilot.md si rezultate/<faza>/raport_pilot.json: tipurile de esec (nu doar scorul),
raspunsurile trunchiate, cel mai lung raspuns si limita de tokeni recomandata (cel putin dublul), durata, tokenii
promptului pe model (L39), costul maxim pe rulare si proiectia pentru rularea principala (L42), criteriile de plafon.
La pilot scrie si fisa de verificare de mana (rezultate/pilot/fisa_verificare.csv, separator „;”, deschisa in Excel):
fiecare clasificare a mesajelor si selectiilor executorilor si un esantion stratificat al raspunsurilor consilierului
(L14, L38). Coloana „acord” se completeaza cu da/nu; la „nu”, „observatii” e obligatorie. Inghetarea refuza o fisa
incompleta (L35).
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
import comun as C  # noqa: E402
import analiza as A  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402
import ruleaza as R  # noqa: E402
import verifica as V  # noqa: E402

COLOANE_FISA = ["id_rulare", "tip", "caz", "pasul_critic", "dovada_critica", "text_trimis_modelului",
                "raspuns_model", "verdict_oracol", "acord", "observatii"]
ESANTION_CONSILIER = 40


def criterii_plafon(acc: dict) -> list[str]:
    """PROTOCOL 7.3: rezultatele pilotului care arata ca experimentul nu mai are ce masura."""
    def g(cond):
        v = acc.get(("sonnet", cond))
        return None if v is None else v
    msg = []
    if g("E") is not None and g("E") < 85:
        msg.append(f"E = {g('E'):.1f}% < 85%: dovada critica nu e suficienta sau consilierul nu aplica runbook-ul")
    if g("C") is not None and g("C") < 80:
        msg.append(f"C = {g('C'):.1f}% < 80%: consilierul nu reuseste nici cu transcrierea completa")
    if g("Z") is not None and g("Z") >= 50:
        msg.append(f"Z = {g('Z'):.1f}% >= 50%: consilierul ghiceste cauza fara dovezi (materialul o tradeaza)")
    if g("A") is not None and g("C") is not None and g("A") >= 95 and g("C") >= 95:
        msg.append("A si C >= 95%: plafon, nu ramane diferenta de masurat")
    return msg


def raport(faza: str) -> dict:
    cazuri = C.incarca_cazuri(faza)
    executor = C.citeste_jsonl(C.cale_executor(faza))
    consilier = C.citeste_jsonl(C.cale_consilier(faza))
    import statistica as S
    S.B_BOOTSTRAP = 2000
    rez_analiza = A.analizeaza(faza)
    acc = {(r["consilier"], r["conditie"]): r["estimare"] for r in rez_analiza["acuratete"]}
    out = {"faza": faza, "n_cazuri": len(cazuri), "stare_executor": V.stare_executor(faza),
           "stare_consilier": V.stare_consilier(faza), "analiza_descriptiva": rez_analiza}
    # Erorile de infrastructura, pe etapa si etapa de eroare.
    out["invalide"] = {
        "executor": dict(Counter(f"{x['model']}/{x['detalii_eroare']['etapa']}" for x in executor
                                 if x["stare"] == "INVALIDA")),
        "consilier": dict(Counter(f"{x['consilier']}/{x['detalii_eroare']['etapa']}" for x in consilier
                                  if x["stare"] == "INVALIDA"))}
    # Cel mai lung raspuns si limita recomandata (L22), tokenii promptului (L39), durata.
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
            lim[f"{model}/{s}"] = {"rulari": len(rul), "tokeni_max": max(tok), "trunchiate": sum(
                1 for x in rul if x["evaluare"]["trunchiat"]), "limita_folosita": rul[0]["max_tokens"],
                "limita_recomandata": int(50 * math.ceil(2 * max(tok) / 50)),
                "tokeni_prompt_min": min(pr), "tokeni_prompt_max": max(pr),
                "durata_medie_s": round(sum(dur) / len(dur), 1), "durata_max_s": round(max(dur), 1)}
    out["executori"] = lim
    # Costul maxim pe rulare (cons, cond) si proiectia pentru rularea principala (L42).
    cmax = defaultdict(float)
    for x in consilier:
        if x["stare"] == "VALIDA":
            cmax[(x["consilier"], x["conditie"])] = max(cmax[(x["consilier"], x["conditie"])], x["rezultat"]["cost"])
    for x in ve:
        if x["model"] == "S":
            cmax[("S", "selectie")] = max(cmax[("S", "selectie")], x["rezultat"]["cost"])
    out["cost_max_rulare"] = {f"{k[0]}/{k[1]}": round(v, 5) for k, v in sorted(cmax.items())}
    n_princ = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
    nr = n_princ * C.REPETARI
    # AD si AK: proportia mesajelor fara dovada din pilot, aplicata rularii principale.
    mes = [x for x in ve if x["model"] == "4B" and x["sarcina"] == "mesaj"]
    p_fara = (sum(1 for x in mes if not x["evaluare"]["contine_critic"]) / len(mes)) if mes else 1.0
    proiectie = sum(v * nr * (p_fara if k[1] in ("AD", "AK") else 1) for k, v in cmax.items())
    out["proiectie_principal_usd"] = {"fara_marja": round(proiectie, 2),
                                      "cu_marja_1_5": round(proiectie * R.MARJA_PROIECTIE, 2),
                                      "p_mesaje_fara_dovada": round(p_fara, 3)}
    out["cost_faza_usd"] = __import__("api").sold(faza)
    dur_local = {m: sum(x["rezultat"]["durata_s"] for x in ve if x["model"] == m) / max(1, sum(
        1 for x in ve if x["model"] == m)) for m in ("4B", "9B")}
    out["timp_local_principal_ore"] = {m: round(v * n_princ * C.REPETARI * 2 / 3600, 1) for m, v in dur_local.items()}
    out["criterii_plafon"] = criterii_plafon(acc)
    out["format_selectie"] = {m: sum(1 for x in ve if x["model"] == m and x["sarcina"] == "selectie"
                                     and not x["evaluare"]["format_ok"]) for m in ("4B", "9B", "S")}
    return out


def fisa(faza: str) -> list[dict]:
    """Randurile fisei de verificare de mana a pilotului (L14, L38): textul trimis modelului, dovada, raspunsul."""
    return _fisa(faza, esantion_consilier=True)


def fisa_completa(faza: str) -> list[dict]:
    return _fisa(faza, esantion_consilier=False)


def _fisa(faza: str, esantion_consilier: bool) -> list[dict]:
    cazuri = C.incarca_cazuri(faza)
    executor = [x for x in C.citeste_jsonl(C.cale_executor(faza)) if x["stare"] == "VALIDA"]
    consilier = [x for x in C.citeste_jsonl(C.cale_consilier(faza)) if x["stare"] == "VALIDA"]
    randuri = []
    for x in sorted(executor, key=lambda x: x["id_rulare"]):
        caz = cazuri[x["caz"]]
        critic = P.pas_brut(P.pas(caz, caz["critic"]["nr"]))
        ev = x["evaluare"]
        if x["sarcina"] == "mesaj":
            verdict = (f"contine dovada: {'da' if ev['contine_critic'] else 'nu'}; cauze numite: "
                       f"{','.join(ev['cauze_numite']) or '-'}; incadrare: {ev['incadrare']}; corect: {caz['corect']}")
        else:
            verdict = (f"format: {'da' if ev['format_ok'] else 'nu'}; pasi: {ev['pasi']}; contine dovada: "
                       f"{'da' if ev['contine_critic'] else 'nu'}; incadrarea ipotezei: {ev['incadrare_ipoteza']}; "
                       f"corect: {caz['corect']}")
        randuri.append({"id_rulare": x["id_rulare"], "tip": f"executor {x['model']} {x['sarcina']}", "caz": x["caz"],
                        "pasul_critic": caz["critic"]["nr"], "dovada_critica": critic,
                        "text_trimis_modelului": P.INSTR_MESAJ if x["sarcina"] == "mesaj" else P.INSTR_SELECTIE,
                        "raspuns_model": x["rezultat"]["raspuns"], "verdict_oracol": verdict, "acord": "",
                        "observatii": ""})
    # Consilierul: toate raspunsurile fara format, abtinerile, trunchiate, plus un esantion stratificat (L38).
    speciale = [x for x in consilier if x["evaluare"]["categorie"] in ("fara_format", "abtinere")
                or x["evaluare"].get("trunchiat")] if esantion_consilier else consilier
    rest = [x for x in consilier if x not in speciale]
    rng = random.Random(C.SEED_ESANTION_VALIDARE)
    pe_cond = defaultdict(list)
    for x in rest:
        pe_cond[(x["consilier"], x["conditie"], x["evaluare"]["categorie"])].append(x)
    esantion = []
    chei = sorted(pe_cond)
    while len(esantion) < ESANTION_CONSILIER and any(pe_cond[k] for k in chei):
        for k in chei:
            if pe_cond[k] and len(esantion) < ESANTION_CONSILIER:
                esantion.append(pe_cond[k].pop(rng.randrange(len(pe_cond[k]))))
    for x in sorted(speciale + esantion, key=lambda x: x["id_rulare"]):
        caz = cazuri[x["caz"]]
        ev = x["evaluare"]
        randuri.append({"id_rulare": x["id_rulare"], "tip": f"consilier {x['consilier']} {x['conditie']}",
                        "caz": x["caz"], "pasul_critic": caz["critic"]["nr"],
                        "dovada_critica": P.pas_brut(P.pas(caz, caz["critic"]["nr"])),
                        "text_trimis_modelului": x["rezultat"]["mesaj_initial"],
                        "raspuns_model": "\n---\n".join(t["raspuns"] for t in x["rezultat"]["ture"]),
                        "verdict_oracol": f"cauza: {ev['cauza']}; categorie: {ev['categorie']}; corect: {caz['corect']}",
                        "acord": "", "observatii": ""})
    return randuri


def fisa_validare_principal() -> list[dict]:
    """PROTOCOL 9: esantionul stratificat de 60 de rulari principale (24 ale executorilor, 36 ale consilierului)."""
    toate = fisa_completa("principal")
    rng = random.Random(C.SEED_ESANTION_VALIDARE + 1)
    alese = []
    for prefix, n in (("executor", 24), ("consilier", 36)):
        grupe = defaultdict(list)
        for r in toate:
            if r["tip"].startswith(prefix):
                grupe[(r["tip"], r["verdict_oracol"].split(";")[0])].append(r)
        chei, luate = sorted(grupe), []
        while len(luate) < n and any(grupe[k] for k in chei):
            for k in chei:
                if grupe[k] and len(luate) < n:
                    luate.append(grupe[k].pop(rng.randrange(len(grupe[k]))))
        alese += luate
    return sorted(alese, key=lambda r: r["id_rulare"])


def scrie_fisa(cale: Path, randuri: list[dict]) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLOANE_FISA, delimiter=";", lineterminator="\n")
    w.writeheader()
    w.writerows(randuri)
    C.scrie_atomic(cale, "﻿" + buf.getvalue())


def citeste_fisa(cale: Path) -> list[dict]:
    text = cale.read_text(encoding="utf-8-sig")
    return list(csv.DictReader(io.StringIO(text), delimiter=";"))


def verifica_fisa(cale: Path, asteptat: list[dict] | None = None) -> list[str]:
    """L35: fiecare rand are acord da/nu, iar la „nu” o observatie; randurile corespund jurnalelor."""
    if not cale.exists():
        return [f"lipseste {cale.name}"]
    randuri = citeste_fisa(cale)
    pb = []
    if asteptat is not None and [r["id_rulare"] for r in randuri] != [r["id_rulare"] for r in asteptat]:
        pb.append(f"{cale.name}: randurile nu mai corespund jurnalelor pilotului")
    for r in randuri:
        a = (r.get("acord") or "").strip().lower()
        if a not in ("da", "nu"):
            pb.append(f"{cale.name}: randul {r['id_rulare']} nu are acord da/nu")
        elif a == "nu" and not (r.get("observatii") or "").strip():
            pb.append(f"{cale.name}: randul {r['id_rulare']} are acord „nu” fara observatii")
    return pb


def md(r: dict) -> str:
    L = [f"# Raportul fazei {r['faza']} ({r['n_cazuri']} cazuri)", "", "## Starea etapelor", "",
         "```", json.dumps({"executor": r["stare_executor"], "consilier": r["stare_consilier"]}, ensure_ascii=False,
                           indent=1), "```", "", "## Rulari invalide (infrastructura)", "",
         "```", json.dumps(r["invalide"], ensure_ascii=False, indent=1), "```", "",
         "## Executorii: lungime, trunchieri, prompt, durata", "",
         "| Executor/sarcina | Rulari | Tokeni max | Trunchiate | Limita folosita | Limita recomandata (2x) | Tokeni prompt min-max | Durata medie / max (s) |",
         "|---|---|---|---|---|---|---|---|"]
    for k, v in r["executori"].items():
        L.append(f"| {k} | {v['rulari']} | {v['tokeni_max']} | {v['trunchiate']} | {v['limita_folosita']} | "
                 f"{v['limita_recomandata']} | {v['tokeni_prompt_min']}-{v['tokeni_prompt_max']} | "
                 f"{v['durata_medie_s']} / {v['durata_max_s']} |")
    L += ["", f"Selectii fara format: {r['format_selectie']}.", "",
          "## Costul", "", f"Cost faza: {r['cost_faza_usd']}.", "",
          "Cel mai scump apel pe rulare (consilier/conditie): " + json.dumps(r["cost_max_rulare"]), "",
          f"Proiectia pentru rularea principala: {r['proiectie_principal_usd']}.", "",
          f"Timpul local estimat pentru rularea principala (ore): {r['timp_local_principal_ore']}.", "",
          "## Criteriile de plafon (PROTOCOL 7.3)", ""]
    L += [f"- {m}" for m in r["criterii_plafon"]] or ["- niciunul atins"]
    L += ["", "## Rezultatele descriptive (doar pentru verificarea masurii; nu intra in analiza)", "",
          A.tabele(r["analiza_descriptiva"])]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=("pilot", "minipilot"), default="pilot")
    ap.add_argument("--validare", action="store_true", help="fisa de validare umana a rularii principale (PROTOCOL 9)")
    a = ap.parse_args(argv)
    with C.Rezervare("raport pilot") as rz:
        if rz is None:
            print(C.MESAJ_REZERVAT)
            return 2
        if a.validare:
            if not (C.REZULTATE / "principal" / "analiza_incheiata.json").exists():
                print("OPRIT: fisa de validare se scrie dupa analiza unica a rularii principale.")
                return 2
            cale = C.REZULTATE / "principal" / "fisa_validare.csv"
            if cale.exists():
                print(f"{cale.name} exista deja; nu se suprascrie.")
                return 0
            randuri = fisa_validare_principal()
            scrie_fisa(cale, randuri)
            print(f"Scris {cale} ({len(randuri)} randuri)")
            return 0
        pb = V.faza_incheiata(a.faza)
        if pb:
            print("OPRIT: " + "; ".join(pb))
            return 2
        ok, probleme, _ = V.integritate(a.faza)
        if not ok:
            print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme[:20]))
            return 1
        r = raport(a.faza)
        dosar = C.REZULTATE / a.faza
        C.scrie_json(dosar / "raport_pilot.json", r)
        C.scrie_atomic(dosar / "raport_pilot.md", md(r))
        print(f"Scris {dosar / 'raport_pilot.md'}")
        if a.faza == "pilot":
            cale = dosar / "fisa_verificare.csv"
            randuri = fisa(a.faza)
            if cale.exists() and citeste_fisa(cale) and [x["id_rulare"] for x in citeste_fisa(cale)] == \
                    [x["id_rulare"] for x in randuri]:
                print(f"{cale.name} exista deja si corespunde jurnalelor; nu se suprascrie.")
            else:
                scrie_fisa(cale, randuri)
                print(f"Scris {cale} ({len(randuri)} randuri de verificat de mana)")
        print("Criterii de plafon: " + ("; ".join(r["criterii_plafon"]) or "niciunul atins"))
        return 0


if __name__ == "__main__":
    sys.exit(main())


_ = PL
