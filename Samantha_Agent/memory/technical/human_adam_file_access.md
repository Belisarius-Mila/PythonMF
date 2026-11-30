# Human–Adam — souborová oprávnění a poradní režim

## Aktuální vydání — 2026-11-30

Bod 1 je nasazený190c3910. Účtenka cdd1a2a36163f81ad0615facc86f23f4
completed, push/deployment confirmed;734 PASS a smoke5/5. Relace po restartu
připojená. Živé file_access lokace a profile.sandbox_policy souhlasí;
servírované /human-adam/ je byteově přesně ze zdroje. Fyzická přejímka čeká.
Samostatné následné narovnání dokumentace nemění běžící kód.

Schválený plán: Human_Adam_analyza_a_navrh_opravneni_2026-11-30.txt v Downloads.
Vlastník: layer-human-adam-development. Tento dokument popisuje pouze bod 1.
Navazující lokální bod 2 mění projektové kopie a WIP podle
`human_adam_project_workspaces.md`; není zatím důkazem nového nasazení.

## Souborová práva

Centrální config/human_adam_file_access.json: čtení ~/Downloads a ~/Documents,
výstupy ~/Downloads. Konkrétní kořeny se po resolve ověří proti zdrojovému
repozitáři a citlivým adresářům. Neplatná konfigurace selže uzavřeně.
Žádné složky se při čtení konfigurace nevytvářejí. Grant je zmrazený na dobu
života serveru, neobnovuje se uprostřed práce. Doplňující kořeny nebo změna
role nejsou automaticky povolené tímto bodem.

Zapisovací kořeny přidává pouze interaktivní workstream_sandbox_policy;
specializovaní automatičtí agenti se nemění. source_data_read_only role
nedostanou zápis do Downloads. Užší ručně zadaná sandbox policy není
rozšířená zpětně: control/status uvádějí jen shodné zapisovací kořeny.
Čtecí lokace vyjadřují autorizované podklady; workspaceWrite se nevydává za
mechanismus úplné OS izolace čtení. Oprávnění macOS se nemění.

LocalFileAccess.require ověřuje skutečnou cestu i symlinky; řetězcový prefix
nestačí. Nepovoluje samotný kořen, citlivé metadata ani zápis do vícenásobně
odkazovaného souboru. Chybějící právo má vlastní chybu FileAccessDenied.
Při ruční práci model musí použít tuto kontrolu před přístupem k souboru;
OS zapisovací politiku nadále vynucuje App Server. Nejde o obecné právo
mazat, upravovat kód mimo workspace nebo odesílat soukromé soubory ven.

Kontext modelu deklaruje local_file_read_roots a local_file_write_roots
odděleně od workspace writable. Jasně zadaný nový výstup nebo jedna běžná
nedestruktivní úprava dokumentu v povolené složce nevyžaduje Zahájit vývoj.
Neznámý existující výstup nepřepisovat. Mazání, bulk, tajemství, vnější akce,
Git a nasazení si zachovávají dosavadní pravidla. Oprávnění použít podklad
není souhlasem uložit jeho obsah do Gitu nebo dokumentace.
UI/status ukazují jen názvy umístění, žádný seznam souborů nebo jejich obsah.

## Poradní rozhovor

Při známém source_ahead lze connect a send bez write_intent provést nad
zachovanou kopií. Pokud main obsahuje WIP nebo kopie vlastní změny, nespouští
se automatický sync. Bezpečný auto-sync čisté kopie k čistému main funguje dál.
Snapshot modelu obsahuje oba heads, vztah a počty lokálních i zdrojových změn.

Vývoj s write_intent zůstává pod původními kontrolami. Divergence, neověřitelná
kopie, Git remote, aktivní tah nebo nejisté doručení se tímto bodem neodemknou.
Přijetí práce má původní ID a neprovádí replay. Poradní výstup nespouští
checkpoint ani nezískává vlastnictví cizího WIP.

Bod 1 nezavádí vlastní kopie všech projektů ani více současných workerů.
Přepnutí do dosud neotevřeného projektu může pořád vyžadovat čistý shared
workspace. Zobecnění pokračování WIP po Stop a integrační fronta jsou další body.

## Ověření a převzetí

Základní tři moduly 166 PASS před doplněním hardlink testu. Nové scénáře:
- Downloads výstup při writable=false a source WIP, bez změny kódu/checkpointu;
- source_ahead connect/send v původním i lazy proudu, bez sync;
- vlastní dirty kopie zachovaná při poradním reconnectu;
- vývoj a uncertain/busy/divergent hranice dál blokované;
- scope, prefix, traversal, root symlink, hardlink a source_data_read_only.

Skutečný command/exec přes původní sdílený Unix socket nejdříve přečetl
analytický TXT a pak vytvořil nový kontrolní TXT v Downloads. Žádné nové
vlákno, modelové volání ani restart. Hostitelská JSON serializace CodexVersion
selhala až po obdržení výsledku; původní soubor byl ověřen bez nového RPC.
Exit code původní odpovědi se nezachoval. Přesná mez důkazu je v privátní
appserver_preflight.json; nejde o fyzickou přejímku následně nasazeného UI.

Finální programová brána, publikovaný commit a samostatný dokumentační zápis: private
human_adam_permissions_step1_20261130/completion.json. Vývoj je izolovaný
kvůli souběžným změnám main. Míla později schválil začlenění a p+n.
Konečný stav vydání i fyzické přejímky určuje uvedená soukromá účtenka.
