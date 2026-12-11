# Správa dokumentů a soukromý trezor

Pracovní proud project-document-vault
Priorita 1
Stav zjednodušené skenování a jednotný koš lokálně, schválené vydání a přejímka iPhonu čekají
Připomenout při startu ne

<!-- SAMANTHA_CURRENT_STATUS_START -->
## Aktuální stav

- Lokální krok 2026-12-09 21:31 CET.

### Hotovo
- Výsledky hledání, čtečka i ScanDocu používají obnovitelný koš. Po přesunu je vidět odkaz na obnovu a hledání si podrží dotaz.
- Skenování vede od první strany přes kontrolu, zvětšení a přefocení ke konkrétnímu uložení a zařazení do trezoru ve stejné kartě.

### Otevřeno
- Schválené p+n společného balíčku včetně začleněné Datovy práce a fyzická přejímka iPhonu.

### Rizika
- Fotoaparát a návrat z PDF na iPhonu vyžadují fyzickou přejímku.

### Další krok
- Vydat schválený balíček a ověřit živý Cockpit.

### Rozhodnutí
- Původní sken a dokument v trezoru se přesouvají jednotlivě po potvrzení konkrétní kopie. Hotové PDF vstupuje rovnou do kontroly.

### Navrhované další kroky
- Na iPhonu vyfotit tři strany, přefotit druhou, zařadit, vyhledat, přesunout do koše a obnovit. Ověřit i vstup hotovým PDF.

### Technický stav checkpointu
- Regrese ověřují přesný odkaz položky, obnovení výsledků hledání, lokální náhled, výměnu strany a předání potvrzeného ID skenu. Stav vydání dokládá provozní účtenka.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## Podklady pro navázání

- Projektová paměť v memory/projects/document_management_private_vault.md
- Průběžný záznam v memory/tvbcp/workstreams/project-document-vault.md
- Pravidla v memory/technical/private_document_vault_workflow.md
- Příjem v app/documents/scan_inbox.py
- Ovládání v app/frontend/cockpit/document_scan.js
- Návazné zpracování v app/documents/scandocu.py
- Historický intake checkpoint v memory/handoffs/document_email_attachments_scandocu_metadata_checkpoint_2026_06_16.md

Starší dokumentový trezor, příjem příloh a existující ScanDocu jsou popsány
v projektové paměti a historických handoffech. Tento proud zastřešuje také
novou čtečku. Skutečné dokumenty, OCR texty a osobní údaje patří pouze
do soukromého dokumentového úložiště.

### Automatický checkpoint 2026-11-26 15:36 CET

- Pracovní proud: `project-document-vault`
- Hotovo: PDF má návrat do Dokumentů a ScanDocu umožňuje přesun skenů i uložených dokumentů do obnovitelného koše.
- Otevřeno: Potřeba následného nasazení tohoto checkpointu není v provozním snapshotu určená.
- Rizika: Žádné další doložené provozní riziko.
- Stav při vytvoření checkpointu: testy prošly; tento historický blok sám nepotvrzuje pozdější nasazení.
- Ověření: cílená Cockpit brána: 67 testů, 52.3 s, výsledek OK
- Změněné cesty před paměťovým zápisem (24): `Samantha_Agent/app/capabilities/registry.py`, `Samantha_Agent/app/cockpit.py`, `Samantha_Agent/app/cockpit_document_readers.py`, `Samantha_Agent/app/cockpit_frontend.py`, `Samantha_Agent/app/documents/scan_inbox.py`, `Samantha_Agent/app/documents/scandocu.py`, `Samantha_Agent/app/documents/search_service.py`, `Samantha_Agent/app/frontend/cockpit/document_scan.js`, `Samantha_Agent/app/frontend/cockpit/page.html`, `Samantha_Agent/memory/LESSONS_LEARNED.md`, `Samantha_Agent/memory/handoffs/workstreams/project-document-vault.md`, `Samantha_Agent/memory/projects/document_management_private_vault.md`, `Samantha_Agent/memory/tvbcp/workstreams/project-document-vault.md`, `Samantha_Agent/scripts/cockpit_quality_gate.py`, `Samantha_Agent/tests/document_reader_frontend.test.cjs`, `Samantha_Agent/tests/document_scan_frontend.test.cjs`, `Samantha_Agent/tests/test_cockpit.py`, `Samantha_Agent/tests/test_cockpit_frontend.py`, `Samantha_Agent/tests/test_cockpit_scandocu_proxy.py`, `Samantha_Agent/tests/test_document_archive_browser.py`, `Samantha_Agent/tests/test_document_vault_tools.py`, `Samantha_Agent/app/documents/lifecycle.py`, `Samantha_Agent/app/frontend/shared/document_lifecycle.js`, `Samantha_Agent/tests/test_document_lifecycle.py`
- Commit: `Fix scan PDF navigation and add recoverable document trash`
- Další krok: Samostatně potvrdit vydání lokální opravy; poté fyzicky ověřit návrat z PDF a koš na iPhonu.

## 2026-12-11 — Načtení PDF ze zařízení

V hlavní nabídce Dokumenty je tlačítko Načíst PDF ze souborů. Systémový
výběr otevře přímo a vybraný soubor ukáže v soukromém místním náhledu.
Typ PDF pro náhled se doplní i u poskytovatele souborů bez údaje MIME.
Uložení potvrzuje uživatel a zařazení do trezoru použije konkrétní uložený
soubor. Vedle rozpracovaného skenu je nejprve potřeba ho uložit nebo ukončit.

Zkouška ověřuje přímé otevření výběru, PDF bez typu MIME, zachování
rozpracovaných stran a opakovaný import. Skutečná místní HTTP zkouška
ověřuje bezeztrátový přenos PDF, potvrzení a stejný výsledek po opakování.
Rozsah převzetí je jeden soubor do 24 MiB a 30 stran. Míla zadal p+n.
Provozní výsledek eviduje registrovaná účtenka vydání.
