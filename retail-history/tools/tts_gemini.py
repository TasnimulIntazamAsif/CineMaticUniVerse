"""Gemini TTS for tts_say.py --cmd:  python tools/tts_gemini.py {txt} {out}
Reads the API key from the GEMINI_API_KEY environment variable (never stored in the project).
GEMINI_TTS_MODEL / GEMINI_TTS_VOICE override the model and voice."""
import base64, json, os, sys, urllib.request, wave

MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
VOICE = os.environ.get("GEMINI_TTS_VOICE", "Charon")
txt, out = sys.argv[1], sys.argv[2]
paras = [p.strip() for p in open(txt, encoding="utf-8").read().split("\n\n") if p.strip()]
direction = ("Read aloud in a confident, warm, brisk documentary narrator voice, "
             "pausing about one second between paragraphs")
body = {"contents": [{"parts": [{"text": "\n\n".join(paras)}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                             data=json.dumps(body).encode(), method="POST",
                             headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
with urllib.request.urlopen(req, timeout=300) as r:
    d = json.load(r)
pcm = b"".join(base64.b64decode(p["inlineData"]["data"]) for p in d["candidates"][0]["content"]["parts"] if "inlineData" in p)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
