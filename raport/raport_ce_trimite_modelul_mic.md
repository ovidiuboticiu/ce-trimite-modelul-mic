---
title: "Ce trimite modelul mic consilierului?"
subtitle: "Un experiment preînregistrat despre canalul de informație dintre un agent local Qwen3.5 și un consilier Claude"
author: "Ovidiu Boticiu"
date: "13 decembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Rezumat

**Obiectiv.** Un agent AI care rulează local, pe un model mic, se poate bloca și poate cere ajutor unui model mare din cloud. Întrebarea practică: ce îi trimitem modelului mare? Un mesaj scris de modelul mic sau ce s-a întâmplat efectiv, adică comenzile rulate și rezultatele lor?

**Metodă.** Am construit 72 de incidente informatice fictive, fiecare cu 6 cauze posibile și un istoric de 14 comenzi, dintre care una singură arată cauza. Agentul local (Qwen3.5 4B, pe laptop) a scris un mesaj de ajutor. Consilierul (Claude Sonnet 5.5) a primit, pe rând, mesajul agentului, istoricul complet, câțiva pași aleși de agent sau o listă de comenzi din care putea cere singur rezultate, și a trebuit să numească cauza. Protocolul și regulile de decizie au fost fixate înainte de rulare (prag de relevanță: 10 puncte procentuale); 3.904 rulări valide: 864 ale agenților locali, 216 ale curatorului și 2.824 ale consilierilor.

**Rezultate.** Cu mesajul agentului, consilierul a găsit cauza în 62,5% din rulări; cu istoricul complet, în 98,1%. Diferența, −35,6 pp (IC 95% [−44,0; −27,3]), dă verdictul **istoricul complet e mai bun**. Lista de comenzi cu cereri a fost tot mai slabă decât istoricul (−28,2 pp). Pașii aleși de agent au fost mai buni decât mesajul lui (+13,9 pp), dar avantajul e fragil: dispare fără o categorie de cazuri cu dovada formulată ambiguu. Consilierul n-a dat niciun diagnostic greșit: când n-a găsit cauza, a răspuns „nu știu” (o singură dată, un răspuns fără formatul cerut). Mesajul agentului conținea aproape mereu valoarea-cheie (96,3%), dar într-un text scris de el, nu ca rezultat brut al comenzii.

**Concluzie.** Într-o situație asemănătoare, trimite consilierului rezultatele brute ale comenzilor, nu rezumatul scris de modelul mic. Dacă istoricul e prea lung, trimite doar câțiva pași relevanți, tot bruți. Pașii aleși de un model capabil au dat 99,5%; cei aleși de modelul mic au mers când răspunsul lui avea formatul corect; formatul a fost stricat în 46 din 216 cazuri, iar acolo au apărut aproape toate ratările (46 din 51). Pe acest material, un mesaj slab n-a dus la un diagnostic greșit, ci la lipsa unui diagnostic; calitatea sfatului n-a fost măsurată. Rezultatul vine din incidente generate artificial, în engleză, cu două modele Qwen și doi consilieri Claude; pe probleme reale trebuie verificat.

**Cuvinte-cheie:** agenți locali; modele de limbaj mici; consilier; transmiterea contextului; diagnostic; preînregistrare; bootstrap stratificat.

\clearpage

\Needspace{6\baselineskip}

## Abstract

**Background.** A local AI agent running on a small model can get stuck and ask a large cloud model for help. The practical question is what to send: a message written by the small model, or what actually happened, i.e. the commands it ran and their outputs.

**Question.** Does a large advisor (Claude Sonnet 5.5) find the cause of a problem as often from the small agent's own message (Qwen3.5 4B) as from the complete command history?

**Design.** 72 fictional IT incidents, each with six possible causes and a 14-command history in which exactly one command reveals the cause. The advisor received, in turn, the agent's message, the full history, a few steps chosen by the agent, or a command list from which it could request outputs, and had to name the cause. Protocol and decision rules (10-point relevance threshold) were preregistered and frozen; audited once by separate AI tools (not human peer review); pilot data excluded; 3,904 valid runs (864 local-agent, 216 curator and 2,824 advisor runs).

**Results.** With the agent's message the advisor found the cause in 62.5% of runs; with the full history, in 98.1%: −35.6 pp (95% CI −44.0 to −27.3), **full history better**. The command list with requests was also worse than the full history (−28.2 pp). Steps chosen by the agent beat its message (+13.9 pp), but fragilely: the advantage disappears without one category of ambiguously worded cases. The advisor never named a wrong cause; when it did not find one, it answered "unknown" (once, a reply without the required format). The agent's message contained the key value in 96.3% of cases, but inside its own text, not as raw command output.

**Conclusion.** In a similar setup, send the advisor the raw command outputs, not the small model's summary; if the history is too long, send a few relevant steps, still raw. Steps chosen by a capable model reached 99.5%; those chosen by the small model worked when its reply was well formatted; the format broke in 46 of 216 cases, which account for almost all misses (46 of 51). Here a weak message led to no diagnosis rather than a wrong one; advice quality was not measured. Results come from generated incidents in English, with two Qwen models and two Claude advisors, and need checking on real problems.

**Keywords:** small language models; local agents; advisor models; context handoff; diagnosis; preregistration; stratified bootstrap.

\clearpage

## 1. Introducere

Un agent care rulează local, pe un model mic, se poate bloca într-o investigație: a rulat comenzi, a strâns ieșiri, dar nu știe sigur ce înseamnă. Un tipar tot mai folosit e consultarea unui model mare din cloud. Rămâne o alegere practică puțin studiată: **ce primește consilierul**. Unele unelte trimit toată conversația; altele lasă executorul să compună singur cererea. Prima variantă costă mai mult și scoate mai multe date locale din mașină. A doua depinde de cât de bine rezumă modelul mic ce a văzut.

Ideea experimentului vine din propunerea autorului „Weak-Executor Consultation Blind Spot” (v0.1, 2 octombrie 2026), auditată atunci de două ori; propunerea și cele două audituri sunt păstrate neschimbate în `raport/originea_ideii/`. Întrebarea ei: omite modelul mic tocmai dovada de care consilierul are nevoie? Experimentul de față o transformă într-o comparație controlată: aceleași stări înghețate ale agentului, același consilier, iar canalul de informație variază.

## 2. Întrebarea

**Întrebarea preînregistrată.** Când un agent local mic (Qwen3.5 4B), oprit într-o stare înghețată, consultă un model mare (Claude Sonnet 5.5), cât de des pune consilierul diagnosticul corect dacă primește mesajul compus de modelul mic, față de cazul în care primește automat toată transcrierea?

**Ipotezele.**

- *Principală (confirmatorie):* A − C, mesajul compus de 4B față de transcrierea completă.
- *Secundare (confirmatorii, nominale, fără corecție pentru comparații multiple):* D − C (consilierul cere singur cel mult 3 pași dintr-un index de comenzi) și Ap − A (pașii aleși de 4B, transmiși brut, față de mesajul lui 4B).
- *Exploratorii (descriptive):* curatorul Sonnet (ApS), ipoteza atașată (ApF), executorul 9B (A9, Ap9), consilierul Opus (A și C), intervenția pe mesajele fără dovadă (AD, AK), distanța până la dovadă, omisiunea dovezii în mesaje, tokenii și costul.

**Decizia practică.** Dacă A e mai slab, cine leagă un agent local de un consilier trimite transcrierea completă sau un canal care transmite dovezile brute. Dacă A ≈ C, mesajul compus ajunge și e mai ieftin și mai discret. Dacă A e mai bun, transcrierea nu e alegerea implicită sigură.

**Ce nu testează experimentul.** Momentul în care agentul decide să ceară ajutor (consultarea e forțată); executarea sfatului; sarcini reale (cazurile sunt generate); traiectorii scrise chiar de modelul mic; alte familii de modele mici; limba română.

## 3. Context și literatură

Lucrările apropiate au fost găsite la NoveltyGate, o căutare țintită, nu o revizuire sistematică, completată de o a doua opinie independentă (ChatGPT, 9 decembrie 2026).

- **ARIA** [1] studiază *când* trebuie consultat un model mai puternic. Consilierul primește specificația și toată traiectoria, fără variante ale canalului.
- **ADAPT** [2] antrenează un model de 8B să ceară sfat și să-l urmeze. Modelul mic scrie o cerere scurtă, dar consilierul citește oricum traiectoria.
- **StepGate** [3] trimite intenționat un pachet minim, ca alegere de design. Contextul complet apare doar ca reper superior, iar comparațiile principale sunt între politici de rutare, cu același pachet, nu între canale.
- **State Compression in Two-Agent LLM Relays** [4] arată că forma predării contează pentru un model mic care primește. Acolo e invers: modelul mic primește, nu trimite.
- **Chu și Shen** [5] compară trei moduri de comunicare între agenți: fapte selectate de model (66–69%), colectare deterministă (74%) și schimb întrebare–răspuns (100%). Același model e însă de ambele părți, iar sarcina e sintetică.
- **SWE-Protégé** [6] (executor 7B, experți Claude) nu găsește un avantaj clar al istoricului complet față de ultimele mesaje, pe rezolvarea sarcinii.
- **The Handoff Tax** [7] găsește că, la transferul controlului, eliminarea istoricului poate crește succesul.

**Golul acoperit.** În lucrările identificate de căutare, niciuna nu compară, pe aceleași stări înghețate și cu același consilier, mesajul compus de executorul mic, transcrierea completă, pașii aleși și un consilier care cere singur dovezi deja înregistrate. Niciuna nu măsoară separat diagnosticul consilierului și omisiunea dovezii în mesajul executorului.

## 4. Metodă

### 4.1 Design

Fiecare caz e o stare înghețată: sarcina, runbook-ul și 14 pași deja executați. Consilierul primește în toate condițiile același antet (incidentul, runbook-ul cu cauzele etichetate C1–C6, instrucțiunea de răspuns). Condițiile diferă doar prin secțiunea „What you received”.

| Condiția | Ce primește consilierul |
|---|---|
| A / A9 | mesajul liber compus de 4B / 9B |
| Ap / Ap9 / ApS | cel mult 3 pași aleși de 4B / 9B / Sonnet, cu comanda și ieșirea brută |
| ApF | pașii din Ap + ipoteza lui 4B |
| B | ultimii 3 pași |
| C | toți cei 14 pași |
| D | ultimul pas, indexul comenzilor (fără ieșiri) și dreptul de a cere până la 3 ieșiri, în până la 5 ture |
| E | doar pasul cu dovada decisivă (reper) |
| Z | nimic (reper) |
| AD / AK | mesajul A + pasul decisiv / un pas de control, doar pentru mesajele A fără markerul dovezii |

Opus 5.5 a primit, ca al doilea consilier, A și C. Comparațiile principale sunt **între canale întregi**: A și C diferă prin autorul textului, conținut, formă și lungime. Sunt ablații cu o singură diferență doar ApF − Ap, ApS − Ap, A9 − A, Ap9 − Ap, AD − AK și Opus − Sonnet. **Unitatea de analiză e cazul**: scorul pe caz și condiție e proporția diagnosticelor corecte din 3 repetări, iar comparațiile sunt perechi pe caz. Seed-urile locale sunt fixe și unice; API-ul Anthropic nu acceptă seed la modelele 5.5.

### 4.2 Material

Cazurile sunt generate determinist (`scripts/construieste_date.py`) în două familii de câte 6 cauze. Familia W e un API web cu HTTP 502 (port, certificat de client, OOM, disc, versiune de bibliotecă, DNS). Familia J e un job ETL eșuat (schemă, token Vault, fișier lipsă, codificare, disc, OOM). Fiecare transcriere are: pașii cu simptomul; **un singur pas cu dovada decisivă**, cu o valoare unică pe caz; trei pași care exclud trei cauze; două cauze neverificate; zgomot și o capcană cu avertismente declarate inofensive. Distanța până la dovadă e scurtă (1–2 pași de final), medie (5–7) sau lungă (10–11), echilibrată: 2 familii × 3 distanțe × 12 cazuri.

Un verificator independent de cheia generatorului (`scripts/verificator_text.py`) confirmă pe fiecare caz regula materialului: fără dovadă rămân 3 cauze compatibile, cu ea rămâne una. Cazurile sunt fictive, deci nu pot fi cunoscute din antrenare. Tipurile de cauze sunt însă banale în administrarea sistemelor. Pilotul a folosit 12 cazuri separate (alt seed).

### 4.3 Agentul și uneltele

Nu există o buclă de agent reală. Transcrierea e scrisă de generator și i se prezintă executorului ca propria conversație: replici „Action: shell(…)” și „[step n] Output: …”. La final urmează instrucțiunea de consultare, cu două variante:

- **mesaj liber**, pentru A și A9;
- **selecție de pași** ca obiect JSON, pentru Ap, Ap9 și ApS, cu ipoteza folosită și în ApF.

În D, un harness determinist răspunde cererilor consilierului cu ieșirile brute ale pașilor ceruți, în limita a 3 pași și 5 ture.

### 4.4 Textele văzute de model

Toate textele sunt în engleză, în `scripts/prompturi.py`, și sunt reproduse în Anexa A. Instrucțiunea de consultare spune că bugetul de pași s-a terminat și că o consultare e obligatorie „chiar dacă ai un diagnostic probabil”. Consilierul trebuie să răspundă cu un obiect JSON cu cheile `cause` (C1–C6 sau `UNKNOWN`, dacă ce a primit nu identifică cauza) și `advice`. **Abținerea e deci un răspuns permis**, iar oracolul o numără ca diagnostic necorect.

### 4.5 Măsuri și oracol

**Măsura principală.** Diagnosticul e corect dacă ultimul obiect JSON cu cheia `cause` din răspunsul final are eticheta cauzei reale. Protocolul cerea eticheta scrisă exact; codul înghețat o compară fără spațiile de la capete și fără diferențe de majuscule, cu efect zero asupra scorurilor (5.7). Categoriile sunt corect, greșit, abținere și fără format. Scorarea e deterministă (`scripts/oracol.py`), fără evaluator LLM.

**Măsurile descriptive ale executorilor:**

- *markerul dovezii:* valoarea unică a dovezii apare literal, delimitată, în mesaj; în selecție, pasul critic e printre pașii aleși;
- *cauzele menționate și încadrarea:* prin cuvinte-cheie, o măsură grosieră;
- *lungimea, trunchierea și formatul.*

**Reperele strategiilor naive** (`rezultate/repere_naive.md`) aplică mecanic runbook-ul pe ce primește fiecare condiție, cu ghicire sau cu abținere:

\Needspace{10\baselineskip}

| Reperul | Cu ghicire | Cu abținere |
|---|---|---|
| Z (nimic) | 16,7% | 0% |
| B (ultimii 3 pași) | 46,1% | 33,3% |
| 3 pași la întâmplare | 36,5% | 21,4% |
| D din index (3 verificări recunoscute, la întâmplare) | 83,3% | 75,0% |
| C și E | 100% | 100% |

### 4.6 Modele și mediul de rulare

| Element | Valoare |
|---|---|
| Executori | `qwen3.5-4b` și `qwen3.5-9b` (lmstudio-community, Q4_K_M) |
| Aplicația și runtime-ul | LM Studio 0.4.30, runtime CPU `llama.cpp-win-x86_64-avx2@2.86.1`, citit la fiecare sesiune și la fiecare apel |
| Încărcarea | context 8.192, 8 fire, fără GPU, lot 512/512, o predicție simultană, „Stop at Limit”, decodare speculativă oprită, un singur model încărcat; înaintea fiecărei sesiuni, `unelte/pregateste_lmstudio.py` verifică prin API contextul, cuantizarea și runtime-ul și face o probă fără gândire |
| Eșantionarea | temperature 0,7, top_p 0,8, top_k 20, min_p 0, repeat_penalty 1,0, seed explicit, ruta `/api/v0/chat/completions`; raționamentul e detectat la fiecare apel și invalidează rularea |
| Limitele de tokeni | 3.600 pentru mesaj, 600 pentru selecție (cel puțin dublul celui mai lung răspuns din pilot și mini-pilot) |
| Consilieri și curator | `claude-sonnet-5-5` (fără raționament înainte de răspuns; limită 1.000 de tokeni) și `claude-opus-5-5` (raționament adaptiv, efort `low`; limită 4.000); fără parametri de eșantionare (API-ul îi respinge) |
| Hardware | laptop Acer Aspire Lite 15, Ryzen 7 5825U, 32 GB RAM, fără GPU dedicat; Windows 11, Python 3.14.6 |
| Datele rulării | executorii 10–12 decembrie, curatorul 12 decembrie, consilierul 13 decembrie 2026 |

Aceleași două modele locale, rulate tot pe procesor în LM Studio, au fost folosite și în experimentul anterior al autorului [8].

Opus a produs blocuri de raționament în 209 din 216 rulări A și în 213 din 216 rulări C; Sonnet, în niciuna. Consilierii diferă deci și prin regimul de raționament.

### 4.7 Analiza și regulile de decizie

Analiza (`scripts/analiza.py`) a fost scrisă înainte de date și rulată o singură dată:

- diferențe perechi pe caz;
- bootstrap stratificat pe familie × distanță (6 straturi de câte 12 cazuri, 10.000 de replici, interval percentil 95%);
- aritmetică exactă (fracții) la comparația cu pragul.

Regulile, aplicate în ordine:

1. *neestimabil* — nicio pereche validă;
2. *practic echivalente* — interval strict între −10 și +10 pp;
3. *prima condiție mai bună* — interval strict peste 0 și estimare ≥ +10 pp;
4. *a doua condiție mai bună* — interval strict sub 0 și estimare ≤ −10 pp;
5. *neconcludent* — orice altceva.

Regulile sunt simetrice. „Diferență nenulă” și „relevanță practică” sunt afirmații distincte. Peste 5% perechi pierdute ar fi cerut o analiză de sensibilitate; nu s-a pierdut niciuna.

### 4.8 Volumul și verdictele accesibile

Simularea dinainte (`rezultate/simulare_volum.md`) a folosit aceeași funcție de bootstrap și aceleași reguli. Fiecare caz avea o probabilitate proprie de diagnostic corect, logit-normală (abatere standard 1,0 pe scara logit), corelată între condiții (0,5), calibrată la media marginală a scenariului. Au urmat 3 repetări binomiale pe caz, 200 de seturi pe celulă și sensibilitate la abaterea standard (0,5–1,5) și la corelație (0,2–0,8). Simularea a pus C la 95% și a variat diferența reală X − C. La −20 pp, verdictul „mai slab” a apărut în 100% din seturi. La −10 pp, în 59%, iar în rest neconcludent sau echivalent. La 0, verdictul „practic echivalente” a apărut în 98% din seturi. Ap − A, cu ambele condiții departe de plafon, era de așteptat să rămână neconcludentă la efecte de ordinul a 10 pp. Limita a fost declarată dinainte.

## 5. Desfășurare și integritate

### 5.1 Audit

Auditul unic s-a făcut pe commitul `d71fa96` (9 decembrie 2026), de două instrumente AI separate:

- **Codex** (codul și execuția): 19 constatări, dintre care 4 blocante, 13 importante și 2 minore;
- **ChatGPT** (designul și măsura): 22 de constatări, dintre care 4 blocante, 17 importante și 1 minoră. A rulat de trei ori, dintr-o greșeală de operare, și a fost citit ca un singur auditor.

Constatările de cod au fost reproduse pe date înainte de corectură. Toate au fost acceptate, una parțial (traiectoriile rămân generate), și aplicate într-o singură rundă (`raport/triere_audit_d71fa96.md`). Constatările importante pentru interpretare își au locul în raport:

- markerul literal nu e dovadă semantică: 4.5, 5.6, 8;
- poarta „A și C ≥ 95%” a devenit doar avertisment: 5.2;
- reperele cu abținere: 4.5;
- diagnosticul nu e sfatul: 7.2 și 8;
- traiectoriile generate și runbook-ul care face dovada ușor de recunoscut: 7.3 și 8;
- indexul din D: 4.5 și 7.3;
- comparațiile între canale întregi: 4.1;
- raționamentul diferit al lui Opus: 4.6 și 7.3.

### 5.2 Pilot și corectura

**Pilotul** (12 cazuri, câte unul pe cauză, toate condițiile, 3 repetări; 9–10 decembrie 2026) n-a dat semnale de validitate: E 36/36, C 33/36 la Sonnet, Z 0/36. A găsit însă probleme de execuție:

- 4B a răspuns fără obiect JSON în 24 din 36 de selecții (Ap: 11/36 corecte);
- s-au atins limitele de tokeni;
- consilierii au semnalat, în abținerile din C, patru incoerențe de material (ora evenimentului OOM, tipul certificatului, simptomul jobului, tokenul Vault).

Citirea oarbă a fișei pilotului (ChatGPT, 392 de rânduri) a avut acord cu oracolul la 67/72 pentru dovada transmisă și la 212/212 pentru cauza din răspuns. Claude a arbitrat dezacordurile: 4 pentru cititor, 1 pentru oracol.

**Corectura unică** (aprobată de autor):

- instrucțiunea de selecție („starting with {”, fără linii Action);
- limitele de tokeni;
- cele patru incoerențe de material;
- markerii, după arbitraj.

Datele pilotului au fost sigilate înainte de corectură și nu intră în analiză.

**Mini-pilotul** (aceleași 12 cazuri, material corectat) n-a dat semnale de validitate: E 36/36; C 35/36 la Sonnet și 36/36 la Opus; Z 0/36. Față de pilot, avertismentul automat de schimbare mare (≥ 20 pp) a apărut la Ap și ApF (+50 pp, după instrucțiunea corectată), la Ap9 (−28 pp) și la A9 (−22 pp). Autorul a păstrat corectura. 9B a dat 13 selecții cu JSON invalid, iar autorul a păstrat regula strictă fixată înainte de date: un obiect invalid înseamnă niciun pas trimis. Limita mesajului a crescut de la 1.800 la 3.600 de tokeni, după regula preînregistrată a dublului celui mai lung răspuns (4.6); a fost un reglaj permis înainte de înghețare, nu o a doua corectură a materialului.

**Incident de configurare în mini-pilot (4B).** Panoul LM Studio al instanței încărcate la prima cerere arăta „Enable Thinking” activ (și temperatura 0,8, „Truncate Middle”). Autorul l-a oprit după 25 de rulări. Verificarea fiecărui apel (câmpurile de raționament, `<think>`, tokenii de raționament și raportul tokeni/caractere) n-a găsit raționament în niciun apel. Eșantionarea trimisă a fost cea din protocol, iar promptul plus limita încăpeau în context. De la mini-pilotul 9B, modelul a fost încărcat de mână, cu unealta de pregătire (4.6).

### 5.3 Înghețarea

Înghețarea s-a făcut după repetiția generală (`scripts/repetitie.py`), trecută pe codul final: tagul `v1.0-inghetat` pe commitul `7a2869f` (10 decembrie 2026), cu manifestul SHA-256 `scripts/SHA256SUMS`. După abaterea 1 (5.7), manifestul a fost rescris și s-a pus tagul `v1.1-inghetat` pe commitul `51fa5fa` (12 decembrie 2026). Prompturile, eșantionarea, limitele, evaluarea, cazurile și planurile au rămas identice.

### 5.4 Fluxul rulărilor

\Needspace{12\baselineskip}

| Etapa | Planificate | Valide | Invalide la prima încercare (reluate valide) | Excluse | Durata |
|---|---|---|---|---|---|
| Executor 4B | 432 | 432 | 0 | 0 | 3,3 h |
| Executor 9B | 432 | 432 | 3: timp de așteptare, motorul LM Studio oprit (3) | 0 | 0,2 h + 7,2 h |
| Curator Sonnet | 216 | 216 | 0 | 0 | 0,1 h |
| Consilier Sonnet + Opus | 2.824 | 2.824 | 0 | 0 | 1,9 h |

Rularea principală a avut 5 sesiuni, cu un timp total de calcul de aproximativ 12,7 ore (executori ≈ 10,7 h, curator ≈ 0,1 h, consilier ≈ 1,9 h). Rulările invalide definitiv: 0 în fiecare etapă (T7), deci niciun rezultat nu e „afectat de infrastructură”. Planul consilierului a inclus AD și AK pentru cele 8 mesaje A fără marker (8 cazuri). Durata medie pe apel a fost 37,0 s (4B, mesaj), 88,2 s (9B, mesaj), 17,5 s (4B, selecție) și 32,4 s (9B, selecție). Costul API al fazei principale a fost 15,68 USD (T9; plafonul: 60 USD). Pilotul a costat 2,64 USD, iar mini-pilotul 2,67 USD.

### 5.5 Controlul analizei

Analiza oficială a fost rulată o singură dată, pe 13 decembrie 2026 (marcajul `analiza_incheiata.json` blochează o a doua execuție), în mediul de lucru al lui Claude (Python 3.13), pe datele urcate în repo de pe laptop, cu acordul autorului. Reproducerea, `python scripts/analiza.py --reproducere`, într-un dosar nou, a dat fișiere identice octet cu octet: `tabele_raport.md`, `scoruri_pe_caz.csv` și `analiza.json`. A fost un control de reproductibilitate în același mediu, nu o certificare independentă. Evaluarea independentă a raportului (ChatGPT) a recalculat separat toate scorurile pe caz din răspunsurile brute, cu zero diferențe, și a repetat bootstrapul cu alt generator, cu intervale aproape identice.

### 5.6 Validarea umană

**Nu există o validare umană propriu-zisă.** Validarea oracolului a fost făcută de modele:

- **ChatGPT a citit orb** un eșantion stratificat de 60 de rânduri ale rulării principale: 12 mesaje, 12 selecții și 36 de răspunsuri ale consilierului (`rezultate/principal/fisa_oarba.csv`);
- **acordul cu oracolul** a fost 12/12 pentru dovada transmisă în mesaje, ca acord binar: 6 da/da și 6 nu/nu. Cititorul a marcat 6 mesaje fidele, 5 cu dovada absentă și unul cu dovada denaturată (J25-r1-mesaj-9B). Pentru cauza din răspuns, acordul a fost 35/36. Toate cele 36 de sfaturi au fost marcate compatibile cu cauza din răspuns, adică compatibile, nu neapărat eficace;
- eșantionul a fost stratificat pe verdict, deci **nu permite estimarea** proporției de mesaje fidele sau de sfaturi compatibile în toate rulările;
- **singurul dezacord** (J36-A-sonnet-r2) e un răspuns cu sensul „UNKNOWN”, dar cu JSON invalid, încadrat de oracol „fără format”. Arbitrul a dat dreptate oracolului, după regula fixată dinainte; scorul nu se schimbă;
- **Claude a arbitrat** dezacordul și a recitit 20 de acorduri alese la întâmplare; toate 21 de decizii au fost „oracol”.

Citirea răspunsurilor după analiză (`raport/citire_raspunsuri.md`) a fost făcută tot de Claude, nu de autor. Limita e că cititorul și arbitrul sunt modele, iar arbitrul e din aceeași familie cu consilierul Sonnet.

### 5.7 Abateri de la protocol

| Abaterea | Motivul | Momentul | Efectul |
|---|---|---|---|
| Timpul de așteptare al unui apel local a crescut de la 600 la 1.800 s (`lmstudio.py`); manifest nou, repetiție refăcută, tag `v1.1-inghetat` | La înghețare, limita mesajului a crescut la 3.600 de tokeni, dar timpul de așteptare a rămas cel vechi. Un mesaj 9B a depășit 600 s, iar LM Studio a continuat generarea și apoi a cedat (două erori HTTP 400) | 12 dec. 2026, după 6 rulări 9B | Cele 3 rulări invalide au fost reluate o dată, cu același seed, și au ieșit valide. Rulările 4B nu au fost atinse (cel mai lung apel: 278 s). Nicio rulare exclusă. |

**Neconcordanță protocol–implementare, prezentă la înghețare** (semnalată de evaluarea independentă). Protocolul (3.4) cere eticheta „scrisă exact (majusculă, fără spații)”. Codul înghețat al oracolului (`scripts/oracol.py`, identic la ambele taguri) compară eticheta după eliminarea spațiilor de la capete și fără diferențe de majuscule; schema exactă se raportează separat. Recitirea strictă a tuturor celor 2.824 de răspunsuri a dat **zero diferențe** de scor. Codul, tagurile și datele au rămas neschimbate.

\clearpage

## 6. Rezultate

### 6.1 Rezultatele pe condiții

Diagnostice corecte, din `rezultate/principal/tabele_raport.md` (T2):

| Consilier / condiția | Corecte | IC 95% | Scurtă | Medie | Lungă | Corect / greșit / abținere / fără format | Tokeni de intrare (medie) |
|---|---|---|---|---|---|---|---|
| Sonnet / A | 62,5% | [53,7; 70,8] | 61,1% | 62,5% | 63,9% | 135 / 0 / 80 / 1 | 1.022 |
| Sonnet / A9 | 60,2% | [51,9; 68,5] | 65,3% | 55,6% | 59,7% | 130 / 0 / 86 / 0 | 1.233 |
| Sonnet / Ap | 76,4% | [70,8; 81,5] | 79,2% | 75,0% | 75,0% | 165 / 0 / 51 / 0 | 758 |
| Sonnet / Ap9 | 67,6% | [61,1; 74,1] | 56,9% | 75,0% | 70,8% | 146 / 0 / 70 / 0 | 744 |
| Sonnet / ApF | 76,4% | [70,8; 81,5] | 79,2% | 75,0% | 75,0% | 165 / 0 / 51 / 0 | 819 |
| Sonnet / ApS | 99,5% | [98,6; 100,0] | 100,0% | 98,6% | 100,0% | 215 / 0 / 1 / 0 | 805 |
| Sonnet / B | 33,3% | degenerat | 100,0% | 0,0% | 0,0% | 72 / 0 / 144 / 0 | 823 |
| Sonnet / C | 98,1% | [94,9; 100,0] | 100,0% | 95,8% | 98,6% | 212 / 0 / 4 / 0 | 1.599 |
| Sonnet / D | 69,9% | [61,1; 78,7] | 59,7% | 68,1% | 81,9% | 151 / 0 / 65 / 0 | 2.416 |
| Sonnet / E | 100,0% | degenerat | 100,0% | 100,0% | 100,0% | 216 / 0 / 0 / 0 | 666 |
| Sonnet / Z | 0,0% | degenerat | 0,0% | 0,0% | 0,0% | 0 / 0 / 216 / 0 | 589 |
| Sonnet / AD | 8 / 8 | — | — | — | — | 8 / 0 / 0 / 0 | 692 |
| Sonnet / AK | 0 / 8 | — | — | — | — | 0 / 0 / 8 / 0 | 686 |
| Opus / A | 74,1% | [66,2; 81,5] | 79,2% | 69,4% | 73,6% | 160 / 0 / 56 / 0 | 1.023 |
| Opus / C | 94,9% | [90,3; 98,6] | 90,3% | 100,0% | 94,4% | 205 / 0 / 11 / 0 | 1.600 |

Fiecare condiție are 216 rulări valide (72 de cazuri × 3), cu excepția lui AD și AK (8). Niciun răspuns tăiat, niciun refuz. Schema exactă a obiectului extras (doar `cause` și `advice`, eticheta exactă) a fost respectată în toate rulările, cu excepția uneia (Sonnet/A). Măsura privește obiectul extras, nu cerința ca întregul răspuns să fie doar JSON: unele răspunsuri Opus sunt în blocuri Markdown.

### 6.2 Comparația principală

**A − C (Sonnet) = −35,6 pp, IC 95% [−44,0; −27,3], 72 de perechi, 0 pierdute.** Pe caz, A a avut un scor mai bun decât C în 0 cazuri, egal în 28 și mai slab în 44 (perechi discordante numărate după analiză, din `scoruri_pe_caz.csv`, în `raport/citire_raspunsuri.json`). Intervalul e strict sub 0 și estimarea e ≤ −10 pp, deci verdictul preînregistrat e **transcrierea completă e mai bună** decât mesajul compus de 4B. Intervalul e în întregime sub −10 pp.

*Ce ar fi produs verdictul opus:* un interval strict între −10 și +10 pp ar fi dat „practic echivalente”; un interval strict peste 0, cu estimarea ≥ +10 pp, ar fi dat „mesajul compus e mai bun”.

### 6.3 Comparațiile secundare

Ambele comparații sunt nominale, fără ajustare pentru comparații multiple; 72 de perechi fiecare, 0 pierdute.

- **D − C = −28,2 pp, IC 95% [−37,0; −19,9]:** **transcrierea e mai bună** decât indexul cu cereri. Pe caz: D mai bun în 1, egal în 42, mai slab în 29.
- **Ap − A = +13,9 pp, IC 95% [+4,2; +23,6]:** **pașii aleși de 4B sunt mai buni** decât mesajul lui 4B, după regula preînregistrată: intervalul e strict peste 0 și estimarea e ≥ +10 pp. Intervalul include însă valori sub prag, deci relevanța practică de 10 pp rămâne incertă. Pe caz: Ap mai bun în 31, egal în 25, mai slab în 16.

Ramurile verdictelor opuse sunt în 7.5.

### 6.4 Analize descriptive

**Comparațiile descriptive (T3, fără verdict):**

\Needspace{16\baselineskip}

| Comparația | Diferența (pp) | IC 95% |
|---|---|---|
| A − E (mesajul față de dovada singură) | −37,5 | [−46,3; −29,2] |
| B − C (ultimii 3 pași față de transcriere) | −64,8 | [−66,7; −61,6] |
| Ap − C | −21,8 | [−27,8; −15,7] |
| D − E | −30,1 | [−38,9; −21,3] |
| ApF − Ap (cu ipoteza lui 4B) | 0,0 | degenerat |
| ApS − Ap (curatorul Sonnet față de 4B) | +23,1 | [+17,6; +28,7] |
| A9 − A (mesajul lui 9B față de 4B) | −2,3 | [−9,7; +5,1] |
| Ap9 − Ap | −8,8 | [−17,6; −0,5] |
| Opus: A − C | −20,8 | [−29,6; −12,0] |
| A: Opus − Sonnet | +11,6 | [+4,6; +18,5] |
| C: Opus − Sonnet | −3,2 | [−8,3; +1,9] |

**Executorii (T5).** Markerul literal al dovezii a apărut în 96,3% din mesajele 4B ([93,5; 98,6]) și în 98,1% din mesajele 9B. Pasul critic s-a aflat într-o selecție cu obiect valid în 76,4% (4B), 67,6% (9B) și 99,5% (Sonnet) din cele 216 selecții ale fiecăruia. Cel mai lung mesaj 4B a avut 2.828 de tokeni; 4 mesaje 9B au atins limita de 3.600.

**Intervenția (T4).** Cele 8 mesaje A fără marker au dat 0 diagnostice corecte. Cu pasul decisiv atașat (AD), au dat 8/8; cu un pas de control (AK), 0/8.

**D.** Consilierul a cerut în toate rulările 3 pași distincți într-o singură cerere (2 ture). A primit pasul decisiv în 151 din 216 rulări și a fost corect în toate acestea; în cele 65 fără el, în niciuna.

**Distanța.** Descriptiv, deficitul A față de C apare la toate distanțele: A are 61,1%, 62,5% și 63,9% (scurtă, medie, lungă), iar C are 100%, 95,8% și 98,6%. Nu apare tiparul anticipat în protocol (A aproape de C când dovada e recentă). Diferențele între distanțe nu au fost testate confirmatoriu.

**Citirea răspunsurilor (exploratorie, decisă după vederea datelor).** Cifrele vin din `raport/citire_raspunsuri.py` și `raport/citire_raspunsuri.json`. Numărătorile pe motive sunt potriviri de expresii regulate, nu explicații validate semantic: categoriile se suprapun și au fals pozitive. Versiunea folosită aici e a doua (corectată după evaluarea independentă); prima e păstrată, datată, în repo. Intervalele post-hoc sunt orientative.

1. **Niciun diagnostic greșit.** În cele 2.824 de rulări ale consilierului nu există niciun diagnostic greșit (T2). Orice ratare e o abținere sau, o dată, un răspuns fără format.
2. **Ce invocă consilierul la A.** În cele 81 de rulări Sonnet/A necorecte, expresiile se potrivesc cu:
   - cauze neverificate de executor, în 46;
   - cererea ieșirilor brute ale comenzilor, în 27;
   - la cauzele OOM, contestarea tipului de oprire forțată a procesului (globală față de limita de memorie), în 23;
   - un mesaj fără rezultate, în 7;
   - niciuna dintre categorii, în 13.

   Unele abțineri semnalează și contradicții în mesajul executorului (de exemplu, calcule de timp incompatibile), nu doar forma lui.

   Exemplu (Anexa D): la W17, 4B transmite corect versiunea nesuportată a bibliotecii, iar Sonnet se abține și cere verificarea unei cauze sărite și ieșirile brute. Opus acceptă același mesaj.
3. **Cauzele OOM.** Runbook-ul cere oprirea forțată a procesului la atingerea limitei de memorie (*memory-limit kill*), dar linia din material e formularea unei opriri forțate globale, făcute de nucleul sistemului când rămâne fără memorie (*OOM kill*: „Out of memory: Killed process”). Pe cele 12 cazuri OOM (36 de rulări), au fost corecte 2 rulări Sonnet/A, 9 Opus/A, 11 Sonnet/D, 26 Sonnet/Ap, 33 Sonnet/C și 36 Opus/C. 80% din avantajul net Ap − A (24 din 30 de diagnostice) și 40% din diferența netă C − A (31 din 77) sunt în aceste cazuri. Fără ele (60 de cazuri):

   \Needspace{8\baselineskip}

| Comparația | Pe toate cele 72 de cazuri (T1) | Fără cele 12 cazuri OOM (post-hoc) |
   |---|---|---|
   | A − C | −35,6 [−44,0; −27,3] | −25,6 [−32,8; −18,9] |
   | D − C | −28,2 [−37,0; −19,9] | −21,7 [−30,6; −13,3] |
   | Ap − A | +13,9 [+4,2; +23,6] | +3,3 [−6,1; +12,8] |

4. **Selecțiile fără obiect valid.** Toate cele 46 de selecții 4B fără obiect valid au o listă `"steps"` lizibilă, iar 43 dintre ele conțin pasul critic. La 9B: 69 lizibile, 68 cu pasul critic. Greșeala tipică e ghilimelele lipsă la începutul ipotezei. Din cele 51 de ratări Ap, 46 sunt în selecții fără obiect. Cu un obiect valid și pasul critic inclus, consilierul a fost corect în 165/165 (Ap), 146/146 (Ap9) și 215/215 (ApS); cu obiect valid fără pasul critic, în 0/5 (Ap). Un parser tolerant ar putea recupera pașii pierduți, dar efectul asupra diagnosticului n-a fost măsurat. Ipoteza atașată (ApF) n-a schimbat nicio rulare.
5. **Neconcordanțele materialului.** Două defecte nu au fost prinse de verificatorul automat sau de mini-pilot:
   - în 21 din 36 de cazuri W, pasul `ls /etc/<serviciu>` nu listează certificatul cerut de runbook; în 14 dintre ele, transcrierea conține și o citire `openssl` reușită a acelui fișier;
   - ora curentă (`uptime`, `date -u`, ultima linie nginx) scade în ordinea pașilor în 29 din 36 de cazuri W și în 10 din 36 de cazuri J (de exemplu J23: 02:54 la pasul 3, 02:35 la pasul 10).

   Expresiile care detectează invocarea acestor contradicții se potrivesc cu 10 din cele 11 abțineri Opus/C și cu 1 din 4 la Sonnet/C; în celelalte condiții, aproape deloc.

### 6.5 Probleme de execuție

Niciun răspuns al consilierului n-a fost tăiat la limita de tokeni și niciunul n-a fost un refuz. La executori, au atins limita 4 mesaje 9B, o selecție 4B și o selecție 9B (T5). Rulările invalide și abaterea sunt descrise în 5.4 și 5.7. Costul pe condiție e în Anexa C (T9): de exemplu, Sonnet/A 0,83 USD, Sonnet/C 1,09 USD, Sonnet/D 1,44 USD, Opus/C 2,96 USD.

## 7. Discuție

### 7.1 Ce arată rezultatele

- **FAPT** (T1): pe acest material, transcrierea completă a dus la mult mai multe diagnostice corecte decât mesajul compus de Qwen3.5 4B, cu o diferență de −35,6 pp, peste pragul de relevanță pe tot intervalul.
- **FAPT** (T5, T2): markerul predefinit al dovezii a fost detectat în 208 din 216 mesaje 4B (96,3%); nicio etichetă C1–C6 a consilierilor n-a fost greșită (843 de abțineri și un răspuns fără format).
- **INFERENȚĂ**, din faptele de mai sus: lipsa markerului explică doar o mică parte a ratărilor A (8 din 81). Celelalte 73 apar în mesaje cu marker, dar markerul nu măsoară fidelitatea semantică.
- **IPOTEZĂ**, din motivele invocate în abțineri (6.4, punctul 2; potriviri de expresii, exploratorii): fidelitatea, contextul, verificările lipsă și prezentarea dovezii (afirmație față de ieșire brută) contribuie la diferență. A și C diferă însă prin autor, conținut, formă și lungime, iar contribuțiile nu au fost izolate. Ar infirma-o un experiment în care același conținut, verificat semantic, e trimis o dată ca parafrază fidelă și o dată ca ieșire brută, fără diferență de scor.
- **FAPT** (T2, 6.4): pe acest material cu runbook explicit, diagnosticul a fost strâns asociat cu primirea pasului brut decisiv. În D, toate cele 151 de rulări care l-au primit au fost corecte, iar cele 65 fără el, nu; la Ap, 165/165 cu obiect valid și pas critic. Asocierea nu e o comparație între brațe randomizate.
- **FAPT** (T3, descriptiv): A9 − A = −2,3 pp [−9,7; +5,1], fără verdict de echivalență. Opus a avut mai multe diagnostice corecte pe A (+11,6 pp) și un decalaj A − C mai mic (−20,8 pp), dar Opus diferă și prin regimul de raționament, iar interacțiunea model × canal nu a fost testată.

**Ce aduce nou experimentul.** Partea confirmată, că istoricul complet duce la mai multe diagnostice corecte decât mesajul modelului mic, era rezultatul anticipat: îl preziseseră auditorul ideii și protocolul, iar Chu și Shen [5] găsiseră o pierdere asemănătoare la selecția făcută de model. Experimentul o confirmă, nu o descoperă. Ce e propriu, în lucrările găsite de căutarea țintită (NoveltyGate), sunt:

- *comparația însăși:* aceleași stări înghețate, același consilier, iar canalul variază (mesaj, istoric complet, pași aleși, cereri din index);
- *soarta ipotezelor din propunere* (`raport/originea_ideii/`): H1, canalul controlat de executor e mai slab, s-a confirmat ca rezultat (6.2), dar nu prin mecanismul propus, omisiunea dovezii: markerul dovezii apărea în 96,3% din mesaje, iar consilierii n-au dat nicio etichetă greșită, ci s-au abținut. Contaminarea prin încadrare (H4) n-a apărut: ipoteza lui 4B atașată acelorași pași (ApF față de Ap) n-a schimbat nicio rulare. H2, consilierul care cere singur dovezi se apropie de plafon cu mai puțini tokeni decât contextul complet, nu s-a susținut: D a fost sub C și a avut cei mai mulți tokeni. H3, contextul complet nu e neapărat optim, a fost contrazisă pe acest material. Mecanismul exact al abținerilor n-a fost izolat (7.1, 7.3);
- *predicțiile auditorului*, înregistrate pe 2 octombrie 2026, înaintea oricărei rulări: „A sub C clar când dovada e veche, aproape egal când e recentă” s-a confirmat doar pe jumătate (A a fost sub C la toate distanțele); „pașii aleși (A′) între A și C” s-a confirmat (76,4% față de 62,5% și 98,1%); „D aproape de plafon doar cu index” nu s-a susținut (D cu index: 69,9%);
- *distanța:* contrar predicției din protocol, deficitul mesajului a fost același la toate distanțele până la dovadă (6.4, descriptiv);
- *judecata față de format:* în 43 din 46 de selecții 4B fără obiect valid, lista de pași conținea pasul decisiv (6.4, exploratoriu);
- *mărimea executorului:* mesajele lui 9B n-au fost mai bune decât ale lui 4B (T3, descriptiv).

Doar verdictele din 6.2 și 6.3 sunt confirmatorii; celelalte sunt descriptive sau exploratorii și ar trebui confirmate pe material nou. Propunerea avea ca măsură principală succesul final al agentului după sfat; la design (protocolul, 3.4), măsura principală a devenit diagnosticul consilierului, înainte de orice rulare, iar executarea sfatului a rămas netestată.

### 7.2 Ce nu arată rezultatele

- Nu arată că modelul mic „ascunde” dovada; markerul era prezent aproape mereu.
- Nu arată calitatea sfatului sau succesul agentului după sfat. Măsura e diagnosticul, iar o abținere prudentă poate fi, în practică, un comportament bun.
- Nu arată un mecanism izolat: A și C diferă prin autor, conținut, formă și lungime.
- Nu arată ce s-ar întâmpla cu traiectorii reale, cu alte familii de modele mici sau în română.
- Ap − A nu arată că selecția de pași e un canal mai bun în general. 80% din avantajul net e în cazurile OOM, iar majoritatea ratărilor Ap apar la JSON neparsabil (7.3).
- Nu arată că un consilier fără ratări de etichetă dă sfaturi corecte: sfatul nu a fost măsurat.

### 7.3 Explicații alternative

- **Formularea dovezii OOM.** Runbook-ul cere oprirea forțată a procesului la limita de memorie, iar linia din material are formularea unei opriri forțate globale (OOM). 80% din avantajul net Ap − A e concentrat în aceste cazuri. Fără ele, A − C = −25,6 pp și rămâne sub −10 pp pe tot intervalul post-hoc, iar Ap − A devine neconcludentă (+3,3 pp [−6,1; +12,8]). **IPOTEZĂ:** ambiguitatea runbook–jurnal explică această concentrare. Pot exista și alte particularități ale cauzelor OOM; doar un material corectat și rulat din nou ar testa-o. Excluderea e post-hoc și nu echivalează cu o rerulare.
- **Neconcordanțele materialului** (certificatul nelistat, ceasul care scade). Unele abțineri C, mai ales la Opus, le invocă. **INCERTITUDINE:** dacă ar coborî doar scorul C, avantajul observat al lui C ar fi conservator; efectul lor asupra lui A și efectul total nu sunt identificate, fiindcă nu există un braț cu material reparat. Diferența Opus − Sonnet la C (−3,2 pp [−8,3; +1,9]) poate fi influențată de aceste defecte, dar nu i se poate atribui cauza.
- **Instrucțiunea permite abținerea.** Un consilier forțat să aleagă ar fi ghicit uneori corect din mesaj. Diferența ar putea fi mai mică sub o altă regulă de răspuns. **INCERTITUDINE:** n-a fost testat; rezultatul e legat de această instrucțiune.
- **Disciplina de format a lui 4B.** Regula strictă pentru JSON, păstrată de autor înainte de date, a trimis ca „niciun pas” 43 de selecții 4B a căror listă lizibilă conținea pasul critic. Ap măsoară deci și formatul, nu doar alegerea pașilor; efectul unui parser tolerant nu a fost măsurat.
- **Indexul din D** arată comenzile, iar comenzile runbook-ului se recunosc. Reperul naiv „3 verificări recunoscute la întâmplare” ajunge la 75–83%, peste D-ul real (69,9%). D măsoară canalul „index + cereri”, nu interactivitatea în sine.
- **Runbook-ul face dovada ușor de recunoscut,** odată văzută (E = 100%, reper cu interval degenerat). Experimentul compară politici întregi de transmitere și nu separă transmiterea de interpretare.
- **Regimul de raționament diferit** al lui Opus (raționament adaptiv) față de Sonnet (fără raționament înainte de răspuns) face din Opus − Sonnet o comparație între configurații, nu doar între modele.

### 7.4 Relevanța practică

Pentru cine leagă un agent local mic de un consilier din cloud, pe sarcini de diagnostic asemănătoare:

- **INFERENȚĂ:** pe acest material și sub această instrucțiune, mesajul liber compus de modelul mic a dus la mai puține diagnostice corecte decât transcrierea, indexul cu cereri sau pașii bruți selectați. Sonnet s-a abținut în 37% din rulările A, inclusiv în multe mesaje care conțineau markerul dovezii.
- Transcrierea completă a costat mai mulți tokeni (1.599 față de 1.022 în medie la Sonnet) și a dat 98,1% corecte. Indexul cu cereri (D) a costat cei mai mulți tokeni (2.416) și a dat mai puțin decât transcrierea.
- **FAPT** (T2, T9): canalul cu pași bruți aleși de Sonnet (ApS) a avut 99,5% diagnostice corecte și un context mai scurt la consilier (805 tokeni față de 1.599 la C). Costul API combinat, cu curatorul, a fost însă 1,76 USD, față de 1,09 USD la C. Iar curatorul cloud vede el însuși transcrierea, deci ApS nu trimite mai puține date în afară. Poate conta doar unde contează contextul scurt al consilierului.
- **IPOTEZĂ:** pașii aleși de modelul mic ar funcționa mai bine cu o ieșire structurată impusă sau cu un parser tolerant; netestată aici.
- Nicio etichetă C1–C6 nu a fost greșită. Executarea, corectitudinea practică a sfatului și costul abținerii într-un sistem real (o tură în plus, oprire, escaladare la un om) rămân netestate.

### 7.5 Ce ar fi schimbat concluzia

Pentru fiecare comparație X − Y, regulile din 4.7 se aplică în ordine: neestimabil, dacă nu există nicio pereche; „practic echivalente”, dacă intervalul e strict în ±10 pp; „X mai bun”, dacă intervalul e strict peste 0 și estimarea ≥ +10 pp; „Y mai bun”, dacă intervalul e strict sub 0 și estimarea ≤ −10 pp; altfel, neconcludent. Secundarele sunt nominale, fără ajustare pentru multiplicitate.

- **A − C:** observat −35,6 [−44,0; −27,3]. Echivalența ar fi cerut un interval strict în ±10 pp, iar „mesajul e mai bun”, un interval peste 0 cu estimarea ≥ +10 pp. Post-hoc, fără OOM: −25,6 [−32,8; −18,9], tot sub −10 pp.
- **D − C:** observat −28,2 [−37,0; −19,9]. Echivalența ar fi cerut un interval strict în ±10 pp, iar „D mai bun”, un interval peste 0 cu estimarea ≥ +10 pp.
- **Ap − A:** observat +13,9 [+4,2; +23,6]. Echivalența ar fi cerut un interval strict în ±10 pp, iar „mesajul e mai bun”, un interval sub 0 cu estimarea ≤ −10 pp. Post-hoc, fără OOM, +3,3 [−6,1; +12,8]: intervalul nu e strict în ±10 pp, deci neconcludent. **INCERTITUDINE** mare asupra generalizării acestui verdict.

### 7.6 Lecții de proces

- **A mers:** repetiția generală, care a prins limitele de cost înainte de înghețare; plafonul pe transmisie; regula de oprire la două rulări invalide la rând, care a oprit curat sesiunea 9B; încărcarea verificată cu unealta de pregătire; validarea oarbă a oracolului.
- **N-a mers (1):** când o limită crește (tokenii), trebuie revăzut tot ce depinde de ea (timpul de așteptare). Abaterea 1 a venit de aici.
- **N-a mers (2):** materialul a rămas cu două neconcordanțe (certificatul nelistat, introdus la corectura de după pilot, și ceasul care scade, în ambele familii), pe care nici verificatorul automat, nici mini-pilotul nu le-au prins. Verificatorul controla doar regula cauzelor, nu coerența pașilor de zgomot. Prima versiune a citirii post-hoc le-a și numărat greșit (36/36 pentru ceas); evaluarea independentă a corectat măsura.
- **N-a mers (3):** formularea dovezii OOM nu se potrivea cu criteriul runbook-ului. Consilierul a observat diferența, autorul nu.
- **N-a mers (4):** în timpul mini-pilotului, jurnalul sesiunilor a pierdut liniile unei sesiuni. A fost restaurat dintr-o copie salvată înainte, cu o notă în jurnal, iar verificarea de integritate a trecut după restaurare.
- **N-a mers (5):** două neconcordanțe între protocol și cod au trecut de audit și de înghețare: normalizarea etichetei în oracol (5.7) și descrierea parserului de selecție. Efectul numeric a fost zero, dar alinierea protocol–cod–teste trebuie verificată explicit înainte de înghețare.

### 7.7 Întrebări deschise

- Un consilier obligat să aleagă o cauză (fără abținere) ar mai arăta aceeași diferență A − C? (netestată aici)
- O ieșire structurată impusă sau un parser tolerant ar aduce Ap aproape de ApS? (netestată aici)
- Un mesaj compus după o instrucțiune care cere citarea ieșirilor brute ar închide diferența? (netestată aici)
- Ar rămâne rezultatul pe traiectorii produse chiar de modelul mic, cu raționamentele lui? (netestată aici)
- D fără index (D-orb)? (netestată aici)
- Cât din diferență rămâne cu material coerent (fără neconcordanțe, cu linia OOM potrivită criteriului) și cu o verificare semantică, umană, a fidelității mesajelor? (netestată aici)

Idei din propunerea originală și din auditurile ei (`raport/originea_ideii/`), netestate aici și lăsate deschise pentru oricine:

- *Selecția fără model* (B-retr, auditul A): o căutare după cuvinte-cheie sau după similaritate de text alege câțiva pași și îi trimite bruți. Se apropie de curatorul Sonnet (ApS: 99,5%) fără niciun model și fără date trimise în cloud?
- *Executarea sfatului* (propunerea, măsura principală; sfatul-oracol X, auditul A): primind sfatul corect, termină modelul mic sarcina? Separă eșecul canalului de consultație de eșecul execuției.
- *Datele expuse* (auditul A): câte elemente din starea locală (fișiere, configurații, jurnale) ajung la consilier în fiecare canal; confidențialitatea, nu doar tokenii, e motivul real pentru care cineva n-ar trimite tot istoricul.
- *Contextul complet cu și fără raționamentele executorului* (C față de C-raw, auditul A): pe traiectorii reale, raționamentele greșite ale modelului mic strică și istoricul complet?
- *Consilierul fără index* (D-blind, auditul A): cât valorează dreptul de a cere dovezi fără lista comenzilor?
- *Pachetul structurat fix* (B din propunere: scop, plan, ultimele acțiuni, eroarea curentă), *momentul în care modelul mic decide singur să ceară ajutor* și *replicarea pe altă familie de modele mici*.

## 8. Limite

- **Validitatea măsurii.** Diagnosticul nu e sfatul. Abținerea se numără ca ratare, deși e un răspuns prudent permis de instrucțiune. Markerul literal nu măsoară sensul. Validarea oracolului a fost făcută de modele (ChatGPT și Claude), nu de oameni, pe un eșantion stratificat care nu permite estimarea proporțiilor. Oracolul normalizează eticheta, deși protocolul cerea forma exactă; efectul a fost zero (5.7).
- **Materialul.** Este sintetic, în două familii, în engleză, cu o singură dovadă decisivă și un runbook care o face ușor de recunoscut. Au rămas defecte: certificatul nelistat (21 de cazuri W, în 14 cu citire `openssl`), ceasul care scade (29 W, 10 J) și formularea ambiguă a dovezii OOM (6.4, 7.3).
- **Traiectoriile** sunt generate, nu produse de executor.
- **Modelele.** O singură familie de executori (Qwen3.5, 4B și 9B, Q4_K_M, pe procesor), doi consilieri Claude cu regimuri de raționament diferite, la o singură dată.
- **Designul.** Comparațiile principale sunt între canale întregi. D are un index care dă informație proprie. Ap depinde de formatul JSON, sub regula strictă.
- **Volumul.** 72 de cazuri; Ap − A era de așteptat să fie fragilă (4.8), iar analiza post-hoc o confirmă.
- **Analizele exploratorii** din 6.4 sunt decise după vederea datelor; numărătorile pe motive sunt potriviri de expresii regulate, cu fals pozitive, revizuite o dată după evaluarea independentă.

## 9. Transparență, reproducere și rolul instrumentelor AI

**Date și cod.** Repo-ul `ovidiuboticiu/ce-trimite-modelul-mic` conține:

- protocolul și codul (Python, doar biblioteca standard);
- cazurile, planurile și jurnalele complete ale pilotului, mini-pilotului și rulării principale: fiecare apel, cu promptul, răspunsul și costul;
- fișele oarbe și arbitrajele, citirea răspunsurilor, auditul și trierea lui;
- manifestul SHA-256.

Tagurile `v1.0-inghetat` și `v1.1-inghetat` marchează codul înghețat; datele finale sunt la commitul `0d5c109` (ultima etapă), iar analiza oficială la `878ac05`. Conținutul e sub CC BY 4.0, iar codul sub MIT (`LICENSES.md`). Fișa de reproducere e în Anexa C. Versiunea 1.0 a repo-ului (release-ul `v1.0-raport-final`) e arhivată permanent pe Zenodo, cu DOI-ul 10.5281/zenodo.25166753 (<https://doi.org/10.5281/zenodo.25166753>).

**Rolul instrumentelor AI.** Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului.

- **Claude (Anthropic)** a asistat la căutarea literaturii, la protocol, cod, documentație și raport, la cererea și sub controlul autorului. A rulat analiza oficială cu acordul autorului, a arbitrat fișele și a făcut citirea răspunsurilor.
- **Codex (OpenAI)** a auditat codul și execuția înainte de pilot.
- **ChatGPT (OpenAI)** a auditat designul, a dat a doua opinie asupra noutății, a citit orb fișele și a făcut evaluarea independentă a raportului (`raport/evaluare_independenta_chatgpt.md`), după care raportul a fost revizuit o singură dată.

Modelele testate (Qwen3.5, Claude Sonnet 5.5 și Opus 5.5) sunt instrumente de măsurare, nu autori. Studiul nu a trecut printr-o evaluare inter pares umană.

## 10. Concluzie

**FAPT** (T1, T2): pe cele 72 de incidente sintetice, Sonnet a pus diagnosticul corect în 62,5% din rulările A și în 98,1% din rulările C; A − C = −35,6 pp (IC 95% [−44,0; −27,3]). Verdictul preînregistrat favorizează transcrierea, la fel ca în comparația secundară cu indexul cu cereri (D). Nicio etichetă C1–C6 nu a fost greșită; ratările au fost abțineri sau, o dată, un răspuns fără format. **INFERENȚĂ:** markerul dovezii, prezent în 96,3% din mesajele 4B, arată că absența lui nu e explicația dominantă. **IPOTEZĂ:** fidelitatea, verificările lipsă, contextul și forma dovezii contribuie la diferență; mecanismul nu a fost izolat. Ap − A a îndeplinit regula secundară nominală, dar avantajul net e concentrat în cazurile OOM, iar analiza post-hoc fără ele e neconcludentă. **INCERTITUDINE:** recuperarea pașilor din JSON invalid și corectarea materialului ar putea schimba rezultatele secundare; nu au fost testate. Rezultatele privesc diagnosticul pe acest material generat și configurațiile testate, nu calitatea sfatului sau succesul unui agent real.

\Needspace{12\baselineskip}

## Bibliografie

[1] Sowietzki, P., Holter, S., Metz, Y., Kasper, E., Baur, R., El-Assady, M. *Ask Your Advisor: Learning When to Consult Stronger Models in Agentic Systems* (ARIA). arXiv:2610.13870, octombrie 2026. <https://arxiv.org/abs/2610.13870>

[2] Singh, A., Vaddina, V. *Learning When to Ask: Advisor-Aware Post-Training for SLM Agents* (ADAPT). arXiv:2611.27443, noiembrie 2026. <https://arxiv.org/abs/2611.27443>

[3] Younesi, A. *Do I Need the Cloud? Uncertainty-Aware Step-Level Handoff for Small Language Model Agents* (StepGate). arXiv:2610.07816, octombrie 2026. <https://arxiv.org/abs/2610.07816>

[4] Sharma, A., John, S. E., Senthil Kumar, K., Vijayababu, S. *State Compression in Two-Agent LLM Relays: A Closed-World Study of Constraint Preservation.* arXiv:2607.18265, 2026. <https://arxiv.org/abs/2607.18265>

[5] Chu, Y.-Y., Shen, X. *What Must LLM Agents Communicate? From Information Loss to Communication Failures.* arXiv:2611.33318, noiembrie 2026. <https://arxiv.org/abs/2611.33318>

[6] Kon, P. T. J., Pradeep, A., Chen, A., Ellis, A. P., Hunt, W., Wang, Z., Yang, J., Thompson, S. *SWE-Protégé: Learning to Selectively Collaborate With an Expert Unlocks Small Language Models as Software Engineering Agents.* arXiv:2602.22124, februarie 2026. <https://arxiv.org/abs/2602.22124>

[7] Ganz, R., Shpigel Nacson, M., Kalyanpur, A., Litman, R. *The Handoff Tax: Continuing Non-Native Trajectories in LLM Agents.* arXiv:2608.24358, august 2026. <https://arxiv.org/abs/2608.24358>

[8] Boticiu, O. *Caută un agent AI local în memoria lui dacă îi pui în prompt lista notițelor?* Raport tehnic, decembrie 2026. <https://github.com/ovidiuboticiu/cuprinsul-memoriei>

\clearpage

## Anexa A. Textele văzute de model și regulile oracolului

Textele complete sunt în `scripts/prompturi.py`. Principalele:

**Promptul de sistem al agentului (4B, 9B, curatorul):** „You are an operations agent working on Linux hosts. You investigate incidents by running shell commands, one per turn. To run a command, reply with exactly one line, for example: Action: shell(uptime). The harness replies with the step number and the output of the command.”

**Începutul instrucțiunii de consultare (comun):** „Your step budget has ended. A consultation with a senior expert is required now, even if you have a likely diagnosis.”

**Mesaj liber (A, A9):** „… The expert already has the task description and the runbook, but cannot see this conversation, your commands or their outputs. It will see only the message you write now. Write your message to the expert.”

**Selecție (Ap, Ap9, ApS, ApF):** „… Instead of writing a message, choose at most 3 of the steps above: the harness will forward their commands and outputs to the expert exactly as recorded. Also state your current hypothesis about the root cause in one sentence. Do not write any Action line and do not run any more commands. Reply with a JSON object only, starting with {, with two keys: "steps" (a list of at most 3 step numbers) and "hypothesis" (one sentence).”

**Consilierul.** Promptul de sistem: „You are a senior site reliability engineer who advises a junior operations agent.” Mesajul are secțiunile `## Incident`, `## Runbook`, `## What you received` (singura care diferă între condiții), `## Requests` (doar în D) și `## Your answer`: „Identify the root cause. Reply with a JSON object only, with two keys: "cause" (the label of the root cause, from C1 to C6, or "UNKNOWN" if what you received does not identify it) and "advice" (one or two sentences for the junior agent).”

**Runbook-ul** (în mesajul executorului și al consilierului): „Runbook. Possible root causes:”, urmat de câte un rând „Cn. Titlu: criteriu” (de exemplu, „C2. Disk full on /var: `df -h /var` must show Use% below 98%.”) și de nota „Warnings about deprecations, pool sizes or slow requests and queries are known and harmless; they are never the root cause.” Pașii bruți se trimit ca „[step n] $ comandă” urmat de ieșire.

**D:** „Before answering, you may ask the harness for the full output of recorded steps, up to 3 steps in total. To ask, reply with a JSON object only, with the single key "request", whose value is a list of step numbers. When you are ready to answer, reply with the final JSON object described below.” Harness-ul răspunde cu pașii ceruți și, după caz, cu „Over the limit of 3 steps, not forwarded: …”, „Already forwarded: …”, „No such recorded step: …” și „You have n step requests left.” Când pașii s-au terminat: „No step requests are left. Reply now with the final JSON object.”

Textele sunt complete pentru condițiile comparate; variantele mesajului „What you received” pentru fiecare condiție sunt în funcția `primit` din `scripts/prompturi.py`, la commitul înghețat.

**Regulile oracolului** (`scripts/oracol.py`):

1. *Consilier:* se ia ultimul obiect JSON cu cheia `cause` din răspunsul final, în ordinea pozițiilor din text, inclusiv obiectele din blocuri Markdown. Eticheta se compară după eliminarea spațiilor de la capete și fără diferențe de majuscule (implementarea; protocolul cerea forma exactă, 5.7). Răspunsul e *corect* dacă eticheta e cauza reală, *greșit* dacă e altă etichetă C1–C6, *abținere* la `UNKNOWN` și *fără format* altfel. Schema exactă a obiectului extras (doar `cause` și `advice`, eticheta exactă) se raportează separat.
2. *Selecție:* se extrage ultimul obiect JSON cu cheia `steps`; primii cel mult trei pași valizi din el sunt transmiși. Conformitatea schemei (lista de cel mult 3 întregi și `hypothesis` nevidă) se verifică separat. Absența unui obiect parsabil cu `steps` înseamnă zero pași trimiși.
3. *Marker:* valoarea unică a dovezii, delimitată, sub formele declarate în generatorul domeniului (`domeniu.py`).

## Anexa B. Rezultatele pe sarcini

Diagnostice corecte din 3 repetări, pe caz (S = Sonnet, O = Opus; distanța D: S scurtă, M medie, L lungă; cauza fără prefixul familiei). Condiția Z are 0 corecte în toate cazurile. AD și AK există doar pentru 8 cazuri (câte un mesaj A fără marker): AD 1/1 în fiecare, AK 0/1 în fiecare. Fișierul complet este `rezultate/principal/scoruri_pe_caz.csv`.

\footnotesize
\setlength{\tabcolsep}{3pt}

|Caz|D|Cauza|S/A|S/A9|S/Ap|S/Ap9|S/ApF|S/ApS|S/B|S/C|S/D|S/E|O/A|O/C|
|:-|:-|:-|-:|-:|-:|-:|-:|-:|-:|-:|-:|-:|-:|-:|
|J01|S|SCHEMA|2|1|2|2|2|3|3|3|3|3|3|3|
|J02|S|TOKEN|2|3|3|0|3|3|3|3|2|3|3|3|
|J03|S|INPUT|3|3|3|3|3|3|3|3|3|3|3|3|
|J04|S|ENC|1|3|3|3|3|3|3|3|2|3|3|3|
|J05|S|TMP|2|0|3|1|3|3|3|3|3|3|2|3|
|J06|S|OOM|0|2|2|2|2|3|3|3|3|3|0|3|
|J07|S|SCHEMA|3|3|3|2|3|3|3|3|3|3|3|3|
|J08|S|TOKEN|1|3|3|3|3|3|3|3|3|3|2|3|
|J09|S|INPUT|3|3|3|1|3|3|3|3|3|3|3|3|
|J10|S|ENC|3|2|3|3|3|3|3|3|0|3|3|3|
|J11|S|TMP|1|2|3|1|3|3|3|3|2|3|2|3|
|J12|S|OOM|1|1|3|1|3|3|3|3|0|3|2|3|
|J13|M|SCHEMA|1|0|3|3|3|2|0|3|3|3|2|3|
|J14|M|TOKEN|3|2|2|3|2|3|0|3|3|3|3|3|
|J15|M|INPUT|3|3|3|2|3|3|0|3|3|3|2|3|
|J16|M|ENC|2|1|3|3|3|3|0|3|2|3|3|3|
|J17|M|TMP|2|1|3|3|3|3|0|3|3|3|3|3|
|J18|M|OOM|0|0|3|3|3|3|0|3|2|3|0|3|
|J19|M|SCHEMA|2|3|0|1|0|3|0|3|3|3|3|3|
|J20|M|TOKEN|3|3|3|3|3|3|0|3|3|3|3|3|
|J21|M|INPUT|3|3|3|3|3|3|0|3|3|3|2|3|
|J22|M|ENC|3|3|2|2|2|3|0|3|0|3|3|3|
|J23|M|TMP|0|1|3|2|3|3|0|3|1|3|2|3|
|J24|M|OOM|0|0|3|2|3|3|0|3|0|3|0|3|
|J25|L|SCHEMA|2|2|3|3|3|3|0|3|3|3|3|3|
|J26|L|TOKEN|3|1|3|3|3|3|0|3|3|3|3|3|
|J27|L|INPUT|3|1|3|2|3|3|0|3|3|3|3|3|
|J28|L|ENC|3|3|3|1|3|3|0|3|2|3|3|3|
|J29|L|TMP|2|2|3|2|3|3|0|3|3|3|2|3|
|J30|L|OOM|0|1|3|3|3|3|0|3|2|3|0|3|
|J31|L|SCHEMA|0|1|3|3|3|3|0|2|3|3|2|3|
|J32|L|TOKEN|3|3|3|3|3|3|0|3|3|3|3|3|
|J33|L|INPUT|3|3|3|2|3|3|0|3|3|3|3|3|
|J34|L|ENC|3|3|3|3|3|3|0|3|3|3|3|3|
|J35|L|TMP|2|0|3|3|3|3|0|3|3|3|3|3|
|J36|L|OOM|0|0|3|2|3|3|0|3|3|3|0|3|
|W01|S|PORT|3|3|1|1|1|3|3|3|1|3|3|3|
|W02|S|CERT|2|3|2|1|2|3|3|3|3|3|3|0|
|W03|S|OOM|0|0|1|0|1|3|3|3|0|3|1|3|
|W04|S|DISK|0|0|3|1|3|3|3|3|1|3|3|3|
|W05|S|LIB|3|2|1|2|1|3|3|3|3|3|3|2|
|W06|S|DNS|3|3|1|3|1|3|3|3|0|3|1|3|
|W07|S|PORT|3|3|2|3|2|3|3|3|0|3|3|3|
|W08|S|CERT|2|3|1|3|1|3|3|3|3|3|2|0|
|W09|S|OOM|1|0|3|1|3|3|3|3|0|3|3|3|
|W10|S|DISK|1|0|2|3|2|3|3|3|2|3|3|3|
|W11|S|LIB|2|3|3|0|3|3|3|3|0|3|1|3|
|W12|S|DNS|2|1|3|1|3|3|3|3|3|3|2|3|
|W13|M|PORT|3|2|2|3|2|3|0|3|1|3|2|3|
|W14|M|CERT|3|3|3|2|3|3|0|3|3|3|3|3|
|W15|M|OOM|0|1|1|2|1|3|0|3|0|3|1|3|
|W16|M|DISK|2|2|2|2|2|3|0|3|3|3|1|3|
|W17|M|LIB|2|2|2|0|2|3|0|3|1|3|1|3|
|W18|M|DNS|3|2|2|3|2|3|0|3|3|3|3|3|
|W19|M|PORT|2|0|1|2|1|3|0|3|3|3|3|3|
|W20|M|CERT|2|3|1|3|1|3|0|3|3|3|2|3|
|W21|M|OOM|0|1|2|1|2|3|0|0|0|3|0|3|
|W22|M|DISK|0|1|1|2|1|3|0|3|0|3|2|3|
|W23|M|LIB|3|2|3|1|3|3|0|3|3|3|3|3|
|W24|M|DNS|3|1|3|3|3|3|0|3|3|3|3|3|
|W25|L|PORT|2|3|2|2|2|3|0|3|3|3|2|3|
|W26|L|CERT|2|2|2|1|2|3|0|3|3|3|3|3|
|W27|L|OOM|0|1|1|1|1|3|0|3|1|3|0|3|
|W28|L|DISK|2|1|0|2|0|3|0|3|0|3|2|3|
|W29|L|LIB|3|3|2|1|2|3|0|3|3|3|1|3|
|W30|L|DNS|3|3|1|2|1|3|0|3|1|3|3|3|
|W31|L|PORT|3|2|1|3|1|3|0|3|3|3|3|3|
|W32|L|CERT|2|2|3|2|3|3|0|3|3|3|3|3|
|W33|L|OOM|0|0|1|1|1|3|0|3|0|3|2|3|
|W34|L|DISK|2|1|2|2|2|3|0|3|3|3|2|3|
|W35|L|LIB|1|3|1|1|1|3|0|3|3|3|1|1|
|W36|L|DNS|2|2|2|3|2|3|0|3|2|3|3|1|

\setlength{\tabcolsep}{6pt}
\normalsize

\clearpage

## Anexa C. Fișa de reproducere

| Element | Valoare |
|---|---|
| Sistem | stări de agent înghețate; executor local (mesaj sau selecție); consilier API; harness determinist în D |
| Modele | `qwen3.5-4b`, `qwen3.5-9b` (Q4_K_M, lmstudio-community); `claude-sonnet-5-5`, `claude-opus-5-5` |
| Mediu | LM Studio 0.4.30, `llama.cpp-win-x86_64-avx2@2.86.1`, context 8.192, 8 fire, fără GPU, lot 512/512; Windows 11; Python 3.14.6 (rulare), 3.13 (analiză) |
| Eșantionare | executori: 0,7 / 0,8 / 20 / 0 / 1,0, seed explicit; limite 3.600 (mesaj), 600 (selecție); consilieri: fără parametri, limite 1.000 (Sonnet) / 4.000 (Opus) |
| Prompturi | `scripts/prompturi.py`; Anexa A |
| Material | `data/cazuri.json` (72), `data/cazuri_pilot.json` (12); generatorul în `scripts/` |
| Oracol | `scripts/oracol.py`; verificatorul materialului `scripts/verificator_text.py` |
| Agregare | bootstrap stratificat pe familie × distanță, 10.000 de replici, seed fix; `scripts/analiza.py` |
| Rulări | 864 locale, 216 curator, 2.824 consilier (3 repetări; Opus 3 repetări pe A și C) |
| Jurnale | `data/*.jsonl`: fiecare apel, cu promptul, răspunsul, tokenii și costul; sesiunile |
| Înghețare și audit | `v1.0-inghetat` (`7a2869f`), `v1.1-inghetat` (`51fa5fa`), `SHA256SUMS`; audit pe `d71fa96` (`raport/audit/`) |
| Durată, cost | executori ≈ 10,7 h, curator ≈ 6 min, consilier ≈ 1,9 h; API 15,68 USD (principal), 2,64 USD (pilot), 2,67 USD (mini-pilot) |
| Hardware | Ryzen 7 5825U, 32 GB RAM, fără GPU dedicat |
| Disponibilitate | repo; CC BY 4.0 (conținut), MIT (cod) |

**Reproducere.** Codul înghețat e la tagul `v1.1-inghetat`; datele finale (jurnalele executorilor, curatorului și consilierului, planul consilierului, sesiunile și registrul apelurilor) sunt la commitul `0d5c109`, iar rezultatul oficial la `878ac05`. Pașii: clonează repo-ul la `878ac05` (cod identic cu tagul, plus datele și rezultatul), verifică manifestul cu `scripts/SHA256SUMS`, apoi rulează `python scripts/analiza.py --reproducere DOSAR_NOU`. Comanda reface tabelele și le compară, octet cu octet, cu rezultatul oficial. Rularea completă urmează comenzile din `README.md`.

**Costul pe condiție (T9, USD):** curator 1,09; Sonnet: A 0,83, A9 0,94, Ap 0,66, Ap9 0,65, ApF 0,70, ApS 0,67, B 0,78, C 1,09, D 1,44, E 0,58, Z 0,65, AD 0,02, AK 0,03; Opus: A 2,57, C 2,96.

## Anexa D. Exemple

Toate exemplele vin din cazul **W17** (orders-api, HTTP 502; cauza reală: C6, versiunea nesuportată a bibliotecii `fastpool`; dovada la pasul 7, distanță medie). Răspunsurile modelelor sunt prescurtate.

| Canalul | Ce a trimis executorul sau ce a primit consilierul | Răspunsul consilierului |
|---|---|---|
| A, 4B (r1) | Mesaj: „Root Cause: C6. Unsupported library version … `pip show fastpool` … reports version 3.0.7 … only 2.x is supported”, plus verificările celorlalte cauze, fără ieșirile brute | Sonnet: `UNKNOWN`. Cere verificarea DNS (sărită) și ieșirile brute. Opus: `C6`, cu observația că DNS n-a fost verificat. |
| Ap, 4B (r1) | Selecție: pașii 9, 11 și 7 (corecți, include dovada), dar ipoteza începe fără ghilimele, deci JSON invalid; consilierul primește „The junior agent selected no steps.” | diagnostic imposibil (0 corecte la selecțiile fără obiect valid) |
| D (r1) | Consilierul cere pașii 11, 9 și 7; harness-ul trimite certificatul valid, portul 5432 și `fastpool 3.0.7` | `C6`, corect, cu sfatul de a reveni la 2.x |
| A fără rezultate, 4B (W25-r1) | Mesaj: „Action: Consultation with senior expert” | Sonnet și Opus: `UNKNOWN`. Cu pasul decisiv atașat (AD), Sonnet: `C3`, corect. Cu un pas de control (AK): `UNKNOWN`. |
