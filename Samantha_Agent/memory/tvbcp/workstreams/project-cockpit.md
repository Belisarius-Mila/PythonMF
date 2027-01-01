<!-- SAMANTHA_CURRENT_STATUS_START -->

## 2027-01-01 19:25 CET — Rodinná historie na interním SSD

Nová verze načítá první dokument z místní složky mimo iCloud. Místní ověření prošlo.
Stav nasazení ověř podle účtenky za tuto změnu.

## 2027-01-01 10:32 CET — Stav Rodinné historie

Vydáno v 5b13dcd8. Rozcestník i soubor ověřeny v běžící službě. Fyzický iPhone zbývá.
Podrobnosti v závěrečném záznamu tohoto dokumentu.


## 2026-12-31 21:35 CET — Rodinná historie

Vedle Zdraví je místní rozcestník se čtyřmi rody a ilustrací žní.
Jedna větev otevírá samostatný rodokmen, tři zatím čekají na podklady.
Přístup odpovídá běžnému Cockpitu. Před nasazením počítat s tím, že
rodokmen uvidí i další uživatelé s přístupem do tohoto Cockpitu.

Místní HTTP testy a Edge ověřily výběr, otevření a návrat. Nasazení, přístup
služby k Dokumentům a skutečný telefon čekají na samostatné ověření.


## 30. 12. 2026 — Zkouška Knihovníka v Receptech

Lokálně ověřeno na cvičné knihovně a v prohlížeči na 390 a 1366 px.
Po vydání otevřít Knihovníka na iPhonu a v režimu Doma se zeptat na chybějící
recept. Očekává se domácí výsledek, veřejný zdroj a návrh bez ručního přepnutí.
Před uložením zkontrolovat množství a postup. Teprve tlačítko Uložit do receptů
přidá položku. Otevřít v Receptech má ukázat stejný text a odkaz. Shodné
opakování nemá vytvořit kopii. S dovětkem „bez internetu“ zůstává web vypnutý.
Rozhodnutí o dohledání závisí na modelu. Fyzická přejímka dosud neproběhla.

## 29. 12. 2026 — Knihovník K1 až K4

Lokální panel nabízí Doma, Na internetu a Obojí. Po odpovědi se ukážou
první tři karty každé skupiny. Ověřit po samostatném vydání na telefonu
dotaz na detektivky, další otázku na druhou knihu, otevření celé anotace
a návrat z detailu. Nad cvičnými daty prošel výběr modelem i návaznost.
Edge na šířce 390 px zobrazil odpověď před první kartou bez vodorovného
posunu. Dvě zkušební ISBN poskytla dvě anotace a jednu místní miniaturu.
Původní katalog zůstává beze změny. Doplňky od AI vyžadují rozlišení
od ověřeného zdroje, u dostupnosti obálky rozhoduje skutečný obrázek.

## Zdraví — domácí zásoba a registrace pastilek či spreje

Přejímka ověří dotaz na pálení v krku, výpis pouze relevantní domácí
kategorie a samostatné posouzení léčivého přípravku. Kontrola lékové
formy musí rozlišit nosní a oromukózní sprej.

## Knihovna a Zdraví — doplnění přejímky

Po vydání ověřit skutečnou obálku knihy s ISBN a krátký navazující
dotaz na lék. Výstup má uvést přípravek z domácí evidence a jeho
stav ověření, případně konkrétní důvod chybějícího výsledku.

## Knihovna — výsledky a životnost hledání

Oprava drží nové výsledky nahoře a knižní anotaci přímo v kartě.
Po restartu se resetuje rozhovor Knihovníka. Ověřit v panelu po vydání
včetně detektivky bez článků a otevření domácího záznamu s umístěním.

## Zdraví 2026-12-27 — profily a inventář

Zdravotní profil je trvalý pro vybranou osobu. Přejímka po vydání ověří
načtení věku, jednorázové přiřazení při více shodách, oddělené uložení
léků a alergií a ověření domácích i volně prodejných přípravků v SÚKL.

## Knihovna 2026-12-27 — žánrové hledání a čtečka

Místní oprava omezuje detektivky na knižní shody a dává fokus otevřené
čtečce. Přejímka po vydání ověří dotaz na detektivku a otevření domácí
anotace přímo z výsledků.

## Zdraví 2026-12-27 — poradce

Připraven místní chat ve Zdraví nad vybraným profilem a lékárnou. Před
zpracováním vyžaduje potvrzení vybraných úryvků. Výsledek orientačně
posoudí naléhavost a kroky pro další péči. Konkrétní léčiva procházejí
živou kontrolou registrace, způsobu výdeje a dostupnosti letáku. Při
přejímce použít cvičné podklady a ověřit oba profily. Podrobnosti jsou
v `projects/samantha_health.md`. Provozní vydání a záloha archivu otevřené.

Fotografie byly30.11. na výslovný pokyn Míly vyčleněné do samostatného
projektu project-photo-library (Knihovna fotografií). Jejich aktuální stav je
v memory/projects/photo_library.md a vlastním handoffu/TVBCP. Historie níže
zůstává zachovaná; nové fotografické kroky už zapisovat k novému projektu.


### E-mail 2026-11-29 22:38 CET: potvrzená obnova pošty a vyčištění
Filtr odesílatele nasazený;145 původních pravidel zachovaných,183 vyřazených payloadů vyčištěno/6 zdrojů ponecháno. Hodinová0109311e,377 souborů exact, první kontrola completed/8 bez chyby. Konečné důkazy a dokumentační p+n v private email_visibility_sender_scope_20261129/completion.json; fyzický telefon čeká.


## Terra — úplná vizuální prohlídka období, lokální implementace

Míla výslovně zadal Terru bez obsahového předvýběru Apple: prohlédnout všechny
fotografie ve zvoleném období a až potom vrátit nejlepších nejvýše50 náhledů.
Lokální implementace má neměnný katalog PhotoKit bez limitu2000, dávky do8
obrázků, potvrzení konkrétního rozsahu a orientační spotřeby, průběh, zastavení
a obnovení. Dokončené dávky se neúčtují podruhé; nejisté placené volání se
pouze dohledává podle původního vlákna/tahu. Nedostupný snímek znamená partial.
Pracovní kopie a ostatní ovládání se zachovávají, nový výsledek má max50 karet.

Živá syntetická obrazová zkouška Terra medium přijata: červený kruh match,
modrý kruh a červený čtverec no.0 soukromých fotografií odesláno. Naměřený
tokenový odhad0,51935 kreditů za3 syntetické snímky1600×1100; nejde o záruku
ceny soukromých snímků. První odmítnutá zkouška měla chybně nakreslenou elipsu,
Terra ji správně označila jako uncertain. První účtenka zachovaná, opravený
vstup byl samostatná známá dokončená zkouška.

Důkaz/finální brána/commit: private photos_terra_implementation_20261129/
completion.json. Přijímací důkaz role: private photos_terra_probe_20261129/proof.json.
Míla schválil p+n 29.11.2026. Kompatibilní parser už byl bezpečně přednačten
se starým JSON; potom se začlenil ověřený kód a nová role. Přijatý privátní
důkaz byl předán do kanonického runtime. Skutečný konečný push/nasazení a
živý stav určuje private photos_terra_release_20261129/completion.json.
Původní produkční základ byl319f7822; tento souhrn sám neprokazuje vydání.
Před nasazením připravit kompatibilní parser nové role a předat přijatý privátní
důkaz do kanonického runtime; starý parser odmítá novou roli v JSON.
Nový Swift helper sestavit teprve při autorizovaném nasazení; podpis může znovu
vyžádat souhlas macOS. Fyzická přejímka známého bílého ptáka v knihovně je otevřená.


## Fotografie — společný přístup s Cockpitem, 29.11.2026

Období se volí pouze měsícem a čtyřmístným rokem, nové otevření: leden2000
až aktuální měsíc, oba krajní měsíce celé včetně.
Na výslovný pokyn Míly odstraněno samostatné párování, kódy, cookie a owner
kontroly. Kdo má přístup do Cockpitu, má přístup k Fotografiím. Zůstávají
serverové Host/Origin hranice, konkrétní potvrzení mazání a systémová macOS
oprávnění. Vstup Fotografie je skutečné tlačítko. Poslední hledání se obnoví
po novém otevření stránky bez opakování dotazu, nula shod má jasné vysvětlení.
Fotky se pro textový dotaz připraví na pozadí; Swift/podpis se nemění.
Důkaz, programová brána a skutečné vydání: private photos_access_20261129/
completion.json. Další krok: dokončit ověření a schválené p+n, potom fyzická
přejímka Mac/Mint. Bez skutečného mazání/odesílání.


## Fotografie — oprava přepnutí do aplikace Fotky, 29.11.2026

Poslední uživatelský textový dotaz s datumem skutečně dokončil20 kopií.
Cockpit zakryl explicitní activate v nativním handleru. Oprava jej odstraňuje
a pomocníka spouští open -g bez změny knihovny či opakování původních jobů.
Důkaz: regresní kontrola handleru a argumentů durable launch, programová
brána a živá kontrola podle přesné soukromé účtenky
`data/private/photos_focus_20261129/completion.json`. Stav vydání určuje
až tato účtenka. Riziko: nový podpis může vyžádat systémový souhlas;
fyzické ověření Cockpitu při hledání na Macu/Mintu ještě potvrzuje Míla.
Další krok: dokončit ověření a opravu vydat v již schváleném p+n, poté
uživatelsky přejmout hledání s Cockpitem v popředí.


## Hledání fotek P0 — čtení, iCloud, kopie i nativní dotazy prokázané

Měsíční filtr20, moře17 a ptáci14 fotografií; přesné mapování PhotoKit ID.
19 pracovních kopií s náhledy, včetně13 iCloud načtení,60 kandidátních identit.
Nativní search uspěl po skutečném otevření okna Fotek. Před produkcí ověřit
připravenost Fotek, zamčený Mac a lidskou relevanci.14 nativních/48 cílených
a802 programových PASS, kód b6cc85ea. technical/photo_search_pilot.md.
Bez AI, push/deploy; jedna původní rezervace zůstává neúplná, limit20 zachovat.



## Aktuální kalendářová změna — 27. 11. 2026

Uchování nevyřízených událostí po termínu až do Splněno je nasazené
v dca28fe8. Přehled je označuje „Po termínu“, historie přežije obnovení
a restart. Provozní kontrola 5/5 a živé API prošly. Následuje uživatelská přejímka. Podrobnosti jsou v
`memory/technical/calendar_pending_events.md` a závěrečném záznamu tohoto souboru.


## 2026-11-26 06:02 CET — Vazba čtečky na Správu dokumentů

Čtečka má kanonický stav v proudu project-document-vault, v jeho handoffu
a TVBCP pod memory/handoffs/workstreams a memory/tvbcp/workstreams.
Cockpit poskytuje její uživatelské rozhraní. Stav nasazení a další fyzická
přejímka jsou vedené v dokumentovém proudu. Záznam z 25. listopadu zachycuje
původní umístění vývoje.



## 2026-11-25 — Vícestránkové skeny v Cockpitu

Míla zadal čtení dokumentů fotoaparátem iPhonu, více stran, kontrolu a uložení
až po potvrzení. Následné OCR, zařazení a konečný import obstarává ScanDocu.

Implementované ovládání v Dokumentech umožní postupně přidat fotografie,
změnit pořadí nebo odebrat stranu, zkontrolovat náhled a název a potvrdit
jediné soukromé PDF. Přijme také hotové PDF z vestavěného skeneru iPhonu.
Safari fotografie zmenší na delší stranu 1800 pixelů. Automatické ořezání hran
zajistí systémový skener při přípravě vstupního PDF. Jeden dokument může mít
nejvýše30stran a24MB. Potvrzené dokumenty jsou ve scans uvnitř soukromého
dokumentového úložiště, dostupné v Cockpitu i pro otevření konkrétního skenu
ve ScanDocu pod stejným původem.

Důkaz tvoří testy skutečných HTTP požadavků, potvrzení, cizího Origin,
opakovaného a souběžného přenosu, obnovy po zápisu PDF před manifestem,
orientace EXIF a deterministického sestavení více stran. JS scénáře prověřují
náhled bez přenosu, pořadí, potvrzení a opakování se stejným ID. Syntetický
ScanDocu přijme přesně zvolený sken a jeho název. Výsledek brány má soukromá
účtenka document_scan_20261125. Příjem neprovádí placenou analýzu.

Vazba vývoje je project-cockpit s existujícím handoffem a TVBCP, dokumentový
model má popis v projects/document_management_private_vault.md. Nový TVBCP
pro dokumentový proud nebyl zakládán. Dosud je otevřená fyzická přejímka
fotoaparátu a systémového skeneru na Mílově iPhonu. Nasazení podléhá
samostatnému p+n.
## 2026-11-18 12:43 CET — Potvrzené ukládání z rozhovoru

Hotovo — Samantha připraví uložení článku, receptu nebo místa z jednoznačného
odkazu či textu předchozí odpovědi. Konkrétní odkaz lze vybrat i tlačítkem.
Obě zařízení vidí společný návrh, zdroj, kategorii, text a případný stav
místa. Vybraný text s URL se zachová přesně; samotná URL po potvrzení stáhne
stránku a uloží dostupný text i originál zdroje. Zápis vyžaduje tlačítko.

Rozhodnutí — Nejasný výběr žádá určení zdroje. Duplicita se kontroluje podle
shodné normalizované URL nebo shodného normalizovaného textu, nikoli významu.
Funkční parametry URL zůstávají, běžné sledovací parametry se ignorují.
Dokončený výsledek i stav nejistého pokusu jsou viditelné v rozhovoru.

Další krok — Po samostatně schváleném p+n fyzicky přejmout na iPhonu a Mintu
výběr, náhled, potvrzení, duplicitu a otevření uložené položky v Knihovně.

Navrhované další kroky — Vyhrazená webová záložka na Mintu podle bodu7.
Kalendář zůstává samostatným bodem6.

Technický důkaz — Cílené testy zahrnují dvě zařízení, souběh a konfliktní
návrh, přesný úryvek s URL, různé parametry, duplicitu po kanonické URL,
pád po zápisu a ověření původního ID bez nového zápisu. Před fyzickou
přejímkou prošla také syntetická HTTP/JS integrace. Reálný veřejný zdroj
example.com byl uložen do odděleného testovacího archivu, druhý pokus našel
stejnou položku a samostatný úryvek zachoval text, URL a stav místa.
Důkaz v soukromém dočasném adresáři samantha-save-final-4_zhtoy8.
Programová brána je doložena podepsanou soukromou účtenkou.

Rizika — Nejasný výběr zůstává k ručnímu určení. Po přerušení před zápisem
registru může být výsledek neověřený a původní zdroj se automaticky neopakuje.
Fyzické ověření na iPhonu/Mintu a nové nasazení dosud neproběhly.

## 2026-11-18 11:35 CET — Stav návštěvy míst ve společném rozhovoru

Hotovo — Otevřené místo ve společném rozhovoru umožňuje uložit stav Neurčeno,
Navštíveno, Chceme navštívit nebo Tip. Starší záznamy se čtou jako Neurčeno.
Doporučení míst s explicitním dotazem vynechá označené navštívené položky.
Všichni spárovaní účastníci vidí společný stav.

Rozhodnutí — Změna stavu vyžaduje výslovné tlačítko a kontrolu původní hodnoty.
Při nesouladu se stav nepřepíše. Nové položky se z tohoto kroku zatím neukládají.

Další krok — Dokončit návrh a potvrzené ukládání článku, receptu či místa
z rozhovoru včetně kontroly duplicit a uchování zdrojového URL a obsahu.

Navrhované další kroky — Přejmout funkci na iPhonu a Mintu po samostatném p+n,
poté navázat ovládáním webové záložky.

Technický důkaz — 66 cílených kontrol a programová brána737 PASS. Testy
zahrnují staré záznamy, nepřípustnou kategorii, změnu druhým zařízením a
vynechání navštíveného místa. Vizuální fyzická přejímka nebyla provedena.
Stav návštěvy má jedinou autoritu v atomicky zapisovaném registru. Běžná
editace místa jej zachovává.

## 2026-11-18 09:52 CET — Internetové hledání ve společném rozhovoru

Hotovo — Samantha má místně připojené živé webové hledání ve stejném
modelovém tahu. Nalezené zdroje zobrazuje jako klikatelné názvy s celou
adresou. Telefon a monitor dostávají stejnou odpověď i odkazy.

Rozhodnutí — Míla schválil čtecí hledání jako první krok ovládání internetu.
Použije se stávající model a App Server. Instrukce zakazují vkládat soukromé
knihovní podklady a historii do webových dotazů. Toto omezení je instrukční.
Knihovní hledání nadále používá stávající místní čtečku.

Další krok — Samostatně schválené p+n do Cockpitu a fyzická přejímka
jednoho internetového dotazu na iPhonu a Mintu.

Navrhované další kroky — Vyhrazená záložka Firefoxu na Mintu podle kroku7
uloženého plánu, následně potvrzené ukládání vybrané stránky.

Technický důkaz — 33 cílených kontrol a programová doménová brána458 PASS.
Jediný oddělený živý test vrátil oficiální web Českého rozhlasu Vltava.
App Server doložil item/started i item/completed typu webSearch a potvrzené
dokončení původního tahu. Odkazy používají textové uzly a existující HTTP(S)
validátor bez přihlašovacích údajů. Nová regrese pokrývá HTML injekci,
adresu s query/fragmentem a závorkami i odmítnutí URL s heslem.
Zdrojové p+n čtecí Knihovny z de12f383 je už dokončené podle předchozího
předání a Mílova potvrzení. Nové webové hledání je místní, fyzická přejímka
čeká. Živý test je v dočasné soukromé složce samantha-web-smoke-t87in85r.

## 2026-11-18 12:43 CET — Potvrzené ukládání z rozhovoru

Hotovo — Samantha připraví uložení článku, receptu nebo místa z jednoznačného
odkazu či textu předchozí odpovědi. Konkrétní odkaz lze vybrat i tlačítkem.
Obě zařízení vidí společný návrh, zdroj, kategorii, text a případný stav
místa. Vybraný text s URL se zachová přesně; samotná URL po potvrzení stáhne
stránku a uloží dostupný text i originál zdroje. Zápis vyžaduje tlačítko.

Rozhodnutí — Nejasný výběr žádá určení zdroje. Duplicita se kontroluje podle
shodné normalizované URL nebo shodného normalizovaného textu, nikoli významu.
Funkční parametry URL zůstávají, běžné sledovací parametry se ignorují.
Dokončený výsledek i stav nejistého pokusu jsou viditelné v rozhovoru.

Další krok — Po samostatně schváleném p+n fyzicky přejmout na iPhonu a Mintu
výběr, náhled, potvrzení, duplicitu a otevření uložené položky v Knihovně.

Navrhované další kroky — Vyhrazená webová záložka na Mintu podle bodu7.
Kalendář zůstává samostatným bodem6.

Technický důkaz — Cílené testy zahrnují dvě zařízení, souběh a konfliktní
návrh, přesný úryvek s URL, různé parametry, duplicitu po kanonické URL,
pád po zápisu a ověření původního ID bez nového zápisu. Před fyzickou
přejímkou prošla také syntetická HTTP/JS integrace. Reálný veřejný zdroj
example.com byl uložen do odděleného testovacího archivu, druhý pokus našel
stejnou položku a samostatný úryvek zachoval text, URL a stav místa.
Důkaz v soukromém dočasném adresáři samantha-save-final-4_zhtoy8.
Programová brána je doložena podepsanou soukromou účtenkou.

Rizika — Nejasný výběr zůstává k ručnímu určení. Po přerušení před zápisem
registru může být výsledek neověřený a původní zdroj se automaticky neopakuje.
Fyzické ověření na iPhonu/Mintu a nové nasazení dosud neproběhly.

## 2026-11-18 11:35 CET — Stav návštěvy míst ve společném rozhovoru

Hotovo — Otevřené místo umožňuje uložit stav Neurčeno, Navštíveno,
Chceme navštívit nebo Tip. Starší záznamy se čtou jako Neurčeno.
Doporučení míst v Knihovně vynechá označená navštívená místa.

Rozhodnutí — Změna stavu vyžaduje tlačítko a kontrolu původní hodnoty.
Stav má jedinou autoritu v atomickém registru, který běžná editace zachová.

Další krok — Dokončit návrh a potvrzené ukládání článku, receptu či místa
z rozhovoru včetně kontroly duplicit a uchování zdrojového URL a obsahu.

Navrhované další kroky — Fyzická přejímka iPhone/Mint po samostatném p+n,
poté ovládání webové záložky.

Technický důkaz — 66 cílených testů a doménová brána737 PASS. Starší
záznamy, editace, odmítnutí zastaralé změny a doporučení jsou pokryté.
Fyzická přejímka a ukládání nových položek z rozhovoru zůstávají otevřené.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## 2026-11-17 — Schválené veřejné vydání Francouzština Jana

Hotovo: Míla po výslovné volbě veřejné Pages vs. soukromý Cockpit odpověděl
„Zveřejnit.“ Schválení se vztahuje na konkrétní finální v003:464 karet,
1830 MP3,18 témat,898 obrazových vazeb a všechny4 zvukové kanály u všech karet.
Tím je pro tento obsah překonaná původní hranice kontraktu v1.1 pro veřejný
klientský payload; neveřejné pracovní podklady zůstávají dál mimo docs/Git.
Do docs jsou přenesené pouze5 klientských JSON a2520 médií z payloadu,
celkem2525 souborů/64968870B. Každý soubor má shodnou velikost a SHA-256
s uzavřeným zdrojem. Bez osobních výběrů, PIN, L/HT, klíčů nebo lokálních cest.
Katalog, výrobní plány, souhlasy, účtenky a původní CSV se nezveřejňují.
Neměnný zdrojový soukromý balíček v003 se nepřepisuje; jeho původní
publicPromotionApproved=false zůstává historickou vlastností předání.
Samostatný souhlas s propagací a její přesný manifest jsou v soukromé účtence.
Francouzština Jana je první mezi webovými aplikacemi Cockpitu; Lékárna
(web) a Lékárna−správa jsou poslední. Desktopový FR launcher a ostatní pořadí
zachované. Stejný název používá hlavička aplikace i titulky jednotlivých karet.
Důkaz: předchozí společná brána871 cílených PASS, skutečný obsah1830MP3
plně dekódovaný,1856 audioodkazů/898 vazeb a464 čtyřmožnostních otázek
ověřeno.49 cílených Python PASS a Safari soukromý náhled nového názvu,
galerie464 karet, slova/věty a spuštění FR/CZ bez viditelné chyby.
Další krok: Dokončit programovou bránu přesných veřejných vstupů, commit,
registrované p+n nejprve FR Pages a pak Cockpitu. Finální stav/head a oba joby
určuje private vocabulary_fr_jana_release_20261117/completion.json; neměnit
main během vydání a nejistý požadavek automaticky neopakovat.
Rizika a přejímky: lidský poslech a fyzický iPhone zůstávají samostatné.
Žádná nová TTS výroba, její opakování ani změna Datova checkoutu.



## 2026-11-17 — Průběžný diktát a stálý vstup iPhone–Mint

Hotovo: Diktát se průběžně ukládá nejvýše jedním požadavkem;150ms časovač
se každou klávesou neodkládá. Pomalá síť slučuje mezilehlé změny, nevyrábí
frontu starých snapshotů. Aktivní stránky kontrolují stav po400ms; skryté po5s,
offline po2s. Jedno čtení současně, okamžitý návrat po pageshow/online/viditelnosti.
Klepnutí do otázky synchronně otevře editaci/fokus před čekáním na HTTP.
Po odeslání zůstává původní zařízení vlastníkem psaní, i když otázku odešle
monitor. Fokus zůstane při kliknutí na Odeslat. Aktivní pole bezpečně obnovuje
120s oprávnění po30s, vždy bez automatického převzetí cizího zařízení.
Rozhodnutí: Míla potvrdil první skutečné spojení, ale rychlost a opakované
mačkání přebírání/obnovy hodnotil jako nepoužitelné; schválil tento malý balíček.
Původní CAS/revize, zachování konfliktního textu, párování a jediná identita
odeslání zůstávají. Nový text během nejistého sendu se drží místně; pouze
čtecí ověření nezahájí další otázku. Model, sandbox ani hlasová služba se nemění.
Důkaz:23 cílených Python kontrol včetně skutečných dvou HTTP/JS klientů;
9 nových deterministických JS scénářů (souvislý diktát, pomalá síť, pozdní GET,
fokus, obnova vlastního oprávnění, žádné převzetí cizího, nejistý send a bfcache).
První text druhý klient lokálně zobrazil za410ms během pokračujícího diktátu.
Nativní Safari se dvěma oddělenými origins ověřilo klepnutí do pole, zachovaný
fokus/editaci po jednom syntetickém sendu, druhou otázku bez přebírání a ruční
opravu z monitoru bez přebíracího tlačítka. Původní okno zachované, vlastní
okno/server ukončené;0 skutečných modelových volání, žádná skutečná konverzace.
Rizika:410ms je lokální fixture, nikoli naměřená rychlost fyzického iPhonu
přes Tailscale. Fyzický mikrofon/klávesnice a latence iPhone/Mint čekají
na přejímku až po samostatném p+n. Odpověď modelu se zatím zobrazí celá.
Další krok: Programová doménová brána a lokální commit; pak samostatné p+n
včetně dřívějšího Henriho f75c17f9. Toto zadání neprovádí nasazení/restart.
Finální důkaz/head: private shared_chat_responsive_20261117/completion.json;
real_http_frontend.log, safari_verification.json, targeted_tests.log a final_gate.log.


## 2026-11-17 — Společná integrace FR a opravy přenosu Samanthy

Hotovo: Oprava Window časovačů a viditelného stavu sdíleného draftu185d225b
je připravená ve společném balíčku s FR klientem a Datovým a119e84f.
Rozhodnutí: Míla výslovně zadal p+n všech čekajících commitů po Datově checkpointu.
Další krok: Registrované p+n a přesná kontrola živého /samantha/ proti zdroji;
finální účtenky/head a stav v private fr_mint_release_20261117/completion.json.
Rizika: Fyzické iPhone/Mint přepárování a přenos textu musí potvrdit Míla.
Předchozí dva Safari klienti ověřili syntetický rozhovor bez placeného modelu;
skutečný rozhovor se tímto vydáním neodesílá ani neopakuje.



## 2026-11-17 09:00 CET — Místní oprava ukládání editace kalendáře z přehledu

Hotovo: Otisk původní události nově nezávisí na pořadí stejných upozornění.
Odmítnutí zastaralé či blokované úpravy zůstane viditelné přímo v editoru,
i když hlavní přehled mezitím vymění původní řádek. Takový požadavek je konečný;
Uložit zůstává nedostupné, Zavřít uvolní editor. Nejisté doručení má původní
recovery a nikdy neopakuje zápis.
Rozhodnutí: Míla nahlásil nefunkční uložení na úvodní stránce při funkčním
samostatném kalendáři. Oba používají tentýž editor/helper. Opravuje se nestabilní
otisk a viditelnost odmítnutí, nikoli ochrana skutečně změněné události.
Další krok: Samostatně schválené p+n, pak povolit sestavení opraveného helperu
v kalendářovém UI na Macu a fyzicky přejmout jednu Mílou vybranou úpravu.
Navrhované další kroky: Potom pokračovat přejímkou Samanthy iPhone/Mint.
Technický důkaz: Dva nové regresní testy FAIL→PASS;38 cílených PASS.
Pět skutečných pouze čtecích inspect stejné události vrátilo dva otisky, žádný
calendar write. Swift reprodukuje obrácení pole mezi preview a apply; skutečná
změna alarmu stále odmítnutá před save. Headless Edge ověřil obě obrazovky a
viditelné odmítnutí po odpojení původního řádku, včetně390px snímku. Oddělený
SDK build/podpis/7 self-test PASS v /private/tmp, bez grantu a přístupu ke
kalendáři. Produkční helper/bundle a původní žurnály nebyly přestavované.
Konečná programová brána/commit: data/private/calendar_home_edit_20261117/completion.json.
Podrobnosti technical/calendar_edit_identity.md. Bez nového push/nasazení či
skutečné testovací editace. Samostatný TVBCP nevzniká.

Předchozí balíček společné Samanthy e6d68786 je již vydaný: původní job
0f148dc4a25a18a2477d22423da44ae4 completed, push/deploy confirmed, smoke5/5,
1530 testů převzatých bez opakování. Live HTML obou stránek přesné. Důkaz
private shared_chat_20261116/completion.json; toto p+n neopakovat.
Starší bloky níže jsou historické podklady, nikoli dnešní provozní audit.

## 2026-11-16 21:32 CET — Samantha, společný provozní rozhovor iPhone / Cockpit / Mint

Místně dokončený první balíček: samostatný trvalý rozhovor, jednorázový
párovací kód, společný rozepsaný text a výslovné převzetí psaní. Telefon využívá
nativní diktování klávesnice; monitor může otázku upravit a odeslat. Obě zařízení
vidí stejnou historii a odpověď. Vstup je tlačítko Samantha v Cockpitu a /samantha/.
Plán uložený a zpětně ověřený v Downloads jako
Samantha_iPhone_Cockpit_Mint_plan_vyvoje_2026-11-16.txt.

335 cílených testů PASS včetně skutečného HTTP toku dvou JS klientů, konfliktu
pozdního přepisu, souběžného odeslání, výpadku a ztracené HTTP odpovědi. Živý
App Server přijal samostatný rozhovor se stávajícím modelem, bez modelového tahu
nebo změny vývojových profilů. Konečnou programovou bránu, commit a stav profilů
určuje data/private/shared_chat_20261116/completion.json; bez PASS nelze uzavřít.

Další krok: samostatně schválené p+n balíčku do Cockpitu a fyzická přejímka
telefon → diktování → ruční oprava na Mintu → jedno odeslání → společná odpověď.
Dále knihovní hledání a karty, uložení po dohodě, kalendář a řízený prohlížeč.
Tyto nástroje zatím nejsou připojené. Fyzická přejímka ani skutečná modelová
odpověď nebyly tímto vývojem provedené; Safari náhled se nepodařilo ověřit.
Nejasný tah po restartu zůstane neověřený a nesmí se automaticky odeslat znovu.
Technická paměť: technical/shared_chat.md. Nový TVBCP se nezakládá.

Před vývojem splněné Datovo p+n: původní7278e110 zachovaný v integračním
1327df57;1096 karet veřejně vydaných,20 souborů bajtově ověřených, Data worktree
nedotčený. Důkaz: data/private/vocabulary_it_leda_release_20261116/completion.json.
Starší bloky níže jsou historické podklady a neurčují dnešní živý stav.

## 2026-11-15 — Ověření celodenního zápisu z pošty

Místní oprava rozpozná půlnoc i nativní23:59:59; přesný native end/identita
zůstávají zachované, přehled používá správné výlučné end_day. Původní zdroj/helper
se nemění; nová generace je připravená odděleně.238 integračních a21 nativních
scénářů PASS; skutečný plný důkaz určuje private completion.json z handoffu.
Další krok: potvrzené p+n, nový produkční helper/grant a původní read-only recover.
Do kalendáře nic nezapsáno; původní unknown se bez ověření neuzavírá.

## Aktuální místní krok — 2026-11-14, Cockpit HTTPS/Safari

Ve vlastní větvi data/cockpit-web-navigation-20261114 připravený nativní
start webových aplikací, ruční GET návrat a jednotný vzdálený HTTPS vstup.
41 cílených PASS; finální plná brána3890 PASS/31 SKIP,13/13 zdrojů shodných.
P+n až po dokončení Willovy práce.
Produkce a síťová konfigurace se tímto vývojem nemění. Původní ikonu a data
zachovat; Safari záložka a fyzická přejímka iPhonu až po nasazení. Původní
výběr A neobnovený. Podrobnosti a důkazy v posledním záznamu a v reportu
reports/cockpit_web_apps_navigation_20261114.md. Níže jsou starší podklady.

## Obnova po /new — 2026-11-12 17:56 CET

E-mailové etapy1–4 vydané v614abe8b; Terra job4365c4ba67f01d3cf4eb3dde9ae1eaec
completed,3730 testů, smoke5/5. Hodinová73edf4c8 a monitor aktivované/ověřené.
Předání: handoffs/continuous_personal_agent_2026_11_04.md. Aktuální čtecí snímek:
dvě aktivní záležitosti (waiting, source_binding_unverified), jedna vazba potřebuje
přesné ověření v potvrzeném kontextu. Další živá přejímka A+C podle TXT v Downloads:
Samantha_hlidani_emailu_testovaci_scenar_2026-11-12.txt. Neopakovat vydání/aktivaci.
Autosave čerstvý, jeden watcher, bez poslední chyby; SSD28,7 GiB vyžaduje budoucí
samostatný bezpečný úklid. Soukromá data a Datův HA-06 zachované.


## Aktivováno a skutečně ověřeno — 2026-11-12 16:37 CET

Vlastní hodinová služba registrovaně upgradovaná7f47a41f→73edf4c8,
installed/owned/loaded/enabled. Všech322 instalovaných souborů přesně podle
manifestu, readiness přímo z instalované kopie bez blokátorů; obě verze1.
Starý runtime i servisní záloha zachované. Vědomé configure_followups enabled=true
provedené po přesné kontrole instalace; živé API configured=true,
worker_recent=true, automatic_monitoring=true.

Nový přirozený launchd heartbeat16:37:20 CET:already_completed,0 proposals,
followups.checked=1. Dokončený slot16:00 se neopakoval. Přesné otisky všech162
původních položek, ručních polí, zdrojových kurzorů, nastavení i rolí zachované.
Jediný aktivní původní zdroj ověřený přes exact UID/epoch/digest bez historického
scanu/modelu. Aktivace ještě nedokládá nový úplný zdrojový scan: záležitost
správně source_unverified, první další řádný slot17:00 CET. Netvrdit 'bez odpovědi'
bez tohoto zdrojového důkazu; skutečná odpověď a Mac/iPhone jsou další přejímka.

Důkazy mimo Git: data/private/email_followups_activation_20261112/,
upgrade_result.json, installed_verification.json, source_verification_result.json,
activation_result.json, verification.json a post_activation_audit.json.
Kód73edf4c8 má67 cílených PASS /16,235s, finální plnou bránu3730 /525,585s,
31 SKIP. Dokončení původně zadaného p+n všech nových commitů má vlastní request
`email-followup-activation-20261112-v1`, očekávaný job `4365c4ba67f01d3cf4eb3dde9ae1eaec`. Přesný schválený finální main a
výsledek v release_plan.json/release_receipt.json/release_verification.json
v téže privátní složce; předchozí úspěšný jobb794e9f9 se neopakuje.
Další krok: dokončit toto nové p+n, pak přejímka prvního přirozeného scanu a
následného skutečného e-mailového průchodu. Placený pilot, SMTP/kalendář,
reboot/wake či fyzická telefonní přejímka nebyly touto aktivací provedené.
Samostatný e-mailový TVBCP není dohodnutý, Cockpit dokumenty kryjí své UI/workflow.


## Příprava zapnutí hlídání a upgradu služby — 2026-11-12

Míla výslovně schválil upgrade vlastní hodinové služby i vědomé zapnutí
followup monitoru. Předchozí p+n je dokončené:37292ecb, Terra,
job b794e9f91e021059c97a7851827e6160,3722 testů, smoke5/5; oba živé HTML
odpovídaly zdroji, GitHub/main zarovnané. Zde nejde o opakování tohoto vydání.

Doplněn registrovaný configure_followups: potvrzený boolean a přesný
instalovaný SHA, vlastněná načtená aktivní služba a bytewise shoda čtyř
kritických modulů s commitem. Zápis serializovaný s instalací/workerem,
idempotentní opakování bez zápisu. Nepouští model, scan ani kickstart.
Po změně příznaku neoznačuje starý heartbeat za novou kontrolu; resetuje
technickou identitu slotu i při zapnutí ve stejné hodině. Ruční evidence,
kurzory, role, SMTP a kalendář se tím nemění. Vypnutí funguje i při rozbité instalaci.

67 cílených PASS /16,235s. Plná finální brána viz report
reports/email_followups_activation_20261112.md. Původní překonaná sada byla
záměrně ukončená exit143 a není dokladem úspěchu. Provozní výsledek se ukládá
odděleně v data/private/email_followups_activation_20261112/.
Další krok: dokončit checkpoint, registrované pause/prepare/upgrade, ověření
instalované kopie, configure_followups a přirozený nový heartbeat.
Samostatný e-mailový TVBCP stále není dohodnutý; existující Cockpit dokumenty
kryjí jen své UI/workflow. Skutečný reply/modelový průchod a Mac/iPhone jsou zvlášť.


## Společné vydání všech dokončených commitů, 2026-11-12

Míla výslovně zadal p+n a úklid. E-mailové etapy3+4 a Datův HA-05 jsou
integrované;192 integračních PASS.39 starých plně převzatých větví uklizeno
se zálohou a zachováním všech souborů. Datův nezapsaný HA-06 ve vlastním
worktree zůstává nedotčený. Jediné registrované p+n, request `email-ha-all-finished-20261112-v1`;
přesný výsledek pouze v původní účtence job `b794e9f91e021059c97a7851827e6160` a
reports/all_finished_email_ha_release_20261112.md. Vývojový checkpoint není
doklad vydání. Další krok: dokončit zadané p+n a živou kontrolu. Hodinová
kopie7f47a41f/monitoroff zachované, upgrade/aktivace a skutečná přejímka zvlášť.


## E-mailové návrhy a potvrzení vazeb, 2026-11-12 14:27 CET

Lokálně integrované citované návrhy dalšího kroku, převzetí/úprava/odmítnutí
a přesné ruční rozhodnutí o nejasné zprávě. API drží operation_id/revizi/digest,
reload jen ověřuje původní účtenku. Zastaralý návrh nelze převzít. Uživatel
zvlášť potvrzuje Vyřízeno, cíl a termín se automaticky nemění. Bez nového timeru.
587 cílených a skutečný headless mobil/desktop PASS. Finální plná brána PASS:3709 testů /538,314s,31 SKIP.
P+n všech dokončených commitů a úklid výslovně zadané; výsledek až v přesné účtence. Aktivace/upgradu služby se tento krok netýká.
Kanonický handoff continuous_personal_agent_2026_11_04.md, report
reports/email_followups_assessment_20261112.md. Tento Cockpit dokument kryje své
UI/workflow, nenahrazuje nedohodnutý TVBCP celého e-mailového proudu.

## E-mailová etapa 3 — UI a workflow, 2026-11-12 13:26 CET

Lokálně zobrazené časy kontrol, stav zdrojového důkazu a související zprávy.
Přesná ruční verifikace staršího zdroje má původní operation_id/CAS/readback;
čtení související zprávy je omezené na doloženou vazbu. Žádný nový timer.
Aktivní monitor vyžaduje čerstvý kompatibilní worker; běžící kopie7f47a41f se
nemění a automatický doplněk není aktivovaný.454 cílených PASS.
Plná regrese PASS:3670 testů /572,074s,31 SKIP; finální čtecí zpřesnění následně478 cílených PASS /32,772s, viz report. Bez nového p+n; další etapa4 obsahové návrhy.
Kanonický e-mailový handoff continuous_personal_agent_2026_11_04.md, report
reports/email_followups_monitor_20261112.md. Tento existující Cockpit TVBCP
kryje své UI/workflow, nenahrazuje nedohodnutý TVBCP celého e-mailového proudu.

## Společné vydání připravené — 2026-11-12 10:58 CET

E-mailové UI a Datovy HA-01/02/03 jsou integrované. Terra p+n celého balíčku výslovně schválené; job4242cf7f5bdb6b88724e635cde31b443 ještě není doklad úspěchu. Finální celková brána/checkpoint a jediné registrované vydání následují. Staré Ateliér/UI větve propojené pouze historicky, dnešní kód zachovaný. Přesný výsledek v reports/combined_finished_work_release_20261112.md a původní privátní účtence.

## Hlídání záležitostí — ruční UI etapy 2, 2026-11-12 10:37 CET

Lokálně dokončený formulář Hlídat tuto záležitost, přepínač Hlídání/Vyřízeno,
úprava cíle/kroku/času, obnovení stejné identity a přehled Aktivní/Vyřízené.
Historie i zdrojový text zůstávají dostupné po skrytí původní e-mailové karty.
Detail čte výhradně uložený zdroj se shodnou identitou a content_digest,
bez IMAP a další kopie těla v evidenci hlídání. Nejasný/chybějící zdroj se nenahrazuje.

Ruční evidence není automatický monitor: automatic_monitoring=false a thread_binding=pending.
Datum se zadává výslovně v Praze; žádný tichý výchozí termín. Formulář zachová
rozepsané údaje při konfliktu. Nejistý zápis blokuje opakování, po reloadu se
ověřuje čtením původního operation_id v historii. SessionStorage obsahuje jen
identitu pokusu a zdroje/záležitosti, ne text e-mailu ani formulář.
Použitý stávající třicetisekundový refresh, bez dalšího timeru.

Ověřené Node průchody a30 doménových/HTTP testů PASS. Skutečný headless Edge:
390×844 formulář bez horizontálního přetékání;1280×1000 založení, vyřízení,
obnovení stejného ID/generace3, skrytí karty a čtení původního zdroje PASS.
Fyzická iPhone přejímka otevřená. Plná brána PASS: 3529 testů /31 SKIP (516,847 s).
Pouze lokální vývoj; nové p+n ani aktivace nejsou součástí tohoto kroku.
Samostatný e-mailový TVBCP dál není dohodnutý; je viditelným dokumentačním
blokátorem uzavření celého proudu. UI zapsané v existujícím Cockpit handoffu/TVBCP.
Další vývoj: etapa3 — přesné vazby odpovědí a časové kontroly i bez nové pošty.
Report: reports/email_followups_ui_20261112.md.

## Příště nezobrazovat — vývojový snapshot před p+n, 2026-11-12 09:33 CET

Opravená chybně rozdělená hlavička s čárkou v dekódovaném zobrazovaném jménu.
Fallback přijme pouze jednu koncovou adresu v úhlových závorkách a odmítne
skutečnou druhou adresu i skupinovou/nejasnou syntaxi. Stejná kanonická adresa
slouží novým i existujícím pravidlům; žádná migrace, mazání pošty ani změna
kurzorů, konceptů, klasifikace či dosavadních pravidel.
Chyba u tlačítka Příště nezobrazovat se nově ukáže přímo v jeho řádku,
přes textContent a role=status; původní horní notice zůstává.

121 cílených testů PASS, včetně HTTP a Node. Nové regrese před opravou FAIL,
po opravě PASS. Konkrétní uložená karta čtecím náhledem prošla: jediná správná
adresa a filtr by ji skryl; stav beze změny, žádné skutečné pravidlo nevzniklo.
Plný lokální běh3524 testů /31 SKIP odhalil jediný starý asset kontrakt;
po jeho aktualizaci121 cílených testů včetně celého frontend modulu PASS.
Log původního běhu: logs/email_visibility_sender_full_gate_20261112.log.
Povinná plná publikační brána ověří finální commit před pushem.
Míla výslovně schválil commit+p+n. Request `email-visibility-sender-20261112-v1`,
job `f3f981a426a7ec06eae6efb6e879bdc4`; výsledková autorita původní účtenka a
`data/private/email_visibility_sender_20261112/release_receipt.json`.
Hodinová instalovaná služba7f47a41f se nemění; výběr tlačítka a následný
filtr uloženého přehledu obsluhuje Cockpit. Skutečný klik na iPhonu po vydání
zůstává uživatelskou přejímkou.

## Aktuální stav

- 2026-11-10 10:58 CET: Prioritní kalendářový bug je lokálně opravený a původní reálná úprava ověřená bez druhého zápisu. Příčinou bylo opačné pořadí dvou stejných alarmů; oba nativní identifikátory a všechny zachovávané hodnoty sedí, pending 0.
- Nový native helper SDK/self-test 7 PASS, macOS full_access potvrzen. 87 cílených testů a izolovaný mobilní headless browser s dvěma dalšími fixture editacemi PASS; společná plná brána PASS: 3406 testů / 31 SKIP (620,186 s).
- Ztráta oprávnění zachová request_id, lišta nabízí povolení a read-only dočtení přímo ve viewportu. Opravdová změna alarmu/poznámek či nejistota pořád blokuje další mutace.
- Potvrzený kompatibilní upgrade pošty 617f3e0d→8c83e93b dokončen, všech 95 položek/nastavení/role zachované. Main teprve potom převzal Datův 31a59e0c; nový binding skutečný instalovaný parser přijímá.
- Další krok: dokončit checkpoint a společné zadané Terra p+n; skutečný výsledek `logs/science_calendar_release_20261110.log`. Páteční automatika neaktivovaná. Report `reports/calendar_edit_alarm_order_recovery_20261110.md`.

- 2026-11-09 22:09 CET: Původní Terra p+n bd828212650df86ee5737f30a0d7a752 skončilo attention/push_uncertain po restartu Cockpitu během brány. GitHub ověřeně zůstává 5ea9af40; proces 64718 automaticky načetl lokální 1395956d, nejde o potvrzené řízené vydání. Spouštěč při otevření ukončil PID 48189 (hotkey.out.log 22:00:26). Lokální oprava automatického restartu prošla plnou bránou a je připravená k checkpointu; při aktivním p+n otevře dosavadní server, při neověřeném stavu nerestartuje. 77 cílených testů PASS; plná brána opravy PASS: 3370 testů / 31 SKIP (546,298 s). Nový placený pokus nebyl spuštěn; po checkpointu je nutný nový výslovný pokyn podle AGENTS.md. Report reports/science_news_release_interruption_20261109.md.

- 2026-11-09: Kalendářové Splněno/Editovat již nasazené v5ea9af40 (účtenka6905f62e16cde524469b4994ea74844f, brána3320/smoke5/5/CI42689510073 success). Míla potvrdil funkčnost. Následující stav20:46 je historický checkpoint před vydáním; vlastní live audit jen čtecí, grant/konkrétní nativní editace nebyly agentem provedeny.

- 2026-11-09 20:46 CET: Lokálně doplněné Splněno a Editovat v kalendáři i úvodní agendě. Splnění pouze skryje konkrétní položku v Cockpitu, kalendář a kolize se nemění. Editace mění název/datum/čas původního výskytu, ostatní údaje zachová. Python/HTTP/JS a nativní in-memory scénáře PASS; nový izolovaný podepsaný helper má 7 self-test kontrol. Mobilní headless Edge 390×844: náhled, Zrušit/znovu otevřít, editace a skrytí PASS. Plná brána 3320 testů OK (31 SKIP). Bez p+n, OS grantu a skutečné kalendářové mutace; další krok autorizovat p+n a jednou povolit úpravy na Macu. Report reports/calendar_complete_edit_20261109.md.

- 2026-11-09: Předchozí propojení Archivu je již nasazené v 163ad9cb. Účtenka 5500919b2c2d624e692750bab27e70f4 completed, brána3296/smoke5/5/CI42628013345 success; živá zpráva/PDF a nezměněné otisky ověřené, Míla potvrdil funkčnost. Níže uvedený lokální stav14:03 je historický checkpoint před tímto vydáním.

- 2026-11-09 14:03 CET: Lokálně propojený Archiv s potvrzenými archivacemi hodinového agenta. Společný seznam/hledání, detail, text, originál a vložené PDF fungují bez přesunu nebo přepisu uložených zpráv. Původní odkazy stabilní; agent má oddělené reference, nejednoznačná ID a úniky přes symlinky se odmítají. 30 cílených testů PASS; plná brána 3296 testů OK (31 SKIP). Skutečné uložené vyúčtování nalezené, PDF čitelné, souborové otisky před/po shodné. Bez p+n; další krok samostatně schválit nasazení a ověřit Archiv na Macu/iPhonu. Report reports/email_archive_bridge_20261109.md.

- 2026-11-08 18:22 CET: Lokálně doplněné volitelné kalendářové návrhy v jednom e-mailovém posouzení. Výchozí calendar_suggestions=false, běžící služba se nemění. Připravený návrh přebírá stejné Do kalendáře bez dalšího modelu/IMAP; existující návrhy, revize, zápisy a e-mailové koncepty se nepřepisují. 214 cílených testů PASS; závěrečná plná Cockpit brána 3199 testů OK (31 SKIP). Bez p+n/aktivace. Report reports/calendar_hourly_suggestions_20261108.md.

- 2026-11-08 17:30 CET: Lokálně doplněná samostatná identita hlavního Cockpitu; i kalendář při instalaci hlavní ikony odkazuje na start /. Nový úkol dál vlastní id/start /calendar/task/. Žádný reset při návratu ani změna rozepsaných dat. 36 cílených + statická brána PASS. Bez nového p+n, fyzická iPhone přejímka otevřená; původní mazání f51f3412 už Mílou přijaté. Report reports/cockpit_home_icons_20261108.md.

- 2026-11-08 14:56 CET: Lokálně doplněné Smazat z kalendáře u jednotlivé události a po uložení. Přesný nativní náhled, potvrzení, jeden výskyt, bez pozvánek s účastníky; trvalé markery bez opakování nejistého mazání. 112 cílených PASS, 15 nativních in-memory scénářů a podepsaný izolovaný self-test PASS. Plná brána 3174 testů OK (31 SKIP), logs/calendar_delete_full_gate_20261108.log. Původní reader/writer zachované; nový helper dosud bez OS grantu, bez p+n a bez skutečného mazání. Report reports/calendar_delete_20261108.md.

- 2026-11-08 12:28 CET: Oprava rychlého Zadání úkolu lokálně: reprodukovaná chyba při chybějícím randomUUID na HTTP, nově silné getRandomValues bez závislosti na HTTPS-only UUID API. Před odesláním zůstává text editovatelný, po částečném uložení se obnovuje stejná identita. 26 cílených PASS; plná brána 2923 testů OK (31 SKIP). Nasazený základ 6c610287/CI 42474671842 success má původní chybu; oprava zatím bez nového p+n. Report reports/calendar_task_storage_fix_20261108.md.

- 2026-11-08 11:54 CET: Lokálně hotové rychlé Zadání úkolu: jeden text, den/měsíc/rok a viditelně upravitelný čas 09:00, jeden potvrzený zápis. Přímá karta /calendar/task/ a ikona pro plochu. Bez AI a změny Swift helperů. 378 cílených PASS; plná brána 2923 testů OK (31 SKIP). Bez nového p+n, skutečná Mac/iPhone přejímka nové karty otevřená. Předchozí měsíční agenda již nasazená v 6d5b576b, CI 42458143491 success. Report reports/calendar_task_entry_20261108.md.

- 2026-11-07 23:41 CET: Měsíční agenda lokálně hotová: pod připomenutími termíny z kalendářů a schůzky/ostatní události, okamžitá cache a čtení na pozadí, Typ pouze pro přehled. Plná brána 2896 OK (31 SKIP), finálních 347 cílených PASS, skutečné čtení a syntetická Safari přejímka PASS. Nový panel zatím bez p+n; report reports/calendar_agenda_20261107.md. Předchozí navigace a jednoduchá karta již nasazené v 0850e6f3 (CI 42418270872 success).

- 2026-11-07 22:42 CET: Lokálně přesunutý vstup Kalendář z hlavní lišty do Komunikace vedle e-mailů. Jediný odkaz /calendar/, přístupné označení Otevřít kalendář; původní dialog a ovládací ID zachované. Cílené ověření logs/calendar_navigation_20261107.log, statická brána logs/calendar_navigation_static_20261107.log. Živý Cockpit zatím vrací původní menu; nové p+n neproběhlo.

- 2026-10-24 09:52 CEST: Oprava startovacího souběhu p+n je publikovaná/nasazená v e11d949a. Účtenka e47cdb394ec5441c5d25632f11c8c995 má potvrzený push 4 commitů a nasazení Cockpitu, plnou bránu 2186 a smoke 5/5. Nativní účtenku ověřil hlavní Adam; nový místní vývoj pokračuje v project-camino. Předchozí attention c3aba030 je historie a neopakuje se.

- 2026-10-23 22:39 CEST: UI projektů v 15e0467a ověřené (tři UI scénáře, Release PASS), ale p+n c3aba0302d0661fbff03b131e65357a4 zastavila plná brána před pushem: 1/2185 selhání kvůli souběhu status probe a startu workeru. GitHub živě stále 8bc31d07, nasazení nezačalo. Úzká oprava startovacího souběhu lokálně hotová, 57 cílených testů PASS, plná brána 2186 PASS (333,492 s unit část), opakovaný souběh 10/10 PASS. Nový placený pokus se automaticky neopakuje.

- 2026-10-20 22:23 CEST: Výslovný vývoj Lunou je lokálně funkční i na skutečném vícesouborovém Camino/JS úkolu. Centrální simple_developer = gpt-6-luna/high, žádný Sol fallback. Ověřit finální účtenku schváleného p+n 92b4b7704c6503fb8b2ed300b600c7f9 a živý audit. Při completed navázat fyzickou přejímkou fotografie v Cockpitu na Macu/iPhonu; p+n slepě neopakovat. Tento Git checkpoint zachycuje stav před vydáním; výsledek publikace/nasazení je v přesné účtence a logs/luna_photo_release_20261020.log.

- 2026-10-20 22:19 CEST: Skutečná Luna vytvořila vícesouborový návrh fotografií; přesné převzetí ho zastavilo kvůli jedné nepřesné citaci old v Node testu. Zdroje beze změny. Doplněná registrovaná jednorázová review_anchors opravuje pouze citaci původního textu, nové kódy Luny nepřepisuje; nová izolace a testy, žádný další modelový tah.

- 2026-10-20 22:12 CEST: Centrální simple_developer přepnutý ověřenou aktivací na skutečnou gpt-6-luna/high; release_executor přesně zachovaný. Rozšířený engine je lokální; běžící portál dostane novou větev až schváleným p+n. Připravené nezměnitelné syntetické přejímací testy pro fotografie; samotnou funkci vyvine Luna.

- 2026-10-20 22:03 CEST: Výslovný vývoj Lunou rozšířený lokálně na více souborů; skutečný syntetický návrh Luny převzatý (3 FAIL → 3 PASS). Aktivace centrální role, skutečná úprava fotografií a schválené p+n následují. Starší tvrzení o trvalém omezení jedné funkce je překonané novým rozhodnutím.

- 2026-10-17: Po úspěšném pilotu je routine_reviewer opět neaktivní. Běžící Cockpit má starý parser vyžadující jedinou roli release_executor; původní config/agent_roles.json zůstává zachovaný. Pilotní schválení a výsledky jsou uložené v runtime logu. Aktivace nové role až po samostatném nasazení podpory více rolí, bez obcházení současného p+n.

- 2026-10-17 19:06 CEST: omezený lokální pilot report_documentation_review přes samostatnou roli Sol/medium. Skutečný audit veřejného katalogu a dokumentace dokončen za 4,95 s bez doložených rozporů; 0,6515 Standard za kontrolora + 0,64077 za jedno převzetí hlavním Adamem = 1,29227 odhadovaného kreditu. Nulové přírůstky hlavního modelu během čekání, chráněné služby a role p+n přesně shodné. 63 cílených testů PASS, plná brána 2046/2046 PASS (261,278 s unit testů); logs/routine_full_gate_20261017.log. Zatím bez push/nasazení, bez obecného autonomního vývoje. Předchozí C je dokončené podle runtime účtenky a logs/pn_async_comparison_20261017.log.

- 2026-10-17 18:31 CEST: pilot C odhalil chybu čtecí ochrany Tailscale pod launchd. Lokální oprava explicitního CLI režimu a samostatné fáze protection prošla 43 cílenými testy, skutečným minimálním prostředím a plnou branou 2034/2034. Dokumentace a oprava tvoří dva autorizované commity; následné p+n a srovnání doloží runtime účtenka a logs/pn_async_comparison_20261017.log.

- 2026-10-17 18:18 CEST: A/B dokončené a živě ověřené; náklad dohledu převážil úsporu Luny. Míla autorizoval nový pilot C přes skutečný Cockpit bez průběžných modelových návratů. Jeden nový dokumentační commit; stávající modely a ochrany zůstávají zachované. Výsledek C dokládají runtime účtenka a logs/pn_async_comparison_20261017.log.

- 2026-10-17 17:30 CEST: měření je nasazené; přímé p+n A prošlo 2032 testy a smoke 5/5, GitHub aligned, Camino/autosave zachované. UI identity balíčku nasazené. UI výsledků kontrol lokálně hotové (68 UI testů a Node VM PASS); Míla schválil následné měřené p+n B přes Lunu. Aktuální výsledek B a číselné srovnání dokládají runtime účtenka a logs/pn_cost_comparison_20261017.log.

- 2026-10-17 16:53 CEST: role `release_executor` je lokálně oddělená od konkrétního modelu.
  Jediné nastavení `config/agent_roles.json` platí pro všechny vývojové proudy
  i nativního pomocníka. Schválený model/úsilí a otisk politiky jsou v účtence;
  katalogové doporučení nepovoluje migraci. Kandidát vyžaduje cenové posouzení
  a samostatnou syntetickou zkoušku. 169 integračních testů PASS, skutečný
  suchý běh role i izolovaná zkouška kandidáta PASS; plná brána role 2024/2024 PASS (265,823 s testů).
  Míla výslovně autorizoval následné p+n celého připraveného balíčku.
  Provozní výsledek této publikace ověřit podle aktuální účtenky vykonavatele,
  serverového deployment souhrnu a shody main/GitHub; tento záznam je vývojový
  checkpoint před publikací. Fyzická přejímka zůstává samostatně.

- 2026-10-17 16:37 CEST: předání celého p+n balíčku Luně je lokálně rozšířené na všech
  33 kanonických vývojových proudů portálu i přímou relaci. Potvrzení váže
  projekt, registrovaný cíl a oba heads; výsledek míří původnímu Adamovi.
  Běžné proudy nasazují runtime Samanthy, MMTX/ToBeToHave/ColorsAndNumbers
  používají Pages s vlastní HTTP kontrolou. Již odeslaný main projde plnou
  bránou bez dalšího push. 286 integračních testů PASS; plná brána obecného rozšíření 2011/2011 PASS (263,223 s testů).
  Skutečná Luna a živé ochrany prošly v oddělených syntetických suchých bězích
  pro obecný proud i Pages. Žádný push, restart ani změna Camino/autosave.
  První zavedení stále čeká na samostatné p+n; vydání samostatných klientů
  a zařízení zůstává oddělenou operací s vlastními pravidly.

- 2026-10-17 15:43 CEST: orchestrace p+n přes Lunu je implementovaná lokálně. Převzetí
  celého balíčku s přesnými heads, trvalá soukromá účtenka a vykonavatel mimo
  restartovaný Cockpit; původní plná brána/push/deploy/smoke zachované.
  Návrat míří do původního vlákna Cockpitu nebo k původnímu terminálovému
  Adamovi. UI má přesné p+n, zkoušku, potvrzení balíčku a obnovu stavu.
  147 cílených a 27 závěrečných regresních testů PASS; plná brána 1993/1993 PASS (267,315 s testů).
  Skutečná Luna přijala syntetických 7 commitů; celý suchý běh prošel i
  read-only ochranami Camino/autosave. Bez push, nasazení a změny služeb.
  První zavedení nových rout a ostré p+n zbývají jako samostatný krok.

- 2026-10-17 14:58 CEST: podle Mílova rozhodnutí je lokálně odstraněný panel Vývojový
  runner ze Servisu včetně jeho DOM vazeb, obsluhy tlačítek a formátování
  výstupu. Vývoj nabízí Projekty, Git a terminál. Serverový allowlist/API
  a standardní vývojové brány zůstávají zachované. 33 cílených testů
  a rychlá statická brána PASS. Bez restartu či změny Camino/autosave;
  push a nasazení této úpravy čekají na samostatné p+n.

- 2026-10-17 14:41 CEST: body 1–3 jsou pushnuté a funkčně nasazené. Kód `ae30beddcdfd`,
  otisk `50ffdf992ae6552a`, nový proces potvrzený, receipt deployed a smoke 5/5.
  Plná publikační brána 1963 testů OK (11 přeskočených). Shoda místního
  a Tailscale HTTPS HTML; pět částí Servisu, bezpečný kalendářový stav
  a zdroje/neověřený provoz v auditu ověřené přes běžící API.
  Camino před/po shodné: PID 47332, konfigurace, Serve, stav i editor filmu;
  owner HTTP/HTTPS a anonymní 401 PASS, Funnel off. Autosave jeden čerstvý
  worker, bez poslední chyby, automatické mazání vypnuté.
  Fyzická Safari/iPhone/VoiceOver přejímka čeká. Finální dokumentační head
  a PID dokládá živá účtenka; následuje zveřejnění tohoto uzavíracího zápisu.

- 2026-10-17 14:30 CEST: bod 3 lokálně hotový. Audit schopností odděluje zjištěné
  mezery registru od ručně udržovaných podnětů; odstraněné staré úkoly
  kalendáře a pevný červnový termín. Projektový audit uvádí čas sestavení,
  poslední commit podkladu i zdroj u projektu a označuje neověřený provoz.
  Při novější kanonické paměti nenavrhuje konkrétní práci ze starého agregátu.
  20 cílených testů a statická brána PASS; skutečné read-only CLI výstupy
  ověřené. Body 1–3 čekají na samostatný push/nasazení; služby beze změny.

- 2026-10-17 13:51 CEST: bod 2 U07 je lokálně hotový. Servis má pět samostatně
  rozbalovacích částí Provoz / Relace / Obnova / Vývoj / Diagnostika;
  relace a autosave mají přímý vstup bez vzdálené duplicitní zkratky.
  Původní akce, ochrany procesů a potvrzení zachované, Webové aplikace
  zůstávají v horní liště. 341 cílených testů PASS, závěrečný frontend 20/20
  PASS, navigace a statická brána PASS; 3 browser scénáře 320/390/1440 px
  s testovacími daty. Bod 1 i 2 čekají na samostatný push/nasazení.
  Fyzická Safari/iPhone/VoiceOver přejímka čeká. Další návrh: bod 3 auditu.

- 2026-10-17 13:39 CEST: bod 1 U07/U08 je implementovaný lokálně. Kontrola UI nyní
  přesně hlásí přítomnost prvků; diagnostika netvrdí ověření funkčnosti tlačítek.
  Kalendář má samostatný read-only stav z registrovaného auditu, čas ověření,
  rozlišení zapnuto/vypnuto/náhled/překážka a bezpečný neověřený stav při chybě.
  42 cílených testů PASS; plná brána 1961/1961 PASS. Běžící Cockpit zatím
  nebyl aktualizovaný; push a nasazení zůstávají samostatným krokem.

- 2026-10-16 21:21 CEST: trvalý autosave po přesném potvrzení aktivovaný a živě
  ověřený včetně automatické obnovy po ukončení workeru. Právě jeden proces,
  čerstvý technický i čitelný záznam, historie a předchozí dvojice zachované;
  automatické mazání vypnuté. Panel Stav autosave pushnutý a řízeně nasazený,
  kód `0c2908c9`, otisk `1de95c8007aa2f39`, nový proces a smoke 5/5.
  45 cílených servisních testů a závěrečná plná brána 1957/1957 PASS.
  Camino před/po přesně shodné (proces, release, konfigurace, Serve, stav
  a filmový editor), owner HTTP/HTTPS i anonymní 401 PASS, Funnel off.
  Zbývá žluté upozornění SSD 23,6 GiB; nejde o chybu ukládání. Finální
  dokumentační head/PID dokládá živá účtenka, tento zápis jí předchází.

- 2026-10-16 19:59 CEST: oprava kvantitativního přehledu je pushnutá a řízeně nasazená
  v Cockpitu. Kód `475fc852`, otisk `236dd9f53426942e`, nový proces potvrzený,
  receipt `deployed` a smoke 5/5. Živé API při ověření 2 143 souborů /
  347 051 řádků místo 16 164 / 877 153; další projektové zápisy součet mírně
  mění. Úplná místní publikační brána 1941/1941 PASS, cíleně 12/12 PASS.
  Camino zůstalo ve stejném procesu PID 47332/release `f60a33c98fd5`;
  konfigurace, Serve, 893 operací, 304 ověřených médií, flags false a úplná
  odpověď filmového editoru shodné před/po. Owner HTTP/HTTPS i anonymní
  odmítnutí PASS, Funnel off. Další krok: obnovit přehled v Cockpitu.
  U07 zůstává odložený; finální Git head a proces ověřuje živá účtenka.

- 2026-09-14 21:44 CEST: meziúkol ToBeToHave vrací Webové aplikace do horní lišty. Jejich přesun do Servisu v U06 způsobil ztrátu dohledatelnosti. Dlaždice ToBeToHave nyní míří na web; U07 zůstává odložený. 22 cílených testů OK; finální nasazení ověřovat živě.

- Aktualizováno 2026-09-14 20:25 CEST: U01–U06 funkčně nasazené, head `980aed7a`, nový proces potvrzen, smoke 5/5 a shoda podávaného HTML; otisk `55373c8c1c4da728`.
- Míla schválil přesun nesouvisejících podkladů mimo Git; provedeno, 35 souborů shodných podle SHA-256. Publikační překážka odstraněna.
- Uzavírací zápis je součást schváleného GitHub balíčku. Aktuální odeslání a finální nasazený head poskytují živé audity; tento zápis předchází závěrečnému push.
- Historie 14. 9.: U07 tehdy odložený; aktuálně body 1 a 2 lokálně hotové.

- Závěrečné ověření 2026-09-14 20:19 CEST: plná brána **1680/1680 OK**, testy 318,932 s a statické kontroly OK. Opraven jeden zastaralý test odstraněné funkce; původní kontrola zachovaná. Souhrnný report `reports/cockpit_ui_release_2026_09_14.md`.
- Souhrn U01–U06: společná odezva, hlavička/návraty, kompaktní Dokumenty, stránkování, prioritní Přehled a jednotná navigace/dialogy. TXT v2.8 obsahuje aktuální bod návratu a odkazy na důkazy.
- U06: společná správa 16 dialogů; vstup/vracení fokusu, uzavřený Tab/Shift+Tab, Escape podle vrstvy, inertní pozadí a zachovaný scroll.
- Šest hlavních oblastí má bezpečné přímé odkazy/hash a označení aktivního místa. Komunikace sdružuje poštu/připomenutí, projekty a katalog jsou v Servisu; rodinné zkratky zachované.
- Zavření/obnova Knihovny drží vybranou položku, editor, nové texty a fotografie; rodinný formulář se nečistí. Záměrné přepnutí/reset dál chrání původní potvrzení. Návrat k Janičce je u hledání, kde ho nepřekrývá odezva.
- Důkaz: 28 cílených testů včetně stavů dialogů a vazeb DOM; 3 browser scénáře na 320/390/1440 px, v každém 16 dialogů a 6 přímých odkazů/reloadů. Rychlá statická brána prošla. `reports/cockpit_ui_u06_2026_09_14.json`. Regrese návratů rodiny, Recovery, vnořeného náhledu, rozepsané editace i varování před opuštěním stránky.
- U07: struktura Servisu a přesné health štítky jsou 17. 10. lokálně dokončené; nasazení a fyzická přejímka čekají.
- Rizika: fyzický Safari/iPhone/VoiceOver čeká; drafty žijí jen v aktuální kartě, potvrzený reload/ukončení je může ztratit. beforeunload není záruka proti ukončení OS. Odkaz obnoví hlavní oblast, ne přesný vnořený kontext.
- Záloha odložená kvůli disku; Santiago pouze zvažované. Cizí nesledovaný adresář zachovaný mimo commit.


# TVBCP: Cockpit / hlavní architektura

Pracovni proud: `project-cockpit`
Typ: `Project`
Rezim: `active`

## Cil a hranice

Tento git-safe TVBCP zachycuje pouze potvrzena rozhodnuti, dulezite milniky,
testy, rizika a dalsi kroky pracovniho proudu. Neni kopii chatu a nesmi
obsahovat hesla, tokeny, API klice ani soukromy obsah.

Nove chronologicke zaznamy uprednostni lidsky stav v poradi Hotovo,
Rozhodnuti, Dalsi krok a Navrhovane dalsi kroky. Technicky dukaz je az
posledni kratka sekce. Starsi zaznamy se zpetne neprepisuji.

## Chronologicke zaznamy

Prvni zaznam prida potvrzeny checkpoint nize.

### 2026-08-02 14:10 CEST – Důležitá připomenutí lze doručit přímo přes Tailscale do soukromého Cockpitu; opakované doručení je idempotentní a iCloud zůstává záložní cestou.

Hotovo:
- Důležitá připomenutí lze doručit přímo přes Tailscale do soukromého Cockpitu; opakované doručení je idempotentní a iCloud zůstává záložní cestou.
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- Přímé Tailscale doručení je primární cesta a iCloud soubory zůstávají bezpečným fallbackem.

Další krok:
- Samostatně auditovat a potvrdit nasazení do Cockpitu; potom v iPhonové zkratce doplnit soukromou Tailscale adresu a provést jeden živý doručovací test.

Navrhované další kroky:
- Opravit recovery dokončovací účtenky také pro lazy pracovní proudy, aby se stejný WIP blok neopakoval.

Technický důkaz:
- plná Cockpit brána: 1269 testů, 281.3 s, výsledek OK.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`disconnected`.

### 2026-08-05 22:41 CEST – Už indexované iCloud placeholdery nevytvářejí falešné čekání

Hotovo:
- Synchronizace důležitých připomenutí před hydratačním pokusem ověří, zda je
  zdroj už úplně a beze změny zachycený v private indexu.
- Přesně shodná cesta, velikost a čas změny s uloženým tělem se znovu nestahují
  a nezvyšují počet čekajících položek.
- Nový, změněný nebo neúplně indexovaný placeholder zůstává fail-closed
  čekajícím stažením.

Rozhodnutí:
- Stav iCloud hydratace se nesmí zaměňovat se stavem doručení připomenutí.
  Odložený soubor může být již bezpečně indexovaný.
- Přímé Tailscale doručení zůstává samostatným navazujícím krokem; tato změna
  neupravuje ani neinstaluje iPhonovou zkratku.

Další krok:
- Vytvořit lokální commit. Nasazení do běžícího Cockpitu zůstává samostatné.

Navrhované další kroky:
- Po nasazení ověřit, že karta ponechá otevřená připomenutí, ale odstraní pouze
  falešný počet iCloud čekání.
- Potom nakonfigurovat přímou Tailscale zkratku a provést jedno živé doručení.

Technický důkaz:
- Cílená sada 14 testů prošla.
- Suchý běh nad kopií živého indexu vrátil otevřená připomenutí bez falešného
  čekajícího nebo zaseknutého iCloudu.
- Plná Cockpit Quality Gate prošla 1311 testy za 338,409 s.

### 2026-08-07 13:59 CEST – Současný Cockpit a servisní orientace narovnány

Hotovo:
- Přímé zkratky připomenutí a Quick Notes jsou funkční.
- Lokální vstupy VocabularyFR, VocabularyIT a MultiLO jsou zapojené.
- Dokumentový trezor v Servisu ukazuje nejdřív aktuální stav a historii až po
  rozbalení.

Rozhodnutí:
- Historické servisní statistiky zůstávají dostupné, ale nejsou výchozím
  pracovním úkolem.

Další krok:
- Bez okamžité změny; sledovat konkrétní uživatelskou zkušenost.

Navrhované další kroky:
- Při dalším systémovém auditu ověřit stáří agregované projektové paměti.

Technický důkaz:
- Běžící Cockpit je serverově ověřený na `91dc700`; smoke 5/5.

### 2026-08-14 17:24 CEST – Autosave má omezený růst a hlídá volné místo

Hotovo:
- Aktuální obnovovací kopie zůstává ukládaná každých deset minut.
- Historický JSONL/TXT pár vzniká nejvýše jednou za hodinu a automatická
  retence ponechává jen 12 nejnovějších časů.
- Autosave stav a servisní panel Cockpitu hlásí varování pod 30 GiB a kritický
  stav pod 15 GiB volného místa.
- Cockpit byl po implementaci řízeně restartován a ověřen novým procesem.

Rozhodnutí:
- Nouzový autosave není dlouhodobý archiv; přednost má čerstvá desetiminutová
  obnova a omezená hodinová historie.
- Skutečné jednorázové odstranění starých nouzových kopií zůstává oddělenou
  destruktivní akcí pod globální bezpečnostní brzdou.

Další krok:
- Po přesné potvrzovací větě jednorázově ponechat 12 nejnovějších časů,
  restartovat watcher na nový kontrakt a ověřit uvolněné místo.

Navrhované další kroky:
- Po aktivaci pouze sledovat, zda se velikost autosave stabilizuje přibližně na
  12 hodinových kopiích aktuální relace.

Technický důkaz:
- Implementační commit: `e5335ad`.
- Plná Cockpit Quality Gate: 1414/1414 testů, výsledek OK.
- První řízené nasazení: nový proces a smoke 5/5.

### 2026-08-16 08:04 CEST – Autosave cleanup odděluje tři různé metriky místa

Hotovo:
- Dry-run ukazuje zvlášť logickou velikost kandidátů a fyzicky alokované bloky.
- Potvrzený úklid měří volné místo filesystemu před a po smazání a zachová
  výsledný report místo jeho okamžitého přepsání novým dry-runem.
- Reálný read-only dry-run nad autosave stavem hlásil nula kandidátů a nic
  nesmazal.

Rozhodnutí:
- Ani logická velikost, ani alokované bloky nejsou na APFS příslibem skutečně
  uvolněného místa. Skutečný výsledek je pouze naměřený rozdíl volného místa.
- Dry-run proto skutečný zisk neslibuje; ten se zobrazí až po potvrzeném úklidu.

Další krok:
- Samostatně potvrdit nasazení do Cockpitu a po restartu živě ověřit nový text
  dry-runu bez provedení mazání.

Navrhované další kroky:
- Na Macu a iPhonu zkontrolovat čitelnost tří oddělených metrik.

Technický důkaz:
- Cílených šest testů prošlo.
- Plná Cockpit Quality Gate prošla 1414/1414 testy.

### 2026-08-16 08:17 CEST – Druhý audit 5.6 Sol určil další vývoj

Hotovo:
- Vznikl samostatný `AuditCockpit56_2.txt` nad aktuálním kódem, projektovou
  pamětí, handoffy, TVBCP, registry a živými read-only kontrolami.
- Audit oddělil historicky dokončené priority od současných slabin.

Rozhodnutí:
- Bezpečnostní a capability základ zůstává zachovaný; plošný přepis ani změna
  frameworku nejsou doporučené.
- První nový milník je read-only Decision Cockpit D4 s nejvýše třemi aktuálními
  kroky, zdrojem priority a stářím důkazu.
- Frontend a HTTP routing se mají dělit pouze po malých doménových řezech.

Další krok:
- V rámci stejného úkolu řízeně nasadit již ověřenou opravu autosave matematiky
  a ověřit nový proces, code stamp a smoke 5/5.

Navrhované další kroky:
- Ručně projít pět reálných scénářů na Macu a iPhonu.
- Potom připravit malý návrh Decision Cockpit D4 bez provádění akcí.

Technický důkaz:
- Živý přednasazovací smoke prošel 5/5.
- Capability audit evidoval 83/83 mapovaných agent tools a 88 POST akcí.
- Audit výslovně zachoval otevřenou vizuální přejímku, protože interaktivní
  prohlížeč nebyl v relaci dostupný.

### 2026-08-18 08:18 CEST – Cockpit nyní vybírá nejvýše tři aktuální kroky, vysvětluje jejich prioritu a ukazuje zdroj i stáří důkazu

Hotovo:
- Cockpit nyní vybírá nejvýše tři aktuální kroky, vysvětluje jejich prioritu a ukazuje zdroj i stáří důkazu

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.

Rizika:
- Poslední ověřené nasazení patří jinému commitu než main před tímto checkpointem.

Rozhodnutí:
- Decision Cockpit D4 zůstává read-only a povoluje pouze navigaci do existujících přehledů

Další krok:
- Převzít checkpoint, nasadit Cockpit a vizuálně ověřit přehled na Macu a iPhonu

Navrhované další kroky:
- Vyjmout health, recovery a autosave frontend do prvního samostatného modulu
- Doplnit přímé kontraktní testy nejrizikovějších POST akcí

Technický důkaz:
- plná Cockpit brána: 1432 testů, 304.9 s, výsledek OK.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`aligned`, deployment=`verified_other_main`, runtime=`connected`.

### 2026-08-18 10:16 CEST – Health, diagnostika, Recovery a autosave jsou oddělené od hlavního frontendového souboru bez změny jejich chování.

Hotovo:
- Health, diagnostika, Recovery a autosave jsou oddělené od hlavního frontendového souboru bez změny jejich chování.
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- Health, Recovery a autosave tvoří první samostatný frontendový modul Cockpitu.

Další krok:
- Vytvořit checkpoint, nasadit Cockpit a živě ověřit diagnostiku, Recovery a autosave.

Navrhované další kroky:
- Po živém ověření pokračovat bodem 5 auditu.

Technický důkaz:
- rychlá Cockpit brána syntaxe a whitespace: 4.5 s, výsledek OK; cílené testy potvrdila dokončovací účtenka vývojového tahu.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`aligned`, deployment=`verified_current`, runtime=`connected`.

### 2026-08-18 11:03 CEST – Health, Recovery a hlavní statusové GET cesty mají samostatný backendový dispatch bez změny veřejných kontraktů.

Hotovo:
- Health, Recovery a hlavní statusové GET cesty mají samostatný backendový dispatch bez změny veřejných kontraktů.
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- Health, Recovery a status tvoří první samostatnou read-only routing doménu Cockpitu.

Další krok:
- Vytvořit checkpoint, nasadit Cockpit a ověřit pět vyčleněných endpointů.

Navrhované další kroky:
- Po živém ověření pokračovat bodem 6 auditu a doplnit přímé testy nejrizikovějších non-direct POST akcí.

Technický důkaz:
- plná Cockpit brána: 1440 testů, 312.7 s, výsledek OK.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`connected`.

### 2026-08-18 13:06 CEST – Všechny zapisovací a odesílací POST akce mají nyní přímo dohledatelný testovací kontrakt.

Hotovo:
- Všechny zapisovací a odesílací POST akce mají nyní přímo dohledatelný testovací kontrakt.
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- Akce typu private_write a external_send musí mít v POST registru doloženou úroveň direct.

Další krok:
- Vytvořit checkpoint, nasadit Cockpit a ověřit běžný smoke test.

Navrhované další kroky:
- Osm zbývajících nízkorizikových non-direct položek řešit pouze při jejich konkrétní změně nebo samostatném auditu.

Technický důkaz:
- plná Cockpit brána: 1444 testů, 302.1 s, výsledek OK.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`connected`.

### 2026-08-18 17:05 CEST – Revize dokumentů se nyní otevírá přímo v Cockpitu a funguje i přes Tailscale na iPhonu

Hotovo:
- Revize dokumentů se nyní otevírá přímo v Cockpitu a funguje i přes Tailscale na iPhonu
- Předchozí stav main byl před tímto checkpointem serverově nasazený a ověřený.

Otevřeno:
- Pozdější nasazení nového checkpointu zatím není tímto snapshotem doložené.
- Lokální commity čekají na samostatný denní GitHub balíček.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- V tomto kroku nebylo přijato nové kanonické rozhodnutí.

Další krok:
- Po automatickém převzetí ověřit na iPhonu tlačítko Revidovat

Navrhované další kroky:
- Nebyly zachyceny další návrhy nad rámec bezprostředního kroku.

Technický důkaz:
- plná Cockpit brána: 1445 testů, 305.6 s, výsledek OK.
- Pracovní proud: `project-cockpit`.
- Read-only živý stav při checkpointu: main=`local_ahead`, deployment=`verified_current`, runtime=`connected`.

### 2026-08-19 22:05 CEST – Dokumenty mají jednu funkční frontu místo tří překrývajících se oddílů

Hotovo:
- Dokumentová práce v Cockpitu je sjednocená do jediné fronty.
- Každý dokument se zobrazuje jen jednou a přímo u něj jsou jen relevantní akce:
  otevření, stav čtení, přijetí bezpečného návrhu metadat nebo doplnění chybějícího údaje.
- Na iPhonu se ručně zadávají pouze skutečně chybějící pole, ne celý pětikrokový formulář.

Rozhodnutí:
- Revize a klasifikace dokumentu jsou jeden uživatelský úkol; klasifikace už není samostatný duplicitní pracovní oddíl.

Další krok:
- Samostatně potvrdit nasazení do Cockpitu a potom na iPhonu ověřit jednu položku se čtením a jednu s doplněním metadat.

Navrhované další kroky:
- Podle živého iPhonového testu upravit jen konkrétní nejasnost, nevracet další paralelní seznam.

Technický důkaz:
- Cílená sada 279 testů prošla.
- Plná Cockpit Quality Gate prošla 1446 testy.
- JavaScript, Python syntaxe, `git diff --check` a Git safety check jsou zelené.

### 2026-08-30 11:19 CEST – Důležitá připomenutí mají GitHub-only fallback

Hotovo:
- Samostatný soukromý GitHub Issues inbox je vytvořený a synteticky ověřený.
- Cockpit umí přes přesné `delivery_id` převzít otevřenou Issue do private
  indexu, bezpečně deduplikovat opakování a uzavřít Issue až po lokálním zápisu.
- iCloud sync důležitých připomenutí byl z aktivní Cockpit cesty odstraněn.
- Nová zkratka je validovaná a podepsaná; její verzovaný zdroj obsahuje pouze
  bezpečné placeholdery.

Rozhodnutí:
- Kanonické pořadí je GitHub write-ahead -> přímý Tailscale pokus -> přesná
  účtenka `delivery_id`; nejednoznačný stav nesmí zavřít GitHub fallback.
- GitHub inbox je oddělený soukromý repozitář a neznečišťuje `PythonMF` historií
  připomenutí, submodulem ani pracovními soubory.

Další krok:
- Míla vytvoří fine-grained token omezený na inbox; potom se token doplní pouze
  lokálně, zkratka se importuje a nasazení Cockpitu se potvrdí samostatně.

Navrhované další kroky:
- Provozně ověřit právě dva scénáře: bdící Mac a spící Mac s následným
  probuzením. Teprve potom označit mobilní fallback za hotový.

Technický důkaz:
- Syntetický pilot: právě jeden lokální záznam a uzavřená GitHub Issue.
- Shortcuts validace prošla a podepsaný výstup má 25 822 bajtů.
- Plná Cockpit Quality Gate: 1485/1485 testů, 317,8 s, OK.
- Změna zatím není nasazená ani pushnutá.

### 2026-08-30 14:13 CEST – GitHub fallback je živý v Cockpitu

Hotovo:
- Produkční token je pouze v ignorovaném `.env` a má ověřený přístup právě k
  jednomu soukromému inboxu s Issues read/write.
- Soukromá podepsaná zkratka má nakonfigurovaný GitHub inbox i Tailscale
  endpoint bez ručního vkládání tokenu při importu.
- Cockpit hotfix `20742e9` načítá lokální `.env` při startu bez přepsání hodnot
  z launchd a je serverově nasazený.

Rozhodnutí:
- Token se nyní ponechá; při budoucím citlivějším obsahu se vymění.
- Architektura zůstává dvoucestná: GitHub write-ahead a přímý Tailscale pokus.

Další krok:
- Míla provede jeden neškodný iPhone test s bdícím Macem; potom samostatně test
  se spícím Macem a převzetím po probuzení.

Navrhované další kroky:
- Po obou testech uzavřít provozní milník jen tehdy, pokud nevznikne duplicita a
  GitHub Issue zůstane otevřená pouze po dobu nedostupnosti Macu.

Technický důkaz:
- Cílené testy hotfixu 21/21 a plná Cockpit Quality Gate 1487/1487 prošly.
- Deployment účtenka potvrdila nový proces, workstream `project-cockpit` a smoke
  5/5; živá GitHub synchronizace hlásí `configured=true`, nula chyb a nula
  čekajících Issues.

### 2026-08-30 14:28 CEST – Oprava URL vstupů po prvním iPhone testu

Hotovo:
- První iPhone test bezpečně skončil před zápisem, protože akce Načíst obsah URL
  viděla prázdný vstup.
- Obě URL proměnné jsou opravené na iOS-kompatibilní tokenizovaný textový vstup.
- Opravená soukromá varianta je validovaná a podepsaná pod nekolidujícím názvem
  `Samantha – důležité připomenutí 2`.

Rozhodnutí:
- Chybný pokus se neopakuje automaticky. Stav zůstal jednoznačný: žádná nová
  lokální položka ani čekající GitHub Issue.

Další krok:
- Importovat opravenou variantu a provést nový neškodný test s bdícím Macem.

Navrhované další kroky:
- Po přesně korelovaném úspěchu samostatně ověřit fallback se spícím Macem.

Technický důkaz:
- Živý stav po chybě: 4 otevřená lokální připomenutí, GitHub pending 0,
  synchronizační chyby 0.
- Builder testy 4/4, validátor zdroje i soukromé kopie OK a plná Cockpit Quality
  Gate 1488/1488; podepsaný výstup 26 706 bajtů, režim `0600`.

### 2026-08-30 16:04 CEST – Fail-closed ochrana proti opakovanému delivery_id

Hotovo:
- Bdící test přes Issue `#2` prošel přesně jednou přímou cestou.
- Spánkový test odhalil, že varianta `2` při novém textu znovu použila staré
  `delivery_id`; nový text proto nebyl lokálně uložen a zůstal jen v uzavřené
  testovací Issue `#3`.
- Varianta `3` používá časové ID s milisekundami a je validovaná a podepsaná.
- Backend při kolizi stejného ID s jiným textem nově ponechá stav nejednoznačný
  a Issue otevřenou místo tichého uzavření jako duplicity.

Rozhodnutí:
- Issue `#3` se nepočítá jako úspěšný fallback test.
- Automatické opakování nebo obnovení jejího textu se neprovádí.

Další krok:
- Po zelené plné bráně vytvořit checkpoint; nasazení backendu a import varianty
  `3` zůstávají samostatnými kroky před retestem.

Navrhované další kroky:
- Ověřit nejprve dvě různá ID při dvou bdících bězích a potom skutečný fallback
  při nedostupném Macu.

Technický důkaz:
- Issues `#2` a `#3`: stejné ID, rozdílný text; přesná lokální shoda pouze jedna.
- Cílené testy 26/26 a iOS 27 validace zdroje i soukromé varianty `3` prošly.
- Plná Cockpit Quality Gate prošla 1491/1491 testy.

### 2026-08-30 16:52 CEST – Kanonické datumové výstupy pro variantu 4

Hotovo:
- Fail-closed backend je nasazený na `04e7763` a živý serverový smoke prošel
  5/5 lokálně i přes tailnet.
- Bdící běh varianty `3` vytvořil nový přímý záznam 45, ale odeslal jen
  `delivery_id` `samantha-`; nelze jej použít jako důkaz jedinečného ID.
- Zkratka nyní odkazuje na kanonické Apple výstupy `Date` a `Formatted Date`.
  Nakonfigurovaná varianta `4` je validovaná a podepsaná mimo git.

Rozhodnutí:
- Spánkový test zůstává pozastavený, dokud varianta `4` při bdícím Macu
  neprokáže celé nové časové ID. Záznam 45 se automaticky neopakuje ani nemaže.

Další krok:
- Importovat variantu `4`, provést jeden bdící test a přesně ověřit nový
  lokální záznam a jeho celé `delivery_id`.

Navrhované další kroky:
- Až potom udělat jeden test se spícím Macem a ověřit převzetí GitHub Issue
  právě jednou po probuzení.

Technický důkaz:
- Cílené testy 26/26, iOS 27 validace zdroje i private varianty `4` a plná
  Cockpit Quality Gate 1491/1491 prošly; podepsaný soubor má režim `0600`.

### 2026-08-30 18:00 CEST – Přímá CurrentDate magic variable ve variantě 5

Hotovo:
- Varianta `4` při bdícím běhu znovu vytvořila jen ID `samantha-`; Issue `#5`
  zůstala díky fail-closed backendu otevřená a lokální index se nezměnil.
- Varianta `5` odstranila akce Date a Format Date a vkládá formátovanou
  `CurrentDate` přímo do textu ID.
- Jednotkové testy stavu připomenutí jsou izolované od živé GitHub konfigurace.

Rozhodnutí:
- Issue `#5` se bez samostatného rozhodnutí nemění ani neopakuje. Varianty `3`
  a `4` se dále netestují.

Další krok:
- Importovat variantu `5` a při bdícím Macu ověřit právě jedno celé nové ID.

Navrhované další kroky:
- Spánkový test povolit až po přesné korelaci bdícího běhu varianty `5`.

Technický důkaz:
- Cílené testy 28/28, iOS 27 validace a podepsání varianty `5` prošly.
- Po opravě testovací izolace prošla plná Cockpit Quality Gate 1491/1491.

### 2026-08-30 21:35 CEST – Ověřený fallback připomínek zkopírovaný pro Quick Notes

Hotovo:
- Dvoucestné připomínky jsou provozně ověřené při bdícím i spícím Macu.
- Quick Notes mají lokálně připravený samostatný GitHub write-ahead, přímý
  Tailscale POST a fail-closed korelaci podle `delivery_id`.
- Aktivní QN cesta nepoužívá iCloud a secret-free zkratka je validovaná i
  podepsaná jako zástupná varianta mimo git.

Rozhodnutí:
- QN používají pouze GitHub a Tailscale, bez třetí cesty.
- QN dostanou vlastní soukromý repozitář a vlastní fine-grained token pouze s
  `Issues: Read and write`; token připomenutí zůstává beze změny.
- GitHub Issue se zavře až po potvrzeném lokálním zápisu. Konflikt stejného ID
  s jiným textem zůstane otevřený a nesmí se automaticky opakovat.

Další krok:
- Založit soukromý QN inbox, vytvořit omezený token a bez výpisu jej vložit do
  ignorovaného `.env` a soukromé podepsané zkratky.

Navrhované další kroky:
- Po samostatném potvrzení nasadit QN backend a udělat nejprve jeden bdící,
  potom jeden spánkový syntetický test s přesnou korelací.

Technický důkaz:
- Připomínky: záznam 46 / Issue `#6` bdící; záznam 47 / Issue `#7` vytvořená
  při spánku a po probuzení právě jednou převzatá a uzavřená.
- QN testy: cíleně 301/301, plná Cockpit Quality Gate 1506/1506.
- iOS 27 validace a podpis zástupné zkratky prošly; soubor má 25 724 bajtů a
  režim `0600`.


### 2026-09-10 08:47 CEST – Přehled a ukončení terminálových relací

Hotovo:
- Servis obsahuje přehled skutečných terminálových procesů Codexu: TTY, PID, začátek a délka běhu, ochrana a ověřený projekt.
- Běžné ukončení vyžaduje potvrzení konkrétní identity. Vynucené ukončení je dostupné až po předchozím pokusu a dalším potvrzení.
- Startovací report už nezaměňuje screen, shell ani podpůrný code-mode proces za samostatnou konverzaci.

Rozhodnutí:
- Před signálem se znovu ověřuje proces, čas startu, vlastník, spustitelný soubor, projekt a ochrana. Služby a předci správce jsou chránění; plné argumenty procesu se do UI neposílají.
- Projekt z příkazu `-C` / `--cd` se zohledňuje, protože OS cwd může zůstat domovským adresářem.
- Ukončuje se pouze zvolený Codex; stáří neznamená zaseknutí. Guard rozpracovaných souborů se neobchází.

Další krok:
- Commit a uživatelem požadovaný push, řízený restart Cockpitu a živá kontrola Human–Adam.

Navrhované další kroky:
- Při příštím skutečném zaseknutí použít Servis → Běžící relace a potvrdit konkrétní TTY/PID.

Technický důkaz:
- Plná Cockpit Quality Gate 1540/1540, cílená sada 45/45, rychlá statická brána a diff kontrola prošly.
- Edge test přes skutečné HTTP cesty: zrušení potvrzení zachovalo proces, SIGTERM ukončil běžnou testovací relaci a až další potvrzení SIGKILL ukončilo nereagující testovací relaci; 0 JS chyb.
- Testovací důkazy jsou mimo git v `data/private/codex_sessions_smoke_20260910/`. Reálná aktuální relace a služby zůstaly běžet.


### 2026-09-10 08:51 CEST – Živé nasazení a čistý stav pro Human–Adam

Hotovo:
- Funkční commit `6907de35e4ce` i předchozí připravený commit byly odeslané na GitHub. Přehled relací a tlačítka jsou dostupné v živém Cockpitu.
- Human–Adam i Knihovna jsou čisté a zarovnané; runtime odpovídá, žádný tah neběží a semafor je volný. Startovací guard povoluje další téma.
- Původní `attention_required` zmizelo po uložení změn; šlo o průběžný nečistý zdroj, nikoliv zaseknutou relaci. Vybraný Linux rozhovor je zachovaný.

Rozhodnutí:
- Uklízelo se uložením práce a bezpečným zarovnáním čistých profilů. Žádná reálná terminálová relace ani soukromá data se nemazala; zůstává pouze naše aktuální CLI relace.
- Tento závěrečný zápis je pouze dokumentace; aplikační kód se od úspěšné plné brány nemění.

Další krok:
- Po závěrečném uložení tohoto zápisu lze pokračovat vývojem Human–Adam; při problému použít Servis → Běžící relace.

Navrhované další kroky:
- Dřívější otevřenou konfiguraci Quick Notes řešit samostatně; nebyla součástí této opravy.

Technický důkaz:
- Plná brána 1540/1540; při nasazení samostatná rychlá brána a serverové smoke 5/5.
- První ověřený restart: PID 24557 → 63335, otisk `e0541dcc9782856d`; serverová účtenka `state=deployed`, `workstream_id=project-cockpit`.
- Živé GET potvrdilo panel, jeho HTTP ovládání a jediný CLI proces; žádný cizí proces nebyl ukončován. Soukromý redigovaný důkaz je v `data/private/codex_sessions_smoke_20260910/live_receipt.json`.
- Obecný health check nemá kritické varování; dříve připomenutá starší záloha se tímto krokem nemění.


### 2026-09-12 08:28 CEST – Přehled screenů a potvrzované uzavření

Hotovo:
- Servis → Běžící relace nově zobrazuje také screeny, jejich stav připojení, stáří a počet procesů uvnitř.
- Běžné uzavření používá přesnou identitu screenu; při neúspěchu lze po dalším potvrzení vynutit ukončení samotného procesu screenu.

Rozhodnutí:
- Screen s běžícím Codexem, chráněným procesem nebo správcem je chráněný. Nejprve se ukončí příslušný Codex.
- Ověřuje se vlastník, spustitelný soubor, projektový adresář i aktuální složení procesů uvnitř. Změna od náhledu požadavek odmítne.
- Riziko: uzavření může přerušit práci v terminálových oknech; po vynucení mohou vnitřní procesy zůstat běžet. UI oba dopady výslovně uvádí.

Další krok:
- Dokončit plnou testovací bránu nad finální verzí, potom provést požadovaný push, řízené nasazení a živé ověření.

Navrhované další kroky:
- Při příštím zaseknutí použít přehled a konkrétní potvrzení; samotné stáří není důkaz zaseknutí.

Technický důkaz:
- Cílené testy screenů a Codex relací 28/28. Skutečný prohlížečový test ověřil zrušení potvrzení, uzavření vlastního testovacího screenu, ochranu aktuálního screenu, mobilní šířku bez přetékání a 0 JS chyb. Plná brána první verze prošla 1553/1553; finální kontrola je součástí odeslání balíčku. Systémový macOS login obal je povolený jen pro ověřeného vlastníka screenu; jiné root procesy zůstávají chráněné.


### 2026-09-12 08:45 CEST – Screeny nasazené a živě ověřené

Hotovo:
- Přehled a potvrzované uzavření screenů jsou dostupné v živém Cockpitu. Aktuální screen s Codexem je chráněný a UI vysvětluje další krok.
- Historický auditní report je uložený; startovací guard již nehlásí nesledovaný soubor.

Rozhodnutí:
- Ověřený rozsah zůstává u konkrétního screenu. Soubory se nemažou a vnitřní procesy se hromadně neukončují.
- Riziko přerušení práce a případného přežití vnitřních procesů zůstává uvedené v aktuálním souhrnu; běžné uzavření ani vynucení se automaticky neopakují.

Další krok:
- Používat Servis → Běžící relace → Screeny. Při obsazeném screenu nejprve ukončit jeho Codex.

Navrhované další kroky:
- Další změny až podle konkrétní zkušenosti při běžném použití.

Technický důkaz:
- Cíleně 28/28, finální plná brána 1554/1554. Prohlížeč: zrušení potvrzení zachovalo vlastní testovací screen, potvrzení ho uzavřelo; současný screen chráněný; mobil bez přetékání; 0 JS chyb.
- Funkční commit 4aa85ca1 odeslaný na GitHub. První živé nasazení: nový PID 9574, otisk 6bc95209fbd6828c, stav deployed a smoke 5/5. Živé GET potvrdilo nový panel i chráněný screen.
- Soukromé technické účtenky jsou v data/private/screen_sessions_smoke_20260912/; závěrečná dokumentace nemění aplikační kód.


### 2026-09-13 12:45 CEST — Obnovení screenu ve VS Code

Hotovo:
- Lokální tlačítko obnoví konkrétní screen do terminálu VS Code na Macu; podporuje běžícího Codexe i potvrzené převzetí připojení.
- Místní doplněk je sestavený bez npm závislostí a nainstalovaný; obsah je verzovaný v `tools/vscode-screen-recovery/`.

Rozhodnutí:
- Míla schválil začít obnovou screenu. Zachovat běžící práci a nepřidávat obnovu samostatných Codex rozhovorů.
- Obnovení je oddělené od uzavření; služby a cizí procesy zůstávají chráněné. Krátkodobé předání se při nejistotě automaticky neopakuje.

Další krok:
- Samostatně potvrdit nasazení Cockpitu a projít první obnovu v běžném okně VS Code.

Navrhované další kroky:
- Případnou obnovu terminálu bez screenu řešit až jako samostatný další rozsah.

Technický důkaz:
- 11 cílených Python testů, 5 JS testů včetně zrušení potvrzení a správného cílení UI. Skutečné připojení v terminálu VS Code zachovalo screen i původní procesy.
- Nativní test přesných argumentů `screen -d -r` potvrdil převzetí připojení: původní testovací terminál oznámil `remote detached`, nový zůstal aktivní.
- Plná Cockpit brána prošla 1 640/1 640 testy. Vizuální kontrola skutečné stránky a první systémové potvrzení zůstávají otevřené; Browser native bridge nebyl dostupný.
- Žádný push ani nasazení Cockpitu. Běžící uživatelské relace nebyly při testech ukončeny; vlastní testovací screeny skončily časovým limitem.

### 2026-09-13 13:18 CEST — Nasazená obnova screenu ve VS Code

Hotovo:
- Běžící Cockpit nabízí obnovu existujícího screenu do VS Code na Macu. Kód obnovy i předchozí lokální prototyp ToBeToHave jsou odeslané na GitHub.

Rozhodnutí:
- Míla výslovně schválil push a nasazení Cockpitu. Nasazení je svázané s kanonickým proudem `project-cockpit`.

Další krok:
- V Servisu projít první obnovu v běžném okně VS Code a případné systémové potvrzení.

Navrhované další kroky:
- Obnova terminálů bez screenu zůstává samostatným případným rozšířením.

Technický důkaz:
- Publikační plná brána: 1 640/1 640 testů. GitHub převzal oba připravené commity včetně `ea13d3d6`.
- Řízené nasazení `ea13d3d6`: `state=deployed`, code stamp `e2ac789cc2a51926`, nový PID 45183; provozní smoke 5/5. Živá stránka obsahuje tlačítko i endpoint obnovy a API screenů vrací oprávnění k připojení.
- První uživatelské potvrzení a skutečná vizuální kontrola zůstávají otevřené; úspěšné předání požadavku samo neprokazuje připojení. Předchozí skutečný test terminálu VS Code zachoval screen i jeho procesy.

### 2026-09-13 20:48 CEST — Navázání na architektonický audit a dokumentový frontend

Hotovo:
- Aktualizovaná TXT roadmapa ukazuje, co z modernizace už vzniklo a kde pokračovat. Původní audit zůstal dohledatelný jako historie.
- Přehled „Dokumenty k vyřešení“ má samostatný frontendový modul s předanými závislostmi; hlavní soubor zkrácen o 121 řádků.

Rozhodnutí:
- Míla schválil aktualizaci auditu a pokračování malým řezem. Zachovat chování, URL, potvrzování a soukromé hranice; nerozšiřovat změnu na celý dokumentový systém.

Další krok:
- Samostatně schválit push/nasazení lokálně ověřeného řezu a provést živou přejímku.

Navrhované další kroky:
- Při další etapě zmapovat read-only hledání/čtečku a její vazby.
- Změřit nejdražší testovací skupiny; plnou release bránu zachovat.
- Dokončit společnou Mac/iPhone přejímku pěti původních auditních scénářů.

Technický důkaz:
- Těla čtyř původních funkcí jsou byte-identická; HTML/CSS nezměněné. Hash celé sestavené stránky změněn po kontrole samotného přesunu a nových předaných závislostí.
- 29 cílených Python testů, včetně 5 Node kontraktů. Browser před/po: stejný DOM a POST payload pro přesně vybraný syntetický dokument, desktop/mobilní viewport, žádné JS chyby.
- Plná brána: 1641/1641 prošlo; unit část 462.2 s. Žádný push ani nasazení tohoto řezu.

### 2026-09-13 21:18 CEST — Dokumentový modul nasazen a systémový audit uložen

Hotovo:
- Cockpit používá oddělený modul „Dokumenty k vyřešení“ se zachovaným ovládáním. Řízený restart a všech pět provozních kontrol prošly.
- Dokončený systémový audit z Cockpitu je uložen jako historický snapshot; cesta k externí záloze je redigovaná.

Rozhodnutí:
- Míla výslovně schválil push, nasazení a zahrnutí dokončeného auditního reportu. Zápis neslibuje novou implementaci dalších architektonických řezů.

Další krok:
- Při běžném použití zkontrolovat dokumentový panel na Macu/iPhonu; skutečné soukromé dokumenty nebyly součástí automatického UI testu.

Navrhované další kroky:
- Zmapovat read-only hledání/čtečku a vazby na metadata, lifecycle a tisk.
- Změřit nejdražší testovací skupiny a dokončit původní společnou přejímku pěti scénářů.

Technický důkaz:
- Funkční commit `b565d5d6` a auditní `63c2a6d3` pushnuté; řízené nasazení `63c2a6d37955` má `state=deployed`, nový proces potvrzen, stamp `dca8e8f41f3480c0`, smoke 5/5.
- HTTP stránka je shodná s aktuálně sestaveným HTML a obsahuje nový dokumentový modul. Plná brána funkčního řezu 1641/1641; následná statická a nasazovací rychlá brána prošly.
- První pokus zastavil souběžně vytvořený report v nečistém Gitu; po jeho schváleném uložení blokátor odstraněn. Závěrečný dokumentační commit podléhá stejnému řízenému nasazení; autoritou přesného headu je živý deployment receipt.
- Omezení: uživatelská přejímka skutečného dokumentového toku na Macu/iPhonu zůstává otevřená. Report upozorňuje na zálohu z 5. 9.; záloha nebyla tímto krokem spouštěna.

### 2026-09-13 22:00 CEST — Hledání dokumentů odděleno od hlavního frontendu

Hotovo:
- Hledání a výsledkové karty mají samostatný modul. Zachované ovládání i rozdíl mezi dokumentem a nákupním PDF.
- Průzkum oddělil načítání/vykreslování od akcí a zmapoval čtečku sdílenou s případy, připomínkami a e-mailovým zpracováním.

Rozhodnutí:
- Míla schválil přesný návrh a lokální vývoj. Do modulu přesunout pouze dvě funkce, předat závislosti a vystavit pouze hledání. Zapisující obsluhy, serverovou čtečku, HTML/CSS a backend zachovat.

Další krok:
- Samostatně schválit push/nasazení tohoto řezu; pak běžná uživatelská přejímka.

Navrhované další kroky:
- Oddělení stránek čtečky připravit jako další samostatný strukturální krok.
- Navazující audit a úpravu UI řešit po strukturální etapě; v UI prověřit chybějící stránkování a Janiččino otevření zavřeného panelu.
- Záloha odložena Mílou na 14. 9. pro nedostupný disk; Santiago zatím bez založení projektu.

Technický důkaz:
- 49 cílených Python testů (32 frontend/gate/search + 17 stávajících testů čtečky, vyhledávání a navazujících akcí), včetně spuštění 8 nových Node kontraktů, vše OK.
- Před/po browser 1440/390 px: shodné výsledkové DOM a přesné obsluhované reference/payloady, správné zrušení tisku i obnovení hledání po lifecycle/stavu; nulové JS chyby. Všechna API v testu nahrazená, včetně stávajícího startup intake monitoru; žádný reálný tisk ani práce se soukromými dokumenty.
- Dvě původní funkce přenesené doslova (142 řádků); ostatní `app.js` po odečtení wiring bloku shodný, HTML/CSS shodné. App 7196 → 7063 řádků, nový modul 159. Hash celé složené stránky aktualizován až po této kontrole.
- Push ani nasazení nového řezu neprovedeny. Neřeší stránkování, paralelní dotazy ani pozdější grafické změny; plná brána předchozího řezu se nevydává za současnou.

### 2026-09-13 22:15 CEST — Generování obou čteček odděleno ze serveru

Hotovo:
- Dokumentová i nákupní čtečka mají samostatný modul pro generování stránky. Jejich vzhled, otevření, návraty a tisk zůstávají zachované.
- `cockpit.py` je kratší o 176 řádků; souborové resolvery, HTTP odpovědi a tiskové endpointy zůstávají na původním místě.

Rozhodnutí:
- Míla schválil další lokální commit a odložení společného push/nasazení. Přenést obě funkce doslova a zachovat jejich původní importovatelné názvy přes `cockpit.py`.

Další krok:
- Na samostatný pokyn společně pushnout a nasadit hledání i čtečky; do té doby čistý main napřed neblokuje další téma.

Navrhované další kroky:
- Podle roadmapy změřit nákladné testovací skupiny a dokončit společnou Mac/iPhone přejímku.
- Navazující audit a UI řešit odděleně; k dřívějším dvěma UI nálezům přibývá stávající návrat nákupní čtečky bez fallbacku při chybějícím openeru. Zachované chování, zde bez opravy.

Technický důkaz:
- 40 cílených Python testů (28 frontend/gate + 12 čtečka/soubory/tisk/URL), včetně 11 nových Node testů nad JS skutečně vygenerované dokumentové a nákupní stránky, vše OK. Testy používají syntetické reference a nahrazené transporty.
- Byte shoda šesti variant HTML před/po (PDF, obrázek, prázdné vstupy, escapovaný název/URL, nákup a prázdný nákup). Těla obou funkcí a ostatní cockpit.py po odečtení importu shodné; žádné změny frontendových fingerprintů.
- `cockpit.py` 11068 → 10892 řádků, nový `cockpit_document_readers.py` 191. Čistý renderer s importy pouze ze standardní knihovny; serverový code stamp automaticky zahrnuje všechny app/*.py moduly.
- Jde o běžný přesun bez změny tiskové/persistenční logiky: cílené testy a statická brána, bez nového běhu plné brány a bez reálného tisku. Starší plná brána se nevydává za aktuální. Nový push/nasazení neprovedeny.

### 2026-09-13 22:42 CEST — Změřené náklady celé testovací brány

Hotovo:
- Volitelné měření ukazuje časy jednotlivých testů a součty podle modulů. Výchozí brána i všechny její kontroly zachované.
- Jedna plná brána 1649/1649 prošla. Čtyři Git/workspace skupiny: 88 testů, 313,32 s (73,5 % času); běh celé unittest sady 426,38 s.

Rozhodnutí:
- Míla schválil třetí lokální commit s měřením, jedním plným během a návrhem zrychlení. Žádné vyřazení testů, paralelizace ani obcházení release brány.

Další krok:
- Pro případný optimalizační pilot rozdělit dva nejpomalejší deploy testy na cenu přípravy a Git operací; až podle toho upravit izolované testovací prostředí.

Navrhované další kroky:
- Společný push/nasazení tří lokálních kroků až na samostatný pokyn; čistý main napřed neblokuje další téma.
- Podle roadmapy dokončit společnou Mac/iPhone přejímku a potom navazující audit/UI.

Technický důkaz:
- Přepínač `--unit-test-timings PATH`, bezpečný JSON a report `cockpit_test_timings_2026_09_13.md`. 18 cílených testů, poté jedna plná brána 1649/1649, unit 426,384 s, podproces 429,7 s, importy 2,773 s. Žádné selhání ani skip.
- Měřený test zahrnuje vlastní setUp/tearDown; ostatní společná příprava a režie explicitně zvlášť (0,071 s). Stejný manifest/pořadí, výsledky i návratové kódy.
- Staticky potvrzené skutečné lokální Git repozitáře v pomalých testech a nahrazená gate/smoke. Podíl přípravy versus jednotlivých Git operací zatím není změřený; zrychlení se ještě neslibuje.
- Kód/plná brána ověřené nad lokálním základem f1b41dc5 plus tento krok; následně pouze projektový zápis a statická kontrola. Push/nasazení zůstávají odložené.


### 2026-09-13 23:05 CEST — Jednodušší příprava testů nasazení

Hotovo:
- Příprava integračních testů nasazení potřebuje o 34 Git procesů méně; v pilotu klesla přibližně ze 3,7–4,7 na 2,3–2,5 sekundy.
- Testy si nadále vytvářejí vlastní skutečné repozitáře. Nový regresní test ověřuje jejich čistý výchozí stav a vzájemnou nezávislost.

Rozhodnutí:
- Míla schválil další lokální krok. Podle měření přesunuta konfigurace syntetické brány před vytvoření kopií; produkční kontroly a vlastní testové scénáře zachované.

Další krok:
- Vybrat další strukturální řez podle konkrétní HTTP/doménové vazby v roadmapě.

Navrhované další kroky:
- Společný push/nasazení čtyř lokálních kroků na samostatný pokyn.
- Dokončit společnou Mac/iPhone přejímku a navázat auditem/UI.

Technický důkaz:
- Osm úspěšných měřených běhů dvou původních testů; příprava 87 → 53 Git procesů, počty ve vlastních scénářích stejné. Report `cockpit_deploy_fixture_pilot_2026_09_13.md` a bezpečný JSON.
- Samostatný regresní test izolace prošel. Plná brána po změně 1650/1650 prošla; unit 455,34 s, deploy skupina 18 testů / 84,49 s.
- Dva vzorky každé varianty nejsou garantovaný benchmark; skutečná úspora celé brány závisí i na ostatních testech a zátěži. Produkční kód, manifest, timeouty a release brány beze změny; push/nasazení odložené.


### 2026-09-13 23:50 CEST — Rychlejší spouštění Gitu bez škrtání testů

Hotovo:
- Správa pracovních kopií na Macu používá přímo systémem vybraný Apple Git; při každém dotazu odpadá opakované spouštění přes systémový launcher.
- Stejných 1655/1655 testů prošlo před i po; unittest 453,73 → 340,30 s, úspora 113,43 s (25,0 %).

Rozhodnutí:
- Míla požádal o další zrychlení a posouzení potřebnosti celé sady. Zachovat kontroly a skutečné Git operace; pro běžný vývoj používat existující cílené sady. Žádné vyřazení testů bez doložení nadbytečnosti.

Další krok:
- Pokračovat strukturálním řezem podle HTTP/doménové vazby s odpovídající cílenou sadou.

Navrhované další kroky:
- Společný push/nasazení pěti lokálních kroků na samostatný pokyn.
- Dokončit společnou Mac/iPhone přejímku a navázat auditem/UI.
- Případné sémantické duplicity testů auditovat po jednotlivých doménách.

Technický důkaz:
- Sedm cílených testů prošlo; fallback při chybě/nedostupné cestě/timeoutu a mimo Mac. AST potvrzuje zachování původní workspace logiky kromě dvou executable pozic.
- Stejných 1655/1655 testů prošlo před i po; unittest 453,73 → 340,30 s, úspora 113,43 s (25,0 %).
- Stejný manifest, testový kód i verze Gitu. Baseline v diagnostickém procesu použil původní launcher, nový běh kanonickou plnou bránu. Report `cockpit_git_launcher_2026_09_13.md` + bezpečný JSON.
- Jeden pár měření není záruka jiného stroje; na Linuxu zůstává původní cesta. Po změně zvoleného Xcode je třeba restart. Nový kód není nasazený a živé zrychlení Cockpitu se netvrdí.


### 2026-09-14 00:00 CEST — Večerní dodání a ranní navázání

Hotovo:
- Funkční balík všech pěti lokálních kroků `21b73cbf` je ověřeně nasazený: hledání, čtečky, měření a obě optimalizace brány.
- Po restartu prošel smoke 5/5 a bylo obnovené připojení Knihovny. Obě pracovní kopie čisté a zarovnané, žádný probíhající tah ani nejisté doručení.
- Závěrečný souhrn a ranní připomenutí jsou součástí tohoto dokumentačního commitu.

Rozhodnutí:
- Míla výslovně schválil push, nasazení a úplné uzavření večera. Ráno pokračovat zrychlením brány, bez dnešního dalšího vývoje.

Další krok:
- Ráno 14. 9. změřit zbývající volání systémového Git launcheru mimo společný workspace helper a vybrat další zrychlení při zachování celé sady.

Navrhované další kroky:
- Zhodnotit cílené vývojové sady a sémantické duplicity po jednotlivých doménách; plnou rizikovou/release kontrolu zachovat.
- Po optimalizaci navázat společnou Mac/iPhone přejímkou a auditem/UI podle roadmapy.

Technický důkaz:
- Funkční nasazení `21b73cbfd4f2`, code stamp `16520ea0d29e3ad1`, nový proces a smoke 5/5; účtenka `2026-09-13T21:56:48+00:00`.
- Redigovaný live audit `2026-09-13T21:58:23+00:00`: deployment `verified_current`, workspaces `aligned_clean` 2/2, runtime `connected`, `turn_busy=false`, bez nejistého doručení. V tomto okamžiku ještě lokální dávka čekala na finální push.
- Srovnávací plné sady 1655/1655, 453,73 → 340,30 s. Dávkový push nad finálním headem provede vlastní povinnou plnou bránu; následné zarovnání nasazení a finální čistotu dokládá živý audit. Tento zápis se nevydává za budoucí GitHub účtenku.

### 2026-09-14 09:10 CEST — Další úspora díky společnému spouštění Gitu

Hotovo:
- Další lokální zrychlení celé testovací sady. Stejných 1656/1656 testů prošlo před i po; 307,14 → 261,43 s, úspora 45,71 s (14,88 % proti dnešnímu výchozímu stavu).
- Testy používají skutečné oddělené repozitáře a zachované operace; přibyla ochrana společného Git modulu plnou bránou.

Rozhodnutí:
- Na Mílův pokyn pokračovat v hledání úspor; sdílet již ověřený výběr Apple Git mezi navazujícími operacemi a společnou testovou přípravou. Zachovat kontroly a původní testy.

Další krok:
- Na samostatný pokyn zahrnout lokální krok do dávkového push/nasazení; další optimalizaci vybírat podle nového měření Git skupin.

Navrhované další kroky:
- Případné další zrychlení nejdřív změřit v nejdražších Git scénářích; nesčítat procenta oddělených měření.
- Pokračovat společnou přejímkou a strukturálními řezy/auditem/UI podle roadmapy.

Technický důkaz:
- Plná kanonická brána prošla, 1656/1656 před i po. Stejné počty po modulech, manifest i Git verze. Report `cockpit_shared_git_2026_09_14.md` + JSON.
- AST: původní resolver a workspace logika zachované; v pěti dalších produkčních modulech jen executable/import a nový gate prefix. Fallback scénáře prošly v obou plných bězích.
- Jeden pár měření na tomto Macu. Nový krok je pouze lokální; poslední nasazený základ `e7723c9a` potvrzen read-only auditem, účtenka a smoke 5/5. Nový push/nasazení se netvrdí.

### 2026-09-14 09:27 CEST — Dodání další optimalizace Gitu

Hotovo:
- Další optimalizace funkčně nasazená, nový proces a smoke 5/5. Dokumentace doplněná pro uzavření společného balíčku.

Rozhodnutí:
- Míla výslovně schválil c+p+n; odeslat připravenou změnu včetně tohoto redigovaného zápisu a ověřit finální nasazení.

Další krok:
- Společná Mac/iPhone přejímka a navazující strukturální řez podle roadmapy.

Navrhované další kroky:
- Další případné zrychlení měřit podle nových Git skupin; pokračovat auditem/UI.

Technický důkaz:
- Funkční `9b306b3d`, code stamp `06880920474429e4`, nový proces, smoke 5/5, účtenka `2026-09-14T07:25:27+00:00`.
- Předchozí plná lokální brána 1656/1656; srovnání 307,14 → 261,43 s. Povinná publikační brána nad konečným commitem běží při dávkovém pushi; její výsledek a finální GitHub/runtime head nejsou předjímány tímto zápisem.

### 2026-09-14 10:10 CEST — Samostatná obsluha čtení dokumentů

Hotovo:
- Dokumentové čtecí HTTP rozhraní má vlastní modul; hlavní server je menší a doména samostatně ověřitelná. Sedm cest a čtyři obsluhy přesunuté při zachování odpovědí.

Rozhodnutí:
- Míla schválil navržený malý strukturální řez. Přístupové kontroly, stávající resolvery a společné ošetření chyb zachovat; dokončit lokálním commitem.

Další krok:
- Samostatně vydat řez a dokončit společnou Mac/iPhone přejímku čteček.

Navrhované další kroky:
- Pokračovat navazujícím auditem/UI a dalším řezem podle konkrétní doménové vazby.

Technický důkaz:
- 61/61 HTTP kontraktů shodných před/po (bez Date/Server); syntetická data, včetně symlinků a vnějších cest. 35 cílených testů; plná brána 1665/1665, unit 252.042 s.
- AST: přesunutá logika a zbytek `cockpit.py` shodné po explicitním předání závislostí. Nový modul v kompilaci, CI filtrech a povinné plné bráně. Report `cockpit_document_routes_2026_09_14.md` + JSON.
- Lokální krok bez nového push/nasazení. `OwlSpeech.csv` a souběžný `8db5cd81` zůstávají mimo tento řez. Ruční přejímka a známé UI nálezy zůstávají otevřené.

### 2026-09-14 10:39 CEST — Samostatná čtecí část e-mailového archivu

Hotovo:
- Stránka archivu, seznam/detail a obsluha souborů i příloh mají vlastní HTTP modul. Šest cest a tři obsluhy přesunuté při zachování odpovědí a pravidel příloh.

Rozhodnutí:
- Míla schválil navržené pokračování stejným postupem jako dokumentový řez; dokončit dalším lokálním commitem pro pozdější společné vydání.

Další krok:
- Samostatně vydat oba HTTP řezy a dokončit společnou Mac/iPhone přejímku dokumentů, archivu a příloh.

Navrhované další kroky:
- Navázat auditem/UI a další strukturální řez volit podle konkrétní doménové vazby.

Technický důkaz:
- 53/53 HTTP kontraktů shodných (bez Date/Server), 49 cílených testů a plná brána 1675/1675, unit 231.324 s. Syntetické soubory/EML, ověřená ochrana před traversal/symlinkem a přesné bajty vybrané přílohy.
- AST: šest větví, tři obsluhy a zbytek hlavního souboru zachované. MIME/disposition politika beze změny. CI, kompilace, rizikové gate cesty i inventura frontendových adres aktualizované.
- Report `cockpit_email_archive_routes_2026_09_14.md` + JSON. Nový krok i dokumentový `8ce24999` pouze lokální, bez push/nasazení či ruční přejímky.

### 2026-09-14 10:47 CEST — Vydání dokumentového a archivačního HTTP rozhraní

Hotovo:
- Funkční kód obou řezů nasazen, nový proces a smoke 5/5 ověřeny. Připraven přesný Mac/iPhone test v `reports/cockpit_http_routes_release_2026_09_14.md`.

Rozhodnutí:
- Míla schválil p+n včetně dokončení zápisů. Audit UI proběhne později samostatně.

Další krok:
- Dokončit společný GitHub balíček s tímto zápisem, ověřit CI a finální nasazení; Míla následně provede ruční přejímku.

Navrhované další kroky:
- Po přejímce samostatný audit UI podle AuditCockpit56_2.txt.

Technický důkaz:
- Nasazený funkční head `da9d0bea`, nový proces potvrzen, smoke 5/5, otisk `0461867a886fdf42`, receipt `2026-09-14T08:45:07+00:00`. Vývojová plná brána 1675/1675; HTTP kontrakty 61/61 a 53/53.
- Ruční přejímka otevřená. Push/CI a finální head se ověřují živými registrovanými audity po uzavření balíčku; nejsou předjímány tímto zápisem.

### 2026-09-14 11:09 CEST — Oprava posouvání archivu na Macu

Hotovo:
- Chyba z Mílovy přejímky reprodukovaná a opravená dvěma CSS deklaracemi. Desktopový seznam i dlouhá zpráva se ve skutečném renderovacím enginu posouvají; mobilní rozložení zachované.

Rozhodnutí:
- Dokončit tuto opravu v návaznosti na schválené p+n. Širší audit UI zůstává samostatný.

Další krok:
- Opravný balíček a řízené nasazení; potom Mílův krátký retest Macu a iPhonu.

Navrhované další kroky:
- Po přejímce samostatný audit UI.

Technický důkaz:
- 160 syntetických zpráv, desktop 1440×900/1024×768 před opravou posun 0, po opravě dosažitelná poslední zpráva a dlouhý detail. Mobil 390×844 před/po shodný. 24 cílených testů, žádné POST či živá soukromá data. Report `cockpit_email_archive_scroll_2026_09_14.md` + JSON.
- Předchozí release 088f725c ověřený včetně CI; tento zápis předchází opravnému push/nasazení. Přímá přejímka opravy na Mílově Macu otevřená.

### 2026-09-14 11:41 CEST — Hluboký UI audit a plán kompaktního řídicího pultu

Hotovo:
- Audit zapsaný na začátek AuditCockpit56_2.txt v2.0: 22 doložených nálezů, rozhodnutí co přesunout/sloučit/zachovat, 11 kroků s přejímkou a aktualizovaný audit struktury. Historie zachovaná.

Rozhodnutí:
- Míla chce přehledné řízení stavů a práce, méně velkých prázdných karet a nepodstatného scrollování. Tento krok je pouze audit a zápis, nikoli implementace. Opravu scrollu 10ec0877 výslovně potvrdil jako funkční.

Další krok:
- Vybrat implementaci U01 (viditelná odezva), U02 (hlavička/návraty), U03 (kompaktní dokumenty); podrobný postup a kritéria jsou v TXT.

Navrhované další kroky:
- U04 stránkování, potom oddělení provozního stavu od běžné práce, jednotná navigace a vizuální přejímka. Funkční rodinné/screen/recovery cesty zachovat.

Technický důkaz:
- Šest browser scénářů s nahrazeným API, žádná živá soukromá data nebo ostré akce. Dva kontrakty adres/registru prošly. Klidný desktop po otevření Dokumentů 1764 px, mobil 3529 px; při naplnění natažené prázdné sousední karty až na 1501 px. Emulace není Safari přejímka.
- Evidence a source otisky: reports/cockpit_ui_audit_2026_09_14.json. Kód aplikace beze změny. Audit neoznačuje DOM existence check za důkaz funkčnosti; návrhy UI dosud neimplementované.

### 2026-09-14 11:53 CEST — U01: viditelný výsledek akcí

Hotovo:
- Společné zprávy jsou dostupné i bez otevření Servisu a nad dialogy. Text zůstane do zavření nebo nové zprávy; chybová či neověřená odpověď společné akce už nemá výchozí „Hotovo“.

Rozhodnutí:
- Míla schválil první vývojový krok. U01 realizován jako malý společný panel; bez změny backendu, potvrzení či payloadů. Push/nasazení nejsou tímto krokem provedené.

Další krok:
- U02: opravit rozměry hlavičky a návraty podle TXT.

Navrhované další kroky:
- U03 kompaktní Dokumenty, U04 stránkování, později sjednocení navigace a vzhledu.

Technický důkaz:
- 15 frontendových testů, statická brána OK. Čtyři izolované browser scénáře: 16 dialogových kontejnerů, pět variant odpovědi, jeden POST na kliknutí, žádné JS chyby. Všechny požadavky syntetické; report `reports/cockpit_ui_u01_2026_09_14.json`.
- Fyzická přejímka Safari/čteček zůstává otevřená. Panel má jednu poslední zprávu, může do zavření překrývat spodní obsah; bez automatického opakování akcí.

### 2026-09-14 14:18 CEST — U02: dostupná hlavička a návraty

Hotovo:
- Tlačítka hlavní lišty se ve zkoušených šířkách neořezávají. Nákupní čtečka se vrací i ze samostatné karty a vysvětlí odmítnuté zavření.
- Blokovaný popup nabízí skutečný odkaz; otevření nové karty zachová práci v Cockpitu. Odkaz je pouze HTTP(S), bez openeru, nová zpráva jej odstraní.

Rozhodnutí:
- Míla schválil další krok U02. Jde o dostupnost navigace, grafický redesign a kompaktní Dokumenty následují samostatně. Bez změny tiskového workflow či backendu.

Další krok:
- U03: hledání nahoře a kompaktní dokumentové karty.

Navrhované další kroky:
- U04 stránkování, později jednotná navigace a grafika podle TXT.

Technický důkaz:
- 15 frontendových testů včetně návratů a tisku; pět izolovaných browser scénářů od 320 do 1440 px. Report `reports/cockpit_ui_u02_2026_09_14.json`.
- Fyzická přejímka Safari po samostatně schváleném nasazení. Cizí nesledovaný adresář zachovaný, změna pouze v konkrétních souborech Cockpitu.
- Doplněné ověření: statická brána prošla, U01 regrese ve čtyřech šířkách (16 dialogů a pět odpovědí v každé) také prošla.

### 2026-09-14 14:44 CEST — U03: kompaktní dokumentová plocha

Hotovo:
- Hledání je nahoře, ověřené nuly mají 43px rozbalovací řádek; skutečná práce a chyby se otevřou. Zdrojové souhrny jsou v detailu. Obecný přehled se při otevření Dokumentů sbalí, hlavní stav a naléhavé prvky zůstávají mimo něj.
- Klidný desktop se ve fixture vejde do jedné obrazovky: 1764→900 px proti auditu. Naplněný desktop 3320→1643 px; mobil 5285→2577 px. Jde o výšku, nikoli čas běhu.

Rozhodnutí:
- Míla schválil U03. Zachované funkční reference, potvrzení, deduplikace i backend; menší zobrazení vzniklo sbalením a rozložením. Publikace/nasazení tímto krokem neprovedené.

Další krok:
- U04: napojit stránkování hledání přes HTTP a UI.

Navrhované další kroky:
- Později sjednocení stavů, navigace a grafiky podle TXT.

Technický důkaz:
- 15 frontendových testů, doplněné dva případy chyby revize; statická brána prošla. Šest syntetických měření a tři behaviorální scénáře: poslední položka klávesnicí, chybové karty, zdroje, revizní reference, zrušená připomínka bez zápisu, case detail, zkrácení, hledání a návrat přehledu.
- `reports/cockpit_ui_u03_2026_09_14.json`. Fyzický Safari Mac/iPhone dosud neověřen; limity backendových seznamů nezměněné. Cizí nesledovaný adresář zachovaný.

### 2026-09-14 15:11 CEST — U04: stránkování dokumentového hledání

Hotovo:
- Dostupné jsou i výsledky za prvními osmi položkami. Předchozí/Další ukazuje rozsah a celkový počet; chybná další stránka neshodí dosavadní výsledek.
- Nový dotaz začíná od první stránky a stará odpověď ho nepřepíše. Návrat ze čtečky zachovává hledání v původním okně, blokovaná čtečka nabídne náhradní odkaz.

Rozhodnutí:
- Míla schválil U04. Napojený existující backend bez změny relevance či deduplikace; nepřidána persistence soukromých dotazů. Push/nasazení neprovedeny.

Další krok:
- U05: jedna prioritní fronta a oddělený provozní stav.

Navrhované další kroky:
- Později jednotná navigace, Servis a grafika podle TXT.

Technický důkaz:
- 27 cílených testů; skutečný HTTP test 23 dokumentů + duplicitní řádek, stránky 8/8/7 a neplatné parametry před poskytovatelem. Čtyři syntetické browser scénáře: více stránek, nulový výsledek, návraty, zablokovaná čtečka, chyba/opakování a opožděná odpověď.
- Plná brána: 1677 testů / 299.260 s, OK. Report `reports/cockpit_ui_u04_2026_09_14.json`.
- Safari přejímka čeká; živý index není zmrazený a reload původního okna hledání resetuje. Cizí nesledovaný adresář zachovaný.

### 2026-09-14 15:25 CEST — U05: jedna fronta a samostatný provozní stav

Hotovo:
- Odstraněné opakované bloky Dnes/Stav/Rychlé akce, zachovaný existující výběr nejvýše tří priorit. Podrobnosti a statistiky patří do Servisu.
- Běžná práce nevyvolává provozní alarm, skutečné problémy i nedostupné zdroje jsou zřetelné. U signálů je čas načtení; úkoly mají zdroj a čas důkazu.

Rozhodnutí:
- Míla schválil U05. Bez nového backendu, persistence či provozních akcí; pouze lokální vývoj, push a nasazení neprovedeny.

Další krok:
- U06: navigace, fokus, návraty; začít jedním reprezentativním dialogem.

Navrhované další kroky:
- Servis a sjednocení grafiky podle TXT; fyzická Safari přejímka po samostatně schváleném nasazení.

Technický důkaz:
- 24 cílených testů (včetně 10 stavových JS scénářů), 10 syntetických browser scénářů a rychlá statická brána OK. Report `reports/cockpit_ui_u05_2026_09_14.json`. Klidný desktop 1440×900 bez scrollu, první mobilní priorita v prvním viewportu; přímý vstup do úkolu/diagnostiky/Human–Adam, výpadek a obnova fronty.
- Plná brána v tomto omezeném frontendovém kroku neopakována; U04 1677 testů je historický důkaz. Zbytková rizika: fyzický Safari netestovaný, čas načtení není záruka čerstvosti zdroje, mobilní stránka dále scrolluje. Cizí nesledovaný adresář zachovaný.

### 2026-09-14 18:36 CEST — U06: navigace a zachování kontextu dialogů

Hotovo:
- Společná správa 16 dialogů; fokus/Tab/Escape podle skutečné vrstvy, pozadí inertní, návrat do původního místa. Pilot Komunikace nejprve ověřen na dvou šířkách.
- Hlavní oblasti mají hash odkazy a označení; pošta/připomenutí patří do Komunikace, projekty/katalog do Servisu. Rodinné zkratky a přístup k Human–Adam zachované.
- Zavření formuláře neznamená zahození: Knihovna a rodinný kalendář zachovávají rozepsanou práci v aktuální kartě. Kolize odezvy s rodinným návratem odstraněna přesunem návratu k hledání.

Rozhodnutí:
- Míla schválil U06. Bez persistence soukromých draftů, změny backendových oprávnění, odchozích akcí, push či nasazení. Původní potvrzení při resetu/editaci jiné položky zachovaná.

Další krok:
- U07: Servis podle účelu, detaily na vyžádání a pravdivé štítky health.

Navrhované další kroky:
- Grafika podle TXT a fyzická Safari/iPhone přejímka po samostatně schváleném nasazení.

Technický důkaz:
- 28 cílených testů včetně stavů dialogů a vazeb DOM; 3 browser scénáře na 320/390/1440 px, v každém 16 dialogů a 6 přímých odkazů/reloadů. Rychlá statická brána prošla. Report `reports/cockpit_ui_u06_2026_09_14.json`. Automatizovaná přejímka zahrnuje vnořený náhled, Recovery, rodinné projekty/hledání a rozepsanou existující editaci.
- Omezení: fyzický Safari/iPhone/VoiceOver neověřený; draft nepřežije potvrzený reload/ukončení; hlavní hash není přesný vnořený stav. Plná brána se u omezené UI změny neopakuje. Cizí nesledovaný adresář zachovaný.

### 2026-09-14 20:03 CEST — Předání U01–U06, U07 až příště

Hotovo:
- Souhrn šesti dokončených UI kroků a jejich důkazů zapsán do AuditCockpit56_2.txt, handoffu a TVBCP.

Rozhodnutí:
- Míla schválil push a nasazení celého čekajícího UI balíčku. U07 výslovně odložený na příští pokračování.

Další krok:
- Po rozhodnutí o nesouvisejícím adresáři dokončit schválené p+n; při příštím vývoji začít U07 (Servis podle účelu).

Navrhované další kroky:
- Po nasazení fyzická Safari/iPhone/VoiceOver přejímka, dále roadmapa TXT. Záloha zůstává odložená.

Technický důkaz:
- Funkční commity končí 2bbdcfc7; poslední lokální U06 přejímka: 28 testů, 16 dialogů na třech šířkách, návraty rodiny a přímé odkazy. Publikace zatím nepotvrzená; nesouvisející nesledované audio podklady zachované mimo commit.

- Závěrečné ověření: 1680/1680 OK (318,932 s), statická brána OK; opraveno zastaralé vymezení funkce v testu. Report `reports/cockpit_ui_release_2026_09_14.md`. Publikace a nasazení nadále čekají na vyřešení nesledovaných podkladů, které zůstaly beze změny.


### 2026-09-14 20:25 CEST — Nasazení U01–U06 a odstranění publikační překážky

Hotovo:
- Funkční head `980aed7a66426665b2e809b097522fba2910dc8c` nasazen a ověřen: nový proces, smoke 5/5 a shoda skutečně podávaného HTML. TXT v2.8 a souhrnný report aktualizované.
- Po Mílově souhlasu přesunuto 35 souborů s audio podklady mimo Git; obsah i oprávnění shodné, SHA-256 ověřeno. Obě publikační brány prošly.

Rozhodnutí:
- Dokončit schválený společný GitHub balíček včetně tohoto zápisu a ověřit finální nasazený head. U07 až příště; dnes jej nezahajovat.

Další krok:
- Při příštím vývoji U07: Servis podle účelu. Fyzická Safari/iPhone/VoiceOver přejímka zatím čeká.

Navrhované další kroky:
- Pokračovat roadmapou TXT; záloha zůstává odložená kvůli nedostupnému disku.

Technický důkaz:
- Receipt `2026-09-14T18:23:41+00:00`, otisk `55373c8c1c4da728`, smoke 5/5. Vývojová plná brána 1680/1680; nasazovací rychlá brána OK. Podrobnosti `reports/cockpit_ui_release_2026_09_14.md`.
- Zápis předchází závěrečnému push; aktuální odeslání a finální head ověřovat živým auditem. Ruční přejímka neproběhla, drafty žijí pouze v aktuální kartě.


### 2026-09-14 21:44 CEST — Web ToBeToHave a přímý vstup z Cockpitu

Hotovo:
- Schválený lokální prototyp má kompletní publikační kopii v `docs/to-be-to-have/`.
- Dlaždice ToBeToHave otevírá web v samostatném okně; Webové aplikace jsou opět
  přímo v horní liště, bez nutnosti hledat je v Servisu.

Rozhodnutí:
- Míla potvrdil, že lokální prototyp je dobrý, a zadal jeho zpřístupnění na webu
  z Cockpitu. Používá se stávající GitHub Pages, cílová adresa https://belisarius-mila.github.io/PythonMF/to-be-to-have/
- Původní aplikace, CSV a zdrojový web se nemění; nejde o vývoj C00 Camina ani U07 Cockpitu.

Další krok:
- Po zveřejnění otevřít Webové aplikace → ToBeToHave a používat oba režimy.

Navrhované další kroky:
- Na fyzickém iPhonu ověřit první tap se zvukem a návrat z pozadí; automatická
  přejímka není důkaz systémové audio politiky Safari.

Technický důkaz:
- 14/14 JS testů trenažéru, 22/22 cílených testů Cockpitu.
- 184/184 MP3, 47/47 WebP a 236/236 místních HTTP odpovědí shodných se zdrojem.
- Regresní test hlídá vstup do aplikací přímo v hlavičce a webový cíl dlaždice.
- Zdrojový checkpoint předchází publikaci; finální head, Pages a nasazení
  ověřují živé GitHub a Cockpit účtenky. Podrobnosti v `reports/to_be_web_release_2026_09_14.md`.


### 2026-10-16 19:45 CEST — Kvantitativní přehled vynechává pracovní kopie a sestavené soubory

Hotovo:
- Místní statistika znovu měří vlastní projekt: přibližně 347 tisíc řádků
  a 2 143 souborů místo 877 153 řádků / 16 164 souborů.
- Skutečné nesledované zdroje zůstávají zahrnuté; jde o text včetně testů,
  paměti a dokumentace, nikoli pouze programový kód.

Rozhodnutí:
- Cílená oprava počítání; žádný úklid ani mazání. Film, Camino aplikace,
  přenosová služba, archiv a síť nejsou součástí změny. U07 se nezahajuje.

Další krok:
- Samostatně autorizovat nasazení Cockpitu a porovnat živý součet. Do té
  doby běžící proces používá starý výpočet; push neproběhl.

Navrhované další kroky:
- U07 Servis podle účelu zůstává odložený. Filmové ovládání Míla vyzkouší
  v neděli 18. 10. doma; tato oprava film nemění.

Technický důkaz:
- Původní oprava `f5014992` zůstala v kódu; pokrývala Python prostředí a tmp,
  ne `data/daily_3am` (8 519 souborů / 525 023 řádků) a Swift `.build`
  (5 502 souborů / 5 251 řádků). Oprava navíc vynechává vnořené Git kořeny
  podle `.git` adresáře i souboru, běžné build/závislostní adresáře a symlinky.
- Registrovaný read-only CLI a živé API měly před opravou shodné součty.
  Po opravě místní CLI 2 143 souborů / 347 049 řádků včetně zápisu dokumentace.
  12 cílených testů PASS (agregace, klony/buildy/worktrees/symlinky, Cockpit
  přehled a systémový audit). Rychlá statická brána PASS; důkaz
  `logs/cockpit_quantitative_scope_20261016.log` (agregáty, mimo Git).


### 2026-10-16 19:59 CEST — Opravený počet souborů a řádků je v živém Cockpitu

Hotovo:
- Živá statistika při přejímce ukázala 2 143 souborů / 347 051 řádků;
  publikační klon a sestavené výstupy se už nezapočítávají.
- Oprava je na GitHubu a řízeně nasazená v Cockpitu, smoke 5/5 PASS.

Rozhodnutí:
- Míla zadal „prosím p+n“ pro tuto opravu. Nasazuje se pouze Cockpit.
  U07 ani další vývoj střižny se tím nezahajují.

Další krok:
- Obnovit přehled v Cockpitu a zkontrolovat nový součet.

Navrhované další kroky:
- U07 Servis podle účelu zůstává odložený; fyzický test filmového ovládání
  podle dohody v neděli 18. 10. doma.

Technický důkaz:
- Kód `475fc852`, otisk `236dd9f53426942e`, při prvním ověřeném nasazení
  PID 2889, nový proces potvrzený a receipt `deployed`. Úplná místní brána
  1941/1941 PASS (477,2 s), předchozích 12 cílených testů PASS a rychlá
  nasazovací brána PASS. GitHub workflow tuto změnu podle filtrů samo
  nespouští; publikační důkaz je místní úplná brána, nikoli výsledek CI.
- Camino: PID 47332, release `f60a33c98fd5`, konfigurace/Serve a stav
  893 operací / 304 ověřených médií přesně shodné před/po, flags false.
  Owner HTTP/HTTPS i anonymní 401 PASS, Funnel off; celý JSON filmového
  editoru má shodný hash. Žádný nový render ani změna střihu.
- Redigované důkazy `logs/cockpit_quantitative_publish_gate_20261016.log`,
  `logs/cockpit_quantitative_live_20261016.log` a před/po Camino logy.
  Zápis předchází dokumentačnímu uzavření; jeho finální head/PID potvrzuje
  řízené nasazení a následná živá účtenka.


### 2026-10-16 20:38 CEST — Autosave znovu ukládá i mimo původní terminálovou relaci

Hotovo:
- Obnoveno průběžné ukládání aktuální relace a čitelný text. Původních
  12 historických dvojic je zachováno; automatické mazání zůstává vypnuté.
- Lokálně je připravený přehled Stav autosave: červené zastavení, zastarání
  i chyba ukládání, datum poslední kopie a vysvětlení režimu retence.
- Samostatný start přežije zavření terminálu. Připravený vlastní LaunchAgent
  zajistí start po přihlášení a automatické obnovení po pádu po jeho aktivaci.

Rozhodnutí:
- Míla označil trvalý běh autosave za absolutní prioritu a zadal zapnutí
  i navržené úpravy. Systémová instalace vyžaduje přesnou globální brzdu;
  bez ní je připravená pouze v projektu. Camino, přenosy a film se nemění.

Další krok:
- Potvrdit přesnou globální brzdu pro připravený LaunchAgent a samostatně
  schválit push/nasazení panelu; průběžné ukládání mezitím běží.

Navrhované další kroky:
- Aktivovat připravené spouštění po přihlášení a znovu ověřit čerstvou kopii.
- Fyzický filmový test zůstává na neděli 18. 10.; tato oprava ho nezahajuje.

Technický důkaz:
- 72 cílených testů PASS: moderní zprávy, cizí projekt, neúplný koncový
  řádek, chybějící zdroj, zachování předchozí dvojice při diskové chybě
  a následná obnova, ochrana historie, vlastnictví procesu, restartový
  LaunchAgent a zákaz zaměnit běžné ano za globální potvrzení.
- Živý redigovaný důkaz `logs/autosave_continuity_live_20261016.log`: jeden
  proces, čerstvý záznam právě této relace, čitelný TXT přes 90 KiB,
  předchozí dvojice a všech 24 původních historických souborů zachované.
- Úplná brána 1954/1954 PASS (334,664 s testů),
  `logs/autosave_continuity_full_gate_20261016.log`. Žádný obsah konverzace
  ani soukromé autosave soubory nejsou součástí Gitu.


### 2026-10-16 21:19 CEST — Trvalý autosave a automatická obnova jsou živě ověřené

Hotovo:
- Autosave je po přesném potvrzení nainstalovaný jako vlastní uživatelská
  služba; nezávisí na otevřeném terminálu a je nastavený ke startu po přihlášení.
- Po řízeném ukončení ukládacího procesu služba sama vytvořila nový proces
  a čerstvou technickou i čitelnou kopii. Starší historie zůstala zachovaná.

Rozhodnutí:
- Potvrzení zahrnuje připravenou systémovou aktivaci i push/nasazení panelu.
  Automatické mazání zůstává vypnuté. Camino ani síť se neupravují.
- Start služby používá projektový Python jako rodiče workeru; přímý shellový
  start na tomto Macu nedokázal otevřít skript na Ploše. Instalace vyžaduje
  čerstvé úspěšné uložení; samotná registrace není důkazem funkčnosti.

Další krok:
- Odeslat schválené změny a řízeně nasadit panel Stav autosave v Cockpitu.

Navrhované další kroky:
- Fyzický filmový test zůstává na neděli 18. 10.; U07 zůstává odložený.

Technický důkaz:
- 45 cílených servisních testů PASS, závěrečná plná brána 1957/1957 PASS
  (338,377 s testů); log `logs/autosave_continuity_service_full_gate_20261016.log`.
- Živá obnova: supervisor 15687 → 15724, worker 15689 → 15725, jediný
  watcher, čerstvý JSONL/TXT (čitelný text přes 90 KiB), předchozí dvojice
  zachovaná, bez poslední chyby. `logs/autosave_continuity_launchd_20261016.log`.
- Skutečný restart Macu ani nové přihlášení nebyly fyzicky zkoušeny.


### 2026-10-16 21:21 CEST — Stav autosave je nasazený a Camino zachované

Hotovo:
- Cockpit ukazuje běh, stáří poslední kopie, případnou chybu a skutečný
  režim mazání; červené zastavení není skryté prázdným seznamem úklidu.
- Trvalá služba ukládá nezávisle na relaci a přežila restart Cockpitu.
  Automatické obnovení workeru a čerstvé kopie byly před nasazením živě ověřené.
- Schválený kód je na GitHubu a v běžícím Cockpitu, smoke 5/5.

Rozhodnutí:
- Historie zůstává zachovaná a automatické mazání vypnuté. Žádná změna
  služby Camino, původních médií, filmového střihu ani síťové konfigurace.

Další krok:
- Obnovit stránku Cockpitu a používat přehled Stav autosave.

Navrhované další kroky:
- Filmový editor vyzkoušet podle dohody v neděli 18. 10.; U07 je odložený.

Technický důkaz:
- Kód `0c2908c9`, otisk `1de95c8007aa2f39`, první nový PID 25774,
  receipt `deployed`, smoke 5/5. Místní úplná brána 1957/1957 PASS;
  GitHub kontrola byla při publikaci spuštěná, tento zápis její výsledek netvrdí.
- Camino PID 47332/release `f60a33c98fd5`, konfigurace/Serve,
  cursor 893, flags false a úplný JSON editoru shodné před/po.
  Owner HTTP/HTTPS i anonymní 401 PASS, Funnel off.
- Redigované důkazy `logs/autosave_continuity_deploy_code_20261016.log`,
  `logs/autosave_continuity_launchd_20261016.log` a Camino before/after logy.
  Finální dokumentační head/PID potvrdí závěrečná živá účtenka.
- Skutečný restart Macu/přihlášení ani fyzický Safari/iPhone test neproběhly.
  SSD hlásí 23,6 GiB volného místa; ukládání samo chybu nehlásí.


### 2026-10-17 13:39 CEST — Bod 1: pravdivé provozní informace připravené lokálně

Hotovo:
- Kontrola stránky a diagnostika označují přítomnost UI prvků; netvrdí ověření
  napojených událostí nebo funkčnosti všech tlačítek.
- Rodinný kalendář čte aktuální bezpečný stav automatiky s časem kontroly.
  Rozlišuje zapnuté/vypnuté odesílání, náhledový režim a překážku; výpadek
  nebo neplatná odpověď přizná neověřený stav.
- Novější odpověď má přednost před opožděnou a zavřený dialog zneplatní
  probíhající kontrolu. Návrat do otevřeného kalendáře stav znovu ověří.

Rozhodnutí:
- Míla zadal bod 1. Jde o zobrazení a read-only GET, nikoli změnu konfigurace
  nebo aktivace odesílání. Bod 2 (struktura Servisu) zůstává další samostatný krok.
- Implementace a ověření jsou lokální; push ani nasazení tím nejsou provedené.

Další krok:
- Samostatně potvrdit publikování a nasazení tohoto dokončeného kroku.

Navrhované další kroky:
- Bod 2 U07: rozdělit Servis podle účelu.
- Bod 3: narovnat zastaralé návrhy v systémových auditech.
- Filmový editor vyzkoušet doma podle dohody 18. 10.

Technický důkaz:
- 42 cílených testů PASS, plná brána 1961/1961 PASS (267.752 s testů).
  Ověřeny režimy, bezpečný výpadek, redakce soukromé chyby, skutečný read-only
  GET a regresní pořadí/zavření asynchronních odpovědí v prohlížeči.
- GET `/api/family-calendar/delivery-status` vrací pouze stav, bezpečnou zprávu,
  čas a read-only příznak. Přímý registrovaný audit potvrdil aktivní režim;
  kontrolní součty soukromé konfigurace i doručovacího stavu se nezměnily.
- Camino PID 47332, konfigurace a Serve shodné; owner HTTP/HTTPS a anonymní
  401 ověřené, Funnel off. Autosave nadále jeden čerstvý proces bez chyby.
- Důkazy v `logs/cockpit_truthful_status_targeted_20261017.log`,
  `logs/cockpit_truthful_status_full_gate_20261017.log` a redigované validation log.
  Běžící Cockpit zůstává v předchozím nasazení; fyzická přejímka nového UI čeká.


### 2026-10-17 13:51 CEST — Bod 2: Servis přehledně podle účelu

Hotovo:
- Servis má pět samostatně rozbalovacích částí: Provoz, Relace, Obnova,
  Vývoj a Diagnostika. Každá má stručnou nápovědu k obsahu.
- Přehled relací a stav autosave se otevírají přímo; odstraněné dvě vzdálené
  duplicitní zkratky. Akce jsou u souvisejícího stavu, podrobnosti dokumentů
  a zálohy se rozbalují na vyžádání. Dlouhé výpisy se zalamují, tabulka PDF
  má na úzkém displeji vlastní posouvání.

Rozhodnutí:
- Míla zadal bod 2. Použité běžné rozbalovací prvky prohlížeče, bez další
  vrstvy navigace či ukládání. Původní ovládání, potvrzení a ochrana procesů
  zůstávají; samotné otevření části nespouští restart ani úklid.
- Změna je lokální. Push, nasazení a fyzická přejímka se posuzují samostatně.
  Camino, filmová data, síť ani služba autosave se neupravují.

Další krok:
- Samostatně potvrdit publikování a nasazení dokončených bodů 1 a 2.

Navrhované další kroky:
- Bod 3: narovnat zastaralé návrhy v systémových auditech.
- Filmový editor vyzkoušet doma podle dohody 18. 10.

Technický důkaz:
- 341 cílených testů PASS; po finálním mobilním zalamování frontend 20/20
  PASS. Společná navigace a rychlá statická brána PASS; úplná brána se pro
  tento omezený frontendový krok neopakuje, předchozí bod 1 měl 1961/1961 PASS.
- Headless Edge: 320/390/1440 px, Enter/mezerník, návrat fokusu z pěti dialogů,
  dostupnost obnovy screenu a zrušení ukončení relace, obnovy, úklidu i restartu.
  Všechny požadavky nahrazené testovacími odpověďmi; žádná živá akce neproběhla.
  Rozbalené podrobnosti na 320 px: výpis čitelný, tabulka posouvatelná, bez
  vodorovného posouvání celé stránky. Screenshoty vizuálně zkontrolované.
- Read-only provozní kontrola 13:49 CEST: Camino vlastněné/běžící; autosave
  jediný worker, kopie 4 min, bez poslední chyby, automatické mazání vypnuté.
- Report `reports/cockpit_ui_u07_2026_10_17.json`, redigované logy
  `logs/cockpit_service_groups_*_20261017.log`. Běžící Cockpit nebyl nasazený;
  fyzický Safari/iPhone/VoiceOver test tohoto kroku zůstává otevřený.


### 2026-10-17 14:30 CEST — Bod 3: Doporučení auditů mají zdroj a přiznávají nejistotu

Hotovo:
- Audit schopností už neoznačuje ručně napsané podněty jako zjištěné mezery
  nebo aktuální priority. Starý návrh implementovat kalendář a červnový
  termín sítě odstraněné; u zkratek, tisku a fotografií odkaz na dnešní ověření.
- Projektový audit uvádí čas sestavení, poslední commit ACTIVE_PROJECTS.md
  a odkaz na handoff u projektu. Čas celého souboru nepovažuje za důkaz
  stáří či pravdivosti každého údaje. Neověřený provoz přiznává i u vrstev.
- Při zjištěném driftu se ze starého agregátu nenabízí konkrétní projektová
  práce. Skutečné registry gaps zůstávají viditelné.

Rozhodnutí:
- Míla schválil bod 3. Reporty zůstávají read-only nad git-safe podklady;
  živou aktivaci kalendáře, doručení ani fyzická zařízení samy neověřují.
  Pro tyto údaje odkazují na registrované živé audity, bez čtení tajemství.
- Žádná změna služeb Camino/Cockpit/autosave, sítě, médií či odesílání.
  Starý nesledovaný report z 16. 10. zachovaný, nikoli automaticky přepsaný.
  Push a nasazení nebyly zadané ani provedené.

Další krok:
- Samostatně potvrdit publikování a nasazení dokončených bodů 1–3.

Navrhované další kroky:
- Po nasazení fyzicky vyzkoušet nové členění Servisu na iPhonu.
- Filmový editor vyzkoušet doma podle dohody 18. 10.

Technický důkaz:
- 20 cílených testů PASS včetně skutečně chybějícího toolu, starých podnětů,
  času podkladu vs. sestavení, neznámého stáří, potlačení práce při driftu,
  save=False bez nového reportu a původního Cockpit rozhraní/reportů.
- Rychlá Cockpit statická brána PASS. Nezměněná persistence ani odchozí
  workflow, proto se pro tento reportovací krok neopakuje plná brána.
- Registrované CLI capability a quick projektového auditu ověřené read-only;
  tool registry 85/85, původní autoritativní drift kontrola zachovaná.
- Důkazy `logs/cockpit_audit_recommendations_targeted_20261017.log`,
  `logs/cockpit_audit_recommendations_static_20261017.log` a oba after logy.
  Vše lokální; běžící Cockpit používá dosavadní nasazení.
- Read-only kontrola 14:30 CEST: Camino vlastněné/běžící, autosave jediný
  worker, kopie 5 min, bez poslední chyby, automatické mazání vypnuté;
  `logs/cockpit_audit_recommendations_live_20261017.log`.


### 2026-10-17 14:41 CEST — Body 1–3 zveřejněné a funkčně nasazené

Hotovo:
- V běžícím Cockpitu je přesná kontrola přítomnosti prvků, živý bezpečný stav
  kalendáře, pět účelových částí Servisu a opravené zdroje doporučení auditů.
- Čtyřcommitový balíček včetně dřívějšího zápisu o omezeném SSD úklidu je
  na GitHubu. Řízené nasazení doložilo nový proces a smoke 5/5.
- Místní i Tailscale HTTPS HTML přesně odpovídá implementaci; nové API
  kalendáře vrací aktivní režim, čas a read-only příznak. Projektový audit
  má zdroje a neověřený provoz, GET nevytvořil uložený report.

Rozhodnutí:
- Míla výslovně zadal „Vše nyní p+n“. Publikování a nasazení jsou tím
  schválené včetně tohoto povinného uzavíracího zápisu.
- Push po úspěšné plné bráně narazil na Keychain helper v Cockpitu;
  platné terminálové CLI přihlášení dokončilo stejný přesný fast-forward
  po novém auditu hlav a push guardu podle LL-060.
- Starší nesledovaný TXT audit z 16. 10. zůstal na stejném místě a se
  shodným SHA-256; přesné místní exclude pravidlo vyjímá jen tento podklad.
  Žádné mazání, změna Camino, sítě, médií, střihu ani služby autosave.

Další krok:
- Obnovit Cockpit a fyzicky vyzkoušet nové členění Servisu na iPhonu.

Navrhované další kroky:
- Filmový editor vyzkoušet doma podle dohody 18. 10.
- Další UI vývoj vybírat podle fyzické přejímky a zbývajících bodů roadmapy.

Technický důkaz:
- Kód `ae30beddcdfd`, otisk `50ffdf992ae6552a`, první nový PID 59776,
  receipt deployed, new_process_confirmed=true, smoke 5/5. Plná publikační
  brána: 1963 testů OK, 11 přeskočených (266,195 s samotných testů).
  Nasazení používá navazující rychlou bránu; fyzická přejímka se netvrdí.
- Hash místního/HTTPS HTML shodný. Nový kalendářový GET vrací výhradně
  ok/state/message/checked_at/read_only; změny automatiky ani odeslání neproběhly.
- Camino PID, konfigurace, Serve a HTTP/HTTPS state i celý JSON filmového
  editoru přesně shodné před/po. Owner HTTP/HTTPS a anonymní 401 PASS,
  Funnel off. Autosave jediný worker, kopie 5 min, bez poslední chyby;
  automatické mazání vypnuté a trvalá služba zachovaná.
- Redigované důkazy `logs/cockpit_release_deploy_code_20261017.log`,
  `logs/cockpit_release_ui_code_20261017.log`, protected before/after logy
  a záznam zachování TXT auditu. Finální dokumentační head/PID ověřuje živá
  účtenka po závěrečné publikaci tohoto zápisu.


### 2026-10-17 14:58 CEST — Vývojový runner vyřazený ze Servisu

Hotovo:
- V místní verzi už Servis neobsahuje panel Vývojový runner ani jeho tři
  tlačítka. Část Vývoj ponechává Projekty, Git a terminál; popisek tomu odpovídá.
- Odstraněné jsou také příslušné DOM proměnné, click handler a formátování
  výsledku, aby po odebrání panelu nevznikla chyba při inicializaci stránky.

Rozhodnutí:
- Míla potvrdil odstranění panelu, protože jej pro společnou práci nepotřebuje.
- Rozsah je pouze frontend. Backendový allowlist/API a standardní kontroly
  vývoje zůstávají. Žádná změna služeb, síťové konfigurace ani soukromých dat.

Další krok:
- Po samostatném p+n nasadit tuto místní změnu a zkontrolovat Servis.

Navrhované další kroky:
- Zachovat domluvenou fyzickou přejímku Servisu a filmového editoru.

Technický důkaz:
- 33 cílených unittestů PASS: frontendové kontrakty, navigace, vyřazený hlasový
  frontend a hlavní HTML/route kontrakty. Aktualizovaný očekávaný otisk HTML.
- Rychlá statická brána PASS; logy `logs/cockpit_runner_ui_targeted_20261017.log`
  a `logs/cockpit_runner_ui_static_20261017.log`.
- Bez push a restartu/nasazení. Fyzická přejímka nové úpravy čeká;
  současný provoz se tímto zápisem znovu nepotvrzuje.


### 2026-10-17 15:43 CEST — Předání celého p+n balíčku Luně a návrat původnímu Adamovi

Hotovo:
- Lokální implementace předává Luně celý neprázdný rozsah commitů pro Cockpit.
  Náhled a souhlas určují oba přesné heads; počet commitů není omezený na jeden.
- Záznam a oddělený vykonavatel přežijí zavření karty či restart Cockpitu.
  Dosavadní plná brána, batch push, řízený restart a následné smoke zůstávají.
- Chat Cockpitu umí přesné p+n, přehled stavu a zkoušku bez publikování.
  Běžné otázky a p+n jiných pracovních proudů zachovávají původní cestu.
- Řízení se vrací původnímu Adamovi: Cockpit do stejného uloženého vlákna
  v read-only režimu; přímá relace přes pomocného agenta ke svému volajícímu.
  Výchozí model ani globální konfigurace se nepřepínají.

Rozhodnutí:
- Míla schválil implementaci předání celého balíčku a návratu do jedné
  konverzace. Vývoj není souhlasem k ostrému push/nasazení tohoto kroku.
- První podporovaný cíl je Cockpit. Luna má krátké předání a read-only
  modelový tah; privilegované kroky vlastní registrovaný Python.
- Neopakovat nejistý push ani restart, neopravovat kód či přihlášení. Soukromý
  token je svázaný s fází, změna SHA/projektu blokuje další publikování.
- Známý Keychain problém řeší jen jednorázová volba již platného CLI helperu
  pro přesný HTTPS GitHub push podle LL-060. Žádná změna globálního helperu
  ani token v argv; stav stávajícího CLI přihlášení read-only potvrzený.

Další krok:
- Po samostatném p+n zavést nové routy dosavadní cestou; následující balíček
  projde prvním ostrým předáním Luně.

Navrhované další kroky:
- Fyzicky vyzkoušet Servis a novou kartu předání na iPhonu.
- Filmový editor vyzkoušet doma podle dřívější dohody.

Technický důkaz:
- 147 cílených a 27 závěrečných regresních testů PASS; širší integrační sada 554 testů PASS.
  Plná brána 1993/1993 PASS, bez přeskočení (267,315 s testů).
  Ověřená oprava zastaralého počtu rizikových schopností a souběhu při
  dokončení úlohy; bezpečný důvod chyby se zachovává v účtence pro Adama.
- Skutečný model gpt-6-luna přijal syntetický balíček 7 commitů s přesným SHA
  za 5,81 s. Suchý běh vykonavatele prošel i skutečnými read-only kontrolami
  Camino/autosave. Žádný push, restart, změna sítě, filmu ani autosave.
- Skutečný App Server návrat do stejného vlákna prošel v oddělené syntetické
  konverzaci; doručení potvrzené, testovací model zachovaný, provozní konverzace
  beze změny. Log `logs/luna_release_live_return_20261017.log`.
- Node VM ověřil zrušení potvrzení, nepublikující dry-run, chybu transportu,
  obnovení výsledku po reloadu a zachování běžného p+n jiných proudů.
- Logy `logs/luna_release_final_targeted_20261017.log`,
  `logs/luna_release_live_probe_20261017.log`,
  `logs/luna_release_live_dry_run_20261017.log`,
  `logs/luna_release_full_gate_20261017.log`.
- Pravidla `technical/luna_release_orchestration.md`. Ostré p+n a fyzická
  přejímka nejsou suchým během prokázané. Zavedení ještě neproběhlo.

### 2026-10-17 16:37 CEST — Obecné p+n přes Lunu pro vývoj v portálu

Hotovo:
- Stejné předání celého balíčku a návrat původnímu Adamovi funguje lokálně
  ve všech 33 kanonických vývojových proudech a v přímé relaci.
- Náhled a potvrzení svazují projekt, registrovaný cíl a přesné koncové commity.
  Změna projektu se zastaví ještě před push; nonce platí pouze pro danou fázi.
- Běžné proudy používají dosavadní společný runtime Samanthy/Cockpitu.
  MMTX, ToBeToHave a ColorsAndNumbers používají existující Pages publisher;
  webové aplikace mají vlastní HTTP smoke cestu, bez restartu Cockpitu.
- Již odeslaný main lze po plné bráně nasadit bez dalšího push. Soukromá
  účtenka, nepublikující zkouška, ochrany a návrat do původní konverzace zůstávají.

Rozhodnutí:
- Míla výslovně rozšířil workflow na jakýkoliv vývoj obecně.
- Server volí cíl z katalogu a registrovaných vazeb; klient nemůže zadat URL,
  jinou službu ani cestu. Neznámý cíl se neodhaduje. Hlavní Adam dokončí
  projektové kontroly a zápis před commitem; Luna přebírá hotový rozsah.
- Samostatné vydání iPhone aplikace nebo receiveru Camino, instalace a
  systémové změny mají vlastní postup a oprávnění. Toto p+n je neprovádí.
- Historický MMTX modelový protokol zachovaný; jeho strict receipt nepřebírá
  rozšířená interní pole nové orchestrace.

Další krok:
- Po samostatném p+n zavést společný balíček dosavadní cestou; potom ověřit
  první ostré předání Luně ve vybraném vývojovém proudu.

Navrhované další kroky:
- Fyzická přejímka portálu/Servisu a nové karty na iPhonu.
- Filmový editor vyzkoušet doma podle dřívější dohody.

Technický důkaz:
- 286 integračních testů PASS, včetně katalogu všech 33 proudů, Pages cest,
  obnovení účtenky, neměnného projektu/cíle a původního MMTX kontraktu.
  Log `logs/luna_general_integration_20261017.log`.
- Skutečná Luna a skutečné read-only ochrany: syntetický sedmicommitový
  obecný proud 5,29 s a MMTX 5,19 s, oba dry_run_completed bez publikování.
  Log `logs/luna_general_live_dry_run_20261017.log`.
- plná brána obecného rozšíření 2011/2011 PASS (263,223 s testů).
  Log `logs/luna_general_full_gate_20261017.log`.
- Pravidla `technical/luna_release_orchestration.md`; ostré p+n ani fyzická
  přejímka nejsou suchým během doložené. Camino a autosave prošly živou kontrolou.
- Živý Cockpit je PID 1710 pod stávajícím launchd supervisorem (start 16:22:39);
  poslední ověřená deployment účtenka stále patří staršímu e3c7075ef4ad.
  Toto rozšíření nebylo samostatně nasazeno ani serverově ověřeno.

### 2026-10-17 16:53 CEST — Společná modelová role vykonavatele a schválené p+n

Hotovo:
- Nové i existující vývojové proudy používají jednu modelovou roli; změna
  modelu nevyžaduje úpravy jednotlivých proudů ani pevný model nativního pomocníka.
- Upřednostňuje se centrální preference; případná náhrada musí být výslovně
  schválená, cenově posouzená, doložená suchou zkouškou a kompatibilní s katalogem.
- Syntetická zkouška kandidáta nepublikuje, nezmění roli a nepřebírá skutečný
  balíček. Účtenka běhu zmrazí model, úsilí a otisk nastavení; změna před
  publikováním se zastaví. Hlavní model konverzace zůstává zachovaný.

Rozhodnutí:
- Míla schválil implementaci této vrstvy a poté výslovně všechny připravené p+n.
- Současná volba zachovává již schválenou rozpočtovou Lunu. Žádný nový dražší
  model se automaticky nevybírá. Katalog není zdrojem automaticky ověřené ceny.
- Pro první runtime balíček s čekajícími commity lze použít dosavadní registrované
  GitHub/deploy/verification operace. Publikační cesta zůstává oddělená od
  vydání klienta nebo receiveru Camino; autosave se nevypíná.

Další krok:
- Dokončit schválené p+n a ověřit aktuální soukromou účtenku vykonavatele,
  serverovou deployment účtenku, ochrany Camino/autosave a shodu GitHub/main.
  Provozní výsledek je registrovaný runtime důkaz mimo Git; tento zápis jej
  předem neprohlašuje za úspěšný.

Navrhované další kroky:
- Fyzicky vyzkoušet portál a editor podle dřívější dohody.

Technický důkaz:
- 169 integračních testů PASS: schválená náhrada, ignorované katalogové upgrade,
  chybějící/cenově neposouzený model, nepodporované úsilí, zmrazení politiky,
  klientská změna modelu, syntetický kandidát a původní publikační ochrany.
- Skutečný suchý běh nové role: gpt-6-luna/high, dry_run_completed za 6,8 s,
  skutečné read-only ochrany, bez publikování.
- Skutečný samostatný kandidátský probe téže schválené Luny: probe_only=true,
  published=false. Důkazy `logs/executor_role_live_probe_20261017.log`,
  `logs/executor_candidate_live_probe_20261017.log` a integrační log.
- plná brána role 2024/2024 PASS (265,823 s testů). Log `logs/executor_role_full_gate_20261017.log`.
- Oficiální model/list dokumentace ověřená: https://learn.chatgpt.com/docs/app-server#list-models-modellist
- Provozní důkaz p+n: read-only `GET /api/human-adam/luna-release/status`
  a deployment souhrn `GET /api/human-adam/status`; nečíst celé soukromé vlákno.
  Stav origin/main ověřit registrovaným GitHub batch auditem.

### 2026-10-17 17:12 CEST — Příprava měření nákladů p+n

Hotovo:
- Připravené číselné měření vybrané relace a spotřeby modelového převzetí; do účtenky nepatří prompty ani odpovědi. Chybějící telemetrie je neznámá, nikoli nula.

Rozhodnutí:
- Míla schválil dva malé UI commity: identita balíčku s přímým p+n Adamem a výsledky kontrol s p+n Lunou. Společná příprava měření je mimo srovnání.
- Porovnání zahrne Adamovo předání a závěrečnou kontrolu, nativního pomocníka i jednorázové modelové převzetí. Vývoj a závěrečné sepsání reportu jsou zvlášť.
- Jde o jeden orientační pár, různé commity a existující dlouhý kontext Adama proti krátkému kontextu pomocníka. Kredity jsou odhad Standard dle ceníku 17. 10., nikoli účetní doklad ani procenta limitu.

Další krok:
- Ověřit a nasadit společné měření, potom postupně provést oba schválené UI kroky.

Navrhované další kroky:
- Fyzická přejímka UI a filmu zůstává samostatně.

Technický důkaz:
- 81 cílených testů PASS; plná brána přípravy 2032/2032 PASS a skutečný modelový tah vrátil číselnou spotřebu. Důkazy: logs/release_usage_targeted_20261017.log, logs/release_usage_full_gate_20261017.log, logs/release_usage_live_probe_20261017.log. Výsledné číselné srovnání bude logs/pn_cost_comparison_20261017.log; tento checkpoint žádné budoucí nasazení nepotvrzuje.

### 2026-10-17 17:23 CEST — Identita balíčku, měřený krok A

Hotovo:
- Karta dokončeného p+n zobrazuje commit, počet nových commitů a použitý model. Chybějící identita je výslovně neověřená.
- Společné měření je nasazené a ověřené: 2032 testů PASS, smoke 5/5, Camino/autosave přesně zachované.

Rozhodnutí:
- První UI commit publikuje Adam přímo registrovanými kroky; začátek měření následuje až po commitu a zarovnání profilů. Příprava a vývoj zůstávají mimo interval.

Další krok:
- Provést měřené přímé p+n A, potom doplnit výsledky kontrol a změřit Lunu.

Navrhované další kroky:
- Fyzická přejímka UI/filmu čeká.

Technický důkaz:
- 68 UI testů PASS; skutečná bezpečná účtenka a chybějící údaje ověřené v Node VM. Důkazy logs/pn_benchmark_a_ui_tests_20261017.log a logs/pn_benchmark_a_identity_20261017.log. Aktuální publikaci doloží serverová účtenka a logs/pn_benchmark_a_20261017.log; celkové srovnání logs/pn_cost_comparison_20261017.log.

### 2026-10-17 17:30 CEST — Výsledky kontrol, měřený krok B

Hotovo:
- Karta výsledku nově ukazuje doložený počet testů, dobu plné brány a živou kontrolu 5/5. Chybějící či nepotvrzené důkazy výslovně označí jako neověřené.
- Přímé p+n A je ověřené: commit d9e6e287, 2032 testů PASS, smoke 5/5, GitHub aligned a chráněné služby přesně zachované. Interval A: 2 369 937 tokenů, odhad Standard 7,27533 kreditu.

Rozhodnutí:
- Druhý malý UI commit převezme čerstvý nativní pomocník centrální role. Interval B zahrne předání, pomocníka, jednorázové převzetí i závěrečnou kontrolu Adama; vývoj a sepsání reportu jsou mimo měření.
- Jeden pár je orientační srovnání konkrétního workflow v dlouhé relaci, nikoli obecná úspora modelu. Kredity nejsou vyúčtování ani procenta limitu.

Další krok:
- Provést měřené p+n B přes Lunu a porovnat bezpečné číselné souhrny.

Navrhované další kroky:
- Fyzická přejímka UI/filmu čeká.

Technický důkaz:
- 68 UI testů PASS a Node VM s reálnou účtenkou i nepotvrzenými důkazy PASS. A: logs/pn_benchmark_a_20261017.log a logs/pn_benchmark_a_usage_20261017.log. B doloží trvalá runtime účtenka vykonavatele a logs/pn_benchmark_b_usage_20261017.log. Finální srovnání logs/pn_cost_comparison_20261017.log; tento checkpoint před měřením B nepředjímá jeho výsledek.

### 2026-10-17 18:18 CEST — Opakování měření asynchronní cestou Cockpitu

Hotovo:
- Předchozí UI kroky A/B jsou nasazené: main f0ccfb49, oba úspěšné běhy 2032 testů PASS a smoke 5/5, GitHub aligned a Camino/autosave zachované.
- Skutečné dosavadní náklady Standard: A 7,27533; úspěšný terminálový B včetně dohledu 10,276513; celý B s incidentem 26,941798. Z toho samotná Luna v úspěšném B 0,534383. Nejde o účetní vyúčtování.

Rozhodnutí:
- Míla schválil opakování podle návrhu: skutečná registrovaná asynchronní cesta Cockpitu, deterministické sledování bez průběžných modelových kontrol, jediný read-only návrat do původního projektového vlákna. Jeho model se nemění.
- Tento malý dokumentační commit vytvoří nový skutečný jednocommitový balíček. Nebude se předstírat push již nasazeného commitu.
- Pro tento pilot se použije start_release hlavního Cockpitu a jeho původní projektový callback; výslovný test portálové cesty je výjimkou z terminálového předávání přes start_terminal_release. Nejde o změnu pravidel dalších vydání.

Další krok:
- Provést autorizované p+n C, změřit také callback Cockpit Adama a závěrečnou kontrolu terminálového Adama, výsledek porovnat s A/B.

Navrhované další kroky:
- Fyzická přejímka UI/filmu zůstává samostatně.

Technický důkaz:
- Předchozí finální důkazy: logs/pn_cost_comparison_20261017.log a účtenka 4afbc4a25c40ec4a545deb6745b498b4. C doloží nová trvalá runtime účtenka a logs/pn_async_comparison_20261017.log; tento checkpoint před publikací jeho výsledek nepředjímá.

### 2026-10-17 18:26 CEST — Ochranné ověření v prostředí služby opravené

Hotovo:
- Oba první asynchronní pokusy skončily před push: Luna balíček přijala, ale čtecí síťová kontrola spustila Tailscale GUI a místo JSON dostala chybový text. Návrat účtenky do původního Cockpit vlákna v obou případech fungoval.
- Oprava vynucuje TAILSCALE_BE_CLI=1 pouze pro Tailscale čtecí subprocess. Nastavení služby, sítě ani Camino se nemění. Fáze protection nyní odděluje úspěšné modelové převzetí od selhání ochranného auditu.
- Cílené testy a skutečný ochranný snapshot v minimálním launchd prostředí PASS, přesná shoda s původními chráněnými službami.

Rozhodnutí:
- Dokončení schváleného pilotu vyžaduje tuto úzkou opravu. Původní dokumentační commit a oprava tvoří jeden přesný dvoucommitový balíček. Předchozí neúspěšné účtenky zůstávají zachované.
- Čistý úspěšný pokus se změří samostatně; celkový souhrn přizná i předchozí pokusy a opravu. Obnovené Cockpit vlákno vykázalo aktuální gpt-6.1-sol, bez zásahu do modelových nastavení.

Další krok:
- Dokončit plnou bránu opravy, commit a autorizované asynchronní p+n obou commitů.

Navrhované další kroky:
- Fyzická přejímka UI/filmu zůstává samostatně.

Technický důkaz:
- logs/pn_async_fix_targeted_20261017.log, logs/pn_async_fix_live_20261017.log; plná brána 2034/2034 PASS (262,874 s unit testů), logs/pn_async_fix_full_gate_20261017.log. Neúspěšné joby 5a5129c49ba44e26047c4402d4e4cbf4 a 424f7252a5273566b8f63c1c7fa253e9. Finální pilot dokládá runtime účtenka a logs/pn_async_comparison_20261017.log.


## 2026-10-17 19:06 CEST — Pilot rutinního kontrolora dokumentace

Hotovo:
- Sol v jediném čtecím tahu porovnal devět veřejných reportů s jejich dokumentací; konkrétní rozpor nedoložen. Program vybírá přesný schválený typ bez modelového rozhodování, neznámé typy vrací Adamovi.
- Oddělená role, krátké zadání, per-thread vypnuté nástroje/konektory/MCP/hooky/paměti a projektové instrukce/dovednosti; historie hlavní relace se nepřenáší. Běžné nastavení hlavního Adama a vykonavatele p+n se nemění.
- Skutečné ceny včetně jednoho převzetí změřené. C dřívějšího p+n je dokončené: 1,7030575 Standard úspěšný běh, 37,6101705 celá série s opravou; tento pilot je oddělené měření.

Rozhodnutí:
- Míla souhlasil s pokusem jedné omezené rutiny. Jde výhradně o tento čtecí pilot; obecné automatické směrování vývoje ani automatické publikování nevzniklo.
- Neznámý rozsah, chyba, drift rolí/podkladů nebo nadlimitní spotřeba vrací stav k posouzení bez automatického opakování. Limit 12 000 bajtů vstupu a jeden tah; 16 000 tokenů / 1 Standard kontrolora jsou hranice přijetí po dokončení, nikoli pevný fakturační strop.
- Původní syntetický test (neukládání vs mazání) byl nejednoznačný a Sol správně nevymyslel rozpor; opraven na výslovné ukládání. Novější readOnly.access instalovaný server odmítl před modelem; zachován podporovaný read-only režim a vypnutí nástrojů.

Další krok:
- Vyhodnotit přínos této úzké rutiny před rozšiřováním na zápis do kódu; push a nasazení zůstávají samostatně. Jediný běh bez srovnatelného přímého kontrolního pokusu neprokazuje úsporu.

Navrhované další kroky:
- Fyzická přejímka UI/filmu zůstává samostatně.

Technický důkaz:
- 63 cílených testů PASS; plná brána 2046/2046 PASS (261,278 s unit testů), logs/routine_full_gate_20261017.log. Syntetický test i skutečný audit prošly, chráněný snapshot Camino/autosave a otisk release_executor před/po shodné.
- Úspěšný audit 12 594 tokenů, 0,6515 Standard; hlavní převzetí 177 625 tokenů (175 488 cached input), 0,64077 Standard. Celkem 190 219 tokenů / 1,29227 Standard. Během čekání nula nových tokenů hlavního modelu.
- logs/routine_candidate_probe_20261017.log, logs/routine_pilot_completed_20261017.log, logs/routine_pilot_usage_20261017.log; souhrn v logs/routine_pilot_report_20261017.log. Náklady zavedení jsou oddělené, nevyvozují se z ceny samotného kontrolora.

Doplnění k aktivaci pilotu: Novou roli nyní neaktivovat v centrálním JSON. Běžící starší Cockpit by odmítl celý seznam rolí, takže je po experimentu obnovena přesná původní konfigurace. Kód a měření jsou lokálně připravené; registrované spuštění bez schválené role bezpečně vrátí attention. Nejprve samostatně nasadit podporu více rolí, teprve potom aktivovat routine_reviewer v config/agent_roles.json.


## 2026-10-17 19:37 CEST — Jednoduchý vývoj přes samostatnou roli

Hotovo:
- Jedna vhodná čistá Python funkce s původními testy se může předat Solovi bez dalšího modelového rozhodování. Program provede izolovanou opravu a testy, hlavní Adam jednou přebere přesný diff. Kritické, nejasné, triviální a rozpracované úkoly zůstávají Adamovi.
- Skutečný Sol opravil syntetickou funkci; tři nezměněné testy přešly FAIL → PASS a návrh byl přijat. Souborový kanál skutečně prošel uvnitř síťově uzavřeného App Server sandboxu. Portál používá serverovou autoritu aktuálního writable tahu, projektu a vlákna, nejvýše jeden úkol a automatické zrušení grantu po skončení/chybě.

Rozhodnutí:
- Míla schválil dokončení vývojového předávání po upřesnění, že původní krok byl pouze čtecí pilot. Podporovaná třída je jedna čistá Python funkce, ne libovolný autonomní vývoj. Rozhodnutí o rozsahu je programové; checkpoint a p+n zachovávají vlastní oprávnění.
- Žádná modelová kontrola během čekání, žádné automatické opakování nejistého kroku. Limit 30 000 tokenů / 4 Standard se kontroluje po dokončení; nejde o fakturační strop. Samotná cena pomocníka nedokazuje úsporu celého workflow.
- Centrální role zatím původní: starý runtime by nové role odmítl. Registrovaná aktivace nejprve ověří již nasazený kompatibilní Cockpit a skutečnou přijatou zkoušku; teprve potom dovolí konfiguraci simple_developer. release_executor zůstává beze změny, routine_reviewer se tím nezapíná.

Další krok:
- Po samostatném p+n provést dvoufázové zavedení podle technického návodu: nasadit kód, registrovaně aktivovat ověřenou roli, commitnout přesnou konfiguraci a dokončit p+n. Další vývoj pro tuto aktivaci není potřeba.

Navrhované další kroky:
- Fyzická přejímka portálu/UI/filmu zůstává samostatně po nasazení.
- Přínos delegace hodnotit včetně jednorázového převzetí hlavním Adamem; zatím není přímý kontrolní vývojový běh.

Technický důkaz:
- Skutečný probe 9396d97054df4e549a777d930622df1f: 11 093 tokenů a 0,58125 odhad Standard pomocníka; první zastavený test 0,55645. První nevyhovující odpověď nic nepřepsala; upřesnění zadání doložené novou zkouškou.
- logs/simple_development_candidate_corrected_20261017.log, logs/simple_development_acceptance_20261017.log a logs/simple_development_portal_ipc_20261017.log; souhrn logs/simple_development_report_20261017.log. Plná brána 2096/2096 PASS (299,646 s unit testů), logs/simple_development_full_gate_20261017.log. Závěrečný živý chráněný snapshot a role p+n před/po přesně shodné; logs/simple_development_final_verification_20261017.log. Žádný push, restart, změna sítě ani Camino/autosave.


## 2026-10-17 19:55 CEST — Nasazení předávání a aktivace vývojové role

Hotovo:
- Luna převzala celý dvoucommitový balíček a nasadila nový Cockpit; plná publikační brána 2096 testů PASS, živé ověření 5/5. Přesný head af5db5a3, stamp 7fa6d9e50f794ddf a chráněné služby doložené účtenkou 34406940c02bfea7e175725a9c93cbb6.
- Stabilní lokální zámek atomického zápisu centrální konfigurace je přesně ignorovaný v Gitu; zůstává na disku a samotný agent_roles.json se dál verzovává.
- Registrovaný activation_plan ověřil skutečně nasazený nový parser a přijatý vývojový dry-run. activate zapnul simple_developer v jediné centrální konfiguraci; živý capabilities hlásí enabled=true a katalog potvrdil gpt-6.1-sol/medium. Původní role Luna/release_executor i Camino/autosave mají přesně stejný otisk a procesy. Čtecí routine_reviewer zůstává neaktivní.

Rozhodnutí:
- Míla výslovně povolil p+n přes Lunu včetně bezpečné konfigurační aktivace. Aktivace je druhá fáze prvního zavedení; neproběhla před podporou nových rolí. Bez změny hlavního modelu, síťového sandboxu, Camina nebo autosave.
- Toto je checkpoint centrální konfigurace a povinného projektového zápisu před závěrečnou publikací. Konečný head a výsledek tohoto p+n vždy ověřit podle finální serverové účtenky 4935e2096cff56f7aa768ec9d3ab936e; tento zápis je nepředjímá.

Další krok:
- Dokončit plnou bránu a lokální konfigurační commit, zarovnat čisté profily a předat přesný závěrečný balíček Luně v rámci již schváleného p+n.

Navrhované další kroky:
- Fyzická přejímka vhodného drobného vývojového úkolu přes portál/UI zůstává samostatně; systémový dry-run a izolované IPC jsou ověřené.
- Fyzická přejímka filmu čeká podle původní dohody.

Technický důkaz:
- logs/simple_development_release_phase1_20261017.log, logs/simple_development_activation_live_20261017.log a logs/simple_development_activation_model_20261017.log. Konfigurační plná brána 2096/2096 PASS (295,435 s unit testů), logs/simple_development_activation_full_gate_20261017.log; závěrečné p+n doloží logs/simple_development_release_phase2_20261017.log a bezpečná serverová účtenka 4935e2096cff56f7aa768ec9d3ab936e. Žádná zpráva do jiného Cockpit vlákna, mazání ani změna chráněných služeb.


## 2026-10-17 21:18 CEST — Dokončené p+n a předání na příští relaci

Hotovo:
- Předávání je nasazené, Luna dokončila i konfigurační fázi a vývojová role Sol je zapnutá. Plná publikační brána 2096 PASS a smoke 5/5, chráněné služby zachované. Dnešní čtecí kontrola znovu potvrdila dokončenou účtenku a capabilities enabled=true.
- Obnovitelné předání je na začátku kanonického handoffu, priorita 1, stav ceka na retest, připomenout při startu. Náklady posledního p+n jsou rozlišené od dřívějších benchmarků.

Rozhodnutí:
- Míla požádal uložit stav před vyčerpáním kreditu. Nyní pouze dokumentace a lokální checkpoint, bez dalšího vývoje a publikování.
- Poslední dvoufázové p+n včetně aktivace vyšlo na 15,3234425 odhadovaného kreditu Standard (hlavní Adam 14,62797, všechny složky Luny 0,6954725); úspora celku neprokázaná. Starší asi 77% pokles patří jinému asynchronnímu pilotu. Nejde o fakturaci či procento limitu.

Další krok:
- Při navázání přečíst aktuální handoff a fyzicky ověřit předání na vhodném drobném vývojovém úkolu; neopakovat dokončené p+n/aktivaci.

Navrhované další kroky:
- Příští běžné autorizované p+n změřit celé včetně předání a převzetí, s počátečními číselnými snapshoty a programovým čekáním.
- Fyzická přejímka UI/filmu podle původní dohody.

Technický důkaz:
- Nasazený a1437ec2 / stamp 7fa6d9e50f794ddf, job 4935e2096cff56f7aa768ec9d3ab936e completed, testy 2096, smoke 5. logs/simple_development_pn_final_20261017.log a logs/simple_development_release_phase2_20261017.log; podrobnosti výpočtu v technickém návodu. Nynější dokumentační commit zůstává lokální.


## 2026-10-17 21:32 CEST — Jednodušší společné p+n s jedinou Lunou

Hotovo:
- Lokálně jeden vstup provede audit, zmrazení a spuštění jedné Luny. Terminál již nepotřebuje nativního pomocného agenta; portál používá stejnou funkci se zachováním potvrzovací karty a návratu do původního vlákna.
- Programové čekání sleduje konkrétní účtenku, opakování identity nevolá další model ani publikaci. Původní ochrany a celý přesný rozsah commitů zůstávají zachované pro všech 33 proudů.

Rozhodnutí:
- Míla schválil tuto obecnou úpravu. Schválený lokální SHA a zamýšlený projekt jsou povinné; origin/cíl/model určuje program. Všechny publikační brány platí dál, žádné automatické retry či odhad neznámého cíle.
- Toto zadání nezahrnuje nové p+n. Poslední provozní head zůstává a1437ec2; předchozí dokumentační 66e27e70 a tento vývojový checkpoint budou čekat lokálně.

Další krok:
- Po lokálním dokončení samostatné p+n přes nový jediný vstup a provozní ověření; nepoužívat další modelovou mezivrstvu.

Navrhované další kroky:
- Při běžném autorizovaném p+n měřit celý interval včetně startu a převzetí, oddělit jednorázový vývoj. Celková úspora této změny zatím nedoložená.
- Fyzická přejímka portálu/UI/filmu podle dřívější dohody.

Technický důkaz:
- 59 cílených testů PASS; skutečná Luna v syntetickém dry-run: jeden modelový tah, jeden worker, žádný odchozí zápis. Opakované volání vrátilo stejnou účtenku; ochranný snapshot shodný. logs/release_single_entry_dry_20261017.log. Plná brána 2109/2109 PASS (301,702 s unit testů); logs/release_single_entry_full_gate_20261017.log.


## 2026-10-17 22:33 CEST — Společné p+n nasazené, předání do nového chatu

Hotovo:
- Nový jednotný postup úspěšně publikoval a nasadil celý dvoucommitový balíček přes jedinou Lunu. Konečné ověření potvrdilo funkční runtime, chráněné Camino/autosave a aktivní roli pro jednoduchý vývoj.

Rozhodnutí:
- Míla výslovně zadal p+n přes Lunu. Proběhlo přímým submit_release(wait=True), bez nativního modelového prostředníka či modelového pollingu. Další chat navazuje z dokumentace, již dokončenou aktivaci ani publikaci neopakuje.

Další krok:
- Navázat ve stejném projektu podle dalšího Mílova zadání; závěrečný dokumentační checkpoint zůstane lokální do příštího autorizovaného balíčku.

Navrhované další kroky:
- Fyzická přejímka portálu/UI/filmu a případné srovnatelné měření celkové režie dalšího běžného p+n; bez automatického rozšiřování vývoje.

Technický důkaz:
- b47b0bb609bb4eff5c6d0f5971350d007d73fbbe / stamp d769959026d9b405; účtenka cb55493cb02cdfe7055873e1d7485869 completed, 2109 testů PASS, smoke 5/5. Živý audit: GitHub aligned, oba profily aligned, simple_developer enabled=true, chráněné služby shodné. logs/release_single_entry_pn_final_20261017.log.
- Programové čekání hlavního modelu: 0 nových tokenů; jde pouze o čekací interval, ne celý náklad p+n. logs/release_single_entry_pn_20261017.log.

## 2026-10-17 23:36 CEST — Luna pro delší vhodný vývoj, nabídka po analýze

Hotovo:
- Společná pravidla nyní určují, kdy Adam nabídne Lunu: jen delší, jasně vymezený a ověřitelný vývoj s nízkým rizikem a očekávaným přínosem po započtení předání, kontroly a integrace.
- U vícekrokového plánu se vhodné kroky a jejich vykonavatel navrhnou předem. U vhodného ad hoc úkolu přijde po analýze jedna nabídka ano/ne. Drobné a nové kritické změny takovou nabídku nevyvolají.

Rozhodnutí:
- Míla výslovně zvolil Lunu i pro vývoj. Delší trvání je vždy nutná podmínka, také u opakované práce. Pevný časový práh zatím není; pravidlo se bude s Mílou dolaďovat podle zkušeností a nákladů celého postupu.
- Schválený plán pokrývá navržené rozdělení práce bez opakovaného potvrzování každého nezměněného kroku. Každé samostatně autorizované p+n dál provádí Luna.
- Tento krok ukládá pravidlo. Centrální vývojová role nadále používá Sola; Luna se nesmí vydávat za aktivní ani tiše nahrazovat Solem. Dosavadní rozsah jedné čisté Python funkce s testy se nemění.

Další krok:
- Před prvním skutečným vývojovým předáním Luně doložit cenové posouzení, přijmout skutečnou vývojovou zkoušku a bezpečně změnit centrální roli. Volbu Luny již Míla schválil; důkaz převzetí p+n nenahrazuje vývojovou zkoušku.

Navrhované další kroky:
- Při vhodném delším úkolu vyhodnotit celkovou režii a podle zkušenosti upřesnit pravidlo; širší úkoly vyžadují rozšíření stávajícího mechanismu.
- Fyzická přejímka portálu/UI/filmu zůstává podle původní dohody.

Technický důkaz:
- Změněné jsou pouze společné instrukce a projektová dokumentace; config/agent_roles.json ani vykonávací kód se nemění. Registrovaný mechanismus nadále přijímá jednu čistou Python funkci s existujícími testy.
- Předchozí p+n 8cda502f je uzavřené: účtenka 0944dbd793fb4450d6475882c7cb4cef completed, 2109 PASS, smoke 5/5 a chráněné služby zachované; logs/release_cockpit_handoff_pn_final_20261017.log. Nynější dokumentační pravidlo se automaticky nepublikuje.

## 2026-10-20 22:03 CEST — Výslovný vývoj Lunou

Hotovo: skutečná Luna prošla syntetickou vývojovou zkouškou 3 FAIL → 3 PASS a návrh byl převzatý. Lokálně je implementované výslovné předávání více souborů, JavaScriptu a Camina, izolované testy a kontrolované převzetí.
Rozhodnutí: výslovný Mílův požadavek na vývoj Lunou má přednost před heuristikou pro nabídku i původním omezením jedné funkce. Žádný tichý Sol/Adam fallback; bezpečnost a samostatné p+n zůstávají.
Další krok: dokončit bránu, přepnout centrální simple_developer podle přijaté zkoušky a skutečně předat Luně fotografické ovládání střižny.
Navrhované další kroky: jediné již schválené p+n přes Lunu, pak fyzická přejímka v Cockpitu.
Technický důkaz: probe 3a1b667eeb634603be866357921150f5, gpt-6-luna/high, 0,02975 odhadovaného Standard kreditu; 62 původních cílených kontrol a 39 rozšířených kontrol PASS (s překryvem). Plná sada: 2164 testů, jediný rozdíl očekávaného počtu capability 28 → 29 opraven, příslušné 3 testy a statická brána PASS; plná publikační přejímka následuje při p+n. Centrální role při tomto zápisu ještě Sol, nasazení nového enginu neprovedené. Riziko: přerušení vícesouborového převzetí vyžaduje kontrolu stavu applying; soukromá data se modelu nepředávají.

## 2026-10-20 22:12 CEST — Aktivace vývojové Luny

Hotovo: Centrální simple_developer přepnutý ověřenou aktivací na skutečnou gpt-6-luna/high; release_executor přesně zachovaný. Rozšířený engine je lokální; běžící portál dostane novou větev až schváleným p+n. Připravené nezměnitelné syntetické přejímací testy pro fotografie; samotnou funkci vyvine Luna.
Rozhodnutí: výslovné vývojové pokyny vždy předávat Luně; stejná centrální role i pro starší pilot.
Další krok: skutečný vícesouborový úkol fotografie ve střižně.
Navrhované další kroky: zkontrolovat výsledek a dokončit již schválené p+n.
Technický důkaz: activation_plan replace_existing=true + activate → activated_locally, přijatý probe 3a1b667eeb634603be866357921150f5, binding a6e98e90294fc7cc47637ffd39aaf75c83acab3629027ffbdb3ccc6bf14fbe32. Riziko přerušeného applying zůstává viditelné; vývoj neuděluje oprávnění k mazání či publikaci.

## 2026-10-20 22:19 CEST — Kontrola citací návrhu Luny

Hotovo: Skutečná Luna vytvořila vícesouborový návrh fotografií; přesné převzetí ho zastavilo kvůli jedné nepřesné citaci old v Node testu. Zdroje beze změny. Doplněná registrovaná jednorázová review_anchors opravuje pouze citaci původního textu, nové kódy Luny nepřepisuje; nová izolace a testy, žádný další modelový tah.
Rozhodnutí: nejistý placený krok neopakovat. Jedna ruční kontrola citace je integrace téhož návrhu, nikoli nový vývojový model.
Další krok: ověřit původní návrh s opravenou citací a přijmout pouze úspěšný diff.
Navrhované další kroky: již schválené p+n Lunou.
Technický důkaz: původní job d67ea8e3a4c26b3c088fd33a821194e8, gpt-6-luna/high, základní testy 4 FAIL bez chyb prostředí, 0,161725 odhadovaného kreditu. 44 cílených kontrol integrace PASS. Riziko přerušení applying zůstává viditelné.

## 2026-10-20 22:23 CEST — Skutečný vícesouborový vývoj Lunou převzatý

Hotovo: Výslovný vývoj přes společný engine a aktuální portálový grant, testy v izolované kopii a převzetí přesných souborů fungují. První skutečný úkol fotografie ve střižně je převzatý.
Rozhodnutí: výslovný pokyn Míly má vždy přednost před heuristikou pro nabídku; bezpečnostní a publikační oprávnění se nemění.
Další krok: Ověřit finální účtenku schváleného p+n 92b4b7704c6503fb8b2ed300b600c7f9 a živý audit. Při completed navázat fyzickou přejímkou fotografie v Cockpitu na Macu/iPhonu; p+n slepě neopakovat. Tento Git checkpoint zachycuje stav před vydáním; výsledek publikace/nasazení je v přesné účtence a logs/luna_photo_release_20261020.log.
Navrhované další kroky: fyzická přejímka portálového předání v některém následujícím výslovném úkolu, bez opakování dokončené aktivace.
Technický důkaz: Skutečný model gpt-6-luna/high; původní job d67ea8e3a4c26b3c088fd33a821194e8, přijatá kontrola 393b9e1a2d6920d7ed27d41c74473cea, 4 původní FAIL → 4 PASS. Další modelový pokus neproběhl, původní odhad 0,161725 Standard, kontrola 0. Node PASS; integrační běh 69 testů, po opravě jediného fixture rozměru původních 68 PASS + konkrétní 1 PASS. Statická brána PASS. Důkazy logs/luna_photo_accepted_20261020.log, luna_photo_integration_tests_20261020.log, luna_photo_frontend_contract_final_20261020.log. Aktivace role doložená původním probe 3a1b667eeb634603be866357921150f5; release_executor zachovaný. Riziko: applying znamená přerušený vícesouborový zápis a vyžaduje kontrolu; žádné automatické retry.

## 2026-10-23 12:34 CEST — Přepínání proudů a panel p+n

Hotovo:
- Lokální Xcode podpis se dědí z ignorovaného xcconfig a skutečné přepnutí
  Camino → MMTX → Camino po commitu a50a9007 prošlo. Čistota main zůstává bránou.
- Panel p+n rozlišuje aktuální stav, čekající publikaci/nasazení, blokující
  změny a neověřený stav. Při aktuálním nasazení skrývá běžné předání;
  opakování je samostatná vědomá akce s původním auditem a potvrzením.
- Čerstvý GitHub audit a správný proud/cíl jsou nutné; MMTX/Pages se
  neposuzují podle Cockpitu. Účtenka má název svého proudu, staré pracovní
  snímky se po dokončení publikace obnovují.

Rozhodnutí:
- Míla schválil oba body a p+n výsledných commitů Lunou. Žádná změna
  backendových bezpečnostních bran, role/modelu nebo publikačního postupu.

Další krok:
- Commit a p+n celého balíčku registrovanou Lunou v proudu Cockpit; po
  dokončení ověřit nové UI a přepnutí, vrátit původní proud Camino.

Navrhované další kroky:
- Po obnovení Human–Adam uživatelsky zkontrolovat stav aktuální publikace
  a výběr MMTX; samotný uzavřený panel dalších akcí nic nespouští.

Technický důkaz:
- 93 cílených UI/live-status/submission testů PASS včetně rozšířeného Node
  scénáře; JavaScript syntaxe PASS. Debug/Release místní tým a bundle ID
  shodné, živý round-trip proudů PASS. Fyzický Safari proklik neověřený.
- Report reports/human_adam_workstream_pn_fix_2026_10_23.md; soukromé
  účtenky pouze private. Publikaci a nasazení doloží vlastní účtenka Luny.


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


## 2026-10-24 09:52 CEST — Uzavření předchozí publikační překážky

Hotovo:
- Oprava startu release workeru a telefonní správa projektů z předchozího
  balíčku jsou pushnuté a nasazené do Cockpitu na e11d949a.

Rozhodnutí:
- Míla 24. 10. výslovně potvrdil nové předání opravených čtyř commitů.

Další krok:
- Další místní vývoj aplikace, Vieweru a střižny sledovat v project-camino.

Navrhované další kroky:
- Nový checkpoint vydávat až podle dalšího konkrétního pokynu p+n.

Technický důkaz:
- e47cdb394ec5441c5d25632f11c8c995: completed, push/deploy confirmed, full 2186,
  smoke 5/5 a chráněné služby zachované. Následný audit ověřil head, GitHub,
  čisté profily a runtime verified_current. Účtenka vrácena nativnímu
  volajícímu, nikoli portálovým callbackem; hlavní Adam výsledek převzal.
- Důkaz data/private/camino_projects_ui_20261023/release_startupfix_20261024/.

## 2026-11-07 22:42 CET — Kalendář v Komunikaci

Hotovo: Kalendář je v lokálním UI dostupný přes Komunikace → Kalendář vedle
e-mailů. Samostatný odkaz z hlavní lišty přesunutý do stejného rozcestníku;
text úvodu zahrnuje poštu, kalendář a připomenutí.

Rozhodnutí: Míla výslovně požádal o tento přesun. Jde jen o navigaci.

Další krok: samostatně schválené p+n a uživatelské ověření nové navigace.

Navrhované další kroky: pokračovat ve zjednodušení zadávání termínů podle
navazujícího zadání.

Technický důkaz: 27 cílených testů PASS, statická brána PASS.
logs/calendar_navigation_20261107.log,
calendar_navigation_static_20261107.log a calendar_navigation_verified_20261107.log.
Lokální HTML má právě jeden /calendar/ odkaz uvnitř Komunikace a žádný v hlavičce.
HTTP kontrola běžícího Cockpitu stále našla původní umístění; není vydávána za
přejímku nové verze. Kód kalendářového zápisu, data a nastavení se nemění.

## 2026-11-07 23:41 CET — Měsíční agenda pod připomenutími

Hotovo: Lokální Cockpit pod důležitými připomenutími ukazuje nejprve úkoly
a termíny z kalendářů, potom schůzky a další události na příštích 30 dní.
Poslední načtený přehled se zobrazí ihned a čerstvé čtení běží na pozadí;
obnovuje se při návratu a každé dvě minuty viditelné stránky. Nezpomaluje
hlavní status. Datum aktualizace, tlačítko Obnovit, šest položek a rozbalení
zbytku jsou součástí přehledu. Při chybě zůstanou starší údaje s upozorněním.

Rozhodnutí: Míla upřesnil kalendářové termíny a povolil samostatný vývoj.
Čteme pouze již vybrané kalendáře původním podepsaným helperem, bez změny
macOS oprávnění, bez modelového volání a bez zápisu událostí. Typ přebíráme
z ověřené účtenky Samanthy; starší událost lze přes Typ označit pouze pro
tento přehled. Neznámý typ se nehádá podle názvu ani délky, zůstává mezi
ostatními událostmi. Označení je vázané na přesný kalendář, název a čas;
po jejich změně může být potřeba zopakovat. Stejné duplicitní položky
nelze jednotlivě označit. Žádný nový TVBCP nevzniká.

Další krok: samostatně schválené p+n měsíční agendy. Lokální vývoj hotový,
běžící Cockpit tento nový panel ještě neobsahuje.

Navrhované další kroky: po nasazení Mílova přejímka na Macu/iPhonu.

Technický důkaz: plná brána 2896 testů OK (31 SKIP), finálních 347 cílených
PASS včetně skutečných HTTP ochranných scénářů a Node UI kontraktu. Živé
čtení čtyř vybraných kalendářů PASS, 7 událostí, žádný kalendářový zápis;
původní čtečka i writer beze změny. Safari na syntetických datech ověřilo
rozložení, změnu typu 1/8 → 2/7, zachování po obnově a rozbalení zbytku.
Fyzický iPhone nebyl ověřený. Report reports/calendar_agenda_20261107.md;
logs/calendar_agenda_gate_20261107.log, calendar_agenda_targeted_20261107.log,
calendar_agenda_live_read_20261107.log a calendar_agenda_browser_20261107.log.
Předchozí navigace i jednoduché zadávání již nasazené v 0850e6f3, účtenka
1b8a9680c8b54bf7c48895a8267dc924, CI 42418270872 success; staré čekání
na jejich p+n je historie. Nové p+n tímto povoleno není.

## 2026-11-08 11:54 CET — Rychlé Zadání úkolu s upravitelnou hodinou

Hotovo: Lokální karta Komunikace → Kalendář → Zadání úkolu má jediné
textové pole, tři volby den/měsíc/rok a viditelný čas předvyplněný na 09:00.
Text lze zadat klávesnicí nebo systémovým diktováním iPhonu. Jedno stisknutí
Zapsat úkol potvrzuje přesný text, datum, čas a zobrazený cílový kalendář.
Po ověřeném uložení se text vyprázdní a přehled se obnoví i během cooldownu.
Úkol se automaticky klasifikuje mezi termíny. Samostatný odkaz a manifest
ikony míří přímo na tuto kartu; přidání na plochu provede Míla v Safari.

Rozhodnutí: Míla přijal rychlý formulář a 09:00, výslovně doplnil možnost
hodinu změnit. Pásmo Europe/Prague, typ task_deadline, alarmy 24 h/60 min.
Celý text včetně popisu/místa se uloží do názvu; AI nic nerozděluje.
Současný ověřený writer ukládá termín jako minutovou událost; nejde o
nový zápis do Apple Připomínek. Kolize schůzek nejsou bránou úkolu.
Zvolený kalendář se připne revizí/ID a jeho existence/zápisovatelnost se
ověří nativně při zápisu. Žádný Swift rebuild, nový OS souhlas ani model.

Další krok: samostatně schválené p+n lokálně ověřené nové karty.
Živý Cockpit tuto novou kartu ještě neobsahuje.

Navrhované další kroky: po nasazení Mílova přejímka na iPhonu a jednorázové
Přidat na plochu. Skutečný testovací zápis touto kartou zatím nepotvrzený.

Technický důkaz: 378 cílených testů PASS a posledních 5 HTTP/UI PASS; plná brána 2923 testů OK (31 SKIP).
HTTP testy ověřují skutečné host/origin ochrany, formulář, start_url a PNG.
Node scénáře ověřují 09:00, změnu hodiny, přestupný únor, jediný submit,
ztracenou odpověď, restart, status/recover a stejnou identitu při explicitním
opakování nedoručeného požadavku. Soukromá trvalá účtenka vzniká před
nativní akcí; neznámý výsledek se nikdy nepřeklopí na nový create. Jeden
automatický read-only recover řeší opožděné eventIdentifier v rámci téhož
potvrzení; další obnova je ruční a pouze čtecí. Ověřený nativní reader/writer
beze změny, pouze čtecí kontext nového formuláře PASS. Žádný skutečný event
nebyl vytvořen. Browser host unavailable a Safari cgWindowNotFound: fyzická
Mac/iPhone přejímka je otevřená. Ikona vizuálně zkontrolovaná; vlastní
syntetický QA server ukončený, žádná karta prohlížeče nevznikla.
Důkazy: logs/calendar_task_targeted_20261108.log, calendar_task_gate_20261108.log,
calendar_task_live_read_20261108.log, calendar_task_ui_20261108.log.

## 2026-11-08 12:28 CET — Oprava chyby přípravy úkolu před odesláním

Hotovo: Lokální oprava dovolí použít rychlé zadání také v prohlížeči, kde
není dostupné crypto.randomUUID. Identita zadání vzniká přes silné
crypto.getRandomValues. Při prokazatelném selhání před odesláním se pole
neuzamknou, text/datum/čas zůstávají a lze zkusit odeslání znovu. Pokud
se identita stihla uložit, zachová se původní payload a ověřuje pouze
stejný ID. Při nedostupném či nejasném úložišti je blokované jen další
odeslání; text je přístupný pro zkopírování. Kalendářový backend beze změn.

Rozhodnutí: Míla ohlásil zašedlý formulář a zprávu Zadání se nepodařilo
bezpečně uchovat, Neodesláno, Obnov stránku. Nejde o potvrzenou chybu
macOS zápisu. Při prvním agregovaném serverovém auditu nebyla žádná
účtenka zadání. Stejný stav byl reprodukovaný v profilu bez randomUUID
s funkčním úložištěm. Konkrétní schéma adresy Mílova prohlížeče zatím
nepotvrzené; stejný catch původně schovával také chyby zápisu úložiště.
Předchozí obecná rada obnovit stránku mohla ztratit neuložený text; nová
zpráva jej ponechává. Žádný slabý Math.random ani obcházení idempotence.

Další krok: samostatně schválit p+n ověřeného nového opravného commitu. Současný živý základ 6c610287 byl skutečně
Terrou nasazený (d7ac821490a17273e18be1de270b9ba8, 2923, smoke 5/5,
CI 42474671842 success); neprohlašovat opravu za nasazenou.

Navrhované další kroky: po nasazení Mílův retest na stejné adrese.

Technický důkaz: red→green Node regrese HTTP bez randomUUID, test
chyby setItem s editovatelným formulářem a následným jediným POST,
částečného uložení s read-only status a stejným ID, absence silného RNG
bez odeslání. 26 cílených PASS; plná brána 2923 testů OK (31 SKIP).
Důkazy logs/calendar_task_storage_repro_before_20261108.log,
calendar_task_storage_node_20261108.log, calendar_task_storage_targeted_20261108.log,
calendar_task_storage_gate_20261108.log a calendar_task_storage_diagnosis_20261108.log.
Žádný skutečný kalendářový zápis ani změna helperů/grantů/modelů.
Čtecí inventář UI: žádné připojené browser tabs a žádné Safari okno;
přímá přejímka Mílova prohlížeče nebyla dostupná.

## 2026-11-08 14:56 CET — Mazání jednotlivé události z Cockpitu

### Hotovo
- Tlačítko Smazat z kalendáře v měsíční agendě a seznamu schůzek, i po
  úspěšném uložení úkolu nebo události z e-mailu. Potvrzení ukazuje přesnou
  událost; u opakování maže jen tento výskyt. Po ověření se přehled obnoví.
- Nová oddělená mazací část zachovává původní reader/writer. Změněné nebo
  nejednoznačné události a pozvánky s účastníky/organizátorem nemazá.

### Rozhodnutí
- Míla schválil vývoj navržené jednotlivé potvrzované operace. P+n nového
  kroku dosud nezadal. Žádné skutečné události se při vývoji nemažou.
- Nejistý pokus se neopakuje; serverová identita a nativní cílový zámek
  přežijí timeout/pád. Jen čtecí obnova původní účtenky.

### Další krok
- Samostatné p+n; poté jednorázové Povolit mazání na Macu a Mílova přejímka
  potvrzovacího okna, nejprve bezpečně přes Zrušit.

### Navrhované další kroky
- Přejímka vybraného odstranění na Macu/iPhonu. Pozvánky s účastníky řešit
  dál v aplikaci Kalendář; hromadné nebo celé série se nenabízejí.

### Technický důkaz
- 112 cílených testů PASS, 15 scénářů produkční Swift transakce s fake
  EventKit a reálný podpis/self-test v izolaci PASS. Plná brána dle
  logs/calendar_delete_full_gate_20261108.log (3174 OK /31 SKIP); report calendar_delete_20261108.md.
- Nový helper není provozně instalovaný/autorizovaný; původní instalované
  helpery shodné. Skutečný kalendářový zápis/mazání: 0. Bez push/nasazení.

## 2026-11-08 17:30 CET — Oddělení ikon hlavního Cockpitu a rychlého úkolu

### Hotovo
- Hlavní Cockpit a kalendář mají nově společné instalační údaje se startem
  v hlavním přehledu; Nový úkol zachovává vlastní identitu a start formuláře.
  Doplněná nápověda přidání obou ikon zvlášť přes Safari.

### Rozhodnutí
- Míla ohlásil obnovování poslední stránky při přechodu mezi ikonami. Způsob
  jejich vytvoření dosud nepotvrdil; pracovní předpoklad Safari.
- Není přidaný automatický reset při návratu do aplikace, který by mohl
  opustit rozepsaný formulář nebo aktivní operaci. Žádné mazání ikon/dat.

### Další krok
- Samostatné p+n a přejímka na iPhonu s novými odlišně pojmenovanými ikonami
  z přesných stránek / a /calendar/task/. Staré ikony zatím zachovat.

### Navrhované další kroky
- Zopakovat Mílův scénář kalendář → Nový úkol a úkol → hlavní; rozlišit
  novou instalaci, existující starou ikonu a obnovu již běžícího okna.

### Technický důkaz
- 36 cílených testů a statická brána PASS; žádná kalendářová mutace.
  Report cockpit_home_icons_20261108.md a logs/cockpit_icons_*_20261108.log.
- Živý audit: hlavní stránka i kalendář zatím bez manifestu, task s vlastním.
  iOS resume není místně reprodukované; metadata nejsou zárukou resetu okna.
- Předchozí f51f3412 nasazený, CI success a Míla potvrdil funkční mazání.
  Nesouvisející neversionovaný obnovovací TXT se nečte, nemění ani necommituje.


## 2026-11-08 18:22 CET — Hodinové kalendářové návrhy se zachováním ručního průchodu

### Hotovo
- Volitelný doplněk nového e-mailového posouzení připraví schůzku nebo termín
  s původním citačním kontraktem. Není potřeba druhý modelový průchod ani další
  načtení pošty pro otevření připraveného návrhu.
- Stejné tlačítko Do kalendáře předá výsledek do stejného čtyřpolového editoru.
  Původní kolize, výslovný zápis, alarmy 24 h/60 min a čtecí obnova se používají dál.
- Staré karty nemigrují a zůstávají na původní ruční cestě. Existující rozpracovaný,
  nejistý nebo zapsaný návrh má před doplňkem přednost a nelze jej importem přepsat.
- Chybná volitelná citace nezahodí e-mailový koncept; v přehledu zůstává viditelný
  agregovaný problém. Formální pozvánky/opakování dál vyžadují ruční zpracování.

### Rozhodnutí
- Míla schválil navázání na bod 7 s podmínkou zachovat fungující implementaci.
- Doplňující obálka je mimo EmailProposal i jeho potvrzovací digest; starý
  e-mailový editor, archiv a odesílání zachovávají svůj dosavadní kontrakt.
- Výchozí calendar_suggestions=false. Aktuální service.json, modelové role,
  instalovaná hodinová kopie, pomocníci EventKit a jejich OS souhlasy beze změny.
- Ikony c14f2524 jsou odložené, nejde o jejich nové p+n. Chráněný obnovovací TXT
  ani Datův worktree se nemění. Poslední živě ověřený Cockpit je f51f3412.

### Další krok
- Převzít lokální změnu; před zapnutím zvlášť přijmout ruční Mac/iPhone
  průchod a domluvit p+n/registrovaný upgrade vlastní hodinové kopie.

### Navrhované další kroky
- Po kompatibilním Cockpitu i službě teprve výslovně zapnout doplněk pro nové zprávy.
- Na vybraném skutečném e-mailu ověřit správnost návrhu a cenu celého posouzení.
- Změřením porovnat dobu/usage; jeden tah není důkaz stejné ani nižší ceny.

### Technický důkaz
- 214 cílených testů PASS, včetně 20 nových doménových/adapterových scénářů
  a HTTP průchodu, import → kolize → potvrzení → jeden syntetický zápis.
- Existující source_context přemístěný beze změny AST. Browser kontrakty e-mailu
  a kalendářové karty PASS. Závěrečná plná brána 3199 testů OK (31 SKIP); logs/calendar_hourly_full_gate_v2_20261108.log.
- Žádný skutečný modelový test, e-mailový send, kalendářový zápis/mazání, p+n
  nebo servisní aktivace. Skutečná modelová kvalita, spotřeba a fyzická přejímka otevřené.

## 2026-11-09 14:03 CET — Archiv hodinového agenta v Cockpitu

**Hotovo:** Lokální Archiv nyní zobrazí i zprávy dříve uložené po potvrzení karty hodinového agenta; funguje hledání, detail a otevření vloženého PDF.

**Rozhodnutí:** Číst obě stávající úložiště společně, bez migrace a opakovaného ukládání. Původní odkazy zůstanou stabilní. Agentovy přílohy číst z originálu; nepropojovat cizí dokument jen podle UID.

**Další krok:** Samostatně autorizovat p+n a pak ověřit skutečný Archiv na Macu/iPhonu.

**Navrhované další kroky:** Žádné další změny; doručení Pushcut na telefon zůstává samostatné pozorování.

**Technický důkaz:** 30 cílených testů PASS, syntetické HTTP přes skutečné routy, nalezené skutečné uložené vyúčtování, vložené PDF čitelné a stejné otisky souborů před/po. Plná brána 3296 testů OK (31 SKIP). Report `reports/email_archive_bridge_20261109.md`. Riziko/hranice: změna je lokální, živý Cockpit zatím používá starý reader; fyzická přejímka dosud neproběhla.

## 2026-11-09 20:46 CET — Splnění a editace položek kalendáře

**Hotovo:** V místním kalendáři a agendě jsou Splněno a Editovat. Splněná položka zmizí pouze z Cockpitu a zůstane započítaná při kontrole kolizí. Předvyplněný formulář změní původní název, datum a čas; Zrušit nic nezapisuje.

**Rozhodnutí:** Splnění se pamatuje soukromě podle konkrétního obsahu/výskytu. Editace použije nový samostatný podepsaný helper, stávající reader/create-only writer/delete binárky zůstanou zachované. Jen tento výskyt, bez pozvánek s účastníky nebo organizátorem; poznámky, místo, pásmo a alarmy se nemění. Nejasný výsledek lze pouze ověřit, jiná editace/smazání počká.

**Další krok:** Samostatně autorizovat p+n; po nasazení jednou zvolit Povolit úpravy na Macu a potvrdit OS přístup.

**Navrhované další kroky:** Potom provést Mílou určenou skutečnou editaci a přejímku na Macu/iPhonu včetně iCloud synchronizace.

**Technický důkaz:** Cílené Python/HTTP/JS testy PASS, skutečná Swift transakční logika proti in-memory EventKit a izolovaný podepsaný build/7 self-test kontrol PASS. Mobilní headless Edge prošel předvyplněním, stornem a novým otevřením, editací a skrytím; šířka 390 px bez přetékání. Plná brána 3320 testů OK (31 SKIP). Report `reports/calendar_complete_edit_20261109.md`. Rizika: dosud bez nového OS oprávnění a bez skutečné kalendářové mutace; fyzická přejímka/iCloud otevřené. Nativní nejasný zápis bez ověřitelných ID vyžaduje ruční servis, neopakuje se.

## 2026-11-09 22:09 CET — Přerušené vydání a ochrana spouštěče

**Hotovo:** Datův commit je zachovaný v merge1395956d. Lokálně opravený spouštěč už při aktivním p+n neukončí starší běžící Cockpit; nejistý stav restart blokuje. Otevření existující verze zůstává možné, autorizovaný restart publikačního workeru se nemění.

**Rozhodnutí:** Nevydávat restartem načtený kód za potvrzený push/deploy. Původní účtenku nepřepisovat a po nejasném výsledku automaticky nespouštět nové předání. ScienceNews role/model/plánovač i provozní import zůstávají bez aktivace.

**Další krok:** Dokončit bránu/checkpoint ochrany a předložit Mílovi přesný nový balíček k novému potvrzení p+n.

**Navrhované další kroky:** Po potvrzeném vydání teprve samostatná provozní UI/modelová přejímka podle science_news.md.

**Technický důkaz:** Původní integrační brána 3365 OK/31 SKIP, 161 cílených a izolovaný mobilní browser PASS. Oprava spouštěče 77 cílených PASS; její plná brána PASS: 3370 testů / 31 SKIP (546,298 s). GitHub 5ea9af40, veřejný nový HTML/API i lokální 1395956d shodné, ScienceNews initialized=false/activated=false. Logy a přesná časová osa v reports/science_news_release_interruption_20261109.md. Riziko: původní vydání nemá dokončenou publikační/protection účtenku; žádný nový placený pokus nesmí vzniknout bez dalšího pokynu.


## 2026-11-10 10:58 CET — Potvrzení kalendářové úpravy po návratu upozornění v jiném pořadí

**Hotovo:** Původní reálná úprava je ověřená a bezpečnostní blokace se uvolnila bez dalšího zápisu. Oprava porovnává stejná upozornění bez závislosti na jejich pořadí, skutečnou změnu dál odmítá. Rozhraní umožní obnovit systémový přístup a ověřovací lišta je viditelná i po scrollu.

**Rozhodnutí:** Míla prioritně nahlásil bug při potvrzení původního systémového upgradu. Původní nejasný save se neopakuje. Již zadané nasazení Datova commitu pokračuje spolu s opravou kalendáře; páteční aktivace a rozpočet zůstávají oddělené.

**Další krok:** Dokončit společnou plnou bránu, lokální checkpoint a registrované Terra p+n.

**Navrhované další kroky:** Mílova přejímka editace další jím vybrané položky na používaném zařízení; automatiku ScienceNews povolit až samostatnou dohodou.

**Technický důkaz:** Native reálný recover: edited_verified, calendar_writes=false, jediná shoda obou ID, všechna zachovávaná pole stejná, alarm_order_normalized=true. Původní update byl jediný. Swift FAIL→PASS, 87 cílených a mobilní headless fixture PASS; společná plná brána PASS: 3406 testů / 31 SKIP (620,186 s). Pošta už kompatibilně upgradovaná s identickým business digestem a 95 položkami. Důkazy v reports/calendar_edit_alarm_order_recovery_20261110.md a reports/email_science_role_upgrade_20261110.md.


### 2026-11-12 09:33 CET — Příště nezobrazovat: čárka ve jménu odesílatele

**Hotovo:** Lokálně opravené uložení a filtrování pravidla pro jednoho odesílatele s čárkou ve zobrazovaném jménu. Chyba u této volby je viditelná přímo u tlačítka; další vědomý pokus zůstává možný.

**Rozhodnutí:** Míla zadal vývoj a rovnou p+n. Přijímá se jen jednoznačná koncová mailbox adresa, nikoli první položka z více skutečných adres. Živé pravidlo se bez nového kliknutí nevytváří; žádné označení/mazání ve schránce, změna modelu ani další e-mailové posouzení.

**Další krok:** Dokončit statickou bránu, commit a jedno registrované p+n s plnou publikační bránou project-email-cases→Cockpit; po vydání obnovit stránku a uživatelsky vyzkoušet původní tlačítko.

**Navrhované další kroky:** Fyzická iPhone přejímka lokální hlášky.

**Technický důkaz:** 121 cílených PASS: reálný HTTP kontrakt a Node chyby serveru/sítě vedle akce, dvojklik, restart, vrácení skrytých zpráv, zachování důležité karty, účtu a přesné adresy; skutečné víceadresové a skupinové hlavičky se odmítají. Čtecí náhled konkrétní uložené karty PASS beze změny stavu. Report reports/email_visibility_sender_20261112.md; plná brána a následná publikace doložené odděleně.


## 2026-11-12 10:37 CET — Ruční ovládání hlídaných e-mailových záležitostí

**Hotovo:** Lokální formulář, přepínač Hlídání/Vyřízeno, úprava a obnovení téže
záležitosti, oddělený přehled a historie. Zdrojový e-mail lze výslovně zobrazit
z uložené cache i po skrytí karty; předem se ověří jeho původní identita.

**Rozhodnutí:** Míla zadal další krok po auditu nedokončeného hlídání. Adam
převzal zachované kontrakty a doplnil UI přímo; neobnovoval neúspěšný placený
vývojový pokus. Nové datum se vyplňuje výslovně. Jde pouze o ruční evidenci,
automatické párování/kontroly a nové p+n tímto krokem nespouští.

**Další krok:** Etapa3 — přiřazování doložených odpovědí a hodinové kontroly
termínů i bez nové pošty.

**Navrhované další kroky:** Obsahové návrhy dalšího kroku; následné samostatně
schválené vydání a servisní integrace; fyzická přejímka na Macu/iPhonu.
Samostatný e-mailový TVBCP nadále vyžaduje dohodu; nevznikl nový obecný dokument.

**Technický důkaz:** Node kontrakt původně FAIL kvůli chybějícímu UI, nyní PASS:
dvojklik, konflikt, starý GET, ztracená odpověď, reload bez druhého POST,
503, chybějící sessionStorage, bezpečný text a pražské DST.30 doménových/HTTP
scénářů PASS; reálný headless Edge390×844 a1280×1000 PASS, včetně celé lifecycle
a zdroje po skrytí. Plná brána PASS: 3529 testů /31 SKIP (516,847 s).
Přesné důkazy data/private/email_followups_ui_20261112/, redigovaný report
reports/email_followups_ui_20261112.md. Žádná skutečná pošta, SMTP, IMAP,
kalendářový zápis, modelová role, služba ani Data worktree se neměnily.


## 2026-11-12 10:58 CET — Finální společný balíček pro jedno Terra p+n

**Hotovo:** Funkčně nové ruční e-mailové UI aae687fb a Datovy HA-01/02/03
5d9c1497,7b77aba2,045936f9 jsou společně na main. Zbývající staré větve
jsou propojené pouze historicky: půdorys4ea5b01e má přesně stejný stable
patch-id jako již převzatý58a18e68 (c13a5067bd2855a44a068dc7e249c8981335f2d8).
Současné názvy návrhů, bezpečnostní úpravy a ostatní novější kód Ateliéru
zůstávají zachované. Přípravné commity8f64dca7/9d89446b mají dokončenou
náhradu v aae687fb: všechny kontrakty přešly do kanonického UI, které navíc
nemá nepotvrzený automatický výchozí termín. Historické propojení nepřenáší
žádný starší zdroj ani nepřepisuje dnešní implementaci.

**Rozhodnutí:** Výslovné Mílovo p+n všech hotových commitů se provede jednou
registrovaným submit_release(wait=True), v aktuálním project-email-cases,
společný cíl Cockpit Samanthy. Request combined-finished-work-20261112-v1,
job4242cf7f5bdb6b88724e635cde31b443. Schválený head se doplní až po finálním
lokálním merge commitu a zarovnání čistých profilů. Žádná změna modelové
politiky, automatického monitoru, systémové služby nebo placený vývojový pilot.

**Další krok:** Dokončit finální celkovou bránu, lokální checkpoint a jediné
p+n; výsledek jednou ověřit z původní účtenky a živého HTTP.

**Navrhované další kroky:** Lidská Mac/iPhone přejímka; e-mailová etapa3 a
Human–Adam HA-04 až jako další vývoj. Samostatný e-mailový TVBCP zůstává
nedohodnutý; aktualizují se existující správné handoffy a Cockpit/Layer TVBCP.

**Technický důkaz:**201 integračních testů PASS; zvlášť shodná bezpečnostní
regrese v Python3.11 PASS. Nový dispatcher ověřen skutečným initialize a
model/list na sdíleném serveru0.167.0 bez nového thread/start/turn/start.
Historické merge ponechávají app/scripts/tests bytewise stejné proti8d05aac2.
Finální plná lokální brána PASS: 3602 testů,31 SKIP, 507.039 s.
Výsledková autorita: reports/combined_finished_work_release_20261112.md a
původní privátní job/receipt. Zápis vzniká před publikací, není účtenkou
nasazení. Při nejistotě se původní job dohledá, nepodává se nový požadavek.


## 2026-11-12 13:26 CET — Vazby odpovědí a kontrolní časy bez opakování posouzení

**Hotovo:** Lokálně dokončená etapa3. Správné zprávy mají doloženou vazbu;
nejasné zůstávají k ruční kontrole. Záležitost uchová podnět i při chybě modelu,
vyřízení zastaví další podněty a znovuotevření nepřehraje starou generaci.
Kontrola termínu funguje bez nové pošty i nad dokončeným mailovým slotem.
UI rozlišuje ověření zdroje, neověřenost a běh kompatibilního workeru.

**Rozhodnutí:** Míla vrátil Adama k e-mailům; HA-05 patří Datovi. Tento krok
nepovoluje nové publikování, aktivaci doplňku ani upgrade vlastní hodinové kopie.
Využívá se původní služba/okno07–22, bez nové role, modelového volání či timeru.
Samostatný e-mailový TVBCP zůstává nedohodnutý, nezaložený.

**Další krok:** Etapa4 — validovaný obsahový návrh hlídání v témže běžném posouzení.

**Navrhované další kroky:** Integrační vydání a registrovaný servisní upgrade
se samostatným schválením; potom malé skutečné případy a fyzická Mac/iPhone přejímka.
Placený pilot vyžaduje konkrétní rozsah a rozpočet.

**Technický důkaz:**454 cílených PASS včetně skutečného HTTP a Node DOM kontraktů.
Přesný zdrojový readback/CAS, dvojí monitor, simulované selhání přijetí, atomická vazba před
kurzorem, generic-cache eviction, chybná epocha/backlog, žádné druhé posouzení,
absence bez zdrojového důkazu odmítnutá a starý worker/rollback bez falešného Běží.
Plná regrese PASS:3670 testů /572,074s,31 SKIP; finální čtecí zpřesnění následně478 cílených PASS /32,772s, viz report. Důkazy mimo Git: data/private/email_followups_step3_20261112/.
Bez skutečného IMAP/SMTP/modelu, kalendáře, aktivace a změn Datovy kopie.


## 2026-11-12 14:27 CET — Doložený další krok a ruční rozhodnutí o souvislosti

**Hotovo:** Lokálně hotová etapa4 nad předchozími vazbami/termíny. Návrh ukazuje
citaci a nejistoty, lze jej převzít, upravit či odmítnout. Převzetí neuzavírá
záležitost. Nejasnou zprávu lze přesně přiřadit nebo odmítnout; nové přiřazení
neopakuje posouzení a neprovede skryté sloučení dvou věcí.

**Rozhodnutí:** Míla schválil pokračování vývoje před publikací. Jedno běžné
posouzení s volitelným rozšířením; žádná nová role, nastavení služby, další tah,
placený pilot ani automatická odchozí akce. HA-05 je Datův proud.

**Další krok:** Dokončit výslovně zadané registrované p+n všech dokončených commitů včetně Datových a bezpečný úklid repa.

**Navrhované další kroky:** Registrovaný upgrade kompatibilní hodinové kopie
se zachováním stavu, vědomé zapnutí monitoru a malý skutečný případ;
syntetický živý modelový pilot až s konkrétním rozpočtem; fyzická Mac/iPhone přejímka.
Samostatný e-mailový TVBCP dál není dohodnutý a nevzniká náhradní dokument.

**Technický důkaz:**587 cílených PASS, Node/HTTP, citace/strict schema/jeden turn,
stará revize a source/basis/generation drift, pause uprostřed posouzení, neplatný
volitelný výstup bez ztráty EmailProposal, restart/uncertainty bez retry,
atomické rozhodnutí více věcí, generic-cache eviction a CSRF PASS. Skutečný
headless Edge390×844 a1280×1000, bezpečný text a šířky tlačítek PASS.
Finální plná brána PASS:3709 testů /538,314s,31 SKIP. Syntetické bytes/turns měření není důkaz stejné ceny.
Bez skutečného IMAP/SMTP/modelového pilotu, změny rolí, upgradu, aktivace nebo Datovy kopie.

## Obnova po /new — 2026-11-12 17:56 CET

E-mailové etapy1–4 vydané v614abe8b; Terra job4365c4ba67f01d3cf4eb3dde9ae1eaec
completed,3730 testů, smoke5/5. Hodinová73edf4c8 a monitor aktivované/ověřené.
Předání: handoffs/continuous_personal_agent_2026_11_04.md. Aktuální čtecí snímek:
dvě aktivní záležitosti (waiting, source_binding_unverified), jedna vazba potřebuje
přesné ověření v potvrzeném kontextu. Další živá přejímka A+C podle TXT v Downloads:
Samantha_hlidani_emailu_testovaci_scenar_2026-11-12.txt. Neopakovat vydání/aktivaci.
Autosave čerstvý, jeden watcher, bez poslední chyby; SSD28,7 GiB vyžaduje budoucí
samostatný bezpečný úklid. Soukromá data a Datův HA-06 zachované.


## 2026-11-14 14:26 CET — Otevírání aplikací z ikony Cockpitu a ruční návrat

Hotovo: Připravená místní oprava. Webové aplikace v katalogu používají
běžné odkazy do nového okna bez openeru. Pomocné otevření po asynchronním
dotazu už nerecykluje pojmenované popup okno přes about:blank; vždy
ponechá viditelný skutečný odkaz. Desktopové spouštění a ScanDocu zachované.
V hlavní liště a v dialogu Webové aplikace přidaný přímý GET formulář
Znovu otevřít Cockpit, který funguje bez JavaScriptu a drží stejný původ.
Nové načtení je výhradně na výslovný klik; upozornění uvádí ztrátu
neuloženého rozepsaného textu. Žádné resetování stránky při resume.

Rozhodnutí: Míla hlásí uváznutí ikony na poslední stránce a opakované
selhání startu Vocabulary EN z HTTPS Cockpitu. Live katalog stále vrací
stejnou veřejnou HTTPS GitHub Pages adresu. Samotné HTTP/HTTPS Cockpitu
nevysvětluje rozdílný výběr A; možný oddělený datový kontext Safari a
Home Screen aplikace. Přesný typ ikony, chování chyby a původní A na
Mílově zařízení zatím nepotvrzené. WebKit dokládá oddělení website data.

Další krok: Po checkpointu samostatně potvrdit nasazení do běžícího Cockpitu.
Předchozí p+n Vocabulary EN bylo Pages a tuto novou runtime opravu nepokrývá.

Navrhované další kroky: Fyzicky zopakovat otevřít Vocabulary → návrat →
znovu otevřít ze stejné ikony. Pokud původní A bude přístupné, exportovat
jeho zálohu z původního kontextu a teprve pak načíst do zvolené cesty.
Starou ikonu ani data webu nemazat. Obnova A není doložená.

Technický důkaz:30 cílených Python testů včetně4 nových Node scénářů
pro nativní odkazy, opakované otevření a neplatná/stará okna; GET bez
mutací a zachování manifestu. Finální log cockpit_web_navigation_targeted_final_20261114.log.
Oprava nemění localStorage/sessionStorage, klíče profilů, PWA identity,
Tailscale, HTTPS, data knihovny nebo knihovní API. Rozsah project-cockpit,
existující TVBCP tvbcp/workstreams/project-cockpit.md.

Závěrečné místní ověření:30 Python testů PASS /6,835s včetně4 nových
Node scénářů. Rychlá statická brána PASS a git diff --check bez chyb.
Nejde o fyzické ověření iPhonu ani o potvrzenou příčinu/obnovu výběru A.
Nové nasazení běžícího Cockpitu se samostatně potvrzuje; žádný restart,
push ani deploy touto lokální opravou neproběhl.


## 2026-11-14 15:14 CET — Jediný vstup do HTTPS Cockpitu v Safari

Hotovo: Místně připravené přesměrování starého vzdáleného HTTP vstupu
na již existující soukromou HTTPS adresu. Hlavní Cockpit i přehled kalendáře
nyní žádají režim běžného prohlížeče. Předchozí nativní odkazy aplikací
a ruční tlačítka Znovu otevřít Cockpit zůstávají součástí balíčku.

Rozhodnutí: Míla schválil vývoj jedné cesty: ikona jako záložka Safari →
HTTPS Cockpit. Přechod má nastat hned při vstupu, ne až při spuštění kamery
nebo uprostřed rozepsaného formuláře. P+n až po dokončení Willovy práce;
tento krok nepovoluje restart nebo změnu běžící síťové konfigurace.

Další krok: Po vlastním lokálním checkpointu počkat na dokončení Willovy
práce. Potom znovu auditovat společný main, integrovat oba vlastní commity
z větve data/cockpit-web-navigation-20261114 se zachováním nových Willových
změn a provést registrované p+n cíle Cockpit. Předchozí checkpoint 50f113f5
obsahuje nativní odkazy a ruční návrat; nynější navazující checkpoint HTTPS.
Žádný push, nasazení ani restart tímto krokem neproběhl.

Navrhované další kroky: Po nasazení jednorázově přidat hlavní HTTPS stránku
jako záložku Safari s vypnutým Otevřít jako webovou aplikaci; pokud se volba
na daném iOS ukazuje. Stará instalovaná ikona se tím sama nepřevede.
Nejprve ponechat starou ikonu a data kvůli původnímu výběru A. Ověřit na
iPhonu otevření Vocabulary → návrat → opětovné otevření, případně export
původního A a vědomé načtení do zvoleného kontextu. Obnova A není doložená.

Technický důkaz: 41 cílených Python testů PASS / 9,854 s, včetně skutečných
HTTP scénářů a předchozích Node navigačních testů. Finální plná brána
PASS: 3890 testů / 1013,138 s, 31 SKIP. Všech 13/13 finálních zdrojových souborů
obou vlastních kroků bajtově shodných se zmrazeným manifestem tohoto běhu.
Po této bráně už měněná pouze dokumentace a privátní účtenka, nikoli kód.

Kontrakt: Jen GET / s navigačními hlavičkami na vzdáleném Host :8770.
Dočasné 302 + no-store, query zachovaná, fragment ponechaný prohlížeči.
API, POST, lokální přístup, jiné porty a již použitý HTTPS host beze změny.
Cíl pochází výhradně z read-only Tailscale serve status --json: privátní
HTTPS 443 root proxy na 127.0.0.1:8770, bez Funnel a nejednoznačného cíle.
Host/forwarded hlavičky ani query cíl neurčují. CLI timeout 2 s, paměťová
cache 60 s, po chybě 10 s; bez ověřené konfigurace zůstane původní stránka.
Žádné automatické generování certifikátu nebo změny Serve. Skutečné
jméno tailnetu se nezapisuje do Gitu ani do cache souboru.

Identita hlavního manifestu id/start/scope / zachovaná, display=browser;
Apple capable=no na hlavním Cockpitu a kalendářovém přehledu. Samostatný
Nový úkol /calendar/task/ má dál vlastní identitu a standalone režim.
Žádné mazání nebo migrace místních dat, změny profilových klíčů,
knihovního formuláře, ISBN kamery či Willových souborů v main.

Meze: Testy prokazují serverový/klientský kontrakt, nikoli chování staré
ikony či fyzickou kameru Mílova iPhonu. iOS 26 může při Přidat na plochu
nabídnout webovou aplikaci jako výchozí i přes metadata; vypnout příslušnou
volbu je uživatelský krok. Nasazený runtime zatím tuto místní změnu nemá.
Důkazy: logs/cockpit_https_entry_targeted_final_20261114.log,
logs/cockpit_https_entry_full_gate_final_20261114.log a privátní zdrojový manifest
v data/private/cockpit_https_entry_20261114/.

Čtecí ověření skutečné konfigurace 14:57 CET: nový resolver přijímá
stávající privátní HTTPS Serve. Žádná změna sítě, hostname redigovaný;
privátní discovery_verification.json. První plný běh byl vědomě přerušen
před dokončením kvůli normalizaci lokální adresy s koncovou tečkou;
finální zdroje mají rozšířený lokální test a vlastní nový celý běh.


## 2026-11-14 15:39 CET — Společné schválené vydání Cockpitu

Hotovo: Sloučené dvě dokončené větve a361 cílených PASS.

Rozhodnutí: Celý místní balíček p+n přes centrální Terru.

Další krok: Jediný registrovaný submit_release s wait=True, čerstvá plná
brána a ověření přesné účtenky, GitHub a skutečně servírovaných zdrojů.

Navrhované další kroky: Fyzický iPhone pilot knih a otevírání aplikací.

Technický důkaz: logs/combined_release_integration_targeted_20261114.log;
Míla výslovně schválil úplné p+n přes Terru. Integrované oba Datovy commity
50f113f5/a356e51d a oba knihovní34b34a54/b5f7ee7e. Společný cíl je registrovaný
runtime Cockpit, projekt project-cockpit. Kontrolní otisk složeného frontendu
přepočítaný po sloučení;361 cílených integračních testů PASS.
Samostatné Datovy worktrees zachované. Síťová konfigurace, místní výběry A,
živé knihy ani aktivace e-mailového agenta se při integraci nemění.

Autoritativní stav tohoto vydání určuje jediná trvalá účtenka požadavku
all-local-cockpit-20261114-total-v1 a privátní souhrn
data/private/combined_release_20261114/runtime_receipt.json.
Při obnově chybějící účtenka neznamená neprovedený push/deploy: ověřit stejný
job a živý stav, nic automaticky neopakovat. Tento zápis sám není potvrzením
publikace. Po potvrzeném vydání zbývá fyzický iPhone pilot knih a nové
otevírání aplikací; původní ikonu/data ani výběr A nemazat.


## 2026-11-14 16:02 CET — CLI režim při čtení HTTPS konfigurace

Hotovo: Minimální oprava čtecího subprocessu a90 cílených PASS.

Rozhodnutí: Dokončit už schválené úplné nasazení bez změny síťové konfigurace.

Další krok: Nový přesný registrovaný job opravy a živé HTTP302.

Navrhované další kroky: Fyzická přejímka iPhonu, zachovat původní data.

Technický důkaz: První společné p+n potvrzené:9b846f75, Terra job79c8b5b1ddac34d3714b0cd826f6b7ab,
push/deploy confirmed,3899 testů PASS/661,2s, smoke5/5 a chráněné služby beze změny.
Živý HTML odpovídá zdroji a ISBN vrací Beletrie. Následná živá kontrola starého
HTTP vstupu odhalila chybějící CLI režim Tailscale pod launchd. Terminálový
resolver fungoval; bez TERM/TERM_PROGRAM/TAILSCALE_BE_CLI reálná GUI binárka
vrátila exit0 a neplatný JSON. S explicitním CLI režimem validní JSON.

Oprava: pouze čtecí subprocess serve status --json dostane ve vlastní kopii
prostředí TAILSCALE_BE_CLI=1. Rodičovské prostředí, Serve, síť, certifikáty,
PWA identity, soukromá data a aktivace agentů beze změny.90 cílených testů PASS,
včetně skutečného procesu v minimálním syntetickém prostředí a ochrany rodiče.
LL-072 je opakovatelný podklad; nepřenášet celé terminálové nastavení do služby.

Dokončení opravy má vlastní nový registrovaný požadavek
all-local-cockpit-20261114-https-cli-v1 a privátní autoritativní účtenku
data/private/combined_release_20261114/https_cli_fix_receipt.json.
Původní úspěšný job se neopakuje. Stav nové opravy a finální živé HTTP302,
HTTPS, HTML a katalogové ověření určují tato účtenka a live_verification.json.
Při nejistotě číst stejný job, nikoli znovu spouštět vydání. Fyzický iPhone
pilot a případná obnova A zůstávají samostatné, původní data/ikonu nemazat.


## 2026-11-14 20:48 CET — Čitelná tlačítka pošty na mobilu, místně

Hotovo: Akce důležitých zpráv se na390px řadí do dvou sloupců; na320px
pod sebe. Původních46×256px je nyní154×44–58px. Text se neláme po písmenech.
Rozhodnutí: Malá oprava prokázané CSS chyby v rámci Mílova zadání UI pošty;
pořadí/názvy/handlery, editor odpovědi, schvalování a backend beze změny.
Další krok: Upřesnit další konkrétní potíže UI od Míly. Tato oprava je místní;
nové p+n poštovního UI není zadané, fyzická telefonní přejímka zbývá.
Navrhované další kroky: Po UI poštovní A+C podle TXT v Downloads.
Technický důkaz:26 frontendových PASS a browser320/390/1280 ze skutečného
místního HTML,0 produkčních POST/výjimek/přetékání. Desktop a editor597px
shodné s původním stavem; finální statická brána před commitem. Report
reports/email_mobile_actions_20261114.md; soukromé důkazy email_mobile_ui_20261114/.
Čtecí živý snímek 2026-11-14 20:48 CET: monitor configured/worker_recent=true,
active=0/completed=4; neodvozovat dnešní stav ze snímku12.11.
UI kryje existující Cockpit handoff/TVBCP. Samostatný e-mailový TVBCP není
dohodnutý; celý poštovní projekt se tím neuzavírá a nový TVBCP nevzniká.


## 2026-11-14 21:03 CET — Kompaktní hlídání a přehlednější akce pošty

Hotovo: Hlídaný e-mail a aktivní záležitost se sbalí na název a Hlídáno;
rozbalením zůstane dostupný celý obsah a akce. Akce zprávy jsou ve schválených
dvou řadách, méně časté pod Další akce. Refresh drží ruční rozbalení.
Rozhodnutí: Míla schválil návrh tlačítek a výslovně doplnil sbalení hlídání.
Další krok: Samostatně schválené p+n UI a fyzická telefonní přejímka.
Navrhované další kroky: Po UI poštovní A+C podle TXT v Downloads.
Technický důkaz:51 cílených PASS, browser320/390/1280, sbalené karty70px,
klávesnice/touch, create/refresh/complete a koncept ověřené;0 produkčních POST.
Stavy Ke kontrole, neověřený běh a odeslání zůstávají viditelné. Backend,
ID/digesty/potvrzení beze změny, žádný nový model/timer/aktivace. Podrobně
reports/email_compact_ui_20261114.md. Místní vývoj, bez push/nasazení/iPhone QA.
UI kryje stávající Cockpit TVBCP; samostatný e-mailový TVBCP není dohodnutý.


## 2026-11-14 21:14 CET — Schválené vydání mobilního UI pošty

Hotovo: Obě UI úpravy a cílené přejímky jsou připravené k publikaci.
Rozhodnutí: Míla výslovně zadal „OK, nasaď svoji práci.“ Balíček obsahuje
3c306c20 a1a5b7a07 + tento bezpečný publikační zápis; žádnou další funkční změnu.
Další krok: Jediné registrované p+n project-email-cases do runtime Cockpitu.
Navrhované další kroky: Po potvrzeném vydání fyzický iPhone a poštovní A+C.
Technický důkaz:51 cílených, finálních26 frontendových a browser320/390/1280
PASS. Stabilní request email-compact-ui-20261114-v1, job f7c6646a07a469b8a5ccd7314b4c2cab.
Autoritativní výsledek: data/private/email_compact_ui_20261114/release_receipt.json
+ release_live_verification.json. Tento zápis není tvrzením o výsledku.
Při nejistotě ověřit stejný job; nic automaticky znovu nespouštět. Původní
knihovní job3f40788a a aktivace pošty se neopakují. Samostatný e-mailový TVBCP
zůstává nedohodnutý; tento publikační UI krok kryjí existující Cockpit dokumenty.


## 2026-11-14 22:03 CET — Potvrzené vydání poštovního UI a obnovené předání

Hotovo: Přehlednější mobilní akce a sbalování hlídaných zpráv i záležitostí
juž běží v Cockpitu. Úspěšný konec původního vydání je nyní doplněný do předání.
Rozhodnutí: Míla schválil doplnění dokumentace a vydání Datových významových
karet Vocabulary EN; toto doplnění neopakuje vydání ani aktivaci pošty.
Další krok: Fyzicky ověřit E-maily k řešení na iPhonu.
Navrhované další kroky: Potom živý test A+C podle TXT v Downloads; před ním
nový čtecí audit monitoru. Žádný testovací send ani aktivace touto obnovou.
Technický důkaz:2ed8f750, původní job f7c6646a07a469b8a5ccd7314b4c2cab
completed, push/deploy confirmed,3918 PASS a smoke5/5. Uložené ověření HTTPS
potvrzuje přesnou shodu; dnešní čtecí status potvrzuje tentýž dokončený job.
Původní release_receipt.json a release_live_verification.json jsou v privátním
email_compact_ui_20261114/. Fyzický iPhone neověřený; caller účtenka převzatá,
portálový returned_to_adam není potvrzený. Samostatný e-mailový TVBCP nevzniká.


## 2026-11-15 14:00 CET — Ověření celodenní události po zápisu z pošty

**Hotovo:** Místní oprava rozpozná oba doložené nativní konce stejné celodenní
události: půlnoc a23:59:59. Zachovává skutečné nativní end i identitu, přehled
má správné výlučné end_day. UI nabídne nový helper/grant i u původního unknown.

**Rozhodnutí:** Míla výslovně schválil opravu po čtecí diagnóze. Původní UUID
a journal zůstávají; žádný další create. V2 zdroj ponechává dosud běžící
helper funkční a jeho produkční přepnutí se provede samostatně.

**Další krok:** Potvrzené p+n, nový produkční helper/grant na Macu a pouze
read-only recover stejné původní operace. Neznámý zápis se bez důkazu neuzavírá.

**Navrhované další kroky:** Po dočtení uživatelská Mac/iPhone přejímka; žádná
nová testovací událost ani automatický zásah do iCloudu nejsou součástí vývoje.

**Technický důkaz:** Původní Swift regrese FAIL, v2 PASS v21 in-memory scénářích;
238 integračních PASS, isolated signed build/6 self-test PASS. Nový pouze čtecí
probe authorization_required/not_determined, calendar_writes=false. Plná
závěrečná brána a commit pouze v private completion.json podle reportu
calendar_all_day_verification_20261115.md. Bez skutečného PASS se krok neuzavírá.
Samostatný e-mailový TVBCP nevzniká; tento společný kalendářový/UI krok kryje
existující Cockpit TVBCP. Žádný nový model, kalendářový zápis ani p+n.


## 2026-11-16 21:32 CET — První balíček společné Samanthy

**Hotovo:** Telefon a monitor mohou sdílet samostatný rozhovor, připojit se
jednorázovým kódem a předávat rozepsanou otázku. Pozdní telefon nepřepíše ruční
opravu z Mintu. Obnovení stránky ani nejisté HTTP neodešlou otázku podruhé.
Plán všech dalších balíčků je ověřeně uložený jako TXT v Downloads.

**Rozhodnutí:** Míla schválil první balíček iPhone / Cockpit / Mint a přednostně
Datovo p+n. Zachovává se App Server a dosavadní model; samostatný provozní chat
nemění vývojové rozhovory. Diktování přes mikrofon klávesnice, bez placeného
živého hlasového režimu. Propojení nástrojů až v dalších přijatých balíčcích.

**Další krok:** Po samostatném potvrzení nasadit a fyzicky přejmout první balíček.

**Navrhované další kroky:** Knihovní hledání s náhledy; ukládání článků, receptů
a míst po dohodě; kalendářové návrhy; prohlížeč ovládaný na monitoru.

**Technický důkaz:**335 cílených PASS, dva skuteční JS klienti přes HTTP,
souběžné odeslání pouze jednou, reload, pozdní GET a offline/online. Skutečný
App Server přijal oddělené připojení bez modelové otázky. Brána/commit jsou v
private shared_chat_20261116/completion.json. Fyzický iPhone/Mint, živá modelová
odpověď a p+n tohoto balíčku otevřené. Nejasný tah po restartu zůstává blokovaný
bez automatického retry. Datův již vydaný7278e110 se neopakuje.


## 2026-11-17 09:00 CET — Místní oprava ukládání editace kalendáře z přehledu

Hotovo: Otisk původní události nově nezávisí na pořadí stejných upozornění.
Odmítnutí zastaralé či blokované úpravy zůstane viditelné přímo v editoru,
i když hlavní přehled mezitím vymění původní řádek. Takový požadavek je konečný;
Uložit zůstává nedostupné, Zavřít uvolní editor. Nejisté doručení má původní
recovery a nikdy neopakuje zápis.
Rozhodnutí: Míla nahlásil nefunkční uložení na úvodní stránce při funkčním
samostatném kalendáři. Oba používají tentýž editor/helper. Opravuje se nestabilní
otisk a viditelnost odmítnutí, nikoli ochrana skutečně změněné události.
Další krok: Samostatně schválené p+n, pak povolit sestavení opraveného helperu
v kalendářovém UI na Macu a fyzicky přejmout jednu Mílou vybranou úpravu.
Navrhované další kroky: Potom pokračovat přejímkou Samanthy iPhone/Mint.
Technický důkaz: Dva nové regresní testy FAIL→PASS;38 cílených PASS.
Pět skutečných pouze čtecích inspect stejné události vrátilo dva otisky, žádný
calendar write. Swift reprodukuje obrácení pole mezi preview a apply; skutečná
změna alarmu stále odmítnutá před save. Headless Edge ověřil obě obrazovky a
viditelné odmítnutí po odpojení původního řádku, včetně390px snímku. Oddělený
SDK build/podpis/7 self-test PASS v /private/tmp, bez grantu a přístupu ke
kalendáři. Produkční helper/bundle a původní žurnály nebyly přestavované.
Konečná programová brána/commit: data/private/calendar_home_edit_20261117/completion.json.
Podrobnosti technical/calendar_edit_identity.md. Bez nového push/nasazení či
skutečné testovací editace. Samostatný TVBCP nevzniká.

Předchozí balíček společné Samanthy e6d68786 je již vydaný: původní job
0f148dc4a25a18a2477d22423da44ae4 completed, push/deploy confirmed, smoke5/5,
1530 testů převzatých bez opakování. Live HTML obou stránek přesné. Důkaz
private shared_chat_20261116/completion.json; toto p+n neopakovat.
Starší bloky níže jsou historické podklady, nikoli dnešní provozní audit.

## 2026-11-17 12:40 CET — Uživatelská přejímka kalendáře

Hotovo: Míla výslovně potvrdil, že opravená editace funguje.
Rozhodnutí: Potvrzení uzavírá přejímku této konkrétní chyby.
Další krok: Pokračovat samostatným obrazovým pilotem Vocabulary EN.
Navrhované další kroky: Přejímka společné Samanthy iPhone/Mint.
Technický důkaz: Uživatelské potvrzení po nastavení Macu; vydaný ed10127e
v b2b6710b, původní doklady zachované. Adam neprovedl další calendar write.

## 2026-11-17 15:35 CET — Oprava přenosu rozepsaného textu Samanthy

Hotovo: Opravený klient po spárování skutečně automaticky ukládá rozepsaný
text. Safari odmítalo Window.clearTimeout/setTimeout volané přes instanci
klienta; párování a převzetí psaní prošly, ale debounce ani následný flush
neproběhly. Výchozí časovače nyní volá uzávěr přes správné Window.
UI navíc trvale rozlišuje neuložený a sdílený draft i pokyn k převzetí psaní.
Rozhodnutí: Míla nahlásil, že po spárování kódem se nic nepřenáší. Oprava
řeší reprodukovaný prohlížečový problém; nemění párování, síť, oprávnění,
uložené rozhovory ani pravidla jediného odeslání. Vývoj není nové p+n.
Další krok: Samostatně autorizované p+n opravy a pak Mílova fyzická přejímka
telefon → rozepsaný text na Mintu → ruční oprava → jedna otázka/odpověď.
Navrhované další kroky: Pokud po reloadu zůstane lokálně zachovaný text,
použít explicitní „Použít zachovaný text“. Novou kopii nejisté otázky neposílat.
Technický důkaz:51 cílených Python kontrol PASS, nová Window-brand regrese
FAIL→PASS, skutečný automatický debounce uloží právě jeden draft bez otázky.
Dva nativní Safari klienti s oddělenými úložišti prošli párováním, obnovou
původně neuloženého testovacího textu, obousměrným automatickým přenosem,
převzetím/ruční opravou, jedním syntetickým send a společnou odpovědí. Reload
neodeslal nic znovu. Soukromá fixture, žádný placený model ani změna skutečného
rozhovoru. Vlastní okno/server ukončené, původní Safari okno zachované.
Finální programovou bránu, přesné otisky a commit určuje pouze
private shared_chat_transfer_fix_20261117/completion.json. Fyzický iPhone/Mint
zůstává samostatnou přejímkou; běžící Cockpit dosud používá starší klient.
Předchozí kalendářová chyba zůstává uživatelem přijatá. FR klient eafc8161
je samostatný čekající lokální krok; skutečný Janin obsah zůstává mimo Git/docs.


## 2026-11-17 21:11 CET — Samantha, čtecí Knihovna jako první část druhého balíčku

Hotovo: Míla nyní potvrzuje, že propojení iPhone–Mint celkem funguje, a zadal
pokračování. Samantha místně dostala hledání knih, článků, receptů a míst nad
celým kanonickým katalogem, sdílené výsledkové karty a čtečku uloženého textu.
Telefon může otevřít výsledek a monitor uvidí stejnou položku. Přirozené odkazy
„Otevři druhý“/„Otevři ten recept“ používají předchozí výsledky; nejasný výběr
se přizná. Na monitoru lze hledání a výběr kdykoli doladit ručně.
Rozhodnutí: Čtecí část uloženého druhého balíčku (krok4). Míla vývoj schválil;
nové p+n tím nezadal. Používá stejnou Knihovnu a stávající model/App Server,
bez nové modelové role, placeného hlasu nebo druhého modelového průchodu.
Server připojí dohledané zdroje k jediné původní otázce; zobrazovaný user_text
zůstává původní. Reconnect, polling a knihovní tlačítka model nevolají.
Další krok: Po samostatném p+n fyzicky přejmout dotaz z iPhonu, výsledky
na Mintu, hlasové otevření konkrétní položky a ruční otevření v čtečce.
Navrhované další kroky: Potom krok5 — potvrzené ukládání z rozhovoru a evidence
Navštíveno/Chceme navštívit/Tip/Neurčeno. Kalendář a webové rozšíření jsou dál.
Technický důkaz:33 cílených Python kontrol PASS včetně dvou skutečných HTTP/JS
klientů a3 nových JS případů čtečky (pozdní odpověď, stránkování/retry, URL).
Skutečný čtecí audit:145 položek,3 dotazy lokálně0,04–0,21s,0 zápisů/modelových
volání. Testy zahrnují školní i skutečný tvar Konspektových skupin, nové položky,
poškozený katalog, cestu/symlink mimo archiv, cizí room, CAS výběru a jediný send.
Safari CUA opakovaně odmítlo ovládání při změně aktivního okna; žádná nativní
vizuální přejímka se netvrdí. Vlastní syntetický server ukončený, původní okno
zachované. Fyzický Mint/iPhone a skutečná modelová odpověď nového kroku čekají.
Meze: Lokální vyhledávání je podle slov a prefixů s tolerancí diakritiky,
nejvýše12 karet; nejde o sémantický index. Knihy poskytují uloženou anotaci/
poznámky, ne automaticky plnou knihu. Uložený text lze číst celý po20000 znacích
s kontrolním otiskem; model dostává omezené výňatky3500 znaků nebo otevřený
text do120000 znaků a pravdivé text_truncated. Katalog/textový cache je jen RAM.
Citlivý obsah/podklady zůstávají mimo Git. Žádné uložení do archivu, inference
návštěv, kalendářový zápis nebo řízení webové záložky.
Finální doménová brána, head a stav: private shared_chat_library_20261117/
completion.json; targeted_tests.log, live_readonly.json a safari_verification.json.

## 2026-11-18 09:52 CET — Internetové hledání ve společném rozhovoru

Hotovo — Samantha má místně připojené živé webové hledání ve stejném
modelovém tahu. Nalezené zdroje zobrazuje jako klikatelné názvy s celou
adresou. Telefon a monitor dostávají stejnou odpověď i odkazy.

Rozhodnutí — Míla schválil čtecí hledání jako první krok ovládání internetu.
Použije se stávající model a App Server. Instrukce zakazují vkládat soukromé
knihovní podklady a historii do webových dotazů. Toto omezení je instrukční.
Knihovní hledání nadále používá stávající místní čtečku.

Další krok — Samostatně schválené p+n do Cockpitu a fyzická přejímka
jednoho internetového dotazu na iPhonu a Mintu.

Navrhované další kroky — Vyhrazená záložka Firefoxu na Mintu podle kroku7
uloženého plánu, následně potvrzené ukládání vybrané stránky.

Technický důkaz — 33 cílených kontrol a programová doménová brána458 PASS.
Jediný oddělený živý test vrátil oficiální web Českého rozhlasu Vltava.
App Server doložil item/started i item/completed typu webSearch a potvrzené
dokončení původního tahu. Odkazy používají textové uzly a existující HTTP(S)
validátor bez přihlašovacích údajů. Nová regrese pokrývá HTML injekci,
adresu s query/fragmentem a závorkami i odmítnutí URL s heslem.
Zdrojové p+n čtecí Knihovny z de12f383 je už dokončené podle předchozího
předání a Mílova potvrzení. Nové webové hledání je místní, fyzická přejímka
čeká. Živý test je v dočasné soukromé složce samantha-web-smoke-t87in85r.


## 2026-11-23 19:44 CET — Obnovené přihlášení záložního inboxu připomenutí

Hotovo — Přehled důležitých připomenutí a synchronizace GitHub zálohy znovu
fungují. Dvě otevřené připomínky zůstaly zachované.

Rozhodnutí — Míla schválil místní kopii uloženého tokenu a samostatně bezpečný
restart Cockpitu. Opravená je pouze soukromá konfigurace, aplikační kód se neměnil.

Další krok — Obnovit stránku Cockpitu a fyzicky potvrdit zobrazení přehledu.

Navrhované další kroky — Žádné další změny v tomto zásahu.

Technický důkaz — Původní GitHub HTTP401; nový uložený token ověřen čtecím
požadavkem. Změněna jen hodnota přihlášení inboxu v ignorovaném .env, ostatní
konfigurace beze změny a oprávnění0600 zachovaná. Jediný potvrzený restart přes
registrované API, nový PID a shodný kódový otisk. Živý status: ok=true,
github_fallback.ok=true, error_count=0 a dvě otevřené položky. Redigované účtenky
jsou v data/private/cockpit_urgent_auth_fix_20261123/. Žádný nový testovací send
ani vydání kódu; fyzická přejímka prohlížeče zůstává Mílovi.

## 2026-11-26 06:02 CET — Oprava projektové vazby čtečky

### Hotovo

Human–Adam má pro čtečku kanonický handoff a TVBCP ve Správě dokumentů.

### Rozhodnutí

Čtečku a ScanDocu zastřešuje project-document-vault. Cockpit zajišťuje rozhraní.

### Další krok

Fyzická přejímka čtečky na iPhonu podle dokumentového handoffu.

### Navrhované další kroky

Vyzkoušet rovněž PDF ze systémového skeneru iPhonu.

### Technický důkaz

Existující registr směřuje na oba doplněné soubory project-document-vault.md.
Nasazení čtečky 7cc346bd je doložené soukromou účtenkou document_scan_20261125.

## 2026-11-27 09:50 CET — Kalendář uchová nevyřízené položky po termínu

**Hotovo.** Místně připravené uchování již načtených nevyřízených událostí
v úvodní agendě. Po termínu dostanou viditelné označení a čekají na Splněno
i po novém načtení, restartu a delší době. Nadcházející část dál pokrývá 30 dní.

**Rozhodnutí.** Míla požádal, aby události přestaly mizet pouhým uplynutím termínu.
Splněno dál vyřizuje konkrétní výskyt v přehledu. Historická položka je dostupná
pro místní potvrzení také při výpadku čtečky. Editace a mazání vyžadují
odpovídající aktuální zdroj. Výslovné ověřené smazání se znovu neobjeví jako
nevyřízená připomínka.

**Další krok.** Samostatné p+n a přejímka na běžícím Cockpitu.

**Navrhované další kroky.** Ověřit na vybrané položce přechod po termínu,
obnovení stránky a následné Splněno.

**Technický důkaz.** Syntetické Python/HTTP/Node regrese zahrnují restart,
90 dní, výpadek zdroje, opakovaný výskyt, duplicity, revize, výběr kalendářů,
celodenní půlnoc i návaznost potvrzené editace a smazání. Důkazy
`data/private/calendar_retained_20261127/`. Zpětné uchování vychází z obsahu
dosud dostupného v cache; původní ztracená historie se ze starších období
automaticky nedohledává. Regrese používají syntetické údaje. Čtecí kontrola stávající cache uchovává
jen počty a nevolá nativní kalendář.

## 2026-11-27 10:11 CET — Uchování nevyřízených událostí nasazené

**Hotovo.** Připravený commit dca28fe8 je potvrzeně odeslaný a nasazený
v Cockpitu. Živá agenda vrací nové příznaky a také jednu prošlou položku.
Všech pět provozních kontrol prošlo. Názvy ani obsah osobních událostí
nejsou součástí tohoto zápisu.

**Rozhodnutí.** Míla výslovně potvrdil commit a p+n. Registrované vydání
má jedinou identitu aadccb2466a84115ca606ca28043e882. Výsledkový dokumentační checkpoint
publikaci neopakuje.

**Další krok.** Uživatelská přejímka po obnovení Cockpitu. Ověřit přítomnost
položky po termínu a její vyřízení tlačítkem Splněno.

**Navrhované další kroky.** Žádné nové.

**Technický důkaz.** Push i deployment confirmed nad
dca28fe88061bf3074fdacccb4de66b508b44197. Runtime code_stamp
8a9b92010e754f6c, smoke 5/5 a čtecí kontrola živého API PASS.
416 doménových testů a 98 cílených testů zůstávají důkazem vývoje.
Účtenka a ověření jsou v `data/private/calendar_retained_20261127/release/`.

## 2026-11-29 11:59 CET — Čtecí prototyp hledání fotek P0

Hotovo — Připravený je samostatný čtecí pomocník pro systémovou knihovnu Fotek,
nejvýše100 identit a20 malých pracovních kopií. Zatím nejde o hotové hledání
v Cockpitu. Aplikace se sestavila a ověřila vlastní stav; žádost o systémový
přístup byla odeslána jednou a čeká na Mílu. PoC dosud nečetl metadata snímků
ani nevytvořil kopie.

Rozhodnutí — Míla schválil pokračování první zkouškou podle plánu z29.11.
Vazba je project-cockpit, nový TVBCP nevzniká. Bez Terry, celé indexace,
změn originálů, serverových tras a nasazení. Vývoj je oddělený od živého
main i staré rozpracované kopie Data.

Další krok — Po potvrzení oprávnění člověkem přečíst výsledek původní žádosti
a provést tři neosobní hledání a omezený export. Žádost při nejistotě neopakovat.

Navrhované další kroky — Ověřit mapování nativních identit, cloud-only snímek,
zamčený Mac a relevanci výsledků; teprve pak navázat backendem a UI.
Případné předávání náhledů Terře potřebuje vymezený souhlas a rozpočet.

Technický důkaz —13 nativních kontrol bez knihovny,46 cílených testů a786
programem vybraných testů PASS /250,2s; validation-v3 targeted. Systémový
dialog nemůže číst/ovládat CUA; vyžaduje ruční souhlas v macOS. Podrobnosti
v technical/photo_search_pilot.md, citlivé žádosti a účtenky pouze soukromě.

## 2026-11-29 12:11 CET — P0 Fotky: první živé čtení a oprava pracovních kopií

Hotovo — PhotoKit skutečně přečetl20 snímků a vzniklo6 malých pracovních
kopií s náhledy. Enkodér byl opraven po překročení velikosti sedmého JPEG,
nová syntetická obrazová regrese prošla. Nativní textové hledání skončilo
timeoutem-1712, proto je zatím neověřené.

Rozhodnutí — Žádné nové rozšíření rozsahu. Evidenci100/20 a rezervace
zachovat; nejisté operace neopakovat a nevytvářet celoknihovní index.

Další krok — macOS po přestavbě znovu vyžaduje přístup k Fotkám. Potvrdit
oprávnění opravené verze, přečíst původní novou žádost a navázat zkouškou
bez resetu evidence. Citlivé identifikátory pouze v soukromém předání.

Navrhované další kroky — Nativní obsahové dotazy a přesné mapování jejich
identit; dokončení omezených kopií; cloud-only a zamčený Mac; poté backend/UI.

Technický důkaz —14 nativních kontrol včetně skutečného enkodéru se syntetickým
šumem,48 cílených testů PASS. Předchozí brány786/800 PASS, finální po opravě
podle privátní účtenky. Původní úspěšná autorizace ani6 kopií nejsou důkaz
nového grantování nebo fungujícího obsahového hledání. technical/photo_search_pilot.md.

## 2026-11-29 12:17 CET — P0 Fotky: iCloud a pracovní kopie prokázány

Hotovo — Opravená verze má povolený přístup a vytvořila dalších13 kopií
z iCloudu. Celkem19 pracovních JPEG s náhledy prošlo kontrolou identity
souborů, rozměrů, velikosti a soukromých metadat. Galerie a citlivá evidence
jsou pouze místní. Nativní obsahové hledání stále nemá přijatý výsledek.

Rozhodnutí — Beze změny rozsahu100/20. Jednu nedokončenou původní rezervaci
ponechat, nevracet počítadlo ani spouštět druhé hledání přes běžící první.

Další krok — Ověřit původní druhý search a případný dialog/stav aplikace Fotky.
PhotoKit oprávnění je již udělené a nemá se znovu požadovat.

Navrhované další kroky — Tři relevantní české dotazy, shoda nativních identit,
fyzické/offline/zamčený Mac; teprve potom backend a UI.

Technický důkaz —14 nativních kontrol,48 cílených a802 programem vybraných
testů PASS /240,5s. Vlastní kód checkpoint b6cc85ea, bez main/push/deploy/AI.
U13 kopií doložen cloud-only stav i průběh stahování; neúplná rezervace
a stav textového hledání zůstávají viditelné.

## 2026-11-29 12:23 CET — P0 Fotky: dvě obsahová hledání a přesné identity prošly

Hotovo — Po otevření běžného okna Fotek vrátilo nativní hledání moře17
fotografií a ptáci14. Identifikátory přesně prošly mapováním PhotoKit.
Spolu s měsíčním filtrem20 snímků je prokázaná čtecí cesta a19 pracovních
kopií, včetně13 iCloud načtení. Celkem60 kandidátních identit pod limitem100.

Rozhodnutí — Pozorovanou souvislost s viditelným/připraveným oknem Fotek
zohlednit v dalším backendu. Není to úplný důkaz příčiny starších timeoutů.
Žádné přidávání AI nebo celé indexace; limit20 rezervací zůstává zachovaný.

Další krok — Backend a jednoduché UI v dalším schváleném vývojovém kroku;
před produkcí vyzkoušet zamčený Mac a připravenost aplikace Fotky.

Navrhované další kroky — Lidská relevance skutečných výsledků, obnovení po
výpadku/offline, vlastní oprávnění fotografického API a až později Terra.

Technický důkaz —14 nativních kontrol,48 cílených a802 programových testů
PASS pro nezměněný kód; dokumentační delta107 PASS. P0 je pouze na pracovní
větvi, bez push/deploy. Citlivé snímky, ID a účtenky zůstávají soukromé.


## 2026-11-29 13:44 CET — Fotografie v Knihovně

Hotovo: implementované samostatné hledání, schránka, kopírování/ZIP a předání
souborů do systémového sdílení/WhatsAppu. Originály a pracovní kopie mají dvě
oddělená potvrzovaná mazání. Pozdní odpověď se převezme bez nového spuštění
původní operace; opakované explicitní ověření je pouze čtecí.

Rozhodnutí: Míla schválil obě mazání a vývoj včetně p+n. Přístup má pouze
samostatně párované vlastní zařízení. Žádné obrazy do AI, žádný automatický
odesílač, žádné opakování nejisté mutace nebo nejistého vydání.

Další krok: schválené registrované p+n podle přesné completion.json; po úspěchu
fyzická přejímka Mac/Mint. Dokument neprohlašuje vydání za dokončené před účtenkou.

Navrhované další kroky: uživatelské ověření relevance, clipboardu a WhatsAppu;
zamčený/offline Mac. Obecné dotazy Terry jsou další etapa. Produkční helper má
vlastní systémový souhlas; při zápisu jeho úvodní žádost ještě čekala na člověka.

Technický důkaz: technical/photo_library.md a private photos_cockpit_20261129/
completion.json. Targeted1883 PASS /688,9s, přímý retest45 PASS, native self-test16
a skutečný guard19 odmítnutí/1 syntetická mutace bez přístupu ke knihovně.
Soukromé mazání/odesílání se nezkoušelo; vizuální ovladač byl nedostupný.


## 2026-11-29 14:04 CET — Rozsah obrazových kopií a iCloud mazání

Hotovo: rozhraní výslovně uvádí, že JPEG i obrazový originál Live Photo obsahují
jen fotografii; smazání v iCloudu odstraní také jeho pohybovou část. Informace
je v hledání, u přípravy originálů a před konečným potvrzením iCloud mazání.

Rozhodnutí: rozsah první verze zůstává fotografický; žádná nová práce s videem.

Další krok: dokončit společné ověření a schválené registrované p+n.

Navrhované další kroky: fyzická přejímka podle uloženého testovacího postupu.

Technický důkaz: backend/native zdroj beze změny, navazující brána a release
jsou v private photos_cockpit_20261129/completion.json.

## 2026-11-29 15:21 CET — Hledání fotek zachová Cockpit v popředí

Hotovo: odstraněno přepínání do aplikace Fotky při hledání. Původní
uživatelský dotaz doběhl a připravil20 kopií; aplikace jen zakryla Cockpit.
Oprava je lokálně začleněná, zdroje francouzštiny byly zachované beze změny.

Rozhodnutí: žádná změna rozsahu funkce; pomocník běží na pozadí.

Další krok: potvrdit novou systémovou žádost macOS a po uvolnění hlavní
kopie dokončit již schválené p+n. Cizí rozpracované změny nyní vydání blokují.

Navrhované další kroky: Mílova fyzická přejímka návratu výsledků v Cockpitu.

Technický důkaz: programová targeted brána137 PASS, přímé testy25 PASS,
native self-test16. Rebuild vyžádal nový PhotoKit souhlas. Živý výsledek
a případné vydání jsou v private photos_focus_20261129/completion.json;
žádná skutečná fotografie nebyla smazaná ani odeslaná.


## 2026-11-29 16:11 CET — Společné vydání opravy Fotografií a FR

Hotovo: Míla výslovně zadal p+n všech commitů včetně Datových.54f28b2f a e0b8ffa8 jsou společně s FR92882a0c pushnuté přes Terru (9609c09397b946e7669953080fd6b36a); FR Pages a soukromá herní služba jsou aktualizované. Datova živá účtenka photos_focus_20261129 již potvrzuje authorized a zachované popředí při20 výsledcích.

Rozhodnutí: Závěrečné registrované vydání project-cockpit nasadí také tento zdroj do společného runtime; nedochází k opakování původního hledání nebo žádosti o PhotoKit souhlas.

Další krok: Dokončit toto autorizované nasazení a fyzicky přejmout Cockpit v popředí.

Navrhované další kroky: Mílova přejímka na Macu/Mintu.

Technický důkaz:334testová platná účtenka pro společný zdroj; nativní read_verified/authorized/20 výsledků a foreground_preserved doložené Datovým private photos_focus_20261129/completion.json. Finální Cockpit job/head/smoke budou v private la_phrase_eclair_pronouns_20261129/completion.json; tento zápis sám ještě nepotvrzuje restart Cockpitu.

## 2026-11-29 16:42 CET — Fotografie bez samostatného párování

Hotovo: odstraněný vlastní přístupový kód Fotografií, nové tlačítko v Knihovně,
obnova posledního hledání a vysvětlení nuly shod. Native start Fotek na pozadí.

Rozhodnutí: Míla výslovně určil stejný přístup do Cockpitu i Fotografií.
Potvrzení mazání a oprávnění macOS zůstávají. Historická soukromá data zachovat.

Další krok: ověřit a vydat v již autorizovaném p+n, fyzicky přejmout na Macu.

Navrhované další kroky: přejímka Mint, clipboard a WhatsApp podle postupu.

Technický důkaz: přímé Python/HTTP/JS testy31 PASS; konečná programová brána,
živé čtecí výsledky a release v private photos_access_20261129/completion.json.
Poslední dvě původní hledání vrátila0 shod; fotografie se nemazaly/odesílaly.

## 2026-11-29 16:48 CET — Výběr celých měsíců v hledání fotografií

Hotovo: období má dvě dvojice Měsíc/Rok; nový formulář začíná lednem2000
a končí aktuálním měsícem. Oba krajní měsíce se zahrnou celé včetně.

Rozhodnutí: výslovné zadání Míly; dny se už nevolí. Historické výsledky
mají popisek svého původního období, nové výchozí hodnoty nepřepisují.

Další krok: dokončit cílené ověření a schválené p+n tohoto společného kroku.

Navrhované další kroky: fyzická přejímka výběru měsíců na Macu/Mintu.

Technický důkaz: JS hranice měsíců včetně přestupných let a přelomu roku,
HTTP mez1.3.2024 za celým únorem. Účtenka private photos_access_20261129/
completion.json. Bez skutečného mazání a odesílání.

## 2026-11-29 18:45 CET — Implementace úplného vizuálního hledání Terrou

Hotovo: lokální backend i UI pro všechny fotografie období, průběh a obnovu,
nejvýše50 výsledků se skutečným důvodem shody. Před spuštěním se ukáže celý
počet a orientační spotřeba. Soukromá knihovna při vývoji modelu odeslaná nebyla.

Rozhodnutí: Míla výslovně zvolil Terru a všechny snímky v období, bez předvýběru
Apple. Limit50 platí pro finální galerii, prohlížení pokračuje i po50 shodách.

Další krok: dokončit programovou bránu a commit; následně konkrétně autorizovat
první nasazení nové role/helperu. Staré opakované p+n se neobnovuje.

Navrhované další kroky: Mílova přejímka známého bílého ptáka po nasazení;
ověření nákladů na skutečném malém období a až potom rozsáhlá soukromá knihovna.

Technický důkaz: integrační test2201 fotografií bez cutoff, první shoda i
za2000, až50 nejlepších po celém rozsahu; zastavení/obnova/čtecí převzetí
nejisté placené dávky a atomická ochrana před dvojím účtováním. Živý syntetický
vision probe přijatý. Finální brána v private photos_terra_implementation_20261129/
completion.json. Produkční nasazení tohoto kroku neprovedené.

## 2026-11-29 19:13 CET — Autorizované p+n vizuálního hledání

Hotovo: ověřený vývoj začleněn do hlavní kopie. Před aktivací JSON se
registrovaně načetl kompatibilní parser; chráněné služby byly zachované.
Nová role má přijatý živý syntetický důkaz, nepoužívá cizí roli Ateliéru.

Rozhodnutí: Míla výslovně požádal o p+n. Publikace používá jediný nový
registrovaný požadavek s přesným finálním headem; staré úlohy se neopakují.

Další krok: dokončit programovou bránu, sestavení helperu a vydání přes
Lunu; konkrétní konečný stav vždy ověřit v přesné soukromé účtence.

Navrhované další kroky: ověření čtení knihovny a Mílova přejímka známého
bílého ptáka na malém zvoleném období před velkým placeným rozsahem.

Technický důkaz: původní implementace1292 PASS, kompatibilní parser222 PASS,
přípravný restart se shodným code_stamp a nezměněnými chráněnými službami.
Konečná integrační brána, release job ID a živé kontroly jsou v
private photos_terra_release_20261129/completion.json. Nový podpis helperu
může vyžádat souhlas macOS; bez něj se nesmí tvrdit ověřená celá knihovna.


## 2026-11-29 — Terra vydaná, oprava informace o přístupu

Hotovo: balíček d44ef706 je na GitHubu a v běžícím Cockpitu. Registrované
p+n f6e081016b5fae605fc6131500ff8019: completed, push/deploy confirmed,
smoke5/5, chráněné služby nezměněné. Integrační brána1292 PASS.
Závěrečná kontrola našla zastaralou větu v panelu přístupu; opraveno na
přesné předávání zmenšených obrazových podkladů Terře po potvrzení spuštění.

Živý důkaz: nový helper má plný PhotoKit souhlas. Čtecí příprava celého
období2000-01 až2026-11 zahrnula16673 fotografií bez obsahového filtru Apple,
stav awaiting_start, processed0; quote2886.374 kreditů je pouze odhad.
Placené posuzování nebylo spuštěné, známý bílý pták ještě není přejatý.
Konečnou bránu a navazující vydání textové opravy dokládá
private photos_terra_release_20261129/completion.json. Poté přejímka na Macu.


## 2026-11-29 21:41 CET — Nezobrazování podle odesílatele a obnova hodinové služby

Hotovo: Nové „Příště nezobrazovat od odesílatele“ skrývá pouze posouzenou nedůležitou poštu ve stejném účtu a z přesné adresy bez ohledu na titulek. Důležitá karta zůstává. Starší pravidla bez scope se dál vztahují jen na podobný předmět a nijak se nepřepisují. Seznam pravidel rozlišuje oba rozsahy; zrušení obnoví přehled. Opakovaný klik z jiné kampaně uloží stejné odesílatelské pravidlo.

Rozhodnutí: Míla po čtecím auditu schválil vývoj, p+n a nasazení služby. Žádná hromadná konverze145 dřívějších pravidel. Samostatný e-mailový TVBCP není dohodnutý; UI a vydání kryje existující Cockpit TVBCP.

Další krok: Programová brána, commit, registrované p+n project-email-cases přes Terru a příprava kompatibilní hodinové kopie. Systémový upgrade až po přesné globální větě pro konkrétní plán.

Navrhované další kroky: Po vydání obnovit Cockpit a u další reklamy použít novou volbu; pro Decathlon potom další reklamní titulky nebudou vyžadovat nové klikání. Fyzický iPhone zůstává přejímkou.

Technický důkaz:25 cílených Python testů včetně Node frontendu PASS, starší a nové pravidlo současně, účet/adresa/important ochrany, prázdný předmět, zrušení i idempotence různých kampaní. Živý čtecí audit:4 Decathlon pravidla správně uložená, původní úzká shoda byla příčinou návratů; žádná živá předvolba se nezměnila. Instalovaná hodinová73edf4c8 odmítá photo_search (AgentRoleError), současný parser skutečný config přijímá. Finální brána/SHA/p+n/servisní plán: private email_visibility_sender_scope_20261129/completion.json.


## 2026-11-29 21:47 CET — Potvrzené vyčištění vyřazené historie

Hotovo: Připravený registrovaný čtecí náhled a potvrzené atomické vyčištění obsahu již vyřazených zpráv. Z189 má6 zdrojové vazby na hlídání a zůstávají zachované;183 ostatních lze zbavit těl, návrhů odpovědí a historických posouzení. Technické identity zůstávají proti opakovanému zpracování. Doklady odeslání/archivace, metadata archivu, aktivní karty, pravidla, kurzory a vazby se nemění.

Rozhodnutí: Míla upřesnil, že chce odstranit historii189 zpráv z Cockpitu, nikoli pravidla filtru. Živá operace vyžaduje konkrétní fingerprint, stabilní request ID a přesnou globální větu; zatím nebyla provedena. Při změně obsahu nebo vazby se odmítne; nejisté odeslání se chrání.

Další krok: Ověřit rozšířený balíček a připravit spolu se servisním upgradem finální náhled k systémovému potvrzení.

Navrhované další kroky: Dokončit již schválené p+n; provést vyčištění před přepnutím pozastavené hodinové služby. Schránky ani přílohy fyzicky nemazat.

Technický důkaz:34 cílených doménových/capability testů PASS včetně ochrany6 zdrojů, odeslaných a nejasných odpovědí, archivačního seznamu, CAS, přesné věty, idempotence a nezpracování stejné identity. Původní změna filtru prošla248 programovými testy. Finální společná brána/SHA/p+n/servis/naměřené bajty: private email_visibility_sender_scope_20261129/completion.json.


## 2026-11-29 22:38 CET — Dokončené nasazení a potvrzené vyčištění historie

Hotovo: Nový filtr odesílatele je v Cockpitu, hodinová pošta opět úspěšně kontroluje zprávy. Vyčištěný obsah183 vyřazených položek;6 zdrojů hlídání ponechaných. Pravidla ani e-maily ve schránkách se nemazaly. Aktuální posouzení může důležité zprávy dál zobrazovat.

Rozhodnutí: Míla potvrdil konkrétní globální větu pro připravený upgrade a historii. Operace proběhly jednou podle původních plánů, bez resetu historie/kurzorů či nového ručního testovacího posouzení. Osm zpráv zpracovala první běžná kontrola nové služby.

Další krok: Obnovit Cockpit a u další reklamy využít novou odesílatelskou volbu; konečnou dokumentační publikaci určuje soukromá completion.json níže.

Navrhované další kroky: Fyzická přejímka na iPhonu. Již uložená úzká pravidla dál nešířit hromadně; nové kliknutí vytvoří odesílatelské pravidlo.

Technický důkaz:638testová brána PASS a Terra d1c99c88509a4e6af99af5b53386d8c4 potvrdila2 commity/Cockpit5/5, přesné živé HTML. Cleanup183/6, pracovní soubor −365370 B; všechny původní identity/145 pravidel/6 ručních záležitostí/zdroje a doklady SMTP/archivu zachované. Instalovaná0109311e377/377 hashově přesná, readiness ready, owned/loaded/enabled, první původní check a633473ad7bc4f6daaab92683c9079c8 completed/8 bez chyby;8 nových položek448 celkem. Role a nastavení byteově beze změny; UID epochy stejné, kurzory pouze postoupily. Finální p+n a podrobné redigované účtenky: private email_visibility_sender_scope_20261129/completion.json, preservation-verification.json, first-check-result.json. Fyzický telefon neověřený.


## 2026-11-30 10:17 CET — Fotografie získaly vlastní projekt

Hotovo: vyčlenění Knihovny fotografií do project-photo-library s vlastní
pamětí, handoffem a TVBCP. Historické zápisy zůstávají na místě.
Rozhodnutí: Míla výslovně požádal o regulérní projekt a večerní návrat.
Další krok: fotografické navázání vést pod novým ID, Cockpit dál vlastní
společnou infrastrukturu.
Navrhované další kroky: podle handoffu project-photo-library.
Technický důkaz: katalog, registr a zdrojové dokumenty; potvrzení založení
v private photo_library_project_20261130/completion.json.

## 2026-11-29 20:14 CET — Pilot opakovaně použitelných popisů fotografií

Hotovo: na12 skutečných snímcích ověřené trvalé popisy s objekty, vlastními
barvami, vztahy, čitelným textem a nejistotami; textový předvýběr a samostatné
obrazové ověření. Popisy se vážou na verzi snímku a protokol/model; nový dotaz
je neregeneruje. Žádné změny originálů, zprávy nebo obnovení starého hledání.

Rozhodnutí: Míla schválil začít malým pilotem svého návrhu. Celá knihovna
ani produkční UI tohoto postupu nejsou součástí aktivace.

Další krok: přejmout soukromý report a sjednotit význam dotazu mezi textovou
a obrazovou fází před rozšířením.

Navrhované další kroky: rychlejší první popisování; místní významový textový
index pro velký archiv; známé kontrolní snímky pro drobné objekty a skutečné
zvíře versus jeho zobrazení.

Technický důkaz:12 popisů111,068s, příprava17,929s; text12 popisů10,067s,
2 podpořené a10 nejistých kandidátů; ověření2 obrazů37,153s je označilo jako
dekorace a vyřadilo.4 dokončená placená volání, tokenový odhad2,544955 kreditu.
Nejde o fakturu ani reprezentativní přesnost/rychlost celého archivu. Jeden
drobný motiv popis nezachytil. Testy proti replay, cizímu protokolu, dvojímu
placení a změně vzorku; konečná brána a commit podle privátní completion.json.


## 2026-11-29 21:14 CET — Rychlý místní předvýběr uložených popisů

Hotovo: hledání používá místní slovní i významový index; nový dotaz nevytváří
placený textový tah. Popisy a jejich verze se zachovávají, doindexují se jen
změněné texty; shodné texty sdílejí výpočet. Dlouhé popisy se dělí na části
s překryvem, bez tichého ořezu. Ověření obrázků je stále samostatné placené
potvrzení; změna času/prezentace nebo pořadí stejné množiny ho neúčtuje znovu.

Rozhodnutí: Míla schválil pokračovat skutečným místním indexem. Načtení modelu,
slovní vyhledávání a významový výběr se měří odděleně. Žádná aktivace celé
knihovny ani publikace není součástí tohoto kroku.

Další krok: přejmout místní výsledky a teprve potom řešit rychlejší prvotní
popisování a ovládání v Cockpitu.

Navrhované další kroky: test známých malých objektů; sjednotit skutečné zvíře
versus zobrazení ve fázi finálního obrazového ověření. Tyto slabiny trvají.

Technický důkaz:12 reálných popisů cca12–16ms po načtení, první start2,44s.
Hybridní medián20k syntetických záznamů ze128 šablon0,132s, maximum0,144s.
Žádné nové obrazové vstupy ani placená volání. Původní top1 probe neprošel;
pro kandidátní index doložen recall@3 se zachováním informace o chybě barvy.
Konečná programová brána a commit podle private completion.json.


## 2026-11-30 06:30 CET — Připravený úklid testů a přerušení kvůli kreditu

Hotovo: přesně zmapovaný úklid37 testovacích souborů,26,88MiB; seznam i
souhrn v Downloads. Připraven registrovaný hashově připnutý postup, nejprve
ověří všechny soubory, pak každý unlink trvale eviduje. Pět syntetických
bezpečnostních testů prošlo; skutečná data zatím čekají na globální větu.

Rozhodnutí: novější pokyn Míly nahrazuje spouštění celého průchodu. Provést
jen potvrzený úklid a skončit; další práce až po doplnění kreditu a pokynu.

Další krok: přesné potvrzení úklidu, potom zkontrolovat jeho účtenku a zastavit.

Navrhované další kroky: při pozdějším navázání rozšířit popisovací pilot na
jednorázový řízený průchod a pak propojit index s Cockpitem. Teď je nespouštět.

Technický důkaz: manifest636b8f7f1f73…, stav úklidu private
photos_test_cleanup_20261130/receipt.json; konečná brána a lokální commit
v completion.json téhož adresáře. Mazání adresářů/originálů ani nové placené
volání nejsou součástí programu. Hotové popisy a účtenky zůstávají.


## 2026-12-02 22:18 CET — Dodatečné ověření původního Pages výsledku

Hotovo: Připravené výslovné převzetí původního Pages výsledku bez opakování
publikace. Nový podepsaný soukromý důkaz váže původní účtenku, přesný běh,
repozitář/workflow/čas původního požadavku, commit, navázaný deployment a
veřejné soubory bajtově shodné s původním zdrojem. Historická účtenka se
nepřepisuje. GET pouze čte uložený důkaz, neprovádí síť ani obnovu.

Rozhodnutí: Míla výslovně schválil tuto úzkou opravu a navázání na p+n
konektoru. Aktivní/requested vydání dál blokují; starý důkaz platí jen pro
ukončený nejistý Pages pokus a jeho předka aktuálního main. Bez modelového
tahu, dispatch, retry, změny současného pointeru či původní účtenky.

Další krok: Převzít původní Sovičku registrovaným reconcile_pages_release,
začlenit oba ověřené Datovy commity a dokončit již schválené p+n konektoru.
Navrhované další kroky: Samostatná publikace soukromého Site a následná
výslovná přejímka WhatsAppu; potom návrat k vývoji samostatného Adam SDK.

Technický důkaz: Testy původního běhu/deploymentu/časového okna, byte shody,
HMAC, zachování bytes/mtime, idempotence bez sítě, změny původní účtenky,
symlinků/práv a zachování aktivní i Git ancestry pojistky. Konečné brány,
lokální commit, skutečné převzetí a p+n:
private/personal_connector_release_20261202/completion.json. Tento vývojový
zápis sám není doklad nasazení ani povolení opakovat původní Pages běh.


## 2026-12-02 23:00 CET — Společné p+n konektoru a Pages opravy ověřené

Hotovo: Oba Datovy commity a úzká oprava pozdního Pages důkazu jsou v
GitHubu i společném Cockpitu jako b9f8f3ce. Jediné registrované p+n
job 74dbe460cb7ef3473114502be88d2012 completed: 5 commitů, push/deploy
confirmed, 1755 programových testů PASS převzato, smoke 5/5 a chráněné
Camino/autosave beze změny. Živé HTML konektoru přesně odpovídá zdroji,
nový runtime 81162 má otisk cc0a990b52de8f54.

Rozhodnutí: Mílou schválené p+n provedla centrální role release_executor,
gpt-6.1-terra/high, bez změny modelové politiky. Příprava řízeně načetla
nový testovací registr. Hlavní Adam jednou ověřil skutečný GitHub head,
runtime a místní stránku/stav. Původní Pages účtenka c36ce687 má stejné
bajty i mtime; nový podepsaný důkaz převzal původní běh, nic nepublikoval.

Další krok: Samostatná diagnostika startu izolovaného italského serveru v CI;
příčinu nelze odvodit z timeoutu. Publikace existujícího soukromého Site
zdroje 8913ba58, párování a fyzická přejímka zůstávají samostatná rozhodnutí.
Navrhované další kroky: Vlastní syntetický WhatsApp test až po přejímce
nativního adaptéru; iPhone přes mobilní data; návrat k výběru otázek Adam SDK.

Technický důkaz: release-result.json a release-verification.json pod
private/personal_connector_release_20261202/; 1755 PASS/platná validation-v3,
smoke 5/5 a živá shoda HTML. Čtení zůstává dříve potvrzené enabled/configured;
cloud_connected=false, whatsapp_available=false, manual_handoff a
automatické odesílání false. Žádné skutečné fotografie či zprávy se v
tomto kroku nezpracovávaly. Hosted Site, párování, služba, native acceptance
ani reálné odeslání se neaktivovaly. Spool nemá automatický úklid.
Doplnění 2026-12-02 23:19 CET: navazující GitHub CI 46979686627 skončilo v obou
pokusech se stejnou jedinou chybou: test izolovaného exportu italské hry
nestihl start serveru do 10 s a ukončení do 5 s. Druhý pokus: 1755 testů,
1 ERROR, 13 SKIP; žádné další selhání. Přesný test lokálně PASS (4,868 s).
Test i oba serverové soubory jsou proti předchozímu vydání 49dbd07f beze
změny. Příčina v CI není ověřená; celý CI výsledek není zelený. Předchozí
běh 46959305445 byl zrušený, proto nepotvrzuje stejnou chybu v základu.
Důkazy: ci-final.json, ci-retry-final.json a oba uložené chybové logy vedle
completion.json. Další retry ani nové vydání nebyly spuštěné. Tento
výsledkový místní zápis patří do příštího GitHub balíčku; není důvodem
opakovat p+n ani původní Pages publikaci. Přesný checkpoint v completion.json.

## 2026-12-03 07:37 CET — DNS oprava vydaná, nové CI ověřené

Hotovo: Nová oprava startu společného FR/IT serveru je na GitHubu v 470e4502
spolu se dvěma výsledkovými checkpointy. Jediné nové p+n job
3c940ad36297e320b23c77b490ca3bbf dokončilo push i společný Cockpit: confirmed,
281 testů z platné účtenky a smoke 5/5. Živý runtime 88904/3f7645aae785c413,
GitHub head a chráněné Camino/autosave byly jednou ověřené. Původní účtenky
74dbe460 i c36ce687 mají stejné bajty/mtime; Pages vydání se neopakovalo.

Rozhodnutí: Míla zadal nové p+n opraveného balíčku. Použitá registrovaná
centrální role release_executor gpt-6.1-terra/high, bez změny politiky.
Samostatné zmrazené FR/IT služby, Site, párování ani sender se nepřepínaly.

Další krok: Cíleně prověřit časování nezměněného FR audio testu při retry;
časovací příčina nové aserce je podezření, nikoli prokázaný produkční problém.
Navrhované další kroky: Fyzické přejímky a případné nové plány soukromých
služeb podle doménových handoffů; publikace soukromého Site samostatně.

Technický důkaz: CI 47049473059 na 470e4502 skončilo success v pokusu2,
281 testů/126,470s, žádná chyba. Pokus1 měl jedinou aserci promptHeard
ve FR Czech-audio retry scénáři (test_vocabularyfr_eclair.js:295); přesný
lokální Python/Node test PASS 13,706s. Oba CI pokusy prošly původním IT
exportem i DNS/cleanup regresí; žádný nový DNS/startup timeout. První
neúspěch, jediné opakování pouze CI a nový úspěch jsou zachované vedle
release-result.json/release-verification.json a completion.json pod
private/ci_italian_dns_fix_20261203/. Tento výsledkový lokální zápis patří
do příštího GitHub balíčku; není důvodem k dalšímu p+n.

## 2026-12-11 — Editovatelná schůzka z e-mailu

V kartě Do kalendáře mají téma, datum a hodina vlastní editovatelná pole.
Předvyplnění zachovává údaje návrhu. Když model vynechá jednoznačné výslovné
datum nebo čas, lze ho doplnit z textu zprávy. Chybějící téma přebírá předmět,
případně se použije Schůzka, termín má jako výchozí hodnotu zítřek v Praze
a 09:00. Již upravené koncepty mají přednost. Starší neupravený koncept
lze doplnit při otevření ze stejného zdroje bez opakovaného modelového tahu.

Zkouška přes editor a službu pokrývá vynechaný údaj, ruční změny obou částí
začátku, obnovu staršího návrhu a návrat k již potvrzenému či nejistému zápisu.
Zápis nadále využívá stávající kontrolu kolizí a výslovné potvrzení uživatele.
Formální pozvánky a opakování používají dosavadní ruční postup.
Míla schválil p+n. Provozní důkaz je registrovaná účtenka vydání.

## 2026-12-11 12:36 CET — Oprava vyplňování termínu z e-mailu

**Hotovo**

Při psaní název i čas drží fokus. Také dříve upravený Termín dostane při
otevření návrh chybějícího času, včetně výchozí hodnoty 09:00.

**Rozhodnutí**

Úpravy se odešlou při kliknutí na Zapsat do kalendáře. Při nově nalezené
kolizi se před zápisem vyžádá další výslovný souhlas.

**Další krok**

Schválené p+n přes project-cockpit. Provozní důkaz je účtenka vydání.

**Technický důkaz**

88 cílených Python testů a Node PASS. Edge se syntetickou zprávou
reprodukoval výpadek fokusu před opravou a po opravě prošel.

## 2026-12-11 17:16 CET — Jeden seznam kalendáře přes přelom měsíce

**Hotovo**

Události na úvodní stránce se řadí společně podle začátku. Načtené
položky z příštích 30 dní se zobrazují rovnou, včetně obou termínů
4. ledna. Prošlé položky čekají na Splněno.

**Rozhodnutí**

Míla požádal o jedno chronologické zobrazení a klouzavý výhled 30 dní.
Termín a schůzka jsou označení u jednotlivých událostí.

**Další krok**

Schválené p+n přes project-cockpit. Provozní důkaz je účtenka vydání.

**Technický důkaz**

Živé API před opravou obsahovalo oba termíny. Původní přehled je skryl
pod rozbalení od sedmé položky. 61 cílených testů včetně HTTP a Node PASS.

## 2026-12-11 — Lokální Adam na Macu v liště

**Hotovo**

Vedle Human–Adam přibylo tlačítko pro otevření osobního Adama v prohlížeči
na Macu, kde běží Cockpit.

**Rozhodnutí**

Použít stávající spuštění desktopové aplikace a pevnou místní adresu Adama.
Přístup k paměti zajišťuje osobní proces. Ochrana přímého webového přechodu
z jiného původu zůstává součástí osobní služby.

**Technický důkaz**

Test ověřuje zapojení hlavní lišty a pevnou adresu příkazu pro Mac. Míla zadal p+n;
provozní výsledek je v účtence vydání project-cockpit.

## 2026-12-15 19:35 CET — Pošta Samanthy v Cockpitu, P0 a P1 místně

**Hotovo**

Na Macu je v místní verzi připravený uzamčený přehled pošty s ukázkou šesti zpráv.
Rozlišuje adresu odesílatele a adresu pro odpověď. Obsah se otevírá na vyžádání.

**Rozhodnutí**

P0 a P1 pokrývají jednu oddělenou schránku pouze ke čtení. Výchozí režim je vypnuto.
Původní pošta, WhatsApp a sdílený kalendář zůstávají beze změny.

**Další krok**

Míla připraví soukromého klienta Google Desktop podle NAVOD.md.

**Navrhované další kroky**

Po schváleném nasazení vyzkoušet přihlášení a reálnou obnovu po spánku.
Koncepty, odesílání a přístup z telefonu mají samostatný plán v DISCOVERY.md.

**Technický důkaz**

Prošlo 29 cílených testů a ukázka v místním WebKitu. Google a Klíčenka byly simulované.

## 2026-12-15 20:53 CET — Ověření spojení Pošty Samanthy s Googlem

**Hotovo**

Google přijímá přihlášení Samanthy. Pošta nyní v opravené verzi ověřuje
certifikáty obou serverů Googlu i na Macu s prázdným úložištěm Pythonu.

**Rozhodnutí**

Dosavadní rozsah přístupu pouze pro čtení zůstává stejný.

**Další krok**

Po vydání ověřit nové připojení a první synchronizaci metadat.

**Navrhované další kroky**

Ověřit obnovení po spánku a výzvu k souhlasu po vypršení testovacího přístupu.

**Technický důkaz**

Dva testy ověřily kontrolu jména serveru, certifikátů a zastavení při
chybě kořenů. Oba servery odpověděly přes ověřené TLS bez údajů účtu.

## 2026-12-15 21:30 CET — Pošta Samanthy, hledání a místní odpovědi

**Hotovo**

Pošta v Cockpitu přijímá metadata i po restartu. Místní vývoj doplnil hledání,
filtry, označení přání a editaci konceptu ze šablony i vlastního textu.

**Rozhodnutí**

Míla zadal P1 a potom P2. Přístup ke Gmailu zůstává pouze pro čtení.
Odpovědi se připravují místně bez odeslání. U neznámé nebo rozporné adresy
se příjemce nepředvyplní.

**Další krok**

Po vydání vyzkoušet na Macu uložení a opětovné otevření místního konceptu.

**Navrhované další kroky**

Ověřit obnovu po fyzickém uspání a po vypršení přístupu v režimu Testing.
P3 a P4 mají samostatný plán.

**Technický důkaz**

WebKit v šířkách 390 a 1160 ověřil hledání, českou odpověď, uložení,
opětovné otevření a vyčištění panelu po zamčení na syntetických zprávách.
Koncept končí s místní položkou nebo nejpozději sedm dní od uložení.

## 2026-12-15 22:02 CET — Pošta Samanthy, hodinové čtení Terrou

**Hotovo**

P1 a P2 byly vydány. Místní P2+ přidává hodinové čtení od zapnutí,
doporučení a upravitelný návrh v detailu. Uložený koncept zůstává samostatný.

**Rozhodnutí**

Míla požaduje posouzení výhradně Terrou. Potvrdil vypnutí tréninku
i předání jednotlivých nových zpráv přes Codex. Gmail zůstává pouze
pro čtení. Přílohy se Terře nepředávají. Změnu tréninku musí hlídat vlastník.

**Další krok**

Po schváleném vydání ověřit aktivaci a další termín hodinové kontroly.
Nejasný přenos se neopakuje.

**Navrhované další kroky**

Při první nové zprávě ověřit výsledek bez výpisu soukromých údajů.
Dál platí samostatná kontrola obnovy přístupu v režimu Google Testing.

**Technický důkaz**

- Skutečná Terra zpracovala jediné smyšlené přání a vytvořila český návrh.
- Místní WebKit ověřil filtr, převzetí, podpis, odmítnutí přepisu, uložení a zamčení.
- Syntetické testy pokrývají čas, souhlas, výpadek, restart, šifrování a souběh.

## 2026-12-15 22:32 CET — Pošta Samanthy, osobní upozornění a rodinné odpovědi

**Hotovo**

P2+ vydáno a zapnuto. Lokální P3 přidává soukromé upozornění, přehled
návrhů, samostatné odesílání a výjimku pro ověřené rodinné zprávy.

**Rozhodnutí**

Rodinná odpověď má vždy jednu kopii vlastníkovi. Aktivně ho přizvat
jen pro osobní odpověď či spolupráci. Pro náročné úkoly je nově ve hře
ChatGPT s přílohami. Do vyjasnění cesty zůstávají úkoly v přehledu.

**Další krok**

Před aktivací ověřit vydání, nový souhlas Googlu a přesné čtyři adresy.
Při nejasném stavu příjem ověřit, neopakovat přenos.

**Navrhované další kroky**

Na smyšleném dokumentu ověřit cestu k ChatGPT i bezpečný návrat výsledku.
Žádný soukromý soubor při vývoji nepředán.

**Technický důkaz**

- Luna potvrdila ebef172c, 163 testů a 5 kontrol, Terra zapnuta v 22:14 CET.
- WebKit s náhradou Gmailu ověřil adresy, kopii, zrušení, potvrzení a zamčení.
- Skutečná Terra odlišila syntetický úkol s tabulkou bez pokusu o odpověď.
- Syntetické testy ověřily výpadek, změnu kopie a jednorázové podání.

## 2026-12-15 22:55 CET — Pošta Samanthy, potvrzení příjmu

**Hotovo**

Místně lze zapnout potvrzení přímých zpráv i od nových pisatelů. U úkolu
Samantha přislíbí zaslání informací nebo řešení. Úkol zůstane otevřený.

**Rozhodnutí**

Terra rozpoznává obsah. Potvrzení příjmu má vlastní stav. U rodiny se
zachová kopie, mimo ni odejde pouze pevný text. Automaty a neověřené zprávy
se přeskočí. Přijetí úkolu samo nepovoluje přístup k souborům ani předání.

**Další krok**

Po vydání ověřit Google oprávnění k odeslání na účtu Samanthy.

**Navrhované další kroky**

Ověřit rodinné adresy, skutečné kontrolní vlákno a cestu zpracování příloh
přes ChatGPT. Zatím je potřeba slíbené výsledky vyřídit ručně.

**Technický důkaz**

- Skutečná Terra správně vyhodnotila čtyři smyšlené zprávy. WebKit ověřil
  odmítnutí, zapnutí a vypnutí volby, otevřený úkol i zamčení.
- Simulovaný Gmail ověřil oddělené potvrzení a výsledek ve stejném vlákně,
  rodinnou kopii, kontrolu po výpadku a ochranu před opakováním.

## 2026-12-16 13:32 CET — Pošta Samanthy a nová ilustrace

**Hotovo**
Cockpit odděluje požadovaný výsledek od potvrzení a umožňuje ručně doplnit přehlédnutý úkol. Lokálně lze připravit odpověď s jednou novou ilustrací.

**Rozhodnutí**
Míla zadal vývoj od rozpoznání prosby po návrat obrázku. Adresy vlastníka se ověřují samostatně. Nová automatika je standardně vypnutá.

**Další krok**
Po schváleném nasazení ověřit na jednom povoleném námětu skutečný obrázkový výstup.

**Navrhované další kroky**
Ověřit doručení JPEG a teprve poté případně zapnout automatiku. Vstupní dokumenty zůstávají samostatným tématem.

**Technický důkaz**
Tři syntetické zprávy správně posoudila Terra. V lokálním WebKitu prošla oprava úkolu, náhled, simulované schválení a zamčení. Žádný skutečný e-mail s obrázkem neodešel.

## 2026-12-16 14:11 CET — Odpověď s ilustrací a hodinový limit

**Hotovo**
Samantha rozpoznává obě vlastní adresy. Zkušební odpověď s jednou ilustrací dorazila do cílové schránky a úkol se uzavřel. V pozdravu byl překlep.

**Rozhodnutí**
Míla schválil nejvýše tři automatická zadání za posledních 60 minut. Limit platí dohromady pro vlastníka a tři členky rodiny. Rodinné odpovědi mají povinnou kopii vlastníkovi.

**Další krok**
Samostatně vydat opravu kontroly doručenky a nový limit po schválení p+n.

**Navrhované další kroky**
Po ověření adres v aktualizovaném Cockpitu zapnout automatiku pro nové žádosti. Ověřit první skutečnou automatickou odpověď.

**Technický důkaz**
Přesná shoda obrázku s náhledem v odeslané poště, odpovídající identifikátor ve schránce příjemce. Testy blokují čtvrtou žádost těsně před koncem hodiny a uvolní místo přesně po 60 minutách.

## 2026-12-16 15:31 CET — Obrázky vyžadující rozhodnutí

**Hotovo**
Automatické ilustrace bez lidí jsou zapnuté. Místní oprava řeší upozornění na osobní ilustraci a kontrolu času přijatého potvrzení.

**Rozhodnutí**
Rozsah automatického odesílání zůstává stejný. Nové rozhodnutí o použití osobní podoby zatím nepadlo.

**Další krok**
Domluvit podobu požadované ilustrace před ručním vyřízením.

**Navrhované další kroky**
Po schválení vydat opravu a ověřit první automatické doručení u podporované ilustrace.

**Technický důkaz**
Ověření přijatého potvrzení na skutečném vlákně bez odeslání prošlo. Testy odmítly posun bez vazby na interní ID i změnu obsahu. Prošlo 30 cílených testů obrazových odpovědí se simulovanou poštou a vyhodnocením.

## 2026-12-16 16:13 CET — Přeposlaná pošta a upravená příloha

**Hotovo**
Místní verze umí zpracovat pokyn nad přeposlanou zprávou. Zkontroluje upravenou kopii a návrh odpovědi, případně vysvětlí neúspěch a nechá úkol otevřený.

**Rozhodnutí**
Míla chce dokument a návrh odpovědi zpět do vlastní pošty. Odeslání původnímu pisateli zůstává na něm. První verze pracuje s jedním dokumentem a samostatným souhlasem.

**Další krok**
Po schválení vydat připravené změny Pošty Samanthy.

**Navrhované další kroky**
Po ověření vlastních adres a samostatném souhlasu zapnout práci s dokumenty a vyzkoušet návrat jedné neosobní tabulky přes Gmail.

**Technický důkaz**
Skutečné modelové zpracování zkušebního Wordu a Excelu, 25 cílených testů dokumentů, ověření přepínače v prohlížeči. Gmail a doručení byly simulované.

## 2026-12-16 17:08 CET — Pětiminutová kontrola Pošty Samanthy

**Hotovo**
Terra vyhodnotí novou poštu po úspěšné obnově každých pět minut. Cockpit ukazuje příští termín. Převzaté opravy doručenky a práce s přílohami zachovávají kontrolu příjemce.

**Rozhodnutí**
Míla schválil p+n a zapnutí předávání obsahu skutečných příloh u nových žádostí ze svých ověřených adres. Frekvence kontroly nemění hodinové limity.

**Další krok**
Ověřit vydání, souhlas v běžícím Cockpitu a čas další pravidelné kontroly.

**Navrhované další kroky**
Při prvním skutečném požadavku ověřit návrat upravené přílohy a návrhu odpovědi výhradně vlastníkovi.

**Technický důkaz**
Prošlo 142 testů Pošty Samanthy včetně okraje intervalu, výpadku, restartu a limitu obrázků. Edge se simulovaným API ověřil pětiminutový údaj a zapnutí i vypnutí dokumentů. Živé doručení přílohy těmito testy doloženo není.

## 2026-12-16 17:54 CET — Ruční zalomení řádků v příloze Wordu

**Hotovo**
Pětiminutové čtení a práce s přílohami vlastníka jsou v provozu. Ověření skutečného vstupu odhalilo odmítnutí běžného zalomení. Místní oprava dovoluje změnit řádek bez sloučení se sousedním textem.

**Rozhodnutí**
Dosavadní pravidla doručení a ochrany proti opakování zůstávají v platnosti.

**Další krok**
Po schválení vydat opravu čtečky.

**Navrhované další kroky**
Ověřit doručení výsledku z nového zadání po opravě.

**Technický důkaz**
Přímá zkouška v paměti a nezávislé načtení dočasné kopie potvrdily zachování ostatního textu a zalomení. Prošlo 28 testů dokumentů včetně simulovaného vrácení přílohy vlastníkovi.

## 2026-12-16 18:36 CET — Text po příloze, upřesnění a úprava vzhledu Wordu

**Hotovo**
Pošta místně skládá text na obou stranách souboru. Podporuje ověřené opakování vlastní žádosti, dotaz na chybějící zadání a upravenou sazbu DOCX.

**Rozhodnutí**
Míla schválil všechny tři úpravy. Výsledek i dotaz se vracejí pouze na ověřenou vlastní adresu. Citaci bez aktuálního pokynu nelze vykonat.

**Další krok**
Ověřit samostatné vydání opravy po schválení.

**Navrhované další kroky**
Při novém požadavku ověřit doručení a rozložení upraveného dokumentu ve Wordu.

**Technický důkaz**
156 testů pošty a ověření stavu v Edge. Skutečná Terra rozlišila opakování, zrušení a žádost k upřesnění. Umělý Word prošel skutečným modelovým zpracováním, kontrolou a vykreslením. Odeslání bylo simulované.

## 2026-12-16 19:58 CET — Pošta Samanthy, čtení přeposlané žádosti bez vlastního zadání

**Hotovo**
Místní oprava doptání při přeposlání bez vlastního textu. Terra shrne požadavek i z vnořené citace. Dotaz neotevírá přílohu ani neslibuje výsledek.

**Rozhodnutí**
Míla požaduje čtení e-mailu původního pisatele. Detaily může převzít ChatGPT při krátkém zadání vlastníka. Výsledek se vrací jen vlastníkovi.

**Další krok**
Po schválení vydat opravu. Dřívější zprávy se automaticky neopakují.

**Navrhované další kroky**
Ověřit doručení jediného dotazu při novém přeposlání běžné žádosti bez úvodu a výsledek při krátkém vlastním zadání.

**Technický důkaz**
Živý audit ukázal přečtení bez odpovědi. V simulovaném Gmailu skutečná Terra vybrala otázku u běžné žádosti a přeskočila rizikovou. S krátkým pokynem ChatGPT přesunul v umělém DOCX termín z pondělí na středu a zachoval cenu 300 Kč. Podrobnosti byly pouze v přeposlané zprávě.

## 2026-12-16 20:26 CET — Pošta Samanthy, ověření výsledku a sazba životopisu

**Hotovo**
Lokální rozlišení kroků zpracování a důvodů odmítnutí. Sazba po řádcích a možnost shrnout doložené přednosti přímo v životopisu.

**Rozhodnutí**
Zachovat nezávislou kontrolu a počet modelových relací. Při chybě odeslat vlastníkovi pevné vysvětlení bez neověřených dat. Neopakovat starší zprávu.

**Další krok**
Po výslovném schválení vydat změnu pošty.

**Navrhované další kroky**
Ověřit novou přílohu v provozu a zkontrolovat stránkování ve Wordu.

**Technický důkaz**
Původní živý záznam potvrzuje načtení vstupu a souhrnný stav review. Na umělém dokumentu se podařilo rozlišit neúplné řešení. Po doplnění profilu se zdrojovými řádky prošla práce i nezávislá kontrola. Simulované odeslání pouze vlastníkovi, výsledný DOCX ověřen i přes textutil. Prošlo 48 testů práce s dokumenty.

## 2026-12-16 20:59 CET — Pošta Samanthy, ověření vlákna a chybějící příloha

**Hotovo**
Místní oprava kontroly References a pevná žádost o chybějící soubor při úpravě dokumentu.

**Rozhodnutí**
Zachovat shodu příjemce, pořadí identifikátorů, těla a vazbu na přijaté potvrzení. Samotný druh multipart/mixed nedokládá přílohu. Původní podání se neopakuje.

**Další krok**
Po schválení vydat změnu pošty.

**Navrhované další kroky**
Ověřit nový požadavek s přiloženým souborem a doručení odpovědi v cílové schránce.

**Technický důkaz**
Původní potvrzení prošlo místním čtením po sjednocení mezer v References. Testy blokují změny obsahu, pořadí a cizí identifikátor. Skutečná Terra se simulovanou poštou vyvolala při chybějící příloze jediný dotaz bez stažení souboru či spuštění práce.

## 2026-12-16 21:18 CET — Pošta Samanthy, původní příloha při upřesnění

**Hotovo**
Přímá odpověď na ověřený dotaz Samanthy může využít jedinou původní přílohu stejného vlastníka. Nový soubor má přednost. Krátké popisy pracovních pozic se při sazbě drží pohromadě.

**Rozhodnutí**
Míla schválil oba související commity k vydání a jeden ověřený výsledek předchozího zastaveného požadavku. K navázání je nutné potvrzené přijetí bez dosavadního pokusu o zpracování dokumentu či odeslání výsledku.

**Další krok**
Ověřit vydání obou oprav a provést schválenou zkoušku s kontrolou kopie před odesláním.

**Navrhované další kroky**
Po ověření výsledného podání porovnat příjem v cílové schránce včetně nevyžádané pošty. Neopakovat podání.

**Technický důkaz**
92 testů dokumentů a obrázků. Při simulaci pošty se skutečnou Terrou byla jednou použita původní příloha a schválená kopie prošla kontrolou textutil. Přístup k příloze selže při jiné adrese, změně vlákna, nejednoznačnosti nebo chybějícím potvrzení. Místní ověření totožnosti zdroje při opakovaném načtení prošlo.

## 2026-12-16 22:34 CET — Pošta Samanthy, větší přílohy a čištění skenů

**Hotovo**
Čtečka získá text i za velkou samostatnou přílohou. Při žádosti o vyčištění skenu vytvoří Mac ověřenou obrazovou kopii PDF. Terra pro tuto úpravu nepotřebuje obsah stránek.

**Rozhodnutí**
Míla schválil tři úpravy a jejich p+n. Zvýšení z 900 kB na 20 MB se váže na ověřené adresy a nové žádosti vlastníka. Zachovat ochranu proti opakování a kontrolu vlákna před odpovědí.

**Další krok**
Ověřit vydání a aktivaci vyššího limitu v nastavení dokumentů.

**Navrhované další kroky**
U nové žádosti ověřit doručení PDF a porovnat s originálem jemné čáry i barvy. Ostré přehyby mohou zůstat patrné. Kopie neobsahuje textovou vrstvu.

**Technický důkaz**
Při čtení skutečné zprávy získán celý text bez změny hodnocení. Skutečná Terra rozpoznala syntetickou žádost. Simulace Gmailu zvládla vstup 20 000 000 bajtů, větší soubor odmítla před stažením. Na dvou stranách ověřeny rozměry, zesvětlení podkladu a zachování barevné značky. Skutečná odpověď během zkoušek neodeslána.

## 2026-12-17 06:32 CET — Pošta Samanthy, přeposlání s původní zprávou a skenem

**Hotovo**
Přeposlaná zpráva může obsahovat původní text kolem přílohy i v HTML citaci. Vyčištění skenu zvládne PDF s vloženým souborem. Do výsledku přejdou jen viditelné stránky.

**Rozhodnutí**
Míla požaduje zpracování přeposlání se zahrnutou původní zprávou. Práci zadává ověřený vlastník a výsledek se vrací pouze jemu.

**Další krok**
Po souhlasu s p+n ověřit nasazenou verzi.

**Navrhované další kroky**
Ověřit doručení výsledku bez opakování předchozích podání.

**Technický důkaz**
191 poštovních testů. PDFium a Poppler ověřily výsledek skutečného skenu v paměti bez vloženého souboru. Skutečná Terra rozpoznala syntetickou žádost s původním textem. Odeslání bylo simulované.

## 2026-12-17 09:29 CET — Pošta Samanthy, nasazená oprava přeposílání a čištění skenů

**Hotovo**
Pošta nyní v provozu rozlišuje vlastní pokyn od původní přeposlané zprávy.
Při čištění skenu zpracuje viditelné stránky PDF a vynechá vložené soubory.

**Rozhodnutí**
Míla schválil vydání obou připravených změn.

**Další krok**
Ověřit doručení vyčištěného PDF při novém zadání. Starou zprávu neopakovat.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
Verze 0711083f prošla 299 testy a pěti kontrolami po restartu. Pošta je
připojená, schválený limit je 20 MB. Živý test s odesláním neproběhl.

## 2026-12-25 20:41 CET — Knihovník ve společném chatu Cockpitu

Hotovo — Knihovník vrací domácí knihy i ověřitelné výsledky z veřejného
katalogu v jednom společném chatu. Sklad se porovnává v Cockpitu.

Rozhodnutí — Použije stávající chat, App Server a knižní katalog. Veřejný
záznam s podobným názvem uvádí jako nejistou shodu.

Další krok — Po samostatně schváleném vydání přejmout živý dotaz v běžném
Cockpitu.

Navrhované další kroky — Na stejný vstup navázat rolí Zdravotního poradce.

Technický důkaz — Samostatný prohlížeč, skutečný domácí i veřejný katalog,
jeden potvrzený modelový tah a veřejný odkaz v odpovědi. Šest domácích a
osm veřejných karet, celý jeden dotaz za 25,1 s.

## 2026-12-27 07:32 CET — Knihovník v Knihovně a názvy zpráv ve Zdraví

Hotovo — Knihovník je v Knihovně a hledá v knihách i článcích. Název nové
zdravotní zprávy se navrhne z přepisu a v existujícím záznamu jde upravit.

Rozhodnutí — Vlastní rozhovor Knihovníka používá společný App Server.
Návrhy názvů zdravotních zpráv vznikají lokálně z rozpoznaných nadpisů.

Další krok — Po potvrzeném p+n ověřit obě opravy v běžícím Cockpitu.

Technický důkaz — Prohlížeč a živý webový tah Knihovníka, šest domácích knih
a šest domácích článků. U zprávy prošlo skutečné OCR, návrh názvu, změna
uloženého záznamu a jeho vyhledání pod novým názvem.

## 2026-12-28 18:09 CET — Lékárník a doporučená návštěva lékaře

**Hotovo**
Lékárník může posoudit a pojmenovat domácí či volně prodejnou možnost i
při běžném doporučení vyhledat lékaře. Návštěva má vlastní část odpovědi.

**Rozhodnutí**
Domácí evidence, ověření vhodnosti a doporučení péče mají vlastní stav.
Klinicky odůvodněná možnost na předpis je výslovně označená.

**Další krok**
Po samostatném vydání ověřit vykreslený výsledek na cvičném dotazu na zub.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
17 cílených testů prošlo. Cvičné scénáře pokrývají domácí a volně
prodejné možnosti, výdej na předpis i neúplné údaje.

## 2026-12-28 18:23 CET — Úplné zprávy pro Lékárníka

**Hotovo**
Lékárník pracuje s úplnými uloženými přepisy vybrané osoby. Markdown
se automaticky obnovuje. Okno neposkytuje volbu jednotlivých zpráv.
Chybějící údaje o balení se zobrazí jako položky k ověření.

**Rozhodnutí**
Míla schválil využití celého Markdown přehledu vybrané osoby ve
stávajícím modelu. Přehledy obou osob jsou oddělené.

**Další krok**
Po samostatném vydání ověřit vykreslený výsledek na cvičných zprávách.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
18 cílených testů prošlo. Cvičná zpráva uložená po přípravě dotazu
byla součástí úplného vstupu. Test ověřil oddělení obou profilů.

## 2026-12-28 20:03 CET — Navazující odpovědi v poradci

**Hotovo**
Nová odpověď je nahoře. Při navazujícím dotazu poradce zobrazí nové
informace bez opakovaných bloků.

**Rozhodnutí**
První rozbor zůstává členěný. Nové důležité varování se zobrazí také
v krátké odpovědi.

**Další krok**
Po samostatném vydání ověřit navazující rozhovor v běžícím Cockpitu.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
Cvičný rozhovor ověřuje pořadí karet, absenci opakovaných nadpisů a viditelné
nové varování.

## 2026-12-28 23:51 CET — Hovorové dotazy na domácí lék

**Hotovo**
Přímá hovorová otázka na zásobu zobrazí příslušný evidovaný název,
i když se vhodnost přípravku nepodaří doložit.

**Rozhodnutí**
Použije se místní rozpoznání formulace i explicitní záměr od modelu.
Vhodnost přípravku zůstává samostatný výsledek.

**Další krok**
Po samostatném vydání ověřit cvičný dotaz na běžícím Cockpitu.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
Původní stav reprodukoval prázdnou domácí evidenci. Cvičná regrese
ověřuje přesný původní dotaz, další formulaci a zachování názvu při
neúspěchu ověření léčiva.

## 2026-12-29 00:03 CET — Záměr dotazu určuje model

**Hotovo**
Lékárník poznává dotaz na léky z otázky a návaznosti rozhovoru.

**Rozhodnutí**
Záměr určuje pouze model. Kontrola registrace, balení a vhodnosti běží
po jeho rozhodnutí.

**Další krok**
Vydat oba navazující commity Zdraví schváleným p+n a ověřit běžící Cockpit.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
20 cílených testů prošlo. Cvičné průchody ověřují hovorové znění,
návaznost na předchozí dotaz a respektování rozhodnutí modelu.

## 2026-12-29 10:19 CET — Lékárník 2.0

**Hotovo**
Samostatná záložka vyhledá domácí balení, zobrazí fotografii a expiraci,
naváže na předchozí výsledek a nabídne kontrolu až tří přípravků.
Změněný profil a zásoba vyžadují novou přípravu dotazu.

**Rozhodnutí**
Míla schválil vývoj Lékárníka 2.0. Kontrola krabičky následuje po výběru
a platí pro tento rozhovor. Místní inventář lze číst bez volání modelu.

**Další krok**
Po samostatném schválení vydání ověřit živý průchod na cvičném případu.

**Navrhované další kroky**
Žádné nové.

**Technický důkaz**
27 testů Zdraví prošlo. Edge ověřil dva rozměry okna, dvě osoby,
navazující dotaz, potvrzení obalu, nový případ, kombinaci i naléhavou větev.
Skutečný Tesseract na cvičné fotce zaměnil číslici, proto se síla ručně
opisuje z balení. Model a SÚKL v tomto průchodu zastoupila cvičná data.

## 2026-12-31 21:35 CET — Rodinná historie vedle Zdraví

**Hotovo**
Samostatná stránka se žněmi a čtyřmi tlačítky. První otevírá rodokmen
v nové kartě, ostatní tři jsou označeny jako připravované.

**Rozhodnutí**
Rodinné údaje a názvy větví patří do místních podkladů. Výběr je číselný,
povoleny jsou jen konkrétně přiřazené místní dokumenty.

**Další krok**
Po samostatném schválení vydání ověřit přístup služby k Dokumentům
a průchod ze skutečného telefonu.

**Navrhované další kroky**
Další tři soubory přiřadit, až budou k dispozici.

**Technický důkaz**
Tři cílené HTTP testy prošly. Edge na 320, 390, 768 a 1366 px ověřil
rozložení. Ověřen odkaz z nabídky, shodné bajty HTML, izolovaný původ,
vyhledávání, navigace na kartu, vložený snímek a návrat do Cockpitu.

## 2027-01-01 10:32 CET — Ověřené vydání Rodinné historie

**Hotovo**
Rozcestník je v běžícím Cockpitu. První tlačítko načítá místní dokument.

**Rozhodnutí**
Míla zadal vydat všechny čekající změny. Vydání zahrnulo dva commity.
Soukromý obsah zůstal mimo Git.

**Další krok**
Vydání je uzavřené. Při návratu neopakovat původní p+n.

**Navrhované další kroky**
Zkouška na skutečném iPhonu a doplnění tří rodů, až budou podklady.

**Technický důkaz**
Účtenka 17ae5c925be17596526edd6bf562cbdc, 5b13dcd8, push a nasazení potvrzeny.
1 128 testů a pět provozních kontrol. Při ověření 1. 1. 2027 odpověděly nabídka
i první dokument HTTP 200. Obsah dokumentu se shoduje s místní a archivní kopií.

## 2027-01-01 19:25 CET — Čtení rodokmenů bez závislosti na iCloudu

**Hotovo**
Místní Cockpit otevřel celý první rodokmen. Pokud čtení selže, zobrazí zprávu s návratem
na výběr rodů. Původní dokumenty zůstaly zachované.

**Rozhodnutí**
Pracovní archiv patří na externí disk. Hotová vydání pro Cockpit jsou v domovské složce
`Cockpit/Genealogie`. Zástupce na Ploše vede do místní složky Cockpit. Stejný okruh
čtenářů i soukromý katalog zůstávají zachované.

**Další krok**
Po schváleném nasazení ověřit úplnost přenosu z běžící služby.

**Navrhované další kroky**
Potvrdit otevření na původních zařízeních. S dalšími větvemi počkat na Mílu.

**Technický důkaz**
Sedm HTTP testů. I při zablokovaném přístupu testovací služby k Dokumentům a archivu
souhlasil otisk celého HTML. Edge načetl strom, vyhledávání i vložené snímky.
