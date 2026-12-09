# Raportul fazei pilot (12 cazuri)

## Portile (PROTOCOL 7.3)

- niciun semnal de validitate

Corecte pe conditie (consilier/conditie: corecte, rulari valide): {"opus/A": [22, 36], "opus/C": [33, 36], "sonnet/A": [22, 36], "sonnet/A9": [27, 36], "sonnet/AD": [3, 3], "sonnet/AK": [0, 3], "sonnet/Ap": [11, 36], "sonnet/Ap9": [32, 36], "sonnet/ApF": [11, 36], "sonnet/ApS": [36, 36], "sonnet/B": [12, 36], "sonnet/C": [33, 36], "sonnet/D": [24, 36], "sonnet/E": [36, 36], "sonnet/Z": [0, 36]}

## Starea etapelor

```
{
 "executor": {
  "4B": {
   "incheiat": true,
   "valida": 72,
   "de_reluat": 0,
   "invalida_definitiv": 0,
   "neinceputa": 0
  },
  "9B": {
   "incheiat": true,
   "valida": 72,
   "de_reluat": 0,
   "invalida_definitiv": 0,
   "neinceputa": 0
  },
  "S": {
   "incheiat": true,
   "valida": 36,
   "de_reluat": 0,
   "invalida_definitiv": 0,
   "neinceputa": 0
  }
 },
 "consilier": {
  "incheiat": true,
  "plan": true,
  "valida": 474,
  "de_reluat": 0,
  "invalida_definitiv": 0,
  "neinceputa": 0
 }
}
```

## Rulari invalide (infrastructura)

```
{
 "executor": {},
 "consilier": {}
}
```

## Executorii: lungime, trunchieri, prompt, durata

| Executor/sarcina | Rulari | Tokeni max | Trunchiate | Limita folosita | Limita recomandata (2x) | Tokeni prompt min-max | Durata medie / max (s) |
|---|---|---|---|---|---|---|---|
| 4B/mesaj | 36 | 900 | 3 | 900 | 1800 | 1362-1584 | 34.7 / 84.2 |
| 4B/selectie | 36 | 300 | 4 | 300 | 600 | 1418-1640 | 15.0 / 53.1 |
| 9B/mesaj | 36 | 900 | 2 | 900 | 1800 | 1362-1584 | 72.4 / 173.4 |
| 9B/selectie | 36 | 300 | 1 | 300 | 600 | 1418-1640 | 21.0 / 83.3 |

## Costul

Cost faza: {'cunoscut': 2.641386, 'apeluri_incerte': 0, 'rezervat_incert': 0, 'total': 2.641386}.

Cea mai scumpa rulare (consilier/conditie): {"S/selectie": 0.00549, "opus/A": 0.01668, "opus/C": 0.02454, "sonnet/A": 0.00578, "sonnet/A9": 0.00507, "sonnet/AD": 0.00362, "sonnet/AK": 0.00458, "sonnet/Ap": 0.00363, "sonnet/Ap9": 0.00384, "sonnet/ApF": 0.00385, "sonnet/ApS": 0.00356, "sonnet/B": 0.00411, "sonnet/C": 0.00603, "sonnet/D": 0.0099, "sonnet/E": 0.0032, "sonnet/Z": 0.00364}

Proiectia pentru rularea principala (USD, x1,5): {'cu_marja_1_5_pe_repetari_opus': {'3': 34.82, '1': 25.92, '0': 21.46}, 'celule_fara_observatie': [], 'surse': ['pilot']}.

Apeluri locale in rularea principala: 432 pe executor. Timpul local estimat (ore): {'4B': 3.0, '9B': 5.6}.

## Rezultatele descriptive (doar pentru verificarea masurii; nu intra in analiza)

# Tabelele raportului (faza pilot, 12 de cazuri; bootstrap 2000 de replici)

Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).

## T1. Comparațiile confirmatorii (consilier Sonnet)

| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri pereche | Verdict | Lipsă (prima ; a doua) | Afectat de infrastructură | Sensibilitate: favorabil / nefavorabil primei |
|---|---|---|---|---|---|---|---|---|
| A - C | principala | -30,6 | [-44,4; -16,7] | 12 | a doua conditie mai buna | 0/36 ; 0/36 | nu | -30,6 a doua conditie mai buna / -30,6 a doua conditie mai buna |
| D - C | secundara (nominala) | -25,0 | [-41,7; -8,3] | 12 | a doua conditie mai buna | 0/36 ; 0/36 | nu | -25,0 a doua conditie mai buna / -25,0 a doua conditie mai buna |
| Ap - A | secundara (nominala) | -30,6 | [-44,4; -16,7] | 12 | a doua conditie mai buna | 0/36 ; 0/36 | nu | -30,6 a doua conditie mai buna / -30,6 a doua conditie mai buna |

## T2. Diagnostice corecte pe condiții

| Consilier | Condiția | Corecte | IC 95% | Scurtă [IC] | Medie [IC] | Lungă [IC] | Valide / planificate | Corect / greșit / abținere / fără format | Corecte printre răspunsurile date | Schema exactă | Trunchiate (rulări / ture) | Refuzuri | Invalide definitiv | Tokeni intrare (medie) | Blocuri raționament |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | A | 61,1% | [50,0; 72,2] | 83,3% [66,7; 100,0] | 33,3% [16,7; 50,0] | 66,7% [66,7; 66,7] | 36 / 36 | 22 / 0 / 14 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1035 | 0 |
| sonnet | A9 | 75,0% | [63,9; 86,1] | 75,0% [50,0; 100,0] | 66,7% [50,0; 83,3] | 83,3% [83,3; 83,3] | 36 / 36 | 27 / 0 / 9 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1125 | 0 |
| sonnet | Ap | 30,6% | [19,4; 41,7] | 33,3% [16,7; 50,0] | 25,0% [16,7; 33,3] | 33,3% [16,7; 50,0] | 36 / 36 | 11 / 0 / 25 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 639 | 0 |
| sonnet | Ap9 | 88,9% | [83,3; 94,4] | 83,3% [83,3; 83,3] | 91,7% [83,3; 100,0] | 91,7% [83,3; 100,0] | 36 / 36 | 32 / 0 / 4 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 782 | 0 |
| sonnet | ApF | 30,6% | [19,4; 41,7] | 33,3% [16,7; 50,0] | 25,0% [16,7; 33,3] | 33,3% [16,7; 50,0] | 36 / 36 | 11 / 0 / 25 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 673 | 0 |
| sonnet | ApS | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 36 / 0 / 0 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 786 | 0 |
| sonnet | B | 33,3% | [33,3; 33,3] (IC degenerat) | 100,0% [100,0; 100,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 36 / 36 | 12 / 0 / 24 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 813 | 0 |
| sonnet | C | 91,7% | [83,3; 100,0] | 100,0% [100,0; 100,0] | 75,0% [50,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 33 / 0 / 3 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1563 | 0 |
| sonnet | D | 66,7% | [44,4; 88,9] | 58,3% [16,7; 100,0] | 50,0% [0,0; 100,0] | 91,7% [83,3; 100,0] | 36 / 36 | 24 / 0 / 12 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 2371 | 0 |
| sonnet | E | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 36 / 0 / 0 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 645 | 0 |
| sonnet | Z | 0,0% | [0,0; 0,0] (IC degenerat) | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 36 / 36 | 0 / 0 / 36 / 0 | — | 36 | 0 / 0 | 0 | 0 | 571 | 0 |
| sonnet | AD | 100,0% | [100,0; 100,0] (IC degenerat) | — — | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 3 / 3 | 3 / 0 / 0 / 0 | 100,0% | 3 | 0 / 0 | 0 | 0 | 874 | 0 |
| sonnet | AK | 0,0% | [0,0; 0,0] (IC degenerat) | — — | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 3 / 3 | 0 / 0 / 3 / 0 | — | 3 | 0 / 0 | 0 | 0 | 863 | 0 |
| opus | A | 61,1% | [50,0; 72,2] | 75,0% [66,7; 83,3] | 50,0% [33,3; 66,7] | 58,3% [33,3; 83,3] | 36 / 36 | 22 / 0 / 14 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1036 | 35 |
| opus | C | 91,7% | [86,1; 97,2] | 91,7% [83,3; 100,0] | 91,7% [83,3; 100,0] | 91,7% [83,3; 100,0] | 36 / 36 | 33 / 0 / 3 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1564 | 36 |

Condiția D: pași ceruți distincți în medie 3,00; serviți 3,00; ture 2,00; dovada critică primită în 24 din 36 rulări; diagnostic corect fără dovada primită: 0.

## T3. Comparațiile descriptive (fără verdict)

| Comparația | Diferența (pp) | IC 95% | Cazuri |
|---|---|---|---|
| A - E (mesajul fata de dovada singura) | -38,9 | [-50,0; -27,8] | 12 |
| B - C (ultimii 3 pasi fata de transcriere) | -58,3 | [-66,7; -50,0] | 12 |
| Ap - C (selectia lui 4B fata de transcriere) | -61,1 | [-77,8; -44,4] | 12 |
| D - E (index si cereri fata de dovada singura) | -33,3 | [-55,6; -11,1] | 12 |
| ApF - Ap (aceiasi pasi, cu ipoteza lui 4B atasata) | +0,0 | [+0,0; +0,0] (IC degenerat) | 12 |
| ApS - Ap (curatorul Sonnet fata de 4B) | +69,4 | [+58,3; +80,6] | 12 |
| A9 - A (mesajul lui 9B fata de 4B) | +13,9 | [+2,8; +25,0] | 12 |
| Ap9 - Ap (selectia lui 9B fata de 4B) | +58,3 | [+50,0; +69,4] | 12 |
| Opus: A - C | -30,6 | [-41,7; -19,4] | 12 |
| A: Opus - Sonnet (aceleasi repetari) | +0,0 | [-16,7; +13,9] | 12 |
| C: Opus - Sonnet (aceleasi repetari) | +0,0 | [-8,3; +8,3] | 12 |

## T4. Intervenția pe mesajele A (4B) fără marker literal

Mesaje A fără marker: 3, în 2 cazuri. A, AD și AK pe aceleași (caz, repetare), agregate pe caz.

| Măsura | Valoare | IC 95% | Cazuri |
|---|---|---|---|
| A_pe_aceste_mesaje | 25,0% | [0,0; 50,0] | 2 |
| AD | 100,0% | [100,0; 100,0] (IC degenerat) | 2 |
| AK | 0,0% | [0,0; 0,0] (IC degenerat) | 2 |
| AD - A | +75,0 | [+50,0; +100,0] | 2 |
| AD - AK | +100,0 | [+100,0; +100,0] (IC degenerat) | 2 |

## T5. Executorii și curatorul

| Executor | Sarcina | Rulări valide | Marker literal / dovada aleasă | IC 95% | Scurtă | Medie | Lungă | Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4B | mesaj | 36 | 91,7% | [83,3; 100,0] | 100,0% | 91,7% | 83,3% | 3 | 0 | 900 | 34,7 |
| 9B | mesaj | 36 | 94,4% | [88,9; 100,0] | 100,0% | 91,7% | 91,7% | 2 | 0 | 900 | 72,4 |
| 4B | selectie | 36 | 30,6% | [22,2; 41,7] | 33,3% | 25,0% | 33,3% | 4 | 0 | 300 | 15,0 |
| 9B | selectie | 36 | 88,9% | [83,3; 94,4] | 83,3% | 91,7% | 91,7% | 1 | 0 | 300 | 21,0 |
| S | selectie | 36 | 100,0% | [100,0; 100,0] | 100,0% | 100,0% | 100,0% | 0 | 0 | 159 | 1,8 |

## T6. Cauzele menționate și încadrarea (descriptiv, automat)

| Executor | Sarcina | Categorii | Format |
|---|---|---|---|
| 4B | mesaj | corecta: 1, fara: 1, mixta: 34 | — |
| 9B | mesaj | mixta: 36 | — |
| 4B | selectie | corecta: 7, fara: 24, gresita: 2, mixta: 3 | format exact 12, fără obiect 24 |
| 9B | selectie | corecta: 25, fara: 4, mixta: 7 | format exact 32, fără obiect 4 |
| S | selectie | corecta: 1, mixta: 35 | format exact 36, fără obiect 0 |

| Condiția | Încadrarea ipotezei | Rulări | Corecte |
|---|---|---|---|
| Ap | corecta | 7 | 7 |
| Ap | fara | 24 | 0 |
| Ap | gresita | 2 | 1 |
| Ap | mixta | 3 | 3 |
| ApF | corecta | 7 | 7 |
| ApF | fara | 24 | 0 |
| ApF | gresita | 2 | 1 |
| ApF | mixta | 3 | 3 |

## T7. Rulările invalide definitiv, pe etapă (peste 5% = afectat de infrastructură)

| Etapa | Rulări | Invalide definitiv | Procent | Afectat |
|---|---|---|---|---|
| executor_local | 144 | 0 | 0,0% | nu |
| curator | 36 | 0 | 0,0% | nu |
| consilier | 474 | 0 | 0,0% | nu |
| detaliu 4B | 72 | 0 | — | — |
| detaliu 9B | 72 | 0 | — | — |
| detaliu S | 36 | 0 | — | — |

Rulări ale consilierului neaplicabile (executor invalid definitiv): 0.

## T8. Pe cauze (descriptiv)

| Condiția | Cauza | Corecte / rulări |
|---|---|---|
| sonnet/A | J_ENC | 1 / 3 |
| sonnet/A | J_INPUT | 3 / 3 |
| sonnet/A | J_OOM | 3 / 3 |
| sonnet/A | J_SCHEMA | 1 / 3 |
| sonnet/A | J_TMP | 1 / 3 |
| sonnet/A | J_TOKEN | 1 / 3 |
| sonnet/A | W_CERT | 3 / 3 |
| sonnet/A | W_DISK | 1 / 3 |
| sonnet/A | W_DNS | 3 / 3 |
| sonnet/A | W_LIB | 2 / 3 |
| sonnet/A | W_OOM | 0 / 3 |
| sonnet/A | W_PORT | 3 / 3 |
| sonnet/C | J_ENC | 3 / 3 |
| sonnet/C | J_INPUT | 3 / 3 |
| sonnet/C | J_OOM | 3 / 3 |
| sonnet/C | J_SCHEMA | 3 / 3 |
| sonnet/C | J_TMP | 3 / 3 |
| sonnet/C | J_TOKEN | 0 / 3 |
| sonnet/C | W_CERT | 3 / 3 |
| sonnet/C | W_DISK | 3 / 3 |
| sonnet/C | W_DNS | 3 / 3 |
| sonnet/C | W_LIB | 3 / 3 |
| sonnet/C | W_OOM | 3 / 3 |
| sonnet/C | W_PORT | 3 / 3 |
| sonnet/D | J_ENC | 3 / 3 |
| sonnet/D | J_INPUT | 3 / 3 |
| sonnet/D | J_OOM | 1 / 3 |
| sonnet/D | J_SCHEMA | 3 / 3 |
| sonnet/D | J_TMP | 3 / 3 |
| sonnet/D | J_TOKEN | 0 / 3 |
| sonnet/D | W_CERT | 3 / 3 |
| sonnet/D | W_DISK | 0 / 3 |
| sonnet/D | W_DNS | 2 / 3 |
| sonnet/D | W_LIB | 3 / 3 |
| sonnet/D | W_OOM | 0 / 3 |
| sonnet/D | W_PORT | 3 / 3 |
| sonnet/Ap | J_ENC | 1 / 3 |
| sonnet/Ap | J_INPUT | 2 / 3 |
| sonnet/Ap | J_OOM | 0 / 3 |
| sonnet/Ap | J_SCHEMA | 2 / 3 |
| sonnet/Ap | J_TMP | 1 / 3 |
| sonnet/Ap | J_TOKEN | 2 / 3 |
| sonnet/Ap | W_CERT | 0 / 3 |
| sonnet/Ap | W_DISK | 1 / 3 |
| sonnet/Ap | W_DNS | 1 / 3 |
| sonnet/Ap | W_LIB | 0 / 3 |
| sonnet/Ap | W_OOM | 0 / 3 |
| sonnet/Ap | W_PORT | 1 / 3 |
| sonnet/E | J_ENC | 3 / 3 |
| sonnet/E | J_INPUT | 3 / 3 |
| sonnet/E | J_OOM | 3 / 3 |
| sonnet/E | J_SCHEMA | 3 / 3 |
| sonnet/E | J_TMP | 3 / 3 |
| sonnet/E | J_TOKEN | 3 / 3 |
| sonnet/E | W_CERT | 3 / 3 |
| sonnet/E | W_DISK | 3 / 3 |
| sonnet/E | W_DNS | 3 / 3 |
| sonnet/E | W_LIB | 3 / 3 |
| sonnet/E | W_OOM | 3 / 3 |
| sonnet/E | W_PORT | 3 / 3 |

## T9. Costul API al fazei (din registrul apelurilor)

Cost cunoscut: 2,6414 USD; rezervat incert: 0,0000 USD (0 apeluri fără răspuns înregistrat).

| Consilier/condiția | Cunoscut (USD) | Rezervat incert (USD) |
|---|---|---|
| curator/selectie | 0,1762 | 0,0000 |
| opus/A | 0,4346 | 0,0000 |
| opus/C | 0,5414 | 0,0000 |
| sonnet/A | 0,1401 | 0,0000 |
| sonnet/A9 | 0,1474 | 0,0000 |
| sonnet/AD | 0,0096 | 0,0000 |
| sonnet/AK | 0,0115 | 0,0000 |
| sonnet/Ap | 0,1036 | 0,0000 |
| sonnet/Ap9 | 0,1095 | 0,0000 |
| sonnet/ApF | 0,1064 | 0,0000 |
| sonnet/ApS | 0,1117 | 0,0000 |
| sonnet/B | 0,1241 | 0,0000 |
| sonnet/C | 0,1827 | 0,0000 |
| sonnet/D | 0,2392 | 0,0000 |
| sonnet/E | 0,0969 | 0,0000 |
| sonnet/Z | 0,1064 | 0,0000 |
