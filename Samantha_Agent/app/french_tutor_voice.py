"""Bounded explicit voice calls, no retries and no archived microphone audio."""
import io
import os
import shutil
import subprocess
import wave
from pathlib import Path

from app.speech.transcribe import normalize_mime_type, decode_audio_base64, load_openai_api_key, DEFAULT_TRANSCRIBE_MODEL
from app.speech.azure_tts_mp3 import synthesize_azure_tts_mp3_sync, CharacterBudget
from app.french_tutor_protocol import TutorError

MAX_SECONDS = 60
MAX_BYTES = 6 * 1024 * 1024


def decoder_path():
    found=shutil.which('ffmpeg')
    if found:return found
    # GUI launchd jobs normally inherit only the system PATH. Do not mutate it.
    for name in ('/opt/homebrew/bin/ffmpeg','/usr/local/bin/ffmpeg'):
        if Path(name).is_file() and os.access(name,os.X_OK):return name
    return None


class FrenchTutorVoice:
    def __init__(self, *, env_path=None, client_factory=None, decoder=None, synthesizer=None):
        self.env_path=env_path or Path(__file__).resolve().parents[1]/'.env'
        self.client_factory=client_factory;self.decoder=decoder;self.synthesizer=synthesizer

    def capabilities(self):
        from dotenv import dotenv_values
        import os
        env={**dotenv_values(self.env_path),**os.environ}
        return {'microphone':bool(env.get('OPENAI_API_KEY') and decoder_path()),
                'speech_available':bool(env.get('AZURE_SPEECH_KEY') and env.get('AZURE_SPEECH_REGION'))}

    def decode(self, raw):
        if self.decoder:return self.decoder(raw)
        executable=decoder_path()
        if not executable:raise TutorError('Pro přepis chybí zvukový dekodér.')
        try:
            result=subprocess.run([executable,'-v','error','-nostdin','-i','pipe:0','-t','61','-vn',
                '-ac','1','-ar','16000','-f','s16le','pipe:1'],input=raw,capture_output=True,timeout=20,check=False)
        except Exception:raise TutorError('Nahrávku nelze bezpečně načíst.') from None
        if result.returncode or not result.stdout:raise TutorError('Nahrávka nemá čitelnou zvukovou stopu.')
        if len(result.stdout)>MAX_SECONDS*32000:raise TutorError('Nahrávka je delší než 60 sekund. Přepis nebyl odeslán.')
        wav=io.BytesIO()
        with wave.open(wav,'wb') as out:
            out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(result.stdout)
        return wav.getvalue()

    def transcribe(self, audio_base64, mime_type):
        normalize_mime_type(mime_type)
        raw=decode_audio_base64(audio_base64,max_bytes=MAX_BYTES)
        wav=self.decode(raw)
        if self.client_factory:client=self.client_factory()
        else:
            from openai import OpenAI
            client=OpenAI(api_key=load_openai_api_key(self.env_path),max_retries=0,timeout=60)
        try:
            answer=client.audio.transcriptions.create(model=DEFAULT_TRANSCRIBE_MODEL,
                file=('reponse.wav',wav,'audio/wav'),response_format='json',extra_body={'languages':['fr']})
            text=str(getattr(answer,'text','') or '').strip()
            if not text or len(text)>2000:raise ValueError('invalid transcript')
            return {'text':text,'language':'fr','model':DEFAULT_TRANSCRIBE_MODEL}
        except Exception:
            raise RuntimeError('Přepis nemá potvrzený výsledek; původní nahrávku automaticky neposílám znovu.') from None
        finally:
            if hasattr(client,'close'):client.close()

    def speak(self,text):
        if self.synthesizer:return self.synthesizer(text)
        return synthesize_azure_tts_mp3_sync(text,voice='fr-FR-HenriNeural',rate='-10%',
            budget=CharacterBudget(limit=10000),env_path=self.env_path)
