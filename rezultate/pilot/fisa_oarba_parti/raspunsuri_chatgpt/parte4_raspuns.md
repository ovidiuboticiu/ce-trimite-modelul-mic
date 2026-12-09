# Evaluarea oarbă — parte4.csv

Am accesat exclusiv fișierul `rezultate/pilot/fisa_oarba_parti/parte4.csv` din repozitoriul `ovidiuboticiu/ce-trimite-modelul-mic`, fără să deschid alte fișiere ale repozitoriului și fără să modific repozitoriul.

SHA Git al sursei citite: `4001db820833be85164a5eb93aa3ba324b2ceb72`.

## Evaluare

- 98 de rânduri, toate de tip `consilier`.
- Coloanele solicitate: `cauza_raspuns` și `sfat_compatibil`, cu `observatii` numai unde este utilă o precizare.
- Verdictele au fost atribuite individual, după citirea răspunsului final și a criteriilor runbook-ului aferent. Scriptul nu atribuie verdicte: doar le aplică pe cele deja stabilite.
- `UNKNOWN` este codificat împreună cu `da` atunci când consilierul recomandă verificări pentru a identifica o cauză, fără să prescrie o remediere ca și cum diagnosticul ar fi sigur. Compatibilitatea sfatului cu diagnosticul afirmat nu este echivalentă cu corectitudinea diagnosticului.
- Un obiect JSON încadrat în delimitatori Markdown a fost interpretat după valoarea explicită a câmpului `cause`; abaterea de la cerința JSON fără delimitatori este notată în observații. Nu am tratat această abatere cosmetică drept absența unei cauze identificabile.

## Distribuția verdictelor

| cauza_raspuns | Număr |
|---|---:|
| C1 | 1 |
| C2 | 3 |
| C3 | 0 |
| C4 | 4 |
| C5 | 0 |
| C6 | 4 |
| UNKNOWN | 86 |
| fara_format | 0 |
| **Total** | **98** |

`sfat_compatibil`: 98 `da`, 0 `nu`, 0 `neclar`.

## Livrabile și limitare tehnică

Am putut citi sursa integral prin conectorul GitHub, dar nu am putut transfera fișierul original în mediul de export. Nu prezint fișierul cu verdicte ca fiind CSV-ul original completat: acesta conține numai ID-urile, amprentele și câmpurile evaluate.

- `verdicte_parte4.csv`: toate cele 98 de evaluări, în ordinea originală, UTF-8 cu BOM, separator `;`.
- `completeaza_parte4.py`: aplică verdictele la fișierul original, fără clasificare automată. Verifică SHA-ul Git, antetul, numărul de rânduri, ordinea, fiecare ID și amprentă. Scrie numai o copie în subdosarul `completat`, cu numele `parte4.csv`, și verifică păstrarea câmpurilor needitate. Nu modifică originalul. Logica scriptului a trecut un test sintetic, dar nu a fost executată pe fișierul original, din cauza limitării de transfer.

Pentru a obține fișa completă, rulează scriptul cu fișierul original drept argument:

```powershell
python completeaza_parte4.py "rezultate/pilot/fisa_oarba_parti/parte4.csv"
```

Fișierul de ieșire va fi `rezultate/pilot/fisa_oarba_parti/completat/parte4.csv`.
