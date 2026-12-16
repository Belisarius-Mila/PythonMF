(function (root) {
  "use strict";
  const KEY = "samantha-book-inventory-pending-v1";
  const LOCATION_KEY = "samantha-book-inventory-location-v1";
  const DEFAULT_LOCATION = "půda";
  function normalizeISBN(value) {
    let code = String(value || "").replace(/^\s*ISBN(?:-1[03])?\s*:?/i, "").replace(/[^0-9xX]/g, "").toUpperCase();
    if (/^[0-9]{9}[0-9X]$/.test(code)) {
      if ([...code].reduce((sum, x, i) => sum + (10 - i) * (x === "X" ? 10 : Number(x)), 0) % 11) throw Error("Neplatné ISBN.");
      code = "978" + code.slice(0, 9);
      code += String((10 - [...code].reduce((sum, x, i) => sum + Number(x) * (i % 2 ? 3 : 1), 0) % 10) % 10);
    }
    if (!/^(978|979)[0-9]{10}$/.test(code) || [...code].reduce((sum, x, i) => sum + Number(x) * (i % 2 ? 3 : 1), 0) % 10) throw Error("Zadej platné knižní ISBN-10 nebo ISBN-13.");
    return code;
  }
  function safeCover(value) { return /^https:\/\/covers\.openlibrary\.org\/b\/isbn\/(978|979)[0-9]{10}-S\.jpg\?default=false$/.test(value || ""); }
  function coverSources(value) {
    if (!safeCover(value)) return [];
    let isbn;
    try { isbn = normalizeISBN(value.match(/\/isbn\/([0-9]+)-S\.jpg/)[1]); }
    catch (_) { return []; }
    return [
      {url: "https://cache3.obalkyknih.cz/api/cover?multi=" + encodeURIComponent(JSON.stringify({isbn})) + "&type=medium&keywords=" + isbn,
        backlink: "https://www.obalkyknih.cz/view?isbn=" + isbn, label: "Náhled z Obálkyknih.cz (online)", referrerPolicy: "origin"},
      {url: value, backlink: "https://openlibrary.org/isbn/" + isbn, label: "Náhled z Open Library", referrerPolicy: "no-referrer"}
    ];
  }
  const coverBindings = new WeakMap();
  function bindCover(image, value, {link = null, note = null, timeoutMs = 5000} = {}) {
    const previous = coverBindings.get(image); if (previous) previous.cancel();
    const state = {attempt: 0, index: 0, timer: null, done: false};
    const sources = coverSources(value).filter(source => link || source.referrerPolicy !== "origin");
    const clearTimer = () => { if (state.timer !== null) root.clearTimeout(state.timer); state.timer = null; };
    const reset = () => {
      image.hidden = true; image.onload = null; image.onerror = null; image.removeAttribute("src");
      if (link) { link.hidden = true; link.removeAttribute("href"); link.removeAttribute("aria-label"); }
    };
    state.cancel = () => {
      clearTimer();
      if (coverBindings.get(image) === state) { coverBindings.delete(image); reset(); }
    };
    coverBindings.set(image, state);
    function next() {
      if (coverBindings.get(image) !== state) return;
      clearTimer(); reset(); state.done = false;
      const token = ++state.attempt, source = sources[state.index++];
      if (!source) { if (note) note.textContent = "Bez obálky"; return; }
      // Lazy images need a visible layout box before the browser starts their request.
      if (image.loading === "lazy") { image.hidden = false; if (link) link.hidden = false; }
      const current = () => coverBindings.get(image) === state && state.attempt === token && !state.done;
      image.onload = () => {
        if (!current()) return;
        if (image.naturalWidth <= 1 || image.naturalHeight <= 1) { next(); return; }
        clearTimer(); state.done = true; image.onload = null; image.onerror = null; image.hidden = false;
        if (link) {
          link.href = source.backlink; link.target = "_blank"; link.rel = "noopener noreferrer";
          link.setAttribute("aria-label", source.label + " — otevřít zdroj"); link.hidden = false;
        }
        if (note) note.textContent = source.label;
      };
      image.onerror = () => { if (current()) next(); };
      image.referrerPolicy = source.referrerPolicy;
      if (note) note.textContent = "Načítám obálku…";
      if (timeoutMs > 0) state.timer = root.setTimeout(() => { if (current()) next(); }, timeoutMs);
      image.src = source.url;
    }
    next();
    return state.cancel;
  }
  class PendingWrite {
    constructor(storage, send, read, uuid) { this.storage = storage; this.send = send; this.read = read; this.uuid = uuid; this.busy = false; }
    pending() { const s = this.storage.getItem(KEY); return s ? JSON.parse(s) : null; }
    async save(kind, fields) {
      if (this.busy) return {ok: false, state: "busy"};
      this.busy = true;
      try {
        let request = this.pending();
        if (!request) {
          request = {kind, payload: {...fields, request_id: this.uuid()}};
          this.storage.setItem(KEY, JSON.stringify(request));
          if (!this.pending()) throw Error("Identitu zápisu se nepodařilo uchovat.");
        }
        const result = await this.send(request.kind, request.payload);
        if ((result.ok && result.state === "done") || result.state === "duplicate" || result.accepted === false) this.storage.removeItem(KEY);
        return result;
      } finally { this.busy = false; }
    }
    async recover() {
      const p = this.pending();
      if (!p) return {ok: true, state: "idle"};
      const result = await this.read(p.payload.request_id);
      if (result.ok && result.state === "done") this.storage.removeItem(KEY);
      return result;
    }
  }
  class Camera {
    constructor(media, video, decode, found, error) { Object.assign(this, {media, video, decode, found, error}); this.token = 0; this.stream = null; this.timer = null; }
    stop() {
      this.token++;
      clearTimeout(this.timer);
      if (this.stream) this.stream.getTracks().forEach(t => t.stop());
      this.stream = null; this.video.srcObject = null;
    }
    async start(prepare) {
      this.stop(); const token = this.token;
      try {
        const stream = await this.media.getUserMedia({video: {facingMode: {ideal: "environment"}, width: {ideal: 1280}}, audio: false});
        if (this.token !== token) { stream.getTracks().forEach(t => t.stop()); return; }
        this.stream = stream; this.video.srcObject = stream;
        this.video.muted = true; this.video.playsInline = true;
        await this.video.play();
        if (this.token !== token) return;
        if (prepare) await prepare();
        if (this.token !== token) return;
        const tick = async () => {
          if (this.token !== token) return;
          try {
            const code = await this.decode(this.video);
            if (this.token !== token) return;
            if (code) { this.stop(); this.found(code); return; }
          } catch (_) { /* A frame without a readable ISBN is ordinary. */ }
          if (this.token === token) this.timer = setTimeout(tick, 250);
        };
        if (this.token === token) tick();
      } catch (error) { if (this.token === token) { this.stop(); this.error(error); } }
    }
  }
  let decoderPromise;
  function decoder() {
    if (!decoderPromise) decoderPromise = new Promise((resolve, reject) => {
      const s = document.createElement("script"); s.src = "/assets/book-scanner/3.1.6/reader.js";
      let finished = false;
      const finish = (error, api) => {
        if (finished) return;
        finished = true; clearTimeout(timeout); s.onload = null; s.onerror = null;
        if (error) {
          s.remove(); const failure = Error("Čtečku se nepodařilo připravit. Zkus to znovu, vyber fotografii kódu nebo zadej ISBN ručně.");
          failure.name = "BookScannerError"; reject(failure);
        } else resolve(api);
      };
      const timeout = setTimeout(() => finish(Error("timeout")), 15000);
      s.onload = async () => {
        try {
          const api = root.ZXingWASM;
          if (!api || typeof api.prepareZXingModule !== "function") throw Error("reader unavailable");
          await api.prepareZXingModule({overrides: {locateFile: () => "/assets/book-scanner/3.1.6/zxing_reader.wasm"}, fireImmediately: true});
          finish(null, api);
        } catch (error) { finish(error); }
      };
      s.onerror = () => finish(Error("reader unavailable"));
      document.head.append(s);
    }).catch(error => { decoderPromise = null; throw error; });
    return decoderPromise;
  }
  async function decodeImage(source) {
    const api = await decoder();
    const width = source.videoWidth || source.width, height = source.videoHeight || source.height;
    if (!width || !height) return "";
    const scale = Math.min(1, 1400 / width, 1400 / height);
    const canvas = document.createElement("canvas"); canvas.width = Math.round(width * scale); canvas.height = Math.round(height * scale);
    const ctx = canvas.getContext("2d", {willReadFrequently: true}); ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
    const codes = await api.readBarcodes(ctx.getImageData(0, 0, canvas.width, canvas.height), {formats: ["EAN13", "ISBN"], tryHarder: true, maxNumberOfSymbols: 4});
    for (const code of codes) { try { return normalizeISBN(code.text); } catch (_) { /* Ignore non-book codes. */ } }
    return "";
  }
  async function request(url, payload) {
    const controller = new AbortController(); const timeout = setTimeout(() => controller.abort(), 30000);
    try {
      const r = await root.fetch(url, {method: payload ? "POST" : "GET", signal: controller.signal, cache: "no-store",
        headers: payload ? {"Content-Type": "application/json"} : {}, body: payload ? JSON.stringify(payload) : undefined});
      const data = await r.json(); if (!r.ok && data.ok !== false) throw Error("Neověřená odpověď knihovny."); return data;
    } finally { clearTimeout(timeout); }
  }
  function boot(doc) {
    const el = id => doc.getElementById(id);
    const panel = el("quickBookPanel"); if (!panel) return null;
    const status = el("quickBookStatus"), isbn = el("quickBookISBN"), title = el("quickBookTitle"), author = el("quickBookAuthor"), year = el("quickBookYear");
    const subject = el("quickBookSubject"), classificationNote = el("quickBookClassification");
    const group = el("quickBookGroup");
    let manualSubjectsTouched = false;
    let manualGroupsTouched = false;
    root.LibraryBookFacets.fillSubjects(subject, [], doc);
    let classification = null;
    const describe = value => root.LibraryBookFacets.describe(value, manualSubjectsTouched ? root.LibraryBookFacets.selectedSubjects(subject) : null,
      manualGroupsTouched ? root.LibraryBookFacets.manualGroupEntries(root.LibraryBookFacets.selectedGroups(group)) : null);
    function refreshGroups() {
      const selected = manualGroupsTouched ? root.LibraryBookFacets.selectedGroups(group) : (classification && classification.groups || []).map(entry => entry.code);
      root.LibraryBookFacets.fillGroups(group, root.LibraryBookFacets.selectedSubjects(subject), selected, classification && classification.groups, doc);
      classificationNote.textContent = describe(classification);
    }
    const open = el("quickBookOpen"), save = el("quickBookSave"), scan = el("quickBookScan"), video = el("quickBookVideo");
    const image = el("quickBookCover"), coverLink = el("quickBookCoverLink"), coverNote = el("quickBookCoverNote"), duplicate = el("quickBookDuplicate");
    let generation = 0, edits = 0, additional = false, available = false, rows = [], listGeneration = 0, opened = false, completed = false, startingCamera = false;
    const notice = text => { status.textContent = text; };
    let ledger;
    try { ledger = new PendingWrite(root.localStorage, (kind, payload) => request(kind === "locations" ? "/api/library/books/locations" : "/api/library/book/quick", payload),
      id => request("/api/library/book/quick-status?request_id=" + encodeURIComponent(id)), () => root.crypto.randomUUID()); ledger.pending(); }
    catch (_) { notice("Úložiště pro bezpečné potvrzení není dostupné. Povol ukládání dat této stránky."); }
    const pending = () => { try { return ledger && ledger.pending(); } catch (_) { return true; } };
    const bookLocation = el("quickBookLocation");
    let preferredLocation = DEFAULT_LOCATION;
    let locations = [DEFAULT_LOCATION];
    try { preferredLocation = root.localStorage.getItem(LOCATION_KEY) || DEFAULT_LOCATION; }
    catch (_) { /* Keep the choice in this form when storage is unavailable. */ }
    function showLocation(p) {
      // A pending save owns its value, even after a reload or a change in another tab.
      if (p && p.kind === "create" && p.payload) bookLocation.value = p.payload.book_location || "";
      else if (!completed) bookLocation.value = locations.includes(preferredLocation) ? preferredLocation : DEFAULT_LOCATION;
    }
    function setLocations(values) {
      const previous = bookLocation.value;
      locations = values;
      bookLocation.replaceChildren();
      for (const value of values) {
        const option = doc.createElement("option");
        option.value = value; option.textContent = value; bookLocation.append(option);
      }
      if (completed) bookLocation.value = previous;
      else showLocation(pending());
    }
    setLocations(locations);
    bookLocation.addEventListener("change", () => {
      preferredLocation = bookLocation.value;
      try { root.localStorage.setItem(LOCATION_KEY, preferredLocation); }
      catch (_) { notice("Umístění si zapamatuji jen do zavření stránky."); }
    });
    function controls() {
      const p = pending(), busy = ledger && ledger.busy;
      showLocation(p);
      [isbn, title, author, year, subject, group, bookLocation, scan, el("quickBookLookup"), el("quickBookImage"), el("quickBookLocationsOpen"), el("quickBookAdditional")].forEach(x => { x.disabled = !!p || !!busy || !ledger || completed; });
      scan.disabled = scan.disabled || startingCamera; scan.textContent = startingCamera ? "Otevírám kameru…" : "Skenovat kamerou";
      save.disabled = !!busy || !ledger || completed; save.textContent = p ? "Dokončit původní zápis" : "Uložit do knihovny";
      el("quickBookRecover").hidden = !p; el("quickBookNext").hidden = !!p || !el("quickBookNext").dataset.ready;
      el("quickBookLocationsSave").disabled = !!p || !!busy;
    }
    function setCover(url) {
      bindCover(image, url, {link: coverLink, note: coverNote});
    }
    const camera = new Camera(root.navigator.mediaDevices, video, decodeImage, code => { isbn.value = code; changedISBN(); lookup(); },
      error => {
        stop();
        if (error && error.name === "BookScannerError") notice(error.message);
        else if (error && error.name === "NotAllowedError") notice("Kamera nemá povolení. V nastavení této stránky povol kameru a zkus to znovu. Můžeš také vybrat fotografii kódu nebo zadat ISBN ručně.");
        else if (error && error.name === "NotFoundError") notice("Na tomto zařízení nebyla nalezena kamera. Vyber fotografii kódu nebo zadej ISBN ručně.");
        else notice("Kameru se nepodařilo otevřít. Zavři ji v ostatních aplikacích a zkus to znovu, nebo vyber fotografii kódu či zadej ISBN ručně.");
      });
    function stop() { camera.stop(); startingCamera = false; video.hidden = true; el("quickBookStop").hidden = true; controls(); }
    function close() { opened = false; generation++; listGeneration++; stop(); panel.hidden = true; open.setAttribute("aria-expanded", "false"); }
    function changedISBN() { stop(); generation++; additional = false; completed = false; duplicate.replaceChildren(); title.value = ""; author.value = ""; year.value = ""; manualSubjectsTouched = false; manualGroupsTouched = false; root.LibraryBookFacets.fillSubjects(subject, [], doc); classification = null; refreshGroups(); setCover(""); el("quickBookAdditional").hidden = true; controls(); }
    async function lookup() {
      if (pending()) return;
      stop(); let code;
      try { code = normalizeISBN(isbn.value); } catch (e) { notice(e.message); return; }
      isbn.value = code; const token = ++generation, edit = edits;
      notice("Hledám knihu podle ISBN…");
      try {
        const data = await request("/api/library/book/quick-lookup?isbn=" + encodeURIComponent(code));
        if (token !== generation || !opened) return;
        if (!data.ok) { notice(data.message || "Knihu nelze dohledat."); return; }
        if (edits !== edit) { notice("Náhled přišel po tvé úpravě; ruční údaje zůstaly zachované."); return; }
        const b = data.book || {}; title.value = b.title || ""; author.value = b.author || ""; year.value = b.publication_year || ""; setCover(b.cover_url);
        classification = b.book_classification || null;
        if (!manualSubjectsTouched) root.LibraryBookFacets.fillSubjects(subject, classification ? classification.subjects : [], doc);
        refreshGroups();
        notice(data.found ? "Zkontroluj knihu i umístění a ulož ji." : data.message); title.focus();
      } catch (_) { if (token === generation && opened) notice("Katalog neodpověděl. Doplň název a knihu ulož ručně."); }
    }
    function complete(data, kind) {
      if (!data.ok || data.state !== "done") return false;
      if (kind === "locations") {
        notice("Umístění vybraných knih bylo uloženo.");
      } else {
        const savedLocation = data.item && data.item.book_location;
        bookLocation.value = savedLocation || "";
        notice(savedLocation ? `Kniha uložena · ${savedLocation}` : "Kniha je uložená bez umístění.");
        completed = true; el("quickBookNext").dataset.ready = "1"; el("quickBookNext").hidden = false;
      }
      if (kind !== "locations" && data.item) {
        if (data.item.book_cover_attachment_id) {
          setCover("");
          image.src = "/api/library/attachment?id=" + encodeURIComponent(data.item.id) + "&attachment_id=" + encodeURIComponent(data.item.book_cover_attachment_id) + "&variant=thumb";
          image.referrerPolicy = "no-referrer"; image.hidden = false; coverLink.hidden = false;
          image.onerror = () => { image.hidden = true; coverLink.hidden = true; coverNote.textContent = "Uložená miniatura není dostupná."; };
          coverNote.textContent = "Miniatura uložená na Macu";
        } else {
          setCover(data.item.book_cover_url || "");
        }
      }
      doc.dispatchEvent(new CustomEvent("library-inventory-saved", {detail: data.item || {}}));
      return true;
    }
    async function perform(kind, fields) {
      if (!ledger || ledger.busy) return;
      stop(); generation++;
      let actual = kind;
      try {
        actual = (ledger.pending() || {}).kind || kind;
        const promise = ledger.save(kind, fields); controls(); notice("Ukládám původní požadavek…");
        const data = await promise;
        if (complete(data, actual)) { if (actual === "locations") await loadLocations(); return; }
        if (data.state === "duplicate") {
          duplicate.replaceChildren();
          (data.existing || []).forEach(book => { const b = doc.createElement("button"); b.type = "button"; b.className = "secondary"; b.textContent = "Otevřít: " + book.title;
            b.addEventListener("click", () => doc.dispatchEvent(new CustomEvent("library-inventory-open", {detail: {id: book.id}}))); duplicate.append(b); });
          el("quickBookAdditional").hidden = false;
        }
        notice(data.message || "Výsledek není ověřený. Obnov stav původního zápisu.");
      } catch (_) { notice("Odpověď nepřišla. Původní identita je uchovaná; nejdřív obnov stav zápisu."); }
      finally { controls(); }
    }
    async function recover() {
      if (!ledger || ledger.busy || !pending()) return;
      const p = ledger.pending(); notice("Ověřuji původní zápis…");
      try {
        const data = await ledger.recover();
        if (!complete(data, p.kind)) notice(data.message || "Dokončení ještě není ověřené. Případné dokončení použije pouze původní požadavek.");
        el("quickBookAcknowledgeConflict").hidden = !(data.state === "conflict" && p.kind === "locations");
        el("quickBookAcknowledgeRemoved").hidden = !(data.state === "unavailable" && p.kind === "create");
      }
      catch (_) { notice("Stav zápisu teď nelze ověřit. Původní identita zůstala uchovaná."); }
      controls();
    }
    async function loadLocations() {
      if (pending()) return;
      const token = ++listGeneration;
      el("quickBookLocations").hidden = false; el("quickBookLocationsStatus").textContent = "Načítám knihy bez umístění…";
      try {
        const data = await request("/api/library/books/inventory"); if (token !== listGeneration || !opened) return;
        if (!data.ok) throw Error();
        rows = data.items || []; renderLocations();
      } catch (_) { if (token === listGeneration) { rows = []; el("quickBookLocationList").replaceChildren(); el("quickBookLocationsStatus").textContent = "Přehled nelze ověřit. Obnov jej před přiřazením."; } }
    }
    function renderLocations() {
      const list = el("quickBookLocationList"); list.replaceChildren();
      const shown = rows.filter(b => !el("quickBookMissingOnly").checked || !b.book_location);
      shown.forEach(book => { const label = doc.createElement("label"); label.className = "quick-book-location-row";
        const box = doc.createElement("input"); box.type = "checkbox"; box.value = book.id;
        const text = doc.createElement("span"); text.textContent = book.title + (book.book_location ? " — " + book.book_location : " — umístění k doplnění");
        label.append(box, text); list.append(label); });
      el("quickBookLocationsStatus").textContent = shown.length ? `${shown.length} knih. Vyber nejvýše 100 knih a přiřaď jim umístění.` : "Všechny knihy mají umístění.";
    }
    open.addEventListener("click", () => {
      if (!available) return;
      if (opened) { close(); return; }
      doc.dispatchEvent(new CustomEvent("library-inventory-opening")); opened = true; panel.hidden = false; open.setAttribute("aria-expanded", "true"); controls();
      if (pending()) recover(); else isbn.focus();
    });
    el("quickBookClose").addEventListener("click", close);
    isbn.addEventListener("input", changedISBN);
    [title, author, year].forEach(x => x.addEventListener("input", () => { edits++; }));
    subject.addEventListener("change", () => { manualSubjectsTouched = true; edits++; refreshGroups(); });
    group.addEventListener("change", () => { manualGroupsTouched = true; edits++; classificationNote.textContent = describe(classification); });
    el("quickBookLookup").addEventListener("click", lookup);
    scan.addEventListener("click", async () => {
      if (pending() || startingCamera) return;
      if (!root.isSecureContext || !root.navigator.mediaDevices || typeof root.navigator.mediaDevices.getUserMedia !== "function") { notice("Kamera vyžaduje zabezpečené HTTPS připojení. Otevři Cockpit přes jeho HTTPS adresu, nebo zadej ISBN ručně."); return; }
      generation++; const token = generation; startingCamera = true; controls();
      video.hidden = false; el("quickBookStop").hidden = false;
      notice("Otevírám zadní kameru. Pokud se zobrazí žádost, povol její použití.");
      try {
        await camera.start(async () => {
          if (token !== generation || !opened) return;
          notice("Kamera je zapnutá, připravuji čtečku…"); await decoder();
          if (token !== generation || !opened) return;
          notice("Namiř zadní kameru na knižní čárový kód.");
        });
      } finally { if (token === generation && opened) { startingCamera = false; controls(); } }
    });
    el("quickBookStop").addEventListener("click", stop);
    el("quickBookImage").addEventListener("change", async event => {
      stop(); const file = event.target.files[0]; if (!file || pending()) return;
      const token = ++generation;
      if (file.size > 12 * 1024 * 1024 || !file.type.startsWith("image/")) { notice("Vyber fotografii kódu do 12 MB."); return; }
      let bitmap;
      try { bitmap = await root.createImageBitmap(file); const code = await decodeImage(bitmap); if (token !== generation || !opened) return;
        if (!code) { notice("Na fotografii nebylo čitelné knižní ISBN. Zadej je ručně."); return; }
        isbn.value = code; changedISBN(); lookup();
      } catch (_) { if (token === generation) notice("Fotografii nelze přečíst. Zadej ISBN ručně."); }
      finally { if (bitmap) bitmap.close(); event.target.value = ""; }
    });
    save.addEventListener("click", () => {
      if (pending()) { perform("create", {}); return; }
      try { const code = normalizeISBN(isbn.value); if (!title.value.trim()) { notice("Doplň název knihy."); title.focus(); return; }
        perform("create", {isbn: code, title: title.value.trim(), author: author.value.trim(), publication_year: year.value.trim(), additional_copy: additional,
          store_cover: true, book_location: bookLocation.value,
          ...(manualSubjectsTouched ? {book_subjects_manual: root.LibraryBookFacets.selectedSubjects(subject)} : {}),
          ...(manualGroupsTouched ? {book_groups_manual: root.LibraryBookFacets.selectedGroups(group)} : {}),
          ...(classification ? {book_classification: classification} : {})});
      } catch (e) { notice(e.message); }
    });
    el("quickBookAdditional").addEventListener("click", () => { additional = true; el("quickBookAdditional").hidden = true; notice("Dalším uložením přidáš další fyzický exemplář této knihy."); });
    el("quickBookNext").addEventListener("click", () => { if (pending()) return; isbn.value = ""; changedISBN(); el("quickBookNext").dataset.ready = ""; controls(); isbn.focus(); notice("Naskenuj další knihu nebo zadej ISBN."); });
    el("quickBookRecover").addEventListener("click", recover);
    el("quickBookAcknowledgeConflict").addEventListener("click", async () => {
      const p = pending(); if (!p || p.kind !== "locations" || ledger.busy) return;
      try {
        const current = await ledger.read(p.payload.request_id);
        if (current.state !== "conflict") { notice("Stav se změnil. Znovu ověř původní požadavek."); return; }
        root.localStorage.removeItem(KEY); el("quickBookAcknowledgeConflict").hidden = true;
        controls(); await loadLocations(); notice("Zobrazená jsou aktuální umístění. Případnou novou změnu potvrď novým výběrem.");
      } catch (_) { notice("Konflikt nelze nyní ověřit; původní identita zůstala uchovaná."); }
    });
    el("quickBookAcknowledgeRemoved").addEventListener("click", async () => {
      const p = pending(); if (!p || p.kind !== "create" || ledger.busy) return;
      try {
        const current = await ledger.read(p.payload.request_id);
        if (current.state !== "unavailable") { notice("Stav se změnil. Znovu ověř původní požadavek."); return; }
        root.localStorage.removeItem(KEY); completed = true; el("quickBookNext").dataset.ready = "1";
        el("quickBookAcknowledgeRemoved").hidden = true; controls(); notice("Původní kniha už není v knihovně. Pro nový zápis zvol Další kniha.");
      } catch (_) { notice("Stav nelze ověřit. Původní identita zůstala uchovaná."); }
    });
    el("quickBookLocationsOpen").addEventListener("click", loadLocations);
    el("quickBookLocationsRefresh").addEventListener("click", loadLocations);
    el("quickBookMissingOnly").addEventListener("change", renderLocations);
    el("quickBookLocationsSave").addEventListener("click", () => {
      const selected = [...el("quickBookLocationList").querySelectorAll('input:checked')].map(x => x.value);
      const location = el("quickBookLocationInput").value.trim();
      if (!selected.length || selected.length > 100 || !location) { notice("Vyber nejvýše 100 knih a vyplň umístění."); return; }
      perform("locations", {items: selected.map(id => { const b = rows.find(x => x.id === id); return {id, revision: b.revision}; }), location});
    });
    doc.addEventListener("visibilitychange", () => { if (doc.hidden) { generation++; stop(); } });
    root.addEventListener("pagehide", stop);
    return {close, refreshGroups, setLocations, setAvailable(value) { available = value; open.hidden = !value; open.disabled = !value; if (!value) close(); }};
  }
  const api = {normalizeISBN, safeCover, coverSources, bindCover, PendingWrite, Camera, boot};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else { root.SamanthaBookQuick = api; document.addEventListener("DOMContentLoaded", () => { root.SamanthaBookQuickUI = boot(document); }); }
})(typeof window !== "undefined" ? window : globalThis);
