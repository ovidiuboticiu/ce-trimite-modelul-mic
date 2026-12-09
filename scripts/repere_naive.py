"""Reperele strategiilor naive (PROTOCOL 3.5; L27), calculate pe materialul generat, inainte de audit.

python scripts/repere_naive.py   -> rezultate/repere_naive.json si rezultate/repere_naive.md

Fiecare reper e un „consilier” mecanic: primeste ce primeste consilierul intr-o conditie si aplica regula din
runbook (o iesire anormala identifica direct cauza). Cand nu vede nicio iesire anormala, alege uniform printre
cauzele pe care cele vazute nu le exclud. Valorile sunt asteptari exacte, nu simulari.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402


def p_corect(caz: dict, numere: list[int]) -> float:
    """Probabilitatea raspunsului corect al consilierului mecanic care vede pasii `numere`."""
    pas = {p["nr"]: p for p in caz["pasi"]}
    if any(pas[n]["tip"] == "critic" for n in numere):
        return 1.0
    excluse = {p["cauza"] for n in numere if (p := pas[n])["tip"] == "excludere"}
    return 1.0 / (6 - len(excluse))


def medie(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def repere(cazuri: list[dict]) -> dict:
    n = len(cazuri[0]["pasi"])
    tot = list(range(1, n + 1))
    eticheta_frecventa = max(range(1, 7), key=lambda i: sum(c["corect"] == f"C{i}" for c in cazuri))
    r = {
        "Z_ghicire_uniforma": medie(1 / 6 for _ in cazuri),
        "mereu_aceeasi_eticheta_cea_mai_frecventa": medie(c["corect"] == f"C{eticheta_frecventa}" for c in cazuri),
        "B_ultimii_3_pasi": medie(p_corect(c, [n - 2, n - 1, n]) for c in cazuri),
        "C_transcrierea_completa": medie(p_corect(c, tot) for c in cazuri),
        "E_dovada_critica": medie(p_corect(c, [c["critic"]["nr"]]) for c in cazuri),
        "Ap_3_pasi_la_intamplare": medie(medie(p_corect(c, list(s)) for s in itertools.combinations(tot, 3))
                                          for c in cazuri),
        "D_cere_pasii_11_12_13": medie(p_corect(c, [n, n - 3, n - 2, n - 1]) for c in cazuri),
        "D_cere_3_din_verificarile_din_runbook": medie(
            medie(p_corect(c, [n, *s]) for s in itertools.combinations(
                [p["nr"] for p in c["pasi"] if p["tip"] in ("critic", "excludere")], 3)) for c in cazuri),
    }
    pe_distanta = {}
    for cl in G.CLASE:
        cs = [c for c in cazuri if c["clasa_distanta"] == cl]
        pe_distanta[cl] = {"n": len(cs), "B_ultimii_3_pasi": medie(p_corect(c, [n - 2, n - 1, n]) for c in cs)}
    return {"n_cazuri": len(cazuri), "repere": r, "B_pe_distanta": pe_distanta}


def main() -> int:
    cazuri = C.citeste_json(C.DATA / "cazuri.json")["cazuri"]
    rez = repere(cazuri)
    C.scrie_json(C.REZULTATE / "repere_naive.json", rez)
    rand = [f"| {k} | {100 * v:.1f}% |" for k, v in rez["repere"].items()]
    rand += [f"| B_ultimii_3_pasi, distanta {k} (n={v['n']}) | {100 * v['B_ultimii_3_pasi']:.1f}% |"
             for k, v in rez["B_pe_distanta"].items()]
    C.scrie_atomic(C.REZULTATE / "repere_naive.md",
                   f"# Reperele strategiilor naive ({len(cazuri)} de cazuri principale)\n\n| Strategie | Corecte (asteptare) |\n"
                   "|---|---|\n" + "\n".join(rand) + "\n")
    print("\n".join(rand))
    return 0


if __name__ == "__main__":
    sys.exit(main())
