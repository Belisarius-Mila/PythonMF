const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const root=path.resolve(__dirname,"../../docs");
const model=require(path.join(root,"vocabulary-en/model.js"));
const vocabulary=JSON.parse(fs.readFileSync(path.join(root,"data/vocabulary-en.json"),"utf8"));
const audio=JSON.parse(fs.readFileSync(path.join(root,"data/vocabulary-en-audio.json"),"utf8"));
const quizCatalog=JSON.parse(fs.readFileSync(path.join(root,"data/vocabulary-en-quiz.json"),"utf8"));
const quiz=require(path.join(root,"vocabulary-en/quiz.js"));
const sentencePictureManifest=JSON.parse(fs.readFileSync(path.join(root,"data/vocabulary-en-sentence-pictures.json"),"utf8"));
const sentenceAudio={kind:"sentences",items:Object.fromEntries(vocabulary.items.map(i=>[i.uid,{uid:i.uid,sourceEn:i.en,sourceCz:i.cz,sourceSentenceEn:i.sentenceEn,sourceSentenceCz:i.sentenceCz,en:`assets/sentence-en/${i.uid}.mp3`,cz:`assets/sentence-cz/${i.uid}.mp3`}]))};
const html=fs.readFileSync(path.join(root,"vocabulary-en/index.html"),"utf8");
const source=fs.readFileSync(path.join(root,"vocabulary-en/gallery.js"),"utf8");
const animalData=JSON.parse(fs.readFileSync(path.join(root,"data/vocabulary-en-animals.json"),"utf8"));
class Element {
  constructor(tag="div",doc){this.tagName=tag;this.doc=doc;this.children=[];this.dataset={};this.listeners={};this.attributes={};this.className="";this.hidden=false;this.value="";this._text="";
    this.classList={toggle:(name,on)=>{const parts=new Set(this.className.split(/\s+/).filter(Boolean));const add=on===undefined ? !parts.has(name) : on;add ? parts.add(name) : parts.delete(name);this.className=[...parts].join(" ");},add:name=>this.classList.toggle(name,true),remove:name=>this.classList.toggle(name,false),contains:name=>this.className.split(/\s+/).includes(name)};}
  set textContent(value){this._text=String(value);this.children=[];} get textContent(){return this._text+this.children.map(child=>child.textContent).join("");}
  append(...nodes){for(let node of nodes){if(typeof node==="string"){const text=new Element("#text",this.doc);text.textContent=node;node=text;}if(node.tagName==="fragment"){this.append(...node.children);continue;}if(node.parentNode)node.remove();this.children.push(node);node.parentNode=this;}}
  replaceChildren(...nodes){for(const child of this.children)child.parentNode=null;this.children=[];this._text="";this.append(...nodes);}
  remove(){if(this.parentNode)this.parentNode.children=this.parentNode.children.filter(child=>child!==this);this.parentNode=null;}
  addEventListener(name,handler){(this.listeners[name]??=[]).push(handler);} removeEventListener(name,handler){this.listeners[name]=(this.listeners[name]||[]).filter(fn=>fn!==handler);}
  emit(name,extra={}){for(const fn of this.listeners[name]||[])fn({target:this,preventDefault(){},...extra});}
  click(){this.emit("click");} showModal(){this.open=true;} close(){this.open=false;} setAttribute(name,value){this.attributes[name]=String(value);}getAttribute(name){return this.attributes[name];}removeAttribute(name){delete this.attributes[name];}
  descendants(){return this.children.flatMap(child=>[child,...child.descendants()]);}
  matches(selector){if(selector.startsWith("."))return this.classList.contains(selector.slice(1));if(selector.startsWith("[data-"))return selector.slice(6,-1).replace(/-([a-z])/g,(_,c)=>c.toUpperCase()) in this.dataset;return this.tagName===selector;}
  querySelectorAll(selector){return this.descendants().filter(node=>node.matches(selector));}querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
  getBoundingClientRect(){return {top:160,width:140,height:180};} focus(){this.doc.activeElement=this;}scrollIntoView(){this.doc.scrolled=this.id;}
}
function storage(map=new Map()){return {map,getItem:key=>map.get(key)||null,setItem:(key,value)=>map.set(key,String(value))};}
async function app({items=vocabulary.items,url="https://example.test/PythonMF/vocabulary-en/",session=storage(),local=storage(),blocked=false,manifest=audio,sentenceManifest=sentenceAudio,failData=false,slowAudio=false,failQuiz=false,quizManifest=quizCatalog,pictureManifest=sentencePictureManifest,pictureDeferred=null,memoryEffects=false}={}){
  const doc=new Element("document");doc.doc=doc;doc.title="Vocabulary";
  doc.getElementById=id=>doc.descendants().find(node=>node.id===id)||null;
  doc.createElement=tag=>new Element(tag,doc);doc.createDocumentFragment=()=>new Element("fragment",doc);
  const appRoot=new Element("main",doc);appRoot.dataset={jsonUrl:"../data/vocabulary-en.json",audioUrl:"../data/vocabulary-en-audio.json"};doc.append(appRoot);doc.body=appRoot;
  for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)){const node=new Element("div",doc);node.id=id;appRoot.append(node);}
  for(const [data,values] of [["direction",["czToEn","enToCz"]],["label",["en","cz"]],["practice",["words","sentences"]],["galleryMode",["learn","listen"]]])for(const value of values){const button=new Element("button",doc);button.dataset[data]=value;appRoot.append(button);}
  const listeners={};let scroll=0;const location={href:url};const historyEntries=[{url,state:null}];let historyIndex=0;
  const win={location,innerHeight:844,addEventListener:(name,fn)=>(listeners[name]??=[]).push(fn),scrollTo:value=>{scroll=value.top||0;},get scrollY(){return scroll;},requestAnimationFrame:fn=>fn()};
  let now=0,nextTimer=0;const timers=new Map();
  win.setTimeout=(callback,delay)=>{const id=++nextTimer;timers.set(id,{callback,at:now+delay});return id;};
  win.clearTimeout=id=>timers.delete(id);
  win.crypto=require('node:crypto').webcrypto;win.Blob=Blob;win.URL=URL;win.confirm=()=>true;
  const advance=ms=>{now+=ms;for(const [id,timer] of [...timers])if(timer.at<=now){timers.delete(id);timer.callback();}};
  const emit=(name,extra={})=>{for(const fn of listeners[name]||[])fn(extra);};
  const travel=delta=>{if(!historyEntries[historyIndex+delta])return;historyIndex+=delta;location.href=historyEntries[historyIndex].url;emit("popstate");emit("hashchange");};
  win.history={get state(){return historyEntries[historyIndex].state;},replaceState:(state,unused,url)=>{location.href=new URL(url,location.href).href;historyEntries[historyIndex]={url:location.href,state};},pushState:(state,unused,url)=>{location.href=new URL(url,location.href).href;historyEntries.splice(historyIndex+1);historyEntries.push({url:location.href,state});historyIndex++;},back:()=>travel(-1),forward:()=>travel(1)};
  if(blocked){Object.defineProperty(win,"sessionStorage",{get(){throw Error("blocked")}});Object.defineProperty(win,"localStorage",{get(){throw Error("blocked")}});}else{win.sessionStorage=session;win.localStorage=local;}
  const players=[];class AudioFixture {
    constructor(url){this.url=url;this.handlers={};this.currentTime=0;this.playCount=0;this.ended=false;this.loadCount=0;players.push(this);}
    set src(url){this.url=url;} get src(){return this.url;}
    load(){this.currentTime=0;this.ended=false;this.loadCount++;}
    addEventListener(name,fn){this.handlers[name]=fn;}
    removeEventListener(name,fn){if(this.handlers[name]===fn)delete this.handlers[name];}
    pause(){this.paused=true;}
    play(){this.played=true;this.paused=false;this.ended=false;this.playCount++;return Promise.resolve();}
  }
  const data={...vocabulary,items};
  const ctx=vm.createContext({document:doc,window:win,URL,URLSearchParams,TextEncoder,Audio:AudioFixture,console,fetch:async url=>{if(url.includes("-animals.json"))return {ok:true,json:async()=>animalData};if(url.includes("sentence-pictures.json")){if(pictureManifest===null)throw Error("pictures unavailable");return {ok:true,json:async()=>pictureDeferred?await pictureDeferred:pictureManifest};}if(url.includes("-quiz.json")){if(failQuiz)throw Error("quiz unavailable");return {ok:true,json:async()=>quizManifest};}if(slowAudio && url.includes("audio"))return new Promise(()=>{});if(failData && !url.includes("audio"))throw Error("offline");const selected=url.includes("sentence-audio")?sentenceManifest:manifest;if(selected===null && url.includes("audio"))throw Error("audio unavailable");return {ok:true,json:async()=>url.includes("audio")?selected:data};}});
  vm.runInContext(fs.readFileSync(path.join(root,"vocabulary-en/model.js"),"utf8"),ctx);
  if(memoryEffects){
    win.Audio=AudioFixture;
    vm.runInContext(fs.readFileSync(path.join(root,'vocabulary-en/memory-sounds.js'),'utf8'),ctx);
  }
  for(const name of ['learners.js','learner-ui.js','quiz.js','memory.js','animals.js'])vm.runInContext(fs.readFileSync(path.join(root,'vocabulary-en',name),'utf8'),ctx);
  vm.runInContext(source.replace('void init();','globalThis.ready=init();')+'\nglobalThis.api={state,context,buildSelection,orderedSelection,openStudy,moveStudy,newRandomRound,returnToGallery,renderGallery,selectionChanged,applyRoute,speakPrompt,speakAnswer,stopAudioPlayback,setPracticeMode};',ctx);
  await ctx.ready;
  return {...ctx.api,doc,win,emit,advance,players,session,local,historyEntries,element:id=>doc.getElementById(id),directions:doc.querySelectorAll("[data-direction]"),labels:doc.querySelectorAll("[data-label]"),practices:doc.querySelectorAll("[data-practice]"),galleryModes:doc.querySelectorAll("[data-gallery-mode]")};
}
const sample=vocabulary.items.slice(0,4);
const quizItems=['ven-0020','ven-0024','ven-0027','ven-0048'].map(uid=>vocabulary.items.find(item=>item.uid===uid));
function quizButtons(view){return view.element('quizChoices').querySelectorAll('button');}
function activePlayer(view){return view.players.find(player=>player.handlers.ended);}
async function loadQuizPictures(view){
  for(const image of view.element('quizChoices').querySelectorAll('img'))image.emit('load');
  await until(()=>activePlayer(view));
}
async function hearQuiz(view){
  await loadQuizPictures(view);activePlayer(view).handlers.ended();
  await until(()=>quizButtons(view).every(button=>!button.disabled));
}
function quizTarget(view){const player=activePlayer(view);assert.ok(player);const choices=new Set(quizButtons(view).map(button=>button.dataset.uid));return vocabulary.items.find(item=>choices.has(item.uid)&&new URL('../'+audio.items[String(item.id)]?.en,view.win.location.href).href===player.url);}
function quizFilter(view,id,value){const field=view.element(id);if(typeof value==='boolean')field.checked=value;else field.value=value;field.emit('change');}
const learners=require('../../docs/vocabulary-en/learners.js');
const retiredUids=['ven-0195','ven-0197','ven-0199','ven-0200','ven-0203','ven-0257','ven-0258','ven-0259','ven-0260','ven-0271'];

test('latest cards use permanent creation IDs, then intersect learner and topic filters without reordering input',()=>{
  const items=[{...quizItems[0],id:2,order:99},{...quizItems[1],id:8,order:1},{...quizItems[2],id:6,order:2},{...quizItems[3],id:20,active:false}];
  const before=JSON.stringify(items);
  assert.deepEqual([...model.latestIds(items,2)],[items[1].uid,items[2].uid]);
  assert.deepEqual(model.select([items[0]],{recentCount:2},items),[]);
  assert.deepEqual(model.select(items,{recentCount:2}).map(model.key),[items[1].uid,items[2].uid]);
  assert.equal(JSON.stringify(items),before);
  for(const bad of [-1,1.5,5001,Infinity,true,{},[20],'twenty'])assert.equal(model.recentCount(bad),0);
});
test('recent filter keeps its number through study, history, reload and reset',async()=>{
  const view=await app();quizFilter(view,'recentOnly',true);
  assert.equal(view.buildSelection().length,20);assert.ok(view.buildSelection().every(i=>i.id>=503));
  view.openStudy('ven-0521');view.returnToGallery();
  assert.equal(view.state.recentCount,20);
  const after=await app({url:view.win.location.href,session:view.session,local:view.local});
  assert.equal(after.state.recentCount,20);assert.equal(after.element('recentCount').value,'20');
  after.element('resetButton').click();assert.equal(after.state.recentCount,0);assert.equal(after.buildSelection().length,531);
});
test('quiz sources include all active teaching types with matching audio and an image',()=>{
  assert.equal(quiz.eligible(quizItems,audio,quizCatalog).length,4);
  for(const change of [{active:false},{cz:'changed'},{en:'changed'},{image:''}])assert.equal(quiz.eligible([{...quizItems[0],...change}],audio,quizCatalog).length,0);
  assert.equal(quiz.eligible(quizItems,null,quizCatalog).length,0);
  assert.equal(quiz.eligible(quizItems,audio,null).length,0);
  assert.equal(quiz.eligible(vocabulary.items,audio,quizCatalog).length,531);
  const interaction=vocabulary.items.find(item=>item.uid==='ven-0517');
  assert.equal(quiz.eligible([interaction],audio,quizCatalog)[0],interaction);
  const future={...interaction,uid:'ven-0523',id:523,en:'A new expression.',cz:'Nový výraz.',teachingType:'idiom',image:'assets/vocabulary-en/future.webp'};
  const futureAudio={items:{...audio.items,523:{sourceEn:future.en,sourceCz:future.cz,en:'assets/audio/new.mp3'}}};
  assert.equal(quiz.eligible([future],futureAudio,quizCatalog)[0],future);
  assert.ok(quiz.question(future,[future,...quizItems],futureAudio,quizCatalog));
});
test('recent selection is shared by gallery learning and in-place listening',async()=>{
  const view=await app();quizFilter(view,'recentOnly',true);
  const keys=view.buildSelection().map(model.key);assert.equal(keys.length,20);
  const item=view.buildSelection().find(item=>item.uid==='ven-0541');assert.ok(item);
  view.galleryModes[1].click();view.element('tile-'+item.uid).click();
  assert.equal(view.state.view,'gallery');assert.equal(view.state.recentCount,20);
  assert.deepEqual(view.buildSelection().map(model.key),keys);assert.ok(activePlayer(view));
  view.galleryModes[0].click();view.element('tile-'+item.uid).click();
  assert.equal(view.state.view,'study');assert.equal(view.state.currentItem.uid,item.uid);
  assert.deepEqual(new Set(view.state.sequence.map(model.key)),new Set(keys));
  view.returnToGallery();assert.equal(view.state.recentCount,20);assert.deepEqual(view.buildSelection().map(model.key),keys);
});
test('every active target has four compatible distinct options inside its pool',()=>{
  const pool=quiz.eligible(vocabulary.items,audio,quizCatalog);
  for(const target of pool){
    const q=quiz.question(target,pool,audio,quizCatalog,()=>.37);assert.ok(q,target.uid);
    assert.equal(q.choices.length,4);assert.equal(new Set(q.choices.map(model.key)).size,4);
    assert.equal(q.choices.filter(item=>item.uid===target.uid).length,1);
    for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)assert.ok(quiz.compatible(q.choices[i],q.choices[j],audio,quizCatalog));
  }
  const deer=vocabulary.items.find(i=>i.en==='deer'),stag=vocabulary.items.find(i=>i.en==='stag');
  assert.equal(quiz.compatible(deer,stag,audio,quizCatalog),false);
  const copy={...quizItems[1],image:quizItems[0].image};assert.equal(quiz.compatible(quizItems[0],copy,audio,quizCatalog),false);
  assert.equal(quiz.question(quizItems[0],quizItems.slice(0,3),audio,quizCatalog),null);
  const blue=vocabulary.items.find(i=>i.en==='blue'),two=vocabulary.items.find(i=>i.en==='two');
  assert.equal(quiz.compatible(blue,quizItems[0],audio,quizCatalog),false);
  assert.equal(quiz.compatible(two,quizItems[0],audio,quizCatalog),false);
});
test('latest twenty all enter a complete round including abstract words and an interaction',async()=>{
  const latest=model.select(vocabulary.items,{recentCount:20}),wanted=new Set(latest.map(model.key));
  assert.equal(latest.length,20);assert.ok(wanted.has('ven-0522'));assert.ok(wanted.has('ven-0541'));
  assert.deepEqual(new Set(quiz.eligible(latest,audio,quizCatalog).map(model.key)),wanted);
  const view=await app(),seen=new Set();view.element('quizTab').click();quizFilter(view,'quizRecentOnly',true);
  assert.equal(view.element('quizStart').disabled,false);assert.match(view.element('quizPoolNotice').textContent,/Pro tuto hru 20 slovíček/);
  view.element('quizStart').click();
  for(let n=0;n<20;n++){
    await loadQuizPictures(view);const target=quizTarget(view);assert.ok(wanted.has(target.uid));assert.ok(!seen.has(target.uid));seen.add(target.uid);
    activePlayer(view).handlers.ended();await until(()=>quizButtons(view).every(button=>!button.disabled));
    assert.ok(quizButtons(view).every(button=>wanted.has(button.dataset.uid)));
    const buttons=quizButtons(view),choice=n===0?buttons.find(button=>button.dataset.uid!==target.uid):buttons.find(button=>button.dataset.uid===target.uid);
    choice.click();assert.equal(buttons.find(button=>button.classList.contains('is-correct')).querySelector('.quiz-caption').textContent,target.en);
    view.element('quizNext').click();
  }
  assert.deepEqual(seen,wanted);assert.equal(view.element('quizResult').textContent,'Správně na první pokus: 19 z 20.');
  assert.equal(view.element('quizEnd').hidden,false);
});
test('color and number questions use four options of the same kind, never an arbitrary colored or counted object',async()=>{
  const pool=quiz.eligible(vocabulary.items,audio,quizCatalog);
  for(const en of ['blue','two']){
    const target=pool.find(item=>item.en===en),q=quiz.question(target,pool,audio,quizCatalog,()=>.4);
    assert.ok(q);assert.ok(q.choices.every(item=>quizCatalog.entries[item.uid].format===quizCatalog.entries[target.uid].format));
  }
  const view=await app();view.element('quizTab').click();quizFilter(view,'quizTopic','topic-10');
  assert.equal(view.element('quizStart').disabled,false);view.element('quizStart').click();
  assert.ok(quizButtons(view).every(button=>quizCatalog.entries[button.dataset.uid].format==='colors'));
});
test('game requires loaded pictures and completed prompt, hides labels, reveals correct choice and ignores double clicks',async()=>{
  const view=await app({items:quizItems}),original=view.local.getItem(learners.KEY);
  view.element('quizTab').click();view.element('quizStart').click();
  assert.equal(view.state.view,'quiz');assert.equal(view.players.length,0);assert.equal(quizButtons(view).length,4);
  for(const button of quizButtons(view)){assert.ok(button.disabled);assert.equal(button.querySelector('.quiz-caption').textContent.trim(),'');assert.match(button.getAttribute('aria-label'),/^Vybrat obrázek [1-4]$/);}
  await loadQuizPictures(view);const target=quizTarget(view),button=quizButtons(view).find(b=>b.dataset.uid===target.uid);
  button.click();assert.equal(view.element('quizNext').disabled,true);
  activePlayer(view).handlers.ended();await until(()=>!button.disabled);button.click();button.click();
  assert.equal(quizButtons(view).filter(b=>b.classList.contains('is-correct')).length,1);
  assert.equal(button.querySelector('.quiz-caption').textContent,target.en);assert.equal(view.element('quizNext').disabled,false);
  assert.equal(view.local.getItem(learners.KEY),original);assert.ok(activePlayer(view));
  view.element('quizNext').click();assert.equal(view.element('quizPosition').textContent,'Slovíčko 2 z 4');
});
test('wrong answer is marked, only correct label is revealed and prompt is replayed',async()=>{
  const view=await app({items:quizItems});view.element('quizTab').click();view.element('quizStart').click();
  await loadQuizPictures(view);const target=quizTarget(view);activePlayer(view).handlers.ended();
  await until(()=>quizButtons(view).every(b=>!b.disabled));
  const wrong=quizButtons(view).find(b=>b.dataset.uid!==target.uid);wrong.click();
  assert.ok(wrong.classList.contains('is-wrong'));assert.equal(wrong.querySelector('.quiz-mark').textContent,'×');
  assert.equal(wrong.querySelector('.quiz-caption').textContent.trim(),'');
  const correct=quizButtons(view).find(b=>b.classList.contains('is-correct'));assert.equal(correct.dataset.uid,target.uid);
  assert.equal(correct.querySelector('.quiz-caption').textContent,target.en);
  assert.match(view.element('quizMessage').textContent,/Správný je označený/);assert.ok(activePlayer(view));
});
test('a finite quiz round asks each target once, scores once and only restarts explicitly',async()=>{
  const view=await app({items:quizItems}),seen=new Set();view.element('quizTab').click();view.element('quizStart').click();
  for(let i=0;i<4;i++){
    await loadQuizPictures(view);const target=quizTarget(view);assert.ok(!seen.has(target.uid));seen.add(target.uid);
    activePlayer(view).handlers.ended();await until(()=>quizButtons(view).every(b=>!b.disabled));
    const correct=quizButtons(view).find(b=>b.dataset.uid===target.uid);correct.click();correct.click();
    view.element('quizNext').click();
  }
  assert.equal(view.element('quizEnd').hidden,false);assert.equal(view.element('quizRound').hidden,true);
  assert.equal(view.element('quizResult').textContent,'Správně na první pokus: 4 z 4.');assert.equal(activePlayer(view),undefined);
  view.element('quizAgain').click();assert.equal(view.element('quizPosition').textContent,'Slovíčko 1 z 4');
});
test('all hard mode uses shared hard flags and pending or failed word audio prevents guessing',async()=>{
  const items=quizItems.map((item,index)=>({...item,hardTraining:index<3})),view=await app({items});
  view.element('quizTab').click();quizFilter(view,'quizHard',true);assert.ok(view.element('quizStart').disabled);
  const slow=await app({items:quizItems,slowAudio:true});slow.element('quizTab').click();assert.ok(slow.element('quizStart').disabled);
  const failed=await app({items:quizItems,manifest:null});failed.element('quizTab').click();assert.ok(failed.element('quizStart').disabled);assert.match(failed.element('quizPoolNotice').textContent,/Zvuk.*nepodařilo/);
});
test('changed personal membership during a question cancels the round instead of broadening its pool',async()=>{
  const local=storage(),value=learners.empty();value.profiles.C.selected=quizItems.map(model.key);local.setItem(learners.KEY,JSON.stringify(value));
  const view=await app({local});view.element('quizTab').click();quizFilter(view,'quizLearner','C');view.element('quizStart').click();await loadQuizPictures(view);
  const playing=activePlayer(view);value.profiles.C.selected=quizItems.slice(0,3).map(model.key);local.setItem(learners.KEY,JSON.stringify(value));view.emit('storage',{key:learners.KEY});
  assert.ok(playing.paused);assert.equal(view.element('quizSetup').hidden,false);assert.ok(view.element('quizStart').disabled);assert.match(view.element('quizPoolNotice').textContent,/Výběr se změnil/);
});
test('quiz combines personal difficult words and one topic and never borrows options outside the filter',async()=>{
  const local=storage(),value=learners.empty();value.profiles.D.selected=quizItems.map(model.key);value.profiles.D.hard=quizItems.slice(0,3).map(model.key);
  local.setItem(learners.KEY,JSON.stringify(value));const saved=local.getItem(learners.KEY),view=await app({local});
  view.element('quizTab').click();quizFilter(view,'quizLearner','D');quizFilter(view,'quizTopic','topic-06');quizFilter(view,'quizHard',true);
  assert.ok(view.element('quizStart').disabled);assert.match(view.element('quizPoolNotice').textContent,/čtyři/);
  quizFilter(view,'quizHard',false);assert.equal(view.element('quizStart').disabled,false);view.element('quizStart').click();
  assert.deepEqual(new Set(quizButtons(view).map(b=>b.dataset.uid)),new Set(quizItems.map(model.key)));
  assert.equal(local.getItem(learners.KEY),saved);
});
test('latest quiz selection is global before the learner intersection and preserves editable count',async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=quizItems.map(model.key);local.setItem(learners.KEY,JSON.stringify(value));
  const view=await app({local});view.element('quizTab').click();quizFilter(view,'quizLearner','A');quizFilter(view,'quizRecentOnly',true);
  assert.ok(view.element('quizStart').disabled);assert.match(view.element('quizPoolNotice').textContent,/0 slovíček/);
  quizFilter(view,'quizRecentCount','5000');assert.equal(view.element('quizStart').disabled,false);
  quizFilter(view,'quizRecentCount','2.5');assert.ok(view.element('quizStart').disabled);assert.match(view.element('quizPoolNotice').textContent,/celé číslo/);
});
test('game leaves gallery bookmark, learner data and random study sequence intact through Back and Forward',async()=>{
  const view=await app({items:quizItems});view.openStudy(quizItems[0].uid,'random');
  view.setPracticeMode('sentences');
  const sequence=view.state.sequence.map(model.key),last=view.state.lastUid,stored=view.local.getItem('vocabulary-en.last-card.v1');
  view.element('quizTab').click();view.element('quizStart').click();await loadQuizPictures(view);
  const player=activePlayer(view);assert.ok(!player.url.includes('/sentence-en/'));view.element('quizBack').click();
  assert.equal(view.state.view,'study');assert.ok(player.paused);assert.equal(view.state.lastUid,last);assert.deepEqual(view.state.sequence.map(model.key),sequence);
  assert.equal(view.state.practice,'sentences');
  assert.equal(view.local.getItem('vocabulary-en.last-card.v1'),stored);
  view.win.history.forward();assert.equal(view.state.view,'quiz');assert.equal(view.element('quizSetup').hidden,false);
});
test('game can reopen from its link without storage or automatic speech and failed catalog leaves gallery usable',async()=>{
  const view=await app({items:quizItems,blocked:true,url:'https://example.test/PythonMF/vocabulary-en/#game=listen-pictures'});
  assert.equal(view.state.view,'quiz');assert.equal(view.players.filter(p=>p.played).length,0);assert.equal(view.element('quizStart').disabled,false);
  view.element('quizBack').click();assert.equal(view.state.view,'gallery');
  const failed=await app({failQuiz:true});failed.element('quizTab').click();assert.ok(failed.element('quizStart').disabled);assert.match(failed.element('quizPoolNotice').textContent,/nepodařilo načíst/);
  failed.element('quizBack').click();assert.equal(failed.buildSelection().length,531);
});
test('image failure can be skipped without a score and a late audio error cannot overwrite another screen',async()=>{
  const view=await app({items:quizItems});view.element('quizTab').click();view.element('quizStart').click();
  view.element('quizChoices').querySelector('img').emit('error');assert.equal(view.element('quizNext').disabled,false);
  assert.match(view.element('quizMessage').textContent,/nezapočítá/);view.element('quizNext').click();
  await loadQuizPictures(view);const lateError=activePlayer(view).handlers.error;
  view.element('quizChange').click();lateError();await Promise.resolve();
  assert.equal(view.element('quizSetup').hidden,false);assert.equal(view.element('quizRound').hidden,true);
});
async function until(predicate){for(let n=0;n<200;n++){if(predicate())return;await new Promise(resolve=>setTimeout(resolve,10));}assert.fail('UI did not settle');}
async function unlock(view,pin='1234'){
  view.element('pinInput').value=pin;view.element('pinRepeat').value=pin;view.element('unlockButton').click();
  await until(()=>!view.element('learnerEditor').hidden||/správný|nepodporuje/.test(view.element('settingsNotice').textContent));
}
function chooseWord(view,uid,checked=true){const input=view.element('settingsGroups').querySelectorAll('.learner-word-check').find(input=>input.dataset.uid===uid);assert.ok(input);input.checked=checked;input.emit('change');}
function chooseUser(view,id){view.element('learnerSelect').value=id;view.element('learnerSelect').emit('change');}

test('retired cards keep their identities but cannot enter selection, random practice or restored sequences',async()=>{
  assert.equal(vocabulary.items.length,541);
  assert.deepEqual(vocabulary.items.filter(item=>item.active===false).map(model.key),retiredUids);
  const selected=model.ordered(vocabulary.items,{},vocabulary.catalog);
  assert.equal(selected.length,531);assert.ok(selected.every(item=>!retiredUids.includes(item.uid)));
  assert.deepEqual(model.restoreSequence([...retiredUids,'ven-0020'],vocabulary.items).map(model.key),['ven-0020']);
  const view=await app({url:'https://example.test/PythonMF/vocabulary-en/#card=ven-0257'});
  assert.equal(view.state.view,'gallery');assert.equal(view.state.currentItem,null);
  assert.match(view.element('galleryNotice').textContent,/vyřazena/);
  assert.ok(retiredUids.every(uid=>!view.element(`tile-${uid}`)));
});

test('teaching type intersects topics and learner selection and survives study, return and reload',async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=['ven-0057','ven-0020',...retiredUids];
  local.setItem(learners.KEY,JSON.stringify(value));const view=await app({local});chooseUser(view,'A');
  view.element('teachingTypeSelect').value='interaction';view.element('teachingTypeSelect').emit('change');
  assert.deepEqual(Array.from(view.orderedSelection(),model.key),['ven-0057']);
  view.element('tile-ven-0057').click();view.returnToGallery();
  assert.equal(view.state.teachingType,'interaction');assert.equal(view.doc.activeElement.id,'tile-ven-0057');
  const after=await app({url:view.win.location.href,local,session:view.session});
  assert.equal(after.state.teachingType,'interaction');assert.equal(after.element('teachingTypeSelect').value,'interaction');
  assert.deepEqual(Array.from(after.orderedSelection(),model.key),['ven-0057']);
  after.state.topics=['topic-06'];after.selectionChanged();assert.equal(after.orderedSelection().length,0);
  after.element('resetButton').click();assert.equal(after.state.teachingType,'all');assert.equal(after.orderedSelection().length,531);
});

test('all four learner profiles preserve retired selected and difficult IDs through visible bulk edits, save and backup',async()=>{
  const local=storage(),value=learners.empty(),pin=await learners.makePin('1234',require('node:crypto').webcrypto);
  for(const id of learners.IDS)value.profiles[id]={selected:['ven-0020',...retiredUids],hard:['ven-0020',...retiredUids],pin};
  local.setItem(learners.KEY,JSON.stringify(value));const original=local.getItem(learners.KEY),view=await app({local});
  assert.equal(local.getItem(learners.KEY),original);
  for(const id of learners.IDS){
    chooseUser(view,id);view.element('editLearnerHard').click();await unlock(view);
    const inputs=view.element('settingsGroups').querySelectorAll('.learner-word-check');
    assert.deepEqual(inputs.map(input=>input.dataset.uid),['ven-0020']);
    chooseWord(view,'ven-0020',false);view.element('saveLearner').click();
    const saved=JSON.parse(local.getItem(learners.KEY));assert.deepEqual(saved.profiles[id].selected,value.profiles[id].selected);
    assert.deepEqual(saved.profiles[id].hard,retiredUids);assert.deepEqual(saved.profiles[id].pin,pin);
    const restored=learners.parseBackup(JSON.stringify(learners.backup(saved)));
    assert.deepEqual(restored.profiles[id].selected,value.profiles[id].selected);assert.deepEqual(restored.profiles[id].hard,retiredUids);
  }
  // A visible topic bulk change must leave every hidden membership intact too.
  view.element('settingsTab').click();await unlock(view);
  view.element('settingsSearch').value='cat';view.element('settingsSearch').emit('input');
  const group=view.element('settingsGroups').querySelector('.learner-group-check');group.checked=false;group.emit('change');
  view.element('saveLearner').click();const saved=JSON.parse(local.getItem(learners.KEY));
  assert.deepEqual(saved.profiles.D.selected,retiredUids);assert.deepEqual(saved.profiles.D.hard,retiredUids);
});

test('importing a backup with retired cards preserves them and explains their hidden state',async()=>{
  const view=await app();view.element('settingsTab').click();await unlock(view);
  const incoming=learners.backup(learners.empty());incoming.profiles.A.selected=['ven-0020',...retiredUids];incoming.profiles.A.hard=[retiredUids[0]];
  view.element('learnerFile').files=[{size:1000,text:async()=>JSON.stringify(incoming)}];view.element('learnerFile').emit('change');
  await until(()=>/Načtený návrh/.test(view.element('settingsNotice').textContent));
  assert.match(view.element('settingsNotice').textContent,/10 vyřazených karet/);view.element('saveLearner').click();
  const saved=JSON.parse(view.local.getItem(learners.KEY));assert.deepEqual(saved.profiles.A.selected,incoming.profiles.A.selected);
  assert.deepEqual(saved.profiles.A.hard,incoming.profiles.A.hard);
});

test('word type includes multiword names, interactions are separate and empty idiom filter is usable',async()=>{
  assert.equal(model.select(vocabulary.items,{teachingType:'word'}).length,511);
  assert.equal(model.select(vocabulary.items,{teachingType:'interaction'}).length,20);
  assert.equal(model.select(vocabulary.items,{teachingType:'idiom'}).length,0);
  for(const uid of ['ven-0004','ven-0017','ven-0131','ven-0145'])assert.ok(model.select(vocabulary.items,{teachingType:'word'}).some(i=>i.uid===uid));
  const view=await app({url:'https://example.test/PythonMF/vocabulary-en/#teachingType=idiom'});
  assert.equal(view.orderedSelection().length,0);assert.equal(view.element('emptyState').hidden,false);
  view.element('emptyResetButton').click();assert.equal(view.orderedSelection().length,531);
  const future={...sample[0],uid:'ven-future-idiom',teachingType:'idiom'};
  assert.deepEqual(model.select([...sample,future],{teachingType:'idiom'}).map(model.key),['ven-future-idiom']);
  const legacy=sample.map(({teachingType,active,...item})=>item);
  assert.equal(model.select(legacy,{teachingType:'word'}).length,4);
});
test('settings saves only A, keeps eighteen topic definitions, and a fresh browser has independent empty profiles',async()=>{
  const view=await app({items:sample});view.element('settingsTab').click();await unlock(view);
  chooseWord(view,sample[0].uid);chooseWord(view,sample[1].uid);assert.equal(view.local.getItem(learners.KEY),null);
  view.element('saveLearner').click();chooseUser(view,'A');assert.equal(view.state.view,'gallery');assert.equal(view.buildSelection().length,2);assert.equal(view.state.data.catalog.groups.length,18);
  const saved=JSON.parse(view.local.getItem(learners.KEY));assert.equal(saved.profiles.B.selected.length,0);assert.ok(saved.profiles.A.pin.hash);assert.ok(!view.local.getItem(learners.KEY).includes('1234'));
  const reload=await app({items:sample,local:view.local,session:view.session});assert.equal(reload.state.learner,'A');assert.equal(reload.buildSelection().length,2);
  const other=await app({items:sample});chooseUser(other,'A');assert.equal(other.buildSelection().length,0);assert.equal(view.buildSelection().length,2);
});
test('personal hard editing requires the PIN and stays within the selected vocabulary for learning and listening',async()=>{
  const view=await app({items:sample});view.element('settingsTab').click();await unlock(view);chooseWord(view,sample[0].uid);chooseWord(view,sample[1].uid);view.element('saveLearner').click();chooseUser(view,'A');
  view.element('editLearnerHard').click();await unlock(view,'4321');assert.equal(view.element('learnerEditor').hidden,true);
  await unlock(view);assert.equal(view.element('settingsGroups').querySelectorAll('.learner-word-check').length,2);chooseWord(view,sample[1].uid);view.element('saveLearner').click();
  view.element('learnerHardFilter').click();assert.deepEqual(view.buildSelection().map(i=>i.uid),[sample[1].uid]);
  view.element('tile-'+sample[1].uid).click();assert.equal(view.state.view,'study');assert.equal(view.state.sequence.length,1);view.returnToGallery();
  chooseUser(view,'B');assert.equal(view.buildSelection().length,0);chooseUser(view,'all');assert.equal(view.buildSelection().length,4);
});
test('backup import previews one user, requires Save, preserves the local PIN and other users, and rejects malformed files',async()=>{
  const view=await app({items:sample});view.element('settingsTab').click();await unlock(view);chooseWord(view,sample[0].uid);view.element('saveLearner').click();
  const before=view.local.getItem(learners.KEY),pin=JSON.parse(before).profiles.A.pin;
  view.element('settingsTab').click();await unlock(view);const file=view.element('learnerFile');file.files=[{size:1,text:async()=>'{'}];file.emit('change');await until(()=>view.element('settingsNotice').textContent.includes('platný JSON'));assert.equal(view.local.getItem(learners.KEY),before);
  const backup=learners.backup(learners.empty());backup.profiles.A.selected=[sample[2].uid];backup.profiles.A.hard=[sample[2].uid];backup.profiles.B.selected=[sample[3].uid];
  file.files=[{size:200,text:async()=>JSON.stringify(backup)}];file.emit('change');await until(()=>view.element('settingsNotice').textContent.includes('Načtený návrh'));assert.equal(view.local.getItem(learners.KEY),before);
  view.element('saveLearner').click();const saved=JSON.parse(view.local.getItem(learners.KEY));assert.deepEqual(saved.profiles.A.selected,[sample[2].uid]);assert.deepEqual(saved.profiles.A.pin,pin);assert.deepEqual(saved.profiles.B.selected,[]);
});
test('failed persistence keeps the editor open and corrupt storage does not block the shared gallery',async()=>{
  const local=storage();local.setItem=()=>{throw Error('quota');};const view=await app({items:sample,local});view.element('settingsTab').click();await unlock(view);chooseWord(view,sample[0].uid);view.element('saveLearner').click();
  assert.equal(view.state.view,'settings');assert.match(view.element('settingsNotice').textContent,/nepodařilo uložit/);assert.equal(view.local.getItem(learners.KEY),null);
  const broken=storage();broken.setItem(learners.KEY,'broken');const normal=await app({items:sample,local:broken,url:'https://example.test/#learner=A'});
  assert.equal(normal.state.learner,'all');assert.equal(normal.buildSelection().length,4);assert.equal(normal.element('learnerSelect').disabled,true);assert.equal(broken.getItem(learners.KEY),'broken');
});
test('other-tab changes and direct links cannot continue learning removed personal words',async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=[sample[0].uid,sample[1].uid];local.setItem(learners.KEY,JSON.stringify(value));
  const view=await app({items:sample,local,url:'https://example.test/#learner=A'});view.element('tile-'+sample[0].uid).click();assert.equal(view.state.view,'study');
  value.profiles.A.selected=[sample[1].uid];local.setItem(learners.KEY,JSON.stringify(value));view.emit('storage',{key:learners.KEY});
  assert.equal(view.state.view,'gallery');assert.equal(view.buildSelection().length,1);assert.match(view.element('galleryNotice').textContent,/není v aktuálním výběru/);
  const linked=await app({items:sample,local,url:'https://example.test/#learner=A&card='+sample[0].uid});assert.equal(linked.state.view,'gallery');assert.equal(linked.state.currentItem,null);
});
test('a late import cannot replace newer manual edits or the next user draft',async()=>{
  const view=await app({items:sample});view.element('settingsTab').click();await unlock(view);
  const backup=learners.backup(learners.empty());backup.profiles.A.selected=[sample[2].uid];let finish;
  const file=view.element('learnerFile');file.files=[{size:200,text:()=>new Promise(resolve=>{finish=resolve;})}];file.emit('change');
  chooseWord(view,sample[0].uid);finish(JSON.stringify(backup));await new Promise(resolve=>setImmediate(resolve));view.element('saveLearner').click();
  assert.deepEqual(JSON.parse(view.local.getItem(learners.KEY)).profiles.A.selected,[sample[0].uid]);
  view.element('settingsTab').click();await unlock(view);let next;file.files=[{size:200,text:()=>new Promise(resolve=>{next=resolve;})}];file.emit('change');
  view.element('settingsUser').value='B';view.element('settingsUser').emit('change');await unlock(view);chooseWord(view,sample[1].uid);
  next(JSON.stringify(backup));await new Promise(resolve=>setImmediate(resolve));view.element('saveLearner').click();
  assert.deepEqual(JSON.parse(view.local.getItem(learners.KEY)).profiles.B.selected,[sample[1].uid]);
});
test("gallery listening plays the English WORD with Czech labels and sentence practice without opening or changing navigation",async()=>{
  const view=await app();view.labels[1].click();view.state.practice='sentences';view.win.scrollTo({top:1250});
  const before={url:view.win.location.href,history:view.historyEntries.length,last:view.state.lastUid,local:[...view.local.map],session:[...view.session.map]};
  view.galleryModes[1].click();const tile=view.element('tile-ven-0020');tile.click();
  assert.equal(view.state.view,'gallery');assert.equal(view.state.currentItem,null);assert.equal(view.win.scrollY,1250);
  assert.equal(view.win.location.href,before.url);assert.equal(view.historyEntries.length,before.history);assert.equal(view.state.lastUid,before.last);
  assert.deepEqual([...view.local.map],before.local);assert.deepEqual([...view.session.map],before.session);
  assert.equal(tile.getAttribute('aria-label'),'Přehrát anglicky: cat');assert.equal(view.element('galleryModeHint').textContent,'Anglicky: cat');
  assert.equal(view.players.filter(p=>p.played).length,1);assert.ok(view.players.find(p=>p.played).url.endsWith(audio.items['20'].en));
  view.advance(1000);assert.equal(tile.querySelector('.tile-label').textContent,'kočka');
});
test("listening shows Czech for exactly one second then restores the English caption without changing navigation",async()=>{
  for(const direction of ['czToEn','enToCz']){
    const view=await app({url:`https://example.test/PythonMF/vocabulary-en/#direction=${direction}`});view.galleryModes[1].click();const tile=view.element('tile-ven-0020'),caption=tile.querySelector('.tile-label');
    const before={url:view.win.location.href,history:view.historyEntries.length,session:[...view.session.map],local:[...view.local.map]};
    tile.click();assert.equal(caption.textContent,'kočka');assert.equal(caption.lang,'cs');
    view.advance(999);assert.equal(caption.textContent,'kočka');view.advance(1);assert.equal(caption.textContent,'cat');assert.equal(caption.lang,'en');
    assert.equal(view.state.view,'gallery');assert.equal(view.win.location.href,before.url);assert.equal(view.historyEntries.length,before.history);
    assert.deepEqual([...view.session.map],before.session);assert.deepEqual([...view.local.map],before.local);
  }
});
test("repeated clicks renew the translation second and switching tiles restores the previous caption immediately",async()=>{
  const view=await app();view.galleryModes[1].click();const cat=view.element('tile-ven-0020'),cow=view.element('tile-ven-0024');
  cat.click();view.advance(600);cat.click();view.advance(400);assert.equal(cat.querySelector('.tile-label').textContent,'kočka');
  view.advance(599);assert.equal(cat.querySelector('.tile-label').textContent,'kočka');view.advance(1);assert.equal(cat.querySelector('.tile-label').textContent,'cat');
  cat.click();view.advance(500);cow.click();assert.equal(cat.querySelector('.tile-label').textContent,'cat');assert.equal(cow.querySelector('.tile-label').textContent,'kráva');
  view.advance(500);assert.equal(cow.querySelector('.tile-label').textContent,'kráva');view.advance(500);assert.equal(cow.querySelector('.tile-label').textContent,'cow');
});
test("changing mode, labels, filters or leaving the page cancels the temporary translation",async()=>{
  const view=await app();view.galleryModes[1].click();const cat=view.element('tile-ven-0020');cat.click();view.galleryModes[0].click();
  assert.equal(cat.querySelector('.tile-label').textContent,'cat');view.advance(1000);assert.equal(cat.querySelector('.tile-label').textContent,'cat');
  view.galleryModes[1].click();cat.click();view.labels[1].click();view.advance(1000);assert.equal(view.element('tile-ven-0020').querySelector('.tile-label').textContent,'kočka');
  view.labels[0].click();const old=view.element('tile-ven-0020');old.click();view.state.query='cow';view.selectionChanged();
  assert.equal(old.querySelector('.tile-label').textContent,'cat');const cow=view.element('tile-ven-0024');cow.click();view.emit('pagehide');view.advance(1000);
  assert.equal(cow.querySelector('.tile-label').textContent,'cow');
});
test("repeating a tile restarts its audio, and another tile stops the previous word",async()=>{
  const view=await app();view.galleryModes[1].click();view.element('tile-ven-0020').click();const cat=view.players.find(p=>p.played);cat.currentTime=1;
  view.element('tile-ven-0020').click();assert.equal(cat.playCount,2);assert.equal(cat.currentTime,0);
  view.element('tile-ven-0024').click();assert.equal(cat.paused,true);assert.ok(view.players.some(p=>p.played && p.url.endsWith(audio.items['24'].en)));
});
test("mode switch keeps the same tiles, scroll and filters, stops sound and restores learning click",async()=>{
  const view=await app();view.state.topics=['topic-06'];view.selectionChanged();view.galleryModes[1].click();const cat=view.element('tile-ven-0020');view.win.scrollTo({top:650});cat.click();
  view.galleryModes[0].click();assert.equal(view.element('tile-ven-0020'),cat);assert.equal(view.win.scrollY,650);assert.deepEqual([...view.state.topics],['topic-06']);
  assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));assert.equal(cat.getAttribute('aria-label'),'Učit se: cat');
  assert.equal(view.galleryModes[0].getAttribute('aria-pressed'),'true');assert.equal(view.galleryModes[1].getAttribute('aria-pressed'),'false');
  cat.click();assert.equal(view.state.view,'study');assert.equal(view.state.currentItem.uid,'ven-0020');
});
test("missing or mismatched word audio leaves gallery accessible and reports the problem in its visible mode bar",async()=>{
  for(const manifest of [null,{items:{20:{sourceEn:'cat',sourceCz:'wrong',en:'wrong.mp3'}}}]){
    const view=await app({manifest});view.galleryModes[1].click();view.element('tile-ven-0020').click();
    assert.equal(view.state.view,'gallery');assert.ok(view.players.every(p=>!p.played));assert.match(view.element('galleryModeHint').textContent,/Zvuk zatím není/);
    view.galleryModes[0].click();view.element('tile-ven-0020').click();assert.equal(view.state.view,'study');
  }
});
test("filtering, explicit study and leaving the page stop gallery speech; the last studied card stays unchanged",async()=>{
  const view=await app();view.openStudy('ven-0118');view.returnToGallery();const last=view.state.lastUid;view.galleryModes[1].click();view.element('tile-ven-0020').click();
  view.state.query='cow';view.selectionChanged();assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));assert.equal(view.state.galleryMode,'listen');assert.equal(view.state.lastUid,last);
  view.element('tile-ven-0024').click();view.element('shuffleButton').click();assert.equal(view.state.view,'study');assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));
  view.returnToGallery();view.element('tile-ven-0024').click();view.emit('pagehide');assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));
});
test("a late gallery playback failure cannot overwrite the next mode hint",async()=>{
  const view=await app();view.galleryModes[1].click();view.element('tile-ven-0020').click();const player=view.players.find(p=>p.played);const error=player.handlers.error;
  error();view.galleryModes[0].click();await Promise.resolve();await Promise.resolve();
  assert.equal(view.element('galleryModeHint').textContent,'Kliknutí otevře kartu.');
});
test("listening mode lasts only for the open page and does not change stored study context",async()=>{
  const before=await app();before.galleryModes[1].click();before.element('tile-ven-0020').click();
  const after=await app({url:before.win.location.href,session:before.session,local:before.local});
  assert.equal(after.state.galleryMode,'learn');assert.equal('galleryMode' in after.context(),false);
  after.element('tile-ven-0020').click();assert.equal(after.state.view,'study');
});
test("switching translation direction preserves current card and the ordered selection",async()=>{
  const view=await app({items:sample});view.openStudy(sample[0].uid);const first=view.state.currentItem.uid;const sequence=[...view.state.sequence];view.directions[1].click();assert.equal(view.state.currentItem.uid,first);assert.deepEqual([...view.state.sequence],sequence);view.moveStudy(1);assert.notEqual(view.state.currentItem.uid,first);assert.equal(view.state.revealed,false);
});
test("explicit random practice shows every card once in each of three rounds despite direction changes",async()=>{
  const view=await app();view.element("shuffleButton").click();
  for(let round=0;round<3;round++){
    const seen=new Set();for(let i=0;i<531;i++){view.directions[i%2].click();assert.ok(!seen.has(view.state.currentItem.uid));seen.add(view.state.currentItem.uid);if(i<530)view.element("nextButton").click();}
    assert.equal(seen.size,531);assert.equal(view.element("nextButton").hidden,true);assert.match(view.element("roundStatus").textContent,/konec/);if(round<2)view.element("newRoundButton").click();
  }
});
test("a new random round never immediately repeats the last card",async()=>{
  const view=await app({items:sample});view.openStudy("","random");for(let i=0;i<3;i++)view.moveStudy(1);const last=view.state.currentItem.uid;view.newRandomRound();assert.notEqual(view.state.currentItem.uid,last);assert.equal(view.state.index,0);
});
test("empty, singleton, and changed filter selections work",async()=>{
  const empty=await app({items:[]});empty.openStudy("","random");assert.equal(empty.state.view,"gallery");assert.equal(empty.element("shuffleButton").disabled,true);
  const single=await app({items:sample.slice(0,1)});single.openStudy("","random");single.newRandomRound();assert.equal(single.state.currentItem.uid,sample[0].uid);assert.equal(single.element("nextButton").hidden,true);
  const view=await app();view.state.filter="selected";view.selectionChanged();assert.equal(view.element("totalCount").textContent,"107");view.openStudy("","random");assert.equal(view.state.sequence.length,107);
});
test("topics combine by union while source, part, difficulty and selection narrow by intersection",()=>{
  const animals=model.select(vocabulary.items,{topics:["topic-06"]});const benjiAnimals=model.select(vocabulary.items,{topics:["topic-06"],sources:["benji"]});assert.equal(animals.length,42);assert.equal(benjiAnimals.length,4);
  const union=model.select(vocabulary.items,{topics:["topic-06","topic-05"],sources:["benji"],parts:["noun"]});assert.ok(union.every(i=>i.sourceIds.includes("benji") && i.partOfSpeech.includes("noun") && i.topicIds.some(t=>["topic-06","topic-05"].includes(t))));assert.ok(union.length>6);
  assert.equal(model.select(vocabulary.items,{query:"orisky"})[0].en,"nuts");assert.equal(model.select(vocabulary.items,{query:"orange"}).length,2);
});
test("gallery is the default; all 531 active tiles occur once and language never changes order",async()=>{
  const view=await app();assert.equal(view.state.view,"gallery");assert.equal(view.element("studyView").hidden,true);const tiles=view.element("galleryGroups").querySelectorAll(".vocab-tile");assert.equal(tiles.length,531);assert.equal(new Set(tiles.map(t=>t.dataset.uid)).size,531);
  const order=tiles.map(t=>t.dataset.uid);view.labels[1].click();assert.deepEqual(view.element("galleryGroups").querySelectorAll(".vocab-tile").map(t=>t.dataset.uid),order);assert.match(view.element("tile-ven-0020").textContent,/kočka/);
});
test("next follows the gallery across group boundaries and return anchors the LAST studied tile",async()=>{
  const view=await app();view.state.topics=["topic-06"];view.selectionChanged();const sequence=view.orderedSelection();const clicked=view.element(`tile-${sequence[2].uid}`);clicked.click();view.element("nextButton").click();view.element("nextButton").click();const last=view.state.currentItem.uid;assert.equal(last,sequence[4].uid);assert.notEqual(last,sequence[2].uid);
  view.element("backButton").click();assert.equal(view.state.view,"gallery");assert.equal(view.doc.activeElement.id,`tile-${last}`);assert.equal(view.element(`tile-${last}`).classList.contains("is-last"),true);assert.deepEqual([...view.state.topics],["topic-06"]);assert.equal(view.historyEntries.length,2);
});
test("browser back and forward restore the same card without a history entry per next",async()=>{
  const view=await app();const sequence=view.orderedSelection();view.openStudy(sequence[5].uid);for(let i=0;i<20;i++)view.moveStudy(1);const last=view.state.currentItem.uid;assert.equal(view.historyEntries.length,2);view.win.history.back();assert.equal(view.state.view,"gallery");view.win.history.forward();assert.equal(view.state.view,"study");assert.equal(view.state.currentItem.uid,last);
});
test("reload retains frozen order, filters, language and the last card",async()=>{
  const before=await app();before.state.sources=["benji"];before.state.sort="cz";before.state.labelLanguage="cz";before.selectionChanged();before.openStudy("","random");before.moveStudy(1);const uid=before.state.currentItem.uid,order=Array.from(before.state.sequence,i=>i.uid);
  const after=await app({url:before.win.location.href,session:before.session,local:before.local});assert.equal(after.state.currentItem.uid,uid);assert.deepEqual(Array.from(after.state.sequence,i=>i.uid),order);assert.equal(after.state.labelLanguage,"cz");assert.deepEqual([...after.state.sources],["benji"]);
});
test("direct card links return to an in-app gallery, even with blocked storage",async()=>{
  const view=await app({url:"https://example.test/PythonMF/vocabulary-en/#card=ven-0020",blocked:true});assert.equal(view.state.currentItem.en,"cat");view.returnToGallery();assert.equal(view.state.view,"gallery");assert.equal(view.historyEntries.length,1);assert.equal(view.doc.activeElement.id,"tile-ven-0020");
});
test("invalid links, invalid saved JSON, and updated data cannot select a different meaning by position",async()=>{
  const session=storage(new Map([["vocabulary-en.navigation.v1","{invalid"]]));const view=await app({url:"https://example.test/PythonMF/vocabulary-en/#card=ven-removed",session});assert.equal(view.state.view,"gallery");assert.match(view.element("galleryNotice").textContent,/už/);
  const reversed=[...vocabulary.items].reverse();const orange=await app({items:reversed,url:"https://example.test/PythonMF/vocabulary-en/#card=ven-0170"});assert.equal(orange.state.currentItem.cz,"oranžový");
});
test("study navigation stops audio, resets revealed answer, and preserves focus semantics",async()=>{
  const view=await app();view.openStudy("ven-0020");view.element("revealButton").click();assert.equal(view.state.revealed,true);view.speakPrompt();assert.ok(view.players.some(p=>p.played));view.moveStudy(1);assert.equal(view.state.revealed,false);assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));view.doc.emit("keydown",{key:"Escape"});assert.equal(view.state.view,"gallery");
});
test("audio identity must match BOTH texts; missing audio does not block the gallery",async()=>{
  const cat=vocabulary.items.find(i=>i.en==="cat");const wrong={items:{[cat.id]:{sourceEn:"cat",sourceCz:"špatně",en:"wrong.mp3"}}};assert.equal(model.audioRecord(cat,wrong),null);const view=await app({manifest:null});assert.equal(view.element("galleryGroups").querySelectorAll(".vocab-tile").length,531);view.openStudy(cat.uid);view.speakPrompt();assert.match(view.element("messageStrip").textContent,/neni pripraveny/);
});
test("revealing and changing a card keeps both sentences attached to the studied meaning",async()=>{
  const view=await app();view.openStudy("ven-0118");
  assert.equal(view.element("answerCard").classList.contains("hidden"),true);
  view.element("revealButton").click();
  assert.equal(view.element("answerCard").classList.contains("hidden"),false);
  for(const uid of ["ven-0118","ven-0170"]){
    view.openStudy(uid);view.element("revealButton").click();
    const item=vocabulary.items.find(item=>item.uid===uid);
    assert.equal(view.element("sentenceBox").hidden,false);
    assert.equal(view.element("sentenceEn").textContent,item.sentenceEn);
    assert.equal(view.element("sentenceCz").textContent,item.sentenceCz);
    view.directions[1].click();
    assert.equal(view.element("sentenceEn").textContent,item.sentenceEn);
  }
  view.moveStudy(1);
  assert.equal(view.element("answerCard").classList.contains("hidden"),true);
  assert.equal(view.element("sentenceEn").textContent,view.state.currentItem.sentenceEn);
});
test("ordinal numbers and related meanings stay distinct; natural cardinal order precedes other quantities",()=>{
  const numbers=model.ordered(vocabulary.items,{topics:["topic-11"],sort:"recommended"},vocabulary.catalog);assert.deepEqual(numbers.slice(0,12).map(i=>i.en),["one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve"]);assert.deepEqual(numbers.filter(i=>i.en==="second").map(model.key),["ven-0440"]);assert.ok(!numbers.some(i=>i.uid==="ven-0385"));assert.equal(new Set(vocabulary.items.map(model.key)).size,541);
});
test("a broken vocabulary request has an explicit error and does not claim an empty loaded dictionary",async()=>{
  const view=await app({failData:true});assert.equal(view.element("totalCount").textContent,"—");assert.match(view.element("galleryNotice").textContent,/nepodařilo/);assert.equal(view.element("shuffleButton").disabled,true);
});

test("a pending audio request never delays the gallery or prevents a bottom-bar return",async()=>{
  const view=await app({slowAudio:true});assert.equal(view.element("galleryGroups").querySelectorAll(".vocab-tile").length,531);view.openStudy("ven-0020");assert.equal(view.element("backBottomButton").hidden,false);view.element("backBottomButton").click();assert.equal(view.state.view,"gallery");assert.equal(view.doc.activeElement.id,"tile-ven-0020");
});
test("reloading the gallery preserves the frozen random order for browser Forward",async()=>{
  const before=await app();before.state.sources=["benji"];before.selectionChanged();before.openStudy("","random");before.moveStudy(1);
  const uid=before.state.currentItem.uid,order=Array.from(before.state.sequence,i=>i.uid),studyUrl=before.win.location.href;
  before.returnToGallery();
  const after=await app({url:before.win.location.href,session:before.session,local:before.local});
  after.win.history.pushState({vocabularyEN:1,kind:"study",fromGallery:true},"",studyUrl);after.applyRoute();
  assert.equal(after.state.currentItem.uid,uid);assert.deepEqual(Array.from(after.state.sequence,i=>i.uid),order);assert.deepEqual([...after.state.sources],["benji"]);assert.equal(after.state.mode,"random");
});

test("sentence prompts use complete paired texts in the selected direction",()=>{
  const cat=vocabulary.items.find(item=>item.uid==="ven-0020");
  assert.equal(model.studyPrompt(cat,{practice:"sentences",direction:"czToEn"}).text,cat.sentenceCz);
  assert.equal(model.studyPrompt(cat,{practice:"sentences",direction:"enToCz"}).text,cat.sentenceEn);
  assert.equal(model.studyPrompt(cat,{practice:"words",direction:"czToEn"}).text,cat.cz);
  assert.equal(model.studyPrompt({...cat,sentenceEn:" "},{practice:"sentences"}).available,false);
});
test("switching practice keeps the card and order, stops audio, and hides the previous answer",async()=>{
  const view=await app();view.openStudy("ven-0020");const order=Array.from(view.state.sequence,model.key),cat=view.state.currentItem;
  assert.equal(view.state.practice,"words");view.element("revealButton").click();view.speakPrompt();
  view.practices[1].click();
  assert.equal(view.state.practice,"sentences");assert.equal(view.state.currentItem.uid,cat.uid);assert.deepEqual(Array.from(view.state.sequence,model.key),order);
  assert.equal(view.element("promptText").textContent,cat.sentenceCz);assert.equal(view.element("promptText").lang,"cs");
  assert.equal(view.element("answerCard").classList.contains("hidden"),true);assert.equal(view.state.revealed,false);
  assert.ok(view.players.filter(player=>player.played).every(player=>player.paused));
  assert.equal(view.practices[1].getAttribute("aria-pressed"),"true");assert.equal(view.practices[0].getAttribute("aria-pressed"),"false");
  view.directions[1].click();assert.equal(view.element("promptText").textContent,cat.sentenceEn);assert.equal(view.element("promptText").lang,"en");
  assert.match(view.element("promptLabel").textContent,/větu česky/);
  view.element("revealButton").click();assert.equal(view.element("answerCard").classList.contains("hidden"),false);
  assert.equal(view.element("sentenceCz").textContent,cat.sentenceCz);
  view.practices[0].click();assert.equal(view.element("promptText").textContent,cat.en);assert.equal(view.element("speakAnswerButton").hidden,false);
  assert.equal(view.element("speakPromptButton").textContent,"♪ Přehrát zadání");
});
test("sentence practice plays the complete prompt and only the revealed target translation in both directions",async()=>{
  const view=await app();view.openStudy("ven-0020");view.practices[1].click();
  assert.match(view.element("speakPromptButton").textContent,/Přehrát větu/);
  view.speakAnswer();assert.ok(view.players.every(player=>!player.played));
  view.speakPrompt();assert.ok(view.players.some(player=>player.played && player.url.endsWith(sentenceAudio.items['ven-0020'].cz)));
  view.element("revealButton").click();view.speakAnswer();assert.ok(view.players.some(player=>player.played && player.url.endsWith(sentenceAudio.items['ven-0020'].en)));
  view.directions[1].click();
  const en=view.players.find(p=>p.url.endsWith(sentenceAudio.items['ven-0020'].en)),cz=view.players.find(p=>p.url.endsWith(sentenceAudio.items['ven-0020'].cz));
  const enBefore=en.playCount,czBefore=cz.playCount;
  view.speakPrompt();assert.equal(en.playCount,enBefore+1);assert.equal(cz.playCount,czBefore);
  view.speakAnswer();assert.equal(cz.playCount,czBefore+1);assert.equal(en.playCount,enBefore+1);
  assert.ok(view.players.filter(player=>player.played).every(player=>player.url.includes('/sentence-')));
});

test("stale or absent sentence audio never plays another sentence or falls back to word audio",async()=>{
  const cat=vocabulary.items.find(i=>i.uid==='ven-0020');
  for(const field of ['uid','sourceEn','sourceCz','sourceSentenceEn','sourceSentenceCz']){
    const wrong={kind:'sentences',items:{[cat.uid]:{...sentenceAudio.items[cat.uid],[field]:'wrong'}}};
    assert.equal(model.sentenceAudioRecord(cat,wrong),null);
    const view=await app({sentenceManifest:wrong});view.openStudy(cat.uid);view.practices[1].click();view.speakPrompt();
    assert.ok(view.players.every(p=>!p.played));assert.match(view.element('messageStrip').textContent,/větu zatím není/);
  }
  const view=await app({sentenceManifest:null});view.openStudy(cat.uid);view.practices[1].click();view.speakPrompt();
  assert.ok(view.players.every(p=>!p.played));view.practices[0].click();view.speakPrompt();assert.ok(view.players.some(p=>p.played));
});

test("leaving or changing sentence practice cancels the playing sentence and resets the revealed answer",async()=>{
  const view=await app();view.openStudy('ven-0020');view.practices[1].click();view.speakPrompt();
  view.element('revealButton').click();view.moveStudy(1);assert.equal(view.state.revealed,false);
  assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));view.speakAnswer();
  view.speakPrompt();view.returnToGallery();assert.ok(view.players.filter(p=>p.played).every(p=>p.paused));
});
test("sentence practice survives next, previous, gallery return and continuation at the last tile",async()=>{
  const view=await app();view.state.topics=["topic-06"];view.selectionChanged();const order=view.orderedSelection();view.openStudy(order[2].uid);view.practices[1].click();
  view.element("revealButton").click();view.moveStudy(1);const last=view.state.currentItem;
  assert.equal(last.uid,order[3].uid);assert.equal(view.state.practice,"sentences");assert.equal(view.element("promptText").textContent,last.sentenceCz);assert.equal(view.state.revealed,false);
  view.moveStudy(-1);assert.equal(view.state.currentItem.uid,order[2].uid);view.moveStudy(1);view.returnToGallery();
  assert.equal(view.doc.activeElement.id,`tile-${last.uid}`);assert.equal(view.state.view,"gallery");assert.equal(view.state.practice,"sentences");
  view.element("continueButton").click();assert.equal(view.state.currentItem.uid,last.uid);assert.equal(view.element("promptText").textContent,last.sentenceCz);
});
test("sentence practice restores from reload and browser Forward without changing a random sequence",async()=>{
  const before=await app();before.openStudy("","random");before.practices[1].click();before.directions[1].click();before.moveStudy(1);
  const uid=before.state.currentItem.uid,order=Array.from(before.state.sequence,model.key);
  const after=await app({url:before.win.location.href,session:before.session,local:before.local});
  assert.equal(after.state.practice,"sentences");assert.equal(after.state.currentItem.uid,uid);assert.deepEqual(Array.from(after.state.sequence,model.key),order);
  assert.equal(after.element("promptText").textContent,after.state.currentItem.sentenceEn);
  after.win.history.back(); // A reload has no earlier entry; explicit return still preserves the mode.
  after.returnToGallery();assert.equal(after.state.view,"gallery");
  const studyUrl=before.win.location.href;after.win.history.pushState({vocabularyEN:1,kind:"study",fromGallery:true},"",studyUrl);after.applyRoute();
  assert.equal(after.state.practice,"sentences");assert.equal(after.state.currentItem.uid,uid);assert.deepEqual(Array.from(after.state.sequence,model.key),order);
});
test("missing sentence pairs are explicit and never reveal a fabricated or stale answer",async()=>{
  const cat=vocabulary.items.find(item=>item.uid==="ven-0020"),missing={...cat,sentenceEn:"",sentenceCz:""};
  const view=await app({items:[missing]});view.openStudy(cat.uid);view.practices[1].click();
  assert.equal(view.element("revealButton").disabled,true);assert.match(view.element("messageStrip").textContent,/chybí/);
  view.element("revealButton").click();assert.equal(view.state.revealed,false);assert.equal(view.element("answerCard").classList.contains("hidden"),true);
  view.practices[0].click();assert.equal(view.element("promptText").textContent,cat.cz);assert.equal(view.element("revealButton").disabled,false);
});
test("old or invalid practice state stays compatible and sentence links work with blocked storage",async()=>{
  const invalid=await app({url:"https://example.test/PythonMF/vocabulary-en/#card=ven-0020&practice=invalid"});assert.equal(invalid.state.practice,"words");
  const old=await app({url:"https://example.test/PythonMF/vocabulary-en/#card=ven-0020"});assert.equal(old.state.practice,"words");
  const linked=await app({url:"https://example.test/PythonMF/vocabulary-en/#card=ven-0020&practice=sentences",blocked:true});
  assert.equal(linked.state.practice,"sentences");assert.equal(linked.element("promptText").textContent,linked.state.currentItem.sentenceCz);
  linked.returnToGallery();assert.equal(linked.doc.activeElement.id,"tile-ven-0020");
});

// A homograph is a set of distinct meanings, never an identity based on spelling.
test("same English spellings preserve independent meanings, audio records, POS and navigation",async()=>{
  const ids=["ven-0385","ven-0440"],items=ids.map(uid=>vocabulary.items.find(i=>i.uid===uid));
  assert.deepEqual(items.map(i=>i.cz),["sekunda","druhý"]);
  assert.deepEqual(model.select(items,{parts:["noun"]}).map(model.key),[ids[0]]);
  assert.deepEqual(model.select(items,{parts:["number"]}).map(model.key),[ids[1]]);
  const records=items.map(i=>model.audioRecord(i,audio));assert.ok(records.every(Boolean));
  assert.equal(records[0].en,records[1].en);assert.notEqual(records[0].cz,records[1].cz);
  const view=await app({items}),order=Array.from(view.orderedSelection(),model.key);view.openStudy(order[0]);view.moveStudy(1);
  assert.equal(view.state.currentItem.uid,order[1]);view.openStudy(ids[1]);assert.equal(view.state.currentItem.sentenceEn,"The rabbit in blue is second.");
  view.returnToGallery();assert.equal(view.doc.activeElement.id,"tile-"+ids[1]);
});
test("a stored personal selection of the original meaning never silently acquires its new siblings",async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=["ven-0385"];value.profiles.A.hard=["ven-0385"];
  local.setItem(learners.KEY,JSON.stringify(value));const before=local.getItem(learners.KEY),view=await app({local});
  chooseUser(view,"A");assert.deepEqual(Array.from(view.orderedSelection(),model.key),["ven-0385"]);
  assert.equal(local.getItem(learners.KEY),before);view.element("settingsTab").click();await unlock(view);
  chooseWord(view,"ven-0440");view.element("saveLearner").click();
  const saved=JSON.parse(local.getItem(learners.KEY));assert.deepEqual(saved.profiles.A.selected,["ven-0385","ven-0440"]);
  assert.deepEqual(saved.profiles.A.hard,["ven-0385"]);
});

test("body batch stays within the original theme and navigates distinct new nouns",async()=>{
  const view=await app();view.state.topics=["topic-02"];view.selectionChanged();
  assert.equal(view.orderedSelection().length,16);assert.equal(view.state.data.catalog.groups.length,18);
  view.openStudy("ven-0443");assert.equal(view.state.currentItem.en,"head");view.moveStudy(1);
  assert.equal(view.state.currentItem.uid,"ven-0444");assert.equal(view.state.currentItem.sentenceEn,"I wash my face.");
  view.returnToGallery();assert.equal(view.doc.activeElement.id,"tile-ven-0444");
});

// Continuous study exercises the real gallery, timers, history and Audio API.
const loopTick=()=>new Promise(resolve=>setImmediate(resolve));
function finishLoopAudio(view){const player=activePlayer(view);assert.ok(player);player.ended=true;player.handlers.ended();return player;}
async function nextLoopPhase(view,gap=2000){finishLoopAudio(view);await loopTick();view.advance(gap);await loopTick();}
function loopMode(view,mode){view.element('studyLoopMode').value=mode;view.element('studyLoopMode').emit('change');}

test('continuous words honor learner A, difficult, recent, topic and gallery order; wrap without changing profiles or flooding history',async()=>{
  const local=storage(),value=learners.empty(),latest=model.select(vocabulary.items,{recentCount:20});
  const selected=latest.filter(i=>i.primaryGroup===latest[0].primaryGroup).slice(0,3);assert.ok(selected.length>=2);
  value.profiles.A.selected=selected.map(model.key);value.profiles.A.hard=selected.map(model.key);local.setItem(learners.KEY,JSON.stringify(value));const before=local.getItem(learners.KEY);
  const view=await app({local});chooseUser(view,'A');view.element('learnerHardFilter').click();quizFilter(view,'recentOnly',true);view.state.topics=[selected[0].primaryGroup];view.selectionChanged();
  const expected=view.orderedSelection().map(model.key);view.openStudy(expected[0]);const context=JSON.stringify(view.context()),entries=view.historyEntries.length;
  view.element('studyLoopToggle').click();assert.equal(view.element('promptText').lang,'en');assert.equal(view.element('promptText').textContent,view.state.currentItem.en);assert.equal(view.element('studyLoopTranslation').textContent,view.state.currentItem.cz);
  for(let index=1;index<=expected.length;index++){await nextLoopPhase(view);assert.equal(view.state.currentItem.uid,expected[index%expected.length]);}
  assert.equal(view.historyEntries.length,entries);assert.equal(JSON.stringify(view.context()),context);assert.equal(local.getItem(learners.KEY),before);
  assert.ok(view.players.filter(p=>p.played).every(p=>p.url.includes('/en-')));view.returnToGallery();
  assert.equal(view.doc.activeElement.id,'tile-'+expected[0]);assert.equal(local.getItem(learners.KEY),before);
});
test('continuous sentence then word replaces both visible texts and uses one unlocked audio element loaded from zero',async()=>{
  const view=await app({items:quizItems.slice(0,2)});view.openStudy(quizItems[0].uid);const sequence=view.state.sequence.map(model.key);const first=view.state.currentItem;
  loopMode(view,'sentence-word');view.element('studyLoopToggle').click();const player=activePlayer(view);
  assert.equal(view.element('promptText').textContent,first.sentenceEn);assert.equal(view.element('studyLoopTranslation').textContent,first.sentenceCz);assert.ok(player.url.endsWith(sentenceAudio.items[first.uid].en));
  await nextLoopPhase(view);assert.equal(view.state.currentItem.uid,first.uid);assert.equal(view.element('promptText').textContent,first.en);assert.equal(view.element('studyLoopTranslation').textContent,first.cz);assert.equal(activePlayer(view),player);assert.ok(player.url.endsWith(audio.items[first.id].en));
  await nextLoopPhase(view);assert.equal(view.state.currentItem.uid,sequence[1]);assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);assert.equal(activePlayer(view),player);assert.equal(player.loadCount,3);assert.equal(player.currentTime,0);
  assert.equal(view.players.filter(p=>p.played).length,1);view.element('studyLoopStop').click();assert.equal(view.state.practice,'words');assert.equal(view.state.direction,'czToEn');assert.equal(view.element('promptText').textContent,view.state.currentItem.cz);assert.ok(view.element('studyLoopTranslation').hidden);
});
test('long audio never advances on a guessed duration; full post-ended gap is respected',async()=>{
  const view=await app({items:quizItems});view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();const player=activePlayer(view),uid=view.state.currentItem.uid;
  view.advance(45000);await loopTick();assert.equal(view.state.currentItem.uid,uid);assert.equal(player.playCount,1);
  finishLoopAudio(view);await loopTick();view.advance(1999);await loopTick();assert.equal(view.state.currentItem.uid,uid);view.advance(1);await loopTick();assert.notEqual(view.state.currentItem.uid,uid);
  view.element('studyLoopStop').click();
});
test('single-card loops reload from zero, ignore old ended events and pause without leaking a timer',async()=>{
  const view=await app({items:[quizItems[0]]});view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();const player=activePlayer(view),old=player.handlers.ended;player.currentTime=4;
  view.element('studyLoopToggle').click();assert.ok(player.paused);old();await loopTick();view.advance(5000);await loopTick();assert.equal(player.playCount,1);
  view.element('studyLoopToggle').click();assert.equal(player.currentTime,0);assert.equal(player.playCount,2);
  player.handlers.ended();await loopTick();view.advance(3000);await loopTick();assert.equal(player.playCount,2);assert.ok(player.handlers.ended);
  await nextLoopPhase(view);assert.equal(player.playCount,3);assert.equal(player.loadCount,3);assert.equal(view.state.currentItem.uid,quizItems[0].uid);
  finishLoopAudio(view);await loopTick();view.element('studyLoopToggle').click();view.advance(10000);await loopTick();assert.equal(player.playCount,3);
  view.element('studyLoopStop').click();
});
test('changing mode or delay pauses and requires a click; no direction or manual practice settings are overwritten',async()=>{
  const view=await app({items:quizItems});view.openStudy(quizItems[0].uid);view.practices[1].click();view.directions[1].click();const before=JSON.stringify(view.context());
  view.element('studyLoopToggle').click();loopMode(view,'sentence-word');assert.equal(activePlayer(view),undefined);assert.match(view.element('studyLoopToggle').textContent,/Pokračovat/);
  assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);view.element('studyLoopToggle').click();assert.ok(activePlayer(view));
  view.element('studyLoopGap').value='4000';view.element('studyLoopGap').emit('change');assert.equal(activePlayer(view),undefined);view.element('studyLoopToggle').click();
  const uid=view.state.currentItem.uid;finishLoopAudio(view);await loopTick();view.advance(3999);await loopTick();assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);view.advance(1);await loopTick();assert.equal(view.state.currentItem.uid,uid);assert.equal(view.element('promptText').textContent,view.state.currentItem.en);
  view.element('studyLoopStop').click();assert.equal(JSON.stringify(view.context()),before);assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);
});
test('browser back, settings, quiz, manual navigation and bfcache cancel current audio and every scheduled continuation',async()=>{
  for(const exit of ['back','settings','quiz','move','practice','pagehide']){
    const view=await app({items:quizItems});view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();const player=activePlayer(view),late=player.handlers.ended;
    if(exit==='back')view.win.history.back();
    if(exit==='settings')view.element('settingsTab').click();
    if(exit==='quiz')view.element('quizTab').click();
    if(exit==='move')view.moveStudy(1);
    if(exit==='practice')view.practices[1].click();
    if(exit==='pagehide'){view.emit('pagehide');view.emit('pageshow',{persisted:true});}
    const uid=view.state.currentItem?.uid,plays=player.playCount;assert.ok(player.paused,exit);late();view.advance(120000);await loopTick();assert.equal(player.playCount,plays,exit);assert.equal(view.state.currentItem?.uid,uid,exit);assert.match(view.element('studyLoopToggle').textContent,/Spustit/);
  }
  const gap=await app({items:quizItems});gap.openStudy(quizItems[0].uid);gap.element('studyLoopToggle').click();const player=finishLoopAudio(gap);await loopTick();gap.returnToGallery();gap.advance(4000);await loopTick();assert.equal(player.playCount,1);assert.equal(gap.state.view,'gallery');
});
test('reload and direct links never restart an old loop automatically',async()=>{
  const view=await app({items:quizItems});view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();await nextLoopPhase(view);view.emit('pagehide');
  const restored=await app({items:quizItems,url:view.win.location.href,session:view.session,local:view.local});assert.equal(restored.state.currentItem.uid,view.state.currentItem.uid);assert.ok(restored.players.every(p=>!p.played));assert.match(restored.element('studyLoopToggle').textContent,/Spustit/);
});
test('missing or mismatched loop audio pauses on the affected card and never falls back to another text or Czech',async()=>{
  for(const mode of ['words','sentence-word']){
    const first=quizItems[0],manifest={...audio,items:{...audio.items,[first.id]:{...audio.items[first.id],sourceCz:'wrong'}}};
    const sentenceManifest={...sentenceAudio,items:{...sentenceAudio.items,[first.uid]:{...sentenceAudio.items[first.uid],sourceSentenceEn:'wrong'}}};
    const view=await app({items:quizItems,manifest,sentenceManifest});view.openStudy(first.uid);loopMode(view,mode);view.element('studyLoopToggle').click();await loopTick();assert.equal(activePlayer(view),undefined);assert.ok(view.players.every(p=>!p.played));assert.match(view.element('studyLoopStatus').textContent,/Chybí.*pozastavená/);assert.equal(view.state.currentItem.uid,first.uid);view.advance(120000);await loopTick();assert.equal(view.state.currentItem.uid,first.uid);
  }
});
test('audio rejection, native error and missing ended timeout pause the loop; late callbacks cannot resurrect it',async()=>{
  for(const failure of ['reject','error','timeout']){
    const view=await app({items:quizItems});view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();const player=activePlayer(view),late=player.handlers.ended,uid=view.state.currentItem.uid;
    if(failure==='error')player.handlers.error();
    if(failure==='timeout')view.advance(90000);
    if(failure==='reject'){view.element('studyLoopToggle').click();player.play=()=>Promise.reject(new Error('denied'));view.element('studyLoopToggle').click();}
    await loopTick();assert.match(view.element('studyLoopStatus').textContent,/pozastavená/);assert.ok(player.paused);assert.equal(activePlayer(view),undefined);late();view.advance(10000);await loopTick();assert.equal(view.state.currentItem.uid,uid);
  }
});
test('explicit shuffle keeps its chosen sequence across loop wrap; a plain set never shuffles itself',async()=>{
  for(const mode of ['ordered','random']){
    const view=await app({items:quizItems});view.openStudy(quizItems[0].uid,mode);const sequence=view.state.sequence.map(model.key),start=view.state.index;view.element('studyLoopToggle').click();
    for(let step=1;step<=sequence.length+1;step++){await nextLoopPhase(view);assert.equal(view.state.currentItem.uid,sequence[(start+step)%sequence.length]);assert.deepEqual(view.state.sequence.map(model.key),sequence);}
    view.element('studyLoopStop').click();
  }
});
test('another tab changing personal membership cancels the loop before rebuilding its sequence',async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=quizItems.map(model.key);local.setItem(learners.KEY,JSON.stringify(value));
  const view=await app({local});chooseUser(view,'A');view.openStudy(quizItems[0].uid);view.element('studyLoopToggle').click();const player=activePlayer(view),late=player.handlers.ended;
  value.profiles.A.selected=[quizItems[0].uid];local.setItem(learners.KEY,JSON.stringify(value));view.emit('storage',{key:learners.KEY});
  assert.ok(player.paused);assert.match(view.element('studyLoopToggle').textContent,/Spustit/);late();view.advance(120000);await loopTick();assert.equal(player.playCount,1);assert.deepEqual(Array.from(view.state.sequence,model.key),[quizItems[0].uid]);
});
test('a filtered deep link loop returns to the matching gallery count, tiles and final bookmark',async()=>{
  const view=await app({url:'https://example.test/PythonMF/vocabulary-en/#card=ven-0020&topics=topic-06'});const expected=view.orderedSelection().map(model.key);assert.equal(expected.length,42);
  view.element('studyLoopToggle').click();await nextLoopPhase(view);const last=view.state.currentItem.uid;view.returnToGallery();
  assert.equal(view.element('totalCount').textContent,'42');assert.deepEqual(view.element('galleryGroups').querySelectorAll('.vocab-tile').map(tile=>tile.dataset.uid),Array.from(expected));assert.equal(view.doc.activeElement.id,'tile-'+last);
});

function contextFigures(view){return view.element('sentencePictures').querySelectorAll('.sentence-picture');}
function contextLabels(view){return view.element('sentencePictures').querySelectorAll('figcaption').map(n=>n.textContent);}
test('sentence picture metadata covers every active English row in sentence order with at most five existing meanings',()=>{
  assert.deepEqual(Object.keys(sentencePictureManifest.entries).sort(),vocabulary.items.filter(i=>i.active!==false).map(i=>i.uid).sort());
  for(const [uid,record] of Object.entries(sentencePictureManifest.entries)){
    const item=vocabulary.items.find(i=>i.uid===uid),refs=model.sentencePictures(item,sentencePictureManifest,vocabulary.items);assert.equal(refs.length,record.concepts.length);assert.ok(refs.length>=1&&refs.length<=5);
    for(const ref of refs)assert.equal(item.sentenceEn.slice(ref.start,ref.end),ref.text);
  }
  const cat=vocabulary.items.find(i=>i.uid==='ven-0020');assert.deepEqual(model.sentencePictures(cat,sentencePictureManifest,vocabulary.items).map(r=>r.item.en),['cat','sleep','chair']);
  const key=vocabulary.items.find(i=>i.uid==='ven-0234');assert.ok(model.sentencePictures(key,sentencePictureManifest,vocabulary.items).some(r=>r.item.uid==='ven-0376'&&r.text==='opens'));
});
test('a newly covered inflected sentence restores its original word card and keeps one audio player',async()=>{
  const view=await app();view.openStudy('ven-0116');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();
  assert.deepEqual(contextLabels(view),['drink','orange','juice','breakfast']);const player=activePlayer(view);
  await nextLoopPhase(view);assert.equal(view.element('sentencePictures').hidden,true);
  assert.equal(view.element('promptText').textContent,'juice');assert.equal(view.element('studyLoopTranslation').textContent,'džus');
  assert.equal(activePlayer(view),player);view.element('studyLoopStop').click();
});
test('sentence picture metadata rejects changed sentences, changed meanings, unknown or retired references and invalid spans',()=>{
  const cat=vocabulary.items.find(i=>i.uid==='ven-0020');
  for(const mode of ['sentence','translation','meaning','foreign','shape','duplicate','order','too-many','span','inside-word','unknown']){
    const manifest=JSON.parse(JSON.stringify(sentencePictureManifest)),r=manifest.entries[cat.uid];
    if(mode==='sentence')r.sourceSentenceEn+='changed';if(mode==='translation')r.sourceSentenceCz+='changed';if(mode==='meaning')r.concepts[1].sourceCz='wrong';if(mode==='foreign')manifest.language='it';if(mode==='shape')r.concepts={};if(mode==='duplicate')r.concepts[1]={...r.concepts[0]};if(mode==='order')r.concepts.reverse();if(mode==='too-many')r.concepts.push(...r.concepts);if(mode==='span')r.concepts[0].start=true;if(mode==='inside-word'){r.concepts[1].text='sleep';r.concepts[1].end--;}if(mode==='unknown')r.concepts[0].uid='ven-9999';
    assert.deepEqual(model.sentencePictures(cat,manifest,vocabulary.items),[],mode);
  }
  const items=vocabulary.items.map(i=>i.uid==='ven-0477'?{...i,active:false}:i);assert.deepEqual(model.sentencePictures(cat,sentencePictureManifest,items),[]);
});
test('sentence illustrations appear together above EN/CZ during the sentence and disappear for the large word card',async()=>{
  const view=await app();view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();
  assert.equal(view.element('sentencePictures').hidden,false);assert.equal(view.element('studyView').classList.contains('sentence-context'),true);assert.deepEqual(contextLabels(view),['cat','sleep','chair']);assert.ok(view.element('sentencePictures').querySelectorAll('figcaption').every(c=>c.lang==='en'));
  assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);assert.equal(view.element('studyLoopTranslation').textContent,view.state.currentItem.sentenceCz);const player=activePlayer(view);
  await nextLoopPhase(view);assert.equal(view.element('sentencePictures').hidden,true);assert.equal(contextFigures(view).length,0);assert.equal(view.element('studyView').classList.contains('sentence-context'),false);assert.equal(view.element('promptText').textContent,'cat');assert.equal(view.element('studyLoopTranslation').textContent,'kočka');assert.equal(activePlayer(view),player);
  view.element('studyLoopStop').click();assert.equal(view.element('studyView').classList.contains('sentence-context'),false);
});
test('sentence illustrations may use concepts outside personal A without modifying membership or its single-card loop',async()=>{
  const local=storage(),value=learners.empty();value.profiles.A.selected=['ven-0020'];value.profiles.A.hard=['ven-0020'];local.setItem(learners.KEY,JSON.stringify(value));const before=local.getItem(learners.KEY);
  const view=await app({local});chooseUser(view,'A');view.element('learnerHardFilter').click();view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();assert.deepEqual(contextLabels(view),['cat','sleep','chair']);assert.equal(view.state.sequence.length,1);assert.equal(local.getItem(learners.KEY),before);
  await nextLoopPhase(view);await nextLoopPhase(view);assert.deepEqual(contextLabels(view),['cat','sleep','chair']);assert.equal(view.state.currentItem.uid,'ven-0020');view.returnToGallery();assert.equal(local.getItem(learners.KEY),before);
});
test('absent or stale illustration metadata leaves the sentence, original picture and sound usable',async()=>{
  for(const pictureManifest of [null,{}, {...sentencePictureManifest,language:'it'}]){
    const view=await app({pictureManifest});view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();assert.equal(view.element('sentencePictures').hidden,true);assert.equal(view.element('studyView').classList.contains('sentence-context'),false);assert.ok(activePlayer(view));assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceEn);view.element('studyLoopStop').click();
  }
});
test('illustration image errors remove only the failed tile and never interrupt audio; all failures restore the original picture',async()=>{
  const view=await app();view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();const player=activePlayer(view);let figures=contextFigures(view);assert.equal(figures.length,3);figures[1].querySelector('img').emit('error');assert.deepEqual(contextLabels(view),['cat','chair']);assert.equal(activePlayer(view),player);assert.equal(player.playCount,1);
  for(const image of view.element('sentencePictures').querySelectorAll('img'))image.emit('error');assert.equal(view.element('sentencePictures').hidden,true);assert.equal(view.element('studyView').classList.contains('sentence-context'),false);assert.equal(activePlayer(view),player);await nextLoopPhase(view);assert.equal(view.element('promptText').textContent,'cat');view.element('studyLoopStop').click();
});
test('late illustration errors cannot alter the next word or a different sentence row',async()=>{
  const view=await app();view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();const oldImage=contextFigures(view)[0].querySelector('img');await nextLoopPhase(view);oldImage.emit('error');assert.equal(view.element('studyView').classList.contains('sentence-context'),false);assert.equal(view.element('promptText').textContent,'cat');
  view.element('studyLoopStop').click();view.openStudy('ven-0008');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();assert.equal(contextFigures(view).length,5);const before=contextLabels(view);oldImage.emit('error');assert.deepEqual(contextLabels(view),before);view.element('studyLoopStop').click();
});
test('late illustration metadata waits for a new sentence instead of swapping the scene under an active player',async()=>{
  let resolve;const deferred=new Promise(done=>resolve=done);const view=await app({pictureDeferred:deferred});view.state.query='kočka';view.selectionChanged();view.openStudy('ven-0020');loopMode(view,'sentence-word');view.element('studyLoopToggle').click();const player=activePlayer(view);assert.equal(view.element('sentencePictures').hidden,true);
  resolve(sentencePictureManifest);await loopTick();assert.equal(view.element('sentencePictures').hidden,true);assert.equal(activePlayer(view),player);assert.equal(player.playCount,1);
  await nextLoopPhase(view);assert.equal(view.element('sentencePictures').hidden,true);await nextLoopPhase(view);assert.equal(view.element('sentencePictures').hidden,false);assert.deepEqual(contextLabels(view),['cat','sleep','chair']);view.element('studyLoopStop').click();
});
test('manual sentence learning keeps its existing hidden-answer behavior and has no contextual vocabulary labels',async()=>{
  const view=await app();view.openStudy('ven-0020');view.practices[1].click();assert.equal(view.element('sentencePictures').hidden,true);assert.equal(view.element('studyView').classList.contains('sentence-context'),false);assert.equal(view.element('answerCard').classList.contains('hidden'),true);assert.equal(view.element('promptText').textContent,view.state.currentItem.sentenceCz);
});

// Real numbered pexeso: shared app/audio, checkpointing and fixed DOM positions.
const memory=require('../../docs/vocabulary-en/memory.js');
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const memoryPool=memory.choose(vocabulary.items,audio,quizCatalog,()=>.5);
function checkpoint(v){return JSON.parse(v.session.getItem(memory.KEY));}
function memoryButton(v,n){return v.element('memoryBoard').children[n].querySelector('button');}
async function memoryView(players=2,options={}){
 const v=await app(options);v.element('memoryTab').click();
 quizFilter(v,'memoryPlayerCount',String(players));v.element('memoryStart').click();await sleep(0);return v;
}
async function memoryHear(v,n){
 memoryButton(v,n).click();await until(()=>activePlayer(v));const p=activePlayer(v);p.ended=true;p.handlers.ended();await sleep(0);p.ended=true;p.handlers.ended();v.advance(2000);await sleep(0);return p;
}
async function memoryFinishReward(v){await until(()=>activePlayer(v));const p=activePlayer(v);p.ended=true;p.handlers.ended();await sleep(0);p.ended=true;p.handlers.ended();await sleep(0);v.advance(2000);await sleep(0);}
async function memoryPair(v,a,b){await memoryHear(v,a);await memoryHear(v,b);v.advance(1000);await sleep(0);if(v.element('memoryReward').open)await memoryFinishReward(v);}
test('memory builds12 distinct meanings twice and preserves all existing data',()=>{
 const before=JSON.stringify(vocabulary),catalogBefore=JSON.stringify(quizCatalog);
 assert.equal(memoryPool.length,12);assert.equal(new Set(memoryPool.map(i=>i.image)).size,12);
 const g=memory.newGame(memoryPool,['Áňa','Petr']);assert.equal(g.deck.length,24);assert.throws(()=>memory.settle(g,0,24));for(const uid of new Set(g.deck))assert.equal(g.deck.filter(x=>x===uid).length,2);
 assert.equal(memory.choose(memoryPool.slice(0,11),audio,quizCatalog,()=>.5).length,11);
 const duplicate={...memoryPool[1],image:memoryPool[0].image};assert.ok(memory.choose([memoryPool[0],duplicate],audio,quizCatalog).length<2);
 const sameBytes=[{...memoryPool[0],thumbnail:'assets/a-1111111111111111.webp'},{...memoryPool[1],thumbnail:'assets/b-1111111111111111.webp'}];assert.equal(memory.choose(sameBytes,audio,quizCatalog).length,1);
 assert.equal(JSON.stringify(vocabulary),before);assert.equal(JSON.stringify(quizCatalog),catalogBefore);
});
test('memory scores consecutive pairs for the same named player and cycles2–4 players',()=>{
 for(const count of [1,2,3,4]){
  let g=memory.newGame(memoryPool,Array.from({length:count},(_,i)=>`Hráč ${i+1}`));
  const a=0,b=g.deck.findIndex(uid=>uid!==g.deck[a]);g=memory.settle(g,a,b);assert.equal(g.active,1%count);
  const owner=g.active;for(const uid of new Set(g.deck)){const positions=g.deck.flatMap((x,i)=>x===uid?[i]:[]);g=memory.settle(g,...positions);assert.equal(g.active,owner);}
  assert.equal(Object.keys(g.owners).length,12);assert.equal(Object.values(g.owners).filter(x=>x===owner).length,12);
  assert.throws(()=>memory.settle(g,a,b));
 }
});
test('memory checkpoints reject corrupt boards, changed assets and retired or foreign words',()=>{
 const g=memory.newGame(memoryPool,['Eva','Míša']),s={version:1,game:g,source:memory.signature(g.deck,vocabulary.items,audio)};
 assert.deepEqual(memory.restore(s,vocabulary.items,audio,quizCatalog),g);
 for(const edit of [v=>v.game.deck.pop(),v=>v.game.deck[0]='unknown',v=>v.game.players=[],v=>v.game.active=9,v=>v.game.owners[g.deck[0]]=8,v=>v.game.turns=-1,v=>v.source+='x']){const bad=structuredClone(s);edit(bad);assert.equal(memory.restore(bad,vocabulary.items,audio,quizCatalog),null);}
 const altered=vocabulary.items.map(i=>i.uid===g.deck[0]?{...i,image:'other.png'}:i);assert.equal(memory.restore(s,altered,audio,quizCatalog),null);
 const retired=vocabulary.items.map(i=>i.uid===g.deck[0]?{...i,active:false}:i);assert.equal(memory.restore(s,retired,audio,quizCatalog),null);
});
test('memory opens24 numbered backs without leaking word labels or images',async()=>{
 const v=await memoryView(3);assert.equal(v.state.view,'memory');assert.equal(v.element('memoryBoard').children.length,24);
 assert.equal(v.element('memoryBoard').querySelectorAll('img').length,0);
 v.element('memoryBoard').children.forEach((slot,i)=>{const b=slot.querySelector('button');assert.equal(b.textContent,String(i+1));assert.equal(b.getAttribute('aria-label'),`Kartička ${i+1}, zavřená`);});
 assert.equal(v.element('memoryNames').querySelectorAll('input').length,3);assert.equal(v.element('memoryScores').children.length,3);
});
test('memory waits for both real audio end and two-second Czech hint; third clicks do nothing',async()=>{
 const v=await memoryView();memoryButton(v,0).click();await until(()=>activePlayer(v));const p=activePlayer(v),before=checkpoint(v);
 assert.ok(v.element('memoryBoard').querySelectorAll('.memory-translation').length);memoryButton(v,1).click();assert.equal(v.element('memoryBoard').querySelectorAll('.memory-face').length,1);
 v.advance(2000);await sleep(0);assert.equal(v.element('memoryBoard').querySelectorAll('.memory-translation').length,0);assert.equal(memoryButton(v,1).disabled,true);
 p.ended=true;p.handlers.ended();await sleep(0);assert.equal(memoryButton(v,1).disabled,true);p.ended=true;p.handlers.ended();await sleep(0);assert.equal(memoryButton(v,1).disabled,false);assert.deepEqual(checkpoint(v),before);
 memoryButton(v,0).click();assert.equal(v.element('memoryBoard').querySelectorAll('.memory-face').length,1);
});
test('memory awards one pair once, leaves two grey holes and keeps the same player',async()=>{
 const v=await memoryView(4),g=checkpoint(v).game,a=0,b=g.deck.findIndex((x,i)=>i!==a&&x===g.deck[a]);
 await memoryHear(v,a);await memoryHear(v,b);assert.equal(v.element('memoryBoard').querySelectorAll('.memory-match').length,2);v.advance(1000);await sleep(0);const after=checkpoint(v).game;assert.equal(after.active,0);assert.equal(Object.keys(after.owners).length,1);assert.equal(after.turns,1);
 assert.equal(v.element('memoryBoard').children.length,24);for(const i of [a,b]){assert.ok(v.element('memoryBoard').children[i].classList.contains('memory-empty'));assert.equal(memoryButton(v,i),null);}
 assert.match(v.element('memoryScores').children[0].textContent,/Dvojice: 1/);
 await memoryFinishReward(v);const next=g.deck.findIndex(uid=>uid!==g.deck[a]),other=g.deck.findIndex((uid,i)=>i!==next&&uid===g.deck[next]);await memoryPair(v,next,other);assert.equal(Object.keys(checkpoint(v).game.owners).length,2);assert.equal(checkpoint(v).game.active,0);
});
test('memory mismatch turns both cards back and moves to the next player',async()=>{
 const v=await memoryView(3),g=checkpoint(v).game,a=0,b=g.deck.findIndex(x=>x!==g.deck[a]);await memoryPair(v,a,b);
 assert.equal(checkpoint(v).game.active,1);assert.equal(v.element('memoryBoard').querySelectorAll('img').length,0);assert.equal(v.element('memoryBoard').querySelectorAll('.memory-empty').length,0);assert.equal(v.element('memoryBoard').children.length,24);
});
test('memory reload restores positions and scores without autoplay and discards an unfinished turn',async()=>{
 const v=await memoryView(),g=checkpoint(v).game,a=0,b=g.deck.findIndex((x,i)=>i!==a&&x===g.deck[a]);await memoryPair(v,a,b);
 const next=g.deck.findIndex(uid=>uid!==g.deck[a]);memoryButton(v,next).click();await until(()=>activePlayer(v));const late=activePlayer(v).handlers.ended;
 v.emit('pagehide');const after=await app({url:v.win.location.href,session:v.session,local:v.local});assert.equal(after.state.view,'memory');assert.equal(after.players.some(p=>p.played),false);
 after.element('memoryResume').click();assert.deepEqual(checkpoint(after).game,checkpoint(v).game);assert.equal(after.element('memoryBoard').querySelectorAll('.memory-face').length,0);late();v.advance(10000);await sleep(0);assert.equal(Object.keys(checkpoint(v).game.owners).length,1);
});
test('memory errors allow retry or manual no-sound continuation without extra points',async()=>{
 const v=await memoryView();memoryButton(v,0).click();await until(()=>activePlayer(v));activePlayer(v).handlers.error();v.advance(2000);await sleep(0);
 assert.equal(v.element('memorySkip').hidden,false);assert.equal(checkpoint(v).game.turns,0);v.element('memorySkip').click();await sleep(0);assert.equal(memoryButton(v,1).disabled,false);assert.equal(checkpoint(v).game.turns,0);
});
test('memory small and unavailable selections stay closed, personal profiles never change',async()=>{
 const local=storage(),v=await app({items:memoryPool.slice(0,11),local});v.element('memoryTab').click();assert.equal(v.element('memoryStart').disabled,true);assert.match(v.element('memoryPoolNotice').textContent,/12/);
 const all=await memoryView(2,{local});const before=[...local.map];await memoryHear(all,0);assert.deepEqual([...local.map],before);
 const broken=await app({manifest:null});broken.element('memoryTab').click();assert.equal(broken.element('memoryStart').disabled,true);
});
test('memory confirms navigation and cancels stale audio before starting another activity',async()=>{
 const v=await memoryView();v.win.confirm=()=>false;v.element('galleryTab').click();assert.equal(v.state.view,'memory');
 await memoryHear(v,0);v.win.confirm=()=>true;v.element('quizTab').click();assert.equal(v.state.view,'quiz');v.advance(10000);await sleep(0);assert.equal(checkpoint(v).game.turns,0);
});
test('memory finishes a tied game, exposes each collection and reshuffles the same12 meanings',async()=>{
 const g=memory.newGame(memoryPool,['Áňa','Petr']);const uids=[...new Set(g.deck)];g.owners=Object.fromEntries(uids.slice(0,11).map((uid,i)=>[uid,i<6?0:1]));g.active=1;g.turns=11;
 const session=storage();session.setItem(memory.KEY,JSON.stringify({version:1,filters:{learner:'all',hard:false,topics:[],recentCount:0},game:g,source:memory.signature(g.deck,vocabulary.items,audio)}));
 const v=await app({session});v.element('memoryTab').click();v.element('memoryResume').click();const positions=g.deck.flatMap((uid,i)=>uid===uids[11]?[i]:[]);await memoryPair(v,...positions);
 assert.equal(v.element('memoryEnd').hidden,false);assert.match(v.element('memoryResult').textContent,/Remíza/);assert.equal(v.element('memoryCollections').children.length,2);assert.equal(v.element('memoryBoard').querySelectorAll('.memory-empty').length,24);
 assert.equal(Object.values(checkpoint(v).game.owners).filter(i=>i===1).length,6);
 v.element('memoryAgain').click();assert.equal(v.element('memoryEnd').hidden,true);assert.equal(Object.keys(checkpoint(v).game.owners).length,0);assert.deepEqual([...new Set(checkpoint(v).game.deck)].sort(),uids.sort());
});
test('memory works without browser storage and does not auto resume from its link',async()=>{
 const v=await memoryView(1,{blocked:true,url:'https://example.test/PythonMF/vocabulary-en/#game=memory-pairs'});
 assert.equal(v.element('memoryBoard').children.length,24);assert.match(v.element('memoryStorageNotice').textContent,/nepodařilo uložit/);assert.equal(v.players.some(p=>p.played),false);
});
test('memory keeps a legacy32-card checkpoint until an explicitly confirmed new24-card game',async()=>{
 const extras=vocabulary.items.filter(i=>model.isActive(i)&&!memoryPool.some(p=>p.uid===i.uid)).slice(0,4);
 const old={deck:[...memoryPool,...extras].flatMap(i=>[i.uid,i.uid]),players:['Eva','Petr'],owners:{},active:0,turns:0};
 const raw=JSON.stringify({version:1,filters:{learner:'all',hard:false,topics:[],recentCount:0},game:old,source:memory.signature(old.deck,vocabulary.items,audio)}),session=storage();session.setItem(memory.KEY,raw);
 assert.equal(old.deck.length,32);assert.equal(memory.restore(JSON.parse(raw),vocabulary.items,audio,quizCatalog),null);
 const v=await app({session});v.element('memoryTab').click();assert.equal(v.element('memoryResume').hidden,true);assert.match(v.element('memoryPoolNotice').textContent,/Starší partie/);assert.equal(session.getItem(memory.KEY),raw);
 v.win.confirm=()=>false;v.element('memoryStart').click();assert.equal(session.getItem(memory.KEY),raw);
 v.win.confirm=()=>true;v.element('memoryStart').click();assert.equal(checkpoint(v).game.deck.length,24);assert.equal(v.element('memoryBoard').children.length,24);
});

function memoryPositions(g,uid){return g.deck.flatMap((x,i)=>x===uid?[i]:[]);}
async function memoryAward(v){const g=checkpoint(v).game,[a,b]=memoryPositions(g,g.deck[0]);await memoryHear(v,a);await memoryHear(v,b);v.advance(1000);await sleep(0);return vocabulary.items.find(i=>i.uid===g.deck[0]);}
test('memory reward shows the large original image and English label for exactly two seconds with bilingual sound',async()=>{
 const v=await memoryView(),item=await memoryAward(v),dialog=v.element('memoryReward');
 assert.equal(dialog.open,true);assert.equal(dialog.hidden,false);assert.equal(v.element('memoryRewardWord').textContent,item.en);
 assert.equal(v.element('memoryRewardImage').src,new URL('../'+item.image,v.win.location.href).toString());
 assert.equal(activePlayer(v).url,new URL('../'+model.audioRecord(item,audio).cz,v.win.location.href).toString());
 assert.equal(v.players.filter(p=>p.played).length,3);assert.equal(Object.keys(checkpoint(v).game.owners).length,1);
 let prevented=false,stopped=false;dialog.emit('cancel',{preventDefault:()=>{prevented=true;}});dialog.emit('keydown',{key:'Escape',stopPropagation:()=>{stopped=true;}});assert.equal(prevented&&stopped,true);
 const p=activePlayer(v);p.ended=true;p.handlers.ended();await sleep(0);p.ended=true;p.handlers.ended();await sleep(0);v.advance(1999);await sleep(0);assert.equal(dialog.open,true);
 assert.equal(v.element('memoryBoard').querySelector('button').disabled,true);v.advance(1);await sleep(0);
 assert.equal(dialog.open,false);assert.equal(dialog.hidden,true);assert.equal(checkpoint(v).game.active,0);
 assert.equal(v.element('memoryBoard').querySelector('button').disabled,false);assert.equal(v.doc.activeElement,v.element('memoryBoard').querySelector('button'));
});
test('memory reward stays open through a longer English recording',async()=>{
 const v=await memoryView();await memoryAward(v);v.advance(2000);await sleep(0);
 assert.equal(v.element('memoryReward').open,true);assert.equal(v.element('memoryBoard').querySelector('button').disabled,true);
 v.element('memoryBoard').querySelector('button').click();assert.equal(v.players.filter(p=>p.played).length,3);
 const p=activePlayer(v);p.ended=true;p.handlers.ended();await sleep(0);assert.equal(v.element('memoryBoard').querySelector('button').disabled,true);p.ended=true;p.handlers.ended();await sleep(0);assert.equal(v.element('memoryBoard').querySelector('button').disabled,false);assert.equal(checkpoint(v).game.turns,1);
});
test('memory mismatch never opens the large card or adds an extra playback',async()=>{
 const v=await memoryView(),g=checkpoint(v).game;await memoryPair(v,0,g.deck.findIndex(x=>x!==g.deck[0]));
 assert.notEqual(v.element('memoryReward').open,true);assert.equal(v.players.filter(p=>p.played).length,2);assert.equal(checkpoint(v).game.active,1);
});
test('card taps play on click and both outcomes wait for the second card without holding the turn',async()=>{
 for(const matched of [false,true]){
  const v=await memoryView(2,{memoryEffects:true}),g=checkpoint(v).game;
  await memoryHear(v,0);
  const tap=v.players.find(p=>p.url?.includes('/tap.mp3?'));
  assert.equal(tap?.playCount,1);
  const feedback=()=>v.players.find(p=>new RegExp(`memory-sounds/${matched?'match':'miss'}-[1-6]\\.mp3\\?`).test(p.url));
  assert.equal(feedback(),undefined);
  memoryButton(v,g.deck.findIndex((uid,i)=>i!==0&&(uid===g.deck[0])===matched)).click();
  assert.equal(tap.playCount,2);
  const player=activePlayer(v);
  v.advance(2000);await sleep(0);
  assert.equal(feedback(),undefined);
  player.ended=true;player.handlers.ended();await sleep(0);
  assert.equal(feedback(),undefined);
  player.ended=true;player.handlers.ended();await sleep(0);
  assert.equal(feedback()?.playCount,1);
  v.advance(1000);await sleep(0);
  assert.equal(checkpoint(v).game.turns,1);
  assert.equal(Boolean(v.element('memoryReward').open),matched);
 }
});
test('Web Audio tap starts at the gesture and robot speech uses the unlocked context',async()=>{
 const events=[],param={setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}};
 class Context {
  state='suspended';
  currentTime=1;
  resume(){events.push('unlock');this.state='running';return Promise.resolve();}
  createGain(){return {gain:param,connect(){}};}
  createOscillator(){return {frequency:param,connect(){},start(){events.push('tap');},stop(){}};}
  decodeAudioData(bytes){return Promise.resolve(bytes);}
  createBufferSource(){return {connect(){},start(){events.push('voice');},stop(){events.push('stop');}};}
 }
 const sandbox=vm.createContext({URL});
 vm.runInContext(fs.readFileSync(path.join(root,'vocabulary-en/memory-sounds.js'),'utf8'),sandbox);
 const win={AudioContext:Context,location:{href:'https://example.test/vocabulary-en/'},
   fetch:async url=>({ok:true,arrayBuffer:async()=>url})};
 const effects=sandbox.VocabularyMemorySounds.create(win,()=>.99);
 effects.tap();
 assert.deepEqual(events,['unlock','tap']);
 effects.feedback(false);
 await sleep(0);
 assert.deepEqual(events,['unlock','tap','voice']);
 effects.feedback(true);effects.stop();
 await sleep(0);
 assert.deepEqual(events,['unlock','tap','voice','stop']);
});
test('memory interrupted reward closes and preserves the earned pair on reload without replay or double scoring',async()=>{
 const v=await memoryView();await memoryAward(v);const p=activePlayer(v);v.emit('pagehide');assert.equal(p.paused,true);assert.equal(v.element('memoryReward').hidden,true);
 v.advance(5000);await sleep(0);const raw=v.session.getItem(memory.KEY),after=await app({session:v.session,url:v.win.location.href});
 assert.equal(activePlayer(after),undefined);after.element('memoryTab').click();after.element('memoryResume').click();assert.notEqual(after.element('memoryReward').open,true);
 assert.equal(after.element('memoryBoard').querySelectorAll('.memory-empty').length,2);assert.equal(after.session.getItem(memory.KEY),raw);assert.equal(checkpoint(after).game.turns,1);
});
test('memory failed Czech reward sound preserves the pair and unlocks play without starting English',async()=>{
 const v=await memoryView(),item=await memoryAward(v),p=activePlayer(v);p.handlers.error();await sleep(0);v.advance(2000);await sleep(0);
 assert.equal(v.element('memoryReward').hidden,true);assert.equal(Object.keys(checkpoint(v).game.owners).length,1);assert.equal(checkpoint(v).game.active,0);
 assert.equal(v.element('memoryBoard').querySelector('button').disabled,false);assert.match(v.element('memoryStatus').textContent,/Dodatečný zvuk/);
 assert.equal(p.url,new URL('../'+model.audioRecord(item,audio).cz,v.win.location.href).toString());
});
test('memory plays the final large English card before showing the completed game',async()=>{
 const g=memory.newGame(memoryPool,['Eva']),uids=[...new Set(g.deck)];g.owners=Object.fromEntries(uids.slice(0,11).map(uid=>[uid,0]));g.turns=11;
 const session=storage();session.setItem(memory.KEY,JSON.stringify({version:1,filters:{learner:'all',hard:false,topics:[],recentCount:0},game:g,source:memory.signature(g.deck,vocabulary.items,audio)}));
 const v=await app({session});v.element('memoryTab').click();v.element('memoryResume').click();const [a,b]=memoryPositions(g,uids[11]);await memoryHear(v,a);await memoryHear(v,b);v.advance(1000);await sleep(0);
 assert.equal(v.element('memoryReward').open,true);assert.equal(v.element('memoryEnd').hidden,true);assert.equal(Object.keys(checkpoint(v).game.owners).length,12);
 await memoryFinishReward(v);assert.equal(v.element('memoryEnd').hidden,false);assert.match(v.element('memoryResult').textContent,/všech 12/);assert.equal(v.doc.activeElement,v.element('memoryResult'));
});

test('settings recovers a failed thumbnail from the original without changing learner choices',async()=>{
 const item=vocabulary.items.find(i=>i.en==='love'),view=await app({items:[item]});
 view.element('settingsTab').click();await unlock(view);chooseWord(view,item.uid);
 const saved=view.local.getItem(learners.KEY),picture=view.element('settingsGroups').querySelector('.tile-picture');
 const thumb=picture.querySelector('img');thumb.emit('error');
 const original=picture.querySelector('img');assert.notEqual(original,thumb);
 assert.equal(original.src,new URL('../'+item.image,view.win.location.href).href);
 original.emit('load');thumb.emit('error');
 assert.equal(picture.querySelector('img'),original);assert.equal(view.element('retryLearnerPictures').disabled,true);
 assert.equal(view.element('settingsGroups').querySelector('.learner-word-check').checked,true);
 assert.equal(view.local.getItem(learners.KEY),saved);
});
test('settings retries only failed images with fresh URLs and preserves the unsaved draft and PIN',async()=>{
 const items=['love','trust'].map(en=>vocabulary.items.find(i=>i.en===en)),view=await app({items});
 view.element('settingsTab').click();await unlock(view);chooseWord(view,items[0].uid);
 const saved=view.local.getItem(learners.KEY),pictures=view.element('settingsGroups').querySelectorAll('.tile-picture');
 const good=pictures[1].querySelector('img');good.emit('load');
 pictures[0].querySelector('img').emit('error');const failedOriginal=pictures[0].querySelector('img');failedOriginal.emit('error');
 assert.match(pictures[0].textContent,/nepodařilo načíst/);assert.equal(view.element('retryLearnerPictures').disabled,false);
 view.element('retryLearnerPictures').click();
 const fresh=pictures[0].querySelector('img');assert.ok(new URL(fresh.src).searchParams.has('vocab-image-retry'));
 assert.equal(pictures[1].querySelector('img'),good);failedOriginal.emit('error');assert.equal(pictures[0].querySelector('img'),fresh);
 fresh.emit('load');assert.equal(view.element('retryLearnerPictures').disabled,true);
 assert.equal(view.local.getItem(learners.KEY),saved);
 view.element('saveLearner').click();const profile=JSON.parse(view.local.getItem(learners.KEY)).profiles.A;
 assert.deepEqual(profile.selected,[items[0].uid]);assert.ok(profile.pin);
});
test('settings stops after a single source failure and ignores callbacks from a closed or filtered editor',async()=>{
 const item={...sample[0],thumbnail:sample[0].image},view=await app({items:[item]});
 view.element('settingsTab').click();await unlock(view);
 const picture=view.element('settingsGroups').querySelector('.tile-picture'),image=picture.querySelector('img');
 image.emit('error');assert.equal(picture.querySelector('img'),null);
 assert.equal(view.element('retryLearnerPictures').disabled,false);
 view.element('settingsSearch').value='no such word';view.element('settingsSearch').emit('input');
 image.emit('error');assert.equal(view.element('retryLearnerPictures').disabled,true);
 view.element('cancelLearner').click();image.emit('error');
 assert.equal(view.state.view,'gallery');assert.equal(view.local.getItem(learners.KEY),null);
});

async function answeredQuiz(wrong=false){
 const view=await app({items:quizItems});view.element('quizTab').click();view.element('quizStart').click();
 await loadQuizPictures(view);const target=quizTarget(view),prompt=activePlayer(view);
 prompt.handlers.ended();await until(()=>quizButtons(view).every(b=>!b.disabled));
 quizButtons(view).find(b=>(b.dataset.uid===target.uid)!==wrong).click();
 return {view,target,prompt};
}
function wordUrl(view,item,language){return new URL('../'+audio.items[String(item.id)][language],view.win.location.href).href;}
test('quiz feedback reads the correct Czech meaning then English after either answer; initial prompt is English',async()=>{
 for(const wrong of [false,true]){
  const {view,target,prompt}=await answeredQuiz(wrong);assert.equal(prompt.url,wordUrl(view,target,'en'));
  const czech=activePlayer(view);assert.equal(czech.url,wordUrl(view,target,'cz'));
  czech.handlers.ended();await until(()=>activePlayer(view));
  const english=activePlayer(view);assert.equal(english.url,wordUrl(view,target,'en'));
  english.handlers.ended();await new Promise(r=>setTimeout(r,0));assert.equal(activePlayer(view),undefined);
  assert.equal(quizButtons(view).filter(b=>b.classList.contains('is-correct')).length,1);
 }
});
test('quiz feedback replay restarts Czech then English and a late ended callback cannot add another word',async()=>{
 const {view,target}=await answeredQuiz();const old=activePlayer(view),late=old.handlers.ended;
 view.element('quizReplay').click();const restarted=activePlayer(view);assert.equal(restarted.url,wordUrl(view,target,'cz'));
 const before=restarted.playCount;late();await new Promise(r=>setTimeout(r,0));assert.equal(activePlayer(view),restarted);assert.equal(restarted.playCount,before);
 restarted.handlers.ended();await until(()=>activePlayer(view)?.url===wordUrl(view,target,'en'));
 assert.equal(view.element('quizPosition').textContent,'Slovíčko 1 z 4');
});
test('leaving or advancing during Czech feedback prevents the final English from playing later',async()=>{
 for(const action of ['quizBack','quizChange','quizNext']){
  const {view}=await answeredQuiz();const czech=activePlayer(view),late=czech.handlers.ended;
  const plays=view.players.reduce((n,p)=>n+p.playCount,0);view.element(action).click();late();await new Promise(r=>setTimeout(r,0));
  assert.equal(view.players.reduce((n,p)=>n+p.playCount,0),plays);assert.ok(czech.paused);assert.equal(activePlayer(view),undefined);
 }
});
test('failed Czech feedback leaves score and navigation usable and explicit replay repeats both languages',async()=>{
 const {view,target}=await answeredQuiz();activePlayer(view).handlers.error();
 await until(()=>/nepodařilo přehrát/.test(view.element('quizMessage').textContent));
 assert.equal(view.element('quizNext').disabled,false);view.element('quizReplay').click();
 assert.equal(activePlayer(view).url,wordUrl(view,target,'cz'));activePlayer(view).handlers.ended();
 await until(()=>activePlayer(view)?.url===wordUrl(view,target,'en'));
 assert.equal(quizButtons(view).filter(b=>b.classList.contains('is-correct')).length,1);
});

function memoryPersonalTrap(){
 const targets=memoryPool.map(i=>({...i})),decoy={...targets[0],id:9999,uid:'ven-9999',en:'fixture decoy',cz:'testovací význam',image:'assets/fixture-decoy.webp',thumbnail:'assets/fixture-decoy-aaaaaaaaaaaaaaaa.webp',imageMissing:false,imageStem:'fixture-decoy',related:[]};
 const catalog=structuredClone(quizCatalog);targets.forEach((i,n)=>catalog.entries[i.uid]={...catalog.entries[i.uid],en:i.en,cz:i.cz,conflicts:n===0?['trap-a']:n===1?['trap-b']:[]});
 catalog.entries[decoy.uid]={en:decoy.en,cz:decoy.cz,format:'objects',conflicts:['trap-a','trap-b']};
 const items=[...targets],first=model.shuffle(Array.from({length:13},(_,i)=>i),()=>.5)[0];items.splice(first,0,decoy);
 const manifest=structuredClone(audio);manifest.items['9999']={sourceEn:decoy.en,sourceCz:decoy.cz,en:'assets/fixture-en.mp3',cz:'assets/fixture-cz.mp3'};
 return {items,catalog,manifest,targets,decoy};
}
test('memory personal selection finds twelve valid pairs even when deterministic greedy selection gets stuck at eleven',()=>{
 const t=memoryPersonalTrap(),selected=memory.choose(t.items,t.manifest,t.catalog,()=>.5);
 assert.equal(selected.length,12);assert.ok(selected.every(i=>i.uid!==t.decoy.uid));
});
test('memory starts A-D without borrowing outside each profile and never rewrites learner data',async()=>{
 const t=memoryPersonalTrap(),local=storage(),value=learners.empty();
 for(const id of learners.IDS)value.profiles[id].selected=t.items.map(i=>i.uid);
 local.setItem(learners.KEY,JSON.stringify(value));const saved=local.getItem(learners.KEY);
 for(const id of learners.IDS){
  const v=await app({items:t.items,manifest:t.manifest,quizManifest:t.catalog,local});v.element('memoryTab').click();quizFilter(v,'memoryLearner',id);
  assert.equal(v.element('memoryStart').disabled,false);v.element('memoryStart').click();
  assert.equal(v.element('memoryBoard').children.length,24);assert.equal(checkpoint(v).filters.learner,id);
  assert.ok(checkpoint(v).game.deck.every(uid=>value.profiles[id].selected.includes(uid)));
 }
 assert.equal(local.getItem(learners.KEY),saved);
});
test('memory explains an empty local A vocabulary and does not silently replace it with all words',async()=>{
 const v=await app();v.element('memoryTab').click();quizFilter(v,'memoryLearner','A');
 assert.equal(v.element('memoryStart').disabled,true);assert.match(v.element('memoryPoolNotice').textContent,/A.*prohlížeči|prohlížeči.*A/);assert.match(v.element('memoryPoolNotice').textContent,/Nastavení|záloh/);
});
test('memory bilingual flip reads Czech then English and stays locked until both have ended',async()=>{
 const v=await memoryView(),g=checkpoint(v).game,item=vocabulary.items.find(i=>i.uid===g.deck[0]);memoryButton(v,0).click();
 const p=activePlayer(v);assert.equal(p.url,wordUrl(v,item,'cz'));assert.match(v.element('memoryBoard').querySelector('.memory-replay').getAttribute('aria-label'),/česky a anglicky/);v.advance(2000);p.ended=true;p.handlers.ended();await sleep(0);
 assert.equal(activePlayer(v),p);assert.equal(p.url,wordUrl(v,item,'en'));assert.equal(memoryButton(v,1).disabled,true);
 p.ended=true;p.handlers.ended();await sleep(0);assert.equal(memoryButton(v,1).disabled,false);assert.equal(checkpoint(v).game.turns,0);
});
test('memory bilingual reward reads Czech then English and never awards a pair twice',async()=>{
 const v=await memoryView(),item=await memoryAward(v),p=activePlayer(v);assert.equal(p.url,wordUrl(v,item,'cz'));
 assert.equal(Object.keys(checkpoint(v).game.owners).length,1);p.ended=true;p.handlers.ended();await sleep(0);
 assert.equal(p.url,wordUrl(v,item,'en'));v.advance(2000);await sleep(0);assert.equal(v.element('memoryReward').open,true);assert.equal(v.element('memoryBoard').querySelector('button').disabled,true);
 p.ended=true;p.handlers.ended();await sleep(0);assert.equal(Object.keys(checkpoint(v).game.owners).length,1);assert.equal(v.element('memoryBoard').querySelector('button').disabled,false);
});
test('memory bilingual playback cannot continue in English after leaving during Czech',async()=>{
 const v=await memoryView();memoryButton(v,0).click();const p=activePlayer(v),late=p.handlers.ended,plays=v.players.reduce((n,x)=>n+x.playCount,0);
 v.emit('pagehide');p.ended=true;late();v.advance(10000);await sleep(0);
 assert.equal(v.players.reduce((n,x)=>n+x.playCount,0),plays);assert.equal(checkpoint(v).game.turns,0);
});

test('memory English audio failure offers explicit retry from Czech without counting the turn twice',async()=>{
 const v=await memoryView(),g=checkpoint(v).game,item=vocabulary.items.find(i=>i.uid===g.deck[0]);memoryButton(v,0).click();const first=activePlayer(v);
 first.ended=true;first.handlers.ended();await sleep(0);assert.equal(first.url,wordUrl(v,item,'en'));first.handlers.error();v.advance(2000);await sleep(0);
 assert.equal(v.element('memoryRetry').hidden,false);v.element('memoryRetry').click();const retry=activePlayer(v);assert.notEqual(retry,first);assert.equal(retry.url,wordUrl(v,item,'cz'));
 retry.ended=true;retry.handlers.ended();await sleep(0);retry.ended=true;retry.handlers.ended();v.advance(2000);await sleep(0);
 assert.equal(checkpoint(v).game.turns,0);assert.equal(Object.keys(checkpoint(v).game.owners).length,0);assert.equal(memoryButton(v,1).disabled,false);
});
test('memory finished collection replays Czech then English without changing the completed score',async()=>{
 const g=memory.newGame(memoryPool,['Eva']),uids=[...new Set(g.deck)];g.owners=Object.fromEntries(uids.slice(0,11).map(uid=>[uid,0]));g.turns=11;
 const session=storage();session.setItem(memory.KEY,JSON.stringify({version:1,filters:{learner:'all',hard:false,topics:[],recentCount:0},game:g,source:memory.signature(g.deck,vocabulary.items,audio)}));
 const v=await app({session});v.element('memoryTab').click();v.element('memoryResume').click();await memoryPair(v,...g.deck.flatMap((uid,i)=>uid===uids[11]?[i]:[]));
 const button=v.element('memoryCollections').querySelector('button'),item=vocabulary.items.find(i=>button.textContent===`${i.en} · ${i.cz}`),saved=checkpoint(v);
 button.click();const player=activePlayer(v);assert.equal(player.url,wordUrl(v,item,'cz'));player.ended=true;player.handlers.ended();await sleep(0);assert.equal(player.url,wordUrl(v,item,'en'));
 player.ended=true;player.handlers.ended();await sleep(0);assert.deepEqual(checkpoint(v),saved);
});

function animalAudio(view) {
  const starts=[], requests=[];
  view.win.fetch=async url=>{
    assert.equal(url.origin,"https://example.test");
    requests.push(url.pathname);
    return {ok:true,arrayBuffer:async()=>url.pathname};
  };
  view.win.AudioContext=class {
    currentTime=1;
    resume(){return Promise.resolve();}
    async decodeAudioData(url){return {duration:1,url};}
    createBufferSource(){return {connect(){},disconnect(){},stop(){this.stopped=true;},
      start(time){this.time=time;starts.push(this);}};}
  };
  return {starts,requests};
}
test('Zvířátka have a local picture, Czech speech, distinct question and credited real sound',()=>{
  const all=animalData.groups.flatMap(group=>group.cards);
  const known=vocabulary.items.filter(item=>item.active&&item.topicIds.includes('topic-06')&&!['ven-0003','ven-0290'].includes(item.uid));
  assert.deepEqual(all.map(c=>c.uid).sort(),known.map(i=>i.uid).sort());
  assert.deepEqual(animalData.groups[0].cards.map(c=>c.cz),['pes','kočka','kráva','ovce','kachna','kůň']);
  assert.ok(animalData.groups.every(g=>g.cards.length>0&&g.cards.length<=6));
  for (const entry of all) {
    const item=known.find(i=>i.uid===entry.uid);
    assert.equal(entry.cz,item.cz);
    assert.ok(entry.author&&entry.license&&entry.title&&entry.url.startsWith('https://'));
    if(entry.license.startsWith("CC"))assert.match(entry.licenseUrl,/^https:\/\/creativecommons.org\//);
    for(const file of [item.image,model.audioRecord(item,audio).cz,...['ask','call'].map(part=>'vocabulary-en/animal-sounds/'+item.uid+'-'+part+'.mp3')])
      assert.ok(fs.statSync(path.join(root,file)).size>1000,file);
  }
});
test('Zvířátka schedule two Czech names, a question and a two-second turn before the call',async()=>{
  const view=await app({url:"https://example.test/PythonMF/vocabulary-en/#game=animals"});
  const {starts,requests}=animalAudio(view),cards=view.element("animalCards");
  await until(()=>cards.children.length===6);
  assert.equal(starts.length,0);
  assert.equal(view.state.view,'animals');
  assert.equal(cards.children[0].textContent,'pes');
  cards.children[0].click();
  await until(()=>starts.length===4);
  assert.equal(requests.length,3);
  assert.equal(starts[0].buffer.url,'/PythonMF/'+audio.items['27'].cz);
  assert.equal(starts[1].buffer,starts[0].buffer);
  assert.match(starts[2].buffer.url,/ven-0027-ask\.mp3$/);
  assert.match(starts[3].buffer.url,/ven-0027-call\.mp3$/);
  assert.ok(Math.abs(starts[3].time-starts[2].time-3)<0.001);
  cards.children[1].click();
  assert.ok(starts.every(p=>p.stopped));
  await until(()=>starts.length===8);
  assert.match(starts[7].buffer.url,/ven-0020-call\.mp3$/);
  view.element("animalsNext").click();
  assert.ok(starts.every(p=>p.stopped));
  assert.equal(cards.children[0].textContent,'prase');
  view.element("animalsPrev").click();
  cards.children[0].click();
  await until(()=>starts.length===12);
  view.doc.hidden=true;
  view.doc.emit('visibilitychange');
  assert.ok(starts.every(p=>p.stopped));
  assert.ok(view.element("animalsStop").disabled);
});
test('Zvířátka cancel stale downloads and keep prior gallery filters',async()=>{
  const view=await app(), {starts}=animalAudio(view);
  view.state.query="cat";
  view.selectionChanged();
  view.element("animalsTab").click();
  const cards=view.element("animalCards");
  await until(()=>cards.children.length===6);
  cards.children[0].click();
  view.element('galleryTab').click();
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(starts.length,0);
  assert.equal(view.state.view,'gallery');
  assert.equal(view.state.query,'cat');
  view.element("animalsTab").click();
  cards.children[0].click();
  await until(()=>starts.length===4);
  view.win.history.back();
  assert.ok(starts.every(p=>p.stopped));
  assert.equal(view.state.view,'gallery');
});
test('Zvířátka show a recoverable failure and stop on request',async()=>{
  const view=await app(),{starts}=animalAudio(view),normal=view.win.fetch;
  view.element("animalsTab").click();
  const cards=view.element("animalCards");
  await until(()=>cards.children.length===6);
  view.win.fetch=async()=>({ok:false,status:404});
  cards.children[0].click();
  await until(()=>view.element('animalsStatus').textContent.includes('nepodařilo'));
  assert.equal(starts.length,0);
  view.win.fetch=normal;
  cards.children[0].click();
  await until(()=>starts.length===4);
  view.element('animalsStop').click();
  assert.ok(starts.every(p=>p.stopped));
});
