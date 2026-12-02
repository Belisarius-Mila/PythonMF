# Human–Adam — řízená fronta začlenění (bod 3)

Vlastník: layer-human-adam-development. Míla po dokončení bodu 2 výslovně
zadal vývoj bodu 3 před nasazením. Lokální pokračování nad494492fa bylo
začleněné251ef728 a společně vydané do2a058b20. Účtenka
b52cf456a1416ed378d24344a18a9c30 potvrzuje push/nasazení,1121 PASS a smoke5/5.
Kanonický handoff zachycuje předání před /new; zbývá fyzická Mac přejímka bod4.

## Uživatelský postup

Po dokončeném vývoji panel Práce nabídne zařazení do fronty s dosavadní přesnou
potvrzovací větou. Pokud chybí dokončovací účtenka modelu, dosavadní recovery
formulář přijme git-safe název, shrnutí a další krok. Nové kořeny, Git příkazy,
model, seznam přeskočených testů ani publikační cíl neposkytuje klient.

POST je svázaný s přesným projektem, původním client/work ID a revizí private
ownership markeru. Stará karta po přepnutí či změně obsahu nikoho neopravňuje
začlenit jinou práci. Opakovaný dokončený POST vrátí původní výsledek; při
nejistém běžícím kroku se pouze dohledává účtenka. GET nic nespouští.

Fronta je trvalá, zpracovává ji vlastní serverový worker mimo modelový tah.
Lze přepnout do jiného projektu a vést rozhovor či pracovat s terminálem,
zatímco kandidát prochází kontrolami. Zámek aktuální kopie chrání její obsah.
Jeden modelový worker Cockpitu zůstává zachovaný; více současně generujících
modelů je volitelné rozšíření původního plánu, v tomto kroku se neaktivuje.

## Transakce a vlastnictví

Autorita app/communication/project_integration.py. Účtenky a privátní indexy
jsou pod serverovou projektovou evidencí v Git common-dir. Import ani přehled
je nevytváří. Řazení a worker mají samostatný souborový zámek napříč procesy.
Veřejná projekce vrací jen ID, fázi, checkpoint SHA a počet konfliktů.

1. Ověří se potvrzený konec původního tahu v serverovém journalu a obsahový
   ownership marker. Cesty projdou dosavadními checkpointovými hranicemi.
2. Privátní alternativní index vytvoří snapshot vlastních změn včetně nových
   souborů. Původní soubory i jejich index zůstanou při přípravě beze změny.
   Git objekty chrání interní ref; původní samostatný klon používá pouze
   lokální fetch bez změny FETCH_HEAD. Nepřenáší se soukromý obsah ani chat.
3. Na aktuálním čistém main vznikne oddělený kandidátní worktree. Git aplikuje
   přesný binární diff se třícestnou kontrolou. Konflikt uchová kandidáta,
   obě verze a původní projekt; ostatní projekty mohou pokračovat.
4. V kandidátu se aktualizují kanonický handoff, stávající TVBCP a příslušný
   řádek ACTIVE_PROJECTS.md. Chybějící TVBCP není automaticky založený;
   platí project_tvbcp_rules.md a výslovná dohoda o jeho založení.
5. Registrovaný run_checkpoint_quality_gate běží v čerstvém procesu nad
   kandidátem. Načte i nový testovací registr; nepřebírá starý runtime
   Cockpitu ani callerem vybraný rychlejší režim. Vyžaduje podepsanou účtenku.
6. Znovu se ověří vlastní práce, index/strom kandidáta a přesný čistý main.
   Pod týmž state lockem jako start_release se odmítne aktivní či nejisté
   vydání. Main se posune jen fast-forwardem na ověřený slučovací commit.
   Jeho rodiče jsou dosavadní main a vlastní projektový snapshot. Vztah main
   a origin/main nadále kontroluje registrované vydání; divergence se neřeší.
7. Projektový ref a index se posunou na snapshot vlastních změn. Nepoužívá se
   checkout, reset, rebase ani přepis pracovních souborů cizím kódem. Kopie je
   čistá na svém novém základu a může z něj dál vyvíjet, včetně vrácení změny.
   Stav dokončení se aktualizuje jen původnímu client ID/projektu.

## Čekání, konflikty a obnova

Rozpracovaný main znamená waiting_main, aktivní vydání waiting_release.
Před-aplikační posun main či nově zahájené vydání zachová kandidáta. Nová
stavová karta může nabídnout výslovně potvrzeného nového kandidáta svázaného
s původní účtenkou; starý POST tento nový pokus neautorizuje. Starý kandidát
ani jeho důkaz se nemažou. Nejasná aplikace do main nemá automatický retry.

Pád v preparing/validating vyžaduje servisní kontrolu. Při applying se nejdřív
ověří, zda main skutečně obsahuje přesný checkpoint. Pokud ano, explicitní
obnova pouze dokončí vlastní Git metadata a účtenku; druhý main commit ani
opakovaný fast-forward nevznikne. Částečný posun vlastního ref/indexu chrání
uložené otisky indexů a nové ověření skutečných pracovních bajtů. Změněná
práce či neověřitelná metadata se nepřepisují. GET pouze ukáže pozornost.

Konfliktní kandidáti čekají na ruční servisní řešení; automatický editor
konfliktů ani nový modelový pokus se tímto krokem nepovoluje. Uchované
kandidáty a interní refs nemaže žádný nový plánovač.

## Publikování a provoz

MainPublicationWorkspace je výslovný pohled na kanonický main pro stávající
publikační backendy. Nezastírá jeho skutečné Git remotes a nedovoluje vývojový
checkpoint/sync. Nasazovací preflight kontroluje skutečný čistý main a přesné
SHA/origin, nikoli synchronizaci odložených kopií ostatních projektů. Aktivní
vlastní WIP musí nejprve projít začleněním; existující kontroly aktivního či
nejistého modelového tahu před sdíleným restartem zůstávají. P+n stále provádí
jen registrované luna_release.submit_release s centrální rolí a vlastním
potvrzením. Queue kód sám nic nepushuje, nepublikuje ani nerestartuje.

Rozhodující finální brána, SHA a testované vstupy:
private human_adam_permissions_step3_20261130/completion.json.
Testy mají skutečné malé Git repo/worktrees a syntetický validační/protokolový
vstup, bez placeného modelu. Fyzická Mac přejímka, skutečný App Server a
běžící Cockpit zůstávají bodem 4 po samostatném p+n. Srozumitelný scénář:
Human_Adam_bod3_stav_2026-11-30.txt v Downloads.


## 2026-12-01 19:59 CET — Historická nejistota a pozdější potvrzený nástupce

_release_frozen stále blokuje jakýkoli ACTIVE_STATES nebo requested bez ohledu
na ostatní historii. Pro attention/done s uncertain může existovat důkaz
překrytí: pozdější completed stejného deployment_target, pushed/deployed=true,
push confirmed/already_aligned, deploy confirmed, verification deployed a
přesný main_head==target_head. Čas created_at nástupce musí být po updated_at
původní nejistoty. Původní target musí být předkem nástupce a nástupce předkem
aktuálního main. Všechny podmínky jsou povinné; vadný čas nebo cizí historie
blokuje. Účtenky se pouze čtou, starý nejistý výsledek zůstává historicky nejistý.
Překrytý zámek nepotvrzuje zpětně původní odeslání/deploy a nic neopakuje.
Při prvním zavedení může původní potvrzená čekající práce pokračovat v čerstvém
terminálovém procesu přes stejnou ProjectIntegrationQueue a stejné ID; běžící
server načte opravu až následným schváleným p+n. Žádné vypnutí brzdy nebo
alternativní release_store není dovoleno. Důkaz součástí aktuální kalendářové
publikace v private family_calendar/sms_review_completion_20261201/.


## 2026-12-01 20:17 CET — Servisní převzetí jediného zachovaného konfliktu

Míla zadal začlenění a vše p+n. Původní úloha90add0fa943ddb0c8b714ac6bd7ff195 skončila
s jedním konfliktem JS řádku. Servis zachoval původní snapshot, projektové
bajty a kandidáta; v konfliktu ponechal ověřený SMS monitor i nový údaj
příští e-mailové kontroly. Testovací fixture načítá skutečný společný helper.
Ručně přijatý kandidát používá původní worker/writer/release zámky, ověření
vlastnictví, povolených cest, obou rodičů, nezměněného indexového stromu a
čistého main; stejnou registrovanou kandidátní bránu. Teprve podepsaný důkaz
povolí merge commit se dvěma původními rodiči a FF main. Stav applying se
zapíše před FF, dokončení vlastní kopie provede původní _finalize_owner;
nejistý zápis se neopakuje. Podrobný jednorázový postup a účtenka zůstávají
v private family_calendar/sms_review_completion_20261201/resolve_integration.py
a manual_resolution.json. Nejde o nový automatický editor konfliktů.

Atomické paměťové zápisy zachovávají místní .lock soubory. Úzké pravidlo
/memory/**/*.lock je vyřazuje z Git obsahu; soubory se nemažou.

## 2026-12-02 22:18 CET — Samostatný podepsaný důkaz původního Pages běhu

Ukončené attention/done s Pages deployment uncertain a potvrzeným nebo již
zarovnaným pushem může mít nový pozdní důkaz z registrovaného ověření
původního běhu. Fronta pouze čte jeho podpis a vazbu na neměnnou původní
účtenku; vyžaduje původní target jako předka aktuálního main. Stará historie
zůstává nejistá, pro integrační překážku existuje oddělený doklad dokončení.
Všechna aktivní vydání a requested fáze mají dál přednost a blokují i při
existenci tohoto důkazu. Cizí/neúplný/pozměněný důkaz ani jiná Git historie
se nepřijmou. Síť a místní zápis důkazu provádí jen výslovný reconcile,
nikoli _release_frozen nebo GET. Původní publisher se znovu nespouští.
