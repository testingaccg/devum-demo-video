import asyncio
import json
import os
import subprocess
import edge_tts

OUT_DIR = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo-v3\audio"
os.makedirs(OUT_DIR, exist_ok=True)

VOICE = "en-US-BrianNeural"
RATE = "+10%"

# Phonetic "Dehvum" for TTS only; captions always show exact "Devum".
SCENES = [
    {
        "id": "s1_hook",
        "title": "01 / Overview",
        "text": "Need a custom UI inside Dehvum that doesn't exist yet? Now you can build it with any AI chat — and drop it straight onto your page.",
        "captions": [
            (0.00, 0.45, "Need a custom UI inside Devum that doesn't exist yet?"),
            (0.45, 1.00, "Now you can build it with any AI chat — and drop it straight onto your page."),
        ],
        "lead_pad": 0.40,
        "tail_pad": 0.40,
    },
    {
        "id": "s2_listing",
        "title": "02 / Control Registry",
        "text": "Start on the External Control Registry page, where all your custom widgets live. Click Add New to open the builder.",
        "captions": [
            (0.00, 0.62, "Start on the External Control Registry page, where all your custom widgets live."),
            (0.62, 1.00, "Click Add New to open the builder."),
        ],
        "lead_pad": 0.25,
        "tail_pad": 0.35,
    },
    {
        "id": "s3_setup",
        "title": "03 / Builder Setup",
        "text": "On the left, enter a widget name, describe your requirements right below it, and click Copy Prompt.",
        "captions": [
            (0.00, 0.56, "On the left, enter a widget name and describe your requirements below it."),
            (0.56, 1.00, "Then click Copy Prompt."),
        ],
        "lead_pad": 0.25,
        "tail_pad": 0.38,
    },
    {
        "id": "s4_llm",
        "title": "04 / AI Chat Decisions",
        "text": "Paste that prompt into ChatGPT, Claude, or Gemini on the web. The assistant asks a few quick questions — answer those decisions, and it generates your JavaScript file.",
        "captions": [
            (0.00, 0.36, "Paste that prompt into ChatGPT, Claude, or Gemini on the web."),
            (0.36, 0.72, "The assistant asks a few quick questions — answer those decisions,"),
            (0.72, 1.00, "and it generates your JavaScript file."),
        ],
        "lead_pad": 0.25,
        "tail_pad": 0.38,
    },
    {
        "id": "s5_playground",
        "title": "05 / Live Playground",
        "text": "Paste the script back into the Widget Builder form. On the right, the live playground renders your widget instantly. Test it, and click Save.",
        "captions": [
            (0.00, 0.34, "Paste the script back into the Widget Builder form."),
            (0.34, 0.74, "On the right, the live playground renders your widget instantly."),
            (0.74, 1.00, "Test it, and click Save."),
        ],
        "lead_pad": 0.25,
        "tail_pad": 0.38,
    },
    {
        "id": "s6_page",
        "title": "06 / Drag & Drop Live",
        "text": "Your saved widget is now isolated and ready in Page Builder. Just drag and drop it onto your page — connected to live data and events.",
        "captions": [
            (0.00, 0.46, "Your saved widget is now isolated and ready in Page Builder."),
            (0.46, 1.00, "Just drag and drop it onto your page — connected to live data and events."),
        ],
        "lead_pad": 0.25,
        "tail_pad": 0.42,
    },
    {
        "id": "s7_close",
        "title": "07 / Custom Widgets",
        "text": "Custom widgets in Dehvum — describe it, generate it, drop it live.",
        "captions": [
            (0.00, 1.00, "Custom Widgets in Devum — describe it, generate it, drop it live."),
        ],
        "lead_pad": 0.30,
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
            "id": scene["id"],
            "title": scene["title"],
            "file": mp3_path,
            "start": round(start, 3),
            "vo_start": round(vo_start, 3),
            "vo_end": round(vo_end, 3),
            "vo_duration": round(dur, 3),
            "end": round(end, 3),
            "duration": round(end - start, 3),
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
