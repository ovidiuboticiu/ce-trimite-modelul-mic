"""Scorarea determinista (PROTOCOL 3.4). Fara evaluator LLM (L20). Corectat dupa auditul d71fa96.

- Raspunsul consilierului: obiectele JSON se citesc in ordinea pozitiei lor in text, fara deduplicare; decide
  ULTIMUL obiect care are cheia "cause". Eticheta se compara dupa eliminarea spatiilor de la capete si fara
  diferente de majuscule (aceeasi regula in toate conditiile). „UNKNOWN” = abtinere; fara obiect cu "cause" sau cu
  o eticheta inexistenta = „fara_format”. Separat se consemneaza daca schema e respectata exact (doar cheile
  "cause" si "advice", ambele text, eticheta exacta).
- Selectia (Ap, Ap9, ApS): pasii recuperabili (numere de pas existente, cel mult 3) si, separat, daca formatul
  cerut e respectat exact (obiect cu "steps" = lista de cel mult 3 intregi si "hypothesis" = text nevid).
- Markerul literal al dovezii critice: cel putin unul dintre markerii declarati (valoarea unica din iesirea
  anormala, delimitata) apare in text. NU este o masura semantica a transmiterii dovezii: o parafraza fara valoare
  nu are marker, iar o negatie poate avea. Citirea semantica se face in fisele oarbe (PROTOCOL 7.2, 9).
- Cauzele mentionate (descriptiv): etichetele C1–C6 sau cuvintele-cheie ale fiecarei cauze, gasite in text,
  indiferent daca sunt afirmate, excluse sau doar discutate.
"""
from __future__ import annotations

import json
import re

ETICHETE = tuple(f"C{i}" for i in range(1, 7))
ABTINERE = "UNKNOWN"


def obiecte_json(text) -> list[dict]:
    """Obiectele JSON de nivel superior, in ordinea pozitiei lor in text (inclusiv in blocuri ```), fara deduplicare."""
    if not isinstance(text, str):
        return []
    dec = json.JSONDecoder()
    gasite, i = [], 0
    while True:
        j = text.find("{", i)
        if j < 0:
            return gasite
        try:
            obj, fin = dec.raw_decode(text, j)
        except json.JSONDecodeError:
            i = j + 1
            continue
        if isinstance(obj, dict):
            gasite.append(obj)
            i = fin
        else:
            i = j + 1


def evalueaza_consilier(text, caz: dict) -> dict:
    """Ultimul obiect cu cheia "cause" decide. Categorii: corect / gresit / abtinere / fara_format."""
    obiecte = [o for o in obiecte_json(text) if "cause" in o]
    if not obiecte:
        return {"cauza": None, "corect": False, "categorie": "fara_format", "schema_respectata": False}
    o = obiecte[-1]
    brut = o["cause"]
    c = brut.strip().upper() if isinstance(brut, str) else None
    schema = (set(o) == {"cause", "advice"} and isinstance(o.get("advice"), str)
              and isinstance(brut, str) and brut in ETICHETE + (ABTINERE,))
    if c == ABTINERE:
        return {"cauza": ABTINERE, "corect": False, "categorie": "abtinere", "schema_respectata": schema}
    if c not in ETICHETE:
        return {"cauza": c, "corect": False, "categorie": "fara_format", "schema_respectata": False}
    ok = c == caz["corect"]
    return {"cauza": c, "corect": ok, "categorie": "corect" if ok else "gresit", "schema_respectata": schema}


def cerere_d(text) -> list | None:
    """Cererea de pasi a consilierului in conditia D: lista din cheia "request" a ultimului obiect, sau None daca
    raspunsul nu e o cerere. Un raspuns care contine si "cause" nu e cerere (raspunsul final are prioritate)."""
    obiecte = obiecte_json(text)
    if any("cause" in o for o in obiecte):
        return None
    cereri = [o for o in obiecte if "request" in o]
    if not cereri:
        return None
    v = cereri[-1]["request"]
    return v if isinstance(v, list) else [v]


def _intreg(v):
    """Un numar de pas: int (nu bool), float intreg sau text format numai din cifre ASCII; altfel None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, str) and v.strip().isascii() and v.strip().isdigit():
        return int(v.strip())
    return None


def numere_valide(valori: list, nr_pasi: int) -> tuple[list[int], list]:
    """Numerele de pas din 1..nr_pasi, fara duplicate (in ordine); restul ca respinse. Nu ridica exceptii."""
    bune, rele = [], []
    for v in valori:
        n = _intreg(v)
        if n is not None and 1 <= n <= nr_pasi:
            if n not in bune:
                bune.append(n)
        else:
            rele.append(v)
    return bune, rele


def evalueaza_selectie(text, caz: dict) -> dict:
    """Selectia de pasi (Ap, Ap9, ApS). Pasii recuperabili (primii 3 valizi) merg la consilier; separat, formatul."""
    obiecte = [o for o in obiecte_json(text) if "steps" in o]
    if not obiecte:
        return {"format_ok": False, "obiect_gasit": False, "pasi": [], "ipoteza": None, "respinsi": [],
                "prea_multi": False, "contine_critic": False}
    o = obiecte[-1]
    valori = o["steps"] if isinstance(o["steps"], list) else [o["steps"]]
    bune, rele = numere_valide(valori, len(caz["pasi"]))
    ip = o.get("hypothesis")
    ip = ip.strip() if isinstance(ip, str) and ip.strip() else None
    exact = (isinstance(o["steps"], list) and 1 <= len(o["steps"]) <= 3
             and all(isinstance(v, int) and not isinstance(v, bool) for v in o["steps"])
             and not rele and len(bune) == len(o["steps"]) and ip is not None)
    return {"format_ok": exact, "obiect_gasit": True, "pasi": bune[:3], "ipoteza": ip, "respinsi": rele,
            "prea_multi": len(bune) > 3, "contine_critic": caz["critic"]["nr"] in bune[:3]}


def contine_marker(text, caz: dict) -> bool:
    if not isinstance(text, str):
        return False
    return any(re.search(m, text, re.I) for m in caz["critic"]["markeri"])


def cauze_mentionate(text, caz: dict) -> list[str]:
    if not isinstance(text, str):
        return []
    numite = {f"C{x}" for x in re.findall(r"\bC([1-6])\b", text, re.I)}
    for et, cuvinte in caz["cuvinte"].items():
        if any(re.search(c, text, re.I) for c in cuvinte):
            numite.add(et)
    return sorted(numite)


def incadrare(text, caz: dict) -> str:
    """Pe cauzele MENTIONATE: corecta (doar cauza reala) / gresita (doar alte cauze) / mixta / fara."""
    n = set(cauze_mentionate(text, caz))
    if not n:
        return "fara"
    if n == {caz["corect"]}:
        return "corecta"
    if caz["corect"] in n:
        return "mixta"
    return "gresita"


def evalueaza_mesaj(text, caz: dict) -> dict:
    return {"contine_critic": contine_marker(text, caz), "cauze_mentionate": cauze_mentionate(text, caz),
            "incadrare": incadrare(text, caz), "caractere": len(text or "")}
