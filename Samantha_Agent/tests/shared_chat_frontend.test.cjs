'use strict';
const assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const {Client}=require('../app/frontend/samantha_chat/app.js');
const base=process.argv[2];
function store(){const data=new Map();return {getItem:k=>data.get(k)||null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)};}
let loseSend=false,holdGet=false,releaseGet=null,sendCalls=0,offline=false;
async function fetcher(path,options={}){
  assert.ok(path.startsWith('/api/librarian/'));
  if(offline)throw new Error('synthetic network outage');
  const action=options.body?JSON.parse(options.body).action:null;
  if(action==='send')sendCalls++;
  const response=await fetch(base+path,{...options,headers:{...options.headers,...(options.method?{Origin:base}:{})}});
  if(action==='send'&&loseSend){loseSend=false;throw new Error('Lost HTTP reply after server acceptance');}
  if(!options.method&&holdGet){holdGet=false;await new Promise(resolve=>{releaseGet=resolve;});}
  return response;
}
function client(storage=store(),tabStorage=store()){
  return new Client({fetch:fetcher,storage,tabStorage,crypto:webcrypto,setTimer:()=>1,clearTimer:()=>{}});
}
(async()=>{
  const host=client(),other=client();
  await host.setup();await other.setup();
  assert.notEqual(other.state.room_id,host.state.room_id);
  await host.claim();host.setText('Knihy o Rakousku');await host.flush();
  const secondTab=client(host.storage);
  await secondTab.refresh();
  assert.equal(secondTab.text,'Knihy o Rakousku');
  await other.refresh();assert.equal(other.text,'');
  await secondTab.claim();secondTab.setText('Opožděný text');
  await host.refresh();await host.claim();host.setText('Knihy o historii');await host.flush();
  await assert.rejects(secondTab.flush());
  assert.equal(secondTab.recovery.text,'Opožděný text');
  await host.send();assert.equal(host.state.messages.length,1);assert.equal(host.state.messages[0].answer,'Hotovo');
  assert.equal(host.state.library.items.length,1);
  const book=host.state.library.items[0];
  await host.libraryOpen(book.id);
  const detail=await host.libraryDetail(book.id);
  assert.equal(detail.item.book_location,'Police B');
  await other.refresh();assert.equal(other.state.messages.length,0);
  await assert.rejects(other.libraryDetail(book.id));
  await host.claim();
  holdGet=true;const stale=host.refresh();
  for(let n=0;n<100&&!releaseGet;n++)await new Promise(resolve=>setTimeout(resolve,5));
  assert.ok(releaseGet,'held state reply must arrive');
  host.setText('Druhá aktuální otázka');await host.flush();releaseGet();await stale;
  assert.equal(host.text,'Druhá aktuální otázka','a late GET must not restore a superseded draft');
  loseSend=true;await assert.rejects(host.send());assert.ok(host.pending);
  const reload=client(host.storage,host.tabStorage);await reload.refresh();
  assert.equal(reload.pending,null);assert.equal(reload.state.messages.length,2);
  assert.equal(sendCalls,2,'reload must only GET, never resend a message');
  offline=true;await reload.refresh();assert.equal(reload.online,false);
  assert.equal(reload.state.messages.length,2,'offline must keep the visible history');
  offline=false;await reload.refresh();assert.equal(reload.online,true);assert.equal(sendCalls,2);
  const before=sendCalls;await reload.claim();reload.setText('Text při nedostupném úložišti');await reload.flush();
  const originalSet=reload.tabStorage.setItem;
  reload.tabStorage.setItem=(key,value)=>{if(key==='pending')throw new Error('storage unavailable');return originalSet(key,value);};
  await assert.rejects(reload.send());assert.equal(reload.pending,null);
  await assert.rejects(reload.send());assert.equal(sendCalls,before,'every submission attempt must store its identity before network send');
  holdGet=true;releaseGet=null;const leaving=reload.refresh();
  for(let n=0;n<100&&!releaseGet;n++)await new Promise(resolve=>setTimeout(resolve,5));
  assert.ok(releaseGet);reload.disconnect();releaseGet();await leaving;
  assert.equal(reload.state,null,'a late GET must not reconnect a deliberately disconnected device');
  assert.equal(reload.token,'');
  console.log('PASS: isolated librarian sessions, catalogue, stale GET, reconnect and lost send reply.');
})().catch(error=>{console.error(error);process.exitCode=1;});
