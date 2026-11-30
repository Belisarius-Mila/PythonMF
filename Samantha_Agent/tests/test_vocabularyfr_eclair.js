const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {browser,storage,flush}=require('./fixtures/vocabulary_fr_eclair_browser.js');
const {finalText,mediaPath}=require('../../docs/vocabulary-fr/eclair.js');
const origin=process.env.ECLAIR_TEST_ORIGIN;
async function control(seconds){const r=await fetch(origin+'/test/advance',{method:'POST',body:JSON.stringify({seconds})});assert.equal(r.status,200);}
async function settle(...views){for(let n=0;n<4;n++){await Promise.all(views.map(v=>v.app.poll()));await flush();}}
async function waitPhase(phase,...views){for(let n=0;n<120;n++){await settle(...views);if(views.every(v=>v.app.state.phase===phase))return;await new Promise(r=>setTimeout(r,5));}assert.deepEqual(views.map(v=>v.app.state.phase),views.map(()=>phase));}
async function advance(ms,...views){await control(ms/1000);for(const v of views)v.advance(ms);await settle(...views);}
async function pair(t,options={}){
 const a=await browser(origin,options);t.after(()=>a.close());await a.app.enter();assert.ok(a.app.state,a.element('Status').textContent);
 const b=await browser(origin,{url:a.element('Invite').value,name:'Míla',...options.guest});t.after(()=>b.close());await b.app.enter();await settle(a,b);return [a,b];
}
async function start(a,b,waitPrepare=true){await b.app.mutate('confirm');await settle(a,b);assert.equal(a.app.state.confirmed[1],true,b.element('Status').textContent);await a.app.mutate('start');await settle(a,b);assert.notEqual(a.app.state.phase,'waiting',a.element('Status').textContent);if(waitPrepare)await waitPhase('eclair_prepare',a,b);}
function click(view,column,text){const button=view.element(column==='pronoun'?'Pronouns':'Verbs').children.find(n=>(n.dataset.text===text||(column==='pronoun'&&n.dataset.text.split(' / ').includes(text))));assert.ok(button,text);button.click();return button;}

test('pure presentation helpers keep opaque assets and tied maximum scores',()=>{
 assert.equal(mediaPath('/eclair-media/'+'a'.repeat(64)+'.mp3'),true);
 for(const s of ['https://evil.test/a.mp3','/eclair-media/../rounds.json','javascript:alert(1)'])assert.equal(mediaPath(s),false);
 assert.match(finalText({players:[{name:'A'},{name:'B'}],scores:[40,40],maxScore:40}),/Remíza/);
 assert.equal(finalText({solo:true,players:[{name:'Jana'}],scores:[18],maxScore:20}),'Jana: 18 z 20 bodů (90 %).');
 const css=fs.readFileSync(path.resolve(__dirname,'../../docs/vocabulary-fr/eclair.css'),'utf8');
 assert.match(css,/\.eclair-choices\{display:grid;grid-template-columns:repeat\(2,minmax\(0,1fr\)\)/);
 assert.match(css,/@media\(max-width:760px\)/);assert.match(css,/\.solved/);assert.match(css,/\.wrong/);
 assert.match(css,/@media\(min-width:761px\) and \(max-height:780px\)/);assert.match(css,/eclair-in-game \.eclair-card\{min-height:2\.1rem/);
});

test('solo plays a complete ten-round game and rematch without join, guest confirmation or invitation',{skip:!origin},async t=>{
 const a=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1'});t.after(()=>a.close());
 assert.match(a.element('HeaderMode').textContent,/pro jednoho/);assert.equal(a.element('SoloLink').getAttribute('aria-current'),'page');
 a.element('Rounds').value='10';a.element('Seconds').value='4';await a.app.enter();
 assert.equal(a.app.state.solo,true);assert.equal(a.element('Scores').children.length,1);
 assert.equal(a.element('InvitePanel').hidden,true);assert.equal(a.element('Confirm').hidden,true);assert.equal(a.element('Start').disabled,false);
 assert.equal(a.app.session.inviteUrl,undefined);await a.app.mutate('start');await waitPhase('eclair_prepare',a);
 for(let round=1;round<=10;round++){
  await advance(2000,a);assert.equal(a.element('Pronouns').children.length,6);click(a,'pronoun','elle');click(a,'verb','parle');
  for(let n=0;n<80&&!(a.app.state.ownColumns.pronoun.solved&&a.app.state.ownColumns.verb.solved);n++){await settle(a);await new Promise(r=>setTimeout(r,2));}
  assert.equal(a.element('Pronouns').children.filter(n=>n.classList.contains('solved')).length,1);
  assert.equal(a.element('Pronouns').children.find(n=>n.classList.contains('solved')).dataset.text,'il / elle');
  await advance(4000,a);assert.deepEqual(a.app.state.scores,[2*round]);assert.equal(a.app.state.roundIndex,round);
  assert.equal(a.element('Confirm').hidden,true);assert.equal(a.app.state.players.length,1);
  if(round<10){assert.equal(a.element('Next').disabled,false);await a.app.mutate('next');await waitPhase('eclair_prepare',a);}
 }
 assert.equal(a.app.state.phase,'finished');assert.equal(a.element('Final').textContent,'Jana: 20 z 20 bodů (100 %).');
 assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,10);
 const room=a.app.state.room;await a.app.mutate('rematch');await waitPhase('eclair_prepare',a);
 assert.equal(a.app.state.room,room);assert.equal(a.app.state.roundIndex,1);assert.deepEqual(a.app.state.scores,[0]);
 assert.equal(a.requests.filter(r=>/\/(?:join|confirm)$/.test(r.url)).length,0);
});

test('solo and duo keep separate saved games, with reload, result sound and timing intact',{skip:!origin},async t=>{
 const [duo,guest]=await pair(t);const session=duo.session,duoRoom=duo.app.state.room;duo.close();
 const soloURL=origin+'/vocabulary-fr/eclair.html?solo=1';
 const a=await browser(origin,{url:soloURL,session});t.after(()=>a.close());assert.equal(a.app.state,null);
 await a.app.enter();const soloRoom=a.app.state.room;assert.notEqual(soloRoom,duoRoom);
 await a.app.mutate('start');await waitPhase('eclair_prepare',a);await advance(2000,a);
 await a.app.mutate('timing',{seconds:10});assert.equal(a.app.state.roundSeconds,6);await advance(6000,a);
 a.close();const reloaded=await browser(origin,{url:soloURL,session});t.after(()=>reloaded.close());
 await reloaded.app.resume();assert.equal(reloaded.app.state.room,soloRoom);assert.equal(reloaded.app.state.settings.seconds,10);
 assert.equal(reloaded.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,0);
 await reloaded.app.mutate('next');await waitPhase('eclair_prepare',reloaded);
 assert.equal(reloaded.app.state.deadlineAt-reloaded.app.state.startAt,10);
 const back=await browser(origin,{session});t.after(()=>back.close());await back.app.resume();
 assert.equal(back.app.state.room,duoRoom);assert.equal(back.app.state.solo,false);
 assert.equal(back.element('Invite').value,duo.app.session.inviteUrl);assert.equal(back.element('Start').disabled,true);
 assert.equal(guest.app.state.room,duoRoom);
});

test('solo merged card keeps a feminine restored answer visibly selected',{skip:!origin},async t=>{
 const a=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1',fetcher:async(url,options,run)=>{
  const response=await run(),value=await response.json();
  if(value.ownColumns?.pronoun?.solved)value.ownColumns.pronoun.chosen='elle';
  return {ok:response.ok,status:response.status,json:async()=>value};
 }});t.after(()=>a.close());await a.app.enter();await a.app.mutate('start');await waitPhase('eclair_prepare',a);
 await advance(2000,a);click(a,'pronoun','il');
 for(let n=0;n<80&&!a.app.state.ownColumns.pronoun.solved;n++){await settle(a);await new Promise(r=>setTimeout(r,2));}
 assert.equal(a.app.state.ownColumns.pronoun.chosen,'elle');
 const selected=a.element('Pronouns').children.filter(n=>n.classList.contains('solved'));
 assert.equal(selected.length,1);assert.equal(selected[0].dataset.text,'il / elle');assert.equal(selected[0].getAttribute('aria-pressed'),'true');
});

test('solo uncertain creation and answer recovery keep one access and never resend the answer',{skip:!origin},async t=>{
 let loseCreate=true,loseAnswer=true;
 const options={url:origin+'/vocabulary-fr/eclair.html?solo=1',fetcher:async(url,request,run)=>{
  const result=await run();if(String(url)==='/api/vocabulary-fr/rooms'&&loseCreate){loseCreate=false;throw Error('lost solo creation');}
  if(String(url).endsWith('/answer')&&loseAnswer){loseAnswer=false;throw Error('lost solo answer');}return result;
 }};
 const a=await browser(origin,options);t.after(()=>a.close());await a.app.enter();assert.equal(a.app.state,null);a.close();
 const b=await browser(origin,{...options,session:a.session});t.after(()=>b.close());await b.app.enter();assert.equal(b.app.state.solo,true);
 const creates=[...a.requests,...b.requests].filter(r=>r.url==='/api/vocabulary-fr/rooms');
 assert.equal(creates.length,2);assert.equal(creates[0].payload.requestId,creates[1].payload.requestId);assert.equal(creates[1].payload.solo,true);
 await b.app.mutate('start');await waitPhase('eclair_prepare',b);await advance(2000,b);
 await b.app.mutate('answer',{column:'pronoun',cardId:b.app.state.pronounCards.find(c=>c.text==='il / elle').id},'pronoun');
 b.event('online');for(let n=0;n<80&&!b.element('Resume').hidden;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(b);assert.equal(b.app.state.ownColumns.pronoun.solved,true);assert.equal(b.requests.filter(r=>r.url.endsWith('/answer')).length,1);
 await advance(6000,b);assert.deepEqual(b.app.state.scores,[1]);assert.equal(b.element('Next').disabled,false);
});

test('solo unavailable capability and a modified invitation cannot create a different kind of game',{skip:!origin},async t=>{
 const a=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1',fetcher:async(url,options,run)=>{
  const response=await run(),value=await response.json();if(value.eclair)delete value.eclair.solo;
  return {ok:response.ok,status:response.status,json:async()=>value};
 }});t.after(()=>a.close());assert.equal(a.element('Enter').disabled,true);assert.match(a.element('Status').textContent,/aktualizaci/);
 await a.app.enter();assert.equal(a.requests.filter(r=>r.url==='/api/vocabulary-fr/rooms').length,0);
 const invalid=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1#room='+'a'.repeat(24)+'&invite='+'b'.repeat(64)});
 t.after(()=>invalid.close());assert.match(invalid.element('Status').textContent,/Pozvánka patří/);assert.equal(invalid.requests.length,0);
});

test('two real HTTP clients play all20 rounds, two columns, result audio, handshake and tie',{skip:!origin},async t=>{
 const [a,b]=await pair(t);assert.equal(a.element('Start').disabled,true);assert.equal(b.element('Options').hidden,true);
 assert.equal(b.win.location.href.includes('#'),false);await start(a,b);
 assert.equal(a.app.state.phase,'eclair_prepare');assert.equal(a.element('Pronouns').children.length,0);assert.match(a.element('Prompt').textContent,/mluví/);
 assert.equal(a.doc.body.classList.contains('eclair-in-game'),true);assert.equal(a.element('InvitePanel').hidden,true);
 for(let round=1;round<=20;round++){
  await advance(2000,a,b);assert.equal(a.app.state.phase,'eclair_active');assert.equal(a.element('Pronouns').children.length,6);assert.equal(a.element('Verbs').children.length,6);
  assert.deepEqual(a.app.state.verbCards,b.app.state.verbCards);
  assert.deepEqual(new Set(a.app.state.pronounCards.map(c=>c.text)),new Set(['je','tu','il / elle','nous','vous','ils / elles']));
  for(const v of [a,b]){click(v,'pronoun','elle');click(v,'verb','parle');}
  for(let n=0;n<30&&![a,b].every(v=>v.app.state.ownColumns.pronoun.solved&&v.app.state.ownColumns.verb.solved);n++){await settle(a,b);await new Promise(r=>setTimeout(r,2));}
  assert.ok([a,b].every(v=>v.app.state.ownColumns.pronoun.solved&&v.app.state.ownColumns.verb.solved),JSON.stringify([a,b].map(v=>({own:v.app.state.ownColumns,status:v.element('Status').textContent,answers:v.requests.filter(r=>r.url.endsWith('/answer')).map(r=>r.payload)}))));assert.equal(a.element('PronounNotice').textContent,'✓ Správně · +1 bod');
  for(const v of [a,b])assert.equal(v.element('Pronouns').children.filter(n=>n.classList.contains('solved')).length,1);
  assert.equal(a.app.state.phase,'eclair_active');await advance(6000,a,b);
  assert.equal(a.app.state.scores[0],round*2);assert.equal(a.app.state.scores[1],round*2);
  assert.equal(a.element('Sentence').textContent,'Il parle.');assert.equal(a.element('Variant').hidden,true);
  if(round<20){await a.app.mutate('next');await settle(a,b);assert.equal(a.app.state.phase,'eclair_wait_guest');assert.equal(b.element('Confirm').hidden,false);await b.app.mutate('confirm');await waitPhase('eclair_prepare',a,b);}
 }
 assert.equal(a.app.state.phase,'finished');assert.match(a.element('Final').textContent,/Remíza/);
 assert.equal(a.players[0].starts.filter(x=>x.includes('/eclair-media/')).length,20);
 await a.app.mutate('rematch');await settle(a,b);await b.app.mutate('confirm');await settle(a,b);
 assert.equal(a.app.state.roundIndex,1);assert.deepEqual(a.app.state.scores,[0,0]);assert.equal(a.app.state.room,b.app.state.room);
});

test('wrong column locks for1s, other column remains live, full deadline stays authoritative',{skip:!origin},async t=>{
 const [a,b]=await pair(t);await start(a,b);await advance(2000,a,b);
 click(a,'pronoun','je');await settle(a,b);assert.equal(a.element('Pronouns').children.every(n=>n.disabled),true);
 assert.equal(a.element('Verbs').children.some(n=>!n.disabled),true);assert.match(a.element('PronounNotice').textContent,/✕/);
 click(a,'verb','parle');await settle(a,b);await advance(1000,a,b);click(a,'pronoun','il');await settle(a,b);
 assert.equal(a.app.state.phase,'eclair_active');await advance(5000,a,b);assert.deepEqual(a.app.state.scores,[2,0]);
});

test('lost answer response recovers same access without replaying the answer',{skip:!origin},async t=>{
 let lose=false,offline=false;
 const [a,b]=await pair(t,{fetcher:async(url,options,run)=>{if(offline)throw Error('offline');const response=await run();if(lose&&String(url).endsWith('/answer')){lose=false;offline=true;throw Error('lost response');}return response;}});
 await start(a,b);await advance(2000,a,b);lose=true;click(a,'verb','parle');await flush();await flush();
 await new Promise(r=>setTimeout(r,50));offline=false;a.advance(1000);await flush();await new Promise(r=>setTimeout(r,50));await settle(a,b);
 assert.equal(a.app.state.ownColumns.verb.solved,true);assert.equal(a.requests.filter(r=>r.url.endsWith('/answer')).length,1);
 await advance(6000,a,b);assert.deepEqual(a.app.state.scores,[1,0]);
});

test('result audio plays once across polls and reload, manual replay and playback failure remain usable',{skip:!origin},async t=>{
 const [a,b]=await pair(t);await start(a,b);await advance(8000,a,b);await settle(a,b);
 const count=()=>a.players[0].starts.filter(x=>x.includes('/eclair-media/')).length;
 assert.equal(count(),1);await settle(a,b);assert.equal(count(),1);
 const saved=a.session,url=a.win.location.href;a.close();await flush();
 const restored=await browser(origin,{url,session:saved});t.after(()=>restored.close());await restored.app.resume();await settle(restored,b);
 assert.equal(restored.players[0].starts.filter(x=>x.includes('/eclair-media/')).length,0);
 restored.players[0].reject=true;restored.element('Repeat').click();await flush();await flush();
 assert.match(restored.element('AudioNotice').textContent,/nepodařilo/);assert.equal(restored.element('Next').disabled,false);
});

test('reconnect backs off1/2/4/8s, returns to the same room, and permanent access errors stop retries',{skip:!origin},async t=>{
 let offline=false,denied=false;
 const [a,b]=await pair(t,{fetcher:async(url,options,run)=>{if(offline)throw Error('offline');if(denied&&String(url).endsWith('/sync'))return {ok:false,status:403,json:async()=>({error:'Přístup odmítnut.'})};return run();}});
 const room=a.app.state.room;offline=true;await a.app.poll();
 for(const delay of [1000,2000,4000,8000]){const before=a.requests.filter(r=>r.url.endsWith('/ready')).length;a.advance(delay-1);await flush();assert.equal(a.requests.filter(r=>r.url.endsWith('/ready')).length,before);a.advance(1);await flush();await flush();assert.equal(a.requests.filter(r=>r.url.endsWith('/ready')).length,before+1);}
 offline=false;a.event('online');for(let n=0;n<80&&a.element('Resume').hidden===false;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(a,b);assert.equal(a.app.state.room,room);assert.equal(a.element('Resume').hidden,true);
 denied=true;await a.app.poll();const before=a.requests.length;a.advance(32000);await flush();assert.equal(a.requests.length,before);assert.match(a.element('Status').textContent,/odmítnut/);
});

test('preload barrier tolerates missing pictures and blocked session storage without blocking gameplay',{skip:!origin},async t=>{
 const [a,b]=await pair(t,{blockedStorage:true,guest:{imageHold:true}});assert.match(a.element('Storage').textContent,/nepovolil/);
 await start(a,b,false);assert.equal(a.app.state.phase,'eclair_loading');await advance(1000,a,b);assert.equal(a.app.state.phase,'eclair_loading');
 b.advance(6000);await waitPhase('eclair_prepare',a,b);assert.equal(a.app.state.phase,'eclair_prepare');await advance(2000,a,b);assert.equal(a.app.state.phase,'eclair_active');
});

test('host changes shared time during play, preserving this round and next handshake',{skip:!origin},async t=>{
 const [a,b]=await pair(t);await start(a,b);await advance(2000,a,b);
 const before=a.app.state,invite=a.app.session.inviteUrl;
 assert.equal(a.element('Timing').hidden,false);assert.equal(a.element('NextSeconds').disabled,false);
 assert.equal(b.element('TimeLabel').hidden,true);assert.equal(b.element('NextSeconds').disabled,true);
 a.element('NextSeconds').value='15';a.element('NextSeconds').emit('change');
 for(let n=0;n<80&&a.app.state.settings.seconds!==15;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(a,b);
 for(const view of [a,b]){
  assert.equal(view.app.state.settings.seconds,15);assert.equal(view.app.state.deadlineAt,before.deadlineAt);
  assert.equal(view.app.state.roundSeconds,6);assert.deepEqual(view.app.state.verbCards,before.verbCards);
  assert.match(view.element('Progress').textContent,/6 s na odpověď/);assert.match(view.element('TimeNotice').textContent,/Od dalšího kola: 15 s/);
  assert.match(view.element('TimeNotice').textContent,/Toto kolo zůstává 6 s/);
 }
 await advance(6000,a,b);assert.equal(a.element('Next').disabled,false);
 await a.app.mutate('next');await settle(a,b);assert.equal(a.app.state.phase,'eclair_wait_guest');
 await b.app.mutate('confirm');await waitPhase('eclair_prepare',a,b);
 assert.equal(a.app.state.deadlineAt-a.app.state.startAt,15);assert.equal(a.app.session.inviteUrl,invite);
 assert.equal(a.app.state.room,before.room);assert.equal(a.app.state.roundIndex,2);assert.deepEqual(a.app.state.scores,[0,0]);
});

test('finishing image preload while timing is in flight still acknowledges preparation exactly once',{skip:!origin},async t=>{
 let release,held=false;const timingHeld=new Promise(resolve=>{release=resolve;});
 const [a,b]=await pair(t,{imageHold:true,fetcher:async(url,options,run)=>{
  if(String(url).endsWith('/timing')){held=true;await timingHeld;}return run();
 }});
 await start(a,b,false);assert.equal(a.app.state.phase,'eclair_loading');
 const changing=a.app.mutate('timing',{seconds:10});assert.equal(held,true);
 a.releaseImages();await flush();await settle(a,b);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/prepared')).length,0);
 release();await changing;await waitPhase('eclair_prepare',a,b);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/prepared')).length,1);
 assert.equal(a.app.state.roundSeconds,6);assert.equal(b.app.state.settings.seconds,10);
 assert.equal(a.app.state.deadlineAt-a.app.state.startAt,6);
});

test('lost timing response recovers the applied setting without replaying the mutation',{skip:!origin},async t=>{
 let lose=true;const [a,b]=await pair(t,{fetcher:async(url,options,run)=>{
  const result=await run();if(String(url).endsWith('/timing')&&lose){lose=false;throw Error('lost timing reply');}return result;
 }});
 await start(a,b);await a.app.mutate('timing',{seconds:8});assert.equal(a.element('NextSeconds').disabled,true);
 a.event('online');for(let n=0;n<80&&!a.element('Resume').hidden;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(a,b);assert.equal(a.app.state.settings.seconds,8);assert.equal(b.app.state.settings.seconds,8);
 assert.equal(a.app.state.roundSeconds,6);assert.equal(a.requests.filter(r=>r.url.endsWith('/timing')).length,1);
 assert.equal(a.element('NextSeconds').disabled,false);
});

test('new controls stay unavailable against a service without timing support',{skip:!origin},async t=>{
 const [a,b]=await pair(t,{fetcher:async(url,options,run)=>{
  const response=await run(),value=await response.json();delete value.timingControls;delete value.roundSeconds;
  return {ok:response.ok,status:response.status,json:async()=>value};
 }});
 await start(a,b);assert.equal(a.element('TimeLabel').hidden,true);assert.equal(a.element('NextSeconds').disabled,true);
 assert.match(a.element('TimeNotice').textContent,/aktualizaci herní služby/);
 assert.match(a.element('Progress').textContent,/6 s na odpověď/);
 await advance(2000,a,b);await advance(6000,a,b);assert.equal(a.element('Next').disabled,false);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/timing')).length,0);
});

test('uncertain creation keeps one request identity and leaving cancels late callbacks',{skip:!origin},async t=>{
 let lose=true;const fetcher=async(url,options,run)=>{const r=await run();if(String(url)==='/api/vocabulary-fr/rooms'&&lose){lose=false;throw Error('lost create response');}return r;};
 const view=await browser(origin,{fetcher});t.after(()=>view.close());view.element('Rounds').value='30';view.element('Seconds').value='10';
 await view.app.enter();assert.equal(view.app.state,null);view.close();
 const restored=await browser(origin,{fetcher,session:view.session});t.after(()=>restored.close());
 assert.match(restored.element('Enter').textContent,/Ověřit původní/);assert.equal(restored.element('Rounds').value,'30');assert.equal(restored.element('Seconds').value,'10');assert.equal(restored.element('Name').disabled,true);
 await restored.app.enter();assert.ok(restored.app.state,restored.element('Status').textContent);
 const creates=[...view.requests,...restored.requests].filter(r=>r.url==='/api/vocabulary-fr/rooms');assert.equal(creates.length,2);assert.equal(creates[0].payload.requestId,creates[1].payload.requestId);assert.equal(restored.app.state.settings.rounds,30);
 const before=restored.requests.length;restored.close();restored.advance(30000);await flush();assert.equal(restored.requests.length,before+1);
});

test('czech solo reads every prompt before preparation and answer time across a complete game',{skip:!origin},async t=>{
 const a=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1',audioHold:true});t.after(()=>a.close());
 a.element('Rounds').value='10';await a.app.enter();await a.app.mutate('start');await waitPhase('eclair_listen',a);
 for(let round=1;round<=10;round++){
  assert.equal(a.element('PromptAudio').hidden,false);assert.match(a.element('Prompt').textContent,/mluví/);
  assert.equal(a.element('Pronouns').children.length,0);assert.equal(a.app.state.startAt,null);
  assert.equal(a.app.state.deadlineAt,null);assert.equal(a.app.state.roundIndex,round);
  a.players[0].end();await waitPhase('eclair_prepare',a);
  assert.equal(a.app.state.deadlineAt-a.app.state.startAt,6);await advance(2000,a);
  click(a,'pronoun','elle');click(a,'verb','parle');
  for(let n=0;n<80&&!(a.app.state.ownColumns.pronoun.solved&&a.app.state.ownColumns.verb.solved);n++){await settle(a);await new Promise(r=>setTimeout(r,2));}
  a.players[0].hold=false;await advance(6000,a);assert.deepEqual(a.app.state.scores,[2*round]);
  assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,2*round);
  a.players[0].hold=true;
  if(round<10){await a.app.mutate('next');await waitPhase('eclair_listen',a);}
 }
 assert.equal(a.app.state.phase,'finished');assert.match(a.element('Final').textContent,/100 %/);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,10);
});

test('czech duo waits for the slower listener without consuming any answer time',{skip:!origin},async t=>{
 const [a,b]=await pair(t,{audioHold:true,guest:{audioHold:true}});await start(a,b,false);await waitPhase('eclair_listen',a,b);
 a.players[0].end();await settle(a,b);assert.equal(a.app.state.promptHeard,true);
 assert.match(a.element('PromptNotice').textContent,/Čekáme na spoluhráče/);
 await advance(10000,a,b);assert.equal(a.app.state.phase,'eclair_listen');assert.equal(b.app.state.deadlineAt,null);
 b.players[0].end();await waitPhase('eclair_prepare',a,b);
 assert.equal(a.app.state.startAt,a.app.state.serverTime+2);assert.equal(a.app.state.deadlineAt-a.app.state.startAt,6);
 await advance(2000,a,b);assert.equal(a.element('Pronouns').children.length,6);
 for(const v of [a,b]){click(v,'pronoun','elle');click(v,'verb','parle');}
 for(let n=0;n<80&&![a,b].every(v=>v.app.state.ownColumns.pronoun.solved&&v.app.state.ownColumns.verb.solved);n++){await settle(a,b);await new Promise(r=>setTimeout(r,2));}
 await advance(6000,a,b);assert.deepEqual(a.app.state.scores,[2,2]);
});

test('czech completion queues behind timing in flight and sends one completion after it',{skip:!origin},async t=>{
 let release;const held=new Promise(resolve=>{release=resolve;});
 const [a,b]=await pair(t,{audioHold:true,fetcher:async(url,options,run)=>{if(String(url).endsWith('/timing'))await held;return run();}});
 await start(a,b,false);await waitPhase('eclair_listen',a,b);
 const changing=a.app.mutate('timing',{seconds:10});a.players[0].end();await settle(a,b);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,0);
 release();await changing;await waitPhase('eclair_prepare',a,b);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,1);
 assert.equal(a.app.state.roundSeconds,6);assert.equal(a.app.state.settings.seconds,10);
});

test('czech playback errors allow retry or explicit skip and never silently start the timer',{skip:!origin},async t=>{
 const [a,b]=await pair(t,{audioHold:true,guest:{audioHold:true}});await start(a,b,false);await waitPhase('eclair_listen',a,b);
 a.players[0].handlers.error();await flush();await settle(a,b);
 assert.equal(a.element('PromptRetry').hidden,false);assert.equal(a.element('PromptSkip').hidden,false);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,0);assert.equal(a.app.state.deadlineAt,null);
 a.players[0].hold=false;a.element('PromptRetry').click();await settle(a,b);assert.equal(a.app.state.promptHeard,true);
 b.advance(20000);await flush();await settle(a,b);
 assert.equal(b.element('PromptSkip').hidden,false);assert.equal(b.app.state.phase,'eclair_listen');assert.equal(b.app.state.deadlineAt,null);
 b.element('PromptSkip').click();await waitPhase('eclair_prepare',a,b);
 assert.equal(b.requests.find(r=>r.url.endsWith('/heard')).payload.skip,true);
 assert.equal(a.app.state.deadlineAt-a.app.state.startAt,6);
});

test('czech lost completion response and reload do not repeat an already heard prompt',{skip:!origin},async t=>{
 let lose=true;const [a,b]=await pair(t,{guest:{audioHold:true},fetcher:async(url,options,run)=>{
  const result=await run();if(String(url).endsWith('/heard')&&lose){lose=false;throw Error('lost Czech completion');}return result;
 }});
 await start(a,b,false);await waitPhase('eclair_listen',a,b);assert.equal(a.element('Resume').hidden,false);
 a.event('online');for(let n=0;n<80&&!a.element('Resume').hidden;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(a,b);assert.equal(a.app.state.promptHeard,true);
 assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,1);
 assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,1);
 a.close();const restored=await browser(origin,{session:a.session});t.after(()=>restored.close());await restored.app.resume();
 assert.equal(restored.app.state.promptHeard,true);assert.equal(restored.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,0);
 b.players[0].end();await waitPhase('eclair_prepare',restored,b);
});

test('czech mixed old and updated clients keep playing and explain how to enable narration',{skip:!origin},async t=>{
 const [a,b]=await pair(t,{guest:{fetcher:async(url,options,run)=>{
  const response=await run(),value=await response.json();if(value.eclair)delete value.eclair.promptAudio;
  return {ok:response.ok,status:response.status,json:async()=>value};
 }}});
 await start(a,b);assert.equal(a.app.state.promptAudioEnabled,false);
 assert.equal(a.element('PromptAudio').hidden,false);assert.match(a.element('PromptNotice').textContent,/obnovte stránku/);
 assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,0);
 await advance(2000,a,b);assert.equal(a.element('Pronouns').children.length,6);
});

test('czech interrupted audio resumes after visibility and connection return without a premature completion',{skip:!origin},async t=>{
 let offline=false;const a=await browser(origin,{url:origin+'/vocabulary-fr/eclair.html?solo=1',audioHold:true,
  fetcher:async(url,options,run)=>{if(offline)throw Error('offline');return run();}});t.after(()=>a.close());
 await a.app.enter();await a.app.mutate('start');await waitPhase('eclair_listen',a);
 a.doc.hidden=true;a.doc.emit('visibilitychange');await flush();
 a.doc.hidden=false;a.doc.emit('visibilitychange');await settle(a);
 assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,2);
 offline=true;await a.app.poll();offline=false;a.event('online');
 for(let n=0;n<80&&!a.element('Resume').hidden;n++){await flush();await new Promise(r=>setTimeout(r,2));}
 await settle(a);assert.equal(a.app.state.phase,'eclair_listen');assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,0);
 assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,3);
 a.players[0].end();await waitPhase('eclair_prepare',a);assert.equal(a.requests.filter(r=>r.url.endsWith('/heard')).length,1);
});

test('malformed invite and unavailable service cannot silently create a different game',async t=>{
 const invalid=await browser(origin||'http://localhost',{url:(origin||'http://localhost')+'/vocabulary-fr/eclair.html#room=bad&invite=bad'});t.after(()=>invalid.close());
 assert.equal(invalid.element('Enter').disabled,true);assert.match(invalid.element('Status').textContent,/Pozvánka/);assert.equal(invalid.requests.length,0);
 const unavailable=await browser('http://localhost',{fetcher:async()=>({ok:true,json:async()=>({protocol:1,games:['pairs','duel']})})});t.after(()=>unavailable.close());assert.equal(unavailable.element('Enter').disabled,true);assert.match(unavailable.element('Status').textContent,/zatím/);
});


test('three to five picture cards fit the available row while two keep their original size',()=>{
 const {fittedPictureSize}=require('../../docs/vocabulary-fr/eclair.js');
 for(const count of [0,1,2])assert.equal(fittedPictureSize(count,1000,100,20),null);
 assert.equal(fittedPictureSize(3,0),null);
 for(const width of [650,900,1200]){
  let previous=Infinity;
  for(const count of [3,4,5]){
   const size=fittedPictureSize(count,width,100,20);
   assert.ok(size>=96&&size<=288);assert.ok(size<=previous);previous=size;
   if(size>96)assert.ok(count*(size+20)+100<=width);
  }
 }
 assert.equal(fittedPictureSize(5,300,100,20),96);
});

test('picture layout responds to row resizing and restores the large two-picture layout',()=>{
 const {layoutPictures}=require('../../docs/vocabulary-fr/eclair.js');
 const {Element}=require('./fixtures/vocabulary_fr_dom.js');
 const hints=new Element('section'),hint=new Element('div'),segments=new Element('div');
 const properties={};hints.style={setProperty:(k,v)=>{properties[k]=v;},getPropertyValue:k=>properties[k]||'',removeProperty:k=>{delete properties[k];}};
 hints.clientWidth=1200;
 const figure=()=>{const n=new Element('figure');n.className='eclair-picture';return n;};
 hint.append(figure());segments.append(figure(),figure(),figure(),figure());
 const text=new Element('span');text.className='eclair-segment';text.getBoundingClientRect=()=>({width:100});segments.append(text);
 const win={getComputedStyle:n=>n.classList.contains('eclair-picture')?{paddingLeft:'8px',paddingRight:'8px',borderLeftWidth:'2px',borderRightWidth:'2px'}:{columnGap:n===hints?'12px':'2.4px'}};
 const large=layoutPictures(hints,hint,segments,win);assert.equal(hints.dataset.pictureCount,'5');assert.ok(hints.classList.contains('eclair-many-pictures'));assert.equal(properties['--eclair-fit-picture'],large+'px');
 hints.clientWidth=900;const small=layoutPictures(hints,hint,segments,win);assert.ok(small<large);
 segments.replaceChildren(figure());assert.equal(layoutPictures(hints,hint,segments,win),null);assert.equal(hints.dataset.pictureCount,'2');assert.equal(hints.classList.contains('eclair-many-pictures'),false);assert.equal(properties['--eclair-fit-picture'],undefined);
});
