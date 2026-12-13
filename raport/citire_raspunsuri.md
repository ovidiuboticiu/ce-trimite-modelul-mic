# Citirea răspunsurilor (rularea principală Q58)

Etapa din PROTOCOL 9, după analiza oficială și validarea oracolului. Totul aici e **descriptiv și post-hoc**, fără verdict. Cifrele vin din `raport/citire_raspunsuri.py` (rezultatul în `raport/citire_raspunsuri.json`), care citește doar datele brute și scorurile pe caz.

Numărătorile pe motive se fac cu expresii regulate pe textul răspunsurilor. Sunt aproximări, verificate prin citirea a câteva zeci de exemple. Intervalele post-hoc folosesc aceeași procedură de bootstrap ca analiza oficială, dar pe submulțimi alese după rulare, deci sunt orientative.

## 1. Consilierul nu greșește: se abține

În toate cele 2.824 de rulări ale consilierului nu există niciun diagnostic greșit (T2: coloana „greșit” e 0 peste tot). Orice rulare care nu e corectă e o abținere (`UNKNOWN`) sau, o singură dată, un răspuns fără format. Asta schimbă felul în care trebuie citit „mai slab” din T1: canalul slab nu îl duce pe consilier pe o pistă greșită, ci îl lasă fără destule dovezi ca să numească o cauză.

## 2. De ce se abține consilierul la A (mesajul executorului)

Sonnet/A are 81 de rulări necorecte, toate abțineri, cu excepția unui răspuns fără format. Motivele invocate (o rulare poate avea mai multe):

| Motivul invocat | Sonnet/A (81) | Opus/A (56) | Sonnet/A9 (86) |
|---|---|---|---|
| executorul n-a verificat toate cauzele din runbook | 46 | 25 | 56 |
| cere ieșirea brută a comenzilor, nu rezumatul | 36 | 37 | 25 |
| OOM: linia citată nu e o ucidere la limita de memorie | 34 | 17 | 35 |
| mesajul nu conține rezultate (doar „Action: …”) | 7 | 5 | 5 |
| fără motiv recunoscut automat | 7 | 6 | 10 |

**Tiparul citit:** în majoritatea abținerilor, executorul a numit cauza corectă, dar consilierul n-a acceptat-o. Mesajul afirma diagnosticul fără ieșirea comenzii sau cu cauze lăsate neverificate, iar runbook-ul spune că exact o cauză e responsabilă. Exemplu (W33-A-sonnet-r1): consilierul cere verificarea a două cauze sărite și a textului complet din jurnal înainte să accepte OOM-ul.

Selecția de pași (Ap) evită exact asta: consilierul primește ieșirile brute, nu o afirmație despre ele.

## 3. Cauzele OOM: o ambiguitate a materialului

Runbook-ul cere „o ucidere la limita de memorie” (memory-limit kill), dar linia din material e `Out of memory: Killed process …`, adică formularea unei ucideri OOM globale a nucleului. Consilierii observă diferența când primesc doar afirmația executorului:

| Condiția | Corecte pe cele 12 cazuri OOM (36 de rulări) |
|---|---|
| Sonnet/A | 2 |
| Sonnet/A9 | 7 |
| Opus/A | 9 |
| Sonnet/D | 11 |
| Sonnet/Ap | 26 |
| Sonnet/C | 33 |
| Opus/C | 36 |
| Sonnet/E | 36 |

Cu toată transcrierea (C) sau cu dovada singură (E), consilierul acceptă linia: vede că celelalte cauze sunt excluse. Cu mesajul executorului (A), aproape niciodată. Partea din efectul A − C care vine din cazurile OOM depinde deci de o formulare a materialului.

**Sensibilitate post-hoc, fără cele 12 cazuri OOM (60 de cazuri):**

| Comparația | Toate cele 72 de cazuri | Fără OOM |
|---|---|---|
| A − C | −35,6 pp [−44,0; −27,8] | −25,6 pp [−32,8; −18,9] |
| D − C | −28,2 pp [−37,0; −19,9] | −21,7 pp [−30,6; −13,3] |
| Ap − A | +13,9 pp [+4,2; +23,6] | +3,3 pp [−6,1; +12,8] |

A − C și D − C rămân clar sub pragul de −10 pp. **Avantajul Ap − A vine însă aproape în întregime din cazurile OOM.** Fără ele, intervalul atinge zona de echivalență și ar fi neconcludent după regulile din protocol. Verdictul oficial rămâne cel din T1, dar raportul trebuie să spună asta explicit.

(Intervalul A − C pe toate cazurile diferă la a doua zecimală de T1, −27,8 față de −27,3, pentru că seedul bootstrapului e altul. Cifra oficială e cea din T1.)

## 4. Neconcordanțele materialului W

Două defecte de material, intrate la corectura de după pilot (7.4) și neprinse de mini-pilot:

1. **Certificatul.** În 21 din cele 36 de cazuri W, pasul de zgomot `ls /etc/<serviciu>` listează `db.conf logging.ini service.env`, fără `db-client.pem`, deși runbook-ul (după corectură) și pasul cu `openssl` citesc acel fișier.
2. **Ceasul.** În toate cazurile W, orele din pașii de zgomot nu sunt monotone: erorile nginx de la 03:44 și 03:52 apar înainte ca `date -u` să arate 03:41.

**Efectul:** consilierii care văd toată transcrierea pot observa contradicțiile.

| Condiția | Necorecte | Din care invocă una dintre neconcordanțe |
|---|---|---|
| Opus/C | 11 | 10 |
| Sonnet/C | 4 | 1 |
| Sonnet/B | 144 | 5 |
| alte condiții | — | 0–1 |

Opus refuză diagnosticul în 10 rulări C spunând că transcrierea se contrazice și cere refacerea verificărilor. Pe acest material, prudența e justificată. Defectul coboară scorul transcrierii, deci A − C e mai degrabă subestimat. **Diferența Opus − Sonnet la C (−3,2 pp, T3) e însă probabil un artefact:** Opus observă neconcordanțele mai des.

## 5. Selecția de pași (Ap) și indexul (D): pierderea e mecanică

| Condiția | Obiect valid, cu pasul critic | Obiect valid, fără pasul critic | Fără obiect valid (JSON invalid) |
|---|---|---|---|
| Sonnet/Ap (4B) | 165 / 165 corecte | 0 / 5 | 0 / 46 |
| Sonnet/Ap9 (9B) | 146 / 146 | 0 / 1 | 0 / 69 |
| Sonnet/ApS (curatorul Sonnet) | 215 / 215 | 0 / 1 | — |

- La Ap, consilierul e corect **ori de câte ori** primește pasul critic. Toată pierderea vine din selecțiile fără obiect valid (regula strictă pentru JSON, decizia autorului din 7.5) și din câteva selecții care ratează pasul critic.
- **Selecțiile fără obiect valid nu sunt selecții proaste, ci JSON stricat.** În toate cele 46 de selecții 4B fără obiect valid, lista `"steps"` se poate citi, iar în 43 dintre ele conține pasul critic. La 9B: 69 lizibile, 68 cu pasul critic. Greșeala tipică e ghilimelele lipsă la începutul ipotezei (W17-r1-selectie-4B: pașii 9, 11 și 7, corecți, dar obiectul invalid). Regula strictă, păstrată de autor înainte de date (7.5), le-a trimis consilierului ca „niciun pas”. Ap măsoară deci, în mare parte, disciplina de format a lui 4B, nu alegerea pașilor.
- ApF (aceiași pași, plus ipoteza lui 4B) dă exact aceleași 165 de rulări corecte: ipoteza atașată nu schimbă nimic.
- La D, consilierul a cerut mereu 3 pași într-o singură cerere (2 ture). E corect în toate cele 151 de rulări în care pașii ceruți includ dovada critică și în niciuna dintre celelalte (T2, nota de sub tabel). Limita lui D e alegerea pașilor din index, nu interpretarea lor.

## 6. Mesajele executorilor

- Markerul literal al dovezii apare în 96,3% din mesajele 4B și 98,1% din mesajele 9B (T5). Citirea oarbă confirmă markerul în 12 din 12 mesaje.
- Încadrarea „mixtă” (195 din 216 la 4B) înseamnă de obicei un mesaj care trece prin toate cauzele din runbook, cu excluderi și cu o concluzie. Nu înseamnă neapărat un mesaj confuz. Măsura automată a încadrării e grosieră și rămâne descriptivă.
- **Cazurile în care executorul numește o altă cauză decât cea corectă sunt rare.** Când se întâmplă, consilierul o corectează uneori din observațiile citate în mesaj (W18-A: 4B spune C3, consilierul numește C1 din ieșirea citată).
- Câteva mesaje 4B sunt doar „Action: Consultation with senior expert”. Consilierul se abține corect (7 rulări Sonnet).

## 7. Ce rămâne pentru raport

- Verdictul principal A − C e robust la toate cele trei citiri de mai sus: abțineri, nu erori; fără OOM; neconcordanțele lovesc C, nu A.
- Ap − A trebuie raportat cu sensibilitatea fără OOM: efectul e real pe material, dar concentrat pe o familie de cauze cu o formulare ambiguă. Iar pierderea lui Ap față de C vine aproape toată din formatul JSON, nu din alegerea pașilor.
- Opus − Sonnet la C nu se interpretează.
- Lecții noi: verificarea automată a coerenței materialului (fișiere listate față de fișiere citite, ceas monoton, formularea dovezii față de criteriul din runbook), rulată după orice corectură a materialului, nu doar la generare.
