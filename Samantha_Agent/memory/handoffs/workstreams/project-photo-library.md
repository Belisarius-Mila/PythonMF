<!-- SAMANTHA_CURRENT_STATUS_START -->
# Knihovna fotografií — kontrola a mazání z Mintu

Nazev: Knihovna fotografií
Pracovni proud: project-photo-library
Typ: Project
Priorita:1
Stav: mazání při třídění jedním kliknutím ověřeno místně, čeká na vydání.
Pripomenout pri startu: ano
Datum: 2027-01-02

Co je hotove: v záložce Ke kontrole stačí kliknout na Smazat u označených snímků ve skupině nebo u zobrazené dávky do 20 originálů. Ostatní potvrzení zachována.
Co neni hotove: rozpoznávání rodiny ani plošný popis knihovny. Do každého budoucího textového popisu patří datum pořízení, GPS a spolehlivě identifikovaná jména.
Dalsi krok: po samostatném schválení vydat Cockpit spolu s odpovídajícím sestavením pomocníka přes photo_library_build a ověřit stav na Macu i ovládání v Mintu.
Riziko: každý uživatel Cockpitu může jedním kliknutím odebrat označené originály na všech synchronizovaných zařízeních. macOS může vyžádat vlastní potvrzení. Neopakovat nejistou dávku.
Zmenene nebo relevantni soubory: app/frontend/photo_library, cockpit_photo_library.py, photo_library.py, photo_library_bridge.swift a technical/photo_library.md.
[PRIPOMENOUT] Převzít označené rodinné reference pro pilot popisů.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## 2026-11-30 10:17 CET — Samostatné založení projektu

Hotovo: vlastní projektový záznam oddělený od Knihovny článků a obecného
Cockpitu, dohledatelný stav a úplný TXT v Downloads.
Rozhodnutí: Míla výslovně zadal založit regulérní projekt a přerušit do večera.
Další krok: večerní navázání na reference a konečná kritéria, bez automatických jobů.
Navrhované další kroky: řízený průchod, ověření kvality a UI podle projektové paměti.
Technický důkaz: zdrojový katalog a kanonická vazba project-photo-library;
readback TXT, zachovaných12 popisů,0 aktivních fotoúloh. Brána a commit jsou
v private photo_library_project_20261130/completion.json.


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

## 2026-12-14 10:26 CET — Obnova nedostupných náhledů ve stávající sadě

Sada má volbu **Znovu načíst nedostupné náhledy**. Ukazuje stav zvolené sady
a průběh obnovy. Mac znovu načte jen chybějící náhledy. Hotové náhledy,
pozice i uložené volby se použijí dál. Neúspěšný náhled zůstává k dalšímu
ručnímu pokusu.

Apple Fotky při živém auditu potvrdily přítomnost všech 390 dříve
nedostupných snímků, včetně 233 ze sady 18 a 154 ze sady 19. Regrese
pokrývají starší sadu, novou verzi snímku, opakovaný požadavek a restart.
Míla zadal vývoj a p+n. Provozní výsledek vede účtenka project-photo-library.

## 2027-01-02 05:34 CET — Mazání při třídění

Ověřeno 82 testy včetně rozhraní, serveru a nativní simulace. Oddělené
sestavení prošlo vlastní kontrolou bez přístupu ke knihovně. Zachován
jednorázový výběr i ověření výsledku. Žádné skutečné mazání ani nasazení.
