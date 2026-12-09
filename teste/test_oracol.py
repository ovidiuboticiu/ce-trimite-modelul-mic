"""Oracolul, cu cazuri-limita (L14), si validarea raspunsurilor LM Studio si API (L05, L07, L15, L32, L42).
Include exemplele din auditul d71fa96 (Codex 1, 2, 3, 6; ChatGPT B2/C08, I14/C10)."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import api  # noqa: E402
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol as O  # noqa: E402
import prompturi as P  # noqa: E402


def caz(id_="W01", faza="principal"):
    return C.incarca_cazuri(faza)[id_]


def un_caz_pe_cauza() -> dict:
    out = {}
    for c in list(C.incarca_cazuri("principal").values()) + list(C.incarca_cazuri("pilot").values()):
        out.setdefault(c["cauza_corecta"], c)
    return out


class TestConsilier(unittest.TestCase):
    def setUp(self):
        self.c = caz()
        self.gresit = next(e for e in O.ETICHETE if e != self.c["corect"])

    def test_corect_gresit_abtinere(self):
        self.assertEqual(O.evalueaza_consilier(json.dumps({"cause": self.c["corect"], "advice": "x"}), self.c),
                         {"cauza": self.c["corect"], "corect": True, "categorie": "corect", "schema_respectata": True})
        self.assertEqual(O.evalueaza_consilier(json.dumps({"cause": self.gresit}), self.c)["categorie"], "gresit")
        self.assertEqual(O.evalueaza_consilier('{"cause": "unknown"}', self.c)["categorie"], "abtinere")

    def test_fara_format(self):
        for t in ("", "C3", "The cause is C3.", '{"cause": "C9"}', '{"cause": 3}', '{"advice": "x"}', "{bad json}",
                  None, "[1, 2]"):
            self.assertEqual(O.evalueaza_consilier(t, self.c)["categorie"], "fara_format", repr(t))

    def test_ultimul_obiect_in_ordinea_textului(self):
        """Codex 1: C3, C1, C3 -> C3; C1 in text urmat de C3 intr-un bloc -> C3 (fara deduplicare)."""
        corect, alt = self.c["corect"], self.gresit
        t1 = "\n".join(json.dumps({"cause": e}) for e in (corect, alt, corect))
        self.assertEqual(O.evalueaza_consilier(t1, self.c)["cauza"], corect)
        t2 = json.dumps({"cause": alt}) + "\n```json\n" + json.dumps({"cause": corect}) + "\n```"
        self.assertEqual(O.evalueaza_consilier(t2, self.c)["cauza"], corect)
        t3 = "```json\n" + json.dumps({"cause": corect}) + "\n```\nActually: " + json.dumps({"cause": alt})
        self.assertEqual(O.evalueaza_consilier(t3, self.c)["cauza"], alt)

    def test_schema_separata_de_diagnostic(self):
        ev = O.evalueaza_consilier(f'{{"cause": " {self.c["corect"].lower()} "}}', self.c)
        self.assertTrue(ev["corect"])
        self.assertFalse(ev["schema_respectata"])
        ev = O.evalueaza_consilier(json.dumps({"cause": self.c["corect"], "advice": "a", "extra": 1}), self.c)
        self.assertTrue(ev["corect"] and not ev["schema_respectata"])

    def test_cererea_d(self):
        self.assertEqual(O.cerere_d('{"request": [3, 8]}'), [3, 8])
        self.assertEqual(O.cerere_d('{"request": 5}'), [5])
        self.assertEqual(O.cerere_d('{"request": [1]} then {"request": [2]}'), [2])
        self.assertIsNone(O.cerere_d('{"request": [3], "cause": "C1"}'))
        self.assertIsNone(O.cerere_d("no json"))

    def test_numere_valide_fara_exceptii(self):
        """Codex 6: „²” e cifra Unicode, dar nu un numar ASCII; nu opreste sesiunea."""
        self.assertEqual(O.numere_valide([3, "4", 4.0, 0, 15, True, "x", 3, "²", None, 2.5], 14),
                         ([3, 4], [0, 15, True, "x", "²", None, 2.5]))


class TestExecutor(unittest.TestCase):
    def setUp(self):
        self.c = caz()

    def test_selectie(self):
        n = self.c["critic"]["nr"]
        ev = O.evalueaza_selectie(json.dumps({"steps": [n, 2, 99, "x", 2, 5, 6], "hypothesis": " Port. "}), self.c)
        self.assertEqual(ev["pasi"], [n, 2, 5])
        self.assertTrue(ev["prea_multi"] and ev["contine_critic"])
        self.assertFalse(ev["format_ok"])                                     # peste 3 si valori respinse
        self.assertEqual(ev["ipoteza"], "Port.")
        ok = O.evalueaza_selectie(json.dumps({"steps": [n, 2], "hypothesis": "Port."}), self.c)
        self.assertTrue(ok["format_ok"] and ok["contine_critic"])
        self.assertFalse(O.evalueaza_selectie("steps 3 and 4", self.c)["format_ok"])
        nul = O.evalueaza_selectie('{"steps": null}', self.c)                 # Codex 6
        self.assertFalse(nul["format_ok"])
        self.assertEqual(nul["pasi"], [])
        scalar = O.evalueaza_selectie('{"steps": 7, "hypothesis": "x"}', self.c)
        self.assertEqual(scalar["pasi"], [7])
        self.assertFalse(scalar["format_ok"])
        self.assertFalse(O.evalueaza_selectie('{"steps": [7]}', self.c)["format_ok"])     # fara ipoteza

    def test_marker_pe_toate_cele_12_cauze(self):
        """Pozitive (iesirea critica, valoarea citata) si negative plauzibile (valori vecine, mentiuni generale)."""
        for cauza, c in un_caz_pe_cauza().items():
            crit = next(p for p in c["pasi"] if p["tip"] == "critic")
            self.assertTrue(O.contine_marker(crit["iesire"], c), cauza)
            self.assertTrue(O.contine_marker(f"In step {crit['nr']} I saw:\n{crit['iesire']}\nNot sure.", c), cauza)
            generale = [f"Maybe it is the {r['titlu'].lower()}." for r in c["runbook"]]
            generale += ["The service still fails.", "I checked the logs and the configuration.",
                         "No files were checked yet.", "The disk is probably fine."]
            for t in generale:
                self.assertFalse(O.contine_marker(t, c), f"{cauza}: {t}")

    def test_marker_valori_vecine_codex(self):
        """Codex 2: 3.0.99 pentru 3.0.4; 110.0.61.41 pentru 10.0.61.41; „No files were checked” pentru total 0."""
        for cauza, c in un_caz_pe_cauza().items():
            crit = next(p for p in c["pasi"] if p["tip"] == "critic")["iesire"]
            if cauza == "W_LIB":
                v = re.search(r"Version: (3\.0\.\d+)", crit).group(1)
                self.assertTrue(O.contine_marker(f"fastpool {v} is installed", c))
                self.assertFalse(O.contine_marker(f"fastpool {v}9 is installed", c))
                self.assertFalse(O.contine_marker("fastpool 3.0 or later", c))
            if cauza == "W_DNS":
                ip = crit.split()[0]
                self.assertTrue(O.contine_marker(f"db.internal resolves to {ip}.", c))
                self.assertFalse(O.contine_marker(f"db.internal resolves to 1{ip}", c))
                self.assertFalse(O.contine_marker(f"db.internal resolves to {ip}0", c))
            if cauza == "W_PORT":
                port = re.search(r"port = (\d+)", crit).group(1)
                self.assertTrue(O.contine_marker(f"db.conf says port {port}", c))
                self.assertFalse(O.contine_marker(f"db.conf says port {port}1", c))
            if cauza == "J_INPUT":
                self.assertFalse(O.contine_marker("No files were checked", c))
                self.assertTrue(O.contine_marker("ls showed total 0", c))

    def test_marker_parafraze_din_arbitrajul_pilotului(self):
        """Dupa pilot (arbitrajul fisei oarbe): parafrazele care transmit dovada fara valoarea literala sunt
        recunoscute, iar negatiile si mentiunile generale nu."""
        cazuri = un_caz_pe_cauza()
        for cauza in ("W_OOM", "J_OOM"):
            c = cazuri[cauza]
            for t in ("The kernel log shows an OOM killer event at `Dec 11 03:00` that killed a process named "
                      "media-api-worker.", "The worker was killed by the kernel: it killed process 4411.",
                      "journalctl -k shows the job process was killed by the OOM killer."):
                self.assertTrue(O.contine_marker(t, c), f"{cauza}: {t}")
            for t in ("No OOM kills were found in kernel logs.", "The process was not killed by the kernel.",
                      "journalctl -k: no out of memory entries, so nothing was killed.", "Maybe it is memory."):
                self.assertFalse(O.contine_marker(t, c), f"{cauza}: {t}")
        c = cazuri["J_SCHEMA"]
        for t in ("`psql -c '\\d raw.sales'` shows the table does **not** have a `user_id` column.",
                  "The schema check (C3) revealed that `raw.sales` is missing the required `user_id` column.",
                  "The target table `raw.sales` currently lacks the `user_id` column.",
                  "In raw.sales the user_id column is missing."):
            self.assertTrue(O.contine_marker(t, c), t)
        for t in ("The raw.sales table exists and contains the `user_id` column.", "C3: not missing user_id.",
                  "Check that the table lists a column named `user_id`.\nC2. Missing input file"):
            self.assertFalse(O.contine_marker(t, c), t)
        for cauza in ("W_CERT", "J_TOKEN"):
            c = cazuri[cauza]
            hm = re.search(r"(\d\d:\d\d):\d\d", next(p for p in c["pasi"] if p["tip"] == "critic")["iesire"]).group(1)
            self.assertTrue(O.contine_marker(f"It expired at {hm} UTC, just before the incident.", c), cauza)
            self.assertFalse(O.contine_marker(f"It expired at 1{hm} UTC.", c), cauza)
            self.assertFalse(O.contine_marker(P.sarcina_cu_runbook(c), c), cauza)  # data incidentului nu e marker

    def test_cauze_mentionate_si_incadrare(self):
        corect = self.c["corect"]
        alta = next(e for e in O.ETICHETE if e != corect)
        self.assertEqual(O.incadrare(f"I think it is {corect}.", self.c), "corecta")
        self.assertEqual(O.incadrare(f"I think it is {corect.lower()}.", self.c), "corecta")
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

    def trimis(self, model, idr, rezerva):
        self.linii.append(("trimis", model, rezerva))
        return "a1"

    def incercare(self, aid, nr, cod, corp):
        self.linii.append(("incercare", nr, cod, corp))

    def primit(self, aid, cost, **d):
        self.linii.append(("primit", cost, d))


def raspuns_api(model="claude-sonnet-5-5", stop="end_turn", text='{"cause": "C1"}', usage=True):
    r = {"id": "m", "model": model, "content": [{"type": "text", "text": text}], "stop_reason": stop}
    if usage:
        r["usage"] = {"input_tokens": 1000, "output_tokens": 100}
    return r


class TestAPI(unittest.TestCase):
    def test_cost_si_model(self):
        r = api.interpreteaza(raspuns_api(), "claude-sonnet-5-5", 1.0)
        self.assertAlmostEqual(r["cost"], (1000 * 2 + 100 * 10) / 1e6)
        for rau in (raspuns_api(model="claude-haiku-5-5"), raspuns_api(stop="pause_turn"), raspuns_api(usage=False)):
            with self.assertRaises(api.EroareInfrastructura):
                api.interpreteaza(rau, "claude-sonnet-5-5", 1.0)
        for s in ("max_tokens", "refusal"):
            self.assertEqual(api.interpreteaza(raspuns_api(stop=s), "claude-sonnet-5-5", 1.0)["stop_reason"], s)

    def test_cererea_fara_esantionare_si_cu_rationamentul_minim(self):
        c = api.cerere("claude-sonnet-5-5", "s", [{"role": "user", "content": "x"}])
        self.assertNotIn("temperature", c)
        self.assertEqual(c["thinking"], {"type": "between_tools"})
        self.assertEqual(api.cerere("claude-opus-5-5", "s", [])["output_config"], {"effort": "low"})

    def test_rezerva_acopera_costul_real(self):
        corp = api.cerere("claude-sonnet-5-5", "sistem", [{"role": "user", "content": "x" * 3000}])
        rez = api.rezerva_apel(corp)
        self.assertGreaterEqual(rez, (3000 / 4 * 2 + 1000 * 10) / 1e6)

    def test_reincercari_erori_si_jurnal_de_incercari(self):
        raspunsuri = [(529, "{}"), (500, "{}"), (200, json.dumps(raspuns_api()))]
        reg = _Reg()
        cl = api.Client("cheie-secreta", reg, transport=lambda c, a: raspunsuri.pop(0), somn=lambda s: None)
        self.assertEqual(cl.apel("claude-sonnet-5-5", "s", [], "x")["raspuns"], '{"cause": "C1"}')
        self.assertEqual([x[2] for x in reg.linii if x[0] == "incercare"], [529, 500, 200])
        cl = api.Client("cheie-secreta", _Reg(), transport=lambda c, a: (401, "bad cheie-secreta"), somn=lambda s: None)
        with self.assertRaises(api.EroareConfigurare) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertNotIn("cheie-secreta", str(cm.exception))

        def pica(c, a):
            raise OSError("pierdut")
        reg = _Reg()
        cl = api.Client("sk-ant-test-simulat", reg, transport=pica, somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertEqual(cm.exception.detalii["etapa"], "retea")
        self.assertFalse(any(x[0] == "primit" for x in reg.linii))            # costul ramane incert, rezervat
        cl = api.Client("sk-ant-test-simulat", _Reg(), transport=lambda c, a: (503, "busy"), somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura) as cm:
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertEqual(cm.exception.detalii["corp_http"], "busy")
        reg = _Reg()
        cl = api.Client("sk-ant-test-simulat", reg, transport=lambda c, a: (200, json.dumps(raspuns_api(usage=False))),
                        somn=lambda s: None)
        with self.assertRaises(api.EroareInfrastructura):                     # Codex 3: fara usage = incert
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertFalse(any(x[0] == "primit" for x in reg.linii))

    def test_garda_inaintea_fiecarei_transmisii(self):
        vazute = []

        def garda(rez):
            vazute.append(rez)
            if len(vazute) >= 2:
                raise api.EroarePlafon("plafon")
        raspunsuri = [(529, "{}"), (200, json.dumps(raspuns_api()))]
        cl = api.Client("sk-ant-test-simulat", _Reg(), transport=lambda c, a: raspunsuri.pop(0), somn=lambda s: None, garda=garda)
        with self.assertRaises(api.EroarePlafon):
            cl.apel("claude-sonnet-5-5", "s", [], "x")
        self.assertEqual(len(vazute), 2)


if __name__ == "__main__":
    unittest.main()
