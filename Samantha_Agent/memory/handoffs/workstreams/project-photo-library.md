<!-- SAMANTHA_CURRENT_STATUS_START -->
# Knihovna fotografií — kontrola a mazání z Mintu

Nazev: Knihovna fotografií
Pracovni proud: project-photo-library
Typ: Project
Priorita:1
Stav: zobrazení na Mintu potvrzeno, doplněny společné dávky ze všech skupin
Pripomenout pri startu: ano
Datum: 2026-12-06 17:06 CET

Co je hotove: místní výběr až 400 fotek, skupiny, uchování rozhodnutí a potvrzené mazání přes PhotoKit.
Důkaz: syntetický průchod od výběru přes kontrolu verze po jediné schválené smazání ve fixture.
Rizika: obrazová podobnost a nízká ostrost jsou návrhy. Dostupnost originálu závisí na Macu.
Dalsi krok: ve Fotografiích otevřít Ke kontrole → Označené ke smazání. Doklad vydání obsahuje soukromá účtenka photo_review_batch_20261206/completion.json.
[PRIPOMENOUT] Pozdější rodinné reference a kritéria pro popis ponechaných fotek jsou samostatná etapa.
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
