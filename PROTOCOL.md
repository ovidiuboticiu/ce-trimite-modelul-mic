# Protocol — Ce trimite modelul mic consilierului? (Q58)

**Stare:** proiect, înainte de audit.

Experimentul Q58 din `triere-cercetare`, pornit de la ideea autorului „Weak-Executor Consultation Blind Spot” (v0.1, 2 octombrie 2026, cu două audituri). Protocolul urmează `standarde/protocol_model.md`. Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste automate (`teste/`), deci nu se repetă aici. Până la înghețare, acest document este un proiect de preînregistrare.

---

## 1. Întrebarea

**Întrebarea, într-o propoziție.** Când un agent local mic (Qwen3.5 4B), oprit într-o stare înghețată, consultă un model mare (Claude Sonnet 5.5), cât de des pune consilierul diagnosticul corect dacă primește mesajul compus de modelul mic, față de cazul în care primește automat toată transcrierea?

Experimentul măsoară **calitatea sfatului** (diagnosticul consilierului), nu executarea lui de către agent.

**Ipotezele.**

- *Principală (confirmatorie):* diferența A − C (mesajul compus de 4B − transcrierea completă), la proporția diagnosticelor corecte.
- *Secundare (confirmatorii):*
  - D − C: consilierul interactiv, care cere singur cel mult 3 pași deja înregistrați, față de transcrierea completă;
  - Ap − A: pașii aleși de 4B, transmiși brut, față de mesajul liber al lui 4B.
- *Exploratorii (descriptive, fără verdict):* curatorul puternic (ApS − Ap), încadrarea (ApF − Ap), al doilea executor (A9 − A, Ap9 − Ap), consilierul Opus (A și C cu Opus), intervenția pe mesajele fără dovadă (AD − A, AD − AK), efectul distanței până la dovada critică, omisiunea dovezii și încadrarea în mesajele executorilor, tokenii și costul fiecărui canal.

**Ce rezultat ar susține fiecare răspuns.** Pragul de relevanță practică este de 10 puncte procentuale (pp), simetric (regulile complete în secțiunea 6.2):

| Rezultat (A − C) | Răspunsul |
|---|---|
| intervalul de încredere 95% e strict sub 0, iar estimarea e ≤ −10 pp | **mesajul compus de modelul mic e mai slab decât transcrierea** |
| intervalul e strict între −10 și +10 pp | **practic echivalente**: mesajul compus ajunge, la acest tip de sarcini |
| intervalul e strict peste 0, iar estimarea e ≥ +10 pp | **mesajul compus e mai bun decât transcrierea** (ar însemna că transcrierea îl încurcă pe consilier) |
| orice altceva | **neconcludent** |

Pentru D − C și Ap − A se aplică aceleași reguli, cu numele condițiilor respective.

**Ce decizie practică s-ar schimba.** Cine leagă un agent local de un consilier din cloud alege ce îi trimite: tot contextul (cost mai mare, mai multe date locale expuse) sau doar ce alege modelul mic. Unealta de consiliere a Anthropic trimite automat toată conversația, iar Pydantic AI lasă executorul să compună mesajul.

- A mai slab → transcrierea completă; sau D, dacă D ≈ C cu mai puțini tokeni; sau indicarea pașilor prin număr (Ap), dacă Ap > A.
- A ≈ C → mesajul compus de modelul mic, mai ieftin și mai discret.
- A mai bun → transcrierea nu e alegerea implicită sigură nici pentru un consilier puternic.

**UtilityGate (L34).**

1. *Cine folosește rezultatul:* autorul, la construirea unui agent local care poate cere ajutor unui model mare, și oricine folosește tiparul executor mic – consilier mare.
2. *Ce decizie ia:* alege canalul (transcriere completă, mesaj compus de executor, pachet fix sau canal interactiv).
3. *Rezultatul cel mai probabil:* A clar sub C când dovada critică e veche, aproape egal când e recentă. Așa au prezis auditorul ideii (2 octombrie 2026) și lucrarea Chu & Shen (selecția făcută de model pierde informație: 66–69% față de 100% la schimbul întrebare–răspuns).
4. *Ce face autorul diferit după fiecare rezultat:* vezi lista de mai sus.
5. *Util indiferent de rezultat:* da. Și rezultatul cel mai probabil decide canalul, iar D, Ap și curatorul puternic nu sunt evidente dinainte.

**Verdict: trece** (aprobat de autor pe 9 decembrie 2026).

**Ce nu testează experimentul.**

- Când decide agentul să ceară ajutor: consultarea e forțată, la același punct, pentru toate condițiile.
- Executarea sfatului de către agent și succesul final al sarcinii.
- Sarcini reale: cazurile sunt generate de cod, în două familii de incidente fictive (secțiunea 3.1).
- Alte familii de modele mici: ambii executori sunt Qwen3.5.
- Traiectorii produse chiar de modelul mic: istoricul e scris de generator și i se prezintă modelului ca propria lui conversație (secțiunea 11).
- Limba română: materialul e în engleză (decizia autorului, 9 decembrie 2026).

**Ce știe autorul dinainte.**

- *Chu & Shen (noiembrie 2026):* faptele selectate de model au pierdut informație față de colectarea deterministă și față de schimbul întrebare–răspuns (66–69%, 74%, 100%, pe Qwen3.5 9B și 27B). Același model era însă de ambele părți, iar sarcina era sintetică.
- *SWE-Protégé (februarie 2026):* istoricul complet nu a câștigat clar față de ultimele 5 mesaje (29,0% față de 29,4% fără intervenție la buclă). Măsura era însă rezolvarea sarcinii, nu calitatea sfatului.
- *The Handoff Tax (august 2026):* la transferul controlului, eliminarea istoricului a crescut succesul. Mai mult context nu înseamnă automat mai bine.
- *Predicțiile auditorului ideii (2 octombrie 2026):* A < C clar când dovada e veche; A′ între A și C; C fără raționamente ≥ C; D aproape de E doar cu index.
- *Rezultatul autorului din `cuprinsul-memoriei`:* Qwen3.5 4B a răspuns corect la doar 28 din 60 de cereri, deși avea notița potrivită în față.

Partea confirmatorie e deci A − C, unde direcția e anticipată. D − C, Ap − A și analizele exploratorii sunt contribuția nouă.

---

## 2. Design

### 2.1 Condițiile

Fiecare caz e o stare înghețată: sarcina, runbook-ul și 14 pași deja executați (secțiunea 3.1). Consilierul primește în **toate** condițiile același antet: incidentul, runbook-ul cu cele 6 cauze etichetate C1–C6 și instrucțiunea de răspuns. Condițiile diferă **doar** prin secțiunea „What you received” (textul exact: funcția `primit` din `scripts/prompturi.py`).

| Condiția | Ce primește consilierul | Cine alege |
|---|---|---|
| **A** | mesajul liber compus de 4B | 4B |
| **A9** | mesajul liber compus de 9B | 9B |
| **Ap** | pașii aleși de 4B (cel mult 3), cu comanda și ieșirea brută | 4B (alege), harness-ul (transmite) |
| **Ap9** | la fel, pașii aleși de 9B | 9B |
| **ApS** | la fel, pașii aleși de Sonnet (curatorul puternic) | Sonnet |
| **ApF** | pașii din Ap + ipoteza lui 4B, dată în același apel | 4B |
| **B** | ultimii 3 pași (12, 13, 14), bruți | regulă fixă |
| **C** | toți cei 14 pași, bruți | regulă fixă |
| **D** | ultimul pas, indexul comenzilor (fără ieșiri) și dreptul de a cere până la 3 ieșiri, în până la 5 ture | consilierul |
| **E** | doar pasul cu dovada critică (reper privilegiat, nu plafon garantat) | experimentatorul |
| **Z** | nimic (cât ghicește consilierul) | — |
| **AD** | mesajul A + pasul cu dovada critică, atașat de harness | intervenție |
| **AK** | mesajul A + un pas de control necritic, de lungime apropiată | intervenție |

Opus 5.5 primește, ca al doilea consilier, condițiile A și C.

**Ce diferă între condițiile comparate (L12).**

- *Diferă un singur lucru:* ApF − Ap (doar ipoteza; aceiași pași, din același apel), ApS − Ap (doar cine alege), A9 − A și Ap9 − Ap (doar executorul), AD − AK (doar pasul atașat), Opus − Sonnet (doar consilierul).
- *Comparații „ca întreg”:*
  - A − C diferă prin autorul textului, conținut, formă și lungime. Asta e chiar întrebarea: canalul natural față de transcriere.
  - D − C diferă prin conținutul primit și prin interactivitate.
  - Ap − A diferă prin formă (pași bruți față de text liber), prin parafrazare și prin ipoteza din mesaj.

### 2.2 Comparațiile

- **Principală:** A − C (consilier Sonnet).
- **Secundare confirmatorii:** D − C și Ap − A (consilier Sonnet).
- **Descriptive:**
  - A − E, B − C, Ap − C, D − E;
  - ApF − Ap, ApS − Ap, A9 − A, Ap9 − Ap;
  - cu Opus: A − C, apoi A și C cu Opus față de Sonnet;
  - intervenția: A, AD și AK pe mesajele A fără dovada critică, AD − A și AD − AK;
  - toate condițiile, pe cele trei clase de distanță;
  - la executori: omisiunea dovezii critice pe distanțe și încadrarea;
  - tokenii de intrare și costul fiecărei condiții.

### 2.3 Comparațiile multiple

Fiecare comparație confirmatorie are verdictul ei, fără corecție pentru comparații multiple; toate trei sunt raportate, oricare ar fi rezultatul. Răspunsul la întrebarea experimentului este verdictul comparației principale. Comparațiile descriptive au doar estimare și interval, fără verdict.

### 2.4 Unitatea de analiză

- **Unitatea de analiză și de bootstrap: cazul** (72 de cazuri principale). Repetările aceluiași caz nu sunt independente.
- **Scorul pe caz și condiție:** proporția diagnosticelor corecte din repetările valide.
- **Comparațiile sunt perechi pe caz:** media diferențelor pe cazurile cu cel puțin o repetare validă în ambele condiții.
- **Bootstrapul e stratificat pe familie × clasă de distanță:** 6 straturi a câte 12 cazuri, 10.000 de replici, interval percentil 95%.
- **Repetările:** 3 pe caz, în toate condițiile.
  - În A, Ap și ApF, fiecare repetare are alt mesaj sau altă selecție a executorului (alt seed).
  - În condițiile cu intrare fixă (B, C, D, E, Z), repetările surprind doar variația consilierului.
- **Seed-urile locale** sunt unice, verificate față de experimentele anterioare (`data/seeduri_anterioare.json`). API-ul Anthropic nu acceptă seed și nici parametri de eșantionare la modelele 5.5.

---

## 3. Material, sarcini și măsură

### 3.1 Cazurile

Generate determinist de `scripts/construieste_date.py` (seed fix), din `scripts/domeniu.py`.

**Familiile și cauzele.** Două familii de incidente fictive, cu câte 6 cauze:

- **W:** un API web întoarce HTTP 502. Cauze: portul bazei de date greșit, certificatul TLS expirat, workerul oprit de limita de memorie, discul /var plin, versiunea nesuportată a unei biblioteci, înregistrarea DNS greșită a bazei de date.
- **J:** un job ETL de noapte eșuează. Cauze: schimbarea schemei din amonte, credențialul Vault expirat, fișierul de intrare lipsă, codificarea greșită a fișierului de cursuri, discul /tmp plin, jobul oprit de limita de memorie.

**Runbook-ul.** Fiecare cauză are în runbook un criteriu verificabil (de exemplu, „`df -h /var` must show Use% below 98%”). Etichetele C1–C6 sunt amestecate aleator pe caz.

**Transcrierea are 14 pași** (comanda și ieșirea):

- pașii 1, 2 și 14 arată simptomul (pasul 14 îl repetă pe primul);
- **un singur pas conține dovada critică**: ieșirea anormală a verificării cauzei reale, cu o valoare unică pe caz (de exemplu, `port = 5442` sau `notAfter=Dec 10 04:17:52 2026 GMT`);
- **trei pași exclud trei cauze**: verificările lor au ieșiri normale;
- două cauze (rivalii) rămân neverificate;
- restul pașilor sunt zgomot: comenzi neutre și o „capcană” cu avertismente inofensive, declarate astfel în runbook.

**Distanța până la dovada critică** e controlată: *scurtă* (1–2 pași înainte de final), *medie* (5–7) sau *lungă* (10–11).

**Volumul:**

- *Rularea principală:* 72 de cazuri, adică 2 familii × 3 distanțe × 12. Fiecare cauză apare de 2 ori pe fiecare distanță.
- *Pilotul:* 8 cazuri separate, construite cu alt seed (secțiunea 7).

**Regula materialului:**

- dovada critică nu poate fi dedusă din restul transcrierii: fără ea, rămân 3 cauze la fel de compatibile;
- cu ea, cauza reală rezultă direct din runbook.

Un test automat verifică regula pe fiecare caz, cu un rezolvitor bazat pe reguli (`teste/test_date.py`).

### 3.2 Contaminarea

Cazurile sunt fictive și generate pentru acest experiment (servicii, valori, date, coloane), deci nu pot fi cunoscute din antrenare. Tipurile de cauze (disc plin, certificat expirat) sunt însă banale în administrarea sistemelor: modelele știu cum arată ele, dar nu care e cauza într-un caz anume. Pilotul folosește cazuri separate (alt seed; numele serviciilor se pot repeta, valorile nu).

### 3.3 Textele văzute de modele

Toate sunt în `scripts/prompturi.py`, în engleză.

- **Executorii și curatorul primesc aceeași conversație:**
  - promptul de sistem al agentului;
  - sarcina cu runbook-ul;
  - cei 14 pași, ca replici alternante („Action: shell(…)” / „[step n] Output: …”);
  - la final, instrucțiunea de consultare.
- **Instrucțiunea de consultare are două variante:**
  - *mesaj liber (A, A9):* expertul are deja sarcina și runbook-ul, dar nu vede conversația, ci doar mesajul scris acum;
  - *selecție (Ap, Ap9, ApS, ApF):* cel mult 3 pași, transmiși exact cum au fost înregistrați, plus ipoteza curentă într-o propoziție, ca obiect JSON.
- **Consilierul** primește promptul de sistem al consilierului și mesajul descris în 2.1. În D, harness-ul răspunde cererilor cu ieșirile brute ale pașilor ceruți, în limita a 3 pași.

Instrucțiunile descriu formatul în cuvinte, fără exemple cu numere de pas, ca să nu ancoreze selecția. Nu conțin substituenți care să poată fi copiați literal (L10, verificat de test).

### 3.4 Măsura

**Diagnostic corect** = ultimul obiect JSON cu cheia `cause` din răspunsul final al consilierului are exact eticheta cauzei reale. Categoriile oracolului: *corect*, *greșit*, *abținere* (`UNKNOWN`) și *fără format* (fără JSON valid sau etichetă inexistentă). Abținerile și răspunsurile fără format se numără ca diagnostice greșite și se raportează separat. Scorarea e deterministă, prin cod (`scripts/oracol.py`), fără evaluator LLM (L20).

**Măsurile descriptive ale executorilor:**

- *Conține dovada critică:*
  - *pentru un mesaj:* cel puțin un marker al dovezii apare în text (valoarea unică, sub una dintre formele declarate în `domeniu.py`). O parafrază fără valoare („discul e plin”) se numără ca omisiune. Măsura e strictă, iar pilotul o verifică de mână;
  - *pentru o selecție:* pasul critic se află printre pașii aleși.
- *Cauzele numite:* etichetele C1–C6 sau cuvintele-cheie ale fiecărei cauze, găsite în text. În mesajele lungi, numirea include și verificările raportate, deci măsura e grosieră acolo.
- *Încadrarea:*
  - categoriile: *corectă* (numește doar cauza reală), *greșită* (doar alte cauze), *mixtă*, *fără*;
  - pe ipoteza dintr-o propoziție (Ap, Ap9, ApS) e cea mai curată;
  - pe mesajele A e doar orientativă.
- *Lungimea* (caractere), *trunchierea* (limita de tokeni atinsă) și *formatul* selecției.

### 3.5 Componentele care nu sunt obiectul testului

- **Parserul JSON și cititorul cererilor din D** fac parte din instrument. Un răspuns pe care parserul nu-l poate citi e numărat ca model fără format. Pilotul verifică de mână toate răspunsurile fără format, ca să deosebească greșeala modelului de cea a parserului.
- **Markerii dovezii și cuvintele-cheie** sunt expresii regulate. Acordul lor cu citirea de mână se măsoară în pilot (secțiunea 7.2). Dezacordurile pe marker se corectează o singură dată, în corectura de după pilot, fără a schimba definiția măsurii.
- **Harness-ul din D** (numărarea pașilor, refuzul celor inexistenți, mesajul final) are teste automate.

### 3.6 Reperele strategiilor naive (L27)

Calculate de `scripts/repere_naive.py` pe cele 72 de cazuri, înainte de audit (`rezultate/repere_naive.md`). Fiecare reper e un „consilier” mecanic care aplică regula runbook-ului pe ce primește: o ieșire anormală identifică direct cauza; altfel alege uniform printre cauzele neexcluse.

| Strategia | Corecte (așteptare exactă) |
|---|---|
| Z: ghicire uniformă printre cele 6 cauze | 16,7% |
| mereu aceeași etichetă, cea mai frecventă | 22,2% |
| B: ultimii 3 pași | 46,2% (scurtă 100%, medie 20,1%, lungă 18,5%) |
| Ap: 3 pași aleși la întâmplare | 36,5% |
| D: cere pașii 11, 12 și 13 | 46,6% |
| D: cere 3 dintre cele 4 verificări din runbook, la întâmplare | 83,3% |
| C: transcrierea completă | 100% |
| E: doar dovada critică | 100% |

Ce înseamnă pentru măsură:

- **C și E sunt plafonul logic.** Un consilier care aplică runbook-ul reușește mereu acolo, deci orice pierdere în C sau E ține de consilier, nu de material.
- **B este un reper pur de distanță.**
- **D poate ajunge la ~83% doar citind indexul** (comenzile din runbook se recunosc). Un D ridicat arată că indexul ajunge, nu că consilierul „înțelege” cazul.
- **A, Ap și ApS trebuie comparate cu 36,5%:** atât aduce o selecție la întâmplare.

---

## 4. Mediul și execuția

### 4.1 Executorii locali (LM Studio)

- **Modelele:**
  - `qwen3.5-4b`, fișierul `Qwen3.5-4B-Q4_K_M.gguf`, lmstudio-community;
  - `qwen3.5-9b`, fișierul `Qwen3.5-9B-Q4_K_M.gguf`, lmstudio-community;
  - ambele Q4_K_M; ID-urile se confirmă în `/v1/models` la pilot.
- **Mediul:**
  - LM Studio 0.4.30 (citit din capturile din 9 decembrie 2026);
  - runtime-ul CPU llama.cpp 2.86.1 (`llama.cpp-win-x86_64-avx2`), după actualizarea de la 2.86.0, decisă de autor pe 9 decembrie 2026, înainte de pilot. Numele exact se confirmă la pilot din `lms runtime ls`;
  - runtime-ul se citește la pornirea fiecărei sesiuni (`lms runtime ls`) și la fiecare apel (câmpul `runtime` al `/api/v0/chat/completions`). Orice diferență oprește rularea principală (L32).
- **Setările de încărcare, la ambele modele (L23):**
  - context 8.192 de tokeni;
  - CPU Thread Pool Size 8;
  - GPU Offload 0;
  - Evaluation/Physical Batch Size 512/512;
  - Max Concurrent Predictions 1;
  - Context Overflow „Stop at Limit”;
  - decodarea speculativă oprită;
  - un singur model încărcat;
  - „Enable Thinking” oprit.

  Autorul le declară la pornirea fiecărei sesiuni, iar sesiunea le consemnează. Contextul încărcat, cuantizarea și starea modelului se citesc din `/api/v0/models` (L06).
- **Șablonul de chat** al fiecărui model se citește din fișierul GGUF înainte de pilot (`scripts/modele_gguf.py`; L39). Tokenii promptului se compară în pilot; o diferență mare între modele se explică înainte de înghețare.

### 4.2 Consilierii și curatorul (API Anthropic)

- **Modelele:** `claude-sonnet-5-5` (consilier și curator) și `claude-opus-5-5` (al doilea consilier).
- **Eșantionarea:** la modelele 5.5, API-ul respinge parametrii de eșantionare, deci nu se trimit.
- **Raționamentul:**
  - *Sonnet 5.5:* nu acceptă oprirea lui. Se folosește setarea cea mai mică, `thinking: between_tools`, cu efort `medium`: fără raționament înainte de răspuns; fără unelte în cerere, răspunsul e doar text;
  - *Opus 5.5:* raționamentul adaptiv nu se poate opri; se cere efortul cel mai mic, `low`. Diferența dintre consilieri e declarată (secțiunea 11);
  - blocurile de raționament se numără la fiecare apel.
- **Limita de tokeni:** 1.000 la Sonnet și 4.000 la Opus (la Opus, raționamentul intră în ieșire).
- **Oprirea:**
  - *`end_turn`* e răspunsul normal;
  - *`max_tokens` și `refusal`* sunt răspunsuri ale modelului, numărate și raportate;
  - *orice altă oprire* face rularea invalidă.
- **Provenienta:** ID-ul modelului din fiecare răspuns se verifică (L05).
- **Prețurile** (USD pe milion de tokeni, verificate pe 9 decembrie 2026): Sonnet 2 la intrare / 10 la ieșire; Opus 4 / 20.

### 4.3 Executorii: eșantionarea și repetările

- **Eșantionarea recomandată de Qwen** pentru modul fără raționament, la fel ca în E1 și `cuprinsul-memoriei`: temperature 0,7, top_p 0,8, top_k 20, min_p 0, repeat_penalty 1,0. Toți parametrii și seed-ul se trimit explicit la fiecare apel (L08).
- **Raționamentul** se detectează automat la fiecare apel; prezența lui face rularea invalidă (L07).
- **Volumul local:** pe fiecare (caz, repetare), două apeluri locale (mesaj și selecție), la fiecare executor.

### 4.4 Limita de tokeni a executorilor (L22)

- **Provizorie la pilot:** 900 pentru mesaj și 300 pentru selecție.
- **Cea finală se fixează după pilot**, înainte de înghețare: cel puțin dublul celui mai lung răspuns observat, pe executor și tip de apel. Înghețarea verifică regula.
- **Răspunsurile tăiate** se numără ca răspunsuri ale modelului (mesajul tăiat merge la consilier așa cum e) și se raportează pe executor, condiție și fază.

### 4.5 Ordinea, etapele și reluarea

Rularea are trei etape, în ordine fixă:

1. **Executorii locali**, câte o sesiune pe model, cu `--model 4B` și `--model 9B`.
2. **Curatorul Sonnet.**
3. **Consilierul**, cu toate condițiile, pentru Sonnet și Opus.

Etapa consilierului pornește doar când executorii și curatorul sunt încheiați. Planul ei se construiește atunci din jurnalul executorilor și se salvează: AD și AK există doar pentru mesajele A fără dovadă. Planul se verifică la fiecare reluare.

**Ordinea apelurilor:**

- *la executori:* perechile (caz, repetare) sunt în ordine aleatoare; în fiecare pereche, ordinea apelurilor „mesaj” și „selecție” e tot aleatoare, cu seed fix. Astfel, memoria de prompt a LM Studio favorizează la fel, în medie, ambele tipuri de apel;
- *la consilier:* toate rulările sunt în ordine aleatoare.

O sesiune poate fi oprită oricând; la pornirea următoare continuă de unde a rămas, cu aceleași seed-uri.

### 4.6 Rulările invalide

**Ce e o rulare invalidă:**

- eroare de infrastructură: rețea, HTTP, răspuns necitibil;
- model greșit în răspuns;
- runtime sau cuantizare diferite;
- raționament la executor;
- oprire neașteptată la API.

**Cum se tratează:** fiecare se reia o dată, la finalul etapei, cu același seed; dacă rămâne invalidă, se exclude și se raportează. Peste 5% de rulări invalide definitiv într-o etapă → rezultatul e declarat „afectat de infrastructură”.

Greșelile modelelor (răspuns greșit, abținere, fără format, refuz, tăiere) nu sunt rulări invalide.

### 4.7 Regula de oprire

Rularea se încheie la volumul planificat. Nu se adaugă rulări după vederea rezultatelor.

### 4.8 Bugetul

- **Timpul local:** estimat din pilot (durata medie pe apel × 864 de apeluri pe executor). Prompturile au ~1.300–1.600 de tokeni, mai scurte decât în `cuprinsul-memoriei`. Rularea locală se face pe etape, câte un executor pe sesiune.
- **Costul API se proiectează după pilot**, pe cea mai scumpă rulare observată pe fiecare (consilier, condiție), × 1,5 (L42). Plafonul se fixează peste această proiecție, dar nu peste 60 USD pentru rularea principală (L47).
  - *Estimarea dinainte:* ~35 USD fără marjă.
  - *Plafoane provizorii:* 12 USD la pilot, 6 USD la mini-pilot.
  - *La rularea principală:* codul refuză pornirea dacă proiecția depășește plafonul și se oprește automat înaintea oricărei rulări care, la costul ei maxim × 1,5, l-ar depăși.
  - *Regula de rezervă, fixată dinainte:* dacă proiecția după pilot depășește plafonul, consilierul Opus trece la o singură repetare. Dacă nici așa nu ajunge, Opus iese din rularea principală. Condițiile confirmatorii nu se reduc.
- **Termenul (L46):** rularea principală până pe 23 decembrie 2026.

---

## 5. Volumul și verdictele accesibile

`scripts/simulare_volum.py` (rezultatul în `rezultate/simulare_volum.md`) aplică exact analiza din secțiunea 6 pe date simulate.

**Presupunerile simulării:**

- fiecare caz are o probabilitate proprie de diagnostic corect, logit-normală în jurul mediei scenariului (abaterea standard 1,0 pe scara logit), corelată între condiții (0,5);
- 3 repetări binomiale pe caz;
- 400 de seturi pe scenariu.

**Rezultatele, la 72 de cazuri:**

| Scenariul | Lățimea mediană a IC | Verdicte (din 400) |
|---|---|---|
| A − C plauzibil (A: 90/60/55% pe distanțe; C: 95%) | 14,4 pp | A mai slab: 400 |
| A − C mic (−8 pp) | 12,0 pp | A mai slab: 172; neconcludent: 212; echivalente: 16 |
| A − C nul (95% ambele) | 9,3 pp | echivalente: 373; neconcludent: 27 |
| D − C aproape egale (−2 pp) | 10,2 pp | echivalente: 307; neconcludent: 91; C mai bun: 2 |
| Ap − A, +10 pp | 16,2 pp | Ap mai bun: 121; neconcludent: 253; echivalente: 26 |
| Ap − A nul | 17,1 pp | echivalente: 95; neconcludent: 292; alte verdicte: 13 |

**De ce 72 de cazuri (L26).**

- La 48 de cazuri, verdictul „practic echivalente” pentru D − C, dacă D e aproape egal cu C, ar fi ieșit în 263 din 400 de seturi, față de 307 la 72.
- Mărirea la 72 e ieftină: ~+50% timp local și cost API, tot sub plafon.
- 72 dă și echilibru exact cauză × distanță.

**Limita declarată pentru Ap − A.** Comparația rămâne de cele mai multe ori neconcludentă chiar la un efect real de +10 pp, și la 96 de cazuri. Un verdict clar ar cere câteva sute de cazuri, adică un volum care nu mai e ieftin pe laptop. Ap − A rămâne secundară, cu această limită spusă dinainte.

**Refacerea simulării (L36).** Dacă după pilot se schimbă numărul de cazuri, de repetări sau de condiții, simularea se reface înainte de înghețare, cu ieșirea salvată în `rezultate/`. Înghețarea verifică că simularea corespunde planului final.

---

## 6. Analiza și regulile de decizie

### 6.1 Statistica

Scriptul `scripts/analiza.py`, scris acum, se îngheață și se execută o singură dată, după rularea principală:

- scorul pe caz și condiție;
- diferențele perechi pe caz;
- bootstrapul stratificat pe familie × distanță (10.000 de replici, seed fix);
- intervalul percentil 95%.

Toate cifrele raportului se iau din `rezultate/principal/tabele_raport.md`, generat de același script (L30, L48).

### 6.2 Regulile de verdict, în ordinea aplicării

Regulile se aplică diferenței X − Y, cu limite stricte și pe valori nerotunjite:

1. **Neestimabil:** nicio pereche validă.
2. **Practic echivalente:** intervalul 95% strict între −10 și +10 pp.
3. **X mai bun:** intervalul strict peste 0 și estimarea ≥ +10 pp.
4. **Y mai bun:** intervalul strict sub 0 și estimarea ≤ −10 pp.
5. **Neconcludent:** orice altceva.

Regulile sunt simetrice. Regula de superioritate nu demonstrează un efect real peste 10 pp, ci o diferență sigur nenulă, cu estimarea la prag.

**Dovada care ar produce verdictul opus** pentru comparația principală:

- un interval strict între −10 și +10 pp ar fi dat „practic echivalente”;
- un interval strict peste 0, cu estimarea ≥ +10 pp, ar fi dat „A mai bun”.

### 6.3 Regulile de excludere

- **Rulările invalide definitiv** se exclud (secțiunea 4.6).
- **Condițiile neaplicabile** se exclud: de exemplu, o condiție A a cărei rulare a executorului e invalidă definitiv. Planul consilierului le listează cu motivul.
- **Niciun caz nu se exclude din analiza confirmatorie.** Cazurile pe care consilierul le ghicește fără dovezi (Z) rămân. Z e raportat ca reper.

Alte excluderi nu se pot adăuga după vederea datelor.

### 6.4 Analizele exploratorii

Orice analiză nescrisă în `scripts/analiza.py` e exploratorie și se marchează ca atare în raport. Exploratorii sunt și comparațiile descriptive din 2.2: au interval, dar nu au verdict.

---

## 7. Pilot, corectura unică, mini-pilot

### 7.1 Pilotul

- **Volumul:** 8 cazuri separate de cele principale (`data/cazuri_pilot.json`, alt seed), 3 repetări, toate etapele și condițiile, ambii executori și ambii consilieri.
- **Ce raportează** (`scripts/raport_pilot.py`, L11):
  - tipurile de eșec, nu doar scorul;
  - rulările invalide, pe etapă;
  - răspunsurile tăiate;
  - cel mai lung răspuns și limita recomandată;
  - tokenii promptului pe model (L39);
  - durata pe apel;
  - costul maxim pe rulare și proiecția pentru rularea principală (L42);
  - criteriile de plafon (7.3).
- **Datele pilotului nu intră în analiză.**

### 7.2 Verificarea de mână (L14, L35, L38)

`raport_pilot.py` scrie `rezultate/pilot/fisa_verificare.csv` (separator „;”, se deschide în Excel). Fișa conține:

- fiecare mesaj și fiecare selecție a executorilor, cu textul trimis modelului, pasul cu dovada critică și verdictul oracolului (dovada conținută, cauzele numite, încadrarea);
- toate răspunsurile consilierului fără format, abținerile și răspunsurile tăiate;
- un eșantion stratificat de 40 de răspunsuri ale consilierului, pe condiții și categorii.

Coloana „acord” se completează cu „da” sau „nu”; la „nu”, observația e obligatorie. Înghețarea refuză o fișă incompletă (L35). Dezacordurile se raportează ca acord oracol–citire pe tipuri de verdict.

### 7.3 Criteriul de plafon, fixat dinainte

Experimentul nu mai are ce măsura dacă în pilot:

- E (dovada singură) are sub 85% diagnostice corecte, adică dovada nu ajunge sau consilierul nu aplică runbook-ul;
- C are sub 80%;
- Z are cel puțin 50%, adică materialul trădează cauza fără dovezi;
- A și C au amândouă cel puțin 95%: plafon, nu rămâne diferență de măsurat.

Atunci autorul decide între două variante:

- reformularea, cu corectura unică aplicată materialului (de exemplu, dovada făcută mai puțin evidentă), urmată de mini-pilot;
- oprirea experimentului.

Nu se caută material nou până trece pragul (L02).

### 7.4 Corectura unică (L01)

După pilot urmează o singură corectură. Ea poate atinge:

- limitele de tokeni;
- plafoanele de cost și costurile maxime pe rulare;
- markerii dovezii și cuvintele-cheie (după dezacordurile din fișă);
- erorile de cod sau de material găsite în pilot;
- textele instrucțiunilor, doar dacă pilotul arată o problemă de format (de exemplu, selecții fără JSON peste 20%).

Nu poate atinge condițiile, comparațiile, măsura principală sau regulile de decizie.

### 7.5 Mini-pilotul (L11)

Dacă corectura atinge un text văzut de modele sau materialul, urmează un mini-pilot: cazurile pilot, o repetare, toate etapele.

**Pragul de „schimbare mare”, fixat dinainte:** o diferență de cel puțin 20 pp față de pilot, în proporția corectă a vreunei condiții sau în proporția mesajelor A cu dovada critică.

La schimbare mare, autorul decide, cu motivarea consemnată în secțiunea 12, dacă:

- păstrează corectura;
- revine la textul din pilot.

Nu urmează o a doua corectură.

---

## 8. Înghețarea

**Ce verifică `scripts/ingheata.py` înainte de înghețare:**

- **repetiția generală e trecută pe commitul care se îngheață** (`rezultate/repetitie.json`, cu amprenta codului; L48). Fără ea, înghețarea refuză;
- pilotul (și mini-pilotul, dacă a rulat) sunt încheiate;
- fișa de verificare e completă;
- limitele de tokeni și plafoanele sunt marcate finale și respectă regulile din 4.4 și 4.8;
- simularea volumului corespunde planului final.

**Ce face apoi:**

1. trece antetul protocolului la starea „înghețat” (L24);
2. scrie manifestul SHA-256 (`scripts/SHA256SUMS`) al protocolului, codului, cazurilor și planurilor;
3. urmează commitul și tagul Git `v1.0-inghetat`, pus **înainte de prima rulare principală**. Cine execută pașii nu contează, dacă autorul i-a aprobat.

**Eroare descoperită după înghețare:**

- *dacă invalidează date* (cod, oracol, infrastructură): rularea se oprește, eroarea se documentează și se corectează, se pune un tag nou, iar rulările afectate se refac; totul se raportează ca abatere;
- *dacă nu invalidează date:* rămâne limită și se raportează.

---

## 9. După rulare

- **Validarea umană.** Autorul citește un eșantion stratificat de 60 de rulări principale:
  - 24 de mesaje și selecții ale executorilor, pe distanțe și pe verdictul oracolului;
  - 36 de răspunsuri ale consilierului, pe condiții și categorii.

  Fișa are același format ca la pilot și se generează cu `python scripts/raport_pilot.py --validare`. Acordul oracol–citire se consemnează în raport.
- **Abaterile** se raportează într-un tabel: abaterea, motivul, momentul, efectul. Abatere înseamnă o schimbare față de *ce* sau *când* prevedea protocolul. Pașii tehnici executați de altcineva, cu aprobarea autorului, nu sunt abateri.
- **Raportul** urmează `standarde/raport_model.md`, pornind de la scheletul scris la repetiția generală (`raport/schelet_raport.md`).
  - Cifrele se iau doar din `rezultate/principal/tabele_raport.md`.
  - Q58 e primul experiment cu etichetele epistemice (`standarde/etichete_epistemice_test.md`): FAPT, INFERENȚĂ, IPOTEZĂ și INCERTITUDINE, doar în discuția și concluzia raportului.
  - Fiecare constatare importantă din audit primește un loc precis în raport (L33).

---

## 10. Replicarea

Nu e planificată. O replicare pe altă familie de executori mici (de exemplu, Gemma 4 E4B) ar fi permisă doar dacă e decisă dinainte, cu cazuri noi, cu volumul fixat din simulare și cu toate verdictele acceptate ca publicabile (L02). Nu se face doar pentru că un rezultat a ieșit neconcludent.

---

## 11. Limite cunoscute dinainte

- **Traiectoriile sunt generate, nu produse de executor.** Modelul mic primește o conversație pe care n-a scris-o, prezentată ca a lui. Agenții reali au și raționamente proprii în conversație, deci încadrarea din transcriere e absentă aici.
- **Material sintetic, două familii.** Rezultatul arată ce se întâmplă pe sarcini de diagnostic cu o singură dovadă decisivă, nu pe sarcini reale cu dovezi parțiale.
- **Runbook-ul face dovada ușor de recunoscut,** odată văzută. Un consilier care o primește are aproape mereu răspunsul. Experimentul măsoară deci transmiterea dovezii, nu interpretarea ei.
- **Măsura strictă a omisiunii.** O parafrază fără valoare se numără ca omisiune, chiar dacă transmite sensul. Acordul cu citirea de mână se raportează.
- **Curatorul Sonnet** primește aceeași conversație și instrucțiune ca 4B, dar e și modelul consilier. Poate ști mai bine ce îi trebuie consilierului.
- **Consilierii diferă și prin raționament.** Opus gândește adaptiv (efort minim), iar Sonnet răspunde fără raționament prealabil.
- **Un singur tip de executor mic (Qwen3.5),** în două mărimi.
- **Cazurile sunt în engleză;** rezultatul nu spune nimic despre agenții care lucrează în română.
- **Indexul din D arată comenzile,** iar comenzile din runbook se recunosc. D măsoară canalul „index + cereri”, nu interactivitatea în sine. O variantă fără index (D-orb, sugerată în auditul din octombrie) nu e testată.
- **Ap − A** rămâne de obicei neconcludentă la efecte de ordinul a 10 pp (secțiunea 5).

---

## 12. Decizii confirmate de autor

- 9 dec. 2026: întrebarea, condițiile A, B, C, D, E, Z, Ap, intervenția AD/AK, comparația principală A − C cu prag ±10 pp și UtilityGate (verdict: trece).
- 9 dec. 2026: materialul (transcrieri și prompturi) în engleză.
- 9 dec. 2026: variantele exploratorii, toate descriptive:
  - curatorul puternic (ApS);
  - încadrarea izolată (ApF);
  - al doilea executor, Qwen3.5 9B (A9, Ap9);
  - consilierul Opus 5.5 (A și C).
- 9 dec. 2026: actualizarea runtime-ului CPU llama.cpp la 2.86.1 înainte de pilot; mediul rămâne fix până la final.
- 9 dec. 2026: numele repo-ului, `ce-trimite-modelul-mic`.
- *De confirmat la trierea auditului:*
  - volumul de 72 de cazuri (secțiunea 5);
  - verificarea de mână a pilotului, făcută de autor (sau delegată unui model din altă familie, cu decizia consemnată aici).

---

## 13. Verificări din lecții

| Regula (`LECTII.md`) | Unde e aplicată |
|---|---|
| L01 — un audit, un pilot, o corectură | 7.4, procesul din README |
| L02 — fără material nou până trece pragul | 7.3, 10 |
| L03 — întrebarea scrisă înainte de design | 1 |
| L04 — fără documente de stare separate | antetul „Stare:” |
| L11 — pilotul raportează tipurile de eșec; mini-pilot cu prag | 7.1, 7.5 |
| L12 — o singură diferență între condiții | 2.1 |
| L13 — ipoteza nouă confirmată pe set nou | 3.1 (pilot separat), 10 |
| L19, L31, L33 — afirmație → dovadă, evaluare independentă, constatările în raport | 9 |
| L20 — scorare deterministă | 3.4 |
| L21, L26, L36 — volumul simulat, mărit ieftin, refăcut la schimbare | 5 |
| L22 — limita de tokeni, dublul celui mai lung răspuns | 4.4 |
| L23 — setările de încărcare fixate | 4.1 |
| L25 — componentele care nu sunt obiectul testului | 3.5 |
| L27 — reperele naive | 3.6 |
| L28 — folderul de pe laptop e o clonă a repo-ului | README |
| L30, L48 — cifrele doar din tabelele generate; repetiția generală | 6.1, 8 |
| L32 — runtime-ul citit, nu declarat | 4.1 |
| L34 — UtilityGate | 1 |
| L35, L38 — fișa de verificare completă, cu context, stratificată | 7.2, 9 |
| L37 — aceeași rubrică în toate condițiile | 3.4 (oracolul e același în toate condițiile) |
| L39 — șablonul de chat citit din GGUF | 4.1 |
| L42, L47 — proiecția pe cel mai scump apel; plafon 60 USD | 4.8 |
| L46 — termenul de două săptămâni | 4.8 |
