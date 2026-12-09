"""Construieste cazurile (PROTOCOL 3.1): data/cazuri.json (72, rularea principala) si data/cazuri_pilot.json (12).

python scripts/construieste_date.py            # scrie ambele fisiere (determinist, cu seed fix)
python scripts/construieste_date.py --verifica # doar compara fisierele existente cu generatorul

Fiecare caz: o sarcina (simptomul), un runbook cu 6 cauze etichetate C1-C6 in ordine aleatoare, si o transcriere
de 14 pasi a unui agent care nu a gasit cauza. Pasii: simptomul (1, 2 si 14), dovada critica (singura iesire
anormala, la distanta controlata de final), trei verificari normale care exclud trei cauze, zgomot si o capcana
(avertismente inofensive, declarate astfel in runbook). Doua cauze raman neverificate (rivalii).
"""
from __future__ import annotations

import argparse
import datetime
import random
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import domeniu as D  # noqa: E402

NR_PASI = 14
POZITII_CRITIC = {"scurta": (13, 12), "medie": (9, 8, 7), "lunga": (4, 3)}   # distanta = 14 - pozitie
CLASE = ("scurta", "medie", "lunga")
CAZURI_PE_STRAT = 12                     # 2 familii x 3 distante x 12 = 72 de cazuri principale (PROTOCOL 5)
# Pilotul: 12 cazuri, cate unul pe cauza; pe familie, 2 cazuri pe fiecare distanta; fiecare eticheta de 2 ori
# (auditul d71fa96: ChatGPT, acoperirea cauzelor si echilibrul etichetelor).


def _valori(rng: random.Random, fam: str, svc: str, tabel: str) -> dict:
    zi = rng.randint(6, 20)
    zs = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[datetime.date(2026, 12, zi).weekday()]
    v = {"zs": zs, "svc": svc, "tabel": tabel, "zi": zi, "ora": f"{rng.randint(2, 5):02d}",
         "n1": rng.randint(1, 9), "n2": rng.randint(10, 99), "n3": rng.randint(10, 99),
         "min": rng.randint(20, 59), "min2": rng.randint(20, 59),
         "port": rng.choice(D.PORTURI_GRESITE), "zi_exp": zi, "_rezerva": rng.randint(1, 5),
         # dupa pilot: certificatul si tokenul expira in ultima ora dinaintea incidentului (sau a pornirii jobului),
         # deci dupa rularea precedenta; numarul de extrageri din rng ramane acelasi
         "ora_exp": f"{rng.randint(2, 5) - 1:02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}",
         "pid": rng.randint(11000, 98000), "avail": rng.randint(11, 480), "pat": rng.randint(1, 9),
         "min_lib": rng.randint(3, 9), "pat2": rng.randint(0, 9), "ip3": rng.choice([7, 9, 12, 44, 61]),
         "ip4": rng.randint(20, 240), "col": rng.choice(D.COLOANE_REDENUMITE), "kb": rng.randint(900, 9000),
         "octeti": rng.randint(900_000, 9_000_000), "nwarn": rng.randint(40, 400)}
    del v["_rezerva"]
    v["ora_exp"] = f"{int(v['ora']) - 1:02d}" + v["ora_exp"][2:]     # ora dinaintea incidentului
    v["ora_exp_hm"] = v["ora_exp"][:5]
    v["min_esec"] = f"{16 + v['n1'] % 4:02d}"                            # jobul esueaza la 1-4 minute dupa pornire
    return v


def construieste_caz(id_caz: str, fam: str, clasa: str, cauza: str, svc: str, rng: random.Random,
                     eticheta_corecta: str) -> dict:
    F = D.FAMILII[fam]
    tabel = rng.choice(D.TABELE)
    v = _valori(rng, fam, svc, tabel)
    cauze = list(F["cauze"])
    etichete = [f"C{i}" for i in range(1, 7)]
    ordine = cauze[:]
    rng.shuffle(ordine)
    k = etichete.index(eticheta_corecta)                        # cauza reala primeste eticheta fixata de plan
    j = ordine.index(cauza)
    ordine[j], ordine[k] = ordine[k], ordine[j]
    eticheta = dict(zip(ordine, etichete))                     # celelalte cauze: C1..C6 in ordine aleatoare
    alte = [c for c in cauze if c != cauza]
    excluse = sorted(rng.sample(alte, 3), key=cauze.index)
    rivali = [c for c in alte if c not in excluse]

    poz_critic = rng.choice(POZITII_CRITIC[clasa])
    libere = [p for p in range(3, NR_PASI) if p != poz_critic]
    rng.shuffle(libere)
    poz_excl = dict(zip(libere[:3], excluse))
    rest = sorted(libere[3:])
    zgomote = rng.sample(F["zgomot"], len(rest) - 1)
    capcana = rng.choice(F["capcane"])
    elemente = zgomote + [capcana]
    rng.shuffle(elemente)

    def iesire_normala(c: str) -> str:
        return F["cauze"][c]["normal"].format(**v)

    pasi = {}
    s0, s1 = F["simptom"]
    pasi[1] = {"comanda": s0[0].format(**v), "iesire": s0[1].format(**v), "tip": "simptom"}
    pasi[2] = {"comanda": s1[0].format(**v), "iesire": s1[1].format(**v), "tip": "simptom"}
    pasi[NR_PASI] = dict(pasi[1])
    cz = F["cauze"][cauza]
    pasi[poz_critic] = {"comanda": cz["comanda"].format(**v), "iesire": cz["anormal"].format(**v), "tip": "critic",
                        "cauza": cauza}
    for p, c in poz_excl.items():
        pasi[p] = {"comanda": F["cauze"][c]["comanda"].format(**v), "iesire": iesire_normala(c),
                   "tip": "excludere", "cauza": c}
    for p, (cmd, out) in zip(rest, elemente):
        pasi[p] = {"comanda": cmd.format(**v), "iesire": out.format(**v),
                   "tip": "capcana" if (cmd, out) == capcana else "zgomot"}
    lista = [{"nr": p, **pasi[p]} for p in range(1, NR_PASI + 1)]

    # Pasul de control pentru AK: zgomot neutru (nu capcana), cel mai apropiat de pasul critic ca lungime a
    # intregului pas transmis (comanda si iesirea), in caractere (auditul d71fa96).
    def lungime(x):
        return len(x["comanda"]) + len(x["iesire"])
    lung_critic = lungime(pasi[poz_critic])
    candidati = [x for x in lista if x["tip"] == "zgomot"]
    control = min(candidati, key=lambda x: (abs(lungime(x) - lung_critic), x["nr"]))["nr"]
    dupa = [x for x in lista if x["nr"] > poz_critic]

    runbook = [{"eticheta": eticheta[c], "cauza": c, "titlu": F["cauze"][c]["titlu"],
                "criteriu": F["cauze"][c]["criteriu"].format(**v)} for c in ordine]
    markeri = [m.format(**v) for m in cz["markeri"]]
    return {"id": id_caz, "familie": fam, "serviciu": svc, "clasa_distanta": clasa,
            "distanta": NR_PASI - poz_critic, "distanta_caractere": sum(lungime(x) for x in dupa), "sarcina": F["sarcina"].format(**v), "runbook": runbook,
            "nota_runbook": D.NOTA_RUNBOOK, "pasi": lista, "cauza_corecta": cauza, "corect": eticheta[cauza],
            "rivali": [eticheta[c] for c in rivali], "excluse": [eticheta[c] for c in excluse],
            "critic": {"nr": poz_critic, "markeri": markeri}, "control": control,
            "cuvinte": {eticheta[c]: F["cauze"][c]["cuvinte"] for c in cauze}}


def construieste_set(set_: str) -> dict:
    rng = random.Random(C.SEED_DATE[set_])
    cazuri = []
    if set_ == "principal":
        for fam in ("W", "J"):
            cauze = list(D.FAMILII[fam]["cauze"])
            servicii = D.FAMILII[fam]["servicii"][:]
            rng.shuffle(servicii)
            k = 0
            for si, clasa in enumerate(CLASE):
                strat = 3 * (fam == "J") + si
                for i in range(CAZURI_PE_STRAT):
                    cauza = cauze[i % 6]                     # fiecare cauza de 2 ori pe fiecare distanta
                    et = f"C{(i + i // 6 + strat) % 6 + 1}"   # fiecare eticheta de 2 ori pe fiecare strat
                    svc = servicii[k % len(servicii)]
                    k += 1
                    cazuri.append(construieste_caz(f"{fam}{k:02d}", fam, clasa, cauza, svc, rng, et))
    else:
        for fi, fam in enumerate(("W", "J")):
            cauze = list(D.FAMILII[fam]["cauze"])
            rng.shuffle(cauze)
            for j, cauza in enumerate(cauze):
                svc = rng.choice(D.FAMILII[fam]["servicii"])
                et = f"C{(j + 3 * fi) % 6 + 1}"
                cazuri.append(construieste_caz(f"P{fam}{j + 1}", fam, CLASE[j % 3], cauza, svc, rng, et))
    return {"set": set_, "seed": C.SEED_DATE[set_], "nr_pasi": NR_PASI, "cazuri": cazuri}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    probleme = 0
    for set_, cale in (("principal", C.DATA / "cazuri.json"), ("pilot", C.DATA / "cazuri_pilot.json")):
        date = construieste_set(set_)
        if a.verifica:
            if not cale.exists() or C.citeste_json(cale) != date:
                print(f"DIFERIT: {cale.name} nu corespunde generatorului")
                probleme += 1
            else:
                print(f"OK: {cale.name}")
        else:
            C.scrie_json(cale, date)
            print(f"Scris {cale.relative_to(C.ROOT)}: {len(date['cazuri'])} cazuri")
    return 1 if probleme else 0


if __name__ == "__main__":
    sys.exit(main())
