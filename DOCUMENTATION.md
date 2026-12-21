# Devum Custom Widgets Demo Video — Complete Documentation

Everything used to conceptualize, design, voice, score, render, and verify the **Custom Widgets in Devum** launch video (`out/devum-custom-widgets-final.mp4`, **1920×1080 @ 30 fps**, **59.18 s**, **13.69 MB**).

---

## 1. Tech Stack, Packages & Tools

### Node.js Packages (`package.json`)
| Package | Version | Role |
|---|---|---|
| `three` | `^0.188.0` | Real-time 3D WebGL geometry (isometric ceramic & cobalt module grid in Scene 1, rotating cobalt cube + wireframe cage in Scene 8) |
| `gsap` | `^3.15.1` | Motion/timeline ecosystem installed alongside HyperFrames |
| `hyperframes` | `^0.10.58` | Open-source (Apache 2.0) HTML/CSS/JS video composition framework compatible with deterministic frame-stepping |

### Python Packages (`requirements.txt`)
| Package | Role |
|---|---|
| `edge-tts` | Neural AI text-to-speech voiceover (`en-US-BrianNeural`, with fallback retry chain) |
| `playwright` | Headless Google Chrome automation for deterministic 1920×1080 frame capture & preview stills |
| `numpy` | Procedural stereo audio synthesis (124 BPM beat, bass, arp, risers, sub-impacts, UI clicks, sidechain ducking) |

### System Binaries
| Tool | Version / Role |
|---|---|
| **Google Chrome** | Headless Chromium renderer with ANGLE/SwiftShader software WebGL (`--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`) |
| **FFmpeg / FFprobe** | Audio decoding (`mp3` → `f32le` 48 kHz mono), H.264 High Profile (`crf 17`, `yuv420p`, `+faststart`) video encoding + AAC 192 kbps stereo muxing, and final stream verification |
| **Git** | Local version control (`main` branch) |

### Reference Package Investigated
| Package | Details |
|---|---|
| `devum-widget@1.0.2` (npm) | Inspected solely to ensure the **non-jargon capabilities** shown in Scene 7 accurately reflect real Devum capabilities (live data, search/filter/paging, page events, themes, languages, time zones, permissions, file uploads, dialogs, toasts). **Not referenced or pitched** in the final video. |

### Other Ecosystem Tools & Skills Mentioned / Evaluated
| Tool / Skill | Type | Status | Notes |
|---|---|---|---|
| **HyperFrames** (`hyperframes@0.10.58`) | Video framework (HTML/CSS/GSAP) | Installed in `package.json` | Open-source (Apache 2.0) code-to-video framework matching the deterministic HTML + headless Chrome + FFmpeg architecture |
| **GSAP** (`gsap@3.15.1`) | Animation library | Installed in `package.json` | Installed alongside HyperFrames |
| **3D Web** (`three@0.188.0` / WebGL) | 3D engine | Installed & used | Drives the real-time 3D isometric module grid and closing cube inside `index.html` |
| **Taste Skill** (`design-taste-frontend` v2.5.1) | Agent design skill | Installed locally & applied | Anti-slop palette, typography, and layout principles |
| **Hallmark** (`nutlope/hallmark` v2.0.0) | Agent design skill | Installed globally & applied | Tokenized CSS, zero eyebrows/decorative dots, GPU-only `transform`/`opacity` animations |
| **Remotion** (`remotion@4.0.551`) | React video framework | Available on npm — not used | Deferred because HTML/CSS + Three.js + Playwright/FFmpeg matched HyperFrames' zero-license-constraint workflow and rendered faster with direct DOM control |
| **Motion** (`motion@15.0.3` / Framer Motion) | Animation library | Available on npm — not used | Custom exponential/cubic easing in `index.html` achieved identical deterministic frame-by-frame control without extra bundle overhead |
| **Blender** | 3D modeling & Cycles rendering | Not installed locally — not used | Deferred — Three.js WebGL rendered all needed 3D daylight sculptures cleanly inside Chrome without slow Cycles CPU renders |
| **Open Design** (`open-design`) | Open-source design ecosystem | Not installed locally — not used | Mentioned during planning alongside Taste Skill and Hallmark; covered instead by `design-taste-frontend` + `hallmark` |
| **`devum-widget`** (`@1.0.2` on npm) | Devum widget SDK package | Inspected only — not pitched | Used solely to ground Scene 7's plain-language capabilities |

---

## 2. Design Skills Applied

| Skill | Location | Principles Applied |
|---|---|---|
| **Taste Skill (`design-taste-frontend` v2.5.1)** | `~/.agents/skills/design-taste-frontend/SKILL.md` | Anti-slop frontend standards: zero violet/lavender gradients, restrained cohesive palette, crisp typography hierarchy, one focused idea per screen, generous negative space |
| **Hallmark v2.0.0** (`nutlope/hallmark`) | `~/.agents/skills/hallmark/SKILL.md` | Tokenized `:root` colors/fonts, zero eyebrows or tracked-caps clutter, zero decorative pulsing dots, zero gradient-word headline gimmicks, GPU-only `transform`/`opacity` animations (`scaleX`/`scaleY` for bar charts instead of animating `width`/`height`). *(Security note: Snyk reported a `WARN · MEDIUM` advisory on the third-party repo; only its `SKILL.md` guidelines were read—none of its scripts were executed.)* |

---

## 3. Visual System & Design Tokens

**Theme:** High-contrast **Swiss Daylight Studio** (warm architectural paper, obsidian ink, cobalt primary, emerald confirmation).

```css
:root {
  --bg: #f4f2ec;            /* Warm gallery paper ground */
  --card: #ffffff;          /* Elevated studio cards */
  --panel: #eceae3;         /* Subtle recessed surfaces */
  --code: #f8f7f3;          /* Light-mode code block surface */
  --ink: #0d1016;           /* High-contrast obsidian text */
  --muted: #4b5260;         /* Secondary body copy */
  --dim: #737b8c;           /* Tertiary/strikethrough labels */
  --line: rgba(13, 16, 22, 0.11);
  --cobalt: #0048e8;        /* Primary action & Devum accent */
  --emerald: #047857;       /* Verified, saved, live, positive accent */
  --amber: #c2410c;         /* Chart accent (Pending) */
  --strike: #dc2626;        /* Slashed old-way lines */
  --sans: "Segoe UI Variable Display", "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  --mono: "Cascadia Code", "JetBrains Mono", Consolas, monospace;
}
```

---

## 4. Product Positioning & Creative Concepts

1. **Respect Devum's existing strength:** Devum *already* builds pages fast with low-code drag and drop. Custom Widgets **removes the ceiling** so teams can build anything beyond built-in controls.
2. **"Like Claude Artifacts — built inside your real app":** Everyone immediately understands live preview beside code without needing wireframes first. The key differentiator is that Devum widgets are *not* trapped in a chat sandbox—they connect to real data and pages.
3. **5-minute speed promise:** Replaces *"wireframes and weeks of developer waiting"* with a simple in-app loop.
4. **Zero developer jargon for broad audiences:** Intentionally skips `npm`, `IDE`, `Shadow DOM`, and SDK names in narration and visuals, translating technical features into plain outcomes (e.g., *Real Live Data*, *Connects to Your Page*, *Themes & Languages*, *Enterprise Permissions*).
5. **Bring Your Own LLM + Guided Decisions:** Works with ChatGPT, Claude, or Gemini on the web; the copied prompt makes the AI ask smart clarifying decisions before generating code.
6. **Clip-Ready Architecture:** Scenes 4 (**Registry & Prompt**) and 6 (**Live Playground**) use clean 16:9 app-shell frames so real Devum screen recordings can replace the simulated UI later without redesigning the trailer.

---

## 5. Complete Production Pipeline

```text
1. Script & Storyboard
      ↓  (scripts/generate_vo.py)
2. Neural AI Voiceover (en-US-BrianNeural, rate +13%) + audio/timeline.json
      ↓  (scripts/generate_audio.py)
3. Procedural 124 BPM Soundtrack + Risers/Impacts + UI Click SFX + Sidechain Ducking
      ↓  (index.html)
4. Deterministic 1920×1080 Scene Engine (HTML/CSS + Three.js WebGL via window.setTime(t))
      ↓  (scripts/render.py --preview)
5. Visual QA Pass (inspect 8 keyframe PNG stills across all scenes)
      ↓  (scripts/render.py)
6. Headless Chrome Frame Capture → FFmpeg H.264 + AAC Muxing (image2pipe MJPEG q96)
      ↓  (ffprobe + full video/audio playback review)
7. Final Verified Output → out/devum-custom-widgets-final.mp4
```

### Key Engineering Details
- **Phonetic pronunciation fix:** `edge-tts` initially pronounced `"Devum"` as *"DEE-vum"*. The voiceover script uses phonetic `"Dehvum"` **only** in the TTS input text while keeping exact `"Devum"` in every on-screen caption.
- **Deterministic frame stepping:** `index.html` exposes `window.setTime(t)` driven purely by timestamp `t` (in seconds), guaranteeing zero dropped frames, zero animation drift, and reproducible renders.
- **GPU-safe animations:** Bar fills and progress bars animate via `transform: scaleX(...)` / `scaleY(...)` rather than `width`/`height` for crisp compositing.
- **Fast O(N) sidechain ducking:** `scripts/generate_audio.py` uses a prefix-sum (`np.cumsum`) moving average (~200 ms window) to duck the 124 BPM music bed cleanly under narration in milliseconds instead of slow direct convolution.
- **Streaming pipe encoding:** `scripts/render.py` streams JPEG frames directly to `ffmpeg`'s `stdin` (`image2pipe`) to avoid writing 1,775 temporary PNGs to disk.
- **Local HTTP server for WebGL + ES modules:** `render.py` spins up a silent `127.0.0.1` server on an ephemeral port so `import * as THREE from './node_modules/three/build/three.module.js'` loads cleanly without `file://` CORS restrictions.

---

## 6. Final Script, Timings & Captions (`59.18 s`)

Voice: **`en-US-BrianNeural`** · Rate: **`+13%`** · Music: **`124 BPM`** (Amaj → F#m → D → E)

| # | Scene | Window | VO Duration | Narration (exact spoken text) | On-Screen Captions |
|---|---|---|---|---|---|
| 1 | `01 / No Ceiling` | `0.00–8.33 s` | `7.63 s` | "Dehvum already lets you build pages fast with drag and drop. Now there's no ceiling. Build anything beyond built-in controls — in five minutes." | • `Devum already builds pages fast with drag and drop.`<br>• `Now there's no ceiling. Build anything beyond built-in controls — in 5 minutes.` |
| 2 | `02 / Like Artifacts` | `8.33–15.64 s` | `6.79 s` | "Forget wireframes and weeks of developer waiting. It works just like Claude Artifacts — except it lives right inside your real Dehvum app." | • `Forget wireframes and weeks of developer waiting.`<br>• `It works just like Claude Artifacts — right inside your real Devum app.` |
| 3 | `03 / Build Anything` | `15.64–24.06 s` | `7.92 s` | "Interactive charts and visualizations. Complex form flows. Kanban boards, approval queues, live calculators, and custom timelines." | • `Interactive charts, visualizations, and complex form flows.`<br>• `Kanban boards, approval queues, live calculators, and timelines.` |
| 4 | `04 / Registry & Prompt` | `24.06–30.44 s` | `5.88 s` | "Open the External Control Registry and click Add New. Enter a name, describe what you need, and hit Copy Prompt." | • `Open the External Control Registry and click Add New.`<br>• `Enter a name, describe what you need, and hit Copy Prompt.` |
| 5 | `05 / Any LLM` | `30.44–37.92 s` | `6.96 s` | "Paste it into ChatGPT, Claude, or Gemini — your choice. Answer a few smart questions, and boom — your widget script is ready." | • `Paste it into ChatGPT, Claude, or Gemini — your choice.`<br>• `Answer a few smart questions, and boom — your script is ready.` |
| 6 | `06 / Live Playground` | `37.92–44.80 s` | `6.36 s` | "Paste it back into the builder and watch the live playground come alive instantly. Click around, test it live, and hit Save." | • `Paste it back and watch the live playground come alive instantly.`<br>• `Click around, test it live, and hit Save.` |
| 7 | `07 / Real App Power` | `44.80–53.84 s` | `8.50 s` | "Not a toy. It works on live data with search, filtering, and paging. It matches your themes and languages, respects permissions, and connects to your whole page." | • `Not a toy — live data with search, filtering, and paging.`<br>• `Matches themes and languages, respects permissions, connects to your page.` |
| 8 | `08 / No Ceiling` | `53.84–59.18 s` | `3.48 s` | "Low-code speed. No ceiling. Build anything in Dehvum." | • `Low-code speed. No ceiling. Build anything in Devum.` |

### Key Audio Cues (`scripts/generate_audio.py`)
- **Risers + Sub-Impacts:** Intro (`0.05 s`), Scene 2 drop (`8.33 s`), Scene 3 montage (`15.64 s`), Scene 6 playground (`37.92 s`), Scene 8 close (`53.84 s`)
- **UI Clicks:** Add New (`24.06 s + 26%`), Copy Prompt (`24.06 s + 78%`), 3 LLM decisions (`30.44 s + 38% / 52% / 66%`), Playground bar click (`37.92 s + 58%`), Save (`37.92 s + 80%`)
- **Beat Drop:** Full 124 BPM kick, clap, open/closed hats, and 8th-note synth bass kick in on Scene 2 (`8.33 s`) and fade cleanly `2.0 s` before the end.

---

## 7. Verified Output Specs

| Property | Value |
|---|---|
| Video Codec | H.264 (`libx264`, High Profile, Level 4.2, `crf 17`, `+faststart`) |
| Resolution & FPS | `1920×1080` @ `30/1 fps` (`1,775` frames) |
| Audio Codec | AAC stereo, `48000 Hz`, `192 kbps` |
| Duration | `59.17 s` |
| File Size | `13.69 MB` (`14,358,901 bytes`) |
| Average Bitrate | `~1.94 Mbps` |

---

## 8. Iteration History (How We Got Here)

| Cut | Duration | Direction | Key Lesson / Change |
|---|---|---|---|
| **v1** | `72.8 s` | Dark obsidian SDK demo | Grounded in `devum-widget` npm package; identified `"DEE-vum"` TTS issue |
| **v2** | `47.9 s` | Swiss daylight + Three.js 3D | Applied Taste Skill + Hallmark, fixed phonetic `"Dehvum"` pronunciation, shifted to real External Control Registry → Prompt → LLM → Playground flow |
| **v3** | `50.6 s` | Swiss daylight, zero npm | Added External Control Registry listing page (`Add New`), removed all npm/CLI references |
| **Hype** | `52.2 s` | Dark obsidian 124 BPM trailer | Introduced *"5 minutes"*, *"Like Claude Artifacts"*, red-slashed wireframes, driving electronic beat, risers & sub-impacts |
| **Final** | `59.18 s` | **Swiss daylight + 3D + 124 BPM hype** | Combined the best of all cuts: zero jargon (no npm, IDE, or Shadow DOM), *"no ceiling"* positioning honoring Devum's existing drag-and-drop builder, *"Build Anything"* montage, and plain-language real-app power grid |

---

## 9. Swapping in Real Devum Screen Recordings Later

When you record short silent clips of your real Devum UI (`1080p`, 16:9, browser zoom ~100–110%, bookmarks hidden):

1. `registry.mp4` (~4 s) — External Control Registry listing → click **Add New**
2. `setup.mp4` (~5 s) — Enter **Name** + **Requirements** → click **Copy Prompt**
3. `playground.mp4` (~7 s) — Paste generated JS → live preview renders → interact → click **Save**

Save them under `assets/` and replace the inner DOM of `#s4-list`, `#s4-form`, and `#s6-shell` in `index.html` with `<video>` elements synced inside `window.setTime(t)` (e.g. `video.currentTime = localTime`), then re-run `python scripts/render.py`.
