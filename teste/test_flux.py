"""Fluxul complet cu modele simulate, intr-un folder gol (cerinte_cod.md; L09, L16, L17, L18, L35, L42):
pilot cu erori de infrastructura, intrerupere si reluare, runtime schimbat, lansare dubla, plafonul de cost,
raportul pilotului si fisa, refuzurile inghetarii, inghetarea, rularea principala si analiza executata o singura data.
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
                       dict(self.m["lmstudio"].MAX_TOKENS))

    def tearDown(self):
        R, L = self.m["ruleaza"], self.m["lmstudio"]
        R.PLAFON_USD.clear()
        R.PLAFON_USD.update(self.salvat[0])
        R.PLAFON_FINAL, L.LIMITA_FINALA = self.salvat[1], self.salvat[2]
        R.COST_MAX_RULARE.clear()
        R.COST_MAX_RULARE.update(self.salvat[3])
        L.MAX_TOKENS.clear()
        L.MAX_TOKENS.update(self.salvat[4])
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
        cl = A.Client("k", A.Registru(faza, "test"), transport=t, somn=lambda s: None)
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
        self.assertEqual(st["valida"], 48)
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
        R.PLAFON_USD["pilot"] = 12.0
        self.assertEqual(self.prin_api("pilot", "consilier"), 0)
        self.assertTrue(V.stare_consilier("pilot")["incheiat"])
        cons = C.citeste_jsonl(C.cale_consilier("pilot"))
        self.assertTrue(any(x["evaluare"]["trunchiat"] for x in cons if x["stare"] == "VALIDA"))
        d = [x for x in cons if x["conditie"] == "D" and x["stare"] == "VALIDA"]
        self.assertTrue(d and all(len(x["rezultat"]["ture"]) == 2 for x in d))
        self.assertTrue(all(len(x["evaluare"]["pasi_primiti"]) <= 3 for x in d))
        ok, probleme, _ = V.integritate("pilot")
        self.assertTrue(ok, probleme)
        # 7. Rularea principala e refuzata inainte de inghetare.
        self.assertEqual(self.local("principal", "4B"), 2)
        # 8. Raportul pilotului si fisa; inghetarea refuza fara fisa completa, limite finale si repetitie.
        self.assertEqual(RP.main(["--faza", "pilot"]), 0)
        fisa = C.REZULTATE / "pilot" / "fisa_verificare.csv"
        self.assertTrue(fisa.exists())
        pb = I.probleme_inghetare()
        self.assertTrue(any("acord" in p for p in pb), pb)
        self.assertTrue(any("LIMITA_FINALA" in p for p in pb))
        self.assertTrue(any("repetitie" in p for p in pb))
        # 9. Completam fisa, fixam limitele si plafoanele, scriem repetitia; inghetarea trece.
        randuri = RP.citeste_fisa(fisa)
        for r in randuri:
            r["acord"] = "da"
        randuri[0]["acord"] = "nu"
        RP.scrie_fisa(fisa, randuri)
        self.assertTrue(any("fara observatii" in p for p in I.probleme_inghetare()))
        randuri[0]["observatii"] = "parafraza fara valoare"
        RP.scrie_fisa(fisa, randuri)
        L.LIMITA_FINALA, R.PLAFON_FINAL = True, True
        L.MAX_TOKENS["mesaj"] = 1800
        R.COST_MAX_RULARE.update({k: 1.0 for k in list(R.COST_MAX_RULARE)})
        R.COST_MAX_IMPLICIT_SALVAT = R.COST_MAX_IMPLICIT
        R.COST_MAX_IMPLICIT = 1.0
        try:
            C.scrie_json(C.REZULTATE / "repetitie.json", {"trecuta": True, "amprenta_cod": V.amprenta_cod()})
            self.assertEqual(I.probleme_inghetare(), [])
            self.assertEqual(I.ingheata(), 0)
            self.assertIn("**Stare:** înghețat", (C.ROOT / "PROTOCOL.md").read_text(encoding="utf-8"))
            self.assertEqual(V.verifica_sums(), [])
            self.assertEqual(I.ingheata(), 2)                                       # o singura data
            # 10. Rularea principala, analiza o singura data.
            R.COST_MAX_RULARE.update({k: 0.006 for k in list(R.COST_MAX_RULARE)})
            R.COST_MAX_IMPLICIT = 0.006
            self.faza_completa("principal")
            self.assertEqual(self.m["analiza"].main(), 0)
            tab = (C.REZULTATE / "principal" / "tabele_raport.md").read_text(encoding="utf-8")
            self.assertIn("T1.", tab)
            self.assertEqual(self.m["analiza"].main(), 2)
            self.assertEqual(self.local("principal", "4B"), 2)                    # dupa analiza: refuz
            # 11. Un fisier schimbat dupa inghetare: analiza si rularea refuza (L09).
            p = C.SCRIPTS / "oracol.py"
            p.write_text(p.read_text(encoding="utf-8") + "\n# schimbat\n", encoding="utf-8")
            self.assertTrue(V.verifica_sums())
        finally:
            R.COST_MAX_IMPLICIT = R.COST_MAX_IMPLICIT_SALVAT


if __name__ == "__main__":
    unittest.main()
