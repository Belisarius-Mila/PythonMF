'use strict';
const assert = require('node:assert/strict');
const {test} = require('node:test');
const {createTutorController} = require('../app/frontend/french_tutor/app.js');
function fixture() {
  const values = new Map(), calls = [], notices = [];
  const storage = {getItem: k => values.get(k) || null, setItem: (k,v) => values.set(k,v), removeItem: k => values.delete(k)};
  let state = {phase:'foundation', topics:[], lesson:{id:'lesson1',position:0,revision:0}}, failure = null, recorded = true;
  const controller = createTutorController({storage, uuid:() => 'immutable-request-id', notify:m => notices.push(m), render:() => {},
    request:async (url,data) => { calls.push({url,data}); if (data && failure) throw failure; if (url.includes('/operations/')) return {recorded,state}; return state; }});
  return {controller, calls, notices, storage, values, setFailure:e => {failure=e;}, setState:s => {state=s;}, unrecorded:() => {recorded=false;}};
}
test('lost response blocks another POST and reload only reads the original receipt', async () => {
  const f=fixture(); await f.controller.load(); f.controller.draft('answer','je parle');
  f.setFailure(new Error('network lost')); await f.controller.act('answer',{answer:'je parle'});
  await f.controller.act('answer',{answer:'je parle'});
  assert.equal(f.calls.filter(c=>c.data).length,1); assert.equal(f.controller.draft('answer'),'je parle');
  await f.controller.load(); assert.equal(f.calls.filter(c=>c.data).length,1);
  assert.ok(f.calls.some(c=>c.url.endsWith('/operations/immutable-request-id')));
  assert.ok(![...f.values.keys()].some(k=>k.endsWith('.pending')));
});
test('unknown receipt remains blocked without any automatic resend', async () => {
  const f=fixture(); await f.controller.load(); f.setFailure(new Error('timeout')); f.unrecorded();
  await f.controller.act('hint'); await f.controller.load(); await f.controller.act('next');
  assert.equal(f.calls.filter(c=>c.data).length,1); assert.ok(f.notices.some(n=>n.includes('není potvrzená')));
});
test('definite rejection preserves draft and obtains authoritative revision', async () => {
  const f=fixture(); await f.controller.load(); f.controller.draft('answer','parle');
  const error=new Error('changed revision'); error.status=409; f.setFailure(error);
  await f.controller.act('answer',{answer:'parle'});
  assert.equal(f.controller.draft('answer'),'parle'); assert.equal(f.calls.at(-1).url,'/api/french-tutor/state');
  assert.ok(![...f.values.keys()].some(k=>k.endsWith('.pending')));
});
test('answer and chat drafts are separate and hints retain both', async () => {
  const f=fixture(); await f.controller.load(); f.controller.draft('answer','parle'); f.controller.draft('chat','proč?');
  await f.controller.act('hint'); assert.equal(f.controller.draft('answer'),'parle'); assert.equal(f.controller.draft('chat'),'proč?');
  f.setState({phase:'foundation',topics:[],lesson:{id:'lesson1',position:1,revision:3}}); await f.controller.load();
  assert.equal(f.controller.draft('answer'),''); assert.equal(f.controller.draft('chat'),'proč?');
});
test('storage failure prevents sending an untraceable mutation', async () => {
  const f=fixture(); await f.controller.load(); f.storage.setItem=()=>{throw new Error('storage disabled');};
  await f.controller.act('hint'); assert.equal(f.calls.filter(c=>c.data).length,0);
});

// Run the actual page script and event wiring against a small DOM, without a
// browser host, network, microphone or real learner storage.
function classroom({storageDenied = false, stateOverride = {}, immediateChat = false} = {}) {
  const fs = require('node:fs'), vm = require('node:vm');
  class Element {
    constructor() { this.value=''; this.children=[]; this.handlers={}; this.classList={toggle:()=>true}; this.style={setProperty:()=>{}}; }
    append(el) { this.children.push(el); }
    replaceChildren() { this.children=[]; }
    setAttribute(k,v) { this[k]=v; }
    addEventListener(name,fn) { this.handlers[name]=fn; }
    focus(options) { this.focusOptions=options; }
  }
  const html=fs.readFileSync('app/frontend/french_tutor/page.html','utf8');
  const elements=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],new Element()]));
  const values=new Map(), posts=[], played=[];
  const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
  let lesson={id:'lesson1',topic:'vocabulary',revision:0,position:0,total:10,complete:false,hinted:false,evaluation:null,messages:[],grammar:{title:'Slovíčka',hidden:true},exercise:{key:'word:vfr-0001',uid:'vfr-0001',topic:'vocabulary',prompt:'okno',instruction:'Přelož',audio_url:'/api/french-tutor/audio/vfr-0001'}};
  let state={phase:'foundation',notice:'První fáze',topics:[{id:'vocabulary',title:'Slovíčka'}],vocabulary_count:523,progress:[],history:[],lesson};
  state={...state,...stateOverride}; lesson=state.lesson;
  let releaseChat=null;
  const win={addEventListener:()=>{},confirm:()=>true};
  Object.defineProperty(win,'localStorage',{get:()=>{if(storageDenied)throw new Error('denied');return storage;}});
  const context={window:win,document:{getElementById:id=>elements[id],createElement:()=>new Element(),documentElement:new Element()},crypto:{randomUUID:()=>require('node:crypto').randomUUID()},
    Audio:class {constructor(url){this.url=url;}pause(){} play(){played.push({url:this.url,hinted:lesson.hinted});return Promise.resolve();}},
    fetch:async (url,options)=>{
      if(options.body){const body=JSON.parse(options.body);posts.push({url,body});
        if(url.endsWith('/hint')){lesson={...lesson,hinted:true,revision:lesson.revision+1,grammar:{title:'Slovíčka',rule:'Pravidlo',example:'Příklad',forms:[]},exercise:{...lesson.exercise,hint:'fenêtre'}};state={...state,lesson};}
        if(url.endsWith('/chat')) { if (!immediateChat) await new Promise(resolve=>{releaseChat=resolve;}); else state={...state,proposal:{id:'proposal1',title:'Domluvené téma',exercise_count:3},chat:[...(state.chat||lesson?.messages||[]),{role:'user',text:body.text},{role:'teacher',text:'Nová odpověď Terry'}]}; }
        if(url.endsWith('/abandon')) { lesson={...lesson,complete:true,closed:true,revision:lesson.revision+1,exercise:null}; state={...state,lesson}; }
        if(url.endsWith('/start')) { lesson={id:'new-lesson',topic:body.topic,title:body.verb||body.topic,revision:0,position:0,total:6,complete:false,grammar:{hidden:true},exercise:null,messages:[]};state={...state,lesson}; }
      }
      return {ok:true,status:200,json:async()=>state};
    }};
  context.setTimeout=setTimeout;context.clearTimeout=clearTimeout;
  vm.runInNewContext(fs.readFileSync('app/frontend/french_tutor/app.js','utf8'),context);
  return {elements,posts,played,release:()=>releaseChat(),settle:()=>new Promise(resolve=>setImmediate(resolve))};
}
test('actual audio control records help before revealing a word, repeated listening is read-only', async () => {
  const f=classroom();await f.settle();
  await f.elements.wordAudioBtn.handlers.click(); await f.elements.wordAudioBtn.handlers.click();
  assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/hint'));
  assert.equal(f.played.length,2);assert.ok(f.played.every(p=>p.hinted));
});
test('actual chat form preserves a newer draft typed while a previous note is being saved', async () => {
  const f=classroom();await f.settle();
  f.elements.chatInput.value='první dotaz';f.elements.chatInput.handlers.input();
  const sending=f.elements.chatForm.handlers.submit({preventDefault(){}});await f.settle();
  f.elements.chatInput.value='nový rozepsaný dotaz';f.elements.chatInput.handlers.input();
  f.release();await sending;
  assert.equal(f.elements.chatInput.value,'nový rozepsaný dotaz');assert.equal(f.posts[0].body.text,'první dotaz');
});
test('denied localStorage still renders the classroom and prevents an untraceable write', async () => {
  const f=classroom({storageDenied:true});await f.settle();
  assert.equal(f.elements.prompt.textContent,'okno');
  await f.elements.hintBtn.handlers.click();await f.settle();
  assert.equal(f.posts.length,0);assert.match(f.elements.status.textContent,/Nic se neodeslalo/);
});

test('abandon detaches an in-flight answer and a late response cannot overwrite the new topic', async () => {
  const values=new Map(),posts=[];let release;
  const old={phase:'teacher',topics:[],lesson:{id:'old',position:0,revision:0,complete:false}};
  const closed={...old,lesson:{...old.lesson,revision:1,complete:true,closed:true}};
  const fresh={...old,lesson:{id:'fresh',position:0,revision:0,complete:false}};
  let server=old;
  const controller=createTutorController({storage:{getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)},uuid:()=>require('node:crypto').randomUUID(),render:()=>{},notify:()=>{},request:async(url,data)=>{
    if (!data) return server;
    posts.push({url,data});
    if(url.endsWith('/answer')) return await new Promise(resolve=>{release=()=>resolve({...old,operation:{status:'stale'}});});
    if(url.endsWith('/abandon')) {server=closed;return closed;}
    server=fresh;return fresh;
  }});
  await controller.load();const answering=controller.act('answer',{answer:'je parle'});
  await controller.abandon();await controller.act('start',{topic:'aller'});
  release();assert.equal(await answering,false);assert.equal(controller.getState().lesson.id,'fresh');
  assert.equal(posts.length,3);assert.ok([...values.values()].some(v=>v.includes('old')&&v.includes('answer')));
});
test('microphone bytes are never stored in localStorage and recovered text is still editable before grading', async () => {
  const f=fixture();await f.controller.load();
  f.setFailure(new Error('timeout'));await f.controller.act('transcribe',{audio_base64:'PRIVATE-RECORDING',mime_type:'audio/webm'});
  assert.ok(![...f.values.values()].some(v=>v.includes('PRIVATE-RECORDING')));
  assert.equal(f.calls.filter(c=>c.data).length,1);assert.equal(f.controller.draft('answer'),'');
});
test('recorder cancels late permission, stops tracks and never starts a recording after leaving', async () => {
  const {createFrenchRecorder}=require('../app/frontend/french_tutor/recorder.js');
  let grant,stopped=0,starts=0;const states=[];
  const recorder=createFrenchRecorder({mediaDevices:{getUserMedia:()=>new Promise(resolve=>{grant=resolve;})},Recorder:class{constructor(){starts++;}},onState:s=>states.push(s.status)});
  const pending=recorder.start();recorder.cancel();grant({getTracks:()=>[{stop(){stopped++;}}]});await pending;
  assert.equal(stopped,1);assert.equal(starts,0);assert.equal(states.at(-1),'idle');
});
test('recorder enforces a minute and keeps audio local until explicit transcription', async () => {
  const {createFrenchRecorder}=require('../app/frontend/french_tutor/recorder.js');
  let instance,stops=0;const scheduled=[],states=[];
  class Recorder {
    static isTypeSupported(type){return type==='audio/mp4';}
    constructor(){instance=this;this.state='inactive';this.mimeType='audio/mp4';}
    start(){this.state='recording';}
    stop(){this.state='inactive';this.ondataavailable({data:new Blob(['audio'])});if(this.onstop)this.onstop();}
  }
  const r=createFrenchRecorder({mediaDevices:{getUserMedia:async()=>({getTracks:()=>[{stop(){stops++;}}]})},Recorder,onState:s=>states.push(s),timers:{setTimeout:(fn,ms)=>{scheduled.push({fn,ms});return scheduled.length;},clearTimeout:()=>{}}});
  await r.start();assert.equal(instance.state,'recording');assert.equal(scheduled.at(-1).ms,60000);
  scheduled.at(-1).fn();assert.equal(stops,1);assert.equal(states.at(-1).status,'ready');assert.equal(r.getBlob().size,5);
});
test('initial chat without any lesson can be detached into a new local topic', async () => {
  const values=new Map(),posts=[];let release;let server={phase:'teacher',topics:[],lesson:null};
  const c=createTutorController({storage:{getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)},uuid:()=>require('node:crypto').randomUUID(),render:()=>{},notify:()=>{},request:async(url,data)=>{
    if(!data)return server;posts.push({url,data});
    if(url.endsWith('/chat'))return new Promise(resolve=>{release=()=>resolve({phase:'teacher',topics:[],lesson:null});});
    server={phase:'teacher',topics:[],lesson:{id:'new',revision:0,position:0,complete:false}};return server;
  }});
  await c.load();const chat=c.act('chat',{text:'První téma'});await c.abandon('aller');release();await chat;
  assert.equal(posts[1].url,'/api/french-tutor/switch');assert.equal(posts[1].data.lesson_id,null);assert.equal(posts[1].data.topic,'aller');assert.equal(c.getState().lesson.id,'new');
});

const allChoices={phase:'teacher',live_teacher:true,lesson:null,
  topics:[{id:'verbs',title:'Slovesa'},{id:'prepositions',title:'Předložky'},{id:'conjunctions',title:'Spojky a souvětí'},{id:'numerals',title:'Číslovky'},{id:'custom',title:'Vlastní téma'}],
  verbs:[{id:'être',fr:'être',cz:'být',local_tenses:['present','future']},{id:'finir',fr:'finir',cz:'dokončit',local_tenses:['present']}],
  tenses:[{id:'present',title:'Přítomný čas · présent'},{id:'future',title:'Budoucí čas · futur simple'},{id:'passe_compose',title:'Minulý čas · passé composé'}]};
test('actual verb selectors send the chosen verb and tense only after explicit start', async()=>{
  const f=classroom({stateOverride:allChoices});await f.settle();
  assert.equal(f.elements.verb.children.length,2);
  f.elements.verb.value='être';f.elements.verb.handlers.change();
  f.elements.tense.value='future';f.elements.tense.handlers.change();
  assert.equal(f.posts.length,0);assert.equal(f.elements.startBtn.textContent,'Začít lekci');
  await f.elements.startForm.handlers.submit({preventDefault(){}});
  assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/start'));
  assert.equal(f.posts[0].body.verb,'être');assert.equal(f.posts[0].body.tense,'future');
});
test('missing tense is planned with Terra including the exact selection and practice preference',async()=>{
  const f=classroom({stateOverride:allChoices,immediateChat:true});await f.settle();
  f.elements.verb.value='finir';f.elements.verb.handlers.change();
  f.elements.tense.value='passe_compose';f.elements.tense.handlers.change();
  f.elements.topicNote.value='Doplňování vět o cestování';f.elements.topicNote.handlers.input();
  assert.equal(f.posts.length,0);assert.equal(f.elements.startBtn.textContent,'Připravit návrh s Terrou');
  await f.elements.startForm.handlers.submit({preventDefault(){}});
  assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/chat'));
  assert.match(f.posts[0].body.text,/finir/);assert.match(f.posts[0].body.text,/passé composé/);assert.match(f.posts[0].body.text,/cestování/);
  assert.equal(f.elements.proposal.hidden,false);assert.equal(f.elements.proposalBtn.disabled,false);
});
test('other subject choices and a custom request remain explicit chat plans',async()=>{
  for(const [topic,title] of [['prepositions','Předložky'],['conjunctions','Spojky a souvětí'],['numerals','Číslovky'],['custom','Vlastní téma']]){
    const f=classroom({stateOverride:allChoices,immediateChat:true});await f.settle();
    f.elements.topic.value=topic;f.elements.topic.handlers.change();
    f.elements.topicNote.value='Postupně otázkami v rozhovoru';f.elements.topicNote.handlers.input();
    assert.equal(f.elements.verbChoices.hidden,true);assert.equal(f.posts.length,0);
    await f.elements.startForm.handlers.submit({preventDefault(){}});
    assert.ok(f.posts[0].url.endsWith('/chat'));assert.ok(f.posts[0].body.text.includes(title));assert.match(f.posts[0].body.text,/otázkami/);
  }
});
test('single change-topic control archives active work and reveals selection without starting another lesson',async()=>{
  const f=classroom();await f.settle();
  assert.equal(f.elements.abandonBtn,undefined);assert.equal(f.elements.startForm.hidden,true);
  assert.equal(f.elements.changeTopicBtn.hidden,false);
  await f.elements.changeTopicBtn.handlers.click();
  assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/abandon'));
  assert.equal(f.elements.startForm.hidden,false);assert.equal(f.elements.changeTopicBtn.hidden,true);
  assert.match(f.elements.status.textContent,/výsledky jsou uložené/);
});

test('a hanging POST has a bounded wait, preserves its text and never resends',async()=>{
 const values=new Map(),posts=[],notices=[];
 const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 const state={phase:'teacher',topics:[],lesson:null};
 const controller=createTutorController({storage,uuid:()=> 'bounded-original',render:()=>{},notify:m=>notices.push(m),requestTimeoutMs:5,
  request:async(url,data)=>{if(data){posts.push(data);return new Promise(()=>{});}return url.includes('/operations/')?{recorded:false,unknown:true}:state;}});
 await controller.load();controller.draft('chat','Synthetic original text');
 assert.equal(await controller.act('chat',{text:'Synthetic original text'}),false);
 assert.equal(controller.draft('chat'),'Synthetic original text');
 await controller.load();await controller.act('chat',{text:'Must not resend'});
 assert.equal(posts.length,1);assert.ok([...values.values()].some(v=>v.includes('bounded-original')));
 assert.ok(notices.some(m=>m.includes('časový limit')));
});
test('refresh reads the exact receipt while its POST is still waiting and ignores a late response',async()=>{
 const values=new Map(),calls=[];let finish;
 const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 const original={phase:'teacher',topics:[],lesson:null};const recovered={...original,proposal:{id:'proposal',title:'Recovered'}};
 let current=original;
 const controller=createTutorController({storage,uuid:()=> 'waiting-original',render:()=>{},notify:()=>{},request:async(url,data)=>{
  calls.push({url,data});if(data)return new Promise(r=>{finish=r;});
  if(url.includes('/operations/')){current=recovered;return {recorded:true,state:recovered};}return current;
 }});
 await controller.load();const pending=controller.act('chat',{text:'Synthetic'});
 await controller.load();assert.equal(controller.getState().proposal.title,'Recovered');
 finish(original);assert.equal(await pending,false);assert.equal(controller.getState().proposal.title,'Recovered');
 assert.equal(calls.filter(x=>x.data).length,1);assert.ok(calls.some(x=>x.url.endsWith('/operations/waiting-original')));
});
test('a fresh browser sees the server pending text and cannot bypass its original request',async()=>{
 const values=new Map(),posts=[],renders=[];
 const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 let state={phase:'teacher',topics:[],lesson:{id:'closed',revision:1,complete:true},pending_operations:[{id:'server-original',kind:'chat',status:'unknown',lesson_id:'closed',revision:1,text:'Preserved server text'}]};
 const controller=createTutorController({storage,uuid:()=> 'explicit-topic-change',render:(s,f)=>renders.push(f),notify:()=>{},request:async(url,data)=>{
  if(data){posts.push({url,data});state={...state,pending_operations:[],lesson:{...state.lesson,revision:2}};}return state;
 }});
 await controller.load();assert.equal(renders.at(-1).recovery.data.text,'Preserved server text');
 await controller.act('chat',{text:'Must not bypass'});assert.equal(posts.length,0);
 await controller.abandon();assert.equal(posts.length,1);assert.ok(posts[0].url.endsWith('/abandon'));
 assert.ok([...values.values()].some(v=>v.includes('server-original')&&v.includes('Preserved server text')));
});

test('preparing is explicit while the original POST works and refresh does not detach its result',async()=>{
 const values=new Map(),posts=[],renders=[],notices=[];let finish;
 const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 const base={phase:'teacher',topics:[],lesson:null};
 const controller=createTutorController({storage,uuid:()=> 'long-original',render:(s,f)=>renders.push(f),notify:m=>notices.push(m),request:async(url,data)=>{
  if(data){posts.push(data);return new Promise(r=>{finish=r;});}
  if(url.includes('/operations/'))return {recorded:false,pending:true,operation:{status:'sending',message:'Příprava podkladů, čekejte...'}};
  return base;
 }});
 await controller.load();const working=controller.act('chat',{text:'Synthetic long lesson'});
 assert.equal(renders.at(-1).working,true);assert.equal(notices.at(-1),'Příprava podkladů, čekejte...');
 await controller.load();assert.equal(renders.at(-1).working,true);
 finish({...base,proposal:{id:'long-original',title:'Original finished'},operation:{status:'done'}});
 assert.equal(await working,true);assert.equal(controller.getState().proposal.title,'Original finished');
 assert.equal(renders.at(-1).working,false);assert.equal(posts.length,1);
});
test('the actual page shows the exact preparing notice during a deferred teacher call',async()=>{
 const f=classroom();await f.settle();
 f.elements.chatInput.value='Synthetic';const working=f.elements.chatForm.handlers.submit({preventDefault(){}});
 assert.equal(f.elements.recoveryTitle.textContent,'Příprava podkladů, čekejte...');
 assert.equal(f.elements.recoveryMessage.textContent,'Příprava podkladů, čekejte...');
 f.release();await working;await f.settle();assert.equal(f.elements.recoveryPanel.hidden,true);
});

for (const edited of [false,true]) test('recovered completed chat clears only its exact submitted draft; edited='+edited,async()=>{
 const values=new Map();const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 const base={phase:'teacher',topics:[],lesson:{id:'original-lesson',position:0}};
 const controller=createTutorController({storage,uuid:()=> 'recovered-draft',render:()=>{},notify:()=>{},request:async(url,data)=>{
  if(data)throw new Error('lost response');
  if(url.includes('/operations/'))return {recorded:true,operation:{status:'done'},state:base};return base;
 }});
 await controller.load();controller.draft('chat','Submitted');await controller.act('chat',{text:'Submitted'});
 if(edited)controller.draft('chat','New unsent draft');
 await controller.load();assert.equal(controller.draft('chat'),edited?'New unsent draft':'');
});
test('a timeout after a running receipt stops claiming proven preparation',async()=>{
 const values=new Map(),renders=[];const storage={getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v),removeItem:k=>values.delete(k)};
 let base={phase:'teacher',topics:[],lesson:null};
 const controller=createTutorController({storage,uuid:()=> 'uncertain-running',render:(s,f)=>renders.push(f),notify:()=>{},requestTimeoutMs:15,request:async(url,data)=>{
  if(data)return new Promise(()=>{});if(url.includes('/operations/')){base={...base,pending_operations:[{id:'uncertain-running',kind:'chat',status:'sending'}]};return {recorded:false,pending:true,operation:{status:'sending'}};}return base;
 }});
 await controller.load();const working=controller.act('chat',{text:'Synthetic'});await controller.load();assert.equal(renders.at(-1).working,true);
 await working;assert.equal(renders.at(-1).working,false);assert.equal(renders.at(-1).pending,true);
});

test('chat renders newest first without mutating chronology, refresh preserves reading position',async()=>{
 const chat=[{role:'user',text:'Starý dotaz'},{role:'teacher',text:'Starší odpověď'},{role:'user',text:'Poslední dotaz'},{role:'teacher',text:'Poslední odpověď'}];
 const f=classroom({stateOverride:{chat},immediateChat:true});await f.settle();
 const rows=()=>f.elements.messages.children.map(row=>row.children[1].textContent);
 assert.deepEqual(rows(),['Poslední odpověď','Poslední dotaz','Starší odpověď','Starý dotaz']);
 assert.equal(chat[0].text,'Starý dotaz');assert.equal(f.elements.messages.scrollTop,0);
 const originalRow=f.elements.messages.children[0];f.elements.messages.scrollTop=150;
 await f.elements.refreshBtn.handlers.click();assert.equal(f.elements.messages.scrollTop,150);assert.equal(f.elements.messages.children[0],originalRow);
 f.elements.chatInput.value='Další dotaz';await f.elements.chatForm.handlers.submit({preventDefault(){}});
 assert.equal(rows()[0],'Nová odpověď Terry');assert.equal(rows()[1],'Další dotaz');assert.equal(f.elements.messages.scrollTop,0);
 assert.equal(f.elements.chatInput.focusOptions,undefined);
 const html=require('node:fs').readFileSync('app/frontend/french_tutor/page.html','utf8');
 assert.ok(html.indexOf('id="chatForm"')<html.indexOf('id="messages"'));
});
