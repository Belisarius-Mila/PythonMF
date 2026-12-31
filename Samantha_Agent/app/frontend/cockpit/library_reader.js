(function (root) {
  "use strict";

  function source(item) {
    for (const candidate of [item?.source_url, item?.canonical_url]) {
      try {
        const url = new URL(candidate);
        if (["https:", "http:"].includes(url.protocol) && !url.username && !url.password) return url.href;
      } catch (_) { /* A historical entry may have only a canonical address. */ }
    }
    return "";
  }

  function archiveFile(file) {
    if (file.size > 7 * 1024 * 1024) throw new Error("Archiv je větší než 7 MiB. Vlož raději obsah Čtečky.");
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result).split(",")[1]);
      reader.onerror = () => reject(new Error("Soubor se nepodařilo načíst."));
      reader.readAsDataURL(file);
    });
  }

  function create({document, post, save, open}) {
    const field = name => document.getElementById("library" + name);
    const url = field("ArchiveUrlInput"), status = field("ArchiveStatus");
    const paste = field("ReaderPaste"), file = field("ReaderFile");
    const panel = field("ReaderPreview"), preview = field("ReaderPreviewBtn");
    const fetchButton = field("ArchiveBtn"), manual = field("ReaderManual");
    const confirm = field("ReaderSaveBtn"), title = field("ReaderNewTitle");
    const full = field("ReadingView"), inline = field("ReaderText");
    const controls = [url, paste, file, preview, confirm, title, field("ArchiveCategory"),
      field("ArchiveTagsInput"), fetchButton, field("ArchivePhotosInput")];
    let draft = null, rich = "", generation = 0, saving = false;

    function clear() {
      generation++;
      draft = null;
      panel.hidden = true;
      field("ReaderExcerpt").removeAttribute("srcdoc");
      title.value = "";
      preview.disabled = fetchButton.disabled = saving;
    }

    function reset() {
      clear();
      file.value = paste.value = rich = "";
      manual.open = false;
    }

    function lock(value) {
      saving = value;
      for (const control of controls) control.disabled = value;
    }

    function show(item) {
      const enabled = item?.source_type === "url" && item.category !== "books" && !!item.id;
      full.hidden = !enabled;
      if (enabled) full.href = "/library/read?id=" + encodeURIComponent(item.id);
      else full.removeAttribute("href");
      inline.classList.toggle("library-web-text", enabled);
    }

    url.addEventListener("input", () => {
      clear();
      status.textContent = "Načtením v Safari připravíš nový náhled.";
    });
    paste.addEventListener("paste", event => {
      const data = event.clipboardData;
      if (!data) return;
      const text = data.getData("text/plain"), markup = data.getData("text/html");
      if (!text && !markup) return;
      event.preventDefault();
      clear();
      rich = markup;
      paste.value = text || "Vložen formátovaný článek. Zkontroluj náhled.";
      if (url.value.trim() || file.files.length) prepare();
      else status.textContent = "Doplň adresu článku nebo přilož archiv a zkontroluj náhled.";
    });
    paste.addEventListener("input", () => { rich = ""; clear(); });
    file.addEventListener("change", () => {
      clear();
      if (file.files.length) prepare();
    });
    function visit() {
      const link = source({source_url: url.value});
      if (link) open(link, "_blank", "noopener,noreferrer");
      else status.textContent = "Zadej úplnou webovou adresu článku.";
    }
    field("VisitArticleBtn").addEventListener("click", visit);
    async function prepare(automatic = false) {
      if (saving || preview.disabled) return;
      clear();
      const request = generation;
      const address = url.value.trim();
      if ((automatic || address || !file.files.length) && !source({source_url: address})) {
        status.textContent = "Zadej úplnou adresu článku včetně https://.";
        url.focus();
        return;
      }
      preview.disabled = fetchButton.disabled = true;
      status.textContent = automatic
        ? "Načítám v Čtečce Safari. Na Macu může být potřeba potvrdit přístup k webu."
        : "Připravuji náhled bez zápisu do Knihovny…";
      try {
        const data = {reader: automatic ? "safari" : "preview", url: address};
        if (!automatic) {
          if (file.files.length) data.webarchive = await archiveFile(file.files[0]);
          if (rich) data.markup = rich;
          else data.plain = paste.value;
        }
        if (new Blob([JSON.stringify(data)]).size > 10 * 1024 * 1024) {
          throw new Error("Vlož jen obsah Čtečky nebo menší archiv.");
        }
        if (request !== generation) return;
        const result = await post("/api/library/archive", data);
        if (request !== generation) return;
        if (!result.ok) {
          if (automatic) manual.open = true;
          status.textContent = result.message || "Náhled se nepodařilo připravit.";
          return;
        }
        draft = result;
        if (automatic) manual.open = false;
        url.value = result.url;
        title.value = result.title;
        field("ReaderStats").textContent = result.text.length.toLocaleString("cs-CZ")
          + " znaků · Odkazy: " + result.links + " · Fotografie: " + result.images
          + (result.missing ? " · Chybějící fotografie: " + result.missing
            + (automatic || data.webarchive ? ". Můžeš je přidat zvlášť." : ". Přilož webový archiv nebo přidej fotografie zvlášť.") : "");
        // Only the server's passive snapshot enters this sandbox. Never use clipboard HTML.
        field("ReaderExcerpt").srcdoc = '<!doctype html><meta charset="utf-8">'
          + '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; style-src \'unsafe-inline\'; base-uri \'none\'">'
          + '<style>body{margin:1em;font:17px/1.6 Charter,Georgia,serif;overflow-wrap:anywhere;color:#29261f}'
          + 'img{display:block;max-width:100%;margin:auto}a{color:#13675e}figcaption{font:14px/1.5 system-ui}</style>'
          + result.markup;
        panel.hidden = false;
        status.textContent = "Zkontroluj název, obsah a počet fotografií. Článek ještě není uložen.";
        panel.scrollIntoView({block: "nearest"});
      } catch (error) {
        if (request === generation) {
          if (automatic) manual.open = true;
          status.textContent = "Náhled se nepodařilo připravit. " + error.message;
        }
      } finally {
        if (request === generation) preview.disabled = fetchButton.disabled = false;
      }
    }
    preview.addEventListener("click", () => prepare());
    fetchButton.addEventListener("click", () => prepare(true));
    confirm.addEventListener("click", () => {
      if (saving || !draft || draft.url !== url.value.trim()) return;
      if (!title.value.trim()) { title.focus(); return; }
      save({reader: "save", markup: draft.markup, title: title.value.trim()});
    });
    function enter() {
      return prepare(!manual.open || (!file.files.length && !paste.value.trim()));
    }
    return {clear, reset, lock, show, enter, prepare, busy: () => saving};
  }
  root.LibraryReader = {create, source};
})(typeof window === "undefined" ? globalThis : window);
