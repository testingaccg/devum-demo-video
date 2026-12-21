import asyncio
import json
import os
import subprocess
import edge_tts

OUT_DIR = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-hype\audio"
os.makedirs(OUT_DIR, exist_ok=True)

VOICE = "en-US-BrianNeural"
RATE = "+14%"

# Phonetic "Dehvum" for TTS only; captions always show exact "Devum".
SCENES = [
    {
        "id": "s1_slam",
        "title": "01 / No More Waiting",
        "text": "Forget wireframes. Forget waiting weeks for a custom UI. You can now build a working custom control inside Dehvum — in five minutes.",
        "captions": [
            (0.00, 0.42, "Forget wireframes. Forget waiting weeks for a custom UI."),
            (0.42, 1.00, "Build a working custom control inside Devum — in 5 minutes."),
        ],
        "lead_pad": 0.45,
        "tail_pad": 0.35,
    },
    {
        "id": "s2_artifact",
        "title": "02 / Like Artifacts",
        "text": "Think of it like Claude Artifacts — except it doesn't live trapped in a chat window. It connects directly to your real Dehvum app.",
        "captions": [
            (0.00, 0.56, "Think of it like Claude Artifacts — except it's never trapped in a chat."),
            (0.56, 1.00, "It connects directly to your real Devum app."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.38,
    },
    {
        "id": "s3_registry",
        "title": "03 / Registry & Prompt",
        "text": "Open the External Control Registry and click Add New. Enter a name, describe what you want below it, and hit Copy Prompt.",
        "captions": [
            (0.00, 0.42, "Open the External Control Registry and click Add New."),
            (0.42, 1.00, "Enter a name, describe what you want, and hit Copy Prompt."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.32,
    },
    {
        "id": "s4_llm",
        "title": "04 / Any LLM You Want",
        "text": "Paste it into ChatGPT, Claude, or Gemini — your call. Instead of guessing, it asks a few smart questions. Answer them, and boom — your widget script is ready.",
        "captions": [
            (0.00, 0.38, "Paste it into ChatGPT, Claude, or Gemini — your call."),
            (0.38, 0.72, "Instead of guessing, it asks a few smart questions."),
            (0.72, 1.00, "Answer them, and boom — your widget script is ready."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.35,
    },
    {
        "id": "s5_playground",
        "title": "05 / Instant Preview",
        "text": "Paste it back into the builder, and watch the live playground come alive instantly — just like an artifact. Click around, test it live, and hit Save.",
        "captions": [
            (0.00, 0.58, "Paste it back and watch the live playground come alive — just like an artifact."),
            (0.58, 1.00, "Click around, test it live, and hit Save."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.36,
    },
    {
        "id": "s6_drop",
        "title": "06 / Drag & Drop Live",
        "text": "Safely isolated inside Shadow DOM, your widget shows up right in Page Builder. Drag it in, drop it live, and watch it react to real data.",
        "captions": [
            (0.00, 0.48, "Safely isolated in Shadow DOM, it's ready in Page Builder."),
            (0.48, 1.00, "Drag it in, drop it live, and watch it react to real data."),
        ],
        "lead_pad": 0.22,
        "tail_pad": 0.40,
    },
    {
        "id": "s7_punch",
        "title": "07 / Ship It",
        "text": "Stop wireframing. Start shipping. Custom widgets in Dehvum.",
        "captions": [
            (0.00, 1.00, "Stop wireframing. Start shipping. Custom Widgets in Devum."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 1.65,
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
