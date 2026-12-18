# Ce trimite modelul mic consilierului?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25166753.svg)](https://doi.org/10.5281/zenodo.25166753)

**Summary (English, AI-assisted translation; the Romanian text is authoritative).** When a small local agent (Qwen3.5 4B) consults a large cloud model, what should the advisor receive? On 72 generated incident states (two families, six-cause runbooks, one decisive step at controlled distance), Claude Sonnet 5.5 diagnosed from the 4B agent's own message, the full transcript, steps chosen by the agent, or a command index with on-demand outputs; Qwen3.5 9B, a Sonnet curator and Claude Opus 5.5 were descriptive variants. Preregistered and frozen (Git tag, SHA-256), audited once by separate AI tools (not human peer review), pilot data excluded; 3,904 final valid runs (864 local-agent, 216 curator and 2,824 advisor runs); the report was revised once after an independent AI evaluation.

- Full transcript vs 4B message: 98.1% vs 62.5% correct, A − C = −35.6 pp (95% CI −44.0 to −27.3), **transcript better**.
- Command index with requests vs transcript: −28.2 pp (95% CI −37.0 to −19.9), **transcript better**.
- Steps chosen by 4B vs its message: +13.9 pp (95% CI +4.2 to +23.6), **selected steps better** (nominal secondary; the interval does not establish an effect of at least 10 pp). Post hoc, 80% of this advantage lies in the memory-kill cases, and most Ap misses occurred when the selection JSON could not be parsed.
- No valid final C1–C6 label was wrong: 843 misses were abstentions and one a malformed abstention. A predefined evidence marker was detected in 96.3% of 4B messages; it does not measure semantic fidelity, and the mechanism of the abstentions was not isolated.

**In practice:** in a similar setup, send the advisor the raw command outputs, not the small model's summary; if the history is too long, send a few relevant steps, still raw.

Limits: synthetic English material with two residual inconsistencies, generated transcripts, one small-model family, two Claude advisors. Report: [`raport/raport_ce_trimite_modelul_mic.pdf`](raport/raport_ce_trimite_modelul_mic.pdf). Archived on Zenodo: [10.5281/zenodo.25166753](https://doi.org/10.5281/zenodo.25166753). *Status: completed.*

---

Când un agent local mic se blochează și cere sfat unui model mare, ce trebuie să primească modelul mare: mesajul scris chiar de modelul mic sau toată transcrierea? Experimentul măsoară cât de des pune consilierul diagnosticul corect, pe aceleași stări înghețate ale agentului, în funcție de canalul prin care ajung dovezile. Măsoară diagnosticul consilierului (ca aproximare a calității sfatului), nu executarea lui.

**Stare:** încheiat. Rularea principală, analiza (o singură dată) și raportul sunt gata: [`raport/raport_ce_trimite_modelul_mic.pdf`](raport/raport_ce_trimite_modelul_mic.pdf); raportul a fost revizuit o singură dată după evaluarea independentă (`raport/evaluare_independenta_chatgpt.md`, `raport/triere_evaluare_independenta.md`). După revizie, Rezumatul și Abstractul au fost reformulate pe înțelesul cititorului care citește doar prima pagină (13 dec. 2026), fără schimbarea cifrelor, a verdictelor sau a limitelor; tot atunci s-a adăugat în 7.1 o sinteză a contribuției proprii, fără conținut nou, formulată impersonal („căutarea țintită”, nu „căutarea noastră”). Apoi (13 dec. 2026, seara), tot editorial: terminologie („oprire forțată” în loc de „ucidere”, „reface”), propunerea originală și auditurile ei în `raport/originea_ideii/`, soarta ipotezelor din propunere și predicțiile auditorului în 7.1, ideile netestate în 7.7, fișierul `CITATION.cff`. Întrebarea, designul, regulile de decizie și limitele sunt în [PROTOCOL.md](PROTOCOL.md).

**Citare:** Boticiu, O. (2026). *Ce trimite modelul mic consilierului?* (v1.0). Zenodo. https://doi.org/10.5281/zenodo.25166753 (vezi și `CITATION.cff`).

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

## Structura

- `PROTOCOL.md`: întrebarea, designul, regulile de decizie, procesul și limitele;
- `scripts/`: codul (Python 3.10+, biblioteca standard; `keyring` doar pentru cheia API din Windows Credential Manager);
- `teste/`: testele automate, cu modele simulate;
- `data/`: cazurile, planurile și, după rulare, jurnalele;
- `rezultate/`: reperele strategiilor naive, simularea volumului, rapoartele pilotului, rezultatul repetiției generale și analiza;
- `raport/`: scheletul raportului (scris înainte de rulare) și, la final, raportul.

## Procesul

Ordinea etapelor e fixă:

1. protocol și cod;
2. auditul pre-execuție, într-o singură rundă: Codex verifică codul și execuția, ChatGPT designul și măsura;
3. corecturile aprobate;
4. pilot;
5. o singură corectură (→ mini-pilot);
6. repetiția generală (o parcurgere completă a experimentului cu modele simulate, înainte de înghețare);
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

# Înainte de pilot: fișierele GGUF și șabloanele lor de chat
.venv\Scripts\python.exe scripts\modele_gguf.py --dosar D:\LMStudio\Models

# Înainte de fiecare sesiune locală: modelul se încarcă de mână, cu unealta de pregătire, care dă GO/NO-GO:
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

- **Reproducerea analizei:** intrările sunt jurnalele brute (`data/executor_principal.jsonl`, `data/consilier_principal.jsonl`), planul consilierului (`data/plan_consilier_principal.json`), jurnalul sesiunilor (`data/sesiuni.jsonl`), registrul apelurilor API (`data/apeluri_api.jsonl`), cazurile și manifestul `scripts/SHA256SUMS`. Comanda `python scripts/analiza.py --reproducere DOSAR_NOU` reface tabelele și scorurile pe caz într-un dosar nou și le compară (SHA-256) cu rezultatul oficial. Fișierele text au finaluri de linie LF (`.gitattributes`), ca manifestul să fie valabil și pe Windows. Analiza a fost scrisă pentru Python 3.10+, doar cu biblioteca standard.
- **Replicarea:** rulările cu modelele sunt replicări, nu reproduceri. Modelele locale și cele prin API nu dau aceleași texte la a doua rulare. Mediul fixat în cod (versiunea LM Studio, runtime-ul, ID-urile modelelor) se adaptează într-o copie.

## Notă despre etichetele interne

În protocol, în cod și în fișierele de audit apar etichete de lucru ale autorului: coduri formate din litera „Q” și două cifre (întrebările din lista lui de cercetare), din litera „L” și două cifre (lecții de proces din experimentele anterioare) și codurile constatărilor din audit (numele auditorului urmat de o literă și un număr). Experimentul următor e [`de-ce-se-abtine-consilierul`](https://github.com/ovidiuboticiu/de-ce-se-abtine-consilierul). Protocolul și scripturile sunt înghețate cu amprente SHA-256, așa că etichetele au rămas în text. Ele nu sunt necesare pentru înțelegerea sau reproducerea experimentului: raportul final le explică în cuvinte acolo unde contează.
