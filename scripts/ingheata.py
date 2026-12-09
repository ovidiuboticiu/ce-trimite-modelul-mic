"""Inghetarea (PROTOCOL 8). Se ruleaza o singura data, din clona repo-ului (L28), dupa corectura unica,
mini-pilot (daca a fost nevoie) si repetitia generala.

python scripts/ingheata.py

Refuza daca: SHA256SUMS exista deja; repetitia generala nu a trecut pe codul curent (L48); pilotul nu e incheiat;
mini-pilotul lipseste desi textele vazute de modele sau materialul s-au schimbat dupa pilot ori pilotul a dat un
semnal de validitate (auditul d71fa96, Codex 13), sau mini-pilotul a rulat si nu e incheiat ori mai are semnale de
validitate; fisa oarba a pilotului sau arbitrajul ei sunt incomplete ori nu mai corespund jurnalelor (L35);
limitele de tokeni sau plafoanele nu sunt marcate finale ori incalca regulile (L22, L42, L47), inclusiv costul
maxim declarat al curatorului si proiectia totala a rularii principale fata de plafon; simularea volumului nu
corespunde planului final (L36); cazurile sau planurile nu corespund generatoarelor. Apoi trece antetul
protocolului la „inghetat” (L24) si scrie manifestul.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import lmstudio  # noqa: E402
import plan as PL  # noqa: E402
import simulare_volum as SV  # noqa: E402
import raport_pilot as RP  # noqa: E402
import ruleaza as R  # noqa: E402
import verifica as V  # noqa: E402

TAG = "v1.0-inghetat"
STARE_INGHETAT = f"**Stare:** înghețat, tag `{TAG}` (manifestul în `scripts/SHA256SUMS`)."
_RAND_STARE = re.compile(r"^\*\*Stare:\*\*.*$", re.MULTILINE)


def probleme_inghetare() -> list[str]:
    pb = []
    if C.SUMS.exists():
        return ["SHA256SUMS exista deja; inghetarea se face o singura data"]
    lipsa = [p.name for p in V.fisiere_inghetate() if not p.exists()]
    if lipsa:
        return ["lipsesc fisiere: " + ", ".join(lipsa)]
    # Materialul si planurile corespund generatoarelor.
    for set_, cale in (("principal", C.DATA / "cazuri.json"), ("pilot", C.DATA / "cazuri_pilot.json")):
        if C.citeste_json(cale) != G.construieste_set(set_):
            pb.append(f"{cale.name} nu corespunde generatorului")
    planuri = PL.construieste_toate()
    if any(C.citeste_json(C.cale_plan_executor(f)) != planuri[f] for f in C.FAZE):
        pb.append("planurile executorului nu corespund generatorului (ruleaza scripts/plan.py)")
    pb += PL.seeduri_verificate(planuri)
    # Repetitia generala (L48).
    rep = C.REZULTATE / "repetitie.json"
    if not rep.exists():
        pb.append("lipseste rezultate/repetitie.json: ruleaza scripts/repetitie.py (L48)")
    else:
        r = C.citeste_json(rep)
        if not r.get("trecuta"):
            pb.append("repetitia generala nu a trecut")
        elif r.get("amprenta_cod") != V.amprenta_cod():
            pb.append("repetitia generala a trecut pe alt cod decat cel curent: ruleaz-o din nou")
    # Pilotul si mini-pilotul (Codex 13).
    pb += [f"pilot: {m}" for m in V.faza_incheiata("pilot")]
    pilot_ok = not V.faza_incheiata("pilot")
    minipilot_rulat = C.cale_executor("minipilot").exists() or C.cale_consilier("minipilot").exists()
    if pilot_ok:
        schimbate = RP.texte_schimbate_dupa_pilot()
        semnale = RP.raport("pilot")["porti"]["validitate"]
        if (schimbate or semnale) and not minipilot_rulat:
            motiv = (["textele sau materialul s-au schimbat dupa pilot: " + ", ".join(schimbate)] if schimbate else []) \
                + (["semnale de validitate in pilot: " + "; ".join(semnale)] if semnale else [])
            pb.append("mini-pilotul e obligatoriu (" + " | ".join(motiv) + ")")
    if minipilot_rulat:
        pb += [f"mini-pilot: {m}" for m in V.faza_incheiata("minipilot")]
        if not V.faza_incheiata("minipilot"):
            sem = RP.raport("minipilot")["porti"]["validitate"]
            pb += [f"mini-pilot: semnal de validitate ramas: {m}" for m in sem]
    faze = ("pilot",) + (("minipilot",) if minipilot_rulat else ())
    sigilat = (C.REZULTATE / "pilot" / "sigiliu.json").exists()
    for f in faze:
        if f == "pilot" and sigilat:
            continue                       # verificat la sigiliu, pe codul si materialul cu care a rulat
        if not V.faza_incheiata(f):
            ok, probleme, _ = V.integritate(f)
            if not ok:
                pb.append(f"integritatea fazei {f}: " + "; ".join(probleme[:5]))
    # Fisa oarba si arbitrajul (L35; decizia autorului dupa audit). Dupa corectura unica, cazurile si markerii
    # s-au schimbat: fisa pilotului se verifica prin sigiliul scris inainte de corectura.
    if pilot_ok:
        pb += RP.verifica_sigiliu("pilot") if sigilat else RP.probleme_fise("pilot", "pilot")
    # Limitele de tokeni (L22): marcate finale si cel putin dublul celui mai lung raspuns observat.
    if not lmstudio.LIMITA_FINALA:
        pb.append("lmstudio.LIMITA_FINALA este False: fixeaza limitele de tokeni dupa pilot")
    if not R.PLAFON_FINAL:
        pb.append("ruleaza.PLAFON_FINAL este False: fixeaza plafonul si costurile maxime dupa pilot")
    for f in faze:
        if V.faza_incheiata(f):
            continue
        ex = C.citeste_jsonl(C.cale_executor(f))
        for s in C.SARCINI_EXECUTOR:
            rul = [x for x in ex if x["stare"] == "VALIDA" and x["model"] in C.MODELE_LOCALE and x["sarcina"] == s]
            if rul:
                x = max(rul, key=lambda x: x["rezultat"]["tokeni_completare"])
                t = x["rezultat"]["tokeni_completare"]
                if lmstudio.MAX_TOKENS[s] < 2 * t:
                    pb.append(f"limita {s} = {lmstudio.MAX_TOKENS[s]} < 2 x {t} (cel mai lung raspuns, "
                              f"{x['id_rulare']}, faza {f})")
        # Costul maxim declarat pe rulare cel putin cel observat (L42), inclusiv curatorul.
        observat = {}
        for x in C.citeste_jsonl(C.cale_consilier(f)):
            if x["stare"] == "VALIDA":
                k = (x["consilier"], x["conditie"])
                observat[k] = max(observat.get(k, 0.0), x["rezultat"]["cost"])
        for x in ex:
            if x["stare"] == "VALIDA" and x["model"] == "S":
                observat[("S", "selectie")] = max(observat.get(("S", "selectie"), 0.0), x["rezultat"]["cost"])
        for k, v in sorted(observat.items()):
            if v > R.cost_max(*k):
                pb.append(f"costul maxim declarat pentru {k[0]}/{k[1]} ({R.cost_max(*k):.4f}) e sub cel observat "
                          f"({v:.4f} USD, faza {f})")
    if R.PLAFON_USD["principal"] > 60:
        pb.append("plafonul rularii principale depaseste 60 USD (L47, exceptia din PROTOCOL 12)")
    proiectie = proiectie_principal()
    if proiectie > R.PLAFON_USD["principal"]:
        pb.append(f"proiectia totala a rularii principale ({proiectie:.2f} USD, cu repetarile Opus = "
                  f"{C.REPETARI_OPUS}) depaseste plafonul ({R.PLAFON_USD['principal']} USD): scade REPETARI_OPUS "
                  "(3 -> 1 -> 0, PROTOCOL 5)")
    # Simularea volumului corespunde planului final (L36).
    sim = C.REZULTATE / "simulare_volum.json"
    if not sim.exists():
        pb.append("lipseste rezultate/simulare_volum.json")
    else:
        s = C.citeste_json(sim)
        n = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
        p = s.get("plan") or {}
        if p != SV.plan_simulare(n, p.get("seturi", 0)) or p.get("seturi", 0) < 200:
            pb.append("simularea volumului nu corespunde planului final: ruleaza scripts/simulare_volum.py")
    _ = api
    return pb


def proiectie_principal() -> float:
    """Costul maxim al rularii principale pe planul final (x1,5): curatorul, toate conditiile Sonnet (AD si AK la
    eligibilitatea maxima: toate mesajele A), Opus cu REPETARI_OPUS repetari (Codex 9)."""
    n = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
    pe_rep = R.cost_max("S", "selectie") + sum(R.cost_max("sonnet", k) for k in C.CONDITII_SONNET)
    opus = sum(R.cost_max("opus", k) for k in C.CONDITII_OPUS)
    return (n * C.REPETARI * pe_rep + n * C.REPETARI_OPUS * opus) * R.MARJA_PROIECTIE


def actualizeaza_antet() -> bool:
    p = C.ROOT / "PROTOCOL.md"
    text = p.read_text(encoding="utf-8")
    if len(_RAND_STARE.findall(text)) != 1:
        return False
    C.scrie_atomic(p, _RAND_STARE.sub(lambda _: STARE_INGHETAT, text, count=1))
    return True


def ingheata() -> int:
    pb = probleme_inghetare()
    if pb:
        print("OPRIT:\n  " + "\n  ".join(pb))
        return 2
    if not actualizeaza_antet():
        print("OPRIT: PROTOCOL.md trebuie sa aiba exact un rand „**Stare:**”.")
        return 2
    C.scrie_atomic(C.SUMS, V.text_manifest())
    print(f"Antetul protocolului: {STARE_INGHETAT}")
    print(f"Scris {C.SUMS.relative_to(C.ROOT)}; SHA-256 al manifestului: {V.sha_manifest()}")
    print(f"Urmeaza: commit, apoi tagul Git {TAG}, inainte de prima rulare principala.")
    return 0


def main() -> int:
    with C.Rezervare("inghetare") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return ingheata()


if __name__ == "__main__":
    sys.exit(main())
