# Devum Custom Widgets — Demo Video

Programmatic 1920×1080 @ 30 fps product launch video for **Custom Widgets in Devum**, built with a deterministic HTML/CSS + **Three.js** WebGL scene engine, **GSAP**/**HyperFrames**-ready structure, AI voiceover (`edge-tts`), and a procedurally synthesized 124 BPM soundtrack (`numpy` + `ffmpeg`).

## Full Documentation

See **[DOCUMENTATION.md](./DOCUMENTATION.md)** for the complete breakdown of packages, design skills (`design-taste-frontend` / `hallmark`), design tokens, positioning concepts, full production pipeline, exact narration script & timings, audio cues, iteration history, and instructions for swapping in real Devum screen recordings.

## What's Inside

```text
devum-demo-video/
├── index.html                  # 8-scene Swiss daylight + Three.js 3D film
├── scripts/
│   ├── generate_vo.py          # Generates AI voiceover clips + timeline.json
│   ├── generate_audio.py       # Synthesizes 124 BPM beat, risers, impacts & ducked mix
│   └── render.py               # Headless Chrome + ffmpeg deterministic MP4 renderer
├── audio/timeline.json         # Scene timing & caption timestamps
├── out/                        # Rendered MP4 output (gitignored)
├── previews/                   # Keyframe PNG previews (gitignored)
├── package.json                # Node deps (three, gsap, hyperframes)
└── requirements.txt            # Python deps (edge-tts, playwright, numpy)
```

## Prerequisites

- **Node.js** 18+
- **Python** 3.10+
- **FFmpeg** on `PATH`
- **Google Chrome** (or Chromium)

## Setup

```bash
npm install
pip install -r requirements.txt
```

## Rebuild the Video

```bash
# 1. Generate voiceover clips and audio/timeline.json
python scripts/generate_vo.py

# 2. Synthesize 124 BPM music, SFX, and ducked master mix
python scripts/generate_audio.py

# 3. Preview 8 keyframe stills in previews/
python scripts/render.py --preview

# 4. Render final 1080p MP4 -> out/devum-custom-widgets-final.mp4
python scripts/render.py
```

## Swapping in Real UI Recordings

Scenes 4 (**Registry & Setup**) and 6 (**Live Playground**) in `index.html` are designed as 16:9 app-shell frames so you can replace their inner panels with `<video>` clips of your real Devum UI whenever ready.

## Scenes (59.2 s)

1. **01 / No Ceiling** — *Devum already builds pages fast. Now there's no ceiling.*
2. **02 / Like Artifacts** — *Like Claude Artifacts. Built inside your real app.*
3. **03 / Build Anything** — Charts, visualizations, form flows, kanban boards, calculators & timelines.
4. **04 / Registry & Prompt** — External Control Registry → Add New → Name & Requirements → Copy Prompt.
5. **05 / Any LLM** — ChatGPT, Claude, or Gemini → 3 quick clarifying decisions → script ready.
6. **06 / Live Playground** — Paste script → instant interactive preview → Save.
7. **07 / Real App Power** — Live data, page connections, themes & languages, permissions, files & alerts, reuse anywhere.
8. **08 / No Ceiling** — *Low-code speed. No ceiling. Build anything in Devum.*
