# Camino

Aktualizováno: 2027-01-01 10:33 CET — zkouška přerušena, pokračování na Mílův pokyn
Pracovní proud: `project-camino` · typ Project · režim paused · priorita 1.

## Aktuální stav

- 1. 1. 2027 — Běh 03 skončil 30. 12. ve 20:32 CET (`Serve stopped`).
  Původní trasy ověřeny, starý QR už nepoužívat. Po návratu prověřit oba
  předčasné výpadky. Po novém souhlasu ověřit stabilní izolované připojení
  a s Mílou vyzkoušet celý den na iPhonu včetně obnovy a přenosu na Mac.
  Viz [předání](../handoffs/workstreams/project-camino.md). Živý archiv
  a fronta nativní aplikace zůstávají mimo zkoušku.

- 30. 12. 2026 20:13 CET — První fyzické načtení QR narazilo na výpadek
  běhu 02 ve 13:45. Po ověření původních tras a prázdné laboratoře běží
  `iphone-20261230-03` s novým zkušebním archivem a kódem. QR shodný,
  pevný konec 31. 12. ve 12:29 CET. Z Macu ověřený záznamník i Cockpit,
  opakování na iPhonu otevřené. Bez zásahu do živého archivu a bez p+n.

- 30. 12. 2026 12:29 CET — Míla potvrdil dočasnou trasu 8445 pro
  zkoušku. Přístup přes QR na Macu, běh `iphone-20261230-02` nejdéle
  do 31. 12. ve 12:29 CET. Ověřit stav před použitím. Soukromé HTTPS
  z Macu prošlo, původní trasy a Cockpit zachované. Bez změny přístupů
  do živého archivu. Fyzická zkouška na telefonu otevřená.

- 30. 12. 2026 11:47 CET — Oddělená laboratoř `iphone-20261230-01`
  má vlastní prázdný archiv a kopii webu. Ověřený loopback 8786, odmítnutí
  cizí identity i chybějícího kódu. Změnu Serve na 8445 blokuje požadavek
  na přesnou potvrzovací větu. Porty 8443/8444 používají jazykové aplikace.
  Viz [předání](../handoffs/workstreams/project-camino.md) a
  [příprava zkoušky](../../camino/recorder/README.md).

- 30. 12. 2026 11:30 CET — Po vydání pěti commitů do `a9561c00` Míla
  potvrdil otevření Camina, střižny a Knihovníka i odstranění staré obrazovky
  zpracování e-mailů. Soukromá zkouška záznamníku a přenosu na iPhonu
  zůstává otevřená. Služba Camina ani živý archiv se vydáním neměnily.

- 30. 12. 2026 10:13 CET — Na Mílův pokyn jsou oba celky lokálně spojené
  nad syntetickými daty. [Záznamník a výsledky](../../camino/recorder/README.md)
  popisuje OPFS, IndexedDB, obnovitelný export, ověření příjmu a samostatné
  uzavření pro film. Prošly tři čekající dny po 1 GiB, přenos jednoho dne
  s výpadky a zkouška oddělených oprávnění. Připravena [jedna zkouška
  na iPhonu](../../camino/docs/WEB_RECORDER_IPHONE.md). Vyžaduje samostatně
  povolenou soukromou testovací adresu. Nativní telefon, živý archiv,
  přístupy a provoz beze změny. Bez p+n.

- 30. 12. 2026 — Pro návrat po `/new` je v [předání Camina](../handoffs/workstreams/project-camino.md)
  plán mobilního záznamníku z Cockpitu. Míla počítá běžně s nejvýše 1 GiB
  denně, ručním exportem a vědomým dávkovým odesláním na Mac. Bez nahrávání
  pod zámkem, odesílání po zavření a nové volby „Jen pro mě“. Ochrana starých
  soukromých záznamů zůstává. Adam připraví na pokyn dva funkční celky
  k jedné společné zkoušce. Zatím pouze návrh, bez zásahu do provozu.

- 15. 12. 2026 — Míla projekt zmrazil. Vývoj, provozní zásahy a samostatná
  záloha živého archivu jsou možné jen na jeho výslovnou žádost. Starší
  rozpracované kroky zůstávají uložené bez připomínání.

- 2026-11-04 20:20 CET: Míla výslovně předal Terře opravu 2 chyb
  GitHub Actions runu 41890802397, zjištěných v e-mailovém pilotu.
  Příčina: testy vyžadovaly mediální binárky, které runner neměl.
  Mockovaný stdin test nyní mockuje i dohledání binárky; Orus samostatně
  kontroluje celý text a 90% tempo bez nástrojů, zatímco skutečná mediální
  integrace zůstává zachovaná a přeskočí se jen při nedostupném konkrétním
  ffmpeg/ffprobe. Produkční kód ani workflow se neměnily.
- Terra doložila FAIL→PASS při nedostupnosti binárek; 37/37 běžných testů
  PASS bez skip, službový PATH 32 PASS + 5 skip a samostatný skutečný Orus
  integrační PASS v tomto PATH. Adam převzal a zkontroloval přesný diff.
  Nové p+n/GitHub CI ještě neproběhly; nelze tvrdit, že vzdálený run opravy
  je zelený. Navazuje samostatné vydání a návrat k e-mailovému pilotu.

- 2026-10-28 15:37 CET: Oprava výchozího otevření střižny je publikovaná a nasazená do 03b9047fb81a4c610fb097d7f8bad7f6e8cf18f2. Střižna nabízí poslední platný uložený střih napříč cestami podle času poslední editovací revize; během práce zachovává ruční výběr a při novém otevření nabídku znovu ověří.
- Registrované Terra p+n df3e2ff061892d509ed9a09c354af6d6 completed, push/deployment confirmed, dva commity, project-camino → Cockpit, gpt-6.1-terra/high. Plná publikační brána 2262 PASS / 381,8 s, smoke 5/5, protected_services_unchanged=true. Předtím 86 cílených testů a rychlá statická brána PASS.
- Jedna Adamova kontrola: GitHub/main přesně na vydaném headu 0/0 před tímto zápisem; health a stránka HTTP 200, živé HTML přesně odpovídá zdroji (SHA-256 d9c0bb7bb6c2b68f2be5203add479324757d7795f7bce51b14c7537695ed776c), code_stamp 693ef47d90d9a288. Živá nabídka resume_project patří ověřené cestě i katalogu; soukromé názvy, ID a obsah se do zápisu nekopírují.
- Žádný nový trvalý ukazatel, migrace nebo přepis osobních střihů. Původní data a renderové revize zachované; mimo platná oprávnění/koš se film nevybere. Fyzický browser/Safari/iPhone výběr zatím NEOVĚŘENO.
- Účtenku převzal a ověřil terminálový Adam. return_channel=caller, returned_to_adam=false nepotvrzuje automatický portálový návrat a nevyvolává retry.
- Další krok: po uloženém střihu obnovit Cockpit a otevřít střižnu; přijmout poslední rozpracovaný film, ruční volbu, refresh bez přepnutí a nové otevření. Následný výsledkový zápis je místní dokumentační checkpoint pro další balíček, bez dalšího p+n. Report camino_film_resume_latest_20261028.md.

## Cíl a hranice

Offline deník na iPhonu, bezpečné originály a osobní deník na Macu. Celý obsah
`Do deníku` může být přes soukromý read-only Camino Viewer dostupný Janě;
`Jen pro mě` je z Vieweru vyloučeno. Jeden autor a jeden hlavní editující iPhone,
žádný veřejný web. P1 výběr dalším lidem a P2 film zůstávají oddělené etapy.

## Aktuální stav

- 2026-10-24 21:44 CEST: P+n všech pěti čekajících commitů do 3590c288 dokončené napoprvé registrovanou Lunou. Účtenka a2500be19e301dc26e6db4cd9fb597a8: completed, push/deployment confirmed, projekt project-camino, cíl Cockpit, release_executor gpt-6-luna/high; role beze změny.
- Publikační plná brána 2232 PASS / 454,2 s, smoke 5/5, protected_services_unchanged=true. Adamova jedna závěrečná kontrola: GitHub/main aligned 0/0 na 3590c288 před tímto výsledkovým checkpointem; Cockpit health OK, code_stamp 7ae887842f089e5c, PID 41492. Stejný stamp je očekávaný: balíček měnil Swift klienta a dokumentaci.
- Účtenku převzal a ověřil terminálový Adam zde; return_channel=caller. Automatický portálový návrat returned_to_adam=false, není potvrzený a není důvodem opakovat úspěšné vydání.
- Samostatná služba Camino, autosave a chráněné konfigurace/Serve zachované. Toto p+n neinstaluje IPA ani neprovádí úklid telefonu. IPA Camino-Projects-Trash-23-20261024.ipa je připravená v Downloads/iCloud (podpis/ZIP/hash/upload PASS), profil do 29. 10. 2026. Poslední přímý audit telefonu potvrdil 22 a 2 prázdné video intenty bez souborů; novější instalace/úklid nejsou ověřené.
- Další krok: v telefonu přijmout IPA 23 při zachování stejné aplikace bez odinstalace, poté Zkontrolovat a odstranit pokusy → Odstranit prázdné pokusy → potvrdit. Swift 95 a oba UI scénáře byly ověřené před vydáním; fyzická přejímka 23, celé cesty/filmu v koši a skutečná lhůta/uvolnění místa zůstávají otevřené. Dále text/historie nahrávek/jejich koš/MP3-WAV a český hlas.
- Tento následný zápis účtenky je lokální dokumentační checkpoint pro další GitHub balíček; vydaný funkční kód zůstává 3590c288. Podrobnosti: camino/docs/PENDING_MEDIA_REVIEW_REPORT.md.

### Historické stavové záznamy

- 2026-10-24 17:56 CEST: P+n sedmidenního koše proběhlo napoprvé registrovanou Lunou. Pět commitů do 0a18db3038e0b9cf1069d52714a69b0f16d9ff26 je na GitHubu, Cockpit je nasazený. Účtenka b75c48be083a1f26e8e7296ccf5997de: completed, push/deployment confirmed, plná brána 2232 PASS, smoke 5/5, chráněné služby shodné.
- Hlavní Adam jednou ověřil účtenku a živý stav: GitHub/main 0/0 na vydaném headu, health OK, code_stamp 7ae887842f089e5c. Automatický portálový návrat returned_to_adam=false; výsledek skutečně převzal a ověřil Adam zde v terminálu. Publikování se neopakuje kvůli tomuto poli.
- Nasazené je ovládání ve střižně. Samostatná služba Camino a iPhone se tímto p+n neaktualizovaly; kompletní koš stále vyžaduje jejich samostatné vydání. Bez schématu 4 vrací ovládání požadavek na upgrade. Skutečné cesty ani média se nemazaly.
- Další krok: samostatně schválit upgrade služby Camino a instalaci iPhonu, potom fyzická přejímka syntetické cesty a filmu. Praktická editace textu, historie nahrávek, jejich koš, import MP3/WAV a příjemnější český hlas zůstávají otevřené.
- Zápis tohoto výsledku je následný dokumentační checkpoint pro další GitHub balíček; nemění vydaný funkční kód. Postup: camino/docs/PROJECT_TRASH_REPORT.md.

- 2026-10-24 17:32 CEST: Místně implementovaný společný sedmidenní koš cest a filmů. Celou cestu zahajuje iPhone; Mac potvrdí rozsah, umožní obnovu a po lhůtě vymaže spravovaná data. Telefon smaže až po ověřeném výmazu Macu a potvrdí ACK. Samostatný film zachová originály cesty.
- Ověřeno: 16 syntetických Python/HTTP testů koše, DOM potvrzení/obnovy a 87 Swift/Core Data testů PASS; iOS Release PASS. Finální plná brána PASS: 2232 testů bez selhání, unit část 381,487 s.
- Rozsah a hranice: `camino/docs/PROJECT_TRASH_CONTRACT.md`, `camino/docs/PROJECT_TRASH_REPORT.md`. Schéma 4, oba filmové kořeny, originály, historie/fronty, Viewer a místní SQLite/WAL. Nejasné historické kopie výmaz zastaví; zálohy, Fotky a ruční kopie mimo Camino jsou samostatné.
- Jen vývoj: bez nového push, nasazení, upgradu služby, instalace iPhonu či výmazu skutečných dat. Předchozí funkční vydání je 0cb79f32, Luna d7d836b810818f61162d4a887686f3a2 (p+n dokončené; returned_to_adam=false). Předchozí datovaná oprávnění neopravňují vydat nynější koš. Živá kontrola 17:32 CEST: PIDy a chráněné konfigurace shodné, Cockpit health OK.
- Další krok: samostatně schválit vydání příslušných částí (služba Camino, Cockpit, iPhone), potom fyzicky přijmout syntetickou cestu. Vývojový checkpoint je hotový; aktuální commit zjisti v git log podle Add seven-day project trash lifecycle. Otevřená zůstává praktická editace textu, historie nahrávek, jejich koš, import MP3/WAV a výběr příjemnějšího českého hlasu poslechem.

- 2026-10-24 12:21 CEST: Místně hotový cyklus komentáře fotografie: neměnný původní text z iPhonu, ručně upravitelná pracovní kopie, historie nahrávek s vlastním textem, obnovitelný koš a import MP3/WAV. 45 cílených kontrol PASS včetně skutečných formátů pod PATH služby a zachování staršího filmu. Plná brána 2216 PASS (458,188 s unit část). Nové p+n neproběhlo; osobní střih se neměnil. Předchozí vydání 5cd323ef je živě potvrzené (Luna 4f7f51ee, smoke 5/5); starší failure 570b4fc7 je historie. Příjemnější hlas a fyzická přejímka této verze zůstávají otevřené.

- 2026-10-24 11:20 CEST: P+n 570b4fc7ce1e29b96fac6a9b4f1654b2 zastavilo jedno selhání testu pod službovým PATH (Node); 2206 testů, 1 ERROR, 15 přeskočených. GitHub čtecím auditem stále e11d949a, nasazení nezačalo. Test opraven na projektový node_binary; 21 cílených kontrol PASS včetně přímého běhu pod omezeným PATH; bez nového předání či změny produkčních dat.

- 2026-10-24 11:02 CEST: Místní přepracování textu a komentáře přímo u fotografie: celý text do 6000 znaků, statický panel, plynulé okno a uložené místní čtení Zuzana; původní nahrávka i syntetický hlas se vážou na fotografii. 72 cílených testů PASS, skutečné syntetické MP4 720p/1080p a celé čtení 3022 znaků PASS. Plná brána 2206 PASS (450,207 s unit část), závěrečné frontendové kontroly 22 PASS. Bez p+n a bez změny osobního střihu; Safari/iPhone NEOVĚŘENO.

- 2026-10-24 09:49 CEST: Místně dokončené kroky 4–5 více projektů: aplikace rozlišuje stejné názvy/období, Viewer má katalog povolených cest a oddělené deníky/mapy/média, granty jsou samostatné, střižna volí cestu a její den. Worker/export používají manifest konkrétního filmu. 34 integračních, Node a skutečné syntetické PNG přes HTTP PASS; iOS Release PASS. plná brána 2193 PASS (453,570 s unit část), závěrečné 3 testy dispatcheru PASS. Bez nového vydání, iPhone/Safari nepřijaté. Python 3.15.1 navržený k oddělenému pilotu, bez instalace.

- 2026-10-23 22:39 CEST: UI projektů v 15e0467a ověřené (tři UI scénáře, Release PASS), ale p+n c3aba0302d0661fbff03b131e65357a4 zastavila plná brána před pushem: 1/2185 selhání kvůli souběhu status probe a startu workeru. GitHub živě stále 8bc31d07, nasazení nezačalo. Úzká oprava startovacího souběhu lokálně hotová, 57 cílených testů PASS, plná brána 2186 PASS (333,492 s unit část), opakovaný souběh 10/10 PASS. Nový placený pokus se automaticky neopakuje.

- 2026-10-23 22:28 CEST: Krok 3 — ovládání projektů převzaté od Luny c39307ba80c8e9e373149a9a7696c220 a integrované Adamem. Založení, termíny, přepínání, archivace/znovuotevření; Release a statická brána PASS, tři vybrané UI scénáře PASS (offline 1/1, projekty a přejmenování 2/2). Míla výslovně schválil nový pokus i p+n všech dokončených commitů (účtenka c3aba0302d0661fbff03b131e65357a4; výsledek ověřit živě). Telefon ani samostatná služba se tím neaktualizují.

- 2026-10-23 21:59 CEST: Krok 3 — datová příprava v 176a6c66 hotová (Swift 82, plná brána 2185, iOS build PASS). UI návrh Luny 971d17d401d57207ca3ef7d762836191 není převzatý: rozsah dodaný Adamem vynechal závěrečnou závorku. Opravený požadavek připravený, nový placený pokus čeká na výslovné potvrzení; žádný retry ani změna UI neproběhly.

- 2026-10-23 21:49 CEST: Pokračování víceprojektového Camina — připravené atomické uložení formuláře a správa versus pořizování v modelu. Swift 82 PASS, plná brána 2185 PASS a iOS build PASS. Navazuje ovládání projektů (krok 3) registrovanou Lunou, kontrola a integrace Adamem. Dřívější oba commity již publikované/nasazené přes job 5b60714d658675cfedd05f1df1bafad7, 2185 PASS, smoke 5/5 a velká fotografie HTTP 200.

- 2026-10-23 21:03 CEST: Lokálně opravené velké fotografie v náhledu i filmu; pracovní kopie zachová celý rám a originál. Konkrétní zdroj dne 14. 10. prošel PNG a odděleným 1s QA v 720p/1080p, původní střihy/jobs shodné. 54 filmových + 18 gate testů a statická brána PASS. Bez p+n. Více projektů kroky 1–2 zůstávají dokončené lokálně; další vývoj krok 3.

- 2026-10-23 20:35 CEST: Lokálně implementované kroky 1–2 zobecnění na více cest/dovolených. Stabilní Trip UUID, volitelné termíny a archivace jako revize; owner katalog, oddělení dat a zachované fronty. Swift 81 PASS, cíleně 57 Python PASS; plná brána 2180 PASS a iOS build PASS. Bez push, nasazení či instalace. Další krok 3: ovládání projektů.

- 2026-10-23 12:34 CEST: Lokální Xcode podpis opravený v a50a9007, živé Camino–MMTX–Camino PASS. Panel p+n lokálně rozlišuje aktuální/pending/blokované/neověřené stavy, čerstvý GitHub a správný cíl; opakování v dalších akcích. 93 cílených testů a JS syntaxe PASS. Commit a p+n celého balíčku Lunou výslovně schválené.

- 2026-10-23 12:22 CEST: Lokální podpis Xcode sjednocený přes ignorovaný LocalSigning.xcconfig; duplicitní tým mimo verzovaný projekt, skupina zachovaná. Debug/Release build settings potvrzují stejný tým a bundle ID. Následuje ověření přepnutí Camino–MMTX a oprava stavů p+n; celé vydání výslovně schválené Lunou.

- 2026-10-23 10:49 CEST: Dokumentace Camina a střižny odpovídá funkčnímu vydání d8d16f1b. Panel Texty a komentáře nasazený přes Lunu (účtenka 4b1ed8c23af048f133e00971d0ad1038, plná brána PASS / 2174 testů, smoke 5/5), HTTP znovu ověřené. Zoom Mílou obecně přijatý. Nové karty/poslechové kopie a Safari čekají na samostatnou funkční přejímku. Aktualizace návodů je samostatný dokumentační checkpoint pro již schválené p+n Lunou.

### Předchozí stavové záznamy (historie)

- 2026-10-23 09:53 CEST: První p+n textů a komentářů zastavila plná brána na jediné zastaralé délce/otisku frontendu (2174 testů, 1 FAIL). Očekávané délka, řádky a SHA-256 složené stránky opravené; cílený kontrakt 1/1 PASS. GitHub zůstal 07109721, nasazení nezačalo; původní účtenka a důkaz zachované. Připravený opravný checkpoint pro nové přesné předání Luně. Safari a nové render větve stále neověřené.

- 2026-10-23 09:16 CEST: Texty a komentáře jsou lokálně implementované ve střižně: přijatý text do titulku nebo samostatné karty, poslech a vložení hlasu k záběru. Statická brána PASS; funkční render, automatické testy a Safari NEOVĚŘENO. Bez push/nasazení a produkčního renderu. Report FILM_TEXT_AUDIO_REPORT.md. Předchozí p+n obou commitů přes Lunu potvrzené; Míla potvrzuje, že zoom funguje a zatím stačí.

- 2026-10-23 08:11 CEST: Zoom fotografie i videa je místně implementovaný: gesto dvěma prsty, skutečná aktuální hodnota a podporované volby 0,5×/1×/2×. Zadní kamera přednostně používá dostupný virtuální víceobjektivový přístroj, náhled začíná na 1×. Limity a měřítko se berou ze zařízení; 2× není slib optického teleobjektivu. Swift 79/79 PASS, arm64 Debug a Release 0.1.0 (20) PASS, nepodepsaná IPA ověřená. Instalace, fyzická přejímka, push a nasazení neprovedené. Další krok: aktualizace stejné aplikace přes SideStore a fyzické foto/video zkoušky podle CAMERA_ZOOM_REPORT.md; případné p+n pouze registrovanou Lunou.

- 2026-10-20 22:23 CEST: Fotografie mají lokálně Otevřít fotografii v nové kartě a nemají renderovaný náhled záběru. Read-only PNG bez EXIF/GPS a bez diskové kopie; správné natočení/ICC, aktuální projekt/soukromí/hash a kontrola po dekódování. Video ovládání zachované. Funkční kód skutečně vytvořila Luna, Adam zkontroloval a převzal; opravil pouze citaci old, testové literály, úklid testserveru a složený frontendový otisk. Ověřit finální účtenku schváleného p+n 92b4b7704c6503fb8b2ed300b600c7f9 a živý audit. Při completed navázat fyzickou přejímkou fotografie v Cockpitu na Macu/iPhonu; p+n slepě neopakovat. Tento Git checkpoint zachycuje stav před vydáním; výsledek publikace/nasazení je v přesné účtence a logs/luna_photo_release_20261020.log.

- 2026-10-20 22:13 CEST: Míla potvrdil funkční opravu osiřelých metadat. Nově požaduje u fotografií Otevřít fotografii a odstranit jejich renderovaný náhled záběru. Vývoj i p+n výslovně Lunou; nejprve zprovoznit širší delegaci. Centrální vývojová role již gpt-6-luna/high, přejímací kontrakt připravený, samotná funkce zatím chybí.

- 2026-10-20 21:23 CEST: Po potvrzení globální brzdy offline odstraněny právě čtyři osiřelé video Asset řádky z 8. října. Míla přenos po metadatech zastavil a videa smazal na telefonu; žádné sessions/účtenky/originály na Macu neexistovaly. Pevný plán, kopie v paměti a metadata snapshot před transakcí, 10 ostatních tabulek, 894 operací, 124 Momentů, identity/kurzor i media DB zachované. Všech 304 originálů / 2 339 685 533 B a 797 filmových souborů SHA-256 shodných. Den 8 validní se 44 médii (24 foto/14 video/6 audio), projekty 6 a 7 validní. Původní služba zdravá, HTTPS 200, katalog OK, konfigurace a síť shodné. Nový projekt ani film nevznikl; další krok znovu uložit den 8 v Cockpitu. Další kontakt iPhonu neověřený. Mazání filmů `84336632` už nasazené přes Lunu a Mílou přijaté; MP4 dnů 6 a 7 má hotové. Log `logs/camino_metadata_cleanup_20261020.log`.

- 2026-10-20 17:51 CEST: Po nasazení `3b129ded` Míla nahlásil nefunkční mazání. Čtecí diagnostika doložila chybné odmítnutí interního hardlinku hotového rendereru; nic se nesmazalo. Místní oprava uznává odkazy jen plně uvnitř vybrané varianty, kontroluje jejich počet před každým unlink a zahrnuje omezený strom pracovních podadresářů. Cizí odkazy a symlinky zůstávají blokované. 42 cílených testů včetně skutečného render → smazání PASS; všech 10 živých variant projde čtecím inventářem, 570 souborů shodných. Plná brána opravy 2 151/2 151 PASS. Oprava bez push/deploye a bez produkčního mazání; další krok samostatné p+n pouze Cockpitu přes Lunu a fyzická přejímka.

- 2026-10-20 17:20 CEST: „Smazat natrvalo“ místně odstraňuje všechny mediální/pracovní pokusy jedné varianty bez koše a kopie. Jen drobný technický záznam brání obnovení starým ID; přerušené mazání lze dokončit. Konkrétní plán a přesná věta globální brzdy, worker a cizí odkazy blokované. Originály, střih a ostatní varianty se zachovají; existující zálohy a ručně stažené kopie jsou mimo tuto akci. 71 cílených a 2 146 plných testů PASS, nový push/deploy není schválený. Předchozí „Moje filmy“ nasazené `96ce7bab`, Míla vytvořil MP4 druhého dne.

- 2026-10-20 10:35 CEST: Místně hotové „Moje filmy“ a volba Mac dne, oddělené projektové revize/zdroje/worker/exporty; výběr v konkrétní kartě. Nový projekt až po potvrzení konečnosti a úplné validaci. 60/60 cílených testů a plná brána 2 137/2 137 PASS. Produkční revize 5, osm JSON a šest hotových výstupů shodných SHA-256; žádný nový produkční projekt/render. Bez push/deploye. Nový fyzický Mac/iPhone retest čeká po samostatném nasazení pouze Cockpitu; P2-F společný vícedenní film až později. Míla přijímá první film/střih, podrobná P2-C/E přejímka není plně doložená.

- 2026-10-19 21:49 CEST: Šifrovaný doplněk živého archivu `20261019_212828-78238a8a` dokončen: 1 587 souborů / 5 078 684 995 B, 4 DB, 304 originálů, filmové projekty a pevný release. Celá souborová obnova do nové soukromé složky, SHA-256, DB a mediální účtenky PASS. Produkce HTTP/HTTPS zdravá; archiv, konfigurace a síť přesně shodné. 34 cílených testů a 2 133 plná brána PASS. Nový recovery program doplněk automaticky zahrnuje; TXT a doplněk kódu na SSD. Předchozí síťová vlastnická účtenka má nesoulad, skutečné HTTPS funguje a síť se neměnila. Nový Mac ani fyzická P2-C/E přejímka tím nejsou ověřené. Kanonický handoff a TVBCP aktualizované.

- 2026-10-15 20:29 CEST — p+n dokončené: přímý náhled a ruční trim v Cockpitu, kód `ff87ee2d`, stamp `ba5bfa185ffd57b9`, nový proces, receipt deployed a smoke 5/5. Nutná PATH oprava se týká jen nového filmového workeru, bez systémových změn. 1941/1941 plná místní brána a 24/24 cílených PASS. Skutečný nový náhled z běžícího Cockpitu 8 763 ms / 1 484 481 B plně dekódovaný/hash PASS; oba původní filmy i nový zdroj HTTP/HTTPS 200/206. Střih revize 1 přesně zachovaný; žádný nový render celého filmu. Archiv všech 300 originálů, 883 operací a 123 Momentů přesně shodný; Camino stále PID 47332 / `f60a33c98fd5`, konfigurace, Serve a flags zachované, Funnel off, owner/anonymous kontrola PASS. Nová GitHub brána ještě může běžet, předchozí `298b6dc2` success. Další krok fyzicky na iPhonu úsek/save/reload/náhled pro P2-C/E; P2-F později. Report `camino/docs/P2CD_EDITOR_MP4_REPORT.md`.

- 2026-10-15 20:26 CEST — `298b6dc2` pushnutý a první Cockpit nasazení ověřené, GitHub brána success a smoke 5/5. Skutečné video odhalilo chybějící FFmpeg/FFprobe ve službovém PATH; úzká oprava mění prostředí pouze nového filmového workeru. 24/24 cílených testů PASS a skutečný worker pod omezeným PATH vytvořil ověřený celý náhled 6 732 ms / 988 097 B. Plná brána 1941/1941 PASS. Archiv 883 operací, všech 300 originálů SHA PASS, služba Camino PID 47332 / `f60a33c98fd5`, konfigurace a síť shodné. Film 6. 10. stále revize 1, dva původní filmy zachované; žádný nový render celého filmu. Dokončit už schválený push/nasazení opravy a živý test nového zdroje. Fyzická iPhone přejímka čeká; report `camino/docs/P2CD_EDITOR_MP4_REPORT.md`.

- 2026-10-15 20:09 CEST — Schválený přímý náhled videa a ruční trim v Cockpitu místně hotové: celé video, seek, tlačítka začátku/konce, přehrání výběru a číselné doladění; nové revize beze změny originálů. 720p odvozeniny v existující soukromé frontě, reuse podle manifestu/zdroje, současné soukromí/hash při každém výdeji. 23/23 cílených testů a Node PASS. Plná brána 1940/1940 PASS. Živý audit 19:58 CEST: přesná shoda archivu 883 operací, 123 Momentů, všech 300 originálů / 2 316 799 213 B SHA-256 PASS, flags false, Serve shodný, Funnel off; Camino stále `f60a33c98fd5`, Cockpit smoke 5/5. Produkční film 6. 10. platný, revize 1, beze změny a bez nového renderu. Nový editor nepushnutý/nenasazený. Další krok samostatně nasadit pouze Cockpit a fyzicky na iPhonu ověřit úsek/save/reload/výsledný náhled; P2-F později. Report `camino/docs/P2CD_EDITOR_MP4_REPORT.md`.

- 2026-10-15 19:40 CEST — Míla po IPA19 potvrzuje „Tak to funguje“ a vrací téma ke střižně. Živý Mac 883 operací/kurzor, jedno audio storno, 123 Momentů a 300 ověřených originálů / 2 316 799 213 B, úplný SHA audit PASS, flags false. Akutní incident přenosu uživatelsky přijatý. Platný film 6. 10., revize 1, 25 záběrů/5 samostatných hlasových nabídek (vypnuté), 200 475 ms; 720p i 1080p HTTP/HTTPS HEAD 200 / Range 206. Číselné in/out a renderovaný dílčí náhled jsou implementované; přímý přehrávač pro označení začátku/konce zatím chybí. Doporučený další krok k rozhodnutí: přímý náhled a ruční trim jednoho videa, pak první vlastní střih/P2-E na 6. 10. Vývoj, render a nasazení se tímto návrhem nezahajují; celé video výchozí, originály/revize zachované. Podrobná Safari přejímka otevřená, P2-F později. Report `camino/docs/P2CD_EDITOR_MP4_REPORT.md`.

- 2026-10-15 17:20 CEST — Po aktuálním potvrzení nasazený pouze Camino server `f60a33c98fd5`, PID 47332. Obě repair features přes owner HTTP/HTTPS PASS; Viewer/den/mapa 200, foto/audio/video Range 206, anonymní 401. Před/po přesně shodných 878 operací/kurzor, 123 Momentů, identity/tripy a všech 264 originálů / 2 068 743 342 B se shodnými SHA-256; všechny řádky čtyř DB a ověřené snapshoty shodné, původní konfigurace zachovaná. Cockpit zůstal PID 9218 / `118d4c6208030edb`, smoke 5/5; Serve shodný, Funnel off. IPA19 create-only v iCloud Dokumentech, upload a plný hash PASS; původní IPA18 zachovaný, nový push neprovedený. Karta schvalování vyčištěná. Další krok ruční SideStore aktualizace stejného Camina bez odinstalování, staré záznamy a jeden sync; skutečný tombstone klient ověří sám, bez něj storno odmítne. Plná brána 1936/1936 a Swift 74/74 PASS; telefonní přejímka otevřená. Report `camino/docs/AUDIO_LAYOUT_REJECTION_INCIDENT_20261015.md`.

- 2026-10-15 17:11 CEST — Nová blokace 879: `create_audio_layout`, HTTP 404, chybějící audio manifest; nejde o včerejší title operaci. Živý archiv 878 operací/kurzor, 123 Momentů a všech 264 originálů / 2 068 743 342 B PASS, flags false. Zopakováno na smazané audio session: potlačený zdroj přežije v osiřelém layoutu; staré potlačení navíc nesmělo zahodit přidělenou obálku. Místní prevence a explicitní storno vyžadují skutečné 404, lokální odpovídající tombstone a čerstvý serverový důkaz; původní paket/tombstone se ukládají, server původní layout a vazby znovu validuje. Schéma 3, žádné vytvořené zdroje/revize či mazání. Swift 74/74, 24 cílených API testů, kompatibilita starého serveru, import a arm64 build19/CRC PASS. Plná brána viz report. IPA19 stejné identity připravený v private stagingu; nový server, iCloud dodání a telefonní přejímka čekají na konkrétní potvrzení. Skutečné dnešní smazání Mílou zatím nepotvrzené, žádné automatické storno bez tombstonu. Film odložený. Report `camino/docs/AUDIO_LAYOUT_REJECTION_INCIDENT_20261015.md`.

- 2026-10-14 20:18 CEST — Míla po IPA18 potvrzuje „funguje ok“ a zadal p+n. Mac přijal dalších 27 operací, jedno storno smazaného názvu a 30 médií: 767 operací/kurzor, 103 Momentů, 264 ověřených originálů / 2 068 743 342 B, úplný SHA-256 audit PASS. Starých 740 paketů a 234 mediálních účtenek přesně zachované; server/epocha/zařízení a tripy shodné, flags false. Camino dál `d5d19b4b9ddd`, PID 7951, owner HTTP/HTTPS repair feature PASS; Cockpit aktuálně PID 9218 / `118d4c6208030edb` odpovídá zdrojům, smoke 5/5; Serve shodný, Funnel off. Akutní incident uživatelsky přijatý jako vyřešený; podrobné retesty jednotlivých telefonních funkcí nejsou obecnou odpovědí doložené. Schválená publikace git-safe dávky, běžící oprava nepotřebuje nové přepnutí. Film/editor podle dalšího pokynu. Report `camino/docs/METADATA_REJECTION_INCIDENT_20261014.md`.

- 2026-10-14 18:57 CEST — Po aktuálním potvrzení je opravný server `d5d19b4b9ddd` nasazený, PID 7951, repair feature přes owner HTTP/HTTPS PASS. Všechny řádky metadata/auth/media/readers DB, identity/tripy, 740 operací/kurzor 740, 103 Momentů a všech 234 originálů / 1 870 503 746 B se shodnými SHA-256 zachované; čtyři ověřené snapshoty a původní konfigurace uchované. Viewer/mapa 200, foto/audio/video Range 206, anonymní 401. IPA18 `Camino-SyncRepair-18-20261014-r2-unsigned.ipa` create-only v iCloud Dokumentech; macOS potvrzuje dokončený upload bez chyby, kopie i soukromé náhradní HTTPS stažení mají shodný SHA-256. Cockpit PID 35526 / `4f1f0c17ac72659f`, smoke 5/5; Serve shodný, Funnel off. Karta schvalování vyčištěná. GitHub push neproběhl. Další krok: SideStore aktualizace původního Camina bez odinstalování, kontrola starých záznamů a jeden sync. Podpis/import a skutečné dokončení metadat/médií čekají na fyzickou přejímku; film odložený. Report `camino/docs/METADATA_REJECTION_INCIDENT_20261014.md`.

- 2026-10-14 18:41 CEST — Míla potvrdil opakované přejmenování/smazání; skutečné Swift obálky zopakovaly živou chybu 422. Místně připravené vymezené storno zachovává původní odmítnutou obálku, přijatou historii, pořadí i revize. Klient vyžaduje místní tombstone a čerstvý důkaz ne-přijetí; server původní obálku znovu validuje a dovolí jen globálně chybějící Asset. Schéma 3, codec, originály a model telefonu nezměněné. Swift 68/68, 52 cílených testů, izolovaný import a arm64 IPA/CRC PASS; závěrečná plná brána 1925/1925 PASS. Oprava a chráněné stažení nejsou nasazené. IPA 0.1.0 (18), stejné bundle ID, nepodepsaný pro SideStore: `Camino-SyncRepair-18-20261014-r2-unsigned.ipa`, 1247937 B, SHA-256 `42c964f9579fe09663632dbafc7a2dfc85e6e8d6424f2c9a7f04fef07ec64f51`. Dřívější potvrzení bylo jen diagnostika; nový server/staging vyžaduje konkrétní potvrzení, pak fyzický import do stejné aplikace a sync. Report `camino/docs/METADATA_REJECTION_INCIDENT_20261014.md`.

- 2026-10-14 18:01 CEST — Odmítnutí zachycené: operace 741, HTTP 422 `invalid_request`, změna názvu přílohy; server nemůže ověřit cílovou fotografii/video u daného Momentu. Přenos zůstává zastavený. Zjistit, zda před selháním proběhlo přejmenování nebo smazání přílohy; příčina chybějící vazby ještě není prokázaná. Čtení kódu ukazuje riziko: smazaná příloha se vyřadí z deklarací, ale její stará operace názvu u ponechaného Momentu zůstává. Žádný reset ani obejití kontroly. Po odpovědi Míly o přejmenování/smazání rozlišit chybějící deklaraci, smazaný cíl či nesprávnou vazbu a připravit cílenou opravu bez ztráty dat. Další pokus synchronizace nyní není potřeba.

- 2026-10-14 17:55 CEST — Po přesném potvrzení globální brzdy je diagnostika `e815ae75dc38` nasazená pouze do Camino služby, PID 75891. Živé owner HTTP/HTTPS, Viewer/mapa 200, foto/audio/video Range 206 a anonymní Viewer 401 PASS. Čtyři ověřené DB snapshoty a původní konfigurace zachované. Archiv před/po přesně shodný: 740 operací, kurzor 740, 103 Momentů a všech 234 ověřených originálů / 1 870 503 746 B, identity i tripy shodné. Cockpit nadále PID 35526 / `4f1f0c17ac72659f`, smoke 5/5; Serve shodný, Funnel off. Telefon, pravidla přijímání a síť se neměnily. Přenos není opravený, konkrétní odmítnutí zatím nezachycené; další krok jeden telefonní sync. Report `camino/docs/METADATA_REJECTION_INCIDENT_20261014.md`.

- 2026-10-14 17:26 CEST — Míla hlásí zastavení přenosu u „Odesílám metadata“ a odmítnutí Macem; film odložený. Živá služba a owner HTTP/HTTPS 200, integrita SQLite i všech 234 ověřených originálů / 1 870 503 746 B PASS; 740 přijatých operací, kurzor 740, 103 Momentů, flags false, žádný konfliktní kandidát. Konkrétní důvod neznámý, dosavadní server ho neloguje. Připravená bezpečná diagnostika je místní, nenasazená; 17 cílených testů, plná brána 1909/1909 a sedm samostatných nových testů PASS, izolovaný import PASS. Přenos není označený za opravený. Nasazení pouze Camino služby po aktuálním samostatném potvrzení a globální brzdě; poté jeden telefonní pokus. Žádný reset/párování/instalace či změna archivu, Cockpitu nebo sítě. Report `camino/docs/METADATA_REJECTION_INCIDENT_20261014.md`.

- 2026-10-13 18:11 CEST — Video se zvukem podle Míly opět běží i se zapnutým Bluetooth. Tiché video a Komentář fungují; povolení mikrofonu bylo zapnuté. Pracovní hypotéza je dočasně zaseknutá příprava zvuku, přesný spouštěč není prokázaný. Uložení a slyšitelný zvuk posledního klipu potvrdit. Žádná aktualizace, instalace nebo změna služby; pouze diagnostika. Report `camino/docs/VIDEO_AUDIO_INCIDENT_20261013.md`.

- 2026-10-12 20:14 CEST — Míla 12. 10. hodnotí první skutečný film „na první dobrou ok“ a strukturu editoru dobře. Ovládání vyzkouší 13. 10.; není hlášená chyba vyžadující dnešní opravu.
  Další krok: 13. 10. ověřit ovládání: změnit pořadí dvou záběrů a délku jedné fotky, vyčkat uložení, obnovit stránku a přehrát dílčí náhled. PASS: pořadí i délka zůstanou uložené a náhled odpovídá střihu.

- 2026-10-12 19:47 CEST — Po potvrzení „ok p+n cockpit“ je `7c9547fc` na GitHubu
  a nasazený pouze Cockpit (PID 35526, otisk `4f1f0c17ac72659f`, smoke 5/5).
  Film Camino nabízí editor a existující 720p/1080p filmy revize 1 (~3:20);
  žádný nový render. Root/editor HTTP/HTTPS 200, oba MP4 HEAD 200 / Range
  206, celý HTTPS finální soubor má shodný SHA-256. Camino nadále
  `e95568b7999e`, PID 67017; archiv všech 216 originálů, identity i síť
  přesně shodné. Plná místní brána 1907 testů OK. [GitHub brána 38285925799](https://github.com/Belisarius-Mila/PythonMF/actions/runs/38285925799) nasazeného `7c9547fc` má success: 1907 testů OK, 13 podmíněně přeskočených, 203,452 s. Skutečné render testy a všech 19 editor testů prošly místně bez přeskočení.
  P2-E fyzické ovládání a celý lidský poslech čekají.

- 2026-10-12 19:21 CEST — Na pokyn „Pokračuj editorem a mp4“ je lokální editor,
  neměnné revize, soukromá trvalá fronta, dílčí náhled a hotové skutečné
  720p/1080p MP4 dne 6. 10. Oba profily revize 1: 25 záběrů, 6014 snímků,
  video 200 465 ms / audio 200 466 ms; náhled 25 617 860 B / 135,034 s,
  finále 115 011 021 B / 181,017 s. Všech 25 záběrů náhledu vizuálně
  ověřeno, celé soubory dekódované. HTTP editor 200 a MP4 Range 206 / HEAD
  200. Archiv všech 216 originálů přesně zachovaný; Camino, telefon a síť
  beze změny. 19/19 cílených testů, plná brána 1907/1907 PASS; nový push/nasazení nejsou
  potvrzené. Fyzický Safari/iPhone editor a celý lidský poslech čekají.
  Report `camino/docs/P2CD_EDITOR_MP4_REPORT.md`.

- 2026-10-12 18:19 CEST — Míla schválil „p+n“. Přesný `2e60f8db` je na GitHubu,
  nasazený pouze Cockpit: nový PID 98814, otisk `59ae89a955a402c4`, účtenka
  `deployed`, smoke 5/5. Film Camino vrací přes loopback i soukromé HTTPS
  validní skutečný projekt 30 zdrojů / 25 obrazových položek / 5 audio voleb.
  Archiv před/po přesně shodný včetně všech 216 originálů; Camino nadále
  `e95568b7999e`, PID 67017, telefon a síť beze změny. Owner/Viewer/mapa
  200, foto/audio/video Range 206, anonymní 401 a owner-only zdroj 404.
  Plná místní brána 1888/1888 PASS; GitHub kontrola nasazeného `2e60f8db` má success (`38276225453`).
  Vizuální UI klik není ověřený; editor/render zůstávají další samostatné kroky.

- 2026-10-12 17:58 CEST — Míla potvrdil konečnost Mac dat 6. 10. a zadal projekt
  z této sady v Cockpitu, bez nového telefonního uzavření. Skutečný projekt
  je uložený odděleně od archivu: 11 foto, 14 celých videí, 5 zvukových
  voleb, 25 obrazových položek, 200 475 ms. Původ `owner_confirmed_mac`
  neobsahuje fingovanou telefonní frontu. Read-only SQLite a SHA-256 audit
  prokázaly přesně shodný archiv: 624 operací, 82 Momentů a 216 originálů.
  Nový Cockpit přehled je lokální; 12/12 nových a 82/82 souvisejících testů
  i HTTP náhled PASS, plná brána 1888/1888 PASS. Push/nasazení Cockpitu tohoto kroku
  čekají na samostatné potvrzení. Camino služba i telefon zůstaly beze změny.

- GitHub kontrolní prostředí je opravené: běh `38266173656` pro
  `31927650` má success (1876 testů OK, 10 podmíněně přeskočených).
  Čerstvá místní plná brána 1876/1876 PASS. Runner macOS 15/Xcode 26.3
  vybírá Apple Git 2.50.1 s ověřeným `--attr-source` a instaluje kořenové
  i serverové závislosti. Běžící Camino se kvůli opravě CI znovu nenasazuje.

- 2026-10-12 16:45 CEST — GitHub přihlášení obnoveno a schválené p+n dokončené
  po přesném potvrzení globální brzdy. Server běží z `e95568b7999e`, soukromé
  API hlásí `film_closed_day_v1`. Čerstvých 71/71 testů, izolovaný import,
  HTTP/HTTPS, Viewer/mapa a mediální 206 prošly; Cockpit smoke 5/5.
  Archiv přesně zachovaný: 624 operací, 82 Momentů, 216 originálů,
  1 673 901 399 B se shodnými SHA-256, identitou, epochou a kurzorem.
  Stejné schéma 3, závislosti i kód přenosů/obnovy/Vieweru; čtyři DB snapshoty
  a původní konfigurace zachované, Serve beze změny a Funnel off.
  Míla oznámil běžnou funkčnost po znovunačtení posledního buildu; dnešní krok
  telefon neměnil a jeho verze/P2-B UI nejsou doložené. Skutečný den 6. 10.
  čeká na explicitní čerstvý důkaz telefonu, P2-A/MAC1 čeká na fyzický poslech.
  GitHub CLI používá místní přihlašovací soubor s ověřenými soukromými právy;
  bez tajemství v Gitu. Report: `camino/docs/P2B_CLOSED_DAY_REPORT.md`.

- 2026-10-11 18:10 CEST — GitHub device kód vypršel bez potvrzení.
  Push a nasazení P2-B neproběhly, stará služba a Serve zůstaly beze
  změny. Lokální kód a ověření jsou zachované; po nové autentizaci lze
  pokračovat přesným fast-forward pushem a řízeným upgradem. Karta čekání
  v Cockpitu je vyčištěná.

- 2026-10-11 18:03 CEST — Míla schválil P2-B push a řízené nasazení.
  Doplněné soubory filmového modulu do serverového releasu jsou v lokálním
  `2fada468`; plná brána 1876/1876 a izolovaný import releasu PASS. Audit
  potvrdil čistý fast-forward pěti commitů. HTTPS push blokuje Keychain
  `-25308`, uložené `gh` přihlášení je neplatné a SSH autentizace neprošla;
  čeká se na Mílovo potvrzení GitHub device loginu na iPhonu. Server zatím
  běží na starém releasu bez P2-B. Před změnou archiv obsahoval 578 operací,
  75 Momentů a 202 ověřených médií. Podrobnosti v P2-B reportu.

- 2026-10-11 17:46 CEST — P2-B kód je v lokálním commitu `cde61193`, čistý
  `main` je tři commity před `origin/main`; Human–Adam a Knihovna jsou čistě
  zarovnané. Plná brána 1876/1876 a iOS Simulator build PASS. Podepsaný
  Release build 17 selhal při CodeSign kvůli nedostupnému login Keychain.
  Nepodepsaný iPhoneOS IPA build 17 je lokálně připravený a ZIP/binárka
  ověřené; SideStore podpis a fyzická instalace jsou NEOVĚŘENÉ. Žádný
  push, nasazení, distribuce ani uzavření skutečného dne neproběhly.

- 2026-10-11 17:31 CEST — Míla zahájil P2-B pro 6. 10. 2026 a potvrdil,
  že data prvního dne jsou na Macu kompletní. Redigovaný read-only audit
  potvrdil 11 Momentů a 34 ověřených originálů; 30 příloh je `diary`,
  4 audio ze 3 `owner_only` Úvah jsou mimo film. Lokální P2-B implementace
  přidává explicitní iPhone důkaz a create-only soukromý projekt s úplnými
  videi; syntetický HTTP test, iOS Simulator build a plná brána 1876/1876
  prošly. Skutečný projekt dne ještě nevznikl: nový server není nasazený,
  nová aplikace není na iPhonu
  a její čerstvý inventář chybí. P2-A/MAC1 zůstává otevřené. Push, nasazení
  a instalace P2-B nebyly autorizované. Podrobnosti jsou v
  `camino/docs/P2B_CLOSED_DAY_REPORT.md`.

- 2026-10-11 17:16 CEST — Míla po přehrání opraveného filmu přes Cockpit na
  iPhonu oznámil **P2-A/IPHONE1 PASS**. Předchozí chybná verze tím není
  zpětně přijata. P2-A/MAC1 vyžaduje samostatné fyzické přehrání celého
  22s finále se zvukem po dostupnosti Macu. P2-A jako celek zatím není
  přijaté; navázání P2-B čeká na oba fyzické výsledky.

- 2026-10-11 17:10 CEST — Opravený běh `run-112rz9am` z commitu `1208ea21`
  je na GitHubu i v běžícím Cockpitu. Publikační brána 1868/1868 PASS,
  řízené nasazení `deployed`, nový PID a smoke 5/5. Tailnet HTTPS stránka
  vrací 200, nové MP4 podporuje 206 `video/mp4`; celé finále 4 728 960 B
  má stejný SHA-256 jako místní soubor:
  `abb68af56188dea97e40e0eb54fe3f85626d262309a12ffb4437591c10142e1d`.
  P2-A/IPHONE1 vyžaduje nový fyzický poslech celých 22 s; P2-A/MAC1 čeká.

- 2026-10-11 16:35 CEST — Míla při přehrání původního filmu v Cockpitu slyšel
  namluvenou kontrolní instrukci a další obraz po řeči. Audit projektu potvrdil,
  že komentář končil v 12,775 s z 22 s. P2-A/IPHONE1 proto není PASS.
  Opravený syntetický běh `run-112rz9am` má přirozenou závěrečnou větu
  „Šťastnou cestu.“, hlas do 21,000 s a jednu sekundu závěrečného obrazu.
  Finále 4 728 960 B, SHA-256
  `abb68af56188dea97e40e0eb54fe3f85626d262309a12ffb4437591c10142e1d`;
  16/16 filmových testů a plná brána 1868/1868 PASS, úplné dekódování a
  vizuální kontrola závěru. Nová verze je zatím jen lokální, starý film je
  stále nasazený. Po pushi a řízeném nasazení musí Míla provést nové
  P2-A/IPHONE1. MAC1 čeká.

- 2026-10-11 16:17 CEST — Přímý vstup Film P2-A a vestavěný přehrávač byly
  pushnuté a řízeně nasazené do Cockpitu. Plná brána 1867/1867 PASS,
  nasazení `deployed` a smoke 5/5. Tailnet HTTPS stránka obsahuje nový vstup;
  finální syntetické MP4 vrací HTTP 206 `video/mp4`, celé má 4 723 927 B
  a shodný SHA-256. První přímý Safari odkaz Mílovi hlásil chybu neznámého
  znění; P2-A/IPHONE1 musí fyzicky ověřit nové otevření v Cockpitu i zvuk.
  P2-A/MAC1 zůstává po návratu k Macu. P2-A ještě není plně přijaté.

- 2026-10-11 16:05 CEST — Míla oznámil Safari chybu při přímém odkazu a
  upřesnil, že film chce spustit přes Cockpit. Přímý vstup Film P2-A v horní
  liště s vestavěným HTML5 přehrávačem je lokálně hotový; používá již
  nasazenou allowlistovanou cestu k finálnímu syntetickému MP4. Frontend/server
  cíleně 22/22 PASS. Nové UI tehdy čekalo na c+p+n a fyzické P2-A/IPHONE1; přesná
  příčina Safari chyby zůstává neznámá. Mac přejímka zůstává později.

- 2026-10-11 15:45 CEST — Míla schválil c+p+n pro syntetický film P2-A
  a úzce omezený Cockpit náhled. Dva vývojové commity byly pushnuté,
  Cockpit řízeně nasazený a ověřený (`deployed`, smoke 5/5). Tailnet HTTPS
  stránka i celé finální MP4 fungují; video podporuje HTTP 206 a vzdálený
  SHA-256 souhlasí s místním výstupem. Závěrečný dokumentační checkpoint
  doplňuje kanonický stav. Fyzické P2-A/IPHONE1 je další krok; P2-A/MAC1
  čeká na návrat k Macu. Žádné lidské PASS zatím není.

- 2026-10-11 15:20 CEST — Míla je na Caminu a Mac je fyzicky nedostupný.
  Pro první přehrání se připravuje úzce omezený náhled syntetického filmu
  přes tailnet Cockpit: jedna stránka a dvě konkrétní MP4, HTTP byte ranges
  pro Safari. Lokální test modulu serveru 4/4 a plná brána 1867/1867 PASS. Nová cesta zatím není
  pushnutá ani nasazená; živý odkaz a přehrání na iPhonu jsou NEOVĚŘENO.
  Po nasazení je nejbližším fyzickým checkpointem P2-A/IPHONE1, P2-A/MAC1
  zůstává na návrat k Macu. Plná přejímka P2-A vyžaduje oba výsledky.

- 2026-10-10 22:38 CEST — P2-A implementované lokálně: uložená syntetická
  časová osa, video 720p/1080p, české titulky, hlas přes střihy a měření.
  15/15 cílených testů a plná Cockpit brána 1865/1865 PASS; celé MP4
  dekódované, obraz vizuálně ověřený.
  22s film: náhled 4,221 s, finále 12,490 s; špička celého běhu cca 9,9 MiB
  alokovaně. Report: `camino/docs/P2A_FILM_REPORT.md` (577 řádků aplikace,
  213 testů, 19 integrace). Běh `run-xip7fnef` je jen syntetický, bez archivu.
  HDR odmítnuté, skutečný autorův hlas ani browser/iPhone přehrání neověřené.
  Další krok P2-A/MAC1, potom P2-A/IPHONE1; P2-A ještě není plně přijaté.
  Nový vývojový krok bez push/deploy; předchozí dokumentační `0cbfd5ea`
  je na GitHubu a byl živě nasazený se smoke 5/5, neobsahoval P2-A kód.

- 2026-10-10 22:15 CEST — Míla schválil sedm upřesnění filmové dílny a p+n
  celého čekajícího balíčku. Podrobný závazný dodatek je v posledním záznamu
  TVBCP: automaticky chráněné ruční úpravy a samostatné varianty, pravidla
  souběhu zvuku, ruční výběr úseku hlasu, všechny povolené položky dne,
  shodný střih náhledu a finále plus krátký náhled, vědomé uzavření vstupů
  a opakování exportu od začátku. P2-A má změřit čas a diskové nároky.
  Starší rozporné návrhy jsou tím nahrazené. Filmová implementace ani práce
  s reálnými médii se nezahajují; p+n ověří samostatné živé audity.

- 2026-10-10 21:31 CEST — Podrobný plán filmové dílny je uložen v kanonickém
  TVBCP (P2-A až P2-F). Závazná Mílova upřesnění: nabízet celá videa,
  zkracovat jen ručně; film začíná až z konečných uzavřených dat a metadat
  přijatých na Macu, nic na telefonu nečeká ani se nepřenáší. Orientační
  stopáž neopravňuje k automatickému krácení videa nebo hlasu. Ověřitelné
  uzavření vstupů je navržená funkce P2-B, nikoli hotový provozní důkaz.
  Uložení návrhu není pokyn k implementaci nebo nasazení. Další vývojový
  krok po zadání: P2-A se syntetickým filmem a uloženou časovou osou.

- 2026-10-04 večer — Míla výslovně autorizoval p+n celého čekajícího
  balíčku a ukončení dne. Camino server již prokazatelně běží na
  16de4d0b7973 s trip_title_v1; IPA build 16 je připraven, fyzická instalace
  a přejmenování na telefonu čekají. Publikační krok zahrnuje audit přesného
  rozsahu, plnou večerní bránu, GitHub push a řízený Cockpit restart se smoke.
  Tento zápis je předpublikační; konečný výsledek a přesný head dokládají
  soukromé pn_20261004 účtenky a registrovaný živý deploy audit. Bez dalšího
  vývoje; při pokračování nejprve ověřit stav instalace buildu 16 u Míly.

- 2026-10-04 23:33 WEST — Nasazení a build 16 dokončeny. Po opravě kontroly
  prázdných cest proběhlo registrované stop/upgrade/start na release
  16de4d0b79738d1d3aec46445d53ee401516e3b5. Snapshoty a porovnání archivu
  PASS, všechny cesty, originály, serverová identita, epoch a přístupy
  zachovány. Živý HTTPS audit: trip_title_v1 přítomno, owner 200, Viewer
  Jana 200, anonym 401, služba running a grant true, exports_blocked=false
  a reconciliation_required=false. Síťová konfigurace se neměnila.
  Camino-16-20261004.ipa je v Downloads, 1 258 019 B, SHA-256
  b41390c6eabc88671cc285fd27646a52ab31617bf7aeb063e9ee4e0998929f3e.
  Build 0.1.0 (16) ze stejných iOS zdrojů jako 4ecd21f9, stejné bundle ID,
  application-identifier i tým jako build 15; strict codesign/ZIP/reopen PASS.
  Profil do 11. 10. 22:09 UTC. Plná brána opravy nasazení 1850/1850 PASS.
  Soukromé účtenky v data/private/camino_installation; bez GitHub push.
  Další krok: uživatel aktualizuje přes SideStore a v původní cestě zvolí
  Nabídka → Cesty → Upravit název cesty → Uložit. Ověřit zachované Momenty,
  nový název a jeho přenos do Vieweru. Telefon se neinstaloval nástrojem;
  fyzické a vizuální potvrzení buildu 16 NEOVĚŘENO. Novou cestu nezakládat.

- 2026-10-04 — Míla autorizoval nasazení serveru a nový build. První řízený
  upgrade se bezpečně zastavil před releasem: historická kontrola odmítala
  další prázdné Trip záznamy. Původní služba znovu spuštěna a HTTPS owner,
  Viewer Jana/anonym ověřeny 200/200/401. Zjištěné 3 cesty mají Momenty jen
  v jedné, výslovně zvolené v konfiguraci. Oprava zachová všechny cesty,
  povolí jejich prázdnou kostru pouze s platným explicitním výběrem a
  porovná jejich počet i přesný otisk; cizí obsah nebo nejasný výběr odmítá.
  Cílené testy služby 25/25, plná brána 1850/1850 a rychlá statická kontrola PASS.
  Build Camino 0.1.0 (16) z iOS zdrojů 4ecd21f9 je podepsán a zabalen
  v Downloads jako Camino-16-20261004.ipa, 1 258 019 B. Strict codesign
  před/po ZIP roundtrip, CRC, bundle a verze PASS; profil do 11. 10. 22:09 UTC.
  Telefon nebyl instalován ani přejmenován. Bez GitHub push. Další krok:
  po bráně nasadit opravu a trip_title_v1, pak fyzická aktualizace přes
  SideStore a přejmenování původní cesty. Vizuální a fyzická přejímka čeká.

- 2026-10-04 — Lokálně doplněno přejmenování stávající cesty a nové záhlaví
  „Caminos de descubrimiento“ na jednom řádku menším písmem. Pod ním Camino,
  aktuální název a datum. Nabídka → Cesty → Upravit název cesty nabídne u
  výchozí Zkoušky Camino de Santiago a vypnutí testovacího označení; změna
  nastane až po Uložit. Stejné Trip ID, Momenty, média, kapitoly a soukromí.
  Nové názvy jsou samostatné revize set_trip_title; původní create_trip,
  přesné přenosové obálky a verified média se nepřepisují. Bez migrace schémat:
  iOS SettingRecord, server accepted_operations. Viewer převezme poslední
  přijatý název po kontrole oprávnění, zachová URL, přístup a mapové body.
  Ověření: SwiftPM 64/64, server/Viewer 34/34 a 6 skutečných Swift obálek
  přes Python API včetně retry/reopen PASS; generic iOS build PASS.
  Plná projektová brána 1849/1849 a rychlá statická kontrola PASS.
  Simulátorový UI test je připraven a sestaven, ale testovací runtime
  nedokončil start; běhy ukončeny, ani jeden testovací případ neproběhl.
  Ani restart simulátoru nepomohl; vizuální a fyzická přejímka NEOVĚŘENO.
  Bez push, nasazení, instalačního IPA a změny živých dat. Další krok:
  po autorizaci nasadit nejprve server s trip_title_v1, pak nový iPhone build
  přes SideStore a fyzicky ověřit přejmenování a Viewer. Starý server novou
  operaci nepřijme; čekající název do upgradu blokuje přenosovou frontu.
  Viz camino/docs/TRIP_TITLES.md. Fyzická přejímka této změny NEOVĚŘENO.

- 2026-10-03 21:23 WEST — Míla fyzicky potvrdil vložení 14s videa z Fotek do okamžiku
  a jeho úspěšný přenos. Základní import + přenos videa PASS podle uživatele;
  nejde o plošnou přejímku HEIC, iCloudu, dlouhých videí, zvuku nebo orientace.
  Následně výslovně zadal p+n celé čekající Camino dávky. Zdrojový serverový
  kód se od již nasazené opravy 5e6fba7a nezměnil; nová funkce je v iOS.
  Publikační postup: audit celé dávky, plná brána, push přesného main,
  zarovnání čistých profilů a řízené nasazení Cockpitu s živým smoke 5/5.
  Skutečný výsledek konkrétního nasazení dokládá živý deploy audit a soukromá
  deployment účtenka; tento předpublikační zápis jej nepředjímá.
  Další uživatelský krok: běžné používání; při příležitosti jeden HEIC snímek.

- 2026-10-03 21:06 WEST — Na Mílův pokyn vytvořen podepsaný Camino 0.1.0 (15)
  z commitu `73085f17` s importem z Fotek. IPA `Camino-15-20261003.ipa`
  v Downloads, 1 229 377 B; strict codesign před zabalením i po rozbalení,
  ZIP CRC a bundle/build kontrola PASS. SHA-256
  `d8e4b5a40d09cb00e5e35e34f5a21123f2cc50cffc1d48c715bff78eaf508f6b`.
  Použit stávající vývojový profil, platný do 4. 10. 16:07 UTC; pro nový
  týdenní podpis použít SideStore. Stejné bundle ID, bez odinstalace a bez
  Append Team ID. Telefon ani běžící služby nebyly změněny, GitHub bez push.
  Další krok: import IPA přes SideStore a jeden fyzický test HEIC do okamžiku.
  Picker/iCloud a end-to-end přenos nově importovaného média stále NEOVĚŘENO.

- 2026-10-03 21:02 WEST — Na výslovný požadavek Míly doplněn iOS výběr fotografie/video
  z Fotek do existujícího okamžiku. Tlačítko je nahoře v menu; výběr po jednom,
  stav načítání a zrušení čekání na iCloud. Příprava/hashování mimo hlavní
  vlákno, video file-backed; datum/GPS/kapitola/soukromí parentu zachovány.
  JPEG byte-for-byte, HEIC/PNG → JPEG s orientací; Live Photo staticky,
  video MOV passthrough včetně zvuku, tiché video není chybně partial.
  Zdroj ve Fotkách zůstává. Původ photo_picker v existujícím SettingRecord
  bez migrace DB/journalu; serverový kontrakt už tento původ podporuje.
  Příprava před trvalým záměrem, kontrola kapacity a obnovitelný přesun;
  odmítnutý vstup/zrušení před záměrem nevytvoří prázdný Moment. Reopen
  importu zachovává původ; obnova hotového videa nevytváří duplicitu/partial.
  SwiftPM 63/63, po poslední úpravě rezervy cíleně 14/14, generic iOS build
  PASS. Plná projektová brána 1847/1847 a rychlá statická kontrola PASS.
  Bez instalace na iPhone, zásahu do služby/živých dat a GitHub push.
  Další krok: podepsaný build pro SideStore a jeden fyzický test HEIC;
  skutečný picker/iCloud, větší a ozvučené video i end-to-end importovaný
  přenos jsou NEOVĚŘENO. Viz `camino/docs/PHOTO_LIBRARY_IMPORT.md`.

- 2026-10-03 20:39 WEST — Po konkrétním schválení a přesné globální brzdě dokončen
  selektivní fyzický úklid 3 Momentů z ČR, 2. 10. v 12:08, 17:37 a 20:24
  českého času (2 fotografie, 1 video). Před zásahem souhlasil inventář
  telefonu/serveru, všechny cílové ID a SHA-256; nebyl žádný další živý Moment.
  Na iPhonu použito existující deleteMoment přes běžící aplikaci, zachovány
  tombstones; smazány 3 originály + 1 přesně ověřená cache přenosu. Z journalu
  odstraněny pouze 3 verified media položky, které by jinak při obnově
  vyžadovaly již smazané soubory. Všech 19 accepted metadata položek zůstalo
  byte-for-byte stejné; journal nebyl resetován ani zvenčí přepisován.
  Na Macu při registrovaném stop odstraněny jen cílové projekční/media řádky,
  13 souborů (originály, upload kopie, Viewer odvozeniny/manifesty) a 9 jejich
  prázdných adresářů. Odstraněno 21 434 394 logických B; měřený přírůstek
  volného místa při zásahu 21 528 576 B (obsazení svazku může ovlivnit jiné I/O).
  Konfigurace, owner/reader credentials, server ID, epoch, writer ID, cursor 19,
  Trip/Day struktura a Viewer grant zachovány. Původní synchronizační metadata
  a potvrzení zůstávají dle dohody; nejde o úplný výmaz veškeré historie.
  Zkoušky na soukromých kopiích: native iOS CoreData deletion/reopen PASS,
  přesný retry bez vzkříšení PASS, další Moment s navazující sekvencí PASS,
  klient/server complete_recovery PASS. Live: SQLite/FK obou DB PASS,
  registrovaný restart/status running+grant true, HTTPS owner 200 bez blokace,
  Viewer Jana 200/anonym 401, mapa bez českých bodů, 4/4 staré Viewer media
  URL 404. iPhone po obnovení přenosů navázal nový kontakt, paused=false,
  reconciliation=false, 19 accepted metadat/0 médií, originály/cílová cache
  read-backem nepřítomné. Debugger odpojen, aplikace běží. Dočasná auditní
  mediální kopie také smazána. Bez změny kódu, podpisu, tokenů nebo GitHub push.
  Další krok: pořídit první portugalský Moment a potvrdit jeho skutečný přenos;
  syntetický záznam byl vytvořen pouze ve zkušební kopii, nikoli v ostrém deníku.

- 2026-10-02 21:16 CEST — Na Mílův výslovný požadavek obnoven privátní Viewer pro Janu.
  Příčina 404: po resetu chyběl Viewer grant; registrovaný status jej potvrdil
  jako false. Během řízeného zastavení vzniklo nové náhodné čitelné heslo
  ze slov pro oddělený reader účet jana; tajemství pouze v privátním runtime.
  Registrované enable-viewer/start prošly, bez změny owner přístupu iPhonu
  a bez změny Tailscale tras. HTTPS s ověřením certifikátu: anonymní Viewer
  401, Jana /viewer/ 200, mapa 200, owner /api/v1/state 200. Přístup z telefonu
  novým heslem ještě musí potvrdit Míla. Heslo předáno pouze schránkou Macu;
  staré heslo uložené v prohlížeči je potřeba nahradit. GitHub bez odeslání.

- 2026-10-02 17:35 CEST — Obnoven skutečný přenos iPhone → Mac po resetu. Debugger na
  telefonu prokázal NSCocoaErrorDomain 513 / POSIX EACCES při atomickém zápisu
  journalu: adresář Sync vlastnil root (0755), aplikace běží jako mobile.
  Původní adresář byl zachován jako místní servisní kopie; aplikace vytvořila
  vlastní Sync a bezpečně uložila platnou frontu. Následný HTTP 401 prokázal
  další blokátor: neplatný uložený token. Aktuální Mac token byl bezpečně
  uložen do iOS Keychain, bez zveřejnění. Mac přijal 1 nový Moment a ověřil
  1 fotografii; journal má 15 accepted metadat, 1 verified médium, cursor 15,
  žádnou čekající položku. Historická prázdná Trip/Day kostra není obsah.
  Konfigurace služby odkazovala na již odstraněný Trip; přesměrována na
  jedinou cestu s přijatým Momentem, původní config zachován. Řízený restart
  služby i nový start aplikace prošly; ověřené HTTPS 200/cursor 15/flags false,
  registrovaný service status running/owned true. Viewer grant zůstává false.
  Build 0.1.0 (14) rozlišuje místní Cocoa chyby od nedostupnosti Macu a loguje
  jen fázi/doménu/kód, bez popisů, URL a obsahu. Instalován bez odinstalace.
  SwiftPM 58/58, podepsaný iOS build a rychlá statická brána PASS. Data se
  nemazala, GitHub bez odeslání. Další krok: běžný uživatelský test nového
  okamžiku; další typy médií a spojení mimo současnou Wi-Fi tím nejsou ověřeny.

- 2026-10-02 12:04 CEST — Diagnostika obrazovky s `13` metadaty odpovídala
  2 lokálním Tripům a 11 Day záznamům bez aktivních Momentů nebo médií;
  server zůstal prázdný. iOS discovery nyní prázdnému telefonu neposílá tuto
  historickou prázdnou kostru; Trip/Day se přidají až společně s prvním
  skutečným Momentem, médiem nebo audio layoutem. Změna je v commitu
  `06dca6d7`. SwiftPM 58/58 a nepodepsaný generic iOS build PASS; podepsaný
  `Camino 0.1.0 (12)` byl strict ověřen, exportován a bez odinstalace
  nainstalován/spuštěn na iPhonu. Read-only journal po spuštění: metadata 0,
  media 0, cursor 0, reconciliation false. První nový Moment a jeho přenos
  zůstávají fyzicky otevřené.

- 2026-10-02 11:51 CEST — Diagnostika iPhonu ukázala 0 aktivních Momentů,
  0 médií a jedinou čekající položku `create_day`; místní audio i media
  úložiště byla prázdná. Opravený commit `5e6fba7a` mění pořadí mazání při
  serverovém empty bootstrapu (dny před tripy), protože původní reset padal na
  SQLite foreign-key vazbě a vracel 503. Serverová služba byla stop/upgrade/start
  přepnuta na release `5e6fba7a6911`, endpoint bootstrapu následně vrátil 200,
  kurzor 0 a flags false. Z telefonu byla po schválené globální brzdě odstraněna
  pouze čekající `create_day` položka a poté byl synchronizační journal obnoven
  na prázdnou identitu serveru; místní soubory a nastavení se neměnily. Finální
  read-only kontrola: telefonní journal metadata 0, media 0, cursor 0,
  reconciliation false; Mac health/state 200, cursor 0. Nový Moment zatím
  nebyl fyzicky vytvořen, takže první ostrý přenos zůstává otevřený.


- 2026-10-02 — Lokálně je připraven bezpečný tok pro připojení iPhonu k novému
  prázdnému serveru po ztrátě původní serverové identity. Serverový endpoint
  přijme pouze prokazatelně prázdné metadata i úložiště a iPhone předem ověří
  nulový počet Momentů, médií, audio klipů a čekajících přenosů; resetuje se
  jen synchronizační historie, žádné místní soubory. Přidáno potvrzení v UI,
  testy serveru 7/7 a Swift 58/58, generic iOS build PASS. Změna je zatím
  pouze lokální; push, nasazení služby, nový podepsaný build a fyzická kontrola
  na iPhonu zůstávají otevřené. Stávající čistý server běží ze staršího
  releasu bez tohoto endpointu, dokud nebude samostatně schváleno p+n.

- 2026-10-02 09:37 CEST — Připraven nový čistý Camino server: nová interní
  identita, prázdný Trip a první den, kurzor 2, 0 Momentů a 0 médií. Owner token
  je uložen pouze privátně na Macu. Služba běží jako LaunchAgent (PID `50505`),
  owner health 200 a `/api/v1/state` PASS. Privátní Tailscale `/camino-api`
  zůstala na 8767, Funnel i Viewer jsou vypnuté. iPhone se neměnil; před dalším
  sync je třeba uložit nové připojení.

- 2026-10-02 09:15 CEST — p+n dokončeno pro `64bc88b6`: plná brána
  1846/1846, push na GitHub, fast-forward obou profilových workspace a řízený
  restart Cockpitu na PID `49126`; otisk `49308f729c685835`, health 200 a smoke
  5/5 PASS, receipt `deployed`. Camino Service po schváleném Mac-only resetu
  zůstává záměrně vypnutá a bez konfigurace/dat, takže Viewer/Service live audit
  je NEOVĚŘENO. Telefon se neměnil.

- 2026-10-02 09:03 CEST — Na Mílův pokyn byl proveden reset pouze Macových
  Camino dat. Zastavená Service přišla o aktivní `C05bAcceptance` a svůj
  datový/credential/config obsah; ponechány jsou `Releases` a `Service/venv`.
  Cockpit, Tailscale, repozitář i iPhone zůstaly beze změny. Uvolnění svazku:
  992 083 968 B. Camino Service se bez nové inicializace nespustí; iPhone dál
  obsahuje Camino `0.1.0 (10)` se svými daty.

- 2026-10-01 09:22 CEST — Připraven nový podepsaný iOS build
  `Camino-GPS-10-20261001.ipa` z čistého `main` `1c1096e6`, s GPS capture
  opravou `cb13727f`. Swift 56/56, strict codesign, archive/export a ZIP
  validace PASS; `0.1.0 (10)`, bundle `cz.pythonmf.camino.app`. IPA je pouze
  v `Downloads`, bez instalace a bez změny zdrojů. SideStore import a fyzické
  ověření GPS zůstávají otevřené; vývojový profil expiruje 4. 10. 2026.

- 2026-09-30 20:01 CEST — p+n dokončeno pro commit `0b75bc94`: plná brána
  1846/1846 PASS, GitHub push, oba čisté profilové workspaces fast-forwardem
  zarovnané na `main`, Cockpit nový PID `10074`, otisk
  `49308f729c685835` a smoke 5/5 PASS. Camino služba byla stop/upgrade/start
  přepnuta na immutable release `0b75bc9425af`, nový PID `10307`, archiv a
  Viewer grant zachované, Funnel off. Živý Viewer smoke: 200/401, 8 dnů,
  7 grid dnů, 33 lightbox tlačítek, 26 video značek, 56 souhrnných štítků,
  dark CSS, návrat nahoru a no-store PASS. FastAPI HTTP test blokuje chybějící
  modul ve venv; fyzický Safari/iPhone render zůstává NEOVĚŘENO.

- 2026-09-30 19:49 CEST — Lokální checkpoint `2fc5d7a8` přidává tmavý režim
  podle nastavení zařízení, štítky souhrnu typu `Foto 2 · Video 2` a tlačítko
  `↑ Nahoru` po delším posunu. Data, API, média, privacy filtr a rozbalování
  zůstávají beze změny. Cílené Python testy 27/27, Node 5/5, `py_compile` a
  diff-check PASS; HTTP integrační testy blokuje chybějící FastAPI ve venv.
  Push, nasazení a Safari/iPhone přejímka jsou NEOVĚŘENO; runtime stále běží
  z releasu `8c4660e7`.

- 2026-09-30 19:44 CEST — Lokální checkpoint `2c3c07b8` zlepšuje Viewer mřížku:
  pod každým médiem rezervuje nejméně dva řádky pro název a video náhled má
  malou značku `▶ Video`. Dlouhé názvy se dál zalamují; data, API, originály,
  privacy filtr a přehrávání se nemění. Cílené testy 26/26, Node 5/5,
  `py_compile` a diff-check PASS; FastAPI HTTP test blokuje chybějící modul ve
  venv. Push, nasazení a Safari/iPhone přejímka jsou NEOVĚŘENO; runtime stále
  běží z dříve nasazeného releasu `8c4660e7`.

- 2026-09-30 19:15 CEST — Fotografický lightbox je nasazený z runtime release
  `8c4660e7`: kliknutí otevře bezpečný `preview.jpg`, zavření funguje tlačítkem,
  pozadím nebo Escape a fokus se vrací na původní tile. Video, originály, API,
  data, privacy filtr a lazy načítání se nemění. Plná brána 1845/1845 PASS,
  GitHub push, nový Cockpit PID/smoke 5/5 a řízený upgrade/start Camino služby
  PASS. Živý Viewer smoke: 200/401, 8 dnů, 7 grid dnů, 33 lightbox tlačítek,
  no-store a Funnel off. Starý syntetický C05a smoke skončil
  `ModuleNotFoundError`, ale spravovaná služba prošla samostatným smoke.
  Fyzický Safari/iPhone render zůstává NEOVĚŘENO; další krok je ruční vizuální
  přejímka na Macu/iPhonu.

- 2026-09-30 18:58 CEST — p+n dokončeno pro Viewer layout commit `d2da13b4`:
  origin/main je shodný, pushová plná brána 1844/1844 PASS. Cockpit byl
  řízeně restartován na tomto main, nový PID a smoke 5/5 PASS. Camino služba
  byla po ověřeném stopu upgradována z předchozího immutable release na
  `d2da13b4`, archiv i viewer grant zachovány; privátní HTTPS route zůstala
  přítomná, ostatní Serve konfigurace beze změny a Funnel off. Živý Viewer
  smoke: autorizovaný 200, neautorizovaný 401, 8 dnů, 7 dnů s mřížkou, 59
  názvů; dvousloupcové CSS, tučné zalamování, lazy/metadata/contain PASS.
  Safari/iPhone vizuální přejímka zůstává NEOVĚŘENO.

- 2026-09-30 07:47 CEST — Viewer layout je lokálně upravený: po rozbalení
  okamžiku se připravené foto/video řadí do dvousloupcové mřížky, pořadí se
  zachovává a další média pokračují na dalších řádcích. Název je pod médiem,
  tučný, mírně větší a zalomitelný; media zůstávají lazy/metadata preload a
  celé se zobrazují bez ořezu. Text, audio, rozbalovací řádky, privacy hranice,
  originály a wire/API se neměnily. Důkaz: root Viewer 17/17 PASS, cílený HTML
  test, py_compile a diff-check PASS. FastAPI HTTP test nového layoutu nebyl
  spuštěn, protože dostupné izolované prostředí nemá `fastapi`; fyzický Safari/
  iPhone vzhled, push a nasazení jsou NEOVĚŘENO. Lokální změna čeká na checkpoint.

- 2026-09-29 22:12 CEST — Oprava GPS capture je v checkpointu `cb13727f`
  pushnutá na GitHub; push workflow znovu potvrdil plnou bránu 1843/1843.
  Podepsaný generic iOS build prošel strict codesign kontrolou a stejná app
  byla bez odinstalace přes devicectl nainstalována a spuštěna na spárovaném
  iPhonu. Funkční GPS průchod v aplikaci ještě čeká na ruční fyzický test;
  serverový Viewer ani archiv se neměnily.

- 2026-09-29 21:53 CEST — Implementace opravy GPS je lokálně dokončená:
  před novým Momentem se použije připravený fix okamžitě, jinak aplikace čeká
  nejvýše 5 sekund a pak pravdivě uloží záznam bez GPS s upozorněním. Kamera se
  otevírá hned; fotografie čeká až po spoušti, nové video/komentář/úvaha před
  startem, příloha k existujícímu Momentu nečeká. Swift 56/56 a generic iOS
  build PASS. UI result bundle byl neúplný, proto nemá spolehlivý PASS/FAIL;
  fyzická kontrola iPhonu zůstává otevřená. Starší
  Momenty bez GPS se nedoplňují.

- 2026-09-29 21:23 CEST — U17 je po schválení „vše p+n“ pushnutá a nasazená
  z `879a2e7199b6`. Čára zůstává čárkovaná, každý další povolený GPS bod se
  spojuje s předchozím a poslední úsek má malou směrovou šipku. Plná brána
  1843/1843, Cockpit smoke 5/5, živý privátní HTTPS Viewer audit 13/13; ověřeno
  13 bodů a 12 návazných úseků, anonymní/owner Viewer odmítnutý, Funnel off.
  Archiv, data, tokeny, síť a iPhone beze změny. Safari/OSM vizuální přejímka a
  nový bod po fyzické synchronizaci zůstávají NEOVĚŘENO.

- 2026-09-29 18:38 CEST — Kód bodu 2 je pushnutý jako `9579dcfb`; aktuální
  `main` a `origin/main` jsou shodné. Plná brána 1843/1843 PASS. Cockpit byl
  řízeně restartován a ověřen z tohoto main: nový proces, shodný kódový otisk
  a smoke 5/5 PASS; profilové workspaces
  jsou čisté a zarovnané. Serverové nasazení samo neaktualizuje iPhone, proto
  podepsaný build, instalace a fyzické ověření psaní/ukládání zůstávají otevřené.

- 2026-09-29 — Editor názvů je samostatný SwiftUI podview s vlastním stavem a
  videa používají stabilní vlastní `AVPlayer`, takže psaní nevyhodnocuje celý
  mediální detail ani nevytváří přehrávače znovu. Core testy 51/51 a iOS
  Simulator build PASS. Cílený UI test skončil přerušením XCTest/simulátor
  runneru bez výsledku PASS/FAIL; fyzická kontrola psaní a ukládání je otevřená.
  Změna zůstává lokální, bez podpisu, push a nasazení.

- 2026-09-29 — Názvy Momentů a příloh se ukládají v background Core Data
  kontextu a po úspěchu se v paměti mění jen dotčený Moment; odstraněn celý
  `refresh()` z této cesty a vlastnictví příloh se ověřuje cíleným dotazem.
  Journal/wire kontrakt a synchronní API ostatních operací zůstaly zachované.
  Core testy 51/51 a iOS Simulator build PASS. Checkpoint `5b528dc5`, bez
  push/nasazení/podpisu. Otevřeno: fyzické ověření na zařízení a
  případná samostatná izolace editoru kvůli překreslení při psaní.

- 2026-09-29 — U17 nyní kreslí orientační úsek od každého nového GPS bodu
  k předchozímu bodu v chronologii, bez blokace podle přesnosti, vzdálenosti,
  časové mezery, dne nebo jistoty času. Přesnost se dál zobrazuje a čára není
  vydávána za skutečně prošlou trasu. Změna je lokální a čeká na samostatné
  nasazení; cílené projekční testy 16/16 a Node frontend 4/4 PASS.

- 2026-09-28 23:09 CEST — Míla nadšeně potvrzuje mapu a její fungování:
  základní fyzická přejímka nasazené U17 PASS podle uživatele. Zařízení,
  prohlížeč a jednotlivé okrajové scénáře neuvedl; nový bod po přenosu,
  revokace/výpadek a všechny platformy nejsou tímto plošně PASS.
  Pro dnešek práce ukončená, nic dalšího nenasazovat. Příště běžné používání
  stejné verze, případně jeden nový GPS bod po synchronizaci; M3/M4,
  odložená kontrola zálohy a buffer B04 zůstávají.

- 2026-09-28 23:04 CEST — po výslovném nasazení i přesné globální brzdě
  běží U17 mapa z release ce903913bb35. Živé privátní HTTPS PASS: HTML/JSON,
  4 mapové assety, 9 povolených GPS bodů (1 den), pořadí a odkazy do deníku.
  Anonymní přístup a záměna owner/reader odmítnuté; Funnel off, Cockpit zdravý.
  Zachováno 53 Momentů / 177 operací / 62 hashově ověřených médií (271 510 864 B),
  identita a obě oprávnění; recovery flagy=false. Bez změny telefonu nebo sítě,
  bez push a restartu Cockpitu. Dále fyzicky Viewer → Mapa cesty → Otevřít mapu;
  Safari/dlaždice/klik a přírůstek po novém přenosu zatím NEOVĚŘENO.
  Podrobnosti v VIEWER_ROUTE_MAP_REPORT.md; B04 zůstává buffer.

- 2026-09-28 — U17 Mapa cesty: Míla schválil návrh i lokální vývoj.
  Samostatná chráněná HTML mapa povolených GPS Momentů, Leaflet/OSM po kliknutí,
  chronologie zachycení, dny, přerušované orientační spojnice, názvy/přesnost
  a odkazy do rozbaleného deníku. Telefon/build 8 a archiv beze změny.
  30 projekčních/runtime/audio a 17 HTTP testů PASS, frontend 4/4 PASS;
  plná brána 1843/1843 PASS. Safari/živé dlaždice/UX nové mapy NEOVĚŘENO.
  Další: samostatně schválit nasazení serveru a krátce převzít mapu podle
  `camino/docs/VIEWER_ROUTE_MAP_REPORT.md`. Bez nového push/nasazení/podpisu.
  B04 dál jen buffer. Jana podle Míly používá dosavadní Viewer na svém Macu;
  nejde o PASS mapy, všech sítí/iPhonu nebo celé G8.

- 2026-09-28 22:04 CEST — c+p+n všeho výslovně schválené. Publikace celého
  balíčku včetně sovy na 29. září; B04 pouze buffer. Camino B03/build 8
  znovu neinstalovat, tokeny a síť neměnit. Přesný výsledek ověřit přes
  main/origin, řízenou deployment receipt Cockpitu a živý audit služby.
- 2026-09-28 13:23 CEST — Míla používá build 8 a potvrzuje základní funkčnost;
  nejde o jednotlivé PASS celé B03/B01 přejímky. Nyní pouze buffer B04:
  skutečně smazatelné komentáře/Úvahy/foto/video kvůli místu v telefonu.
  Adam navrhuje přenos smazání do Vieweru další dávkou a ochranu před návratem
  při retry; ponechání originálu v neveřejném Mac archivu Míla schválil
  28. 9. 13:40 CEST. Implementace nadále není povolená.
  Rozsah a budoucí ověření v TRAVEL_MVP_PLAN.md. Žádný vývoj ani mazání.
  Zálohu Míla chce kontrolovat večer; nyní nebyla kontrolována.
- 2026-09-27 22:13 CEST — po nové přesné globální brzdě nasazený B03 server
  ab34bb5ec217. HTTPS attachment_title_v1 a Viewer PASS: 6 dnů, 40 zavřených
  karet; anonymní přístup a záměna owner/reader odmítnuté. Zachováno 53 Momentů,
  170 operací, 62 hashově ověřených médií / 271 510 864 B, metadata, identita
  a oba tokeny; recovery flagy=false. Soukromá trasa zdravá, Funnel off.
  Podepsaná Camino-Attachments-8-20260927.ipa připravená k importu do stejné
  aplikace bez odinstalace: Customize AppID on, Append Team ID off.
  Fyzická instalace/přejímka zatím NEOVĚŘENO. Žádný push ani restart Cockpitu.
- 2026-09-27 21:31 CEST — Míla fyzicky potvrdil názvy Momentů a jejich přenos
  v buildu 7. B01 mobilní regrese tím není ověřená. Schválený B03 balíček:
  vlastní názvy foto/video/celých audio příloh, telefon nejnovější nahoře,
  přehled počtů; Viewer rozbalovací, ale nadále od rána k večeru.
  Lokální implementace: Swift 49, Python 31, HTTP/wire 16, UI 2 a iOS build 8
  PASS; plná brána 1838/1838 PASS. Bez nového nasazení/podpisu/importu/push. Důkazy
  a přejímka v `camino/docs/TITLES_AND_TRANSFER_STATUS_REPORT.md`.
  Po jedné společné aktualizaci delší testování stejné verze, drobnosti
  shromažďovat do bufferu; Mac editor odložený, M3/M4 zůstávají.
- 2026-09-27 20:35 CEST — po nové výslovné globální brzdě nasazený server
  403180320849 s B01/B02. Živé HTTPS moment_title_v1 a Viewer (6 dnů) PASS.
  Zachováno 51 Momentů / 155 operací / 58 médií (263 578 290 B), metadata,
  identita i oba přístupy beze změny; oba recovery flagy=false, Funnel off.
  Podepsaná Camino-Names-7-20260927.ipa je připravená ve Stahování;
  nyní import do stejné app přes SideStore, bez odinstalace a bez Append Team ID.
  Fyzický import a přenos názvu/mobilní regrese NEOVĚŘENO. Žádný push,
  změna Tailscale ani restart Cockpitu. Report B01/B02 je aktuální předávka.
- 2026-09-27 — B01/B02 implementované lokálně na pokyn Míly:
  názvy offline v telefonu, jednosměrný přenos a zobrazení ve Vieweru;
  oprava falešného čekání po dokončení mobilní dávky.
  `camino/docs/TITLES_AND_TRANSFER_STATUS_REPORT.md` je aktuální předávka.
  Pozdější Mac owner editor je odložený, Jana zůstává read-only.
  Ověření dokončené: Swift 47, doména/projekce 21, HTTP 14, wire 1, UI 1 PASS;
  generic iOS build 7 bez podpisu PASS, plná brána 1836/1836 PASS.
  Nasazení serveru musí předcházet aktualizaci telefonu.
  Žádný nový push, podpis ani fyzická instalace zatím neproběhly.
- 2026-09-27 17:53 CEST — buffer B01/B02 v `camino/docs/TRAVEL_MVP_PLAN.md`:
  falešné čekání na Wi-Fi po dokončení mobilní dávky ponechat na příští build
  spolu s případnými názvy. Doplňování na Macu chce Míla, ne Jana.
  Rozsah názvů/synchronizace čeká na rozhodnutí; nyní bez implementace.
  Audit z 17:44: 51 Momentů / 58 hashově ověřených médií, 0 konfliktů,
  oba recovery flagy=false. Diagnostika nepotvrdila ztrátu videa.
  P+n v 15:45 ověřilo Cockpit/main/origin `22dea402`, plná brána 1833,
  smoke 5/5, čisté profily; Camino release `125fddbb` zůstal beze změny.
- Aktualizováno: 2026-09-27 15:27 CEST — Míla potvrzuje základní funkčnost Vieweru.
- Míla žádá konečně pokračovat Viewerem. U16 přidává odkaz na Apple Mapy
  pouze u povoleného bodu, s přesností a informací o předání bodu po kliknutí.
  Cíleně 45/45 PASS, statická brána PASS; bez iOS změny nebo dalšího podpisu.
- Po výslovném souhlasu i globální brzdě nasazené Camino/Cockpit 125fddbbcb56.
  Plná brána 1833/1833, Cockpit PID 8376 a smoke 5/5; odkaz configured=true.
  Audit v 15:17: HTTPS 200, grant=true, Funnel off, 6 dnů / 35 povolených Momentů,
  5 mapových odkazů, 49/49 mediálních URL OK, bez čekání, video Range 206.
  Nepřihlášený přístup i záměna reader/owner odmítnuté. Archiv a owner token
  nezměněné (48 Momentů / 140 operací / 49 médií), oba recovery flagy=false.
- Přihlášení `jana`, reader heslo zkopírované do schránky Macu, ne do Gitu/chatu.
  Míla nyní hlásí „Zdá se, že vše funguje skvěle...“: první uživatelské
  potvrzení základní funkčnosti, nikoli jednotlivé PASS pro všechny scénáře.
  Zařízení, jiná síť, mapový klik a fyzický RT4 nejsou samostatně doložené.
  Další: krátký průchod s Janou a zkouška skrytí, potom M3 nezávislá záloha.
  Podrobnosti a hranice: `camino/docs/VIEWER_MAP_REPORT.md`.
  GPS okrajové scénáře zůstávají neověřené a nyní neblokují Viewer.

### Přijaté GPS — předchozí fyzická přejímka

- Aktualizováno: 2026-09-27 13:58 CEST — video s GPS ±11 m uložené a přenesené PASS.
- Míla potvrzuje novou položku „Povolit / obnovit GPS“, funkční všechna data
  a nový okamžik bez polohy před jejím povolením: data/GPS1 PASS. Nyní potvrzuje
  „GPS uložena“, hlášená přesnost ±8 m. Nově potvrzuje vytvoření offline
  a zachování po zavření/otevření: PASS. Foto ±6 m a komentář ±11 m nyní
  potvrzené v telefonu; jejich offline/restart není samostatně doložený.
- Mac read-only: 48 Momentů / 140 operací, 5 GPS bodů (2 markery, foto, komentář, video).
  Všechny přijaté GPS payloady se shodují s uložením i po novém otevření DB.
  Nové foto/audio/video soubory velikostí i SHA-256 odpovídají ověřeným účtenkám.
  Bez konfliktů, oba flagy=false. Míla potvrzuje synchronizaci videa s GPS ±11 m.
  Foto ±6 m potvrzené Mílou v detailu telefonu; původní hlášení ±4 m opravil.
  Rozdíl vyřešen bez změny dat/kódu. V 14:16 Míla potvrzuje opakovanou kontrolu
  „Je to ok“; audit stále 48 Momentů / 140 operací / 5 GPS, bez konfliktů.
  Nucený síťový replay nedoložený; GPS4 a offline/restart médií neověřené/odložené.
- SideStore ukazuje 7 DAYS; přesné datum profilu neodečtené. Kolečko v jeho
  seznamu samo nebylo důkazem selhání aktualizace; nový kód se otevřel.

### Historická příprava před fyzickým ověřením

- Aktualizováno: 2026-09-27 08:02 CEST — GPS IPA build 6 připravený pro SideStore.
- `Camino-GPS-6-20260927.ipa` ve Stahování, zdroj `3fbf7232`, stejné ID;
  strict podpis a ZIP PASS. Starý profil pouze do 27. 9. 12:10 CEST:
  nutný nový SideStore podpis, Append Team ID off. Telefon dosud nezměněný.
- Bod s časem/přesností se ukládá offline s capture intentem a přenáší původním
  API; staré záznamy se nedoplňují. Bez Core Data/server migrace a bez trasy.
- Detaily, omezení prvního fixu a krátký GPS1–GPS4 průchod:
  `camino/docs/GPS_CAPTURE_REPORT.md`. Telefon zatím neaktualizovaný;
  skutečná GPS a telefonní přenos NEOVĚŘENO. Bez push/nasazení/grantu Vieweru.
- Nové rozhodnutí U16: před odjezdem odkaz z povoleného okamžiku Vieweru
  na externí mapu; samotná mapa/trasa odložená. Odkaz ještě není implementovaný.
- Ověření: Swift 44/44, API 3/3, UI 1/1, iOS build a plná brána 1830/1830 PASS.
- Další: ruční import připraveného IPA do stejného Camina přes SideStore
  a GPS1–GPS4; naváže odkaz pro Janu, Viewer/RT3/RT4 a M3/M4.

### Poslední fyzická přejímka před GPS (historický stav)

- Aktualizováno: 2026-09-26 23:19 CEST — fyzická obnova a následný přenos PASS.
- SideStore import buildu 5, zachování dat, dokončení obnovy a stav po novém
  otevření Camina potvrzené Mílou. Server po obnově: oba flagy=false,
  identita zachovaná, archiv 104 operací / 41 Momentů / 45 médií nezměněný.
- Následný komentář: telefon zeleně 42 úplných; Mac 129 operací, 42 Momentů,
  46 ověřených médií / 216 344 915 B, bez konfliktů. Původní operace, Momenty
  a mediální účtenky shodné se snapshotem, skutečné soubory hashově ověřené.
- Nové operace: 1 den, 1 Moment, 1 médium a 22 audio layoutů. Nové médium má
  1 789 696 B; nejde o důkaz přenosu neprázdného textu ani poslechové přejímky.
- Blok dokončení T058 vyřešen. Viewer dosud nepovolený; další krok je jeho
  samostatné povolení a RT3/RT4 pro Janu. M3/M4 a kontrola podpisu 1. 10. zbývají.
- SideStore: skutečný RemotePair port zjistit přes Network Discovery;
  výchozí port nefungoval. Pro Camino přepnout LocalDevVPN na Tailscale
  a použít aktuální owner token. Tajemství nejsou v dokumentaci.

### Historické milníky (pro současnost platí přejímka výše)

- 17:23: serverový release `6865bcab` je pushnutý a nasazený; Cockpit smoke
  5/5, Camino running/HTTPS/capability PASS. Archiv po upgradu 104 operací,
  41 Momentů, 45 médií / 214 555 219 B shodný. T058 oba flagy=true, grant=false.
  IPA build 5 čeká na SideStore import a fyzické porovnání.

- Schválené pokračování server + telefon: registrovaný upgrade připravený,
  24 cílených testů a plná brána 1830/1830 PASS. Build 5 se stejným ID
  a strict podpisem PASS, IPA ve Stahování. Starý profil platí jen do 27. 9.
  12:10 CEST, proto bez přímé instalace; SideStore jej musí nově podepsat.
  Žádná odinstalace; CoreDevice 12040 blokuje kabelovou inventuru aplikací.
  Výsledek nasazení ještě nepotvrzený, viz M2_RECOVERY_REPORT.md.

- Lokální dokončení T058 pro shodné úplné kopie: owner API + výslovné
  tlačítko iPhonu. Přesné operace, revize/soukromí, média a identita; teprve
  po shodě atomické odblokování. Ztracenou odpověď lze bezpečně zopakovat.
  Report/testy/přejímka: `camino/docs/M2_RECOVERY_REPORT.md`.
- Rozdíly/nová neposlaná data zůstávají blokované; žádný automatický merge.
  Živý backend nezměněný, T058 neodblokováno, bez podpisu/instalace a p+n.
  Další: schválený server + iPhone update a společné porovnání; potom Viewer.

### Předchozí živé nasazení (13:27)

- Nejnovější: globální brzda přijata, Camino LaunchAgent a privátní HTTPS
  běží nad původním archivem. Owner health/identita/401 a kořen Cockpitu PASS,
  Funnel off, Viewer grant=false/404. Po skutečném stop/start opět HTTPS PASS.
- Migrace 1→3 s ověřenou kopíí; 104 operací, 41 Momentů, všech 45 médií
  / 214 555 219 B i identita hashově zachované. T058 blokace beze změny.
- Tailscale pod launchd opraven pomocí TERM=dumb, původní plist uchovaný.
  Nové registrované Serve ovládání je lokální, 29 cílených / 1818 plných testů
  PASS; nový kód zatím bez p+n. Backend zůstává pevný release `c9fbc3ee`.
- Telefon ani přístup Jany nezměněné. Další: bezpečné dokončení obnovy s
  iPhonem, potom grant a Viewer přejímka; M3/M4 a U15 zůstávají.

### Předchozí nasazovací příprava (06:55)

- Nasazovací příprava provedena: původních 41 Momentů, 45 médií / 214 555 219 B
  hashově ověřeno, identita zachovaná, tři SQLite snapshoty ověřené. Pevný
  release `c9fbc3ee`, trvalý Python a soukromé owner připojení připravené.
  Metadata stále schéma 1, žádný reader ani zásah do telefonu.
- M2c status: configured=true, loaded/running/viewer_granted=false. Pro novou
  instalaci LaunchAgentu a Serve čekáme na přesnou globální brzdu.
  T058 ponechává zápis/export blokovaný; porovnání inventáře samo neodblokuje.
- P+n kódu `c9fbc3ee` provedeno: plná brána 1809/1809, nový Cockpit proces,
  smoke 5/5 PASS. Konečný docs checkpoint ověřit živou deploy účtenkou.
  `camino/docs/M2c_SERVICE_REPORT.md` rozlišuje Cockpit a nespouštěné Camino.

- Míla potvrdil funkční lokální M1 náhled. Jednotlivé zkoušky ani zařízení
  nerozepisoval; vzdálený RT3 a Janina přejímka tím nejsou PASS.
- M2a připravilo volitelný Viewer runtime, sériový 60s worker, privátní URL
  prefix a konfigurovaný odkaz z Cockpitu. Testy a omezení jsou v
  `camino/docs/M2_RUNTIME_REPORT.md`. Bez nasazení, změny iPhonu/launchd/sítě,
  skutečné čtecí autorizace, zapnutí cesty nebo zpřístupnění osobních dat.
- M2b lokálně přenáší pořadí/mezer audiočástí z existujících účtenek. Viewer
  navazuje souvislé checkpointy, pauzu/díru nepřeskočí. Recorder, originály,
  ID médií a Core Data nezměněné; staré ověřené audio se znovu neodesílá.
  `camino/docs/M2b_AUDIO_LAYOUT_REPORT.md`: Swift 36/36, nepodepsaný iOS build,
  Python layout/kontrakt 26/26 a server HTTP 21/21 PASS; fyzická přejímka otevřená.
- M2c lokálně hotové: registrované ovládání služby, konzistentní snapshot
  před upgradem SQLite na schéma 3, oddělený grant/odvolání cesty a readeru.
  `camino/docs/M2c_SERVICE_REPORT.md`: offline 17/17, server 22/22 PASS.
  Jeho původně čistě lokální stav doplnila výše popsaná nasazovací příprava.
  Launchd/síť/iPhone stále beze změny; skutečný Camino provoz ještě neověřen.
  M2/RT3/G8 nejsou dokončené; M3 záloha a M4 zůstávají.
- Novější rozsah a pořadí určuje `camino/docs/TRAVEL_MVP_PLAN.md`: soukromé
  cestovní MVP do 2. 10., M1 lokální jednoduchý HTML Viewer pro Janu, M2
  soukromý provoz a Cockpit odkaz, M3 minimální nezávislá záloha, M4 krátká
  společná přejímka. AI/C07, bohaté souhrny, širší import/export a P1/P2
  odložené; U15 a ochrana originálů beze změny. Žádný nákup Apple členství
  ani App Store příprava. Plná historická P0 akceptace není cílem této verze.
- SideStore import původního Camina bez kabelu, spuštění a zachování dat
  fyzicky PASS podle Míly. Log druhého pokusu potvrzuje původní ID a profil
  do 2. 10. 20:27 CEST; první pokus s přidanou příponou selhal na limitu
  aplikací. Nefunkční ikona zůstává bez zásahu. Obnova celé cesty není zaručená,
  další ověření 1. 10. Postup a hranice důkazu jsou v novém plánu.
- Níže jsou zachované dřívější milníky, nikoli dnešní živý provozní audit.
  Novější stav Vieweru je v úvodním bodu M1 a navazujícím reportu.
- Autoritativní podklady jsou v0.5 spolu s dodatkem U15. Původní balíček v0.5 je uložen beze změny a 6/6 manifestovaných souborů prošlo SHA-256 kontrolou; ZIP je lokálně zachovaný. U15: celá položka `Do deníku` je po synchronizaci Viewer-eligible, samostatná Úvaha vždy vzniká `Jen pro mě` a vyžaduje vědomé `Vložit do deníku`.
- Delta C00 audit Vieweru: Tailscale 1.102.4 je online, soukromý HTTPS Serve vede na živý Cockpit, Funnel není povolený, Cockpit smoke 5/5, AC `sleep=0` a FileVault zapnutý. Samostatný Camino backend/worker/Viewer, jeho autorizace, záloha, restart a vzdálený test na Janiných zařízeních ještě neexistují; G8 NEPROVEDENO.
- Profilový fast-forward byl opraven tak, aby whitespace preflight použil `.gitattributes` z přijímaného commitu; importované Markdown hard breaks tak neoslabují kontrolu ostatních souborů. Regrese je krytá testem.
- T016 PASS: přesně 30:24,406, 175 147 072 B, 48 kHz mono, režim Letadlo, převážně pod zámkem a celý poslech OK. T018–T020, T024 a T059 PASS podle Míly. T021 PASS v rozsahu C01b prototypu; plná integrace se zopakuje v C04. T059 po restartu ochránil data a řízené opakování zachytilo všechny značky pod zámkem. Vítr neověřen.
- C01b 0.2.0 (2) je historicky přijaté pro background audio, přerušení a vědomé pokračování; před přechodem na C01c prošla instalace i zachování tehdejších 15 položek. Aktuálně je na iPhonu C01c 0.3.0 (4).
- Běžící recorder přežije změnu scenePhase; nový Start/Pokračovat pouze v popředí. Přerušení ihned pozastaví vstup, ověří dostupnou část a nabídne Pokračovat/Ukončit. Pokračování vytváří novou část stejné session s evidovanou pauzou, bez přepisu předchozího média.
- Soubory vytvořené v C01b mají completeUntilFirstUserAuthentication; původní C01a soubory se nemigrují ani nemění. Staré JSON podporuje volitelné continuation. Tyto starší jednotlivé CAF samy nejsou C01c segmentový journal ani důkaz 60s cíle.
- Ověřeno 47/47 Swift testů, 2/2 UI testy simulátoru včetně snímku obrazovky, finální podepsaný iOS build a strict podpis; UIBackgroundModes=[audio]. Plná projektová brána PASS, 1684/1684 testů.
- C01b 0.2.0 (2) přijato v prototypovém rozsahu. Krátký test zámku a T016/T018–T021/T024/T059 PASS; T059 prošel po řízeném zopakování jedním nepřerušeným 107,801s souborem. Předchozí nevysvětlený tichý úsek se nezopakoval.
- C01c zahájeno výslovným pokynem Míly. Verze 0.3.0 používá jeden `AVAudioEngine` input tap, 55s checkpointy s návrhovým stropem 60 s, create-only journal a obnovu platných částí po pádu bez automatického mikrofonu. Legacy C01a/C01b zůstává bez migrace.
- Build 3 při prvním Start padal. Pět shodných crash reportů potvrdilo `SIGTRAP` v `_swift_task_checkIsolatedSwift`: inline tap callback zdědil `MainActor`, ale běžel na real-time audio frontě. Build 4 vytváří callback v `nonisolated` helperu; přísné Swift 6 kontroly zůstávají zapnuté.
- Opravný průchod: 52/52 Swift testů, 2/2 UI testy, nepodepsaný i podepsaný build a strict podpis PASS. 0.3.0 (4) je nainstalovaná a spuštěná bez odinstalace. Všech 136 položek před instalací zůstalo po instalaci i launchi shodných v cestě, typu a velikosti; pět nedokončených pokusů se nemazalo.
- Krátký fyzický smoke buildu 4 PASS podle Míly: Start nespadl, čas i ukazatel rostly, Stop fungoval a nový záznam šel přehrát. Účtenka potvrzuje normálně dokončený Komentář 10,7 s, 2 058 496 B, 48 kHz mono, jeden segment, bez přerušení, recovery a mezery. Všech 136 předchozích položek zůstalo beze změny; přibylo sedm očekávaných položek nového pokusu.
- T022 PASS ve dvou odlišných fázích otevřené části. Po obou nucených ukončeních zůstal relaunch v klidu, obnovené částečné nahrávky byly pravdivě označené a zachovaný rozsah přehratelný. Snímek prvního průchodu ukazuje tři části a 02:18 zachovaného rozsahu.
- T023 PASS podle Míly: v souvislém nejméně čtyřminutovém záznamu zazněly značky před a po čtyřech 55s hranicích jednou, ve správném pořadí, bez opakování, nevysvětlené mezery či useknutí. C01c 0.3.0 (4) je tím přijaté v prototypovém rozsahu.
- Profil hlavní aplikace platí do 22. září 18:16 CEST. G0/G1/G8, terénní připravenost a dlouhodobá spotřeba zůstávají nesplněné; plný databázový T061 se vrátí v C05a. Původní nahrávky i samostatný Camino Test zůstávají zachované.
- C02a zahájeno výslovným pokynem Míly. Lokální loopback přijímač pro syntetický soubor streamuje do soukromého stagingu, sám ověřuje velikost/SHA-256 a vytváří objekt i účtenku create-only. Identický retry neduplikuje; jiné bajty pod stejným ID jsou konflikt.
- C02a cílené automatické ověření 10/10 PASS. Následný privátní HTTPS smoke přes dočasnou cestu Tailscale Serve ověřil správný upload, serverový hash a délku, právě jeden objekt a účtenku, chybný hash, konflikt i idempotentní retry. Funnel zůstal vypnutý, Cockpit dostupný a původní Serve konfigurace byla po testu přesně obnovena. C02a je přijaté v prototypovém rozsahu; tento tehdejší smoke sám nedokládal fyzický iPhone, cizí síť ani úplné T043/T048/T051.
- C02b má druhý lokální checkpoint. Receiver obnovuje 8MiB části; samostatná aplikace `Camino Transfer Test` pro syntetickou dávku 96 MiB + 257 B používá jednu background `URLSession`, uploady ze souborů, trvalý journal, Keychain a nejvýše dvě připravené části. Nečte Fotky, mikrofon ani Camino Audio.
- Klient po relaunchi věří jen validnímu serverovému snapshotu, 100 % bytů drží jako `Ověřuji`, mobilní grant váže na jednu existující dávku a bez soukromé sítě nemá veřejný fallback. Swift core 19/19, T043 ovladač + oba receivery 28/28, T047/T043 workflow modul 11/11, UI 1/1 a plná projektová brána 1716/1716 PASS.
- T043 PASS v syntetickém rozsahu: Letový režim zachytil relaci `uploading` s 0/13 přijatými částmi; po obnově sítě vznikl jediný objekt daného Assetu, 13/13, 100 663 553 B a shodný SHA-256. Build 1 přitom odhalil zahozené souběžné impulsy a opakované ruční klepnutí; build `Camino Transfer Test` 0.4.0 (2) je koaleskuje a následná celá dávka doběhla automaticky bez dalšího klepnutí. Build 2 je strict podepsaný, nainstalovaný a spuštěný; profil platí do 24. září 2026 a Camino Audio zůstalo nedotčené.
- T043 receiver je zastavený, `/camino-c02b` odebraná, původní Serve přesně obnovený a Funnel vypnutý; všechny tři ověřené důkazy jsou zachované. Oddělený registrovaný T047 workflow používá vlastní stav a audit hashově ověřených částí i nedokončených relací.
- T047 PASS v rozsahu syntetického C02b: první dávka byla zamčená během přenosu a po odemčení se dokončila 13/13; u druhé dávky byl po 1/13 skutečně ukončen proces, serverový stav zůstal 1/13 bez druhého objektu a po ručním relaunchi se doplnily pouze chybějící části do 13/13. Živé potvrzení má 2 relace, 2 ověřené objekty/účtenky, každý 100 663 553 B, celkem 201 327 106 B.
- T047 receiver je ukončený, `/camino-c02b` odebraná, původní Serve přesně obnovený a Funnel vypnutý.
- Míla zvolil kvůli nedostupné cizí Wi-Fi pořadí T049 → T048. Oba testy mají oddělená registrovaná start/token/status/stop workflow a postup v `camino/tasks/C02b_T048_T049_FIELD_PLAN.md`.
- `Camino Transfer Test` 0.4.0 (3) omezuje mobilní i drahou síť u všech HTTPS požadavků na konkrétní povolenou dávku a rozlišuje mobilní rozhraní. Swift 20/20, Python workflow 13/13, UI simulátoru 1/1, podepsaný build, strict podpis a plná projektová brána 1718/1718 PASS. Build 3 se fyzicky spustil a T049 v syntetickém mobilním rozsahu prošel: bez grantu i po zrušení dialogu 0 %, 0/13 a serveru 0 relací; po grantu 13/13, jeden ověřený objekt/účtenka, 100 663 553 B a shodný SHA-256, na telefonu `Ověřeno na Macu`. Nová syntetická dávka grant nezdědila a při ruční synchronizaci zůstala na 0 %, 0/13, 0/2; serveru nepřibyla relace.
- Registrovaný stop T049 obnovil přesnou původní Serve konfiguraci, vypnul vlastní receiver/cestu a ponechal Funnel vypnutý. Jediný ověřený syntetický důkaz zůstal zachovaný. Camino Audio 0.3.0 (4) zůstává nainstalované a nedotčené.
- T048 prošel na fyzickém iPhonu v dostupném syntetickém rozsahu cizí Wi-Fi. Běžný přenos skončil 13/13 a ověřením; po přerušení Wi-Fi zůstaly klient i server na 2/13 bez objektu a po návratu se bez dalšího stisku doplnily jen chybějící části. S vypnutým tailnetem nevznikla serverová relace ani veřejný fallback; po obnovení Tailscale se bez dalšího stisku dokončila třetí dávka. Finále má 3 ověřené relace, objekty a účtenky, každý 100 663 553 B se shodným SHA-256. Captive portal zůstává NEOVĚŘENO, protože použitá síť jej neměla. Registrovaný stop vypnul receiver i vlastní Serve cestu, přesně obnovil původní Serve a ponechal Funnel vypnutý.
- T050 PASS v syntetickém fyzickém rozsahu na `Camino Transfer Test` 0.4.0 (3): první běh zachytil jen finále a nebyl vyhlášen PASS; druhý oddělený běh má video `Ověřuji` při 100 % a 13/13 současně se serverovým `verifying` a 0 objekty/účtenkami. Teprve potom vznikl jeden hashově ověřený objekt a účtenka o 100 663 553 B a telefon ukázal `Ověřeno na Macu`. Oba běhy jsou potvrzeně zastavené, původní Serve přesně obnovený, Funnel vypnutý a soukromé důkazy zachované mimo Git. Přípravná sada 32/32 a brána 1719/1719 PASS; kód se při fyzickém testu neměnil.
- Při návratu aplikace z Ovládacího centra se čekající mobilně povolená dávka podle Míly spustila bez klepnutí na `Synchronizovat nyní`. Kód volá při aktivaci `reconcile()`, takže je to vysvětlení odpovídající pozorování, ne důkaz absence dotyku z videa. Video také zachytilo krátké `Vyžaduje pozornost` a bezpečný retry před finálním PASS. Následné rozhodnutí a oprava jsou v dalším bodě.
- Míla zvolil vědomý první start nové dávky po mobilním grantu. Build `Camino Transfer Test` 0.4.0 (4) má trvalou bránu v journalu: grant sám, návrat aplikace ani změna sítě nezahájí dosud nespouštěnou dávku; `Synchronizovat nyní`/`Pokračovat` ji autorizuje. Po prvním startu zůstává retry a obnova; bez mobilního grantu zůstává automatická Wi-Fi. Starší journal zachovává obnovu. Na Macu Swift 22/22, simulátorový UI test, nepodepsaný iOS build a plná projektová brána 1719/1719 PASS.
- Mílou schválené p+n dorovnalo vzdálený soví commit se shodným obsahem běžným sloučením bez přepisu historie. Funkční balíček 17 commitů byl pushnut na GitHub po plné bráně 1719/1719. Řízené nasazení `4a965ccb` do Cockpitu má účtenku s novým PID, shodou kódového otisku a smoke 5/5. Závěrečný dokumentační checkpoint a konečný stav `main` se ověřují živým auditem, ne tímto historickým ID.
- Build 0.4.0 (4) byl 19. 9. podepsán místním vývojovým týmem a aktualizací stejného bundle ID nainstalován na připojený iPhone 14 Plus. Přísné ověření podpisu, shoda týmu s buildem 3, platný profil zahrnující iPhone a seznam aplikací s verzí 4 prošly; Camino Audio 0.3.0 (4) zůstává nainstalované. Oddělený podepsaný build 3 na Macu zůstal zachovaný. Cílený postup A/B a výsledek jsou v `camino/tasks/C02b_BUILD4_FIRST_START_FIELD_PLAN.md`.
- Cílený fyzický průchod buildu 4: část A PASS, protože mobilní grant, návrat z Ovládacího centra ani obnova sítě nespustily novou dávku (telefon 0/13, server 0 relací). V části B vědomý start vytvořil jednu relaci, Letový režim zachoval mezistav 1/13 bez finálního objektu a po nuceném ukončení a otevření aplikace s dostupnou sítí přenos bez dalšího klepnutí doběhl. Telefon potvrdil `Ověřeno na Macu`; server jednu ověřenou relaci/objekt/účtenku, 13/13, 100 663 553 B a shodný SHA-256. Otevření aplikace ještě bez sítě neproběhlo, proto úplný PASS B netvrdíme. Míla zvolil neopakovat další mobilní dávku kvůli přerušení spojení s chatem v Letovém režimu a spotřebě dat. Potvrzený stop přesně obnovil původní Serve, vypnul vlastní cestu/receiver a zachoval důkaz; Funnel je vypnutý. Kód se při testu neměnil.
- C03a je referenční doménový kontrakt v `camino/domain/` a `camino/docs/C03a_DOMAIN_CONTRACT.md`: stabilní offline ID Trip/Day/Moment/Asset, append-only metadata a textové revize, přesný čas s původním offsetem, nejistý import a volitelná poloha. Podle U15 vzniká samostatná Úvaha vždy `owner_only`, vložení do deníku vyžaduje vědomou prioritní revizi a kandidáty Vieweru vybírá jen poslední serverem přijatý stav; neznámý nebo konfliktní stav se zavře. Cílené syntetické testy 9/9 a plná brána 1728/1728 PASS. C03a není zatím iPhone/server/Viewer runtime a fyzické akceptační testy nejsou PASS.
- C03b má lokální verzovaný JSON kontrakt `/api/v1/` a soukromé SQLite úložiště pro metadata, manifesty Assetů a append-only revize. Souvislé operace jediného deklarovaného zařízení dostávají trvalé účtenky; shodné bajty jsou idempotentní. Konfliktní kandidát se zachová bez přepisu a blokuje referenční Viewer výběr. Řízená obnova mění epochu a porovnává inventář Momentů bez automatického odblokování. Schéma OpenAPI, 12 syntetických kontraktních testů a plná projektová brána 1740/1740 prošly. Jde o referenční kontrakt bez síťového listeneru a produkční integrace.
- C04a má první samostatnou iPhone aplikaci `camino/app/` s offline Core Data evidencí Trip/Day/Moment, oddělenou Zkouškou, hlavní obrazovkou, časovou značkou a dnešními Momenty. Výchozí režim běžných Momentů je podle D02 `diary`, volba trvá přes restart a nemění staré záznamy. Úvaha vzniká podle U15 vždy `owner_only`; soukromí Komentáře lze během nahrávání změnit pro celý Moment. Přijaté C01c audio jádro se používá přímo bez migrace jeho prototypových dat: trvalý audio záměr vzniká před mikrofonem, ověřené dokončené části se idempotentně navazují po restartu a neznámé soubory zůstávají zachované. Testy 8/8 Swift, 1/1 UI simulátoru a nepodepsaný iOS build prošly. Následná fyzická instalace a průběžná C04b přejímka jsou popsané níže; produkční synchronizace zůstává neověřená.
- C04b T013 fyzicky PASS podle Mílova potvrzení na integrované aplikaci: vědomě tichý klip má trvalý štítek a při odepřeném mikrofonu se běžné video samo nepřepnulo na tiché; tichý klip zůstal dostupný jen po výslovné volbě. Výsledek odpovídá návrhu a nevyžaduje změnu kódu.
- C04b T014 fyzicky PASS podle Mílova potvrzení: zámek telefonu, odchod z aplikace i přijatý krátký hovor ukončily rozběhnuté video bez samovolného pokračování. Zachované klipy byly přehratelné a pravdivě označené jako částečné; hovor se do videa nezaznamenal. Oprava kódu není potřeba.
- C04b T009 fyzicky PASS podle Mílova potvrzení: odmítnutá kamera zobrazila vysvětlení a `Zpět`, zatímco `Komentář` i místní deník dál fungovaly. Oprava kódu není potřeba.
- C04b T060 má bezpečnou fyzickou část PASS podle Mílova potvrzení: při běžném volném místě nebylo falešné varování, krátké video se normálně dokončilo a přehrálo a starší položky zůstaly zachované. Celý T060 zůstává částečný: skutečné nízké místo před/během audia, videa a textu nebylo na hlavním iPhonu vyvoláno.
- C04b low-space/thermal hardening je lokálně hotový: společná injektovatelná politika varuje pod 2 GiB, blokuje nový video Start pod 1 GiB, foto/audio pod 512 MiB a pod rezervou bezpečně dokončí běžící audio/video. Krátká značka se dál pokusí o skutečný zápis; starší originály se nemažou. Video při vážném tepelném stavu varuje a při kritickém nový Start blokuje nebo běžící klip ukončí bez skryté změny kvality. Swift 17/17, UI simulátoru 3/3, nepodepsané simulátorové i generic iOS buildy a plná projektová brána 1740/1740 PASS. Jde o syntetický důkaz; hardening zatím není na iPhonu a celý fyzický T060 zůstává částečný.
- C04d je hotové bez změny Core Data schématu. Deník přidal výběr dne, filtry, detail Momentu, odolný textový koncept, append-only historii revizí s předností lidské úpravy, vědomé uvolnění Úvahy, zamknutí, skrytí/obnovu, přesun kapitoly se zachovaným původním časem a samostatný soukromý doplněk navázaný na rodičovský Moment. Budoucí serverové operace mají trvalé pořadí a stav `čeká na server`; Důležité zůstává lokální, protože C03b v1 pro ně nemá operaci. Swift 22/22, UI simulátoru 4/4, nepodepsaný generic iOS build a plná brána 1740/1740 PASS. Zdroj `e3868100` byl pushnut na `origin/main`; podepsané Camino 0.1.0 (2) prošlo strict kontrolou, aktualizací stejného bundle ID, instalací a spuštěním na iPhonu 14 Plus / iOS 26.6.1 bez ztráty starších C04b dat.
- C05a má lokální produkčně orientovaný serverový checkpoint: přijatý C03b Asset manifest je autorita, FastAPI streamuje nejvýše 8MiB části do soukromého úložiště, SQLite/souborový journal bezpečně obnovuje mezery a stav `verified` vzniká až po serverovém ověření celé délky a SHA-256. Owner tokeny jsou odvolatelné, ukládá se jen jejich hash a správa nemá síťovou cestu. Proces odmítá veřejný bind a smí poslouchat jen na loopbacku. Registrovaný smoke `20260923T205907Z-e64b0346` prošel 12/12 kontrolami přes skutečné loopback HTTP: 1 048 699 B v 5 částech, retry, předčasná blokace finalizace, celý hash, idempotentní finalizace, odvolání obou tokenů a restart se zachovaným `verified`. Core + C03b 23/23, FastAPI 4/4, smoke workflow 4/4 a plná brána 1763/1763 PASS. Serve, Funnel, iPhone, push a nasazení zůstaly beze změny.
- C05b je dokončené v session-owned fyzickém rozsahu integrované aplikace. Zdroj `d4b49b61` byl pushnut, čisté profilové workspaces byly zarovnány, Cockpit řízeně nasazen se smoke 5/5 a podepsané Camino 0.1.0 (3) nainstalováno bez odinstalace. Zachování dat, T051, T047-A/B, dostupná část T048, T049, T050, T052, T053, T058 a pause jsou fyzicky PASS; captive portal T048 zůstává `NEOVĚŘENO`. Konečný redigovaný důkaz má 104 operací, 41 Momentů, 45/45 ověřených médií a 214 555 219 B. Registrovaný stop obnovil původní Serve, zastavil vlastní proces, odvolal token a ponechal Funnel vypnutý. Uzavírací oprava přímého workflow vstupu, portu 8767 a `copy_url` prošla plnou bránou 1770/1770.
- C05c je implementované nad stejným journalem a zdroj `f0f714f4` je pushnutý. **Telefon / Mac / Další záloha / AI** jsou čtyři samostatné stavové osy; stav Macu počítá úplné Momenty odděleně od operací, médií a bajtů. Bez C06b produkce říká, že další záloha není ověřená; bez C07 je AI vypnutá a UI připomíná, že přepis není záloha. Swift 33/33, cílené UI 2/2, generic iOS build a plná projektová brána 1770/1770 PASS. Podepsané Camino 0.1.0 (4) prošlo strict podpisem, kontrolou týmu a profilu a bylo bez odinstalace nainstalováno a spuštěno na iPhonu 14 Plus. T054/T055 zůstávají syntetické a fyzická akceptace C05c čeká.


## Zdroje a návaznost

- Kořen projektu: `camino/`, instrukce `camino/AGENTS.md`.
- Autoritativní podklady: `camino/CAMINO_podklady_v0.5/README_v0.5.md`,
  `CAMINO_funkcni_specifikace_v0.5.md`, `CAMINO_Codex_v0.5.md`, akceptační
  scénáře a novější `camino/docs/V05_PRIVACY_AMENDMENT.md`.
- Kanonický handoff: `memory/handoffs/workstreams/project-camino.md`.
- Kanonický TVBCP: `memory/tvbcp/workstreams/project-camino.md`.
- Původní balíčky v0.4/v0.5 se nemění; nové auditní a vývojové výsledky patří mimo ně.
- Katalogové přidání samo neotevírá soukromé vlákno. To vznikne až při otevření projektu.

## Pevná pravidla

Originály jsou neměnné, bez automatického mazání. Offline záznam nečeká na síť,
GPS ani AI. `Do deníku` je po doručení serveru způsobilé pro soukromý Viewer
Jany; `Jen pro mě` vylučuje Viewer, všechny filmy a rodinné výstupy. Samostatná
Úvaha začíná vždy `Jen pro mě`. Externí přepis není důkaz zálohy a lidskou
revizi AI nepřepíše.
Po každém Mílou oznámeném výsledku fyzického testu Adam bez další žádosti
vyhodnotí stav, řekne, zda je potřeba vývoj, a rovnou dá přesné podmínky, postup
a kritéria PASS následujícího neprovedeného testu. Shoda s návrhem sama změnu
kódu nevyvolává; FAIL se nejdřív doloží a opraví v aktuálním rozsahu.

## Rizika a otevřeno

- C01a přijato, ale širší brány G0/G1/G8 a terénní připravenost zůstávají nesplněné.
- C01b přijato v prototypovém rozsahu. Vítr a plná integrace T021 v C04 čekají; jeden nevysvětlený nereprodukovaný tichý úsek z prvního T059 zůstává rizikem.
- C01c je přijaté v prototypovém rozsahu po T022/T023. Čtyři fyzicky poslechnuté 55s přechody nevykázaly mezeru ani opakování a dva pády doložily pravdivou obnovu; nejde však o dlouhodobý terénní nebo spotřební test ani o plný databázový T061.
- C02a je přijaté v prototypovém rozsahu po lokálních testech a privátním HTTPS smoke. Smoke byl spuštěn z téhož Macu přes tailnet DNS; nedokládá iPhone, cizí síť, přerušení velkého souboru ani trvalou službu. Standard-library receiver zůstává izolovaný experiment; produkční cíl je FastAPI v samostatném prostředí Camina.
- C02b má fyzický PASS T043, T047 a T050 v syntetickém rozsahu, syntetické mobilní části T049 a tří dostupných síťových podscénářů T048. Captive portal T048 zůstává NEOVĚŘENO; receiver není produkční služba ani záloha skutečných médií.
- Starší C02b T049 harness neměl kameru; integrované C05b T049 s novým skutečným videem je PASS. Serverový počet bajtů není měření spotřeby operátora a retry může přenést více dat.
- T050 prošlo díky souběžnému důkazu telefonu a serveru v 14s okně; soukromé video obsahuje soukromou adresu, proto se necommitovalo. Oprava neočekávaného startu je na iPhonu fyzicky ověřená v části A; offline znovuotevření během části B zůstalo neověřené. Krátké `Vyžaduje pozornost` před dřívějším retry má neznámou příčinu.
- Lokální zámek je v C04a uložený na telefonu, ale server jej vynutí až po přijetí revize; již vydanou cizí kopii neodvolá. C08 musí kontrolovat aktuální oprávnění při každém výdeji média. C04a zatím nemá synchronizaci C05 ani Viewer C08, takže U15 není ověřená provozní ochrana.
- C03b/C05 má fyzický důkaz identity zařízení, odvolatelného tokenu, privátního HTTPS, přijetí a hashové finalizace médií, T053 a T058. C06b stále musí dodat skutečnou druhou kopii a obnovu; porovnání po obnově zatím zahrnuje Momenty, ne celý inventář médií, a T044/T045 nejsou tímto uzavřené.
- Integrovaná C04d je fyzicky přijatá v dostupném lokálním rozsahu a C05b předává podporované revize do C03b API. T038 zůstává jen synteticky doložené bez produkční AI; Viewer části T040/T096 čekají na C08. T007 a plné T060 zůstávají částečné; hlavní iPhone se uměle nezaplňuje ani nezahřívá. Synchronizace není druhá záloha a hvězdička se bez C03b operace stále nesynchronizuje.
- C05b fyzický průchod dokládá zámek, force quit, ztrátu/obnovu tailnetu, mobilní dávku a UX na tomto iPhonu. Nedokládá captive portal, dlouhodobý spravovaný provoz, párování, druhou kopii ani obnovu; session-owned server není C06a služba ani C06b záloha.
- C05c odděluje pravdivost stavů, ale nevytváří druhou kopii ani AI výsledek. Automatické T054/T055 nejsou fyzický nebo produkční PASS; skutečné konce čekají na C06b/C07.
- Testovací vzorky mají místní originál a session-owned ověřenou kopii na Macu; nejsou to ostrá média ani záloha. Žádná AI, Viewer export nebo automatické mazání.
- C05b fyzická přejímka proběhla na časově omezeném vývojovém podpisu. U01–U15 se bez nového rozhodnutí neotevírají.

## Další krok

Krátce otevřít syntetický náhled M1 a přehrát audio/video. Potom M2 podle
`camino/docs/TRAVEL_MVP_PLAN.md`, včetně minimálního přenosu pořadí
audiočástí před ostrými dlouhými nahrávkami. Zbývající C05c spojit s M2/M4.
Nasazení, čtecí oprávnění Jany a síťové změny zůstávají samostatné.

Historický doklad založení:
Ověření založení: 56/56 testů integrace (54 + 2 profilové testy) a rychlá statická brána OK.
Publikační plná brána a finální nasazení se ověřují registrovaným živým auditem;
tento zápis předchází schválenému push a nasazení.

### 2026-09-14 23:26 CEST — C00, Xcode a checkpoint po recovery záloze

Hotovo:

- C00 a samostatně schválená instalace Xcode dokončeny; projektové předání dorovnáno na skutečný stav.
- Před úklidem vznikla ověřená recovery záloha `20260914_231439`; dokumenty Camina zachované a porovnané pomocí SHA-256.

Rozhodnutí:

- Míla zadal nejdřív ostrou zálohu, potom úklid repozitáře. Úklid tvoří lokální dokumentační checkpoint bez mazání; push ani nasazení nejsou součástí tohoto kroku.
- U01–U11 beze změny. C01a se automaticky nezahajuje.

Další krok:

- Po výslovném zadání C01a připojit odemčený iPhone a ověřit rozpoznání, kompatibilitu a podpis pro malý audio prototyp.

Navrhované další kroky:

- Nahrát, bezpečně dokončit a přehrát krátký neutrální vzorek na skutečném telefonu; server není vstupní podmínka.

Technický důkaz:

- `camino/docs/ENVIRONMENT_AUDIT.md`, `DECISIONS.md`, `XCODE_INSTALLATION.md` a `camino/tasks/C01a_AUDIO_PROTOTYPE.md`.
- Instalační kontroly Xcode/first launch/iPhone SDK prošly; build a fyzické audio testy NEPROVEDENO.
- Recovery: 63 295 souborů, 28 892 kopírováno, 34 360 hardlinků, 43 symlinků, 0 přeskočeno; zkušební obnova AGENTS.md se shodným SHA-256.
- Závěrečná plná kontrolní brána checkpointu: 1684/1684 testů OK; syntaxe a Git safety check OK. Nejde o testy aplikace Camino.

### 2026-09-15 08:19 CEST — C01a: první prototyp, telefon připraven, build blokován

Hotovo:

- Malý prototyp Start/Stop, skutečný vstup, místní evidence a přehrání; 25 testů logiky a syntetického audia prošlo.
- Míla připravil důvěru a Developer Mode; přímý audit potvrdil párování, spojení a vývojové služby telefonu.

Rozhodnutí:

- Na Mílův pokyn pokračovat ve vývoji zahájeno pouze C01a. Žádná placená AI ani další etapa.
- Přímá kompilace není náhrada Xcode buildu, instalace nebo fyzického poslechu. Celý krok zůstává BLOCKED.

Další krok:

- V Xcode → Settings → Components ověřit a zpřístupnit Platform Support iOS 26.2, potom zopakovat build připraveného CaminoAudio projektu.

Navrhované další kroky:

- Po sestavení připravit podpis, nainstalovat prototyp a ručně ověřit neutrální vzorky Komentář/Úvaha. Žádná automatická aktivace mikrofonu.

Technický důkaz:

- `camino/docs/C01a_AUDIO_PROTOTYPE_REPORT.md`, `camino/prototypes/audio/README.md`.
- 25/25 XCTest OK; arm64/iOS kompilace/link exit 0, bez warnings; project.pbxproj lint OK.
- Xcode build exit 70: platform support iOS 26.2 chybí; platné signing identity 0. Fyzické testy NEPROVEDENO.
- Plná společná brána před checkpointem: 1684/1684 testů OK; nové Swift testy jsou samostatných 25/25 výše.

### 2026-09-15 13:34 CEST — Zahájení instalace podpory iOS

- Míla po dokončeném úklidu výslovně zadal spuštění instalace.
- Xcode Components: spuštěn balíček iOS 26.2 + iOS 26.3.1 Simulator; živě potvrzen postup stahování 185 MB z 10,47 GB (2 %). Úvodní odhad před spuštěním byl 8,39 GB.
- Před spuštěním 92 116 107 264 B volných (85,79 GiB). Instalační doklad je soukromý, mimo Git.
- Dokončení instalace, nový Xcode build, signing a fyzická přejímka zatím neověřeny; C01a zůstává BLOCKED.
- Další krok: Po dokončení stahování ověřit instalaci iOS Platform Support v Xcode Components a zopakovat nepodepsaný build C01a. Potom dořešit signing, instalaci na iPhone a fyzickou přejímku T015/T017/T025.

### 2026-09-15 15:01 CEST — Podpora iOS a standardní build ověřeny

- Xcode Components a `simctl list runtimes` potvrdily instalaci; iOS runtime 26.3.1 / 23D8133 dostupný.
- `xcodebuild -project camino/prototypes/audio/CaminoAudio.xcodeproj -scheme CaminoAudio -configuration Debug -destination generic/platform=iOS -derivedDataPath <soukromý-build-adresář> CODE_SIGNING_ALLOWED=NO build`: exit 0, BUILD SUCCEEDED.
- Vznikl skutečný balíček CaminoAudio.app s arm64 executable; `codesign` potvrdil, že není podepsaný. Jediné varování: přeskočená extrakce AppIntents metadat, protože target nemá AppIntents.framework.
- SDK/platforma už build neblokují. Zdroje aplikace beze změny; dřívějších 25 testů logiky se bez nové změny neopakovalo.
- Volné místo po instalaci přibližně 69,3 GiB. Platných podpisových identit aktuálně 0; DEVELOPMENT_TEAM v projektu nenastaven. Přihlášení k Apple Account zatím neověřeno.
- Instalace aplikace na telefon, spuštění a fyzické T015/T017/T025 NEPROVEDENO. C01a zůstává BLOCKED na podpisu a fyzické přejímce; C01b nezahájeno.
- Další krok: Nastavit v Xcode Apple Account a vývojový tým pro podpis, potom podepsat a nainstalovat CaminoAudio na iPhone a provést fyzickou přejímku T015/T017/T025.

### 2026-09-15 18:31 CEST — Podpis ověřen, instalace čeká na telefon

- Míla nastavil tým v Xcode. Aktuálně jedna platná podpisová identita; automatický vývojový podpis a profil ověřeny. Účty, certifikáty a identifikátory týmu nejsou v Gitu.
- Podepsaný `xcodebuild` Debug / generic/platform=iOS: exit 0. `codesign --verify --deep --strict` nad CaminoAudio.app: exit 0. Vývojový profil platí do 2026-09-22 18:16 CEST, obsahuje jedno zařízení.
- První build v projektovém data/private skončil na FinderInfo u .app. Nový DerivedData adresář v /private/tmp problém odstranil bez změny zdrojů či odstraňování atributů originálů. [Apple QA1940](https://developer.apple.com/library/archive/qa/qa1940/_index.html).
- Volba týmu z Xcode přesunuta do existujícího mechanismu LocalSigning.xcconfig; význam verzovaných nastavení projektu je shodný s původním HEAD, zachováno jen formátování Xcode.
- Poslední devicectl inventura: iPhone 14 Plus odpojený; Developer Mode enabled je evidovaný stav, nikoli důkaz aktuálního spojení. Instalace, spuštění a fyzický poslech NEPROVEDENO; C01a zůstává BLOCKED.
- Další krok: Připojit a odemknout iPhone, ověřit dostupnost zařízení a nainstalovat podepsaný CaminoAudio.app. Potom provést fyzickou přejímku T015/T017/T025; nahrávání zahajuje uživatel vědomým Start.

### 2026-09-15 18:36 CEST — Aplikace nainstalována, spuštění odmítnuto

- iPhone 14 Plus živě ověřen: wired, tunnel connected, Developer Mode enabled. Zařízení odpovídá vývojovému profilu; podpis znovu ověřen strict kontrolou.
- `devicectl device install app`: exit 0, success, přesný bundle cz.pythonmf.camino.audio.prototype v installedApplications. Instalace na telefon PASS.
- `devicectl device process launch`: exit 1, FBSOpenApplicationErrorDomain / Security. Hlášení uvádí podpis, oprávnění nebo nepotvrzenou důvěru profilu; vzhledem k platnému podpisu a úspěšné instalaci je dalším krokem ruční kontrola důvěry. Příčina zatím není definitivně potvrzena.
- Spuštění, UI, mikrofon a fyzický poslech NEOVĚŘENO; C01a stále BLOCKED, C01b nezahájeno. Žádné nahrávání nebylo spuštěno.
- Další krok: Na iPhonu potvrdit důvěru vlastnímu vývojářskému účtu v Nastavení → Obecné → VPN a správa zařízení. Potom ověřit spuštění Camino Audio a provést fyzickou přejímku T015/T017/T025.

### 2026-09-15 18:39 CEST — Míla potvrdil otevření aplikace; zadal c+p+n

- Míla výslovně potvrdil, že se Camino Audio na iPhonu otevřelo. Otevření je potvrzení uživatele; nejde o automaticky ověřený průchod UI, mikrofon ani poslech. Předchozí blokace spuštění již podle tohoto potvrzení nebrání otevření.
- Podepsaný build, strict podpis a instalace mají strojové doklady; profil platí do 2026-09-22 18:16 CEST. Ruční T015/T017/T025, oba audio vzorky a poslech zůstávají NEPROVEDENO, C01a není přijaté.
- Míla zadal nejprve commit + push + nasazení aktuálního balíčku do Cockpitu. Autorizace zahrnuje čekající lokální commity a tento redigovaný stav; po c+p+n se zatím další vývoj ani nahrávání nespouští.
- Doklad výsledku c+p+n: aktuální GitHub batch audit, plná brána a kanonická simple-main deployment receipt s novým PID, shodou otisku a smoke 5/5; historické nasazení není důkaz tohoto kroku.
- Další krok: Po uzavření schváleného c+p+n pokračovat ruční přejímkou C01a na iPhonu: T015/T017/T025, neutrální krátký Komentář a Úvaha, Stop a poslech; nahrávání zahajuje Míla. C01b nezahajovat.

### 2026-09-15 19:15 CEST — Uživatelské zkoušky krátkého audia

- Zařízení: iPhone 14 Plus / iOS 26.6.1; Camino Audio 0.1.0 (1), instalovaný podepsaný Debug build z 15. září. Níže je svědectví Míly z řízených kroků v konverzaci, nikoli měření na dálku.
- Komentář: podle potvrzení běžel čas, reagoval ukazatel signálu, Stop dokončil uložení a celý záznam byl slyšet včetně začátku a konce. Zadáno asi 30 s; skutečná délka a stav sítě nebyly změřeny.
- Úvaha: Míla potvrdil všechny kroky zkoušky v režimu Letadlo s vypnutou Wi-Fi, včetně uložení a poslechu. Zadáno asi 30 s; skutečná délka nebyla změřena.
- Opětovné otevření po ukončení přes přepínač aplikací: oba dokončené vzorky zachovány a přehratelné, mikrofon se sám nespustil — uživatelský PASS. Není to zkouška pádu během zápisu.
- Odebrání oprávnění v Nastavení: aplikace oznámila zakázaný mikrofon; po povolení vše fungovalo — uživatelský PASS tohoto scénáře. První odmítnutí systémového dialogu tím není ověřeno; samovolný Start po změně oprávnění nebyl v poslední odpovědi zvlášť popsán.
- T015 částečně ověřeno (oba typy a poslech, offline výslovně jen Úvaha), T017 částečně (signál a hlas, bez potvrzení názvu vstupu), T025 částečně (odebrání/povolení v Nastavení). Neoznačovat celé scénáře za PASS.
- Přesné délky, velikosti a SHA-256 telefonních vzorků dosud nezjištěny; obsah ani soubory nahrávek se nepřenášely. Žádný hlášený funkční FAIL, ale C01a zatím formálně nepřijato; G0/G1 neuzavřeny.
- Dřívější c+p+n d573e90c dokončeno: 1684 testů, šest commitů pushnuto, canonical deployment receipt deployed a smoke 5/5. Tento nový zápis výsledků vzniká až po tomto nasazení a je určen k místnímu commitu.
- Další krok: Doplnit krátký Komentář bez internetu a potvrdit název zobrazeného vstupu. Potom doplnit doklady vzorků a přesný scénář prvního odmítnutí oprávnění T025; dosavadní výsledky neopakovat bez důvodu. C01b nezahajovat.

### 2026-09-15 19:25 CEST — Oprava zobrazení průběhu přehrávání

- Míla po doplňujícím testu potvrdil přehrání Komentáře a nahlásil chybějící průběh. Snímek IMG_0503.PNG ukazuje režim Letadlo, Přehrávám, čas 00:30, název Mikrofon iPhonu a uložený Komentář 00:30. Obrázek nebyl kopírován do Gitu. Sám nedokládá pohyb času ani vypnutí Wi-Fi; přehrání potvrzuje uživatel.
- Příčina ověřena v kódu: společná obrazovka při poslechu dál zobrazovala elapsed posledního záznamu, vstup a mikrofonní meter. Playback tick pouze hlídal konec, nečetl pozici přehrávače.
- Oprava: AVAudioPlayer.currentTime a duration přes AudioDriver; samostatný stav přehrávání v controlleru a oznámení změny při každém odečtu. SwiftUI při poslechu zobrazuje uplynulý/celkový čas a modrý průběh místo údajů mikrofonu. Žádné dopočítávání času podle timeru. [Apple currentTime](https://developer.apple.com/documentation/avfaudio/avaudioplayer/currenttime).
- Ověření: 28/28 Swift XCTest, podepsaný Debug xcodebuild generic/platform=iOS exit 0 a codesign --verify --deep --strict exit 0. Tři nové testy pokrývají skutečnou pozici vs. čas záznamu/nástěnné hodiny, chybné hodnoty a Stop/opakování/odchod do pozadí; rozšířen test přirozeného konce.
- Zápis a formát médií se nemění. Nová verze zatím NENÍ nainstalovaná na iPhonu; ruční UI/poslech opravy NEOVĚŘENO. Před aktualizací čeká potvrzení, že nahrávání i přehrávání stojí. Existující vzorky zachovat, aplikaci neodinstalovávat.
- T015: doplňující Komentář přehrán podle uživatele, screenshot v režimu Letadlo; offline test proběhl podle zadaného postupu, samostatný technický důkaz vypnuté Wi-Fi chybí. T017: název vstupu Mikrofon iPhonu nyní doložen snímkem (při poslechu šlo o zachovaný údaj záznamu). Přesná metadata vzorků a první odmítnutí systémového dialogu T025 zůstávají otevřené.
- Další krok: Při zastaveném záznamu i přehrávání aktualizovat aplikaci v připojeném iPhonu a ručně ověřit běžící čas/průběh, Stop a opakované přehrání existujícího vzorku. Potom doplnit zbývající doklady C01a a první odmítnutí oprávnění; C01b nezahajovat.

### 2026-09-15 20:15 CEST — Přerušení poslechu, práce bez telefonu

Hotovo:

- Poslech po události přerušení ihned skončí a obrazovka přizná přerušení; další poslech vyžaduje Přehrát. Čas i průběh se vynulují.

Rozhodnutí:

- Na Mílův pokyn pokračováno bez připojeného telefonu v opravách C01a. C01b nezahájeno; bez změny formátu a zápisu médií.

Další krok:

- Po připojení telefonu a zastavení záznamu/poslechu aktualizovat aplikaci a ověřit průběh, Stop, opakované přehrání a přerušení poslechu.

Navrhované další kroky:

- Doplnit metadata neutrálních vzorků a první odmítnutí systémového oprávnění. Fyzická přejímka C01a zůstává otevřená.

Technický důkaz:

- Regresní test před opravou selhal: přerušení nechalo stav playing. Po opravě 30/30 Swift XCTest; podepsaný Debug xcodebuild a strict codesign exit 0. Dva nové testy ověřují okamžitou reakci bez timeru a opakované události bez automatického spuštění či změny nahrávek.
- Instalace této verze, simulátor a fyzické zkoušky NEPROVEDENO. Starší verze zůstává v iPhonu.

### 2026-09-15 20:20 CEST — Srozumitelné chyby při zahájení poslechu

Hotovo:

- Nedostupný soubor má vlastní hlášení, odlišné od chyby načtení/přehrání. Nastavení mikrofonu se nabízí jen při zakázaném oprávnění. Po chybě lze vybrat jinou nahrávku.

Rozhodnutí:

- Pokračování bez telefonu v C01a; žádné nové projektové rozhodnutí ani zahájení C01b.

Další krok:

- Po připojení telefonu a zastavení záznamu/poslechu aktualizovat aplikaci a ověřit opravený průběh, Stop a opakované přehrání.

Navrhované další kroky:

- Dokončit ruční přejímku včetně oprávnění a metadat neutrálních vzorků.

Technický důkaz:

- 32/32 Swift XCTest, podepsaný Debug xcodebuild a strict codesign exit 0. Dva nové testy: nedostupný soubor bez změny evidence a následný poslech jiného vzorku; nabídka nastavení podle oprávnění i při nesouvisející chybě uložení.
- Pět zdrojových/testovacích souborů; formát ani zápis médií beze změny. Instalace a fyzický retest NEPROVEDENO, C01a stále nepřijato.

### 2026-09-15 20:42 CEST — Ověření rozhraní v iOS simulátoru

Hotovo:

- Dva opakovatelné UI testy ovládají SwiftUI a skutečný AVAudioPlayer: čas i průběh postupují, Stop a opakování fungují; vzorek přežije ukončení aplikace a návrat sám nic nepřehraje. Prohlédnutý snímek ukazuje 00:03 / 00:30, modrý průběh a dostupný Stop bez překryvů.

Rozhodnutí:

- Další práce bez telefonu zůstává v C01a. Samostatné schéma CaminoAudioUITests, pouze tiché syntetické audio a oddělené UUID úložiště. Pomocný kód se překládá jen pro Debug simulátor; návrat aplikace nesmí vytvořit náhradní vzorek.

Další krok:

- Po připojení telefonu a zastavení záznamu/poslechu aktualizovat aplikaci a ověřit opravený průběh, Stop a opakované přehrání.

Navrhované další kroky:

- Dokončit fyzickou přejímku oprávnění a metadat neutrálních vzorků. C01b nezahájeno.

Technický důkaz:

- CaminoAudioUITests: 2/2 PASS, 0 skipped, xcodebuild test exit 0; iPhone 14 Plus simulátor, iOS 26.3.1 / 23D8133, x86_64. Snímek exportován z xcresult a vizuálně zkontrolován. Logy, výsledek a snímek zůstávají mimo Git.
- Dřívějších 32 testů jádra se beze změny jádra neopakovalo. Standardní podepsaný iPhone build a strict podpis OK; testovací vstupní značky nejsou v jeho programu.
- Mikrofon, fyzický poslech, iOS 26.6.1 a instalace aktualizace na telefon NEOVĚŘENO tímto krokem. C01a/G0/G1 stále nepřijato.

### 2026-09-15 21:09 CEST — Aktualizace opravené aplikace na iPhone

Hotovo:

- Po Mílově potvrzení připravenosti aktualizována aplikace na připojeném iPhonu 14 Plus a úspěšně spuštěna. Instalovaná verze zahrnuje opravy průběhu, přerušení a hlášení chyb poslechu.

Rozhodnutí:

- Aktualizace stejného bundle bez odinstalace; před zahájením potvrzen zastavený záznam i poslech. Nahrávání nebylo spuštěno.

Další krok:

- V otevřeném Caminu přehrát existující vzorek a ověřit běžící čas, modrý průběh, Stop a opakované přehrání. Potom doplnit metadata neutrálních vzorků a první odmítnutí oprávnění; C01b nezahajovat.

Navrhované další kroky:

- Po dílčím retestu dokončit fyzickou přejímku C01a; nová etapa není tímto krokem zahájena.

Technický důkaz:

- Zdroj aplikace 259b7476, Camino Audio 0.1.0 (1). Znovu ověřen strict podpis, platný profil a shoda zařízení. Devicectl install i launch: exit 0 / success; inventář potvrzuje přesný bundle aplikace.
- Soukromé identifikátory, instalační doklady a runtime média zůstávají mimo Git. Zachování a poslech konkrétních vzorků po této aktualizaci čekají na potvrzení uživatele; C01a/G0/G1 stále otevřené.

### 2026-09-15 21:18 CEST — Míla potvrdil opravu přehrávání na iPhonu

Hotovo:

- Míla potvrdil, že nové přehrání podle zadaného postupu po Stop začíná od začátku, a následně potvrdil běžící čas i modrý průběh. Regrese z původního snímku je uživatelsky ověřena jako opravená na telefonu.

Rozhodnutí:

- Zkoušku opraveného průběhu neopakovat bez nového důvodu. Celé C01a zatím neuzavírat kvůli zbývajícím dokladům a prvnímu odmítnutí oprávnění.

Další krok:

- Při dostupném odemčeném telefonu doplnit délku a velikost neutrálních vzorků; potom provést první odmítnutí systémové žádosti o mikrofon na samostatné testovací instalaci podle T025. C01b nezahajovat.

Navrhované další kroky:

- Po dokončení těchto dokladů vyhodnotit přijetí C01a.

Technický důkaz:

- Uživatelské potvrzení v této konverzaci, iPhone 14 Plus / iOS 26.6.1, instalovaný zdroj 259b7476. Není to nové automatické měření ani přejímka systémových přerušení.
- Pokus o read-only inventář souborových metadat v kontejneru Camino přes devicectl skončil outcome timeout / exit 2. Délky a velikosti nebyly získány; žádný zvukový soubor se nekopíroval. Kód se neměnil, testy se neopakovaly.

### 2026-09-15 21:25 CEST — Připraven oddělený test mikrofonu, čeká obnovení spojení

Hotovo:

- Sestaven a podepsán Camino Test se samostatným bundle cz.pythonmf.camino.audio.permissioncheck; původní Camino ani jeho úložiště se neměnily. Testovací instalace zatím nezačala.

Rozhodnutí:

- Míla zadal pokračování přejímky a potvrdil připravený telefon. T025 používá novou samostatnou instalaci, aby nebylo nutné odinstalovat původní aplikaci s nahrávkami.

Další krok:

- Po odpojení a opětovném připojení kabelu ověřit živé vývojové spojení s odemčeným iPhonem. Potom dokončit čtení metadat a instalaci připraveného Camino Test pro první odmítnutí mikrofonu; C01b nezahajovat.

Navrhované další kroky:

- V Camino Test ručně odmítnout první systémovou žádost, později povolit mikrofon a ověřit nový vědomý Start. Do té doby T025 neoznačovat za PASS.

Technický důkaz:

- Samostatný Debug build ze zdroje 0fbfd0b3: xcodebuild exit 0, strict codesign exit 0; bundle a jméno ověřeny z Info.plist. Profil do 2026-09-22 21:20 CEST; účty, podpisové identity a balíček zůstávají mimo Git.
- Telefon v inventáři connected, ale živé details/apps skončily timeoutem. Opakovaný nerekurzivní inventář metadat: com.apple.mobiledevice / -402653181, Failed to allocate RSD device. Bez výpisu médií, bez kopírování audia, bez instalace či spuštění nové aplikace.
- Míla dostal požadavek na odpojení/připojení kabelu a ponechání telefonu odemčeného. Odpověď dosud čeká. Kód se neměnil, testy jádra/UI se neopakovaly; oprava přehrávání zůstává uživatelsky potvrzená.

### 2026-09-15 21:37 CEST — Obnovené spojení, Camino Test nainstalován a metadata ověřena

Hotovo:
- Přepojení kabelu nepomohlo. Po Mílou provedeném restartu Xcode živý seznam aplikací uspěl; VPN ani síťová konfigurace se neměnily. Příčina původní chyby RSD není definitivně určena.
- Strict podpis, oddělený bundle a profil pro cílový telefon ověřeny. Instalace a spuštění Camino Test: exit 0 / success; původní Camino i Camino Test přítomné. Profil testovací aplikace platí do 22. září 21:20 CEST.
- Přečteno pouze 5 completed.json a inventář souborů původního Camina. Všech 5 byteCount odpovídá skutečné velikosti příslušného CAF; 48 kHz, mono, interrupted=false. Obsah audia se nepřenášel ani neposlouchal nástrojem.

Rozhodnutí:
- První odmítnutí oprávnění se zkouší v oddělené aplikaci. Instalace sama není fyzický PASS T025. Původní nahrávky zachovány; C01b nezahájeno.

Další krok:
- V nainstalovaném Camino Test dokončit ruční první odmítnutí mikrofonu, následné povolení v Nastavení a nový vědomý Start. T025 a přejímka C01a zůstávají otevřené; C01b nezahajovat.

Navrhované další kroky:
- Po uživatelském výsledku doplnit T025 a vyhodnotit rozsah přejímky C01a; dosavadní úspěšné testy neopakovat bez důvodu.

Technický důkaz:
- Soukromá instalační účtenka latest_permission_check.txt odkazuje na poslední xcode_restart pokus: apps/install/launch/apps_after, 5 metadata copy receipts a file_sizes; git-safe tabulka délek/velikostí je v C01a_AUDIO_PROTOTYPE_REPORT.md.
- Kód aplikace se neměnil; dřívějších 32 testů jádra a 2 UI testy nebyly opakovány. T025 první odmítnutí/povolení zatím uživatelsky NEOVĚŘENO; G0/G1 neuzavřeny.

### 2026-09-15 21:39 CEST — První odmítnutí mikrofonu uživatelsky potvrzeno

- Hotovo / důkaz: Míla po zadání Start → Nepovolovat v samostatném Camino Test potvrdil hlášení zakázaného mikrofonu a že nahrávání nezačalo. Tato část T025 je uživatelský PASS.
- Rizika: následné povolení, návrat bez automatického záznamu a nový vědomý Start v této instalaci dosud NEOVĚŘENO; celý T025 ani C01a nejsou uzavřeny.
- Další krok: V Camino Test povolit mikrofon přes Nastavení, vrátit se a ověřit, že nahrávání nezačne samo. Potom vědomým Start pořídit krátký neutrální vzorek, Stop a přehrát. T025 a přejímka C01a zůstávají otevřené; C01b nezahajovat.
- Kód se neměnil; dřívější testy jádra/UI se neopakovaly.

### 2026-09-15 21:43 CEST — T025 dokončeno, C01a přijato v prototypovém rozsahu

Hotovo:
- Míla potvrdil všechny tři zadané kroky v Camino Test: povolení mikrofonu, návrat bez automatického záznamu a vědomý Start krátkého vzorku, Stop a poslech. Spolu s předchozím odmítnutím jde o uživatelský PASS T025 v C01a.
- Vyhodnocena podmínka přijetí z C01a_AUDIO_PROTOTYPE.md: automatizovaná část A i fyzická část B doloženy, žádný známý otevřený FAIL vedoucí ke ztrátě/přepsání souboru či nevyžádanému mikrofonu. C01a přijato.

Rozhodnutí a rizika:
- Přijetí platí pro krátký foreground prototyp. T015 je splněno jen bez integrace Momentu; zámek, hovory, dlouhý běh a obnova při pádu během zápisu nejsou otestované funkce této etapy. G0/G1 zůstávají nesplněné.
- Nahrávky mají jen místní kopii a prototyp není pro ostrá média. Profil původní aplikace vyprší 22. září 18:16 CEST.

Další krok:
- C01a uzavřeno; vyčkat na zadání C01b pro audio pod zámkem, přerušení a vědomé pokračování. C01b automaticky nezahajovat.

Technický důkaz:
- Fyzické zkoušky: řízené uživatelské potvrzení z dnešní konverzace; výsledky a hranice důkazů v C01a_AUDIO_PROTOTYPE_REPORT.md.
- Dosavadních 32 Swift testů a 2 UI testy simulátoru PASS; podepsaný build, strict podpis, instalace/spuštění a metadata mají místní účtenky. Kód se nyní neměnil a testy nebyly bez nového důvodu opakovány.

### 2026-09-15 21:57 CEST — C01b zahájeno, připraven background audio prototyp

Hotovo:
- Výslovný pokyn Míly zahájit C01b; nové zadání a report. Verze 0.2.0 (2), background audio, explicitní navazující části a pauza, bezpečné omezení nového Start na popředí, lokální oznámení jen při již uděleném oprávnění.
- 47 Swift testů PASS, 2 UI testy PASS; snímek vizuálně zkontrolován. Finální podepsaný build a strict podpis PASS, správné UIBackgroundModes. Plná projektová brána PASS, 1684/1684 testů.

Rozhodnutí:
- Změna ochrany platí jen pro nově vytvořené soubory; legacy data bez migrace. Žádný push/deploy, nákup ani C01c. Fyzická přejímka se nenahrazuje simulátorem.

Rizika:
- C01b dosud nepřijato, skutečný zámek/hovor/30 minut/Bluetooth a T059 NEPROVEDENO. Jediný soubor na nepřerušený úsek může být při pádu neúplný; žádná garance záchrany nebo kontinuity segmentů.

Další krok:
- Po potvrzení připraveného telefonu nainstalovat 0.2.0 (2) bez odinstalace a provést nejdřív krátkou zkoušku zámku. Potom T016/T018–T021/T024/T059 podle zadání C01b; C01c nezahajovat.

Technický důkaz:
- C01b_BACKGROUND_AUDIO_REPORT.md, C01b_BACKGROUND_AUDIO.md a soukromá účtenka latest_c01b.txt. 15 nových testů C01b + 32 dosavadních; hlasy ani soukromé identifikátory nejsou v Gitu.

### 2026-09-15 22:03 CEST — C01b 0.2.0 nainstalováno a spuštěno na iPhonu

Hotovo / důkaz:
- Míla potvrdil připojený odemčený telefon a zastavené audio. Aktuální zdroje se shodují s buildovou účtenkou 0d2ae8e0; strict podpis a platný profil pro připojený telefon ověřeny.
- devicectl install a launch: exit 0 / success. Následný živý seznam aplikací potvrzuje hlavní bundle s verzí 0.2.0. Bez odinstalace.
- Inventář před/po: stejné relativní cesty a velikosti všech 15 souborů původních pěti pokusů. Jde o metadata, nikoli porovnání obsahu či hashů; audio se nekopírovalo.

Otevřeno / rizika:
- Míla dostal postup krátkého offline testu zámku; výsledek dosud čeká. Instalace není PASS fyzického zámku, hovoru, Bluetooth ani 30minutového záznamu. C01b/G0/G1 nepřijato; C01c nezahájeno.

Další krok:
- Dokončit krátkou offline zkoušku zámku v nainstalované verzi 0.2.0 (2): asi 30 s pod zámkem se slyšitelným počítáním, Stop a celý poslech. Potom T016/T018–T021/T024/T059; C01c nezahajovat.

Ověření:
- Kód se neměnil; dřívějších 47 Swift testů, 2 UI testy a plná brána 1684 testů nebyly opakovány. Soukromé instalační účtenky jsou pod latest_c01b.txt / latest_install.txt.

### 2026-09-15 22:15 CEST — Krátký funkční test zámku potvrzen

Hotovo:
- Míla potvrdil nahrávání během zámku, pokračování po odemčení a přehrání záznamu v hlavním Camino Audio 0.2.0 (2). Krátké funkční ověření zámku: PASS podle uživatele.

Rozhodnutí:
- Žádné nové rozhodnutí. C01b/G0/G1 zůstávají otevřené; C01c nezahájeno.

Další krok:
- Provést T016: 30 minut záznamu převážně pod zámkem, průběžné neosobní zvukové značky, Stop a celý poslech; doplnit délku/velikost z metadat. Potom T018–T021/T024/T059; C01c nezahajovat.

Navrhované další kroky:
- Po T016 ověřit dostupná sluchátka a přerušení hovorem/změnou vstupu; poté zbývající scénáře C01b.

Technický důkaz:
- Uživatelské potvrzení z fyzického telefonu po instalaci 0.2.0. Přesná délka, velikost, úplnost poslechu a offline režim nejsou touto odpovědí samostatně doloženy; metadata nového vzorku ani aktuální verze iOS nebyly v tomto kroku čteny. Audio zůstalo na telefonu.
- Kód beze změn; automatické testy se neopakovaly. Krátká zkouška neuzavírá 30minutový T016, hovor, sluchátka ani ochranu po restartu.

### 2026-09-15 22:17 CEST — Konec dne, předání a schválené p+n

Hotovo:
- C01a přijato; C01b 0.2.0 (2) nainstalováno. Míla potvrdil krátký test zámku, pokračování po odemčení a přehrání. Dnešní práce je přerušená, 30minutový T016 nebyl proveden.

Rozhodnutí:
- Míla výslovně zadal ukončení dne a p+n celého čekajícího balíčku. Oprávnění zahrnuje tento závěrečný zápis, push na main a řízené nasazení do Cockpitu.
- C01b/G0/G1 zůstávají otevřené, C01c nezahájeno. Testy na telefonu pokračují až při příštím návratu.

Další krok:
- Příště navázat 30minutovým T016 v Camino Audio: režim Letadlo a vypnutá Wi-Fi, převážně zamčený telefon, průběžné hlasové značky, Stop, celý poslech a délka/velikost.

Navrhované další kroky:
- Potom dostupná sluchátka, přerušení hovorem/změnou vstupu a zbývající scénáře C01b.

Technický důkaz:
- 47 Swift testů a 2 UI testy PASS; krátký fyzický test potvrzen uživatelem. Přesná délka/velikost krátkého vzorku a jeho offline režim samostatně nedoloženy.
- Doklad p+n určuje aktuální GitHub batch audit a kanonická simple-main deployment receipt: cílový commit, brána, nový proces, otisk a smoke. Při zápisu tohoto předání p+n ještě probíhá; starší nasazení není důkaz výsledku.
- Profil hlavní aplikace do 2026-09-22 18:16 CEST; audio pouze na telefonu, bez ověřené další kopie. Žádná soukromá média v balíčku.

### 2026-09-16 13:43 CEST — T016 PASS podle Míly

Hotovo:
- Přibližně 30:16 nahrávání v režimu Letadlo, převážně pod zámkem, proběhlo bez problému. Celý záznam se přehrál; T016 je podle uživatelského fyzického testu PASS.
- Přehrávání při zamčené obrazovce neběželo. Background přehrávání není kritériem T016 a nebyla zadána změna rozsahu.

Rozhodnutí a rizika:
- Velikost souboru nebyla sdělena. Verze aplikace, telefon a iOS nebyly v dnešní zprávě znovu čteny; výsledek navazuje na evidovanou instalaci 0.2.0 (2) na iPhone 14 Plus / iOS 26.6.1.
- C01b/G0/G1 zůstávají otevřené. Jediný soubor nepřerušeného úseku není segmentový journal ani garance 60s obnovy; C01c nezahájeno.

Další krok:
- Provést T018 s dostupnými sluchátky, poté T019–T021/T024/T059.

Technický důkaz:
- Uživatelské potvrzení z fyzického telefonu; audio ani soukromý obsah se nekopíroval. Kód beze změn, automatické testy se neopakovaly.

### 2026-09-16 19:46 CEST — T018 PASS, T019 dílčí důkaz

Hotovo:
- T018 PASS podle Míly: AirPods zobrazené jako aktivní mikrofon, několikaminutové záznamy ve stoje i za chůze pod zámkem, bez výpadků a celý poslech OK. Vítr nebyl přítomen.
- Snímek a živá technická metadata opravují T016 na 30:24,406 a 175 147 072 B; 48 kHz mono, dokončeno bez přerušení.
- Odchozí hovor uzavřel první část po 3:08,56 jako přerušenou. Pokračovat vytvořilo nový samostatný soubor 4:53,57 ve stejné session s pauzou 2:25,13. Grafické seskupení je očekávané, soubory se fyzicky neslepily.
- Pozdější záznam mikrofonem iPhonu byl samostatná nová session. Podle Míly byl v kapse výrazně tišší a méně kvalitní.

Rozhodnutí a rizika:
- T019 má jen dílčí důkaz odchozím hovorem; příchozí hovor jednou ignorovat a jednou přijmout čeká. Obsah audia nebyl nástrojem poslouchán.
- T020 nebyl proveden: není doloženo odpojení a opětovné připojení aktivního mikrofonu během běžícího záznamu. C01b/G0/G1 zůstávají otevřené, C01c nezahájeno.

Další krok:
- Dokončit T019, potom T020–T021/T024/T059.

Technický důkaz:
- Připojený iPhone 14 Plus, Camino Audio 0.2.0 (2); CoreDevice inventář a pouze technické `started.json`/`completed.json`. Žádný CAF se nekopíroval ani neposlouchal. Kód beze změn.

### 2026-09-16 20:02 CEST — Automatický návod k dalšímu testu

Rozhodnutí:
- Po každém Mílou oznámeném výsledku fyzického testu Adam bez další žádosti vyhodnotí PASS/FAIL/BLOCKED či dílčí stav, výslovně řekne, zda je potřeba vývoj, a rovnou přidá podmínky, přesný postup a kritéria PASS následujícího neprovedeného testu.
- Pokud chování odpovídá návrhu, další vývoj se jen kvůli dokončenému testu nezahajuje. Při FAIL se nejdřív zachytí přesný projev, potom se opraví C01b a zopakuje dotčený scénář. C01c zůstává mimo rozsah.

Další krok:
- Dokončit T019 příchozím běžným telefonním hovorem jednou ignorovaným a jednou přijatým; potom automaticky předat postup T020.

Ověření:
- Jde pouze o projektové pracovní pravidlo; kód aplikace ani soukromá data se nemění.

### 2026-09-16 20:25 CEST — T019 PASS

Hotovo / důkaz:
- Míla potvrdil PASS ignorovaného i přijatého příchozího hovoru: obě části přehratelné, nic z hovoru v audu a žádné samovolné pokračování.
- Technická metadata potvrzují dvě přerušené první části 44,410 s a 26,798 s a jejich samostatná vědomá pokračování stejné session 21,551 s a 20,999 s, s pauzami 43,153 s a 112,272 s. Všechny jsou 48 kHz mono.
- Jeden dřívější běžně dokončený záznam bez přerušení a continuation byl od T019 oddělen. Žádný CAF se nekopíroval ani neposlouchal.

Rozhodnutí a rizika:
- Chování odpovídá návrhu C01b, oprava ani nový build nejsou potřeba. Poslech a nepřítomnost hovoru potvrzuje člověk; nástroj ověřil jen technická metadata.
- T020–T021/T024/T059, C01b/G0/G1 zůstávají otevřené; C01c nezahájeno.

Další krok:
- Provést T020 změnou skutečně aktivního vstupu během běžícího záznamu; potom automaticky předat T021.

### 2026-09-16 20:39 CEST — T020 PASS

Hotovo / důkaz:
- Odpojení aktivních AirPods přerušilo záznam; první část i všechny navazující části jsou podle Míly přehratelné. Pokračování použilo mikrofon iPhonu, nic se samo neobnovilo a AirPods se staly aktivním vstupem až při dalším vědomém spuštění.
- Metadata potvrzují tři samostatné části jedné session: 34,776 s přerušená, 25,944 s navazující a znovu přerušená, 18,215 s navazující a řádně dokončená; pauzy 28,002 s a 90,312 s, 48 kHz mono.

Rozhodnutí a rizika:
- T020 PASS. Bluetooth připojení není důkaz aktivního vstupu; AirPods se skutečnou route staly až po vědomé reaktivaci audio session. Oprava ani nový build nejsou potřeba.
- T021/T024/T059, C01b/G0/G1 zůstávají otevřené; C01c nezahájeno. Žádný CAF se nekopíroval ani neposlouchal.

Další krok:
- Provést T021 v prototypovém rozsahu: za běžící Úvahy ověřit zákaz přehrávače a druhého recorderu a návrat z jiné aplikace bez zrušení záznamu. Video/Moment patří až do C04.

### 2026-09-16 21:27 CEST — T021 PASS v rozsahu C01b prototypu

Hotovo / důkaz:
- Míla potvrdil neaktivní volbu typu i přehrávání, nemožnost spustit druhý recorder, pokračování stejné Úvahy po návratu z jiné aplikace, růst času a celý poslech jedné nepřerušené části.
- Metadata poslední Úvahy: 56,350 s, 5 413 696 B, 48 kHz mono, `interrupted=false`, bez continuation. Dřívější samostatná Úvaha 31,717 s byla oddělena jako přípravný pokus.

Rozhodnutí a rizika:
- T021 PASS pouze v rozsahu C01b prototypu. Video/Moment se musí znovu prověřit po integraci v C04. Oprava ani nový build nejsou potřeba.
- T024/T059, C01b/G0/G1 zůstávají otevřené; C01c nezahájeno. Žádný CAF se nekopíroval ani neposlouchal.

Další krok:
- Provést T024, potom automaticky předat T059.

### 2026-09-16 21:43 CEST — Přijetí v0.5 a U15

Hotovo / důkaz:
- Původní balíček v0.5 byl importován beze změny; 6/6 položek interního manifestu odpovídá velikostí i SHA-256 a lokální ZIP je přesná kopie Downloads.
- Vznikl závazný U15 dodatek a read-only Viewer readiness audit. Živě ověřeno: Tailscale online, soukromý Serve bez Funnel, Cockpit smoke 5/5, AC bez systémového spánku, FileVault zapnutý.

Rozhodnutí a rizika:
- `Do deníku` je při zapnutém Vieweru po synchronizaci dostupné Janě celé. Samostatná Úvaha vzniká `Jen pro mě` a do deníku se vloží jen vědomou akcí. Původní v0.5 se kvůli manifestu nepřepisuje; rozpor řeší novější dodatek.
- Viewer ani jeho data/služby nebyly vytvořeny. U15 se implementuje v C03/C04, Viewer v C08c–C08f; C01b se tím nerozšiřuje ani nepřebuildovává. G8 zůstává NEPROVEDENO.

Další krok:
- Dokončit T024, potom T059; C01c nezahajovat před uzavřením C01b.

### 2026-09-16 21:48 CEST — Oprava profilového převzetí v0.5

Hotovo / důkaz:
- Whitespace preflight Human–Adam workspace nyní při fast-forwardu používá `.gitattributes` z `FETCH_HEAD`. Nový regresní test pokrývá atribut a importovaný Markdown v témže commitu; 192 souvisejících testů a rychlá kontrolní brána prošly.

Rozhodnutí a rizika:
- Ostatní ochrany synchronizace se nemění. Oprava neignoruje whitespace globálně, nemění remote a nepovoluje merge/divergenci.

Další krok:
- Po lokálním commitu bezpečně zopakovat dorovnání čistých profilů; věcný krok Camina zůstává T024.

### 2026-09-16 22:41 CEST — T024 PASS

Hotovo / důkaz:
- Po nuceném ukončení aplikace za rozpracované Úvahy Míla potvrdil očekávaný relaunch. Snímek ukazuje `Připraveno` 00:00, žádný automatický recorder, jednu neověřenou položku a dostupné přehrání zachovaných částí.
- Metadata potvrzují zachovanou dokončenou session 25,093 s + continuation 2,254 s a novější samostatný pokus s `started.json`, ale bez `completed.json`. Žádný CAF se nekopíroval ani neposlouchal.

Rozhodnutí a rizika:
- T024 PASS; oprava ani nový build nejsou potřeba. Pád nastal v nové samostatné Úvaze, ne v continuation, ale kanonická kritéria T024 jsou splněná.
- Otevřený CAF není označený za zachráněný; C01c segmentace, journal a omezená ztráta zůstávají mimo tento důkaz. T059, C01b/G0/G1 zůstávají otevřené.

Další krok:
- Provést T059; C01c nezahajovat před uzavřením C01b.

### 2026-09-16 23:09 CEST — první T059: ochrana PASS, audio FAIL

Hotovo / důkaz:
- Před prvním odemknutím po restartu byl iPhone pro vývojové služby `unavailable`; soubory se nečetly. Po odemknutí Camino zůstalo `Připraveno 00:00`, nic samo nenahrávalo, počet neúplných položek zůstal 1 a testovací soubor byl přehratelný.
- Míla během zámku mluvil, ale v poslechu byl hlas slyšet jen před zámkem a po odemčení. Účtenka přitom ukazuje jediný dokončený Komentář 53,567 s, 5 146 528 B, 48 kHz mono, bez přerušení. Žádný CAF se nekopíroval ani neposlouchal nástrojem.

Rozhodnutí a rizika:
- T059 je v prvním pokusu FAIL v audio části; ochrana/restart jsou PASS. Souvislá délka dokládá zápis rámců, nikoli slyšitelný signál. Příčina zůstává neurčená.
- Dřívější T016 pod zámkem prošel, proto se před řízenou reprodukcí nemění kód ani build. Token a fronta v C01b nejsou implementované. C01b/G0/G1 zůstávají otevřené, C01c nezahájeno.

Další krok:
- Zopakovat pouze audio část T059 s potvrzeným Mikrofonem iPhonu a přesnými značkami; při opakovaném FAIL zahájit diagnostiku a opravu C01b.

### 2026-09-16 23:21 CEST — T059 PASS po opakování; C01b přijato

Hotovo / důkaz:
- Řízené opakování zachytilo před zámkem, všechny tři značky pod zámkem i po odemčení; jedna nepřerušená část a nic nečekaného podle Míly.
- Metadata potvrzují dokončený Komentář 107,801 s, 10 352 992 B, 48 kHz mono, bez přerušení/continuation. Audio se nekopírovalo ani neposlouchalo nástrojem. Název vstupu nebyl ve výsledné odpovědi zopakován.

Rozhodnutí a rizika:
- T059 PASS po řízeném zopakování a C01b přijato v prototypovém rozsahu; vývoj ani nový build nejsou potřeba. První tichý úsek se nezopakoval, ale zůstává evidovaný jako nevysvětlené pozorování.
- C01c, G0/G1, ostrá terénní připravenost a plná integrace T021 v C04 nejsou tímto uzavřené. C01c se bez nového výslovného pokynu nezahajuje.

Další krok:
- Vyčkat na výslovný pokyn k C01c. Po jeho implementaci bude prvním fyzickým scénářem T022; současný build 0.2.0 pro něj není určen.

### 2026-09-17 07:59 CEST — C01c zahájeno, 0.3.0 nainstalováno

Hotovo / důkaz:
- C01c 0.3.0 (3) přidává jeden nepřerušený input tap, 55s segmenty, journal, obnovu platných částí a pravdivé označení chybějícího konce. Staré C01a/C01b soubory se nemigrují.
- 52/52 Swift testů, 2/2 UI testy dvou 15s částí, podepsaný build a strict podpis PASS. První UI pokus zabil runner před bootstrapem; po čistém restartu simulátoru opakování prošlo.
- Instalace a spuštění na iPhone PASS bez odinstalace. Technický inventář před/po: 111 položek, 28 zahájených, 27 dokončených a 28 legacy CAF; shodný hash cest, velikostí a typu. Audio se nekopírovalo ani neposlouchalo.
- Plná projektová brána PASS, 1685/1685 testů. První průchod měl jediné časovací selhání nesouvisejícího Human–Adam worker testu; cílené opakování 1/1 a následný celý průchod prošly.

Rozhodnutí a rizika:
- Automatické testy nepředstavují fyzický PASS T022/T023. Nový `AVAudioEngine` musí na telefonu znovu doložit route, background běh, kontinuitu a absenci opakování na hranici částí.
- Obnovený otevřený CAF se vždy označuje jako částečný s možným chybějícím koncem. Plný databázový T061 se vrátí v C05a.

Další krok:
- T022 na 0.3.0: nejméně 2:15 neutrálního souvislého zvuku se značkami, nucené ukončení během otevřené části, relaunch bez mikrofonu a celý poslech zachovaného rozsahu. Potom T023.

### 2026-09-17 11:32 CEST — Oprava pádu C01c při Start

Hotovo / důkaz:
- Pět shodných crash reportů určilo příčinu: tap callback zdědil `MainActor` a Swift 6 ho na real-time audio frontě ukončil přes `_swift_task_checkIsolatedSwift`.
- Build 0.3.0 (4) vytváří callback v `nonisolated` helperu. 52/52 Swift testů, 2/2 UI testy, oba arm64 buildy, strict podpis a rychlá statická brána PASS.
- Instalace a launch přes stávající aplikaci PASS. Všech 136 položek před instalací zůstalo shodných; nic se nemazalo, nekopírovalo ani neposlouchalo.

Rozhodnutí a rizika:
- Kontroly Swift 6 se nevypínají. Pět nedokončených pokusů z pádů zůstává zachováno.
- Automatické ověření nenahrazuje skutečný mikrofon; C01c a T022 zůstávají otevřené do krátkého fyzického smoke.

Další krok:
- Na buildu 4 provést 10–15s neutrální Start/Stop, potvrdit růst času/ukazatele a celý poslech. Při PASS pokračovat T022; při FAIL znovu netestovat a získat nový crash report.

### 2026-09-17 11:46 CEST — Krátký fyzický smoke buildu 4 PASS

Hotovo / důkaz:
- Míla potvrdil všechny tři požadované body: aplikace při Start nespadla, čas i ukazatel rostly a po Stop šel nový záznam přehrát.
- Technická účtenka potvrzuje jeden normálně dokončený Komentář 10,7 s, 2 058 496 B, 48 kHz mono, jeden segment, `interrupted=false`, `recovered=false` a bez mezery před segmentem.
- Všech 136 předchozích položek zůstalo shodných v cestě, typu a velikosti; přibylo sedm očekávaných položek nového dokončeného pokusu. Žádný CAF se nekopíroval ani neposlouchal nástrojem.

Rozhodnutí a rizika:
- Oprava okamžitého pádu je fyzicky potvrzená; další vývoj před T022 není potřeba.
- Tento krátký smoke není T022 ani přijetí C01c. Obnova po nuceném ukončení a kontinuita segmentů zůstávají otevřené do T022/T023.

Další krok:
- Provést první průchod T022 na 0.3.0 (4), potom podle výsledku předat opakování v jiné fázi otevřeného segmentu nebo opravu.

### 2026-09-17 13:12 CEST — T022/T023 PASS; C01c přijato

Hotovo / důkaz:
- T022 prošlo ve dvou odlišných fázích otevřené části. Po obou nucených ukončeních se mikrofon sám nespustil, aplikace nabídla pravdivě označenou obnovenou částečnou nahrávku a celý zachovaný rozsah byl podle Míly přehratelný.
- Snímek prvního průchodu ukazuje `Připraveno 00:00`, tři obnovitelné části a 02:18 zachovaného přehratelného rozsahu. Druhý průchod splnil stejná kritéria při pozdějším pádu v otevřené části.
- T023 prošlo souvislým nejméně čtyřminutovým testem. Značky před a po čtyřech 55s hranicích byly podle Míly slyšet jednou, ve správném pořadí, bez opakování, nevysvětlené mezery a useknutí.

Rozhodnutí a rizika:
- C01c 0.3.0 (4) je přijato v prototypovém rozsahu. Další oprava ani nový build nejsou potřeba.
- Tento výsledek není G0/G1/G8, dlouhodobý terénní ani spotřební test. Plný databázový a serverový T061 zůstává C05a.

Další krok:
- Vyčkat na výslovný pokyn k C02a; C01c dále nerozšiřovat.

### 2026-09-17 14:11 CEST — C02a lokální syntetický přijímač

Hotovo:
- Vznikl minimální loopback přijímač syntetického souboru s bearer tokenem, proudovým zápisem, serverovým SHA-256 a create-only objektem i účtenkou.
- Shodný retry nevytvoří duplicitu; rozdílná data pod stejným ID jsou konflikt bez přepsání.

Rozhodnutí:
- C02a zůstává izolovaný standard-library prototyp bez nové závislosti ve sdíleném prostředí Samanthy. Produkční cíl F51 zůstává FastAPI v samostatném prostředí Camina.

Další krok:
- Po checkpointu samostatně autorizovat syntetický smoke přes soukromé HTTPS za Tailscale Serve.

Navrhované další kroky:
- Ověřit správný upload, chybný hash, identický retry a nepřítomnost Funnel či veřejné cesty. T043/T048/T051 ponechat otevřené pro klientskou frontu a navazující etapy.

Technický důkaz:
- `tests.test_camino_receiver` 10/10 PASS. Lokální HTTP pouze v dočasném adresáři; služba nebyla nasazena, Tailscale se neměnil a žádné reálné médium ani skutečný token se nepoužil.

### 2026-09-17 15:19 CEST — C02a privátní HTTPS smoke PASS

Hotovo:
- Dočasná soukromá HTTPS cesta Tailscale Serve předala syntetický soubor loopback přijímači. Server potvrdil vlastní délku a SHA-256, vytvořil právě jeden objekt a jednu účtenku; identický retry neduplikoval a chybné či konfliktní údaje nic nepřepsaly.
- Kořen Cockpitu zůstal dostupný, Funnel nebyl aktivní a po testu byla původní Serve konfigurace přesně obnovena. C02a je dokončené v prototypovém rozsahu.

Rozhodnutí:
- Žádné nové architektonické rozhodnutí. C02a zůstává izolovaný standard-library experiment; produkční cíl zůstává FastAPI v samostatném prostředí Camina.

Další krok:
- Vyčkat na výslovný pokyn k C02b.

Navrhované další kroky:
- V C02b ověřit velký soubor, souborové části, přerušení a chování iOS na cizí síti bez veřejného endpointu. T043/T048/T051 zatím neoznačovat za PASS.

Technický důkaz:
- Přes tailnet HTTPS: health 200; první upload 201; identický retry 200 s `created=false`; chybný hash 422; konflikt 409; úložiště 1 objekt + 1 účtenka se shodným hashem. Cockpit health 200, pouze tailnet, Serve stav po testu shodný s výchozím.

### 2026-09-17 16:53 CEST — C02b druhý checkpoint; iOS harness připraven k instalaci

Hotovo:
- Samostatná aplikace `Camino Transfer Test` vytváří pouze syntetickou dávku 96 MiB + 257 B. Má trvalý journal, Keychain token, jednu background `URLSession`, souborové uploady a nejvýše dvě připravené 8MiB části.
- Po relaunchi znovu porovnává server, 100 % bytů nevydává za ověření a mobilní povolení váže jen na aktuální dávku. Serverový snapshot s cizími či chybějícími indexy odmítá.

Rozhodnutí:
- Harness má vlastní bundle ID a nepřistupuje k Fotkám, mikrofonu ani kontejneru Camino Audio. Force quit neslibuje background pokračování; po ručním návratu proběhne reconciliace.

Další krok:
- Připojit a odemknout iPhone, lokálně podepsat a nainstalovat harness bez odinstalace Camino Audio; potom provést první řízený T043 přes privátní HTTPS.

Navrhované další kroky:
- Po T043 samostatně provést T047–T050 včetně zámku, force quit, cizí sítě, jednorázových mobilních dat a zadrženého serverového ověření.

Technický důkaz:
- Python C02b 10/10, Swift core 18/18, C02a regrese 10/10, UI simulátoru 1/1, nepodepsaný arm64 iOS build a plná projektová brána 1705/1705 PASS.
- Instalace, privátní HTTPS běh i fyzické T043/T047–T050 jsou NEPROVEDENO. Push, nasazení ani Tailscale/Funnel změna neproběhly.

### 2026-09-17 19:58 CEST — C02b nainstalováno; T043 čeká na potvrzení trasy

Hotovo:
- `Camino Transfer Test` 0.4.0 (1) byl automaticky podepsán místním vývojovým týmem, strict ověřen, nainstalován a po odemčení spuštěn na iPhonu 14 Plus / iOS 26.6.1. Samostatný bundle neodinstaloval ani neměnil Camino Audio.
- Přidán registrovaný vratný workflow pro jedinou privátní Serve cestu `/camino-c02b`, loopback receiver, bezpečné předání URL/token přes schránku, read-only důkaz a přesné ukončení se srovnáním původní konfigurace.

Rozhodnutí:
- Síťový zápis se nespustí ad hoc. Přesný `camino_c02b_t043_start` čeká na samostatné potvrzení po zobrazeném náhledu. Funnel se nezapíná a kořen Cockpitu se nesmí změnit.

Další krok:
- Po potvrzení spustit workflow, vložit URL a token do otevřeného harnessu, vytvořit syntetickou dávku a řízeně přerušit a obnovit síť u T043.

Navrhované další kroky:
- Po serverovém `verified` ověřit jediný objekt/účtenku, shodnou délku/hash a obnovu chybějících částí; potom dočasnou trasu registrovaně ukončit.

Technický důkaz:
- Podepsaný generic iOS build a `codesign --verify --deep --strict` PASS; instalace i launch PASS. Vývojový profil harnessu platí do 24. září 2026.
- Cílené workflow testy 4/4; související sada 30/30; plná projektová brána 1709/1709 PASS. Serve/Funnel zůstaly po read-only auditu beze změny; fyzické T043/T047–T050 jsou NEPROVEDENO.

### 2026-09-17 20:08 CEST — První T043 start bezpečně vrácen; entrypoint opraven

Hotovo:
- Potvrzený `camino_c02b_t043_start` skončil před otevřením receiver portu. Přímé spuštění souboru z `app/` vložilo tento adresář na začátek importní cesty a místní `app/email` zastínilo standardní Python balíček `email`.
- Fail-closed rollback odebral `/camino-c02b`, ukončil receiver a nevytvořil aktivní běh. Živý audit potom potvrdil jediný původní Serve handler, žádný listener na portu 8765 a žádnou aktivní Camino cestu.
- Receiver se nyní spouští modulově přes `python -m app.camino_chunk_receiver`; vlastnictví procesu kontroluje stejný modulový podpis a nový regresní test ověřuje, že entrypoint načte standardní `email` správně.

Rozhodnutí:
- Původní potvrzení se po opravě nepoužije automaticky. Opakování stejného síťového workflow vyžaduje nový náhled a nové samostatné potvrzení.

Další krok:
- Znovu zobrazit přesný `camino_c02b_t043_start`; po potvrzení připravit URL/token a pokračovat fyzickým T043.

Technický důkaz:
- Regresní test modulu PASS; cílená sada 31/31 a plná projektová brána 1710/1710 PASS. T043 zůstává NEPROVEDENO, Funnel ani kořen Cockpitu se nezměnily.

### 2026-09-17 20:15 CEST — Druhý start bezpečně vrácen; systémový CA trust doplněn

Hotovo:
- Druhý start potvrdil opravený receiver, ale privátní HTTPS smoke skončil na `CERTIFICATE_VERIFY_FAILED` v Python.org instalaci. Workflow znovu odebralo `/camino-c02b`, ukončilo receiver a nezanechalo aktivní běh.
- Podle LL-025 a existující macOS zkušenosti používá kontrolní `urllib` explicitní `/etc/ssl/cert.pem`; ověřování certifikátu zůstává zapnuté. Přímý tailnet Cockpit health s tímto kontextem vrátil HTTP 200.

Rozhodnutí:
- Přesný příkaz a jeho zápisový rozsah zůstaly stejné; Mílovo potvrzení se použije k dokončení opraveného startu bez třetí žádosti.

Další krok:
- Po checkpointu znovu spustit registrovaný start, vložit zkopírovanou URL a následně token do harnessu a pokračovat T043.

Technický důkaz:
- TLS regresní test zachovává `ssl.create_default_context` a načítá systémový CA bundle. Cílená sada 32/32 a plná projektová brána 1711/1711 PASS; Serve má opět jen původní handler a port 8765 neposlouchá.

### 2026-09-17 21:01 CEST — T043 PASS; fyzický zádrhel fronty opraven

Hotovo:
- T043 fyzicky přerušil upload Letovým režimem při klientských 5 %, 0/13 potvrzených částech a 2/2 připravených. Mac doložil relaci `uploading` s 0/13 přijatými částmi a bez nového finálního objektu.
- Po návratu sítě bylo přijato 13/13 částí; pro testovaný Asset vznikl jediný objekt a účtenka, oba 100 663 553 B, se shodným SHA-256. T043 je PASS v rozsahu syntetického C02b experimentu.
- Build 0.4.0 (2) opravuje zahozené souběžné impulsy reconciliace. Je strict podepsaný, nainstalovaný a spuštěný; následná celá dávka doběhla automaticky bez dalšího klepnutí.

Rozhodnutí:
- Dostupná povolená Wi-Fi může spustit přenos automaticky; `Synchronizovat nyní` je ruční provozní záloha. Souběžné impulsy se koaleskují místo tichého zahození.

Další krok:
- Po samostatném potvrzení registrovaně ukončit T043 receiver a Serve cestu; poté odděleně provést T047 se zámkem a force quit.

Technický důkaz:
- Živý receiver eviduje tři rozdílné ověřené syntetické Assety/účtenky, každý 13/13 a 100 663 553 B; celkem 301 990 659 B. Funnel je vypnutý.
- Swift 19/19, T043 ovladač + oba receivery 28/28 a UI 1/1 PASS; podepsaný build 2, strict podpis, instalace a launch PASS. Plná projektová brána 1713/1713 PASS.


### 2026-09-17 21:23 CEST — T043 ukončeno; oddělené T047 připraveno

Hotovo:
- Potvrzený stop odebral jen `/camino-c02b`, zastavil pouze vlastněný T043 receiver a doložil přesnou obnovu původního Serve. Funnel zůstal vypnutý; tři relace jsou `verified` 13/13 a jejich tři objekty/účtenky zůstaly hashově shodné, celkem 301 990 659 B.
- Připravený T047 workflow používá vlastní soukromý stav a nový prázdný receiver. Read-only audit fail-closed ověřuje relace, stav poslední relace, každý přijatý chunk a finální objekty/účtenky. iOS build 0.4.0 (2) se neměnil.

Rozhodnutí:
- Zámek a force quit se provedou jako dvě různé dávky. Po force quit se nejprve zaznamená serverový mezistav a teprve potom proběhne ruční relaunch a klientská reconciliace.

Další krok:
- Po samostatném potvrzení spustit `camino_c02b_t047_start`, vložit novou URL/token a provést nejprve dávku se zámkem.

Technický důkaz:
- Živý T043 audit: `stopped`, receiver i cesta neaktivní, Funnel vypnutý, 3/3 relace ověřené a 39/39 částí. T047 audit: `INACTIVE`, žádný běh zatím nevznikl.
- T047/T043 workflow modul 11/11, související sada 37/37 a plná projektová brána 1716/1716 PASS.

### 2026-09-18 08:23 CEST — T047 PASS; relaunch obnovil chybějící části

Hotovo:
- První T047 dávka byla testována pod zámkem telefonu. Po odemčení UI pravdivě
  ukázalo mezistav a server dokončil všech 13 částí.
- U druhé dávky byl po přijetí 1/13 částí skutečně ukončen proces. Audit po
  20 s zůstal na 1/13 bez druhého objektu; po ručním relaunchi UI ukázalo
  15 %, 1/13, 1/2 a server doplnil jen chybějící části do 13/13.
- Živé potvrzení má 2 relace, 2 ověřené objekty/účtenky, každý 100 663 553 B,
  celkem 201 327 106 B. T047 je PASS v rozsahu syntetického C02b experimentu.

Rozhodnutí:
- T047 se uzavírá až registrovaným stopem po samostatném potvrzení; T048–T050
  zůstávají oddělené.

Další krok:
- Po potvrzení spustit `camino_c02b_t047_stop`, ověřit přesnou obnovu Serve a
  potom pokračovat T048–T050.

Technický důkaz:
- `receiver_alive=true`, `private_route_exact=true`, `funnel_enabled=false`,
  `object_count=2`, `receipt_count=2`, `verified_match=true`,
  `session_count=2`, `session_verified_count=2`, `latest_session_chunks=13/13`.
- Swift 19/19, T047/T043 workflow 11/11, související sada 37/37 a plná
  projektová brána 1716/1716 PASS. Push ani nasazení neproběhly.

### 2026-09-18 08:29 CEST — T047 ukončeno a Serve obnoveno

Hotovo:
- Registrovaný stop odebral pouze `/camino-c02b`, zastavil pouze vlastněný T047
  receiver a porovnal Serve s přesným stavem před testem.
- Funnel zůstal vypnutý. Dva ověřené objekty/účtenky, dvě relace a celkem
  201 327 106 B zůstaly zachované; syntetický důkaz se nemaže.

Další krok:
- T048–T050 zůstávají samostatné a fyzicky NEPROVEDENO.

Technický důkaz:
- Živý audit po stopu: `phase=stopped`, `receiver_alive=false`,
  `funnel_enabled=false`, `object_count=2`, `receipt_count=2`,
  `verified_match=true`, `session_count=2`, `session_verified_count=2`,
  `latest_session_chunks=13/13`.

### 2026-09-19 23:25 CEST — C03a datový kontrakt a soukromí

Hotovo:
- Čistý referenční model stabilních offline ID Trip/Day/Moment/Asset,
  metadatových a textových revizí, časové provenience a polohy. U15 vynucuje
  soukromý vznik Úvahy a explicitní revizi pro vložení do deníku.
- Výběr Viewer kandidátů vychází jen z poslední serverem přijaté revize;
  neznámá či konfliktní politika se zavře a vynechané položky se nepočítají.

Rozhodnutí:
- Model zůstává oddělený od C01/C02 prototypů. C03a neprokazuje skutečné
  iPhone UI, serverovou persistenci, mediální endpoint ani fyzické T096.

Další krok:
- C03b verzované API, serializace, serverové potvrzení a konflikty.

Technický důkaz:
- Devět syntetických testů C03a a plná projektová brána 1728/1728 PASS.

### 2026-09-20 08:52 CEST — C03b lokální owner API a SQLite revize

Hotovo:
- Přesný JSON kontrakt v1, OpenAPI a referenční SQLite ukládají souvislé
  operace, metadata, manifesty, textové i metadatové revize a trvalé účtenky.
  Opakování shodných bajtů je idempotentní, konflikty jsou zachované a blokují
  výstupy. Po řízené změně epochy se jen porovná inventář Momentů.

Rozhodnutí:
- Míla zadal zkusit verzované API a ukládání revizí. Lokální kontrakt nemá
  síťový listener ani nepřepisuje izolované C01/C02 prototypy.

Další krok:
- Po samostatném zadání C04a napojit místní úložiště a hlavní obrazovku.

Navrhované další kroky:
- C05a/C06b zajistí produkční privátní server, skutečná média a obnovu;
  C08 ověří vynucení soukromí. T048 a plné T049 zůstávají oddělené.

Technický důkaz:
- 12/12 syntetických kontraktních testů, validní OpenAPI a plná projektová
  brána 1740/1740 PASS. Bez push, nasazení a iPhone instalace.

### 2026-09-20 09:30 CEST — C04a místní aplikace a propojení audia

Hotovo:
- Nový `camino/app/` bundle s Core Data Trip/Day/Moment, offline přípravou
  cesty, Zkouškou, časovou značkou a hlavní obrazovkou. D02 výchozí `diary`,
  perzistentní volba a neměnnost starých Momentů; U15 samostatná Úvaha
  `owner_only`. Komentář umožní změnit soukromí celého nahrávaného Momentu.
- Přijaté C01c audio jádro zůstalo beze změny. Záměr s ID cesty a soukromím
  se ukládá před mikrofonem; jen validovaná dokončená session se naváže na
  Moment. Restart vazbu doplní idempotentně, neznámá média se nemažou.

Rozhodnutí:
- Míla zadal pokračování C04a. Samostatné bundle ID a kontejner brání
  neřízené migraci prototypových dat. C03b síťové API se v této etapě
  nepředstírá jako připojené.

Další krok:
- C04b foto/video; před přijetím C04a fyzicky ověřit mikrofon, zámek,
  přerušení, obnovení a soukromí nové aplikace na iPhonu.

Technický důkaz:
- Swift 8/8, izolovaný UI test iPhone 14 Plus simulátoru 1/1,
  nepodepsaný generic iOS build PASS, plná projektová brána 1740/1740 PASS.
- Bez podepsané instalace na iPhone, push, nasazení a druhé zálohy.

### 2026-09-20 10:00 CEST — C04b foto a video

Hotovo:
- Kamera ukládá samostatné foto/video i výslovné přílohy k přesnému Momentu.
  Komentář ze záběru nebo detailu dědí jeho soukromí. Originály se automaticky
  nemažou; dokončené soubory se ověřují a známé záměry po restartu navazují.
- Video podporuje vědomě tichý režim, orientaci a označení částečného klipu.

Rozhodnutí:
- C04b zůstává místní offline etapou. Pro nové bundle ID chybí provisioning
  profil a Xcode účet; stará identita prototypu se kvůli jeho datům nepoužije.

Další krok:
- Zajistit podpis nového bundle ID, nainstalovat do iPhonu a fyzicky projít
  T007–T014/T060 na nové zkušební cestě.

Navrhované další kroky:
- C04d detail/revize a C05a produkční server. T048 odděleně na cizí Wi-Fi;
  plné T049 až s novým skutečným videem přeneseným integrovanou aplikací.

Technický důkaz:
- Swift 13/13, simulátorový UI test a plná brána 1740/1740 PASS; nepodepsaný
  iOS build PASS. Podepsané
  sestavení selhalo na chybějícím profilu. Instalace, fyzické testy, push a
  nasazení NEPROVEDENY.

### 2026-09-20 12:12 CEST — C04b podepsaná instalace

Hotovo:
- Nový integrovaný Camino bundle 0.1.0 (1) je vývojově podepsaný, ověřený,
  nainstalovaný a spuštěný na připojeném iPhonu 14 Plus. Starší Camino
  prototypy se nenahrazovaly.

Rozhodnutí:
- Fyzické T007–T014/T060 se hodnotí až po pozorování kamery, uložených
  souborů, přehrání, orientace a přerušení na telefonu. Spuštěný proces není
  důkaz jejich PASS.

Další krok:
- Na nové Zkoušce projít cílený test v `C04b_IPHONE_TEST_PLAN.md` a zapsat
  skutečné výsledky jednotlivých scénářů.

Navrhované další kroky:
- Po C04b QA navázat C04d a C05a; plné T049 až po skutečném přenosu videa.

Technický důkaz:
- `codesign --verify --deep --strict` PASS, profil má přesné bundle ID a
  připojený iPhone; instalace i launch `devicectl` PASS, proces běžel.
  Profil vyprší 27. 9. 2026. Fyzické scénáře jsou zatím NEOVĚŘENÉ; bez push.

### 2026-09-20 12:27 CEST — C04b první fyzická fotografie

Hotovo:
- Na iPhonu byla fotografie potvrzena jako místně uložená a zůstala v detailu
  Momentu po úplném zavření a opětovném otevření aplikace.

Rozhodnutí:
- Jde o fyzický důkaz úspěšného zápisu a restartu, nikoli celý T007:
  chybu dokončení zápisu jsme na zařízení nevyvolali.

Další krok:
- T008: dvě rychlé samostatné fotografie, pak komentář a další foto výslovně
  připojené k prvnímu Momentu.

Navrhované další kroky:
- Následně T011–T014 skutečné video a T009 odmítnutá kamera; T060 nízké
  místo bez nebezpečného zaplňování telefonu jen v bezpečném rozsahu.

Technický důkaz:
- Mílovo pozorování hlášky a snímku po restartu, na Macu nový proces aplikace.
  Obsah fotografie nebyl kopírován ani zapisován.

### 2026-09-20 — C04b T008 průběžný fyzický výsledek

Hotovo:
- Dva rychlé snímky se na iPhonu zobrazily jako dva samostatné řádky
  Fotografie. Míla potvrdil komentář u prvního z nich.

Rozhodnutí:
- Jde o dílčí fyzické ověření T008. Vazba další fotografie k prvnímu
  Momentu a trvalost po restartu dosud nejsou potvrzené.

Další krok:
- Přidat fotografii výslovně z detailu prvního Momentu, ověřit obě vazby
  a zopakovat kontrolu po úplném zavření a spuštění aplikace.

Navrhované další kroky:
- T011–T014 skutečné video, potom další bezpečné scénáře plánu.

Technický důkaz:
- Přímé pozorování Míly na fyzickém iPhonu, bez kopie médií nebo komentáře.

### 2026-09-20 — C04b T008 fyzicky PASS

Hotovo:
- Míla dokončil přidání další fotografie k prvnímu Momentu a potvrdil
  všechny vazby po úplném zavření a opětovném otevření aplikace. První Moment
  má dvě fotografie a komentář, druhý svou jedinou fotografii.

Rozhodnutí:
- T008 má fyzický PASS podle uživatelského pozorování na iPhonu 14 Plus.
  Předchozí průběžný zápis zůstává historií testu.

Další krok:
- T011: krátké skutečné video se zvukem, Stop, opětovné spuštění a ověření
  jediné položky, obrazu, zvuku a délky.

Navrhované další kroky:
- T012–T014, T009 a bezpečná část T060; poté C04d/C05a.

Technický důkaz:
- Mílovo potvrzení na fyzickém iPhonu, bez kopie fotografií nebo komentáře.
  Kontrolní brána 1740/1740 PASS. T007 chybový zápis zůstává neověřený na
  zařízení; bez push a nasazení.

### 2026-09-20 — C04b T011 fyzický výsledek

Hotovo:
- Míla potvrdil, že video po návratu funguje podle očekávání: přehrává obraz
  a zvuk, bez duplicit. Délku vidí v ovládání během přehrávání.

Rozhodnutí:
- T011 fyzicky PASS podle Mílova pozorování. Trvale zobrazená délka v
  detailu není požadavkem kanonického T011; její absence je drobná poznámka
  k UI. Aplikaci kvůli tomu nepřeinstalovávat.

Další krok:
- T012: krátké video na výšku a na šířku, přehrát obě po restartu a ověřit
  orientaci a ořez.

Navrhované další kroky:
- T013–T014, T009, bezpečná část T060; potom C04d/C05a.

Technický důkaz:
- Uživatelské pozorování na fyzickém iPhonu; kanonický T011 požaduje
  správný čas a zvuk, přehratelnost a bez duplicit. Bez kopie klipu, push
  a nasazení.

### 2026-09-20 — C04b T012 fyzický PASS

Hotovo:
- Míla potvrdil, že klipy na výšku i na šířku se po restartu aplikace
  přehrávají se správnou orientací a bez chybného ořezu.

Rozhodnutí:
- T012 fyzicky PASS podle Mílova potvrzení na iPhonu 14 Plus.

Další krok:
- T013: nejprve vědomé video bez zvuku s trvalým štítkem, potom odepření
  mikrofonu bez skrytého přepnutí běžného videa na tiché.

Navrhované další kroky:
- T014, T009 a bezpečná část T060; potom C04d/C05a.

Technický důkaz:
- Uživatelské pozorování po restartu, bez kopie klipů. Bez push a nasazení.

### 2026-09-20 — C04b T013 první fyzická část

Hotovo:
- Míla potvrdil vědomě zvolené tiché video a štítek Bez zvuku před Start,
  během záznamu i v detailu po restartu.

Rozhodnutí:
- T013 zatím částečný. Zbývá fyzicky ověřit, že při odepřeném mikrofonu
  běžné video nezačne tajně bez zvuku a tichý klip vyžaduje výslovnou volbu.

Další krok:
- Odepřít mikrofon v nastavení telefonu, znovu otevřít Camino a provést
  obě větve T013 bez mazání uložených médií.

Navrhované další kroky:
- T014, T009 a bezpečná část T060; potom C04d/C05a.

Technický důkaz:
- Mílovo pozorování na fyzickém iPhonu; bez kopie média a bez push.

### 2026-09-21 08:28 CEST — Dávkové p+n a čistý návratový bod

Hotovo:
- Všechny dokončené místní Camino commity od C03a přes C04b a zaznamenané
  fyzické výsledky do první části T013 byly připraveny a odeslány jako jeden
  kontrolovaný GitHub balíček. Ekvivalentní produkční soví změna byla zachována
  běžným merge; historie se nerebasovala ani nepřepisovala.
- Poslední ruční volba týmu v CaminoAudioUITests byla převedena na dědění
  ignorovaného `LocalSigning.xcconfig`. Lokální tým zůstává funkční, ale jeho
  identifikátor není ve sledovaném Xcode projektu.
- Human–Adam i Knihovna byly před synchronizací ověřené jako čisté, bez remote,
  na `main`, bez aktivního tahu a bez nejistého doručení. Po p+n jsou oba
  profily i zdrojový main zarovnané a Cockpit je řízeně nasazený na stejný head.

Rozhodnutí:
- Mílův pokyn „vše p+n, vyčistit repo pro možnost vývoje z Human-Adam“ zahrnul
  dávkový push, bezpečný fast-forward obou profilů a simple-main nasazení.
  Neznamenal mazání pracovních dat ani přepsání historie.
- Fyzická akceptace se nemění: T008, T011 a T012 jsou PASS; T007 a T013 jsou
  částečné. T009, T014, T060, T048 a plné T049 zůstávají otevřené.

Další krok:
- Z čistého Camino proudu v Human–Adam dokončit odepřený mikrofon v T013,
  potom T014, T009 a bezpečnou část T060. Následně C04d a C05a.

Technický důkaz:
- `plutil` ověřil projekt; `xcodebuild -showBuildSettings` pro UI test target
  potvrdil načtenou místní podpisovou hodnotu bez jejího výpisu. Plná projektová
  brána 1740/1740 PASS.
- GitHub batch receipt a simple-main deployment receipt jsou autoritou pro
  finální head, nový PID, kódový otisk a Cockpit smoke 5/5.

### 2026-09-21 20:46 CEST — T048 na cizí Wi-Fi a bezpečný stop

Hotovo:
- Na fyzickém iPhonu a skutečně jiné Wi-Fi prošel běžný soukromý přenos jedné
  nové syntetické dávky do ověřeného finále 13/13.
- Druhá dávka při vypnutí Wi-Fi zůstala současně na klientu i serveru 2/13 bez
  objektu či účtenky. Po návratu stejné Wi-Fi se bez dalšího stisku doplnily
  jen chybějící části a vznikl jediný další ověřený objekt a účtenka.
- Třetí dávka s vypnutým tailnetem nevytvořila serverovou relaci ani veřejnou
  náhradní cestu. Po obnovení Tailscale se bez dalšího stisku dokončila.
- Registrovaný stop odebral vlastní testovací cestu, ukončil receiver, přesně
  obnovil původní Serve a ponechal Funnel vypnutý.

Rozhodnutí:
- T048 má PASS v dostupném syntetickém rozsahu běžné cizí Wi-Fi, přerušení a
  návratu sítě a nedostupného/obnoveného tailnetu. Captive portal zůstává
  NEOVĚŘENO, protože použitá síť jej neměla; celý T048 proto není bez omezení
  označený za úplný PASS.
- Důkaz patří syntetickému receiveru a testovací aplikaci, nikoli produkčnímu
  serveru, záloze skutečných médií nebo Vieweru.

Další krok:
- Dokončit T013 s odepřeným mikrofonem, potom T014, T009 a bezpečnou část T060;
  následně C04d a C05a.

Technický důkaz:
- Finální audit: T048 zastavený, receiver/cesta neaktivní, Funnel vypnutý,
  3/3 relace ověřené, 39/39 částí, 3 objekty, 3 účtenky, 301 990 659 B a
  shodný hash. Kód se při testu neměnil a automatické testy se neopakovaly.

### 2026-09-21 21:15 CEST — C04b T013 fyzický PASS

Hotovo:
- Míla po dvouvětvém fyzickém postupu potvrdil T013 jako odpovídající
  předpokladu: při odepřeném mikrofonu se běžné video samo nepřepnulo na tiché
  a výslovně zvolený tichý klip zůstal dostupný a označený.

Rozhodnutí:
- T013 je fyzicky PASS. Pozorování odpovídá navrženému chování; oprava kódu
  není potřeba.
- T048 se znovu neotevírá: tři dostupné podscénáře jsou hotové, pouze captive
  portal zůstává NEOVĚŘENO do přirozeně vhodné sítě.

Další krok:
- T014: během krátkého videa odejít z aplikace nebo zamknout telefon a po
  návratu ověřit použitelný dokončený klip, nebo pravdivě částečný stav bez
  tvrzení, že kamera stále nahrává.

Technický důkaz:
- Přímé potvrzení Míly na fyzickém iPhonu; bez kopírování média, změny kódu,
  opakování automatických testů, push a nasazení.

### 2026-09-21 21:23 CEST — C04b T014 větev zámku PASS

Hotovo:
- Míla během rozběhnutého videa zamkl telefon. Po návratu byl klip
  přehratelný a aplikace jej pravdivě označila jako částečný s upozorněním,
  že konec může chybět.

Rozhodnutí:
- Větev T014 se zámkem telefonu je PASS: aplikace neslibovala pokračující
  kameru ani úplný konec, ale zachovala použitelný rozsah. Oprava není potřeba.
- Celý T014 zůstává částečný do samostatného odchodu z aplikace a systémového
  přerušení.

Další krok:
- Spustit nové krátké běžné video, během záznamu přejít na plochu nebo do jiné
  aplikace bez nuceného ukončení, po několika sekundách se vrátit a ověřit,
  že záznam neběží a klip je použitelný úplný nebo pravdivě částečný.

Technický důkaz:
- Přímé pozorování Míly na fyzickém iPhonu; bez kopie klipu, změny kódu,
  automatických testů, push a nasazení.

### 2026-09-21 21:35 CEST — C04b T014 odchod z aplikace PASS

Hotovo:
- Míla během nového rozběhnutého videa odešel z aplikace bez jejího nuceného
  ukončení. Po návratu byl klip přehratelný a opět pravdivě označený jako
  částečný s možným chybějícím koncem.

Rozhodnutí:
- Větev T014 s odchodem z aplikace je PASS a nevyžaduje opravu kódu.
- Celý T014 zůstává částečný pouze do samostatného systémového přerušení.

Další krok:
- Během nového krátkého běžného videa vyvolat bezpečné systémové přerušení,
  po návratu ověřit, že kamera sama nepokračuje, a přehrát zachovaný klip.

Technický důkaz:
- Přímé pozorování Míly na fyzickém iPhonu; bez kopie klipu, změny kódu,
  automatických testů, push a nasazení.

### 2026-09-21 21:43 CEST — C04b T014 fyzický PASS

Hotovo:
- Míla samostatně ověřil zámek telefonu, odchod z aplikace a přijatý krátký
  hovor během tří nových rozběhnutých videí. Záznam se pokaždé ukončil,
  sám nepokračoval a zachovaný klip byl přehratelný a pravdivě označený
  jako částečný. Hovor se do videa nezaznamenal.

Rozhodnutí:
- Celý T014 je fyzicky PASS. Výsledek odpovídá návrhu a nevyžaduje opravu
  kódu.

Další krok:
- T009: v Nastavení iPhonu odepřít Caminu kameru, v aplikaci otevřít `Foto`
  a ověřit vysvětlení se `Zpět`; `Komentář` a místní deník musí dál
  fungovat.

Technický důkaz:
- Přímé pozorování Míly na fyzickém iPhonu; bez kopírování média,
  změny kódu, opakování automatických testů, push a nasazení.

### 2026-09-21 22:04 CEST — C04b T009 fyzický PASS

Hotovo:
- Míla potvrdil celý fyzický scénář T009: při odepřené kameře
  otevření `Foto` zobrazilo vysvětlení a `Zpět`; `Komentář` i místní
  deník dál fungovaly.

Rozhodnutí:
- T009 je fyzicky PASS. Výsledek odpovídá návrhu a nevyžaduje opravu kódu.

Další krok:
- Provést pouze bezpečnou část T060: vrátit kamerové oprávnění, bez
  zaplňování úložiště a tepelného stresu pořídit a normálně ukončit
  krátké video, ověřit absenci falešného varování, přehratelnost a že se
  nic nesmazalo. Plné T060 zůstane částečné bez nízkého místa a tepelného
  stresu; pravdivé přerušení už dokládá T014.

Technický důkaz:
- Přímé potvrzení Míly na fyzickém iPhonu; bez kopírování média,
  změny kódu, opakování automatických testů, push a nasazení.

### 2026-09-21 22:12 CEST — C04b T060 bezpečná část PASS

Hotovo:
- Míla při běžném volném místě dokončil bezpečný fyzický průchod:
  bez falešného varování, s normálně dokončeným a přehratelným krátkým
  videem a se zachovanými staršími položkami. Pravdivé přerušení dokládá
  dřívější T014.

Rozhodnutí a rizika:
- Bezpečná část T060 je fyzicky PASS. Celý T060 zůstává částečný,
  protože skutečné nízké místo před/během audia, videa a textu nebylo
  vyvoláno.
- Read-only audit kódu našel přímé prahy u foto/videa, ale bez
  injektovatelné kapacity a prahových automatických testů. Audio/text nemají
  shodnou politiku doloženou a tepelný stav se nesleduje.

Další krok:
- Po Mílově souhlasu doplnit malý bezpečně simulovatelný C04b hardening.
  Hlavní iPhone uměle nezaplňovat ani nezahřívat; skutečný fyzický low-space
  test ponechat postradatelnému zařízení nebo přirozenému stavu.

Technický důkaz:
- Přímé potvrzení Míly na fyzickém iPhonu a read-only kontrola
  `CaminoMediaVault.swift`, `CaminoViewModel.swift` a Swift testů. Bez změny
  aplikačního kódu, kopírování média, push a nasazení.

### 2026-09-21 22:36 CEST — C04b low-space/thermal hardening

Hotovo:
- Kapacita úložiště je injektovatelná a společná politika pokrývá značku,
  foto, audio i video. Varuje pod 2 GiB, blokuje nový video Start pod 1 GiB,
  foto/audio pod 512 MiB a pod rezervou bezpečně dokončí běžící audio/video.
- Tepelná politika videa při `serious` varuje a při `critical` blokuje
  nový Start nebo bezpečně ukončí běžící klip. Kvalita se skrytě nemění.
- Debug simulátor umí řízenou kapacitu a teplotu; produkční cesta dál používá
  skutečný stav systému. Žádná větev automaticky nemaže originály.

Rozhodnutí a rizika:
- Automatizovaná bezpečnostní politika je PASS, ale nejde o fyzický PASS
  nízkého místa ani tepelného stresu. Hardening nebyl instalován na iPhone;
  celý T060 zůstává částečný.
- Hlavní iPhone se uměle nezaplňuje ani nezahřívá. Skutečný low-space test až
  na postradatelném zařízení nebo při přirozeném stavu.

Další krok:
- Pokračovat C04d a potom C05a. Případná instalace tohoto hardeningu na iPhone
  je samostatný potvrzený krok.

Technický důkaz:
- Swift 17/17, UI simulátoru 3/3, nepodepsaný simulátorový a generic iOS build
  i plná projektová brána 1740/1740 PASS. UI při 400 MiB odmítlo velké
  záznamy, uložilo značku přes restart a
  při kritické teplotě odmítlo video; integrační test zachoval starší originál
  byte-for-byte. Bez push, nasazení a instalace na telefon.

### 2026-09-23 21:35 CEST — C04d instalace a fyzická přejímka

Hotovo:
- Zdrojový checkpoint `e3868100` po plné bráně 1740/1740 byl pushnut na
  `origin/main`. Podepsané Camino 0.1.0 (2) prošlo strict kontrolou, aktualizací
  stejného bundle ID, instalací a spuštěním na iPhonu 14 Plus / iOS 26.6.1.
- Starší C04b data a média zůstala dostupná. Míla fyzicky potvrdil PASS pro
  T010, obě větve T019, T020, T021, T026, T030, T039, T040, T041 a T096.
  Použitá změna vstupu v T020 byla z mikrofonu iPhonu na AirPods s mikrofonem.

Rozhodnutí a rizika:
- C04d je přijaté v dostupném lokálním a na zařízení ověřitelném rozsahu;
  z výsledků nevznikla potřeba opravy kódu.
- T038 zůstává jen synteticky a automatizovaně ověřené. Bez produkční AI nebyl
  možný fyzický end-to-end důkaz opožděného automatického textu. Serverové
  přijetí a Viewer u T040/T096 zůstávají C05/C08; `čeká na server` není potvrzení.

Další krok:
- Navázat C05a produkčním privátním API, přičemž se zachová fail-closed U15,
  jeden zapisující iPhone, odvolatelné přihlášení, idempotence, ověření médií
  a pravdivé rozlišení místní fronty od serverového přijetí.

Navrhované další kroky:
- Po C05a doplnit integrační serverové důkazy; T038 dokončit až s reálnou
  opožděnou AI. Plné T060 ani captive portal T048 bez vhodné podmínky nevyvolávat.

Technický důkaz:
- `C04d_IPHONE_TEST_PLAN.md` obsahuje jednotlivé výsledky a hranice. Strict
  podpis, CoreDevice instalace/launch a inventář verze 0.1.0 (2) prošly; obsah
  testovacích médií zůstal mimo Git. Cockpit se v tomto kroku nenasazoval.

### 2026-09-23 22:16 CEST — C05a lokální produkční přijímač

- C03b přijatý manifest Assetu je autorita uploadu. Nový FastAPI adaptér přidal
  autentizované upload session, stav, stream částí a finalizaci; veřejný bind
  odmítá a síťová správa tokenů neexistuje.
- Mediální SQLite/souborový journal je idempotentní, ověřuje délku i SHA-256,
  po pádu uzavírá validní části/objekt a neznámé bajty zachovává v karanténě.
  Poškozený hotový objekt okamžitě zruší stav `verified`.
- Cílený důkaz: core + C03b 23/23, FastAPI 4/4, validní OpenAPI a odmítnutí
  `0.0.0.0`. Plná projektová brána 1751/1751 PASS.

Rizika:
- Jde o lokální kódový checkpoint bez skutečných privátních dat, tokenu,
  spuštěné služby, Tailscale Serve, iPhone klienta, push a nasazení. T052 a
  T061 jsou syntetické; nejde o fyzické zaplnění disku ani řízený pád služby.

Další krok:
- Samostatně připravit privátní cesty/token a loopback smoke nad syntetickými
  daty. Potom lze zvlášť rozhodnout o privátním Serve a C05b.

### 2026-09-23 22:45 CEST — C05a registrovaný loopback smoke připraven

- Přidán jednorázový potvrzovaný workflow pouze pro `127.0.0.1`. Vytvoří nový
  zachovaný syntetický běh mimo repozitář, dva náhodné hashované tokeny a
  redigovanou privátní účtenku; ověřuje metadata, části, retry, blokaci časné
  finalizace, celý hash, opakovanou finalizaci, odvolání a restart.
- Workflow nemění Serve ani Funnel, nepřipojuje iPhone, nepushuje a nenasazuje.
  Samotný smoke zatím nebyl spuštěn; čeká na náhled přesného příkazu a nové
  samostatné potvrzení podle registru schopností.
- Bezpečnostní a registrační testy 4/4, společná cílená sada 30/30 a plná
  projektová brána 1763/1763 PASS. Oddělené C05a prostředí načte serverové
  závislosti.

### 2026-09-23 22:59 CEST — C05a loopback smoke PASS

- Míla samostatně potvrdil uložený registrovaný příkaz. Běh
  `20260923T205907Z-e64b0346` prošel 12/12 kontrolami přes skutečné HTTP na
  `127.0.0.1`: 1 048 699 B v 5 částech, autorizace, C03b metadata,
  idempotentní retry, blokace časné finalizace, serverový hash, opakovaná
  finalizace, odvolání obou tokenů a restart se zachovaným `verified` stavem.
- Vlastněný proces skončil. Syntetická data a redigovaná privátní účtenka jsou
  zachované; Serve, Funnel, iPhone, push ani nasazení se nezměnily.
- Další krok vyžaduje nové samostatné rozhodnutí o privátním Tailscale Serve;
  C05b iPhone klient následuje odděleně. Smoke není produkční přenos ani záloha.

### 2026-09-24 22:47 CEST — C05b fyzické přijetí a bezpečný stop

Hotovo:
- Podepsané Camino 0.1.0 (3) zachovalo starší data a fyzicky prošlo T051,
  T047-A/B, dostupnou část T048, T049, T050, T052, T053, T058 a trvalé pause.
- Registrovaný stop odebral jen `/camino-api`, zastavil vlastní proces, odvolal
  token a přesně obnovil původní Serve; Funnel zůstal vypnutý.

Rozhodnutí:
- C05b je přijato v session-owned fyzickém rozsahu. Captive portal T048 se
  nepovyšuje na PASS a zůstává `NEOVĚŘENO`.

Další krok:
- Navázat C05c; C06a spravovaná služba a C06b záloha/obnova vyžadují vlastní
  zadání a nesmějí se odvozovat z akceptačního běhu.

Navrhované další kroky:
- Captive portal doplnit jen při bezpečně dostupné síti; T038 až s reálnou AI.

Technický důkaz:
- Konečný stav po stopu: 104 operací, 41 Momentů, 45 Assetů, 45/45 ověřených
  médií, 214 555 219 B, 0 aktivních tokenů. Uzavírací plná brána 1770/1770 PASS.

### 2026-09-24 23:23 CEST — C05c pravdivé stavové osy

Hotovo:
- Uložení a přenosy odděluje stav Telefonu, Macu, další zálohy a AI. Počty
  Momentů se nepletou s operacemi, médii a bajty; nedostupnost Macu nevymýšlí
  příčinu a lokální uložení zůstává viditelné.
- Produkční cesta bez C06b/C07 pravdivě ukazuje neověřenou další zálohu a
  vypnutou AI. T054/T055 mají oddělené syntetické scénáře pouze v simulátoru.

Rozhodnutí:
- Pouhé uložení připojení nebo připravená fronta nejsou zelené ověření. Kopie
  na Macu není další záloha a přepis není záloha.

Další krok:
- Samostatně povolit push a podepsanou aktualizaci, potom projít
  `C05c_IPHONE_TEST_PLAN.md` bez spouštění C05b serveru.

Navrhované další kroky:
- C06a, C06b a C07 otevřít jen vlastním rozhodnutím; skutečné T054/T055 přijmout
  až nad reálnou zálohou a AI.

Technický důkaz:
- Swift 33/33, UI T054 1/1, UI pause 1/1, generic iOS build a plná projektová
  brána 1770/1770 PASS. Push, instalace a fyzická akceptace NEPROVEDENY.
  Registrovaný audit potvrdil zastavený C05b server, nepřítomnou privátní cestu,
  vypnutý Funnel a 0 aktivních tokenů.

### 2026-09-24 23:33 CEST — C05c push a podepsaná aktualizace

Hotovo:
- Zdrojový checkpoint `f0f714f4` je na GitHubu. Podepsané Camino 0.1.0 (4)
  bylo bez odinstalace nainstalováno přes stejné bundle ID a spuštěno.

Rozhodnutí:
- Fyzický průchod je odložený na 2026-09-25. Instalace sama není důkazem
  zachování dat ani přijetím C05c a nezahajuje C06a/C06b/C07.

Další krok:
- Projít `C05c_IPHONE_TEST_PLAN.md` od části A; C05b server ponechat vypnutý.

Navrhované další kroky:
- Skutečné T054/T055 uzavřít až s reálnou C06b zálohou a C07 AI.

Technický důkaz:
- Strict podpis, shoda týmu, profil zahrnující iPhone, CoreDevice instalace,
  launch a inventář verze 0.1.0 (4) PASS. Cockpit deployment, C05b server,
  Serve a Funnel se nezměnily.

### 2026-09-25 20:59 CEST — minimalistický cestovní plán a podpis

Hotovo:
- Nový `camino/docs/TRAVEL_MVP_PLAN.md` sjednocuje levnější cestovní rozsah,
  pořadí M1–M4, krátkou přejímku RT1–RT6 a odložené funkce. Viewer zatím
  není implementovaný; aplikace ani služby se tímto krokem nezměnily.
- Míla potvrdil SideStore import bez kabelu, otevření původního Camina,
  zachování starých záznamů a přehrávání. Celý stavový C05c není tímto PASS.

Rozhodnutí:
- Míla chce funkčnost pro cestu 3.–17. 10., nikoli absolutní spolehlivost,
  komerční produkt nebo App Store přípravu. Prioritou je jednoduché HTML pro
  Janu z Cockpitu. AI, souhrny a širší produkt se v novém plánu odkládají.
- Zachovat U15, originály, autorizaci, hashové ověření a povinné rizikové
  brány. Neopakovat přijaté nezměněné testy, fyzické zkoušky sloučit.
- Návrh: API a Viewer v jednom Camino procesu s vlastní přímou URL,
  odděleném od Cockpitu; jednoduché odvozeniny a nezávislá denní záloha.
  Krátké výpadky a ruční retry jsou omezení MVP, ne zatajené chyby.

Další krok:
- M1: lokální minimalistický Viewer nad syntetickými daty; bez AI,
  nového iOS buildu, startu služby, Serve, push či deploymentu.

Navrhované další kroky:
- M2 soukromý provoz/Cockpit a Janina zkouška; zbývající C05c spojit s ní.
- M3 nezávislá kopie a jedna obnova dne, M4 krátká předcestovní přejímka.
- Podpis znovu ověřit 1. 10.; opakovaný import s původním ID a vypnutým
  Append Team ID. Standardní Refresh All ani celá cesta nejsou ověřené.

Technický důkaz:
- Pouze dokumentace; rychlá statická brána `--skip-unit-tests` PASS.
  Dřívější plné sady ani iPhone build se kvůli plánu neopakovaly.
- Soukromý log SideStore: první pokus s přidanou příponou selhal na limitu
  aplikací; druhý v 20:27 zachoval ID a úspěšně instaloval profil do
  2. 10. 20:27 CEST. Datum není odečtené z nainstalovaného profilu.
  Nefunkční druhá ikona pravděpodobně souvisí s prvním pokusem; nic nesmazáno.
  Aktuální dlouhodobý provoz serveru ani automatická obnova podpisu nejsou
  tímto doložené. Tajemství a osobní data zůstávají mimo Git.

### 2026-09-25 21:16 CEST — M1 lokální Viewer, vizuální přejímka otevřená

Hotovo:
- Lokální volitelný HTML Viewer umí dny, text, foto, audio a video. Čte jen
  aktuální povolenou projekci; originály nemění. Oddělená čtecí autorizace,
  revokace, staré URL po zámku a mediální Range mají syntetické testy.
- Připraven samostatný HTML náhled s umělými médii. Běžící server, Cockpit,
  iPhone, Serve, Funnel ani skutečná uživatelská data se nezměnily.

Rozhodnutí:
- M1 používá existující API/stores bez nové databázové migrace nebo závislosti.
  Viewer je výchozím stavem vypnutý; zapojení `viewer=` je explicitní.
- Server dosud nezná pořadí audiočástí/mezery (iPhone registruje Assety podle
  UUID). M1 proto části nabízí samostatně s upozorněním. Před ostrými dlouhými
  komentáři nutno vyřešit minimální přenos pořadí, ne odhadovat chronologii.
- Vizuální/browser PASS nelze připsat: není připojený žádný browser provider.
  M1 má hotový kód a automatické důkazy, nikoli úplnou fyzickou přejímku.

Další krok:
- Otevřít syntetický HTML náhled a ověřit vzhled, jedno audio a video.

Navrhované další kroky:
- Potom M2: minimální pořadí audiočástí a soukromý provoz/čtecí přístup,
  Cockpit odkaz a Janina zkouška; skutečná publikace vyžaduje vlastní souhlas.
- M3/M4 zůstávají podle cestovního plánu. Žádný nový test mikrofonu ani
  opakování přijatého C05b jen kvůli serverovému HTML.

Technický důkaz:
- 29/29 projekce/C03b/media-store, 7/7 HTTP/deriváty a 5/5 stávající FastAPI
  scénáře PASS; hash původních bajtů zachován, skutečné deriváty zkontrolované
  ffprobe, citlivé testovací metadata odstraněné, Range 206.
- Plná brána a přesné hranice jsou zaznamenané v `camino/docs/M1_VIEWER_REPORT.md`.
  Browser náhled není privátní síťový test a G8 zůstává otevřená.

### 2026-09-25 21:52 CEST — M1 náhled potvrzen, místní M2a připravené

Hotovo:
- Míla potvrdil funkční náhled a povolil pokračování. Připravená automatická
  příprava doručených médií, privátní proxy odkazy a tlačítko z Cockpitu.
- Vše jen v lokálním kódu a syntetických testech. Bez nasazení nebo iPhone
  změny; skutečné tokeny, média, launchd, Serve a Funnel nedotčené.

Rozhodnutí:
- Rozsah cestovního MVP se nemění. M2a je nezávislá provozní příprava;
  oprava pořadí audia stále musí předcházet ostrým dlouhým komentářům.
- Cockpit jen otevře soukromou adresu; nestartuje server, nedrží čtecí token
  a nenahrazuje autorizaci. Stav odkazu není živý audit dostupnosti.

Další krok:
- M2b: doplnit minimální přenos pořadí a mezer audiočástí, bez přepisu recorderu.

Navrhované další kroky:
- Registrovaný provozní start/status/stop a vědomé povolení cesty/čtenáře.
- Samostatně schválené nasazení a jeden společný iPhone → Mac → Jana průchod.
- M3 nezávislá záloha a M4 předcestovní přejímka podle cestovního plánu.

Technický důkaz:
- Nové testy: 5 rychlých worker/link a 6 izolovaných runtime/proxy PASS.
  Regrese: 7 Viewer HTTP, 5 owner FastAPI, 18 frontend PASS.
- Opětovný start aplikačního lifecycle je syntetický důkaz, ne launchd
  restart po pádu. Nové živé UI, vzdálená síť a G8 zůstávají neověřené.
- Plná brána a přesné hranice jsou v `camino/docs/M2_RUNTIME_REPORT.md`.

### 2026-09-25 22:13 CEST — M2b pořadí a mezery audiočástí lokálně

Hotovo:
- Telefonní sync umí z dokončených účtenek doplnit pořadí a zaznamenané mezery,
  bez změny recorderu nebo opakovaného uploadu již ověřeného audia.
- Viewer řadí podle návaznosti, souvislé úseky automaticky navazuje a skutečné
  pauzy/nejistoty označuje. Soukromé layouty se nepromítají do Janina výstupu.

Rozhodnutí:
- M2b podle Mílova zadání používá samostatná neměnná metadata; staré obálky,
  identita médií, originály a Core Data se nemění. Rozsah MVP nerozšiřujeme.
- Pauza není uměle vyrobené ticho; pokračování po pauze spustí Jana ručně.
  Safari autoplay zůstává k ověření, ruční přehrání je dostupné i bez skriptu.
- Serverový upgrade přidává tabulku ve schématu 2. Před živým upgradem kopie
  DB; instalovat nejdřív server, potom telefon. V tomto kroku jen syntetické DB.

Další krok:
- M2c: registrovaný provozní start/status/stop a vědomé povolení cesty/čtenáře.

Navrhované další kroky:
- Po schválení nasazení serveru a podepsaná aktualizace stejné iPhone aplikace.
- Jeden krátký iPhone → Mac → Jana průchod podle M2b reportu, ne celá C01c matice.
- M3 nezávislá záloha a M4 freeze podle cestovního plánu.

Technický důkaz:
- SwiftPM 36/36 a nepodepsaný generic iOS build PASS. Python layout/kontrakt
  26/26, izolovaná serverová sada 21/21 PASS. Node ověřuje pokračování i fallback.
- Plná brána a nasazovací hranice: `camino/docs/M2b_AUDIO_LAYOUT_REPORT.md`.
  Žádný push, podpis, instalace, live migrace, deployment ani změna Serve/Funnel.

### 2026-09-26 06:30 CEST — M2c provozní ovládání lokálně

Hotovo:
- Připravené potvrzované ovládání služby a Janina přístupu. Start sám neudělí
  Viewer; instalace sama nespustí server. Stav netvrdí ověřený přenos.
- Kopie před změnou DB zahrnuje potvrzený WAL a ověření integrity. Původní
  data a operace zůstávají, povolení cesty se ukládá zvlášť.

Rozhodnutí:
- Míla povolil lokální M2c. Rozsah cestovního MVP se nerozšiřuje; nasazení,
  skutečná oprávnění a síť zůstávají zvlášť potvrzované.
- Provozní zdroj musí být konkrétní stávající archiv, ne nový prázdný server.
  Lokální snapshot je pojistka upgradu, nikoli náhrada nezávislé zálohy M3.

Další krok:
- Schválit nasazovací přípravu a výběr konkrétního existujícího zdroje dat.

Navrhované další kroky:
- Nasadit nejdřív server, potom podepsanou aktualizaci stejné iPhone aplikace.
- Jeden společný RT3/RT4 a skutečný návrat procesu; ne opakování celé matice.
- M3 nezávislá záloha a M4 předcestovní průchod/freeze.

Technický důkaz:
- M2c offline 17/17 a izolovaný server 22/22 PASS. Plná brána a runbook:
  `camino/docs/M2c_SERVICE_REPORT.md`. launchd operace jsou zatím mockované.
- Nový status vrací konfiguraci nepřipravenou. Žádná reálná migrace, token,
  instalace, síťová změna, push ani deployment nebyly provedené.

### 2026-09-26 06:46 CEST — schválená nasazovací příprava a p+n

Hotovo:
- Živý read-only audit identifikoval zastavený stávající archiv: 41 Momentů,
  45 médií, 214 555 219 B, SQLite integrita OK. Dvě cesty, jen jedna naplněná.
- Připravené registrované workflow pro hashovou kontrolu, snapshoty, pevný
  release, trvalý Python a owner připojení. Offline přípravná sada 20/20 PASS.

Rozhodnutí:
- Míla schválil přípravu a p+n. Archiv zachovat, nevracet starou epochu ani
  neoživovat odvolaný token. T058 stále blokuje zápis/export; neobcházet.

Další krok:
- Provést ověřenou přípravu a schválený push/nasazení Cockpitu.

Navrhované další kroky:
- Instalace LaunchAgentu a privátní Serve až po přesné globální brzdě.
- Dořešit obnovu s telefonem; potom povolení Vieweru a společný RT3/RT4.
- M3 nezávislá záloha a M4 předcestovní průchod.

Technický důkaz:
- Audit staré služby: stopped, server/route neaktivní, Funnel off,
  active_tokens=0, reconciliation_required=1, exports_blocked=1, konflikty=0.
- `camino/docs/M2c_SERVICE_REPORT.md`; skutečná příprava/p+n zatím čekají
  na provedení, systémové změny na přesné potvrzení. Nic nebylo odblokováno.

### 2026-09-26 06:55 CEST — příprava archivu provedena, p+n kódu ověřené

Hotovo:
- Archiv i všech 45 médií hashově ověřené a zachované; tři potvrzené DB
  snapshoty, neměnný release a trvalé prostředí připravené.
- Nové owner připojení pouze v soukromém úložišti. Kód pushnutý a běžící
  Cockpit aktualizovaný s ověřením 5/5.

Rozhodnutí:
- Bez přesné globální brzdy neinstalovat LaunchAgent ani měnit Serve.
  Neodblokovat T058 a neudělit Reader grant jako vedlejší účinek nasazení.

Další krok:
- Získat přesnou globální brzdu pro instalaci Camino služby a privátní Serve.

Navrhované další kroky:
- Bezpečně dokončit obnovu s telefonem; compare_inventory je nyní read-only.
- Potom skutečný Viewer/Jana a RT3/RT4, M3 záloha a M4 přejímka.

Technický důkaz:
- 41 Momentů, 104 operací, 45 médií / 214 555 219 B; identita před/po shodná.
  Snapshoty 3/3, release 27/27, runtime import/pip check PASS, schéma stále 1.
- P+n `c9fbc3ee`: brána 1809/1809, nový Cockpit PID 90507, smoke 5/5.
  Finální docs checkpoint nemění kód; konečný p+n stav určuje živá účtenka.
- Camino není instalované/spuštěné; grant=false, obě T058 blokace=true.


### 2026-09-26 13:27 CEST — služba a privátní HTTPS nad původním archivem

Hotovo:
- Po přesné globální brzdě instalace/start Camino a vlastní Serve cesta.
  HTTPS owner API ověřené, Cockpit zachovaný, Funnel off; skutečný stop/start PASS.
- Schéma 1→3 po ověřeném snapshotu, všechny původní údaje a média zachované.

Rozhodnutí:
- Runtime zachovává release c9fbc3ee. TERM=dumb opravuje Tailscale CLI pod
  launchd; starý plist zůstává v soukromé kopii. Nové Serve karty jsou lokální.
- T058 blokace ani Viewer grant se nemění. Žádná změna telefonu nebo reader token.

Další krok:
- Bezpečné dokončení obnovy s iPhonem; samotné compare_inventory neodblokuje.

Navrhované další kroky:
- Poté skutečné povolení Vieweru a RT3/RT4; M3 nezávislá záloha, M4 přejímka.
- Nový lokální checkpoint lze samostatně publikovat; dnešní oprava zatím bez p+n.

Technický důkaz:
- Cíleně 29/29 a plná brána 1818/1818 PASS (377,590 s jednotkové sady).
- 104 operací, 41 Momentů, 45 médií / 214 555 219 B hashově shodné s přípravou.
- Registrovaný status: owned/loaded/running=true, privátní HTTPS=true,
  Cockpit healthy=true, Funnel=false, grant=false; Viewer 404, reader DB absent.
- Stop/start PID 14219→14329; po stop vyčkat uvolnění portu, ne ihned startovat.
  Pád procesu, přihlášení/restart Macu ani nový iPhone přenos nejsou PASS.


### 2026-09-26 13:42 CEST — lokální dokončení obnovy shodných kopií

Hotovo:
- Owner-only recovery endpoint a výslovné tlačítko iPhonu. Server ověřuje
  historii operací, identity, revize/soukromí, skutečné soubory a absenci
  konfliktů. Telefon kontroluje místní soubory a potvrzení přesného požadavku.

Rozhodnutí:
- Pouze shodné úplné kopie: žádné automatické slučování či přepis rozdílů.
  Staré obálky se nemění; nová epocha platí pro další operace, pause zůstává.
- Živý archiv neodblokovat jako součást vývoje. Nové místní čekající operace
  či chybějící média vyžadují samostatné cílené řešení, nikoli vypnutí flagů.

Další krok:
- Samostatně schválit nasazení nového serveru a aktualizaci téže iPhone appky;
  pak provést jeden krátký průchod z M2_RECOVERY_REPORT.md.

Navrhované další kroky:
- Při shodě dokončit obnovu, poté vědomě povolit Viewer a RT3/RT4; M3/M4 platí.

Technický důkaz:
- 9/9 recovery, 39/39 Swift, 24/24 HTTP/Viewer/runtime PASS; nepodepsaný iOS
  build PASS. Výsledek plné brány zaznamenán v M2_RECOVERY_REPORT.md.
- Živý read-only state HTTP 200: stejná identita, oba flagy=true,
  identical_recovery_v1 není nasazené. Registrovaný HTTPS audit PASS, Funnel off.
- Bez push, deploymentu, podpisu/instalace, změny sítě, grantu nebo osobních dat.


### 2026-09-26 17:08 CEST — nasazovací příprava po souhlasu pokračovat

Hotovo:
- Registrovaný upgrade s archivem staré konfigurace a DB snapshoty; 24 cílených testů PASS.
- Podepsaný build 5 se stejným ID a ověřená IPA pro nový podpis v SideStore.

Rozhodnutí:
- Zachovat archiv/flagy/granty; nic neodblokovat bez telefonu.
- Přímá instalace neprovedena: starý profil do 27. 9. 12:10 CEST by zkrátil
  předchozí SideStore platnost. Neřešit CoreDevice 12040 násilným zásahem.

Další krok:
- Dokončit plnou bránu, uložit čistý commit a registrovaně přepnout server.

Navrhované další kroky:
- Import stejné IPA přes SideStore, Append Team ID off, pak společné porovnání.

Technický důkaz:
- Strict podpis/profil zahrnující telefon PASS, ZIP integrita PASS.
- Podrobnosti a SHA-256 v M2_RECOVERY_REPORT.md; žádná instalace telefonu,
  změna sítě, reader grant ani živé dokončení T058.

### 2026-09-26 23:19 CEST — fyzická obnova a nový komentář doručený na Mac

Hotovo:
- Import stejné aplikace přes SideStore a zachování dat potvrzené Mílou.
- Obnova ověřena a dokončena, stav drží po zavření a otevření aplikace.
- Jeden nový komentář doručen: telefon zeleně 42 úplných, Mac 42 Momentů.

Rozhodnutí:
- Rozsah MVP se nemění. Prázdný komentář není důkaz přenosu neprázdného textu.

Další krok:
- Samostatně povolit soukromý Viewer pro Janu a provést RT3/RT4.

Navrhované další kroky:
- M3 nezávislá záloha a izolovaná obnova, M4 krátká předcestovní přejímka.
- Před cestou znovu ověřit SideStore podpis; jeho nová expirace nebyla odečtena.

Technický důkaz:
- Server po dokončení obnovy: oba blokující flagy=false, identita a původní
  archiv 104/41/45 beze změny. Po novém komentáři 129 operací, 42 Momentů,
  46 médií / 216 344 915 B; 0 konfliktů, původních 104 operací a 41 Momentů
  byte-exact, původních 45 účtenek shodných se snapshotem; soubory rehashované.
- Delta: create_day 1, create_moment 1, create_asset 1, create_audio_layout 22.
  Nové médium 1 789 696 B. Obsah ani hlas nebyly přehrávány/posuzovány.
- SideStore dostupnost napravena skutečným RemotePair portem z Network Discovery.
  Obnova Camina prošla po přepnutí na Tailscale a výměně starého tokenu
  (401) za aktuální (200). Nezaměňovat opravu podpisového připojení s Camino API.
- Tento zápis mění jen dokumentaci; Viewer grant, službu ani síť nemění.

## 2026-09-27 07:55 CEST — nové GPS body a plán odkazu pro Janu

Hotovo:
- Lokální implementace polohy nových Momentů, offline uložení, přenos a
  zobrazení přítomnosti/přesnosti na telefonu. Staré záznamy beze změny.

Rozhodnutí:
- Míla: mapu odložit, GPS nikoli. Před cestou odkaz z povoleného okamžiku
  Vieweru na mapový bod (U16), ne souvislé sledování. Staré body nedoplňovat.

Další krok:
- Samostatně schválená aktualizace telefonu a
  jediný krátký GPS1–GPS4 průchod podle GPS_CAPTURE_REPORT.md.

Navrhované další kroky:
- Odkaz na mapu pro Janu, poté povolení Vieweru/RT3/RT4, M3/M4 a podpis 1. 10.

Technický důkaz:
- Swift 44/44, API 3/3 (včetně Swift → owner API → restart DB), UI 1/1,
  iOS build a plná brána 1830/1830 PASS. Fyzická GPS NEOVĚŘENO.
- Záznam nečeká; před prvním fixem či po stáří nad 120 s může bod chybět.
  Žádný backfill, změna živých dat, push, nasazení ani instalace iPhonu.

## 2026-09-27 08:02 CEST — GPS aktualizace připravená pro SideStore

Hotovo:
- Nové IPA buildu 6 je ve Stahování; zachovává stejné ID a je ověřené.

Rozhodnutí:
- Pokračování autorizuje přípravu aktualizace, ne push či nasazení serveru.
  Starý vývojový profil se nesmí použít k přímé instalaci; SideStore jej nahradí.

Další krok:
- Ruční import přes SideStore, Append Team ID off, ověřit data a novou platnost.

Navrhované další kroky:
- GPS1–GPS4, mapový odkaz pro Janu, Viewer/RT3/RT4, M3/M4.

Technický důkaz:
- Podepsaný build a strict codesign PASS, ZIP integrita a shoda binárky PASS.
  Velikost/hash a postup v GPS_CAPTURE_REPORT.md. Kód nezměněn od 3fbf7232;
  předešlá plná brána platí, nyní pouze statická kontrola dokumentace.
  Telefon, soukromý archiv a služby beze změny; fyzická GPS NEOVĚŘENO.

## 2026-09-27 08:33 CEST — data a GPS1 fyzicky PASS

Hotovo:
- Nová verze se otevřela, data fungují. Nový okamžik bez povolené GPS
  správně uvádí nepřítomnost polohy; data a GPS1 PASS podle Míly.

Rozhodnutí:
- Bez nového rozhodnutí či změny kódu. GPS1 není důkaz polohy/přenosu.

Další krok:
- GPS2: venku povolit GPS při používání, počkat na připravený bod a vytvořit
  nový okamžik; ověřit skutečnou polohu a zachování offline/po otevření.

Navrhované další kroky:
- GPS3 přenos, zbývající GPS4, mapový odkaz a Janin Viewer; M3/M4.

Technický důkaz:
- Míla: „GPS u tohoto okamžiku není uložená ... všechna data fungují“.
  Dříve potvrdil nové tlačítko. SideStore 7 DAYS na snímku, přesná expirace
  neověřená. Žádné souřadnice, nový podpisový zásah, push či deploy.

## 2026-09-27 13:24 CEST — první skutečný GPS bod

Hotovo: GPS2 — část získání a uložení bodu PASS podle Míly, přesnost ±8 m.

Rozhodnutí: Bez nového rozhodnutí; přesnost je hlášený odhad telefonu.

Další krok: Offline vytvořit nový bod a ověřit zachování po zavření/otevření.

Navrhované další kroky: GPS3 přenos, zbytek GPS2/GPS4 a mapový odkaz pro Janu.

Technický důkaz: Míla hlásí „GPS uložena“ a ±8 m. Souřadnice nečteny.
GPS2 není celé PASS; restart/offline, média a přenos nejsou tímto doložené.

## 2026-09-27 13:30 CEST — GPS offline a po otevření

Hotovo: Nový GPS okamžik vznikl offline a poloha zůstala po zavření/otevření.

Rozhodnutí: Bez nového rozhodnutí; GPS2 je stále částečně PASS, média zbývají.

Další krok: GPS3 — přenést malou dávku a ověřit uloženou GPS na Macu.

Navrhované další kroky: Média GPS2, GPS4 a mapový odkaz pro Janu.

Technický důkaz: Míla potvrzuje „GPS offline + po otevření PASS“.
Souřadnice nečteny; přenos a mediální větve nejsou tímto doložené.

## 2026-09-27 13:44 CEST — GPS u fotografie a komentáře

Hotovo: Míla potvrzuje GPS u nové fotografie (±4 m) a komentáře (±11 m).
Předchozí dva GPS markery jsou prokazatelně uložené i na Macu.

Rozhodnutí: Bez nového rozhodnutí. Telefonní PASS neznamená doručení médií.

Další krok: Přenést nové foto/komentář a ověřit jejich GPS i média na Macu.

Navrhované další kroky: Zbývající GPS2/GPS3, GPS4 a mapový odkaz pro Janu.

Technický důkaz: Read-only Mac 45 Momentů / 133 operací / 2 GPS markery,
43 bez GPS, 0 konfliktů, oba recovery flagy=false, quick_check OK.
U obou GPS shoda všech čtyř polí přijatý payload → uložený Moment,
platný hash zprávy a zachování po novém otevření DB. Nová média dosud
nejsou v tomto snapshotu; opakovaný přenos bez duplikátu neověřený.
Souřadnice ani obsah nebyly vypsané; token, služba, síť a Viewer nezměněné.

## 2026-09-27 13:47 CEST — přenos fotografie a komentáře s GPS

Hotovo: Obě média i jejich GPS jsou na Macu. Telefon po synchronizaci 47/0.

Rozhodnutí: Bez nového rozhodnutí; rozdíl hlášené přesnosti fota nezakrývat.

Další krok: V telefonu zkontrolovat detail stejné fotografie: ±4 m nebo ±6 m.

Navrhované další kroky: Zbývající GPS2/GPS3, GPS4 a mapový odkaz pro Janu.

Technický důkaz: Read-only Mac 47 Momentů / 138 operací / 4 GPS body,
48 ověřených médií celkem. Nové foto a audio ověřeny velikostí a SHA-256.
Všechna čtyři GPS pole u všech bodů shodná mezi přijatou zprávou a DB
i po novém otevření, hashe zpráv platné, 0 konfliktů, oba flagy=false,
quick_check obou DB OK. Foto uložené zaokrouhleně ±6 m proti hlášení ±4 m,
komentář ±11 m. Shoda přenosu na serveru neprokazuje shodu detailu telefonu.
Bez výpisu souřadnic/obsahu, změny tokenu, služby, sítě nebo Vieweru.

## 2026-09-27 13:51 CEST — potvrzená přesnost fotografie

Hotovo: Detail fotografie v telefonu ukazuje ±6 m, shodně s Macem.

Rozhodnutí: Bez nového rozhodnutí; původní hlášení ±4 m opraveno Mílou.

Další krok: Krátké video s GPS (zbývající mediální větev GPS2).

Navrhované další kroky: Zbytek GPS2/GPS3, GPS4 a mapový odkaz pro Janu.

Technický důkaz: Míla potvrzuje „Ukazuje to +-6 m“. Mac ±6 m byl ověřen
v 13:47; nyní bez opakování DB auditu a bez změny dat, tokenu nebo služeb.
Přenos fota/komentáře doložen, plné GPS2/GPS3 tím ještě nejsou PASS.

## 2026-09-27 13:58 CEST — video s GPS doručeno

Hotovo: Video má GPS ±11 m v telefonu i na Macu; soubor dorazil beze změny.

Rozhodnutí: Bez nového rozhodnutí. Video větev uložení/přenosu PASS.

Další krok: Opakovat synchronizaci bez nového záznamu a ověřit stejné počty.

Navrhované další kroky: Zbytek GPS2/GPS3, GPS4 a mapový odkaz pro Janu.

Technický důkaz: Míla potvrzuje GPS ±11 m a dokončenou synchronizaci.
Read-only Mac 48 Momentů / 140 operací / 5 GPS bodů / 49 ověřených médií.
GPS u všech pěti bodů shodná přijatý payload → DB → nové otevření DB,
hashe zpráv platné. Tři GPS média (foto/audio/video) ověřena velikostí
a SHA-256 proti účtenkám. 0 konfliktů, oba recovery flagy=false, quick_check OK.
Bez přehrání soukromého obsahu nebo výpisu souřadnic; služby a token nezměněné.
Offline/restart mediálních větví ani opakovaný přenos tím nejsou doložené.

## 2026-09-27 14:21 CEST — minimalistický Viewer a mapový odkaz

Hotovo: U povoleného okamžiku s GPS je lokálně odkaz „Otevřít místo v mapě“,
odhad přesnosti a upozornění na předání bodu Apple Mapám po kliknutí.
Dosavadní dny/texty/foto/audio/video zachované. Bez nové instalace iPhonu.

Rozhodnutí: Na Mílovo přání pokračujeme Viewerem; zbývající okrajové GPS
zkoušky necháváme neověřené, neoznačujeme je dodatečně PASS.

Další krok: Potvrdit nasazení Camino serveru a grant pro Janu plus nastavení
odkazu v Cockpitu s potřebným restartem. Bez takového souhlasu nyní nenasazeno.

Navrhované další kroky: Společný RT3/RT4 a mapový klik, M3/M4, kontrola podpisu 1. 10.

Technický důkaz: 45/45 cílených testů PASS a rychlá statická brána PASS.
Projekce chrání owner-only/hidden/unknown, grant/obnovu/konflikt; HTTP testy
chrání auth, staré URL, referrer a allowlist mapového odkazu. EXIF beze změny.
Syntetický HTML náhled vygenerovaný; browser smoke neproveden, prohlížeč
není dostupný. Živě viewer_granted=false, Cockpit link configured=false,
privátní HTTPS zdravé, Funnel off. Report `camino/docs/VIEWER_MAP_REPORT.md`.
Při opakované kontrole GPS počet 48/140/5 beze změny; nejde o nucený retry.
Žádné souřadnice/tokeny v Gitu, žádný push/deploy/grant ani placené volání.

## 2026-09-27 15:17 CEST — Viewer pro Janu zprovozněný

Hotovo: Soukromý Viewer běží nad stávajícími daty, včetně mapových odkazů.
Cockpit má nastavené Otevřít Camino; samostatné přihlášení jana připravené,
heslo předané do schránky Macu. Token telefonu zůstal stejný.

Rozhodnutí: Míla schválil nasazení, Do deníku včetně GPS pro Janu a restart
Cockpitu, poté přesnou globální brzdu pro LaunchAgent. Současná data označil
za testovací/nahraditelná kromě dalšího testovacího využití; nyní nic nemažeme.

Další krok: Otevřít Viewer z Cockpitu, přihlásit se a společně ověřit jeden den.

Navrhované další kroky: RT3/RT4 se Safari/mapovým klikem, M3/M4, podpis 1. 10.

Technický důkaz: Registrované stop/upgrade/enable-viewer/start na 125fddbbcb56,
plná brána 1833/1833 PASS. První start OSError, po ověření volného portu
opakovaný start uspěl. Cockpit registrované nasazení, PID 72621→8376, smoke 5/5.
Privátní HTTPS 200: 6 dnů, 35 povolených Momentů, 5 správných mapových odkazů,
49 mediálních URL HEAD 200, video Range 206/16 B, žádná čekající média.
Owner-only/skrytá ID v HTML nepřítomná, anonymous/owner na Viewer i reader
na owner API 401. Archiv/identita/tabulky/originály/owner token hashově shodné,
48 Momentů / 140 operací / 49 médií / 228226831 B, oba recovery flagy=false.
Konfigurace a DB snapshoty zachované; ostatní env hodnoty shodné, Serve beze změny.
Žádný push, iPhone update, reálný mapový klik ani tvrzení fyzického RT3/RT4 PASS.

## 2026-09-27 15:27 CEST — První uživatelské potvrzení Vieweru

Hotovo: Míla po předání nasazeného Vieweru uvádí „Zdá se, že vše funguje
skvěle...“. Zapsané jako potvrzení základní funkčnosti, bez změny aplikace.

Důkaz a hranice: Uživatelské hlášení; konkrétní zařízení/síť, přehrání
jednotlivých médií ani otevření mapy neurčuje. RT3 částečně potvrzený,
nikoli celý PASS; fyzický RT4 (skrytí po změně na Jen pro mě) zatím nedoložený.
Technický audit z 15:17 se neopakuje a není vydáván za nové měření.

Další krok: Krátká zkouška s Janou a jeden test skrytí záznamu po synchronizaci,
potom M3 nezávislá záloha a M4 cestovní návod/přejímka; podpis zkontrolovat 1. 10.
Bez změny dat, restartu, nového nasazení nebo push.

## 2026-09-27 17:53 CEST — Buffer společné aktualizace

Hotovo: Diagnostikované zavádějící hlášení po dokončení mobilní dávky
uložené jako B01 do cestovního plánu, bez opravy či nového podpisu.

Rozhodnutí: Míla chce chybu odložit a zvážit společnou aktualizaci s názvy.
Pozdější doplňování názvů na Macu má provádět on, nikoli Jana.

Další krok: Při návratu schválit nejmenší rozsah B01/B02 před implementací.

Navrhované další kroky: Společný build a krátký test včetně pravdivých stavů;
M3 nezávislá záloha; M4 přejímka a obnova podpisu před cestou.

Technický důkaz: Snímek ukázal čekání na Wi-Fi po serverovém ověření videa.
Read-only audit v 17:44: 51 Momentů, 58 médií, všechny soubory velikostí/SHA-256
shodné, 0 konfliktů, oba recovery flagy=false. Kód ruší grant po dokončení,
ale synchronize/networkChanged nastavují čekání bez podmínky neodeslané práce.
Bez čtení journalu telefonu nejde doložit všechny jeho tehdejší položky.
RT3/RT4 ani GPS okraje se tím nezvyšují na PASS. Jen dokumentační změna.

## 2026-09-27 18:14 CEST — Jednosměrné názvy a oprava mobilního stavu

Hotovo: Lokálně přidané nepovinné názvy Momentů v telefonu, přenos na Mac
a zobrazení ve Vieweru. Dokončená mobilní dávka už nemá jen kvůli vyčerpanému
souhlasu hlásit čekání na Wi-Fi. Podrobnosti a výsledky ověření v
`camino/docs/TITLES_AND_TRANSFER_STATUS_REPORT.md`.

Rozhodnutí: Míla výslovně schválil nejprve telefonní aplikaci/názvy a opravu
B01. Tok názvů je jednosměrný; pozdější opravy na Macu se nevracejí do telefonu.
Adam zvolil odložený owner editor s lokálním přepisem názvu, který telefon
nepřepíše; Jana zůstává čtenář. Samostatné názvy připojených souborů nyní nejsou.

Další krok: Po ověření samostatně nasadit server s podporou názvů a připravit
jednu podepsanou aktualizaci telefonu, zachovat stávající aplikaci a data.

Navrhované další kroky: Krátký sdružený fyzický test; M3 nezávislá záloha;
M4 a podpis před cestou; owner editor Mac až podle času a kreditů.

Technický důkaz: Cíleně Swift 47/47, doména/projekce 21/21, HTTP 14/14,
Swift wire → ASGI API → reopen/Viewer 1/1 PASS, UI relaunch/clear 1/1 PASS,
generic iOS build 7 bez podpisu PASS, plná brána 1836/1836 PASS.
Neprovedené fyzické kroky drží uvedený report. Core Data schéma a originály
beze změny; title je nová revize. Starší server explicitně odmítnut před
odesláním názvů, staré přesné obálky zůstávají. Nasazení ani instalace neprovedené.

## 2026-09-27 20:04 CEST — Podepsaná aktualizace připravená

Hotovo: Build 7 s názvy a opravou mobilního stavu je podepsaný a zabalený
ve Stahování jako Camino-Names-7-20260927.ipa. Starý balíček a data zachované.

Rozhodnutí: Míla schválil nasazení, podpis a instalaci. Nové přepnutí
LaunchAgentu vyžaduje přesnou globální brzdu, kterou jsme vyžádali.

Další krok: Po potvrzení přepnout server, ověřit podporu názvů a zachování dat;
teprve potom importovat aktualizaci přes SideStore do stejné aplikace.

Navrhované další kroky: Jediný krátký fyzický test názvů a mobilního stavu;
M3/M4; případný owner editor Mac zůstává odložený.

Technický důkaz: Podepsaný build a strict codesign PASS, stejné ID/tým/zařízení
jako build 6, ZIP a shoda všech 5 souborů PASS. Profil do 4. 10. 18:07 CEST;
SideStore podpis/expirace až po importu. Služba/privátní HTTPS ověřené jako
dostupné před nasazením, Funnel off. Žádný stop/upgrade, push ani instalace.

## 2026-09-27 20:35 CEST — Server připravený na názvy z telefonu

Hotovo: Server a soukromý Viewer přijímají novou verzi s názvy. Všechna
původní data a přístupy zůstaly zachované; IPA build 7 je připravený k importu.

Rozhodnutí: Míla potvrdil novou globální brzdu pro registrovaný upgrade
LaunchAgentu. Tailscale, tokeny ani běžící Cockpit se nemění. Push neproveden.

Další krok: Import Camino-Names-7-20260927.ipa přes SideStore do téže aplikace
bez odinstalace; Customize AppID zapnuté, Append Team ID vypnuté.

Navrhované další kroky: Krátký fyzický průchod názvu a mobilní dávky;
M3/M4. Mac owner editor nadále odložený.

Technický důkaz: Registrovaný stop/upgrade/start, release 403180320849.
Před/po shodné metadata, identita, owner/reader token a archiv: 51 Momentů,
155 operací, 58 originálů ověřených SHA-256, 263 578 290 B; oba recovery
flagy=false. HTTPS moment_title_v1 PASS, Viewer a 6 denních stránek HTTP 200,
anonymní přístup i záměna owner/reader 401. Soukromá trasa a Cockpit zdravé,
Funnel off; upgrade uchoval snapshoty DB a původní konfiguraci. Plná brána
nezměněného kódu 1836/1836 PASS. Fyzický import, nový SideStore podpis a přenos
názvu/mobilní regrese zatím NEOVĚŘENO; neproveden downgrade ani smazání dat.

## 2026-09-27 21:31 CEST — Přílohy a přehled dne, potom delší testování

Hotovo: Míla potvrzuje názvy Momentů i přenos v předchozí aktualizaci.
Lokálně doplněné názvy jednotlivých fotografií, videí a celých komentářů;
telefon novější nahoře a počty příloh, Viewer rozbalovací karty.

Rozhodnutí: Viewer se na výslovné přání Míly dál čte od rána k večeru.
Přejmenování nepřesouvá Moment. Po jednom společném balíčku delší používání
stejné verze a sběr drobností; žádné další rychlé kosmetické verze.
Kritické chyby dat/soukromí/záznamu/přenosu se tím neodkládají. Mac editor později.

Další krok: Samostatně schválit a provést
serverovou aktualizaci, podpis a import stejné aplikace bez odinstalace.

Navrhované další kroky: Krátká fyzická přejímka B03+B01; delší běžné testování;
M3 nezávislá záloha; M4 před odjezdem. Jana zůstává pouze čtenář.

Technický důkaz: 49 Swift, 31 Python doména/projekce/layout, 15 HTTP a jeden
skutečný Swift wire → API/reopen/Viewer test PASS. iOS build 8 bez podpisu,
UI 2/2 a plná brána 1838/1838 PASS; detaily v reportu B01/B02/B03. Staré přesné obálky,
originály i verified média se nemění; feature gate attachment_title_v1,
nový audio layout před názvem session. Bez schématové migrace; downgrade po
nové operaci nepodporovaný. Fyzický build 8 a Safari NEOVĚŘENO. Žádný nový
push, deployment, podpis/IPA, token ani změna osobního archivu v tomto kroku.

## 2026-09-27 21:56 CEST — Podepsaný build 8, server čeká na brzdu

Hotovo: Balíček nové verze s názvy příloh je podepsaný a ověřený ve Stahování.
Telefon se zatím nezměnil.

Rozhodnutí: Míla schválil nasazení, podpis a instalaci. Pro zásah do
LaunchAgentu je vyžádaná nová přesná globální brzda; dosud nedoručená.
Push není součástí tohoto pokynu.

Další krok: Po potvrzení přepnout registrovaným upgrade server a ověřit
archiv, přístupy a attachment_title_v1; teprve potom import stejné app.

Navrhované další kroky: Krátký B03+B01 průchod; delší používání stejné verze;
M3 nezávislá záloha; M4 před odjezdem.

Technický důkaz: Zdroj ee10ec28, build 0.1.0 (8), strict codesign a všech
5 souborů IPA shodných s podepsaným výstupem PASS. Stejné ID/tým/zařízení,
profil do 4. 10. 18:07 CEST; SideStore expirace až po importu. SHA-256 a
velikost v TITLES_AND_TRANSFER_STATUS_REPORT.md. Plná brána nezměněného kódu
1838/1838 již PASS. Žádný stop/upgrade, push, změna tokenů/sítě ani instalace.

## 2026-09-27 22:13 CEST — Server B03 nasazený, nyní import buildu 8

Hotovo: Soukromý server a Viewer přijímají názvy jednotlivých příloh.
Viewer má rozbalovací karty; archiv a přístupy zůstaly zachované.

Rozhodnutí: Míla dodal novou přesnou globální brzdu pro tento upgrade.
Registrovaný stop/upgrade/start hotový. Síť, tokeny ani Cockpit se nemění.

Další krok: SideStore import Camino-Attachments-8-20260927.ipa do stejné app,
bez odinstalace; Customize AppID on a Append Team ID off pro tento import.

Navrhované další kroky: Krátký B03+B01 průchod; delší testování stejné verze;
M3 nezávislá záloha; M4 před odjezdem.

Technický důkaz: Release ab34bb5ec217 obsahuje kód ee10ec28. Před/po startu
shodná metadata, identita, owner/reader tokeny a archiv: 53 Momentů,
170 operací, 62 SHA-256 ověřených originálů / 271 510 864 B, recovery flagy=false.
HTTPS attachment_title_v1, Viewer a 6 dnů HTTP 200, 40 výchozích zavřených karet;
anonymní přístup a záměna rolí HTTP 401. Funnel off, Cockpit healthy.
Upgrade uchoval DB snapshoty a konfiguraci, nikoli nezávislou M3 zálohu.
Po stopu krátce obsazený port bez poslouchajícího procesu; po uvolnění normální
start, bez kill či úpravy síťových ochran. Fyzický import a přejímka B03/B01
dosud NEOVĚŘENO; žádný push. Podpis a SHA-256 IPA viz report.

## 2026-09-28 13:23 CEST — Buffer B04, nikoli vývoj mazání

Hotovo: Zapsaný požadavek na mazání každého typu obsahu a jednotlivých příloh
s reálným uvolněním telefonu. Míla potvrzuje základní funkčnost buildu 8.

Rozhodnutí: Pouze buffer změn, nic neimplementovat. Přenos smazání do Vieweru
další dávkou je Adamův návrh; zachování již přenesených originálů v neveřejném
Mac archivu zatím není Mílovo schválené rozhodnutí.

Další krok: Upřesnit rozsah smazání na Macu; pokračovat v testování stejné verze.

Navrhované další kroky: Večer kontrola rozběhnuté recovery zálohy; M3/M4;
případné budoucí mazání až po samostatném schválení.

Technický důkaz: Read-only kontrola dosavadního kontraktu neměnných originálů
a ochrany Vieweru; návrh B04 v TRAVEL_MVP_PLAN.md rozlišuje lokální uvolnění,
doručené smazání, retry/obnovu a historické kopie. Žádné nové runtime testy,
změny aplikace/služby, nasazení, podpis, push ani skutečné smazání.

## 2026-09-28 13:40 CEST — Schválená archivní pojistka B04

Hotovo: Upřesněný buffer B04: již přenesené originály zůstanou v neveřejném
archivu Macu, po budoucím smazání v telefonu zmizí z aktivního Vieweru.

Rozhodnutí: Míla souhlasí s touto archivní pojistkou. Žádný vývoj ani smazání
nyní nejsou povolené; Jana zůstává čtenář. Míla požádal také o přístup k Vieweru.

Další krok: Uložit existující čtecí heslo do správce hesel; dál testovat build 8.

Navrhované další kroky: Večer kontrola recovery zálohy; B04 jen sbírat;
M3/M4 zůstávají.

Technický důkaz: Existující reader přístup jana ověřený živým soukromým HTTPS,
HTTP 200. Heslo nevypsané, nezapsané do dokumentace ani změněné; žádná rotace,
restart, nasazení nebo změna aplikace. Uložení hesla uživatelem není ověřené.

## 2026-09-28 22:04 CEST — Autorizovaný c+p+n celého balíčku

Hotovo: Předpublikační audit čistého main a obou zarovnaných profilů.
B03 server je nasazený z ab34bb5ec217; Míla používá build 8.

Rozhodnutí: Míla výslovně schválil c+p+n všeho, včetně připravené sovy
pro 29. září. B04 zůstává jen buffer; žádný vývoj mazání ani nové IPA.
Neměnit tokeny, Serve/Funnel, archiv ani znovu instalovat nezměněné Camino.

Další krok: Plná brána a push přesného celého balíčku, řízené nasazení
aktuálního main do Cockpitu a živé ověření; výsledek v běhové deployment receipt.

Navrhované další kroky: Zítra veřejná kontrola sovy; pokračovat v delším
testování buildu 8; M3/M4.

Technický důkaz: Audit main a1382856 před tímto zápisem: 10 commitů / 31 cest,
origin 22dea402 je předkem, profily čisté/zarovnané. Žádný force push ani
přepis historie. Předchozí plná vývojová brána 1838/1838 nenahrazuje dnešní
publikační bránu. Nové fyzické scénáře ani recovery záloha zde neověřované.

## 2026-09-29 18:59 CEST — B04 lokální mazání před novým buildem

Hotovo: Implementováno potvrzené lokální mazání celého Momentu i jednotlivé
foto/video přílohy. Komentář nebo Úvaha se mažou jako celá audio session včetně
technických segmentů; u připojené session zůstává rodičovský Moment. Běžící
foto/video/audio capture mazání zablokuje. Trvalý tombstone je v SettingRecord,
originál se uvolňuje až po potvrzení metadata a restart smazaný obsah nevrátí.
Synchronizační fronta potlačí dosud neodeslané create položky, přijatá historie
zůstává zachovaná.

Rozhodnutí: Míla výslovně schválil implementaci před novým buildem a fyzickými
testy. Změna je lokální část B04; serverový delete/Viewer, Mac archivní pojistka
pro již přenesené originály a podepsaný iPhone build nejsou tímto krokem hotové.
Žádný push, deploy, podpis ani skutečné uživatelské mazání dat se neprovedlo.

Důkaz: 56/56 Swift package testů PASS, generic iOS Simulator build bude znovu
ověřen po poslední úpravě. Nové testy pokrývají restart tombstonu, zachování
rodiče při mazání přílohy, blokaci aktivního capture, fyzické uvolnění JPEG a
potlačení čekající sync práce. Fyzické iPhone UX, reálné volné místo a Viewer
server mazání zůstávají NEOVĚŘENÉ.

Další krok: Dokončit serverový delete kontrakt jako samostatný krok, potom nový
podepsaný build a krátké fyzické testy mazání/obnovy bez odinstalace.

## 2026-09-29 20:35 CEST — B05 pořadí obsahu v detailu Momentu

Detail Momentu má nahoře čtyři akce pro přidání komentáře, Úvahy, fotografie a
videa; existující a nově přijatý obsah je pod panelem. Foto/video je newest-first
podle aktuálního pořadí přijatých záznamů. Lokální ukládání, privacy, synchronizace
a vazby příloh nebyly změněny.

Důkaz: 56/56 Swift testů, generic iOS Simulator build a 8/8 UI testů PASS.
UI relaunch scénář potvrdil titulky foto/audio po asynchronním uložení. Fyzický
iPhone, push, deployment a podepsaný build pro tento krok ještě nejsou provedené.

Riziko a další krok: Samostatný AssetRecord timestamp zatím neexistuje; pokud bude
potřeba přesné časové pořadí po migraci, bude to další datový krok. Nejbližší je
schválený fyzický průchod nového buildu bez odinstalace současné aplikace.

## 2026-09-29 20:47 CEST — B05 build na iPhonu

Podepsaný build z aktuálního commitu byl nainstalovaný přes CoreDevice na spárovaný
iPhone 14 Plus bez odinstalace. Camino `0.1.0` se stejným bundle ID se spustilo;
stávající data zůstávají v aplikaci. IPA `Camino-MomentOrder-9-20260929.ipa` je
uložené lokálně v Downloads.

Automatické ověření zůstává 56/56 Swift, simulator build a 8/8 UI PASS. Fyzické
ověření panelu, přidání přílohy a newest-first pořadí ještě čeká na Mílův průchod.
Další krok: otestovat jeden Moment bez odinstalace; při problému aplikaci nemazat.


## 2026-10-12 19:47 CEST — P2-C/D: nasazený editor a skutečné MP4 v Cockpitu

**Hotovo:** Film Camino v běžícím Cockpitu nabízí editor a oba hotové
720p/1080p filmy dne 6. 10., revize 1, přibližně 3:20. Existující MP4
se použily přímo, bez nového renderu. Původní Camino a všechna data jsou
zachované.

**Rozhodnutí:** Míla potvrdil „ok p+n cockpit“: publikovat připravený
editor a nasadit pouze Cockpit. Telefon, Camino služba, originály ani
síť se nemění.

**Další krok:** P2-E: fyzicky otevřít editor a přehrát celý skutečný film
se zvukem přes Film Camino.

**Navrhované další kroky:** Ruční umístění samostatných hlasových částí
a přejímka takto upraveného filmu; P2-F až po přijetí základu.

**Technický důkaz:** Nasazený `7c9547fc`, nový Cockpit PID 35526, otisk
`4f1f0c17ac72659f`, účtenka `deployed`, smoke 5/5. Plná místní brána
1907 testů OK (319,041 s), přednasazovací statická brána PASS. Živý
HTTP/HTTPS root/editor 200, 25 záběrů a 5 hlasových nabídek; oba MP4
HEAD 200 / Range 206 s přesnými bajty. Celé HTTPS finále má shodný
SHA-256. Archiv před/po přesně shodný: 624 operací, 82 Momentů, 216
originálů, 1 673 901 399 B, identity/tripy a všechny SHA-256. Camino
nadále `e95568b7999e`, PID 67017; owner HTTP/HTTPS, Viewer/mapa/map-data
200, foto/audio/video Range 206, anonymní Viewer 401. Serve shodný,
Funnel off. Safari/iPhone ovládání a celý lidský poslech NEOVĚŘENO.
[GitHub brána 38285925799](https://github.com/Belisarius-Mila/PythonMF/actions/runs/38285925799) nasazeného `7c9547fc` má success: 1907 testů OK, 13 podmíněně přeskočených, 203,452 s. Skutečné render testy a všech 19 editor testů prošly místně bez přeskočení.


## 2026-10-12 20:14 CEST — první hodnocení filmu OK, editor zítra

**Hotovo:** Míla 12. 10. hodnotí první skutečný film „na první dobrou ok“ a strukturu editoru dobře. Ovládání vyzkouší 13. 10.; není hlášená chyba vyžadující dnešní opravu.

**Rozhodnutí:** Dnes ukončit relaci; pokračovat zkouškou editoru 13. 10.
Žádné nové vývojové, renderovací ani provozní změny nejsou potřebné.

**Další krok:** 13. 10. ověřit ovládání: změnit pořadí dvou záběrů a délku jedné fotky, vyčkat uložení, obnovit stránku a přehrát dílčí náhled. PASS: pořadí i délka zůstanou uložené a náhled odpovídá střihu.

**Navrhované další kroky:** Ruční komentář a podrobná P2-E přejímka;
P2-F až po přijetí základu a samostatném zadání.

**Technický důkaz:** Uživatelské hodnocení v této relaci. Zařízení, profil
a rozsah poslechu nejsou uvedené; není to úplný protokol P2-E. Technické
ověření nasazení zůstává v `P2CD_EDITOR_MP4_REPORT.md`. Tento krok mění
pouze projektové zápisy, bez nového renderu či nasazení.


## 2026-10-13 18:11 CEST — video se zvukem opět startuje; příčina nepotvrzená

**Hotovo:** Po cílených telefonních testech Míla hlásí, že video se
zvukem v Caminu opět běží i se zapnutým Bluetooth. Kamera, tiché video
a Komentář fungují. Aplikace se neaktualizovala ani nepřeinstalovala.

**Rozhodnutí:** Příčinu nepřipsat Bluetooth bez reprodukce. Pracovní
hypotéza je dočasně zaseknutá příprava zvuku videa; další opravu
neodvozovat jen z matoucí hlášky o mikrofonu.

**Další krok:** Ukončit a uložit nynější klip, přehrát a potvrdit
slyšitelný zvuk. Při návratu závady nejdřív zachytit přesnou hlášku
a předchozí činnost.

**Navrhované další kroky:** Ovládání filmového editoru po stabilizaci
běžného záznamu; podrobná P2-E přejímka zůstává otevřená.

**Technický důkaz:** Uživatelská pozorování a čtení nezměněného kódu.
Samostatně nepotvrzené uložení/poslech posledního klipu a chybějící
telefonní log nedovolují označit kořenovou příčinu či úplný PASS.
Report `VIDEO_AUDIO_INCIDENT_20261013.md`. Tento krok mění jen zápisy.


### 2026-10-14 17:26 CEST — Odmítnutá metadata, příprava bezpečné diagnostiky

Hotovo:
- Mac je dostupný a dosavadní archiv prošel úplným integritním auditem. Připravené doplnění ukáže technický důvod konkrétního odmítnutí bez soukromého obsahu; dosud není nasazené a přenos není opravený.

Rozhodnutí:
- Míla odložil film a zadal diagnostiku přenosu. Žádná nová instalace, reset, změna identity, sítě nebo archivních dat. Nasazení není dosud schválené.

Další krok:
- Po aktuálním potvrzení řízeně nasadit diagnostiku pouze Camino služby a jedním opakováním telefonní synchronizace zachytit konkrétní důvod.

Navrhované další kroky:
- Cílená oprava podle doloženého důvodu a kontrola dokončení metadat i médií.
- Film/editor až po obnovení spolehlivého přenosu.

Technický důkaz:
- HTTP/HTTPS 200, flags false, žádný konfliktní kandidát; 740 operací, 103 Momentů, všech 234 ověřených originálů / 1 870 503 746 B má správné SHA-256. Cílené testy 17/17, plná brána 1909/1909 a sedm samostatných nových testů PASS; izolovaný import PASS. Report `METADATA_REJECTION_INCIDENT_20261014.md`.


### 2026-10-14 17:55 CEST — Diagnostika odmítnutých metadat nasazená

Hotovo:
- Mac už umí zaznamenat technický důvod odmítnuté operace bez soukromých textů, médií, GPS, UUID či přihlašovacích údajů. Nasazení dokončené, konkrétní chyba zatím nezachycená a přenos není označený za opravený.
- Archiv před/po přesně shodný včetně všech 234 ověřených originálů; owner HTTP/HTTPS, Viewer/mapa a foto/audio/video Range fungují. Čtyři snapshoty DB a původní konfigurace ověřené; Cockpit a Serve beze změny.

Rozhodnutí:
- Míla přesnou větou globální brzdy potvrdil nasazení diagnostiky pouze Camino služby. Žádná instalace telefonu, změna validace, reset, párování, archivní oprava ani síťový zásah.

Další krok:
- Jeden telefonní pokus „Synchronizovat nyní“; přečíst bezpečný nový log a podle konkrétního důvodu cíleně opravit přenos.

Navrhované další kroky:
- Po opravě ověřit dokončení metadat i médií; film/editor naváže později.

Technický důkaz:
- Registrované stop/upgrade/start: vydání `e815ae75dc38`, PID 75891. Shodných 740 operací, kurzor 740, 103 Momentů, identity/tripy a 234 originálů / 1 870 503 746 B, SHA-256 PASS. Owner/Viewer/mapa HTTP/HTTPS 200, mediální Range 206, anonymní Viewer 401. Cockpit PID 35526 / otisk `4f1f0c17ac72659f`, smoke 5/5; Serve otisk shodný, Funnel off. Karta schvalování vyčištěná; report `METADATA_REJECTION_INCIDENT_20261014.md`.


### 2026-10-14 18:01 CEST — Zachycená neplatná změna názvu přílohy

Hotovo:
- Mílův telefonní pokus je zachycený: stále stejná operace názvu přílohy 741 končí HTTP 422. Server nevidí platnou cílovou fotografii/video u požadovaného Momentu; přenos není opravený.

Rozhodnutí:
- Žádné nové rozhodnutí o opravě dat. Kontrola vazby, přijaté přesné obálky, cursor a originály zůstávají zachované.

Další krok:
- Zjistit od Míly, zda před závadou přejmenoval či smazal přílohu; podle doložené příčiny připravit cílenou opravu.

Navrhované další kroky:
- Po opravě ověřit navazující metadata i média. Další opakování stejného telefonního pokusu nyní nepomůže.

Technický důkaz:
- Bezpečný log: `status=422 code=invalid_request reason=title target must be a photo or video of this Moment kind=update_metadata sequence=741`, shodný při opakování. `CaminoSyncDiscovery` vychází z živých Assetů, zatímco snapshot zachovává historické změny názvů; `suppressDeletedContent` odstraňuje deklaraci smazaného Assetu, ale ne název přílohy ponechaného Momentu. Jde o doložené riziko kódu, nikoli ještě potvrzený spouštěč tohoto incidentu.


### 2026-10-14 18:41 CEST — Místní oprava fronty po smazání přejmenované přílohy

Hotovo:
- Mílou potvrzený scénář je zopakovaný. Připravené výslovné storno zachovává odmítnutý požadavek i revize a dovolí pokračovat ve stejném pořadí bez přepsání přijaté historie nebo médií. Dosud není nasazené.
- Balíček stejného Camina 0.1.0 (18) a chráněné soukromé stažení jsou místně ověřené; SideStore podpis a skutečný přenos na telefonu zůstávají otevřené.

Rozhodnutí:
- Míla potvrdil několikeré přejmenování/smazání. Oprava je pouze pro smazané fotografie/video, s místním tombstonem, čerstvým důkazem odmítnutí a dodatečným serverovým ověřením. Diagnostické schválení není schválení nového nasazení.

Další krok:
- Po konkrétním aktuálním potvrzení pouze Camino server/staging, potom SideStore aktualizace stejné aplikace a fyzický sync.

Navrhované další kroky:
- Ověřit původní telefonní data, video se zvukem, Komentář a dokončení přenosu. Film až později.

Technický důkaz:
- 68 Swift testů, 52 cílených API/HTTP/workflow testů, arm64 build, CRC/binární roundtrip a izolovaný import PASS. Nepodepsaný IPA 1247937 B, SHA-256 `42c964f9579fe09663632dbafc7a2dfc85e6e8d6424f2c9a7f04fef07ec64f51`. Živý diagnostický server nezměněný; report `METADATA_REJECTION_INCIDENT_20261014.md`.

- Kompatibilita: dosavadní server `e815ae75dc38` přečetl syntetickou historii po stornu a přesně zopakoval všech osm přijatých obálek bez změny stavu; živý archiv se neotevřel pro zápis.


### 2026-10-20 10:35 CEST — Moje filmy a výběr dalšího dne

Hotovo:
- Místně implementovaný přehled ověřených filmových projektů a výběr dalšího
  dne z Mac archivu. Samostatná karta drží svůj výběr; střih, revize a exporty
  jsou vždy vázané na konkrétní projekt, také při práci workeru.
- Neuložené změny brání přepnutí, síťový výpadek zachová koncept v kartě
  a pozdní odpověď nemění vybraný den. Přehled nevydává soukromé/skryté
  ani nově neplatné projekty.
- Současný film má revizi 5; osm původních JSON souborů a všech šest hotových
  výstupů před/po shodných SHA-256. Nevznikl žádný produkční projekt ani render.

Rozhodnutí:
- Míla schválil navržený další krok. Více jednodenních projektů nyní,
  P2-F společný vícedenní film/kapitoly později. Adam realizuje tento zásah
  do persistence a výběru; bez autorizace nového push/deploye.
- Míla hodnotí první film/střih dobře a místní přehrávání plynule;
  nejde o doložení všech jednotlivých fyzických testů editoru.

Další krok:
- Po samostatném p+n nasadit pouze Cockpit přes registrovanou Lunu
  a fyzicky ověřit přepnutí dvou dnů se zachováním původního střihu.

Navrhované další kroky:
- V druhém dni uložit úpravu, ověřit reload a vrátit se k prvnímu filmu.
- P2-F spojení dnů/kapitoly až po přijetí přehledu; celý nový Mac odděleně.

Technický důkaz:
- 60/60 cílených testů a plná brána 2 137/2 137 PASS.
- Testy: dva syntetické dny, cizí zdroje a výstupy odmítnuté, vlastní revize,
  worker druhého dne, read-only katalog, aktuální soukromí a HTTP parametry.
  Node testy ověřují dvě nezávislé karty, neuložený/offline koncept a pozdní odpovědi.
- Logy `camino_film_library_targeted_final_20261020.log`,
  `camino_film_library_preservation_final_20261020.log`,
  `camino_film_library_gate_final_20261020.log`; report `P2CD_EDITOR_MP4_REPORT.md`.
- Nová UI přejímka Mac/iPhone neprovedená, nástrojový prohlížeč nedostupný.
  Záloha z 19. 10. zachovaná, služba Camino a síť se nepřepínaly.


### 2026-10-20 17:20 CEST — Trvalé mazání vybrané filmové varianty

Hotovo:
- Místně implementované „Smazat natrvalo“ pro celý export, dílčí náhled a
  neúspěšný pokus. Nabízí konkrétní revizi/úsek a velikost všech pracovních
  souborů; seznam dílčích náhledů nově ukazuje i časy úseků.
- Fyzické odstranění všech pracovních pokusů vybrané varianty bez koše či
  nové kopie. Malá technická metadata brání obnovení starým request ID.
  Po přerušení lze dokončit zbývající již potvrzené soubory.
- Dosavadní „Moje filmy“ bylo nasazené přes Lunu na `96ce7bab`;
  Míla ověřil druhý den a vytvoření MP4. Nové mazání ještě nasazené není.

Rozhodnutí:
- Nový výslovný požadavek nahrazuje starší zachovávání všech exportů.
  Platí jen pro vědomě vybranou filmovou variantu a její pracovní soubory;
  originály, uložený střih, ostatní varianty a zdrojové náhledy se zachovají.
- Přesná věta globální brzdy před konkrétním smazáním podle místního pravidla.
  Žádné automatické čistění záloh ani produkční mazání během vývoje.

Další krok:
- Po samostatném p+n jen Cockpit přes Lunu, potom fyzicky potvrdit a smazat
  jeden nepotřebný dílčí náhled; po reloadu ověřit zmizení a nedostupný odkaz.

Navrhované další kroky:
- Ověřit zachování přehratelného finále a úprav obou dnů.
- Další úpravy druhého dne podle Míly, P2-F zůstává samostatnou etapou.

Technický důkaz:
- 71/71 cílených testů a plná brána 2 146/2 146 PASS.
- Syntetické zkoušky zahrnují více pokusů/segmentů, dvě stejné dílčí varianty,
  dvě současná mazání, výpadek uprostřed operace, bezpečné dokončení,
  odmítnutí cizího projektu/odkazu/hardlinku a aktivního workeru.
- HTTP potvrzení a Origin, zrušení/nesprávná věta v UI a GET/HEAD/Range 404;
  staré render ID se neobnoví, nový výslovný render zůstává možný.
- Logy `camino_export_delete_targeted_final_20261020.log`,
  `camino_export_delete_gate_verified_20261020.log`, `camino_export_delete_preservation_20261020.log`.
- Staré externí zálohy a stažené kopie tato akce neodstraňuje; otevřený
  soubor může držet bloky do ukončení přehrávání/stahování. Nejde o SSD secure erase.
- První plná sada: 2 145 testů, jedna kolize worker lease v existujícím testu předání Luny; samostatný modul 13/13 PASS. Produkční Luna se neměnila. První log zachovaný jako `camino_export_delete_gate_20261020.log`.

## 2026-10-20 22:13 CEST — Příprava fotografického ovládání pro Lunu

Hotovo: Míla potvrdil funkční opravu osiřelých metadat. Nově požaduje u fotografií Otevřít fotografii a odstranit jejich renderovaný náhled záběru. Vývoj i p+n výslovně Lunou; nejprve zprovoznit širší delegaci. Centrální vývojová role již gpt-6-luna/high, přejímací kontrakt připravený, samotná funkce zatím chybí.
Rozhodnutí: fotografie otevřít v nové kartě bez renderu či diskové kopie, video ovládání zachovat.
Další krok: předat vymezený kód a nezměnitelné syntetické testy skutečné Luně.
Navrhované další kroky: kontrola návrhu a schválené p+n pouze Cockpitu.
Technický důkaz: 4 přejímací testy záměrně FAIL pro chybějící metodu, bez chyb prostředí; originály a projekty nebyly změněné. Riziko: soukromí musí být ověřeno i po dekódování, žádná raw metadata v obrazu.

## 2026-10-20 22:23 CEST — Fotografie ve střižně vyvinuté Lunou

Hotovo: Fotografie mají lokálně Otevřít fotografii v nové kartě a nemají renderovaný náhled záběru. Read-only PNG bez EXIF/GPS a bez diskové kopie; správné natočení/ICC, aktuální projekt/soukromí/hash a kontrola po dekódování. Video ovládání zachované. Funkční kód skutečně vytvořila Luna, Adam zkontroloval a převzal; opravil pouze citaci old, testové literály, úklid testserveru a složený frontendový otisk.
Rozhodnutí: výslovný vývoj Lunou i pro více souborů a JavaScript; žádná nová kopie médií, video zachovat.
Další krok: Ověřit finální účtenku schváleného p+n 92b4b7704c6503fb8b2ed300b600c7f9 a živý audit. Při completed navázat fyzickou přejímkou fotografie v Cockpitu na Macu/iPhonu; p+n slepě neopakovat. Tento Git checkpoint zachycuje stav před vydáním; výsledek publikace/nasazení je v přesné účtence a logs/luna_photo_release_20261020.log.
Navrhované další kroky: pokračovat v již rozpracovaném střihu dne 8; vícedenní film zůstává pozdější samostatný krok.
Technický důkaz: Skutečný model gpt-6-luna/high; původní job d67ea8e3a4c26b3c088fd33a821194e8, přijatá kontrola 393b9e1a2d6920d7ed27d41c74473cea, 4 původní FAIL → 4 PASS. Další modelový pokus neproběhl, původní odhad 0,161725 Standard, kontrola 0. Node PASS; integrační běh 69 testů, po opravě jediného fixture rozměru původních 68 PASS + konkrétní 1 PASS. Statická brána PASS. Důkazy logs/luna_photo_accepted_20261020.log, luna_photo_integration_tests_20261020.log, luna_photo_frontend_contract_final_20261020.log. Riziko: fyzická přejímka uživatelem zatím neprovedená; pozdější změna soukromí nebo vstupů obraz správně zablokuje.

## 2026-10-23 08:11 CEST — První krok zoomu fotoaparátu

Hotovo:
- Zoom fotografie i videa je místně implementovaný: gesto dvěma prsty, skutečná aktuální hodnota a podporované volby 0,5×/1×/2×. Zadní kamera přednostně používá dostupný virtuální víceobjektivový přístroj, náhled začíná na 1×. Limity a měřítko se berou ze zařízení; 2× není slib optického teleobjektivu. Swift 79/79 PASS, arm64 Debug a Release 0.1.0 (20) PASS, nepodepsaná IPA ověřená. Instalace, fyzická přejímka, push a nasazení neprovedené. Další krok: aktualizace stejné aplikace přes SideStore a fyzické foto/video zkoušky podle CAMERA_ZOOM_REPORT.md; případné p+n pouze registrovanou Lunou.

Rozhodnutí:
- Míla schválil první krok: zoom gestem a rychlými volbami. Ostření dotykem,
  expozice a blesk zůstávají mimo tento krok. Další p+n provádí Luna.

Další krok:
- Aktualizovat stejné Camino přes SideStore a fyzicky ověřit foto/video zoom,
  zvuk, přední kameru a návrat z pozadí; aplikaci s daty neodinstalovávat.

Navrhované další kroky:
- Podle fyzické přejímky případná úzká oprava; případné p+n až samostatně
  schválenou registrovanou cestou. Samotné serverové p+n neaktualizuje iPhone.

Technický důkaz:
- Pět nových testů měřítka a limitů; celá Swift sada 79/79 PASS. Arm64 iOS
  Debug i Release build PASS. Release IPA 0.1.0 (20), stejné bundle ID,
  ZIP/CRC a shoda kopie ve Stahování PASS. Telefonní hardware NEOVĚŘENO.
- Report `camino/docs/CAMERA_ZOOM_REPORT.md`; logy a build receipt v
  `data/private/camino_zoom_20261023/`. Žádná změna datového schématu ani synchronizačního kontraktu.
- Osiřelý prázdný index.lock bez držitele byl přesunut do technického archivu
  v projektu, původní Git index zachován. Nesouvisející změna Xcode projektu
  zůstává mimo tento checkpoint; profilový sync vyžaduje čistý zdrojový main.

## 2026-10-23 09:16 CEST — Texty a komentáře ve střižně

Hotovo:
- Lokální panel nabízí povolené přijaté texty deníku, jejich úpravu pro film,
  vložení do titulku nebo samostatné časované karty. Hlas má poslech celého
  zdroje / ruční výběr úseku a výslovné vložení od vybraného záběru.
- Předchozí dva commity jsou přes Lunu pushnuté a nasazené do Cockpitu
  (účtenka 698ae54bb9df52516cd35c2821f88f4c, plná brána 2174, smoke 5/5).
  Míla následně potvrzuje funkčnost zoomu; podrobný telefonní protokol tím nevznikl.

Rozhodnutí:
- Míla schválil vývoj navrženého panelu. Žádný souhlas s novým p+n, přepisem
  audia, generovanou řečí nebo změnou existujícího produkčního střihu.
- Film pinuje přijatou textovou revizi; originály, deník i starší střihy
  zůstávají neměnné, Jen pro mě a skryté zdroje mimo film.

Další krok:
- Funkčně ověřit uložení, soukromí, kartu a poslechovou kopii před publikováním.

Navrhované další kroky:
- Po samostatném p+n Lunou krátký vlastní náhled s titulkem, kartou a hlasem.
- Chybějící konkrétní text sledovat od uložení v telefonu po přijetí na Macu;
  bez čerstvé telefonní evidence nepřisuzovat chybu přenosu.

Technický důkaz:
- Statická brána --skip-unit-tests, py_compile, Node --check a diff --check PASS.
- Read-only revize 5 dne 6. 10.: 25 záběrů, 5 hlasových nabídek, 0 zapnutých
  hlasů a 0 přijatých textů. Archiv má 8 append_text / textových revizí;
  povolené texty v 5 dnech. Jedna textová nabídka i přesná reference ověřené
  čtením jiného existujícího dne bez uložení. Žádný produkční render nebo
  přepis projektu; původní Xcode nastavení SHA-256 shodné.
- Automatické testy a funkční render/Safari NEOVĚŘENO; nelze tvrdit provozní
  opravu. Hlas je umístěný absolutním časem, po změně obrazu zkontrolovat.
- Podrobnosti camino/docs/FILM_TEXT_AUDIO_REPORT.md; čtecí účtenky pouze private.

## 2026-10-23 09:53 CEST — Oprava kontrolního otisku před p+n

Hotovo:
- Očekávaná délka, počet řádků a SHA-256 složené stránky Cockpitu odpovídají
  zkontrolovanému novému panelu. Cílený kontrakt znovu PASS; žádná jeho
  kontrola nebyla vypnutá. Funkční kód panelu se touto opravou nemění.

Rozhodnutí:
- Míla výslovně zadal p+n Lunou. První úloha se neopakuje: plná brána
  selhala před pushem, živý GitHub prokazatelně zůstal na 07109721 a
  nasazení nezačalo. Po nutné opravě vznikne nový commit a přesné předání.

Další krok:
- Předat Luně opravený celý čekající balíček a vyčkat konečné účtenky.

Navrhované další kroky:
- Po potvrzeném nasazení fyzicky vyzkoušet text, kartu a poslech komentáře.

Technický důkaz:
- Účtenka a3d0c4730ea1ef7a0e9f3b5f7a2336b7: attention, bez potvrzeného
  push/deploy. Zachovaný plný log: 2174 testů, jediný FAIL v původním
  délkovém/otiskovém fixture; ostatní kontroly bez dalšího selhání.
- Přímý ls-remote ověřil původní GitHub head. Opravený kontrakt 1/1 PASS,
  kontroluje 564694 znaků, 11023 řádků a nový SHA-256. Soukromý důkaz
  failure_resolution.json a původní first_failed_gate.log se zachovávají.
- Plná nová brána a nasazení teprve přes další přesnou účtenku Luny;
  Safari a nové větve renderu tím zatím nejsou přijaté.

## 2026-10-23 10:49 CEST — Aktuální dokumentace Camina a filmové střižny

Hotovo:
- Hlavní rozcestník, iPhone návod, střižna a technické reporty popisují zoom,
  přijaté texty, titulky, karty, poslech, umístění hlasu a soukromé MP4.
- Opravené zastaralé stavy čekajícího p+n; funkční panel je prokazatelně
  pushnutý a nasazený. Historické etapy jsou označené jako historie.

Rozhodnutí:
- Míla výslovně zadal aktualizaci dokumentace, commit a jeho p+n Lunou.
  Dokumentace nemění aplikaci, data, existující střihy ani rozsah funkcí.

Další krok:
- Předat dokumentační commit registrované Luně a ověřit konečnou účtenku.

Navrhované další kroky:
- Fyzicky projít panel Texty a komentáře, uložení/reload a krátký náhled
  s titulkem, kartou a vlastním hlasem; podrobný zoom protokol jen podle potřeby.

Technický důkaz:
- Funkční vydání d8d16f1b: účtenka 4b1ed8c23af048f133e00971d0ad1038,
  completed, push/deploy confirmed, plná brána PASS (2174 testů), smoke 5/5,
  chráněné služby zachované. Při aktualizaci dokumentace HTTP znovu vrací
  nový panel a runtime otisk shodný s účtenkou.
- Obecné Mílovo potvrzení zoomu neprokazuje všechny telefonní scénáře.
  Samostatné nové větve renderu karty/poslechu ani Safari nejsou přijaté.
- Stav publikace tohoto dokumentačního checkpointu určí až jeho vlastní
  účtenka; výsledek předchozího funkčního vydání jej nezastupuje.
- Dokumentační kontrola: 11 Markdown souborů, 52 místních odkazů bez chyb;
  rychlá statická brána a diff --check PASS. Žádná funkční změna kódu.

## 2026-10-23 12:22 CEST — Místní podpis Xcode bez blokování pracovních proudů

Hotovo:
- Verzovaný projekt už nemá dvě duplicitní hodnoty DEVELOPMENT_TEAM.
  Debug i Release načítají stejný místní tým z ignorovaného LocalSigning.xcconfig.
- Původní uspořádání Xcode skupiny se dvěma existujícími referencemi zachované;
  celý původní soubor uložený pro obnovu jen v private. Žádný podpisový údaj
  se nepřidává do Gitu, nevzniká nový build/IPA ani změna telefonních dat.

Rozhodnutí:
- Míla schválil vyřešení lokálního Xcode WIP a úpravu panelu p+n, následné
  předání výsledných commitů registrované Luně. Bezpečnostní kontrola čistého
  main pro přepínání proudů zůstává zachovaná.

Další krok:
- Po commitu zarovnat čisté profily a ověřit Camino → MMTX → Camino;
  potom dokončit pravdivé stavy panelu p+n.

Navrhované další kroky:
- P+n celého opraveného balíčku Lunou a opakování přepnutí po nasazení.

Technický důkaz:
- Strukturální porovnání potvrdilo výhradně odstranění dvou duplicitních
  nastavení; skupiny a reference zachované. xcodebuild -showBuildSettings
  pro Debug i Release: místní tým účinný, bundle ID shodné. Původní lokální
  xcconfig má shodný SHA-256. Účtenky pouze data/private/human_adam_switch_release_20261023/.

## 2026-10-23 12:34 CEST — Živé ověření přepnutí po sjednocení Xcode

Hotovo: Po commitu a50a9007 a čistém zarovnání profilů skutečné přepnutí
Camino → MMTX → Camino prošlo. Debug i Release zachovávají účinný místní
podpisový tým; žádný podpisový údaj se nově necommitoval.
Rozhodnutí: Schválené oba body a společné p+n Lunou; ochrana čistého main
zůstává zachovaná. UI část je v kanonickém proudu project-cockpit.
Další krok: P+n obou commitů přes Lunu, následná kontrola a návrat do Camina.
Navrhované další kroky: Uživatel po obnově Human–Adam přepne na MMTX.
Technický důkaz: Dva skutečné registrované profile POST úspěšné, bez zprávy
či modelového tahu; redigovaný switch_before_ui.json pouze v private.


## 2026-10-23 20:35 CEST — Více projektů: společný základ a oddělení dat (kroky 1–2)

Hotovo:
- Jeden projekt je dosavadní Trip UUID. Volitelné termíny a archivace jsou
  samostatné revize, bez změny původních záznamů, front nebo DB schématu.
- Soukromý owner katalog zpřístupní přijatá metadata projektů. Rozpracovaný
  přenos A zůstane A po přepnutí na B i restartu; shodné názvy a dny se nemíchají.
- Příprava záznamu chrání původní projekt. Archivace blokuje nové zachycení,
  zachová čtení a dokončení již připravených záznamů/přenosů.

Rozhodnutí:
- Míla schválil celkový šestikrokový směr a nyní vývoj kroků 1–2 Adamem.
  Ovládání telefonu, výběr Vieweru/střižny a vydání jsou další kroky.
- Výběr projektu v telefonu je oddělený od archivace a povolení Vieweru.
  Žádná nová identita aplikace, veřejné sdílení ani automatická migrace.

Další krok:
- Po uzavření tohoto vývojového checkpointu krok 3: jednoduché ovládání
  projektů v telefonu, včetně termínů a archivace/znovuotevření.

Navrhované další kroky:
- Jasně vymezené obrazovky a návody navržené pro Lunu, integrace Adamem.
- Krok 4 projektový Viewer/Mac, krok 5 střižna, krok 6 fyzická přejímka.
- Později spojování denních filmů do celé dovolené.

Technický důkaz:
- 81 Swift testů a 57 cílených Python testů PASS. Skutečné Swift obálky,
  izolované API, oba soubory a vazby, restart/replay, konflikty i oddělené
  Viewer granty ověřené. Plná brána 2180 PASS a iOS build PASS.
- docs/MULTI_PROJECT_FOUNDATION.md; důkazy jen data/private/camino_projects_20261023/.
- Živá služba, archiv, střihy ani iPhone se nemění. Fyzická přejímka nové
  verze NEOVĚŘENO. Neprovádět p+n ani instalaci bez odpovídajícího pokynu;
  samostatná služba Camino musí před novou operací umět project_details_v1.


## 2026-10-23 21:03 CEST — Oprava větších fotografií ve střižně

Hotovo:
- Fotografie nad 4096 pixelů lze připravit pro náhled a film při omezeném
  vstupu. Celý záběr, poměr stran a původní archiv zůstávají zachované.
- Společný převod hlavního obrazu, orientace, ICC/sRGB a Lanczos pracovní
  kopie; náhled do 4096, film dál 720p/1080p. Video a HDR ochrany zachované.
- Konkrétní zdroj dne 14. 10. prošel PNG a odděleným 1s QA v obou profilech;
  původní fotografie, uložené střihy a dosavadní exporty zůstaly shodné.

Rozhodnutí:
- Míla schválil opravu po vysvětlení přepočtu do rozlišení filmu. Žádná změna
  rozlišení finálního profilu ani automatická úprava originálu.

Další krok:
- Samostatně schválené p+n registrovanou Lunou; potom finální export uložené
  revize dne 14. 10. a jeho uživatelská přejímka.

Navrhované další kroky:
- Po vyřešení incidentu pokračovat krokem 3 více projektů (ovládání telefonu),
  potom Viewer/Mac, střižna a fyzická přejímka celého toku.

Technický důkaz:
- 54 cílených filmových testů a 18 testů brány PASS, statická brána PASS.
  Syntetický 5918 × 3860 obraz: oba výstupy, okraje/pruhy, 30 snímků, celé
  dekódování; skutečný zdroj 720p/1080p QA PASS. Plný film čeká po vydání.
- docs/LARGE_PHOTO_REPORT.md, soukromé důkazy data/private/camino_large_photo_20261023/.
- Kód není nasazený; plná publikační brána až v samostatném p+n. Živá služba
  Camino a telefon se nemění. Nový commit naváže na lokální kroky 1–2 více projektů.


## 2026-10-23 21:49 CEST — Krok 3, příprava formulářů projektů

Hotovo:
- Založení a úprava názvu, termínů, zkušebního příznaku a archivace v jedné
  místní transakci. Neplatná data zachovají původní projekt i místní výběr.
- Model nabízí rozlišené oprávnění spravovat projekty a nově zaznamenávat.
  Archivace brání novému pořizování, nikoli čtení či doběhnutí přenosů.
- Předchozí oprava velkých fotografií i základ více projektů jsou podle
  účtenky Luny publikované a nasazené v Cockpitu; skutečný PNG HTTP 200.

Rozhodnutí:
- Míla zadal pokračování vývoje Camina. Výchozí návaznost je krok 3
  schváleného plánu; otázka na přednost serveru/Macu je položená asynchronně.
- Kritickou datovou část řeší Adam, jasně vymezené obrazovky navážou Lunou
  podle již schváleného rozdělení; integrace a přejímka zůstávají Adamovi.

Další krok:
- Dokončit ověření datové přípravy a předat ohraničené obrazovky projektů Luně.

Navrhované další kroky:
- Krok 4 výběr projektu a oprávnění ve Vieweru/Macu, krok 5 střižna.
- Krok 6 fyzický průchod dvěma projekty, později spojení denních filmů.

Technický důkaz:
- 82 Swift testů PASS; nově neplatné vytvoření/úprava, opětovné otevření DB,
  nezměněná identita a původní create_trip. Plná brána 2185 PASS a iOS build PASS.
- Důkazy data/private/camino_projects_ui_20261023/. Dřívější živé p+n:
  job 5b60714d658675cfedd05f1df1bafad7, commit 8bc31d07, 2185 PASS, smoke 5/5.
- Nová příprava není vydaná ani nainstalovaná. Telefonní a serverová
  aktualizace jsou samostatné operace; originály a živé projekty se nemění.


## 2026-10-23 21:59 CEST — Krok 3, návrh obrazovek čeká na nové předání

Hotovo:
- Datová příprava je lokálně dokončená v 176a6c66, Swift 82 PASS, plná brána
  2185 PASS a generic iOS build PASS. Uložení projektu je atomické.
- Luna vytvořila návrh obrazovek; předané zdrojové úseky ale omylem končily
  o jednu závorku dřív. Registrované převzetí návrh správně zastavilo.
  UI zdroje se nezměnily, opravený rozsah a nová přejímka jsou připravené.

Rozhodnutí:
- Nový placený pokus se automaticky neopakuje. Mílovi je položená žádost
  o jeden nový pokus se správným rozsahem. Oprava old bez změny new by
  ponechala přebytečnou závorku, proto se tato cesta nepoužila.

Další krok:
- Po výslovném potvrzení použít připravený luna_request_scopefix.json přes
  app.luna_development.run, pak kontrolu, accept a iOS/simulátor přejímku.

Navrhované další kroky:
- Dokončit krok 3; potom projektový Viewer/Mac (4), střižna (5), přejímka (6).

Technický důkaz:
- Návrh 971d17d401d57207ca3ef7d762836191, baseline 15 PASS, bez kandidáta
  a bez after. Jen 1 původní modelový tah, odhad 0,1073875 Standard;
  nejde o fakturační údaj. Privátní pracovní kopie návrhu prošla jen parse.
- Zdrojový problém je přesně první rozsah 46–74 místo 46–75; ostatních
  pět citací leží v povolených úsecích. Žádné ruční obejití accept brány.
- Důkazy data/private/camino_projects_ui_20261023/. Současná aplikace,
  originály, archiv i služby beze změny; nové commity nejsou publikované.


## 2026-10-23 22:28 CEST — Krok 3, ovládání více projektů

Hotovo:
- Telefonní obrazovky nabízejí vlastní projekty, volitelné termíny, přepínání
  a archivaci/znovuotevření. Archiv je čitelný, nové pořizování vypnuté.
- Úprava načte skutečné hodnoty a uloží celý formulář atomicky. Zkouška
  a původní záznamy zůstávají zachované; nové názvy nepřepisují identity.

Rozhodnutí:
- Míla výslovně schválil jeden nový vývojový pokus Lunou a p+n hotových
  commitů. Registrovaný návrh byl zkontrolován a převzat; Adam doplnil
  validační stav zakládání a identifikátor Zkoušky pro UI přejímku.
- P+n nasazuje společný Cockpit. Aktualizace služby Camino a instalace
  iPhonu vyžadují vlastní postup; nová fronta vyžaduje project_details_v1.

Další krok:
- Ověřit výsledek schváleného p+n v účtence c3aba0302d0661fbff03b131e65357a4;
  po dokončení navázat krokem 4 (projektový Viewer/Mac).

Navrhované další kroky:
- Krok 4 projektový Viewer/Mac, krok 5 výběr projektu ve střižně.
- Samostatná aktualizace služby a telefonu, poté fyzická přejímka dvou projektů.

Technický důkaz:
- Luna c39307ba80c8e9e373149a9a7696c220: baseline/after 15 PASS, accept applied.
  První nepřevzatý návrh zůstává historií; opravený pokus schválil Míla.
- Datová příprava 176a6c66: Swift 82 PASS, full 2185 PASS; UI Release
  a rychlá statická brána PASS. tři vybrané UI scénáře PASS (offline 1/1, projekty a přejmenování 2/2).
- Report camino/docs/PROJECT_MANAGEMENT_UI_REPORT.md; soukromé důkazy
  data/private/camino_projects_ui_20261023/. Skutečný telefon, mikrofon,
  kamera ani přenos nové verze nejsou tímto krokem přijaté.
- Git checkpoint zachycuje stav před publikací; konečný výsledek určuje
  přesná účtenka c3aba0302d0661fbff03b131e65357a4, nikoli předchozí p+n.


## 2026-10-23 22:39 CEST — Publikační překážka a oprava startovacího souběhu

Hotovo:
- Ovládání více projektů v 15e0467a má tři vybrané UI scénáře a Release PASS.
  Záznamy obou projektů zůstávají oddělené i po restartu a archivaci.
- Odhalená startovací kolize p+n má úzkou místní opravu: status během již
  existující 30s startovací lhůty nezkouší zámek workeru. Kontrola mrtvého
  workeru po lhůtě i zákaz souběžných workerů zůstávají zachované.

Rozhodnutí:
- P+n bylo výslovně předané Luně jednou a zastavilo se před publikací.
  Původní účtenka je zachovaná; žádný nový placený pokus ani ruční push/deploy.
- Prokázanou překážku opravil Adam v nezbytném rozsahu. Nové vydání až po
  samostatném potvrzení konkrétního opraveného balíčku.

Další krok:
- Předložit ověřený opravený balíček pro nový konkrétní pokyn p+n.

Navrhované další kroky:
- Po úspěšném vydání navázat krokem 4 projektového Vieweru/Macu.
- Službu Camino a stejnou aplikaci iPhonu aktualizovat samostatným postupem.

Technický důkaz:
- Původní účtenka c3aba0302d0661fbff03b131e65357a4: attention, push uncertain, deployment
  not_started. Přímé git ls-remote potvrzuje GitHub na 8bc31d07; nic nepushnuto.
- Brána: 2185 testů, 1 selhání test_native_one_call_runs_one_luna_and_returns_to_caller
  s BlockingIOError. Čtecí probe před startovací lhůtou krátce vlastnil stejný
  worker lock; skutečný worker jej proto nemohl získat.
- Oprava má deterministický regresní test zákazu probe v čerstvé úloze.
  57 cílených testů PASS, plná brána 2186 PASS (333,492 s unit část), opakovaný souběh 10/10 PASS. Důkazy pouze
  data/private/camino_projects_ui_20261023/release/failed_full_gate.log a
  release_lock_tests.log / release_fix_full_gate.log v nadřazené složce.
- Živý Cockpit zůstává na předchozím vydání. Telefon, samostatná služba,
  archiv i střihy se novým kódem neaktualizovaly.


## 2026-10-24 09:49 CEST — Více projektů, Viewer a střižna (kroky 4–5)

Hotovo:
- Nabídka telefonu ukazuje období, rozliší shodná jména a připomíná vypnutý
  Viewer nového projektu. Viewer nabízí pouze povolené cesty; každá má
  vlastní deník, mapu a odkazy médií, staré odkazy zůstávají použitelné.
- Jednotlivý grant lze výslovně povolit/odvolat bez změny čtecího přihlášení
  a ostatních cest. Obnova, konflikt, odvolání i staré URL zůstávají uzavřené.
- Střižna vybírá cestu před dnem a filmem. Stejná data/názvy se nemíchají,
  karty mají vlastní volbu a neuložený střih brání přepnutí. Render worker
  i výdej fotografie/exportu se řídí konkrétním uzavřeným manifestem.
- Předchozí opravený balíček do e11d949a má potvrzený push a nasazení
  Cockpitu v účtence e47cdb394ec5441c5d25632f11c8c995 (2186, smoke 5/5).
  Dřívější neúspěšná účtenka c3aba030 zůstává zachovanou historií.

Rozhodnutí:
- Míla zadal pokračování aplikace/Vieweru/střižny a posouzení Pythonu 3.15.
  Propojené bezpečnostní změny a integraci provedl Adam. Nové vydání služby,
  instalace telefonu a systémový upgrade mají samostatný postup/oprávnění.
- Python 3.15.1 je vhodný kandidát pro paralelní test. Místní 3.12.0rc3
  zasluhuje pozdější výměnu; resolver není skutečná provozní přejímka.

Další krok:
- Převzít místní checkpoint a samostatně určit vydání a fyzickou přejímku.

Navrhované další kroky:
- Schválené p+n Cockpitu; odděleně služba project_details_v1 a stejná aplikace
  iPhonu bez odinstalace, se zálohou/otisky a následnou kontrolou zachování.
- Krok 6: dvě cesty, přenos, Viewer a film na skutečném zařízení/Safari.
- Paralelní pilot Pythonu 3.15.1 s oddělenými závislostmi a plnou bránou;
  společný vícedenní film až jako další samostatná etapa.

Technický důkaz:
- 34 cílených integračních testů PASS, Node přepínání/karty/late response
  a reload PASS. Skutečné dva syntetické JPEG → PNG 1024×768 bez EXIF,
  jiné pixely a cizí asset HTTP 404. Archivy i původní filmové soubory shodné.
- iOS Release generic build PASS; plná brána 2193 PASS (453,570 s unit část), závěrečné 3 testy dispatcheru PASS. Browser v tomto
  prostředí není registrovaný; fyzické Safari/iPhone/přenos nové verze NEOVĚŘENO.
- Report camino/docs/MULTI_PROJECT_ACCESS_REPORT.md, soukromé důkazy jen
  data/private/camino_projects_20261024/. Žádná změna živých oprávnění,
  produkčního archivu, střihů, sítě, služby ani instalace aplikace.
- Python: reports/python_315_assessment_2026_10_24.md. Oficiální 3.15.1
  ověřené, 18 položek metadat a binární dry-run závislostí; bez instalace.

### 2026-10-28 15:14 CET — Poslední rozpracovaný film jako výchozí nabídka, lokálně

Hotovo:
- Střižna místně nabízí poslední platný uložený střih napříč cestami. Ruční volba zůstává při otevřené práci zachovaná a po novém otevření se nabídka znovu ověří.

Rozhodnutí:
- Míla požádal, aby se místo staršího Camino filmu nabízel poslední rozpracovaný. Použít existující čas poslední uložené revize, bez nového trvalého ukazatele nebo přepisu osobních střihů. Nové publikování či restart Cockpitu nebyly součástí tohoto kroku.

Další krok:
- Samostatné p+n do Cockpitu a potom skutečná přejímka výchozí nabídky po otevření.

Navrhované další kroky:
- Zachované dříve otevřené přejímky editoru, komentářů/importu a času vytvoření exportů.

Technický důkaz:
- Rychlá statická brána PASS. 86 cílených testů PASS / 31,137 s, nové regrese FAIL→PASS pro řazení podle poslední práce a návrat napříč cestami. Oprávnění/koš/manifest i textové vazby ověřené, neprocházejí se cizí exportní úlohy; hashy a mtime osobních revizí se nezapisují. Syntetické Node ověření staré volby, ručního refresh a opakovaného otevření PASS.
- Kontrolní místní API 0,771 s / 0,027 s; soukromé názvy, ID a obsah do zápisu nevstupují. Frontend SHA-256 d9c0bb7bb6c2b68f2be5203add479324757d7795f7bce51b14c7537695ed776c. Skutečný browser/Safari/iPhone NEOVĚŘENO. Bez nového push/nasazení, produkčního renderu nebo změny telefonu/služby. Report camino_film_resume_latest_20261028.md.

### 2026-10-28 15:37 CET — Terra p+n posledního rozpracovaného filmu dokončené

Hotovo:
- Cockpit podává opravenou střižnu s nabídkou posledního uloženého rozpracování napříč cestami. Aktuální HTML i serverová nabídka jsou živě ověřené; fyzická přejímka v prohlížeči zůstává otevřená.

Rozhodnutí:
- Míla výslovně zadal „Ok, terra p+n.“ Jeden registrovaný submit_release(wait=True) předal přesné dva commity a centrálně schválenou Terru 6.1/high; bez nativního pomocného agenta, změny modelu nebo retry.

Další krok:
- Po uloženém střihu obnovit Cockpit a ověřit poslední film po otevření, ruční volbu a opakované otevření.

Navrhované další kroky:
- Zachované dříve otevřené přejímky komentářů/importu a času vytvoření exportů.

Technický důkaz:
- Účtenka df3e2ff061892d509ed9a09c354af6d6 completed, push_state/deployment_state=confirmed, dva commity do 03b9047fb81a4c610fb097d7f8bad7f6e8cf18f2. Plná brána 2262 PASS / 381,8 s, smoke 5/5, protected_services_unchanged=true.
- Jedna kontrola Adama: GitHub/main 0/0 na vydaném headu před zápisem, health/HTML HTTP 200 a přesná shoda HTML SHA-256 d9c0bb7bb6c2b68f2be5203add479324757d7795f7bce51b14c7537695ed776c, code_stamp 693ef47d90d9a288. Živé resume_project patří povolené cestě a ověřenému filmovému katalogu; osobní identifikátory ani data nejsou v zápisu.
- Caller účtenku převzal; returned_to_adam=false nepotvrzuje automatický portálový návrat a není důvodem opakování. Předchozí 86 cílených testů PASS; browser/Safari/iPhone proklik NEOVĚŘENO. Následuje jen lokální výsledkový checkpoint, žádná další publikace.
