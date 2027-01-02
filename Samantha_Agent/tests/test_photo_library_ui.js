'use strict';
const assert = require('assert'),fs = require('fs'),vm = require('vm');
const {Selection,canConfirm,shareSupported,periodBounds} = require('../app/frontend/photo_library/app.js');
const s = new Selection(); for (let i=0;i<20;i++) assert(s.toggle(String(i),true)); assert(!s.toggle('21',true));
const frozen = s.snapshot(); s.reset(); assert.equal(frozen.length,20); assert.equal(s.snapshot().length,0);
const epoch = s.epoch; s.reset(); assert(!s.current(epoch));
assert(!canConfirm(null,'a'));assert(!canConfirm({brake:'exact'},'exact '));assert(canConfirm({brake:'exact'},'exact'));
assert(!shareSupported({},[]));assert(!shareSupported({share(){},canShare(){throw Error('no');}},[]));assert(shareSupported({share(){},canShare(){return true;}},[{}]));
assert.deepEqual(periodBounds('01','2000','02','2024'),{start:'2000-01-01',end:'2024-02-29'});
assert.deepEqual(periodBounds('02','2100','02','2100'),{start:'2100-02-01',end:'2100-02-28'});
assert.deepEqual(periodBounds('12','2025','01','2026'),{start:'2025-12-01',end:'2026-01-31'});
for (const values of [['00','2000','01','2026'],['01','26','01','2026'],['01','0000','01','2026'],['03','2026','02','2026']]) assert.throws(()=>periodBounds(...values));
class El {
  constructor(){this.listeners={};this.children=[];this.hidden=false;this.value='';this.disabled=false;this.classList={toggle(){}};}
  addEventListener(k,fn){this.listeners[k]=fn;}setAttribute(){}append(...args){this.children.push(...args);}replaceChildren(...args){this.children=args;}
  showModal(){this.open=true;}close(){this.open=false;if(this.listeners.close)this.listeners.close();}focus(){}scrollIntoView(){}
}
const elements=new Map();const $=id=>{if(!elements.has(id))elements.set(id,new El());return elements.get(id);};
const card={id:'00000000-0000-4000-8000-000000000001',ready:true,can_delete:true,created_at:'2026-11-01',original_ready:false};
const reviewed={id:card.id,version:'a'.repeat(64),created:1700000000,can_delete:true,decision:'undecided'};
let reviewGroups=[{kind:'other',cards:[reviewed]}];
let secondReviewGroups=Array.from({length:16},(_,i)=>({kind:'other',cards:[{...reviewed,id:'new-photo-'+i}]}));
secondReviewGroups[0].cards.push({...reviewed,id:'second-photo-in-first-group'});
let currentSet=1, finishNext, firstUnavailable=0, retryJob=null;
let calls=[],confirmResolve,latestSearch=null,stateJobs=[],jobPhotos=[card],jobStatus='done';const documentListeners={};
let changePreview=false,holdDelete=false,loseReply=false;
const document={getElementById:$,createElement:()=>new El(),addEventListener(k,fn){documentListeners[k]=fn;},hidden:false};
const session=new Map();const context={document,navigator:{},window:{},console,Date,Map,Set,JSON,Promise,Error,setTimeout,URL,
  crypto:{randomUUID:()=> '00000000-0000-4000-8000-000000000099'},setInterval(){},sessionStorage:{getItem:k=>session.get(k)||null,setItem:(k,v)=>session.set(k,v),removeItem:k=>session.delete(k)},
  fetch:async(url,options={})=>{
    const path=url.replace('/api/photos/','');const body=options.body?JSON.parse(options.body):null;calls.push({path,body});
    let value={};
    if(path==='state')value={tray:[card],jobs:stateJobs,latest_search:latestSearch,authorization:'authorized'};
    if(path.startsWith('jobs/'))value={status:jobStatus,photos:jobPhotos,has_more:false,next_offset:jobPhotos.length};
    if(path==='delete-prepare')value={approval_id:'00000000-0000-4000-8000-000000000088',kind:body.kind,photos:[card],brake:'exact'};
    if(path==='review'||path==='review/1'){
      const batch=path==='review/1'?1:currentSet;
      value={job:{id:currentSet===1?'pilot':'second',status:'done',total:1,processed:1},batch,latest_batch:currentSet,
        batch_progress:{total:400,processed:400,unavailable:batch===1?firstUnavailable:0},
        retry_job:batch===1?retryJob:null,retry_active:retryJob?.status==='running',
        left:currentSet===1?null:0,groups:batch===1?JSON.parse(JSON.stringify(reviewGroups)):JSON.parse(JSON.stringify(secondReviewGroups)),
        marked:reviewGroups.flatMap(g=>g.cards).filter(c=>c.decision==='remove')};
    }
    if(path==='review-start'){await new Promise(r=>{finishNext=r;});currentSet=2;}
    if(path==='review-retry'){
      retryJob={id:body.request_id,kind:'review_retry',status:'running',total:2,processed:0,unavailable:0};
      stateJobs=[retryJob];value=retryJob;
    }
    if(path==='review-decision')for (const c of [...reviewGroups,...secondReviewGroups].flatMap(g=>g.cards)) if(body.ids.includes(c.id)) c.decision=body.decision;
    if(path==='review-delete-prepare')value={approval_id:'review-ticket',kind:'icloud',
      photos:body.ids.map((id,i)=>({id,ready:false,review_version:changePreview?'changed':body.versions[i]}))};
    if(path==='review-delete'||path==='delete-confirm'){
      if(loseReply)throw Error('offline');
      if(holdDelete||path==='delete-confirm')await new Promise(r=>{confirmResolve=r;});
    }
    return {ok:true,status:200,json:async()=>value};
  }};
vm.runInNewContext(fs.readFileSync('app/frontend/photo_library/app.js','utf8'),context);
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
  await tick();await tick();assert.equal($('startMonth').value,'01');assert.equal($('startYear').value,'2000');$('trayTab').onclick();
  const checkbox=$('grid').children[0].children[0];checkbox.checked=true;checkbox.listeners.change();
  $('deleteButton').onclick();await tick();await tick();assert($('deleteDialog').open);assert($('confirmDelete').disabled);
  $('confirmation').value='wrong';$('confirmation').oninput();assert($('confirmDelete').disabled);
  let prevented=false;$('deleteDialog').listeners.keydown({key:'Enter',preventDefault(){prevented=true;}});assert(prevented);
  $('cancelDelete').onclick();assert(!calls.some(x=>x.path==='delete-confirm'));
  $('deleteButton').onclick();await tick();await tick();$('confirmation').value='exact';$('confirmation').oninput();assert(!$('confirmDelete').disabled);
  $('confirmDelete').onclick();await tick();assert($('confirmDelete').disabled);const sent=calls.find(x=>x.path==='delete-confirm');assert.equal(sent.body.confirmation,'exact');assert.equal(sent.body.approval_id,'00000000-0000-4000-8000-000000000088');
  confirmResolve();await tick();await tick();assert(!$('deleteDialog').open);
  assert(!calls.some(x=>x.path.includes('whatsapp')));
  // Returning from another app restores the last search, without submitting it again.
  latestSearch={id:'00000000-0000-4000-8000-000000000010',status:'done',query:{query:'fixture',start:'',end:'',offset:0}};
  document.hidden=true;documentListeners.visibilitychange();await tick();
  document.hidden=false;documentListeners.visibilitychange();await tick();await tick();
  assert.equal($('query').value,'fixture');assert.equal($('grid').children.length,1);
  assert(!calls.some(x=>x.path==='search'));assert(!calls.some(x=>/pair|disconnect/.test(x.path)));
  // A finished zero-match search explains what to change rather than showing an initial empty screen.
  jobPhotos=[];stateJobs=[{id:'00000000-0000-4000-8000-000000000099',kind:'search',status:'done'}];
  $('startMonth').value='01';$('startYear').value='2000';$('endMonth').value='02';$('endYear').value='2024';
  $('searchForm').listeners.submit({preventDefault(){}});await tick();await tick();await tick();
  assert.equal($('grid').children.length,0);assert($('empty').textContent.includes('nebyly nalezeny'));
  assert(!$('searchButton').disabled);
  const submitted=calls.find(x=>x.path==='search');assert.equal(submitted.body.start,'2000-01-01');assert.equal(submitted.body.end,'2024-02-29');
  jobStatus='failed';stateJobs[0].status='failed';$('searchForm').listeners.submit({preventDefault(){}});await tick();await tick();await tick();
  assert($('empty').textContent.includes('nedokončilo'));assert(!$('empty').textContent.includes('nebyly nalezeny'));
  const refreshView=async()=>{documentListeners.visibilitychange();await tick();await tick();await tick();};
  const controlButton=()=> $('jobs').children[0].children.find(x=>typeof x.onclick==='function');
  Object.assign(stateJobs[0],{status:'awaiting_start',total:2201,processed:0,remaining:2201,estimated_credits:4,quote:'fixed-quote'});jobStatus='awaiting_start';
  await refreshView();assert(controlButton().textContent.includes('2201'));controlButton().onclick();await tick();await tick();
  assert(calls.some(x=>x.path==='search-control'&&x.body.action==='start'&&x.body.quote==='fixed-quote'));
  stateJobs[0].status='running';jobStatus='running';await refreshView();assert($('searchButton').disabled);controlButton().onclick();await tick();await tick();
  assert(calls.some(x=>x.path==='search-control'&&x.body.action==='stop'));
  stateJobs[0].status='paused';jobStatus='paused';await refreshView();controlButton().onclick();await tick();await tick();
  assert(calls.some(x=>x.path==='search-control'&&x.body.action==='resume'));
  stateJobs[0].status='done';jobStatus='done';jobPhotos=Array.from({length:55},(_,i)=>({...card,id:'image-'+i,reason:'Bílý pták.'}));
  await refreshView();assert.equal($('grid').children.length,50);assert(!$('searchButton').disabled);
  $('reviewTab').onclick(); await tick(); await tick();
  assert(!$('reviewPanel').hidden); assert($('reviewDelete').disabled);
  const reviewItem=$('reviewCards').children[0];
  reviewItem.children[0].onclick();assert($('reviewZoom').open);$('reviewClose').onclick();
  const reviewBox=reviewItem.children[2].children[0];reviewBox.checked=true;reviewBox.onchange();await tick();await tick();
  assert(!$('reviewDelete').disabled);
  const reviewDeletes=()=>calls.filter(x=>x.path==='review-delete');
  assert.equal(reviewDeletes().length,0);
  assert($('reviewDelete').textContent.includes('iCloudu (1)'));
  changePreview=true;
  await $('reviewDelete').onclick();
  assert.equal(reviewDeletes().length,0);
  assert($('reviewDeleteStatus').textContent.includes('změnil'));
  changePreview=false;
  const click=$('reviewDelete').onclick();
  assert($('reviewDelete').disabled);
  await $('reviewDelete').onclick();await click;
  assert(!$('deleteDialog').open);
  assert.deepEqual(calls.find(x=>x.path==='review-delete-prepare').body,{ids:[card.id],versions:[reviewed.version]});
  assert.equal(reviewDeletes().length,1);
  assert.deepEqual(reviewDeletes()[0].body,{request_id:context.crypto.randomUUID(),approval_id:'review-ticket',ids:[card.id],versions:[reviewed.version]});
  $('reviewKeep').onclick();await tick();await tick();assert($('reviewDelete').disabled);
  // Previously saved marks from multiple groups are one queue, including after re-opening.
  const cards=Array.from({length:24},(_,i)=>({...reviewed,id:'marked-'+i,created:i,version:'version-'+i,decision:'remove'}));
  cards[0].delete_status='uncertain';
  cards[23].decision='keep';
  reviewGroups=[{kind:'screens',cards:cards.slice(0,12)},{kind:'other',cards:cards.slice(12)}];
  await $('reviewMarkedMode').onclick();await tick();
  assert(!$('markedPanel').hidden);assert.equal($('reviewMarkedCount').textContent,'23');
  assert.equal($('markedPendingCards').children.length,1);assert.equal($('markedPendingCards').children[0].children.length,2);
  assert.equal($('markedCards').children.length,20);
  $('markedNext').onclick();assert.equal($('markedCards').children.length,2);
  $('markedPrev').onclick();await $('markedCards').children[0].children[2].onclick();await tick();
  assert.equal(cards[1].decision,'keep');assert.equal($('reviewMarkedCount').textContent,'22');
  await $('markedDelete').onclick();await tick();
  const expected=cards.slice(2,22);
  const lastPrepare=calls.filter(x=>x.path==='review-delete-prepare').at(-1).body;
  assert.deepEqual(lastPrepare,{ids:expected.map(c=>c.id),versions:expected.map(c=>c.version)});
  assert(!$('deleteDialog').open);
  assert.deepEqual(reviewDeletes().at(-1).body,{request_id:context.crypto.randomUUID(),approval_id:'review-ticket',...lastPrepare});
  assert.equal(reviewDeletes().length,2);
  $('markedNext').onclick();assert.equal($('markedCards').children.length,1);
  await $('markedDelete').onclick({detail:2});
  assert.equal(reviewDeletes().length,2);
  await $('markedDelete').onclick();await tick();
  assert.deepEqual(calls.filter(x=>x.path==='review-delete-prepare').at(-1).body.ids,[cards[22].id]);
  assert.equal(reviewDeletes().length,3);
  for(const c of cards) c.decision='keep';
  $('reviewGroupsMode').onclick();await $('reviewMarkedMode').onclick();await tick();
  assert($('markedDelete').hidden);assert($('markedPending').hidden);assert($('markedPaging').hidden);
  assert($('markedStatus').textContent.includes('žádné snímky'));
  $('reviewGroupsMode').onclick();
  const quick=$('reviewCards').children.slice(2,4).map(el=>el.children[2].children[0]);
  for(const box of quick){box.checked=true;box.onchange();}
  await tick();await tick();await $('reviewMarkedMode').onclick();await tick();
  assert.equal($('markedCards').children.length,2);
  assert.deepEqual(cards.filter(c=>c.decision==='remove').map(c=>c.id),[cards[2].id,cards[3].id]);
  $('reviewGroupsMode').onclick();$('reviewNext').onclick();
  assert(!$('reviewNextBatch').hidden);assert.equal($('reviewPage').textContent,'Skupina 2 z 2');
  const starting=$('reviewNextBatch').onclick();await $('reviewNextBatch').onclick();
  assert($('reviewNextBatch').disabled);
  assert.deepEqual(calls.filter(c=>c.path==='review-start').map(c=>c.body.after),['pilot']);
  finishNext();await starting;
  assert.equal($('reviewSet').value,'2');assert($('reviewNextBatch').hidden);
  assert($('reviewProgress').textContent.includes('V katalogu už nezbývají další snímky'));
  assert.equal($('reviewMarkedCount').textContent,'2');
  assert.equal($('reviewPage').textContent,'Skupina 1 z 16');

  // After deletion the grouping is rebuilt. The surviving first card can move to the last group.
  const secondBox=$('reviewCards').children[1].children[2].children[0];
  secondBox.checked=true;await secondBox.onchange();
  holdDelete=true;
  const deleting=$('reviewDelete').onclick();await tick();
  assert($('reviewDelete').disabled);
  await $('reviewDelete').onclick();assert.equal(reviewDeletes().length,4);
  const firstCard=secondReviewGroups[0].cards[0];
  secondReviewGroups=[...secondReviewGroups.slice(1),{kind:'other',cards:[firstCard]}];
  stateJobs=[{id:'review-deletion',kind:'delete',status:'done'}];
  confirmResolve();await deleting;holdDelete=false;
  assert.equal($('reviewPage').textContent,'Skupina 1 z 16');
  assert($('reviewCards').children[0].children[0].children[0].src.includes('/new-photo-1/'));
  $('reviewNext').onclick();assert.equal($('reviewPage').textContent,'Skupina 2 z 16');
  $('reviewSet').value='1';await $('reviewSet').onchange();
  assert(calls.some(c=>c.path==='review/1'));assert.equal($('reviewPage').textContent,'Skupina 2 z 2');
  $('reviewSet').value='2';await $('reviewSet').onchange();
  assert.equal($('reviewPage').textContent,'Skupina 2 z 16');
  $('reviewSet').value='1';await $('reviewSet').onchange();
  cards[2].returned=true;
  await $('reviewMarkedMode').onclick();await tick();
  assert(!$('returnedFilter').hidden);
  $('returnedOnly').checked=true;$('returnedOnly').onchange();
  assert.equal($('markedCards').children.length,1);
  loseReply=true;
  await $('markedDelete').onclick();await tick();loseReply=false;
  assert($('reviewDeleteStatus').textContent.includes('Výsledek není jistý'));
  assert.deepEqual(calls.filter(x=>x.path==='review-delete-prepare').at(-1).body.ids,[cards[2].id]);
  assert.equal(reviewDeletes().length,5);
  await refreshView();assert.equal(reviewDeletes().length,5);
  assert(!$('deleteDialog').open);
  cards[2].decision='keep';await $('reviewMarkedMode').onclick();await tick();
  assert($('markedDelete').hidden);assert.equal($('markedCards').children.length,0);
  firstUnavailable=2;
  $('reviewGroupsMode').onclick();
  await $('reviewSet').onchange();
  assert(!$('reviewRetry').hidden);
  assert($('reviewProgress').textContent.includes('Sada 1'));
  await $('reviewRetry').onclick();
  await $('reviewRetry').onclick();
  assert.equal(calls.filter(x=>x.path==='review-retry').length,1);
  assert.equal(calls.find(x=>x.path==='review-retry').body.batch,1);
  assert($('reviewRetry').disabled);
  assert($('reviewProgress').textContent.includes('Načítám znovu 0 z 2'));
  firstUnavailable=0;
  retryJob={...retryJob,status:'done',processed:2};stateJobs=[retryJob];
  await documentListeners.visibilitychange();
  assert($('reviewRetry').hidden);
  assert.equal($('reviewSet').value,'1');
  assert($('reviewProgress').textContent.includes('Doplněné náhledy: 2'));
  console.log('photo_ui_contract_passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
