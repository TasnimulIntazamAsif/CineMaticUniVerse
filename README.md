<h1 align="center">🎬 CineMaticUniVerse</h1>

<p align="center">
  <b>CineMaticUniVerse</b> হলো কোড দিয়ে বানানো সিনেমাটিক ডকুমেন্টারি ফিল্মের একটি সংগ্রহ — কোনো জেনারেটেড ভিডিও নেই, প্রতিটি ফ্রেম Python (Skia) দিয়ে আঁকা। / A collection of cinematic documentary films built entirely from code — no generated video, every frame drawn in Python (Skia).
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-24292f?style=flat" alt="MIT License" /></a>
  <a href="https://github.com/TasnimulIntazamAsif/CineMaticUniVerse"><img src="https://img.shields.io/badge/films-1-24292f?style=flat" alt="Films: 1" /></a>
</p>

---

## 📁 What's inside / ভিতরে যা আছে

| Folder | Description |
| ------ | ----------- |
| [`retail-history/`](retail-history/) | **THE STORE** — খুচরা ব্যবসার ২ মিনিটের ইতিহাস নিয়ে একটি ডকুমেন্টারি ফিল্ম / *THE STORE*: a two-minute documentary on the history of retail, from Trajan's Market in 110 AD to the phone in your pocket. |
| [`cinematic-skill/`](cinematic-skill/) | The **Cinematic Skill** (vendored copy of [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill)) — the agent workflow and rendering engine that builds these films: script → voice → images → scene → render. |
| `main.py` | PyCharm starter placeholder. |

---

## 🎥 THE STORE — a two-minute history of retail

**retail-history/** হলো এই রেপোর প্রথম ফিল্ম — *THE STORE*: Memphis-এর ১৯১৬ সালের Piggly Wiggly থেকে শুরু করে আজকের ই-কমার্স পর্যন্ত খুচরা ব্যবসার গল্প।

- **26 narrated beats, 1:59 total** — timed to the narration line by line ([`beats.md`](retail-history/beats.md))
- **One continuous camera move** over one designed wall: a world map from North America to the Bosphorus — stamps slam, highlighters swipe, counters roll up on the exact word the narrator says ([`scene.py`](retail-history/scene.py))
- **Real public-domain photos** from Wikimedia Commons, each with its licence recorded ([`credits.md`](retail-history/credits.md))
- **Narration:** Google Gemini TTS (voice "Charon"); **sound effects:** synthesised in code, nothing to license
- **Render:** 4K-capable Skia pipeline, parallel and memory-aware; 1080p master and burned-in-captions versions

| File | What it is |
| ---- | ---------- |
| `script.json` | The full script: narration, what the camera shows, what text is typed |
| `beats.md` | The beat table — every line's timing, hero and typed text |
| `scene.py` | The film itself: item placement, camera keys, everything drawn in code |
| `photos.json` / `credits.md` | Image sources, credits and licences |
| `map.json` | World map definition, places and route |
| `audio/` | Narration, SFX, final mix and timing |
| `out/` | Rendered stills, SRT and the final MP4s *(kept local — too large for GitHub)* |

### ▶️ Re-render the film

```bash
pip install -r cinematic-skill/requirements.txt   # skia-python, numpy, pillow (ffmpeg on PATH)
cd cinematic-skill/skills/cinematic-film/scripts
python check_setup.py
python render.py --project ../../../../retail-history --size 1920x1080 \
    --out ../../../../retail-history/out/the_store_1080p.mp4 \
    --audio ../../../../retail-history/audio/mix.m4a
```

The full pipeline (research → script → voice → images → scene → review → sound → finish) is the Cinematic Skill's workflow; see [`cinematic-skill/README.md`](cinematic-skill/README.md).

---

## 📦 Adding more films / নতুন ফিল্ম যোগ করা

Every new film is its own project folder alongside `retail-history/`. Ask your coding agent for something like *"a 90 second documentary about the Wright brothers"* — the skill writes the script, records a voice, finds public-domain photos with their licences, and builds one continuous camera move over a single designed world.

## 📄 License

[MIT](LICENSE) © 2026 Tasnimul Intazam Asif

*THE STORE* uses public-domain photographs from Wikimedia Commons — full credits in [`retail-history/credits.md`](retail-history/credits.md). The Cinematic Skill is MIT-licensed, © exploraX.
