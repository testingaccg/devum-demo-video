import asyncio
import json
import os
import subprocess
import edge_tts

OUT_DIR = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo\audio"
os.makedirs(OUT_DIR, exist_ok=True)

# Clean, natural, confident product-launch voice
VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+6%"

SCENES = [
    {
        "id": "s1_hook",
        "title": "Hook",
        "text": "Low-code platforms move fast — until you need a UI that doesn't exist yet. Now, in Devum, you can drop in your own custom code.",
        "captions": [
            (0.00, 0.48, "Low-code platforms move fast — until you need a UI that doesn't exist yet."),
            (0.48, 1.00, "Now, in Devum, you can drop in your own custom code."),
        ],
        "lead_pad": 0.45,
        "tail_pad": 0.55,
    },
    {
        "id": "s2_intro",
        "title": "Introducing devum-widget",
        "text": "Meet devum-widget — an SDK, CLI, validator, and AI authoring kit that turns any Web Component into a single, isolated bundle.",
        "captions": [
            (0.00, 0.46, "Meet devum-widget — an SDK, CLI, validator, and AI authoring kit"),
            (0.46, 1.00, "that turns any Web Component into a single, isolated bundle."),
        ],
        "lead_pad": 0.30,
        "tail_pad": 0.50,
    },
    {
        "id": "s3_code",
        "title": "Scaffold & Typed API",
        "text": "Scaffold in seconds with one command. Build with a typed API for records, forms, paging, theming, and permissions — all cleanly isolated inside Shadow DOM.",
        "captions": [
            (0.00, 0.28, "Scaffold in seconds with one command."),
            (0.28, 0.72, "Build with a typed API for records, forms, paging, theming, and permissions —"),
            (0.72, 1.00, "all cleanly isolated inside Shadow DOM."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.48,
    },
    {
        "id": "s4_validate",
        "title": "Validate & Test",
        "text": "Bundle to a single script and validate every contract before it ever touches Devum — plus unit test locally with the built-in mock API.",
        "captions": [
            (0.00, 0.58, "Bundle to a single script and validate every contract before it ever touches Devum —"),
            (0.58, 1.00, "plus unit test locally with the built-in mock API."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.50,
    },
    {
        "id": "s5_ai",
        "title": "AI-Ready Authoring",
        "text": "Don't want to start from scratch? Ship-ready AI docs and Devum's prompt generator let your assistant write valid widgets on the first try.",
        "captions": [
            (0.00, 0.32, "Don't want to start from scratch?"),
            (0.32, 1.00, "Ship-ready AI docs and Devum's prompt generator write valid widgets on the first try."),
        ],
        "lead_pad": 0.28,
        "tail_pad": 0.50,
    },
    {
        "id": "s6_studio",
        "title": "App Studio Live Preview",
        "text": "Upload or paste the bundle in App Studio. Devum validates it automatically, renders a live preview, and drops it straight into Page Builder — wired to live data and page events.",
        "captions": [
            (0.00, 0.28, "Upload or paste the bundle in App Studio."),
            (0.28, 0.70, "Devum validates it automatically, renders a live preview, and drops it into Page Builder —"),
            (0.70, 1.00, "wired to live data and page events."),
        ],
        "lead_pad": 0.30,
        "tail_pad": 0.55,
    },
    {
        "id": "s7_cta",
        "title": "Outro CTA",
        "text": "Extend Devum without limits. Get started today with npx devum-widget init.",
        "captions": [
            (0.00, 0.44, "Extend Devum without limits."),
            (0.44, 1.00, "Get started today with npx devum-widget init."),
        ],
        "lead_pad": 0.35,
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

async def main():
    timeline = []
    cursor = 0.0
    for scene in SCENES:
        mp3_path = os.path.join(OUT_DIR, f"{scene['id']}.mp3")
        comm = edge_tts.Communicate(scene["text"], VOICE, rate=RATE)
        words = []
        with open(mp3_path, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    words.append({
                        "text": chunk["text"],
                        "offset": chunk["offset"] / 10_000_000.0,
                        "duration": chunk["duration"] / 10_000_000.0,
                    })
        dur = get_duration(mp3_path)
        start = cursor
        vo_start = start + scene["lead_pad"]
        vo_end = vo_start + dur
        end = vo_end + scene["tail_pad"]
        caps = []
        for f0, f1, text in scene["captions"]:
            caps.append({
                "start": round(vo_start + f0 * dur, 3),
                "end": round(vo_start + f1 * dur, 3),
                "text": text,
            })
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
            "words_count": len(words),
        })
        cursor = end
        print(f"{scene['id']}: vo={dur:.2f}s  scene=[{start:.2f}s -> {end:.2f}s] ({end-start:.2f}s)")

    out_json = os.path.join(OUT_DIR, "timeline.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"total_duration": round(cursor, 3), "scenes": timeline}, f, indent=2)
    print(f"\nTOTAL DURATION: {cursor:.2f}s  -> saved {out_json}")

if __name__ == "__main__":
    asyncio.run(main())
