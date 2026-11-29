const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

class Element {
  constructor(tag) { this.tag = tag; this.children = []; this.listeners = {}; this._text = ''; this.open = false; this.value = ''; this.disabled = false; }
  set textContent(value) { this._text = String(value); this.children = []; }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(''); }
  set innerHTML(_) { throw new Error('Untrusted email content must remain text'); }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = [...children]; this._text = ''; }
  addEventListener(name, callback) { this.listeners[name] = callback; }
  setAttribute(name, value) { (this.attributes ||= {})[name] = String(value); }
  showModal() { this.open = true; }
  close() { this.open = false; }
  async click() { if (!this.disabled) await this.listeners.click?.({target: this}); }
}

function find(element, label) {
  if (element.tag === 'button' && element.textContent === label) return element;
  for (const child of element.children) { const result = find(child, label); if (result) return result; }
  return null;
}

(async () => {
  const ids = Object.fromEntries(['replyEditor','replyRecipient','replySubject','replyBody','replyStatus','replyForm',
    'closeEditor','status','notice','cards','hours','archived','replyConfirmation','replyQuestion','replySender',
    'reallySendReply','backToReply','prepareReplySend','saveReplyDraft','importancePreferences','visibilityPreferences',
    'pushcutForm','pushcutCockpitUrl','pushcutWebhook','pushcutEnabled','savePushcut','testPushcut',
    'pushcutStatus','pushcutTestStatus'].map(id => [id, new Element(id)]));
  const metadata = {title: 'Podklady', domain: 'work', document_type: 'email', counterparty: 'Firma', tags: ['schůzka']};
  const data = {schedule: {}, sources: [], assessment_errors: 0, archived: [], importance_preferences: [],
    cards: [{id: 'important', header: {subject: '<img src=x onerror=alert(1)>', sender: 'Firma', date: '4. 11.'},
      created_at: '2026-11-04', status: 'awaiting_confirmation', proposal_digest: 'original-digest',
      message: {body_text: 'CELÉ TĚLO A KONEC'}, proposal: {summary: 'Schůzka', reason: 'Je třeba odpověď',
        metadata, reply_subject: 'Re: Schůzka', reply_draft: 'Potvrzuji účast.'}}],
    hours: [{text: '18:00: Firma — Reklama', ids: ['low-1','low-2'], messages: [
      {id: 'low-1', text: 'Firma — Reklama'}, {id: 'low-2', text: '<script> — Jiné novinky'}]}]};
  const calls = [], intervals = [], calendarOpens = [];
  let confirmChoice = true;
  let preparationCount = 0;
  let preparationHold = null;
  let pushcutHold = null;
  let visibilityHold = null;
  let visibilityFailure = null;
  let savedHours = null;
  let followupsOpen = false, followupsRefreshes = 0, followupsHold = null;
  const followupAttachments = [];
  const context = {document: {getElementById: id => ids[id], createElement: tag => new Element(tag)},
    window: {setInterval: fn => intervals.push(fn), confirm: () => confirmChoice,
      SamanthaEmailFollowups: {isOpen: () => followupsOpen,
        refresh: async () => {followupsRefreshes++; if (followupsHold) await followupsHold;},
        attach: (card, item) => followupAttachments.push(item.id), syncCards() {}},
      SamanthaCalendarDraft: {isOpen: () => false, open: async item => calendarOpens.push(item.id)}},
    fetch: async (url, options) => {
      const payload = options?.body ? JSON.parse(options.body) : null;
      calls.push({url, payload});
      if (url.endsWith('/pushcut/configure')) data.pushcut = {
        enabled: payload.enabled, configured: true, cockpit_url: payload.cockpit_url, counts: {}
      };
      if (url.endsWith('/pushcut/test')) {
        if (pushcutHold) await pushcutHold;
        return {ok: true, json: async () => ({ok: true, status: 'accepted'})};
      }
      if (url.endsWith('/edit')) { data.cards[0].proposal = payload.proposal; data.cards[0].proposal_digest = 'new-digest'; }
      if (url.endsWith('/prepare-reply')) {
        if (preparationHold) await preparationHold;
        preparationCount += 1;
        return {ok: true, json: async () => ({ok: true, prepared: {
          recipient_name: 'Firma', recipient: 'reply@example.test', sender: 'owner@example.test',
          subject: data.cards[0].proposal.reply_subject, body: data.cards[0].proposal.reply_draft,
          confirmation_token: `token-${preparationCount}`, confirmation_digest: `digest-${preparationCount}`
        }})};
      }
      if (url.endsWith('/send-reply')) data.cards[0].reply = {status: 'smtp_sent'};
      if (url.endsWith('/remember-importance')) data.importance_preferences = [{id: 'pref-1',
        sender: 'sender@example.test', subject: data.cards[0].header.subject}];
      if (url.endsWith('/forget-importance')) data.importance_preferences = [];
      if (url.endsWith('/remember-visibility')) {
        if (visibilityFailure === 'network') throw new Error('Síť není dostupná.');
        if (visibilityFailure) return {ok: true, json: async () => ({ok: false, message: visibilityFailure})};
        if (visibilityHold) await visibilityHold;
        savedHours = JSON.parse(JSON.stringify(data.hours));
        data.visibility_preferences = [{id: 'visibility-1', sender: '<script>@example.test', subject: 'Reklama', scope: 'sender'}];
        data.hours[0].ids = data.hours[0].ids.filter(id => id !== payload.id);
        data.hours[0].messages = data.hours[0].messages.filter(message => message.id !== payload.id);
        data.hours[0].text = '18:00: <script> — Jiné novinky';
      }
      if (url.endsWith('/forget-visibility')) { data.visibility_preferences = []; data.hours = savedHours; }
      if (url.endsWith('/dismiss')) data.hours = [];
      if (url.endsWith('/archive')) { data.archived.push(data.cards.pop()); }
      const result = url.endsWith('/overview') ? {ok: true, ...data} : url.endsWith('/edit')
        ? {ok: true, proposal_digest: 'new-digest'} : url.endsWith('/send-reply')
        ? {ok: true, receipt: {status: 'smtp_sent', sent_copy_status: 'saved'}} : {ok: true};
      return {ok: true, json: async () => JSON.parse(JSON.stringify(result))};
    }, Date, Error, JSON};
  const source = fs.readFileSync(path.join(__dirname, '../app/frontend/email_agent/app.js'), 'utf8');
  vm.runInNewContext(source, context);
  const flush = () => new Promise(resolve => setImmediate(resolve));
  await flush();
  assert.match(ids.cards.textContent, /CELÉ TĚLO A KONEC/);
  assert.match(ids.cards.textContent, /<img src=x onerror=alert\(1\)>/);
  assert.equal(followupsRefreshes, 1);
  assert.deepEqual(followupAttachments, ['important']);
  const primaryRow = ids.cards.children[0].children.find(child => child.className === 'actions email-primary-actions');
  assert.deepEqual(primaryRow.children.map(child => child.textContent), ['Odpovědět','Uložit do archivu']);
  const moreActions = ids.cards.children[0].children.find(child => child.className === 'email-more-actions');
  assert.equal(moreActions.open, false);
  assert.deepEqual(moreActions.children[1].children.map(child => child.textContent), ['Ignorovat','Příště nedůležité','Smazat z Cockpitu']);
  moreActions.open = true;
  await intervals[0]();
  assert.equal(ids.cards.children[0].children.find(child => child.className === 'email-more-actions').open, true,
    'An ordinary refresh keeps additional actions open');
  followupsOpen = true;
  const callsBeforeFollowupEdit = calls.length;
  await intervals[0]();
  assert.equal(calls.length, callsBeforeFollowupEdit, 'The shared timer preserves an open follow-up form');
  followupsOpen = false;
  let releaseFollowupRead;
  followupsHold = new Promise(resolve => {releaseFollowupRead = resolve;});
  const beforeFollowupCard = ids.cards.children[0];
  const duringFollowupRefresh = intervals[0]();await flush();
  followupsOpen = true;releaseFollowupRead();await duringFollowupRefresh;
  assert.equal(ids.cards.children[0], beforeFollowupCard, 'Opening the form during a read prevents late page replacement');
  followupsOpen = false;followupsHold = null;
  assert.doesNotMatch(ids.cards.textContent, /Návrh do kalendáře je připravený/);
  data.cards[0].calendar_suggestion = {status: 'ready'};
  await intervals[0]();
  assert.match(ids.cards.textContent, /Návrh do kalendáře je připravený/);
  await find(ids.cards, 'Do kalendáře').click();
  assert.deepEqual(calendarOpens, ['important']);
  assert.equal(calls.some(call => call.url.endsWith('/calendar-draft')), false,
    'The existing calendar editor owns prepare/import; the email card starts no model itself');
  const initialProposal = {...data.cards[0].proposal};
  data.cards[0].proposal = {...initialProposal, reply_subject: '', reply_draft: ''};
  await intervals[0]();
  const writeReply = find(ids.cards, 'Odpovědět');
  assert.ok(writeReply, 'A card without a generated draft must offer a blank editor');
  const mutationsBeforeOpen = calls.filter(call => call.payload !== null).length;
  await writeReply.click();
  assert.equal(ids.replyEditor.open, true);
  assert.equal(ids.replyBody.value, '');
  assert.equal(ids.replySubject.value, `Re: ${data.cards[0].header.subject}`);
  assert.equal(calls.filter(call => call.payload !== null).length, mutationsBeforeOpen,
    'Opening an empty editor must not save, prepare or send a reply');
  ids.replyBody.value = 'Děkuji za zprávu.';
  await intervals[0]();
  assert.equal(ids.replyBody.value, 'Děkuji za zprávu.', 'Polling preserves a new manual draft');
  await ids.replyForm.listeners.submit({preventDefault() {}});
  assert.equal(data.cards[0].proposal.reply_draft, 'Děkuji za zprávu.');
  assert.equal(calls.some(call => /prepare-reply|send-reply/.test(call.url)), false);
  await find(ids.cards, 'Odpovědět').click();
  assert.equal(ids.replyBody.value, 'Děkuji za zprávu.');
  await ids.closeEditor.click();
  data.cards[0].proposal = {...initialProposal, reply_subject: '', reply_draft: ''};
  for (const status of ['sending', 'delivery_unknown', 'smtp_sent']) {
    data.cards[0].reply = {status};
    await intervals[0]();
    assert.equal(find(ids.cards, 'Odpovědět'), null, `Do not reopen a ${status} reply`);
    assert.equal(find(ids.cards, 'Odpovědět'), null);
  }
  delete data.cards[0].reply;
  data.cards[0].proposal = initialProposal;
  data.cards[0].proposal_digest = 'original-digest';
  await intervals[0]();
  calls.length = 0;
  await find(ids.cards, 'Příště nedůležité').click();
  assert.equal(data.cards.length, 1, 'Preference must not dismiss the current card');
  assert.equal(calls.some(call => /dismiss|archive|send-reply/.test(call.url)), false);
  assert.deepEqual(calls.find(call => call.url.endsWith('/remember-importance')).payload, {id: 'important'});
  assert.match(ids.importancePreferences.textContent, /sender@example.test/);
  assert.match(ids.importancePreferences.textContent, /<img src=x onerror=alert\(1\)>/);
  await find(ids.importancePreferences, 'Zrušit preferenci').click();
  assert.deepEqual(calls.find(call => call.url.endsWith('/forget-importance')).payload, {id: 'pref-1'});
  assert.equal(data.cards.length, 1);
  assert.equal(data.importance_preferences.length, 0);
  const hourBefore = JSON.stringify(data.hours);
  assert.match(ids.hours.textContent, /Příště nezobrazovat…/);
  assert.doesNotMatch(ids.hours.textContent, /Příště nedůležité/);
  assert.match(ids.hours.textContent, /<script> — Jiné novinky/);
  for (const failure of ['Nelze uložit <script> pravidlo.', 'network']) {
    visibilityFailure = failure;
    const failedButton = find(ids.hours, 'Příště nezobrazovat od odesílatele');
    await failedButton.click();
    assert.equal(JSON.stringify(data.hours), hourBefore, 'A failed save preserves the hour');
    const expected = failure === 'network' ? 'Síť není dostupná.' : failure;
    assert.ok(ids.hours.textContent.includes(expected), 'The error must be visible next to the action');
    assert.equal(failedButton.disabled, false, 'Failure permits a deliberate retry');
    await intervals[0]();
  }
  visibilityFailure = null;
  calls.length = 0;
  let releaseVisibility;
  visibilityHold = new Promise(resolve => { releaseVisibility = resolve; });
  const hideButton = find(ids.hours, 'Příště nezobrazovat od odesílatele');
  const hiding = hideButton.click();
  await flush(); await hideButton.click();
  assert.equal(calls.filter(call => call.url.endsWith('/remember-visibility')).length, 1, 'Double click stores one rule');
  releaseVisibility(); await hiding; visibilityHold = null;
  assert.deepEqual(calls.find(call => call.url.endsWith('/remember-visibility')).payload, {id: 'low-1'});
  assert.deepEqual(data.hours[0].ids, ['low-2']);
  assert.equal(find(ids.hours, 'Příště nezobrazovat od odesílatele').disabled, false);
  assert.equal(data.cards.length, 1, 'Hiding low mail keeps the important card');
  assert.match(ids.visibilityPreferences.textContent, /<script>@example.test/);
  assert.match(ids.visibilityPreferences.textContent, /bez ohledu na předmět/);
  assert.match(ids.notice.textContent, /v tomto účtu/);
  const senderPreference = data.visibility_preferences[0];
  data.visibility_preferences = [{id: 'legacy', sender: 'old@example.test', subject: 'Starší úzké pravidlo'}];
  await intervals[0]();
  assert.match(ids.visibilityPreferences.textContent, /podobný předmět: Starší úzké pravidlo/);
  data.visibility_preferences = [senderPreference];
  await intervals[0]();
  await find(ids.visibilityPreferences, 'Zrušit nezobrazování').click();
  assert.deepEqual(calls.find(call => call.url.endsWith('/forget-visibility')).payload, {id: 'visibility-1'});
  assert.equal(JSON.stringify(data.hours), hourBefore, 'Cancelling restores the prior hourly row');
  assert.equal(calls.some(call => /dismiss|archive|send-reply/.test(call.url)), false);
  await find(ids.cards, 'Odpovědět').click();
  assert.equal(ids.replyEditor.open, true);
  ids.replySubject.value = 'Můj předmět'; ids.replyBody.value = 'Moje upravená odpověď';
  const count = calls.length;
  await intervals[0]();
  assert.equal(calls.length, count, 'Polling must not overwrite an open editor');
  const submitter = new Element('button');
  await ids.replyForm.listeners.submit({preventDefault() {}, submitter});
  const edit = calls.find(call => call.url.endsWith('/edit'));
  assert.equal(edit.payload.proposal.reply_subject, 'Můj předmět');
  assert.equal(edit.payload.proposal.reply_draft, 'Moje upravená odpověď');
  assert.equal(edit.payload.expected_digest, 'original-digest');
  assert.equal(ids.replyEditor.open, false);
  assert.equal(submitter.disabled, false);
  await find(ids.cards, 'Odpovědět').click();
  ids.replyBody.value = 'Text ke skutečnému druhému potvrzení';
  let releasePreparation;
  preparationHold = new Promise(resolve => { releasePreparation = resolve; });
  const preparing = ids.prepareReplySend.click();
  await flush();
  assert.equal(ids.closeEditor.disabled, true);
  let preventedCancel = false;
  ids.replyEditor.listeners.cancel({preventDefault() { preventedCancel = true; }});
  assert.equal(preventedCancel, true);
  await ids.closeEditor.click();
  assert.equal(ids.replyEditor.open, true);
  releasePreparation(); await preparing; preparationHold = null;
  assert.equal(calls.filter(call => call.url.endsWith('/send-reply')).length, 0);
  assert.equal(ids.replyConfirmation.hidden, false);
  assert.match(ids.replyQuestion.textContent, /reply@example.test/);
  assert.match(ids.replySender.textContent, /owner@example.test/);
  assert.equal(ids.replyBody.readOnly, true);
  await ids.backToReply.click();
  assert.equal(ids.replyBody.readOnly, false);
  ids.replyBody.value = 'Ještě upravený konečný text';
  await ids.prepareReplySend.click();
  await ids.reallySendReply.click();
  await ids.reallySendReply.click();
  const sent = calls.filter(call => call.url.endsWith('/send-reply'));
  assert.equal(sent.length, 1);
  assert.equal(sent[0].payload.confirmed, true);
  assert.equal(sent[0].payload.confirmation_token, 'token-2');
  assert.equal(sent[0].payload.confirmation_digest, 'digest-2');
  assert.equal(data.cards[0].proposal.reply_draft, 'Ještě upravený konečný text');
  assert.equal(ids.replyEditor.open, false);
  await find(ids.hours, 'Smazat z Cockpitu').click();
  assert.deepEqual(calls.find(call => call.url.endsWith('/dismiss')).payload.ids, ['low-1','low-2']);
  assert.equal(data.hours.length, 0);
  confirmChoice = false;
  await find(ids.cards, 'Uložit do archivu').click();
  assert.equal(calls.filter(call => call.url.endsWith('/archive')).length, 0);
  confirmChoice = true;
  await find(ids.cards, 'Uložit do archivu').click();
  assert.equal(calls.filter(call => call.url.endsWith('/archive')).length, 1);
  assert.equal(calls.find(call => call.url.endsWith('/archive')).payload.proposal_digest, 'new-digest');
  assert.equal(data.cards.length, 0);
  assert.equal(calls.some(call => /purge|trash/.test(call.url)), false);
  ids.pushcutWebhook.value = 'https://api.pushcut.io/browser-test-secret/notifications/SamanthaEmail';
  ids.pushcutCockpitUrl.value = 'https://synthetic.example.test/emails-to-resolve/';
  ids.pushcutEnabled.checked = true;
  ids.pushcutWebhook.listeners.input({});
  await intervals[0]();
  assert.equal(ids.pushcutEnabled.checked, true, 'Polling preserves unsaved notification choices');
  assert.match(ids.pushcutWebhook.value, /browser-test-secret/);
  await ids.testPushcut.click();
  assert.equal(calls.filter(call => call.url.endsWith('/pushcut/test')).length, 0, 'Save changes before testing');
  await ids.pushcutForm.listeners.submit({preventDefault() {}});
  const configuration = calls.find(call => call.url.endsWith('/pushcut/configure'));
  assert.equal(configuration.payload.enabled, true);
  assert.equal(ids.pushcutWebhook.value, '', 'Saved webhook is never returned to the field');
  let releasePushcut;
  pushcutHold = new Promise(resolve => { releasePushcut = resolve; });
  const testing = ids.testPushcut.click();
  await flush(); await ids.testPushcut.click();
  assert.equal(calls.filter(call => call.url.endsWith('/pushcut/test')).length, 1, 'Double click sends one test');
  releasePushcut(); await testing;
  const testCall = calls.find(call => call.url.endsWith('/pushcut/test'));
  assert.equal(testCall.payload.confirmed, true);
  assert.match(testCall.payload.request_id, /^[a-z0-9_]{8,100}$/);
  assert.match(ids.pushcutTestStatus.textContent, /Pushcut test přijal/);
  console.log('Email agent frontend: editor, polling, two-step reply, dismissal and archive OK');
})().catch(error => { console.error(error); process.exitCode = 1; });
