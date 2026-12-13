# Evaluare independentă a experimentului și a raportului Q58

**Repo:** `ovidiuboticiu/ce-trimite-modelul-mic`, ramura `main` • **Data:** 13 decembrie 2026  
**Raport evaluat:** `raport/raport_ce_trimite_modelul_mic.md`, blob `c4a71e00adfbb7cd3bafe9d5e8be6cd092b077a8`  
**Verdict:** rezultat principal numeric confirmat; raportul necesită corecturi importante înainte de publicare. Nu am identificat o constatare care să anuleze verdictul confirmatoriu principal pe materialul efectiv rulat.

## 1. Domeniul și metoda verificării

Am citit fișierele solicitate și am consultat suplimentar `data/cazuri.json`, `data/executor_principal.jsonl`, `data/consilier_principal.jsonl`, fișele validării principale, `scripts/oracol.py`, `scripts/raport_pilot.py`, `raport/citire_raspunsuri.py`, rezultatul oficial al analizei și standardul experimental `standarde/etichete_epistemice_test.md`. Am comparat și tagurile de înghețare.

Verificarea numerică nu se bazează doar pe concordanța dintre raport și tabele: am extras independent ultimul obiect JSON valid cu cheia `cause` din fiecare dintre cele 2.824 de răspunsuri finale ale consilierilor (inclusiv obiecte din blocuri Markdown și răspunsuri cu mai multe obiecte), am comparat eticheta cu cheia cazului din `data/cazuri.json` și am agregat rezultatele pe caz și condiție. Am citit toate cele 1.083 de înregistrări ale executorilor și curatorului, inclusiv încercările invalide. Am verificat listele de pași din selecțiile cu JSON invalid, separat de evaluarea lor oficială. Am calculat independent diferențele perechi și am repetat bootstrapul stratificat cu 10.000 de replici și un generator aleator propriu, nu cu seedul original. Acesta este un control independent al magnitudinii și verdictului, nu o reproducere bit-cu-bit a analizei oficiale.

**Limitele auditului:** nu am executat integral programul înghețat într-o clonă locală, nu am recalculat toate amprentele SHA-256, nu am verificat fiecare apel facturat, fiecare jurnal de pilot, toate setările hardware sau proveniența binară a modelelor. Am verificat consistența datelor disponibile în GitHub, nu autenticitatea lor față de furnizorii API. Nu am efectuat o nouă căutare bibliografică și nu am evaluat machetarea PDF. Citirea semantică a motivelor nu a fost refăcută manual pentru toate răspunsurile; am identificat contraexemple concrete și am verificat codul numărătorii. Evaluarea a fost realizată de un instrument AI, nu constituie peer review uman.

**Surse și convenții de citare:** toate trimiterile R, P, T, S, M, J, A, E de mai jos sunt la rândurile fizice din următoarele fișiere (numerotare de la 1):

| Siglă | Fișier |
|---|---|
| R | [`raport/raport_ce_trimite_modelul_mic.md`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/raport/raport_ce_trimite_modelul_mic.md) |
| P | [`PROTOCOL.md`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/PROTOCOL.md) |
| T | [`rezultate/principal/tabele_raport.md`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/rezultate/principal/tabele_raport.md) |
| S | [`rezultate/principal/scoruri_pe_caz.csv`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/rezultate/principal/scoruri_pe_caz.csv) |
| M | [`raport/citire_raspunsuri.md`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/raport/citire_raspunsuri.md) |
| J | [`raport/citire_raspunsuri.json`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/raport/citire_raspunsuri.json) |
| A | [`raport/triere_audit_d71fa96.md`](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/blob/main/raport/triere_audit_d71fa96.md) |
| E | [`standarde/raport_model.md`](https://github.com/ovidiuboticiu/triere-cercetare/blob/main/standarde/raport_model.md) |

Fișierele suplimentare sunt citate prin calea lor completă relativă la repo. Numerele rândurilor se referă la versiunea citită, nu la o versiune viitoare a ramurii main. Pentru CSV-urile cu câmpuri pe mai multe linii, indic începutul înregistrării sau intervalul fizic. Constatările repetate în mai multe secțiuni sunt grupate, pentru a nu număra artificial aceeași problemă de mai multe ori.

**Gravitate:** blocantă = compromite rezultatul oficial sau împiedică o concluzie validă fără refacerea analizei/experimentului; importantă = poate schimba interpretarea, utilitatea ori încrederea sau reprezintă o neconcordanță metodologică relevantă; minoră = problemă de precizie, trasabilitate ori completitudine cu efect limitat. O problemă importantă poate impune corectarea raportului, chiar dacă nu invalidează experimentul.

## 2. Verificarea independentă a rezultatelor

### 2.1. Rezultatele centrale

| Comparație Sonnet | Număr corecte | Diferența recalculată (pp) | IC 95% oficial | IC 95% din controlul independent | Verdict conform P 389–397 |
|---|---|---:|---|---|---|
| A − C | 135/216 față de 212/216 | −35,6481 | [−44,0; −27,3] | [−44,4; −27,8] | C mai bună |
| D − C | 151/216 față de 212/216 | −28,2407 | [−37,0; −19,9] | [−37,0; −19,9] | C mai bună |
| Ap − A | 165/216 față de 135/216 | +13,8889 | [+4,2; +23,6] | [+4,2; +23,6] | Ap mai bună (secundar nominal) |
| Opus A − C (descriptiv) | 160/216 față de 205/216 | −20,8333 | [−29,6; −12,0] | [−29,6; −12,0] | fără verdict confirmatoriu |

**Dovadă:** T 9–11, 17–31, 47–49; S 2–73; `data/consilier_principal.jsonl`, rândurile 1–2824; `data/cazuri.json`. Bootstrapul independent are alt seed și folosește percentila empirică; micile diferențe între capetele intervalelor nu sunt discrepanțe de fond. Toate estimările punctuale și toate scorurile pe caz și condiție concordă cu CSV-ul oficial. Nicio etichetă finală validă C1–C6 nu este greșită față de cheia generatorului.

### 2.2. Perechile discordante și unitatea de analiză

| Comparație | Prima condiție mai bună pe caz | Egalitate | A doua mai bună pe caz |
|---|---:|---:|---:|
| A − C | 0 | 28 | 44 |
| D − C | 1 | 42 | 29 |
| Ap − A | 31 | 25 | 16 |
| Opus A − C | 4 | 36 | 32 |

Toate cele 72 de cazuri sunt prezente în fiecare comparație confirmatorie, cu trei repetări pe caz. Acest rezultat este deosebit de relevant pentru A − C: nu există niciun caz în care scorul A să fie mai mare decât scorul C. Totuși, acesta nu este un rezultat universal despre toate incidentele reale. Numărătorile sunt calcule independente ale auditului, nu completări retroactive ale analizei oficiale. S 2–73.

### 2.3. Toate condițiile consilierului, verificare din răspunsuri brute

| Condiție | Corect | Greșit | UNKNOWN valid | Fără format |
|---|---:|---:|---:|---:|
| Sonnet A | 135 | 0 | 80 | 1 |
| Sonnet A9 | 130 | 0 | 86 | 0 |
| Sonnet Ap | 165 | 0 | 51 | 0 |
| Sonnet Ap9 | 146 | 0 | 70 | 0 |
| Sonnet ApF | 165 | 0 | 51 | 0 |
| Sonnet ApS | 215 | 0 | 1 | 0 |
| Sonnet B | 72 | 0 | 144 | 0 |
| Sonnet C | 212 | 0 | 4 | 0 |
| Sonnet D | 151 | 0 | 65 | 0 |
| Sonnet E | 216 | 0 | 0 | 0 |
| Sonnet Z | 0 | 0 | 216 | 0 |
| Sonnet AD | 8 | 0 | 0 | 0 |
| Sonnet AK | 0 | 0 | 8 | 0 |
| Opus A | 160 | 0 | 56 | 0 |
| Opus C | 205 | 0 | 11 | 0 |
| **Total** | **1.980** | **0** | **843** | **1** |

**Dovadă:** T 17–31; `data/consilier_principal.jsonl` 1–2824. Unicul răspuns fără format este `J36-A-sonnet-r2` la rândul 2336: intenția este UNKNOWN, dar ghilimelele neescapate din câmpul `advice` fac JSON-ul invalid. Este corect numărat ca eșec al măsurii principale și nu schimbă scorul dacă este interpretat semantic ca abținere.

Am verificat distinct 216 mesaje și 216 selecții valide pentru fiecare executor, 216 selecții valide ale curatorului, markerii consemnați în 208/216 (4B) și 212/216 (9B) mesaje, pasul critic selectat în 165/216, 146/216 și 215/216 selecții 4B, 9B, respectiv Sonnet. Cele 3 încercări locale invalide sunt în `data/executor_principal.jsonl` 434, 437–438; toate au avut o reluare validă. Există deci 3.904 rulări finale valide și trei încercări invalide, nu 3.904 încercări totale.

### 2.4. Analizele de sensibilitate fără OOM

| Comparație | Diferența pe toate cazurile | Fără OOM, recalculată | IC 95% post-hoc declarat | IC 95% control independent |
|---|---:|---:|---|---|
| A − C | −35,6 pp | −25,6 pp | [−32,8; −18,9] | [−32,8; −18,9] |
| D − C | −28,2 pp | −21,7 pp | [−30,6; −13,3] | [−30,6; −13,9] |
| Ap − A | +13,9 pp | +3,3 pp | [−6,1; +12,8] | [−6,1; +13,3] |

Dovadă: S 2–73, cazurile OOM la rândurile 7, 13, 19, 25, 31, 37, 40, 46, 52, 58, 64 și 70; J 189–244; T 121–168. Pe OOM, A are 2, C 33, D 11 și Ap 26 diagnostice corecte din 36. Din avantajul net de 30 de diagnostice al Ap față de A, 24 (80%) provin din cele 12 cazuri OOM. Din diferența netă de 77 între C și A, 31 (40,3%) provin din OOM. Rezultatul principal rămâne clar și fără această categorie; efectul secundar Ap − A nu. Excluderea este și rămâne post-hoc; nu dovedește ce s-ar întâmpla dacă textele OOM ar fi corectate și rulate din nou.

## 3. Constatări privind afirmațiile din Rezumat, Abstract, Discuție și Concluzie

### C01 — Importantă: formularea mecanismului ca rezultat demonstrat

**Dovadă:** R 19, 37, 346, 355, 371, 429. T 17, 24, 67; J 82–109; P 95–101, 194–197, 297; A 49, 56, 58. Raportul recunoaște explicit în R 353 că A și C diferă simultan prin autor, conținut, formă și lungime, dar spune că problema „a fost forma ei” și că mesajul l-a lăsat pe consilier „fără destule dovezi”. Din 216 mesaje A, opt nu au marker, iar toate opt au eșuat (T 53–61). Din cele 81 de eșecuri A, 73 apar în mesaje cu marker (73/208 = 35,1%). Aceasta infirmă explicația exclusivă prin lipsa markerului, dar nu stabilește fidelitatea semantică sau cauza refuzului de a diagnostica. Motivele din text sunt explicații declarate de model, nu o intervenție asupra mecanismului. În `data/consilier_principal.jsonl` 362, J02-A-sonnet-r1, consilierul semnalează calcule contradictorii ale intervalului dintre expirare și pornire; la 1358, J05-A-sonnet-r2, semnalează incompatibilitatea dintre 100% și cantitatea liberă raportată; la 123, J36-A-sonnet-r3, semnalează codul de ieșire, timestampul și verificările absente. Acestea nu sunt doar diferențe de formă.

**Corectură:** „Lipsa markerului literal explică descriptiv doar o mică parte a ratărilor observate. Motivele invocate sugerează că fidelitatea, contextul, justificarea și prezentarea dovezii pot contribui la diferență; contribuțiile lor nu au fost izolate experimental.” Înlocuiește afirmația „A fost forma ei” cu această ipoteză. Test necesar: același conținut verificat semantic, randomizat între parafrază fidelă și ieșire brută, cu lungimea, contextul și instrucțiunea controlate.

### C02 — Importantă: 96,3% este marker, nu dovadă semantică și nici neapărat valoare unică

**Dovadă:** R 19, 37, 345–346, 351, 371, 429; T 67; P 194–197, 567; A 49; `scripts/oracol.py` 122–125. Markerul este un test prin regex, nu o evaluare de sens. Unele expresii alternative nici nu necesită valoarea unică: `data/cazuri.json`, cazul W03, rândurile 406–608, obiectul `critic` include atât PID-ul, cât și expresii generale precum `out of memory:\s*killed process`. În cele 36 de mesaje 4B pe OOM verificate, markerul a fost prezent și PID-ul a apărut efectiv în toate; existența unei reguli generale nu dovedește aici că procentul concret ar fi fals. Dar definiția metricii nu garantează nici literalitatea valorii unice, nici exactitatea ei semantică. `rezultate/principal/acord_oracol.json` 3–16 confirmă 6 acorduri da/da și 6 nu/nu; nu sunt 12 mesaje cu dovadă fidelă. `rezultate/principal/fisa_oarba.csv` 153 consemnează o dovadă denaturată (J25-r1-mesaj-9B), iar rândurile 198, 303, 433, 495, 512 consemnează absențe. Conform `scripts/raport_pilot.py` 324, categoriile fidelă/parțială sunt reunite ca „da”, iar absentă/denaturată ca „nu”.

**Corectură:** peste tot, inclusiv în rezumate, „markerul predefinit al dovezii a fost detectat în 208/216 de mesaje 4B (96,3%)”. Adaugă că validarea stratificată de 12 mesaje a avut 12/12 acorduri binare (6 pozitive, 6 negative), fără a estima fidelitatea semantică în populația mesajelor. Nu folosi „dovada ajungea” ca fapt demonstrat de marker.

### C03 — Minoră: abținerea nu este identică cu orice ratare, iar rularea nu este cazul

**Dovadă:** R 17, 19, 35, 371, 429; T 17–31; `data/consilier_principal.jsonl` 2336. Există 843 abțineri în format valid, un eșec de format cu sens UNKNOWN și zero etichete finale C1–C6 greșite. La Sonnet/A sunt 81/216 ratări (37,5%), 80/216 abțineri valide (37,0%), nu o treime din 72 de cazuri. În 45/72 de cazuri, A are cel puțin o ratare din trei; în 14/72, toate cele trei. Vezi S 2–73. Afirmația „orice ratare a fost o abținere” este semantic rezonabilă pentru rândul invalid, însă nu respectă categoriile propriei măsuri.

**Corectură:** „Nicio etichetă finală C1–C6 validă nu a fost greșită; cele 844 de ratări au fost 843 abțineri și un răspuns fără format, cu sens de abținere.” În Rezumat și Discuție: „37,5% dintre rulările Sonnet/A au fost necorecte”, nu „o treime din cazuri”.

### C04 — Importantă: lipsa diagnosticelor greșite nu validează sfatul

**Dovadă:** R 345, 352, 374, 429; P 13, 190, 543–547; A 52. R 374 afirmă că abținerea „n-a trimis agentul pe o pistă greșită”, deși nu s-au executat sfaturile și câmpul `advice` nu este măsura confirmatorie. Un răspuns UNKNOWN poate conține recomandări nerelevante sau nejustificate; o etichetă corectă poate avea o justificare greșită. Costul de „cel puțin o tură în plus” nu este necesar într-un sistem care oprește investigarea, cere unui om ajutor sau abandonează. Fișa oarbă principală are 36/36 sfaturi etichetate „da” la compatibilitatea cu cauza din răspuns, nu la eficacitatea practică (`rezultate/principal/fisa_oarba.csv` 614–1955).

**Corectură:** „Niciun răspuns final nu a atribuit o etichetă C1–C6 greșită; compatibilitatea sfatului a fost apreciată descriptiv în eșantionul orb de 36 de răspunsuri, toate etichetate compatibil. Executarea, corectitudinea practică și costul suplimentar al abținerii rămân netestate.”

### C05 — Importantă: numărătorile exploratorii ale motivelor au fals pozitive demonstrabile

**Dovadă:** R 19, 37, 311–320, 346, 429; M 13–25; J 83–108; `raport/citire_raspunsuri.py` 81–105. Expresia pentru cererea ieșirilor brute conține alternativa `raw` fără delimitare sau context (rândul 85). Ea numără numele de tabele `raw.usage`, `raw.invoices`, `raw.budgets`. Contraexemple: `data/consilier_principal.jsonl` 293 (J01-A-sonnet-r1: cere două verificări și analiza erorii, nu explicit retrimiterea ieșirilor brute), 574 (J18-A-sonnet-r3: cere verificarea timestampului și rularea comenzilor lipsă), 1293 (J18-A-sonnet-r1: cere rularea verificărilor și confirmarea timestampului). În 293 și 574, „raw” din numele tabelei declanșează această categorie fără o solicitare explicită de ieșire brută. Categoria OOM de la rândul 88 detectează orice mențiune a `memory-limit` etc., nu neapărat contestarea formulării globale; alte regexuri sunt de asemenea aproximative. Categoriile se suprapun. Cifra 36/81 este o numărătoare de potriviri a regulii, nu 36 solicitări validate semantic.

**Corectură:** fie restrânge categoriile la potriviri de expresii și descrie fals pozitivele, fie efectuează o nouă analiză exploratorie explicită, prin codare semantică a tuturor celor 81 de răspunsuri Sonnet/A necorecte, cu reguli distincte pentru solicitări de ieșiri, contradicții ale executorului, lipsa contextului temporal, cauze neverificate și ambiguități de material. Păstrează rezultatul original și versiunea corectată, datate; nu modifica T1. Nu prezenta frecvențele ca explicație cauzală.

### C06 — Importantă: problema OOM este reală, dar formularea cauzală trebuie limitată

**Dovadă:** R 19, 35, 321–327, 355, 359, 380, 429; M 27–54; J 111–143, 189–244; `data/cazuri.json` 430 și 531 (W03). Criteriul runbook-ului cere memory-limit kill, în timp ce jurnalul consemnează `Out of memory: Killed process`. Cazurile OOM au 24 din cele 30 de diagnostice net câștigate de Ap față de A. Fără OOM, estimarea Ap − A este +3,3 pp și intervalul cuprinde zero. Aceste date dovedesc concentrarea avantajului pe OOM, nu faptul că ambiguitatea lingvistică a cauzat întreaga interacțiune. Pot exista și diferențe specifice cauzelor OOM, precum necesitatea identificării procesului sau a datei. Eliminarea categoriei nu este echivalentă cu refacerea ei cu un jurnal cgroup corect.

**Corectură:** „80% din avantajul net Ap − A este concentrat în cazurile OOM. Fără ele, comparația exploratorie ar fi neconcludentă. Ambiguitatea runbook–jurnal este o explicație plauzibilă, netestată prin corectarea și rerularea materialului.” Pentru principală: „A − C rămâne negativă și sub −10 pp pe întregul IC post-hoc fără OOM.”

### C07 — Importantă: analiza neconcordanțelor ceasului confundă ora curentă cu alte timestampuri și omite familia J

**Dovadă:** R 330–334, 360, 386, 401; M 58–72; J 2–5; `raport/citire_raspunsuri.py` 44–50, 64–67. Funcția `ceas_nemonoton` colectează toate șirurile HH:MM din toate ieșirile în ordinea afișării. Include durata uptime (de exemplu `2:17`), ore de expirare ale certificatelor și evenimente istorice OOM; acestea nu trebuie să crească monoton în ordinea comenzilor. Exemple: W09 (`data/cazuri.json` 1662 și 1725) are ultima eroare nginx la 02:52 și `date -u` la 02:53:05; W11 (2065 și 2103) are 05:52 și 05:53:05. Aceste perechi nu sunt contradictorii. Pe de altă parte, există și neconcordanțe în J, neanalizate în M: J23 (`data/cazuri.json` 11704 și 11749) are `uptime` 02:54:40 la pasul 3 și `date -u` 02:35:31 la pasul 10; Opus le semnalează explicit în `data/consilier_principal.jsonl` 2792, deși pune diagnosticul corect.

Controlul meu exploratoriu, folosind numai ora curentă din `uptime` și `date -u`, respectiv ultimul timestamp din nginx ca limită inferioară a timpului comenzii de citire (presupunând același fus orar și același ceas), identifică 29/36 cazuri W și 10/36 cazuri J cu o scădere în această secvență. Patru W nu prezintă scăderea în această măsură și trei W au prea puține repere; în J, opt nu prezintă scăderea și 18 au prea puține repere. Aceasta este o verificare conservatoare, nu o inventariere completă a tuturor tipurilor de contradicții temporale. Dacă fusurile orare diferă sau există ceasuri distincte, chiar unele scăderi pot avea explicații.

**Corectură:** retrage cifra de 36/36 ca măsură a nemonotoniei dovedite. Definește cronologia pe tipul comenzii, cu dată, fus orar, host, durata uptime exclusă și relații temporale potrivite pentru evenimente istorice. Extinde verificarea la ambele familii. Marchează rezultatul revizuit ca exploratoriu; nu șterge analiza veche. Nu modifica retroactiv datele principale.

### C08 — Importantă: 21 de listări fără certificat nu înseamnă 21 de contradicții directe cu o citire openssl

**Dovadă:** R 331, 360; M 60; J 3–5; `raport/citire_raspunsuri.py` 41, 64–67. Codul numără cazurile cu orice `ls /etc/`, nu testează absența explicită a certificatului împreună cu prezența unei comenzi openssl care îl citește. Din `data/cazuri.json` rezultă 21 de cazuri W cu listare `ls /etc/<serviciu>`; 14 au și o citire `openssl` cu rezultat `notAfter`, în care contradicția listare–citire este direct observabilă. În celelalte șapte este vorba de lipsa din listare față de calea așteptată în runbook, nu de conflict cu o citire efectivă în transcriere. Exemplul direct W03: rândurile 442, 468, 511–512. Exemplu fără perechea completă W11: rândurile 2039, 2109, cazul la 2009–2207.

**Corectură:** „21 de cazuri conțin o listare care nu arată certificatul așteptat; în 14 există și o citire openssl a acelui certificat. Posibilă necoerență suplimentară de material.” În raportarea motivelor, numără separat situația direct contradictorie și situația de fișier așteptat, dar neverificat.

### C09 — Importantă: direcția presupusă a efectului defectelor W nu este identificată cauzal

**Dovadă:** R 19, 360, 386, 429; M 65–72, 96–98; J 12–25, 56–69. Sunt 10/11 abțineri Opus/C și 1/4 Sonnet/C clasificate automat ca invocând o neconcordanță. Alte condiții, inclusiv A, pot reflecta defecte preluate, reformulate ori omise de executor. Regexul `invoca_ceas` de la `raport/citire_raspunsuri.py` 58–61 acceptă și o afirmație generală că transcrierea nu este credibilă, iar `invoca_pem` de la 53–55 nu verifică prin context dacă e o contradicție reală. Nu există un braț cu material reparat. Mai mult, „A − C e subestimat” este ambiguu matematic: dacă C ar crește singur, diferența A − C ar deveni mai negativă, adică avantajul lui C ar crește ca magnitudine.

**Corectură:** „Unele abțineri C invocă neconcordanțele materialului. Dacă ele ar reduce doar scorul C, avantajul observat al C ar fi conservator; efectul asupra A și efectul total nu sunt identificate. Diferența Opus − Sonnet la C (−3,2 pp; IC [−8,3; +1,9]) poate fi influențată de aceste defecte, dar nu i se poate atribui cauza.” Raportul nu trebuie să declare robustețe demonstrată la toate citirile când una este doar o explicație plauzibilă.

### C10 — Importantă: Ap separă mecanic transmisia de alegere, dar parserul tolerant nu a fost testat

**Dovadă:** R 19, 35, 329, 355, 362, 373, 429; T 79–102; J 145–188. Verificarea tuturor selecțiilor: 46 fără obiect valid la 4B, toate 46 cu listă `steps` lizibilă, dintre care 43 conțin pasul critic; la 9B, 69 fără obiect valid, 69 liste lizibile, 68 cu pasul critic. Ap: 165/165 corecte cu obiect și pas critic, 0/5 cu obiect fără pas critic, 0/46 fără obiect. Din 51 ratări Ap, 46 (90,2%) sunt în grupul fără obiect; din acestea 43 (84,3% din cele 51) conțin totuși pasul critic în text. Față de C diferența netă este de 47 de diagnostice; ea nu este o descompunere cauzală atribuită formatului. Lista de pași recuperată nu a fost transmisă consilierului în acele 43 rulări. În plus, cinci selecții valide și trei selecții invalide nu conțin pasul critic.

**Corectură:** „Majoritatea ratărilor Ap au apărut când harness-ul nu a putut extrage un obiect JSON; în 43 dintre acestea, lista lizibilă includea pasul critic. Un parser tolerant ar putea recupera acești pași, dar efectul asupra diagnosticului nu a fost măsurat.” Nu echivala „obiect valid” cu „diagnostic corect”: 165/170 obiecte valide au dat diagnostic corect, nu 170/170. Precizează că Ap − A rămâne nominal, iar beneficiul practic de minimum 10 pp nu este demonstrat pe tot IC.

### C11 — Importantă: „ieftin” pentru ApS omite costul curatorului în interpretarea practică

**Dovadă:** R 372–373; T 188, 195, 198, 200; R 579. Consilierul ApS primește 805 tokeni de intrare față de 1.599 pentru C, dar costul API integral al politicii ApS include curatorul: 1,0905 + 0,6734 = **1,7639 USD** pentru 216 rulări; C = **1,0852 USD**. ApS este cu aproximativ 62,5% mai scump decât C în această contabilizare. Pentru A, D, Ap, comparația corectă separă costul API de timpul local, curent electric și infrastructură. ApS este descriptiv, fără comparație confirmatorie de superioritate față de C.

**Corectură:** „ApS a avut 99,5% diagnostice corecte și un context mai scurt la consilier; costul API combinat a fost 1,76 USD, față de 1,09 USD la C. Poate fi interesant dacă reducerea contextului sau a datelor trimise consilierului contează, dar curatorul vede el însuși transcrierea, iar aici costul total API a fost mai mare.” Nu pretinde avantaj de confidențialitate dacă transcrierea e trimisă unui curator cloud.

### C12 — Importantă: comparațiile descriptive între modele nu sunt verdicte de superioritate ori echivalență

**Dovadă:** R 17, 35, 347, 365; T 45–49; P 18–21, 118, 264–269. A9 − A = −2,3 pp, IC [−9,7; +5,1]; Ap9 − Ap = −8,8 pp, IC [−17,6; −0,5]. Formularea „un executor mai mare n-a produs mesaje mai bune” este acceptabilă ca descriere punctuală, dar poate fi citită drept verdict de absență a unui efect. „Un consilier mai puternic” nu este o proprietate măsurată aici; Opus are alt buget și alt regim de raționament. A − C se reduce descriptiv de la −35,6 la −20,8 pp, cu Opus/A +11,6 pp și Opus/C −3,2 pp; nu a fost preînregistrat un test confirmatoriu al interacțiunii model × canal. Un interval pentru fiecare diferență nu înlocuiește intervalul interacțiunii.

**Corectură:** „În configurațiile testate, A9 a avut o estimare mai mică decât A, cu IC în interiorul ±10 pp, descriptiv și fără verdict de echivalență; Opus a avut o proporție mai mare de diagnostice corecte pe A și un decalaj A − C descriptiv mai mic. Nu izolăm efectul mărimii modelului sau al raționamentului.” În ambele rezumate marchează comparația Opus ca descriptivă.

### C13 — Importantă: „canalul cel mai slab dintre cele care conțin dovada” și „nu interpretarea” depășesc designul

**Dovadă:** R 37, 346, 364, 371, 373; T 17–33, 67; P 99–101, 163–166, 566. Prezența markerului într-un mesaj A nu e echivalentă cu primirea pasului brut în C/E/Ap/D. Pentru A cu marker, 135/208 sunt corecte (64,9%); pentru D cu pasul critic, 151/151; pentru Ap cu obiect valid și pasul critic, 165/165; E 216/216; C 212/216. Relația empirică este puternică și importantă, dar condiționarea pe o variabilă produsă de executor nu creează brațe comparabile, iar C are patru ratări chiar când pasul critic este prezent. Exactitatea diagnosticului include și aplicarea criteriului, evaluarea încrederii și interpretarea contextului. E este reper privilegiat cu IC degenerat, nu performanță garantată în viitor.

**Corectură:** „Pe materialul cu runbook explicit, diagnosticul a fost strâns asociat cu primirea pasului brut critic. În D, toate cele 151 de rulări care l-au primit au fost corecte, iar cele 65 care nu l-au primit au fost necorecte. Experimentul compară politici întregi de transmitere și nu separă transmiterea de interpretare.” În D: 216/216 rulări au trei pași distincți serviți în două ture; am verificat pașii primiți față de cheia cazului din datele brute. Afirmația descriptivă R 309 și 363 este susținută.

### C14 — Importantă: relevanța practică și simetria regulilor secundare trebuie precizate și în rezumate

**Dovadă:** R 17, 35, 285, 378–380; P 387–397; E 9, 72. Verdictul Ap mai bun este corect după regula fixată (estimare ≥10 și IC strict peste 0), dar IC [+4,2; +23,6] nu stabilește un efect real de cel puțin 10 pp. Cele două secundare sunt nominale, fără corecție pentru multiplicitate. R 380 sugerează că un interval care atinge 0 implică neconcludență; aceasta nu este regula generală, fiindcă un interval strict în (−10,+10) este declarat echivalent înaintea testului de superioritate. În cazul post-hoc concret, intervalul [−6,1;+12,8] nu intră strict în zonă, deci neconcludența este corectă. R 379 nu repetă alternativa de echivalență pentru D; R 380 nici pentru Ap.

**Corectură:** în Rezumat și Abstract, „secundare nominale, fără ajustarea multiplicității”; pentru Ap: „IC peste zero, estimarea peste prag; relevanța practică de 10 pp rămâne incertă”. În 7.5 redă toate ramurile pentru fiecare comparație: echivalență dacă IC strict în ±10; superioritate în oricare direcție după condițiile P 393–394; neestimabil dacă lipsesc toate perechile; altfel neconcludent. Evită „diferența sigură” ca interpretare probabilistă literală a IC.

### C15 — Minoră: afirmația de noutate din Abstract este prea absolută

**Dovadă:** R 29 versus R 65–75; E 29–31; A 69. NoveltyGate și opinia separată reprezintă o căutare țintită, nu o revizuire exhaustivă. Raportul poate descrie ce nu a găsit în lucrările examinate, dar nu poate demonstra că problema nu a fost comparată nicăieri. Nu am reauditat literatura în această evaluare.

**Corectură:** „In the literature examined by our targeted search, we did not find a comparison of these information channels on the same frozen agent states.” În română păstrează delimitarea „în lucrările identificate”.

### C16 — Minoră: precizia unităților, valabilitatea și sursa intervalelor

**Dovadă:** R 15, 33–35, 305; T 65–71, 107–115; M 48, 54; J 190–205; P 316–318. „3.904 rulări valide” este adevărat pentru rulările finale, dar nu toate încercările au fost valide. În R 305 procentele de selecții sunt raportate „din cazuri”, deși sunt din 216 selecții/repetări pe model. M 54 numește diferența dintre −27,8 și −27,3 „a doua zecimală”; diferența este de 0,5 pp, adică cinci zecimi de pp. R 325 folosește corect intervalul oficial, iar J conține intervalul recitit cu alt seed.

**Corectură:** „3.904 rulări finale valide; trei încercări locale invalide reluate cu succes”; „din selecții”; M 54: „limita superioară diferă cu 0,5 pp, din cauza seedului diferit; T1 rămâne sursa oficială”.

## 4. Respectarea protocolului și conformitatea cu standardul de raportare

### C17 — Importantă: regula preînregistrată a etichetelor este mai strictă decât codul înghețat

**Dovadă:** P 190 cere etichetă scrisă exact, majusculă, fără spații; R 118, 469 reiau regula. A 22 consemnează corectura parserului, inclusiv eticheta exactă. În `scripts/oracol.py` 47–62, rândul 54 calculează `brut.strip().upper()`, deci ar accepta ` c1 ` ori `unknown` la scorul diagnostic, chiar dacă schema exactă e falsă. Docstringul de la 3–7 declară normalizarea. Blobul oracolului `ea96d10d72f81e725650b94b7dd5e3e0a9e2bb10` este identic la `v1.0-inghetat`, `v1.1-inghetat` și main: nu este o schimbare ascunsă după rulare, ci o discrepanță anterioară înghețării, rămasă în protocol. Am refăcut scorul pe etichete exacte din toate cele 2.824 de răspunsuri: 0 diferențe față de evaluarea salvată și 0 diferențe în scorurile pe caz. De aceea constatarea este importantă metodologic, nu blocantă pentru scorurile observate.

**Corectură:** declară explicit neconcordanța în 5.7 sau într-o notă distinctă de conformitate „neconcordanță protocol–implementare prezentă la înghețare, cu efect numeric zero verificat prin recitirea strictă”. Păstrează codul/tagurile/datele originale. În Anexa A documentează separat scorul implementat și scorul preînregistrat. Nu corecta retroactiv protocolul pentru a-l face să pară conform.

### C18 — Importantă: Anexa A descrie greșit parserul de selecție și incomplet formatul consilierului

**Dovadă:** R 470: „primul obiect JSON valid cu steps și hypothesis”. `scripts/oracol.py` 104–119 ia **ultimul** obiect cu `steps`, nu cere `hypothesis` pentru a recupera pașii și acceptă unele valori recuperabile într-o schemă imperfectă. P 206 și A 27 prevăd distincția între pași recuperabili și conformitate exactă. În răspunsul final, schema exactă nu înseamnă neapărat mesaj compus exclusiv din obiect JSON. De exemplu, `data/consilier_principal.jsonl` 151 conține două obiecte și text intermediar, fiind corect punctat după ultimul obiect; răspunsul Opus de la 5 este în bloc Markdown. T 15–31 și R 274 măsoară schema obiectului extras, nu respectarea integrală a cerinței „JSON object only”.

**Corectură:** în Anexa A: „se extrage ultimul obiect JSON cu `steps`; primii cel mult trei pași valizi din el sunt transmiși. Conformitatea schemei se verifică separat; absența unui obiect parsabil cu `steps` duce la zero pași”. În 6.1 precizează schema obiectului extras, nu formatul exclusiv al întregului răspuns. Într-un experiment viitor alinierea protocolului, codului și testelor trebuie verificată înainte de înghețare.

### C19 — Importantă: mini-pilotul a conținut evenimente și decizii relevante omise din raport

**Dovadă:** P 489–506. R 195–212 menționează corectura unică, porțile și cele 13 selecții 9B invalide, dar nu redă consemnarea P 491: panoul 4B în mini-pilot indica Thinking activ, temperatură 0,8 și Truncate Middle; autorul a oprit Thinking după 25 de rulări. Protocolul explică de ce cererile nu ar fi fost afectate. P 504 consemnează avertismentele mari Ap/ApF +50 pp, Ap9 −28 pp, A9 −22 pp și decizia păstrării corecturii. P 285 și 506 consemnează a doua ajustare a limitei mesajului 1.800 → 3.600 înainte de înghețare, după regula anticipată. Raportul R 144 descrie valoarea finală, dar nu întregul parcurs. Nu există dovadă că aceste evenimente invalidează rularea principală. Ele trebuie însă vizibile, în special fiindcă pot conta pentru interpretarea Ap și 9B.

**Corectură:** adaugă în 5.2 un paragraf cu schimbările mari, decizia, regula preexistentă a limitei și incidentul de configurare, inclusiv argumentul privind efectul nul consemnat și ce verificări îl susțin. Distinge între reglajul autorizat înainte de înghețare, incidentul de configurație al mini-pilotului și abaterea post-înghețare. Nu prezenta modificarea limitei ca a doua reformulare a materialului.

### C20 — Importantă: validarea oarbă este raportată corect ca AI, dar insuficient detaliată pentru măsurile descriptive

**Dovadă:** R 201, 233–242; P 13, 435–445, 543–547; E 51; `rezultate/principal/acord_oracol.json` 1–29. Cele 60 de rânduri sunt 12 mesaje, 12 selecții, 36 răspunsuri ale consilierului. Pentru cele 12 mesaje, fișa conține 6 fidele, 5 absente, 1 denaturată, 0 parțiale; 12/12 este acord binar, nu concordanță pe patru categorii sau reprezentativitate. Toate 36 de sfaturi au fost marcate compatibile. Toate cele 20 de acorduri recitite și unicul dezacord au decizia arbitru „oracol”; `rezultate/principal/fisa_arbitraj.csv` 2–719. Acordul 35/36 pentru cauză este corect raportat. Pilotul și arbitrajul principal sunt declarate, dar nu am reverificat manual toate cele 392 de fișe pilot.

**Corectură:** în 5.6 include compoziția fișei, matricea 6/6 și 6/6, numărul de sfaturi compatibile și precizarea că fișa a fost stratificată pe verdict, deci nu permite estimarea proporției fidelității sau compatibilității în toate rulările. Nu numi această operație validare umană; titlul 5.6 poate rămâne cel cerut de standard, cu precizarea deja existentă. Arbitrajul model–model nu substituie expertiza umană independentă.

### C21 — Minoră: referințele la tratarea constatărilor auditului și conformitatea structurală sunt incomplete

**Dovadă:** R 182–191 și 398–406; A 48–69; E 35–52, 56–60, 90–95. R 187–188 indică 8.2 și 8.3, care nu există (secțiunea 8 este o listă de limite). În 6.2 R 278–280 lipsește numărul perechilor discordante cerut explicit de E 57, deși sunt raportate perechile valide; în §6.3 lipsesc și numerele explicite de perechi pentru cele două secundare. Anexa A R 453–465 reproduce doar prompturile principale și trimite la cod, pe când E 38 cere textul complet în anexă. Anexa B R 475–480 nu include toate condițiile, deși fișierul complet este indicat; E 93 cere rezultate pe caz și condiții. R 220–227 are fluxul principal, dar timpul total de calcul și numărul sesiunilor nu sunt prezentate explicit în acel tabel (E 49). În plus, 4.8 (R 171) nu descrie suficient ipotezele simulării logit-normale și corelația perechilor P 342–347.

**Corectură:** repară trimiterile către §7.2, §7.3 și §8. Include perechile discordante (0/28/44 pentru A − C; 1/42/29 pentru D − C; 31/25/16 pentru Ap − A), fie prin export reproductibil separat declarat, fie ca anexă de audit; nu rerula analiza oficială pentru a le adăuga. Adaugă la anexele A/B prompturi complete și toate condițiile, ori o anexă electronică explicită, la commit identificat. Completează fluxul sesiunilor, duratele totale și ipotezele simulării din P. Precizează că cifrele noi din audit sunt verificări independente și nu o modificare a tabelelor confirmatorii.

### C22 — Minoră: predicția anterioară despre distanță nu este discutată ca rezultat contrar așteptărilor

**Dovadă:** P 44, 64 anticipează A clar mai slab când dovada e veche, aproape egal când e recentă. T 17, 24 arată A 61,1%, 62,5%, 63,9% pe distanțele scurtă, medie, lungă, în timp ce C 100%, 95,8%, 98,6%; decalajele punctuale sunt aproximativ −38,9, −33,3 și −34,7 pp. Nu există tiparul anticipat al unui deficit limitat predominant la dovada veche. R 342–347 și 390–396 nu discută această observație, deși T2 o face vizibilă. Nu există o comparație confirmatorie a interacțiunii cu distanța.

**Corectură:** „Descriptiv, deficitul A față de C este prezent la toate distanțele; nu apare tiparul anticipat al apropierii de C la distanță scurtă. Nu am testat confirmatoriu diferențele între distanțe.” Acesta este un rezultat informativ și contrar așteptării inițiale, nu un motiv pentru a schimba designul sau datele.

### C23 — Minoră: instrucțiunile de reproducere trebuie să distingă clar snapshotul de cod și snapshotul de date

**Dovadă:** R 216, 231, 410–417, 571–577; P 385, 521–537. Tagul `v1.1-inghetat` precedă încheierea rularilor principale și nu conține în mod normal toate rezultatele finale; diferența dintre taguri include doar 438 înregistrări locale adăugate până atunci. R 577 spune „la tagul ... cu datele publicate”, fără pașii exacți de combinare a snapshoturilor. În `rezultate/principal/analiza_incheiata.json` 2–6 există data și amprentele manifestului, celor două jurnale și tabelelor; am verificat existența lor, nu recalcularea tuturor amprentelor. Raportul declară o reproducere în mediul Claude, ceea ce este un control de reproductibilitate, dar nu o certificare de către un auditor uman separat.

**Corectură:** fixează SHA-ul commitului cu datele finale, instrucțiunea de clonare/copie a datelor și rezultatelor în raport cu codul taguit, verificarea SHA-256 și comanda de reproducere. Include explicit planul, sesiunile, registrul apelurilor și rezultatele necesare. Pentru date/code publice, dacă repo este privat la momentul publicării, folosește „disponibile în repo pentru utilizatorii autorizați” până la publicarea efectivă; nu am verificat accesul anonim.

## 5. Auditul respectării preînregistrării

| Element | Ce am constatat | Sursă |
|---|---|---|
| Întrebare, condiții, măsură principală | Conformitate substanțială cu P; condițiile sunt politici întregi. Neconcordanța punctuală a parserului este C17–C18. | P 11–21, 75–125, 188–208; R 51–61, 81–118 |
| Volum, echilibrare, repetări | 72 cazuri, 12 cauze, 3 repetări, toate comparațiile principale complete. Confirmat din CSV și jurnale; 13 condiții Sonnet, dintre care AD/AK în 8 mesaje eligibile, plus A/C Opus. | P 126–129, 158–159, 281; T 9–31, 53–59; S 2–73 |
| Analiza și regulile de verdict | Diferențele și verdictele confirmate independent. Bootstrap independent foarte apropiat; analiza oficială exactă cu seedul original nu a fost executată aici. | P 376–415; T 9–11; R 153–167, 278–285 |
| Ordinea etapelor | Jurnalul executorilor arată 4B, apoi 9B și curator; data consilierilor este ulterioară. Nu am refăcut fiecare verificare a planului și a ordinii aleatoare. | P 289–304; `data/executor_principal.jsonl` 1–1083; `data/consilier_principal.jsonl` 1–2824 |
| Abaterea timeout | Confirmată: trei încercări invalide, reluări valide; schimbarea documentată și tag nou. Nu se pierde nicio pereche. | P 532–537; R 216, 248; `data/executor_principal.jsonl` 434, 437–438 |
| Înghețare și modificări | Comparația GitHub `v1.0-inghetat...v1.1-inghetat` arată 3 commituri și modificări în PROTOCOL, manifest, `lmstudio.py`, `ingheata.py`, `repetitie.py`, `verifica.py`, documentație și jurnale; `oracol.py`, prompturile, generatorul cazurilor, analiza și statistica nu apar în lista fișierelor modificate între taguri. Oracolul are același blob la ambele taguri și main. Nu am auditat integral patchurile tuturor scripturilor auxiliare. | [comparație Git](https://github.com/ovidiuboticiu/ce-trimite-modelul-mic/compare/v1.0-inghetat...v1.1-inghetat); P 525–537; R 216 |
| Pilot și mini-pilot | Sunt separate, corectura este permisă prin P 461–471. Porțile raportate sunt peste/sub pragurile corecte; evenimentele din C19 trebuie completate. Nu am refăcut integral jurnalele pilotului. | P 421–506; R 193–212 |
| Buget | Costul oficial de 15,6765 USD sub plafonul principal 60 USD; pilot și mini-pilot au plafoane separate autorizate. Nu am reconstruit independent registrul de facturare. | P 327–333, 506; A 11; T 184–203; R 227 |
| Validare | 60 de rânduri, 21 arbitrate, acordurile confirmate din fișe; lipsa validării umane declarată. Raportare incompletă a compatibilității și a naturii acordului (C20). | P 543–552; R 233–242; `rezultate/principal/acord_oracol.json` 1–29 |
| Analize exploratorii | R 57, 287–311 și 406 fac distincția generală. Sensibilitatea fără OOM este explicit post-hoc; nu s-au înlocuit cazuri în T1. Există însă import de interpretări exploratorii prea ferme în rezumate/concluzie (C01, C05–C09, C12). | P 413–415, 548–551; E 7–9; M 3–5 |

**Evaluare:** nu am găsit indicii de eliminare selectivă a cazurilor OOM, de schimbare a pragului ori de promovare a Opus ca braț confirmatoriu. Neconcordanța parserului față de protocol este reală, chiar dacă nu schimbă nicio celulă din scorurile observate. Abaterea de timeout este tratată transparent. Restul limitelor de verificare sunt declarate la §1 al acestui audit; faptul că nu am găsit o abatere ascunsă nu demonstrează că nu există una.

## 6. Etichetele epistemice

P 551 cere folosirea experimentală a FAPT, INFERENȚĂ, IPOTEZĂ și INCERTITUDINE numai în discuție și concluzie. Standardul `ovidiuboticiu/triere-cercetare/standarde/etichete_epistemice_test.md` 7–17 cere surse exacte pentru fapte, premise pentru inferențe, rezultate infirmante pentru ipoteze și informații despre reducerea incertitudinii. Nu cere etichetarea mecanică a fiecărei propoziții.

- **FAPT:** R 344 este susținut complet de T 9; R 345 combină o măsură proxy cu o formulare semantică (C02), iar R 347 combină două statistici descriptive cu interpretări despre mărime și putere (C12). R 429 folosește FAPT pentru diferența confirmată. Precizează sursele la nivel de tabel și rând, nu doar T1/T2/T5, și păstrează limbajul de măsură.
- **INFERENȚĂ:** R 346 este cel mai problematic exemplu: „A fost forma ei” este exprimat mai categoric decât permit comparațiile între canale întregi. R 359 este corect ca observație de sensibilitate, dar dependența de ambiguitate este o ipoteză. R 360 introduce o direcție cauzală neidentificată, R 371 compară markeri și pași bruți ca și cum ar fi echivalenți, iar R 373 omite costul total. Eticheta nu compensează lipsa dovezii.
- **IPOTEZĂ:** nu apare ca etichetă explicită în §7 și §10, deși există ipoteze explicative (forma, contradicțiile, OOM, parser tolerant). Absența etichetei nu este singură o abatere, deoarece standardul nu cere toate etichetele în fiecare secțiune. Ar fi utilă pentru mecanismele testabile ulterior, cu intervenția și rezultatul care le-ar contrazice.
- **INCERTITUDINE:** R 361 și 380 sunt bune prin recunoașterea explicită a limitelor. În R 359–360 și 429, unele propoziții ar trebui să spună ce nu se știe, cât contează și ce test ar reduce incertitudinea (cazuri coerente, comparație controlată a formatului, replicare pe trasee reale, evaluare umană).

**Verdict asupra testului etichetelor:** utile pentru localizarea diferenței dintre cifre și interpretare, dar nu suficiente în forma actuală. Nu pot decide dacă trebuie păstrate potrivit criteriului formal din standardul experimental 19–22: ar trebui aplicată aceeași grilă, același numitor și aceeași unitate de numărare a supraafirmațiilor rapoartelor E1 și `cuprinsul-memoriei`, apoi solicitată aprecierea autorului privind lizibilitatea. Nu am efectuat această comparație și nu extrapolez din simplul număr al constatărilor de aici.

## 7. Verificare de acoperire a celor patru secțiuni solicitate

Tabelul indică inclusiv afirmațiile pentru care nu este necesară corectarea, nu doar problemele. Trimiterile C sunt la constatările detaliate din prezentul audit.

| Rânduri R | Afirmație / grup de afirmații | Evaluare |
|---|---|---|
| 13 | Scopul: comparație între patru politici principale de transmitere | Susținut de P 11–21, 79–91; corect delimitat ca design. |
| 15 | 72 cazuri, două familii, 14 pași, 6 cauze, modele, măsură, trei comparații, bootstrap | Susținut. „Dovada decisivă” este definiția operațională a generatorului, cu limitele C06–C09; precizează secundarele nominale și încercările invalide (C14, C16). |
| 17 | Procente, diferențe, IC, verdicte | Toate confirmate; zero diagnostic greșit după etichetă, dar un răspuns fără format (C03), Opus descriptiv (C12), prag Ap (C14). |
| 19 | Mesajul fără suficiente dovezi, marker, solicitări brute, robustețe, OOM, JSON | C01–C03, C05–C10. Suport clar pentru asociere și sensibilitatea fără OOM; mecanismul nu este izolat. |
| 21 | Cuvinte-cheie | Adecvate. |
| 29 | Sisteme existente și lipsa unei comparații a canalului | Noutatea trebuie limitată la literatura căutată (C15). |
| 31 | Întrebarea | Fidelă protocolului P 11. |
| 33 | Designul, cele 13 condiții, variantele, preînregistrare și abatere | Conform, cu 13 condiții la Sonnet și două celule Opus suplimentare; precizările C14, C16–C19. |
| 35 | Toate rezultatele, OOM, JSON | Numeric confirmat; distinge formatul, descriptivul și sensibilitatea (C03, C06, C10, C12, C14). |
| 37 | Markerul, motivul abținerii și generalizarea | Limitele enumerate sunt adecvate; reformulează mecanismul și markerul (C01–C02, C05, C13). |
| 39 | Keywords | Adecvate. |
| 344 | Diferența principală, întregul IC sub −10 | Confirmată. |
| 345–346 | Markerul, lipsa greșelilor, explicația formei, canale brute | Confirmare numerică, dar C01–C05 și C13 pentru interpretare. |
| 347 | 9B și Opus | Descriptiv susținut; fără verdict de mărime/model (C12). |
| 351–355 | Ce nu arată rezultatele | 352–354 sunt limite corecte; 351 markerul nu exclude lipsa semantică, 355 dependența cauzală OOM și JSON trebuie nuanțate (C02, C06, C10). |
| 359 | Sensibilitatea OOM | Cifre confirmate; atribuirea efectului ambiguității nu este identificată (C06). |
| 360 | Defecte W, avantajul C conservator, diferența Opus–Sonnet | Explicații plauzibile, nu testate; măsura defectelor trebuie revizuită (C07–C09). |
| 361 | Alegere forțată, ghicire, posibil efect mai mic | Corect formulată ca incertitudine și netestată. |
| 362 | 43 liste cu pasul critic pierdute prin format | Confirmată din răspunsuri brute; C10, C18 pentru exactitate. |
| 363 | Index, reper 75–83%, D 69,9% | Susținut de P 219–220, T 25, 33; am verificat primirea dovezii la D. Reperul presupune recunoaștere mecanică a celor patru verificări. |
| 364 | E = 100%, test de transmitere | Cifra corectă, exclusivitatea interpretării prea puternică (C13). |
| 365 | Configurațiile diferite Sonnet/Opus | Corect și important; blocuri de raționament T 17–31. |
| 369–374 | Recomandări, scoruri, tokeni, ApS, abținere | Tokenii și scorurile concordă; condiționarea pe dovadă, costul combinat și calitatea sfatului necesită C04, C10–C13. |
| 378–380 | Ce ar schimba verdictele | Cifrele confirmate; corectează logica echivalenței și multiplicitatea (C14). |
| 384–388 | Lecții de proces | Timeout și format susținute; validarea este AI; defectele materialului sunt reale, dar inventarul necesită C07–C08. Restaurarea jurnalului este declarată, nu am verificat copia de siguranță. |
| 392–396 | Întrebări deschise | Toate sunt marcate netestate; potrivite. Adaugă controlul semantic și coerența materialului. |
| 429 | Concluzia într-un paragraf | Verdictul confirmat; explicația, markerul, abținerile, OOM, JSON trebuie revizuite conform C01–C06, C10, C14. Limita la material și modele este adecvată. |

## 8. Conformitatea cu standardul `raport_model.md`

Raportul respectă structura de bază: rezumate structurate, întrebare și comparații, literatură delimitată în corp, metodă, audit/pilot/înghețare, flux și rezultate, discuție simetrică, limite, transparență, rolurile AI, concluzie, bibliografie și anexe. Renumerotarea capitolelor este corectă, pentru că nu există o serie de experimente anterioare comparabile (E 6, 62–64). Rezumatul și Abstractul includ cifre și IC, iar Abstractul declară auditul AI, lipsa peer review, înghețarea și excluderea pilotului (E 15, 19). Secțiunea 9 atribuie autorului deciziile și declară rolul distinct al instrumentelor (R 408–425; E 82).

Conformitatea este **substanțială, nu completă**. Abaterile concrete față de standard sunt C14 (reguli de decizie complet simetrice), C19–C21 (flux, validare, perechi discordante, simulare, anexe), C23 (reproducere). Eticheta pentru analiza post-hoc este explicită în §6.4, dar în rezumate și concluzie trebuie păstrată proveniența exploratorie a interpretărilor, nu doar rezultatul numeric. E 7, 9, 49–60, 72, 92–94. Nu am evaluat cerințele tipografice ale PDF-ului, întinderea pe pagini sau disponibilitatea publică anonimă a repo-ului.

## 9. Propuneri de text corectat pentru pasajele esențiale

Aceste texte sunt propuneri de revizuire a raportului, nu modificări ale acestuia și nu rezultate noi ale analizei oficiale.

### Rezumat — rezultate și concluzie

**Rezultate.** Sonnet a pus diagnosticul corect în 62,5% din rulările cu mesajul 4B și în 98,1% cu transcrierea completă: A − C = −35,6 pp (IC 95% [−44,0; −27,3]), **transcrierea e mai bună**. Comparațiile secundare nominale, fără ajustarea multiplicității, au fost D − C = −28,2 pp ([−37,0; −19,9]), **transcrierea e mai bună**, și Ap − A = +13,9 pp ([+4,2; +23,6]), **pașii aleși sunt mai buni decât mesajul** potrivit regulii preînregistrate; IC nu demonstrează un efect de cel puțin 10 pp pentru Ap. Nicio etichetă finală validă C1–C6 nu a fost greșită. Au existat 843 abțineri și un răspuns fără format, cu sens de abținere, în cele 2.824 de rulări ale consilierilor. Descriptiv, decalajul A − C a fost mai mic pentru Opus (−20,8 pp).

**Concluzie.** Pe acest material sintetic și sub instrucțiunea care permite abținerea, transcrierea completă a dus mai frecvent la diagnosticul corect decât mesajul liber compus de 4B. Markerul predefinit al dovezii a fost detectat în 96,3% din mesaje, dar nu măsoară fidelitatea semantică. Citirea exploratorie sugerează că lipsa verificărilor, contextul, contradicțiile și prezentarea dovezii contribuie la ratări; mecanismul nu a fost izolat. Fără cele 12 cazuri OOM, A − C rămâne clar negativă, iar Ap − A devine neconcludentă în analiza post-hoc. Majoritatea ratărilor Ap sunt asociate cu obiecte JSON neparsabile; recuperarea tolerantă a pașilor nu a fost testată. Rezultatele nu demonstrează calitatea sfatului sau eficacitatea pe traiectorii reale.

### Abstract — corecturi esențiale

**Background.** In the literature examined by our targeted search, we did not find a comparison of these handoff channels on the same frozen agent states.

**Results.** [Keep the original numerical estimates and confidence intervals.] The secondary comparisons are nominal, without multiplicity adjustment; the Ap − A interval excludes zero but does not establish an effect of at least 10 percentage points. No valid final C1–C6 diagnosis was incorrect; 843 misses were abstentions and one was a malformed answer expressing abstention. Descriptively, Opus narrowed the observed gap. Post hoc, excluding OOM cases left A − C at −25.6 pp and made Ap − A inconclusive. Most Ap misses occurred when the selection JSON could not be parsed.

**Conclusion.** On this synthetic material, full transcripts yielded more correct diagnoses than free-form messages from the 4B model. A predefined evidence marker was detected in 96.3% of messages, but this is not a semantic fidelity measure. Exploratory readings suggest several possible explanations for abstentions; the mechanisms were not isolated. Results are limited to the tested configurations, English, generated trajectories and the diagnosis metric.

### Concluzie §10 — paragraf propus

**FAPT** (T1, T2): pe cele 72 de incidente sintetice, Sonnet a pus diagnosticul corect în 62,5% dintre rulările A și în 98,1% dintre rulările C, diferența A − C fiind −35,6 pp (IC 95% [−44,0; −27,3]). Verdictul preînregistrat favorizează transcrierea, și în comparația secundară cu D. Nicio etichetă finală validă C1–C6 nu a fost greșită; ratările au fost abțineri sau, o dată, un răspuns fără format. **INFERENȚĂ:** prezența markerului în 96,3% din mesajele 4B și motivele invocate în răspunsuri sugerează că absența markerului nu este explicația dominantă; fidelitatea, contextul și forma dovezii pot contribui, fără ca mecanismul să fi fost izolat. Ap − A a îndeplinit regula secundară nominală, dar avantajul net este concentrat în cazurile OOM, iar analiza fără acestea, decisă post-hoc, este neconcludentă. **INCERTITUDINE:** recuperarea pașilor din JSON invalid și corectarea formulărilor materialului ar putea schimba rezultatele; nu au fost testate. Rezultatele privesc diagnosticul pe acest material generat și configurațiile de modele testate, nu calitatea sfatului ori succesul unui agent real.

## 10. Verdict simetric final

### Ce susține încrederea în raport

**Dovezi efectiv prezente:**

1. Date brute accesibile și consistente cu cheia celor 72 de cazuri: verificarea independentă a celor 2.824 de răspunsuri finale reproduce fiecare scor din CSV și toate categoriile din T2, fără discrepanțe. A − C are 44 cazuri în favoarea C, 28 egale și zero în favoarea A. Acesta este un argument puternic în favoarea rezultatului măsurat, nu în favoarea oricărei explicații a lui. `data/consilier_principal.jsonl` 1–2824; S 2–73; T 9, 17–31.
2. Decizia statistică este simetrică, predefinită și confirmată inclusiv de un bootstrap independent cu alt seed. Rezultatul principal rămâne clar negativ fără OOM, iar secundara fragilă Ap este dezvăluită, nu ascunsă. P 387–415; J 189–244.
3. Pilotul, mini-pilotul, abaterea de infrastructură, defectele materialului și lipsa validării umane sunt declarate. Tagurile și comparația lor susțin continuitatea codului central. P 473–537; R 193–248; comparația Git. C17–C20 cer corecturi de transparență, nu refacerea rezultatului principal.
4. Rezultatul oferă o decizie practică limitată și utilă: pe astfel de incidente cu runbook explicit, la aceste modele și sub instrucțiunea cu abținere, trimiterea transcrierii a crescut rata diagnosticelor corecte. T 9, 17, 24. Nu demonstrează că mai mult context este mereu mai bun.

**Dovezi suplimentare care ar crește încrederea:** reproducerea bit-cu-bit dintr-o clonă separată cu amprente verificate și commit final identificat; verificare umană oarbă a fidelității și a calității sfatului; corectarea inventarului contradicțiilor cu reguli semantice; un experiment nou, preînregistrat, cu material coerent și trasee reale; comparație controlată între mesaj parafrazat fidel și ieșire brută.

### Ce l-ar face nedemn de încredere

| Condiție de infirmare / pierdere a încrederii | Ce dovadă ar susține-o | Situația în auditul de față |
|---|---|---|
| Scorarea, denominatorii ori perechile nu reproduc rezultatul principal | Oracol independent pe jurnalele complete produce altă estimare/alt verdict, sau celule pierdute nejustificat | Nu s-a observat: zero diferențe în scorurile pe caz, toate perechile prezente. |
| Preînregistrarea este retroactivă ori există schimbări nepermise selectate după rezultat | Istoric Git, amprente și jurnale arată schimbări la prompturi, cazuri, măsură sau prag după rezultate, nedeclarate | Nu s-a găsit asemenea dovadă; comparația tagurilor susține schimbarea tehnică documentată. Verificarea completă a amprentelor și a patchurilor auxiliare rămâne de făcut. |
| Materialul favorizează artificial C, iar rezultatul nu se menține când este valid | Replicare preînregistrată pe material reparat, cu aceeași măsură, dă echivalență, neconcludență sau A superior; ori verificare semantică arată că sarcina nu are o cauză identificabilă conform runbook-ului | Defectele OOM și cronologia sunt reale. Sensibilitatea fără OOM menține A − C; nu există replicare cu material corectat. Nu justifică generalizare la sarcini reale. |
| Raportul continuă să pretindă mecanismul demonstrat, absența erorilor în sfat ori avantajul economic ApS | C01–C13: markerul nu este semantic, regexurile au fals pozitive, costul combinat ApS depășește C, efectul sfatului nu a fost măsurat | Dovezi deja prezente împotriva acestor formulări; dacă rămân, interpretarea raportului nu merită aceeași încredere ca rezultatul numeric. |
| Se rescriu retroactiv protocolul, codul, citirea post-hoc ori T1 pentru a elimina neconcordanțe | Versiuni și amprente incompatibile, lipsa datării sau eliminarea artefactelor inițiale | Nu a fost făcută o asemenea operație în acest audit; corecturile propuse sunt documentare sau analize exploratorii separate. |

Pentru verdictul experimentului însuși, o replicare preînregistrată ar favoriza mesajul dacă IC A − C ar fi strict peste zero și estimarea ≥+10 pp; ar arăta echivalență practică dacă IC ar fi strict în ±10 pp. În sens invers, C este favorizată de un IC strict sub zero și estimarea ≤−10 pp. Orice altă situație este neconcludentă (sau neestimabilă când lipsesc toate perechile), exact după P 387–397. Același principiu trebuie aplicat fără preferință de direcție în replicările viitoare.

**Concluzia evaluatorului:** experimentul este valoros ca test controlat al politicilor de transmitere a informației, iar rezultatul său principal este bine susținut de datele disponibile. Nu este însă un test cauzal izolat al formei mesajului și nu este un test al performanței unui agent real. Problemele cele mai importante sunt în analiza exploratorie a mecanismului, în măsurarea neconcordanțelor materialului, în costul ApS și în concordanța documentară protocol–parser. Nu recomand modificarea verdictului A − C, eliminarea post-hoc a cazurilor din analiza confirmatorie sau repetarea experimentului doar pentru a obține un rezultat mai favorabil. Recomand **corectarea raportului și publicarea rezultatului cu limitele explicitate**, păstrând toate datele și versiunile existente. În forma actuală, încrederea este ridicată în rezultatul numeric pentru materialul rulat, moderată în interpretarea mecanistică și insuficientă pentru concluzii generale despre agenți reali ori economia canalelor.
