(function(root){
  'use strict';
  const bookCovers=typeof module!=='undefined'&&module.exports?require('../cockpit/book_quick_add.js'):root.SamanthaBookQuick;
  function safeSource(value){try{if(typeof value!=='string'||/[\x00-\x1f]/.test(value))return '';const u=new URL(value);return ['http:','https:'].includes(u.protocol)&&!u.username&&!u.password?u.href:'';}catch(_){return '';}}
  function create(doc,client,act,{librarian=false}={}){
    const el=id=>doc.getElementById(id);let fingerprint='',epoch=0,loaded=null,pending=false,lastRequest=null,requested='',previousQuery;
    el('librarySearch').onclick=()=>act(()=>client.librarySearch(el('libraryQuery').value));
    el('libraryQuery').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();act(()=>client.librarySearch(el('libraryQuery').value));}});
    async function read(id,offset=0,digest=''){
      const ticket=epoch;lastRequest={id,offset,digest};pending=true;el('libraryMore').disabled=true;
      el('libraryReadingStatus').textContent='Načítám uložený text…';
      try{
        const data=await client.libraryDetail(id,offset,digest);if(ticket!==epoch)return;
        if(data.item.id!==id||data.offset!==offset||offset&&data.sha256!==digest)throw Error('Část textu neodpovídá původní položce. Otevři ji znovu.');
        if(offset===0){el('libraryText').textContent=data.text;el('libraryTitle').textContent=data.item.title;el('libraryMeta').textContent=[data.item.content_kind,data.item.book_author,data.item.book_location].filter(Boolean).join(' · ');const url=safeSource(data.item.source_url);el('librarySource').hidden=!url;el('librarySource').href=url;el('libraryVisit').hidden=data.item.category!=='travel_places';if(data.item.category==='travel_places')el('libraryVisitState').value=data.item.visit_state;}
        else el('libraryText').textContent+=data.text;
        loaded=data;el('libraryMore').textContent='Načíst další část uloženého textu';el('libraryMore').hidden=!data.more;
        el('libraryReadingStatus').textContent=!data.item.text_available?'U položky není dostupný uložený text.':`Zobrazeno ${data.next_offset} z ${data.total_chars} znaků uloženého textu.${data.more?' Další část načteš tlačítkem.':' Uložený text je zobrazený celý.'}`;
      }catch(error){if(ticket===epoch){el('libraryReadingStatus').textContent=error.message;el('libraryMore').textContent='Zkusit načtení znovu';el('libraryMore').hidden=false;}}
      finally{if(ticket===epoch){pending=false;el('libraryMore').disabled=false;}}
    }
    el('libraryMore').onclick=()=>{if(!pending&&lastRequest){const r=loaded?{id:loaded.item.id,offset:loaded.next_offset,digest:loaded.sha256}:lastRequest;void read(r.id,r.offset,r.digest);}};
    el('libraryVisitSave').onclick=()=>{if(loaded)act(()=>client.libraryVisitState(loaded.item.id,el('libraryVisitState').value,loaded.item.visit_state));};
    function openItem(id){
      requested=id;
      act(async()=>{
        try{await client.libraryOpen(id);}
        catch(error){el('libraryStatus').textContent=error.message;throw error;}
        finally{if(requested===id)requested='';}
      });
    }
    function scrollInside(target){
      doc.defaultView?.scrollTo(0, Math.max(0, target.getBoundingClientRect().top + doc.defaultView.scrollY - 12));
    }
    function bookCard(item,{title,meta,summary,link,offline=false}){
      const ticket=epoch;
      const ai=item.ai_extra||{},catalog=item.catalog_extra||{};
      const button=(label,action)=>{
        const node=doc.createElement('button');node.type='button';node.textContent=label;node.onclick=action;return node;
      };
      const card=doc.createElement('article');card.className='library-card library-book';
      const details=doc.createElement('details'),head=doc.createElement('summary');
      const localId=item.local_id||item.id;
      const cover=doc.createElement('span');cover.className='library-cover';
      const local=item.image&&localId?{url:'/api/library/attachment?'+new URLSearchParams({
        id:localId,attachment_id:item.image.attachment_id,variant:item.image.variant}),referrerPolicy:'no-referrer'}:null;
      const remote=bookCovers?.coverSources(item.cover_url)||[];
      const sources=[...(local?[local]:[]),...(offline?[]:remote)];
      let extraRead=null;
      function detail(){
        if(!extraRead)extraRead=client.libraryDetail(item.id).catch(error=>{extraRead=null;throw error;});
        return extraRead;
      }
      const credit=doc.createElement('a');credit.hidden=true;credit.target='_blank';credit.rel='noopener noreferrer';
      let onlineCover;
      if(sources.length||item.cached_cover||remote.length){
        const img=doc.createElement('img');img.alt='Obálka';img.width=80;img.height=120;
        function tryCover(){
          const source=sources.shift();
          if(!source){img.hidden=true;cover.textContent='Obálka není dostupná';return;}
          img.onerror=tryCover;
          img.onload=()=>{
            if(img.naturalWidth<=1||img.naturalHeight<=1){tryCover();return;}
            img.onerror=null;img.onload=null;
            if(source.backlink){credit.href=source.backlink;credit.textContent=source.label;credit.hidden=false;}
          };
          img.referrerPolicy=source.referrerPolicy;
          img.src=source.url;
        }
        cover.appendChild(img);
        if(offline&&!local&&!item.cached_cover){
          cover.textContent='Bez místní obálky';
          onlineCover=button('Načíst obálku online',()=>{
            onlineCover.hidden=true;
            cover.replaceChildren(img);
            sources.push(...remote);tryCover();
          });
        }else if(item.cached_cover&&!local){
          detail().then(result=>{
            if(epoch!==ticket)return;
            if(result.cover)sources.unshift({url:'data:image/jpeg;base64,'+result.cover,referrerPolicy:'no-referrer'});
            tryCover();
          }).catch(tryCover);
        }else tryCover();
      }else cover.textContent='Obálka není dostupná';
      const name=doc.createElement('span');name.className='library-book-name';name.textContent=title;
      const info=doc.createElement('span');info.className='library-book-meta';info.textContent=meta.filter(Boolean).join(' · ');
      const label=doc.createElement('span');label.className='library-book-label';label.textContent='Otevřít anotaci';
      head.appendChild(cover);head.appendChild(name);name.appendChild(info);name.appendChild(label);
      details.appendChild(head);
      const description=doc.createElement('p');description.className='library-book-description';
      const extra=catalog.description?catalog.description+' ('+catalog.source+')':ai.summary?'Shrnutí AI · '+ai.summary:'';
      description.textContent=summary||extra||'Anotace není v tomto záznamu k dispozici.';
      let complete=false,reading=false;
      details.addEventListener('toggle',async()=>{
        label.textContent=details.open?'Skrýt anotaci':'Otevřít anotaci';
        if(!details.open||complete||reading||!item.id||!item.text_chars||item.text_chars<=(summary||'').length)return;
        reading=true;
        try{
          let part=await detail(),text=part.text;
          while(part.more&&ticket===epoch){
            const offset=part.next_offset,digest=part.sha256;
            part=await client.libraryDetail(item.id,offset,digest);
            if(part.offset!==offset||part.sha256!==digest||part.next_offset<=offset)throw Error();
            text+=part.text;
          }
          if(ticket!==epoch||part.item.id!==item.id)return;
          description.textContent=text;complete=true;
        }catch(_){description.textContent=(summary||'')+'… Celou anotaci se nepodařilo načíst. Otevři ji znovu.';}
        finally{reading=false;}
      });
      details.appendChild(description);card.appendChild(details);
      if(ai.series||ai.aliases){
        const note=doc.createElement('p');note.textContent='Údaj AI · '+[ai.series,ai.aliases].filter(Boolean).join(' · ');
        details.appendChild(note);
      }
      const actions=doc.createElement('div');actions.className='library-book-actions';
      if(item.id){
        actions.appendChild(button('Detail knihy',()=>{
          const win=doc.defaultView;
          if(win&&win.parent!==win){
            win.parent.postMessage({kind:'librarian-detail',id:item.id},win.location.origin);
          }else openItem(item.id);
        }));
      }
      const author=item.book_author||item.author;
      if(author){
        if(ai.author_note){
          const biography=doc.createElement('p');biography.hidden=true;biography.textContent='O autorovi · AI · '+ai.author_note;
          actions.appendChild(button('O autorovi',()=>{biography.hidden=!biography.hidden;}));actions.appendChild(biography);
        }else actions.appendChild(button('Zeptat se na autora',()=>doc.dispatchEvent(new CustomEvent('librarian-question',{detail:{title:item.title,author}}))));
      }
      if(!summary&&!extra)actions.appendChild(button('Zeptat se na obsah',()=>doc.dispatchEvent(
        new CustomEvent('librarian-question',{detail:{title:item.title,author,aboutBook:true}}))));
      if(onlineCover)actions.appendChild(onlineCover);
      if(actions.children.length)card.appendChild(actions);
      if(link)card.appendChild(link);
      if(catalog.url&&safeSource(catalog.url)){
        const url=doc.createElement('a');url.href=safeSource(catalog.url);url.textContent=catalog.source;url.target='_blank';url.rel='noopener noreferrer';
        card.appendChild(url);
      }
      card.appendChild(credit);
      return card;
    }
    function paginate(results){
      if(!librarian||results.children.length<=3)return;
      const cards=Array.from(results.children);
      let limit=3;
      const more=doc.createElement('button');
      more.type='button';more.className='secondary library-more';
      function show(){
        cards.forEach((card,index)=>{card.hidden=index>=limit;});
        more.hidden=limit>=cards.length;
        more.textContent='Zobrazit další ('+Math.max(0,cards.length-limit)+')';
      }
      more.onclick=()=>{limit+=6;show();};show();results.appendChild(more);
    }
    function renderPublicBooks(view){
      const panel=el('libraryWeb');
      if(!panel)return;
      panel.hidden=!view||view.web_status==='articles'||view.web_status==='disabled';
      const results=el('libraryWebResults');
      results.replaceChildren();
      if(!view)return;
      if(librarian)el('libraryWebTitle').textContent='Na internetu';
      const messages={need_topic:'Napiš téma, autora nebo název knihy.',unavailable:'Veřejné katalogy se nepodařilo načíst.',empty:'Veřejné katalogy nenašly použitelný výsledek.'};
      const catalogLabels={home:'V domácím katalogu',check:'Shoda názvu k ověření',unmatched:'V domácím katalogu bez shody',unknown:'Domácí dostupnost neověřena'};
      el('libraryWebStatus').textContent=messages[view.web_status]||'';
      if(librarian&&view.web_status==='found'&&!view.public_books?.length&&!view.articles?.length)panel.hidden=true;
      for(const row of view.articles||[]){
        if(!safeSource(row.url))continue;
        const card=doc.createElement('article');card.className='library-card';
        const a=doc.createElement('a');a.textContent=row.title;a.href=safeSource(row.url);a.target='_blank';a.rel='noopener noreferrer';
        const p=doc.createElement('p');p.textContent=row.summary;card.appendChild(a);card.appendChild(p);results.appendChild(card);
      }
      for(const book of view.public_books||[]){
        const url=safeSource(book.url);
        if(!url)continue;
        const link=doc.createElement('a');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
        link.textContent=book.source;
        const meta=[book.author,book.year,catalogLabels[book.catalog_status],book.book_location&&'Umístění: '+book.book_location];
        if(librarian){
          results.appendChild(bookCard(book,{title:book.title,meta,summary:book.description,link}));
          continue;
        }
        const card=doc.createElement('article');card.className='library-card';
        const title=doc.createElement('h3');title.textContent=book.title;card.appendChild(title);
        const details=doc.createElement('p');details.textContent=meta.filter(Boolean).join(' · ');card.appendChild(details);
        card.appendChild(link);
        if(book.local_id){
          const button=doc.createElement('button');button.type='button';button.textContent='Otevřít domácí záznam';
          button.onclick=()=>openItem(book.local_id);card.appendChild(button);
        }
        results.appendChild(card);
      }
      paginate(results);
    }
    function render(c){
      const current=c.state?.library||{},submission=c.state?.submission;
      const waiting=librarian&&submission?.status==='pending'&&submission.client_message_id!==current.client_message_id;
      const view=waiting?{}:current,next=JSON.stringify([c.token,c.state?.room_id,view,waiting]);
      el('librarySearch').disabled=!c.online||c.busy||Boolean(c.state?.busy);
      if(next===fingerprint)return;
      const newQuery=librarian&&previousQuery!==undefined&&view.client_message_id&&view.client_message_id!==previousQuery;
      if(c.state)previousQuery=view.client_message_id||'';
      fingerprint=next;epoch++;loaded=null;lastRequest=null;pending=false;el('libraryResults').replaceChildren();
      el('libraryText').textContent='';el('libraryReadingStatus').textContent='';el('libraryReader').hidden=true;el('librarySource').hidden=true;el('libraryMore').hidden=true;el('libraryVisit').hidden=true;
      el('libraryStatus').textContent=waiting?'Načítám nové výsledky…':view.notice||(view.items?`${view.count} výsledků z ${view.catalog_count} položek; zobrazeno ${view.items.length}.`:'Napiš hledanou knihu, autora nebo téma.');
      if(librarian){
        const panel=el('libraryPanel');
        panel.hidden=!view.revision||waiting;
        el('chatLibraryHeading').textContent=view.librarian?.scope==='web'?'Výsledky':'V domácí knihovně'+(view.items?.length?' ('+view.items.length+')':'');
        el('libraryStatus').textContent=view.notice||(!view.items?.length&&view.librarian?.scope!=='web'?'Bez odpovídající domácí položky.':'');
      }
      renderPublicBooks(view.librarian);
      if(!c.state)return;
      if(view.revision)el('libraryPanel').open=true;
      (view.items||[]).forEach((item,index)=>{
        if(librarian&&item.category==='books'){
          const url=safeSource(item.source_url),link=url?doc.createElement('a'):null;
          if(link){link.href=url;link.target='_blank';link.rel='noopener noreferrer';link.textContent='Původní zdroj';}
          el('libraryResults').appendChild(bookCard(item,{title:`[${index+1}] ${item.title}`,
            meta:[item.book_author,item.book_publication_year,(item.genres||[]).slice(0,2).join(', ')||(item.catalog_extra?.genres||[]).slice(0,2).join(', ')||
              (item.ai_extra?.genre&&'Žánr dle AI · '+item.ai_extra.genre),item.book_location||'Umístění nezadáno'],
            summary:item.preview,link,offline:view.librarian?.scope==='home'}));
          return;
        }
        const card=doc.createElement('div');card.className='library-card';
        if(item.image){const img=doc.createElement('img');img.alt='';img.loading='lazy';img.src='/api/library/attachment?'+new URLSearchParams({id:item.id,attachment_id:item.image.attachment_id,variant:item.image.variant});card.appendChild(img);}
        const title=doc.createElement('h3');title.textContent=`[${index+1}] ${item.title}`;card.appendChild(title);
        for(const text of [[item.category_label,item.book_author,item.book_location,item.visit_state_label].filter(Boolean).join(' · '),item.preview]){const p=doc.createElement('p');p.textContent=text;card.appendChild(p);}
        const button=doc.createElement('button');button.type='button';button.textContent='Otevřít';button.onclick=()=>openItem(item.id);card.appendChild(button);el('libraryResults').appendChild(card);
      });
      paginate(el('libraryResults'));
      if(view.selected_id){
        const reader=el('libraryReader');reader.hidden=false;
        if(requested===view.selected_id){
          reader.focus({preventScroll:true});
          if(librarian)scrollInside(reader);else reader.scrollIntoView({block:'start'});
        }
        void read(view.selected_id);
      }
      if(newQuery&&!c.dirty&&doc.defaultView?.scrollY>0)doc.defaultView.scrollTo(0,0);
    }
    return {render};
  }
  const api={create,safeSource};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SamanthaLibrary=api;
})(typeof window==='undefined'?globalThis:window);
