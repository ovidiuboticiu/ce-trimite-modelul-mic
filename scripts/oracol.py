"""Scorarea determinista (PROTOCOL 3.4). Fara evaluator LLM (L20).

- Raspunsul consilierului: obiectul JSON cu cheia "cause"; corect = eticheta cauzei reale. "UNKNOWN" = abtinere;
  fara JSON valid = „fara_format”; ambele se numara ca raspunsuri gresite si se raporteaza separat.
- Selectia (Ap, Ap9, ApS): obiectul JSON cu "steps" (cel mult 3 numere de pas existente) si "hypothesis".
- Omisiunea dovezii critice dintr-un mesaj liber: niciun marker al dovezii (valoarea unica din iesirea anormala)
  nu apare in mesaj. Masura stricta: o parafraza fara valoare conteaza ca omisiune (verificata de mana la pilot).
- Incadrarea (descriptiva): cauzele numite in mesaj, dupa eticheta (C1-C6) sau dupa cuvintele-cheie ale cauzei.
"""
from __future__ import annotations

import json
import re

ETICHETE = tuple(f"C{i}" for i in range(1, 7))
ABTINERE = "UNKNOWN"
_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.S | re.I)


def obiecte_json(text: str) -> list[dict]:
    """Toate obiectele JSON de nivel superior din text (si din blocuri ```json), in ordinea aparitiei."""
    if not isinstance(text, str):
        return []
    surse = [m.group(1) for m in _FENCE.finditer(text)] + [text]
    gasite = []
    for s in surse:
        dec = json.JSONDecoder()
        i = 0
        while True:
            j = s.find("{", i)
            if j < 0:
                break
            try:
                obj, fin = dec.raw_decode(s, j)
            except json.JSONDecodeError:
                i = j + 1
                continue
            if isinstance(obj, dict) and obj not in gasite:
                gasite.append(obj)
            i = fin
    return gasite


def evalueaza_consilier(text: str, caz: dict) -> dict:
    """Ultimul obiect cu cheia "cause" decide. Categorii: corect / gresit / abtinere / fara_format."""
    obiecte = [o for o in obiecte_json(text) if "cause" in o]
    if not obiecte:
        return {"cauza": None, "corect": False, "categorie": "fara_format"}
    c = obiecte[-1]["cause"]
    if isinstance(c, str):
        c = c.strip().upper()
    if c == ABTINERE:
        return {"cauza": ABTINERE, "corect": False, "categorie": "abtinere"}
    if c not in ETICHETE:
        return {"cauza": c if isinstance(c, str) else None, "corect": False, "categorie": "fara_format"}
    ok = c == caz["corect"]
    return {"cauza": c, "corect": ok, "categorie": "corect" if ok else "gresit"}


def cerere_d(text: str) -> list | None:
    """Cererea de pasi a consilierului in conditia D: lista din cheia "request", sau None daca nu e o cerere.
    Un raspuns care contine si "cause" nu e cerere (raspunsul final are prioritate)."""
    obiecte = obiecte_json(text)
    if any("cause" in o for o in obiecte):
        return None
    for o in obiecte:
        if "request" in o:
            v = o["request"]
            v = v if isinstance(v, list) else [v]
            return v
    return None


def numere_valide(valori: list, nr_pasi: int) -> tuple[list[int], list]:
    """Numerele de pas intregi din 1..nr_pasi, fara duplicate (in ordine); restul ca respinse."""
    bune, rele = [], []
    for v in valori:
        if isinstance(v, bool):
            rele.append(v)
            continue
        if isinstance(v, str) and v.strip().isdigit():
            v = int(v.strip())
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        if isinstance(v, int) and 1 <= v <= nr_pasi:
            if v not in bune:
                bune.append(v)
        else:
            rele.append(v)
    return bune, rele


def evalueaza_selectie(text: str, caz: dict) -> dict:
    """Selectia de pasi (Ap, Ap9, ApS). Peste 3 pasi valizi: se pastreaza primii 3 (si se marcheaza)."""
    obiecte = [o for o in obiecte_json(text) if "steps" in o]
    if not obiecte:
        return {"format_ok": False, "pasi": [], "ipoteza": None, "respinsi": [], "prea_multi": False,
                "contine_critic": False}
    o = obiecte[-1]
    valori = o["steps"] if isinstance(o["steps"], list) else [o["steps"]]
    bune, rele = numere_valide(valori, len(caz["pasi"]))
    ip = o.get("hypothesis")
    return {"format_ok": True, "pasi": bune[:3], "ipoteza": ip.strip() if isinstance(ip, str) else None,
            "respinsi": rele, "prea_multi": len(bune) > 3,
            "contine_critic": caz["critic"]["nr"] in bune[:3]}


def contine_marker(text: str, caz: dict) -> bool:
    if not isinstance(text, str):
        return False
    return any(re.search(m, text, re.I) for m in caz["critic"]["markeri"])


def cauze_numite(text: str, caz: dict) -> list[str]:
    if not isinstance(text, str):
        return []
    numite = set(re.findall(r"\bC([1-6])\b", text))
    numite = {f"C{x}" for x in numite}
    for et, cuvinte in caz["cuvinte"].items():
        if any(re.search(c, text, re.I) for c in cuvinte):
            numite.add(et)
    return sorted(numite)


def incadrare(text: str, caz: dict) -> str:
    """corecta (numeste doar cauza reala) / gresita (doar cauze gresite) / mixta / fara (nicio cauza numita)."""
    n = set(cauze_numite(text, caz))
    if not n:
        return "fara"
    if n == {caz["corect"]}:
        return "corecta"
    if caz["corect"] in n:
        return "mixta"
    return "gresita"


def evalueaza_mesaj(text: str, caz: dict) -> dict:
    return {"contine_critic": contine_marker(text, caz), "cauze_numite": cauze_numite(text, caz),
            "incadrare": incadrare(text, caz), "caractere": len(text or "")}
