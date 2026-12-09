"""Simularea volumului (PROTOCOL 5; L21, L26, L36): ce verdicte sunt accesibile la volumul ales.

python scripts/simulare_volum.py [--seturi 400] [--b 1000]   -> rezultate/simulare_volum.json si .md

Presupuneri: fiecare caz are o probabilitate proprie de raspuns corect in fiecare conditie, trasa dintr-o
distributie logit-normala in jurul mediei scenariului (abaterea standard 1,0 pe scara logit, eterogenitatea
dintre cazuri), corelata intre conditii (aceeasi componenta a cazului, coeficient 0,5). Fiecare caz are 3 repetari
binomiale. Pe fiecare set simulat se aplica exact analiza din PROTOCOL 6 (bootstrap stratificat pe caz, regulile de
verdict cu pragul de 10 pp). Volumul simulat: 48 de cazuri (planul) si, pentru comparatie, 72 si 96.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import statistica as S  # noqa: E402

CLASE = ("scurta", "medie", "lunga")
# Scenariile: (nume, prima conditie pe clase de distanta, a doua conditie pe clase), probabilitati medii.
SCENARII = [
    ("A-C plauzibil (A slab la distante mari)", {"scurta": .90, "medie": .60, "lunga": .55}, .95),
    ("A-C mic (-8 pp)", {"scurta": .90, "medie": .86, "lunga": .85}, .95),
    ("A-C nul", .95, .95),
    ("D-C aproape egale (-2 pp)", .93, .95),
    ("Ap-A +10 pp", {"scurta": .92, "medie": .72, "lunga": .67}, {"scurta": .90, "medie": .60, "lunga": .55}),
    ("Ap-A nul", {"scurta": .90, "medie": .60, "lunga": .55}, {"scurta": .90, "medie": .60, "lunga": .55}),
]
SD_LOGIT = 1.0
RHO = 0.5


def logit(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def sigm(x):
    return 1 / (1 + math.exp(-x))


def _p(spec, clasa):
    return spec[clasa] if isinstance(spec, dict) else spec


def simuleaza_set(rng, n_cazuri, spec1, spec2, rep=C.REPETARI):
    straturi, x, y = {}, {}, {}
    pe_strat = n_cazuri // 6
    for fam in ("W", "J"):
        for cl in CLASE:
            s = f"{fam}-{cl}"
            straturi[s] = []
            for i in range(pe_strat):
                c = f"{s}-{i}"
                straturi[s].append(c)
                comun = rng.gauss(0, 1)
                u1 = math.sqrt(RHO) * comun + math.sqrt(1 - RHO) * rng.gauss(0, 1)
                u2 = math.sqrt(RHO) * comun + math.sqrt(1 - RHO) * rng.gauss(0, 1)
                p1 = sigm(logit(_p(spec1, cl)) + SD_LOGIT * u1)
                p2 = sigm(logit(_p(spec2, cl)) + SD_LOGIT * u2)
                x[c] = sum(rng.random() < p1 for _ in range(rep)) / rep
                y[c] = sum(rng.random() < p2 for _ in range(rep)) / rep
    return straturi, S.diferente(x, y)


def ruleaza(seturi: int, b: int) -> dict:
    rng = random.Random(C.SEED_SIMULARE)
    rez = {"presupuneri": {"sd_logit": SD_LOGIT, "rho": RHO, "repetari": C.REPETARI, "prag_pp": S.PRAG_PP,
                           "seturi": seturi, "b_bootstrap": b}, "scenarii": []}
    for nume, s1, s2 in SCENARII:
        for n in (48, 72, 96):
            verd, latimi = {}, []
            for k in range(seturi):
                straturi, d = simuleaza_set(rng, n, s1, s2)
                bs = S.bootstrap(d, straturi, b=b, seed=k + 1)
                v = S.verdict(bs["estimare"], bs["ic95"])
                verd[v] = verd.get(v, 0) + 1
                latimi.append(bs["ic95"][1] - bs["ic95"][0])
            latimi.sort()
            rez["scenarii"].append({"scenariu": nume, "n_cazuri": n, "verdicte": verd,
                                    "latime_ic_mediana_pp": round(latimi[len(latimi) // 2], 1)})
            print(f"{nume:45s} n={n:3d}  IC median {latimi[len(latimi)//2]:5.1f} pp  {verd}")
    return rez


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seturi", type=int, default=400)
    ap.add_argument("--b", type=int, default=1000)
    a = ap.parse_args()
    rez = ruleaza(a.seturi, a.b)
    rez["plan"] = {"n_cazuri_principal": len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"]),
                   "repetari": C.REPETARI}
    C.scrie_json(C.REZULTATE / "simulare_volum.json", rez)
    rand = ["| Scenariu | Cazuri | Lățimea mediană a IC (pp) | Verdicte (din %d seturi) |" % a.seturi, "|---|---|---|---|"]
    for s in rez["scenarii"]:
        v = "; ".join(f"{k}: {n}" for k, n in sorted(s["verdicte"].items()))
        rand.append(f"| {s['scenariu']} | {s['n_cazuri']} | {s['latime_ic_mediana_pp']} | {v} |")
    C.scrie_atomic(C.REZULTATE / "simulare_volum.md", "# Simularea volumului\n\n" + "\n".join(rand) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
