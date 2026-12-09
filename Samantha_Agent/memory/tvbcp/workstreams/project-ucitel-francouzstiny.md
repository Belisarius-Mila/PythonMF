# TVBCP: UcitelFrancouzstiny

Pracovni proud: `project-ucitel-francouzstiny`
Typ: `Project`
Rezim: `active`
Priorita: `1`

## Cil a hranice

Soukromá webová výuka francouzštiny pro Janu v Cockpitu. Schválené rozložení:
chat vlevo, velká tabule a rozbor uprostřed, sbalitelná gramatika vpravo.
Existující slovník Jany se pouze čte, pokrok má vlastní soukromou databázi.
Učitel nemá vývojové oprávnění. Míla výslovně zadal založení tohoto TVBCP.
Projektová paměť: `projects/ucitel_francouzstiny.md`.
Kanonický handoff: `handoffs/workstreams/project-ucitel-francouzstiny.md`.

## Milniky

| Krok | Stav |
| --- | --- |
| Schválený layout a založení proudu, MD, TVBCP | Nasazené |
| Základ tabule, konečná cvičení, slovník, historie a obnova | Nasazené, Mac přejímka čeká |
| Živá Terra bez vývoje, analýza, diktování a změna tématu | Nasazené a aktivní včetně mikrofonu; Mac přejímka čeká |
| Push a nasazení | Oprava obnovyd6dc999e potvrzená, smoke5/5 |
| Fyzická přejímka | Čeká na Mac |

## Chronologicke zaznamy

## 2026-12-02 12:39 CET — První funkční základ

### Hotovo

Jana má připravenou učebnu se společným stavem tabule, rozboru a gramatiky,
čtyřmi okruhy a soukromou historií. Souhrn pokroku zahrnuje i dovednosti
mimo stovku nejbližších položek. Poslech vzoru se započítává jako pomoc. Odpovědi s nápovědou se odlišují od
samostatných; neshoda volné varianty se neoznačuje jako prokázaná chyba.
Lze navázat po výpadku bez druhého odeslání. Projekt má vlastní proud a
kanonické dokumenty. Běžící Cockpit nebyl změněn.

### Rozhodnutí

Míla schválil rozložení a první vývoj základu i založení projektu a TVBCP.
Pro základ byl navržen užší rozsah bez aktivace nové modelové role: průvodce
je přiznaně připravený program, nikoli napodobený živý chat s Terrou.
Budoucí učitel zůstává oddělený od vývojového profilu Human–Adam.

### Další krok

Prohlédnout základ a vymezit připojení živé Terry bez vývojových nástrojů.

### Navrhované další kroky

- Vlastní omezená role Terry, cenové a kompatibilitní ověření.
- Hlasová odpověď s revizí přepisu a následným vědomým potvrzením.
- Samostatné nasazení a fyzická přejímka Macu, poslechu a obnovy.

### Technický důkaz

20 cílených Python testů včetně 8 Node scénářů, skutečné HTTP routy a
všechny čtyři okruhy nad existujícím katalogem prošly. Konečnou programovou
bránu, přesné vstupy a commit eviduje soukromá
`data/private/ucitel_francouzstiny_phase1_20261202/completion.json`.
Fyzická přejímka a nové p+n nejsou tímto důkazem nahrazené.

## 2026-12-02 13:31 CET — Povolené p+n zastavené na publikační bráně

### Hotovo

Ověřený základ je začleněný do mainu bez merge commitu. Nový projekt je
připravený k prvnímu nasazení, ale běžící Cockpit ho ještě nezná. Předání
přes existující společný proud Cockpit se zastavilo před nasazením.

### Rozhodnutí

Míla samostatně povolil p+n. Nový proud nelze zvolit ve starém katalogu,
proto první registraci převzal existující publisher společného Cockpitu.
Odmítnutý původní pokus se neopakuje; pro jednorázový restart Adamem a
následné nové p+n je vyžádaný výslovný souhlas.

### Další krok

Vyčkat na souhlas s registrovaným restartem pro načtení ověřeného validatoru
a s novým p+n přes Lunu. Zatím nic neopakovat.

### Navrhované další kroky

- Po skutečném vydání ověřit nový proud, HTTP učebny a fyzickou Mac přejímku.
- Živá Terra a diktování zůstávají další fází.

### Technický důkaz

2210 PASS, přesná podepsaná účtenka ověřená i nad čistým mainem `e47fd054`.
Úloha `2acd1174ab598bd4583bfb49d41f38fc`: attention, push uncertain,
deploy not_started. GitHub audit po výsledku stále `14fcb8fe`, dva místní
commity. Vykonavatel `release_executor` použil schválenou `gpt-6.1-terra/high`.
Detail zůstává private ucitel_francouzstiny_phase1_20261202/completion.json.

## 2026-12-02 14:19 CET — Základ učebny skutečně vydaný

### Hotovo

Jana má učebnu dostupnou přes Janičku. Nový samostatný proud je v běžícím
katalogu a základ ve třech sloupcích je nasazený. Zdrojová stránka, API
čtyř okruhů/523 kartiček i hotová FR nahrávka byly ověřené proti skutečné
běžící službě. Fyzická přejímka hlasu a ovládání zůstává otevřená.

### Rozhodnutí

Míla výslovně povolil jediný registrovaný restart Adamem, aby se načetl
ověřený validator, a následné nové p+n přes Lunu. Nové vydání proběhlo přímo
pod UcitelFrancouzstiny. Historická nejistá účtenka zůstala nezměněná;
žádný původní krok se neopakoval. Živá Terra a mikrofon zůstávají další fází.

### Další krok

Obnovit Cockpit na Macu a projít připravenou fyzickou přejímku z Janičky.

### Navrhované další kroky

- Po přejímce vymezit samostatnou omezenou roli živé Terry.
- Diktování doplnit s kontrolou přepisu a výslovným potvrzením odpovědi.

### Technický důkaz

Job `b866bcdd7ddccc22bc61e16994471eff` completed, push/deploy confirmed,
head `b6e1a5be`, code stamp `dcb688f97eee4bd9`, smoke5/5. Zdroj2210 PASS;
registrovaná publikační brána převzala podepsaný důkaz s dokumentačními67.
Živý GitHub aligned, 36 proudů, učebna HTTP200 a přesná shoda HTML/FR MP3,
Camino/autosave beze změny. Původní neúspěšná účtenka beze změny.
Podrobnosti private ucitel_francouzstiny_phase1_20261202/completion.json.
Závěrečný dokumentační zápis čeká na další balíček, bez dalšího p+n.

## 2026-12-02 15:14 CET — Terra, zvuk a opuštění libovolného tématu

### Hotovo

Jana se může s Terrou domluvit na látce a samostatně zahájit navrženou lekci.
Může psát i nahrát FR odpověď; přepis před hodnocením opraví a potvrdí.
Vzor, příklad i jednotlivé tvary lze přečíst francouzsky. Rozpracované téma
lze kdykoli opustit, i během vyhodnocení. Probrané odpovědi zůstanou v historii
se svým pokrokem; pozdní rozbor nepoškodí nové téma. Změny jsou zatím místní.

### Rozhodnutí

Míla zadal Terru, zvuk a volnou změnu tématu bez nutnosti dokončení.
Po nejistém timeoutu výslovně povolil jeden nový řízený test opraveného
trvalého dohledávání. Ten prošel; původní nejistý tah zůstává oddělený.
Učitel dostal vlastní roli bez vývojových oprávnění. Přepis nenahrazuje
měření výslovnosti a nemá penalizovat neslyšitelné koncovky či chyby STT.

### Další krok

Samostatně schválené vydání lokálního kódu přes Lunu.

### Navrhované další kroky

- Ověřit a registrovaně aktualizovat potřebné vlastněné parsery rolí.
- Bez další modelové zkoušky bezpečně aktivovat roli podle přijaté účtenky,
  vytvořit konfigurační commit a zvlášť povolit jeho p+n.
- Mac přejímka mikrofonu, zvuku, obnovy a opouštění témat podle TXT v Downloads.

### Technický důkaz

40 cílených Python testů včetně 13 Node scénářů, skutečný jediný povolený
nový Terra/medium tah se 3 úlohami a gramatikou a následné přečtení téhož
dokončeného tahu bez turn/start. Azure FR syntéza + gpt-transcribe PASS,
syntetické audio 4,104 s. Konečná brána a commit: private
french_tutor_phase2_20261202/completion.json. Centrální registr zatím beze změny:
starší parser e-mailové kopie vyžaduje kompatibilní registrovaný upgrade před
novou rolí. Tento vývoj nepovoluje upgrade služby ani restart/p+n.
Browser host není dostupný; fyzická Mac přejímka zůstává otevřená.

## 2026-12-02 16:01 CET — Kód fáze 2 vydaný, aktivace Terry čeká

### Hotovo

V učebně je nasazené ovládání nových témat, historie, hlasového přepisu a
francouzského poslechu. Rozpracované téma lze opustit bez ztráty probrané části.
Nové rozhraní odpovídá zdrojům. Azure poslech je dostupný. Živý chat Terry
ani mikrofon ještě nejsou zapnuté, dokud není kompatibilní sdílený registr rolí.

### Rozhodnutí

Míla samostatně zadal p+n. Celý ověřený dvoucommitový balíček převzala Luna
registrovanou cestou. E-mailová služba je aktivní; její systémová aktualizace
není součástí tohoto souhlasu a zůstává chráněná samostatným potvrzením.

### Další krok

Samostatně povolit a registrovaně provést potřebný upgrade aktivní vlastněné
e-mailové služby, pak zapnout vlastní roli Terry podle již přijaté zkoušky.

### Navrhované další kroky

- Aktivace modelové role se zachováním všech ostatních rolí a vlastním ověřením.
- Samostatný konfigurační commit a povolené p+n; staré modelové pokusy neopakovat.
- Fyzická Mac přejímka zvuku, mikrofonu, obnovy a přepínání témat podle TXT.

### Technický důkaz

Job5f6c460e600eae1e037d3907beb192b1 completed, push/deploy confirmed,
9bad8a35, code stamp3c945938b8f73b76, smoke5/5, chráněné služby beze změny.
Publikační brána převzala podepsaných148 PASS. Živý GitHub aligned, HTTP200,
HTML přesně ze zdroje, french-teacher-2 a driver digest shodné, API523,
speech_available=true, live_teacher=false, microphone=false. Detail a přesný
dokumentační commit: private french_tutor_phase2_20261202/completion.json.
Závěrečný zápis je místní pro další balíček, bez dalšího p+n.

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

## 2026-12-02 16:39 CET — Terra i mikrofon skutečně zapnuté v učebně

### Hotovo

Jana má dostupný chat s Terrou, francouzský poslech a mikrofonové odpovědi
s kontrolou přepisu. Rozpracované téma lze opustit bez ztráty probrané části.
Oprava vyhledávání FFmpeg se načetla do skutečného Cockpitu; mikrofon už
není blokovaný omezeným PATH služby. E-mailová služba zůstává aktivní.

### Rozhodnutí

Míla samostatně povolil p+n nového hotového balíčku. Vydání provedla Luna
registrovaným postupem. Servis e-mailu a aktivace role se neopakovaly;
nové placené modelové ani zvukové zkoušky se nespouštěly.

### Další krok

Obnovit učebnu v Janičce a projít fyzickou Mac přejímku podle TXT v Downloads.

### Navrhované další kroky

- Ověřit vlastní hlas, opravu přepisu, poslech a změnu nedokončeného tématu.
- Při výpadku dohledat původní ID bez nového automatického odeslání.

### Technický důkaz

Job429f2dbb5bf7bec47039f0ca15a69f89 completed,2 commity, push/deploy confirmed,
e3dae83a, code stamp93018a5dc7c0035d, smoke5/5, chráněné služby beze změny.
Brána převzala podepsaných278 PASS. Živý GitHub aligned, HTTP200 a HTML přesně
ze zdroje, API523, protokol i driver digest shodné; live_teacher=true,
microphone=true, speech_available=true. E-mail owned/loaded/enabled.
Finální dokumentační brána/commit: private french_tutor_phase2_20261202/completion.json.
Závěrečný dokumentační zápis pro další balíček, bez dalšího p+n.

## 2026-12-02 20:17 CET — Všechna slovesa, časy a volná změna tématu

### Hotovo

Jana vybírá všechna dostupná slovesa a k nim čas či způsob. Přibyly předložky,
spojky a souvětí, číslovky a vlastní téma; způsob práce domluví s Terrou.
Změnit téma zachová probranou část a výsledky. Samostatné Ukončit téma
zmizelo, Zahájit navržené téma je výrazné a nad výběrem. Historie uchová
odpověď, hodnocení, vzor a vysvětlení; chybnější látka se vrací přednostně.

### Rozhodnutí

Výslovný Mílův požadavek: žádná pevná nabídka pouze dvou sloves, výběr času,
libovolná domluva v chatu a jediné Změnit téma bez nutnosti původní dokončit.
Chybějící místní tvary připravuje Terra až na vědomý pokyn; výběr menu sám
nikdy nevolá model. Soukromá data a kanonické slovníky zůstávají zachované.

### Další krok

Samostatně schválit p+n tohoto lokálně dokončeného rozšíření.

### Navrhované další kroky

- Po vydání přejmout živou Terru, hlas a změnu tématu na Macu v Janičce.
- WhatsApp pokračování ponechat v jeho oddělené větvi c3ff6c6c.

### Technický důkaz

131 nabízených sloves/spojení, všechny aktivní slovesné UID pokryté, 9 časů
nebo způsobů. 50 cílených Python testů včetně spuštění17 Node scénářů;
Safari nad oddělenou syntetickou učebnou ověřilo výběr, nedokončenou změnu
i kontrastní zahájení návrhu. FakeTeacher bez placeného volání a bez osobní
DB; nejde o přejímku skutečné Terry či mikrofonu. Konečná programová brána,
účtenka a lokální commit: private french_tutor_topics_20261202/completion.json
v Data kopii. Vývoj bez push/nasazení, stávající běžící učebna beze změny.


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


## 2026-12-03 09:27 CET — Oprava zaseklé přípravy Terry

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


## 2026-12-03 10:45 CET — Provozní odblokování bez replay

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

## 2026-12-09 — Převzetí Datova checkpointu

### Hotovo

Převzatý dokumentační commit `da732a38` uchovává audit prvního zastaveného
vydání rozšíření témat. Pozdější schválené vydání do `c1b45ca7` rozšíření
zpřístupnilo v učebně. Podrobnosti obou vydání jsou v handoffu.

### Rozhodnutí

Míla schválil převzetí Datovy práce. Začlenění mění pouze dokumentaci,
proto pro Učitele francouzštiny není potřeba nové vydání.

### Další krok

Na Macu přejmout živou výuku v uložené lekci a ověřit hlas.

### Technický důkaz

Živá učebna i stavové API HTTP 200. Katalog má 131 sloves a spojení, devět
časů a způsobů a sedm okruhů. Učebna obsahuje ovladače změny a zahájení
tématu. Příznaky učitele, mikrofonu a francouzského čtení jsou zapnuté.
