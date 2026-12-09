"""Cai, constante si utilitare comune (PROTOCOL 2, 4). Toate fisierele se scriu explicit in UTF-8 (L16)."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
for _flux in (sys.stdout, sys.stderr):            # consola Windows (cp1252): diacriticele nu opresc programul (L16)
    if hasattr(_flux, "reconfigure"):
        try:
            _flux.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

ROOT = Path(__file__).resolve().parent.parent          # radacina repo-ului = singurul folder activ (L17)
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
REZULTATE = ROOT / "rezultate"
SUMS = SCRIPTS / "SHA256SUMS"

FAZE = ("pilot", "minipilot", "principal")
REPETARI = 3
REPETARI_MINIPILOT = 3          # aceleasi cazuri pilot si 3 repetari, ca portile sa fie comparabile (auditul d71fa96)
# Repetarile consilierului Opus (descriptiv). Regula fixata dinainte (PROTOCOL 4.8): daca proiectia costului dupa
# pilot depaseste plafonul, Opus trece la 1 repetare; daca nici atunci nu ajunge, Opus iese din rularea principala (0).
REPETARI_OPUS = 3

# Executorii locali: eticheta -> ID LM Studio (confirmat in /v1/models la pilot; PROTOCOL 4.1).
MODELE_LOCALE = {"4B": "qwen3.5-4b", "9B": "qwen3.5-9b"}
CUANTIZARE = "Q4_K_M"
CONTEXT = 8192
RUNTIME = {"name": "llama.cpp-win-x86_64-avx2", "version": "2.86.1"}      # L32: citit la fiecare apel, nu declarat

# Consilierii (API Anthropic).
CONSILIERI = {"sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}

# Conditiile (PROTOCOL 2.1). Sursa dovezilor -> ce primeste consilierul.
#   A    mesajul liber compus de executorul 4B              A9   acelasi, executor 9B
#   Ap   pasii alesi de 4B (max 3), text brut                Ap9  acelasi, alesi de 9B
#   ApF  pasii din Ap + ipoteza lui 4B                       ApS  pasii alesi de Sonnet (curator puternic)
#   B    ultimii 3 pasi                                      C    transcrierea completa
#   D    ultimul pas + indexul comenzilor, max 3 pasi ceruti E    doar dovada critica (reper privilegiat)
#   Z    fara dovezi                                         AD / AK  mesajul A + dovada critica / + pas de control
CONDITII_SONNET = ("A", "A9", "Ap", "Ap9", "ApF", "ApS", "B", "C", "D", "E", "Z", "AD", "AK")
CONDITII_OPUS = ("A", "C")
DEPINDE_DE_EXECUTOR = {"A": "4B", "AD": "4B", "AK": "4B", "Ap": "4B", "ApF": "4B", "A9": "9B", "Ap9": "9B"}
SARCINI_EXECUTOR = ("mesaj", "selectie")          # A si Ap: doua apeluri locale pe (caz, repetare)

# Seed-urile: fiecare apel local primeste un seed unic, verificat fata de experimentele anterioare (L18).
SEED_BAZA = {("pilot", "4B"): 581_100_000, ("pilot", "9B"): 581_200_000, ("minipilot", "4B"): 581_300_000,
             ("minipilot", "9B"): 581_400_000, ("principal", "4B"): 581_500_000, ("principal", "9B"): 581_600_000}
SEED_ORDINE = {"pilot": 58_101, "minipilot": 58_102, "principal": 58_103}
SEED_DATE = {"pilot": 58_201, "principal": 58_202}
SEED_BOOTSTRAP = 58_301
SEED_SIMULARE = 58_302
SEED_ESANTION_VALIDARE = 58_303


def seteaza_radacina(p: Path) -> None:
    """Doar pentru testele automate si repetitia generala: muta toate caile intr-un folder temporar."""
    global ROOT, SCRIPTS, DATA, REZULTATE, SUMS
    ROOT = Path(p)
    SCRIPTS = ROOT / "scripts"
    DATA = ROOT / "data"
    REZULTATE = ROOT / "rezultate"
    SUMS = SCRIPTS / "SHA256SUMS"


class Rezervare:
    """Rezervare exclusiva unica pentru orice rulare, raport de pilot, inghetare sau analiza (L17). Fisierul se
    creeaza atomic; daca exista, al doilea proces refuza. Dupa o oprire brusca ramane si se sterge manual."""

    def __init__(self, scop: str):
        self.cale = DATA / ".rezervare.lock"
        self.scop = scop
        self.fd = None

    def __enter__(self):
        self.cale.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.fd = os.open(self.cale, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return None
        os.write(self.fd, f"{self.scop} | pid {os.getpid()} | {acum()}\n".encode("utf-8"))
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
            self.cale.unlink(missing_ok=True)
        return False


MESAJ_REZERVAT = ("OPRIT: experimentul este rezervat de alt proces (data/.rezervare.lock). Daca nu ruleaza nimic "
                  "altceva, verifica si sterge manual fisierul, apoi porneste din nou.")


def acum() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_text(t: str) -> str:
    return sha256_bytes(t.encode("utf-8"))


def sha256_fisier(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def citeste_json(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def scrie_json(p: Path, obiect) -> None:
    scrie_atomic(p, json.dumps(obiect, ensure_ascii=False, indent=1) + "\n")


def scrie_atomic(p: Path, text: str) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def adauga_linie(p: Path, obiect: dict) -> None:
    """Jurnal append-only: o linie JSON completa, urmata de flush si fsync (L18)."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obiect, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def citeste_jsonl(p: Path) -> list[dict]:
    """Citeste un jurnal complet. O linie corupta ridica ValueError (verificarea de integritate o raporteaza)."""
    p = Path(p)
    if not p.exists():
        return []
    return jsonl_din_octeti(p.read_bytes(), p.name)


def jsonl_din_octeti(b: bytes, nume: str = "jurnal") -> list[dict]:
    out = []
    for i, linie in enumerate(b.decode("utf-8").split("\n"), 1):
        if not linie.strip():
            continue
        try:
            out.append(json.loads(linie))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{nume}: linia {i} nu este JSON valid ({exc})") from exc
    return out


def repara_ultima_linie(p: Path) -> str | None:
    """O ultima linie incompleta (oprire brusca) se muta intr-un fisier .fragment (L18), fara a rescrie jurnalul."""
    p = Path(p)
    if not p.exists():
        return None
    b = p.read_bytes()
    if not b or b.endswith(b"\n"):
        return None
    taie = b.rfind(b"\n") + 1
    frag = p.with_name(p.name + ".fragment")
    with frag.open("ab") as f:
        f.write(b[taie:] + b"\n")
        f.flush()
        os.fsync(f.fileno())
    with p.open("r+b") as f:
        f.truncate(taie)
        f.flush()
        os.fsync(f.fileno())
    return f"ultima linie incompleta din {p.name} a fost mutata in {frag.name}"


# ---------------------------------------------------------------- caile fazelor

def set_cazuri(faza: str) -> str:
    """Pilotul si mini-pilotul folosesc cazurile pilot (separate de cele principale; PROTOCOL 7.1)."""
    return "principal" if faza == "principal" else "pilot"


def cale_cazuri(faza: str) -> Path:
    return DATA / ("cazuri.json" if set_cazuri(faza) == "principal" else "cazuri_pilot.json")


def incarca_cazuri(faza: str) -> dict[str, dict]:
    return {c["id"]: c for c in citeste_json(cale_cazuri(faza))["cazuri"]}


def cale_plan_executor(faza: str) -> Path:
    return DATA / f"plan_executor_{faza}.json"


def cale_plan_consilier(faza: str) -> Path:
    return DATA / f"plan_consilier_{faza}.json"


def cale_executor(faza: str) -> Path:
    return DATA / f"executor_{faza}.jsonl"


def cale_consilier(faza: str) -> Path:
    return DATA / f"consilier_{faza}.jsonl"


def cale_apeluri_api() -> Path:
    return DATA / "apeluri_api.jsonl"


def cale_sesiuni() -> Path:
    return DATA / "sesiuni.jsonl"
