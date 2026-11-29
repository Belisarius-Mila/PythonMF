# Fotografie v Cockpitu — první produkční rozhraní

Vlastník je project-cockpit, navigace Knihovna → Fotografie. Schváleno 29.11.2026:
vyhledávání v systémové knihovně Fotek na Macu, dočasná schránka, konkrétní soubory
pro kopírování/stahování/WhatsApp a obě oddělené možnosti mazání. Desktop Mac a
Linux Mint jsou hlavní ovládací prostředí. Nový TVBCP se nezakládá.

## Uživatelský tok

Samostatná stránka /photos/ nabízí klíčová slova a volitelný interval včetně
koncového dne (Europe/Prague), dvacítkové stránky, zaškrtávání a schránku.
Pracovní JPEG má nejvýše1600px, náhled320px, každý nejvýše600KiB; export z iCloudu
povoluje síť. Jeden obrázek jde přes Clipboard API převést do PNG a kopírovat.
Více obrázků jde stáhnout jako ZIP. Stažení originálů je výslovná samostatná
akce a zachovává původní metadata včetně případného GPS.

WhatsApp: připravit soubory → další klik otevře systémové sdílení, pokud je
prohlížeč skutečně nabízí. Příjemce i Send patří do cílové aplikace. Mac/Mint
mají také stažení ZIP a ruční přiložení v aplikaci či WhatsApp Web. Předání
systémové nabídce není důkaz doručení; žádný automatický odesílač ani veřejné URL.

Používá se nativní search Fotek a PhotoKit. Dotaz je parametr pevného AppleEvent
handleru, nikoli vložený kód. Pomocník se spouští na pozadí (open -g) a AppleScript neaktivuje Fotky.
Cockpit si zachová popředí; případný systémový souhlas macOS potvrzuje člověk.
Nečte se interní DB.
Hledání nyní přijímá klíčová slova a datum, ne obecné souvětí od Terry; žádný
obraz se neodesílá modelu a neprovádí se placené AI volání. Textové hledání má
nejvýše2000 nativních kandidátů; uživatel může upřesnit dotaz/interval.

## Přístup a soukromí

Samotný přístup do Tailscale, Cockpitu nebo společného rozhovoru nedává přístup
k fotografiím. Míla páruje pouze vlastní zařízení jednorázovým48bit kódem,
platnost10min, nejvýše10 pokusů za10min. První kód vytváří místní registrovaný
workflow photo_library_pair do souboru Samantha_Fotografie_pripojeni.txt v
Downloads, práva0600. Další kód může vytvořit již připojené vlastní zařízení.

Cookie má HttpOnly, SameSite=Strict, Path=/api/photos a Secure mimo loopback;
server ukládá pouze hash náhodného256bit tokenu. HTTP POST navíc vyžaduje
přesný Origin a HTTPS mimo loopback. Všechny soubory, stav, joby a akce ověřují
toto samostatné párování. Nepřipojený stav obsahuje pouze paired=false.
Soukromé odpovědi mají no-store, žádná původní PhotoKit/cloud ID nejsou v UI.
Párovaná vlastní zařízení sdílejí jednu Mílovu knihovnu a schránku.

Produkční stav je mimo Git i release kopie, v Library/Application Support/
SamanthaPhotoLibrary: native pro podepsaného pomocníka a účtenky, state pro
soukromou SQLite evidenci. Bundle com.samantha.photo-library má vlastní TCC;
souhlas prototypu není přenositelný. macOS souhlas musí potvrdit člověk.
Žádné resety TCC. Workflow photo_library_build sestaví/ověří pomocníka,
photo_library_authorize spustí nejvýše jednu evidovanou úvodní žádost.
Rebuild změněného kódu může znovu vyžadovat systémový souhlas; historie sestavení
zůstává uchována. Limit prototypu se nemění, jeho soukromé kopie se nepřevádějí.

## Mazání

Dva oddělené scope: pracovní soubory Samanthy a originály v iCloudu/Fotkách.
Dialog ukáže přesný počet/náhledy, dopad, výchozí Zrušit a vyžádá přesnou větu:
Potvrzuji globální brzdu: rozumím riziku a chci pokračovat.
Enter nepotvrzuje. Ticket trvá5min a váže neměnný výběr, snapshot a jednu operaci.

Pracovní úklid smaže pouze konkrétní vlastněné JPEG/náhledy/stažené originály,
odpojí je od schránky, nesahá do PhotoKit. Předem kontroluje cestu, inode,
velikost a čas souborů; intent je trvalý před prvním unlink. Při přerušení se
žádné další unlink neopakuje. Čtecí ověření může uzavřít pouze již chybějící kopie.

iCloud delete ověřuje těsně před PhotoKit změnou přesná místní ID, fingerprint
snímku, cloud identitu, delete capability a plnou autorizaci. Native guard
opět validuje celý požadavek před mutací. Fotky mohou vyžádat vlastní dialog.
Úspěch vyžaduje callback success a skutečné zmizení z fetch. Pracovní kopie se
při mazání originálů nemažou. Nedávno smazané zpravidla30 dní; potom trvalá ztráta.
Purge nepodporujeme. Nejasný výsledek se označí uncertain, nikdy znovu delete.
Ověření používá původní účtenku a nezměněný nezvolený cloud snímek pro potvrzení
kontextu knihovny. Bez důkazu ponechá nejistotu.

## Obnova a limity

HTTP request UUID → durable job → native submission → started → soukromý výsledek.
Nejisté odpovědi se pouze dohledávají. Snapshot hledání a export mají samostatné
stabilní native identity; opakované stejné HTTP UUID nepřidá další native akci.
Pozdní úspěšná původní odpověď se načte i po přechodu do nejistoty;
původní native žádost se nikdy neposílá znovu. Další výslovné čtecí ověření může
později potvrdit dokončené smazání; současně běží nejvýše jedno ověření původní
akce a nikdy se tím neopakuje mutace. Zámek serializuje i procesy. Nejvýše20 vybraných snímků,200 ve schránce,
10 čekajících jobů,500MiB vlastních exportů; před exportem alespoň3GiB volného
místa. Originál max128MiB, jeden ZIP max128MiB. Interní cache iCloudu není
součástí této kvóty. Žádný automatický úklid nebo reset evidence.

Změněná verze snímku se znovu exportuje do nové vlastní cesty. Starý soubor se
automaticky nemaže a stále se započítává do kvóty. Dlouhodobá správa takových
osiřelých verzí je otevřený navazující krok; jejich fyzický úklid není skrytý.

## Důkaz a přejímka

Nové Python/HTTP/JS testy používají pouze syntetické soubory. Swift kontrakt
vykoná skutečný produkční guard s náhradní mutací:19 odmítnutých vstupů a1 přesný
povolený výběr, žádný přístup ke knihovně. Native self-test16 kontrol bez knihovny.
Programová targeted brána1883 testů PASS /688,9s, přímý retest45 PASS.
Finální integrační brána/commit/skutečné release jsou v soukromé účtence
`data/private/photos_cockpit_20261129/completion.json`.

Skutečné vyhledávání a iCloud download jsou prokázané pouze předchozím P0
(technical/photo_search_pilot.md), nikoliv tímto syntetickým testem produkce.
Produkční helper byl sestaven; při tomto vývojovém zápisu jeho počáteční OS
autorizace ještě čekala na člověka. Aktuální grant se ověřuje soukromou původní
účtenkou, nikoli předpokladem podle oprávnění P0.
Živé testy mazání soukromých fotek ani skutečné odesílání se neprováděly.
Vizuální ovladač prohlížeče byl nedostupný, takže fyzický Mac/Mint, schránka,
WhatsApp a zamčený/offline Mac zůstávají v uživatelské přejímce.

P+n je výslovně autorizované a provádí se pouze registrovaným submit_release
s wait=True. Skutečný výsledek se čte z výše uvedené completion.json a přesné
release účtenky; tento vývojový dokument sám neprokazuje publikaci. Základ pro
začlenění je main5aee67a8 se zachováním souběžného FR vývoje. Během cizího nebo
vlastního aktivního vydání neměnit main ani zmrazené vstupy. Při nejistotě
ověřit původní job ID, nevytvářet další vydání.

## Oprava přepnutí do Fotek — 29.11.2026

Uživatelské textové hledání s datumem doběhlo a připravilo20 pracovních kopií,
ale explicitní activate v handleru zakrylo Cockpit aplikací Fotky. Příčinou
tohoto hlášení nebyl pád ani timeout. Odstraněna aktivace a samotný pomocník
se spouští open -g. Stávající návrat na stránku obnovuje polling přes
visibilitychange; žádný dotaz se tím znovu neodesílá. Nové regresní kontroly
hlídají handler i skutečné argumenty jediného durable spuštění.

Po ověřeném sestavení provést čtecí textový dotaz s kontrolou popředí
před/po; nevynucovat aktivaci jiné aplikace. Nový ad-hoc podpis může vyžádat
souhlas macOS. Výsledek opravy a vydání je v soukromé účtence
`data/private/photos_focus_20261129/completion.json`; fyzická přejímka Mac/Mint
zůstává odlišná od automatického důkazu. Žádné mazání či odeslání.
