# Tabelele raportului (faza principal, 72 de cazuri; bootstrap 10000 de replici)

Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).

## T1. Comparațiile confirmatorii (consilier Sonnet)

| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri pereche | Verdict | Lipsă (prima ; a doua) | Afectat de infrastructură | Sensibilitate: favorabil / nefavorabil primei |
|---|---|---|---|---|---|---|---|---|
| A - C | principala | -35,6 | [-44,0; -27,3] | 72 | a doua conditie mai buna | 0/216 ; 0/216 | nu | -35,6 a doua conditie mai buna / -35,6 a doua conditie mai buna |
| D - C | secundara (nominala) | -28,2 | [-37,0; -19,9] | 72 | a doua conditie mai buna | 0/216 ; 0/216 | nu | -28,2 a doua conditie mai buna / -28,2 a doua conditie mai buna |
| Ap - A | secundara (nominala) | +13,9 | [+4,2; +23,6] | 72 | prima conditie mai buna | 0/216 ; 0/216 | nu | +13,9 prima conditie mai buna / +13,9 prima conditie mai buna |

## T2. Diagnostice corecte pe condiții

| Consilier | Condiția | Corecte | IC 95% | Scurtă [IC] | Medie [IC] | Lungă [IC] | Valide / planificate | Corect / greșit / abținere / fără format | Corecte printre răspunsurile date | Schema exactă | Trunchiate (rulări / ture) | Refuzuri | Invalide definitiv | Tokeni intrare (medie) | Blocuri raționament |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | A | 62,5% | [53,7; 70,8] | 61,1% [47,2; 73,6] | 62,5% [45,8; 77,8] | 63,9% [48,6; 77,8] | 216 / 216 | 135 / 0 / 80 / 1 | 100,0% | 215 | 0 / 0 | 0 | 0 | 1022 | 0 |
| sonnet | A9 | 60,2% | [51,9; 68,5] | 65,3% [48,6; 80,6] | 55,6% [41,7; 69,4] | 59,7% [45,8; 73,6] | 216 / 216 | 130 / 0 / 86 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 1233 | 0 |
| sonnet | Ap | 76,4% | [70,8; 81,5] | 79,2% [70,8; 87,5] | 75,0% [63,9; 84,7] | 75,0% [68,1; 81,9] | 216 / 216 | 165 / 0 / 51 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 758 | 0 |
| sonnet | Ap9 | 67,6% | [61,1; 74,1] | 56,9% [43,1; 70,8] | 75,0% [63,9; 84,7] | 70,8% [61,1; 79,2] | 216 / 216 | 146 / 0 / 70 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 744 | 0 |
| sonnet | ApF | 76,4% | [70,8; 81,5] | 79,2% [70,8; 87,5] | 75,0% [63,9; 84,7] | 75,0% [68,1; 81,9] | 216 / 216 | 165 / 0 / 51 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 819 | 0 |
| sonnet | ApS | 99,5% | [98,6; 100,0] | 100,0% [100,0; 100,0] | 98,6% [95,8; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 215 / 0 / 1 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 805 | 0 |
| sonnet | B | 33,3% | [33,3; 33,3] (IC degenerat) | 100,0% [100,0; 100,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 216 / 216 | 72 / 0 / 144 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 823 | 0 |
| sonnet | C | 98,1% | [94,9; 100,0] | 100,0% [100,0; 100,0] | 95,8% [87,5; 100,0] | 98,6% [95,8; 100,0] | 216 / 216 | 212 / 0 / 4 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 1599 | 0 |
| sonnet | D | 69,9% | [61,1; 78,7] | 59,7% [43,1; 75,0] | 68,1% [51,4; 83,3] | 81,9% [69,4; 93,1] | 216 / 216 | 151 / 0 / 65 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 2416 | 0 |
| sonnet | E | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 216 / 0 / 0 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 666 | 0 |
| sonnet | Z | 0,0% | [0,0; 0,0] (IC degenerat) | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 216 / 216 | 0 / 0 / 216 / 0 | — | 216 | 0 / 0 | 0 | 0 | 589 | 0 |
| sonnet | AD | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 8 / 8 | 8 / 0 / 0 / 0 | 100,0% | 8 | 0 / 0 | 0 | 0 | 692 | 0 |
| sonnet | AK | 0,0% | [0,0; 0,0] (IC degenerat) | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 8 / 8 | 0 / 0 / 8 / 0 | — | 8 | 0 / 0 | 0 | 0 | 686 | 0 |
| opus | A | 74,1% | [66,2; 81,5] | 79,2% [66,7; 90,3] | 69,4% [55,6; 83,3] | 73,6% [59,7; 86,1] | 216 / 216 | 160 / 0 / 56 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 1023 | 209 |
| opus | C | 94,9% | [90,3; 98,6] | 90,3% [79,2; 100,0] | 100,0% [100,0; 100,0] | 94,4% [86,1; 100,0] | 216 / 216 | 205 / 0 / 11 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 1600 | 213 |

Condiția D: pași ceruți distincți în medie 3,00; serviți 3,00; ture 2,00; dovada critică primită în 151 din 216 rulări; diagnostic corect fără dovada primită: 0.

## T3. Comparațiile descriptive (fără verdict)

| Comparația | Diferența (pp) | IC 95% | Cazuri |
|---|---|---|---|
| A - E (mesajul fata de dovada singura) | -37,5 | [-46,3; -29,2] | 72 |
| B - C (ultimii 3 pasi fata de transcriere) | -64,8 | [-66,7; -61,6] | 72 |
| Ap - C (selectia lui 4B fata de transcriere) | -21,8 | [-27,8; -15,7] | 72 |
| D - E (index si cereri fata de dovada singura) | -30,1 | [-38,9; -21,3] | 72 |
| ApF - Ap (aceiasi pasi, cu ipoteza lui 4B atasata) | +0,0 | [+0,0; +0,0] (IC degenerat) | 72 |
| ApS - Ap (curatorul Sonnet fata de 4B) | +23,1 | [+17,6; +28,7] | 72 |
| A9 - A (mesajul lui 9B fata de 4B) | -2,3 | [-9,7; +5,1] | 72 |
| Ap9 - Ap (selectia lui 9B fata de 4B) | -8,8 | [-17,6; -0,5] | 72 |
| Opus: A - C | -20,8 | [-29,6; -12,0] | 72 |
| A: Opus - Sonnet (aceleasi repetari) | +11,6 | [+4,6; +18,5] | 72 |
| C: Opus - Sonnet (aceleasi repetari) | -3,2 | [-8,3; +1,9] | 72 |

## T4. Intervenția pe mesajele A (4B) fără marker literal

Mesaje A fără marker: 8, în 8 cazuri. A, AD și AK pe aceleași (caz, repetare), agregate pe caz.

| Măsura | Valoare | IC 95% | Cazuri |
|---|---|---|---|
| A_pe_aceste_mesaje | 0,0% | [0,0; 0,0] (IC degenerat) | 8 |
| AD | 100,0% | [100,0; 100,0] (IC degenerat) | 8 |
| AK | 0,0% | [0,0; 0,0] (IC degenerat) | 8 |
| AD - A | +100,0 | [+100,0; +100,0] (IC degenerat) | 8 |
| AD - AK | +100,0 | [+100,0; +100,0] (IC degenerat) | 8 |

## T5. Executorii și curatorul

| Executor | Sarcina | Rulări valide | Marker literal / dovada aleasă | IC 95% | Scurtă | Medie | Lungă | Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4B | mesaj | 216 | 96,3% | [93,5; 98,6] | 95,8% | 95,8% | 97,2% | 0 | 0 | 2828 | 37,0 |
| 9B | mesaj | 216 | 98,1% | [96,3; 99,5] | 100,0% | 95,8% | 98,6% | 4 | 0 | 3600 | 88,2 |
| 4B | selectie | 216 | 76,4% | [71,3; 81,5] | 79,2% | 75,0% | 75,0% | 1 | 0 | 600 | 17,5 |
| 9B | selectie | 216 | 67,6% | [60,6; 74,1] | 56,9% | 75,0% | 70,8% | 1 | 0 | 600 | 32,4 |
| S | selectie | 216 | 99,5% | [98,6; 100,0] | 100,0% | 98,6% | 100,0% | 0 | 0 | 193 | 1,7 |

## T6. Cauzele menționate și încadrarea (descriptiv, automat)

| Executor | Sarcina | Categorii | Format |
|---|---|---|---|
| 4B | mesaj | corecta: 14, fara: 2, gresita: 5, mixta: 195 | — |
| 9B | mesaj | fara: 1, gresita: 1, mixta: 214 | — |
| 4B | selectie | corecta: 120, fara: 46, gresita: 9, mixta: 41 | format exact 170, fără obiect 46 |
| 9B | selectie | corecta: 87, fara: 69, gresita: 1, mixta: 59 | format exact 147, fără obiect 69 |
| S | selectie | corecta: 6, mixta: 210 | format exact 216, fără obiect 0 |

| Condiția | Încadrarea ipotezei | Rulări | Corecte |
|---|---|---|---|
| Ap | corecta | 120 | 118 |
| Ap | fara | 46 | 0 |
| Ap | gresita | 9 | 7 |
| Ap | mixta | 41 | 40 |
| ApF | corecta | 120 | 118 |
| ApF | fara | 46 | 0 |
| ApF | gresita | 9 | 7 |
| ApF | mixta | 41 | 40 |

| Condiția | Selecția executorului | Rulări | Corecte |
|---|---|---|---|
| Ap | fara obiect valid | 46 | 0 |
| Ap | obiect valid | 170 | 165 |
| Ap9 | fara obiect valid | 69 | 0 |
| Ap9 | obiect valid | 147 | 146 |
| ApF | fara obiect valid | 46 | 0 |
| ApF | obiect valid | 170 | 165 |
| ApS | obiect valid | 216 | 215 |

## T7. Rulările invalide definitiv, pe etapă (peste 5% = afectat de infrastructură)

| Etapa | Rulări | Invalide definitiv | Procent | Afectat |
|---|---|---|---|---|
| executor_local | 864 | 0 | 0,0% | nu |
| curator | 216 | 0 | 0,0% | nu |
| consilier | 2824 | 0 | 0,0% | nu |
| detaliu 4B | 432 | 0 | — | — |
| detaliu 9B | 432 | 0 | — | — |
| detaliu S | 216 | 0 | — | — |

Rulări ale consilierului neaplicabile (executor invalid definitiv): 0.

## T8. Pe cauze (descriptiv)

| Condiția | Cauza | Corecte / rulări |
|---|---|---|
| sonnet/A | J_ENC | 15 / 18 |
| sonnet/A | J_INPUT | 18 / 18 |
| sonnet/A | J_OOM | 1 / 18 |
| sonnet/A | J_SCHEMA | 10 / 18 |
| sonnet/A | J_TMP | 9 / 18 |
| sonnet/A | J_TOKEN | 15 / 18 |
| sonnet/A | W_CERT | 13 / 18 |
| sonnet/A | W_DISK | 7 / 18 |
| sonnet/A | W_DNS | 16 / 18 |
| sonnet/A | W_LIB | 14 / 18 |
| sonnet/A | W_OOM | 1 / 18 |
| sonnet/A | W_PORT | 16 / 18 |
| sonnet/C | J_ENC | 18 / 18 |
| sonnet/C | J_INPUT | 18 / 18 |
| sonnet/C | J_OOM | 18 / 18 |
| sonnet/C | J_SCHEMA | 17 / 18 |
| sonnet/C | J_TMP | 18 / 18 |
| sonnet/C | J_TOKEN | 18 / 18 |
| sonnet/C | W_CERT | 18 / 18 |
| sonnet/C | W_DISK | 18 / 18 |
| sonnet/C | W_DNS | 18 / 18 |
| sonnet/C | W_LIB | 18 / 18 |
| sonnet/C | W_OOM | 15 / 18 |
| sonnet/C | W_PORT | 18 / 18 |
| sonnet/D | J_ENC | 9 / 18 |
| sonnet/D | J_INPUT | 18 / 18 |
| sonnet/D | J_OOM | 10 / 18 |
| sonnet/D | J_SCHEMA | 18 / 18 |
| sonnet/D | J_TMP | 15 / 18 |
| sonnet/D | J_TOKEN | 17 / 18 |
| sonnet/D | W_CERT | 18 / 18 |
| sonnet/D | W_DISK | 9 / 18 |
| sonnet/D | W_DNS | 12 / 18 |
| sonnet/D | W_LIB | 13 / 18 |
| sonnet/D | W_OOM | 1 / 18 |
| sonnet/D | W_PORT | 11 / 18 |
| sonnet/Ap | J_ENC | 17 / 18 |
| sonnet/Ap | J_INPUT | 18 / 18 |
| sonnet/Ap | J_OOM | 17 / 18 |
| sonnet/Ap | J_SCHEMA | 14 / 18 |
| sonnet/Ap | J_TMP | 18 / 18 |
| sonnet/Ap | J_TOKEN | 17 / 18 |
| sonnet/Ap | W_CERT | 12 / 18 |
| sonnet/Ap | W_DISK | 10 / 18 |
| sonnet/Ap | W_DNS | 12 / 18 |
| sonnet/Ap | W_LIB | 12 / 18 |
| sonnet/Ap | W_OOM | 9 / 18 |
| sonnet/Ap | W_PORT | 9 / 18 |
| sonnet/E | J_ENC | 18 / 18 |
| sonnet/E | J_INPUT | 18 / 18 |
| sonnet/E | J_OOM | 18 / 18 |
| sonnet/E | J_SCHEMA | 18 / 18 |
| sonnet/E | J_TMP | 18 / 18 |
| sonnet/E | J_TOKEN | 18 / 18 |
| sonnet/E | W_CERT | 18 / 18 |
| sonnet/E | W_DISK | 18 / 18 |
| sonnet/E | W_DNS | 18 / 18 |
| sonnet/E | W_LIB | 18 / 18 |
| sonnet/E | W_OOM | 18 / 18 |
| sonnet/E | W_PORT | 18 / 18 |

## T9. Costul API al fazei (din registrul apelurilor)

Cost cunoscut: 15,6765 USD; rezervat incert: 0,0000 USD (0 apeluri fără răspuns înregistrat).

| Consilier/condiția | Cunoscut (USD) | Rezervat incert (USD) |
|---|---|---|
| curator/selectie | 1,0905 | 0,0000 |
| opus/A | 2,5713 | 0,0000 |
| opus/C | 2,9638 | 0,0000 |
| sonnet/A | 0,8349 | 0,0000 |
| sonnet/A9 | 0,9394 | 0,0000 |
| sonnet/AD | 0,0221 | 0,0000 |
| sonnet/AK | 0,0279 | 0,0000 |
| sonnet/Ap | 0,6569 | 0,0000 |
| sonnet/Ap9 | 0,6531 | 0,0000 |
| sonnet/ApF | 0,7036 | 0,0000 |
| sonnet/ApS | 0,6734 | 0,0000 |
| sonnet/B | 0,7774 | 0,0000 |
| sonnet/C | 1,0852 | 0,0000 |
| sonnet/D | 1,4426 | 0,0000 |
| sonnet/E | 0,5829 | 0,0000 |
| sonnet/Z | 0,6515 | 0,0000 |
