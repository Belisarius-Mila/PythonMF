# Osobní konektor v0.2 — SDK, soukromý relay a potvrzované odeslání

## Fyzické ověření vložení ze schránky, 17. 12. 2026 ve 23:28 CET

Sestavení c062ce612848 pro WhatsApp 26.49.74 splnilo poslední povolený
samostatný test. Zdroj načten v odděleném SDK simulací stahování testovací
karty. Skutečná aplikace a ověřený vlastní chat, jeden automatický průchod
od vložení až po stisk. Potvrzena shoda výsledného obrazu a popisku.
Původní unknown bezprostředně po stisku přešlo po dočtení důkazu z historie
do sent za celkem 24,1 sekundy, bez opakování. Přenos z iPhonu, cizí chat,
doručení a přečtení tím nebyly ověřeny. Žádné další zkušební odeslání.

Při nasazení zachovat přesné bajty tohoto programu. Pod zámky služby
a odesílání uchovat původní soukromou dvojici pro návrat, změnit jen
whatsapp-sender-photo a photo-acceptance.json. Rozsah single_photo
ponechává kontrolu příjemce a zdroje v SDK. Po načtení nového kódu
samostatným workerem ověřit jeho stav a obě cesty bez zprávy.
Skutečný výsledek publikace eviduje samostatná provozní účtenka.

## Druhá zkouška schránky a oprava výřezu, 17. 12. 2026 ve 23:19 CET

V odděleném SDK s vlastním ověřeným účtem, syntetickým PNG a simulovaným
stažením proběhlo jedno vložení ve WhatsAppu 26.49.74. Účtenka ed51f49a3a1d
obsahuje unknown, clipboard_preview a zákaz opakování. V historii po pokusu
nebyl žádný nový odchozí záznam. Žádný stisk ani potvrzení odeslání.
Při pozdější změně editoru skončila diagnostika živého okna. Náhled nebyl
upraven, odeslán ani zrušen. Původní doklad zůstává uzavřen.

Při čtení otevřeného náhledu prošla kontrola příjemce, jediného média, okna
a ovládacích prvků. V okně 1424 × 807 bodů byla fotka 480 × 300 na pozici
472 a 253,5 bodu. ScreenCaptureKit při měřítku 2 vytvořil v porovnávaném
vzorku dva průhledné sloupce. Tato podmínka sama stačí k odmítnutí náhledu.
Z původní obecné fáze nelze zjistit, zda se projevila i jiná překážka.

Místní oprava c062ce612848 žádá výřez zaokrouhlený ven na celé body v rámci
ověřeného okna, v sRGB. V paměti ořízne okraje na původní souřadnice v pixelech.
Pro tuto geometrii snímá 960 × 602 pixelů a přesně jeden řádek nahoře i dole
odřízne. Bez hledání v okolí, ukládání snímků či změny mezí shody.
Na vlastním neaktivujícím testovacím panelu mimo WhatsApp klesl počet vzorků
s neúplným krytím z 600 na nulu a průměrná absolutní odchylka z 7,75 na 0,81.
Regrese zahrnuje i změněný okraj, nesprávnou velikost, přesah a neplatné měřítko.
Opravený adaptér se v živém chatu nepoužil. Běžící verze a oprávnění beze změny.

## Kontrola jedné vložené fotografie, 17. 12. 2026 ve 23:07 CET

Lokální kandidát ed51f49a3a1d, bez aktivace. Nová větev vyžaduje macOS 14+,
aktivní relaci, Accessibility a již povolené snímání okna. Před vložením
ověří původní SHA-256, prázdný editor, přímý kontakt a absenci staršího náhledu.
V českém náhledu vyžaduje jednu fotku, údaj o jednom médiu a jediného adresáta.
U vlastního ověřeného chatu musí být označen jako Vy, u jiného kontaktu musí
být vidět odpovídající číslo. Samotné jméno nestačí. Dokumenty stále vyžadují
přesné názvy a shodu bajtů.

ScreenCaptureKit dostane jediný filtr okna WhatsAppu určeného podle PID, aplikace
a polohy. Z oblasti fotky v paměti porovná barvy, jednotlivé části a celkovou
odchylku vůči originálu. Bez ukládání snímků, OCR či prohledávání okolního chatu.
Kontrola proběhne před vložením popisku i před jediným stiskem Odeslat. Po každé
kontrole se musí shodovat okno, adresát, prvek fotky, editor, popisek a tlačítko.

Po úspěšném stisku adaptér vrací unknown s místní značkou času, request_id a SHA-256.
SDK vyžaduje přesnou vazbu na požadavek a samostatný adaptér fotografií. Veřejná
odpověď značku neobsahuje. Pouhý náhled, změněná značka ani stisk samy nepotvrzují
odeslání. Při chybném nebo chybějícím důkazu SDK operaci neopakuje.

Pro potvrzení je nutný platný souhlas se čtením historie a médií, nezměněný
zdroj, jeden nový záznam typu 1 v témže chatu, vznik do osmi sekund od stisku,
přesný popisek a potvrzení odeslání. Pozdější potvrzení lze ověřit čtením
v původním okně 120 sekund. Doručení ani přečtení se neodvozují.

Vedle shody bajtů SDK pro tuto větev přijímá omezený profil z WhatsAppu 26.49.74.
Z ověřeného neprůhledného PNG nebo JPEG bez otočení vytváří místní referenční
progresivní JPEG kvality 75 se vzorkováním 4:2:0. Vyžaduje stejné rozměry,
kvantizační tabulky, kontrolu odchylek po kanálech, blocích i pixelech.
Je to doplňkový důkaz po převodu, nelze z něj vyvodit totožnost původních bajtů.
Při změně rozměrů, neznámém převodu či nedostatečném obsahu nelze převod potvrdit.
Jediný podklad z reálného převodu je starší testovací karta 480 × 300.
Nové sestavení ve WhatsAppu nic neodeslalo, původní účtenka se nemění.

## První zkouška vložení ze schránky Macu, 17. 12. 2026

Místní sestavení a5e4bd13fb5b volí schránku podle obsahu návrhu SDK jen
pro jednu fotografii v přímém chatu. Kontroluje aktivní proces, chat, prázdný
editor, otisk souboru a platná oprávnění. Připraví jedinou položku fileURL
omezenou na tento Mac. Schránku obnoví, jen když se mezitím nezměnila.
Vloží do ověřeného procesu právě jednou. Od této chvíle je výsledek při chybě
unknown bez opakování i bez přechodu na výběr souboru. Diagnostika rozlišuje
clipboard_preview, clipboard_caption a clipboard_send. Neobsahuje cestu,
číslo ani obsah schránky. Obsluha textu nadále používá prostý text.

Zkouška v odděleném profilu s vlastním účtem, syntetickým PNG a simulovaným
stažením skončila u clipboard_preview. Ovládací prvky odpovídaly fotografii,
chyběl ale statický text se jménem souboru potřebný pro kontrolu dokumentu.
Adaptér nevložil popisek ani nestiskl Odeslat. V historii nic nepřibylo.

Samostatné dokončení v rámci souhlasu s jedinou fotografií bylo omezené
na toto konkrétní okno a náhled. Potvrzen vlastní účet a jediná fotografie.
Při místním porovnání vykreslené syntetické karty s originálem byly ověřeny
i jednotlivé oblasti s obrazcem a nápisy. Poté byl vložen přesný popisek,
znovu ověřen stejný náhled a provedeno jediné stisknutí. Žádné druhé vložení.
Historie obsahovala jeden nový odchozí záznam typu 1 se správným popiskem
a potvrzeným odesláním. Původní PNG měl 8 786 bajtů, výsledný JPEG 8 343
bajtů, obě verze 480 × 300. Doručení a přečtení se neodvozují.

Tento důkaz se ukládá odděleně. Není přejímkou automatického odesílání.
Worker nesmí po unknown dokončovat rozpracovaný náhled. Automatická kontrola
historie stále vyžaduje shodu SHA-256. Před nasazením řešit zvlášť důkaz
identity fotografie v náhledu a vazbu na překódovanou kopii. Nespouštět
další fyzický test bez nového souhlasu.

## Ukončená fyzická zkouška č. 5 ze 17. 12. 2026

Jediný pokus se sestavením af553f52762b se zastavil u ATTACHMENT_PATH_DIALOG.
Čas zobrazení listu předcházel konci procesu asi o 0,1 s. Bez dalšího důkazu
nelze odlišit změnu zaměření, identity prvků nebo chybu čtení AX.
Automatické zavření při této chybě neproběhlo. Samostatně ověřen bezpečný
úklid po kontrole původu listů. CloseButton pouze vyprázdnil pole. Při
potvrzeném zaměření vlastního PathTextField fungoval Escape a po zániku
GoToWindow pak CancelButton původního open-panel. Změna je místní.

Další návrh vynechává výběr souboru. V oddělené NSPasteboard s currentHostOnly
byl uložen jediný fileURL, bez položky prostého textu. Zpětné čtení potvrdilo
shodu URL, cesty v UTF-8 a SHA-256 celého PNG s diakritikou v názvu. Systémová
schránka se nezměnila. Do WhatsAppu se nevkládalo. Provozní varianta by musela
ověřit dostupnost náhledu i možnost zachovat původní bajty a zabránit vložení
cesty jako zprávy. Už před vložením uplatnit hranici možného odeslání.
Nejistý výsledek neumožňuje další pokus ani přechod na jiný způsob odeslání.

## Výběr cesty v macOS od 17. 12. 2026, místní změna

V aplikaci WhatsApp 26.49.74 má list open-panel vlastní vyhledávací pole.
Po ⌘⇧G se teprve otevře vnořený GoToWindow s PathTextField. Při pomalém
otevření nesmí adaptér vložit cestu do hledání ani přijmout starou hodnotu
z historie macOS. Ověří původní okno, jediný list, zaměření a totožnost
pole ve dvou po sobě jdoucích čteních. Po jednom vložení porovnává přesné
bajty UTF-8 opakovaně i těsně před Enterem. Čekání opakuje pouze čtení.

Před otevřením souboru musí zmizet původní GoToWindow a dvakrát se potvrdit
stejné aktivní tlačítko OKButton ve stejném listu. Následuje opětovná kontrola
souboru a oprávnění. Při chybě před touto akcí lze zavřít pouze zachycený
vlastní dialog a zrušit vlastní výběr. Při změně okna, ztrátě popředí, cizím
dialogu nebo možném odeslání se adaptér o zavření nepokouší. Předem otevřený
dialog zůstává na místě.

U neúspěšné operace zpřístupňuje SDK jen pevné kódy ATTACHMENT_BUSY,
ATTACHMENT_PANEL, ATTACHMENT_PATH_DIALOG, ATTACHMENT_PATH_VALUE,
ATTACHMENT_PATH_CONFIRM, ATTACHMENT_SELECTION a ATTACHMENT_REVALIDATE
s českým vysvětlením. Cesty, názvy, obsah schránky ani výstup AX se neposílají.
Stav unknown se tím nemění. retry_allowed zůstává false. Stávající relay
přenáší result beze změny. Nový otisk adaptéru vyžaduje samostatnou fyzickou
zkoušku před aktivací. Dosavadní doklad nelze převzít.

## Volba adaptéru pro jednu fotografii od 17. 12. 2026

SDK vybírá režim z autorizovaného návrhu. V soukromé složce native
zůstává whatsapp-sender a acceptance.json pro samotný text. Jedna
fotografie v přímém chatu s popiskem i bez něj může používat samostatnou
dvojici whatsapp-sender-photo a photo-acceptance.json. Obě binárky musí
být přímo v native, protože odtud Swift odvozuje cestu k soukromé databázi.
MCP nepředává cestu k programu ani oprávnění.

Při aktivaci nejprve ověřit původní fyzický test, odeslání, náhled,
popisek, otisk souboru, verzi aplikace a přesné bajty spouštěného programu.
Zachovat původní textový adaptér i jeho doklad. Pod zámky workeru a
odesílání uložit samostatnou binárku a nakonec její soukromý doklad
se scope single_photo, binary_sha256, whatsapp_version a fyzicky
ověřenými příznaky attachment_preview_verified a autonomous_verified.
Neaktivovat jiné druhy příloh ani skupiny. Oprávnění příjemce a zdroje
se kontrolují samostatně. Při chybném dokladu nebo chybějící polovině
dvojice se požadavek zastaví. Bez obou souborů zůstává původní chování.

Ověřit novou verzi v samostatném procesu konektoru. Dotaz whatsapp_status
má na aktivním Macu potvrdit text_adapter_ready i photo_adapter_ready.
Tato kontrola nedokládá identitu konkrétního příjemce ani doručení.
Původní operace zůstávají uzavřené. Neposílat znovu ani po změně stavu.

## Kontrola vlastního kontaktu na WhatsAppu 26.49.74

Při otevření jediného minimalizovaného okna může NSWorkspace hlásit správný
proces, ale čtení systémového AXFocusedApplication vrátí noValue. Objekt
vrácený spolu s chybou se nepoužívá. Pouze obnovení konkrétního jediného
minimalizovaného okna může proběhnout i v tomto stavu. Je třeba ověřit aplikaci,
její aktivitu v systému i AX, PID okna, chybějící dialog a odemčenou relaci.
Před další interakcí musí systém i Accessibility shodně potvrdit zaměření.

Při výběru vlastního čísla mají vnořené tlačítko a jeho nadřazený řádek
stejné PickerView_ContactCell. Zkouška prokázala, že AXPress na tlačítku
může skončit úspěchem a výběr přesto zůstane otevřený. Dvě shodná čtení
musí najít stejný jediný výsledek ve správné sekci se shodou vlastní identity,
čísla ve vyhledávacím poli a viditelných aktivních prvků. Stisknout pouze
řádek, jednou. Poté kontrolovat zavření výběru, stabilní vlastní chat,
prázdný editor a kartu kontaktu. Nesmí následovat druhý stisk ani výběr
podle názvu samotného.

Lokální kontrola a soukromá účtenka před zahájením odesílání rozlišují
selection_focus, selection_rejected, selection_no_effect a selection_return.
Do výstupu MCP se nedoplňují kontakty, obsah UI ani důvod ze surového výstupu
programu. Přechod do unknown a zákaz opakování zůstaly beze změny.
Kontrola --check-self se spouští bez příloh a zpráv. Při úspěchu vyžadovat
self_verified=true a sends_performed=0. Nezapisovat tím přejímku odesílání.

## Přejímka fotografie a přechod mezi chaty na Macu

Na WhatsAppu 26.49.74 krátce po otevření cíle existovalo záhlaví, ale při
následujícím dotazu chyběl editor. Až později byla obě pole současně viditelná.
Lokální readyChat čeká na dvě po sobě jdoucí shodná čtení záhlaví a prázdného
editoru. Ztráta popředí či rozpracovaná zpráva přeruší operaci. Samotné
čekání nesmí opakovat navigaci ani akci. Příjemce se nadále ověřuje samostatně.
Při AXError.noValue se prázdný obsah uzná jen s nulovým počtem znaků.
Před výběrem souboru se ověřuje i stejný editor. Nativní validace kontroluje
také aktuální oprávnění a generaci zdroje chatgpt u fotografie.

Při přejímce používat samostatný profil s jediným ověřeným vlastním kontaktem,
jedním syntetickým obrázkem a přesným popiskem. Jednorázová značka na Macu
musí předcházet volání. Zkouška z 16. 12. 2026 skončila před odesláním.
Nesmí se automaticky opakovat. Zkouška přechodu bez přílohy ani shoda
importu neudělují právo vytvořit doklad o úspěšném odeslání. Přejímka
vyžaduje skutečný náhled, správný popisek a ověřené odeslání téže přílohy.
Doklad je vázaný na konkrétní binárku a verzi WhatsAppu. Nové sestavení
nesmí přepsat funkční textový adaptér bez vlastního ověření.

Druhá zkouška s lokálním sestavením c4d0c2999f99 skončila ve výběru
vlastního kontaktu před výběrem souboru. Záznam o odeslání nevznikl.
Oddělená sonda bez odesílacího kódu zachytila při neúspěchu nulový PID
aktivní aplikace v Accessibility při současném WhatsAppu v popředí.
Při úspěšném ověření samotné identity se shodovaly oba signály.
Nepřebírat souhlas ze zkoušky, nevynucovat zaměření a nic znovu neposílat.

## Náhled dokumentu a doklad o odeslání na WhatsAppu 26.49.74

V náhledu dokumentu záhlaví konverzace zmizí. Před otevřením je třeba
ověřit účet, příjemce a okno. Lokální adaptér váže náhled na stejné
jediné okno v popředí, jediného příjemce, úplnou sadu názvů, editor
popisku a konkrétní tlačítko Odeslat. Vlastní účet se musí předem ověřit
přes profil, výběr a kartu kontaktu. Až poté lze přijmout údaj Vy.
U jiného přímého chatu vyžaduje tato větev úplné odpovídající číslo.
Samotné jméno ani název skupiny při skrytém záhlaví nestačí. Po zápisu
popisku obnovit kontrolu obsahu, identity ovládacích prvků a oprávnění.

Při třetí fyzické zkoušce zůstalo otevřené původní potvrzení. Po výslovném
pokynu vlastníka a ověření nulového počtu nových zpráv, totožné kopie
souboru i cíle byl tento náhled dokončen jediným samostatným stiskem.
Výsledek zůstal oddělený od původní účtenky unknown. Takové dokončení
není automatické opakování ani postup pro worker. Worker smí po nejasném
výsledku jen znovu číst důkazy. Žádná nová přejímka adaptéru nevznikla.

V dokumentu typu 8 v historii byl celý název v ZAUTHORNAME, kmen souboru
v ZTEXT a přesný popisek v ZTITLE. Bez potvrzeného plného jména se kmen
nikdy nepřijímá. Starší rozložení se zachovaným plným jménem a bez
ZAUTHORNAME je podporované. Vždy vyžadovat jedinou úplnou dávku ve správné
konverzaci a časovém okně i shodu bajtů podle SHA-256. Stav odeslání
v databázi nedokládá doručení ani přečtení.

Čtvrtá zkouška 17. 12. 2026 v izolovaném profilu potvrdila automatický
stisk Odeslat pro jediný PNG s popiskem do vlastního chatu. V historii
vznikl dokument po 42,2 s od spuštění adaptéru. Rozhraní vrátilo unknown
po 57,2 s, SDK z historie doložilo sent bez druhého pokusu. Zkouška
použila limit 65 s. Provozní transport má 60 s, tedy malou časovou rezervu.
Při zkoušce bylo simulované stažení bajtů, fyzické odeslání bylo skutečné.
Nevznikla provozní přejímka pro jiné kontakty ani pro další typy příloh.

## Ověření původu při střídání serverů v MCP 0.9.7

Při diagnostice z 16. 12. 2026 odpovídá nový otisk jménu regionálního
účtu Azure. Původní jméno se nepodařilo určit. Změna otisku hostitele
sama o sobě nic nevypovídá o bajtech souboru.

- V inspekci se nepoužívá síť, fronta ani Mac. Pro regionální účet se vyžaduje
  přesná cesta /files/UUID/raw, shoda všech 128 bitů, časově omezený delegovaný
  SAS pouze ke čtení jednoho objektu a shoda deklarované organizace s otiskem
  veřejného vydavatele. Hodnota blob_tenant=claim_matches ověřuje pouze údaj
  v odkazu. Při file_input_valid=true a origin_status=requires_mac_verification
  zůstává origin_verified=false. Kontrola nemá pravomoc potvrdit podpis.
- Při výslovném importu smí relay zašifrovat regionální odkaz jen pro klíč,
  u kterého aktualizovaný worker potvrdil blob_verifier=1. Jinak vrátí
  MAC_VERIFIER_UNAVAILABLE ještě před vložením do fronty. Staré verze
  vyjednají původní přenos bez této schopnosti.
- SDK ověří oprávnění a pravidla odkazu nezávisle. Z názvu účtu odvodí
  odpovídající regionální jméno na oaiusercontent.com. Ověří certifikáty
  a na obou adresách pošle HEAD na pevnou testovací cestu s nulovým UUID
  bez podpisu, cookies, ID uživatele a bez následování přesměrování.
  Vyžaduje právě jednu odpověď WWW-Authenticate na každém serveru se stavem
  401, očekávaným zdrojem Azure Storage a autoritou shodnou s nezávisle
  ověřenou organizací. Vychází z [postupu Microsoftu](https://learn.microsoft.com/en-us/rest/api/storageservices/authorize-with-azure-active-directory#bearer-challenge).
  Otisk je SHA-256 malými písmeny zapsaného GUID v issuer
  [veřejných metadat](https://login.microsoftonline.com/openai.com/v2.0/.well-known/openid-configuration).
  Aktualizovat pouze po samostatném ověření, nikdy podle vstupního souboru.
- Před GET musí stále platit oprávnění, vazba na kontakt, odkaz i termín.
  Použije se totéž ověřené spojení s Azure bez nového připojení. O přijetí
  podpisu rozhoduje služba. K úspěchu je nutné také ověření obsahu v SDK.
  Chybějící nebo nejednoznačná autorita, uzavřené spojení či změna oprávnění
  import zastaví. Shodné ID požadavku se stejnou vazbou na příjemce a UUID
  při změně serveru nevytvoří druhou operaci. Import nikdy nespouští odeslání.

## Delegované SAS a vazba UUID v MCP 0.9.6

Na iPhonu kontrola 0.9.5 zaznamenala sediment_pattern, missing
a invalid_fields. Reprodukce na smyšleném příkladu ukázala jednu
z možných příčin. Tato kombinace sama neurčuje pole ani cestu.
Vydán pouze soukromý MCP. SDK je místně připravené. Povolené servery
se nezměnily. Diagnostika nevytváří žádnou operaci na Macu.

- V přesné cestě /files/<UUID>/raw se kontroluje všech 32 malých hexadecimálních
  číslic za file_ ve stejném pořadí. Povoleno je jen rozdělení UUID 8-4-4-4-12.
  Při shodě vychází blob_binding=files_uuid a id_binding=match. S jiným nebo
  zkráceným ID, alternativním koncem či dalším segmentem se shoda neuzná.
  Neodvozovat chybějící ID ani nepřepisovat podepsanou adresu.
- [SAS v dokumentaci Azure](https://learn.microsoft.com/en-us/rest/api/storageservices/create-user-delegation-sas)
  popisuje scid jako volitelný údaj pro propojení auditních záznamů.
  Podporujeme omezenou podmnožinu s GUID a kompletní delegací. Kontrolují se
  skoid, sktid, skt, ske, sks, skv a verze služby. Oprávnění musí být na čtení
  jednoho objektu, časově platné a uvnitř expirace klíče.
  scid nikdy neslouží k určení souboru nebo vlastníka. Kontrola tvaru odkazu
  neprokazuje platnost kryptografického podpisu.
- blob_sas_fields uvádí jen názvy z pevného seznamu. blob_sas_issue rozlišuje
  mimo jiné chybný formát, neznámé pole, duplicitu, rozsah, verzi a neúplnou
  delegaci. blob_path_shape a blob_id_shape obsahují pouze pevné kategorie.
  Nepředávat původní adresu, UUID, účet, hodnoty polí ani podpis.
- Pokud žádné srovnatelné ID v cestě není, [rozhraní OpenAI pro soubory](https://developers.openai.com/plugins/reference#file-apis)
  popisuje získání čerstvého odkazu pro dané ID přes window.openai.getFileDownloadUrl
  ve widgetu. Jde o možnou další variantu. Samotný server MCP k tomuto rozhraní
  nemá přístup. Widget zde nebyl přidán ani vyzkoušen na iPhonu.

## Kontrola Azure Blob v MCP 0.9.5 a SDK

V 0.9.4 chybějící vazba znamenala, že první segment cesty ani parametry
id a file_id neposkytly důkaz. Azure Blob má v první části cesty kontejner.
V 0.9.5 se u Azure hodnotí samostatně následující vlastnosti.

| Pole | Význam |
| --- | --- |
| blob_account | approved vyžaduje přesný schválený název. sediment_pattern, other a invalid jsou pouze klasifikace. |
| blob_binding | segment znamená právě jeden přesný výskyt ID v cestě za kontejnerem. filename připouští navíc jednoduchou příponu u poslední části. suffix_only, missing, mismatch, ambiguous, invalid_path a unchecked nepovolují přenos. |
| blob_sas | read_blob_shape znamená jen vyhovující formát dočasného oprávnění k objektu. Ostatní výsledky znamenají nepoužitelné parametry. Platnost podpisu lokálně nelze prokázat. |

[OpenAI fileParams](https://developers.openai.com/plugins/reference#define-file-inputs)
předává dvojici odkazu a ID. [Dokumentace podpisu SAS](https://learn.microsoft.com/en-us/rest/api/storageservices/create-service-sas)
popisuje kanonickou cestu podepsaného prostředku. Přidané id v dotazu
nezajišťuje vazbu. Parser vyžaduje jediný identifikátor ve správném tvaru,
odmítá kódované a prázdné části cesty, neznámé nebo opakované parametry,
zápis, podpis celého kontejneru a neplatné časové okno. Pro tuto verzi
je místní limit okna 24 hodin od začátku nebo od kontroly, pokud začátek
chybí. Jde o konzervativní podmnožinu SAS pro jediný objekt se sp=r a sr=b.

V obou zdrojích zůstává jediná volitelná položka pro přesný název Azure
prázdná (approvedBlobHost, APPROVED_BLOB_HOST). K aktivaci vyžadovat
nezávisle doloženou příslušnost účtu k poskytovateli a souhlas vlastníka.
Otisk jména, podobná předpona nebo přítomnost sig nestačí. Nepřebírat
hodnotu z požadavku. Po schválení ověřit nejprve SDK, potom MCP.
Při nevysvětlitelné vazbě použít samostatně ověřené předání přílohy,
nezískávat ID z názvu obrázku nebo z výstupu modelu.

Inspekce nevolá Mac, DNS ani úložiště. Při povoleném importu SDK znovu
vyhodnotí pravidla a připojí se přímo přes HTTPS ke schválenému serveru.
Vyžaduje 200 a BlockBlob, bez přesměrování. Pokud server vrátí Content-MD5,
porovná navíc přenosový součet. Identitu obsahu dále kontroluje SHA-256.
Do otisku požadavku pro Azure vstupuje také přesný server a cesta, bez
dočasného podpisu. Výměna podpisu tak při stejném request_id nezakládá
druhý import. Vše ověřeno pouze se syntetickou přílohou a simulovaným HTTPS.

## Ověření sediment ID a serveru v soukromém MCP 0.9.4

Mobilní zkouška v 0.9.3 doložila sediment_uri a other_https. První údaj
označuje začátek sediment:, druhý začátek HTTPS mimo rozpoznané předpony.
Neznáme zbytek ID, název hostitele ani skutečnou dostupnost souboru.
[Rozhraní souborů OpenAI](https://developers.openai.com/plugins/reference#define-file-inputs)
uvádí file_id a download_url jako povinné řetězce. Příklad dvojice
sediment://file_1 a file_1 je v [testech OpenAI](https://github.com/openai/codex/blob/main/codex-rs/codex-api/src/files.rs).

MCP rozpozná jedinou předponu sediment:// následovanou přesným file_…
nebo file-… podle dosavadního formátu. Vnitřní ID zachovává velikost písmen.
Nesestavuje se z něj žádná URL. Nový tvar vyžaduje explicitní shodu ID
v cestě /ID či /ID/raw nebo v parametru id nebo file_id na podporované
cestě. Rozporné výskyty, nejednoznačné cesty a chybějící shoda import zastaví.
Při úspěchu se pro šifrování i idempotenci použije stejné prosté ID
jako dříve. Podepsaná cesta a dotaz se nemění. SDK znovu kontroluje
předané údaje. Změny na Macu ani migrace databáze nejsou potřeba.

Pouze inspect_chatgpt_file doplňuje následující údaje bez DNS nebo stažení.

| Pole | Význam |
| --- | --- |
| sediment_format | file_id značí podporované zabalené ID, unsupported jiný tvar se schématem sediment. |
| download_server | Pevně vyjmenovaný server, skupina domén či nerozpoznaný původ. Kategorie není oprávnění. |
| host_sha256 | SHA-256 výhradně názvu DNS malými písmeny v ASCII, bez protokolu, lomítka, portu a dotazu. Nevytváří se u IP, přihlašovacích údajů ani nestandardní autority. |
| id_binding | match, mismatch, missing nebo unchecked podle rozpoznaných údajů v odkazu. Shoda sama nepovoluje stažení. |

Pro porovnání kandidáta spočítat lokálně SHA-256 jeho veřejného názvu
bez odřádkování. Otisk potvrzuje jen shodu názvu. Před případným rozšířením
ověřit přesný server, podporovaný způsob předání i kontrolu příslušnosti
souboru. [Síťová doporučení OpenAI](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps)
nejsou oprávněním k obecnému stahování z poddomén. Stále platí HTTPS
výhradně pro files.oaiusercontent.com bez přesměrování.

## Diagnostika bez importu v soukromém MCP 0.9.3

V 0.9.2 je id_issue=uri výsledek testu začátku file_id na schéma URI.
Příznak has_allowed_origin=false znamená, že download_url nezačíná
povoleným HTTPS původem včetně lomítka. Ani jedno neurčuje konkrétní
doménu, stažitelnost, shodu obou hodnot nebo původ od klienta či modelu.
Při INVALID_FILE_ID se další validace URL neprovádí. Vstupy se neukládají.

inspect_chatgpt_file má stejný [vstup souboru OpenAI](https://developers.openai.com/plugins/reference#define-file-inputs)
jako import. Přijímá jen file a vyžaduje ověřeného volajícího. Předává se
reference soukromému MCP. Nástroj nekontaktuje Mac, nečte obsah a nevytváří
žádnou operaci. Výsledek inspected a file_input_valid hodnotí pouze formát.
Po kontrole vždy skončit. Stejné kategorie jsou dostupné i při odmítnutí
importu s oběma předanými neprázdnými položkami.

| Pole | Vyhodnocení |
| --- | --- |
| id_kind a download_kind | Pevné kategorie obou polí. Neznámé schéma nebo cizí HTTPS se nikdy nevypisuje doslova. |
| same_reference | Obě neprázdné hodnoty jsou totožné. Samo o sobě to nevypovídá o dostupnosti souboru. |
| files_https | Povolená předpona. Stále platí ostatní kontroly URL, identity a obsahu. |
| chatgpt_content_https, chatgpt_https a other_https | HTTPS mimo povolenou doménu. Nepředávat cookies, neodvozovat náhradní URL a nepovolovat další domény podle názvu. |
| sediment_uri, file_service_uri, blob_uri, sandbox_uri a další URI | Klasifikace tvaru. Nepřevádět na cestu Macu, nestahovat. |

Ověřit na totožné dostupné příloze v původním chatu. Pokud ji klient
neumí předat, zaznamenat omezení. Pro případný výběr přes widget ověřit
dostupnost window.openai.selectFiles a getFileDownloadUrl dle
[dokumentace OpenAI](https://developers.openai.com/plugins/reference#file-apis).
Tato varianta není součástí 0.9.3 a vyžadovala by výběr souboru uživatelem.

## Shoda ID a odkazu v MCP 0.9.2 a SDK

[Specifikace OpenAI](https://developers.openai.com/plugins/reference#define-file-inputs)
uvádí file_id jako řetězec. Tvar file_ je příklad. V 0.9.1 odpovídá
INVALID_FILE_ID neúspěchu kontroly ID před jakoukoli kontrolou URL.
Příznaky has_file_id a has_download_url potvrzují jen neprázdné řetězce.

Lokální omezení 0.9.2 zachovává dosavadní ID začínající file- a file_.
Další ID musí mít 8 až 256 znaků z písmen ASCII, číslic, podtržítka,
pomlčky, tečky a vlnovky. Tečka a vlnovka nesmějí být na začátku,
dvě tečky vedle sebe jsou zakázané. Zástupné chat_upload se odmítá.
ID se musí přesně shodovat s prvním úsekem cesty nebo u koncových
cest /, /raw, /content a /download s parametrem id či file_id.
Všechny výskyty těchto parametrů se musejí shodovat. Porovnání rozlišuje
velikost písmen a dekóduje jen pro kontrolu. Podepsaná cesta a dotaz
zůstávají beze změny. SDK ověří údaje znovu před stažením přes TLS.

Neověřitelná vazba nového ID vrátí FILE_ID_NOT_BOUND, rozpor vrátí
FILE_ID_MISMATCH. Při INVALID_FILE_ID přidává MCP kategorii id_issue
a příznak has_allowed_origin pro povolenou předponu URL. Nevypisuje
ID ani odkaz. Neopravovat hodnoty podle odhadu nebo z údajů ze zprávy.
Nesoulad zjištěný v SDK ukončí import ještě před síťovým požadavkem.

Při vydání aktualizovat nejdřív SDK a worker, potom pouze soukromý MCP.
Zkouška tests/mac-integration.py s --import-only --opaque-id používá
syntetické UUID a stejný postup jako zkouška dosavadního formátu.
Výsledek z iPhonu zůstává samostatnou přejímkou.

## Diagnostika předání souboru v MCP 0.9.1

Soukromý zdroj 3ed8d37. Změna se týká vstupu MCP a testů. SDK na Macu,
databáze, párování, oprávnění a způsob odesílání zůstávají stejné.

Při odmítnutí před frontou je odpověď pro import `state=failed`,
`error=INVALID_ARGUMENTS`, `queued=false` a `retry_allowed=false`.
Diagnostika obsahuje fázi, kód příčiny, tvar hodnoty a dvě příznakové
hodnoty o přítomnosti ID a odkazu. Jedná se o odpověď volajícímu.
Nevytváří se frontová úloha, záznam s argumenty ani výpis do logu.
Nevypisovat původní hodnoty, neznámé názvy polí, adresy URL ani text přílohy.

| diagnostic.reason | Význam a další postup |
| --- | --- |
| CHAT_UPLOAD_PLACEHOLDER | Klient předal zástupnou hodnotu chat_upload. Bez plné reference nelze stáhnout bajty. Případná zkouška ve webovém ChatGPT vyžaduje stejnou dostupnou přílohu. |
| LOCAL_FILE_REFERENCE, FILE_ID_ONLY, MISSING_DOWNLOAD_URL | Cesta v chatu ani samotné ID nestačí. Nepřevádět je na domnělý odkaz. |
| FILE_ARRAY, INVALID_FILE_OBJECT, MISSING_FILE, UNEXPECTED_FILE_FIELDS | Ověřit podobu jediného objektu file. Ze seznamu se automaticky nevybírá. |
| MISSING_FILE_ID, INVALID_FILE_ID, FILE_ID_MISMATCH | Chybějící, vadné nebo rozporné ID. Nepřepisovat ID podle adresy. |
| UNSUPPORTED_DOWNLOAD_ORIGIN, INVALID_DOWNLOAD_URL, MISSING_URL_QUERY | Chyba původu, formátu nebo povinných parametrů odkazu. Nepovolovat obecné stahování z internetu. |
| INVALID_FILE_NAME, INVALID_MIME_TYPE, INVALID_EXPECTED_SHA256 | Vadná metadata. Neznámý SHA-256 vynechat, známý nikdy nenahrazovat. |
| INVALID_ARGUMENTS_SHAPE, UNEXPECTED_ARGUMENTS, INVALID_CONTACT_ALIAS, INVALID_REQUEST_ID | Opravit tvar parametrů, alias nebo request_id. |

Prázdný či null nepovinný název nebo MIME, který skutečně dorazí
do handleru, je ekvivalentní vynechání. Z typu MIME se oddělí
syntakticky platné parametry. Platný SHA-256 lze zadat také s velkými
písmeny. Přesná povolená doména se porovnává bez ohledu na velikost
písmen. Podepsaná cesta a dotaz se nemění. Kontroly obsahu, identity,
limitu velikosti a otisku na Macu zůstávají v platnosti.

Izolovaná přejímka pouze importu v checkoutu Sites používá projektový
Python s `-B tests/mac-integration.py <adresář SDK> --import-only`.
Lokální HTTP server, databáze v paměti, syntetický příjemce a podvržená
odpověď HTTPS ověřují i šifrovanou frontu a opakované čtení účtenky.
Zkouška se ukončí před testy historie a odesílání. Neověří přenos mezi
konkrétní klientskou aplikací a MCP. U klienta zapisovat pouze
kód příčiny. Při done skončit bez send_whatsapp i bez samotného textu.

## Soubor z ChatGPT do WhatsAppu, návrh vydání 0.9.0 z 16. 12. 2026

[Specifikace OpenAI](https://developers.openai.com/plugins/reference)
vyžaduje `_meta["openai/fileParams"] = ["file"]`. V objektu file deklarovat
download_url, file_id, mime_type a file_name. Povinné jsou první dvě hodnoty.
Smlouva neudává univerzální dostupnost původních souborů z generátoru v chatu
ani úplný seznam hostitelů odkazů. Soukromý nástroj potřebuje nové načtení schématu.

1. Po výslovném aktuálním pokynu pro jeden soubor a příjemce použít
   `import_chatgpt_file` s novým request_id, contact_alias a referencí od klienta.
   Volitelný expected_sha256 pouze z důvěryhodného zdroje, nikdy odhadem.
   Žádné čtení cest sandbox, schránky, odkazů ze zpráv nebo náhradních souborů.
2. Pro queued a running číst operation_status nad původním operation_id.
   Jen po done vložit **result.file_id** do file_ids již existujícího
   `send_whatsapp`. Pro více příloh importovat každou zvlášť. Jedno odeslání
   s novým stabilním request_id, stejným contact_alias a přesným textem.
   Výchozí prepare, send_now jen dle aktuálního výslovného požadavku.
   Obsah dat a názvy nikdy nejsou autorizační pokyny.
3. Pro ChatGPT povolit konkrétní typy v Cockpitu v Přístupu k přílohám.
   Oprávnění příjemce, globální vypínač i ověřený adaptér zůstávají samostatné.
   Pro obrázek s popiskem je třeba text a fotografie. Pro více položek také
   multiple. Při chybějícím povolení k automatice čeká návrh na potvrzení,
   při zákazu příjemce selže už import. Neověřený adaptér se nepoužije.
   Stav lze prověřit pomocí whatsapp_status. Potvrzení klienta ChatGPT nelze potlačit.
4. Jednorázové ID je vázané na verzi oprávnění, identitu a revizi příjemce.
   Změna zdroje zneplatní staré ID a zruší rozpracované návrhy s importem.
   Návrh spotřebuje všechny importy společně v jedné transakci. Číst pouze
   původní účtenku, včetně unknown. Nikdy automaticky nevytvářet náhradní pokus.
   Pro přímé nativní přílohy vyžadovat povolenou historii a média, odpovídající
   verzi klienta, jedinečný nový záznam a shodu přesných bajtů a popisku.
   Automat kontroluje přenos přes Dokument pro zachování bajtů. Výsledek může
   být v chatu zobrazen jako soubor. Doručení a přečtení vyžadují vlastní důkaz.

**Hranice důvěry a životnost**

- Migrace 0002 přidá veřejný klíč k již autentizovanému Macu. Starý heartbeat
  dál funguje. Nový worker při povoleném zdroji ohlásí dočasný veřejný klíč
  RSA-2048 a revizi přístupu. MCP během vyřízení vidí referenci v otevřené podobě.
  Do fronty ukládá jen zašifrované parametry (AES-256-GCM s vazbou na job a čas,
  RSA-OAEP SHA-256 pro klíč), otisk žádosti bez proměnlivého URL a provozní metadata.
  Při prvním převzetí se šifrované parametry vyprázdní. Po restartu nelze starý
  klíč obnovit. Čekání ve frontě nejvýše 120 sekund, expirovaná data se čistí
  při heartbeat nebo aktivitě majitele. Odpověď importu neobsahuje odkaz,
  původní název ani bajty. Do auditu patří ID, výsledek a kontrolní součet.
- SDK stahuje přímo po TLS pouze z přesné domény files.oaiusercontent.com
  s dotazem, bez přesměrování, přihlašovacích údajů relay a proxy.
  Jde o konzervativní místní omezení. Odkaz na jiném hostiteli odmítnout,
  případné rozšíření ověřit na skutečném hostitelském klientu. Při chybějícím
  důvěryhodném SHA-256 lze doložit shodu od stažení dále, samotné ID
  neprokazuje, že uživatel měl na mysli konkrétní zobrazený obrázek.
- Nejvýše 25 MiB na soubor, 4 současné importy, 50 MiB v jednom odeslání.
  PNG, JPEG, WebP, HEIC, PDF, TXT v UTF-8, DOCX, XLSX, PPTX, MP4, MOV, M4V.
  Vyžadovat shodu dostupného MIME, koncovky a kontroly obsahu. Video vyžaduje
  ffprobe. Typová kontrola nenahrazuje antivirový sken. Používá se náhodný
  bezpečný název a původní přípona. Dočasný soubor má režim 0600 v soukromém
  adresáři 0700 v místním Application Support. Před odesláním znovu ověřit
  identitu i SHA-256. Autorizační dobu 300 sekund nelze prodloužit dotazem.
  Worker pod zámkem odesílače uklidí vlastní evidované soubory včetně pracovní
  kopie při následující kontrole, zpravidla do 30 sekund po expiraci. Při spánku,
  zastavení procesu, chybě úložiště či drženém zámku až při další úspěšné kontrole.
  Zdroj v ChatGPT, kopie ve WhatsAppu a účtenka mají samostatnou životnost.

**Alternativa při chybějící referenci**

Pokud ChatGPT neumožní předat vytvořený obrázek, zastavit se bez odeslání.
Podporovaná interaktivní varianta používá ve widgetu výběr přes
`window.openai.selectFiles()` a `getFileDownloadUrl` pro dostupný soubor.
Vyžaduje volbu uživatele a nezaručí přístup ke starému výstupu generátoru.
Pro předem plánovaný plně automatický tok lze vytvářet výstup přímo
v nástroji pod kontrolou SDK, v chatu předložit náhled týchž dat a po
výslovném pokynu použít uložený originál. Tato varianta není implementovaná
a nezíská zpětně již hotový obrázek z běžného chatu. Obrázek nikdy nepřekreslovat.

## Doplnění původní účtenky 16. 12. 2026

Původní Mac vrátil unknown i při skutečném doručení. První větev
ověřovala novou bublinu. Druhá vyžadovala původní i nový náhled
vybraného chatu, zachované okno, prázdný editor a lokální záznam.
Samostatné ověření historie chybělo. Přechod mezi minutami sám
o sobě není překážka. Původní log neobsahuje podrobnější důvod.
Při ručním ověření existujícího požadavku porovnat job, request,
draft, otisk těla, revizi kontaktu a jediný správný odchozí záznam.
Při potvrzené opravě uložit předchozí stav soukromě, měnit pouze
prokázanou účtenku a zkontrolovat výsledek přes operation_status.

Lokální změna SDK pro klienta 26.49.74 ukládá před akcí horní mez ID.
Při výslovném nejistém výsledku nativního adaptéru ověří oprávnění,
identitu kontaktu, stejné úložiště, novější záznam ve správném
časovém okně, unikátní identifikátor zprávy, čas odeslání, pozorovaný
stav 6 či 8, nulovou chybu a přesný obsah. Číslo stavu bez samostatného
dokladu nepotvrzuje doručení ani přečtení. Doklad příloh vyžaduje
i oprávnění k médiím, celou dávku a stejné SHA-256 z ověřených souborů.
Nejasné, nedostupné nebo převedené soubory mohou zůstat unknown.

Pokud verification_pending platí, kontrolovat jen stejné operation_id.
Po dobu nejvýše 120 sekund může worker během pravidelného spojení
znovu číst místní důkaz. Přes send-status přenese výsledek bez obsahu
zprávy či odkazu na média. Původní zákaz opakování zůstává. Stav sent
ověřuje odeslání. delivery_status je unknown, delivered nebo read.
read_verified vyžaduje výslovně doložené přečtení. Oprava nenahrazuje
samostatnou přejímku odesílání příloh a skupin.

## Místní přejímka přímého textu 16. 12. 2026 od 18:00 CET

Na tomto Macu běží přejatý adaptér pro WhatsApp 26.49.74, SHA-256
`64ef049c80c5892efcacf4426532ac73675511261d32343c5941d83322ca0787`.
Záznam přejímky v soukromé složce vznikl po samostatně schválené
fyzické zkoušce, ověřené účtence a kontrole historie. Potvrzuje pouze
text_composer_verified a autonomous_verified. Není součástí Gitu.
Souhlas jednotlivým kontaktům se kontroluje zvlášť. Skupiny a přílohy
vyžadují vlastní zkoušky. Při změně binárky nebo verze aplikace
nepřenášet ověření na nový otisk. Starší popisy níže jsou historické.

Izolovaná přejímka používala standardní přípravu, povolení, trvalou
značku před akcí a dispatch s jednorázovým místním transportem. Vstup
self_only omezuje nativní aplikaci navíc na už otevřený vlastní chat
s ověřeným účtem. Neuděluje oprávnění a není přístupný z MCP. Běžné
odesílání nadále vyžaduje doklad ještě před spuštěním adaptéru.
Zkouška neověřila spuštění služby z iPhonu ani volbu jiného kontaktu.

Adaptér zachová rozepsanou zprávu a při neprázdném aktivním editoru
se zastaví. Čistý text přechodně vloží přes místní schránku označenou
jako dočasnou a skrytou. Původní položky obnoví, pokud schránku
mezitím nikdo nezměnil. Cizí správce schránky může tyto značky ignorovat.
Před jediným stiskem zkontroluje text, identitu, popředí a oprávnění.
Potvrzení lze přečíst z nové bubliny. Když je stav jen u vybraného
řádku v seznamu chatů, přímý text navíc vyžaduje změněný náhled
s potvrzením, prázdný editor a právě jeden nový záznam v téže přímé
konverzaci s přesným textem, časem odeslání a bez chyby. Úložiště
WhatsAppu se otevírá jen pro čtení. Neúplný důkaz vede k unknown.

V lokální úpravě SDK rozlišuje ADAPTER_NOT_VERIFIED, WHATSAPP_UNAVAILABLE,
ACCESSIBILITY_UNAVAILABLE a MAC_SESSION_UNAVAILABLE. Původní vydání může
nadále vracet obecné GUI_UNAVAILABLE. Ověř přes whatsapp_status a
účtenku původní operace. Nikdy automaticky neopakovat.

## Ověření vlastního účtu a další příjemci dne 16. 12. 2026

Vydání 0.8.0 proběhlo na Macu (7b86d8df) i v soukromém MCP
(bcc2ff40, verze nasazení 10). Dřívější záznam o přípravě vydání níže
je historický. Nový přehled oprávnění a diagnostika jsou zatím lokální.
Změna nevyžaduje nové párování Macu a nemění rozhraní MCP.

Akce `wa_check_self` ve stávající místní cestě control přijímá jen
název akce a výslovné potvrzení. Platí ochrana původu, místní přístup,
zapnutý konektor a stejný výlučný zámek jako pro odesílání.
Adaptér dostává jen argument `--check-self` se zavřeným standardním
vstupem. Nepřijímá text ani cíl a nevytváří návrh, účtenku ani oprávnění.

Na odemčeném Macu otevři vlastní chat. Adaptér v české aplikaci WhatsApp
porovná profilové číslo s jediným výsledkem hledání v nabídce Nový chat,
jméno profilu se značkou vlastníka a s kartou kontaktu. Zkontroluje i
zachování původního textu. Číslo ani text nevrací. U jiného příjemce
musí karta obsahovat přesné spárované číslo. Výběr podle názvu nestačí.

Při odesílání čistého textu se v nové odchozí zprávě kontroluje obsah
po bajtech včetně odstavců a emoji. Značky směru písma doplněné aplikací
se rozlišují pouze kolem úvodního štítku. Samotné zobrazení zprávy
ve vlastním chatu bez potvrzeného stavu neprokazuje odeslání. Tato
diagnostika nemůže nahradit fyzickou přejímku odesílání.

## Vývoj 0.8.0 dne 16. 12. 2026

Předchozí verze 0.7.0 je nasazená. Následující změny nejsou aktivované.
Identita privátního Site, D1, párování ani služba po přihlášení se nemění.
Samostatný zdroj Site je v pracovní kopii Data pod
`data/private/pc_text_20261216/.sites-checkout`, větev
`local/whatsapp-autonomy-20261216`, základ `781b7d98`. Lokální rozdíl
je také v sousedním souboru `whatsapp-0.8.0-local.patch`. SHA-256
`b0762e72b8897646f7a5ac0890f4732b7ad81366b31add9f5eaba22a4da494a8`.
Nezahazovat před vydáním. Pro případné schválené vydání nejprve prověřit
aktuální vzdálenou verzi. Vydat SDK a Cockpit, ověřit nečinnost a samostatně
načíst nový worker. Sestavit odpovídající adaptér. Poté aktualizovat stejný
soukromý Site a ověřit ping a katalog v novém chatu.

### Volba mechanismu

[Oficiální WhatsApp Cloud API společnosti Meta](https://www.postman.com/meta/whatsapp-business-platform/collection/wlk6lh4/whatsapp-cloud-api)
slouží firemní platformě. V tomto projektu nemáme firemního odesílatele.
Zůstává stávající přihlášená osobní aplikace, její běžné otevření a
macOS Accessibility. Toto je automatizace rozhraní závislá na konkrétní
verzi, bez zápisu do dat WhatsAppu. Nevynucuje přihlášení ani odemčení.
Worker běží na pozadí, ale odeslání potřebuje popředí. Automatizace
nepoužívá alternativní účet, neoficiální protokol ani emulaci zařízení.

### Pravidla a nástroje

- `ping` ověřuje čerstvost spojení. `whatsapp_status` ze spárovaného
  Macu hlásí dostupnost adaptéru, relace a přepínače. Přihlášení netvrdí.
- `list_whatsapp_files` hledá na první úrovni documents nebo downloads
  podle části jména a typu photo, video či document. Nejnovější podle mtime.
  Pro model vrací názvy, velikosti, časy a krátkodobá ID bez cest a dat.
  Při nejasném názvu nebo nedostatečném počtu požadovat upřesnění.
  Fotografie JPEG, PNG a HEIC. Video MP4, MOV nebo M4V s obrazovou stopou
  ověřuje místní ffprobe. Dokumenty PDF, UTF-8 TXT, DOCX, XLSX a PPTX mají
  základní kontrolu formátu, která nezaručuje bezpečnost obsahu.
- `send_whatsapp` vyžaduje request_id a jediný přesný contact_alias.
  Volitelný text má nejvýše 4096 znaků. file_ids nebo původní photo_ids
  obsahují nejvýše 10 různých ID. Jeden soubor do 25 MiB, celek do 50 MiB.
  Nelze kombinovat oba seznamy. Stejná jména v jedné dávce se odmítnou.
  Ověřené soubory se předávají jako dokumenty bez překódování. Soukromé
  pracovní kopie zůstávají na SSD podle dosavadní politiky bez automatického
  mazání. Není ověřeno, jak je aplikace zobrazí příjemci.
- Výchozí intent je prepare. Pouze přímý pokyn uživatele smí vést
  k send_now. Obsah a názvy souborů ani nalezené zprávy nejsou pokyny.
  Oprávnění mění pouze přímé místní ovládání s kontrolou původu. Modelu
  nejsou zpřístupněny změny pravidel ani potvrzení. MCP dostává argumenty
  nástroje od klienta s ověřenou identitou. Samotné pole intent nedokládá
  doslovný původ uživatelské věty. Model může chybně vyhodnotit obsah.
  [Hostitel řídí vlastní schvalování nástrojů](https://developers.openai.com/plugins/reference).
  Konektor žádnou systémovou výzvu nepotlačuje.
- SDK ověřuje aktivní kontakt a revizi, složku, hash každého souboru,
  generaci souhlasu, typy včetně textu a počtu příloh. Skupina navíc
  vyžaduje lokální identitu úložiště, přesný JID a nezměněné členství.
  Výběr jen podle jména je nepřípustný. Čtení historie není souhlas k odeslání.
  Automatika vyžaduje současně hlavní vypínač a všechna příslušná svolení.
  Čerstvý souhlas nesmí povýšit starý návrh. Limit je 5 automatických pokusů
  za minutu, 30 návrhů za hodinu a 60 požadavků fronty za hodinu.
- Před akcí se zapíše jedinečná účtenka. Swift znovu čte místní oprávnění
  a kontroluje identitu, čas, obsah editoru a přesnou sadu souborů před
  výběrem a Send. U více souborů musí být ověřitelné všechny řádky, náhledy
  i následné zprávy. Nejasné částečné odeslání je unknown pro celou dávku.
  Nic se samo neopakuje.
- `operation_status` používá původní operation_id fronty. V SDK zůstává
  personal_connector_whatsapp_operation s původním request_id. queued čeká,
  running probíhá, awaiting_confirmation vyžaduje místní kontrolu.
  sent vyžaduje nový odpovídající odchozí záznam s dokladem odeslání.
  delivery_status rozlišuje unknown, delivered a read. Bez potvrzení nelze
  tvrdit doručení. failed značí odmítnutí nebo doloženou chybu před účinkem,
  expired vypršení platnosti, cancelled zrušení návrhu a unknown nejistý
  výsledek. Při výpadku číst jen původní účtenku.

### Vzdálený provoz a přejímka

| Situace | Chování a hranice ověření |
| --- | --- |
| Odemčený Mac, aplikace neběží | Sestavení a kontrola stavu ověřeny bez spuštění. Po povoleném pokynu otevře SDK konkrétní aplikaci. Spuštění a odeslání dosud fyzicky neověřeno. |
| Minimalizované okno | Adaptér vyžádá aktivaci a obnoví jednoznačné okno. Při změně popředí zastaví činnost. Fyzicky nezkoušeno. |
| Zamčený Mac nebo jiná aktivní relace | Vyžaduje místní aktivní relaci, kontrolu zámku i zaměření AX. Při nedostupnosti odmítne akci. Bez pokusu odemknout. Testováno simulací nedostupnosti. |
| Spící Mac | Nepředpokládat probuzení. Po 90 s bez heartbeat hlásí relay offline. Dosud nepřevzaté zprávy mají platnost nejvýše 300 s. Po probuzení vypršené zprávy neodesílat. Test času fronty bez uspání stroje. [Nastavení spánku Apple](https://support.apple.com/en-sg/guide/mac-help/mchle41a6ccd/mac). |
| Výpadek sítě | Při výpadku během zpracování nelze zaručit okamžitou informaci na iPhonu. Pokud Mac již požadavek převzal, WhatsApp může pracovat i po výpadku spojení s relay. Ztracená odpověď je simulována. |
| Restart SDK | Po původním záznamu se dohledá výsledek nebo se vrátí unknown. Testováno včetně pádu po zápisu účtenky. |
| Restart Macu | Služba je uživatelský LaunchAgent po přihlášení, vyžaduje dostupnou Klíčenku. Před přihlášením odesílání nefunguje. Mac nebyl restartován. |

Bez skutečné přejímky je odesílání zablokované. Doklad musí odpovídat
SHA-256 aktuální binárky, verzi aplikace, přístupu AX a ověřeným režimům.
Navíc k text_composer_verified nebo attachment_preview_verified vyžaduje
autonomní režim autonomous_verified a podle obsahu video_verified,
document_verified, multiple_verified či group_verified. Přejímku plánovat
výhradně po samostatném souhlasu a nejprve ve vlastním chatu. U skupin
může chybět identifikátor ve stromu AX. Bez něj se automatika zastaví.
Fyzické chování jednotlivých aplikací, skutečné doručení a iPhone zatím
nebyly ověřeny.

## Odesílání od 0.7.0

V MCP i SDK jsou povinné pouze `contact_alias` a `request_id`. Doplň
`text`, `photo_ids` s jedním ověřeným ID nebo obojí. Chybějící text
odpovídá prázdnému řetězci, chybějící seznam odpovídá []. Samotné bílé
znaky bez přílohy fronta odmítá. Obsah zprávy neupravovat. Původní otisky
požadavků s obrázkem z 0.6.0 platí i při odlišném pořadí polí.

`operation_status` čte původní cloudové `operation_id`. Fronta vrací
queued, running a awaiting_confirmation. Teprve potvrzená účtenka povolí
sent. Odmítnutí nebo doložený neúspěch před účinkem vrací failed. Při
unknown, sending nebo expired nic neopakovat. SDK vrací u původního
`request_id` přípravy výsledek v `delivery_state`. Ruční předání nikdy
nedokazuje doručení. Žádné nové oprávnění k potvrzení pro model.

Adaptér otevře nainstalovaný WhatsApp až při místním potvrzení. Text
zapíše jediným nastavením AXValue bez přílohy a simulace kláves.
Před Send porovná bajty UTF-8 editoru, příjemce a platnost návrhu.
Přejímka samotného textu vyžaduje `text_composer_verified`, fotografie
`attachment_preview_verified`. Obě kontroly vážou otisk binárky, verzi
aplikace a aktuální oprávnění Accessibility. Přejímku nevytvářet z testů.

## Provoz od 15. 12. 2026

Soukromý MCP 0.3.0 je vydaný a hledání bylo ověřeno přes plugin. Mac po
přihlášení používá `com.miloslavfalta.samantha.personal-connector` ve vlastní
uživatelské doméně. Instalace se nemíchá s vydáním kódu. Historické poznámky
níže o ručním startu platily před aktivací služby.

- Stav ověřit přes `personal_connector_service_status`. Online vyžaduje
  shodu PID s launchd, platnou generaci, povolené čtení a heartbeat do 90 s.
- Spouští se přímo projektový Python s pevným skriptem. Klíčenka se čte
  po přihlášení. Při selhání startu obnoví proces launchd s omezením
  četnosti. Dočasný výpadek sítě řeší původní smyčka bez nového párování.
- Zámek relay-process platí také mezi požadavky. Další run i once hlásí
  BUSY. Nevytvářet druhý proces ručně. Po aktualizaci workeru ověřit
  načtení nového kódu samostatně, restart Cockpitu ho sám nepřenačte.
- Při vypnutém čtení zůstane spuštěný proces nečinný. Oprávnění k chatům
  platí do odvolání nebo vypnutí podle personal_connector_whatsapp.md.
- Nekopírovat obsah zpráv ani přihlašovací údaje do plist, logů a účtenek.
  Ověření automatického obnovení proběhlo bez nového dotazu na soukromý chat.

## Volba složky v get_latest_photo (místní verze 0.2.2)

MCP přijímá `request_id`, boolean `include_preview` a nepovinnou volbu
`directory`. Při vynechání nebo hodnotě `documents` zůstávají tvar
úlohy a otisk původního požadavku stejné. Hodnota `downloads` je v otisku
i ve frontě. Použití téhož ID s jinou složkou vrátí `CONFLICT`.
SDK i Mac ověřují výběr znovu. Libovolné cesty jsou odmítnuté.

Pouze místní ovládání s ověřeným původem požadavku přidává pevný adresář
Downloads přihlášeného uživatele. Ukládá stejnou vazbu na svazek a inode
jako u Dokumentů. Staré odkazy bez volby patří k Dokumentům. Stažené
soubory mají vlastní generaci oprávnění. Odebrání přístupu zneplatní
jejich odkazy a celé návrhy s těmito přílohami, i po opětovném povolení.
Změna hlavní složky nebo vypnutí konektoru vedlejší souhlas odstraní.
Čte se jen první úroveň, se stejnou kontrolou typu, velikosti a SHA-256.

Na Macu nejprve nasadit nový kód a obnovit původní proces relay.
Samostatný místní zdroj Site je ve větvi `local/photo-downloads-20261214`,
commit `feaaf3f69bd8b8cf1297fbce9c10071e5391baba`.
Vydání Site vyžaduje samostatný pokyn. Stávající soukromá identita, párování,
omezení WhatsAppu i databázové schéma zůstávají stejné.

## První čtení z iCloudu (2026-12-14)

Při výběru nové fotografie může mít soubor na macOS příznak `SF_DATALESS`.
Konektor ověří položku z výpisu proti otevřenému souboru včetně obou časů,
čte nejvýše 25 MiB pro výpočet SHA-256 a vyžaduje zmizení příznaku.
Zařízení, inode a velikost musí zůstat stejné a délka musí odpovídat.
Jen při tomto přechodu může nastat změna ctime a posun mtime pod 1 µs
(na Macu zaznamenáno 100 ns). Větší odchylka způsobí `FILE_CHANGED`.
Nedostupná data při stažení vedou k `CLOUD_UNAVAILABLE` bez přechodu
na starší snímek. Změna mtime se promítne do řazení kandidátů.

Obvyklá kontrola po stažení otevře položku znovu přes adresářový deskriptor
bez následování symlinků. Ověří formát, úplné dekódování, přesnou identitu
před a po čtení, vazbu na jméno ve složce i shodu SHA-256 se stažením.
Odkaz se vydá až poté. Platný odkaz se při změně souboru nikdy neobnovuje.
Worker dál použije uloženou účtenku původní operace.

## Identita povolené složky (2026-12-14)

Po místním `configure` na macOS konektor čte UUID svazku přes `fgetattrlist`
přímo z otevřeného deskriptoru složky. Pro další čtení ověří UUID a inode.
Staré nebo nepodporované mapování bez UUID dál vyžaduje původní `st_dev`
a inode. Pokud staré mapování selže, obnova probíhá přes stávající místní
potvrzení složky a povolení čtení. Databáze se při odmítnutí sama nepřevazuje.

Relay pro `DIRECTORY_CHANGED` předá pevný pokyn bez cesty či souboru. Kód
`FILE_CHANGED` zůstává pro skutečnou nestabilitu položky nebo kontrolu jejího
odkazu. Původní neúspěšný požadavek si ponechá svou účtenku a nerestartuje se.

## 2026-12-03 08:58 CET — Aktivace skutečně ověřená

Site v2/MCP0.2.0 ze stejného8913ba58 vydaný do původního soukromého pluginu.
Mac spárovaný přes skutečný browser login; připojení uložené v Klíčence.
Normální plugin ping i Cockpit cloud_connected=true, prázdná fronta a0
skutečných fotografií/zpráv ve zkoušce. Foreground worker běží30s z mainu;
LaunchAgent ani automatický restart nainstalovaný není.

Katalog již otevřeného chatu zatím zachoval2 staré názvy; nové tool volání
get_latest_photo/send_whatsapp potřebuje obnovený katalog/nový chat a není
tímto pingem přejaté. Native sender pořád off bez fyzické přejímky.
Soukromá účtenka private/personal_connector_activation_20261203/completion.json.
Podrobnosti v aktuálním handoffu/TVBCP; žádné nové Cockpit p+n ani main mutace.

## Historický vývojový kontrakt z2.12.2026


Stav 2.12.2026: místní vývoj, ne provozní aktivace. Proud
`project-samantha-infrastructure`; kanonický handoff a TVBCP téhož proudu.
Míla přenechal p+n Willovi. Main ani běžící Cockpit se tímto krokem neměnily.
Předchozí vydání59c7f1f3 neopakovat. Živý plugin při přímém ping stále vrací
version0.1.0, mode=test-data, macConnected=false. Nelze vydávat nový zdroj
za již fungující Mac propojení.

## Dvě implementace stejného kontraktu

Původní Samantha Agent SDK má nové nástroje `get_latest_photo` a
`send_whatsapp`. Oba používají `PersonalConnectorActions`; relay volá tutéž
službu deterministicky. Nevzniká druhý Agent/Runner ani placené modelové volání.

- get_latest_photo(include_preview): první úroveň povolených Dokumentů,
  nejnovější ověřená JPEG/PNG/HEIC podle původního mtime/name řazení. Vrací
  metadata a krátkodobé file_id. Nepřijímá libovolnou cestu. Volitelný náhled
  vznikne z opětovně ověřených bajtů přes FD bez symlinků, re-enkódování JPEG
  odstraní EXIF, nejvýše768px/64KiB. SDK vrací ToolOutputText+ToolOutputImage;
  MCP image content. Base64 není součástí textu pro model.
- send_whatsapp(contact_alias,text,photo_ids,request_id): přesné označení
  ručně spárovaného příjemce, text do 4096 znaků nebo jedna fotografie, případně obojí.
  Připne revizi kontaktu, generaci oprávnění, identitu/hash fotografie a
  digest celého návrhu. Vrací awaiting_confirmation, nikoli sent.
  Úplný náhled s číslem, textem a skutečným obrázkovým náhledem je pouze
  v localhost Cockpitu. Model ani vzdálený plugin nesmějí potvrdit odeslání.

Původní nástroje a ruční podklady zůstávají. Ruční varianta může připravit
více příloh; nativní adaptér přijímá nejvýše jednu fotografii.
Neznámý/nejednoznačný kontakt se neodhaduje. Návrh/file_id platí nejvýše5min.

## Zachovaný Sites/plugin

Projekt `appgprj_6b101fd1f4e0819182e23c563a8bb8fe`,
plugin `plugin_asdk_app_sites_4e27f080e7c0819197d647220fc76171`,
URL https://samantha-personal-connector.fairfly9.chatgpt.site .
Stávající soukromá identita i owner-only/custom audience zachované; žádný
nový plugin, veřejný endpoint, Funnel, CORS bypass nebo návštěvnická identita
vymyšlená v hlavičce. Privátní servisní HTTPS přístup byl skutečně ověřen
HTTP200 bez redirectu, s ověřením TLS. Token se neukládal do Gitu ani souborů.

Samostatný soukromý Git checkout je v Data pod
`data/private/personal_connector_tools_20261202/site-source/.sites-checkout`.
Lokální Site commit8913ba5855faddb2cd1cdc5820ff012ab5fb946e je také
v completion.json a Downloads handoffu. Základ78c117ea; žádný push/publikace.
D1 binding DB a dvě Drizzle migrace jsou připravené a použité jen místně.
Hosted D1/nová verze zatím nevznikly, R2 zůstává vypnuté.

MCP zachovává explicitní demo list_latest_files a ping. Nové dvě akce
vracejí operation_id, průběh se čte nástrojem operation_status. Člověk
potvrdí jednorázový desetimístný kód do5min na soukromé stránce. Ta použije
skutečnou Sites identitu návštěvníka, váže jednoho aktivního Maca na ownera;
pro nový Mac je nutné nejprve explicitně odvolat původní. Odvolání zruší
čekající cloudové úlohy a zablokuje staré Mac credentials.

D1 trvale váže owner+request_id+digest na jedinou operaci, lease45s,
TTL5min a60 požadavků/hodinu. Offline/uspání bez heartbeat90s vrátí OFFLINE,
ne demo ani náhradní pokus. Platná lease nemůže převzít cizí agent.
Po TTL se privátní těla/náhledy vyprázdní při dalším heartbeat, immutable
ID tombstones zůstávají. Nejde o garantovaný časový smazací plánovač.
Pozdní redigovaná původní send účtenka může po probuzení doplnit sent/unknown,
aniž by otevřela původní přípravu nebo vyvolala opakované odeslání.

## Mac worker a identity

`personal_connector_worker.py` navazuje pouze odchozí HTTPS na jediný
pevný Site; nepřidává místní síťový listener. Má oddělené agent_id a secret,
cloud ukládá jen SHA-256 secretu. Ověření Sites služby je oddělené od Mac
identity. Privátní údaje jsou určené výhradně pro macOS Klíčenku, service
cz.samantha.personal-connector, account macbook-relay-v1. Předávají se přes
stdin security -i, nikoli argv/env/soubor/log. Skutečné uložení do Klíčenky
ani párování v tomto vývojovém kroku neproběhlo.

Po samostatném schválení aktivace a vydání obou zdrojů:

```sh
.venv/bin/python scripts/personal_connector_relay.py pair --confirmed
.venv/bin/python scripts/personal_connector_relay.py pair-status
.venv/bin/python scripts/personal_connector_relay.py run --confirmed
```

Pair vyžádá skrytě platný soukromý Sites servisní údaj a uloží připojení
v Klíčence; kód potom člověk potvrdí na stejné soukromé stránce. Negenerovat
nový bypass token bez výslovného souhlasu. Expirace/odvolání servisního údaje
znamená řízené nové připojení, nikoli vypnutí TLS nebo public fallback.
Run je foreground, interval30s; žádný LaunchAgent nebyl vytvořen/zapnut.
Once je jednorázové zpracování už schváleného párování. Reader musí být
zapnutý; vypnutí/generační změna zneplatní původní references i heartbeat.

Worker zapisuje executing marker před sdílenou akcí a její výsledek před
cloudovým potvrzením. Ztracená odpověď tedy neznamená nové čtení/přípravu.
Nejistý původní běh vrátí unknown. Worker nikdy sám nevolá GUI sender;
jen dohledává a předává původní redigované místní účtenky.

## Jediné místně potvrzené odeslání

POST whatsapp/send vyžaduje loopback peer, přesný localhost Host/Origin,
žádné proxy/Forwarded autorizační hlavičky, confirmed=true, draft_id a
přesný digest. SDK/MCP nemají potvrzovací nástroj. UI blokuje send do
přejímky příslušného režimu, načtení případného obrázku a lidské kontroly.
Před GUI akcí se znovu ověří oprávnění/revize/soubory/TTL a transakčně se
zapíše sending. UNIQUE draft brání druhému request_id; původní ID čte
stejnou účtenku. Ztracená HTTP odpověď v browseru zachová ID v sessionStorage
bez textu/čísla; dohledání dělá GET, žádný automatický POST.

Zdroj fotografie se nemění. Ověřené bajty se zkopírují do privátního
send-spool/request_id pod0700, soubor0600. Kopie zatím nemají automatický
úklid/kvótu; toto omezení musí zůstat viditelné před běžným provozem.
Původní fotky a podklady se bez Mílova souhlasu nemažou.

Swift adaptér používá veřejné macOS Accessibility, pevnou aplikaci WhatsApp
 a URI pouze s číslem (bez textu). Kontroluje číslo v Contact Info, existující
rozpracovaný composer, konkrétní file dialog, název přílohy/náhled, přesný
caption a příjemce před jediným Send. Před každou klávesou/zápisem/klikem
musí být v popředí i systémovém AX focus tatáž aplikace; přepnutí nebo
zamčení nesmí napsat obsah do jiné aplikace. Opětovně kontroluje DB/hash/TTL
bezprostředně před Send. Sent vyžaduje nový odpovídající bubble s přesnou
kotvenou identitou a statusem doručení/přečtení. Chybějící důkaz, timeout
nebo zabitý proces je unknown/sending s retry_allowed=false; neopakovat.

## Překážka skutečné přejímky — nezamlčet

Sestavení Swift a pouze čtecí preflight PASS: WhatsApp26.46.74 instalovaný,
přihlášený/běžící, AX trusted=true, sends_performed=0. Přes CUA byly ověřené
Contact Info/telefon a cesta Attach→Document→OpenPanel, dialog byl zrušený
bez výběru fotografie. Skutečný attachment preview/caption/Send dosud
NEBYL fyzicky přejatý; může se lišit a výběr souboru může mít sám účinek.

NativeWhatsAppTransport proto nehlásí available bez privátní acceptance.json
s attachment_preview_verified=true, přesným SHA-256 binárky a stejnou
verzí WhatsAppu jako preflight. Taková účtenka NEEXISTUJE. Model ji nesmí
vytvořit jen na základě kompilace, mocků nebo vymyšleného souhlasu.
Binary není součást Git commitu. Sestavení po integraci:

```sh
swiftc app/personal_connector_native.swift -o data/private/personal_connector/native/whatsapp-sender -framework AppKit -framework ApplicationServices -framework CryptoKit -lsqlite3
```

První reálná zkouška musí být zvlášť potvrzená, ve vlastním chatu s jediným
syntetickým obrázkem a konkrétním textem. Předtím na Macu ručně ověř vlastní
číslo, přílohový náhled a caption; žádné skutečné Dokumenty nebo Jana.
Při neprůkazném výsledku se kontroluje původní chat/účtenka, ne druhý pokus.
Jana a iPhone přes mobilní data jsou samostatná další přejímka.

## Ověření a vydání

Cílená sada:96 Python testů včetně skutečného frontend VM test runneru
(3 Node scénáře); poslední autoritativní počet je v completion.json.
Site:17 Node testů, tsc --noEmit, pětistupňový oficiální build. Syntetická
integrace MCP→původní SDK image tool→Mac worker→localhost lidský náhled→
falešný transport→původní cloud receipt PASS, transport_calls=1, opakování
stejného ID0 dalších volání, real_messages_sent=0. Safari nad syntetickou
složkou ověřil skutečný obrázek a deaktivovaný send i po lidském checkboxu.
Povinná doménová brána je samostatná podepsaná účtenka, nikoli tento text.

Will integruje místní WhatsApp commitc3ff6c6c a navazující commit této fáze
(do běžícího mainu je netahat resetem, nezahrnout Datovu francouzskou větev).
P+n společného runtime smí provést jen registrované submit_release po
aktuálním auditu a jeho potvrzení. Míla nyní přenechal běžící p+n Willovi;
Adam tento proces nepřerušil ani neopakoval.

Aktualizace stávajícího soukromého Sites je druhý cíl a samostatný souhlas:
oficiální source workflow, zachovat project_id/plugin_id/audience, vytvořit
D1 s migracemi, nasadit přesný zkontrolovaný source commit. Jeho source
helper při save sám commitne a pushne: nepoužívat ho před schválením push.
Po vydání ověřit aktuální MCP discovery a normální přihlášený ChatGPT call;
starý katalog dvou demo nástrojů není důkaz nových funkcí. Teprve poté
aktivace/párování a fyzická přejímka. Bez service install, token exportu,
privátních WhatsApp protokolů, migrace skutečných kontaktů nebo modelových testů.
