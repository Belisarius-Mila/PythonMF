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


# TVBCP: Rodinný kalendář

Pracovni proud: `project-family-calendar`
Typ: `Project`
Rezim: `active`

## Cil a hranice

Tento git-safe TVBCP zachycuje pouze potvrzena rozhodnuti, dulezite milniky,
testy, rizika a dalsi kroky pracovniho proudu. Neni kopii chatu a nesmi
obsahovat hesla, tokeny, API klice ani soukromy obsah.

## Chronologicke zaznamy

Prvni zaznam prida potvrzeny checkpoint nize.

### 2026-07-22 08:48 CEST – Čistý builder náhledu D-2/D-1 a cílené testy jsou hotové

Pracovní proud: `project-family-calendar`.

Milník: Čistý builder náhledu D-2/D-1 a cílené testy jsou hotové

Důkaz: plná Cockpit brána: 980 testů, 208.3 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Potvrdit checkpoint tohoto kroku v Cockpitu

### 2026-07-22 11:03 CEST – Dokumentační uzavření builderu a doplnění CI triggeru

Implementační checkpoint je dokončen: commit `531ed75` je na `main` a
`origin/main`. Dřívější další krok „Potvrdit checkpoint“ tímto novějším
záznamem pozbývá platnosti.

Kanonická projektová paměť, aktivní registr a handoff nyní popisují hotový
čistý builder. GitHub Cockpit Quality Gate nově sleduje
`app/family_calendar.py` a `tests/test_family_calendar*.py` při pull requestu
i pushi. Změna nezasahuje aplikaci, soukromá data, odesílání ani persistence
doručení.

Ověření: 28 cílených testů prošlo. Plná lokální Cockpit Quality Gate prošla
s 980 testy za 208.0 s a zahrnula čistý `git diff --check`.

Další krok: navrhnout samostatné read-only zobrazení náhledu v Cockpitu,
stále bez odesílání a bez persistence doručení.

### 2026-07-22 12:01 CEST – Cockpit bezpečně zobrazuje náhledy D-2/D-1 bez odesílání a persistence

Pracovní proud: `project-family-calendar`.

Milník: Cockpit bezpečně zobrazuje náhledy D-2/D-1 bez odesílání a persistence

Důkaz: plná Cockpit brána: 983 testů, 304.3 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Potvrdit checkpoint a potom ručně ověřit náhled na Macu nebo iPhonu

### 2026-07-22 13:20 CEST – Ruční potvrzení read-only náhledu a srovnání stavu

Implementační checkpoint je dokončen: commit `021adf5` je na `main` a
`origin/main`. Dřívější další krok „Potvrdit checkpoint a potom ručně ověřit
náhled“ tímto novějším záznamem pozbývá platnosti.

Míla ručně potvrdil, že sekce `Náhled upozornění` v Cockpitu funguje.
Ověření dále zahrnuje 22 kalendářových testů, plnou Cockpit bránu s 983 testy,
úspěšnou vzdálenou GitHub Gate a živý smoke test 5/5. Náhled nic neodesílá ani
nepersistuje a automatické odesílání zůstává vypnuté.

Projektová paměť, aktivní registr, aktuální souhrn handoffu a TVBCP nyní
odpovídají skutečně dokončenému stavu.

Další krok: zahájit samostatnou read-only fázi návrhu jednoho ručně
potvrzovaného testovacího e-mailu; zatím nic neodesílat ani nezapínat
automatiku.

### 2026-07-22 14:19 CEST – Cílový model čtyř pevných příjemců a automatického odesílání

Míla rozhodl, že cílový provoz bude používat čtyři pevné e-mailové adresy
uložené pouze v soukromé konfiguraci Samanthy mimo Git, projektovou paměť a
testy. Všem čtyřem příjemcům se odešle jeden společný e-mail a příjemci o sobě
mohou vědět. Po bezpečném zprovoznění má běžné odesílání probíhat automaticky
bez ruční kontroly jednotlivých zpráv.

D-2 je standardní automatický termín. D-1 je náhradní termín pouze po jistém
neodeslání D-2. Potvrzeně odeslané D-2 se neopakuje; stav `delivery_unknown`
zůstává fail-closed bez automatického opakování a vyžaduje diagnostické
vyřešení. Protože společný e-mail může být poskytovatelem přijat jen pro část
příjemců, budoucí soukromý stav musí rozlišit výsledek každé ze čtyř adres.
Git-safe audit smí obsahovat jen redigovanou technickou identitu a stav, nikdy
adresy ani obsah zprávy.

Důkaz rozhodnutí: přímé Mílovo upřesnění cíle v pracovním proudu. Nejde o důkaz
implementace nebo odeslání; automatika i persistence doručení jsou nadále
vypnuté.

Další krok: read-only návrh soukromé konfigurace čtyř adres, automatického
odesílacího adaptéru, per-recipient stavu, idempotence a plánovače.

### 2026-07-22 14:24 CEST – Handoff a TVBCP nyní zachycují čtyři pevné příjemce a cílové automatické odesílání

Pracovní proud: `project-family-calendar`.

Milník: Handoff a TVBCP nyní zachycují čtyři pevné příjemce a cílové automatické odesílání

Důkaz: plná Cockpit brána: 986 testů, 257.7 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Navrhnout read-only kontrakt soukromé konfigurace, odesílacího adaptéru a stavu doručení

### 2026-07-22 15:59 CEST – Přidán čistý stavový automat D-2/D-1 s per-recipient výsledky a cílenými testy

Pracovní proud: `project-family-calendar`.

Milník: Přidán čistý stavový automat D-2/D-1 s per-recipient výsledky a cílenými testy

Důkaz: plná Cockpit brána: 986 testů, 256.0 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Doplnit soukromou konfiguraci čtyř příjemců a atomickou persistenci stavu bez zapnutí SMTP

### 2026-07-22 16:39 CEST – Přidáno privátní atomické úložiště delivery stavů, recovery a cílené bezpečnostní testy

Pracovní proud: `project-family-calendar`.

Milník: Přidáno privátní atomické úložiště delivery stavů, recovery a cílené bezpečnostní testy

Důkaz: plná Cockpit brána: 1007 testů, 213.9 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Doplnit loader soukromé konfigurace přesně čtyř příjemců v režimu disabled bez zapnutí SMTP

### 2026-07-22 17:15 CEST – Přidán jedno-workerový koordinátor s recovery, fail-closed transportem a testy skutečného souběhu i pádu procesu

Pracovní proud: `project-family-calendar`.

Milník: Přidán jedno-workerový koordinátor s recovery, fail-closed transportem a testy skutečného souběhu i pádu procesu

Důkaz: plná Cockpit brána: 1014 testů, 213.5 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Doplnit loader soukromé konfigurace čtyř příjemců v režimu disabled a předávat ji výhradně koordinátoru

### 2026-07-22 18:06 CEST – Přidán fail-closed read-only loader přesně čtyř příjemců v režimu disabled s ochranou soukromí a cílenými testy

Pracovní proud: `project-family-calendar`.

Milník: Přidán fail-closed read-only loader přesně čtyř příjemců v režimu disabled s ochranou soukromí a cílenými testy

Důkaz: plná Cockpit brána: 1025 testů, 262.6 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Propojit loader s bezpečným runnerem, který v režimu disabled nevolá koordinátor ani transport a vrací pouze redigovaný no-op stav

### 2026-07-22 18:21 CEST – Bod 3a přidal redigovaný fail-closed runner bez volání koordinátoru nebo transportu

Pracovní proud: `project-family-calendar`.

Milník: Bod 3a přidal redigovaný fail-closed runner bez volání koordinátoru nebo transportu

Důkaz: plná Cockpit brána: 1029 testů, 260.9 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Navrhnout bod 3b s bezpečným dry-run režimem bez SMTP

### 2026-07-22 18:57 CEST – Runner podporuje redigovaný dry-run D-2 a D-1 bez runtime I/O nebo transportu

Pracovní proud: `project-family-calendar`.

Milník: Runner podporuje redigovaný dry-run D-2 a D-1 bez runtime I/O nebo transportu

Důkaz: plná Cockpit brána: 1032 testů, 259.9 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Doplnit čistý builder jednoho společného e-mailového obalu pro čtyři příjemce bez SMTP

### 2026-07-22 19:28 CEST – Přidán čistý redigovaný builder jednoho upozornění pro čtyři příjemce

Pracovní proud: `project-family-calendar`.

Milník: Přidán čistý redigovaný builder jednoho upozornění pro čtyři příjemce

Důkaz: plná Cockpit brána: 1037 testů, 259.9 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Implementovat SMTP adaptér s injektovaným falešným klientem bez skutečného odesílání

### 2026-07-22 20:08 CEST – Přidán redigovaný SMTP adaptér s falešným klientem a čtyřmi výsledky přijetí

Pracovní proud: `project-family-calendar`.

Milník: Přidán redigovaný SMTP adaptér s falešným klientem a čtyřmi výsledky přijetí

Důkaz: plná Cockpit brána: 1043 testů, 259.2 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Propojit adaptér s koordinátorem v end-to-end testu stále pouze s falešným SMTP klientem

### 2026-07-22 20:23 CEST – Doplněn redigovaný end-to-end tok s falešným SMTP klientem, persistencí a idempotencí

Pracovní proud: `project-family-calendar`.

Milník: Doplněn redigovaný end-to-end tok s falešným SMTP klientem, persistencí a idempotencí

Důkaz: plná Cockpit brána: 1047 testů, 260.0 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Rozšířit privátní konfiguraci o odesílatele a bezpečnou referenci na přihlašovací tajemství bez skutečného SMTP

### 2026-07-22 20:39 CEST – Schéma 2 bezpečně přidává redigovanou adresu odesílatele bez hesla nebo SMTP

Pracovní proud: `project-family-calendar`.

Milník: Schéma 2 bezpečně přidává redigovanou adresu odesílatele bez hesla nebo SMTP

Důkaz: plná Cockpit brána: 1050 testů, 256.4 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Připravit explicitní bezpečnou aktualizaci soukromé konfigurace na schéma 2 a ověřit ji bez SMTP

### 2026-07-22 20:54 CEST – Přidán redigovaný dvoukrokový přechod schématu 1 na 2 s atomickým zápisem a soukromou zálohou

Pracovní proud: `project-family-calendar`.

Milník: Přidán redigovaný dvoukrokový přechod schématu 1 na 2 s atomickým zápisem a soukromou zálohou

Důkaz: plná Cockpit brána: 1056 testů, 256.6 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Vytvořit redigovaný plán nad skutečnou privátní konfigurací s lokálně získaným odesílatelem a teprve po kontrole potvrdit apply

### 2026-07-22 21:11 CEST – Dokončen bod 4d: lokální preview/apply runner, redigované CLI a cílené bezpečnostní testy

Pracovní proud: `project-family-calendar`.

Milník: Dokončen bod 4d: lokální preview/apply runner, redigované CLI a cílené bezpečnostní testy

Důkaz: plná Cockpit brána: 1063 testů, 255.8 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Spustit pouze redigovaný preview v prostředí vlastnícím privátní konfiguraci

### 2026-07-22 22:10 CEST – Přidán create-only inicializátor schématu 2 se skrytým zadáním čtyř adres, přesným potvrzením a bezpečnostními testy

Pracovní proud: `project-family-calendar`.

Milník: Přidán create-only inicializátor schématu 2 se skrytým zadáním čtyř adres, přesným potvrzením a bezpečnostními testy

Důkaz: plná Cockpit brána: 1074 testů, 217.7 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Spustit inicializátor v prostředí vlastnícím privátní data a ponechat novou konfiguraci v režimu disabled

### 2026-07-23 06:32 CEST – Doplněn atomický přechod konfigurace Rodinného kalendáře z disabled do dry_run

Pracovní proud: `project-family-calendar`.

Milník: Doplněn atomický přechod konfigurace Rodinného kalendáře z disabled do dry_run

Důkaz: plná Cockpit brána: 1083 testů, 308.3 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: V hlavním prostředí spustit pouze read-only preview skriptu family_calendar_delivery_config_enable_dry_run.py bez --apply.

### 2026-07-23 07:11 CEST – Přidán read-only orchestrátor dnešních D-2/D-1 kandidátů s redigovaným CLI a aktivními pojistkami proti runtime I/O

Pracovní proud: `project-family-calendar`.

Milník: Přidán read-only orchestrátor dnešních D-2/D-1 kandidátů s redigovaným CLI a aktivními pojistkami proti runtime I/O

Důkaz: plná Cockpit brána: 1091 testů, 226.1 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Spustit redigovaný provozní dry-run v prostředí vlastnícím privátní kalendář a konfiguraci

### 2026-07-23 07:50 CEST – Přidán iCloud STARTTLS klient s povinně injektovanou SMTP relací, redigovanými výsledky a testy bez sítě

Pracovní proud: `project-family-calendar`.

Milník: Přidán iCloud STARTTLS klient s povinně injektovanou SMTP relací, redigovanými výsledky a testy bez sítě

Důkaz: plná Cockpit brána: 1097 testů, 232.9 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Připravit samostatný přesně potvrzovaný testovací runner s lokálním iCloud tajemstvím

### 2026-07-23 08:06 CEST – Přidán bezpečný jednorázový SMTP runner s redigovaným preview, přesným potvrzením a testy bez sítě

Pracovní proud: `project-family-calendar`.

Milník: Přidán bezpečný jednorázový SMTP runner s redigovaným preview, přesným potvrzením a testy bez sítě

Důkaz: plná Cockpit brána: 1105 testů, 218.5 s, výsledek OK. Checkpoint backend připravuje jeden commit na lokální
profilové `main`; zdrojový `main` přebírá tentýž objekt pouze fast-forwardem.

Další krok: Spustit pouze redigovaný preview runneru v prostředí s privátní konfigurací a teprve samostatně potvrdit jeden skutečný testovací e-mail

### 2026-07-23 17:07 CEST – Obnoven aktuální stav SMTP diagnostiky a nasazeného DATA/QUIT hotfixu

Pracovní proud: `project-family-calendar`.

Po ranním checkpointu proběhly dva ručně spuštěné živé testovací pokusy.
Oba v tehdejší implementaci skončily jako `delivery_unknown`. Pozorované
doručení bylo nulové, ale absence pozorovaného e-mailu není důkazem jistého
neodeslání; staré pokusy se proto nesmějí automaticky opakovat ani zpětně
překlasifikovat.

Následná no-send diagnostika oddělila autentizaci, TLS a SMTP envelope.
Po obnovení platného app-specific hesla prošla autentizace a envelope
preflight potvrdil přijetí odesílatele i všech čtyř příjemců. Transakce byla
ukončena přes `RSET`; `DATA` ani odeslání nebyly volány.

Read-only audit odhalil, že původní klient mohl ztratit už potvrzený výsledek
`DATA`, pokud následné ukončení relace přes `QUIT` vyhodilo výjimku. Commit
`d38a37f` tento problém opravil: potvrzené `DATA` zůstane `sent` nebo
`partial`, stav ukončení relace se hlásí samostatně a `delivery_unknown`
zůstává pouze tam, kde potvrzení `DATA` skutečně chybí.

Důkaz: 158 kalendářových testů a plná Cockpit Quality Gate s 1134 testy
prošly. Commit `d38a37f` je na `main` a `origin/main`, nasazení má stav
`deployed`, Cockpit byl řízeně restartován, vzdálená Quality Gate i smoke test
5/5 prošly. Během implementace, testů a nasazení se nespustila žádná SMTP
diagnostika ani e-mail.

Rozhodnutí: automatické D-2/D-1 odesílání zůstává vypnuté. Dva staré
`delivery_unknown` výsledky zůstávají historicky nejisté a hotfix je nemůže
zpětně vyřešit.

Další krok: spustit právě jeden nový, ručně a přesně potvrzený testovací
e-mail čtyřem pevně nakonfigurovaným příjemcům přes nasazený hotfix.
App-specific heslo zadat pouze skrytě mimo chat. Při `partial`, `refused`,
`delivery_unknown` nebo chybě nic automaticky neopakovat.

### 2026-07-23 17:25 CEST – Nový test po hotfixu byl přijat i doručen 4/4

Pracovní proud: `project-family-calendar`.

Po redigovaném preview byl spuštěn právě jeden nový ručně a přesně potvrzený
testovací e-mail. App-specific heslo bylo zadáno skrytě mimo chat.

Redigovaný SMTP důkaz: `status=sent`, `recipient_count=4`,
`accepted_count=4`, `refused_count=0`, `unknown_count=0`,
`transport_called=true` a `session_close_ok=true`. Míla následně ručně
potvrdil skutečné doručení `RECEIVED_COUNT=4`.

Milník: jednorázová testovací brána je úspěšně uzavřená. Nasazený hotfix
správně rozlišil potvrzené přijetí a korektní ukončení relace. V tomto
checkpointu nejsou adresy, heslo ani obsah zprávy.

Rozhodnutí: úspěšný test sám nezapíná automatické D-2/D-1 odesílání.
Automatika zůstává vypnutá a vyžaduje samostatnou provozní revizi a nové
Mílovo rozhodnutí.

Další krok: read-only ověřit plánovač, přechod ze současného neostrého režimu,
persistenci per-recipient výsledků, idempotenci a recovery. Během této revize
nic nezapínat ani neodesílat.

### 2026-07-23 19:52 CEST – Přidán pouze dry-run plánovací vstup

Pracovní proud: `project-family-calendar`.

Milník: vznikl dedikovaný vstup `family_calendar_delivery_run.py`, který je
určený pro budoucí plánovač, ale v současné fázi pouze volá existující
provozní dry-run. Nemá odesílací přepínač ani vlastní SMTP, koordinační nebo
persistenční cestu.

Důkaz: 167 kalendářových testů a plná Cockpit Quality Gate s 1143 testy
prošly. Redigovaná zkouška nad privátní konfigurací v režimu `dry_run`
nevolala koordinátor ani transport a nevytvořila stavový nebo worker soubor.
Readiness nyní místo `planner_runner_missing` správně hlásí
`planner_not_installed`; stavové úložiště ani recovery nemají blokující stav.

Rozhodnutí: automatika zůstává vypnutá. Tento milník pouze uzavírá chybějící
spustitelný vstup a neopravňuje k instalaci plánovače, práci s Keychain,
přechodu režimu ani odesílání.

Další krok: vytvořit read-only náhled budoucí LaunchAgent konfigurace s
redigovanými metadaty. Náhled nesmí nic zapisovat, instalovat, načítat ani
odesílat.

### 2026-07-23 20:03 CEST – Vytvořen read-only náhled LaunchAgent konfigurace

Pracovní proud: `project-family-calendar`.

Milník: samostatný builder a CLI sestavují pouze JSON náhled budoucí plist.
Validují absolutní cestu k Pythonu a dry-run runneru, denní čas a bezpečné
režimy. Kandidát používá `RunAtLoad=false` a `ProcessType=Background`.

Důkaz: 171 kalendářových testů a plná Cockpit Quality Gate s 1147 testy
prošly. Živý náhled pro 08:00 nevytvořil plist, nevolal `launchctl`, nečetl
Keychain, nevolal transport a neprovedl zápis. CLI nemá `--apply`, výstupní
cestu ani instalační operaci.

Rozhodnutí: tento checkpoint pouze umožňuje kontrolu přesného kandidáta.
Plánovač není nainstalovaný ani načtený, automatický režim zůstává nedostupný
a odesílání vypnuté.

Další krok: samostatně navrhnout dvoukrokovou instalační bránu pro vytvoření
plist pouze v režimu `dry_run`: náhled a až potom zvláštní potvrzení zápisu.
Ani tato příští fáze ještě nemá volat `launchctl`, Keychain nebo transport.

### 2026-07-23 20:52 CEST – Přidána potvrzovaná create-only instalace plist

Pracovní proud: `project-family-calendar`.

Milník: instalační workflow má dvě oddělené fáze. Preview je read-only a vrací
přesný plist, cílovou cestu, režim `0600`, fingerprint a vyžadovanou
potvrzovací větu. Apply přijme pouze plán se shodným fingerprintem, znovu
ověří režim `dry_run`, Python, runner a volný kanonický cíl a teprve potom
provede atomický create-only zápis.

Důkaz: 34 cílených bezpečnostních testů, 177 kalendářových testů a plná
Cockpit Quality Gate s 1153 testy prošly. Testy potvrdily nulový zápis při
chybné potvrzovací větě nebo fingerprintu, odmítnutí změněného runneru,
existujícího souboru i symlinku a přesný atomický zápis s právy `0600` pouze
v dočasném prostoru. Živý běh byl jen preview; systémový plist nevznikl.

Rozhodnutí: implementace neznamená souhlas se skutečnou instalací. Brána
nevolá `launchctl`, nečte Keychain a nemůže odeslat e-mail. Automatický režim
zůstává nedostupný.

Další krok: po checkpointu spustit z `main` jen nový instalační preview.
Create-only zápis provést až po samostatném Mílově rozhodnutí s přesnou
potvrzovací větou a fingerprintem. Ani po zápisu zatím plist nenačítat.

### 2026-07-23 22:36 CEST – Keychain reference je vytvořená bezpečnou dvoukrokovou branou

Pracovní proud: `project-family-calendar`.

Milník: vznikl samostatný Keychain setup, jehož první fáze pouze redigovaně
ukazuje identitu budoucí položky. Zápis vyžaduje přesnou potvrzovací větu,
odmítá existující položku a app-specific heslo přijímá pouze skrytým promptem
macOS `security`, bez hodnoty hesla v argumentech procesu.

Důkaz: 185 kalendářových testů a plná Cockpit Quality Gate s 1167 testy
prošly. Samostatně potvrzené živé zadání vytvořilo reference; následný
read-only readiness audit její existenci ověřil bez čtení hodnoty hesla,
zápisu nebo transportu.

Rozhodnutí: vytvořená reference sama nezapíná automatiku. Plist zůstává
nenačtený, konfigurace je `dry_run` a automatický režim je nedostupný.
Zbývají přesně tyto dva blokátory: `planner_not_loaded` a
`automatic_mode_unavailable`.

Další krok: z `main` připravit pouze read-only náhled přesné operace pro
budoucí načtení LaunchAgentu a bezpečný rollback postup. Zatím nevolat
`launchctl`, neměnit automatický režim a nic neodesílat.

### 2026-07-23 22:57 CEST – Přidán read-only náhled načtení a rollbacku LaunchAgentu

Pracovní proud: `project-family-calendar`.

Milník: nový náhled vrací přesné datové příkazy pro budoucí `bootstrap`,
ověření služby přes `print`, rollback přes `bootout` a ověření odpojení.
CLI nemá `--apply` a implementace nemá callback ani jinou cestu, která by
`launchctl` příkazy spustila.

Bezpečnostní kontrakt: náhled fail-closed ověřuje stále platný `dry_run`,
kanonický vlastněný plist s právy `0600`, `RunAtLoad=false`, proces typu
`Background`, bezpečný systémový `launchctl` a fingerprint svázaný s plist,
konfigurací a uživatelskou GUI doménou. Aktuální load stav záměrně neprobuje;
budoucí load brána jej musí znovu ověřit těsně před zápisem do runtime.

Důkaz: 189 kalendářových testů a plná Cockpit Quality Gate s 1171 testy
prošly. Živý read-only náhled neměl issues, nic nezapsal, nenačetl ani
neodeslal. Následný readiness audit stále hlásil `planner_not_loaded`.

Rozhodnutí: náhled ani jeho fingerprint nejsou souhlasem s načtením.
Automatický režim zůstává nedostupný a konfigurace `dry_run`.

Další krok: po začlenění zopakovat náhled z `main`. Teprve samostatně
navrhnout potvrzovanou load bránu s revalidací fingerprintu, aktuálního stavu
a rollbacku; zatím `launchctl` nevolat a nic neodesílat.

### 2026-07-24 07:32 CEST – Přidána potvrzovaná load brána s ověřovaným rollbackem

Pracovní proud: `project-family-calendar`.

Milník: samostatná load brána navazuje na read-only preview a před jakoukoli
runtime mutací vyžaduje přesnou globální bezpečnostní větu, lokální potvrzení
`LOAD_FAMILY_CALENDAR_DRY_RUN_PLANNER` a shodný fingerprint. Potom znovu
ověří nezměněný `dry_run` kontrakt, plist i skutečně nenačtenou službu.

Provozní kontrakt: stav služby se neodvozuje z libovolné chyby. Nenačtená
služba má přesný očekávaný návratový kód. Po `bootstrap` se stav znovu probuje
a výsledek se označí jako `loaded`, `unloaded` nebo `unknown`. Neznámý stav
spustí připravený `bootout` rollback a další probe. Jakákoli runtime mutace
zakazuje automatický retry, i když se následně podaří potvrdit odpojení.

Důkaz: 18 cílených bezpečnostních testů, 198 kalendářových testů a plná
Cockpit Quality Gate s 1180 testy prošly. Testy simulovaly úspěch, změněné
vstupy, nečekané návratové kódy, selhání bootstrapu, potvrzený rollback i
nevyřešený stav. Živě proběhl jen read-only `launchctl print`; fingerprint
zůstal shodný a readiness dál hlásil `planner_not_loaded`.

Rozhodnutí: implementace ani testy nejsou souhlasem se skutečným načtením.
Nebyl volán `bootstrap` ani `bootout`, automatický režim zůstává nedostupný
a žádný e-mail nebyl odeslán.

Další krok: po začlenění a pushi zopakovat z `main` pouze read-only load
preview. Skutečné načtení provést až po nové přesné globální i lokální
potvrzovací větě a se shodným fingerprintem; konfiguraci ponechat `dry_run`.

### 2026-07-24 08:12 CEST – První naplánovaný dry-run prošel bez transportu

Pracovní proud: `project-family-calendar`.

Provozní milník: po přesné globální i lokální potvrzovací větě a ověření
shodného fingerprintu byl dry-run LaunchAgent načten. `bootstrap` skončil
nulovým návratovým kódem, následný probe potvrdil `loaded` a rollback nebyl
potřeba. Protože plist zachoval `RunAtLoad=false`, samotné načtení úlohu
nespustilo.

Důkaz prvního plánu: úloha byla naplánována na 2026-07-24 v 08:00. Read-only
audit v 08:10 CEST zaznamenal `runs=1`, poslední návratový kód `0` a stav
`not running`. Readiness zůstal `planner_ready`; jedinou zbývající překážkou
automatiky je nedostupný automatický režim.

Bezpečnostní výsledek: konfigurace zůstala `dry_run`,
`automation_active=false`, stavový ani worker soubor nevznikl a nebyl
evidován žádný záznam ve stavu `sending`, `partial` nebo `delivery_unknown`.
Heslo nebylo čteno, transport nebyl volán a žádný e-mail nebyl odeslán.

Rozhodnutí: dry-run plánovač je provozně ověřený. Tento důkaz není souhlasem
s přechodem do automatického režimu.

Další krok: připravit pouze read-only návrh přechodu z `dry_run` do
automatického režimu včetně potvrzovacího, rollback a recovery kontraktu.
Režim zatím neměnit a nic neodesílat.

### 2026-07-24 08:34 CEST – Read-only návrh aktivace je ověřený

Pracovní proud: `project-family-calendar`.

Milník: nový náhled přesně popisuje jedinou budoucí změnu konfigurace
`dry_run` na `enabled`. Současně zachycuje podmínky D-2/D-1, čtyři kanonické
příjemce, identitu operace podle události a offsetu, jednoho workera a trvalý
stav `sending` před případným transportem.

Aktivační kontrakt: po revalidaci fingerprintu a provozních předpokladů se má
plánovač nejprve odpojit a jeho stav ověřit. Teprve potom smí následovat
atomická změna konfigurace s právy `0600`, ověření režimu, nové načtení a
závěrečný readiness audit.

Rollback a recovery: před obnovou `dry_run` se musí plánovač vždy znovu
odpojit a ověřit. Pokud není možné bezpečný stav potvrdit, plánovač zůstane
odpojený, konfigurace vyžaduje ruční audit a automatický retry je zakázaný.
`sending` a `delivery_unknown` blokují aktivaci; `partial` vyžaduje ruční
revizi před případným retry.

Důkaz: 203 kalendářových testů a plná Cockpit Quality Gate s 1185 testy
prošly. Živý read-only náhled neměl issues, provozní předpoklady byly
připravené a jediný implementační blokátor byl
`automatic_mode_unavailable`. Náhled nezapsal data, nezměnil runtime, nečetl
heslo a nevolal transport.

Rozhodnutí: návrh není souhlasem s aktivací. Nemá `--apply`, režim `enabled`
ani ostrý plánovací vstup zatím nejsou implementované a automatické odesílání
zůstává vypnuté.

Další krok: po začlenění zopakovat živý read-only náhled z `main`. Potom
samostatně implementovat potvrzovanou aktivační bránu a ostrý plánovací vstup
podle tohoto kontraktu; režim zatím neměnit a nic neodesílat.

### 2026-07-26 13:59 CEST – Ostrá runtime větev je připravená, ale neaktivní

Hotovo: plánovací vstup umí podle soukromé konfigurace bezpečně zvolit
`disabled`, `dry_run` nebo `enabled`. Ostrá větev propojuje existující
atomickou persistenci, D-2/D-1 idempotenci, recovery, pevnou Keychain identitu
a redigovaný iCloud SMTP adaptér. Tajemství se čte až po recovery kontrole a
nalezení kandidáta.

Rozhodnutí: `partial`, `delivery_unknown` nebo přerušené `sending` nesmí vést
k automatickému retry. Recovery přerušený stav uzavře jako
`delivery_unknown` a všechny další automatické pokusy zablokuje do ručního
auditu. Runtime implementace sama není souhlasem s aktivací.

Další krok: implementovat samostatně potvrzovanou aktivační apply bránu podle
už schváleného pořadí unload, atomická změna jediného pole `mode`, ověření,
load a závěrečný readiness audit.

Navrhované další kroky:

- Po začlenění zopakovat read-only aktivační preview z čistého `main`.
- Skutečnou aktivaci provést jen po nové globální a lokální potvrzovací větě.
- Zvlášť navrhnout ruční workflow pro uzavření blokujícího
  `partial`/`delivery_unknown`; nespojovat jej s automatickým retry.

Technický důkaz: prošlo 218 kalendářových testů a úplná Cockpit Quality Gate
s 1252 testy. Živý kontrolní běh zůstal `dry_run`, našel nula kandidátů,
nevolal koordinátor ani transport a nezměnil konfiguraci nebo stavové
úložiště. Skutečné Keychain tajemství ani síť nebyly při tomto kroku použity.

### 2026-07-28 21:52 CEST – Aktivační brána bezpečně a potvrzovaně přepíná automatizaci z dry-run do enabled s ověřeným rollbackem

Hotovo:
- Aktivační brána bezpečně a potvrzovaně přepíná automatizaci z dry-run do enabled s ověřeným rollbackem
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- V tomto kroku nebylo přijato nové kanonické rozhodnutí.

Další krok:
- Zkontrolovat změny a vytvořit checkpoint v Cockpitu

Navrhované další kroky:
- Po checkpointu spustit pouze redigovaný aktivační preview; samotné apply potvrdit samostatně

Technický důkaz:
- plná Cockpit brána: 1217 testů, 290.5 s, výsledek OK.
- Pracovní proud: `project-family-calendar`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`connected`.

### 2026-07-30 07:25 CEST – P6b oddělilo implementaci od živého režimu

Hotovo:
- Aktivní paměť už nenabízí implementaci aktivační brány jako budoucí krok;
  brána je implementovaná a nasazený `main` ji obsahuje.

Rozhodnutí:
- Z implementace se nesmí odvozovat aktuální soukromý režim.
- P6b nečetlo konfiguraci, příjemce, tajemství ani delivery obsah.

Další krok:
- Provést redigovaný read-only audit režimu, readiness a plánovače.

Navrhované další kroky:
- Aktivační apply neopakovat jen podle staré paměti.
- Přirozený plánovaný výsledek sledovat přes redigovaný stav a nejistotu
  ponechat fail-closed.

Technický důkaz:
- Implementační checkpoint prošel 1217 testy.
- Aktuální Cockpit běží na `20180e2` a smoke prošel 5/5.

### 2026-08-01 12:04 CEST – Živý audit potvrzuje aktivní automatiku

Hotovo:
- Redigovaný read-only readiness audit potvrdil režim `enabled`, aktivní
  automatiku, připravený plánovač a nula blokujících delivery stavů.

Rozhodnutí:
- Kalendář je aktivní.
- Git-safe paměť je pro proměnlivý runtime pouze časovaný snapshot. Tvrzení
  `aktivní`, `běží` nebo `připraveno` se musí přednostně ověřit dostupným
  redigovaným live auditem.

Další krok:
- Nic znovu neaktivovat ani neposílat kvůli testu. První přirozený plánovaný
  výsledek sledovat pouze redigovaně.

Navrhované další kroky:
- Samostatný ruční workflow pro budoucí uzavření `partial` nebo
  `delivery_unknown` otevírat jen při skutečné potřebě.

Technický důkaz:
- `status=active`, `config_mode=enabled`, `automation_active=true`,
  `planner_ready`, `blocking_count=0`.
- `sending=0`, `partial=0`, `delivery_unknown=0`.
- Audit nic nezapsal, nečetl tajemství a nevolal transport.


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
