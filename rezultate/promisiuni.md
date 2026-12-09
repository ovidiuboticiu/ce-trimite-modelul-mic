# Promisiunile protocolului și verificarea lor (generat de `scripts/repetitie.py`)

| # | Promisiunea | Verificarea sau decizia |
|---|---|---|
| 1 | Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste automate (`teste/`), deci nu se repetă aici. | teste/ (rulate la pasul 0 al repetitiei) |
| 2 | Tokenii promptului se compară în pilot; o diferență mare între modele se explică înainte de înghețare. | raport_pilot.py: tokeni_prompt_min/max pe executor; explicatia unei diferente mari se consemneaza in PROTOCOL 12 |
| 3 | **Provenienta:** ID-ul modelului din fiecare răspuns se verifică (L05). | api.interpreteaza, lmstudio.interpreteaza; teste/test_oracol |
| 4 | **Cea finală se fixează după pilot**, înainte de înghețare: cel puțin dublul celui mai lung răspuns observat, pe executor și tip de apel. | ingheata.probleme_inghetare: LIMITA_FINALA si limita >= 2 x cel mai lung |
| 5 | Planul se verifică la fiecare reluare. | ruleaza._pregateste_consilier; verifica.integritate |
| 6 | Plafonul se fixează peste această proiecție, dar nu peste 60 USD pentru rularea principală (L47). | ingheata: PLAFON_FINAL, plafon <= 60 USD, cost maxim >= cel observat; ruleaza._proiectie_cost refuza pornirea |
| 7 | **Refacerea simulării (L36).** Dacă după pilot se schimbă numărul de cazuri, de repetări sau de condiții, simularea se reface înainte de înghețare, cu ieșirea salvată în `rezultate/`. | ingheata: simulare_volum.json corespunde planului final |
| 8 | Coloana „acord” se completează cu „da” sau „nu”; la „nu”, observația e obligatorie. | raport_pilot.verifica_fisa, apelata de ingheata (L35) |
| 9 | **Ce verifică `scripts/ingheata.py` înainte de înghețare:** | ingheata.probleme_inghetare |
| 10 | Acordul oracol–citire se consemnează în raport. | raport/schelet_raport.md, sectiunea 5.6 (verificata la pasul 3) |
