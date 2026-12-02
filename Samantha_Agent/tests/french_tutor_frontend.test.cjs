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
function classroom({storageDenied = false} = {}) {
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
  let releaseChat=null;
  const win={addEventListener:()=>{}};
  Object.defineProperty(win,'localStorage',{get:()=>{if(storageDenied)throw new Error('denied');return storage;}});
  const context={window:win,document:{getElementById:id=>elements[id],createElement:()=>new Element(),documentElement:new Element()},crypto:{randomUUID:()=>require('node:crypto').randomUUID()},
    Audio:class {constructor(url){this.url=url;}pause(){} play(){played.push({url:this.url,hinted:lesson.hinted});return Promise.resolve();}},
    fetch:async (url,options)=>{
      if(options.body){const body=JSON.parse(options.body);posts.push({url,body});
        if(url.endsWith('/hint')){lesson={...lesson,hinted:true,revision:lesson.revision+1,grammar:{title:'Slovíčka',rule:'Pravidlo',example:'Příklad',forms:[]},exercise:{...lesson.exercise,hint:'fenêtre'}};state={...state,lesson};}
        if(url.endsWith('/chat')) await new Promise(resolve=>{releaseChat=resolve;});
      }
      return {ok:true,status:200,json:async()=>state};
    }};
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
