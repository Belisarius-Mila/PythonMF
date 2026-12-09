# Handoff pracovního proudu: UcitelFrancouzstiny

Nazev: UcitelFrancouzstiny
Pracovni proud: project-ucitel-francouzstiny
Typ: Project
Priorita: 1
Stav: nasazeno; skutecna ucebna odblokovana, zive nove uceni jeste neoverene
Pripomenout pri startu: ne
Datum: 2026-12-09
Posledni dolozene vydani zmeny ucitele: 1f2193a1, obraceny chat, readback 5/5.

## 2026-12-09 — Převzetí Datova checkpointu

Datův dokumentační commit `da732a38` je začleněný do hlavní historie.
Výchozí stav nadále vychází z doložených vydání `c1b45ca7` a `1f2193a1`.
Živá učebna i její stavové API odpověděly HTTP 200. Katalog má 131 sloves
a spojení, devět časů a způsobů a sedm okruhů. Učebna obsahuje ovladače
pro změnu i zahájení tématu. Příznaky živého učitele, mikrofonu a
francouzského čtení jsou zapnuté. Fyzická přejímka výuky a hlasu na Macu
zůstává otevřená.

## 2026-12-03 10:45 CET — Skutečná učebna odblokovaná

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


## 2026-12-03 09:27 CET — Zaseklá příprava, místní oprava obnovy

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

## 2026-12-02 20:30 CET — Původní vydání zastavené souběžnou prací

Rozšíření bylo začleněno do `main` v `151528f6`. Původní job
`67a831d4f0409f5843f5921257b774b4` skončil ve fázi `push_requested`
se stavem `attention`. Brána zaznamenala 158 PASS a deset souběžně
změněných cest Sovičky. GitHub tehdy potvrdil původní head `2dd2db72`,
učebna nabízela čtyři okruhy a nasazení nezačalo. Po uložení Sovičky v
samostatném commitu prošel audit širší dávky tří commitů. Vydání té dávky
bylo následně samostatně schváleno a dokončeno, viz následující záznam.
Původní účtenka a audit jsou v soukromé složce
`french_tutor_topics_20261202` pod `release-result.json`,
`release-blocked-verification.json` a `new-batch-audit.json`.

## Aktuální výsledek — 2026-12-02 20:50 CET

Rozšíření témat je nasazené: živé API nabízí 131 sloves/slovesných spojení,
devět časů a způsobů a sedm okruhů. Učebna HTTP 200 obsahuje výrazné
Zahájit navržené téma a Změnit téma. Terra, mikrofon a FR čtení mají příznak
true; fyzická přejímka skutečné výuky a hlasu zůstává otevřená.

Míla výslovně schválil nový společný balíček Sovičky a Datova učitele.
Registrované p+n 31f0dcd2b3c4645ece5b8016a3e33572 dokončilo push tří commitů
do c1b45ca7 i nasazení Cockpitu; 158 PASS převzato, smoke 5/5, chráněné
služby beze změny. GitHub tento head potvrdil čerstvým síťovým čtením.
WhatsApp c3ff6c6c zůstává oddělený a není součástí tohoto vydání.

Původní neúspěšné vydání 67a831d4f0409f5843f5921257b774b4 nebylo opakované;
jeho historická účtenka zůstává zachovaná. Samostatná publikace Sovičky na
Pages je dokončená a doložená čtecím auditem původního workflow; nejde o další
nasazení Cockpitu. Původní pracovní proud UcitelFrancouzstiny byl obnovený.

Důkaz: data/daily_3am/revisions/20261202_manual/release_cockpit_receipt.json
a french_live_summary.json; neobsahují osobní odpovědi. Žádné nové placené
teacher/audio zkoušky. Další krok: Mac přejímka výběru sloves, změny tématu,
živé Terry a hlasu. Následující lokální výsledkový commit není důvodem
k opakování p+n; starší časované záznamy níže jsou historie.

## Aktuální pokračování — 2026-12-02 20:17 CET

Lokálně hotové rozšíření nabídky: všech 131 sloves/slovesných spojení z
propojeného zdroje (107 udržovaných infinitivů + slovesné karty Jany), devět
časů/způsobů, předložky, spojky a souvětí, číslovky a vlastní domluva s Terrou.
Úplné místní tabulky fungují přímo, ostatní výběry připraví Terra až na
výslovný pokyn. Žádné automatické volání po změně menu ani automatický retry.
Jediné Změnit téma archivuje probranou část a hodnocení, pak dovolí nový
výběr; samostatné Ukončit téma v UI odstraněné. Backend abandon zůstává
kvůli kompatibilitě a bezpečnému odpojení čekajícího výsledku. Úvodní čekající
chat bez lekce přejde bezpečně do místních slovíček jako v dosavadní obnově.
Výrazné Zahájit navržené téma je nad formulářem, starý návrh se po startu
či změně nenabízí znovu. Nové výsledky rozlišují sloveso/čas/osobu/režim,
historie ukazuje odpověď, hodnocení, vzor i vysvětlení. Staré lekce zachované.

Vývoj je v existující Data kopii na `data/ucitel-francouzstiny-topics-20261202`,
základ main 110aa25c. WhatsApp commit c3ff6c6c zachovaný v jeho původní větvi,
není součástí tohoto vývoje. Main ani běžící Cockpit se tímto krokem nemění;
pozdější nasazení konektoru samo nedokládá nasazení nových voleb učitele.

Důkaz: 50 cílených Python testů včetně 17 Node scénářů, skutečná Safari UI
kontrola s odděleným FakeTeacher a syntetickou DB. Žádný nový placený model,
mikrofonový přepis či syntéza. Finální programová brána, commit a stav Git
jsou v private `french_tutor_topics_20261202/completion.json` Data kopie.
Další krok: samostatně schválené p+n, pak Mac přejímka skutečné výuky/hlasu.
Fyzická kontrola s FakeTeacher nepotvrzuje kvalitu živé výuky ani mikrofon.
Starší vydání a aktivace níže jsou historické důkazy; neopakovat jejich joby.

## Co se resilo

Fáze 2: zapojení Terry a zvuku. Mílův výslovný požadavek: téma lze
kdykoli opustit a začít jiné, bez dokončení; probrané výsledky zůstávají.
Vývoj v existující Data kopii na data/ucitel-francouzstiny-phase2-20261202,
základ f3e272f2. Po Mílově p+n FF do mainu a potvrzené vydání kódu9bad8a35.

## Co je hotove

- Vlastní omezený učitel Terra, chat i před lekcí, samostatné zahájení návrhu,
  rozbor přesného zadání a společná aktualizace tabule, gramatiky a pokroku.
- Ukončení a změna rozpracovaného tématu, čitelná historie. Opuštění funguje
  i během AI volání; starý výsledek se nikdy nepřipíše novému tématu.
- Nahrávání FR → přepis → editace/potvrzení → vědomé vyhodnocení. Přechod
  zpět na psaní; 60 s/6 MB, bez archivace mikrofonového audia. Hodnotí se
  potvrzený text, nikoli výslovnost, pravopis nebo neslyšitelné koncovky.
- Azure FR čtení vzoru, příkladu a jednotlivých osob s cache a započtením pomoci.
- Trvalý journal původního ID a Codex vlákna/tahu; pouze čtecí obnova původního
  dokončeného výsledku. Žádné automatické nové turn/start ani API retry.
- Skutečný nový výslovně povolený test Terra/medium PASS, 3 úlohy + výklad,
  přesná historie téhož dokončeného tahu přečtená bez nového odeslání.
  Skutečná Azure syntéza + FR gpt-transcribe PASS na syntetické větě.
- 40 cílených Python testů včetně 13 Node scénářů; konečnou programovou bránu
  a přesný commit dokládá private french_tutor_phase2_20261202/completion.json.

## Aktuální výsledek vydání

Job 5f6c460e600eae1e037d3907beb192b1 completed, 2 commity, push/deploy confirmed,
head9bad8a35, code stamp3c945938b8f73b76, smoke5/5, chráněné služby beze změny.
Brána převzala podepsaných148 PASS. GitHub aligned; učebna HTTP200 a HTML přesně
ze zdroje, french-teacher-2 i driver digest odpovídají. API523, FR poslech
speech_available=true. live_teacher=false a microphone=false jsou čekající aktivace.
Původní nejisté modelové/publikační pokusy nejsou tímto zpětně potvrzené.
Prázdný opuštěný Git lock se pouze zachoval v private diagnostice, nesmazal.
Legacy Human–Adam/Knihovna čistě zarovnané. Závěrečný dokumentační commit
čeká na další balíček; dokončené p+n neopakovat.

## Aktuální aktivace po systémovém souhlasu

Míla výslovně potvrdil globální brzdu pro e-mailový upgrade a zapnutí Terry.
Registrovaný pause/prepare/upgrade dokončený, e-mailová kopieef09a359 má399
ověřených souborů, owned/loaded/enabled. První heartbeat already_completed.
513 původních položek přesně, pravidla/nastavení/ruční záležitosti zachované,
kurzory neklesly. Instalovaný parser načte všechny modelové role.

Role french_tutor aktivovaná z přijatého trialu46674485-3069-443e-8eac-97c768c243cf,
Terra/medium Standard. Živý runtime live_teacher=true, speech_available=true.
Read-only katalog potvrdil přesný přijatý model/úsilí/otisk. Ostatní role beze změny,
žádný nový teacher/modelový test ani placený přepis/syntéza. Základní testovací
učebny teď používají výslovně synteticky neaktivního učitele, bez rizika inference.

## Konečný stav po opravném p+n

Job429f2dbb5bf7bec47039f0ca15a69f89 completed,2 commity, push/deploy confirmed,
e3dae83a, code stamp93018a5dc7c0035d, smoke5/5. Chráněné služby beze změny,
publikační brána převzala podepsaných278 PASS. Živý GitHub aligned; učebna HTTP200
s přesným HTML ze zdroje. french-teacher-2 a otisk ověřeného driveru shodné,
API523 karet. live_teacher=true, microphone=true, speech_available=true.
E-mailová služba je owned/loaded/enabled, kompatibilní kopieef09a359.
Servis a role se znovu neaktivovaly; placené modelové/audio testy se neopakovaly.
Příčina původního microphone=false byla omezená launchd PATH; vyhledání
Homebrew FFmpeg funguje bez zásahu do systémového PATH/LaunchAgentu Cockpitu.

## Co neni hotove

Pouze fyzická přejímka na Macu: skutečné povolení mikrofonu a nahrávání,
poslech, kontrola přepisu, pohodlí rozložení/fokusu a libovolná změna tématu.
Programové PASS ani flags tuto osobní přejímku nenahrazují.

## Dalsi krok

Obnovit učebnu z Janičky a projít UcitelFrancouzstiny_faze2_prejimka_2026-12-02.txt
v Downloads. Neopakovat dokončené p+n, e-mailový upgrade, aktivaci role ani
modelové zkoušky. Závěrečný dokumentační commit čeká na příští balíček;
sám není důvodem k dalšímu p+n.

## Navrhovane dalsi kroky

- Mac přejímka reálného hlasu, opravy přepisu, obnovy a změny nedokončeného tématu.
- Zjištěné konkrétní odchylky opravit až podle výsledku přejímky.

## Zmenene nebo relevantni soubory

french_tutor*.py, cockpit_french_tutor.py, cockpit.py, cockpit_frontend.py,
agent_roles.py (jen parser), luna_release.py (souběh učitele), frontend/french_tutor,
tři stávající Python testové moduly a Node scénáře. Projektová paměť:
projects/ucitel_francouzstiny.md; TVBCP: tvbcp/workstreams/project-ucitel-francouzstiny.md.
Autorita přesného výsledku: data/private/french_tutor_phase2_20261202/completion.json.

## Historické provozní důkazy a nejistoty

Fáze 1 vydaná b6e1a5be, job b866bcdd7ddccc22bc61e16994471eff completed,
push/deploy confirmed, smoke5/5, Janička/učebna HTTP200, 523 karet/4 okruhy.
Její dřívější attention job 2acd1174ab598bd4583bfb49d41f38fc se neopakuje.
Jednorázový restart pro validator byl spotřebovaný jen touto první fází.

První preflight fáze 2 neodeslal modelový tah (chybělo experimental_api).
Další ephemeral tah s timeoutem zůstal nejistý; server nepovoluje jeho historii.
Nový test po Mílově zvláštním souhlasu je samostatný důkaz, starý nepotvrzuje.
Úspěšný trial, thread/turn/client ID, soukromé účtenky a oddělené neúspěchy jsou
v completion; žádný nejistý pokus automaticky neopakovat.

## Bezpecnost / neukladat

Soukromá DB a Codex historie, odpovědi, chat, klíče a drafty nepatří do Gitu.
Mikrofonové audio nearchivovat. Slovník Jany ani stávající hry neměnit.
Učitel má jen minimální prázdný kontext, žádný shell, vývoj, síťové nástroje,
MCP, pluginy či skills; od Human–Adam i vydávací role je oddělený.
Ateliér i fotografie v tomto kroku beze změny. Vývoj nepovoluje p+n.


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
