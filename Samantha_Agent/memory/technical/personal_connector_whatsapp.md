# Osobní konektor — místní podklady pro WhatsApp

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
