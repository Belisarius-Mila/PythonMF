# Human–Adam — vlastní práce projektů (bod 2)

Vlastník: layer-human-adam-development. Míla 30.11.2026 výslovně zadal bod 2
plánu Human_Adam_analyza_a_navrh_opravneni_2026-11-30.txt (Downloads).
Lokální vývoj v Datově existující pracovní kopii, nikoli nové nasazení.
Kanonický handoff: memory/handoffs/human_adam_layer_workstream_start_2026_07_20.md;
TVBCP: memory/tvbcp/architektura_komunikace_samantha.txt.

Navazující lokální bod 3 nahrazuje odložené integrační brány potvrzenou
frontou podle `human_adam_project_integration.md`. Následující text zachovává
rozsah samotného bodu 2; nové produkční nasazení zatím nedokládá.

## Chování

Každý otevřený projekt má vlastní spravovanou kopii a připnutý commit.
Nové kopie jsou Git worktrees, sdílejí objekty a nekopírují necommitnuté změny
main. Existující oddělené klony Human–Adam a Knihovna zůstávají zachované.
Přehled katalogu ani import kódu nevytváří kopii, vlákno či modelový tah;
přípravu spouští až výslovné připojení/otevření konkrétního projektu.

Editace projektu nekontroluje čistotu cizích kopií. Může pokračovat při
terminálovém WIP i po posunu main; žádný automatický reset, rebase ani sync
vlastních změn. Zámek zapisovače patří projektu a platí mezi instancemi
serveru; jiný projekt má nezávislý zámek. Příprava Git worktree má krátký
společný zámek jen na vytvoření/evidenci, nedrží jej modelový tah.

Stop čeká na potvrzený konec původního tahu. Pokračování je výslovný navazující
pokyn s přesným rodičovským client/work/thread/turn ID a ověřeným obsahem WIP.
Platí i pro dokončený tah se zachovanými změnami, všechny zapisovatelné projekty
a reconnect. Neopakují se staré akce. Neznámé doručení, změněný obsah, cizí
vlastník, jiný základ nebo chybějící původní journal pokračování odmítne.
Selhání před dispatch obnoví přesnou původní evidenci vlastnictví.

Přepnutí může odložit změny A a otevřít B. Stará thread ID/session cesty
zůstávají; při selhání připojení se obnoví původní výběr. Aktivní či nejistý
tah přepnutí stále blokuje. Více aktivních workerů Cockpitu patří do bodu 3;
pro souběh s terminálovou prací se už nevyžaduje čistý společný main.

## Evidence a hranice

Autorita app/communication/human_adam_project_workspaces.py. Registry jsou
oddělené podle kanonického source repo. Worktrees v uživatelské oblasti Codex;
serverová metadata v Git common-dir mimo modelové zapisovací kořeny. Každý
projekt má vlastní vazbu cesty, větve, základu, writer lease a ownership marker.
Marker obsahuje jen technická ID, otisky a git-safe dokončovací údaje.

Obsahový otisk váže přesné soubory, režimy, symlinkový cíl a úplné OID indexu;
nezapisuje jejich obsah. Cache závisí i na inode/ctime, nikoli jen mtime.
Neobvyklé typy a symlinkové nadřazené složky se odmítnou. Chybná evidence,
nezaregistrovaná cesta/větev nebo změna identity nikdy nevede k přepsání.
Nedokončený create se potvrdí jen při přesné shodě; nevzniká druhý pokus.
Git index linked worktree se čte přes rev-parse --git-path index.

Linked worktrees sdílejí i Git konfiguraci a remotes kanonického repo;
nejde o samostatné klony bez remote. Kontrola jejich identity je místo toho
vazba na očekávaný common-dir, vlastní větev a zaznamenaný základ. Status
uvádí shared_git_remote_count; remotes určené pro kontrolu izolovaného klonu
zůstávají prázdné jen v tomto ověřeném worktree režimu. Model nesmí stage,
commit, checkpoint ani push; nedostává zapisovací kořen společných metadat.
Jde o oddělení projektu, nikoli ochranu před správcem stejného macOS účtu.

Necommitnutá předchozí sdílená práce se ponechá v původní kopii podle
persistovaného aktivního proudu. Dostane příznak migration_required a zápis
vyžaduje servisní ověření; starý slabší marker se nepovýší na obsahový důkaz.
Nová čistá kopie nesmí před uživatelem schovat původní změny. Mapa převzetí
původních kopií je uložená i pro následující start serveru.

Projektové změny zůstávají bez commitu v jejich kopii. Staré přímé checkpoint/
integrace/recovery vstupy jsou pro spravované projekty výslovně zablokované;
UI uvádí odložené začlenění a umožní navázat na ověřenou práci. Řízená fronta
začlenění, konflikty a případně více Cockpit workerů jsou bod 3. Dosavadní
file-access, read-only capability, externí potvrzení a delivery pravidla platí.

## Ověření a uvedení do provozu

Nová sada tests/test_human_adam_project_workspaces.py používá skutečná malá
Git repo/worktrees a syntetický protokol bez placeného modelu. Ověřuje mimo
jiné izolaci souborů, source WIP/advance, projektové zámky, stejná thread ID,
Stop/reconnect/pokračování, obsahovou změnu stejné cesty, unknown delivery,
převzetí starého WIP a odmítnutí starých integračních vstupů.

Rozhodující programová validační brána, přesný commit a dostupné důkazy:
private human_adam_permissions_step2_20261130/completion.json.
Aktuální živé údaje bodu 1 tato lokální změna nepřepisuje. Bez push/nasazení,
restartu služby, migrace produkčních kopií a fyzické přejímky. Před uvedením
bodu 2 je nutné samostatné p+n; pak ověřit efektivní cwd/sandbox na skutečném
App Serveru a projít scénář z TXT Human_Adam_bod2_stav_2026-11-30.txt.


## 2026-11-30 22:27 CET — Čistý legacy FF a projektová evidence

Starší synchronizace klonu může posunout HEAD bez změny nového projektového
base_head. Původní příprava metadata opravovala až při connect; první další
vývoj proto končil před dispatch. Oprava pod projektovým writer zámkem
potvrzuje pouze čistý původní klon bez ownership markeru/migračního příznaku,
s ověřeným původním base jako předkem HEAD a HEAD jako předkem kanonického
main. GET metadata nemění. Neprovádí fetch, sync, reset ani přepis souborů.
Rewind, odbočený commit, WIP a nové linked worktrees se automaticky nepřebírají.

HA-04 zachová statický whitelist důvodů odmítnutí bez raw exception textu.
Přesný GET existujícího operation/client ID smí u potvrzeného preflight
not_dispatched/not_started vrátit vlastní uložený rejected input; hromadný
přehled jej nevrací a unknown/dispatched nikdy není návratový draft.
Browser ukládá nadále jen identity, ne text zadání; nový draft se nepřepíše.
Mobilní monitor po doloženém konci/ověřeném prázdnu každých5s (skrytý15s)
dohledá nové práce. Unknown zůstává přesně připnutý bez automatického retry.
Po pageshow/online/viditelnosti GET status obnoví scope. Práce při návratu
fokusu používá preventScroll, odmítnutí neotevírá klávesnici ani neposouvá UI.
Oprava je zatím lokální, fyzické zařízení se přejímá až po schváleném vydání.


## 2026-11-30 22:56 CET — Oprava skutečně vydaná

Míla samostatně schválil narovnání runtime. Čistý FF do7c9d1478 a jediné
nové registrované p+n všech4 čekajících commitů dokončené, c78f44311399e4095de81a7abce6aed6.
Push/deploy confirmed,1237 PASS z přesné podepsané účtenky, smoke5/5,
chráněné služby beze změny. Živé HTML přesně shodné, PID11772 a stamp
4188cac0d35dd69b odpovídají účtence. Human–Adam připojený ke stejnému vláknu.
Dřívější pracovní runtime je tím nahrazený potvrzeným kódem; příčinu původního
zániku procesu toto vydání neurčuje. Původní odmítnuté požadavky ani staré
vydání se neopakovaly. Fyzický Mac/iPhone bod4 zůstává otevřený. Konečný
provozní důkaz je private human_adam_runtime_alignment_20261130/completion.json.
Závěrečný zápis je místní pro další balíček, ne další nevydaná oprava kódu.
