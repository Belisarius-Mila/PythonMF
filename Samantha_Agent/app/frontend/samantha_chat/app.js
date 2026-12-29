(function(root){
  'use strict';
  const KEY='samantha-shared-chat-client';
  const DRAFT_INTERVAL=150,ACTIVE_POLL=400,BACKGROUND_POLL=5000;
  function uuid(crypto){const bytes=new Uint8Array(16);crypto.getRandomValues(bytes);return Array.from(bytes,v=>v.toString(16).padStart(2,'0')).join('');}
  function cached(storage,key){try{const value=JSON.parse(storage.getItem(key)||'null');return value&&typeof value==='object'&&!Array.isArray(value)?value:null;}catch(_){return null;}}
  function librarianStorage(storage,epoch){
    const prefix='librarian:', key=prefix+'epoch';
    if(storage.getItem(key)!==epoch){
      for(let i=storage.length-1;i>=0;i--){
        const name=storage.key(i);
        if(name?.startsWith(prefix))storage.removeItem(name);
      }
      storage.setItem(key,epoch);
    }
    return {getItem:name=>storage.getItem(prefix+name),setItem:(name,value)=>storage.setItem(prefix+name,value),
      removeItem:name=>storage.removeItem(prefix+name)};
  }
  function appendAnswer(doc,node,text,safeSource=root.SamanthaLibrary.safeSource,onSource=null){
    const pattern=/\[([^\]\n]+)\]\((https?:\/\/(?:[^\s<>()[\]]|\([^\s()]*\))+)\)/g;
    let offset=0;
    for(const match of text.matchAll(pattern)){
      const url=safeSource(match[2]);
      if(!url)continue;
      node.appendChild(doc.createTextNode(text.slice(offset,match.index)));
      const link=doc.createElement('a');
      link.href=url;link.target='_blank';link.rel='noopener noreferrer';
      link.textContent=match[1];link.title=url;node.appendChild(link);
      const address=doc.createElement('span');address.className='source-address';
      address.textContent=' ('+url+')';node.appendChild(address);
      if(onSource){const button=doc.createElement('button');button.type='button';button.className='source-save';button.textContent='Uložit do Knihovny';button.onclick=()=>onSource(url);node.appendChild(button);}
      offset=match.index+match[0].length;
    }
    node.appendChild(doc.createTextNode(text.slice(offset)));
  }
  class Client {
    constructor({fetch,storage,tabStorage,crypto,librarianEpoch='',onRestart=()=>{},render=()=>{},setTimer=(fn,delay)=>root.setTimeout(fn,delay),clearTimer=id=>root.clearTimeout(id)}){
      Object.assign(this,{fetch,storage,tabStorage,crypto,librarianEpoch,onRestart,render,setTimer,clearTimer});
      this.editor=tabStorage.getItem('samantha-chat-editor')||uuid(crypto);tabStorage.setItem('samantha-chat-editor',this.editor);
      this.token=storage.getItem(KEY)||'';this.state=null;this.online=false;this.text='';this.dirty=false;this.editVersion=0;this.epoch=0;this.busy=false;this.claiming=false;this.error='';this.chain=Promise.resolve();this.timer=null;this.flushPromise=null;this.claimPromise=null;this.refreshPromise=null;this.focused=false;
      this.pending=cached(tabStorage,'samantha-chat-pending');
      this.recovery=cached(tabStorage,'samantha-chat-draft');
    }
    notify(){this.render(this);}
    async api(payload,path='/api/samantha-chat/state'){
      const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000);
      const surface=this.librarianEpoch?{'X-Samantha-Surface':'librarian'}:{};
      try{
        let response;
        try{response=await this.fetch(payload?'/api/samantha-chat/action':path,payload?{
          method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json',...surface},body:JSON.stringify({...payload,editor_id:this.editor,...(this.token?{client_token:this.token}:{})})
        }:{signal:controller.signal,headers:{'X-Samantha-Client':this.token,'X-Samantha-Editor':this.editor,...surface}});}
        catch(_){const error=new Error('Spojení s Cockpitem není ověřené. Zachovej text a obnov stav původní zprávy.');error.connectionUnknown=true;throw error;}
        const data=await response.json();
        if(this.librarianEpoch&&data.librarian_epoch&&data.librarian_epoch!==this.librarianEpoch){
          this.disconnect();this.onRestart();
          throw new Error('Cockpit byl restartován.');
        }
        if(!response.ok||!data.ok)throw new Error(data.message||'Stav rozhovoru není ověřený.');return data;
      }finally{clearTimeout(timer);}
    }
    apply(data){
      if(data.needs_setup)return;
      if(this.state && data.room_id===this.state.room_id && data.draft.revision<this.state.draft.revision)return;
      this.state=data;this.online=true;
      if(this.pending && this.pending.room_id!==data.room_id)this.pending=null;
      if(!this.dirty)this.text=data.draft.text;
      if(this.recovery && this.recovery.room_id===data.room_id && this.recovery.text===data.draft.text){this.recovery=null;this.tabStorage.removeItem('samantha-chat-draft');}
      if(this.pending && this.pending.room_id===data.room_id && (data.submission?.client_message_id===this.pending.client_message_id||data.messages.some(m=>m.client_message_id===this.pending.client_message_id))){
        this.pending=null;this.tabStorage.removeItem('samantha-chat-pending');
      }
    }
    refresh(){
      if(!this.token){this.notify();return Promise.resolve();}
      if(this.refreshPromise)return this.refreshPromise;
      const epoch=this.epoch;
      const request=(async()=>{
        try{const data=await this.api();if(epoch!==this.epoch||this.busy)return;const wasPending=this.pending;this.apply(data);this.error='';if(wasPending&&!this.pending)this.scheduleDraft();}
        catch(error){if(epoch!==this.epoch||this.busy)return;this.error=error.message;this.online=false;}
        this.notify();
      })();
      this.refreshPromise=request;
      return request.finally(()=>{this.refreshPromise=null;});
    }
    enqueue(fn){
      const work=async()=>{this.busy=true;this.epoch++;this.notify();try{return await fn();}catch(error){this.error=error.message;if(error.connectionUnknown)this.online=false;throw error;}finally{this.busy=false;this.notify();}};
      const promise=this.chain.then(work,work);this.chain=promise.catch(()=>{});return promise;
    }
    async setup(action,name,code){
      const key='samantha-chat-setup-'+action;let request=cached(this.tabStorage,key);
      if(!request||request.name!==name||request.code!==code){request={action,name,request_id:uuid(this.crypto),...(code===undefined?{}:{code})};this.tabStorage.setItem(key,JSON.stringify(request));}
      return this.enqueue(async()=>{const data=await this.api(request);this.token=data.client_token;this.storage.setItem(KEY,this.token);this.tabStorage.removeItem(key);this.apply(data);this.error='';});
    }
    async pair(){return this.enqueue(async()=>{this.apply(await this.api({action:'pair'}));this.error='';});}
    async librarySearch(query){return this.enqueue(async()=>{this.apply(await this.api({action:'library_search',query,expected_library_revision:this.state.library?.revision||0}));this.error='';});}
    async libraryOpen(item_id){return this.enqueue(async()=>{this.apply(await this.api({action:'library_open',item_id,expected_library_revision:this.state.library?.revision||0}));this.error='';});}
    async libraryVisitState(item_id,visit_state,expected_state){return this.enqueue(async()=>{this.apply(await this.api({action:'library_visit_state',item_id,visit_state,expected_state,expected_library_revision:this.state.library?.revision||0}));this.error='';});}
    async savePrepare(url,category,title,text,visit_state){return this.enqueue(async()=>{this.apply(await this.api({action:'library_save_prepare',url,category,title,text,visit_state,expected_save_id:this.state.library_save?.id||''}));this.error='';});}
    async saveConfirm(save_id){return this.enqueue(async()=>{this.apply(await this.api({action:'library_save_confirm',save_id}));this.error='';});}
    async saveVerify(save_id){return this.enqueue(async()=>{this.apply(await this.api({action:'library_save_verify',save_id}));this.error='';});}
    libraryDetail(id,offset=0,digest=''){return this.api(null,'/api/samantha-chat/library/item?'+new URLSearchParams({id,offset:String(offset),sha256:digest}));}
    claim(takeover=true){
      if(this.claimPromise)return this.claimPromise;
      this.claiming=true;
      const request=this.enqueue(async()=>{const data=await this.api({action:'claim',expected_revision:this.state.draft.revision,takeover});this.apply(data);this.error='';});
      this.claimPromise=request;
      return request.finally(()=>{this.claimPromise=null;this.claiming=false;this.notify();});
    }
    canWriteLocally(){return Boolean(this.state&&(this.state.draft.can_edit||this.claiming||(this.focused&&this.state.draft.is_writer)));}
    async keepWriting(){
      const draft=this.state?.draft;
      if(this.focused&&this.online&&!this.busy&&!this.claiming&&draft?.is_writer&&draft.lease_remaining_ms<=90000)await this.claim(false);
    }
    scheduleDraft(){
      if(this.timer!==null||this.flushPromise||this.pending||!this.dirty||!this.canWriteLocally())return;
      this.timer=this.setTimer(()=>{void this.flush().catch(()=>{});},DRAFT_INTERVAL);
    }
    setText(text){
      if(!this.canWriteLocally())return;
      this.text=text;this.dirty=true;this.editVersion++;
      this.recovery={room_id:this.state.room_id,text};this.tabStorage.setItem('samantha-chat-draft',JSON.stringify(this.recovery));
      this.scheduleDraft();this.notify();
    }
    flush(){
      this.clearTimer(this.timer);this.timer=null;
      if(this.flushPromise)return this.flushPromise;
      const token=this.token;
      const request=this.enqueue(async()=>{
        if(!this.dirty||token!==this.token||!this.state)return;
        if(this.pending)throw new Error('Nejprve ověř odeslání původní zprávy; nový text je zachovaný.');
        if(!this.state.draft.can_edit&&this.focused&&this.state.draft.is_writer){
          this.apply(await this.api({action:'claim',expected_revision:this.state.draft.revision,takeover:false}));
          if(token!==this.token)return;
        }
        const version=this.editVersion,text=this.text;
        const data=await this.api({action:'draft',text,expected_revision:this.state.draft.revision});
        if(token!==this.token)return;
        if(version===this.editVersion)this.dirty=false;
        this.apply(data);this.error='';
      });
      this.flushPromise=request;
      return request.then(result=>{this.flushPromise=null;this.scheduleDraft();return result;},error=>{this.flushPromise=null;throw error;});
    }
    async libraryAction(action){
      return this.enqueue(async()=>{
        const fields=action==='librarian_reset'?{room_id:this.state.room_id,expected_revision:this.state.draft.revision}:{};
        this.apply(await this.api({action,...fields}));
        this.error='';
      });
    }
    async send(role='',scope='home'){
      if(!this.pending)await this.flush();
      return this.enqueue(async()=>{
        if(this.dirty&&!this.pending)throw new Error('Nejprve dokonči přenos rozepsaného textu.');
        let request=this.pending;
        if(!request){
          request={action:'send',room_id:this.state.room_id,expected_revision:this.state.draft.revision,client_message_id:this.state.draft.client_message_id};
          if(role)request.role=role;
          if(role==='librarian'&&this.librarianEpoch)request.scope=scope;
          this.tabStorage.setItem('samantha-chat-pending',JSON.stringify(request));this.pending=request;
        }
        if(request.room_id!==this.state.room_id)throw new Error('Předchozí zpráva patří jinému rozhovoru.');
        const {room_id,...payload}=request;void room_id;
        this.apply(await this.api(payload));this.error='';this.scheduleDraft();
      });
    }
    async restore(){const value=this.recovery?.text;if(value===undefined)return;await this.claim();this.setText(value);await this.flush();}
    disconnect(){this.storage.removeItem(KEY);this.epoch++;this.clearTimer(this.timer);this.token='';this.state=null;this.online=false;this.pending=null;this.text='';this.dirty=false;this.error='';this.notify();}
  }
  function attach(doc){
    const el=id=>doc.getElementById(id);let fingerprint='',libraryUI=null,lastSaveId='';
    const librarianEpoch=doc.body?.dataset?.librarianEpoch||'';
    const librarian=Boolean(librarianEpoch);
    const scoped=storage=>librarian?librarianStorage(storage,librarianEpoch):storage;
    if(librarian){
      doc.body.classList.add('librarian-view');
      doc.title='Knihovník · Cockpit';
      el('chatTitle').textContent='Knihovník';
      el('chatQuestionLabel').textContent='Otázka ke knihám a článkům';
      el('chatLibraryHeading').textContent='Výběr knih';
      el('input').rows=2;
      el('input').placeholder='Co si přečíst? Zkus třeba detektivku z naší knihovny…';
      el('create').textContent='Otevřít Knihovníka';
      el('name').value='Knihovník';
    }
    const client=new Client({fetch:root.fetch.bind(root),storage:scoped(root.localStorage),tabStorage:scoped(root.sessionStorage),crypto:root.crypto,
      librarianEpoch,onRestart:()=>root.location.reload(),render(c){
      el('setup').hidden=Boolean(c.token);el('chat').hidden=!c.state;
      el('connection').textContent=c.state?`${c.online?'Připojeno':'Spojení není ověřené'}: ${c.state.name} · ${c.state.client_label}`:c.token?'Obnovuji připojení…':librarian?'Otevři Knihovníka.':'Vyber rozhovor nebo připoj telefon.';
      el('status').textContent=c.error;
      if(librarian){
        el('newLibraryChat').disabled=Boolean(!c.state||c.pending||c.busy||c.state.busy||c.dirty||c.text);
        el('bookScope').disabled=Boolean(c.pending||c.state?.busy);
        el('refresh').hidden=c.online&&!c.error&&c.state?.submission?.status!=='delivery_unknown';
        const job=c.state?.supplement||{};
        el('enrichBooks').disabled=Boolean(c.busy||job.running);
        el('enrichStatus').textContent=!job.inventory?'':(job.running?'Zpracovávám ':'Dokončeno ')+job.done+' z '+job.total+
          ' · Doplněno '+job.found+' · Z mezipaměti '+job.cached+' · Bez výsledku '+(job.done-job.found-job.cached);
      }
      el('draftStatus').textContent=!c.state?'':c.dirty?(c.online?'Text se průběžně přenáší na druhé zařízení.':'Text je zachovaný zde; čekám na spojení.'):c.state.draft.text?'Rozepsaný text je uložený pro obě zařízení.':c.state.draft.can_edit?'Můžeš psát nebo diktovat. Text se přenáší automaticky.':'Klepni do otázky a začni psát nebo diktovat.';
      el('disconnect').hidden=!c.token;el('disconnect').disabled=c.busy;
      libraryUI?.render(c);
      if(!c.state)return;
      const save=c.state.library_save||{};
      if(save.id&&save.id!==lastSaveId){lastSaveId=save.id;el('savePanel').open=true;el('saveUrl').value=save.url||'';el('saveTitle').value=save.title||'';el('saveText').value=save.text||'';el('saveCategory').value=save.category||'other';el('saveVisit').value=save.visit_state||'unknown';el('saveVisitLabel').hidden=save.category!=='travel_places';}
      el('savePrepare').disabled=c.busy||!c.online||['saving','unknown'].includes(save.state);
      const sameSave=save.state==='draft'&&el('saveUrl').value.trim()===(save.url||'')&&el('saveCategory').value===save.category&&
        el('saveText').value===(save.text||'')&&el('saveTitle').value===(save.title||'')&&
        (save.category!=='travel_places'||el('saveVisit').value===(save.visit_state||'unknown'));
      el('savePreview').hidden=save.state!=='draft';el('saveConfirm').disabled=c.busy||!c.online||!sameSave;
      el('saveDetails').textContent=save.state==='draft'?[{other:'Článek',recipes:'Recept',travel_places:'Místo'}[save.category],save.url||save.title,save.category==='travel_places'?{unknown:'Neurčeno',visited:'Navštíveno',want_to_visit:'Chceme navštívit',tip:'Tip'}[save.visit_state]:null].filter(Boolean).join(' · '):'';
      el('saveDescription').textContent=save.state==='draft'?(save.text?'Po potvrzení se uloží níže uvedený text a případná adresa zdroje.':'Po potvrzení se stáhne stránka a uloží její dostupný text.') : '';
      el('saveTextPreview').textContent=save.state==='draft'?save.text||'':'';
      el('saveStatus').textContent=save.state==='saving'?'Uložení probíhá nebo čeká na ověření.':save.state==='unknown'?'Výsledek není ověřený. Ověř původní uložení.':save.state==='not_saved'?'Stránku se nepodařilo načíst. Nic se neuložilo, můžeš návrh připravit znovu.':save.state==='saved'?`Uloženo: ${save.item?.title||''}`:save.state==='duplicate'?`V Knihovně už je: ${(save.item||save.duplicates?.[0])?.title||''}`:'';
      el('saveVerify').hidden=!['saving','unknown'].includes(save.state);el('saveVerify').disabled=c.busy||!c.online;
      el('saveOpen').hidden=!['saved','duplicate'].includes(save.state);el('saveOpen').disabled=c.busy||!c.online;
      el('pairPanel').hidden=!c.state.host;el('pairCode').textContent=c.state.pair_code||'';
      const draft=c.state.draft;
      el('input').readOnly=!c.canWriteLocally();
      if(el('input').value!==c.text)el('input').value=c.text;
      el('claim').textContent=draft.can_edit?'Klávesnice / diktování':'Převzít psaní zde';el('claim').disabled=c.busy||!c.online;el('send').disabled=c.busy||!c.online||(!c.pending&&(c.state.busy||(!c.text.trim()&&!c.dirty)));
      el('send').textContent=c.pending?'Ověřit odeslání':librarian?'Zeptat se':'Odeslat';
      const status=c.state.submission?.status;
      el('work').textContent=status==='pending'?(c.state.submission.role==='librarian'?'Knihovník hledá a připravuje odpověď…':'Samantha odpovídá…'):status==='delivery_unknown'?'Dokončení předchozí zprávy není ověřené. Obnov stav; novou kopii neodesílej.':status==='not_sent'?'Zpráva nebyla odeslaná. Text je zachovaný; můžeš ji odeslat znovu.':'';
      el('recovery').hidden=!c.recovery||c.recovery.room_id!==c.state.room_id||c.recovery.text===draft.text;
      el('recoveryText').textContent=c.recovery?.text||'';
      const next=JSON.stringify(c.state.messages);
      if(next!==fingerprint){
        const log=el('messages'),bottom=log.scrollHeight-log.scrollTop-log.clientHeight<80;
        const past=librarian?el('pastQuestions'):log;
        const historyWasOpen=librarian&&past.querySelector('details')?.open;
        if(librarian)past.replaceChildren();
        log.replaceChildren();
        const messages=c.state.messages;
        let history=null;
        for(const [index,message] of messages.entries()){
          let output=log;
          if(librarian&&index<messages.length-1){
            if(!history){
              history=doc.createElement('details');history.open=Boolean(historyWasOpen);
              const label=doc.createElement('summary');label.textContent='Předchozí dotazy';history.appendChild(label);
            }
            output=history;
          }
          for(const [kind,title,text] of [['user','Ty',message.user_text],['assistant',librarian?'Knihovník':'Samantha',message.answer]]){
            if(!text)continue;const node=doc.createElement('div');node.className='message '+kind;
            const who=doc.createElement('strong');who.textContent=title;node.appendChild(who);
            if(kind==='assistant')appendAnswer(doc,node,librarian?text.replace(/\*\*([^*]+)\*\*/g,'$1'):text,root.SamanthaLibrary.safeSource,librarian?null:url=>{el('savePanel').open=true;el('saveUrl').value=url;el('saveTitle').value='';el('saveText').value='';client.notify();el('saveUrl').focus();});
            else node.appendChild(doc.createTextNode(text));
            output.appendChild(node);
          }
        }
        if(history)past.appendChild(history);
        fingerprint=next;if(bottom&&!librarian)log.scrollTop=log.scrollHeight;
      }
    }});
    function act(fn){void Promise.resolve().then(fn).catch(error=>{client.error=error.message;client.notify();});}
    if(root.SamanthaLibrary)libraryUI=root.SamanthaLibrary.create(doc,client,act,{librarian});
    el('create').onclick=()=>act(()=>client.setup('create',el('name').value));
    const sendQuestion=()=>client.send(librarian?'librarian':'',librarian?doc.querySelector('input[name=scope]:checked').value:'home');
    if(librarian){
      el('newLibraryChat').onclick=()=>act(async()=>{
        await client.libraryAction('librarian_reset');
        doc.querySelector('input[value=home]').checked=true;
        root.scrollTo(0,0);
      });
      el('enrichBooks').onclick=()=>act(()=>client.libraryAction('librarian_enrich'));
      doc.addEventListener('librarian-question',event=>act(async()=>{
        if(client.pending||client.busy||client.state.busy||client.dirty||client.text)throw Error('Nejdřív dokonči rozepsanou otázku.');
        await client.claim();
        const detail=event.detail;
        const title='„'+detail.title+'“'+(detail.author?' ('+detail.author+')':'');
        client.setText(detail.aboutBook?'O čem je kniha '+title+'? Bez spoilerů.':'Co víš o autorovi knihy '+title+'?');
        await sendQuestion();
      }));
    }
    el('join').onclick=()=>act(()=>client.setup('join','iPhone',el('code').value.trim()));
    el('pair').onclick=()=>act(()=>client.pair());
    for(const id of ['saveUrl','saveTitle','saveText','saveCategory','saveVisit'])el(id).addEventListener('input',()=>{el('saveVisitLabel').hidden=el('saveCategory').value!=='travel_places';client.notify();});
    el('savePrepare').onclick=()=>act(()=>client.savePrepare(el('saveUrl').value.trim(),el('saveCategory').value,el('saveTitle').value,el('saveText').value,el('saveCategory').value==='travel_places'?el('saveVisit').value:'unknown'));
    el('saveConfirm').onclick=()=>act(()=>client.saveConfirm(client.state.library_save.id));
    el('saveVerify').onclick=()=>act(()=>client.saveVerify(client.state.library_save.id));
    el('saveOpen').onclick=()=>act(()=>client.librarySearch((client.state.library_save.item||client.state.library_save.duplicates?.[0]).title));
    function beginWriting(){
      if(!client.state||!client.online)return;
      client.focused=true;
      if(!client.state.draft.can_edit&&!client.claiming){
        // Begin inside the gesture, before focus; iOS must not await HTTP.
        void client.claim().catch(error=>{client.error=error.message;client.notify();});
      }
      el('input').readOnly=false;el('input').focus();
    }
    el('claim').onclick=beginWriting;
    el('input').addEventListener('pointerdown',beginWriting);
    el('input').addEventListener('focus',beginWriting);
    el('input').addEventListener('blur',()=>{client.focused=false;});
    el('input').addEventListener('input',event=>{try{client.setText(event.target.value);}catch(_){client.error='Text se nepodařilo místně zachovat. Nezavírej okno; text můžeš zkopírovat.';client.notify();}});
    el('input').addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key==='Enter'&&!event.isComposing&&!el('send').disabled){event.preventDefault();act(sendQuestion);}});
    el('send').addEventListener('pointerdown',event=>{if(doc.activeElement===el('input'))event.preventDefault();});
    el('send').onclick=()=>act(sendQuestion);el('refresh').onclick=()=>act(()=>client.refresh());
    el('recover').onclick=()=>act(()=>client.restore());el('disconnect').onclick=()=>client.disconnect();
    if(librarian&&!client.token)el('create').onclick();
    client.stopPolling=startPolling(client,doc,root);return client;
  }
  function startPolling(client,doc,browser=root){
    let timer=null,running=false,again=false,stopped=false;
    async function tick(){
      if(stopped)return;
      if(running){again=true;return;}
      running=true;browser.clearTimeout(timer);timer=null;
      try{await client.refresh();if(!doc.hidden)await client.keepWriting();}
      catch(_){/* The client retains errors and drafts; never submit here. */}
      finally{
        running=false;
        if(!stopped)timer=browser.setTimeout(tick,again?0:doc.hidden?BACKGROUND_POLL:client.online?ACTIVE_POLL:2000);
        again=false;
      }
    }
    function kick(){if(!stopped)void tick();}
    doc.addEventListener('visibilitychange',kick);
    browser.addEventListener('online',kick);
    browser.addEventListener('pagehide',()=>{stopped=true;browser.clearTimeout(timer);});
    browser.addEventListener('pageshow',()=>{stopped=false;kick();});
    kick();return ()=>{stopped=true;browser.clearTimeout(timer);};
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={Client,startPolling,attach,appendAnswer,librarianStorage};
  if(root.document)attach(root.document);
})(typeof window==='undefined'?globalThis:window);
