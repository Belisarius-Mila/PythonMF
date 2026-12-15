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
    clear: "Vyčistit místní seznam a pozastavit obnovy? Pošta v Gmailu zůstane beze změny.",
    disconnect: "Zastavit obnovy, odstranit místní seznam a token této schránky z Klíčenky?",
    content: "Při otevření malé zprávy se přenese její obsah, případně včetně vložených dat. Povolit náhled?"
  };
  let session = "", timer, expiry, current = "", pending = false, epoch = 0;
  function showError(text) {
    el("error").textContent = text;
    el("error").hidden = !text;
  }
  function reset() {
    epoch++;
    session = current = "";
    clearTimeout(timer);
    clearTimeout(expiry);
    el("code").value = "";
    el("list").replaceChildren();
    for (const id of ["mailbox","status","last","count","date","subject","sender","reply","warning","text","files"]) {
      el(id).textContent = "";
    }
    for (const id of ["badge", "lock", "off", "panel", "detail"]) el(id).hidden = true;
    el("gate").hidden = false;
    el("settings").open = false;
    showError("");
  }
  function span(tag, value, cls) {
    const node = document.createElement(tag);
    node.textContent = value;
    if (cls) node.className = cls;
    return node;
  }
  function listItem(row, busy) {
    const button = span("button", "", "item");
    button.setAttribute("aria-pressed", String(current === row.ref));
    button.disabled = Boolean(busy);
    const line = span("span", "", "line");
    line.append(span("b", row.name || "Bez jména"), span("small", date(row.utc)));
    const state = row.new ? "Nové" : row.unread ? "Nepřečteno" : "Doručeno";
    button.append(line, span("span", row.sender || "Neověřená adresa", "muted"),
      span("span", row.subject || "Bez předmětu", "subject"),
      span("small", state + (row.possible_files ? " · Možná příloha" : "")));
    button.onclick = () => {
      if (pending) return;
      current = row.ref;
      request("open", {ref: row.ref});
    };
    return button;
  }
  function displayDetail(row, detail) {
    el("detail").hidden = false;
    el("placeholder").hidden = true;
    el("subject").textContent = row.subject || "Bez předmětu";
    el("date").textContent = date(row.utc);
    el("sender").textContent = "Od · " + (row.name || "Bez jména") + " · " + (row.sender || "Neověřeno");
    el("reply").textContent = "Adresa pro odpověď · " + (row.reply || "Nelze bezpečně určit");
    el("warning").hidden = !row.warnings.length;
    el("warning").textContent = row.warnings.join("\n");
    el("text").textContent = notices[detail.notice] || (detail.text || "Bez textového náhledu.") +
      (detail.truncated ? "\n\n… Náhled zkrácen na 8 000 znaků." : "");
    el("files").textContent = detail.files?.length ? "Přílohy (" + detail.files.length + ") · " + detail.files.join(" · ") : "";
  }
  function render(data) {
    const demo = data.mode === "demo", off = data.mode === "disabled", live = data.mode === "live";
    const ready = live && data.connected, busy = Boolean(data.busy);
    el("gate").hidden = true;
    el("lock").hidden = false;
    el("off").hidden = !off;
    el("panel").hidden = el("badge").hidden = off;
    el("badge").textContent = demo ? "DEMO · smyšlené zprávy" : "Gmail · pouze čtení";
    showError(data.error ? errors[data.error] || errors.protocol : "");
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
      : "Malé zprávy lze otevřít na vyžádání. Text se trvale neukládá.";
    control("strict").hidden = data.strict;
    control("content").hidden = !data.strict;
    control("clear").hidden = !data.rows.length;
    control("disconnect").hidden = !ready && !data.error;
    for (const button of document.querySelectorAll("[data-action]")) {
      button.disabled = busy && !["pause","disconnect","disable"].includes(button.dataset.action);
    }
    el("count").textContent = String(data.rows.length);
    const selected = data.rows.find(row => row.ref === current);
    if (!selected) current = "";
    const list = el("list");
    const scroll = list.scrollTop;
    list.replaceChildren(...data.rows.map(row => listItem(row, busy)));
    list.scrollTop = scroll;
    if (!data.rows.length) list.append(span("p", ready ? "Zatím žádné zprávy. Použij Obnovit po připojení."
      : "Připoj Gmail a pak vyber Obnovit.", "muted"));
    if (selected && data.detail && (!data.error || data.detail.notice)) displayDetail(selected, data.detail);
    if (!selected || (data.error && !data.detail?.notice) || data.detail?.notice === "missing") {
      el("placeholder").hidden = false;
      el("detail").hidden = true;
      el("text").textContent = "";
      if (data.detail?.notice === "missing") showError(notices.missing);
    }
    clearTimeout(timer);
    if (busy || (ready && !data.paused && !data.blocked)) {
      timer = setTimeout(() => request("status"), busy ? 1000 : 30000);
    }
  }
  async function request(action, extra = {}) {
    if (pending && action !== "lock") return;
    if (confirmations[action]) {
      if (!window.confirm(confirmations[action])) return;
      extra.confirm = true;
    }
    if (!["open", "status"].includes(action)) current = "";
    const version = epoch;
    pending = true;
    clearTimeout(timer);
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
      if (!data.locked) render(data);
    } catch {
      if (version === epoch) showError("Cockpit se neozval. Ověř stav před dalším pokusem.");
    } finally { pending = false; }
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
