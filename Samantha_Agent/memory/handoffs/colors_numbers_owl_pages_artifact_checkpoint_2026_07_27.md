## 2026-10-28 14:45 CET — Zrušení soví automatiky zveřejněné

## 2026-11-06 13:12 CET — Jednorázová ruční promluva pro 6. listopadu

Hotovo: Přesně dodaný text je v jediném řádku 2026-11-06, ostatní řádky
zůstaly shodné. Jediné TTS vytvořilo MP3 106 272 B / 17,712 s, úplné dekódování
FFmpeg PASS. Obě statické webové kopie vybírají stejné audio a mají nové cache
otisky. 44 cílených kontrol PASS. Uživatelský poslech zatím nepotvrzený.

Rozhodnutí: Míla výslovně zadal jednorázové nasazení této promluvy. Po zrušení
cloudového generování se dnešní hotová MP3 ukládá jako záměrný statický asset
obou webových kopií; starší pravidlo pro necommitované automatické výstupy se
na tento ručně nasazovaný statický obsah nepoužije. Žádný návrat cronu, TTS ve
workflow ani běžné denní rutiny. Hlas Antonin a rychlost -10 % zachované.

Další krok: Nasazení a veřejné JS/MP3 ověření dokončené; konečný důkaz v posledním časovaném záznamu.

Navrhované další kroky: Žádné nové. Hlavní úkoly Willa a vlastní worktree Data
zůstávají oddělené; žádný restart Cockpitu či placený hlasový start.

Technický důkaz: owl_061126.mp3, logs/owl_20261106_targeted.log. Veřejné nasazení
potvrzuje následný konečný záznam. Text se do paměti nekopíruje.


Opravený balíček do 30d3c58b je na GitHubu a Pages. Terra p+n 6b2cea8e completed,
push/deployment confirmed; plná publikační brána 2260 PASS/472,6 s. Workflow40699075925
success a deployment 7387046778. Automatické soví TTS a denní cron jsou pryč;
místní běžná rutina sovu nevolá. Historické soubory a přehrávač zachované.
Na původní pokyn Terra p+n navázal po konkrétní Mílově opravě nový balíček;
původní neúspěšná účtenka se neměnila ani znovu nespouštěla.
Následný místní výsledkový zápis neprovádí další publikování.

## 2026-10-28 14:24 CET — Automatické soví audio zrušené lokálně

Míla výslovně zrušil soví audio při opravě neúspěšné publikace MMTX.
Obě kopie sdíleného Pages workflow už negenerují řeč, neinstalují Python/TTS
závislosti a nemají denní cron. Zůstává ruční workflow_dispatch a stávající
Pages deployment se stejnými právy, skupinou souběhu a názvem používaným publisherem.
Místní run_daily_tasks už soví úkol nespouští; obecný scheduler a jeho zámky
zůstávají. Historické MP3, CSV texty, přehrávač ColorsAndNumbers i explicitní
ruční generátor jsou zachované. Žádná nová TTS žádost ani systémová změna.

Tato změna je zatím pouze v místním kódu. Původní p+n účtenka eab22667
zůstává attention, push do 5564aec3 potvrzený, Pages nezveřejněné.
Živé GitHub workflow se změní až po samostatně autorizovaném novém p+n.
Nejde o doplnění chybějících hlasů scény 6, které zůstávají 2/144.
Cíleně 43 testů PASS, obě kopie workflow shodné a YAML validní.
Plná brána 2260 PASS (511,838 s unit část); log cancel_automatic_owl_gate_20261028.log.

## Historické předávky

Aktuální stav: publikace pro 23. 10. 2026 dokončená; veřejné MP3 ověřené. Důkaz a lokální omezení jsou v posledním časovaném záznamu. Starší bloky jsou historické.

## Aktuální předávka 2026-09-29 — ruční publikace a oprava automatiky

Priorita: 1. Stav: vývoj opravy hotový, čeká lokální checkpoint a schválený
push celého balíčku.
Pripomenout pri startu: ano — po dalším automatickém běhu ověřit veřejný JS/MP3.

Hotovo: na výslovný pokyn Míly dnešní přesná CSV promluva zveřejněná ručním
workflow 36525919936 nad d3c34d7c680e. Veřejný app.js odkazuje na
owl_290926.mp3?v=20260929a, MP3 HTTP 200, audio/mp3, 220 896 B / 36,816 s.
GitHub main beze změny; žádný push Camina ani nové TTS v lokálním repozitáři.

Příčina: plánovaný běh z 28. 9. dorazil až po 08:00 CEST. Generování provedlo
no-op kvůli časovému oknu, ale publikace přesto nasadila staré zdrojové audio.
Dnešní automatický běh v 07:23 ještě nebyl evidovaný. Ruční běh okno nemá.

Oprava: nový publikační režim `--publish-owl` nepoužívá časové okno ani
completed-day no-op; vynutí čerstvou generaci aktuálního pražského dne,
validuje MP3 header, shodu kopií, přesný výběr v obou `app.js` a cache-busting
`app.js`/`index.html`. Při nesplnění kterékoliv podmínky skončí před Pages
uploadem. Cílených 23 testů a plná brána `1843/1843` prošly. Hlavní workflow
i projektová kopie jsou shodné a nemají Git commit/push kroky.

Další krok: po lokálním commitu a schváleném pushi nechat proběhnout další
plánovaný běh a ověřit jeho `headSha`, veřejný `app.js` a MP3 HTTP 200/
`audio/mp3`/nenulovou velikost. Ruční poslech zůstává samostatné ověření.
Žádná tajemství ani text promluvy se do handoffu nekopírují.

## Historická předávka 2026-09-28 21:58 CEST

Pro 29. září je místně připravený jediný nový řádek OwlSpeech.csv s doslovným
Mílovým textem. Zítřek výslovně potvrzený. Náhled owl_290926.mp3 má 220 896 B
a 36,816 s; přesná shoda CSV a 19 cílených testů PASS. Žádná MP3 v Gitu.
28. 9. 22:04 Míla schválil c+p+n celého balíčku včetně Camina; souhlas
s odděleným sovím pushem již není blokátorem. Budoucí datum nespouštět ručně dnes.
Push ověřit po plné bráně přesným main/origin; nasazení Cockpitu jeho běhovou
deployment receipt a smoke 5/5. Živý GitHub workflow je active.
Veřejný výsledek lze potvrdit až po zítřejším automatickém běhu a JS/MP3 auditu.

## Historický stav 21. září

Nazev: ColorsAndNumbers sova - výchozí publikace 2026-09-21
Priorita: 1
Stav: hotovo
Pripomenout pri startu: ne
Datum: 2026-09-21

Co se resilo:
- Nová výchozí promluva pro každý den bez vlastní připravené položky a oprava
  návratu starého červencového audia.

Co je hotove:
- Přesně dodaný text je v jediném řádku `default`; v handoffu se neopakuje.
- Konkrétní datum má přednost, jinak se pro každý den vytvoří nová denní MP3.
- Cílené testy 19/19, lokální brána 1740/1740 a čistá produkční brána
  1719/1719 prošly. Náhled má 78 624 B a 13,104 s.
- Lokální commit `f71bc5d4`; produkční commit `b16cae26` byl z čistého
  izolovaného checkoutu odeslán fast-forward bez čekajících commitů Camina.
- Pages workflow `35567028291` nad `b16cae26` a deploy job `106230984887`
  uspěly.
- Veřejný `app.js` vybírá `owl_210926.mp3?v=20260921a`; audio vrací HTTP 200,
  `audio/mp3`, 78 624 B a 13,104 s.

Co neni hotove:
- Ruční poslech v prohlížeči neproběhl; HTTP, MIME, velikost a výběr dnešního
  souboru jsou ověřené.

Dalsi krok:
- Bez dalšího zásahu. Vlastní denní řádek příště automaticky přebije `default`.

Navrhovane dalsi kroky:
- Žádné nové.

Zmenene nebo relevantni soubory:
- `OwlSpeech.csv`, `daily_3am.py`, `test_daily_3am.py`, `daily_3am.md`.
- Produkční zdrojový commit `b16cae26`; Pages workflow `35567028291`.

Bezpecnost / neukladat:
- Soukromý obsah ani audio se do tohoto handoffu nekopírují.
- Souběžné změny Camina zachované; do produkčního `main` byl odeslán pouze
  čistý owl commit z izolovaného checkoutu. Workflow oznámilo neblokující
  upozornění na vynucený Node.js 24 pro některé Actions.

## Historický checkpoint 2026-09-19

- Denní promluva 19. 9. byla publikována workflow `35432115685` nad
  `009fa2d8`; veřejné audio mělo 117 648 B. Tento stav byl 21. 9. nahrazen
  výchozí promluvou popsanou výše.

## Historický checkpoint 2026-07-27 (nasazení dokončeno 2026-07-30)

Nazev: ColorsAndNumbers sova - publikace bez zapisu do main
Priorita: 1
Stav: ceka na nasazeni
Pripomenout pri startu: ano
Datum: 2026-07-27

Co se resilo:
- Denni sovi GitHub Actions workflow zapisoval generovane audio primo do
  vyvojove vetve `main` a mohl se pretlacit s dokoncenim Human-Adam vyvoje.
- Pro 2026-07-27 bylo na Miluv pokyn znovu vygenerovano audio z noveho textu;
  samotny text se v tomto handoffu neopakuje.

Co je hotove:
- Obe webove kopie dnesniho MP3 jsou platne a maji shodny SHA-256.
- Workflow uz nema `contents: write` a neobsahuje `git add`, `git commit` ani
  `git push`.
- Vygenerovana slozka `docs` se nahrava jako GitHub Pages artifact a samostatny
  job ji nasazuje pres oficialni Pages Actions.
- Cilenych 14 testu `test_daily_3am` a 8 testu `test_workflow_commands` proslo.
- Python syntaxe, YAML parse a `git diff --check` prosly.

Co neni hotove:
- GitHub Pages stale pouziva legacy zdroj `main/docs`; novy workflow proto jeste
  neni aktivni publikacni autoritou.
- Nebyl proveden prvni rucni GitHub Actions beh ani kontrola verejne stranky.

Dalsi krok:
- Samostatne potvrzene prepnout GitHub Pages z legacy `main/docs` na GitHub
  Actions, spustit workflow rucne a overit dnesni audio i to, ze `main` po behu
  zustal na stejnem commitu.

Navrhovane dalsi kroky:
- Po zivem overeni odstranit sovu jako zvlastni pripad z diagnostiky soubehu.
- Nasledne navrhnout lokalni vyvoj s jednim davkovym GitHub pushem denne.

Zmenene nebo relevantni soubory:
- `samantha-daily-3am.yml`
- `OwlSpeech.csv`
- `test_daily_3am.py`
- obe publikacni kopie dnesniho MP3

Bezpecnost / neukladat:
- Do handoffu, logu ani testu neprenaset soukrome texty, tajemstvi nebo private
  data; Pages artifact smi obsahovat pouze verejnou slozku `docs`.

## 2026-10-20 08:09 CEST — Dnešní promluva veřejně nasazená

Hotovo: Doslovná promluva pro 20. října je zveřejněná. Veřejná stránka vybírá
owl_201026.mp3; MP3 vrací HTTP 200 / audio/mp3, 140 256 B a 23,376 s.
Text se do paměti nekopíruje. Nutná oprava připojení používá stejného
poskytovatele, hlas Antonin a původní rychlost; skutečný cloudový běh prošel.

Rozhodnutí: Nasazení proběhlo na výslovný dnešní pokyn Míly. Generated audio
zůstává pouze v Pages artifactu a ignorovaných lokálních náhledech, ne v main.
Žádné další kanonické rozhodnutí.

Další krok: Pro dnešní publikaci žádný další zásah. Ruční poslech uživatele
nebyl potvrzený; technické dekódování celého veřejného MP3 prošlo.

Navrhované další kroky: Žádné nové. Riziko: připojení závisí na upstream TTS;
případná další chyba musí zastavit publikaci před uploadem.

Technický důkaz: 24 cílených testů a plná brána 2133/2133 PASS (458,7 s).
Zdroj d28f68a1aed92d6b195b388f94da2a1c99219172; Pages workflow
39378642645 a deploy job 118482682417 success nad stejným head.
Veřejný index volí app.js?v=eb13aeeaefe4107f; audio cache hash 21fa495574a6
odpovídá skutečným bajtům. Main/origin po workflow shodné, workflow main nemění.
Úplná redigovaná účtenka: data/daily_3am/receipts/20261020_publication.json
(mimo Git). Místní dokumentační zápis výsledku je samostatný lokální checkpoint;
nevypovídá o novém nasazení Cockpitu.

## 2026-10-23 07:42 CEST — Promluva pro 23. října veřejně publikovaná

Hotovo: Doslovně dodaná promluva je veřejně dostupná jako owl_231026.mp3.
Přehrávač vybírá dnešní soubor; HTTP 200 / audio/mp3, 134 064 B, 22,344 s.
Úplné dekódování a cache otisky audia i app.js prošly. Text se do paměti nekopíruje.

Rozhodnutí: Bez nového kanonického rozhodnutí; zachovaný hlas Antonin a původní rychlost.

Další krok: Pro tuto veřejnou publikaci žádný další zásah; uživatelský poslech nepotvrzený.

Navrhované další kroky: Po servisním vyřešení existujícího index.lock srovnat
původní checkout a převzít tento dokumentační checkpoint. Zámek nebyl odstraněn.

Technický důkaz: Zdroj 66df01c7916c387434b75ba6227105ba0f38672c,
Pages workflow 39906967580 success nad stejným head. Cílených 24/24 a plná
brána 2174/2174 PASS (618,0 s). Veřejná MP3 má SHA-256
8b1a2f8892778197a4dbc143e5b88fd8af4bd9258c13afd65723cbb1578da9bd.
Redigovaná účtenka v původním checkoutu: data/daily_3am/receipts/20261023_publication.json.

Lokální stav: Publikace proběhla z izolovaného čistého main. Původní main
zůstává o tento veřejný commit pozadu kvůli existujícímu .git/index.lock
z 07:23 CEST; nesouvisející změna Camina byla zachovaná. Tento projektový
zápis je lokální v izolovaném checkoutu a sám nepotvrzuje další push ani nasazení Cockpitu.

### 2026-10-28 14:45 CET — Soví automatika zrušená a MMTX veřejně nasazené

Hotovo:
- Automatické soví TTS už není součástí běžné místní rutiny ani sdílených Pages. Opravený web je zveřejněný; scéna 6 i přechod ze scény 5 se podávají ve správné verzi. Historické soubory a přehrávač zachované.

Rozhodnutí:
- Adam navázal na Mílův předchozí pokyn Terra p+n a konkrétní opravu „Soví audio zruš.“ Nové předání zmrazilo nový opravený balíček do 30d3c58b; původní neúspěšná účtenka zůstala zachovaná. Žádná změna hlasů scény 6 či centrálních rolí.

Další krok:
- Mílův obrazový/textový průchod veřejnou scénou 6.

Navrhované další kroky:
- Samostatně dokončit 142 řečových stop scény 6 a fyzickou/poslechovou přejímku.

Technický důkaz:
- Účtenka 6b2cea8ea2f983ae95be21cb287ee2e4 completed, push_state/deployment_state=confirmed, Terra 6.1/high, 2 commity do 30d3c58be7aee89d1003864a0c8b0335fe8e20f7. Publikační full gate 2260 PASS/472,6 s, protected_services_unchanged=true. Pages workflow 40699075925 success, deployment 7387046778.
- Jedna Adamova kontrola: GitHub/main 0/0 na vydaném headu před tímto zápisem, HTTP 200 + přesná shoda 13/13 zdrojů. HTML SHA-256 f538f932e84b00eea2b817ea11610b7e407e2650c8885711b41bab628788b719. Nový build pouze Checkout→Configure Pages→Upload→Deploy, bez TTS a bez denního cronu.
- return_channel=caller: terminálový Adam převzal a ověřil; returned_to_adam=false nepotvrzuje automatický portálový návrat a není důvodem retry. Předchozí gate 2260/511,838 s a 43 cílených kontrol/YAML PASS. Řeči scény 6 nadále 2/144 a fyzický browser/poslech NEOVĚŘENO. Následný lokální dokumentační checkpoint.

## 2026-11-06 13:24 CET — Promluva pro 6. listopadu veřejně nasazená

Hotovo: Dnešní doslovná promluva je dostupná v přehrávači ColorsAndNumbers.
Veřejná MP3 má 106 272 B / 17,712 s; HTTP 200 / audio/mp3, shoda SHA-256
s náhledem a úplné dekódování FFmpeg PASS. Uživatelský poslech nepotvrzený.

Rozhodnutí: Jednorázové ruční zveřejnění dle výslovného pokynu Míly;
automatické TTS, cron, sdílené workflow, role a běžící služby se neměnily.

Další krok: Pro tuto promluvu žádný další zásah; pokračovat hlavním zadáním.
Navrhované další kroky: Žádné nové.

Technický důkaz: Zdroj 857be9d91c247c9ed4eaf039468e3bd3a6774f1d,
Terra účtenka 634555a653a93b94a7469ea788e0053f completed, push/deploy confirmed,
2668 testů / 49 SKIP PASS, protected_services_unchanged=true. Pages workflow
42217107265 a deployment 7599971580; veřejný app.js?v=20cfc60f4259ee2b vybírá
owl_061126.mp3?v=20261106a-f24c1e0639c5. Účtenka v ignorovaném
data/daily_3am/receipts/20261106_publication.json. Původní aktivní Human–Adam
obnovený; vlastní worktree Data zachovaný. Tento výsledkový dokumentační
checkpoint je lokální a neprovádí nové nasazení.


## 2026-11-12 18:47 CET — Jednorázová soví řeč pro pátek 13. listopadu

Hotovo: Doslovně dodaný text je v jediném řádku 2026-11-13. MP3 owl_131126.mp3
má 228 672 B / 38,112 s a úplné dekódování FFmpeg PASS. Obě statické kopie
přehrávače vybírají stejnou MP3 s novým otiskem audia a app.js. 25 cílených testů PASS.

Rozhodnutí: Míla výslovně zadal jednorázové nasazení a zachování vypnuté noční
soví automatiky. Živé GitHub workflow i obě místní kopie mají pouze ruční dispatch,
bez cronu/TTS; místní run_daily_tasks sovu nevolá. Žádný soví LaunchAgent ani
crontab nenalezen. Automatika se neobnovuje, ostatní služby se nevypínají.
Hlas Antonin a rychlost -10 % zachované, text bez stylistických úprav.

Další krok: Dokončit registrované Pages vydání a ověřit veřejný JS/MP3 proti
přesnému místnímu souboru. Nasazení ani fyzický poslech zatím nejsou doložené.
Navrhované další kroky: Vrátit se k rozpracované e-mailové přejímce A+C.

Technický důkaz: SHA-256 MP3
10c11f98143a5bcdf82debf851b6dbb6fb7110e4e4e5bf6e4ae40bb90e7d85d5;
logs/owl_20261113_targeted.log a logs/owl_20261113_static_gate.log.
Text promluvy se do paměťového zápisu nekopíruje.


## 2026-11-12 19:03 CET — Pátek třináctého veřejně nasazený

Hotovo: Jednorázová promluva pro 13. listopadu je veřejně dostupná v přehrávači
ColorsAndNumbers. Veřejná MP3 má 228 672 B / 38,112 s, HTTP 200 / audio/mp3,
přesnou shodu s připraveným souborem a úplné dekódování FFmpeg PASS.

Rozhodnutí: Automatika zůstává vypnutá. Živé Pages workflow bez cronu/TTS, místní
rutina sovu nevolá. Žádná aktivace, mazání ani vypínání jiných služeb.

Další krok: Technické nasazení je hotové; uživatelský poslech není potvrzený.
Navrhované další kroky: Navázat původní e-mailovou přejímkou A+C. Aktivní proud
project-email-cases byl po Pages vydání registrovaně obnoven.

Technický důkaz: Vydaný zdroj9e60a4f35b58a21cd790575b01851ab4203ca307,
Terra job8b4a47aa42685fef8b653d289fe8c8d9 completed/push+deploy confirmed,
3730 testů PASS /727,4 s, protected_services_unchanged=true. Pages43275566977
success nad stejným headem, deployment7745438794. Veřejný app.js?v=dc601cb59910eefd
vybírá owl_131126.mp3?v=20261113a-10c11f98143a. Účtenka mimo Git:
data/daily_3am/receipts/20261113_publication.json. Tento výsledkový zápis je
lokální checkpoint a neopakuje publikaci.


## 2026-11-12 19:17 CET — Upravená promluva pro pátek 13., verze2

Hotovo: Přesně upravený text včetně odstavce je v jediném řádku 2026-11-13.
Nová MP3 owl_131126_v2.mp3 má283968 B /47,328 s, úplné dekódování FFmpeg PASS.
Obě kopie přehrávače mají nový odkaz i cache otisky; předchozí MP3 zachované.
Přesná shoda ostatních CSV záznamů a dodaného textu ověřená.

Rozhodnutí: Míla výslovně zadal vytvoření a nasazení upravené řeči. Hlas Antonin
a rychlost -10 % zachované. Nový soubor odděluje opravený obsah od staré cache.
Živé Pages workflow stále bez cronu/TTS, automatika se neobnovuje.

Další krok: Dokončit registrované Pages vydání verze2 a ověřit veřejné JS/MP3.
Nové nasazení ani uživatelský poslech verze2 zatím nejsou doložené.
Navrhované další kroky: Vrátit se k e-mailové přejímce A+C.

Technický důkaz: MP3 SHA-256 f193a1227880f4bd7ce6d80480efb64a5ad3ab2a352fc1c754b690598a2f7e9b;
app.js?v=d15adc4379d3de42; soukromé podklady data/daily_3am/revisions/20261113_v2/.
Statická brána logs/owl_20261113_v2_static_gate.log; publikační plná brána následuje.


## 2026-11-12 19:33 CET — Upravená verze2 veřejně ověřená

Hotovo: Přehrávač ColorsAndNumbers veřejně vybírá upravenou řeč. MP3
owl_131126_v2.mp3 má283968 B /47,328 s; HTTP200/audio/mp3, přesný SHA-256
a úplné dekódování staženého souboru FFmpeg PASS. Text obsahuje zadaný úvod,
přesný odstavec i závěrečné přání, bez stylistických úprav.

Rozhodnutí: Jediné zadané vydání, žádné opakování publikace nebo TTS.
Soví automatika zůstává vypnutá; původní audio zachované.

Další krok: Technicky hotovo, poslech nové verze Mílou zatím nepotvrzený.
Navrhované další kroky: Návrat k e-mailové přejímce A+C.

Technický důkaz: Zdroj2bc7c191a9df7a457163ed380d326c859fa2d166;
3730 testů PASS /770,3 s, push confirmed. Původní Terra job
ef0552b01b95e08afb312298873ee394 zůstává attention/deployment uncertain
beze změny: publisher nedoložil výsledek v okamžiku návratu, ale již spustil
Pages43280728739. Adam jen vyčkal přesného původního běhu; success nad
týmž SHA, deployment7746149433 a veřejné JS/MP3 jsou potvrzené zvlášť.
Žádný další dispatch. Čtecí výsledková účtenka mimo Git:
data/daily_3am/receipts/20261113_v2_publication.json. Raw původní účtenka
v data/daily_3am/revisions/20261113_v2/release_receipt.json.
Veřejný app.js?v=d15adc4379d3de42 a audio
owl_131126_v2.mp3?v=20261113b-f193a1227880. Tento místní dokumentační
checkpoint neopakuje publikaci; původní nejistá účtenka se nepřepisuje.


## 2026-11-14 10:50 CET — Dnešní ruční soví promluva

Hotovo: Přesné nové zadání je v jediném řádku pro14.11. a v hotové MP3
owl_141126.mp3 (83088 B /13.848 s). Obě kopie přehrávače
vybírají toto audio s novými cache otisky; starší nahrávky jsou zachované.

Rozhodnutí: Výslovně zadané dnešní produkční vydání. Stejný hlas Antonin
a rychlost -10 %, jediná syntéza. Živé Pages workflow má pouze ruční dispatch,
bez cronu/TTS; soví automatika zůstává vypnutá. Text se do paměti nekopíruje.

Další krok: Registrované p+n proudu project-colors-and-numbers nad přesným
checkpointem; následně ověřit původní Pages běh a veřejné JS/MP3. Tento zápis
je příprava vydání, nikoli důkaz nasazení. Konečný výsledek bude v
data/daily_3am/receipts/20261114_publication.json a v původní release účtence
data/daily_3am/revisions/20261114_manual/release_receipt.json.

Navrhované další kroky: Poslech Mílou po nasazení; e-mailová přejímka A+C
zůstává odložená. Pro tento terminálový obsahový krok není sjednaný samostatný
TVBCP; nový se nezakládá.

Technický důkaz: 25 cílených testů PASS, celé dekódování FFmpeg PASS, přesná
shoda textu a obou webových kopií. SHA-256 e7dda033f257efad3451545d06ffed5923280d984f8872b2414a793b43755826;
app.js?v=3b8f3c02f05ac57a. Podklady data/daily_3am/revisions/20261114_manual/,
logy logs/owl_20261114_targeted.log a logs/owl_20261114_static_gate.log.


## 2026-11-14 11:07 CET — Dnešní sova veřejně ověřená

Hotovo: Veřejný přehrávač vybírá dnešní ruční promluvu. Stažené audio
83088 B /13,848s má přesný připravený SHA-256 a celé se dekóduje bez chyby.

Rozhodnutí: Jediné vydání, automatika zůstává vypnutá. Po jeho dokončení
Míla výslovně zadal vydat všechny zbývající lokální commity včetně Datových.

Další krok: Navazující společné Pages vydání Vocabulary EN, se zachováním
dnešní sovy. Navrhované další kroky: Poslech Mílou.

Technický důkaz: Zdrojb2bfb8b261041e4b6f7c47d338fa4b7988486573;
Terra job72406ba0984b0bceeb526afe4a1b1a2f completed, push/deploy confirmed,
3876 testů PASS /750,5s. Pages43583524806 success nad přesným SHA,
deployment7785989199. HTTP200/audio/mp3, veřejné JS a SHA audia shodné.
Účtenka data/daily_3am/receipts/20261114_publication.json.


## 2026-11-24 08:25 CET — Jednorázová soví promluva pro 24. listopadu

Hotovo: Doslovně dodaný text je v jediném řádku pro24.11. a v hotové MP3
owl_241126.mp3 (116496 B /19.416 s). Obě kopie přehrávače
vybírají novou nahrávku s čerstvými cache otisky; starší audio je zachované.

Rozhodnutí: Míla výslovně zadal vytvoření a produkční nasazení. Zachovaný hlas
Antonin a tempo -10 %, jediná syntéza. Soví automatika se neobnovuje; Pages
workflow dál pouze ručně publikuje hotové statické soubory, bez cronu a TTS.

Další krok: Registrované vydání project-colors-and-numbers přes jedinou
submit_release(wait=True) a ověření veřejného JS/MP3 proti místnímu souboru.
Tento zápis je příprava vydání, nikoli tvrzení o dokončeném nasazení.

Navrhované další kroky: Uživatelský poslech po publikaci. Samostatný TVBCP
pro tento obsahový krok není dohodnutý a nový se nezakládá.

Technický důkaz:25 cílených testů PASS, úplné dekódování FFmpeg PASS a shoda
obou webových kopií. SHA-256 bd5a33984b941689567dac67ce8f8c7a2fce6d8fc1436d442e7217c7d1c15882;
app.js?v=e453abeedf0d4ad0. Soukromé podklady a původní release účtenka:
data/daily_3am/revisions/20261124_manual/. Konečné veřejné ověření bude v
data/daily_3am/receipts/20261124_publication.json. Text se do paměti nekopíruje.


## 2026-11-24 08:38 CET — Promluva pro 24. listopadu veřejně ověřená

Hotovo: Nová jednorázová promluva je veřejně dostupná v ColorsAndNumbers.
Přehrávač vybírá owl_241126.mp3; stažených116496 B /19.416 s má
přesný připravený SHA-256 a celé audio se dekóduje bez chyby. Text beze změn.

Rozhodnutí: Dokončené výslovně zadané vydání, jediná syntéza a jediný release.
Soví automatika zůstává vypnutá, ostatní služby beze změny.

Další krok: Uživatelský poslech; technické nasazení je hotové.
Navrhované další kroky: Žádné nové. Původní pracovní proud Vocabulary FR
byl po vydání registrovaně obnoven.

Technický důkaz: Zdroj31b5384d08b8d2f6be4cf6da6ab1cfe6c34860ad; Terra job58d564ecbc3f7da268680b8a0aac85f5
completed, push/deploy confirmed.25 cílených testů a programová brána107 PASS;
Pages45349024769 success nad přesným SHA, deployment8021604510.
Veřejné HTML vybírá app.js?v=e453abeedf0d4ad0 a JS vybírá nové audio;
HTTP200/audio/mp3, shoda SHA-256bd5a33984b941689567dac67ce8f8c7a2fce6d8fc1436d442e7217c7d1c15882.
Protected_services_unchanged=true, bez restartu Cockpitu. Veřejná účtenka:
data/daily_3am/receipts/20261124_publication.json. Původní release účtenka:
data/daily_3am/revisions/20261124_manual/release_receipt.json.
Tento výsledkový místní dokumentační checkpoint neopakuje publikaci.


## 2026-11-25 — Jednorázová soví promluva připravená k vydání

Hotovo: Přesně dodaný text je v jednom novém řádku CSV pro 25.11.
MP3 owl_251126.mp3 má 204336 B / 34,056 s, úplné dekódování FFmpeg PASS.
Obě kopie přehrávače vybírají nové audio s aktualizovaným otiskem audia i JS.
25 cílených testů PASS.

Rozhodnutí: Výslovně zadané produkční nasazení, hlas Antonin a tempo -10 %.
První TTS pokus skončil explicitní chybou HTTP429 bez audia. Po pauze jeden
opakovaný pokus uspěl. Hotová MP3 byla převzata bez další syntézy.
Automatika zůstává vypnutá. Text se do paměťového zápisu nekopíruje.

Další krok: Programová doménová brána, konkrétní lokální commit a jediné
registrované submit_release(wait=True) pro project-colors-and-numbers.
Pak ověřit přesný původní Pages běh a veřejné HTML/JS/MP3 proti místnímu souboru.
Produkční nasazení a uživatelský poslech v této chvíli nejsou doložené.

Technický důkaz: SHA-256 778fe11a2eb84b4b088f5d97386ed77f8ea46fe83ce5ea400163fecd1ad5063c.
Soukromé podklady data/daily_3am/revisions/20261125_manual/.
Log cílených testů logs/owl_20261125_targeted.log.
Samostatný TVBCP není dohodnutý, nový se nezakládá.


## 2026-11-25 07:40 CET — Nová soví promluva veřejně ověřená

Hotovo: Jednorázová promluva je nasazená na produkci ColorsAndNumbers.
Veřejné HTML vybírá app.js?v=67f6842166f9955a a JS vybírá
owl_251126.mp3?v=20261125a-778fe11a2eb8. Stažené audio má 204336 B / 34,056 s,
HTTP200/audio/mp3, přesný připravený SHA-256 a úplné dekódování FFmpeg PASS.

Rozhodnutí: Dokončené výslovně zadané vydání. Automatika zůstává vypnutá.
Po prvním odmítnutém předání v preflightu byly registrovaným přepnutím
dorovnány čisté profilové workspaces. Stejná identita požadavku poté spustila
jediný skutečný release a jediný Pages běh.

Další krok: Uživatelský poslech. Původní proud project-vocabulary-fr bude
po výsledkovém checkpointu registrovaně obnoven. Nové vydání se neopakuje.

Technický důkaz: Zdroj b3fdb0da575ef5f7253d96cf913ad813a7e62897,
release job e5cd1da6a6ac5666e37715f71ae008fd completed, push/deploy confirmed.
25 cílených testů a programová brána 107 PASS. Pages45562040062 success nad
přesným zdrojem, deployment8050345081, protected_services_unchanged=true.
Veřejná účtenka data/daily_3am/receipts/20261125_publication.json.
Původní účtenka data/daily_3am/revisions/20261125_manual/release_receipt.json.
Tento výsledkový dokumentační checkpoint sám neopakuje publikaci.

## 2026-11-27 08:31 CET — Soví promluva pro 27. listopadu připravená k vydání

Hotovo. Nová jednorázová promluva je připravená v MP3 owl_271126.mp3.
Má 126432 B a 21.072 s. Obě webové kopie vybírají
novou nahrávku a mají aktuální otisky pro obnovu cache.

Rozhodnutí. Míla výslovně zadal produkční vydání. Použit obvyklý hlas
Antonin a tempo -10 %, jediná syntéza. Opraven jeden zjevný překlep.
Text se do paměťového zápisu nekopíruje.

Další krok. Programová brána, lokální commit a jediné registrované vydání
project-colors-and-numbers. Potom ověřit skutečný veřejný JS a MP3.

Navrhované další kroky. Uživatelský poslech po publikaci.

Technický důkaz. Úplné dekódování MP3 FFmpeg PASS, kopie jsou shodné.
SHA-256 164270603a6ed76245fdde99bc42ed8c95cd69fc87402299289ae313c4d31700.
Důkazy data/daily_3am/revisions/20261127_manual/. Samostatný TVBCP pro tento
obsahový krok nebyl dohodnutý.

## 2026-11-27 08:36 CET — Promluva pro 27. listopadu veřejně ověřená

Hotovo. Jednorázová promluva je na produkci ColorsAndNumbers. Veřejné HTML
vybírá správnou verzi JS a přehrávač odkazuje na owl_271126.mp3.
Stažené audio má 126432 B / 21.072 s, shodný SHA-256,
HTTP 200 audio/mp3 a prošlo úplným dekódováním.

Rozhodnutí. Dokončené výslovně zadané vydání, jeden TTS výsledek a jeden
release. Před prvním předáním byl registrovaně připojen původní lazy pracovní
proud a byly dorovnány čisté profily. Text má jednu oznámenou opravu překlepu.

Další krok. Uživatelský poslech. Původní pracovní proud se po tomto místním
dokumentačním checkpointu registrovaně obnoví.

Navrhované další kroky. Žádné nové.

Technický důkaz. Produkční commit 1c3967486a77629ce7d778a51d82299e6e53fdb3, job a9aedeb0c31dbfae08ae0eee9da21d23.
Pages 45959449347 success nad přesným zdrojem, deployment 8104391644.
25 cílených testů a programová brána 107 PASS. Protected services unchanged.
Veřejná účtenka data/daily_3am/receipts/20261127_publication.json.
Výsledkový místní zápis neopakuje publikaci.


## 2026-12-02 20:26 CET — Mikulášská soví promluva připravená místně

Hotovo: Přesně dodaný text je v jednom CSV záznamu, včetně koncového Húúú a odstavce. Jedna syntéza vytvořila owl_021226.mp3, 268128 B /44,688 s. Obě místní webové kopie používají stejnou MP3 a nové cache otisky.

Rozhodnutí: Míla zadal novou promluvu. Hlas Antonin, tempo -10 %, text bez úprav. Pracovní datum2.12. podle aktuálního dne; případný jiný termín lze upravit bez další syntézy. Veřejné zveřejnění nebylo v tomto kroku potvrzené ani provedené. Automatika zůstává vypnutá.

Další krok: Uživatelský poslech a případné samostatné potvrzení veřejného zveřejnění; upřesnění data, pokud má být jiné.

Navrhované další kroky: Po sovím meziúkolu navázat v samostatném Adam SDK na uložený další krok po90ed707; nový vývoj zde nezačíná.

Technický důkaz: Úplné dekódování FFmpeg PASS, SHA-256 35bbad7324f753f8421d7dca8ddd3e8e9138fe02ff8e8b41d5bfd116339b2b42. Důkaz data/daily_3am/revisions/20261202_manual/manifest.json. Text se do paměťového zápisu nekopíruje. Samostatný TVBCP pro tento obsahový krok nebyl dohodnutý.


## 2026-12-02 20:51 CET — Mikulášská Sovička zveřejněná

Hotovo: Připravená promluva je veřejná v ColorsAndNumbers. Veřejné HTML,
JavaScript i MP3 přesně odpovídají zdroji; audio má 268128 B /44,688 s,
HTTP 200 audio/mp3, shodný SHA-256 a prošlo úplným dekódováním FFmpeg.
Uživatelský poslech zatím nepotvrzený.

Rozhodnutí: Míla výslovně schválil zveřejnění i p+n Datova dokončeného učitele.
Společný balíček c1b45ca7 je na GitHubu a v Cockpitu, Sovička má samostatný
Pages cíl. Žádná nová syntéza; soví automatika zůstává vypnutá.

Další krok: Uživatelský poslech zveřejněné promluvy.

Navrhované další kroky: Po meziúkolu navázat v samostatném Adam SDK na uložený
krok po90ed707. Případná oprava převzetí Pages účtenky je samostatný úkol.

Technický důkaz: Cockpit job31f0dcd2b3c4645ece5b8016a3e33572 completed,
158 PASS převzato, smoke5/5, chráněné služby beze změny. Pages
jobc36ce687cc0738e1d0b67514cb71d131 zůstal attention/deployment uncertain,
ale jeho původní workflow46955901041 dokončilo success nad přesným c1b45ca7;
GitHub deployment8236460891 success a veřejné soubory ověřené čtecím auditem.
Původní publikace nebyla opakovaná a její účtenka se zpětně nemění.
Původní pracovní proud UcitelFrancouzstiny obnovený. Samostatný důkaz:
data/daily_3am/receipts/20261202_publication.json a revisions/20261202_manual/.
Výsledkový lokální zápis není důvodem k dalšímu p+n.


## 2026-12-02 21:01 CET — Oprava zakončení CSV pro CI

Hotovo: Nový CSV záznam používá LF jako zbytek souboru. Všechny parsované
hodnoty včetně doslovného zdrojového textu zůstaly shodné, MP3 se nemění.

Rozhodnutí: Jde o opravu chyby tohoto zveřejnění v již schváleném rozsahu.
Žádná nová syntéza ani opakování původního Pages běhu.

Další krok: Dokončit navazující registrované p+n opravy a ověřit jeho CI.

Navrhované další kroky: Uživatelský poslech a uložený další krok Adam SDK.

Technický důkaz: GitHub CI46955042049 selhalo na git diff --check kvůli
CR v posledním řádku CSV; kontrola celého původního rozsahu po opravě PASS.
Důkaz csv_line_ending_fix.json v revisions/20261202_manual. Veřejné audio
a učitel zůstávají doložené předchozím vydáním c1b45ca7.


## 2026-12-02 21:07 CET — Navazující oprava CSV vydaná

Hotovo: Metadata promluvy prošla opravou konce řádku, přesný text i veřejná
MP3 zůstávají shodné. GitHub a Cockpit jsou na49dbd07f; veřejné Pages
zůstávají doložené původním úspěšným během nad c1b45ca7, jeho webové assety
jsou totožné s novým mainem.

Rozhodnutí: Dokončená oprava v již schváleném p+n. Žádné nové TTS ani
opakování původní Pages publikace, automatika zůstává vypnutá.

Další krok: Uživatelský poslech.

Navrhované další kroky: Uložený další krok samostatného Adam SDK beze změny.

Technický důkaz: Job6aaa168b1f1c46c51a6061a188040317 completed,2 commity
do49dbd07f,108 PASS převzato/smoke5, chráněné služby beze změny. Původní
chyba CI na CR odstraněná; všechny CSV hodnoty prokazatelně shodné a
git diff --check původního rozsahu PASS. Automatické CI46959305445: queued; zelený výsledek zatím nepotvrzený.
Účtenka release_csv_fix_receipt.json a corrective_ci_status.json v
revisions/20261202_manual. Tento lokální výsledkový zápis nepovoluje další
push ani restart.

## 2026-12-02 22:28 CET — Původní Pages výsledek strojově převzatý

Hotovo: Registrovaný reconcile ověřil původní run46955901041, jeho přesný
commitc1b45ca7, navázaný deployment8236460891 a veřejné HTML/JS/MP3 proti
původním bajtům. Nový podepsaný late-pages důkaz odstranil pouze integrační
nejistotu. Původní attention účtenka c36ce687 má stejné bajty i mtime.
Rozhodnutí: Míla schválil úzkou opravu i následné p+n konektoru; žádná nová
publikace Sovičky, TTS nebo aktivace automatiky se neprovedly.
Další krok: Uživatelský poslech promluvy; společný software se vydává ve
schváleném proudu konektoru. Technický důkaz je v jeho hlavním checkoutu
private/personal_connector_release_20261202/completion.json.

## 2026-12-02 23:00 CET — Oprava převzetí Pages účtenky nasazená

Hotovo: Společný software s dodatečným čtecím převzetím původního Pages
výsledku je nasazený b9f8f3ce, job 74dbe460 completed/push+deploy confirmed,
1755 PASS převzato/smoke 5. Původní Sovička zůstává zveřejněná původním
run 46955901041/deployment 8236460891; žádný nový Pages běh ani TTS.
Navazující CI 46979686627 je po dvou pokusech NEZELENÉ: jediný timeout
nezměněného testu izolovaného italského serveru; přesný lokální test PASS.
Příčina neověřená; samostatný další krok v handoffech infrastruktury/Cockpitu.
Žádné další opakování CI ani p+n; tento stav nemění původní Pages důkaz.
Rozhodnutí: Původní attention účtenka zůstala bajtově i mtime beze změny;
samostatný podepsaný důkaz strojově dokládá původní dokončení.
Další krok: Uživatelský poslech. Technický důkaz v hlavním checkoutu
private/personal_connector_release_20261202/release-verification.json.
Výsledkový lokální zápis pro příští balíček, publikaci neopakovat.

## 2026-12-03 — Nová soví promluva připravená k výslovně zadané produkci

Hotovo: Přesně dodaný text má jeden nový CSV záznam pro 3.12.2026.
Jediná syntéza Antonin/-10 % vytvořila owl_031226.mp3, 133776 B / 22,296 s.
Obě webové kopie obsahují shodnou statickou MP3 a nové cache otisky JS/HTML.
Starší CSV záznamy i nahrávky zachované; úplné dekódování FFmpeg PASS.

Rozhodnutí: Míla výslovně zadal zveřejnění této nové promluvy na produkci.
Text bez úprav; osobní obsah se do paměti nekopíruje. Automatika zůstává
vypnutá. Samostatný TVBCP pro tento obsahový krok není dohodnutý, nevzniká.

Další krok: Programová doménová brána, konkrétní commit a jediné registrované
p+n project-colors-and-numbers. Pak ověřit původní Pages běh i veřejné soubory.
Produkční výsledek zatím není doložený; uživatelský poslech následuje.

Technický důkaz: SHA-256 c705af6ac5b16873f295246f6243d55522f8bcc2a210caab222ec4b1e353dc50.
Soukromé podklady data/daily_3am/revisions/20261203_manual/manifest.json.
Zdrojové CSV má LF, původní parsované řádky se nezměnily. Žádné nové
automatické služby, zásah do Adam SDK, Francouzštiny ani Vocabulary EN.

## 2026-12-03 — Nová soví promluva na produkci, veřejně ověřená

Hotovo: Přesně zadaná promluva je veřejná v ColorsAndNumbers. Původní Pages
workflow 47217253235 skončilo success nad přesným 74114d178fc16c54a3db5587a0703ba57f6c93fc;
deployment 8270795142. Veřejné HTML, JS i owl_031226.mp3 jsou bajtově shodné
s vydanými zdroji. MP3 HTTP 200 audio/mp3, 133776 B / 22,296 s, celé
dekódování FFmpeg PASS. Uživatelský poslech zatím nepotvrzený.

Rozhodnutí: Jedno výslovně zadané vydání, jediná syntéza a jediný release
18bb8ab1e0da11852f39dbf503d9bcbe completed/push+Pages confirmed. Balíček má
2 Adamovy commity: nový obsah a předchozí výsledkový zápis Vocabulary EN.
108 testů programové doménové brány PASS/převzato při vydání, 25 cílených
sovích testů PASS. Chráněné služby před/po shodné; automatika vypnutá.

Další krok: Uživatelský poslech na produkci. Závěrečný dokumentační commit
zůstává místní pro další balíček; není důvodem opakovat publikaci.

Navrhované další kroky: Žádný nový vývoj. Samostatný Adam SDK i ostatní
rozpracované proudy zůstávají mimo tento obsahový krok.

Technický důkaz: data/daily_3am/receipts/20261203_publication.json,
revisions/20261203_manual/release_receipt.json a public/. Text se do paměti
nekopíruje. Samostatný TVBCP není dohodnutý, nový nebyl založený.

## 2026-12-17 — Česká promluva sovy připravená k jednorázovému vydání

Míla požádal o nasazení s doplněním české diakritiky a opravenou interpunkcí.
V jediném novém řádku pro 17. prosince jsou opravené také dva překlepy.
Všech 117 starších řádků zůstalo beze změny. Jedna syntéza českým hlasem
Antonín při rychlosti −10 % vytvořila owl_171226.mp3 (118 944 B, 19,824 s).
Obě kopie webu mají shodnou MP3, JS a HTML s novými verzemi v adresách.
Celé audio prošlo dekódováním FFmpeg a prošlo 25 testů denní rutiny.

Automatické generování zůstává vypnuté. Důkaz o přípravě je v
data/daily_3am/revisions/20261217_manual/manifest.json. Stav vydání ověřit
podle účtenky v data/daily_3am/receipts/20261217_publication.json a veřejných
souborů Pages. Při obnově neopakovat syntézu. Nasazení běžící Pošty ani
Cockpitu do tohoto kroku nepatří. Uživatelský poslech zatím nepotvrzený.

## 2026-12-17 09:29 CET — Česká promluva sovy je na webu

V Numbers se po třetím stisku Result přehraje nová česká promluva. Přehrávač
a veřejnou MP3 jsem ověřil proti vydané verzi 0711083f. Soubor owl_171226.mp3
má 118 944 B a trvá 19,824 s. Poslech místní kopie a úplné dekódování shodné
veřejné kopie prošly. Spuštění po třetím stisku a zavření po dohrání ověřila
simulace. Poslech přímo na zařízení zatím není potvrzený.

Jednorázové vydání skončilo úspěšně. Automatika zůstala vypnutá.
Při obnově neopakovat syntézu ani publikaci. Původní proud Cockpitu obnoven.
Důkaz je v data/daily_3am/receipts/20261217_publication.json, Pages běh
50010059253, nasazení 8626240445. HTML, JS i audio jsou bajtově shodné.

## 2026-12-23 22:41 CET — Vánoční promluva sovy pro 24. prosince

Přesné schválené znění je v jediném novém řádku pro 24. prosince.
Jedna syntéza českým hlasem Antonín při rychlosti −10 % vytvořila
owl_241226.mp3 (156,096 B). Obě webové kopie obsahují shodné audio, JS i HTML.
Automatické generování zůstává vypnuté. Veřejný stav ověřit podle
účtenky data/daily_3am/receipts/20261224_publication.json.
