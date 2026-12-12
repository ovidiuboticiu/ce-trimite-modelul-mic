# Ce trimite modelul mic consilierului?

**Summary (English, AI-assisted translation; the Romanian text is authoritative).** When a small local agent (Qwen3.5 4B) gets stuck and consults a large model (Claude Sonnet 5.5), how good is the advice if the small model writes the message itself, compared with automatically forwarding the whole transcript? On 72 generated incident-diagnosis cases (two families, six causes each, one decisive observation placed 1–11 steps before the consultation), the advisor receives the same task and runbook in every condition. Only the evidence channel changes:

- the message written by 4B (A);
- the full transcript (C);
- the last 3 steps (B);
- an interactive channel where the advisor may request up to 3 recorded steps from an index of commands (D);
- steps selected by 4B and forwarded verbatim (Ap);
- the decisive step alone (E);
- nothing (Z).

Exploratory arms:

- a strong curator (Sonnet selects the steps);
- the same steps with and without 4B's hypothesis;
- a second executor (Qwen3.5 9B);
- Opus 5.5 as a second advisor;
- an intervention adding the decisive step, or a control step, to messages that omitted it.

The main comparison is A − C on the proportion of correct diagnoses, with a symmetric ±10 percentage-point rule. Scoring is deterministic. The design is preregistered: audited once by two separate AI tools (not human peer review), piloted, and frozen by a Git tag before the main run. *Status: protocol draft, audit corrections applied, before the pilot.*

---

Când un agent local mic se blochează și cere sfat unui model mare, ce trebuie să primească modelul mare: mesajul scris chiar de modelul mic sau toată transcrierea? Experimentul măsoară cât de des pune consilierul diagnosticul corect, pe aceleași stări înghețate ale agentului, în funcție de canalul prin care ajung dovezile. Măsoară diagnosticul consilierului (ca aproximare a calității sfatului), nu executarea lui.

**Stare:** proiect de protocol, după trierea auditului (corecturile aplicate într-o singură rundă; `raport/triere_audit_d71fa96.md`), înainte de pilot. Întrebarea, designul, regulile de decizie și limitele sunt în [PROTOCOL.md](PROTOCOL.md).

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

## Structura

- `PROTOCOL.md`: întrebarea, designul, regulile de decizie, procesul și limitele;
- `scripts/`: codul (Python 3.10+, biblioteca standard; `keyring` doar pentru cheia API din Windows Credential Manager);
- `teste/`: testele automate, cu modele simulate;
- `data/`: cazurile, planurile și, după rulare, jurnalele;
- `rezultate/`: reperele strategiilor naive, simularea volumului, rapoartele pilotului, repetiția generală și analiza;
- `raport/`: scheletul raportului (scris înainte de rulare) și, la final, raportul.

## Procesul

Ordinea etapelor e fixă:

1. protocol și cod;
2. auditul pre-execuție, într-o singură rundă: Codex verifică codul și execuția, ChatGPT designul și măsura;
3. corecturile aprobate;
4. pilot;
5. o singură corectură (→ mini-pilot);
6. repetiția generală;
7. înghețare (tag `v1.0-inghetat`; după abaterea din PROTOCOL 8, `v1.1-inghetat`);
8. rularea principală;
9. analiza, rulată o singură dată;
10. citirea răspunsurilor;
11. raport;
12. evaluarea independentă a raportului;
13. o singură revizie;
14. publicare.

## Cum se rulează

Folderul de lucru de pe laptop e o clonă a acestui repo: înghețarea și rularea se fac din același loc.

Cheia API Anthropic se citește din Windows Credential Manager (serviciul `ExploratorConexiuni`, aceeași cheie ca în `stabilitatea-noveltygate`) sau din variabila de mediu `ANTHROPIC_API_KEY`. Cheia nu se scrie în fișiere.

### Windows (PowerShell)

```powershell
cd D:\Users\User\Desktop\Experimente
git clone https://github.com/ovidiuboticiu/ce-trimite-modelul-mic Ce-Trimite-Modelul-Mic
cd Ce-Trimite-Modelul-Mic
python -m venv .venv
.venv\Scripts\python.exe -m pip install keyring
.venv\Scripts\python.exe -m unittest discover -s teste -v

# Înainte de pilot: fișierele GGUF și șabloanele lor de chat (L39)
.venv\Scripts\python.exe scripts\modele_gguf.py --dosar D:\LMStudio\Models

# Înainte de fiecare sesiune locală: modelul se încarcă de mână, cu unealta de pregătire (L49), care dă GO/NO-GO:
.venv\Scripts\python.exe unelte\pregateste_lmstudio.py --model qwen3.5-4b --context 8192 --runtime llama.cpp-win-x86_64-avx2@2.86.1 --cuantizare Q4_K_M
# (setările salvate ale modelului: 8 fire, „Enable Thinking” oprit; apoi, la GO:)
.venv\Scripts\python.exe scripts\ruleaza.py --faza pilot --etapa executor --model 4B
.venv\Scripts\python.exe scripts\ruleaza.py --faza pilot --etapa executor --model 9B
.venv\Scripts\python.exe scripts\ruleaza.py --faza pilot --etapa curator
.venv\Scripts\python.exe scripts\ruleaza.py --faza pilot --etapa consilier
.venv\Scripts\python.exe scripts\raport_pilot.py --faza pilot
# fisa_oarba.csv o citește ChatGPT (promptul: rezultate\pilot\prompt_fisa_oarba.md); după ce e completată:
.venv\Scripts\python.exe scripts\raport_pilot.py --faza pilot --compara
# fisa_arbitraj.csv: Claude decide la fiecare rând (PROTOCOL 7.2)

# După corectura unică (și mini-pilot, dacă e cazul, cu --faza minipilot):
.venv\Scripts\python.exe scripts\simulare_volum.py
.venv\Scripts\python.exe scripts\repetitie.py
.venv\Scripts\python.exe scripts\ingheata.py

# Rularea principală (aceleași patru etape, cu --faza principal), apoi:
.venv\Scripts\python.exe scripts\analiza.py
.venv\Scripts\python.exe scripts\raport_pilot.py --validare
.venv\Scripts\python.exe scripts\raport_pilot.py --validare --compara

# Verificarea analizei, într-un dosar nou (rezultatul oficial nu se suprascrie):
.venv\Scripts\python.exe scripts\analiza.py --reproducere rezultate\reproducere
```

Sesiunile se pot opri oricând (Ctrl+C) și se reiau cu aceeași comandă. Un clic în fereastra PowerShell poate pune rularea pe pauză (QuickEdit); se continuă cu o tastă.

### Linux și macOS

```bash
python3 -m venv .venv && .venv/bin/python -m pip install keyring
.venv/bin/python -m unittest discover -s teste -v
.venv/bin/python scripts/ruleaza.py --faza pilot --etapa executor --model 4B
# ... aceleași comenzi, cu căi scrise cu „/”
sha256sum -c scripts/SHA256SUMS      # după înghețare (pe macOS: shasum -a 256 -c scripts/SHA256SUMS)
```

## Reproducere și replicare

- **Reproducerea analizei:** intrările sunt jurnalele brute (`data/executor_principal.jsonl`, `data/consilier_principal.jsonl`), planul consilierului (`data/plan_consilier_principal.json`), jurnalul sesiunilor (`data/sesiuni.jsonl`), registrul apelurilor API (`data/apeluri_api.jsonl`), cazurile și manifestul `scripts/SHA256SUMS`. Comanda `python scripts/analiza.py --reproducere DOSAR_NOU` refă tabelele și scorurile pe caz într-un dosar nou și le compară (SHA-256) cu rezultatul oficial. Fișierele text au finaluri de linie LF (`.gitattributes`), ca manifestul să fie valabil și pe Windows. Analiza a fost scrisă pentru Python 3.10+, doar cu biblioteca standard.
- **Replicarea:** rulările cu modelele sunt replicări, nu reproduceri. Modelele locale și cele prin API nu dau aceleași texte la a doua rulare. Mediul fixat în cod (versiunea LM Studio, runtime-ul, ID-urile modelelor) se adaptează într-o copie.
