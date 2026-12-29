# Samantha — ověření a rychlost vydání

Proud `project-samantha-infrastructure`; kanonická pravidla
`../technical/validation_policy.md`, existující infrastrukturní handoff/TVBCP.

15.11.2026: Míla pověřil Adama další opravou a odmítl automatické plné brány
při vývoji/commitu/p+n velkého projektu. Místní politika validation-v3 má
cílené domény a smluvní sady pro sdílené komponenty. Plná regrese je pouze
noční CI nebo výslovný ruční `validation_gate.py --full`. Nevyžaduje se
plný základ pro nový soubor, změnu pravidel ani po expiraci účtenky.

Opravené skutečné cesty VocabularyEN CSV/katalog/obrázky a docs/data,
docs/assets včetně zvuků, vět a náhledů. Poslední Datova dávka503 cest
nově vybírá99 testů/9 modulů, žádná nezařazená cesta. Skutečně PASS:
99 testů/37,190s unit;53,881s celý diagnostický běh včetně statických kontrol
a výběru. Nejde o měření nového ostrého p+n ani o živou přejímku telefonu.
42 regresí selektoru/účtenek PASS před závěrečnou cílenou integrací.

Podpis je dál v soukromých Git metadatech, přesné vstupy a zaznamenané
covered_modules. Úzká účtenka nemůže přeskočit testy jiné čekající změny.
Po24h se opakuje cílená sada, nikdy automaticky celý projekt. Procesová
SHA cache přidává do klíče inode/device/ctime; stejná velikost/mtime změnu
neskryjí. Měření úplného capture obsahu/prostředí15,098s první /2,142s opakované.

Přijatý kompromis: méně okamžitě ověřených kombinací; chyba jiného konzumenta
sdílené funkce se může projevit až v noci nebo při použití. Četnost neznáme.
Bezpečnostní/recovery smluvní testy zůstávají, plná sada není důkaz živých
oprávnění, doručení nebo iPhone. Nenahrazovat tento závěr tvrzením nulového rizika.

Poslední skutečné společné vydání v2+kalendář+Data je95037bfe, oba cíle
potvrzené: Cockpit5/5, Pages7805060201, veřejný JSON522 karet přesně shodný.
7 commitů, full775,3s, navazující34,3/38,4s, vydání od předání1204,9s.
Účtenky95bf90ef2edd436f2ce26616a88621a9 /cba6543a65c27fa456db0a2b817e8f3e
v private all_pending_release_20261115/. Tento historický výsledek není nový živý audit.

V3 je nový místní vývoj bez p+n/restartu. Závěrečné cílené ověření, skutečné
počty/časy, zdrojové otisky a commit jsou pouze v
`data/private/validation_focused_20261115/completion.json`.
Report `../reports/validation_focused_20261115.md`; žádný nový model, přesun
médií, změna soukromých dat, role nebo kalendářový zápis.


## 2026-11-15 22:31 CET — Opětovné převzetí již ověřených testů

Hotovo: Terminál a serverová brána používají stejné skutečné testovací
prostředí. Soukromá kopie se shodným obsahem nezneplatní účtenku jen kvůli
omezenějším právům ostatních uživatelů. Na souborech se žádná práva nemění.
Rozhodnutí: Míla upřednostnil odstranění opakovaných testů před HA-09.
Zůstává HMAC,24h platnost, přesný obsah a pokrytí modulů. Změna nástrojů,
závislostí, vlastníkových práv, spustitelnosti nebo obsahu vyžaduje nový důkaz.
Další krok: Po cílené bráně lokální commit a ověření převzetí v čistém
profilu přes skutečný runner bez opakování testů. Nasazení vyžaduje samostatné p+n.
Navrhované další kroky: Po vydání HA-09 — propojit checkpoint a Terra p+n
s původním zadáním. Míla dnes potvrdil iPhone přejímku opravy HA-05.
Technický důkaz: Poslední ostré p+n znovu provedlo665 testů/234,6s.
Otisk prostředí terminálu se lišil od launchd;2027 souborů mělo při shodném
HEAD jiné group/other bity (644/600 a755/700). Nové regrese před opravou
selhaly;53 cílených testů po opravě PASS. Kanonický PATH, importy,
locale, UTC a hash seed se skutečně předávají podprocesu. Výslovný Node
nebo Xcode zůstává součástí otisku. Účtenka ignoruje group/other bity jen
pro soubor vlastněný stejným efektivním uživatelem; UID, owner/special bity
a veškerá práva cizího vlastníka zůstávají v otisku.
Finální důkaz: data/private/validation_reuse_fix_20261115/completion.json.
Rizika: Staré účtenky jiného formátu se nepřebírají. První ověření nové
politiky musí proběhnout; fyzické/runtime ověření nenahrazuje testovací cache.
Tento vývoj sám nezahrnuje push, restart ani HA-09.


## 2026-11-30 21:55 CET — Příprava přesného jednorázového úklidu SSD

Hotovo: Připravený lokální postup pro tři dokončené vnořené pracovní kopie,
předběžně6,408GiB alokovaných bloků. Umí uchovat pracovní i připravené
podklady před odstraněním. Dosavadní skutečný zisk z iOS runtime/cache
byl14,007GiB a ze tří starých Codex rozšíření3,055GiB.

Rozhodnutí: Míla schválil pokračování v přípravě. Jednorázový výběr nemění
hodinový úklid. Stálý Data s WIP, současný Data pro přejímku, nezačleněný
interiérový adaptér a provozní profily zůstávají chráněné. Nové mazání dosud
nebylo zahájeno; vyžaduje čerstvé potvrzení konkrétního zmrazeného plánu.

Další krok: Po místní bráně a commitu uchovat živé podklady a předložit
přesný plán tří kopií ke globálnímu potvrzení.

Navrhované další kroky: Po potvrzení jednorázově odstranit vybrané kopie,
ověřit zachované reference/archiv a změřit skutečně volné místo. Nové p+n
ani další úklid soukromých dat nejsou součástí tohoto kroku.

Technický důkaz: Syntetické Git fixtures ověřují uchování pracovních/index
verzí, nedotčenou hodinovou politiku, odmítnutí změn/symlinků/vazeb a
nejisté odstranění bez replay. Přesná finální brána, commit a živý plán
mají soukromou autoritu data/private/selected_worktree_cleanup_20261130/completion.json.


## 2026-11-30 22:13 CET — Tři dokončené pracovní kopie odstraněné

Hotovo: Po novém konkrétním globálním potvrzení byly jednorázově odstraněné
kopie rozhraní interiéru z25.11., foto vyhledávacího PoC z29.11. a opravy
režimů z30.11. Skutečně přibylo6.419GiB; bezprostředně po odstranění
bylo volných28.356GiB. Podklady i odlišné pracovní/index verze jsou
uchované a po odstranění znovu ověřené.

Rozhodnutí: Tímto je schválený přesný rozsah uzavřený. Hodinová politika,
služby, větve, chráněný stálý/současný Data, nezačleněný adaptér a profily
zůstaly zachované. Souhlas se nepřenáší na další mazání.

Další krok: Před dalším úklidem vybrat a analyzovat nový konkrétní rozsah.

Navrhované další kroky: Další kandidáti z původního SSD plánu zůstávají
pouze návrhem. Nové p+n ani změny služeb nejsou tímto krokem schválené.

Technický důkaz: completed účtenka původního requestu, všechny Git reference
před/po shodné, pět chráněných kořenů včetně WIP beze změny. Archiv plně
ověřen; Cockpit HTTP200, registrované FR/IT statusy active/running s platnou
owned routou a health200. Prostý localhost Host byl správně odmítnut403
před i po; nešlo o výpadek služby. Implementace e1c25ac5/brána853 PASS.
Přesné bajty, lokální záznamová brána/commit a důkazy mají autoritu
 data/private/selected_worktree_cleanup_20261130/completion.json.


## 2026-12-01 06:35 CET — Sjednocení pracovních kopií a uchování starého WIP

Hotovo: Čisté profily jsou zarovnané včetně projektových základů. Ověřený
archiv zachoval253 pracovních položek Data,15 pracovních a15 index verzí
supervisoru; jedinečný interiérový commit má ověřený bundle a svou větev.

Rozhodnutí: Míla zadal čisté a sjednocené prostředí. Nedokončené funkce
pozastavených projektů se neslučují. Nahrazení archivovaného WIP vyžaduje
nový konkrétní globální souhlas; živý Data nesmí právě pracovat.

Další krok: Dokončit přípravu přesného plánu a vyžádat globální potvrzení.

Navrhované další kroky: Po povoleném sjednocení ověřit všechny kopie;
GitHub srovnat pouze výslovně schváleným pushem, bez samovolného nasazení.

Technický důkaz: Obsahový audit:229 Data položek shodných s aktuálním main,
247 v jeho historii; šest jedinečných dokumentů plně zachovaných v private.
Všech15 supervisor obsahů je v historii main. Profily čisté/aligned a jejich
base_head potvrzený. Podrobný rozsah reports/repo_alignment_20261201.md;
finální brána, main, manifesty, schválený plán a skutečný výsledek mají
soukromou autoritu data/private/repo_alignment_20261201/completion.json.


## 2026-12-01 09:47 CET — Dokončené místní srovnání všech pracovních kopií

Hotovo: Čtyři starší pracovní kopie sjednocené na aktuální main. Všech sedm
existujících pracovních kopií včetně hlavního checkoutu a obou profilů bylo
po operaci čistých na02be81f8. Původní WIP a indexy jsou uchované a znovu
ověřené; Data i supervisor zůstaly ve svých cestách se soukromými daty.

Rozhodnutí: Míla potvrdil přesnou globální brzdu a zvlášť nečinnost Data.
Použitý jediný zmrazený plán v2. Tři archivované nezačleněné větve a jejich
bundly zachované, nehotové funkce se neslučovaly. Push/nasazení nebyly zadány.

Další krok: Při výslovném pokynu odeslat dokončený dokumentační balíček
na GitHub; místní srovnání je hotové.

Navrhované další kroky: Při návratu k rozpracované animaci MMTX využít
archivované dokumenty z18.11.; tímto srovnáním se projekt ani placená práce
neobnovují. Další mazání není součástí tohoto dokončení.

Technický důkaz: completed repo-alignment-20261201-v2, čtyři dokončené kroky,
226 přesně archivovaných nesledovaných souborů odstraněných jen v Data.
Žádný reset --hard/force/stash ani mazání větví/pracovních kopií.
Všechny ostatní reference nezměněné, archivy po operaci ověřené. Původní
108 PASS, aktuální záznamy67 PASS a7 Git fixture zkoušek. Závěrečný commit,
kontrola jeho dokumentů a konečné zarovnání jsou v soukromé autoritě
 data/private/repo_alignment_20261201/completion.json.

## 2026-12-29 15:39 CET — Úklid nepoužívaného kódu SDK, první skupina

**Hotovo**
Z 24 zdrojových souborů zmizelo 20 nepoužívaných importovaných jmen,
osm konstant, jeden výpočet a pět proměnných JavaScriptu. Všechny soubory,
prvky rozhraní i data zůstaly zachované.

**Rozhodnutí**
Míla schválil 34 položek z části A auditu. Šest položek projektu Camino
zůstává odložených. Statistika rozlišuje celé odstraněné řádky od úprav
sdílených importů a nezapočítává dokumentaci.

**Další krok**
Před případným rozšířením úklidu prověřit vnější použití dalších kandidátů.

**Navrhované další kroky**
U staršího režimu pošty nejprve ověřit, zda se stále spouští ručně.

**Technický důkaz**
Proti `66ff88ec` ubylo 34 původních řádků a dva kratší importy přibyly.
Čistý úbytek je 32 řádků. Rozpis po projektech je ve Stažených v souboru
`Samantha_SDK_statistika_uklidu_20261229.txt`.
