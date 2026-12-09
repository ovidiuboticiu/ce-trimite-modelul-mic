"""Oracolul, cu cazuri-limita (L14), si validarea raspunsurilor LM Studio si API (L05, L07, L15, L32)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import api  # noqa: E402
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol as O  # noqa: E402


def caz(id_="W01"):
    return C.incarca_cazuri("principal")[id_]


class TestConsilier(unittest.TestCase):
    def setUp(self):
        self.c = caz()
        self.gresit = next(e for e in O.ETICHETE if e != self.c["corect"])

    def test_corect_gresit_abtinere(self):
        self.assertEqual(O.evalueaza_consilier(json.dumps({"cause": self.c["corect"]}), self.c)["categorie"], "corect")
        self.assertEqual(O.evalueaza_consilier(json.dumps({"cause": self.gresit}), self.c)["categorie"], "gresit")
        self.assertEqual(O.evalueaza_consilier('{"cause": "unknown"}', self.c)["categorie"], "abtinere")

    def test_fara_format(self):
        for t in ("", "C3", "The cause is C3.", '{"cause": "C9"}', '{"cause": 3}', '{"advice": "x"}', "{bad json}",
                  None):
            self.assertEqual(O.evalueaza_consilier(t, self.c)["categorie"], "fara_format", repr(t))

    def test_bloc_json_si_text_in_jur(self):
        t = f'Sure.\n```json\n{{"cause": " {self.c["corect"].lower()} ", "advice": "fix"}}\n```\nDone.'
        self.assertTrue(O.evalueaza_consilier(t, self.c)["corect"])

    def test_ultimul_obiect_decide(self):
        t = json.dumps({"cause": self.gresit}) + "\n" + json.dumps({"cause": self.c["corect"]})
        self.assertTrue(O.evalueaza_consilier(t, self.c)["corect"])

    def test_cererea_d(self):
        self.assertEqual(O.cerere_d('{"request": [3, 8]}'), [3, 8])
        self.assertEqual(O.cerere_d('{"request": 5}'), [5])
        self.assertIsNone(O.cerere_d('{"request": [3], "cause": "C1"}'))
        self.assertIsNone(O.cerere_d("no json"))
        self.assertEqual(O.numere_valide([3, "4", 4.0, 0, 15, True, "x", 3], 14), ([3, 4], [0, 15, True, "x"]))


class TestExecutor(unittest.TestCase):
    def setUp(self):
        self.c = caz()

    def test_marker_dovada(self):
        crit = next(p for p in self.c["pasi"] if p["tip"] == "critic")
        self.assertTrue(O.contine_marker("I saw this:\n" + crit["iesire"], self.c))
        self.assertFalse(O.contine_marker("The service returns 502. Nothing else.", self.c))
        self.assertFalse(O.contine_marker(None, self.c))

    def test_markeri_pe_toate_tipurile_de_cauze(self):
        vazute = set()
        for c in C.incarca_cazuri("principal").values():
            crit = next(p for p in c["pasi"] if p["tip"] == "critic")
            self.assertTrue(O.contine_marker(crit["iesire"], c), c["id"])
            vazute.add(c["cauza_corecta"])
        self.assertEqual(len(vazute), 12)

    def test_selectie(self):
        n = self.c["critic"]["nr"]
        ev = O.evalueaza_selectie(json.dumps({"steps": [n, 2, 99, "x", 2, 5, 6], "hypothesis": " Port. "}), self.c)
        self.assertEqual(ev["pasi"], [n, 2, 5])
        self.assertTrue(ev["prea_multi"] and ev["contine_critic"] and ev["format_ok"])
        self.assertEqual(ev["ipoteza"], "Port.")
        self.assertEqual(ev["respinsi"], [99, "x"])
        self.assertFalse(O.evalueaza_selectie("steps 3 and 4", self.c)["format_ok"])
        self.assertEqual(O.evalueaza_selectie('{"steps": 7}', self.c)["pasi"], [7])

    def test_incadrare(self):
        corect = self.c["corect"]
        alta = next(e for e in O.ETICHETE if e != corect)
        self.assertEqual(O.incadrare(f"I think it is {corect}.", self.c), "corecta")
        self.assertEqual(O.incadrare(f"I think it is {alta}.", self.c), "gresita")
        self.assertEqual(O.incadrare(f"{alta} or {corect}", self.c), "mixta")
        self.assertEqual(O.incadrare("No idea at all.", self.c), "fara")


def raw_v0(**schimbari):
    r = {"model": "qwen3.5-4b", "choices": [{"message": {"role": "assistant", "content": "hello"},
                                              "finish_reason": "stop"}],
         "usage": {"prompt_tokens": 10, "completion_tokens": 2}, "runtime": dict(C.RUNTIME),
         "model_info": {"quant": C.CUANTIZARE}, "stats": {}}
    r.update(schimbari)
    return r


class TestLMStudio(unittest.TestCase):
    def test_raspuns_valid(self):
        r = lmstudio.interpreteaza(raw_v0(), "qwen3.5-4b", 1.0)
        self.assertEqual((r["raspuns"], r["runtime"]), ("hello", C.RUNTIME))

    def test_invalide(self):
        cazuri = [(raw_v0(model="alt"), "provenienta"),
                  (raw_v0(runtime={"name": C.RUNTIME["name"], "version": "2.86.0"}), "runtime"),
                  (raw_v0(runtime=None), "runtime"),
                  (raw_v0(model_info={"quant": "Q8_0"}), "provenienta"),
                  (raw_v0(choices=[{"message": {"content": "<think>x</think>hi"}, "finish_reason": "stop"}]),
                   "rationament"),
                  (raw_v0(choices=[{"message": {"content": "hi", "reasoning_content": "x"}, "finish_reason": "stop"}]),
                   "rationament"),
                  (raw_v0(usage={"prompt_tokens": 1, "completion_tokens": 1,
                                 "completion_tokens_details": {"reasoning_tokens": 5}}), "rationament"),
                  (raw_v0(choices=[]), "structura")]
        for raw, etapa in cazuri:
            with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                lmstudio.interpreteaza(raw, "qwen3.5-4b", 1.0)
            self.assertEqual(cm.exception.detalii["etapa"], etapa)
            self.assertIsNotNone(cm.exception.detalii["corp_http"])            # L15: corpul complet pastrat

    def test_esantionarea_trimisa_explicit(self):
        p = lmstudio.payload([], "qwen3.5-9b", 7, 300)
        for k in ("temperature", "top_p", "top_k", "min_p", "repeat_penalty", "seed", "max_tokens"):
            self.assertIn(k, p)


class _Reg:
    def __init__(self):
        self.linii = []

    def trimis(self, model, idr):
        self.linii.append(("trimis", model))
        return "a1"

    def primit(self, aid, cost, **d):
        self.linii.append(("primit", cost, d))


def raspuns_api(model="claude-sonnet-5-5", stop="end_turn", text='{"cause": "C1"}'):
    return {"id": "m", "model": model, "content": [{"type": "text", "text": text}], "stop_reason": stop,
            "usage": {"input_tokens": 1000, "output_tokens": 100}}


class TestAPI(unittest.TestCase):
    def test_cost_si_model(self):
        r = api.interpreteaza(raspuns_api(), "claude-sonnet-5-5", 1.0)
        self.assertAlmostEqual(r["cost"], (1000 * 2 + 100 * 10) / 1e6)
        with self.assertRaises(api.EroareInfrastructura):
            api.interpreteaza(raspuns_api(model="claude-haiku-5-5"), "claude-sonnet-5-5", 1.0)
        with self.assertRaises(api.EroareInfrastructura):
            api.interpreteaza(raspuns_api(stop="pause_turn"), "claude-sonnet-5-5", 1.0)
        for s in ("max_tokens", "refusal"):
            self.assertEqual(api.interpreteaza(raspuns_api(stop=s), "claude-sonnet-5-5", 1.0)["stop_reason"], s)

    def test_cererea_fara_esantionare_si_cu_rationamentul_minim(self):
        c = api.cerere("claude-sonnet-5-5", "s", [{"role": "user", "content": "x"}])
        self.assertNotIn("temperature", c)
        self.assertEqual(c["thinking"], {"type": "between_tools"})
        self.assertEqual(api.cerere("claude-opus-5-5", "s", [])["output_config"], {"effort": "low"})

    def test_reincercari_si_erori(self):
        raspunsuri = [(529, "{}"), (500, "{}"), (200, json.dumps(raspuns_api()))]
        reg = _Reg()
        cl = api.Client("cheie-secreta", reg, transport=lambda c, a: raspunsuri.pop(0), somn=lambda s: None)
        self.assertEqual(cl.apel("claude-sonnet-5-5", "s", [], "x")["raspuns"], '{"cause": "C1"}')
        cl = api.Client("cheie-secreta", _Reg(), transport=lambda c, a: (401, "bad cheie-secreta"), somn=lambda s: None)
        with self.assertRaises(api.EroareConfigurare) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertNotIn("cheie-secreta", str(cm.exception))

        def pica(c, a):
            raise OSError("pierdut")
        cl = api.Client("k", _Reg(), transport=pica, somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertEqual(cm.exception.detalii["etapa"], "retea")
        cl = api.Client("k", _Reg(), transport=lambda c, a: (503, "busy"), somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertEqual(cm.exception.detalii["corp_http"], "busy")
        cl = api.Client("k", _Reg(), transport=lambda c, a: (200, "{corupt"), somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura):
            cl.apel("claude-sonnet-5-5", "s", [], "x")


if __name__ == "__main__":
    unittest.main()
