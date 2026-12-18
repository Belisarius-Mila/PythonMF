'use strict';
const {test}=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const vm=require('node:vm');
function fixture({native=true,nativeText=false,onlyText=false,loseSend=false,losePreview=false,contacts=[],sendPolicy={}}={}){
 const all=[];
 let downloads=false, search=[], groups=[], media=[];
 class Element{
  constructor(tag='button'){this.tag=tag;this.children=[];this.handlers={};this.value='';this.checked=false;this.disabled=false;all.push(this);}
  append(...items){this.children.push(...items);}
  replaceChildren(...items){this.children=[...items];}
  addEventListener(name,fn){this.handlers[name]=fn;}
  removeAttribute(name){delete this[name];}
 }
 const html=fs.readFileSync('app/frontend/personal_connector/page.html','utf8');const ids=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(x=>[x[1],new Element()]));
 const storage=new Map(),posts=[],gets=[];
 const draft={draft_id:'draft-12345678',digest:'a'.repeat(64),state:'prepared',expires_at:Date.now()/1000+300,text:'Synthetic text',recipient:{display_name:'Synthetic Jana',phone:'+12025550123'},attachments:[{name:'synthetic.jpg',file_id:'photo-12345678',size_bytes:64}]};
 const opened=[];
 if(onlyText){draft.attachments=[];draft.text='  Čau 👋\n\nDruhý odstavec\n';}
 const context={window:{location:{assign:url=>opened.push(url)}},document:{getElementById:id=>ids[id],createElement:tag=>new Element(tag),querySelectorAll:selector=>selector==='button'?all.filter(e=>e.tag==='button'):[]},
  sessionStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},crypto:require('node:crypto'),Option:class extends Element{constructor(text,value){super('option');this.textContent=text;this.value=value;}},URL,
  fetch:async(url,options)=>{
   if(options.method==='POST'){
    const body=JSON.parse(options.body);if (!url.endsWith('/preview-photo')) posts.push({url,body});
    if(url.endsWith('/control')&&body.action.endsWith('_downloads'))downloads=body.action==='enable_downloads';
    if(body.action==='wa_check_self')return {ok:true,json:async()=>({self_verified:true,sends_performed:0})};
    if(body.action==='archive_plan')return {ok:true,json:async()=>({alias:body.alias,input:'test.zip',records:2,
      media_records:2,files:1,omitted:1,missing_files:0,bytes:1024,target:'mac',unreferenced:0,ignored:0,ambiguous_times:0,token:'one-use'})};
    if(body.action==='archive_import')return {ok:true,json:async()=>({alias:'Test',added:2,updated:0,unchanged:0})};
    if(body.action==='archive_analyze' && body.media_type==='visual_photo')return {ok:true,json:async()=>({
      indexed:body.after?1:body.limit,cached:1,skipped:0,unavailable:0,attempted:body.after?1:body.limit,
      after:body.after?'':'a'.repeat(32)})};
    if(body.action==='archive_analyze')return {ok:true,json:async()=>({indexed:1,scenes:2,semantic:true,speech:false})};
    if(body.action==='history_diagnostics'){
     const x={first:'2024-09-12T10:46:00+02:00',last:'2024-09-12T10:46:00+02:00',records:1,in_period:0,searchable:1,local:1};
     return {ok:true,json:async()=>({...body,checked_at:x.last,chats:[{alias:'Demo',text:x,raw_text:x,rows:x,media:{video:x}}]})};
    }
    if(body.action==='enable_media_search')media=[body.grant_id];
    if(body.action==='disable_media_search')media=[];
    if(body.action==='list_search_groups')return {ok:true,json:async()=>({groups:[{title:'',members:3,preview:'Test, Example',selection:'synthetic_choice'}]})};
    if(body.action==='enable_group_search')groups=[{group_id:'group_fixture',alias:body.alias}];
    if(body.action==='disable_group_search')groups=[];
    if(url.endsWith('/control')&&['enable_search','disable_search'].includes(body.action))search=body.action==='enable_search'?[body.contact_id]:[];
    if(url.endsWith('/preview-photo')&&losePreview)throw new Error('Synthetic preview unavailable');
    if(url.endsWith('/send')&&loseSend)throw new Error('Synthetic lost reply');
   }else gets.push(url);
   let result={};
   if(url.endsWith('/status'))result={enabled:true,configured:true,folder:'Synthetic',downloads_enabled:downloads};
   if(url.endsWith('/photos'))result={files:[{name:'fixture.jpg',file_id:'fixture'}],count:1,rejected_non_photos:0};
   if(url.endsWith('/whatsapp/state'))result={prepare_available:true,native_sender_ready:native,native_text_ready:nativeText,contacts,send_policy:sendPolicy,search_contacts:search,search_groups:groups,media_search:media};
   if(url.endsWith('/whatsapp/pending'))result={drafts:[draft]};
   if(url.includes('/whatsapp/drafts/'))result=draft;
   if(url.includes('/whatsapp/sends/'))result={recorded:true,state:'unknown',sent:null};
   if(url.endsWith('/confirm'))result={chat_url:'https://wa.me/12025550123'};
   if(url.endsWith('/send'))result={state:'sent',sent:true};
   if(url.endsWith('/preview-photo'))result={mime_type:'image/jpeg',data:'YQ=='};
   return {ok:true,json:async()=>result};
  }};
 vm.runInNewContext(fs.readFileSync('app/frontend/personal_connector/app.js','utf8'),context);
 return {ids,posts,gets,storage,opened,settle:()=>new Promise(r=>setImmediate(r)),async show(){await ids.pendingDrafts.children[0].handlers.click();await this.settle();ids.waReviewed.checked=true;ids.waReviewed.handlers.change();}};
}
test('one-time search grant and revocation without selecting a recipient or preparing a draft',async()=>{
 const f=fixture({contacts:[{alias:'Test',display_name:'Synthetic',phone_hint:'…0123',contact_id:'contact_fixture'}]});
 await f.settle();
 const button=()=>f.ids.searchContacts.children[0].children[0];
 assert.equal(f.posts.length,0);
 assert.match(button().textContent,/Povolit hledání/);
 await button().handlers.click();await f.settle();
 assert.deepEqual(f.posts[0].body,{action:'enable_search',contact_id:'contact_fixture',confirmed:true});
 assert.equal(f.ids.contact.value,'');
 assert.match(button().textContent,/Odebrat/);
 await button().handlers.click();await f.settle();
 assert.deepEqual(f.posts[1].body,{action:'disable_search',contact_id:'contact_fixture',confirmed:true});
 assert.equal(f.posts.length,2);
});
test('Downloads needs an explicit click, then lists only its own files and revokes separately',async()=>{
 const f=fixture();await f.settle();
 assert.equal(f.posts.length,0);assert.equal(f.ids.downloadPhotos.disabled,true);
 await f.ids.enable_downloads.handlers.click();
 assert.deepEqual(f.posts[0].body,{action:'enable_downloads',confirmed:true});
 assert.equal(f.posts.length,1);assert.equal(f.ids.downloadPhotos.disabled,false);
 await f.ids.downloadPhotos.handlers.click();
 assert.deepEqual(f.posts[1].body,{directory_id:'downloads',limit:3});
 assert.equal(f.ids.results.children.length,1);
 await f.ids.disable_downloads.handlers.click();
 assert.equal(f.ids.results.children.length,0);assert.equal(f.ids.downloadPhotos.disabled,true);
 assert.equal(f.ids.photos.disabled,false);
 await f.ids.photos.handlers.click();assert.equal(f.posts[3].body.directory_id,'documents');
});
test('native send remains disabled until physical acceptance and human review',async()=>{
 const f=fixture({native:false});await f.settle();await f.show();assert.equal(f.ids.sendWa.disabled,true);assert.equal(f.posts.length,0);
 const ready=fixture();await ready.settle();await ready.show();assert.equal(ready.ids.sendWa.disabled,false);
 ready.ids.waReviewed.checked=false;ready.ids.waReviewed.handlers.change();assert.equal(ready.ids.sendWa.disabled,true);
});
test('a lost send reply retains original id and recovery only reads its receipt',async()=>{
 const f=fixture({loseSend:true});await f.settle();await f.show();await f.ids.sendWa.handlers.click();await f.settle();
 assert.equal(f.posts.length,1);const original=f.posts[0].body.request_id;
 assert.equal(f.ids.sendWa.disabled,true);assert.ok([...f.storage.values()].some(v=>v.includes(original)));
 await f.ids.recoverWa.handlers.click();await f.settle();assert.equal(f.posts.length,1);
 assert.ok(f.gets.some(url=>url.endsWith('/whatsapp/sends/'+original)));
 assert.match(f.ids.message.textContent,/nepotvrzené|není potvrzené/);
});
test('a missing photo preview blocks sending even with human review checked',async()=>{
 const f=fixture({losePreview:true});await f.settle();await f.show();
 assert.equal(f.ids.sendWa.disabled,true);assert.equal(f.posts.length,0);
 assert.match(f.ids.message.textContent,/preview unavailable/);
});
test('unnamed group requires explicit local selection and alias and never becomes a recipient',async()=>{
 const f=fixture();await f.settle();
 assert.equal(f.posts.length,0);
 await f.ids.loadGroups.handlers.click();
 assert.deepEqual(f.posts[0].body,{action:'list_search_groups'});
 assert.match(f.ids.groupChoice.children[1].textContent,/Bez názvu.*Test, Example/);
 f.ids.groupChoice.value='synthetic_choice';f.ids.groupChoice.handlers.change();
 assert.equal(f.ids.allowGroup.disabled,true);
 f.ids.groupAlias.value='Example';f.ids.groupAlias.handlers.input();
 assert.equal(f.ids.allowGroup.disabled,false);
 await f.ids.allowGroup.handlers.click();
 assert.deepEqual(f.posts[1].body,{action:'enable_group_search',selection:'synthetic_choice',alias:'Example',confirmed:true});
 assert.equal(f.ids.groupPicker.hidden,true);
 assert.equal(f.ids.contact.children.length,1);
 assert.match(f.ids.searchGroups.children[0].textContent,/Example/);
 await f.ids.searchGroups.children[0].children[0].handlers.click();
 assert.deepEqual(f.posts[2].body,{action:'disable_group_search',group_id:'group_fixture',confirmed:true});
 assert.equal(f.ids.searchGroups.children.length,0);
});
test('attachment controls only appear for an authorized chat and can be revoked independently',async()=>{
 const f=fixture({contacts:[{alias:'Test',display_name:'Synthetic',phone_hint:'…0123',contact_id:'contact_fixture'}]});
 await f.settle();
 const controls=()=>f.ids.searchContacts.children[0].children;
 assert.equal(controls().length,1);
 await controls()[0].handlers.click();
 assert.equal(controls().length,2);
 await controls()[1].handlers.click();
 assert.deepEqual(f.posts[1].body,{action:'enable_media_search',grant_id:'contact_fixture',confirmed:true});
 assert.match(controls()[1].textContent,/Vypnout přílohy/);
 await controls()[1].handlers.click();
 assert.deepEqual(f.posts[2].body,{action:'disable_media_search',grant_id:'contact_fixture',confirmed:true});
 assert.match(controls()[0].textContent,/Odebrat přístup/);
});
test('history audit runs on demand, changes of period clear old results',async()=>{
 const f=fixture();
 await f.settle();
 assert.equal(f.posts.length,0);
 f.ids.historyFrom.value='2023-01-01';
 f.ids.historyTo.value='2024-08-31';
 await f.ids.historyCheck.handlers.click(); await f.settle();
 assert.equal(f.posts.length,1);
 assert.equal(JSON.stringify(f.posts[0].body),JSON.stringify({action:'history_diagnostics',from_date:'2023-01-01',to_date:'2024-08-31'}));
 assert.match(f.ids.historyNotice.textContent,/Ověřeno na Macu/);
 assert.equal(f.ids.historyReport.children.length,3);
 f.ids.historyFrom.handlers.change();
 assert.equal(f.ids.historyReport.children.length,0);
});
test('the archive plan is single use and analysis requires a separate explicit choice',async()=>{
 const f=fixture({contacts:[{alias:'Test',display_name:'Synthetic',phone_hint:'…0123',contact_id:'contact_fixture'}]});
 await f.settle();
 const e=f.ids;
 assert.equal(e.archiveSave.disabled,true);
 assert.equal(e.analysisStart.disabled,true);
 await e.searchContacts.children[0].children[0].handlers.click();
 await e.searchContacts.children[0].children[1].handlers.click();
 assert.equal(e.analysisChat.children[1].value,'Test');
 e.archiveChat.value='Test'; e.archiveChat.handlers.change();
 e.archiveOrder.value='dmy';
 await e.archiveSelect.handlers.click();
 assert.equal(e.archiveSave.disabled,true);
 assert.match(e.archiveSummary.textContent,/test.zip/);
 assert.match(e.archiveSummary.textContent,/Přílohy vynechané WhatsAppem 1/);
 assert.match(e.archiveSummary.textContent,/Chybějící pojmenované soubory 0/);
 e.archiveChecked.checked=true; e.archiveChecked.handlers.change();
 assert.equal(e.archiveSave.disabled,false);
 e.archiveMe.value='Test';e.archiveMe.handlers.change();
 assert.equal(e.archiveSave.disabled,true);
 await e.archiveSelect.handlers.click();
 e.archiveChecked.checked=true;e.archiveChecked.handlers.change();
 await e.archiveSave.handlers.click();
 assert.deepEqual(f.posts.at(-1).body,{action:'archive_import',token:'one-use',confirmed:true});
 assert.equal(e.archivePlan.hidden,true);
 assert.equal(e.archiveSave.disabled,true);
 e.analysisChat.value='Test';e.analysisKind.value='video';e.analysisCount.value='1';
 e.analysisChat.handlers.change();
 assert.equal(e.analysisStart.disabled,true);
 e.analysisConfirm.checked=true; e.analysisConfirm.handlers.change();
 assert.equal(e.analysisStart.disabled,false);
 await e.analysisStart.handlers.click();
 assert.deepEqual(f.posts.at(-1).body,{action:'archive_analyze',alias:'Test',media_type:'video',speech:false,confirmed:true});
 assert.equal(e.analysisStart.disabled,true);
 assert.equal(e.analysisConfirm.checked,false);
 assert.equal(f.posts.filter(x=>x.body.action==='archive_analyze').length,1);
});

test('visual indexing requires confirmation, binds each batch and can stop between requests',async()=>{
 const f=fixture({contacts:[{alias:'Test',display_name:'Synthetic',phone_hint:'…0123',contact_id:'contact_fixture'}]});
 await f.settle();
 const e=f.ids;
 await e.searchContacts.children[0].children[0].handlers.click();
 await e.searchContacts.children[0].children[1].handlers.click();
 e.analysisChat.value='Test'; e.analysisKind.value='visual_photo'; e.analysisCount.value='all';
 e.analysisKind.handlers.change();
 const before=f.posts.length;
 await e.analysisStart.handlers.click();
 assert.equal(f.posts.length,before);
 e.analysisConfirm.checked=true; e.analysisConfirm.handlers.change();
 await e.analysisStart.handlers.click();
 assert.equal(f.posts.length,before+2);
 const first={action:'archive_analyze',alias:'Test',media_type:'visual_photo',confirmed:true,limit:20,after:''};
 assert.deepEqual(f.posts[before].body,first);
 assert.deepEqual(f.posts.at(-1).body,{...first,after:'a'.repeat(32)});
 assert.match(e.analysisNotice.textContent,/Nově v indexu 21/);
 assert.equal(e.analysisConfirm.checked,false);
 e.analysisConfirm.checked=true; e.analysisConfirm.handlers.change();
 const run=e.analysisStart.handlers.click();
 e.analysisStop.handlers.click();
 await run;
 assert.equal(f.posts.length,before+3);
 assert.match(e.analysisNotice.textContent,/Zastaveno/);
 e.analysisKind.value='video';e.analysisKind.handlers.change();
 assert.equal(e.analysisAll.disabled,true);
 assert.equal(e.analysisCount.value,'1');
});

test('text approval independent of photo readiness, no photo read, no opening until confirmation',async()=>{
 const blocked=fixture({onlyText:true});await blocked.settle();await blocked.show();
 assert.equal(blocked.ids.sendWa.disabled,true);
 const f=fixture({onlyText:true,native:false,nativeText:true});await f.settle();await f.show();
 assert.equal(f.ids.sendWa.disabled,false);
 assert.equal(f.ids.waBody.textContent,'  Čau 👋\n\nDruhý odstavec\n');
 assert.equal(f.opened.length,0);
 await f.ids.sendWa.handlers.click(); await f.settle();
 assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/send'));
 assert.equal(f.posts[0].body.confirmed,true);
 assert.equal('text' in f.posts[0].body,false);
});
test('manual handoff opens only the reviewed number, never a message URL',async()=>{
 const f=fixture({native:false,onlyText:true});await f.settle();await f.show();
 assert.equal(f.opened.length,0);
 await f.ids.confirmWa.handlers.click();await f.settle();
 assert.deepEqual(f.opened,['whatsapp://send?phone=12025550123']);
 assert.equal(f.posts.length,1);assert.ok(f.posts[0].url.endsWith('/confirm'));
});

test('master switch is opt-in and recipient rules and file grants are separate',async()=>{
 const f=fixture({contacts:[{alias:'Test',display_name:'Test',phone_hint:'…0123',contact_id:'contact_fixture'}]});
 await f.settle();
 assert.equal(f.ids.waMaster.disabled,true);
 f.ids.waMasterCheck.checked=true;f.ids.waMasterCheck.handlers.change();
 await f.ids.waMaster.handlers.click();await f.settle();
 assert.equal(f.posts[0].body.action,'wa_master');assert.equal(f.posts[0].body.enabled,true);
 f.ids.waPermissionTarget.value='contact_fixture';f.ids.waPermissionTarget.handlers.change();
 assert.equal(f.ids.waPermissionMode.value,'manual');
 f.ids.waPermissionMode.value='auto';f.ids.waPermissionMode.handlers.change();
 assert.equal(f.ids.waSavePermission.disabled,true);
 for(const key of ['photo','multiple']){
  const box=f.ids['waScope_'+key];box.checked=true;box.handlers.change();
 }
 await f.ids.waSavePermission.handlers.click();await f.settle();
 assert.deepEqual(f.posts[1].body.allow,['photo','multiple']);
 assert.equal(f.posts[1].body.recipient_id,'contact_fixture');
 f.ids.waFolder.value='documents';f.ids.waFolder_document.checked=true;
 await f.ids.waSaveFolder.handlers.click();await f.settle();
 assert.equal(f.posts[2].body.action,'wa_directory');
 assert.deepEqual(f.posts[2].body.allow,['document']);
 assert.ok(f.posts.every(p=>p.url.endsWith('/control')&&p.body.confirmed===true&&p.body.request_id));
});

test('ChatGPT is a separate opt-in source with no automatic recipient grant',async()=>{
 const f=fixture();await f.settle();
 assert.equal(f.ids.waImports.hidden,true);
 f.ids.waFolder.value='chatgpt';f.ids.waFolder.handlers.change();
 assert.equal(f.ids.waImports.hidden,false);
 assert.equal(f.ids.waFolder_photo.checked,false);
 f.ids.waFolder_photo.checked=true;
 await f.ids.waSaveFolder.handlers.click();await f.settle();
 assert.equal(f.posts[0].body.action,'wa_directory');
 assert.equal(f.posts[0].body.directory,'chatgpt');
 assert.deepEqual(f.posts[0].body.allow,['photo']);
 f.ids.waFolder.value='documents';f.ids.waFolder.handlers.change();
 assert.equal(f.ids.waImports.hidden,true);
 assert.equal(f.ids.waFolder_photo.checked,false);
});

test('text shortcut requires an explicit save and never leaks choices to a second recipient',async()=>{
 const contacts=['A','B'].map(alias=>({alias,display_name:alias,phone_hint:'…0123',contact_id:'contact_'+alias}));
 const f=fixture({contacts,sendPolicy:{enabled:true,recipients:{contact_A:{mode:'auto',allow:['photo','multiple']}}}});
 await f.settle();
 const row=n=>f.ids.waRecipients.children[n];
 assert.equal(row(0).children[0].children[0].textContent,'Automaticky · fotografie, více příloh');
 assert.equal(row(1).children[0].children[0].textContent,'Ruční potvrzení');
 row(0).children[1].handlers.click();
 assert.equal(f.ids.waScope_photo.checked,true);
 f.ids.waTextOnly.handlers.click();
 assert.equal(f.ids.waScope_text.checked,true);
 assert.equal(f.ids.waScope_photo.checked,false);
 assert.equal(f.ids.waScope_multiple.checked,false);
 row(1).children[1].handlers.click();
 assert.equal(f.ids.waScope_text.checked,false);
 assert.equal(f.ids.waPermissionMode.value,'manual');
 f.ids.waTextOnly.handlers.click();
 assert.equal(f.posts.length,0);
 await f.ids.waSavePermission.handlers.click();await f.settle();
 assert.equal(f.posts.length,1);
 assert.equal(f.posts[0].body.recipient_id,'contact_B');
 assert.deepEqual(f.posts[0].body.allow,['text']);
 assert.equal(f.posts[0].body.mode,'auto');
});
test('own identity check is deliberate, does not send and cannot change a grant',async()=>{
 const f=fixture();await f.settle();
 f.ids.waAddContact.handlers.click();
 assert.equal(f.ids.waPairing.open,true);
 assert.equal(f.posts.length,0);
 await f.ids.waCheckSelf.handlers.click();await f.settle();
 assert.equal(f.posts.length,1);
 assert.deepEqual(f.posts[0].body,{action:'wa_check_self',confirmed:true});
 assert.match(f.ids.waSelfStatus.textContent,/Vlastní chat ověřen/);
 assert.equal(f.opened.length,0);
});
