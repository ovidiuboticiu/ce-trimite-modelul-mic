# Promisiunile protocolului și verificarea lor (generat de `scripts/repetitie.py`)

| # | Promisiunea | Verificarea sau decizia |
|---|---|---|
| 1 | Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste automate (`teste/`), deci nu se repetă aici. | teste/ (rulate la pasul 0 al repetitiei) |
| 2 | Tokenii promptului se compară în pilot; o diferență mare între modele se explică înainte de înghețare. | raport_pilot.py: tokeni_prompt_min/max pe executor; explicatia unei diferente mari se consemneaza in PROTOCOL 12 |
| 3 | **Provenienta:** ID-ul modelului din fiecare răspuns se verifică (L05). | api.interpreteaza, lmstudio.interpreteaza; teste/test_oracol |
| 4 | **Cea finală se fixează după pilot**, înainte de înghețare: cel puțin dublul celui mai lung răspuns observat, pe executor și tip de apel. | ingheata.probleme_inghetare: LIMITA_FINALA si limita >= 2 x cel mai lung |
| 5 | **Refacerea simulării (L36).** Dacă după pilot se schimbă numărul de cazuri, de repetări sau de condiții, simularea se reface înainte de înghețare. | ingheata: simulare_volum.json corespunde planului final |
| 6 | Ap, Ap9 și ApF măsoară deci și disciplina de format a modelului mic; înainte de înghețare se adaugă o analiză descriptivă a acestor condiții separat pe selecțiile valide și pe cele stricate. | analiza.py: acuratete_dupa_formatul_selectiei (T6), verificata la pasul 2 al repetitiei |
| 7 | **Ce verifică `scripts/ingheata.py` înainte de înghețare:** | ingheata.probleme_inghetare |
| 8 | Manifestul se rescrie, repetiția generală se reface pe codul corectat, iar commitul primește tagul `v1.1-inghetat`; rularea principală pornește de acum doar de pe acest tag. | verifica.verifica_tag_si_radacina (tagul v1.1-inghetat pe HEAD); repetitie.json cu amprenta codului corectat |
| 9 | Acordul oracol–citire se consemnează în raport. | raport/schelet_raport.md, sectiunea 5.6 (verificata la pasul 3) |
