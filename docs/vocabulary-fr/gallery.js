"use strict";
const M = globalThis.VocabularyFRModel;
const appRoot = document.querySelector("[data-json-url]");
const DATA_URL = appRoot?.dataset.jsonUrl || "../data/vocabulary-fr-v2.json";
const AUDIO_DATA_URL = appRoot?.dataset.audioUrl || "../data/vocabulary-fr-audio.json";
const SENTENCE_AUDIO_URL = "../data/vocabulary-fr-sentence-audio.json";
const QUIZ_DATA_URL = "../data/vocabulary-fr-quiz.json";
const SENTENCE_PICTURES_URL = "../data/vocabulary-fr-sentence-pictures.json";
const sentencePicturesUI=document.getElementById("sentencePictures");
const sentenceImagePreloads=new Map(),failedSentenceImages=new Set();
let sentencePicturesManifest=null,sentencePicturesKey="";
const galleryModeHint=document.getElementById("galleryModeHint");
const ui = Object.fromEntries(["galleryView","studyView","totalCount","totalLabel","searchInput","topicPicker","topicFilters","topicSummary","clearTopicsButton","filterSelect","teachingTypeSelect","groupSelect","sortSelect","sizeButton","partFilters","levelFilters","sourceFilters","continueButton","shuffleButton","resetButton","emptyResetButton","sectionNav","galleryNotice","galleryGroups","emptyState","galleryFooter","backButton","backBottomButton","studyPosition","wordImage","pictureFallback","speakPromptButton","promptLabel","promptText","messageStrip","revealButton","answerCard","answerFr","answerCz","sentenceBox","sentenceFr","sentenceCz","speakAnswerButton","speakCzechButton","audioAvailability","roundStatus","previousButton","nextButton","newRoundButton"].map(id => [id,document.getElementById(id)]));
const defaults = () => ({filter:"all",teachingType:"all",query:"",topics:[],sources:[],parts:[],levels:[],groupBy:"topic",sort:"recommended",labelLanguage:"fr",direction:"czToFr",practice:"words",large:false,learner:"all",onlyLearnerHard:false,personalHard:false,recentCount:0});
const state = {data:null,audioManifest:null,sentenceAudioManifest:null,items:[],...defaults(),galleryMode:"learn",currentItem:null,revealed:false,view:"gallery",sequence:[],index:0,mode:"ordered",lastUid:"",visitId:"",fromGallery:false,anchorOffset:120};
const loopUI=Object.fromEntries(["studyLoopMode","studyLoopGap","studyLoopToggle","studyLoopStop","studyLoopStatus","studyLoopTranslation"].map(id=>[id,document.getElementById(id)]));
// Runtime only: history, reload and bfcache never start sound automatically.
const studyLoop={mode:"words",gap:2000,active:false,running:false,phase:"words",generation:0,cancelWait:null};
let loopAudio=null;
let galleryTranslation=null;
let learnerUI=null,personalUI=null;
let quizUI=null,quizCatalog=null,memoryUI=null,onlineHostingOrigin=null;
const learnerSelect=document.getElementById("learnerSelect"),learnerHardFilter=document.getElementById("learnerHardFilter"),editLearnerHard=document.getElementById("editLearnerHard");
const STORAGE_KEY="vocabulary-fr.navigation.v1", LAST_KEY="vocabulary-fr.last-card.v1";
function context() { return Object.fromEntries(Object.keys(defaults()).map(key => [key,Array.isArray(state[key]) ? [...state[key]] : state[key]])); }
function sanitizeContext(value={}) {
  const result=defaults();
  for(const [key,allowed] of Object.entries({filter:["all"],teachingType:["all","word","interaction","idiom"],groupBy:["topic","part","level","none"],sort:["recommended","fr","cz"],labelLanguage:["fr","cz"],direction:["czToFr","frToCz"],practice:["words","sentences"]})) if(allowed.includes(value[key]))result[key]=value[key];
  const groups=(state.data?.catalog?.groups || []).map(group=>group.id);
  for(const [key,allowed] of Object.entries({topics:groups,sources:[],parts:[...Object.keys(M.posLabels),"expression"],levels:["1","2","3","unclassified"]}))result[key]=Array.isArray(value[key]) ? [...new Set(value[key].filter(v=>allowed.includes(String(v))).map(String))].slice(0,50) : [];
  result.query=typeof value.query==="string" ? value.query.slice(0,200) : "";
  result.large=value.large===true;
  result.personalHard=value.personalHard===true;
  result.recentCount=M.recentCount(value.recentCount);
  return result;
}
function readStorage(storage,key) { try { const value=storage.getItem(key); return value && value.length<100000 ? JSON.parse(value) : null; } catch(_){return null;} }
function savedNavigation() { try{return readStorage(window.sessionStorage,STORAGE_KEY);}catch(_){return null;} }
function savedLast() { try{return readStorage(window.localStorage,LAST_KEY);}catch(_){return null;} }
function persist() {
  const saved={version:1,revision:state.data?.revision,context:context(),sequence:state.sequence.map(M.key),currentUid:state.currentItem ? M.key(state.currentItem) : state.lastUid,mode:state.mode,view:state.view,visitId:state.visitId,fromGallery:state.fromGallery,anchorOffset:state.anchorOffset};
  try{window.sessionStorage.setItem(STORAGE_KEY,JSON.stringify(saved));}catch(_){}
  if(state.lastUid)try{window.localStorage.setItem(LAST_KEY,JSON.stringify({uid:state.lastUid,context:context()}));}catch(_){}
}
function routeUrl(kind,uid="") {
  const params=new URLSearchParams(), current=context();
  if(kind==="quiz")params.set("game","word-pictures");
  if(kind==="memory")params.set("game","memory-pairs");
  if(uid)params.set(kind==="study" ? "card" : "last",uid);
  for(const key of Object.keys(defaults())) {
    const value=current[key], fallback=defaults()[key];
    if(Array.isArray(value)){if(value.length)params.set(key,value.join(","));}
    else if(value!==fallback)params.set(key,String(value));
  }
  const url=new URL(window.location.href);url.hash=params.toString();return url.pathname+url.search+url.hash;
}
function writeHistory(kind,method="replaceState") {
  try{window.history[method]({vocabularyFR:1,kind,visitId:state.visitId,fromGallery:state.fromGallery},"",routeUrl(kind,kind==="study" ? M.key(state.currentItem) : state.lastUid));}catch(_){}
}
function route() {
  const params=new URLSearchParams(new URL(window.location.href).hash.slice(1));
  const raw={};
  for(const key of Object.keys(defaults()))if(params.has(key))raw[key]=Array.isArray(defaults()[key]) ? params.get(key).split(",") : ["large","onlyLearnerHard","personalHard"].includes(key) ? params.get(key)==="true" : params.get(key);
  return {hasContext:Object.keys(raw).length>0,context:sanitizeContext(raw),card:params.get("card") || "",last:params.get("last") || "",game:["word-pictures","listen-pictures"].includes(params.get("game")),memory:params.get("game")==="memory-pairs"};
}
function personalItems(){return personalUI?personalUI.filter(state.items,state.personalHard):state.personalHard?[]:state.items;}
function buildSelection(){return M.select(personalItems(),context(),state.items);}
function orderedSelection(){return M.ordered(personalItems(),context(),state.data?.catalog,state.items);}
function updateCounts(selection=buildSelection()) {
  ui.totalCount.textContent=String(selection.length);
  ui.totalLabel.textContent=`${M.countLabel(selection.length).replace(/^\d+ /, "")} ve výběru`;
}
function syncControls(){
  if(!personalUI?.available)state.personalHard=false;
  document.getElementById("personalAll").setAttribute("aria-pressed",String(!state.personalHard));
  document.getElementById("personalHard").setAttribute("aria-pressed",String(state.personalHard));
  document.getElementById("personalHard").disabled=!personalUI?.available;
  learnerSelect.value=state.learner;learnerSelect.disabled=!learnerUI?.available;
  learnerHardFilter.disabled=editLearnerHard.disabled=state.learner==="all"||!learnerUI?.available;
  learnerHardFilter.hidden=editLearnerHard.hidden=state.learner==="all";
  learnerHardFilter.setAttribute("aria-pressed",String(state.onlyLearnerHard));
  ui.searchInput.value=state.query;ui.filterSelect.value=state.filter;ui.teachingTypeSelect.value=state.teachingType;ui.groupSelect.value=state.groupBy;ui.sortSelect.value=state.sort;
  ui.sizeButton.setAttribute("aria-pressed",String(state.large));ui.galleryView.classList.toggle("large-tiles",state.large);
  document.getElementById("recentOnly").checked=state.recentCount>0;
  document.getElementById("recentCount").disabled=!state.recentCount;
  document.getElementById("recentCount").value=String(state.recentCount || 20);
  document.querySelectorAll("[data-label]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.label===state.labelLanguage)));
  document.querySelectorAll("[data-direction]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.direction===state.direction)));
  document.querySelectorAll("[data-practice]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.practice===state.practice)));
  for(const [id,key] of [["topicFilters","topics"],["partFilters","parts"],["levelFilters","levels"],["sourceFilters","sources"]])ui[id].querySelectorAll("input").forEach(input=>{input.checked=state[key].includes(input.value);});
  const labels=state.topics.map(id=>state.data?.catalog?.groups.find(group=>group.id===id)?.label).filter(Boolean);
  ui.topicSummary.textContent=labels.length ? labels.join(" + ") : "Všechna témata";
  syncStudyLoopControls();
}
function syncGalleryMode(){
  document.querySelectorAll("[data-gallery-mode]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.galleryMode===state.galleryMode)));
  galleryModeHint.textContent=state.galleryMode==="listen" ? "Kliknutí přehraje francouzštinu." : "Kliknutí otevře kartu.";
  ui.galleryGroups.querySelectorAll(".vocab-tile").forEach(tile=>tile.setAttribute("aria-label",state.galleryMode==="listen" ? `Přehrát francouzsky: ${tile.dataset.fr}` : `Učit se: ${tile.dataset.caption}`));
}
function setGalleryMode(mode){
  if(state.view!=="gallery" || !["learn","listen"].includes(mode))return;
  stopAudioPlayback();state.galleryMode=mode;syncGalleryMode();
}
function clearGalleryTranslation(){
  const previous=galleryTranslation;if(!previous)return;
  galleryTranslation=null;window.clearTimeout(previous.timer);
  previous.caption.textContent=previous.text;previous.caption.lang=previous.lang;
}
function flashGalleryTranslation(item,tile){
  const caption=tile?.querySelector(".tile-label");if(!caption || !item.cz)return;
  const flash={caption,text:caption.textContent,lang:caption.lang,timer:null};
  galleryTranslation=flash;caption.textContent=item.cz;caption.lang="cs";
  flash.timer=window.setTimeout(()=>{if(galleryTranslation===flash)clearGalleryTranslation();},1000);
}
async function speakGalleryItem(item,tile){
  if(state.view!=="gallery" || state.galleryMode!=="listen")return;
  stopAudioPlayback();const token=playbackToken;
  const record=M.audioRecord(item,state.audioManifest);
  if(!record?.fr){galleryModeHint.textContent="Zvuk zatím není připravený. Zkus to za chvíli.";return;}
  flashGalleryTranslation(item,tile);
  galleryModeHint.textContent=`Francouzsky: ${item.fr}`;
  try{await playOneAudio(record.fr,token);}catch(error){
    if(token===playbackToken && state.view==="gallery" && state.galleryMode==="listen")galleryModeHint.textContent=error.message;
  }
}
function makeCheckOptions(target,options,key){
  for(const option of options){
    const label=document.createElement("label");label.className="check-option";
    const input=document.createElement("input");input.type="checkbox";input.value=option.id;
    const text=document.createElement("span");text.textContent=option.label;label.append(input,text);
    input.addEventListener("change",()=>{state[key]=input.checked ? [...new Set([...state[key],option.id])] : state[key].filter(id=>id!==option.id);selectionChanged();});
    target.append(label);
  }
}
function buildFilterControls(){
  makeCheckOptions(ui.topicFilters,state.data?.catalog?.groups || [],"topics");
  makeCheckOptions(ui.partFilters,Object.entries(M.posLabels).filter(([id])=>id!=="other").map(([id,label])=>({id,label})),"parts");
  makeCheckOptions(ui.levelFilters,Object.entries(M.levelLabels).map(([id,label])=>({id,label})),"levels");

}
function markLast(){
  ui.galleryGroups.querySelectorAll(".vocab-tile").forEach(tile=>{
    const selected=tile.dataset.uid===state.lastUid;tile.classList.toggle("is-last",selected);
    const old=tile.querySelector(".last-caption");if(old)old.remove();
    if(selected){const caption=document.createElement("span");caption.className="last-caption";caption.textContent="Tady jsme skončili";tile.append(caption);}
  });
  ui.continueButton.hidden=!state.lastUid || !orderedSelection().some(item=>M.key(item)===state.lastUid);
}
function renderGallery(){
  stopAudioPlayback();
  if(!personalUI?.available)state.personalHard=false;
  const groups=M.buckets(buildSelection(),context(),state.data?.catalog),fragment=document.createDocumentFragment();
  const firstForParent=new Map();let imageIndex=0;
  for(const group of groups){
    const section=document.createElement("section");section.className="vocab-section";section.id=`section-${group.id}`;
    const heading=document.createElement("h2");heading.className="section-title";heading.textContent=group.label;
    const count=document.createElement("span");count.textContent=M.countLabel(group.items.length);heading.append(count);
    const grid=document.createElement("div");grid.className="vocab-grid";
    if(group.parentId && !firstForParent.has(group.parentId))firstForParent.set(group.parentId,section.id);
    for(const item of group.items){
      const tile=document.createElement("button");tile.className="vocab-tile";tile.type="button";tile.dataset.uid=M.key(item);tile.id=`tile-${M.key(item)}`;
      const labelText=state.labelLanguage==="cz" ? item.cz : item.fr;
      tile.dataset.fr=item.fr;tile.dataset.caption=labelText;
      tile.setAttribute("aria-label",`Učit se: ${labelText}`);
      const picture=document.createElement("span");picture.className="tile-picture";
      if(item.thumbnail || item.image){
        const image=document.createElement("img");image.alt="";image.width=240;image.height=240;image.decoding="async";image.loading=imageIndex++<8 ? "eager" : "lazy";
        image.src=new URL(`../${item.thumbnail || item.image}`,window.location.href).toString();
        image.addEventListener("error",()=>{image.hidden=true;picture.textContent="Bez obrázku";},{once:true});picture.append(image);
      }else picture.textContent="Bez obrázku";
      const caption=document.createElement("span");caption.className="tile-label";caption.textContent=labelText;caption.lang=state.labelLanguage==="cz" ? "cs" : "fr";
      tile.append(picture,caption);tile.addEventListener("click",()=>{if(state.galleryMode==="listen")void speakGalleryItem(item,tile);else openStudy(M.key(item),"ordered",tile);});grid.append(tile);
    }
    section.append(heading,grid);fragment.append(section);
  }
  ui.galleryGroups.replaceChildren(fragment);ui.galleryGroups.setAttribute("aria-busy","false");ui.sectionNav.replaceChildren();
  if(state.groupBy==="topic")for(const parent of state.data?.catalog?.parents || []){
    const first=firstForParent.get(parent.id);if(!first)continue;
    const link=document.createElement("a");link.href=`#${first}`;link.textContent=parent.label;
    link.addEventListener("click",event=>{event.preventDefault();document.getElementById(first)?.scrollIntoView({block:"start"});});ui.sectionNav.append(link);
  }
  ui.emptyState.hidden=groups.length>0;ui.galleryFooter.hidden=!groups.length;ui.shuffleButton.disabled=!groups.length;
  syncControls();syncGalleryMode();updateCounts();markLast();
}
function selectionChanged(){
  if(state.view!=="gallery")return;
  renderGallery();writeHistory("gallery");persist();
  ui.galleryNotice.textContent=`Ve výběru ${M.countLabel(buildSelection().length)}.${state.groupBy === "level" || state.levels.length ? " Náročnost je orientační návrh pro výuku." : ""}`;
  if(state.personalHard&&!personalItems().length)ui.galleryNotice.textContent="Zatím nemáš označená obtížná slova. Použij Upravit obtížná slova nebo importuj soubor.";
}
function resetFilters(){Object.assign(state,{filter:"all",teachingType:"all",query:"",topics:[],sources:[],parts:[],levels:[],learner:"all",onlyLearnerHard:false,personalHard:false,recentCount:0});selectionChanged();}
function switchView(kind){
  if(kind!=="quiz")quizUI?.leave();
  if(kind!=="memory")memoryUI?.leave();
  state.view=kind;ui.galleryView.hidden=kind!=="gallery";ui.studyView.hidden=kind!=="study";
  document.getElementById("quizView").hidden=kind!=="quiz";
  document.getElementById("memoryView").hidden=kind!=="memory";
  document.getElementById("memoryTab").setAttribute("aria-pressed",String(kind==="memory"));
  document.getElementById("quizTab").setAttribute("aria-pressed",String(kind==="quiz"));
  document.getElementById("settingsView").hidden=kind!=="settings";
  document.getElementById("personalSettingsView").hidden=kind!=="personal";
  document.getElementById("settingsTab").setAttribute("aria-pressed",String(kind==="settings"||kind==="personal"));
  document.getElementById("galleryTab").setAttribute("aria-pressed",String(kind==="gallery"||kind==="study"));
  document.title=kind==="study" && state.currentItem ? `${state.currentItem.fr} · Francouzština Jana` : "Francouzština Jana · Slovíčka v obrázcích";
}
function openQuiz({fromHistory=false}={}){
  if(!quizUI)return;
  if(state.view==="memory"&&!memoryUI?.canLeave())return;
  if(state.view==="settings"&&!learnerUI?.close())return;
  if(state.view==="personal"&&!personalUI?.close())return;
  if(state.view!=="quiz")persist();
  quizUI.open();
  if(!fromHistory)writeHistory("quiz","pushState");
}
function returnFromQuiz(){
  if(state.view!=="quiz")return;
  showGallery({render:true});
}
function openMemory({fromHistory=false}={}){
  if(!memoryUI)return;
  if(state.view==="settings"&&!learnerUI?.close())return;
  if(state.view==="personal"&&!personalUI?.close())return;
  if(state.view!=="memory")persist();
  memoryUI.open();
  if(!fromHistory)writeHistory("memory","pushState");
}
function returnFromMemory(){if(state.view==="memory")showGallery({render:true});}
function freshVisit(){return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2,10)}`;}
function openStudy(uid,mode="ordered",tile=null){
  stopAudioPlayback();let sequence=orderedSelection();
  if(mode==="random")sequence=M.shuffle(sequence);
  if(!sequence.length)return;
  let index=sequence.findIndex(item=>M.key(item)===uid);if(index<0)index=0;
  state.sequence=sequence;state.index=index;state.mode=mode;state.currentItem=sequence[index];state.revealed=false;state.lastUid=M.key(state.currentItem);
  state.anchorOffset=tile ? tile.getBoundingClientRect().top : 120;
  state.visitId=freshVisit();state.fromGallery=true;
  ui.topicPicker.open=false;writeHistory("gallery");switchView("study");renderCurrentItem();writeHistory("study","pushState");persist();
  window.scrollTo({top:0});ui.studyPosition.focus({preventScroll:true});
}
function renderCurrentItem(){
  const item=state.currentItem;if(!item)return;
  const sentencePractice=state.practice==="sentences",prompt=M.studyPrompt(item,context());
  ui.studyView.classList.toggle("sentence-practice",sentencePractice);
  ui.studyView.setAttribute("aria-label",sentencePractice ? "Procvičování vět" : "Učení slovíčka");
  ui.promptLabel.textContent=prompt.label;
  ui.promptText.textContent=prompt.text;ui.promptText.lang=prompt.language;
  ui.wordImage.hidden=!item.image;ui.pictureFallback.hidden=Boolean(item.image);
  if(item.image)ui.wordImage.src=new URL(`../${item.image}`,window.location.href).toString();else ui.wordImage.removeAttribute("src");
  ui.wordImage.alt=state.direction==="czToFr" ? item.cz : item.fr;
  const gender=document.getElementById("wordGender");gender.hidden=!item.partOfSpeech?.includes("noun") || !["m","f"].includes(item.genderFr);gender.textContent=item.genderFr==="m" ? "Mužský rod · m." : "Ženský rod · f.";
  ui.answerFr.textContent=item.fr;ui.answerCz.textContent=item.cz;ui.sentenceFr.textContent=item.sentenceFr || "";ui.sentenceCz.textContent=item.sentenceCz || "";
  ui.sentenceBox.hidden=!(item.sentenceFr || item.sentenceCz);ui.answerCard.classList.toggle("hidden",!state.revealed || !prompt.available);
  ui.revealButton.hidden=state.revealed;
  ui.revealButton.disabled=!prompt.available;
  ui.speakPromptButton.textContent=sentencePractice ? "♪ Přehrát větu" : "♪ Přehrát zadání";
  ui.speakAnswerButton.hidden=false;
  ui.speakAnswerButton.textContent="♪ Francouzsky";
  ui.speakCzechButton.hidden=false;
  syncAudioAvailability();
  ui.messageStrip.textContent=!prompt.available ? "U tohoto slovíčka ještě chybí francouzská nebo česká věta. Přepni na Slovíčko nebo pokračuj dál." : sentencePractice ? (state.revealed ? "Porovnej svou větu s odpovědí. Překlad si můžeš také poslechnout." : "Zkus říct celou větu. Zadání si můžeš přehrát.") : state.revealed ? "Poslechni si odpověď nebo pokračuj na další slovíčko." : "Nejdřív si odpověď zkus říct. Pak ji můžeš odhalit.";
  const studyContext=context();
  const group=M.groupInfo(item,studyContext,state.data?.catalog);
  const groupItems=state.sequence.filter(entry=>M.groupInfo(entry,studyContext,state.data?.catalog).id===group.id);
  const groupPosition=groupItems.findIndex(entry=>M.key(entry)===M.key(item))+1;
  ui.studyPosition.textContent=state.mode==="random" ? `Zamíchané procvičování · ${state.index+1} z ${state.sequence.length}` : `${group.label} · ${groupPosition} z ${groupItems.length}${groupItems.length===state.sequence.length ? "" : ` · celkem ${state.index+1}/${state.sequence.length}`}`;
  ui.previousButton.disabled=state.index===0;const next=state.sequence[state.index+1];
  ui.nextButton.hidden=!next;ui.newRoundButton.hidden=Boolean(next) || state.mode!=="random";
  const nextGroup=next ? M.groupInfo(next,context(),state.data?.catalog) : null;
  const boundary=next && state.mode==="ordered" && nextGroup.id!==group.id;
  ui.nextButton.textContent=boundary ? `Dál: ${nextGroup.label} →` : "Další →";
  ui.roundStatus.textContent=next ? boundary ? "Poslední slovíčko této skupiny. Dál začíná další skupina." : "" : "To je konec tohoto výběru. Můžeš se vrátit na přehled.";
  syncControls();primeCurrentAudio(item);
  ui.studyView.classList.toggle("loop-practice",studyLoop.active);
  loopUI.studyLoopTranslation.hidden=!studyLoop.active;
  ui.speakPromptButton.hidden=studyLoop.active;
  if(studyLoop.active)renderStudyLoopCard();
  const showPictures=studyLoop.active && studyLoop.phase==="sentences" && renderSentencePictures(item);
  if(!showPictures)hideSentencePictures();
  primeSentencePictures();
  document.title=state.view==="study" ? `${item.fr} · Francouzština Jana` : document.title;
}
function sentenceConcepts(item){return M.sentencePictures(item,sentencePicturesManifest,state.data?.items || []);}
function hideSentencePictures(){
  sentencePicturesUI.hidden=true;sentencePicturesUI.replaceChildren();sentencePicturesKey="";
  ui.studyView.classList.remove("sentence-context");
}
function primeSentencePictures(){
  const next=state.sequence[(state.index+1)%state.sequence.length];
  for(const item of [state.currentItem,next].filter(Boolean))for(const ref of sentenceConcepts(item)){
    const relative=ref.item.thumbnail;
    if(sentenceImagePreloads.has(relative) || failedSentenceImages.has(relative))continue;
    const image=document.createElement("img");image.decoding="async";
    image.src=new URL(`../${relative}`,window.location.href).toString();
    sentenceImagePreloads.set(relative,image);
    if(sentenceImagePreloads.size>10)sentenceImagePreloads.delete(sentenceImagePreloads.keys().next().value);
  }
}
function renderSentencePictures(item){
  const refs=sentenceConcepts(item).filter(ref=>!failedSentenceImages.has(ref.item.thumbnail));
  if(!refs.length)return false;
  const key=JSON.stringify([item.uid,refs.map(ref=>[ref.item.uid,ref.item.fr,ref.item.thumbnail])]);
  if(key!==sentencePicturesKey){
    sentencePicturesUI.replaceChildren();sentencePicturesKey=key;
    for(const ref of refs){
      const figure=document.createElement("figure");figure.className="sentence-picture";figure.dataset.uid=ref.item.uid;
      const image=document.createElement("img");image.alt="";image.width=240;image.height=240;image.decoding="async";image.loading="eager";
      image.src=new URL(`../${ref.item.thumbnail}`,window.location.href).toString();
      const caption=document.createElement("figcaption");caption.lang="fr";caption.textContent=ref.item.fr;caption.title=`Ve větě: ${ref.text}`;
      image.addEventListener("error",()=>{
        failedSentenceImages.add(ref.item.thumbnail);
        if(figure.parentNode!==sentencePicturesUI)return;
        figure.remove();sentencePicturesKey="";
        sentencePicturesUI.setAttribute("data-count",String(sentencePicturesUI.children.length));
        if(!sentencePicturesUI.children.length)hideSentencePictures();
      },{once:true});
      figure.append(image,caption);sentencePicturesUI.append(figure);
    }
  }
  sentencePicturesUI.hidden=false;sentencePicturesUI.setAttribute("data-count",String(refs.length));
  ui.studyView.classList.add("sentence-context");
  return true;
}

function syncStudyLoopControls(){
  loopUI.studyLoopMode.value=studyLoop.mode;
  loopUI.studyLoopGap.value=String(studyLoop.gap);
  loopUI.studyLoopToggle.textContent=studyLoop.running ? "Ⅱ Pozastavit" : studyLoop.active ? "▶ Pokračovat" : "▶ Spustit smyčku";
  loopUI.studyLoopToggle.disabled=!state.currentItem || !state.sequence.length;
  loopUI.studyLoopStop.hidden=!studyLoop.active;
}
function interruptStudyLoop(exit=true){
  studyLoop.generation++;
  studyLoop.running=false;
  if(studyLoop.cancelWait){studyLoop.cancelWait();studyLoop.cancelWait=null;}
  if(exit){
    studyLoop.active=false;
    hideSentencePictures();
    loopUI.studyLoopTranslation.hidden=true;
    ui.studyView.classList.remove("loop-practice");
    loopUI.studyLoopStatus.textContent="Smyčka opakuje aktuální výběr francouzsky, český překlad zůstává na obrazovce.";
  }
  syncStudyLoopControls();
}
function renderStudyLoopCard(){
  const item=state.currentItem, sentence=studyLoop.phase==="sentences";
  ui.studyView.classList.toggle("sentence-practice",sentence);
  ui.studyView.setAttribute("aria-label","Kontinuální procvičování");
  ui.promptLabel.textContent=sentence ? "VĚTA FRANCOUZSKY" : "SLOVÍČKO FRANCOUZSKY";
  ui.promptText.textContent=sentence ? item.sentenceFr || "Věta zatím není doplněná." : item.fr;
  ui.promptText.lang="fr";
  loopUI.studyLoopTranslation.textContent=sentence ? item.sentenceCz || "" : item.cz;
  ui.wordImage.alt=item.cz;
  ui.revealButton.hidden=true;ui.answerCard.classList.add("hidden");ui.speakAnswerButton.hidden=true;ui.speakCzechButton.hidden=true;
  ui.messageStrip.textContent="";
  ui.roundStatus.textContent=`Opakování výběru · ${state.index+1}/${state.sequence.length}`;
}
function pauseStudyLoop(message="Pozastaveno. Pokračovat přehraje aktuální úsek od začátku."){
  if(!studyLoop.active)return;
  interruptStudyLoop(false);stopAudioPlayback({keepStudyLoop:true});
  loopUI.studyLoopStatus.textContent=message;
}
function exitStudyLoop(){
  stopAudioPlayback();
  if(state.view==="study")renderCurrentItem();
}
function loopDelay(generation){
  return new Promise(resolve=>{
    const timer=window.setTimeout(()=>{if(generation===studyLoop.generation)studyLoop.cancelWait=null;resolve(generation===studyLoop.generation);},studyLoop.gap);
    studyLoop.cancelWait=()=>{window.clearTimeout(timer);resolve(false);};
  });
}
function loopIsCurrent(generation){return studyLoop.running && state.view==="study" && generation===studyLoop.generation;}
async function runStudyLoop(generation){
  try{
    while(loopIsCurrent(generation)){
      const item=state.currentItem, sentence=studyLoop.phase==="sentences";
      const record=sentence ? M.sentenceAudioRecord(item,state.sentenceAudioManifest) : M.audioRecord(item,state.audioManifest);
      renderCurrentItem();
      if(!record?.fr)throw new Error(sentence ? "Francouzský zvuk této věty zatím není připravený. Zkus Slovíčka nebo jinou kartu." : "Francouzský zvuk tohoto slovíčka zatím není připravený.");
      loopUI.studyLoopStatus.textContent=sentence ? "Posloucháš větu. Potom se zobrazí a přečte slovíčko." : "Posloucháš slovíčko. Po dočtení a pauze následuje další karta.";
      // Keep one user-unlocked element for Safari; load() resets each source,
      // including the single-card wrap, without reusing a pending seek.
      if(!loopAudio)loopAudio=new Audio();
      const completed=await playOneAudio(record.fr,playbackToken,{player:loopAudio,timeoutMs:90000});
      if(!completed || !loopIsCurrent(generation))return;
      loopUI.studyLoopStatus.textContent="Pauza po dočtení…";
      if(!await loopDelay(generation) || !loopIsCurrent(generation))return;
      if(sentence){studyLoop.phase="words";}
      else{
        studyLoop.phase=studyLoop.mode==="sentence-word" ? "sentences" : "words";
        state.index=(state.index+1)%state.sequence.length;
        state.currentItem=state.sequence[state.index];state.lastUid=M.key(state.currentItem);state.revealed=false;
        writeHistory("study");persist();
      }
    }
  }catch(error){
    if(loopIsCurrent(generation))pauseStudyLoop(`${error.message} Smyčka je pozastavená; můžeš pokračovat nebo ji ukončit.`);
  }
}
function startStudyLoop(){
  if(state.view!=="study" || !state.currentItem || !state.sequence.length)return;
  const resume=studyLoop.active;
  stopAudioPlayback({keepStudyLoop:true});interruptStudyLoop(false);
  studyLoop.active=true;studyLoop.running=true;
  if(!resume)studyLoop.phase=studyLoop.mode==="sentence-word" ? "sentences" : "words";
  syncStudyLoopControls();
  void runStudyLoop(studyLoop.generation);
}
function setPracticeMode(mode){
  if(state.view!=="study" || !["words","sentences"].includes(mode))return;
  stopAudioPlayback();state.practice=mode;state.revealed=false;
  renderCurrentItem();writeHistory("study");persist();
}
function moveStudy(delta){
  const index=state.index+delta;if(state.view!=="study" || index<0 || index>=state.sequence.length)return;
  stopAudioPlayback();state.index=index;state.currentItem=state.sequence[index];state.lastUid=M.key(state.currentItem);state.revealed=false;
  renderCurrentItem();writeHistory("study");persist();window.scrollTo({top:0});
}
function newRandomRound(){
  if(!state.sequence.length)return;
  const last=state.lastUid;state.sequence=M.shuffle(state.sequence);
  if(state.sequence.length>1 && M.key(state.sequence[0])===last)[state.sequence[0],state.sequence[1]]=[state.sequence[1],state.sequence[0]];
  state.index=0;state.currentItem=state.sequence[0];state.lastUid=M.key(state.currentItem);state.revealed=false;stopAudioPlayback();renderCurrentItem();writeHistory("study");persist();window.scrollTo({top:0});
}
function focusLast(){
  const tile=state.lastUid ? document.getElementById(`tile-${state.lastUid}`) : null;
  if(!tile)return;
  window.requestAnimationFrame(()=>{
    const offset=Math.max(20,Math.min(Number(state.anchorOffset)||120,window.innerHeight*.5));
    window.scrollTo({top:Math.max(0,window.scrollY+tile.getBoundingClientRect().top-offset),behavior:"auto"});tile.focus({preventScroll:true});
  });
}
function showGallery({render=false}={}){
  stopAudioPlayback();if(state.currentItem)state.lastUid=M.key(state.currentItem);
  switchView("gallery");if(render)renderGallery();else markLast();writeHistory("gallery");persist();focusLast();
}
function returnToGallery(){
  if(state.view!=="study")return;
  stopAudioPlayback();persist();
  if(state.fromGallery && window.history.state?.vocabularyFR===1 && window.history.state?.kind==="study")window.history.back();
  else showGallery();
}
function applyRoute({initial=false}={}){
  const current=route(),saved=savedNavigation(),last=savedLast();
  if(state.view==="memory"&&current.memory)return;
  if(state.view==="memory"&&!memoryUI?.canLeave()){writeHistory("memory");return;}
  stopAudioPlayback();
  if(state.view==="personal"&&!personalUI?.close())return;
  if(initial)Object.assign(state,current.hasContext ? current.context : sanitizeContext(saved?.context || last?.context || {}));
  if(!personalUI?.available)state.personalHard=false;
  if(current.memory&&memoryUI){if(current.hasContext)Object.assign(state,current.context);openMemory({fromHistory:true});return;}
  if(current.game&&quizUI){if(current.hasContext)Object.assign(state,current.context);openQuiz({fromHistory:true});return;}
  if(current.card){
    const target=state.items.find(item=>M.key(item)===current.card);
    if(!target){state.lastUid="";state.currentItem=null;switchView("gallery");renderGallery();ui.galleryNotice.textContent=state.data.items.some(item=>M.key(item)===current.card && !M.isActive(item))?"Tato karta byla vyřazena z nabídky. Vyber si jiné slovíčko.":"Odkazované slovíčko už v tomto slovníku není. Vyber si jiné.";writeHistory("gallery");return;}
    if(!initial && current.hasContext)Object.assign(state,current.context);
    if(!personalUI?.available)state.personalHard=false;
    if(!personalItems().some(item=>M.key(item)===current.card)){
      state.currentItem=null;switchView("gallery");renderGallery();ui.galleryNotice.textContent="Slovíčko není v aktuálním výběru obtížných slov. Změň osobní filtr.";writeHistory("gallery");return;
    }
    state.sequence=saved?.revision===state.data?.revision && saved?.currentUid===current.card && Array.isArray(saved.sequence) ? M.restoreSequence(saved.sequence.slice(0,5000),orderedSelection()) : orderedSelection();
    if(!state.sequence.some(item=>M.key(item)===current.card)){
      Object.assign(state,{filter:"all",teachingType:"all",query:"",topics:[],sources:[],parts:[],levels:[],recentCount:0});state.sequence=orderedSelection();renderGallery();
    }
    state.index=state.sequence.findIndex(item=>M.key(item)===current.card);state.currentItem=target;state.lastUid=current.card;
    state.mode=saved?.currentUid===current.card && saved.mode==="random" ? "random" : "ordered";
    state.fromGallery=window.history.state?.vocabularyFR===1 && window.history.state?.fromGallery===true;
    state.visitId=window.history.state?.visitId || saved?.visitId || freshVisit();state.anchorOffset=Number(saved?.anchorOffset)||120;
    state.revealed=false;switchView("study");renderCurrentItem();writeHistory("study");persist();
    if(initial){window.scrollTo({top:0});ui.studyPosition.focus({preventScroll:true});}
  }else{
    if(initial){
      state.lastUid=current.last || saved?.currentUid || last?.uid || "";
      state.anchorOffset=Number(saved?.anchorOffset)||120;
      state.sequence=saved?.revision===state.data?.revision && Array.isArray(saved.sequence) ? M.restoreSequence(saved.sequence.slice(0,5000),state.items) : [];
      state.mode=saved?.mode==="random" ? "random" : "ordered";
      state.visitId=saved?.visitId || "";
    }
    if(!state.items.some(item=>M.key(item)===state.lastUid))state.lastUid="";
    showGallery({render:true});
  }
}

const audioCache=new Map();
let currentAudio=null,currentPlaybackCancel=null,playbackToken=0;
function audioRecord(item){return state.practice==="sentences" ? M.sentenceAudioRecord(item,state.sentenceAudioManifest) : M.audioRecord(item,state.audioManifest);}
function audioUrl(relativePath) {
  return new URL(`../${relativePath}`, window.location.href).toString();
}

function cachedAudio(relativePath) {
  if (!relativePath) {
    return null;
  }
  const url = audioUrl(relativePath);
  if (!audioCache.has(url)) {
    if (audioCache.size >= 16) {
      const oldest = [...audioCache.keys()].find(key => audioCache.get(key) !== currentAudio);
      if (oldest) { audioCache.get(oldest).pause(); audioCache.delete(oldest); }
    }
    const audio = new Audio(url);
    audio.preload = "auto";
    audioCache.set(url, audio);
  }
  return audioCache.get(url);
}

function primeCurrentAudio(item) {
  const record = audioRecord(item);
  if (!record) {
    return;
  }
  [record.fr, record.cz].filter(Boolean).forEach((relativePath) => cachedAudio(relativePath));
}

function stopAudioPlayback({keepStudyLoop=false}={}) {
  if(!keepStudyLoop)interruptStudyLoop();
  clearGalleryTranslation();
  playbackToken += 1;
  if (currentPlaybackCancel) {
    const cancel = currentPlaybackCancel;
    currentPlaybackCancel = null;
    cancel();
  }
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio = null;
  }
}

function playOneAudio(relativePath, token, {fresh=false,player=null,timeoutMs=0}={}) {
  return new Promise((resolve, reject) => {
    const audio = player || (fresh && relativePath ? new Audio(audioUrl(relativePath)) : cachedAudio(relativePath));
    if (!audio || token !== playbackToken) {
      resolve(false);
      return;
    }

    currentAudio = audio;
    if(player){audio.src=audioUrl(relativePath);audio.load();}
    else if(!fresh)audio.currentTime = 0;
    let settled = false;
    let watchdog=null;
    const finish = (completed, error = null) => {
      if (settled) {
        return;
      }
      settled = true;
      if(watchdog!==null)window.clearTimeout(watchdog);
      if(error)audio.pause();
      audio.removeEventListener("ended", onEnded);
      audio.removeEventListener("error", onError);
      if (currentAudio === audio) {
        currentAudio = null;
        currentPlaybackCancel = null;
      }
      if (error) {
        reject(error);
      } else {
        resolve(completed);
      }
    };
    const onEnded = () => {if(!player || audio.ended===true)finish(true);};
    const onError = () => finish(false, new Error("Zvuk se nepodařilo přehrát."));
    currentPlaybackCancel = () => {
      audio.pause();
      audio.currentTime = 0;
      finish(false);
    };
    audio.addEventListener("ended", onEnded);
    audio.addEventListener("error", onError, { once: true });
    if(timeoutMs)watchdog=window.setTimeout(()=>{audio.pause();finish(false,new Error("Přehrávání zvuku se nedokončilo včas."));},timeoutMs);
    audio.play().catch(() => onError());
  });
}

async function playQuizWord(item, feedback=false) {
  stopAudioPlayback();
  const token=playbackToken,record=M.audioRecord(item,state.audioManifest),player=new Audio();
  for(const language of feedback ? ["cz","fr"] : ["fr"]){
    if(token!==playbackToken)return false;
    if(!record?.[language])throw new Error("Zvuk pro toto slovíčko není připravený.");
    // Keep this fresh, gesture-unlocked player for both languages (Safari).
    const completed=await playOneAudio(record[language],token,{player});
    if(!completed)return false;
  }
  return true;
}

async function playAudioSequence(relativePaths) {
  const paths = relativePaths;
  stopAudioPlayback();
  if (!paths.length || paths.some(path=>!path)) {
    ui.messageStrip.textContent = state.practice==="sentences" ? "Zvuk pro tuto větu zatím není připravený. Můžeš se učit podle textu." : "Zvuk pro toto slovicko zatim neni pripraveny.";
    return;
  }
  const token = playbackToken;
  try {
    for (const relativePath of paths) {
      if (token !== playbackToken) {
        return;
      }
      const completed = await playOneAudio(relativePath, token);
      if (!completed) {
        return;
      }
    }
  } catch (error) {
    ui.messageStrip.textContent = error.message;
  }
}

function speakPrompt() {
  if(studyLoop.active)return;
  if (!state.currentItem) {
    return;
  }
  const record = audioRecord(state.currentItem);
  const relativePath = state.direction === "czToFr" ? record?.cz : record?.fr;
  playAudioSequence([relativePath]);
}

function syncAudioAvailability(){
  if(!state.currentItem)return;
  const record=audioRecord(state.currentItem);
  const missing=[!record?.fr ? "Francouzský zvuk zatím není připravený." : "",!record?.cz ? "Český zvuk zatím není připravený." : ""].filter(Boolean);
  ui.audioAvailability.textContent=missing.join(" ");
  ui.audioAvailability.hidden=!missing.length;
  ui.speakAnswerButton.disabled=!record?.fr;
  ui.speakCzechButton.disabled=!record?.cz;
}
function playStudyChannel(channel){
  if(studyLoop.active || !state.currentItem || (state.practice==="sentences" && !state.revealed))return;
  const path=audioRecord(state.currentItem)?.[channel];
  if(!path){stopAudioPlayback();ui.messageStrip.textContent=channel==="fr" ? "Francouzský zvuk zatím není připravený." : "Český zvuk zatím není připravený.";return;}
  void playAudioSequence([path]);
}
function speakAnswer(){playStudyChannel("fr");}

function bindEvents(){
  loopUI.studyLoopToggle.addEventListener("click",()=>{if(studyLoop.running)pauseStudyLoop();else startStudyLoop();});
  loopUI.studyLoopStop.addEventListener("click",exitStudyLoop);
  loopUI.studyLoopMode.addEventListener("change",()=>{
    const mode=loopUI.studyLoopMode.value;if(!["words","sentence-word"].includes(mode))return;
    if(studyLoop.active)pauseStudyLoop("Režim změněn. Spusť Pokračovat.");
    studyLoop.mode=mode;studyLoop.phase=mode==="sentence-word" ? "sentences" : "words";
    if(studyLoop.active)renderCurrentItem();syncStudyLoopControls();
  });
  loopUI.studyLoopGap.addEventListener("change",()=>{
    const gap=Number(loopUI.studyLoopGap.value);if(![1000,2000,4000,6000].includes(gap))return;
    if(studyLoop.active)pauseStudyLoop("Prodleva změněna. Spusť Pokračovat.");
    studyLoop.gap=gap;syncStudyLoopControls();
  });
  function openPersonal(){if(state.view==="memory"&&!memoryUI?.canLeave())return;if(state.view==="settings"&&!learnerUI?.close())return;personalUI?.open();}
  document.getElementById("settingsTab").addEventListener("click",openPersonal);
  document.getElementById("editPersonalHard").addEventListener("click",openPersonal);
  document.getElementById("personalAll").addEventListener("click",()=>{state.personalHard=false;selectionChanged();});
  document.getElementById("personalHard").addEventListener("click",()=>{if(personalUI?.available){state.personalHard=true;selectionChanged();}});
  document.getElementById("legacySettingsButton").addEventListener("click",()=>{if(personalUI?.close())learnerUI?.open("A");});
  document.getElementById("galleryTab").addEventListener("click",()=>{if(state.view==="settings")learnerUI?.close();else if(state.view==="personal")personalUI?.close();else if(state.view==="study")returnToGallery();else if(state.view==="quiz")quizUI?.close();else if(state.view==="memory")memoryUI?.close();});
  document.getElementById("quizTab").addEventListener("click",()=>{if(state.view!=="quiz")openQuiz();});
  document.getElementById("memoryTab").addEventListener("click",()=>{if(state.view!=="memory")openMemory();});
  const recentInput=document.getElementById("recentCount"),recentOnly=document.getElementById("recentOnly");
  function changeRecent(){
    const count=recentOnly.checked?M.recentCount(recentInput.value):0;
    if(recentOnly.checked&&!count){ui.galleryNotice.textContent="Počet musí být celé číslo od 1 do 5000.";return;}
    state.recentCount=count;selectionChanged();
  }
  recentInput.addEventListener("change",changeRecent);recentOnly.addEventListener("change",changeRecent);
  learnerSelect.addEventListener("change",()=>{state.learner=learnerSelect.value;state.onlyLearnerHard=false;selectionChanged();});
  learnerHardFilter.addEventListener("click",()=>{if(state.learner!=="all"){state.onlyLearnerHard=!state.onlyLearnerHard;selectionChanged();}});
  editLearnerHard.addEventListener("click",()=>{if(state.learner!=="all")learnerUI?.open(state.learner,true);});
  document.querySelectorAll("[data-gallery-mode]").forEach(button=>button.addEventListener("click",()=>setGalleryMode(button.dataset.galleryMode)));
  document.querySelectorAll("[data-label]").forEach(button=>button.addEventListener("click",()=>{state.labelLanguage=button.dataset.label;renderGallery();writeHistory("gallery");persist();}));
  document.querySelectorAll("[data-direction]").forEach(button=>button.addEventListener("click",()=>{state.direction=button.dataset.direction;stopAudioPlayback();renderCurrentItem();if(state.currentItem && state.view==="study")writeHistory("study");persist();}));
  document.querySelectorAll("[data-practice]").forEach(button=>button.addEventListener("click",()=>setPracticeMode(button.dataset.practice)));
  ui.searchInput.addEventListener("input",()=>{state.query=ui.searchInput.value.slice(0,200);selectionChanged();});
  for(const [id,key] of [["filterSelect","filter"],["teachingTypeSelect","teachingType"],["groupSelect","groupBy"],["sortSelect","sort"]])ui[id].addEventListener("change",()=>{state[key]=ui[id].value;selectionChanged();});
  ui.sizeButton.addEventListener("click",()=>{state.large=!state.large;syncControls();writeHistory("gallery");persist();});
  ui.clearTopicsButton.addEventListener("click",()=>{state.topics=[];selectionChanged();});
  ui.resetButton.addEventListener("click",resetFilters);ui.emptyResetButton.addEventListener("click",resetFilters);
  ui.continueButton.addEventListener("click",()=>openStudy(state.lastUid));
  ui.shuffleButton.addEventListener("click",()=>openStudy("","random"));
  ui.backButton.addEventListener("click",returnToGallery);ui.backBottomButton.addEventListener("click",returnToGallery);ui.previousButton.addEventListener("click",()=>moveStudy(-1));ui.nextButton.addEventListener("click",()=>moveStudy(1));ui.newRoundButton.addEventListener("click",newRandomRound);
  ui.revealButton.addEventListener("click",()=>{if(!state.currentItem || !M.studyPrompt(state.currentItem,context()).available)return;state.revealed=true;renderCurrentItem();});
  ui.speakPromptButton.addEventListener("click",speakPrompt);ui.wordImage.addEventListener("click",speakPrompt);ui.speakAnswerButton.addEventListener("click",speakAnswer);ui.speakCzechButton.addEventListener("click",()=>playStudyChannel("cz"));
  ui.wordImage.addEventListener("error",()=>{ui.wordImage.hidden=true;ui.pictureFallback.hidden=false;});
  document.addEventListener("keydown",event=>{if(event.key==="Escape"){if(state.view==="study"){event.preventDefault();returnToGallery();}else if(state.view==="quiz"){event.preventDefault();quizUI?.close();}else if(state.view==="memory"){event.preventDefault();memoryUI?.close();}}});
  window.addEventListener("popstate",()=>applyRoute());
  window.addEventListener("hashchange",()=>{const current=route();if(current.game||current.memory||state.view==="quiz"||state.view==="memory"||current.card && (state.view!=="study" || M.key(state.currentItem)!==current.card)){applyRoute();}});
  window.addEventListener("pagehide",()=>{persist();quizUI?.leave();memoryUI?.leave();stopAudioPlayback();});
  window.addEventListener("pageshow",event=>{if(event.persisted){stopAudioPlayback();if(state.view==="gallery")focusLast();else if(state.view==="quiz")quizUI?.open();else if(state.view==="memory")memoryUI?.open();}});
}
async function readJson(url){const response=await fetch(url,{cache:"no-store"});if(!response.ok)throw new Error(`HTTP ${response.status}`);return response.json();}
async function init(){
  bindEvents();
  void readJson('online-hosting.json').then(config=>{
    if(config?.schemaVersion===1&&typeof config.origin==='string'&&/^https:\/\/[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.onrender\.com$/.test(config.origin))onlineHostingOrigin=config.origin;
    memoryUI?.refresh();
  }).catch(()=>{}); // Missing hosting configuration does not block the vocabulary app.
  void readJson(SENTENCE_PICTURES_URL).then(manifest=>{
    sentencePicturesManifest=manifest;primeSentencePictures();
    // Late optional metadata must not swap pictures in a sentence already playing.
    if(state.currentItem && state.view==="study" && !studyLoop.running)renderCurrentItem();
  }).catch(()=>{sentencePicturesManifest=false;});
  // A slow or missing pronunciation file must never hold the picture atlas closed.
  void readJson(AUDIO_DATA_URL).then(manifest=>{
    state.audioManifest=manifest;document.getElementById("audioNotice").hidden=manifest?.status==="complete";if(state.currentItem){primeCurrentAudio(state.currentItem);syncAudioAvailability();}quizUI?.refresh();memoryUI?.refresh();
  }).catch(()=>{state.audioManifest=false;if(state.currentItem)syncAudioAvailability();ui.galleryNotice.textContent="Zvuk se nepodařilo načíst. Slovíčka můžeš dál procházet.";quizUI?.refresh();memoryUI?.refresh();});
  if(globalThis.VocabularyFRPractice)void readJson(QUIZ_DATA_URL).then(data=>{if(data?.schemaVersion!==1||data.language!=="fr"||data.kind!=="spelling-pictures"||!data.entries||typeof data.entries!=="object"||Array.isArray(data.entries))throw new Error("Neplatný výběr obrázků.");quizCatalog=data;quizUI?.refresh();memoryUI?.refresh();}).catch(()=>{quizCatalog=false;quizUI?.refresh();memoryUI?.refresh();});
  void readJson(SENTENCE_AUDIO_URL).then(manifest=>{
    state.sentenceAudioManifest=manifest;if(state.currentItem && state.practice==="sentences"){primeCurrentAudio(state.currentItem);syncAudioAvailability();}
  }).catch(()=>{}); // Sentence text and word audio work even if this optional file is unavailable.
  let data;
  try {data=await readJson(DATA_URL);} catch (_) {data=null;}
  if(data?.schemaVersion!==2 || data?.language!=="fr" || data?.appName!=="VocabularyFR" || !Array.isArray(data.items) || !Array.isArray(data.groups) || !Array.isArray(data.parents) || data.items.some(item=>typeof item.fr!=="string" || !/^vfr-[0-9]{4,10}$/.test(item.uid))){
    ui.galleryGroups.replaceChildren();ui.galleryGroups.setAttribute("aria-busy","false");ui.totalCount.textContent="—";ui.shuffleButton.disabled=true;
    ui.galleryNotice.textContent="Slovník se nepodařilo načíst. Zkus obnovit stránku.";return;
  }
  data.catalog={groups:data.groups,parents:data.parents};data.revision=data.provenance?.catalogSha256;
  state.data=data;state.items=data.items.filter(M.isActive);
  if(globalThis.VocabularyFRPersonalUI&&globalThis.VocabularyFRPersonal)personalUI=globalThis.VocabularyFRPersonalUI.create({doc:document,win:window,data,model:M,
    onOpen:()=>{stopAudioPlayback();switchView("personal");window.scrollTo({top:0});},
    onClose:()=>{switchView("gallery");renderGallery();writeHistory("gallery");persist();},
    onChange:()=>{if(state.view==="gallery")selectionChanged();else if(state.view==="study")applyRoute();quizUI?.refresh();memoryUI?.refresh();}});
  if(globalThis.VocabularyFRLearnerUI&&globalThis.VocabularyFRLearners)learnerUI=globalThis.VocabularyFRLearnerUI.create({doc:document,win:window,data,model:M,
    onOpen:()=>{stopAudioPlayback();switchView("settings");window.scrollTo({top:0});},
    onClose:()=>showGallery({render:true}),
    onChange:edited=>{if(edited){if(edited!==state.learner)state.onlyLearnerHard=false;state.learner=edited;}if(state.view==="gallery"){selectionChanged();}else if(state.view==="study"){applyRoute();}quizUI?.refresh();memoryUI?.refresh();}
  });
  else document.getElementById("learnerNotice").textContent="Osobní výběry se nepodařilo načíst. Zkus obnovit stránku; společný slovník zůstává dostupný.";
  if(globalThis.VocabularyFRPractice)quizUI=globalThis.VocabularyFRPractice.create({doc:document,win:window,getData:()=>state.data,getAudio:()=>state.audioManifest,getCatalog:()=>quizCatalog,
    getSelection:buildSelection,getContext:context,
    onOpen:()=>{stopAudioPlayback();switchView("quiz");window.scrollTo({top:0});},onClose:returnFromQuiz,
    prepare:item=>cachedAudio(M.audioRecord(item,state.audioManifest)?.fr),
    play:playQuizWord,stop:stopAudioPlayback});
  document.getElementById("quizTab").disabled=!quizUI;
  if(globalThis.VocabularyFRMemory)memoryUI=globalThis.VocabularyFRMemory.create({doc:document,win:window,getData:()=>state.data,getAudio:()=>state.audioManifest,getCatalog:()=>quizCatalog,
    getContext:context,sanitizeContext,getOnlineOrigin:()=>onlineHostingOrigin,
    getSelection:filters=>M.select(personalUI?personalUI.filter(state.items,filters.personalHard):filters.personalHard?[]:state.items,filters,state.items),
    onOpen:()=>{stopAudioPlayback();switchView("memory");document.title="Pexeso · Francouzština Jana";window.scrollTo({top:0});},onClose:returnFromMemory,
    play:async (item,reward=false)=>{
      stopAudioPlayback();
      const token=playbackToken,record=M.audioRecord(item,state.audioManifest);
      if(reward&&record?.cz&&!await playOneAudio(record.cz,token,{fresh:true,timeoutMs:20000}))return false;
      return playOneAudio(record?.fr,token,{fresh:true,timeoutMs:20000});
    },stop:stopAudioPlayback});
  document.getElementById("memoryTab").disabled=!memoryUI;

  buildFilterControls();renderGallery();applyRoute({initial:true});
}
void init();
