"""
GridMind Voice Companion
Multilingual voice assistant for English, Kannada, and Hindi.
Run: python voice/assistant.py --lang kn
"""
import importlib
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from engine.translator import translate_text


def try_import(module_name: str):
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None

RESPONSES = {
    "load": {
        "en": "Current grid load is 847 MW — 82% of capacity. Koramangala CRITICAL at 92%. BTM at 88%. Load shedding recommended tonight.",
        "kn": "ಪ್ರಸ್ತುತ ಗ್ರಿಡ್ ಲೋಡ್ 847 MW — 82% ಸಾಮರ್ಥ್ಯ. ಕೋರಮಂಗಲ 92% ಗಂಭೀರ ಸ್ಥಿತಿಯಲ್ಲಿದೆ.",
        "hi": "वर्तमान ग्रिड लोड 847 MW — 82% क्षमता। कोरमंगला 92% पर CRITICAL है।",
    },
    "theft": {
        "en": "7 active theft alerts. Meter KRM-2847 highest risk — 82% drop, 94% SHAP confidence. ₹2.3L monthly risk. Inspector dispatched.",
        "kn": "7 ಸಕ್ರಿಯ ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆ. ಮೀಟರ್ KRM-2847 ಅತ್ಯಂತ ಅಪಾಯ. ₹2.3 ಲಕ್ಷ ನಷ್ಟ.",
        "hi": "7 सक्रिय चोरी अलर्ट। KRM-2847 सबसे ज़्यादा जोखिम — ₹2.3L मासिक नुकसान।",
    },
    "forecast": {
        "en": "Tonight's peak: 1,420 MW at 7-8 PM. Koramangala, BTM, Electronic City highest risk. Load shedding from 6 PM.",
        "kn": "ಇಂದು ರಾತ್ರಿ ಗರಿಷ್ಠ 1,420 MW — 7-8 PM. ಲೋಡ್ ಶೆಡ್ಡಿಂಗ್ ಸಂಜೆ 6 ರಿಂದ.",
        "hi": "आज रात पीक 1,420 MW — 7-8 PM। शाम 6 बजे से लोड शेडिंग।",
    },
    "transformer": {
        "en": "TX-01 Koramangala 94% CRITICAL. TX-02 BTM 76% WARNING. TX-04 and TX-05 healthy below 55%.",
        "kn": "TX-01 ಕೋರಮಂಗಲ 94% ಗಂಭೀರ. TX-02 BTM 76% ಎಚ್ಚರಿಕೆ. TX-04, TX-05 ಆರೋಗ್ಯಕರ.",
        "hi": "TX-01 कोरमंगला 94% CRITICAL। TX-02 BTM 76% WARNING। TX-04, TX-05 स्वस्थ।",
    },
    "roi": {
        "en": "This month: 12 confirmed cases, ₹18.4L recovered. Annual projection: ₹2.2 Crore.",
        "kn": "ಈ ತಿಂಗಳು: 12 ಪ್ರಕರಣ, ₹18.4 ಲಕ್ಷ ಮರಳಿ ಪಡೆದಿದೆ.",
        "hi": "इस महीने: 12 केस, ₹18.4L वसूल।",
    },
    "default": {
        "en": "I can help with: grid load, theft alerts, transformer health, demand forecasts, and ROI.",
        "kn": "ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ: ಲೋಡ್, ಕಳ್ಳತನ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್, ಮುನ್ಸೂಚನೆ.",
        "hi": "मैं मदद कर सकता हूं: लोड, चोरी, ट्रांसफार्मर, पूर्वानुमान।",
    }
}

KEYWORDS = {
    "load":        ["load","grid","power","ಲೋಡ್","ग्रिड","लोड"],
    "theft":       ["theft","steal","bypass","ಕಳ್ಳತನ","चोरी","alert"],
    "forecast":    ["forecast","predict","peak","tonight","ಮುನ್ಸೂಚನೆ","पूर्वानुमान"],
    "transformer": ["transformer","tx","asset","health","ಟ್ರಾನ್ಸ್","ट्रांसफार्मर"],
    "roi":         ["roi","revenue","money","recover","ಆದಾಯ","राजस्व"],
}


def get_response(query: str, lang: str = "en") -> str:
    q = query.lower()
    for cat, kws in KEYWORDS.items():
        if any(kw in q for kw in kws):
            r = RESPONSES.get(cat, RESPONSES["default"])
            return r.get(lang, translate_text(r["en"], lang))
    r = RESPONSES["default"]
    return r.get(lang, translate_text(r["en"], lang))


def run_assistant(lang: str = "en"):
    print("\n" + "="*55)
    print("  ⚡ GridMind Voice Assistant")
    print(f"  Language: {lang}  |  Type 'exit' to quit")
    print("="*55 + "\n")

    whisper_model = None
    whisper = try_import("whisper")
    if whisper:
        try:
            print("[Whisper] Loading tiny model...")
            whisper_model = whisper.load_model("tiny")
            print("[Whisper] Ready ✓")
        except Exception:
            print("[Voice] Whisper model load failed. Running in text mode.")
            whisper_model = None
    else:
        print("[Voice] Whisper not installed. Running in text mode.")

    while True:
        try:
            if whisper_model:
                input("\n🎤 Press Enter to record (3 sec)...")
                try:
                    sd = try_import("sounddevice")
                    np = try_import("numpy")
                    wav = try_import("scipy.io.wavfile")
                    import tempfile
                    if not sd or not np or not wav:
                        raise ImportError("Recording support missing")
                    print("🔴 Recording...")
                    sr, dur = 16000, 3
                    rec = sd.rec(int(dur*sr), samplerate=sr, channels=1, dtype="float32")
                    sd.wait()
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                        wav.write(tmp.name, sr, (rec*32767).astype("int16"))
                        result = whisper_model.transcribe(tmp.name,
                                    language=lang if lang != "en" else None)
                        query = result["text"].strip()
                        os.unlink(tmp.name)
                    print(f"📝 Heard: {query}")
                except Exception:
                    query = input("You (type): ").strip()
            else:
                query = input("You: ").strip()

            if not query or query.lower() == "exit":
                print("GridMind: Goodbye! ನಮಸ್ಕಾರ! अलविदा!")
                break

            resp = get_response(query, lang)
            print(f"\n🤖 GridMind: {resp}\n")

            pyttsx3 = try_import("pyttsx3")
            if pyttsx3:
                try:
                    e = pyttsx3.init()
                    e.say(resp); e.runAndWait()
                except Exception:
                    pass

        except KeyboardInterrupt:
            print("\nSession ended.")
            break


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--lang", default="en", choices=["en","kn","hi"])
    args = p.parse_args()
    run_assistant(lang=args.lang)