# Čtecí PoC hledání fotografií — P0

Schválený rozsah z 29. 11. 2026: systémová knihovna Apple Photos na Macu,
nejvýše 100 jedinečných identit pro metadata a 20 pracovních JPEG s náhledy.
Bez AI, HTTP rozhraní, úprav či mazání Fotek, exportu originálů, plánovače a nasazení.
Projektový kontext: project-cockpit; nový TVBCP se nezakládá.

## Implementace

- app/photo_search_pilot.py validuje pevné operace build/request/result,
  kontroluje hashe sestaveného pomocníka a ukládá soukromou žádost před spuštěním.
- scripts/photo_search_pilot.py je místní CLI. Stav výsledku nikdy nespouští práci.
- scripts/photo_search_pilot.swift je samostatná podepsaná aplikace s PhotoKit.
  Text nativního hledání se předává jako parametr AppleEventu do pevného handleru,
  nikoliv interpolací uživatelského dotazu do kódu. Využívá veřejné rozhraní Fotek,
  nikoliv interní databázi. Shoda ID AppleScriptu a PhotoKit se musí potvrdit přesně.
- Operace status a authorize nečtou snímky. search a sample rezervují metadata
  v soukromé společné evidenci; export vyžaduje dříve vybrané ID a má samostatný
  limit 20. Zámek serializuje nativní práci. Originály a fotografie se nemění.
- Vlastní aplikace je mimo Desktop v Library/Application Support/SamanthaPhotoSearchPilot.
  Sestavení není instalace LaunchAgentu ani nasazení do Cockpitu.

## Souhlas systému

PhotoKit nemá samostatnou čtecí úroveň TCC. Pomocník požádá o přístup ke knihovně,
ale jeho kód nenabízí knihovní mutace. Potvrzení provádí člověk v macOS.
Automatizace nativního hledání může následně vyžádat další souhlas k ovládání
aplikace Fotky. Žádné TCC resety, čtení TCC databáze ani obcházení systémového dialogu.

## Soukromí a obnova

Všechny žádosti, odpovědi, ID, evidence a kopie zůstávají v soukromém adresáři.
CLI vrací jen agregovaný stav a cestu k soukromému výsledku. Do Git záznamů ani
sdílených logů se nekopírují dotazy, ID fotek, GPS či obrázky.

Každá žádost má UUID a trvalý záznam před spuštěním. Opakování stejného UUID
pouze čte původní výsledek; stejnému ID nelze přiřadit jiný vstup. Nativní started
soubor brání opakovanému exportu po nejistém pádu. Neúspěšná rezervace může zůstat
spotřebovaná a vyžaduje posouzení; žádný automatický retry, reset kvót ani úklid.

## Limity a důkaz

Snímek se nejprve načítá bez sítě. Povolené načtení z iCloudu je výslovná volba
omezeného exportu. Zaznamenává se pozorování cloud-only stavu a průběhu stahování.
Jedna nulová cloudová odpověď není důkaz, že byly prověřeny všechny cloudové snímky.
Pracovní JPEG má nejvýše 1600 px, náhled 320 px; fresh render neuchovává původní EXIF.
Každý JPEG nejvýše 600 KiB, celkem nejvýše 20 dvojic. Před exportem se kontroluje
alespoň 3 GiB volného místa. Interní iCloud cache není tímto limitem řízena.

## Stav P0

Původní sestavení prošlo13 nativními kontrolami a46 cílenými testy. První
programové brány786 a800 testů PASS prokázaly kód a průběžnou dokumentaci.
Skutečná autorizace původní aplikace prošla a PhotoKit přečetl20 snímků
z omezeného měsíčního intervalu. První export vytvořil6 úplných dvojic JPEG
plus náhled, dohromady přibližně2,14MiB. Sedmá rezervace zůstala neúplná,
protože původní enkodér odmítl příliš velký JPEG. Evidence se nemaže ani neresetuje.

Nativní textové hledání skončilo AppleEvent chybou-1712 (timeout). Samotný kód
nerozlišuje, zda příčinou bylo systémové potvrzení, stav aplikace Fotky nebo
skriptování. Výsledek se nesmí označit za důkaz fungujícího obsahového hledání.

Opravený enkodér postupně snižuje kvalitu/rozměr a vyhověl regresi se syntetickým
šumovým obrázkem. Skriptování se inicializuje a vykonává na hlavním vlákně
aplikace. Nový helper prošel14 nativními kontrolami bez čtení knihovny a48
cílenými Python/registračními testy. Výslovný rebuild zachovává předchozí
artefakty a účtenky, nekopíruje ani neresetuje knihovní evidenci.

Opravená verze již získala systémový přístup. Export dalších13 snímků skončil
export_finished, všechny copied; u všech13 bylo nejprve pozorované cloud-only
načtení a potom skutečný průběh stahování z iCloudu. Celkem je ověřeno19
úplných dvojic pracovního JPEG a náhledu, sedmá původní rezervace zůstává
nedokončená. Počítadlo20 rezervací se neresetovalo. Ověření hotových souborů
potvrdilo formát, rozměry, byte limity a nepřítomnost soukromých EXIF/IPTC polí;
AppKit přidává pouze EXIF rozměry. Soukromá galerie je v kořeni pomocníka,
žádný snímek nebyl předán modelu pro vizuální posouzení.

Po dvou timeoutech bylo zjištěno, že aplikace Fotky běží skrytá. Po jejím
skutečném otevření přes Finder se zobrazil běžný synchronizovaný přehled.
Nová zkouška moře vrátila17 fotografií, ptáci14; všechny nativní identifikátory
se přesně dohledaly přes PhotoKit. Záznam limitu je60 unikátních kandidátních
identit, z nich některé jsou videa, která se do fotografických výsledků nezahrnují.
Tři zkoušky tedy tvoří měsíční filtr20 fotografií a dvě nativní obsahová hledání.

Pozorovaná souvislost se skrytým/nepřipraveným oknem není úplný důkaz příčiny
obou timeoutů. Produkční služba musí ověřit připravenost Fotek a samostatně
vyzkoušet zamčený Mac. Nesmí se předpokládat, že existence procesu znamená
připravené obsahové hledání. Vyhledávač dosud přijímá slova a přesný interval,
nikoliv obecné české souvětí od Terry. Relevanci vrácených snímků musí ještě
potvrdit uživatel; fotografie se žádnému modelu neposílaly pro vizuální kontrolu.

Finální kód prošel14 nativními kontrolami,48 cílenými testy a programovou
bránou802 testů /240,5s (targeted). Kód je uložený ve vlastním checkpointu
b6cc85ea; nejde o main ani deployment. Následná dokumentace se ověří programově
proti tomuto již ověřenému checkpointu. Živá vizuální relevance,
offline a zamčený Mac zůstávají otevřené; žádná produkční služba nebo UI.

## Následující zkouška

Další vývoj naváže backendem a jednoduchou obrazovkou Cockpitu podle schváleného
plánu. Před produkčním použitím ověřit zamčený Mac a nepřipravené/skryté Fotky.
PhotoKit grant je již povolený, dotazy a mapování identit prokázané. Limit kopií
se při navazování na toto P0 nezvyšuje ani nevrací.
Použít existující žádosti a soukromé účtenky, nikoliv znovu žádat oprávnění při timeoutu.
Při chybě nativního search zaznamenat konkrétní číselný výsledek a nepřecházet
samočinně na interní DB, celoknihovní ML index nebo jiný placený postup.

Odebrané oprávnění, cloud-only snímek, offline, zamčený Mac a kvalita výsledků
vyžadují živé nebo fyzické ověření. PASS syntetických testů je nenahrazuje.
Další backend/UI a Terra jsou následující samostatné etapy schváleného plánu.

