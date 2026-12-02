# Handoff pracovního proudu: UcitelFrancouzstiny

Nazev: UcitelFrancouzstiny
Pracovni proud: project-ucitel-francouzstiny
Typ: Project
Priorita: 1
Stav: ceka na retest
Pripomenout pri startu: ne
Datum: 2026-12-02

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

## Co neni hotove

Živý microphone=false: launchd má potvrzený PATH bez Homebrew. FFmpeg je
nainstalovaný v/usr/local/bin. Místní úzká oprava hledá standardní umístění,
nemění systémový PATH ani službu Cockpitu. Skutečné dekódování syntetického FR
MP3 s minimálním launchd PATH prošlo bez modelového/API volání. Oprava čeká
na další samostatně schválené p+n. Fyzická Mac přejímka zůstává otevřená.

## Dalsi krok

Samostatně povolené p+n připravené lokální konfigurace a opravy FFmpeg přes Lunu;
potom ověřit microphone=true a scénář Macu. E-mailový upgrade a aktivaci role
neopakovat. Žádné nové placené zkoušky nejsou potřeba.

## Navrhovane dalsi kroky

- Vydat připravený lokální commit a čtecím GET ověřit mikrofon.
- Role a e-mailová služba už jsou aktivované; bez dalšího modelového testu.
- Mac přejímka podle UcitelFrancouzstiny_faze2_prejimka_2026-12-02.txt.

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
