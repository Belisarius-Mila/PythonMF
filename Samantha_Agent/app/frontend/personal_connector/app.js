'use strict';
const el = id => document.getElementById(id);
let nativeReady = false, nativeTextReady = false, previewsReady = false;
let downloadsEnabled = false;
let busy = false, connectorEnabled = false, connectorConfigured = false, draft = null, handoff = null;
let lastOperation = null;
try { lastOperation = JSON.parse(sessionStorage.getItem('connector-last-operation') || 'null'); } catch { /* No private text or phone is stored in browser storage. */ }
function remember(kind, request_id, draft_id) {
  lastOperation = {kind, request_id, draft_id};
  try { sessionStorage.setItem('connector-last-operation', JSON.stringify(lastOperation)); } catch { /* The in-memory receipt still remains usable. */ }
}
async function request(path, data, binary=false) {
  const response = await fetch('/api/personal-connector/' + path, {cache:'no-store', ...(data === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})});
  if (!response.ok) {
    let message = 'Výsledek není potvrzený. Ověř původní operaci; text zůstává zachovaný.';
    try { message = (await response.json()).message || message; } catch { /* Never retry a POST. */ }
    throw new Error(message);
  }
  return binary ? response.blob() : response.json();
}
let sendPolicy = {};
const waScopes = ['text','photo','video','document','multiple'];
function policyControls() {
  const automatic = el('waPermissionMode').value === 'auto';
  el('waCheckSelf').disabled = el('waAddContact').disabled = busy || !connectorEnabled;
  el('waTextOnly').disabled = busy || !connectorEnabled || !el('waPermissionTarget').value;
  el('waScopes').hidden = !automatic;
  el('waMaster').disabled = busy || !connectorEnabled || (!sendPolicy.enabled && !el('waMasterCheck').checked);
  el('waSavePermission').disabled = busy || !connectorEnabled || !el('waPermissionTarget').value ||
    (automatic && !waScopes.some(k=>k!=='multiple' && el('waScope_'+k).checked));
  el('waSaveFolder').disabled = busy || !connectorEnabled || (el('waFolder').value==='downloads' && !downloadsEnabled);
}
function loadPermission() {
  const grant=sendPolicy.recipients?.[el('waPermissionTarget').value];
  el('waPermissionMode').value=grant?.mode || 'manual';
  for(const k of waScopes) el('waScope_'+k).checked=!!grant?.allow.includes(k);
  policyControls();
}
function loadFolder() {
  const grants=sendPolicy.directories?.[el('waFolder').value] || [];
  el('waImports').hidden=el('waFolder').value!=='chatgpt';
  for(const k of ['photo','video','document'])el('waFolder_'+k).checked=grants.includes(k);
  policyControls();
}
function renderPolicy(wa) {
  sendPolicy=wa.send_policy || {};
  el('waMasterState').textContent=sendPolicy.enabled ?
    'Automatické odesílání je zapnuté pro povolené příjemce.' : 'Automatické odesílání je vypnuté.';
  if (!wa.auto_text_ready) el('waMasterState').textContent+=' Automatické odesílání textů čeká na ověření adaptéru.';
  if (!connectorEnabled) el('waSelfStatus').textContent='';
  el('waMasterCheck').checked=false;
  el('waMasterReview').hidden=!!sendPolicy.enabled;
  el('waMaster').textContent=sendPolicy.enabled?'Vypnout automatické odesílání':'Zapnout automatické odesílání';
  const select=el('waPermissionTarget'), selected=select.value;
  select.replaceChildren(new Option('Vyber příjemce',''));
  const targets=wa.contacts.map(c=>[c.contact_id,c.alias+' · '+c.phone_hint]);
  for(const g of wa.search_groups||[])targets.push([g.group_id,g.alias+' · skupina']);
  const rows=el('waRecipients');
  rows.replaceChildren();
  const names={text:'text',photo:'fotografie',video:'videa',document:'dokumenty',multiple:'více příloh'};
  if(!targets.length) rows.textContent='Zatím není vybraný žádný příjemce.';
  for(const [id,title] of targets){
    select.append(new Option(title,id));
    const grant=sendPolicy.recipients?.[id];
    const row=document.createElement('div'), label=document.createElement('span');
    const edit=document.createElement('button'), mode=document.createElement('small');
    label.textContent=title;
    mode.textContent=grant?.mode==='blocked'?'Odesílání zakázáno':
      grant?.mode==='auto'?'Automaticky · '+grant.allow.map(k=>names[k]).join(', '):
      (wa.search_groups||[]).some(g=>g.group_id===id)&&!grant?'Jen vyhledávání':'Ruční potvrzení';
    label.append(mode);
    edit.textContent='Upravit';
    edit.type='button';
    edit.addEventListener('click',()=>selectPermission(id));
    row.append(label,edit);rows.append(row);
  }
  select.value=targets.some(([id])=>id===selected)?selected:'';
  loadPermission();loadFolder();
}
function selectPermission(id) {
  el('waPermissionTarget').value=id;
  loadPermission();
  el('waPolicyNotice').textContent='';
  el('waPermissionEditor').scrollIntoView?.({block:'center'});
  el('waPermissionMode').focus?.({preventScroll:true});
}
el('waTextOnly').addEventListener('click',()=>{
  if (!el('waPermissionTarget').value) return;
  el('waPermissionMode').value='auto';
  for (const k of waScopes) el('waScope_'+k).checked=k==='text';
  policyControls();
  el('waPolicyNotice').textContent='Zkontroluj příjemce a ulož změnu. Automaticky bude povolený jen text.';
});
el('waAddContact').addEventListener('click',()=>{
  el('waPairing').open=true;
  el('waPairing').scrollIntoView?.({block:'center'});
  el('contactAlias').focus?.({preventScroll:true});
});
el('waCheckSelf').addEventListener('click',()=>run(async()=>{
  const status=el('waSelfStatus');
  status.textContent='Ověřuji vlastní účet ve WhatsAppu…';
  try {
    const result=await request('control',{action:'wa_check_self',confirmed:true});
    if(result.self_verified!==true || result.sends_performed!==0) throw new Error('Účet se nepodařilo ověřit.');
    return status.textContent='Vlastní chat ověřen. Zpráva neodešla a povolení k odeslání se nezměnilo.';
  } catch(error) {
    status.textContent=error.message;
    throw error;
  }
}));
function updatePolicy(body) {
  return run(async()=>{
    el('waPolicyNotice').textContent='';
    try {
      await request('control',{...body,request_id:crypto.randomUUID(),confirmed:true});
      el('waPolicyNotice').textContent='Oprávnění uloženo.';
      draft=null;clearHandoff();el('waPreview').hidden=true;
    } catch(error) {
      el('waPolicyNotice').textContent=error.message;
      throw error;
    }
  });
}
el('waPermissionTarget').addEventListener('change',()=>selectPermission(el('waPermissionTarget').value));
el('waPermissionMode').addEventListener('change',policyControls);
el('waMasterCheck').addEventListener('change',policyControls);
for(const k of waScopes)el('waScope_'+k).addEventListener('change',policyControls);
el('waFolder').addEventListener('change',loadFolder);
el('waMaster').addEventListener('click',()=>{
  if(!sendPolicy.enabled && !el('waMasterCheck').checked)return;
  return updatePolicy({action:'wa_master',enabled:!sendPolicy.enabled});
});
el('waSavePermission').addEventListener('click',()=>updatePolicy({action:'wa_permission',
  recipient_id:el('waPermissionTarget').value,mode:el('waPermissionMode').value,
  allow:el('waPermissionMode').value==='auto'?waScopes.filter(k=>el('waScope_'+k).checked):[]}));
el('waSaveFolder').addEventListener('click',()=>updatePolicy({action:'wa_directory',
  directory:el('waFolder').value,allow:(el('waFolder').value==='chatgpt'?['photo','video','document']:['video','document']).filter(k=>el('waFolder_'+k).checked)}));
function canSendDraft() {
  if (!draft || draft.state !== 'prepared' || !connectorEnabled || !previewsReady ||
      !el('waReviewed').checked || draft.expires_at * 1000 <= Date.now() ||
      (lastOperation?.kind === 'send' && lastOperation.draft_id === draft.draft_id)) return false;
  if(typeof draft.native_ready==='boolean')return draft.native_ready;
  return draft.attachments.length === 0 ? nativeTextReady && Boolean(draft.text.trim())
                                        : nativeReady && draft.attachments.length === 1;
}
function controls() {
  policyControls();
  el('archiveSelect').disabled = busy || !connectorEnabled || !el('archiveChat').value;
  el('archiveSave').disabled = busy || !connectorEnabled || !archivePlan || !el('archiveChecked').checked;
  el('analysisStart').disabled=busy || !connectorEnabled || !el('analysisChat').value || !el('analysisConfirm').checked;
  el('historyCheck').disabled = busy || !connectorEnabled;
  el('loadGroups').disabled = busy || !connectorEnabled;
  el('allowGroup').disabled = busy || !connectorEnabled || !el('groupChoice').value || !el('groupAlias').value.trim();
  el('pairContact').disabled = busy || !connectorEnabled;
  el('disableContact').disabled = busy || !connectorEnabled || !el('contact').value;
  el('prepareWa').disabled = busy || !connectorEnabled || !el('contact').value;
  el('confirmWa').disabled = busy || draft?.recipient.kind==='group' || !connectorEnabled || !draft || !el('waReviewed').checked || draft.expires_at * 1000 <= Date.now();
  el('sendWa').disabled = busy || !canSendDraft();
  el('cancelWa').disabled = busy || !draft;
  el('recoverWa').disabled = busy || !lastOperation;
  el('photos').disabled = busy || !connectorEnabled;
  el('downloadPhotos').disabled = busy || !connectorEnabled || !downloadsEnabled;
  el('enable_downloads').disabled = busy || !connectorEnabled || downloadsEnabled;
  el('disable_downloads').disabled = busy || !downloadsEnabled;
  el('enable_downloads').hidden = downloadsEnabled;
  el('disable_downloads').hidden = !downloadsEnabled;
}
function clearHandoff() { handoff = null; el('waHandoff').hidden = true; el('openWa').removeAttribute('href'); el('waDownloads').replaceChildren(); }
let archivePlan=null, historyScope, groupOptions = [];
function closeGroups() {
  groupOptions = [];
  el('groupPicker').hidden = true;
  el('groupChoice').replaceChildren();
  el('groupAlias').value = '';
}
function groupAction(callback) {
  return run(async () => {
    el('searchNotice').textContent = 'Ověřuji…';
    try { return el('searchNotice').textContent = await callback(); }
    catch (error) { el('searchNotice').textContent = error.message; throw error; }
  });
}
el('loadGroups').addEventListener('click', () => groupAction(async () => {
  closeGroups();
  const data = await request('control', {action:'list_search_groups'});
  groupOptions = data.groups;
  if (!groupOptions.length) return 'Žádná dostupná skupina.';
  const select = el('groupChoice');
  select.append(new Option('Vyber podle názvu a členů', ''));
  for (const item of groupOptions) {
    const title = item.title || 'Bez názvu';
    select.append(new Option([title, item.members + ' členů', item.preview].filter(Boolean).join(' · '), item.selection));
  }
  el('groupPicker').hidden = false;
  return 'Zkontroluj skupinu a zvol její název pro ChatGPT.';
}));
el('groupChoice').addEventListener('change', () => {
  el('groupAlias').value = groupOptions.find(item => item.selection === el('groupChoice').value)?.title || '';
  controls();
});
el('groupAlias').addEventListener('input', controls);
el('closeGroups').addEventListener('click', closeGroups);
el('allowGroup').addEventListener('click', () => groupAction(async () => {
  await request('control',{action:'enable_group_search', selection:el('groupChoice').value,
    alias:el('groupAlias').value.trim(), confirmed:true});
  closeGroups();
  return 'Vyhledávání ve skupině je povolené.';
}));
function mediaButton(whatsapp, id) {
  const button = document.createElement('button');
  const enabled = (whatsapp.media_search || []).includes(id);
  button.type = 'button';
  button.textContent = enabled ? 'Vypnout přílohy a náhledy' : 'Povolit přílohy a náhledy v ChatGPT';
  button.addEventListener('click', () => groupAction(async () => {
    await request('control',{action:enabled ? 'disable_media_search' : 'enable_media_search',
      grant_id:id,confirmed:true});
    return enabled ? 'Hledání příloh je vypnuté.' : 'Přílohy a náhledy jsou pro tento chat povolené.';
  }));
  return button;
}
async function refresh() {
  const state = await request('status');
  connectorEnabled = state.enabled; connectorConfigured = state.configured;
  if (!connectorConfigured) el('folderSettings').open = true;
  if (downloadsEnabled && !state.downloads_enabled) {
    el('results').replaceChildren();
    if (draft?.attachments.some(item => item.directory === 'downloads')) {
      draft = null; clearHandoff(); el('waPreview').hidden = true; el('waAttachments').replaceChildren();
    }
  }
  downloadsEnabled = state.downloads_enabled === true;
  el('downloadsStatus').textContent = downloadsEnabled ? 'Čtení je povolené.' :
    (connectorEnabled ? 'Čtení je vypnuté.' : 'Nejprve nastav výchozí složku a povol čtení.');
  el('status').textContent = state.enabled ? 'Čtení na Macu je povolené. ' + (state.cloud_connected ? 'Spojení s pluginem je čerstvě ověřené.' : 'Spojení s pluginem není aktivní nebo vypršelo.') : 'Konektor je vypnutý. Cloud není propojený.';
  el('folder').textContent = state.folder || 'Žádná';
  el('enable').disabled = busy || !state.configured || state.enabled;
  const whatsapp = await request('whatsapp/state');
  renderPolicy(whatsapp);
  const scope=JSON.stringify([whatsapp.search_contacts,whatsapp.search_groups,whatsapp.media_search]);
  if (!connectorEnabled || scope!==historyScope) {
    clearHistoryReport(); clearArchivePlan(); el('archiveNotice').textContent='';
    el('analysisConfirm').checked=false; el('analysisNotice').textContent='';
  }
  archiveChoices(whatsapp);
  historyScope=scope;
  if (!connectorEnabled) closeGroups();
  const groups = el('searchGroups');
  groups.replaceChildren();
  for (const group of whatsapp.search_groups || []) {
    const row = document.createElement('p'), button = document.createElement('button');
    row.textContent = group.alias + ' · Povoleno ';
    button.type = 'button';
    button.textContent = 'Odebrat přístup';
    button.addEventListener('click', () => groupAction(async () => {
      await request('control',{action:'disable_group_search',group_id:group.group_id,confirmed:true});
      return 'Přístup ke skupině byl odebrán.';
    }));
    row.append(button, mediaButton(whatsapp, group.group_id)); groups.append(row);
  }
  const search = el('searchContacts');
  search.replaceChildren();
  if (!whatsapp.contacts.length) search.textContent = connectorEnabled ?
    'Nejdřív níže spáruj kontakt.' : 'Nejdřív zapni konektor.';
  for (const contact of whatsapp.contacts) {
    const enabled = (whatsapp.search_contacts || []).includes(contact.contact_id);
    const row = document.createElement('p'), button = document.createElement('button');
    row.textContent = contact.alias + ' · ' + contact.display_name + ' · ' + contact.phone_hint +
      (enabled ? ' · Povoleno ' : ' · Vypnuto ');
    button.type = 'button';
    button.textContent = enabled ? 'Odebrat přístup' : 'Povolit hledání z ChatGPT';
    button.addEventListener('click', () => run(async () => {
      el('searchNotice').textContent = 'Ověřuji…';
      try {
        await request('control',{action:enabled ? 'disable_search' : 'enable_search',
          contact_id:contact.contact_id, confirmed:true});
        return el('searchNotice').textContent = enabled ? 'Přístup byl odebrán.' : 'Hotovo. Teď se můžeš ptát v ChatGPT.';
      } catch (error) {
        el('searchNotice').textContent = error.message;
        throw error;
      }
    }));
    row.append(button);
    if (enabled) row.append(mediaButton(whatsapp, contact.contact_id));
    search.append(row);
  }
  nativeReady = whatsapp.native_sender_ready === true;
  nativeTextReady = whatsapp.native_text_ready === true;
  const modes = [nativeTextReady && 'samotný text', nativeReady && 'fotografie s textem i bez něj'].filter(Boolean);
  el('waStatus').textContent = (whatsapp.prepare_available ? 'Příprava zpráv je povolená. ' : 'Příprava zpráv je vypnutá. ') +
    (modes.length ? 'Po kontrole můžeš odeslat tyto zprávy — ' + modes.join(', ') + '.' :
      'Odesílací adaptér čeká na ověření. Po kontrole můžeš otevřít WhatsApp a dokončit zprávu ručně.');
  const selected = el('contact').value;
  el('contact').replaceChildren(new Option('Vyber spárovaný kontakt', ''));
  for (const contact of whatsapp.contacts) el('contact').append(new Option(`${contact.alias} · ${contact.display_name} · ${contact.phone_hint}`,contact.contact_id));
  if (whatsapp.contacts.some(contact => contact.contact_id === selected)) el('contact').value = selected;
  const pending = await request('whatsapp/pending');
  el('pendingDrafts').replaceChildren();
  for (const item of pending.drafts || []) { const button=document.createElement('button'); button.type='button'; button.textContent=(item.recipient?.display_name || 'Návrh') + ' · počet příloh ' + item.attachments.length; button.disabled=busy; button.addEventListener('click',()=>run(async()=>{await showDraft(item.draft_id);return 'Zkontroluj celý návrh před potvrzením.';})); el('pendingDrafts').append(button); }
  if (!connectorEnabled) clearHandoff();
  controls();
}
async function run(action) {
  if (busy) return;
  busy = true;
  document.querySelectorAll('button').forEach(button => button.disabled = true);
  el('message').textContent = 'Zpracovávám…';
  try { el('message').textContent = (await action()) || 'Hotovo. Konektor nic neodeslal.'; }
  catch (error) { el('message').textContent = error.message; }
  finally {
    try { await refresh(); }
    catch { connectorEnabled = false; clearHandoff(); el('status').textContent = 'Aktuální stav není ověřený.'; }
    busy = false;
    document.querySelectorAll('button').forEach(button => button.disabled = false);
    el('enable').disabled = !connectorConfigured || connectorEnabled;
    controls();
  }
}
for (const action of ['configure','enable','disable','enable_downloads','disable_downloads']) {
  el(action).addEventListener('click', () => run(async () => {
    await request('control',{action,confirmed:true,...(action === 'configure' ? {root:el('root').value} : {})});
    clearHandoff(); draft = null; el('waPreview').hidden = true; el('waAttachments').replaceChildren(); el('results').replaceChildren();
    if (action === 'configure') el('root').value = '';
    if (action === 'enable_downloads') return 'Přístup ke Staženým souborům je povolený.';
    if (action === 'disable_downloads') return 'Přístup ke Staženým souborům byl odebrán.';
  }));
}
el('refresh').addEventListener('click', () => run(async () => {}));
el('contact').addEventListener('change', controls);
el('waReviewed').addEventListener('change', controls);
function listPhotos(directory_id) {
  return run(async () => {
    el('results').replaceChildren();
    const result = await request('photos',{directory_id,limit:3});
    const folder = directory_id === 'downloads' ? 'Stažené soubory' : 'Výchozí složka';
    for (const file of result.files) {
      const li = document.createElement('li'), label = document.createElement('label'), box = document.createElement('input'), text = document.createElement('span');
      box.type = 'checkbox'; box.className = 'photoChoice'; box.value = file.file_id;
      text.textContent = folder + ' · ' + file.name;
      label.className = 'photoLabel'; label.append(box,text); li.append(label); el('results').append(li);
    }
    return `${folder} · Počet fotografií ${result.count}. Počet odmítnutých souborů ${result.rejected_non_photos}.`;
  });
}
el('photos').addEventListener('click', () => listPhotos('documents'));
el('downloadPhotos').addEventListener('click', () => listPhotos('downloads'));
el('pairContact').addEventListener('click', () => run(async () => {
  if (!el('contactVerified').checked) throw new Error('Nejprve ověř číslo přímo ve WhatsAppu a zaškrtni potvrzení.');
  const request_id = crypto.randomUUID(); remember('pair',request_id);
  const contact = await request('whatsapp/contact',{request_id,confirmed:true,alias:el('contactAlias').value,display_name:el('contactName').value,phone:el('contactPhone').value});
  el('contactPhone').value = ''; el('contactVerified').checked = false;
  await refresh(); el('contact').value = contact.contact_id;
  el('waPairing').open=false;
  selectPermission(contact.contact_id);
}));
el('disableContact').addEventListener('click', () => run(async () => {
  const request_id = crypto.randomUUID(); remember('unpair',request_id);
  await request('whatsapp/contact-disable',{request_id,confirmed:true,contact_id:el('contact').value});
  clearHandoff();
}));
async function showDraft(draft_id) {
  previewsReady = false; el('waReviewed').checked = false;
  const next = await request('whatsapp/drafts/' + encodeURIComponent(draft_id));
  draft = next; clearHandoff();
  el('waPreview').hidden = false;
  el('waRecipient').textContent = draft.recipient.display_name+' · '+(draft.recipient.kind==='group' ?
    'skupina, počet členů '+draft.recipient.members : draft.recipient.phone);
  el('waBody').textContent = draft.text;
  el('waExpiry').textContent = `Platnost do ${new Date(draft.expires_at * 1000).toLocaleTimeString()}. ${draft.attachment_count} příloh.`;
  el('waAttachments').replaceChildren();
  for (const [index,file] of draft.attachments.entries()) {
    const li = document.createElement('li'); li.textContent = `${file.directory === 'downloads' ? 'Stažené soubory' : 'Výchozí složka'} · ${file.name} (${file.size_bytes} B)`;
    el('waAttachments').append(li);
    if(file.kind && file.kind!=='photo'){
      li.textContent+=' · '+(file.kind==='video'?'video':'dokument')+' · SHA-256 '+file.sha256;
      continue;
    }
    const preview=await request('whatsapp/preview-photo',{draft_id:draft.draft_id,digest:draft.digest,index});
    if (preview.mime_type !== 'image/jpeg' || typeof preview.data !== 'string' || preview.data.length > 88000 || !/^[A-Za-z0-9+/]+={0,2}$/.test(preview.data)) throw new Error('Náhled fotografie není ověřený; odeslání je zablokované.');
    const image=document.createElement('img'); image.alt='Náhled přílohy: '+file.name; image.src='data:image/jpeg;base64,'+preview.data;
    li.append(image);
    if (typeof image.decode === 'function') await image.decode();
  }
  previewsReady = true;
  el('waReviewed').checked = false;
}
el('prepareWa').addEventListener('click', () => run(async () => {
  clearHandoff();
  const request_id = crypto.randomUUID(); remember('prepare',request_id);
  const file_ids = [...document.querySelectorAll('.photoChoice:checked')].map(box => box.value);
  const result = await request('whatsapp/prepare',{request_id,contact_id:el('contact').value,text:el('waText').value,file_ids});
  remember('prepare',request_id,result.draft_id); await showDraft(result.draft_id);
}));
el('confirmWa').addEventListener('click', () => run(async () => {
  if (!draft || !el('waReviewed').checked) throw new Error('Nejprve zkontroluj celý náhled a potvrď ho.');
  const request_id = lastOperation?.kind === 'confirm' && lastOperation.draft_id === draft.draft_id ? lastOperation.request_id : crypto.randomUUID();
  remember('confirm',request_id,draft.draft_id);
  handoff = await request('whatsapp/confirm',{request_id,confirmed:true,draft_id:draft.draft_id,digest:draft.digest});
  const url = new URL(handoff.chat_url);
  if (url.protocol !== 'https:' || url.hostname !== 'wa.me' || !/^\/[1-9][0-9]{6,14}$/.test(url.pathname) || url.search || url.hash) throw new Error('Odkaz na chat nebyl potvrzený.');
  if ('+' + url.pathname.slice(1) !== draft.recipient.phone) throw new Error('Příjemce se změnil.');
  el('openWa').href = url.href; el('waHandoff').hidden = false;
  el('waDownloads').replaceChildren();
  draft.attachments.forEach((file,index) => {
    const button = document.createElement('button'); button.textContent = `Stáhnout pro vložení: ${file.name}`;
    button.addEventListener('click', () => run(async () => {
      const blob = await request('whatsapp/attachment',{draft_id:draft.draft_id,grant:handoff.grant,index},true);
      const objectUrl = URL.createObjectURL(blob), anchor = document.createElement('a');
      anchor.href = objectUrl; anchor.download = file.name; document.body.append(anchor); anchor.click(); anchor.remove();
      setTimeout(() => URL.revokeObjectURL(objectUrl),1000);
      return 'Příloha je připravená ke stažení. Do vybraného chatu ji vlož ručně.';
    })); el('waDownloads').append(button);
  });
  // The trusted handoff contains the number only. Never put message text in a URL.
  window.location.assign('whatsapp://send?phone=' + url.pathname.slice(1));
  return 'Pokud se WhatsApp neotevřel, použij odkaz na chat. Před ručním odesláním zkontroluj příjemce a obsah.';
}));
el('copyWa').addEventListener('click', () => run(async () => { if (!draft || !handoff) throw new Error('Nejprve potvrď náhled.'); await navigator.clipboard.writeText(draft.text); return 'Text zkopírovaný. Ve WhatsAppu ho vlož a zkontroluj.'; }));
el('cancelWa').addEventListener('click', () => run(async () => {
  if (!draft) return;
  const request_id = crypto.randomUUID(); remember('cancel',request_id,draft.draft_id);
  await request('whatsapp/cancel',{request_id,confirmed:true,draft_id:draft.draft_id});
  clearHandoff(); draft = null; el('waPreview').hidden = true;
}));
el('recoverWa').addEventListener('click', () => run(async () => {
  if (!lastOperation) throw new Error('Původní ID operace není dostupné.');
  if (lastOperation.kind === 'send') {
    const result=await request('whatsapp/sends/'+encodeURIComponent(lastOperation.request_id));
    return result.state==='sent' ? 'Původní odeslání je potvrzené. Nic se neopakovalo.' : 'Původní odeslání není potvrzené ('+(result.state || 'nezapsané')+'). Zkontroluj WhatsApp; nic znovu neposílám.';
  }
  const operation = await request('whatsapp/operations/' + encodeURIComponent(lastOperation.request_id));
  if (['prepare','confirm'].includes(operation.kind)) { remember(operation.kind,lastOperation.request_id,operation.target_id); await showDraft(operation.target_id); }
  return 'Původní operace byla zapsaná. Konektor nic neodeslal a nic automaticky neopakoval. Ruční odeslání ve WhatsAppu tady nesledujeme.';
}));
run(async () => {});

el('sendWa').addEventListener('click',()=>run(async()=>{
  if (!canSendDraft()) throw new Error('Zkontroluj celý návrh a ověření adaptéru pro tento typ zprávy.');
  const request_id=crypto.randomUUID(); remember('send',request_id,draft.draft_id);
  const result=await request('whatsapp/send',{request_id,confirmed:true,draft_id:draft.draft_id,digest:draft.digest});
  draft=null;el('waPreview').hidden=true;
  if (result.state === 'failed') return 'WhatsApp zprávu neodeslal. Pokus se nebude opakovat.';
  return result.state==='sent' ? 'WhatsApp potvrdil odeslání podle ověřeného výsledku.' : 'Výsledek není potvrzený. Původní odeslání se nesmí opakovat; ověř zprávu přímo ve WhatsAppu.';
}));

function historyNode(tag, text, css) {
  const node=document.createElement(tag);
  if (text !== undefined) node.textContent=text;
  if (css) node.className=css;
  return node;
}
function historyDate(iso) {
  if (!iso) return '—';
  return iso.slice(0,10).split('-').reverse().join('.')+(iso.length>10?' '+iso.slice(11,16):'');
}
function historyRow(parent, tag, cells) {
  const row=historyNode('tr');
  for (const cell of cells) row.append(historyNode(tag,String(cell)));
  parent.append(row);
}
function displayHistory(data) {
  const report=el('historyReport');
  report.replaceChildren();
  const labels={photo:'Fotografie',video:'Videa',audio:'Zvuk',document:'Dokumenty',sticker:'Nálepky',other:'Jiné formáty'};
  const total=data.chats.reduce((n,c)=>n+c.text.records,0);
  const items=data.chats.flatMap(c=>Object.values(c.media||{}));
  const sum=k=>items.reduce((n,x)=>n+x[k],0);
  report.append(historyNode('p','Texty v hledání '+total+' · Přílohy na Macu '+sum('local')+' z '+sum('records')+' · V hledání '+sum('searchable'),'history-stats'));
  report.append(historyNode('p','Kontrolované období '+historyDate(data.from_date)+' – '+historyDate(data.to_date)+'. Časy odeslání v Praze. Uvedené počty se týkají zpráv a příloh, stejný soubor se může vyskytovat vícekrát.'));
  for (const chat of data.chats) {
    const box=historyNode('details');
    const timeline=chat.rows;
    const range=x=>x.first ? historyDate(x.first)+' – '+historyDate(x.last) : 'bez datovaných záznamů';
    box.append(historyNode('summary',chat.alias+' · '+range(timeline)));
    box.append(historyNode('p',(chat.media?'Všechny řádky včetně systémových':'Pouze textové řádky')+' · '+timeline.records+' celkem, '+timeline.in_period+' v období.'));
    if (!timeline.in_period) box.append(historyNode('p','V tomto období není záznam už v místním zdroji. Zkontroluj historii na telefonu.','history-stats'));
    const scroller=historyNode('div',undefined,'history-table');
    scroller.tabIndex=0;
    const table=historyNode('table'),head=historyNode('thead'),body=historyNode('tbody');
    historyRow(head,'th',['Typ','V databázi','V hledání','Na Macu','V období','První','Poslední']);
    const add=(name,x,found,local)=>historyRow(body,'td',[name,x.records,found,local,x.in_period,historyDate(x.first),historyDate(x.last)]);
    add('Texty',chat.raw_text,chat.text.records,'—');
    const rows=Object.entries(chat.media||{});
    for (const [kind,item] of rows) {
      if (item.records || kind!=='other') add(labels[kind],item,item.searchable,item.local);
    }
    table.append(head,body); scroller.append(table); box.append(scroller);
    box.append(historyNode('p','Prohledávané texty · '+range(chat.text)+'. V období '+chat.text.in_period+'.'));
    if (chat.media) {
      const count=k=>rows.reduce((n,[,x])=>n+x[k],0);
      box.append(historyNode('p','Přílohy v období · '+count('in_period')+' v databázi, '+count('searchable_in_period')+' v hledání, '+count('local_in_period')+' místně dostupných.'));
      box.append(historyNode('p','Celá historie · Bez cesty k souboru '+count('no_path')+' · Neověřený soubor '+count('unverified')+' · Nesouhlasící nebo chybějící vazba '+count('bad_link')+'. Chybějící cesta nedokazuje smazání.','history-note'));
    } else box.append(historyNode('p','Přílohy nejsou pro tento chat povolené.'));
    for (const [type,x] of Object.entries(chat.imports||{})) {
      box.append(historyNode('p','Archiv · '+(type==='text'?'texty':'přílohy')+' · '+range(x)+' · Celkem '+x.records+' · V období '+x.in_period+
        ' · Před začátkem historie Macu '+(x.earlier_than_mac??'nelze porovnat')+' · Bez času '+x.undated,'history-stats'));
    }
    report.append(box);
  }
}
function clearHistoryReport() {
  el('historyReport').replaceChildren();
  el('historyNotice').textContent='';
}
for (const id of ['historyFrom','historyTo']) el(id).addEventListener('change',clearHistoryReport);
el('historyCheck').addEventListener('click',()=>run(async()=>{
  clearHistoryReport();
  const notice=el('historyNotice');
  const from=el('historyFrom'),to=el('historyTo');
  notice.textContent='Porovnávám záznamy a místní dostupnost souborů…';
  from.disabled=to.disabled=true;
  try {
    const data=await request('control',{action:'history_diagnostics',...(from.value?{from_date:from.value}:{}),...(to.value?{to_date:to.value}:{})});
    displayHistory(data);
    return notice.textContent='Ověřeno na Macu '+historyDate(data.checked_at)+' · Počet chatů '+data.chats.length+'. Rozbal chat pro podrobnosti.';
  } catch(error) {
    clearHistoryReport();
    notice.textContent=error.message;
    throw error;
  } finally { from.disabled=to.disabled=false; }
}));

function clearArchivePlan() {
  archivePlan=null;
  el('archivePlan').hidden=true;
  el('archiveChecked').checked=false;
  el('archiveSummary').textContent='';
  el('archiveSave').disabled=true;
}
function archiveChoices(wa) {
  const box=el('archiveChat'),current=box.value;
  const aliases=[...(wa.contacts||[]).filter(c=>(wa.search_contacts||[]).includes(c.contact_id)),...(wa.search_groups||[])].map(c=>c.alias);
  box.replaceChildren(new Option('Vyber odpovídající chat',''));
  for(const name of aliases) box.append(new Option(name,name));
  box.value=aliases.includes(current)?current:'';
  const analysis=el('analysisChat'),selected=analysis.value;
  const permitted=[...(wa.contacts||[]),...(wa.search_groups||[])]
    .filter(x=>(wa.media_search||[]).includes(x.group_id||x.contact_id)).map(x=>x.alias);
  analysis.replaceChildren(new Option('Vyber chat',''));
  for(const name of permitted) analysis.append(new Option(name,name));
  analysis.value=permitted.includes(selected)?selected:'';
}
for(const id of ['archiveChat','archiveOrder','archiveExternal','archiveMe']){
  el(id).addEventListener('change',()=>{clearArchivePlan();el('archiveNotice').textContent='';controls();});
}
el('archiveChecked').addEventListener('change',controls);
el('archiveSelect').addEventListener('click',()=>run(async()=>{
  clearArchivePlan();
  const notice=el('archiveNotice');
  notice.textContent='Dokonči výběr na Macu…';
  const fields=['archiveChat','archiveOrder','archiveMe','archiveExternal'];
  fields.forEach(id=>el(id).disabled=true);
  try{
    const plan=await request('control',{action:'archive_plan',alias:el('archiveChat').value,
      order:el('archiveOrder').value,me:el('archiveMe').value,external:el('archiveExternal').checked});
    archivePlan=plan;
    const when=plan.first?historyDate(plan.first)+' – '+historyDate(plan.last):'čas odeslání není znám';
    el('archiveSummary').textContent=[plan.alias,plan.input,when,plan.records+' záznamů',
      plan.media_records+' příloh',plan.files+' dostupných souborů',
      'Přílohy vynechané WhatsAppem '+plan.omitted,'Chybějící pojmenované soubory '+plan.missing_files,
      'Média nejvýše '+(plan.bytes/1048576).toFixed(1)+' MiB','Cíl '+plan.target,
      'Nepřiřazené soubory '+plan.unreferenced,'Přeskočené řádky '+plan.ignored,
      'Nejednoznačné časy při změně času '+plan.ambiguous_times].join(' · ');
    el('archivePlan').hidden=false;
    return notice.textContent='Před uložením zkontroluj výběr. Platí deset minut.';
  }catch(error){notice.textContent=error.message;throw error;}
  finally{fields.forEach(id=>el(id).disabled=false);}
}));
el('archiveSave').addEventListener('click',()=>run(async()=>{
  if (!archivePlan || !el('archiveChecked').checked || archivePlan.alias!==el('archiveChat').value) return;
  const token=archivePlan.token,notice=el('archiveNotice');
  clearArchivePlan();
  notice.textContent='Ověřuji soubory a ukládám archiv…';
  try{
    const data=await request('control',{action:'archive_import',token,confirmed:true});
    clearHistoryReport();
    return notice.textContent=data.alias+' · Nové záznamy '+data.added+' · Doplněné '+data.updated+' · Beze změny '+data.unchanged+'. Výsledek porovnej v diagnostice.';
  }catch(error){notice.textContent=error.message;throw error;}
}));

const analysisFields=['analysisChat','analysisKind','analysisSpeech','analysisCount'];
let stopAnalysis=false;
function analysisControls(){
  const kind=el('analysisKind').value;
  el('analysisAll').disabled=kind!=='visual_photo';
  if(kind!=='visual_photo' && el('analysisCount').value==='all') el('analysisCount').value='1';
  el('analysisStop').textContent=kind==='visual_photo'?'Zastavit po aktuální dávce':'Zastavit po aktuální příloze';
  if(kind!=='video') el('analysisSpeech').checked=kind==='audio';
  el('analysisSpeech').disabled=kind!=='video';
  el('analysisConfirm').checked=false;
  controls();
}
for(const id of analysisFields) el(id).addEventListener('change',analysisControls);
analysisControls();
el('analysisConfirm').addEventListener('change',controls);
el('analysisStop').addEventListener('click',()=>{stopAnalysis=true; el('analysisStop').disabled=true;});
async function indexPictures(alias,limit,notice){
  let after='',indexed=0,cached=0,unavailable=0,skipped=0,attempted=0;
  const summary=()=>alias+' · Nově v indexu '+indexed+' · Už zpracováno '+cached+
    ' · Nedostupné nebo nepodporované '+unavailable+' · Přeskočeno '+skipped+'.';
  do {
    notice.textContent=summary()+' Porovnávám další fotky na Macu…';
    const result=await request('control',{action:'archive_analyze',alias,media_type:'visual_photo',
      confirmed:true,limit:Math.min(20,limit-attempted),after});
    indexed+=result.indexed; cached+=result.cached; skipped+=result.skipped;
    unavailable+=result.unavailable; attempted+=result.attempted;
    if(result.after && (result.after===after || !result.attempted)) throw new Error('Dávka se neposunula. Indexování zastaveno.');
    after=result.after;
  } while(after && !stopAnalysis && attempted<limit);
  notice.textContent=summary()+(stopAnalysis?' Zastaveno.':after?' Dávka hotova. Další fotky zbývají.':' Výběr dokončen.');
}
el('analysisStart').addEventListener('click',()=>run(async()=>{
  const alias=el('analysisChat').value,notice=el('analysisNotice');
  const visual=el('analysisKind').value==='visual_photo';
  const allPhotos=visual && el('analysisCount').value==='all';
  const limit=allPhotos?Infinity:Number(el('analysisCount').value);
  if(!el('analysisConfirm').checked || !alias || (!allPhotos && ![1,5,20].includes(limit))) return;
  const payload={action:'archive_analyze',alias,media_type:el('analysisKind').value,
    speech:el('analysisSpeech').checked,confirmed:true};
  stopAnalysis=false;
  let processed=0,scenes=0,vectors=0,transcripts=0;
  const summary=()=>alias+' · Zpracováno '+processed+' · Záběry '+scenes+' · Významové hledání '+vectors+' · Přepisy '+transcripts+'.';
  [...analysisFields,'analysisConfirm'].forEach(id=>el(id).disabled=true);
  el('analysisStop').hidden=limit===1;el('analysisStop').disabled=false;
  try {
    if(visual) return await indexPictures(alias,limit,notice);
    while(processed<limit && !stopAnalysis) {
      notice.textContent=summary()+' Zpracovávám další přílohu…';
      const result=await request('control',payload);
      if(!result.indexed) return notice.textContent=summary()+' Další podporované soubory teď nejsou dostupné.';
      processed++; scenes+=result.scenes;
      if(result.semantic) vectors++;
      if(result.speech) transcripts++;
    }
    return notice.textContent=summary()+(stopAnalysis?' Zastaveno.':'');
  }catch(error){notice.textContent=(visual?notice.textContent:summary())+' '+error.message;throw error;}
  finally{
    el('analysisStop').hidden=true;
    [...analysisFields,'analysisConfirm'].forEach(id=>el(id).disabled=false);
    analysisControls();
  }
}));
