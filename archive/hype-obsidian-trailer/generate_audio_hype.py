"""
High-energy 124 BPM keynote-trailer electronic beat for the Devum Custom Widgets Hype Video.
Tight kick, crisp hi-hat groove, pulsing synth bass, bright arpeggio, risers, sub-impacts,
and tactile UI click SFX — smoothly sidechain-ducked under the hype voiceover.
"""
import json
import os
import subprocess
import wave
import numpy as np

BASE = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-hype"
AUDIO = os.path.join(BASE, "audio")
SR = 48000
BPM = 124.0
BEAT = 60.0 / BPM

def load_timeline():
    with open(os.path.join(AUDIO, "timeline.json"), "r", encoding="utf-8") as f:
        return json.load(f)

def decode_mp3_to_mono(path):
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()

def soft_clip(x, drive=1.22):
    return np.tanh(x * drive) / np.tanh(drive)

def make_kick(punch=1.0):
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 140.0 * np.exp(-t * 28.0) + 46.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    click = 0.28 * np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 110.0)
    env = np.exp(-t * 10.5) * (1.0 - np.exp(-t * 600.0))
    return (np.sin(phase) * env + click) * punch

def make_hat(open_hat=False):
    rng = np.random.default_rng(101 if open_hat else 202)
    dur = 0.14 if open_hat else 0.048
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(noise)
    mask = 1.0 / (1.0 + (6200.0 / np.maximum(freqs, 1.0)) ** 3)
    hi = np.fft.irfft(spec * mask, n=n)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.exp(-t * (22.0 if open_hat else 68.0))
    return (hi / (np.max(np.abs(hi)) + 1e-9)) * env

def make_clap():
    rng = np.random.default_rng(303)
    dur = 0.16
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(noise)
    mask = np.exp(-0.5 * ((freqs - 1800) / 850) ** 2)
    flt = np.fft.irfft(spec * mask, n=n)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.exp(-t * 20.0) * (0.65 + 0.35 * np.exp(-((t - 0.012) / 0.006) ** 2))
    return (flt / (np.max(np.abs(flt)) + 1e-9)) * env

def make_bass_note(freq, dur=0.22):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 8.0) * (1.0 - np.exp(-t * 350.0))
    # Punchy rounded saw-like sub bass
    sig = 0.72 * np.sin(2 * np.pi * freq * t) + 0.28 * np.sin(2 * np.pi * freq * 2 * t) + 0.12 * np.sin(2 * np.pi * freq * 3 * t)
    return sig * env

def make_arp(freq, dur=0.20):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 14.0) * (1.0 - np.exp(-t * 500.0))
    return (0.78 * np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 24)) * env

def make_impact():
    dur = 1.15
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 92.0 * np.exp(-t * 4.5) + 34.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 3.1)
    rng = np.random.default_rng(77)
    n = len(t)
    noise = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(noise)
    mask = np.exp(-0.5 * ((freqs - 900) / 700) ** 2)
    boom = np.fft.irfft(spec * mask, n=n)
    boom = (boom / (np.max(np.abs(boom)) + 1e-9)) * np.exp(-t * 4.8) * 0.42
    return sub * 0.75 + boom

def make_riser(dur=0.85):
    rng = np.random.default_rng(88)
    n = int(SR * dur)
    noise = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # Rising pitch sweep + air noise
    f_sw = 220.0 * (4.8 ** t)
    phase = 2 * np.pi * np.cumsum(f_sw) / SR
    tone = np.sin(phase) * (t ** 2.2) * 0.22
    env = t ** 2.6
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(noise)
    mask = np.exp(-0.5 * ((freqs - 2600) / 1500) ** 2)
    air = np.fft.irfft(spec * mask, n=n)
    air = (air / (np.max(np.abs(air)) + 1e-9)) * env * 0.45
    return tone + air

def make_ui_click():
    dur = 0.042
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.65 * np.sin(2 * np.pi * 2200 * t) + 0.35 * np.sin(2 * np.pi * 950 * t)) * np.exp(-t * 135.0)

def add(buf, sig, sec, gain=1.0, pan=0.5):
    s0 = max(0, int(sec * SR))
    s1 = min(len(buf), s0 + len(sig))
    if s1 <= s0:
        return
    c = sig[:s1 - s0] * gain
    buf[s0:s1, 0] += c * (1.0 - 0.36 * pan)
    buf[s0:s1, 1] += c * (0.64 + 0.36 * pan)

def build_mix():
    tl = load_timeline()
    total = float(tl["total_duration"])
    n = int(np.ceil(total * SR))
    music = np.zeros((n, 2), dtype=np.float64)
    sfx = np.zeros((n, 2), dtype=np.float64)
    vo = np.zeros((n, 2), dtype=np.float64)

    kick = make_kick()
    hat_c = make_hat(False)
    hat_o = make_hat(True)
    clap = make_clap()
    impact = make_impact()
    click = make_ui_click()

    # Driving electronic minor-to-uplifting chord roots (Em -> C -> G -> D)
    roots = [41.20, 32.70, 49.00, 36.71]  # E1, C1, G1, D1
    arp_scales = [
        [329.63, 392.00, 493.88, 659.25],  # Em
        [261.63, 329.63, 392.00, 523.25],  # C
        [293.66, 392.00, 493.88, 587.33],  # G
        [293.66, 369.99, 440.00, 587.33],  # D
    ]

    bar = BEAT * 4
    S = tl["scenes"]
    drop_start = S[1]["start"]
    outro_cut = total - 2.0

    # Driving beat + bassline
    step_idx = 0
    t_b = 0.0
    while t_b < outro_cut:
        b_idx = int(t_b // bar) % 4
        beat_in_bar = step_idx % 4
        is_drop = t_b >= drop_start - 0.02

        if is_drop:
            add(music, kick, t_b, gain=0.40)
            if beat_in_bar in (1, 3):
                add(music, clap, t_b, gain=0.14, pan=0.52)
            # Off-beat crisp open hat
            add(music, hat_o, t_b + BEAT * 0.5, gain=0.075, pan=0.65)
            add(music, hat_c, t_b, gain=0.055, pan=0.35)
            # 8th-note pumping synth bass
            add(music, make_bass_note(roots[b_idx] * 2.0, 0.21), t_b + BEAT * 0.5, gain=0.22)
            add(music, make_bass_note(roots[b_idx] * 2.0, 0.16), t_b + BEAT * 0.75, gain=0.12)
        else:
            # Intro tension pulse
            if beat_in_bar == 0:
                add(music, kick, t_b, gain=0.26)
            add(music, hat_c, t_b + BEAT * 0.5, gain=0.045, pan=0.6)

        # Shimmering 16th-style electronic arp pulse
        for sub in (0.0, 0.5):
            note = arp_scales[b_idx][(step_idx * 2 + int(sub * 2)) % 4]
            add(music, make_arp(note, 0.18), t_b + sub * BEAT, gain=0.052 if is_drop else 0.032, pan=0.2 + 0.6 * sub)

        t_b += BEAT
        step_idx += 1

    # Master music fade in/out
    fi = min(int(0.45 * SR), n // 4)
    fo = min(int(1.8 * SR), n // 4)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5

    # Risers & big cinematic impacts on key hype hits
    add(sfx, impact, 0.05, gain=0.45)
    add(sfx, make_riser(0.95), S[1]["start"] - 0.95, gain=0.24)
    add(sfx, impact, S[1]["start"], gain=0.42)
    add(sfx, make_riser(0.75), S[4]["start"] - 0.75, gain=0.20)
    add(sfx, impact, S[4]["start"], gain=0.34)
    add(sfx, make_riser(0.85), S[6]["start"] - 0.85, gain=0.26)
    add(sfx, impact, S[6]["start"], gain=0.50)

    # Tactile UI clicks synced to interactions
    add(sfx, click, S[2]["start"] + S[2]["duration"] * 0.25, gain=0.18)  # Add New
    add(sfx, click, S[2]["start"] + S[2]["duration"] * 0.78, gain=0.18)  # Copy Prompt
    for f in (0.38, 0.52, 0.66):
        add(sfx, click, S[3]["start"] + S[3]["duration"] * f, gain=0.15) # 3 AI decisions
    add(sfx, click, S[4]["start"] + S[4]["duration"] * 0.58, gain=0.16)  # Test click
    add(sfx, click, S[4]["start"] + S[4]["duration"] * 0.80, gain=0.18)  # Save
    add(sfx, click, S[5]["start"] + S[5]["duration"] * 0.72, gain=0.18)  # Filter click

    # Place voiceover + smooth ducking
    vo_env = np.zeros(n, dtype=np.float64)
    for sc in S:
        mono = decode_mp3_to_mono(sc["file"])
        rms = np.sqrt(np.mean(mono ** 2)) + 1e-9
        mono = mono * min(2.6, 0.19 / rms)
        s0 = int(sc["vo_start"] * SR)
        s1 = min(n, s0 + len(mono))
        vo[s0:s1, 0] += mono[:s1 - s0]
        vo[s0:s1, 1] += mono[:s1 - s0]
        vo_env[s0:s1] = 1.0

    win = int(0.20 * SR)
    csum = np.concatenate(([0.0], np.cumsum(vo_env)))
    half = win // 2
    hi = np.minimum(n, np.arange(n) + half)
    lo = np.maximum(0, np.arange(n) - half)
    smooth = (csum[hi] - csum[lo]) / np.maximum(1, hi - lo)
    # Keep beat punchy even under voice!
    duck = 0.52 - 0.24 * np.clip(smooth * 1.25, 0.0, 1.0)

    mix = vo * 1.06 + music * duck[:, None] + sfx * 0.90
    mix = soft_clip(mix, 1.18)
    peak = np.max(np.abs(mix)) + 1e-9
    mix *= 0.88 / peak

    out_wav = os.path.join(AUDIO, "master_mix_hype.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Hype master mix written: {out_wav} ({total:.2f}s, BPM={BPM}, peak={peak:.3f})")

if __name__ == "__main__":
    build_mix()
