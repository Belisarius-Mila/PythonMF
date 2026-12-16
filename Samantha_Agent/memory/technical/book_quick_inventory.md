# Rychlé přidávání knih podle ISBN

Proud `project-knowledge-library`; kanonický handoff
`knowledge_library_article_editing_2026_07_16.md`, existující TVBCP
`knihovna_cockpit.txt`. Návrh a upřesnění Míly13.11.2026.

## Hledání v Cockpitu (15. 12. 2026)

Na kartě Knihy vyžaduje `/api/library/search` shodu všech slov v názvu
a autorovi dohromady. Volba „Ve fulltextu“ posílá `fulltext=1` a rozšíří
hledání o anotaci. Ve výchozím režimu se textové soubory vůbec nečtou.
U anotací se využije již načtený seznam knih. Není potřeba další index.
Vyhledávání podle ISBN při přidávání i filtry v přehledu zůstávají samostatné.

## Uživatelský průchod

Knihovna → Knihy → Naskenovat / přidat ISBN. Zadní kamera nebo lokální
fotografie čárového kódu, případně ruční ISBN-10/13. Náhled názvu, autora,
roku, dostupných kategorií a obálky; údaje lze opravit. Uložit do knihovny je samostatné potvrzení.
Další kniha začíná nový záměr, dokončené uložení nejde dvojklikem opakovat.

Od úpravy 16. 12. 2026 lze nad tlačítkem Uložit do knihovny zvolit umístění
ze stejné nabídky jako při běžném přidání knihy. Výchozí je „půda“. Po změně
platí poslední volba pro další skeny, fotografie i ruční ISBN v tomto formuláři.
Prohlížeč ji uchovává v localStorage pro danou adresu Cockpitu i po načtení
stránky znovu. Když už místo v nabídce není, předvolí se opět „půda“.

Hromadné přiřazení přes Doplnit umístění na Macu zůstává samostatné a nemění
volbu pro příští sken. Výchozí přehled ukazuje knihy bez umístění, lze zobrazit i ostatní.
Základní kartu lze také upravit stávajícím editorem. Podrobný původní
formulář pro nové knihy si ponechává své validace a stávající funkce.

Stejné ISBN-10/13 znamená stejné vydání. Duplicitní sken nabídne otevření
uložené knihy nebo vědomé přidání dalšího fyzického exempláře.

## Kamera a obálky

Lokálně přibalený zxing-wasm/reader3.1.6, MIT, JS+WASM z jednoho balíčku;
SHA-512 balíčku ověřený proti npm integrity, SHA-256 jednotlivých souborů
v vendor/zxing-3.1.6/provenance.json, licence vedle nich. Pevné verzované
trasy /assets/book-scanner/3.1.6/, žádné stahování runtime z CDN.
Načítání až při použití skeneru, pouze video bez mikrofonu. Jedno platné
knižní ISBN zastaví kameru; zavření, skrytí stránky a pagehide také. Pozdní
povolení kamery po zavření se ihned uvolní. Výsledek dekódování po zavření
nepřepíše nový průchod. Neknižní EAN a neplatné kontrolní číslice se odmítají.

Kamera a fotografie kódu se zpracují v telefonu. Do veřejného katalogu
odchází jen ISBN. Přístup kamery vyžaduje HTTPS/povolení uživatele.
Fyzické ostření/čitelnost na Mílově iPhonu ještě nebyly ověřené.

Místní verze14.11. používá pro online náhled ověřený cache3.obalkyknih.cz,
s náhradou přes Open Library. Platný dosavadní ISBN odkaz je vstupní identita;
metadata ani formát uložených knih se nemění. Prohlížeč posílá pouze origin
registrovaného katalogu a obrázek je vždy odkazem na detail zdroje.
Vlastní fotografie a uložené místní miniatury mají přednost. Změna ISBN
v editoru nadále odstraní starý katalogový odkaz. Nedostupný náhled neblokuje
uložení knihy a pozdní odpověď nepřepíše novou knihu nebo místní obrázek.

Obrázky Obálkyknih.cz se přes server Samanthy nestahují ani trvale neukládají.
Souhlas s jejich trvalými miniaturami není doložený. Dosavadní výslovné Uložit
nadále může stáhnout pouze povolený Open Library JPEG stejným původním
postupem. Formulář rozlišuje online náhled a miniaturu uloženou na Macu.
Nové napojení je lokální; nasazení a fyzický iPhone pilot jsou další krok.

## Katalog

Původní lookup_book_by_isbn má nadále výchozí enrich=True. Nová rychlá
cesta enrich=False vrátí první úspěch Knihovny.cz bez čekání na Open Library;
fallback při chybě/nedohledání zůstává. lookup_book_preview normalizuje ISBN
na13 číslic a vytvoří pouze pevný odkaz na obálku. Ostatní staré výsledky
se nemění. Tuto vymezenou část dodala registrovaná Luna, Adam zkontroloval
konkrétní diff, nezávislé větve a převzal přesný candidate_digest.

CatalogPreview má nejvýše200 záznamů v paměti procesu, TTL24h a zámek,
který sdružuje souběžné dotazy stejného ISBN. Open Library opener omezuje
četnost na nejvýše jeden dotaz za sekundu. Cache se neukládá na disk.
Timeout katalogu umožní ručně doplnit název; pozdní výsledek nepřepíše jiný
ISBN ani ruční opravu. Odkaz na obálku není důkaz její skutečné dostupnosti.

## Ukládání a obnova

Používá současný soukromý article_archive, sdílený .archive-write zámek,
stejný registr a článkové soubory. Nová karta má book_record_state=basic,
prázdný article.txt a zvolené umístění. Doplněním anotace, autora a umístění
lze základní kartu dokončit. Staré karty se nemigrují.

Nový formulář posílá `book_location` přímo při vytvoření. Server ověřuje
hodnotu proti `list_book_options` před rezervací a zahrne ji do otisku i metadat.
Při obnově platí původní požadavek bez ohledu na novější volbu v prohlížeči.
Staré požadavky bez tohoto pole mají původní otisk a prázdné umístění.

inventory_operations.json je privátní evidence původních požadavků. Před
zápisem souborů se rezervuje konkrétní request_id, otisk a přesná metadata;
ID karty je deterministické z request_id. Stav po pádu se čte přes původní ID.
Status nevytváří knihu ani nepokračuje v zápisu. Explicitní dokončení může
použít jen původní rezervaci. Dvojklik, reload, ztracená odpověď ani restart
nemohou vytvořit další kopii. Starý dokončený požadavek neobnoví vyřazenou
knihu a nepřepíše pozdější editaci. Poškozená evidence/registr zápis blokují.

Přiřazení umístění kontroluje všechny vybrané revize před prvním zápisem,
nejvýše100 knih. Má vlastní stabilní ID a plán změn. Pád uprostřed může
zanechat částečný výsledek; zůstane pending, nikoli falešně hotovo. Dokončení
stejné rezervace přeskočí přesně známé již provedené zápisy a odmítne
cizí změnu. Konflikt lze po přečtení aktuálního stavu vědomě převzít a začít
novým výběrem; původní evidence se nemaže a nová změna nesmí potichu přepsat
mezitím upravené záznamy. Nejde o all-or-nothing transakci více karet.

Browser před jediným POST uloží původní payload/ID do localStorage tohoto
soukromého Cockpitu. Při výpadku nejprve pouze GET stejného ID. Další POST je
jen výslovné Dokončit původní zápis a má totožný původní payload/identitu.
Bez dostupného browserového úložiště se POST nespouští. Neznámý zápis se
nezahazuje ani automaticky neopakuje s novým ID. Potvrzené vyřazení původní
karty lze vzít na vědomí, aniž by se znovu vytvořila.

## Registrované rozhraní

- GET /api/library/book/quick-lookup?isbn=…: pevné veřejné katalogy, RAM cache.
- GET /api/library/books/inventory: aktuální knihy, revize a počet bez umístění.
- GET /api/library/book/quick-status?request_id=…: jen původní identita.
- POST /api/library/book/quick: výslovné uložení základní knihy.
- POST /api/library/books/locations: vybrané ID/revize a konkrétní umístění.
- Statické reader.js, zxing_reader.wasm a LICENSE.txt: pevný allowlist cest.

HTTP zachovává původní Host/Origin ochrany Cockpitu. Pouze hlavní dokument
/ má camera=(self), CSP wasm-unsafe-eval (bez obecného unsafe-eval) a
img-src pro covers.openlibrary.org a cache3.obalkyknih.cz. Globální
Referrer-Policy zůstává zachovaná; origin se povoluje pouze přímo na
obrázku ověřeného poskytovatele. Ostatní stránky/API zachovávají původní
zákaz kamery a původní CSP. Žádné mikrofonní oprávnění se nerozšiřuje.
Capability registry
book_inventory_read a book_inventory_save, dvě POST akce v centrálním
registru. Žádná AI, zpráva, mazání, nasazení, služba nebo nová aplikace.

## Přejímka

Cílené Python/Node testy, skutečný pád vlastního procesu, souběh dvou zápisů,
chyba disku po publikaci a uprostřed přiřazení, ochrana pozdější editace,
nejistá odpověď bez replay, checksum, cache, HTTP dotazy a asset allowlist.
Skutečný headless Edge: uložení, duplicita, vědomý další exemplář, přiřazení
umístění dvěma knihám, zahozená serverová odpověď a reload se stejným ID.
Skutečný přibalený WASM dekódoval vykreslený EAN-13 na9780385472579.
Viewport390/1280 ověřený přes CDP bez přetékání, vizuální kontrola390px.
To není fyzická přejímka iPhone kamery nebo nasazeného kompletního Cockpitu.

Po samostatně schváleném p+n ověřit Mílův iPhone, oprávnění/ostření/rotaci,
Safari i ikonu Cockpitu, skutečná ISBN přibližně 20 knih a navazující výběr umístění.
Měřit první start zvlášť od opakovaného skenu, katalog, obálky a zápis.

Zdroje: https://github.com/Sec-ant/zxing-wasm ;
https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia ;
https://openlibrary.org/dev/docs/api/covers ; https://openlibrary.org/developers/api .

Dodatečná integrační kontrola našla původní camera=() a CSP zákaz WASM/
externích obálek; bez změny by izolovaná komponentová QA neprokázala funkci
v produkčních hlavičkách. Úprava omezená na hlavní dokument,327 bezpečnostních/
integračních testů PASS. Headless celé COCKPIT_HTML se skutečnými hlavičkami
prošel stejný tok. Chromium mock kamera: povolené pouze video, stop ukončil
oběhové stopy; fyzický objektiv iPhone tím není ověřený.

Finální místní stav13.11.: dokončeno, plná brána3783 OK/31 skip,646,686s
samotné testy. Všech21 zdrojů shodných s tested_sources_final.json.
Bez p+n nebo fyzické iPhone kamery. Kompletní Downloads testovací scénář
Samantha_Knihovna_ISBN_testovaci_scenar_2026-11-13.txt navazuje až po vydání.


## 2026-11-13 15:59 CET — Lokální oprava nereagujícího startu kamery

Hotovo: Připravené okamžité vyžádání kamery po klepnutí, bez předchozího
čekání na JS/WASM čtečku. Stav je u tlačítka před náhledem, opakované klepnutí
při startu blokované; chyba povolení či čtečky je viditelná. Načítání JS/WASM
má15s mez a při chybě ukončí stream. Pozdní starý start nezastaví novou kameru.

Rozhodnutí: Míla nahlásil první fyzický iPhone problém „Skenovat kamerou“
bez viditelné reakce. Konkrétní příčina na jeho zařízení ještě není potvrzená;
čeká informace Safari versus ikona a znění původního stavu. Oprava odstraňuje
prokázané čekání před žádostí a chybějící ohraničení chyb. Zápisy knih,
umístění, katalogy, oprávnění HTTP a modely se nemění.

Další krok: Samostatné p+n opraveného commitu a znovu fyzický iPhone sken.
Navrhované další kroky: Po úspěšném startu pilot přibližně20 knih, včetně
duplicity a chybějící obálky. E-mailový A+C zůstává odložený.

Technický důkaz: První verze je již vydaná v0ec447e7, runtime účtenka
1267634111aad32de7f188312d900770 confirmed; dnešní následný audit HTTP/HTTPS
potvrdil přesně shodné HTML, camera=(self) a obě čtecí asset URL HTTP200.
Regrese okamžité žádosti FAIL před opravou → PASS po ní; šest nových
Node průchodů (odmítnutí, timeout, chybějící API, chyba WASM, zavření, restart)
a původní životní cyklus/ukládání PASS.60 cílených Python testů PASS/13,294s,
rychlá statická brána PASS. Celé COCKPIT_HTML se skutečnými hlavičkami,
viewport390, falešná video-only kamera před uvolněním pozdrženého reader.js,
viditelný stav a následné načtení skutečného WASM PASS. Zablokovaný WASM
zobrazí chybu, ukončí stopy a znovu zpřístupní tlačítko.0 zápisů archivu.
Nová oprava je pouze lokální, bez p+n a bez potvrzené fyzické iPhone přejímky.
Logy library_camera_start_browser_20261113.log a library_camera_start_static_20261113.log;
privátní doklad camera_start_fix_browser_qa/result.json.


## 2026-11-13 17:35 CET — Doplnění roku z českého katalogu, obálka čeká na ISBN

Hotovo: Po otevření přes HTTPS Míla potvrdil načtení knihy na iPhonu.
Následně nahlásil chybějící rok a miniaturu. Rok je lokálně opravený:
českému API se výslovně vyžádají publicationDates/publishers a z odpovědi
se převezme jednoznačný rok, bez dalšího dotazu a čekání na Open Library.
Neplatné a víceznačné roky se neodhadují.

Rozhodnutí: Rozsah zůstává rychlá ISBN inventura. Obálky se nadále zkoušejí
přes Open Library; konkrétní případ zatím není ověřený, protože chybí ISBN.
Žádná registrace další služby ani její oprávnění se nepředpokládají.
HTTPS lze uložit jako novou ikonu z Safari; relativní PWA manifest zachová
HTTPS původ. Není potřeba další aplikace.

Další krok: Převzít ISBN od Míly a ověřit konkrétní chybějící obálku;
opravený rok vyžaduje samostatné schválené p+n.
Navrhované další kroky: Potom pilot přibližně20 knih a umístění na Macu.

Technický důkaz: Kamerová oprava4e7007ae je skutečně nasazená, účtenka
d4e292cadfbff224094fd22cb4614ccd, push/deploy confirmed, plná brána3823,
smoke5/5 a přesná HTTP/HTTPS shoda HTML. Nová oprava roku:36 cílených
PASS/1,462s, dva regresní FAIL před opravou → PASS po ní, statická brána
PASS. Veřejný příklad9788025229033 vrací2018, Egmont,0,384s; nejde
o ISBN nahlášené Mílou. Logy library_year_czech_catalog_*_20261113.log.
Výchozí API roku neposílalo; explicitní field[] jej poskytuje. Zdroj schématu:
https://github.com/vufind-org/vufind/blob/dev/config/vufind/SearchApiRecordFields.yaml .
Tato nová metadata změna je pouze lokální; soukromé knihy se nepřepisovaly.


## 2026-11-13 20:17 CET — Kategorie z katalogu a skutečné místní miniatury

Hotovo: Na výslovné upřesnění Míly je kategorie nepovinná; přebírá se pouze
žánr/formát označený katalogem jako genre/form, bez odhadu podle témat.
Při chybějícím údaji zůstávají tags prázdné a přehled ukáže Bez kategorie.
Rychlý formulář umožní převzaté kategorie opravit. Nová katalogová kategorie
zůstane vybraná i při následné podrobné editaci.

Rozhodnutí: Po potvrzení Uložit do knihovny se dostupná miniatura z pevné
Open Library URL skutečně uloží jako soukromý JPEG na Macu. Náhled ani sken
samy soubor nebo knihu neukládají. Limit vstupu2 MiB/8 Mpx, timeout3 s, JPEG
nejvýše240×320 a64 KiB, bez EXIF; přesměrování jen na tentýž HTTPS host.
V registru je stávající příloha book_cover; seznam i detail čtou místní API.
Nedostupná miniatura neblokuje knihu a UI výslovně oznámí uložení bez obálky.
Staré knihy se hromadně nemění a nejsou znovu stahované.

Technický důkaz:49 cílených testů ISBN/uložení/stahování PASS; dalších83
frontend/archive/photo/persistence PASS. Node ověřuje převzetí kategorií,
pozdní ruční editaci, skutečný nový payload a návrat na místní obrázek.
Mobilní/desktopový headless browser390/1280 PASS: místní příloha i obrázek
v seznamu mají naturalWidth>0 při zablokovaném covers.openlibrary.org;
ztracená odpověď a reload nezaloží duplikát. Lokální logy
library_thumbnail_browser_qa_20261113.log a library_thumbnail_live_catalog_20261113.log.
Plná brána: 3850 testů OK/31 skip, 642.1 s; statická i plná brána PASS.

Obnova: Nové volitelné categories/store_cover vstupují do otisku jen pokud
jsou ve vstupu. Staré čekající požadavky mají původní otisk i chování.
Zápis nejdřív rezervuje přesný JPEG a SHA-256, potom vytvoří výhradně nový
soubor, metadata a registr. Opakování používá původní bajty, nikoli síť;
cizí soubor nepřepíše. Po úspěchu rezervace obsahuje již jen otisk a metadata.
Změna ISBN ponechá všechny soubory, ale katalogový obrázek jiného vydání
přestane nabízet jako obálku. Vlastní fotografie má přednost.

Zdrojové vazby: Předchozí oprava roku bb05bf8f byla samostatně vydaná
účtenkou3fef2e2d678aeb969918e5f9902ac33c, push1/deploy confirmed,
3823 testů a smoke5/5. Tento nový krok zatím nemá p+n. Veřejný katalog
pro ISBN9788024932460 živě vrací2016 a dvě žánrové kategorie; Open Library
obálku nemá (404). Veřejný kontrolní vzorek9780385472579 vrací JPEG1459 B.
Živá knihovna se těmito testy neměnila.

Rizika: Fyzická přejímka nového formuláře na iPhonu zůstává po nasazení.
Obálkyknih.cz nejsou integrované. Jejich podmínky trvalé ukládání zakazují;
předchozí registrační dotaz trvalé stahování nepožadoval. Míla musí doplnit
dotaz výslovně i na malé soukromé trvalé miniatury a získat jejich souhlas.
Zdroj: https://www.obalkyknih.cz/about ; Open Library postup:
https://openlibrary.org/dev/docs/api/covers . Žádná zpráva se nyní neposílala.

Další krok: Samostatně schválené p+n této konkrétní změny; pak telefonní
pilot a umístění na Macu. Poskytovatele českých obálek doplnit až podle
odpovědi a dohodnutých podmínek. E-mailový A+C test zůstává odložený.

Ověřovací prostředí: První plná brána měla pouze7 chyb pomocného Git commitu
v email_service_control (Author identity unknown); žádná funkční chyba
nové změny. Bez změny skutečného Gitu prošla s procesní syntetickou Git
identitou celá dotčená sada30 testů a potom znovu i úplná brána.
Konečný log: library_thumbnail_full_gate_verified_20261113.log;
podrobná měření: library_thumbnail_unit_timings_20261113.log.


## 2026-11-14 14:38 CET — Online obálky z Obálkyknih.cz

Hotovo: Místně napojený rychlý ISBN náhled a seznam knih přes ověřený
cache3.obalkyknih.cz. Obrázek otevírá povinný odkaz na zdroj, název v seznamu
otvírá naši knihu. Chyba, prázdný1×1 obrázek a5s čekání v náhledu přejdou
na Open Library. Lazy obrázky v seznamu se nevyčerpají dřív, než jsou vidět.
Uložení knihy zachová online náhled; vlastní fotografie a místní miniatura
mají přednost. Nové vysvětlení rozlišuje online a místně uloženou obálku.

Rozhodnutí: Míla výslovně zadal napojení i při částečném rozšíření oprávnění
mezi servery. Používá se doložený cache3 a dosavadní náhrada Open Library.
Pouze pro tento obrázek odchází registrovaný origin, žádná cesta či parametry
našeho soukromého katalogu. Trvalé ukládání obálek Obálkyknih není schválené;
server je nestahuje. Původní ukládání Open Library, metadata, zápisové
identity, zdrojové vazby a ochrana při změně ISBN zůstávají zachované.

Další krok: Samostatné p+n proudu project-knowledge-library do runtime
Cockpitu a fyzická přejímka na iPhonu. Tato změna ještě není nasazená.

Navrhované další kroky: Schválená náhrada prozatímních kategorií26obory,
oddělené žánry/formy a témata; dynamické filtry jen ze skutečně uložených
knih s počty. Jde o další samostatný krok. Trvalé miniatury Obálkyknih
doplnit jen podle výslovné dohody s poskytovatelem.

Technický důkaz:88 cílených Python testů včetně Node regresí PASS. Finální
frontendový kontrakt znovu23 PASS. Skutečný headless prohlížeč na registrovaném
HTTPS originu načetl živou obálku170×240 a ověřil backlink, uložení bez
kopie Obálkyknih, chybový/1×1/timeout fallback, místní prioritu i lazy scroll.
Viewporty390/1280 bez přetékání;2 syntetické knihy v izolovaném archivu,
0 produkčních POST a0 neodchycených výjimek. Logy obalkyknih_*_20261114.log;
privátní podklady data/private/obalkyknih_integration_20261114/.
Statická brána logs/obalkyknih_static_gate_20261114.log.

## Katalogové obory a rostoucí filtry —14.11.2026

Nová lokální verze ukládá vedle původních tagů volitelný snapshot
book_classification v1: isbn, subjects, genres, topics, languages a source_url.
Obory používají26 názvů z aktuálního Knihovny.cz. MARCXML vybraného záznamu,
nikoli společné vyhledávací fasety, poskytne pole072 se schématem Konspekt.
Číselné $9 nebo přesný kód $a se převedou oficiální tabulkou recordmanager2
Moravské zemské knihovny. Zdroj, datum a SHA-256 tabulky jsou vedle dat.
Neznámý kód, chybějící údaj, neplatné XML nebo více vložených záznamů se
neodhaduje. Žánr/forma pochází jen z typovaného genre/form; témata z topic
včetně poddělení. Jazyk případně z dokumentového041$a nebo008, nikoli041$h.

Rychlý náhled zobrazuje třídění samostatně; vlastní štítky zůstávají volitelné.
Stejný snapshot umí předvyplnit katalogové dohledání v podrobném vytvoření
nebo editoru, přetrvá až po výslovném Uložit. Změna ISBN zneplatní třídění
předchozí knihy. Běžná editace bez nového snapshotu původní třídění zachová.
Nový snapshot musí být vázaný ke stejnému ISBN a zdrojovému katalogu.

Přehled knih sestavuje obory, žánry, témata, jazyky, autory, umístění i
původní štítky pouze z aktuálně uložených knih. Nabídka má počty a volbu
Bez zařazení. Více hodnot jednoho pole znamená OR, různá pole AND.
Počty a nabídky zohlední ostatní filtry; vlastní vybraný filtr nevylučují.
Vybraná hodnota s nulovým výsledkem zůstane vidět a sama se nezruší.
Seskupení Podle oborů používá nové obory. Témata/jazyk/původní štítky jsou
v rozbalitelných dalších filtrech; autor a umístění zůstávají dostupné.

Staré tagy se nemigrují ani nehádají. Dosavadní slovník vlastních štítků
zůstává kompatibilní. Živé knihy nebyly hromadně přepsané. Starší knihu lze
jednotlivě doplnit přes Dohledat podle ISBN a Uložit úpravy. Staré durable
payloady bez book_classification mají totožné fingerprinty; status/replay
nevyhledává katalog a při obnově používá pouze původní rezervovaná metadata.
Podrobné důkazy: reports/book_catalog_classification_20261114.md.


## 2026-11-14 18:56 CET — Ruční obor a zrušení prozatímních kategorií

- Dosavadní verze93d6fac3 byla úspěšně vydaná přes Terru; živé HTTP302,
  HTTPS, katalog a zdrojová shoda jsou doložené v privátní účtence
  combined_release_20261114/live_verification.json. Míla nyní potvrzuje,
  že skenování na iPhonu funguje výborně. Toto není přejímka dnešní nové úpravy.
- Nový místní krok: z rychlého přidání, podrobného formuláře, editoru,
  přehledu a API voleb odstraněné původní knižní kategorie. Nové zápisy
  je neukládají. Technické značky obrázků a ostatní knihovní sekce zachované.
- Obor lze ručně vybrat z26 oficiálních hlavních oborů Konspektu, také
  bez katalogového zařazení nebo ISBN. Vlastní27.obor nevzniká. Ruční původ
  je oddělený od nezměněného katalogového snapshotu. Filtry používají
  výsledný ruční obor; běžná editace jej zachová, změna ISBN jej zneplatní.
- Konspekt se dále člení na skupiny, např. Beletrie → Česká próza.
  Žánr/forma a témata jsou samostatné osy. Podskupiny nyní neukládáme.
- Bezpečné čištění starých živých kategorií je pouze připravené: připravený
  přesný náhled, kontrola souběhu, původní bajty v záloze před prvním zápisem,
  obnovitelný stav. Původní transakční historie zůstává neměnná kvůli replay.
  Žádný startup hook, HTTP apply ani automatická migrace.
- Hromadné soukromé čištění čeká na NOVÉ potvrzení přesnou větou podle
  technical/global_safety_brake.md. Starší potvrzení jiného úkolu neplatí.
  Nové p+n zatím není autorizované. Další krok: předložit konkrétní náhled a požádat o příslušné potvrzení.
  Místní vývoj dokončený; Plná brána PASS: 3908 testů / 765.447s, 31 přeskočených.
- Důkazy: reports/book_manual_subjects_20261114.md, soukromé podklady
  data/private/book_subject_edit_20261114/. Data worktrees, ScienceNews,
  odložený emailový A+C test a aktivace agentů beze změny.


Historické popisy původních kategorií výše jsou překonané tímto krokem.
Podrobný kontrakt a ověření: reports/book_manual_subjects_20261114.md.


## 2026-11-14 19:58 CET — Dorovnání soukromého mostu po vydání

Hotovo: Ruční knihovní obory jsou vydané a jednorázové čištění starých
kategorií dokončené. Přesné zálohy, všechny knihy, obrázky a zařazení zachované;
historie operací se neměnila. Kanonický stav nyní odpovídá dokončeným účtenkám.

Rozhodnutí: Míla zadal pořadí knihovna (jemnější skupiny Konspektu), potom
konkrétní iPhone UI a poštovní A+C. Vývoj skupin schválený; nové p+n ani
hromadná migrace tím nejsou povolené. Vnější watchdog zůstává pouze návrh.

Další krok: Zpětně kompatibilně doplnit skupiny z vybraného MARC072 a jejich UI.
Navrhované další kroky: Fyzická přejímka nového zařazení, konkrétní mobilní
průchod a poté poštovní scénář v Downloads. Skutečná noc dohledu čeká na Mílu.

Technický důkaz:24096145 / cc7bb358f72b61b428a8f4fb09fa7c7b,
push/deploy confirmed,3908 PASS/smoke5. cleanup_receipt:done,3 knihy,
11 položek,5 souborů, přesné původní zálohy a0 zbývajících kategorií.
completion_receipt/live_verification v data/private/book_subject_edit_20261114/.
Cizí Vocabulary EN4e5e18a70db086fa6eac083f0f9e2984 ověřené jedním programovým
čekáním:completed,3912 PASS,push+Pages confirmed,HTTP200. Nic se neopakovalo.
Dnešní health potvrzuje0f157594c8dba03b/PID77219; není to důkaz fyzického UI.


## 2026-11-14 20:05 CET — Jemnější skupiny Konspektu místně připravené

Hotovo: Knihy umí podrobnější katalogové i samostatné ruční skupiny pod oborem;
rychlé i úplné přidání, editace bez ISBN, filtr s počty a Podle skupin.

Rozhodnutí: Zůstávají26 hlavní obory, žánry a témata samostatně. Identitou
skupiny je kód; názvy pouze z vybraného MARC072$x nebo doložené mapy MZK.
606 ručních pojmenovaných kódů; nepojmenovaných10 pouze z konkrétního katalogu.
Staré v1 payloady bez groups zůstanou nezměněné; žádná hromadná migrace.

Další krok: Dokončit plnou bránu persistence a jeden místní commit.
Navrhované další kroky: Samostatně schválené p+n/fyzická přejímka, konkrétní
UI na iPhonu a potom poštovní A+C. Podrobnosti mobilního průchodu chybí.

Technický důkaz:394 cílených PASS, izolovaný skutečný browser390/1280,
včetně celého sestaveného Cockpitu a options API;0 produkčních POST/výjimek,
ruční skupina bez ISBN, clear a rychlé přidání ověřené. Plná brána probíhá.
Report reports/book_conspectus_groups_20261114.md, private důkazy ve stejnojmenné
složce data/private/. Zatím bez nového push/nasazení a fyzické iPhone přejímky.


## 2026-11-14 20:20 CET — Skupiny Konspektu místně dokončené

Hotovo: Podrobnější katalogové i ruční skupiny jsou v přidání, editaci,
kartách, závislém filtru a pohledu Podle skupin. Fungují i bez ISBN.
Kanonické předání dokončeného předchozího vydání/čištění je dorovnané.

Rozhodnutí: Žádné nové rozhodnutí; původ a kompatibilita zachované,
žádné nové p+n ani hromadné přepisování soukromých knih.

Další krok: Upřesnit konkrétní obrazovku/průchod iPhone UI; zatím chybí
Mílův popis. Pro nové knihovní skupiny je případné p+n samostatný krok.
Navrhované další kroky: Fyzická telefonní přejímka a po UI poštovní A+C;
před poštou nový čtecí audit, žádná automatická aktivace/send.

Technický důkaz:394 cílených PASS; plná brána3918 PASS/31 SKIP/767,493s.
Následné jednorádkové zpřesnění frontendového seskupení (backend beze změny)
prošlo browser390/1280 a24 frontendovými testy; finální statická brána před
commitem.0 produkčních POST/výjimek. Důkaz reports/book_conspectus_groups_20261114.md
+ privátní final_validation.json. Místní commit následuje; dosud bez nového
push/nasazení a bez fyzické iPhone přejímky. Stará data a Data worktrees zachované.


## 2026-11-14 20:48 CET — Skupiny Konspektu nasazené

Hotovo: Jemnější katalogové i ruční skupiny jsou dostupné v běžícím Cockpitu.
Rozhodnutí: Míla výslovně zadal nasazení knihovny a potom UI poštovního agenta.
Další krok: Fyzická přejímka skupin na iPhonu; vývoj pokračuje UI pošty.
Navrhované další kroky: Po UI poštovní přejímka A+C; původní čištění neopakovat.
Technický důkaz:64e9897a, jediný job3f40788ac09e6a1b24ada757ef6534c1,
Terra,3918 testů PASS/731,1s, push/deploy confirmed, smoke5/5,
chráněné služby shodné. Živý HTTPS přesně odpovídá zdroji,606 skupin přes API,
code_stamp42ad54202295bc7c/PID32060, GitHub zarovnaný. Native účtenka zkontrolovaná;
portálový returned_to_adam se nepotvrzuje. Private release_receipt.json a
release_live_verification.json v book_conspectus_groups_20261114/.
Fyzický iPhone zatím neověřený; žádná migrace knih ani změna pošty.
