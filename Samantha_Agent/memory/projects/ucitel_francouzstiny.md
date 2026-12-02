# UcitelFrancouzstiny

Projekt: `project-ucitel-francouzstiny`, aktivní, první vývojová fáze.
Kanonický handoff: `../handoffs/workstreams/project-ucitel-francouzstiny.md`.
TVBCP: `../tvbcp/workstreams/project-ucitel-francouzstiny.md`.
Míla 2. 12. 2026 schválil grafické uspořádání z návrhu
`Francouzsky_ucitel_Janicka_navrh_2026-12-02.txt` v Downloads a výslovně zadal
založení projektu, proudu, vlastního MD a TVBCP.

## Cíl a schválené uspořádání

Soukromá webová učebna pro Janu v Cockpitu, přístupná přes Janičku.
Vlevo domluva a chat, uprostřed velká pracovní tabule, odpověď, analýza a
pokrok, vpravo sbalitelná gramatika s příklady. Alternativa Velká tabule
přesune gramatiku pod práci. Velikost hlavního textu 32/40/48 px.
Všechny panely vycházejí z jedné revize lekce; přepínání panelů ani zvuk
nespouštějí nové vyhodnocení. V uživatelské učebně nejsou vývojové nástroje.
Vývojový proud Human–Adam je samostatný kontext pro údržbu tohoto projektu,
nikoli rozšíření oprávnění učitele.

## První fáze: funkční základ

- Vstup Janička → Francouzština Jana · Učitel → `/ucitel-francouzstiny/`.
- Jeden pevný serverový žák Jana, psané odpovědi. Přítomný čas parler a aller
  v šesti osobách, šest krátkých vět a slovíčka z existujícího katalogu.
- Současný chat je výslovně označený průvodce první fáze: ukládá dotazy
  odděleně od odpovědí a nabízí připravený výklad. Nepředstírá živou Terru.
  Pro první základ byl navržen užší rozsah bez aktivace nové modelové role.
- Slovíčka a věty se porovnávají s konkrétním vzorem. Neshoda je ke kontrole
  varianty, nikoli prokázaná jazyková chyba. U konečného tvaru slovesa se
  kontroluje daná osoba. Diakritika zůstává významná.
- Nápověda nebo otevření gramatiky před odpovědí označí práci s pomocí.
  Poslech FR vzoru před odpovědí ve slovíčkách a větách nejdřív uloží nápovědu.
  Samostatně správné odpovědi mají opakování za 3 dny, s pomocí za 1 den,
  chyba či varianta ke kontrole hned. Chybná látka se také vrací po dvou
  dalších úlohách, pokud tolik úloh ještě zbývá; nejvýše 20 zadání v lekci.
- Nová lekce nabídne nejdřív splatné opakování stejného tématu, pak novou
  látku a nakonec dosud nesplatné položky. Řazení je doložitelné v pokroku. Souhrn sčítá všechny dovednosti,
  i když detail ukazuje nejbližších 100; názvy látky jsou čitelné pro žáka.
- Hotová FR nahrávka slovíčka je vázaná na UID, přesný zdrojový text a SHA.
  Čtení vzoru nebo opravy používá až po odhalení odpovědi francouzský hlas
  dostupný v prohlížeči. Bez FR hlasu oznámí nedostupnost, nenahrazuje češtinou.
- Živá Terra, diktování s kontrolou přepisu a hodnocení výslovnosti ještě
  nejsou aktivní. Není provedeno volání modelu, placená syntéza ani nahrávání.

## Data a obnova

Zdroj `../docs/data/vocabulary-fr-v2.json` se pouze čte. Vazba je přes stabilní
UID a SHA revize katalogu. Výchozí skutečný katalog má 523 aktivních karet;
uložená lekce drží vlastní snímek osnovy a vzorů pro pozdější bezpečnou obnovu.
Původní webové hry, jejich osobní filtry a browserové personal-hard se nemění.

Soukromá autorita: `data/private/french_tutor/lessons.sqlite3`, první výslovná
akce vytvoří adresář 0700 a DB 0600. Samotné GET nic nezakládá.
Tabulky: lessons (žák, téma, revize, pozice, snímek, fronta), attempts
(odpověď, rozbor, režim writing, pomoc), progress (dovednost, samostatnost,
pomoc, chyby, nejisté varianty, splatnost), messages, operations.
Odpověď, pokrok, revize a účtenka se ukládají atomicky v jedné transakci.

Každá akce má trvalé request ID a přesnou revizi. Stejné ID se stejným
obsahem nemění stav podruhé; jiný obsah nebo souběžná změna se odmítne.
Drafty odpovědi a chatu jsou oddělené v místním úložišti prohlížeče.
Nejistý požadavek blokuje další zápis; Obnovit stav jen dohledá původní ID,
nikdy automaticky neposílá znovu. Pokud účtenka dosud neexistuje, zůstane
blokace a draft zachovaný; nenabízí se nebezpečné nové ID pro stejný pokus.

HTTP povoluje pouze pevné akce a pole, stejný Origin, žádný klientský žák,
model, kořen, SQL nebo nástroj. Učebna používá stávající soukromý přístup
Cockpitu; nejde o další přihlašovací systém nebo veřejný web. Nevystavovat
samotné API jako veřejnou službu. Mikrofon je v této fázi zakázaný i hlavičkou.
Soukromé odpovědi, databáze a drafty nepatří do Gitu ani do diagnostických logů.

## Ověření a otevřená přejímka

20 cílených Python testů včetně 8 Node scénářů: obnova, ztracená odpověď,
idempotence, souběh dvou klientů, rollback, započítání poslechu jako pomoci,
zachování nově psaného dotazu během ukládání předchozího a souhrn nad 100 dovedností,
nejistá varianta bez
penalizace, zachování zdroje, všechny 4 skutečné okruhy a skutečné HTTP
routování Cockpitu. Finální programovou doménovou bránu a commit dokládá
soukromá `data/private/ucitel_francouzstiny_phase1_20261202/completion.json`.
Grafická kontrola nebyla dostupná (browser host unavailable, Safari cgWindowNotFound).
Fyzická přejímka velikosti textu, mobilní klávesnice a FR hlasu zůstává otevřená.

Vývojová větev `data/ucitel-francouzstiny-phase1-20261202`, commit `e47fd054`,
je začleněná do mainu. Po prvním zastaveném p+n Míla výslovně povolil
jednorázový registrovaný restart Adamem a nové p+n přes Lunu. Nové vydání
`b866bcdd7ddccc22bc61e16994471eff` je completed přímo v proudu učitele,
push/deploy confirmed, 3 commity do `b6e1a5be`, smoke5/5. GitHub a běžící
kód potvrzené; katalog36, Janička/učebna HTTP200, HTML přesně ze zdroje,
API523 karet/4 okruhy, FR MP3 s přesným otiskem. Camino/autosave beze změny.
Původní `2acd1174ab598bd4583bfb49d41f38fc` zůstává historicky nejistá,
nezměněná a nesmí se opakovat. Účtenka nového vydání ji zpětně nepotvrzuje.

Zdrojový důkaz: 2210 PASS; publikační brána převzala podepsanou účtenku
s pokrytím původního kódu a následných 67 dokumentačních testů.
Další krok: fyzická přejímka na Macu, pak vymezit živou Terru a diktování.
Současný závěrečný dokumentační zápis je místní pro další GitHub balíček;
nevyvolává další p+n ani restart.
Modelová role se později aktivuje samostatně podle role registry, doložených
nákladů a skutečné zkoušky kompatibility, bez vývojových oprávnění a bez
převzetí obecného profilu R2/Human–Adam.
