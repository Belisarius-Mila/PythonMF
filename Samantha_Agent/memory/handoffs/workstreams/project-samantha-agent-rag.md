<!-- SAMANTHA_CURRENT_STATUS_START -->

### 2026-11-30 17:05 CET — Režimy projektů

- E-mail/Vocabulary FR active, retest pouze v popisu; Interiérový architekt paused dle Mílova zmrazení.
- Zdrojové záznamy sjednocené, původní3 rozpory odstraněné v novém auditu. Živý import katalogu čeká na další autorizované nasazení.
- Konečný commit, brána a živý audit: private registry_modes_20261130/completion.json.

## Aktuální stav

- Stav znovu ověřen: 2026-10-21 18:45 CEST

### Hotovo
- P7 live-first pravidlo zůstává součástí nasazeného Cockpitu.
- P8 rozšířilo read-only paměťový audit o ruční revizi, když datované jádro
  Samanthy předchází explicitnímu datu současného stavu v označeném handoffu.
- Systémový report ukazuje kandidáta a doporučí ruční kontrolu.
- Zastaralý P7 další krok byl odstraněn ze startup souhrnu.

### Otevřeno
- Datum je pouze signál stáří, ne důkaz obsahového rozporu; případný kandidát
  se musí porovnat s obsahem kanonického handoffu.
- Bez explicitního data v některém z obou očekávaných markerů kontrola kandidáta
  nevydá.

### Rizika
- Kontrola je záměrně úzká pro datovaný stav `samantha_core.md` a označený
  blok aktuálního stavu tohoto proudu; neopravuje paměť ani nečte private data.

### Další krok
- Při budoucím kandidátu porovnat obsah core s handoffem před případnou opravou.

### Rozhodnutí
- Starší datum se hlásí pouze jako review candidate; audit nesmí sám tvrdit
  obsahový drift ani přepisovat zdroj.

### Technický stav
- Cílené testy prošly 11/11; rychlý systémový audit po srovnání dat hlásí nula
  kandidátů stáří souhrnu.
<!-- SAMANTHA_CURRENT_STATUS_END -->

# Handoff pracovního proudu: Samantha Agent / RAG

Nazev: Samantha Agent / RAG
Pracovni proud: project-samantha-agent-rag
Typ: Project
Priorita: 1
Stav: rozpracovane
Pripomenout pri startu: ne
Datum: 2026-07-30

Co se resilo:
- Pravdivost projektove pameti a textoveho RAG nad git-safe Markdown zdroji.
- Ochrana proti tomu, aby stary agregat nebo historicky handoff prebil
  soucasny kanonicky stav.

Co je hotove:
- P0 zavedlo deterministicky read-only audit 30 pracovnich proudu bez cteni
  private obsahu a bez oprav pameti.
- P1 pridalo do `search_memory` autoritu zdroju `canonical`, `aggregate`,
  `aggregate_unverified`, `reference` a `historical`.
- Autorita P1 se uplatni jen pro pracovni proud jednoznacne rozpoznany z dotazu;
  nesouvisejici kanonicke dokumenty neziskavaji falesnou vyhodu.
- P2 zalozilo tuto jedinou kanonickou dvojici handoff + TVBCP po vyslovnem
  souhlasu Mily.
- P0 audit po P2 hlasi tento proud jako `registry_consistent` a prakticky dotaz
  vraci nejprve oba kanonicke dokumenty.
- P3 opravilo jediny prokazany formalni rozpor: Mobile Input je nyni shodne v
  katalogu i agregatu `paused`.
- P4 read-only overilo sedm roadmapovych proudu. Samotny textovy RAG umel
  vybrat spravny proud a autoritu, ale Samantha pri aktualnim stavu opakovane
  vnucovala `source_type=projects` a tim vyrazovala kanonicke handoffy.
- P5a meni prvni hledani aktualniho stavu na nefiltrovane porovnani autorit.
  Relevantni `canonical` vysledek dalsi zuzeni zastavi; slabsi
  `aggregate_unverified` a `reference` se priznaji jako fallback.
- P5b pridalo pouze query aliasy `R2 Adam` a `Kalendář`. Alias nemeni runtime
  binding a samotny `Cockpit` zustava zamerne nejednoznacny.
- P5 bylo potvrzene nasazeno na `20180e2`; deployment uctenka i opakovany
  Cockpit smoke potvrzuji 5/5.
- P6a obsahove porovnalo sedm roadmapovych proudu se zivymi dukazy,
  kanonickymi dokumenty, projektovymi referencemi a agregaty.
- P6b narovnalo pouze aktivni souhrny a dalsi kroky; historicke bloky zustaly
  zachovane a zadna nova lazy kanonicka dvojice nebyla materializovana.

Co neni hotove:
- Obsahova pravdivost vsech 30 pracovnich proudu nebyla plosne prepisovana ani
  automaticky prohlasena za overenou.
- Proudy bez materializovane kanonicke dvojice zustavaji poctive oznacene jako
  `aggregate_unverified`.
- Obecny dotaz `Cockpit` zustava nejednoznacny mezi hlavnim Cockpitem a
  Janicka Cockpitem; nema dostat tichy alias.
- P6 neřeší proměnlivé runtime stavy. Aktivace rodinného kalendáře proběhla po
  implementačním checkpointu, ale redigovaná provozní účtenka se nepropsala do
  kanonické git-safe paměti. P6 pak bez čtení private konfigurace stav poctivě,
  ale neúplně snížilo na `neověřeno`.

Dalsi krok:
- P7: navrhnout a otestovat úzkou ochranu proměnlivého provozního stavu.
  Dotaz typu `aktivní`, `běží` nebo `připraveno` má použít registrovaný
  redigovaný live audit; pokud není dostupný, musí uvést stáří a nejistotu
  paměťového snapshotu.

Navrhovane dalsi kroky:
- Nejprve read-only zmapovat existující live-status capability a místa, kde
  agent rozhoduje jen z paměti. Potom přidat nejmenší synteticky testovatelnou
  ochranu bez čtení private obsahu.
- U obecneho `Cockpit` zachovat explicitni doptani, ne automaticky vyber.
- Pri dalsi praci sledovat, zda se znovu neobjevi obsahovy drift aktivniho
  souhrnu proti novejsimu dukazu.
- Embeddings resit pouze pokud textove hledani ani po techto krocich nestaci.

Zmenene nebo relevantni soubory:
- `app/samantha_agent.py`
- `app/memory_truth_audit.py`
- `app/memory_store.py`
- `app/communication/human_adam_workstream_catalog.py`
- `scripts/samantha_memory_truth_audit.py`
- `memory/samantha_core.md`
- `memory/ACTIVE_PROJECTS.md`
- `memory/MEMORY_INDEX.md`
- `memory/tvbcp/workstreams/project-samantha-agent-rag.md`
- `tests/test_capability_runtime_policy.py`
- `tests/test_human_adam_workstream_catalog.py`
- `tests/test_memory_store.py`

Bezpecnost / neukladat:
- Neukladat hesla, tokeny, API klice, private obsah, cele e-maily ani obsah
  soukromych dokumentu.
- Historicke handoffy zachovat jako historii; nemazat je kvuli novemu rankingu.

### Automatický checkpoint 2026-08-01 14:52 CEST

- Pracovní proud: `project-samantha-agent-rag`
- Hotovo: Samantha před aktuálním provozním tvrzením použije dostupný bezpečný live audit a bez něj přizná stáří i nejistotu paměti.; Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.
- Otevřeno: Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.; Lokální commity čekají na samostatný denní GitHub balíček.
- Rizika: Žádné další doložené provozní riziko.
- Stav při vytvoření checkpointu: testy prošly; tento historický blok sám nepotvrzuje pozdější nasazení.
- Ověření: rychlá Cockpit brána syntaxe a whitespace: 5.8 s, výsledek OK; cílené testy potvrdila dokončovací účtenka vývojového tahu
- Změněné cesty před paměťovým zápisem (2): `Samantha_Agent/app/samantha_agent.py`, `Samantha_Agent/tests/test_capability_runtime_policy.py`
- Commit: `Upřednostnit živý stav před paměťovým snapshotem`
- Další krok: V Cockpitu vytvořit jeden čistý checkpoint bez nasazení.

### 2026-08-07 13:59 CEST – P7 uzavřeno a drift agregátu znovu zachycen

Hotovo:
- P7 live-first ochrana je součástí běžícího Cockpitu.
- Dnešní audit prokázal, že kanonické handoffy/TVBCP mohou být novější než
  souhrnný registr.

Rozhodnutí:
- `ACTIVE_PROJECTS.md` zůstává lidský agregát, ale report musí jeho stáří
  porovnat s kanonickou pamětí a případný drift přiznat.

Další krok:
- Ověřit nové varování na znovu vygenerovaném systémovém auditu.

Navrhované další kroky:
- Později zařadit synchronizaci agregátu do uzavíracího checkpoint workflow.

Technický důkaz:
- P7 commit `f4092fb` je obsažený v živě nasazeném `91dc700`; smoke 5/5.

### 2026-10-21 18:45 CEST – Kontrola stáří startup souhrnu

Hotovo:
- Read-only audit porovnává datum `Aktuální kanonický stav` v `samantha_core.md`
  s datem v označeném aktuálním stavu tohoto handoffu.
- Starší datum se zobrazí jako kandidát k ruční revizi také v systémovém reportu.
- Startup souhrn nyní odkazuje pro aktuální milníky a další kroky na kanonický
  handoff a TVBCP.

Rozhodnutí:
- Časové pořadí je pouze signál k přezkoumání; audit z něj nesmí odvozovat
  obsahový rozpor ani automaticky měnit paměť.

Další krok:
- Při budoucím kandidátu porovnat obsah s handoffem před případnou opravou.

Navrhované další kroky:
- Pokud v budoucnu audit označí kandidáta, porovnat konkrétní obsah a teprve
  potom upravit kanonický souhrn.

Technický důkaz:
- Cílené testy `test_memory_truth_audit` a `test_project_audit_report`:
  11/11 PASS po projektovém zápisu. Rychlý systémový audit v 18:45 hlásí
  nula kandidátů po srovnání datovaného core a handoffu.


### 2026-11-16 17:27 CET — Dorovnání souhrnného registru po vydáních

Hotovo: ACTIVE_PROJECTS.md už u Knihovny, rodinného kalendáře a HA-09
nenabízí znovu dokončený commit, publikování nebo aktivaci. Zachované jsou
skutečně otevřené lidské přejímky. Záznamy rozlišují doložené dokončení od
nového živého auditu; ostatní projektové řádky se nemění.
Rozhodnutí: Míla schválil dorovnání a p+n podle potřeby. Oprava vychází
z obsahového porovnání a konkrétních dokončených účtenek, nikoli jen z data.
Další krok: dokončit dokumentační commit/p+n a zkontrolovat nulový drift
agregátu po commitu. Výsledek je v private/project_registry_alignment_20261116/.
Navrhované další kroky: při dalším uzavření kroku dorovnat rovněž stav a
následující akci v agregátu; datum samo neověřuje obsah ostatních řádků.
Technický důkaz: výchozí audit17:17 je zachovaný jako historický report
systemovy_audit_projekty_tooly_vrstvy_2026_11_16.txt. Obsahové podklady:
family_calendar/hourly_development/completion.json (db756e58, aktivace08–23),
ha09_server_jobs_20261115/completion.json (a53c1757, published/deployed),
science_news_translation_fix_20261116/completion.json (0f79fee0, deployed).
Žádná nová aktivace, odchozí zpráva ani placený překlad nejsou součástí kroku.

## 2026-11-30 17:05 CET — Sjednocené režimy tří projektů

Hotovo: E-mail a Vocabulary FR mají režim active; čekající retest je popis
stavu, nikoli režim. Interiérový architekt je paused i v kanonickém katalogu
podle výslovného zmrazení z27.11.; priorita2 a uložené návrhy zůstávají.
Rozhodnutí: Míla potvrdil sjednocení těchto tří režimů. Audit zůstává čtecí;
žádné automatické přepisování paměti ani obnovení pozastaveného vývoje.
Další krok: Při příštím samostatně autorizovaném nasazení/restartu Cockpitu
ověřit načtení nového katalogu a zmizení zbylé karty Interiérového architekta.
Navrhované další kroky: Žádné nové.
Technický důkaz: Původní audit3 mode_mismatch; nový čtecí audit nad opravenými
soubory má0 rozporů. Dosavadní kontrakt přesné množiny paused projektů
aktualizovaný. Finální brána, commit, začlenění a živý audit mají autoritu
v private registry_modes_20261130/completion.json; žádné p+n není zadané.
