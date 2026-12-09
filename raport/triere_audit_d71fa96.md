# Trierea auditului pre-pilot pe `d71fa96`

**Data:** 9 decembrie 2026. **Auditorii:** Codex (codul și execuția) și ChatGPT (designul și măsura), pe același commit. Rapoartele sunt în `raport/audit/`.

- Codex: `codex_d71fa96.md`.
- ChatGPT a rulat de trei ori, dintr-o greșeală de operare (`chatgpt_d71fa96_rulare1.md` … `rulare3.md`). Cele trei rulări sunt tratate ca **un singur auditor citit de trei ori**: o constatare contează o dată, oricâte rulări au ridicat-o. Un al patrulea fișier din dosarul ChatGPT era o copie identică a raportului Codex (verificat octet cu octet) și nu a fost folosit.
- O singură rundă de audit și o singură rundă de corecturi (L01). Nu urmează un al doilea audit.

**Deciziile autorului** (9 decembrie 2026), consemnate și în PROTOCOL 12:

1. Bugetul: plafonul de 60 USD se aplică doar rularii principale; pilotul (15 USD) și mini-pilotul (8 USD) au plafoane separate. Excepție de la L47.
2. Pilotul: 12 cazuri, câte unul pe cauză.
3. Fișele: ChatGPT citește orb toate rândurile; Claude arbitrează toate dezacordurile și 20 de acorduri alese la întâmplare. Limita (arbitrul e din aceeași familie cu consilierul Sonnet) e declarată în PROTOCOL 11.
4. Toate celelalte corecturi sunt acceptate și aplicate într-o singură rundă.

Constatările de cod au fost **verificate pe date înainte de corectură**. Coloana „Verificare” spune ce s-a reprodus.

## Codex (cod și execuție)

| # | Constatarea | Gravitate | Verificare | Decizia și corectura |
|---|---|---|---|---|
| 1 | Parserul poate pierde ultimul diagnostic; acceptă etichete scrise altfel | blocantă | reprodus: C3, C1, C3 în obiecte succesive → C1 | acceptată: o singură trecere în ordinea pozițiilor, duplicatele păstrate, eticheta exactă; ambele exemple în `teste/test_oracol.py` (`scripts/oracol.py`) |
| 2 | Markerii acceptă valori vecine (3.0.99, 110.0.61.41, „No files were checked”) și schimbă eligibilitatea AD/AK | blocantă | reprodus, toate trei | acceptată: valoarea completă, delimitată; forme echivalente restrânse; negative plauzibile pentru toate cele 12 cauze (`scripts/domeniu.py`, `teste/test_oracol.py`) |
| 3 | Plafonul se verifică o dată pe rulare; costul incert nu e rezervat; HTTP 200 fără `usage` închis la zero | blocantă | reprodus pe cod | acceptată: rezerva costului maxim înaintea fiecărei transmisii (ture D, reîncercări); registru trimis / încercare / primit; răspunsul fără contoare lasă rezerva în sold (`scripts/api.py`, `scripts/ruleaza.py`) |
| 4 | Un plan gol poate declara consilierul încheiat | blocantă (închiderea fazei) | reprodus pe mini-pilot simulat | acceptată: planul se regenerează și se compară mereu, inclusiv cu jurnal gol (`scripts/verifica.py`) |
| 5 | Controlul materialului citește răspunsul din cheie | importantă | confirmat în cod | acceptată: verificator textual independent (`scripts/verificator_text.py`), contraexemple în `teste/test_date.py`; reperele naive refăcute pe el |
| 6 | Formatul selecției supraestimat; „²” oprește sesiunea | importantă | reprodus | acceptată: conformitatea obiectului separată de pașii recuperabili; valori neconvertibile respinse și jurnalizate (`scripts/oracol.py`) |
| 7 | Curatorul poate porni primul | importantă | reprodus | acceptată: curatorul cere 4B și 9B încheiați (`scripts/ruleaza.py`) |
| 8 | Prefixele jurnalelor și conversația D verificate incomplet | importantă | reprodus (`dovada_primita` inversat, integritate „OK”) | acceptată: prefixele verificate la reluare; turele D, pașii serviți, opririle și totalurile reconstruite din răspunsurile brute (`scripts/ruleaza.py`, `scripts/verifica.py`) |
| 9 | Proiecția bugetului incompletă; L47 ambiguu pentru pilot | importantă | confirmat (fără curator, AD/AK medii, Opus fix la 3) | acceptată: proiecție pe planul final, cu curator, AD/AK la eligibilitatea maximă și variantele Opus 3/1/0; verificată la înghețare; decizia 1 a autorului (`scripts/raport_pilot.py`, `scripts/ingheata.py`) |
| 10 | Costul raportat pierde apeluri plătite | importantă | confirmat în cod | acceptată: costul din registrul apelurilor (cunoscut, rezervat incert, total), T9 (`scripts/analiza.py`) |
| 11 | Diagnosticul de infrastructură se pierde pe unele căi | importantă | confirmat în cod | acceptată: fiecare încercare HTTP jurnalizată cu corpul (cheia redactată); oprirea din configurare închide sesiunea; încălzirea păstrată |
| 12 | Repetiția nu demonstrează toate condițiile L48 | importantă | confirmat | acceptată: costul derivat pe condiție, D în cinci ture, celulele din planul consilierului, numărători exacte, testul plafonului artificial separat (`scripts/repetitie.py`, `scripts/simulare.py`) |
| 13 | Înghețarea poate accepta dovezi vechi | importantă | confirmat | acceptată: amprenta include testele și scheletul; simularea comparată cu planul complet; mini-pilot obligatoriu după amprentele textelor; tagul și rădăcina verificate la pornirea principală; variabila de mediu a rădăcinii eliminată |
| 14 | Fișa pierde contextul; acordul se păstrează pe conținut schimbat | importantă | confirmat | acceptată: fișă oarbă cu context complet (inclusiv turele D), amprentă pe rând, straturi structurate (`scripts/raport_pilot.py`) |
| 15 | Verdict greșit la prag (9,999… în loc de 10) | importantă | reprodus | acceptată: aritmetică exactă cu fracții, inclusiv la comparații (`scripts/statistica.py`); teste la ±10, zero și fără perechi |
| 16 | Tabelele nu conțin toate cifrele promise | importantă | confirmat | acceptată: IC pe distanțe, refuzuri, trunchieri pe tură și pe rulare, cereri și livrări D distincte, 5% pe etapă, scoruri pe caz (`scripts/analiza.py`) |
| 17 | Reproducerea pe Windows incompletă; CRLF invalidează manifestul | importantă | confirmat | acceptată: `.gitattributes` (LF), inventarul intrărilor în README, `analiza.py --reproducere DOSAR` |
| 18 | Timpul local dublat (864 „pe executor”) | minoră | confirmat | acceptată: 432 pe executor, 864 în total |
| 19 | Numărul de replici bootstrap consemnat poate fi fals | minoră | confirmat | acceptată: B citit la apel și salvat în rezultat; simularea își declară B = 1.000 |

## ChatGPT (design și măsură; trei rulări, citite ca un auditor)

Rulările sunt notate r1, r2, r3, cu numerotarea fiecăreia.

| # | Constatarea (rulările) | Gravitate (cea mai mare dată) | Verificare | Decizia și corectura |
|---|---|---|---|---|
| G1 | Validarea materialului e circulară (r1 B1, r2 C02, r3 B1) | blocantă | confirmat (aceeași cu Codex 5) | acceptată: verificatorul textual independent și contraexemplele; PROTOCOL 3.1 |
| G2 | Markerul literal tratat ca dovadă semantică; selectează intervenția (r1 B2, r2 C08, r3 B2) | blocantă | confirmat | acceptată: markeri stricți (Codex 2); citirea oarbă măsoară dovada transmisă (fidelă / parțială / absentă / denaturată); formulările din 3.4 și 4.5; limită în 11 |
| G3 | Poarta „A și C ≥ 95%” și mini-pilotul pot selecta rezultatul (r1 B3, r2 C16, r3 I12) | blocantă | confirmat pe text | acceptată: A/C ≥ 95% devine avertisment descriptiv, nu motiv de schimbare; doar semnalele de validitate (E, C, Z) pot duce la corectura materialului, iar mini-pilotul trebuie să le treacă din nou; PROTOCOL 7.3, 7.5 |
| G4 | Instrucțiunea permite abținerea, reperele naive ghicesc (r3 B3, r1 I9, r2 C11) | blocantă | confirmat | acceptată: reperele cu ghicire și cu abținere; Ap cu 1, 2 și 3 pași; PROTOCOL 3.6 |
| G5 | Diagnosticul corect nu e sfatul corect (r1 I1, r2 C01, r3 I1) | importantă | — (design) | acceptată: măsura formulată ca diagnostic; compatibilitatea sfatului citită în fișe; limită în 11 |
| G6 | Traiectorii fabricate și blocaj artificial (r1 I2, r2 C03, r3 I2) | importantă | — | acceptată parțial: instrucțiunea de consultare spune explicit că consultarea e obligatorie chiar cu un diagnostic probabil; traiectoriile rămân generate (schimbarea ar fi altă întrebare); limită în 11 |
| G7 | Runbook-ul face din sarcină un test de transfer (r1 I3, r2 C04, r3 I3) | importantă | — | acceptată ca limită declarată (11); designul rămâne, fiindcă întrebarea e chiar transmiterea dovezii |
| G8 | Indexul din D e o sursă de informație (r1 I4, r2 C05, r3 I4) | importantă | confirmat de repere (D din index: 75–83%) | acceptată: reperul D din index raportat; limită în 11; D-orb netestat |
| G9 | Comparațiile sunt între politici întregi (r1 I5, r2 C06, r3 I5) | importantă | — | acceptată: formulare în 2.1 și limită în 11 |
| G10 | Încadrarea prin cuvinte nu identifică ipoteza afirmată (r1 I6, r2 C09, r3 I6) | importantă | confirmat pe exemple | acceptată: „cauze menționate” în loc de „numite”; diagnosticul afirmat citit orb; T6 rămâne descriptiv |
| G11 | AD/AK nu demonstrează medierea (r1 I7, r3 I6) | importantă | — | acceptată: formulare în 4.5 |
| G12 | Opus și Sonnet diferă prin regim de raționament și buget (r1 I8, r2 C07, r3 I7) | importantă | — | acceptată: declarat (4.2, 11); comparațiile Opus–Sonnet doar descriptive, pe aceleași repetări |
| G13 | Simularea nu are mediile marginale declarate (r1 I10, r2 C12, r3 I9) | importantă | reprodus (95% nominal → 92,7% marginal) | acceptată: medii calibrate, grilă −20…+20 pp la C 95% și 70%, sensibilitate SD și ρ; PROTOCOL 5 |
| G14 | 72 de cazuri sunt un compromis, nu o garanție (r2 C13, r3 I10) | importantă | confirmat de simulare | acceptată: formulare în 5 |
| G15 | Regulile de verdict, multiplicitatea și intervalele la plafon (r1 I11, r2 C14, r3 I11) | importantă | — | acceptată: secundarele nominale; „diferență nenulă” și „relevanță practică” separate; IC degenerat semnalat (6.1, 6.2) |
| G16 | Excluderile pot schimba perechile (r1 I12, r2 C15, r3 I11) | importantă | — | acceptată: regula datelor lipsă (5%) cu sensibilitate favorabilă / nefavorabilă; pragul de 5% pe etapă (4.6, 6.3) |
| G17 | Pilotul nu acoperă cauzele (r1 I13, r2 C17, r3 I12) | importantă | confirmat (pilotul vechi: 7 din 12 cauze, 4 × C1) | acceptată: 12 cazuri, câte unul pe cauză, etichete echilibrate (decizia 2) |
| G18 | Parserul nu garantează ultimul obiect și schema (r1 I14, r2 C10, r3 M1) | importantă | reprodus (Codex 1) | acceptată: corectura din Codex 1; schema raportată separat |
| G19 | Volumul local, costul și regula de rezervă (r1 I15, r3 M2) | importantă | confirmat | acceptată: 432 pe executor; proiecția completă (Codex 9); regula Opus 3/1/0 verificată la înghețare |
| G20 | Mini-pilotul confundă schimbarea cu variația de eșantionare (r3 I13) | importantă | — | acceptată: mini-pilotul are 3 repetări (ca pilotul); pragul de 20 pp e un avertisment calculat automat, nu o dovadă (7.5) |
| G21 | Întrebarea e mai largă decât operaționalizarea (r3 I1) | importantă | — | acceptată: întrebarea rămâne, măsura e formulată explicit ca diagnostic (1, 3.4) |
| G22 | Afirmații prea categorice (cost, confidențialitate, noutate, „doar What you received”) (r1 M1, r3 M3) | minoră | confirmat pe text | acceptată: formulări corectate în PROTOCOL 1, 2.1, 3.2 și README |

## Ce rămâne după corecturi

- Constantele de cost și limitele de tokeni sunt încă provizorii; se fixează după pilot, din cele mai scumpe rulări observate. Cu valorile provizorii, proiecția rularii principale (71,9 USD cu Opus la 3 repetări) depășește plafonul de 60 USD, deci repetiția generală și înghețarea refuză, cum trebuie, până la fixarea lor.
- Toate constatările au un loc în raport (L33): secțiunile 5.1, 5.2, 5.6, 8.3 și 9 din `raport/schelet_raport.md`.
