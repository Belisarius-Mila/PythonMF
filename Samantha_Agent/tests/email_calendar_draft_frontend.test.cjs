const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const nodes={};
let activeElement;
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.listeners={};this.dataset={};this.value='';this.disabled=false;this.hidden=false;this.open=false;this.textContent='';}
 set id(v){this._id=v;nodes[v]=this;}get id(){return this._id;}
 set disabled(value){this._disabled=value;if(value&&activeElement===this)activeElement=null;}
 get disabled(){return this._disabled;}
 focus(){assert(!this.disabled);activeElement=this;}
 append(...children){this.children.push(...children);}replaceChildren(...children){this.children=children;}
 setAttribute(key,value){this[key]=value;}addEventListener(event,fn){this.listeners[event]=fn;}
 showModal(){this.open=true;}close(){this.open=false;}
}
const body=new Element('body'),timers=new Map();let timerId=0,uuid=0,queue=[],requests=[];
const window={};
const scope={window,document:{body,createElement:tag=>new Element(tag)},AbortController,crypto:{randomUUID:()=>`calendar-${++uuid}`},
 setTimeout:(fn,ms)=>{const id=++timerId;timers.set(id,{fn,ms});return id;},clearTimeout:id=>timers.delete(id),
 fetch:async(path,options={})=>{requests.push({path,payload:options.body?JSON.parse(options.body):null});assert(queue.length,'Unexpected request: '+JSON.stringify(requests.at(-1)));let data=queue.shift();if(data instanceof Error)throw data;data=await data;return {ok:data.ok!==false,json:async()=>data};}};
vm.runInNewContext(fs.readFileSync('app/frontend/email_agent/calendar_draft.js','utf8'),scope);
const api=window.SamanthaCalendarDraft,all=root=>[root,...root.children.flatMap(all)],button=text=>all(body).find(n=>n.tag==='button'&&n.textContent===text);
const item={id:'a'.repeat(64),content_digest:'b'.repeat(64),header:{subject:'<img src=x onerror=alert(1)>'}};
const fields={kind:'meeting',title:'Schůzka',date:'2026-11-11',start_time:'10:00',end_date:'2026-11-11',end_time:'12:30',duration_minutes:'150',time_zone:'Europe/Prague',location:'Praha',join_url:'',all_day:false};
const initial={ok:true,job:null,draft:null,write:null,review:null,writer_built:true};
const complete={...initial,job:{status:'completed'},draft:{revision:0,fields,reminders:[1440,60],issues:[]}};
const reviewed={...complete,review:{fingerprint:'fingerprint-1',valid:true,conflicts:[],target:{title:'Osobní'}}};
const tick=()=>new Promise(resolve=>setImmediate(resolve));
async function timer(ms){const pair=[...timers].find(([,t])=>t.ms===ms);assert(pair,'Missing timer '+ms);timers.delete(pair[0]);await pair[1].fn();}
function input(key,value,type='input'){const n=nodes['calendarDraft_'+key];n.value=value;n.listeners[type]({type,target:n});}
(async()=>{
 // One source click prepares automatically; polling is GET-only, and no repeated model attempt.
 queue.push(initial,{...initial,job:{status:'queued'}});await api.open(item);
 assert(api.isOpen());assert.equal(requests.length,2);assert.equal(requests[1].payload.action,'prepare');assert.equal(requests[1].payload.expected_content_digest,item.content_digest);
 assert.equal(all(body).filter(n=>n.tag==='input'||n.tag==='select').length,5);
 assert(!all(body).some(n=>n.tag==='blockquote'||n.tag==='img'||n.tag==='script'||n.type==='checkbox'));
 for(const old of ['Připravit návrh modelem','Uložit návrh','Potvrdit návrh'])assert(!button(old));
 queue.push(complete,reviewed);await timer(1000);
 assert.equal(nodes.calendarDraft_date.value,'2026-11-11');assert.equal(nodes.calendarDraft_date.type,'date');
 assert.equal(nodes.calendarDraft_time.value,'10:00');assert.equal(nodes.calendarDraft_time.type,'time');
 assert(!nodes.calendarDraft_time.disabled);assert.equal(nodes.calendarDraft_title.value,'Schůzka');
 assert(all(body).some(n=>n.textContent.includes('Konec 12:30')));assert(!button('Zapsat do kalendáře').disabled);
 // Pauses during typing keep the active input, and only Submit saves and checks the edited revision.
 const callsBeforeTyping=requests.length;
 const title=nodes.calendarDraft_title;
 title.focus();
 for(const value of ['M','Moje','Moje schůzka']) {
  input('title',value);
  if ([...timers.values()].some(t=>t.ms===600)) await timer(600);
  assert.equal(activeElement,title);
  assert.equal(title.value,value);
  assert.equal(requests.length,callsBeforeTyping);
 }
 input('location','');
 input('date','2026-11-12');
 const time=nodes.calendarDraft_time;
 time.focus();
 for(const type of ['input','change']) {
  input('time','11:20',type);
  if ([...timers.values()].some(t=>t.ms===600)) await timer(600);
  assert.equal(activeElement,time);
  assert.equal(requests.length,callsBeforeTyping);
 }
 const edited={...complete,draft:{...complete.draft,revision:1,fields:{...fields,title:'Moje schůzka',location:'',date:'2026-11-12',start_time:'11:20'}}};
 const editedReview={...edited,review:{...reviewed.review,fingerprint:'fingerprint-2'}};
 let resolveWrite;
 queue.push(edited,editedReview,new Promise(resolve=>resolveWrite=resolve));
 const writing=button('Zapsat do kalendáře').listeners.click();await tick();
 const save=requests.find(r=>r.payload?.action==='save_simple').payload;
 assert.deepEqual(save.values,{kind:'meeting',location:'',start:'2026-11-12T11:20',title:'Moje schůzka'});assert.equal(save.expected_revision,0);
 assert.deepEqual(requests.slice(callsBeforeTyping).map(r=>r.payload.action),['save_simple','review','write']);
 assert.equal(requests.at(-2).payload.expected_revision,1);
 assert(button('Zrušit').disabled);button('Zrušit').listeners.click();assert(api.isOpen());assert(nodes.calendarDraft_title.disabled);
 const written={...editedReview,write:{state:'verified',message:'Zapsáno.',event:{operation_id:'synthetic'}}};resolveWrite(written);await writing;
 assert.equal(requests.at(-1).payload.action,'write');assert.equal(requests.at(-1).payload.review_fingerprint,'fingerprint-2');
 const link=all(body).find(n=>n.tag==='a');assert(!link.hidden);assert.equal(link.href,'/calendar/?email='+item.id);assert(button('Zapsat do kalendáře').hidden);
 button('Zavřít').listeners.click();
 // Reopening an untouched legacy card fills defaults through the same source-bound prepare action.
 const legacy={...complete,needs_meeting_defaults:true,draft:{...complete.draft,fields:{...fields,date:'',start_time:''}}};
 queue.push(legacy,complete,reviewed);await api.open(item);
 assert.equal(requests.at(-2).payload.action,'prepare');assert.equal(nodes.calendarDraft_time.value,'10:00');
 button('Zrušit').listeners.click();
 // A previously edited date-only deadline opens with a proposed, editable time.
 const deadline={...complete,draft:{...complete.draft,revision:8,fields:{...fields,kind:'task_deadline',start_time:'09:00'}}};
 const dateOnly={...deadline,needs_meeting_defaults:true,draft:{...deadline.draft,revision:7,fields:{...deadline.draft.fields,all_day:true,start_time:''}}};
 queue.push(dateOnly,deadline,deadline);await api.open(item);
 assert.equal(requests.at(-2).payload.action,'prepare');
 assert.equal(nodes.calendarDraft_time.value,'09:00');assert(!nodes.calendarDraft_time.disabled);
 assert(!all(body).find(n=>n.children.includes(nodes.calendarDraft_time)).hidden);
 button('Zrušit').listeners.click();
 // Reopening a saved event never calls model or writes again.
 const oldCount=requests.filter(r=>r.payload?.action==='prepare').length;
 queue.push(written);await api.open(item);assert.equal(requests.filter(r=>r.payload?.action==='prepare').length,oldCount);button('Zavřít').listeners.click();
 // Conflicts have a short inline notice and explicit primary-button wording.
 const collision={...reviewed,review:{...reviewed.review,conflicts:[{title:'Jiná schůzka'}]}};
 queue.push(complete,collision);await api.open(item);assert(button('Zapsat i přes kolizi'));assert(all(body).some(n=>n.textContent==='Kolize: Jiná schůzka.'));
 queue.push(written);await button('Zapsat i přes kolizi').listeners.click();button('Zavřít').listeners.click();
 // A collision discovered on the first submit after edits requires a separate click.
 queue.push(complete,reviewed);await api.open(item);input('title','Moje schůzka');
 queue.push(edited,{...editedReview,review:{...editedReview.review,conflicts:[{title:'Jiná schůzka'}]}});
 const beforeCollision=requests.length;
 await button('Zapsat do kalendáře').listeners.click();
 assert.deepEqual(requests.slice(beforeCollision).map(r=>r.payload.action),['save_simple','review']);
 assert(button('Zapsat i přes kolizi'));assert.equal(title.value,'Moje schůzka');
 button('Zrušit').listeners.click();
 // A failed model POST cannot be retried by status refresh or reopen.
 queue.push(initial,new Error('Lost model response'));await api.open(item);
 const prepares=requests.filter(r=>r.payload?.action==='prepare').length;
 const unknownModel={...initial,job:{status:'delivery_unknown'}};queue.push(unknownModel);await button('Obnovit stav').listeners.click();
 assert.equal(requests.filter(r=>r.payload?.action==='prepare').length,prepares);button('Zrušit').listeners.click();
 queue.push(unknownModel);await api.open(item);assert.equal(requests.filter(r=>r.payload?.action==='prepare').length,prepares);button('Zrušit').listeners.click();
 // Unknown writes allow only the original write recovery; GET does not initiate any action.
 const uncertain={...reviewed,write:{state:'unknown',message:'Ověř původní zápis'}};
 queue.push(uncertain);await api.open(item);assert(button('Ověřit původní zápis'));assert(nodes.calendarDraft_title.disabled);
 queue.push(written);await button('Ověřit původní zápis').listeners.click();assert.equal(requests.at(-1).payload.action,'write');button('Zavřít').listeners.click();
 // A new helper/OS grant can be requested without losing the old uncertain operation.
 for(const state of [{...uncertain,writer_built:false},{...uncertain,write:{...uncertain.write,needs_authorization:true}}]) {
  queue.push(state);await api.open(item);assert(!button('Povolit zápis na Macu').hidden);
  queue.push(uncertain);await button('Povolit zápis na Macu').listeners.click();
  assert.equal(requests.at(-1).payload.action,'authorize_writer');assert(nodes.calendarDraft_title.disabled);
  queue.push(written);await button('Ověřit původní zápis').listeners.click();
  assert.equal(requests.at(-1).payload.action,'write');button('Zavřít').listeners.click();
 }
 // CAS failure preserves edits, and cancelling leaves unsent changes local.
 queue.push(complete,reviewed);await api.open(item);input('title','Neztratit');
 queue.push({ok:false,message:'Revision conflict'});await button('Zapsat do kalendáře').listeners.click();
 assert.equal(requests.at(-1).payload.action,'save_simple');
 assert.equal(nodes.calendarDraft_title.value,'Neztratit');assert(all(body).some(n=>n.textContent==='Revision conflict'));
 const beforeCancel=requests.length;
 input('location','Pending');button('Zrušit').listeners.click();
 assert(!api.isOpen());assert.equal(requests.length,beforeCancel);assert.equal(timers.size,0);
 assert.equal(queue.length,0);console.log('Simple calendar frontend: PASS');
})().catch(error=>{console.error(error);process.exitCode=1;});
