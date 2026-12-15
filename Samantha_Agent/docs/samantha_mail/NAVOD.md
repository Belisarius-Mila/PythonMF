# Pošta Samanthy v Cockpitu · návod pro Mílu

## Co je připravené

Příjem Gmailu byl připojen a vyzkoušen na Macu. Pokud už panel ukazuje připojenou schránku, přeskoč nastavení Googlu. Nové filtry a místní koncepty mají vlastní vydání. Čerstvá instalace začíná vypnutá. Adresa a volitelný podpis jsou v soukromém souboru `account.json` mimo Git.

## Doručené a koncepty po nasazení P2

1. Na Macu otevři **Servis → Pošta Samanthy** a odemkni panel postupem níže. Hledání prochází jméno, adresu a předmět v načteném seznamu. Funguje i bez diakritiky. Filtr rozepsaných zpráv nebo přání zrušíš přes **Zrušit filtr**.
2. Otevři zprávu a zvol **Rozepsat odpověď**. U staršího záznamu si panel při prvním otevření doplní identifikátor vlákna z metadat. Jestli chybí, zkontroluj připojení. V režimu pouze metadata se text zprávy nestahuje.
3. Ručně můžeš psát i bez určeného příjemce. Pokud znáš adresu z nezávislého zdroje, vyplň ji a potvrď **Spárovat adresu**. Párování platí jen v tomto panelu. Jméno ani adresa v e-mailu samy nepotvrzují totožnost. U konfliktu hlaviček, automatických zpráv nebo vlastní adresy se příjemce nevyplní.
4. Pro spárovanou adresu zvol šablonu a **Navrhnout odpověď**. Text můžeš libovolně změnit nebo zavřít bez uložení. Tlačítko pracuje místně bez modelu. **Označit jako přání pro Sami** přidá místní značku a zpřístupní šablonu poděkování za přání. Datum je pouze vodítko. Do rodinného kalendáře se nepřenáší žádný obsah.
5. Zvol **Uložit koncept**. Před zamčením zkontroluj uloženou verzi. Panel při zamčení zahodí neuložené úpravy. V nabídce **Rozepsané** můžeš pokračovat nebo koncept smazat. Starší verze nepřepíše novější. Limit je 2 000 znaků. Koncept zůstane zašifrovaný na Macu nejdéle sedm dní od posledního uložení a jen po dobu přítomnosti zprávy v místním seznamu. Vyčištění nebo odpojení odstraní i koncepty a značky. Samostatný klíč spravuje Klíčenka. Do Gmailu se nic neukládá ani neodesílá.

## Jak otevřít demo po nasazení

1. Na Macu otevři [místní Cockpit](http://127.0.0.1:8770/) a vyber **Servis → Pošta Samanthy**. Přímá adresa je [místní panel](http://127.0.0.1:8770/samantha-mail). Přístup přes telefon a síťovou proxy je zablokovaný.
2. V soukromém terminálu ve složce Samantha_Agent spusť `.venv/bin/python -m app.samantha_mail`. Vlož kód do panelu. Kód platí jednou a dvě minuty. Nekopíruj ho do chatu. Nové odemčení zneplatní starou relaci. Přístup má ten, kdo ovládá tvůj terminál nebo již odemčenou kartu.
3. Zvol **Vyzkoušet demo**. Zkontroluj nápis DEMO a šest zpráv. První Eva je v ukázce spárovaná, druhá se stejným jménem nikoli. Vyzkoušej upravené poděkování a opětovné otevření uloženého konceptu. Demo drží poznámky jen v paměti do vypnutí nebo restartu.
4. **Vypnout** ukončí režim. Před předáním počítače klikni na **Zamknout** a zavři kartu. Po 15 minutách se panel zamkne sám.

## Co musíš udělat u Googlu

1. V [Google Cloud Console](https://console.cloud.google.com/) vyber vlastní oddělený projekt pro tuto schránku. V **APIs & Services → Library** povol **Gmail API**. Nezapínej placené služby ani neměň publikační stav. Pokud konzole požaduje platbu, zastav se.
2. V [Google Auth platform](https://developers.google.com/workspace/guides/configure-oauth-consent) nastav Branding. Pro osobní účet v režimu External / Testing přidej přes **Audience → Test users → Add users** pouze adresu Samanthy. V Data Access nastav jen `https://www.googleapis.com/auth/gmail.readonly`. Toto [oprávnění](https://developers.google.com/workspace/gmail/api/auth/scopes) dovoluje čtení celé schránky. Pohled na doručené omezuje aplikace.
3. V **Clients → Create Client → Desktop app** vytvoř klienta podle [návodu Googlu](https://developers.google.com/workspace/gmail/api/quickstart/python). Stáhni JSON přímo na Mac. Ve Finderu použij ⇧⌘G a zadej `~/Library/Application Support/SamanthaMail/`. Do této připravené soukromé složky ulož soubor jako `desktop.json`. Nepřepisuj existujícího klienta. Soubor ani jeho obsah neposílej do chatu, gitu či sdílené složky.
4. Přístup k souboru omez v Terminálu příkazem `chmod 600 "$HOME/Library/Application Support/SamanthaMail/desktop.json"`.
5. Po nasazení a odemčení přejdi přes **Nastavit Gmail → Připojit Gmail**. V systémovém prohlížeči na témže Macu vyber výhradně Samanthu. Odsouhlas jen čtení. Pokud se účet nebo oprávnění liší, nepokračuj. Návrat má limit tři minuty. Aplikace ověří [skutečný profil](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users/getProfile) ještě před uložením obnovovacího tokenu a před načtením zpráv.
6. Zvol **Obnovit**. Automatická obnova běží přibližně po pěti minutách, jen při aktivním spojení a běžícím Cockpitu. Po probuzení se provede jedna obnova. Tlačítko **Načíst starší** požádá o další stránku. Zobrazený čas odpovídá poslednímu dokončenému čtení v pražském čase. Offline zůstane místní seznam.

V režimu External / Testing pro toto oprávnění [obnovovací token po sedmi dnech vyprší](https://developers.google.com/identity/protocols/oauth2#expiration). Po výzvě účet znovu připoj. Při zamčené Klíčence ji odemkni na Macu a ručně opakuj akci. Trvalý provoz vyžaduje samostatné posouzení režimu, podmínek Googlu a případné ceny.

## Soukromí a vypnutí

- Ve výchozím nastavení jsou zapnutá **pouze metadata**. Pod **Soukromí a místní data** můžeš povolit náhled na vyžádání. Při otevření se přenese malá zpráva včetně případných vložených dat. Přílohy zvlášť nestahujeme ani neotvíráme. Uvidíš jen bezpečný text a dostupné názvy příloh. U zpráv s odhadem přes 2 MB nebo neznámou velikostí použij ručně Gmail. Seznam odhaduje možnou přílohu z hlaviček.
- Otevření nemění příznak přečtení. Párování je pouze ruční. Upozornění „Nové“ je místní značka bez vnější notifikace.
- **Pozastavit** zastaví další čtení a zachová seznam. **Pokračovat** obnovy povolí. **Vyčistit místní seznam** vyprázdní index a pozastaví čtení. Po obnovení se může seznam sestavit znovu.
- **Vypnout** zastaví činnost a skryje data. Pro návrat ke spojení vyber **Nastavit Gmail → Pokračovat**. **Zamknout** zamkne pouze kartu, běžící obnovy pokračují.
- Pro úplné odpojení v režimu Gmail zvol **Odpojit Gmail**, potvrď odstranění místního seznamu a tokenu a pak **Vypnout**. Pokud je Klíčenka zamčená, odemkni ji a dokonči odpojení. Účet, zprávy na serveru a ostatní integrace zůstanou beze změny. Volitelné [odvolání u Googlu](https://myaccount.google.com/connections) může zasáhnout i další oprávnění téhož projektu.
- Soukromý index má nejvýše 100 položek za posledních 30 dnů, bez trvalých těl a příloh. Audit uchovává nejvýše 200 událostí do sedmi dnů. Úklid běží při provozu Cockpitu, po odstávce se prošlá data při prvním načtení skryjí a při další kontrole odstraní. Konfigurace zůstane mimo Git.

## Živá přejímka po souhlasu

Z jiné vlastní schránky pošli ručně do schránky Samanthy test s dnešním časem a diakritikou. Dvakrát obnov panel a ověř jedinou kopii i nezměněný stav přečtení v Gmailu. Zopakuj se zprávou během uspání Macu a po návratu z výpadku sítě. Po restartu a osmý den zkontroluj poslední úspěch nebo výzvu k souhlasu. U druhého prohlížeče ověř zamčenou kartu bez seznamu a počtu. Žádné skutečné odeslání ze Samanthy v P1 neexistuje.
