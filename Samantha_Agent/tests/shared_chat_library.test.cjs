'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {create,safeSource}=require('../app/frontend/samantha_chat/library.js');
const settle=async()=>{for(let n=0;n<20;n++)await Promise.resolve();};
class Element{
 constructor(){this.children=[];this.textContent='';this.hidden=false;this.disabled=false;this.value='';}
 addEventListener(){} appendChild(v){this.children.push(v);} replaceChildren(){this.children=[];}
 set innerHTML(_){throw Error('HTML injection forbidden');}
}
function fixture(read,options){
 const elements=new Map(),doc={getElementById:id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);},createElement:()=>new Element()};
 const client={token:'synthetic-token',online:true,busy:false,state:{room_id:'room',library:{}},libraryDetail:read,librarySearch:async()=>{},libraryOpen:async()=>{}};
 const ui=create(doc,client,fn=>void fn(),options);return {client,ui,el:doc.getElementById};
}
function item(id){return {id,title:'Synthetic '+id,category_label:'Recepty',preview:'<img src=x onerror=alert(1)>',content_kind:'Uložený text',text_available:true,source_url:'https://example.test/source'};}
function page(id,text,offset=0,more=false){return {ok:true,item:item(id),text,offset,next_offset:offset+text.length,total_chars:more?8:offset+text.length,more,sha256:'synthetic-hash'};}
function show(f,id,revision=1){f.client.state.library={revision,items:[item(id)],selected_id:id,count:1,catalog_count:4};f.ui.render(f.client);}
test('late previous item read and disconnect cannot expose the wrong text',async()=>{
 let finish;const f=fixture(async id=>id==='first'?new Promise(r=>finish=r):page(id,'SECOND'));
 show(f,'first');show(f,'second',2);await settle();assert.equal(f.el('libraryText').textContent,'SECOND');
 finish(page('first','OLD'));await settle();assert.equal(f.el('libraryText').textContent,'SECOND');
 assert.equal(f.el('libraryResults').children[0].children[2].textContent,'<img src=x onerror=alert(1)>');
 f.client.token='';f.client.state=null;f.ui.render(f.client);assert.equal(f.el('libraryText').textContent,'');assert.equal(f.el('libraryReader').hidden,true);
});
test('opening a result brings its reader into view without another chat turn',async()=>{
 const f=fixture(async id=>page(id,'ANOTACE'));
 const reader=f.el('libraryReader');
 let focused=false,scrolled=false;
 reader.focus=()=>{focused=true;};
 reader.scrollIntoView=()=>{scrolled=true;};
 f.client.state.library={revision:1,items:[item('book')]};
 f.ui.render(f.client);
 f.client.libraryOpen=async id=>show(f,id,2);
 f.el('libraryResults').children[0].children.at(-1).onclick();
 await settle();
 assert.equal(reader.hidden,false);assert.equal(focused,true);assert.equal(scrolled,true);
 assert.equal(f.el('libraryText').textContent,'ANOTACE');
});
test('librarian book card exposes its image, shelf and annotation without a reader request',()=>{
 const f=fixture(()=>assert.fail('an inline annotation needs no reader request'),{librarian:true});
 f.client.state.library={revision:1,items:[{...item('book'),category:'books',book_location:'Police B',
   cover_url:'https://covers.openlibrary.org/b/isbn/9788071064916-S.jpg?default=false'}]};
 f.ui.render(f.client);
 const details=f.el('libraryResults').children[0].children[0],head=details.children[0];
 const cover=head.children[0].children[0];
 assert.match(cover.src,/cache3\.obalkyknih\.cz/);
 cover.naturalWidth=1;cover.naturalHeight=1;cover.onload();
 assert.match(cover.src,/covers\.openlibrary\.org/);
 cover.naturalWidth=80;cover.naturalHeight=120;cover.onload();
 assert.match(f.el('libraryResults').children[0].children.at(-1).href,/openlibrary\.org\/isbn/);
 assert.match(head.children[1].children[0].textContent,/Police B/);
 assert.equal(details.children[1].textContent,'<img src=x onerror=alert(1)>');
 assert.equal(f.el('libraryReader').hidden,true);
});
test('whole stored text is paged with original digest, including explicit retry after failure',async()=>{
 const requests=[];let fail=true;const f=fixture(async(id,offset,digest)=>{
  requests.push({id,offset,digest});if(fail){fail=false;throw Error('Synthetic offline');}
  return page(id,offset?'EFGH':'ABCD',offset,!offset);
 });
 show(f,'study');await settle();assert.match(f.el('libraryReadingStatus').textContent,/offline/);
 f.el('libraryMore').onclick();await settle();assert.equal(f.el('libraryText').textContent,'ABCD');
 f.el('libraryMore').onclick();await settle();assert.equal(f.el('libraryText').textContent,'ABCDEFGH');
 assert.deepEqual(requests.at(-1),{id:'study',offset:4,digest:'synthetic-hash'});assert.equal(f.el('libraryMore').hidden,true);
 assert.match(f.el('libraryReadingStatus').textContent,/celý/);
});
test('only credential-free HTTP sources can become clickable links',()=>{
 for(const value of ['javascript:alert(1)','data:text/html,hi','file:///private','https://user:secret@example.test','https://example.test/\nprivate'])assert.equal(safeSource(value),'');
 assert.equal(safeSource('https://example.test/source'),'https://example.test/source');
});
test('web answer links show exact addresses while untrusted markup stays text',()=>{
 const {appendAnswer}=require('../app/frontend/samantha_chat/app.js');
 const doc={createElement:tag=>Object.assign(new Element(),{tag}),createTextNode:text=>({text})};
 const node=new Element();
 appendAnswer(doc,node,'Text <img onerror=x> [Zdroj](https://example.test/a_(b)?q=1#part) a [útok](https://user:secret@example.test).',safeSource);
 const links=node.children.filter(c=>c.tag==='a');assert.equal(links.length,1);
 assert.equal(links[0].href,'https://example.test/a_(b)?q=1#part');
 assert.equal(links[0].rel,'noopener noreferrer');assert.equal(links[0].textContent,'Zdroj');
 assert.equal(node.children[0].text,'Text <img onerror=x> ');
 assert.match(node.children.at(-1).text,/user:secret/);
 assert.equal(node.children[2].textContent,' (https://example.test/a_(b)?q=1#part)');
});
test('a source button selects the exact URL without initiating a save',()=>{
 const {appendAnswer}=require('../app/frontend/samantha_chat/app.js');
 const doc={createElement:tag=>Object.assign(new Element(),{tag}),createTextNode:text=>({text})};
 const node=new Element();let selected='';
 appendAnswer(doc,node,'[Zdroj](https://example.test/recept)',safeSource,url=>{selected=url;});
 const button=node.children.find(child=>child.tag==='button');assert.ok(button);
 assert.equal(selected,'');button.onclick();assert.equal(selected,'https://example.test/recept');
});
test('home scope shows three cards before expansion, no online cover request, and the original detail',()=>{
 const f=fixture(()=>assert.fail('no automatic lookup'),{librarian:true});
 const items=Array.from({length:7},(_,i)=>({...item('demo'+i),category:'books',book_author:'A. Autor',
   genres:['detektivní romány'],book_location:'Police B',cover_url:'https://covers.openlibrary.org/b/isbn/9788071064916-S.jpg?default=false'}));
 f.client.state.library={revision:1,items,librarian:{scope:'home',web_status:'disabled',public_books:[]}};
 f.ui.render(f.client);
 const cards=f.el('libraryResults').children;
 assert.equal(cards.length,8);
 assert.equal(cards.filter(card=>!card.hidden&&card.className==='library-card library-book').length,3);
 assert.equal(cards[0].children[0].children[0].children[0].textContent,'Bez místní obálky');
 assert.equal(cards[0].children[1].children[0].textContent,'Detail knihy');
 assert.equal(f.el('libraryWeb').hidden,true);
 cards.at(-1).onclick();
 assert.equal(cards.filter(card=>!card.hidden).length,7);
});
