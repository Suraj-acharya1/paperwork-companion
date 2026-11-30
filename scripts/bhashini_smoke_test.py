"""Step 2 of the plan: one ASR -> NMT -> TTS call.
  export BHASHINI_USER_ID=... BHASHINI_ULCA_API_KEY=...
  python scripts/bhashini_smoke_test.py sample_kn.wav kn
Writes out_tts.wav. If this fails, check the endpoint/payload against Bhashini's current developer docs."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.bhashini import Bhashini

def main():
    wav_path, lang = sys.argv[1], sys.argv[2]
    b = Bhashini()
    text = b.asr(open(wav_path, "rb").read(), lang); print("ASR :", text)
    en = b.translate(text, lang, "en"); print("NMT :", en)
    open("out_tts.wav", "wb").write(b.tts(en, "en")); print("TTS : wrote out_tts.wav")

if __name__ == "__main__":
    main()
