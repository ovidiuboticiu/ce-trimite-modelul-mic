"""Simularea volumului (PROTOCOL 5; L21, L26, L36): ce verdicte sunt accesibile la volumul ales. Corectata dupa
auditul d71fa96 (medii marginale calibrate, grila de diferente, sensibilitate, aceeasi statistica exacta).

python scripts/simulare_volum.py [--seturi 200]   -> rezultate/simulare_volum.json si .md

Presupuneri: fiecare caz are o probabilitate proprie de raspuns corect in fiecare conditie, trasa logit-normal
(abaterea standard SD pe scara logit = eterogenitatea dintre cazuri), corelata intre conditii (coeficientul RHO al
componentei comune a cazului). Centrul pe scara logit se CALIBREAZA, astfel incat media marginala a probabilitatii
sa fie exact cea a scenariului (altfel media logit-normala e trasa spre 50%). Fiecare caz are 3 repetari binomiale.
Pe fiecare set simulat se aplica exact analiza din PROTOCOL 6 (statistica.bootstrap, stratificat pe familie x
distanta, B = 1000 declarat aici pentru viteza; analiza reala foloseste 10.000; regulile de verdict cu pragul de
10 pp). Grila: a doua conditie (C) la 95% si la 70%, diferenta prima - a doua de la -20 la +20 pp, din 5 in 5
(doar unde ambele probabilitati sunt in (2%, 99%)). Sensibilitatea: SD 0,5 si 1,5; RHO 0,2 si 0,8, la diferentele
-10, -5 si 0 pp, cu C la 95%.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import statistica as S  # noqa: E402

CLASE = ("scurta", "medie", "lunga")
SD_LOGIT = 1.0
RHO = 0.5
B_SIMULARE = 1000
BAZE = (0.95, 0.70)
DIFERENTE_PP = (-20, -15, -10, -5, 0, 5, 10, 15, 20)
SENSIBILITATE = [{"sd": 0.5, "rho": RHO}, {"sd": 1.5, "rho": RHO}, {"sd": SD_LOGIT, "rho": 0.2},
                 {"sd": SD_LOGIT, "rho": 0.8}]
DIFERENTE_SENSIBILITATE = (-10, -5, 0)
# Cuadratura pentru media marginala a logit-normalei: puncte egal distantate pe [-8, 8], ponderate cu densitatea
# normala standard (eroare << 0,01 pp).
_GRILA = [(-8 + 16 * i / 1600) for i in range(1601)]
_PONDERI = [math.exp(-z * z / 2) for z in _GRILA]
_TOT = sum(_PONDERI)
_GH = [(z, w / _TOT) for z, w in zip(_GRILA, _PONDERI)]


def sigm(x):
    return 1 / (1 + math.exp(-x))


def medie_marginala(mu: float, sd: float) -> float:
    return sum(w * sigm(mu + sd * x) for x, w in _GH)


def calibreaza(p: float, sd: float) -> float:
    """Centrul logit mu pentru care E[sigm(mu + sd Z)] = p (bisectie)."""
    lo, hi = -15.0, 15.0
    for _ in range(80):
        m = (lo + hi) / 2
        if medie_marginala(m, sd) < p:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def simuleaza_set(rng, n_cazuri, mu1, mu2, sd, rho, rep=C.REPETARI):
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
                u1 = math.sqrt(rho) * comun + math.sqrt(1 - rho) * rng.gauss(0, 1)
                u2 = math.sqrt(rho) * comun + math.sqrt(1 - rho) * rng.gauss(0, 1)
                p1, p2 = sigm(mu1 + sd * u1), sigm(mu2 + sd * u2)
                x[c] = Fraction(sum(rng.random() < p1 for _ in range(rep)), rep)
                y[c] = Fraction(sum(rng.random() < p2 for _ in range(rep)), rep)
    return straturi, S.diferente(x, y)


def celula(rng, n, p1, p2, sd, rho, seturi, b) -> dict:
    mu1, mu2 = calibreaza(p1, sd), calibreaza(p2, sd)
    verd, latimi, est = {}, [], []
    for k in range(seturi):
        straturi, d = simuleaza_set(rng, n, mu1, mu2, sd, rho)
        bs = S.bootstrap(d, straturi, b, k + 1)
        v = S.verdict(bs["estimare"], bs["ic95"])
        verd[v] = verd.get(v, 0) + 1
        latimi.append(float(bs["ic95"][1] - bs["ic95"][0]))
        est.append(float(bs["estimare"]))
    latimi.sort()
    return {"p_prima": p1, "p_a_doua": p2, "diferenta_pp": round(100 * (p1 - p2)), "sd": sd, "rho": rho,
            "n_cazuri": n, "verdicte": verd, "latime_ic_mediana_pp": round(latimi[len(latimi) // 2], 1),
            "estimare_medie_pp": round(sum(est) / len(est), 2)}


def plan_simulare(n: int, seturi: int) -> dict:
    """Tot ce trebuie sa corespunda planului final (verificat de ingheata.py; Codex 13)."""
    return {"n_cazuri_principal": n, "repetari": C.REPETARI, "prag_pp": float(S.PRAG_PP), "b_bootstrap": B_SIMULARE,
            "seturi": seturi, "baze": list(BAZE), "diferente_pp": list(DIFERENTE_PP), "sd_logit": SD_LOGIT,
            "rho": RHO, "sensibilitate": SENSIBILITATE, "seed": C.SEED_SIMULARE}


def ruleaza(n: int, seturi: int) -> dict:
    rng = random.Random(C.SEED_SIMULARE)
    rez = {"plan": plan_simulare(n, seturi), "grila": [], "sensibilitate": []}
    for p2 in BAZE:
        for dpp in DIFERENTE_PP:
            p1 = p2 + dpp / 100
            if not (0.02 < p1 < 0.99):
                continue
            r = celula(rng, n, p1, p2, SD_LOGIT, RHO, seturi, B_SIMULARE)
            rez["grila"].append(r)
            print(f"C={p2:.2f} dif={dpp:+3d} pp  IC median {r['latime_ic_mediana_pp']:5.1f}  {r['verdicte']}")
    for s in SENSIBILITATE:
        for dpp in DIFERENTE_SENSIBILITATE:
            r = celula(rng, n, 0.95 + dpp / 100, 0.95, s["sd"], s["rho"], seturi, B_SIMULARE)
            rez["sensibilitate"].append(r)
            print(f"SD={s['sd']} rho={s['rho']} dif={dpp:+3d}  {r['verdicte']}")
    return rez


def _rand(r: dict, seturi: int) -> str:
    v = "; ".join(f"{k}: {round(100 * n / seturi)}%" for k, n in sorted(r["verdicte"].items()))
    return (f"| {100 * r['p_a_doua']:.0f}% | {r['diferenta_pp']:+d} | {r['sd']} | {r['rho']} | "
            f"{r['latime_ic_mediana_pp']} | {r['estimare_medie_pp']} | {v} |")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seturi", type=int, default=200)
    a = ap.parse_args(argv)
    n = len(C.citeste_json(C.DATA / "cazuri.json")["cazuri"])
    rez = ruleaza(n, a.seturi)
    C.scrie_json(C.REZULTATE / "simulare_volum.json", rez)
    cap = ["| C (a doua) | Diferența reală (pp) | SD | ρ | Lățimea mediană a IC (pp) | Estimarea medie (pp) | "
           "Verdicte (% din seturi) |", "|---|---|---|---|---|---|---|"]
    text = [f"# Simularea volumului ({n} cazuri, {C.REPETARI} repetări, {a.seturi} seturi, B = {B_SIMULARE})", "",
            "Mediile marginale sunt calibrate; verdictele urmează regulile din PROTOCOL 6.2 (prag 10 pp).", "",
            "## Grila", ""] + cap + [_rand(r, a.seturi) for r in rez["grila"]]
    text += ["", "## Sensibilitatea (C la 95%)", ""] + cap + [_rand(r, a.seturi) for r in rez["sensibilitate"]]
    C.scrie_atomic(C.REZULTATE / "simulare_volum.md", "\n".join(text) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
