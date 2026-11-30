"""Server-side voice backends. Browser speech (Web Speech API) is handled client-side and needs no key.
Bhashini is used for ASR/TTS only when keys are set; otherwise callers get a clear 'key not set'."""
from .config import bhashini_configured
from .bhashini import Bhashini

class KeyNotSet(RuntimeError): pass

class Voice:
    def __init__(self):
        self.bhashini = Bhashini() if bhashini_configured() else None

    @property
    def available(self): return self.bhashini is not None

    def transcribe(self, wav: bytes, lang: str) -> str:
        if not self.bhashini: raise KeyNotSet("Bhashini key not set")
        return self.bhashini.asr(wav, lang)

    def speak(self, text: str, lang: str) -> bytes:
        if not self.bhashini: raise KeyNotSet("Bhashini key not set")
        return self.bhashini.tts(text, lang)
