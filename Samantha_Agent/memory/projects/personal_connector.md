# Samantha Personal Connector

Stav 2026-12-02: první místní základ podle ZIP v0.2 je pushnutý a nasazený
v Cockpitu jako2dd2db72, code stamp d713f5361ec0e6f0. Kanonický pracovní proud
`project-samantha-infrastructure`, jeho existující handoff a TVBCP. Nový
TVBCP ani druhý SDK agent se nezakládají. Úplný audit: `docs/personal_connector/DISCOVERY.md`.

## Nasazené čtení a aktivované Dokumenty

Stávající Samantha SDK dostává dva nástroje: `personal_connector_status` a
`personal_connector_latest_photos`. Po výslovném pokynu Míly jsou celé Dokumenty nastavené a čtení zapnuté;
adaptér stále prochází jen první úroveň a podporované fotografie. Model nemůže měnit oprávnění ani poslat
obsah. Native Python operace jsou zapsané v capability registry.

Cockpit má odkaz Servis → Osobní konektor, stránku `/personal-connector`,
stav, výběr jedné složky, povolení, vypnutí a poslední tři fotografie.
Změnové POST vyžadují loopback klienta a přesný localhost Host/Origin.
Čtení jen první úrovně, JPEG/PNG/HEIC ověřené dekódováním, řazení mtime/name,
meze velikosti/pixelů/počtu, žádné symlinky nebo speciální soubory.
Krátkodobé file_id vážou generaci oprávnění a identitu/SHA-256; vypnutí je
zneplatní i po zapnutí. Před dalším použitím se soubor znovu ověřuje.

Privátní SQLite v `data/private/personal_connector/`, bez skutečných dat v
Gitu. Status a otevření stránky netvoří DB. Míla nyní povolil Dokumenty přes místní control API. Aktivace nečetla skutečné
fotografie; vývojové testy používají tmp.
Místní stav rozlišuje čtení na Macu od dosud nepřipojeného cloudu.

## Zachované a otevřené

Existující soukromý Sites/plugin pouze auditován, stále demo ping/list;
8 testů MCP zdroje PASS, nasazená verze 1 bez dokladu shody s Git HEAD.
Nenastaveny secrets, databáze D1/R2 ani veřejný přístup. Cloudový relay,
get_file/export obsahu, identity, polling/heartbeat, iPhone přes mobilní data,
WhatsApp, potvrzování send a LaunchAgent zbývají podle etap 3–7 ZIPu.
Nikdy nevydávat místní test za fyzickou přejímku nebo potvrzené doručení.

Původní vývoj v existující kopii Data na větvi
`data/samantha-personal-connector-p1-20261202` je začleněný do mainu.
P+n první etapy dokončené, bez instalace služby a bez cloudových změn.
Následuje místní fyzická přejímka a autentizovaný relay pro stávající
soukromý hosting; jeho publikace vyžaduje samostatný souhlas a ověření cíle.
Při neprůkazném servisním přístupu zastavit cloudovou část a navrhnout
alternativy s náklady; nezveřejňovat endpoint jako náhradní řešení.

## Ověření

22 funkčních/HTTP testů nového konektoru: syntetické JPEG/PNG/HEIC, poškozené
obsahy, shody časů, symlinky/FIFO, změna kořene/souboru během výběru,
vypršení po znovuotevření DB, vypnutí, přísná schémata SDK, stejné origin a
odmítnutí vzdáleného klienta. Samostatně 8 existujících MCP testů PASS.
Povinná cílená doménová brána:1870 PASS, podepsaná účtenka k implementaci.
Po doplnění pouze dokumentace rozhoduje program o převzetí pokrytí.
Vizuální browserová kontrola nedostupná (browser access host unavailable);
aktuální projektový zápis sám není provozní audit.


## Ověřené vydání

Účtenka59c7f1f35d87292f343d422626fbebba: completed,2 commity, push/deploy
confirmed,1870 PASS reused, smoke5/5 a chráněné služby shodné. Adam po
vydání jednou ověřil přesnou shodu živého HTML /personal-connector se zdrojem,
status vypnuto/bez mapování/bez cloudu/bez WhatsApp a nepřítomnost nové DB.
Přímá terminálová účtenka byla převzatá; returned_to_adam=false je portálový
příznak a není důvodem opakování. Detaily v soukromé release-verification.json.
Tento následný dokumentační zápis čeká na příští balíček.


## Navazující vývoj WhatsAppu (místní, dosud bez p+n)

`personal_connector_whatsapp.py` přidává ruční párování ověřeného čísla,
přesné hledání kontaktu, bezpečný návrh s přílohami, úplný místní náhled,
potvrzené podklady, zrušení a ověření původní operace. SDK má jen hledání,
přípravu a redigované dohledání; párování/potvrzení/export jsou jen místní UI.
Model nemůže odeslat. UI obsahuje chat link bez textu v URL, kopírování textu
a stažení přesně ověřených příloh pro ruční vložení do WhatsAppu.

Jde o ruční variantu povolenou zadáním, protože osobní API/bezpečný GUI sender
nebyly doložené. Skutečné odeslání je na uživateli v aplikaci WhatsApp;
výsledek je not_observed, ne tvrzení o neodeslání nebo doručení. Automatický
sender, cloud relay a mobilní volání nejsou součástí tohoto kroku.

77 cílených kontrol PASS a syntetická UI cesta v Safari až po podklady.
Povinná doménová brána podle skutečného kandidáta má vlastní podepsanou účtenku.
Technický kontrakt a primární zdroje: `technical/personal_connector_whatsapp.md`.
Dokumenty zůstávají skutečně aktivované v nasazené první etapě; nová WhatsApp
část je pouze v Data a čeká na samostatné p+n. Reálný kontakt se nepároval,
žádné zprávy ani fotografie se neposlaly, síťová/službová konfigurace beze změny.
