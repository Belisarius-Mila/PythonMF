# Rodinný kalendář — soukromé osobní SMS

Samostatná CalendarSMS nad kanonickým data/private/family_calendar/sms.
Výchozí draft je vypnutý, obsahuje jediný E.164 telefon a oslovení. Schema1,
Preferovaná služba SMS/09:00/Europe-Prague jsou pevné; Mac může použít RCS. Osobní údaje a konkrétní náhled nikdy Git.
Povolené osoby/události vlastní existující registr; datum po probuzení je dnešní,
žádný včerejší backlog. Oslovení, šablony a pravidlo jsou svázané otiskem.

- prepare: create-only vypnutý návrh a prázdný ledger,700/600, žádný transport.
- status/preview: jen redigované stavy, počty a fingerprint. Náhled čte dnešní
  rodinné události; žádné SMS DB, model, send nebo zotavovací zápisy.
- test: samostatná přesná aktuální zpráva TEST_CONFIRMATION, fingerprint a
  stabilní request_id. Nejasný původní test blokuje i jinou novou identitu.
- verify: potvrzená kontrola původního request_id/otisku; pouze čtení původního
  Messages výsledku a doplnění účtenky, nikdy nový send.
- enable: samostatná ENABLE_CONFIRMATION + fingerprint. Vyžaduje odpovídající
  sent/delivered test do7 dnů, shodu načteného runtime a hodinový policy.
- disable: potvrzené vypnutí pouze SMS konfigurace; e-maily beze změny.
- tick: pouze již povolený přesný policy. Worker lock, trvalé sending před
  SMS a vlastní per-recipient/event/year klíč. Chybějící/poškozená historie
  je překážka, nikdy nový prázdný ledger. Not_sent pouze před transportem,
  retry nejdřív za hodinu/max24. Po transportu nejistota bez opakování.

MessagesSMS používá dosavadní Messages sender. Před pokusem čte MAX ROWID
přes mode=ro; výsledek musí být novější, odchozí, s přesným textem, celým
příjemcem a službou SMS nebo RCS. Null text se zkouší dekódovat přes macOS
Foundation NSUnarchiver, bez otevření aplikace. Přesná shoda celého
dekódovaného textu zůstává povinná. Sent není totéž co delivered. Více shod,
jen jiné zprávy, iMessage nebo nečitelné attributedBody nejsou důkaz. Skutečný transport je třeba
ověřit v konkrétním běhovém prostředí; testy UI oprávnění samy neprokazují.

Owned family_calendar_delivery_run.scheduled_main volá nezávisle SMS a e-mail,
ale jen bez vlastních argumentů. --today/--config-path ani jiný ruční replay
SMS větev nespouští. Plist, původní SMTP příjemci a jejich ledger se nemění.
Pole `sms` je součást redigovaného `/api/family-calendar/delivery-status`;
Cockpit ukazuje vypnuté/neověřené/aktivní SMS a potřebnou kontrolu samostatně.

Registrované Python schopnosti: family_calendar_sms_prepare/status/preview/control.
Kontrolní agentové tools status/preview nemají odchozí účinek; control test/enable
vyžaduje potvrzení právě aktuální zprávy a navíc rozlišenou přesnou frázi.
Registrované shellové status/preview/tick směřují na scripts/family_calendar_sms.py.
Ruční tick navíc vyžaduje potvrzení workflow a respektuje vypnutý policy.

Soukromý vývojový důkaz: family_calendar/sms_development_20261117/completion.json.
Vývoj, lokální commit ani p+n nepovolují testovací SMS nebo aktivaci.


## 2026-12-01 11:06 CET — Čtecí dohled nad splněním SMS

`app/family_calendar_sms_monitor.py` čte pouze kanonické pravidlo, dnešní
události a původní ledger. Nikdy nevolá transport, preflight ani tick a
neukládá soukromá data. Ven vrací počty, stavy a časy, žádný telefon, jméno
ani text. Po 10:00 rozpozná dnešní chybějící pokus; předtím ho nepovažuje
za selhání. Dny bez kandidáta ani zkušební SMS nejsou splněním události.
Staré prokazatelné NOT_SENT/FAILED mají vlastní historii; UNKNOWN/SENDING
zůstávají aktivním problémem bez automatického opakování. Přehled ověřuje
jen rodinné SMS, neslibuje dohled ostatních plánovačů.

Cockpit čte přes hlavní status/frontu a existující delivery-status GET:
trvalá karta nahoře, bezpečná navigace open_scheduled_tasks v Co teď a
detail v Servis → Provoz. Pravidelné obnovení aktualizuje také Co teď.
Neověřený/selhaný zdroj se nesmí zobrazit zeleně. Doručení vychází jen z
původní doručovací účtenky; SENT se nepřejmenuje na DELIVERED.

Dispatcher posuzuje dnešní SMS odděleně od e-mailu a při neověřeném nebo
neúspěšném výsledku vrací nenulový kód i po úspěšném e-mailu. Pro nový
preflight problém ukládá pouze allowlisted failure_code, nikdy výjimku.
Hodinové retry a původní idempotence se nemění. Nasazení frontendového
hlášení zatím není autorizované; oprava oprávnění čeká místní ověření.


## 2026-12-01 12:02 CET — Provozní ověření opravy oprávnění

Místní systémové ověření dokončené. Stejný launchd interpreter prokázal
přístup do Messages DB a oprávnění automatizovat skutečný cíl Zpráv
(OSStatus 0). Jediný potvrzený registrovaný tick po hodinové prodlevě
odeslal jednu dnešní RCS zprávu. Přesná korelace potvrdila SENT a následné
čtecí ověření téhož řádku potvrdilo DELIVERED; žádný další send. Původní plánovač a policy beze
změn, dočasný čtecí probe odpojen. Nové hlášení není nasazené a čeká
na samostatný pokyn p+n. Soukromý důkaz sms_diagnostics_20261201.

Původní běhová účtenka má SENT; pozdější DELIVERED je doložené živým
čtecím auditem v soukromé diagnostice. Nový přehled čte počty doručení
z původních účtenek; automatické dočítání stavu telefonu zde není zavedené.


## 2026-12-01 18:33 CET — Životní cyklus archivu upozornění

Po konci dne události v Europe/Prague patří NOT_SENT/FAILED pouze do
`archive` a `archive_count`. `issues` a `active_problem_count` jsou jen
aktuální problémy; UNKNOWN/SENDING se stářím neskrývají. `missed_count`
zůstává pro starší klienty 0, aby archiv nezobrazovali jako živý alarm.
Aktivní a archivní seznam mají samostatný limit 30 a příznak zkrácení,
počty zahrnují všechny původní záznamy. Nejde o přesun nebo mazání souborů.

Horní karta, globální zdraví a Co teď nepovažují archiv za varování.
Rodinný kalendář pro zobrazení používá ověřený aktuální monitor; jeho
projektovaný attention_count nezahrnuje archiv. Auditní status původní
doručovací evidence se nepřepisuje. Archiv je rozbalovací část v Servis →
Provoz → Plánované úlohy. Neověřený zdroj zůstává varováním, nikoli
potvrzením prázdného archivu. Žádné sender/tick, migrace ani reset účtenek.
