# Protocol — Ce trimite modelul mic consilierului? (Q58)

**Stare:** înghețat, tag `v1.1-inghetat` (manifestul în `scripts/SHA256SUMS`; prima înghețare: `v1.0-inghetat`, vezi abaterea din 8).

Experimentul Q58 din `triere-cercetare`, pornit de la ideea autorului „Weak-Executor Consultation Blind Spot” (v0.1, 2 octombrie 2026, cu două audituri). Protocolul urmează `standarde/protocol_model.md`. Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste automate (`teste/`), deci nu se repetă aici. Până la înghețare, acest document este un proiect de preînregistrare.

---

## 1. Întrebarea

**Întrebarea, într-o propoziție.** Când un agent local mic (Qwen3.5 4B), oprit într-o stare înghețată, consultă un model mare (Claude Sonnet 5.5), cât de des pune consilierul diagnosticul corect dacă primește mesajul compus de modelul mic, față de cazul în care primește automat toată transcrierea?

Experimentul măsoară **diagnosticul consilierului** (cauza pe care o numește), ca aproximare a calității sfatului, nu executarea lui de către agent. Un diagnostic corect nu garantează un sfat corect; compatibilitatea sfatului cu diagnosticul se citește doar descriptiv, în fișele oarbe (7.2, 9).

**Ipotezele.**

- *Principală (confirmatorie):* diferența A − C (mesajul compus de 4B − transcrierea completă), la proporția diagnosticelor corecte.
- *Secundare (confirmatorii, nominale: fiecare cu verdictul ei, fără corecție pentru comparații multiple; 2.3):*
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

**Ce decizie practică s-ar schimba.** Cine leagă un agent local de un consilier din cloud alege ce îi trimite: tot contextul (cost mai mare, mai multe date locale expuse) sau doar ce alege modelul mic. De exemplu, unealta de consiliere a Anthropic trimite toată conversația, iar Pydantic AI lasă executorul să compună mesajul (după documentația lor din decembrie 2026).

- A mai slab → transcrierea completă; sau D, dacă D ≈ C cu mai puțini tokeni; sau indicarea pașilor prin număr (Ap), dacă Ap > A.
- A ≈ C → mesajul compus de modelul mic, de obicei mai ieftin și cu mai puține date locale trimise.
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

Fiecare caz e o stare înghețată: sarcina, runbook-ul și 14 pași deja executați (secțiunea 3.1). Consilierul primește în **toate** condițiile același antet: incidentul, runbook-ul cu cele 6 cauze etichetate C1–C6 și instrucțiunea de răspuns. Condițiile diferă prin secțiunea „What you received” (textul exact: funcția `primit` din `scripts/prompturi.py`); D are în plus secțiunea „Requests”, cu regula cererilor.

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

- **W:** un API web întoarce HTTP 502. Cauze: portul bazei de date greșit, certificatul de client al bazei de date expirat, workerul oprit de limita de memorie, discul /var plin, versiunea nesuportată a unei biblioteci, înregistrarea DNS greșită a bazei de date.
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
- *Pilotul:* 12 cazuri separate, construite cu alt seed, câte unul pentru fiecare dintre cele 12 cauze (secțiunea 7).

**Regula materialului:**

- dovada critică nu poate fi dedusă din restul transcrierii: fără ea, rămân 3 cauze la fel de compatibile;
- cu ea, cauza reală rezultă direct din runbook.

Un test automat verifică regula pe fiecare caz (`teste/test_date.py`), cu un verificator independent de cheia generatorului (`scripts/verificator_text.py`): citește doar comenzile și ieșirile vizibile, aplică criteriile runbook-ului și deduce cauzele compatibile, apoi rezultatul se compară cu cheia. Testul include contraexemple: o dovadă critică înlocuită cu o ieșire normală (rămân cauzele rivale) și o a doua anomalie (două cauze compatibile). Regula e o proprietate a materialului, verificată mecanic; nu arată că un model o aplică.

### 3.2 Contaminarea

Cazurile sunt fictive și generate pentru acest experiment (servicii, valori, date, coloane), deci e foarte puțin probabil să fi apărut în datele de antrenare. Tipurile de cauze (disc plin, certificat expirat) sunt însă banale în administrarea sistemelor: modelele știu cum arată ele, dar nu care e cauza într-un caz anume. Pilotul folosește cazuri separate (alt seed; numele serviciilor se pot repeta, valorile nu).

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

**Diagnostic corect** = ultimul obiect JSON cu cheia `cause` din răspunsul final al consilierului (în ordinea pozițiilor din text, inclusiv obiectele repetate și cele din blocuri Markdown) are exact eticheta cauzei reale, scrisă exact (`C1`–`C6`, majusculă, fără spații). Categoriile oracolului: *corect*, *greșit*, *abținere* (`UNKNOWN`) și *fără format* (fără JSON valid sau etichetă scrisă altfel). Respectarea schemei (exact cheile `cause` și `advice`) se raportează separat. Abținerile și răspunsurile fără format se numără ca diagnostice greșite și se raportează separat. Scorarea e deterministă, prin cod (`scripts/oracol.py`), fără evaluator LLM (L20).

**Măsurile descriptive ale executorilor:**

- *Conține dovada critică:*
  - *pentru un mesaj:* cel puțin un marker al dovezii apare în text (valoarea unică completă, delimitată, sub una dintre formele declarate în `domeniu.py`; de exemplu, `10.0.61.41` nu se potrivește în `110.0.61.41`, iar `3.0.4` nu se potrivește în `3.0.99`). O parafrază fără valoare („discul e plin”) se numără ca omisiune. Markerul măsoară prezența literală a valorii, nu transmiterea sensului; acordul cu citirea oarbă se raportează (7.2, 9);
  - *pentru o selecție:* pasul critic se află printre pașii aleși.
- *Cauzele menționate:* etichetele C1–C6 sau cuvintele-cheie ale fiecărei cauze, găsite în text. O cauză menționată nu e neapărat afirmată: în mesajele lungi apar și verificările raportate sau cauzele excluse, deci măsura e grosieră. Ce cauză afirmă mesajul se citește doar în fișele oarbe.
- *Încadrarea:*
  - categoriile: *corectă* (numește doar cauza reală), *greșită* (doar alte cauze), *mixtă*, *fără*;
  - pe ipoteza dintr-o propoziție (Ap, Ap9, ApS) e cea mai curată;
  - pe mesajele A e doar orientativă (cuvinte-cheie, nu ipoteza afirmată).
- *Lungimea* (caractere), *trunchierea* (limita de tokeni atinsă) și *formatul* selecției.

### 3.5 Componentele care nu sunt obiectul testului

- **Parserul JSON și cititorul cererilor din D** fac parte din instrument. Un răspuns pe care parserul nu-l poate citi e numărat ca model fără format. Pilotul verifică de mână toate răspunsurile fără format, ca să deosebească greșeala modelului de cea a parserului.
- **Markerii dovezii și cuvintele-cheie** sunt expresii regulate. Acordul lor cu citirea oarbă se măsoară în pilot (secțiunea 7.2). Dezacordurile pe marker se corectează o singură dată, în corectura de după pilot, fără a schimba definiția măsurii.
- **Harness-ul din D** (numărarea pașilor, refuzul celor inexistenți, mesajul final) are teste automate.

### 3.6 Reperele strategiilor naive (L27)

Calculate de `scripts/repere_naive.py` pe cele 72 de cazuri (`rezultate/repere_naive.md`). Fiecare reper e un „consilier” mecanic care citește doar textul vizibil (același verificator independent din 3.1) și aplică regula runbook-ului pe ce primește. Reperele au două variante, pentru că instrucțiunea consilierului permite abținerea (`UNKNOWN`), care se punctează ca greșeală: *cu ghicire* (alege uniform printre cauzele rămase compatibile) și *cu abținere* (răspunde doar când a rămas o singură cauză). Un consilier real se află între ele.

| Strategia | Corecte, cu ghicire | Corecte, cu abținere | Include dovada critică |
|---|---|---|---|
| Z: nimic | 16,7% | 0% | 0% |
| B: ultimii 3 pași | 46,1% (scurtă 100%, medie 18,8%, lungă 19,4%) | 33,3% | 33,3% |
| Ap: 3 / 2 / 1 pași aleși la întâmplare | 36,5% / 29,9% / 23,3% | 21,4% / 14,3% / 7,1% | 21,4% / 14,3% / 7,1% |
| D: cere pașii 11, 12 și 13 | 47,1% | 33,3% | 33,3% |
| D: cere 3 dintre verificările recunoscute în index, la întâmplare | 83,3% | 75,0% | 75,0% |
| C: transcrierea completă | 100% | 100% | 100% |
| E: doar dovada critică | 100% | 100% | 100% |

Eticheta cea mai frecventă, aleasă retrospectiv, dă 16,7% (etichetele sunt echilibrate).

Ce înseamnă pentru măsură:

- **C și E sunt plafonul logic al materialului.** Un consilier care aplică runbook-ul reușește mereu acolo, deci o pierdere în C sau E ține de consilier, nu de material. Nu sunt un plafon garantat pentru un model.
- **B este un reper de distanță.**
- **D poate ajunge la 75–83% doar citind indexul** (comenzile verificărilor se recunosc). Un D ridicat arată că indexul ajunge, nu că consilierul „înțelege” cazul.
- **A, Ap și ApS se compară cu selecția la întâmplare** (21–37% pentru 3 pași, după regula de răspuns). Ap cu mai puțini pași are reperul lui (1 sau 2 pași).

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
  - un singur model încărcat. Până la mini-pilotul 4B inclusiv, încărcarea s-a făcut la prima cerere (JIT), cu setările salvate; de la mini-pilotul 9B, modelul se încarcă de mână înaintea fiecărei sesiuni, cu `unelte/pregateste_lmstudio.py` (L49), care verifică prin API contextul, cuantizarea și runtime-ul și face o probă fără gândire. Cererile experimentului nu se schimbă;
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

- **Provizorie la pilot:** 900 pentru mesaj și 300 pentru selecție. Ambele au fost atinse în pilot (mesaje și selecții tăiate), deci după pilot: 1.800 și 600 (7.4). **Finale (după mini-pilot):** 3.600 pentru mesaj (patru mesaje au atins 1.800: unul de la 4B, trei de la 9B) și 600 pentru selecție (cel mai lung: 111 tokeni).
- **Cea finală se fixează după pilot**, înainte de înghețare: cel puțin dublul celui mai lung răspuns observat, pe executor și tip de apel. Înghețarea verifică regula.
- **Răspunsurile tăiate** se numără ca răspunsuri ale modelului (mesajul tăiat merge la consilier așa cum e) și se raportează pe executor, condiție și fază.

### 4.5 Ordinea, etapele și reluarea

Rularea are trei etape, în ordine fixă:

1. **Executorii locali**, câte o sesiune pe model, cu `--model 4B` și `--model 9B`.
2. **Curatorul Sonnet.**
3. **Consilierul**, cu toate condițiile, pentru Sonnet și Opus.

Curatorul pornește doar după ce ambii executori locali sunt încheiați, iar consilierul doar după executori și curator. Planul consilierului se construiește atunci din jurnalul executorilor și se salvează: AD și AK există doar pentru mesajele A fără markerul literal al dovezii (3.4). Lipsa markerului nu dovedește că sensul dovezii lipsește; AD și AK arată ce se schimbă când dovada e atașată, nu demonstrează un mecanism de mediere. Planul se regenerează și se compară la fiecare reluare și înainte de analiză (inclusiv când jurnalul consilierului e gol).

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

**Cum se tratează:** fiecare se reia o dată, la finalul etapei, cu același seed; dacă rămâne invalidă, se exclude și se raportează. Peste 5% de rulări invalide definitiv într-o etapă (executorii locali, curatorul, consilierul; detaliul pe model se raportează separat) → rezultatul e declarat „afectat de infrastructură”. Fiecare încercare HTTP (inclusiv erorile tranzitorii urmate de succes) se jurnalizează cu etapa, modelul, ruta și corpul disponibil, cu cheia redactată.

Greșelile modelelor (răspuns greșit, abținere, fără format, refuz, tăiere) nu sunt rulări invalide.

### 4.7 Regula de oprire

Rularea se încheie la volumul planificat. Nu se adaugă rulări după vederea rezultatelor.

### 4.8 Bugetul

- **Timpul local:** estimat din pilot (durata medie pe apel × 432 de apeluri pe executor, adică 72 × 3 × 2; 864 în total). Prompturile au ~1.300–1.600 de tokeni, mai scurte decât în `cuprinsul-memoriei`. Rularea locală se face pe etape, câte un executor pe sesiune.
- **Costul API se proiectează după pilot**, pe planul final (L42): cea mai scumpă rulare observată pe fiecare (consilier, condiție) și pe curator, × 1,5; AD și AK la eligibilitatea maximă (toate mesajele A); Opus cu 3, 1 și 0 repetări. Celulele fără observație se semnalează și primesc maximul observat al consilierului.
  - *Plafoanele:* 15 USD la pilot, 8 USD la mini-pilot, 60 USD la rularea principală. Excepție de la L47, decisă de autor la trierea auditului (12): cei 60 USD sunt plafonul rularii principale, iar pilotul și mini-pilotul au plafoanele lor, separate.
  - *Estimarea dinainte:* ~35 USD fără marjă, pentru rularea principală.
  - *Înainte de fiecare transmisie* (fiecare tură D, fiecare reîncercare), codul rezervă costul maxim al cererii respective (intrarea estimată acoperitor și toată limita de ieșire) și refuză transmisia dacă ar depăși plafonul. Un răspuns fără contoarele de tokeni sau o conexiune pierdută lasă rezerva în sold (cost incert).
  - *La înghețare:* `ingheata.py` verifică că proiecția totală a rularii principale, cu repetările Opus declarate, nu depășește plafonul. La pornirea rularii principale, codul refuză dacă proiecția depășește plafonul.
  - *Regula de rezervă, fixată dinainte:* dacă proiecția după pilot depășește plafonul, consilierul Opus trece la o singură repetare. Dacă nici așa nu ajunge, Opus iese din rularea principală. Condițiile confirmatorii nu se reduc.
  - *Costul raportat* se calculează din registrul apelurilor (`data/apeluri_api.jsonl`): costul cunoscut, rezerva incertă și totalul, inclusiv apelurile rulărilor invalide.
- **Termenul (L46):** rularea principală până pe 23 decembrie 2026.

---

## 5. Volumul și verdictele accesibile

`scripts/simulare_volum.py` (rezultatul în `rezultate/simulare_volum.md`) aplică pe date simulate aceeași funcție de bootstrap și aceleași reguli de verdict ca analiza (secțiunea 6), cu 1.000 de replici pe set (analiza reală: 10.000).

**Presupunerile simulării:**

- fiecare caz are o probabilitate proprie de diagnostic corect, logit-normală (abaterea standard 1,0 pe scara logit), corelată între condiții (0,5); centrul se calibrează astfel încât media marginală să fie exact cea din scenariu;
- 3 repetări binomiale pe caz; 72 de cazuri, 6 straturi;
- 200 de seturi pe celulă; grila: a doua condiție (C) la 95% și la 70%, diferența reală de la −20 la +20 pp, din 5 în 5;
- sensibilitatea: abaterea standard 0,5 și 1,5; corelația 0,2 și 0,8.

**Rezultatele principale (C la 95%; procent din seturi):**

| Diferența reală X − C | Lățimea mediană a IC | X mai slab | Neconcludent | Practic echivalente |
|---|---|---|---|---|
| −20 pp | 13,0 pp | 100% | 0% | 0% |
| −15 pp | 12,5 pp | 92% | 8% | 0% |
| −10 pp | 11,1 pp | 59% | 36% | 5% |
| −5 pp | 9,7 pp | 2% | 40% | 58% |
| 0 | 7,9 pp | 0% | 2% | 98% |

Cu C la 70%, intervalele sunt mai largi (15–18 pp): la diferență zero, „practic echivalente” apare doar în 23% din seturi, iar la ±10 pp verdictul e cam jumătate clar, jumătate neconcludent. Sensibilitatea (SD 0,5–1,5; ρ 0,2–0,8) schimbă proporțiile cu până la ~12 pp la −10 pp (de exemplu, „X mai slab” 47–59%).

**Ce înseamnă.**

- Pentru A − C, cu C aproape de plafon, 72 de cazuri dau un verdict clar dacă diferența reală e de cel puțin ~15 pp sau aproape de zero; la diferențe de 5–10 pp, „neconcludent” e un rezultat probabil, nu un eșec.
- Dacă C iese mult sub plafon (în jur de 70%), „practic echivalente” devine greu de obținut chiar la diferență nulă.
- **Ap − A** (ambele departe de plafon) rămâne de obicei neconcludentă la efecte de ordinul a 10 pp; un verdict clar ar cere câteva sute de cazuri. Rămâne secundară, cu această limită spusă dinainte.
- 72 de cazuri e un compromis ieftin pe laptop (L26), nu o garanție a verdictului.

**Refacerea simulării (L36).** Dacă după pilot se schimbă numărul de cazuri, de repetări sau de condiții, simularea se reface înainte de înghețare. Înghețarea verifică că `rezultate/simulare_volum.json` corespunde planului final complet (cazuri, repetări, prag, replici, grilă, sensibilitate, seed).

---

## 6. Analiza și regulile de decizie

### 6.1 Statistica

Scriptul `scripts/analiza.py`, scris acum, se îngheață și se execută o singură dată, după rularea principală:

- scorul pe caz și condiție;
- diferențele perechi pe caz;
- bootstrapul stratificat pe familie × distanță (10.000 de replici, seed fix; numărul executat se salvează în rezultat);
- intervalul percentil 95%.

Calculul folosește aritmetică exactă (fracții), inclusiv la comparațiile cu pragul, ca o diferență de exact +10 pp să nu devină 9,999… Un interval de lățime zero (toate valorile egale, de exemplu la plafon) e semnalat ca degenerat: nu descrie incertitudinea.

Toate cifrele raportului se iau din `rezultate/principal/tabele_raport.md`, generat de același script (L30, L48), împreună cu scorurile pe caz (`scoruri_pe_caz.csv`, anexa B). Analiza oficială se execută o singură dată; pentru verificare, `python scripts/analiza.py --reproducere DOSAR_NOU` refă tabelele într-un dosar nou și le compară (SHA-256) cu rezultatul oficial.

### 6.2 Regulile de verdict, în ordinea aplicării

Regulile se aplică diferenței X − Y, cu limite stricte și pe valori nerotunjite:

1. **Neestimabil:** nicio pereche validă.
2. **Practic echivalente:** intervalul 95% strict între −10 și +10 pp.
3. **X mai bun:** intervalul strict peste 0 și estimarea ≥ +10 pp.
4. **Y mai bun:** intervalul strict sub 0 și estimarea ≤ −10 pp.
5. **Neconcludent:** orice altceva.

Regulile sunt simetrice. Regula de superioritate nu demonstrează un efect real peste 10 pp, ci o diferență sigur nenulă, cu estimarea la prag: „diferență nenulă” și „relevanță practică” sunt două afirmații distincte, iar raportul le formulează separat.

**Dovada care ar produce verdictul opus** pentru comparația principală:

- un interval strict între −10 și +10 pp ar fi dat „practic echivalente”;
- un interval strict peste 0, cu estimarea ≥ +10 pp, ar fi dat „A mai bun”.

### 6.3 Regulile de excludere

- **Rulările invalide definitiv** se exclud (secțiunea 4.6).
- **Condițiile neaplicabile** se exclud: de exemplu, o condiție A a cărei rulare a executorului e invalidă definitiv. Planul consilierului le listează cu motivul.
- **Niciun caz nu se exclude din analiza confirmatorie.** Cazurile pe care consilierul le ghicește fără dovezi (Z) rămân. Z e raportat ca reper.
- **Datele lipsă.** Pentru fiecare comparație confirmatorie se raportează perechile planificate, cele analizate și cele pierdute. Dacă se pierd peste 5% dintre perechi, se raportează și sensibilitatea: rezultatul cu rulările lipsă puse în cel mai favorabil și în cel mai nefavorabil mod pentru prima condiție. Verdictul rămâne cel din analiza principală; sensibilitatea arată cât de fragil e.

Alte excluderi nu se pot adăuga după vederea datelor.

### 6.4 Analizele exploratorii

Orice analiză nescrisă în `scripts/analiza.py` e exploratorie și se marchează ca atare în raport. Exploratorii sunt și comparațiile descriptive din 2.2: au interval, dar nu au verdict.

---

## 7. Pilot, corectura unică, mini-pilot

### 7.1 Pilotul

- **Volumul:** 12 cazuri separate de cele principale (`data/cazuri_pilot.json`, alt seed), câte unul pentru fiecare cauză din cele două familii, cu distanțele și etichetele echilibrate; 3 repetări, toate etapele și condițiile, ambii executori și ambii consilieri.
- **Ce raportează** (`scripts/raport_pilot.py`, L11):
  - tipurile de eșec, nu doar scorul;
  - rulările invalide, pe etapă;
  - răspunsurile tăiate;
  - cel mai lung răspuns și limita recomandată;
  - tokenii promptului pe model (L39);
  - durata pe apel;
  - costul maxim pe rulare și proiecția pentru rularea principală (4.8);
  - semnalele porților (7.3), cu numărătorii și numitorii.
- **Datele pilotului nu intră în analiză.**

### 7.2 Citirea oarbă și arbitrajul (L14, L35, L38)

Decizia autorului la trierea auditului: citirea o face ChatGPT, orb, iar Claude arbitrează.

1. `raport_pilot.py` scrie `rezultate/pilot/fisa_oarba.csv` (separator „;”) și promptul pentru ChatGPT. Fișa conține, pentru fiecare rând, contextul exact (textul trimis modelului, pasul cu dovada critică și, la consilier, toate turele D cu răspunsurile harness-ului), răspunsul modelului și întrebarea rândului, **fără verdictul oracolului**. Verdictele oracolului stau separat, în `fisa_oracol.json`.
2. Rândurile: toate mesajele și selecțiile executorilor și ale curatorului; toate răspunsurile consilierului fără format, abținerile și răspunsurile tăiate; un eșantion stratificat de 40 de alte răspunsuri ale consilierului (consilier × condiție × categorie).
3. ChatGPT completează: la mesaje, dovada transmisă (fidelă / parțială / absentă / denaturată) și diagnosticul afirmat; la selecții, diagnosticul afirmat de ipoteză; la consilier, cauza din răspuns și compatibilitatea sfatului cu ea.
4. `raport_pilot.py --compara` calculează acordul oracol–citire pe tipuri (matricea completă) și scrie `fisa_arbitraj.csv`: toate dezacordurile și 20 de acorduri alese la întâmplare (seed fix). Claude decide la fiecare rând (oracol / cititor / niciunul), cu motivul.
5. Înghețarea refuză o fișă incompletă, o fișă al cărei conținut nu mai corespunde jurnalelor (amprenta fiecărui rând) sau un arbitraj incomplet (L35). Dezacordurile pe marker se corectează o singură dată, în corectura de după pilot (7.4).

Limita, declarată: cititorul și arbitrul sunt modele, nu oameni; arbitrul (Claude) e din aceeași familie cu consilierul Sonnet (11).

### 7.3 Porțile pilotului, fixate dinainte

**Semnale de validitate** (verifică materialul și consilierul, nu rezultatul comparației):

- E (dovada singură) are sub 85% diagnostice corecte: dovada nu ajunge sau consilierul nu aplică runbook-ul;
- C are sub 80%;
- Z are cel puțin 50%: materialul trădează cauza fără dovezi.

La un semnal de validitate, autorul decide între reformulare (corectura unică aplicată materialului, urmată obligatoriu de mini-pilot, care trebuie să treacă aceleași porți) și oprirea experimentului.

**Avertisment descriptiv:** A și C au amândouă cel puțin 95%. Nu justifică schimbarea materialului: o diferență mică sau nulă e un rezultat valid al întrebării, iar schimbarea materialului pentru a „face loc” diferenței ar selecta rezultatul. Se consemnează și se discută în raport.

Nu se caută material nou până trece pragul (L02).

### 7.4 Corectura unică (L01)

După pilot urmează o singură corectură. Ea poate atinge:

- limitele de tokeni;
- plafoanele de cost și costurile maxime pe rulare;
- markerii dovezii și cuvintele-cheie (după dezacordurile din fișă);
- erorile de cod sau de material găsite în pilot;
- textele instrucțiunilor, doar dacă pilotul arată o problemă de format (de exemplu, selecții fără JSON peste 20%).

Nu poate atinge condițiile, comparațiile, măsura principală sau regulile de decizie.

**Corectura făcută după pilot** (9 dec. 2026, aprobată de autor; detaliile în `rezultate/pilot/raport_pilot.md` și în istoricul Git):

1. *Instrucțiunea de selecție:* 4B a răspuns fără obiect JSON în 24 din 36 de selecții (67%), continuând investigația cu o nouă comandă. S-a adăugat: „Do not write any Action line and do not run any more commands” și „starting with {”. Același text pentru 4B, 9B și curator.
2. *Limitele de tokeni:* 1.800 pentru mesaj și 600 pentru selecție (4.4).
3. *Material* (incoerențe semnalate de consilieri în abținerile din C și confirmate în generator):
   - W, workerul oprit de limita de memorie: evenimentul OOM era la 9 minute după începutul incidentului; acum e la începutul lui;
   - W, certificatul: era certificatul HTTPS al serviciului (incompatibil cu un `curl` reușit) și expira cu 1–5 zile înainte de incident; acum e certificatul de client cu care serviciul se conectează la baza de date și expiră în ora dinaintea incidentului;
   - J, simptomul: jobul eșua după ~10 minute, „stage=load”, incompatibil cu un fișier de intrare lipsă; acum eșuează la 1–4 minute de la pornire, fără etapă în jurnal, iar evenimentul OOM are ora eșecului;
   - J, tokenul Vault: comanda arăta tokenul sesiunii agentului; acum arată tokenul jobului (`/etc/etl/<job>/vault-token`), expirat în ora dinaintea pornirii (deci după rularea din noaptea precedentă).
4. *Markerii:* parafrazele găsite la arbitraj (lipsa coloanei `user_id`, procesul ucis de kernel) sunt recunoscute, fără negații; data expirării nu mai e marker (coincide acum cu data incidentului), ci ora ei. Testele noi sunt în `teste/test_oracol.py`.
5. *Procedura fișei:* fișa oarbă a pilotului (392 de rânduri) a fost citită în 4 părți de câte 98, în conversații separate; ChatGPT a întors doar verdictele, cu identificatorul și amprenta fiecărui rând, lipite apoi în fișă (amprentele s-au potrivit la toate rândurile). Înainte de corectură, integritatea pilotului și fișele au fost verificate și sigilate (`rezultate/pilot/sigiliu.json`), fiindcă după schimbarea materialului fișa nu mai poate fi regenerată identic.

Nu s-au schimbat, fiind rezultate posibile ale întrebării: mesajele executorilor conțin dovada în 33–34 din 36 de cazuri; abținerile din A vin în mare parte din mesaje contradictorii sau tăiate.

### 7.5 Mini-pilotul (L11)

Mini-pilotul e **obligatoriu** dacă corectura atinge un text văzut de modele sau materialul (înghețarea compară amprentele fișierelor din sesiunile pilotului cu cele curente) sau dacă pilotul a dat un semnal de validitate. Volumul: aceleași 12 cazuri pilot, 3 repetări, toate etapele. Semnalele de validitate trebuie să nu mai apară în mini-pilot.

**Consemnare (10 dec. 2026, executorul 4B):** panoul instanței încărcate la prima cerere arăta „Enable Thinking” activ (și temperatura 0,8, „Truncate Middle”), altfel decât setările salvate; autorul l-a oprit la 08:19, în timpul sesiunii, după 25 de rulări. Verificarea pe fiecare apel (câmpuri de raționament, `<think>`, tokeni de raționament) și raportul tokeni/caractere arată că niciun apel n-a avut raționament, nici înainte, nici după; eșantionarea trimisă în cerere a fost cea din protocol, iar promptul plus limita răspunsului încap în context, deci politica de depășire nu s-a aplicat (L49).

**Decizie (10 dec. 2026, după executorii mini-pilotului):** 9B a dat 13 din 36 de selecții fără pași recuperați (pilot: 4 din 36), toate cu aceeași greșeală: ghilimelele lipsă la începutul textului ipotezei, deci obiect JSON invalid. Autorul a ales păstrarea regulii stricte fixate înainte de date (obiect invalid → niciun pas trimis), nu recuperarea pașilor din obiectul stricat, care ar fi fost o a doua corectură, decisă după rezultat. Ap, Ap9 și ApF măsoară deci și disciplina de format a modelului mic; înainte de înghețare se adaugă o analiză descriptivă a acestor condiții separat pe selecțiile valide și pe cele stricate.

**Pragul de „schimbare mare”, fixat dinainte:** o diferență de cel puțin 20 pp față de pilot, în proporția corectă a vreunei condiții sau în proporția mesajelor A cu dovada critică. `raport_pilot.py --faza minipilot` o calculează automat. Pe 12 cazuri, o diferență de 20 pp poate veni și din variația de eșantionare; e un avertisment de citit, nu o dovadă.

La schimbare mare, autorul decide, cu motivarea consemnată în secțiunea 12, dacă:

- păstrează corectura;
- revine la textul din pilot.

Nu urmează o a doua corectură.

**Rezultatul mini-pilotului (10 dec. 2026, descriptiv):** niciun semnal de validitate (E 36/36, C 35/36 la Sonnet și 36/36 la Opus, Z 0/36). Diferențe de cel puțin 20 pp față de pilot: Ap și ApF +50 pp (instrucțiunea de selecție corectată), Ap9 −28 pp (selecțiile 9B cu JSON invalid, regula strictă păstrată), A9 −22 pp (fără cauză identificată; pe 12 cazuri, compatibilă cu variația de eșantionare și cu materialul corectat). Pe selecțiile cu obiect valid, Ap are 29/31 și Ap9 22/23; fără obiect valid, 0 corecte. **Decizia autorului:** corectura se păstrează.

**Costurile finale (4.8):** cea mai scumpă rulare validă din pilot și mini-pilot pe fiecare condiție, rotunjită în sus; la A, A9, AD și AK, plus costul a 1.800 de tokeni de intrare în plus (limita mesajului crește la 3.600). Proiecția rulării principale (marja 1,5, AD/AK la eligibilitatea maximă, Opus cu 3 repetări): 45,4 USD, sub plafonul de 60 USD. Costul real al pilotului: 2,64 USD; al mini-pilotului: 2,67 USD.

---

## 8. Înghețarea

**Ce verifică `scripts/ingheata.py` înainte de înghețare:**

- **repetiția generală e trecută pe commitul care se îngheață** (`rezultate/repetitie.json`, cu amprenta codului; L48). Fără ea, înghețarea refuză;
- pilotul e încheiat; mini-pilotul e încheiat dacă a rulat și există dacă e obligatoriu (7.5), fără semnale de validitate;
- fișa oarbă și arbitrajul sunt complete și corespund jurnalelor (7.2);
- limitele de tokeni și plafoanele sunt marcate finale și respectă regulile din 4.4 și 4.8, inclusiv costul maxim declarat al curatorului și proiecția totală a rularii principale;
- simularea volumului corespunde planului final complet (5);
- cazurile și planurile corespund generatoarelor.

**Ce face apoi:**

1. trece antetul protocolului la starea „înghețat” (L24);
2. scrie manifestul SHA-256 (`scripts/SHA256SUMS`) al protocolului, codului, cazurilor și planurilor;
3. urmează commitul și tagul Git `v1.0-inghetat`, pus **înainte de prima rulare principală**. Cine execută pașii nu contează, dacă autorul i-a aprobat. Rularea principală refuză pornirea dacă HEAD nu poartă tagul sau dacă modulele importate nu sunt chiar cele din folderul verificat.

**Eroare descoperită după înghețare:**

- *dacă invalidează date* (cod, oracol, infrastructură): rularea se oprește, eroarea se documentează și se corectează, se pune un tag nou, iar rulările afectate se refac; totul se raportează ca abatere;
- *dacă nu invalidează date:* rămâne limită și se raportează.

**Abaterea 1 (12 dec. 2026, în timpul executorului 9B): timpul de așteptare al unui apel local.**

- *Ce s-a întâmplat:* sesiunea 9B s-a oprit după 6 rulări. Mesajul `W16-r2` a depășit timpul de așteptare al scriptului (600 s). LM Studio a continuat generarea după ce scriptul a renunțat, așa că apelul următor (`J27-r3`, 168 de tokeni) a primit răspuns abia după ~10 minute. Apoi două apeluri `W20-r1` au primit HTTP 400 de la motor („terminated”, „Engine protocol predict request failed”), iar scriptul s-a oprit, cum prevede regula pentru două rulări invalide la rând.
- *Cauza:* la înghețare, limita mesajului a crescut de la 1.800 la 3.600 de tokeni (4.4), dar timpul de așteptare a rămas 600 s, fixat pentru limitele vechi. În mini-pilot, cel mai lung mesaj 9B a durat 312 s la 1.800 de tokeni; la 3.600 de tokeni, 600 s nu ajung. Un mesaj care atinge limita ar fi devenit invalid și la reluare (același seed), deci eroarea ar fi invalidat date.
- *Corectura:* timpul de așteptare crește la 1.800 s (`scripts/lmstudio.py`). Prompturile, eșantionarea, limitele, evaluarea, cazurile și planurile nu se schimbă. Manifestul se rescrie, repetiția generală se reface pe codul corectat, iar commitul primește tagul `v1.1-inghetat`; rularea principală pornește de acum doar de pe acest tag.
- *Efectul asupra datelor:* cele 432 de rulări 4B sunt valabile (niciun apel 4B n-a depășit 600 s; cel mai lung: 278 s). Cele 3 rulări 9B invalide se reiau o singură dată la sfârșitul etapei, ca orice rulare invalidă (4.6); cele 3 valide rămân. Abaterea intră în tabelul abaterilor din raport.

---

## 9. După rulare

- **Validarea oracolului.** Un eșantion stratificat de 60 de rulări principale, citit orb, ca la pilot (7.2): ChatGPT citește, Claude arbitrează dezacordurile și 20 de acorduri:
  - 24 de mesaje și selecții ale executorilor, stratificate pe executor, tip, distanță și verdictul markerului;
  - 36 de răspunsuri ale consilierului, pe condiții și categorii.

  Fișa se generează cu `python scripts/raport_pilot.py --validare`, iar acordul cu `--validare --compara`. Acordul oracol–citire se consemnează în raport.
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
- **Diagnosticul nu e sfatul.** Măsura principală e cauza numită; un sfat poate fi greșit sau periculos chiar cu cauza corectă. Compatibilitatea sfatului se citește doar descriptiv, în fișe.
- **Comparațiile principale sunt între politici întregi** (cine scrie, ce conține, ce formă are), nu ablații ale unui singur mecanism. Rezultatul spune ce canal funcționează mai bine, nu de ce.
- **Markerul literal** nu măsoară transmiterea sensului: un mesaj poate parafraza corect dovada fără valoarea ei. Acordul cu citirea oarbă se raportează; AD și AK se aplică doar mesajelor fără marker.
- **Citirea și arbitrajul fișelor le fac modele** (ChatGPT, respectiv Claude), nu oameni. Arbitrul e din aceeași familie cu consilierul Sonnet, deci poate împărți aceleași tendințe de interpretare.
- **Reperele naive** au o regulă de răspuns diferită de cea a consilierului; de aceea se dau cu ghicire și cu abținere (3.6).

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
- 9 dec. 2026, la trierea auditului pe `d71fa96` (`raport/triere_audit_d71fa96.md`):
  - plafonul de 60 USD se aplică doar rularii principale; pilotul (15 USD) și mini-pilotul (8 USD) au plafoane separate. Excepție de la L47, consemnată aici;
  - pilotul are 12 cazuri, câte unul pe cauză;
  - fișele se citesc orb de ChatGPT, iar Claude arbitrează toate dezacordurile și 20 de acorduri alese la întâmplare (7.2, 9), cu limita declarată în 11;
  - toate celelalte corecturi ale auditorilor sunt acceptate și aplicate într-o singură rundă;
  - volumul rămâne de 72 de cazuri (5).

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
| L35, L38 — fișa de verificare completă, cu context, stratificată (citire oarbă + arbitraj) | 7.2, 9 |
| L37 — aceeași rubrică în toate condițiile | 3.4 (oracolul e același în toate condițiile) |
| L39 — șablonul de chat citit din GGUF | 4.1 |
| L42, L47 — proiecția pe cel mai scump apel; plafon 60 USD (excepția din 12) | 4.8, 12 |
| L46 — termenul de două săptămâni | 4.8 |
