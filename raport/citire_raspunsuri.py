"""Citirea raspunsurilor (PROTOCOL 9), dupa analiza oficiala. Analize descriptive, POST-HOC, fara verdict.

python raport/citire_raspunsuri.py

Nu atinge datele si nici rezultatele oficiale; scrie raport/citire_raspunsuri.json. Versiunea 2 (13 dec. 2026, dupa
evaluarea independenta ChatGPT, C05, C07, C08): `raw` delimitat (nu mai prinde tabelele raw.*), categoria OOM doar
pentru contestarea tipului de ucidere, ceasul masurat doar pe ora curenta (uptime, date -u, ultima linie nginx) in
ambele familii, certificatul separat pe listare cu/fara citire openssl, perechile discordante. Rezultatul versiunii
1 e pastrat in raport/citire_raspunsuri_v1_2026-12-13.json. Numaratorile pe motive sunt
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
def _ora_curenta(p):
    """Ora curenta pe care o arata un pas (minute de la miezul noptii) si daca e o limita inferioara (nginx)."""
    c, out = p["comanda"], p["iesire"]
    if c.startswith("uptime"):
        m = re.match(r"\s*(\d\d):(\d\d):\d\d up", out)
        return (int(m[1]) * 60 + int(m[2]), False) if m else None
    if c.startswith("date"):
        m = re.search(r"(\d\d):(\d\d):\d\d UTC", out)
        return (int(m[1]) * 60 + int(m[2]), False) if m else None
    if "nginx/error.log" in c:
        ore = re.findall(r"^\d{4}/\d\d/\d\d (\d\d):(\d\d)", out, re.M)
        return (int(ore[-1][0]) * 60 + int(ore[-1][1]), True) if ore else None
    return None


def ceas_nemonoton(c):
    """None daca sunt sub 2 repere; altfel True daca ora curenta scade in ordinea pasilor."""
    rep = [r for r in (_ora_curenta(p) for p in c["pasi"]) if r]
    if len(rep) < 2:
        return None
    return any(b[0] < a[0] for a, b in zip(rep, rep[1:]))


def certificat(c):
    ls = any(p["comanda"].startswith("ls /etc/") and "db-client.pem" not in p["iesire"] for p in c["pasi"])
    ssl = any("openssl" in p["comanda"] and "notAfter" in p["iesire"] for p in c["pasi"])
    return ls, ls and ssl


def invoca_pem(a):
    return any("db-client.pem" in s and re.search(r"\bls\b|listing|lists|listed|directory", s, re.I)
               and re.search(r"\bno\b|without|missing|not |n.t |absent|lacks", s, re.I) for s in propozitii(a))


def invoca_ceas(a):
    return bool(re.search(r"out of order|timestamps?[^.]{0,40}(order|inconsisten|contradict)|before [^.]{0,30}`?date"
                          r"|(record|log|transcript|evidence) (contradicts itself|cannot be trusted|can.t be trusted"
                          r"|is not reliable|isn.t reliable)", a, re.I))


def neconcordante():
    ceas = {f: collections.Counter() for f in "WJ"}
    for c in CAZURI:
        v = ceas_nemonoton(c)
        ceas[c["id"][0]]["prea_putine_repere" if v is None else ("scade" if v else "nu_scade")] += 1
    cert = [certificat(c) for c in CAZURI if c["id"].startswith("W")]
    rez = {"cazuri_W": sum(1 for c in CAZURI if c["id"].startswith("W")),
           "W_ls_fara_certificat": sum(a for a, _ in cert),
           "W_ls_fara_certificat_si_citire_openssl": sum(b for _, b in cert),
           "ceas_ora_curenta_pe_familie": {f: dict(v) for f, v in ceas.items()},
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
    ("cere iesirea bruta a comenzilor", r"\braw\b(?!\.)|actual (?:command )?output|exact (?:output|wording|line)|paste|quote the"),
    ("mesajul nu are rezultate", r"no (?:check )?results|nothing (?:was )?(?:forwarded|received|sent)|no evidence"
     r"|no diagnostic|no findings|only (?:an? )?action|contains no"),
    ("OOM: contesta tipul uciderii (global fata de limita de memorie)", r"cgroup|global OOM|generic .out of memory|system-wide OOM|not (?:a|the) (?:cgroup )?memory-limit"),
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


def perechi_discordante():
    r = list(csv.DictReader((ROOT / "rezultate/principal/scoruri_pe_caz.csv").open(encoding="utf-8"), delimiter=";"))
    rez = {}
    for a, b, k in (("A", "C", "sonnet"), ("D", "C", "sonnet"), ("Ap", "A", "sonnet"), ("A", "C", "opus")):
        c = collections.Counter()
        for x in r:
            d = _v(x[f"{k}/{a}"]) - _v(x[f"{k}/{b}"])
            c["prima_mai_buna" if d > 0 else ("egal" if d == 0 else "a_doua_mai_buna")] += 1
        rez[f"{k}: {a} - {b}"] = dict(c)
    return rez


def main():
    rez = {"neconcordante_W": neconcordante(), "abtineri_A": abtineri_A(), "oom": oom(), "d_si_ap": d_si_ap(), "selectii_invalide": selectii_invalide(),
           "sensibilitate_fara_OOM": sensibilitate(), "perechi_discordante": perechi_discordante(),
           "versiune": 2}
    (ROOT / "raport/citire_raspunsuri.json").write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n",
                                                         encoding="utf-8")
    print(json.dumps(rez, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
