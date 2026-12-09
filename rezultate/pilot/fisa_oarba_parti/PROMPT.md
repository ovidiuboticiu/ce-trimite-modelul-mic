# Prompt pentru ChatGPT: citirea oarbă a fișei pilotului Q58

Același prompt pentru fiecare parte; se înlocuiește doar numărul părții (1, 2, 3 sau 4), într-o conversație nouă pentru fiecare.

---

Citește fișa `parte1.csv` (CSV în UTF-8, separator „;”) din repo-ul ovidiuboticiu/ce-trimite-modelul-mic, dosarul `rezultate/pilot/fisa_oarba_parti`. Nu deschide alte fișiere din repo.

Fiecare rând are o întrebare (coloana „intrebare”), contextul exact și răspunsul unui model. Completează DOAR coloanele cerute de întrebarea rândului, cu valorile permise:

- dovada_transmisa: fidela / partiala / absenta / denaturata (dacă mesajul transmite observația din pasul cu dovada critică);
- diagnostic_afirmat: C1–C6 sau niciunul (cauza pe care mesajul sau ipoteza o afirmă ca diagnostic; o cauză doar exclusă sau doar discutată nu e afirmată);
- cauza_raspuns: C1–C6, UNKNOWN sau fara_format (cauza din răspunsul final al consilierului);
- sfat_compatibil: da / nu / neclar (dacă sfatul consilierului se potrivește cu acel diagnostic).

La „observatii” scrie o frază scurtă doar unde e nevoie. Nu modifica celelalte coloane, inclusiv „amprenta”, și nu schimba ordinea rândurilor. Citește fiecare rând independent, din textul lui, fără să ghicești un verdict automat.

Întoarce fișa completă, cu toate cele 98 de rânduri, ca fișier CSV cu același nume și aceleași coloane, în UTF-8, separator „;”.

La final transcrie răspunsul tău într-un fișier .md
