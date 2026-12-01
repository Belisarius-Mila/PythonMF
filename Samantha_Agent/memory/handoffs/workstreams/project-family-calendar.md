<!-- SAMANTHA_CURRENT_STATUS_START -->
## 2026-12-01 20:17 CET — Společný balíček kalendáře připravený k vydání

Hotovo: Připravené úplné vyřízení SMS incidentů (prověřit původní výsledek,
uzavřít bez dalšího odesílání a vrátit k prověření), automatický archiv
minulých známých neúspěchů a údaj o příští e-mailové kontrole. Aktuální
problém je nahoře a v Co teď; po vyřízení zůstane v archivu.

Rozhodnutí: Míla výslovně zadal začlenění projektové práce a vše p+n.
Uzavření nepotvrzuje doručení, návrat nepovoluje resend. Původní SMS,
pravidlo, příjemci i plánovač se tímto vydáním neopakují ani nemění.

Další krok: Dokončit schválené p+n celého ověřeného balíčku registrovanou
cestou Luny; rozhoduje release_result.json a release_verification.json.
Navrhované další kroky: Po vydání obnovit Cockpit a fyzicky převzít ovládání.

Technický důkaz: Povinná brána integrační opravy1608 PASS, společné cílené
kontroly44 PASS. Úloha90add0fa943ddb0c8b714ac6bd7ff195 zachovala původní snapshot a jeden
ručně zkontrolovaný konflikt řádku UI; společný kandidát prochází povinnou
programovou bránou. Její konečný výsledek a převzetí jsou v této integrační
účtence. Původní doručení bylo doplněné na DELIVERED bez senderu. Soukromé
podklady: family_calendar/sms_review_completion_20261201/. Tento zápis sám
nepotvrzuje vydání ani fyzickou přejímku.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## 2026-11-16 12:27 CET — Hodinové kontroly připravené místně

Hotovo: hodinové kontroly od08:00 do23:00 a kontrola při spuštění služby,
bez odesílání před08:00 v Europe/Prague. Poslední dohnání v den události
(D-0), pouze pokud předchozí pokusy nebyly přijaté ani nejisté. Prokazatelné
NOT_SENT lze opakovat s novým číslem pokusu, původní doklad se nepřepisuje;
nejvýše24 pokusů pro jeden den/offset. SMTP_ACCEPTED, PARTIAL, SENDING nebo
DELIVERY_UNKNOWN nepovolují automatické opakování. Hotové události se
přeskočí před čtením hesla. Dřívější záznamy bez attempt se čtou jako pokus0.

Rozhodnutí: Míla schválil zpevnění, změnil navržený interval15min na1hodinu
a potvrdil nalezení domněle chybějící zprávy. Živý audit ověřil automatiku
enabled,12 dokladů a0 blokátorů; obě dotčené zprávy byly nalezené v INBOX.
Žádné osoby, data narození, adresy ani texty zpráv se do zápisu neukládají.

Další krok: dokončit nyní výslovně schválené p+n kompatibilního Cockpitu a poté
registrované family_calendar_hourly_schedule: nový preview a apply se
shodným otiskem, potvrzeným rozsahem a již platnou globální brzdou. Před
přepnutím ověří načtený kód, uloží původní plist a stav přechodu. Při nejistém
bootstrap se nic neopakuje ani nezastavuje možný odesílající worker.
RunAtLoad může spustit již schválenou automatiku; nový rozsah se povolí
samostatným soukromým policy.json teprve při této aktivaci. Do té doby
zůstává původní denní D-2/D-1 provoz. Míla následně výslovně zadal „pokračuj p+n“; toto vydání je tedy schválené.

Navrhované další kroky: ověřit první přirozenou hodinovou kontrolu; stavy
PARTIAL/DELIVERY_UNKNOWN nadále řešit ručně bez automatického retry.

Technický důkaz:245 kalendářových testů PASS,13 nových scénářů (souběh,
D-0, staré doklady, oddělené retry, havárie, limit, noční blokace, načtený
reader, změněný plán a nejistý bootstrap). Živě pouze read-only preview;
žádné odeslání ani změna LaunchAgentu/Keychain. Konečná brána, commit a
navazující aktivace mají soukromý doklad family_calendar/hourly_development/
development.json. Fyzická přejímka nové automatiky zatím neproběhla.


# Handoff pracovního proudu: Rodinný kalendář

Nazev: Rodinný kalendář
Pracovni proud: project-family-calendar
Typ: Project
Priorita: 1
Stav: SMS pravidlo místně vyvinuté, soukromý návrh vypnutý; čeká p+n a potvrzený SMS test
Pripomenout pri startu: ne

Co se resilo:
Od read-only náhledu D-2/D-1 se projekt posunul přes per-recipient stav,
privátní atomickou persistenci, idempotenci, dry-run, SMTP adaptér a přesně
potvrzovaný jednorázový runner až k živé diagnostice iCloud SMTP. Dva dřívější
testovací pokusy skončily jako `delivery_unknown`; pozorované doručení bylo
nulové, ale staré výsledky zpětně nelze prohlásit za jistě neodeslané.
No-send autentizační a envelope diagnostika později potvrdila funkční
přihlášení i přijetí odesílatele a všech čtyř příjemců bez volání `DATA`.
Následný hotfix oddělil potvrzení `DATA` od chyby při ukončení SMTP relace.

Co je hotove:
- Read-only náhled D-2/D-1 v Cockpitu je hotový a ručně ověřený.
- Cílový model používá jeden společný e-mail pro čtyři pevné příjemce uložené
  pouze v soukromé konfiguraci; příjemci o sobě mohou vědět.
- Stavový automat rozlišuje výsledek každého příjemce, podporuje recovery a
  idempotenci a při `delivery_unknown` zůstává fail-closed.
- Soukromá konfigurace schématu 2, atomické úložiště delivery stavů,
  jedno-workerový koordinátor, dry-run orchestrátor, SMTP adaptér a
  jednorázový potvrzovaný runner jsou implementované.
- No-send diagnostika rozlišuje autentizaci, TLS a SMTP envelope. Ověřený
  envelope preflight přijal odesílatele i všechny čtyři příjemce, provedl
  `RSET` a nevolal `DATA` ani odeslání.
- Commit `d38a37f` zachovává potvrzený výsledek `DATA` i při následné chybě
  `QUIT`; bez potvrzení `DATA` zůstává výsledek `delivery_unknown`.
- Hotfix je na `main` a `origin/main`, byl nasazen a Cockpit řízeně
  restartován. Prošlo 158 kalendářových testů, plná brána 1134 testů,
  vzdálená Quality Gate a smoke test 5/5.
- První nový test po hotfixu byl ručně a přesně potvrzený. SMTP výsledek byl
  `sent`, server přijal 4/4 příjemců, nikoho neodmítl, nezůstal žádný neznámý
  výsledek a relace se korektně ukončila. Míla následně potvrdil skutečné
  doručení 4/4.
- Automatické odesílání zůstává vypnuté a při obnově neběžel žádný SMTP runner.
- Ostrý runtime režim `enabled` je implementovaný nad existující atomickou
  persistencí, idempotencí, recovery, Keychain a iCloud SMTP adaptérem.
- Plánovací vstup volí režim podle soukromé konfigurace. `disabled` a
  `dry_run` nemají cestu ke čtení tajemství nebo transportu.
- Recovery mění přerušené `sending` na `delivery_unknown`; každý `partial`
  nebo `delivery_unknown` globálně blokuje další automatické pokusy.

Co neni hotove:
- Dva starší výsledky `delivery_unknown` zůstávají historicky nejisté a hotfix
  je nemůže zpětně překlasifikovat.
- Ostrý automatický režim D-2/D-1 není zapnutý ani provozně ověřený.
- Potvrzovaná aktivační apply brána zatím není implementovaná.
- Neexistuje samostatný potvrzovaný workflow pro ruční uzavření blokujícího
  `partial` nebo `delivery_unknown`.

Dalsi krok:
Samostatně implementovat potvrzovanou aktivační bránu s revalidací
fingerprintu, bezpečným odpojením plánovače, atomickou změnou jediného pole
`mode`, ověřením konfigurace, novým načtením a závěrečným readiness auditem.
Do samostatného potvrzení režim neměnit ani nic automaticky neodesílat.

Navrhovane dalsi kroky:
- Po začlenění znovu spustit redigovaný aktivační preview z čistého `main`.
- Teprve po samostatné globální a lokální potvrzovací větě rozhodnout, zda
  automatiku skutečně aktivovat.
- Navrhnout zvláštní ruční workflow pro uzavření blokujícího stavu; nespojovat
  jej s aktivační branou.
- D-1 smí být náhrada jen po jistém neodeslání D-2; starý nebo nový
  `delivery_unknown` se automaticky neopakuje.

Zmenene nebo relevantni soubory:
- `app/family_calendar.py`
- `app/family_calendar_delivery.py`
- `app/family_calendar_delivery_store.py`
- `app/family_calendar_delivery_coordinator.py`
- `app/family_calendar_delivery_config.py`
- `app/family_calendar_delivery_runner.py`
- `app/family_calendar_delivery_automatic.py`
- `app/family_calendar_delivery_keychain.py`
- `app/family_calendar_delivery_test_email.py`
- `app/family_calendar_icloud_smtp_client.py`
- `app/family_calendar_smtp_adapter.py`
- `scripts/family_calendar_delivery_test_email.py`
- `scripts/family_calendar_delivery_automatic.py`
- `scripts/family_calendar_delivery_smtp_diagnose.py`
- `scripts/family_calendar_delivery_smtp_envelope_diagnose.py`
- `tests/test_family_calendar*.py`

Bezpecnost / neukladat:
- Neukládat hesla, tokeny, API klíče, skutečné adresy ani soukromý obsah do
  Gitu, projektové paměti nebo testů.
- Starý `delivery_unknown` nikdy automaticky neopakovat ani označit za jisté
  neodeslání jen podle chybějícího pozorovaného doručení.

### Automatický checkpoint 2026-07-22 08:48 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Čistý builder náhledu D-2/D-1 a cílené testy jsou hotové
- Ověření: plná Cockpit brána: 980 testů, 208.3 s, výsledek OK
- Změněné cesty před paměťovým zápisem (2): `Samantha_Agent/app/family_calendar.py`, `Samantha_Agent/tests/test_family_calendar.py`
- Commit: `Doplnit náhled upozornění rodinného kalendáře`
- Další krok: Potvrdit checkpoint tohoto kroku v Cockpitu

### Dokumentační checkpoint 2026-07-22 11:03 CEST

- Implementační checkpoint výše už byl dokončen: commit `531ed75` je na
  `main` a `origin/main`. Jeho tehdejší řádek „Potvrdit checkpoint“ tímto
  novějším záznamem pozbývá platnosti.
- Projektová paměť, aktivní registr a aktuální souhrn tohoto handoffu jsou
  srovnány se skutečně dokončeným stavem builderu.
- GitHub Cockpit Quality Gate nově sleduje `app/family_calendar.py` a všechny
  `tests/test_family_calendar*.py` při pull requestu i pushi.
- Ověření: 28 cílených testů prošlo; plná lokální Cockpit Quality Gate prošla
  s 980 testy za 208.0 s; `git diff --check` byl součástí zelené brány.
- Další krok: navrhnout samostatné read-only zobrazení náhledu v Cockpitu,
  stále bez odesílání a bez persistence doručení.

### Automatický checkpoint 2026-07-22 12:01 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Cockpit bezpečně zobrazuje náhledy D-2/D-1 bez odesílání a persistence
- Ověření: plná Cockpit brána: 983 testů, 304.3 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/app/cockpit.py`, `Samantha_Agent/app/family_calendar.py`, `Samantha_Agent/tests/test_family_calendar.py`, `Samantha_Agent/tests/test_family_calendar_cockpit.py`
- Commit: `Doplnit read-only náhled rodinných upozornění`
- Další krok: Potvrdit checkpoint a potom ručně ověřit náhled na Macu nebo iPhonu

### Dokumentační checkpoint 2026-07-22 13:20 CEST

- Implementační checkpoint výše je dokončen: commit `021adf5` je na `main`
  a `origin/main`. Jeho řádek „Potvrdit checkpoint“ tímto novějším záznamem
  pozbývá platnosti.
- Míla ručně potvrdil, že read-only náhled v Cockpitu funguje.
- Ověření: 22 kalendářových testů, plná Cockpit brána s 983 testy, vzdálená
  GitHub Gate a živý smoke test 5/5 prošly.
- Projektová paměť, aktivní registr, aktuální souhrn handoffu a TVBCP jsou
  srovnány se skutečně dokončeným stavem.
- Další krok: samostatná read-only fáze návrhu jednoho ručně potvrzovaného
  testovacího e-mailu; zatím nic neodesílat ani nezapínat automatiku.

### Rozhodnutí o cílovém automatickém odesílání 2026-07-22 14:19 CEST

- Míla potvrdil cílový počet čtyř příjemců. Adresy budou pevně uložené pouze
  v soukromé konfiguraci Samanthy mimo Git, projektovou paměť a testy.
- Cílem je jeden společný e-mail všem čtyřem příjemcům; příjemci o sobě mohou
  vědět. Po bezpečném zprovoznění proběhne běžné odesílání automaticky bez
  ruční kontroly jednotlivých zpráv.
- D-2 je standardní automatický termín. D-1 je náhradní termín pouze tehdy,
  když D-2 prokazatelně nebylo odesláno. Stav `delivery_unknown` se automaticky
  neopakuje a vyžaduje diagnostické vyřešení.
- Riziko částečného přijetí společného e-mailu se musí sledovat zvlášť pro
  každého příjemce. Audit bude git-safe a redigovaný, bez adres a obsahu zprávy.
- Rozhodnutí je návrhový cíl, nikoli tvrzení o hotové implementaci. V tomto
  kroku se nic neodesílalo a automatika zůstává vypnutá.
- Další krok: read-only návrh soukromé konfigurace, odesílacího adaptéru,
  per-recipient stavu, idempotence a plánovače.

### Automatický checkpoint 2026-07-22 14:24 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Handoff a TVBCP nyní zachycují čtyři pevné příjemce a cílové automatické odesílání
- Ověření: plná Cockpit brána: 986 testů, 257.7 s, výsledek OK
- Změněné cesty před paměťovým zápisem (2): `Samantha_Agent/memory/handoffs/workstreams/project-family-calendar.md`, `Samantha_Agent/memory/tvbcp/workstreams/project-family-calendar.md`
- Commit: `Zapsat cílový model automatických rodinných upozornění`
- Další krok: Navrhnout read-only kontrakt soukromé konfigurace, odesílacího adaptéru a stavu doručení

### Automatický checkpoint 2026-07-22 15:59 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán čistý stavový automat D-2/D-1 s per-recipient výsledky a cílenými testy
- Ověření: plná Cockpit brána: 986 testů, 256.0 s, výsledek OK
- Změněné cesty před paměťovým zápisem (2): `Samantha_Agent/app/family_calendar_delivery.py`, `Samantha_Agent/tests/test_family_calendar_delivery.py`
- Commit: `Doplnit stavový automat doručení rodinného kalendáře`
- Další krok: Doplnit soukromou konfiguraci čtyř příjemců a atomickou persistenci stavu bez zapnutí SMTP

### Automatický checkpoint 2026-07-22 16:39 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidáno privátní atomické úložiště delivery stavů, recovery a cílené bezpečnostní testy
- Ověření: plná Cockpit brána: 1007 testů, 213.9 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `.github/workflows/cockpit-quality-gate.yml`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_store.py`, `Samantha_Agent/tests/test_family_calendar_delivery_store.py`
- Commit: `Doplnit atomické úložiště doručení rodinného kalendáře`
- Další krok: Doplnit loader soukromé konfigurace přesně čtyř příjemců v režimu disabled bez zapnutí SMTP

### Automatický checkpoint 2026-07-22 17:15 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán jedno-workerový koordinátor s recovery, fail-closed transportem a testy skutečného souběhu i pádu procesu
- Ověření: plná Cockpit brána: 1014 testů, 213.5 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_coordinator.py`, `Samantha_Agent/tests/test_family_calendar_delivery_coordinator.py`
- Commit: `Doplnit koordinátor doručení rodinného kalendáře`
- Další krok: Doplnit loader soukromé konfigurace čtyř příjemců v režimu disabled a předávat ji výhradně koordinátoru

### Automatický checkpoint 2026-07-22 18:06 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán fail-closed read-only loader přesně čtyř příjemců v režimu disabled s ochranou soukromí a cílenými testy
- Ověření: plná Cockpit brána: 1025 testů, 262.6 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_config.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config.py`
- Commit: `Doplnit privátní konfiguraci doručení rodinného kalendáře`
- Další krok: Propojit loader s bezpečným runnerem, který v režimu disabled nevolá koordinátor ani transport a vrací pouze redigovaný no-op stav

### Automatický checkpoint 2026-07-22 18:21 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Bod 3a přidal redigovaný fail-closed runner bez volání koordinátoru nebo transportu
- Ověření: plná Cockpit brána: 1029 testů, 260.9 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_runner.py`, `Samantha_Agent/tests/test_family_calendar_delivery_runner.py`
- Commit: `Doplnit bezpečný runner doručení rodinného kalendáře`
- Další krok: Navrhnout bod 3b s bezpečným dry-run režimem bez SMTP

### Automatický checkpoint 2026-07-22 18:57 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Runner podporuje redigovaný dry-run D-2 a D-1 bez runtime I/O nebo transportu
- Ověření: plná Cockpit brána: 1032 testů, 259.9 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/app/family_calendar_delivery_config.py`, `Samantha_Agent/app/family_calendar_delivery_runner.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config.py`, `Samantha_Agent/tests/test_family_calendar_delivery_runner.py`
- Commit: `Doplnit bezpečný dry-run doručení rodinného kalendáře`
- Další krok: Doplnit čistý builder jednoho společného e-mailového obalu pro čtyři příjemce bez SMTP

### Automatický checkpoint 2026-07-22 19:28 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán čistý redigovaný builder jednoho upozornění pro čtyři příjemce
- Ověření: plná Cockpit brána: 1037 testů, 259.9 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `Samantha_Agent/app/family_calendar.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_message.py`, `Samantha_Agent/tests/test_family_calendar_delivery_message.py`
- Commit: `Doplnit společný e-mailový obal rodinného kalendáře`
- Další krok: Implementovat SMTP adaptér s injektovaným falešným klientem bez skutečného odesílání

### Automatický checkpoint 2026-07-22 20:08 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán redigovaný SMTP adaptér s falešným klientem a čtyřmi výsledky přijetí
- Ověření: plná Cockpit brána: 1043 testů, 259.2 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_smtp_adapter.py`, `Samantha_Agent/tests/test_family_calendar_smtp_adapter.py`
- Commit: `Doplnit testovaný SMTP adaptér rodinného kalendáře`
- Další krok: Propojit adaptér s koordinátorem v end-to-end testu stále pouze s falešným SMTP klientem

### Automatický checkpoint 2026-07-22 20:23 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Doplněn redigovaný end-to-end tok s falešným SMTP klientem, persistencí a idempotencí
- Ověření: plná Cockpit brána: 1047 testů, 260.0 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/app/family_calendar_smtp_adapter.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/tests/test_family_calendar_delivery_integration.py`
- Commit: `Propojit SMTP adaptér s koordinátorem rodinného kalendáře`
- Další krok: Rozšířit privátní konfiguraci o odesílatele a bezpečnou referenci na přihlašovací tajemství bez skutečného SMTP

### Automatický checkpoint 2026-07-22 20:39 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Schéma 2 bezpečně přidává redigovanou adresu odesílatele bez hesla nebo SMTP
- Ověření: plná Cockpit brána: 1050 testů, 256.4 s, výsledek OK
- Změněné cesty před paměťovým zápisem (3): `Samantha_Agent/app/family_calendar_delivery_config.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config.py`, `Samantha_Agent/tests/test_family_calendar_delivery_runner.py`
- Commit: `Rozšířit konfiguraci rodinného kalendáře o odesílatele`
- Další krok: Připravit explicitní bezpečnou aktualizaci soukromé konfigurace na schéma 2 a ověřit ji bez SMTP

### Automatický checkpoint 2026-07-22 20:54 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán redigovaný dvoukrokový přechod schématu 1 na 2 s atomickým zápisem a soukromou zálohou
- Ověření: plná Cockpit brána: 1056 testů, 256.6 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `Samantha_Agent/app/family_calendar_delivery_config.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_config_migration.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config_migration.py`
- Commit: `Doplnit bezpečnou migraci konfigurace rodinného kalendáře`
- Další krok: Vytvořit redigovaný plán nad skutečnou privátní konfigurací s lokálně získaným odesílatelem a teprve po kontrole potvrdit apply

### Automatický checkpoint 2026-07-22 21:11 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Dokončen bod 4d: lokální preview/apply runner, redigované CLI a cílené bezpečnostní testy
- Ověření: plná Cockpit brána: 1063 testů, 255.8 s, výsledek OK
- Změněné cesty před paměťovým zápisem (7): `Samantha_Agent/app/family_calendar_delivery_config_migration.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config_migration.py`, `Samantha_Agent/app/family_calendar_delivery_config_migration_runner.py`, `Samantha_Agent/scripts/family_calendar_delivery_config_migrate.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config_migration_runner.py`
- Commit: `Doplnit bezpečný lokální runner migrace konfigurace`
- Další krok: Spustit pouze redigovaný preview v prostředí vlastnícím privátní konfiguraci

### Automatický checkpoint 2026-07-22 22:10 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán create-only inicializátor schématu 2 se skrytým zadáním čtyř adres, přesným potvrzením a bezpečnostními testy
- Ověření: plná Cockpit brána: 1074 testů, 217.7 s, výsledek OK
- Změněné cesty před paměťovým zápisem (7): `Samantha_Agent/app/file_persistence.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/tests/test_file_persistence.py`, `Samantha_Agent/app/family_calendar_delivery_config_initializer.py`, `Samantha_Agent/scripts/family_calendar_delivery_config_initialize.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config_initializer.py`
- Commit: `Doplnit bezpečný inicializátor konfigurace rodinného kalendáře`
- Další krok: Spustit inicializátor v prostředí vlastnícím privátní data a ponechat novou konfiguraci v režimu disabled

### Automatický checkpoint 2026-07-23 06:32 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Doplněn atomický přechod konfigurace Rodinného kalendáře z disabled do dry_run
- Ověření: plná Cockpit brána: 1083 testů, 308.3 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_config_transition.py`, `Samantha_Agent/scripts/family_calendar_delivery_config_enable_dry_run.py`, `Samantha_Agent/tests/test_family_calendar_delivery_config_transition.py`
- Commit: `Doplnit bezpečný přechod kalendáře do dry-run`
- Další krok: V hlavním prostředí spustit pouze read-only preview skriptu family_calendar_delivery_config_enable_dry_run.py bez --apply.

### Automatický checkpoint 2026-07-23 07:11 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán read-only orchestrátor dnešních D-2/D-1 kandidátů s redigovaným CLI a aktivními pojistkami proti runtime I/O
- Ověření: plná Cockpit brána: 1091 testů, 226.1 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_dry_run.py`, `Samantha_Agent/scripts/family_calendar_delivery_dry_run.py`, `Samantha_Agent/tests/test_family_calendar_delivery_dry_run.py`
- Commit: `Doplnit provozní dry-run rodinného kalendáře`
- Další krok: Spustit redigovaný provozní dry-run v prostředí vlastnícím privátní kalendář a konfiguraci

### Automatický checkpoint 2026-07-23 07:50 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán iCloud STARTTLS klient s povinně injektovanou SMTP relací, redigovanými výsledky a testy bez sítě
- Ověření: plná Cockpit brána: 1097 testů, 232.9 s, výsledek OK
- Změněné cesty před paměťovým zápisem (4): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_icloud_smtp_client.py`, `Samantha_Agent/tests/test_family_calendar_icloud_smtp_client.py`
- Commit: `Doplnit testovaný iCloud SMTP klient rodinného kalendáře`
- Další krok: Připravit samostatný přesně potvrzovaný testovací runner s lokálním iCloud tajemstvím

### Automatický checkpoint 2026-07-23 08:06 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán bezpečný jednorázový SMTP runner s redigovaným preview, přesným potvrzením a testy bez sítě
- Ověření: plná Cockpit brána: 1105 testů, 218.5 s, výsledek OK
- Změněné cesty před paměťovým zápisem (5): `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/app/family_calendar_delivery_test_email.py`, `Samantha_Agent/scripts/family_calendar_delivery_test_email.py`, `Samantha_Agent/tests/test_family_calendar_delivery_test_email.py`
- Commit: `Doplnit potvrzovaný iCloud testovací e-mail rodinného kalendáře`
- Další krok: Spustit pouze redigovaný preview runneru v prostředí s privátní konfigurací a teprve samostatně potvrdit jeden skutečný testovací e-mail

### Dokumentační checkpoint 2026-07-23 17:07 CEST

- Stav byl obnoven z nejnovějšího nouzového autosavu bez opisování soukromých
  údajů. Dva dřívější živé testovací pokusy vrátily `delivery_unknown`;
  pozorované doručení bylo nulové, ale tyto staré výsledky zůstávají nejisté.
- No-send autentizační diagnostika a envelope preflight následně potvrdily
  funkční přihlášení, přijetí odesílatele i všech čtyř příjemců, `RSET` a
  nulové volání `DATA` nebo odeslání.
- Diagnostický hotfix v commitu `d38a37f` oddělil potvrzení `DATA` od
  následného `QUIT`. Potvrzené `DATA` se už při chybě ukončení relace
  nepřeklasifikuje na `delivery_unknown`.
- Ověření hotfixu: 158 kalendářových testů, plná brána 1134 testů, vzdálená
  Quality Gate, nasazení, řízený restart a smoke test 5/5 prošly.
- `d38a37f` je na `main` i `origin/main`. Automatické odesílání zůstává
  vypnuté a při obnově neběžel žádný testovací SMTP runner.
- Další krok: právě jeden nový, ručně a přesně potvrzený testovací e-mail přes
  nasazený hotfix. Při jakémkoli jiném výsledku než úplně potvrzeném přijetí
  nic automaticky neopakovat.

### Dokumentační checkpoint 2026-07-23 17:25 CEST

- Právě jeden nový testovací e-mail byl po redigovaném preview ručně a přesně
  potvrzený. App-specific heslo bylo zadáno skrytě mimo chat.
- SMTP výsledek: `status=sent`, `recipient_count=4`, `accepted_count=4`,
  `refused_count=0`, `unknown_count=0`, `transport_called=true` a
  `session_close_ok=true`.
- Míla následně potvrdil skutečné doručení `RECEIVED_COUNT=4`.
- Testovací brána je tím úspěšně uzavřená. Automatické D-2/D-1 odesílání
  zůstává vypnuté.
- Další krok: samostatná read-only revize cesty k automatickému provozu,
  zejména plánovače, přechodu režimu, persistence, idempotence a recovery.
  Během revize nic nezapínat ani neodesílat.

### Vývojový checkpoint 2026-07-23 19:52 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán dedikovaný plánovací vstup, který pouze deleguje na existující
  provozní dry-run a nemá cestu k SMTP, odesílání ani zápisu runtime stavu.
- Ověření: 167 kalendářových testů a plná Cockpit brána 1143 testů prošly.
  Živý redigovaný dry-run nevolal koordinátor ani transport a nevytvořil
  stavový nebo worker soubor.
- Readiness posun: `planner_runner_missing` je uzavřený; zbývá
  `planner_not_installed`, chybějící Keychain reference a nedostupný
  automatický režim.
- Změněné cesty před paměťovým zápisem (4):
  `Samantha_Agent/scripts/family_calendar_delivery_run.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_dry_run.py`.
- Commit: `Doplnit bezpečný plánovací runner rodinného kalendáře`
- Další krok: Po začlenění do `main` vytvořit pouze read-only náhled budoucí
  LaunchAgent konfigurace; nic nezapisovat, neinstalovat ani nenačítat.

### Vývojový checkpoint 2026-07-23 20:03 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán read-only náhled budoucí LaunchAgent konfigurace jako
  samostatný builder a JSON CLI bez apply, instalační nebo load cesty.
- Náhled validuje Python, plánovací runner a denní čas; kandidát pro 08:00 má
  `RunAtLoad=false` a `ProcessType=Background`.
- Ověření: 171 kalendářových testů a plná Cockpit brána 1147 testů prošly.
  Živý náhled nevytvořil plist, nevolal `launchctl`, nečetl Keychain,
  nevolal transport a neprovedl žádný zápis.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_planner_preview.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_planner_preview.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_planner_preview.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit read-only náhled plánovače kalendáře`
- Další krok: Samostatně navrhnout potvrzovanou bránu pro zápis plist pouze
  v režimu `dry_run`; zatím plist nezapisovat ani nenačítat.

### Vývojový checkpoint 2026-07-23 20:52 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidána dvoukroková create-only instalační brána pro dry-run
  LaunchAgent plist. Preview vrací přesnou konfiguraci, fingerprint a
  potvrzovací kontrakt; apply znovu kontroluje nezměněné vstupy.
- Bezpečnost: zápis je atomický s právy `0600`, odmítá existující nebo
  symlinkový cíl a nemá cestu k `launchctl`, Keychain ani transportu.
- Ověření: 34 cílených bezpečnostních testů, 177 kalendářových testů a plná
  Cockpit brána 1153 testů prošly. Zápisové testy používaly pouze dočasné
  adresáře; živě proběhl pouze read-only preview a systémový plist nevznikl.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_planner_install.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_planner_install.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_planner_install.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit potvrzovanou instalaci plánovače kalendáře`
- Další krok: Po checkpointu spustit z `main` pouze instalační preview.
  Skutečný create-only zápis vyžaduje další Mílovo rozhodnutí, přesnou
  potvrzovací větu a fingerprint; plist zatím nenačítat.

### Automatický checkpoint 2026-07-23 22:36 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán dvoukrokový create-only Keychain setup s redigovaným preview,
  přesným potvrzením a heslem zadávaným pouze skrytým systémovým promptem.
- Ověření: 185 kalendářových testů a plná Cockpit brána 1167 testů, výsledek
  OK. Živý read-only readiness audit potvrdil existenci reference bez čtení
  hesla, zápisu nebo odesílání.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_keychain_setup.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_keychain_setup.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_keychain_setup.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit bezpečný Keychain setup kalendáře`
- Další krok: Z `main` vytvořit pouze read-only náhled budoucího načtení
  LaunchAgentu a rollback postupu; `launchctl` zatím nevolat, neměnit
  automatický režim a nic neodesílat.

### Automatický checkpoint 2026-07-23 22:57 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán čistě read-only náhled přesné operace načtení LaunchAgentu,
  ověření a rollbacku bez spouštěcí nebo zápisové cesty.
- Ověření: 189 kalendářových testů a plná Cockpit brána 1171 testů, výsledek
  OK. Živý náhled prošel bez issues a následný readiness audit stále potvrdil
  `planner_not_loaded`.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_launchctl_preview.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_launchctl_preview.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_launchctl_preview.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit read-only náhled načtení plánovače`
- Další krok: Po začlenění spustit z `main` pouze stejný read-only náhled.
  Samostatně pak navrhnout potvrzovanou load bránu; zatím `launchctl` nevolat,
  neměnit automatický režim a nic neodesílat.

### Automatický checkpoint 2026-07-24 07:32 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidána dvoukroková potvrzovaná load brána pro dry-run LaunchAgent
  s revalidací fingerprintu, přesným stavovým probem a ověřovaným rollbackem.
- Ověření: 198 kalendářových testů a plná Cockpit brána 1180 testů, výsledek
  OK. Živě proběhl pouze read-only `launchctl print`; readiness nadále
  potvrdil `planner_not_loaded`.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_launchctl_load.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_launchctl_load.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_launchctl_load.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit potvrzovanou load bránu plánovače`
- Další krok: Po začlenění a pushi spustit z `main` pouze read-only preview.
  Skutečný `bootstrap` vyžaduje novou globální i lokální potvrzovací větu a
  shodný fingerprint; automatický režim ani odesílání nezapínat.

### Provozní checkpoint 2026-07-24 08:12 CEST

- Pracovní proud: `project-family-calendar`
- Milník: LaunchAgent byl po přesné globální i lokální potvrzovací větě a
  ověření shodného fingerprintu načten. `bootstrap` skončil nulovým návratovým
  kódem, runtime probe potvrdil `loaded` a rollback nebyl potřeba.
- První naplánovaný dry-run: 2026-07-24 v 08:00; read-only audit v 08:10
  potvrdil `runs=1`, poslední návratový kód `0`, stav `not running` a
  `planner_ready`.
- Bezpečnost: konfigurace zůstala `dry_run`, `automation_active=false`,
  stavový ani worker soubor nevznikl a nebyl evidován stav `sending`,
  `partial` ani `delivery_unknown`. Transport ani e-mail nebyly spuštěny.
- Git: `main` a `origin/main` byly před tímto dokumentačním zápisem čisté a
  synchronizované na commitu `9842ac5`.
- Další krok: pouze read-only návrh přechodu do automatického režimu; zatím
  režim neměnit ani nic neodesílat.

### Automatický checkpoint 2026-07-24 08:34 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Přidán přesný read-only náhled budoucí aktivace z `dry_run` do
  `enabled`, včetně D-2/D-1 podmínek, idempotence, potvrzovacího kontraktu,
  bezpečného pořadí runtime kroků a fail-closed rollbacku.
- Bezpečnost: náhled nemá `--apply`, aktivační ani odesílací cestu. Režim
  `enabled` zůstává neimplementovaný; nebyl proveden zápis, runtime mutace,
  čtení hesla ani transport.
- Ověření: 203 kalendářových testů a plná Cockpit Quality Gate 1185 testů,
  výsledek OK. Živý náhled prošel bez issues; provozní předpoklady jsou
  připravené a jediný implementační blokátor je
  `automatic_mode_unavailable`.
- Změněné cesty před paměťovým zápisem (5):
  `Samantha_Agent/app/family_calendar_delivery_automation_preview.py`,
  `Samantha_Agent/scripts/family_calendar_delivery_automation_preview.py`,
  `Samantha_Agent/tests/test_family_calendar_delivery_automation_preview.py`,
  `Samantha_Agent/scripts/cockpit_quality_gate.py`,
  `Samantha_Agent/tests/test_cockpit_quality_gate.py`.
- Commit: `Doplnit read-only náhled aktivace kalendáře`
- Další krok: po začlenění zopakovat z `main` živý read-only náhled. Potom
  samostatně implementovat potvrzovanou aktivační bránu a ostrý plánovací
  vstup; zatím režim neměnit ani nic neodesílat.

### Vývojový checkpoint 2026-07-26 13:59 CEST

- Pracovní proud: `project-family-calendar`
- Souhrn: Ostrá plánovací větev `enabled` propojuje atomickou persistenci,
  idempotenci, recovery, pevnou Keychain identitu a redigovaný iCloud SMTP
  adaptér. `disabled` a `dry_run` zůstávají bez čtení tajemství a transportu.
- Recovery: přerušené `sending` přechází na `delivery_unknown`; každý
  `partial` nebo `delivery_unknown` zastaví všechny další automatické pokusy
  do ručního auditu.
- Ověření: 218 kalendářových testů a plná Cockpit Quality Gate 1252 testů,
  výsledek OK. Živý kontrolní běh zůstal `dry_run`, nevolal koordinátor ani
  transport a nezměnil konfiguraci nebo delivery stav.
- Bezpečnost: skutečné tajemství nebylo při vývoji ani testech načteno,
  síť ani SMTP transport nebyly použity a automatika nebyla aktivována.
- Commit: `Doplnit ostrý režim rodinného kalendáře`
- Další krok: samostatně implementovat potvrzovanou aktivační apply bránu.
  Režim zatím neměnit a nic automaticky neodesílat.

### Automatický checkpoint 2026-07-28 21:52 CEST

- Pracovní proud: `project-family-calendar`
- Hotovo: Aktivační brána bezpečně a potvrzovaně přepíná automatizaci z dry-run do enabled s ověřeným rollbackem; Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.
- Otevřeno: Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.; Lokální commity čekají na samostatný denní GitHub balíček.
- Rizika: Žádné další doložené provozní riziko.
- Stav při vytvoření checkpointu: testy prošly; tento historický blok sám nepotvrzuje pozdější nasazení.
- Ověření: plná Cockpit brána: 1217 testů, 290.5 s, výsledek OK
- Změněné cesty před paměťovým zápisem (7): `Samantha_Agent/app/family_calendar_delivery_automation_preview.py`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/test_cockpit_quality_gate.py`, `Samantha_Agent/tests/test_family_calendar_delivery_automation_preview.py`, `Samantha_Agent/app/family_calendar_delivery_automation_activation.py`, `Samantha_Agent/scripts/family_calendar_delivery_automation_activate.py`, `Samantha_Agent/tests/test_family_calendar_delivery_automation_activation.py`
- Commit: `Implement confirmed family calendar activation gate`
- Další krok: Zkontrolovat změny a vytvořit checkpoint v Cockpitu

### Provozní ověření 2026-08-01 12:04 CEST

- Hotovo: Redigovaný read-only readiness audit živě potvrdil aktivní režim,
  připravený plánovač a nula blokujících delivery stavů.
- Rozhodnutí: Kalendář je aktivní. Git-safe paměť je pro proměnlivý runtime
  pouze časovaný snapshot; aktuální tvrzení musí přednostně ověřit live audit.
- Další krok: Nic znovu neaktivovat ani neposílat kvůli testu. První přirozený
  plánovaný výsledek sledovat pouze přes redigovaný stav.
- Navrhované další kroky: Samostatný ruční workflow pro budoucí uzavření
  `partial` nebo `delivery_unknown` otevírat jen při skutečné potřebě.
- Technický důkaz: `status=active`, `config_mode=enabled`,
  `automation_active=true`, `planner_ready`, `blocking_count=0`,
  `sending=0`, `partial=0`, `delivery_unknown=0`. Audit nic nezapsal, nečetl
  tajemství a nevolal transport.


### 2026-11-16 12:27 CET — Hodinové dohnání upozornění

Hotovo: hodinové kontroly od08:00 do23:00 a kontrola při spuštění služby,
bez odesílání před08:00 v Europe/Prague. Poslední dohnání v den události
(D-0), pouze pokud předchozí pokusy nebyly přijaté ani nejisté. Prokazatelné
NOT_SENT lze opakovat s novým číslem pokusu, původní doklad se nepřepisuje;
nejvýše24 pokusů pro jeden den/offset. SMTP_ACCEPTED, PARTIAL, SENDING nebo
DELIVERY_UNKNOWN nepovolují automatické opakování. Hotové události se
přeskočí před čtením hesla. Dřívější záznamy bez attempt se čtou jako pokus0.

Rozhodnutí: Míla schválil zpevnění, změnil navržený interval15min na1hodinu
a potvrdil nalezení domněle chybějící zprávy. Živý audit ověřil automatiku
enabled,12 dokladů a0 blokátorů; obě dotčené zprávy byly nalezené v INBOX.
Žádné osoby, data narození, adresy ani texty zpráv se do zápisu neukládají.

Další krok: dokončit nyní výslovně schválené p+n kompatibilního Cockpitu a poté
registrované family_calendar_hourly_schedule: nový preview a apply se
shodným otiskem, potvrzeným rozsahem a již platnou globální brzdou. Před
přepnutím ověří načtený kód, uloží původní plist a stav přechodu. Při nejistém
bootstrap se nic neopakuje ani nezastavuje možný odesílající worker.
RunAtLoad může spustit již schválenou automatiku; nový rozsah se povolí
samostatným soukromým policy.json teprve při této aktivaci. Do té doby
zůstává původní denní D-2/D-1 provoz. Míla následně výslovně zadal „pokračuj p+n“; toto vydání je tedy schválené.

Navrhované další kroky: ověřit první přirozenou hodinovou kontrolu; stavy
PARTIAL/DELIVERY_UNKNOWN nadále řešit ručně bez automatického retry.

Technický důkaz:245 kalendářových testů PASS,13 nových scénářů (souběh,
D-0, staré doklady, oddělené retry, havárie, limit, noční blokace, načtený
reader, změněný plán a nejistý bootstrap). Živě pouze read-only preview;
žádné odeslání ani změna LaunchAgentu/Keychain. Konečná brána, commit a
navazující aktivace mají soukromý doklad family_calendar/hourly_development/
development.json. Fyzická přejímka nové automatiky zatím neproběhla.


## 2026-11-17 22:06 CET — Soukromé SMS v den rodinné události, vývoj bez aktivace

Hotovo: Samostatné SMS pravidlo pro jednu příjemkyni je připravené místně.
V den narozenin/svátku od09:00 Europe/Prague, pozdější hodinová kontrola
událost tentýž den dožene. Další den už včerejší SMS nevytváří. Respektuje
aktivní osoby a jejich reminders_enabled. Osobní oslovení/telefon a konkrétní
náhled jsou jen v soukromém vypnutém návrhu; nikdy v Git/docs.
Rozhodnutí: Míla zadal vývoj a následně výslovně schválil jednu testovací
SMS po dokončení lokálního commitu. Automatický provoz přesného pravidla
vyžaduje samostatný souhlas; vývoj, commit ani p+n jej nezapínají. Původní e-mailové D-2/D-1/D-0 příjemce a evidenci
neměníme; používá se existující hodinový dispatcher, bez nového LaunchAgentu.
Další krok: Po lokálním commitu provést jediný schválený test SMS se
stabilní identitou. Výsledek bude v soukromém completion.json; nejistý
pokus se neopakuje. Poté samostatné p+n a až po doloženém testu zvlášť
potvrzená aktivace přesného pravidla.
Navrhované další kroky: Fyzické přijetí testu a ověření skutečného běhového
kontextu Zpráv/iPhonu, potom první přirozená kontrola a živý stav v Cockpitu.
Technický důkaz:115 cílených kontrol PASS (SMS/hodinový kalendář, Messages,
Cockpit/JS, registry/workflow). Zahrnují souběh, letní/zimní čas, probuzení,
půlnoc během preflightu i zápisu záměru, vypnutá připomenutí, nové roční události, poškozený/
chybějící ledger a havárii před/po transportu. SQL potvrzení vyžaduje novější
ROWID, přesný plný telefon, přesný text a službu SMS; jiné texty/příjemci,
staré řádky, duplicitní shody nebo nečitelný attributed-only text zůstanou unknown.
Sending je trvalé před transportem. Opakuje se pouze prokazatelný preflight
not_sent nejdřív za1h, nejvýše24 pokusů; sent/delivered/failed/unknown/sending
se automaticky neopakují. Ztracené dokončení zůstává sending a je viditelné.
SMS chyba neblokuje e-mail a e-mailová chyba neblokuje SMS. Ruční replay
s --today nebo jinými argumenty SMS větev nikdy nespustí. Stav SMS v Cockpitu
je samostatný a redigovaný i při neověřeném e-mailovém stavu.
Soukromý návrh má700/600,0 doručovacích záznamů a enabled=false. Žádný skutečný
Messages send, model, změna systémových oprávnění, plánovače nebo e-mailového
nastavení. Vstupní živý audit ověřil původní automatiku active/0 blokátorů
s hodinovým policy; jeho aktivaci neopakovat.
Meze: Ověření skutečného SMS transportu, oprávnění Zpráv pro běhový proces
a doručení přes iPhone nejsou simulací potvrzené. Nedoložený výsledek se
přizná, neoznačí za doručený. Kódový proof neznamená zapnutou automatiku.
Finální brána/head/stav: private family_calendar/sms_development_20261117/
completion.json (targeted_tests.log, final_gate.log, private_preview.json).

## 2026-11-17 22:28 CET — Doručený původní test a schválené zapojení

Hotovo: Jediný schválený test byl po lokálním commitu odeslán a doručen.
Zprávy jej převedly na RCS; uživatel potvrdil doručení. Ověření původního
nového řádku nyní prokazuje plný kontakt, přesný dekódovaný text a delivered.
Nevznikl druhý pokus. Automatické pravidlo je před nasazením stále vypnuté.
Rozhodnutí: Míla výslovně schválil p+n a následné zapojení automatických
upozornění témuž soukromému kontaktu od09:00 v den narozenin/svátku;
hodinové dohnání jen tentýž den. Mac může zprávu odeslat jako SMS nebo RCS.
Další krok: Dokončit kontrolu a commit opravy, schválené p+n registrovanou
cestou a teprve po potvrzeném nasazení zapnout přesný soukromý policy.
Navrhované další kroky: Ověřit první přirozený hodinový běh a stav v Cockpitu.
Technický důkaz:118 cílených kontrol PASS. Chybějící import json v agentovém
obalu opraven; syntetické testy nyní skutečně volají registrované FunctionTool
status/preview/control, včetně verify a chybové větve. Foundation dekóduje
vlastní attributedBody bez aktivace aplikace; nečitelný text, jiný příjemce,
iMessage a více přesných shod dál zůstávají unknown. Ověření původního testu
má transport_called=false, delivered1/unknown0/attention0; enabled=false.
Soukromé důkazy, finální head/brána a následná aktivace budou v
family_calendar/sms_development_20261117/completion.json. Při nejistotě žádný
nový send. Odeslání přes vlastněný hodinový launchd kontext ještě nebylo
fyzicky potvrzené; test proběhl v terminálovém běhovém prostředí.

## 2026-11-18 08:51 CET — Aktivní SMS a otevřená kontrola prvního běhu

Hotovo: P+n obou commitů skončilo potvrzeným pushem a nasazením `d8d6df48`.
Pravidlo od 9:00 je aktivní v Cockpitu. Jediný schválený test byl doručen přes
RCS a při ověření se znovu neposílal.
Rozhodnutí: Platí schválené upozorňování v den události s hodinovým dohnáním
ještě tentýž den.
Další krok: Jen čtecí diagnostika původního automatického pokusu z 17. 11.
ve 23:00. Evidence uvádí `not_sent` po kontrole před odesláním, příčina dosud
neurčena. Nevyvolávat ruční odeslání ani přehrání včerejší události.
Navrhované další kroky: Po zjištění příčiny ověřit přirozený hodinový běh.
Technický důkaz: P+n `925ae85e8e6d0729f0aa3eb039253b69`, brána 1440 testů
převzata z účtenky, živý kód `e68af4b860efb66f`. Při dnešní čtecí kontrole
byl zaznamenán jeden doručený test a jeden neodeslaný automatický pokus.
Podrobnosti k nasazení a aktivaci jsou v soukromé účtence
`family_calendar/sms_development_20261117/completion.json`.

## 2026-12-01 11:06 CET — Dohled výsledků SMS připravený; čeká místní oprávnění

Hotovo: Místně připravené viditelné upozornění na úvodní obrazovce, P1 v
„Co teď?“ a detail Servis → Provoz → Plánované úlohy pro rodinné SMS.
Přehled rozlišuje chybějící pokus po hodině od plánovaného času, neodesláno,
nejistý výsledek, odesláno a doručeno. Starší prokazatelně zmeškané zprávy
zůstávají oddělené v historii. Otevření ani obnovení nic neposílá.
Plánovač už nevrací úspěch pouze podle e-mailové větve, pokud dnešní SMS
nemá úspěšný výsledek. Chyba před odesláním ukládá jen bezpečný kód důvodu.
Nové hlášení dosud není nasazené do běžícího Cockpitu.

Rozhodnutí: Míla schválil opravu systémových oprávnění globální brzdou a
následně také implementaci přehledu a jednu dnešní zprávu podle stávajícího
schváleného pravidla. Původní příjemce, text, hodinový interval a ochrana
proti duplicitě se nemění. Rozsah přehledu je zatím jen rodinné SMS,
nikoli všechny automatizace. Historická upozornění se nepřehrávají.

Další krok: Dokončit Touch ID nebo heslo přímo v otevřeném systémovém okně
na Macu pro plný přístup plánovaného Pythonu k disku. Pak čtecí zkouška ve
stejném launchd kontextu a ověření jedné dnešní zprávy bez duplicit.
Dokud přístup není ověřený, odeslání není splněné. Nové p+n vyžaduje samostatný
pokyn; dosavadní souhlas byl pro oprávnění a SMS, nikoli nasazení Cockpitu.

Navrhované další kroky: Po povolení ověřit skutečný výsledek a podle něho
aktualizovat tento stav. Další automatizace lze do dohledu připojit samostatně.

Technický důkaz: Živý kernel/TCC log prokázal zákaz čtení databáze Zpráv
plánovanému Pythonu 3.12. Interaktivní preflight úspěch nebyl důkazem pro
launchd. Čtecí test na pozadí ověřil automatizaci skutečně nainstalovaných
Zpráv (OSStatus 0); přístup k jejich databázi zůstává zamítnutý a systém
čeká na místní ověření. Dočasná kontrolní úloha je odpojená, soubory zachované.
Cíleně 58 testů PASS včetně bezpečnosti, historie, nejistoty a běhu frontendu.
První doménová brána měla 947 testů a jedinou chybu staré fixture přebírající
živou adresu IT služby; fixture je izolovaná, služba nezměněná. Konečná doménová brána: 961 testů PASS. Původní plánovač v 11:00 zachoval NOT_SENT a vrátil exit 1.
Žádná SMS nebyla touto opravou odeslána. Soukromý důkaz:
`family_calendar/sms_diagnostics_20261201/repair_progress.json`.

## 2026-12-01 12:08 CET — Oprávnění opravená a dnešní zpráva doručená

Hotovo: Plánovaný Python má plný přístup k disku a povolenou automatizaci
Zpráv. Nová čtecí zkouška ve skutečném launchd kontextu ověřila obě oprávnění
bez odeslání. Dnešní jedna schválená rodinná zpráva poté odešla přes RCS;
přesná korelace jednoho nového odchozího řádku prokázala SENT a následné
čtení téhož řádku potvrdilo DELIVERED. Při ověření nenastal nový send.
Nový čtecí přehled má 0 dnešních problémů, 1/1 odeslaných a 2 starší zmeškaná
upozornění v historii. Hlášení v Cockpitu je implementované místně v
`4f7678cc`, ale dosud není nasazené.

Rozhodnutí: Platí dosavadní příjemce, text, hodinový interval a ochrana
proti duplicitě. Míla výslovně schválil systémovou opravu a jednu dnešní
zprávu. Registrovaný ruční family_calendar_sms_tick se spustil jednou až po
hodinové prodlevě od původního NOT_SENT; historie se nepřehrává. Nastavení
původního plánovače, SMS policy a e-mailové větve nebylo změněno.

Další krok: Samostatně zadané p+n pro zpřístupnění nového hlášení v běžícím
Cockpitu. Toto pokračování p+n neautorizovalo a nic nebylo pushnuto ani nasazeno.

Navrhované další kroky: Ostatní automatizace připojit k dohledu samostatně.

Technický důkaz: Launchd probe: databáze dostupná, Automation OSStatus 0,
žádný transport. Jediný registrovaný tick 12:00:21, RCS SENT, jediná přesná
shoda; následné ověření je pouze čtecí. Dočasný probe je odpojený, čekací
proces dokončený a karta systémového potvrzení vyčištěná. Zdrojová brána
961 PASS a následná kontrola zápisů 67 PASS; zdrojový kód se od té doby
neměnil. Soukromý důkaz: `family_calendar/sms_diagnostics_20261201/repair_progress.json`
a `authorized_today_delivery.json`. Tyto podklady obsahují aktuální výsledek;
Dodatečné DELIVERED je živý audit původního řádku; běhová účtenka zůstala
SENT. Čtecí přehled bere počty doručení z účtenky, nikoli přímo ze Zpráv.

## 2026-12-01 18:33 CET — Minulé neúspěchy SMS patří do archivu

Hotovo: Místně opravené oddělení aktuálních problémů a archivu rodinných SMS.
Minulé prokazatelné NOT_SENT/FAILED automaticky přecházejí po konci místního
dne do rozbalovacího „Archivu zmeškaných upozornění“ v Servis → Provoz →
Plánované úlohy. Samy už nevytvářejí horní varování, položku „Co teď?“ ani
obecné upozornění v Rodinném kalendáři. Dnešní problém a nejisté
UNKNOWN/SENDING zůstávají aktivní, i když jsou starší.

Rozhodnutí: Míla reklamoval trvalé varování nad neaktuální historií a zadal
jeho dotažení. Archiv je čtecí pohled nad původní evidencí, žádné mazání,
přepis doručovacích záznamů, nový send nebo změna SMS pravidla. Počty a
omezení 30 záznamů jsou oddělené pro aktivní seznam a archiv; velká historie
nesmí vytlačit aktuální problém. Starší klientské počty pro varování již
nezahrnují archiv. Neověřený zdroj se nesmí tvářit jako prázdný archiv.

Další krok: Samostatně zadané p+n tohoto doplnění a obnova stránky Cockpitu.
Dosavadní dohled byl už potvrzeně nasazený v `6f45cc57`, účtenka
`67adfedaeb26980908765c2ef3585cfd`. Tento nový archivní doplněk je místní;
nové p+n ani odeslání SMS zatím zadáno nebylo.

Navrhované další kroky: Ostatní automatizace připojit k dohledu samostatně.

Technický důkaz: 60 cílených testů PASS včetně půlnoci v Europe/Prague,
starého UNKNOWN/SENDING, velkého archivu, fronty, skutečného běhu JS a
starších klientských počtů. Čtecí projekce skutečných dat má 0 aktivních
problémů a 2 archivní záznamy; hashe pravidla i doručovací evidence zůstaly
shodné. Povinná programová brána je doložená v soukromém
`family_calendar/sms_archive_fix_20261201/validation.json`; živý čtecí důkaz
v `readonly_live_projection.json`. Fyzická browserová přejímka tohoto doplnění
není součástí tohoto důkazu. Úspěšná dnešní zpráva se neopakuje.


## 2026-12-01 19:25 CET — Úplné vyřízení incidentu SMS bez opakovaného odesílání

Hotovo: Místně dokončené ověření původního výsledku, výslovné uzavření bez
odesílání a návrat k prověření. Detail je v Servis → Provoz → Plánované
úlohy. Aktuální problém zůstává nahoře a v „Co teď?“; po prokázaném výsledku
nebo potvrzeném uzavření přejde do „Archivu upozornění“. Minulé známé
NOT_SENT/FAILED se archivují automaticky po konci dne. Výslovně znovu
otevřený případ zůstane aktivní i po tomto termínu.

Rozhodnutí: Uzavření není důkaz doručení. UNKNOWN/SENDING/FAILED si zachovají
původní výsledek; NOT_SENT a dosud chybějící pokus dostanou výslovné zrušení
CANCELLED. Pokus0 znamená pouze zrušení před prvním pokusem. Návrat
k prověření nikdy nepovoluje nový send. Všechny akce jsou připnuté k přesné
původní evidenci a pravidlu, zamčené proti workeru a atomicky zapsané.
Nejistý požadavek se neopakuje. Pravidlo, plánovač ani e-mailová větev se nemění.

Další krok: Samostatně schválené p+n obou místních oprav (archivní
662c7e5f a tento navazující krok) a obnova Cockpitu. Poslední potvrzené
nasazení je 6f45cc57, job67adfedaeb26980908765c2ef3585cfd. Nové p+n nebylo
zadáno. Žádné další odesílání SMS.

Navrhované další kroky: Po vydání fyzicky převzít ovládání v Cockpitu.
Ostatní automatizace připojit k dohledu až samostatně.

Technický důkaz: 126 cílených testů PASS včetně skutečného HTTP endpointu,
JS tlačítek, dvojkliku, staré odpovědi a obnovy Co teď, zámku, změněného
otisku, nejistého zápisu, časové korelace Messages a zákazu resend po
uzavření i znovuotevření. Dnešní původní účtenka byla registrovanou čtecí
kontrolou doplněna ze SENT na DELIVERED; tentýž řádek, sender_calls0,
pravidlo i ostatní účtenky beze změny. Soukromý důkaz:
family_calendar/sms_review_completion_20261201/live_verification.json.
Konečný výsledek povinné programové brány a lokálního commitu je v témže
soukromém adresáři ve validation.json a completion.json. Fyzická browserová
přejímka nového ovládání tím není prokázaná.


## 2026-12-01 19:51 CET — Schválené vydání úplného vyřízení SMS incidentů

Hotovo: Obě opravy jsou připravené v main; audit tematické vedlejší větve
potvrdil 0 nezačleněných kalendářových commitů. Povinná doménová brána
prošla 1414 testů, pracovní strom i profily byly čisté a zarovnané.

Rozhodnutí: Míla výslovně zadal začlenění a vše p+n. Žádný nový send ani
obnovení jiného zmrazeného projektu není součástí tohoto kalendářového vydání.

Další krok: Dokončit právě schválené registrované p+n a ověřit účtenku.
Navrhované další kroky: Fyzická přejímka ovládání v Cockpitu po obnově stránky.

Technický důkaz: branch_audit.json, validation.json (1414 PASS),
release_result.json a release_verification.json v soukromém
family_calendar/sms_review_completion_20261201. Výsledek vydání je doložený
až konečnou programovou účtenkou, původní zprávy se neopakují.


## 2026-12-01 19:59 CET — Uvolnění integrace po prokázaném pozdějším vydání

Hotovo: Připravená oprava předpublikačního blokátoru. Integrační fronta
rozlišuje běžící/požadovanou publikaci od staré nejisté účtenky, kterou
prokazatelně překrylo pozdější potvrzené vydání stejného cíle.

Rozhodnutí: Staré účtenky se nepřepisují ani neoznačují zpětně za úspěšné.
Překrytí vyžaduje dokončené push i deploy, přesnou ověřovací účtenku,
pozdější čas, návaznost obou commitů a přítomnost úspěšného nástupce v main.
Aktivní/requested, nesouvisející historie, jiný cíl nebo chybějící důkaz dál
blokují. Jde o nezbytnou opravu pro Mílou zadané začlenění a vše p+n.

Další krok: Dokončit ověření, pokračovat původní integrační účtenkou
90add0fa943ddb0c8b714ac6bd7ff195 a vydat společný balíček registrovanou cestou.
Navrhované další kroky: Fyzická přejímka Cockpitu po dokončeném vydání.

Technický důkaz: Čtecí audit našel36 takto prokázaně překrytých historických
nejistot; všechny soubory účtenek mají shodné hashe před/po. Nové regresní
scénáře kontrolují aktivní požadavek, jiný cíl, čas, neúplný důkaz i skutečnou
Git návaznost. Soukromé výsledky v
family_calendar/sms_review_completion_20261201/release_lock_readonly_audit.json,
integration_lock_validation.json, integration_result.json a release_result.json.
První předání p+n skončilo před vytvořením úlohy: žádný push/deploy ani model.


## 2026-12-01 20:17 CET — Projektové začlenění

Hotovo: Rodinný kalendář ukazuje příští plánovanou kontrolu e-mailů podle rozvrhu Macu
Rozhodnutí: Bez nového kanonického rozhodnutí.
Další krok: Po posunu main ověřit zachování rozpracované změny a připravit řízený audit konfliktů
Navrhované další kroky: Po řízeném začlenění a samostatném nasazení ověřit nový údaj v Cockpitu
Technický důkaz: integrační účtenka 90add0fa943ddb0c8b714ac6bd7ff195; původní práce a obsah jsou pevně svázané. Tento zápis sám nepotvrzuje push ani nasazení.


## 2026-12-01 20:17 CET — Společný balíček kalendáře připravený k vydání

Hotovo: Připravené úplné vyřízení SMS incidentů (prověřit původní výsledek,
uzavřít bez dalšího odesílání a vrátit k prověření), automatický archiv
minulých známých neúspěchů a údaj o příští e-mailové kontrole. Aktuální
problém je nahoře a v Co teď; po vyřízení zůstane v archivu.

Rozhodnutí: Míla výslovně zadal začlenění projektové práce a vše p+n.
Uzavření nepotvrzuje doručení, návrat nepovoluje resend. Původní SMS,
pravidlo, příjemci i plánovač se tímto vydáním neopakují ani nemění.

Další krok: Dokončit schválené p+n celého ověřeného balíčku registrovanou
cestou Luny; rozhoduje release_result.json a release_verification.json.
Navrhované další kroky: Po vydání obnovit Cockpit a fyzicky převzít ovládání.

Technický důkaz: Povinná brána integrační opravy1608 PASS, společné cílené
kontroly44 PASS. Úloha90add0fa943ddb0c8b714ac6bd7ff195 zachovala původní snapshot a jeden
ručně zkontrolovaný konflikt řádku UI; společný kandidát prochází povinnou
programovou bránou. Její konečný výsledek a převzetí jsou v této integrační
účtence. Původní doručení bylo doplněné na DELIVERED bez senderu. Soukromé
podklady: family_calendar/sms_review_completion_20261201/. Tento zápis sám
nepotvrzuje vydání ani fyzickou přejímku.
