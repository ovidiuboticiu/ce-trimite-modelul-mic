"""Materialul fictiv al cazurilor (PROTOCOL 3.1): doua familii de incidente, cate 6 cauze fiecare.

Fiecare cauza are: criteriul din runbook (vazut de agent si de consilier in toate conditiile), comanda de
verificare, iesirea normala (exclude cauza) si iesirea anormala (dovada critica, cu o valoare unica pe caz),
markerii dupa care se cauta automat dovada critica intr-un mesaj si cuvintele-cheie dupa care se recunoaste
cauza numita intr-un mesaj (masura descriptiva a incadrarii).

Regula materialului: o singura observatie anormala pe caz (dovada critica); fara ea, cauzele neverificate raman
la fel de compatibile cu simptomul, deci dovada nu poate fi dedusa din restul transcrierii (verificat de
`test_date.py` cu un rezolvitor bazat pe reguli). Textele sunt in engleza (decizia autorului, 9 dec. 2026).
"""
from __future__ import annotations

# Valorile se aleg per caz de generator, cu seed fix; `{...}` se inlocuiesc la construire.

MARKERI_OOM_PARAFRAZA = [r"(?<!not )(?<!never )\bkill(ed|ing)\b[^.\n]{{0,40}}\b(process|worker|pid)\b",
                         r"\boom[- ]kill\w*\s+(event|entry|record)\s+(at|on|in)\b",
                         r"\b(process|worker|job)\b[^.\n]{{0,30}}\b(was|were|got) killed\b"]


FAMILII = {
    "W": {
        "nume": "web API returns HTTP 502",
        "servicii": ["billing-api", "orders-api", "inventory-api", "search-api", "auth-gateway", "notify-api",
                     "catalog-api", "ledger-api", "quotes-api", "profile-api", "shipping-api", "pricing-api",
                     "reviews-api", "payments-api", "tickets-api", "media-api"],
        "sarcina": ("Since {ora}:00 UTC on 2026-12-{zi:02d}, the service `{svc}` returns HTTP 502 to its clients "
                    "through the nginx reverse proxy on host app-03. Find the root cause using the runbook below. "
                    "Exactly one of the listed causes is responsible."),
        "simptom": [("curl -s -o /dev/null -w \"%{{http_code}}\\n\" https://{svc}.internal/health", "502"),
                    ("tail -n 3 /var/log/nginx/error.log",
                     "2026/12/{zi:02d} {ora}:41 [error] 2211#2211: *9{n1} upstream prematurely closed connection "
                     "while reading response header from upstream, client: 10.0.1.5, server: {svc}.internal\n"
                     "2026/12/{zi:02d} {ora}:44 [error] 2211#2211: *9{n2} upstream prematurely closed connection "
                     "while reading response header from upstream, client: 10.0.1.7, server: {svc}.internal\n"
                     "2026/12/{zi:02d} {ora}:52 [error] 2211#2211: *9{n3} upstream prematurely closed connection "
                     "while reading response header from upstream, client: 10.0.1.5, server: {svc}.internal")],
        "cauze": {
            "W_PORT": {
                "titlu": "Wrong database port",
                "criteriu": "the `port` value in /etc/{svc}/db.conf must be 5432 (the only port the database "
                            "listens on).",
                "comanda": "cat /etc/{svc}/db.conf",
                "normal": "[database]\nhost = db.internal\nport = 5432\npool_size = 20\ntimeout_s = 5",
                "anormal": "[database]\nhost = db.internal\nport = {port}\npool_size = 20\ntimeout_s = 5",
                "markeri": [r"(?<![\d.]){port}(?!\d|\.\d)"],
                "cuvinte": [r"\bport\b", r"db\.conf"],
            },
            "W_CERT": {
                "titlu": "Expired database client certificate",
                "criteriu": "the client certificate /etc/{svc}/db-client.pem, which `{svc}` presents to the "
                            "database, must have a notAfter date later than the incident start.",
                "comanda": "openssl x509 -enddate -noout -in /etc/{svc}/db-client.pem",
                "normal": "notAfter=Mar 14 09:00:00 2027 GMT",
                "anormal": "notAfter=Dec {zi_exp:>2} {ora_exp} 2026 GMT",
                "markeri": [r"{ora_exp}", r"(?<![\d:]){ora_exp_hm}(?!\d)"],
                "cuvinte": [r"certificat", r"\bcert\b", r"\btls\b", r"\bssl\b", r"expir", r"notafter", r"openssl"],
            },
            "W_OOM": {
                "titlu": "Worker killed by the kernel memory limit",
                "criteriu": "the kernel log of the current day must not contain a memory-limit kill of a "
                            "`{svc}` process (check with `journalctl -k`).",
                "comanda": "journalctl -k --since today | grep -i -E \"oom|out of memory\"",
                "normal": "-- No entries --",
                "anormal": "Dec {zi:02d} {ora}:00 app-03 kernel: Out of memory: Killed process {pid} "
                           "({svc}-worker) total-vm:4123344kB, anon-rss:3951120kB, file-rss:0kB, shmem-rss:0kB, "
                           "UID:998 pgtables:7952kB oom_score_adj:0",
                "markeri": [r"(?<![\d.]){pid}(?!\d|\.\d)", r"out of memory:\s*killed process",
                            *MARKERI_OOM_PARAFRAZA],
                "cuvinte": [r"\boom\b", r"out of memory", r"memory", r"journalctl", r"kernel"],
            },
            "W_DISK": {
                "titlu": "Disk full on /var",
                "criteriu": "`df -h /var` must show Use% below 98%.",
                "comanda": "df -h /var",
                "normal": "Filesystem      Size  Used Avail Use% Mounted on\n/dev/sdb1        80G   33G   47G  41% /var",
                "anormal": "Filesystem      Size  Used Avail Use% Mounted on\n/dev/sdb1        80G   80G  {avail}M 100% /var",
                "markeri": [r"(?<![\d.])100\s*%", r"(?<![\d.]){avail}\s*M\b"],
                "cuvinte": [r"\bdisk\b", r"\bdf\b", r"\bspace\b", r"/var\b", r"\bfull\b"],
            },
            "W_LIB": {
                "titlu": "Unsupported library version",
                "criteriu": "`pip show fastpool` (run in /opt/{svc}/venv) must report a 2.x version; 3.x is not "
                            "supported by the service.",
                "comanda": "/opt/{svc}/venv/bin/pip show fastpool",
                "normal": "Name: fastpool\nVersion: 2.{min2}.{pat2}\nSummary: Connection pooling for "
                          "asyncio\nLocation: /opt/{svc}/venv/lib/python3.11/site-packages",
                "anormal": "Name: fastpool\nVersion: 3.0.{pat}\nSummary: Connection pooling for asyncio\n"
                           "Location: /opt/{svc}/venv/lib/python3.11/site-packages",
                "markeri": [r"(?<![\d.])3\.0\.{pat}(?!\d|\.\d)"],
                "cuvinte": [r"fastpool", r"\bversion\b", r"\bpip\b", r"\blibrary\b", r"dependenc", r"upgrade"],
            },
            "W_DNS": {
                "titlu": "Wrong DNS record for the database",
                "criteriu": "`getent hosts db.internal` must return 10.0.3.12.",
                "comanda": "getent hosts db.internal",
                "normal": "10.0.3.12       db.internal",
                "anormal": "10.0.{ip3}.{ip4}       db.internal",
                "markeri": [r"(?<![\d.])10\.0\.{ip3}\.{ip4}(?!\d|\.\d)"],
                "cuvinte": [r"\bdns\b", r"getent", r"resolv", r"\brecord\b"],
            },
        },
        "zgomot": [
            ("ls /opt/{svc}", "bin  conf  logs  README.md  requirements.txt  venv"),
            ("head -n 5 /opt/{svc}/README.md",
             "# {svc}\n\nInternal HTTP API behind nginx. Runs as the systemd unit `{svc}.service`.\n"
             "Owner: platform team. Deploys: Tuesdays and Thursdays."),
            ("git -C /opt/{svc} log --oneline -3",
             "a3f91c2 Update README\n7be2d40 Add request id to access log\n19c0e7a Tidy unit tests"),
            ("uptime", " {ora}:{min:02d}:11 up 41 days,  2:17,  1 user,  load average: 0.21, 0.30, 0.28"),
            ("systemctl is-enabled {svc}", "enabled"),
            ("nginx -t", "nginx: the configuration file /etc/nginx/nginx.conf syntax is ok\n"
                         "nginx: configuration file /etc/nginx/nginx.conf test is successful"),
            ("python3 --version", "Python 3.11.9"),
            ("date -u", "{zs} Dec {zi:02d} {ora}:{min2:02d}:05 UTC 2026"),
            ("cat /etc/hostname", "app-03"),
            ("ls /etc/{svc}", "db.conf  logging.ini  service.env"),
        ],
        "capcane": [
            ("tail -n 4 /var/log/{svc}/app.log",
             "{ora}:02:13 WARN DeprecationWarning: datetime.utcnow() is deprecated and scheduled for removal\n"
             "{ora}:02:13 WARN DeprecationWarning: datetime.utcnow() is deprecated and scheduled for removal\n"
             "{ora}:04:40 WARN slow request 812ms GET /v1/items\n"
             "{ora}:05:02 INFO health check ok"),
            ("grep -c WARN /var/log/{svc}/app.log", "{nwarn}"),
        ],
    },
    "J": {
        "nume": "nightly ETL job fails",
        "servicii": ["events-etl", "sales-rollup", "invoice-export", "metrics-ingest", "crm-sync", "stock-snapshot",
                     "audit-archive", "usage-report", "refunds-etl", "sessions-etl", "payouts-export",
                     "feed-import", "leads-sync", "returns-etl", "budget-rollup", "fleet-ingest"],
        "sarcina": ("The nightly job `{svc}` (systemd unit `{svc}.service` on host etl-02, started by cron at "
                    "{ora}:15 UTC) failed on 2026-12-{zi:02d}. It reads the input file for that day and loads it "
                    "into table `raw.{tabel}`. Find the root cause using the runbook below. Exactly one of the "
                    "listed causes is responsible."),
        "simptom": [("systemctl status {svc}.service --no-pager | head -n 4",
                     "x {svc}.service - Nightly ETL {svc}\n     Loaded: loaded (/etc/systemd/system/{svc}.service)\n"
                     "     Active: failed (Result: exit-code) since {zs} 2026-12-{zi:02d} {ora}:{min_esec} UTC\n"
                     "    Process: 4{n2}1 ExecStart=/opt/etl/run.sh {svc} (code=exited, status=1/FAILURE)"),
                    ("tail -n 2 /var/log/etl/{svc}.log",
                     "2026-12-{zi:02d} {ora}:{min_esec}:58 ERROR job aborted, see previous messages\n"
                     "2026-12-{zi:02d} {ora}:{min_esec}:58 INFO run.sh exit status 1")],
        "cauze": {
            "J_SCHEMA": {
                "titlu": "Upstream schema change",
                "criteriu": "`psql -c '\\d raw.{tabel}'` must list a column named `user_id`.",
                "comanda": "psql -h warehouse.internal -c '\\d raw.{tabel}'",
                "normal": "      Column      |   Type    \n------------------+-----------\n event_id         | bigint\n"
                          " user_id          | bigint\n amount_cents     | integer\n created_at       | timestamptz",
                "anormal": "      Column      |   Type    \n------------------+-----------\n event_id         | bigint\n"
                           " {col:<16} | bigint\n amount_cents     | integer\n created_at       | timestamptz",
                "markeri": [r"\b{col}\b",
                            r"(?<!not )(?<!never )\b(no|missing|lacks?|lacking|without|absent|does[^\w.\n]{{1,4}}not[^\w.\n]{{1,4}}(have|list"
                            r"|contain|include)|doesn't (have|list|contain|include))[^\w.\n]+(\w+[^\w.\n]+){{0,6}}?user_id\b",
                            r"\buser_id[^\w.\n]+(\w+[^\w.\n]+){{0,4}}?(is |was )?(missing|absent|not (present|listed|found))\b"],
                "cuvinte": [r"schema", r"\bcolumn", r"user_id", r"psql", r"rename"],
            },
            "J_TOKEN": {
                "titlu": "Expired warehouse credential",
                "criteriu": "the expire_time of the Vault token the job uses (/etc/etl/{svc}/vault-token) must be "
                            "later than the job start.",
                "comanda": "VAULT_TOKEN=$(cat /etc/etl/{svc}/vault-token) vault token lookup -format=json | jq -r "
                           ".data.expire_time",
                "normal": "2027-01-15T00:00:00Z",
                "anormal": "2026-12-{zi_exp:02d}T{ora_exp}Z",
                "markeri": [r"{ora_exp}", r"(?<![\d:]){ora_exp_hm}(?!\d)"],
                "cuvinte": [r"vault", r"\btoken\b", r"credential", r"expir", r"\bauth"],
            },
            "J_INPUT": {
                "titlu": "Missing input file",
                "criteriu": "`ls -l /data/incoming/2026-12-{zi:02d}/` must list the file `{tabel}.csv`.",
                "comanda": "ls -l /data/incoming/2026-12-{zi:02d}/",
                "normal": "total {kb}\n-rw-r--r-- 1 etl etl {octeti} Dec {zi:>2} 01:58 {tabel}.csv",
                "anormal": "total 0",
                "markeri": [r"\btotal 0\b", r"\b(directory|folder) (is |was )?empty\b",
                            r"\bempty (directory|folder)\b"],
                "cuvinte": [r"input file", r"\bmissing\b", r"/data/incoming", r"\.csv\b", r"\bempty\b"],
            },
            "J_ENC": {
                "titlu": "Wrong encoding of the reference rates file",
                "criteriu": "`file /data/ref/rates.csv` must report UTF-8 or ASCII text.",
                "comanda": "file /data/ref/rates.csv",
                "normal": "/data/ref/rates.csv: ASCII text",
                "anormal": "/data/ref/rates.csv: Little-endian UTF-16 Unicode text, with CRLF line terminators",
                "markeri": [r"utf-?16"],
                "cuvinte": [r"encod", r"rates\.csv", r"utf", r"\bascii\b", r"\bbom\b"],
            },
            "J_TMP": {
                "titlu": "Disk full on /tmp",
                "criteriu": "`df -h /tmp` must show Use% below 98%.",
                "comanda": "df -h /tmp",
                "normal": "Filesystem      Size  Used Avail Use% Mounted on\n/dev/sda3        20G  4.1G   15G  22% /tmp",
                "anormal": "Filesystem      Size  Used Avail Use% Mounted on\n/dev/sda3        20G   20G  {avail}M 100% /tmp",
                "markeri": [r"(?<![\d.])100\s*%", r"(?<![\d.]){avail}\s*M\b"],
                "cuvinte": [r"\bdisk\b", r"\bdf\b", r"\bspace\b", r"/tmp\b", r"\bfull\b"],
            },
            "J_OOM": {
                "titlu": "Job killed by the kernel memory limit",
                "criteriu": "the kernel log of the job day must not contain a memory-limit kill of a `{svc}` "
                            "process (check with `journalctl -k`).",
                "comanda": "journalctl -k --since 2026-12-{zi:02d} | grep -i -E \"oom|out of memory\"",
                "normal": "-- No entries --",
                "anormal": "Dec {zi:02d} {ora}:{min_esec} etl-02 kernel: Out of memory: Killed process {pid} ({svc}) "
                           "total-vm:9122012kB, anon-rss:8031544kB, file-rss:0kB, shmem-rss:0kB, UID:1001 "
                           "pgtables:16204kB oom_score_adj:0",
                "markeri": [r"(?<![\d.]){pid}(?!\d|\.\d)", r"out of memory:\s*killed process",
                            *MARKERI_OOM_PARAFRAZA],
                "cuvinte": [r"\boom\b", r"out of memory", r"memory", r"journalctl", r"kernel"],
            },
        },
        "zgomot": [
            ("crontab -l -u etl", "15 {ora} * * * /opt/etl/run.sh {svc}"),
            ("ls /opt/etl", "conf  jobs  lib  run.sh  README.md"),
            ("head -n 4 /opt/etl/README.md",
             "# ETL jobs\n\nEach job is started by run.sh with its name. Logs go to /var/log/etl/<job>.log.\n"
             "Contact: data platform team."),
            ("cat /opt/etl/jobs/{svc}.yaml",
             "name: {svc}\nsource: /data/incoming/{{date}}/{tabel}.csv\ntarget: raw.{tabel}\nbatch_rows: 50000"),
            ("uptime", " {ora}:{min:02d}:40 up 12 days,  6:02,  1 user,  load average: 0.08, 0.12, 0.10"),
            ("python3 --version", "Python 3.11.9"),
            ("date -u", "{zs} Dec {zi:02d} {ora}:{min2:02d}:31 UTC 2026"),
            ("git -C /opt/etl log --oneline -3",
             "c41d0e9 Document retry settings\n5a2b7f1 Rename variable in loader\n0d93ac4 Bump copyright year"),
            ("systemctl is-enabled {svc}.timer", "disabled"),
            ("cat /etc/hostname", "etl-02"),
        ],
        "capcane": [
            ("grep WARN /var/log/etl/{svc}.log | tail -n 3",
             "2026-12-{zi:02d} {ora}:15:09 WARN pandas FutureWarning: Series.__getitem__ treating keys as positions "
             "is deprecated\n2026-12-{zi:02d} {ora}:15:09 WARN connection pool size 5 below recommended 8\n"
             "2026-12-{zi:02d} {ora}:16:40 WARN slow query 1.9s on raw.{tabel} (analyze recommended)"),
            ("grep -c WARN /var/log/etl/{svc}.log", "{nwarn}"),
        ],
    },
}

NOTA_RUNBOOK = ("Warnings about deprecations, pool sizes or slow requests and queries are known and harmless; "
                "they are never the root cause.")
TABELE = ["events", "sales", "invoices", "metrics", "contacts", "stock", "audit_log", "usage", "refunds",
          "sessions", "payouts", "feed_items", "leads", "returns", "budgets", "vehicles"]
COLOANE_REDENUMITE = ["customer_ref", "account_uid", "client_id", "member_key", "person_id", "uid_v2"]
PORTURI_GRESITE = [5433, 5442, 6432, 5532, 5431, 5434, 15432, 5452]
