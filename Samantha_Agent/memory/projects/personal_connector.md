# Samantha Personal Connector

## 2026-12-18 13:37 CET — Oprava viditelnosti galerie

**Stav**
Vydaná verze Sites 19 s MCP 0.10.0 v uživatelově zkoušce na iPhonu vrátila
pět hotových náhledů bez chyb. Uživatel v chatu neviděl žádný snímek.

**Vydání**
MCP 0.10.1, commit Site fd4a2c9, běží jako soukromá verze Sites 20. Náhledy se vracejí přímo jako JPEG bloky.
Widget v2 čte standardní MCP výsledek i obálky ChatGPT. Záložní stránka
na soukromém Site ukáže tutéž sadu po kontrole účtu a platnosti náhledů.
Zásah omezen na prezentaci. Existující sémantické hledání a indexace běží dál.

**Ověření a další krok**
72 testů konektoru, ESLint, TypeScript, sestavení, místní Worker a přenos
pěti syntetických fotografií z SDK oběma cestami. Živý ping po vydání
vrátil 0.10.1 a Mac online. Soukromá stránka vrací HTML a bez identity
odmítá načtení náhledů. Přijmout až po zobrazení pěti fotek v nativním
chatu na iPhonu. Soukromý odkaz vyzkoušet zvlášť.

## 2026-12-18 13:02 CET — Fotografie přímo v chatu

**Stav**
Oprava ověřování archivu byla mezitím nasazena jako d7f2a191. Podle
poslední zkoušky uživatele prošlo obrazovým indexem 7 927 příloh a model
viděl pět vybraných fotografií. Uživatel v odpovědi viděl pouze popisy.

**Vydání**
Soukromý MCP 0.10.0, samostatný commit 8d2346d, přidává galerii z hotových
náhledů. Přímý výběr, posouvání prstem, šipky, zvětšení a datum odeslání.
Bez veřejných odkazů, nové indexace, změny Macu či odesílání zpráv.
Postup a omezení jsou v [pravidlech pro WhatsApp](../technical/personal_connector_whatsapp.md).

**Ověření a další krok**
69 testů, ESLint, TypeScript, sestavení a místní Worker s 13 nástroji.
Pět syntetických JPEG z SDK se beze změny přeneslo do jedné galerie.
Ovládání ověřeno v simulaci. Rozhraní pro přístup k prohlížeči bylo
nedostupné. Na pokyn Míly byl konektor vydán jako soukromá verze Sites 19.
Živý ping vrátil 0.10.0 a Mac online. Stránka uvádí nástroj galerie.
Stávající relace Codexu nástroj ještě nenabízí. Na iPhonu ověřit skutečné
zobrazení, listování a přiblížení v běžném chatu.

## 2026-12-18 10:53 CET — Ověření archivu WhatsAppu po změně času metadat

**Stav**
Předchozí hledání podle obrazu bylo vydáno jako 5726ca31. GitHub a běžící
Cockpit potvrzeny, 377 testů, smoke 5/5, obnovený worker online. Po souhlasu
vznikl místní vzorek 60 záznamů v pěti chatech. Další indexaci nespouštět
bez schválení rozsahu.

**Oprava v Data**
Při samotné změně ctime může archiv znovu ověřit celý soubor podle SHA-256.
Výsledek platí pro přesnou aktuální identitu souboru v paměti procesu.
Ověření nenahrazuje čtení originálu a nepřepisuje databázi. Kontrola příloh
probíhá mimo časový limit SQL WhatsAppu, následně se ověřuje i přístup.

**Důkaz a další krok**
Ověřeno místním čtením nad skutečným archivem, tři náhledy a shodný otisk
databáze před a po. Nová oprava dosud bez p+n. Pro nasazení není nutné
měnit soukromou databázi. Ověření z iPhonu po nasazení zůstává otevřené.

## 2026-12-18 10:19 CET — WhatsApp, hledání fotografií podle obrazu

**Stav**
Lokální změna v Data. Vývoj odesílacího adaptéru ukončen podle zadání.
Ve stávajícím search_whatsapp_media lze po indexaci seřadit i fotky bez
popisku. SigLIP 2 porovnává dotaz s obrazem, E5 zůstává pro text.
Návod je v [místních podkladech](../technical/personal_connector_whatsapp.md).

**Důkaz**
V oddělené zkoušce model vrátil správný obrázek první pro čtyři české dotazy.
Ověřeno přeskočení hotových fotek, kontrola oprávnění a náhled na testovacích
datech. Rozsah zkoušky nestačí k odhadu přesnosti v rodinném archivu.

**Další krok**
Samostatné nasazení a místní souhlas s rozsahem indexace. Rodinná data
nebyla indexována. Ověřit české hledání a náhled z iPhonu až po aktivaci.

## 2026-12-17 23:28 CET — Ověřené automatické odeslání jedné fotografie

**Stav**
Po uzavření předchozího náhledu uživatelem proběhl poslední povolený pokus
ve vlastním chatu. Adaptér c062ce612848 automaticky vložil jednu fotografii,
zkontroloval náhled před popiskem i po něm a jednou stiskl Odeslat.
Požadavek je uzavřený, neopakovat.

**Důkaz**
V odděleném SDK se simulovaným stažením a skutečnou aplikací WhatsApp 26.49.74
potvrdila historie za 24,1 s jednu odchozí fotografii se shodným popiskem
a odpovídajícím obrazem po kompresi. Doklad direct_history, automatic=true,
sent, send_verified=true, retry_allowed=false. Doručení a přečtení neověřeno.

**Další krok**
Schváleno společné p+n a místní nasazení přesně ověřené binárky pro jednu
fotografii. Zachovat oddělený textový adaptér a stávající oprávnění. Stav
ověřit bez odesílání. Jiný příjemce a celý průchod z iPhonu nejsou ověřeny.

## 2026-12-17 23:19 CET — Druhý pokus se schránkou zastaven na náhledu

**Stav**
Jediné povolené vložení druhé karty do vlastního chatu. Adaptér ed51f49a3a1d
skončil ve fázi clipboard_preview se stavem unknown, bez popisku a bez stisku.
Při kontrole nulový přírůstek odchozích zpráv. Při pozdější změně obsahu
editoru ukončena obsluha okna, nic nepřepsáno. Neopakovat ani nedokončovat.

**Důkaz**
Čtecí diagnostika našla polohu na půlbodu a průhledný pruh. Místní reprodukce
na samostatném okně se stejnou geometrií byla před opravou záporná a po ní
kladná. Zůstaly původní prahy i kontrola neprůhlednosti. Sestavení c062ce612848
je lokální bez aktivace. Podrobnosti v technickém zápisu konektoru.

**Další krok**
Nechat uživatelský náhled na pokoji. Jedině po nové dohodě lze v prázdném
vlastním chatu zkoušet nový požadavek. Plná automatika v aplikaci neověřena.

## 2026-12-17 23:07 CET — Kontrola náhledu a převodu jedné fotky na JPEG

**Stav**
Místní adaptér porovnává obraz v náhledu s originálem před popiskem
a před stiskem. SDK přiřazuje novou odchozí fotografii k přesnému požadavku
a kontroluje i pozdní potvrzení. Dosavadní doklady a běžící instalace
zůstaly beze změny. Žádné nové odeslání ani změna oprávnění.

**Důkaz**
134 cílených testů prošlo. Ve čtyřech izolovaných simulacích byla použita
dříve ověřená dvojice PNG a JPEG testovací karty. Nativní náhledy ověřeny
na umělých datech. Kontrola sestavení ed51f49a3a1d na Macu hlásila dostupné
AX i snímání okna, relace v době kontroly nebyla připravena. Nula odeslání.

**Další krok**
Živá kontrola polohy a obsahu skutečného náhledu a automatického dokončení
čeká na samostatně povolenou novou zkoušku ve vlastním chatu při odemčené
relaci. Původní pokus je uzavřen. Přejímku nepřenášet na jiné sestavení.

## 2026-12-17 22:49 CET — Fotografie ze schránky Macu do vlastního chatu

**Stav**
Přímé vložení přes schránku otevřelo náhled fotografie bez výběru souboru.
Jediný výslovně povolený test skončil jednou odeslanou fotkou s přesným
popiskem ve vlastním chatu. Zkouška je uzavřená. Nic z ní neopakovat.

**Důkaz**
Místní sestavení a5e4bd13fb5b skončilo u náhledu bez jména souboru
se stavem unknown a fází clipboard_preview. Po ověření původního náhledu,
testovací karty, cíle a prázdné odchozí historie následovalo samostatné
dokončení téhož náhledu. Jeden stisk, v historii jeden odpovídající
odchozí záznam. PNG se změnil na JPEG se stejnými rozměry. Doklad je
oddělený od původní účtenky. Bez změny přejímky, oprávnění nebo nasazení.
56 cílených testů prošlo.

**Další krok**
Navrhnout automatickou kontrolu fotografického náhledu bez názvu a důkaz
pro překódovanou fotku. Zachovat přesnou kontrolu originálu. Samotná
podobnost obrázků k automatickému potvrzení nestačí.

## 2026-12-17 22:24 CET — Poslední zkouška přiložení přes výběr souboru

**Stav**
Pátý test skončil chybou ATTACHMENT_PATH_DIALOG před vložením cesty.
Zkouška je uzavřená, neopakovat. Žádné nové odeslání ani aktivace.
Původní instalace, povolení a textový adaptér zůstaly beze změny.

**Důkaz**
Jediná zkouška v izolovaném profilu s ověřeným vlastním kontaktem.
Verze af553f52762b vrátila po 20,7 s send_attempted=false. Historie
vlastního chatu po výchozí značce bez odchozí zprávy. Dialog se zobrazil
krátce před koncem procesu. Přesná podmínka ztráty připravenosti neznámá.
Po kontrole identity obou listů byl výběr zrušen samostatně. Editor prázdný.

**Další krok**
Doporučená alternativa je předání souboru přes lokální schránku jako fileURL.
Ověřený je jen přenos uvnitř macOS. Ověření náhledu v aplikaci vyžaduje
samostatný souhlas. Při vložení by již mohlo dojít k odeslání.

## 2026-12-17 22:14 CET — Bezpečný výběr cesty k příloze ve WhatsAppu

**Stav**
Místní oprava rozlišuje vyhledávací pole od samostatného dialogu pro cestu.
Adaptér čeká na stabilní zaměření, vloží cestu jednou a kontroluje její
přesnou shodu před potvrzením. Při chybě smí zrušit jen vlastní výběr před
možným odesláním. SDK vrátí přes původní operaci pevný důvod bez soukromých
údajů. Ochrana proti opakování a kontrola příjemce zůstávají v platnosti.

**Důkaz**
Systém zobrazil vnořený dialog až po skončení adaptéru. Při kontrole byl
v poli starý údaj. Čtecí zkouška v reálném okně rozpoznala PathTextField,
vyloučila hledání a při simulaci zápisu odmítla starou hodnotu. Prošlo 38
testů odesílání včetně ztráty zaměření, změny cesty a restartu workeru.
Sestavení 855271d28cea prošlo místní kontrolou bez odeslání. V samostatné
testovací aplikaci se druhý dialog neotevřel, celý průchod nebyl ověřen.

**Další krok**
Před aktivací ověřit nové sestavení ve vlastním chatu jen s výslovným
souhlasem. Nepřebírat doklad předchozí verze ani neopakovat starou operaci.
Dosud bez změny provozní instalace, povolených kontaktů či pluginu.

## 2026-12-17 21:14 CET — Samostatné ověření adaptéru pro jednu fotografii

**Stav**
Po vydání a0247895 mířila kontrola fotografií stále na adaptér přejatý
pro samotný text. SDK proto před spuštěním odesílače správně odmítalo
neověřený režim. Oprava vybírá pro jednu fotografii v přímém chatu
samostatně ověřený soubor. Původní verze dál obsluhuje samotný text.

**Důkaz**
Shodná chyba ADAPTER_NOT_VERIFIED v relay i na Macu. Jeden odpovídající
návrh s obrázkem z ChatGPT, žádná účtenka spuštění. Prošlo 70 cílených
testů včetně zamítnutí po změně adaptéru a neopakování dříve odmítnutého
požadavku. Ověřen záznam fyzické zkoušky č. 4, stejný otisk programu
i obsah souboru v historii. Předběžná kontrola obou skutečných verzí
v izolovaném profilu prošla bez odeslání.

**Další krok**
Schválené vydání a aktivaci ověřit přes původní worker a whatsapp_status.
Neopakovat původní požadavek. Zkouška s jiným kontaktem vyžaduje samostatný
pokyn. Při skrytém záhlaví nestačí u jiného kontaktu pouze jméno.

## 2026-12-17 20:22 CET — Automatická zkouška fotografie č. 4

**Stav**
Po samostatném souhlasu odeslal adaptér jeden testovací PNG s popiskem
do vlastního chatu. Závěrečný stisk proběhl automaticky. Test použil
izolovaný profil SDK, simulované stažení a skutečný WhatsApp na Macu.
Provozní oprávnění i instalovaný adaptér pro text zůstaly beze změny.

**Důkaz**
Sestavení 7148a21a7f0a, WhatsApp 26.49.74. Jedno volání, jeden nový
odchozí dokument. SDK vyřešilo výsledek rozhraní unknown kontrolou historie
na sent, send_verified=true, retry_allowed=false. Nezávislá kontrola potvrdila
název, popisek, velikost a SHA-256. Doručení ani přečtení nejsou doložené.

**Další krok**
Neopakovat test. Před případným vydáním posoudit časovou rezervu transportu
a ověření ostatních příjemců při skrytém záhlaví. Zkouška nezahrnovala
odeslání z iPhonu, jiné kontakty ani skupiny.

## 2026-12-17 06:34 CET — Jedna fotografie do vlastního chatu

**Stav**
Třetí zkouška dospěla k náhledu s přesným popiskem. Adaptér vrátil unknown.
Po pokynu vlastníka a kontrole, že nic neodešlo, byl v tomtéž náhledu
samostatně jednou stisknut ověřený ovladač Odeslat. Žádné nové zadání SDK.
Odeslání je doložené, doručení a přečtení se z toho neodvozují.

**Důkaz**
Před stiskem seděla jediná volba vlastního účtu, popisek, jméno i SHA-256
dočasné kopie. V historii poté přibyl jeden nový odchozí dokument
se správným popiskem, názvem, velikostí a obsahem. Opravená kontrola
rozpoznala tutéž přílohu a odmítla pozměněný popisek. Oddělená účtenka
zachovává původní výsledek automatiky i zákaz opakování.

**Další krok**
Lokální sestavení 7148a21a7f0a kontroluje příjemce přímo v náhledu,
který překrývá ověřené záhlaví. Samotné jméno kontaktu nestačí.
Automatické dokončení ověřit jen novou samostatně povolenou zkouškou.
Žádný přenos přejímky, změna produkčních oprávnění ani nasazení.

## 2026-12-17 06:23 CET — Ověření vlastního kontaktu bez odesílání

**Stav**
Při kontrole vlastního chatu prošly oba způsoby otevření včetně obnovy
minimalizovaného okna. Lokální sestavení d07ec37dd9dd zůstalo oddělené
od instalovaného adaptéru pro text. Nevznikla žádná příloha ani zpráva.
Okno bylo po kontrole opět minimalizované.

**Důkaz**
U původního postupu bylo zaměření potvrzené, ale po stisku vnitřního tlačítka
zůstal výběr otevřený déle než osm sekund. Řádek ověřeného výsledku reagoval.
Při minimalizaci se samostatně projevila absence zaměření v Accessibility.
Původní účtenka druhého testu nerozlišuje, co přesně nastalo tehdy.
Pět kontrol aktuální verze prošlo, z toho dvě z minimalizovaného okna.
Sestavený adaptér potvrdil self_verified=true a sends_performed=0.

**Další krok**
Přejímka odesílání jedné fotografie s přesným popiskem je samostatná.
Pouze po novém výslovném souhlasu použít jeden syntetický obrázek a vlastní
účet. Obě předchozí operace jsou uzavřené. Bez přenosu oprávnění na nový otisk.

## 2026-12-16 22:39 CET — Druhá samostatná zkouška fotografie

**Stav**
Po novém souhlasu proběhlo jedno volání opravené binárky v izolovaném
profilu s jediným vlastním kontaktem, syntetickým PNG a popiskem.
Výsledek failed, send_attempted=false. Historie vlastního chatu po zkoušce
neobsahovala žádnou novou odchozí zprávu. Žádné jiné odeslání. Nic neopakovat.

**Důkaz**
Po přechodu do vlastního chatu byl vidět výběr kontaktu. V popředí byl
WhatsApp, ale při následné kontrole chyběla aktivní aplikace v Accessibility.
Původní účtenka neodlišuje přesnou příčinu. Oddělená kontrola bez příloh
a bez funkce odeslání poté ověřila vlastní profil i kartu kontaktu.
Přejímka fotografie se tím nepotvrdila. Nasazený adaptér textů se nezměnil.

**Další krok**
Než se nabídne další skutečná zkouška, ověřit stabilitu výběru vlastního
kontaktu bez přílohy a odlišit ztrátu zaměření od neúčinného výběru.
Oba souhlasy jsou vyčerpané. Nepovolovat fotografie bez důkazu.

## 2026-12-16 22:33 CET — Přejímka jedné fotografie z ChatGPT

**Stav**
Přenos obrázku z ChatGPT do SDK na Macu skutečně prošel. Účtenka importu
a návrh souhlasily v počtu bajtů a SHA-256. Návrh pro povolený kontakt
obsahoval jednu fotografii bez popisku. Zastavil se ještě před spuštěním
nativního adaptéru, chybí attachment_preview_verified.

**Ověření**
Jediný výslovně povolený fyzický test se syntetickým obrázkem a popiskem
do vlastního chatu skončil failed, send_attempted=false. Historie nepotvrdila
žádný nový odchozí záznam. Pokus je uzavřen. Při samostatné diagnostice bylo
po otevření odkazu krátce vidět jen předchozí záhlaví. Editor pak chyběl
až do načtení chatu. Jde o reprodukovanou chybu, přesné místo původního
selhání nelze ze staré účtenky potvrdit.

**Další krok**
Lokální Swift oprava čeká na dvě stabilní čtení, kontroluje prázdný editor
a oprávnění k importované fotografii. Ověření vlastního účtu na Macu prošlo
bez výběru přílohy. Produkční adaptér pro text zůstal beze změny. Novou
přejímku provést pouze po dalším konkrétním souhlasu, opět výhradně ve vlastním
chatu. Nepřenášet doklad mezi různými otisky. Původní operace neopakovat.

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

## 2026-12-03 08:58 CET — Soukromý plugin vydaný a Mac spárovaný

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

## 2026-12-02 21:34 CET — SDK a relay vyvinuté místně

Doplněné místní nástroje get_latest_photo a send_whatsapp v původním SDK,
sdílený deterministický relay, trvalá D1 fronta s oddělenou identitou Macu a
potvrzení konkrétního odeslání pouze v localhost Cockpitu. Obrázkový náhled,
revize/TTL/hash/generace a trvalé sending/unknown účtenky brání změně podkladů
a automatickému replay. Ztracená odpověď ani probuzení Macu nespouštějí druhé
odeslání. Původní ruční podklady zůstaly zachované.

Data: data/samantha-personal-connector-tools-20261202, základc3ff6c6c.
Samostatný soukromý Site zdroj8913ba5855faddb2cd1cdc5820ff012ab5fb946e,
základ78c117ea, čistý checkout a místní Git bundle. Nevznikl push/nasazení
ani hosted D1; současný plugin při přímém ping stále0.1.0/test-data/offline.
Main a společný runtime vlastní Will, p+n mu Míla výslovně přenechal.

96 cílených Python testů (včetně runneru3 Node frontend scénářů),17 Site
Node testů, tsc a oficiální build PASS. Syntetická integrace plugin→SDK→
worker→místní náhled→falešný send→původní cloud receipt PASS:1 transport call,
0 replay,0 skutečných zpráv. Safari potvrdil obrázek a zablokovaný nativní
send i po checkboxu. Swift sestavení a čtecí preflight PASS (WhatsApp26.46.74,
AX trusted=true,0 send); attachment preview/caption/Send dosud fyzicky
NEPŘEJATÉ. Bez acceptance.json svázané s binárkou/verzí zůstává sender off.

Klíčenka nepoužitá, Mac nespárovaný, worker/služba nespouštěné nad reálnými
daty. Nečetla se skutečná fotografie a žádná zpráva se neposlala. Zdrojové
fotky se nemění; případné privátní send-spool kopie zatím nemají auto úklid.
Povinná doménová brána: přesný konečný výsledek/podepsaná účtenka je v
private/personal_connector_tools_20261202/completion.json; text sám není
provozní nebo publikační důkaz.

Další krok: Willova koordinovaná integrace/p+n; samostatně schválené vydání
existujícího soukromého Sites, poté párování/foreground worker a přesně
potvrzený jediný vlastní WhatsApp test se syntetickou fotografií. Jana a
fyzický iPhone odděleně. Nezakládat nový plugin, neměnit audience na public,
neinstalovat službu a neopakovat staré p+n ani nejisté odeslání.
Kontrakt technical/personal_connector_sdk_relay.md; projekt
projects/personal_connector.md; handoff/TVBCP project-samantha-infrastructure.

## Historie předchozích etap


Stav 2026-12-02: první místní základ podle ZIP v0.2 je pushnutý a nasazený
v Cockpitu jako2dd2db72, code stamp d713f5361ec0e6f0. Kanonický pracovní proud
`project-samantha-infrastructure`, jeho existující handoff a TVBCP. Nový
TVBCP ani druhý SDK agent se nezakládají. Úplný audit: `docs/personal_connector/DISCOVERY.md`.

## Nasazené čtení a aktivované Dokumenty

Stávající Samantha SDK dostává dva nástroje: `personal_connector_status` a
`personal_connector_latest_photos`. Po výslovném pokynu Míly jsou celé Dokumenty nastavené a čtení zapnuté;
adaptér stále prochází jen první úroveň a podporované fotografie. Model nemůže měnit oprávnění ani poslat
obsah. Native Python operace jsou zapsané v capability registry.

Cockpit má odkaz Servis → Osobní konektor, stránku `/personal-connector`,
stav, výběr jedné složky, povolení, vypnutí a poslední tři fotografie.
Změnové POST vyžadují loopback klienta a přesný localhost Host/Origin.
Čtení jen první úrovně, JPEG/PNG/HEIC ověřené dekódováním, řazení mtime/name,
meze velikosti/pixelů/počtu, žádné symlinky nebo speciální soubory.
Krátkodobé file_id vážou generaci oprávnění a identitu/SHA-256; vypnutí je
zneplatní i po zapnutí. Před dalším použitím se soubor znovu ověřuje.

Privátní SQLite v `data/private/personal_connector/`, bez skutečných dat v
Gitu. Status a otevření stránky netvoří DB. Míla nyní povolil Dokumenty přes místní control API. Aktivace nečetla skutečné
fotografie; vývojové testy používají tmp.
Místní stav rozlišuje čtení na Macu od dosud nepřipojeného cloudu.

## Zachované a otevřené

Existující soukromý Sites/plugin pouze auditován, stále demo ping/list;
8 testů MCP zdroje PASS, nasazená verze 1 bez dokladu shody s Git HEAD.
Nenastaveny secrets, databáze D1/R2 ani veřejný přístup. Cloudový relay,
get_file/export obsahu, identity, polling/heartbeat, iPhone přes mobilní data,
WhatsApp, potvrzování send a LaunchAgent zbývají podle etap 3–7 ZIPu.
Nikdy nevydávat místní test za fyzickou přejímku nebo potvrzené doručení.

Původní vývoj v existující kopii Data na větvi
`data/samantha-personal-connector-p1-20261202` je začleněný do mainu.
P+n první etapy dokončené, bez instalace služby a bez cloudových změn.
Následuje místní fyzická přejímka a autentizovaný relay pro stávající
soukromý hosting; jeho publikace vyžaduje samostatný souhlas a ověření cíle.
Při neprůkazném servisním přístupu zastavit cloudovou část a navrhnout
alternativy s náklady; nezveřejňovat endpoint jako náhradní řešení.

## Ověření

22 funkčních/HTTP testů nového konektoru: syntetické JPEG/PNG/HEIC, poškozené
obsahy, shody časů, symlinky/FIFO, změna kořene/souboru během výběru,
vypršení po znovuotevření DB, vypnutí, přísná schémata SDK, stejné origin a
odmítnutí vzdáleného klienta. Samostatně 8 existujících MCP testů PASS.
Povinná cílená doménová brána:1870 PASS, podepsaná účtenka k implementaci.
Po doplnění pouze dokumentace rozhoduje program o převzetí pokrytí.
Vizuální browserová kontrola nedostupná (browser access host unavailable);
aktuální projektový zápis sám není provozní audit.


## Ověřené vydání

Účtenka59c7f1f35d87292f343d422626fbebba: completed,2 commity, push/deploy
confirmed,1870 PASS reused, smoke5/5 a chráněné služby shodné. Adam po
vydání jednou ověřil přesnou shodu živého HTML /personal-connector se zdrojem,
status vypnuto/bez mapování/bez cloudu/bez WhatsApp a nepřítomnost nové DB.
Přímá terminálová účtenka byla převzatá; returned_to_adam=false je portálový
příznak a není důvodem opakování. Detaily v soukromé release-verification.json.
Tento následný dokumentační zápis čeká na příští balíček.


## Navazující vývoj WhatsAppu (místní, dosud bez p+n)

`personal_connector_whatsapp.py` přidává ruční párování ověřeného čísla,
přesné hledání kontaktu, bezpečný návrh s přílohami, úplný místní náhled,
potvrzené podklady, zrušení a ověření původní operace. SDK má jen hledání,
přípravu a redigované dohledání; párování/potvrzení/export jsou jen místní UI.
Model nemůže odeslat. UI obsahuje chat link bez textu v URL, kopírování textu
a stažení přesně ověřených příloh pro ruční vložení do WhatsAppu.

Jde o ruční variantu povolenou zadáním, protože osobní API/bezpečný GUI sender
nebyly doložené. Skutečné odeslání je na uživateli v aplikaci WhatsApp;
výsledek je not_observed, ne tvrzení o neodeslání nebo doručení. Automatický
sender, cloud relay a mobilní volání nejsou součástí tohoto kroku.

77 cílených kontrol PASS a syntetická UI cesta v Safari až po podklady.
Povinná doménová brána podle skutečného kandidáta má vlastní podepsanou účtenku.
Technický kontrakt a primární zdroje: `technical/personal_connector_whatsapp.md`.
Dokumenty zůstávají skutečně aktivované v nasazené první etapě; nová WhatsApp
část je pouze v Data a čeká na samostatné p+n. Reálný kontakt se nepároval,
žádné zprávy ani fotografie se neposlaly, síťová/službová konfigurace beze změny.
