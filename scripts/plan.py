"""Planurile (PROTOCOL 4.4): ordinea si seed-urile fixate dinainte.

python scripts/plan.py            # scrie data/plan_executor_{pilot,minipilot,principal}.json
python scripts/plan.py --verifica # compara planurile existente cu generatorul

Planul executorului: blocurile 4B si 9B (LM Studio, local) si blocul S (curatorul Sonnet, API). In fiecare bloc,
perechile (caz, repetare) sunt in ordine aleatoare, iar in fiecare pereche ordinea celor doua apeluri (mesaj,
selectie) e tot aleatoare: memoria de prompt a LM Studio favorizeaza la fel, in medie, ambele tipuri de apel.

Planul consilierului se construieste la inceputul etapei „consilier”, din cazuri si din jurnalul executorului
(conditiile AD si AK exista doar pentru mesajele A fara dovada critica), si se salveaza; la reluare trebuie sa
coincida cu cel regenerat.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import oracol  # noqa: E402

BLOCURI = (("4B", "local"), ("9B", "local"), ("S", "api"))


def repetari(faza: str) -> int:
    return C.REPETARI_MINIPILOT if faza == "minipilot" else C.REPETARI


def seed_ocupat(seed: int, anterioare: list[list[int]]) -> bool:
    return any(s <= seed <= s + dec for s, dec in anterioare)


def plan_executor(faza: str) -> dict:
    cazuri = list(C.incarca_cazuri(faza))
    rng = random.Random(C.SEED_ORDINE[faza])
    blocuri = []
    for model, tip in BLOCURI:
        perechi = [(c, r) for c in cazuri for r in range(1, repetari(faza) + 1)]
        rng.shuffle(perechi)
        rulari = []
        for c, r in perechi:
            sarcini = list(C.SARCINI_EXECUTOR) if model != "S" else ["selectie"]
            rng.shuffle(sarcini)
            for s in sarcini:
                rulari.append({"id": f"{c}-r{r}-{s}-{model}", "caz": c, "repetare": r, "sarcina": s})
        if tip == "local":
            baza = C.SEED_BAZA[(faza, model)]
            for k, x in enumerate(sorted(rulari, key=lambda x: x["id"])):
                x["seed"] = baza + k
        model_id = C.MODELE_LOCALE[model] if tip == "local" else C.CONSILIERI["sonnet"]
        blocuri.append({"bloc": len(blocuri) + 1, "model": model, "model_id": model_id, "tip": tip, "rulari": rulari})
    return {"faza": faza, "set_cazuri": C.set_cazuri(faza), "repetari": repetari(faza), "blocuri": blocuri}


def construieste_toate() -> dict:
    return {f: plan_executor(f) for f in C.FAZE}


def seeduri_verificate(planuri: dict) -> list[str]:
    """Seed-urile sunt unice in experiment si nu apar in experimentele anterioare (L18)."""
    anterioare = C.citeste_json(C.DATA / "seeduri_anterioare.json")["seeduri"]
    vazute, probleme = set(), []
    for p in planuri.values():
        for b in p["blocuri"]:
            for x in b["rulari"]:
                s = x.get("seed")
                if s is None:
                    continue
                if s in vazute:
                    probleme.append(f"seed duplicat {s}")
                vazute.add(s)
                if seed_ocupat(s, anterioare):
                    probleme.append(f"seed {s} folosit intr-un experiment anterior")
    return probleme


# ---------------------------------------------------------------- planul consilierului

def iesiri_executor(faza: str, executor: list[dict] | None = None) -> dict:
    """Ultima incercare VALIDA pentru fiecare rulare a executorului -> {(caz, rep, model, sarcina): linie}."""
    executor = C.citeste_jsonl(C.cale_executor(faza)) if executor is None else executor
    out = {}
    for x in executor:
        if x.get("stare") == "VALIDA":
            out[(x["caz"], x["repetare"], x["model"], x["sarcina"])] = x
    return out


def plan_consilier(faza: str, executor: list[dict] | None = None) -> dict:
    cazuri = C.incarca_cazuri(faza)
    iesiri = iesiri_executor(faza, executor)
    rulari, neaplicabile = [], []
    sursa_cond = {"A": ("4B", "mesaj"), "AD": ("4B", "mesaj"), "AK": ("4B", "mesaj"), "Ap": ("4B", "selectie"),
                  "ApF": ("4B", "selectie"), "A9": ("9B", "mesaj"), "Ap9": ("9B", "selectie"),
                  "ApS": ("S", "selectie")}
    for c in cazuri:
        for r in range(1, repetari(faza) + 1):
            for consilier, conditii in (("sonnet", C.CONDITII_SONNET), ("opus", C.CONDITII_OPUS)):
                if consilier == "opus" and faza == "principal" and r > C.REPETARI_OPUS:
                    continue
                for cond in conditii:
                    jid = f"{c}-{cond}-{consilier}-r{r}"
                    sursa = None
                    if cond in sursa_cond:
                        model, sarcina = sursa_cond[cond]
                        x = iesiri.get((c, r, model, sarcina))
                        if x is None:
                            neaplicabile.append({"id": jid, "motiv": f"rularea executorului {model}/{sarcina} "
                                                                     "nu are o incercare valida"})
                            continue
                        if cond in ("AD", "AK") and x["evaluare"]["contine_critic"]:
                            continue                         # interventia se face doar pe mesajele fara dovada
                        sursa = x["id_rulare"]
                    rulari.append({"id": jid, "caz": c, "conditie": cond, "consilier": consilier, "repetare": r,
                                   "sursa": sursa})
    rng = random.Random(C.SEED_ORDINE[faza] + 7)
    rng.shuffle(rulari)
    return {"faza": faza, "rulari": rulari, "neaplicabile": neaplicabile}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    planuri = construieste_toate()
    pb = seeduri_verificate(planuri)
    if pb:
        print("OPRIT: " + "; ".join(pb[:5]))
        return 2
    rc = 0
    for f, p in planuri.items():
        cale = C.cale_plan_executor(f)
        if a.verifica:
            ok = cale.exists() and C.citeste_json(cale) == p
            print(("OK: " if ok else "DIFERIT: ") + cale.name)
            rc |= 0 if ok else 1
        else:
            C.scrie_json(cale, p)
            n = sum(len(b["rulari"]) for b in p["blocuri"])
            print(f"Scris {cale.relative_to(C.ROOT)}: {n} rulari ale executorilor si curatorului")
    return rc


if __name__ == "__main__":
    sys.exit(main())
