"""
High-energy 124 BPM Swiss-keynote electronic soundtrack for Devum Custom Widgets (Final Cut).
Driving kick, crisp hats, claps, bassline, shimmering arp, risers, sub-impacts, and UI clicks.
"""
from pathlib import Path
import json, os, subprocess, wave
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
BASE = str(ROOT)
AUDIO = os.path.join(BASE, "audio")
SR = 48000
BPM = 124.0
BEAT = 60.0 / BPM

def load_timeline():
    with open(os.path.join(AUDIO, "timeline.json"), "r", encoding="utf-8") as f:
        return json.load(f)

def decode_mp3(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.float32).copy()

def soft_clip(x, drive=1.18):
    return np.tanh(x * drive) / np.tanh(drive)

def make_kick():
    dur = 0.28; t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    phase = 2 * np.pi * np.cumsum(140.0 * np.exp(-t * 28.0) + 46.0) / SR
    click = 0.26 * np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 110.0)
    return np.sin(phase) * np.exp(-t * 10.5) * (1 - np.exp(-t * 600.0)) + click

def make_hat(open_hat=False):
    rng = np.random.default_rng(101 if open_hat else 202)
    dur = 0.14 if open_hat else 0.048; n = int(SR * dur)
    noise = rng.standard_normal(n); freqs = np.fft.rfftfreq(n, 1 / SR)
    hi = np.fft.irfft(np.fft.rfft(noise) / (1.0 + (6200.0 / np.maximum(freqs, 1.0)) ** 3), n=n)
    t = np.linspace(0, dur, n, endpoint=False)
    return (hi / (np.max(np.abs(hi)) + 1e-9)) * np.exp(-t * (22.0 if open_hat else 68.0))

def make_clap():
    rng = np.random.default_rng(303); dur = 0.16; n = int(SR * dur)
    noise = rng.standard_normal(n); freqs = np.fft.rfftfreq(n, 1 / SR)
    flt = np.fft.irfft(np.fft.rfft(noise) * np.exp(-0.5 * ((freqs - 1800) / 850) ** 2), n=n)
    t = np.linspace(0, dur, n, endpoint=False)
    return (flt / (np.max(np.abs(flt)) + 1e-9)) * np.exp(-t * 20.0)

def make_bass(freq, dur=0.22):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.72 * np.sin(2 * np.pi * freq * t) + 0.28 * np.sin(2 * np.pi * freq * 2 * t) + 0.12 * np.sin(2 * np.pi * freq * 3 * t)) * np.exp(-t * 8.0) * (1 - np.exp(-t * 350.0))

def make_arp(freq, dur=0.20):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.78 * np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 24)) * np.exp(-t * 14.0) * (1 - np.exp(-t * 500.0))

def make_impact():
    dur = 1.1; t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    phase = 2 * np.pi * np.cumsum(92.0 * np.exp(-t * 4.5) + 34.0) / SR
    sub = np.sin(phase) * np.exp(-t * 3.1)
    rng = np.random.default_rng(77); n = len(t); freqs = np.fft.rfftfreq(n, 1 / SR)
    boom = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.exp(-0.5 * ((freqs - 900) / 700) ** 2), n=n)
    return sub * 0.75 + (boom / (np.max(np.abs(boom)) + 1e-9)) * np.exp(-t * 4.8) * 0.42

def make_riser(dur=0.82):
    rng = np.random.default_rng(88); n = int(SR * dur); t = np.linspace(0, 1, n)
    phase = 2 * np.pi * np.cumsum(220.0 * (4.8 ** t)) / SR
    tone = np.sin(phase) * (t ** 2.2) * 0.22
    freqs = np.fft.rfftfreq(n, 1 / SR)
    air = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.exp(-0.5 * ((freqs - 2600) / 1500) ** 2), n=n)
    return tone + (air / (np.max(np.abs(air)) + 1e-9)) * (t ** 2.6) * 0.44

def make_click():
    dur = 0.042; t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.65 * np.sin(2 * np.pi * 2200 * t) + 0.35 * np.sin(2 * np.pi * 950 * t)) * np.exp(-t * 135.0)

def add(buf, sig, sec, gain=1.0, pan=0.5):
    s0 = max(0, int(sec * SR)); s1 = min(len(buf), s0 + len(sig))
    if s1 <= s0: return
    c = sig[:s1 - s0] * gain
    buf[s0:s1, 0] += c * (1.0 - 0.36 * pan)
    buf[s0:s1, 1] += c * (0.64 + 0.36 * pan)

def build_mix():
    tl = load_timeline(); total = float(tl["total_duration"]); n = int(np.ceil(total * SR))
    music = np.zeros((n, 2)); sfx = np.zeros((n, 2)); vo = np.zeros((n, 2))
    kick, hc, ho, clap, impact, click = make_kick(), make_hat(False), make_hat(True), make_clap(), make_impact(), make_click()

    # Bright Swiss uplift progression (Amaj -> F#m -> D -> E)
    roots = [55.00, 46.25, 36.71, 41.20]
    arps = [
        [440.00, 554.37, 659.25, 880.00],
        [369.99, 440.00, 554.37, 739.99],
        [293.66, 369.99, 440.00, 587.33],
        [329.63, 415.30, 493.88, 659.25],
    ]
    bar = BEAT * 4; S = tl["scenes"]; drop = S[1]["start"]; outro_cut = total - 2.0
    step = 0; t_b = 0.0
    while t_b < outro_cut:
        bi = int(t_b // bar) % 4; beat_i = step % 4; is_drop = t_b >= drop - 0.02
        if is_drop:
            add(music, kick, t_b, 0.38)
            if beat_i in (1, 3): add(music, clap, t_b, 0.13, 0.52)
            add(music, ho, t_b + BEAT * 0.5, 0.072, 0.65)
            add(music, hc, t_b, 0.052, 0.35)
            add(music, make_bass(roots[bi] * 2.0, 0.21), t_b + BEAT * 0.5, 0.21)
            add(music, make_bass(roots[bi] * 2.0, 0.16), t_b + BEAT * 0.75, 0.11)
        else:
            if beat_i == 0: add(music, kick, t_b, 0.24)
            add(music, hc, t_b + BEAT * 0.5, 0.042, 0.6)
        for sub in (0.0, 0.5):
            add(music, make_arp(arps[bi][(step * 2 + int(sub * 2)) % 4], 0.18), t_b + sub * BEAT, 0.048 if is_drop else 0.028, 0.2 + 0.6 * sub)
        t_b += BEAT; step += 1

    fi = min(int(0.4 * SR), n // 4); fo = min(int(1.8 * SR), n // 4)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5

    add(sfx, impact, 0.05, 0.42)
    add(sfx, make_riser(0.85), S[1]["start"] - 0.85, 0.22); add(sfx, impact, S[1]["start"], 0.40)
    add(sfx, make_riser(0.75), S[2]["start"] - 0.75, 0.18); add(sfx, impact, S[2]["start"], 0.30)
    add(sfx, make_riser(0.75), S[5]["start"] - 0.75, 0.20); add(sfx, impact, S[5]["start"], 0.34)
    add(sfx, make_riser(0.85), S[7]["start"] - 0.85, 0.25); add(sfx, impact, S[7]["start"], 0.48)

    add(sfx, click, S[3]["start"] + S[3]["duration"] * 0.26, 0.18)
    add(sfx, click, S[3]["start"] + S[3]["duration"] * 0.78, 0.18)
    for f in (0.38, 0.52, 0.66): add(sfx, click, S[4]["start"] + S[4]["duration"] * f, 0.15)
    add(sfx, click, S[5]["start"] + S[5]["duration"] * 0.58, 0.16)
    add(sfx, click, S[5]["start"] + S[5]["duration"] * 0.80, 0.18)

    vo_env = np.zeros(n)
    for sc in S:
        mono = decode_mp3(sc["file"])
        rms = np.sqrt(np.mean(mono ** 2)) + 1e-9
        mono *= min(2.6, 0.19 / rms)
        s0 = int(sc["vo_start"] * SR); s1 = min(n, s0 + len(mono))
        vo[s0:s1, 0] += mono[:s1 - s0]; vo[s0:s1, 1] += mono[:s1 - s0]
        vo_env[s0:s1] = 1.0

    win = int(0.20 * SR); csum = np.concatenate(([0.0], np.cumsum(vo_env))); half = win // 2
    hi = np.minimum(n, np.arange(n) + half); lo = np.maximum(0, np.arange(n) - half)
    duck = 0.50 - 0.23 * np.clip(((csum[hi] - csum[lo]) / np.maximum(1, hi - lo)) * 1.25, 0.0, 1.0)

    mix = soft_clip(vo * 1.06 + music * duck[:, None] + sfx * 0.90, 1.16)
    mix *= 0.88 / (np.max(np.abs(mix)) + 1e-9)
    out = os.path.join(AUDIO, "master_mix_final.wav")
    with wave.open(out, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(np.clip(mix * 32767.0, -32768, 32767).astype(np.int16).tobytes())
    print(f"Final mix written: {out} ({total:.2f}s, BPM={BPM})")

if __name__ == "__main__":
    build_mix()
