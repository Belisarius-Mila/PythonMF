(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const control = name => document.querySelector('[data-action="' + name + '"]');
  const stamp = new Intl.DateTimeFormat("cs-CZ", {
    timeZone: "Europe/Prague", dateStyle: "medium", timeStyle: "short"
  });
  const date = utc => stamp.format(utc * 1000);
  const errors = {
    family: "Ověř tři rodinné adresy a adresu pro kopii na Macu. Automatika potřebuje připojené odesílání a Terru.",
    changed: "Zpráva nebo vlákno se změnily. Zkontroluj poslední zprávu.",
    duplicate: "Pokus o odeslání už je zaznamenaný. Zkontroluj výsledek u zprávy.",
    outbox: "Zkontroluj přístup k odesílání a připojení ke Googlu.",
    unverified: "Chybí bezpečné údaje pro odpověď. Ověř originál v Gmailu.",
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
    large: "Náhled se nevešel do limitu nebo chybí velikost zprávy. Otevři ji v Gmailu.",
    missing: "Zpráva už není v doručených.",
    metadata: "Zobrazuji jen metadata. Pro obsah je nutné aktivní spojení a povolení náhledu."
  };
  const confirmations = {
    documents_on: "Povolit pro nové žádosti z ověřených vlastních adres zpracování příloh do 20 MB a automatické vrácení výsledku jen tobě? Původnímu pisateli se návrh neodešle.",
    owners_on: "Patří ti všechny zobrazené adresy? Zapnout jejich rozpoznávání u přímo doručených a ověřených zpráv?",
    pictures_on: "Povolit pro nové žádosti z uvedených adres tvorbu obrázků přes ChatGPT a automatické odeslání bez dalšího schválení? Maximálně 3 zadání za 60 minut celkem pro všechny adresy. Generování může čerpat kredity.",
    open_task: "Zařadit zprávu mezi otevřené úkoly? Další potvrzení ani odpověď neodejde.",
    picture_start: "Předat jen tento popis do ChatGPT a vytvořit jeden obrázek? Může to čerpat kredity. Odeslání schválíš zvlášť.",
    picture_send: "Odeslat zobrazený text a obrázek uvedeným příjemcům?",
    connect_writer: "Povolit samostatné připojení pro odpovědi? V Googlu potvrď pouze čtení a odesílání na účtu Samanthy.",
    family_on: "Potvrzuješ zobrazené adresy a automatické odpovědi s viditelnou kopií od této chvíle?",
    receipts_on: "Potvrzovat nové přímé zprávy i neznámým pisatelům? U úkolu Samantha slíbí pozdější odpověď. Kopie se posílá pouze při zapnutých rodinných odpovědích a jen u rodiny.",
    approve_reply: "Potvrzuješ odeslání přesně této odpovědi uvedeným příjemcům?",
    terra_enable: "Povolit náhledy a každých 5 minut předávat nové zprávy Samanthy přes Codex do OpenAI k posouzení Terrou?",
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
  let familyFingerprint = "", approval = "";
  let documentFingerprint = "";
  function clearDocuments() {
    documentFingerprint = "";
    el("documentTraining").checked = false;
    el("enableDocuments").disabled = true;
    el("documentAddresses").textContent = "";
    el("documentSetup").hidden = true;
  }
  el("documentTraining").onchange = () => {
    el("enableDocuments").disabled = !el("documentTraining").checked || !documentFingerprint;
  };
  el("enableDocuments").onclick = () => {
    if (documentFingerprint && el("documentTraining").checked) {
      request("documents_on", {fingerprint:documentFingerprint, training_off:true});
    }
  };
  const picturePolicy = {limit:3, window_seconds:3600};
  let setupAction = "", setupFingerprint = "", pictureApproval = "", previewVersion = 0;
  function clearTrust() {
    setupAction = setupFingerprint = "";
    el("trustSetup").hidden = true;
    el("trustAddresses").textContent = "";
  }
  function clearPicture() {
    previewVersion++;
    pictureApproval = "";
    el("pictureEnvelope").hidden = true;
    el("pictureImage").width = 0;
    el("pictureSend").disabled = true;
    el("pictureText").textContent = "";
  }
  el("enableTrust").onclick = () => {
    if (setupAction && setupFingerprint) request(setupAction, {
      fingerprint:setupFingerprint, ...(setupAction === "pictures_on" ? picturePolicy : {})
    });
  };
  el("openTask").onclick = () => work("open_task");
  el("pictureStart").onclick = () => {
    const brief = el("pictureBrief").value.trim();
    if (!brief) return el("pictureBrief").focus();
    if (!dirty()) work("picture_start", {brief});
  };
  el("picturePreview").onclick = () => work("picture_preview");
  el("pictureCancel").onclick = clearPicture;
  el("pictureSend").onclick = () => {
    if (pictureApproval && !dirty()) work("picture_send", {approval:pictureApproval});
  };
  function showPicture(row, data, action) {
    const ready = data.mode === "live" && row.review === "ready" && !row.delivery;
    el("openTask").hidden = !ready || row.task;
    const visible = ready && row.task && !row.work_status && !awaitingCheck(row);
    el("pictureTask").hidden = !visible;
    if (!visible || row.picture !== "ready" || !inbox.canSend || dirty()) clearPicture();
    if (!visible) return;
    const states = {
      running:"ChatGPT připravuje obrázek. Výsledek se tu zobrazí po dokončení.",
      ready:"Obrázek je připravený ke kontrole. Náhled je dostupný nejvýše hodinu, do restartu nebo vypnutí.",
      expired:"Náhled už není dostupný. Úkol zůstává otevřený.",
      unknown:"Výsledek generování nelze ověřit. Úkol zůstává otevřený bez dalšího pokusu."
    };
    const stop = !inbox.canSend ? "Ověř připojení k odesílání a povolení náhledů."
      : !(row.is_owner || row.relative) ? "Nejprve ověř svoje nebo rodinné adresy v nastavení odpovědí."
      : row.drafted || dirty() ? "U této zprávy už upravuješ textovou odpověď." : "";
    el("pictureState").textContent = stop || states[row.picture] || "Pro novou ilustraci zkontroluj nebo doplň motiv.";
    el("pictureForm").hidden = Boolean(stop || row.picture);
    el("picturePreview").hidden = Boolean(stop || row.picture !== "ready");
    if (action === "picture_preview" && data.operation?.jpeg && !stop) {
      const op = data.operation;
      clearPicture();
      const image = el("pictureImage"), ref = current, version = previewVersion;
      const bytes = Uint8Array.from(atob(op.jpeg), ch => ch.charCodeAt(0));
      createImageBitmap(new Blob([bytes], {type:"image/jpeg"})).then(bitmap => {
        try {
          if (previewVersion !== version || ref !== current || el("pictureEnvelope").hidden) return;
          image.width = bitmap.width;
          image.height = bitmap.height;
          image.getContext("2d").drawImage(bitmap, 0, 0);
          pictureApproval = op.approval;
          el("pictureSend").disabled = false;
        } finally { bitmap.close(); }
      }).catch(() => { if (previewVersion === version && current === ref) showError("Obrázek nelze zobrazit."); });
      el("pictureText").textContent = ["Komu · " + op.recipient, "Kopie · " + (op.copy || "žádná"),
        "Předmět · " + op.subject, "Příloha · samantha.jpg", "", op.text].join("\n");
      el("pictureEnvelope").hidden = false;
    }
  }
  const sentLabels = {accepted: "Přijato Gmailem", failed: "Gmail odmítl odpověď",
    unknown: "Nejasný výsledek odeslání. Znovu neposíláme."};
  const receiptLabels = {accepted: "Gmail přijal potvrzení příjmu", failed: "Gmail odmítl potvrzení příjmu",
    unknown: "Odeslání potvrzení je nejisté. Znovu ho neposíláme."};
  const questionLabels = {
    attachment: {accepted:"Čekám na přílohu k zadání", failed:"Gmail odmítl žádost o přílohu",
      unknown:"Odeslání žádosti o přílohu je nejisté."},
    clarify: {accepted:"Čekám na upřesnění zadání", failed:"Gmail odmítl dotaz na upřesnění",
      unknown:"Odeslání dotazu na upřesnění je nejisté."}
  };
  const receiptLabel = row => (questionLabels[row.receipt_kind] || receiptLabels)[row.receipt];
  const promised = {information: "Slíbila jsem zaslat požadované informace.", solution: "Slíbila jsem zaslat řešení."};
  const documentStates = {
    waiting:"Ověřuji potvrzení příjmu.", running:"Zpracovávám zadání a kontroluji výsledek.",
    accepted:"Výsledek jsem předala Gmailu jen pro tebe.",
    input:"Podklad se nepodařilo bezpečně přečíst. Zkontroluj typ, velikost a počet souborů.",
    size:"Příloha překročila limit 20 MB.",
    upgrade:"Příloha překročila původní limit 900 kB. Povol přílohy do 20 MB a pošli novou žádost.",
    scan:"Vyčištěné PDF se nepodařilo bezpečně vytvořit a ověřit.",
    worker:"ChatGPT nevrátil použitelný výsledek.",
    response:"Shrnutí nebo návrh odpovědi neprošly kontrolou.",
    copy:"Nepodařilo se sestavit a ověřit upravenou kopii souboru.",
    facts:"Terra nemohla ověřit, že návrh zachovává fakta.",
    layout:"Terra zjistila problém v členění dokumentu.",
    incomplete:"Návrh nesplnil celé zadání.",
    safety:"Návrh neprošel bezpečnostní kontrolou.",
    review:"Výsledek se nepodařilo ověřit. Úkol zůstává otevřený.",
    service:"Zpracování se přerušilo. Úkol zůstává otevřený.",
    stopped:"Zpracování se zastavilo. Ověř oprávnění a poslední zprávu ve vlákně.",
    unknown:"Výsledek odeslání je nejistý. Ověř odeslanou poštu.",
    failed:"Gmail nepřijal výsledek. Zkontroluj odesílání."
  };
  const awaitingCheck = row => row.delivery === "unknown" || row.receipt === "unknown";
  const queueNames = {attention: "Pro mě", approval: "Ke schválení", task: "Otevřené úkoly"};
  for (const id of Object.keys(queueNames)) {
    el(id).onclick = () => { resetFilter(); el("filter").value = id; renderList(true); };
  }
  function clearApproval() {
    approval = "";
    el("envelope").hidden = true;
    el("envelopeText").textContent = "";
  }
  function clearFamily() {
    familyFingerprint = "";
    el("familySetup").hidden = true;
    el("familyAddresses").textContent = "";
  }
  el("enableFamily").onclick = () => request("family_on", {fingerprint: familyFingerprint});
  el("cancelReply").onclick = clearApproval;
  el("previewReply").onclick = () => {
    if (draft && !dirty() && draft.revision && !pending) work("preview_reply", {revision:draft.revision});
  };
  el("approveReply").onclick = () => {
    if (approval && !dirty() && !pending) work("approve_reply", {approval});
  };
  el("resolveReview").onclick = () => work("dismiss_review");
  el("verifyDelivery").onclick = () => work("check_sent");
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
  const localActions = new Set(["draft","save_draft","discard_draft","pair","unpair","wish",
    "dismiss_review","preview_reply","approve_reply","check_sent","open_task",
    "picture_start","picture_preview","picture_send"]);
  const selectedRow = () => inbox?.rows.find(row => row.ref === current);
  const dirty = () => draft && draft.text !== el("draftText").value;
  const mayLeave = () => !dirty() || window.confirm("Zahodit neuložené úpravy konceptu?");
  function closeEditor() {
    clearApproval();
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
    if (dirty()) { clearApproval(); clearPicture(); }
    el("previewReply").hidden = !inbox?.canSend || !selectedRow()?.paired || Boolean(selectedRow()?.delivery)
      || selectedRow()?.receipt === "unknown";
    el("previewReply").disabled = pending || dirty() || !draft.revision || Boolean(inbox?.busy);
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
    if (action === "discard_draft" || action === "approve_reply") closeEditor();
    if (action === "preview_reply" && data.operation?.approval) {
      const op = data.operation;
      approval = op.approval;
      el("envelopeText").textContent = ["Od · " + data.mailbox, "Komu · " + op.recipient,
        "Kopie · " + (op.copy || "žádná"), "Předmět · " + op.subject, "", op.text, "",
        "Potvrzení platí do " + date(op.until)].join("\n");
      el("envelope").hidden = false;
    }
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
      : "Koncept je šifrovaný na Macu nejvýše 7 dní. Uložení konceptu neodešle zprávu.";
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
    clearPicture();
    el("pictureBrief").value = "";
    el("pictureState").textContent = "";
    el("pictureTask").hidden = true;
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
    clearDocuments();
    el("documentStatus").textContent = "";
    clearTrust();
    clearFamily();
    el("outgoing").open = false;
    for (const id of ["writerStatus","writerError","deliveryState",...Object.keys(queueNames)]) el(id).textContent = "";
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
    const state = [sentLabels[row.delivery], receiptLabel(row), row.attention && "Pro mě", row.approval && "Ke schválení",
      row.task && "Úkol", row.manual && "Ruční kontrola", row.drafted && !row.delivery && "Rozepsané",
      row.wish && "Přání", reviewLabels[row.review], row.new && "Nové",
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
      if ((Object.hasOwn(queueNames, filter) || filter === "manual") && !row[filter]) return false;
      if (filter === "unknown" && !awaitingCheck(row)) return false;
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
    clearPicture();
    el("pictureBrief").value = detail.assessment?.image_brief || "";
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
    el("badge").textContent = demo ? "DEMO · smyšlené zprávy" : data.outgoing ? "Gmail · odpovědi" : "Gmail · pouze čtení";
    showError(data.error && !busy ? errors[data.error] || errors.protocol : "");
    el("mailbox").textContent = data.mailbox || "";
    el("status").textContent = ["connect","connect_writer"].includes(data.busy) ? "Dokonči přihlášení v prohlížeči na Macu."
      : busy ? "Obnovuji seznam…" : demo ? "Ukázka bez spojení s Googlem"
      : data.error === "offline" ? "Offline · místní seznam"
      : data.error === "keychain" ? "Klíčenka není dostupná"
      : !ready || data.blocked ? "Nutný souhlas" : data.paused ? "Pozastaveno · místní seznam"
      : "Připojeno · místní seznam · obnova po 5 minutách";
    el("last").textContent = (data.last ? (demo ? "Ukázka " : "Poslední úspěšná obnova ") + date(data.last)
      + " · Praha" : "Zatím bez úspěšné obnovy") + (data.retry ? " · Další pokus po " + date(data.retry) : "");
    const retryKey = data.error === "keychain" && ready;
    const canRead = ready && !data.paused && (!data.blocked || retryKey) && !data.retry;
    const canSend = canRead && data.outgoing && !data.strict && !data.error;
    el("outgoing").hidden = !ready;
    const automatic = [data.family && "Rodinné odpovědi s kopií", data.receipts && "Potvrzení příjmu",
      data.pictures && "Automatické obrázky", data.documents && "Dokumenty"].filter(Boolean);
    el("writerStatus").textContent = automatic.length ? automatic.join(" · ") + (canSend ? " · aktivní" : " · pozastaveno")
      : data.outgoing ? "Odpovědi · pouze po schválení" : "Odesílání je vypnuté";
    el("writerError").textContent = data.writer_error ? errors[data.writer_error] || errors.outbox
      : data.strict ? "Nejprve povol náhledy nebo čtení každých 5 minut." : "";
    control("connect_writer").hidden = !canRead || data.strict || (data.outgoing && !data.writer_error);
    control("writer_off").hidden = !data.outgoing;
    control("family_preview").hidden = !canSend || !data.terra || data.family;
    control("family_off").hidden = !data.family;
    control("owners_preview").hidden = !canRead || data.owners;
    control("owners_off").hidden = !data.owners;
    control("pictures_preview").hidden = !canSend || !data.receipts || !(data.family || data.owners) || data.pictures;
    control("pictures_off").hidden = !data.pictures;
    const canWork = canSend && data.owners && data.terra && data.receipts && !data.writer_error;
    const upgrade = data.documents && data.documents_upgrade;
    control("documents_preview").hidden = !canWork || (data.documents !== false && !upgrade);
    control("documents_preview").textContent = upgrade ? "Povolit přílohy do 20 MB" : "Nastavit práci s dokumenty";
    control("documents_off").hidden = !data.documents;
    el("documentStatus").textContent = data.documents
      ? (!canWork ? "Pozastaveno." : upgrade ? "Zapnuto s původním limitem 900 kB."
        : "Zapnuto pro tvoje nové přímé žádosti do 20 MB. Návrh i upravenou kopii dostaneš jen ty.")
      : canWork ? "Vypnuto. Můžeš si připravit návrh odpovědi i úpravu souboru."
      : "Nejprve připoj odesílání, zapni Terru a potvrzení příjmu a ověř svoje adresy.";
    if (!canWork || (data.documents && !upgrade) || action !== "status") clearDocuments();
    if (canWork && action === "documents_preview" && data.operation?.fingerprint) {
      documentFingerprint = data.operation.fingerprint;
      el("documentAddresses").textContent = data.operation.addresses.join("\n");
      el("documentSetup").hidden = false;
    }
    if (!canRead || action !== "status") clearTrust();
    if (action === "pictures_preview" && (data.operation?.limit !== picturePolicy.limit ||
        data.operation?.window_seconds !== picturePolicy.window_seconds)) {
      showError("Panel a poštovní služba mají odlišný limit. Po aktualizaci znovu načti Poštu Samanthy.");
    } else if (["owners_preview","pictures_preview"].includes(action) && data.operation?.fingerprint) {
      const op = data.operation, mine = action === "owners_preview";
      setupAction = mine ? "owners_on" : "pictures_on";
      setupFingerprint = op.fingerprint;
      el("trustAddresses").textContent = mine ? op.addresses.join("\n") :
        [op.owners.length && "Moje adresy bez kopie\n" + op.owners.join("\n"),
         op.members.length && "Rodinné adresy\n" + op.members.join("\n") + "\nKopie · " + op.copy,
         "Jen nové přímé žádosti o jednu ilustraci bez příloh. Do ChatGPT půjde krátký popis. Po potvrzení příjmu odejde výsledek automaticky. Nejvýše 3 zadání za 60 minut celkem pro všechny adresy."].filter(Boolean).join("\n\n");
      el("enableTrust").textContent = mine ? "Potvrdit moje adresy" : "Zapnout automatické obrázky";
      el("trustSetup").hidden = false;
    }
    control("receipts_on").hidden = !canSend || !data.terra || data.receipts || Boolean(data.writer_error);
    control("receipts_off").hidden = !data.receipts;
    if (!canSend || data.family || action === "family_off") clearFamily();
    if (action === "family_preview" && data.operation?.fingerprint) {
      familyFingerprint = data.operation.fingerprint;
      el("familySetup").hidden = false;
      el("familyAddresses").textContent = data.operation.members.join("\n") + "\nKopie · " + data.operation.copy;
    }
    el("queue").hidden = !live || !data.terra;
    for (const [id,label] of Object.entries(queueNames)) {
      el(id).textContent = label + " · " + data.rows.filter(row => row[id]).length;
    }
    control("connect").hidden = !live || (ready && (!data.blocked || retryKey));
    control("refresh").hidden = !demo && !canRead;
    control("more").hidden = !canRead || !data.more;
    control("pause").hidden = !ready || data.paused;
    control("resume").hidden = !ready || !data.paused;
    el("settings").hidden = !live;
    el("policy").textContent = data.strict ? "Zapnutá jsou jen metadata. Těla zpráv se nestahují."
      : data.terra ? "Náhledy a čtení každých 5 minut jsou povolené. Volba Pouze metadata vypne Terru a odstraní hodnocení."
      : "Malé zprávy lze otevřít na vyžádání. Text se trvale neukládá.";
    control("strict").hidden = data.strict;
    control("content").hidden = !data.strict;
    control("clear").hidden = !data.rows.length;
    control("disconnect").hidden = !ready && !data.error;
    for (const button of document.querySelectorAll("[data-action]")) {
      button.disabled = busy && !["pause","disconnect","disable","terra_disable","receipts_off","family_off",
        "writer_off"].includes(button.dataset.action);
    }
    const terra = data.terra;
    el("terra").hidden = !ready;
    el("terraStatus").textContent = !terra ? "Terra · čtení každých 5 minut je vypnuté"
      : "Terra · " + (data.paused || data.error ? "čtení pozastaveno"
        : terra.error ? "kontrola nedokončena, ověř Codex a Klíčenku"
        : terra.reading ? "čtu nové zprávy" : "každých 5 minut · další kontrola " + date(terra.next))
        + (terra.checked ? " · poslední kontrola schránky " + date(terra.checked) : "");
    if (terra || !ready || data.paused || data.error) el("trainingOff").checked = false;
    el("terraConsent").hidden = Boolean(terra) || !canRead || Boolean(data.error);
    control("terra_enable").disabled = busy || !el("trainingOff").checked;
    control("terra_disable").hidden = !terra;
    if (data.detail?.current_ref) current = data.detail.current_ref;
    const previous = selectedRow();
    if (inbox?.mode !== data.mode || off) resetFilter();
    inbox = {rows: data.rows, busy, canSend, mode: data.mode, connected: ready, paused: data.paused, last: data.last};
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
      showPicture(selected, data, action);
      el("resolveReview").hidden = !(selected.attention || selected.approval || selected.manual || selected.task);
      el("verifyDelivery").hidden = !canSend || !awaitingCheck(selected);
      if (selected.delivery || awaitingCheck(selected) || !canSend) clearApproval();
      const note = [receiptLabel(selected), documentStates[selected.work_status],
        !selected.work_status && sentLabels[selected.delivery],
        selected.work_status && selected.delivery && selected.delivery !== "accepted" && sentLabels[selected.delivery],
        !selected.work_status && selected.task && selected.receipt === "accepted" && promised[selected.receipt_kind],
        selected.is_owner && "Ověřená adresa vlastníka",
        selected.task && "Úkol čeká na vyřízení.",
        selected.notification_failed && "Oznámení na Macu se nepodařilo zobrazit.",
        selected.attention && "Tato zpráva vyžaduje tvoji pozornost.",
        selected.manual && "Odpověď vyžaduje ruční kontrolu."].filter(Boolean).join(" · ");
      el("deliveryState").hidden = !note;
      el("deliveryState").textContent = note;
      el("warning").hidden = !selected.warnings.length;
      el("warning").textContent = selected.warnings.join("\n");
      el("workspace").hidden = typeof selected.can_write !== "boolean";
      if (!el("workspace").hidden) showWork(selected, data, action);
    }
    clearTimeout(timer);
    if (busy || (ready && !data.paused && !data.blocked)) {
      timer = setTimeout(() => request("status"), busy ? 1000 :
        selected?.picture === "running" || ["waiting","running"].includes(selected?.work_status) ? 3000 : 30000);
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
    if (action !== "status") clearPicture();
    if (!["status","preview_reply"].includes(action)) clearApproval();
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
