# Human–Adam — odmítnutý vývoj (2026-11-30 22:27 CET)

Původní22:10:33 CET a pozdější22:14:44 CET skončily preflight_failed,
not_dispatched/not_started, bez turn ID a bez dispatch bariéry. Texty jsou
zachované v původních soukromých účtenkách; obsah se do tohoto reportu nekopíruje.

Živá kopie byla čistá na209b2065, projektový base_head zůstal2a058b20.
Reflog dokládá čistý FF na e1c25ac5 ve22:05:50 před odmítnutím. Původní
nasazený guard nad těmito metadaty bez modelu přesně reprodukuje:
„Projektová kopie vyžaduje ověření vlastnictví nebo migrace WIP.“ Worker
původní exception nezapsal, takže jde o reprodukci potvrzeného nesouladu,
ne dodatečně nalezený původní stack trace. Živé HTML přesně odpovídá2a058b20;
rozdíl209b2065 obsahuje úklid/dokumentaci, nikoli novější vývojový guard.

Oprava potvrzuje bezpečný legacy FF pod writer zámkem, staticky pojmenuje
preflight důvod a přesným GET vrátí vlastní odmítnutý text. UI obnoví prázdný
editor, zachová případný nový draft a vždy ukáže původní text v detailu.
Unknown se nevrací do editoru a žádný stav neodesílá nový pokyn automaticky.
Mobilní monitor přestane trvale sledovat dokončenou starou identitu; novou
práci objeví pouze čtením. Návrat fokusu z Práce nepovoluje scroll.

Testy: skutečné malé Git repozitáře a původní asynchronní pipeline se
syntetickým App Serverem; záporné stavy WIP/ownership/rewind/divergence,
jediné původní ID bez replay; skutečný JS monitor a callback odmítnutí.
Finální programová brána a SHA: private human_adam_start_failure_20261130/completion.json.

Bez push, nasazení a nového modelového požadavku. Mac/iPhone se přejímají
fyzicky po samostatně schváleném vydání. Fotografie zvlášť, Ateliér paused/P2.

Provozní omezení: během vývoje spravovaný launcher po zániku původního
procesu spustil nový a načetl rozpracované zdroje main. Příčina zániku
původního procesu není doložená; launcher změny souborů nehlídá. Agent restart ani p+n nespustil.
Přesná kandidátní změna byla zachovaná v existujícím Data worktree, zdrojový
main vrácený na původní čistý209b2065. Nový kandidát se v main neintegruje
před samostatným rozhodnutím o vydání. První běžící validační důkaz nad main
po přesunu není použitelný; konečný důkaz se pořizuje nad izolovaným kandidátem.

Čerstvá kontrola po obnově main stále vidí proces79571 s tehdy načtenou
rozpracovanou UI verzí. Není to registrované nové vydání; source main je209b2065,
runtime proto nelze označit za potvrzeně nasazený commit. Bez samostatného
rozhodnutí o vydání/nebo návratu se služba znovu nerestartuje.


## 2026-11-30 22:56 CET — Oprava skutečně vydaná

Míla samostatně schválil narovnání runtime. Čistý FF do7c9d1478 a jediné
nové registrované p+n všech4 čekajících commitů dokončené, c78f44311399e4095de81a7abce6aed6.
Push/deploy confirmed,1237 PASS z přesné podepsané účtenky, smoke5/5,
chráněné služby beze změny. Živé HTML přesně shodné, PID11772 a stamp
4188cac0d35dd69b odpovídají účtence. Human–Adam připojený ke stejnému vláknu.
Dřívější pracovní runtime je tím nahrazený potvrzeným kódem; příčinu původního
zániku procesu toto vydání neurčuje. Původní odmítnuté požadavky ani staré
vydání se neopakovaly. Fyzický Mac/iPhone bod4 zůstává otevřený. Konečný
provozní důkaz je private human_adam_runtime_alignment_20261130/completion.json.
Závěrečný zápis je místní pro další balíček, ne další nevydaná oprava kódu.
