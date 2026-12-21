"""
Deterministic 1920x1080 30fps renderer for devum-widget v2 (Swiss Daylight + Three.js 3D WebGL).
Serves the folder over localhost so ES module imports (Three.js) work cleanly.
"""
import functools
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time
from playwright.sync_api import sync_playwright

BASE = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo-v2"
OUT_MP4 = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\devum-widget-demo-v2.mp4"
PREVIEW_DIR = os.path.join(BASE, "previews")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
AUDIO_WAV = os.path.join(BASE, "audio", "master_mix_v2.wav")
TIMELINE_PATH = os.path.join(BASE, "audio", "timeline.json")
FPS = 30

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def start_server():
    handler = functools.partial(QuietHandler, directory=BASE)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port

def load_timeline():
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def open_page(p, port, tl):
    browser = p.chromium.launch(
        executable_path=CHROME,
        headless=True,
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-gpu-sandbox",
            "--disable-dev-shm-usage",
            "--force-color-profile=srgb",
            "--hide-scrollbars",
        ],
    )
    ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    page = ctx.new_page()
    errors = []
    page.on("console", lambda msg: errors.append(f"[{msg.type}] {msg.text}") if msg.type == "error" else None)
    page.on("pageerror", lambda err: errors.append(f"[pageerror] {err}"))
    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="load")
    page.wait_for_function("window.__SCENE_READY === true", timeout=15000)
    page.evaluate("tl => { window.TIMELINE = tl; window.setTime(0); }", tl)
    page.wait_for_timeout(200)
    if errors:
        print("CONSOLE ERRORS:", errors, flush=True)
    return browser, page

def render_previews():
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    tl = load_timeline()
    S = tl["scenes"]
    spots = [
        ("01_hook_3d", S[0]["start"] + 3.2),
        ("02_registry_setup", S[1]["start"] + S[1]["duration"] * 0.80),
        ("03_llm_decisions", S[2]["start"] + S[2]["duration"] * 0.84),
        ("04_live_playground", S[3]["start"] + S[3]["duration"] * 0.84),
        ("05_3d_dragdrop", S[4]["start"] + S[4]["duration"] * 0.82),
        ("06_close_3d", S[5]["start"] + 3.2),
    ]
    httpd, port = start_server()
    try:
        with sync_playwright() as p:
            browser, page = open_page(p, port, tl)
            for name, ts in spots:
                page.evaluate(f"window.setTime({ts:.4f})")
                out = os.path.join(PREVIEW_DIR, f"{name}.png")
                page.screenshot(path=out, type="png")
                print(f"Saved preview {out} (t={ts:.2f}s)", flush=True)
            browser.close()
    finally:
        httpd.shutdown()

def render_video():
    tl = load_timeline()
    total = float(tl["total_duration"])
    total_frames = int(round(total * FPS))
    print(f"Rendering v2: {total_frames} frames ({total:.2f}s @ {FPS}fps) -> {OUT_MP4}", flush=True)

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-i", AUDIO_WAV,
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    httpd, port = start_server()
    try:
        with sync_playwright() as p:
            browser, page = open_page(p, port, tl)
            for frame in range(total_frames):
                ts = frame / FPS
                page.evaluate(f"window.setTime({ts:.5f})")
                data = page.screenshot(type="jpeg", quality=96)
                proc.stdin.write(data)
                if frame % 150 == 0 or frame == total_frames - 1:
                    el = time.time() - t0
                    fps_eff = (frame + 1) / max(0.01, el)
                    eta = (total_frames - frame - 1) / max(0.01, fps_eff)
                    print(f"  frame {frame+1}/{total_frames} ({(frame+1)/total_frames*100:.1f}%)  {fps_eff:.1f} f/s  ETA {eta:.0f}s", flush=True)
            browser.close()
    finally:
        httpd.shutdown()
        if proc.stdin:
            proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {rc}")
    size_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"DONE in {time.time() - t0:.1f}s -> {OUT_MP4} ({size_mb:.2f} MB)", flush=True)

if __name__ == "__main__":
    if "--preview" in sys.argv:
        render_previews()
    else:
        render_video()
