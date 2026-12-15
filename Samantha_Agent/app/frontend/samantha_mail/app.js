(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const control = name => document.querySelector('[data-action="' + name + '"]');
  const stamp = new Intl.DateTimeFormat("cs-CZ", {
    timeZone: "Europe/Prague", dateStyle: "medium", timeStyle: "short"
  });
  const date = utc => stamp.format(utc * 1000);
  const errors = {
    account: "Účet nesouhlasí. Vyber přesně nastavenou adresu Samanthy.",
    client: "Chybí klient Google Desktop nebo nastavení schránky. Podívej se do návodu na Macu.",
    consent: "Souhlas nebyl dokončen. Připoj Gmail znovu jen pro čtení.",
    scope: "Google nepotvrdil přesně oprávnění ke čtení pošty. Zkontroluj oprávnění projektu.",
    keychain: "Odemkni Klíčenku na Macu a opakuj akci. Automatické obnovy jsou zastavené.",
    reauth: "Přístup vypršel nebo byl odvolán. Připoj Gmail znovu.",
    state: "Přihlášení vypršelo nebo se nepodařilo ověřit návrat od Googlu.",
    offline: "Gmail není dostupný. Zobrazuji pouze místní seznam.",
    busy: "Právě probíhá jiná operace. Počkej na její ukončení.",
    limit: "Náhled přesahuje bezpečný limit. Otevři zprávu ručně v Gmailu.",
    private: "Zkontroluj soukromá oprávnění složky a souborů na Macu.",
    expired: "Zpráva už není v tomto seznamu. Obnov ho.",
    draft_key: "Koncept nelze bezpečně odemknout. Zkontroluj Klíčenku na Macu.",
    terra: "Terru nejde zapnout. Zkontroluj účet Codex a dostupnost poštovního modelu.",
    conflict: "Koncept se změnil nebo vypršel. Zavři editor a načti ho znovu.",
    pairing: "Adresa nesouhlasí s ověřovaným odesílatelem nebo ji nelze spárovat.",
    storage: "Místní stav se nepodařilo bezpečně načíst nebo uložit.",
    forbidden: "Panel je zamčený. Použij nový kód v místním prohlížeči na Macu.",
    cancelled: "Akce byla zastavena.",
    invalid: "Tato akce teď není dostupná.",
    protocol: "Gmail nevrátil ověřitelný výsledek. Zkus obnovu později."
  };
  const notices = {
    large: "Velká zpráva nebo neznámá velikost. Otevři ji ručně v Gmailu. Obsah ani přílohy se nestáhly.",
    missing: "Zpráva už není v doručených.",
    metadata: "Zobrazuji jen metadata. Pro obsah je nutné aktivní spojení a povolení náhledu."
  };
  const confirmations = {
    terra_enable: "Povolit náhledy a hodinové předávání nových zpráv Samanthy přes Codex do OpenAI pro posouzení Terrou?",
    clear: "Vyčistit seznam včetně místních konceptů a označení přání a pozastavit obnovy?",
    disconnect: "Odpojit Gmail a odstranit místní seznam, koncepty, označení přání, párování a přístupový token?",
    discard_draft: "Smazat tento místní koncept včetně případných neuložených úprav?",
    pair: "Spárovat zadanou adresu pro tuto schránku? Totožnost odesílatele ověř nezávisle.",
    unpair: "Zrušit párování této adresy u všech zpráv schránky?",
    content: "Při otevření malé zprávy se přenese její obsah, případně včetně vložených dat. Povolit náhled?"
  };
  let session = "", timer, expiry, current = "", pending = false, epoch = 0;
  let inbox = null;
  let draft = null;
  const reviewLabels = {
    reading: "Terra čte", ready: "Terra přečetla", unknown: "Terra · výsledek nejasný",
    skipped: "Terra · bez textového náhledu", expired: "Terra · hodnocení vypršelo"
  };
  const decisions = {reply: "Doporučuji odpovědět", no_reply: "Bez potřeby odpovědi", review: "Zkontroluj osobně"};
  const kinds = {wish: "Přání pro Sami", question: "Dotaz", request: "Prosba", invitation: "Pozvání",
    information: "Informace", other: "Ostatní"};
  function showAssessment(row, detail) {
    const result = detail?.assessment;
    el("assessment").hidden = !row?.review;
    el("decision").textContent = result ? ["Terra", kinds[result.kind], decisions[result.decision]].join(" · ")
      : reviewLabels[row?.review] || "";
    el("summary").textContent = result?.summary || "";
    el("reason").textContent = result?.reason || (detail?.assessment_error ? "Hodnocení nejde odemknout. Zkontroluj Klíčenku."
      : row?.review === "unknown" ? "Zprávu znovu automaticky nepředáme. Zkontroluj ji ručně."
      : row?.review === "ready" ? "Pro načtení hodnocení znovu otevři zprávu." : "");
    el("proposal").textContent = row?.paired ? result?.proposal || "" : "";
    el("useProposal").hidden = !el("proposal").textContent;
  }
  el("useProposal").onclick = async () => {
    const ref = current;
    if (pending || !selectedRow()?.paired || !el("proposal").textContent) return;
    if (!draft) await work("draft");
    if (!draft || ref !== current || !selectedRow()?.paired || !el("proposal").textContent) return;
    if (el("draftText").value && !window.confirm("Nahradit text v editoru návrhem Terry?")) return;
    el("draftText").value = el("proposal").textContent + "\n\n" + draft.signature;
    draftState();
    el("draftText").focus();
  };
  el("trainingOff").onchange = () => {
    control("terra_enable").disabled = !el("trainingOff").checked || pending || Boolean(inbox?.busy);
  };
  const localActions = new Set(["draft","save_draft","discard_draft","pair","unpair","wish"]);
  const selectedRow = () => inbox?.rows.find(row => row.ref === current);
  const dirty = () => draft && draft.text !== el("draftText").value;
  const mayLeave = () => !dirty() || window.confirm("Zahodit neuložené úpravy konceptu?");
  function closeEditor() {
    draft = null;
    el("editor").hidden = true;
    el("compose").hidden = false;
    el("draftText").value = el("pairAddress").value = "";
    for (const id of ["recipient","draftState","length","draftInfo"]) el(id).textContent = "";
  }
  function draftState() {
    if (!draft) return;
    const text = el("draftText").value;
    el("length").textContent = text.length + " / 2 000";
    el("draftState").textContent = dirty() ? "Neuložené úpravy"
      : draft.version ? "Uloženo · verze " + draft.version + " · do " + date(draft.until) : "Nový koncept";
    el("saveDraft").disabled = pending || !dirty() || !text.trim() || Boolean(inbox?.busy);
    el("discard").hidden = !draft.version;
  }
  function showWork(row, data, action) {
    const demo = data.mode === "demo";
    el("occasion").hidden = !row.occasion;
    el("occasion").textContent = row.occasion ? "V tomto období má Sami " + row.occasion +
      ". Jako přání označ jen zprávu určenou jí." : "";
    el("wish").textContent = row.wish ? "Odebrat z přání pro Sami" : "Označit jako přání pro Sami";
    el("wish").setAttribute("aria-pressed", String(row.wish));
    el("compose").textContent = row.drafted ? "Otevřít koncept" : "Rozepsat odpověď";
    el("composeHelp").textContent = row.can_write ? "Označení přání zůstává jen u položky v místním seznamu."
      : "Chybí údaje vlákna. Po připojení zprávu otevři znovu.";
    if (action === "discard_draft") closeEditor();
    if (data.editor?.revision !== undefined) {
      draft = data.editor;
      el("draftText").value = draft.text;
      el("editor").hidden = false;
      el("compose").hidden = true;
      if (action === "draft") {
        el("template").value = row.wish ? "greeting" : "thanks";
        el("draftText").focus();
      }
    }
    for (const button of el("workspace").querySelectorAll("button")) button.disabled = Boolean(data.busy);
    el("compose").disabled = Boolean(data.busy) || !row.can_write;
    if (!draft) return;
    el("draftInfo").textContent = demo ? "Ukázka v paměti. Vypnutím dema se koncepty zahodí."
      : "Šifrovaně na Macu nejvýše 7 dní od uložení a jen po dobu zprávy v přehledu. Do Gmailu nic nezapisujeme.";
    el("recipient").textContent = row.recipient ? "Spárovaná adresa · " + row.recipient
      : "Příjemce neurčen. Adresu je třeba ověřit ručně.";
    el("pairing").hidden = !row.pairable || row.paired;
    el("unpair").hidden = el("templates").hidden = !row.paired;
    el("greetingTemplate").disabled = !row.wish;
    if (!row.wish && el("template").value === "greeting") el("template").value = "thanks";
    if (action === "pair" || action === "unpair") el("pairAddress").value = "";
    draftState();
  }
  el("draftText").oninput = draftState;
  el("closeEditor").onclick = () => { if (!pending && mayLeave()) closeEditor(); };
  el("suggest").onclick = () => {
    const row = selectedRow();
    if (pending || !draft || !row?.paired || !row.recipient) return;
    const template = el("template").value;
    if (template === "greeting" && !row.wish) return;
    if (el("draftText").value && !window.confirm("Nahradit text místní šablonou?")) return;
    const text = {
      thanks: "Děkuji za zprávu. Přeji hezký den!",
      clarify: "Děkuji za zprávu. Můžeš mi prosím napsat trochu víc podrobností?",
      greeting: "Děkuji za milé přání! Mám radost, že na mě myslíš."
    }[template];
    el("draftText").value = text + "\n\n" + draft.signature;
    draftState();
    el("draftText").focus();
  };
  const work = (action, fields = {}) => request(action, {ref: current, ...fields});
  el("wish").onclick = () => work("wish", {marked: !selectedRow().wish});
  el("compose").onclick = () => work("draft");
  el("saveDraft").onclick = () => work("save_draft", {text: el("draftText").value, revision: draft.revision});
  el("discard").onclick = () => work("discard_draft", {revision: draft.revision});
  el("pair").onclick = () => work("pair", {address: el("pairAddress").value.trim()});
  el("unpair").onclick = () => work("unpair");
  const folded = text => String(text).normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("cs");
  function resetFilter() {
    el("search").value = "";
    el("filter").value = "all";
  }
  function hideDetail() {
    closeEditor();
    showAssessment();
    el("occasion").textContent = "";
    el("composeHelp").textContent = "";
    el("detail").hidden = true;
    el("placeholder").hidden = false;
    for (const id of ["date","readState","subject","sender","reply","warning","text","files"]) {
      el(id).textContent = "";
    }
  }
  function showError(text) {
    el("error").textContent = text;
    el("error").hidden = !text;
    el("editorError").textContent = text;
    el("editorError").hidden = !text;
  }
  function reset() {
    epoch++;
    pending = false;
    el("draftText").readOnly = false;
    session = current = "";
    clearTimeout(timer);
    clearTimeout(expiry);
    el("code").value = "";
    el("list").replaceChildren();
    inbox = null;
    resetFilter();
    hideDetail();
    for (const id of ["mailbox","status","last","count"]) {
      el(id).textContent = "";
    }
    for (const id of ["badge", "lock", "off", "panel", "detail"]) el(id).hidden = true;
    el("gate").hidden = false;
    el("settings").open = false;
    el("terra").open = false;
    el("terraStatus").textContent = "";
    el("trainingOff").checked = false;
    showError("");
  }
  function span(tag, value, cls) {
    const node = document.createElement(tag);
    node.textContent = value;
    if (cls) node.className = cls;
    return node;
  }
  function listItem(row, busy) {
    const button = span("button", "", row.unread ? "item unread" : "item");
    button.setAttribute("aria-pressed", String(current === row.ref));
    button.disabled = Boolean(busy);
    const line = span("span", "", "line");
    line.append(span("b", row.name || "Bez jména"), span("small", date(row.utc)));
    const state = [row.drafted && "Rozepsané", row.wish && "Přání", reviewLabels[row.review], row.new && "Nové",
      row.unread && "Nepřečteno", row.possible_files && "Možná příloha"];
    button.append(line, span("span", row.sender || "Neověřená adresa", "muted"),
      span("span", row.subject || "Bez předmětu", "subject"),
      span("small", state.filter(Boolean).join(" · ") || "Doručeno"));
    button.onclick = () => {
      if (pending || !mayLeave()) return;
      hideDetail();
      current = row.ref;
      request("open", {ref: row.ref});
    };
    return button;
  }
  function renderList(resetScroll = false) {
    if (!inbox) return;
    const query = folded(el("search").value.trim()), filter = el("filter").value;
    const active = query || filter !== "all";
    const rows = inbox.rows.filter(row => {
      if (filter === "unread" && !row.unread) return false;
      if (filter === "new" && !row.new) return false;
      if (filter === "files" && !row.possible_files) return false;
      if (filter === "wish" && !row.wish) return false;
      if (filter === "drafted" && !row.drafted) return false;
      if (filter === "review" && row.review !== "ready") return false;
      return !query || [row.name, row.sender, row.subject].some(value => folded(value || "").includes(query));
    }).sort((a, b) => b.utc - a.utc);
    el("clearFilter").hidden = !active;
    el("count").textContent = active ? rows.length + " z " + inbox.rows.length : String(rows.length);
    const list = el("list"), scroll = resetScroll ? 0 : list.scrollTop;
    list.replaceChildren(...rows.map(row => listItem(row, inbox.busy)));
    if (!rows.length) {
      const empty = active ? "Žádná z načtených zpráv neodpovídá filtru."
        : !inbox.connected && inbox.mode === "live" ? "Nejdřív připoj Gmail."
        : inbox.paused ? "Obnova je pozastavená." : inbox.last ? "Za posledních 30 dní tu nejsou žádné zprávy."
        : "Pro načtení doručených zpráv zvol Obnovit.";
      list.append(span("p", empty, "muted"));
    }
    list.scrollTop = scroll;
  }
  el("search").oninput = el("filter").onchange = () => renderList(true);
  el("clearFilter").onclick = () => { resetFilter(); renderList(true); el("search").focus(); };
  function displayDetail(row, detail) {
    showAssessment(row, detail);
    el("detail").hidden = false;
    el("placeholder").hidden = true;
    el("subject").textContent = row.subject || "Bez předmětu";
    el("date").textContent = date(row.utc);
    el("readState").textContent = row.unread ? "Nepřečteno" : "Přečteno";
    el("sender").textContent = "Od · " + (row.name || "Bez jména") + " · " + (row.sender || "Neověřeno");
    el("reply").textContent = "Adresa z hlaviček pro odpověď · " + (row.reply || "Nelze bezpečně určit");
    el("text").textContent = notices[detail.notice] || (detail.text || "Bez textového náhledu.") +
      (detail.truncated ? "\n\n… Náhled zkrácen na 8 000 znaků." : "");
    el("files").textContent = detail.files?.length ? "Přílohy (" + detail.files.length + ") · " + detail.files.join(" · ") : "";
  }
  function render(data, action) {
    const demo = data.mode === "demo", off = data.mode === "disabled", live = data.mode === "live";
    const ready = live && data.connected, busy = Boolean(data.busy);
    el("gate").hidden = true;
    el("lock").hidden = false;
    el("off").hidden = !off;
    el("panel").hidden = el("badge").hidden = off;
    el("badge").textContent = demo ? "DEMO · smyšlené zprávy" : "Gmail · pouze čtení";
    showError(data.error && !busy ? errors[data.error] || errors.protocol : "");
    el("mailbox").textContent = data.mailbox || "";
    el("status").textContent = data.busy === "connect" ? "Dokonči přihlášení v prohlížeči na Macu."
      : busy ? "Obnovuji seznam…" : demo ? "Ukázka bez spojení s Googlem"
      : data.error === "offline" ? "Offline · místní seznam"
      : data.error === "keychain" ? "Klíčenka není dostupná"
      : !ready || data.blocked ? "Nutný souhlas" : data.paused ? "Pozastaveno · místní seznam"
      : "Připojeno · místní seznam · obnova po 5 minutách";
    el("last").textContent = (data.last ? (demo ? "Ukázka " : "Poslední úspěšná obnova ") + date(data.last)
      + " · Praha" : "Zatím bez úspěšné obnovy") + (data.retry ? " · Další pokus po " + date(data.retry) : "");
    const retryKey = data.error === "keychain" && ready;
    const canRead = ready && !data.paused && (!data.blocked || retryKey) && !data.retry;
    control("connect").hidden = !live || (ready && (!data.blocked || retryKey));
    control("refresh").hidden = !demo && !canRead;
    control("more").hidden = !canRead || !data.more;
    control("pause").hidden = !ready || data.paused;
    control("resume").hidden = !ready || !data.paused;
    el("settings").hidden = !live;
    el("policy").textContent = data.strict ? "Zapnutá jsou jen metadata. Těla zpráv se nestahují."
      : data.terra ? "Náhledy a hodinové čtení jsou povolené. Volba Pouze metadata vypne Terru a odstraní hodnocení."
      : "Malé zprávy lze otevřít na vyžádání. Text se trvale neukládá.";
    control("strict").hidden = data.strict;
    control("content").hidden = !data.strict;
    control("clear").hidden = !data.rows.length;
    control("disconnect").hidden = !ready && !data.error;
    for (const button of document.querySelectorAll("[data-action]")) {
      button.disabled = busy && !["pause","disconnect","disable","terra_disable"].includes(button.dataset.action);
    }
    const terra = data.terra;
    el("terra").hidden = !ready;
    el("terraStatus").textContent = !terra ? "Terra · hodinové čtení je vypnuté"
      : "Terra · " + (data.paused || data.error ? "čtení pozastaveno"
        : terra.error ? "kontrola nedokončena, ověř Codex a Klíčenku"
        : terra.reading ? "čtu nové zprávy" : "další kontrola " + date(terra.next))
        + (terra.checked ? " · poslední kontrola schránky " + date(terra.checked) : "");
    if (terra || !ready || data.paused || data.error) el("trainingOff").checked = false;
    el("terraConsent").hidden = Boolean(terra) || !canRead || Boolean(data.error);
    control("terra_enable").disabled = busy || !el("trainingOff").checked;
    control("terra_disable").hidden = !terra;
    if (data.detail?.current_ref) current = data.detail.current_ref;
    const previous = selectedRow();
    if (inbox?.mode !== data.mode || off) resetFilter();
    inbox = {rows: data.rows, busy, mode: data.mode, connected: ready, paused: data.paused, last: data.last};
    renderList();
    const selected = data.rows.find(row => row.ref === current);
    if (!selected) current = "";
    if (selected && data.detail && (!data.error || data.detail.notice)) displayDetail(selected, data.detail);
    if (!selected || data.detail?.notice === "missing") {
      hideDetail();
      if (data.detail?.notice === "missing") showError(notices.missing);
    } else if (!el("detail").hidden) {
      if (!data.detail && (previous?.review !== selected.review || previous?.paired !== selected.paired)) {
        showAssessment(selected);
      }
      el("useProposal").disabled = busy;
      el("warning").hidden = !selected.warnings.length;
      el("warning").textContent = selected.warnings.join("\n");
      el("workspace").hidden = typeof selected.can_write !== "boolean";
      if (!el("workspace").hidden) showWork(selected, data, action);
    }
    clearTimeout(timer);
    if (busy || (ready && !data.paused && !data.blocked)) {
      timer = setTimeout(() => request("status"), busy ? 1000 : 30000);
    }
  }
  async function request(action, extra = {}) {
    if (pending && action !== "lock") return;
    const leave = !localActions.has(action) && !["open", "status", "lock"].includes(action);
    if (leave && !mayLeave()) return;
    if (confirmations[action]) {
      if (action === "terra_enable") {
        if (!el("trainingOff").checked) return;
        extra.training_off = true;
      }
      if (!window.confirm(confirmations[action])) return;
      extra.confirm = true;
    }
    if (leave) { current = ""; hideDetail(); }
    const version = epoch;
    pending = true;
    el("draftText").readOnly = localActions.has(action);
    clearTimeout(timer);
    timer = null;
    try {
      const response = await fetch("/api/samantha-mail", {
        method: "POST", cache: "no-store", credentials: "omit", redirect: "error",
        headers: {"Content-Type": "application/json", "X-Samantha-Mail": "1", "X-Mail-Session": session},
        body: JSON.stringify({action, ...extra})
      });
      const data = await response.json();
      if (version !== epoch) return;
      if (response.status === 403 || data.locked) reset();
      if (!response.ok) return showError(errors[data.error] || errors.protocol);
      if (data.session) {
        session = data.session;
        expiry = setTimeout(reset, 900000);
      }
      if (!data.locked) render(data, action);
    } catch {
      if (version === epoch) showError("Cockpit se neozval. Ověř stav před dalším pokusem.");
    } finally {
      if (version === epoch) {
        pending = false;
        el("draftText").readOnly = false;
        draftState();
        if (session && !timer && inbox?.connected && !inbox.paused) {
          timer = setTimeout(() => request("status"), 30000);
        }
      }
    }
  }
  el("unlock").onsubmit = event => {
    event.preventDefault();
    const code = el("code").value;
    el("code").value = "";
    request("unlock", {code});
  };
  el("lock").onclick = () => { request("lock"); reset(); };
  for (const button of document.querySelectorAll("[data-action]")) {
    button.onclick = () => request(button.dataset.action);
  }
  window.addEventListener("pagehide", reset);
})();
