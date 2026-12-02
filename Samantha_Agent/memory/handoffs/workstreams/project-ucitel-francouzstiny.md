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

## Co neni hotove
- Centrální role french_tutor zatím úmyslně neaktivovaná: starší parsery sdíleného
  registru v existující vlastněné e-mailové kopii ji neumějí. Předčasné přidání
  by ohrozilo čtení ostatních rolí. Připravený activator tuto podmínku hlídá.
- Fyzická Mac přejímka mikrofonu, zvuku, velikosti textu a fokusu; browser host
  nedostupný. Kompletní scénář fáze 2 je v TXT v Downloads.

## Dalsi krok

Samostatně povolit pozastavení, registrovaný upgrade a obnovení aktivní vlastněné
e-mailové služby kvůli kompatibilnímu parseru. Systémový krok vyžaduje přesnou
větu z global_safety_brake.md; současné p+n ho nepovoluje. Pak bezpečná aktivace
Terry podle již přijatého trialu. Žádný nový placený test bez dalšího souhlasu.

## Navrhovane dalsi kroky

- Registrovaně ověřit/aktualizovat potřebné vlastněné parsery rolí; pokud je nutný
  upgrade e-mailové služby, vyžádat jeho samostatné systémové oprávnění.
- Po kompatibilním runtime activation_plan/activate s ověřeným trial ID z completion,
  místní konfigurační commit a samostatné p+n. Neopakovat modelovou zkoušku.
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
