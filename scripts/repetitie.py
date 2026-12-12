"""Repetitia generala (cerinte_cod.md; L48). Se ruleaza dupa corectura de dupa pilot si inainte de inghetare:

python scripts/repetitie.py

Nu face apeluri reale. Intr-un folder temporar, cu modelele simulate:
 0. testele automate (teste/) trec;
 1. cel mai rau caz in rularea principala: raspunsuri locale la limita de tokeni, fara format, erori HTTP, runtime
    schimbat, intrerupere si reluare; la API: costul fiecarei rulari la maximul declarat x1,5 (L42; D in cinci ture,
    fiecare la o cincime din maxim), 529, conexiune pierduta, model gresit, raspunsuri la limita. Separat: un plafon
    artificial mic trebuie sa opreasca rularea curat (cod 4), fara depasire; apoi, cu plafonul real, rularea trebuie
    sa se termine sub plafon. Fiecare categorie se numara exact, iar numarul rularilor valide pe celula
    (consilier, conditie) trebuie sa fie cel din planul consilierului;
 2. analiza inghetata ruleaza pe jurnalele simulate si produce toate tabelele raportului
    (rezultate/repetitie/tabele_raport_simulat.md); orice valoare lipsa se raporteaza;
 3. scheletul raportului (raport/schelet_raport.md) exista si are sectiunile modelului si locul fiecarui tabel;
 4. lista promisiunilor din PROTOCOL.md (rezultate/promisiuni.md): fiecare are verificarea din cod sau decizia
    autorului; un rand fara niciuna opreste repetitia.
Scrie rezultate/repetitie.json cu amprenta codului; inghetarea refuza fara ea (ingheata.py).
"""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402

SRC = C.ROOT
CUVINTE_PROMISIUNE = ("se verifică", "se reface", "se completează", "se fixează", "se consemnează",
                      "înainte de înghețare")
# Fiecare promisiune din protocol -> verificarea care o impune (fragmentul de text dupa care se recunoaste).
PROMISIUNI = [
    ("se verifică prin teste automate", "teste/ (rulate la pasul 0 al repetitiei)"),
    ("Tokenii promptului se compară în pilot", "raport_pilot.py: tokeni_prompt_min/max pe executor; explicatia "
                                               "unei diferente mari se consemneaza in PROTOCOL 12"),
    ("ID-ul modelului din fiecare răspuns se verifică", "api.interpreteaza, lmstudio.interpreteaza; teste/test_oracol"),
    ("Cea finală se fixează după pilot", "ingheata.probleme_inghetare: LIMITA_FINALA si limita >= 2 x cel mai lung"),
    ("Planul se verifică la fiecare reluare", "ruleaza._pregateste_consilier; verifica.integritate"),
    ("Plafonul se fixează peste această proiecție", "ingheata: PLAFON_FINAL, plafon <= 60 USD, cost maxim >= cel "
                                                    "observat; ruleaza._proiectie_cost refuza pornirea"),
    ("simularea se reface înainte de înghețare", "ingheata: simulare_volum.json corespunde planului final"),
    ("Coloana „acord” se completează", "raport_pilot.verifica_fisa, apelata de ingheata (L35)"),
    ("Ce verifică `scripts/ingheata.py` înainte de înghețare", "ingheata.probleme_inghetare"),
    ("iar commitul primește tagul `v1.1-inghetat`", "verifica.verifica_tag_si_radacina (tagul v1.1-inghetat pe HEAD); "
                                                     "repetitie.json cu amprenta codului corectat"),
    ("Acordul oracol–citire se consemnează în raport", "raport/schelet_raport.md, sectiunea 5.6 (verificata la pasul 3)"),
    ("o diferență mare între modele se explică înainte de înghețare", "decizia autorului, PROTOCOL 12"),
    ("**Stare:**", "antetul protocolului, trecut la „inghetat” de ingheata.actualizeaza_antet (L24)"),
    ("se adaugă o analiză descriptivă a acestor condiții", "analiza.py: acuratete_dupa_formatul_selectiei (T6), "
                                                          "verificata la pasul 2 al repetitiei"),
]
SECTIUNI_SCHELET = ["## Rezumat", "## Abstract", "## 1. Introducere", "## 2. Întrebarea", "## 3. Context",
                    "## 4. Metodă", "## 5. Desfășurare", "5.6 Validarea oracolului", "5.7 Abateri", "## 6. Rezultate",
                    "## 7. Comparația", "## 8. Discuție", "8.5 Ce ar fi schimbat concluzia", "## 9. Limite",
                    "## 10. Transparență", "## 11. Concluzie", "## Bibliografie", "## Anexe"]
TABELE = ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]        # T8 si T9 sunt anexe descriptive


def promisiuni(text: str) -> list[dict]:
    """Propozitiile protocolului cu cuvintele-cheie, fiecare cu verificarea ei (sau None)."""
    rez = []
    for linie in text.splitlines():
        for prop in re.split(r"(?<=[.;:])\s+(?=[A-ZĂÂÎȘȚ*(])", linie):
            if any(k in prop for k in CUVINTE_PROMISIUNE):
                ver = next((v for frag, v in PROMISIUNI if frag in prop), None)
                rez.append({"promisiune": prop.strip(" -"), "verificare": ver})
    return rez


def _module():
    nume = ("analiza", "api", "ingheata", "lmstudio", "raport_pilot", "ruleaza", "simulare", "statistica",
            "verifica")
    return {n: importlib.import_module(n) for n in nume}


def cel_mai_rau_caz(dosar: Path, rap: dict) -> list[str]:
    """Rularea principala simulata in cel mai rau caz, intr-o copie a repo-ului."""
    pb = []
    for sub in ("scripts", "data", "raport"):
        shutil.copytree(SRC / sub, dosar / sub, ignore=shutil.ignore_patterns(
            "executor_*", "consilier_*", "plan_consilier_*", "apeluri_api.jsonl", "sesiuni.jsonl", "*.lock",
            "*.fragment", "SHA256SUMS", "__pycache__"))
    shutil.copy(SRC / "PROTOCOL.md", dosar / "PROTOCOL.md")
    (dosar / "rezultate").mkdir()
    C.seteaza_radacina(dosar)
    M = _module()
    R, V, A, S, L = M["ruleaza"], M["verifica"], M["api"], M["simulare"], M["lmstudio"]
    M["statistica"].B_BOOTSTRAP = 1000
    # Starea „inghetat” a copiei: manifestul si repetitia (doar in folderul temporar).
    C.scrie_atomic(C.SUMS, V.text_manifest())
    C.scrie_json(C.REZULTATE / "repetitie.json", {"trecuta": True, "amprenta_cod": V.amprenta_cod()})
    V.verifica_tag_si_radacina = lambda: []        # copia nu e un depozit Git; verificarea tagului e in teste/test_flux
    cazuri = C.incarca_cazuri("principal")
    faza = "principal"

    def local(model, **kw):
        return R.ruleaza(faza, "executor", model, apel_local=S.LMStudioSimulat(cazuri, **kw),
                         get_json=S.get_json_simulat(C.MODELE_LOCALE[model]), runtime_ls=S.runtime_ok,
                         intrare=lambda q: "")

    def conditii_posibile(m0: str, cons: str) -> list[str]:
        """Conditiile compatibile cu textul cererii (Ap, Ap9 si ApS au acelasi text: se ia maximul lor)."""
        if "## Requests" in m0:
            return ["D"]
        if "complete record" in m0:
            return ["C"]
        if cons == "opus":
            return ["A"]
        if "also attached" in m0:
            return ["AD", "AK"]
        if "current hypothesis" in m0 or "stated no hypothesis" in m0:
            return ["ApF"]
        if "selected by the junior agent" in m0 or "selected no steps" in m0:
            return ["Ap", "Ap9", "ApS"]
        if "last 3 recorded steps" in m0:
            return ["B"]
        if "Nothing was forwarded" in m0:
            return ["Z"]
        if "forwarded this recorded step" in m0:
            return ["E"]
        return ["A", "A9"]

    class CostMaxim(S.APISimulat):
        """Fiecare rulare costa exact maximul declarat x1,5 (D: cinci ture, fiecare cu o cincime)."""

        def __call__(self, corp, antete):
            cod, text = super().__call__(corp, antete)
            if cod != 200:
                return cod, text
            r = json.loads(text)
            m0 = corp["messages"][0]["content"]
            if corp["system"].startswith("You are an operations agent"):
                tinta = R.cost_max("S", "selectie")
            else:
                cons = "opus" if corp["model"] == C.CONSILIERI["opus"] else "sonnet"
                cond = conditii_posibile(m0, cons)
                tinta = max(R.cost_max(cons, k) for k in cond) / (5 if cond == ["D"] else 1)
            tinta *= R.MARJA_PROIECTIE
            p = A.PRETURI[corp["model"]]
            r["usage"] = {"input_tokens": 0, "output_tokens": int(tinta * 1e6 / p["out"])}
            return 200, json.dumps(r)

    def prin_api(etapa, **kw):
        t = CostMaxim(cazuri, mod_d="pe_rand", **kw)
        return R.ruleaza(faza, etapa, None, client_api=A.Client("sk-ant-test-simulat", A.Registru(faza, "repetitie"), transport=t,
                                                                somn=lambda s: None))

    # Executorii: 4B la limita de tokeni peste tot, cu erori si o intrerupere; 9B cu runtime schimbat si fara format.
    if local("4B", lungime_maxima=True, erori_la=(4, 50), intrerupe_la=120) != 0:
        pb.append("4B: prima sesiune nu s-a oprit curat la intrerupere")
    if local("4B", lungime_maxima=True) != 0:
        pb.append("4B: reluarea nu s-a incheiat")
    if local("9B", runtime_schimbat_la=30) != 3:
        pb.append("9B: runtime-ul schimbat nu a oprit sesiunea")
    if local("9B", fara_format_la=(5, 6, 7)) != 0:
        pb.append("9B: reluarea nu s-a incheiat")
    if prin_api("curator", erori_la={3: 529}, conexiune_la=(10,), model_gresit_la=(20,)) != 0:
        pb.append("curatorul nu s-a incheiat")
    # Consilierul: intai un plafon artificial mic (oprire curata), apoi plafonul real.
    plafon_real = R.PLAFON_USD[faza]
    plafon_mic = A.sold(faza)["total"] + 1.0
    R.PLAFON_USD[faza] = plafon_mic
    try:
        R._proiectie_cost_original = R._proiectie_cost
        R._proiectie_cost = lambda f, e: None                    # doar pentru oprirea la plafonul artificial
        cod = prin_api("consilier", maxim_la=(15,))
    finally:
        R._proiectie_cost = R._proiectie_cost_original
        R.PLAFON_USD[faza] = plafon_real
    sold_mic = A.sold(faza)["total"]
    rap["plafon_artificial"] = {"plafon_usd": round(plafon_mic, 4), "cod": cod, "sold_usd": sold_mic}
    if cod != 4:
        pb.append(f"consilierul nu s-a oprit la plafonul artificial (cod {cod})")
    if sold_mic > plafon_mic:
        pb.append("costul a depasit plafonul artificial")
    cod = prin_api("consilier")
    if cod != 0:
        pb.append(f"consilierul nu s-a incheiat sub plafonul real (cod {cod}; proiectia depaseste plafonul?)")
    sold = A.sold(faza)
    if sold["total"] > plafon_real:
        pb.append(f"costul total {sold['total']:.2f} USD depaseste plafonul {plafon_real} USD")
    # Numararea categoriilor.
    ex = C.citeste_jsonl(C.cale_executor(faza))
    valid4 = [x for x in ex if x["model"] == "4B" and x["stare"] == "VALIDA"]
    if not valid4 or not all(x["evaluare"]["trunchiat"] for x in valid4):
        pb.append("raspunsurile 4B la limita nu sunt toate numarate ca trunchiate")
    inv = {m: sum(1 for x in ex if x["model"] == m and x["stare"] == "INVALIDA") for m in ("4B", "9B", "S")}
    if inv != {"4B": 2, "9B": 1, "S": 2}:
        pb.append(f"rularile invalide numarate gresit: {inv} (asteptat 4B 2, 9B 1, S 2)")
    # Celulele: fiecare rulare planificata a consilierului are exact o rulare valida (Codex 15).
    pc = C.citeste_json(C.cale_plan_consilier(faza))
    cons = C.citeste_jsonl(C.cale_consilier(faza))
    valide = {x["id_rulare"] for x in cons if x["stare"] == "VALIDA"}
    lipsa_plan = [x["id"] for x in pc["rulari"] if x["id"] not in valide]
    if lipsa_plan:
        pb.append(f"{len(lipsa_plan)} rulari planificate fara rulare valida (ex. {lipsa_plan[:3]})")
    celule = {}
    for x in pc["rulari"]:
        celule[f"{x['consilier']}/{x['conditie']}"] = celule.get(f"{x['consilier']}/{x['conditie']}", 0) + 1
    gasite = {}
    for x in cons:
        if x["stare"] == "VALIDA":
            k = f"{x['consilier']}/{x['conditie']}"
            gasite[k] = gasite.get(k, 0) + 1
    if gasite != celule:
        pb.append(f"rularile valide pe celula difera de plan: {gasite} fata de {celule}")
    d = [x for x in cons if x["stare"] == "VALIDA" and x["conditie"] == "D"]
    if not d or any(len(x["rezultat"]["ture"]) != 5 or len(x["rezultat"]["raspunsuri_harness"]) != 4 for x in d):
        pb.append("conditia D nu a parcurs cinci ture in toate rularile (cel mai rau caz)")
    ff = sum(1 for x in ex if x["model"] == "9B" and x["stare"] == "VALIDA" and x["sarcina"] == "selectie"
             and not x["evaluare"]["format_ok"])
    ok, probleme, numar = V.integritate(faza)
    if not ok:
        pb.append("integritate: " + "; ".join(probleme[:5]))
    if V.faza_incheiata(faza):
        pb.append("rularea principala simulata nu e incheiata: " + "; ".join(V.faza_incheiata(faza)))
    rap["cel_mai_rau_caz"] = {"sold_usd": sold, "plafon_usd": plafon_real, "invalide": inv,
                              "selectii_9B_fara_format": ff, "stare": numar, "celule": celule,
                              "rulari_d": len(d)}
    # 2. Analiza pe datele simulate.
    An = M["analiza"]
    rez = An.analizeaza(faza)
    tab = An.tabele(rez)
    lipsa = [f"{r['consilier']}/{r['conditie']}" for r in rez["acuratete"] if r["estimare"] is None]
    lipsa += [r["comparatie"] for r in rez["confirmatorii"] + rez["descriptive"] if r["estimare"] is None]
    if lipsa:
        pb.append("valori lipsa in tabelele simulate (de explicat inainte de inghetare): " + ", ".join(lipsa))
    rap["analiza_simulata"] = {"verdicte": {r["comparatie"]: r["verdict"] for r in rez["confirmatorii"]},
                               "valori_lipsa": lipsa}
    C.seteaza_radacina(SRC)
    C.scrie_atomic(SRC / "rezultate" / "repetitie" / "tabele_raport_simulat.md",
                   "<!-- Date SIMULATE (repetitia generala), nu rezultate reale. -->\n" + tab)
    return pb


def main() -> int:
    rap, pb = {"ora_utc": C.acum()}, []
    # 0. Testele automate.
    t = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "teste"], cwd=SRC,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rap["teste"] = (t.stdout + t.stderr).strip().splitlines()[-3:]
    if t.returncode != 0:
        pb.append("testele automate nu trec:\n" + (t.stdout + t.stderr)[-3000:])
    # 1-2. Cel mai rau caz si analiza pe date simulate.
    dosar = Path(tempfile.mkdtemp(prefix="q58_repetitie_"))
    jurnal = io.StringIO()
    try:
        print("Cel mai rau caz, pe rularea principala simulata (cateva minute)...")
        with contextlib.redirect_stdout(jurnal):
            pb += cel_mai_rau_caz(dosar, rap)
        C.scrie_atomic(SRC / "rezultate" / "repetitie" / "jurnal_simulare.txt", jurnal.getvalue()[-200000:])
    finally:
        C.seteaza_radacina(SRC)
        shutil.rmtree(dosar, ignore_errors=True)
    # 3. Scheletul raportului.
    schelet = SRC / "raport" / "schelet_raport.md"
    if not schelet.exists():
        pb.append("lipseste raport/schelet_raport.md")
    else:
        s = schelet.read_text(encoding="utf-8")
        pb += [f"scheletul raportului nu are „{x}”" for x in SECTIUNI_SCHELET + TABELE if x not in s]
    # 4. Promisiunile.
    lista = promisiuni((SRC / "PROTOCOL.md").read_text(encoding="utf-8"))
    rand = ["# Promisiunile protocolului și verificarea lor (generat de `scripts/repetitie.py`)", "",
            "| # | Promisiunea | Verificarea sau decizia |", "|---|---|---|"]
    for i, p in enumerate(lista, 1):
        rand.append(f"| {i} | {p['promisiune'].replace('|', '/')} | {p['verificare'] or '**LIPSĂ**'} |")
    C.scrie_atomic(SRC / "rezultate" / "promisiuni.md", "\n".join(rand) + "\n")
    fara = [p["promisiune"] for p in lista if p["verificare"] is None]
    if fara:
        pb.append("promisiuni fara verificare: " + " | ".join(fara))
    import verifica as V
    rap.update({"trecuta": not pb, "probleme": pb, "amprenta_cod": V.amprenta_cod(), "promisiuni": len(lista)})
    C.scrie_json(SRC / "rezultate" / "repetitie.json", rap)
    print("REPETITIA GENERALA A TRECUT" if not pb else "REPETITIA GENERALA NU A TRECUT:\n  " + "\n  ".join(pb))
    return 0 if not pb else 1


if __name__ == "__main__":
    sys.exit(main())
