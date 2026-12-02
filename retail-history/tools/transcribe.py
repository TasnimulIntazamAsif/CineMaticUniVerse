import base64, json, os, sys, urllib.request
b = base64.b64encode(open(sys.argv[1], "rb").read()).decode()
body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": b}},
        {"text": "Transcribe this audio word for word. Mark every silence longer than 0.6 s as [pause]."}]}]}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
print(json.load(urllib.request.urlopen(req, timeout=300))["candidates"][0]["content"]["parts"][0]["text"])
