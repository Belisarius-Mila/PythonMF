/* Real Italian client and HTTP engine; only DOM, clock and audio are synthetic. */
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const {browser:base,flush}=require('./fixtures/vocabulary_fr_eclair_browser.js');
const {finalText}=require('../../docs/vocabulary-it/eclair.js');
const {activate,privateOrigin}=require('../../docs/vocabulary-it/eclair-entry.js');
const origin=process.env.ECLAIR_IT_ORIGIN;
const source=JSON.parse(fs.readFileSync('../VocabularyIT/vocabulary_it_eclair.json','utf8'));
const groups=['io','tu','lui / lei','noi','voi','loro'];
const browser=options=>base(origin,{game:'it',name:'Míla',...options});
async function settle(...views){for(let i=0;i<4;i++){await Promise.all(views.map(v=>v.app.poll()));await flush();}}
async function phase(value,...views){for(let i=0;i<150;i++){await settle(...views);if(views.every(v=>v.app.state.phase===value))return;await new Promise(r=>setTimeout(r,3));}assert.deepEqual(views.map(v=>v.app.state.phase),views.map(()=>value));}
async function advance(ms,...views){const r=await fetch(origin+'/test/advance',{method:'POST',body:JSON.stringify({seconds:ms/1000})});assert.equal(r.status,200);views.forEach(v=>v.advance(ms));await settle(...views);}
async function solo(t,options={}){const a=await browser({url:origin+'/vocabulary-it/eclair.html?solo=1',...options});t.after(()=>a.close());a.element('Rounds').value='10';a.element('Seconds').value='4';await a.app.enter();assert.ok(a.app.state,a.element('Status').textContent);return a;}
async function duo(t,options={}){const a=await browser(options);t.after(()=>a.close());a.element('Rounds').value='10';a.element('Seconds').value='4';await a.app.enter();const b=await browser({url:a.element('Invite').value,name:'Jana',...options});t.after(()=>b.close());await b.app.enter();await settle(a,b);return [a,b];}
async function answer(view){const s=view.app.state,row=source.rounds.find(r=>r.promptCs===s.promptCs);assert.ok(row,s.promptCs);for(const [column,text] of [['pronoun',groups[row.person]],['verb',source.verbs[row.infinitive][row.person]]]){const card=s[column==='pronoun'?'pronounCards':'verbCards'].find(c=>c.text===text);assert.ok(card,text);await view.app.mutate('answer',{column,cardId:card.id},column);}}

test('Italian entry, result fields and session keys stay separate from French',()=>{
 const html=fs.readFileSync('../docs/vocabulary-it/eclair.html','utf8'),js=fs.readFileSync('../docs/vocabulary-it/eclair.js','utf8');
 assert.match(html,/La Frase éclair/);assert.match(html,/lang="it"/);assert.match(html,/Pro jednoho/);assert.match(html,/Pro dva na dálku/);
 assert.doesNotMatch(js,/vocabulary-fr|sentenceFr|variantFr|Francouz/);
 assert.match(js,/vocabulary-it\.eclair\.session\.v1/);
 assert.match(fs.readFileSync('../docs/vocabulary-it/index.html','utf8'),/href="eclair.html\?solo=1"/);
 assert.match(finalText({solo:true,players:[{name:'Míla'}],scores:[20],maxScore:20}),/100 %/);
});

test('gallery exposes the entry only where the matching Italian game API is available',async()=>{
 const entry={hidden:true},doc={getElementById:()=>entry};
 assert.equal(await activate(doc,async()=>({ok:false})),false);assert.equal(entry.hidden,true);
 assert.equal(await activate(doc,async()=>{throw Error('offline');}),false);assert.equal(entry.hidden,true);
 assert.equal(await activate(doc,async()=>({ok:true,json:async()=>({protocol:1,available:true,games:['pairs']})})),false);
 assert.equal(await activate(doc,async()=>({ok:true,json:async()=>({protocol:1,available:true,games:['eclair'],eclair:{solo:true}})})),true);assert.equal(entry.hidden,false);
});

test('Cockpit supplies only a private Italian origin, preserving public vocabulary storage',async()=>{
 const good='https://fixture.fixture-tail.ts.net:8444',entry={hidden:true},data=new Map([['vocabulary-it.learners.v1','untouched']]);
 const win={location:{href:'https://example.test/vocabulary-it/#onlineOrigin='+encodeURIComponent(good)},sessionStorage:{getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v),removeItem:k=>data.delete(k)}};
 assert.equal(privateOrigin(good),good);
 for(const bad of ['https://example.test:8444','https://fixture.fixture-tail.ts.net:8443',good+'/private',good+'?token=x','http://fixture.fixture-tail.ts.net:8444'])assert.equal(privateOrigin(bad),null);
 assert.equal(await activate({getElementById:()=>entry},()=>{throw Error('No cross-origin fetch');},win),true);
 assert.equal(entry.href,good+'/vocabulary-it/eclair.html?solo=1');assert.equal(data.get('vocabulary-it.learners.v1'),'untouched');
});

test('Italian solo completes ten real rounds with two points, Czech and Italian playback and rematch',{skip:!origin},async t=>{
 const a=await solo(t);await a.app.mutate('start');
 for(let i=0;i<10;i++){
  await phase('eclair_prepare',a);assert.match(a.element('HeaderMode').textContent,/Vocabulary IT/);assert.equal(a.app.state.roundIndex,i+1);
  await advance(2000,a);assert.deepEqual(a.app.state.pronounCards.map(c=>c.text),groups);assert.equal(a.element('Pronouns').children.length,6);
  assert.ok(a.app.state.segments.some(s=>s.image));assert.equal(a.app.state.verbCards.length,6);await answer(a);await advance(4000,a);
  await phase(i===9?'finished':'eclair_result',a);assert.equal(a.app.state.scores[0],(i+1)*2);
  assert.ok(a.element('Sentence').textContent);assert.equal(a.element('Variant').hidden,true);
  if(i<9)await a.app.mutate('next');
 }
 assert.match(a.element('Final').textContent,/100 %/);assert.equal(a.players[0].starts.filter(p=>new URL(p).pathname.startsWith('/eclair-media/')).length,20);
 const room=a.app.state.room;await a.app.mutate('rematch');await phase('eclair_prepare',a);assert.equal(a.app.state.room,room);assert.deepEqual(a.app.state.scores,[0]);
});

test('Italian duo uses one invitation, hidden opponent answers and shared timing from next round',{skip:!origin},async t=>{
 const [a,b]=await duo(t);const invite=a.element('Invite').value;assert.match(invite,/vocabulary-it\/eclair.html/);
 await b.app.mutate('confirm');await a.app.mutate('start');await phase('eclair_prepare',a,b);await advance(2000,a,b);
 await answer(a);await settle(b);assert.equal(b.app.state.ownColumns.pronoun.solved,false);assert.deepEqual(b.app.state.scores,[0,0]);await answer(b);
 await a.app.mutate('timing',{seconds:10});assert.equal(a.app.state.roundSeconds,4);await advance(4000,a,b);await phase('eclair_result',a,b);
 assert.deepEqual(a.app.state.scores,[2,2]);assert.equal(a.app.state.result.sentenceIt,b.app.state.result.sentenceIt);
 await a.app.mutate('next');assert.equal(a.app.state.phase,'eclair_wait_guest');await b.app.poll();await b.app.mutate('confirm');await phase('eclair_prepare',a,b);
 assert.equal(a.app.state.deadlineAt-a.app.state.startAt,10);assert.equal(a.app.session.inviteUrl,invite);assert.equal(a.app.state.room,b.app.state.room);
});

test('Czech audio waits for both ended events before full two-second preparation',{skip:!origin},async t=>{
 const [a,b]=await duo(t,{audioHold:true});await b.app.mutate('confirm');await a.app.mutate('start');await phase('eclair_listen',a,b);
 assert.equal(a.app.state.startAt,null);a.players[0].end();await settle(a,b);assert.equal(a.app.state.phase,'eclair_listen');assert.equal(a.app.state.promptHeard,true);
 b.players[0].end();await phase('eclair_prepare',a,b);assert.equal(a.app.state.deadlineAt-a.app.state.startAt,4);await advance(1999,a,b);assert.equal(a.app.state.phase,'eclair_prepare');await advance(1,a,b);assert.equal(a.app.state.phase,'eclair_active');
});

test('uncertain Italian answer recovers same room without sending the answer twice',{skip:!origin},async t=>{
 let lose=true;const a=await solo(t,{fetcher:async(url,request,run)=>{const response=await run();if(String(url).endsWith('/answer')&&lose){lose=false;throw Error('lost response');}return response;}});
 await a.app.mutate('start');await phase('eclair_prepare',a);await advance(2000,a);
 const row=source.rounds.find(r=>r.promptCs===a.app.state.promptCs),card=a.app.state.pronounCards.find(c=>c.text===groups[row.person]);
 await a.app.mutate('answer',{column:'pronoun',cardId:card.id},'pronoun');const room=a.app.state.room;a.event('online');
 for(let i=0;i<100&&!a.app.state.ownColumns.pronoun.solved;i++){await flush();await new Promise(r=>setTimeout(r,3));}
 await settle(a);assert.equal(a.app.state.room,room);assert.equal(a.app.state.ownColumns.pronoun.solved,true);assert.equal(a.requests.filter(r=>r.url.endsWith('/answer')).length,1);await advance(4000,a);assert.deepEqual(a.app.state.scores,[1]);
});

test('solo and duo sessions survive reload separately and never touch learner selections',{skip:!origin},async t=>{
 const a=await solo(t),room=a.app.state.room;a.session.setItem('vocabulary-it.learners.v1','keep-private-selection');a.close();
 const resumed=await browser({url:origin+'/vocabulary-it/eclair.html?solo=1',session:a.session});t.after(()=>resumed.close());await resumed.app.resume();assert.equal(resumed.app.state.room,room);
 const duoView=await browser({session:a.session});t.after(()=>duoView.close());assert.equal(duoView.app.state,null);assert.equal(a.session.getItem('vocabulary-it.learners.v1'),'keep-private-selection');
 assert.equal(duoView.requests.filter(r=>r.payload).length,0);
});


test('three to five picture cards fit the available row while two keep their original size',()=>{
 const {fittedPictureSize}=require('../../docs/vocabulary-it/eclair.js');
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
 const {layoutPictures}=require('../../docs/vocabulary-it/eclair.js');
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
