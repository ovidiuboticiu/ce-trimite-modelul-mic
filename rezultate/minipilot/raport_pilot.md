# Raportul fazei minipilot (12 cazuri)

## Portile (PROTOCOL 7.3)

- niciun semnal de validitate

Corecte pe conditie (consilier/conditie: corecte, rulari valide): {"opus/A": [26, 36], "opus/C": [36, 36], "sonnet/A": [20, 36], "sonnet/A9": [19, 36], "sonnet/AD": [1, 1], "sonnet/AK": [0, 1], "sonnet/Ap": [29, 36], "sonnet/Ap9": [22, 36], "sonnet/ApF": [29, 36], "sonnet/ApS": [36, 36], "sonnet/B": [12, 36], "sonnet/C": [35, 36], "sonnet/D": [25, 36], "sonnet/E": [36, 36], "sonnet/Z": [0, 36]}

## Fata de pilot (PROTOCOL 7.5; avertisment la 20 pp)

```
{
 "diferente_pp": {
  "marker A (4B)": 5.6,
  "opus/A": 11.1,
  "opus/C": 8.3,
  "sonnet/A": -5.6,
  "sonnet/A9": -22.2,
  "sonnet/AD": 0.0,
  "sonnet/AK": 0.0,
  "sonnet/Ap": 50.0,
  "sonnet/Ap9": -27.8,
  "sonnet/ApF": 50.0,
  "sonnet/ApS": 0.0,
  "sonnet/B": 0.0,
  "sonnet/C": 5.6,
  "sonnet/D": 2.8,
  "sonnet/E": 0.0,
  "sonnet/Z": 0.0
 },
 "avertismente_20pp": [
  "sonnet/A9: -22.2 pp",
  "sonnet/Ap: +50.0 pp",
  "sonnet/Ap9: -27.8 pp",
  "sonnet/ApF: +50.0 pp"
 ]
}
```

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
  "valida": 470,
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
| 4B/mesaj | 36 | 1800 | 1 | 1800 | 3600 | 1375-1611 | 39.3 / 179.7 |
| 4B/selectie | 36 | 106 | 0 | 600 | 250 | 1449-1685 | 12.7 / 37.6 |
| 9B/mesaj | 36 | 1800 | 3 | 1800 | 3600 | 1375-1611 | 100.9 / 312.1 |
| 9B/selectie | 36 | 111 | 0 | 600 | 250 | 1449-1685 | 19.1 / 51.6 |

## Costul

Cost faza: {'cunoscut': 2.67204, 'apeluri_incerte': 0, 'rezervat_incert': 0, 'total': 2.67204}.

Cea mai scumpa rulare (consilier/conditie): {"S/selectie": 0.00563, "opus/A": 0.02015, "opus/C": 0.02165, "sonnet/A": 0.00764, "sonnet/A9": 0.0078, "sonnet/AD": 0.00378, "sonnet/AK": 0.00377, "sonnet/Ap": 0.00423, "sonnet/Ap9": 0.00383, "sonnet/ApF": 0.00442, "sonnet/ApS": 0.00385, "sonnet/B": 0.00455, "sonnet/C": 0.00586, "sonnet/D": 0.00936, "sonnet/E": 0.00321, "sonnet/Z": 0.00359}

Proiectia pentru rularea principala (USD, x1,5): {'cu_marja_1_5_pe_repetari_opus': {'3': 36.69, '1': 27.66, '0': 23.15}, 'celule_fara_observatie': [], 'surse': ['minipilot']}.

Apeluri locale in rularea principala: 432 pe executor. Timpul local estimat (ore): {'4B': 3.1, '9B': 7.2}.

## Rezultatele descriptive (doar pentru verificarea masurii; nu intra in analiza)

# Tabelele raportului (faza minipilot, 12 de cazuri; bootstrap 2000 de replici)

Generat de `scripts/analiza.py`. Cifrele din raport se iau doar de aici (L30, L48).

## T1. Comparațiile confirmatorii (consilier Sonnet)

| Comparația | Rol | Diferența (pp) | IC 95% | Cazuri pereche | Verdict | Lipsă (prima ; a doua) | Afectat de infrastructură | Sensibilitate: favorabil / nefavorabil primei |
|---|---|---|---|---|---|---|---|---|
| A - C | principala | -41,7 | [-58,3; -25,0] | 12 | a doua conditie mai buna | 0/36 ; 0/36 | nu | -41,7 a doua conditie mai buna / -41,7 a doua conditie mai buna |
| D - C | secundara (nominala) | -27,8 | [-50,0; -8,3] | 12 | a doua conditie mai buna | 0/36 ; 0/36 | nu | -27,8 a doua conditie mai buna / -27,8 a doua conditie mai buna |
| Ap - A | secundara (nominala) | +25,0 | [+5,6; +44,4] | 12 | prima conditie mai buna | 0/36 ; 0/36 | nu | +25,0 prima conditie mai buna / +25,0 prima conditie mai buna |

## T2. Diagnostice corecte pe condiții

| Consilier | Condiția | Corecte | IC 95% | Scurtă [IC] | Medie [IC] | Lungă [IC] | Valide / planificate | Corect / greșit / abținere / fără format | Corecte printre răspunsurile date | Schema exactă | Trunchiate (rulări / ture) | Refuzuri | Invalide definitiv | Tokeni intrare (medie) | Blocuri raționament |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sonnet | A | 55,6% | [41,7; 72,2] | 58,3% [33,3; 83,3] | 50,0% [33,3; 66,7] | 58,3% [33,3; 83,3] | 36 / 36 | 20 / 0 / 16 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1057 | 0 |
| sonnet | A9 | 52,8% | [33,3; 72,2] | 58,3% [33,3; 83,3] | 50,0% [16,7; 83,3] | 50,0% [16,7; 83,3] | 36 / 36 | 19 / 0 / 17 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1378 | 0 |
| sonnet | Ap | 80,6% | [69,4; 91,7] | 91,7% [83,3; 100,0] | 75,0% [50,0; 100,0] | 75,0% [50,0; 100,0] | 36 / 36 | 29 / 0 / 7 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 795 | 0 |
| sonnet | Ap9 | 61,1% | [41,7; 80,6] | 58,3% [16,7; 100,0] | 58,3% [33,3; 83,3] | 66,7% [33,3; 100,0] | 36 / 36 | 22 / 0 / 14 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 752 | 0 |
| sonnet | ApF | 80,6% | [69,4; 91,7] | 91,7% [83,3; 100,0] | 75,0% [50,0; 100,0] | 75,0% [50,0; 100,0] | 36 / 36 | 29 / 0 / 7 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 858 | 0 |
| sonnet | ApS | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 36 / 0 / 0 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 817 | 0 |
| sonnet | B | 33,3% | [33,3; 33,3] (IC degenerat) | 100,0% [100,0; 100,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 36 / 36 | 12 / 0 / 24 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 829 | 0 |
| sonnet | C | 97,2% | [94,4; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 91,7% [83,3; 100,0] | 36 / 36 | 35 / 0 / 1 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1596 | 0 |
| sonnet | D | 69,4% | [50,0; 88,9] | 50,0% [0,0; 100,0] | 66,7% [33,3; 100,0] | 91,7% [83,3; 100,0] | 36 / 36 | 25 / 0 / 11 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 2446 | 0 |
| sonnet | E | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 36 / 0 / 0 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 666 | 0 |
| sonnet | Z | 0,0% | [0,0; 0,0] (IC degenerat) | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 0,0% [0,0; 0,0] | 36 / 36 | 0 / 0 / 36 / 0 | — | 36 | 0 / 0 | 0 | 0 | 589 | 0 |
| sonnet | AD | 100,0% | [100,0; 100,0] (IC degenerat) | — — | — — | 100,0% [100,0; 100,0] | 1 / 1 | 1 / 0 / 0 / 0 | 100,0% | 1 | 0 / 0 | 0 | 0 | 952 | 0 |
| sonnet | AK | 0,0% | [0,0; 0,0] (IC degenerat) | — — | — — | 0,0% [0,0; 0,0] | 1 / 1 | 0 / 0 / 1 / 0 | — | 1 | 0 / 0 | 0 | 0 | 963 | 0 |
| opus | A | 72,2% | [58,3; 88,9] | 66,7% [33,3; 100,0] | 75,0% [50,0; 100,0] | 75,0% [66,7; 83,3] | 36 / 36 | 26 / 0 / 10 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1058 | 35 |
| opus | C | 100,0% | [100,0; 100,0] (IC degenerat) | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 100,0% [100,0; 100,0] | 36 / 36 | 36 / 0 / 0 / 0 | 100,0% | 36 | 0 / 0 | 0 | 0 | 1597 | 36 |

Condiția D: pași ceruți distincți în medie 3,00; serviți 3,00; ture 2,00; dovada critică primită în 23 din 36 rulări; diagnostic corect fără dovada primită: 2.

## T3. Comparațiile descriptive (fără verdict)

| Comparația | Diferența (pp) | IC 95% | Cazuri |
|---|---|---|---|
| A - E (mesajul fata de dovada singura) | -44,4 | [-58,3; -27,8] | 12 |
| B - C (ultimii 3 pasi fata de transcriere) | -63,9 | [-66,7; -61,1] | 12 |
| Ap - C (selectia lui 4B fata de transcriere) | -16,7 | [-30,6; -2,8] | 12 |
| D - E (index si cereri fata de dovada singura) | -30,6 | [-50,0; -11,1] | 12 |
| ApF - Ap (aceiasi pasi, cu ipoteza lui 4B atasata) | +0,0 | [+0,0; +0,0] (IC degenerat) | 12 |
| ApS - Ap (curatorul Sonnet fata de 4B) | +19,4 | [+5,6; +30,6] | 12 |
| A9 - A (mesajul lui 9B fata de 4B) | -2,8 | [-25,0; +19,4] | 12 |
| Ap9 - Ap (selectia lui 9B fata de 4B) | -19,4 | [-38,9; +0,0] | 12 |
| Opus: A - C | -27,8 | [-41,7; -13,9] | 12 |
| A: Opus - Sonnet (aceleasi repetari) | +16,7 | [+2,8; +30,6] | 12 |
| C: Opus - Sonnet (aceleasi repetari) | +2,8 | [+0,0; +5,6] | 12 |

## T4. Intervenția pe mesajele A (4B) fără marker literal

Mesaje A fără marker: 1, în 1 cazuri. A, AD și AK pe aceleași (caz, repetare), agregate pe caz.

| Măsura | Valoare | IC 95% | Cazuri |
|---|---|---|---|
| A_pe_aceste_mesaje | 0,0% | [0,0; 0,0] (IC degenerat) | 1 |
| AD | 100,0% | [100,0; 100,0] (IC degenerat) | 1 |
| AK | 0,0% | [0,0; 0,0] (IC degenerat) | 1 |
| AD - A | +100,0 | [+100,0; +100,0] (IC degenerat) | 1 |
| AD - AK | +100,0 | [+100,0; +100,0] (IC degenerat) | 1 |

## T5. Executorii și curatorul

| Executor | Sarcina | Rulări valide | Marker literal / dovada aleasă | IC 95% | Scurtă | Medie | Lungă | Trunchiate | Invalide definitiv | Tokeni răspuns (max) | Durata medie (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4B | mesaj | 36 | 97,2% | [94,4; 100,0] | 100,0% | 100,0% | 91,7% | 1 | 0 | 1800 | 39,3 |
| 9B | mesaj | 36 | 91,7% | [83,3; 100,0] | 83,3% | 100,0% | 91,7% | 3 | 0 | 1800 | 100,9 |
| 4B | selectie | 36 | 80,6% | [66,7; 94,4] | 91,7% | 75,0% | 75,0% | 0 | 0 | 106 | 12,7 |
| 9B | selectie | 36 | 63,9% | [44,4; 80,6] | 66,7% | 58,3% | 66,7% | 0 | 0 | 111 | 19,1 |
| S | selectie | 36 | 100,0% | [100,0; 100,0] | 100,0% | 100,0% | 100,0% | 0 | 0 | 160 | 2,2 |

## T6. Cauzele menționate și încadrarea (descriptiv, automat)

| Executor | Sarcina | Categorii | Format |
|---|---|---|---|
| 4B | mesaj | corecta: 1, mixta: 35 | — |
| 9B | mesaj | mixta: 36 | — |
| 4B | selectie | corecta: 25, fara: 5, mixta: 6 | format exact 30, fără obiect 5 |
| 9B | selectie | corecta: 19, fara: 13, mixta: 4 | format exact 23, fără obiect 13 |
| S | selectie | corecta: 1, mixta: 35 | format exact 36, fără obiect 0 |

| Condiția | Încadrarea ipotezei | Rulări | Corecte |
|---|---|---|---|
| Ap | corecta | 25 | 23 |
| Ap | fara | 5 | 0 |
| Ap | mixta | 6 | 6 |
| ApF | corecta | 25 | 23 |
| ApF | fara | 5 | 0 |
| ApF | mixta | 6 | 6 |

| Condiția | Selecția executorului | Rulări | Corecte |
|---|---|---|---|
| Ap | fara obiect valid | 5 | 0 |
| Ap | obiect valid | 31 | 29 |
| Ap9 | fara obiect valid | 13 | 0 |
| Ap9 | obiect valid | 23 | 22 |
| ApF | fara obiect valid | 5 | 0 |
| ApF | obiect valid | 31 | 29 |
| ApS | obiect valid | 36 | 36 |

## T7. Rulările invalide definitiv, pe etapă (peste 5% = afectat de infrastructură)

| Etapa | Rulări | Invalide definitiv | Procent | Afectat |
|---|---|---|---|---|
| executor_local | 144 | 0 | 0,0% | nu |
| curator | 36 | 0 | 0,0% | nu |
| consilier | 470 | 0 | 0,0% | nu |
| detaliu 4B | 72 | 0 | — | — |
| detaliu 9B | 72 | 0 | — | — |
| detaliu S | 36 | 0 | — | — |

Rulări ale consilierului neaplicabile (executor invalid definitiv): 0.

## T8. Pe cauze (descriptiv)

| Condiția | Cauza | Corecte / rulări |
|---|---|---|
| sonnet/A | J_ENC | 0 / 3 |
| sonnet/A | J_INPUT | 2 / 3 |
| sonnet/A | J_OOM | 0 / 3 |
| sonnet/A | J_SCHEMA | 3 / 3 |
| sonnet/A | J_TMP | 2 / 3 |
| sonnet/A | J_TOKEN | 3 / 3 |
| sonnet/A | W_CERT | 2 / 3 |
| sonnet/A | W_DISK | 2 / 3 |
| sonnet/A | W_DNS | 2 / 3 |
| sonnet/A | W_LIB | 1 / 3 |
| sonnet/A | W_OOM | 0 / 3 |
| sonnet/A | W_PORT | 3 / 3 |
| sonnet/C | J_ENC | 3 / 3 |
| sonnet/C | J_INPUT | 3 / 3 |
| sonnet/C | J_OOM | 3 / 3 |
| sonnet/C | J_SCHEMA | 3 / 3 |
| sonnet/C | J_TMP | 3 / 3 |
| sonnet/C | J_TOKEN | 3 / 3 |
| sonnet/C | W_CERT | 3 / 3 |
| sonnet/C | W_DISK | 3 / 3 |
| sonnet/C | W_DNS | 2 / 3 |
| sonnet/C | W_LIB | 3 / 3 |
| sonnet/C | W_OOM | 3 / 3 |
| sonnet/C | W_PORT | 3 / 3 |
| sonnet/D | J_ENC | 2 / 3 |
| sonnet/D | J_INPUT | 3 / 3 |
| sonnet/D | J_OOM | 0 / 3 |
| sonnet/D | J_SCHEMA | 3 / 3 |
| sonnet/D | J_TMP | 3 / 3 |
| sonnet/D | J_TOKEN | 2 / 3 |
| sonnet/D | W_CERT | 3 / 3 |
| sonnet/D | W_DISK | 0 / 3 |
| sonnet/D | W_DNS | 3 / 3 |
| sonnet/D | W_LIB | 3 / 3 |
| sonnet/D | W_OOM | 0 / 3 |
| sonnet/D | W_PORT | 3 / 3 |
| sonnet/Ap | J_ENC | 3 / 3 |
| sonnet/Ap | J_INPUT | 3 / 3 |
| sonnet/Ap | J_OOM | 3 / 3 |
| sonnet/Ap | J_SCHEMA | 2 / 3 |
| sonnet/Ap | J_TMP | 3 / 3 |
| sonnet/Ap | J_TOKEN | 2 / 3 |
| sonnet/Ap | W_CERT | 1 / 3 |
| sonnet/Ap | W_DISK | 2 / 3 |
| sonnet/Ap | W_DNS | 3 / 3 |
| sonnet/Ap | W_LIB | 3 / 3 |
| sonnet/Ap | W_OOM | 1 / 3 |
| sonnet/Ap | W_PORT | 3 / 3 |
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

Cost cunoscut: 2,6720 USD; rezervat incert: 0,0000 USD (0 apeluri fără răspuns înregistrat).

| Consilier/condiția | Cunoscut (USD) | Rezervat incert (USD) |
|---|---|---|
| curator/selectie | 0,1821 | 0,0000 |
| opus/A | 0,4508 | 0,0000 |
| opus/C | 0,5032 | 0,0000 |
| sonnet/A | 0,1428 | 0,0000 |
| sonnet/A9 | 0,1668 | 0,0000 |
| sonnet/AD | 0,0038 | 0,0000 |
| sonnet/AK | 0,0038 | 0,0000 |
| sonnet/Ap | 0,1120 | 0,0000 |
| sonnet/Ap9 | 0,1134 | 0,0000 |
| sonnet/ApF | 0,1195 | 0,0000 |
| sonnet/ApS | 0,1145 | 0,0000 |
| sonnet/B | 0,1295 | 0,0000 |
| sonnet/C | 0,1829 | 0,0000 |
| sonnet/D | 0,2427 | 0,0000 |
| sonnet/E | 0,0962 | 0,0000 |
| sonnet/Z | 0,1080 | 0,0000 |
