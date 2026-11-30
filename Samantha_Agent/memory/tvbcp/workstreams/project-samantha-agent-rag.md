<!-- SAMANTHA_CURRENT_STATUS_START -->

### 2026-11-30 17:05 CET — Režimy projektů

- E-mail/Vocabulary FR active, retest pouze v popisu; Interiérový architekt paused dle Mílova zmrazení.
- Zdrojové záznamy sjednocené, původní3 rozpory odstraněné v novém auditu. Živý import katalogu čeká na další autorizované nasazení.
- Konečný commit, brána a živý audit: private registry_modes_20261130/completion.json.

## Aktuální stav

- Stav znovu ověřen: 2026-08-07 13:59 CEST

### Hotovo
- P7 je implementované a obsažené v živě nasazeném Cockpitu.
- Samantha před aktuálním provozním tvrzením použije dostupný bezpečný live audit a bez něj přizná stáří i nejistotu paměti.

### Otevřeno
- Obsahová pravdivost všech 30 proudů není automaticky doložená; dnešní audit
  proto opravuje jen prokazatelný drift.

### Rizika
- Žádné další doložené provozní riziko.

### Další krok
- Bez okamžité implementace; při příštím provozním dotazu ověřit live-first
  chování na skutečné odpovědi.

### Rozhodnutí
- Dostupný bezpečný live audit má přednost; bez něj se uvádí stáří a nejistota snapshotu.

### Navrhované další kroky
- Automatický projektový audit má nově přiznat, když je kanonická paměť novější
  než `ACTIVE_PROJECTS.md`.

### Technický stav checkpointu
- Commit P7 `f4092fb` je předkem živě nasazeného commitu `91dc700`.
- Cockpit deployment je serverově ověřený a smoke prošel 5/5.
- Audit autority paměti před opravou našel šest proudů s novější kanonickou
  pamětí než agregátem.
<!-- SAMANTHA_CURRENT_STATUS_END -->

# TVBCP: Samantha Agent / RAG

Pracovni proud: `project-samantha-agent-rag`
Typ: `Project`
Rezim: `active`

## Cil a hranice

Cilem je, aby Samantha pri hledani v git-safe Markdown pameti rozlisila
soucasny kanonicky stav, agregovany rozcestnik, beznou referenci a historicky
zdroj. Stary snapshot nesmi ridit dnesni praci jen proto, ze obsahuje vice
shodnych slov.

Do tohoto proudu nepatri private data, automaticke prepisovani historie,
hromadne vytvareni prazdnych handoffu/TVBCP ani embeddings bez praktickeho
dukazu, ze textove hledani nestaci.

## Kanonicka rozhodnuti

- Poradi autority je pro rozpoznany pracovni proud:
  kanonicky handoff/TVBCP, agregat, historicky handoff.
- Chybejici kanonicka dvojice se prizna jako `aggregate_unverified`; system
  nesmi predstirat plne overeny stav.
- Autorita se nesmi globalne prenaset mezi nesouvisejicimi proudy.
- P0 datum commitu pouziva jen jako signal ke kontrole, nikdy jako dukaz
  obsahove pravdy.
- Kanonicke dvojice zustavaji lazy a vznikaji jen pri skutecne potrebe nebo po
  vyslovne dohode; P2 nematerializuje dalsich 23 proudu.
- Embeddings se odkladaji, dokud prakticke testy neprokazi nedostatecnost
  soucasneho textoveho hledani.
- Git-safe pamet je u promenliveho runtime stavu pouze casovany snapshot.
  Aktualni tvrzeni typu `aktivni`, `bezi` nebo `pripraveno` musi prednostne
  pouzit registrovany redigovany live audit, nebo priznat stari a nejistotu.
- Starší explicitní datum v startup souhrnu proti označenému aktuálnímu stavu
  handoffu je pouze kandidát k ruční revizi; časové pořadí samo nedokazuje
  obsahový rozpor a audit paměť automaticky nemění.

## Milniky

- P0: read-only audit 30 proudu, formalnich vazeb a dostupnosti kanonicke pameti.
- P1: autorita zdroju v `search_memory`, cilene testy 21/21 a nasazeni se smoke
  testem 5/5.
- P2: jedna kanonicka dvojice pro Samantha Agent / RAG a aktualizovane odkazy
  z agregatu a pametoveho indexu.
- P3: jediny formalni mode drift opraven; Mobile Input je vsude `paused`.
- P4: read-only prakticka akceptace sedmi proudu a zkracenych nazvu.
- P5: nefiltrovane prvni hledani autority a dva jednoznacne query aliasy.
- P6: obsahovy audit sedmi roadmapovych proudu a narovnani pouze prokazatelne
  zastaralych aktivnich souhrnu.
- P7: live-first ochrana pro proměnlivá provozní tvrzení.
- P8: read-only kontrola stáří datovaného Samantha core souhrnu proti handoffu,
  s review candidate v auditním výstupu.

## Otevrene kroky a rizika

- P3 odstranilo jediny strojove prokazany formalni rozpor; obsahova pravdivost
  dalsich volnych textu tim neni automaticky potvrzena.
- `aggregate_unverified` je poctivy fallback, ne potvrzeni obsahove spravnosti.
- Historicky zdroj muze zustat ve vysledcich, ale nesmi predbehnout rozpoznany
  kanonicky zdroj stejneho proudu.
- Obecny `Cockpit` je skutecne nejednoznacny a nesmi dostat tichy alias.
- Proudy bez materializovane kanonicke dvojice zustavaji
  `aggregate_unverified`; P6 je hromadne nematerializuje.
- Audit stáří core souhrnu kontroluje jen explicitní datum ve známém nadpisu a
  označeném bloku handoffu; bez těchto markerů kandidáta nevydá.
- Datový kandidát vyžaduje ruční kontrolu obsahu. P8 nepřidává automatický
  rewrite, soukromé čtení ani tvrzení o prokázaném driftu.

## Chronologicke zaznamy

### 2026-07-29 22:21 CEST - P2 kanonicka pamet proudu

#### Hotovo

- Samantha Agent / RAG ma po Milove vyslovnem souhlasu vlastni kanonicky
  handoff a TVBCP.
- Soucasny stav P0 a P1 je dohledatelny bez zavislosti na kvetnovem handoffu.

#### Rozhodnuti

- Materializuje se pouze tento aktivni proud; chybejici dokumenty ostatnich
  proudu se hromadne nevytvareji.

#### Dalsi krok

- Opravit jediny prokazany formalni rozpor Mobile Input a zopakovat P0 audit.

#### Navrhovane dalsi kroky

- Potom overit nekolik praktickych dotazu pres Samanthu.
- Obsahovy audit omezit nejdrive na proudy, ktere ovlivnuji soucasnou roadmapu.
- Embeddings pridat jen pri dolozene potrebe.

#### Technicky dukaz

- P0 audit je deterministicky a read-only.
- P1 pred nasazenim prosel 21 cilenymi testy a rychlou statickou branou; bezici
  Cockpit potom prosel smoke testem 5/5.
- P0 audit po P2 hlasi 6 kompletnich kanonickych dvojic, 23 lazy
  nematerializovanych proudu a jeden nezmeneny formalni rozpor.
- Dotaz `Samantha Agent RAG` vraci jako prvni handoff a TVBCP tohoto proudu s
  autoritou `canonical`; agregat je az dalsi zdroj.

### 2026-07-29 22:39 CEST - P3 oprava formalniho rozporu

#### Hotovo

- Rezim Mobile Input je v agregovanem registru opraven z `active` na `paused`,
  shodne s kanonickym katalogem a `WORKSTREAMS.md`.
- Ostatni text, priorita, odkazy a dalsi krok Mobile Input zustaly beze zmeny.

#### Rozhodnuti

- P3 opravuje pouze strojove prokazany rozpor a nerozsiruje se na obsahove
  prepisovani dalsich projektu.

#### Dalsi krok

- P4 ma read-only overit prakticke dotazy pro Cockpit, Human-Adam, R2-Adam,
  Rodinny kalendar, Dokumenty, E-mail a Automaticke ukoly.

#### Navrhovane dalsi kroky

- U kazdeho dotazu sledovat vybranou autoritu a pripadny `source_type`.
- Otestovat plny i zkraceny nazev proudu a pripadne navrhnout jen jednoznacne
  katalogove aliasy.
- Opravovat jen prokazany drift, ne domnenky.
- Embeddings pridat jen pri dolozene nedostatecnosti textoveho hledani.

#### Technicky dukaz

- P0 audit pred P3 dokazoval prave jeden `mode_mismatch` pro
  `project-mobile-input`; po zmene hlasi nula formalnich rozporu a rezim
  Mobile Input `paused`.
- Cilenych 21 testu pameti proslo. Exploracni dotaz se zkracenym nazvem
  odkryl pouze kandidat k read-only provereni v P4, nikoli dalsi datovy rozpor.

### 2026-07-30 06:46 CEST - P4 akceptace a P5 volba autority

#### Hotovo

- P4 read-only oddelilo zdravy ranking textoveho RAG od chybneho rozhodovani
  agenta: Samantha pro aktualni stav volila `source_type=projects` a tim
  vyrazovala kanonicke handoffy a TVBCP.
- P5a zavedlo prvni hledani bez `source_type`, vyhodnoceni uvedene autority a
  zastaveni po relevantnim `canonical` vysledku.
- P5b zavedlo samostatne query aliasy `R2 Adam` a `Kalendář`; runtime binding
  aliasy zustaly beze zmeny.

#### Rozhodnuti

- `source_type` je explicitni zuzeni nebo druhy krok jen tehdy, kdyz prvni
  vysledky neobsahuji relevantni kanonicky zdroj.
- `R2 Adam` a `Kalendář` jsou v katalogu jednoznacne. Samotny `Cockpit` neni a
  zustava bez aliasu.
- Ranking ani embeddings se v P5 nemeni.

#### Dalsi krok

- Potvrzene nasadit P5 do Cockpitu a provest smoke test.

#### Navrhovane dalsi kroky

- Po nasazeni zvolit maly obsahovy audit nejdulezitejsich aktivnich proudu.
- Embeddings otevirat jen pri novem praktickem dukazu, ze textove hledani
  nestaci.

#### Technicky dukaz

- P5a prosla 24 cilenymi a 1238 uplnymi testy. Finalni live dotazy R2-Adam a
  Rodinny kalendar provedly jedine nefiltrovane volani a vratily `canonical`.
- P5b prosla 47 cilenymi a 1240 uplnymi testy. Live `R2 Adam` a `Kalendář`
  provedly jedine nefiltrovane volani a vratily spravny kanonicky handoff.
- Nebyl cten private obsah a nebyl proveden zapis do private uloziste.

### 2026-07-30 07:25 CEST - P6 obsahove narovnani aktivni pameti

#### Hotovo

- P5 je nasazena na aktualnim Cockpitu a opakovany smoke test prosel 5/5.
- P6a porovnalo sedm roadmapovych proudu se zivymi dukazy a odlisilo formalni
  konzistenci od obsahove pravdivosti.
- P6b opravilo jen aktivni souhrny a dalsi kroky, ktere byly prokazatelne
  prekryte novejsim stavem.

#### Rozhodnuti

- Historicke bloky se neprepisuji ani nemazou.
- Chybejici kanonicke dvojice se kvuli P6 hromadne nezakladaji.
- Neovereny private provozni stav, zejmena zivy rezim Rodinneho kalendare, se
  nesmi domyslet.

#### Dalsi krok

- Prejit k jednomu uplnemu overeni toku e-mail -> private vault -> R2 TXT.

#### Navrhovane dalsi kroky

- Po praktickem toku provest provozni prejimku R2-Adama z pohledu Jany.
- Embeddings otevrit jen pri novem dukazu, ze textove hledani nestaci.

#### Technicky dukaz

- P0 audit nadale hlasi nula formalnich rozporu.
- P5 ranking vraci pro R2-Adam a Kalendar kanonicke zdroje jako prvni a u
  nematerializovanych proudu priznava slabsi autoritu.
- Private obsah nebyl pri P6a ani P6b cten nebo zapisovan.

### 2026-08-01 12:04 CEST - P7 otevreno po odhalenem runtime driftu

#### Hotovo

- Zivy redigovany readiness audit potvrdil, ze Rodinny kalendar je
  `enabled` a aktivni, prestoze kanonicka projektova pamet vedla stav jako
  neovereny.
- Dohledana pricina: aktivace probehla po implementacnim checkpointu bez
  git-safe redigovaneho writebacku. P6 nasledne private runtime necetlo a
  bezpecne odmitlo aktivaci domyslet.

#### Rozhodnuti

- Pamet a precedence zdroju jsou spravne pro historii a pravidla, ale samy
  nejsou dukazem aktualniho promenliveho runtime stavu.
- Dostupny read-only live audit ma pred aktualnim tvrzenim prednost.

#### Dalsi krok

- P7 ma navrhnout a otestovat nejmensi ochranu: pro dotazy `aktivni`, `bezi`
  nebo `pripraveno` pouzit registrovany redigovany live status; bez nej
  vyslovne uvest stari a nejistotu snapshotu.

#### Navrhovane dalsi kroky

- Zacit read-only mapovanim existujicich capability a rozhodovaciho mista
  agenta.
- Pouzit pouze synteticke testy; necist private obsah a nevolat transport.
- Provozni writeback drzet redigovany a bez tajemstvi.

#### Technicky dukaz

- Readiness 2026-08-01: `status=active`, `config_mode=enabled`,
  `automation_active=true`, `planner_ready`, `blocking_count=0`.
- Git blame priradil souhrn `neovereno` commitu `3c727d7` z P6b; tento audit
  zamerne necetl private konfiguraci.

### 2026-08-01 14:52 CEST – Samantha před aktuálním provozním tvrzením použije dostupný bezpečný live audit a bez něj přizná stáří i nejistotu paměti.

Hotovo:
- Samantha před aktuálním provozním tvrzením použije dostupný bezpečný live audit a bez něj přizná stáří i nejistotu paměti.
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- Dostupný bezpečný live audit má přednost; bez něj se uvádí stáří a nejistota snapshotu.

Další krok:
- V Cockpitu vytvořit jeden čistý checkpoint bez nasazení.

Navrhované další kroky:
- Po případném pozdějším nasazení ověřit kalendářní routing krátkým read-only dotazem.

Technický důkaz:
- rychlá Cockpit brána syntaxe a whitespace: 5.8 s, výsledek OK; cílené testy potvrdila dokončovací účtenka vývojového tahu.
- Pracovní proud: `project-samantha-agent-rag`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`connected`.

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

### 2026-10-21 18:45 CEST – P8 stáří startup souhrnu

#### Hotovo

- `memory_truth_audit` porovnává explicitní datum v Samantha core souhrnu s
  datem v označeném aktuálním stavu kanonického handoffu.
- Starší souhrn je vypsán jako kandidát k ruční revizi v paměťovém i systémovém
  auditu; systémový report doplní odpovídající doporučení.
- `samantha_core.md` už neuvádí P7 jako otevřený další krok a odkazuje na
  handoff/TVBCP pro aktuální stav.

#### Rozhodnutí

- Porovnání data je pouze review signal, ne důkaz obsahového rozporu.
- Audit zůstává read-only a nepřepisuje paměť.

#### Další krok

- Při budoucím kandidátu obsahově porovnat souhrn s handoffem před opravou.

#### Navrhované další kroky

- Při budoucím kandidátu obsahově porovnat souhrn s handoffem před opravou.

#### Technický důkaz

- Cílené testy po zápisu projektu: 11/11 PASS. Rychlý systémový audit v 18:45
  po srovnání dat hlásí nula kandidátů.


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
