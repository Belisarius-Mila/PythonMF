<!-- SAMANTHA_CURRENT_STATUS_START -->

## Nedělní kontrola změn postupu obnovy od 29. listopadu 2026

Míla schválil cílenou aktualizaci provozního TXT každou neděli od 09:00 Europe/Prague. Kontrola porovná Git změny od přijatého základu, použije nejvýše jeden modelový tah a ověřenou publikaci do PythonMF a iCloud Dokumentů. Prázdný rozdíl zachová soubor i datum bez modelu. Externí disk slouží zálohování a obnově, týdenní kontrola ho nečte.

Původní W47 má vlastní předchozí účtenku, známou spotřebu a původní rezervaci. Instalace přidělí nedokončenému běhu konečný stav superseded a zachová jeho originál i historii. Nevydává jej za dokončenou revizi. Provozní kontrola a lokální zkouška nedělního termínu se zapisují do soukromé účtenky incremental-deployment.json v recovery_maintainer_repair_20261125. Příští skutečný výsledek ověř v provozním statusu po plánovaném čase.


## 2026-11-25 — Limit znaků před tokenovou bránou

Míla přijal doplňkový plán15/250/1000,21 kroků a publikační baseline15.8.3.
Jeho jeden RPC pokus byl odmítnut turn/start -32602: syntetická zpráva měla
1340529 znaků proti serverovému maximu1048576. Přesný zdroj rust-v0.169.0
potvrzuje odmítnutí před submit_core_op; soukromý oddělený disposition uchovává
SHA nezměněné účtenky a oficiálního zdroje. Nejde o přijetí testu ani runtime
proof. Původní starší účtenka bez podrobné RPC chyby zůstává nejistá.

Oprava: syntetický obsah s vyšší hustotou tokenů, dvojí omezení tokenů i
Unicode znaků v přípravě, guard před předodesílací značkou a síťovým RPC.
Dávkování zachovává celé zdroje, zohledňuje oba limity a skutečná finální
syntéza se znovu kontroluje před označením dalšího placeného tahu.
73 cílených testů PASS včetně tokenově vyhovujícího nadlimitního textu,
celých souborů a Unicode hranice, která není počtem bajtů.

Další krok: doménová brána a místní commit; zmrazit opravené přesné vstupy
při stejných schválených omezeních. Žádná automatická smyčka retry, změna
role, deployment či navýšení rozpočtu. Automatický správce se nezapnul.
Ruční provozní TXT a šifrovaná recovery20261125_175722 se zkouškou obnovy
zůstávají platné. Konečný důkaz a opravené vstupy mají soukromou autoritu
 data/private/recovery_maintainer_repair_20261125/completion.json.

Zdroj protokolu:
https://github.com/openai/codex/blob/rust-v0.169.0/codex-rs/app-server/src/request_processors/turn_processor.rs#L588-L595


## 2026-11-25 — Provozní návod uploadován, návrh21 kroků bez aktivace

Hotovo: Cílená ruční redakce sjednoceného TXT prošla PublicationStore;
obě pevné kopie mají shodné SHA,80726B a iCloud potvrdil uploaded.
Návod uvádí omezení ruční redakce, nikoli úspěch automatické revize.
Registrované převzetí změnilo pouze bootstrap a zachovalo předchozí aktivaci.
Servisní archiv ověřený:45 souborů včetně konzistentní FR SQLite a čtyř
protokolových podkladů. Hlavní opravný commit073abf6a, brána1269 PASS.

Po rozšíření provozního originálu úplné nové plánování odmítlo20 kroků.
Připravuje se proto výslovný call_limit_refresh z20 na21; všechny zdroje
zůstávají celé, kredity250/běh a1000/měsíc se nezvyšují. Nová volba je
v neměnném plánu, ověřuje scheduler i limits a nepřechází do aktivace bez
úspěšné přesně přijaté revalidace. Samotná příprava není placený pokus.
Nový skutečný pokus navíc k původní nejisté účtence vyžaduje nové přijetí.

Stav: Automatický správce je stále blokovaný; důkaz0.163, mez200 a základ
macOS15.8.2 nebyly přepnuté. První pokus má delivery_unknown, neopakovat.
Nový plán navrhne i přezkoumanou publikační baseline pozorovaného15.8.3,
nikoli aktualizaci OS. Záloha a izolovaná zkouška obnovy se dokončují
nezávisle. Aktuální konečné důkazy, snapshot a další krok jsou v soukromém
 data/private/recovery_maintainer_repair_20261125/completion.json.
Push, nasazení Cockpitu ani nový model nejsou součástí tohoto kroku.


## 2026-11-25 — Přijatý plán, nejistý původní pokus a ruční aktualizace

Míla výslovně přijal nákladový plán: jeden syntetický pokus s mezí15,
oddělené poznámky3000 a250 za revizi při zachování1000 měsíčně.
Původní pokus byl odeslán právě jednou. RPC chyba po značce před odesláním
neposkytla potvrzený tah ani spotřebu; jeho účtenka zůstává delivery_unknown.
Dočasné vlákno není dostupné. Žádné opakování ani změna runtime proofu,
limitů či automatického OS baseline se neprovedly. Další placený pokus
vyžaduje nové informované přijetí, původní rezervace se neuvolňuje.

Doplněné kontroly uchovávají strukturovanou RPC chybu pro budoucí pokus.
Pozorovaný macOS15.8.3 se liší od schváleného15.8.2; volitelná navržená
baseline v novém plánu vyžaduje výslovnou kontrolu a nesmí driftovat.
Nejde o aktualizaci operačního systému.26 cílených testů PASS.

Nezávislá dokončovací cesta je cílená ruční redakce provozních TXT přes
PublicationStore, potvrzený upload obou kopií a registrované převzetí pouze
bootstrap SHA před prvním týdenním jobem. Nepředstírá úplnou modelovou revizi
ani neruší historii. Servisní archiv uchovává protocol-package.json v ploché
cestě reviewed-proof, aby jej nevyloučil filtr node_modules v externí záloze.
Následuje ověření archivu, šifrovaná recovery a izolovaná zkouška obnovy.

Živý konečný stav, brána, commit a provozní účtenky jsou v soukromém
 data/private/recovery_maintainer_repair_20261125/completion.json.
Tento tematický krok nezahrnuje push, restart ani nasazení Cockpitu.

## 2026-11-25 16:35 CET — Úplný korpus a oddělená rezerva poznámek

Hotovo: První opravný řadič a servisní archiv jsou místně commitnuté,
programová doménová brána1256 PASS. Neplacené plánování celého korpusu
prokázalo druhý blokátor: aktuální682 dokumenty se s původní společnou
rezervou32000 výstupních tokenů na kontrolu nevejdou do20 kroků.

Rozhodnutí: Nový rozpočet se bez Mílova výslovného přijetí nemění.
Připravená volba budget_refresh zachovává úplné podklady,20 kroků,
finální návod32000, měsíční mez1000, roli, čas i plist. Pro kontrolní
poznámky navrhuje3000 tokenů a přijímací mez250 kreditů/běh místo200.
Předběžná rezervace232,02615 (před posledním commitem); jednorázová
syntetická revalidace samostatně s přijímací mezí15. Nejde o tvrdý
upstream billing cap. Oficiální Standard sazby pro Sol50/2,5/250
kreditů za1M input/cache/output ověřené25.11. na ChatGPT Learn pricing.

Další krok: Dokončit bránu druhého kroku a místní commit; připravit
přesný společný otisk zdrojů a rozpočtu k rozhodnutí Míly. Žádný placený
pokus, nové limity ani publikace provozních TXT se zatím neuskutečnily.
Navrhované další kroky: Po přijetí znovuověřit runtime, obnovit celý
běh, servisní archiv a šifrovanou zálohu. Svazek čeká na odemčení.

Technický důkaz:16 cílených syntetických PASS, včetně volitelné přesné
změny per-run limitu, zachování ostatních polí, odmítnutí změněného
korpusu a jiné přípravy pod stejným request ID. Přesný konečný stav
private/recovery_maintainer_repair_20261125/completion.json.
<!-- SAMANTHA_CURRENT_STATUS_END -->

### Předchozí stav infrastruktury

- 2026-10-24 15:45 CEST: Závěrečné měření po dokončení cache a profilového checkpointu: skutečně +30,20 GiB, volno 49,28 GiB. Cíl +30 GiB splněný; hlavní aplikace a chráněné služby shodné. Další mazání se neprovádí.

- 2026-10-24 15:43 CEST: Schválený úklid SSD dokončen: skutečně +30,10 GiB, volno 19,07 → 49,18 GiB. Publikační kopie, instalační zbytky, vybrané sestavovací cache a syntetické testovací payloady uklizené; potřebná data a účtenky zachované. Systémová cache 4,28 GiB zůstala nedotčená po odmítnutí macOS i se správcem; žádná změna ochran/oprávnění. Ukončeni pouze čekající aktualizační pomocníci, hlavní aplikace běží se shodnými binárními otisky. Camino/Cockpit/autosave před/po shodné. Další krok: návrat k praktické přejímce střižny, bez dalšího mazání.

- 2026-10-24 15:30 CEST: Po výslovné globální brzdě proveden schválený úklid SSD. Čtecí měření 19,08 → 41,38 GiB volných, skutečný zisk 22,30 GiB; cíl dalších 30 GiB dosud nesplněn. Publikační kopie odstraněné po ověřené záchraně ignorovaných souborů; dokončené buildy, staré autosave a DeviceSupport uklizené. Starý simulátor odstraněný až po zachování dat. Camino/Cockpit/autosave před/po shodné. Zbývá systémová cache (správce macOS) a novější čekající aktualizace aplikací; aktivní instalátory se nemazaly. Private účtenka a zachované soubory: data/private/ssd_cleanup_20261024/.

- 2026-10-19 22:13 CEST: Aktuální TXT 1.2 uložen do kořene externího disku Falta
  a do kořene iCloud Drive jako `OBNOVA_SAMANTHY_NOVY_MAC.txt`. Projekt,
  Plocha, externí SSD i iCloud mají shodný SHA-256. macOS Foundation
  potvrzuje uploaded true, uploading false a žádnou chybu uploadu.
  Připomenutí přenosu TXT po připojení disku je vyřízené.
  Důkaz: `logs/recovery_txt_external_icloud_20261019.log`.

- 2026-10-19 21:49 CEST: Doplněna skutečná šifrovaná záloha živého Camina
  `20261019_212828-78238a8a`: 1 587 souborů / 5 078 684 995 B, čtyři DB,
  304 originálů, filmové projekty, konfigurace a přesný nasazený release.
  Celá kopie obnovena do nové soukromé složky; všechny SHA-256, čtyři DB
  a mediální účtenky PASS. Vlastní služba se vrátila zdravá HTTP/HTTPS;
  archiv, konfigurace a Serve/Funnel přesně shodné, Cockpit HTTP 200.
  Nový recovery program automaticky pořizuje doplněk a zapisuje jeho ID
  do projektového manifestu; samostatné pevné CLI má dry-run/execute.
  První neúspěšný pokus nevytvořil snapshot; opravené čekání na asynchronní
  stop/start ověřeno 34 cílenými testy a plnou bránou 2 133/2 133.
  TXT verze 1.1 směřuje na obě datové zálohy a doplněk kódu na SSD.
  Projektový snapshot jádra zůstává `20261018_210658`; dnešní doplněk jej
  nepřepisuje. Změna zdrojů je lokální, bez push/nasazení Cockpitu.
  [PRIPOMENOUT] Úplná instalace a přejímka skutečného nového Macu neprovedena.
  Dříve existující neshoda vlastnické účtenky Serve zachovaná: skutečné
  HTTPS funguje, síť se neměnila; oprava není součástí zálohování.

- 2026-10-16 21:59 CEST: po přesném potvrzení proveden omezený úklid SSD:
  čtyři starší stažené aktualizační balíčky Wordu a npm cache. Nejnovější
  instalátor zachovaný; měřené volné místo 23.47 → 28.51 GiB
  (skutečný zisk 5.04 GiB). Camino i filmový editor před/po shodné,
  autosave nadále jeden čerstvý proces bez chyby. Další mazání neproběhlo.

- Aktualizováno: 2026-09-12 20:50 CEST

### Hotovo
- Zjednodušené Markdown instrukce i sladěné serverové prompty jsou pushnuté
  a nasazené do Cockpitu. Funkční commit: `2570a14715fe`.
- Human–Adam, Knihovna i lazy proudy používají společná pravidla pro potřebný
  kontext, dokončení autorizované práce, cílené ověření a kanonický zápis.
- Řízený restart a smoke 5/5 prošly; pracovní vlákno infrastruktury bylo
  úspěšně připojeno. Živý audit potvrdil `current` a čisté kopie 2/2.

### Rozhodnutí
- Mílův pokyn „Prosím dokonči p+n.“ autorizoval push a nasazení tohoto balíčku.
- DEVELOPMENT_CONTROL, private hranice a potvrzované Git/deploy operace
  zůstávají zachované. Při writable=false se projektové dokumenty nemění.

### Další krok
- Pokračovat v běžné práci v Cockpitu a posoudit praktičnost nových instrukcí.

### Navrhované další kroky
- Případný hlasový pilot a Agents API posoudit samostatně podle konkrétního přínosu.

### Rizika / otevřeno
- Testy a obnovené spojení dokládají nasazení a technickou kontinuitu;
  samy neměří kvalitu rozhodování modelu ani časovou úsporu.
- Provozní údaje jsou snapshot; při dalším dotazu na aktuální stav použít živý audit.

### Technický důkaz
- Registrovaný GitHub balíček odeslal oba commity. Plná brána: OK,
  1 555 testů (1 přeskočený), 556,7 s. Předchozí chyba velikosti písmene se neopakovala.
- Nasazení `2570a14715fe` ověřeno 2026-09-12 20:48 CEST; nový proces,
  otisk `d12a6e19e855247f`, rychlá brána 9,4 s, smoke 5/5.
- Živý audit 20:49 CEST: `verified_current`, main=origin, kopie 2/2 čisté,
  runtime připojený a nečinný, bez nejistého doručení a bez blokátorů.

# TVBCP: Samantha Infrastructure

Pracovni proud: `project-samantha-infrastructure`
Typ: `Project`
Rezim: `active`
Priorita: `1`

## Cil a hranice

Cilem proudu je udrzovat jednoduchou, odolnou a obnovitelnou infrastrukturu,
ve ktere Samantha bezpecne funguje na Macu i z iPhonu a terminal zustava
plnohodnotnou vyvojovou a nouzovou cestou.

Tento git-safe TVBCP zachycuje pouze kanonicka rozhodnuti, podstatne milniky,
rizika a dalsi smer infrastruktury. Detailni historie komunikacni vrstvy zustava
v `memory/tvbcp/architektura_komunikace_samantha.txt`; zde se neduplikuje.
Dokument nesmi obsahovat hesla, tokeny, API klice, private obsah ani
identifikatory vlaken.

## Soucasna architektura

### Rozhrani a runtime

- Cockpit na Macu je hlavni rozhrani pro beznou praci, stav, potvrzeni a
  rizene operace. iPhone pouziva stejny soukromy Cockpit pres Tailscale.
- Codex app-server bezi pouze lokalne a komunikuje pres privátní Unix socket.
  Tailscale zpristupnuje Cockpit, nikoli samotny app-server.
- Terminalovy start `samantha` zustava nezavislym vyvojovym, diagnostickym a
  recovery rozhranim pro pripad poruchy Cockpitu nebo app-serveru.

### Pracovni proudy a komunikace

- Organizacni jednotkou je `Project`, `Tool`, `Layer` nebo `Misc`. Kazdy proud
  ma vlastni dlouhodobou kontinuitu vlakna, handoff, TVBCP a izolovany workspace.
- Human-Adam a Knihovna jsou docasne kompatibilni adaptery; ostatni proudy
  pouzivaji jednotny lazy backend.
- V jednom vlakne probiha nejvyse jeden aktivni tah. Doručení se koreluje pres
  `client_message_id`; stav `delivery_unknown` je fail-closed a nesmi vest k
  automatickemu opakovani pokynu.

### Opravneni a private data

- Kazdy modelovy tah dostava explicitni `DEVELOPMENT_CONTROL`. Bez zapisoveho
  opravneni se workspace ani Git nemeni.
- Capability registry urcuje dostupnou operaci, jeji riziko, datovy rozsah a
  potrebne potvrzeni. Pracovni proud urcuje vecny kontext, ne obchazeni
  bezpecnostnich pravidel.
- Private data zustavaji mimo Git. Do handoffu, TVBCP, logu a odpovedi se
  propousti jen nezbytny redigovany dukaz.

### Vyvoj, Git a nasazeni

- Adam smi v zapisovacim tahu provest pouze vymezenou zmenu a relevantni testy.
- V Human–Adam jsou checkpoint/commit, GitHub balík a nasazení řízeny
  potvrzenými mechanismy Cockpitu. Terminálový Adam na main má samostatný
  dávkový Git režim podle AGENTS.md; jeho oprávnění se na model v Cockpitu nevztahují.
- Lokalni `main` muze byt ciste napred pred `origin/main`; jde o cekajici
  GitHub balik, nikoli automaticky o chybu nebo povoleni k pushi.
- Nasazeni vyzaduje samostatnou branu, rizeny restart, overeni serveroveho
  stavu a smoke test. Git commit sam o sobe neni dukaz nasazeni.

### Pamet, zivy stav a recovery

- TVBCP drzi rozhodnuti a dlouhodoby smer. Handoff drzi obnovitelny soucasny
  stav. Autosave je pouze nouzova technicka obnova.
- Promenlive tvrzeni jako `bezi`, `aktivni` nebo `nasazeno` se opira o
  redigovany live audit; historicka pamet musi priznat sve stari a nejistotu.
- Recovery nejdrive overi doruceni, Git, workspaces, app-server a autosave.
  Nejasny pokyn se neposila znovu a neodpovidajici socket nebo proces se nemeni
  bez dukazu vlastnictvi.

## Kanonicka rozhodnuti

- Zachovat jeden Macem hostovany soukromy Cockpit a nevytvaret druhy vzdaleny
  app-server ani paralelni kopii aplikace pro iPhone.
- App-server ponechat na lokalnim Unix socketu a nevystavovat jej primo pres
  Tailscale ani verejnou sit.
- Zachovat jeden aktivni tah, presnou korelaci doruceni a fail-closed
  `delivery_unknown`.
- Zachovat explicitni zapisove opravneni pro jeden tah a capability-based
  bezpecnostni rozsah.
- Zachovat checkpoint, GitHub push a nasazeni jako samostatne potvrzovane
  operace s vlastnim dukazem.
- WebMCP muze byt pozdeji pouze tenkou vrstvou nad existujici logikou a
  opravnenimi Cockpitu; nesmi vytvorit druhou bezpecnostni autoritu.

## Otevrene kroky a rizika

- Stav pred zalozenim dokumentu: lokalni `main` byl ciste napred pred GitHubem,
  bezici Cockpit pouzival starsi overeny commit a jeho code stamp nebyl
  potvrzeny. Tento dokumentacni krok nic nepushuje ani nenasazuje.
- Servisní upgrade CLI i App Serveru na 0.154.0 byl ověřen 2026-09-12
  včetně stdio/Unix transportu a obnovení kontextu. Budoucí upgrade má znovu
  ověřit kompatibilitu; tento snapshot není trvalým důkazem živého stavu.
- Sladěné serverové prompty jsou nasazené a spojení obnovené; otevřené je
  posouzení praktičnosti při běžné práci. Důkaz publikování je v aktuálním souhrnu.
- WebMCP je dostupnostne omezeny a website-provided tools jsou neduveryhodny
  vstup. Pripadny pilot musi byt necitlivy, read-only a musi znovu pouzit
  existujici autorizaci Cockpitu.
- Event-triggered ulohy ChatGPT nejsou soucasti kanonicke infrastruktury.
  Nepripojovat osobni e-mail nebo externi sluzbu bez konkretniho prinosu a
  samostatneho rozhodnuti o opravnenich.

## Chronologicke zaznamy

Prvni casovany zaznam prida potvrzeny checkpoint tohoto dokumentacniho kroku.

### 2026-08-26 09:35 CEST – Samantha Infrastructure má stručný kanonický handoff a TVBCP se současnou architekturou, bezpečnostními hranicemi a otevřenými kroky

Hotovo:
- Samantha Infrastructure má stručný kanonický handoff a TVBCP se současnou architekturou, bezpečnostními hranicemi a otevřenými kroky

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Poslední ověřené nasazení patří jinému commitu než main před tímto checkpointem.

Rozhodnutí:
- Samantha Infrastructure bude mít vlastní stručný handoff a TVBCP; podrobná historie komunikace zůstává v existujícím TVBCP architektury komunikace

Další krok:
- Potvrdit checkpoint, který dvojici transakčně doplní o první časovaný stav

Navrhované další kroky:
- Po vyřešení rozdílu mezi main a deploymentem zvážit necitlivý read-only WebMCP pilot
- Upgrade Codex CLI provést samostatně s regresním testem app-server transportů

Technický důkaz:
- rychlá Cockpit brána syntaxe a whitespace: 5.9 s, výsledek OK; cílené testy potvrdila dokončovací účtenka vývojového tahu.
- Pracovní proud: `project-samantha-infrastructure`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_other_main`, runtime=`connected`.

### 2026-09-12 20:14 CEST — První balíček zjednodušení instrukcí

Hotovo:
- Oba AGENTS.md tvoří stručný vstup do práce. Nezměněný kontext se při
  pokračování znovu nečte; cílené ověření se bez důvodu neopakuje.
- Recovery návod obsahuje jediný postup/šablonu ručního handoffu s prioritou
  1–3, předností kanonického souboru a vazbou na povinný zápis do TVBCP.
- Popsány oddělené intervaly latest autosave (600 s) a historie (3600 s).

Rozhodnutí:
- Zachovat ochranu soukromých dat, zákaz neautorizovaného mazání, povinný
  projektový zápis i samostatné oprávnění k publikování a nasazení.
- Automatický terminálový commit neopravňuje model Human–Adam k vlastnímu
  commitu. Vždy platí aktuální DEVELOPMENT_CONTROL a mechanismy Cockpitu.
- Dřívější věta „Agents SDK bude základ budoucího agenta“ je historický plán;
  současná komunikace Human–Adam používá App Server. Existující SDK komponenty
  se tímto dokumentačním krokem nemění ani neruší.

Další krok:
- Po načtení nových instrukcí posoudit jejich praktičnost při další práci.

Navrhované další kroky:
- Samostatně sladit odpovídající serverové prompty Human–Adam; tento balíček
  je neupravuje ani nedokládá jejich změnu v již otevřeném vlákně.

Technický důkaz:
- 41 cílených testů prošlo; rychlá statická brána a kontrola odkazů prošly.
- Oba AGENTS.md mají celkem 125 řádků místo 262. Bezpečnostní návody,
  původní chronologické záznamy a aplikační kód zůstaly beze změn.
- Ověření dokládá konzistenci dokumentů; přínos pro chování modelu se posoudí
  při další práci, není odvozen jen ze zkrácení textu.
- Změněny jen Markdown dokumenty. Push a nasazení nejsou součástí zadání.

### 2026-09-12 20:28 CEST — Sladění serverových instrukcí Cockpitu

Hotovo:
- Společná pravidla se předávají Human–Adam, Knihovně i lazy pracovním proudům.
  Kontext se načítá podle potřeby; autorizovaný úkol zahrnuje ověření a povinný
  projektový zápis. Úspěšné ověření se bez nového důvodu neopakuje.
- Odstraněn starý zákaz samostatného TVBCP zápisu při milníku, který odporoval
  schválenému povinnému zápisu při dokončení vývoje.
- Soukromý historický kontext se znovu načítá jen při potřebě, změně či rozporu;
  jeho absence se nesmí nahrazovat domněnkou.

Rozhodnutí:
- Zápis pouze v povoleném vývojovém tahu do přesné kanonické dvojice aktivního
  proudu. Nejasná vazba blokuje uzavření; nový TVBCP vyžaduje výslovnou dohodu.
- Writable=false nepovoluje zápis projektových dokumentů. Private výjimka jej
  nerozšiřuje. Commit, checkpoint, push a nasazení zůstávají na mechanismu Cockpitu.
- Síťové, private a destruktivní hranice se nemění.

Další krok:
- Samostatně potvrdit nasazení do Cockpitu a ověřit instrukce při obnovení vlákna.

Navrhované další kroky:
- Při následné skutečné práci vyhodnotit praktičnost instrukcí. Neodvozovat
  z automatických testů zlepšení chování modelu nebo časovou úsporu.

Technický důkaz:
- 198 cílených testů prošlo. Plný běh: 1 555 testů, 1 554 prošlo; jediná
  chyba byla citlivost textového testu na velké písmeno. Po opravě pouze testu
  prošla dotčená sada 7/7 a závěrečná statická brána. Celý běh se neopakoval.
- Regresní test použil produkční lazy factory pro MMTX i infrastrukturu a
  skutečné prompty obou profilů; přes fake transport ověřil start i resume
  stejného vlákna se zachováním read-only sandboxu a approval_policy=never.
- Porovnání AST potvrdilo nezměněné DEVELOPMENT_CONTROL/private instrukce,
  síťovou a archivní capability i konstrukci sandbox oprávnění.
- Změna je lokální; běžící Cockpit zatím nedostal nový serverový prompt.

### 2026-09-12 20:50 CEST — Push a nasazení sjednocených instrukcí

Hotovo:
- Oba implementační commity jsou na GitHubu. Cockpit má nasazený funkční
  commit `2570a14715fe`; obnovené pracovní vlákno je připojené.

Rozhodnutí:
- Mílův přímý pokyn p+n pokrývá publikování i řízené nasazení tohoto balíčku.
- Bezpečnostní a zápisové hranice zůstávají zachované.

Další krok:
- Pokračovat v běžné práci a posoudit chování nových instrukcí.

Navrhované další kroky:
- Hlasový pilot nebo Agents API řešit pouze jako samostatné věcné rozhodnutí.

Technický důkaz:
- Plná publikační brána OK: 1 555 testů (1 přeskočený), 556,7 s.
- Registrované nasazení: nový proces, kódový otisk `d12a6e19e855247f`,
  rychlá brána 9,4 s a smoke 5/5; následný live audit `current`.
- Main i origin shodné; obě kopie čisté, runtime připojený a nečinný,
  bez nejistého doručení. Toto je časovaný důkaz, ne trvalá provozní záruka.
- Závěrečný paměťový zápis nemění aplikační kód; jeho commit bude zahrnut
  do téhož autorizovaného publikování a ověření aktuálního main.


### 2026-10-16 21:59 CEST — Cílený úklid SSD s ověřeným skutečným ziskem

Hotovo:
- Odstraněny čtyři schválené starší instalátory Wordu 16.113 (buildy
  26091433, 26091740, 26092012, 26092714) a pouze domácí npm `_cacache`.
- Nejnovější stažený instalátor 26100421 a ostatní npm složky zůstaly zachované.
- Skutečné volné místo SSD vzrostlo z 23.47 na 28.51 GiB;
  přírůstek podle `df` je 5.04 GiB. Autosave i Camino ověřené bez změny.

Rozhodnutí:
- Míla přesnou globální brzdou potvrdil právě tento omezený rozsah.
  Nainstalované aplikace, dokumenty, média, autosave, Claude VM a podpora
  iPhonu zůstaly mimo úklid. Žádný restart ani síťová změna.

Další krok:
- Po plánovaném restartu Macu doma znovu změřit SSD a ověřit dostupnost
  Cockpitu a průběžné autosave.

Navrhované další kroky:
- Případné další mazání posoudit samostatně podle nového měření.

Technický důkaz:
- Před zásahem ověřena totožnost čtyř souborů a neexistence symlinků či
  otevřených cílů; úklid přes přesná jména a adresářové deskriptory.
- Logická/alokovaná velikost kandidátů 6,36 GiB není slib zisku na APFS;
  doložený zisk je až výše uvedený rozdíl `df`. Volno zůstává pod 30 GiB.
- Camino PID 47332/release `f60a33c98fd5`, konfigurace, Serve, cursor 893,
  flags false a celý editor shodné před/po; owner HTTP/HTTPS i anonymní
  401 PASS, Funnel off. Autosave PID 15725, jeden watcher, čerstvé uložení,
  poslední chyba prázdná, trvalá služba nastavená a automatické mazání vypnuté.
- Redigované účtenky `logs/ssd_cleanup_receipt_20261016.log` a
  `logs/ssd_cleanup_camino_before_20261016.log` / `ssd_cleanup_camino_after_20261016.log`.
- Jde o provozní úklid; aplikační kód se neměnil a publikování není součástí kroku.


### 2026-10-19 07:36 CEST — Podrobný TXT návod obnovy nového Macu a rozsah zálohy

Hotovo:
- Jeden srozumitelný TXT obsahuje přípravu prázdného Macu, instalace aplikací,
  Python 3.12, hlavní i doplňkové knihovny, Codex, data, služby, Tailscale,
  Xcode/iLoader/SideStore a závěrečný kontrolní seznam. Stará recovery karta
  a kopie návodu pro budoucí snapshoty odkazují na tento soubor.
- Doložený projektový snapshot 20261018_210658 měl 90 833 souborů,
  0 přeskočených, manifest, SHA-256 vzorků 4/4 a obnovu jednoho souboru.
  Dnes jde o uloženou účtenku; externí svazek není připojený.

Rozhodnutí:
- Míla požádal o podrobný TXT pro případ ztráty Macu nebo poruchy SSD.
  Rozsah je dokumentace; nejde o změnu zálohovacího programu, systému,
  služeb, síťového nastavení ani o povolení publikace.
- Oddělit obnovu jádra od úplného archivu Camina. Čtecí audit potvrdil živé
  DB, originály a filmové projekty v Library/Application Support/PythonMF/Camino,
  mimo zdroj standardní zálohy. Obecný recovery profil tuto mezeru neřeší.

Další krok:
- S Mílou vymezit samostatné rozšíření registrovaného zálohování o konzistentní
  celek Camina a jeho ověřenou obnovu; nedeklarovat dnešní snapshot za úplnou
  ochranu všech dat Macu.

Navrhované další kroky:
- Uložit schválený návod také mimo notebook; nynější lokální commit není
  důkaz dostupnosti na GitHubu ani součást včerejšího snapshotu.
- Při příležitosti provést skutečný obnovovací test na čistém Macu.

Technický důkaz:
- 27 lokálních cest existuje; 48 příkazových bloků prošlo zsh -n bez spuštění;
  19 číslovaných zdrojových referencí je uzavřených. Instalační kroky byly
  ověřeny v primární dokumentaci a porovnány s místními verzemi a skripty.
- Rychlá statická Cockpit brána PASS: logs/recovery_guide_static_gate_20261019.log.
  Žádný instalační/obnovovací příkaz z TXT se na současném Macu nespouštěl.
- Rizika: plná obnova nebyla provedena; Keychain, systémová oprávnění,
  aktuálnost nezamčených závislostí a změny uživatele/architektury vyžadují
  vlastní kontrolu. Backup pokrytí Camina je otevřená funkční mezera.


### 2026-10-19 21:49 CEST — Šifrovaný doplněk Camina a návod na SSD

Hotovo:
- Živý archiv má samostatnou dokončenou externí kopii `20261019_212828-78238a8a`
  včetně čtyř DB, všech médií, střihů, konfigurace a pevného releasu.
- Celá kopie byla obnovena do nové soukromé složky a ověřena; produkční
  služba je zpět zdravá. Návod v TXT obsahuje konkrétní obnovu a je na SSD,
  spolu s doplňkem novějšího kódu pro projektový snapshot z 18. 10.

Rozhodnutí:
- Výslovný pokyn Míly pokrývá ostrý doplněk a uložení návodu na SSD.
  Nový recovery běh přidává doplněk automaticky a odkazuje na něj manifestem.
  Starší snapshoty se nepřepisují; žádný push/deploy ani nová iPhone instalace.

Další krok:
- Pravidelná recovery záloha aktualizovaným programem; úplná obnova nového
  Macu zůstává samostatnou přejímkou podle TXT.

Navrhované další kroky:
- Samostatný restore test skutečného nového Macu; otevřená telefonní přejímka
  střižny zůstává podle P2CD reportu, bez změny rozsahu.

Technický důkaz:
- 1 587 souborů / 5 078 684 995 B; čtyři DB, 304 originálů /
  2 339 685 533 B, archiv 893 operací / 124 Momentů / 3 cesty.
- Úplné SHA-256, quick_check, mediální účtenky a nezávislá souborová obnova PASS.
  Produkce owner HTTP/HTTPS a anonymní odmítnutí PASS, archiv/config/síť shodné.
- 34 cílených a plná brána 2 133/2 133 PASS; logy `camino_backup_*_20261019*`.
  První pokus bez snapshotu vedl k ověřené opravě čekání na asynchronní stop/start.
- Předchozí neshoda vlastnické účtenky Serve zachovaná; skutečné HTTPS funguje.
  Systémová Klíčenka, další externí data a celková nová instalace nejsou tímto testem pokryté.


### 2026-10-19 22:10 CEST — Jednoznačné potvrzení hotové zálohy Camina v TXT

Hotovo:
- Místní TXT 1.2 na Ploše i v projektu hned v úvodu říká, že Camino je
  zazálohované a celá souborová obnova prošla. Staré matoucí formulace
  byly odstraněny; data zůstávají ve stejném dokončeném snapshotu.

Rozhodnutí:
- Upřesnit dokumentaci podle Mílovy připomínky; nové zálohování ani změny
  služeb kvůli opravě textu neprovádět.

Další krok:
- Po připojení disku Falta přenést aktualizovaný TXT 1.2; tam zatím zůstává 1.1.

Navrhované další kroky:
- Celková přejímka nového Macu zůstává otevřená podle dosavadního návodu.

Technický důkaz:
- Projektová a desktopová kopie mají shodný SHA-256; příkazové bloky se
  nemění. Snapshot `20261019_212828-78238a8a` byl doložen dokončeným během
  a úspěšnou nezávislou souborovou obnovou v původních lokálních logách.
  Externí svazek při nynější opravě není připojený, nové čtení snapshotu neproběhlo.


### 2026-10-19 22:13 CEST — Aktuální TXT na externím SSD a v iCloudu

Hotovo:
- Návod 1.2 je dostupný v kořeni disku Falta i iCloud Drive pod názvem
  `OBNOVA_SAMANTHY_NOVY_MAC.txt`; všechny čtyři kopie včetně projektu
  a Plochy mají shodný SHA-256. macOS potvrdil dokončené nahrání do cloudu.

Rozhodnutí:
- Míla výslovně zadal uložit aktuální TXT na připojený externí disk i do iCloudu.
  Rozsah této distribuce je textový návod bez tajemství.

Další krok:
- Při obnově otevřít návod z disku Falta nebo z iCloud Drive.

Navrhované další kroky:
- Celková přejímka nového Macu zůstává dosavadní samostatnou úlohou.

Technický důkaz:
- SHA-256 čtyř souborů shodné; iCloud NSURL resource values:
  ubiquitous=true, uploaded=true, uploading=false, upload_error_present=false.
- Lokální receipt `logs/recovery_txt_external_icloud_20261019.log`.
  Starší externí TXT zachovaný před přepsáním aktuální verzí.


### 2026-10-24 15:30 CEST — Schválený úklid SSD, první dávky a zbývající překážky

Hotovo:
- SSD má při kontrole 41,38 GiB volných proti výchozím 19,08 GiB; skutečný
  přírůstek je 22,30 GiB. Cíl uvolnit dalších 30 GiB zůstává otevřený.
- Odstraněné čisté publikační kopie ze září/října po ověření dosažitelnosti
  historie a zachování 3 798 ignorovaných souborů se shodnými SHA-256.
- Uklizený nevyužívaný aktualizační balíček Claude, přesné dokončené buildy
  a testovací výstupy, zbytky instalace Microsoftu, DerivedData a 134 starých
  autosave souborů. Posledních 12 dvojic a všechny aktuální obnovy zachované.
- Obě složky symbolů iPhonu v DeviceSupport odstraněné. Starý vypnutý
  simulátor Camino UI odstraněný přes simctl až po ověřené záchraně dat
  aplikací, médií, předvoleb a testovacího keychainu (583 souborů / 161 MB).

Rozhodnutí:
- Míla výslovně potvrdil globální brzdu pro postupné body 1–4 návrhu.
- Produkční data Camina, rodinná média, iCloud/CloudKit, Claude VM a historie
  Codexu zůstávají mimo úklid. Přesun rodinného archivu není autorizovaný.
- Stažené balíčky VS Code, Notion a ChatGPT jsou novější než instalované
  aplikace; jejich čekající aktualizátory nebyly ukončeny ani smazány.

Další krok:
- Dokončit administrátorem schválený omezený úklid systémové cache simulátoru
  a dořešit čekající aktualizace bez ztráty otevřených relací; znovu změřit df.

Navrhované další kroky:
- Po dosažení cíle vrátit se k praktické přejímce střižny Camino.
- Nová recovery záloha po připojení externího disku; poslední jádro je 18. 10.

Technický důkaz:
- Private receipt.json, preservation manifesty a jednorázové helpery jsou
  pouze data/private/ssd_cleanup_20261024/; necommitovat jejich obsah.
- Registrovaný protected_snapshot před/po shodný: Camino PID 1761, původní
  konfigurace a Serve, autosave jeden proces 1855; automatický úklid vypnutý.
  Cockpit health HTTP 200, PID 59746 a otisk aee39190d9dd21aa zachované.
- Git reference a pracovní main po úklidu shodné. Systémová dyld cache 4,28 GiB
  má root vlastníka; sudo -n není dostupné. Připravený helper dosud nespuštěný.
- Logické/alokované velikosti nejsou zisk df: například instalační zbytky
  Microsoftu sdílely bloky a odstranění simulátoru doběhlo asynchronně.
- Rychlá statická brána PASS; aplikační kód se neměnil, plná vývojová sada
  se neopakovala. Push, nasazení ani restart neproběhly.
- Prázdný osiřelý index.lock starý 36 minut archivovaný do private evidence
  po ověření nulových otevřených držitelů a nepřítomnosti Git procesu.


### 2026-10-24 15:43 CEST — Úklid SSD dokončen, měřený zisk přes 30 GiB

Hotovo:
- Cíl splněn: volno 19,07 → 49,18 GiB, skutečný přírůstek 30,10 GiB.
- Dokončen úklid čekajících instalačních balíčků a regenerovatelných Swift
  a Xcode sestavovacích cache. Hlavní aplikace ChatGPT, VS Code a Notion
  běží se stejnými PID a shodnými otisky executable/Info.plist.
- Dvanáct starých syntetických přenosových vzorků obsahovalo totožná
  generovaná data. Před odstraněním 168 binárních souborů byly ověřené
  všechny SHA-256; malá gzip kopie (390 851 B) prošla úplnou obnovou hashů.
  Původní JSON účtenky, manifesty a výsledky testů zůstaly zachované.

Rozhodnutí:
- Pokračování pokrývala již udělená globální brzda a Mílův pokyn pokračovat.
- Čekající aktualizační pomocníci ukončeni šetrně, hlavní aplikace zachované;
  odstraněné novější instalační balíčky se při další aktualizaci stáhnou znovu.
- Systémový dialog správce potvrzen, ale macOS odmítl přímé odstranění
  souborů dyld cache. Jejích 4,28 GiB zůstává zachovaných; žádná změna SIP,
  systémových oprávnění, Full Disk Access ani instalovaného runtime.
- Produkční Camino, rodinná média, Claude VM, iCloud/CloudKit a historie
  Codexu nebyly mazány. Rezervní přesun rodinného archivu nebyl použit.

Další krok:
- Vrátit se k praktické přejímce střižny podle project-camino; další mazání
  se pro dosažený cíl neprovádí.

Navrhované další kroky:
- Po připojení externího disku nová recovery záloha; předchozí jádro je 18. 10.

Technický důkaz:
- Registrovaný protected_snapshot a health před/po shodné: Camino PID 1761,
  konfigurace/Serve zachované, Cockpit PID 59746 / aee39190d9dd21aa,
  autosave jediný PID 1855, čerstvé uložení bez chyby; approval karta vyčištěná.
- Private final-verification.json, receipt.json, synthetic-payload-plan.json
  a komprimovaná obnova jsou v data/private/ssd_cleanup_20261024/.
  Gzip se rozbalí na přesně 100 663 553 B a původní SHA-256; každý chunk
  lze obnovit podle offsetu/délky v manifestu. Nejde o osobní audio/video.
- První systémové pokusy nevykonaly žádné smazání; macOS omezil čtení
  helperu z Plochy, další pokus odmítl samotné soubory cache.
- Soukromé důkazy a helpery nejsou v Gitu. Aplikační kód nezměněn;
  dokumentační checkpoint zůstává místní bez push/nasazení.
- Závěrečná rychlá statická brána PASS; data obnovy a chráněné runtime
  metadata ověřené. Symboly/kompilační cache se mohou při práci znovu vytvořit.
- Finální kontrola 15:45 CEST po poslední regenerovatelné Swift cache:
  skutečně +30,20 GiB, volno 49,28 GiB; hlavní aplikace i chráněné služby
  nadále shodné. Kompilační cache izolovaného workspace byla ignorovaná,
  bez běžící kompilace či otevřených souborů; zdroje workspace beze změny.

### 2026-10-25 14:53 CET — nová ověřená recovery záloha včetně živého Camina

Hotovo:

- Šifrovaná recovery záloha projektů a samostatného živého archivu Camina dokončená. Služba se vrátila zdravá; zkouška souborové obnovy prošla. Zastaralé upozornění na chybějící novou zálohu je vyřešené.

Rozhodnutí:

- Míla výslovně požádal nyní provést zálohu. Použit stávající registrovaný recovery postup včetně náhledu, šifrovaného cíle a řízené pauzy/návratu Camina; žádná změna zálohovacího kódu, sítě ani retenční mazání. Provozní evidence navazuje na existující vazbu zálohy v ACTIVE_PROJECTS a infrastrukturním handoffu/TVBCP; nový TVBCP nevznikl.

Další krok:

- Pro obnovu vybírat dokončený snapshot 20261025_142837 a jeho manifest s Camino doplňkem 20261025_143650-abf7e7e5; další pravidelná záloha podle živého stavu.

Navrhované další kroky:

- Samostatně navázat opravou potvrzení urgentních zpráv z iPhonu a převzetí po probuzení.
- Kompletní instalace/přejímka skutečného náhradního Macu zůstává samostatná.

Technický důkaz:

- Exit 0; 63 143 projektových souborů, 17 050 copied, 46 092 linked, 1 symlink, 0 skipped, 4 309 588 279 nových B; správná evidence 25. 10. 2026.
- Camino 1 647 souborů / 5 167 041 733 B, 4 DB; 316 mediálních originálů SHA/účtenky PASS. Čtyři vybrané projektové SHA a jejich skutečná zkušební obnova PASS, čtyři DB quick_check PASS.
- Šifrovaný mount před/po ověřený; auth.json/autosave vyloučené, HTTP/HTTPS i config/Serve/Cockpit shodné. Přesný souhrn backup_recovery_20261025.md je v projektu i v šifrovaném recovery_updates; soukromá evidence mimo Git. Zápis výsledku následný lokální checkpoint, bez push/deploy.

## 2026-11-07 12:02 CET — plán vývoje týdenního správce obnovovacího TXT

### Hotovo
Připravený plán šesti etap od úplného čtení podkladů po dvě ověřené kopie
návodu a týdenní provoz. Detail v projects/samantha_external_backup.md.

### Rozhodnutí
Míla požaduje model 6.1-Sol, jednou týdně celý návod a dokumentaci, aktualizace
se zaměřením na aplikace/nastavení Macu a iPhonu. TXT vždy PythonMF a iCloud
Dokumenty. Dnes schválené plánování, nikoli spuštění modelu nebo plánovače.

### Další krok
Po přijetí plánu REC-01: explicitní úplný manifest a identita obou cílů.

### Navrhované další kroky
Čtecí Sol pilot s nákladem, validátor, writer se shodnými hash/uploadem,
týdenní plánovač a fyzická přejímka na iPhonu. Harmonogram/rozpočet dohodnout.

### Technický důkaz
Read-only ověřené současné kopie i chybějící cíle; dílčí dokumentace 409
souborů / 5 002 170 B. Stávající rutinní pilot není obecný writer/scheduler.
Žádné modelové volání, změna souboru obnovy, role, LaunchAgentu, push/deploy.

## 2026-11-07 12:23 CET — vývojový základ týdenního správce obnovy

### Hotovo
- Po Mílově pokynu zahájen vývoj podle REC-01 až REC-06. Připraven neaktivní
  izolovaný pilot: úplné soubory/manifest, dávky a syntéza, citace/kapitoly,
  trvalý stav bez automatického opakování, rozpočty, dva jednotlivé atomické
  zápisy s historií a kontrolou iCloud uploadu, návrh plánovače.
- Registrované neplacené preview/status; run/tick zůstává activation_required.
  Nový parser zná budoucí roli, centrální JSON ani modelové role se neměnily.
- Nález: také sledovaný Samantha_Agent TXT je shodný s Plochou a kořenem
  iCloudu. Oba nové cílové TXT stále chybějí. Foundation po rozřešení známého
  aliasu Documents potvrzuje synchronizaci skutečné složky; nikoli nový TXT.

### Rozhodnutí
- Míla schválil zahájení vývoje. Placený pilot, provozní kopírování, aktivace
  role/plánovače a p+n zůstávají samostatné kroky původního plánu.
- Nejde o dokončený bezobslužný agent. Podrobný kontrakt a chybějící části
  jsou v technical/recovery_guide_maintainer.md. Výstup syntézy vždy review.

### Další krok
- Will převezme lokální vývojový balíček do aktuálního main, sjednotí známé
  role se svými novějšími rolemi a nad čistým main vytvoří neplacený manifest.
  Potom dokončit rozsah zdrojů a přesný tokenizační preflight pro cenový pilot.

### Navrhované další kroky
- Doplnit registrované bezpečné důkazy nastavení Mac/iPhone a přijmout korpus.
- Teprve nad konkrétním rozpočtem schválit jeden živý čtecí pilot Solem.
- Přijmout celý návrh TXT, provést samostatně schválenou migraci, upload/iPhone.
- Propojit přijatou účtenku s pevnými cíli a aktivovat týdenní běh až po přejímce.

### Technický důkaz
- Výchozí neplacená inventura před zápisem této etapy: 508 zdrojů,
  5 899 527 B, 114 vynechaných textů; jde o návrh rozsahu, ne přijatý korpus.
- Cílené ověření a plná brána: 65 cílených testů OK (37 nových); plná brána 2 413 testů OK, 5 skipped; po posledním zpřesnění metadat znovu cílené testy a statická brána OK..
- Testy pouze syntetické/dočasné. Foundation audit čtecí; původní iCloud TXT
  i skutečný cíl Documents: ubiquitous/uploaded true, uploading/error false.
- Bez placeného tahu, zápisu provozních TXT, instalace, push či nasazení.

## 2026-11-07 12:39 CET — REC-02: neplacený preflight, živý pilot dosud neproveden

### Hotovo
- Změřen celý zmrazený korpus 509 dokumentů a původní TXT; plán 10 dávek +
  syntéza, úplné pokrytí bez zkrácení souborů. Referenčně 2 222 784 vstupních
  a 112 000 rezervovaných výstupních tokenů, 139,1392 Standard kreditů bez
  cache. Není to potvrzená cena Solu ani tvrdý fakturační strop.
- Tiktoken 0.14.0 nainstalovaný jen do vlastního izolovaného prostředí.
  Nový neplacený preflight/runtime workflow a oddělená rezerva inspekce
  a syntézy; zachování známé ceny i po nadlimitním výstupu.
- Redigovaný manifest/plán/audit je v reports/recovery_guide_rec02_20261107.json,
  praktické vysvětlení v příslušném .md. Žádný placený tah ani nový thread.

### Rozhodnutí
- Míla schválil pokračování fází 2. Nezadaná cena/rozsah živého pilotu se
  nepovažují za schválené utrácení; žádná aktivace rolí, služeb či writeru.
- Fáze REC-02 není celá hotová: upstream tiktoken nezná mapování Solu,
  reference o200k_base není náhradou modelu. Připojený server hlásí 0.163.0,
  lokální CLI 0.166.0; preference runtime nevyhovuje Standard kontrole,
  kontext a účinnost izolace zatím nejsou doložené. Nic se nepřepínalo.

### Další krok
- Will převezme vývoj do současného main a registrovaným read-only auditem
  doloží skutečný kontrakt runtime a možnost izolovaného Standard tahu.
  Případný release/restart potřebuje samostatné oprávnění; Data jej nespouští.

### Navrhované další kroky
- Uzavřít tokenizační důkaz nebo výslovně přijmout poctivý odhad + kalibraci.
- Nad čistým cílovým HEAD přijmout úplný korpus a konkrétní cenový rozsah
  jednoho pevného syntetického Sol/medium kandidátního tahu; bez retry.
- Potom přijmout cenu čtení celého korpusu a konkrétní návrh TXT.
- Migrace dvou kopií, iPhone přejímka a týdenní aktivace zůstávají samostatně.

### Technický důkaz
- Podrobná evidence, oba snapshot/plan otisky a oficiální zdroje v REC-02 reportu.
- Plná projektová brána: 2 423 testů OK, 5 skipped; po doplnění Fast a měsíčního regresního případu znovu 76 cílených testů OK (11 nových v REC-02), závěrečná statická brána OK.
- Bez změny config/agent_roles.json, společné .venv, globálního CLI,
  provozních TXT, služeb, Gitu mimo vlastní větev, push či nasazení.

## 2026-11-07 13:03 CET — REC-03: kontrola kvality a důkazů

### Hotovo
- Povinná kontrola syntézy nyní zachová kapitoly i jejich obsah/úvod, váže
  nové cesty/role/příkazy na přesné citace a blokuje známý zrušený hlas,
  skrytá tajemství, falešné aktuální ověření a změnu pouhého data.
- Samostatná přejímka vyžaduje schválený úplný seznam aplikací, Mac/iPhone
  checklist, zdrojové otisky, autoritu a stáří důkazů. Nový OS/rozpor blokuje.
  Ani úspěšný strojový výsledek sám nepovoluje publikaci.
- Připraven balíček bez soukromé historie a otestované čtení novým izolovaným
  procesem pouze přes stdin. Nejde o lidskou/modelovou přejímku skutečného TXT.
- Stávající TXT pouze čtecí kontrolou prošel a vrací se přesně 62 778 B;
  žádné umělé přidání newline ani změna verze při běhu beze změn.

### Rozhodnutí
- Míla schválil třetí etapu REC-03. Rozsah nadále nezahrnuje placený pilot,
  publikaci provozních TXT, aktivaci role/služby, push ani nasazení.
- Checklist a důkazy smějí schválit pouze důvěryhodný řadič/operátor,
  nikoli model. Úplný skutečný seznam aplikací zatím schválený není.

### Další krok
- REC-04: svázat konkrétně přijatou kvalitativní účtenku, checklist, kandidát
  a oba pevné cíle s writerem; testovat přerušení a souběžné úpravy na kopiích.

### Navrhované další kroky
- Will převezme vývoj do aktuálního main s uchováním své práce/rolí.
- Dořešit dosud otevřený REC-02 tokenizer/Standard/runtime kontrakt a cenový pilot.
- Přijmout skutečný úplný korpus/aplikace a doložená nastavení včetně iPhonu.
- Po skutečném návrhu provést lidskou přejímku čtenářem bez soukromé historie.

### Technický důkaz
- 38 nových REC-03 testů; závěrečná cílená sada 114/114 OK. Plná projektová brána: 2 459 testů OK, 5 skipped. Po závěrečných zpřesněních znovu cílená sada a statická brána OK; nezměněné testy se zbytečně neopakovaly..
- Podrobný kontrakt/scénáře v reports/recovery_guide_rec03_20261107.md;
  bezpečný syntetický balíček v recovery_guide_rec03_example_20261107.json.
- Chybná syntéza -> attention + quality_issue, bez kandidáta/retry.
  Bez změny produkčního klienta/runtime/Cockpitu/e-mailu, rolí a služeb.

## 2026-11-07 13:45 CET — REC-04: přijatý kandidát a dvojí zápis na kopiích

### Hotovo
- Připraven PublicationStore: přesný kandidát, REC-03 účtenka/checklist,
  úplné vstupy, verze validátoru a oba připnuté cíle mají jeden neměnný binding.
  Výslovné sandboxové přijetí vzniká poslední; pouhý hash textu nestačí.
- Převod uchová zdrojový TXT i staré verze obou cílů, včetně CRLF. Po pádu
  pokračuje stejnými bajty bez modelu. Čekající upload neopakuje hotové výměny.
- Zámek/aktivní marker chrání souběh a novější verze. Ruční změny včetně
  návratu k původním bajtům se nepřepíšou. Selhání rollbacku je pozorovatelné.
- Nový vstup povoluje pouze izolované testovací cíle v podadresáři vlastní
  .venv nebo systémového temp. Produkční režim je výslovně vypnutý.

### Rozhodnutí
- Míla schválil REC-04 vývoj a ověření na kopiích. Testovací přijetí není
  skutečná přejímka nového produkčního TXT ani souhlas se zápisem do iCloudu.
- Živý REC-02 pilot, úplný produkční korpus/aplikace a fyzická přejímka na
  iPhonu zůstávají otevřené; nic se nenasazovalo ani neaktivovalo.

### Další krok
- REC-05: připojit trvalý plánovač k registrovanému preview/run/status,
  před novou analýzou řešit čekající přenos, připravit samostatnou aktivaci.

### Navrhované další kroky
- Will převezme lokální změny do aktuálního main bez přepsání svých rolí/práce.
- Dořešit REC-02 runtime/Standard/tokenizer a konkrétní placený pilot.
- Přijmout skutečný návrh a autoritativní seznam aplikací/nastavení.
- REC-06 teprve povolí přesné provozní cíle, skutečný upload/iPhone a týdenní běh.

### Technický důkaz
- 38 nových REC-04 testů; cílená sada 152/152 OK. Závěrečná plná projektová brána nad poslední verzí writeru: 2 501 testů OK, 5 skipped. Dřívější mezibrána 2 498 OK; po zpřesnění written/manifest se plná brána opakovala..
- Report recovery_guide_rec04_20261107.md a redigovaný syntetický JSON příklad.
- Testované uploady jsou simulované; žádný skutečný iCloud zápis/audit v této
  etapě, modelový tah, služba, push ani nasazení. Provozní TXT beze změny.

## 2026-11-07 14:04 CET — Will: společné schválené Terra p+n

Hotovo: Do hlavního checkoutu převzatý Datův commitovaný REC-01 až REC-04
rozsah 29de7f05, dc528b45, d8b3d066, e8bb4b12, d5651110 nad kalendářovým
9f7ce93e. Rozpracovaný REC-05 v Datově vlastním worktree zůstává zachovaný.
Konflikty zachovávají všechny současné role (Email/Ateliér) i přidaný parser
RECOVERY_ROLE, oba seznamy workflow a všechny testy. Centrální JSON beze změny:
recovery_document_maintainer není aktivovaný. Sdílený helper zachovává named
profile/disabled_features a doplňuje Datovo vypnutí plugins/skills. LL nového
REC proudu přeznačené na 106–108, aby nepřekryly existující záznamy.

Rozhodnutí: Míla výslovně zadal všechny hotové Willovy i Datovy commity pro
Terra p+n. Jde o společný runtime Cockpitu, předání project-email-cases; nový
plánovač, placený REC pilot, produkční TXT/iCloud publikace a nová role se
neaktivují. REC-04 writer zůstává jen pro izolované testovací kopie.

Další krok: jediný registrovaný submit_release(wait=True), zmrazený společný
merge head a Terra z centrálního auditu. Výsledek publikace se neodvozuje z
tohoto předběžného zápisu: autorita logs/calendar_recovery_release_20261107.log
a logs/calendar_recovery_verified_20261107.log a přesná runtime účtenka.

Navrhované další kroky: kalendářový bod 5 (jediný zápis včetně alarmů) až jako
další vývoj; REC-05/06 v Datově samostatném proudu, původní přejímky zachované.

Technický důkaz: 198 cílených integračních testů PASS. Plná společná brána,
smoke, přesné nasazení a CI jsou podmínkou vydání; zajišťuje registrovaný worker
a následná kontrola Willa. Žádná změna hodinové kopie, produkčního návodu,
iCloud cílů, služeb Camina či autosave mimo standardní chráněné vydání Cockpitu.

## 2026-11-07 14:18 CET — oprava přenositelnosti testu po publikační bráně

Hotovo: Test návrhu plist používá vlastní TemporaryDirectory s připraveným
interpretem a skriptem. Ověřuje pouze vytvoření specifikace bez změn fixture;
nový negativní scénář zachovává odmítnutí chybějícího Pythonu nebo skriptu.
Produkční launcher ani služby se nemění. 125 REC testů PASS.

Rozhodnutí: Původní přesná účtenka d525499100547f133a7214951cc661dd zůstává
zachovaná v attention/push_state=uncertain. Diagnostika doložila jedinou chybu
v plné bráně (2780 testů, 49 SKIP): lokální .venv chybí v izolovaném profilu.
GitHub živě stále 9730a662. V github_batch.py brána vyhazuje výjimku před
_push_exact_head, tedy tento pokus žádný Git push neprovedl; nasazení nezačalo.
Nejde o opakování nejasného síťového push. Po opravě vzniká nový commit a nový
přesný balíček podle stále platného Mílova p+n.

Další krok: nové registrované předání v2; autorita aktuálního vydání
logs/calendar_recovery_release_v2_20261107.log a calendar_recovery_verified_20261107.log.
Technický důkaz selhání: logs/calendar_recovery_gate_failed_fixture_20261107.log;
oprava: logs/calendar_recovery_fixture_fix_20261107.log. Produkční REC aktivace
zůstává vypnutá a Datův REC-05 ve vlastním worktree zachovaný.

## 2026-11-07 14:21 CET — REC-05: trvalý plánovač a dohled bez aktivace

### Hotovo
- Připraven trvalý sandboxový plánovač: společný ISO týden pro ruční/timer
  vstup, zámek, jeden poslední doháněný týden, DST/rok a restart. Nejasná
  analýza zastaví i další týdny; známá místní účtenka se připojuje bez retry.
- Přenos REC-04 má přednost před novou analýzou. Čekající cloud dokončí
  stejné bajty bez dalšího modelu. Běh beze změn vyžaduje nové konečné
  ověření kopií/snapshotu, nikoli jen starý předběžný údaj.
- Registrované schedule-preview/status a launchd/environment preview;
  neaktivní plist má absolutní cesty, minimální PATH a umask 077.
  Čtecí CLI bootstrap pod minimálním prostředím prošel.

### Rozhodnutí
- Míla schválil REC-05 vývoj, ne instalaci/aktivaci či placený modelový tah.
  Neděle 09:00 Europe/Prague zůstává návrh, rozpočty nejsou schválené.
- Běžná budoucí automatika má fungovat v jednorázově schváleném úzkém
  rozsahu; současné syntetické callbacky tuto produkční autoritu nenahrazují.
- Produkční CLI run/tick zůstávají activation_required. Centrální role,
  globální Codex, společné služby i provozní TXT se neměnily.

### Další krok
- REC-06 nejprve uzavře předpoklady živého REC-02 pilotu a konkrétní přejímku
  skutečného TXT; potom teprve autorizovaný produkční adapter/role/cíle,
  reálný iCloud/iPhone důkaz a samostatně povolenou aktivaci jednoho slotu.

### Navrhované další kroky
- Will převezme balíček do aktuálního main s uchováním svých rolí/práce.
- Fresh audit runtime/Standard/tokenizer, konkrétní cenový syntetický pilot.
- Přijetí skutečného korpusu/aplikací, návrhu a omezené automatické politiky.
- Po schválení dne/času a limitů ověřit launchd session/auth a bezpečný catch-up.

### Technický důkaz
- 42 nových REC-05 scénářů; cílená sada 194/194 OK. Finální plná projektová brána nad posledním kódem: 2 543 testů OK, 5 skipped. Čtecí CLI bootstrap pod minimálním PATH OK; skutečná launchd/auth session a produkční model zůstávají neověřené..
- Report recovery_guide_rec05_20261107.md a redigovaný syntetický JSON příklad.
- Minimální CLI PATH ověřený; skutečný launchd/auth kontext neověřený,
  služba neinstalovaná, žádný placený model, iCloud zápis, push či nasazení.

## 2026-11-07 14:33 CET — Will: převzetí dodatečně dokončeného REC-05

Hotovo: První balíček 135f46e7 je potvrzeně pushnutý a nasazený (Terra job
10fcd19ea7f50889a1f1424679e70b9b, 2781 testů, smoke 5/5). Během jeho běhu
Data commitnul aa18a6e7. Will podle Mílova pokynu všechny commity přebírá i tento
REC-05 do navazujícího přesného vydání. Celý kalendář/REC-01 až REC-04 zůstává.
Nový plánovač má pouze sandboxové callbacky a produkční run/tick jsou stále
activation_required. Žádná role, služba, skutečný návod ani modelový pilot se
neaktivují. REC-06 má samostatné dosud otevřené předpoklady a oprávnění.

Hotovo: Zachovaná launcher X_OK kontrola. Fixture mají vlastní spustitelný
wrapper k aktuálnímu interpretu a odkaz na skutečný CLI pro minimal-PATH test;
žádná závislost na .venv izolovaného publikačního profilu. Validace produkce
není oslabená. 199 cílených testů PASS; skutečný read-only environment preview
v hlavním checkoutu PASS (bez launchd/auth přejímky, bez služby/modelu).
LL-100 z nového proudu přeznačen na LL-110, historické záznamy zachované.

Rozhodnutí: pokračuje původní výslovné p+n všech hotových commitů, nikoli
aktivace automatického běhu. Datův worktree zůstává oddělený.


Další krok: navazující Terra p+n, nová přesná účtenka a nejnovější GitHub CI.
Autorita výsledku logs/calendar_recovery_rec05_release_20261107.log a
logs/calendar_recovery_verified_20261107.log. Důkazy předání předchozího balíčku
zůstávají calendar_recovery_release_v2_20261107.log a *_verified_phase1_*.log.
Technický důkaz: logs/calendar_rec05_targeted_20261107.log a
calendar_rec05_environment_20261107.log. Plná brána posledního balíčku je
povinná u registrovaného workeru. Bez změny hodinové kopie, výběru kalendářů,
produkčních TXT/iCloud kopií nebo aktivace plánovače.

## 2026-11-07 14:56 CET — REC-06: konkrétní jednorázová kalibrace před placeným pilotem

### Hotovo
- Čtecí audit připojeného App Serveru, účtu a přesného Sol/medium. Standard
  pro jeden tah doložen oficiální dokumentací a schématem přesného peeru .163.0.
- Nový oddělený kandidátní vstup s pevným syntetickým podkladem, přesnou
  kartou souhlasu, kontrolou oprávnění/socketu, trvalým slotem a bez retry.
- Testy výpadků/souběhu, neznámé spotřeby a obsahu; konkrétní cenová karta
  a reprodukční omezení jsou v recovery_guide_rec06_20261107.md.

### Rozhodnutí
- Pokyn k REC-06 autorizuje přípravu přejímky. Samostatný souhlas s konkrétní
  placenou zkouškou podle schváleného plánu zatím chybí; živé modelové tahy 0.
- Návrh první kalibrace: jeden Sol/medium Standard tah, pět syntetických
  záznamů bez skutečného návodu; rezerva 1,6 Standard kreditu a přijímací
  mez 2 kredity. Nejde o tvrdý fakturační/výstupní strop. Karta není souhlas.
- Přesný tokenizer Solu zůstává nedoložený; referenčních 500 tokenů není
  fallback pro celý korpus. Produkční run/tick, role a služba neaktivované.

### Další krok
- Míla přijme přesnou kartu jediné syntetické kalibrace; poté ji Data může
  jednou provést nad stejným digestem. Nejasný výsledek se neopakuje.

### Navrhované další kroky
- Vyhodnotit skutečnou spotřebu a odděleně přijmout úplný korpus/cenový pilot TXT.
- Will převezme nový modul/testy/zápis do aktuálního main, uchová své role/práci.
- Přijmout celý návrh, povolený produkční adaptér a dvě kopie; upload/iPhone zvlášť.
- Samostatně schválit p+n, centrální roli, den/čas/rozpočet a launchd/auth přejímku.

### Technický důkaz
- 28 nových testů; cílená sada 193/193 OK. Plná brána persistenčního vstupu: 2 570 testů OK, 5 skipped.
  Po malé čtecí normalizaci peer verze dalších 28/28 cílených testů OK;
  závěrečná statická brána OK.
- Globální CLI .166.0, připojený peer .163.0; stará ownership sidecar není
  důkaz současného listeneru. Žádná změna služby, globálního CLI, závislostí
  projektu, modelových rolí či provozních TXT; žádný push/nasazení/integrace.

## 2026-11-07 15:47 CET — Will: schválené p+n zbývajícího REC-06 commitu

Hotovo: Will přebírá Datův 282c68b4 nad nasazený 51d88679. Nový modul
recovery_guide_trial a jeho syntetické testy připravují jedinou přesně vázanou
kalibraci. Stávající kalendář, přenositelné launcher fixture, role a sdílené
služby zůstávají zachované. Datův vlastní worktree se nepřepisuje.

Rozhodnutí: Míla výslovně schválil p+n zbylým commitům. Publikuje se zdrojový
kód; placená kalibrace se neprovádí, centrální recovery role, služba a produkční
TXT/iCloud publikace zůstávají vypnuté. Přesná karta placené zkoušky má dál
samostatné oprávnění; audit peeru/ceny z Datovy zprávy je historický podklad,
nikoli nová živá kalibrace v tomto předání.

Další krok: registrované Terra p+n proudu project-samantha-infrastructure,
společný Cockpit. Aktuální výsledek určují přesná účtenka a
logs/recovery_rec06_release_20261107.log a recovery_rec06_verified_20261107.log,
nikoli tento zápis před vydáním. Potom ověřit zdroje, role, guardy a GitHub CI.

Technický důkaz: cílená sada dle logs/recovery_rec06_integration_targeted_20261107.log;
statická brána dle recovery_rec06_static_20261107.log. Plnou publikační bránu,
push, restart Cockpitu a smoke provede jediný registrovaný vykonavatel.
Žádné modelové volání kalibrace, změna CLI/transportu, závislostí, oprávnění,
instalace plánovače ani zápis původních TXT nejsou součástí tohoto vydání.

## 2026-11-07 16:19 CET — REC-06: skutečná syntetická kalibrace Solem prošla

### Hotovo
- Jedna schválená živá zkouška Sol/medium se Standardem pro jediný tah prošla.
  Všech pět klasifikací i přesných citací sedí: dokumentace, historie, návrh,
  zrušený placený hlas jako irrelevant a neověřené nastavení iPhonu.
- Potvrzeno jedno doručení, žádný zaznamenaný nástrojový typ, žádné opakování.
  Skutečná spotřeba 5 436 tokenů; odhad 0,3094 Standard kreditu proti rezervě 1,6.

### Rozhodnutí
- Míla výslovně schválil přesnou naceněnou zkoušku a oznámil nasazení balíčku.
  Použita původní karta/digest, žádné přegenerování ani druhý request.
- Souhlas nepokrývá další placené čtení celého korpusu, publikaci TXT nebo
  aktivaci týdenní služby. Tyto kroky touto zkouškou neproběhly.
- REC-06 zůstává otevřená do skutečného návrhu, obou kopií, uploadu/iPhonu
  a zvlášť povoleného spuštění automatizace. Celý REC-02 pilot není uzavřený.

### Další krok
- Připravit aktuální manifest nad převzatým main, bezpečné Mac/iPhone
  doklady a konkrétní rozpočet úplného čtecího pilotu; dosavadní odhad
  o200k_base nepovažovat za přesný Sol prompt ani univerzální násobek ceny.

### Navrhované další kroky
- Will převezme tento výsledkový zápis, zachová své role a souběžnou práci.
- Po obsahové a cenové přejímce provést skutečný čtecí pilot a přijmout celý TXT.
- Autorizovaný produkční adapter, dvě kopie, skutečný upload a iPhone přejímka.
- Samostatně povolená centrální role, termín/limity, launchd/auth a plánovaný slot.

### Technický důkaz
- Původní approval digest d613768b…0a4329a; jedna trvalá účtenka trial_passed.
  Input 5 248, cache 0, output 188 (reasoning 0); čas 6 646 ms; 51 skills vypnuto.
- Git-safe numerický a syntetický výsledek v recovery_guide_rec06_result_20261107.json.
  Projekce porovnána s původní účtenkou; závěrečná statická brána OK.
  Soukromá původní karta/účtenka zůstávají ve vlastní .venv, mimo Git.
- Produkční klient, role, závislosti ani provozní TXT se neměnily. V tomto
  kroku žádný deploy/restart/push; nasazení bylo oznámeno Mílou, neprovedeno Datou.

## 2026-11-07 19:09 CET — REC-06: připraven celý čtecí pilot s konkrétní cenovou kartou

### Hotovo
- Připraven celý neměnný manifest z committed main bez přepnutí či změny
  Willovy pracovní kopie: 529 dokumentů, 6 281 401 bajtů včetně původního TXT.
  Historické doklady jsou oddělené od dokumentovaných nastavení.
- Samostatný spustitelný kandidátní pilot: 14 čtecích dávek a syntéza,
  per-turn Standard, ověřené pořadí/payload, trvalý job a účtenky bez retry.
  Opakování po výpadku ani v jiném týdnu nevytvoří další modelovou akci.
- Konkrétní plán s marží 193,61315 Standard kreditu, navržená přijímací mez
  200; žádný tvrdý fakturační strop. Žádný další placený tah nebyl spuštěn.

### Rozhodnutí
- Mílův pokyn k pokračování REC-06 pokrývá přípravu úplné přejímky. Konkrétní
  rozsah a cena úplného pilotu se ještě přijímají; starý souhlas s jednou
  syntetickou zkouškou není souhlas se všemi 15 tahy a publikací.
- Plný návrh zahrnuje připojenou dokumentaci PythonMF/MatysekANJ/iOS.
  Mílovi je nabízena volba tohoto rozsahu nebo jen Samanthy/Camina.
  Bez jiné volby zůstává připravený plný návrh, nikoli povolený modelový běh.
- Přesný tokenizer Solu, číselný runtime kontext a úplná Mac/iPhone aplikační
  přejímka zůstávají nedoložené. Marže 1,25 textového počtu + 8 000 tokenů
  na tah není prokázaný horní odhad. Výsledkem smí být jen privátní kandidát.

### Další krok
- Míla přijme přesnou kartu rozsahu a ceny; potom Data může jednou spustit
  konkrétní full pilot. I neúspěšný či částečný placený výsledek se neopakuje.

### Navrhované další kroky
- Will má předání; tuto kartu provést před dalším main, nebo po převzetí
  připravit nový manifest. Pro izolovaný pilot není potřeba nasazení.
- Po skutečném čtení posoudit celý návrh a skutečnou spotřebu; doplnit Mac/iPhone důkazy.
- Autorizovaný produkční adapter, oba pevné TXT cíle, upload a fyzická iPhone přejímka.
- Zvlášť schválit centrální roli, týdenní termín/rozpočet, launchd/auth a plánovaný slot.

### Technický důkaz
- Main 2909ea5ace2e; snapshot 7b08aba8…adec0072b; karta 9a532089…38ba0133.
  Referenční základ 144,8141, s explicitní marží 193,61315 Standard kreditu.
- 28 nových neplacených testů OK; plná brána: 2 599 testů OK, 5 skipped; závěrečná statická brána OK.
  Skutečný socket peer .163.0, účet chatgpt a přesný Sol/medium znovu čtecími RPC.
- Zdraví stávajícího Cockpitu ok a 12 katalogových položek nejsou úplná
  aplikační inventura ani důkaz nasazení každého Git blobu či nastavení iPhonu.
- Karta/report: recovery_guide_rec06_full_card_20261107.json a
  recovery_guide_rec06_full_pilot_20261107.md. Privátní snapshot/účtenky jen ve vlastní .venv.
  Žádná změna produkčního klienta/runtime, role JSON, závislostí, služeb,
  provozních TXT, žádný další model, push/nasazení či integrace do main.

## 2026-11-07 19:58 CET — REC-06: schválený běh zastaven před modelem, nový manifest v2

### Hotovo
- Výslovný souhlas s úplnou revizí byl zpracován. Zdrojová kontrola ale
  zastavila původní kartu ještě před rezervací, připojením a placeným tahem:
  Will mezitím přidal kalendářový main 4a33af2a místo původního 2909ea5a.
- Připraven nový plný manifest: 530 dokumentů, 6 290 890 bajtů včetně TXT;
  přidán jeden dokument a změněno pět dříve vybraných dokumentů, nic vynecháno.
- Nová neměnná karta v2 zachovává 15 tahů a schválenou mez 200 kreditů;
  plán s marží 193,79845 Standard kreditu. Počet placených tahů tohoto běhu 0.

### Rozhodnutí
- Míla schválil model, jednorázové celé čtení a přijímací mez 200 bez tvrdého
  fakturačního stropu. Tento cenový souhlas se zachovává; čeká pouze přijetí
  nového konkrétního zdrojového manifestu včetně kalendáře.
- Starý packet se nepřepisuje. Neplacený refresh smí vzniknout jen bez
  attempt/controller/turns; všechny verze mají jeden job a nesmějí navýšit limit.
  Po rezervaci, nejistém či částečném pokusu žádný refresh ani modelový retry.

### Další krok
- Míla potvrdí nový manifest v2; potom jednou spustit stejnou schválenou
  revizi nad jeho digestem. Do spuštění/běhu zachovat zdrojový main a TXT.

### Navrhované další kroky
- Pro tento pilot není třeba nasazení; další main znamená znovu kontrolu zdrojů.
- Po skutečném čtení posoudit stejný kandidát a spotřebu bez opakování modelu.
- Mac/iPhone důkazy, celý přijatý návrh a obě povolené kopie s upload/iPhone přejímkou.
- Zvlášť autorizovaná centrální role, plánovač, launchd/auth a první týdenní slot.

### Technický důkaz
- Starý digest 9a532089…38ba0133, nový 09a6ed5b…999f4e0b; snapshot
  90e85eb7…f27ab8ad; source main 4a33af2a1e57. Attempt/controller/turns nevznikly.
- Šest nových regresí, cílená sada 34 OK; plná brána 2 605 testů OK, 5 skipped; závěrečná statická brána OK.
- Původní TXT, syntetická kalibrace a stará karta zachované; produkční kód,
  kalendář, role JSON, závislosti, služby a provozní TXT se neměnily.
- Report recovery_guide_rec06_source_refresh_20261107.md; nová veřejná karta
  recovery_guide_rec06_full_card_20261107_v2.json. Žádný paid turn, push či deploy.

## 2026-11-07 21:26 CET — REC-06: první úplná dávka dorazila, známá účtenka bez opakování

### Hotovo
- Míla přijal manifest v2 včetně kalendáře a skutečný SDK běh se spustil.
  První tah je jednoznačně completed/delivered: 36 přesných citací dokumentů
  a jedna přesná citace original_guide navíc. Nejde o nejisté doručení.
- Známá spotřeba 194 389 tokenů / 10,44505 Standard kreditu, čas 78 142 ms.
  Controller zastavil další dávky kvůli délce covered 37 místo 36; žádný retry.
- Opravena úzká interpretace pokrytí: přesný nadbytečný původní návod se
  vyjme jen při úplné shodě všech očekávaných citací. Raw odpověď/notes se nemění.

### Rozhodnutí
- Pokračování dokončí jen zbývajících 14 původně schválených SDK kroků
  nad stejným manifestem v2 a v celkové přijímací mezi 200. Nepřidává nový
  placený pokus ani zdroje. První výsledek se převezme lokálně, nikoli SDK.
- Povolena pouze prokázaná completed první účtenka a tento přesný případ.
  Unknown delivery, neznámá spotřeba, další SDK tah, neúplné citace nebo
  změněné vstupy jsou odmítnuté. Starý run/refresh zůstávají uzavřené.
- Konečný TXT, Mac/iPhone důkazy, publikace a aktivace zůstávají oddělené.

### Další krok
- Pokračování s checkpointem 82e75dfd…ab613642 již bylo spuštěno. Číst
  receipt-recovery-attempt.json a receipt-recovery-controller účtenku, čekat
  na stejný běh. První SDK tah se nikdy neposílá znovu; žádný nový run/refresh.

### Navrhované další kroky
- Vyhodnotit jediný navazující výsledek a celkovou spotřebu s první cenou jen jednou.
- Celý kandidát převzít obsahově, doplnit Mac/iPhone doklady a aplikační dossier.
- Obě povolené kopie, upload a fyzická iPhone přejímka.
- Zvlášť schválit centrální roli, týdenní službu a první plánovaný slot.

### Technický důkaz
- Raw první receipt SHA 1727d71f…c28b2e26, turn 01a1b7a6-1282-7f20-83d1-520c89973061.
  Input 190 761, cached 0, output 3 628 (reasoning subset 49); 36 dokumentů přesně.
- 13 nových regresí; cílená sada 47 OK; plná brána 2 618 testů OK, 5 skipped.
- Nový explicitní continuation marker pod stejným job lockem, SDK reviewer
  začíná indexem 2. Celkový limit 200, zbývající allowance 189,55495.
- Report recovery_guide_rec06_run_20261107.md; checkpoint
  recovery_guide_rec06_known_receipt_20261107.json. Žádná změna produkčního
  klienta/runtime, role JSON, služeb, provozních TXT, žádný push/deploy.

## 2026-11-07 21:44 CET — REC-06: živý pilot zastaven citačním kontraktem po dvou tazích

### Hotovo
- Schválená v2 revize proběhla kontrolovaně do druhé SDK dávky. Obě odpovědi
  jsou completed/delivered; dva jedinečné turny, žádný SDK retry. První odpověď
  byla v pokračování převzata lokálně, původní raw soubor zůstává beze změny.
- Celkem 387 928 tokenů, odhad 21,013 Standard kreditu včetně první ceny jednou.
  V doručených odpovědích je 101 dokumentů; 99 raw citací je doslovných.
- Druhá dávka se zastavila na dvou změnách prvního písmena citace proti zdroji
  (Restart/restart, Oddělit/oddělit). Celý návrh TXT ani syntéza nevznikly.

### Rozhodnutí
- Dalších 13 plánovaných SDK tahů se neodesílá. Doslovný citační kontrakt
  zůstává přísný; dvě nepřesné modelové citace se automaticky nenahradily
  zdrojovým textem. Nejde o nejisté doručení, ale o doloženou chybu přesnosti.
- REC-06 ani celý REC-02 nejsou přijaté; týdenní automatiku zatím neaktivovat.
  Další placená zkouška vyžaduje nový konkrétní podklad, nikoli retry z této rezervy.
- Produkční TXT/kopie, role JSON, služby a nasazení se v tomto kroku neměnily.

### Další krok
- Neplaceně připravit pilot source/anchor ID: model odkazuje na povolené
  úseky, přesnou citaci vrací program ze zmrazených znaků zdroje. Ověřit
  inspect i synthesis a stávající doslovný validátor zachovat.

### Navrhované další kroky
- Will převezme známý výsledek a izolovanou opravu s uchováním své kalendářové práce.
- Po offline anchor testech znovu nacenit a výslovně přijmout případnou novou zkoušku.
- Až po celém kandidátovi doplnit Mac/iPhone dossier a obsahovou přejímku.
- Teprve potom povolené dvě kopie/upload/iPhone a samostatná týdenní aktivace.

### Technický důkaz
- Celkem input 379 845, cached 0, output 8 083 (reasoning subset 109).
  Ceny dvou SDK účtenek 10,44505 + 10,56795 = 21,013; historické ledgery nesčítat.
- První 36-dokumentová dávka převzata; druhá 65-dokumentová dávka atomicky
  odmítnuta kvůli 2 ze 65 citací. Žádný raw soubor třetího SDK tahu.
- 47 cílených testů, plná brána 2 618 OK / 5 skipped; finální statická brána OK.
- Účtenky zůstávají v soukromé .venv. Git-safe důkaz
  recovery_guide_rec06_full_result_20261107.json a report recovery_guide_rec06_run_20261107.md.
  Starý run/refresh i známé pokračování jsou uzavřené; znovu je nespouštět.

## 2026-11-07 22:53 CET — REC-06: offline source/anchor protokol hotov

### Hotovo
- Nový neměnný katalog a inspect/synthesis protokol: model vybírá ID,
  přesné citace dodává program ze zmrazeného textu. Původní quality gate zůstává.
- 24 nových testů OK. Čtecí audit historického v2 zachoval celý original
  a 530 dokumentů; 14 úplných requestů, 81 612 neprázdných anchorů.
- Offline fixture pro 101 dokumentů včetně dvou známých kapitalizačních
  případů prošly; neúplná syntéza byla odmítnuta. Fixture nejsou nový modelový výsledek.

### Rozhodnutí
- Žádný nový SDK/modelový tah; staré raw účtenky i uzavřený job beze změny.
  Původní odhad 21,013 Standard kreditu zůstává historickou cenou dvou tahů.
- REC-06 zůstává otevřená, nový protokol nemá živou modelovou přejímku.
  Exact reference nedokazuje správnost tvrzení ani nastavení Macu/iPhonu.
- Žádná změna produkčního klienta/runtime, role JSON, provozních TXT/kopií,
  iCloudu, služeb, aktivace, push nebo nasazení.

### Další krok
- Připravit nový izolovaný anchor trial adapter a neplacenou kartu s novou
  identitou, přepočtem tokenů/ceny včetně anchor/schema/synthesis režie.
  Malou živou zkoušku předložit zvlášť; uzavřený v2 job se nesmí znovu spustit.

### Navrhované další kroky
- Will přezkoumá lokální pilotní diff a zachová svoji kalendářovou práci.
- Neplacený live adapter/cenová karta, potom samostatně přijatý malý živý test.
- Teprve po úspěchu případně nový úplný pilot a obsahový Mac/iPhone dossier.
- Přijetí kopií/upload/iPhone a týdenní aktivace zůstávají samostatné kroky.

### Technický důkaz
- recovery_guide_anchors_20261107.md a recovery_guide_anchors_offline_20261107.json.
- Katalog ceb6dbe4…ac238dc, snapshot 90e85eb7…27ab8ad; 6 290 890 zdrojových B.
- 14 inspect payloadů 8 742 382 B + schémata 47 756 B; není to cena ani
  tokenový odhad. max 996 zdrojů/schema, prázdné zdroje nepodporovány.
- 24 cílených testů OK; plná brána 2 642 testů OK / 5 skipped (620,921 s).
  Finální statická brána a git diff --check OK.

## 2026-11-07 23:11 CET — REC-06: malý anchor adapter a cenová karta připravené

### Hotovo
- Nový izolovaný adapter pro inspect + synthesis nad celým původním návodem
  a dvěma známými citačními dokumenty. Bez změny produkčního klienta/runtime.
- Připraven konkrétní neplacený manifest/karta: 75 100 zdrojových bytů,
  explicitní Sol/medium Standard kandidát, nejvýše dva tahy. Plán 14,72415
  Standard kreditu, navržená přijímací mez 15; není tvrdým fakturačním capem.
- 26 nových testů a cílená sada 50 OK; skutečné zdroje prošly neplacenou
  fixture kontrolou inspect i synthesis včetně původního quality gate.

### Rozhodnutí
- Pokyn pokračovat provedl přípravu, nikoli nový placený pokus. Žádný nový
  model/SDK tah, žádný attempt marker nového pilotu. Karta čeká na přesný souhlas.
- Původní v2 job a raw účtenky zůstávají uzavřené a beze změny; jeho 21,013
  Standard kreditu se nepoužívá jako souhlas ani rozpočet nového testu.
- Malý test neznamená celý korpus ani hotový návod/Mac/iPhone přejímku.
  REC-06, obě provozní kopie a týdenní aktivace zůstávají otevřené.

### Další krok
- Po uzavření testovací brány předložit kartu 566899e7…ddd8cb3 k samostatnému
  přijetí dvou placených tahů s přijímací mezí 15 Standard kreditů; před run
  znovu ověřit main/TXT/kód/socket/peer a nikdy neopakovat nejistý výsledek.

### Navrhované další kroky
- Will přezkoumá nový izolovaný adapter a zachová svoji souběžnou práci.
- Přesný souhlas s kartou, potom jediný malý živý kompatibilitní test.
- Teprve po úspěchu nová cenová karta pro celý korpus a skutečný obsahový návrh.
- Později Mac/iPhone dossier, dvě kopie/upload/iPhone a samostatná týdenní aktivace.

### Technický důkaz
- recovery_guide_anchor_trial_20261107.md, *_card_20261107.json a *_offline_20261107.json.
- Main 0850e6f3, snapshot 7e0e6b6f…90fb738, katalog 6b105182…cabb79a.
- Čtecí runtime: server 0.163.0 / místní CLI 0.166.0; Sol/medium v katalogu.
  Žádné vlákno, tah ani služba při přípravě. Standard se vynucuje per-turn.
- Reference o200k_base/tiktoken 0.14.0 není přesné Sol mapování; syntéza je
  vázaná na skutečný první receipt a před druhým tahem se celý vstup přepočítá.
- Plná projektová brána 2 668 testů OK / 5 skipped; finální statická brána OK.
  Žádný push/deploy, změna rolí,
  společné .venv, globálního CLI, provozního TXT ani iCloudu.

## 2026-11-07 23:28 CET — REC-06: malá živá zkouška dokončena, obsah/cena OK, čas překročen

### Hotovo
- Schválená karta 566899e7…ddd8cb3 provedena jedním run: dva jedinečné
  completed/delivered tahy Sol/medium Standard, žádný retry ani třetí tah.
- Inspect i již doručená syntéza prošly obsahovým kontraktem: oba správné
  source/anchor odkazy, přesné citace, celý original doslovně zachovaný,
  dva unverified dodatky. Syntéza byla ověřena neplaceně z raw účtenky.
- Celkový odhad ze skutečné spotřeby 8,50485 Standard kreditu, pod mezí 15.
  Input/output meze prošly; nebyly pozorované nežádoucí tool události.

### Rozhodnutí
- Celý test zůstává attention / accepted=false: syntéza trvala 400,240 s
  proti schváleným 300 s. Žádná zpětná změna limitu či přijetí jobu.
- Známé dokončené účtenky se zachovávají; samotné časové překročení není
  důvodem k opakování modelových tahů. Starý v2 job/21,013 kreditu beze změny.
- REC-06 a celý korpus/Mac/iPhone nejsou přijaté. Žádný provozní TXT/iCloud,
  role, služba, push, nasazení nebo integrace do main.

### Další krok
- Neplaceně připravit úplný anchor pilot a novou cenovou kartu: aktuální
  manifest, přepočet všech dávek/syntézy a samostatný časový plán fází podle
  naměřených 400,240 s. Nejde o retry ani zvýšení limitu uzavřeného testu.

### Navrhované další kroky
- Will přezkoumá známý výsledek, oba splněné obsahové kontrakty a časový důvod nepřijetí.
- Úplný anchor adapter/preflight bez modelu; nový konkrétní souhlas až s hotovou kartou.
- Volitelně později programově skládat nezměněné části místo jejich modelového opisování.
- Až po celém návrhu Mac/iPhone dossier, dvě kopie/upload a samostatná týdenní aktivace.

### Technický důkaz
- recovery_guide_anchor_trial_run_20261107.md a recovery_guide_anchor_trial_result_20261107.json.
- Inspect 9,008 s / 1,9261; synthesis 400,240 s / 6,57875 Standard kreditu.
  Celkem input 69 602, cached 0, output 20 099 (reasoning subset 132), total 89 701.
- Raw 01 6f8b5922…4b6ae8, raw 02 bea9fa82…bffc4; přesně dva raw turn soubory.
  Návod 62 778 B zachovaný přesně včetně vnějšího whitespace, nové dodatky 366 B.
- Kód se neměnil; předchozí 50 cílených a 2 668 plných testů / 5 skipped platí.
  Finální statická brána a git diff --check OK. Raw data zůstávají v soukromé .venv.

## 2026-11-08 08:21 CET — REC-06: neplacený úplný anchor plán spočten

### Hotovo
- Plán nad main 6d5b576b: 531 dokumentů + celý původní TXT, 6 314 979 B,
  dvacet čtecích dávek a jedna syntéza. Plné texty zachované, každý dokument právě jednou.
- Konzervativní rezerva bez cache 243,50895 Standard kreditu; návrh přijímací
  meze 250. Čtení 300 s/dávku, syntéza 900 s podle skutečného měření malého testu.
- Osmnáct nových testů / 68 cílených OK; úplná zdrojová fixture a request hashe
  prošly. Syntézní rezerva je předem ohraničená, nesmí se krátit historie či zdroje.

### Rozhodnutí
- Jde o neplacený plán dcfb8b2a…c6f805d, nikoli exekuční kartu nebo souhlas
  s placením. Žádný nový modelový tah. Placený run adapter není implementovaný.
- 782 dlouhých řádků je nepodporovaných jako citace v omezené rezervě;
  celé zdrojové texty zůstávají čitelné, žádný dokument se nevynechal.
- Staré placené joby a jejich limity zůstávají uzavřené a beze změny. Nová
  časová mez nezvyšuje zpětně 300 s nepřijatého malého testu.

### Další krok
- Dokončit samostatný běhový adapter nad přesným plánem: zdrojová čerstvost,
  peer/socket/účet/Standard, společný trvalý job bez retry, raw účtenky a skutečné
  přepočty/fázové meze. Až pak vytvořit exekuční kartu k samostatnému přijetí.

### Navrhované další kroky
- Will přezkoumá izolovaný plán a zachová svoji souběžnou práci.
- Implementovat a neplaceně otestovat celý adapter; žádný další malý placený test automaticky.
- Po čerstvé konkrétní kartě zvlášť přijmout jeden celý pilot.
- Později úplný Mac/iPhone dossier, dvě kopie/upload a samostatná týdenní aktivace.

### Technický důkaz
- recovery_guide_anchor_full_plan_20261108.md, stejnojmenný JSON a *_offline_20261108.json.
- Referenční input s marží 4 300 579, output 113 920; synthesis input 236 458.
  Encoding o200k_base / tiktoken 0.14.0 není přesné Sol mapování; meze nejsou billing cap.
- Časový návrh 900 s vychází z 400,240 s / 19 837 output tokenů; při 32 000
  a 25% marži 807,058 s. Součet přijímacích časů 115 minut není předpověď délky.
- Čtecí runtime 0.163.0 / CLI 0.166.0; Sol/medium v katalogu, živý kontext/účetní základ neověřené.
- Plná brána 2 686 testů OK / 5 skipped; statická brána a git diff --check OK. Žádný model/služba/role/push/deploy ani TXT/iCloud.

## 2026-11-08 10:13 CET — REC-06: celý běhový adapter a exekuční karta připravené

### Hotovo
- Samostatný no-retry adapter propojuje přesný celý plán s 20 inspect + 1
  synthesis přes existující sdílený socket; žádná změna produkčního klienta/runtime.
- Čerstvá exekuční karta 4b22ea9e…4cce1d1: 531 dokumentů + original,
  Sol/medium Standard, plán 243,50895 / mez 250 Standard kreditů (ne hard cap),
  časy 300/900 s. Karta čeká na konkrétní souhlas, nikoli na další implementaci.
- 43 nových / 111 cílených testů OK; úplná 20+1 offline fixture nad skutečným
  korpusem prošla, všechna zjištění předaná a původní quality gate zachovaná.

### Rozhodnutí
- Pokyn k adapteru provedl vývoj a neplacenou přípravu. Žádný nový placený
  tah ani attempt marker; žádná aktivace, publikace, zápis TXT/iCloud či role JSON.
- Všechny staré placené joby i přípravný plán zůstávají beze změny. Další
  volání spotřebovaného jobu smí jen vrátit jeho účtenku, nikdy obnovit model.
- Bez nové command allowlist či live/manual dokladů zůstávají nové příkazy
  a živá tvrzení nepodporované podle původního quality gate. Kandidát není přijatý provozní návod.

### Další krok
- Po konečných branách přijmout přesnou novou kartu k jedinému celému pilotu
  (nejvýše 21 tahů). Před run znovu čerstvost snapshot/kód/peer/socket/účet;
  při driftu jen explicitní neplacená revize před pokusem a nový souhlas.

### Navrhované další kroky
- Will přezkoumá izolovaný adapter a kartu, zachová svoji souběžnou práci.
- Konkrétní souhlas s kartou, poté jediný programově řízený celý kandidátní pilot.
- Vyhodnotit známé účtenky/spotřebu a obsah; nikdy neřešit nejistotu dalším turn/start.
- Samostatně Mac/iPhone dossier, obsahová přejímka, dvě kopie/upload a týdenní aktivace.

### Technický důkaz
- recovery_guide_anchor_full_pilot_20261108.md, *_card_20261108.json a *_offline_20261108.json.
- Celý plán dcfb8b2a…c6f805d, main 6d5b576b, peer 0.163.0 / CLI 0.166.0,
  chatgpt účet; aktuální pricing identity a živý kontext nejsou prokázané.
- Trvalý záznam před thread/turn, raw před přejímkou; structured errors,
  failed/interrupted a willRetry/timeout zachované bez resend. Částečná usage není finální účet.
- 43 nových / 111 cílených testů OK. Plná brána 2 729 OK / 5 skipped; statická brána a git diff --check OK.
  Offline fixture není modelový výsledek. Žádný push/deploy či integrace do main.

## 2026-11-08 11:12 CET — REC-06: celý pilot zastaven po jednom doručeném tahu na nevydané kotvě

### Hotovo
- Přijatá karta 4b22ea9e…4cce1d1 spuštěna jedním run; první tah completed/delivered,
  27 dokumentů a 6 findings. Odhad ze skutečné spotřeby 9,58995 Standard kreditu.
- Přesná diagnostika: covered.d0001 = l131111 pro kořenový AGENTS.md s 26 řádky.
  Z 39 referencí je 38 vydaných; ostatní meze a scope prošly.
- Raw účtenka zachovaná, další modelové tahy ani syntéza nebyly odeslané.

### Rozhodnutí
- Job zůstává attention / accepted=false, přijatých dávek 0. Není to nejisté
  doručení, ale chybná modelová hodnota. Žádný retry, reset, oprava ID či přijetí notes.
- Současné schema hlídá formát ID, nikoli množinu vydaných hodnot; přesný
  resolver chybu odmítl. Malý test ani fixtures nejsou zárukou velké odpovědi.
- Zbývajících 20 plánovaných tahů neodesílat automaticky. Staré joby i plán
  beze změny, žádný kandidát, provozní TXT/iCloud, role, služba, push nebo nasazení.

### Další krok
- Neplaceně zpřísnit výstupní kontrakt na vydaná source/anchor ID, ověřit
  upstream/schema limity a novou režii. Nevymýšlet náhradní řádek a nepřepisovat raw.

### Navrhované další kroky
- Will převezme známou příčinu a uzavřenou účtenku, nikoli pokyn k opakování.
- Offline schema/regrese s touto vadnou odpovědí, přesný resolver nadále povinný.
- Po novém přepočtu určit konkrétní další krok a případný samostatný souhlas.
- Mac/iPhone dossier, celý přijatý návrh, dvě kopie/upload a týdenní aktivace později.

### Technický důkaz
- recovery_guide_anchor_full_pilot_run_20261108.md a *_result_20261108.json.
- Raw 6177159d…505b55a; turn 01a1baa0-3849-7e43-8efe-0760d5fc1204.
- Input 184 414, cached 0, output 1 477 (reasoning subset 189), total 185 891.
  SDK délka 34,567 s, celý job 57,990 s. Findings JSON 721/1000 ref tokenů.
- Kód se neměnil; 111 cílených a 2 729 plných testů / 5 skipped z předchozí etapy.
  Aktuální statická brána a git diff --check OK. Žádný další modelový tah.

## 2026-11-08 11:42 CET — REC-06: přesná doména citací offline ověřena a přepočtena

### Hotovo
- Nový source_citation_index_v1 používá pro každý zdroj hustý index 1…N
  s přesnou immutable vazbou na vydané a povolené lN. Schema váže source_id
  a integer range; celý text včetně necitovatelných řádků zůstává zachovaný.
- Regresní protipříklad 131111 pro AGENTS.md odmítnut už schematem (max21).
  Nezávislý JSON Schema validator ověřil 21 schémat / 8683 doménových probes,
  program 99 874 mapování. 19 nových / 130 cílených testů OK.
- Nový plán a59c80c4…516c070: 531 dokumentů + original, 20+1 fází,
  rezerva 237,43795 / návrh meze 240 Standard kreditů; synthesis input 234859.

### Rozhodnutí
- Jde o offline novou reprezentaci, nikoli opravu raw či přijetí původní
  dávky. Starý job zůstává attention / 9,58995, žádný reset či nový model.
- Přesný resolver, původní quality/budget gate a blokace neschválených
  příkazů/live claims se nemění. Platné ID není záruka věcné správnosti.
- Nový formát není živě ověřený ani zapojený do executor/worker. Neexistuje
  nová exekuční karta či žádost o placení. Provozní TXT/iCloud/role/služby bez změny.

### Další krok
- Explicitně integrovat nový dekodér do samostatného adapteru/workeru,
  připnout novou kartu a po čerstvém přepočtu určit další postup. Původní
  uzavřený slot ani chybný raw výstup nepoužít k automatickému pokračování.

### Navrhované další kroky
- Will přezkoumá izolovaný offline diff, limity a novou reprezentaci.
- Integrace dekodéru a čerstvá exekuční karta, zatím bez modelu.
- Před případným dalším placením posoudit kompatibilitu a využití validních částí známé účtenky.
- Mac/iPhone dossier, celý obsahový návrh, dvě kopie/upload a týdenní aktivace později.

### Technický důkaz
- recovery_guide_anchor_exact_20261108.md, *_plan_20261108.json a *_offline_20261108.json.
- Max schema: 195 properties / 536 enum values / 2846 znaků jmen / depth6 / 17290 B.
- Nové integer bounds/anyOf jsou v dokumentovaném subsetu; skutečný model/peer dosud netestován.
- Plán -6,071 proti dřívější rezervě, nejde o reálnou úsporu či hard billing cap.
- Raw 6177159d…505b55a a pět starých jobů/plánů beze změny; counterexample je pouze fixture.
- Plná brána 2 748 OK / 5 skipped; statická brána a git diff --check OK. Žádný push/deploy nebo integrace do main.

## 2026-11-08 12:14 CET — REC-06: přesný číselný protokol integrován, technická část hotová

### Hotovo
- Samostatný executor/worker zapojují source_citation_index_v1 do všech
  inspect a synthesis fází včetně původního resolveru a quality/budget gate.
  Nový pevný job je oddělený od uzavřeného string-ID pilotu.
- Připravená konkrétní karta 741e71da…492f570, plán 586cdf96…f3a3add:
  celý původní návod + 532 dokumentů aktuálního main6c610287, 20+1 fází,
  Sol/medium/Standard, plán 237,88715 / návrh přijímací meze240 kreditů.
- 46 nových kontraktních testů OK. Úplná fixture přes nový executor/worker
  přijala všech 20 dávek a syntézu, 532 dokumentů přesně jednou, celý original
  v každé fázi a všech 20 findings. Jen syntetický wire, nula modelových volání.
- Status zachoval všechny bajty i mtime; opětovné run/status bez připojení.
  Plná kanonická brána OK: 2 794 testů, 5 přeskočeno (539,094 s).
- Závěrečná statická brána a git diff --check OK; lokální commit,
  bez push/deploy či integrace do main.

### Rozhodnutí
- Pokyn „zapoj a dokonči“ dokončuje technickou integraci; není novým
  finančním souhlasem s náhradou uzavřeného neúspěšného modelového běhu.
- Raw a všech 24 JSON v pěti starých stavech/plánech zůstaly beze změny;
  job attention / 9,58995 / nula přijatých dávek se neobnovuje ani neopravuje.
- Nový job not_started, nula modelových pokusů. Provozní TXT/iCloud,
  role, služby, scheduler, push, deploy a main se tímto krokem nemění.

### Další krok
- Přijmout konkrétní novou kartu a jednou spustit hotový registrovaný
  exact_pilot.run; nejde už o další vývoj adapteru. Bez souhlasu placený běh neodesílat.

### Navrhované další kroky
- Jeden placený celý pilot podle nové karty, pak obsahová přejímka kandidáta.
- Will převezme tento handoff a přesný lokální commit, bez integrace či publikace nyní.
- Mac/iPhone dossier a nové příkazy/live facts zůstávají samostatná doložená přejímka.
- Dvě provozní kopie/upload a týdenní aktivace až podle odpovídajícího zvláštního souhlasu.

### Technický důkaz
- recovery_guide_anchor_exact_execution_20261108.md a execution_plan/card/offline JSON.
- Exact executor/worker mají map/schema/wire SHA, kompletní raw historii,
  marker před send, status/replay bez připojení, žádný reset/resume/retry.
- Syntéza input235090/output32000, inspect300s/synthesis900s, run6900s;
  přijímací meze nejsou tvrdé fakturační/output/časové stropy.
- Provider nového formátu není živě ověřený; platná citace není obsahová pravda.
  Nové příkazy bez allowlist a současné Mac/iPhone facts bez důkazů nepodporované.

## 2026-11-08 12:57 CET — REC-06: 21 tahů doručeno; oddělený redakční návrh připraven

### Hotovo
- Jediný nově schválený pilot karty741e71da dokončil 21/21 tahů,
  všech 20 čtecích dávek přijato. 532 dokumentů přesně jednou, celý original
  v každé fázi; 116 findings, inspect764 referencí, syntéza216 platných citací.
- Odhad ze skutečné usage 174,8297 Standard kreditu / mez240.
  Syntéza686,537s / mez900, ale output34115 / mez32000: formální attention.
- Bez dalšího modelu připraven samostatný redakční návrh 93361B / 47 částí,
  SHA72aaa17b…a9b658f. Nezměněný quality gate prošel, 19 původních bloků
  a všech 216 citací beze změny. Rozpis25 redakčních operací je uložený.

### Rozhodnutí
- Původní job zůstává accepted=false; raw, limit, packet ani attempt se
  nepřepisují. Samostatný upravený pracovní návrh není přijetím původního jobu.
- Další placený běh se neopakuje. Necitovaný disclaimer je jen v raw/review,
  dvě nově odvozené absolutní cesty nejsou přijaté, historické části jsou
  označené přísněji. Pravidla validátoru ani citace se neměnily.
- Během posledního tahu vznikl main9c8584ee; schválený snapshot zůstává6c610287.
  Čtecí přezkum rozdílu je oddělený. Návrh není tvrzení o nejnovějším celém main.
- Provozní TXT/iCloud, role, služby, scheduler, push/deploy ani main Data neměnil.

### Další krok
- Míla a Will obsahově převezmou konkrétní redakční návrh a jeho změnový
  záznam včetně zdrojového rozdílu. Tato přejímka nepotřebuje další model.

### Navrhované další kroky
- Obsahová přejímka doplňků, zejména záloh, dat mimo Git a kompatibility Camina.
- Příští offline kontrakt: evidence podle statusu, serverové zachování original,
  posuzovat souběžné změny odděleně od neměnného čteného snapshotu.
- Po přijetí přesných bajtů a příslušném oprávnění dvě kopie do PythonMF a iCloud Dokumentů.
- Týdenní aktivace až po vlastní přejímce role, aplikací/Macu/iPhonu a rozpočtu.

### Technický důkaz
- recovery_guide_anchor_exact_run_20261108.md, *_run_result_20261108.json,
  *_editorial_review_20261108.json; plný návod jen v soukromé .venv, mimo Git.
- Všech 21 provider schémat nezávisle validních. Původní unverified odstavec
  bez citace neprošel resolverem. Některé další texty vyžadovaly redakci
  kvůli přesným literálům, historickému statusu a false-positive regexům.
- 25 operací =21 textových úprav +3 přísnější stavy +1 přesunutý disclaimer.
  Původní non-whitespace obsah zachovaný celý a ve stejném pořadí.
- Usage input3207934/cached0/output57732, reasoning5290 je subset, total3265666.
  Celý job1566,841s; finalraw6fdad250…c7664e, response df93d3a3…a08e6.
- Pět starých stavů/plánů /24JSON beze změny; dalších24 původních finančních
  artefaktů tohoto jobu má soukromý manifest. Kód beze změny, převzato ověření
  bef32ad2:46 nových /2794 plných testů,5 skipped. Závěrečná statická brána a git diff --check OK.

## 2026-11-08 13:51 CET — Will: převzetí Datova REC-06 balíčku k p+n

### Hotovo
- Převzato všech 13 hotových commitů Data (4e45f2c6 až ff622807). Nové
  izolované čtecí piloty a přesné citace jsou sloučené s aktuálním kalendářem.
- Zachované obě historie dokumentace; kalendářová LL-111/112 zůstávají,
  Datova původní LL-111 až LL-113 jsou v main LL-113 až LL-115.

### Rozhodnutí
- Míla výslovně schválil předání Datovy práce k p+n. Publikuje se kód
  a Git-safe důkazy, nikoli soukromý redakční návrh návodu. Jeho obsahová
  přejímka, provozní TXT/iCloud a pravidelná aktivace zůstávají samostatné.
- Žádný další placený pilot, změna role, plánovače ani opakování starého jobu.
  Datův čistý worktree ff622807 se nemění.

### Další krok
- Registrované Terra p+n proudu project-samantha-infrastructure po úspěšné
  integrační bráně; přesný výsledek určuje účtenka v níže uvedeném logu.

### Navrhované další kroky
- Samostatná obsahová přejímka konkrétního redakčního návrhu bez dalšího modelu.

### Technický důkaz
- Plná integrační brána 3146 testů OK, 31 skipped; statická brána a diff --check OK.
- logs/data_rec06_integration_gate_20261108.log; logs/data_rec06_release_20261108.log;
  logs/data_rec06_final_verified_20261108.log. Záznam vzniká před publikací;
  neprohlašuje předem úspěšné nasazení. Kalendář, centrální role a služby
  nejsou Datovým zdrojovým balíčkem měněné.

## 2026-11-08 14:38 CET — REC: sjednocený aktuální návod místo vrstev doplnění

### Hotovo
- Podle Mílova směru připraven jeden souvislý text17 kapitol,75415B,
  SHA381963c3…82543c8; nový pracovní soubor je také v Downloads.
- Změny jsou přímo v kapitolách, bez bloků DOPLNĚNÍ. Jediné datum v záhlaví:
  Nejnovější update dokumentu z 08112026. Zastaralé ID/statistiky záloh,
  chronologie testů, staré buildy a vzájemně přebíjející instrukce odstraněné.
- Záloha se vybírá podle dokončených manifestů a správné vazby na Camino,
  nikoli podle pevného starého ID. Epochu popisuje skutečný identical_recovery_v1.

### Rozhodnutí
- Jeden aktuální čtenářský návod: další revize přepisují příslušný obsah,
  nevrství dodatky. Historie změn, důkazy a staré verze patří mimo čtenářský text.
- Datum aktualizace není datum zálohy ani důkaz aktuálního nasazení. Neznámé
  nastavení označit konkrétně OVĚŘIT, ne hádat.
- Původní soubory, raw, účtenky a redakční podklad zachované. Bez modelového
  tahu, služby, role, push/deploy nebo zápisu do provozních cílů PythonMF/iCloud.
- Starý75% retenční gate ani uzavřený pilot se nepřepisuje. Pro nový sjednocený
  text se jeho průchod netvrdí; doloženy jsou obsahové oblasti a níže uvedené kontroly.

### Další krok
- Míla čte soubor OBNOVA_SAMANTHY_NOVY_MAC_AKTUALIZOVANY_08112026.txt
  v Downloads jako jedinou aktuální pracovní verzi k obsahové přejímce.

### Navrhované další kroky
- Převzít obsah sjednocených kapitol, zejména výběr záloh a identickou obnovu Camina.
- Budoucí automatický renderer/kontrakt upravit na tento formát s dohledatelnými zdroji.
- Dvě provozní kopie a upload až po odpovídajícím přijetí a oprávnění.
- Aktivace týdenního běhu zůstává samostatnou integrační přejímkou.

### Technický důkaz
- recovery_guide_consolidated_20261108.md a .json; plný text a mapování47
  podkladových částí jsou soukromé, mimo Git.
- 17 kapitol v pořadí,31 odkazovaných projektových cest existuje, bez starých
  snapshotID a vrstev doplnění. Zachovány klíčové datové a bezpečnostní oblasti.
- Python kontrola zálohy beze změny logiky; opraveno jen prezentační odsazení
  heredocu, AST i zsh -n PASS. Příkazy obnovy nebyly spouštěné.
- Downloads kopie má shodný SHA;24 finančních artefaktů pilotu i předchozí
  93361B redakční podklad beze změny. Závěrečná statická brána a git diff --check OK.

## 2026-11-08 15:11 CET — REC: sjednocená forma v každé týdenní revizi

### Hotovo
- Týdenní generátor nyní vyžaduje jediný průběžně aktualizovaný návod.
  Změny patří přímo do kapitol, nikoli do připojovaných doplnění.
- Datum Nejnovější update dokumentu z ddmmyyyy vkládá program; model je
  neurčuje. Původní bloky se zachovají přesně, doloženě přepíší nebo se
  doloženě odstraní pouze zastaralá historická poznámka. Audit je mimo návod.
- Neúplné pokrytí, ztracená ochrana nebo potřebný příkaz, stará snapshot ID,
  zálohovací statistiky a vrstvy dodatků návrh zastaví. Neplatný výsledek
  zůstane attention bez automatického opakování.

### Rozhodnutí
- Mílův pokyn je výchozí kontrakt integrovaného týdenního generátoru,
  nikoli pouze doporučení v dokumentaci. Úplné čtení bez obsahové změny
  může ponechat bloky a aktualizovat datum revize; nejde o nový živý audit.
- Zmrazené jednorázové piloty mají explicitní legacy formát. Žádná automatická
  detekce či fallback na starý formát v týdenní větvi, žádné otevření starého jobu.
- Obsahová přejímka zůstává nutná. Tento krok neaktivuje službu ani roli,
  nepublikuje TXT do PythonMF/iCloud a nevolá model.

### Další krok
- Will převezme lokální změnu formátu do navazující integrace týdenního běhu;
  propojení s produkčním adapterem a writerem musí zachovat tento kontrakt.

### Navrhované další kroky
- Převzít již dodaný sjednocený čtenářský návrh z Downloads.
- Při integraci předat poslední přijatý návod, důkazy a trusted datum, nikoli
  znovu původní historickou verzi; writer přijme přesné ověřené bajty.
- Dvě provozní kopie a upload ověřit samostatně.
- Týdenní aktivace, role a rozpočet zůstávají samostatnou přejímkou.

### Technický důkaz
- 30 nových kontraktních testů; cílená kompatibilní sada 153 PASS.
- Plná projektová brána 2 824 testů OK, 5 skipped; závěrečná statická brána a git diff --check OK.
- Skutečný návod 75 415 B: dvě offline revize 15./22.11., 17 kapitol a všech 340
  bloků zachovaných, jediné nové datum, nezávislá JSON Schema validace PASS.
  Jde o simulaci formátu, nikoli dva skutečné týdny/modelové čtení dokumentace.
- Původních 24 finančních artefaktů SHA shodných, placený job nadále attention.
  Podrobnosti recovery_guide_weekly_consolidation_20261108.md a .json.

## 2026-11-08 15:35 CET — REC: sjednocený návod zapojený do běhové cesty

### Hotovo
- Generátor je propojený s plánovačem, obsahovou přejímkou a dvěma cílovými
  kopiemi. Další týden čte poslední přijatý návod, ne původní historickou verzi.
- Běhové run/tick používají tento řadič. Bez samostatné privátní aktivace
  zůstávají inertní. Status nevytváří stav, tokenizer, socket ani modelový tah.
- Neplacený průchod produkční větví kódu ve dvou týdnech skončil dvěma
  shodnými kopiemi; SHA druhého vstupu je SHA prvního přijatého výsledku.

### Rozhodnutí
- Míla schválil integraci do běhu. Sjednocený formát je povinný také na
  produkční přejímací hranici, bez legacy fallbacku. Zmrazené piloty zůstávají.
- Přenos přijatých bajtů po výpadku pokračuje bez modelu i bez
  dostupného App Serveru/tokenizeru. Neznámý výsledek
  analýzy zastaví i další týdny; ruční změna kopií se nesmí přepsat návratem
  ke starému originálu. Změněná aktivační politika zastaví nedokončený job.
- Vývoj neaktivuje službu ani roli a není schválením nové ceny/modelového
  běhu. Skutečná aktivační konfigurace ve worktree nevznikla, provozní TXT
  ani Downloads se neměnily. Bez push, deploy nebo restartu.

### Další krok
- Will převezme lokální změnu; další provozní krok je samostatná aktivace
  konkrétní role/plánu/rozpočtu a prvních přijatých bajtů, nikoli další psaní propojení.

### Navrhované další kroky
- Převzít čtenářský návrh z Downloads a konkrétní aplikační přejímací podklady.
- Před aktivací změřit aktuální nový týdenní request/schema, potvrdit
  cenovou rezervu, kontext, tokenizer a schválenou centrální roli.
- Po odpovídajícím oprávnění provozně ověřit dvě cílové kopie a iCloud upload.
- Týdenní službu a skutečný iPhone převzít odděleně od lokálních testů.

### Technický důkaz
- 42 nových testů včetně přidané kontrolní zkoušky registru oprávnění;
  272 cílených testů před závěrečnou úpravou registru PASS.
- plná brána 2 863 testů OK (5 skipped); závěrečná cílená regrese 161 testů OK.
- Dva týdny přes skutečný plánovač/řadič/přejímku/writer, ale fake model a
  dočasné cíle; čtyři stub volání, nula modelových tahů nebo provozních zápisů.
- Testy výpadku mezi kopiemi, pending iCloud, restartu, neznámého doručení,
  změny vstupů/konfigurace a explicitního Standard/read-only bez reuse vlákna.
- Původních 48 JSON účtenek/plánů/raw čtecích pilotů SHA shodných.
  Podrobnosti recovery_guide_runtime_integration_20261108.md a .json.

## 2026-11-08 16:45 CET — REC: aktivační balíček připraven, čeká přesná globální brzda

### Hotovo
- Míla požádal o aktivaci a potvrdil dvě místa: interní PythonMF a iCloud
  Dokumenty. Připraven konkrétní neměnný balíček770a11bf…32cb6: roli,
  počáteční návod, cíle, politiku automatického ukládání a jediný LaunchAgent.
- Opraveny mezery odhalené při předaktivační kontrole: dokumentace se čte
  z aktuálního main přes Git objekty, po kontrolách může publikovat přijatá
  automatická politika; globální Fast se nemění, každý tah má Standard.
- Neplaceně změřeno547 zdrojů/15 tahů/rezerva193,42345 kreditu. Návrh meze
  200 na běh a1000 měsíčně, první slot15.11.2026 od09:00 Europe/Prague.

### Rozhodnutí
- Pokyn Aktivuj povoluje přípravu a dvě cílová místa. Rozpočtová/publikační
  politika je nyní konkrétní návrh k potvrzení; nikdy nebyla automaticky
  prohlášena za přijatou. Skutečná activation.json, role a služba se nemění.
- Instalace LaunchAgentu je systémová konfigurace mimo projekt. Místní
  global_safety_brake.md pro ni výslovně vyžaduje přesnou větu; staré souhlasy
  k jiným akcím se nepřenášejí. Finální aktivace čeká na tuto větu pro tento balíček.
- Základní návod se uloží bez modelu; další týdny automaticky po úspěšném
  gate. Neověřená zařízení/nastavení se neprohlašují za ověřená. Při nejistotě
  zůstanou staré kopie a pending job; žádné automatické opakování modelu.

### Další krok
- Míla potvrdí konkrétní návrh a přesnou globální brzdu; pak trusted
  recovery_guide_activation.activate s otiskem balíčku jednou dokončí roli,
  obě počáteční kopie/upload a načtení jediného LaunchAgentu. Žádný model dnes.

### Navrhované další kroky
- Po potvrzení ověřit dvě SHA a skutečný iCloud upload, potom stav LaunchAgentu.
- První plánovanou revizi15.11. převzít podle účtenky a ověřit otevření TXT na iPhonu.
- Při jiné potřebě rozpočtu/termínu upravit návrh před aktivací, ne potichu zvýšit limity.
- Willovo případné pozdější převzetí do main zachová proběhlé sloty a privátní stav.

### Technický důkaz
- 206 cílených testů PASS; plná brána 2 882 testů OK (5 skipped); závěrečná statická brána a git diff --check OK.
- 8 nových testů aktivační hranice včetně chybné fráze, cizí změny souboru,
  pending iCloud, opakovaného dokončení a nejistého launchctl bez druhého bootstrap.
- Source/main a automatická politika mají další regrese v runtime sadě;
  celkem50 runtime testů. Původní uzavřené piloty se neotevírají.
- Živě pouze čtecí audit: peer0.163.0, CLI0.166.0, dostupný Sol/medium,
  ChatGPT účet; macOS15.8.2; iCloud cílová složka ubiquitous/uploaded.
  Nejde o upload dosud neexistujícího cílového TXT nebo fyzickou přejímku iPhonu.
- Oba cílové TXT, aktivační konfigurace a LaunchAgent zatím nevytvořené.
  Podrobnosti recovery_guide_activation_ready_20261108.md a .json.

## 2026-11-08 17:07 CET — REC: týdenní správce aktivní, dvě kopie a upload ověřené

### Hotovo
- Po aktuální přesné globální brzdě aktivovaný Sol/medium Standard a jediný
  LaunchAgent com.samantha.recovery-guide. První skutečný tick skončil
  not_due/model_calls0, launchd last exit0 a přesné argumenty ověřené.
- OBNOVA_SAMANTHY_NOVY_MAC.txt uložený v interním PythonMF i iCloud
  Dokumentech. Obě kopie75448B/SHAf8c29729…605c4e, Foundation uploaded=true,
  uploading=false, upload_error=false. Staré Desktop/root-iCloud kopie zachované.
- První revize15.11.2026 od09:00 Europe/Prague, dále týdně. Rozpočtová
  kontrola200/běh1000/měsíc, max20 tahů/2400s. Dnes nula placených tahů.

### Rozhodnutí
- Míla výslovně přijal konkrétní plán i aktuální globální brzdu pro tuto
  aktivaci. Automatická politika po úspěšných kontrolách předává stejný
  kandidát do obou kopií; nejistota nepovoluje další model ani přepsání ruční změny.
- Při prvním uložení odhalen falešný missing_topic outside_git: původní text
  výslovně uvádí, že GitHub clone nezíská .env a ignorovaná soukromá data.
  Integrovaný gate nyní rozpozná i tuto přesnou formulaci; legacy gate beze změny.
- Oprava proběhla prokazatelně před přijetím publikace/launch/modelu. Původní
  balíček770a11bf zachovaný, nová revize9a8fb9f9 změnila pouze otisk opraveného
  validatoru; obsah/SHA, konfigurace, termín, role, rozpočty a cíle stejné.
- Jiné role se nezměnily, globální Fast zachovaný; žádný restart Codexu/Cockpitu,
  push/deploy nebo zásah do Willovy pracovní kopie. Notifikační karta vyčištěná.

### Další krok
- Míla otevře OBNOVA_SAMANTHY_NOVY_MAC.txt v iCloud Drive → Dokumenty
  na iPhonu; fyzická přejímka se nedovozuje z potvrzeného serverového uploadu.

### Navrhované další kroky
- Po prvním slotu15.11. ověřit modelovou účtenku, pokrytí zdrojů a nové dvě SHA.
- Při attention zachovat původní slot a známé účtenky; nespouštět model znovu.
- Při budoucím převzetí do main zachovat aktivní privátní stav a historii slotů.

### Technický důkaz
- recovery_guide_activation_live_20261108.md a .json; privátní post-activation
  audit a immutable prelaunch-quality-repair ve vlastní .venv.
- 166 cílených testů PASS včetně dvojice regresí pro nový slovní obrat a
  skutečně chybějící varování; legacy očekávání zachované. Závěrečná statická
  brána a git diff --check OK; plný základ převzatý2882 testů/5 skipped.
- Všechny aktuální readiness závislosti true v čtecím auditu; nový provider
  tah se dnes nekonal. Fyzický iPhone a první placený týdenní slot teprve přijdou.


### Stav doložený Datou před integrací (2026-11-08 17:07 CET)

## 2026-11-08 17:07 CET — REC: týdenní správce aktivní, dvě kopie a upload ověřené

### Hotovo
- Po aktuální přesné globální brzdě aktivovaný Sol/medium Standard a jediný
  LaunchAgent com.samantha.recovery-guide. První skutečný tick skončil
  not_due/model_calls0, launchd last exit0 a přesné argumenty ověřené.
- OBNOVA_SAMANTHY_NOVY_MAC.txt uložený v interním PythonMF i iCloud
  Dokumentech. Obě kopie75448B/SHAf8c29729…605c4e, Foundation uploaded=true,
  uploading=false, upload_error=false. Staré Desktop/root-iCloud kopie zachované.
- První revize15.11.2026 od09:00 Europe/Prague, dále týdně. Rozpočtová
  kontrola200/běh1000/měsíc, max20 tahů/2400s. Dnes nula placených tahů.

### Rozhodnutí
- Míla výslovně přijal konkrétní plán i aktuální globální brzdu pro tuto
  aktivaci. Automatická politika po úspěšných kontrolách předává stejný
  kandidát do obou kopií; nejistota nepovoluje další model ani přepsání ruční změny.
- Při prvním uložení odhalen falešný missing_topic outside_git: původní text
  výslovně uvádí, že GitHub clone nezíská .env a ignorovaná soukromá data.
  Integrovaný gate nyní rozpozná i tuto přesnou formulaci; legacy gate beze změny.
- Oprava proběhla prokazatelně před přijetím publikace/launch/modelu. Původní
  balíček770a11bf zachovaný, nová revize9a8fb9f9 změnila pouze otisk opraveného
  validatoru; obsah/SHA, konfigurace, termín, role, rozpočty a cíle stejné.
- Jiné role se nezměnily, globální Fast zachovaný; žádný restart Codexu/Cockpitu,
  push/deploy nebo zásah do Willovy pracovní kopie. Notifikační karta vyčištěná.

### Další krok
- Míla otevře OBNOVA_SAMANTHY_NOVY_MAC.txt v iCloud Drive → Dokumenty
  na iPhonu; fyzická přejímka se nedovozuje z potvrzeného serverového uploadu.

### Navrhované další kroky
- Po prvním slotu15.11. ověřit modelovou účtenku, pokrytí zdrojů a nové dvě SHA.
- Při attention zachovat původní slot a známé účtenky; nespouštět model znovu.
- Při budoucím převzetí do main zachovat aktivní privátní stav a historii slotů.

### Technický důkaz
- recovery_guide_activation_live_20261108.md a .json; privátní post-activation
  audit a immutable prelaunch-quality-repair ve vlastní .venv.
- 166 cílených testů PASS včetně dvojice regresí pro nový slovní obrat a
  skutečně chybějící varování; legacy očekávání zachované. Závěrečná statická
  brána a git diff --check OK; plný základ převzatý2882 testů/5 skipped.
- Všechny aktuální readiness závislosti true v čtecím auditu; nový provider
  tah se dnes nekonal. Fyzický iPhone a první placený týdenní slot teprve přijdou.

## 2026-11-08 20:51 CET — Will: lokální převzetí pěti dokončených Datových commitů

### Hotovo
- Do main převzatý sjednocený generátor a běhová/aktivační cesta z eb97d138,
  c3070c97, 4e4e4de2, b55f2251 a e5305fcc. Novější kalendář a Ateliér zachované.
- Konflikt rolí vyřešen sjednocením: původní role main jsou beze změny,
  přibývá již Datou přijatá recovery_document_maintainer; parser ji již zná.
- Zachované obě dokumentační historie. Nové Datovy dodatky k LL-113 jsou
  v main odkázané na odpovídající LL-115; kalendářové LL-116/117 zachované.

### Rozhodnutí
- Míla schválil místní převzetí commitů. Tento krok nepovoluje push/nasazení,
  nový modelový běh ani přesun aktivní služby či soukromého stavu z Data worktree.
- Čtecí audit před integrací potvrdil jediný načtený LaunchAgent, přesné
  argumenty a last exit0. Běhový kód a aktivace dál zůstávají ve vlastním worktree.
- Aktivační důkaz z 17:07 je historický; první placený slot a fyzický iPhone
  se nepovažují za ověřené. Status bez jobu vrací not_configured i při existující
  aktivaci; samostatně bylo ověřeno activation_required=false.

### Další krok
- Míla otevře obnovovací TXT v iCloud Dokumentech na iPhonu; první slot 15.11. ověřit samostatně.

### Navrhované další kroky
- Míla otevře obnovovací TXT v iCloud Dokumentech na iPhonu.
- Po prvním slotu 15.11.2026 od09:00 ověřit původní účtenku bez retry modelu.
- Push a nasazení pouze samostatným schváleným p+n.

### Technický důkaz
- Před integrací main847a9de0 a Datae5305fcc, obě kopie čisté.
- Souhrn a výsledky ověření: reports/data_weekly_recovery_integration_20261108.md;
  logs/data_weekly_recovery_full_gate_v2_20261108.log. Plná brána 3289 testů OK (31 skipped), 479,781 s; cílená oprava 48/48 PASS.

Integrační kontrola: první plná brána dokončila3289 testů (31 skip), jediná
chyba byla historické assertNotIn vůči skutečné centrální konfiguraci po již
přijaté Datově aktivaci. Test nyní ověřuje odmítnutí chybějící role a nulový
zápis na vlastní neaktivní fixture; současně načte všechny skutečně schválené
role a ověří nezměněné bajty konfigurace. Produkční kód ani role se touto
opravou nemění. Důkaz původního selhání zůstává v
logs/data_weekly_recovery_full_gate_20261108.log; cílená oprava v
logs/data_weekly_recovery_targeted_fix_20261108.log. Druhá plná brána 3289 testů OK (31 skipped), 479,781 s. Data head/worktree, 16 runtime souborů i plist na konci shodné s počátečními otisky.


## 2026-11-13 09:28 CET — Místní dohled nad agenty

Hotovo: Lokálně připravený deterministický dohlížitel pošty, Cockpitu,
App Serveru, autosave a SSD, s přehledem Servis → Provoz. Čerstvý heartbeat
nepředstírá úplný poštovní scan; starý snímek je neověřený. Trvalé incidenty,
sdružená oznámení, rezervace před send a žádné automatické opakování nejistoty.

Rozhodnutí: Míla výslovně zadal vývoj navrženého dohlížitele. Adam vyvíjí
a ověřuje jádro s persistencí a oznámeními. Pravidelná služba i upozornění
zůstávají vypnuté; systémová aktivace, p+n a vnější hlídač jsou zvlášť.
Žádný restart či opakování sledované práce, žádná změna modelových rolí.

Další krok: Dokončit plnou bránu a lokální checkpoint. Následně předložit
konkrétní vydání/aktivaci; potřebná jsou dvě vlastní Pushcut oznámení.
Navrhované další kroky: Později ScienceNews a další plánované agenty, poté
nezávislý vnější provozní signál Macu. Nepřebírat soukromý stav Data worktree.

Technický důkaz:63 integračních a65 frontend/HTTP PASS, překrývající se sady;
jednorázový živý vzorek v oddělené privátní složce pošta/Cockpit/AppServer/
autosave ok, SSD warning. configured=false/notifications=false, bez modelu
a ostrého send. Plná brána ještě probíhá. Podrobnosti
reports/agent_supervisor_20261113.md a technical/agent_supervisor.md.


## 2026-11-13 09:42 CET — První dohlížitel lokálně dokončený

Hotovo: Místní dohled pěti provozních oblastí a čtecí přehled v Servisu jsou
připravené k samostatnému vydání. Čerstvý heartbeat neznamená hotový scan;
rozběhnutí práce neuzavírá incident před skutečným úspěchem. Trvalé sdružené
Pushcut rezervace nevytvářejí resend po nejistotě, pádu nebo chybě persist.

Rozhodnutí: Žádná změna rozsahu původního výslovného vývoje. Bez p+n,
instalace do LaunchAgents, aktivace dohledu nebo ostrého Pushcutu. Produkční
namespace ani plist dohlížitele nevznikly. Externí hlídač Macu nenastavený.

Další krok: Samostatně odsouhlasené p+n a následně schválení konkrétní
instalace přes globální brzdu a dvou vlastních Pushcut oznámení.
Navrhované další kroky: Ostrý výpadek/obnova a iPhone přejímka; později
ScienceNews, další plánované agenty a nezávislý vnější dohled nad Macem.

Technický důkaz: Finální plná brána3760 testů OK (31 skip), samotné testy
521,429 s; logs/agent_supervisor_full_gate_final_20261113.log. Finální
cílená sada65 PASS; původní frontend/HTTP65 PASS, následná plná brána
kryje i dva doplněné regresní scénáře. Skutečný headless viewport390/1280
bez vodorovného přetékání, vždy5 řádků. Jednorázové živé sondy bez modelu
a oznámení: pošta/Cockpit/AppServer/autosave ok, SSD warning. Sedm finálních
otisků zdrojů shodných s přejímací sadou. Podrobná účtenka reportu a návod:
reports/agent_supervisor_20261113.md, technical/agent_supervisor.md.


## 2026-11-13 10:01 CET — Dohlížitel vydaný, aktivace otevřená

Hotovo: Přehled dohlížitele je nasazený v Cockpitu; živá stránka přesně
odpovídá schválenému zdroji a nový čtecí endpoint vrací HTTP200.

Rozhodnutí: Míla výslovně schválil p+n. Registrovaný vykonavatel dokončil
vydání dvou čekajících commitů. Instalace pravidelné služby, její aktivace
a ostrá oznámení tím nebyly schválené ani provedené.

Další krok: Schválit konkrétní instalaci přes globální brzdu a připravit
dvě vlastní Pushcut oznámení pro problém a obnovu.
Navrhované další kroky: Skutečný výpadek/obnova, fyzická iPhone přejímka
a nezávislý vnější dohled nad Macem.

Technický důkaz: Účtenka f414b8d3c33e18033b65f00375a40559 completed,
push/deploy confirmed, head fb062e342651348ed9c5f0b66bc8cdb5a5641cee,
code stamp c229748ea6bbfc98. Plná publikační brána3760 testů PASS/594,7s,
smoke5/5, protected_services_unchanged=true. Nativní Adam jednou ověřil
živé health200, HTML SHA2562800ddb7385a1915ceecc03132a0bd73177b14efb95acfddc0c639880ff5aa4e
shodné se zdrojem a status200 configured=false/notifications_enabled=false.
Produkční namespace a vlastní plist neexistují; vnější hlídač nenastavený.
returned_to_adam=false označuje portálový příznak; nativní převzetí dokončené,
není důvodem opakování. Tento závěrečný zápis je lokální pro příští balíček.


## 2026-11-13 10:09 CET — Pravidelný dohled nainstalovaný

Hotovo: Dohlížitel běží jako vlastní dvouminutová služba. První skutečný
automatický snímek ukázal poštu, Cockpit, App Server a autosave v pořádku;
SSD hlásí méně než30 GiB volného místa.

Rozhodnutí: Míla výslovně zadal instalaci a dvě Pushcut oznámení, poté
potvrdil přesnou globální větu pro vlastní LaunchAgent. Nainstalovaný byl
jen předložený manifest; sledované služby se nerestartovaly. Pushcut zůstává
vypnutý, dokud nebudou předané dva nové vlastní webhooky.

Další krok: Připojit SamanthaDohledProblem a SamanthaDohledObnova přes
soukromé předání Copy URL; první URL čeká na potvrzení připravené schránky.
Navrhované další kroky: Skutečné doručení/klepnutí na iPhonu a později
nezávislý vnější dohled nad Macem.

Technický důkaz: Vlastní com.miloslavfalta.samantha.agent-supervisor,
installed/owned/loaded=true, installation_state=installed. Schválený digest
b0f33b14b89b03131764849f8fddb9d655e8049a01de891032b703f3852020b4.
První scheduled last_run_at2026-11-13T09:09:00.278566+00:00,
configured=true, worker_recent=true, notifications_enabled=false;
živý GET /api/agent-supervisor/status HTTP200. Privátní účtenka
agent_supervisor_setup_20261113/installation_acceptance.json,
config/state mají oprávnění0600. Žádné ostré oznámení nebylo odeslané.
Vnější hlídač nenastavený. Provozní instalace nevyžaduje nové p+n;
následný dokumentační zápis zůstane lokální pro příští balíček.


## 2026-11-13 10:33 CET — Pushcut připojený a zapnutý

Hotovo: Pravidelný dohled má zapnutá dvě samostatná oznámení. První
skutečné varování kvůli SSD automaticky odeslal a Pushcut ho přijal.
Pošta, Cockpit, App Server i autosave jsou podle posledního snímku v pořádku.

Rozhodnutí: Pokračování původně schválené instalace a nastavení Pushcutu.
URL problému soukromě převzatá ze schránky, URL obnovy sestavená pro tentýž
účet z přesného zadaného názvu SamanthaDohledObnova podle oficiálního formátu
Pushcutu. Druhý clipboard přenos se nepodařil; nepředstíráme jeho úspěch.
Webhooky se nevypisují a neukládají do Gitu. E-mailové nastavení se nemění.

Další krok: Míla potvrdí skutečné doručení a zvuk na iPhonu; zkontroluje
Default Action obou oznámení na URL Servisu podle připraveného TXT.
Navrhované další kroky: Ověřit oznámení skutečné obnovy a později nezávislý
vnější dohled nad Macem. Falešná obnova ani další testovací POST nevznikly.

Technický důkaz: Živý GET status HTTP200, configured=true,
notifications_enabled=true, worker_recent=true; scheduled09:32:01 UTC.
Notification_counts accepted1, pending/rejected/delivery_unknown0.
Záznam patří skutečnému storage_low incidentu; jiné služby ok. Vlastní služba
installed/owned/loaded=true. Privátní notification_activation.json a
notification_acceptance.json ve složce agent_supervisor_setup_20261113;
config i hooks mají0600. Obnova je nakonfigurovaná, její HTTP přijetí ani
fyzické doručení zatím ověřené nejsou. Vnější hlídač nenastavený.
Zdroj formátu https://www.pushcut.io/support/notifications .
Provozní konfigurace nevyžaduje další p+n; tento zápis je lokální pro příští balíček.


## 2026-11-13 10:59 CET — Doručení varování a přístup do přehledu potvrzené

Hotovo: Míla potvrdil doručení upozornění na iPhone a přístup do Servisu;
našel přehled Dohled nad agenty v Provozu. Po doplnění Default Action je
cesta do přehledu uživatelsky ověřená. Aktuální služba i oznámení běží.

Rozhodnutí: Na výslovnou žádost po zavření přes Dismiss odešlo právě jedno
nové upozornění. Má vlastní trvalou privátní testovací účtenku; původní
incident ani jeho odeslání se nerestartovaly. Žádné další p+n či systémová změna.

Další krok: Místní Test Notification u SamanthaDohledObnova a potvrzení
doručení a otevření Servisu; potom zbývá skutečný přechod incidentu do obnovy.
Navrhované další kroky: Nezávislý vnější dohled nad Macem. Nedostatek místa
na SSD řešit zvlášť; žádný úklid není schválený. Zvuk nebyl výslovně potvrzený.

Technický důkaz: Čerstvý scheduled snímek09:56:55 UTC, worker_recent=true,
notifications_enabled=true, vlastní služba installed/owned/loaded=true.
Pošta/Cockpit/AppServer/autosave ok, SSD storage_low. Automatické accepted1
beze změny i po dalších cyklech, rejected/delivery_unknown/pending0.
Samostatná žádost manual_problem_repeat_after_dismiss_01.json accepted,
obsahuje rezervaci před send; není druhým automatickým incidentem.
Privátní iphone_acceptance.json obsahuje jen redigované příznaky přejímky.
Obnova dosud neodeslaná; vnější hlídač nenastavený. Závěrečný zápis je lokální.


## 2026-11-13 11:09 CET — Místní test oznámení obnovy potvrzený

Hotovo: Míla potvrdil funkční Test Notification u oznámení obnovy po
výzvě ověřit zvuk a otevření Servisu. Doručení skutečného varování a cesta
k přehledu jsou také potvrzené. První místní dohled je zapnutý pro běžný provoz.

Rozhodnutí: Žádné nové provozní změny; potvrzená přejímka se pouze zapisuje.
Dohlížitel a dvě oznámení zůstávají aktivní. Lokální test na telefonu není
HTTP doručení obnovy ze služby ani skutečný přechod incidentu do zdravého stavu.

Další krok: Při skutečné nápravě incidentu ověřit jediné automatické
obnovovací oznámení; předchozí problém se znovu neodesílá.
Navrhované další kroky: Nezávislý vnější hlídač celého Macu. Nedostatek SSD
řešit samostatně, žádný úklid není schválený.

Technický důkaz: Uživatelské potvrzení místního testu po pokynech
SamanthaDohledObnova → Test Notification, zvuk a otevření Servisu.
Živý GET HTTP200, configured/notifications_enabled/worker_recent=true,
last_run_at 2026-11-13T10:09:18.053211+00:00; automatické počty {"pending": 0, "accepted": 1, "rejected": 0, "delivery_unknown": 0, "superseded": 0}.
Privátní iphone_acceptance.json a final_runtime_acceptance.json obsahují
jen příznaky a redigovaný stav. Skutečná automatická obnova a vnější hlídač
zůstávají otevřené. Žádný další POST, restart, instalace ani p+n neproběhly.


## 2026-11-13 12:04 CET — Skutečná automatická obnova přijatá i na iPhonu

Hotovo: Po uživatelem provedeném uvolnění SSD dohlížitel automaticky
uzavřel skutečný incident a poslal právě jedno oznámení obnovy. Pushcut ho
přijal a Míla potvrdil doručení na telefon. Celý skutečný cyklus varování
→ náprava → automatická obnova je tím přijatý.

Rozhodnutí: Míla další úklid výslovně odložil; Adam nic nemaže ani
nepřesouvá. Pravidelný dohled a obě oznámení zůstávají aktivní, bez nového p+n.

Další krok: Běžný provoz místního dohlížitele.
Navrhované další kroky: Nezávislé vnější hlídání výpadku celého Macu je
samostatný budoucí úkol. Další úklid SSD se nyní neprovádí.

Technický důkaz: Jediný skutečný storage incident otevřen09:09:00 UTC,
varování accepted09:32:01 UTC, uzavřen a obnova accepted10:32:58 UTC.
Obě události mají stejnou incidentní identitu, automatické accepted2,
pending/rejected/delivery_unknown0. Po uvolnění skutečně změřeno přibližně
30,12 GiB volných; původně26,44 GiB. Privátní automatic_recovery_acceptance.json
obsahuje obě API účtenky a potvrzení iPhonu. Žádná simulace zdravého stavu,
ruční recovery POST, restart nebo změna prahu. Vnější hlídač nenastavený.


## 2026-11-14 07:52 CET — Oprava nočních hlášek dohlížitele

Hotovo: Pošta má noční okno před heartbeatem. DarkWake/spánek/nejistý
power stav pozastaví oznámení; po probuzení5min, pro autosave až15min.
Nová závada vyžaduje potvrzení další kontrolou, krátký výpadek bez poplachu.
Spánek nemění otevřený incident na obnovený; nejisté doručení se neopakuje.

Rozhodnutí: Míla výslovně schválil opravu i Terra p+n. Vlastní izolovaný
worktree a jeden commit na main; žádné změny LaunchAgentu/Pushcut nastavení,
pošty, Camina či autosave. Vnější dohled se neaktivuje.

Technický důkaz:71 cílených a Node PASS, čtecí OS sonda PASS.
Plná brána 3876 testů/31 skip v izolaci (668.4s): pouze1 chyba nezměněného recovery CLI bootstrapu mimo kanonický projekt; stejný test v kanonickém prostředí PASS. Nové testy dohledu PASS; úplná kanonická publikační brána následuje u Terry. Report agent_supervisor_sleep_fix_20261114.md.
Provozní účtenka po již schváleném vydání bude mimo Git
v logs/agent_supervisor_sleep_release_20261114.log.

Další krok: Jediné registrované Terra p+n a ověření živého scheduled tiku;
potom přejímka další skutečné noci. Nic uměle neuspávat ani nepřesílat.


## 2026-11-15 10:34 CET — Úklid SSD a ověřená šifrovaná záloha

Hotovo: SSD skutečně +12,66 GiB, schválených osm kopií a18 autosave souborů
odstraněno po zachování potřebných souborů. Recovery `20261115_100224` a
Camino `20261115_102018-a9791da6` ověřené; služby opět zdravé.

Rozhodnutí: Míla výslovně schválil rozsah úklidu globální brzdou a navazující
recovery zálohu. Zachované aktivní worktrees, větve a starší snapshoty.
Atomicky oddělena pouze evidence nového snapshotu, aby dokončení nepřepsalo staré hardlinky.

Další krok: Před další zálohou trvale opravit atomické nahrazení cíle activity_state.

Navrhované další kroky: Úplná instalace a přejímka náhradního Macu zůstává samostatná;
dřívější fyzická přejímka dohlížitele/recovery návodu se tímto neuzavírá.

Technický důkaz:139871 souborů/0 skipped; čtyři DB,316 originálů; pět SHA
shod, čtyři skutečné obnovy a Git connectivity PASS.33 starých evidenčních souborů
SHA/mtime před/po stejné. Současný0601ecba měnil jen memory; výchozí2779af14
a novější Git zaznamenané odděleně, žádný atomický obraz všech souborů se netvrdí.
Report s bezpečnými čísly ssd_cleanup_backup_20261115.md; soukromé účtenky mimo Git.


## 2026-11-15 11:18 CET — Trvalá atomická evidence zálohy

Hotovo: Příští místní záloha uloží novou evidenci atomicky, starší sdílené
kopie zůstanou beze změny. Zachované časy/režim a úplný soubor při selhání.

Rozhodnutí: Míla schválil opravu pokynem warp5 po vysvětlení rozsahu.
Malou kritickou změnu provedl hlavní Adam existujícím atomickým helperem.
Příští CLI načte nový kód z main; ostrá záloha ani runtime deploy nebyly součástí kroku.

Další krok: Při příští pravidelné recovery převzít skutečnou účtenku nové verze.

Navrhované další kroky: Dřívější fyzické přejímky a vnější dohled zůstávají
samostatně. Předchozí recovery20261115_100224 je dále platná.

Technický důkaz: Dvě nové regrese skutečného run_backup nejprve FAIL,
poté PASS. 43 cílených testů PASS. Plná kanonická brána 3940 testů,
0 chyb, 31 SKIP / 780.013 s jednotková část; 2/2 zdrojových otisků shodných.
Jen dočasné syntetické soubory, žádný přístup k externímu disku.
Report backup_activity_atomic_20261115.md a privátní log/časování/manifest.


## 2026-11-15 11:55 CET — Potřebné kontroly bez opakování stejného kódu

Hotovo: Jediná místní programová politika propojuje terminál, checkpoint,
GitHub batch, Lunu a deploy. Převzetí podepsané účtenky ověřuje skutečné bajty,
prostředí a24h základ; pevně známé změny mají své testy, ostatní plnou sadu.
Dopis checkpointových dokumentů sám neopakuje již ověřený kód.

Rozhodnutí: Míla výslovně schválil implementaci po vysvětlení nepřiměřené
doby p+n. Model nemůže vybrat rychlý režim; nemění se oprávnění k publikaci,
smoke ani kontrola chráněných služeb. Klíč/účtenky zůstávají v Git metadatech.

Další krok: Samostatně autorizované p+n nového backendu a převzetí skutečné
úspory celého vydání. Místní kód sám nemění již běžící Cockpit.

Navrhované další kroky: Po měření zvážit dlouhé syntetické Git fixture a
oddělení médií od kódu. Přesuny médií/historie ani nový ostrý backup se neprovádějí.

Technický důkaz: Regrese podpisu, expirace, prostředí, obsahové změny, souběhu,
starého modulu/skip přepínače, checkpointových dokumentů a worker/UI PASS.
Závěrečná plná brána této workflow změny je povinná před lokálním commitem;
její skutečné počty, čas a měření reuse obsahuje pouze soukromá
data/private/validation_policy_20261115/completion.json a podepsaná účtenka.
Report validation_policy_20261115.md vysvětluje proč se tento verzovaný zápis
po bráně nemění. Bez jejího skutečného PASS se krok neuzavírá.


## 2026-11-15 14:48 CET — Potřebné doménové testy místo celé sady při každé opravě

Hotovo: Existující kalendářový zapisovač má282 potřebných testů a celý
ověřovací běh56,874s, přibližně11× rychleji než poslední plná brána.
Společný základ a všechny kalendářové bezpečnostní/recovery scénáře zůstávají.
Git testy mají nezávislé kopie jednou vytvořené šablony; soukromá data nejsou sdílená.

Rozhodnutí: Míla schválil doménové balíčky/závislosti, denní plnou CI regresi
a zrychlení Git fixture pokynem OK, jdi na to. Neznámé/shared kritické zásahy,
nové spustitelné soubory a samotná politika zůstávají plné. Počet testů není
bezpečnostní strop. Zachovaný podpis, přesné vstupy a24h plný místní základ;
CI není místní publikační účtenka. Jeden křehký hash test nahrazen existující
funkční kompoziční kontrolou, další testovací soubory se nemažou.

Další krok: Samostatně autorizované p+n nového backendu; noční CI až po pushi.
Navrhované další kroky: Po skutečném vydání převzít délku doménového p+n.
Další slučování testů pouze při doložené duplicitě; média/historie se nepřesouvají.

Technický důkaz:94 cílených PASS, kalendář282/0 chyb/0 skip,39,283s unit,
56,874s celkem;112 Git/checkpoint/release PASS /120,044s. Čtyři původně
nejdražší Git moduly nyní106,396s proti historickým190,805s (odlišný běh,
nikoli řízený A/B). Přímé měření přípravy osmi fixture je v soukromé
fixture_setup_comparison.json. Regrese pokrývají relative/reverse importy,
neznámé/dynamické vazby, změnu fixture, stale mapu/registr, obsahové změny při
stejném mtime, celý CI diff/mělký checkout a zákaz nového kódu přes scope cache.
Závěrečná povinná plná brána této změny pravidel, skutečný počet a nezměněné
finální otisky jsou pouze v data/private/validation_domains_20261115/completion.json
podle reportu validation_domains_20261115.md; bez skutečného PASS se neuzavírá.
Tato v2 ani f2b56fa3 nejsou publikované; předchozí v1 vydání38a33532 je historicky
doložené účtenkou0203d0fbaf6cae4b993c7fa4670a9bb6. Žádný nový modelový běh,
restart, pošta/calendar zápis, EventKit grant, ostrá záloha či zásah do Data.


## 2026-11-15 15:23 CET — Schválené společné p+n včetně všech Datových dávek

Hotovo: Čtyři hotové Datovy dávky70 karet se integrují s opravou kalendáře
f2b56fa3 a doménovou validací c9b32af9. Vocabulary EN bude mít522 položek,
512 aktivních,492 Slovíček/20 Interakcí, stále18 témat. Původní významy,
osobní výběry a existující backendový kód zůstávají zachované.

Rozhodnutí: Míla výslovně zadal p+n všech čekajících commitů včetně Data,
požaduje minimum opakovaných bran a výrazné zrychlení. Rozsah zahrnuje
společný GitHub balíček, běžící Cockpit i Vocabulary EN Pages. Jediné
registrované submit_release(wait=True) pro každý odlišný cílový projekt;
role/model se berou z centrální konfigurace. Již ověřené části se neopakují.

Další krok: Registrované vydání obou cílů a převzetí jejich konkrétních účtenek.
Navrhované další kroky: Lidská přejímka kalendáře a nových70 karet na telefonu.
Technický důkaz: Datovy commity58e30135,8728c196,6615b75d,134793cb;
konflikty pouze v paměťových indexech řešené zachováním obou stran.
Výsledek, job ID, časy bran, GitHub SHA a živé ověření budou pouze v
privátní složce data/private/all_pending_release_20261115/. Tento zápis
sám nepotvrzuje push/deploy. Kalendářový unknown se automaticky neopakuje.


## 2026-11-15 16:20 CET — Plná sada mimo běžný commit a p+n

Hotovo: Datova dávka nově99 testů/53,881s místo4000 testů. Lokální commit,
checkpoint a vydání mají společnou cílenou politiku bez plného základu.
Změny společných komponent mají vlastní smluvní sady. Opakované otisky
používají inode/ctime cache; změna stejné velikosti/mtime nezůstane skrytá.

Rozhodnutí: Míla výslovně pověřil Adama opravou a odmítl povinnou plnou
bránu velkého projektu; výslovně ověřil i přípravu commitu. Adam zvolil
full pouze noční/ruční. Předchozí pravidlo povinného full pro infrastrukturu,
nové soubory a změny politiky je nahrazené i pro tento vývojový krok.
Přijímáme menší okamžité pokrytí nečekaných mezimodulových vazeb; mohou
se projevit až v noční sadě nebo v použití. Nejde o nulové ani vyčíslené riziko.

Další krok: Samostatně potvrzené p+n v3 a registrované načtení nové validace.
Navrhované další kroky: Převzít skutečný čas příští obsahové publikace;
pozorovat noční regresi. Přesuny médií/historie nejsou součástí této změny.

Technický důkaz:42 cílených regresí PASS; reálná Datova dávka503 cest,
9 modulů/99 testů PASS,37,190s unit/53,881s celkem. Capture15,098s první,
2,142s opakovaný. Konečný cílený registrovaný běh/manifest/commit je pouze
v private validation_focused_20261115/completion.json; bez PASS se neuzavírá.
Žádný nový ostrý p+n/restart, role, kalendářový/poštovní zápis či nový TVBCP.
Předchozí skutečné v2 vydání95037bfe obou cílů je doložené v
private all_pending_release_20261115/completion.json, nikoli novým živým auditem.


## 2026-11-15 16:39 CET — Schválené vydání všech commitů bez plné brány a úklid

Hotovo: Připraven společný balíček v3 validace4972819a a Datova rozcestníku
Matýsek angličtina260121d3. Nový web má přesně tři odkazy; původní aplikace
se nemění. Sloučení zachovává oba paměťové zápisy i přesné Datovy webové soubory.

Rozhodnutí: Míla výslovně zadal všechny commity p+n, vyčistit repo a bez plné
brány. Nejprve registrovaně načíst již cíleně ověřenou v3, pak jediné
submit_release(wait=True) pro každý cíl: infrastruktura/Cockpit a MMTX/Pages.
Žádný ruční --full. Úklid využívá dnešní potvrzení globální brzdy a nynější
výslovný pokyn: pouze dokončené větve/kopie; soukromé věci zachovat,
rozpracované a používané worktrees neodstraňovat. Bez přepisování historie.

Další krok: Převzít konkrétní účtenky vydání, ověřit /matysek-anglictina/ a
provést připravený úklid. Navrhované další kroky: lidská přejímka na Windows.
Technický důkaz: v3 vlastní207 testů PASS, Datův hotový rozcestník má své
původní ověření; nezměněné části se znovu netestují. Před integračním commitem
pouze statika. Výsledky a přesné job ID/časy/úklidový manifest budou v
private focused_pn_cleanup_20261115/. Tento zápis sám nepotvrzuje publikaci.


## 2026-11-15 22:31 CET — Opětovné převzetí již ověřených testů

Hotovo: Terminál a serverová brána používají stejné skutečné testovací
prostředí. Soukromá kopie se shodným obsahem nezneplatní účtenku jen kvůli
omezenějším právům ostatních uživatelů. Na souborech se žádná práva nemění.
Rozhodnutí: Míla upřednostnil odstranění opakovaných testů před HA-09.
Zůstává HMAC,24h platnost, přesný obsah a pokrytí modulů. Změna nástrojů,
závislostí, vlastníkových práv, spustitelnosti nebo obsahu vyžaduje nový důkaz.
Další krok: Po cílené bráně lokální commit a ověření převzetí v čistém
profilu přes skutečný runner bez opakování testů. Nasazení vyžaduje samostatné p+n.
Navrhované další kroky: Po vydání HA-09 — propojit checkpoint a Terra p+n
s původním zadáním. Míla dnes potvrdil iPhone přejímku opravy HA-05.
Technický důkaz: Poslední ostré p+n znovu provedlo665 testů/234,6s.
Otisk prostředí terminálu se lišil od launchd;2027 souborů mělo při shodném
HEAD jiné group/other bity (644/600 a755/700). Nové regrese před opravou
selhaly;53 cílených testů po opravě PASS. Kanonický PATH, importy,
locale, UTC a hash seed se skutečně předávají podprocesu. Výslovný Node
nebo Xcode zůstává součástí otisku. Účtenka ignoruje group/other bity jen
pro soubor vlastněný stejným efektivním uživatelem; UID, owner/special bity
a veškerá práva cizího vlastníka zůstávají v otisku.
Finální důkaz: data/private/validation_reuse_fix_20261115/completion.json.
Rizika: Staré účtenky jiného formátu se nepřebírají. První ověření nové
politiky musí proběhnout; fyzické/runtime ověření nenahrazuje testovací cache.
Tento vývoj sám nezahrnuje push, restart ani HA-09.

## 2026-11-16 09:12 CET — Automatické uzavírání dočasných kopií připravené

Hotovo: Úklid umí odstranit výslovně dokončenou kopii po hodinové lhůtě
a nové kontrole Gitu, identity, používání a zachovaných lokálních dat.
Stejný hodinový plánovač drží12 časů autosave a chrání latest/previous.
Nejisté mazání neobnovuje; skutečný výsledek měří volným místem před/po.

Rozhodnutí: Míla schválil implementaci navržené automatizace. Pro pokračování
se znovu používá stálá Data kopie, dočasná izolace se výslovně uzavírá.
Aktivace pravidelného mazání a nového LaunchAgentu vyžaduje samostatnou
přesnou větu a digest; žádné rozšíření na OS cache, swap, zálohy či větve.

Další krok: Předložit konečný připravený návrh k aktivaci globální větou.
Navrhované další kroky: Vyřešit zachování lokálních dat ve3 starých kopiích;
rozpracovanou čtvrtou ponechat. Pak navázat opravou obnovy ScienceNews.
Technický důkaz:57 cílených testů PASS, včetně souběhu a skutečného odstranění
syntetického Git worktree. Živý náhled ponechal4/4 kopií, autosave nabízí48
souborů/~0,50GiB; žádná skutečná data smazaná. Konečná programová brána,
commit a návrh v private/workspace_housekeeping/development.json.

## 2026-11-16 09:32 CET — Pravidelný úklid zapnutý a ověřený

Hotovo: Hodinový plánovač je načtený. První běh odstranil48 starých časových
autosave souborů a naměřil+0,5002GiB; aktuální/předchozí obnova i12 nejnovějších
časů zůstaly. Žádná pracovní kopie se nemazala.
Rozhodnutí: Míla potvrdil přesnou globální větu pro připravený návrh,
nový LaunchAgent a trvalé mazání výhradně podle schválených pravidel.
Další krok: Zachovat potřebná lokální data ve3 starých kopiích a poté je
výslovně uzavřít; čtvrtá s rozpracovanými změnami zůstává.
Navrhované další kroky: Následně oprava obnovy a chybového hlášení ScienceNews.
Technický důkaz: Přesný plist, loaded/runs1/exit0/interval3600s; první běh
completed, smazané worktrees0, autosave48. Kód41b16b1c/705 cílených PASS
se neměnil a testy kódu se neopakují. Privátní activation_verification.json
uchovává původní účtenku; bez push, nového backupu či restartu Cockpitu.

## 2026-11-16 10:19 CET — Přehled úklidu v servisní části připravený

Hotovo: Karta zobrazuje běh plánovače, poslední úklid, skutečnou změnu místa
a čekající/ponechané/neuzavřené kopie s důvody. Ruční obnovení pouze čte;
neověřený/starý stav nesmí vypadat jako aktuální úspěch nebo prázdná fronta.
Rozhodnutí: Míla schválil doplnění navržené servisní karty. Mazací pravidla,
služba a dříve potvrzený kontrakt se nemění; nové p+n se nepředpokládá.
Další krok: Samostatné p+n pro zveřejnění karty v běžícím Cockpitu.
Navrhované další kroky: Fyzická přejímka Servis → Provoz, potom zachování dat
starých kopií a oprava obnovy ScienceNews.
Technický důkaz:54 cílených Python testů včetně HTTP a Node PASS. Čtecí
provozní vzorek0 čekajících/4 ponechané, plánovač loaded/exit0; žádná živá
data mazána. Aktivační kontrakt shodný. Finální brána/commit/čtecí vzorek
v private/workspace_housekeeping/ui_development.json; fyzická přejímka otevřená.

## 2026-11-16 11:16 CET — Úklid podle skutečné obnovitelnosti a velikosti v GiB

Hotovo: V2 umí odděleně zachovat malé jedinečné podklady a připravené/pracovní
verze před odstraněním dokončené kopie. Obsah v historii main se neduplikuje.
Přidané velikosti vpravo u ponechaných kopií a archivů; neověřená velikost
se nevydává za nulu. Pravidla retence zmenšena na aktuální/předchozí a2 časy.
Rozhodnutí: Míla souhlasil s konkrétním navrženým úklidem, vývojem i p+n;
globální riziko již potvrdil v téže relaci. Rozsah je v přesném novém plánu.
Aktivní prostory a soukromá/externí data se plošně nemažou. Bez dokončení
nebo potvrzení shody publikovaného main se pracovní kopie nemaže.
Další krok: Dokončit právě autorizované p+n a živý úklid s měřením.
Navrhované další kroky: Po úklidu původní oprava obnovy ScienceNews.
Technický důkaz:127 integračních PASS, oddělené skutečné syntetické testy
uchování indexu/pracovní verze, selhání archivu, scope guardu a neduplikace
Gitových blobů. Preflight4 kopie8,85GiB, unikáty10,22MiB; finální počty,
SHA, účtenky, skutečné zisku a rizika v private/workspace_housekeeping/
v2_development.json a v2_completion.json. Syntetický důkaz není živý úklid.

## 2026-11-16 18:30 CET — Dohlížitel: pomalý katalog není výpadek App Serveru

Hotovo: Kontrola App Serveru používá ověřený místní initialize/initialized
handshake místo katalogu modelů. Skutečně nedostupné spojení nebo vadný
handshake zůstávají poruchou; dvě trvající kontroly, spánek a obnova se nemění.
Rozhodnutí: Žádné nové provozní nastavení; úzká oprava na Mílovo hlášení
opakovaných krátkých poplachů. Pravidelný worker načítá zdroj při každém tiknutí.
Další krok: Samostatné p+n pro GitHub a společný runtime; není nyní zadané.
Navrhované další kroky: Sledovat další běžný provoz bez falešných poplachů.
Technický důkaz: Dnes8 přijatých párů problém/obnova. Původní sonda5×
vypršela po3s, zatímco initialize odpověděl za0,001s a model/list za5,006s.
51 cílených testů PASS včetně pomalého katalogu, vadného/timeout handshaku,
uzavření, spánku a incidentů. Živé nové vzorky, pravidelný tik a konečná
programová brána/commit: private/agent_supervisor_appserver_20261116/
completion.json. Konfigurace, LaunchAgent, proces serveru a Pushcut se
ručně nemění. Sonda prokazuje místní RPC, nikoli úspěch placeného modelu.

## 2026-11-25 16:15 CET — Oprava obnovovacího správce po změně runtime

Hotovo: Živě zjištěná příčina zastavené revize návodu: aktivace váže důkaz
na0.163.0, sdílený server je0.169.0. Provozní PythonMF/iCloud TXT shodné
s datem8.11.; žádný týdenní job, poslední ticky waiting_dependencies bez modelu.
Místně připravený omezený jednorázový revalidační řadič se soukromým plánem,
žurnálem před odesláním a bez opakování nejistého modelového pokusu.

Rozhodnutí: Míla výslovně zadal opravit správce, sjednotit návod podle
současného provozu a udělat čerstvou externí zálohu se zkouškou obnovy.
Nevypínat kontroly, neměnit roli/model/plánovač ani rozpočty správce.
Připravuje se jediný syntetický Sol/medium Standard test s přijímací mezí15
kreditů; je to plán k výslovnému přijetí, nikoli uskutečněný placený pokus.

Další krok: Ověřit nový řadič doménovou bránou, přijmout přesný nákladový
plán a teprve potom znovuověřit současný runtime a obnovit řádný týdenní běh.
Navrhované další kroky: Doručit sjednocené provozní TXT a ověřit upload;
záloha a zkouška obnovy po odemčení SamanthaSecureBackup. Falta připojený,
šifrovaný svazek v prvním auditu chyběl; žádný náhradní cíl se nepoužil.

Technický důkaz:13 syntetických testů PASS pro neměnný plán, změnu vstupů,
ztracenou odpověď bez retry, vlastnictví a změnu pouze runtime_evidence.
Aktuální provoz a další důkazy: private/recovery_maintainer_repair_20261125/completion.json.
Doplněný nemazající privátní servisní archiv pro konfiguraci mimo checkout
a konzistentní FR SQLite; všechny kopie ověřené manifestem.
Netajné podklady recovery_maintainer_repair_20261125.md. Žádný modelový tah,
konfigurační přepnutí, aktualizace TXT nebo externí záloha zatím neproběhly.

## 2026-11-25 16:35 CET — Úplný korpus a oddělená rezerva poznámek

Hotovo: První opravný řadič a servisní archiv jsou místně commitnuté,
programová doménová brána1256 PASS. Neplacené plánování celého korpusu
prokázalo druhý blokátor: aktuální682 dokumenty se s původní společnou
rezervou32000 výstupních tokenů na kontrolu nevejdou do20 kroků.

Rozhodnutí: Nový rozpočet se bez Mílova výslovného přijetí nemění.
Připravená volba budget_refresh zachovává úplné podklady,20 kroků,
finální návod32000, měsíční mez1000, roli, čas i plist. Pro kontrolní
poznámky navrhuje3000 tokenů a přijímací mez250 kreditů/běh místo200.
Předběžná rezervace232,02615 (před posledním commitem); jednorázová
syntetická revalidace samostatně s přijímací mezí15. Nejde o tvrdý
upstream billing cap. Oficiální Standard sazby pro Sol50/2,5/250
kreditů za1M input/cache/output ověřené25.11. na ChatGPT Learn pricing.

Další krok: Dokončit bránu druhého kroku a místní commit; připravit
přesný společný otisk zdrojů a rozpočtu k rozhodnutí Míly. Žádný placený
pokus, nové limity ani publikace provozních TXT se zatím neuskutečnily.
Navrhované další kroky: Po přijetí znovuověřit runtime, obnovit celý
běh, servisní archiv a šifrovanou zálohu. Svazek čeká na odemčení.

Technický důkaz:16 cílených syntetických PASS, včetně volitelné přesné
změny per-run limitu, zachování ostatních polí, odmítnutí změněného
korpusu a jiné přípravy pod stejným request ID. Přesný konečný stav
private/recovery_maintainer_repair_20261125/completion.json.

## 2026-11-25 20:28 CET — Obnova: runtime ověřen, úplná revize zastavená na schématu

### Hotovo
Provozní návod po cílené ruční redakci zůstává v PythonMF i iCloud Dokumentech
shodný a uploadovaný. Skutečná kalibrace přijala runtime0.169.0, oddělené
rezervy poznámek a původně schválené250/běh,1000/měsíc,21 kroků; publikační
baseline15.8.3 byla přezkoumaná bez instalace operačního systému.
První šifrovaná recovery se zkouškou obnovy je ověřená. Závěrečný servisní
archiv je připravený; aktualizovaný snapshot má zachovat také nové účtenky. Jejich přesný
výsledek má private/recovery_maintainer_repair_20261125/completion.json.

### Rozhodnutí
Úplná automatická revize není dokončená. Dvě dokončené čtecí dávky pokryly
102 z683 zdrojů a byly převzaté místně bez opětovného placeného čtení.
Třetí tah provider odmítl invalid_json_schema kvůli novému řádku v pevném
řetězci. Zachované jsou všechny původní záznamy, attention i RPC odmítnutí;
žádný marker se neresetoval a po této chybě nebyl další modelový tah.
Známá spotřeba kalibrace a dvou čtení je30,96955 kreditu. Starší nejistý
pokus a odmítnutý tah bez usage nedostaly vymyšlenou nulovou cenu.

### Další krok
Dokončit závěrečné ověření šifrované zálohy a před dalším modelovým pokusem
přijmout nový konkrétní plán pokračování. Původní hranice21 pokusů se tiše
nezvyšuje. Žádné další placené čtení není součástí tohoto dokončení.

### Navrhované další kroky
- Případné pokračování musí doložit původní102 nezměněné zdroje, známé usage
  a explicitní dispozici odmítnutého schématu; nejistý tah se neopakuje.
- Úplnou instalaci náhradního Macu a otevření návodu na fyzickém iPhonu ověřit
  samostatně. Nesouvisející necommitovaná Data práce není servisním archivem.

### Technický důkaz
Brána813 PASS pro předchozí kód; závěrečná brána a commit jsou v soukromé
účtence. Oprava výběru citací je offline ověřená na všech683 zdrojích:
exact substring, žádné uvozovky ani nový řádek v enum literálu. Doplňkové
regrese ověřují zachování strukturované chyby bez retry. Živá přejímka
opraveného schématu zatím chybí. Kód opravy není nainstalovaný do aktivní
Data služby; její definice, role, síť a dosavadní historie jsou zachované.
Push, restart ani nasazení Cockpitu nebyly zadány.


## 2026-11-30 21:55 CET — Příprava přesného jednorázového úklidu SSD

Hotovo: Připravený lokální postup pro tři dokončené vnořené pracovní kopie,
předběžně6,408GiB alokovaných bloků. Umí uchovat pracovní i připravené
podklady před odstraněním. Dosavadní skutečný zisk z iOS runtime/cache
byl14,007GiB a ze tří starých Codex rozšíření3,055GiB.

Rozhodnutí: Míla schválil pokračování v přípravě. Jednorázový výběr nemění
hodinový úklid. Stálý Data s WIP, současný Data pro přejímku, nezačleněný
interiérový adaptér a provozní profily zůstávají chráněné. Nové mazání dosud
nebylo zahájeno; vyžaduje čerstvé potvrzení konkrétního zmrazeného plánu.

Další krok: Po místní bráně a commitu uchovat živé podklady a předložit
přesný plán tří kopií ke globálnímu potvrzení.

Navrhované další kroky: Po potvrzení jednorázově odstranit vybrané kopie,
ověřit zachované reference/archiv a změřit skutečně volné místo. Nové p+n
ani další úklid soukromých dat nejsou součástí tohoto kroku.

Technický důkaz: Syntetické Git fixtures ověřují uchování pracovních/index
verzí, nedotčenou hodinovou politiku, odmítnutí změn/symlinků/vazeb a
nejisté odstranění bez replay. Přesná finální brána, commit a živý plán
mají soukromou autoritu data/private/selected_worktree_cleanup_20261130/completion.json.


## 2026-11-30 22:13 CET — Tři dokončené pracovní kopie odstraněné

Hotovo: Po novém konkrétním globálním potvrzení byly jednorázově odstraněné
kopie rozhraní interiéru z25.11., foto vyhledávacího PoC z29.11. a opravy
režimů z30.11. Skutečně přibylo6.419GiB; bezprostředně po odstranění
bylo volných28.356GiB. Podklady i odlišné pracovní/index verze jsou
uchované a po odstranění znovu ověřené.

Rozhodnutí: Tímto je schválený přesný rozsah uzavřený. Hodinová politika,
služby, větve, chráněný stálý/současný Data, nezačleněný adaptér a profily
zůstaly zachované. Souhlas se nepřenáší na další mazání.

Další krok: Před dalším úklidem vybrat a analyzovat nový konkrétní rozsah.

Navrhované další kroky: Další kandidáti z původního SSD plánu zůstávají
pouze návrhem. Nové p+n ani změny služeb nejsou tímto krokem schválené.

Technický důkaz: completed účtenka původního requestu, všechny Git reference
před/po shodné, pět chráněných kořenů včetně WIP beze změny. Archiv plně
ověřen; Cockpit HTTP200, registrované FR/IT statusy active/running s platnou
owned routou a health200. Prostý localhost Host byl správně odmítnut403
před i po; nešlo o výpadek služby. Implementace e1c25ac5/brána853 PASS.
Přesné bajty, lokální záznamová brána/commit a důkazy mají autoritu
 data/private/selected_worktree_cleanup_20261130/completion.json.


## 2026-12-01 06:35 CET — Sjednocení pracovních kopií a uchování starého WIP

Hotovo: Čisté profily jsou zarovnané včetně projektových základů. Ověřený
archiv zachoval253 pracovních položek Data,15 pracovních a15 index verzí
supervisoru; jedinečný interiérový commit má ověřený bundle a svou větev.

Rozhodnutí: Míla zadal čisté a sjednocené prostředí. Nedokončené funkce
pozastavených projektů se neslučují. Nahrazení archivovaného WIP vyžaduje
nový konkrétní globální souhlas; živý Data nesmí právě pracovat.

Další krok: Dokončit přípravu přesného plánu a vyžádat globální potvrzení.

Navrhované další kroky: Po povoleném sjednocení ověřit všechny kopie;
GitHub srovnat pouze výslovně schváleným pushem, bez samovolného nasazení.

Technický důkaz: Obsahový audit:229 Data položek shodných s aktuálním main,
247 v jeho historii; šest jedinečných dokumentů plně zachovaných v private.
Všech15 supervisor obsahů je v historii main. Profily čisté/aligned a jejich
base_head potvrzený. Podrobný rozsah reports/repo_alignment_20261201.md;
finální brána, main, manifesty, schválený plán a skutečný výsledek mají
soukromou autoritu data/private/repo_alignment_20261201/completion.json.


## 2026-12-01 06:47 CET — Srovnání repa přerušeno na přání Míly

Hotovo: Archiv WIP, ověřené bundly tří větví a srovnání čistých profilů.
Rozhodnutí: Míla musí odjet a výslovně přerušil práci. Nepokračovat automaticky.
Další krok: Čekat na nový pokyn k pokračování.
Navrhované další kroky: Po návratu obnovit kontext, ověřit Data a zdroj;
nový přesný plán po checkpointu zápisů, poté globální potvrzení. Push zvlášť.
Technický důkaz: Main74d3fcc8,108 PASS +7 fixture zkoušek; původní plán
v1 pouze připravený. Živé WIP nepozměněné, push/deploy neprovedené.
Soukromá autorita data/private/repo_alignment_20261201/completion.json;
tento zápis přerušení zůstává místní/necommitovaný.


## 2026-12-01 08:50 CET — Obnovení srovnání po přerušení

Hotovo: Na Mílův pokyn k pokračování obnovený kontext. Živý WIP i archiv
znovu ověřené beze změny; původní srovnávací operace se nikdy nespustila.
Nevykonaný plán v1 a jeho zdroje zachované; připravuje se nová identita v2
pro main po checkpointu záznamů přerušení.
Rozhodnutí: Obnovena původní příprava. Chybí čerstvé globální potvrzení
konkrétního přepisu archivovaných změn a ověření nečinnosti otevřeného Data.
Další krok: Zvalidovat/commitnout záznamy, zarovnat čisté profily a připnout
nový plán k přesnému main; potom vyžádat potřebné konkrétní potvrzení.
Navrhované další kroky: Provést povolené srovnání a ověřit všechny kopie.
Push či nasazení vyžadují vlastní výslovný pokyn, staré p+n se neobnovuje.
Technický důkaz:253 Data položek,15 pracovních/15 index verzí supervisoru
a ověřené bundly beze změny. Konečný head/brána/nový plán mají autoritu
 data/private/repo_alignment_20261201/completion.json.


## 2026-12-01 09:47 CET — Dokončené místní srovnání všech pracovních kopií

Hotovo: Čtyři starší pracovní kopie sjednocené na aktuální main. Všech sedm
existujících pracovních kopií včetně hlavního checkoutu a obou profilů bylo
po operaci čistých na02be81f8. Původní WIP a indexy jsou uchované a znovu
ověřené; Data i supervisor zůstaly ve svých cestách se soukromými daty.

Rozhodnutí: Míla potvrdil přesnou globální brzdu a zvlášť nečinnost Data.
Použitý jediný zmrazený plán v2. Tři archivované nezačleněné větve a jejich
bundly zachované, nehotové funkce se neslučovaly. Push/nasazení nebyly zadány.

Další krok: Při výslovném pokynu odeslat dokončený dokumentační balíček
na GitHub; místní srovnání je hotové.

Navrhované další kroky: Při návratu k rozpracované animaci MMTX využít
archivované dokumenty z18.11.; tímto srovnáním se projekt ani placená práce
neobnovují. Další mazání není součástí tohoto dokončení.

Technický důkaz: completed repo-alignment-20261201-v2, čtyři dokončené kroky,
226 přesně archivovaných nesledovaných souborů odstraněných jen v Data.
Žádný reset --hard/force/stash ani mazání větví/pracovních kopií.
Všechny ostatní reference nezměněné, archivy po operaci ověřené. Původní
108 PASS, aktuální záznamy67 PASS a7 Git fixture zkoušek. Závěrečný commit,
kontrola jeho dokumentů a konečné zarovnání jsou v soukromé autoritě
 data/private/repo_alignment_20261201/completion.json.


## 2026-12-02 17:39 CET — Samantha Personal Connector: první místní základ

Hotovo: Podklady ZIPu přečtené, existující SDK a soukromý Sites dohledané.
Místně připravený seznam skutečně ověřených JPEG/PNG/HEIC, krátkodobé odkazy,
stav a místní Cockpit ovládání složky/vypnutí. Default vypnuto; žádné čtení
osobních fotek, cloudové změny nebo WhatsApp zprávy.

Rozhodnutí: Realizace respektuje etapy1–2 dodaného zadání a původní SDK;
nové architektonické rozhodnutí ani souhlas s publikací nevznikly.

Další krok: Autentizovaný relay na existujícím soukromém Sites (etapa3).

Navrhované další kroky: Trvalá fronta a identity/polling; fyzický iPhone mimo
Wi-Fi; později samostatný WhatsApp dry-run a důvěryhodné potvrzení; instalace
služby až po přejímce. Publikaci Cockpitu i Sites autorizovat samostatně.

Technický důkaz:22 nových funkčních/HTTP testů;8/8 původních MCP testů PASS.
Povinná cílená doménová validace1870 PASS, podepsaná místní účtenka.
Audit a rollback docs/personal_connector/DISCOVERY.md, projektová paměť
projects/personal_connector.md. Omezení: dosud bez cloudového propojení,
fyzické přejímky iPhone/Mac, get_file a senderu. Předchozí projekty zachované.


## 2026-12-02 18:53 CET — P+n první etapy osobního konektoru

Hotovo: První místní základ je pushnutý a nasazený v Cockpitu. Stránka
Servis → Osobní konektor i její stav jsou dostupné; čtení je vypnuté,
složka nenastavená, GET nevytvořil soukromou DB. Reálné fotografie se nečetly.

Rozhodnutí: Míla výslovně schválil p+n. Rozsah2 commitů, konečný zdroj2dd2db72;
cloudové propojení ani WhatsApp tato etapa neobsahuje. Centrální role zůstala
beze změny, vykonavatel gpt-6.1-terra/high dle schválené politiky.

Další krok: Fyzická přejímka místního ovládání na Macu.

Navrhované další kroky: Etapa3 autentizovaný relay; iPhone přes mobilní data;
později samostatný WhatsApp dry-run/confirm; služba až po přejímce.

Technický důkaz: completed59c7f1f35d87292f343d422626fbebba, push/deploy confirmed,
1870 PASS reused, smoke5/5 a protected_services_unchanged=true. Code stamp
d713f5361ec0e6f0; Adam ověřil shodu živého HTML se zdrojem a stav off/bez
mapování. Fyzická Mac/iPhone přejímka zatím neprovedená; Sites nezměněný.
Závěrečný důkaz private/personal_connector_20261202/release-verification.json.
Zápis po vydání je místní pro příští balíček, není důvodem nového p+n.


## 2026-12-02 19:44 CET — Dokumenty a místní WhatsApp příprava

Hotovo: Míla povolil celé Dokumenty; skutečný konektor je nastavený a zapnutý.
Místně vyvinuté párování ověřeného kontaktu, návrh s přílohami, celý náhled,
krátkodobé potvrzení a podklady k ručnímu vložení do WhatsAppu. Nečtou se chaty,
nezískávají tokeny, žádná zpráva se neposlala. Zdrojové fotografie se nemění.

Rozhodnutí: Výslovný souhlas pokrývá Dokumenty a vývoj. Použitá ruční varianta
je povolená specifikací pro nedoložený osobní transport. Odeslání potvrzuje
uživatel ve WhatsAppu; konektor jeho výsledek neověřuje. Nové p+n zadané nebylo.

Další krok: Samostatné p+n nové WhatsApp části.

Navrhované další kroky: Ruční spárování reálného čísla a přejímka; první
skutečný test vlastního chatu po výslovném potvrzení; relay/iPhone/služba
podle dalších etap ZIPu. Automatický sender potřebuje doložený podporovaný
transport a ověření identity/příloh/výsledku.

Technický důkaz:77 cílených kontrol PASS; CUA/Safari nad syntetickou složkou
prošla až po úplný náhled a podklady bez odeslání. Povinný programový výběr
má konečný výsledek v podepsané validační účtence. Kontrakt
technical/personal_connector_whatsapp.md; provozní aktivace a výsledky v
private/personal_connector_20261202/. Dokumenty čtené jen v první úrovni,
nový kód v Data bez nasazení; existující cloud/MCP a služby se neměnily.


## 2026-12-02 21:34 CET — SDK/MCP get_latest_photo a send_whatsapp

Hotovo: Původní SDK má nové dva nástroje, sdílenou službu a odchozí relay.
Soukromý Site má místní D1 frontu, oddělené Mac identity, párování/odvolání,
operation_status, TTL a lease. Cockpit má úplný místní návrh s obrázkem a
jediné lidsky potvrzené odeslání, trvalé sending/unknown a žádný replay.
Nativní Swift sender je sestavený, ale default off do fyzické přejímky.

Rozhodnutí: Jde o vývoj na Mílovo výslovné pokračování; původní plugin,
SDK a owner-only publikum zachované. Will vlastní main a Míla mu přenechal
p+n. Adam neprovedl push/nasazení, skutečné párování, Klíčenku, aktivaci
workeru/služby nebo zprávu. První skutečný test musí být zvlášť potvrzený,
ve vlastním chatu s konkrétním syntetickým obrázkem a textem. Kompilace ani
mock neopravňují vytvořit native acceptance.json.

Další krok: Koordinovaná integrace WhatsApp commitc3ff6c6c a nového navazujícího
commitu do Willova mainu; samostatný souhlas a oficiální publikace existujícího
soukromého Site zdroje8913ba5855faddb2cd1cdc5820ff012ab5fb946e.

Navrhované další kroky: Schválené párování/foreground worker; vlastní reálný
WhatsApp test1 fotografie+1 text, po přejímce Jana a iPhone přes mobilní data.
Nezakládat druhý plugin, nezveřejňovat službu, nepřidávat LaunchAgent.

Technický důkaz:96 Python PASS včetně3 Node frontend scénářů,17 Site Node
PASS, tsc/oficiální build PASS; syntetický celý řetězec1 fake send/0 replay/
0 reálných zpráv. Safari obrázkový návrh a bezpečně disabled send PASS.
Swift compile/read-only preflight WhatsApp26.46.74/AX trusted/0 send PASS;
attachment preview/caption/Send fyzicky otevřené. Mac relay připojení ani
hosted D1 nejsou aktivované; přímý živý plugin ping nadále0.1.0/test-data.
Povinná doménová brána a lokální commity mají konečnou autoritu v
private/personal_connector_tools_20261202/completion.json. Rizika: native UI
nepřejaté, zdrojový Site commit jen místně, spool kopie bez automatického
úklidu; cloud TTL je oportunistické vyprázdnění při heartbeat. Technický
kontrakt technical/personal_connector_sdk_relay.md; project personal_connector.md.


## 2026-12-02 21:59 CET — Obnovený místní checkpoint konektoru

Hotovo: Po restartu obnovený Datův kandidát SDK/MCP fotografie a WhatsApp.
Celá větev včetně původního WhatsApp commitu prošla programovou cílenou
bránou:1484 testů PASS. Zdroj Swiftu prošel typecheck bez spuštění adaptéru.
Samostatný Site commit8913ba58 a úplný místní Git bundle jsou zachované.

Rozhodnutí: Míla schválil pouze místní checkpoint. Výchozí origin/main
nebyl předkem této větve; místní brána proto používá ověřeného společného
předka110aa25c, ne zúžený ruční seznam. Kód validátoru se neměnil. Tento
checkpoint neprovádí integraci, push, nasazení, párování, službu ani zprávu.

Další krok: Zkontrolovat a připravit řízenou integraci dvou Datových commitů
do aktuálního mainu; před případným vydáním ověřit celý výsledný balíček.
Navrhované další kroky: Samostatně schválené vydání soukromého Site;
párování/foreground worker; konkrétně potvrzená vlastní syntetická WhatsApp
přejímka; teprve poté samostatná iPhone přejímka.

Technický důkaz: Podepsaná validation-v3,1484 PASS/508,3s; doplněné
projektové zápisy ověří stejný program převzetím skutečného pokrytí.
Přesný lokální commit a konečná účtenka jsou v
private/personal_connector_tools_20261202/completion.json. Fyzická přejímka
native senderu zůstává otevřená; tento krok nevytvořil acceptance.json.
Spool kopie stále nemají automatický úklid a cloud TTL vyžaduje heartbeat.
Dřívější ping/AX/build důkazy jsou historické; po restartu nebyly opakovány.


## 2026-12-02 22:28 CET — Společný kandidát konektoru a opravy Pages ověření

Hotovo: Připravené sloučení obou Datových commitůc3ff6c6c/485d08ac s
aktuálním main3adb5cfa. Dva konflikty registru a indexu vyřešené zachováním
všech schopností a obou historií;42 nezávislých produkčních souborů z obou
proudů bajtově zachovaných. Učitel i soví assety odpovídají současnému mainu.
Původní Sovička je živě převzatá novým podepsaným důkazem; stará účtenka
má stejné bajty/mtime a původní publikace se neopakovala.

Rozhodnutí: Míla schválil opravu pozdního ověření a navazující p+n konektoru.
Tento balíček míří na společný runtime Samanthy/Cockpitu; samostatný Site
zdroj8913ba58, jeho publikace, párování, služba a reálné zprávy nejsou tímto
spuštěné. Native adaptér zůstává bez fyzické přejímky a bez acceptance.json.

Další krok: Programová brána celého kandidáta, kontrolovaný fast-forward
mainu a jediné registrované submit_release(wait=True) do původního volajícího.
Navrhované další kroky: Samostatná publikace soukromého Site; výslovná
přejímka vlastního syntetického WhatsApp testu a iPhonu; návrat k Adam SDK.

Technický důkaz: Oprava Pages862 programových/108 přímých PASS. Původní
run46955901041 a deployment8236460891 potvrzené; HTML/JS/MP3 přesně shodné,
žádné opakování. Přesná integrační brána, commit a konečný výsledek p+n:
private/personal_connector_release_20261202/completion.json v hlavním
checkoutu. Záznam není důkaz nového nasazení. Spool kopie stále nemají
automatický úklid; nativní přílohový náhled/caption/Send čekají na přejímku.


## 2026-12-02 23:00 CET — Společné p+n konektoru a Pages opravy ověřené

Hotovo: Oba Datovy commity a úzká oprava pozdního Pages důkazu jsou v
GitHubu i společném Cockpitu jako b9f8f3ce. Jediné registrované p+n
job 74dbe460cb7ef3473114502be88d2012 completed: 5 commitů, push/deploy
confirmed, 1755 programových testů PASS převzato, smoke 5/5 a chráněné
Camino/autosave beze změny. Živé HTML konektoru přesně odpovídá zdroji,
nový runtime 81162 má otisk cc0a990b52de8f54.

Rozhodnutí: Mílou schválené p+n provedla centrální role release_executor,
gpt-6.1-terra/high, bez změny modelové politiky. Příprava řízeně načetla
nový testovací registr. Hlavní Adam jednou ověřil skutečný GitHub head,
runtime a místní stránku/stav. Původní Pages účtenka c36ce687 má stejné
bajty i mtime; nový podepsaný důkaz převzal původní běh, nic nepublikoval.

Další krok: Samostatná diagnostika startu izolovaného italského serveru v CI;
příčinu nelze odvodit z timeoutu. Publikace existujícího soukromého Site
zdroje 8913ba58, párování a fyzická přejímka zůstávají samostatná rozhodnutí.
Navrhované další kroky: Vlastní syntetický WhatsApp test až po přejímce
nativního adaptéru; iPhone přes mobilní data; návrat k výběru otázek Adam SDK.

Technický důkaz: release-result.json a release-verification.json pod
private/personal_connector_release_20261202/; 1755 PASS/platná validation-v3,
smoke 5/5 a živá shoda HTML. Čtení zůstává dříve potvrzené enabled/configured;
cloud_connected=false, whatsapp_available=false, manual_handoff a
automatické odesílání false. Žádné skutečné fotografie či zprávy se v
tomto kroku nezpracovávaly. Hosted Site, párování, služba, native acceptance
ani reálné odeslání se neaktivovaly. Spool nemá automatický úklid.
Doplnění 2026-12-02 23:19 CET: navazující GitHub CI 46979686627 skončilo v obou
pokusech se stejnou jedinou chybou: test izolovaného exportu italské hry
nestihl start serveru do 10 s a ukončení do 5 s. Druhý pokus: 1755 testů,
1 ERROR, 13 SKIP; žádné další selhání. Přesný test lokálně PASS (4,868 s).
Test i oba serverové soubory jsou proti předchozímu vydání 49dbd07f beze
změny. Příčina v CI není ověřená; celý CI výsledek není zelený. Předchozí
běh 46959305445 byl zrušený, proto nepotvrzuje stejnou chybu v základu.
Důkazy: ci-final.json, ci-retry-final.json a oba uložené chybové logy vedle
completion.json. Další retry ani nové vydání nebyly spuštěné. Tento
výsledkový místní zápis patří do příštího GitHub balíčku; není důvodem
opakovat p+n ani původní Pages publikaci. Přesný checkpoint v completion.json.

## 2026-12-03 07:12 CET — Lokální oprava startu herního serveru bez DNS

Hotovo: Společný server FR/IT při bindu nečeká na zjištění DNS jména
loopbacku. Opravený úklid izolovaného IT testu ukončí jen vlastní podproces,
zachová původní chybu a připojí omezený stdout/stderr. Test nezůstane viset
při ignorovaném SIGINT; po omezeném čekání použije TERM a poté KILL.

Rozhodnutí: Míla po diagnostice schválil úzkou lokální opravu. Mění se
pouze zděděný DNS krok při bindu a testovací úklid. Port, loopback, HTTPS
origin a Host kontroly zůstávají zachované. Bez změny limitu startu 10 s.
Nejde o nové oprávnění k push, p+n ani přepnutí zmrazených FR/IT služeb.

Další krok: Samostatně schválený push opravy a nový CI výsledek; původní
vydání b9f8f3ce / job 74dbe460 zůstává dokončené a neopakuje se.
Navrhované další kroky: Fyzická přejímka jazykových her podle dosavadního
handoffu; soukromé služby aktualizovat jen vlastním schváleným postupem.

Technický důkaz: Nová DNS regrese na původním kódu FAIL, po opravě 6 cílených
PASS včetně reálného izolovaného exportu, Host/Origin bezpečnosti a dětí
ignorujících signály. Původní řízený blokující DNS reprodukoval oba CI
timeouty; stejný export s opraveným produkčním kódem pod tímto faultem PASS
bez diagnostického obejití bindu. Konečná programová brána, commit a účtenka:
private/ci_italian_dns_fix_20261203/completion.json. GitHub CI 46979686627
zůstává historicky failure po 2 pokusech; oprava na GitHubu zatím neověřená.
Původní stack CI procesu není dostupný, příčina DNS je silně podložený závěr.
Zdroj potvrzeného macOS 15 problému: https://github.com/actions/runner-images/issues/14409

## 2026-12-03 07:37 CET — DNS oprava vydaná, nové CI ověřené

Hotovo: Nová oprava startu společného FR/IT serveru je na GitHubu v 470e4502
spolu se dvěma výsledkovými checkpointy. Jediné nové p+n job
3c940ad36297e320b23c77b490ca3bbf dokončilo push i společný Cockpit: confirmed,
281 testů z platné účtenky a smoke 5/5. Živý runtime 88904/3f7645aae785c413,
GitHub head a chráněné Camino/autosave byly jednou ověřené. Původní účtenky
74dbe460 i c36ce687 mají stejné bajty/mtime; Pages vydání se neopakovalo.

Rozhodnutí: Míla zadal nové p+n opraveného balíčku. Použitá registrovaná
centrální role release_executor gpt-6.1-terra/high, bez změny politiky.
Samostatné zmrazené FR/IT služby, Site, párování ani sender se nepřepínaly.

Další krok: Cíleně prověřit časování nezměněného FR audio testu při retry;
časovací příčina nové aserce je podezření, nikoli prokázaný produkční problém.
Navrhované další kroky: Fyzické přejímky a případné nové plány soukromých
služeb podle doménových handoffů; publikace soukromého Site samostatně.

Technický důkaz: CI 47049473059 na 470e4502 skončilo success v pokusu2,
281 testů/126,470s, žádná chyba. Pokus1 měl jedinou aserci promptHeard
ve FR Czech-audio retry scénáři (test_vocabularyfr_eclair.js:295); přesný
lokální Python/Node test PASS 13,706s. Oba CI pokusy prošly původním IT
exportem i DNS/cleanup regresí; žádný nový DNS/startup timeout. První
neúspěch, jediné opakování pouze CI a nový úspěch jsou zachované vedle
release-result.json/release-verification.json a completion.json pod
private/ci_italian_dns_fix_20261203/. Tento výsledkový lokální zápis patří
do příštího GitHub balíčku; není důvodem k dalšímu p+n.

## 2026-12-03 08:58 CET — Soukromé vydání a párování Macu

Hotovo: Připravený Site commit8913ba5855faddb2cd1cdc5820ff012ab5fb946e je
pushnutý a vydaný jako Site verze2, MCP0.2.0. Stejný projekt, plugin a URL;
custom owner-only publikum má1 povolený účet a0 externích návštěvníků.
Nasazení appgdep_6b112008006c8191bd598f396991a106 succeeded/has_mcp=true.
Mac dostal samostatnou identitu v macOS Klíčence a jeho původní jednorázový
kód byl potvrzený v přihlášeném Safari. pair-status: paired=true/revoked=false.

Rozhodnutí: Míla výslovně schválil vydání této verze do stejného soukromého
pluginu i párování včetně Klíčenky. Použitý oficiální Sites source/publish
workflow; společné Cockpit p+n se neopakovalo. Main/Git/runtime se tímto
krokem neměnily; dokumentační checkpoint je pouze v Data.

Technický důkaz: Skutečný nástroj plugin ping v tomto chatu vrací
version0.2.0, mode=live, state=online, macConnected=true. Cockpit HTTP200:
enabled/configured/macConnected/cloud_connected=true; whatsapp_available
false, automatic_sending=false, manual_handoff. Fronta při kontrole prázdná,
processed=false; nebyla čtená reálná fotografie ani poslaná zpráva. Klíčenka
byla úspěšně znovu načtená pro autentizovaný pair-status a heartbeat.
Tokeny, párovací kód ani Mac secret nejsou v Gitu/projektové paměti/logu.
Soukromá autorita private/personal_connector_activation_20261203/completion.json.
Zdroj se od ověřených17 Node/tsc/oficiálního buildu nezměnil; testy se
bez důvodu neopakovaly. Publikační archiv má vlastní SHA-256 v účtence.

Worker nyní běží v popředí z hlavního checkoutu, interval30s; není instalovaný
LaunchAgent ani automatický start po restartu. Bez běžícího workeru nebo při
uspání Mac po90s správně hlásí offline. Instalace služby zůstává samostatná.

Další krok: V novém/obnoveném normálním ChatGPT chatu načíst aktualizovaný
katalog get_latest_photo/send_whatsapp/operation_status. Tento již otevřený
chat dosud nabízí jen původní dva názvy; skutečný nový tool-call není
potvrzený, ačkoli jeho ping již volá živé MCP0.2.0. MCP servisní token
nedodává identitu návštěvníka (přímé service-only /mcp je401); taková
identita se nesmí předstírat. Párování proběhlo skutečným browserovým loginem.

Navrhované další kroky: Fyzická přejímka native attachment preview/caption/
Send a pak výslovně potvrzený jediný vlastní test s konkrétním syntetickým
obrázkem/textem. Reálný kontakt Jana a iPhone přes mobilní data zvlášť.
Sender bez acceptance.json stále off; žádná přejímka nebyla vymyšlená.
Spool zůstává bez automatického úklidu. Automatický startup vyžaduje další
rozhodnutí, není součástí tohoto párování. Dřívější p+n a CI se neopakovaly.

## 2026-12-03 10:21 CET — Will: společné p+n opravy obnovy učitele potvrzené

Hotovo: Oprava obnovy francouzské učebny je na GitHubu a v běžícím Cockpitu
jako d6dc999e. Starší neznámé zadání zůstává zachované a živé API ho nabízí
pro čtecí obnovu; původní příprava se neopakovala. Převzaté jsou oba Datovy
commity1c13ba2a/3d738839 i Willův čekající výsledkový zápis50777d1c.

Rozhodnutí: Míla výslovně zadal p+n obou prací. Použitý jediný registrovaný
submit_release pro project-ucitel-francouzstiny; čtyři commity,
job1e66f5b0443615d8c37ecfd7f6002213, push/deploy confirmed. Soukromý Site,
párování Macu a sender se tímto znovu nevydávaly ani neaktivovaly.
Samostatné Adam SDK2609562 není součástí tohoto repozitáře ani vydání;
pro jeho p+n dosud není určený remote/cíl.

Další krok: V učebně obnovit stránku a vědomě Změnit téma; původní zadání
zachovat v historii a neposílat je znovu.
Navrhované další kroky: Fyzická Mac přejímka obnovy a případný konkrétně
zadaný nový test Terry/hlasu; samotné p+n žádný placený učební pokus nevolá.

Technický důkaz: Programová brána281 PASS/197,3s s doplněním kompatibilního
pokrytí. P+n převzalo stejnou podepsanou účtenku; smoke5/5,
protected_services_unchanged=true. GitHub/main přesněd6dc999e, živý code stamp
c606567304f3b25f, učebna HTTP200 a její HTML přesně ze zdroje, driver digest
shodný. API uchovává1 původní unknown s textem; žádný nový teacher/audio
call. Data worktree zůstal čistý na1c13ba2a. Původní pracovní proud
infrastructure obnovený. Nativní Adam převzal výsledek zde; portálový
returned_to_adam=false v původní účtence se nepřepisuje a není důvodem retry.
Autorita private/combined_pn_20261203/release-result.json,
live-verification.json a completion.json. Tento výsledkový zápis patří
lokálně do příštího balíčku; dokončené p+n se kvůli němu neopakuje.


## 2026-12-14 19:59 CET — iPhone předal požadavek a Mac rozpoznal změnu složky

Hotovo: První skutečný `get_latest_photo` z iPhonu dorazil k Mac workeru.
Místní účtenka měla `state=failed`, `error=FILE_CHANGED` a žádná data fotografie.
Otevřená složka Dokumenty měla stejné inode a jiné zařízení (`st_dev`) proti
uloženému oprávnění. Selhala kontrola složky ještě před výběrem souboru.

Rozhodnutí: Staré oprávnění bez UUID zůstává svázané s přesným zařízením a
inode. Po výslovném místním potvrzení ukládá oprava na macOS UUID svazku z
otevřeného deskriptoru. Stejná složka pak přežije změnu čísla zařízení.
Nesoulad UUID nebo inode zastaví čtení s `DIRECTORY_CHANGED` a stručným
pokynem. Živý worker ani oprávnění se při diagnostice nepřepisovaly.

Další krok: Po samostatném nasazení opravy znovu potvrdit Dokumenty v
místním Cockpitu a povolit čtení. Teprve nový výslovný požadavek může ověřit
skutečný náhled z iPhonu. Původní neúspěšná operace se neopakuje.

Navrhované další kroky: Podle výsledku nového požadavku ověřit případné
stažení jedné fotografie z iCloudu. Při diagnostice mělo 17 z 17 fotografií
příznak `SF_DATALESS`. Fotografie nebyly otevřeny a obsah nebyl stažen.

Technický důkaz: Čtecí SQLite účtenka a metadata složky na živém Macu.
Skutečný systémový dotaz na UUID APFS a syntetická regrese změny zařízení,
nesprávného svazku, starého oprávnění a neopakování požadavku. Přímá sada
konektoru 75 PASS. Zkouška `get_latest_photo` dokládá cestu iPhone–Mac,
nikoli přejímku čtení fotografie či ukázkového `search_whatsapp`.

## 2026-12-14 21:20 CET — První čtení fotografie z iCloudu

**Hotovo**
Místní oprava odděluje stažení fotografie od ověření. Dokumenty už mají
platné oprávnění a Mac je online. Vydaná verze zatím obsahuje jen dřívější
opravu oprávnění k adresáři. Žádná nová operace na iPhonu ani odeslání.

**Rozhodnutí**
Při novém výběru se jen u skutečně staženého zástupného souboru porovnají
obsah při stažení a druhé stabilní čtení. Existující odkaz se nikdy nepřeváže.
Neúspěšná operace se neopakuje.

**Další krok**
Po výslovném p+n vydat opravu a ověřit, že ji používá také samostatný worker.

**Navrhované další kroky**
Ověřit nový požadavek na iPhonu. WhatsApp dál vyžaduje ruční předání,
přejímka místního odesílání je samostatná.

**Technický důkaz**
Třetí žádost byla výběr bez náhledu. Účtenka obsahovala jen kód chyby.
Při reprodukci na Macu změnil přechod z iCloudu na disk mtime i ctime,
zatímco zařízení, inode a velikost zůstaly stejné. Na druhém souboru
se mtime posunul o 100 ns a stažení s kontrolou odkazu prošlo za 1,24 s.
Izolované čtení poslední fotografie prošlo také. Přímá sada konektoru
zahrnula 85 úspěšných testů. Produkční odkazy ani žádosti testy nevytvořily.

## 2026-12-14 21:57 CET — Stažené soubory v osobním konektoru

**Hotovo**
Místní verze přidává volbu Stažené soubory vedle výchozích Dokumentů.
V Cockpitu je samostatné místní povolení, odebrání a výpis tří fotografií.
Živé vydání a303da54 s opravou iCloudu prošlo kontrolou 5/5, worker byl
obnoven. Rozšíření o druhou složku zatím není nasazené.

**Rozhodnutí**
Nový parametr `directory` má dvě povolené hodnoty. Bez parametru zůstanou
Dokumenty. Stažené soubory vyžadují souhlas na Macu. Žádné automatické
přepnutí složky ani opakování požadavku. Odesílání zůstává ruční.

**Další krok**
Po schválení p+n vydat změnu Macu a obnovit samostatný worker.

**Navrhované další kroky**
Po samostatném schválení aktualizovat stejný soukromý Site a ověřit katalog
pluginu. Po místním udělení přístupu ověřit výběr na iPhonu bez odesílání.

**Technický důkaz**
91 testů konektoru, 21 testů Site, TypeScript a sestavení prošly. Místní Site
`feaaf3f` (0.2.2) vychází z vydaného `2162675` (0.2.1). Zkouška s různým
obsahem pod stejným názvem prošla od MCP po ověření bajtů v simulovaném
WhatsAppu. Skutečné Stažené soubory nebyly otevřeny. Žádná skutečná zpráva.

## 2026-12-15 14:45 CET — Doba zálohy Samanthy a odstávka Camina

**Hotovo**
Záloha je ověřená a Camino je opět dostupné. Běh zabral 42 min 36 s,
z toho přibližně 9 min byla služba mimo provoz.

**Rozhodnutí**
Míla chce po /new nejprve vypracovat plán zrychlení. Konkrétní řešení
ani změna bezpečnostních podmínek zatím nebyly schváleny.

**Další krok**
Navrhnout měřitelný postup podle `projects/samantha_external_backup.md`.

**Navrhované další kroky**
Prověřit menší počet operací se soubory, opětovné využití nezměněných
médií a zkrácení odstávky při zachování kontrol obnovitelnosti.

**Technický důkaz**
Recovery `20261215_135802` bez vynechaných položek. Šest obnovených
vzorků a čtyři kontroly databází prošly. U všech 1 647 položek Camina
souhlasí cesty, velikosti a otisky s minulou zálohou.

## 2026-12-15 15:07 CET — Hledání v soukromém WhatsAppu po obnově Macu

**Hotovo**
Připravené vyhledávání textů v jedné povolené konverzaci přes ChatGPT.
Po pádu se potvrdilo původní párování, spojení bylo obnoveno. Místní čtení
a simulace celé cesty prošly. Produkční ověření je samostatný krok.

**Rozhodnutí**
Míla schválil p+n Macu a vydání do stávajícího soukromého pluginu. Po vydání
povolit jeden přesně určený kontakt pro opakované čtení do odvolání. Vypnutí
konektoru nebo vyřazení kontaktu přístup zruší. Odesílání beze změny.

**Další krok**
Ověřit vydání Macu a běh nové verze procesu konektoru.

**Navrhované další kroky**
Vydat stejný soukromý Site, povolit schválenou konverzaci a ověřit dotaz.
Při výpadku ověřit stav původní operace. Nic neposílat přes WhatsApp.

**Technický důkaz**
Data 11192a4f, Site a07d801. Ověřená lokální historie v režimu jen pro čtení,
26 testů Site, TypeScript, sestavení a simulace se dvěma vlákny. Prošlé
úryvky se nevydávají. Úklid zajišťuje také příští kontrola stavu vlastníkem.
Účtenka vydání a rozsah živé přejímky patří do soukromého provozního záznamu.

## 2026-12-15 15:28 CET — Automatické spuštění osobního konektoru

**Hotovo**
Po přihlášení k Macu spouští macOS osobní konektor a po pádu ho obnoví.
Není třeba otevírat terminál. Po řízeném ukončení se nový proces za 10,7 s
přihlásil k soukromému pluginu. Živé vyhledávání ve verzi 0.3.0 bylo před
instalací úspěšně ověřené. Přístup k jednomu chatu zůstal zachovaný.

**Rozhodnutí**
Po výslovném potvrzení globální brzdy běží jediný uživatelský LaunchAgent.
Používá původní Klíčenku, žádná nová oprávnění. Vypnutí čtení v Cockpitu
dál zastaví obsluhu požadavků. Před přihlášením ani při spánku Mac nepracuje.

**Další krok**
Ověřit schválené p+n na Macu a nové spojení po vydání.

**Navrhované další kroky**
Při příštím skutečném přihlášení ověřit stav služby. Kvůli testu Mac nerestartovat.

**Technický důkaz**
Plist prošel kontrolou, launchd hlásí RunAtLoad a KeepAlive. Po SIGTERM nový
PID s čerstvým heartbeat, další spuštění odmítnuto jako BUSY a plugin online.
Předchozí ostrá přejímka je v soukromé účtence release-whatsapp-search-20261215.json.

## 2026-12-15 15:40 CET — Zrychlení zálohy Samanthy, etapy 1–3

**Hotovo**
Místní záloha měří jednotlivé fáze, rozpoznává nezměněné soubory pomocí
indexu a na APFS umí klonovat soubory i nezměněná média Camina. Změnu
obsahu při zachované velikosti a času ověřují testy. Nová ostrá záloha
neproběhla. Výchozí měření na Faltě zůstává 42 min 36 s.

**Rozhodnutí**
Míla zadal etapy 1–3. Původní pořadí zastavení a návratu Camina zůstává.
Přepínač `--no-clones` ponechá pevné odkazy projektu a plné kopie médií.
Bez použitelného indexu se shoda kandidátů ověřuje přes SHA-256, první
přechod ze starého snímku proto může trvat déle.

**Další krok**
Probrat samostatnou etapu 4, která má zkrátit výpadek Camina.

**Navrhované další kroky**
Po schválení změřit přechod ze staré zálohy a další běh s indexem zvlášť.
Ověřit obnovu z obou snímků. Cíl 5–10 minut se zatím nepotvrdil.

**Technický důkaz**
Čtecí náhled na Faltě bez indexu trval 28 min 6 s. Metadata zabrala
95,4 % času. Žádné soubory se nekopírovaly, žádná položka se nepřeskočila.
Nový odhad z indexu je zatím prověřený jen místně.
92 cílených testů prošlo. Místní APFS, 6 000 nezměněných souborů po 1 KiB,
medián tří běhů před úpravou 6,71 s a s indexem 2,51 s. Testovací Camino
převzalo devět médií, databáze vytvořilo znovu. Podrobnosti jsou v
`projects/samantha_external_backup.md`.

## 2026-12-15 15:52 CET — Skupiny a společné hledání ve WhatsAppu

**Hotovo**
Konektor umí vyhledat text v jednom chatu nebo napříč povolenými chaty.
U každého úryvku uvádí konverzaci, autora a datum. Na Macu lze povolit
i skupinu bez názvu a kdykoliv jí přístup samostatně odebrat.

**Rozhodnutí**
Míla schválil p+n Macu, aktualizaci stejného soukromého pluginu a trvalé
čtení dvou dalších přímých chatů a dvou skupin do odvolání. Původní přístup
zůstává. Skupina není příjemce zpráv. Každé povolení je vázané na konkrétní
konverzaci. Vypnutí čtení v konektoru přístupy ruší.

**Další krok**
Ověřit vydání Macu a soukromého MCP 0.4.0 podle provozní účtenky
whatsapp-groups-20261215.json v soukromém adresáři osobního konektoru.
Před opakováním ověřit aktuální stav služby, vydání a pět oprávnění.

**Navrhované další kroky**
Po obnovení nabídky nástrojů ověřit dotaz z iPhonu. Nespolehlivě přiřazený
autor je označený jako neznámý a filtr autora může takový text vynechat.

**Technický důkaz**
Při místním ověření souhlasily oba seznamy členů i vazby starších a nových
identifikátorů. Prošlo 27 testů pluginu, izolovaná integrace MCP s Macem,
10 testů vyhledávání a 6 testů ovládání. Při odebrání a opětovném povolení
během čtení se rozpracovaný výsledek zahodil. Žádné skutečné odesílání.

## 2026-12-15 15:55 CET — Indexy zálohy Samanthy a Codexu

**Hotovo**
Na macOS čte náhled údaje větších složek po dávkách. Při zápisu se
kontrolují identity zdroje, předchozího souboru i nové kopie. Soubory
použité ke klonování z dávky se ověří ještě jednou po dokončení složky.
Obnova fungovala z původního snímku bez indexu i ze dvou nových.

**Rozhodnutí**
Míla zmrazil Camino. Dřívější návrh zkrátit jeho odstávku se odkládá
bez připomínání. Standardní recovery zálohuje PythonMF a vybraná data
Codexu. Živý archiv vyžaduje samostatnou výslovnou žádost. Služba
i dosavadní snímky zůstaly beze změny.

**Další krok**
Při další schválené záloze na Faltu ověřit cíl a šifrování, změřit
přechod ze starého snímku bez indexu a vyzkoušet obnovu do prázdné složky.
První běh porovnává obsahy přes SHA-256 a může být pomalý.

**Navrhované další kroky**
Zvlášť změřit další běh s indexem, ověřit obnovu a porovnat s původními
přibližně 26 minutami za PythonMF a Codex. Cíl 5–10 minut zůstává otevřený.

**Technický důkaz**
98 cílených testů prošlo. Místní APFS, 6 000 souborů po 1 KiB, tři běhy
každého režimu. Medián náhledu bez indexu klesl z 0,520 na 0,247 s,
s indexem z 0,409 na 0,327 s. Počet jednotlivých dotazů na předchozí
soubory při klonování klesl z 6 000 na nulu. Zápis ve dvou sériích
kolísal oběma směry. Na Faltě žádný nový snímek ani index nevznikl.
Podrobnosti jsou v `projects/samantha_external_backup.md`.

## 2026-12-15 16:24 CET — Ověření konektoru a izolace testů přihlášení

**Hotovo**
Soukromý konektor 0.4.0 je online. Po samostatném vydání záloh se na Mac
nasadil jediný commit konektoru f72e7cee. Živé zkoušky souhrnného hledání
i dvou skupin s umělým výrazem prošly. Nastavení služby zůstalo zachované.
Testy přihlášení teď používají vlastní dočasný projekt i na GitHubu.

**Rozhodnutí**
Oprava se týká jen testů a dokumentace. Skutečná instalace dál vyžaduje
projektový Python. Při jeho absenci se nesmí zapsat plist ani spustit služba.

**Další krok**
Ověřit výsledek Cockpit Quality Gate pro přesný commit opravy po odeslání.

**Navrhované další kroky**
Při prvním dotazu z iPhonu zkontrolovat nabídku hledání napříč chaty.

**Technický důkaz**
Původní běh 49564155126 hlásil čtyři chyby. Stejné čtyři chyby se zopakovaly
s prázdným kořenem projektu. Po opravě prošlo všech sedm testů včetně chybějícího
interpretu. Předchozí nasazení konektoru prošlo 266 testy a pěti provozními
kontrolami. Soukromá účtenka whatsapp-groups-20261215.json má stav completed.

## 2026-12-15 16:51 CET — Přílohy WhatsAppu a náhledy pro ChatGPT

**Hotovo**
Místní vývojová větev Data a soukromá kopie MCP 0.5.0 umějí vyhledat
přílohy v jednotlivých povolených chatech i souhrnně. Rozlišují shodu
v názvu nebo popisku a zmínku v okolní zprávě. Pro dostupnou fotku nebo
video lze na vyžádání vrátit jeden zmenšený obrázek. Textové hledání
v dosavadním vydání 0.4.0 už uživatel ověřil z ChatGPT.

**Rozhodnutí**
Přílohy a náhledy vyžadují zvláštní trvalou volbu pro konkrétní chat na Macu.
Dosavadní oprávnění zůstala beze změny. Originály se nepřenášejí. Datum
odeslání neurčuje datum natočení. Vývoj je uložený místně bez vydání.

**Další krok**
Po samostatném schválení začlenit změnu s ohledem na souběžnou práci na
zálohách, vydat Mac a soukromý plugin, ověřit verzi workeru a oba nástroje
na iPhonu. Rozsah přístupu k přílohám zvolí uživatel při aktivaci.

**Navrhované další kroky**
Po přejímce posoudit místní rozbor snímků, rozpoznání podle dodaných
referencí a bezpečný přenos celého videa mimo nynější omezenou frontu.

**Technický důkaz**
Soukromá kopie 437f123 prošla sestavením a 30 testy. Prošlo 35 cílených
testů Pythonu a 7 testů rozhraní. Místní integrace přes MCP a worker
ověřila čtyři rozdílné snímky z umělého videa v JPEG 640 × 360 o velikosti
28 925 B. Na Macu se ověřovala jen metadata, žádné soukromé video se
nedekódovalo. Ověřeno odmítnutí změněné přílohy a starého odkazu po
odebrání a opětovném povolení přístupu. Žádné skutečné odeslání.

## 2026-12-15 17:51 CET — Dokončený úklid záloh na Faltě a příprava p+n

**Hotovo**
Na Faltě zůstaly zálohy z 9. a 15. prosince včetně obou doplňků.
Uvnitř obrazu se uvolnilo 127,93 GB, na samotné Faltě 101,75 GB.
Místní nástroj umí zkontrolovat seznam a uchovat průběžnou účtenku.
Současně byl do main začleněn Datův commit 7a719e42 s podporou hledání
příloh WhatsAppu na straně Macu.

**Rozhodnutí**
Míla zvolil dvě nejnovější dokončené zálohy. Přesnou globální větou
potvrdil jednorázové odstranění 37 starších dokončených záloh, jedné
nedokončené z 29. července a osmi starších doplňků. Automatické mazání
není zapnuté. Živý archiv a služba Camina zůstaly beze změny.
Následně schválil p+n všeho připraveného pro GitHub napříč repozitářem.
Soukromý plugin ChatGPT ani oprávnění k přílohám tato dávka nemění.

**Další krok**
Ověřit výsledek společného p+n z účtenky registrovaného vydání.
Při obnovení relace zkontrolovat GitHub a běžící Cockpit před jakoukoli
další akcí. Dokončený úklid neopakovat.

**Navrhované další kroky**
Při příští schválené záloze vytvořit první index, vyzkoušet obnovu
a samostatně změřit další běh s indexem.

**Technický důkaz**
Úklid skončil v 17:44 CET. Soukromá účtenka pod otiskem c3616fa4 potvrzuje
46 z 46 odstraněných složek. Následný náhled má nula dalších kandidátů.
Před úklidem i po něm souhlasí 12 projektových vzorků a 3 294 otisků
SHA-256 obou doplňků. Kompletní obnova Macu se neprováděla.
Před připojením Datovy větve prošlo 798 testů brány. Podrobnosti jsou
v `projects/samantha_external_backup.md`. Převzetí 7a719e42 proběhlo
přímým posunem z 10357844 při zachování rozpracovaných zápisů.

## 2026-12-15 19:38 CET — Místní archiv a kontrola historie WhatsAppu

**Hotovo**
V místním vývoji umí Cockpit rozlišit chybějící historii na Macu, vynechaný
záznam a nedostupný soubor. Po potvrzení doplní povolený chat z exportu.
Hledání v Macu a archivu uvádí zdroj a omezení. Na zkušebních datech
funguje i volitelná analýza obrazu a hledání podle významu.

**Rozhodnutí**
Původní WhatsApp je jen ke čtení. Živý audit pokryl pouze povolené chaty,
bez přenosu rodinných dat nebo zásahu do zařízení. Chybějící období není
už v místním zdroji. Důvod ani rozdíl vůči iPhonu bez exportu nelze určit.
Oprávnění beze změny. Nové funkce verze 0.6.0 zatím nejsou nasazené.

**Další krok**
Porovnat první uživatelem vybraný export z iPhonu s místní časovou osou
a ověřit, zda vůbec zahrnuje starší období.

**Navrhované další kroky**
Po samostatném schválení vydat Mac a soukromý plugin a ověřit dotaz z iPhonu.
Fyzicky ověřit vybraný externí svazek. Místní přepis řeči čeká na dostupný
Whisper a model. Import přímo ze záloh zůstává nepodporovaný.

**Technický důkaz**
Soukromá kopie 3c66ac4 prošla sestavením a 31 testy. Devět testů rozhraní
a izolovaná integrace ověřily výběr, oba druhy hledání a náhled z archivu.
Místní Vision, FFmpeg a E5 prošly zkouškou na vytvořeném obrázku a videu.
Skutečný audit obsahuje jen souhrny v soukromém úložišti mimo Git.

## 2026-12-15 20:50 CET — Ověření a oprava importu z iPhonu

**Hotovo**
Vybraný export pokrývá období, které na Macu chybí. Místní oprava přiřadí
i názvy s chybně označeným kódováním a zachová popisky vynechaných příloh.
Kontrola před uložením rozlišuje vynechané přílohy a chybějící soubory.
Při hledání videa lze využít také popisky okolních importovaných fotografií.

**Rozhodnutí**
Schválená byla oprava a zkouška. Nasazená verze 0.6.0 zůstala beze změny.
Původní ZIP i WhatsApp zůstaly pouze ke čtení. Žádný trvalý import.
Při nejisté shodě autora či obsahu mohou zůstat výsledky z obou zdrojů.

**Další krok**
Samostatně schválit vydání opravy pro Mac.

**Navrhované další kroky**
Před trvalým importem potvrdit chat a cílové úložiště. Potom ověřit
hledání a náhled z iPhonu. Zmínka v okolí videa sama neurčuje jeho obsah.

**Technický důkaz**
Dvě načtení vybraného ZIPu do SQLite v paměti s kontrolou SHA-256
a simulovaným úložištěm médií. Opakování bez nových či změněných záznamů.
Skutečný zápis souborů a náhled prošly na syntetických datech.

## 2026-12-15 21:42 CET — Místní úložiště historie WhatsAppu

**Hotovo**
Jeden povolený export byl skutečně importován. Porovnání historie,
všech příloh a zdrojového ZIPu prošlo. Místní oprava odděluje výchozí
archiv od Plochy a zachovává párování, oprávnění i původní WhatsApp.

**Rozhodnutí**
Míla zvolil interní SSD mimo iCloud Drive a následné p+n konektoru na Macu.
U původního umístění systém potvrdil synchronizaci s iCloud Drive. Ta může
měnit čas metadat souborů. Při neshodě podpisu dostupnost nepředpokládat.

**Další krok**
Po přesném potvrzení globální brzdy přemístit pouze ověřený nový archiv
do Application Support. Před provedením ověřit aktuální stav na disku.

**Navrhované další kroky**
Porovnat všechny soubory a vazby po přesunu, ověřit místní stav přes macOS,
vydat opravu a ověřit nový proces konektoru. Po ověření odstranit jen dříve
schválený zdrojový ZIP. Samostatnou šifrovanou zálohu zachovat.

**Technický důkaz**
Přesun, opakovaný import a náhledy ověřeny na syntetických datech.
Skutečný náhled přesunu ověřil SHA-256 všech originálů bez změny úložiště.
V době zápisu ještě nebyl ověřen přesun skutečných dat ani vydání opravy.

## 2026-12-15 21:50 CET — Archiv WhatsAppu přesunut mimo iCloud Drive

**Hotovo**
Přesun byl proveden. Databáze historie a místní přílohy jsou v Application
Support. Na původním místě zůstalo nastavení konektoru. Místní hledání
i náhledy fotografie a videa fungovaly bez externího disku.

**Rozhodnutí**
Po přesném potvrzení byla přesunuta pouze data povoleného importu.
Původní WhatsApp i samostatná šifrovaná záloha zůstaly beze změny.
Kontrola místního disku nedokládá smazání dřívějších kopií v cloudu.

**Další krok**
Výsledek p+n ověřit v účtence `14a9ece571c8cc0a08f63adb1dec96a7`.
Při návratu neopakovat přesun ani již dokončené vydání.

**Navrhované další kroky**
Ověřit nový proces konektoru a stav schváleného odstranění zdrojového
ZIPu. Dále vyzkoušet hledání přímo z iPhonu.

**Technický důkaz**
Foundation potvrdila interní úložiště bez iCloudu pro databázi a všechny
místní soubory. Kontrola SQLite, shoda zpráv a SHA-256 jednotlivých
příloh se zdrojovým ZIPem prošly. Párování a oprávnění zůstaly zachované.

## 2026-12-16 13:40 CET — WhatsApp, text a volitelná fotografie

**Stav**
SDK a soukromý MCP 0.7.0 používají stávající frontu, párování a kontrolu
v místním Cockpitu. Lze připravit text, jednu fotografii nebo obojí.
Fotografie se pro samotný text nenačítá. Oprávnění pro hledání nestačí
k odeslání. Návrh i výsledek se dohledávají podle původních ID.

**Ověření**
Prošlo 108 testů WhatsAppu a místního HTTP rozhraní, 11 testů ovládání
a 35 testů MCP a fronty. Smyčka MCP, SDK, worker, Cockpit a zkušební
adaptér ověřila tři varianty, shodu textu, chybějící kontakt a opakování
stejné žádosti. Tři simulované pokusy, žádná skutečná zpráva.
Swift se sestavil. Čtecí kontrola zjistila dostupnou aplikaci a oprávnění
Accessibility i při ukončeném WhatsAppu.

**Omezení a další krok**
Tento zápis dokládá vývoj před vydáním. Vydání ověřit samostatně podle
účtenky Cockpitu, stavu služby a soukromého MCP. Fyzické ověření zápisu
do editoru, náhledu přílohy a výsledku doručení chybí. Do té doby zůstává
ruční dokončení po kontrole v Cockpitu. Přejímku provést pouze po zvláštní
dohodě ve vlastním chatu. Zkoušky nenahrazují důkaz přejímky.

## 2026-12-16 14:25 CET — WhatsApp 0.8.0, oprávnění k odesílání

**Stav**
Vývoj v oddělené pracovní kopii. Mac a soukromé MCP 0.7.0 byly před tímto
krokem vydané. 0.8.0 není vydaná. Žádné skutečné oprávnění ani párování
se nezměnilo. Stávající fronta, návrh a účtenka obslouží text a až deset
souborů. Pouze na přímou žádost s platným místním souhlasem pro všechny
části obsahu smí SDK spustit adaptér bez dalšího kliknutí.

**Ověření**
Samostatně prošlo 166 testů Pythonu, 12 testů ovládání, 38 testů soukromého
MCP, TypeScript, sestavení Site a syntetická integrace. Ověřená cesta
pro více příloh, odvolání, zrušení, konflikty ID i ztrátu odpovědi.
Swift sestaven na Macu. Oddělená kontrola dat bez GUI přijala čtyři
platné varianty a zastavila dvanáct změněných vstupů. Skutečné zprávy ani
soukromé přílohy nebyly odeslány.

**Rizika a další krok**
Ověření fyzického editoru, náhledů, identifikátoru skupiny a důkazů
odeslání stále chybí. Bez přejímky zůstává adaptér uzavřený. Není zaručeno,
že WhatsApp zpřístupní požadované prvky. Samostatně schválit vydání
konektoru a pak přejímku ve vlastním chatu s umělými daty. Nezapisovat
doklad přejímky z automatizovaných testů. Postup a matice omezení jsou
v personal_connector_sdk_relay.md.

## 2026-12-16 16:01 CET — WhatsApp, nastavení dalších příjemců

**Stav**
Mac 0.8.0 vydán z 7b86d8df, soukromé MCP 0.8.0 z bcc2ff40. Živý ping
potvrdil připojený Mac. Místní vypínač je zapnutý. Přejímka odesílání
stále chybí. Nová úprava v pracovní kopii Data je zatím lokální.
Cockpit ukazuje režim každého spárovaného příjemce. Volba pouze textu
platí až po uložení pro jednoho příjemce. Vyhledávání, párování a
automatické odesílání zůstávají oddělené.

**Ověření**
Prošlo 122 testů Pythonu pro WhatsApp a HTTP, 14 testů rozhraní a
samostatná zkouška pravidel Swiftu pro čísla a důkazy odeslání.
V izolovaném Cockpitu na Macu se skutečným WhatsAppem 26.49.74 proběhlo
ověření vlastního účtu bez odeslání. Finální sestavení prošlo za 16 s. Kontrola zachovala rozepsaný text.
Žádný další příjemce nezískal oprávnění a nevznikl doklad o přejímce.

**Rizika a další krok**
Ovládání v popředí závisí na českém rozhraní WhatsAppu. Při ztrátě
zaměření nebo nejisté identitě se zastaví. Pro další příjemce určit
konkrétní rozsah souhlasu. K přejímce je nutná samostatně odsouhlasená
zkouška skutečného odeslání a ověření výsledku. Vlastní zpráva bez
potvrzení stavu nestačí. Nejisté odeslání se nesmí opakovat.

## 2026-12-16 16:12 CET — WhatsApp, skupiny bez předmětu

**Stav**
Po schválení čistého textu pro obě stávající skupiny přijala běžící
verze 0.8.0 nastavení u jedné z nich. Druhou odmítla kvůli prázdnému
předmětu. Přímé kontakty a oprávnění k přílohám zůstaly beze změny.
Místní oprava rozlišuje uložený alias a název ve WhatsAppu. Nemění
skupiny ani databáze WhatsAppu.

**Ověření**
Na skutečných metadatech obou spárovaných skupin prošla izolovaná
zkouška povolení textu a odmítnutí příloh. Kontroly nad umělými daty
odmítly nejednoznačné členství, změnu složení, přejmenování a chybnou
hlavičku. Swift se sestavil. Žádné skutečné odeslání ani přejímka.

**Rizika a další krok**
Po samostatném vydání konektoru znovu ověřit cílovou identitu, uložit
chybějící schválenou volbu v místním Cockpitu a zkontrolovat obě
oprávnění. Fyzicky ověřit dostupnost identifikátoru skupiny a názvu
řádku v rozhraní Macu. Dokud chybí přejímka, odesílání zůstává uzavřené.

## 2026-12-16 18:04 CET — WhatsApp, ověřené přímé texty na Macu

**Stav**
Po vydání 6a684817 mají obě dříve schválené skupiny uložený souhlas
s textem. Fyzicky je ověřený pouze přímý text ve vlastním chatu.
Původní GUI_UNAVAILABLE vyvolala chybějící přejímka ještě před spuštěním
adaptéru. Předchozí ruční zkouška ve WhatsAppu ověřila pouze aplikaci.
Nový adaptér byl po úspěšné přejímce aktivován na tomto Macu, předchozí
soubor je zálohovaný. Nové rozlišení chyb v Pythonu je jen v Data.
Bez publikování či změn oprávnění příjemců.

**Důkaz**
Po samostatném souhlasu proběhlo jediné skutečné odeslání přes
PersonalWhatsAppSender.dispatch v izolovaném místním SDK s jediným
vlastním účtem. Adaptér vrátil sent a read za 21 s. Kontrola historie
potvrdila jeden odpovídající odchozí záznam ve správném chatu.
Běžné SDK nad živou konfigurací potvrdilo automatický text a odmítlo
skupiny i přílohy. MCP 0.8.0 online. Koncept ve vlastním chatu zachován.

**Rizika a další krok**
Podrobný dotaz na stav přes samostatný požadavek MCP skončil HTTP 401.
Ověřit whatsapp_status z běžného autorizovaného chatu na iPhonu.
Odeslání jinému člověku nebylo předmětem zkoušky. Původní operace
neopakovat. Další text vyžaduje nový výslovný pokyn. Při dalším vydání
zachovat přesný ověřený soubor adaptéru a zkontrolovat otisk i verzi.

## 2026-12-16 18:23 CET — WhatsApp, ověření odchozích zpráv

**Stav**
Autonomní text z běžného ChatGPT prošel až ke skutečnému přímému
příjemci. Po samostatném souhlasu byla opravena jediná původní účtenka.
Místní SDK i soukromý MCP nad stejnou operací potvrzují odeslání
a doručení. Přečtení není prokázáno. Zpráva se neopakovala.

**Důkaz**
V historii odpovídal právě jeden nový odchozí text s časem odeslání,
identitou účtu a bez chyby. WhatsApp zobrazil Doručeno. Původní
adaptér vyžadoval důkaz z okna a SDK dále historii nekontrolovalo.
Přesná dílčí podmínka v okně nebyla logována. Zdrojový kód opravy
v Data zavádí ověření přes povolenou přímou historii a pozdní potvrzení
přes send-status. Beze změny nativního adaptéru či schválených režimů.
Prošlo 13 izolovaných testů důkazů a 38 testů soukromého MCP a relay.

**Rizika a další krok**
Nové ověřování zatím nebylo vydáno. Při vydání zachovat již ověřený
otisk binárky. Bez nové žádosti žádné fyzické odeslání. Přílohy
prověřeny pouze na syntetických datech. Skupiny a přílohy zůstávají
mimo fyzicky převzaté režimy. Podrobnosti viz personal_connector_sdk_relay.md.

## 2026-12-16 18:52 CET — Import souborů z ChatGPT do WhatsAppu

**Stav**
V pracovní kopii Data je import jednoho souboru z ChatGPT pro konkrétního
příjemce. Doprovodný text a přílohy jdou stávající cestou send_whatsapp.
V Cockpitu je nový zdroj ve výchozím stavu vypnutý. Soukromý MCP 0.9.0
má samostatný lokální zdroj s migrací 0002. Bez vydání a změny živých oprávnění.

**Důkaz**
Prošlo 11 izolovaných testů importu a 15 testů rozhraní konektoru.
Zkouška přes místní MCP a SDK doložila shodu SHA-256, popisku a jediného
nového odchozího záznamu v syntetické historii. Opakování téhož ID
nevyvolalo druhou akci. Žádné skutečné odeslání.

**Rizika a další krok**
Ověřit po samostatném vydání, zda ChatGPT na iPhonu předá konkrétní
vytvořený obrázek a podporovaný odkaz, nejdřív pouze importem.
Skutečný adaptér má dosud převzatý přímý text. Přílohy vyžadují
samostatnou přejímku a přesná oprávnění. Zachovat stávající otisk
adaptéru. Viz personal_connector_sdk_relay.md.

## 2026-12-16 22:06 CET — Ověření původu při změně regionálního serveru

**Stav**
Kontrola z iPhonu v MCP 0.9.6 potvrdila shodu úplného UUID a tvar delegovaného
SAS. Původ zůstal zablokovaný. Nový otisk se podařilo přiřadit regionálnímu
účtu, starší zůstává neurčený. Lokálně připraven soukromý MCP 0.9.7 (083c628),
SDK a worker s ověřením organizace přes HTTPS před použitím podepsané adresy.
Žádný další staticky povolený účet. Produkce zůstala na 0.9.6.

**Důkaz**
Na dvou veřejných koncových bodech odpovídajících novému otisku potvrdily
anonymní dotazy přes TLS 1.3 stejnou autoritu jako veřejná metadata OpenAI
u Microsoftu. Bez adresy souboru, skutečného ID nebo SAS. Prošlo 61 testů
pluginu, sestavení a zkouška 12 nástrojů v místním Workeru, 31 testů SDK
a shoda obou validátorů u 4 668 regionálních variant. Šest lokálních importů
testovacího PNG se simulovaným HTTPS. Změna serveru při opakování téhož
požadavku vrátila stejnou účtenku bez druhého stažení. Žádné odeslání.

**Rizika a další krok**
Vstupní kontrola nedokazuje platnost podpisu. Skutečný import z iPhonu zatím
neověřen. Po samostatném schválení vydat jen konektor, aktualizovat worker
a soukromý plugin. Začít inspekcí, ke skutečnému importu vyžádat výslovný
pokyn. Podrobnosti jsou v personal_connector_sdk_relay.md.

## 2026-12-16 21:49 CET — Delegované SAS a porovnání UUID souboru

**Stav**
Po schválení pouze soukromého pluginu vydán MCP 0.9.6 (166aa2a, verze
Sites 17). Živý ping potvrdil 0.9.6 a online Mac, zůstal jen účet vlastníka.
Odpovídající změna SDK je lokální. Žádné nasazení na Mac ani push na GitHub.
Azure nemá povolený žádný server.

**Důkaz**
V 0.9.5 se na testovacím odkazu s UUID a scid zopakovala kombinace
missing a invalid_fields z iPhonu. Tyto příčiny u originálu nejsou potvrzeny.
Prošlo 60 testů pluginu, sestavení, lokální Worker s 12 nástroji a 16 testů
importu v SDK. Shoda 330 starších případů a 2 120 variant Azure včetně
odmítnutí změny jediného znaku. Pět lokálních importů testovacího PNG
se simulovaným HTTPS, shodou SHA-256 a stejnou účtenkou při opakování.
Nepoužita skutečná příloha. Žádné návrhy ani odeslání WhatsApp.

**Rizika a další krok**
V původním chatu pouze inspect_chatgpt_file, předat výhradně bezpečnou
diagnostiku. Prověřit blob_path_shape, blob_binding a blob_sas_issue.
Nezávisle doložit původ přesného účtu před jakýmkoli povolením. Hostitele
nelze potvrdit ze stejného otisku ani z názvu rodiny účtů.
Viz personal_connector_sdk_relay.md.

## 2026-12-16 21:35 CET — Původ odkazu a ověření souboru v Azure Blob

**Stav**
Soukromý MCP 0.9.4 (8081c32) byl vydán pro vlastníka. Kontrola z iPhonu
rozpoznala sediment ID a Azure Blob, v první části cesty a parametrech
ID nenalezla. Skutečný účet a vazba původního obrázku zůstávají neověřené.
Lokální MCP 0.9.5 (899e2d1) a SDK nyní kontrolují celý název serveru,
přesné ID za kontejnerem a krátkodobé čtení jediného objektu.
Obě nastavení pro Azure jsou prázdná. Žádný nový původ nebyl povolen.

**Důkaz**
58 testů pluginu, sestavení, 12 nástrojů v lokálním Workeru a 15 testů
importu v SDK. Shoda 330 starších případů a 1 040 případů pro Azure
s testovacím účtem. Čtyři izolované importy testovacího PNG, u každého
jedno simulované stažení, shodné SHA-256 a stejná účtenka při opakování.
Bez skutečného přenosu, návrhu nebo odeslání.

**Rizika a další krok**
Po samostatném vydání MCP spustit jen inspect_chatgpt_file nad původní
přílohou. Bez nezávislého ověření konkrétního účtu a jednoznačné vazby
na soubor ponechat přístup uzavřený. Nepřebírat soukromé URL ani ID.
Podrobnosti v personal_connector_sdk_relay.md.

## 2026-12-16 21:09 CET — Ověření sediment ID a diagnostika serveru

**Stav**
Živý plugin 0.9.3 přijal při kontrole na iPhonu sediment_uri a other_https.
Soukromý zdroj 8081c32 pro 0.9.4 umí rozpoznat jednoduché sediment ID
a ověřit jeho shodu s odkazem. Do SDK předává běžné ID. Diagnostika
rozlišuje server a shodu bez stažení či předání na Mac. Jediným povoleným
serverem pro stažení zůstává files.oaiusercontent.com.

**Důkaz**
Prošlo 56 testů MCP a sestavení. Všech 330 dřívějších případů zůstalo
shodných s 0.9.3 i SDK. Tři izolované importy testovacího PNG včetně
sediment ID ověřily po jednom stažení, shodu SHA-256 a stejnou účtenku
při opakování. Žádné skutečné stažení, návrh ani odeslání.

**Rizika a další krok**
Po samostatném vydání pluginu vyzkoušet jen inspect_chatgpt_file na
původní příloze. Pro identifikaci serveru použít výhradně bezpečnou
diagnostiku. Původní výsledek neumožňuje zjistit konkrétní server.
Další hostitel vyžaduje samostatné doložení důvěryhodnosti a shody ID.
Podrobnosti viz personal_connector_sdk_relay.md.

## 2026-12-16 20:51 CET — Rozlišení odkazů na přílohu bez importu

**Stav**
Mac 773ec31b a soukromý MCP 0.9.2 jsou online. Vydání ověřilo
348 testů a 5 provozních kontrol. Mobilní zkouška skončila před frontou.
ID začínalo schématem URI. Odkaz ke stažení neměl povolenou předponu.
Přesné schéma ani doménu z této odpovědi nelze určit.

**Důkaz**
Šest různých syntetických dvojic vyvolalo v 0.9.2 stejnou odpověď.
Lokální MCP 0.9.3 (e2dd1f7) přidává inspect_chatgpt_file se stejnou
validací jako import. Prošlo 53 testů a sestavení. Ve 330 případech se
stará i nová pravidla a SDK shodly. Kontrola nepřistupuje k databázi ani
k síti. Původní pokus se neopakoval. Žádné skutečné odeslání.

**Rizika a další krok**
Po samostatném vydání pluginu v původním chatu vyzkoušet jen
inspect_chatgpt_file na konkrétní příloze. Pro vyhodnocení stačí
diagnostika bez ID, cest a adres. Neodvozovat adresu ze schématu,
neměnit povolené zdroje, nic automaticky neimportovat ani neposílat.
Viz personal_connector_sdk_relay.md.

## 2026-12-16 20:11 CET — Kontrola ID příloh z ChatGPT

**Stav**
Po vydání soukromého MCP 0.9.1 potvrdil ping připojený Mac.
Mobilní pokus skončil INVALID_FILE_ID před zařazením do fronty.
Obě pole byla neprázdná, skutečné ID ani platnost odkazu neznáme.
Dosavadní MCP i SDK vyžadovaly předponu file- či file_.
Lokální oprava SDK a MCP 0.9.2 (soukromý zdroj 8065dc2) umožňuje
další bezpečné identifikátory s ověřenou shodou v odkazu.

**Důkaz**
Prošlo 50 testů MCP a 13 testů SDK pro import. Obě kontroly rozhodly
shodně ve 306 syntetických případech. Dvě zkoušky pouze importu,
jedna s dosavadním ID a druhá s UUID, ověřily každá právě jedno
stažení a shodu SHA-256 bez návrhu a bez volání odesílače.

**Rizika a další krok**
Vydání opravy vyžaduje obě části, nejprve Mac a pak soukromý plugin.
Nepřenášet změny Pošty. Po vydání ověřit ve zdrojovém chatu pouze
import na nový výslovný pokyn. Při chybě předat jen bezpečnou
diagnostiku. Bez automatického opakování, změn oprávnění a odeslání.
Viz personal_connector_sdk_relay.md.

## 2026-12-16 19:56 CET — Diagnostika samostatného importu obrázku

**Stav**
Mac s vydáním e1cc9f45 je připojený. V Cockpitu je povolený zdroj
obrázků z ChatGPT. Soukromý MCP 0.9.0 při pokusu odmítl vstup před
zařazením do fronty. Nebyl uložen původní odkaz ani parametry.
Přesný důvod není zpětně prokazatelný. Verze 0.9.1 připravená
v soukromém zdroji 3ed8d37 rozlišuje chyby bez ukládání vstupů.

**Důkaz**
V době kontroly nebyl v relay žádný import, po povolení zdroje nebyla
na Macu nová úloha, návrh ani odeslání. Prošlo 47 testů MCP,
TypeScript, sestavení a samostatný test importu do izolovaného SDK.
Syntetický PNG měl správný SHA-256, jedna odpověď na původní operaci
nevyvolala druhé stažení. Nevznikl návrh ani volání odesílače.

**Rizika a další krok**
Ověřit vydání 0.9.1 samostatně pro soukromý plugin. Poté zkusit pouze
import původní přílohy v původním chatu. Bez dostupné reference
skončit a sdělit diagnostic.reason. Žádné automatické opakování,
žádná náhrada souboru ani odeslání textu. Přejímka odesílání příloh
zůstává samostatná. Podrobnosti viz personal_connector_sdk_relay.md.

## 2026-12-16 22:33 CET — Příjem fotografie z ChatGPT a kontrola WhatsAppu

**Hotovo**
Obrázek dorazil z ChatGPT do SDK. Při jediném povoleném testu do vlastního
chatu se odeslání nespustilo. Na Macu je ověřena nová lokální kontrola
připravenosti chatu, která končí ještě před výběrem souboru.

**Rozhodnutí**
Povolit fotografie až po průkazné fyzické zkoušce. Souhlas platil pro jeden
test do vlastního chatu. Tento pokus se nebude opakovat.

**Další krok**
Pro novou přejímku opraveného adaptéru získat samostatný souhlas.

**Navrhované další kroky**
Před aktivací ověřit náhled, přesný popisek, shodu bajtů v historii
a zachování funkčního textového režimu.

**Technický důkaz**
Účtenka importu souhlasila s návrhem. Chybí ověření příloh. U testu
send_attempted=false a žádná nová odchozí zpráva. Kontrola načtení chatu
prošla na Macu za 2,67 s, následovalo ověření vlastního účtu. Odvolání
oprávnění v izolovaném testu znemožnilo přijetí připravené fotografie.

## 2026-12-16 22:39 CET — Výsledek druhé zkoušky ve vlastním chatu

**Hotovo**
Opravený adaptér se při ověřování kontaktu zastavil před vložením přílohy.
Kontrola nezjistila žádnou novou odchozí zprávu. Fotografii nelze zatím
automaticky odeslat, textový režim se nezměnil.

**Rozhodnutí**
Samostatný souhlas platil pouze pro druhou zkoušku ve vlastním chatu.

**Další krok**
Prověřit předvídatelnost výběru kontaktu bez jakéhokoli odesílání.

**Navrhované další kroky**
Při dalším vývoji odlišit neúspěšný výběr od chybějícího zaměření macOS.

**Technický důkaz**
Jedno zavolání nové binárky, send_attempted=false. Samostatná kontrola
identity bez odesílací funkce prošla, přejímka příloh zůstala vypnutá.

## 2026-12-17 06:23 CET — Kontrola vlastního chatu i při minimalizaci

**Hotovo**
Na Macu se podařilo opakovaně ověřit vlastní kontakt i po obnovení
minimalizovaného okna. Adaptér také rozliší chybějící zaměření od neúčinného
výběru. Běžící verze a oprávnění zůstaly zachované.

**Rozhodnutí**
Použít jediný stisk ověřeného řádku, potvrdit přechod a totožnost kontaktu.
Při nejasném výsledku neopakovat stisk.

**Další krok**
Před novým fyzickým testem fotografie vyžádat samostatný souhlas.

**Navrhované další kroky**
Při případné přejímce ověřit náhled, přesný popisek a shodu souboru
v jediném novém odchozím záznamu. Zachovat přejatý textový adaptér.

**Technický důkaz**
Pět ověření identity, dvě po minimalizaci. Samostatná kontrola sestaveného
adaptéru potvrdila nulový počet odeslání. Prošlo 19 cílených testů.

## 2026-12-17 06:34 CET — Dokončení jednoho otevřeného náhledu

**Hotovo**
Ověřeno jediné odeslání zkušebního PNG s popiskem do vlastního chatu.
Záhlaví v náhledu chybělo. Původní automat skončil unknown, poslední stisk
byl na pokyn vlastníka samostatný. Kontrola příjemce v náhledu i vyhodnocení
úplného jména dokumentu jsou opravené lokálně.

**Rozhodnutí**
Samostatnou účtenku nepočítat jako přejímku automatiky. Při nejasném
výsledku nikdy automaticky neopakovat odeslání.

**Další krok**
Případnou další skutečnou zkoušku omezit na nový samostatný souhlas.

**Navrhované další kroky**
Ověřit automatický průchod bez pomoci a samostatně posoudit kontakty,
u nichž náhled nezobrazí ověřitelné číslo. Neměnit přejímku textů.

**Technický důkaz**
Před stiskem nula nových zpráv, po něm jediná s přesným souborem,
časem odeslání a popiskem. Ověřena shoda SHA-256 a zamítnutí odlišného
popisku. Doručení ani přečtení nejsou doložené.

## 2026-12-17 20:22 CET — První automatické odeslání zkušebního obrázku

**Hotovo**
Obrázek s popiskem odešel do vlastního chatu bez ručního zásahu.
SDK ověřilo odeslání a obsah z historie aplikace WhatsApp.

**Rozhodnutí**
Samostatný souhlas platil pro jeden test. Provozní adaptér a oprávnění
zůstaly beze změny. Výsledek neprokazuje doručení ani přečtení.

**Další krok**
Před případným vydáním prověřit časovou rezervu a vázání dalších příjemců.

**Navrhované další kroky**
Odděleně ověřit úplnou cestu z iPhonu včetně přenosu skutečného souboru.
Čtvrtý test už neopakovat.

**Technický důkaz**
Jeden nový odchozí dokument, shodný název, velikost, SHA-256 a popisek.
Automatické vyhodnocení historie změnilo unknown na sent bez opakování.
Lokální zkouška se simulovaným stažením trvala od spuštění adaptéru 57,2 s.

## 2026-12-17 21:14 CET — Výběr ověřené verze pro fotografii

**Hotovo**
Konektor umí vybrat ověřený adaptér pro jedinou fotografii v přímém
chatu a zachovat původní adaptér pro samotný text.

**Rozhodnutí**
Míla schválil vydání i aktivaci se stávajícími oprávněními. Bez nových
zpráv, opakování starých pokusů nebo změn povolených kontaktů.

**Další krok**
Po vydání ověřit obě možnosti přes soukromý plugin.

**Navrhované další kroky**
Při novém výslovném pokynu ověřit zobrazení identity příjemce v náhledu.
Samotné jméno u skrytého záhlaví jiného kontaktu nestačí.

**Technický důkaz**
Shodná chyba v relay a SDK vznikla před odesláním. V izolovaném prostředí
prošly obě skutečné binárky kontrolou bez odeslání. Žádné rozšíření na
skupiny, videa, dokumenty nebo více příloh. Prošlo 70 cílených testů.

## 2026-12-17 22:14 CET — Výběr souboru při pomalé odezvě macOS

**Hotovo**
Místní verze počká na správné pole, ověří úplnou cestu k souboru a při
selhání výběru předá ChatGPT konkrétní důvod bez údajů o příjemci a souboru.

**Rozhodnutí**
Použít stávající adaptér a účtenku. Automaticky lze zrušit pouze vlastní
rozpracovaný výběr před pokusem o otevření souboru.

**Další krok**
Před aktivací ověřit novou verzi v samostatně schválené zkoušce.

**Navrhované další kroky**
Při pozdějším ověření jiného příjemce zachovat kontrolu telefonního čísla
v náhledu. Starou operaci neopakovat.

**Technický důkaz**
Dialog se objevil až po ukončení procesu. Čtení skutečného okna potvrdilo
samostatné pole pro cestu vedle hledání. Stará cesta při simulaci neprošla.
Prošlo 38 testů a kontrola nového sestavení bez odeslání. Skutečné odeslání
novým sestavením zatím neověřeno.

## 2026-12-17 22:24 CET — Poslední zkouška výběru souboru

**Hotovo**
Jediná schválená zkouška č. 5 skončila před odesláním. Oba zbylé dialogy
byly po kontrole samostatně zavřené. Žádná rozpracovaná zpráva.

**Rozhodnutí**
Pokus neopakovat, sestavení nepřevzít do provozu.

**Další krok**
Případnou změnu způsobu předání přílohy projednat samostatně.

**Navrhované další kroky**
Prověřit předání souboru přes schránku s kontrolou náhledu a originálu.

**Technický důkaz**
ATTACHMENT_PATH_DIALOG, žádná nová odchozí zpráva ve vlastním chatu.
Zkouška fileURL v oddělené schránce macOS potvrdila shodu SHA-256.
Vložení do WhatsAppu se nezkoušelo.

## 2026-12-17 22:49 CET — Jedna fotografie ze schránky Macu

**Hotovo**
WhatsApp přijal fotografii přímo ze schránky. Po samostatném dokončení
otevřeného náhledu je ve vlastním chatu jedna zpráva s přesným popiskem.

**Rozhodnutí**
Samostatné dokončení původního náhledu se eviduje odděleně. Žádné další
odeslání ani aktivace nové verze.

**Další krok**
Vyřešit kontrolu fotografického náhledu bez jména souboru.

**Navrhované další kroky**
Prověřit bezpečné přiřazení výsledného JPEG k ověřenému původnímu PNG.

**Technický důkaz**
56 cílených testů. Jeden ověřený účet, jedna testovací karta, jediné vložení
a jediný stisk. Původní výsledek unknown ve fázi clipboard_preview. Samostatně
ověřena shoda obsahu, rozměrů a popisku v historii. Bajty se převodem změnily.

## 2026-12-17 23:07 CET — Automatická kontrola fotografie ze schránky

**Hotovo**
Lokální kontrola jedné fotky před popiskem a stiskem. V SDK doplněna kontrola
převodu na JPEG ve spojení se značkou stisku a potvrzením z historie.

**Rozhodnutí**
Zachovat přesný otisk originálu a samostatné ověření příjemce. Nepotvrzené
operace neopakovat. Žádné nasazení ani další odeslání.

**Další krok**
Ověřit skutečnou geometrii náhledu a samostatné dokončení v odemčené relaci
pouze s novým souhlasem pro vlastní chat.

**Navrhované další kroky**
Před aktivací samostatně ověřit přesné sestavení a podporovaný rozsah příloh.

**Technický důkaz**
134 testů. Čtyři samostatné simulace se skutečnou dvojicí z dřívější zkoušky.
Původní doklad zůstal nezměněný. Přístup k AX a snímání při místní kontrole
dostupný, relace nebyla připravena. Bez zkoušky nového sestavení v živém chatu.

## 2026-12-17 23:19 CET — Oprava výřezu fotografie na Retina displeji

**Hotovo**
Jediný další pokus ve vlastním chatu skončil před vložením popisku a před
stiskem. Lokální oprava výřezu při poloze na půlbodu a převodu barev do sRGB.

**Rozhodnutí**
Původní unknown uzavřít bez opakování. Po změně editoru náhled ponechán
uživateli. Bez aktivace a bez změny oprávnění.

**Další krok**
Živá přejímka opraveného sestavení zůstává otevřená.

**Navrhované další kroky**
Případný další test až po samostatném souhlasu a s prázdným editorem.

**Technický důkaz**
Při kontrole nula nových odchozích zpráv. Samostatný panel mimo WhatsApp
reprodukoval 600 průhledných pixelů. S opravou nula, porovnání prošlo.
Změněný okraj test stále odmítá.

## 2026-12-17 23:28 CET — Přejímka jedné fotografie ze schránky

**Hotovo**
Jeden schválený pokus ve vlastním chatu proběhl automaticky včetně popisku,
stisku Odeslat a ověření přes historii. Žádný další pokus.

**Rozhodnutí**
Schválené p+n zahrnuje odesílání jedné fotografie. Beze změny pravidel
pro kontakty, zdroje, skupiny, další přílohy a dosavadní samostatné texty.

**Další krok**
Ověřit vydání a aktivaci sestavení c062ce612848 z dokladů bez další zprávy.

**Technický důkaz**
WhatsApp 26.49.74, simulované stažení v odděleném SDK, skutečné odeslání,
jeden nový odchozí záznam, shoda obrázku i popisku. Za 24,1 s potvrzeno
sent s direct_history. Provoz z iPhonu k jinému příjemci neověřen.

## 2026-12-18 10:19 CET — WhatsApp, hledání fotografií podle obrazu

**Hotovo**
Volitelná místní indexace obrazu v Cockpitu po jednom chatu, po dávkách
do 20, se zastavením a opakovaným použitím hotových výsledků.
Stávající MCP předá textový dotaz, zůstává kontrola přístupu i náhledů.

**Rozhodnutí**
Na Mílův pokyn ukončen vývoj odesílacího adaptéru. Pro hledání použít
stávající místní SigLIP 2 a soukromý archiv. Bez dalších kopií fotografií,
bez automatické analýzy při vyhledávání.

**Další krok**
Samostatně schválit nasazení a rozsah indexace rodinných fotografií.

**Navrhované další kroky**
Po indexaci ověřit české dotazy a náhledy přímo z iPhonu. Nulový výsledek
není důkazem, že fotografie neexistuje.

**Technický důkaz**
Lokální model na pěti zkušebních obrázcích vybral pro všechny čtyři české
dotazy správný první výsledek. Opakování indexace přeskočilo všech pět.
Zkouška s 8 000 simulovanými řádky měřila rychlost, nikoli přesnost.
Testy pokrývají také odvolání oprávnění, změnu originálu a souběh s E5.

## 2026-12-18 10:53 CET — Ověření archivu WhatsAppu po změně času metadat

**Hotovo**
Hledání podle obrazu nasazeno v 5726ca31, vzorek zpracován. Následná
lokální oprava ověření reaguje na odchylku ctime u souborů v importu.

**Rozhodnutí**
Při shodě ostatních údajů ověřit SHA-256 celého obsahu a držet jen omezenou
paměť úspěšných kontrol. Původní metadata neměnit při čtení. Oddělit kontrolu
souborů od omezené transakce WhatsAppu a před výstupem ověřit oprávnění.

**Další krok**
Oprava zatím bez vydání. Při schváleném p+n zkontrolovat i samostatný worker.

**Navrhované další kroky**
Po nasazení ověřit náhled z importu na iPhonu. Další indexace je samostatný krok.

**Technický důkaz**
Přímá zkouška nad archivem v režimu čtení potvrdila všechny dostupné originály
a tři náhledy. První dotaz napříč chaty trval 25,8 s, opakovaný 4,0 s.
Otisk databáze se nezměnil. Negativní testy pokrývají také záměnu souboru
při stejné velikosti a mtime, změnu při čtení a odvolání oprávnění.

## 2026-12-18 13:02 CET — Galerie fotek z WhatsAppu v chatu

**Hotovo**
Místně lze sestavit galerii až pěti vybraných náhledů, procházet je prstem
či šipkami, zvětšit je a zobrazit datum odeslání.

**Rozhodnutí**
Použít rozhraní uvnitř chatu a už schválené náhledy bez veřejných adres.
Zachovat původní dobu platnosti a oprávnění.

**Další krok**
Připravit samostatné vydání soukromého pluginu 0.10.0.

**Navrhované další kroky**
Na iPhonu zkontrolovat, že uživatel uvidí obrázky, vybere snímek,
zvětší jej a přejde na další.

**Technický důkaz**
69 testů pluginu a pět zkušebních náhledů přímo z SDK bez další úlohy
pro Mac. Ovládání prošlo simulací. Skutečné vykreslení zůstává neověřené.

## 2026-12-18 13:13 CET — Vydání soukromé galerie

**Hotovo**
Plugin 0.10.0 běží v Sites jako soukromá verze 19 se stejnou identitou pluginu.

**Rozhodnutí**
Míla schválil nejdřív vydání pluginu a poté push projektového zápisu na GitHub.

**Další krok**
Ověřit galerii přímo v běžném chatu na iPhonu.

**Navrhované další kroky**
Při zkoušce zkontrolovat viditelný obrázek, listování a zvětšení.

**Technický důkaz**
Sites potvrdil úspěšné vydání. Živý ping vrátil 0.10.0 a Mac online.
Stránka konektoru již uvádí nástroj galerie. Původní relace Codexu nástroj
ještě nenabízí. Vykreslení v chatu čeká na přejímku.

## 2026-12-18 13:37 CET — Přejímka galerie na iPhonu a oprava předávání

**Hotovo**
Uživatel potvrdil pět připravených náhledů v 0.10.0 a žádnou viditelnou
fotografii. Místní oprava předává JPEG bloky a umí je převzít z obálky
ChatGPT. Nabízí také dočasný odkaz na stejnou sadu v soukromé galerii.

**Rozhodnutí**
Přejímka vyžaduje všech pět skutečně viditelných fotek přímo v chatu.
Úspěšné načtení záložní stránky se ověřuje samostatně.

**Další krok**
Vydání soukromého pluginu 0.10.1 po schválení.

**Navrhované další kroky**
Zopakovat stejný dotaz v nativním chatu a zkontrolovat všech pět fotek.
Pokud se karta neobjeví, ověřit funkčnost soukromého odkazu.

**Technický důkaz**
72 testů pluginu, sestavení, místní Worker a pět syntetických fotografií
z SDK v obou cestách. Fyzické zobrazení opravy na iPhonu dosud neověřeno.

## 2026-12-18 13:43 CET — Vydání opravy galerie

**Hotovo**
Soukromý plugin 0.10.1 běží v Sites jako verze 20. Stejný účet může otevřít
záložní stránku pro náhledy.

**Rozhodnutí**
Míla schválil vydání soukromého pluginu a následný push zápisu o opravě.

**Další krok**
V nové konverzaci ChatGPT na iPhonu ověřit všech pět fotek přímo v chatu.

**Navrhované další kroky**
Pokud se karta neobjeví, otevřít z téže odpovědi soukromou galerii ještě
během platnosti výsledků a zaznamenat stav obou zobrazení.

**Technický důkaz**
Sites potvrdil publikaci pro původní soukromý plugin. Živý ping potvrdil
0.10.1 a Mac online. Záložní stránka vrátila HTML, čtení bez identity
skončilo odpovědí 401. Skutečné zobrazení fotek na iPhonu čeká na přejímku.
