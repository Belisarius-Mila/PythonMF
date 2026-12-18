# Osobní konektor — místní podklady pro WhatsApp

## Přenos náhledů pro zobrazení, MCP 0.10.1, Sites 20

Přejímka 0.10.0 na iPhonu vrátila `done` s pěti položkami bez viditelné
fotografie. Původní obrázky byly jen v metadatech widgetu. Starý zavaděč
čekal přímo `gallery` a neotevíral obálky `mcp_tool_result` ani
`call_tool_result`. Z hlášení nelze určit, zda host widget vůbec otevřel.

Nástroj vrací JPEG bloky MCP v pořadí vybraných výsledků. Widget je čte
ze standardního oznámení i z obálky, kterou poskytuje ChatGPT. Šablona
v2 uvádí původ Site, zobrazení v chatu a kompatibilní klíče pro ChatGPT.
Původní URI lze dál načíst. Výsledný počet nepotvrzuje zobrazení.

Když karta chybí, odpověď nabídne `fallback_url` jako odkaz na soukromou
galerii. Fragment nese pouze identifikátory již provedených operací.
Stránka odešle omezený požadavek na svůj původ. Před vydáním každého
náhledu se ověří přihlášení vlastníka, aktivní spárování, typ JPEG
a původní platnost. Obsah se znovu neukládá. Odkaz nevytváří přístup
pro jiný účet a lze jej použít pouze během původní platnosti náhledů.

Při přejímce posoudit samostatně zobrazení pěti fotek v nativním chatu
a otevření stejné sady přes soukromý odkaz. Úspěch odkazu nepotvrzuje
vložené zobrazení v chatu.

## Zobrazení nalezených fotek v chatu, MCP 0.10.0

1. Na žádost o zobrazení fotek vezmi vybrané shody z `search_whatsapp_media`.
   Pro každou použij `preview_whatsapp_media` s odpovídajícím aliasem a
   platným `media_id`. Při čekání ověř stejnou operaci přes `operation_status`.
2. Jakmile jsou náhledy hotové, zavolej `show_whatsapp_gallery` s polem
   `operation_ids` v pořadí vybraných fotek. Patří sem 1 až 5 různých
   `operation_id` náhledů. Hotové náhledy použij rovnou. Platnost pro
   sestavení je 120 sekund od zadání jednotlivého náhledu. Identifikátor
   média pro původní žádost o náhled má vlastní desetiminutovou lhůtu.
3. Výsledek uvádí počet, data odeslání a pozice vynechaných nebo shodných
   náhledů, počítané od jedné. Při chybě neopakuj dotaz automaticky.
   Úspěšné sestavení samo nepotvrzuje zobrazení u uživatele.

Server ze stávající fronty čte dokončené náhledy fotografií téhož vlastníka
s aktivním spárováním. Zachovává původní vypršení, ověřuje formát JPEG
a mez 64 KiB na snímek. Shodné bajty zobrazí jen jednou. Galerie nepřistupuje
k originálům a nepovoluje jiné chaty. Zdroj MCP Apps je stálá šablona
bez fotografií. Náhledy dostává rozhraní přes `_meta.gallery`, bez veřejných
adres, dalšího čtení Macu nebo zápisu do místního úložiště prohlížeče.
Vypršení výsledku ve frontě neurčuje dobu uchování již vrácené odpovědi v chatu.

**Přejímka po samostatném vydání pluginu**
Soukromé vydání Sites 19 potvrdilo verzi 0.10.0 a online Mac. V chatu na
iPhonu ověřit nabídku nástroje, pět fotek, správné pořadí, datum odeslání, výběr klepnutím,
přejetí prstem a přiblížení. Pokud klient galerii nezobrazí, zaznamenat
odděleně výsledek nástroje a viditelný stav bez kopírování soukromých dat.

## Kontrola archivovaných příloh po změně metadat, 18. 12. 2026

Při neshodě pouze v čase změny metadat (ctime) se dostupnost obnoví až po
přečtení celého souboru a shodě SHA-256 s importem. Ověřuje se cílový
adresář, svazek, vlastník, oprávnění, jediný odkaz na běžný místní soubor,
inode, velikost a čas úpravy obsahu (mtime). Pravidlo pro opětovné připojení
externího disku se stejným UUID zůstává. Změnu souboru během čtení odmítnout.

V paměti procesu zůstane nejvýše 16 384 úspěšných kontrol. Klíčem je umístění,
otisk a aktuální identita včetně ctime. Po restartu může první průchod trvat
déle. Otevření originálu pro náhled nebo indexaci vždy čte a ověřuje obsah
znovu. Po změně identity je potřeba nový odkaz na náhled. Procházení souborů
nemění archiv ani index. Chybějící soubory nelze takto doplnit.

Při hledání napříč chaty číst potřebná živá data v jedné omezené transakci.
Dokončit ji před výpočtem otisků a před vrácením výsledků znovu ověřit
původní chaty i oprávnění. Obsah a jména souborů nepatří do diagnostiky.

## Fotografie podle obrazu, místní změna 18. 12. 2026

1. V Cockpitu otevři Servis → Osobní konektor → WhatsApp · obsah příloh.
   Zvol chat s povolenými přílohami, „Fotografie podle obrazu“ a rozsah.
   Potvrď výběr a spusť místní analýzu. Zahrne dostupné fotografie z Macu
   i z importu daného chatu. Volba všech fotek postupuje po 20. Nech stránku
   otevřenou. Zastavení se projeví po dávce. Při dalším spuštění se hotové
   nezměněné fotky přeskočí. Pro nové fotografie analýzu spusť znovu.
2. V ChatGPT uveď chat a popiš obraz, například „V povolených chatech najdi
   podle obrazu fotografie horského jezera a ukaž mi tři nejlepší náhledy.“
   V search_whatsapp_media použij media_type=photo, semantic_query s krátkým
   popisem, contact_alias nebo all_allowed. Parametr keywords přidej jen
   pro další povinný textový filtr. Náhled žádá preview_whatsapp_media.
3. Zkontroluj analysis_coverage a náhled. Výsledek vyjadřuje podobnost.
   Chybějící či nezpracované soubory nelze porovnat. Výsledek nepotvrzuje
   totožnost člověka ani dobu pořízení. Odebrání oprávnění znepřístupní
   předchozí index daného chatu. K vyhledávání textu na fotce spusť zvlášť
   „Fotografie se štítky a textem“.

Indexace i dotaz běží místně přes stávající runtime knihovny fotografií.
SigLIP 2 vyžaduje ověřené místní soubory ONNX a tokenizér z porovnání
siglip2_comparison_20261205. Nic se nestahuje. Jeden normalizovaný vektor
zabere 1 536 bajtů plus režie soukromé databáze. Kopie fotek nevznikají.
Totožný obsah v rámci téhož oprávnění stačí vyhodnotit jednou. Při méně
než 512 MiB volného místa se nová dávka nespustí.

## Skupiny bez názvu, místní změna 16. 12. 2026

Některé skupiny nemají ve WhatsAppu uložený název. Pro pokyn v chatu
použij jejich spárovaný alias. SDK ověří databázi, identifikátor skupiny,
vazbu na konkrétní chat a otisk aktivních členů. Při stejném složení
dvou bezejmenných skupin či chybějící identitě člena se zastaví.
Po přejmenování nebo změně členů je nutné skupinu znovu ověřit.

Místní alias se zobrazuje v náhledu. Adaptér musí najít jednoznačný
řádek s přesným identifikátorem skupiny. U skupiny bez názvu navíc
porovná neprázdný titul vybraného řádku s hlavičkou otevřeného chatu.
Jestliže WhatsApp tyto údaje nezpřístupní, odeslání se zastaví.
U pojmenovaných skupin nadále vyžaduje shodu s uloženým názvem.
Každá další skupina potřebuje vlastní souhlas.

## Nastavení dalších příjemců, místní změna 16. 12. 2026

V oddílu **Komu může Samantha psát** najdi příjemce a zvol **Upravit**.
Pokud chybí, použij **Spárovat další kontakt** a ověř telefonní číslo.
Výchozím režimem je ruční potvrzení. Pro samostatné textové zprávy
vyber **Nastavit pouze text** a **Uložit oprávnění příjemce**. Tím u tohoto
příjemce nahradíš dosavadní výběr včetně případných příloh. Ostatní
příjemci se nezmění. Stejně můžeš oprávnění odvolat nebo vše zakázat.

**Kontrola vlastního chatu na Macu** vyžaduje otevřené Moje poznámky (Vy).
Během kontroly nech WhatsApp v popředí. Zkouška nic neodesílá a nezapne
samostatné odesílání. K provozu musí být zároveň zapnutý hlavní vypínač
a ověřen odesílací adaptér. Stav připojení Macu sám o sobě nestačí.

## Odesílání s předchozím svolením, vývoj 0.8.0

V místním Cockpitu je připraven oddíl **WhatsApp · oprávnění k odesílání**.
Nejdřív vyber kontakt nebo pojmenovanou skupinu a ulož režim. U automatického
režimu zaškrtni každý povolený typ. Popisek vyžaduje text, společný výběr více
souborů vyžaduje navíc více příloh. Video a dokument potřebují i samostatné
povolení příslušné složky. Celkový vypínač je ve výchozím stavu vypnutý.
Při zákazu nelze příjemci odeslat nic ani z místního návrhu v konektoru.
Zákaz neovládá vlastní aplikaci WhatsApp.

Vypnutí automatiky ponechá nastavení příjemců, ale zneplatní už připravené
automatické pokyny. Zprávu předanou WhatsAppu nelze zpětně zastavit.
Odebrání skupiny zruší její oprávnění. Opětovné párování kontaktu
neobnoví starý automatický souhlas.
[Technický postup a stav ověření](personal_connector_sdk_relay.md).

## Zpráva bez fotografie, MCP 0.7.0

Požadavek s textem pro jediný ručně spárovaný alias nepotřebuje
identifikátor fotografie. Podporovaná je i samotná fotografie a fotografie
s popiskem. Viz [potvrzení a původní účtenky](personal_connector_sdk_relay.md).
V Cockpitu otevři návrh, ověř číslo, celý text a případnou fotografii.
Ruční předání po potvrzení otevře chat jen podle čísla. Znění zprávy se
do odkazu nedostane. Dokončení ručně nelze z konektoru ověřit.

## Historie a média, MCP 0.6.0

Mac f69c5071 a soukromý plugin 0.6.0 byly vydány. Následná oprava importéru
a hledání v popiscích je zatím jen v místním vývoji.
Na Macu otevři přes localhost v Cockpitu Servis →
Osobní konektor. Diagnostika, výběr souboru, zápis i spuštění analýzy jsou
dostupné jen místně. ChatGPT má nad historií pouze stávající čtecí nástroje.

### WH1 a WH2 — co lze zjistit

1. V kontrole historie nastav období včetně obou dnů. U každého chatu
   porovnej místní časovou osu včetně systémových záznamů, texty a přílohy
   použité v hledání a soubory ověřené podle metadat. Při kontrole se
   neotevírají originály. Počty znamenají záznamy, ne počet unikátních bytů.
   U importů se ukáže také počet záznamů před začátkem místní historie.
2. [Synchronizace připojených zařízení](https://faq.whatsapp.com/653480766448040/)
   nemusí zahrnovat celou historii. Postup k vynucení úplného přenosu nebyl
   ověřen. Chybějící období vždy zkontroluj na primárním telefonu.
3. Na iPhonu otevři chat, klepni na jeho název a použij
   [Exportovat chat](https://faq.whatsapp.com/1180414079177245/?cms_platform=iphone).
   Vyber média nebo pouze text a ulož do Souborů. ZIP přenes soukromě na Mac.
   Zprávy k jednorázovému zobrazení v exportu nejsou. Export sám neprokazuje
   úplnost historie ani příslušnost k vybranému chatu.
4. Vyber odpovídající povolený chat a pořadí dne a měsíce. Filtr Já u exportu
   vyžaduje přesné vlastní jméno. Zkontroluj název vstupu, chat, období, počty,
   potřebné místo a cíl. Potvrzení výběru je jednorázové a platí deset minut.
   Chybný výběr může zpřístupnit jinou konverzaci. Přístup k přílohám musí
   být povolen zvlášť. Textový export se čte v UTF-8 a v pražském pásmu.
5. [Lokální záloha Finderu](https://support.apple.com/en-us/108796) není
   vstupem importu. Není ověřeno bezpečné rozhraní pro čtení chatu z konkrétní
   autorizované zálohy. Záloha se neotevírá, neobnovuje ani nedešifruje.

### Oprava importu po první zkoušce na iPhonu, zatím bez nasazení

- Vynechaná příloha má vlastní typ a může mít popisek. Její značka se
  v textu zprávy nehledá. Plán odděluje výslovná vynechání, chybějící
  pojmenované soubory a nepřiřazené položky ZIPu.
- U ZIPu bez příznaku UTF-8 se použije alternativní název pouze při jasné
  shodě s odkazem v historii. Položka se otevírá původním ověřeným ZipInfo.
  Shodné názvy po opravě nebo dvě možná přiřazení zastaví import.
- Chybějící soubor lze doplnit postupně bez ztráty popisku. Při hledání
  v okolí přílohy se počítají i datované popisky z téhož povoleného chatu
  a období. Okolní text se nevrací a shoda sama nedokazuje obsah videa.

### Místní archiv mimo Plochu

V nové verzi má výchozí konektor databázi i nové místní přílohy ve složce
`~/Library/Application Support/SamanthaWhatsApp/Archive`. Konfigurace,
spárování a oprávnění zůstávají na svém místě. Výběr externího cíle nadále
platí jen pro nová média. Nalezený starý archiv zastaví práci s historií do
ověřeného přesunu. Konektor nebude současně vytvářet druhou databázi.

Přesun přes `personal_connector_archive_move` je jednorázový a místní.
Vyžaduje samostatný souhlas a přesnou globální větu. Ověř připojený disk,
stav synchronizace ve Foundation a plnou zálohu. Přesun používá pouze
existující databázi a složku médií jednoho povoleného chatu, bez uložené
analýzy či externího cíle. Nemění původní databázi aplikace WhatsApp.
Kontroluje SHA-256 a nezaměnitelnost zdroje, odmítá nahrazení cíle.
Při přerušení zkontroluj obě místa a vazby souborů před dalším postupem.
Automaticky nic nevracej do iCloud Drive. Před odstraněním zdrojového ZIPu
ověř všechny vazby, vyhledávání a náhledy z nového umístění. Samostatné
vydání soukromého pluginu se při této změně nevyžaduje.

### WH3 — ukládání a opakovaný import

Mac zůstává živým zdrojem pouze pro čtení. Soukromá SQLite uchovává importy
a volitelné výsledky analýzy. Vazba na identitu úložiště, relace a aktuální
oprávnění brání zpřístupnění starého importu po odvolání a novém povolení.
Odebrání oprávnění nesmaže uložená data. Pro nový přístup je třeba nový import.

- Podporován je text chatu, ZIP s textem a odkazovanými přílohami a samostatný
  soubor. Nespárované položky ZIPu se nekopírují. Horní meze jsou 8 GiB na vstup,
  1 GiB na soubor, 24 MiB textu, 150 tisíc řádků zpráv a 12 tisíc položek ZIPu.
  U samostatného souboru se nevymýšlí čas odeslání. Jeden odpovídající název
  může doplnit chybějící přílohu. Nejasné shody zůstávají samostatně.
- SHA-256 adresuje importované soubory. Úložiště lze při výběru nových médií
  nasměrovat na uživatelem určený svazek s UUID a soukromými právy. Při
  odpojení žádný přechod na interní disk. Uložené soubory se nepřesouvají.
  SQLite potvrdí transakci až po kontrole vstupu a oprávnění. Přerušení může
  zanechat soubor bez záznamu. Automatické mazání není součástí importu.
- Čas odeslání, čas vzniku samostatného souboru, vytvoření kontejneru a
  datum pořízení z EXIF jsou samostatné. Z originálu se neodesílá celé EXIF.
  Záznamy Macu bez analýzy se plošně nečtou kvůli výpočtu otisků.
- Dvojice shodných textů se spojuje podle chatu, autora, sekundy a celého
  textu. Současné opakované zprávy si zachovají násobnost. Místní oprava
  po přesných shodách dovolí časový rozdíl do tří sekund jen pro vzájemně
  jednoznačnou dvojici. U médií vyžaduje pro takový posun také shodný
  SHA-256. Samotná velikost souboru nestačí. Při odlišných označeních
  autorů nebo chybějících otiscích se stejná příloha může objevit vícekrát.

### WH4 a WH5 — hledání a obsah

- search_whatsapp a search_whatsapp_media přijímají navíc operator AND či OR
  (výchozí OR), from_time a to_time včetně minut pro každý den. Pro média
  přibyly min_bytes a max_bytes. Časové filtry se vztahují na odeslání.
  AND u přílohy dovolí zbývající výrazy v jedné zprávě v okolí stejného chatu.
  preview_whatsapp_media má stejné vstupy, znovu ověří oprávnění a soubor.
  Výsledky uvádějí zdroj a dostupnost. Nula shod nevylučuje existenci jinde.
- SQLite má index pro časový výběr. Další kopie textu ve FTS5 je odložena.
  Průchod vybraným obdobím zachovává dosavadní hledání částí českých slov,
  sklony a diakritiku. Před změnou měřit odezvu větších reálných importů.
- Volba obsahu spustí nejvýše 1, 5 nebo 20 souborů. Apple Vision určí štítky
  a přečte text, krátké popisy vznikají ze štítků. Videa používají FFmpeg
  s nejvýše 16 vzorky a šesti záběry vybranými podle změn obrazu. Vypálené
  titulky mohou být zachyceny OCR. Krátké scény, titulky a osoby mohou uniknout.
  Identita člověka ani rok pořízení se podobností nepotvrzují.
- semantic_query v search_whatsapp_media řadí jen dostupné, dříve analyzované
  položky s vektorem z místního E5 nebo SigLIP 2. Při použití obou modelů
  se střídají výsledky podle pořadí. analysis_coverage udává rozsah. Celý text
  OCR, vektor a přepis zůstávají na Macu. Zvenčí nelze spustit indexaci.
  Volitelný přepis prvních pěti minut vyžaduje místní whisper-cli a
  ggml-base.bin v uživatelské složce Library/Application Support/SamanthaWhatsApp.
  Skutečný převod řeči zatím nebyl ověřen. Žádné automatické stahování modelů.

## Přílohy v MCP 0.5.0

Vydáno v rámci Macu 211a5ffb a soukromého Site v7 z 437f123.
Přístup k přílohám má vlastní volbu u každého chatu
povoleného pro texty. Změnu provádí jen místní ovládání v Cockpitu.
Vypnutí příloh ponechá textové hledání. Odebrání přístupu k chatu
zruší i přístup k přílohám. Konektor nic ve WhatsAppu nestahuje ani nemění.

- search_whatsapp_media přijímá request_id a jeden přesný contact_alias
  nebo all_allowed=true. Použije jen chaty s povolenými přílohami.
  chats_without_media_permission počítá vynechané chaty z daného výběru.
- media_type vybírá video (výchozí), photo (obrázky včetně nálepek),
  audio, document nebo all. Lze použít author, from_date a to_date
  v pražském čase včetně krajních dnů, min_seconds, max_seconds, local_only,
  offset a limit 1 až 20. Datum vždy označuje odeslání zprávy.
- Bez keywords se použijí jen filtry. Jinak stačí jeden z 1 až 8 výrazů.
  direct_matches označuje název nebo popisek. nearby_match značí pouze
  nejbližší výskyt v textu stejné konverzace ve zvoleném období. Okno
  context_minutes je 0 až 30 minut na každou stranu, výchozí je 15.
  Nula vypne hledání v okolí. Záporné relative_seconds značí starší zprávu.
  Text okolní zprávy se nevrací. Chybějící název se neodvozuje z cesty.
- preview_whatsapp_media vyžaduje nové request_id, přesný contact_alias
  odpovídající chat_alias výsledku a jeho media_id. Ten je použitelný
  nejvýše deset minut a váže se na konkrétní oprávnění, zprávu a soubor.
  Změna vyžaduje nový výběr. Pouze místní JPEG, PNG a WebP do 32 MiB
  nebo MP4 a QuickTime do 512 MiB mohou nabídnout náhled. Kontrola
  dostupnosti souboru ještě nezaručuje dekódování konkrétního formátu.
- FFmpeg čte otevřený soubor přes deskriptor. Z videa vezme až čtyři
  snímky s časy frame_seconds. Výstup je jediný JPEG do 64 KiB v MCP
  image. Mac nevytváří soubory náhledů a v účtence neuchovává výsledek.
  Platnost úlohy v soukromé frontě je 120 sekund od zadání, při čekání
  volej operation_status s původním operation_id. Expirovaný obsah se
  čistí při další komunikaci. Již předané údaje mohou zůstat v ChatGPT.

Automatické rozpoznání lidí ani přenos originálního videa nejsou součástí
této verze. Celý soubor nelze vložit do stávající malé odpovědi fronty.

## Skupiny a společný dotaz v MCP 0.4.0

Pro jednotlivý chat použij přesný contact_alias. Pouze při výslovném hledání
napříč povolenými chaty pošli all_allowed=true a contact_alias vynech.
Právě jeden z těchto rozsahů je povinný. Nepovinný author porovnává přesný
alias nebo jméno bez ohledu na velikost písmen. Já vybírá vlastní zprávy.
Platí dosavadní keywords, request_id, from_date, to_date a společný limit.
Každý úryvek obsahuje chat_alias, chat_type, sender, from_me a sent_at.
chats_checked je počet skutečně ověřených chatů. unknown_senders počítá
texty bez použitelného jména před filtrem autora. Shoda jmen sama o sobě
nemusí rozlišit různé osoby.

V místním ovládání načti skupiny až na žádost. Člověk vybere skupinu podle
názvu a členů a zadá místní alias. Otisk výběru váže úložiště, relaci, adresu,
název a aktivní členy. Opakované čtení po povolení ověřuje UUID úložiště,
klíč relace, přesnou skupinovou adresu, vazbu na aktivní ZWAGROUPINFO a
viditelnost relace. Změna názvu ani složení členů nezmění totožnost skupiny.
Přístup tedy zahrnuje i nové zprávy dalších členů této skupiny. Před předáním
výsledku zkontroluj znovu všechna využitá povolení a jejich náhodné hodnoty.
Při neověřené relaci nevracej ani částečný výsledek. Žádné automatické
rozšíření na jiné skupiny nebo přímé chaty členů.

Autor příchozí zprávy se přiřazuje přes ZGROUPMEMBER pouze mezi členy dané
relace včetně historických. ContactsV2.sqlite se otevírá jen pro čtení.
Jednoznačné číslo dovolí použít již povolený alias. Při chybě adresáře
zbývá ověřitelné místní jméno nebo Neznámý člen. Technická ID a čísla
se do polí výsledku pro autora nepřenášejí. Skupiny nejsou ve wa_contacts,
nesmějí se stát cílem návrhů ani odesílání. Odvolání je samostatné pro
každou skupinu. Vypnutí konektoru zruší všechna oprávnění.

## Čtení historie na pozadí · místní kandidát 0.3.0

Pro skutečné vyhledávání používá Mac personal_connector_search.py. Swift
pilot níže zůstává historickou samostatnou zkouškou. Nevyžaduje se otevřený
chat, ovládání klávesnice ani kopie historie. Soukromý Site má místní commit
a07d801, navazuje na vydaný feaaf3f. Před publikací zůstává online hledání
v režimu demo. Nejprve vydat Mac a obnovit worker, poté stejný soukromý Site.

V Osobním konektoru přímo na Macu se vybírá jednorázové povolení hledání
pro konkrétní spárovaný kontakt. Místní control vyžaduje kontrolu původu,
potvrzení a contact_id. Při povolení se ověří unikátní alias, přesné číslo,
identita úložiště a jediné viditelné přímé vlákno. Vyřazení kontaktu nebo
vypnutí konektoru oprávnění ruší. Přístup lze také odebrat samostatně.
Worker kontroluje oprávnění před čtením i před vrácením výsledku.

search_whatsapp přijímá contact_alias, keywords (1 až 8 výrazů, logické NEBO)
a stabilní request_id. Staré demo funguje také bez něj. Volitelné from_date a to_date včetně
hranic v Europe/Prague, limit 1 až 20. Krátké výrazy do tří znaků vyžadují
hranice slova, delší hledají doslovnou část slova bez ohledu na diakritiku
a velikost písmen. SQLite mode=ro a query_only, včetně potvrzených změn WAL.
Bez přístupu k přílohám, bez změny stavu přečtení. Soukromé schéma aplikace
se může změnit. Při neověřené identitě nebo nečitelnosti vrátit chybu.

Výstup local_text_only zahrnuje počet prohledaných místních textů, počet
shod a až 20 nejnovějších shod chronologicky s datem, autorem a úryvkem.
Nula shod neprokazuje absenci ve starší nesynchronizované historii.
Citovaný obsah je nedůvěryhodný. Při aktivním oprávnění worker kontroluje
frontu po čtyřech sekundách. Při čekání použít jen původní operation_status.
Mac v účtence neukládá úryvky. Soukromá fronta odstraňuje parametry při
přijetí výsledku, po 120 s od zadání ho nevydá a při následujícím heartbeat
odstraní jeho obsah. Obsah po expiraci odstraní i nejbližší ping, dotaz na stav nebo nová operace uživatele. Bez dalšího provozu může fyzický úklid počkat. Kopie
v konverzaci ChatGPT má vlastní životní cyklus. Zvláštní demo-whatsapp
zůstává výhradně umělé. Žádné automatické přepínání při chybě.

Aktuální rozšíření2.12.21:34 CET: `personal_connector_sdk_relay.md`. Nové
nástroje/relay a lidsky potvrzovaný sender jsou vyvinuté místně, bez
publikace/párování/fyzické přejímky. Nepřejatý sender je off. Níže je
zachovaný kontrakt předchozí fáze ručních podkladů; tvrzení „bez senderu“
se vztahují pouze k této historické fázi. Původní ruční podklady stále platí.

## Předchozí fáze ručních podkladů

Stav 2026-12-02, pracovní proud `project-samantha-infrastructure`.
Vývojová větev `data/samantha-personal-connector-p1-20261202`, základ110aa25c.
Nasazená první etapa2dd2db72; tento nový vývoj vyžaduje samostatné p+n.

## Aktivace Dokumentů

Míla výslovně potvrdil celé Dokumenty. Nasazený konektor je přes své místní
control API nakonfigurovaný na Dokumenty a enabled=true. Stávající adaptér
čte pouze první úroveň, JPEG/PNG/HEIC; souhlas nebyl rozšířen na rekurzi,
obsah ostatních souborů nebo odesílání. Při aktivaci se fotografie nečetly.
Provozní důkaz mimo Git: private/personal_connector_20261202/activation-documents.json.

## Zvolený transport této etapy

Ověřená dokumentace Meta nabízí rozhraní WhatsApp Business Platform. Nedokládá
transport pro stávající osobní účet. Veřejný MCP plugin pro WhatsApp v této
relaci dostupný není; existující macOS aplikace26.46.74 byla přes UI otevřená
s přihlášeným účtem. Nebyly čtené databáze nebo extrahované přihlašovací tokeny.

Specifikace ZIP v0.2 výslovně připouští místní přípravu s ručním odesláním,
pokud nelze bezpečně automatizovat. Tato etapa používá právě tuto variantu:
žádný GUI sender ani síťový API sender. Click-to-chat je dokumentovaná funkce
WhatsAppu; odkaz obsahuje jen ručně ověřené číslo. Celý text se do URL nevkládá.
Uživatel otevře chat, zkopíruje text a ručně vloží stažené ověřené přílohy.
Správný chat, text i přílohy znovu zkontroluje před skutečným Odeslat.

Primární podklady ověřené 2026-12-02:
- [Meta WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview)
- [WhatsApp click to chat](https://faq.whatsapp.com/5913398998672934/)
- [WhatsApp podmínky pro EEA](https://www.whatsapp.com/legal/terms-of-service-eea)

Není tím doloženo oprávnění k neoficiální automatizaci osobního účtu.
Pro případný automatický transport je nutné samostatně doložit podporu,
bezpečnou identitu příjemce, ověřené přiložení a důkaz výsledku; při
nejistotě žádný další pokus. Etapy relay/iPhone/služba zůstávají otevřené.

## Kontakty a návrhy

`PersonalWhatsApp` používá stejnou soukromou SQLite jako konektor, transakce
BEGIN IMMEDIATE, soukromý adresář0700 a DB0600. Žádné skutečné kontakty,
texty nebo fotografie nepatří do Gitu ani diagnostických logů.

- Kontakt ručně páruje člověk v localhost Cockpitu: označení, jméno a číslo
  v mezinárodním formátu E.164. Číslo ověří v aplikaci WhatsApp. Žádný
  kontakt Jana se nepředvybírá. Dvě osoby stejného označení znamenají
  AMBIGUOUS_CONTACT, model nemá fuzzy fallback. Po vypnutí a novém spárování
  dostane kontakt novou revizi; původní návrhy ani granty se neobnoví.
- prepare přijímá jen contact_id, text do4096 znaků, nejvýše10 unikátních
  file_id a stabilní request_id. Přílohy dohromady nejvýše50 MiB, jednotlivec
  podle původního limitu25 MiB. Nejvýše30 nových návrhů/hodinu.
- Návrh připne přesného příjemce/revizi, celý text, všechny přílohy s názvy,
  velikostmi/SHA-256, generaci oprávnění a digest. Platnost nejvýše5 minut,
  případně kratší podle nejstaršího odkazu na fotografii. Změna souboru,
  kořene, generace, kontaktu nebo expirace další použití odmítne.
- Místní náhled zobrazí celé číslo, text a počet/názvy všech příloh.
  Potvrzení s přesným digestem vytvoří pouze podklady pro ruční vložení.
  Tentýž request_id vrátí původní výsledek; změněný obsah odmítne CONFLICT.
  Druhé potvrzení pod jiným ID je ALREADY_HANDED_OFF, nevznikne další grant.
- Grant je jen pro místní browser, nikdy pro model. Je v POST těle pro
  attachment, nikoli v URL. Příloha se před vydáním znovu načte přes FD
  bez symlinku, ověří se identita, hash a expirace; vracené bajty pocházejí
  z téhož čtení. Zdrojové fotografie se nemění. Staženou kopii vkládá uživatel.
- Stav manual_handoff není sent. sent=null, sent_by_connector=false a
  delivery_state=not_observed: výsledek ručního odeslání není monitorovaný.
  Žádná akce neumí odeslat, označit doručení nebo automaticky opakovat POST.
- Ruční zrušení, vyřazení kontaktu a vypnutí konektoru zneplatní podklady.
  Metadata operace lze číst podle původního ID bez nového běhu. Po7 dnech
  se při další změnové akci vyprázdní staré texty/přílohová metadata návrhů;
  idempotentní tombstones zůstávají. Pravidelný cleanup není instalovaný.

## Veřejné schopnosti a místní brána

SDK původní Samanthy má navíc `personal_connector_whatsapp_contact`,
`personal_connector_whatsapp_prepare`, `personal_connector_whatsapp_operation`.
Nemá párování, potvrzení, grant, export bajtů ani sender. Registry i capability
audit používají shodná jména wrapperů. Celkový stav odděluje dostupnost návrhů
od automatického odesílání a připojení cloudu.

POST cesty /api/personal-connector/whatsapp/{contact,contact-disable,prepare,
confirm,cancel,attachment} jsou explicitně v COCKPIT_POST_ACTIONS. Vyžadují
loopback klienta, localhost Host/Origin a nepřítomnost proxy/forwarded hlaviček.
Čtecí state/drafts/operations jsou také jen místní. Plné číslo a text vrací
jen místní preview. Ochrana odmítá i přeposlaný požadavek s loopback Hostem.
Samostatná cloudová autentizace se tím nenahrazuje a nebyla aktivovaná.

## Ověření a přejímka

77 cílených testů PASS před doménovou bránou: původní čtení, API, registry a
WhatsApp, včetně dvojího jména, přesné idempotence, chybného digestu/grantu,
změn souboru/kontaktu, revokace, expirace, restartu, rušení, limitů, zbylých
metadat po retenci a nejistého výsledku ručního odeslání. HTTP ověřil i
bajtovou shodu vydané syntetické přílohy a odmítnutí proxy/Origin/extra polí.
Konečný programový výsledek doménové brány je v podepsané místní účtence.

Safari přes CUA: dočasná složka se syntetickým JPEG a fiktivní kontakt;
konfigurace → zapnutí → výpis/zaškrtnutí → ruční párování → celý náhled →
potvrzení → zobrazený chat link, kopírování a přílohové podklady. Odkaz na
WhatsApp se neotevřel, žádné zprávy se neposlaly. Testovací panel byl zavřený,
původní uživatelský panel zachovaný. Reálný kontakt a první skutečné odeslání
jsou samostatná budoucí přejímka; nezačínají se automaticky po p+n.
