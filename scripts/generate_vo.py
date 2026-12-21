from pathlib import Path
import asyncio
import json
import os
import subprocess
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = str(ROOT / "audio")
os.makedirs(OUT_DIR, exist_ok=True)

VOICE = "en-US-BrianNeural"
RATE = "+13%"

# Phonetic "Dehvum" for TTS only; captions always show exact "Devum".
SCENES = [
    {
        "id": "s1_hook",
        "title": "01 / No Ceiling",
        "text": "Dehvum already lets you build pages fast with drag and drop. Now there's no ceiling. Build anything beyond built-in controls — in five minutes.",
        "captions": [
            (0.00, 0.44, "Devum already builds pages fast with drag and drop."),
            (0.44, 1.00, "Now there's no ceiling. Build anything beyond built-in controls — in 5 minutes."),
        ],
        "lead_pad": 0.40,
        "tail_pad": 0.30,
    },
    {
        "id": "s2_artifacts",
        "title": "02 / Like Artifacts",
        "text": "Forget wireframes and weeks of developer waiting. It works just like Claude Artifacts — except it lives right inside your real Dehvum app.",
        "captions": [
            (0.00, 0.42, "Forget wireframes and weeks of developer waiting."),
            (0.42, 1.00, "It works just like Claude Artifacts — right inside your real Devum app."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.30,
    },
    {
        "id": "s3_montage",
        "title": "03 / Build Anything",
        "text": "Interactive charts and visualizations. Complex form flows. Kanban boards, approval queues, live calculators, and custom timelines.",
        "captions": [
            (0.00, 0.48, "Interactive charts, visualizations, and complex form flows."),
            (0.48, 1.00, "Kanban boards, approval queues, live calculators, and timelines."),
        ],
        "lead_pad": 0.20,
        "tail_pad": 0.30,
    },
    {
        "id": "s4_registry",
        "title": "04 / Registry & Prompt",
        "text": "Open the External Control Registry and click Add New. Enter a name, describe what you need, and hit Copy Prompt.",
        "captions": [
            (0.00, 0.44, "Open the External Control Registry and click Add New."),
            (0.44, 1.00, "Enter a name, describe what you need, and hit Copy Prompt."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.28,
    },
    {
        "id": "s5_llm",
        "title": "05 / Any LLM",
        "text": "Paste it into ChatGPT, Claude, or Gemini — your choice. Answer a few smart questions, and boom — your widget script is ready.",
        "captions": [
            (0.00, 0.48, "Paste it into ChatGPT, Claude, or Gemini — your choice."),
            (0.48, 1.00, "Answer a few smart questions, and boom — your script is ready."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.30,
    },
    {
        "id": "s6_playground",
        "title": "06 / Live Playground",
        "text": "Paste it back into the builder and watch the live playground come alive instantly. Click around, test it live, and hit Save.",
        "captions": [
            (0.00, 0.56, "Paste it back and watch the live playground come alive instantly."),
            (0.56, 1.00, "Click around, test it live, and hit Save."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.30,
    },
    {
        "id": "s7_enterprise",
        "title": "07 / Real App Power",
        "text": "Not a toy. It works on live data with search, filtering, and paging. It matches your themes and languages, respects permissions, and connects to your whole page.",
        "captions": [
            (0.00, 0.48, "Not a toy — live data with search, filtering, and paging."),
            (0.48, 1.00, "Matches themes and languages, respects permissions, connects to your page."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.32,
    },
    {
        "id": "s8_close",
        "title": "08 / No Ceiling",
        "text": "Low-code speed. No ceiling. Build anything in Dehvum.",
        "captions": [
            (0.00, 1.00, "Low-code speed. No ceiling. Build anything in Devum."),
        ],
        "lead_pad": 0.26,
        "tail_pad": 1.60,
    },
]

def get_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    ).strip()
    return float(out)

async def synthesize_with_retry(text: str, mp3_path: str):
    voices = [VOICE, "en-US-AndrewMultilingualNeural", "en-US-ChristopherNeural"]
    last_err = None
    for attempt in range(4):
        v = voices[min(attempt, len(voices) - 1)]
        try:
            comm = edge_tts.Communicate(text, v, rate=RATE)
            with open(mp3_path, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
            if os.path.getsize(mp3_path) > 1000:
                return v
        except Exception as e:
            last_err = e
            await asyncio.sleep(1.2 * (attempt + 1))
    raise last_err

async def main():
    timeline = []
    cursor = 0.0
    for scene in SCENES:
        mp3_path = os.path.join(OUT_DIR, f"{scene['id']}.mp3")
        used = await synthesize_with_retry(scene["text"], mp3_path)
        dur = get_duration(mp3_path)
        start = cursor
        vo_start = start + scene["lead_pad"]
        vo_end = vo_start + dur
        end = vo_end + scene["tail_pad"]
        caps = [
            {"start": round(vo_start + f0 * dur, 3), "end": round(vo_start + f1 * dur, 3), "text": text}
            for f0, f1, text in scene["captions"]
        ]
        timeline.append({
            "id": scene["id"], "title": scene["title"], "file": mp3_path,
            "start": round(start, 3), "vo_start": round(vo_start, 3),
            "vo_end": round(vo_end, 3), "vo_duration": round(dur, 3),
            "end": round(end, 3), "duration": round(end - start, 3),
            "captions": caps,
        })
        cursor = end
        print(f"{scene['id']} ({used}): vo={dur:.2f}s  [{start:.2f}s -> {end:.2f}s] ({end-start:.2f}s)", flush=True)

    out_json = os.path.join(OUT_DIR, "timeline.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"total_duration": round(cursor, 3), "scenes": timeline}, f, indent=2)
    print(f"\nTOTAL DURATION: {cursor:.2f}s -> {out_json}", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
