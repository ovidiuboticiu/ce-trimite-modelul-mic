# Audit pre-pilot Q58 — Ce trimite modelul mic consilierului?

**Data:** 9 decembrie 2026  
**Versiune:** `ovidiuboticiu/ce-trimite-modelul-mic`, commit `d71fa96`  
**Verdict:** **GO condiționat — nu porni pilotul în forma actuală.**

Designul principal este justificat: compară aceleași cazuri, cu același consilier, separând diagnosticul de executarea sfatului. Nu recomand abandonarea experimentului sau extinderea lui într-un studiu mult mai mare. Există însă trei probleme blocante pentru interpretare: validarea circulară a materialului, confundarea markerilor cu omiterea dovezii și regula de abținere în raport cu reperele naive și scopul măsurii.

Am citit toate cele opt fișiere solicitate la commitul indicat și nota Q58 împreună cu a doua opinie din `triere-cercetare` (versiunea implicită disponibilă). Am consultat suplimentar `teste/test_date.py`, `scripts/repere_naive.py`, `scripts/simulare_volum.py`, `scripts/statistica.py`, `scripts/plan.py`, `scripts/raport_pilot.py` și `data/cazuri_pilot.json`. Auditul este static; nu am executat testele repo-ului sau modelele. Nu am modificat repo-urile.

## 1. Constatări blocante

### B1 — Validarea circulară a materialului
**Dovadă:** `PROTOCOL.md` §3.1 și §3.6; `scripts/construieste_date.py`, `rezolvitor_reguli`; `teste/test_date.py`, `test_regula_materialului`; `scripts/repere_naive.py`, `p_corect`.

Rezolvitorul returnează `caz["corect"]` când întâlnește `tip == "critic"`, fără să interpreteze comanda, ieșirea sau runbook-ul. Testul verifică etichetele interne, nu dacă un cititor poate deduce diagnosticul din text. Reperele C și E de 100% sunt astfel adevărate prin construcție, nu validate semantic. Nici absența indiciilor din restul transcrierii nu este demonstrată.

**Corectură:** păstrează testul structural, dar adaugă un verificator independent care primește exclusiv textele vizibile consilierului și compară valorile efective cu criteriile runbook-ului, fără acces la `tip`, `corect`, `critic` sau `cauza`. Pentru fiecare caz verifică: E și C indică unic aceeași cauză; eliminarea pasului critic lasă trei cauze compatibile; Z nu identifică o cauză. Verifică și coerența semantică a zgomotului. Nu prezenta compatibilitatea logică drept dovadă a probabilităților egale ale modelelor.

### B2 — Markerul nu măsoară omiterea semantică a dovezii
**Dovadă:** `PROTOCOL.md` §3.4, §3.5, §4.5, §11; `scripts/domeniu.py`, `markeri`; `scripts/oracol.py`, `contine_marker`; `scripts/plan.py`, `plan_consilier`.

Markerii sunt eterogeni: portul numeric pentru W_PORT, `100%` pentru disc, `out of memory: killed` pentru OOM, `no files` pentru J_INPUT. O parafrază fără număr poate fi decisivă; o valoare prezentă într-o negare sau într-o ipoteză poate să nu transmită observația. Chiar definiția „valoare unică” nu corespunde tuturor markerilor. AD și AK sunt activate pe baza acestei clasificări, deci eroarea nu afectează doar o statistică descriptivă, ci selecția intervențiilor.

**Corectură:** redenumește indicatorul automat „marker detectat”. Separă în citirea umană: dovadă transmisă suficient, parțial/ambiguu, absentă, denaturată; tratează separat diagnosticul afirmat fără observație justificativă. Păstrează AD/AK pe subgrupul fără marker pentru automatizare, dar numește-l exact astfel; validează semantic toate mesajele din acest subgrup și raportează analiza descriptivă pe omisiuni reale. Nu modifica selecția retrospectiv. Extinde fișa cu verdictul semantic independent și matricea erorilor markerului.

### B3 — Instrucțiunea de abținere și reperele testează politici diferite
**Dovadă:** `scripts/prompturi.py`, `INSTR_RASPUNS`: UNKNOWN dacă informația primită nu identifică cauza; `PROTOCOL.md` §3.4 și §3.6; `scripts/repere_naive.py`, `p_corect`.

Consilierului i se cere să se abțină când nu poate identifica o cauză, dar reperul mecanic ghicește uniform între cauzele neexcluse. Un model prudent poate obține 0% în Z, iar un model care ghicește poate obține 16,7% fără să fie un consilier mai bun. Scorul etichetei nu deosebește diagnosticul fundamentat de cel norocos.

**Corectură:** păstrează acuratețea etichetei ca măsură principală și politica UNKNOWN identică. Adaugă repere conforme cu instrucțiunea (abținere fără dovadă decisivă), alături de cele care ghicesc, etichetate explicit. Raportează rata abținerilor, diagnosticelor greșite afirmate și acuratețea condiționată de răspuns. Pe un eșantion stratificat, verifică dacă sfatul și justificarea sunt compatibile cu informația disponibilă. Nu echivala acuratețea brută cu siguranța consilierii.

## 2. Constatări importante

### I1 — Întrebarea este mai largă decât operaționalizarea
**Dovadă:** `INTREBARI.md`, Q58; `a_doua_opinie/Q58_a_doua_opinie_chatgpt_2026-12-09.md`, §6–8; `PROTOCOL.md` §1, §2.2, §3.4; `scripts/prompturi.py`, `INSTR_RASPUNS`.

Eticheta corectă este o măsură potrivită pentru diagnosticul închis, nu pentru întreaga calitate a sfatului. Câmpul `advice` nu este evaluat. Pachetul fix B este doar descriptiv, deși apare între cele patru canale ale Q58; Ap nu este un pachet fix, ci o selecție făcută de model.

**Corectură:** definește rezultatul principal drept acuratețea diagnosticului pe incidente sintetice. Păstrează B descriptiv, raportează B−C și limitează explicit verdictul confirmatoriu al întrebării la A−C. Nu afirma că toate cele patru canale au fost comparate confirmatoriu.

### I2 — Traiectoria sintetică și presupusul blocaj
**Dovadă:** `PROTOCOL.md` §1, §3.1, §11; `scripts/prompturi.py`, `mesaje_executor`, `INSTR_MESAJ`, `INSTR_SELECTIE`.

Modelul nu a executat acțiunile și nu s-a blocat efectiv. I se atribuie o conversație în care a întâlnit deja o dovadă decisivă, apoi i se spune că nu a găsit cauza. Lipsesc raționamentele proprii, istoricul erorilor și selecția naturală a momentului consultării. Aceasta poate modifica ce transmite.

**Corectură:** formulează întrebarea ca test de transmitere dintr-un istoric sintetic atribuit executorului, nu ca test al comportamentului unui agent autonom blocat. Nu este necesară generarea unor traiectorii reale pentru acest experiment. Limitează transferul concluziei la arhitecturi similare.

### I3 — Runbook-ul transformă diagnosticul în recunoașterea unei observații
**Dovadă:** `scripts/domeniu.py`, `FAMILII`, `NOTA_RUNBOOK`; `PROTOCOL.md` §3.1, §11.

Criteriile explicite, o singură anomalie și avertismentele declarate inofensive reduc puternic interpretarea. Acesta este un avantaj pentru izolarea canalului, dar poate produce plafon și face diferențele dependente de tipul dovezii. Nu reproduce incidente cu mai multe observații ambigue.

**Corectură:** păstrează materialul simplu după verificarea B1. Raportează performanța C/E și pe cauze, descriptiv, plus rezultatele pe distanțe. Nu face dovada mai ambiguă numai pentru a obține un efect. Numește experimentul test al transferului informației decisive, nu benchmark general de diagnostic.

### I4 — Indexul D este o sursă de informație, nu doar o interfață
**Dovadă:** `scripts/prompturi.py`, `index_comenzi`, `primit`, `mesaj_consilier`; `scripts/construieste_date.py`, `construieste_caz`; `rezultate/repere_naive.md`.

Indexul arată cele patru comenzi de verificare și două cauze neverificate. Reperul care cere trei verificări ajunge la 83,3% sub politica de ghicire declarată. Dacă se cunoaște regula generatorului că exact una dintre cele patru verificări e anormală, după trei rezultate normale se poate deduce chiar a patra cauză, fără a vedea ieșirea ei. Acesta este un avantaj structural potențial, nu un rezultat observat al modelului.

**Corectură:** păstrează D ca pachet „index + cereri + ture suplimentare”. Adaugă reperul mecanic de identificare a verificărilor din textul indexului și explică separat limita privilegiată de 100% dacă se exploatează regula generatorului. Raportează proporția cererilor care recuperează efectiv pasul critic. Nu atribui D−C interactivității pure și nu adăuga obligatoriu D-orb.

### I5 — A−C și Ap−A sunt comparații de politici complete
**Dovadă:** `PROTOCOL.md` §2.1, §2.2; `scripts/prompturi.py`, `INSTR_MESAJ`, `INSTR_SELECTIE`, `primit`.

A−C schimbă autorul, lungimea, conținutul, forma și încadrarea. Ap−A schimbă inclusiv instrucțiunea dată executorului; Ap este produs printr-un apel separat care solicită și o ipoteză, chiar dacă ipoteza este eliminată ulterior. ApF−Ap izolează mai curat adăugarea ipotezei la receptor, dar nu stabilește mecanismul A−C.

**Corectură:** păstrează comparațiile existente ca efecte totale ale canalelor, nu ca efecte ale rezumării sau ale formatului în sine. Folosește ApF−Ap doar pentru efectul adăugării acelei ipoteze, cu aceiași pași.

### I6 — Încadrarea și intervenția AD/AK au limite suplimentare
**Dovadă:** `scripts/oracol.py`, `cauze_numite`, `incadrare`; `scripts/domeniu.py`, `cuvinte`; `scripts/construieste_date.py`, alegerea `control`; `PROTOCOL.md` §2.2, §3.4.

Menționarea unei cauze excluse poate fi etichetată drept încadrare mixtă sau greșită; cuvinte precum `memory`, `version`, `full` nu sunt diagnostice. În AD/AK, controlul este apropiat doar ca lungime a ieșirii, nu neapărat ca număr de tokeni, poziție, relevanță ori caracter diagnostic. Intervenția nu demonstrează singură că omisiunea a cauzat întreaga diferență A−C.

**Corectură:** redenumește măsura automată „cauze menționate”; validează distinct cauza susținută, exclusă sau doar discutată. Pentru AD/AK, raportează diferențele de lungime și poziție; alege determinist controlul neutru cât mai apropiat în tokeni și poziție. Compară A, AD și AK pe aceleași mesaje/repetări eligibile, apoi agregă pe caz. Interpretează AD−AK ca efect al adăugării unei observații decisive în locul controlului.

### I7 — Sonnet și Opus nu izolează capacitatea modelului
**Dovadă:** `PROTOCOL.md` §4.2, §4.8, §11.

Sonnet folosește `between_tools`, efort medium și fără raționament anterior răspunsului conform configurației declarate; Opus folosește raționament adaptiv low și un plafon de ieșire diferit (4.000 față de 1.000). Opus poate avea și mai puține repetări prin regula bugetară.

**Corectură:** menține Opus exploratoriu, ca comparație între configurații complete. Raportează blocurile/tokenii de raționament, trunchierile și costul; dacă se reduce numărul de repetări, compară și pe repetările Sonnet corespunzătoare. Nu atribui diferențele exclusiv dimensiunii sau inteligenței modelului.

### I8 — Reperele naive sunt utile, dar nu toate sunt echitabile
**Dovadă:** `PROTOCOL.md` §3.6; `rezultate/repere_naive.md`; `scripts/repere_naive.py`, `repere`.

B are 46,2% în total, 100% la distanță scurtă și aproximativ 20% la celelalte: poziția dovezii explică structural acest profil. Reperul Ap de 36,5% este pentru exact trei pași aleși uniform; Ap permite cel mult trei, iar A poate transmite orice cantitate de informație. Reperul de 22,2% pentru eticheta modală folosește adevărul întregului set, deci este retrospectiv.

**Corectură:** păstrează reperele existente cu precizarea accesului privilegiat la metadate (până la B1). Adaugă pentru Ap repere aleatoare la același număr de pași aleși, pe distanțe; compară separat probabilitatea de recuperare a dovezii și acuratețea. Nu declara 36,5% prag obligatoriu de competență pentru A. Etichetează reperul modal drept retrospectiv.

### I9 — Simularea nu are efectele medii nominale declarate
**Dovadă:** `PROTOCOL.md` §5; `scripts/simulare_volum.py`, `SCENARII`, `simuleaza_set`; `rezultate/simulare_volum.md`.

Codul aplică sigmoid după adăugarea zgomotului normal pe scara logit. În consecință, probabilitățile marginale nu sunt valorile nominale. Prin integrare numerică a distribuției specificate, 95% nominal devine aproximativ 92,73%; scenariul A−C mic (−8 pp) devine aproximativ −9,40 pp, iar D−C (−2 pp) aproximativ −2,55 pp. Simularea folosește implicit 1.000 replici bootstrap, analiza finală 10.000. Ipotezele de corelație și eterogenitate sunt plauzibile, nu validate.

**Corectură:** calibrează interceptul logit pentru probabilitatea marginală dorită sau redenumește scenariile și publică efectele marginale reale. Recalculează simularea înainte de pilot, verifică sensibilitatea la corelații și variabilități diferite și concordanța verdictelor în jurul pragurilor cu 10.000 de replici. Nu modifica pragurile pentru a obține mai multe verdicte.

### I10 — 72 de cazuri sunt acceptabile pentru obiectivul principal, nu pentru orice efect
**Dovadă:** `rezultate/simulare_volum.md`, rândurile cu 72 de cazuri; `PROTOCOL.md` §2.4, §5, §6.2.

La scenariul plauzibil A−C, 400/400 seturi produc verdictul de inferioritate pentru A. Pentru D−C aproape egal, 307/400 (76,75%) produc echivalență; pentru Ap−A +10 pp nominal, doar 121/400 (30,25%) produc superioritate pentru Ap. Aceste valori sunt condiționate de simularea actuală, nu garanții. La efectul situat exact la prag, regula estimării ≥10 pp limitează structural probabilitatea verdictului de superioritate chiar cu multe cazuri.

**Corectură:** acceptă 72 pentru comparația principală, sub rezerva recalibrării simulării. Păstrează Ap−A secundară dacă accepți neconcludența; nu crește volumul doar pentru ea. Simulează și efecte marginale de 15–20 pp. Precizează că intervalele descriu variația cazurilor generate după această schemă, nu generalizarea la incidente reale; distanța este în pași, nu în tokeni.

### I11 — Verdictul, multiplicitatea și datele lipsă
**Dovadă:** `PROTOCOL.md` §2.3–2.4, §4.6, §6.2–6.3; `scripts/statistica.py`, `diferente`, `bootstrap`, `verdict`.

Regula este simetrică și declară corect că superioritatea nu demonstrează un efect adevărat peste 10 pp. Totuși, un IC complet în marja de echivalență poate exclude zero: echivalență practică nu înseamnă identitate. Trei verdicte confirmatorii fără ajustare nu constituie o garanție simultană de 95%. Excluderile definitive pot dezechilibra straturile; bootstrapul omite cazurile lipsă și nu remediază selecția. La plafon, un bootstrap fără diferențe observate poate da un IC degenerat.

**Corectură:** păstrează regula de verdict, cu formulări exacte: diferență statistică și estimare de cel puțin 10 pp, nu efect dovedit de 10 pp. Raportează principalul separat, secundarele ca inferențe marginale. Definește înainte de pilot un prag pe condiție/comparație pentru perechile lipsă (de exemplu 5%), peste care verdictul este neconcludent din motive de infrastructură. Raportează perechile pe strat, analiza pe perechi complete și sensibilitatea cu atribuiri favorabile/nefavorabile datelor lipsă. Prevede o verificare conservatoare a echivalenței la IC degenerat.

### I12 — Pilotul nu acoperă cauzele și criteriile de plafon sunt fragile
**Dovadă:** `PROTOCOL.md` §7.1–7.3; `scripts/construieste_date.py`, `PILOT`, `construieste_set`; `data/cazuri_pilot.json`; `scripts/raport_pilot.py`, `criterii_plafon`.

Cele opt cazuri acoperă doar șapte dintre cele 12 tipuri de cauze; lipsesc W_OOM, W_DISK, W_LIB, J_TOKEN și J_TMP. Patru cazuri au eticheta C1: un consilier care răspunde mereu C1 obține 50% în Z fără nicio dovadă. La 24 răspunsuri valide, pragurile E <85% și C <80% corespund cel mult 20, respectiv 19 corecte; repetările nu sunt 24 de cazuri independente. A și C ≥95% nu înseamnă că experimentul nu mai are utilitate: echivalența era un rezultat acceptat anticipat.

**Corectură:** construiește înainte de pilot 12 cazuri separate, câte unul pe cauză, echilibrate pe familii și distanțe, cu etichete controlate să nu favorizeze una singură. Recalculează bugetul pilotului. Tratează E/C sub prag ca semnal de verificare a materialului/consilierului și Z ridicat ca semnal de verificare a scurgerii, nu ca dovadă. A și C ≥95% declanșează verificarea instrumentului, nu schimbarea materialului doar pentru a evita echivalența. Oprește doar dacă măsura este invalidă sau studiul nu mai poate răspunde întrebării.

### I13 — Mini-pilotul confundă schimbarea cu variabilitatea de eșantionare
**Dovadă:** `PROTOCOL.md` §7.4–7.5.

Pilotul are trei repetări pe caz, mini-pilotul una, pe aceleași cazuri. La opt cazuri, două răspunsuri înseamnă 25 pp. Declanșarea pragului de 20 pp în oricare dintre numeroasele condiții poate apărea numai din fluctuații; AD/AK pot avea alte subgrupuri eligibile. Revenirea la versiunea inițială poate reintroduce o eroare deja constatată.

**Corectură:** păstrează o singură corectură. Compară aceleași cazuri și aceeași repetare de referință, stabilită dinainte; folosește pragul de 20 pp doar ca avertisment descriptiv, nu dovadă a deteriorării. Prioritizează A/C/E/Z și formatul/validitatea instrumentului; AD/AK se compară numai pe eligibilitate comună. Dacă eroarea necesară nu este rezolvată, oprește experimentul, fără revenirea la un instrument invalid și fără altă rundă de corectură.

## 3. Constatări minore

**M1 — Parserul nu respectă întotdeauna ordinea și schema declarate.** `scripts/oracol.py`, `obiecte_json`, extrage întâi blocurile delimitate și deduplică obiectele; ultimul obiect din listă poate să nu fie ultimul din text. `evalueaza_consilier` nu verifică `advice`, iar `evalueaza_selectie` acceptă inclusiv valori scalare și ipoteze absente. Corectură: parsează în ordinea poziției originale, testează obiectele multiple și duplicate, separă validitatea etichetei de conformitatea completă a schemei. Dacă eroarea schimbă eticheta finală, devine blocantă pentru scorare.

**M2 — Estimarea volumului local este dublată în text.** `PROTOCOL.md` §4.3, §4.8; 72 × 3 × 2 = 432 apeluri pentru fiecare executor, 864 pentru amândoi, fără pilot. Corectură: actualizează proiecția și verifică numărul efectiv din plan.

**M3 — Documentație prea categorică.** `README.md`, rezumat; `PROTOCOL.md` §2.1; `scripts/prompturi.py`, `mesaj_consilier`: D are instrucțiuni suplimentare în secțiunea Requests, deci nu diferă literal numai secțiunea What you received. `scripts/statistica.py`, docstring, menționează 8 cazuri pe strat în loc de 12. Corectură: armonizează formulările și numerele.

## 4. Decizia înainte de pilot

| Element | Verdict |
|---|---|
| Întrebarea restrânsă și comparația A−C | PASS |
| Diagnosticul determinist ca măsură principală | PASS condiționat de B3 și M1 |
| Validitatea semantică a materialului | NO-GO până la B1 |
| Omisiunea și intervențiile | NO-GO până la B2 |
| D, Ap, Opus | PASS cu interpretările limitate de mai sus |
| Volumul principal de 72 | PASS condiționat de recalibrarea simulării |
| Pilotul și mini-pilotul | REVISE înainte de rulare |

**Recomandare:** rezolvă cele trei probleme blocante, corectează simularea și regulile pilotului, apoi continuă procesul existent: pilot, o singură corectură permisă, mini-pilot dacă este necesar, repetiție generală și înghețare. Nu recomand o a doua rundă de audit. Nu este nevoie de noi brațe cu modele sau de un volum principal mai mare doar pentru a răspunde acestor constatări.

**Concluzie epistemică:** FAPT — designul controlează cazul și consilierul, iar materialul conține o observație critică desemnată. INFERENȚĂ — experimentul poate oferi o estimare utilă a diferenței dintre canalele de transmitere, dacă sunt remediate problemele. IPOTEZĂ — mesajul 4B poate pierde informația decisivă; aceasta nu este încă o constatare empirică. INCERTITUDINE — generalizarea la agenți reali și utilitatea sfaturilor dincolo de eticheta diagnostică rămân netestate.
