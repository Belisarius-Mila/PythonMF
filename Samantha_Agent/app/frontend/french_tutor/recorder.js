/* Explicit recording only. Audio stays in memory until the user asks for transcription. */
'use strict';
function createFrenchRecorder({mediaDevices, Recorder, onState, timers = globalThis, maxBytes = 6 * 1024 * 1024}) {
  let serial = 0, stream = null, recorder = null, chunks = [], size = 0, timer = null, permissionTimer = null;
  let recording = false, blob = null;
  const clear = () => { if (timer !== null) timers.clearTimeout(timer); if (permissionTimer !== null) timers.clearTimeout(permissionTimer); timer = permissionTimer = null; };
  const tracks = s => { if (s) for (const track of s.getTracks()) track.stop(); };
  function cancel() {
    serial++; clear(); tracks(stream); stream = null;
    if (recorder && recorder.state !== 'inactive') { recorder.onstop = null; recorder.stop(); }
    recorder = null; chunks = []; blob = null; recording = false; onState({status:'idle'});
  }
  async function start() {
    cancel(); const token = serial; onState({status:'permission'});
    permissionTimer = timers.setTimeout(() => { if (token === serial) { cancel(); onState({status:'error', message:'Povolení mikrofonu nepřišlo. Zkus ho povolit v prohlížeči.'}); } }, 20000);
    try {
      const granted = await mediaDevices.getUserMedia({audio:{echoCancellation:true, noiseSuppression:true}, video:false});
      if (token !== serial) { tracks(granted); return; }
      clear(); stream = granted;
      const mime = ['audio/webm;codecs=opus','audio/mp4','audio/webm'].find(t => Recorder.isTypeSupported(t));
      if (!mime) throw new Error('Prohlížeč neumí podporovanou zvukovou nahrávku.');
      recorder = new Recorder(stream, {mimeType:mime}); size = 0; chunks = [];
      recorder.ondataavailable = event => {
        if (token !== serial || !event.data.size) return;
        size += event.data.size;
        if (size > maxBytes) { cancel(); onState({status:'error',message:'Nahrávka přesáhla 6 MB. Nic nebylo odesláno.'}); return; }
        chunks.push(event.data);
      };
      recorder.onstop = () => {
        if (token !== serial) return;
        clear(); tracks(stream); stream = null; recording = false;
        blob = new Blob(chunks,{type:recorder.mimeType || mime}); chunks = [];
        onState({status:'ready',blob});
      };
      recorder.onerror = () => { cancel(); onState({status:'error',message:'Nahrávání se nezdařilo. Nic nebylo odesláno.'}); };
      recorder.start(250); recording = true; onState({status:'recording'});
      timer = timers.setTimeout(stop,60000);
    } catch (error) {
      if (token !== serial) return;
      cancel(); onState({status:'error',message:error.message || 'Mikrofon není dostupný.'});
    }
  }
  function stop() { if (recording && recorder) { clear(); recorder.stop(); } }
  return {start, stop, cancel, getBlob:() => blob};
}
if (typeof module !== 'undefined') module.exports = {createFrenchRecorder};
if (typeof window !== 'undefined') window.FrenchTutorRecorder = createFrenchRecorder;
