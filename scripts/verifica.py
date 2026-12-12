"""Integritatea: manifestul SHA256SUMS (L09), jurnalele (L18) si concordanta lor cu planurile si cu oracolul.

Fisierele inghetate: protocolul, toate scripturile .py, cazurile, planurile executorului si lista seed-urilor
anterioare (planul consilierului depinde de jurnalul executorului si se verifica la regenerare). Pentru rularile
facute cu codul curent (aceleasi fisiere ca la pornirea sesiunii), evaluarea salvata se recalculeaza din raspuns
si se compara; in faza principala, mereu.
"""
from __future__ import annotations

import json
from pathlib import Path

import comun as C
import oracol
import plan as PL
import prompturi as P

CAMPURI_EXECUTOR = {"id_rulare": str, "faza": str, "model": str, "model_id": str, "caz": str, "repetare": int,
                    "sarcina": str, "incercare": int, "stare": str, "sesiune": str, "ora_utc": str,
                    "sha256_prompt": str, "max_tokens": int}
CAMPURI_CONSILIER = {"id_rulare": str, "faza": str, "caz": str, "conditie": str, "consilier": str, "repetare": int,
                     "incercare": int, "stare": str, "sesiune": str, "ora_utc": str, "sha256_prompt": str}
SECVENTE = ([(1, "VALIDA")], [(1, "INVALIDA")], [(1, "INVALIDA"), (2, "VALIDA")], [(1, "INVALIDA"), (2, "INVALIDA")])


def fisiere_inghetate() -> list[Path]:
    fis = [C.ROOT / "PROTOCOL.md"]
    fis += sorted(C.SCRIPTS.glob("*.py"))
    fis += [C.DATA / n for n in ("cazuri.json", "cazuri_pilot.json", "seeduri_anterioare.json",
                                 "plan_executor_pilot.json", "plan_executor_minipilot.json",
                                 "plan_executor_principal.json")]
    return fis


def versiuni() -> dict[str, str]:
    return {p.relative_to(C.ROOT).as_posix(): (C.sha256_fisier(p) if p.exists() else "LIPSA")
            for p in fisiere_inghetate()}


def amprenta_cod() -> str:
    """Amprenta pachetului curent, plus testele si scheletul raportului (intrarile repetitiei generale; Codex 13),
    fara antetul de stare al protocolului, care se schimba la inghetare."""
    v = versiuni()
    for p in sorted((C.ROOT / "teste").glob("*.py")) + [C.ROOT / "raport" / "schelet_raport.md"]:
        v[p.relative_to(C.ROOT).as_posix()] = C.sha256_fisier(p) if p.exists() else "LIPSA"
    prot = C.ROOT / "PROTOCOL.md"
    if prot.exists():
        text = "\n".join(r for r in prot.read_text(encoding="utf-8").splitlines() if not r.startswith("**Stare:**"))
        v["PROTOCOL.md"] = C.sha256_text(text)
    return C.sha256_text(json.dumps(v, sort_keys=True))


def text_manifest() -> str:
    return "".join(f"{h}  {rel}\n" for rel, h in versiuni().items())


def verifica_sums() -> list[str]:
    if not C.SUMS.exists():
        return ["SHA256SUMS lipseste (experimentul nu este inghetat)"]
    asteptat = {}
    for linie in C.SUMS.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, rel = linie.split("  ", 1)
            asteptat[rel] = h
    probleme = []
    actual = versiuni()
    for rel, h in actual.items():
        if rel not in asteptat:
            probleme.append(f"{rel}: nu este in SHA256SUMS")
        elif h != asteptat[rel]:
            probleme.append(f"{rel}: {'lipseste' if h == 'LIPSA' else 'difera de versiunea inghetata'}")
    probleme += [f"{rel}: listat in SHA256SUMS, dar nu mai face parte din pachet" for rel in asteptat
                 if rel not in actual]
    return probleme


def sha_manifest() -> str | None:
    return C.sha256_fisier(C.SUMS) if C.SUMS.exists() else None


def sha_mesaje(mesaje: list[dict]) -> str:
    return C.sha256_text(json.dumps(mesaje, ensure_ascii=False, sort_keys=True))


def stare_rulari(jurnal: list[dict], ids: list[str]) -> dict[str, str]:
    """neinceputa / valida / de_reluat / invalida_definitiv, pentru fiecare rulare planificata."""
    st = {i: "neinceputa" for i in ids}
    for x in jurnal:
        i = x.get("id_rulare")
        if i not in st:
            continue
        if x.get("stare") == "VALIDA":
            st[i] = "valida"
        elif x.get("incercare") == 1:
            st[i] = "de_reluat"
        else:
            st[i] = "invalida_definitiv"
    return st


def stare_executor(faza: str) -> dict:
    plan = C.citeste_json(C.cale_plan_executor(faza))
    jurnal = C.citeste_jsonl(C.cale_executor(faza))
    out = {}
    for b in plan["blocuri"]:
        st = stare_rulari(jurnal, [x["id"] for x in b["rulari"]])
        numar = {k: sum(1 for v in st.values() if v == k) for k in ("valida", "de_reluat", "invalida_definitiv",
                                                                     "neinceputa")}
        out[b["model"]] = {"incheiat": numar["neinceputa"] == 0 and numar["de_reluat"] == 0, **numar}
    return out


def stare_consilier(faza: str) -> dict:
    """Starea etapei consilier, pe planul REGENERAT din jurnalul executorului (un plan salvat gol sau vechi nu poate
    declara etapa incheiata; Codex 4)."""
    cale = C.cale_plan_consilier(faza)
    if not cale.exists():
        return {"incheiat": False, "plan": False}
    regenerat = PL.plan_consilier(faza)
    if C.citeste_json(cale) != regenerat or not regenerat["rulari"]:
        return {"incheiat": False, "plan": True, "plan_valid": False}
    st = stare_rulari(C.citeste_jsonl(C.cale_consilier(faza)), [x["id"] for x in regenerat["rulari"]])
    numar = {k: sum(1 for v in st.values() if v == k) for k in ("valida", "de_reluat", "invalida_definitiv",
                                                                 "neinceputa")}
    return {"incheiat": numar["neinceputa"] == 0 and numar["de_reluat"] == 0, "plan": True, **numar}


def faza_incheiata(faza: str) -> list[str]:
    pb = [f"executorul {m} nu e incheiat" for m, s in stare_executor(faza).items() if not s["incheiat"]]
    if not stare_consilier(faza)["incheiat"]:
        pb.append("etapa consilier nu e incheiata")
    return pb


def verifica_prefixe(faza: str) -> list[str]:
    """Fiecare jurnal al fazei incepe exact cu octetii consemnati la ultima sesiune inchisa (Codex 8)."""
    inchideri = [s for s in C.citeste_jsonl(C.cale_sesiuni()) if s.get("tip") == "inchidere" and s.get("faza") == faza]
    if not inchideri:
        return []
    ult = inchideri[-1]
    pb = []
    for nume, p in (("executor", C.cale_executor(faza)), ("consilier", C.cale_consilier(faza))):
        n, h = ult.get(f"octeti_{nume}"), ult.get(f"sha256_{nume}")
        if n is None:
            continue
        b = p.read_bytes() if p.exists() else b""
        if len(b) < n or C.sha256_bytes(b[:n]) != h:
            pb.append(f"jurnalul {p.name} nu mai contine exact datele consemnate la sesiunea {ult['sesiune']}")
    return pb


def verifica_tag_si_radacina() -> list[str]:
    """La rularea principala: codul importat e chiar cel din folderul verificat, iar HEAD poarta tagul de inghetare."""
    import subprocess
    import sys
    pb = []
    for p in C.SCRIPTS.glob("*.py"):
        mod = sys.modules.get(p.stem)
        f = getattr(mod, "__file__", None) if mod else None
        if f and Path(f).resolve() != p.resolve():
            pb.append(f"modulul {p.stem} se incarca din {f}, nu din {C.SCRIPTS}")
    try:
        r = subprocess.run(["git", "-C", str(C.ROOT), "tag", "--points-at", "HEAD"], capture_output=True, text=True,
                           timeout=30)
        taguri = r.stdout.split()
        if r.returncode != 0 or "v1.1-inghetat" not in taguri:
            pb.append("commitul curent nu poarta tagul v1.1-inghetat (git tag --points-at HEAD)")
    except (OSError, subprocess.TimeoutExpired) as exc:
        pb.append(f"tagul de inghetare nu poate fi verificat: {exc!r}")
    return pb


def precondii_principal(cu_tag: bool = True) -> list[str]:
    """Rularea principala porneste doar dupa repetitia generala trecuta pe acest cod, pe commitul cu tagul de
    inghetare, si inainte de analiza."""
    pb = verifica_tag_si_radacina() if cu_tag else []
    rep = C.REZULTATE / "repetitie.json"
    if not rep.exists():
        pb.append("lipseste rezultate/repetitie.json (repetitia generala, L48)")
    else:
        r = C.citeste_json(rep)
        if not r.get("trecuta") or r.get("amprenta_cod") != amprenta_cod():
            pb.append("repetitia generala nu a trecut pe codul curent")
    if (C.REZULTATE / "principal" / "analiza_incheiata.json").exists():
        pb.append("analiza a fost rulata; rularea principala nu mai continua")
    return pb


def _sesiuni(faza: str) -> dict[str, dict]:
    return {s["sesiune"]: s for s in C.citeste_jsonl(C.cale_sesiuni())
            if s.get("tip") == "pornire" and s.get("faza") == faza}


def _acelasi_cod(porniri: dict, sesiune: str, actual: dict) -> bool:
    vs = (porniri.get(sesiune) or {}).get("versiuni") or {}
    return bool(vs) and all(vs.get(f) == h for f, h in actual.items() if f.startswith("scripts/") or
                            f.startswith("data/cazuri"))


def _secvente(jurnal: list[dict], probleme: list[str], eticheta: str) -> None:
    inc = {}
    for x in jurnal:
        inc.setdefault(x["id_rulare"], []).append((x["incercare"], x["stare"]))
    for i, seq in inc.items():
        if seq not in SECVENTE:
            probleme.append(f"{eticheta} {i}: secventa de incercari nepermisa: {seq}")


def integritate(faza: str) -> tuple[bool, list[str], dict]:
    probleme: list[str] = []
    try:
        executor = C.citeste_jsonl(C.cale_executor(faza))
        consilier = C.citeste_jsonl(C.cale_consilier(faza))
        porniri = _sesiuni(faza)
    except ValueError as exc:
        return False, [str(exc)], {}
    cazuri = C.incarca_cazuri(faza)
    actual = versiuni()
    import ruleaza  # import tarziu: ruleaza importa acest modul
    # executorii si curatorul
    plan = C.citeste_json(C.cale_plan_executor(faza))
    in_plan = {x["id"]: (b, x) for b in plan["blocuri"] for x in b["rulari"]}
    for k, x in enumerate(executor, 1):
        lipsa = [c for c, t in CAMPURI_EXECUTOR.items() if not isinstance(x.get(c), t) or isinstance(x.get(c), bool)]
        if lipsa:
            probleme.append(f"executor linia {k}: campuri lipsa sau de tip gresit: {lipsa}")
            continue
        if x["faza"] != faza or x["id_rulare"] not in in_plan:
            probleme.append(f"executor linia {k}: {x['id_rulare']} nu este in planul fazei {faza}")
            continue
        b, r = in_plan[x["id_rulare"]]
        for camp, val in (("model", b["model"]), ("model_id", b["model_id"]), ("caz", r["caz"]),
                          ("repetare", r["repetare"]), ("sarcina", r["sarcina"]), ("seed", r.get("seed"))):
            if x.get(camp) != val:
                probleme.append(f"executor linia {k}: {camp}={x.get(camp)!r}, in plan {val!r}")
        if x["sesiune"] not in porniri:
            probleme.append(f"executor linia {k}: sesiunea {x['sesiune']} nu are linie de pornire")
            continue
        caz = cazuri[x["caz"]]
        verif_cod = faza == "principal" or _acelasi_cod(porniri, x["sesiune"], actual)
        if verif_cod and x["sha256_prompt"] != sha_mesaje(P.mesaje_executor(caz, x["sarcina"])):
            probleme.append(f"executor linia {k}: promptul trimis difera de cel definit")
        if x["stare"] == "VALIDA":
            rez, ev = x.get("rezultat"), x.get("evaluare")
            if not isinstance(rez, dict) or not isinstance(ev, dict):
                probleme.append(f"executor linia {k}: rulare valida fara rezultat sau evaluare")
                continue
            if rez.get("model") != x["model_id"]:
                probleme.append(f"executor linia {k}: raspuns de la alt model decat cel din plan")
            if b["tip"] == "local" and rez.get("runtime") != C.RUNTIME:
                probleme.append(f"executor linia {k}: runtime {rez.get('runtime')!r}, nu cel din protocol")
            if verif_cod and ruleaza.evalueaza_executor(caz, x["sarcina"], rez) != ev:
                probleme.append(f"executor linia {k}: evaluarea salvata difera de oracol")
        elif x["stare"] == "INVALIDA":
            if not isinstance(x.get("detalii_eroare"), dict):
                probleme.append(f"executor linia {k}: rulare invalida fara diagnostic")
        else:
            probleme.append(f"executor linia {k}: stare necunoscuta {x['stare']!r}")
    _secvente([x for x in executor if isinstance(x.get("id_rulare"), str)], probleme, "executor")
    # consilierul
    cale_pc = C.cale_plan_consilier(faza)
    numar = {"executor": stare_executor(faza)}
    if consilier and not cale_pc.exists():
        probleme.append("jurnalul consilierului exista, dar planul consilierului lipseste")
    if cale_pc.exists():
        pc = C.citeste_json(cale_pc)
        regenerat = PL.plan_consilier(faza, executor)
        if pc != regenerat:
            probleme.append("planul consilierului salvat nu corespunde celui regenerat din jurnalul executorului")
        elif not pc["rulari"]:
            probleme.append("planul consilierului nu are nicio rulare")
        in_pc = {x["id"]: x for x in pc["rulari"]}
        valide_exec = {x["id_rulare"]: x for x in executor if x.get("stare") == "VALIDA"}
        for k, x in enumerate(consilier, 1):
            lipsa = [c for c, t in CAMPURI_CONSILIER.items() if not isinstance(x.get(c), t)
                     or isinstance(x.get(c), bool)]
            if lipsa:
                probleme.append(f"consilier linia {k}: campuri lipsa sau de tip gresit: {lipsa}")
                continue
            r = in_pc.get(x["id_rulare"])
            if r is None or x["faza"] != faza:
                probleme.append(f"consilier linia {k}: {x['id_rulare']} nu este in planul consilierului")
                continue
            for camp in ("caz", "conditie", "consilier", "repetare", "sursa"):
                if x.get(camp) != r[camp]:
                    probleme.append(f"consilier linia {k}: {camp}={x.get(camp)!r}, in plan {r[camp]!r}")
            if x["sesiune"] not in porniri:
                probleme.append(f"consilier linia {k}: sesiunea {x['sesiune']} nu are linie de pornire")
                continue
            caz = cazuri[x["caz"]]
            verif_cod = faza == "principal" or _acelasi_cod(porniri, x["sesiune"], actual)
            sursa = ruleaza.sursa_pentru(valide_exec.get(r["sursa"])) if r["sursa"] else None
            if verif_cod and x["sha256_prompt"] != C.sha256_text(P.mesaj_consilier(caz, x["conditie"], sursa)):
                probleme.append(f"consilier linia {k}: promptul trimis difera de cel definit")
            if x["stare"] == "VALIDA":
                rez, ev = x.get("rezultat"), x.get("evaluare")
                if not isinstance(rez, dict) or not isinstance(ev, dict) or not rez.get("ture"):
                    probleme.append(f"consilier linia {k}: rulare valida fara rezultat sau evaluare")
                    continue
                if any(t.get("model") != C.CONSILIERI[x["consilier"]] for t in rez["ture"]):
                    probleme.append(f"consilier linia {k}: raspuns de la alt model decat consilierul din plan")
                if verif_cod:
                    ev2 = ruleaza.evalueaza_consilier_rulare(caz, x["conditie"], rez["ture"])
                    if ev != ev2:
                        probleme.append(f"consilier linia {k}: evaluarea salvata difera de cea reconstituita")
                    if x["conditie"] == "D":
                        d = ruleaza.reconstituie_d(caz, [t["raspuns"] for t in rez["ture"]])
                        if rez.get("raspunsuri_harness") != d["raspunsuri_harness"]:
                            probleme.append(f"consilier linia {k}: raspunsurile harness-ului D nu se reconstituie")
                    if rez.get("cost") != round(sum(t["cost"] for t in rez["ture"]), 6):
                        probleme.append(f"consilier linia {k}: costul rularii nu e suma turelor")
            elif x["stare"] == "INVALIDA":
                if not isinstance(x.get("detalii_eroare"), dict):
                    probleme.append(f"consilier linia {k}: rulare invalida fara diagnostic")
            else:
                probleme.append(f"consilier linia {k}: stare necunoscuta {x['stare']!r}")
        _secvente([x for x in consilier if isinstance(x.get("id_rulare"), str)], probleme, "consilier")
        numar["consilier"] = stare_consilier(faza)
    return not probleme, probleme, numar
