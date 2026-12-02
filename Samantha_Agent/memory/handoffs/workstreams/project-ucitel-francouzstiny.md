# Handoff pracovního proudu: UcitelFrancouzstiny

Nazev: UcitelFrancouzstiny
Pracovni proud: project-ucitel-francouzstiny
Typ: Project
Priorita: 1
Stav: ceka na rozhodnuti
Pripomenout pri startu: ne
Datum: 2026-12-02

## Co se resilo

Míla schválil návrh tří sloupců v TXT a zadal první fázi základu, nový
projekt, samostatný proud Human–Adam, MD a TVBCP. Vývoj probíhá izolovaně
na větvi `data/ucitel-francouzstiny-phase1-20261202`, základ `7ad59474`.
Ověřený commit `e47fd054` je nyní FF začleněný do čistého mainu.

## Co je hotove

- Registrovaný projekt a kanonická paměťová dvojice; nevytváří soukromé
  vlákno, workspace nebo modelový tah jen přidáním katalogu.
- Učebna se vstupem z Janičky: průvodce, tabule, psaná odpověď, rozbor,
  nápověda a gramatika, velký text, přesun gramatiky pod tabuli.
- Slovník Jany pouze pro čtení, 4 okruhy, soukromá SQLite historie a
  opakování podle doložených výsledků. Nejistá varianta není prokázaná chyba.
- Obnova stejného zadání a draftů, atomický zápis, revize, jediná účtenka
  pro původní request ID a zákaz automatického opakování po výpadku.
- Hotové slovíčkové FR MP3 a čtení vzoru prohlížečovým FR hlasem.
- 20 cílených testů prošlo; konečná brána a commit mají soukromou účtenku níže.

## Co neni hotove

- Živá Terra, volná pedagogická analýza a diktování s revizí přepisu jsou
  navazující fáze; UI je výslovně označuje jako dosud neaktivní.
- Fyzická přejímka Macu, FR hlasu a mobilního fokusu.
- Míla 2.12. samostatně povolil p+n. První zavedení nové registrace přes
  existující publikující proud Cockpit zastavila publikační brána starého
  procesu. Úloha `2acd1174ab598bd4583bfb49d41f38fc`: attention, push uncertain,
  deployment not_started. Původní účtenku zachovat a neopakovat.
- Následný živý GitHub audit stále ukazuje origin `14fcb8fe`, dva místní
  commity do `e47fd054`. Čerstvý terminálový validator nad mainem přebral
  přesnou podepsanou účtenku 2210 PASS; běžící katalog má stále 35 místo 36.
- Registrovaný proud a vstup se v běžícím Cockpitu objeví až po nasazení.

## Dalsi krok

Vyčkat na výslovný souhlas s jednorázovým registrovaným restartem Cockpitu
Adamem pro načtení nového validatoru a poté s novým p+n přes Lunu. Souhlas
je vyžádaný kvůli výjimce z role vykonavatele a zákazu automatického replay.
Do té doby žádný restart, nové ID ani opakování původní úlohy.

## Navrhovane dalsi kroky

- Samostatná role a kompatibilitní/cenové ověření Terry, strukturovaná odpověď
  učitele aktualizující společný stav všech panelů.
- Vědomé diktování FR → kontrola přepisu → výslovné potvrzení odpovědi.
- Po nasazení přejímka na Janině Macu, hlas a obnova po zavření prohlížeče.

## Zmenene nebo relevantni soubory

- `app/french_tutor.py`, `app/french_tutor_curriculum.py`, `app/cockpit_french_tutor.py`.
- `app/frontend/french_tutor/`, vstup Janička, katalog, capability/validation registry.
- `memory/projects/ucitel_francouzstiny.md`, vlastní TVBCP, ACTIVE_PROJECTS a index.
- Finální důkaz: `data/private/ucitel_francouzstiny_phase1_20261202/completion.json`.

## Bezpecnost / neukladat

Soukromé odpovědi pouze v DB Jany; zdrojový slovník ani hry neměnit.
Do Gitu nepatří DB, chat, klíče, audio žáka nebo browserové drafty.
Učebna nemá agentní runtime, nástroje, shell, Git, nasazení ani volbu jiného
žáka. Vývojový proud Human–Adam je kontext údržby; není učitelem.
Při nejistotě číst původní účtenku, nic automaticky neposílat znovu.
