# Audit independent pre-pilot — Q58: Ce trimite modelul mic consilierului?

**Data:** 9 decembrie 2026. **Repo:** `ovidiuboticiu/ce-trimite-modelul-mic`, commit `d71fa96`. **Verdict: NU PORNI PILOTUL în forma actuală; autorizabil după corecturile blocante și fixarea regulilor înaintea primului apel.** Nu recomand abandonarea experimentului și nu propun o a doua rundă de audit.

## 1. Concluzie generală

Designul este adecvat pentru compararea unor politici de transfer de informație, pe istorice sintetice comune, cu diagnosticul final drept rezultat. Nu identifică însă singur mecanismul pierderii de informație, nu măsoară calitatea sfatului în sens larg și nu reprezintă comportamentul unui agent care și-a produs propria traiectorie. Cele mai serioase probleme sunt validarea circulară a materialului, confundarea prezenței unui marker cu transmiterea dovezii (inclusiv în selecția AD/AK) și regulile pilotului care pot elimina tocmai un rezultat favorabil echivalenței.

Puncte solide: comparație principală explicită A−C; aceleași cazuri și același consilier în comparația principală; unitatea statistică este cazul, nu apelul; echilibru cauză × distanță; separarea pilotului de datele principale; scor determinist; prag simetric; abținerile și erorile modelelor nu sunt excluse ca infrastructură; limitările sintetice sunt deja recunoscute. Păstrez aceste alegeri.

## 2. Constatări și corecturi

### B1 — Validarea circulară a suficienței și necesității dovezii (BLOCANTĂ)

**Dovadă:** `PROTOCOL.md` §3.1, §3.6; `scripts/construieste_date.py`, `rezolvitor_reguli`; `teste/test_date.py`, `test_regula_materialului`; `scripts/repere_naive.py`, `p_corect`.

**FAPT:** rezolvitorul returnează `caz["corect"]` dacă un pas are metadată `tip == "critic"`, fără să interpreteze comanda, ieșirea sau runbook-ul. Reperul naiv folosește aceleași metadate pentru excluderi. Testul verifică astfel în mare măsură că generatorul și-a etichetat corect structura, nu că textul vizibil susține diagnosticul unic. 100% pentru C/E și 1/3 fără pasul critic sunt proprietăți ale modelului abstract de date, nu rezultate ale unui rezolvitor independent de text.

**Corectură:** implementați un verificator separat care primește numai sarcina, criteriile vizibile, comenzile și ieșirile; fără `tip`, `corect`, `critic`, `rivali`, `excluse`. Pentru fiecare dintre cele 80 de cazuri verificați: C și E identifică exact cauza așteptată; istoricul fără pasul critic lasă trei cauze compatibile; Z nu exclude nicio cauză. Pentru D testați separat indexul fără ieșiri. Adăugați contraexemple prin înlocuirea valorii anormale cu una normală și invers. Dacă nu se construiește parserul semantic complet, faceți verificare textuală explicită pe toate cele 12 șabloane și pe instanțele generate, iar testul actual redenumiți-l verificare structurală. Nu prezentați proprietatea semantică drept demonstrată de testul actual.

### B2 — Markerul strict este tratat drept dovadă semantică și selectează intervenția (BLOCANTĂ)

**Dovadă:** `PROTOCOL.md` §2.1–2.2, §3.4–3.5, §4.5, §7.2, §11; `scripts/oracol.py`, `contine_marker`, `evalueaza_mesaj`; `scripts/domeniu.py`, `markeri`; `scripts/prompturi.py`, `primit` (AD/AK).

**FAPT:** detectorul folosește `any(re.search(...))`. `W_DISK` acceptă `100%` sau valoarea disponibilă; `W_LIB` acceptă `3.0`; `W_OOM` acceptă expresia generică `out of memory: killed`; `J_ENC` acceptă `utf-16`. Unele valori nu sunt unice pe caz (de exemplu `total 0`, `100%`, `UTF-16`). „Discul /var era complet plin” poate transmite informația decisivă fără marker; „nu am văzut 100%” poate conține markerul fără a transmite dovada. AD și AK se planifică numai când markerul lipsește. Astfel, o clasificare greșită schimbă populația intervenției, nu doar un tabel descriptiv.

**Corectură:** păstrați scorul automat ca `marker_literal_prezent`, nu ca omisiune semantică. Adăugați o rubrică separată: dovadă factuală fidelă (exactă sau parafrazată); doar ipoteză/diagnostic fără observație; dovadă contrazisă/inventată; dovadă absentă; ambiguu. Autorul codifică mesajele A înainte de rezultatele consilierului, cu runbook și pasul critic, dar fără predicțiile detectorului. Recomand AD/AK pe mesajele fără dovadă factuală fidelă, cu selecția înghețată înaintea etapei consilierului; alternativ mențineți automatizarea și numiți explicit estimandul „efectul atașării pe mesajele fără marker”, fără concluzii despre omisiunea semantică. Raportați matricea de confuzie a detectorului și numitorii. Verificați negațiile, citatele, valorile greșite și parafrazele. Nu este necesar un evaluator LLM în bucla confirmatorie.

### B3 — Poarta A/C de plafon și mini-pilotul selectează rezultatele (BLOCANTĂ)

**Dovadă:** `PROTOCOL.md` §1 (echivalența este rezultat acceptabil), §7.3–7.5, §8. Pilot: 8 cazuri × 3; mini-pilot: aceleași 8 cazuri × 1.

**FAPT:** A și C ≥95% declanșează reformularea sau oprirea. La 24 răspunsuri valide per condiție acest prag înseamnă ≥23 corecte. Dacă ambele politici funcționează, regula poate elimina tocmai rezultatul util care ar susține echivalența. Mini-pilotul compară proporții cu precizii diferite; 2 rezultate din 8 înseamnă 25 pp. Pragul de 20 pp în oricare dintre numeroasele condiții are probabilitate apreciabilă de alarmă din fluctuații. Alegerea păstrează/revine după scoruri nu este verificare tehnică și poate reveni la un text cu defect deja cunoscut.

**Corectură:** A și C ridicate devin avertisment descriptiv, nu motiv de schimbare a materialului. Păstrați analiza principală dacă instrumentul este valid. E/C mici ori Z mare declanșează inspecția defectelor, nu concluzii automate; pe numitorul 24: E sub 85% = cel mult 20; C sub 80% = cel mult 19; Z ≥50% = cel puțin 12. Definiți explicit pragurile pentru Sonnet, numitorii și repetările valide. Mini-pilotul verifică dacă problema concretă corectată a dispărut, fără alegerea variantei cu scor mai convenabil; ≥20 pp rămâne avertisment, nu selector. Acceptați corectura dacă remediază defectul și trece criteriile tehnice prestabilite; altfel opriți experimentul/condiția afectată după reguli fixate înainte. Nu reveniți la material invalid. Nu adăugați încă o corectură.

### I1 — Diagnosticul corect nu este echivalent cu sfatul corect (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §1, §3.4; `scripts/prompturi.py`, `INSTR_RASPUNS`; `scripts/oracol.py`, `evalueaza_consilier`; `README.md`, rezumat; `triere-cercetare/INTREBARI.md`, Q58.

**FAPT:** consilierul produce `cause` și `advice`, dar oracolul punctează numai eticheta. Un diagnostic corect cu o acțiune greșită sau periculoasă este succes. Un diagnostic ghicit corect este de asemenea succes. UNKNOWN este încurajat când informația nu identifică problema, dar punctat ca eșec.

**Corectură:** păstrați rezultatul primar, redenumit „rata identificării corecte a cauzei, cu abținerile și formatul invalid tratate ca eșec al canalului”. În raport evitați echivalarea cu sfatul util, adevărul justificat sau succesul agentului. Raportați separat corecte/greșite/UNKNOWN/fără format și, descriptiv, corectitudinea dintre răspunsurile neabținute. Pe eșantionul uman deja prevăzut verificați și dacă explicația este susținută de ce a primit modelul și dacă `advice` este compatibil cu diagnosticul; fără a transforma această măsură în rezultat primar.

### I2 — Traiectorii fabricate și premisă de blocaj artificială (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §1, §3.1, §3.3, §11; `scripts/prompturi.py`, `mesaje_executor`, `INSTR_MESAJ`, `INSTR_SELECTIE`; `scripts/construieste_date.py`, `construieste_caz`.

**FAPT:** istoricul este atribuit modelului în rolul `assistant`, dar acesta nu l-a generat. Comenzile și rezultatele nu conțin raționamente sau ipoteze proprii. Ultima instrucțiune spune că agentul nu a găsit cauza, chiar dacă runbook-ul și o ieșire o fac explicită. Poate induce omiterea concluziei, cererea de clarificări sau o premisă falsă.

**Corectură:** înainte de pilot folosiți o formulare neutră, comună ambelor instrucțiuni: „Your step budget has ended. A consultation is required now, even if you have a likely diagnosis.” Păstrați diferența mesaj/selecție. Precizați peste tot că este un test de handoff din istorice sintetice atribuite, nu al consultării spontane de către un agent real. Nu cereți generarea de traiectorii reale în acest experiment; rămâne limită externă.

### I3 — Runbook-ul transformă sarcina într-un test de transfer al unei observații decisive (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §3.1, §3.6, §11; `scripts/domeniu.py`, `FAMILII`, `NOTA_RUNBOOK`; `scripts/prompturi.py`, `runbook`.

**FAPT:** criterii precum portul 5432, discul sub 98%, biblioteca 2.x și avertismentele declarate inofensive fac diagnosticul aproape mecanic după observarea pasului critic. E și C pot satura. În plus, nu toate șabloanele au aceeași saliență: „Out of memory: Killed process” e mult mai explicit decât o dată de expirare sau o coloană absentă.

**Corectură:** păstrați această simplificare ca alegere de control; nu o schimbați pentru a forța diferențe. Publicați rezultatele pe cauze și familii, pe lângă distanță, cu numitori; nu generalizați la integrarea mai multor dovezi, diagnosticul ambiguu sau contexte lungi. E/C sunt repere logice, nu plafon empiric garantat. Definiți distanța drept număr de pași (nu tokeni); consemnați și distanța în caractere/tokeni dacă este disponibilă.

### I4 — D este un canal cu index privilegiat, nu efectul izolat al dialogului (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.1, §3.6, §11; `scripts/prompturi.py`, `index_comenzi`, `INSTR_D`; `scripts/repere_naive.py`, `D_cere_3_din_verificarile_din_runbook`.

**FAPT:** D primește comanda tuturor celor 14 pași, ultimul pas brut și până la 3 ieșiri suplimentare, în maximum 5 ture. Patru verificări corespund cauzelor din runbook, una fiind critică. Reperul uniform între acestea este 3/4 + (1/4) × (1/3) = 83,3%, dacă receptorul nu exploatează regula generatorului. Dacă ar ști că exact una dintre cele patru verificări e critică, trei rezultate normale ar identifica a patra cauză, chiar fără ieșirea ei. Pozițiile posibile ale dovezii sunt și ele restrânse prin generator.

**Corectură:** mențineți D ca politică completă și denumiți-o „index comenzi + acces interactiv la maximum trei pași”. Raportați pas critic cerut/primit, număr cereri/ture, răspunsuri corecte fără dovada returnată și cost cumulat. Adăugați un reper mecanic folosind doar potrivirea comenzilor vizibile, fără metadate; documentați presupunerea ignorării structurii ascunse. Fără D-orb sau un braț cu index dar fără interacțiune, nu afirmați că interactivitatea în sine a produs efectul. Nu solicit un braț API suplimentar.

### I5 — Comparațiile sunt între politici întregi, nu ablații ale unui mecanism unic (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.1–2.2; `scripts/prompturi.py`, `INSTR_SELECTIE`, `primit`, `mesaj_consilier`; Q58 din `INTREBARI.md`.

**FAPT:** A/C diferă prin sursă, volum, conținut, formă, încadrare și proveniență declarată (junior vs harness). Ap/A provin din apeluri distincte, iar Ap cere și ipoteză, chiar dacă aceasta nu ajunge la consilier. B este o fereastră fixă; Ap este selecție adaptivă a executorului, nu pachet determinist. ApF/Ap izolează adăugarea textului ipotezei la receptor, nu procesul formării ipotezei. D are și instrucțiuni suplimentare. ApS este selectat de același tip de model folosit drept consilier, însă etichetat tot „junior”.

**Corectură:** păstrați A−C ca efect total al politicii implementate. Prezentați B ca pachet fix și Ap ca pachet structurat cu selecție de model. Nu atribuiți Ap−A exclusiv fidelității textului; ApF−Ap este efectul atașării ipotezei, inclusiv tokenii suplimentari. Precizați proveniența și posibilitatea de conformare/încredere diferită. Pentru ApS−Ap nu pretindeți separarea capacității curatorului de compatibilitatea cu receptorul.

### I6 — Încadrarea măsurată prin cuvinte nu identifică ipoteza afirmată (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §3.4, §7.2; `scripts/oracol.py`, `cauze_numite`, `incadrare`; `scripts/domeniu.py`, `cuvinte`.

**FAPT:** termeni precum `port`, `memory`, `version`, `missing` pot apărea în raportări ale verificărilor normale, negări și întrebări; etichetele C1–C6 sunt găsite cu regex sensibil la majuscule, spre deosebire de parserul diagnosticului. O ipoteză corectă cu un rival respins poate fi clasificată „mixtă”.

**Corectură:** redenumiți rezultatul automat „cauze menționate”; distingeți manual ipoteză afirmată, posibilitate, cauză exclusă și simplă mențiune. Folosiți în special propoziția `hypothesis` din Ap pentru această rubrică. Măsurați acordul pe categorii și nu interpretați frecvențele regex drept rate ale încadrării greșite.

### I7 — AD/AK sunt intervenții informative, dar nu demonstrează medierea (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.1–2.2, §4.5; `scripts/construieste_date.py`, alegerea `control`; `scripts/prompturi.py`, `primit`.

**FAPT:** atașarea unui pas autentic schimbă și autoritatea sursei, evidențierea, poziția finală și lungimea; AK selectează zgomot sau capcană după lungimea ieșirii în caractere, nu după întregul pas sau saliență. Un pas de control poate distrage, iar un mesaj A poate conține deja echivalentul semantic al pasului AD.

**Corectură:** folosiți pentru AK zgomot neutru, fără avertismente-capcană, cât mai apropiat în lungime totală, cu aceeași etichetă și poziție. Raportați dezechilibrul în lungime. Calculați A/AD/AK pe aceleași mesaje eligibile, apoi agregare pereche pe caz; indicați numărul de cazuri și mesaje. Interpretați AD−AK ca efect al adăugării dovezii față de atașarea unui control, nu ca procent din decalajul A−C cauzat de omisiune.

### I8 — Opus și Sonnet diferă prin regim de raționament și buget (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.1, §4.2, §4.8, §11.

**FAPT:** Sonnet folosește `between_tools`, efort medium, limită 1.000; Opus adaptive/low, limită 4.000; regimurile, costurile și trunchierea pot diferi. Nu este o comparație izolată a capacității modelului.

**Corectură:** păstrați Opus strict exploratoriu, comparați A−C în interiorul fiecărei configurații și eventual diferența dintre cele două efecte pe cazuri comune, etichetată „model + regim + buget”. Raportați tokenii de raționament disponibili, trunchierile și costul; dacă Opus rămâne cu o repetare, comparați descriptiv și pe o singură repetare Sonnet prestabilită. Nu interpretați un decalaj drept efect pur al raționamentului sau al mărimii modelului.

### I9 — Reperele naive sunt utile, dar unele au o populație sau o regulă diferită (IMPORTANTĂ)

**Dovadă:** `rezultate/repere_naive.md`; `PROTOCOL.md` §3.6; `scripts/repere_naive.py`, `repere`, `p_corect`.

**FAPT:** Z uniform =16,7%; eticheta majoritară 22,2% este aleasă retrospectiv din adevărul de referință; B=46,2%, Ap aleator=36,5%, D recență=46,6%, D verificări=83,3%. Reperul mecanic ghicește când informația nu decide, pe când promptul consilierului recomandă UNKNOWN. Ap aleator primește exact 3 pași, Ap real poate selecta mai puțini, iar A poate trimite observații din oricâți pași sau doar diagnosticul.

**Corectură:** numiți 22,2% reper retrospectiv, nu strategie deployabilă fără calibrare. Adăugați repere mecanice cu abținere și rate de selecție a dovezii: Ap aleator 3/14=21,4%, D verificări 3/4=75%, B exact 1/3 în ansamblul echilibrat pe distanțe. Pentru Ap raportați și reperul condiționat de numărul de pași efectiv selectați. Nu tratați 36,5% drept prag comparabil direct cu A; este doar reper contextual. B pe distanță reflectă și excluderile, nu numai recența. Recalculați reperele după orice schimbare a materialului.

### I10 — Simularea nu are mediile marginale declarate și este insuficientă la prag (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §5–6; `rezultate/simulare_volum.md`; `scripts/simulare_volum.py`, `simuleaza_set`, `SCENARII`, `main`.

**FAPT:** `sigm(logit(p)+u)` cu SD=1 nu are în general media p. Scenariile numite −8 pp sau +10 pp nu sunt calibrate pe diferența marginală. În plus, simularea implicită are 1.000 replici bootstrap, analiza finală 10.000; nu sunt literalmente identice. La 72: A−C plauzibil 400/400 favorizează C; nul la nivel înalt 373/400 echivalente; D aproape egal 307/400 echivalente; Ap−A +10 pp doar 121/400 favorizează Ap, 253/400 neconcludente. La 96, ultimul scenariu este 110/400, nu o îmbunătățire clară. O regulă care cere estimarea ≥10 pp are probabilitate asimptotică de circa 50% la un efect exact de 10 pp, nu putere apropiată de 100%; dacă efectul marginal este sub prag, probabilitatea tinde spre zero.

**Corectură:** calibrați interceptul logit pentru media marginală dorită sau raportați explicit mediile marginale efective. Simulați efecte −20, −15, −10, −5, 0, +5, +10, +15, +20 pp în câteva scenarii relevante, inclusiv egalitate la acuratețe moderată, variație/coroborare diferită și efecte ale cauzei. Folosiți aceeași analiză sau declarați aproximarea celor 1.000 replici, cu verificare la 10.000 lângă prag. Nu este nevoie de apeluri API. Păstrați 72 cazuri și 3 repetări dacă proiecția bugetară trece; Ap−A rămâne secundară cu putere redusă sau devine descriptivă înainte de pilot. Nu promiteți echivalență la orice rată de bază.

### I11 — Reguli de verdict, multiplicitate și intervale la plafon (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.3–2.4, §5–6, §7.3.

**FAPT:** echivalența cere IC95% complet în (−10,+10), superioritatea cere IC care exclude 0 plus estimare ≥10 pp în direcția respectivă. Protocolul declară corect că aceasta nu dovedește efect real ≥10 pp. Trei teste confirmatorii fără ajustare sunt interpretate separat; dacă toate devin o singură afirmație de succes, eroarea globală nu mai este controlată. Bootstrapul percentil poate degenera la [0,0] dacă toate diferențele observate sunt zero, inclusiv la plafon.

**Corectură:** mențineți simetria și regula primară; formulați verdictul de superioritate „diferență detectabilă, estimare de cel puțin 10 pp”, nu „efect demonstrat peste prag”. Tratați D−C și Ap−A drept confirmatorii secundare nominale fără afirmație globală, ori aplicați ajustare Holm pentru familia secundară înainte de pilot. Pentru diferențe fără variație sau aproape de frontieră, predefiniți o verificare conservatoare a intervalului (de exemplu, IC simultane pentru proporțiile pe caz ale fiecărei condiții, ori analiză de sensibilitate cu metodă adecvată datelor pereche); dacă intervalul degenerat este singurul temei, nu certificați echivalența generalizabilă. Precizați că inferența se referă la populația sintetică reprezentată, condiționat de cele 12 șabloane.

### I12 — Excluderile și pragul de infrastructură pot modifica perechile (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §2.4, §4.6, §6.3.

**FAPT:** analiza acceptă câte o repetare validă în fiecare condiție. Dacă un executor e invalid, A poate fi neaplicabilă, dar C rămâne validă. Un prag de 5% la nivel de etapă poate ascunde concentrarea erorilor într-un braț sau cazuri. „Niciun caz nu se exclude” nu înseamnă că toate perechile intră efectiv în estimare.

**Corectură:** raportați cazurile și repetările planificate/valide/pereche, per condiție și strat, inclusiv neaplicabile. Predefiniți o poartă pe contrastul principal: dacă peste 5% dintre repetările planificate ale oricăruia dintre brațe lipsesc definitiv sau se pierd peste 5% dintre cazurile pereche, marcați verdictul afectat de infrastructură, fără concluzie de alegere a canalului. Adăugați sensibilitate pe perechi complete și limite pesimist/optimist pentru lipsuri; nu transformați erorile de format ale modelului în lipsuri.

### I13 — Pilotul nu garantează acoperirea șabloanelor și verificarea semantică independentă (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §7.1–7.2, §9, §12; `scripts/construieste_date.py`, `PILOT`, `construieste_set`.

**FAPT:** 8 cazuri sunt alese din 12 cauze; cel puțin patru șabloane nu pot fi testate ca dovezi critice, iar selecția aleatoare poate repeta cauze. Fișa cere acord da/nu cu oracolul, ceea ce poate ancora cititorul; nu definește performanța minimă acceptabilă a markerului/parserului.

**Corectură:** păstrați pilotul API de 8 cazuri dacă bugetul o cere; înaintea lui testați offline toate cele 12 cauze cu exemple pozitive, negative și parafraze/negații. Pentru verificarea umană întâi verdict independent, apoi afișarea verdictului automat; raport pe tip de eroare, nu doar acord agregat. Pentru parserul diagnosticului cereți zero dezacorduri de extragere pe eșantionul verificat după corectură; pentru detectorul automat raportați precizie și sensibilitate semantică (fără a pretinde că este semantic dacă a fost păstrat ca marker literal). Dacă selecția AD/AK e semantică, verificați toate mesajele eligibile înainte de consilier.

### I14 — Parserul nu garantează ultimul obiect și schema promisă (IMPORTANTĂ)

**Dovadă:** `scripts/oracol.py`, `obiecte_json`, `evalueaza_consilier`, `evalueaza_selectie`, `cerere_d`; `scripts/prompturi.py`, `INSTR_RASPUNS`, `INSTR_SELECTIE`.

**FAPT:** parserul caută întâi blocurile fenced și apoi textul întreg, eliminând duplicate după egalitatea obiectelor. Exemplu: `{"cause":"C1"}` urmat de un bloc fenced `{"cause":"C2"}` produce lista C2, C1, astfel C1 poate fi considerat ultimul. Repetarea obiectului inițial după alt obiect poate fi și ea pierdută. Se acceptă `cause` fără `advice`, iar `format_ok` al selecției poate fi adevărat și pentru `steps` scalar sau ipoteză absentă.

**Corectură:** extrageți obiectele în ordinea poziției originale, fără deduplicare după conținut; testați exemplele. Pentru scorul principal păstrați parserul tolerant dacă este intenționat, dar separați `diagnostic_extras` de `schema_respectata`; definiți consecvent formatul în protocol. Distingerea dintre format invalid și diagnostic greșit trebuie să rămână identică între brațe. Este o constatare de instrument de măsură, nu un audit complet al execuției.

### I15 — Volumul local, costul și regula de rezervă (IMPORTANTĂ)

**Dovadă:** `PROTOCOL.md` §4.3, §4.8, §7.1, §12; `README.md`, pașii de rulare.

**FAPT:** 72×3×2 = 432 apeluri locale per executor, 864 total pentru doi executori, nu 864 per executor cum scrie §4.8. Sunt 216 apeluri de curator Sonnet. D poate avea mai multe apeluri pe episod; AD/AK au număr dependent de eligibilitate. Estimarea inițială Q58 era aproximativ 10 USD, designul actual estimează 35 USD fără marjă și plafon 60 USD pentru principal, plus plafoane 12 și 6 USD pentru pilot/mini-pilot (până la 78 USD în total, fără alte costuri neprecizate).

**Corectură:** corectați numărul local; calculați proiecția pe episod complet D, toate turele și tokenii retransmiși, curator, Opus și AD/AK cu scenariu maxim de eligibilitate, plus retries facturabile. Stabiliți plafon total autorizat, inclusiv repetiția generală dacă implică API. Rezerva Opus este adecvată; nu reduceți brațele confirmatorii pe baza rezultatelor. Dacă bugetul nu permite designul final, opriți înaintea principalului, nu interpretați un set trunchiat arbitrar.

### M1 — Afirmații prea categorice despre cost, confidențialitate și noutate (MINORĂ)

**Dovadă:** `PROTOCOL.md` §1, §3.2; `README.md`; `triere-cercetare/a_doua_opinie/Q58_a_doua_opinie_chatgpt_2026-12-09.md`, §2–8.

**FAPT:** sursa de context declară fenomenul parțial acoperit; materialul fictiv nu exclude familiaritatea cu tiparele. Mesajul A nu este garantat mai ieftin și nici mai discret: poate retransmite informație sensibilă sau adăuga text; D transmite comenzi, căi și mai multe cereri.

**Corectură:** folosiți „noutate parțială, combinație specifică de politici”; „cazuri noi generate, risc redus de memorare a instanțelor”, nu imposibilitate de contaminare. Costul este măsurabil; confidențialitatea nu este măsurată de tokeni. Formulați recomandarea condiționat de costul efectiv, acuratețea absolută și politica datelor. Echivalența între două canale slabe nu justifică automat adoptarea unuia.

## 3. Decizia de pre-pilot

| Gravitate | Număr | Tratament |
|---|---:|---|
| Blocantă | 3 | B1–B3: rezolvate înainte de pilot |
| Importantă | 15 | I1–I15: corecturi proporționale, inclusiv limitări și reguli fixate înainte de pilot |
| Minoră | 1 | M1: formulări și interpretare |

Recomand păstrarea celor 72 de cazuri, 3 repetări, a perechilor pe caz, a condițiilor și a contrastului principal A−C. Nu recomand creșterea automată a volumului, brațe suplimentare sau traiectorii reale acum. Corecțiile propuse sunt în mare parte documentare, de verificare offline și analiză; eventuala codificare umană a A adaugă muncă, nu apeluri API. Deciziile finale de adoptare și plafon rămân ale autorului.

**Condiție de autorizare:** verificarea semantică a materialului; separarea markerului de dovada semantică și fixarea eligibilității AD/AK; eliminarea selecției după scoruri din porțile pilotului; remedierea parserului; corectarea simulării și bugetului; fixarea rubricilor, interpretărilor și criteriilor înainte de pilot. Aceasta este o listă de implementare, nu cerere pentru încă un audit.

**Întrebarea pe care o poate răspunde experimentul:** pe istorice sintetice de diagnostic Linux cu o singură observație decisivă și runbook comun, cât se schimbă rata identificării corecte a cauzei de către Sonnet dacă primește mesajul compus de Qwen3.5 4B, comparativ cu transferul automat integral al comenzilor și ieșirilor? D, B și Ap extind utilitatea ca politici alternative; AD/AK și ApF pot informa despre mecanisme, în limitele designului.

**INFERENȚĂ:** experimentul merită făcut; nu este doar o demonstrație a faptului că modelele mici omit informații. Poate decide o politică de transfer pentru o clasă restrânsă de sarcini. Dar dacă A pierde, nu este demonstrat automat că modelul mic a omis dovada; iar dacă A și C sunt echivalente, acesta este un rezultat legitim, nu un eșec al experimentului.

## 4. Surse și limite ale auditului

Am citit fișierele solicitate la [commitul d71fa96](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/tree/d71fa96): `PROTOCOL.md`, `README.md`, `scripts/prompturi.py`, `scripts/domeniu.py`, `scripts/construieste_date.py`, `scripts/oracol.py`, `rezultate/repere_naive.md`, `rezultate/simulare_volum.md`. Suplimentar am inspectat `scripts/simulare_volum.py`, `scripts/repere_naive.py`, `teste/test_date.py`, la același commit. Context: [INTREBARI.md, Q58](https://github.com/ovidiuboticiu/triere-cercetare/blob/main/INTREBARI.md) (blob `b27e2902ad9f4c252440ea9a80a9e6ae9b4a07b6`) și [a doua opinie Q58](https://github.com/ovidiuboticiu/triere-cercetare/blob/main/a_doua_opinie/Q58_a_doua_opinie_chatgpt_2026-12-09.md), citite din ramura implicită deoarece nu a fost indicat un commit pentru repo-ul contextual.

Audit static al designului și al instrumentelor de măsură. Nu am rulat generatorul, testele, simularea sau modelele, nu am verificat individual toate cele 80 de instanțe și nu am auditat integral scripturile de execuție, statistică ori înghețare (acestea aparțin auditului tehnic). Nu am reverificat literatura sau tarifele API din context. Nu am modificat repo-ul. Corecturile și prioritățile sunt recomandări de auditor, nu decizii aprobate de autor.
