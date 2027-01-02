<!-- SAMANTHA_CURRENT_STATUS_START -->
# TVBCP — Knihovna fotografií

ID: project-photo-library
Priorita:1
Stav: mazání při třídění jedním kliknutím ověřeno místně, bez nasazení
Pripomenout pri startu: ano
Kanonický handoff: memory/handoffs/workstreams/project-photo-library.md
Projektová paměť: memory/projects/photo_library.md

Samostatný projekt založený na výslovný pokyn Míly30.11.2026. Převzal věcnou
oblast Fotografií z project-cockpit; historii ponechává na původním místě.

## Přijatá rozhodnutí

- Jedna knihovna fotografií, vstup Knihovna → Fotografie, Mac/Mint jako hlavní UI.
- PhotoKit pro data, bez obsahového hledání Apple; nanejvýš50 finálních náhledů.
- Trvalé věcné popisy využitelné pro více dotazů. Místní slovní a významový
  předvýběr bez vzdáleného modelového tahu; obrazové ověření až u kandidátů.
- Jednorázové popisování celé knihovny je zamýšlený další krok po doplnění
  kreditu a potřebného řízení. Dosavadní pilot je omezený na12 snímků.
- Úklid testovacích podkladů dokončený; nyní nic dalšího nespouštět.
- Míla připravuje označené rodinné reference v Downloads/Reference_rodina.

## Dohodnuté téma k návrhu, dosud neimplementované

Typ obsahu fotografie/dokument/smíšený/neurčeno, podoba foto/sken/screenshot,
případný druh dokumentu; skutečný objekt versus figurka nebo kresba; osoby
podle označených referencí s nejistými výsledky k ověření. Konečnou podobu
kritérií dohodnout před velkým průchodem. Opravy jmen mají být samostatné
štítky; nehádat příbuzenství, totožnost ani chybějící detaily.

## Otevřené kroky

Po dokončení aktuálního třídění otevřít v záložce Ke kontrole další sadu.

1. [PRIPOMENOUT] Večer převzít reference a ověřit doplnění kreditu.
2. Stanovit kritéria a přejímku osob i drobných objektů.
3. Doplnit řízení celého průchodu, spotřebu, stop/resume a nové UI.
4. Samostatně integrovat3 pracovní commity a vyřešit autorizaci p+n.

## Důkazy a rizika

12 popisů111s +18s příprava. Místní dotazy12–16ms po startu2,4s.
20k syntetických záznamů ze128 opakovaných popisů0,132s medián; nevydávat
za obecnou přesnost nebo rychlost tvorby20k různých popisů. Model stále
zaměňuje některé vlastní barvy a pozadí; popis může ztratit malé detaily.
Žádný známý živý bílý pták nebyl pozitivním kontrolním vzorkem pilotu.

Historické implementační testy374/383/388 PASS jsou pro tři lokální commity,
ne pro živé nasazení. Soukromé completion receipts jsou uvedené v projektové
paměti. Fotografie, jména, reference a citlivý obsah patří mimo Git.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## 2026-11-30 10:17 CET — Založení regulérního projektu a přerušení

Hotovo: samostatná identita, vlastní stav, rozhodnutí a přejímací kroky.
Rozhodnutí: výslovné založení projektu Mílou; návrat k tématu večer.
Další krok: reference a kritéria po doplnění kreditu, nic automaticky nespouštět.
Navrhované další kroky: celoknihovní řízení, ověření osob a UI.
Technický důkaz: katalog project-photo-library, kanonický handoff/TVBCP,
TXT v Downloads. Přesná brána a commit v private project completion.json.


## 2026-11-30 — Začlenění připravených commitů

Hotovo: d28bccd9/c979fd31/4ce11623 ve společném main společně s Human–Adam.
Rozhodnutí: nový výslovný pokyn p+n všech commitů zahrnuje publikaci kódu.
Nemění pozastavení fotografických úloh ani potřebu dohodnout kritéria/reference.
Důkaz: private human_adam_permissions_release_20261130, finální brána a účtenka.
Rizika: místní index/popisy nemají nové živé UI a celý průchod není implementovaný.
Další krok: společné p+n a později zvlášť dohodnuté pokračování fotografií.

## 2026-12-06 15:58 CET — Kontrola fotografií před popisem

Hotovo: z náhledů ve Fotografiích lze procházet série, možné kopie, screenshoty
a snímky ke kontrole kvality. Volby se ukládají mezi návštěvami.
Rozhodnutí: smazání označených originálů je dostupné přímo ze skupiny se
samostatným potvrzením. K třídění se používají místní náhledy.
Další krok: schválené vydání a otevření záložky na Macu nebo Mintu.
Navrhované další kroky: ověřit doporučení podle osobní volby Míly,
poté rozhodnout o popisech všech ponechaných fotografií.
Technický důkaz: regresní test uživatelského rozhraní a syntetický průchod
včetně uchování rozhodnutí, zamítnutí změněného výběru a ověření výsledku mazání.

## 2026-12-06 17:06 CET — Společný výběr fotografií ke smazání

Hotovo: lze označovat v různých skupinách a projít společný seznam na Mintu.
Ze zobrazené dávky lze jednotlivé fotky odebrat a pak potvrdit až 20 originálů.
Rozhodnutí: jedna potvrzená dávka odpovídá jednomu požadavku na změnu knihovny na Macu.
Další krok: otevřít vydaný přehled na Mintu a projít vlastní uložená označení.
Navrhované další kroky: dokončit třídění před popisem ponechaných snímků.
Technický důkaz: testy stránek s více než 20 označeními ze dvou skupin, zrušení
potvrzení a oddělení nejistého mazání. Syntetický průchod ověřuje přesné originály
z různých skupin v jediné nativní operaci.

## 2026-12-06 18:24 CET — Dalších 400 fotografií

Hotovo: z přehledu Ke kontrole lze otevřít další sadu, přepnout zpět
na předchozí a projít společná označení ke smazání. U podobné fotografie
z jiné sady se zobrazuje číslo její sady.
Rozhodnutí: novou sadu spouští Míla tlačítkem Dalších 400. Výběr čerpá
z dosud nezařazených položek stejného katalogu; poslední sada může být kratší.
Další krok: po dokončení vlastního třídění otevřít na Mintu další sadu.
Navrhované další kroky: doplnit rodinné reference pro popis ponechaných snímků.
Technický důkaz: syntetické sady 400 + 400 + 5 bez opakování, souběžné
požadavky založily jednu sadu. Po chybě šlo pokračovat ve stejné sadě.

## 2026-12-06 22:19 CET — Obnova nezahájených dávek a fronta mazání

Hotovo: prokazatelně nezahájenou dávku lze uzavřít a vrátit její označené
fotografie k novému potvrzení. Ve vývoji je k dispozici filtr Jen vrácené
k potvrzení. Pomocník počká na dokončení jiné operace a Cockpit měří prodlevu
od skutečného odeslání. Při nejasné odpovědi po pokusu spustí čtecí ověření.
Rozhodnutí: uzavřený původní požadavek nemůže spustit mazání. Nové potvrzení
zůstává vázané na přesné snímky a verze v dávce do 20 originálů.
Další krok: po souhlasu vydat opravu a čerstvé potvrzení výběru vlastníkem.
Navrhované další kroky: ověřit výsledek po potvrzení na Macu.
Technický důkaz: nativní zkouška o zámek, souběžné žádosti, stará fronta a
návrat do přehledu přes HTTP. Soukromá účtenka photo_delete_recovery_20261206
eviduje přesný rozsah živé obnovy. Při obnově se původní žádosti uzavřely
před vstupem do PhotoKit.

## 2026-12-09 — Stabilní stránka při třídění fotografií

Oprava je připravená v oddělené pracovní kopii. Skupiny se po smazání
přeskupí a pozice zůstane podle čísla stránky v dané sadě. Nová sada se
otevře na první stránce. Pokud původní stránka zanikne, otevře se poslední
dostupná stránka. Dříve uloženou pozici podle snímku lze načíst při prvním
přechodu na nový formát.

Regresní zkouška reprodukuje skok z první na 16. stránku po smazání
snímku a ověřuje zachování první stránky i návrat na uloženou stránku
při přepínání sad. Další krok je schválené vydání a ověření v Mint.

## 2026-12-14 10:26 CET — Opakované načtení náhledů po výpadku

**Hotovo**

Pod Ke kontrole lze doplnit chybějící náhledy přímo ve zvolené sadě.

**Rozhodnutí**

Po výslovném kliknutí se obnoví jen nedostupné náhledy. Aktualizuje se
evidence snímku z Fotek a zachovává se hotové třídění a původní pozice.

**Další krok**

Schválené p+n a ověření obnovy u dotčených sad.

**Technický důkaz**

Živý čtecí audit našel všech 390 dříve nedostupných fotografií. Prošlo
17 cílených testů a Node, včetně verzí, kolize požadavků, přerušeného
běhu a zachování ručních rozhodnutí.

## 2027-01-02 05:34 CET — Mazání označených snímků jedním kliknutím

**Hotovo**

V záložce Ke kontrole lze u skupiny nebo právě zobrazené dávky kliknout na
Smazat bez opisování věty. Tlačítko ukazuje počet a upozorňuje na iCloud.

**Rozhodnutí**

Míla požádal o odstranění opakovaného potvrzování při mazání fotek.
Výjimka se týká označených originálů při třídění. Každý uživatel
Cockpitu je může odebrat ze všech synchronizovaných zařízení.

**Další krok**

Po souhlasu vydat změnu včetně odpovídajícího pomocníka na Macu.

**Navrhované další kroky**

Ověřit ovládání v Mintu. Systémový souhlas macOS může zůstat nutný.

**Technický důkaz**

82 testů prošlo včetně dvojkliku, rozdílné verze, změněného označení,
odmítnutí jiných výběrů a výpadku odpovědi. Nativní simulace proběhla
bez skutečného mazání.
