"""
Swiss Daylight Studio audio bed for devum-widget v2.
Warm felt-electric-piano chords, subtle crystalline pulse, soft tactile UI clicks,
and gentle studio-room transition air, ducked cleanly under the phonetic 'Dev-um' voiceover.
"""
import json
import os
import subprocess
import wave
import numpy as np

BASE = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo-v2"
AUDIO = os.path.join(BASE, "audio")
SR = 48000

def load_timeline():
    with open(os.path.join(AUDIO, "timeline.json"), "r", encoding="utf-8") as f:
        return json.load(f)

def decode_mp3_to_mono(path: str) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()

def soft_clip(x, drive=1.08):
    return np.tanh(x * drive) / np.tanh(drive)

def make_felt_chord(freqs, dur, phase=0.0):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float64)
    left = np.zeros_like(t)
    right = np.zeros_like(t)
    for idx, f in enumerate(freqs):
        # Soft felt-key harmonic decay (warm, daylight, architectural — Apple/Teenage Engineering vibe)
        attack = 1.0 - np.exp(-t * 28.0)
        decay = np.exp(-t * (0.42 + 0.06 * idx))
        env = attack * decay
        h1 = np.sin(2 * np.pi * f * t + phase + idx * 0.4)
        h2 = 0.22 * np.sin(2 * np.pi * f * 2 * t + phase) * np.exp(-t * 1.4)
        h3 = 0.06 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 3.0)
        pan = 0.28 + 0.44 * (idx / max(1, len(freqs) - 1))
        amp = 0.9 / len(freqs)
        note = (h1 + h2 + h3) * env * amp
        left += note * (1.0 - 0.35 * pan)
        right += note * (0.65 + 0.35 * pan)
    # Gentle tail fade
    fo = min(int(SR * 0.55), len(t) // 4)
    fade = np.ones_like(t)
    fade[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return np.stack([left * fade, right * fade], axis=1)

def make_marimba_tick(freq, dur=0.22):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float64)
    env = np.exp(-t * 18.0) * (1.0 - np.exp(-t * 500.0))
    return (np.sin(2 * np.pi * freq * t) + 0.18 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 40)) * env

def make_soft_air(dur=0.38):
    rng = np.random.default_rng(7)
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(noise)
    mask = np.exp(-0.5 * ((freqs - 1250) / 680) ** 2)
    filtered = np.fft.irfft(spec * mask, n=n)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 2.4
    return (filtered / (np.max(np.abs(filtered)) + 1e-9)) * env

def make_click():
    dur = 0.045
    t = np.linspace(0, dur, int(SR * dur), endpoint=False, dtype=np.float64)
    env = np.exp(-t * 140.0)
    return (0.6 * np.sin(2 * np.pi * 1950 * t) + 0.4 * np.sin(2 * np.pi * 820 * t)) * env

def add_mono(buf, sig, sec, gain=1.0, pan=0.5):
    s0 = max(0, int(sec * SR))
    s1 = min(len(buf), s0 + len(sig))
    if s1 <= s0:
        return
    chunk = sig[:s1 - s0] * gain
    buf[s0:s1, 0] += chunk * (1.0 - 0.35 * pan)
    buf[s0:s1, 1] += chunk * (0.65 + 0.35 * pan)

def build_mix():
    tl = load_timeline()
    total = float(tl["total_duration"])
    n = int(np.ceil(total * SR))
    music = np.zeros((n, 2), dtype=np.float64)
    sfx = np.zeros((n, 2), dtype=np.float64)
    vo = np.zeros((n, 2), dtype=np.float64)

    # Bright, uplifting Swiss keynote progression (Fmaj9 -> Dm9 -> Bbmaj7 -> C6/9)
    chords = [
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [146.83, 220.00, 261.63, 329.63, 349.23],  # Dm9
        [116.54, 174.61, 220.00, 261.63, 293.66],  # Bbmaj9
        [130.81, 196.00, 220.00, 261.63, 293.66],  # C6/9
    ]
    bar = 4.0
    pos = 0.0
    ci = 0
    while pos < total:
        d = min(bar + 0.6, total - pos)
        if d > 0.2:
            c = make_felt_chord(chords[ci % len(chords)], d, phase=ci * 0.5)
            s0 = int(pos * SR)
            s1 = min(n, s0 + len(c))
            music[s0:s1] += c[:s1 - s0] * 0.44
        ci += 1
        pos += bar

    # Subtle rhythmic marimba pulse (clean daylight kinetic groove)
    pulse_notes = [
        [523.25, 659.25, 783.99, 659.25],
        [440.00, 523.25, 659.25, 523.25],
        [392.00, 466.16, 587.33, 466.16],
        [392.00, 523.25, 659.25, 523.25],
    ]
    t_p = 0.5
    step = 0
    while t_p < total - 1.4:
        ci_p = int(t_p // bar) % len(pulse_notes)
        note = make_marimba_tick(pulse_notes[ci_p][step % 4])
        add_mono(music, note, t_p, gain=0.032 if t_p > 1.5 else 0.018, pan=0.25 + 0.5 * ((step % 4) / 3.0))
        t_p += 0.50
        step += 1

    # Master fade in/out on music
    fi = min(int(0.8 * SR), n // 4)
    fo = min(int(2.1 * SR), n // 4)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5

    # Place voiceover & build ducking envelope
    vo_env = np.zeros(n, dtype=np.float64)
    for idx, sc in enumerate(tl["scenes"]):
        mono = decode_mp3_to_mono(sc["file"])
        rms = np.sqrt(np.mean(mono ** 2)) + 1e-9
        mono = mono * min(2.4, 0.165 / rms)
        s0 = int(sc["vo_start"] * SR)
        s1 = min(n, s0 + len(mono))
        vo[s0:s1, 0] += mono[:s1 - s0]
        vo[s0:s1, 1] += mono[:s1 - s0]
        vo_env[s0:s1] = 1.0
        if idx > 0:
            add_mono(sfx, make_soft_air(0.36), sc["start"] - 0.10, gain=0.065, pan=0.55)

    # Tactile UI click & confirm chimes aligned to key actions
    S = tl["scenes"]
    # Scene 2: Copy prompt click
    add_mono(sfx, make_click(), S[1]["start"] + S[1]["duration"] * 0.72, gain=0.14)
    add_mono(sfx, make_marimba_tick(783.99, 0.3), S[1]["start"] + S[1]["duration"] * 0.73, gain=0.06)
    # Scene 3: 3 LLM decision selections
    for f in (0.40, 0.52, 0.64):
        add_mono(sfx, make_click(), S[2]["start"] + S[2]["duration"] * f, gain=0.11)
        add_mono(sfx, make_marimba_tick(659.25 + f * 300, 0.24), S[2]["start"] + S[2]["duration"] * f, gain=0.045)
    # Scene 4: Paste + Live Preview pop + Save click
    add_mono(sfx, make_marimba_tick(523.25, 0.3), S[3]["start"] + S[3]["duration"] * 0.26, gain=0.055)
    add_mono(sfx, make_marimba_tick(659.25, 0.32), S[3]["start"] + S[3]["duration"] * 0.34, gain=0.055)
    add_mono(sfx, make_click(), S[3]["start"] + S[3]["duration"] * 0.76, gain=0.13)
    # Scene 5: Drag-drop snap + bar click
    add_mono(sfx, make_marimba_tick(587.33, 0.28), S[4]["start"] + S[4]["duration"] * 0.45, gain=0.06)
    add_mono(sfx, make_click(), S[4]["start"] + S[4]["duration"] * 0.74, gain=0.13)

    # O(N) prefix-sum smooth ducking envelope (~260ms)
    win = int(0.26 * SR)
    csum = np.concatenate(([0.0], np.cumsum(vo_env)))
    half = win // 2
    hi = np.minimum(n, np.arange(n) + half)
    lo = np.maximum(0, np.arange(n) - half)
    smooth = (csum[hi] - csum[lo]) / np.maximum(1, hi - lo)
    duck = 0.36 - 0.22 * np.clip(smooth * 1.25, 0.0, 1.0)

    mix = vo * 1.06 + music * duck[:, None] + sfx
    mix = soft_clip(mix, 1.05)
    peak = np.max(np.abs(mix)) + 1e-9
    mix *= 0.85 / peak

    out_wav = os.path.join(AUDIO, "master_mix_v2.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Master mix v2 written: {out_wav} ({total:.2f}s, peak={peak:.3f})")

if __name__ == "__main__":
    build_mix()
