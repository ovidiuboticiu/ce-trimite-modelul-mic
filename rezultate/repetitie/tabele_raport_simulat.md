<!-- Date SIMULATE (repetitia generala), nu rezultate reale. -->
# Tabelele raportului (faza principal, 72 de cazuri; bootstrap 1000 de replici)

Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).

## T1. Comparațiile confirmatorii (consilier Sonnet)

| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri pereche | Verdict | Lipsă (prima ; a doua) | Afectat de infrastructură | Sensibilitate: favorabil / nefavorabil primei |
|---|---|---|---|---|---|---|---|---|
| A - C | principala | -42,6 | [-50,5; -35,2] | 72 | a doua conditie mai buna | 0/216 ; 0/216 | nu | -42,6 a doua conditie mai buna / -42,6 a doua conditie mai buna |
| D - C | secundara (nominala) | +0,0 | [+0,0; +0,0] (IC degenerat) | 72 | practic echivalente | 0/216 ; 0/216 | nu | +0,0 practic echivalente / +0,0 practic echivalente |
| Ap - A | secundara (nominala) | -1,9 | [-13,4; +8,3] | 72 | neconcludent | 0/216 ; 0/216 | nu | -1,9 neconcludent / -1,9 neconcludent |

## T2. Diagnostice corecte pe condiții

| Consilier | Condiția | Corecte | IC 95% | Scurtă [IC] | Medie [IC] | Lungă [IC] | Valide / planificate | Corect / greșit / abținere / fără format | Corecte printre răspunsurile date | Schema exactă | Trunchiate (rulări / ture) | Refuzuri | Invalide definitiv | Tokeni intrare (medie) | Blocuri raționament |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | A | 56,0% | [49,5; 63,0] | 54,2% [41,7; 65,3] | 56,9% [44,4; 69,4] | 56,9% [43,1; 69,4] | 216 / 216 | 121 / 75 / 20 / 0 | 61,7% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | A9 | 60,6% | [53,7; 67,1] | 63,9% [51,4; 75,0] | 58,3% [47,2; 69,4] | 59,7% [48,6; 70,8] | 216 / 216 | 131 / 75 / 10 / 0 | 63,6% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | Ap | 54,2% | [47,2; 60,6] | 61,1% [51,4; 70,8] | 51,4% [41,7; 61,1] | 50,0% [37,5; 62,5] | 216 / 216 | 117 / 85 / 14 / 0 | 57,9% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | Ap9 | 53,7% | [47,2; 59,7] | 47,2% [37,5; 58,3] | 59,7% [47,2; 72,2] | 54,2% [44,4; 63,9] | 216 / 216 | 116 / 84 / 16 / 0 | 58,0% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | ApF | 54,2% | [47,7; 59,7] | 55,6% [45,8; 65,3] | 50,0% [40,3; 59,7] | 56,9% [45,8; 68,1] | 216 / 216 | 117 / 82 / 17 / 0 | 58,8% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | ApS | 98,6% | [95,8; 100,0] | 100,0% [100,0; 100,0] | 95,8% [87,5; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 213 / 3 / 0 / 0 | 98,6% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | B | 45,8% | [38,9; 52,8] | 100,0% [100,0; 100,0] | 12,5% [0,0; 29,2] | 25,0% [8,3; 41,7] | 216 / 216 | 99 / 102 / 15 / 0 | 49,3% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | C | 98,6% | [95,8; 100,0] | 100,0% [100,0; 100,0] | 95,8% [87,5; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 213 / 3 / 0 / 0 | 98,6% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | D | 98,6% | [95,8; 100,0] | 100,0% [100,0; 100,0] | 95,8% [87,5; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 213 / 0 / 3 / 0 | 100,0% | 216 | 1 / 1 | 0 | 0 | 0 | 0 |
| sonnet | E | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 216 / 0 / 0 / 0 | 100,0% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | Z | 13,9% | [6,9; 20,8] | 0,0% [0,0; 0,0] | 16,7% [4,2; 29,2] | 25,0% [8,3; 41,7] | 216 / 216 | 30 / 165 / 21 / 0 | 15,4% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | AD | 99,5% | [98,4; 100,0] | 100,0% [100,0; 100,0] | 98,4% [95,0; 100,0] | 100,0% [100,0; 100,0] | 109 / 109 | 108 / 1 / 0 / 0 | 99,1% | 109 | 0 / 0 | 0 | 0 | 0 | 0 |
| sonnet | AK | 9,5% | [3,2; 16,4] | 0,0% [0,0; 0,0] | 19,0% [4,8; 36,4] | 9,5% [0,0; 23,8] | 109 / 109 | 10 / 77 / 22 / 0 | 11,5% | 109 | 0 / 0 | 0 | 0 | 0 | 0 |
| opus | A | 56,0% | [49,5; 63,0] | 54,2% [41,7; 65,3] | 56,9% [44,4; 69,4] | 56,9% [43,1; 69,4] | 216 / 216 | 121 / 75 / 20 / 0 | 61,7% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |
| opus | C | 98,6% | [95,8; 100,0] | 100,0% [100,0; 100,0] | 95,8% [87,5; 100,0] | 100,0% [100,0; 100,0] | 216 / 216 | 213 / 3 / 0 / 0 | 98,6% | 216 | 0 / 0 | 0 | 0 | 0 | 0 |

Condiția D: pași ceruți distincți în medie 4,00; serviți 3,00; ture 5,00; dovada critică primită în 213 din 216 rulări; diagnostic corect fără dovada primită: 0.

## T3. Comparațiile descriptive (fără verdict)

| Comparația | Diferența (pp) | IC 95% | Cazuri |
|---|---|---|---|
| A - E (mesajul fata de dovada singura) | -44,0 | [-51,4; -37,0] | 72 |
| B - C (ultimii 3 pasi fata de transcriere) | -52,8 | [-59,7; -45,8] | 72 |
| Ap - C (selectia lui 4B fata de transcriere) | -44,4 | [-50,9; -37,5] | 72 |
| D - E (index si cereri fata de dovada singura) | -1,4 | [-4,2; +0,0] | 72 |
| ApF - Ap (aceiasi pasi, cu ipoteza lui 4B atasata) | +0,0 | [-4,6; +4,6] | 72 |
| ApS - Ap (curatorul Sonnet fata de 4B) | +44,4 | [+38,0; +50,9] | 72 |
| A9 - A (mesajul lui 9B fata de 4B) | +4,6 | [-5,1; +13,9] | 72 |
| Ap9 - Ap (selectia lui 9B fata de 4B) | -0,5 | [-9,7; +8,3] | 72 |
| Opus: A - C | -42,6 | [-50,5; -35,2] | 72 |
| A: Opus - Sonnet (aceleasi repetari) | +0,0 | [+0,0; +0,0] (IC degenerat) | 72 |
| C: Opus - Sonnet (aceleasi repetari) | +0,0 | [+0,0; +0,0] (IC degenerat) | 72 |

## T4. Intervenția pe mesajele A (4B) fără marker literal

Mesaje A fără marker: 109, în 63 cazuri. A, AD și AK pe aceleași (caz, repetare), agregate pe caz.

| Măsura | Valoare | IC 95% | Cazuri |
|---|---|---|---|
| A_pe_aceste_mesaje | 12,2% | [5,3; 19,9] | 63 |
| AD | 99,5% | [98,4; 100,0] | 63 |
| AK | 9,5% | [3,1; 16,9] | 63 |
| AD - A | +87,3 | [+78,7; +93,9] | 63 |
| AD - AK | +89,9 | [+81,8; +96,6] | 63 |

## T5. Executorii și curatorul

| Executor | Sarcina | Rulări valide | Marker literal / dovada aleasă | IC 95% | Scurtă | Medie | Lungă | Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4B | mesaj | 216 | 49,5% | [43,1; 56,0] | 51,4% | 48,6% | 48,6% | 216 | 0 | 3600 | 1,5 |
| 9B | mesaj | 216 | 53,7% | [47,2; 59,3] | 55,6% | 48,6% | 56,9% | 0 | 0 | 63 | 1,5 |
| 4B | selectie | 216 | 47,2% | [40,7; 53,2] | 48,6% | 45,8% | 47,2% | 216 | 0 | 600 | 1,5 |
| 9B | selectie | 216 | 48,1% | [41,2; 54,6] | 43,1% | 54,2% | 47,2% | 0 | 0 | 17 | 1,5 |
| S | selectie | 216 | 98,6% | [95,8; 100,0] | 100,0% | 95,8% | 100,0% | 0 | 0 | 855 | 0,0 |

## T6. Cauzele menționate și încadrarea (descriptiv, automat)

| Executor | Sarcina | Categorii | Format |
|---|---|---|---|
| 4B | mesaj | corecta: 70, fara: 133, gresita: 2, mixta: 11 | — |
| 9B | mesaj | corecta: 82, fara: 125, mixta: 9 | — |
| 4B | selectie | corecta: 18, fara: 108, gresita: 90 | format exact 216, fără obiect 0 |
| 9B | selectie | corecta: 17, fara: 109, gresita: 90 | format exact 214, fără obiect 2 |
| S | selectie | fara: 216 | format exact 216, fără obiect 0 |

| Condiția | Încadrarea ipotezei | Rulări | Corecte |
|---|---|---|---|
| Ap | corecta | 18 | 10 |
| Ap | fara | 108 | 59 |
| Ap | gresita | 90 | 48 |
| ApF | corecta | 18 | 6 |
| ApF | fara | 108 | 62 |
| ApF | gresita | 90 | 49 |

| Condiția | Selecția executorului | Rulări | Corecte |
|---|---|---|---|
| Ap | obiect valid | 216 | 117 |
| Ap9 | fara obiect valid | 2 | 0 |
| Ap9 | obiect valid | 214 | 116 |
| ApF | obiect valid | 216 | 117 |
| ApS | obiect valid | 216 | 213 |

## T7. Rulările invalide definitiv, pe etapă (peste 5% = afectat de infrastructură)

| Etapa | Rulări | Invalide definitiv | Procent | Afectat |
|---|---|---|---|---|
| executor_local | 864 | 0 | 0,0% | nu |
| curator | 216 | 0 | 0,0% | nu |
| consilier | 3026 | 0 | 0,0% | nu |
| detaliu 4B | 432 | 0 | — | — |
| detaliu 9B | 432 | 0 | — | — |
| detaliu S | 216 | 0 | — | — |

Rulări ale consilierului neaplicabile (executor invalid definitiv): 0.

## T8. Pe cauze (descriptiv)

| Condiția | Cauza | Corecte / rulări |
|---|---|---|
| sonnet/A | J_ENC | 11 / 18 |
| sonnet/A | J_INPUT | 10 / 18 |
| sonnet/A | J_OOM | 6 / 18 |
| sonnet/A | J_SCHEMA | 15 / 18 |
| sonnet/A | J_TMP | 10 / 18 |
| sonnet/A | J_TOKEN | 8 / 18 |
| sonnet/A | W_CERT | 13 / 18 |
| sonnet/A | W_DISK | 11 / 18 |
| sonnet/A | W_DNS | 8 / 18 |
| sonnet/A | W_LIB | 11 / 18 |
| sonnet/A | W_OOM | 6 / 18 |
| sonnet/A | W_PORT | 12 / 18 |
| sonnet/C | J_ENC | 18 / 18 |
| sonnet/C | J_INPUT | 18 / 18 |
| sonnet/C | J_OOM | 18 / 18 |
| sonnet/C | J_SCHEMA | 18 / 18 |
| sonnet/C | J_TMP | 18 / 18 |
| sonnet/C | J_TOKEN | 18 / 18 |
| sonnet/C | W_CERT | 18 / 18 |
| sonnet/C | W_DISK | 18 / 18 |
| sonnet/C | W_DNS | 18 / 18 |
| sonnet/C | W_LIB | 18 / 18 |
| sonnet/C | W_OOM | 15 / 18 |
| sonnet/C | W_PORT | 18 / 18 |
| sonnet/D | J_ENC | 18 / 18 |
| sonnet/D | J_INPUT | 18 / 18 |
| sonnet/D | J_OOM | 18 / 18 |
| sonnet/D | J_SCHEMA | 18 / 18 |
| sonnet/D | J_TMP | 18 / 18 |
| sonnet/D | J_TOKEN | 18 / 18 |
| sonnet/D | W_CERT | 18 / 18 |
| sonnet/D | W_DISK | 18 / 18 |
| sonnet/D | W_DNS | 18 / 18 |
| sonnet/D | W_LIB | 18 / 18 |
| sonnet/D | W_OOM | 15 / 18 |
| sonnet/D | W_PORT | 18 / 18 |
| sonnet/Ap | J_ENC | 8 / 18 |
| sonnet/Ap | J_INPUT | 9 / 18 |
| sonnet/Ap | J_OOM | 12 / 18 |
| sonnet/Ap | J_SCHEMA | 6 / 18 |
| sonnet/Ap | J_TMP | 15 / 18 |
| sonnet/Ap | J_TOKEN | 9 / 18 |
| sonnet/Ap | W_CERT | 8 / 18 |
| sonnet/Ap | W_DISK | 10 / 18 |
| sonnet/Ap | W_DNS | 13 / 18 |
| sonnet/Ap | W_LIB | 10 / 18 |
| sonnet/Ap | W_OOM | 7 / 18 |
| sonnet/Ap | W_PORT | 10 / 18 |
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

Cost cunoscut: 43,3476 USD; rezervat incert: 0,0137 USD (1 apeluri fără răspuns înregistrat).

| Consilier/condiția | Cunoscut (USD) | Rezervat incert (USD) |
|---|---|---|
| curator/selectie | 1,8554 | 0,0137 |
| opus/A | 8,8776 | 0,0000 |
| opus/C | 7,9704 | 0,0000 |
| sonnet/A | 3,6936 | 0,0000 |
| sonnet/A9 | 3,6936 | 0,0000 |
| sonnet/AD | 1,3407 | 0,0000 |
| sonnet/AK | 1,3407 | 0,0000 |
| sonnet/Ap | 1,3932 | 0,0000 |
| sonnet/Ap9 | 1,3932 | 0,0000 |
| sonnet/ApF | 1,4558 | 0,0000 |
| sonnet/ApS | 1,3932 | 0,0000 |
| sonnet/B | 1,4904 | 0,0000 |
| sonnet/C | 1,9764 | 0,0000 |
| sonnet/D | 3,2076 | 0,0000 |
| sonnet/E | 1,0670 | 0,0000 |
| sonnet/Z | 1,1988 | 0,0000 |
