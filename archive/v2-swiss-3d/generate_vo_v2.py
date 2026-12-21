import asyncio
import json
import os
import subprocess
import edge_tts

OUT_DIR = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo-v2\audio"
os.makedirs(OUT_DIR, exist_ok=True)

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+11%"

# NOTE: "text" uses phonetic "Dehvum" ONLY for TTS pronunciation;
# "captions" always show the exact real spelling "Devum".
SCENES = [
    {
        "id": "s1_hook",
        "title": "01 / Overview",
        "text": "Need a widget Dehvum doesn't have yet? Now you can build it in any AI chat — and drop it straight into your app.",
        "captions": [
            (0.00, 0.44, "Need a widget Devum doesn't have yet?"),
            (0.44, 1.00, "Now you can build it in any AI chat — and drop it straight into your app."),
        ],
        "lead_pad": 0.45,
        "tail_pad": 0.45,
    },
    {
        "id": "s2_registry",
        "title": "02 / Registry Setup",
        "text": "Open the External Control Registry. Enter a widget name, describe your requirements on the left, and click Copy Prompt — complete with Dehvum's contract rules.",
        "captions": [
            (0.00, 0.28, "Open the External Control Registry."),
            (0.28, 0.72, "Enter a widget name, describe your requirements, and click Copy Prompt —"),
            (0.72, 1.00, "complete with Devum's contract rules."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.42,
    },
    {
        "id": "s3_llm",
        "title": "03 / AI Decision Flow",
        "text": "Paste it into ChatGPT, Claude, or Gemini on the web. Instead of guessing, the model asks a few quick design decisions. Answer them, and you get one self-contained JavaScript file.",
        "captions": [
            (0.00, 0.30, "Paste it into ChatGPT, Claude, or Gemini on the web."),
            (0.30, 0.65, "Instead of guessing, the model asks a few quick design decisions."),
            (0.65, 1.00, "Answer them, and you get one self-contained JavaScript file."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.42,
    },
    {
        "id": "s4_playground",
        "title": "04 / Live Playground",
        "text": "Paste that script back into the Widget Builder. Dehvum validates it automatically, runs a live interactive playground on the right, and lets you save it in one click.",
        "captions": [
            (0.00, 0.28, "Paste that script back into the Widget Builder."),
            (0.28, 0.72, "Devum validates it and runs a live interactive playground on the right —"),
            (0.72, 1.00, "and lets you save it in one click."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.42,
    },
    {
        "id": "s5_page",
        "title": "05 / Drag & Drop Live",
        "text": "Isolated inside Shadow DOM with typed access to your data, it lives right in Page Builder. Just drag, drop, and ship.",
        "captions": [
            (0.00, 0.56, "Isolated inside Shadow DOM with typed access to your data,"),
            (0.56, 1.00, "it lives right in Page Builder. Just drag, drop, and ship."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.48,
    },
    {
        "id": "s6_close",
        "title": "06 / devum-widget",
        "text": "Custom widgets in Dehvum — built by conversation, ready for production.",
        "captions": [
            (0.00, 1.00, "Custom widgets in Devum — built by conversation, ready for production."),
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
    voices = [VOICE, "en-US-BrianNeural", "en-US-ChristopherNeural"]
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
        used_voice = await synthesize_with_retry(scene["text"], mp3_path)
        print(f"  -> {scene['id']} voiced by {used_voice}", flush=True)
        dur = get_duration(mp3_path)
        start = cursor
        vo_start = start + scene["lead_pad"]
        vo_end = vo_start + dur
        end = vo_end + scene["tail_pad"]
        caps = [
            {
                "start": round(vo_start + f0 * dur, 3),
                "end": round(vo_start + f1 * dur, 3),
                "text": text,
            }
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
        print(f"{scene['id']}: vo={dur:.2f}s  [{start:.2f}s -> {end:.2f}s] ({end-start:.2f}s)", flush=True)

    out_json = os.path.join(OUT_DIR, "timeline.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"total_duration": round(cursor, 3), "scenes": timeline}, f, indent=2)
    print(f"\nTOTAL DURATION: {cursor:.2f}s -> {out_json}", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
