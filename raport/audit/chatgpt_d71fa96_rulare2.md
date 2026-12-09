# Audit pre-execuție Q58 — Ce trimite modelul mic consilierului?

**Data:** 9 decembrie 2026  
**Repository:** [ovidiuboticiu/ce-trimite-modelul-mic](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic)  
**Commit auditat:** [`d71fa96`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/tree/d71fa96)  
**Obiectul auditului:** designul experimental, validitatea măsurii și regulile de interpretare, înainte de pilot.

**Verdict general: GO condiționat — corecturi obligatorii înainte de pilot.** Designul de bază este valid pentru întrebarea restrânsă din protocol. Există însă trei probleme blocante care trebuie rezolvate înainte de pilot. Nu recomand abandonarea experimentului și nici reconstrucția integrală a designului.

Am citit toate cele opt fișiere solicitate, nota Q58 și documentul celei de-a doua opinii din `triere-cercetare`. Suplimentar, am consultat `scripts/repere_naive.py`, `scripts/simulare_volum.py`, `scripts/statistica.py`, `teste/test_date.py` și cazurile pilotului.

Auditul este static. Nu am executat codul, nu am apelat modelele și nu am modificat fișierele din repository.

## 1. Validitatea întrebării și a măsurii

### C01 — Diagnosticul corect nu este echivalent cu un sfat corect
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §1 și §3.4; `scripts/prompturi.py`, `INSTR_RASPUNS`; `scripts/oracol.py`, `evalueaza_consilier`. Consilierului i se cer cauza și sfatul, dar oracolul verifică exclusiv eticheta cauzei. Un diagnostic corect însoțit de un sfat greșit primește scor 1. Și o ghicire corectă primește scor 1; `UNKNOWN`, solicitat explicit când dovezile nu identifică problema, primește 0.

**Corectură:** păstrează măsura principală. Definește-o ca rata identificării corecte a cauzei, nu calitatea generală a sfatului. Raportează separat abținerile, erorile de format și rata răspunsurilor corecte dintre diagnosticele formulate. În fișa umană existentă, notează descriptiv dacă sfatul contrazice diagnosticul și dacă diagnosticul este susținut de informația primită. Nu penaliza de două ori același răspuns.

**Concluzie:** măsura este potrivită pentru alegerea unui canal de diagnostic, nu pentru validarea siguranței sau utilității operaționale a unui sfat.

### C02 — Validarea regulii fundamentale a materialului este circulară
**Gravitate: blocantă.**

**Dovadă:** `PROTOCOL.md` §3.1 și §3.6; `scripts/construieste_date.py`, `rezolvitor_reguli`; `scripts/repere_naive.py`, `p_corect`; `teste/test_date.py`, `test_regula_materialului`. Rezolvitorul returnează `caz["corect"]` dacă un pas are metadată `tip == "critic"`. Reperul calculează cauzele excluse tot din metadate. Testul verifică etichetele interne ale generatorului, nu dacă un cititor al textului poate identifica anomalia și exclude exact cele trei cauze. Prin urmare, 100% la C și E este o proprietate declarată a generatorului, nu o validare semantică independentă.

**Corectură:** înainte de pilot, construiește un verificator determinist separat, care primește numai sarcina, criteriile din runbook, comenzile și ieșirile afișate. Pentru fiecare dintre cele 12 tipuri de cauză, implementează verificarea valorii sau a relației relevante (de exemplu portul comparat cu 5432, expirarea comparată cu momentul incidentului, coloana obligatorie absentă). Compară apoi rezultatul cu adevărul generatorului, pe toate cele 80 de cazuri. Cere: C și E identifică exact cauza reală; transcrierea fără pasul critic nu identifică unic cauza și lasă cele trei posibilități prevăzute; niciun pas neutru nu contrazice runbook-ul. Nu da verificatorului `tip`, `corect`, `rivali` sau `excluse` drept intrări. Verifică și eventualele indicii din textul sarcinii, nu doar valorile anormale.

Testul actual de structură rămâne util, dar nu poate înlocui această verificare. Validarea formală nu dovedește că un LLM nu poate exploata regularități statistice; aceasta rămâne o limită.

## 2. Materialul și confundările între condiții

### C03 — Transcrierile sintetice nu măsoară memoria propriilor acțiuni
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §1, §3.1 și §11; `scripts/prompturi.py`, `mesaje_executor`, `INSTR_MESAJ` și `INSTR_SELECTIE`. Modelul mic primește acțiuni generate, inserate în rolul `assistant`, apoi i se spune că nu a găsit cauza. Nu le-a ales și nu a efectuat investigația. Lipsesc raționamentele, ipotezele și starea autentică a unui executor blocat.

**Corectură:** păstrează designul controlat, dar formulează concluzia ca performanță a comunicării pe istorii de diagnostic sintetice atribuite executorului. Nu afirma că modelul a uitat propriile observații, că s-a blocat realmente sau că rezultatul demonstrează efectul consultării în agenți autonomi. Precizează că C reprezintă registrul complet al comenzilor și ieșirilor, nu întreaga conversație autentică a agentului.

### C04 — Runbook-ul face problema deliberat ușoară pentru consilier
**Gravitate: importantă.**

**Dovadă:** `scripts/domeniu.py`, `FAMILII` și `NOTA_RUNBOOK`; `PROTOCOL.md` §3.1, §3.6 și §11. Cauzele sunt enumerate, criteriile explicite, o singură anomalie este decisivă, avertismentele capcană sunt declarate inofensive. De exemplu, `Use%` de 100% este comparat cu limita de 98%.

**Corectură:** menține această simplificare: este utilă pentru izolarea canalului de informație. Prezintă rezultatul drept transmiterea unei observații diagnostice decisive într-o sarcină cu reguli explicite. Raportează rezultatele pe tip de cauză și distanță, descriptiv. Nu extinde concluziile la interpretarea dovezilor ambigue, sarcini multi-cauzale sau administrarea reală de sisteme. Nu îngreuna materialul doar pentru a obține un efect mai mare.

### C05 — D beneficiază de index și de structura generatorului
**Gravitate: importantă.**

**Dovadă:** `scripts/prompturi.py`, `index_comenzi`, `primit`, `INSTR_D`; `scripts/construieste_date.py`, `construieste_caz`; `rezultate/repere_naive.md`. Exact patru verificări de cauză sunt executate: una anormală și trei normale. Indexul arată comenzile tuturor. Reperul alegerii a trei dintre patru verificări obține 83,3%: 3/4 șanse de a vedea dovada, plus 1/4 × 1/3 când nu o vede. Un rezolvitor care cunoaște structura generatorului ar putea identifica inclusiv a patra verificare, dacă primele trei sunt normale.

**Corectură:** interpretează D − C exclusiv ca efectul canalului combinat „index + acces la trei pași + interacțiune”. Adaugă un reper mecanic care identifică verificările din comenzile vizibile, fără metadatele interne, și raportează separat cât de des D cere pasul critic, câte cereri folosește și cât de des răspunde corect fără acel pas. Un D apropiat de C nu demonstrează că interactivitatea singură sau raționamentul superior a produs rezultatul. D fără index nu este necesar pentru întrebarea restrânsă.

### C06 — A − C și Ap − A sunt comparații între politici complete, nu ablații ale unui mecanism
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §2.1–2.2; `scripts/prompturi.py`, `INSTR_MESAJ`, `INSTR_SELECTIE`, `primit`. A permite mesaj liber; Ap cere maximum trei pași și o ipoteză, dar nu transmite ipoteza; C transmite toate ieșirile brute. Ap și A provin din apeluri distincte, cu sarcini de generare diferite. ApF reutilizează aceiași pași ca Ap și adaugă ipoteza din același apel.

**Corectură:** păstrează comparațiile. A − C răspunde unei alegeri de arhitectură; Ap − A nu izolează efectul parafrazării sau al selecției; ApF − Ap este comparația mai curată pentru efectul adăugării ipotezei. B reprezintă pachetul fix al Q58, dar este doar un pachet bazat pe recență, nu orice pachet structurat posibil. Nu transforma diferențele observate în afirmații despre un mecanism unic.

### C07 — Sonnet și Opus nu izolează efectul capacității modelului
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §2.1, §4.2 și §11. Sonnet folosește `between_tools`, fără unelte și cu efort `medium`; Opus are raționament adaptiv `low`. Limitele sunt 1.000, respectiv 4.000 de tokeni, iar Opus poate consuma tokeni pentru raționament.

**Corectură:** păstrează Opus descriptiv. Compară A − C în interiorul fiecărei configurații și prezintă diferența dintre efecte ca exploratorie. Raportează tokenii de raționament, trunchierile și costul. Nu atribui diferențele exclusiv mărimii, inteligenței sau familiei consilierului. ApS este tot un curator compatibil cu propriul consilier Sonnet, nu o măsură pură a capacității de selecție.

## 3. Măsurarea omisiunii și a încadrării

### C08 — Absența markerului nu demonstrează omiterea dovezii; afectează și intervenția AD/AK
**Gravitate: blocantă.**

**Dovadă:** `PROTOCOL.md` §3.4, §4.5 și §11; `scripts/oracol.py`, `contine_marker`, `evalueaza_mesaj`; `scripts/domeniu.py`, listele `markeri`. Oracolul verifică dacă apare cel puțin o expresie regulată, fără context sau polaritate. „The disk is full” poate fi suficient pentru diagnostic fără `100%`; „UTF-16 was ruled out” conține markerul, dar neagă cauza. La certificatul expirat, o dată sau o oră izolată poate activa markerul fără a comunica observația. În plus, unele valori se repetă între cazuri (`total 0`, `UTF-16`, `100%`); ele nu sunt universal unice. AD și AK se aplică mesajelor A fără marker, nu neapărat fără dovadă semantică.

**Corectură minimă obligatorie:** redenumește indicatorul automat „prezența unui marker al dovezii” și numește subgrupul intervenției „mesaje A fără marker”. Păstrează regula automată, fixată înainte de pilot. În fișa de verificare distinge explicit între observație fidelă (inclusiv parafrază suficientă), diagnostic fără dovadă, omisiune reală și informație contradictorie sau neclară. Raportează acordul marker–citire semantică și tipurile de fals pozitiv și fals negativ. Nu interpreta AD − AK drept efect cauzal demonstrat al recuperării unei dovezi omise semantic: este efectul atașării pasului critic, față de atașarea unui control, în subgrupul fără marker.

Pentru o interpretare semantică mai puternică ar fi necesară clasificarea tuturor mesajelor A înainte de construirea planului AD/AK, fără a vedea răspunsurile consilierului. Nu o impun dacă se adoptă corectura minimă. Pentru AK, alege un pas neutru, nu capcana, și potrivește lungimea întregului pas transmis, inclusiv comanda, preferabil în tokeni (`construieste_caz`, alegerea `control`).

### C09 — Cuvintele-cheie nu măsoară fidel ipoteza sau încadrarea
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §3.4; `scripts/oracol.py`, `cauze_numite`, `incadrare`; `scripts/domeniu.py`, listele `cuvinte`. Un mesaj care exclude o cauză prin „disk is not full” o numește. Un inventar de verificări poate deveni „mixt” deși susține clar cauza corectă. Termeni precum `memory`, `version` sau `expir` pot fi prea largi.

**Corectură:** etichetează măsura automată ca menționare a cauzelor, nu corectitudine a încadrării. În fișa manuală distinge cauza susținută, exclusă, propusă ca alternativă și lipsa unei ipoteze. Pentru ApF, interpretează efectul ipotezei efectiv transmise, nu al categoriei atribuite de regex. Păstrează analiza exploratorie.

### C10 — Parserul tolerant poate puncta un diagnostic contradictoriu
**Gravitate: importantă.**

**Dovadă:** `scripts/oracol.py`, `obiecte_json`, `evalueaza_consilier`; `PROTOCOL.md` §3.4–3.5. Parserul caută întâi obiectele din blocuri de cod, apoi din text și elimină duplicatele. Ordinea rezultată nu este întotdeauna ordinea textuală. Un obiect `C1` în text urmat de un obiect `C2` în bloc de cod poate ajunge în ordinea C2, C1, alegându-se C1. Cheia `advice` nu este obligatorie pentru scor, iar selecția acceptă forme neconforme prin conversie.

**Corectură:** fixează o convenție univocă: ultimul obiect în ordinea efectivă a textului sau un singur obiect final neambiguu. Adaugă teste pentru obiecte multiple, blocuri de cod, duplicate și conflicte. Separă succesul extragerii diagnosticului de conformitatea integrală a formatului. Aceeași convenție trebuie aplicată tuturor condițiilor.

## 4. Reperele naive și volumul

### C11 — Reperele naive sunt utile, dar unele comparații sunt interpretate prea larg
**Gravitate: importantă.**

**Dovadă:** `rezultate/repere_naive.md`; `PROTOCOL.md` §3.6; `scripts/repere_naive.py`, `repere` și `p_corect`. Z uniform = 16,7%; eticheta modală = 22,2%; B = 46,2% (100% la distanță scurtă, 20,1% medie, 18,5% lungă); trei pași aleatori = 36,5%; D cu verificări din runbook = 83,3%; C și E = 100% în modelul idealizat. Ghicirea mecanică presupune alegerea obligatorie a unei cauze, în timp ce consilierului i se cere să se abțină dacă nu are informație suficientă.

**Corectură:** păstrează valorile ca repere teoretice, nu rezultate ale unor consilieri rulați. Prezintă 22,2% drept reper retrospectiv bazat pe etichetele setului, nu strategie implementabilă fără cunoașterea acestuia. Reperul 36,5% este direct comparabil cu Ap/ApS ca politică de selecție fixă, nu cu A ca mesaj liber. Adaugă rata de includere a pasului critic pentru selecția uniformă (3/14 = 21,4%) și pentru alegerea a trei dintre patru verificări (75%). Pentru B, rezultatul de 100% la distanță scurtă este garantat prin construcție, nu o descoperire despre memoria modelelor. Distinge reperele care ghicesc de cele care se abțin.

### C12 — Simularea nu are efectele marginale declarate în numele scenariilor
**Gravitate: importantă.**

**Dovadă:** `scripts/simulare_volum.py`, `SCENARII`, `simuleaza_set`, `SD_LOGIT`, `RHO`; `PROTOCOL.md` §5; `rezultate/simulare_volum.md`. Codul generează probabilitățile prin `sigm(logit(p) + u)`, cu abatere standard 1. Aceasta fixează centrul pe scara logit, nu media aritmetică a probabilităților. Am calculat separat, prin integrare numerică, că 95% nominal devine aproximativ 92,7% marginal; scenariul A − C „−8 pp” devine aproximativ −9,4 pp, iar Ap − A „+10 pp” aproximativ +7,6 pp. Simularea folosește implicit 1.000 de replici bootstrap, analiza finală 10.000.

**Corectură:** calibrează interceptul logit astfel încât media marginală să fie cea declarată sau redenumește scenariile după efectul marginal real. Adaugă scenarii la −10, 0 și +10 pp marginale, inclusiv egalitate la performanță moderată, nu doar aproape de plafon, și o sensibilitate la eterogenitate/correlarea condițiilor. Declară aproximația bootstrap de 1.000 pentru simulare. Recalculează tabelul înainte de înghețare, fără a regla volumul după rezultatele principale.

### C13 — 72 de cazuri reprezintă un compromis rezonabil, nu o garanție a verdictului
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §2.4 și §5; `rezultate/simulare_volum.md`. La 72 de cazuri, scenariul A − C plauzibil a produs 400/400 verdicte în favoarea C; egalitatea aproape de plafon, 373/400 verdicte de echivalență; D − C aproape egale, 307/400; Ap − A nominal +10 pp, doar 121/400 verdicte în favoarea Ap. Nici la 96 de cazuri, Ap − A nu devine convingătoare la pragul nominal simulat.

**Corectură:** acceptă 72 de cazuri și trei repetări ca volum de bază, sub rezerva recalibrării simulării C12 și a bugetului confirmat. Păstrează 72 drept unități de analiză, nu 216 observații independente. Nu promite că Ap − A va fi rezolvată. Un verdict neconcludent este publicabil. Cele 400/400 simulări nu reprezintă certitudine asupra rezultatului experimentului.

## 5. Regulile de verdict și datele lipsă

### C14 — Pragul practic de 10 pp și diferența nenulă sunt două afirmații distincte
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §1, §2.3 și §6.2; `scripts/statistica.py`, `verdict`. Regula de superioritate cere interval strict de aceeași parte a lui zero și estimare de cel puțin 10 pp în modul. De exemplu, −12 pp cu IC [−21, −3] produce verdict C mai bun, dar nu demonstrează o pierdere reală de cel puțin 10 pp. Protocolul §6.2 recunoaște explicit această distincție, dar recomandarea practică din §1 este mai categorică. Cele trei comparații confirmatorii au intervale individuale, fără ajustare pentru multiplicitate.

**Corectură:** păstrează regulile actuale, explicit simetrice, dar folosește formularea „diferență susținută, cu estimarea la pragul practic sau peste el”. Rezervă afirmația „efect real mai mare de 10 pp” pentru un interval complet dincolo de prag. Echivalența cere interval strict în marja ±10 pp; neconcludent nu înseamnă echivalent. Păstrează A − C drept singurul verdict principal și califică intervalele secundare drept individuale, fără afirmație de control global al erorii. Orice recomandare privind costul sau discreția trebuie susținută de costurile și volumul informației efectiv transmise, nu numai de scor.

### C15 — Infrastructura poate schimba compoziția perechilor analizate
**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md` §2.4, §4.6 și §6.3; `scripts/statistica.py`, `scor_pe_caz`, `diferente`, `bootstrap`. Sunt excluse repetările invalide definitiv și condițiile neaplicabile. Perechile pot avea număr diferit de repetări; bootstrapul trage cazuri planificate și ignoră cazurile fără valoare. Pragul de 5% este formulat pe etapă, ceea ce poate ascunde concentrarea erorilor într-un braț sau strat. Un verdict este posibil chiar pe puține perechi.

**Corectură:** raportează numitorii planificați și valizi pe condiție, caz și strat, inclusiv neaplicabilele din cauza executorului. Folosește o sensibilitate conservatoare pe toate repetările planificate, atribuind succes/eșec datelor lipsă în sensul cel mai favorabil și cel mai nefavorabil diferenței. Dacă verdictul se schimbă sau pierderile depășesc 5% într-o condiție confirmatorie, marchează concluzia ca afectată de infrastructură, fără recomandare fermă. Păstrează analiza pe caz ca principală; nu transforma automat erorile de infrastructură în erori ale modelului.

## 6. Pilot, plafon și mini-pilot

### C16 — Mini-pilotul nu impune explicit trecerea din nou a criteriilor de plafon
**Gravitate: blocantă.**

**Dovadă:** `PROTOCOL.md` §7.3–7.5 și §8. Pilotul declanșează reformularea sau oprirea dacă E este sub 85%, C sub 80%, Z cel puțin 50% ori A și C ambele cel puțin 95%. Mini-pilotul permite păstrarea corecturii sau revenirea la materialul anterior dacă diferența este de cel puțin 20 pp, dar nu impune explicit reevaluarea obligatorie a criteriului care a motivat corectura. Înghețarea verifică finalizarea pilotului, nu declară explicit trecerea porții de validitate. La opt cazuri și o repetare, fiecare răspuns schimbă scorul cu 12,5 pp; comparația cu trei repetări pe caz este zgomotoasă.

**Corectură:** separă două porți. (1) E/C insuficiente și Z ridicat sunt semnale de validitate: dacă au declanșat corectura, versiunea finală trebuie să treacă din nou pragurile; dacă nu le trece, oprește experimentul, fără o nouă corectură și fără revenire la o versiune deja respinsă. (2) A și C ambele peste 95% nu invalidează măsura: echivalența poate fi rezultatul informativ prevăzut de Q58. Nu modifica materialul numai fiindcă A funcționează bine. Dacă mini-pilotul schimbă materialul pentru o problemă de validitate, folosește aceleași opt cazuri și trei repetări pentru comparabilitatea porții. Pentru o simplă corectură de format, o repetare poate fi suficientă ca verificare tehnică, fără verdict statistic. Pragul de 20 pp este un semnal descriptiv, nu dovadă a unui efect al corecturii. Înghețarea trebuie să verifice rezultatul porții, nu doar existența raportului.

### C17 — Pilotul are acoperire incompletă a markerilor și praguri instabile
**Gravitate: importantă.**

**Dovadă:** `scripts/construieste_date.py`, `PILOT`, `construieste_set`; `data/cazuri_pilot.json`; `PROTOCOL.md` §7.1–7.3. Cele opt cazuri acoperă șapte dintre cele 12 tipuri de cauză; W_PORT apare de două ori. Lipsesc W_OOM, W_DISK, W_LIB, J_TOKEN și J_TMP ca dovezi critice. La 24 de răspunsuri valide, E trebuie să obțină minimum 21, C minimum 20, iar Z declanșează pragul de 50% la 12. Aceste praguri sunt porți operaționale pe un set mic, nu estimări precise ale performanței generale.

**Corectură:** păstrează opt cazuri de pilot dacă timpul și costul sunt constrângătoare; verifică separat toate cele 12 tipuri de markeri prin exemple de text pozitiv, negativ, parafrazat și contradictoriu, înainte de pilot. Raportează scorurile pilotului cu numărători și numitori, pentru Sonnet, consilierul principal. Aplică pragurile pe datele valide, dar nu considera poarta trecută dacă infrastructura nu a permis un pilot adecvat. Fișa umană trebuie să separe acordul lexical de acordul semantic și să fie completată fără a vedea verdictul automat, înainte de comparație. Recomand verificarea de către autor, nu substituirea ei cu un alt LLM fără declararea limitării.

## 7. Decizia finală înainte de pilot

| Gravitate | Constatări | Acțiune |
|---|---|---|
| Blocantă | C02, C08, C16 | Corectare obligatorie înainte de pilot |
| Importantă | C01, C03–C07, C09–C15, C17 | Corectare sau limitare explicită, conform fiecărei constatări |
| Minoră | Nicio constatare separată | — |

**Ce aș păstra:** comparația principală A − C, aceleași istorii înghețate în toate condițiile, B/C/E/Z ca repere, D cu index, Ap și ApF, intervenția AD/AK cu interpretare restrânsă, analiza pereche pe caz, cele 72 de cazuri și cele trei repetări, sub rezerva simulării corectate. Nu este necesară o extindere a numărului de brațe.

**Ce trebuie făcut înainte de pilot:** validarea independentă a materialului (C02), redefinirea operațională a omisiunii și a subgrupului AD/AK (C08), corectarea regulilor de trecere și oprire (C16), plus amendamentele importante de mai sus, în special parserul și calibrarea simulării. Confirmarea volumului și a bugetului rămâne la autor: plafonul principal de 60 USD din §4.8 este distinct de estimarea inițială de aproximativ 10 USD din nota Q58 și nu include plafoanele separate ale pilotului și mini-pilotului.

**FAPT:** protocolul controlează starea transmisă, consilierul principal și regula de scorare. Izolează diagnosticul de executarea sfatului.

**INFERENȚĂ:** experimentul poate oferi o decizie utilă pentru proiectarea unui canal de consultare, pe acest tip de sarcină, după corecturile identificate. Nu este doar o replicare a lucrărilor descrise în a doua opinie, dar auditul de față nu repetă verificarea independentă a noutății.

**INCERTITUDINE:** nu știm dacă diferențele reale vor fi suficient de mari, dacă markerii aproximează fidel transmiterea dovezii sau dacă D va depăși reperul mecanic. Acestea nu sunt rezultate obținute, ci întrebări de măsurat.

**Verdict final: GO condiționat. În forma actuală: NO-GO pentru pornirea pilotului. După aplicarea corecturilor obligatorii și consemnarea deciziilor autorului, pilotul poate începe conform procesului stabilit.**
