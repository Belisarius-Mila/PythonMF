# UcitelFrancouzstiny

## 2026-12-09 — Převzetí Datovy dokumentace

Checkpoint `da732a38` zachovává historii prvního zastaveného p+n z
2. prosince a následného auditu širší dávky. Rozšíření témat bylo vydáno
samostatně schválenou dávkou v `c1b45ca7`. Kontrola učebny a stavového API
dne 9. prosince potvrdila HTTP 200, 131 sloves a spojení, devět časů
a způsobů a sedm okruhů. Podrobnosti o původní účtence jsou v kanonickém
handoffu. Další krok je fyzická přejímka živé výuky a hlasu na Macu.

## 2026-12-03 10:45 CET — Odblokování nasazené učebny

Hotovo: Živě ověřené p+n opravy d6dc999e; serverové HTML obsahuje nový
recoveryPanel i omezené čekání a API pending_operations. Šedé nabídky dál
způsoboval zachovaný původní unknown ve stejné revizi uzavřeného tématu.
Nešlo o nové selhání nebo chybějící nasazení. Publikace záměrně nemazala
nejistý původní požadavek ani sama neukončovala žákovské téma.

Rozhodnutí: Na Mílovo hlášení přetrvávající blokace byla v reálném Safari
použitá jediná existující místní akce Změnit téma. Žádné nové modelové
zadání, retry původní přípravy, audio, změna kódu nebo další p+n.

Technický důkaz: Aktuální lekce revize1→2, pending_operations=0. Safari
potvrdilo aktivní menu, Připravit návrh s Terrou i Poslat Terře; stav zůstal
odblokovaný také po Obnovit stav. V historii je původní zadání; původní
receipt zůstal unknown beze změny. Effects stále6, zachované4 odpovědi a
stejné souhrny (0 samostatně/2 s pomocí/2 k opravě). Soukromá autorita
private/french_tutor_recovery_20261203/live-unblock.json. Přesná uživatelská
zadání nebo odpovědi nepatří do Git-safe zápisu. Nová unit regrese není
potřeba, používá se již nasazená a otestovaná akce; výsledkový checkpoint
projde registrovanou dokumentační bránou.

Další krok: Jana může v otevřené učebně zvolit další téma/domluvu. Pokud
starší otevřené okno ještě ukazuje starý stav, použít Obnovit stav.
Kontrola odpovědi/zvuk k úloze se aktivují až po zahájení nové lekce;
žádná nová lekce nebyla tímto odblokováním automaticky spuštěná.
Navrhované další kroky: nový výslovný živý test Terry jen dle domluvy;
původní nejistou přípravu automaticky neopakovat. Závěrečný zápis je místní
pro další balíček, není důvodem nového vydání. Fyzicky je přejaté obnovení
ovladačů a historie; živá nová výroba obsahu/audio tím ověřená není.


## 2026-12-03 09:27 CET — Lokální oprava blokace přípravy

Hotovo: Diagnostikovaná skutečná blokace učebny. Poslední příprava má
v soukromé DB stav unknown a vznikla2.12.ve20:51:59 CET; neexistuje k ní
intent/response ani známý Codex thread/turn. Safari po otevření skutečné
učebny potvrdilo starý pending a disabled nabídku/odeslání. Server state je
HTTP200 a současný čistě čtecí initialize/model-list/resolve_role vybral
Terra/medium úspěšně. Původní payload měl5295 znaků proti limitu24000.

Příčina prokázané trvalé blokace: UI drží pending bez konečného čekání,
Obnovit stav během busy hned vracelo bez dohledání a backend blokoval celý
lesson_id i po výslovném opuštění a nové revizi. Stará chyba před založením
modelového journalu byla sloučená do obecného unknown bez konkrétního důvodu.
Přesný historický důvod selhání spojení/volby modelu není dochovaný; nelze
ho vydávat za prokázaný timeout nebo za jisté neodeslání. Původní pokus se
neopakoval a jeho záznam se nepřeznačoval podle pouhé absence souboru.

Rozhodnutí: Oprava místně v existující Data větvi
`data/french-tutor-recovery-20261203`, základ3d738839. Main a běžící Cockpit
beze změny. Nový placený teacher/audio pokus, push, nasazení ani restart
nebyly provedené. Stávající WhatsApp vydání/párování a jeho foreground worker
zůstaly mimo tuto změnu; původní učební DB byla jen čtená.

Lokální oprava: čekání POST má100s/GET15s mez, stejný request_id/draft se
při timeoutu zachová. Obnovit stav umí pouze GET původní účtenky i během
čekání a pozdní HTTP odpověď už nepřepíše obnovený stav. Server vrací
bezpečný přehled nevyřízených operací a původní text i novému browseru;
UI ho ukáže v rozbalitelném panelu s Obnovit stav/Změnit téma. Žádné
periodické modelové polling nebo retry. Změna tématu zachová celý pending
včetně textu i DB historii. Jen výslovné abandon oddělí starší revizi;
pouhá nápověda či jiná revizní změna neopravňuje opakovat neznámou akci.
Případný pozdní modelový výsledek se uloží jako stale do původní historie.
Historie už nepadá při unknown bez evaluation.

Driver nyní zapisuje journal před připojením, rozlišuje connect/model_list/
role_resolution/thread_start/role_recheck/turn_start. Uchová typ chyby,
zdrojový soubor/funkci/řádek a typ příčiny bez raw výjimky, promptu či
credentials. Jen nový vlastní důkaz před jediným send_text dovolí terminal
rejected/not_dispatched. Po vstupu do send_text zůstává nejistota; žádný
nový tah ani automatický retry. Starý pokus bez důkazu zůstává unknown.

Technický důkaz:54 cílených Python testů včetně20 Node frontend scénářů
PASS. Nové regrese: preflight bez jediného dispatch, ztracené ACK není
not_dispatched, refresh během visícího POST, časová mez, čerstvý browser,
hint nesmí obejít unknown, explicitní abandon/nová domluva/pozdní stale.
Safari nad oddělenou syntetickou DB/FakeTeacher PASS: původní unknown/text,
čtecí refresh, Změnit téma odblokuje menu, jiná domluva a zahájení plánu,
historie ukazuje původní text bez chyby a bez replay. FakeTeacher není
placená přejímka Terry. Povinná programová brána, konečný commit a soukromý
diagnostický důkaz: private/french_tutor_recovery_20261203/completion.json.

Další krok: po samostatném schválení začlenit tento commit a předchozí
výsledkový3d738839 do aktuálního mainu, ověřit celý kandidát a jediné
registrované p+n. Poté obnovit učebnu a vědomě Změnit téma; původní zadání
zůstane v historii. Živý nový test Terry jen na konkrétní pokyn, bez
opakování původní nejisté přípravy. Riziko: oprava ještě není v běžícím
Cockpitu a původní přípravu bez zachovaného journalu nelze zpětně doložit.

## Předchozí stav a schválený rozsah


Projekt: `project-ucitel-francouzstiny`, aktivní. Rozšíření témat a výběru sloves je od 2. 12. nasazené; poslední společné vydáníd6dc999e (3.12., oprava obnovy): živě 131 sloves/spojení, devět časů/způsobů a sedm okruhů. Fyzická Mac přejímka skutečné Terry a hlasu zůstává otevřená.
Kanonický handoff: `../handoffs/workstreams/project-ucitel-francouzstiny.md`.
TVBCP: `../tvbcp/workstreams/project-ucitel-francouzstiny.md`.
Míla 2. 12. 2026 schválil grafické uspořádání z návrhu
`Francouzsky_ucitel_Janicka_navrh_2026-12-02.txt` v Downloads a výslovně zadal
založení projektu, proudu, vlastního MD a TVBCP.

## Cíl a schválené uspořádání

Soukromá webová učebna pro Janu v Cockpitu, přístupná přes Janičku.
Vlevo domluva a chat, uprostřed velká pracovní tabule, odpověď, analýza a
pokrok, vpravo sbalitelná gramatika s příklady. Alternativa Velká tabule
přesune gramatiku pod práci. Velikost hlavního textu 32/40/48 px.
Všechny panely vycházejí z jedné revize lekce; přepínání panelů ani zvuk
nespouštějí nové vyhodnocení. V uživatelské učebně nejsou vývojové nástroje.
Vývojový proud Human–Adam je samostatný kontext pro údržbu tohoto projektu,
nikoli rozšíření oprávnění učitele.

## Výběr sloves, časů a dalších témat — 2026-12-02 20:17 CET

Míla požaduje všechna slovesa slovní zásoby místo dvou pevných voleb,
výběr času, další témata podle domluvy a jediné tlačítko Změnit téma.

- Nabídka slučuje 107 infinitivů z read-only `VocabularyFR/VerbeFR.csv`
  s aktivními slovesnými kartičkami slovníku Jany. Aktuálně 131 sloves a
  slovesných spojení; každá aktivní slovesná kartička má vazbu na nabídku.
  Známé osobní tvary se vybírají pod infinitivem, původní UID zůstávají.
- Devět časů a způsobů: présent, passé composé, imparfait, futur simple,
  futur proche, plus-que-parfait, conditionnel présent, subjonctif présent,
  impératif. U úplné místní tabulky začne lekce přímo; chybějící tabulku
  připraví Terra až výslovným tlačítkem a poté Jana samostatně zahájí návrh.
  Výběr v menu nikdy nevolá model. Omezené falloir nabízí jen doložené il.
- Slovíčka a věty zůstávají. Přibyly předložky, spojky a souvětí, číslovky
  a vlastní téma. Volitelné přání určí způsob procvičování; chat dovoluje
  libovolnou další domluvu i během práce. Terra dostává přání, omezený
  slovník, slabší dovednosti a názvy posledních témat, nikoli nástroje vývoje.
- Z uživatelského rozhraní zmizelo Ukončit téma · zachovat výsledky.
  Změnit téma uloží nedokončenou část, odpovědi a rozbory do historie a
  nabídne novou volbu. Při čekajícím úvodním chatu bez lekce zůstává dříve
  ověřený bezpečný přechod do místního tématu Slovíčka Jany. Pozdní výsledek
  nikdy nepřepíše nové téma; původní ID zůstává dohledatelné bez replay.
- Zahájit navržené téma je velké kontrastní tlačítko přes šířku karty,
  umístěné nad výběrovým formulářem. Zahájený či před změnou odložený návrh
  se v nové lekci nenabízí znovu. Volby a přání přežijí obnovení stránky.
- SQLite zachovává dosavadní strukturu a všechny staré lekce; nové snímky
  navíc drží infinitiv/čas, otisk časovacího zdroje, tabulku a čitelný název.
  Pokrok rozlišuje sloveso, čas, osobu a psaní/hlas; chybnější látka má přednost.
  Kanonické zdrojové slovníky se nemění. Žádné skutečné žákovské odpovědi
  ani soukromá DB nepatří do Gitu.

Ověření: 50 cílených Python testů včetně spuštění 17 Node scénářů; skutečné
Safari nad oddělenou syntetickou učebnou: nabídka sloves/časů, start être ve
futuru, změna nedokončeného tématu, volba předložek a samostatné zahájení
výrazného návrhu. FakeTeacher není zkouška skutečné Terry ani hlasu.
Konečný programový výběr, účtenka a commit jsou v soukromém
`data/private/french_tutor_topics_20261202/completion.json` v Data kopii.
Nové p+n ani placené modelové/audio zkoušky tento krok neprovádí.

Další krok: samostatně schválené p+n hotového rozšíření; poté přejímka
skutečné Terry a hlasu v Janičce. WhatsApp vývoj zůstává oddělený v původní
Data větvi, jeho commit c3ff6c6c toto rozšíření nezahrnuje.

## Druhá fáze: Terra, zvuk a libovolná změna tématu

Míla 2.12. zadal zapojit Terru a zvuk a výslovně požadoval možnost opustit
nedokončené téma. Probraná část se zachová; dokončení není podmínkou nového tématu.

- Živý chat funguje i před první lekcí. Terra vrací strukturovaný návrh,
  který Jana samostatně zahájí. Rozbor odpovědi hodnotí přesné aktuální zadání,
  přijímá i správnou odlišnou formulaci a rozlišuje nejistotu.
- Opustit lze i čekající úvodní domluvu před první lekcí; bez nového AI tahu
  se zahájí vybrané místní téma a starý modelový výsledek se nepoužije.
- Změnit téma / Ukončit téma zachová odpovědi, rozbory a pokrok. Nový snímek
  lekce je samostatný. Ukončení funguje i během placeného vyhodnocení; pozdní
  výsledek patří do historie původního tématu a nemění nové. Rozepsané staré
  odpovědi se nepřenesou do nového zadání. Historii lze rozkliknout.
- Mikrofon je výslovný: nahrát (nejvýše 60 s / 6 MB), poslechnout, přepsat,
  případně opravit text, potvrdit přepis a teprve poté samostatně zkontrolovat
  odpověď. Lze přejít zpět na psaní. Audio mikrofonu je pouze v paměti,
  nikdy v localStorage, DB nebo diagnostice; při přepisu odchází do OpenAI.
- FR přepis používá gpt-transcribe bez českých klíčových slov a bez API retry.
  Hodnotí se potvrzený přepis, ne výslovnost, pravopis nebo neslyšitelné
  koncovky. Nejistý přepis se nepočítá jako prokázaná chyba. Psaní a mluvení
  mají oddělené výsledky a splatnost; slabší látka se nabízí přednostně.
- FR syntéza Azure HenriNeural čte vzor, gramatický příklad i jednotlivé
  tvary osob, má cache podle textu. Poslech před odpovědí se počítá jako pomoc.
  Původní ověřené MP3 slovníku a místní francouzský hlas zůstávají dostupné.
- Model používá vlastní centrální roli french_tutor, Terra/medium Standard,
  s minimálním čtecím profilem pouze prázdného kontextu, bez síťových,
  vývojových, shell, MCP, pluginových, skillových a paměťových nástrojů.
  Do promptu jde omezený výběr slovníku, poslední domluva a čitelný pokrok.
  Tato role nepřebírá oprávnění Human–Adam ani roli vydávajícího agenta.
- Před externí akcí se atomicky založí effects s původním ID; placené volání
  se automaticky neopakuje. Raw odpověď se zachová před kontrolou formátu.
  Trvalé ID Codex vlákna/tahu/client zprávy dovolí čtecí dohledání původního
  výsledku. Ephemeral vlákno pro tuto obnovu nepoužívat. Konverzace s Terrou
  je také v místní historii Codexu, vedle soukromé DB učebny.
- Migrace statusu tématu proběhne při první akci; obyčejné otevření stavu DB
  nemění. Základní tabulky zůstávají; přibývají effects, speech_audio a skill_labels.
  Pouze výslovné dohledání původní operace může zapsat její nalezený výsledek.
- Při souběhu s vydáním se nové provider volání a vydání navzájem odmítnou
  přes stávající release lock a zámek učitele. Ukončení tématu není nový AI tah.

### Ověření a stav aktivace

Cílená sada 42 Python testů včetně 13 Node scénářů pokrývá nový chat/plán,
režimy, změnu tématu, souběh, migraci, obnovu původního tahu, žádné raw audio
v úložišti, přesné routy a izolaci rolí. Konečný programový výběr, účtenka a
commit jsou v `data/private/french_tutor_phase2_20261202/completion.json`.
Po opravě dohledávání Míla výslovně povolil jeden nový řízený test Terry:
prošel jediný tah Terra/medium, 3 úlohy parler a gramatika, 6693 vstupních a
454 výstupních tokenů, bez nástrojových položek. Přesný dokončený tah se
následně skutečně přečetl bez nového turn/start. Azure syntéza a gpt-transcribe
prošly na jedné syntetické FR větě (4,104 s), žádná soukromá žákovská nahrávka.
První preflight selhal ještě před turn/start (explicitní experimental_api
pro vlastní profil chyběl). Následující ephemeral pokus skončil timeoutem;
není potvrzený a jeho historie se podle serveru nedá číst. Zůstává oddělený,
nezpětně nepotvrzený, neopakovat. Úspěšný nový test je samostatné oprávnění.

Standard cena Terra 25 / 1,25 cached / 125 credits za MTok ověřená 2.12. na
https://learn.chatgpt.com/docs/pricing; gpt-transcribe $0,0045/min dle
https://developers.openai.com/api/docs/models/gpt-transcribe. Zkouška Terry
měla numericky 0,224075 credits bez cache; nejistý starý pokus se do tohoto
potvrzeného výsledku nezapočítává a jeho náklady nejsou doložené.

**Kód fáze 2, role Terry i oprava mikrofonu jsou vydané a aktivní.**
Sdílený registr obsahuje vlastní french_tutor podle přijaté skutečné zkoušky.
Před aktivací proběhl po výslovné globální větě registrovaný upgrade vlastněné
aktivní e-mailové kopie naef09a359. Nový parser všech rolí je skutečně ověřený;
bez tohoto kroku by starší e-mailová kopie nový název odmítala. Původní role,
služba i obchodní evidence zůstaly zachované. Aktivátor zkontroloval protokol,
otisk ověřeného driveru, vlastníky parserů a původní centrální config.
Nové p+n přes Lunu vydalo konfiguraci i opravu dostupnosti FFmpeg jakoe3dae83a.
Další modelová zkouška, placený přepis ani syntéza se neprováděly.

Vývoj je v existující Data kopii, větev data/ucitel-francouzstiny-phase2-20261202.
Kód je FF začleněný do mainu; push i nasazení finálníe3dae83a potvrzené. Fyzická Mac přejímka mikrofonu,
zvuku, přepínání témat a fokusu je otevřená; browser host je nedostupný.
Scénář je v Downloads: UcitelFrancouzstiny_faze2_prejimka_2026-12-02.txt.

### 2026-12-02 16:01 CET — Ověřené p+n kódu fáze 2

Míla zadal p+n. Registrované submit_release(wait=True), přesný job
5f6c460e600eae1e037d3907beb192b1, completed; 2 commity, push/deploy confirmed,
head 9bad8a35, code stamp 3c945938b8f73b76, smoke5/5, chráněné služby beze změny.
Publikační brána převzala podepsanou účtenku148 PASS s pokrytím20 modulů.
GitHub přesně9bad8a35; učebna HTTP200 a HTML přesně shodné se zdrojem.
Živý protokol french-teacher-2 a otisk ověřeného driveru odpovídají zdroji.
API523 karet, Azure FR poslech dostupný, live_teacher=false, microphone=false.
Role a mikrofon záměrně čekají na kompatibilní parser e-mailové runtime kopie.
Vlastněná e-mailová služba je loaded/enabled=true. Její pozastavení/upgrade/
obnovení není povolené tímto p+n; systémový upgrade vyžaduje samostatnou
přesnou větu dle global_safety_brake.md. Žádné nové AI zkoušky nejsou potřeba.

Před FF byl několik minut neměnný prázdný index.lock bez Git procesu
zachovaný přejmenováním do soukromé diagnostiky; žádný soubor se nesmazal.
Čisté legacy Human–Adam i Knihovna se registrovaně FF zarovnaly na main.
Post-release dokumentační commit je místní pro další balíček; toto vydání
se neopakuje. Autorita: private french_tutor_phase2_20261202/completion.json,
release-result.json a live-code-verification.json. Fyzická Mac QA čeká.


## 2026-12-02 16:21 CET — Terra aktivovaná, e-mailová služba kompatibilní

### Hotovo

Po Mílově přesné globální větě proběhl registrovaný pause/prepare/upgrade
vlastněné aktivní e-mailové služby z0109311e naef09a359.399 Python souborů
odpovídá manifestu, owned/loaded/enabled. První skutečný heartbeat již dokončený
slot přeskočil jako already_completed.513 původních položek zůstalo přesně,
pravidla, oznámení, ruční záležitosti i nastavení zachované; kurzory neklesly.
Původní běhová kopie a servisní záloha zůstávají. Sdílené modelové role se
kromě přidání french_tutor nezměnily. Skutečný instalovaný parser načte všechny.

Aktivátor přidal jen přijatou roli french_tutor, Terra/medium Standard podle
trialu46674485-3069-443e-8eac-97c768c243cf. Živý runtime hlásí live_teacher=true,
speech_available=true. Katalog potvrzuje stejný schválený model/úsilí/policy digest;
žádný nový teacher thread/start, turn/start ani placená zvuková zkouška.
Testy základní učebny nyní výslovně používají neaktivního syntetického učitele,
aby skutečně aktivovaná role nemohla při validaci spustit modelové volání.

Mikrofon v živém Cockpitu zatím není aktivní: launchd má potvrzené PATH jen
/usr/bin:/bin:/usr/sbin:/sbin, FFmpeg je v/usr/local/bin. Úzká místní oprava
hledá standardní Homebrew umístění a používá tutéž cestu pro readiness i dekódování;
systémový PATH a LaunchAgent Cockpitu nemění. S minimálním launchd PATH se
skutečné původní syntetické FR MP3 správně dekóduje, bez placeného API.
Načtení této opravy do běžícího Cockpitu vyžaduje samostatné další p+n.

### Rozhodnutí

Míla výslovně povolil pozastavení, aktualizaci a obnovení e-mailové služby
s následnou aktivací Terry přesnou větou globální brzdy. Tento souhlas
nepřepisuje historii nejistých pokusů ani neopakuje placenou zkoušku.
Oprava dostupnosti FFmpeg je nutná pro nasazené nahrávání; role a FR čtení
mohou fungovat už před jejím vydáním. Nové p+n v tomto kroku neprovádět.

### Další krok

Samostatně povolené p+n lokálního konfiguračního/aktivačního balíčku s opravou
vyhledávání FFmpeg, potom čtecí ověření microphone=true a Mac přejímka.

### Navrhované další kroky

- Ověřit přímo v prohlížeči Jana: domluvu, hlas, revizi přepisu a změnu tématu.
- Při nejistotě číst původní operaci, nikdy automaticky nespouštět nový modelový tah.

### Technický důkaz

42 cílených Python testů včetně13 Node scénářů; skutečné dekódování s launchd PATH,
instalovaný parser všech rolí a čtecí katalog přesně podle přijatého trialu.
Konečný programový výběr/účtenka/commit: private french_tutor_phase2_20261202/
completion.json. Servisní, preservation a activation účtenky jsou ve stejném
private adresáři; žádné e-mailové obsahy nebo klíče nepatří do Gitu.
Fyzická Mac QA zůstává otevřená; živý mikrofon čeká na vydání opravy.

### 2026-12-02 16:39 CET — Celá fáze 2 živě dostupná

Míla zadal další p+n hotového balíčku. Nový job429f2dbb5bf7bec47039f0ca15a69f89
completed,2 commity, push/deploy confirmed, e3dae83a, code stamp93018a5dc7c0035d,
smoke5/5 a chráněné služby beze změny. Publikační brána převzala podepsaných278 PASS.
GitHub přesněe3dae83a. Učebna HTTP200 a HTML přesně ze zdroje, API523 kartiček,
french-teacher-2 i driver digest shodné. Živě live_teacher=true, microphone=true,
speech_available=true; politika dovoluje mikrofon jen vlastnímu dokumentu.
E-mailová služba owned/loaded/enabled, instalovaná kompatibilní kopieef09a359.
Nová aktivace role ani servisní upgrade se při tomto p+n neopakovaly.

Další krok: obnovit učebnu v Janičce a provést fyzickou Mac přejímku podle TXT
v Downloads. Diktování teprve po výslovném tlačítku, přepis opravit/potvrdit,
potom odeslat ke kontrole. Opuštění tématu zachovává probranou část.
Nový placený teacher/audio test nebyl proveden; fyzická QA tím není nahrazená.
Důkaz private french_tutor_phase2_20261202/voice-release-result.json,
voice-live-verification.json a completion.json. Závěrečný dokumentační commit
čeká na příští balíček; sám není důvodem k dalšímu p+n.

## Historie první fáze: funkční základ

- Vstup Janička → Francouzština Jana · Učitel → `/ucitel-francouzstiny/`.
- Jeden pevný serverový žák Jana, psané odpovědi. Přítomný čas parler a aller
  v šesti osobách, šest krátkých vět a slovíčka z existujícího katalogu.
- Současný chat je výslovně označený průvodce první fáze: ukládá dotazy
  odděleně od odpovědí a nabízí připravený výklad. Nepředstírá živou Terru.
  Pro první základ byl navržen užší rozsah bez aktivace nové modelové role.
- Slovíčka a věty se porovnávají s konkrétním vzorem. Neshoda je ke kontrole
  varianty, nikoli prokázaná jazyková chyba. U konečného tvaru slovesa se
  kontroluje daná osoba. Diakritika zůstává významná.
- Nápověda nebo otevření gramatiky před odpovědí označí práci s pomocí.
  Poslech FR vzoru před odpovědí ve slovíčkách a větách nejdřív uloží nápovědu.
  Samostatně správné odpovědi mají opakování za 3 dny, s pomocí za 1 den,
  chyba či varianta ke kontrole hned. Chybná látka se také vrací po dvou
  dalších úlohách, pokud tolik úloh ještě zbývá; nejvýše 20 zadání v lekci.
- Nová lekce nabídne nejdřív splatné opakování stejného tématu, pak novou
  látku a nakonec dosud nesplatné položky. Řazení je doložitelné v pokroku. Souhrn sčítá všechny dovednosti,
  i když detail ukazuje nejbližších 100; názvy látky jsou čitelné pro žáka.
- Hotová FR nahrávka slovíčka je vázaná na UID, přesný zdrojový text a SHA.
  Čtení vzoru nebo opravy používá až po odhalení odpovědi francouzský hlas
  dostupný v prohlížeči. Bez FR hlasu oznámí nedostupnost, nenahrazuje češtinou.
- Živá Terra, diktování s kontrolou přepisu a hodnocení výslovnosti ještě
  nejsou aktivní. Není provedeno volání modelu, placená syntéza ani nahrávání.

## Data a obnova

Zdroj `../docs/data/vocabulary-fr-v2.json` se pouze čte. Vazba je přes stabilní
UID a SHA revize katalogu. Výchozí skutečný katalog má 523 aktivních karet;
uložená lekce drží vlastní snímek osnovy a vzorů pro pozdější bezpečnou obnovu.
Původní webové hry, jejich osobní filtry a browserové personal-hard se nemění.

Soukromá autorita: `data/private/french_tutor/lessons.sqlite3`, první výslovná
akce vytvoří adresář 0700 a DB 0600. Samotné GET nic nezakládá.
Tabulky: lessons (žák, téma, revize, pozice, snímek, fronta), attempts
(odpověď, rozbor, režim writing, pomoc), progress (dovednost, samostatnost,
pomoc, chyby, nejisté varianty, splatnost), messages, operations.
Odpověď, pokrok, revize a účtenka se ukládají atomicky v jedné transakci.

Každá akce má trvalé request ID a přesnou revizi. Stejné ID se stejným
obsahem nemění stav podruhé; jiný obsah nebo souběžná změna se odmítne.
Drafty odpovědi a chatu jsou oddělené v místním úložišti prohlížeče.
Nejistý požadavek blokuje další zápis; Obnovit stav jen dohledá původní ID,
nikdy automaticky neposílá znovu. Pokud účtenka dosud neexistuje, zůstane
blokace a draft zachovaný; nenabízí se nebezpečné nové ID pro stejný pokus.

HTTP povoluje pouze pevné akce a pole, stejný Origin, žádný klientský žák,
model, kořen, SQL nebo nástroj. Učebna používá stávající soukromý přístup
Cockpitu; nejde o další přihlašovací systém nebo veřejný web. Nevystavovat
samotné API jako veřejnou službu. Mikrofon je v této fázi zakázaný i hlavičkou.
Soukromé odpovědi, databáze a drafty nepatří do Gitu ani do diagnostických logů.

## Ověření a otevřená přejímka

20 cílených Python testů včetně 8 Node scénářů: obnova, ztracená odpověď,
idempotence, souběh dvou klientů, rollback, započítání poslechu jako pomoci,
zachování nově psaného dotazu během ukládání předchozího a souhrn nad 100 dovedností,
nejistá varianta bez
penalizace, zachování zdroje, všechny 4 skutečné okruhy a skutečné HTTP
routování Cockpitu. Finální programovou doménovou bránu a commit dokládá
soukromá `data/private/ucitel_francouzstiny_phase1_20261202/completion.json`.
Grafická kontrola nebyla dostupná (browser host unavailable, Safari cgWindowNotFound).
Fyzická přejímka velikosti textu, mobilní klávesnice a FR hlasu zůstává otevřená.

Vývojová větev `data/ucitel-francouzstiny-phase1-20261202`, commit `e47fd054`,
je začleněná do mainu. Po prvním zastaveném p+n Míla výslovně povolil
jednorázový registrovaný restart Adamem a nové p+n přes Lunu. Nové vydání
`b866bcdd7ddccc22bc61e16994471eff` je completed přímo v proudu učitele,
push/deploy confirmed, 3 commity do `b6e1a5be`, smoke5/5. GitHub a běžící
kód potvrzené; katalog36, Janička/učebna HTTP200, HTML přesně ze zdroje,
API523 karet/4 okruhy, FR MP3 s přesným otiskem. Camino/autosave beze změny.
Původní `2acd1174ab598bd4583bfb49d41f38fc` zůstává historicky nejistá,
nezměněná a nesmí se opakovat. Účtenka nového vydání ji zpětně nepotvrzuje.

Zdrojový důkaz: 2210 PASS; publikační brána převzala podepsanou účtenku
s pokrytím původního kódu a následných 67 dokumentačních testů.
Tehdejší další krok: fyzická přejímka na Macu, pak vymezit živou Terru a diktování.
Současný závěrečný dokumentační zápis je místní pro další GitHub balíček;
nevyvolává další p+n ani restart.
Modelová role se později aktivuje samostatně podle role registry, doložených
nákladů a skutečné zkoušky kompatibility, bez vývojových oprávnění a bez
převzetí obecného profilu R2/Human–Adam.


## 2026-12-02 20:51 CET — Rozšíření témat nasazené

### Hotovo

V živé učebně je všech 131 sloves/spojení, devět časů a způsobů a sedm
okruhů. Výrazné Zahájit navržené téma a Změnit téma jsou dostupné; Terra,
mikrofon a FR čtení mají příznak true. Žádné nové placené zkoušky.

### Rozhodnutí

Míla schválil společný balíček Sovičky a Datova učitele. Původní neúspěšné
p+n se neopakuje; nové registrované vydání do c1b45ca7 je potvrzené.
WhatsApp c3ff6c6c zůstává v oddělené větvi mimo vydání.

### Další krok

Fyzicky na Macu přejmout živou výuku, změnu tématu a hlas.

### Navrhované další kroky

Další plán beze změny; dokončené p+n ani modelové pokusy neopakovat.

### Technický důkaz

Job31f0dcd2b3c4645ece5b8016a3e33572 completed, push/deploy confirmed,
3 commity do c1b45ca7, 158 PASS převzato, smoke5/5 a chráněné služby
beze změny. API vrací131 sloves/9 časů/7 okruhů, učebna HTTP200 s novými
ovladači. Protokol french-teacher-2 a driver digest odpovídají. Původní
attention job67a831d4f0409f5843f5921257b774b4 zůstává historicky zachovaný.
Soukromý důkaz data/daily_3am/revisions/20261202_manual/
release_cockpit_receipt.json a french_live_summary.json. Mac přejímka
živého modelu a zvuku není nahrazená HTTP auditem. Závěrečný lokální
výsledkový commit čeká na další balíček, nové p+n není potřeba.


## 2026-12-02 21:07 CET — Navazující společný balíček vydaný

Hotovo: Učitel zůstává nasazený se všemi novými volbami; poslední společný
balíček49dbd07f doplnil opravu CSV Sovičky a výsledkové zápisy.

Rozhodnutí: Dokončené již schválené p+n, bez další teacher/audio zkoušky
a bez opakování původních nejistých úloh.

Další krok: Fyzická Mac přejímka skutečné Terry, hlasu a změny tématu.

Navrhované další kroky: Beze změny. WhatsApp zůstává oddělený.

Technický důkaz: Job6aaa168b1f1c46c51a6061a188040317 completed, push/deploy
confirmed,108 PASS převzato, smoke5/5, chráněné služby beze změny. Kód
učitele se proti ověřenému c1b45ca7 nemění. Automatické CI46959305445:
queued; zelený výsledek zatím nepotvrzený. Konečný důkaz ve společné soukromé revisions/20261202_manual.
Výsledkový lokální commit není důvodem k novému p+n.

## 2026-12-03 10:21 CET — Oprava obnovy nasazená

Čekání má konečnou mez, čtecí obnova původní účtenky funguje i během
visícího POST a původní zadání se uchová i novému browseru. Jen výslovné
opuštění oddělí starší neznámou akci; pozdní výsledek patří do historie.
P+n d6dc999e potvrzené:281 PASS v programové bráně, převzatá podepsaná
účtenka a smoke5/5. Živé HTML a driver jsou přesné, API zachovává původní
unknown i jeho text. Fyzická přejímka a nový živý učební pokus čekají;
původní příprava se neopakuje. Důkaz private/combined_pn_20261203/.


## 2026-12-03 12:46 CET — Dlouhá příprava Terry a přesný stav čekání

Hotovo: Původní skutečný návrh šesti zadání je čtecí obnovou dohledaný a
v Safari připravený ke spuštění; žádná nová generace se neopakovala. Nová
oprava při přípravě ukazuje přesně „Příprava podkladů, čekejte...“.

Rozhodnutí: Naměřený dokončený tah trval320892ms, původní čekání90s
bylo kratší než práce Terry. Čekání učitele420s, browser450s; po timeoutu
jediné ověření původního přijatého tahu. Probíhající stav vyžaduje přesnou
identitu thread/turn/client. Obnova během čekání zachová původní odpověď
POST. Dohledaný dokončený chat odstraní jen shodný odeslaný draft; nové
rozepsané změny zůstávají. Nejistota zůstane odlišená od prokázané práce.

Další krok: Dokončit již schválené p+n přes jediný registrovaný vstup Luny.

Navrhované další kroky: Jana může zahájit připravený původní plán. Další
živá výroba obsahu a audio nejsou touto kontrolou nově volané. Starý
nejistý pokus bez žurnálu zůstává samostatný; tato obnova jej nepotvrzuje.

Technický důkaz:57 cílených Python PASS včetně25 Node scénářů. Safari
synteticky ověřilo přesnou hlášku během čekání a návrat ovladačů; skutečné
Safari zobrazilo obnovený původní plán6 zadání a aktivní zahájení. Model,
úsilí, oprávnění a bezpečnostní profil beze změny. Soukromá autorita
private/french_tutor_wait_20261203/completion.json; konečnou bránu a vydání
doplní výsledkový zápis. Žádný nový teacher/audio call ani replay.


## 2026-12-03 12:53 CET — Čekání a obnova vydané a přejaté

Hotovo: Běžící učebna při přípravě obsahuje přesně „Příprava podkladů,
čekejte...“. Původní plán6 zadání zůstal po vydání i obnově Safari
připravený s aktivním Zahájit navržené téma. Žádné původní zadání se
neposílalo znovu;4 odpovědi a výsledky jsou zachované.

Rozhodnutí: Dokončené již schválené p+n tří commitů přes registrovanou
Lunu; další placená příprava či zvuk se tímto nekonaly. Model učitele,
úsilí a oprávnění zůstávají stejné.

Další krok: Jana může zahájit původní připravené téma; otevřená učebna
v Safari již načetla novou verzi.

Navrhované další kroky: Další živou lekci či audio přejmout při používání.
Závěrečný dokumentační commit počká na příští balíček; nové p+n neopakovat.

Technický důkaz: Job44728685d8e3e786ff4151a956992ef0 completed, push/deploy
confirmed do1d575429, převzatá podepsaná cílená brána110 PASS s navazujícím
pokrytím, smoke5/5, protected_services_unchanged=true. GitHub i runtime
shodné, code stamp d3576050010d0785, HTTP HTML přesně ze zdroje, driver
digest shodný. API pending0, návrh6; Safari po reloadu aktivní zahájení
a prázdný odeslaný draft. Hláška za běhu byla fyzicky ověřená synteticky,
nový skutečný modelový tah nebyl zkušebně volaný. Soukromá autorita
private/french_tutor_wait_20261203/release-result.json,
live-verification.json a completion.json.


## 2026-12-03 13:24 CET — Obrácený chat a rozlišení vzdálené latence

Hotovo: Lokálně je dialog obrácený: nejnovější zpráva první, psaní nad
historií. Nový obsah vrátí jen posuvník historie nahoru, nezměněný refresh
zachová čtené místo. Pořadí v databázi ani v kontextu modelu se nemění.

Rozhodnutí: Pětiminutová příprava není doložený běžný čas učitele. Původní
tah320892ms měl přes306s před začátkem agentMessage a asi14,6s vypsání.
Přesná vzdálená příčina není uložená; nelze tvrdit frontu, dlouhé uvažování
ani slíbit rychlost po zkrácení promptu. Ostatní4 dohledané tahy trvaly
6,5–21,6s; poslední7,8s. Podobně dlouhý plán3161 znaků vznikl za21,6s.
Role Terra/medium, Standard i její bezpečnostní profil zůstávají stejné.

Další krok: Dokončit místní bránu a commit; ostré p+n tohoto nového kroku
není nově zadané. Případný jediný syntetický test Terra/low čeká na Mílův
výslovný souhlas podle pravidla rolí v AGENTS.md. Katalog low podporuje;
test ani aktivace neproběhly a žádné zrychlení low není naměřené.

Navrhované další kroky: Schválený low test může připravit návrh změny role,
jedna zkouška nedokládá trvalou rychlost ani celou pedagogickou kvalitu.
Případné nasazení zůstává samostatný krok. Živou rozehranou lekci Jany
neměnit, staré přípravy ani placené akce neopakovat.

Technický důkaz:26 Node scénářů PASS včetně skutečného renderu, zachování
čteného místa, nové odpovědi nahoře a neměnného chronologického vstupu.
Safari fyzicky na samostatném FakeTeacher ukázalo pořadí nejnovější odpověď,
nový dotaz, starší dialog. Testovací tab zavřený, vlastní server zastavený;
skutečná učebna zachovaná. Soukromá autorita
private/french_tutor_latency_20261203/original-latency.json,
recent-latency.json, low-test-proposal.json a completion.json.


## 2026-12-03 14:00 CET — Pouze Adamovy dva commity vydané, původní upozornění zachované

Hotovo: Na Mílův pokyn p+n pouze mé práce jsou606dde52 a1f2193a1 na GitHubu.
Běžící učebna poskytuje přesně nové HTML s obráceným dialogem, psaním nad
historií a nejnovější zprávou nahoře. Původní serverová účtenka nasazení
a její čtecí opětovné ověření potvrzují tentýž commit a smoke5/5.

Rozhodnutí: Jen jediný submit_release(wait=True), žádná cizí práce, další
generace, low test, změna role ani opakovaný push/restart/nasazení. Terra
zůstává medium. Luna zůstala historicky attention: závěrečné souhrnné
porovnání exact main nebo ochranného snímku nebylo potvrzené. Která část
selhala, není uložená; chybí její výchozí ochranný snímek. Účtenku nelze
zpětně přepsat na zelenou. Adam doložil GitHub, původní nasazení a živé HTML;
aktuální chráněné služby jsou zdravé a během čtecí kontroly stabilní. To
nenahrazuje chybějící důkaz nezměněnosti přes celé vydání.

Další krok: Učebnu obnovit pro nové uspořádání a pokračovat v uložené lekci.
Nové p+n ani restart kvůli této původní nejisté souhrnné kontrole neopakovat.

Navrhované další kroky: Jediný syntetický Terra/low test stále čeká na
výslovný souhlas; toto p+n jej nepovolilo. Výsledkový dokumentační commit
počká na příští balíček.

Technický důkaz: Jobd9f98c2b7f48581e155bb364b94a5dd9 attention/verification,
push confirmed, deployment_state uncertain v původní účtence. Převzatá
podepsaná brána124 PASS. Nezávislý registrovaný readback původního nasazení:
state deployed, main1f2193a1, verification_reused=true, smoke5/5, nový PID
36216 oproti18723, code stamp d3576050010d0785. Čerstvý GitHub audit aligned,
přesně2 schválené commity. HTTP HTML přesně ze zdroje, reverse živý.
Soukromá autorita private/french_tutor_reverse_release_20261203/result.json,
original-deployment-readback.json, live-diagnostic.json, protection-current.json
a completion.json. Původní Luna attention i její obecná chyba zůstávají.
