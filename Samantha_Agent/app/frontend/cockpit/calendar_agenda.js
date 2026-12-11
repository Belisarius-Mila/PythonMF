(() => {
  const panel = document.getElementById("calendarAgenda");
  if (!panel) return;
  const notice = document.getElementById("calendarAgendaStatus"), refreshButton = document.getElementById("calendarAgendaRefresh");
  const events = document.getElementById("calendarAgendaEvents");
  const date = new Intl.DateTimeFormat("cs-CZ", {timeZone:"Europe/Prague",day:"numeric",month:"short",year:"numeric"});
  const time = new Intl.DateTimeFormat("cs-CZ", {timeZone:"Europe/Prague",hour:"2-digit",minute:"2-digit"});
  let state = null, busy = false, generation = 0, pollTimer = null, polls = 0, lastStarted = 0;
  const element = (tag, text, cls) => { const n=document.createElement(tag); if(text!==undefined)n.textContent=text; if(cls)n.className=cls; return n; };
  async function api(payload) {
    const controller = new AbortController(), timer=setTimeout(()=>controller.abort(),10000);
    try {
      const response=await fetch("/api/calendar/agenda", {method:payload?"POST":"GET",cache:"no-store",signal:controller.signal,
        ...(payload?{headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)}:{})});
      const value=await response.json(); if(!response.ok||!value.ok)throw new Error(value.message||"Přehled kalendáře není dostupný."); return value;
    } finally {clearTimeout(timer);}
  }
  function timing(row) {
    if(row.all_day) {
      const first=new Date(row.start_day+"T12:00:00Z"), last=new Date(row.end_day+"T12:00:00Z");last.setUTCDate(last.getUTCDate()-1);
      return date.format(first)+(first.getTime()!==last.getTime()?" – "+date.format(last):"")+" · celý den";
    }
    const a=new Date(row.start), b=new Date(row.end);
    return date.format(a)+" · "+time.format(a)+(row.kind==="task_deadline"?"":"–"+(date.format(a)!==date.format(b)?date.format(b)+" ":"")+time.format(b));
  }
  function row(item) {
    const li=element("li",undefined,"calendar-agenda-row"), text=element("div",undefined,"calendar-agenda-content");
    text.append(element("span",timing(item),"calendar-agenda-time"),element("strong",item.title||"Bez názvu"));
    if(item.kind==="task_deadline"||item.kind==="meeting") {
      text.append(element("small",item.kind==="task_deadline"?"Termín":"Schůzka","calendar-agenda-kind"));
    }
    if(item.overdue) {
      li.className+=" calendar-agenda-overdue";
      text.append(element("span","Po termínu · čeká na potvrzení Splněno","calendar-agenda-pending"));
    }
    li.append(text);
    window.SamanthaCalendarActions?.attach(text,item,{disabled:()=>busy||(!state?.fresh&&!item.overdue),context:()=>state,onChanged:()=>refresh(true)});
    if(item.can_delete&&window.SamanthaCalendarDelete)window.SamanthaCalendarDelete.attach(text,item,{disabled:()=>busy||!state?.fresh,onDeleted:()=>refresh(true)});
    const types=element("details",undefined,"calendar-agenda-type");types.append(element("summary","Typ"));
    const label=element("label","Typ pro tento přehled"), select=element("select");select.setAttribute("aria-label","Typ události "+item.title);
    for(const [value,title] of [["auto","Automaticky"],["task_deadline","Termín"],["meeting","Schůzka"]]) {const option=element("option",title);option.value=value;select.append(option);}
    select.value=item.display_kind;select.dataset.classify=String(item.can_classify);select.disabled=busy||!item.can_classify;
    select.addEventListener("change",()=>setKind(item.key,select.value));label.append(select);types.append(label);
    types.append(element("small","Označení platí pro tento název a čas. Nemění událost v kalendáři."));li.append(types);
    return li;
  }
  function render(value) {
    state=value;
    let message=value.selected_count===0?"Vyber kalendáře v Komunikace → Kalendář.":value.refreshing?"Načítám aktuální kalendáře…":value.fresh?"Nadcházející události na 30 dní a dříve načtené položky čekající na Splněno.":"Přehled není aktuálně ověřený. Zobrazené dřívější údaje mohou být zastaralé.";
    if(value.loaded_at)message+=" Aktualizováno "+date.format(new Date(value.loaded_at))+" v "+time.format(new Date(value.loaded_at))+".";
    if(value.classification_partial)message+=" Část označení typů a splnění se nepodařilo načíst.";
    notice.textContent=message;notice.dataset.fresh=String(value.fresh);panel.setAttribute("aria-busy",String(value.refreshing));
    const items = [...value.deadlines, ...value.meetings].sort((a,b)=>Date.parse(a.start)-Date.parse(b.start));
    if(items.length) {
      const list=element("ul");
      for(const item of items) list.append(row(item));
      events.replaceChildren(list);
    } else {
      const empty=value.fresh?"Žádné nevyřízené ani nadcházející události.":"Zatím nejsou k dispozici aktuální položky.";
      events.replaceChildren(element("p",empty,"calendar-agenda-empty"));
    }
    if(value.refreshing)schedulePoll();
  }
  function error(err) {panel.setAttribute("aria-busy","false");if(state)state={...state,fresh:false};notice.textContent=(err.name==="AbortError"?"Načítání trvá déle. Přehled nyní není ověřený.":err.message)+ (state?.loaded_at?" Poslední načtené údaje zůstávají zobrazené.":"");notice.dataset.fresh="false";controls();}
  function controls() {refreshButton.disabled=busy;for(const select of panel.querySelectorAll("select"))select.disabled=busy||!state?.fresh||state.classification_partial||select.dataset.classify!=="true";window.SamanthaCalendarDelete?.update(panel);window.SamanthaCalendarActions?.update(panel);}
  function schedulePoll() {
    if(pollTimer||polls>=30||document.hidden)return;
    pollTimer=setTimeout(async()=>{
      pollTimer=null;if(document.hidden)return;
      if(busy){schedulePoll();return;}
      const token=generation;polls++;
      try {const value=await api();if(token===generation)render(value);}
      catch(err){if(token===generation)error(err);}
    },1500);
  }
  async function refresh(force=false) {
    if(busy||document.hidden||(!force&&Date.now()-lastStarted<60000))return;
    busy=true;lastStarted=Date.now();polls=0;clearTimeout(pollTimer);pollTimer=null;const token=++generation;controls();
    try {
      const cached=await api();if(token!==generation)return;render(cached);
      if(!cached.refreshing&&cached.selected_count>0&&!document.hidden){const value=await api({action:"refresh"});if(token===generation)render(value);}
    } catch(err){if(token===generation)error(err);}
    finally {if(token===generation){busy=false;controls();}}
  }
  async function setKind(key,kind) {
    if(busy||!state)return;
    busy=true;clearTimeout(pollTimer);pollTimer=null;const token=++generation;controls();
    try {const value=await api({action:"set_kind",key,kind,expected_selection_revision:state.selection_revision,expected_labels_revision:state.labels_revision,confirmed:true});if(token===generation)render(value);}
    catch(err){if(token===generation)error(err);}
    finally {if(token===generation){busy=false;controls();}}
  }
  window.addEventListener("calendarChanged",()=>refresh(true));
  refreshButton.addEventListener("click",()=>refresh(true));
  window.addEventListener("focus",()=>refresh());window.addEventListener("pageshow",()=>refresh());
  document.addEventListener("visibilitychange",()=>{if(document.hidden){clearTimeout(pollTimer);pollTimer=null;}else refresh();});
  setInterval(()=>refresh(),120000);
  refresh(true);
})();
