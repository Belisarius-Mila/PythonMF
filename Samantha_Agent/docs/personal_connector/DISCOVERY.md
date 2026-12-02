# Samantha Personal Connector — DISCOVERY

Ověřeno 2026-12-02. Zadání: `Samantha_Personal_Connector_v0.2_Codex.zip`
v Downloads, všech šest podkladů přečteno. Soukromý text testovací zprávy se
nepřebírá do repozitáře. Tento krok realizuje etapy 1–2 specifikace;
etapy 3–7 nejsou hotové ani aktivované.

## Existující Samantha

- Kanonický checkout: `Desktop/PythonMF/Samantha_Agent`; vývoj první etapy
  v existující pracovní kopii Data, větev `data/samantha-personal-connector-p1-20261202`.
- Stávající OpenAI Agents SDK: `app/samantha_agent.py`, `Agent`, `Runner`,
  `function_tool`; závislost `openai-agents` v `requirements.txt`.
- Typované Python schopnosti: `app/capabilities/registry.py`; doménová validace:
  `scripts/validation_gate.py`, `app/communication/validation_domains.py`.
- Cockpit: `app/cockpit.py`, oddělené stránky v `app/frontend/`.
- Human–Adam používá Codex App Server. Tato architektura se nemění a druhý
  SDK agent se nezakládá. Dva nové nástroje jsou součástí původní Samanthy.

## Existující soukromý MCP server

- Sites projekt `appgprj_6b101fd1f4e0819182e23c563a8bb8fe`,
  slug `samantha-personal-connector`, verze hostingu 1, stav active.
- Přístup custom, vlastník a žádní další návštěvníci; nepřepnuto na public.
- Existující plugin `plugin_asdk_app_sites_4e27f080e7c0819197d647220fc76171`
  a `/mcp` zůstávají zachované; nový plugin/OAuth klient nevznikl.
- Zdroj otevřen oficiální cestou Sites do ignorovaného soukromého checkoutu
  `data/private/personal_connector_20261202/site-source/.sites-checkout` v mainu.
  Přečtený Git HEAD: `78c117ea651541c6c17bd713d5c7ed856fd83870`.
  Přesné přiřazení tohoto HEAD k nasazené verzi 1 nebylo API doloženo;
  samotné metadata verze nejsou důkazem shody běžícího kódu.
- Node ESM / Vinext / React / Cloudflare Worker. Skutečné MCP:
  `lib/samantha-mcp.mjs`, `app/mcp/route.ts`; Worker `worker/index.ts`.
- Pouze `ping` a `list_latest_files`, syntetická data, `macConnected=false`.
  `tools/call` navíc vyžaduje Sites identitu `oai-authenticated-user-id`.
  Nemá čtení Macu, frontu, WhatsApp ani trvalý stav úloh.
- `node --test tests/mcp.test.mjs`: 8/8 PASS nad získaným zdrojem.
  Existující cloudový zdroj, demo nástroje a publikovaná verze se neměnily.

## Schopnosti a hranice hostingu

Podklady ověřené z dostupného Sites workflow a jeho technických referencí:

| Oblast | Dostupná platforma | Stav tohoto projektu |
| --- | --- | --- |
| Editace zdrojů | Git checkout a oficiální helper | zdroj otevřen, bez push |
| Nasazení / aktualizace plugin tools | verze Sites a skutečné tools/list | v tomto kroku neprovedeno |
| Secrets | prostředí Sites, mimo zdroje a manifest | žádný nový secret nenastaven |
| Trvalý stav | D1 a R2 | hosting manifest má obě vazby null |
| Odchozí HTTPS | Worker fetch | skutečná relay komunikace neotestována |
| Identita | autentizovaný návštěvník Sites | není totéž co globální ID vlastníka |
| Servisní přístup | zvláštní platformní bearer | nedává návštěvnickou identitu ani souhlas |

Technické platformní možnosti nepředstírají hotovou autentizovanou frontu.
Před etapou 3 je nutné ověřit servisní HTTPS přístup Macu do zachovaného
soukromého hostingu a samostatnou agentní identitu. Neobcházet přihlášení,
nevytvářet veřejný endpoint/Funnel, nesimulovat identitu uživatele hlavičkou.
Oprávnění k vývoji nepovoluje publikaci, placený hosting ani instalaci služby.
Případné náklady připravit k rozhodnutí před jejich vznikem.

## První místní implementace

`app/personal_connector.py` rozšiřuje stávající aplikaci: výchozí stav vypnuto,
žádná automatická volba Documents. Jediný logický adresář `documents` mapuje
člověk v místním Cockpitu na jednu absolutní složku. Změna mapování vypíná
čtení; vypnutí i opětovné zapnutí zneplatní staré odkazy.

- Jen první úroveň; JPEG/PNG/HEIC kontrolované přes Pillow a pillow-heif,
  skutečné dekódování, nejvýše 25 MiB a 40 milionů pixelů na snímek.
- Žádné symlinky ani speciální soubory; FD-relative otevření bez následování
  symlinku, připnutá identita kořene, kontrola identity před/po čtení a SHA-256.
- Řazení čas změny sestupně, při shodě název vzestupně podle Python Unicode.
  Limit 1–20; nejvýše 10 000 položek a 256 ověřovaných kandidátů. Překročení
  mezí je výslovná chyba, nikoli skrytě částečný „nejnovější“ výběr.
- Neplatný obraz se nezahrne a zvýší zobrazený počet odmítnutých kandidátů.
- Náhodné file_id, platnost 5 minut, vazba na generaci mapování a identitu/hash;
  interní verify znovu ověřuje soubor, nevrací cestu ani obsah.
- Soukromá SQLite `data/private/personal_connector/state.sqlite3`; adresář
  0700, DB 0600. Žádné reálné názvy snímků, cesty nebo obsah v Git auditu.
  Platných referencí nejvýše 1000, expirované řádky se uklidí při dalším výběru.
- SDK má pouze status a seznam metadat. Nemá změnu oprávnění, get_file,
  shell, AppleScript, síť ani sender. Názvy souborů jsou nedůvěryhodná data.
- Stav a stránka přes Cockpit; konfigurace/čtení přes POST jen z tohoto Macu
  s loopback peer a přesným localhost Host/Origin. Proxy hlavičky nic nepovolí.

## Migrace a rollback

Změny jsou izolované v Data; běžící main a cloud zůstávají na dosavadní verzi.
Předchozí hosting konfigurace a otisky SDK/registrů jsou zachované soukromě
v `data/private/personal_connector_20261202/discovery-backup` v mainu.

Zavedení nevyžaduje migraci existující DB. Nová vlastní DB vznikne až po
místní potvrzené akci; pouhé načtení stavu nic nevytváří. Při budoucím vydání
zůstane default off. Vypnutí je lokální kill switch; rollback zdrojů může být
samostatný revert tohoto tematického commitu. Soukromou DB ani původní
fotografie rollback nemaže. Není založen LaunchAgent, port ani cloud queue.

## Následující etapy

3. Autentizovaný HTTPS relay na existujícím soukromém Sites, trvalé úlohy,
   samostatné identity a Keychain, odchozí polling/heartbeat, leasing/expiry,
   bezpečné obnovování bez opakování nejasných vedlejších účinků. Publikaci
   Cockpitu i Sites řešit zvlášť podporovanými cestami, ne samotným manifestem.
4. Fyzický iPhone přes mobilní data: skutečné čtení i poctivý offline stav.
5.–6. Samostatně ověřit možnosti osobního WhatsApp účtu; dry-run, jednoznačná
   ručně spárovaná Jana, důvěryhodný náhled a jednorázové potvrzení, durable
   idempotency před send, nejistý výsledek zůstane unknown bez retry.
7. Až po přejímce instalace, provozní dokumentace, rotace a rollback služby.

První skutečné odeslání není součástí tohoto vývojového kroku. Soukromý
příklad zprávy v ZIPu není potvrzením k odeslání.

## Konečné ověření první etapy

Programově vybraná cílená doménová brána: **1870 PASS**, včetně všech22
nových testů konektoru a bezpečnostních/integračních závislostí. Účtenka
`18bbfce13c0c1df9ed35c01400fb53094b25c29edea8de2973532bfb2431221c`.
Po doplnění pouze dokumentace převezme nezměněné pokrytí programová politika.
Dalších8 původních cloudových MCP testů prošlo odděleně nad získaným zdrojem.

První brána zachytila chybějící vazbu nových SDK nástrojů na capability audit;
opraveno pojmenování registru i přehled oblastí. Také zamítnuté zapnutí bez
složky nezaloží prázdnou DB a překročení pixelové meze vrací RESOURCE_LIMIT.
Regresní kontroly jsou součástí výše uvedeného průchodu.

HTTP scénáře ověřily nové ovládání nad dočasnou složkou se syntetickými
obrazy. Vizuální browserová kontrola nebyla dostupná (browser access host
unavailable); fyzická Mac/iPhone přejímka zůstává otevřená.
