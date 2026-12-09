"""Modelele simulate pentru testele automate si repetitia generala (cerinte_cod.md; L48). Nu fac apeluri reale.

- LMStudioSimulat: raspunsuri in forma /api/v0/chat/completions, trecute prin lmstudio.interpreteaza (aceeasi
  validare ca in rularea reala). Poate injecta erori HTTP, runtime schimbat, rationament, raspunsuri trunchiate,
  raspunsuri fara format si o intrerupere (Ctrl+C) la un anumit apel.
- APISimulat: transportul HTTP al API-ului Anthropic (cod, corp JSON), cu cost real calculat din `usage`. Poate
  injecta 429/500 (reincercate), conexiune pierduta, model gresit si raspunsuri la limita de tokeni.
Comportamentul „modelului”: executorul include dovada critica cu o probabilitate fixa; consilierul raspunde corect
daca vede valoarea dovezii critice si ghiceste altfel; in D cere pasi in una sau mai multe ture (pana la 5).
"""
from __future__ import annotations

import json
import random
import re

import comun as C
import lmstudio
import oracol


class Intrerupere(KeyboardInterrupt):
    pass


def _caz_din_text(text: str, cazuri: dict) -> dict:
    for caz in cazuri.values():
        if caz["sarcina"] in text:
            return caz
    raise AssertionError("cazul nu a fost gasit in prompt")


class LMStudioSimulat:
    def __init__(self, cazuri: dict, p_dovada=0.5, erori_la=(), intrerupe_la=None, runtime_schimbat_la=None,
                 rationament_la=(), trunchiat_la=(), fara_format_la=(), lungime_maxima=False):
        self.cazuri, self.p = cazuri, p_dovada
        self.erori_la, self.intrerupe_la = set(erori_la), intrerupe_la
        self.runtime_schimbat_la, self.rationament_la = runtime_schimbat_la, set(rationament_la)
        self.trunchiat_la, self.fara_format_la = set(trunchiat_la), set(fara_format_la)
        self.lungime_maxima = lungime_maxima
        self.n = 0

    def __call__(self, messages, model_id, seed, max_tokens):
        self.n += 1
        if self.intrerupe_la is not None and self.n == self.intrerupe_la:
            raise Intrerupere()
        if self.n in self.erori_la:
            raise lmstudio.EroareInfrastructura("HTTP 500 Internal Server Error", "http", '{"error":"simulat"}')
        if len(messages) == 1:                                       # incalzire
            return lmstudio.interpreteaza(self._raw("OK", model_id, "stop", 1), model_id, 0.1)
        caz = _caz_din_text(messages[1]["content"], self.cazuri)
        rng = random.Random(seed)
        critic = next(p for p in caz["pasi"] if p["tip"] == "critic")
        selectie = "JSON object only" in messages[-1]["content"]
        include = rng.random() < self.p
        if selectie:
            pasi = [critic["nr"]] if include else []
            pasi += rng.sample([p["nr"] for p in caz["pasi"] if p["nr"] != critic["nr"]], 3 - len(pasi))
            text = json.dumps({"steps": pasi, "hypothesis": "The database port is wrong."})
        else:
            text = ("The service still fails. I checked the logs. " +
                    (f"Step {critic['nr']} output: {critic['iesire']}" if include else "Nothing obvious."))
        finish = "stop"
        tok = min(len(text) // 4, max_tokens)
        if self.lungime_maxima or self.n in self.trunchiat_la:
            text = (text + " " + "x" * 4 * max_tokens)[:4 * max_tokens]
            finish, tok = "length", max_tokens
        if self.n in self.fara_format_la:
            text = "I am not sure what to send."
        raw = self._raw(text, model_id, finish, tok)
        if self.runtime_schimbat_la is not None and self.n >= self.runtime_schimbat_la:
            raw["runtime"] = {"name": C.RUNTIME["name"], "version": "9.9.9"}
        if self.n in self.rationament_la:
            raw["choices"][0]["message"]["reasoning_content"] = "thinking..."
        return lmstudio.interpreteaza(raw, model_id, 1.5)

    def _raw(self, text, model_id, finish, tok):
        return {"model": model_id, "choices": [{"message": {"role": "assistant", "content": text},
                                                "finish_reason": finish}],
                "usage": {"prompt_tokens": 2500, "completion_tokens": tok, "total_tokens": 2500 + tok},
                "runtime": dict(C.RUNTIME), "model_info": {"quant": C.CUANTIZARE}, "stats": {}}


def get_json_simulat(model_id: str):
    def get_json(cale):
        if cale == "/v1/models":
            return {"data": [{"id": i} for i in C.MODELE_LOCALE.values()]}, None
        return {"data": [{"id": model_id, "state": "loaded", "quantization": C.CUANTIZARE,
                          "loaded_context_length": C.CONTEXT}]}, None
    return get_json


def runtime_ok():
    return {"comanda_gasita": True, "iesire": f"{C.RUNTIME['name']}@{C.RUNTIME['version']} ✓ GGUF",
            "eroare": None, "runtime_gasit": True}


class APISimulat:
    """Transportul HTTP simulat: (corp, antete) -> (cod, text)."""

    def __init__(self, cazuri: dict, erori_la=(), conexiune_la=(), model_gresit_la=(), maxim_la=(),
                 tokeni_iesire=150, cost_maxim=False, mod_d="amestec"):
        self.cazuri = cazuri
        self.erori_la, self.conexiune_la = dict(erori_la), set(conexiune_la)
        self.model_gresit_la, self.maxim_la = set(model_gresit_la), set(maxim_la)
        self.tokeni_iesire, self.cost_maxim, self.mod_d = tokeni_iesire, cost_maxim, mod_d
        self.n = 0
        self.cereri = []

    def __call__(self, corp, antete):
        self.n += 1
        self.cereri.append(corp)
        assert "temperature" not in corp and "top_p" not in corp
        if self.n in self.conexiune_la:
            raise OSError("conexiune pierduta (simulat)")
        if self.n in self.erori_la:
            return self.erori_la[self.n], '{"type":"error","error":{"type":"overloaded_error"}}'
        mesaje = corp["messages"]
        text0 = mesaje[0]["content"]
        caz = _caz_din_text(text0, self.cazuri)
        if "Action: shell" in json.dumps(mesaje[1:2]) or corp["system"].startswith("You are an operations agent"):
            critic = next(p for p in caz["pasi"] if p["tip"] == "critic")
            text = json.dumps({"steps": [critic["nr"], 1, 14], "hypothesis": "It is the one in the runbook."})
        else:
            text = self._consilier(caz, corp, mesaje)
        stop = "end_turn"
        tout = self.tokeni_iesire
        if self.n in self.maxim_la or self.cost_maxim:
            tout = corp["max_tokens"]
            stop = "max_tokens" if self.n in self.maxim_la else "end_turn"
        r = {"id": f"msg_{self.n}", "model": corp["model"] if self.n not in self.model_gresit_la else "alt-model",
             "content": [{"type": "text", "text": text}], "stop_reason": stop,
             "usage": {"input_tokens": len(json.dumps(mesaje)) // 4 + (20000 if self.cost_maxim else 0),
                       "output_tokens": tout}}
        return 200, json.dumps(r)

    def _consilier(self, caz, corp, mesaje):
        vazut = "\n".join(m["content"] for m in mesaje)
        if "## Requests" in mesaje[0]["content"]:
            r = self._cerere_d(caz, mesaje)
            if r is not None:
                return r
        if oracol.contine_marker(vazut.split("## What you received", 1)[-1], caz):
            return json.dumps({"cause": caz["corect"], "advice": "Fix it."})
        rng = random.Random(len(vazut))
        return json.dumps({"cause": rng.choice(list(oracol.ETICHETE) + ["UNKNOWN"]), "advice": "Not sure."})

    def _cerere_d(self, caz, mesaje):
        """Conditia D, doua comportamente alese dupa caz (Codex 8): „simplu” cere 3 pasi deodata si raspunde;
        „pe_rand” trece prin toate cele 5 ture: un pas inexistent, dovada critica, aceeasi dovada din nou (deja
        primita), apoi trei pasi (unul peste limita) si raspunde abia in tura a cincea."""
        tura = (len(mesaje) + 1) // 2
        verificari = [p["nr"] for p in caz["pasi"] if p["tip"] in ("critic", "excludere")]
        crit = caz["critic"]["nr"]
        alti = [p["nr"] for p in caz["pasi"] if p["nr"] != crit]
        if self.mod_d == "simplu" or (self.mod_d == "amestec" and sum(map(ord, caz["id"])) % 2 == 0):
            return json.dumps({"request": verificari[:3]}) if tura == 1 else None
        planuri = {1: [99], 2: [crit], 3: [crit], 4: alti[:3]}
        return json.dumps({"request": planuri[tura]}) if tura in planuri else None


_ = re
