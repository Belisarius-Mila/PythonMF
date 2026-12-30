# Webové Camino · izolovaná zkušební verze

Vývoj podle předání z 30. 12. 2026. Pouze syntetická data. [Jedna společná zkouška na iPhonu](../docs/WEB_RECORDER_IPHONE.md) vyžaduje aktivní soukromé připojení. Provozní služba Camina, její archiv, účty, fronta nativního telefonu i živá střižna zůstávají mimo tento proces.

## Spuštění na vývojovém Macu

Z kořene Samanthy s existujícím prostředím serveru Camina spusť `.venv/bin/python -m camino.recorder.lab`. Terminál vypíše jméno nové soukromé dočasné složky a skrytě převezme nový náhodný kód vlastníka o alespoň 32 ASCII znacích. Nepoužívej produkční klíč. Adresa je `http://127.0.0.1:8786/camino-record/`. Proces poslouchá pouze na loopbacku. Kód platí po dobu běhu, zadává se při potvrzení a neukládá se do klientského kódu ani fronty.

Po restartu použij `--resume JMÉNO` pro tutéž označenou laboratoř. Nový archiv má jinou identitu. Dočasná složka není bezpečná dlouhodobá úschova. Volitelné `--share-trip UUID` jen při tomto obnovení povolí konkrétní existující zkušební cestu a vyžádá oddělený čtecí kód. ID cesty je v Nastavení záznamníku. Čtenář používá jméno `jana` a cestu `/viewer/projects`. Bez výslovné volby zůstane nová cesta vypnutá. Server nemá rozhraní pro udělování grantů na dálku.

## Oddělená zkouška s iPhonem

Porty 8443 a 8444 už využívají jazykové aplikace. Laboratoř má vlastní HTTPS na 8445.
Pro první zkoušku použij přímý QR kód. Cockpit se kvůli zkoušce nerestartuje.
Jeho volitelný odkaz vyžaduje novou verzi obou kontrol adresy a nastavenou
`CAMINO_RECORDER_LAB_URL` ve tvaru `https://STROJ.TAILNET.ts.net:8445/camino-record/`.
Samotné `--origin` ve vývojovém serveru žádnou trasu neotevírá.

Registrované operace jsou v `camino.recorder.trial`. Používej je na Macu
v prostředí serveru s balíčky `certifi` a `qrcode`. Každá zkouška má vlastní
složku pod `~/Library/Application Support/PythonMF/CaminoRecorderLab` mimo Git.

1. `prepare(run)` jednou založí prázdný archiv, uloží kopii rozhraní a ověří
   přijímač na 127.0.0.1:8786. Blokuje zápis. Po 24 hodinách čekání skončí.
2. `status(run)` ověří místní proces, stav Serve a vrátí otisk plánu. Před
   zpřístupněním zkontroluj vlastní iPhone, původní trasy a vypnutý Funnel.
   Bez přesné věty podle `global_safety_brake.md` se síť nemění.
3. `activate(run, expected_plan=…, confirmation=…)` váže souhlas na stejný
   plán. Spustí jen dočasný proces Serve, nejdéle na 24 hodin. Přijímač
   kontroluje identitu vlastníka předanou Serve, Host a u zápisu také Origin
   a náhodný kód. Čtenář ani cesty Vieweru nejsou přístupné. ACL se nemění.
   Ověření z Macu nenahrazuje zkoušku průchodu přes ACL ze skutečného telefonu.
4. Jen při `phase=ready`, `loopback=true`, `route_verified=true` a
   `card_ready=true` otevři na Macu soukromou kartu `Camino – zkouška na iPhonu.html`.
   Karta obsahuje kód pro tento běh, QR jen adresu. Nic z karty nesdílej.
5. Při nejasném výsledku zkontroluj pouze původní `status(run)`. Předčasné
   ukončení přes `stop(run, expected_plan=…, confirmation=…)` se vztahuje
   na vlastní dočasný proces. Ověř `baseline=true` a `loopback=false`.
   Nikdy neresetuj Serve. Archiv, stav a místní karta zůstávají na Macu,
   ukončený proces už kód nepřijme. Nový běh automaticky nenavazuje na rozpracovaný den.

Při chybě načtení QR ověř živý stav, i když ještě neuplynula doba na kartě.
Dočasný Serve může skončit dřív. Při prokázaném výpadku před prvním použitím
ověř ukončení procesu, návrat původních tras, prázdný archiv bez zapisovatele
a platný rozsah souhlasu. Pro nový prázdný běh se stejnou adresou použij
`prepare(run, not_after=…)` s původním koncem v celých unixových sekundách.
Limit je součástí ověřovaného plánu a platí i po aktivaci. K přenosu je třeba
kód z nové karty. Při zahájeném přenosu zachovej identitu původního archivu.

## Co chrání data

- Jedna karta zapisuje pod Web Lock. IndexedDB drží katalog, vazby, koncept, frontu a rozepsané operace. Média jdou po 8 MiB do OPFS, při chybějícím rozhraní pro zápis do bloků IndexedDB. Před zveřejněním položky se znovu čtou bajty i uložené vazby. Úplný rozpracovaný zápis se při startu dokončí, neúplný zůstane evidovaný. Kapacita je odhad. Varování pod 2 GiB a rezerva 512 MiB nebrání pozdějšímu odnětí prostoru systémem.
- Kamera zaznamenává čas předání souboru z ovládání telefonu. Skutečný okamžik stisku závěrky nelze takto zaručit. U výběru z Fotek se zachová čas importu a ručně vybraný den. Čas pořízení se nevymýšlí. Původní bajty jsou ty, které vydal systémový výběr. Hlasové bloky z MediaRecorderu se ukládají průběžně. Pád může ztratit konec i přehratelnost části. Automatický restart mikrofonu není povolen.
- Statická mezipaměť obsahuje jen seznam souborů rozhraní. Denní export obsahuje nešifrovaný seznam, texty a data médií po nejvýše 64 MiB plus hlavička. Všechny části nesou stejný seznam a SHA‑256. Import nejdřív porovná celou sadu včetně obsahu, připustí jen shodný začátek dne a nezmění identitu zařízení. Otisk chrání proti poškození. Importuj jen vlastní důvěryhodné balíčky. Přenos na jiný telefon nepřebírá oprávnění zapisovatele.
- Potvrzení zmrazí seznam dne. Další dávka může přidat nové položky za původní. Mac opětovně používá již ověřené soubory. Kontrola se váže na identitu serveru, epochu, zařízení, ID dávky a otisk přesných bajtů seznamu. Po výpadku se nejprve čte stav stejného ID. Výsledek `verified` vyžaduje kontrolu projekce, vazeb, textů, velikostí a SHA‑256 všech originálů. Rozpracovaný den je mimo Viewer. Uzavření do ClosedDayStore má vlastní výslovné potvrzení a kontrolu úplnosti. Neúplný zvuk nebo chybějící délka videa uzavření blokují.
- Pro přírůstkové SHA‑256 bez načítání celého videa je přiložen jen modul SHA‑256 z `@noble/hashes@1.8.0` s licencí MIT. Vstup `export {sha256} from "@noble/hashes/sha2";` prošel esbuild 0.25.12 s `--bundle --format=esm --minify --legal-comments=none` a připojenou původní licencí. Za běhu se žádný kód nestahuje.

## Ověření 30. 12. 2026

- `.venv/bin/python -m unittest tests.test_camino_recorder` včetně Node kontraktů. Oddělené přístupy, revokace, jiný zapisovatel, ochrana soukromí, změna vazeb, přerušení a kontrola originálů. Syntetické JPEG, AAC/MP4 a H.264/MOV prošly převodem a dekódováním kopií. Doplňková místní zkouška HEIC a HEVC/MOV vytvořila dvě povolené položky, dekódované náhledy a platný projekt se dvěma záběry.
- `node tests/camino_recorder_browser.cjs` s externím playwright-core 1.56.1, místním Edge, FFmpeg a simulovaným mikrofonem. Šířky 320/390/430, jediná karta, otevření bez sítě, komentáře, přehrání videa, návrat konceptu, přerušené audio, zamítnutý mikrofon, nedostatek místa, náhradní IndexedDB, odmítnutí poškození, prázdné a opakované obnovení, potvrzená dávka s pozdějším dodatkem a uzavření dne. Prohlížeč pro test lze určit v `BROWSER`. Výchozí Python je `.venv/bin/python`.
- Stejný test s `--large` používá jednorázový samostatný profil. V anonymním profilu došlo při přípravě velkého souboru ke skutečnému odmítnutí kvóty. V samostatném profilu uloženy tři dny po 1 GiB. První den přenesen přes loopback s výpadkem po 64. části a ztracenou odpovědí po ověření. Celkem 128 různých přenosů po 8 MiB, jedna účtenka. Obnova z 16 částí dodaných v opačném pořadí se shodným otiskem. Zátěž tvoří umělá binární data, kodeky se zkoušely zvlášť.
- Místní testy neprokazují výdrž úložiště iOS, ovládání jednou rukou v terénu, hardwarovou kameru, mikrofon, GPS, sdílení do Fotek, živé připojení Tailscale ani skutečnou přejímku Janou. Převzetí zápisu od nativní aplikace, záloha a případné vydání vyžadují samostatné rozhodnutí.
