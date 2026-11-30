<!-- SAMANTHA_CURRENT_STATUS_START -->
# Knihovna fotografií — stav pro večerní navázání

Nazev: Knihovna fotografií
Pracovni proud: project-photo-library
Typ: Project
Priorita:1
Stav: rozpracovane; přerušeno do večerního navázání a doplnění kreditu
Pripomenout pri startu: ano
Datum: 2026-11-30 10:17 CET

Co se resilo:
- Vyčlenění fotografií z obecného Cockpitu do samostatného regulérního projektu.
- Rychlý místní výběr nad trvalými popisy místo opakovaného čtení celé knihovny.

Co je hotove:
- Původní aplikace v Cockpitu,12 uložených popisů a místní FTS5+E5 index.
- Místní dotaz12–16ms nad12 popisy po startu.20k syntetických záznamů/128
  opakovaných textů:0,132s medián; neplést s přesností celé knihovny.
- Úklid37 testovacích souborů dokončený, originály a hotové výsledky zachované.
- Katalogový projekt a vlastní projektová paměť, handoff a TVBCP.

Co neni hotove:
- Celoknihovní popisovací běh, nové UI, klasifikace dokumentů a známé rodinné osoby.
- Večer má Míla dodat reference v Downloads/Reference_rodina,5–8 na osobu a
  případné starší reference; zatím je nepřebírat jako existující.
-3 pracovní commity jsou nyní ve společném main; finální vydání
  dokládá až účtenka společného p+n.

Dalsi krok:
[PRIPOMENOUT] Večer ověřit kredit a rodinné reference, dohodnout finální kritéria.
Míla nyní schválil společné p+n všech commitů. Placený průchod fotografií
zůstává zastavený; generování popisů se tím nepovoluje.

Navrhovane dalsi kroky:
- Doplnit řízený jednorázový průchod a průběžné hledání v již hotové části.
- Odděleně ověřit osoby a drobné motivy, sjednotit skutečný objekt a jeho zobrazení.
- Integrovat pracovní větev a samostatně potvrdit nasazení.

Zmenene nebo relevantni soubory:
- memory/projects/photo_library.md; memory/technical/photo_library.md.
- memory/tvbcp/workstreams/project-photo-library.md.
- Větev data/photo-search-poc-20261129, HEAD4ce11623: d28bccd9/c979fd31/4ce11623.
- Downloads/Knihovna_fotografii_stav_a_navazani_2026-11-30.txt.

Bezpecnost / neukladat:
- Žádné fotografie, reference, jména rodiny, citlivý OCR obsah nebo API klíče do Gitu.
- Zachovat důkazy placených tahů; nejistý tah neopakovat. Originály nemazat.
- Lokální registrace není důkaz živého nasazení. Registr se v běžícím UI
  objeví po samostatně autorizovaném načtení nového runtime.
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
