# TVBCP: UcitelFrancouzstiny

Pracovni proud: `project-ucitel-francouzstiny`
Typ: `Project`
Rezim: `active`
Priorita: `1`

## Cil a hranice

Soukromá webová výuka francouzštiny pro Janu v Cockpitu. Schválené rozložení:
chat vlevo, velká tabule a rozbor uprostřed, sbalitelná gramatika vpravo.
Existující slovník Jany se pouze čte, pokrok má vlastní soukromou databázi.
Učitel nemá vývojové oprávnění. Míla výslovně zadal založení tohoto TVBCP.
Projektová paměť: `projects/ucitel_francouzstiny.md`.
Kanonický handoff: `handoffs/workstreams/project-ucitel-francouzstiny.md`.

## Milniky

| Krok | Stav |
| --- | --- |
| Schválený layout a založení proudu, MD, TVBCP | Místně připravené |
| Základ tabule, konečná cvičení, slovník, historie a obnova | Místně implementované |
| Živá Terra bez vývoje, volná analýza, diktování | Následující fáze, neaktivní |
| Push, nasazení a fyzická přejímka | Čeká na samostatný krok |

## Chronologicke zaznamy

## 2026-12-02 12:39 CET — První funkční základ

### Hotovo

Jana má připravenou učebnu se společným stavem tabule, rozboru a gramatiky,
čtyřmi okruhy a soukromou historií. Souhrn pokroku zahrnuje i dovednosti
mimo stovku nejbližších položek. Poslech vzoru se započítává jako pomoc. Odpovědi s nápovědou se odlišují od
samostatných; neshoda volné varianty se neoznačuje jako prokázaná chyba.
Lze navázat po výpadku bez druhého odeslání. Projekt má vlastní proud a
kanonické dokumenty. Běžící Cockpit nebyl změněn.

### Rozhodnutí

Míla schválil rozložení a první vývoj základu i založení projektu a TVBCP.
Pro základ byl navržen užší rozsah bez aktivace nové modelové role: průvodce
je přiznaně připravený program, nikoli napodobený živý chat s Terrou.
Budoucí učitel zůstává oddělený od vývojového profilu Human–Adam.

### Další krok

Prohlédnout základ a vymezit připojení živé Terry bez vývojových nástrojů.

### Navrhované další kroky

- Vlastní omezená role Terry, cenové a kompatibilitní ověření.
- Hlasová odpověď s revizí přepisu a následným vědomým potvrzením.
- Samostatné nasazení a fyzická přejímka Macu, poslechu a obnovy.

### Technický důkaz

20 cílených Python testů včetně 8 Node scénářů, skutečné HTTP routy a
všechny čtyři okruhy nad existujícím katalogem prošly. Konečnou programovou
bránu, přesné vstupy a commit eviduje soukromá
`data/private/ucitel_francouzstiny_phase1_20261202/completion.json`.
Fyzická přejímka a nové p+n nejsou tímto důkazem nahrazené.

## 2026-12-02 13:31 CET — Povolené p+n zastavené na publikační bráně

### Hotovo

Ověřený základ je začleněný do mainu bez merge commitu. Nový projekt je
připravený k prvnímu nasazení, ale běžící Cockpit ho ještě nezná. Předání
přes existující společný proud Cockpit se zastavilo před nasazením.

### Rozhodnutí

Míla samostatně povolil p+n. Nový proud nelze zvolit ve starém katalogu,
proto první registraci převzal existující publisher společného Cockpitu.
Odmítnutý původní pokus se neopakuje; pro jednorázový restart Adamem a
následné nové p+n je vyžádaný výslovný souhlas.

### Další krok

Vyčkat na souhlas s registrovaným restartem pro načtení ověřeného validatoru
a s novým p+n přes Lunu. Zatím nic neopakovat.

### Navrhované další kroky

- Po skutečném vydání ověřit nový proud, HTTP učebny a fyzickou Mac přejímku.
- Živá Terra a diktování zůstávají další fází.

### Technický důkaz

2210 PASS, přesná podepsaná účtenka ověřená i nad čistým mainem `e47fd054`.
Úloha `2acd1174ab598bd4583bfb49d41f38fc`: attention, push uncertain,
deploy not_started. GitHub audit po výsledku stále `14fcb8fe`, dva místní
commity. Vykonavatel `release_executor` použil schválenou `gpt-6.1-terra/high`.
Detail zůstává private ucitel_francouzstiny_phase1_20261202/completion.json.
