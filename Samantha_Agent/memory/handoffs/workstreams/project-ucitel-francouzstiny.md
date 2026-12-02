# Handoff pracovního proudu: UcitelFrancouzstiny

Nazev: UcitelFrancouzstiny
Pracovni proud: project-ucitel-francouzstiny
Typ: Project
Priorita: 1
Stav: ceka na retest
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

- Fyzická přejímka Macu, velikosti textu, FR hlasu a mobilního fokusu.
- Živá Terra, volná pedagogická analýza a diktování s revizí přepisu jsou
  navazující fáze; UI je výslovně označuje jako dosud neaktivní.

## Aktuální provozní výsledek

Míla výslovně povolil jeden registrovaný restart Adamem pro načtení nového
validatoru a potom nové p+n přes Lunu. Restart ověřil nový proces a katalog
36 proudů. Nová úloha `b866bcdd7ddccc22bc61e16994471eff` patří přímo
`project-ucitel-francouzstiny`: completed, push confirmed, deploy confirmed.
Vydané všechny 3 commity do `b6e1a5be`, smoke5/5, chráněné služby beze změny.
GitHub a nasazení tohoto headu ověřené. Živý vstup Janička i učebna HTTP200,
HTML přesně shodné se zdrojem, API523 karet/4 okruhy a FR MP3 ověřené.

Původní úloha `2acd1174ab598bd4583bfb49d41f38fc` zůstává historicky
attention/push uncertain/deploy not_started. Její účtenka se nezměnila;
nové úspěšné vydání není zpětným potvrzením původního pokusu. Neopakovat jej.

## Dalsi krok

Obnovit Cockpit na Macu a projít fyzickou přejímku učebny z Janičky podle
`UcitelFrancouzstiny_faze1_prejimka_2026-12-02.txt` v Downloads.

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
