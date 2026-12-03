/* Durable request IDs; no automatic provider retry, polling or development tools. */
'use strict';
function createTutorController({request, storage, uuid, render, notify, requestTimeoutMs = 450000}) {
  const prefix = 'janicka.french-tutor.foundation.v1.';
  let state = null, busy = false, serial = 0, lastResult = null;
  const read = key => JSON.parse(storage.getItem(prefix + key) || 'null');
  const save = (key, value) => storage.setItem(prefix + key, JSON.stringify(value));
  const remove = key => storage.removeItem(prefix + key);
  const pending = () => read('pending') || (state?.pending_operations?.length ? (() => {
    const p=state.pending_operations[0];
    return {action:p.kind,data:{request_id:p.id,lesson_id:p.lesson_id,revision:p.revision,text:p.text},status:p.status,message:p.message};
  })() : null);
  async function send(url,data) {
    let timer;
    try {
      return await Promise.race([request(url,data),new Promise((_,reject) => {
        timer=setTimeout(() => reject(new Error('Čekání překročilo časový limit. Původní zadání zůstává uložené; použij Obnovit stav nebo Změnit téma. Nic neposílám znovu.')),data === undefined ? 15000 : requestTimeoutMs);
      })]);
    } finally { clearTimeout(timer); }
  }
  const preparingMessage = 'Příprava podkladů, čekejte...';
  const emit = () => {
    const p=pending();
    const working=Boolean(p && ['chat','answer'].includes(p.action) && (busy || p.status==='sending'));
    render(state, {busy,pending:Boolean(p || read('pendingLeave')),leaving:Boolean(read('pendingLeave')),recovery:p,working});
  };
  function draftKey(kind) {
    const l = state && state.lesson;
    return 'draft.' + kind + '.' + (l ? l.id + (['answer','voice'].includes(kind) ? '.' + l.position : '') : 'setup');
  }
  function draft(kind, value) {
    if (value === undefined) return read(draftKey(kind)) || '';
    save(draftKey(kind), value); return value;
  }
  function receive(result, action, original) {
    lastResult = result.result || {};
    if (action === 'chat' && result.operation?.status === 'done') {
      const key = 'draft.chat.' + (original.lesson_id || 'setup');
      if (read(key) === original.text) remove(key);
    }
    if (action === 'transcribe' && lastResult.text && result.operation?.status === 'done') {
      // A recovered transcript survives the following state refresh and page reload.
      const l = result.lesson || result.state?.lesson;
      if (l && l.id === original.lesson_id && l.position === original._position) save('draft.voice.' + l.id + '.' + l.position, {text:lastResult.text,id:original.request_id});
    }
  }
  function detach() {
    const p = pending();
    if (p) save('detached', [...(read('detached') || []), {id:p.data.request_id,action:p.action,lesson_id:p.data.lesson_id,data:p.data}].slice(-30));
    remove('pending');
  }
  async function load() {
    // A nonterminal read must not detach the original POST's eventual result.
    try {
      const leaving = read('pendingLeave');
      if (leaving) {
        const receipt = await send('/api/french-tutor/operations/' + (leaving.data || leaving).request_id);
        if (receipt.recorded) { detach(); remove('pendingLeave'); serial++; notify('Téma je uložené. Můžeš vybrat nové; dosavadní výsledky zůstávají.'); }
        else notify('Ukončení tématu není potvrzené. Ověř původní operaci později; nic se neopakuje.');
      }
      const p = pending();
      if (p && !read('pendingLeave')) {
        const receipt = await send('/api/french-tutor/operations/' + p.data.request_id);
        if (receipt.recorded) {
          if (busy) { serial++; busy=false; }
          receive({...receipt,state:receipt.state}, p.action, {...p.data,_position:p.position}); remove('pending');
          notify(receipt.operation?.message || 'Původní akce je dohledaná. Nic nebylo odesláno znovu.');
        } else {
          if (receipt.operation) save('pending',{...p,status:receipt.operation.status,message:receipt.operation.message});
          notify(receipt.pending ? preparingMessage : receipt.operation?.message || 'Původní akce zatím není potvrzená. Zadání je zachované níže. Použij Obnovit stav nebo Změnit téma; nic neposílám znovu.');
        }
      }
      state = await send('/api/french-tutor/state'); emit();
    } catch (error) { notify(error.message); }
    return state;
  }
  async function act(action, extra = {}) {
    if (busy || pending() || read('pendingLeave')) { notify('Nejdřív ověř původní akci tlačítkem Obnovit stav.'); return false; }
    const lesson = state && state.lesson, token = serial;
    const data = Object.assign({request_id:uuid(),confirmed:true}, action === 'start' ? {} : {lesson_id:lesson?.id || null,revision:lesson?.revision || 0}, extra);
    const persisted = {...data}; delete persisted.audio_base64;
    try { save('pending',{action,data:persisted,position:lesson?.position}); } catch (_) { notify('Prohlížeč nemůže uchovat rozpracovaný požadavek. Povol místní úložiště pro tuto učebnu. Nic se neodeslalo.'); return false; }
    busy = true; notify(['chat','answer'].includes(action) ? preparingMessage : 'Zpracovávám původní akci…'); emit();
    try {
      const result = await send('/api/french-tutor/' + action,data);
      if (token !== serial) return false;
      receive(result,action,{...data,_position:lesson?.position}); state = result;
      if (['unknown','sending'].includes(result.operation?.status)) { save('pending',{...pending(),status:result.operation.status,message:result.operation.status==='sending' ? preparingMessage : result.operation.message}); notify(result.operation.status==='sending' ? preparingMessage : 'Původní akce není potvrzená; znovu ji neposílám.'); return false; }
      remove('pending'); notify(result.operation?.message || 'Uloženo.');
      return !['rejected','stale'].includes(result.operation?.status);
    } catch (error) {
      if (token !== serial) return false;
      if ([400,403,409].includes(error.status)) {
        remove('pending'); try { state = await send('/api/french-tutor/state'); } catch (_) { /* Keep drafts. */ }
      }
      else if (pending()) save('pending',{...pending(),status:'unknown',message:error.message});
      notify(error.message); return false;
    } finally { if (token === serial) { busy = false; emit(); } }
  }
  async function abandon(topic = 'parler') {
    const l = state?.lesson;
    if (((!l || l.complete) && !busy && !pending()) || read('pendingLeave')) return false;
    const action = l ? 'abandon' : 'switch';
    const data = {request_id:uuid(),confirmed:true,lesson_id:l?.id || null,revision:l?.revision || 0,...(l ? {} : {topic})};
    try { save('pendingLeave',{action,data}); } catch (_) { notify('Ukončení nelze bezpečně uchovat; nic se neodeslalo.'); return false; }
    // Detach the in-flight response from the screen, but keep its ID until leave is acknowledged.
    serial++; busy = false; emit();
    try {
      const result = await send('/api/french-tutor/' + action,data);
      detach(); remove('pendingLeave'); state = result; lastResult = null;
      notify('Probraná část a výsledky jsou uložené. Vyber nové téma nebo se domluv s Terrou.'); emit(); return true;
    } catch (error) {
      if ([400,403,409].includes(error.status)) remove('pendingLeave');
      notify(error.message); emit(); return false;
    }
  }
  return {load,act,abandon,draft,getState:() => state,getResult:() => lastResult};
}
if (typeof module !== 'undefined') module.exports = {createTutorController};
if (typeof document !== 'undefined') {
  const $ = id => document.getElementById(id);
  let current = null, activeAudio = null, grammarOpen = false, renderedChatRevision = '', renderedDraftKey = '', audioSerial = 0, recorder = null, voiceBlob = null, previewURL = null, recordingScope = '', recorderStatus = 'idle';
  function notify(message) { $('status').textContent = message; }
  function text(parent, tag, value, className = '') {
    const el = document.createElement(tag); el.textContent = value; el.className = className; parent.append(el); return el;
  }
  async function request(url, data) {
    const response = await fetch(url, {method: data === undefined ? 'GET' : 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: data === undefined ? {} : {'Content-Type': 'application/json'}, body: data === undefined ? undefined : JSON.stringify(data)});
    const result = await response.json();
    if (!response.ok) { const error = new Error(result.message || 'Požadavek byl odmítnut.'); error.status = response.status; throw error; }
    if (url.endsWith('/state') || data !== undefined) {
      if (!result || !['foundation','teacher'].includes(result.phase) || !Array.isArray(result.topics)) throw new Error('Výsledek není potvrzený. Obnov původní stav.');
    }
    return result;
  }
  let choices = {};
  let browserStorage;
  try { browserStorage = window.localStorage; }
  catch (_) {
    browserStorage = {getItem: () => null, removeItem: () => {}, setItem: () => { throw new Error('Úložiště není dostupné.'); }};
  }
  try { choices = JSON.parse(browserStorage.getItem('janicka.french-tutor.choices.v1') || '{}'); } catch (_) { choices = {}; }
  if (!choices || typeof choices !== 'object') choices = {};
  function fillSelect(id, rows, value, label) {
    $(id).replaceChildren();
    for (const row of rows) { const option = document.createElement('option'); option.value = row.id; option.textContent = label(row); $(id).append(option); }
    $(id).value = rows.some(row => row.id === value) ? value : rows[0]?.id || '';
  }
  function localSelection() {
    if ($('topicNote').value.trim()) return false;
    if (['vocabulary','sentences'].includes($('topic').value)) return true;
    return $('topic').value === 'verbs' && Boolean(current?.verbs?.find(v => v.id === $('verb').value)?.local_tenses.includes($('tense').value));
  }
  function selectionUI() {
    $('verbChoices').hidden = $('topic').value !== 'verbs';
    const local = localSelection();
    $('startBtn').textContent = local ? 'Začít lekci' : 'Připravit návrh s Terrou';
    $('startBtn').disabled = $('topic').disabled || (!local && !current?.live_teacher);
    $('selectionHelp').textContent = local ? 'Zadání jsou připravená. Volitelné přání můžeš probrat s Terrou.' : 'Terra připraví téma podle výběru a přání. Pak ho zahájíš výrazným tlačítkem pod návrhem.';
  }
  function rememberChoices() {
    choices = {topic:$('topic').value,verb:$('verb').value,tense:$('tense').value,note:$('topicNote').value};
    try { browserStorage.setItem('janicka.french-tutor.choices.v1', JSON.stringify(choices)); } catch (_) { /* Sending still requires the durable controller journal. */ }
    selectionUI();
  }
  const controller = createTutorController({request, storage: browserStorage, uuid: () => crypto.randomUUID(), notify,
    render(state, flags) {
      if (!state) return;
      current = state; const l = state.lesson, ex = l && l.exercise;
      $('recoveryPanel').hidden = !flags.recovery;
      $('recoveryTitle').textContent = flags.working ? 'Příprava podkladů, čekejte...' : 'Příprava čeká na ověření';
      if (flags.recovery) {
        const p=flags.recovery;
        $('recoveryMessage').textContent = flags.working ? 'Příprava podkladů, čekejte...' : p.message || 'Původní požadavek čeká na ověření. Obnovit stav pouze dohledá výsledek; Změnit téma zachová původní zadání v historii a dovolí jinou práci.';
        $('recoveryText').textContent = p.data.text || p.data.answer || 'Původní akce: '+p.action;
      }

      $('notice').textContent = state.notice;
      fillSelect('topic', state.topics, choices.topic, row => row.title);
      fillSelect('verb', [...(state.verbs || [])].sort((a,b) => a.fr.localeCompare(b.fr,'fr')), choices.verb, row => row.fr + ' — ' + row.cz);
      fillSelect('tense', state.tenses || [], choices.tense, row => row.title);
      if (document.activeElement !== $('topicNote')) $('topicNote').value = choices.note || '';
      const blocked = flags.busy || flags.pending;
      for (const id of ['topic','verb','tense','topicNote']) $(id).disabled = blocked;
      $('startForm').hidden = Boolean(l && !l.complete);
      $('changeTopicBtn').hidden = (!l || l.complete) && !flags.pending && !flags.busy;
      $('changeTopicBtn').disabled = flags.leaving;
      selectionUI();
      $('proposal').hidden = !state.proposal;
      $('proposalTitle').textContent = state.proposal ? state.proposal.title + ' · ' + state.proposal.exercise_count + ' zadání' : '';
      $('proposalBtn').disabled = blocked;
      $('micBtn').disabled = blocked || !ex || Boolean(l.evaluation) || !state.microphone || !recorder || ['permission','recording'].includes(recorderStatus);
      $('readFeedbackBtn').disabled = blocked || !l?.evaluation || !(state.speech_available || 'speechSynthesis' in window);
      $('readGrammarBtn').disabled = blocked || !ex || !(state.speech_available || 'speechSynthesis' in window);
      $('answerBtn').disabled = blocked || !ex || Boolean(l.evaluation);
      $('answerInput').disabled = blocked || !ex || Boolean(l.evaluation);
      $('chatBtn').disabled = blocked || (!state.live_teacher && !l);
      $('hintBtn').disabled = blocked || !ex || Boolean(l.evaluation) || l.hinted;
      $('grammarBtn').disabled = blocked || !ex;
      $('counter').textContent = l ? l.complete ? l.closed ? 'Téma uložené' : 'Lekce dokončená' : `${l.position + 1} / ${l.total}` : 'Připraveno';
      $('lessonLabel').textContent = l ? ((l.title !== l.topic && l.title) || state.topics.find(t => t.id === l.topic)?.title || l.topic) : 'DNEŠNÍ LEKCE';
      $('instruction').textContent = ex ? ex.instruction : l ? 'Můžeš začít jiné téma nebo se domluvit s Terrou.' : 'Vyber látku vlevo a začni.';
      $('prompt').textContent = ex ? ex.prompt : l ? 'Très bien, Jana.' : 'Bonjour, Jana.';
      $('prompt').lang = ex?.prompt_language || (['vocabulary','sentences'].includes(l?.topic) ? 'cs' : 'fr');
      $('source').textContent = ex ? l.topic === 'custom' ? 'Lekce připravená Terrou · psaní nebo potvrzený přepis' : 'Slovník Francouzština Jana · psaní nebo potvrzený přepis' : `Připraveno ${state.vocabulary_count} kartiček ze slovníku Jany.`;
      $('wordAudioBtn').disabled = !ex || !ex.audio_url;
      $('readBtn').disabled = blocked || !ex || !(state.speech_available || ((ex.hint || l.evaluation) && 'speechSynthesis' in window));
      $('nextBtn').hidden = !(l && l.evaluation); $('nextBtn').disabled = blocked;
      $('hint').hidden = !(ex && ex.hint && !l.evaluation); $('hint').textContent = ex && ex.hint ? 'Nápověda: ' + ex.hint + (ex.hint_explanation ? ' · ' + ex.hint_explanation : '') : '';
      const key = l ? l.id + ':' + l.position : 'setup';
      if (key !== renderedDraftKey) { grammarOpen = false; renderedDraftKey = key; stopAudio(); if (recorder) recorder.cancel(); clearPreview(); }
      const voice = controller.draft('voice');
      $('transcriptPanel').hidden = !voice?.id;
      if (voice?.id && document.activeElement !== $('transcriptInput')) $('transcriptInput').value = voice.text;
      if (voice?.id) $('voicePanel').hidden = false;
      $('writeModeBtn').hidden = !voice?.used;
      $('answerMode').textContent = voice?.used ? 'Hlasová odpověď · potvrzený přepis (můžeš ho dále opravit)' : 'Psaná odpověď';
      $('answerInput').value = l && l.evaluation ? l.answer : controller.draft('answer');
      $('chatInput').value = controller.draft('chat');
      const messages = state.chat || (l ? l.messages : []);
      const chatRevision = JSON.stringify(messages);
      if (chatRevision !== renderedChatRevision) {
        $('messages').replaceChildren();
        for (const message of [...messages].reverse()) { const div = text($('messages'), 'div', '', 'message ' + message.role); text(div, 'span', message.role === 'user' ? 'Jana' : message.role === 'teacher' ? 'Terra' : 'Průvodce', 'who'); text(div, 'div', message.text); }
        $('messages').scrollTop = 0;
        renderedChatRevision = chatRevision;
      }
      $('analysis').replaceChildren();
      if (l && l.evaluation) {
        const e = l.evaluation, div = text($('analysis'), 'div', '', 'feedback ' + e.verdict);
        text(div, 'strong', e.message); text(div, 'p', 'Tvoje odpověď: ' + l.answer, 'answer-text');
        text(div, 'p', 'Vzor: ' + e.expected, 'answer-text'); text(div, 'p', e.explanation);
        for (const issue of e.issues || []) text(div, 'p', issue.detail);
        if (e.voice_notice) text(div, 'p', e.voice_notice, 'small muted');
      } else text($('analysis'), 'p', 'Výsledek se objeví po odeslání. Není kam spěchat.', 'muted');
      $('grammar').replaceChildren();
      if (l && !l.grammar.hidden) {
        text($('grammar'), 'h3', l.grammar.title); text($('grammar'), 'p', l.grammar.rule); text($('grammar'), 'p', l.grammar.example);
        const table = document.createElement('table'); table.setAttribute('aria-label', 'Tvary slovesa');
        for (const [i,f] of l.grammar.forms.entries()) { const tr = document.createElement('tr'); text(tr, 'td', f.person); text(tr, 'td', f.form); const cell = document.createElement('td'), b = text(cell,'button','Přečíst'); b.type='button'; b.disabled=blocked; b.setAttribute('aria-label','Přečíst '+f.person+' '+f.form); b.addEventListener('click',() => readFrench('form:'+i)); tr.append(cell); table.append(tr); }
        $('grammar').append(table);
      }
      $('grammar').hidden = !grammarOpen; $('grammarBtn').setAttribute('aria-expanded', String(grammarOpen));
      $('grammarBtn').textContent = grammarOpen ? 'Sbalit gramatiku' : 'Otevřít gramatiku';
      const totals = state.totals || state.progress.reduce((a, p) => ({attempts: a.attempts + p.attempts, independent: a.independent + p.independent, helped: a.helped + p.helped, misses: a.misses + p.misses, checks: a.checks + p.checks}), {attempts: 0, independent: 0, helped: 0, misses: 0, checks: 0});
      $('progressSummary').textContent = `${totals.attempts} odpovědí · ${totals.independent} správně samostatně · ${totals.helped} s pomocí · ${totals.misses} k opravě · ${totals.checks} ke kontrole varianty.`;
      $('progressList').replaceChildren();
      for (const p of state.progress.filter(p => p.ready).slice(0, 5)) text($('progressList'), 'li', (p.label || 'Látka z předchozí lekce') + ' — připravené k opakování');
      $('history').replaceChildren();
      for (const h of state.history) { const b = text($('history'),'button',(state.topics.find(t => t.id === h.topic)?.title || h.topic) + ' · ' + (h.status === 'abandoned' ? 'uložené rozpracované' : h.status === 'completed' ? 'dokončené' : 'rozehrané') + ' · ' + h.answered + ' odpovědí'); b.type = 'button'; b.addEventListener('click',() => showHistory(h.id)); }
    }});
  function stopAudio() { audioSerial++; if (activeAudio) { activeAudio.pause(); activeAudio = null; } if ('speechSynthesis' in window) speechSynthesis.cancel(); }
  function saveDraft(kind, value) { try { controller.draft(kind, value); } catch (_) { notify('Rozpracovaný text nelze uložit v prohlížeči. Nezavírej stránku.'); } }
  $('answerInput').addEventListener('input', () => saveDraft('answer', $('answerInput').value));
  $('chatInput').addEventListener('input', () => saveDraft('chat', $('chatInput').value));
  function confirmChange() { return !current?.lesson || current.lesson.complete || window.confirm('Změnit téma? Probraná část, odpovědi a výsledky zůstanou uložené v historii. Předchozí téma není nutné dokončit.'); }
  for (const id of ['topic','verb','tense']) $(id).addEventListener('change', rememberChoices);
  $('topicNote').addEventListener('input', rememberChoices);
  $('startForm').addEventListener('submit', async event => {
    event.preventDefault(); rememberChoices(); stopAudio(); if (recorder) recorder.cancel(); clearPreview();
    const topic = $('topic').value;
    if (localSelection()) {
      await controller.act('start', {topic,...(topic === 'verbs' ? {verb:$('verb').value,tense:$('tense').value} : {})});
      return;
    }
    const title = current?.topics.find(t => t.id === topic)?.title || topic;
    const verb = current?.verbs?.find(v => v.id === $('verb').value);
    const tense = current?.tenses?.find(t => t.id === $('tense').value);
    let plan = 'Připrav prosím návrh lekce: ' + title + '.';
    if (topic === 'verbs' && verb && tense) plan += ' Sloveso: ' + verb.fr + ' (' + verb.cz + '). Čas nebo způsob: ' + tense.title + '.';
    if ($('topicNote').value.trim()) plan += ' Způsob procvičování a přání: ' + $('topicNote').value.trim();
    const draft = controller.draft('chat'); if (draft.trim()) plan += '\nDoplňující domluva: ' + draft;
    if (plan.length > 2000) { notify('Domluva je příliš dlouhá. Zkrať doplňující přání nebo rozepsaný chat. Nic se neodeslalo.'); return; }
    saveDraft('chat', plan); $('chatInput').value = plan;
    if (await controller.act('chat', {text:plan}) && controller.draft('chat') === plan) { saveDraft('chat',''); $('chatInput').value = ''; }
  });
  $('changeTopicBtn').addEventListener('click', async () => { if (!confirmChange()) return; stopAudio(); if (recorder) recorder.cancel(); clearPreview(); await controller.abandon('vocabulary'); });
  $('proposalBtn').addEventListener('click', () => { if (!current?.proposal || !confirmChange()) return; stopAudio(); if (recorder) recorder.cancel(); clearPreview(); controller.act('start_proposal',{proposal_id:current.proposal.id}); });
  $('answerForm').addEventListener('submit', event => { event.preventDefault(); if (['permission','recording'].includes(recorderStatus)) { notify('Nejdřív dokonči nebo zahoď nahrávání.'); return; } saveDraft('answer', $('answerInput').value); stopAudio(); const v = controller.draft('voice'); controller.act('answer', {answer:$('answerInput').value,mode:v?.used ? 'spoken' : 'writing',transcription_id:v?.used ? v.id : null}); });
  $('chatForm').addEventListener('submit', async event => {
    event.preventDefault(); const sent = $('chatInput').value; saveDraft('chat', sent);
    const done = await controller.act('chat', {text: sent});
    if (done && controller.draft('chat') === sent) { saveDraft('chat', ''); $('chatInput').value = ''; }
  });
  $('nextBtn').addEventListener('click', async () => { stopAudio(); if (await controller.act('next')) $('answerInput').focus({preventScroll: true}); });
  $('hintBtn').addEventListener('click', () => controller.act('hint'));
  $('grammarBtn').addEventListener('click', async () => {
    if (!current || !current.lesson) return;
    const open = !grammarOpen;
    if (open && current.lesson.grammar.hidden && !await controller.act('hint')) return;
    grammarOpen = open; $('grammar').hidden = !open; $('grammarBtn').setAttribute('aria-expanded', String(open)); $('grammarBtn').textContent = open ? 'Sbalit gramatiku' : 'Otevřít gramatiku';
  });
  $('wordAudioBtn').addEventListener('click', async () => {
    stopAudio(); if (['permission','recording'].includes(recorderStatus)) { notify('Nejdřív dokonči nahrávání.'); return; } const lesson = current?.lesson; const url = lesson?.exercise?.audio_url;
    if (!url) return;
    // Hearing the French answer is help in a word/translation exercise.
    if (!lesson.hinted && !lesson.evaluation) {
      if (!await controller.act('hint')) return;
    }
    activeAudio = new Audio(url);
    activeAudio.play().catch(() => notify('Nápověda je uložená. Pro poslech znovu klepni na přehrání; prohlížeč vyžaduje ruční spuštění zvuku.'));
  });
  async function readFrench(target) {
    stopAudio(); const token = audioSerial, scope = current?.lesson?.id;
    if (['permission','recording'].includes(recorderStatus)) { notify('Nejdřív dokonči nahrávání.'); return; }
    if (current?.speech_available) {
      if (!await controller.act('speak',{target})) return;
      const url = controller.getResult()?.audio_url;
      if (!url || token !== audioSerial || current?.lesson?.id !== scope) return;
      activeAudio = new Audio(url); activeAudio.play().catch(() => notify('Zvuk je připravený; znovu ručně klepni na přehrání.'));
      return;
    }
    if (target === 'grammar' && current?.lesson?.grammar.hidden && !await controller.act('hint')) return;
    const l = current?.lesson;
    const form = target.startsWith('form:') ? l?.grammar.forms?.[Number(target.split(':')[1])] : null;
    const value = form ? form.person + (/[’']$/.test(form.person) ? '' : ' ') + form.form : target === 'grammar' ? l?.grammar.example?.split(' — ')[0] : target === 'feedback' ? l?.evaluation?.expected : l?.exercise?.hint;
    if (!value || !('speechSynthesis' in window)) return;
    const voice = speechSynthesis.getVoices().find(v => /^fr[-_]/i.test(v.lang));
    if (!voice) { notify('V tomto prohlížeči není připravený francouzský hlas.'); return; }
    const utterance = new SpeechSynthesisUtterance(value); utterance.lang = 'fr-FR'; utterance.voice = voice; utterance.rate = 0.85;
    utterance.onerror = () => notify('Francouzský text se nepodařilo přečíst.'); speechSynthesis.speak(utterance);
  }
  $('readBtn').addEventListener('click', () => readFrench('answer'));
  $('readGrammarBtn').addEventListener('click', () => readFrench('grammar'));
  $('readFeedbackBtn').addEventListener('click', () => readFrench('feedback'));
  function clearPreview() { voiceBlob = null; if (previewURL) URL.revokeObjectURL(previewURL); previewURL = null; $('voicePanel').hidden = true; }
  if (window.FrenchTutorRecorder && navigator.mediaDevices && window.MediaRecorder) recorder = window.FrenchTutorRecorder({mediaDevices:navigator.mediaDevices,Recorder:window.MediaRecorder,onState(info) {
    recorderStatus = info.status;
    $('voicePanel').hidden = false;
    $('voiceStatus').textContent = info.message || ({idle:'Nahrávání zastavené.',permission:'Povol mikrofon v prohlížeči (nejvýše 20 s).',recording:'Nahrávám francouzskou odpověď · nejvýše 60 s.',ready:'Nahrávka je pouze v paměti. Můžeš ji poslechnout nebo výslovně přepsat.'}[info.status]);
    $('micStopBtn').disabled = info.status !== 'recording';
    $('previewBtn').disabled = $('transcribeBtn').disabled = info.status !== 'ready';
    if (info.blob) voiceBlob = info.blob;
    $('micBtn').disabled = ['permission','recording'].includes(info.status) || !current?.microphone || !current?.lesson?.exercise || Boolean(current?.lesson?.evaluation);
  }});
  $('micBtn').addEventListener('click', () => { stopAudio(); clearPreview(); recordingScope = renderedDraftKey; recorder?.start(); });
  $('micStopBtn').addEventListener('click', () => recorder?.stop());
  $('voiceCancelBtn').addEventListener('click', () => { stopAudio(); recorder?.cancel(); clearPreview(); });
  $('previewBtn').addEventListener('click', () => { if (!voiceBlob) return; stopAudio(); if (previewURL) URL.revokeObjectURL(previewURL); previewURL = URL.createObjectURL(voiceBlob); activeAudio = new Audio(previewURL); activeAudio.play().catch(() => notify('Přehrávání vyžaduje ruční spuštění.')); });
  $('transcribeBtn').addEventListener('click', async () => {
    if (!voiceBlob || recordingScope !== renderedDraftKey) return;
    stopAudio(); $('transcribeBtn').disabled = true;
    const raw = new Uint8Array(await voiceBlob.arrayBuffer()); let binary = ''; for (const byte of raw) binary += String.fromCharCode(byte);
    if (await controller.act('transcribe',{audio_base64:btoa(binary),mime_type:voiceBlob.type})) { voiceBlob = null; $('transcribeBtn').disabled = true; $('previewBtn').disabled = true; }
  });
  $('transcriptInput').addEventListener('input', () => { const v = controller.draft('voice'); if (v?.id) saveDraft('voice',{...v,text:$('transcriptInput').value}); });
  $('useTranscriptBtn').addEventListener('click', () => { const v = controller.draft('voice'); if (!v?.id || !$('transcriptInput').value.trim()) return; const value = $('transcriptInput').value; saveDraft('voice',{...v,text:value,used:true}); saveDraft('answer',value); $('answerInput').value = value; $('answerMode').textContent = 'Hlasová odpověď · potvrzený přepis'; $('writeModeBtn').hidden = false; $('answerInput').focus({preventScroll:true}); });
  $('writeModeBtn').addEventListener('click', () => { const v = controller.draft('voice'); if (v?.id) saveDraft('voice',{...v,used:false}); $('answerMode').textContent = 'Psaná odpověď'; $('writeModeBtn').hidden = true; });
  async function showHistory(id) {
    try {
      const h = await request('/api/french-tutor/history/' + id), panel = $('historyDetail'); panel.replaceChildren(); panel.hidden = false;
      text(panel,'h3','Uložená probraná část');
      for (const a of h.attempts) { text(panel,'p',a.prompt); text(panel,'p','Tvoje odpověď: ' + a.answer); text(panel,'p',a.evaluation.message); text(panel,'p','Vzor: ' + a.evaluation.expected); text(panel,'p',a.evaluation.explanation); }
      for (const a of h.unapplied) { text(panel,'p','Dřívější požadavek (' + a.status + '): ' + (a.answer || a.text || a.kind)); if (a.reply) text(panel,'p',a.reply); if (a.evaluation) { text(panel,'p',a.evaluation.message); text(panel,'p','Vzor: ' + a.evaluation.expected); text(panel,'p',a.evaluation.explanation); } }
      if (!h.attempts.length && !h.unapplied.length) text(panel,'p','Toto téma zatím nemá vyhodnocenou odpověď.');
    } catch (error) { notify(error.message); }
  }
  $('stopAudioBtn').addEventListener('click', stopAudio);
  $('fontSize').addEventListener('change', () => document.documentElement.style.setProperty('--board-font', $('fontSize').value + 'px'));
  $('layoutBtn').addEventListener('click', () => { const wide = $('desk').classList.toggle('wide'); $('layoutBtn').setAttribute('aria-pressed', String(wide)); $('layoutBtn').textContent = wide ? 'Pracovní stůl' : 'Velká tabule'; });
  $('refreshBtn').addEventListener('click', () => controller.load());
  window.addEventListener('pagehide', () => { stopAudio(); recorder?.cancel(); clearPreview(); });
  controller.load();
}
