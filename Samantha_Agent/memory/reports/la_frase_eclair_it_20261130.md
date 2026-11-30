# La Frase éclair — Vocabulary IT

Italská obdoba aktuální Francouzštiny Jana, připravená místně na Mílův pokyn.
Soukromý runtime a obě hráčské relace používají oddělené IT identity. Dosavadní
francouzská služba, její databáze a publikované soubory nebyly měněné.

## Obsah a média

151 redakčně vybraných existujících vět z31 sloves. Všechny mají přesný
původní český i italský zvuk (Vlasta/Elsa,-10%) a skutečné obrázky. Všechny
šestice časování jsou explicitní; duplicitní sono se zachovává. Výběr nezahrnuje
imperativy, neosobní počasí ani minulé pomocné tvary. Sono se nerozhoduje jen
podle tvaru: redakční záznamy výslovně připínají osobu z českého významu.

Zastoupení io90/tu23/lui+lei8/noi22/voi6/loro2 je nerovnoměrné. Jde o první
sadu skutečných hotových vět; nevzniklo šest nových vět pro každé sloveso.
U sloves se náhodný plán nejprve rozprostře napříč skupinami. Odpovědní klíč
je výlučně v soukromém runtime, mimo docs/Git. Redakční zdroj odkazuje jen na
již veřejné obecné výukové věty; žádná osobní označení ani tajemství.

Builder ověřuje zdrojový UID, kompletní věty, nezměněné spoken texty, nahrávky,
SHA všech souborů a redakční obrazové úseky. Při změně odmítne sestavení před
zápisem. Existující balíček nikdy nepřepíše. Nová syntéza, obrázky ani síťové
placené požadavky nebyly potřebné. Výsledek prepared-v2 má151+151 MP3 a211
obrázků. První pomocný prepared-v1 zůstává zachovaný; neaktivoval se nikde.

## Herní průběh

Pro jednoho bez pozvánky nebo pro dva přes stejnou místnost a pozvánku.
10/20/30/50 kol,4/6/8/10/15s, dvě sekundy přípravy až po českém ended/ACK
všech účastníků. Výslovná možnost zopakovat či přeskočit nefunkční zvuk.
Šest karet io/tu/lui+lei/noi/voi/loro a šest tvarů; dvě správné volby za2 body,
chyba blokuje pouze svůj sloupec na1s. Celý čas doběhne i po správné odpovědi.

Výsledek přečte původní italskou větu právě jednou, s ručním opakováním.
Zájmeno lze v italštině vypustit; vzor zachovává původní přirozené znění,
nevydává uměle doplněné zájmeno za jinou nahrávku. Sólo/duo mají oddělené
sessionStorage, obnova nepřehraje odpověď ani vytvoření nové místnosti.
Čas lze změnit za hry od příštího kola. Duo čeká na potvrzení spoluhráče.

Soukromý port je výhradně loopback, API /api/vocabulary-it/rooms a vlastní
SQLite. Společné jádro má zpětně kompatibilní FR výchozí konfiguraci.
HTTP klíč nepodává, cizí host/origin odmítá; media podporují Range206.
Italská služba pravdivě oznamuje jen eclair. Původní třída a zvukové náhledy
Pexesa a ostatní IT stránky fungují ve svém dosavadním režimu.

## Místní spuštění

Ze Samantha_Agent:

    .venv/bin/python ../VocabularyIT/vocabulary_it_eclair.py --port 8794

Otevřít http://127.0.0.1:8794/vocabulary-it/eclair.html?solo=1
nebo režim Pro dva na dálku na téže místní službě. Loopback pozvánka sama
nezpřístupní hru jinému zařízení. Vzdálený provoz vyžaduje samostatně schválený
endpoint a registraci/aktivační plán; automaticky se neodhadoval ani nezapínal.
Veřejné Pages neumějí samy provozovat soukromé autoritativní herní API.

Nové sestavení v případě potřeby:

    .venv/bin/python ../VocabularyIT/vocabulary_it_eclair.py --build data/private/vocabulary-it-eclair/NOVY_BALICEK

## Ověření a hranice

Nové Python/HTTP a sedm Node scénářů používají skutečný korpus a herní server,
simulují pouze DOM, čas a audio ended. Kompletní10kolové sólo20/20, duo2:2,
pokračování stejné místnosti, české čekání obou,4→10s, výpadek bez opakované
odpovědi, obnova a nedotčené osobní výběry. Přesné původní věty a všechna média
se ověřují oproti manifestům, změněný klíč nebo audio se odmítají.
82 regresí dosavadního FR enginu prošlo. Finální doménovou a smluvní bránu
včetně přesných vstupů a lokálního SHA dokládá jediná private
vocabulary_it_eclair_20261130/completion.json.

Vizuální náhled nebyl dostupný: browser access host unavailable, nativní Safari
cgWindowNotFound. Neproběhla fyzická Mac/iPhone přejímka ani lidský poslech
nové hry. Není provedeno p+n, instalace služby nebo přestavba desktopové .app.

## Dodatečná oprava historických testů

První programová brána provedla512 testů; dvě historické IT kontroly selhaly
na starém celkovém SHA Pict/mapping.json. Schválený FR přírůstek daabc486 přidal
39 vazeb:1136→1175, žádná původní vazba změněná či odebraná. Z původního
commitu byl převzat přesný29320bajtový testovací snímek se SHA z nezměněného
IT vstupního manifestu (b6c15a68...). Kontroly nadále hashují tento přesný
historický podklad a porovnávají všech1136 původních vazeb s dnešním mapováním.
Ostatní zdrojové SHA jsou stále přesné. Nová negativní regrese odmítá změnu
i odebrání původní vazby. Produkční mapping, katalog ani historický manifest
se touto opravou nepřepisovaly. Finální brána se spouští znovu podle programu.

Vstup v italském Přehledu se zobrazí pouze na adrese se skutečně dostupným
slučitelným italským API. Samotné statické Pages bez služby tak nenabízejí
nefunkční start. Chyba služby ani ztracený síťový požadavek nemění osobní volby.


## Schválené vydání a vlastní služba —30.11.2026

Míla po lokálním2fa72748 výslovně schválil p+n a nasazení. Doplněna
registrovaná příprava/status/aktivace/ověření samostatné bezplatné IT služby
8444→8794. Launcher z commitnutého exportu běží pod -I -B s vlastním SQLite
a privátním151větovým balíčkem, přesným HTTPS originem a manifestem.
Cockpit předá ověřený původ ve fragmentu původního veřejného Vocabulary IT;
klient nečte osobní volby ani neposílá cross-origin API požadavek.

Před vydáním45 cílených Python PASS, po -B úpravě25 relevantních PASS;
obsahují13 lifecycle smluv, izolovaný reálný export/start a8 JS scénářů.
Programová brána, nový SHA a obě release účtenky jsou pouze v private
vocabulary_it_eclair_release_20261130/completion.json. Předběžný běh brány
byl před finální -B úpravou vědomě přerušen; není dokladem výsledku.

Čtecí audit potvrdil původní FR92882a0c běžící a volnou IT cestu. Změna
LaunchAgentu a Tailscale Serve zůstává až na přesnou globální větu po
předložení konkrétního plánu. Žádný Funnel, grant, platba ani restart FR.
