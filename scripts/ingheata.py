"""Inghetarea (PROTOCOL 8). Se ruleaza o singura data, din clona repo-ului (L28), dupa corectura unica,
mini-pilot (daca a fost nevoie) si repetitia generala.

python scripts/ingheata.py

Refuza daca: SHA256SUMS exista deja; repetitia generala nu a trecut pe codul curent (L48); pilotul (si mini-pilotul,
daca a rulat) nu sunt incheiate; fisa de verificare a pilotului e incompleta (L35); limitele de tokeni sau plafoanele
nu sunt marcate finale ori incalca regulile (L22, L42, L47); simularea volumului nu corespunde planului (L36); cazurile
sau planurile nu corespund generatoarelor. Apoi trece antetul protocolului la „inghetat” (L24) si scrie manifestul.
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
    # Pilotul si mini-pilotul.
    pb += [f"pilot: {m}" for m in V.faza_incheiata("pilot")]
    minipilot_rulat = C.cale_executor("minipilot").exists() or C.cale_consilier("minipilot").exists()
    if minipilot_rulat:
        pb += [f"mini-pilot: {m}" for m in V.faza_incheiata("minipilot")]
    for f in ("pilot",) + (("minipilot",) if minipilot_rulat else ()):
        ok, probleme, _ = V.integritate(f)
        if not ok:
            pb.append(f"integritatea fazei {f}: " + "; ".join(probleme[:5]))
    # Fisa de verificare de mana (L35).
    if not V.faza_incheiata("pilot"):
        pb += RP.verifica_fisa(C.REZULTATE / "pilot" / "fisa_verificare.csv", RP.fisa("pilot"))
    # Limitele de tokeni (L22): marcate finale si cel putin dublul celui mai lung raspuns observat.
    if not lmstudio.LIMITA_FINALA:
        pb.append("lmstudio.LIMITA_FINALA este False: fixeaza limitele de tokeni dupa pilot")
    if not R.PLAFON_FINAL:
        pb.append("ruleaza.PLAFON_FINAL este False: fixeaza plafonul si costurile maxime dupa pilot")
    if not any(m.startswith("pilot") for m in pb):
        faze = ("pilot",) + (("minipilot",) if minipilot_rulat else ())
        for f in faze:
            for x in C.citeste_jsonl(C.cale_executor(f)):
                if x["stare"] == "VALIDA" and x["model"] in C.MODELE_LOCALE:
                    t = x["rezultat"]["tokeni_completare"]
                    if lmstudio.MAX_TOKENS[x["sarcina"]] < 2 * t:
                        pb.append(f"limita {x['sarcina']} = {lmstudio.MAX_TOKENS[x['sarcina']]} < 2 x {t} "
                                  f"(cel mai lung raspuns, {x['id_rulare']}, faza {f})")
                        break
            # Costul maxim pe rulare cel putin cel observat (L42).
            for x in C.citeste_jsonl(C.cale_consilier(f)):
                if x["stare"] == "VALIDA" and x["rezultat"]["cost"] > R.cost_max(x["consilier"], x["conditie"]):
                    pb.append(f"costul maxim declarat pentru {x['consilier']}/{x['conditie']} e sub cel observat "
                              f"({x['rezultat']['cost']:.4f} USD, faza {f})")
                    break
    if R.PLAFON_USD["principal"] > 60:
        pb.append("plafonul rularii principale depaseste 60 USD (L47)")
    # Simularea volumului corespunde planului final (L36).
    sim = C.REZULTATE / "simulare_volum.json"
    if not sim.exists():
        pb.append("lipseste rezultate/simulare_volum.json")
    else:
        s = C.citeste_json(sim)
        n = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
        if s.get("plan") != {"n_cazuri_principal": n, "repetari": C.REPETARI}:
            pb.append("simularea volumului nu corespunde planului final: ruleaza scripts/simulare_volum.py")
    _ = api
    return pb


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
