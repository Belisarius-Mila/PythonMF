# Srovnání pracovních kopií — 1. prosince 2026

Míla zadal sjednocení a čistotu pracovního prostředí. Tato příprava neaktivuje
funkce pozastavených projektů a sama nepovoluje přepis jejich WIP.

## Ověřeno a připraveno

- Main byl čistý na e8e70741; GitHub přímo ověřený na7c9d1478.
- Human–Adam a Knihovna jsou čisté a synchronizované. Projektová evidence
  byla potvrzená přes ProjectWorkspaceRegistry.prepare; žádný nový modelový tah.
- Stálý Data:27 sledovaných změn a226 nesledovaných souborů;229 mají aktuální
  obsah main a247 jsou dohledatelné v jeho historii. Šest jedinečných dokumentů
  je zachováno včetně návrhu animace MMTX z18.11. a pokynu tehdy práci pozastavit.
  Nejde o nový souhlas k animaci ani placenému generování.
- Starý supervisor:15 pracovních a15 připravených verzí archivovaných,
  všechny pracovní obsahy jsou již v historii main.
- Interiérový adaptér: původní větev e0a0e8c5 obsahuje jeden nezačleněný commit;
  ověřený Git bundle a původní větev zůstávají. Funkce se do main neslučuje.

- Dvě historické varianty bodu1 Human–Adam e65927be/0d96378f jsou vědomě
  archivované, jejich původní reference a ověřený společný bundle zůstávají.
  Podle kanonického handoffu se již vydaná varianta znovu nezačleňuje.

## Konkrétní dokončení po potvrzení

1. Znovu ověřit zdroj, hlavy/větve, celý inventář, indexy, archiv a nečinnost.
   Otevřený stálý Data vyžaduje Mílovo potvrzení, že v něm nic nepracuje;
   nové procesy nebo jiné otevřené soubory operaci zastaví.
2. V Data a starém supervisoru vrátit archivované sledované/index verze
   na jejich původní HEAD běžným git restore. V Data odstranit pouze226
   přesně archivovaných nesledovaných souborů; žádné adresáře se nemažou.
3. Tyto dvě kopie a čistou kopii poslední opravy Human–Adam posunout běžným
   fast-forwardem na ověřený main. Soukromá ignorovaná data zůstávají v místě.
4. Čistou kopii interiérového adaptéru přepnout na odpojený aktuální main;
   původní nezačleněná větev a ověřený bundle se zachovají.
5. Ověřit čistotu všech kopií, archive/reference a profily. Odeslání výsledného
   dokumentačního balíčku na GitHub vyžaduje výslovný souhlas; nasazení není
   součástí tohoto srovnání.

Žádný reset --hard, force, mazání větví/pracovních kopií, automatické stash,
slučování nehotové funkce, změny rolí, služeb nebo originálů médií.

## Obnova a přesný důkaz

Soukromá autorita: data/private/repo_alignment_20261201/completion.json.
Manifesty data-preserved.json a supervisor-preserved.json obsahují úplné
pracovní i připravené verze, kopii indexu a oba binární patche. Ověřené
obsahové objekty v objects/ mají SHA256, cesty a původní filesystem metadata.
Celkový pracovní obsah přibližně16,4MB plus indexy; žádné soukromé obsahy,
patche ani jednotlivé souborové hashe nejsou v Gitu. Pro interiér je navíc
interior-adapter.bundle s ověřeným předpokladem v kanonické historii.
Skutečný průběh, dokončení a případná attention mají vlastní jednorázovou
účtenku; nejistá operace se automaticky neopakuje.


## 2026-12-01 09:47 CET — Ověřený výsledek

Míla potvrdil globální brzdu a nečinnost Data. Operace v2 provedena právě
jednou a skončila completed. Všechny čtyři cíle čisté na02be81f8; nezávislá
kontrola všech7 checkoutů/klonů potvrdila shodné HEAD a nulový pracovní stav.
Data:253 archivovaných pracovních položek a index;226 nesledovaných souborů
po ověření odstraněných. Supervisor:15 pracovních/15 index verzí zachovaných.
Tři archivované větve a všechny další reference kromě tří schválených
fast-forwardů beze změny. Interiérový checkout má odpojený HEAD, původní
neintegrovaná větev zůstává na e0a0e8c5. Soukromá ignorovaná data zůstala.
Závěrečná dokumentace může mít nový vlastní head; přesný konečný commit,
kontroly a zarovnání má completion.json. Push ani nasazení nebyly provedené.
