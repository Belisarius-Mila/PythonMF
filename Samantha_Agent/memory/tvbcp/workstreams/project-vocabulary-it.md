<!-- SAMANTHA_CURRENT_STATUS_START -->

## 2026-11-30 13:29 CET — Adaptivní obrázky La Frase éclair FR/IT

- Jedna až dvě karty zůstávají velké; tři a více se vejdou do souvislé řady podle dostupné šířky. Přepočet také při změně okna, sólo i duo.
- Safari na skutečných větách: FR2–4/IT2–5 karet v jedné řadě bez přetečení při plné i1050px ploše. FR rozšířená zájmena zachovaná.
- Navazuje na zadané p+n; předchozí FR šířka996f351a je již na Pages, soukromé kopie dosud1ea3890a. Nové plány služeb vyžadují nové konkrétní globální potvrzení.
- Konečný head, programová brána, vydání a aktivace: private eclair_adaptive_images_20261130/completion.json. Nejistou operaci neopakovat.



## 2026-11-30 12:20 CET — Větší obrázky pexesa schválené k p+n

- IT/FR/EN,24 karet6×4; místní1–4 hráči, větší plocha i FR na dálku.
- Safari porovnání a skutečná IT karta PASS. Míla schválil implementaci a p+n.
- Konečný stav Pages a obou soukromých kopii výhradně podle private
  pexeso_large_images_20261130/completion.json; nejisté vydání neopakovat.


## 2026-11-30 11:05 CET — La Frase éclair IT nasazená a aktivní

Hotovo: Vocabulary IT lze znovu otevřít z Cockpitu a spustit La Frase éclair
pro jednoho nebo dva vzdálené hráče. Běží vlastní soukromá služba se151 původními
větami/31 slovesy a hotovým českým i italským audiem. Osobní výběry slovníku
zůstávají na původní veřejné adrese; hra používá vlastní místnosti a session.

Rozhodnutí: Míla po předložení konkrétního plánu potvrdil přesnou globální větu.
Registrovaná aktivace jednou dokončila vlastní com.samantha.vocabulary-it
na HTTPS8444→loopback8794. Dosavadní FR, Cockpit i Camino routy a data jsou
zachované. Historická p+n ani aktivace se neopakují; jejich přesné výsledky
jsou v původních účtenkách.

Další krok: Fyzická přejímka Mac/iPhone se skutečným poslechem. Otevřít
Vocabulary IT znovu z Cockpitu při připojeném Tailscale, potom La Frase éclair.
Navrhované další kroky: Podklad LEDA1–2 zůstává odložený.

Technický důkaz: Aktivní zmrazený export44272ba8, plán888f52b77fb2…,
6493 souborů. Pages job4d450a84… a opravený Cockpit jobb62f2283… jsou completed,
push/deployment confirmed; programová integrační brána1448 PASS.
Živé TLS ověření: celé sólo10 kol20/20 a odveta, duo2:2 a druhé kolo10s,
čekání na oba české ACK před2s přípravou, skryté odpovědi soupeře,6 přesných
klientských souborů, privátní/FR cesty404 a skutečný odkaz z Cockpitu.
Česká i italská MP3 mají správný SHA, Range206 a úspěšné dekódování.
Jeden timeout HTTP/2 sync byl vyřešen čtením téže uložené partie; odpovědi ani
aktivace se neopakovaly. Dokončující síťová kontrola použila HTTP/1.1 se
standardním ověřením TLS. Automatika není fyzická ani akustická přejímka.
Autorita: private vocabulary_it_eclair_release_20261130/completion.json,
activation-result.json a live-acceptance.json. Nový TVBCP nevznikl.

<!-- SAMANTHA_CURRENT_STATUS_END -->

# TVBCP: Vocabulary IT

Pracovni proud: `project-vocabulary-it`
Typ: `Project`
Rezim: `active`

## Cil a hranice

Tento git-safe TVBCP zachycuje pouze potvrzena rozhodnuti, dulezite milniky,
testy, rizika a dalsi kroky pracovniho proudu. Neni kopii chatu a nesmi
obsahovat hesla, tokeny, API klice ani soukromy obsah.

Nove chronologicke zaznamy uprednostni lidsky stav v poradi Hotovo,
Rozhodnuti, Dalsi krok a Navrhovane dalsi kroky. Technicky dukaz je az
posledni kratka sekce. Starsi zaznamy se zpetne neprepisuji.

## Chronologicke zaznamy

Prvni zaznam prida potvrzeny checkpoint nize.

### 2026-08-04 19:15 CEST – AppIT nabízí vzájemně výlučné volby posledních 20 nebo 50 slovíček a návrat k celému výběru

Hotovo:
- AppIT nabízí vzájemně výlučné volby posledních 20 nebo 50 slovíček a návrat k celému výběru

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Poslední ověřené nasazení patří jinému commitu než main před tímto checkpointem.

Rozhodnutí:
- V tomto kroku nebylo přijato nové kanonické rozhodnutí.

Další krok:
- V Pythonistě krátce ověřit tlačítka 20, 50 a jejich vypnutí

Navrhované další kroky:
- Nebyly zachyceny další návrhy nad rámec bezprostředního kroku.

Technický důkaz:
- rychlá Cockpit brána syntaxe a whitespace: 8.2 s, výsledek OK; cílené testy potvrdila dokončovací účtenka vývojového tahu.
- Pracovní proud: `project-vocabulary-it`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_other_main`, runtime=`connected`.

### 2026-08-07 14:07 CEST – Funkční stav IT aplikace je potvrzený a proud je pozastavený

Hotovo:
- Míla potvrdil funkční Last 20/50 v AppIT.
- Lokální VocabularyIT se po opravě Tk runtime spouští z Cockpitu správně.

Rozhodnutí:
- Původní pokyn k ručnímu testu je splněný; proud je nyní pozastavený.

Další krok:
- Až vznikne nový požadavek, zachovat stejný kontrakt Last 20/50/HT jako ve FR aplikacích a zopakovat společný audit dat.

Navrhované další kroky:
- Bez nového věcného požadavku nic dalšího neměnit.

Technický důkaz:
- Filtry: commit `b2355b7`.
- Oprava lokálního spuštění: commit `ae67bea`.
- Následné potvrzení Míly v reálném používání.

### 2026-09-13 10:12 CEST – Slovíčka a ilustrace z NewWords.txt

Hotovo:
- Doplněno 8 IT položek z NewWords.txt; celkem 471 slovíček.
- Již existující hesla bez duplicit; usi má i infinitiv usare,
  vinti příklad ve správném množném čísle, quelle ukazovací význam.
- Dříve potvrzené Last 20/50/HT a lokální Tk spuštění zůstávají beze změny.
- Společný audit: FR Míla 234 / FR Jana 413 / IT Míla 471 řádků,
  žádné chybějící obrázky v desktopových ani Pythonista resolverech.
- Doplněno také devět starších Janiných českých vazeb chybějících v Pythonistě.
- Osm nových ilustrací WebP do 250 kB; kanonické české abecední mapování
  1 082 položek (+27) je bajtově shodné s Janinou sdílenou kopií.
- Šest testů kanonického mappingu i rychlá statická brána prošly; původní řádky Míly včetně L/HT
  zachované. Všechny nové položky mají Sentence/SentenceT a L=ne, HT=ne.


Rozhodnutí:
- Realizován výslovný pokyn Míly od A do Z včetně generování, přiřazení
  a c+p. Kontrola ilustrací delegovaná Adamovi; galerie se nevyžaduje.

Další krok:
- Načíst nová data v používaných aplikacích; vzdálený přenos a iPhone retest
  se tímto místním ověřením nepotvrzují.

Navrhované další kroky:
- Další dávku opět ověřit napříč třemi slovníky.

Technický důkaz:
- Původní CSV hodnoty a mapovací vazby zachované, soukromé zálohy ověřené.
- Skutečné desktopové/Pythonista resolvery, dekódování Pillow, SHA-256 obou
  obrazových kopií, shoda mappingů a úplnost Janiných vět prošly.
- Report `reports/vocabulary_fr_it_refresh_2026_09_13.md`; soukromé důkazy
  `vocabulary_refresh_20260913/audit_result.json` a `apply_manifest.json`.
- Riziko: stav na vzdáleném iPhonu/Macu závisí na následném přenosu dat.


### 2026-11-15 20:54 CET — Schválený webový port: bod1, identity a zmrazené vstupy

Hotovo: Na konec původní analýzy v Downloads je připsaný podrobný osmibodový
plán, původní text včetně Mílových SOUHLAS zachovaný. Místně založený katalog
všech471 původních významů s trvalými vit-0001–0471 a návrhy18 témat, slovních
druhů, typu učiva a tří vlastních stupňů obtížnosti. Všech471 zůstává aktivních.
Soukromý uzavřený snímek777 vstupních souborů včetně761 plně dekódovaných obrazů,
celkem121703729 bajtů; kanonické i zmrazené vstupy prošly přesnou kontrolou.
Připravená konkrétní prioritní fronta112 karet, nikoli112 prokázaných chyb.

Rozhodnutí: Míla schválil analýzu, doplnění plánu a zahájení prvního bodu.
Prázdné IT profily A–D, hotový poslech slov i vět, časování samostatně později.
ID byla přidělená jednou; další čtení používá přesnou NFC IT/CZ dvojici a
výslovné aliasy, nikoli Order. Zachované odlišné významy a konkrétní tvary.
Nová metadata jsou proposals/needs-review, žádné tvrzení o ověřeném CEFR.

Další krok: Bod2 — redakční revize významů a přesné obrazové vazby podle
vět, začít16 rozpory resolverů a piacere/perché/stare, potom tvary a rody.

Navrhované další kroky: Bezpečný export s miniaturami; vlastní IT galerie
a profily; samostatně odsouhlasený zvukový vzorek a knihovna; přejímka/p+n
podle celého plánu. Žádný modelový pomocník ani zvuková výroba nyní neběží.

Technický důkaz:30 cílených testů včetně nových identit a validační domény PASS.
Reverzní pořadí i jiné Order zachovají471 UID; neznámá/dvojitá identita selže,
diakritika a case se neslévají. CSV, rody, L/HT, mapping, obrázky a EN předloha
zůstaly bajtově zachované. Navržených460 Slovíček a11 Interakcí; žádný idiom
a žádné rozdělení/skrytí nyní. Obrázkové vazby všech471 pending-review.
Soukromé důkazy vocabulary_it_foundation_20261115, finální programová brána
v gate.json/gate.log. Worktree má745 obrazů; chybějících16 je bezpečně v úplném
snímku. Vlastní lokální brána se porovnává proti společnému77b5f652, protože
origin mezitím pokročil Willovými bcc548fe/0f059c3e; žádný merge/rebase/push
ani zásah do souběžného main. Nová webová aplikace ani IT audio dosud nejsou
implementované/nasazené. Původní CSV a původní desktop/Pythonista fungují dál.


### 2026-11-15 21:29 CET — Bod2: obrazová revize a návrh významových karet

Hotovo: Prohlédnuto všech471 karet v obrazovém přehledu a cíleně porovnány
sporné ilustrace včetně16 rozdílů resolverů.458 karet má přesnou cestu/case
k383 zdrojovým souborům s SHA;10 konkrétních ilustrací potřebuje náhradu,
u storia/gli/niente předchází významové rozhodnutí. U abstraktních slov je
obraz kontext nebo pomůcka, nikoli záruka jednoznačné odpovědi ve hře.
Do Downloads uložen čitelný návrh24 významových úprav, věty a další významy.
Webový katalog opravuje francouzskou větu u éclair a chybný jmenovat se
u chiamare; původní CSV i alias a vit-0211 zůstávají zachované.

Rozhodnutí: Žádné nové obsahové rozhodnutí od Míly dosud nepřišlo. Návrh
hlavního významu a dalších samostatných karet je výslovně nepoužitý, nepřiděluje
nové UID. Žádné skrytí/smazání ani rozdělení původních471 karet neproběhlo.
Bod2 není uzavřená jazyková korektura všech vět a metadat.

Další krok: Rozhodnout konkrétní významový návrh v Vocabulary_IT_revize_vyznamu_a_obrazku_2026-11-15.txt
(Downloads); poté doplnit10 obrazů a tři významově závislé vazby.

Navrhované další kroky: Export a miniatury; samostatná IT galerie/profily;
odsouhlasený vzorek audio a následné knihovny; přejímka a samostatné p+n.

Technický důkaz: Čtecí audit777/777 původních souborů a471/471 identit PASS,
458 vazeb/383 souborů přesné, complete=false pro13 nehotových karet.
Testy ověřují změněný hash/case, chybějící/vnější cestu, nepřesný manifest,
odmítnutí neúplné obrazové sady a zastaralé opravy zdrojové věty.
Finální doménová brána a otisky zdrojů jsou private/vocabulary_it_review_20261115.
Úplný snímek z bodu1 zůstává neměnný; původní zdroje ani EN se nepřepisují.
Bez nového audio/obrazového generování, push nebo nasazení. Lokální ověření
proti společnému77b5f652; souběžný main a Willova aktivace Human–Adam nedotčené.


### 2026-11-15 21:51 CET — Schválené významy, nové ilustrace a bezpečný export

Hotovo: Schválených24 hlavních významů je zapracovaných a26 dalších významů
má vlastní kartu/větu, vit-0472–0497. Web497 aktivních karet, starý slovník
zůstává471 řádků. Zachované původní identifikační aliasy; gli jako člen a
niente jako nic nepřevzaly cizí reakci/zájmeno. Běžná slovesná spojení jako
avere ragione zůstávají Slovíčky, Forza/Pronto/Congratulazioni jsou Interakce.
Existující487 vazeb/397 souborů přesně připnutých; další10 obrazů hotových
jako pracovní kandidáti ve PictNew/generated/20261115_it_web_review.
Samostatný HTML přehled10 obrázků je i v Downloads, vložené obrázky fungují
bez závislosti na jiném místním adresáři. Nový exportér vytváří JSON v2,
obrázky do900px a miniatury do240px. Skutečný náhled497 karet/814 assetů.

Rozhodnutí: Míla „Se vším souhlasím, pokračuj…“ schválil významové návrhy
a pokračování. Nové významy se přidávají jen do webového katalogu, původní
CSV se nemigruje. Nové ilustrace byly technicky i obrazově zkontrolované
Adamem; přejímku Mílou tím nenahrazujeme. Kandidátní sada se nedostává do
sdíleného Pict ani mappingu. Původní obrazové knihovny a staré IT/EN výstupy
zůstávají zachované. Datum přidání mají jen26 skutečně nových webových karet.
Obtížnost je vlastní návrh, nikoli CEFR; zbývající stará metadata nejsou plně revidovaná.

Další krok: Míla vizuálně přijme připravenou desetici v
Vocabulary_IT_kontrola_10_obrazku_2026-11-15.html (Downloads); potom dokončit
obrazové vazby a vlastní IT galerii (bod4). Kopírování do sdíleného Pict má
podle vocabulary_image_generation_workflow.md předcházet vizuální schválení.

Navrhované další kroky: Vlastní IT galerie s návratem na kartu a filtry;
oddělené profily A–D; samostatně schválený zvukový vzorek/slova/věty;
italská hra a pozdější samostatně autorizované vydání.

Technický důkaz: Cílené katalogové/exportní/doménové testy ověřují zachování
471 UID/CSV/rodů/L/HT,26 webových významů, odmítnutí změněných dat/case/hash,
změny během konverze, zákaz kandidáta ve finálním režimu, bezpečné cesty,
neměnné assety a přepnutí JSON až nakonec včetně simulace přerušení.
Celý náhled a technická přejímka souborů jsou private/vocabulary_it_export_20261115;
finální programová brána v gate.json/gate.log. Plná sada nezadaná.
Soukromý původní snímek777 vstupů je beze změny. Vestavěný image_gen,10/10,
max103360 bajtů/kandidát; prompty a SHA jsou v generation_report.json.
Není hotová nová galerie, profily, audio ani vydání. Lokální brána proti
společnému77b5f652, žádná automatická integrace souběžného main.


### 2026-11-15 22:20 CET — Přijaté ilustrace, IT galerie a vlastní výběry

Hotovo: Míla přijal desetici „Přijímám, bezchybné…“. Nové obrazy se zkopírovaly
bez přepsání existujících pod10 novými názvy do Pict; mapping beze změny.
Všech497 aktivních karet má hotový obraz,407 unikátních zdrojů. Původní
uzavřený snímek777 souborů zůstal nezměněný, nová úplná pracovní projekce
má navíc právě10 přijatých obrazů. Export v2 je nyní finální datový režim,
imageReviewComplete=true; nejde o potvrzení hotového zvuku nebo publikace.

Místně vznikla samostatná docs/vocabulary-it/ podle osvědčeného EN rozhraní:
Téma jako základ,18 okruhů, dvě dlaždice na mobilu/až osm na šířku, IT/CZ
popisky, hledání a další filtry. Posledních N jde přes celý slovník a pak
se protíná s osobním a tematickým výběrem. Větší karta Slovíčko/Věta v obou
směrech a rod u podstatných jmen, Další podle galerie, náhodně výslovně,
historie/reload a návrat na právě procvičovanou dlaždici.

Převzatý osobní modul je oddělený pro IT: prázdné A–D, vlastní výběr a obtížná
slova, PIN, jazykově označená záloha bez PINů. Import mění jen odemčeného
uživatele a jeho zdejší PIN i ostatní profily zachovává. EN zálohy/ven UID
jsou odmítnuté, EN localStorage nedotčený. Žádná migrace původních L/HT.
Zvuk má vlastní IT UID/textové smlouvy a adresáře; současné manifesty
obsahují status=not-generated a nula nahrávek. UI to přiznává, nevytváří hlas
prohlížečem a nespouští cizojazyčný fallback. Obrázková hra zatím není zapnutá.

Rozhodnutí: Mílovo přijetí pokrývá10 konkrétních ilustrací. Vývoj pokračuje
podle již schváleného plánu, bod4 a navazující5 jsou místně implementované.
Původní EN soubory a starý IT web se nemění. Žádné povolení k p+n nevzniklo.
Novou hlasovou knihovnu budeme vyrábět až po konkrétním schválení zvukové etapy.

Další krok: Fyzicky projít galerii na Macu a úzkém displeji podle krátkého
TXT v Downloads. CUA skončilo chybou browser access host is unavailable;
automatické DOM testy a HTTP200 tuto vizuální přejímku nenahrazují.

Navrhované další kroky: Malý IT vzorek hlasu/slov i vět; celé vlastní audio
IT/CZ; italská obrázková hra; samostatná registrace publikačního cíle a p+n.

Technický důkaz:15 scénářů skutečného JS galerie a profilů PASS (node DOM
harness):497 karet, filtry/N, věty/směry/rod, Další/návrat, historie/reload,
chybějící zvuk, česká1s nápověda s testovým zvukem, blokované úložiště,
PIN/CAS, oddělení EN a skutečný import jen jednoho profilu. Čtecí audit
777 původních +10 nových připnutých,497 UID a obrazových vazeb PASS.
814 webových souborů ověřených podle case/SHA/dekódování/rozměrů; celá sada
miniatur4968584 B, plné obrazy34034462 B. Prohlížeč načítá miniatury lazy,
plný obraz až po otevření karty. HTTP stránka, moduly/data a zkoušený obraz200.
Finální programová brána a shoda zdrojů jsou private/vocabulary_it_gallery_20261115.
Lokální ověření proti společnému77b5f652, žádný merge/rebase/push souběžného main.
Fyzický Safari/iPhone/Android proklik a poslech nejsou tímto milníkem přijaté.


### 2026-11-15 23:08 CET — Italský hlas a úplná knihovna slov i vět

Hotovo: Všech497 aktivních karet má hotové nahrávky slovíčka i příkladové
věty v italštině a češtině.1988 vazeb používá1907 unikátních MP3 (26920656 B).
Italský hlas Elsa, český Vlasta, rychlost-10 %. Poslech v galerii přehraje
italské slovo a krátce ukáže češtinu; větší karta přehrává slovo nebo celou
větu v právě zvoleném směru. Hotová knihovna přežije nový export dat.

Rozhodnutí: Míla schválil pokračování „italský hlas a zvuková knihovna…“
a potvrdil, že nemá jinou hlasovou preferenci. Použit stávající registrovaný
Edge generátor; žádné nové placené Azure volání. Původní EN ani CSV/mapping
se nemění. Souhlas s vývojem není p+n.

Další krok: Italská obrázková hra podle bodu7 schváleného plánu.

Navrhované další kroky: Přesná revize italských obrazových kolizí pro hru;
telefonní poslech/přejímka; samostatně registrovaný publikační cíl a vydání.

Technický důkaz:1907/1907 souborů má přesnou SHA, kladnou délku, MP3 codec,
plné dekódování a netichý signál. 1801 nových nahrávek, 106 přesně
shodných českých převzatých z EN do vlastní IT knihovny. Manifesty mají
status=complete,497 UID každý, přesné zdrojové texty a oddělené word/sentence
cesty.10 audio testů bez online syntézy a16 JS scénářů v doménové bráně:
nejistá žádost blokuje opakování, souběh drží zámek, před každým novým
voláním se kontrolují zdroje a veřejný index vzniká až po úplné kontrole.
Fyzický Safari na Macu: galerie,2/4/6 sloupců při100 %,8 při zmenšení,
věta/odhalení/Další/návrat, posledních20 a reload; reálné MP3 přehrávání
slova IT a věty IT/CZ s modrou ikonou přehrávání Safari, CZ nápověda a návrat
italského popisku. Veškeré audio nebylo ručně poslechnuto; jazyková korektura
všech vět/metadat a skutečný iPhone/Android zůstávají otevřené.
Původní browser bridge je nedostupný, nativní Safari CUA funguje. Vlastní QA
okno a lokální server po testu uzavřené. Fyzický profil/PIN se neměnil.
Finální programová brána a shoda zdrojů: private/vocabulary_it_audio_20261115.
Lokální checkpoint proti společnému77b5f652; žádný push, nasazení ani zásah
do divergentního main/Willovy práce.


## 2026-11-16 00:31 CET — Schválená integrace a vydání Datovy Vocabulary IT

Hotovo: Připraven společný balíček HA-09 a šesti hotových Datových commitů
bbda9145,52ee1517,aebde8bf,22835377,a431fdea,cac18b4d. Obsah IT:497 karet,
přijaté ilustrace, galerie/profily a1988 zvukových vazeb/1907 MP3. Obrázková
hra není součástí této dávky. EN commit pouze doplňuje již ověřený doklad.
Registrace váže project-vocabulary-it na společný Pages publisher a přesnou
cestu vocabulary-it/ v katalogu, vykonavateli i allowlistu HTTP smoke.
Rozhodnutí: Míla výslovně zadal p+n Datových commitů. Zveřejní se připravená
galerie se zvukem; nejdřív společný Cockpit (HA-09/registrace), potom Pages
Vocabulary IT na totožném headu. Data worktree se nepřepisuje ani nesynchronizuje.
Konflikt ACTIVE_PROJECTS obsahoval jen starý IT souhrn; převzat aktuální
Datův stav, ostatní novější main a HA-09 zachované. Žádná plná brána.
Další krok: Programové cílené ověření celého balíčku, integrační commit,
zarovnání čistých profilů a registrované submit_release(wait=True) obou cílů.
Navrhované další kroky: Telefonní poslech/proklik; jazyková korektura;
obrázková hra podle Datova plánu. Tailscale App Store stále jen1.104.6.
Technický důkaz:97 smluvních testů katalogu/předání/Pages PASS; původní
Datovy obsahové, audio a Safari důkazy zachované. Nové testy ověřují přesný
IT cíl a URL, bez záměny s EN nebo nasazením do Cockpitu. Zdroj je zmrazený
na cac18b4d; pozdější Data změny se do balíčku nepřibírají.
Finální důkaz: data/private/data_it_release_20261116/completion.json,
konkrétní cockpit_release.json, it_release.json a public_verification.json.
Rizika: Přejímka všech vět a skutečný telefon zůstávají otevřené. Tento
přípravný zápis sám nepotvrzuje push, nasazení ani úspěšnou fyzickou přejímku.


### 2026-11-16 08:33 CET — Webové Vocabulary IT v katalogu Cockpitu

Hotovo: Položka Vocabulary IT je v místním zdroji katalogu Webové aplikace
přepojená na https://belisarius-mila.github.io/PythonMF/vocabulary-it/.
Název Vocabulary IT, popis kartiček/vět/IT-CZ audia/profilů; původní ID
vocabulary-it-trainer zachované pro existující zkratky. Použije se standardní
nativní odkaz do nové karty; starý desktopový program zůstává dostupný vlastní cestou.

Rozhodnutí: Míla požádal o nahrazení současné desktopové položky novou webovou.
Samostatné p+n této katalogové opravy dosud nezadal.

Další krok: Po samostatném souhlasu vydat tuto katalogovou změnu do Cockpitu.
Navrhované další kroky: Pak pokračovat obrázkovou hrou a telefonní přejímkou.

Technický důkaz: Živý katalog před změnou HTTP200 stále vrací desktopovou
položku. Publikovaný index nové aplikace HTTP200 a bajtově přesně odpovídá
aktuálnímu zdroji. Dřívější vydání a53c1757 dokončené: Cockpit35ac23c2…
a Pages2a7ef1bc…, existující účtenka data_it_release_20261116/completion.json.
Neopakovat předchozí vydání. Aktualizovaný katalogový test zachovává FR
jako desktop; frontend již používá nativní odkazy target=_blank/rel=noopener.
Finální programová brána a shoda zdrojů: private/vocabulary_it_cockpit_20261116.
Nová katalogová změna je pouze místní, běžící Cockpit se v tomto kroku nerestartuje.


### 2026-11-16 11:09 CET — Slovo a obrázek: zápis, zvuk a čtyři možnosti

Hotovo: Místně vznikl samostatný dospělý režim Slovo a obrázek. Převzal
všechny právě nastavené filtry Přehledu včetně A–D/obtížných, více témat,
hledání, slovního druhu, obtížnosti a posledních N. Čtyři velké bezejmenné
obrázky2×2; dole postupné úseky la · var · si, plynulé spojení lavarsi a
existující italská MP3. Odpovědi se zpřístupní po poslechu. Chybná volba
zešedne, přeškrtne se a vyřadí; zbývající pokusy zůstávají. Po správné volbě
jedna velká karta, přesný italský zápis, český význam a znovu italský hlas.
Karta zůstává do Další. Jednou chybované heslo má ještě jedno opakování na
konci kola; souhrn nabízí nové kolo z chyb. Profily ani obtížné příznaky
se automaticky nepřepisují. Další vlastní psaní zpaměti je pozdější etapa.

497 explicitních jazykových záznamů zachovává přesně původní IT/CZ zápis,
interpunkci/case/diakritiku;495 redakčně rozdělených, éclair/brioche zatím
výslovně celé. Zdroje Crusca/Treccani a poznámky u sporných slov v katalogu.
Každý význam umí ve společném výběru vytvořit čtveřici, posledních20 také20/20.
Stejné heslo/obraz, shodný český význam, related a ručně vymezené obrazové
kolize se nekladou proti sobě; barvy soutěží s barvami. Příliš úzký filtr
vysvětlí chybějící čtveřici, nepůjčuje si možnosti zvenku. V okruhu Barvy
jsou samostatně vhodné4 ze6; zbývající2 jsou dostupné v širším výběru.

Rozhodnutí: Míla schválil celý návrh a vývoj první verze. Slabiky se v této
verzi zobrazují, při spojení se čte celé slovo současným hlasem Elsa.
Žádná nová syntéza, změna původních CSV/obrazů/EN ani povolení nového p+n.
Předchozí oprava odkazu Cockpitu je již vydaná2f6c783a, jobae50fd8846bee6e2839b23b1d756a0e1,
774 testů převzatých, smoke5/5; tuto starší publikaci neopakovat.

Další krok: Fyzický proklik nového režimu a poslech podle TXT v Downloads;
potom samostatně schválené Pages p+n tohoto nového herního kroku.

Navrhované další kroky: Doladit obrazové kolize podle používání; později
navazující psaní slova zpaměti; pokračovat jazykovou revizí metadat/vět.

Technický důkaz:29 JS scénářů skutečné galerie/profilů/procvičování PASS;
6 Python testů dat/assetů včetně JS wrapperu PASS. Všech497 UID má přesné
pieces.join('')==it; homografy konzistentní, nesprávné texty/cesty/slabiky
odmítnuté. HTTP17/17 zdrojů a ukázkových obrázků/MP3 přesných. Zkoušené
chyby zvuku/obrázku,15s obrazový a20s zvukový timeout, přímý replay po blokovaném autoplay,
pozdní callbacky, opakované kliky, klávesy1–4, reduced motion, návrat,
historie a bfcache. Výběry A–D/původní poslední karta se nemění.
Fyzická vizuální/přehrávací přejímka tohoto nového režimu není doložená:
CUA Safari i Finder vracejí cgWindowNotFound, browser access host unavailable.
Nepovažovat DOM/HTTP za skutečný render nebo iPhone/Android přejímku.
Finální brána, otisk zdrojů a lokální checkpoint: private/vocabulary_it_spelling_20261116.


### 2026-11-16 12:55 CET — Volitelné psaní zpaměti po velké kartě

Hotovo: V režimu Slovo a obrázek přibyl přepínač Psaní. Po dokončení
italského přehrání velké karty se zápis skryje a objeví se velké zvýrazněné
pole. Správný celý zápis se automaticky potvrdí zeleně600ms, pole zmizí
a vrátí se karta s tlačítkem Další. Nápověda ukáže slovo500ms bez ztráty
rozepsaného textu; opakované stisknutí čas obnoví. Skrytý zápis nezůstává
v alternativním textu obrázku. Samostatná živá zpráva s italským lang
zpřístupní nápovědu i čtečce obrazovky.

Rozhodnutí: Výslovně schválené doplnění tlačítka a nápovědy v této hře.
Výchozí Psaní je vypnuté. Během návštěvy zachová volbu mezi koly, po reloadu
začne vypnuté. Zkouší se celý italský zápis z karty včetně interpunkce;
přízvuky a dvojité souhlásky se vyžadují, velikost písmen, krajní/opakované
mezery a běžné telefonní apostrofy se tolerují. Chybné Enter vysvětlí
neshodu, samotné rozepsání se netrestá. Žádný nový trvalý profil/draft,
žádné automatické označení obtížných; původní opakování obrázkových chyb
zachované. Souhrn přidá počet správných zápisů a použití nápovědy.

Další krok: Po samostatném p+n zveřejnit nové Psaní a převzít je na telefonu.
Navrhované další kroky: Jazyková revize metadat/vět a přejímka VoiceOver.

Technický důkaz:38 JS scénářů PASS, včetně NFC/diakritiky/IME,500ms hintu,
600ms potvrzení, replay bez ztráty draftu, přepnutí během psaní, chybového
zvuku/timeoutu, návratu/bfcache a nepřepisování A–D. Ve skutečném Safari
ověřená částečná odpověď ma, nápověda mai, dokončení mai, uzavření pole,
fokus na Další a přechod na paese. Vlastní testovací okno zavřené, původní
rozehrané produkční okno zachované. Fyzický telefon ani skutečný VoiceOver
se tím nepotvrzují. Brána/otisk/checkpoint: private/vocabulary_it_writing_20261116.
Předchozí hra již nasazená a uživatelem přijatá. Čtecí audit všech jejích1282
assetů (814 obrazů/miniatur a468 IT word MP3) na veřejné adrese prošel HTTP200,
SHA i úplným dekódováním bez závady; přesná příčina jedné minulé chyby neznámá.
Toto nové psaní je jen místní, bez nového p+n a bez zásahu do Willova main.


### 2026-11-16 13:07 CET — Schválené p+n volitelného Psaní

Hotovo: Připravený commit bcebfa12 začleněný do aktuálního main bez konfliktu;
nové Psaní má38 scénářů a skutečný Safari proklik.
Rozhodnutí: Míla výslovně zadal „OK p+n prosím“. Vydává se Vocabulary IT
na registrovaný Pages cíl vocabulary-it/, bez dalšího vývoje nebo nového
nasazení Cockpitu. Předchozí vydání se neopakuje.
Další krok: Převzít přesnou konečnou účtenku tohoto vydání; autoritativní
výsledek a veřejná shoda jsou v private/vocabulary_it_writing_release_20261116/
completion.json a release.json. Historická tvrzení „místně/nepublikováno“
v předchozím záznamu popisují stav před tímto souhlasem.
Navrhované další kroky: Telefonní a VoiceOver přejímka.
Technický důkaz: Registrované submit_release(wait=True), přesné zmrazení
headu/cíle/modelu a programová doménová brána. Stav requested/nejistý se
nesmí pokládat za úspěch; nic automaticky neopakovat.


### 2026-11-16 14:10 CET — Oprava souběhu zvuku, karty a psaní

Hotovo: Velká karta se nyní dočte před povolením Další i replay, s krátkým
250ms odstupem od skutečného konce nahrávky. Psaní začne až potom. Po správném
textu zůstane600ms zelené potvrzení, pole se zavře a karta slovo znovu přečte;
až po tomto čtení lze pokračovat. Přepínání Psaní čekání neobejde a vypnutí
během zeleného potvrzení už nezruší závěrečné čtení. Každý poslech v této hře
použije nový Audio element od začátku; URL se přednačítá při přípravě otázky.

Rozhodnutí: Opravuje se Mílou nahlášená funkční závada zveřejněného Psaní.
Původní f07dce0a je nasazený, ale přijetí jeho zvuku neplatí. Na původním kódu
reprodukce prokázaly předčasné Další a chybějící závěrečný poslech. Třetí
scénář modeluje opožděné přetočení z konce; konkrétní příčinu každého dřívějšího
useknutí na fyzickém zařízení nelze vydávat za prokázanou. Profily A–D,
nápověda500ms, obrázky, slovníková data a nahrávky se nemění. Nové p+n nezadané.

Další krok: Samostatně schválené p+n této opravy a poslechový retest na zařízení.
Navrhované další kroky: Telefon/VoiceOver přejímka a jazyková revize.

Technický důkaz:45 JS PASS (38 původních se změněnými očekáváními blokování +7
nových regresí). Reprodukce před opravou38 PASS/3 FAIL; nyní opravené všechny3.
Testy pokrývají rychlé kliky, dlouhé audio, asynchronní rewind, přepínače během
pending/250ms/green, chyby a20s timeout finálního čtení, opakování bez draft
ztráty a odchod/pozdní callbacky. Skutečné Safari: dvě navazující hesla,
blokovaný replay během poslechu, ruční replay s rozepsaným congratula, dopsání
congratulazione a Di niente., obnovení karty, úspěšný konec finálního audia
a fokus na Další. Původní produkční okno mano17/497 zachované. Toto potvrzuje
stavový tok, nikoli akustický záznam ani iPhone/Android. Finální programová
brána, otisk a lokální checkpoint: private/vocabulary_it_timing_20261116.


### 2026-11-16 14:25 CET — Schválené p+n opravy zvukových přechodů

Hotovo: Připravený commit816d559a začleněný do čistého main;45 herních
scénářů a113 doménových kontrol prošlo, vlastní Safari tok dvou hesel dokončený.
Rozhodnutí: Míla výslovně zadal „ok p+n please“ pro tuto opravu. Cíl je
registrované Pages vocabulary-it/, bez dalšího vývoje či nového restartu Cockpitu.
Další krok: Převzít přesnou konečnou účtenku a skutečný poslechový retest.
Aktuální výsledek tohoto vydání a veřejná shoda jsou v private/
vocabulary_it_timing_release_20261116/release.json a completion.json.
Předchozí zmínky o místním/nepublikovaném stavu patří době před tímto souhlasem.
Navrhované další kroky: Poslechnout několik krátkých i dlouhých hesel bez Psaní
i s Psaním; ověřit začátek a konec, potom telefon/VoiceOver.
Technický důkaz: Jediné registrované submit_release(wait=True), zmrazený
head/cíl/model, programová doménová brána a přesné veřejné soubory. Účtenka
requested/uncertain není potvrzené vydání a nezadává se nový pokus.


### 2026-11-16 17:13 CET — LEDA: připravená dávka599 karet, zvuky zatím neúplné

Hotovo:
- Dostupný přepis lekcí3–8 porovnaný s497 kartami.599 nových významů v18 tématech, vlastní věty, rody/slovní druhy, slabiky, pevné obrazy a úplné pokrytí708 zdrojových řádků.
- Připravená kontrolní galerie a TXT v Downloads. Aktivní aplikace se zatím nemění; původní osobní výběry a zvuky zůstávají zachované.
- Předchozí hlášený zvukový problém Míla uzavřel potvrzením sluchátek; vydání816d559a má dokončenou účtenku.

Rozhodnutí:
- Míla zadal úplné místní doplnění včetně médií. Použije se dostupný podklad bez domýšlení chybějících lekcí1–2; p+n je samostatné.
- Po HTTP429 se neúspěšný požadavek neopakuje automaticky. Otázka na řízené opakování čeká na odpověď.

Další krok:
Po Mílově odpovědi dokončit audio podle stejné privátní účtenky a zachovaných otisků.

Navrhované další kroky:
- Zařadit uzavřený balíček, přenést practiceChanges a ověřit skutečné zvuky/počty.
- Případně dohledat podklad1–2; potom nové p+n jen na výslovný pokyn.

Technický důkaz:
- Přesná soukromá projekce1096 karet:659 obrazových pinů,657 odlišných zdrojů a1314 exportovaných obrazů/náhledů. Původní katalog/spelling/CSV/mapping zachované.
- Náhled:43 původních scénářů PASS; zbývající2 upravené varianty PASS samostatně (čestně neúplná reálná knihovna a A/hard/latest20 s novými UID). Nejde o akustickou přejímku nových MP3.
- Nových5 smluvních kontrol v test_vocabularyit_catalog.py; finální programová brána a otisky podle soukromé gate účtenky v leda adresáři. Zatím žádné publikování.

- Cílená programová brána připraveného balíčku:131 kontrol PASS (validation-v3), včetně5 nových kontrol katalogu. Finální zdrojové otisky a účtenka jsou v private/vocabulary_it_leda_20261116; nejde o dokončení zvuků ani zveřejnění.


### 2026-11-16 18:50 CET — Potvrzené zachování dat a přechod na Azure

Hotovo:
-145/145 souborů přípravného checkpointu a1911/1911 tehdy hotových MP3 přesně ověřeno. Pomalý Edge pokus: jeden požadavek,429 i bez souběhu, žádný nový soubor; starý ledger archivovaný.
- Azure technická zkouška IT Bianca/CZ Blanka:2 skutečné MP3,74 SSML znaků, dekódování a afplay úspěšné. Zahájený jediný sériový běh; průběžné počty patří účtence, ne tomuto textu.

Rozhodnutí:
- Míla výslovně schválil Azure Elsa/Vlasta a limit2 USD bez daně na celé doplnění, po návrhu dvou ukázek. Hotové soubory zůstávají, nejisté placené odpovědi se neopakují automaticky.

Další krok:
Dočkat původní běh podle azure_generation_receipt.json a dokončit místní zařazení. Nespouštět druhou kopii procesu.

Navrhované další kroky:
- Po kompletním audiu zařadit všech599 karet, aktualizovat praxi a testy, finální brána/checkpoint.
- Podklad lekcí1–2 a samostatné p+n zůstávají oddělené kroky.

Technický důkaz:
-9 předběžných offline testů Azure/změny poskytovatele PASS. Povolená Elsa přidaná do registrovaného Azure writeru; změna označení mixed provider zachovává všechny staré asset cesty i joby.
- Veškeré klíče jen z existující místní konfigurace přes registrovaný transport, žádná změna účtu, tarifu či nasazení. Pevný globální rozpočet a soukromé rezervace před každým POST.


### 2026-11-16 20:40 CET — Dokončené doplnění LEDA do webové italštiny

Hotovo:
-599 nových karet je místně v aplikaci, celkem1096 ve stejných18 okruzích. Vlastní příklady IT/CZ, přesné obrazy, slabiky, celé poslechy a procvičování včetně psaní i Posledních20.
- Kompletních4222 MP3/4384 referencí. Původních497 identit/spelling záznamů,1907 MP3 a vstupní CSV/mapping zachovaných; osobní profily se nečetly ani neměnily.

Rozhodnutí:
- Dokončen dříve schválený obsah a Azure Elsa/Vlasta do2 USD bez daně. Nové obsahové rozhodnutí ani povolení p+n nevzniklo. Úroveň obtížnosti je náš návrh, nikoli CEFR.

Další krok:
Samostatně schválené p+n hotového webového balíčku; do té doby jde o místní vývoj.

Navrhované další kroky:
- Krátká Mílova přejímka skutečného poslechu a procvičování po vydání.
- Dohledat případný další uživatelský podklad lekcí1–2.

Technický důkaz:
- Všech4222 MP3 prošlo úplným FFmpeg dekódováním a SHA kontrolou;1907 původních souborů je přesně shodných. Azure 2258 požadavků/108567 znaků, odhad 1.62851 USD bez daně, žádný nejistý placený výsledek ani automatický retry.
- Uzavřený zdrojový audit1096 karet/659 pinů/657 různých obrazů,1314 webových assetů. Každá karta umí platnou čtveřici v celém výběru. Integrační a UI testy i programem vybraná validation-v3 brána jsou doložené ve finálních privátních účtenkách.
- Programem vybraná brána168 PASS; Safari na samostatném localhost původu:1096 karet, Posledních20, palazzo/věta/návrat, musica classica včetně správného obrázku, neúplného psaní, nápovědy, dokončení a Další. Testovací okno/server zavřené; produkční profily a Mílova přejímka nedotčené.

## 2026-11-16 20:57 CET — Will přebírá celý hotový LEDA balíček k p+n

Hotovo: Tři navazující Datovy commity0ecce0b1/e5593abb/7278e110 jsou
převzaté do main bez změny ověřeného obsahu.599 nových karet/1096 celkem,
4222 hotových MP3; původní data, osobní profily a Datova pracovní kopie zachované.
Rozhodnutí: Míla výslovně zadal p+n7278e110 a případné vlastní čekající práce
před pokračováním vývoje společného chatu. Vlastní předchozí main je již vydaný.
Další krok: Jediné registrované submit_release(wait=True) pro
project-vocabulary-it, cíl GitHub Pages. Vývoj chatu počká na konečnou účtenku.
Navrhované další kroky: Mílův poslech/telefonní přejímka; potom společný chat.
Technický důkaz: Datova finální168 cílená brána a následné67 dokumentové
kontroly jsou v původní final_completion.json. Převzaté zdroje jsou přesně
shodné s7278e110; programová integrační brána a přesný vydaný head budou
v private/vocabulary_it_leda_release_20261116/completion.json a release_result.json.
Žádná nová výroba zvuků/obrázků, změna placeného limitu ani plná lokální sada.
Připravené předání není důkaz veřejného nasazení; fyzická přejímka zůstává otevřená.


## 2026-11-16 21:40 CET — LEDA dávka veřejně vydaná a převzatá

Hotovo:599 nových karet z7278e110 je veřejně dostupných ve Vocabulary IT,
celkem1096 karet s kompletními médii. Původní Datovy commity zachované v main
1327df57, Data worktree zůstal čistý na7278e110 a nebyl přepínaný.
Rozhodnutí: Dokončené Mílou výslovně zadané p+n. Žádná další výroba médií,
placené volání, zásah do osobních zásob ani opakovaný push.
Další krok: Mílův poslech a fyzická telefonní přejímka. Vydání neopakovat.
Navrhované další kroky: Doplnit podklady lekcí1–2 teprve po jejich dodání.
Technický důkaz: integrační168 cílených PASS; Pages krok převzal tutéž platnou
účtenku. Původní čekající Git push dokončení nezávisle ověřené na GitHubu,
poté registrovaně provedená pouze zbývající publikace. Konečný Pages job
2a52f7bbc0064dd46898e271d025e21d completed/already_aligned/deployment confirmed,
deployment7835202950 a workflow43947407881 nad přesným1327df57.
HTTP200 a20/20 reprezentativních veřejných souborů bajtově shodných. Chráněné
služby beze změny. Autoritativní completion.json a public_verification.json
v data/private/vocabulary_it_leda_release_20261116/. Původní attention účtenka
zůstává historickým dokladem timeoutu; není důvodem k dalšímu p+n.
Fyzická přejímka není prokázaná HTTP testem.

### 2026-11-17 13:26 CET — Obrazové kontexty všech italských vět a kontinuální smyčka

Hotovo:
Všech1096 vět má připravené1–5 obrazových pojmů, celkem1963 vazeb na1091
různých existujících významových karet. Věta + slovíčko ukáže IT popisky,
IT větu a CZ překlad; po dočtení/pauze ji nahradí velká slovní karta/IT/CZ
a přečte celé slovo. Slovíčka opakují jen cílová hesla. Pauza, pokračování,
ukončení a1/2/4/6 s mezery. Původní hra a psaní jsou zachované.

Rozhodnutí:
Míla zadal nejprve doplnit italštinu, u každé věty nejvýše5 obrázků, udělat
jeden commit a potom pokračovat FR. Základ je hotové EN řešení; žádná další
výroba obrazu/zvuku. Filtry vybírají cílové věty, kontextové obrazy mohou být
z celého slovníku. Krátké věty mají jen tolik pojmů, kolik skutečně obsahují.

Další krok:
Po jediném ověřeném lokálním commitu navázat FR podle analýzy v Downloads
s aktualizovaným oddílem13 (464 karet po vynechání5 shodných dvojic).

Navrhované další kroky:
- Samostatné IT p+n/integrace; publikace zůstává oddělená od tohoto vývoje.
- Mílova přejímka na používaném zařízení.
- Chybějící podklad LEDA1–2 zůstává dříve odložený obsahový úkol.

Technický důkaz:
5 nových Python kontrol: úplnost/přesný export, drift/unknown/retired/pořadí/
podřetězce, homografy/elize, UTF16/změna pořadí a bezpečné obrazové cesty.
56 skutečných JS scénářů prošlo včetně11 nových loop/context regresí.
Safari Mac potvrdilo4 kontexty gonna/nero/camicia/bianco nad IT/CZ větou,
velkou gonna/sukně kartu po dočtení, pauzu/pokračování/změnu mezery/ukončení.
Samostatné localhost okno a server zavřené, původní okno zachované.
Finální programově vybranou validation-v3 bránu a přesné zdroje po commitu
určuje private/vocabulary_it_sentence_pictures_20261117/completion.json.
Původní CSV471, katalog1096, audio manifesty/4222MP3, všechna média, EN/FR
a profily beze změny; žádné publish/restart/release submit/modelový TTS tah.

## 2026-11-17 14:04 CET — Společné p+n obrazových vět EN a IT

Hotovo: Převzatý Datův commit31c670bb do main s vlastní angličtinou15f9d076.
EN512 vět/1255 vazeb, IT1096 vět/1963 vazeb; vždy1–5 stávajících obrázků,
pak původní slovní karta. Datův funkční obsah je přesně zachovaný. Konflikty
jen v dokumentaci řešené zachováním obou historií a novějšího stavu EN/IT.
Rozhodnutí: Míla výslovně zadal „p+n pro tebe i Data“. Jeden společný Git
balíček a Pages deployment, registrovaná účtenka i HTTP ověření obou proudů.
Druhé předání využije již vydaný stejný Pages head; žádná výroba médií/TTS.
Další krok: Programová integrační brána, jediný merge commit a registrované
submit_release(wait=True) pro oba přesné proudy. Konečný výsledek v
private vocabulary_en_it_release_20261117/completion.json; příprava není
potvrzením push ani veřejné publikace. Nejistá operace se neopakuje.
Navrhované další kroky: Mílova telefonní a akustická přejímka obou aplikací.
Datův další FR vývoj zůstává v jeho oddělené pracovní kopii.
Technický důkaz: EN164 cílených PASS, IT165 cílených PASS z původních účtenek;
novou společnou bránu a přesný integrační head určuje completion.json.
Nový EN TVBCP nevzniká, zachovaný obecný TVBCP a vlastní IT TVBCP.


## 2026-11-18 15:29 CET — Schválené věty, 20 ilustrací a nové MP3

Hotovo: Místně zapracovaný celý schválený návrh z Downloads:60 přepisů IT/CZ,
20 nových karet vit-1097–1116 a20 nových ilustrací. Celkem1116 aktivních vět,
2349 explicitních obrazových vazeb a4303 právě používaných unikátních MP3.
132 nových vazeb přibylo do124 stávajících vět;131 z nich ve123 větách bez
změny textu. Všech80 nových/přepsaných vět má6–8 slov a vlastní IT/CZ audio.
187 nově syntetizovaných MP3 +13 přesných převzetí, celkem200 nových cest;
4222 předchozích MP3 zůstalo bajtově zachovaných. Stejná Elsa/Vlasta/-10 %.

Rozhodnutí: Míla „Souhlas implementuj. Počítej s novými ilustracemi i novými
mp3.“ schválil celý návrh; není to pokyn k push ani nasazení. Vlastní IT
ilustrace jsou ve VocabularyIT/Pict, sdílené Pict/mapping a původní CSV471
zachované. Ověření podporuje jen dvě pevné knihovny, přesné cesty/case/SHA.
Souběžná EN práce zachovaná. Export využil původní ověřený777souborový
uzavřený snímek: dnešní EN se legitimně liší od historické předlohy15.11.,
proto se základní manifest nepřepisoval ani jeho ochrany neobcházely.

Další krok: Mílův poslech a fyzická iPhone přejímka; případné p+n zadat
samostatně. Konečnou programovou bránu a jediný lokální commit určuje
private/vocabulary_it_loop_refresh_20261118/completion.json.

Navrhované další kroky: Mílův poslech a fyzická iPhone přejímka; samostatně
zadané p+n. Kontrolní samostatné HTML s20 obrázky i IT zvuky je v Downloads
jako Vocabulary_IT_nove_ilustrace_2026-11-18.html. Podklady LEDA1–2 zůstávají
samostatně odložené. Žádná výroba starých médií ani opakování vydání.

Technický důkaz:20/20 ilustrací vizuálně zkontrolovaných Adamem,200/200 nových
MP3 cest plně dekódovaných FFmpeg. Čtyři nové obsahové regrese PASS;13 testů
exportéru včetně vlastních složek/case/drift/symlink PASS před obsahovou změnou.
Nativní Safari na Macu: tavolo5 obrázků + přesná IT/CZ věta, velká slovní
karta po dočtení, nové tè4 obrázky, automatický přechod na latte, pause/resume/
stop. Vlastní náhledový panel zavřený, původní panely zachované. Finální
bránu/commit a přesné otisky určuje completion.json. Telefonní a úplná lidská
akustická přejímka zůstávají otevřené. Bez nového push/deploy.


## 2026-11-19 07:58 CET — Schválené společné p+n všech čekajících commitů přes Terru

Hotovo: Připravený čistý společný balíček Datovy EN fda0ec85 a Willovy IT
bb70b88c. EN531 aktivních karet/1492 obrazových vazeb; IT1116/2349. Nová
média hotová, původní data i samostatný Data worktree zachované.
Rozhodnutí: Míla výslovně zadal „všechny i Datovy commity p+n prosím přes
Terra“. Registrovaný release_executor je centrálně gpt-6.1-terra/high.
Společný push a Pages vydání s vlastními potvrzeními obou slovníků. Druhý
proud převezme tentýž již publikovaný Pages head, nevytváří další média.
Předchozí Cockpit vydání826edaf7 je dokončené; žádný starý job se neopakuje.
Další krok: Registrované submit_release(wait=True) pro oba přesné proudy;
autoritou finální brány, vydaného SHA a veřejného ověření je výhradně
private/vocabulary_loop_release_20261119/completion.json a obě původní
release_result účtenky. Připravené předání samo neznamená dokončené vydání.
Navrhované další kroky: Mílův poslech a fyzická iPhone přejímka obou webů.
Technický důkaz: Oba profilové workspaces čisté a zarovnané, veřejný GitHub
rozsah přesně2 obsahové commity. Poslední IT společná brána228 PASS a59 JS
PASS; čerstvou publikační bránu pro celý kandidát vybírá program. Tento
zápis se přidává před zmrazením vydání. Během jobs se main nemění. Žádný
restart Cockpitu, zásah do Camino, nové nastavení autosave ani výroba médií.

## 2026-11-19 09:30 CET — Schválené delší věty bez Ecco a nové větné audio

Hotovo: Zapracovaných90 náhrad bez Ecco a jedna rozšířená nabídka ručníku;
přesně dvě věty s Ecco zůstávají (#0215 a #0282). Všech91 upravených vět má
6–9 slov a3–5 různých stávajících ilustrací.1116 hesel/2631 obrazových vazeb.
182 nových větných IT/CZ MP3 (Elsa/Vlasta,-10 %), všech4422 starších MP3
bajtově zachovaných. Samostatné slovní audio, identity, ilustrace, původní
CSV, ostatních1025 vět a osobní A–D zachované; žádné nové heslo/obrázek.

Rozhodnutí: Míla schválil celý návrh z Downloads a zadal „OK, vše p+n“.
Publikaci provede jediná registrovaná role release_executor/Terra pro
project-vocabulary-it na GitHub Pages. Předchozí společné vydání d2a42b9a
je dokončené a neopakuje se; nynější vydání má vlastní stabilní identitu.

Další krok: Dokončit programovou bránu, jediný lokální commit a registrované
submit_release(wait=True). Přesný finální SHA, brána a výsledek publikace
jsou výhradně v private/vocabulary_it_ecco_20261119/completion.json a původní
release_result.json. Tento zápis před zmrazením vydání není potvrzení push.

Navrhované další kroky: Mílův poslech a fyzická iPhone přejímka. LEDA1–2
zůstávají samostatně odložené. Při nejistém vydání ověřit stejný job bez retry.

Technický důkaz:182/182 nových nahrávek plně dekódovaných FFmpeg,187/187
místních HTTP souborů přesných; před/po všechny4422 starší MP3 shodné.
Safari Mac: nové IT/CZ věty a obrázky čistého stolu a ručníku, přehrání,
pauza/stop a návrat velké slovní karty. Tři obsahové regrese navíc chrání
přesný rozsah91, dvojici Ecco, homografy a audio; historické šedesátkové
kontroly obnovují předchozí stav pouze přes schválené změny. Finální bránu
vybírá program, její výsledek je v completion.json. HTTP/JS/Safari Mac nejsou
fyzická iPhone ani úplná lidská akustická přejímka. Cockpit se nerestartuje.

## 2026-11-21 09:57 CET — Italské pexeso podle EN a FR včetně velké odměnové karty

Hotovo: Vocabulary IT má Pexeso,24 očíslovaných kartiček6×4/12 různých
dvojic,1–4 hráče s krátkými jmény a vlastními skóre i sbírkami. Otočení
ukáže obrázek a IT slovo, přečte italskou MP3 od začátku a na2 sekundy
přidá češtinu. Neshoda střídá hráče; správná dvojice se započítá jednou,
zanechá dvě šedá místa a ponechá hráče na tahu. Po shodě přijde na2 sekundy
velký původní obrázek s italským nápisem a dalším IT poslechem bez českého
překladu; delší nahrávka dohraje před dalším tahem. Poslední odměna
předchází výsledku. Obnovení po reloadu je ruční bez autoplay a bez
opakovaného bodování. Nabízí větší herní plochu i opakování stejné sady.

Rozhodnutí: Míla zadal stejný způsob jako EN/FR. Převzatý aktuální FR
herní modul, dialog a styly; IT čte pouze své významy, kanál a vlastní
sessionStorage klíč vocabulary-it.memory-pairs.v1. Platí současné filtry
Přehledu včetně A–D/Jen obtížná. Osobní výběry se hrou nepřepisují;
obnovení zachová výběr původní partie.1116 hesel,2631 větných obrazových
vazeb a všechna dosavadní média zůstávají. Žádná výroba ilustrací/MP3,
nový TVBCP ani zásah do EN/FR. Tento pokyn je vývojový, nové p+n neobsahuje.

Další krok: Mílova přejímka místního pexesa; případné p+n samostatně
autorizovat a provést registrovaným postupem přes centrální Terru.
Navrhované další kroky: Fyzická přejímka při výuce a na iPhonu. Dřívější
odložení podkladu LEDA1–2 zůstává v platnosti.

Technický důkaz:19 nových herních JS scénářů PASS: výběr12 různých významů,
reálná média,24 čísel,1–4 hráči, skóre, neshoda, čekání na skutečný konec
IT audia,2s čeština, obnova, ochrana A–D, filtry, zamítnutí odchodu,
nedostupný zvuk/úložiště, remíza, poslední dvojice a přesné2s odměny.
Nativní Safari Mac: číselná6×4, skutečné IT poslechy, dvě neshody a střídání,
shoda sciare1+5, dvě šedá místa, skóre1 a pokračuje Míla. Krátký odměnový
dialog se nepodařilo zachytit na screenshotu; vzhled převzatý z ověřeného
FR dialogu, obsah a časování kryjí JS scénáře.49/49 místních HTTP souborů
bajtově přesných,37 datových/EN/FR souborů zachovaných. Finální programem
vybraná brána, SHA a lokální commit jsou autoritativně v private
vocabulary_it_memory_20261121/completion.json; bez push/publikace/nasazení.
HTTP a Safari Mac nejsou fyzická iPhone ani úplná lidská akustická přejímka.


## 2026-11-30 09:09 CET — La Frase éclair pro Vocabulary IT připravená místně

Hotovo: Italština má samostatný vstup La Frase éclair a aktuální průběh
francouzské předlohy pro jednoho i dva vzdálené hráče.151 původních vět,
31 sloves, všech šest osob: io, tu, lui / lei, noi, voi, loro.10/20/30/50
kol,4/6/8/10/15s, změna času od dalšího kola,2s příprava a1s penalizace.
České zadání nejprve dohraje všem účastníkům, potom běží celý čas; výsledek
čte přesnou původní italskou MP3. Dvě správné volby znamenají dva body.
Obrázkové nápovědy a pořadí pokračování věty přebírají ověřené IT vazby.

Rozhodnutí: Míla zadal obdobu Francouzštiny Jana a maximálně samostatnou
přípravu. První sada využívá výlučně hotové věty a obě nahrávky, bez nové
syntézy, placeného volání nebo obrázku. Zastoupení osob není rovnoměrné:
io90, tu23, třetí singulár8, noi22, voi6, loro2. Nejde o kompletní šestici
nových vět ke každému slovesu. Zdrojové věty se nepřepisují, rozkazovací,
neosobní a minulé pomocné tvary jsou záměrně vyřazené. Italské klíče,
SQLite/API a browser sessions jsou oddělené od FR. Vstup v Přehledu se ukáže
jen při dostupném slučitelném italském API; veřejné Pages bez služby nic
neslibují. Dosavadních1116 hesel,
A–D/Jen obtížná, témata, obrázky, zvuky, Pexeso a francouzské klientské
soubory zachované. Sdílený engine má pouze výchozími hodnotami zachované
konfigurační body pro jazyk, šestici zájmen a HTTP cestu.

Další krok: Samostatně schválit publikaci a způsob zpřístupnění italské
herní služby. Místní příprava neprovedla p+n, veřejný endpoint, LaunchAgent,
Tailscale změnu ani restart dosavadní FR služby. Pages samy nemají herní API.
Navrhované další kroky: Po zpřístupnění fyzická přejímka na Macu/iPhonu se
skutečným zvukem. Podklad LEDA1–2 zůstává odložený.

Technický důkaz: Reprodukovatelný privátní prepared-v2:151 přesných IT MP3,
151 českých MP3 a211 obsahově adresovaných obrázků, celkem513 médií.
Nové IT scénáře pokrývají celé sólo, duo2:2/druhé kolo, změnu4→10s,
ended/ACK obou, reload a nejistou odpověď bez druhého odeslání, ochranu
osobních voleb, zdrojový drift, SHA médií, HTTP403/404/Range206 a oddělení FR.
82 stávajících FR testů prošlo. Finální programem vybraná brána, SHA,
počet čekajících commitů a provozní hranice: private
vocabulary_it_eclair_20261130/completion.json. Browser host unavailable a
Safari cgWindowNotFound; automatický DOM/HTTP není fyzická vizuální ani
akustická přejímka. Nový TVBCP nevzniká, používá se project-vocabulary-it.


## 2026-11-30 09:40 CET — Schválené p+n a příprava samostatného IT nasazení

Hotovo: Registrovaný IT export a vlastní lifecycle se stejnými ochranami jako
FR. Privátní HTTPS8444→loopback8794, vlastní com.samantha.vocabulary-it,
samostatné místnosti a zmrazených151 vět/513 médií. Vstup z Cockpitu zachová
veřejný Vocabulary IT i osobní výběry a předá jen ověřený soukromý původ hry.
Živý čtecí preflight: FR92882a0c běží,443/8443/8770 obsazené původními routami,
8794 a8444 volné. Tento snímek nenahrazuje kontrolu při aktivaci.

Rozhodnutí: Míla výslovně schválil p+n a nasazení. Pages i podpůrný Cockpit
se vydají registrovaně přes centrální release_executor. Vlastní LaunchAgent
a nová Tailscale Serve cesta jsou systémová změna: aktivace vyžaduje přesnou
globální větu po předložení konkrétního zmrazeného plánu. P+n tento požadavek
nenahrazuje. FR služba, její místnosti, Cockpit a Camino routy se zachovají;
Funnel, granty, účty, placený hosting ani nová média nevznikají.

Další krok: Dokončit programovou bránu/commit, registrované p+n a přesný IT
aktivační plán. Potom požádat o požadovanou globální větu. Fyzická přejímka
Mac/iPhone a skutečného zvuku zůstává otevřená.

Technický důkaz:45 cílených Python testů PASS včetně13 lifecycle smluv,
skutečného izolovaného exportu s151 větami, HTTPS Host/loopback serverem
spuštěným pod -I a8 JS scénářů. Finální SHA/brána/obě release účtenky a plán
mají jedinou autoritu v private vocabulary_it_eclair_release_20261130/completion.json.
Registrace a pravidla v technical/vocabulary_it_online.md. Během vydání se
main nemění; nejistý release nebo aktivace se automaticky neopakují.


## 2026-11-30 — Potvrzené p+n a oprava propojení skutečného katalogu

Hotovo: Pages c1ae312f nasazeno, job4d450a84856f7be8865349d5cd1fbcf9,
HTTP200 a deployment8161503859. Cockpit stejného SHA nasazen, job
ef56c1faefdba217bb79253c09dc5a26, pět smoke kontrol PASS. Původní release
8b0cfdca35eef0501eaac2187c899a41 skončil před pushem kvůli starému načtenému
validatoru; jeho výsledek byl ověřen a runtime obnoven před novým požadavkem.

Oprava: Živý katalog používá vocabulary-it-trainer. Propojení nově porovnává
přesné skutečné ID; regresní test volá skutečný web_apps_catalog a ověřuje
předání původní adresy i výslednou soukromou adresu. Samotný test pomocné
funkce tuto chybu dříve nezachytil. Oprava vzniká v izolaci, protože na main
souběžně přibyly nesouvisející změny Fotografií; ty se nepřebírají ani nemažou.

Další krok: Ověřit, začlenit a registrovaně vydat úzkou opravu Cockpitu. Potom
připravit aktuální zmrazený plán IT služby nad čistým publikovaným main a
vyžádat globální větu. Stará příprava c1ae312f službu neaktivovala. Fyzická
Mac/iPhone a akustická přejímka zůstávají otevřené. Finální stav, SHA, brány
a přesné účtenky zůstávají v private vocabulary_it_eclair_release_20261130/completion.json.

## 2026-11-30 11:05 CET — La Frase éclair IT nasazená a aktivní

Hotovo: Vocabulary IT lze znovu otevřít z Cockpitu a spustit La Frase éclair
pro jednoho nebo dva vzdálené hráče. Běží vlastní soukromá služba se151 původními
větami/31 slovesy a hotovým českým i italským audiem. Osobní výběry slovníku
zůstávají na původní veřejné adrese; hra používá vlastní místnosti a session.

Rozhodnutí: Míla po předložení konkrétního plánu potvrdil přesnou globální větu.
Registrovaná aktivace jednou dokončila vlastní com.samantha.vocabulary-it
na HTTPS8444→loopback8794. Dosavadní FR, Cockpit i Camino routy a data jsou
zachované. Historická p+n ani aktivace se neopakují; jejich přesné výsledky
jsou v původních účtenkách.

Další krok: Fyzická přejímka Mac/iPhone se skutečným poslechem. Otevřít
Vocabulary IT znovu z Cockpitu při připojeném Tailscale, potom La Frase éclair.
Navrhované další kroky: Podklad LEDA1–2 zůstává odložený.

Technický důkaz: Aktivní zmrazený export44272ba8, plán888f52b77fb2…,
6493 souborů. Pages job4d450a84… a opravený Cockpit jobb62f2283… jsou completed,
push/deployment confirmed; programová integrační brána1448 PASS.
Živé TLS ověření: celé sólo10 kol20/20 a odveta, duo2:2 a druhé kolo10s,
čekání na oba české ACK před2s přípravou, skryté odpovědi soupeře,6 přesných
klientských souborů, privátní/FR cesty404 a skutečný odkaz z Cockpitu.
Česká i italská MP3 mají správný SHA, Range206 a úspěšné dekódování.
Jeden timeout HTTP/2 sync byl vyřešen čtením téže uložené partie; odpovědi ani
aktivace se neopakovaly. Dokončující síťová kontrola použila HTTP/1.1 se
standardním ověřením TLS. Automatika není fyzická ani akustická přejímka.
Autorita: private vocabulary_it_eclair_release_20261130/completion.json,
activation-result.json a live-acceptance.json. Nový TVBCP nevznikl.

## 2026-11-30 12:20 CET — Větší obrázky pexesa, všechny jazyky a varianty

Hotovo: IT/FR/EN mají obraz přes téměř celou kartu a čitelné slovíčko ve
spodním světlém štítku.24 míst6×4, místní1–4 hráči, větší plocha i FR na dálku
sdílejí úpravu. Všechny stránky mají novou verzi CSS v odkazu.
Rozhodnutí: Míla viděl výsledek a schválil zavedení do všech tří jazyků a
variant, následně p+n. Telefon není cílem. Pravidla, zvuk, filtry a data beze změny.
Další krok: Registrované p+n IT/FR/EN Pages nad jedním čistým SHA; pak konkrétní
nové plány obou soukromých služeb. Jejich přepnutí vyžaduje globální větu
podle global_safety_brake.md; Pages samy zmrazené soukromé kopie nepřepnou.
Navrhované další kroky: Posoudit výsledek po nasazení na běžném počítači.
Technický důkaz: Safari před/po36→76px na stejné kartě,24/24 popisky uvnitř
ve všech jazycích, nejvýše2 řádky; skutečné IT otočení/CZ/návrat po audiu PASS.
FR test odkazu nyní izoluje živou IT službu; původní selhání nebylo chybou CSS.
Finální brána, SHA, všechny účtenky, provozní hranice a plány mají jedinou
autoritu v private pexeso_large_images_20261130/completion.json.
EN terminálový zápis používá stávající historický TVBCP, nový nevzniká.

## 2026-11-30 13:29 CET — Obrázky delších vět v jedné řadě

Hotovo: Ve FR i IT se velikost tří a více vizuálních karet přizpůsobuje šířce
věty; jedna až dvě zůstávají původně velké. Text a obrázky drží pořadí při
změně velikosti okna. Na velmi úzké ploše je vodorovný posun místo dalšího řádku.
Rozhodnutí: Míla požádal o tuto úpravu obou jazyků během dokončovaného p+n.
Zachována širší FR zájmena, obsah, zvuk, odpovědi i samostatné session.
Další krok: Dokončit registrované FR/IT Pages vydání a připravit konkrétní plány
soukromých kopií; jejich přepnutí čeká na nové přesné globální potvrzení.
Navrhované další kroky: Žádné nové.
Technický důkaz: Safari ověřil skutečné FR2–4 a IT2–5 vizuální karty, plnou
a1050px plochu, souvislou řadu bez přetečení; dvojice zachovala252,8px obrázky.
Regrese pokrývají počet, šířku, přepočet a návrat na dva velké obrázky.
Finální programová brána/SHA/Pages/plány a provozní účtenky mají jedinou
autoritu v private eclair_adaptive_images_20261130/completion.json.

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

## 2026-12-03 07:37 CET — Společná DNS oprava na GitHubu, CI zelené ve druhém pokusu

Hotovo: Společný engine FR/IT bez reverse DNS je zveřejněný v 470e4502.
Nové p+n 3c940ad3 confirmed pro společný Cockpit, 281 převzatých testů/smoke 5.
GitHub CI 47049473059: 281 testů PASS v pokusu2. Původní italský startup/DNS
timeout se nevrátil. Samostatná běžící zmrazená herní služba je beze změny.

Rozhodnutí: Nové p+n Míla schválil; nepokrývá automatické přepnutí soukromé
služby ani fyzickou přejímku. Původní vydání a účtenky se neopakují/nemění.

Další krok: Prověřit časování FR audio retry testu; pokus 1 selhal pouze
na aserci promptHeard, přesný lokální test a pokus 2 prošly. Produkční
příčina této nové aserce nebyla prokázaná.
Navrhované další kroky: Zachované fyzické přejímky a nové konkrétní plány
soukromých služeb dle dosavadního handoffu.

Technický důkaz: release-result/verification, ci-final (původní failure),
ci-retry-final (success) a oba logy pod private/ci_italian_dns_fix_20261203/.
Konečný checkpoint v completion.json. Výsledkový zápis pro další balíček,
bez dalšího p+n.

## 2026-12-04 22:15 CET — Český překlad pouze při druhém čtení slova

Hotovo: Vocabulary IT na velké kartě správné odpovědi přečte nejdřív český
překlad a potom slovo italsky. Stejné pořadí platí při opakování této
karty. Úvodní cizojazyčné zadání, chybná volba se stejnou otázkou,
poslech během psaní a závěrečné čtení po správném napsání zůstávají stejné.
Původní zámek Další/replay drží oba zvuky i250ms odstup; timeout a odchod
ruší celý sled bez pozdního pokračování.

Rozhodnutí: Míla požádal o stejný úzký přenos z aktuální Vocabulary EN,
pouze přidání českého čtení při druhém poslechu. Jeden čerstvý Audio element
pro pokus, stejný odemknutý element pro CZ→cizí jazyk; předchozí media/pravidla
se nepřebírají z anglické hry. Existující 1116 párů MP3, žádná nová výroba,
žádná změna katalogů, A–D, filtrů, pexesa, Éclair ani soukromých místností.

Další krok: Uživatelský poslech obou klientů po samostatně schváleném vydání.
Tato úprava je zatím místní; nové p+n ani přepnutí soukromé služby nezadané.

Navrhované další kroky: Pro živé zmrazené soukromé kopie případně připravit
konkrétní nový plán podle stávajících pravidel, bez aktivace starého plánu.

Technický důkaz: Společně153 Node scénářů obou klientů PASS,8 nových cílených
včetně4 regresí FAIL→PASS. Pořadí CZ→IT, nulový start, čekání na oba ended,
replay, chybná volba, timeout/odchod a nezměněné psaní. Všechny 1116 páry
existují se shodnými zdrojovými významy; katalog a oba audio manifesty mají
původní bajty. Fyzický/akustický poslech otevřený. Programová brána, konečný
checkpoint a důkazy: data/private/vocabulary_it_fr_czech_feedback_20261204/completion.json.

## 2026-12-05 10:44 CET — Klientské druhé čtení zveřejněné společným Pages balíčkem

Hotovo: Dříve připravená úprava aca045ce (český překlad pouze na kartě správné
odpovědi, potom původní jazyk) je v Pages zdroji a631c359. Veřejné index.html,
practice.js a gallery.js mají HTTP200 a přesné vydané bajty.

Rozhodnutí: Mílovo nové výslovné p+n EN zahrnulo3 čekající vlastní commity,
včetně tohoto připraveného IT/FR kroku. Původní Pages47505402037 success,
deployment8307255527 a samostatný podepsaný late-pages důkaz potvrdily vydání.
Historická attention účtenka686056532be22e37e171efb38ab42715 zachovaná, žádná
nová publikace. Soukromá zmrazená služba se touto statickou publikací nepřepnula.

Další krok: Pro případné přepnutí soukromé kopie nejdřív konkrétní nový plán
podle dosavadních pravidel. Fyzický/akustický poslech na používané adrese otevřený.

Navrhované další kroky: Původní plán ani původní p+n neopakovat. Závěrečný
společný dokumentační commit počká na příští balíček.

Technický důkaz: Předchozí vývoj304 testů brány/153 klientských scénářů PASS,
společné nové vydání125 PASS převzato podle programové politiky; veřejná
kontrola zahrnula všech6 IT/FR klientských souborů. Katalogy/MP3/A–D, psaní,
pexeso, Éclair a živé místnosti beze změny. Důkaz sdílí
 data/private/vocabulary_en_memory_bilingual_20261205/public-verification.json
a late-pages-verification.json. CI47505392207 při auditu stále in_progress.

## 2026-12-28 — Pexeso, dohrání slova a zvuk otočení

Ve Vocabulary EN, Francouzštině Jana a Italštině zůstává velká karta
viditelná nejméně dvě sekundy a po celé dvojjazyčné výslovnosti.
Otočení má krátké ťuknutí, druhá karta vybírá jednu ze šesti českých
hlášek pro správnou nebo chybnou dvojici. Efekty neřídí průběh tahu.
Francouzská hra na dálku má stejnou úpravu klienta a zachovává potvrzení
poslechu oběma hráči. Oprávnění k samostatným soukromým službám se řídí
jejich postupem. Důkaz o vydání a veřejných souborech hledat v účtence
`vocabulary_memory_sounds_20261228`. Fyzický poslech na cílovém zařízení
zůstává samostatná přejímka.

## 2026-12-28 — Pexeso, slyšitelnost efektů

Po uživatelském hlášení se ťuknutí spouští přímo z gesta přes Web Audio.
Zesílené české robotické hlášky z místního eSpeak NG zazní až po dočtení
druhé karty, bez čekání v herní logice. Při odchodu se čekající zvuk ruší.
Důkaz vydání je v soukromé účtence `vocabulary_memory_robot_20261228`.
Samostatný poslech na uživatelově zařízení zůstává k ověření.
