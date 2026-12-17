# Pošta Samanthy v Cockpitu · návod pro Mílu

## Co je připravené

Příjem Gmailu byl připojen a vyzkoušen na Macu. Pokud už panel ukazuje připojenou schránku, přeskoč nastavení Googlu. Filtry a místní koncepty jsou součástí P2. Čerstvá instalace začíná vypnutá. Adresa a volitelný podpis jsou v soukromém souboru `account.json` mimo Git.

## Doručené a koncepty po nasazení P2

1. Na Macu otevři **Servis → Pošta Samanthy** a odemkni panel postupem níže. Hledání prochází jméno, adresu a předmět v načteném seznamu. Funguje i bez diakritiky. Filtr rozepsaných zpráv nebo přání zrušíš přes **Zrušit filtr**.
2. Otevři zprávu a zvol **Rozepsat odpověď**. U staršího záznamu si panel při prvním otevření doplní identifikátor vlákna z metadat. Jestli chybí, zkontroluj připojení. V režimu pouze metadata se text zprávy nestahuje.
3. Ručně můžeš psát i bez určeného příjemce. Pokud znáš adresu z nezávislého zdroje, vyplň ji a potvrď **Spárovat adresu**. Párování platí jen v tomto panelu. Jméno ani adresa v e-mailu samy nepotvrzují totožnost. U konfliktu hlaviček, automatických zpráv nebo vlastní adresy se příjemce nevyplní.
4. Pro spárovanou adresu zvol šablonu a **Vložit šablonu**. Text můžeš libovolně změnit nebo zavřít bez uložení. Tlačítko pracuje místně bez modelu. **Označit jako přání pro Sami** přidá místní značku a zpřístupní šablonu poděkování za přání. Datum je pouze vodítko. Do rodinného kalendáře se nepřenáší žádný obsah.
5. Zvol **Uložit koncept**. Před zamčením zkontroluj uloženou verzi. Panel při zamčení zahodí neuložené úpravy. V nabídce **Rozepsané** můžeš pokračovat nebo koncept smazat. Starší verze nepřepíše novější. Limit je 2 000 znaků. Koncept zůstane zašifrovaný na Macu nejdéle sedm dní od posledního uložení a jen po dobu přítomnosti zprávy v místním seznamu. Vyčištění nebo odpojení odstraní i koncepty a značky. Samostatný klíč spravuje Klíčenka. Uložení konceptu neodešle zprávu ani nezaloží koncept v Gmailu.

## P2+ · Terra pro novou poštu

1. V odemčeném panelu zkontroluj řádek **Terra**. Pokud už ukazuje čas další kontroly, vše je nastavené. Jinak ho rozbal. Zapnutí povolí i náhledy zpráv. Potvrď souhlas s předáním a vypnutý trénink v účtu ChatGPT, který používá Codex. Zvol **Zapnout čtení každých 5 minut**.
2. Při běžícím Cockpitu se seznam obnovuje každých 5 minut, například ve 14.00, 14.05 a 14.10. Po úspěšné obnově Terra postupně čte nové zprávy od zapnutí, včetně přečtených v Gmailu. Zpráva doručená přesně ve 14.05 přijde na řadu ve 14.10. Dokončení úkolu může trvat déle. Po probuzení nebo návratu sítě se kontrola doplní z dostupného přehledu. Platí limit 100 zpráv za posledních 30 dní. Při větším provozu nebo delším výpadku zkontroluj i Gmail. Bez nových zpráv se model nevolá.
3. Ve filtru **Přečtené Terrou** otevři zprávu. V detailu najdeš druh zprávy, shrnutí a zdůvodnění doporučení. Zkontroluj je oproti originálu. Přání pro Sami označuješ dál sám. U bezpečně spárované adresy může Terra připojit návrh. **Převzít do konceptu** ho vloží do editoru s místním podpisem. Uprav ho a ulož podle potřeby. Samotné čtení nic neodesílá.
4. U příliš velkého náhledu, přílohy bez textu nebo nečitelné struktury uvidíš informaci o chybějícím náhledu. Při zkrácení textu chybí návrh. Při nedostupném Codexu nebo Klíčence se další kontrola pokusí pokračovat. Při nejasném výsledku po zahájení přenosu se zpráva znovu automaticky nepředá. Ověř ji sám.
5. **Pozastavit** přeruší další čtení i obnovy, **Pokračovat** je obnoví. **Vypnout Terru** zruší pravidelné předávání a odstraní hodnocení, vlastní koncepty zůstanou. Totéž pro hodnocení platí při přepnutí na **Pouze metadata** nebo vypnutí modulu. Vyčištění seznamu či odpojení odstraní také koncepty. Zamčení karty plán čtení nepřeruší. Probíhající předání nelze vzít zpět.

### Které údaje opustí Mac

OpenAI přes Codex dostane pro toto posouzení předmět, čas, nejvýše 8 000 znaků textu, příznak zkrácení a povolení k návrhu. V textu mohou být osobní údaje a citované zprávy. Nepřidáváme adresář, hlavičky adres, názvy ani obsah příloh, přihlašovací údaje k účtu nebo další zprávy z vlákna. Používají se kredity účtu ChatGPT. Samotná Terra nemá přístup k účtu Gmail. Po potvrzení adres dostává také příznak ověřené rodinné zprávy nebo zprávy vlastníka.

Dodržuj [pravidla Google Workspace pro uživatelská data](https://developers.google.com/workspace/workspace-api-user-data-developer-policy). Před zapnutím v účtu pro [Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) vypni v [ovládání dat ChatGPT](https://help.openai.com/en/articles/7730893-data-controls-faq) „Zlepšovat model pro všechny“. Před změnou tohoto nastavení Terru vypni. Cockpit ověřuje shodu účtu a schválené role. Vypnutí tréninku potvrzuje vlastník, samotné připojení údaj neposkytuje. Nejde o záruku nulové retence u poskytovatele. V Cockpitu se hodnocení a návrh ukládají šifrovaně na Macu nejdéle sedm dní a jen po dobu přítomnosti zprávy v přehledu.

## P3 · Upozornění a odpovědi po vydání

- **Pro mě** ukáže důležitou poštu a žádosti o tvou odpověď nebo spolupráci. U rodinných adres Terra vyvolá oznámení jen tehdy, když potřebuje přímo tebe. Na Macu se pokusí zobrazit obecné upozornění bez adresy, předmětu a textu. Zobrazení závisí na nastavení oznámení a soustředění. Nejde o SMS ani o zprávu na telefon.
- **Ke schválení** ukáže nevyřízené návrhy. Převzatý text uprav a ulož. **Označit za vyřízené** skryje požadavek z pracovního přehledu. Zprávu v Gmailu nezmění.
- **Otevřené úkoly** zahrnují rozpoznané požadavky na výsledek i při vypnutém potvrzování příjmu. Terra rozeznává informace, řešení a novou ilustraci. U jiné práce je vyřízení zatím ruční. Zkontroluj také filtr **Ruční kontrola**.

### Odesílání je při instalaci vypnuté

1. V odemčeném panelu při aktivním Gmailu a povoleném náhledu rozbal **Odesílání je vypnuté**. Vyber **Připojit odesílání přes Google**. V Googlu zvol tutéž schránku Samanthy a ověř pouze čtení a odesílání. Aplikace požádá o celou dvojici oprávnění. Připojení má vlastní položku v Klíčence. Zůstane-li jen původní čtení, žádné odpovědi neodejdou.
2. U ručně spárované adresy otevři uložený koncept. Zvol **Zkontrolovat před odesláním**. Ověř celý text, předmět, příjemce a případnou viditelnou kopii. Pouze **Schválit odeslání** s dalším potvrzením podá tento návrh Gmailu. Náhled platí nejvýše pět minut v této relaci. Změna verze, vlákna nebo adresy vyžaduje novou kontrolu.
3. **Přijato Gmailem** znamená úspěch u poskytovatele. Doručení tím není prokázáno. Při nejasném výsledku zvol **Ověřit v Odeslané**. Pokud se shoda nepotvrdí, prohlédni Odeslanou ručně. Neopakuj odeslání naslepo. Ochranný záznam bez obsahu přežije i vyčištění místního seznamu a odpojení.
4. **Odpojit odesílání** zastaví rodinné odpovědi i potvrzování příjmu a odebere místní klíč pro odesílání. Samostatné čtení a hodnocení mohou pokračovat. Při nedostupné Klíčence ověř skutečný výsledek odpojení.

### Potvrzení příjmu i mimo rodinu

Při zapnuté Terře a připojeném odesílání zvol **Zapnout potvrzení příjmu**. Po potvrzení volby se pravidlo vztahuje na nové přímé zprávy při pravidelné kontrole. Platí i pro lidi mimo seznam kontaktů. Přijetí potvrzuješ i neznámému pisateli, který se tak dozví, že schránka funguje. Vypneš ho volbou **Vypnout potvrzení příjmu**.

Terra rozliší běžnou poštu, žádost o informace a úkol. U běžné pošty Samantha poděkuje a potvrdí přijetí. U žádosti doplní například „Požadované informace Vám zašlu, jakmile budu mít vše připravené.“ U úkolu přislíbí zaslání řešení. Při chybějícím náhledu může Terra posoudit samotný předmět. Velkou přílohu kvůli tomu nestahuje.

Mimo rodinu se k potvrzení příjmu použije pevný text se stručným podpisem, bez kopie, citace těla, příloh či párování adresy. Při zapnuté rodinné výjimce dostaneš kopii u ověřené trojice. Běžná rodinná odpověď obsahuje potvrzení rovnou v jednom e-mailu.

Potvrzení nezavře úkol ani upozornění. Stav potvrzení a výsledné odpovědi uvidíš v detailu zvlášť. Před zasláním výsledku ověř a případně spáruj adresu, ulož koncept a schval ho. Při nejasném výsledku potvrzení nejprve použij **Ověřit v Odeslané**. Při novější zprávě ve vlákně otevři nejnovější zprávu. Otevřené úkoly kontroluj průběžně, dokud jsou zprávy v přehledu. Platí limity seznamu a vypnutí Terry odstraní její hodnocení i frontu.

Potvrzení se přeskočí u automatů, hromadných zásilek, nejasného nebo rizikového obsahu, neověřeného původu, jiné zpáteční adresy, více příjemců, uloženého konceptu či starší zprávy ve vlákně. Ochrana může zachytit i běžnou poštu, například přeposlanou. Po delším výpadku zkontroluj schránku ručně. Za hodinu se připustí nejvýše pět pokusů o potvrzení stejnému pisateli a třicet celkem.

### Rodinná výjimka

Po potvrzení přesné trojice adres a vlastní adresy pro viditelnou kopii je připraví místní správce z rodinných kontaktů. V panelu zvol **Zkontrolovat rodinné adresy** a ověř všechny čtyři. Teprve potvrzením **Zapnout rodinné odpovědi s kopií** povolíš samočinné odpovědi od této chvíle. Všichni tři pisatelé uvidí adresu pro kopii.

Na běžnou přímou zprávu bez příloh s ověřitelným původem může Samantha odpovědět v původním vlákně. Odpověď dostane jen ověřený pisatel a vlastník v kopii. Terra nesmí měnit adresy. Pokud už jsi uložil vlastní koncept, přišla novější zpráva ve vlákně nebo se změní oprávnění, automatická odpověď se zastaví. Po delším výpadku zkontroluj zmeškané zprávy ručně. Nerozesílají se dodatečně v dávce.

**Vypnout rodinné odpovědi** ponechá ruční párování, schvalování a čtení. Také vypnutí Terry nebo odpojení schránky ukončí automatické odpovědi. Pozastavení zabrání zahájení dalších operací. Probíhající přenos už nelze odvolat.

## Moje adresy a obrázky po nasazení

1. V [Poště Samanthy](http://127.0.0.1:8770/samantha-mail) rozbal nastavení odpovědí a zvol **Zkontrolovat moje adresy**. Nabídka vychází z místního nastavení iCloudu, Seznamu a rodinné kopie. Pouze pokud ti patří všechny zobrazené adresy, zvol **Potvrdit moje adresy**. U každé zprávy se kontroluje také původ a přímé doručení. Kopie se k tvé odpovědi nepřidává.
2. U dříve posouzené prosby otevři její detail a vyber **Zařadit mezi úkoly**. Původní potvrzení zůstane zachované. Tímto krokem nic neodejde. Použij zprávu s dosud dostupným hodnocením, nejvýše sedm dní starým. Další kontrola už posouzenou zprávu sama nezpracuje.
3. Pro vlastní nebo schválenou rodinnou adresu můžeš u otevřeného úkolu doplnit krátký samostatný námět bez osobních údajů. Například „Akvarel rozkvetlého sadu za úsvitu“. Klikni na **Vytvořit obrázek** a potvrď použití kreditů. Zkontroluj motiv, text, adresáta a případnou viditelnou kopii přes **Zkontrolovat obrázek a odpověď**. Tlačítko **Schválit odeslání s obrázkem** vyžaduje ještě potvrzení. Náhled odeslání platí pět minut.
4. Výsledek drží poštovní modul jen v paměti nejvýše hodinu, do vypnutí funkce nebo restartu. Příjem odpovědi Gmailem vyřadí položku z otevřených úkolů. Při výpadku, jiné poslední zprávě ve vlákně nebo nejistém výsledku zkontroluj úkol i Odeslanou ručně. Automaticky se neopakuje ani generování, ani odeslání.

### Volitelné automatické obrázky

Automatika kreslí jen scény bez lidí. Když ze své ověřené adresy požádáš o vlastní portrét nebo společný obrázek se Sami, Terra má vyžádat tvoje rozhodnutí o podobě postav. Takovou žádost najdeš v **Pro mě** i v **Otevřených úkolech**. Samotné potvrzení znamená, že žádost dorazila. Při další kontrole se už posouzený úkol znovu nespustí.

Automatika začíná vypnutá. Při zapnutém potvrzování příjmu, Terře a odesílání vyber **Nastavit automatické obrázky**. Ověř celý seznam příjemců a kopii. Volbou **Zapnout automatické obrázky** schvaluješ pro nové přímé žádosti z těchto adres generování a odpověď s obrázkem bez další kontroly. Rodinná trojice má povinnou kopii vlastníkovi. Při neúplném vstupu, příchozí příloze, vlastním konceptu nebo neověřeném potvrzení se automatické zpracování zastaví. Samantha může automaticky zadat nejvýše tři obrázky za posledních 60 minut. Limit platí společně pro všechny povolené adresy. Počítá se i neúspěšný pokus. Čtvrtá žádost zůstane v otevřených úkolech bez automatického opakování. Ruční zadání se do limitu nepočítá.

ChatGPT dostane v oddělené relaci přes App Server pouze krátký popis scény. Generování může čerpat další kredity. Výstupem je jedna nová ilustrace jako JPEG s krátkým pozdravem. Kvalitu ani přesnou shodu motivu strojová kontrola souboru nezaručuje. Přijaté přílohy ani původní zpráva do generátoru nejdou. Změny fotek, tabulek a jiných dokumentů tento krok nepodporuje.

**Vypnout automatické obrázky** zastaví další automatická zadání a zneplatní rozpracované náhledy. Také pozastavení, změna adres a vypnutí potvrzování vyžadují nové zapnutí automatiky. **Zrušit rozpoznávání mých adres** odebere zvláštní postavení vlastníka. Samotné zamknutí panelu ponechá povolenou automatiku v provozu. Odeslané požadavky nelze vzít zpět.

## Dokumenty a návrhy odpovědí

Přepošli zprávu z ověřené vlastní adresy přímo Samanthě bez dalších adresátů. Ponech v těle e-mailu původní zprávu včetně citací a přiložený dokument. Terra přečte i části zprávy za přílohou. Konkrétní údaje a termíny nemusíš opisovat. Nad přeposlanou zprávu stačí napsat, co chceš dostat zpět. Například

> Sami, uprav přílohu podle požadavků v e-mailu níže a pošli mi ji s návrhem odpovědi.

Při příštím čtení Terra rozliší tvoje zadání a původní korespondenci. Po ověření potvrzení příjmu dostane ChatGPT zadání, přeposlaný text a obsah potřebný k práci. V oddělené relaci Terra zkontroluje výsledek. Samantha pošle shrnutí, návrh za tebe a při úpravě také novou kopii souboru **jen na tvoji ověřenou odesílací adresu**. Bez kopie. Původnímu pisateli odpovídáš ty. U běžné přeposlané zprávy můžeš požádat i jen o návrh odpovědi bez přílohy.

### Vzhled Wordu, druhý pokus a upřesnění

U jednoduchého DOCX můžeš výslovně požádat i o grafickou úpravu. Například

> Sami, uprav životopis pro práci v technické podpoře. Zvýrazni relevantní zkušenosti, zachovej všechna fakta a vylepši vzhled. Pošli mi upravený Word.

Samantha upraví písmo, barvy, členění nadpisů a mezery v nové kopii. Při samotné změně vzhledu ověří shodu textu. Pokud požádáš o přeformulování, zkontroluje i upravené znění. Před dalším použitím si otevři výsledek ve Wordu a ověř fakta i stránkování. U vlastní grafické úpravy bez dalšího pisatele nemusí být přiložen návrh odpovědi.

Když chceš při úpravě vzhledu zároveň přizpůsobit životopis konkrétní práci nebo vyzdvihnout silné stránky, Samantha může pod úvodní údaje přidat stručný profesní profil. Terra zkontroluje, zda ho dokládají původní řádky životopisu. Jméno a kontaktní údaje mohou mít různou velikost písma i v jediném odstavci s ručními zalomeními.

Když výsledek neprojde kontrolou, v e-mailu a Cockpitu uvidíš, kde se zpracování zastavilo. Může například chybět část řešení nebo se nepodaří ověřit fakta. V takovém případě Samantha neposílá neověřenou přílohu. Otevřený úkol se sám při další kontrole schránky nezopakuje.

Pošta čte i text za přílohou. Při opakování přilož dokument znovu a napiš, že chceš tentýž úkol zopakovat. Ve stejném vlákně může Samantha ověřit úplnou citaci tvého původního zadání proti jedné dřívější neúspěšné žádosti ze stejné adresy. Cizí přeposlaná zpráva ani samotná citace úkol nespustí. Nejjistější je napsat celý vlastní pokyn před citaci.

Když přepošleš běžnou žádost bez vlastního pokynu nebo se u přeposlání s předmětem Fwd nedá poznat, kde začíná původní zpráva, Terra shrne, co pisatel potřebuje. Samantha se tě jednou zeptá, co má udělat. V Poště Samanthy uvidíš **Čekám na upřesnění zadání**. Samotný dotaz je bez kopie a bez přílohy. U rizikové nebo neověřené zprávy se dotaz neposílá.

Pokud už jsi poslal jeden dokument a Samantha se zeptala na zadání, použij **Odpovědět** přímo na její dotaz ze stejné vlastní adresy. Napiš úplný pokyn k úpravě. Samantha dohledá původní soubor i v případě, že telefon přílohu do odpovědi nevloží. Nová příloha má vždy přednost. Výsledek přijde pouze tobě.

Obě zprávy musí stále být v doručené poště, ve stejném vlákně a bez další zprávy mezi nimi a dotazem. Pokud vazbu nelze ověřit, Samantha si místo příslibu výsledku vyžádá soubor. V Cockpitu uvidíš **Čekám na přílohu k zadání**. V takovém případě pošli zadání a přílohu společně. Starší úkol se sám nespustí.

### Zapnutí a vypnutí

1. V **Poště Samanthy** rozbal nastavení odpovědí. Potřebuješ zapnutou Terru, odesílání, potvrzování příjmu a rozpoznávání vlastních adres.
2. Vyber **Nastavit práci s dokumenty**. Ověř celý seznam svých adres. Funkce je nejprve vypnutá a má samostatný souhlas. Pokud už platí původní limit 900 kB, vyber **Povolit přílohy do 20 MB**. Změna platí jen pro nové žádosti.
3. Ověř vypnutý trénink v připojeném účtu a svůj souhlas s předáním dat do OpenAI. Stiskni **Zapnout automatické vyřízení** a potvrď. U dokumentů může součástí předání být i citovaná korespondence, osobní údaje, údaje z buněk a výsledek. U obsahových úprav čerpají dvě další relace kredity připojeného účtu. Předávej jen obsah, který smíš takto zpracovat.
4. **Vypnout práci s dokumenty** zastaví další zpracování. Pozastavení pošty, změna vlastních adres nebo vypnutí Terry, potvrzení či odesílání také vyžaduje nové zapnutí. Předaný obsah ani už podaný e-mail nelze vzít zpět. Zamčení karty samo pravidelnou kontrolu nevypíná.

### Jaké soubory použít

| Podklad | Výsledek při žádosti o úpravu |
|---|---|
| Jednoduchý Word DOCX | Kopie DOCX se zachovaným ručním zalomením řádků (Shift + Enter). Každý upravený odstavec nebo řádek používá formátování svého prvního textového úseku. |
| Excel XLSX | Kopie XLSX s upravenými hodnotami nebo doplněnými prázdnými buňkami ve stávající oblasti. Podporované prosté vzorce zůstanou beze změny. Výsledek přepočítá Excel při otevření. |
| Textové PDF do 20 stran | Upravený text jako DOCX bez původní sazby. Sken bez textové vrstvy takto přepsat nelze. |
| Naskenované PDF do 20 stran | Na žádost o vyčištění dostaneš obrazové PDF se zesvětleným pozadím a potlačenými stíny. |
| TXT v UTF-8 | Upravená textová kopie. |

U skenu napiš například „Vyčisti prosím stíny po přehybech a vrať mi PDF.“ Terra přečte zadání, stránky zpracuje Mac bez odeslání jejich obsahu modelu. Použij běžné PDF bez hesla, elektronického podpisu, formulářů a poznámek. Pokud skener uložil dovnitř PDF další soubor, Samantha ho při čištění neotevře ani nepřiloží. Originál zůstane beze změny. Kopie obsahuje jen obrazy viditelných stránek bez textové vrstvy. Ostré přehyby mohou zůstat viditelné, proto porovnej s originálem hlavně drobné a světlé značky.

Použij nejvýše jeden dokument do 20 MB (20 000 000 bajtů před zakódováním v poště). Text e-mailu může být i za přílohou. Náhled zprávy má limit 8 000 znaků. U obsahových úprav má dokument limit 32 000 znaků a 1 500 textových položek nebo buněk. Krátká úprava může změnit až 200 položek. Vložená korespondence jako soubor EML, obrázkové podpisy navíc, makra, chráněné soubory, externí odkazy uvnitř Office dokumentů, pokročilé vzorce a některé složitější šablony mohou zpracování zastavit.

Při nečitelném souboru či neověřeném výsledku zůstane úkol v **Otevřených úkolech**. Pokud je bezpečné odpovědět do stejného vlákna, přijde ti vysvětlení. Při změně vlákna, neúplném vstupu, rozpracovaném konceptu, odvolání oprávnění nebo nejistém odeslání zkontroluj stav v panelu. Už zahájený úkol se sám nezopakuje. Pro nové zadání pošli novou zprávu.

## Jak otevřít demo po nasazení

1. Na Macu otevři [místní Cockpit](http://127.0.0.1:8770/) a vyber **Servis → Pošta Samanthy**. Přímá adresa je [místní panel](http://127.0.0.1:8770/samantha-mail). Přístup přes telefon a síťovou proxy je zablokovaný.
2. V soukromém terminálu ve složce Samantha_Agent spusť `.venv/bin/python -m app.samantha_mail`. Vlož kód do panelu. Kód platí jednou a dvě minuty. Nekopíruj ho do chatu. Nové odemčení zneplatní starou relaci. Přístup má ten, kdo ovládá tvůj terminál nebo již odemčenou kartu.
3. Zvol **Vyzkoušet demo**. Zkontroluj nápis DEMO a šest zpráv. První Eva je v ukázce spárovaná, druhá se stejným jménem nikoli. Vyzkoušej upravené poděkování a opětovné otevření uloženého konceptu. Demo drží poznámky jen v paměti do vypnutí nebo restartu.
4. **Vypnout** ukončí režim. Před předáním počítače klikni na **Zamknout** a zavři kartu. Po 15 minutách se panel zamkne sám.

## Co musíš udělat u Googlu

1. V [Google Cloud Console](https://console.cloud.google.com/) vyber vlastní oddělený projekt pro tuto schránku. V **APIs & Services → Library** povol **Gmail API**. Nezapínej placené služby ani neměň publikační stav. Pokud konzole požaduje platbu, zastav se.
2. V [Google Auth platform](https://developers.google.com/workspace/guides/configure-oauth-consent) nastav Branding. Pro osobní účet v režimu External / Testing přidej přes **Audience → Test users → Add users** pouze adresu Samanthy. V Data Access nastav jen `https://www.googleapis.com/auth/gmail.readonly`. Toto [oprávnění](https://developers.google.com/workspace/gmail/api/auth/scopes) dovoluje čtení celé schránky. Pohled na doručené omezuje aplikace.
3. V **Clients → Create Client → Desktop app** vytvoř klienta podle [návodu Googlu](https://developers.google.com/workspace/gmail/api/quickstart/python). Stáhni JSON přímo na Mac. Ve Finderu použij ⇧⌘G a zadej `~/Library/Application Support/SamanthaMail/`. Do této připravené soukromé složky ulož soubor jako `desktop.json`. Nepřepisuj existujícího klienta. Soubor ani jeho obsah neposílej do chatu, gitu či sdílené složky.
4. Přístup k souboru omez v Terminálu příkazem `chmod 600 "$HOME/Library/Application Support/SamanthaMail/desktop.json"`.
5. Po nasazení a odemčení přejdi přes **Nastavit Gmail → Připojit Gmail**. V systémovém prohlížeči na témže Macu vyber výhradně Samanthu. Odsouhlas jen čtení. Pokud se účet nebo oprávnění liší, nepokračuj. Návrat má limit tři minuty. Aplikace ověří [skutečný profil](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users/getProfile) ještě před uložením obnovovacího tokenu a před načtením zpráv.
6. Zvol **Obnovit**. Automatická obnova běží přibližně po pěti minutách, jen při aktivním spojení a běžícím Cockpitu. Po probuzení se provede jedna obnova. Tlačítko **Načíst starší** požádá o další stránku. Zobrazený čas odpovídá poslednímu dokončenému čtení v pražském čase. Offline zůstane místní seznam.

V režimu External / Testing pro toto oprávnění [obnovovací token po sedmi dnech vyprší](https://developers.google.com/identity/protocols/oauth2#expiration). Po výzvě účet znovu připoj. Při zamčené Klíčence ji odemkni na Macu a ručně opakuj akci. Trvalý provoz vyžaduje samostatné posouzení režimu, podmínek Googlu a případné ceny.

## Soukromí a vypnutí

- Ve výchozím nastavení jsou zapnutá **pouze metadata**. Pod **Soukromí a místní data** můžeš povolit náhled na vyžádání. Při otevření se přenese náhled včetně případných vložených dat. Běžný náhled ukáže text a dostupné názvy příloh. Samostatnou přílohu stáhne až zvlášť zapnutá práce s dokumenty u ověřeného úkolu. Samostatná příloha neblokuje čtení textu svou velikostí. Při neznámé velikosti zprávy nebo příliš velkém náhledu (odpověď Gmailu nad 3 MB včetně vložených dat) použij přímo Gmail. Seznam odhaduje možnou přílohu z hlaviček.
- Otevření nemění příznak přečtení. Párování je pouze ruční. Upozornění „Nové“ je místní značka bez vnější notifikace.
- **Pozastavit** zastaví další čtení a zachová seznam. **Pokračovat** obnovy povolí. **Vyčistit místní seznam** vyprázdní index a pozastaví čtení. Po obnovení se může seznam sestavit znovu.
- **Vypnout** zastaví činnost a skryje data. Pro návrat ke spojení vyber **Nastavit Gmail → Pokračovat**. **Zamknout** zamkne pouze kartu, běžící obnovy pokračují.
- Pro úplné odpojení v režimu Gmail zvol **Odpojit Gmail**, potvrď odstranění místního seznamu a tokenu a pak **Vypnout**. Pokud je Klíčenka zamčená, odemkni ji a dokonči odpojení. Účet, zprávy na serveru a ostatní integrace zůstanou beze změny. Volitelné [odvolání u Googlu](https://myaccount.google.com/connections) může zasáhnout i další oprávnění téhož projektu.
- Soukromý index má nejvýše 100 položek za posledních 30 dnů, bez trvalých těl a příloh. Audit uchovává nejvýše 200 událostí do sedmi dnů. Úklid běží při provozu Cockpitu, po odstávce se prošlá data při prvním načtení skryjí a při další kontrole odstraní. Konfigurace zůstane mimo Git.

## Živá přejímka po souhlasu

Z jiné vlastní schránky pošli ručně do schránky Samanthy test s dnešním časem a diakritikou. Dvakrát obnov panel a ověř jedinou kopii i nezměněný stav přečtení v Gmailu. Zopakuj se zprávou během uspání Macu a po návratu z výpadku sítě. Po restartu a osmý den zkontroluj poslední úspěch nebo výzvu k souhlasu. U druhého prohlížeče ověř zamčenou kartu bez seznamu a počtu. Žádné skutečné odeslání ze Samanthy v P1 neexistuje.
