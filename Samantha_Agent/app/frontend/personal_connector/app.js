'use strict';
const el = id => document.getElementById(id);
let busy = false;
async function request(path, data) {
  const response = await fetch('/api/personal-connector/' + path, {cache:'no-store', ...(data === undefined ? {} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)})});
  const result = await response.json();
  if (!response.ok) throw new Error(result.message || 'Akce nebyla potvrzena. Obnov stav.');
  return result;
}
function show(state) {
  el('status').textContent = state.enabled ? 'Čtení na Macu je povolené. Cloud není propojený.' : 'Konektor je vypnutý. Cloud není propojený.';
  el('folder').textContent = state.folder || 'Žádná';
  el('enable').disabled = !state.configured || state.enabled;
  el('photos').disabled = !state.enabled;
}
async function run(action) {
  if (busy) return;
  busy = true;
  const buttons = [...document.querySelectorAll('button')];
  buttons.forEach(button => button.disabled = true);
  el('message').textContent = 'Zpracovávám…';
  el('results').replaceChildren();
  try { await action(); el('message').textContent = 'Hotovo.'; }
  catch (error) { el('message').textContent = error.message; }
  finally {
    busy = false;
    buttons.forEach(button => button.disabled = false);
    try { show(await request('status')); } catch { el('status').textContent = 'Aktuální stav není ověřený.'; el('enable').disabled = true; el('photos').disabled = true; }
  }
}
for (const action of ['configure','enable','disable']) {
  el(action).addEventListener('click', () => run(async () => {
    show(await request('control', {action, confirmed:true, ...(action === 'configure' ? {root:el('root').value} : {})}));
    if (action === 'configure') el('root').value = '';
  }));
}
el('refresh').addEventListener('click', () => run(async () => show(await request('status'))));
el('photos').addEventListener('click', () => run(async () => {
  const result = await request('photos', {directory_id:'documents', limit:3});
  for (const file of result.files) { const li = document.createElement('li'); li.textContent = file.name; el('results').append(li); }
  const li = document.createElement('li');
  li.textContent = `${result.count} fotografií, ${result.rejected_non_photos} odmítnutých neplatných kandidátů.`;
  el('results').append(li);
}));
run(async () => show(await request('status')));
