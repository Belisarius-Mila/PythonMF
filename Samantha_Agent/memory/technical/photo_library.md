# Fotografie v Cockpitu

Od30.11.2026 patří oblast samostatnému projektu `project-photo-library`
(Knihovna fotografií). Aktuální stav a večerní návrat: `memory/projects/photo_library.md`
a jeho vlastní handoff/TVBCP. Následující technická historie zůstává zachovaná.

Vydání29.11.: d44ef706 publikované a nasazené; Luna účtenka
f6e081016b5fae605fc6131500ff8019, smoke5/5. Panel přístupu opravuje starou
informaci: zmenšené snímky se po potvrzení předávají Terře. Nový helper má
plný souhlas; živá příprava16673 fotografií čeká na spuštění, processed0.
Soukromé snímky se do modelu neposlaly; přejímka relevance je otevřená.
Konečný stav v účtence níže.

Stav29.11.: Terra-only implementace má schválené p+n. Přípravný kompatibilní
runtime byl načten před změnou JSON, přijatý privátní role proof je v hlavní
instalaci. Skutečný finální commit/push/nasazení/PhotoKit stav určuje
private photos_terra_release_20261129/completion.json; základ byl319f7822.

## Historický stav před společným p+n — po úklidu zastavit (30.11.2026)

Míla upřesnil poslední pokyn: nyní jen smazat testovací data a potom zastavit.
Jednorázové popisování celé knihovny se teď nesmí spustit; pokračování až po
jeho novém pokynu a doplnění kreditu. Priorita zůstává1, bez nové aktivace/p+n.

Připraven přesný úklid37 souborů /26,88MiB: syntetický20k index,6 syntetických
obrázků,24 dočasných kopií12 snímků a HTML přehled. Zachovat12 hotových
popisů a skutečný index, místní model/runtime, placené účtenky, originály a
uživatelské výsledky. Seznam je připnutý SHA256, program odmítá změněné
soubory, odkazy a opakované smazání nového souboru na již uklizené cestě.

Smazání vyžaduje přesnou větu z global_safety_brake.md; samotný přípravný
zápis nic nemaže. Aktuální výsledek určuje private photos_test_cleanup_20261130/
receipt.json (done znamená dokončený úklid), bez ní čeká na potvrzení.
Po úklidu nevytvářet žádný další modelový job, neobnovovat původní paused
hledání a nepokračovat ve vývoji. Podklady a commit předchozího indexu jsou
v private photos_caption_index_20261129/completion.json.


## Fotografie — místní textový/významový předvýběr, lokální vývoj

Na pokyn Míly nahrazen textový modelový tah indexem SQLite FTS5 + místním
E5 encoderem. Popisy se při hledání neposílají Terře. Původních12 popisů
zůstává zachovaných; fotografie se znovu neprohlížely ani nepopisovaly.
Vyhledávání v12 skutečných popisech: po načtení cca12–16ms včetně lokálního
předání. První načtení2,44s, první vytvoření indexu12 popisů4,38s.
Syntetický index20k záznamů ze128 opakovaných popisů: hybridní medián0,132s,
nejpomalejší z6 dotazů0,144s. Jde o zátěžový test, ne o přesnost celé knihovny
ani čas indexace20k odlišných popisů.0 nových placených/modelových API volání.

V12 popisech byly oba motivy ptáčka v prvních dvou výsledcích, bicykl,
plyšové zvíře a zimní scéna našly očekávaný hlavní snímek. Významový model
není klasifikátor barvy/negace; první syntetická top1 zkouška tuto slabinu
odhalila. Přijatá podmínka je kandidátní recall@3, ne správná první shoda.
Řazení nepovažovat za potvrzení obsahu. Nevytváří se nová role App Serveru;
config/photo_caption_index.json spravuje pouze místní matematický encoder,
stejné role agentů zůstávají v config/agent_roles.json. Runtime je oddělený.

Důkaz/brána/commit: private photos_caption_index_20261129/completion.json.
Produkce zůstává na a4ec6ab8, původní hledání paused. Bez p+n tohoto kroku;
celá fotoknihovna se nepopisuje a nové UI není aktivované.


## Fotografie — pilot trvalých popisů, místně ověřený

Míla pozastavil úplnou prohlídku a schválil malý pilot trvalých věcných
popisů → textového předvýběru → obrazového ověření. Pilot má pevně12 snímků,
žádný celý index ani nové UI se neaktivovaly. Produkce zůstává na a4ec6ab8.
12 popisů:111,068s +17,929s příprava, odhad1,672725 kreditu. Textový test
12 popisů:10,067s,2 podpořené +10 nejistých kandidátů. Obrazové ověření2
snímků:37,153s; model je vyřadil jako dekorace, což odhalilo rozdílný výklad
dotazu mezi fázemi. Celkem4 známá modelová volání, odhad2,544955 kreditu.

Nejde o důkaz úplnosti hledání: malý záměrně vybraný vzorek, chybí známý
živý bílý pták; popis vynechal drobný vedlejší motiv. Před velkou knihovnou
sjednotit význam dotazu, zlepšit zachycení detailů, vyřešit rychlejší první
popsání a místní významový textový index. Lineární přepočet z12 kusů by
pro16673 snímků vycházel kolem50h, není to naměřený čas celé knihovny.

Kód, bránu a commit dokládá private photos_caption_pilot_20261129/completion.json;
privátní fotografie, popisy a HTML přejímka nejsou v Gitu. Původní hledání
zůstává paused, žádné p+n tohoto pilotu nebylo zadané ani provedené.

Vlastník je project-photo-library; původní vývoj vedl project-cockpit, navigace Knihovna → Fotografie. Schváleno 29.11.2026:
vyhledávání v systémové knihovně Fotek na Macu, dočasná schránka, konkrétní soubory
pro kopírování/stahování/WhatsApp a obě oddělené možnosti mazání. Desktop Mac a
Linux Mint jsou hlavní ovládací prostředí. K 29.11. se vlastní TVBCP ještě
nezakládal; výslovný pokyn z 30.11. zakládá vlastní pár project-photo-library.

## Uživatelský tok

Samostatná stránka /photos/ nabízí klíčová slova a období pouze přes měsíc
a čtyřmístný rok. Nové otevření předvyplní začátek leden2000 a konec aktuální
měsíc. Oba měsíce se zahrnou celé v Europe/Prague; únor respektuje přestupný rok.
Den se nevolí. Poslední obnovené výsledky mají vlastní viditelný popisek období;
předvyplněný formulář se tím nepřepíše. Dvacítkové stránky, zaškrtávání a schránka.
Pracovní JPEG má nejvýše1600px, náhled320px, každý nejvýše600KiB; export z iCloudu
povoluje síť. Jeden obrázek jde přes Clipboard API převést do PNG a kopírovat.
Více obrázků jde stáhnout jako ZIP. Stažení originálů je výslovná samostatná
akce a zachovává původní metadata včetně případného GPS.

WhatsApp: připravit soubory → další klik otevře systémové sdílení, pokud je
prohlížeč skutečně nabízí. Příjemce i Send patří do cílové aplikace. Mac/Mint
mají také stažení ZIP a ruční přiložení v aplikaci či WhatsApp Web. Předání
systémové nabídce není důkaz doručení; žádný automatický odesílač ani veřejné URL.

Historická cesta apple_legacy (nová hledání ji nepoužívají):
používal se nativní search Fotek a PhotoKit. Dotaz je parametr pevného AppleEvent
handleru, nikoli vložený kód. Pomocník i příprava aplikace Fotky se spouštějí na pozadí (open -g);
AppleScript neaktivuje Fotky.
Cockpit si zachová popředí; případný systémový souhlas macOS potvrzuje člověk.
Nečte se interní DB.
Hledání nyní přijímá klíčová slova a datum, ne obecné souvětí od Terry; žádný
obraz se neodesílá modelu a neprovádí se placené AI volání. Textové hledání má
nejvýše2000 nativních kandidátů; uživatel může upřesnit dotaz/interval.

## Přístup a soukromí

Rozhodnutí Míly 29.11.2026: kdo může používat Cockpit, může používat i Fotografie.
Samostatné párování zařízení, kódy, cookies a owner kontrola byly z kódu odstraněné.
Platí stejné serverové hranice Host/Origin jako pro ostatní Cockpit. HTTP POST
nadále vyžaduje stejný Origin a HTTPS mimo loopback; soubory mají private/no-store.
Potvrzení konkrétního mazání ani systémová oprávnění macOS se tím neruší.
Staré lokální záznamy klientů a soubor dřívějšího kódu se nemažou, jsou neúčinné.
CLI a registr workflow už akci pair nenabízejí. Vstup Fotografie v Knihovně je tlačítko.

Produkční stav je mimo Git i release kopie, v Library/Application Support/
SamanthaPhotoLibrary: native pro podepsaného pomocníka a účtenky, state pro
soukromou SQLite evidenci. Bundle com.samantha.photo-library má vlastní TCC;
souhlas prototypu není přenositelný. macOS souhlas musí potvrdit člověk.
Žádné resety TCC. Workflow photo_library_build sestaví/ověří pomocníka,
photo_library_authorize spustí nejvýše jednu evidovanou úvodní žádost.
Rebuild změněného kódu může znovu vyžadovat systémový souhlas; historie sestavení
zůstává uchována. Limit prototypu se nemění, jeho soukromé kopie se nepřevádějí.

## Mazání

Výjimka z 2. 1. 2027 platí jen v Cockpitu pod **Ke kontrole**. Kliknutí
na Smazat u skupiny nebo zobrazené dávky spustí mazání bez dalšího dialogu
Cockpitu. Samotné označení nic nemaže. Platí pro každého s přístupem do
Cockpitu. Originály zmizí i z ostatních zařízení připojených k iCloudu.

`review-delete-prepare` připne až 20 označených originálů. `review-delete`
vyžaduje právě jejich ID a verze v původním pořadí. Pod zámkem se znovu
ověří označení, stav mazání a nezměněný výběr. Nativní pomocník pro tento
případ přijímá záznam výběru místo věty. Při vydání musí sestavení
`photo_library_build` odpovídat nasazenému zdroji Swift.

Ve výsledcích a schránce zůstávají oddělené pracovní soubory a originály.
Původní `delete-confirm` včetně použití agentem dále vyžaduje přesnou větu.
Dialog ukáže počet, náhledy a dopad. Výchozí volbou je Zrušit.
Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.
Enter nepotvrzuje. Obě cesty vážou neměnný výběr na pět minut a jednu operaci.

Pracovní úklid smaže pouze konkrétní vlastněné JPEG/náhledy/stažené originály,
odpojí je od schránky, nesahá do PhotoKit. Předem kontroluje cestu, inode,
velikost a čas souborů; intent je trvalý před prvním unlink. Při přerušení se
žádné další unlink neopakuje. Čtecí ověření může uzavřít pouze již chybějící kopie.

iCloud delete ověřuje těsně před PhotoKit změnou přesná místní ID, fingerprint
snímku, cloud identitu, delete capability a plnou autorizaci. Native guard
opět validuje celý požadavek před mutací. Fotky mohou vyžádat vlastní dialog.
Úspěch vyžaduje callback success a skutečné zmizení z fetch. Pracovní kopie se
při mazání originálů nemažou. Nedávno smazané zpravidla30 dní; potom trvalá ztráta.
Purge nepodporujeme. Nejasný výsledek se označí uncertain, nikdy znovu delete.
Ověření používá původní účtenku a nezměněný nezvolený cloud snímek pro potvrzení
kontextu knihovny. Bez důkazu ponechá nejistotu.

## Obnova a limity

HTTP request UUID → durable job → native submission → started → soukromý výsledek.
Nejisté odpovědi se pouze dohledávají. Snapshot hledání a export mají samostatné
stabilní native identity; opakované stejné HTTP UUID nepřidá další native akci.
Pozdní úspěšná původní odpověď se načte i po přechodu do nejistoty;
původní native žádost se nikdy neposílá znovu. Další výslovné čtecí ověření může
později potvrdit dokončené smazání; současně běží nejvýše jedno ověření původní
akce a nikdy se tím neopakuje mutace. Zámek serializuje i procesy. Nejvýše20 vybraných snímků,200 ve schránce,
10 čekajících jobů,500MiB vlastních exportů; před exportem alespoň3GiB volného
místa. Originál max128MiB, jeden ZIP max128MiB. Interní cache iCloudu není
součástí této kvóty. Žádný automatický úklid nebo reset evidence.

Změněná verze snímku se znovu exportuje do nové vlastní cesty. Starý soubor se
automaticky nemaže a stále se započítává do kvóty. Dlouhodobá správa takových
osiřelých verzí je otevřený navazující krok; jejich fyzický úklid není skrytý.

## Důkaz a přejímka

Nové Python/HTTP/JS testy používají pouze syntetické soubory. Swift kontrakt
vykoná skutečný produkční guard s náhradní mutací:19 odmítnutých vstupů a1 přesný
povolený výběr, žádný přístup ke knihovně. Native self-test16 kontrol bez knihovny.
Programová targeted brána1883 testů PASS /688,9s, přímý retest45 PASS.
Finální integrační brána/commit/skutečné release jsou v soukromé účtence
`data/private/photos_cockpit_20261129/completion.json`.

Skutečné vyhledávání a iCloud download jsou prokázané pouze předchozím P0
(technical/photo_search_pilot.md), nikoliv tímto syntetickým testem produkce.
Produkční helper byl sestaven; při tomto vývojovém zápisu jeho počáteční OS
autorizace ještě čekala na člověka. Aktuální grant se ověřuje soukromou původní
účtenkou, nikoli předpokladem podle oprávnění P0.
Živé testy mazání soukromých fotek ani skutečné odesílání se neprováděly.
Vizuální ovladač prohlížeče byl nedostupný, takže fyzický Mac/Mint, schránka,
WhatsApp a zamčený/offline Mac zůstávají v uživatelské přejímce.

P+n je výslovně autorizované a provádí se pouze registrovaným submit_release
s wait=True. Skutečný výsledek se čte z výše uvedené completion.json a přesné
release účtenky; tento vývojový dokument sám neprokazuje publikaci. Základ pro
začlenění je main5aee67a8 se zachováním souběžného FR vývoje. Během cizího nebo
vlastního aktivního vydání neměnit main ani zmrazené vstupy. Při nejistotě
ověřit původní job ID, nevytvářet další vydání.

## Oprava přepnutí do Fotek — 29.11.2026

Uživatelské textové hledání s datumem doběhlo a připravilo20 pracovních kopií,
ale explicitní activate v handleru zakrylo Cockpit aplikací Fotky. Příčinou
tohoto hlášení nebyl pád ani timeout. Odstraněna aktivace a samotný pomocník
se spouští open -g. Stávající návrat na stránku obnovuje polling přes
visibilitychange; žádný dotaz se tím znovu neodesílá. Nové regresní kontroly
hlídají handler i skutečné argumenty jediného durable spuštění.

Po ověřeném sestavení provést čtecí textový dotaz s kontrolou popředí
před/po; nevynucovat aktivaci jiné aplikace. Nový ad-hoc podpis může vyžádat
souhlas macOS. Výsledek opravy a vydání je v soukromé účtence
`data/private/photos_focus_20261129/completion.json`; fyzická přejímka Mac/Mint
zůstává odlišná od automatického důkazu. Žádné mazání či odeslání.

## Převzetí výsledků a prázdné hledání — 29.11.2026

Poslední dva uživatelské dotazy skončily read_verified s nulou shod, nikoli chybou
oprávnění. UI výslovně vysvětlí nulu shod a doporučí kratší klíčové slovo či
širší datum. Poslední serverový search včetně stavu a filtrů se obnoví při
novém otevření stránky; výsledky se načtou podle původního ID bez nového
hledání. visibilitychange dál obnovuje polling po návratu z jiné aplikace.
Před textovým dotazem spustí bridge Fotky přes open -g -b com.apple.Photos,
aby je nemusel AppleScript otevírat implicitně v popředí. Nativní Swift ani
podpis se nemění, takže tato úprava nevyžaduje rebuild a nový TCC grant.

Důkaz: syntetické HTTP testy bez cookies včetně souboru/ZIP a zachovaného
potvrzení mazání; JS návrat ze skryté stránky, obnova posledních výsledků
bez POST/search a srozumitelných nulových shod. Programová brána, živý čtecí
důkaz a případné p+n jsou v private photos_access_20261129/completion.json.
Fyzický Mac/Mint potvrzuje Míla; bez skutečného mazání a odesílání.

## Období po měsících — 29.11.2026

Výslovné doplnění Míly: začátek implicitně leden2000, začátek i konec jen
Měsíc (Leden–Prosinec) a Rok (čtyři číslice), oba krajní měsíce celé včetně.
Konec je předvyplněný na aktuální měsíc. UI převádí období na první den
počátečního a poslední den koncového měsíce; stávající backend pak na místní
půlnoc následujícího dne jako výlučnou nativní mez. Ověřeno i únor2024/2100
a prosinec–leden, neplatný rok a obrácené období. HTTP kontrakt pro únor2024
kontroluje nativní mez1.3.2024. Chyba hledání se nezaměňuje s nulou shod.

## Terra-only úplné prohlížení období — nová implementace

Míla schválil implementaci 29.11.: všechny fotografie ve zvoleném období
prohlédne gpt-6.1-terra/medium, bez obsahového předvýběru Apple. Nativní catalog
vezme všechny dostupné snímky včetně skrytých a položek sérií ze všech zdrojů
v systémové knihovně. Vyžaduje plnou autorizaci. Video ani pohybová část Live
Photo se neposuzují. Seznam je zmrazený k zahájení, drží fingerprinty a SHA
souboru katalogu. Žádný limit2000; velký vadný katalog se odmítne explicitně,
nikoli tiše ořízne. Nedatované snímky nelze zařadit do konkrétního období.

PhotoKit je pouze zdroj metadat a obrazů. Nová cesta nevolá search for ani
activate aplikace Fotky. preview připraví až8 JPEG1600px bez GPS do vlastních
přepisovatelných slotů jednoho hledání; spotřeba těchto souborů se započítává
do500MiB kvóty. Sloty se znovu použijí až po potvrzeném zpracování dávky.
Původní pracovní kopie ani jiné soubory se automaticky nemažou.

Terra dostává soukromý český dotaz a obrazové vstupy přes současný App Server.
Samostatná role photo_search je řízená výhradně config/agent_roles.json,
implicitní fallback na jiný model se nepřipouští. Kontext má pouze vstupy
a pevné instrukce; shell, pluginy, síťové nástroje, paměti, další agenti
a generování obrázků jsou zakázané. Text v obrázku je nedůvěryhodný obsah.
Model vrací pro každý očíslovaný snímek match/no/uncertain,0–100 a krátký
důvod; score není kalibrovaná pravděpodobnost. Neúplná/duplicitní odpověď se
nepřevezme. Finální galerie obsahuje nejvýše50 skutečných match a pokračuje
v kontrole všech snímků i po dosažení50 průběžných shod.

První POST/search připraví neměnný katalog, počet a orientační spotřebu.
Nové POST/search-control se stabilním ID původního hledání a přesným quote
povolí start, stop, resume. Cena je změřený orientační odhad, ne provider cap.
Aktuální věcný tokenový ceník25/1,25/125 kreditů zaMTok pochází z
https://learn.chatgpt.com/docs/pricing#token-rates, ověřeno29.11.2026.
Probe3 syntetických snímků1600×1100:0,51935 odhadovaných kreditů,0 soukromých
fotek. První test obsahoval elipsu místo kruhu a správně neprošel; jeho známá
ukončená účtenka je zachovaná. Opravený vstup má vlastní původní účtenku.
Opakovaný vision-probe čte tutéž hotovou dávku, nesmí znovu utratit kredity.

VisionScan ukládá seznam/stav každého snímku v SQLite. Paid intent je trvalý
i před thread/start. Původní turn/ID a obrazové SHA se zachovají; po nejistotě
se provede pouze thread/read a ověří se původní user clientId i thread/turn.
Bez potvrzeného výsledku se nezačne další placené volání tohoto hledání.
Výsledek, cache a účtování dávky se aplikují atomicky. Cache váže přesný dotaz,
fingerprint, roli i celé instrukce/schéma; popisek obrázku jiný dotaz nenahradí.
Zastavení pozastaví nové dávky, rozpracovaná může doběhnout. Obnova navazuje
na stejné ID a snapshot. Při nedostupném snímku je výsledek partial, nikoli done.
Po celém prohlížení se připraví obrazové kopie nejlepších50 přes původní export,
včetně čerstvé cloud identity pro dosavadní samostatně potvrzované mazání.

Ověření: přímé Python/HTTP/JS testy, skutečný Swift guard bez knihovny,
syntetický katalog2201 bez cutoff, skutečný Terra vision probe. Konečný stav
brány a commitu je v private photos_terra_implementation_20261129/completion.json.
Produkční přejímka známého skutečného bílého ptáka dosud není prokázaná.

### Bezpečné budoucí nasazení

Nová role v JSON je nekompatibilní se starým již načteným KNOWN_ROLES.
Nesmí se předčasně přepsat kanonický JSON do starého běžícího parseru.
Při konkrétně autorizovaném nasazení nejprve zajistit kompatibilní runtime,
předat přijatý privátní proof s totožným policy_digest, pak aktivovat binding
a sestavit nový podepsaný native helper. Rebuild může vyžádat nový PhotoKit
souhlas člověka; TCC se neresetuje. Použít registrované p+n až s ověřenými
vstupy, případné mezikroky musí mít vlastní autorizaci a důkaz.
Příprava této kompatibility byla 29.11. po výslovném p+n skutečně provedená;
přesný důkaz obsahuje private photos_terra_release_20261129/. Starší319f7822
je výchozí historický stav, ne doklad aktuálního vydání. CLI vision-status je čtecí,
vision-probe je jeden potvrzený syntetický placený test se stálou účtenkou.

Autorizace nového helperu: CLI authorize váže původní request na konkrétní
binary_sha256 v native/authorization_builds; starý úspěšný souhlas jiného
sestavení se nesmí vydávat za aktuální. Původní receipts se nemažou. Vizuální
cesta přebírá skutečný authorization stav každé nativní odpovědi i při selhání,
aby UI nezůstalo na starém „povoleno“. Přímé regresní testy obou případů.

Aktivní a nejisté joby mají přednost před historií, aby ovládání Zastavit
nezmizelo za starými výsledky. Každý řádek ukazuje svůj dotaz. Historické
Apple výsledky jsou výslovně označené. Obnova zastaveného katalogu nevyžaduje
předchozí souhlas s placeným startem; po dokončení katalogu na něj teprve čeká.


## Pilot popisů — uzavřený rozsah12,29.11.2026

`app/photo_library_captions.py` a CLI `captions-prepare/run/status/search/verify`
jsou registrované jako shell workflow. Status nezakládá DB ani adresáře.
Prepare čte pouze již zpracované položky zastaveného hledání, záměrně
kombinuje předchozí shody/nejistoty/neshody; nejde o náhodný reprezentativní
vzorek. Trvalý current pointer a manifest brání nové skryté volbě vstupů.
Run vyžaduje přesný manifest digest a potvrzení, nejvýše12 unikátních snímků.
Kopie podkladů se zmrazí, hashují a zůstávají jen v soukromém pilotu.
Popisy se ukládají transakčně s asset/fingerprint, obrazovým SHA a otiskem
protokolu a schválené role. Částečně hotová dávka posílá jen dosud nepopsané
snímky; nevyjasněná rezervace původního pilotu blokuje druhé účtování.
Stejný běh vrací původní výsledek včetně měření. Nejisté volání lze pouze
číst přes původní thread/turn. Žádný nový model ani aktivace plánovače.

Textový pilot posuzuje význam všech12 popisů jedním izolovaným tahem bez
obrazového vstupu a nástrojů. Nejde o hotový textový index celé knihovny.
Podpořené a nejisté kandidáty vrací odděleně; nejistota se nesmí skrýt.
Verify vyžaduje přesný otisk hotového textového výběru, kontroluje stejné
obrazové hashe a ověřuje jen podpořené kandidáty. Není to důkaz prohlídky
celého zdrojového období. Pilotní dotaz je pevně bílý pták.

Soukromá DB a všechny výsledky jsou v Application Support/SamanthaPhotoLibrary/
caption_pilot, mimo repo. V Downloads je soukromý HTML přehled a český TXT
s výsledky; nesmějí se publikovat. Změna samotného úložiště po běhu
nepřepisuje historický snímek ani nezaručuje jeho aktuálnost v iCloudu.
Konečná brána a lokální commit: private photos_caption_pilot_20261129/completion.json.


## Místní index popisů —29.11.2026

`app/photo_library_caption_index.py` ukládá zdrojový klíč, celý text, otisk
obsahu, snímek metadat a odvozené vektory. FTS5 je parametrizované, klíčová
slova dotazu se citují a vyžadují společný výskyt. Samotné bílé oblečení nesmí
dostat slovní boost za dvouslovný dotaz bílý pták. Významová větev pokryje
synonyma a jiné slovní tvary; skóre není pravděpodobnost. Větve se slučují
podle pořadí, bez automatického vylučování údajně chybějících objektů.

Místní E5 je připnutý na revizi, SHA256 ONNX a tokenizeru a úspěšnou privátní
zkoušku. Instalace asi135MB modelových dat a izolovaného Python runtime
mění jen caption_index v Application Support, ne sdílenou venv Samanthy.
Inference je CPUExecutionProvider, bez hub downloadů nebo API při dotazu.
Model není agent ani nová role; photo_search a ostatní agent_roles zůstávají.
První top1 probe ukázal záměnu vlastní barvy objektu s pozadím; pro hrubý
předvýběr přijímáme doložené recall@3, nikoli schopnost potvrdit všechny
podmínky dotazu. Vzorek nestačí pro obecnou přesnost. Celý log zachovaný.

`LocalIndexClient` drží jeden místní proces po dobu práce, proto další dotazy
nenačítají váhy znovu. Worker nemá App Server ani přístup k fotografiím;
čte jen vybrané popisy a vlastní model. První načtení se uvádí zvlášť.
Dlouhé texty se dělí podle512 tokenů s překryvem32, normalizované vektory se
přiřadí ke správným dokumentům a bere se nejsilnější část. Žádný tichý ořez.
Index se aktualizuje transakčně; generace invaliduje warm cache i uložené
výsledky. Množina povolených zdrojových klíčů a případné datum se filtrují
před omezením kandidátů. Chybějící runtime nebo neplatný model znamenají
chybu, nikdy placený fallback. Historická legacy_search pouze dohledává
původní textové účtenky, nové placené textové tahy odmítá.

Pilotní captions-search je teď místní a bez poplatku. Vrací seřazené nejvýše4
kandidáty z12 pro přehled pilotu; ostatní snímky označí jako mimo výběr,
ne jako potvrzené neshody. Limit lze výslovně rozšířit až na12. Obecný index
umí až500 kandidátů a více dokumentů; obrazový pilot stále nejvýše12.
Verify váže přesný schválený seznam, ale vlastní účtenku identifikuje dotaz,
seřazená množina obrazových klíčů a model/protokol. Nové řazení nebo čas
prezentace proto nespustí druhé placené posouzení stejných obrázků.

Nové registrované workflow captions-index-setup připraví oddělený runtime;
captions-index-benchmark testuje výhradně20k syntetických záznamů. Setup
neindexuje fotografie. Benchmark používá128 opakovaných popisů a tuto mez
musí každý report uvádět. Programový důkaz aktuálního kroku je v private
photos_caption_index_20261129/completion.json. Původní hodinový pilot je
historický; jeho10s textový tah nebyl měřením skutečného textového indexu.
