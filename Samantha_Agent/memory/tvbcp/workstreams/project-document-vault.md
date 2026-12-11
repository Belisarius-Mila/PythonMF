# Správa dokumentů a soukromý trezor

Pracovní proud project-document-vault

Cílem je příjem, kontrola, uložení a další zpracování soukromých dokumentů.
Dokumenty a extrahované texty patří mimo Git.

<!-- SAMANTHA_CURRENT_STATUS_START -->
## Aktuální stav

- Lokální krok 2026-12-09 21:31 CET. Skenování má samostatnou kontrolu stran a přímé zařazení. Koš je ve výsledcích i ve čtečce.

### Hotovo
- PDF má návrat do Dokumentů a ScanDocu umožňuje přesun skenů i uložených dokumentů do obnovitelného koše.

### Otevřeno
- Schválené p+n a fyzická přejímka iPhonu.

### Rizika
- Fotoaparát a návrat z PDF na iPhonu vyžadují fyzickou přejímku.

### Další krok
- Vydat schválený společný balíček, následně ověřit iPhone.

### Rozhodnutí
- PDF se otevírá ve stejném okně s návratem do Dokumentů. Původní sken a zařazený dokument se přesouvají do koše jednotlivě po potvrzení.

### Navrhované další kroky
- Po nasazení ověřit návrat z vícestránkového PDF na iPhonu v Safari i aplikaci z plochy.
- Vyzkoušet koš a obnovu původního skenu i již zařazeného dokumentu.
- Vyzkoušet vícestránkové PDF ze systémového skeneru iPhonu.

### Technický stav checkpointu
- Syntetické scénáře pro kontrolu stran, přesný odkaz a návrat výsledků po přesunu do koše.
<!-- SAMANTHA_CURRENT_STATUS_END -->

## 2026-11-26 14:05 CET — Návrat z PDF a koš uložených dokumentů

### Hotovo

Lokální změna otevírá PDF skenů v Cockpitu s návratem do Dokumentů bez
ztráty rozpracovaných stran. ScanDocu nabízí přesun skenu i už zařazeného
dokumentu do koše a jejich jednotlivou obnovu. Položky v koši jsou skryté
z aktivních seznamů, vyhledávání a revizí; původní soubory zůstávají zachované.

### Rozhodnutí

Míla schválil obě opravy a výslovně zahrnul odstranění již uložených
nekvalitních nebo chybných dokumentů. Přesun do obnovitelného koše potvrzuje
konkrétní kopii; původní sken a dokument v trezoru se neodstraňují společně.

### Další krok

Předat lokální změnu Cockpitu pro checkpoint a zvlášť potvrzené nasazení.

### Navrhované další kroky

- Po nasazení ověřit návrat z vícestránkového PDF na iPhonu v obou způsobech spuštění.
- Ověřit koš a obnovu původního skenu i zařazeného dokumentu.
- Vyzkoušet PDF ze systémového skeneru iPhonu.

### Technický důkaz

Závěrečné programově vybrané statické kontroly a 1739 testů prošly.
Protokol je v povolené dočasné oblasti; prostředí blokuje podpis účtenky
do Git metadat. Podepsané dokončovací potvrzení musí vystavit Cockpit. Kontroly koše zahrnují revizi,
otisk souboru, souběh, nejisté opakování, rollback a obnovu. Automatická
obnova nepokrývá starší fyzický koš bez obnovovacích metadat. Změna zatím
není nasazená a fyzická přejímka telefonu zůstává otevřená; skutečné
soukromé dokumenty nebyly upravovány.

### 2026-11-26 15:36 CET – PDF má návrat do Dokumentů a ScanDocu umožňuje přesun skenů i uložených dokumentů do obnovitelného koše.

Hotovo:
- PDF má návrat do Dokumentů a ScanDocu umožňuje přesun skenů i uložených dokumentů do obnovitelného koše.

Otevřeno:
- Potřeba následného nasazení tohoto checkpointu není v provozním snapshotu určená.

Rizika:
- Žádné další doložené provozní riziko.

Rozhodnutí:
- PDF se otevírá ve stejném okně s návratem do Dokumentů. Původní sken a zařazený dokument se přesouvají do koše jednotlivě po potvrzení.

Další krok:
- Samostatně potvrdit vydání lokální opravy; poté fyzicky ověřit návrat z PDF a koš na iPhonu.

Navrhované další kroky:
- Po nasazení ověřit návrat z vícestránkového PDF na iPhonu v Safari i aplikaci z plochy.
- Vyzkoušet koš a obnovu původního skenu i již zařazeného dokumentu.
- Vyzkoušet vícestránkové PDF ze systémového skeneru iPhonu.

Technický důkaz:
- cílená Cockpit brána: 67 testů, 52.3 s, výsledek OK.
- Pracovní proud: `project-document-vault`.
- Read-only živý stav při checkpointu: main=`aligned`, deployment=`unverified`, runtime=`unverified`.

## 2026-12-09 21:31 CET — Skenování a koš přímo z výsledku

### Hotovo

Vícestránkový sken má přidávání, zvětšení, přefocení a změnu pořadí stran.
Uložené PDF lze z Cockpitu zařadit do trezoru ve stejné kartě. Výsledek
hledání i otevřená čtečka vedou do obnovitelného koše a zachovají hledání.

### Rozhodnutí

Míla schválil zjednodušení skenu a sjednocení koše. Přesun vyžaduje potvrzení
konkrétního původního skenu nebo dokumentu v trezoru. Míla schválil také
společný balíček p+n včetně začleněné Datovy práce.

### Další krok

Vydat schválený balíček a ověřit živé ovládání.

### Navrhované další kroky

Na iPhonu vyfotit tři strany, přefotit prostřední, zařadit a vyhledat
výsledný dokument. Přesunout do koše a obnovit. Ověřit i vstup hotovým PDF.

### Technický důkaz

Regrese pokrývají výměnu jedné strany, blokování odchodu s rozpracovaným
skenem, přesný uložený odkaz, potvrzený koš a návrat na původní hledání.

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
