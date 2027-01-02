(() => {
'use strict';
class Selection {
  constructor() { this.ids = new Set(); this.epoch = 0; }
  reset() { this.ids.clear(); return ++this.epoch; }
  toggle(id, checked) { if (checked && this.ids.size >= 20 && !this.ids.has(id)) return false; checked ? this.ids.add(id) : this.ids.delete(id); return true; }
  snapshot() { return [...this.ids]; }
  current(epoch) { return epoch === this.epoch; }
}
function canConfirm(ticket, value) { return Boolean(ticket && ticket.brake === value); }
function shareSupported(nav, files) { try { return Boolean(nav.share && nav.canShare && nav.canShare({files})); } catch (_) { return false; } }
function periodBounds(startMonth, startYear, endMonth, endYear) {
  function bound(month, year, last) {
    if (!/^(0[1-9]|1[0-2])$/.test(month) || !/^[0-9]{4}$/.test(year) || Number(year) < 1) throw new Error('Vyber měsíc a zadej čtyřmístný rok.');
    const y = Number(year), m = Number(month), leap = y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
    const days = [31,leap ? 29:28,31,30,31,30,31,31,30,31,30,31];
    return year + '-' + month + '-' + (last ? String(days[m-1]).padStart(2,'0'):'01');
  }
  const start = bound(startMonth,startYear,false), end = bound(endMonth,endYear,true);
  if (start > end) throw new Error('Začátek období je za jeho koncem.');
  return {start,end};
}
if (typeof module !== 'undefined') module.exports = {Selection, canConfirm, shareSupported, periodBounds};
if (typeof document === 'undefined') return;
const $ = id => document.getElementById(id), selection = new Selection();
const currentMonth = new Date();
$('startMonth').value = '01'; $('startYear').value = '2000';
$('endMonth').value = String(currentMonth.getMonth()+1).padStart(2,'0'); $('endYear').value = String(currentMonth.getFullYear());

let tab = 'results', results = [], tray = [], query = null, hasMore = false, offset = 0;
let reviewData = null, reviewPage = 0, reviewBusy = false, reviewEpoch = 0, reviewStamp = '';
let markedMode = false, markedPage = 0, reviewPreparing = false, retrySubmitting = false;
let reviewWrites = Promise.resolve(), selectedBatch = null;
const reviewBatchSize = 20;
let ticket = null, deleteRequest = null, preparedShare = null, seenJobs = new Map(), polling = false, searchBusy = false, searchEpoch = 0, rendered = '';
const jobLabels = {review_verify:'Porovnání souborů originálů', review:'Příprava fotografií ke kontrole',review_retry:'Opakované načtení náhledů',search:'Hledání a příprava náhledů', original:'Příprava originálů',authorize:'Přístup k Fotkám',delete:'Smazání z iCloudu',delete_copies:'Smazání pracovních kopií',verify_delete:'Ověření původního smazání'};
const statusLabels = {queued:'Čeká',running:'Pracuje na Macu',done:'Hotovo',not_started:'Vráceno k potvrzení',awaiting_start:'Připravený rozsah',paused:'Zastaveno',partial:'Neúplný výsledek',failed:'Nedokončeno',uncertain:'Výsledek vyžaduje ověření'};
function message(value) { $('message').textContent = value; }
async function api(path, data) {
  const response = await fetch('/api/photos/' + path, {method:data === undefined ? 'GET':'POST',credentials:'same-origin',cache:'no-store',headers:data === undefined ? {}:{'Content-Type':'application/json'},body:data === undefined ? undefined:JSON.stringify(data)});
  const value = await response.json();
  if (!response.ok) { throw Object.assign(new Error(value.message || 'Požadavek se nedokončil.'),{status:response.status}); }
  return value;
}
function list() { return tab === 'tray' ? tray : results; }
function selectedCards() { const all = new Map([...tray,...results].map(x => [x.id,x])); return selection.snapshot().map(x => all.get(x)).filter(Boolean); }
function thumb(card) { const image = document.createElement('img'); image.src = '/api/photos/file/' + card.id + '/thumb'; image.alt = 'Náhled fotografie'; image.loading = 'lazy'; image.referrerPolicy = 'no-referrer'; return image; }
function selectionChanged() {
  const cards = selectedCards(), count = cards.length;
  $('selectionBar').hidden = !count; $('selectionCount').textContent = count + ' vybraných';
  const ready = count && cards.every(x => x.ready);
  for (const id of ['trayButton','downloadButton','shareButton','removeButton']) $(id).disabled = !ready;
  $('copyButton').disabled = count !== 1 || !ready || !navigator.clipboard || !window.ClipboardItem;
  $('deleteButton').disabled = !count || !cards.every(x => x.can_delete);
  $('originalButton').disabled = !count || cards.some(x => x.source_deleted);
  $('downloadOriginalButton').disabled = !count || cards.some(x => !x.original_ready);
  if (preparedShare && preparedShare.ids.join() !== selection.snapshot().join()) { preparedShare = null; $('sharePanel').hidden = true; }
}
function render() {
  const reviewing = tab === 'review';
  $('reviewPanel').hidden = !reviewing;
  $('searchControls').hidden = reviewing;
  $('reviewTab').setAttribute('aria-pressed',String(reviewing));
  for (const id of ['selectAll','clearSelection','grid']) $(id).hidden = reviewing;
  const signature = JSON.stringify([tab,list(),selection.snapshot(),hasMore,searchBusy,query && query.status]);
  if (signature === rendered) return; rendered = signature;
  $('resultPeriod').hidden = reviewing || !query;
  if (query) {
    const show = value => value ? value.split('-').reverse().join('.'):'bez omezení';
    $('resultPeriod').textContent = 'Období zobrazeného hledání: ' + show(query.data.start) + ' až ' + show(query.data.end) + ' (včetně).';
  }
  const grid = $('grid'); grid.replaceChildren();
  for (const card of list()) {
    const label = document.createElement('label'); label.className = 'photo' + (selection.ids.has(card.id) ? ' selected':'');
    const checkbox = document.createElement('input'); checkbox.type = 'checkbox'; checkbox.checked = selection.ids.has(card.id); checkbox.setAttribute('aria-label','Vybrat fotografii');
    checkbox.addEventListener('change', () => { if (!selection.toggle(card.id,checkbox.checked)) { checkbox.checked = false; message('Najednou můžeš vybrat nejvýše 20 fotografií.'); } label.classList.toggle('selected',checkbox.checked); selectionChanged(); });
    label.append(checkbox);
    if (card.ready) label.append(thumb(card)); else { const p = document.createElement('div'); p.className = 'placeholder'; p.textContent = 'Kopie není připravená'; label.append(p); }
    const caption = document.createElement('span'); caption.className = 'caption'; const d = new Date(card.created_at); caption.textContent = (Number.isNaN(d.getTime()) ? 'Bez data' : d.toLocaleDateString('cs-CZ')) + (card.source_deleted ? ' · originál odebraný':'') + (card.reason ? ' · ' + card.reason:''); label.append(caption); grid.append(label);
  }
  $('empty').hidden = reviewing || list().length > 0; $('empty').textContent = tab === 'tray' ? 'Schránka je prázdná. Přidej vybrané výsledky.':(searchBusy ? 'Hledám fotografie a připravuji náhledy…':query && query.status === 'done' ? 'Pro tento dotaz a období nebyly nalezeny žádné fotografie. Zkus kratší klíčové slovo nebo rozšiř období.':query && query.status === 'awaiting_start' ? 'Rozsah je připravený. Spusť Terru v přehledu Průběh.':query && query.status === 'paused' ? 'Hledání je zastavené. Pokračovat můžeš v přehledu Průběh.':query ? 'Hledání se nedokončilo. Podrobnosti najdeš v přehledu Průběh.':'Zatím žádné výsledky. Zadej klíčová slova nebo období.');
  $('trayCount').textContent = tray.length; $('moreButton').hidden = tab !== 'results' || !hasMore; $('moreButton').disabled = searchBusy;
  $('resultsTab').setAttribute('aria-pressed',String(tab === 'results')); $('trayTab').setAttribute('aria-pressed',String(tab === 'tray')); selectionChanged();
}
function renderJobs(jobs) {
  $('jobs').replaceChildren();
  for (const job of jobs) {
    const p = document.createElement('div'); p.className = 'job'; p.textContent = (jobLabels[job.kind] || 'Operace') + (job.query_label ? ' „' + job.query_label + '“':'') + ' · ' + (statusLabels[job.status] || job.status) + (job.message ? ' · ' + job.message:'');
    if (['delete','delete_copies'].includes(job.kind) && job.status === 'uncertain') { const b = document.createElement('button'); b.textContent = 'Ověřit původní smazání'; b.onclick = () => guard(() => api('verify',{source_request_id:job.id})); p.append(b); }
    if (job.kind === 'search' && job.total !== undefined) {
      const progress = document.createElement('p'); progress.textContent = 'Prohlédnuto ' + job.processed + ' z ' + job.total + ', zbývá ' + job.remaining + (job.unavailable ? ', nedostupných ' + job.unavailable:'') + (job.cached ? ', z uloženého ověření ' + job.cached:'') + (job.spent_credits !== undefined ? ' · naměřeno ' + job.spent_credits + ' kreditů':'') + (job.usage_unknown ? ' · část spotřeby není ověřená':''); p.append(progress);
      let action = null, label = '';
      if (job.status === 'awaiting_start') { action='start'; label='Spustit Terru pro všech ' + job.total + ' fotografií (odhad ' + job.estimated_credits + ' kreditů)'; }
      else if (job.status === 'paused') { action='resume'; label='Pokračovat ve stejném hledání'; }
      else if (job.status === 'uncertain') { action='resume'; label='Ověřit původní výsledek a pokračovat'; }
      else if (['queued','running'].includes(job.status)) { action='stop'; label='Zastavit'; }
      if (action) { const b = document.createElement('button'); b.textContent=label; b.onclick=() => guard(async () => { await api('search-control',{request_id:job.id,action,quote:job.quote || ''}); message(action === 'stop' ? 'Zastavuji; rozpracovaná kontrola ještě může doběhnout.':'Požadavek přijat.'); await refresh(); }); p.append(b); }
    }
    $('jobs').append(p);
  }
}
async function refresh() {
  if (polling || document.hidden || ticket) return;
  polling = true;
  try {
    const state = await api('state');
    tray = state.tray; $('authorization').textContent = 'Přístup macOS: ' + ({authorized:'povolený',limited:'omezený výběr',not_determined:'čeká na potvrzení na Macu',denied:'zamítnutý',restricted:'omezený systémem',unknown:'zatím nezjištěný'}[state.authorization] || state.authorization);
    renderJobs(state.jobs);
    if (!query && state.latest_search) {
      const latest = state.latest_search, epoch = ++searchEpoch;
      query = {data:latest.query,job:latest.id,epoch,append:false};
      $('query').value = latest.query.query;
      searchBusy = ['queued','running'].includes(latest.status); $('searchButton').disabled = searchBusy;
      if (!searchBusy) { await acceptSearch(latest.id,epoch,false); seenJobs.set(latest.id,latest.status); }
    }
    if (query) {
      const active = state.jobs.find(job => job.id === query.job);
      if (active) { searchBusy=['queued','running'].includes(active.status); $('searchButton').disabled=searchBusy; query.status=active.status; }
    }
    const pending = JSON.parse(sessionStorage.getItem('samanthaPhotosPending') || 'null');
    if (pending) await recover(pending);
    for (const job of state.jobs) {
      if (seenJobs.get(job.id) !== job.status && ['done','partial','failed','uncertain','paused','awaiting_start'].includes(job.status)) {
        if (job.kind === 'search' && query && job.id === query.job) await acceptSearch(job.id,query.epoch,query.append);
        else if (['delete','delete_copies','original','verify_delete'].includes(job.kind)) {
          const detail = await api('jobs/' + job.id), map = new Map((detail.photos || []).map(x => [x.id,x])); results = results.map(x => map.get(x.id) || x);
        }
        seenJobs.set(job.id,job.status);
      }
    }
    render();
    if (tab === 'review' && !reviewBusy && !reviewPreparing && !ticket) {
      const stamp = JSON.stringify(state.jobs.filter(j => ['review','review_retry','review_verify','delete','verify_delete'].includes(j.kind)));
      if (stamp !== reviewStamp) { await loadReview(); reviewStamp = stamp; }
    }
  } catch (e) { message(e.message); } finally { polling = false; }
}
async function acceptSearch(id, epoch, append) {
  const detail = await api('jobs/' + id);
  if (epoch !== searchEpoch) return;
  query.status = detail.status; searchBusy = false; $('searchButton').disabled = false;
  if (!['done','partial'].includes(detail.status)) { message(detail.message || 'Hledání se nedokončilo.'); return; }
  const combined = append ? [...results,...detail.photos] : detail.photos;
  results = [...new Map(combined.map(x => [x.id,x])).values()].slice(0,50); hasMore = false; offset = 0;
  message(detail.engine === 'apple_legacy' ? 'Zobrazené jsou předchozí výsledky Apple. Nové hledání použije Terru.' : (detail.status === 'partial' ? 'Celé období není ověřené. ':'') + 'Připraveno ' + detail.photos.length + ' relevantních fotografií.'); render();
}
async function recover(pending) {
  try {
    const job = await api('jobs/' + pending.id);
    if (job.status !== 'queued' && job.status !== 'running') sessionStorage.removeItem('samanthaPhotosPending');
  } catch (_) { message('Odpověď původní operace chybí. Obnov stránku a ověř průběh; smazání znovu nezadávej.'); }
}
async function startJob(action,data,id = crypto.randomUUID()) {
  sessionStorage.setItem('samanthaPhotosPending',JSON.stringify({id}));
  try { const r = await api(action,{...data,request_id:id}); sessionStorage.removeItem('samanthaPhotosPending'); return r; }
  catch (e) {
    if (action === 'review-delete' && [400,401].includes(e.status)) sessionStorage.removeItem('samanthaPhotosPending');
    else message('Výsledek původního požadavku zatím není potvrzený. Ověř průběh. ' + e.message);
    throw e;
  }
}
async function search(append = false) {
  const data = append && query ? query.data : {query:$('query').value.trim(),...periodBounds($('startMonth').value,$('startYear').value,$('endMonth').value,$('endYear').value),offset:0};
  const epoch = append ? searchEpoch : ++searchEpoch;
  if (!append) selection.reset();
  if (!append) { results = []; hasMore = false; tab = 'results'; }

  const payload = {...data,offset:append ? offset:0}; const id = crypto.randomUUID(); query = {data,job:id,epoch,append};
  searchBusy = true; $('searchButton').disabled = true; render(); message('Připravuji úplný seznam fotografií ve zvoleném období. Potom uvidíš rozsah a orientační spotřebu Terry.');
  try { await startJob('search',payload,id); } catch (_) { searchBusy = false; $('searchButton').disabled = false; }
  await refresh();
}
function saveBlob(blob,name) { const url = URL.createObjectURL(blob), a = document.createElement('a'); a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url),30000); }
async function download(ids,variant = 'working') {
  const r = await fetch('/api/photos/archive',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids,variant}),cache:'no-store'});
  if (!r.ok) { const value = await r.json(); throw new Error(value.message || 'Stahování se nedokončilo.'); }
  saveBlob(await r.blob(),'fotografie.zip'); message('Soubor ZIP je připravený ke stažení.');
}
async function copyOne() {
  const ids = selection.snapshot(); if (ids.length !== 1) return;
  // Promise is created inside the click handler to preserve Safari clipboard activation.
  const blobPromise = fetch('/api/photos/file/' + ids[0] + '/working',{cache:'no-store'}).then(async r => {
    if (!r.ok) throw new Error('Obrázek není dostupný.');
    const bitmap = await createImageBitmap(await r.blob()), canvas = document.createElement('canvas'); canvas.width = bitmap.width; canvas.height = bitmap.height; canvas.getContext('2d').drawImage(bitmap,0,0); bitmap.close();
    return new Promise((resolve,reject) => canvas.toBlob(b => b ? resolve(b):reject(new Error('Kopírování obrázku se nezdařilo.')),'image/png'));
  });
  await navigator.clipboard.write([new ClipboardItem({'image/png':blobPromise})]); message('Obrázek je ve schránce. Vlož ho do cílové aplikace.');
}
async function prepareShare() {
  const ids = selection.snapshot(), epoch = selection.epoch, files = [];
  for (let i=0;i<ids.length;i++) {
    const r = await fetch('/api/photos/file/' + ids[i] + '/working',{cache:'no-store'}); if (!r.ok) throw new Error('Kopie není dostupná.');
    files.push(new File([await r.blob()],'fotografie-' + (i+1) + '.jpg',{type:'image/jpeg'}));
  }
  if (!selection.current(epoch) || ids.join() !== selection.snapshot().join()) return;
  preparedShare = {ids,files}; $('sharePanel').hidden = false;
  const supported = shareSupported(navigator,files); $('sendShareButton').hidden = !supported;
  $('shareInfo').textContent = supported ? files.length + ' souborů připravených. V nabídce vyber WhatsApp, pokud ho systém nabízí.':'Tento prohlížeč neumí systémové sdílení souborů. Stáhni ZIP, rozbal fotografie a přilož je do WhatsAppu.';
  $('sharePanel').scrollIntoView({behavior:'smooth',block:'center'});
}
async function prepareDelete(kind) {
  const ids = selection.snapshot();
  if (!ids.length) return;
  const approved = await api('delete-prepare',{kind,ids});
  ticket = approved; deleteRequest = crypto.randomUUID();
  $('deleteTitle').textContent = kind === 'icloud' ? 'Smazat ' + approved.photos.length + ' originálů z iCloudu?' : 'Smazat ' + approved.photos.length + ' pracovních kopií?';
  $('deleteWarning').textContent = kind === 'icloud' ? 'Originály zmizí z knihovny Fotek a z iCloudu na všech synchronizovaných zařízeních. Apple je obvykle uchovává 30 dní v Nedávno smazaných; potom budou trvale ztracené. Pracovní kopie ve schránce zůstanou. Smazání Live Photo odstraní i jeho pohybovou část; zdejší exporty uchovávají pouze fotografii. macOS může vyžádat ještě vlastní potvrzení na Macu.':'Smažou se jen vybrané soubory připravené Samanthou: pracovní JPEG, náhledy a případně stažené originály. Zmizí také ze schránky Cockpitu. Originály v iCloudu a Fotkách zůstanou.';
  $('deletePreview').replaceChildren(...approved.photos.filter(x => x.ready).map(thumb)); $('brakeText').textContent = approved.brake; $('confirmation').value = ''; $('confirmDelete').disabled = true;
  $('deleteDialog').showModal(); $('cancelDelete').focus();
}
const reviewStorage = window.localStorage || sessionStorage;
const reviewLabels = {
  copies:'Možné kopie · téměř shodný náhled', series:'Podobné záběry do 30 sekund',
  quality:'Ke kontrole ostrosti nebo expozice', screens:'Snímky obrazovky', other:'Ostatní snímky pro srovnání'
};
function reviewImage(id,version) {
  const image = document.createElement('img');
  image.src = '/api/photos/review-image/' + id + '/' + version;
  image.alt = 'Náhled fotografie'; image.loading = 'lazy';
  return image;
}
function currentGroup() { return reviewData && reviewData.groups[reviewPage]; }
function reviewPositionKey(data) {
  return 'photoReviewGroupInSet-' + (data.batch || 1);
}
async function loadReview({startAtBeginning = false} = {}) {
  const epoch = ++reviewEpoch;
  const data = await api(selectedBatch ? 'review/' + selectedBatch : 'review');
  if (epoch !== reviewEpoch || tab !== 'review') return;
  if (startAtBeginning) reviewPage = 0;
  else if (!reviewData || reviewData.batch !== data.batch) {
    const saved = reviewStorage.getItem(reviewPositionKey(data));
    if (saved !== null && /^\d+$/.test(saved)) reviewPage = Number(saved);
    else {
      const legacyCard = saved || (data.job && (data.latest_batch || 1) === 1 &&
        reviewStorage.getItem('photoReviewPosition-' + data.job.id));
      reviewPage = Math.max(0, data.groups.findIndex(g => g.cards.some(c => c.id === legacyCard)));
    }
  }
  // Review groups are rebuilt after a deletion, so a surviving card may move to another page.
  reviewData = data;
  showReview();
}
function showReview() {
  if (!reviewData) return;
  const {job,groups} = reviewData;
  reviewPage = Math.max(0, Math.min(reviewPage, groups.length-1));
  const group = currentGroup();
  $('reviewStart').hidden = Boolean(job && job.status !== 'failed');
  const latest = reviewData.latest_batch || 1, visible = reviewData.batch || 1;
  const progress = reviewData.batch_progress || job, retry = reviewData.retry_job;
  const retryBusy = retrySubmitting || Boolean(reviewData.retry_active);
  $('reviewRetry').hidden = !job || job.status !== 'done' || !progress?.unavailable;
  $('reviewRetry').disabled = retryBusy;
  $('reviewSets').hidden = !job || (latest === 1 && (job.status !== 'done' || reviewData.left === 0) && $('reviewRetry').hidden);
  $('reviewNextBatch').hidden = !job || job.status !== 'done' || reviewData.left === 0;
  $('reviewNextBatch').disabled = retryBusy;
  $('reviewSetLabel').hidden = latest === 1;
  const setSelect = $('reviewSet');
  if (setSelect.children.length !== latest) {
    setSelect.replaceChildren();
    for (let i=1;i<=latest;i++) {
      const option = document.createElement('option'); option.value = String(i); option.textContent = 'Sada ' + i;
      setSelect.append(option);
    }
  }
  setSelect.value = String(visible);
  if (job && job.status === 'failed') $('reviewStart').textContent = 'Zkusit znovu přípravu sady ' + latest;
  const marked = reviewData.marked || groups.flatMap(g => g.cards).filter(c => c.decision === 'remove');
  $('reviewModes').hidden = !job;
  $('reviewMarkedCount').textContent = String(marked.length);
  $('reviewGroupsMode').setAttribute('aria-pressed',String(!markedMode));
  $('reviewMarkedMode').setAttribute('aria-pressed',String(markedMode));
  $('markedPanel').hidden = !markedMode;
  $('reviewBrowse').hidden = markedMode || !group;
  $('reviewProgress').textContent = job ? ((!progress.total && job.status !== 'done' ? 'Připravuji seznam snímků.' :
    'Sada ' + visible + ' · zpracováno ' + progress.processed + ' z ' + progress.total + ' fotografií.' + (progress.unavailable ? ' Nedostupné: ' + progress.unavailable + '.' : '')) +
    (visible === latest && job.message ? ' ' + job.message : '')) : 'Místní porovnání náhodně vybraných dnů. První náhledy se zobrazí průběžně.';
  if (retry && ['queued','running'].includes(retry.status)) {
    $('reviewProgress').textContent += ' Načítám znovu ' + retry.processed + ' z ' + retry.total + '.';
  } else if (retry?.status === 'done') {
    $('reviewProgress').textContent += ' Doplněné náhledy: ' + (retry.processed - retry.unavailable) + '.';
  } else if (retry?.message) {
    $('reviewProgress').textContent += ' ' + retry.message;
  }
  if (job && job.status === 'done' && reviewData.left === 0) $('reviewProgress').textContent += ' V katalogu už nezbývají další snímky.';
  $('reviewDeleteHint').hidden = true;
  if (markedMode) { showMarked(marked); return; }
  if (!group) return;
  reviewStorage.setItem(reviewPositionKey(reviewData), String(reviewPage));
  const verified = {same:'Shodné soubory originálu včetně dostupných úprav a pohybové části. Údaje v albech se mohou lišit.',
    different:'Soubory originálů se liší.', unavailable:'Část originálů není místně dostupná k porovnání.'};
  $('reviewTitle').textContent = reviewLabels[group.kind] + (group.verification ? ' · ' + verified[group.verification] : '');
  $('reviewVerify').hidden = group.kind !== 'copies' || Boolean(group.verification && group.verification !== 'unavailable');
  $('reviewPage').textContent = 'Skupina ' + (reviewPage+1) + ' z ' + groups.length;
  $('reviewPrev').disabled = reviewPage === 0;
  $('reviewNext').disabled = reviewPage === groups.length-1;
  const removable = group.cards.filter(c => c.decision === 'remove' && c.can_delete && !c.delete_status);
  bindReviewDelete($('reviewDelete'),removable,'Smazat označené z iCloudu');
  $('reviewKeep').disabled = !group.cards.some(c => !c.delete_status);
  $('reviewCards').replaceChildren(...group.cards.map(c => reviewCard(c,group.suggested === c.id,false)));
}
function reviewCard(c, suggested, inMarkedList) {
  const wrap = document.createElement('article'); wrap.className = 'review-item';
  const zoom = document.createElement('button'); zoom.className = 'review-image'; zoom.setAttribute('aria-label','Zvětšit fotografii');
  const image = reviewImage(c.id,c.version); zoom.append(image);
  zoom.onclick = () => { $('reviewLarge').src = image.src; $('reviewZoom').showModal(); };
  const caption = document.createElement('small');
  const tags = [new Date(c.created*1000).toLocaleString('cs-CZ')];
  if (reviewData.latest_batch > 1 && (inMarkedList || c.batch !== reviewData.batch)) tags.push('Ze sady ' + c.batch);
  if (suggested) tags.push(c.favorite || c.edited ? 'Doporučeno ponechat kvůli oblíbení nebo úpravě' : 'Doporučeno ponechat podle odhadu ostrosti');
  if (c.favorite) tags.push('Oblíbená');
  if (c.edited) tags.push('Upravená');
  if (c.live) tags.push('Live Photo');
  if (c.decision === 'keep') tags.push('Ponecháno');
  if (c.delete_status) tags.push(c.delete_status === 'uncertain' ? 'Výsledek mazání vyžaduje ověření' : 'Čeká na výsledek mazání');
  else if (!c.can_delete && inMarkedList) tags.push('Originál teď nelze smazat');
  caption.textContent = tags.join(' · ');
  wrap.append(zoom,caption);
  if (inMarkedList) {
    if (!c.delete_status) {
      const keep = document.createElement('button'); keep.textContent = 'Odebrat ze seznamu';
      keep.onclick = () => guard(() => saveReview([c],'keep'));
      wrap.append(keep);
    }
  } else {
    const label = document.createElement('label'), box = document.createElement('input');
    box.type = 'checkbox'; box.checked = c.decision === 'remove'; box.disabled = !c.can_delete || Boolean(c.delete_status);
    box.onchange = () => guard(() => saveReview([c],box.checked ? 'remove' : 'keep'));
    label.append(box, 'Označit ke smazání'); wrap.append(label);
  }
  return wrap;
}
function showMarked(marked) {
  const returnedOnly = $('returnedOnly').checked;
  $('returnedFilter').hidden = !returnedOnly && !marked.some(c => c.returned);
  const selection = returnedOnly ? marked.filter(c => c.returned) : marked;
  const ready = selection.filter(c => c.can_delete && !c.delete_status)
    .sort((a,b) => a.created-b.created || a.id.localeCompare(b.id));
  const pending = selection.filter(c => c.delete_status || !c.can_delete);
  const pages = Math.ceil(ready.length/reviewBatchSize);
  markedPage = Math.max(0,Math.min(markedPage,pages-1));
  const start = markedPage*reviewBatchSize, batch = ready.slice(start,start+reviewBatchSize);
  $('markedStatus').textContent = ready.length
    ? (returnedOnly ? 'Vrácené ke smazání: ' : 'Ke smazání ze všech skupin: ') + ready.length + '. Zobrazené snímky ' + (start+1) + '–' + (start+batch.length) + '.'
    : (returnedOnly || pending.length ? 'Žádné další snímky ke smazání.' : 'Zatím nemáš žádné snímky označené ke smazání.');
  $('markedPaging').hidden = pages <= 1;
  $('markedPrev').disabled = markedPage === 0;
  $('markedNext').disabled = markedPage+1 >= pages;
  $('markedCards').replaceChildren(...batch.map(c => reviewCard(c,false,true)));
  $('markedPending').hidden = !pending.length;
  $('markedPendingCount').textContent = 'Mimo dávku (' + pending.length + ')';
  const offered = new Set();
  $('markedPendingCards').replaceChildren(...pending.map(card => {
    const element = reviewCard(card,false,true);
    if (card.verify_source && !offered.has(card.verify_source)) {
      offered.add(card.verify_source);
      const verify = document.createElement('button'); verify.textContent = 'Ověřit původní dávku';
      verify.onclick = () => guard(async () => {
        verify.disabled = true;
        try { await api('verify',{source_request_id:card.verify_source}); await loadReview(); }
        finally { verify.disabled = false; }
      });
      element.append(verify);
    }
    return element;
  }));
  $('markedDelete').hidden = !batch.length;
  bindReviewDelete($('markedDelete'),batch,'Smazat dávku z iCloudu');
}
function bindReviewDelete(button,cards,label) {
  $('reviewDeleteHint').hidden = !cards.length;
  button.textContent = label + ' (' + cards.length + ')';
  button.disabled = reviewPreparing || reviewBusy || !cards.length || cards.length > reviewBatchSize;
  button.onkeydown = e => { if (e.repeat && e.key === 'Enter') e.preventDefault(); };
  button.onclick = async function removeMarked(event) {
    if (event?.detail > 1 || button.disabled || reviewPreparing || reviewBusy || ticket || tab !== 'review') return;
    const ids = cards.map(c => c.id), versions = cards.map(c => c.version), epoch = reviewEpoch;
    const status = $('reviewDeleteStatus');
    reviewPreparing = true;
    button.disabled = true;
    status.textContent = 'Kontroluji označené snímky…';
    try {
      const approval = await api('review-delete-prepare',{ids,versions});
      if (button.onclick !== removeMarked || epoch !== reviewEpoch || reviewBusy || tab !== 'review' || ticket ||
          markedMode !== (button === $('markedDelete')) || approval.kind !== 'icloud' ||
          approval.photos.length !== ids.length ||
          approval.photos.some((p,i) => p.id !== ids[i] || p.review_version !== versions[i])) {
        throw new Error('Výběr se změnil. Zkontroluj označené snímky.');
      }
      await startJob('review-delete',{approval_id:approval.approval_id,ids,versions});
      status.textContent = 'Mazání předáno na Mac. Výsledek najdeš v části Průběh.';
    } catch (error) {
      status.textContent = sessionStorage.getItem('samanthaPhotosPending')
        ? 'Výsledek není jistý. Ověř průběh a smazání znovu nezadávej.' : error.message;
    } finally {
      // Re-enable only from a new server view, including the pending/uncertain rows.
      reviewStamp = '';
      reviewPreparing = false;
      await refresh();
    }
  };
}
async function saveReview(cards, decision) {
  reviewBusy = true;
  const write = reviewWrites.then(() => api('review-decision',{
    ids:cards.map(c => c.id),versions:cards.map(c => c.version),decision
  }));
  const tail = write.catch(() => {});
  reviewWrites = tail;
  try { await write; }
  finally {
    if (reviewWrites === tail) {
      try { await loadReview(); }
      finally { if (reviewWrites === tail) { reviewBusy = false; showReview(); } }
    }
  }
}
$('reviewSet').onchange = () => guard(async () => {
  selectedBatch = Number($('reviewSet').value);
  if (selectedBatch === reviewData.latest_batch) selectedBatch = null;
  await loadReview();
});
$('reviewNextBatch').onclick = () => guard(async () => {
  const button = $('reviewNextBatch');
  if (button.disabled || !reviewData.job || reviewData.job.status !== 'done' || reviewData.left === 0) return;
  button.disabled = true;
  try {
    try { await api('review-start',{request_id:crypto.randomUUID(),after:reviewData.job.id}); }
    catch (error) { await loadReview(); throw error; }
    selectedBatch = null; markedMode = false;
    await loadReview({startAtBeginning:true});
  } finally { button.disabled = false; }
});
$('reviewStart').onclick = () => guard(async () => {
  $('reviewStart').disabled = true;
  try { await api('review-start',{request_id:crypto.randomUUID()}); await loadReview(); }
  finally { $('reviewStart').disabled = false; }
});
$('reviewRetry').onclick = () => guard(async () => {
  const button = $('reviewRetry');
  if (button.hidden || button.disabled) return;
  retrySubmitting = true;
  button.disabled = true;
  try { await api('review-retry',{request_id:crypto.randomUUID(),batch:reviewData.batch}); }
  finally {
    retrySubmitting = false;
    button.disabled = Boolean(reviewData.retry_active);
    await loadReview();
  }
});
$('reviewPrev').onclick = () => { if (!reviewBusy) { reviewPage--; showReview(); } };
$('reviewNext').onclick = () => { if (!reviewBusy) { reviewPage++; showReview(); } };
$('reviewVerify').onclick = () => guard(async () => {
  const cards = currentGroup().cards;
  $('reviewVerify').disabled = true;
  try { await api('review-verify',{request_id:crypto.randomUUID(),ids:cards.map(c => c.id),versions:cards.map(c => c.version)}); }
  finally { $('reviewVerify').disabled = false; }
});
$('reviewKeep').onclick = () => guard(() => saveReview(currentGroup().cards.filter(c => !c.delete_status),'keep'));
$('reviewGroupsMode').onclick = () => { markedMode = false; showReview(); };
$('reviewMarkedMode').onclick = () => guard(async () => {
  markedMode = true; markedPage = 0; showReview(); await loadReview();
});
$('markedPrev').onclick = () => { markedPage--; showReview(); };
$('returnedOnly').onchange = () => { markedPage = 0; showReview(); };
$('markedNext').onclick = () => { markedPage++; showReview(); };
$('reviewClose').onclick = () => $('reviewZoom').close();
function closeDelete() { ticket = null; deleteRequest = null; $('deleteDialog').close(); }
async function guard(fn) { try { await fn(); } catch (e) { message(e.message); } }
$('searchForm').addEventListener('submit',e => { e.preventDefault(); guard(() => search(false)); });
$('moreButton').onclick = () => guard(() => search(true));
$('settingsButton').onclick = () => { $('settingsPanel').hidden = !$('settingsPanel').hidden; };
$('authorizeButton').onclick = () => guard(async () => { await startJob('authorize',{}); message('Potvrď případný systémový dialog na Macu.'); await refresh(); });
for (const mode of ['results','tray','review']) $(mode + 'Tab').onclick = () => {
  tab = mode; selection.reset(); render();
  if (mode === 'review') guard(loadReview);
};
$('clearSelection').onclick = () => { selection.reset(); render(); };
$('selectAll').onclick = () => { selection.reset(); list().slice(0,20).forEach(x => selection.toggle(x.id,true)); render(); };
$('trayButton').onclick = () => guard(async () => { await api('tray',{ids:selection.snapshot()}); message('Výběr je ve schránce.'); await refresh(); });
$('copyButton').onclick = () => guard(copyOne);
$('downloadButton').onclick = () => guard(() => download(selection.snapshot()));
$('downloadOriginalButton').onclick = () => guard(() => download(selection.snapshot(),'original'));
$('originalButton').onclick = () => guard(async () => { await startJob('original',{ids:selection.snapshot()}); message('Připravuji obrazové originály; mohou obsahovat GPS a další původní metadata. U Live Photo se připraví fotografie bez pohybové části.'); await refresh(); });
$('shareButton').onclick = () => guard(prepareShare);
$('sendShareButton').onclick = () => guard(async () => { const p = preparedShare; if (!p) return; try { await navigator.share({files:p.files}); message('Soubory byly předané nabídce sdílení. Doručení ověř ve WhatsAppu.'); } catch(e) { if (e.name !== 'AbortError') throw e; } });
$('shareDownload').onclick = () => guard(() => preparedShare && download(preparedShare.ids));
$('removeButton').onclick = () => guard(() => prepareDelete('copies'));
$('deleteButton').onclick = () => guard(() => prepareDelete('icloud'));
$('deleteDialog').addEventListener('close',() => { ticket = null; deleteRequest = null; });
$('confirmation').oninput = () => { $('confirmDelete').disabled = !canConfirm(ticket,$('confirmation').value); };
$('deleteDialog').addEventListener('keydown',e => { if (e.key === 'Enter') e.preventDefault(); });
$('deleteDialog').addEventListener('cancel',() => { ticket = null; deleteRequest = null; });
$('cancelDelete').onclick = closeDelete;
$('confirmDelete').onclick = () => guard(async () => {
  if (!canConfirm(ticket,$('confirmation').value)) return;
  const current = ticket, id = deleteRequest; $('confirmDelete').disabled = true;
  try { await startJob('delete-confirm',{approval_id:current.approval_id,confirmation:$('confirmation').value},id); closeDelete(); selection.reset(); await refresh(); }
  catch (_) { closeDelete(); selection.reset(); await refresh(); }
});
setInterval(refresh,1800); document.addEventListener('visibilitychange',refresh); refresh();
})();
