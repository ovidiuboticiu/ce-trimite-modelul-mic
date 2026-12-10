"""Fluxul complet cu modele simulate, intr-un folder gol (cerinte_cod.md; L09, L16, L17, L18, L35, L42):
pilot (12 cazuri) cu erori de infrastructura, intrerupere si reluare, runtime schimbat, lansare dubla, plafonul de
cost, conditia D in una sau cinci ture, raportul pilotului, fisa oarba si arbitrajul, refuzurile inghetarii,
inghetarea, rularea principala si analiza executata o singura data.
"""
from __future__ import annotations

import importlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC / "scripts"))

import comun as C  # noqa: E402


def pregateste_folder(radacina: Path, cu_pilot: bool = True) -> None:
    for sub in ("scripts", "data", "raport"):
        shutil.copytree(SRC / sub, radacina / sub, ignore=shutil.ignore_patterns(
            "executor_*", "consilier_*", "plan_consilier_*", "apeluri_api.jsonl", "sesiuni.jsonl", "*.lock",
            "*.fragment", "SHA256SUMS", "__pycache__"))
    shutil.copy(SRC / "PROTOCOL.md", radacina / "PROTOCOL.md")
    (radacina / "rezultate").mkdir()
    shutil.copy(SRC / "rezultate" / "simulare_volum.json", radacina / "rezultate" / "simulare_volum.json")


class TestFlux(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="q58_"))
        pregateste_folder(self.dir)
        C.seteaza_radacina(self.dir)
        import analiza, api, ingheata, lmstudio, raport_pilot, ruleaza, simulare, statistica, verifica  # noqa
        self.m = {n: importlib.import_module(n) for n in ("analiza", "api", "ingheata", "lmstudio", "raport_pilot",
                                                          "ruleaza", "simulare", "statistica", "verifica")}
        self.m["statistica"].B_BOOTSTRAP = 200
        self.salvat = (dict(self.m["ruleaza"].PLAFON_USD), self.m["ruleaza"].PLAFON_FINAL,
                       self.m["lmstudio"].LIMITA_FINALA, dict(self.m["ruleaza"].COST_MAX_RULARE),
                       dict(self.m["lmstudio"].MAX_TOKENS), self.m["ruleaza"].COST_MAX_IMPLICIT,
                       self.m["verifica"].verifica_tag_si_radacina)

    def tearDown(self):
        R, L = self.m["ruleaza"], self.m["lmstudio"]
        R.PLAFON_USD.clear()
        R.PLAFON_USD.update(self.salvat[0])
        R.PLAFON_FINAL, L.LIMITA_FINALA = self.salvat[1], self.salvat[2]
        R.COST_MAX_RULARE.clear()
        R.COST_MAX_RULARE.update(self.salvat[3])
        L.MAX_TOKENS.clear()
        L.MAX_TOKENS.update(self.salvat[4])
        R.COST_MAX_IMPLICIT = self.salvat[5]
        self.m["verifica"].verifica_tag_si_radacina = self.salvat[6]
        C.seteaza_radacina(SRC)
        shutil.rmtree(self.dir, ignore_errors=True)

    # ---------------------------------------------------------------- ajutoare
    def local(self, faza, model, **kw):
        S, R = self.m["simulare"], self.m["ruleaza"]
        cazuri = C.incarca_cazuri(faza)
        return R.ruleaza(faza, "executor", model, apel_local=S.LMStudioSimulat(cazuri, **kw),
                         get_json=S.get_json_simulat(C.MODELE_LOCALE[model]), runtime_ls=S.runtime_ok,
                         intrare=lambda q: "")

    def prin_api(self, faza, etapa, **kw):
        S, R, A = self.m["simulare"], self.m["ruleaza"], self.m["api"]
        t = S.APISimulat(C.incarca_cazuri(faza), **kw)
        cl = A.Client("sk-ant-test-simulat", A.Registru(faza, "test"), transport=t, somn=lambda s: None)
        return R.ruleaza(faza, etapa, None, client_api=cl)

    def faza_completa(self, faza):
        for m in ("4B", "9B"):
            self.assertEqual(self.local(faza, m), 0)
        self.assertEqual(self.prin_api(faza, "curator"), 0)
        self.assertEqual(self.prin_api(faza, "consilier"), 0)

    # ---------------------------------------------------------------- testul
    def test_flux_complet(self):
        R, V, A, RP, I, L = (self.m[n] for n in ("ruleaza", "verifica", "api", "raport_pilot", "ingheata",
                                                  "lmstudio"))
        # Fluxul porneste din starea de dinaintea pilotului: limite si costuri provizorii.
        L.LIMITA_FINALA, R.PLAFON_FINAL = False, False
        L.MAX_TOKENS.update({"mesaj": 900, "selectie": 300})
        R.COST_MAX_RULARE.update({k: 0.04 for k in list(R.COST_MAX_RULARE)})
        R.COST_MAX_IMPLICIT = 0.04
        # 1. Lansare dubla: a doua pornire refuza (L17).
        with C.Rezervare("alt proces") as r:
            self.assertIsNotNone(r)
            self.assertEqual(self.local("pilot", "4B"), 2)
        # 2. Consilierul nu porneste inaintea executorilor.
        self.assertEqual(self.prin_api("pilot", "consilier"), 2)
        # 3. 4B: eroare HTTP, rationament, raspuns fara format si trunchiat, apoi intrerupere (Ctrl+C) si reluare.
        self.assertEqual(self.local("pilot", "4B", erori_la=(3,), rationament_la=(5,), fara_format_la=(7,),
                                    trunchiat_la=(8,), intrerupe_la=10), 0)
        st = V.stare_executor("pilot")["4B"]
        self.assertEqual(st["de_reluat"], 2)
        self.assertEqual(self.local("pilot", "4B"), 0)
        st = V.stare_executor("pilot")["4B"]
        self.assertTrue(st["incheiat"])
        self.assertEqual(st["valida"], 72)                                     # 12 cazuri x 3 repetari x 2
        jurnal = C.citeste_jsonl(C.cale_executor("pilot"))
        self.assertEqual(sum(1 for x in jurnal if x["stare"] == "INVALIDA"), 2)
        self.assertTrue(any(x["stare"] == "VALIDA" and x["evaluare"]["trunchiat"] for x in jurnal))
        # 4. 9B: runtime schimbat in timpul sesiunii -> oprire imediata (L32), apoi reluare.
        self.assertEqual(self.local("pilot", "9B", runtime_schimbat_la=6), 3)
        self.assertFalse(V.stare_executor("pilot")["9B"]["incheiat"])
        self.assertEqual(self.local("pilot", "9B"), 0)
        self.assertTrue(V.stare_executor("pilot")["9B"]["incheiat"])
        # 5. Curatorul: 529 reincercat intern, conexiune pierduta si model gresit -> invalide, reluate la final.
        self.assertEqual(self.prin_api("pilot", "curator", erori_la={2: 529}, conexiune_la=(4,),
                                       model_gresit_la=(7,)), 0)
        self.assertTrue(V.stare_executor("pilot")["S"]["incheiat"])
        self.assertEqual(A.sold("pilot")["apeluri_incerte"], 1)                # conexiunea pierduta: cost incert
        # 6. Consilierul: oprire curata la plafon (L42), apoi reluare cu plafonul restabilit.
        R.PLAFON_USD["pilot"] = A.sold("pilot")["total"] + 0.4
        self.assertEqual(self.prin_api("pilot", "consilier", maxim_la=(3,)), 4)
        self.assertLessEqual(A.sold("pilot")["total"], R.PLAFON_USD["pilot"])
        self.assertFalse(V.stare_consilier("pilot")["incheiat"])
        R.PLAFON_USD["pilot"] = 15.0
        self.assertEqual(self.prin_api("pilot", "consilier"), 0)
        self.assertTrue(V.stare_consilier("pilot")["incheiat"])
        cons = C.citeste_jsonl(C.cale_consilier("pilot"))
        self.assertTrue(any(x["evaluare"]["trunchiat"] for x in cons if x["stare"] == "VALIDA"))
        d = [x for x in cons if x["conditie"] == "D" and x["stare"] == "VALIDA"]
        ture = {len(x["rezultat"]["ture"]) for x in d}
        self.assertEqual(ture, {2, 5}, ture)                                   # D intr-o cerere si in cinci ture
        self.assertTrue(all(len(x["evaluare"]["pasi_primiti"]) <= 3 for x in d))
        lungi = [x for x in d if len(x["rezultat"]["ture"]) == 5]
        self.assertTrue(all(len(x["rezultat"]["raspunsuri_harness"]) == 4 for x in lungi))
        self.assertTrue(all(x["evaluare"]["dovada_primita"] for x in lungi))
        self.assertTrue(any("Already forwarded" in h for x in lungi for h in x["rezultat"]["raspunsuri_harness"]))
        self.assertTrue(any("No such recorded step" in h for x in lungi for h in x["rezultat"]["raspunsuri_harness"]))
        self.assertTrue(any("Over the limit" in h for x in lungi for h in x["rezultat"]["raspunsuri_harness"]))
        ok, probleme, _ = V.integritate("pilot")
        self.assertTrue(ok, probleme)
        # 7. Rularea principala e refuzata inainte de inghetare.
        self.assertEqual(self.local("principal", "4B"), 2)
        # 8. Raportul pilotului si fisa oarba; inghetarea refuza fara fisa completa, limite finale si repetitie.
        self.assertEqual(RP.main(["--faza", "pilot"]), 0)
        dosar = C.REZULTATE / "pilot"
        fisa = dosar / "fisa_oarba.csv"
        self.assertTrue(fisa.exists() and (dosar / "fisa_oracol.json").exists())
        antet = fisa.read_text(encoding="utf-8-sig").splitlines()[0]
        self.assertNotIn("oracol", antet)                                      # citirea e oarba
        pb = I.probleme_inghetare()
        self.assertTrue(any("fisa_oarba" in p for p in pb), pb)
        self.assertTrue(any("LIMITA_FINALA" in p for p in pb))
        self.assertTrue(any("repetitie" in p for p in pb))
        self.assertTrue(any("proiectia totala" in p for p in pb), pb)
        # 9. ChatGPT completeaza fisa (simulat); --compara scrie arbitrajul; arbitrul decide.
        randuri = RP.citeste_csv(fisa)
        for r in randuri:
            for col in RP.coloane_cititor(r["tip"]):
                r[col] = {"dovada_transmisa": "fidela", "diagnostic_afirmat": "C1", "cauza_raspuns": "C1",
                          "sfat_compatibil": "da"}[col]
        RP.scrie_csv(fisa, randuri, RP.COLOANE_OARBA)
        self.assertEqual(RP.main(["--faza", "pilot", "--compara"]), 0)
        arb = RP.citeste_csv(dosar / "fisa_arbitraj.csv")
        self.assertTrue(arb and any(r["dezacord"] == "da" for r in arb))
        self.assertLessEqual(sum(1 for r in arb if r["dezacord"] == "nu"), RP.ACORDURI_ARBITRATE)
        self.assertTrue(any("decizie_arbitru" in p for p in I.probleme_inghetare()))
        for r in arb:
            r["decizie_arbitru"], r["motiv"] = "oracol", "verificat pe text"
        RP.scrie_csv(dosar / "fisa_arbitraj.csv", arb, RP.COLOANE_ARBITRAJ)
        # Un rand modificat in fisa oarba e prins prin amprenta.
        randuri[0]["raspuns_model"] += " (editat)"
        RP.scrie_csv(fisa, randuri, RP.COLOANE_OARBA)
        self.assertTrue(any("nu mai corespund" in p for p in I.probleme_inghetare()))
        randuri[0]["raspuns_model"] = randuri[0]["raspuns_model"][:-len(" (editat)")]
        RP.scrie_csv(fisa, randuri, RP.COLOANE_OARBA)
        # Limitele, costurile maxime (cele observate) si plafoanele finale; repetitia scrisa.
        L.LIMITA_FINALA, R.PLAFON_FINAL = True, True
        L.MAX_TOKENS["mesaj"] = 3600
        R.COST_MAX_RULARE.update({k: 1.0 for k in list(R.COST_MAX_RULARE)})
        R.COST_MAX_IMPLICIT = 1.0
        C.scrie_json(C.REZULTATE / "repetitie.json", {"trecuta": True, "amprenta_cod": V.amprenta_cod()})
        self.assertTrue(any("proiectia totala" in p for p in I.probleme_inghetare()))
        R.COST_MAX_RULARE.update({k: 0.03 for k in list(R.COST_MAX_RULARE)})
        R.COST_MAX_RULARE[("sonnet", "Z")] = 0.0001                            # o conditie sub costul observat
        R.COST_MAX_IMPLICIT = 0.004
        pb = I.probleme_inghetare()
        self.assertTrue(any("e sub cel observat" in p for p in pb), pb)          # costul maxim prea mic
        observat = RP.raport("pilot")["cost_max_rulare"]
        R.COST_MAX_RULARE.clear()
        R.COST_MAX_RULARE.update({tuple(k.split("/")): v for k, v in observat.items()})
        R.COST_MAX_IMPLICIT = 0.0
        print("Proiectia simulata:", I.proiectie_principal())
        self.assertEqual(I.probleme_inghetare(), [])
        self.assertEqual(I.ingheata(), 0)
        self.assertIn("**Stare:** înghețat", (C.ROOT / "PROTOCOL.md").read_text(encoding="utf-8"))
        self.assertEqual(V.verifica_sums(), [])
        self.assertEqual(I.ingheata(), 2)                                       # o singura data
        # 10. Rularea principala (tagul Git nu exista in folderul temporar: verificarea lui e testata separat).
        self.assertTrue(V.verifica_tag_si_radacina())
        V.verifica_tag_si_radacina = lambda: []
        self.faza_completa("principal")
        self.assertLessEqual(A.sold("principal")["total"], R.PLAFON_USD["principal"])
        self.assertEqual(self.m["analiza"].main([]), 0)
        tab = (C.REZULTATE / "principal" / "tabele_raport.md").read_text(encoding="utf-8")
        self.assertIn("T1.", tab)
        self.assertEqual(self.m["analiza"].main([]), 2)
        self.assertEqual(self.local("principal", "4B"), 2)                    # dupa analiza: refuz
        # 11. Reproducerea tabelelor intr-un dosar nou da acelasi rezultat.
        repro = self.dir / "reproducere"
        self.assertEqual(self.m["analiza"].main(["--reproducere", str(repro)]), 0)
        self.assertEqual((repro / "tabele_raport.md").read_text(encoding="utf-8"), tab)
        # 12. Un fisier schimbat dupa inghetare: analiza si rularea refuza (L09).
        p = C.SCRIPTS / "oracol.py"
        p.write_text(p.read_text(encoding="utf-8") + "\n# schimbat\n", encoding="utf-8")
        self.assertTrue(V.verifica_sums())


if __name__ == "__main__":
    unittest.main()
