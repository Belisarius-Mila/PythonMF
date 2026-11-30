# Vocabulary IT — soukromá La Frase éclair

Samostatná bezplatná služba na stávajícím zapnutém Macu a vlastním Tailscale.
Vývoj151 vět je uzavřený v2fa72748; Míla30.11. schválil p+n a nasazení.
Systémová aktivace vyžaduje konkrétní zmrazený plán a přesnou větu podle
global_safety_brake.md, stejně jako dosavadní Francouzština Jana.

## Registrované operace

- vocabulary_it_tailnet_prepare → app.vocabulary_it_tailnet.PrivateGame.prepare
  připraví pouze nový privátní export a plán. Vyžaduje přesný čistý main.
- vocabulary_it_tailnet_status → PrivateGame.status čte původní účtenku,
  vlastnictví LaunchAgentu, proces, síť a health; nic nespouští.
- vocabulary_it_tailnet_activate → PrivateGame.activate vyžaduje přesný request,
  digest a globální větu. Před změnou znovu ověří zdroj, manifest, síť a vlastníka.
- vocabulary_it_tailnet_verify → PrivateGame.verify pouze ověří původní nejistou
  aktivaci; nikdy neopakuje bootstrap ani Serve.

Privátní namespace data/private/vocabulary-it-tailnet, Label
com.samantha.vocabulary-it, HTTPS8444→http://127.0.0.1:8794. Tailscale hostname
zůstává pouze v soukromém plánu, nikoli v Gitu. Vlastní SQLite rooms.sqlite3,
nový per-user LaunchAgent; FR8443/8792, Cockpit443/8770 i Camino zůstávají
přesně zachované. Žádný Funnel, grant, účet, platba ani změna jiného plistu.
Každé aktualizaci předchází konzistentní záloha vlastní existující databáze.
Změněný IT katalog vyžaduje samostatnou migraci; nepřeznačuje se automaticky.

## Zmrazený export

vocabulary_it_hosting.prepare_release exportuje jen commitnutý IT klient,
IT veřejné katalogy/média, italský launcher a společný herní engine.
Do odděleného private/vocabulary-it-eclair přidá hashově ověřený prepared-v2
včetně české vrstvy. Manifest váže všechny soubory a je připnutý v plánu.
Žádné .git, .env, databáze, osobní výběry ani jiné aplikace se neexportují.
Kopie se spouští pod python -I -B, výhradně na loopbacku, s přesným --public-origin.

## Vstup z Cockpitu

Registrovaný živý status připojí k původní veřejné adrese Vocabulary IT jen
fragment onlineOrigin. Osobní A–D/Jen obtížná zůstávají na původním původu.
Klient přijme pouze přesný HTTPS *.ts.net:8444 původ a uloží jej do vlastního
sessionStorage klíče. Neprovádí cross-origin API fetch ani import osobních dat.
Kliknutí otevře soukromou herní stránku. Bez živé služby Cockpit adresu nemění.
Samostatné Pages p+n backend neaktivuje; podpůrný Cockpit má vlastní registrované
p+n nad stejným zmrazeným SHA. Potom se předloží konkrétní plán služby.

## Ověření a dokončení

Syntetické lifecycle kontroly chrání přesnou větu, plány, změnu zdroje/sítě,
cizí label/plist/port, Funnel, idempotenci, nejistý bootstrap a ztracenou
odpověď bez opakování. Reálný izolovaný export spouští hotový korpus151 vět
pod -I -B se zvoleným HTTPS Host; po ukončení musí manifest stále přesně sedět. Klientské testy chrání soukromý původ a původní
uživatelské volby. Přesný výsledek vydání, SHA a plán:
data/private/vocabulary_it_eclair_release_20261130/completion.json.

Po potvrzené aktivaci ověřit vlastnictví/health, zachování všech původních
rout, přesné klientské soubory a MP3 Range206, sólo i dva nezávislé HTTPS hráče,
české ended před celým časem, skóre2:2 a další kolo. Fyzická Mac/iPhone a
akustická přejímka nejsou nahrazené HTTP/JS důkazem.
