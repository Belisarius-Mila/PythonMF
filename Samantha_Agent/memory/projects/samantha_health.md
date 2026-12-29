# Samantha Health a asistenti v Cockpitu

## Rozhodnutí

První místní verze pracuje se dvěma domácími profily. Volba profilu určuje zařazení a rozsah hledání v jednom Cockpitu. Zprávy se načítají jednotlivě na pokyn uživatele. Uživatel kontroluje přepis a potvrzuje uložení. TXT návrh v0.3 je v Downloads.

## Místní pilot 25. 12. 2026

- Zdraví v hlavní nabídce Cockpitu vede k importu PDF, JPEG, PNG a HEIC do 6 MiB, revizi přepisu, hledání s diakritikou i bez ní a stažení originálu. Datum vyšetření se zadává při revizi.
- Před uložením se originál ani přepis nezapisují do archivu. Pro české fotografie je připraven místní Tesseract. PDF využívá stávající dokumentovou extrakci. Při nepoužitelném OCR lze přepis doplnit ručně.
- Databáze SQLite s FTS5 v místním Application Support spojuje zprávu, původní bajty a kontrolní součet v jedné transakci. Opakované uložení stejných dat má v jednom profilu stejné ID. Pilot přijímá jen místní požadavky na Macu přes stávající ochranu Cockpitu.
- Cílené HTTP testy ověřují import, JPEG a PDF, shodu originálu, výsledky v obou profilech, opakovaný import a odmítnutí přístupu přes proxy. Headless Edge se syntetickou fotografií ověřil skutečný Tesseract, revizi, uložení, hledání, originál a přepnutí profilu. Zkouška reálných zpráv, zapojení pravidelné zálohy i přístup z iPhonu zůstávají otevřené.

## 27. 12. 2026 — Název zprávy

Při importu se nabízí název podle typu dokumentu a nadpisu rozpoznaného
vyšetření. Když je přepis nejednoznačný, nabídne se obecný název. Uživatel
si název upraví při importu nebo po otevření již uložené zprávy. Návrh
se počítá místně a existující názvy se přepisují pouze po potvrzení
konkrétní úpravy. Přejmenování aktualizuje fulltext ve stejné transakci.

Návrh byl ověřen na existujícím přepisu pouze čtením. Prohlížečový test
použil cvičnou fotografii a prošel skutečným OCR, uložením, návrhem nového
názvu a vyhledáním po přejmenování. Originál se po přejmenování shoduje.

## 27. 12. 2026 — Zdravotní poradce

- Vlastní chat ve Zdraví pro vybraný profil. Uloženou zprávu lze otevřít tlačítkem Probrat s poradcem. Místní fulltext připraví až čtyři úryvky a lékárna ukáže možné shody. Uživatel před zpracováním vybere úryvky. Model dostane jen potvrzené podklady, bez originálů a bez umístění domácích balení. Předchozí krátké odpovědi a otázky zůstávají v otevřené stránce zvlášť pro každý profil.
- App Server používá existující model a dočasné vlákno bez webového hledání, MCP nebo nástrojů k práci se soubory. Časté naléhavé formulace vyvolají pokyn k volání 155 už v místním rozhraní. Odpověď rozlišuje naléhavost, nejistotu, možné příčiny, další kroky, vyšetření k probrání, varovné příznaky a doplňující otázky.
- Konkrétní léčivo vyžaduje údaje o věku, současných lécích, alergiích a omezeních. Domácí balení musí mít existující vazbu na kód SÚKL a uživatel ověřuje obal, identitu a expiraci. Registrace, způsob výdeje a příbalová informace se načítají ze SÚKL v okamžiku dotazu. Samostatný modelový krok Lékárníka posoudí indikaci, omezení a možné interakce. Předpisová možnost se zobrazuje k posouzení lékařem. Odpověď neobsahuje doporučené dávkování.
- Stavy dotazu jsou dočasné. Po přerušení čekání lze ověřit původní výsledek bez dalšího volání modelu. Produkční přejímka na Macu a pravidelná záloha archivu zůstávají otevřené.
- Místní Edge se skutečným App Serverem ověřil odpověď z potvrzené cvičné zprávy, oddělení profilů a okamžitou odezvu bez modelu na naléhavý dotaz. Živé kontroly SÚKL potvrdily načtení registrovaných variant pro domácí, volně prodejný i předpisový režim. Ověření vhodnosti jednotlivých typů a odmítnutí nesprávné lékové formy pokrývají cílené testy. Do živé modelové zkoušky vstoupila jen cvičná zpráva.

## Trvalý profil a domácí lékárna

Zdraví ukládá současné léky a alergie zvlášť pro každý profil do místní
databáze. Věk počítá z jednoznačné vazby na rodinný kalendář nebo
z data uloženého v profilu. Při shodě více osob vyžaduje jednorázový
výběr. Profil lze otevřít a upravit přímo v poradci.

Oba modelové kroky dostávají úplný aktivní inventář bez umístění balení.
Lékárník ověřuje konkrétní kandidáty podle registrace, způsobu výdeje
a příbalové informace SÚKL. U domácího balení lze zobrazit podmíněnou
možnost s požadavkem na kontrolu obalu, síly a expirace. U vhodné samoléčby
může poradce navrhnout i volně prodejnou možnost z lékárny.
Pokud zdravotní poradce při výslovném dotazu na lék nepředá použitelný
návrh, může vhodné možnosti přímo vyhledat Lékárník a následně je ověřit.

Přímý dotaz na lék nebo krátké upřesnění staví výsledek Lékárníka před
obecný výklad. Ověření odděluje indikaci, klinickou vhodnost a kontrolu
krabičky. Evidované domácí balení se může zobrazit s výslovnou informací,
že vhodnost nebyla potvrzena. Cvičný případ reprodukoval vyřazení
registrovaného domácího balení jen kvůli nepotvrzenému obalu.

U dotazu na pálení v krku neprocházely při načtení registrovaného přípravku
běžné názvy forem jako pastilky a sprej. Resolver nyní rozpozná pastilky
a rozlišuje sprej do úst nebo krku od nosního. Výsledek při dotazu na krk
ukáže položky evidované v domácí kategorii bolest v krku i bez vazby
na SÚKL. Záznam zásoby má vlastní stav a nezakládá posouzení použití.

## 28. 12. 2026 — Posouzení léků při doporučené návštěvě lékaře

Běžná návštěva lékaře nebo zubaře má samostatnou část a nevyřazuje
domácí ani volně prodejnou možnost. Při dotazu na lék Lékárník znovu
hledá alternativu, pokud první posouzení nabídlo jen neověřenou domácí
možnost nebo možnost na předpis. Na předpis označuje jen ověřený
přípravek k probrání s lékařem při absenci posouzené domácí či volně
prodejné možnosti. U bolavého zubu se mohou zobrazit evidované položky
ze související kategorie včetně umístění a upozornění na ověření
vhodnosti. Při neúplném kontextu nebo nevhodnosti se vysvětlí omezení.
Naléhavá péče má přednost.

Regresní případ používá cvičný inventář a simulované ověření. Rozlišení
dočasné úlevy a následného zubního ošetření odpovídá účelu
[doporučení ADA](https://www.ada.org/resources/research/science/evidence-based-dental-research/living-guideline-program/adult-adolescent-pain-management-toothache).
Živé ověření v běžícím Cockpitu následuje po samostatném vydání.

## 28. 12. 2026 — Úplný přehled pro Lékárníka

Míla zvolil předávání celých uložených přepisů z vybraného profilu
stávajícímu modelu. Po uložení nebo přejmenování zprávy se v adresáři
archivu obnoví soubor Markdown daného profilu. Před posouzením se přehled
znovu sestaví z aktuálního stavu SQLite, včetně starších importů.
Lékárník předává celý Markdown ve všech krocích posouzení. Rozhraní
ukazuje rozsah před odesláním. Výběr jednotlivých úryvků byl odstraněn.

Při vhodné shodě může model vybrat identifikátor skutečné domácí položky
bez potvrzené síly, expirace či příbalové informace. Výsledkem je název
z evidence s konkrétním seznamem k ověření. Posouzená doporučení si
zachovávají kontrolu příbalové informace, indikace a zdravotního kontextu.
Místní průchod ověřen na cvičných datech a bez přenosu skutečných zpráv.

## 28. 12. 2026 — Navazující odpovědi v poradci

Navazující dotazy používají krátkou přímou odpověď. Model dostává
předchozí zobrazené body a opakované řádky se při běžné naléhavosti filtrují.
Nové klinické informace se zobrazují bez opakovaných nadpisů. Při akutním
stavu má pokyn k péči přednost. Nová karta se zobrazí před staršími
a zobrazení se posune k výsledku.

## 28. 12. 2026 — Hovorový dotaz na domácí lék

Formulace „prášek z naší domácí lékárny“ dříve neprošla rozpoznáním záměru.
Poradce tak přeskočil výpis domácích shod i doplňující výběr Lékárníka.
Rozpoznání nyní pokrývá hovorové tvary a bere v úvahu explicitní záměr
rozpoznaný modelem. Když ověření léčiva nevyjde, stále se ukáže odpovídající
domácí evidence s údaji k ověření. Samotné pojmenování zásoby nevypovídá
o klinické vhodnosti.

## 29. 12. 2026 — Záměr dotazu určuje model

O výslovném dotazu na lék nebo domácí zásobu rozhoduje pouze model podle
významu otázky a předchozího dialogu. Bývalý slovní filtr byl odstraněn.
Strukturované rozhodnutí spouští výpis evidence a doplňující výběr
kandidátů. Kontrola přípravku a vhodnosti používá stávající postup.

## 29. 12. 2026 — Lékárník 2.0 v místním Zdraví

- Čtyři záložky sdílejí přepínač osoby. Lékárník je výchozí. Místní hledání ve skladu a filtry expirace pracují bez modelu. Pořadí shod používá existující hodnocení Lékárny. Náhledy vznikají ze zdroje příslušného záznamu, bez předání cesty nebo obrázku modelu.
- Zdravotní poradce a Lékárník mají samostatný rozhovor pro každou osobu. Server pro navázání uchovává původní otázku a nejvýše sedm dalších výměn včetně pořadí zobrazených variant, důvodů a výhrad. Výsledek je dostupný 15 minut. Nový problém zahájí prázdný rozhovor. Změna profilu nebo zásoby před odesláním vyžaduje novou přípravu. Datum potvrzení profilu se doplní až při jeho uložení.
- Přirozený dotaz posuzuje model. V záložce Lékárník proběhne výběr v prvním kroku a případné posouzení příbalových informací ve druhém. Původní poradce zachovává doplňující výběr. Obě role po potvrzení dál pracují s celým přehledem vybrané osoby a zásobou bez umístění. Kontrola jednoho až tří konkrétních přípravků vyžaduje shodu všech zadaných variant s údaji SÚKL a čitelný text letáku. Neúspěšná shoda brání závěru o kombinaci. Jde o orientační přehled pro konzultaci s odborníkem, bez dávkování.
- Krabičku identifikuje otisk záznamu a pořadí mezi identickými kopiemi. Síla, forma a název se kontrolují i u známého kódu. Potvrzení obalu a expirace patří zvolenému balení v tomto rozhovoru. Sklad se nemění. Místní OCR navrhuje název a formu, případně jednoznačně označenou expiraci. Sílu uživatel přepisuje podle obalu, protože cvičný snímek prokázal záměnu číslic.
- Lokálně prošlo 27 testů Zdraví a syntetický průchod Edge na šířkách 1100 a 390 px, včetně skutečného Tesseractu. V prohlížečové zkoušce byly odpovědi modelu a registru simulované. Živé posouzení, přejímka na fyzickém zařízení a vydání zůstávají samostatné kroky. Přístup je nadále pouze z místního Macu.
