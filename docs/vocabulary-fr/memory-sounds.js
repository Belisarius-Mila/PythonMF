/* Non-blocking sound effects for a pexeso board. */
(function(root){
  'use strict';
  function create(win,random=Math.random){
    if(typeof win.Audio!=='function')return {tap(){},feedback(){},stop(){}};
    const tap=new win.Audio(new URL('memory-sounds/tap.mp3',win.location.href).href);
    const feedback=new win.Audio();
    tap.preload='auto';
    tap.volume=.4;
    feedback.volume=.5;
    function play(audio){
      try{
        audio.currentTime=0;
        Promise.resolve(audio.play()).catch(()=>{});
      }catch(_){}
    }
    return {
      tap(){play(tap);},
      feedback(matched){
        feedback.src=new URL(`memory-sounds/${matched?'match':'miss'}-${1+Math.floor(random()*6)}.mp3`,win.location.href).href;
        play(feedback);
      },
      stop(){tap.pause();feedback.pause();},
    };
  }
  root.VocabularyMemorySounds={create};
})(globalThis);
