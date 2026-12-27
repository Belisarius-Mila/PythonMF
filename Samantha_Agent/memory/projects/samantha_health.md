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

## Navazující práce

Společné vyvolání asistenta nad existujícím chatem Cockpitu. Knihovník používá místní katalog a veřejné zdroje, Zdravotní poradce vybraný profil, domácí lékárnu a ověřené veřejné zdroje. Přístup k dokumentům a nástrojům se řídí konkrétní rolí. Vstupy do externího vyhledávání jsou obecné. Soukromé podklady předané cloudovému poradci se vybírají zvlášť. Pro medicínský pilot použít příbalové informace SÚKL a doporučení NZIP. Před nasazením ověřit obnovu archivu a celý průchod na cílovém zařízení.
