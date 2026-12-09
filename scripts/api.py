"""Apelurile catre API-ul Anthropic: consilierii (Sonnet 5.5, Opus 5.5) si curatorul puternic (Sonnet 5.5).
Preluat din stabilitatea-noveltygate, cu registrul costurilor pe faza (PROTOCOL 4.2, 4.7; L05, L15, L42, L47).

- ID-ul modelului se trimite explicit; un model diferit in raspuns = rulare INVALIDA (L05).
- Sonnet 5.5 si Opus 5.5 resping parametrii de esantionare (temperature, top_p, top_k): nu se trimit.
- Rationamentul: Sonnet 5.5 nu accepta oprirea lui; setarea cea mai mica este `between_tools` (fara rationament
  inainte de raspuns; fara unelte in cerere, raspunsul e doar text). La Opus 5.5 rationamentul adaptiv nu se poate
  opri; se cere efortul cel mai mic („low”). Blocurile de rationament se numara si se consemneaza la fiecare apel.
- Fiecare apel platit se inregistreaza „trimis” inainte si „primit” dupa, cu costul calculat din `usage`; un apel
  fara „primit” rezerva un cost incert pana la reconcilierea din Consola (registrul din stabilitatea-noveltygate).
- Orice eroare de infrastructura pastreaza etapa, mesajul, corpul raspunsului HTTP si calea jurnalului (L15).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
import uuid

import comun as C

URL = "https://api.anthropic.com/v1/messages"
VERSIUNE_API = "2023-06-01"
PARAMETRI_MODEL = {
    "claude-sonnet-5-5": {"thinking": {"type": "between_tools"}, "output_config": {"effort": "medium"}},
    "claude-opus-5-5": {"output_config": {"effort": "low"}},
}
MAX_TOKENS = {"claude-sonnet-5-5": 1000, "claude-opus-5-5": 4000}      # Opus: rationamentul intra in iesire
# Preturi verificate pe 9 dec. 2026 (platform.claude.com, pagina de preturi; USD pe milion de tokeni).
PRETURI = {
    "claude-sonnet-5-5": {"in": 2.0, "out": 10.0, "cache_citire": 0.10, "cache_scriere": 2.5},
    "claude-opus-5-5": {"in": 4.0, "out": 20.0, "cache_citire": 0.20, "cache_scriere": 5.0},
}
COST_INCERT_APEL = 0.25          # rezervat pentru un apel trimis fara raspuns inregistrat
CODURI_REINCERCARE = (429, 500, 502, 503, 504, 529)
OPRIRI_ACCEPTATE = ("end_turn", "max_tokens", "refusal")   # max_tokens si refusal = raspunsuri ale modelului


class EroareInfrastructura(Exception):
    """Rulare INVALIDA: nu tine de model. `detalii`: diagnosticul complet (L15)."""

    def __init__(self, mesaj: str, etapa: str, corp_http: str | None = None, cost: float = 0.0):
        super().__init__(mesaj)
        self.detalii = {"ruta": URL, "etapa": etapa, "mesaj": mesaj, "corp_http": corp_http,
                        "fisier_iesire": str(C.cale_apeluri_api())}
        self.cost = cost


class EroareConfigurare(SystemExit):
    """Cheie gresita sau cerere respinsa (400/401/403/404): opreste sesiunea, nu doar rularea."""


def cheie() -> str:
    """Din variabila ANTHROPIC_API_KEY sau din Windows Credential Manager (serviciul folosit in
    stabilitatea-noveltygate). Cheia nu se scrie niciodata in fisiere, jurnale sau mesaje."""
    v = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if v:
        return v
    try:
        import keyring
        return (keyring.get_password("ExploratorConexiuni", "anthropic") or "").strip()
    except Exception:
        return ""


def cost_apel(model: str, usage: dict) -> float:
    p = PRETURI[model]
    return ((usage.get("input_tokens") or 0) * p["in"] + (usage.get("output_tokens") or 0) * p["out"]
            + (usage.get("cache_read_input_tokens") or 0) * p["cache_citire"]
            + (usage.get("cache_creation_input_tokens") or 0) * p["cache_scriere"]) / 1e6


class Registru:
    """Registrul apelurilor platite (data/apeluri_api.jsonl), append-only (L18)."""

    def __init__(self, faza: str, sesiune: str):
        self.faza, self.sesiune = faza, sesiune
        C.repara_ultima_linie(C.cale_apeluri_api())

    def trimis(self, model: str, id_rulare: str) -> str:
        aid = uuid.uuid4().hex
        C.adauga_linie(C.cale_apeluri_api(), {"tip": "trimis", "id": aid, "faza": self.faza, "sesiune": self.sesiune,
                                              "model": model, "id_rulare": id_rulare, "ora_utc": C.acum()})
        return aid

    def primit(self, aid: str, cost: float, **detalii) -> None:
        C.adauga_linie(C.cale_apeluri_api(), {"tip": "primit", "id": aid, "cost": round(float(cost), 6),
                                              "ora_utc": C.acum(), **detalii})


def sold(faza: str | None = None) -> dict:
    """Costul cunoscut + costul incert rezervat (apeluri trimise fara raspuns), pe faza sau total."""
    apeluri = C.citeste_jsonl(C.cale_apeluri_api())
    primite = {a["id"]: a for a in apeluri if a.get("tip") == "primit"}
    trimise = [a for a in apeluri if a.get("tip") == "trimis" and (faza is None or a.get("faza") == faza)]
    cunoscut = sum(float(primite[a["id"]].get("cost") or 0) for a in trimise if a["id"] in primite)
    incerte = [a for a in trimise if a["id"] not in primite]
    return {"cunoscut": round(cunoscut, 6), "apeluri_incerte": len(incerte),
            "total": round(cunoscut + len(incerte) * COST_INCERT_APEL, 6)}


def transport_http(corp: dict, antete: dict, timeout: float = 300) -> tuple[int, str]:
    cerere = urllib.request.Request(URL, data=json.dumps(corp).encode("utf-8"), headers=antete, method="POST")
    try:
        with urllib.request.urlopen(cerere, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def cerere(model: str, system: str, mesaje: list[dict]) -> dict:
    """Cererea exact cum pleaca (fara parametri de esantionare, fara prefill, fara unelte)."""
    return {"model": model, "max_tokens": MAX_TOKENS[model], "system": system, "messages": mesaje,
            **PARAMETRI_MODEL[model]}


class Client:
    """Messages API, fara cache de raspunsuri: fiecare apel e independent."""

    def __init__(self, cheie_api: str, registru: Registru, transport=transport_http, somn=time.sleep):
        if not cheie_api:
            raise SystemExit("Lipseste cheia Anthropic (variabila ANTHROPIC_API_KEY sau Credential Manager).")
        self.cheie, self.registru, self.transport, self.somn = cheie_api, registru, transport, somn

    def _fara_cheie(self, text: str) -> str:
        return text.replace(self.cheie, "***") if self.cheie else text

    def apel(self, model: str, system: str, mesaje: list[dict], id_rulare: str) -> dict:
        corp = cerere(model, system, mesaje)
        antete = {"x-api-key": self.cheie, "anthropic-version": VERSIUNE_API, "content-type": "application/json"}
        aid = self.registru.trimis(model, id_rulare)
        t0 = time.monotonic()
        ultima = None
        for incercare in range(4):
            try:
                cod, text = self.transport(corp, antete)
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                raise EroareInfrastructura(f"conexiune: {e!r}", "retea")      # cost incert: ramane rezervat
            if cod == 200:
                break
            ultima = (cod, self._fara_cheie(text))
            if cod in CODURI_REINCERCARE and incercare < 3:
                self.somn(10 * (incercare + 1))
                continue
            self.registru.primit(aid, 0.0, eroare=f"HTTP {cod}")
            if cod in (400, 401, 403, 404):
                raise EroareConfigurare(f"HTTP {cod} (cerere sau cheie respinsa; oprire). Corp: {ultima[1][:3000]}")
            raise EroareInfrastructura(f"HTTP {cod}", "http", ultima[1])
        else:
            self.registru.primit(aid, 0.0, eroare=f"HTTP {ultima[0]}")
            raise EroareInfrastructura(f"HTTP {ultima[0]} dupa reincercari", "http", ultima[1])
        durata = time.monotonic() - t0
        try:
            r = json.loads(text)
        except json.JSONDecodeError:
            raise EroareInfrastructura("raspuns HTTP 200 cu JSON corupt", "decodare", self._fara_cheie(text))
        return interpreteaza(r, model, durata, self.registru, aid)


def interpreteaza(r, model: str, durata: float, registru: Registru | None = None, aid: str | None = None) -> dict:
    """Valideaza raspunsul si provenienta; inregistreaza costul. Separata de `apel` ca sa poata fi testata."""
    corp = json.dumps(r, ensure_ascii=False)[:20000]
    if not isinstance(r, dict):
        raise EroareInfrastructura("raspunsul nu este un obiect JSON", "structura", corp)
    u = r.get("usage") if isinstance(r.get("usage"), dict) else {}
    cost = cost_apel(model, u)
    blocuri = r.get("content") if isinstance(r.get("content"), list) else []
    rationament = sum(1 for b in blocuri if isinstance(b, dict) and b.get("type") in ("thinking", "redacted_thinking"))
    if registru is not None:
        registru.primit(aid, cost, model_raspuns=r.get("model"), stop_reason=r.get("stop_reason"),
                        tokeni_intrare=u.get("input_tokens"), tokeni_iesire=u.get("output_tokens"),
                        blocuri_rationament=rationament)
    if r.get("model") != model:                                                              # L05
        raise EroareInfrastructura(f"model diferit sau absent in raspuns: {r.get('model')!r}", "provenienta", corp,
                                   cost)
    if not isinstance(r.get("content"), list):
        raise EroareInfrastructura("raspuns fara lista content", "structura", corp, cost)
    if r.get("stop_reason") not in OPRIRI_ACCEPTATE:
        raise EroareInfrastructura(f"oprire neasteptata: {r.get('stop_reason')!r}", "oprire", corp, cost)
    text = "".join(b.get("text", "") for b in blocuri if isinstance(b, dict) and b.get("type") == "text")
    return {"raspuns": text, "stop_reason": r.get("stop_reason"), "model": r.get("model"), "id_mesaj": r.get("id"),
            "tokeni_intrare": u.get("input_tokens"), "tokeni_iesire": u.get("output_tokens"),
            "blocuri_rationament": rationament, "cost": round(cost, 6), "durata_s": round(durata, 3)}
