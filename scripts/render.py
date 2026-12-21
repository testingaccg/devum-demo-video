"""Deterministic 1920x1080 30fps renderer for Devum Custom Widgets (Final Swiss-Light Hype Cut)."""
from pathlib import Path
import functools, http.server, json, os, shutil, socketserver, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = str(ROOT)
OUT_DIR = os.path.join(BASE, "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MP4 = os.path.join(OUT_DIR, "devum-custom-widgets-final.mp4")
PREVIEW_DIR = os.path.join(BASE, "previews")
CHROME = shutil.which("chrome") or shutil.which("google-chrome") or r"C:\Program Files\Google\Chrome\Application\chrome.exe"
AUDIO_WAV = os.path.join(BASE, "audio", "master_mix_final.wav")
TIMELINE_PATH = os.path.join(BASE, "audio", "timeline.json")
FPS = 30

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=BASE))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]

def load_tl():
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f: return json.load(f)

def open_page(p, port, tl):
    browser = p.chromium.launch(executable_path=CHROME, headless=True, args=[
        "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
        "--disable-gpu-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb", "--hide-scrollbars",
    ])
    page = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1).new_page()
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="load")
    page.wait_for_function("window.__SCENE_READY === true", timeout=15000)
    page.evaluate("tl => { window.TIMELINE = tl; window.setTime(0); }", tl)
    page.wait_for_timeout(150)
    if errs: print("CONSOLE ERRORS:", errs, flush=True)
    return browser, page

def render_previews():
    os.makedirs(PREVIEW_DIR, exist_ok=True); tl = load_tl(); S = tl["scenes"]
    spots = [
        ("01_hook", S[0]["start"] + S[0]["duration"] * 0.7),
        ("02_artifacts", S[1]["start"] + S[1]["duration"] * 0.7),
        ("03_montage", S[2]["start"] + S[2]["duration"] * 0.78),
        ("04_registry", S[3]["start"] + S[3]["duration"] * 0.85),
        ("05_llm", S[4]["start"] + S[4]["duration"] * 0.85),
        ("06_playground", S[5]["start"] + S[5]["duration"] * 0.86),
        ("07_enterprise", S[6]["start"] + S[6]["duration"] * 0.76),
        ("08_close", S[7]["start"] + 2.2),
    ]
    httpd, port = start_server()
    try:
        with sync_playwright() as p:
            browser, page = open_page(p, port, tl)
            for name, ts in spots:
                page.evaluate(f"window.setTime({ts:.4f})")
                out = os.path.join(PREVIEW_DIR, f"{name}.png")
                page.screenshot(path=out, type="png")
                print(f"Saved {name}.png (t={ts:.2f}s)", flush=True)
            browser.close()
    finally: httpd.shutdown()

def render_video():
    tl = load_tl(); total = float(tl["total_duration"]); n = int(round(total * FPS))
    print(f"Rendering final: {n} frames ({total:.2f}s @ {FPS}fps) -> {OUT_MP4}", flush=True)
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-i", AUDIO_WAV,
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT_MP4
    ], stdin=subprocess.PIPE)
    t0 = time.time(); httpd, port = start_server()
    try:
        with sync_playwright() as p:
            browser, page = open_page(p, port, tl)
            for f in range(n):
                page.evaluate(f"window.setTime({f / FPS:.5f})")
                proc.stdin.write(page.screenshot(type="jpeg", quality=96))
                if f % 180 == 0 or f == n - 1:
                    el = time.time() - t0; fps_e = (f + 1) / max(0.01, el)
                    print(f"  frame {f+1}/{n} ({(f+1)/n*100:.1f}%)  {fps_e:.1f} f/s  ETA {(n-f-1)/max(0.01,fps_e):.0f}s", flush=True)
            browser.close()
    finally:
        httpd.shutdown()
        if proc.stdin: proc.stdin.close()
        if proc.wait() != 0: raise RuntimeError("ffmpeg failed")
    print(f"DONE in {time.time() - t0:.1f}s -> {OUT_MP4} ({os.path.getsize(OUT_MP4)/1048576:.2f} MB)", flush=True)

if __name__ == "__main__":
    render_previews() if "--preview" in sys.argv else render_video()
