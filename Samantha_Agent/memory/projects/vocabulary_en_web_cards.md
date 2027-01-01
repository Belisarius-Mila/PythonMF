## 2026-11-30 12:20 CET — Větší obrázky pexesa schválené k p+n

- IT/FR/EN,24 karet6×4; místní1–4 hráči, větší plocha i FR na dálku.
- Safari porovnání a skutečná IT karta PASS. Míla schválil implementaci a p+n.
- Konečný stav Pages a obou soukromých kopii výhradně podle private
  pexeso_large_images_20261130/completion.json; nejisté vydání neopakovat.

## 2026-11-21 09:33 CET — Velká anglická karta po správné dvojici

Hotovo: EN pexeso má stejnou odměnu jako Janina francouzština: po započítání
správné dvojice2 sekundy velký původní obrázek, anglický nápis a opakovaný
EN poslech bez českého překladu. Delší zvuk dohraje před dalším tahem.
Stejný hráč, skóre, šedá místa a6×4 zachované. Poslední karta předchází
výsledku. Odchod zavře okno i zvuk; reload zachová už získanou dvojici bez
opakování nebo dvojího bodu. Každé herní přehrání má vlastní Audio od začátku.

Rozhodnutí: Míla výslovně zadal „to samé u Vocabulary EN a zároveň p+n“.
Převzaté ověřené funkce, HTML dialog a styly z FR455bbf09, pouze EN významy,
jazyk a kanál. Francouzština, stávající data, ilustrace, MP3 i osobní A–D
se nemění. Opravy nurse/live/let zůstávají. P+n přes registrovaný postup
s centrální Terrou. Bez nového TVBCP; vazba architektura_komunikace_samantha.txt.

Další krok: Dokončit programovou doménovou bránu a lokální commit, potom
schválené submit_release(wait=True) pro project-vocabulary-en. Přesný head,
finální brána a skutečné vydání jsou v private/vocabulary_en_memory_reward_20261121/
completion.json. Během vydání zmrazený main; nejistý job pouze ověřit,
neopakovat push ani publikaci. Tento předběžný zápis nepotvrzuje vydání.
Navrhované další kroky: Fyzická přejímka při výuce a na telefonu po vydání.
Technický důkaz:20 herních JS scénářů PASS,6 nových pro přesné2 s, delší
EN audio, neshodu, reload, chybu zvuku a poslední dvojici. Finalní brána
ověří celý programem vybraný dopad. Nativní Safari: skutečná shoda hut2+7,
čerstvé EN přehrání, návrat k plánu se dvěma šedými místy a skóre1 pro
stejného hráče. Krátké okno nebylo zachycené na screenshotu; jeho vzhled je
převzatý z již ověřeného FR dialogu, obsah/časování kryjí JS testy.
Veškeré EN/FR JSON a FR klientské soubory hashově zachované. Bez výroby médií,
restartu Cockpitu nebo změn soukromých záznamů. Fyzický iPhone otevřený.

## 2026-11-20 16:57 CET — Opravy nurse, live a let

Hotovo: nurse má vlastní ilustraci dospělé zdravotní sestry v modré
profesionální uniformě; let (nechat/dovolit) má maminku dovolující dítěti
pomoci se zaléváním, žádné letadlo. Obě pevné imageStemOverride v katalogu
zachovávají UID, texty, osobní A–D i sdílený mapping. Vestavěný image_gen,
nové projektové WebP a vlastní obsahově adresované náhledy; původní média
zachovaná. live = žít/bydlet má novou Aria -10% MP3 s krátkým infinitivem
„to live“, který určuje slovesnou výslovnost /lɪv/. Nápis live, CZ zvuk,
obrázek domu i věta stejné. Oprava generátoru je omezená na přesný význam.

Rozhodnutí: Míla doložil tři chyby fotografiemi v Downloads. Místní oprava
je součástí zadání; nové p+n nezadal. Předchozí pexeso6×4 již vydané v
49ad325e, job b3340ff6b43053a637c96e0ec5ce7b47 dokončený, neopakovat.
Zachovaná vazba TVBCP na architektura_komunikace_samantha.txt.

Další krok: Dokončit programovou doménovou bránu a jeden lokální commit.
Přesný konečný head/bránu určuje private/vocabulary_en_media_fixes_20261120/
completion.json. Následně Mílovo posouzení obrázků a poslech, samostatné
p+n přes Terru až na pokyn. Fyzický telefon zůstává otevřený.

Navrhované další kroky: Další nalezené chyby opravovat stejně podle přesného
významu; neupravovat globální českou vazbu let=flight ani sestra=sister.
Technický důkaz:15 audio testů PASS, nový test rozlišuje sloveso a přídavné
jméno live i opakovaný build bez nové výroby. Jen dva image UID a EN audio69
se změnily; všechna původní MP3 hashově zachovaná, větné audio/mapa/CSV stejné.
Nová MP3 plně dekódovaná FFmpeg, přehrání afplay i Safari; nativní Safari
ukázalo oba nové obrázky. Finální brána v gate.log; bez push/deploy.

## 2026-11-20 13:59 CET — Pexeso zmenšené na 6 × 4

Hotovo:24 očíslovaných kartiček /12 různých dvojic, šest sloupců a čtyři
řady na větší obrazovce; úzký displej zachovává čtyři sloupce, nyní šest řad.
Počet sjednocený ve výběru, validaci partie, skóre, průběhu i konci hry.
Ostatní pravidla,1–4 hráči a jména, EN zvuk, krátká čeština, načasování,
šedá místa, sbírky, filtry i opakování zůstávají stejné. Data a média beze změny.
Starší32kartová partie se automaticky nemaže ani neobnovuje v novém formátu;
nová partie ji nahradí až po stávajícím potvrzení.

Rozhodnutí: Míla zadal „Předělej to prosím na6x4 jinak vše zůstane stejné“
a poté „Po dokončení prosím p+n.“ Publikace přes registrovanou centrální
roli Terra. Předchozí32kartová verze3df0ffd5 již skutečně vydaná; původní
job3e880e4e01c3cd2fba5c7baa0df1c7ba se neopakuje. Vazba TVBCP zůstává
architektura_komunikace_samantha.txt, nový EN TVBCP se nezakládá.

Další krok: Dokončit programovou doménovou bránu, lokální commit a schválené
p+n přes submit_release(wait=True). Autorita přesného headu, konečné brány,
publikační účtenky a veřejných hashů je private/vocabulary_en_memory24_20261120/
completion.json; tento zápis sám nepotvrzuje budoucí vydání. Během vydání
se main nemění; nejistý výsledek ověřit u stejného jobu, znovu neposílat.

Navrhované další kroky: Mílova přejímka skutečné výuky a fyzického telefonu.
Technický důkaz:14 herních JS scénářů PASS včetně24 míst,12 dvojic,
nezměněného střídání/skóre a bezpečného přechodu ze staré partie. Nativní
Safari Mac skutečně ukázalo6×4, čísla1–24, průběh0 z12 a obě skóre dole.
Finální doménová brána v gate.log. Fyzická iPhone přejímka zůstává otevřená.

## 2026-11-20 13:08 CET — Pexeso pro děti, 32 číslovaných míst a 1–4 hráči

Hotovo: Místně zapojená samostatná část Pexeso.16 různých významů každý
dvakrát,32 pevných číslovaných rubů, na PC8×4 a na úzkém displeji4×8.
1–4 krátká jména, aktivní hráč, sbírky a skóre po dvojicích. Shoda nechá
hráče pokračovat a dvě šedá prázdná místa; neshoda střídá hráče. EN MP3,
česká nápověda2 s, porovnání po dočtení, zelená shoda, konec/remíza,
rozbalení získaných obrázků a opakování stejné či nové zásoby. Filtry témat,
A–D, obtížných a posledních N. Kontrola záměn v celé šestnáctce včetně
stejných náhledových hashů; zvuk a obrázky zůstávají stávající.

Rozhodnutí: Míla schválil celý Vocabulary_EN_Pexeso_navrh_2026-11-20.txt
slovy „SUPER! Souhlas. Zahaj prosím vývoj.“ Jména a rozehraná partie jsou
pouze v sessionStorage tohoto panelu, bez síťového zápisu a bez změn A–D.
Obnovení zachová dokončené tahy a nabídne ruční pokračování bez autoplay.
Tento nový vývoj nepovoluje nové p+n. Samostatný EN TVBCP není založen;
zachovaná vazba na architektura_komunikace_samantha.txt.

Další krok: Dokončit programovou doménovou bránu a jediný lokální commit.
Přesný konečný head/bránu určuje private/vocabulary_en_memory_20261120/
completion.json. Následně Mílova přejímka a samostatný pokyn k p+n přes Terru.

Navrhované další kroky: Vyzkoušet skutečnou výuku/projektor a fyzický telefon.
Větší plány a zadávání čísla klávesnicí zůstávají případným navazujícím krokem.

Technický důkaz:13 nových herních scénářů skutečného JS modulu PASS; celá
původní a rozšířená Node sada108 PASS před posledním drobným vizuálním
zpřesněním. Finální brána ověří přesné konečné zdroje včetně všech scénářů.
Safari Mac:4 jména,32 míst8×4, EN/krátká CZ, neshoda/střídání a obnova
správného hráče; celý plán i skóre ve skutečném okně.7/7 místních HTTP
souborů přesných.531 aktivních karet a média beze změny.17 předem existujících
nesouvisejících kopií s „2“ zachovaných; do našeho commitu nepatří.
Fyzická iPhone přejímka otevřená. Žádné nové ilustrace/TTS/push/deploy.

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

# VocabularyEN web: obrazové kartičky pro opakování slovíček

## 2026-11-17 13:42 CET — Obrazové pojmy pro všechny aktivní anglické věty

Hotovo: Všech512 aktivních vět má1–5 významově zkontrolovaných vazeb na
stávající anglické karty; celkem1255 vazeb. Původních20 pilotních záznamů je
přesně zachovaných. Větná fáze ukazuje obrázky s EN názvy, slovní fáze vrací
původní velkou kartu. Nové obrázky, zvuk ani produkční JavaScript nevznikly.
Rozhodnutí: Míla schválil rozšíření EN analogicky k rozpracované italštině.
Každá vazba drží konkrétní význam a tvar ve větě; nevyplňuje se všech5 míst
za cenu nesprávného významu. Export nově vyžaduje pokrytí všech aktivních vět.
Další krok: Samostatně autorizované p+n úplné mapy; přesný lokální checkpoint
určuje data/private/vocabulary_en_sentence_pictures_full_20261117/completion.json.
Navrhované další kroky: Mílova obsahová a akustická přejímka na telefonu.
Technický důkaz:28 cílených Python testů PASS včetně skutečných JS scénářů
aplikace, přesného exportu, obrázků, zachování20 pilotů a rozlišení homonym.
Konečnou programovou doménovou bránu a commit dokládá completion.json;
bez tohoto důkazu se netvrdí úspěch brány ani publikace. IT práce v Datově
worktree není změněná. Samostatný EN TVBCP není dohodnutý; vazbou zůstává
stávající architektura_komunikace_samantha.txt.

Předchozí pilot je již veřejně vydaný jako d4c986ec: Luna jobca67f330
completed, push i Pages confirmed,44/44 veřejných souborů přesných. Doklad:
data/private/vocabulary_en_sentence_pictures_release_20261117/completion.json.
Starší odstavce o čekajícím vydání pilotu níže jsou historické. Tato nová
úplná mapa je zatím místní; fyzická přejímka telefonu zůstává otevřená.

Aktuální krok 2026-11-17 11:00 CET: místně pilot20 obrazových vět,51 vazeb na35
existujících karet. Max5 EN popisků nad EN/CZ větou v kontinuální smyčce,
potom původní velká slovní karta. Bez nových médií a změn A–D. Safari Mac
ověřeno; finální brána/checkpoint v private completion.json. P+n a servis
Cockpitu Míla nyní nechal Willovi, zde žádný release/restart/retry.
Kanonický handoff project-vocabulary-en.md a report vocabulary_en_sentence_pictures_20261117.md.



## Aktuální autorský vstup a tělo — 2026-11-15 08:27 CET

Pravidlo uložené před implementací; interní jednotný náhled/příprava/zařazení
pro jednotlivé položky i dávky. Skutečná dávka10 částí těla ven-0443 ažven-0452.
452 záznamů/442 aktivních,18 témat,9 nových ilustrací/1 převzatá/40MP3.
90 Python včetně56 Node PASS; plná brána3936 PASS /1017,426s unit část,31 SKIP;82/82 finálních zdrojů shodných. Původních442 karet a2568
médií beze změny. Podrobně reports/vocabulary_en_authoring_body_20261115.md.
Nový obsah je místní; poslední doložené vydání významů e780fe98 podle handoffu.



## Aktuální veřejný stav — 2026-11-14 22:23 CET

Obsahová revize:442 záznamů,432 aktivních,17 nových významových karet,
19 uzavřených redakčních kontrol. Osm ilustrací a73 MP3. Původních425 UID,
18 témat a osobní výběry zachované.36 cílených Python včetně55 Node PASS;
plná brána3920 PASS /706,416s unit část,31 SKIP;107/107 finálních zdrojů a médií shodných. Nový report: reports/vocabulary_en_meaning_cards_20261114.md.
Produkcee780fe98: Terra Pages p+n confirmed,3920 PASS;100 veřejných
souborů přesně shodných. Fyzická přejímka telefonu zůstává otevřená.

## Publikační vazba a věty — 2026-11-13 12:58 CET

- Míla zadal další krok. Místně doplněný projekt `project-vocabulary-en`
  s deklarovaným cílem github_pages a cestou `vocabulary-en/`. Používá
  stávající publisher; žádný fallback přes MMTX ani Cockpit restart.
- Katalog má 34 proudů. Nový záznam sám neotevírá soukromé vlákno, nevytváří
  workspace ani TVBCP. Nový kanonický handoff je
  `handoffs/workstreams/project-vocabulary-en.md`; podrobná historie galerie
  zůstává v původním handoffu v1. TVBCP není založený a Cockpit checkpoint
  tohoto nového proudu zatím není připravený.
- Každá z 425 karet má Sentence i SentenceT, přesně převzaté do sentenceEn
  a sentenceCz. Zobrazí se po odhalení odpovědi. Existujících 845 MP3
  obsahuje slovíčka/překlady, nikoli celé věty. Nové nahrávky nevznikly.
- Cílené ověření: 244 testů PASS / 24,880 s, včetně 18 Node scénářů. Plná brána:
  PASS — 3688 testů / 631,512 s, 5 SKIP, 0 failures/errors. Slovníček ani galerie se tímto krokem nemění.
- Main má 18 jiných commitů a Data tři vlastní před tímto krokem. Cizí změny
  zůstávají zachované; integraci musí převzít vlastník main se servisním
  rozhodnutím. Novou vazbu musí před Pages p+n znát i serverový runtime.
- Další krok: servisní rozhodnutí pro integraci divergentní větve podle
  předání; pak ověřit spojený kód, načíst serverovou vazbu a samostatné p+n.

## Mílova přejímka místní galerie — 2026-11-13

- 2026-11-13 12:41 CET: po odkazu na místní Mac náhled a pěti bodech přejímky Míla
  přijal ovládání galerie a výslovně zadal pokračovat.
- Místní uživatelská přejímka je přijatá. Fyzický iPhone a veřejná publikace
  zůstávají samostatné; tento souhlas nepředstírá poslech všech 845 MP3.
- Finální plná brána PASS — 3685 testů / 566,387 s, 5 SKIP, 0 failures/errors.
  71 cílených SDK/galerie testů PASS / 22,124 s. Příčinou byl krátký RPC limit
  chybně aplikovaný také na inicializaci. Testy nyní inicializují s původní
  standardní 3s mezí a potom měří operaci původními 0,5–0,6 s. Produkční SDK
  adaptér ani provoz se nemění; žádný retry ani modelová inference.
- Finální zdroje 12/12 a náhledy 384/384 odpovídají manifestu; původní CSV
  a audio manifest jsou shodné. Log: vocabulary_en_sdk_phase_full_gate_20261113.log.
- Další krok: samostatně rozhodnout integraci/vydání a fyzický iPhone. Před
  vydáním ověřit přesnou registrovanou vazbu Vocabulary EN na publisher.

## Galerie v1 — místní implementace 2026-11-13 10:53 CET

- Hotová místní galerie **425 karet / 18 skupin** podle schválené přílohy.
  Výchozí Téma, české ovládání, popisky EN/CZ, hledání bez diakritiky, doporučené
  i abecední řazení; širší obrazovka až 8 sloupců, telefon výchozí 2 sloupce.
- Více témat je NEBO, zdroj Benji/slovní druh/náročnost/výběr L nebo HT tvoří
  průnik. Jedna karta je v galerii právě jednou. Náročnost je redakční návrh.
- Velká karta zachovává pořadí galerie a odhalení odpovědi/věty/MP3. Předchozí,
  Další, hranice skupin a konec výběru; náhodné kolo pouze explicitně, bez
  opakování. Návrat nahoře i dole, Escape a browser Zpět; fokus i zvýraznění
  poslední učené miniatury. Obnova karty i galerie zachová původní posloupnost.
- Trvalé UID i dosavadní číselné audio ID jsou v samostatném katalogu;
  desktopové CSV se neměnilo. Neznámý/duplicitní význam export zastaví.
- **384 náhledů, 7,883,044 B**, delší strana nejvýše 384 px, původní média
  zachovaná. Všechna dosavadní pole původních 425 karet obsahově beze změny.
- Galerii vlastní gallery.js/model.js/gallery.css; původní sdílené app.js a
  styles.css jsou beze změny kvůli Vocabulary EN83.
- Ověření: 21 cílených Python testů, v nich 17 Node scénářů skutečného
  controlleru a 10 relevantních starších exportních kontrol. Nativní Safari:
  galerie → cat/cow/crocodile → browser Zpět na krokodýla, úzké 2sloupcové
  zobrazení se zvětšením, odhalení a spodní návrat; původní zoom/okno obnovené.
- Historická brána před opravou SDK (nahrazená finální zelenou výše): NEZELENÁ: 3685 testů / 910,695 s, 5 SKIP; 1 chyba registru (opravena), 2 SDK startup timeouty. Následně 36 cílených kontrol: 35 OK, 1 SDK inicializace s limitem 0,5 s stále ERROR.
- Pět dalších starších MMTX snapshot auditů selhává také na nezměněných HEAD
  zdrojích: nová hesla v dialozích a starý počet mapování. Původní testy ani
  jejich očekávání se nepřepisovaly; samostatně řešit případný obsahový audit.
- Aktuální handoff: `handoffs/vocabulary_en_gallery_v1_2026_11_13.md`.
  Autorský postup: `VocabularyEN/GALLERY_AUTHORING.txt`.
- Tehdejší další krok: Mílova přejímka místního návrhu (nyní přijatá) a samostatné rozhodnutí o vydání.
  Fyzický iPhone, poslech všech MP3 a publikace tím nejsou doložené. Jde o
  samostatný terminálový projekt; nový TVBCP ani proud v Cockpitu nevznikl.

## Galerie v1 — schválená rozhodnutí 2026-11-13

- Míla schválil výchozí galerii a základní pohled **Téma** se stručným českým
  ovládáním. **Další** sleduje pořadí galerie; náhodně pouze po výslovné volbě.
- Mobilní výchozí rozložení: větší dlaždice ve **dvou sloupcích**.
- Příloha návrhu: **425 karet / 18 skupin**, schválená jako výchozí mapa.
  Víceznačnosti se při redakci ověřují podle konkrétního významu, věty a obrázku.
- Podrobný podklad v Downloads:
  `Vocabulary_EN_okruhy_a_obrazova_galerie_navrh_2026-11-12.txt`; obsahuje
  schválení z 13. 11., rozbor filtrů, všech 425 karet a přejímací podmínky.
- Další krok: místní první verze — metadata a stabilní identita karet, galerie
  propojená s velkou kartou a návratem na poslední učenou miniaturu.
- Tento zápis eviduje rozhodnutí; funkční změna ani publikace v něm neproběhly.

## Stav

Vznikl nový malý webový projekt na bázi `VocabularyEN/vocab_trainer_en.py`.

Cílová skupina jsou mentálně postižení studenti, které Míla učí anglická slovíčka.

Původní desktopová aplikace `vocab_trainer_en.py` je bohatá, ale pro tuto skupinu je příliš hustá a textová. Webová verze má být jednodušší: jeden obrázek, jedno slovíčko, velká tlačítka, minimum textu.

Hlavní vytvořené nebo dotčené soubory:

- `VocabularyEN/sync_vocabulary_en_to_docs.py`
- `docs/vocabulary-en/index.html`
- `docs/vocabulary-en/styles.css`
- `docs/vocabulary-en/app.js`
- `docs/data/vocabulary-en.json`
- `docs/assets/vocabulary-en/`
- `Pict/VocabularyEN_missing_nouns_plan.md`
- `Pict/mapping.json`

## Cíl

Cílem je vytvořit jednoduchou webovou learner aplikaci pro opakování anglických slovíček z `VocabularyEN.csv`.

Web nemá být editor slovníku. Má sloužit studentům k procvičování.

Autoring obsahu má zůstat mimo learner web:

1. Míla přidá slovíčko do `VocabularyEN/VocabularyEN.csv`.
2. Přidá obrázek do `Pict/`.
3. Pokud obrázek nemá přímý název podle slovíčka, doplní mapování do `Pict/mapping.json`.
4. Spustí synchronizační skript.
5. Web načte vygenerovaný JSON a obrázky z `docs/`.

## Důležité poznatky

### Co šlo převést z desktopu

Z `vocab_trainer_en.py` je webově dobře přenositelný:

- datový model `EN, CZ, Order, Sentence, SentenceT, L, HT`,
- filtrace slov podle `All / Last / Interval / Not known / HT`,
- náhodné vybírání bez opakování,
- logika mapování obrázků přes `Pict/mapping.json`,
- základní stav `learned` a `hardTraining`,
- hlas přes browser speech nebo později hotová audio data.

### Co nepřenášet 1:1

Do learner webu se nemá přenášet celé desktopové UI:

- hustý panel nastavení,
- editor CSV,
- psací režim jako výchozí režim,
- macOS `say`,
- export PNG do Apple Photos,
- příliš rychlý turbo režim.

Pro cílovou skupinu je lepší:

- jeden úkol na obrazovce,
- velký obrázek,
- velké tlačítko pro přehrání,
- 2–4 velké odpovědi nebo jednoduché odhalení odpovědi,
- minimum checkboxů a vysvětlovacího textu.

## Rozhodnutí

### Sync skript

Vznikl skript:

```text
VocabularyEN/sync_vocabulary_en_to_docs.py
```

Co dělá:

- načte `VocabularyEN/VocabularyEN.csv`,
- použije stejnou nebo obdobnou logiku výběru obrázků jako desktopová aplikace,
- zkopíruje použité obrázky do `docs/assets/vocabulary-en/`,
- vygeneruje manifest `docs/data/vocabulary-en.json`.

Spuštění:

```bash
python3 VocabularyEN/sync_vocabulary_en_to_docs.py
```

Volitelně umí zapisovat i do dalšího web rootu:

```bash
python3 VocabularyEN/sync_vocabulary_en_to_docs.py \
  --extra-output-root MatysekANJ/web_mmtx
```

Ověření při vzniku:

```bash
python3 -m py_compile VocabularyEN/sync_vocabulary_en_to_docs.py
python3 VocabularyEN/sync_vocabulary_en_to_docs.py
```

Výsledek tehdy:

- 152 položek v JSON,
- 63 zkopírovaných unikátních obrázků,
- JSON obsahuje mimo jiné `learned`, `hardTraining`, `sentenceEn`, `sentenceCz`, `image`, `imageSource`.

### Webová stránka

Vznikla první learner stránka:

- `docs/vocabulary-en/index.html`
- `docs/vocabulary-en/styles.css`
- `docs/vocabulary-en/app.js`

Stránka:

- načítá `docs/data/vocabulary-en.json`,
- ukazuje velký obrázek,
- podporuje režim CZ -> EN a EN -> CZ,
- má akce `Nové slovo`, `Ukaž odpověď`,
- umí přehrát zadání i odpověď přes browser speech,
- ukládá `Umím` a `Těžké` do `localStorage`,
- není editor obsahu.

Lokální spuštění:

```bash
python3 -m http.server 8811 -d docs
```

URL:

```text
http://127.0.0.1:8811/vocabulary-en/
```

### Úprava hlavičky

Po prvním náhledu byla stránka vizuálně upravena:

- nadpis je jen `Obrazkove karticky EN`,
- odstraněn text pro opakovani slovicek,
- odstraněn vysvětlující šedý text,
- hlavička byla zmenšena na výšku,
- font nadpisu byl mírně zmenšen, aby držel v jedné řádce.

### Obrázky a fallbacky

Analýza ukázala, že některá podstatná jména a noun-like fráze padají do obecných fallbacků typu `proverbs`, `others`, `man`, `preposition`, `woman`.

Dobří kandidáti na dokreslení obrázků:

- airport
- animal
- baby elephant
- bus station
- cat
- cow
- crocodile
- doctor
- document
- duck
- elephant
- eyes
- field
- film
- giraffe
- goat
- horse
- lake / pond
- lion
- monkey
- name
- office
- popcorn
- rabbit
- rhino
- teacher
- ticket
- zebra
- orange
- pound

Sporné, ale možné:

- cook
- drawing
- English
- help
- something

Vznikl plánovací soubor:

- `Pict/VocabularyEN_missing_nouns_plan.md`

Obsahuje doporučené názvy souborů do `Pict/`.

Byly také doplněny návrhy mapování do:

- `Pict/mapping.json`

Příklad workflow:

- `Pict/bus_station.png`
- a v `mapping.json` mapování pro:
  - `bus station`
  - `autobusové nádraží`
  - `autobusove nadrazi`

Po přidání nových obrázků je potřeba spustit:

```bash
python3 VocabularyEN/sync_vocabulary_en_to_docs.py
```

## Otevřené otázky

- Přidat druhý režim s 2–4 obrázkovými možnostmi místo pouhého odhalení odpovědi.
- Rozhodnout, zda bude stránka napojená z hlavního webového rozcestníku.
- Zlepšit heuristiku výběru obrázků, aby podstatná jména nepadala do obecných fallbacků.
- Po dokreslení obrázků znovu spustit sync a zkontrolovat, kolik položek ještě padá do fallbacku.
- Rozhodnout, zda pro některé slovníkové položky vytvořit hotové audio soubory místo browser speech.
- Později zvážit backend, pokud bude potřeba editace obsahu přes web.

## Další kroky pro Codex

Před prací na tomto projektu číst:

- `VocabularyEN/vocab_trainer_en.py`
- `VocabularyEN/sync_vocabulary_en_to_docs.py`
- `VocabularyEN/VocabularyEN.csv`
- `Pict/mapping.json`
- `Pict/VocabularyEN_missing_nouns_plan.md`
- `docs/vocabulary-en/index.html`
- `docs/vocabulary-en/styles.css`
- `docs/vocabulary-en/app.js`
- tento memory soubor

Pravidla:

- Neudělat z learner webu editor obsahu.
- Autoring dál držet v CSV, `Pict/` a `mapping.json`.
- Po změně CSV nebo obrázků spustit sync skript.
- Nezapisovat z prohlížeče přímo do CSV bez backendu.
- Pro cílovou skupinu držet UI velmi jednoduché.
- Při změně webu testovat přes lokální HTTP server nad `docs/`.
- Při git operacích nepoužívat slepě `git add .`, protože v repozitáři bývá hodně rozpracovaných souborů.

## Okruh Benji z MMTX - 2026-08-25

- Všech 120 položek importovaných z MMTX, tedy pořadí 187 až 306, má v poli
  `WS` přidanou hodnotu `Benji`.
- Původní okruhy zůstávají zachované. Více okruhů se v CSV odděluje znakem `|`,
  například `Actions|Benji`.
- Web vytváří seznam okruhů dynamicky z manifestu, proto nebyla potřebná změna
  HTML ani JavaScriptu. Po synchronizaci nabízí checkbox `Benji` a jeho filtr
  obsahuje právě 120 nových položek.
- Budoucí import přes `import_mmtx_vocabulary.py` přidá `Benji` automaticky.
- Pro bezpečné doplnění existujících importovaných řádků slouží
  `tag_mmtx_benji_word_set.py`; bez `--apply` pouze audituje.
- Webový export se obnovuje příkazem:

```bash
python3 VocabularyEN/sync_vocabulary_en_to_docs.py --preserve-extra-assets
```

## Oprava výslovnosti cat — 2026-09-05 21:40 CEST

- Hotovo: pro `cat` (Order 20) je připravená MP3 hlasu Jenny. Text kartičky,
  české audio i ostatních 305 položek zůstaly stejné.
- Rozhodnutí: generátor má úzkou hlasovou výjimku pro anglické `cat`, takže
  další sestavení opravu zachová. Nový hlas mění adresu MP3 a obchází cache
  původní nahrávky. Staré soubory se nemažou.
- Další krok: push a samostatná publikace GitHub Pages, potom poslech na
  cílovém zařízení. Oprava zatím není doložená na veřejném webu.
- Technický důkaz: veřejná původní MP3 byla bajtově shodná s lokální;
  automatický anglický přepis původního Aria audia vrátil `Kate.`, nového
  Jenny audia `Cat.`. Jde o strojovou kontrolu, nikoli lidský poslech.
  Cílené audio testy prošly 11/11, knihovna má 608 aktivních MP3 pro 306 slov.

## Too a opakování karet — 2026-09-05 22:03 CEST

- Hotovo: odstraněná položka `me too` / `já také`, zachované samostatné
  `too` / `také`. Aktuálně 305 položek, z toho 119 Benji, a 606 aktivních
  MP3. Import z MMTX má výslovnou výjimku, aby frázi znovu nepřidal.
- Rozhodnutí: respektovat stávající průběžné číslování CSV a exportu;
  po odstraněném pořadí 274 se další položky posunuly o jedna. Všechen
  ostatní obsah včetně L/HT, obrázků a zvuků je zachován. Dvě pořadí v
  lokálním hlasovém castingu jsou tomu přizpůsobená.
- Hotovo: přepnutí CZ→EN / EN→CZ už nemaže historii karet. Počítadlo
  ukazuje skutečně dosud nezobrazené karty a na konci nulu; zpráva oznamuje
  dokončení sady. První karta dalšího kola není poslední kartou minulého
  kola, pokud sada obsahuje více než jednu položku.
- Logika: losuje se rovnoměrně mezi dosud nezobrazenými ID. Změna filtru
  nebo okruhů zahajuje novou sadu; obnovení stránky zahajuje novou relaci.
  Různá ID mohou mít shodný text kvůli jinému významu, například
  `orange` = pomeranč / oranžový; tyto legitimní karty zůstávají oddělené.
- Technický důkaz: chyba resetu směrem reprodukována před opravou. Po
  opravě 4 JavaScript testy včetně tří celých kol nad 305 kartami a změn
  směru, 11 audio testů a 13 importních/mapovacích testů OK. Statická
  brána a místní HTTP kontrola OK; Browser bridge nebyl dostupný, proto
  ruční proklik není doložen. Žádná MP3 ani obrázek se nemazaly.
- Další krok: push a publikace Pages, potom ruční zkouška. Předchozí
  oprava `cat` byla zveřejněna z commitu `cc0b2b6`, ověřena veřejným
  manifestem a shodou MP3; aktuální změny zatím veřejně ověřené nejsou.

## Audit MMTX a doplnění dialogů — 2026-09-05 22:42 CEST

- Hotovo: porovnané historické slovníčky i anglické dialogy všech dostupných
  scén, školy, barev a obou narozenin. Devět zdrojů je shodných s veřejným
  MMTX. Doplněno 120 základních hesel s CZ, Sentence, SentenceT a Benji.
- Stav: 425 karet, 239 Benji, 845 aktivních MP3. Všech původních 305 řádků
  zůstalo bajtově zachováno; me too ani jména postav se nevrátily.
- Rozhodnutí: slovní tvary převádět explicitně na základní hesla; nové
  překlady a věty jsou v mmtx_dialogue_supplement.csv. Import nyní rozpozná
  i chybějící slovní zásobu v dialogu bez vlastního slovníčkového panelu.
- Rizika: 49 nových hesel používá obecné ilustrace. Audit není kontrolou
  všech významů každého slova; původní překlady se nepřepisovaly.
- Technický důkaz: následný import 0 chybějících hesel; 15 importních,
  11 audio a 4 JavaScript testy OK; statická brána OK. Všech 239 nových MP3
  se dekóduje bez chyby. Přepis vzorků bridge, brown, birthday a stream
  odpovídá heslům. Výslovnost všech nahrávek lidským poslechem ověřená není.
- Další krok: push a publikace Pages, pak ruční zkouška. Přehled v
  reports/vocabulary_en_mmtx_audit_2026_09_05.md. Předchozí úprava too a
  losování byla už zveřejněna z commitu 10f7e6a; toto doplnění zatím není.

## Ilustrace k dialogům — 2026-09-06 00:07 CEST

- Hotovo: dokončeno 49/49 nových ilustrací v pracovní dávce
  PictNew/generated/20260905_en_dialogue_batch001/. Obnova našla 47 hotových
  souborů; generovaly se pouze wide a wish přes vestavěný image_gen.
- Ověření: dekódování 49 WebP, SHA-256, 49 odkazů a úplné české významy
  i oba jazyky vět v review.html. Největší finální obrázek má 297 090 B.
  Pět větších původních WebP je zachováno v originals; finální kopie
  splňují limit 300 kB. Číslovky 10/11/12 vizuálně souhlasí.
- Rozhodnutí: jde o kandidátní sadu ke schválení. Pict, mapping a produkční
  web se tímto krokem nemění. Členy a zájmena vyžadují kontext věty.
- Další krok: Mílova kontrola review.html, poté potvrzené začlenění podle
  vocabulary_image_generation_workflow.md. Handoff:
  vocabulary_en_49_images_review_2026_09_06.md.

## Schválené obrázky v aplikaci — 2026-09-06 00:15 CEST

- Míla schválil 49 ilustrací a zadal p+n. Sada je zkopírována do Pict
  a docs; přesné názvy umožňují přímé přiřazení bez změny mappingu.
- Změnilo se pouze 49 očekávaných obrázkových vazeb. Všech 425 karet
  má platnou obrázkovou vazbu: 361 přímých přiřazení a 64 přes mapping.
- Kontrolní součty 49 exportovaných obrázků odpovídají schválené sadě.
  Věty, překlady, Benji a ostatní data karet zůstaly stejné; audio audit
  845 MP3 / 850 odkazů je v pořádku. Prošlo 15 importních/mapovacích
  a čtyři JavaScript testy.
- Dokončeno 2026-09-06 00:24 CEST: úplná brána 1518/1518, push a Pages
  z d22f25a4; run 33995717491 a deployment 6286494824 jsou success.
  Veřejný manifest, app.js, audio manifest a všech 49 WebP jsou ověřeny
  kontrolními součty. Původní sdílený obrázek man pro brother/son/he zůstává.
  Důkaz: reports/vocabulary_en_images_publish_2026_09_06.json a handoff
  vocabulary_en_49_images_review_2026_09_06.md. Další krok je běžné používání.

## Zdroj

Souhrn ChatGPT/Codex konverzace k převodu části `vocab_trainer_en.py` do jednoduché webové learner aplikace pro mentálně postižené studenty, vytvoření sync skriptu `VocabularyEN -> docs`, prvního webového MVP, zmenšení hlavičky a přípravě seznamu chybějících obrázků v `Pict/`.

Doplnění ověření: povolená cesta vocabulary-en/ je zapsaná také přímo
v publisheru mmtx_pages_deploy.py. Cílený průchod používá skutečný publisher
s injektovaným fake runnerem a HTTP fetcherem, pro nové i již hotové nasazení.
První rozběhnutá plná brána byla kvůli tomuto doplnění zastavená; není
vydávána za finální výsledek. Finální log má příponu full_gate_final.

Finální ověření: PASS — 3688 testů / 631,512 s, 5 SKIP, 0 failures/errors. Všech 12 zmrazených
zdrojů/testů je po bráně shodných. Z původního galerijního manifestu se změnily
pouze dva záměrně rozšířené testy; zbývajících 10 zdrojů, všech 384 náhledů,
CSV a audio manifest zůstávají shodné. Přímý publisher: 67 testů PASS / 6,026 s.
Log: vocabulary_en_publication_binding_full_gate_final_20261113.log
SHA-256: 57d9997b4d3b863a7b7c36fac7c96ced8e7c51185b893ae31fbf5897f09292c6


### 2026-11-13 13:22 CET — Schválená integrace čtyř Datových commitů

Hotovo: Připravený integrační kandidát nad main9857d2e6 spojuje HA-06,
galerii Vocabulary EN, testovou SDK opravu a přesnou Pages registraci.
77 souborů změněných pouze na main zůstává bajtově shodných; konfliktní
registry zachovávají Willovy záznamy a doplňují Datovy. Původní worktree
Data zůstává čistý na 9f113231; integrační výsledek je připravený k převzetí
na main. Skutečné převzetí potvrzuje závěrečná účtenka v Downloads.

Rozhodnutí: Míla schválil všechny Datovy commity a určil nechat Willovy
stranou. Integrace zachová historii main i schválené f95734f5, 9b584b95,
2f16cf66 a 9f113231. Žádný push, nasazení nebo služba tím nejsou povolené.

Další krok: Samostatně rozhodnout o případném publikačním rozsahu.
Závěrečná účtenka uvádí merge SHA a skutečné fast-forward převzetí na main;
Willovy čekající commity se tímto souhlasem nepublikují.

Navrhované další kroky: Samostatné publikování Vocabulary EN vyžaduje vlastní
schválené p+n a serverově načtenou novou vazbu. Fyzický iPhone a případné
nahrávky vět zůstávají otevřené. Žádný nový Vocabulary EN TVBCP nevznikl.

Technický důkaz: 105 cílených kontrol PASS / 22,338 s; plná integrační brána
PASS: 3823 testů / 580,485 s, 8 SKIP; 3 SDK schema kontroly následně PASS / 0,376 s, zbývá 5 původních SKIP. Zachovaný originální main i Datovy soubory,
žádný reset/rebase/force push. Privátní source manifest a porovnání 77 souborů
jsou v data/private/vocabulary_en_integration_20261113/ integračního worktree.

Rozsah souhlasu k další fázi: Míla schválil čtyři Datovy commity a požádal
nechat Willovy stranou. Toto není souhlas s celým čekajícím GitHub balíčkem.
Běžné p+n audituje celý rozsah origin/main..main, takže se v této etapě
nespouští. Před zveřejněním je potřeba samostatně určit a schválit jeho rozsah.

Finální důkaz integrace: PASS: 3823 testů / 580,485 s, 8 SKIP; 3 SDK schema kontroly následně PASS / 0,376 s, zbývá 5 původních SKIP. Všech 40 zmrazených zdrojů/testů/dat
zůstává shodných. Produkční recovery kód ani jeho testy nebyly měněné; první
chybu způsobilo pouze vlastní pomocné .venv. Zkratka je zachovaná privátně,
nový místní kořen je skutečný adresář se stejnými dependency referencemi.
Tři schématové fixture odkazy byly doplněné, jejich přesné testy prošly;
žádný z přeskočených schema testů není vydávaný za provedený plnou branou.
Logy: data_integration_full_gate_final_20261113.log a
data_integration_sdk_schema_final_20261113.log. SHA-256 plné brány:
747854656af7205e4c217866b1976b2bc67772c0862abea23f3c9a99f196e6fb


## 2026-11-13 15:04 CET — Oprava servisního nalezení Node před společným p+n

Hotovo: Regresní test galerie používá stejné nalezení Node jako kanonická
brána. Funguje také při minimálním launchd PATH, bez změny systémového PATH,
instalace či přeskočení testu. Galerie a její produkční data se nemění.

Rozhodnutí: Míla výslovně schválil p+n všech čekajících commitů; tím je
překonané předchozí omezení publikace pouze na Datovy commity. Nejprve
společný runtime, následně vlastní registrovaný Pages cíl Vocabulary EN.
Nový TVBCP se nezakládá.

Další krok: Commit opravy, zarovnání čistých profilů a nové registrované
p+n opraveného headu. Původní nejisté vydání se neopakuje.
Navrhované další kroky: Po potvrzeném nasazení fyzická iPhone přejímka.

Technický důkaz: Původní účtenka a843815b941d7872bcc6e69bea341829 skončila
attention; 3823 testů / 53 skip / 1 error: FileNotFoundError node v novém
galerijním testu. Brána skončila před _push_exact_head; živý GitHub dál
fb062e34, main498ba91a o12 commitů napřed, žádné nasazení. Oprava:29 testů
PASS/13,193s s PATH=/usr/bin:/bin:/usr/sbin:/sbin, včetně skutečných Node
scénářů; rychlá statická brána PASS. Původní důkaz zachovaný v
logs/all_commits_failed_gate_20261113.log a all_commits_runtime_release_20261113.log.


## 2026-11-13 15:55 CET — Procvičování vět a potvrzené vydání galerie

Hotovo: Na velké kartě je přepínač Slovíčko / Věta. Celé věty jdou
procvičovat CZ → EN i EN → CZ, odhalení ukáže obě jazykové verze. Další
sleduje galerii a návrat zvýrazní poslední miniaturu. Volba přežije historii,
obnovu i pokračování; výchozí režim a staré odkazy zůstávají slovíčkové.

Rozhodnutí: Pokračování navazuje na Mílův dřívější požadavek na věty; nové
placené audio se nevytváří. Zvuk v režimu Věta má jasný popisek Slovíčko;
aplikace nehodnotí správnost ani výslovnost. Nový TVBCP nebyl dohodnutý.

Další krok: Mílova přejímka vět na telefonu v aktualizovaném soukromém náhledu.
Místní checkpoint odděluje novou funkci od již vydané produkční galerie.
Navrhované další kroky: Mílova přejímka vět na telefonu; poté samostatné
rozhodnutí o integraci a Pages vydání této nové funkce. Nahrávky celých vět
zůstávají možným odděleným krokem.

Technický důkaz: 25 Node scénářů PASS / 16,511 s; 22 cílených Python testů
PASS / 17,653 s (včetně Node a původních exportních kontrol). Nativní Safari
potvrdilo odhalení obou vět, oba směry, skrytou odpověď na další kartě, úzké
zobrazení a návrat na cow se zvýrazněním Tady jsme skončili. Fyzický iPhone
není tímto doložený. Plná brána PASS: 3823 testů / 927,757 s, 5 SKIP,
0 failures/errors. Všech pět zmrazených zdrojů/testů po bráně bajtově shodných;
source_manifest.json a final_verification.json jsou v
data/private/vocabulary_en_sentences_20261113/.

Dnešní živá kontrola navíc potvrzuje už hotové Pages vydání původní galerie:
účtenka 63ea606335ef4e37fe02905091edfcd3, completed/done, deployed=true,
cíl project-vocabulary-en / github_pages, zdroj 0ec447e7949e343991ed9dc5ae99152c8aab9384.
Veřejné index.html/gallery.js/gallery.css/model.js odpovídaly tomuto main
bajtově (HTTP i SHA-256). Starší zápisy o čekající publikaci jsou historické.
Tento nový režim vět zatím součástí Pages není.

Nezávislý soukromý náhled galerie je již vydaný na
https://vocabulary-en-layout-20261113.fairfly9.chatgpt.site
Site appgprj_6af70efd30b081919af279ac1930a3a6; pouze vlastník, žádné rozšíření
přístupu. Původní verze zdroje cf9063615487740bf320739ea376eb246a51d754,
deployment appgdep_6af7101f75a48191ab43e28c7e545deb. Aktualizace vět: zdroj
3b9c65861001db8cff8ec739a0ae2466d507564b, deployment
appgdep_6af72635871c8191931e5289107d6820 succeeded. Nativní Safari ověřilo
na vydaném webu cat a přepnutí Slovíčko → Věta s celým českým zadáním.
Přístup zůstává pouze vlastník; archiv má shodné čtyři soubory rozhraní,
média i data jsou beze změny. Main a běžící Cockpit se tímto krokem nemění.

Finální uzavření 2026-11-13 16:17 CET: plná brána vocabulary_en_sentences_full_gate_20261113.log
SHA-256 d7fe52a48a1dec3927907612b479cb7cf852f6a348602792f7c0c1c2cc3aa962. Soukromý Sites náhled je
vydaný a prokliknutý v nativním Safari; fyzický iPhone čeká. Všechny nové
zdroje/testy jsou shodné s bránou; původní manifest karet a audia beze změny.
Příští krok je Mílova přejímka, poté samostatné rozhodnutí o integraci/p+n.
Žádný nový TVBCP; checkpoint je místní v Datově větvi, nikoli Cockpit checkpoint.


## 2026-11-13 17:06 CET — Schválené předání vlastních commitů Terře p+n

Hotovo: Režim vět z checkpointu 9ef50b2f je začleněný nad již publikovaný
main4e7007ae. Všechny čtyři webové zdroje jsou shodné s vlastní zelenou
branou 3823 / 927,757 s, 5 SKIP, OK. Willův ISBN krok už je na GitHubu
a má dokončenou vlastní účtenku; do nového publikačního rozsahu nevstupuje
jako čekající cizí práce. Jeho nezávislé soubory zůstávají bajtově shodné,
paměťový index zachovává oba záznamy.

Rozhodnutí: Míla výslovně zadal Terra p+n pro vlastní commity. Předání
použije jediný submit_release(wait=True), projekt project-vocabulary-en,
cíl github_pages a centrální schválenou roli release_executor Terra/high.
Žádné nové TVBCP a žádný restart Cockpitu nebo služby Camino.

Další krok: Po integrační kontrole zarovnat čisté profily a předat přesný
nový main registrovanému vykonavateli. Samostatná soukromá účtenka je
autoritou výsledku; tento zápis není tvrzením o budoucí publikaci.
Navrhované další kroky: Po potvrzeném Pages vydání Mílova přejímka na iPhonu.

Technický důkaz: Živý GitHub audit před integrací byl aligned4e7007ae,
0 čekajících commitů. Willova účtenka d4e292cadfbff224094fd22cb4614ccd
completed/done, pushed=true, deployed=true. Původní Datův worktree
zůstává zachovaný a čistý na 9ef50b2f. Přesný merge SHA a konečnou účtenku
p+n doplní bezpečný TXT výsledek v Downloads a privátní release receipt.


## 2026-11-13 18:39 CET — Schválené větné audio, generování a přehrávač

Hotovo: Prvních šest skutečných MP3 vět je vytvořených a dekódovatelných;
Aria pro EN a Vlasta pro CZ, tempo -10 %. Oddělený generátor navazuje
na původní CSV a 425 párů vět. Rozhraní přehrává celé zadání a po odhalení
pouze cílový překlad, v obou směrech. Původní slovíčkový režim zůstává.

Rozhodnutí: Míla výslovně zadal začít větným audiem a po vysvětlení hlasů
a rozsahu 425 EN + 425 CZ řekl „OK, jdeme na to!“. Jde o pokračování
vlastního vývoje, bez nového souhlasu s Pages p+n. Registrovaný Edge TTS
se používá pro veřejné věty; žádný přechod na placené Azure ani nové modely.
Chybějící edge-tts7.3.1 doplněné jen do privátního generačního prostředí.
První lokální pokus skončil před sítí kvůli chybějící knihovně; nebyla
provedená externí syntéza ani opakovaný nejistý požadavek.

Další krok: Dokončit všech 850 nahrávek, ověřit celou sadu i návrat/obnovu
v aplikaci a uložit vlastní checkpoint. Soukromý Sites náhled se aktualizuje
při zachování publika; nové Pages vydání vyžaduje samostatné p+n.
Navrhované další kroky: Mílův poslech vět a fyzická iPhone přejímka.

Technický důkaz: 13 Python testů generátoru/slovníčkového audia PASS /0,187s;
27 Node scénářů PASS /12,087s, včetně ochrany překladu před odhalením,
neshodných vět a zastavení při navigaci. Šest MP3 dekódovaných ffmpeg,
délka 2,06–3,67s; dvě ukázky přehrané afplay. To nenahrazuje lidskou
přejímku přirozenosti a výslovnosti. Trvalý stav běžící dávky je
data/private/vocabulary_en_sentence_audio_20261113/generation.json.

Předchozí režim vět je už produkčně vydaný z9c6cc825; účtenka
1e2d90febc09702a5538f43a75e50228 completed/done, Terra/high, push i
Pages confirmed, plná brána3823/637,9s a šest HTTP/SHA souborů shodných.
Starší zápisy o čekající integraci/publikaci tohoto režimu jsou historické.
Nové větné MP3 tímto předchozím vydáním zahrnuté nebyly.

Doplnění 2026-11-13 18:47 CET: Všech850 MP3 vytvořených, všech850 dekódovaných ffmpeg,
žádné chybějící. Celkem16 445 376B, délky1,872–5,496s. Původní CSV,
JSON425 karet, slovíčkový manifest a845 slovíčkových MP3 bajtově shodné
s původním manifestem. Safari: obě jazyková zadání, odhalený cílový
překlad, přechod na cow, původní slovíčkový zvuk i návrat na poslední
dlaždici. 29 cílených Python testů (včetně27Node scénářů) PASS /12,853s.
Plná brána běží nad13 zmrazenými zdroji/testy/daty; MP3 mají samostatné
otisky v audio_verification.json. Soukromý náhled se aktualizuje.

Soukromý Sites náhled aktualizovaný, audience pouze vlastník:
https://vocabulary-en-layout-20261113.fairfly9.chatgpt.site
Zdroj4eb3854dff55272de031acba563dbc38908cb3db, deployment
appgdep_6af74d752cac8191a325f8c7e4f74b07 succeeded. Archiv ověřený proti
všem850 MP3 i třem změněným JSON/JS souborům. Lokální Safari přehrávání
ověřené; následné otevření vzdáleného náhledu nemohlo být dokončené,
protože se nativní okno Safari souběžně měnilo. Fyzický iPhone čeká.


## 2026-11-13 18:56 CET — Větné audio dokončené a ověřené

Hotovo:425 anglických a425 českých vět mají vlastní nahrávky Aria/Vlasta
při tempu -10 %. Věta přehraje zadání; po odhalení odpovědi lze přehrát
cílový překlad. Původní slovíčka i845 MP3 jsou zachované. Soukromý náhled
je vydaný na stejné adrese a přístupný pouze vlastníkovi.

Rozhodnutí: Dokončený schválený vývoj s externí syntézou přes původní Edge
TTS. Žádné nové placené Azure/modelové volání, žádný nový TVBCP a žádné
PythonMF p+n nebo změna Willova main.

Další krok: Mílův lidský poslech a fyzická iPhone přejímka soukromého náhledu.
Navrhované další kroky: Po přejímce samostatné schválené Pages p+n audia.

Technický důkaz: Plná brána3831 testů /646,379s, 5 SKIP, OK. Dříve29
cílených Python včetně27Node PASS /12,853s. Všech13 zmrazených vstupů
po bráně shodných;850/850 MP3 dekódovaných a beze změny, původní CSV,
karty, slovíčkový manifest a845 MP3 rovněž shodné. Celkem16 445 376B nového
audia; délky1,872–5,496s. Nativní Safari lokálně potvrdilo obě jazyková
zadání, oba cílové překlady, skrytou odpověď po Další, slovíčkový zvuk
a návrat na poslední miniaturu. To není fyzická iPhone ani lidská přejímka.

Soukromý Sites: zdroj4eb3854dff55272de031acba563dbc38908cb3db, deployment
appgdep_6af74d752cac8191a325f8c7e4f74b07 succeeded,850 MP3 a3 změněné
JSON/JS soubory v archivu bajtově ověřené. Pokus o následné zobrazení
vzdálené verze v Safari zastavený při souběžně se měnícím okně; úspěšný
nativní deployment je ověřený a místní browser přehrávání potvrzené.

Log: vocabulary_en_sentence_audio_full_gate_20261113.log
SHA-256:7a55c1ad64af68f438134840913d5fcc12db6917aa1171dd26679e3754baed42
Privátní důkazy: data/private/vocabulary_en_sentence_audio_20261113/.
Scénář v Downloads: Vocabulary_EN_vetne_audio_2026-11-13.txt.


## 2026-11-13 20:54 CET — Poslech anglických slovíček přímo z galerie

Hotovo: Galerie má přepínač Učení / Poslech dostupný i při posouvání.
V Učení klik otevře kartu, v Poslechu přehraje existující anglickou MP3
a zůstane v galerii. Opakovaný klik zvuk zopakuje, jiná dlaždice zastaví
předchozí zvuk. České popisky ani režim vět jazyk poslechu neovlivní.

Rozhodnutí: Míla odsouhlasil návrh jedním klikem v explicitním režimu;
dvojklik se nepoužívá. Výchozí Učení, Poslech platí pro otevřenou stránku
a nepřepisuje uložený učební kontext. Mód se přepíná bez překreslení
dlaždic, posunu, změny filtrů nebo poslední učené karty.

Další krok: Aktualizovat stejný soukromý náhled a dokončit vlastní checkpoint.
Navrhované další kroky: Mílova iPhone přejímka; potom samostatné Pages p+n
obou vlastních kroků, větného audia a poslechu dlaždic.

Technický důkaz: 30 cílených Python testů včetně 34 Node scénářů PASS
/ 14,959 s. Pokrytý EN poslech s CZ popisky a režimem vět, opakování,
zastavení, neměnná historie/scroll/storage/bookmark, chybějící či neshodné
audio, pozdní chyba a návrat k učení. Safari desktop potvrdilo cat/cow
bez otevření karty, CZ popisky a stále dostupný přepínač ve středu galerie.
Pokus o úzké okno skončil noWindowsAvailable; fyzický iPhone není doložený.
Původní CSV, data karet a oba audio manifesty jsou shodné; nové TTS volání
nevzniklo. Nový krok mění pouze UI, bez nové persistence nebo workflow;
ověřuje se cílenou sadou a statickou branou. Předchozí plná brána 3831
patří checkpointu větného audia 3ca7bf0d, nikoli tomuto novému UI.


## 2026-11-13 20:58 CET — Poslech dlaždic dokončený v soukromém náhledu

Hotovo: Přepínač Učení / Poslech je dostupný i uprostřed dlouhé galerie.
Kliknutí v Poslechu přehraje existující EN slovíčko, v Učení otevře kartu.
Opakování, vystřídání zvuku a neměnný učební bookmark jsou ověřené.
Soukromý náhled obsahuje i předchozí větné audio; původní publikum zachované.

Rozhodnutí: Hotový vlastní terminálový krok, bez nových MP3, modelových
volání, persistence, TVBCP a PythonMF p+n. Cizí main/Will beze změny.

Další krok: Mílova iPhone přejímka přepínače a poslechu v soukromém náhledu.
Navrhované další kroky: Samostatné schválené Pages p+n obou vlastních kroků.

Technický důkaz: 30 cílených Python testů včetně 34 Node scénářů PASS
/14,959s. Safari desktop: cat/cow, opakování, CZ popisky a přepínač při
posunu; žádné otevření velké karty. Úzké okno nebylo dokončené po
noWindowsAvailable, fyzický iPhone čeká. Všechny čtyři zmrazené zdroje/testy
jsou shodné; CSV, data425 karet a oba audio manifesty jsou beze změny.
Log vocabulary_en_gallery_listen_targeted_final_20261113.log
SHA-256:d0f373de623d554609758e7533f62664e4c49fb7c48a1af12ec9e41e63d58b1f

Sites zdroj6592f7771f0f0004163cafd508e20843e63879ca, deployment
appgdep_6af76cd6193081918923335752327ec6 succeeded. Přesně tři změněné
frontend soubory, archiv bajtově shodný, audio se neměnilo.
https://vocabulary-en-layout-20261113.fairfly9.chatgpt.site
Scénář v Downloads: Vocabulary_EN_poslech_dlazdic_2026-11-13.txt.

Závěrečné doladění: hláška v přepínači má min-width:0 a zalamování dlouhých
slov, aby na úzkém displeji nevynucovala vodorovný posuv. Finální Node retest:
34/34 PASS /14,441s. Finální statická brána PASS, soukromá verze obsahuje
tuto stejnou CSS.


## 2026-11-13 23:33 CET — Kandidát pro schválené p+n obou vlastních kroků

Hotovo: V izolovaném integračním worktree jsou spojené vlastní commity
3ca7bf0d (850 větných MP3) a581fbed3 (Poslech/Učení dlaždic) nad main908a6aee.
Všechny vlastní zdroje a média zůstávají bajtově shodné, nezávislé Willovy
soubory také. Jediný konflikt v dodatcích Lessons Learned vyřešen zachováním
celých obou bloků; index zachovává oba proudy. Původní Data zůstává čistý.

Rozhodnutí: Míla zadal „OK, prosím p+n...“ pro navazující dva vlastní kroky.
Předchozí hranice ponechat Willovy commity stranou zůstává platná. Živý
GitHub audit našel originbb05bf8f a jeden cizí nepublikovaný commit908a6aee
(Knihovna: místní miniatury a katalogové žánry). Registrované p+n odesílá
celý origin/main..main; tento cizí commit nelze přeskočit.

Další krok: Po ověření kandidáta samostatně potvrdit, zda lze k odeslání
na GitHub zahrnout i908a6aee, nebo zachovat vlastní rozsah a počkat na jeho
vydání. Do té doby žádný main fast-forward, push, modelové předání ani deploy.
Navrhované další kroky: Schválené Pages vydání Vocabulary EN, potom fyzická
iPhone přejímka; publikace Knihovny do Cockpitu je jiný cíl.

Technický důkaz: Živý audit ready,1 pending cizí commit, poslední runtime
releasebb05bf8f completed/pushed/deployed. Po případném schválení širšího
GitHub rozsahu použít jediný submit_release(wait=True), projekt
project-vocabulary-en, centrálního release_executor a cíl github_pages.
Nový TVBCP nevzniká, běžící Cockpit ani Camino se tímto Pages krokem nenasazují.

Integrační přejímka: 30 cílených Python testů včetně34Node scénářů
PASS /23,001s; statická brána PASS. Kandidát je připravený k rozhodnutí
o přesném GitHub rozsahu, produkce ani main zatím nezměněné.


## 2026-11-13 23:45 CET — Schválený celý čekající GitHub balíček

Hotovo: Integrační kandidát b5a2383a je ověřený, vlastní větné audio
a poslech dlaždic i nezávislé Willovy zdroje jsou zachované.

Rozhodnutí: Na přesný dotaz k cizímu pending908a6aee Míla odpověděl
„Vezmi všechny commity prosím...“. Tím výslovně rozšířil GitHub rozsah
a překonal předchozí omezení ponechat Willův commit stranou. Schválené
jsou vlastní3ca7bf0d+581fbed3, integrační mergeb5a2383a a čekající908a6aee
včetně nutného dokumentačního potvrzení tohoto rozhodnutí. Nasazovaný
cíl zůstává project-vocabulary-en / github_pages. Nejde o nový runtime
deploy Knihovny/Cockpitu ani změnu služby Camino.

Další krok: Převzít ověřenou integraci na čistý main, zarovnat čisté profily
a předat přesný head registrovanému submit_release(wait=True). Role
release_executor se bere z centrálního JSON; očekávaná Terra/high.
Navrhované další kroky: Po potvrzeném Pages vydání fyzická iPhone přejímka.

Technický důkaz: Integrační30 Python testů včetně34Node PASS /23,001s,
statická brána PASS. Předpoklad před převzetím: main908a6aee, originbb05bf8f,
profily zarovnané a žádná aktivní release úloha. Konečný výsledek autoritativně
v privátní release účtence a závěrečném TXT v Downloads; tento zápis
sám budoucí push ani nasazení nepotvrzuje. Nový TVBCP nevzniká.


### 2026-11-14 00:03 CET — Oprava testovacího přípravku před vydáním

Hotovo: Příčina zastaveného vydání je dohledaná. Sedm testů následných
změn e-mailové služby selhalo při pomocném Git commitu, kterému chyběla
syntetická identita. Doplněny stejné lokální parametry -c jako u ostatních
commitů přípravku; produkční kód ani konfigurace Gitu se nemění.

Rozhodnutí: Platí Mílův výslovný souhlas se všemi čekajícími commity včetně
Willova908a6aee; cílem nasazení zůstává pouze Vocabulary EN GitHub Pages.
Předchozí job d8a4ccdf718ec01252b852bf3bb7d1d7 je zachován jako attention.

Další krok: Po cílených testech a statické bráně předat opravený přesný
main registrovanému vykonavateli s novou identitou vydání.

Navrhované další kroky: Dokončit Pages ověření a Mílův poslech na iPhonu.
Bez nového TVBCP; jeho založení nebylo dohodnuté.

Technický důkaz: Původní plná brána3858 testů /731,197s skončila právě
7 chybami ve followup_install, před push. Čerstvý ls-remote potvrdil původní
origin bb05bf8f; publikace nezačala. Původní log zachovaný v soukromém
vocabulary_en_audio_listen_release_20261114_fixture_fix/failed_gate_20261113.log.
Cílená sada30 testů PASS /19,618s a statická brána PASS; vlastní
logs/vocabulary_en_release_fixture_* protokoly. Konečný provozní výsledek patří do privátní účtenky a Downloads.


## 2026-11-14 10:33 CET — Sekundová česká nápověda při poslechu

Hotovo: Kliknutí na dlaždici v Poslechu přehraje původní EN slovíčko
a na1000ms ukáže český popisek. Potom se vrátí původní popisek.
Míla upřesnil zachovat anglický název i v českém směru procvičování;
CZ→EN ani EN→CZ proto jazyk běžného popisku nemění. Stávající samostatný
přepínač popisků EN/CZ zůstává zachovaný. Míla předchozí produkční
slovník i nalezené věty přijal; nejde o novou syntézu nebo úpravu obsahu.

Rozhodnutí: Nový klik obnoví celou sekundu. Jiná dlaždice vrátí předchozí
popisek hned. Změna režimu, filtrů, jazyka popisků, otevření učení
a opuštění stránky krátkou nápovědu ukončí. Poslech nemění bookmark,
historii, filtry ani uložený učební kontext.

Další krok: Samostatné Pages p+n nové české nápovědy. Předchozí souhlas se všemi commity patřil dokončenému
vydání9ab2c87b a nepředstírá publikaci tohoto nového kroku.

Navrhované další kroky: Po schváleném vydání ověřit délku nápovědy na iPhonu.
Nový TVBCP není dohodnutý, proto nevzniká.

Technický důkaz: Nativní Safari v místním náhledu zobrazilo po kliknutí
kočka a následně znovu cat se zvukem, bez otevření karty. Node sada má
37 scénářů PASS /35,520s včetně časování999/1000ms v obou směrech,
opakovaného kliknutí a rušení nápovědy. Statická brána PASS. Finální protokol: vocabulary_en_translation_flash_node_final_20261114.log.
Původní CSV,425 karet, oba audio manifesty, obrázky i MP3 zůstávají beze změny.
Fyzický iPhone a nové produkční vydání tímto krokem nejsou potvrzené.


## 2026-11-14 10:39 CET — Schválené produkční vydání české nápovědy

Hotovo: Izolovaná integrace c372ada6 nad publikovaným main e53dd971.
JS, testy a návod jsou bajtově shodné s37 scénáři PASS. Obě historie
paměťových zápisů jsou zachované, původní média i cizí práce také.

Rozhodnutí: Míla zadal „OK, prosím dej na produkce jestli je to možné...“.
Cíl project-vocabulary-en / github_pages, cesta vocabulary-en/.
Bez runtime nasazení Cockpitu, bez syntézy a bez nového TVBCP.

Další krok: Po bezpečné připravenosti kanonického main a profilů
převzít přesnou integraci a jednou zavolat submit_release(wait=True).

Navrhované další kroky: Fyzická přejímka krátké nápovědy na iPhonu.

Technický důkaz: Při přípravě main e53dd971 odpovídá GitHubu, ale má
cizí rozpracované Vocabulary FR a nezařazený agent_supervisor 2.md.
Živý github-batch-audit: audit_failed; deploy-audit: ready=false.
Cizí obsah se nemění, nezařazuje ani neodkládá. Release nebyl spuštěný.
Konečný výsledek patří do privátní účtenky a Downloads.


## 2026-11-14 10:41 CET — Připravené přesné vydání, čeká rozhodnutí o okolním stavu

Hotovo: Kandidát obsahuje českou nápovědu c372ada6 a aktuální kanonický
main4ad82a7f. Vlastní gallery.js,37scénářový test i návod jsou stále
bajtově shodné s otestovaným checkpointem; cizí FR změny se neupravovaly.

Rozhodnutí: Produkční Vocabulary EN vydání je výslovně schválené.
Nový cizí pending commit4ad82a7f vznikl souběžně a nebyl součástí
předchozího konkrétního publikačního balíčku. Jeho GitHub zahrnutí
vyžaduje potvrdit rozsah. Samotné nasazení zůstává Vocabulary EN Pages.

Další krok: Potvrdit zahrnutí4ad82a7f do GitHub balíčku a zachování
starší nezařazené kopie agent_supervisor 2.md v ignorovaném privátním
archivu. Teprve pak čistý main/profily a registrované p+n.

Navrhované další kroky: Krátká fyzická iPhone přejímka po publikaci.

Technický důkaz: Cizí nezařazený soubor je7777B, SHA-256
08bf3f5c2fa41d235ea9678e978cfe6dce9700863e0dbe8e2bb1b78c17717f12.
Nemá se mazat ani commitovat; navržený archiv zachová přesné bajty.
Živá publikační brána odmítá nečistý main a nezarovnané profily.
Dosud žádný push, modelové předání ani deploy. Konečné provozní důkazy
patří do privátní účtenky a Downloads, nikoli do dalšího pending commitu.


## 2026-11-14 11:07 CET — Společné vydání všech lokálních a Datových commitů

Hotovo: Do společného kandidáta je převzatý celý hotový Datův krok české
sekundové nápovědy při anglickém poslechu. Kód,37Node scénářů a návod jsou
bajtově shodné s Datovým kandidátem9f759706; jeho původní worktree je čistý
a zachovaný. Dnešní již veřejně ověřená sova zůstává bajtově beze změny.

Rozhodnutí: Po dokončení sovy Míla výslovně zadal nasadit všechny lokální
commity včetně Datových. Tím je potvrzený i dříve čekající společný GitHub
rozsah. Cíl zbývajícího vývoje je project-vocabulary-en / github_pages;
statické Pages obsahují také dnešní sovu. Žádný nový TVBCP nebyl sjednaný.

Další krok: Přesný integrační checkpoint předat jednou registrovanému
submit_release(wait=True), po plné bráně ověřit původní Pages běh i veřejné
gallery.js a dnešní soví audio. Konečný výsledek patří do soukromé účtenky
data/private/all_local_data_release_20261114/release_receipt.json a
public_verification.json; tento přípravný zápis sám nasazení nepotvrzuje.

Navrhované další kroky: Fyzická iPhone přejímka sekundové nápovědy.

Technický důkaz: Integračních11 Python testů včetně Node scénářů PASS /23,964s.
Zdroj před integracíb2bfb8b2, vlastní Datův krokc372ada6, integrační historie
e9cb0f9d+9f759706. Převzetí bez konfliktu; ostatní změny zachované.
Statická brána logs/all_local_data_release_20261114_static.log.


## 2026-11-14 12:35 CET — Místní profily A–D a přenos osobních výběrů

Hotovo: Nastavení nabízí vlastní slovní zásobu A–D, místní PIN4–8 číslic,
výběr jednotlivých slov i celého zobrazeného tématu. V galerii přibylo
Všichni/A/B/C/D, Jen obtížná a Výběr obtížných slov. Osobní výběr
se protíná se stávajícími filtry; všech18 definic témat zůstává stejných.
Věty, poslech, náhodné kolo a návrat do galerie pracují s osobním výběrem.

Rozhodnutí: Míla zvolil ukládání zvlášť v každém prohlížeči a schválil
zálohu/načtení. Bez serveru, účtů a automatické synchronizace zařízení.
PIN chrání úpravy jako místní pojistka; ukládá se pouze náhodná sůl
a PBKDF2-SHA256 hash, nikoli číslice PINu. Záloha obsahuje výběry A–D
bez PINů. Obnova načte do návrhu právě otevřeného uživatele; vyžaduje
Uložit a zachová ostatní uživatele i zdejší PIN. Nový TVBCP není dohodnutý.

Další krok: Přejímka na PC/Android/iPhonu podle scénáře v Downloads. Předchozí publikace české sekundové
nápovědy je na Mílův pokyn odložená; FR commit musí zůstat stranou.
Tento vývoj nepovoluje nové p+n a produkci nemění.

Navrhované další kroky: Mac/PC a fyzický Android/iPhone přejímka podle
Vocabulary_EN_profily_A-D_test_2026-11-14.txt v Downloads, potom
samostatné rozhodnutí o produkčním vydání.

Technický důkaz: Samostatné learners.js a learner-ui.js, známé UID místo
pořadí řádků, záloha validovaná před použitím, žádné cizí HTML.
Ověření read-back zápisu a kontrola původního místního snímku brání
přepsání změn z druhého okna. Poškozené/zakázané úložiště neblokuje
společný slovník a nepřepisuje se prázdnými daty. Pozdní import nesmí
přepsat dalšího uživatele nebo novější ruční úpravy. Safari ukázalo
Přehled/Nastavení/PIN formulář; úplná ruční přejímka byla přerušená
souběžným používáním Safari. Žádná fyzická mobilní přejímka není doložená.
Finální testy a otisky budou v privátním vocabulary_en_learners_20261114/.


Ověření a checkpoint: Plná brána PASS,3831 testů /670,998s unit část,
683,815s celý běh,5 SKIP, bez failures/errors. 48 cílených Node scénářů
PASS /20,384s. Po bráně13/13 zmrazených souborů shodných; následné
změny jen v zápisu výsledků a poučení,8/8 zdrojů aplikace a testů zůstává
shodných s testovaným stavem. Před commitem ještě rychlá statická brána.
Log vocabulary_en_learners_full_gate_20261114.log, SHA-256:
fc8368436ebff87cb506120f46ddfda8b4f246dca1cba9378b92cb4e18be2fa1
Skutečná Git identita se neměnila; syntetická identita byla pouze v env
testovacího procesu kvůli již známému pomocnému Git commitu přípravku.
Privátní verification.json/source_manifest/checkpoint zůstávají autoritou
konkrétního checkpointu. Žádný nový push, deploy ani TVBCP.


## 2026-11-14 13:30 CET — Schválené p+n místních profilů A–D

Hotovo: Přesný vlastní24d26fa5 integrovaný nad publikovaný main5b9dda8e.
Všech8 zdrojů aplikace a testů shodných s checkpointem48 Node PASS
a plnou branou3831 PASS; paměťové konflikty zachovaly oba celé záznamy.

Rozhodnutí: Míla výslovně zadal „Nejprve p+n prosím.“ pro profily A–D.
Cíl project-vocabulary-en / github_pages / vocabulary-en/.
Živý ls-remote potvrdil5b9dda8e; dříve vyloučený FR commit4ad82a7f už
je v GitHub main. Do nového rozsahu se tedy FR ani sova nově nepřidávají.

Další krok: Po kontrole integrace převzít čistý main/profily a předat
přesný nový head jedinému submit_release(wait=True). Nový TVBCP nevzniká.

Navrhované další kroky: Produkční přejímka PC/Android/iPhone podle TXT
v Downloads po potvrzeném Pages vydání.

Technický důkaz: Pouze Vocabulary EN runtime/testy/návod a paměť;
ostatní5b9dda8e soubory zachované. Konečný push, deploy, plná publikační
brána a veřejné otisky patří do privátní účtenky a Downloads.
Běžící Cockpit, Camino a autosave se tímto Pages krokem nenasazují.

Integrační přejímka:30 cílených Python testů včetně48 Node scénářů PASS
/16,834s. Rychlá statická brána PASS.8/8 zdrojů a testů shodných s24d26fa5.
Připravený rozsah proti GitHub5b9dda8e tvoří pouze vlastní checkpoint
a integrační merge. Profily při přípravě čisté a zarovnané s main5b9dda8e.


## 2026-11-14 19:24 CET — Typ učiva, interakce a bezpečné vyřazení

Hotovo: Místně nový filtr Vše / Slovíčka / Interakce / Fráze. Aktivní
nabídka má415 karet:396 slovíček a19 Interakcí. Kategorie Fráze je připravená
pro budoucí celé idiomatické výpovědi, současné schválené položky ji nenaplňují.
Všech18 témat, původních425 identit, obrázky i osobní výběry zůstávají zachované.

Rozhodnutí: Míla schválil rozdělení36 dosavadních výrazů, vyřazení samostatných
větných vzorů a ponechání would like jako slovesného výrazu. Dále zadal vyřadit
běžné pravidelné plurály při existenci jednotného čísla, nepravidelné zachovat.
Dovolil úplné smazání jen pokud nenaruší vazby; jinak skrytí. Kvůli uloženým UID
v jednotlivých prohlížečích zvolené active=false, bez výmazu nebo recyklace ID.

Další krok: Po místním checkpointu
samostatně integrovat do aktuálního main se zachováním Willových změn a po
odpovídajícím pokynu provést registrované Pages p+n. Žádné p+n ani runtime restart
se tímto vývojem nespouští; Cockpit HTTPS změna je v jiné zachované větvi.

Navrhované další kroky: Fyzická přejímka filtru a uloženého A na telefonu;
obsahová revize dalších nejednoznačných slovních druhů. Oxford pouze čeká na
uživatelem odeslaný licenční dotaz, žádná Oxford data nejsou přebírána. Budoucí
nové idiomy vybírat jako samostatný obsahový krok, nevytvářet je tímto vydáním.

Technický důkaz:29 cílených Python testů PASS /27,329s včetně53 Node scénářů;
18 kontrol brány PASS /6,974s. Ověřený skutečný controller: filtr s tématy,
osobním A a historií/reloadem; žádná vyřazená karta v učení, poslechu, náhodném
kole, přímém odkazu nebo Nastavení. Všechny čtyři profily zachovají vyřazená
UID při změně obtížnosti, hromadné úpravě viditelného tématu, Uložit a záloze.
Import skryté karty zachová a vysvětlí. Finální plná brána PASS:3880 testů /871,256s,31 SKIP. Všech19/19 finálních
souborů kódu, dat a nových MP3 shodných se zmrazeným manifestem tohoto běhu.
2473 původních mediálních souborů má stejné bajty;6 nových MP3 dekódovaných.

Vyřazené vzory:ven-0199 we can;ven-0203 we are;ven-0257 I have;
ven-0258 I don't have;ven-0259 Do you have?;ven-0260 Does he have?.
Vyřazené pravidelné plurály:ven-0195 apples→ven-0117 apple;
ven-0197 pigs→ven-0182 pig;ven-0200 friends→ven-0045 friend;
ven-0271 bears→ven-0173 bear. Vazba singularUid zůstává v autorském katalogu.
Plurály bez samostatné jednotné karty (eyes, parents, potatoes, boots, nuts)
a samostatné pojmy jako pants zůstávají; žádné strojové odřezávání koncovek.

Obsahové opravy schváleného návrhu:ven-0062 I (am) / já (jsem)→I / já,
stejné UID ven-0062, audio ID62 a přesný původní iam.png/náhled; původní EN/CZ match rezervovaný.
Příklad I am ready now—let’s start. U sure věta Sure, I can help you. /
Jistě, mohu ti pomoci. U please odstraněná zatoulaná uvozovka. Výslovně
schválené doplnění2 slovních a4 větných MP3 stejnými hlasy/tempy přes registrovaný
syntetizér; žádné automatické opakování nebo přepis starých souborů.

Typ učiva je nezávislý na expressionType (počet slov), partOfSpeech i18 tématech.
Celé věty nemají předstíraný slovní druh Fráze; krátké komunikační projevy mají
kontextově určený druh nebo prázdné partOfSpeech s obvyklou skupinou Další výrazy.
How much zůstává slovíčkem, ale gramatická funkce je označena k revizi.
CSV má pouze3 opravené řádky, zachované CRLF a všech425 záznamů. Oba audio
manifesty pořád pokrývají425 identit. Žádný osobní PIN/výběr není v Gitu.

Předání: vlastní větev data/vocabulary-types-20261114 nad68d2b720, oddělená
od Cockpit větve data/cockpit-web-navigation-20261114 s50f113f5+a356e51d.
Původní Data/Will/main se tímto krokem nemění. Vocabulary EN nemá dohodnutý
samostatný TVBCP; v terminálovém vývoji aktualizovaný tento kanonický handoff,
projektová paměť, report a registry. Nový TVBCP nebyl založen.
Důkazy mimo Git:data/private/vocabulary_types_20261114/ (baseline, audio_plan,
word_generation, sentence_generation, preservation_verification, gate_sources,
test_timings). Logy: logs/vocabulary_types_targeted_final_20261114.log,
logs/vocabulary_types_gate_tests_20261114.log a logs/vocabulary_types_full_gate_20261114.log.
Živé Mac/iPhone přijetí a nový veřejný obsah nejsou těmito testy doložené.

Technická mez: skrytí je implementované ve webové galerii EN. Starší desktopový
trainer čte kompatibilní CSV včetně425 historických položek; jeho samostatné
ovládání se tímto krokem nemění. EN83 a sdílené app.js/styles.css beze změny.

Integrační hranice: tato větev vychází z68d2b720. Při pozdějším převzetí
nepřepisovat celé aktuální CSV z main. Zkontrolovat diff tří opravovaných
řádků a zachovat případné novější L/HT/WS i nesouvisející doplnění. Stejně
zachovat Willovy změny knihovny a FR mapování; žádná změna Pict/mapping.json
v tomto kroku nevznikla. Publikační balíček se audituje až po integraci.


## 2026-11-14 — Schválené Terra p+n typů učiva

Míla výslovně požádal „OK. prosím Terra p+n.“ Vlastní checkpoint c551b348
je integrovaný nad aktuální main24096145, jehož knihovna a Cockpit už jsou
na origin/main. Všech18 samostatných zdrojů/dat/nových MP3 odpovídá původní
zelené bráně;41 nezávislých souborů novějšího main zůstává bajtově shodných.
Sdílené registry zachovávají oba proudy a brána současně zahrnuje aktuální
knihovní moduly i exportér Vocabulary EN. Integrační47 testů PASS /33,497s.

Další krok: po rychlé statické kontrole vlastní integrační checkpoint,
fast-forward čistého main, bezpečné zarovnání profilů a jediný registrovaný
submit_release(wait=True). Cíl project-vocabulary-en / github_pages,
centrální release_executor Terra/high; žádný další runtime deploy Cockpitu.
Request data-vocab-types-20261114-v1, deterministická účtenka 4e5e18a70db086fa6eac083f0f9e2984.
Plnou publikační bránu provede worker nad přesným finálním headem. Tento
přípravný zápis nepotvrzuje budoucí push ani nasazení; autoritou výsledku
je data/private/vocabulary_types_release_20261114/result.json a závěrečné
public_verification.json/final_receipt.json na kanonickém main, též TXT
v Downloads. Fyzická přejímka telefonu zůstává následná. Bez nového TVBCP.


## 2026-11-14 20:59 CET — Významové karty a obsahová revize

Hotovo: Zkontrolovaných19 položek,17 nových významových/slovnědruhových karet
ven-0426 ažven-0442. Celkem442 záznamů,432 aktivních:413 Slovíček a19 Interakcí.
Všech18 témat a425 původních UID/audio ID/proveniencí/L/HT/aktivit zachovaných.
Běžné další významy second/help/free/right/open/smile atd. mají vlastní věty
a vlastní identitu; opatrně je správně carefully. Osm nových ilustrací,
31 nových slovních a42 větných MP3 stejnými hlasy/tempy.

Rozhodnutí: Míla schválil opravu chyb i doplnění významových karet, vět
a podle potřeby obrázků. Jedna karta procvičuje jasný význam; stejné anglické
heslo může mít více karet. Správné další významy se nezahazují. Nové karty
nevstupují automaticky do osobních výběrů A–D ani do zdrojového Benji.
Samostatný TVBCP nebyl dohodnutý a nevzniká. Vývoj probíhá ve vlastní větvi
data/vocabulary-meanings-20261114 nad64e9897a, zachovává současnou knihovnu.

Další krok: Po plné bráně vlastní místní checkpoint; nové Pages p+n je
samostatný navazující krok. Poslední potvrzené Pages p+n je2b17cbb4, účtenka
4e5e18a70db086fa6eac083f0f9e2984 completed/confirmed,3912 testů a17 veřejných
souborů shodných. Tento nový obsah ještě není nasazený.

Navrhované další kroky: Přejímka nových významů a výběrů na telefonu;
samostatné Pages vydání; autorský vstup a budoucí idiomy. Oxford stále čeká
na Mílův dotaz, žádná Oxford data nejsou přebíraná.

Technický důkaz:36 cílených Python testů PASS /19,288s včetně55 Node scénářů,
nových kontrol obou second a samostatných osobních výběrů. Všech2479 původních
médií bajtově shodných; všech73 nových MP3 dekódovaných ffmpeg. Benji autorství
rozlišuje původní Order i heslo, aby další významy nezdědily nesprávný zdroj.
Historický desetiheslový casting včetně40MP3 zůstává původní; testuje se proti
jeho historickému vstupu a současné CSV přísně odmítne jako změněný zdroj.
Plná brána PASS:3920 testů /706,416s unit část,31 SKIP. Všech107 finálních zdrojů/testů/dat/médií je shodných s finální branou.
Dva nepoužité nové náhledy others/proverbs z předběžných exportů jsou zachované v soukromém
archivu mimo publikační balíček. Finální výsledek a otisky jsou v soukromém
data/private/vocabulary_meanings_20261114/verification.json a checkpoint.json.
Browser host při pokusu o místní proklik nebyl dostupný; aktuální vizuální
přejímka celé stránky ani fyzického telefonu tím není doložená.


## 2026-11-14 21:29 CET — Finální místní uzavření revize

Hotovo:442 záznamů/432 aktivních,17 nových významových karet. Všech19
zrevidovaných karet má pevnou vazbu na schválený obrázek;424 původních
obrázkových vazeb zachovaných, pouze free má záměrně nový obraz volného času.

Rozhodnutí: Rozsah Mílova schválení je stejný; žádné nové rozhodnutí ani TVBCP.
Další krok: Samostatně schválené Pages p+n.
Navrhované další kroky: Přejímka významů a osobních výběrů na telefonu.

Technický důkaz: Finální plná brána3920 PASS /706,416s unit část,
31 SKIP,0 failures/errors;36 cílených Python včetně55 Node PASS /36,142s.
Všech107/107 finálních zdrojů/testů/dat/médií shodných s touto branou;
2479 původních médií zachovaných,73 nových MP3 dekódovaných.
První zelená brána byla doplněná závěrečnou kontrolou původních obrazových
vazeb: změna CZ careful způsobila obecný fallback; nyní jsou obrázky
19 karet připnuté a tuto chybu hlídá regresní test. Dva nepoužité nové
náhledy jsou zachované v privátním archivu, nikoli v publikačním balíčku.
Konečný checkpoint a shodu commitovaných bajtů potvrzuje privátní
checkpoint.json; vlastní worktree je zachovaný, main/knihovna se nemění.
Vizuální browser host nebyl dostupný, fyzický telefon neověřený.


## 2026-11-14 22:03 CET — Schválená integrace a Pages vydání významových karet

Hotovo: Datův checkpoint97d34aef je převzatý nad současný main2ed8f750.
442 záznamů/432 aktivních,17 nových významových karet,8 ilustrací a73 MP3;
poštovní UI i knihovna zůstávají zachované. Závěrečné Datovy obrázkové vazby
jsou převzaté beze změny.
Rozhodnutí: Míla výslovně schválil doplnit dokumentaci a nasadit Datovu práci.
Jediný cílový proud project-vocabulary-en / github_pages / vocabulary-en/.
Další krok: Dokončit statické ověření a lokální integrační
checkpoint a jediný submit_release(wait=True).
Navrhované další kroky: Po potvrzeném vydání přejímka významů a A–D na iPhonu.
Technický důkaz:108/108 Datových souborů mimo memory a16/16 nezávislých
souborů main bajtově shodných s rodiči; konflikt jen v LESSONS_LEARNED vyřešen
zachováním obou záznamů. Datova plná brána3920 PASS/31 SKIP nad107 zmrazenými
zdroji zůstává historickým důkazem, novou plnou publikační bránu provede worker.
Request adam-vocab-meanings-20261114-v1, deterministický job 203708b8edeb3bdcfd8080e03aa16bc1.
Autoritou výsledku bude data/private/vocabulary_meanings_release_20261114/
release_receipt.json a public_verification.json. Tento přípravný zápis
nepotvrzuje budoucí publikaci; při nejistotě ověřit stejný job bez resubmit.
Původní2b17cbb4/4e5e18a7 neopakovat. Žádný Cockpit restart, nový model
obsahu, přepis osobních výběrů, výmaz médií či nový TVBCP. Fyzický telefon
a aktuální vizuální přejímka nových významů zůstávají otevřené.

Integrační přejímka na současném main:36 cílených Python testů včetně55 Node
scénářů PASS /19,725s;108 Datových a16 nezávislých main souborů shodných.

Po doplnění vlastního předání:108 Datových a11 nezávislých produkčních/main
souborů bajtově shodných;5 dalších nezávislých dokumentů main zachovává celý
původní obsah a přidává pouze autorizované závěrečné předání poštovního UI.


## 2026-11-14 22:23 CET — Významové karty veřejně vydané a ověřené

Hotovo: Vocabulary EN na Pages obsahuje442 záznamů/432 aktivních karet,
všech17 nových významů,8 nových ilustrací a73 MP3. Veřejný obsah přesně
odpovídá schválenému integračnímu vydání. Dokumentace poštovního UI je
dorovnaná; původní poštovní vydání se neopakovalo.
Rozhodnutí: Dokončené Mílou schválené Pages p+n; žádné nové rozhodnutí.
Další krok: Fyzická přejímka nových významů a osobních výběrů A–D na iPhonu.
Navrhované další kroky: Potom návrat k poštovnímu A+C; autorský vstup
a budoucí idiomy zůstávají volitelné navazující kroky.
Technický důkaz:e780fe98, job203708b8edeb3bdcfd8080e03aa16bc1 completed,
Terra/high,push/deploy confirmed, plná brána3920 PASS/763,3s, Pages
workflow43642325042/deployment7794063099, HTTP200. Čtecí kontrola všech
100 veřejných souborů (92 změněných) ověřila velikosti/SHA,17 nových UID,
442/432 a přesný aktuální GitHub head. Chráněné služby beze změny; Cockpit
health je zdravý se stejným procesem/kódem. Datův worktree zůstává zachovaný.
Účtenka a public_verification.json jsou v privátním
vocabulary_meanings_release_20261114/. Původní caller účtenka převzatá;
portálový returned_to_adam není potvrzený. Fyzický iPhone ani aktuální
vizuální přejímka nejsou doložené. Žádné p+n ani generování neopakovat.
Závěrečný dokumentační checkpoint vzniká po vydání místně; nemění nasazené
produkční soubory a není důvodem pro další nasazení. Bez nového TVBCP.


## 2026-11-15 08:27 CET — Autorský vstup a první dávka částí těla

Hotovo: Jeden interní autorský postup přijímá jednotlivou položku, seznam
i CSV. Připraví obsah a média v odděleném prostoru, rezervuje stabilní UID
a zařadí přesný ověřený balíček. Stav dávky je dohledatelný; opakované
zařazení vrací původní účtenku. Přirozené zadání interpretuje Data v chatu.
První skutečná dávka má10 částí těla ven-0443 ažven-0452,9 nových ilustrací,
1 převzatý obraz ruky a40MP3. Celkem452 záznamů/442 aktivních,423 Slovíček
a19 Interakcí;18 témat a všechny původní osobní identity zachované.

Rozhodnutí: Míla nejprve schválil zápis návrhu jako pravidla a potom vývoj
a doplnění10 částí těla. Pravidlo technical/vocabulary_en_authoring_rules.md
bylo uložené před vytvořením implementace; původní SHA a čas jsou v soukromé
rule_receipt.json. Jedna karta/jeden význam, bez automatického převzetí
A–D nebo Benji. Nové p+n zadané nebylo. Nový TVBCP není sjednaný.

Další krok: Dokončit plnou bránu, porovnat finální zdroje a vlastní checkpoint.
Navrhované další kroky: Samostatné Terra Pages p+n a přejímka těla na telefonu;
podle potřeby pozdější interní formulář, další tematické dávky a idiomy.
Oxford stále čeká na Mílův odeslaný dotaz.

Technický důkaz:90 cílených Python PASS /46,101s včetně56 Node scénářů.
Ověřený skutečný process exit po prvním zdrojovém zápisu, obnova stejné dávky,
souběh dvou příprav se samostatnými ID, cizí změny, změněný připravený soubor
i jeho změna uprostřed aplikace a zákaz opakování nejistého externího zvuku.
Všech442 původních položek exportu přesně shodných,2568 původních médií
bajtově shodných,40 nových MP3 dekódovaných ffmpeg. Skutečná dávka
body-parts-20261115-v1 je applied;75 změněných souborů a kontrolovaný replay
bez dalšího přidání/generování. Finální plná brána3936 PASS /1017,426s unit část,31 SKIP; soukromá autorita
výsledku je data/private/vocabulary_authoring_body_20261115/verification.json
a checkpoint.json. Vizuální iPhone přejímka není automatickými testy doložená.


## 2026-11-15 08:39 CET — Finální uzavření autorského vstupu a dávky těla

Hotovo: Schválené pravidlo uložené před implementací, jednotný interní
autorský postup a skutečná dávka10 částí těla, kompletní obrázky/věty/audio.
452 záznamů/442 aktivních; všech442 původních karet přesně zachovaných.
Rozhodnutí: Mílovo schválení místního vývoje platí; nové rozhodnutí nevzniklo.
Další krok: Samostatně schválené Terra Pages p+n.
Navrhované další kroky: Přejímka těla a osobních výběrů na telefonu, další
tematické dávky, pozdější interní formulář.
Technický důkaz: Plná brána3936 PASS /1017,426s unit část,
31 SKIP,0 failures/errors;90 cílených Python včetně56 Node PASS.
Všech82/82 finálních zdrojů/testů/dat/médií shodných se zelenou branou;
2568 původních médií zachovaných,40 nových MP3 dekódovaných. Skutečná dávka
body-parts-20261115-v1 applied jednou, replay bez generování nebo zápisu.
Browser host nebyl dostupný; fyzická telefonní přejímka zůstává následná.
Soukromý checkpoint.json potvrzuje výsledný commit a shodu commitovaných
bajtů. Nový TVBCP nebyl sjednaný ani založený.


## 2026-11-15 08:45 CET — Předání před restartem počítače

Hotovo: Vývoj i skutečná dávka10 částí těla jsou v checkpointu e2276615
(e2276615a41738f1378d84f4f7a81f7b2b91cb8c). Pravidlo bylo zapsané před vývojem,
452 záznamů/442 aktivních,40MP3. Plná brána3936 bez chyb,31 SKIP;82 zdrojů
commitovaných přesně podle zeleného běhu.
Rozhodnutí: Míla restartuje počítač. Žádná generace ani publikace neběží.
Další krok: Po restartu nejprve jen obnovit kontext a ověřit vlastní worktree
data/vocabulary-authoring-20261115, kanonický handoff a privátní
data/private/vocabulary_authoring_body_20261115/verification.json a checkpoint.json.
Navrhované další kroky: Teprve na nový pokyn Terra p+n a telefonní přejímka.
Technický důkaz: Dávka body-parts-20261115-v1 je applied. Neopakovat její
generování, přípravu ani zařazování; hotové obrázky/zvuky jsou uložené.
Předrestartový zápis je samostatná dokumentace nad e2276615; kód se nemění.
Souběžný main/knihovna zůstávají stranou. Samostatný TVBCP není dohodnutý.


## 2026-11-15 09:31 CET — Obnovení a příprava předání Terře

Hotovo: Po restartu obnoven hotový autorský vstup a deset částí těla.
V odděleném integračním worktree je zachovaných všech82 zdrojů zelené brány
a12 nezávislých souborů současného main bajtově shodných. Sdílené indexy
zachovávají záznamy Vocabulary EN i Knihovny. Dávka se znovu negenerovala.
Rozhodnutí: Míla výslovně zadal Terra p+n Vocabulary EN. Společný publisher
vydává celý main; čtyři další Willovy commity nejsou touto větou automaticky
schválené. O rozsahu společného push je položena konkrétní otázka.
Další krok: Po potvrzení rozsahu převzít připravenou integraci, zarovnat
jen čisté nedivergentní profily a zavolat jediné submit_release(wait=True).
Navrhované další kroky: Fyzická přejímka částí těla a A–D na telefonu.
Technický důkaz: Zdroj e2276615 + předání acb6e0a8, integrační základ072ab251.
47 cílených Python testů PASS/31,471s a rychlá statická brána PASS.
Předchozí Knihovna jobfff30ae477f38401ae8e582208e9a582 je attention/neaktivní;
živý GitHub audit stálee780fe98 a5 čekajících commitů před integrací.
Pages vydání nesmí restartovat Cockpit. Nový TVBCP není sjednaný.


## 2026-11-15 09:47 CET — Schválený společný balíček

Hotovo: Integrace Vocabulary EN je připravená nad nezměněným main072ab251.
Rozhodnutí: Míla výslovně potvrdil „ANO vše najednou“ k přesné otázce
zahrnout čtyři Willovy commity do společného push a vydat Vocabulary EN
přes Pages bez restartu Cockpitu. Tento rozsah je nyní schválený.
Další krok: Jediné registrované Terra p+n pro project-vocabulary-en/github_pages
s přesným finálním lokálním headem a trvalou identitou požadavku.
Navrhované další kroky: Po vydání ověřit veřejné soubory a fyzický telefon.
Technický důkaz:47 integračních Python testů a statická brána PASS,
82 původních zelených zdrojů a12 nezávislých main souborů přesně zachovaných.
Žádný nový obsah ani média se negenerují; samostatný TVBCP není sjednaný.


## 2026-11-15 10:07 CET — Terra Pages p+n dokončené a veřejně ověřené

Hotovo: Deset částí těla s obrázky, větami a audiem je veřejně ve Vocabulary EN.
Slovník má452 záznamů/442 aktivních; původní karty a osobní identity zachované.
Rozhodnutí: Dokončený celý Mílou schválený společný push sedmi commitů,
včetně čtyř Willových. Cílem tohoto vydání byl Vocabulary EN/Pages;
Cockpit se nerestartoval a jeho běžící proces/kód jsou shodné s výchozím stavem.
Další krok: Fyzická přejímka částí těla a osobních výběrů A–D na telefonu.
Navrhované další kroky: Další tematické dávky přes hotový autorský postup;
Oxford nadále čeká na odpověď. Nasazení Willova Cockpit UI je samostatný cíl.
Technický důkaz:2779af14, job5cf76b0c85a854c64b04a003c7cf1356 completed,
Terra/high, push+deploy confirmed, plná brána3938 PASS/868,3s. Pages
workflow43697487353/deployment7801188909, vocabulary-en/ HTTP200.
71/71 veřejných souborů má přesnou velikost/SHA-256 předaného headu;
452/442 a všech10 nových UID potvrzených veřejným JSON. Živý GitHub head shodný.
Protected services unchanged; fyzický iPhone tímto není ověřený. Původní
caller účtenka převzatá; portálový returned_to_adam není potvrzený a není
důvodem retry. Dávku ani publikaci neopakovat. Soukromá autorita:
vocabulary_authoring_release_20261115/release_receipt.json a public_verification.json.
Závěrečný dokumentační checkpoint zůstává místně pro další běžný balíček;
produkční soubory nemění a nový deployment nevyžaduje. Bez nového TVBCP.


## 2026-11-15 11:21 CET — První schválená desítka z Cesty k jezeru

Hotovo: Místně zařazených deset karet sky, frog, beaver, woodpecker, net,
hut, shore, fire, sick a healthy. Každá má český význam, vlastní EN/CZ
příklad, explicitní obrázek, náhled a čtyři zvukové reference. Net je
rybářský podběrák; sick/healthy procvičují nemocný/zdravý strom.
Celkem462 záznamů/452 aktivních:433 Slovíček a19 Interakcí,18 témat.
Rozhodnutí: Míla schválil „doplň první desítku dle našich pravidel“
z TXT návrhu MMTX. Zadaný rozsah je místní doplnění, nové p+n nezadané.
Další krok: Samostatně autorizované Terra Pages p+n; potom přejímka telefonu.
Navrhované další kroky: Po výběru další dávka ze zbývajícího návrhu MMTX;
nové významy call/too/turn jsou pouze návrh, nikoli součást této desítky.
Technický důkaz:52 cílených Python testů PASS/42,729s včetně51 výběrových
a5 learner Node scénářů; rychlá statická brána PASS. Všech452 původních
položek i katalogových identit přesně shodných,2628 původních médií
bajtově zachovaných, původní CSV prefix/CRLF zachovaný.40/40 nových MP3
dekódovaných ffmpeg,10 náhledů WebP384×384;63/63 lokálních HTTP odpovědí
byte/SHA exact.78 finálních zdrojů/dat/testů/médií zmrazených po ověření.
Změnil se pouze obsah a očekávané počty v existujících testech; aplikační
a autorský kód beze změny. Plná publikační brána patří do následného p+n.
Autorský request lake-vocabulary-first10-20261115-v1 je applied;
ven-0453 ažven-0462,9 nových ilustrací vestavěným imagegen + převzaté sky.
Dávku ani dokončená média znovu negenerovat. Aria/Vlasta a−10% zachované,
osobní A–D/Benji nové karty automaticky nepřebírají. Fyzický telefon
a aktuální browser přejímka nejsou doložené. Vlastní větev
data/vocabulary-lake-batch1-20261115 nad d141d030; souběžný main s opravou
zálohy zůstává stranou. Doklady: data/private/vocabulary_lake_batch1_20261115/
a authoring job v data/private/vocabulary_authoring/. Bez nového TVBCP.


## 2026-11-15 11:43 CET — Další schválená dvacítka z návrhu MMTX

Hotovo: Místně zařazeno dalších20 karet podle pořadí zbývajícího TXT:
dinner, meeting, morning, splash, race, people, idea, team, plan, place,
side, work, shout, practise, sleep, bring, ask, think, check a leave.
Každá má EN/CZ příklad, explicitní ilustraci, náhled a čtyři zvukové
reference. Celkem482 záznamů/472 aktivních,453 Slovíček a19 Interakcí.
Rozhodnutí: Míla zadal „dávku dalších navržených20 slovíček najednou“.
Zvolený přesný seznam byl oznámen před přípravou. Ask je požádat, leave
je nechat/ponechat; jiné významy se nepřimíchávají. Nové p+n nezadané.
Další krok: Samostatně schválené Terra Pages p+n obou místních dávek (10+20).
Navrhované další kroky: Přejímka telefonu; výběr z35 zbývajících nových
hesel původního návrhu,3 doplňujících významů a2 volitelných rozšíření.
Technický důkaz:52 Python testů PASS/27,378s včetně51 selection +5 learners
Node scénářů, statická brána PASS. Všech462 starších položek/katalogových
identit přesně stejných,2688 původních médií bajtově shodných, CSV prefix
a CRLF zachované.80 nových MP3 dekódovaných,20 náhledů WebP zkontrolovaných,
123/123 místních HTTP odpovědí přesně shodných.148 zdrojů/dat/testů/médií
zmrazených po ověření. Nemění se aplikační ani autorský kód; v existujících
testech se mění jen inventární čísla. Plná publikační brána patří do p+n.
UIDven-0463 ažven-0482; dávka lake-vocabulary-next20-20261115-v1 je applied,
digest5ea1a773d7d59ea7aed3afe9efa189359b635d6143d637644c486d92d70faef5.
Obrázky:13 nově vytvořených vestavěným imagegen,1 úprava závodu bez nápisů,
6 převzatých; žádné původní obrazy se nepřepisují. Aria/Vlasta,−10%,18 témat,
původní UID a osobní výběry zachované. Nové karty nepřebírají A–D/Benji.
Vlastní větev data/vocabulary-lake-batch1-20261115 obsahuje první desítku
a tuto dvacítku; main s Willovou opravou zálohy zůstává stranou.
Doklady: data/private/vocabulary_lake_batch2_20261115/. Dokončené dávky
a média znovu negenerovat. Telefon/browser zatím nepřevzaté. Bez nového TVBCP.


## 2026-11-15 13:02 CET — Třetí schválená dvacítka z návrhu MMTX

Hotovo: Místně přidáno dalších20 karet: lead, show, start, find, take, tell, dry, wrong, hard, soon, tonight, just, even, then, before, beside, by, other, every, anyone.
Každá má vlastní význam, EN/CZ větu, pevný obrázek, náhled a čtyři zvukové
reference. Celkem502 záznamů/492 aktivních,473 Slovíček a19 Interakcí,18 témat.
Rozhodnutí: Míla zadal „OK, pokračuj další 20kou...“. Použito dalších20 nových
hesel podle pořadí původního TXT. Hard znamená náročný, by prostorové u,
before časové před a just jen/pouze. Dosavadní autorská pravidla platí.
Nové p+n nezadané; společný main a Willovy změny se tímto krokem nemění.
Další krok: Samostatně schválené Pages p+n všech tří místních dávek10+20+20.
Navrhované další kroky: Telefonní přejímka nových50 karet a A–D; zbývajících15
nových hesel původního návrhu, případně jeho3 nové významy a2 volitelné položky.
Technický důkaz:52 Python testů PASS/30.241s včetně51 selection +5 learners
Node scénářů, statická brána PASS.482 starších položek/katalogových identit
přesně zachovaných,2808 starších médií a CSV prefix/CRLF shodné.79 nových
MP3 dekódovaných a80 referencí ověřených; české just sdílí již hotové audio
jen; pouze.20 náhledů WebP ověřených,122/122 místních HTTP odpovědí shodných,
147 zdrojů/dat/testů/médií zmrazených po ověření. Aplikační i autorský kód
beze změny; mění se obsah a očekávané inventární počty ve3 existujících testech.
Plná publikační brána zůstává povinná při samostatném p+n.
UID ven-0483 až ven-0502, request lake-vocabulary-batch3-20261115-v1 je applied,
digest 5611fdcee137af73b3c3c7d1a543c01b8715824413c6a7b82015a9e6afa5f005. Dokončené dávky a média znovu negenerovat.
Obrázky:13 nových vestavěným imagegen,1 úprava every bez prozrazujícího textu,
6 převzatých. Aria/Vlasta,−10%, osobní A–D/Benji a18 témat zachované.
Doklady: data/private/vocabulary_lake_batch3_20261115/. Vlastní větev navazuje
na8728c196 (předchozí dávka), základ d141d030. Produkce ani fyzická přejímka
se tímto zápisem nepotvrzují. Samostatný Vocabulary EN TVBCP nebyl dohodnutý.


## 2026-11-15 13:18 CET — Dokončení posledních dvaceti návrhů MMTX

Hotovo: Místně doplněno dalších 20 karet: everyone, they, them, our, those, must, may, look like, look for, find out, cut down, take away, no one, one step at a time, See you there., call, too, turn, stag, fishing hut.
Posledních 15 nových hesel původního seznamu, tři nové významy call/too/turn
a dva výslovně vybrané doplňky stag a fishing hut mají EN/CZ příklad,
pevnou ilustraci, náhled a čtyři audio reference. Nyní 522 záznamů,
512 aktivních: 492 Slovíček a 20 Interakcí, stále 18 témat.
Rozhodnutí: Míla výslovně zadal poslední dvacítku včetně všech tří významů
a dvou doplňků s jelenem. Call=svolat/přivolat, too=příliš, turn=řada ve hře
mají vlastní UID; původní významy se nemění. Stag=jelení samec doplňuje deer.
See you there. patří do Interakcí. Nové p+n nebylo zadáno.
Další krok: Samostatně schválené Pages p+n čtyř místních dávek (10+20+20+20).
Navrhované další kroky: Telefonní přejímka nových 70 karet, vět a profilů A–D;
Oxford zůstává samostatně otevřený. Původní návrh 65+3+2 je obsahově dokončený.
Technický důkaz: 52 Python testů PASS/32.175s včetně 51 selection a 5 learners
Node scénářů; statická brána PASS. Všech 502 původních identit zachovaných, 499 karet i katalogových záznamů
přesně shodných. U call/too/turn přibyly pouze tři vzájemné vazby related
na nové významy v katalogu i exportu; ostatní pole shodná.2927 médií
bajtově zachovaných, CSV prefix i CRLF beze změny.
77 nových MP3 dekódovaných, 80 nových referencí ověřených. Tři anglická
hesla sdílejí stávající audio přesného textu/hlasu/tempa. 20 náhledů WebP
zkontrolovaných, 120/120 místních HTTP souborů má shodné bajty/SHA;
145 zdrojů/dat/testů/médií zmrazených po ověření. Aria/Vlasta,−10%.
16 ilustrací vytvořeno vestavěným imagegen, 4 převzaté včetně jeleního samce.
Nové karty nejsou přiřazené do A–D/Benji; stávající identity a výběry zachované.
Autorský i aplikační kód beze změny; ve třech existujících testech pouze
nové inventární počty včetně další Interakce a jelena v tématu Zvířata.
Plná publikační brána zůstává povinná při samostatném p+n.
UID ven-0503 až ven-0522, request lake-vocabulary-batch4-20261115-v1 je applied,
digest f404ac10b079ea2631c592949c684447bd295f58ee9bc2d197ae8e53f9968353. Hotové dávky a média znovu negenerovat.
Vlastní větev navazuje na6615b75d nad d141d030; společný main ani Willovy
změny se tímto krokem nemění. Privátní důkazy: vocabulary_lake_batch4_20261115.
Publikace, poslech člověkem ani fyzická přejímka nejsou tímto potvrzené.
Samostatný Vocabulary EN TVBCP nebyl dohodnutý; handoff/projekt/registry zapsané.


### 2026-11-15 18:20 CET — Poslechni a vyber obrázek a filtr posledních karet

Hotovo: Místně nová hra se čtyřmi obrázky, anglickým zadáním a vyhodnocením
správně/zelená/✓/EN název nebo chybně/šedá/×; správné slovo se v obou
případech znovu přehraje. Další je ruční, kolo se samo neopakuje.
Filtry Vše/A–D, obtížná, jeden z18 okruhů, posledně přidaných N.
První výběr189 vhodných významů; čtveřice barev/čísel/objektů oddělené.
Posledně přidaná jsou také v galerii a zachovají se při návratu a obnově.

Rozhodnutí: Míla zadal obrazovou hru a počet posledně přidaných slovíček.
Pro první provedení se N počítá z celého slovníku před osobním a tematickým
filtrem; tento význam byl nabídnut k případnému upřesnění. Hra nezařazuje
nejednoznačné obrázky ani možnosti mimo výsledný filtr. Výběry/PIN/A–D,
CSV, hlavní katalog a všechny dosavadní audio/obrazové soubory se nemění.
Samostatný Vocabulary EN TVBCP nebyl dohodnutý; nový nevzniká.

Další krok: Mílova přejímka, fyzický telefon a samostatné Pages p+n.

Navrhované další kroky: Posoudit další karty pro herní katalog podle obrázků;
Oxford zůstává nezávisle otevřený.

Technický důkaz: Herní i dosavadní Node regrese; programem vybraná v3 brána
a finální účtenka v data/private/vocabulary_picture_quiz_20261115/.
26 místních HTTP odpovědí přesně shodných;7 klíčových dosavadních zdrojů
proti HEAD bajtově zachovaných. Safari Mac: správné rabbit, chybné horse,
skryté názvy, čtyři fotografie a Další, okruh Zvířata, N20 prázdná čtveřice /
N100 pět platných cílů, obnova. Úzké CSS rozložení ověřené dočasným zvětšením
stránky; zoom obnoven a vlastní náhledové okno zavřené. Nejde o fyzický iPhone
ani lidskou přejímku výslovnosti všech189 slov. Nová hra dosud bez push/nasazení.
Vlastní Data worktree ebbd, větev data/parallel-20261104, základ b0d89adb;
main a Willův novější vývoj zůstávají stranou.

Lokální validační základ tohoto kroku je společný b0d89adb; origin/main
mezitím pokročil o nezávislou Osel opravu de3899b1. Před publikací převzít
do aktuálního main a ověřit spojený kandidát. Cizí změny se nevracejí.


### 2026-11-15 18:38 CET — Schválené Pages p+n obrázkové hry

Hotovo: Připravená integrace schváleného Data5adee00a nad čistým a s GitHubem
zarovnaným main de3899b1. Funkční zdroje hry a kontrol jsou přesně zachované;
nezávislá zveřejněná Osel oprava zůstává. Dva sdílené paměťové registry drží
oba projektové záznamy. Žádný nový obsah, obraz ani zvuk se negeneruje.

Rozhodnutí: Míla výslovně zadal „Prosím p+n, dobrá práce.!!!“ pro tuto hru
a filtr posledních karet. Cíl project-vocabulary-en → GitHub Pages,
jediné registrované submit_release(wait=True), request
data-vocabulary-picture-quiz-5adee00a-20261115-v1. Model vybírá centrální politika.

Další krok: Dokončit integrační bránu, převzít čistý kandidát na main
a předat přesný commit registrovanému vykonavateli.

Navrhované další kroky: Po konečné účtence veřejná kontrola HTML/JS/CSS
a herního katalogu; fyzická telefonní a hlasová přejímka samostatně.

Technický důkaz:17 nesdílených souborů proti oběma větvím bajtově přesných.
Původní místní brána155 PASS včetně71 Node, HTTP26 přesných; zdroje hry
jsou beze změny. Integrační účtenka v private vocabulary_picture_quiz_release_20261115.
Tento přípravný zápis ještě nepotvrzuje spuštění jobu, push ani nasazení.

Integrační brána dokončena: validation-v3 targeted155 PASS, 124.4s,
receipt cf17dc0c5b05b7d59c6e561e63c9f65b21048cf36eb028b9275fdc6cd9d74ff2.
Kontrola diff --check bez nálezu; funkční zdroje proti5adee00a beze změny.


### 2026-11-15 18:48 CET — Hra a poslední slovíčka vydané na Pages

Hotovo: Na veřejné Vocabulary EN je Poslechni a vyber obrázek i filtr
posledních N karet. Původní slovník, profily a média zachované.

Rozhodnutí: Provedené schválené p+n jedinou registrovanou cestou;
žádné další modelové předání, změna rolí ani restart Cockpitu.

Další krok: Mílova přejímka veřejné hry, zejména na telefonu.

Navrhované další kroky: Pozdější rozšíření vhodných herních významů; Oxford nezávisle.

Technický důkaz: Vydaný commit ffa62f7fd3eb3d6397079a20160aaba4846057d1,
job2838a4ef7a46734dca52f45adc67c9ea completed, push/deploy confirmed.
Brána validation-v3 targeted155 PASS; HTTP200. Pages deployment7807368101,
workflow43742983160. Veřejných6/6 HTML/JS/CSS/katalog souborů bajtově přesných
proti vydanému commitu a vzdálený main shodný. Chráněné služby beze změny.
returned_to_adam=false pro terminálový caller; automatický návrat nepotvrzen,
hlavní Adam účtenku a veřejné zdroje jednou zkontroloval v původní relaci.
Fyzický iPhone a lidská přejímka všech nahrávek otevřené. Soukromé důkazy
vocabulary_picture_quiz_release_20261115/release_result.json a public_sources.json.
Závěrečný dokumentační checkpoint je lokální; nevyžaduje další Pages vydání.


### 2026-11-15 19:15 CET — Všechna hesla ve hře a viditelná poslední slovíčka

Hotovo: Místní hra nabízí všech512 aktivních karet včetně abstraktních významů
a20 Interakcí. Poslední dvacítka503–522 je celá hratelná. V Přehledu je filtr
Posledně přidaná viditelný pro Učení i Poslech se společným počtem a návratem.

Rozhodnutí: Míla zvolil rozšíření na všechna slovíčka a výslovně požaduje
posledně přidaná i v základním učení/poslechu. Pomocná mapa189 významů
uchovává známé konflikty a druhy možností; neomezuje přístup nových karet.
Vstupují všechna aktivní hesla s obrázkem a odpovídajícím EN zvukem, včetně
Interakcí a budoucích Frází. Skryté historické karty zůstávají mimo výběr.

Další krok: Po konečném lokálním ověření/checkpointu samostatně schválit p+n.

Navrhované další kroky: Fyzická telefonní přejímka a průběžné sledování
rozlišitelnosti abstraktních ilustrací. Oxford nezávisle.

Technický důkaz: Přímá regrese reprodukovala189 místo512 a2 místo20.
Po úpravě úspěšný celý dvacetipoložkový scénář s chybnou i správnou odpovědí,
bez možnosti mimo filtr a s každým UID právě jednou. Test také pokrývá
budoucí kartu mimo pomocnou mapu. Safari Mac:512/512 a20/20, čtyři skutečné
obrázky/zvuk, nesprávná odpověď/správný EN název a Další2/20; Přehled20,
přehrání fishing hut, jeho karta a pořadí1/20. Vlastní náhledové okno zavřené,
uživatelské produkční okno zachované. CSV/slovník/hlasy/A–D/PIN beze změny.
Povinná doménová brána a zdrojové otisky: private vocabulary_quiz_all_cards_20261115.
Produkce zůstává na předchozím vydání ffa62f7f; nová úprava bez push/deploy.


### 2026-11-15 19:29 CET — Rozšířená hra a viditelný filtr veřejně vydané

Hotovo: Na produkci je hra pro všech512 aktivních karet včetně abstraktních
a Interakcí. Posledních20 funguje celých20/20; filtr N je viditelný v Přehledu
pro Učení i Poslech. Zdrojová data, média a osobní výběry zachované.

Rozhodnutí: Míla zadal „ok p+n“. Jediné registrované vydání přesného77b5f652
a předchozího dokumentačního2da440c4, bez dalšího modelového předání či retry.
Původní účtenka se neopravuje ručně; oddělený čtecí důkaz potvrzuje produkci.

Další krok: Mílova přejímka aktuální produkce, zejména na telefonu.

Navrhované další kroky: Sledování rozlišitelnosti abstraktních ilustrací;
servisně vysvětlit nesoulad automatické účtenky a úspěšného Pages deploymentu.
Oxford nezávisle.

Technický důkaz: Job b708fb36e6a8e5e530a0415f431a61e2 potvrdil push
a155 PASS validation-v3 targeted, receipt739aec0e6bb27094f3c9990c86e83dcb4414e8f806f16ba357ef273696e2717b.
Publikační kontrola jobu skončila attention/deployment uncertain, zpráva
„Pages nedoložily přesný commit, deployment a HTTP smoke.“ returned_to_adam=false.
Čtecí dohledání původního běhu: workflow43746755971 completed/success
a deployment7807887008 success jsou přesně pro77b5f652d4262514648c26e9be74137f22c41184.
Veřejných6/6 HTML/JS/CSS/katalog souborů HTTP200 a bajtově přesných, vzdálený
main shodný. Produkce nezávisle potvrzená; automatická účtenka nadále neuzavřená,
příčina jejího nesouladu nezjištěná. Nic znovu nespuštěno. Důkazy private
vocabulary_quiz_all_cards_release_20261115/release_result.json, public_sources.json
a independent_verification.json. Telefonní přejímka otevřená.
Závěrečný dokumentační checkpoint je místní a nepotřebuje další Pages vydání.

Závěrečný zápis je ve vlastním Data worktree: na main se mezitím objevil
souběžný nesouvisející vývoj. Přesunuté jen4 vlastní dokumenty; cizí kód
ani jeho stage nebyly změněné. Původní main kontrola není důkazem těchto
čtyř dokumentů; vlastní finální brána má samostatný privátní log.


### 2026-11-17 09:15 CET — Kontinuální procvičování Vocabulary EN

Hotovo:
- Na velké kartě je Smyčka: Slovíčka nebo Věta + slovíčko. Oba režimy ukazují angličtinu a pod ní český překlad, čte se pouze anglicky. Kombinace nejprve přečte a ukáže větu, potom samostatné slovo a pak pokračuje další kartou. Po poslední se opakuje první.
- Používá přesně současný výběr, pořadí galerie a případné výslovné zamíchání. Vše/A–D/obtížná/témata/hledání/typ/posledních N se zachovávají. Původní osobní zásoba, PIN, jazykový směr, ruční režim a média se nepřepisují.
- Pozastavit/Pokračovat, Ukončit smyčku a prodleva1/2/4/6 sekund po skutečném dočtení. Pokračovat opakuje přerušený úsek od začátku. Chybějící, nesouhlasný, odmítnutý či nedokončený zvuk smyčku pozastaví na stejné kartě.
- Návrat a jiný režim/historie/změna osobního výběru z jiného okna zruší smyčku i čekání. Reload a bfcache ji nikdy samy nespouštějí. Návrat z filtrovaného přímého odkazu opravuje počet i miniatury podle platného filtru a označí poslední kartu.

Rozhodnutí:
- Míla zadal vývoj kontinuálního režimu nejprve v EN. Dva režimy odpovídají jeho zadání; výchozí pauza2 sekundy, bez automatického přeskakování chyb. Žádný nový TTS, zásah do IT, publikace ani samostatný projektový TVBCP tím nejsou povolené.

Další krok:
Po finální místní bráně a checkpointu samostatně schválené p+n Vocabulary EN.

Navrhované další kroky:
- Mílova přejímka tempa a poslechu na používaném zařízení po vydání.
- Port do dalších jazykových aplikací až po samostatném pokynu.

Technický důkaz:
-12 nových skutečně vykonávaných JS scénářů: pořadí/filter A/obtížná/téma/nové, sentence→word, dlouhý zvuk/ended/pauza, jedno slovo a staré callbacky, přepínače, odchod/history/bfcache, reload, metadata, error/rejected/timeout, explicitní shuffle, změna profilu, filtrovaný přímý odkaz. Původní regresní scénáře zůstávají.
- Safari Mac na samostatném localhost původu ověřilo automatické cat→další karty, větu a slovo dog s oběma překlady, pause/stop a návrat ke crocodile v galerii42 karet. Původní produkční okno park zůstalo beze změny, vlastní okno a server zavřené. Telefon a Mílova akustická přejímka zůstávají otevřené.
- Finální programem vybraná validation-v3 brána, finální zdrojové otisky a checkpoint jsou pouze v private/vocabulary_en_continuous_20261117/completion.json. Bez push/deploy. Zdrojový základ7278e110.
- Finální funkční kandidát prošel programovou bránou115 PASS (validation-v3), včetně všech80 JS scénářů galerie a samostatných kontrol profilů. Dodatečný zápis důkazu projde dokumentační bránou; přesnou shodu zdrojů po commitu doloží completion.json.

## 2026-11-17 12:40 CET — Will přebírá obrazový pilot k úplnému p+n

Hotovo: Zdrojový c6bb0cd4 přenesen do aktuálního main bez opakování již
vydaného kontinuálního režimu.20 vět,51 vazeb na35 existujících karet, nejvýše5
obrázků. Funkční soubory přesně odpovídají Datovu kandidátu; konflikt pouze
v indexu paměti řešen zachováním novějšího stavu Cockpitu a vydané IT dávky.
Rozhodnutí: Míla po upozornění na dosud nezačleněný commit požaduje pokračování
svého zadání všech commitů p+n. Cíl tohoto kroku je pouze Vocabulary EN Pages.
Další krok: Programová integrační brána, jeden lokální commit a jediné
registrované submit_release(wait=True); výsledek a přesný vydaný head v
private vocabulary_en_sentence_pictures_release_20261117/completion.json.
Navrhované další kroky: Mílova obsahová/akustická a telefonní přejímka20 vět;
rozšiřování map nebo přenos do IT až samostatně.
Technický důkaz: Datových161 funkčních a67 dokumentových PASS, zdrojový
manifest16 souborů a Safari přejímka jsou v původní completion.json.
Integrovaný konečný důkaz se ověří novou programovou bránou; předání samo
není tvrzením o publikaci. Nevyrábějí se nové obrázky ani zvuk. Data worktree
zůstává samostatný. Nový EN TVBCP nevzniká, zápis v dosavadním obecném TVBCP.

Předchozí b2b6710b je již veřejně vydaný: Cockpit2ce5f930 a EN Pages10ca9475
completed, deployment7849830522/workflow44059746822,7/7 veřejných souborů
bajtově ověřených. Původní attention účtenky0d4eb5c/71944b17 se neopakují.
Skutečný aktuální stav dokládá private combined_release_20261117/completion.json;
starší odstavce o nejistém vydání níže jsou historické.


### 2026-11-18 — 40 přepisů a 19 nových slovíček pro smyčku

Hotovo: Přesné schválené EN/CZ texty40 původních a19 nových vět. Nové karty ven-0523–0541,19 vlastních ilustrací/náhledů,156 nových plně dekódovaných MP3. Nyní541 identit/531 aktivních,531 obrazových vět/1492 významových vazeb. Přidaných73 vazeb v68 větách se stejným textem. Safari Mac ověřilo novou větu see se3 obrázky a přechodem na velké slovíčko.

Rozhodnutí: Míla výslovně schválil celý závěrečný TXT a po commitu neprodlené p+n přes Terru. Hlasy/tempo zachované, export podporuje schválený název see-verb.webp.

Důkaz: reports/vocabulary_en_loop_refresh_20261118.md a privátní vocabulary_en_loop_refresh_20261118. Závazný konečný výsledek brány/commitu/p+n je v privátních účtenkách, nikoli v tomto přípravném zápisu.

Další krok: Dokončit bránu, commit a již schválené registrované Terra p+n na Vocabulary EN Pages. Poté fyzická telefonní a Mílova akustická přejímka.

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


## 2026-12-03 18:59 CET — Vlastní ilustrace zoo a worry

Hotovo: Dvě schválené nové ilustrace jsou uložené v Pict/zoo.webp a
Pict/worry.webp. Zoo má návštěvníky u oddělených výběhů, worry ustarané
dítě u deštivého okna s batohem. Mapování celých významů a pevná vazba
katalogu odstranily záměny za garden/do, oba náhledy jsou obnovené.

Rozhodnutí: Míla výslovně schválil výrobu obou obrazů, mapování a p+n.
Boots znovu vyzkoušel a fungují; žádná MP3 se nemění ani nevyrábí.
Použitý vestavěný image_gen, jeden obraz na každé zadání, žádný placený
fallback. UID, texty, A–D a jiné významy zachovat. Staré soubory nemažeme.

Další krok: Po programové bráně a commitu provést již schválené jediné
registrované submit_release(wait=True) pro project-vocabulary-en/Pages.
Žádné nové teacher/audio pokusy ani opakování starých nejistých vydání.

Navrhované další kroky: Veřejná kontrola obou obrázků a nových náhledů po
publikaci. Případná přejímka na používaném zařízení; bez změn FR/IT nebo
aktivace soukromých služeb. Nový TVBCP se nezakládá, EN dál používá
architektura_komunikace_samantha.txt.

Technický důkaz:539 jiných karet přesně zachovaných, změněná jen obrazová
pole ven-0101/ven-0420.531 obrazových vět/1492 referencí --check PASS,
oba audio manifesty/boots/garden/do mají původní SHA. Safari ověřilo obě
skutečné karty na místním exportu. Prompty a rozsah v reports/
vocabulary_en_zoo_worry_20261203.md; finální brána a vydání mají autoritu
private/vocabulary_en_zoo_worry_20261203/completion.json.

## 2026-12-03 19:14 CET — Zoo a worry veřejně vydané

Hotovo: Obě nové ilustrace i jejich náhledy jsou dostupné v živém
Vocabulary EN na Pages. Zdrojové Pict/zoo.webp, Pict/worry.webp, přesné
mapping.json a katalogové vazby jsou na GitHubu. Boots a ostatní zvuky
zůstávají stejné; žádná jiná karta se významově neměnila.

Rozhodnutí: Dokončené již schválené jediné p+n přes registrovanou Lunu,
bez opakování výroby, změn FR/IT nebo restartu Cockpitu. Balíček obsahoval
jen opravu24d9f4c0 a předchozí Adamův výsledkový zápis65d53800.

Další krok: Obnovit Vocabulary EN pro načtení nových obrázků.

Navrhované další kroky: Mílova přejímka při používání. Tento výsledkový
dokumentační commit počká na příští balíček; nové p+n kvůli němu neopakovat.

Technický důkaz: Job5895398360395c40de8b4f11c4acc825 completed, push/deploy
confirmed,151 PASS převzato. Pages deployment8264804093 / workflow47170781770,
HTTP200 vocabulary-en/. Adam ověřil8 veřejných souborů HTTP200 a bajtově
přesných: katalog, oba obrazy/náhledy, oba audio manifesty a boots MP3.
GitHub přesně24d9f4c0, chráněné služby před/po shodné, PID Cockpitu stejný.
Místní Safari přejímka obou nových karet proběhla před publikací nad týmž
exportem; další placené obrázky či audio se nevolaly. Autorita
private/vocabulary_en_zoo_worry_20261203/release-result.json,
public-verification.json a completion.json.

## 2026-12-04 12:28 CET — Obnova obrázků v Nastavení Vocabulary EN

Hotovo: Selhání náhledu jednou přejde na původní obrázek. Pokud selže i ten,
Nastavení zobrazí pravdivou chybu a tlačítko Znovu načíst obrázky. Obnovují se
pouze chybné obrázky s novou URL, bez opětovného vykreslení nebo uložení
rozpracované slovní zásoby. Zaškrtnutí, PIN a ostatní výběry A–D se zachovají.
Pozdní události starého obrázku, filtru nebo zavřeného editoru se ignorují.

Rozhodnutí: Míla výslovně schválil opravu i následné p+n. Úzká změna
Nastavení EN, žádná nová média, změny katalogu/MP3, FR/IT nebo mazání.
Verzovaný odkaz načte nový learner-ui.js. Existující TVBCP se používá dál.

Další krok: Programová doménová brána, konkrétní commit a jediné registrované
p+n project-vocabulary-en/Pages. Potom ověřit přesný Pages běh i veřejné soubory.

Navrhované další kroky: Mílova přejímka původního nastavení po obnovení
stránky; rozpracovaný výběr nejdřív uložit. Produkční vydání zatím nedoložené.

Technický důkaz:3 nové regrese FAIL→PASS, všech118 Node scénářů PASS.
Safari na odděleném localhost původu: řízené503 náhledu/originálu, obnova
originálu200 po kliknutí, zaškrtnutí i počet1 zachované. Žádné skutečné A–D
ani PIN nebyly upravené. Testovací draft neuložený, vlastní panel/server
ukončené. Finální brána/head/účtenka v private/vocabulary_en_image_recovery_20261204/.

## 2026-12-04 12:40 CET — Obnova obrázků Vocabulary EN vydaná

Hotovo: Nastavení na produkci používá opravený přechod náhled→originál
a tlačítko Znovu načíst obrázky. Obnova zachovává neuložené zaškrtnutí,
PIN a ostatní výběry. Veřejné HTML, nový JS, katalog, love originál a náhled
jsou HTTP200 a bajtově přesné; katalog a média se nezměnily.

Rozhodnutí: Dokončené jediné schválené p+n 977a7dac38c39ea3402044a8b0aea03ec603504d.
Job50c8d6b9b582878b056ddb42ae9a482d completed/push+Pages confirmed.
Balíček obsahoval opravu a předchozí závěrečný soví zápis. Žádné opakované
vydání, nový obraz/zvuk, změna FR/IT nebo restart Cockpitu.

Další krok: Míla uloží případný rozpracovaný výběr a obnoví Vocabulary EN
pro načtení opravy. Uživatelská přejímka původního okna zůstává otevřená.

Navrhované další kroky: Žádný nový vývoj. Výsledkový dokumentační commit
počká na příští balíček; kvůli němu p+n neopakovat.

Technický důkaz:3 nové regrese FAIL→PASS,118 Node a Safari fault503/obnova200
se zachovaným zaškrtnutím. Místní programová brána166 PASS; publikace125 PASS
podle programové politiky. Pages47326690821 success nad přesným SHA,
deployment8284502089; CI47326674461 success. Chráněné služby před/po shodné.
Při veřejném čtení love.jpg jeden30s timeout; jediná čtecí kontrola poté
HTTP200/102097B/0,218s exact. Neprokazuje historickou příčinu snímku, ale
soubor není chybějící. Autorita private/vocabulary_en_image_recovery_20261204/
release-result.json, public-verification.json a safari-qa.json.

## 2026-12-04 19:23 CET — Poslechová hra: odpověď česky a nakonec anglicky

Hotovo: Po kliknutí na obrázek hra Poslechni a vyber obrázek přečte správný
význam česky a potom anglicky. Pořadí platí po správné i chybné volbě a pro
opakování po odpovědi. Úvodní zadání otázky zůstává pouze anglické.
Další otázka, změna výběru, odchod i nové opakování zruší předchozí sled;
pozdní dokončení češtiny již angličtinu nespustí. Chyba zvuku ponechá
navigaci a ruční opakování dostupné, body se nepřičítají podruhé.

Rozhodnutí: Míla výslovně upřesnil česky→anglicky; zmínka o francouzštině
byla opravena. Používají se pouze existující EN/CZ MP3. Katalog, A–D,
obrázky, pexeso a FR/IT se nemění. Pro tento nový krok p+n zatím nezadané.

Další krok: Programová doménová brána, lokální commit a zarovnání čistých
profilů. Poté přejímka pořadí poslechem; nové nasazení jen po samostatném p+n.

Navrhované další kroky: Uživatelský poslech na používaném zařízení po vydání.

Technický důkaz:4 cílené Node scénáře PASS, z toho3 regrese před opravou FAIL.
Testy ověřují pořadí obou výsledků, replay, zrušení při odchodu/Next/změně
výběru, pozdní callback a chybu češtiny bez změny skóre. Všech531 aktivních
významů má existující párové MP3 se shodnými zdrojovými texty. Native Safari
přejímka nedokončená: stav prohlížeče změnil uživatel, bez zásahu do jeho
okna; vlastní QA server ukončený. Finální brána/head v
 data/private/vocabulary_en_quiz_cz_en_20261204/completion.json.

## 2026-12-04 21:37 CET — Poslechová hra česky→anglicky na produkci

Hotovo: Vocabulary EN na produkci po odpovědi a opakování přečte správný
význam nejdřív česky a nakonec anglicky. Úvodní zadání zůstává anglické.
Veřejné HTML, quiz.js, gallery.js, katalog, audio manifest a vzorový pár
CZ/EN MP3 jsou HTTP200 a bajtově přesné vůči vydanému zdroji.

Rozhodnutí: Míla samostatně schválil p+n. Jediné vydání
 a48291a10091adfffd6020d85660e11e completed/push+Pages confirmed nad přesným
825a880ecdbad8323f2dad03cb5b63f397bdcf18. Balíček má2 Adamovy commity:
nové pořadí poslechu a předchozí výsledkový zápis obnovy obrázků.
Žádná nová média, FR/IT změny, zásah do A–D ani restart Cockpitu.

Další krok: Obnovit Vocabulary EN a poslechem ověřit správnou i chybnou
odpověď a opakování. Fyzická přejímka na používaném zařízení je otevřená.

Navrhované další kroky: Dočíst původní automatické CI bez nového spuštění.
Výsledkový dokumentační commit počká na příští balíček; p+n neopakovat.

Technický důkaz: Programová brána125 PASS převzatá podle podepsané účtenky;
4 nové cílené scénáře PASS včetně3 regresí FAIL→PASS. Pages47419799667
success nad přesným zdrojem/deployment8296783547,7 veřejných souborů exact.
Chráněné služby před/po shodné. Automatické CI47419782202 bylo při auditu
queued; zelený výsledek zatím nepotvrzený, není nahrazený Pages účtenkou.
Autorita data/private/vocabulary_en_quiz_cz_en_20261204/release-result.json,
public-verification.json a completion.json. Původní přehrávání se po zrušení
neopakuje, fyzický poslech není tímto čtecím auditem potvrzený.

## 2026-12-05 10:35 CET — Pexeso: české čtení a spolehlivější osobní výběr

Hotovo: Pexeso EN při otočení, odměně za dvojici i přehrání získané kartičky
čte nejdřív český překlad a potom anglické slovo. Čerstvý Audio element pro
každý cyklus, stejný odemknutý element pro oba jazyky; tah čeká na oba ended.
Dvou­sekundový náhled/velká karta,24 míst, skóre a obnova partií zachované.
Nové dohledání sestavy s omezeným počtem porovnání opravuje prokázaný případ,
kdy greedy výběr našel11 dvojic, ačkoli ve stejných13 kartách existovalo12.
Prázdná zásoba A–D dostane konkrétní vysvětlení a odkaz na Nastavení/zálohu;
nikdy se tiše nerozšíří na celý slovník. Popisek replay odpovídá oběma jazykům.

Rozhodnutí: Míla zadal vývoj i následné p+n. Balíček zahrnuje i předchozí
vlastní čekající IT/FR úpravu druhého čtení a výsledkovou dokumentaci EN.
Žádná nová MP3 ani změna katalogů, obrázků, osobních výběrů nebo soukromých
služeb. Původní nejisté operace se neopakují, nové přepnutí IT/FR nezadané.

Další krok: Programová brána, konkrétní commit a jediné registrované p+n
project-vocabulary-en/Pages nad auditovaným balíčkem; potom veřejné ověření.

Navrhované další kroky: Došetřit původní zařízení/hlášku, pokud start A dál
selhává. Na tomto Macu Safari skutečná zásoba A275 slov otevřela24 kartiček;
původní hlášené selhání tím není vysvětlené ani potvrzeně reprodukované.

Technický důkaz:28 scénářů pexesa PASS, původní výběr11→nový12 nad stejným
syntetickým vstupem; A–D zůstávají uvnitř svých zásob a bez zápisu do profilů.
Safari místně: help, CZ→EN HTTP200 a odemčení po skončení, vlastní panel/server
ukončené. Finální brána/head/účtenka v data/private/
vocabulary_en_memory_bilingual_20261205/completion.json. Uživatelský poslech
na původním zařízení po nasazení zůstává otevřený.

## 2026-12-05 10:44 CET — Dvojjazyčné pexeso EN veřejně vydané

Hotovo: Pexeso na produkci čte CZ→EN při otočení, odměně za dvojici a
přehrání sbírky. Vydané je také dohledání12 dvojic v osobním výběru a
vysvětlení prázdné místní zásoby. Veřejné klientské soubory jsou přesně
shodné s vydaným a631c359f2dcd21a78aa06333a03190db0a21abd.

Rozhodnutí: Dokončené schválené vydání3 vlastních commitů včetně IT/FR.
Původní job686056532be22e37e171efb38ab42715 zůstal attention/deployment uncertain,
push confirmed. Původní Pages47505402037 následně dokončily success nad
přesným SHA/deployment8307255527. Registrovaný reconcile_pages_release
přijal nový samostatný podepsaný důkaz nad původní SHA256 účtenkou; její
bajty a mtime se nezměnily. Žádné opakované p+n ani workflow, žádná aktivace
soukromých IT/FR služeb. Historická nejistá účtenka se zpětně nepřepisuje.

Další krok: Obnovit Vocabulary EN a vyzkoušet na používaném zařízení.
Pokud start A dál selhává, zjistit zařízení/prohlížeč a přesnou hlášku;
na tomto Macu před opravou skutečné A275 slov otevřelo24 kartiček.

Navrhované další kroky: Dočíst původní CI47505392207, které při posledním
čtecím auditu stále běželo. Výsledkový doc commit jen do příštího balíčku;
nové p+n ani CI kvůli tomuto zápisu nespouštět.

Technický důkaz:28 scénářů pexesa a125 testů brány PASS/převzato. Původní
výběr11→nový12 nad stejným13karetním vstupem, osobní A–D zachované.
13 veřejných souborů HTTP200 exact včetně runtime, metadat, vzorového páru
MP3 a3 klientských souborů každého IT/FR. Chráněné služby před/po shodné.
Místní Safari CZ→EN a odemčení PASS; nový pokus o GUI přejímku po vydání
přerušila změna Safari okna uživatelem. Původní hlášený případ A zatím
nereprodukovaný. Autorita data/private/vocabulary_en_memory_bilingual_20261205/
release-result.json, late-pages-verification.json, public-verification.json,
ci-final.json a completion.json. Původní publikace se neopakuje.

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

## 2027-01-01 11:26 CET — Zvířátka ve Vocabulary EN

Samostatný český režim bez skóre, časového limitu a mikrofonu používá
obrázky a českou výslovnost ze stávajících karet. Řazení od známých
zvířat po méně obvyklé je v `vocabulary-en-animals.json`. Obsahuje 40
konkrétních karet z aktivního tématu `topic-06`. Obecné názvy „zvíře“
a „malá zvířátka“ zůstávají v běžné galerii. Režim má vlastní výběr
nezávislý na filtrech a profilech A–D.

Při doplnění karty ověřit UID a český název. V `animal-sounds` patří
k UID otázka `-ask.mp3` (Vlasta) a skutečná nahrávka `-call.mp3`.
Zvuk zvířete negenerovat. Zkontrolovat druh, poslechnout vybraný úsek
a uložit zdroj, autora, licenci, začátek a délku. Odkazy v přehledu
zdrojů slouží k doložení původu. Přehrávač načítá pouze místní soubory.
Web Audio plánuje dvakrát název, otázku, dvě sekundy ticha a hlas zvířete.
Změna karty, skupiny, zastavení, skrytí stránky i odchod ruší starou
sekvenci včetně opožděného načtení.

Lokálně prošlo 136 testů Node včetně návratu k filtrům a opakování po
chybě. Všech 120 zvuků se dekóduje. Fyzický poslech na iPhonu a veřejné
vydání zůstávají samostatné kroky.
