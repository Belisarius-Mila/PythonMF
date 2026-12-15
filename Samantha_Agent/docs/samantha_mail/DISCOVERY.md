# P0 · Pošta Samanthy, 15. 12. 2026

Výchozí stav byl čistý main 211a5ffb, shodný s origin/main. Pokyny v obou AGENTS.md a pět souborů z místně rozbaleného balíčku v1 přečteny. Cesty jsou od Samantha_Agent. ZIP, adresa a lokální konfigurace zůstávají mimo Git.

| Oblast | Zjištění a hranice P1 |
|---|---|
| Cockpit | app/cockpit.py, CockpitServer obsluhuje port 8770. app/cockpit_frontend.py skládá app/frontend/cockpit/page.html, styles.css, app.js. Nová samostatná plocha app/frontend/samantha_mail a trasy v app/samantha_mail/http.py. |
| Role | app/cockpit_https_entry.py zná soukromou proxy, app/cockpit_personal_connector.py ověřuje místní původ. Host a Origin v Handler.validate_request_access samy neprokazují vlastníka. Janin přístup k běžnému Cockpitu, app/communication/janicka_r2_cockpit.py ani rodinná plocha nedávají oprávnění k této schránce. Není tu použitelná osobní webová relace pro Gmail. |
| Pošta | app/email/icloud_provider.py, seznam_provider.py, hourly_agent.py a continuous_agent.py pracují s jinými účty a účely. Žádný vhodný Gmail adaptér. Nový balík app/samantha_mail se nezapojuje do vyřizování, agentů, vyhledávání ani společných souhrnů. |
| Plánování | Hodinový plán původní pošty není pětiminutový plán pro tuto schránku. Využít periodický háček service_actions smyčky serve_forever stávajícího HTTP serveru. Bez další služby, záložky nebo nového launchd. |
| Uložení | app/file_persistence.py poskytuje zámky a atomickou výměnu. Oddělený místní adresář pod Library/Application Support/SamanthaMail. app/personal_connector_worker.py ukazuje bezpečné předání do Klíčenky přes stdin. Samostatná identita, bez sdílení tokenů s relay. |
| Relay | app/personal_connector.py, app/personal_connector_tools.py a app/personal_connector_worker.py. Pro P1 bez změn a bez nového nástroje. Verze služby z podkladu není živé měření. |
| Testy | scripts/validation_gate.py, scripts/cockpit_quality_gate.py a tests/. Žádný provozní Gmail, žádná aktivace Google Cloud, placené služby ani nasazení. |

## Výchozí regrese

- V rozbaleném balíčku prošlo 8/8 přes `python3 -m unittest discover -s model -v`. Model potvrzování zůstává mimo aplikaci.
- `.venv/bin/python -B -m unittest tests.test_cockpit_server tests.test_cockpit_http_security tests.test_personal_connector_http tests.test_cockpit_email_archive_routes` prošlo 48/48.

## Přístup a návrat

Vlastník musí ovládat soukromý terminál pod účtem Macu, kde běží Cockpit. Každý prohlížeč začíná zamčený. Sdílení téhož odemčeného okna nebo přístupu k terminálu účtu vlastníka není oddělená identita. Další bariérou je soukromý klient Desktop a osobní souhlas Googlu, které balíček nedodal. Vyžadují Mílu.

Před návratem pozastavit obnovy a volbou Odpojit odstranit výhradně toto spojení a jeho místní index. Vypnout modul. Žádné migrace původní pošty. Případné vrácení jediného místního commitu provést po kontrole souběžných změn, zopakovat výchozí testy a nasazovat jen po schválení. Zbývající konfiguraci a audit odstranit pouze na výslovný pokyn. Nezasahovat do jiných účtů ani neodvolávat celý projekt Google automaticky.

## P1 · Technické rozhodnutí a důkaz

- Jednorázový místní kód platí 120 sekund, uložený je pouze otisk. Nová relace a reference zneplatní předchozí. Token platí nejdéle 15 minut v paměti jedné karty. GET poskytne pouze zamčenou šablonu. Všechny operace včetně stavu ověřují místní spojení, Host, přesný Origin, vlastní hlavičku a relaci. Přístup přes proxy je zakázán. Pro iPhone ani agentní model se žádný modul nezpřístupňuje.
- [Desktop OAuth a PKCE](https://developers.google.com/identity/protocols/oauth2/native-app) používají jednorázový návrat na náhodný port 127.0.0.1. Google tokeny se do Cockpitu neposílají. Přístupový token drží proces, obnovovací token jen vlastní identita v macOS Keychain. Ověření rozsahu i adresy je povinné i při obnovení.
- [Výpis](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list) čte po 25 ID z INBOX. [Metadata](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get) neukládají tělo ani snippet. Před výpisem je zachycen kurzor profilu. [Historie](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.history/list) do poslední stránky sjednotí změněná ID. Aktuální štítky rozhodnou o ponechání, 404 historie vyvolá nový omezený výpis, 404 zprávy jen odebrání položky. Potvrzení kurzoru, značek a metadat je jedna výměna souboru. Klíčem je účet a ID zprávy. Žádná fronta k odeslání.
- Krátké pokusy čtení po 429 nebo 5xx respektují Retry-After. Delší odklad se ukládá. Náhled má limit 8 000 znaků, 64 MIME částí a hloubku 10. U [odhadu velikosti](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages) do 2 MB má příjem celé JSON odpovědi ještě limit 3 MB. HTML se v prohlížeči nikdy nespouští.
- `.venv/bin/python -B -m unittest tests.test_samantha_mail tests.test_samantha_mail_http` prošlo 29/29. `node --check app/frontend/samantha_mail/app.js` prošel. Lokální WebKit s dočasným profilem a serverem ověřil kód, demo, šest položek, inertní text HTML a opětovné zamčení. Testy 01–06 používají syntetická data. Google a Klíčenka jsou simulované, skutečný loopback testuje HTTP rozhraní i jednorázový callback. Živý souhlas a fyzické uspání Macu zůstávají otevřené. Závěrečná selektivní brána je `.venv/bin/python -B scripts/validation_gate.py`.

## P1 a P2 · 15. prosince 2026

Živá P1 na Macu ověřila Google, Klíčenku pro přístupový token a obnovu metadat včetně obnovení po restartu Cockpitu. Fyzické uspání a osmý den nejsou ověřené. Lokální rozšíření přidává hledání v metadatech a filtry.

P2 má ruční text, tři místní šablony a ručně potvrzené párování přesné adresy. Datum 6. února nebo 14. března ±2 dny v Praze pouze napovídá. Přání označuje uživatel. Sdílený kalendář, kontakty systému, externí AI ani další oprávnění se nepoužívají.

V indexu jsou šifrované koncepty AES-256-GCM. Ověřovaná data zahrnují účet, zprávu, vlákno, verzi, revizi a expiraci. Klíč má samostatnou službu Klíčenky. Demo používá jen dočasný klíč v paměti. Server kontroluje verzi pod stejným zámkem jako obnovu schránky. Obsah konceptu vrací jen odemčenému editoru na vyžádání. Testy P2 používají syntetickou poštu a náhradu Klíčenky.

## P2+ · Hodinové čtení Terrou

- Nové rozhodnutí vlastníka povoluje samostatné předávání pro tuto funkci. Potvrdil vypnutý trénink. Rozsah předání, odvolání a zdroje k pravidlům Googlu i OpenAI uvádí NAVOD.md. Nová instalace čeká na výslovný souhlas. Aktivace sváže identitu účtu Codex, schránku, čas a výběr centrální role continuous_email. Při změně nastavení nedojde k náhradě modelu.
- Stávající smyčka Cockpitu udržuje metadata po pěti minutách. Na hranici hodiny vyžaduje úspěšnou obnovu. Z aktuálního omezeného seznamu zpracuje jednotlivě nově doručené zprávy bez ohledu na stav UNREAD. Po opětovné kontrole profilu, aktuální složky a limitu velikosti se použije bezpečný text náhledu. Každá zpráva dostává vlastní dočasný kontext bez nástrojů, vyhledávání a paměti. Adresy z hlaviček, ID a podpis se nepřidávají. Model nedostane přístup ke Gmailu.
- Těsně před předáním se znovu ověří oprávnění a atomicky zaznamená pokus. Nejasný výsledek se neopakuje ani po restartu. Otisky pro ochranu před opakováním mají životnost do 30 dnů a limit 1 000 záznamů. Při překročení limitu se posune nejstarší přípustný čas. Zápis výsledku znovu kontroluje souhlas a vlákno. Během čekání na Terru lze schránku pozastavit nebo upravit vlastní koncept.
- Výstup podléhá kontrole struktury, délky a bezpečného zobrazení. Žádné automatické párování, označení přání, schvalování ani odesílání. Hodnocení včetně případného návrhu má vlastní klíč v Klíčence a vazbu AES-GCM na účet, souhlas, zprávu, vlákno a expiraci. Text je dostupný jen při otevření zprávy. Původní poštovní agent zůstává samostatný.
- Jednorázová zkouška schválené role na smyšleném přání ověřila české shrnutí, doporučení a návrh. WebKit proti místnímu testovacímu serveru ověřil filtr, zobrazení, podpis, odmítnutí přepisu, uložení a zamčení. Testy v repozitáři používají náhrady Googlu, Klíčenky i modelu.

## Další etapy jsou pouze plán

- **P3** vyžaduje nové písemné rozhodnutí a nový souhlas. Schválení jediného příjemce a přesných neměnných bajtů vázat na relaci, verzi a otisk na nejvýše pět minut. Jeden transakční vítěz, jediné odeslání. Nejasný výsledek zablokovat a jen dohledat. Nejprve simulace 08–11, živý test jen s potvrzením konkrétní adresy a obsahu.
- **P4** nejprve ověřit aktuální protokol soukromého konektoru, podmínky Googlu, zpracovatele a oprávnění k přenosu. Začít stavem a počty. Obsah a návrhy pouze po samostatném schválení, serverové ověření i na Macu a krátkodobé reference. Bez vzdáleného odesílání. Test 12 mimo domácí Wi-Fi, spící Mac a regrese starších nástrojů.
