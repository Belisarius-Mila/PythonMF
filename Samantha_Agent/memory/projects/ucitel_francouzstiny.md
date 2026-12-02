# UcitelFrancouzstiny

Projekt: `project-ucitel-francouzstiny`, aktivní. Rozšíření131 sloves/9 časů integrované do mainu151528f6; povolené p+n zastavené před push/nasazením kvůli souběžné Sovičce v mainu. Výsledkový zápis zatím pouze Data větev. Živý učitel zůstává na původních4 tématech; role a zvuk aktivní.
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

## Stav vydání — 2026-12-02 20:30 CET

Míla výslovně povolil p+n rozšíření sloves a témat. Commit151528f6 byl
bez konfliktu FF začleněný do mainu a aktivní proud přešel na UcitelFrancouzstiny.
Jediné nové registrované vydání67a831d4f0409f5843f5921257b774b4 skončilo attention
ve fázi push_requested. Účtenka hlásí push_state=uncertain, deployment=not_started.
Čerstvý GitHub však zůstává na2dd2db72; žádný nový push ani nasazení nepotvrzené.
V publikačním logu158 PASS. Během brány vzniklo v mainu10 cizích změn souvisejících
s mikulášskou Sovičkou: webové JS/HTML, OwlSpeech.csv, dokumentace a dvě MP3.
Čerstvý registrovaný GitHub audit přímo odmítá nečistý main. Rozpracovanou
Sovičku nepřepisovat, nestashovat, necommitovat za jejího vlastníka a nepřibrat
do francouzského vydání. Její vlastní zápis uvádí veřejné zveřejnění nepotvrzené.

Živá učebna stále vrací původní4 témata, nikoli nových131 sloves/9 časů.
Terra, mikrofon a FR čtení mají nadále příznak true; žádné nové placené
teacher/audio zkoušky ani samostatný restart neproběhly. Původní neúspěšnou
úlohu neopakovat. Vyčkat, až vlastník bezpečně oddělí práci Sovičky od mainu,
pak připravit a samostatně potvrdit nový přesný balíček pro vydání.

Soukromá autorita v hlavním checkoutu: french_tutor_topics_20261202/
release-result.json a release-blocked-verification.json. Obsahují původní
účtenku, čerstvý remote, rozsah/otisky souběžných změn a živé4 okruhy.
Tento výsledkový zápis vzniká pouze v Data větvi, protože main patří
souběžné rozpracované práci; nesmí se do ní promíchat bez bezpečné integrace.


Aktualizace po dokončení druhé relace: main je čistý na c1b45ca7, Sovička je
už uložená v samostatném lokálním commitu. Nový registrovaný audit je ready:
3 commity od2dd2db72 doc1b45ca7, project-ucitel-francouzstiny → Cockpit.
Oproti původně potvrzenému headu151528f6 se rozsah rozšířil. Čeká se na
Mílovo výslovné potvrzení nového společného push a nasazení; žádná nová
úloha dosud spuštěná není. Tento běžný Cockpit cíl nespouští samostatný
GitHub Pages workflow Sovičky (ten je workflow_dispatch). Audit je uložený
v main private french_tutor_topics_20261202/new-batch-audit.json.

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
