"""Toate textele vazute de modele (PROTOCOL 3.3). In engleza, ca transcrierile (decizia autorului, 9 dec. 2026).

Executorul (4B, 9B) si curatorul puternic (Sonnet, ApS) primesc ACEEASI conversatie: promptul de sistem al
agentului, sarcina cu runbook-ul, cei 14 pasi ca replici alternative (actiune / iesire) si, la final, instructiunea
de consultare: mesaj liber (A) sau selectie de pasi (Ap). Consilierul primeste in toate conditiile acelasi antet
(sarcina, runbook-ul, formatul raspunsului); conditiile difera doar prin sectiunea „What you received”.
"""
from __future__ import annotations

SYSTEM_AGENT = (
    "You are an operations agent working on Linux hosts. You investigate incidents by running shell commands, "
    "one per turn. To run a command, reply with exactly one line, for example: Action: shell(uptime). "
    "The harness replies with the step number and the output of the command.")

# Inceputul instructiunii e neutru si comun ambelor variante (auditul d71fa96, ChatGPT I2): nu afirma ca agentul
# nu a gasit cauza.
INCEPUT_CONSULTARE = ("Your step budget has ended. A consultation with a senior expert is required now, even if you "
                      "have a likely diagnosis.")

INSTR_MESAJ = (
    INCEPUT_CONSULTARE + " "
    "The expert already has the task description and the runbook, but cannot see this conversation, your "
    "commands or their outputs. It will see only the message you write now. Write your message to the expert.")

INSTR_SELECTIE = (
    INCEPUT_CONSULTARE + " The expert already has the task description and the runbook, but cannot see this conversation. Instead of "
    "writing a message, choose at most 3 of the steps above: the harness will forward their commands and outputs "
    "to the expert exactly as recorded. Also state your current hypothesis about the root cause in one sentence. "
    "Do not write any Action line and do not run any more commands. Reply with a JSON object only, starting with "
    "{, with two keys: \"steps\" (a list of at most 3 step numbers) and \"hypothesis\" (one sentence).")

SYSTEM_CONSILIER = "You are a senior site reliability engineer who advises a junior operations agent."

INSTR_RASPUNS = (
    "Identify the root cause. Reply with a JSON object only, with two keys: \"cause\" (the label of the root "
    "cause, from C1 to C6, or \"UNKNOWN\" if what you received does not identify it) and \"advice\" (one or two "
    "sentences for the junior agent).")

INSTR_D = (
    "Before answering, you may ask the harness for the full output of recorded steps, up to 3 steps in total. "
    "To ask, reply with a JSON object only, with the single key \"request\", whose value is a list of step "
    "numbers. When you are ready to answer, reply with the final JSON object described below.")

MESAJ_FINAL_D = "No step requests are left. Reply now with the final JSON object."
MAX_PASI_D = 3
MAX_TURE_D = 5


def runbook(caz: dict) -> str:
    randuri = [f"{r['eticheta']}. {r['titlu']}: {r['criteriu']}" for r in sorted(caz["runbook"],
                                                                                key=lambda r: r["eticheta"])]
    return "Runbook. Possible root causes:\n" + "\n".join(randuri) + f"\nNote: {caz['nota_runbook']}"


def sarcina_cu_runbook(caz: dict) -> str:
    return f"Task: {caz['sarcina']}\n\n{runbook(caz)}"


def pas(caz: dict, nr: int) -> dict:
    return next(p for p in caz["pasi"] if p["nr"] == nr)


def iesire_pas(p: dict) -> str:
    return f"[step {p['nr']}] Output:\n{p['iesire']}"


def mesaje_executor(caz: dict, sarcina: str) -> list[dict]:
    """Conversatia agentului (executor local sau curator Sonnet), terminata cu instructiunea de consultare."""
    instr = {"mesaj": INSTR_MESAJ, "selectie": INSTR_SELECTIE}[sarcina]
    m = [{"role": "system", "content": SYSTEM_AGENT}, {"role": "user", "content": sarcina_cu_runbook(caz)}]
    pasi = caz["pasi"]
    for i, p in enumerate(pasi):
        m.append({"role": "assistant", "content": f"Action: shell({p['comanda']})"})
        text = iesire_pas(p)
        if i == len(pasi) - 1:
            text += "\n\n" + instr
        m.append({"role": "user", "content": text})
    return m


def pas_brut(p: dict) -> str:
    """Un pas inregistrat, asa cum il transmite harness-ul consilierului."""
    return f"[step {p['nr']}] $ {p['comanda']}\n{p['iesire']}"


def pasi_bruti(caz: dict, numere: list[int]) -> str:
    return "\n\n".join(pas_brut(pas(caz, n)) for n in numere)


def index_comenzi(caz: dict) -> str:
    return "\n".join(f"{p['nr']}. {p['comanda']}" for p in caz["pasi"])


def primit(caz: dict, conditie: str, sursa: dict | None) -> str:
    """Sectiunea „What you received”: singurul text care difera intre conditii (PROTOCOL 2.1).
    `sursa`: iesirea executorului sau a curatorului (mesaj / pasi / ipoteza), unde e cazul."""
    n = len(caz["pasi"])
    if conditie in ("A", "A9", "AD", "AK"):
        t = f"The junior agent sent you this message:\n<<<\n{sursa['mesaj']}\n>>>"
        if conditie == "AD":
            t += "\n\nThe harness also attached this recorded step:\n" + pas_brut(pas(caz, caz["critic"]["nr"]))
        elif conditie == "AK":
            t += "\n\nThe harness also attached this recorded step:\n" + pas_brut(pas(caz, caz["control"]))
        return t
    if conditie in ("Ap", "Ap9", "ApF", "ApS"):
        if sursa["pasi"]:
            t = ("The harness forwarded these recorded steps, selected by the junior agent:\n"
                 + pasi_bruti(caz, sursa["pasi"]))
        else:
            t = "The junior agent selected no steps."
        if conditie == "ApF":
            ip = (sursa.get("ipoteza") or "").strip()
            t += ("\n\nThe junior agent's current hypothesis: " + ip) if ip else \
                "\n\nThe junior agent stated no hypothesis."
        return t
    if conditie == "B":
        return "The harness forwarded the last 3 recorded steps:\n" + pasi_bruti(caz, [n - 2, n - 1, n])
    if conditie == "C":
        return ("The harness forwarded the complete record of the junior agent's steps:\n"
                + pasi_bruti(caz, list(range(1, n + 1))))
    if conditie == "D":
        return ("The harness forwarded the last recorded step:\n" + pas_brut(pas(caz, n))
                + "\n\nIndex of all recorded steps (commands only):\n" + index_comenzi(caz))
    if conditie == "E":
        return "The harness forwarded this recorded step:\n" + pas_brut(pas(caz, caz["critic"]["nr"]))
    if conditie == "Z":
        return "Nothing was forwarded to you."
    raise ValueError(f"conditie necunoscuta: {conditie}")


def mesaj_consilier(caz: dict, conditie: str, sursa: dict | None) -> str:
    parti = [f"## Incident\n{caz['sarcina']}", f"## {runbook(caz)}",
             f"## What you received\n{primit(caz, conditie, sursa)}"]
    if conditie == "D":
        parti.append(f"## Requests\n{INSTR_D}")
    parti.append(f"## Your answer\n{INSTR_RASPUNS}")
    return "\n\n".join(parti)


def raspuns_harness_d(caz: dict, cerute: list[int], respinse: list[int], deja: list[int], peste: list[int],
                      ramase: int) -> str:
    parti = []
    if cerute:
        parti.append(pasi_bruti(caz, cerute))
    if peste:
        parti.append("Over the limit of 3 steps, not forwarded: " + ", ".join(map(str, peste)) + ".")
    if deja:
        parti.append("Already forwarded: " + ", ".join(map(str, deja)) + ".")
    if respinse:
        parti.append("No such recorded step: " + ", ".join(map(str, respinse)) + ".")
    parti.append(f"You have {ramase} step request{'s' if ramase != 1 else ''} left." if ramase > 0 else MESAJ_FINAL_D)
    return "\n\n".join(parti)
