"""Statistica comuna analizei, simularii volumului si raportului pilotului (PROTOCOL 5, 6).

Unitatea de analiza si de bootstrap este CAZUL: repetarile aceluiasi caz nu sunt observatii independente.
Pentru fiecare caz si conditie, scorul este proportia raspunsurilor corecte din repetarile valide. Diferenta dintre
doua conditii se calculeaza pe cazurile cu cel putin o repetare valida in ambele (perechi pe caz), ca medie a
diferentelor pe caz. Bootstrapul e stratificat pe familie x clasa de distanta (6 straturi a cate 12 cazuri): fiecare
replica trage, cu inlocuire, cate atatea cazuri din fiecare strat cate are stratul in plan.

Aritmetica e EXACTA (fractii), inclusiv comparatiile cu pragul: o medie de exact +10 pp nu devine 9,999…
(auditul d71fa96, Codex 15). Numarul de replici se transmite explicit si se consemneaza in rezultat (Codex 19).
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

PRAG_PP = 10
B_BOOTSTRAP = 10_000


def scor_pe_caz(valori: dict[str, list[int]]) -> dict[str, Fraction]:
    """valori[caz] = lista 0/1 (repetarile valide) -> proportia pe caz; cazurile fara repetari valide lipsesc."""
    return {c: Fraction(sum(v), len(v)) for c, v in valori.items() if v}


def diferente(x: dict, y: dict) -> dict[str, Fraction]:
    return {c: x[c] - y[c] for c in x if c in y}


def media(d: dict, cazuri: list[str]) -> Fraction | None:
    xs = [d[c] for c in cazuri if c in d]
    return 100 * sum(xs, Fraction(0)) / len(xs) if xs else None


def percentile(xs: list) -> list | None:
    if not xs:
        return None
    s = sorted(xs)
    return [s[int(0.025 * (len(s) - 1))], s[int(round(0.975 * (len(s) - 1)))]]


def bootstrap(d: dict, straturi: dict[str, list[str]], b: int, seed: int) -> dict:
    """d[caz] = valoare pe caz (scor sau diferenta). straturi = cazurile planificate ale fiecarui strat.
    Intoarce estimarea (pp), IC 95% percentil, numarul de cazuri cu valoare, replicile si semnalul de IC degenerat
    (toate valorile egale: intervalul are latime zero, deci nu descrie incertitudinea; ChatGPT I11)."""
    toate = [c for s in sorted(straturi) for c in straturi[s]]
    est = media(d, toate)
    n = sum(1 for c in toate if c in d)
    if est is None:
        return {"estimare": None, "ic95": None, "n": 0, "b": b, "replici_neestimabile": b, "ic_degenerat": False}
    # Exact si rapid: valorile pe caz au numitori mici; se lucreaza cu intregi la numitorul comun L.
    L = math.lcm(*(Fraction(v).denominator for v in d.values()))
    intregi = {c: int(Fraction(v) * L) for c, v in d.items()}
    rng = random.Random(seed)
    reps, neest = [], 0
    for _ in range(b):
        es = [rng.choice(straturi[s]) for s in sorted(straturi) for _ in straturi[s]]
        vals = [intregi[c] for c in es if c in intregi]
        if not vals:
            neest += 1
        else:
            reps.append(Fraction(100 * sum(vals), len(vals) * L))
    ic = percentile(reps)
    return {"estimare": est, "ic95": ic, "n": n, "b": b, "replici_neestimabile": neest,
            "ic_degenerat": bool(ic) and ic[0] == ic[1]}


def verdict(est, ic, prag=PRAG_PP) -> str:
    """Regulile de verdict, in ordinea aplicarii (PROTOCOL 6.2). Simetrice; limite stricte; valori exacte."""
    if est is None or ic is None:
        return "neestimabil"
    lo, hi = ic
    if lo > -prag and hi < prag:
        return "practic echivalente"
    if lo > 0 and est >= prag:
        return "prima conditie mai buna"
    if hi < 0 and est <= -prag:
        return "a doua conditie mai buna"
    return "neconcludent"


def f(x):
    """Pentru JSON: fractiile devin numere zecimale (dupa toate comparatiile)."""
    if isinstance(x, Fraction):
        return float(x)
    if isinstance(x, list):
        return [f(v) for v in x]
    if isinstance(x, dict):
        return {k: f(v) for k, v in x.items()}
    return x
