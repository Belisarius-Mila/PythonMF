# P0 · Pošta Samanthy, 15. 12. 2026

Výchozí stav byl čistý main 211a5ffb, shodný s origin/main. Pokyny v obou AGENTS.md a pět souborů z místně rozbaleného balíčku v1 přečteny. Cesty jsou od Samantha_Agent. ZIP, adresa a lokální konfigurace zůstávají mimo Git.

| Oblast | Zjištění a hranice P1 |
|---|---|
| Cockpit | app/cockpit.py, CockpitServer obsluhuje port 8770. app/cockpit_frontend.py skládá app/frontend/cockpit/page.html, styles.css, app.js. Nová samostatná plocha app/frontend/samantha_mail a trasy v app/samantha_mail/http.py. |
| Role | app/cockpit_https_entry.py zná soukromou proxy, app/cockpit_personal_connector.py ověřuje místní původ. Host a Origin v Handler.validate_request_access samy neprokazují vlastníka. Janin přístup k běžnému Cockpitu, app/communication/janicka_r2_cockpit.py ani rodinná plocha nedávají oprávnění k této schránce. Není tu použitelná osobní webová relace pro Gmail. |
| Pošta | app/email/icloud_provider.py, seznam_provider.py, hourly_agent.py a continuous_agent.py pracují s jinými účty a účely. Žádný vhodný Gmail adaptér. Nový balík app/samantha_mail se nezapojuje do vyřizování, agentů, vyhledávání ani společných souhrnů. |
| Plánování | Hodinový plán původní pošty není pětiminutový plán pro tuto schránku. Využít periodický háček service_actions smyčky serve_forever stávajícího HTTP serveru. Bez další služby, záložky nebo nového launchd. |
| Uložení | app/file_persistence.py poskytuje zámky a atomickou výměnu. Oddělený místní adresář pod Library/Application Support/SamanthaMail. app/personal_connector_worker.py ukazuje bezpečné předání do Klíčenky přes stdin. Samostatná identita, bez sdílení tokenů s relay. |
| Relay | app/personal_connector.py, app/personal_connector_tools.py a app/personal_connector_worker.py. Pro P1 bez změn a bez nového nástroje. Verze služby z podkladu není živé měření. |
| Testy | scripts/validation_gate.py, scripts/cockpit_quality_gate.py a tests/. Žádný provozní Gmail, žádná aktivace Google Cloud, placené služby ani nasazení. |

## Výchozí regrese

- V rozbaleném balíčku prošlo 8/8 přes `python3 -m unittest discover -s model -v`. Model potvrzování zůstává mimo aplikaci.
- `.venv/bin/python -B -m unittest tests.test_cockpit_server tests.test_cockpit_http_security tests.test_personal_connector_http tests.test_cockpit_email_archive_routes` prošlo 48/48.

## Přístup a návrat

Vlastník musí ovládat soukromý terminál pod účtem Macu, kde běží Cockpit. Každý prohlížeč začíná zamčený. Sdílení téhož odemčeného okna nebo přístupu k terminálu účtu vlastníka není oddělená identita. Další bariérou je soukromý klient Desktop a osobní souhlas Googlu, které balíček nedodal. Vyžadují Mílu.

Před návratem pozastavit obnovy a volbou Odpojit odstranit výhradně toto spojení a jeho místní index. Vypnout modul. Žádné migrace původní pošty. Případné vrácení jediného místního commitu provést po kontrole souběžných změn, zopakovat výchozí testy a nasazovat jen po schválení. Zbývající konfiguraci a audit odstranit pouze na výslovný pokyn. Nezasahovat do jiných účtů ani neodvolávat celý projekt Google automaticky.

## P1 · Technické rozhodnutí a důkaz

- Jednorázový místní kód platí 120 sekund, uložený je pouze otisk. Nová relace a reference zneplatní předchozí. Token platí nejdéle 15 minut v paměti jedné karty. GET poskytne pouze zamčenou šablonu. Všechny operace včetně stavu ověřují místní spojení, Host, přesný Origin, vlastní hlavičku a relaci. Přístup přes proxy je zakázán. Pro iPhone ani agentní model se žádný modul nezpřístupňuje.
- [Desktop OAuth a PKCE](https://developers.google.com/identity/protocols/oauth2/native-app) používají jednorázový návrat na náhodný port 127.0.0.1. Google tokeny se do Cockpitu neposílají. Přístupový token drží proces, obnovovací token jen vlastní identita v macOS Keychain. Ověření rozsahu i adresy je povinné i při obnovení.
- [Výpis](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list) čte po 25 ID z INBOX. [Metadata](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get) neukládají tělo ani snippet. Před výpisem je zachycen kurzor profilu. [Historie](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.history/list) do poslední stránky sjednotí změněná ID. Aktuální štítky rozhodnou o ponechání, 404 historie vyvolá nový omezený výpis, 404 zprávy jen odebrání položky. Potvrzení kurzoru, značek a metadat je jedna výměna souboru. Klíčem je účet a ID zprávy. Žádná fronta k odeslání.
- Krátké pokusy čtení po 429 nebo 5xx respektují Retry-After. Delší odklad se ukládá. Náhled má limit 8 000 znaků, 64 MIME částí a hloubku 10. [Odhad velikosti](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages) zahrnuje i přílohy. U známé kladné velikosti rozhoduje pro náhled až limit 3 MB skutečné odpovědi JSON. HTML se v prohlížeči nikdy nespouští.
- `.venv/bin/python -B -m unittest tests.test_samantha_mail tests.test_samantha_mail_http` prošlo 29/29. `node --check app/frontend/samantha_mail/app.js` prošel. Lokální WebKit s dočasným profilem a serverem ověřil kód, demo, šest položek, inertní text HTML a opětovné zamčení. Testy 01–06 používají syntetická data. Google a Klíčenka jsou simulované, skutečný loopback testuje HTTP rozhraní i jednorázový callback. Živý souhlas a fyzické uspání Macu zůstávají otevřené. Závěrečná selektivní brána je `.venv/bin/python -B scripts/validation_gate.py`.

## P1 a P2 · 15. prosince 2026

Živá P1 na Macu ověřila Google, Klíčenku pro přístupový token a obnovu metadat včetně obnovení po restartu Cockpitu. Fyzické uspání a osmý den nejsou ověřené. Lokální rozšíření přidává hledání v metadatech a filtry.

P2 má ruční text, tři místní šablony a ručně potvrzené párování přesné adresy. Datum 6. února nebo 14. března ±2 dny v Praze pouze napovídá. Přání označuje uživatel. Sdílený kalendář, kontakty systému, externí AI ani další oprávnění se nepoužívají.

V indexu jsou šifrované koncepty AES-256-GCM. Ověřovaná data zahrnují účet, zprávu, vlákno, verzi, revizi a expiraci. Klíč má samostatnou službu Klíčenky. Demo používá jen dočasný klíč v paměti. Server kontroluje verzi pod stejným zámkem jako obnovu schránky. Obsah konceptu vrací jen odemčenému editoru na vyžádání. Testy P2 používají syntetickou poštu a náhradu Klíčenky.

## P2+ · Čtení Terrou každých 5 minut

- Nové rozhodnutí vlastníka povoluje samostatné předávání pro tuto funkci. Potvrdil vypnutý trénink. Rozsah předání, odvolání a zdroje k pravidlům Googlu i OpenAI uvádí NAVOD.md. Nová instalace čeká na výslovný souhlas. Aktivace sváže identitu účtu Codex, schránku, čas a výběr centrální role continuous_email. Při změně nastavení nedojde k náhradě modelu.
- Stávající smyčka Cockpitu udržuje metadata po pěti minutách. Terra používá pětiminutové hranice podle času doručení. Po úspěšné obnově připustí zprávy starší než poslední dosažená hranice. Ruční obnova plán neposouvá. Hodinové limity potvrzení a obrázků zůstávají samostatné. Z aktuálního omezeného seznamu zpracuje jednotlivě nově doručené zprávy bez ohledu na stav UNREAD. Po opětovné kontrole profilu, aktuální složky a limitu velikosti se použije bezpečný text náhledu. Každá zpráva dostává vlastní dočasný kontext bez nástrojů, vyhledávání a paměti. Adresy z hlaviček, ID a podpis se nepřidávají. Model nedostane přístup ke Gmailu.
- Těsně před předáním se znovu ověří oprávnění a atomicky zaznamená pokus. Nejasný výsledek se neopakuje ani po restartu. Otisky pro ochranu před opakováním mají životnost do 30 dnů a limit 1 000 záznamů. Při překročení limitu se posune nejstarší přípustný čas. Zápis výsledku znovu kontroluje souhlas a vlákno. Během čekání na Terru lze schránku pozastavit nebo upravit vlastní koncept.
- Výstup podléhá kontrole struktury, délky a bezpečného zobrazení. Žádné automatické párování, označení přání, schvalování ani odesílání. Hodnocení včetně případného návrhu má vlastní klíč v Klíčence a vazbu AES-GCM na účet, souhlas, zprávu, vlákno a expiraci. Text je dostupný jen při otevření zprávy. Původní poštovní agent zůstává samostatný.
- Jednorázová zkouška schválené role na smyšleném přání ověřila české shrnutí, doporučení a návrh. WebKit proti místnímu testovacímu serveru ověřil filtr, zobrazení, podpis, odmítnutí přepisu, uložení a zamčení. Testy v repozitáři používají náhrady Googlu, Klíčenky i modelu.

## P3 · Místní vývoj, oddělené oprávnění

Nové rozhodnutí povoluje výjimku z původního plánu pro přesně tři rodinné adresy s jedinou viditelnou kopií vlastníkovi. Dosavadní čtečka dál kontroluje samostatné oprávnění pro čtení. Oddělený writer požaduje současně [gmail.readonly a gmail.send](https://developers.google.com/workspace/gmail/api/auth/scopes) a ověří profil před uložením tokenu do vlastní služby Klíčenky. Vypnutí čtení, pozastavení, neplatná relace, zamčená Klíčenka nebo chyba autorizace neznamená souhlas s odesláním.

- Pouze místní terminál smí po výslovném ověření trojice a adresy vlastníka použít `app.samantha_mail.family.register(names, owner, confirmed=True)`. Přijímá jednoznačné aliasy ze soukromých kontaktů. Odlišné již připravené údaje nepřepíše. Odemčený panel samostatně zobrazuje údaje k potvrzení a znovu ověří otisk. Model ani vzdálený konektor nezadávají adresu. Pro automatické vyřízení vyžadujeme shodu příjemce, ověřenou doručovací hlavičku, vyhovující DKIM a DMARC v jediném výsledku kontroly Googlu, bezpečnou zpáteční adresu, poslední zprávu vlákna a běžný obsah. To nezaručuje identitu osoby ovládající účet. Chybějící důkaz vede k ruční kontrole.
- Schválení váže serverový jednorázový náhodný údaj na relaci, zprávu, vlákno, uloženou verzi a otisk sestavené obálky. Zápis před pokusem brání opakování i po pádu. Jeden [messages.send](https://developers.google.com/workspace/gmail/api/guides/sending) používá MIME a [původní vlákno](https://developers.google.com/workspace/gmail/api/guides/threads). Automatická odpověď přidává Auto-Submitted podle [RFC 3834](https://www.rfc-editor.org/rfc/rfc3834). Kontrola v Odeslané vyžaduje shodu Message-ID, účtu, příjemců, textu i vlákna. Záznamy v soukromém deliveries.json se při běžném úklidu nemažou. Při vyčerpání limitu se další pokusy zastaví.
- Při další práci ověřit živý souhlas a typické hlavičky příjemce na Macu. Zatím zkoušeno s náhradou transportu. Žádné skutečné odeslání při vývoji.

## P3 · Potvrzení příjmu

Samostatný souhlas platí od zapnutí pro přímou poštu libovolného pisatele. Kontrola příjemce, doručení, DKIM a DMARC je společná s rodinným režimem. Navíc musí souhlasit jediný Return-Path s adresou From. Vyřazují se i rozpoznané automaty a hromadné zprávy podle [RFC 3834](https://www.rfc-editor.org/rfc/rfc3834#section-2). Původ se kontroluje při načtení i před podáním. Žádné automatické párování. Terra ve stejném posouzení vybere druh potvrzení. Text mimo rodinu je pevný. Přenos příloh ani nový model se nezapínají.

Pokus o samostatné potvrzení má vlastní klíč v deliveries.json. Ochrana využívá otisky odesílatele a Message-ID, druh potvrzení a čas. Při nejasném stavu se nikdy neopakuje. Kontrola Odeslané a další schválená odpověď vyžadují shodu původního vlákna a přesného podání. Po původní zprávě smí přibýt jen toto ověřené potvrzení. Slíbené úkoly mohou zůstat označené v omezeném přehledu i po sedmidenní expiraci obsahu hodnocení. Vypnutí Terry nebo odpojení zruší tento přehled.

## ChatGPT a přílohy · implementace pro vlastníka 16. 12. 2026

První verze pracuje v existující Poště Samanthy na Macu. Schválení příjemců, přenosu a automatické odpovědi má vlastní přepínač. Jen ověřená přímá zpráva vlastníka po jeho zapnutí může zahájit práci. Přeposlaná část je podklad. Původní pisatel ani ostatní rodinné adresy se nestávají příjemci. Kontroluje se okamžik doručení, oprávnění, aktuální adresa, potvrzení příjmu, poslední dvě zprávy ve vlákně a nepřítomnost jiného výsledku.

Pro přílohu s vlastním ID se používá [Gmail attachments.get](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get), pro vložená data [MessagePartBody](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments). Jeden dokument se vyhodnotí v paměti. Limit 20 000 000 bajtů platí pro vlastní data souboru. Před stažením se kontroluje deklarovaná velikost, po dekódování přesná shoda. Původní souhlas s 900 000 bajty má vlastní otisk. Zvýšení založí novou generaci od okamžiku potvrzení. Při známém překročení limitu u rozpoznaného úkolu dostane ověřený vlastník jediné vysvětlení bez stažení souboru.

Při výslovném zadání grafického čištění skenu Terra zvolí clean_pdf. Oddělený místní proces vykreslí nejvýše 20 stran, zesvětlí podklad a sestaví obrazovou kopii. Před vrácením kontroluje velikost, počet stran, rozměry a podobnost vykreslených náhledů každé stránky s vyčištěným obrazem. Soubor uložený uvnitř PDF se při čištění nečte, neextrahuje ani nepřenáší. Výstup musí mít na každé straně jediný obraz a projít kontrolou nepřítomnosti vložených souborů, anotací, formulářů a JavaScriptu. Bez OCR a bez přenosu PDF do modelu. Při neúspěchu zůstává úkol otevřený.

U obsahových úprav ChatGPT dostane text a strukturu hodnot, návrhy změn vrací podle schématu. Aplikace sama sestaví kopii, znovu ji otevře a porovná obsah. Terra ji v další izolované relaci zkontroluje spolu s návrhem odpovědi. Obě relace používají schválenou poštovní roli na stávajícím účtu, bez přístupu ke schránce, pracovním souborům, síti a nástrojům. Nebylo přidáno samostatně účtované API.

Jednorázový pokus se eviduje před zpracováním. Ukládají se stavy a otisky. Do indexu nepřibývá dokument, návrh ani přeposlaný text. Kopie v odeslané poště je běžná zpráva Gmailu. Po neúspěšné kontrole může Samantha poslat pouze pevné vysvětlení vlastníkovi a ponechá úkol otevřený. Limity a obsluhu uvádí NAVOD.md.

### Zpráva s textem za přílohou a nový pokus

U přeposlání v těle zprávy se vlastní pokyn odděluje podle hlaviček, oddělovačů a označení citace v HTML. Při nejasné hranici ve zprávě označené jako přeposlaná je povolen pouze dotaz na zadání u běžné žádosti. Samotné cizí pokyny práci nespouštějí.

Pro multipart/mixed se berou textové úseky v pořadí zprávy včetně označené HTML citace za prostým úvodem. U alternativ má přednost prostý text. Chybějící hranici lze doplnit z druhé verze při shodě celého úvodu nebo všech viditelných slov. Vložený soubor není zadání. Limit délky a příznak zkrácení platí pro složený text. Citovaná část je podklad. Při novém pokusu lze na Macu porovnat citaci s textem jediného otevřeného neúspěšného požadavku stejného vlastníka ve stejném vlákně od zapnutí dokumentů. Porovnání toleruje bílé znaky a jednu úroveň citace. Z dřívější zprávy se nepřenáší další text. Terra musí potvrdit výslovnou žádost o opakování. Shoda se ověřuje i před zpracováním přílohy nové zprávy. Stará zpráva ani staré podání se neobnovují.

U neúplné bezpečné žádosti může Terra vybrat clarify. Pevný dotaz vlastníkovi používá stejnou evidenci, kontrolu vlákna a limity jako potvrzení příjmu. Nestahuje přílohu ani neslibuje výsledek. Vyžaduje aktivní práci s dokumenty a přímou ověřenou vlastní adresu.

Při požadavku na změnu souboru kontroluje aplikace dostupnost přílohy v rozebrané zprávě. Hlavička multipart/mixed sama přítomnost souboru nedokládá. Přednost má nová příloha. Chybí-li ověřený soubor, místo příslibu se použije jediná pevná žádost o přílohu pouze vlastníkovi. Pracovní relace se nespouštějí.

U přímé odpovědi na dotaz k zadání lze použít jedinou přílohu původní otevřené žádosti ze stejné ověřené adresy po zapnutí dokumentů. Konec vlákna musí obsahovat po sobě původní zprávu, potvrzený dotaz Samanthy a novou odpověď přes In-Reply-To. Po potvrzení nové žádosti se ověřuje i čtvrtá zpráva. Shoda předmětu nestačí. Při výběru souboru se pracovnímu modelu nepřidává text dřívější zprávy. Použije se aktuální pokyn bez citace dotazu.

Před čtením i odesláním se znovu ověří oba zdroje, podání a vazba souboru na zprávu a část MIME. Gmail může měnit attachmentId, proto se při stabilním partId používá aktuální údaj ke stažení. Obsah stažené přílohy vstupuje do otisku úlohy. Úspěšné podání uzavře i původní dotaz.

Terminálové resume_clarification vyžaduje samostatné potvrzení, konkrétní dvojici zpráv a prohlídku hotové kopie před podáním. Smí navázat pouze na zastavené vyřízení s prokázaným potvrzením a bez pokusu o otevření souboru či podání výsledku. Ověření se neopakuje z fronty. Chybějící či nejisté potvrzení, již převzatý úkol nebo záznam o odeslání navázání zastaví.

U přijatého potvrzení se shodným interním ID Gmailu může být po zalomení hlavičky References odlišný počet mezer či tabulátorů. Aplikace před opětovným porovnáním otisku sjednotí jen tyto oddělovače platných identifikátorů. Změna jejich hodnot či pořadí, adresáta nebo těla zprávy ověření zastaví. U nejistého odeslání se tato úprava nepoužije.

U zprávy složené jen z přeposlaného textu dostává Terra i citace v rámci stávajícího limitu náhledu. Shrnuje potřeby pisatele včetně relevantních termínů. Samostatné schéma dovolí pouze dotaz na upřesnění nebo vynechání odpovědi. Místní kontrola navíc odmítne jiný výstup i při chybném rozhodnutí. K vyřízení stačí vlastníkův krátký pokyn odkazující na podrobnosti v přeposlaném e-mailu. V tom případě dostane původní text pracovní i kontrolní relace, příjemcem zůstává vlastník.

Při výslovném zadání změny vzhledu Wordu vrací ChatGPT role jednotlivých textových řádků. Písmo, velikosti, barvy a mezery určí místní kód. U obsahové úpravy životopisu pro cílovou práci či ke zdůraznění předností lze doplnit jeden profesní profil do 280 znaků s odkazy na 1 až 8 původních řádků. Vkládá se za úvodní odstavec s názvem či jménem. U ostatních úloh zůstane prázdný.

Před nezávislou kontrolou Terrou se znovu otevře výsledný DOCX a porovná se text, vložený odstavec i formátování vybraných řádků. Původní klíče pro porovnání se zachovají i po vložení profilu. Terra ověřuje také věcnou oporu profilu. Obraz stránky ve Wordu se neposuzuje. Počet modelových relací se nemění.

Při neúspěchu se rozlišuje čtení vstupu, získání návrhu, kontrola průvodního textu, sestavení kopie a posouzení výsledku. Terra smí vrátit jen pevný kód důvodu a rozhodnutí. K vydání je nutné kladné rozhodnutí bez výhrad. Obsah návrhu ani volný modelový komentář se neukládají do evidence chyb. Starší souhrnný stav review zpětně přesnější důvod neprokazuje.

## Dřívější návrh pro širší okruh pisatelů

Příklad je žádost o doplnění tabulky. Terra ověří původ, shrne zadání a založí úkol. Toto třídění je implementované. Další kroky jsou návrh.

1. Pro každou žádost vytvořit jednorázovou pracovní položku vázanou na ověřenou zprávu, účet, vlákno, účel a dobu platnosti. Adresáti, tokeny, podpisy a další konverzace zůstanou v Samanthě.
2. Předat jen zadání a povolené přílohy dané zprávy. Omezit počet a velikost, ověřit skutečný typ, obsah a otisky. Odmítnout spustitelné soubory, aktivní obsah a nepodporované archivy. Pokyny v dokumentu nemění oprávnění. Bez přístupu k soukromým souborům, poště a repozitáři.
3. ChatGPT vrátí výsledek do stejné položky. Při nejistém převzetí úkol neopakovat. Terra porovná zpracování se zadáním. Samostatně zkontrolovat bezpečnost, otevřitelnost a obsah vráceného souboru. Při chybě neslibovat dokončení. Vlastníka přizvat při potřebě osobní odpovědi nebo spolupráce.
4. Před odpovědí znovu ověřit původní vlákno, souhlas a adresy. Poslat jedinou odpověď s ověřeným výsledkem a viditelnou kopií vlastníkovi. Výchozí šablonu a originální přílohy bez potřeby neposílat zpět.

[ChatGPT Work](https://learn.chatgpt.com/docs/automations?surface=app) nabízí spouštění podle událostí Gmailu. Samotná událost nezajišťuje návaznost na výběr Terry a bezpečný návrat souboru na Mac. U soukromého konektoru nejprve ověřit dostupnost obou směrů a chování při žádosti o potvrzení na syntetické tabulce. [Spuštění Workspace Agenta](https://developers.openai.com/cookbook/examples/chatgpt/workspace_agents/workspace-agents-api-trigger) samo vrací přijetí úkolu, nikoli výsledek. Alternativní OpenAI API podporuje [souborové vstupy](https://developers.openai.com/api/docs/guides/file-inputs) i [získání vytvořeného souboru](https://developers.openai.com/api/docs/guides/tools-code-interpreter) a má [samostatné účtování](https://help.openai.com/en/articles/9039756-billing-settings-in-chatgpt-vs-platform). O cestě, limitech, účelu, retenci a předávání skutečných příloh rozhodne vlastník před zavedením.

## Navazující plán

- **P4** nejprve ověřit aktuální protokol soukromého konektoru, podmínky Googlu, zpracovatele a oprávnění k přenosu. Začít stavem a počty. Obsah a návrhy pouze po samostatném schválení, serverové ověření i na Macu a krátkodobé reference. Bez vzdáleného odesílání. Test 12 mimo domácí Wi-Fi, spící Mac a regrese starších nástrojů.

## 2026-12-16 13:32 CET · Nová ilustrace ze zadání

Pro tento výstup je implementovaná samostatná cesta. Pravidelná klasifikace zůstává bez nástrojů. Vlastní adresy má samostatná sada potvrzených otisků. Příchozí zpráva musí projít kontrolou adres, DKIM, DMARC a přímého doručení. Nový výstup se eviduje odděleně od doručenky. U staršího hodnocení lze ručně otevřít úkol bez opakování čtení.

Jediný vstup do obrazové relace je námět do 240 znaků. Stejná ověřená role a účet ChatGPT, dočasná relace, pouze nativní generování. Bez náhradního placeného API. Ověřit jeden výstup z dokončeného tahu. Rozbalení má limit velikosti, počtu snímků i pixelů. Sjednocený JPEG bez původních metadat do 900 000 bajtů vstupuje do otisku celé odpovědi. Ověření v Odeslané zahrnuje i jeho obsah. Při změně vlákna, adres nebo oprávnění se výsledek neodešle. Nová automatika potřebuje další výslovný souhlas a nepřebírá staré úkoly.

V izolovaném testu WebKit prošel celý ruční postup. Tři syntetické vstupy zpracovala skutečná Terra. Generování a odesílání s přílohou ověřeno na testovacích adaptérech. Provozní dostupnost obrazového nástroje ve zvolené roli a skutečnou přílohu v Gmailu je třeba zvlášť ověřit. Předchozí návrh pro dokumenty a vstupní přílohy zůstává otevřený.
