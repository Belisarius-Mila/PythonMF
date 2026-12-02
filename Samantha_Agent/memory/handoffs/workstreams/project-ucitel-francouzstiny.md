# Handoff pracovního proudu: UcitelFrancouzstiny

Nazev: UcitelFrancouzstiny
Pracovni proud: project-ucitel-francouzstiny
Typ: Project
Priorita: 1
Stav: nasazeno, ceka na fyzickou Mac prejimku
Pripomenout pri startu: ne
Datum: 2026-12-02
Posledni potvrzene vydani: 49dbd07f, navazujici oprava CSV a vysledkove zapisy; technicka prejimka hotova.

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
