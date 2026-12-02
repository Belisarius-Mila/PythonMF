/* One shared revision; no automatic POST retry, polling, model or development tools. */
'use strict';
function createTutorController({request, storage, uuid, render, notify}) {
  const prefix = 'janicka.french-tutor.foundation.v1.';
  let state = null, busy = false;
  const read = key => JSON.parse(storage.getItem(prefix + key) || 'null');
  const save = (key, value) => storage.setItem(prefix + key, JSON.stringify(value));
  const pending = () => read('pending');
  const emit = () => render(state, {busy, pending: Boolean(pending())});
  async function load() {
    try {
      const p = pending();
      if (p) {
        const receipt = await request('/api/french-tutor/operations/' + p.data.request_id);
        if (receipt.recorded) {
          storage.removeItem(prefix + 'pending');
          state = receipt.state;
          notify('Původní akce je dohledaná. Nic nebylo odesláno znovu.');
        } else {
          notify('Původní akce zatím není potvrzená. Text zůstává zachovaný; opakované odeslání je zablokované. Obnov stav později.');
        }
      }
      state = await request('/api/french-tutor/state');
      emit();
    } catch (error) { notify(error.message); }
    return state;
  }
  async function act(action, extra = {}) {
    if (busy || pending()) { notify('Nejdřív ověř původní akci tlačítkem Obnovit stav.'); return false; }
    const lesson = state && state.lesson;
    const data = Object.assign({request_id: uuid(), confirmed: true}, action === 'start' ? {} : {lesson_id: lesson && lesson.id, revision: lesson && lesson.revision}, extra);
    // If browser storage is unavailable, do not send an action that could lose its ID.
    try { save('pending', {action, data}); } catch (_) { notify('Prohlížeč nemůže uchovat rozpracovaný požadavek. Povol místní úložiště pro tuto učebnu. Nic se neodeslalo.'); return false; }
    busy = true; emit();
    try {
      state = await request('/api/french-tutor/' + action, data);
      storage.removeItem(prefix + 'pending');
      notify('Uloženo.');
      return true;
    } catch (error) {
      if ([400, 403, 409].includes(error.status)) {
        storage.removeItem(prefix + 'pending');
        // Refresh the authoritative revision after rejection, preserving both drafts.
        try { state = await request('/api/french-tutor/state'); } catch (_) { /* Keep current view. */ }
      }
      notify(error.message);
      return false;
    } finally { busy = false; emit(); }
  }
  function draftKey(kind) {
    const l = state && state.lesson;
    return 'draft.' + kind + '.' + (l ? l.id + (kind === 'answer' ? '.' + l.position : '') : 'setup');
  }
  function draft(kind, value) {
    if (value === undefined) return read(draftKey(kind)) || '';
    save(draftKey(kind), value);
    return value;
  }
  return {load, act, draft, getState: () => state};
}
if (typeof module !== 'undefined') module.exports = {createTutorController};
if (typeof document !== 'undefined') {
  const $ = id => document.getElementById(id);
  let current = null, activeAudio = null, grammarOpen = false, renderedDraftKey = '';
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
      if (!result || result.phase !== 'foundation' || !Array.isArray(result.topics)) throw new Error('Výsledek není potvrzený. Obnov původní stav.');
    }
    return result;
  }
  let browserStorage;
  try { browserStorage = window.localStorage; }
  catch (_) {
    browserStorage = {getItem: () => null, removeItem: () => {}, setItem: () => { throw new Error('Úložiště není dostupné.'); }};
  }
  const controller = createTutorController({request, storage: browserStorage, uuid: () => crypto.randomUUID(), notify,
    render(state, flags) {
      if (!state) return;
      current = state; const l = state.lesson, ex = l && l.exercise;
      $('notice').textContent = state.notice;
      const topic = $('topic').value;
      $('topic').replaceChildren();
      for (const t of state.topics) { const o = document.createElement('option'); o.value = t.id; o.textContent = t.title; $('topic').append(o); }
      if (state.topics.some(t => t.id === topic)) $('topic').value = topic;
      const blocked = flags.busy || flags.pending;
      $('startBtn').disabled = blocked || Boolean(l && !l.complete);
      $('topic').disabled = blocked || Boolean(l && !l.complete);
      $('answerBtn').disabled = blocked || !ex || Boolean(l.evaluation);
      $('answerInput').disabled = blocked || !ex || Boolean(l.evaluation);
      $('chatBtn').disabled = blocked || !l;
      $('hintBtn').disabled = blocked || !ex || Boolean(l.evaluation) || l.hinted;
      $('grammarBtn').disabled = blocked || !ex;
      $('counter').textContent = l ? l.complete ? 'Lekce dokončená' : `${l.position + 1} / ${l.total}` : 'Připraveno';
      $('lessonLabel').textContent = l ? (state.topics.find(t => t.id === l.topic)?.title || l.topic) : 'DNEŠNÍ LEKCE';
      $('instruction').textContent = ex ? ex.instruction : l ? 'Hotovo pro dnešek. Můžeš začít další lekci.' : 'Vyber látku vlevo a začni.';
      $('prompt').textContent = ex ? ex.prompt : l ? 'Très bien, Jana.' : 'Bonjour, Jana.';
      $('prompt').lang = l && l.topic === 'vocabulary' || l && l.topic === 'sentences' ? 'cs' : 'fr';
      $('source').textContent = ex ? 'Slovník Francouzština Jana · psaní' : `Připraveno ${state.vocabulary_count} kartiček ze slovníku Jany.`;
      $('wordAudioBtn').disabled = !ex || !ex.audio_url;
      $('readBtn').disabled = !ex || !(ex.hint || l.evaluation) || !('speechSynthesis' in window);
      $('nextBtn').hidden = !(l && l.evaluation); $('nextBtn').disabled = blocked;
      $('hint').hidden = !(ex && ex.hint && !l.evaluation); $('hint').textContent = ex && ex.hint ? 'Nápověda: ' + ex.hint : '';
      const key = l ? l.id + ':' + l.position : 'setup';
      if (key !== renderedDraftKey) { grammarOpen = false; renderedDraftKey = key; }
      $('answerInput').value = l && l.evaluation ? l.answer : controller.draft('answer');
      $('chatInput').value = controller.draft('chat');
      $('messages').replaceChildren();
      for (const message of l ? l.messages : []) { const div = text($('messages'), 'div', '', 'message ' + message.role); text(div, 'span', message.role === 'user' ? 'Jana' : 'Průvodce · první fáze', 'who'); text(div, 'div', message.text); }
      $('analysis').replaceChildren();
      if (l && l.evaluation) {
        const e = l.evaluation, div = text($('analysis'), 'div', '', 'feedback ' + e.verdict);
        text(div, 'strong', e.message); text(div, 'p', 'Tvoje odpověď: ' + l.answer, 'answer-text');
        text(div, 'p', 'Vzor: ' + e.expected, 'answer-text'); text(div, 'p', e.explanation);
      } else text($('analysis'), 'p', 'Výsledek se objeví po odeslání. Není kam spěchat.', 'muted');
      $('grammar').replaceChildren();
      if (l && !l.grammar.hidden) {
        text($('grammar'), 'h3', l.grammar.title); text($('grammar'), 'p', l.grammar.rule); text($('grammar'), 'p', l.grammar.example);
        const table = document.createElement('table'); table.setAttribute('aria-label', 'Tvary slovesa');
        for (const f of l.grammar.forms) { const tr = document.createElement('tr'); text(tr, 'td', f.person); text(tr, 'td', f.form); table.append(tr); }
        $('grammar').append(table);
      }
      $('grammar').hidden = !grammarOpen; $('grammarBtn').setAttribute('aria-expanded', String(grammarOpen));
      $('grammarBtn').textContent = grammarOpen ? 'Sbalit gramatiku' : 'Otevřít gramatiku';
      const totals = state.totals || state.progress.reduce((a, p) => ({attempts: a.attempts + p.attempts, independent: a.independent + p.independent, helped: a.helped + p.helped, misses: a.misses + p.misses, checks: a.checks + p.checks}), {attempts: 0, independent: 0, helped: 0, misses: 0, checks: 0});
      $('progressSummary').textContent = `${totals.attempts} odpovědí · ${totals.independent} správně samostatně · ${totals.helped} s pomocí · ${totals.misses} k opravě · ${totals.checks} ke kontrole varianty.`;
      $('progressList').replaceChildren();
      for (const p of state.progress.filter(p => p.ready).slice(0, 5)) text($('progressList'), 'li', (p.label || 'Látka z předchozí lekce') + ' — připravené k opakování');
      $('history').textContent = `Uloženo ${state.history.length}${state.history.length === 10 ? '+' : ''} posledních lekcí. Další lekce nabídne přednostně látku k opakování.`;
    }});
  function stopAudio() { if (activeAudio) { activeAudio.pause(); activeAudio = null; } if ('speechSynthesis' in window) speechSynthesis.cancel(); }
  function saveDraft(kind, value) { try { controller.draft(kind, value); } catch (_) { notify('Rozpracovaný text nelze uložit v prohlížeči. Nezavírej stránku.'); } }
  $('answerInput').addEventListener('input', () => saveDraft('answer', $('answerInput').value));
  $('chatInput').addEventListener('input', () => saveDraft('chat', $('chatInput').value));
  $('startForm').addEventListener('submit', event => { event.preventDefault(); stopAudio(); controller.act('start', {topic: $('topic').value}); });
  $('answerForm').addEventListener('submit', event => { event.preventDefault(); saveDraft('answer', $('answerInput').value); stopAudio(); controller.act('answer', {answer: $('answerInput').value}); });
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
    stopAudio(); const lesson = current?.lesson; const url = lesson?.exercise?.audio_url;
    if (!url) return;
    // Hearing the French answer is help in a word/translation exercise.
    if (['vocabulary', 'sentences'].includes(lesson.topic) && !lesson.hinted && !lesson.evaluation) {
      if (!await controller.act('hint')) return;
    }
    activeAudio = new Audio(url);
    activeAudio.play().catch(() => notify('Nápověda je uložená. Pro poslech znovu klepni na přehrání; prohlížeč vyžaduje ruční spuštění zvuku.'));
  });
  $('readBtn').addEventListener('click', () => {
    stopAudio(); const ex = current?.lesson?.exercise; if (!ex?.hint) return;
    const voice = speechSynthesis.getVoices().find(v => /^fr[-_]/i.test(v.lang));
    if (!voice) { notify('V tomto prohlížeči není připravený francouzský hlas. Nahrávku slovíčka lze přehrát samostatně.'); return; }
    const utterance = new SpeechSynthesisUtterance(ex.hint); utterance.lang = 'fr-FR'; utterance.voice = voice; utterance.rate = 0.85;
    utterance.onerror = () => notify('Francouzský text se nepodařilo přečíst.'); speechSynthesis.speak(utterance);
  });
  $('stopAudioBtn').addEventListener('click', stopAudio);
  $('fontSize').addEventListener('change', () => document.documentElement.style.setProperty('--board-font', $('fontSize').value + 'px'));
  $('layoutBtn').addEventListener('click', () => { const wide = $('desk').classList.toggle('wide'); $('layoutBtn').setAttribute('aria-pressed', String(wide)); $('layoutBtn').textContent = wide ? 'Pracovní stůl' : 'Velká tabule'; });
  $('refreshBtn').addEventListener('click', () => controller.load());
  window.addEventListener('pagehide', stopAudio);
  controller.load();
}
