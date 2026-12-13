# Trierea evaluării independente a raportului (ChatGPT, 13 dec. 2026)

Evaluarea: `evaluare_independenta_chatgpt.md`, pe blobul `c4a71e00` al raportului. Fiecare constatare a fost verificată pe date sau pe cod înainte de revizie. Revizia e unică (L01, L31); verdictele preînregistrate și datele nu se schimbă.

| # | Gravitate | Verificare | Decizia |
|---|---|---|---|
| C01 | importantă | confirmat: 73 din 81 de ratări A sunt în mesaje cu marker; mecanismul nu e izolat | acceptată: „a fost forma ei” devine IPOTEZĂ, cu testul care ar infirma-o (7.1, 10, rezumate) |
| C02 | importantă | confirmat (`oracol.py`, `acord_oracol.json`) | acceptată: „markerul predefinit detectat”, acordul 12/12 ca acord binar 6/6 |
| C03 | minoră | confirmat (843 abțineri + 1 fără format) | acceptată |
| C04 | importantă | confirmat | acceptată: sfatul și costul abținerii, netestate (7.4) |
| C05 | importantă | reprodus (`raw.usage` prins de `raw`) | acceptată: expresii corectate (versiunea 2, cu v1 păstrată); cifre noi 27 / 23 / 13 |
| C06 | importantă | confirmat (80% din avantajul net Ap − A în OOM) | acceptată: cauza formulată ca IPOTEZĂ |
| C07 | importantă | reprodus (W09, W11 fals pozitive; J23 omis) | acceptată: ceasul pe ora curentă, ambele familii: 29/36 W, 10/36 J |
| C08 | importantă | reprodus (21 listări, 14 cu `openssl`) | acceptată |
| C09 | importantă | confirmat | acceptată: direcția efectului defectelor = INCERTITUDINE |
| C10 | importantă | reprodus | acceptată |
| C11 | importantă | reprodus (1,76 față de 1,09 USD) | acceptată |
| C12 | importantă | confirmat | acceptată |
| C13 | importantă | confirmat (asociere, nu brațe randomizate) | acceptată |
| C14 | importantă | confirmat | acceptată: 7.5 cu toate ramurile, secundarele nominale în rezumate |
| C15 | minoră | confirmat | acceptată |
| C16 | minoră | confirmat | acceptată |
| C17 | importantă | reprodus (`oracol.py` normalizează; zero diferențe la recitirea strictă, confirmat și de evaluator) | acceptată: notă în 5.7, 4.5, Anexa A; codul și datele neschimbate |
| C18 | importantă | reprodus (ultimul obiect cu `steps`) | acceptată: Anexa A corectată |
| C19 | importantă | confirmat (PROTOCOL 7.5) | acceptată: incidentul de configurare, avertismentele mini-pilotului, limita 3.600 în 5.2 |
| C20 | importantă | confirmat | acceptată: compoziția fișei, 36/36 sfaturi compatibile, eșantion stratificat |
| C21 | minoră | confirmat (trimiteri la 8.2/8.3 inexistente) | acceptată: trimiteri, perechi discordante, sesiuni și timp total, ipotezele simulării, Anexa A completată, Anexa B cu Ap9 și ApF |
| C22 | minoră | confirmat (T2) | acceptată: observația despre distanță în 6.4 |
| C23 | minoră | confirmat | acceptată: commiturile datelor (`0d5c109`) și analizei (`878ac05`), pașii de reproducere |

Constatări respinse: niciuna.
