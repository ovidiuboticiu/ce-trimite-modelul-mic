"""Reperele strategiilor naive (PROTOCOL 3.6; L27), calculate pe materialul generat, inainte de pilot.

python scripts/repere_naive.py   -> rezultate/repere_naive.json si rezultate/repere_naive.md

Fiecare reper e un „consilier” mecanic care citeste DOAR textul vizibil (scripts/verificator_text.py, fara
metadatele generatorului) si aplica regula runbook-ului: o iesire anormala identifica direct cauza. Cand nu vede
nicio iesire anormala, are doua variante (auditul d71fa96): *ghiceste* uniform printre cauzele neexcluse sau *se
abtine* (cum cere instructiunea consilierului: UNKNOWN). Se raporteaza si rata de includere a dovezii critice.
Valorile sunt asteptari exacte, nu simulari. Reperul „eticheta cea mai frecventa” e retrospectiv (cunoaste setul).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import verificator_text as VT  # noqa: E402


def p_corect(caz: dict, numere: list[int], abtinere: bool = False) -> float:
    """Probabilitatea diagnosticului corect al consilierului mecanic care vede pasii `numere`."""
    s, rb, pasi = VT.vizibil(caz)
    comp = VT.cauze_compatibile(s, rb, [p for p in pasi if p["nr"] in numere])
    if caz["corect"] not in comp:
        return 0.0
    if len(comp) == 1:
        return 1.0
    return 0.0 if abtinere else 1.0 / len(comp)


def p_dovada(caz: dict, numere: list[int]) -> float:
    return 1.0 if caz["critic"]["nr"] in numere else 0.0


def medie(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def _verificari(caz: dict) -> list[int]:
    """Pasii al caror text ruleaza o verificare din runbook (recunoscuti din text si criterii, nu din metadate)."""
    s, rb, pasi = VT.vizibil(caz)
    return sorted(VT.citeste_pasi(s, rb, pasi))


def politici(c: dict) -> dict[str, list[list[int]]]:
    n = len(c["pasi"])
    tot = list(range(1, n + 1))
    ver = _verificari(c)
    return {
        "Z: nimic": [[]],
        "B: ultimii 3 pasi": [[n - 2, n - 1, n]],
        "C: transcrierea completa": [tot],
        "E: doar dovada critica": [[c["critic"]["nr"]]],
        "Ap: 3 pasi alesi la intamplare": [list(s) for s in itertools.combinations(tot, 3)],
        "Ap: 2 pasi alesi la intamplare": [list(s) for s in itertools.combinations(tot, 2)],
        "Ap: 1 pas ales la intamplare": [[k] for k in tot],
        "D: cere pasii 11, 12, 13": [[n, n - 3, n - 2, n - 1]],
        "D: cere 3 din verificarile recunoscute in index": [[n, *s] for s in itertools.combinations(ver, 3)],
    }


def repere(cazuri: list[dict]) -> dict:
    n = len(cazuri[0]["pasi"])
    pol = {c["id"]: politici(c) for c in cazuri}
    r = {}
    for k in pol[cazuri[0]["id"]]:
        r[k] = {"ghicire": medie(medie(p_corect(c, s) for s in pol[c["id"]][k]) for c in cazuri),
                "abtinere": medie(medie(p_corect(c, s, True) for s in pol[c["id"]][k]) for c in cazuri),
                "include_dovada": medie(medie(p_dovada(c, s) for s in pol[c["id"]][k]) for c in cazuri)}
    frecv = max(range(1, 7), key=lambda i: sum(c["corect"] == f"C{i}" for c in cazuri))
    r["mereu aceeasi eticheta, cea mai frecventa (retrospectiv)"] = {
        "ghicire": medie(c["corect"] == f"C{frecv}" for c in cazuri), "abtinere": None, "include_dovada": 0.0}
    pe_distanta = {}
    for cl in G.CLASE:
        cs = [c for c in cazuri if c["clasa_distanta"] == cl]
        pe_distanta[cl] = {"n": len(cs), "B_ghicire": medie(p_corect(c, [n - 2, n - 1, n]) for c in cs),
                           "B_include_dovada": medie(p_dovada(c, [n - 2, n - 1, n]) for c in cs)}
    return {"n_cazuri": len(cazuri), "repere": r, "B_pe_distanta": pe_distanta}


def _pc(v):
    return "—" if v is None else f"{100 * v:.1f}%".replace(".", ",")


def main() -> int:
    cazuri = C.citeste_json(C.DATA / "cazuri.json")["cazuri"]
    rez = repere(cazuri)
    C.scrie_json(C.REZULTATE / "repere_naive.json", rez)
    rand = [f"| {k} | {_pc(v['ghicire'])} | {_pc(v['abtinere'])} | {_pc(v['include_dovada'])} |"
            for k, v in rez["repere"].items()]
    rand += [f"| B: ultimii 3 pasi, distanta {k} (n={v['n']}) | {_pc(v['B_ghicire'])} | — | "
             f"{_pc(v['B_include_dovada'])} |" for k, v in rez["B_pe_distanta"].items()]
    C.scrie_atomic(C.REZULTATE / "repere_naive.md",
                   f"# Reperele strategiilor naive ({len(cazuri)} de cazuri principale)\n\n"
                   "Consilier mecanic care citeste doar textul vizibil (`scripts/verificator_text.py`).\n\n"
                   "| Strategie | Corecte, cu ghicire | Corecte, cu abtinere | Include dovada critica |\n"
                   "|---|---|---|---|\n" + "\n".join(rand) + "\n")
    print("\n".join(rand))
    return 0


if __name__ == "__main__":
    sys.exit(main())
