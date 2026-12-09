"""Analiza (PROTOCOL 6), scrisa inainte de rulare, inghetata si executata O SINGURA DATA pe rularea principala.

python scripts/analiza.py

Scrie rezultate/principal/analiza.json, rezultate/principal/tabele_raport.md (singura sursa a cifrelor din raport;
L30, L48) si rezultate/principal/analiza_incheiata.json (blocheaza o a doua executie si continuarea rularii).
Refuza daca manifestul difera, daca jurnalele au probleme de integritate sau daca rularea nu e incheiata.
Repetitia generala apeleaza `analizeaza` pe date simulate, intr-un folder temporar.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import statistica as S  # noqa: E402
import verifica as V  # noqa: E402

CLASE = ("scurta", "medie", "lunga")
# Comparatiile confirmatorii (PROTOCOL 2.2), toate cu consilierul Sonnet: (prima, a doua).
PRINCIPALA = ("A", "C")
SECUNDARE = (("D", "C"), ("Ap", "A"))
# Comparatiile descriptive (fara verdict; PROTOCOL 2.3): (eticheta, (consilier, cond), (consilier, cond)).
DESCRIPTIVE = [
    ("A - E (cat pierde mesajul fata de dovada singura)", ("sonnet", "A"), ("sonnet", "E")),
    ("B - C (ultimii 3 pasi fata de transcriere)", ("sonnet", "B"), ("sonnet", "C")),
    ("Ap - C (selectia lui 4B fata de transcriere)", ("sonnet", "Ap"), ("sonnet", "C")),
    ("ApF - Ap (incadrarea: aceiasi pasi, cu ipoteza lui 4B)", ("sonnet", "ApF"), ("sonnet", "Ap")),
    ("ApS - Ap (curatorul Sonnet fata de 4B)", ("sonnet", "ApS"), ("sonnet", "Ap")),
    ("A9 - A (mesajul lui 9B fata de 4B)", ("sonnet", "A9"), ("sonnet", "A")),
    ("Ap9 - Ap (selectia lui 9B fata de 4B)", ("sonnet", "Ap9"), ("sonnet", "Ap")),
    ("Opus: A - C", ("opus", "A"), ("opus", "C")),
    ("A: Opus - Sonnet", ("opus", "A"), ("sonnet", "A")),
    ("C: Opus - Sonnet", ("opus", "C"), ("sonnet", "C")),
    ("D - E (interactiv fata de dovada singura)", ("sonnet", "D"), ("sonnet", "E")),
]
EXECUTORI = (("4B", "mesaj"), ("9B", "mesaj"), ("4B", "selectie"), ("9B", "selectie"), ("S", "selectie"))


def _straturi(cazuri: dict) -> dict[str, list[str]]:
    st = {}
    for cid, c in sorted(cazuri.items()):
        st.setdefault(f"{c['familie']}-{c['clasa_distanta']}", []).append(cid)
    return st


def _scoruri(consilier: list[dict], cons: str, cond: str, filtru=None) -> dict[str, float]:
    val = {}
    for x in consilier:
        if x["stare"] == "VALIDA" and x["consilier"] == cons and x["conditie"] == cond and (filtru is None or filtru(x)):
            val.setdefault(x["caz"], []).append(1 if x["evaluare"]["corect"] else 0)
    return S.scor_pe_caz(val)


def _valide(jurnal: list[dict]) -> list[dict]:
    return [x for x in jurnal if x.get("stare") == "VALIDA"]


def _bs(d, straturi, seed):
    return S.bootstrap(d, straturi, seed=seed)


def analizeaza(faza: str = "principal") -> dict:
    cazuri = C.incarca_cazuri(faza)
    straturi = _straturi(cazuri)
    executor = C.citeste_jsonl(C.cale_executor(faza))
    consilier = C.citeste_jsonl(C.cale_consilier(faza))
    vc, ve = _valide(consilier), _valide(executor)
    seed = C.SEED_BOOTSTRAP
    rez = {"faza": faza, "n_cazuri": len(cazuri), "prag_pp": S.PRAG_PP, "b_bootstrap": S.B_BOOTSTRAP}

    # 1. Comparatiile confirmatorii (Sonnet), in ordinea din protocol.
    conf = []
    for k, (a, b) in enumerate((PRINCIPALA,) + SECUNDARE):
        d = S.diferente(_scoruri(vc, "sonnet", a), _scoruri(vc, "sonnet", b))
        bs = _bs(d, straturi, seed + k)
        conf.append({"comparatie": f"{a} - {b}", "rol": "principala" if k == 0 else "secundara", **bs,
                     "verdict": S.verdict(bs["estimare"], bs["ic95"])})
    rez["confirmatorii"] = conf

    # 2. Acuratetea fiecarei conditii, total si pe distante (descriptiv, cu IC).
    acc = []
    for cons, conditii in (("sonnet", C.CONDITII_SONNET), ("opus", C.CONDITII_OPUS)):
        for cond in conditii:
            sc = _scoruri(vc, cons, cond)
            r = {"consilier": cons, "conditie": cond, **_bs(sc, straturi, seed + 100)}
            r["pe_distanta"] = {}
            for cl in CLASE:
                st = {k: v for k, v in straturi.items() if k.endswith(cl)}
                r["pe_distanta"][cl] = _bs(sc, st, seed + 101)
            rul = [x for x in vc if x["consilier"] == cons and x["conditie"] == cond]
            r["categorii"] = dict(Counter(x["evaluare"]["categorie"] for x in rul))
            r["trunchiate"] = sum(1 for x in rul if x["evaluare"].get("trunchiat"))
            r["refuzuri"] = sum(1 for x in rul if x["evaluare"].get("refuz"))
            r["rulari_valide"] = len(rul)
            r["invalide_definitiv"] = sum(1 for x in consilier if x["stare"] == "INVALIDA" and x["incercare"] == 2
                                          and x["consilier"] == cons and x["conditie"] == cond)
            r["tokeni_intrare_medie"] = (sum(x["rezultat"]["tokeni_intrare"] for x in rul) / len(rul)) if rul else None
            r["cost_total_usd"] = round(sum(x["rezultat"]["cost"] for x in rul), 4)
            if cond == "D":
                r["pasi_ceruti_medie"] = (sum(len(x["evaluare"]["pasi_primiti"]) for x in rul) / len(rul)) if rul else None
                r["dovada_primita"] = sum(1 for x in rul if x["evaluare"]["dovada_primita"])
            acc.append(r)
    rez["acuratete"] = acc

    # 3. Comparatiile descriptive.
    desc = []
    for k, (et, (c1, k1), (c2, k2)) in enumerate(DESCRIPTIVE):
        d = S.diferente(_scoruri(vc, c1, k1), _scoruri(vc, c2, k2))
        desc.append({"comparatie": et, **_bs(d, straturi, seed + 200 + k)})
    rez["descriptive"] = desc

    # 4. Interventia (AD, AK) pe mesajele A fara dovada critica: aceleasi (caz, repetare).
    fara = {(x["caz"], x["repetare"]) for x in ve if x["model"] == "4B" and x["sarcina"] == "mesaj"
            and not x["evaluare"]["contine_critic"]}
    filtru = (lambda x: (x["caz"], x["repetare"]) in fara)
    sA = _scoruri(vc, "sonnet", "A", filtru)
    sAD, sAK = _scoruri(vc, "sonnet", "AD"), _scoruri(vc, "sonnet", "AK")
    rez["interventie"] = {
        "mesaje_A_fara_dovada": len(fara),
        "A_pe_aceste_mesaje": _bs(sA, straturi, seed + 300),
        "AD": _bs(sAD, straturi, seed + 301), "AK": _bs(sAK, straturi, seed + 302),
        "AD - A": _bs(S.diferente(sAD, sA), straturi, seed + 303),
        "AD - AK": _bs(S.diferente(sAD, sAK), straturi, seed + 304),
    }

    # 5. Executorii si curatorul: omisiunea, selectia dovezii, incadrarea, formatul, lungimea, durata.
    exe = []
    for model, sarcina in EXECUTORI:
        rul = [x for x in ve if x["model"] == model and x["sarcina"] == sarcina]
        r = {"executor": model, "sarcina": sarcina, "rulari_valide": len(rul),
             "invalide_definitiv": sum(1 for x in executor if x["stare"] == "INVALIDA" and x["incercare"] == 2
                                       and x["model"] == model and x["sarcina"] == sarcina),
             "trunchiate": sum(1 for x in rul if x["evaluare"]["trunchiat"])}
        cont = {}
        for x in rul:
            cont.setdefault(x["caz"], []).append(1 if x["evaluare"]["contine_critic"] else 0)
        sc = S.scor_pe_caz(cont)
        r["contine_dovada"] = _bs(sc, straturi, seed + 400)
        r["contine_dovada_pe_distanta"] = {cl: _bs(sc, {k: v for k, v in straturi.items() if k.endswith(cl)},
                                                   seed + 401) for cl in CLASE}
        if sarcina == "mesaj":
            r["incadrare"] = dict(Counter(x["evaluare"]["incadrare"] for x in rul))
            r["caractere_medie"] = (sum(x["evaluare"]["caractere"] for x in rul) / len(rul)) if rul else None
        else:
            r["fara_format"] = sum(1 for x in rul if not x["evaluare"]["format_ok"])
            r["incadrare_ipoteza"] = dict(Counter(x["evaluare"]["incadrare_ipoteza"] for x in rul))
            r["pasi_medie"] = (sum(len(x["evaluare"]["pasi"]) for x in rul) / len(rul)) if rul else None
        tok = [x["rezultat"].get("tokeni_completare") or x["rezultat"].get("tokeni_iesire") or 0 for x in rul]
        r["tokeni_raspuns_max"] = max(tok) if tok else None
        dur = [x["rezultat"]["durata_s"] for x in rul]
        r["durata_medie_s"] = (sum(dur) / len(dur)) if dur else None
        exe.append(r)
    rez["executori"] = exe

    # 6. Acuratetea consilierului dupa incadrarea ipotezei (ApF), descriptiv.
    ipoteze = {x["id_rulare"]: x["evaluare"]["incadrare_ipoteza"] for x in ve if x["sarcina"] == "selectie"}
    pe_inc = {}
    for cond in ("Ap", "ApF"):
        for x in vc:
            if x["consilier"] == "sonnet" and x["conditie"] == cond and x["sursa"] in ipoteze:
                k = (cond, ipoteze[x["sursa"]])
                n, c = pe_inc.get(k, (0, 0))
                pe_inc[k] = (n + 1, c + (1 if x["evaluare"]["corect"] else 0))
    rez["acuratete_dupa_incadrarea_ipotezei"] = [{"conditie": k[0], "incadrare": k[1], "rulari": n, "corecte": c}
                                                  for k, (n, c) in sorted(pe_inc.items())]
    # Rularile invalide definitiv pe etapa; peste 5% = „afectat de infrastructura” (PROTOCOL 4.6).
    infra = {}
    for nume, jurnal, cheie in (("executor", executor, "model"), ("consilier", consilier, "consilier")):
        ids = {x["id_rulare"]: x for x in jurnal}
        grupe = Counter(x[cheie] for x in ids.values())
        for g, n in grupe.items():
            inv = sum(1 for x in jurnal if x[cheie] == g and x["stare"] == "INVALIDA" and x["incercare"] == 2)
            infra[f"{nume}/{g}"] = {"rulari": n, "invalide_definitiv": inv, "procent": round(100 * inv / n, 2),
                                    "afectat_de_infrastructura": inv / n > 0.05}
    rez["infrastructura"] = infra
    rez["cost_total_usd"] = round(sum(x["rezultat"]["cost"] for x in vc) +
                                  sum(x["rezultat"].get("cost", 0) for x in ve if x["model"] == "S"), 4)
    return rez


# ---------------------------------------------------------------- tabelele raportului

def _pp(v):
    return "—" if v is None else f"{v:+.1f}".replace(".", ",")


def _pc(v):
    return "—" if v is None else f"{v:.1f}%".replace(".", ",")


def _ic(ic, semn=True):
    if not ic:
        return "—"
    f = (lambda v: f"{v:+.1f}") if semn else (lambda v: f"{v:.1f}")
    return f"[{f(ic[0])}; {f(ic[1])}]".replace(".", ",")


def tabele(rez: dict) -> str:
    L = [f"# Tabelele raportului (faza {rez['faza']}, {rez['n_cazuri']} de cazuri)", "",
         "Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).", "",
         "## T1. Comparațiile confirmatorii (consilier Sonnet)", "",
         "| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri | Verdict |", "|---|---|---|---|---|---|"]
    for r in rez["confirmatorii"]:
        L.append(f"| {r['comparatie']} | {r['rol']} | {_pp(r['estimare'])} | {_ic(r['ic95'])} | {r['n']} | {r['verdict']} |")
    L += ["", "## T2. Diagnostice corecte pe condiții", "",
          "| Consilier | Condiția | Corecte | IC 95% | Scurtă | Medie | Lungă | Rulări valide | Corect / greșit / abținere / fără format | Trunchiate | Invalide definitiv | Tokeni intrare (medie) | Cost (USD) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rez["acuratete"]:
        cat = r["categorii"]
        cats = " / ".join(str(cat.get(k, 0)) for k in ("corect", "gresit", "abtinere", "fara_format"))
        tok = "—" if r["tokeni_intrare_medie"] is None else f"{r['tokeni_intrare_medie']:.0f}"
        L.append(f"| {r['consilier']} | {r['conditie']} | {_pc(r['estimare'])} | {_ic(r['ic95'], False)} | "
                 + " | ".join(_pc(r["pe_distanta"][cl]["estimare"]) for cl in CLASE)
                 + f" | {r['rulari_valide']} | {cats} | {r['trunchiate']} | {r['invalide_definitiv']} | {tok} | "
                 f"{str(r['cost_total_usd']).replace('.', ',')} |")
    d = next((r for r in rez["acuratete"] if r["conditie"] == "D" and r["consilier"] == "sonnet"), None)
    if d:
        pm = "—" if d.get("pasi_ceruti_medie") is None else f"{d['pasi_ceruti_medie']:.2f}".replace(".", ",")
        L += ["", f"Condiția D: pași ceruți în medie {pm}; dovada critică primită în {d.get('dovada_primita')} "
                  f"din {d['rulari_valide']} rulări."]
    L += ["", "## T3. Comparațiile descriptive (fără verdict)", "",
          "| Comparația | Diferența (pp) | IC 95% | Cazuri |", "|---|---|---|---|"]
    for r in rez["descriptive"]:
        L.append(f"| {r['comparatie']} | {_pp(r['estimare'])} | {_ic(r['ic95'])} | {r['n']} |")
    iv = rez["interventie"]
    L += ["", "## T4. Intervenția pe mesajele A fără dovada critică", "",
          f"Mesaje A (4B) fără dovada critică: {iv['mesaje_A_fara_dovada']}.", "",
          "| Măsura | Valoare | IC 95% | Cazuri |", "|---|---|---|---|"]
    for k, semn in (("A_pe_aceste_mesaje", False), ("AD", False), ("AK", False), ("AD - A", True), ("AD - AK", True)):
        r = iv[k]
        val = _pp(r["estimare"]) if semn else _pc(r["estimare"])
        L.append(f"| {k} | {val} | {_ic(r['ic95'], semn)} | {r['n']} |")
    L += ["", "## T5. Executorii și curatorul", "",
          "| Executor | Sarcina | Rulări valide | Conține dovada | IC 95% | Scurtă | Medie | Lungă | Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rez["executori"]:
        dur = "—" if r["durata_medie_s"] is None else f"{r['durata_medie_s']:.1f}".replace(".", ",")
        L.append(f"| {r['executor']} | {r['sarcina']} | {r['rulari_valide']} | {_pc(r['contine_dovada']['estimare'])} | "
                 f"{_ic(r['contine_dovada']['ic95'], False)} | "
                 + " | ".join(_pc(r["contine_dovada_pe_distanta"][cl]["estimare"]) for cl in CLASE)
                 + f" | {r['trunchiate']} | {r['invalide_definitiv']} | {r['tokeni_raspuns_max']} | {dur} |")
    L += ["", "## T6. Încadrarea (descriptiv)", "", "| Executor | Sarcina | Categorii |", "|---|---|---|"]
    for r in rez["executori"]:
        cat = r.get("incadrare") or r.get("incadrare_ipoteza") or {}
        extra = f"; fără format: {r['fara_format']}" if "fara_format" in r else ""
        L.append(f"| {r['executor']} | {r['sarcina']} | "
                 + ", ".join(f"{k}: {v}" for k, v in sorted(cat.items())) + extra + " |")
    L += ["", "| Condiția | Încadrarea ipotezei | Rulări | Corecte |", "|---|---|---|---|"]
    for r in rez["acuratete_dupa_incadrarea_ipotezei"]:
        L.append(f"| {r['conditie']} | {r['incadrare']} | {r['rulari']} | {r['corecte']} |")
    L += ["", "## T7. Rulările invalide definitiv (peste 5% = afectat de infrastructură)", "",
          "| Etapa | Rulări | Invalide definitiv | Procent | Afectat |", "|---|---|---|---|---|"]
    for k, v in sorted(rez["infrastructura"].items()):
        L.append(f"| {k} | {v['rulari']} | {v['invalide_definitiv']} | {_pc(v['procent'])} | "
                 f"{'da' if v['afectat_de_infrastructura'] else 'nu'} |")
    L += ["", f"Costul total al fazei prin API: {str(rez['cost_total_usd']).replace('.', ',')} USD.", ""]
    return "\n".join(L)


def main() -> int:
    with C.Rezervare("analiza") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        dosar = C.REZULTATE / "principal"
        if (dosar / "analiza_incheiata.json").exists():
            print("OPRIT: analiza a fost deja executata; se ruleaza o singura data.")
            return 2
        pb = V.verifica_sums()
        if pb:
            print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(pb))
            return 2
        pb = V.faza_incheiata("principal")
        if pb:
            print("OPRIT: " + "; ".join(pb))
            return 2
        ok, probleme, _ = V.integritate("principal")
        if not ok:
            print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme[:20]))
            return 1
        rez = analizeaza("principal")
        C.scrie_json(dosar / "analiza.json", rez)
        C.scrie_atomic(dosar / "tabele_raport.md", tabele(rez))
        C.scrie_json(dosar / "analiza_incheiata.json", {"ora_utc": C.acum(), "sha256_manifest": V.sha_manifest(),
                                                       "sha256_consilier": C.sha256_fisier(C.cale_consilier("principal")),
                                                       "sha256_executor": C.sha256_fisier(C.cale_executor("principal"))})
        for r_ in rez["confirmatorii"]:
            print(f"{r_['comparatie']}: {_pp(r_['estimare'])} pp {_ic(r_['ic95'])} -> {r_['verdict']}")
        print(f"Scris {dosar / 'tabele_raport.md'}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
