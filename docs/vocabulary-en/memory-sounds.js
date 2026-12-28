/* Supplemental sounds never hold a turn open. */
(function(root){
  'use strict';
  function create(win,random=Math.random){
    const Context=win.AudioContext||win.webkitAudioContext;
    const url=name=>new URL(`memory-sounds/${name}.mp3?v=20261228-robot`,win.location.href).href;
    const tap=typeof win.Audio==='function'?new win.Audio(url('tap')):null;
    const voice=tap?new win.Audio():null;
    if(tap)tap.preload='auto';
    let context=null,speech=null,version=0;
    const clips=new Map();

    function playElement(element){
      if(!element)return;
      try{
        element.currentTime=0;
        Promise.resolve(element.play()).catch(()=>{});
      }catch(_){}
    }
    function unlock(){
      if(!Context)return;
      try{
        context??=new Context();
        if(context.state==='suspended')void context.resume().catch(()=>{});
        if(!clips.size){
          for(const kind of ['match','miss']){
            for(let i=1;i<=6;i++){
              const name=`${kind}-${i}`;
              clips.set(name,win.fetch(url(name)).then(response=>{
                if(!response.ok)throw Error('Missing pexeso audio');
                return response.arrayBuffer();
              }).then(bytes=>context.decodeAudioData(bytes)).catch(()=>null));
            }
          }
        }
      }catch(_){}
    }
    function click(){
      unlock();
      if(context){
        try{
          const now=context.currentTime,oscillator=context.createOscillator(),gain=context.createGain();
          oscillator.type='triangle';
          oscillator.frequency.setValueAtTime(1150,now);
          oscillator.frequency.exponentialRampToValueAtTime(550,now+.115);
          gain.gain.setValueAtTime(.001,now);
          gain.gain.linearRampToValueAtTime(.63,now+.004);
          gain.gain.exponentialRampToValueAtTime(.001,now+.14);
          oscillator.connect(gain);gain.connect(context.destination);
          oscillator.start(now);oscillator.stop(now+.14);
          return;
        }catch(_){}
      }
      playElement(tap);
    }
    function stopVoice(){
      if(speech){try{speech.stop();}catch(_){}speech=null;}
      voice?.pause();
    }
    function feedback(matched){
      const name=`${matched?'match':'miss'}-${1+Math.floor(random()*6)}`,ticket=++version;
      stopVoice();
      function play(buffer){
        if(ticket!==version)return;
        if(buffer&&context?.state==='running'){
          speech=context.createBufferSource();
          speech.buffer=buffer;speech.connect(context.destination);speech.start();
        }else if(voice){
          voice.src=url(name);playElement(voice);
        }
      }
      const clip=clips.get(name);
      if(clip)void clip.then(play).catch(()=>{});
      else play(null);
    }
    return {unlock,tap:click,feedback,stop(){version++;tap?.pause();stopVoice();}};
  }
  root.VocabularyMemorySounds={create};
})(globalThis);
