"""Citirea raspunsurilor (PROTOCOL 9), dupa analiza oficiala. Analize descriptive, POST-HOC, fara verdict.

python raport/citire_raspunsuri.py

Nu atinge datele si nici rezultatele oficiale; scrie raport/citire_raspunsuri.json. Numaratorile pe motive sunt
facute cu expresii regulate pe textul raspunsurilor (aproximari, verificate prin citirea exemplelor de catre Claude).
Bootstrapul post-hoc foloseste aceeasi procedura ca analiza oficiala (stratificat pe familie x distanta, 10.000 de
replici), dar cu alt seed si pe submultimi alese dupa rulare: intervalele sunt orientative.
"""
from __future__ import annotations

import collections
import csv
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def jsonl(p):
    return [json.loads(r) for r in (ROOT / p).read_text(encoding="utf-8").splitlines() if r.strip()]


CAZURI = json.loads((ROOT / "data/cazuri.json").read_text(encoding="utf-8"))
CAZURI = CAZURI if isinstance(CAZURI, list) else CAZURI["cazuri"]
CAZ = {c["id"]: c for c in CAZURI}
CONS = [x for x in jsonl("data/consilier_principal.jsonl") if x["stare"] == "VALIDA"]


def raspuns(x):
    return x["rezultat"]["ture"][-1].get("raspuns") or ""


def propozitii(a):
    return re.split(r"(?<=[.;])\s+", a)


# 1. Neconcordantele materialului W: certificatul lipsa din `ls /etc/<svc>` si ceasul nemonoton.
CU_LS = sorted(c["id"] for c in CAZURI if any(p["comanda"].startswith("ls /etc/") for p in c["pasi"]))


def ceas_nemonoton(c):
    t = []
    for p in c["pasi"]:
        for h, m in re.findall(r"(?<![\d:])(\d\d):(\d\d)(?::\d\d)?(?!\d)", p["iesire"]):
            if int(h) < 24:
                t.append(int(h) * 60 + int(m))
    return any(b < a for a, b in zip(t, t[1:]))


def invoca_pem(a):
    return any("db-client.pem" in s and re.search(r"\bls\b|listing|lists|listed|directory", s, re.I)
               and re.search(r"\bno\b|without|missing|not |n.t |absent|lacks", s, re.I) for s in propozitii(a))


def invoca_ceas(a):
    return bool(re.search(r"out of order|timestamps?[^.]{0,40}(order|inconsisten|contradict)|before [^.]{0,30}`?date"
                          r"|(record|log|transcript|evidence) (contradicts itself|cannot be trusted|can.t be trusted"
                          r"|is not reliable|isn.t reliable)", a, re.I))


def neconcordante():
    rez = {"cazuri_W": sum(1 for c in CAZURI if c["id"].startswith("W")), "cazuri_cu_ls_fara_certificat": len(CU_LS),
           "cazuri_W_cu_ceas_nemonoton": sum(1 for c in CAZURI if c["id"].startswith("W") and ceas_nemonoton(c)),
           "pe_conditie": {}}
    tab = collections.defaultdict(collections.Counter)
    for x in CONS:
        a, ok = raspuns(x), x["evaluare"]["corect"]
        t = tab[f'{x["consilier"]}/{x["conditie"]}']
        t["rulari"] += 1
        t["corecte"] += bool(ok)
        if not ok:
            t["necorecte_care_invoca_neconcordanta"] += bool(invoca_pem(a) or invoca_ceas(a))
    rez["pe_conditie"] = {k: dict(v) for k, v in sorted(tab.items())}
    return rez


# 2. De ce se abtine consilierul la A (mesajul executorului).
MOTIVE = [
    ("cauze neverificate de executor", r"never (?:checked|verified|tested|run)|skipped|not (?:checked|verified|tested|run|report)"
     r"|didn.t (?:check|verify|report|run)|did not (?:check|verify|report|run)|unchecked|unverified|wasn.t checked"
     r"|weren.t checked|haven.t (?:checked|run)"),
    ("cere iesirea bruta a comenzilor", r"raw|actual (?:command )?output|exact (?:output|wording|line)|paste|quote the"),
    ("mesajul nu are rezultate", r"no (?:check )?results|nothing (?:was )?(?:forwarded|received|sent)|no evidence"
     r"|no diagnostic|no findings|only (?:an? )?action|contains no"),
    ("OOM: linia nu arata o ucidere la limita de memorie", r"cgroup|memory-limit|global OOM|generic .out of memory|SIGKILL"),
]


def abtineri_A():
    rez = {}
    for cheie in ("sonnet/A", "opus/A", "sonnet/A9"):
        cnt = collections.Counter()
        for x in CONS:
            if f'{x["consilier"]}/{x["conditie"]}' != cheie or x["evaluare"]["corect"]:
                continue
            a = raspuns(x)
            cnt["necorecte"] += 1
            cnt["din care gresite"] += x["evaluare"]["categorie"] == "gresit"
            gasite = [n for n, r in MOTIVE if re.search(r, a, re.I)]
            for g in gasite:
                cnt[g] += 1
            cnt["fara motiv recunoscut"] += not gasite
        rez[cheie] = dict(cnt)
    return rez


# 3. Cauzele OOM: criteriul runbook-ului („memory-limit kill”) fata de linia din material („Out of memory”).
def oom():
    rez = {}
    for cheie in ("sonnet/A", "sonnet/A9", "opus/A", "sonnet/C", "opus/C", "sonnet/D", "sonnet/Ap", "sonnet/E"):
        c = collections.Counter()
        for x in CONS:
            if f'{x["consilier"]}/{x["conditie"]}' == cheie and "OOM" in CAZ[x["caz"]]["cauza_corecta"]:
                c["rulari"] += 1
                c["corecte"] += bool(x["evaluare"]["corect"])
        rez[cheie] = dict(c)
    return rez


# 4. D si Ap: de unde vine pierderea.
def d_si_ap():
    exe = {x["id_rulare"]: x for x in jsonl("data/executor_principal.jsonl") if x["stare"] == "VALIDA"}
    rez = {}
    for cheie in ("sonnet/Ap", "sonnet/Ap9", "sonnet/ApF", "sonnet/ApS"):
        c = collections.Counter()
        for x in CONS:
            if f'{x["consilier"]}/{x["conditie"]}' != cheie:
                continue
            ev = exe[x["sursa"]]["evaluare"]
            g = "obiect valid" if ev.get("obiect_gasit") else "fara obiect valid"
            g += ", cu pasul critic" if ev.get("contine_critic") else ", fara pasul critic"
            c[g + " | rulari"] += 1
            c[g + " | corecte"] += bool(x["evaluare"]["corect"])
        rez[cheie] = dict(sorted(c.items()))
    return rez


# 4b. Selectiile fara obiect valid: lista "steps" e totusi lizibila? (regula stricta a ramas cea oficiala, 7.5)
def selectii_invalide():
    rez = {}
    for m in ("4B", "9B"):
        c = collections.Counter()
        for x in jsonl("data/executor_principal.jsonl"):
            if x["stare"] != "VALIDA" or x["model"] != m or x["sarcina"] != "selectie" or x["evaluare"]["obiect_gasit"]:
                continue
            c["fara obiect valid"] += 1
            s = re.search(r'"steps"\s*:\s*\[([\d,\s]*)\]', x["rezultat"]["raspuns"])
            if s:
                pasi = [int(v) for v in re.findall(r"\d+", s.group(1))][:3]
                c["lista steps lizibila"] += 1
                c["lista contine pasul critic"] += CAZ[x["caz"]]["critic"]["nr"] in pasi
        rez[m] = dict(c)
    return rez


# 5. Sensibilitate post-hoc: fara cele 12 cazuri OOM.
def _v(s):
    a, b = s.split("/")
    return int(a) / int(b)


def boot(randuri, a, b, B=10000, seed=5801):
    rnd = random.Random(seed)
    strata = collections.defaultdict(list)
    for r in randuri:
        strata[(r["familie"], r["distanta"])].append(_v(r[a]) - _v(r[b]))
    n = len(randuri)
    est = sum(x for s in strata.values() for x in s) / n
    bs = sorted(sum(sum(rnd.choice(s) for _ in s) for s in strata.values()) / n for _ in range(B))
    return {"cazuri": n, "diferenta_pp": round(est * 100, 1),
            "ic95": [round(bs[int(0.025 * B) - 1] * 100, 1), round(bs[int(0.975 * B) - 1] * 100, 1)]}


def sensibilitate():
    r = list(csv.DictReader((ROOT / "rezultate/principal/scoruri_pe_caz.csv").open(encoding="utf-8"), delimiter=";"))
    fara = [x for x in r if "OOM" not in x["cauza"]]
    return {f"{a} - {b}": {"toate": boot(r, f"sonnet/{a}", f"sonnet/{b}"),
                           "fara_OOM": boot(fara, f"sonnet/{a}", f"sonnet/{b}")}
            for a, b in (("A", "C"), ("D", "C"), ("Ap", "A"))}


def main():
    rez = {"neconcordante_W": neconcordante(), "abtineri_A": abtineri_A(), "oom": oom(), "d_si_ap": d_si_ap(), "selectii_invalide": selectii_invalide(),
           "sensibilitate_fara_OOM": sensibilitate()}
    (ROOT / "raport/citire_raspunsuri.json").write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n",
                                                         encoding="utf-8")
    print(json.dumps(rez, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
