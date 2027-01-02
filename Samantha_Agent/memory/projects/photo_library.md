# Knihovna fotografií

ID: `project-photo-library`
Typ: Project
Priorita:1
Režim: active (evidence projektu, nikoli běžící úloha)
Stav: třídění fotografií po sadách. Popis ponechaných snímků čeká na rodinné reference a kritéria.
Připomenout při startu: ano
Založeno:30.11.2026 na výslovný pokyn Míly

## Účel a vlastnictví

Samostatný projekt pro soukromou knihovnu fotografií, doposud vedený pod
project-cockpit. Navigace Knihovna → Fotografie zůstává součástí Cockpitu;
nejde o přejmenování Knihovny článků ani Family Memory Films. Kanonický stav
je nyní v tomto projektu, handoffu a TVBCP project-photo-library. Historie
vývoje zůstává v dokumentech Cockpitu. Nový projekt se otevírá lazy a sám
nezakládá modelové vlákno ani nespouští placené operace.

## Cílové chování

Textový dotaz a období měsíc/rok nad systémovou knihovnou Fotek na Macu
s iCloudem. Oba krajní měsíce včetně, výchozí leden2000 až aktuální měsíc.
Hlavní ovládání Mac/Linux Mint. Prohlédnout dostupné snímky ve zvoleném
období, nabídnout nejvýše50 relevantních zmenšených náhledů. PhotoKit čte
metadata a obrazy; obsahové hledání Apple se nepoužívá. Zachovat výběr,
pracovní schránku/kopie, kopírování a stahování, WhatsApp podle možností
prohlížeče nebo ruční přiložení. V části Ke kontrole stačí u označených
originálů kliknout na Smazat. Jinde platí samostatná potvrzení mazání kopií
a originálů. Přístup stejný jako Cockpit, bez vlastního párovacího kódu;
systémové oprávnění Macu zůstává.

## Současná implementace

- Vydaná původní aplikace a úplná Terra prohlídka existují. Uživatel úplné
  hledání pozastavil kvůli délce; nyní žádná fotografická úloha neběží.
- V kandidátu main existuje popisovač: věcný český text, objekty s vlastními
  barvami a polohou, prostředí, čitelné nápisy, nejistoty. Pilot nejvýše12.
- Trvale zůstalo12 skutečných popisů. Popisy se vážou na verzi snímku,
  obrazový hash a model/protokol; při novém dotazu se neregenerují.
- Místní FTS5 + E5 index vybírá podle slov a významu bez vzdáleného modelu.
  Mění se jen nové/změněné texty; dlouhé texty se dělí s překryvem bez ořezu.
  CPU model a závislosti jsou oddělené od sdílené venv Samanthy.
- Nové ovládání popisování a místního indexu ještě není napojené do živého UI.
  Řízený průchod celé knihovny ještě není implementovaný ani spuštěný.

## Důkazy a meze

12 popisů:111s +18s příprava, odhad1,67 kreditu. Původní placený textový
předvýběr nad12 popisy měl10s; byl nahrazen místním indexem. Celý původní
pilot včetně textu a ověření obrazů měl4 volání a odhad2,54 kreditu.
Místní dotaz nad12 skutečnými popisy po startu12–16ms včetně předání; první
start s hotovým indexem2,4s, první příprava indexu4,4s. Syntetický test20k
záznamů ze128 opakovaných textů: hybridní medián0,132s, maximum0,144s pro6
dotazů a výběr200 kandidátů. Nejde o přesnost nebo čas indexace20k různých
reálných popisů. Při místním hledání0 dalších placených volání/obrazů.
Lineární přepočet prvního popisování16673 snímků kolem50h a2324 kreditů
je pouze orientační extrapolace malého vzorku, ne cenový závazek nebo povolení.

Text může vynechat drobný motiv. Ve vzorku chyběl známý kontrolní živý bílý
pták; dekorace byly různě interpretované textem a obrazovým ověřením. Místní
model může zaměnit barvu pozadí za barvu objektu. Přijatá syntetická zkouška
je kandidátní recall@3, nikoli správná top1 klasifikace. Skóre není pravděpodobnost.

## Připravovaná rozšíření — zatím návrhy

- Obsah: běžná fotografie, dokument, smíšený obsah, neurčeno.
- Podoba: fotografie, sken, screenshot; vyfocený dokument má obě informace.
- Druh dokumentu: účtenka, faktura, dopis, smlouva, poznámky atd.
- Skutečný objekt versus figurka/kresba/obrázek na předmětu.
- Známé osoby rodiny podle uživatelem označených referencí; vlastní oddělené
  identifikátory/štítky, nejisté přiřazení ověřit. Příbuzenství ani jména nehádat.
- Další vlastní kritéria podle dohody. Co v popisu chybí, může později
  vyžadovat nové prohlédnutí obrazu; kritéria dohodnout před celým průchodem.

Míla připravuje `~/Downloads/Reference_rodina/<jméno>/`:5–8 různorodých ostrých
snímků na osobu, pro archiv2–3 z dřívějšího období, případně celkem8–10.
Přibližný rok může být v názvu souboru. Reference zatím nejsou převzaté ani
rozpoznávání implementované/testované. Všechny reference, jména a případné
biometrické příznaky patří jen do soukromého úložiště, nikdy do Gitu.

## Dokončený úklid a pauza

30.11. po přesné globální větě smazáno37 testovacích souborů /26,9MiB:
syntetický index, testovací obrázky, dočasné kopie a HTML přehled. Zachovány
originály, uživatelské výsledky/schránka,12 skutečných popisů, reálný index,
model/runtime a účtenky. Úklid done, původní hledání paused; další placené
zpracování se po úklidu nespustilo. Do večera nic automaticky nespouštět.

## Večerní návrat [PRIPOMENOUT]

1. Otevřít handoff tohoto projektu, ověřit kredit a převzít rodinné reference.
2. Dohodnout konečné položky popisu a ověření známých osob na kontrolním vzorku.
3. Rozšířit pilot na jednorázový řízený průchod: průběh, odhad/spotřeba,
   stop/resume, cache, žádné opakování nejistých placených tahů; hotovou část
   umožnit hledat průběžně. Doplnit potřebné UI.
4. Samostatně vyřešit integraci pracovních commitů a autorizaci p+n.

## Technické převzetí

Pracovní větev `data/photo-search-poc-20261129`, HEAD4ce11623,3 místní commity:
d28bccd9 pilot (374 PASS), c979fd31 místní index (383 PASS),4ce11623 úklid
(388 PASS). Dosud nejsou začleněné do main. Main se mezitím vyvíjel; bez
vyhodnocení nevynucovat merge/rebase/push. Tato registrace projektu je
samostatný lokální krok, nevydává předchozí větev ani neaktivuje nový UI.

Zdroje ve větvi: app/photo_library_captions.py, app/photo_library_caption_index.py,
app/photo_library_vision.py, scripts/photo_library_caption_encoder.py,
scripts/photo_library_test_cleanup.py. Soukromé důkazy jsou i v hlavní kopii:
`data/private/photos_caption_pilot_20261129/completion.json`,
`data/private/photos_caption_index_20261129/completion.json`,
`data/private/photos_test_cleanup_20261130/completion.json`.
Důkaz založení projektu: `data/private/photo_library_project_20261130/completion.json`.

Uživatelský TXT: `~/Downloads/Knihovna_fotografii_stav_a_navazani_2026-11-30.txt`.
Původní technický popis: `memory/technical/photo_library.md`.

## Společné p+n 30.11.2026

Míla schválil publikaci všech hotových commitů; tři pracovní commity jsou
začleněné do společného main s Human–Adam. Finální stav určuje
private human_adam_permissions_release_20261130. Žádná fotografická úloha
se nespouští. Nové UI a celoknihovní generování zůstávají budoucí prací.

## Kontrola před popisováním, 6. 12. 2026

Vstup je Knihovna → Fotografie → Ke kontrole. Pilot se spustí z této záložky.
Vybere až 400 viditelných fotografií po dnech ze čtyř částí časové osy.
Místní průchod používá osm opakovaně použitelných míst pro náhledy a soukromou
SQLite pro zmenšené fotografie, příznaky obrazu a rozhodnutí. Náklady Terry
při třídění nevznikají. Podobnost i odhad kvality podléhají osobní kontrole.
U možné kopie lze porovnat místně dostupné originální soubory včetně pohybové
části a úprav. Shodné soubory mohou mít odlišné informace v knihovně.
Mazání vyžaduje označené verze a stávající jednorázové potvrzení v Cockpitu.
Přejímka na vlastním výběru a případné popisování ponechaných snímků jsou další kroky.

## Společný výběr ke smazání, 6. 12. 2026

Ve Fotografiích pod Ke kontrole zobrazuje volba Označené ke smazání uložená
označení ze všech skupin včetně dřívějších rozhodnutí. Z přehledu lze jednotlivý
snímek odebrat nebo otevřít potvrzení právě zobrazené dávky do 20 originálů.
Každá další dávka vyžaduje vlastní výslovný pokyn. Položky s probíhajícím nebo
nejistým výsledkem má přehled samostatně mimo dávku. Zůstává stávající nativní
pomocník a potvrzení systému na Macu.

## Navazující sady ke kontrole, 6. 12. 2026

Tlačítko **Dalších 400** připraví na Macu další dosud nezařazené fotografie
z katalogu použitého pro první sadu. Pozdější importy do tohoto výběru nevstupují.
Po vyčerpání katalogu se tlačítko skryje. Starší sady lze otevřít volbou
**Zobrazená sada**. Každý snímek dostane své místo jen v jedné sadě, při porovnání
lze zobrazit i podobný záběr z jiné sady. Označené originály mají společný
seznam a nadále vyžadují potvrzení mazání. Syntetická knihovna 805 položek
pokryla včetně poslední kratší sady 805 různých identifikátorů.

## Fronta mazání a obnova výběru, 6. 12. 2026

Rozpracovaná nativní operace má přednost před dalším výběrem. Čas ve frontě
se nezapočítává do časového limitu pro odpověď. Pomocník získá výlučný zámek,
znovu ověří dokončení téže žádosti a před přístupem k originálům musí získat
její jednorázový záznam zahájení. Čtecí ověření může shodnou původní žádost
uzavřít před zahájením získáním stejného záznamu. Při důkazu o zahájení nebo
pokusu zůstává standardní ověření skutečného výsledku ve Fotkách. Filtr vrácených
snímků je vázaný na původní identitu a verzi.
Po nasazení musí sestavení nativního pomocníka odpovídat zdroji Swift.

## 2026-12-09 — Stabilní stránka při třídění fotografií

Oprava je připravená v oddělené pracovní kopii. Skupiny se po smazání
přeskupí a pozice zůstane podle čísla stránky v dané sadě. Nová sada se
otevře na první stránce. Pokud původní stránka zanikne, otevře se poslední
dostupná stránka. Dříve uloženou pozici podle snímku lze načíst při prvním
přechodu na nový formát.

Regresní zkouška reprodukuje skok z první na 16. stránku po smazání
snímku a ověřuje zachování první stránky i návrat na uloženou stránku
při přepínání sad. Další krok je schválené vydání a ověření v Mint.

## 2026-12-14 10:26 CET — Obnova náhledů v původních sadách

Nedostupný náhled zůstává evidován se stejnou pozicí. Vlastní opakované
načtení má samostatnou úlohu pro zvolenou sadu. Čte aktuální soupis Fotek
kvůli změněným verzím a postupuje po původních pozicích jen mezi
nedostupnými. Hotové řádky v sadě a ukazatel poslední sady se zachovávají.
Po restartu se dočte účtenka stejného nativního požadavku. Další pokus přejde
jen dosud nedostupné položky.

Ověřený živý rozsah před obnovou je 390 snímků v sadách 13, 15, 18 a 19.
P+n vede registrovaná účtenka pracovního proudu project-photo-library.

## 2027-01-02 — Jedno kliknutí při třídění

V místní verzi je volba Smazat u skupiny i zobrazené dávky konečným
pokynem pro označené originály. Tlačítko ukazuje počet a iCloud. Samotné
označení lze dál změnit. Další dávka čeká na vlastní kliknutí.
Nadále platí limit 20, shoda verzí, kontrola nativní identity a zákaz
automatického opakování. macOS může zobrazit vlastní dotaz. Výsledky,
schránka i příkazy agenta dál vyžadují původní potvrzení. Místní ověření
použilo syntetická data. Nasazení Cockpitu a sestavení pomocníka čekají.
