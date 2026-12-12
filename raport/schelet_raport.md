# Scheletul raportului Q58 (scris înainte de rulare; L48)

Urmează `triere-cercetare/standarde/raport_model.md`. Cifrele se iau **doar** din `rezultate/principal/tabele_raport.md` (tabelele T1–T7, plus anexele descriptive T8 pe cauze și T9 costul din registrul apelurilor) și din `scoruri_pe_caz.csv`, regenerat de `scripts/analiza.py` pe datele reale. Locurile marcate „[din audit]” se completează după trierea auditului, cu fiecare constatare importantă (L33). Etichetele epistemice (FAPT, INFERENȚĂ, IPOTEZĂ, INCERTITUDINE) se folosesc doar în secțiunile 8 și 11 (`standarde/etichete_epistemice_test.md`).

## Rezumat (română, o singură pagină)

Întrebarea; designul (72 de cazuri, 13 condiții cu Sonnet, 2 cu Opus, 2 executori locali); rezultatul principal A − C din T1; D − C și Ap − A din T1; o frază despre curator (T3) și omisiune (T5); limita principală.

## Abstract (engleză, o singură pagină)

Background, Question, Design, Results (T1), Conclusion, Keywords.

## 1. Introducere

Tiparul executor mic – consilier mare; alegerea canalului (unealta de consiliere Anthropic: transcriere; Pydantic AI: mesajul executorului).

## 2. Întrebarea

Din PROTOCOL 1, cu ipotezele și UtilityGate.

## 3. Context și literatură

ARIA, ADAPT, StepGate, Chu & Shen, SWE-Protégé, Handoff Tax, State Compression; ce nu e acoperit (a doua opinie, `triere-cercetare/a_doua_opinie/Q58_*`). NoveltyGate descris ca atare (L19).

## 4. Metodă

- **4.1 Design:** condițiile (PROTOCOL 2.1), ce diferă între ele, comparațiile, unitatea (cazul).
- **4.2 Material:** generatorul, cele două familii, distanța, regula materialului; contaminarea.
- **4.3 Agentul și uneltele:** transcrierea scrisă de generator, prezentată ca proprie; harness-ul din D.
- **4.4 Textele văzute de model:** rezumat; textul complet în Anexa A.
- **4.5 Măsuri și oracol:** diagnostic corect; omisiunea (markerii); încadrarea; reperele naive (`rezultate/repere_naive.md`).
- **4.6 Modele și mediul de rulare:** LM Studio, runtime-ul citit, setările; API, raționamentul, limitele.
- **4.7 Analiza:** bootstrap stratificat pe caz, pragul ±10 pp, regulile.
- **4.8 Volumul:** `rezultate/simulare_volum.md`; limita declarată pentru Ap − A.

## 5. Desfășurare și integritate

- **5.1 Audit:** Codex și ChatGPT (trei rulări ChatGPT, tratate ca un singur auditor), commitul `d71fa96`, constatările pe categorii și deciziile din `raport/triere_audit_d71fa96.md`. [din audit]
- **5.2 Pilot și corectura:** `rezultate/pilot/raport_pilot.md`; semnalele porților (validitate, avertisment); citirea oarbă (ChatGPT) și arbitrajul (Claude), cu acordul pe tipuri; corectura unică; mini-pilotul, dacă a rulat, cu diferențele față de pilot.
- **5.3 Înghețarea:** manifestul, tagurile `v1.0-inghetat` și `v1.1-inghetat` (abaterea 1), commiturile.
- **5.4 Fluxul rulărilor:** planificate → valide → invalide → reluate → excluse; T7; sesiunile și durata.
- **5.5 Controlul analizei:** analiza rulată o singură dată (`analiza_incheiata.json`).
- **5.6 Validarea oracolului:** fișa oarbă a rularii principale (`rezultate/principal/fisa_oarba.csv`), citită de ChatGPT, și arbitrajul lui Claude; acordul oracol–citire pe tipuri; limita: cititorul și arbitrul sunt modele.
- **5.7 Abateri de la protocol:** tabel.

## 6. Rezultate

- **6.1 Rezultatele pe condiții:** T2.
- **6.2 Comparația principală:** T1, rândul A − C, cu verdictul; perechile planificate și pierdute; sensibilitatea la datele lipsă, dacă s-a aplicat.
- **6.3 Comparațiile secundare:** T1, rândurile D − C și Ap − A.
- **6.4 Analize descriptive:** T3 (comparațiile descriptive), T4 (intervenția), T5 (executorii și curatorul), T6 (încadrarea).
- **6.5 Probleme de execuție:** răspunsuri tăiate (pe rulare și pe tură), refuzuri și răspunsuri fără format (T2, T5); rulări invalide pe etapă (T7); costul (T9).

## 7. Comparația cu experimentele anterioare (exploratorie)

`cuprinsul-memoriei` (4B nu folosește informația pe care o are în față).

## 8. Discuție

- **8.1 Ce arată rezultatele.**
- **8.2 Ce nu arată rezultatele.**
- **8.3 Explicații alternative:** [din audit]; materialul sintetic; dovada ușor de recunoscut; indexul din D; comparațiile între politici întregi; markerul literal față de sens; diagnosticul față de sfat; regimul diferit de raționament Opus/Sonnet.
- **8.4 Relevanța practică.**
- **8.5 Ce ar fi schimbat concluzia:** pentru fiecare verdict din T1, dovada opusă.
- **8.6 Lecții de proces.**
- **8.7 Întrebări deschise** („netestată aici”).

## 9. Limite

PROTOCOL 11, plus ce apare în pilot și în rulare. [din audit]

## 10. Transparență, reproducere și rolul instrumentelor AI

„Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.” Reproducerea analizei din datele brute (`analiza.py --reproducere`); replicarea cu modelele; rolul ChatGPT (cititor orb) și al lui Claude (arbitru).

## 11. Concluzie

## Bibliografie

## Anexe

- A: textele exacte văzute de modele (`scripts/prompturi.py`).
- B: scorurile pe caz (`rezultate/principal/scoruri_pe_caz.csv`).
- C: T8 și T9.

- **Anexa A.** Textele văzute de modele (`scripts/prompturi.py`) și regulile oracolului (`scripts/oracol.py`).
- **Anexa B.** Rezultatele pe cazuri, pe condiții.
- **Anexa C.** Fișa de reproducere.
- **Anexa D.** Exemple: un mesaj A cu dovada, unul fără; o selecție; o conversație D.
