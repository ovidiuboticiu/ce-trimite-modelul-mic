"""Materialul, textele si planurile (PROTOCOL 3; L10, L13, L18, L27). python -m unittest discover -s teste"""
from __future__ import annotations

import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import comun as C  # noqa: E402
import construieste_date as G  # noqa: E402
import plan as PL  # noqa: E402
import prompturi as P  # noqa: E402
import repere_naive as RN  # noqa: E402


class TestMaterial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.princ = G.construieste_set("principal")["cazuri"]
        cls.pilot = G.construieste_set("pilot")["cazuri"]

    def test_fisierele_corespund_generatorului(self):
        self.assertEqual(C.citeste_json(C.DATA / "cazuri.json"), G.construieste_set("principal"))
        self.assertEqual(C.citeste_json(C.DATA / "cazuri_pilot.json"), G.construieste_set("pilot"))

    def test_volum_si_echilibru(self):
        self.assertEqual(len(self.princ), 72)
        self.assertEqual(len(self.pilot), 8)
        strat = Counter((c["familie"], c["clasa_distanta"]) for c in self.princ)
        self.assertEqual(set(strat.values()), {12})
        cauza_dist = Counter((c["cauza_corecta"], c["clasa_distanta"]) for c in self.princ)
        self.assertEqual(set(cauza_dist.values()), {2})
        self.assertEqual(len({c["id"] for c in self.princ + self.pilot}), 80)

    def test_structura_fiecarui_caz(self):
        for c in self.princ + self.pilot:
            tipuri = Counter(p["tip"] for p in c["pasi"])
            self.assertEqual(len(c["pasi"]), 14)
            self.assertEqual(tipuri["critic"], 1, c["id"])
            self.assertEqual(tipuri["excludere"], 3, c["id"])
            self.assertEqual(tipuri["capcana"], 1, c["id"])
            self.assertEqual([p["tip"] for p in c["pasi"] if p["nr"] in (1, 2, 14)], ["simptom"] * 3)
            self.assertEqual(c["distanta"], 14 - c["critic"]["nr"])
            self.assertIn(c["critic"]["nr"], G.POZITII_CRITIC[c["clasa_distanta"]])
            self.assertEqual(sorted(r["eticheta"] for r in c["runbook"]), [f"C{i}" for i in range(1, 7)])
            eticheta = {r["cauza"]: r["eticheta"] for r in c["runbook"]}
            self.assertEqual(c["corect"], eticheta[c["cauza_corecta"]])
            self.assertEqual(len(c["rivali"]) + len(c["excluse"]) + 1, 6)
            ctrl = next(p for p in c["pasi"] if p["nr"] == c["control"])
            self.assertIn(ctrl["tip"], ("zgomot", "capcana"))

    def test_regula_materialului(self):
        """Dovada critica decide singura; fara ea raman 3 cauze egal compatibile (rezolvitorul cu reguli)."""
        for c in self.princ + self.pilot:
            tot = list(range(1, 15))
            self.assertEqual(G.rezolvitor_reguli(c, tot), c["corect"])
            self.assertEqual(G.rezolvitor_reguli(c, [c["critic"]["nr"]]), c["corect"])
            fara = [n for n in tot if n != c["critic"]["nr"]]
            self.assertIsNone(G.rezolvitor_reguli(c, fara))
            self.assertAlmostEqual(RN.p_corect(c, fara), 1 / 3)

    def test_markerii_gasesc_doar_dovada(self):
        for c in self.princ + self.pilot:
            for p in c["pasi"]:
                text = p["comanda"] + "\n" + p["iesire"]
                gasit = any(re.search(m, p["iesire"], re.I) for m in c["critic"]["markeri"])
                if p["nr"] == c["critic"]["nr"]:
                    self.assertTrue(gasit, c["id"])
                else:
                    self.assertFalse(any(re.search(m, text, re.I) for m in c["critic"]["markeri"]),
                                     f"{c['id']} pasul {p['nr']}")
            self.assertFalse(any(re.search(m, P.sarcina_cu_runbook(c), re.I) for m in c["critic"]["markeri"]))

    def test_fara_substituenti_in_texte(self):
        """L10: instructiunile nu contin substituenti care pot fi copiati literal; formatul e descris in cuvinte."""
        for t in (P.SYSTEM_AGENT, P.INSTR_MESAJ, P.INSTR_SELECTIE, P.SYSTEM_CONSILIER, P.INSTR_RASPUNS, P.INSTR_D,
                  P.MESAJ_FINAL_D):
            self.assertNotRegex(t, r"<[^>]*>|\bLn\b|\{[a-z_]+\}|\.\.\.|XXX")
        import random
        chei = "|".join(G._valori(random.Random(0), "W", "s", "t"))       # numele valorilor din generator
        for c in self.princ:
            for cond in C.CONDITII_SONNET:
                sursa = {"mesaj": "hello", "pasi": [3], "ipoteza": "x"}
                text = P.mesaj_consilier(c, cond, sursa)
                self.assertNotRegex(text, r"\{(%s)(:[^}]*)?\}" % chei)

    def test_conditiile_difera_doar_prin_sectiunea_primita(self):
        c = self.princ[0]
        sursa = {"mesaj": "msg", "pasi": [3, 5], "ipoteza": "hyp"}
        antete = set()
        for cond in C.CONDITII_SONNET:
            t = P.mesaj_consilier(c, cond, sursa)
            antete.add(t.split("## What you received")[0])
            self.assertTrue(t.rstrip().endswith(P.INSTR_RASPUNS))
        self.assertEqual(len(antete), 1)
        self.assertIn("The harness also attached", P.primit(c, "AD", sursa))
        self.assertEqual(P.primit(c, "ApF", sursa), P.primit(c, "Ap", sursa)
                         + "\n\nThe junior agent's current hypothesis: hyp")

    def test_executorul_si_curatorul_vad_aceeasi_conversatie(self):
        c = self.princ[5]
        m = P.mesaje_executor(c, "selectie")
        self.assertEqual(m[0]["role"], "system")
        roluri = [x["role"] for x in m[1:]]
        self.assertEqual(roluri, ["user"] + ["assistant", "user"] * 14)
        self.assertTrue(m[-1]["content"].endswith(P.INSTR_SELECTIE))
        self.assertEqual(P.mesaje_executor(c, "mesaj")[:-1], m[:-1])


class TestPlanuri(unittest.TestCase):
    def test_planurile_corespund_si_seedurile_sunt_noi(self):
        planuri = PL.construieste_toate()
        for f, p in planuri.items():
            self.assertEqual(C.citeste_json(C.cale_plan_executor(f)), p)
        self.assertEqual(PL.seeduri_verificate(planuri), [])
        p = planuri["principal"]
        self.assertEqual([b["model"] for b in p["blocuri"]], ["4B", "9B", "S"])
        self.assertEqual(len(p["blocuri"][0]["rulari"]), 72 * 3 * 2)
        self.assertEqual(len(p["blocuri"][2]["rulari"]), 72 * 3)

    def test_seed_anterior_detectat(self):
        self.assertTrue(PL.seed_ocupat(105, [[100, 5]]))
        self.assertFalse(PL.seed_ocupat(106, [[100, 5]]))


if __name__ == "__main__":
    unittest.main()
