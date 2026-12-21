"""
Synthesize a refined, modern ambient-tech soundtrack + subtle transition SFX + voiceover mix.
Uses only numpy + stdlib wave + ffmpeg — crisp 48kHz stereo WAV.
"""
import json
import os
import subprocess
import wave
import numpy as np

BASE = r"C:\Users\akash\.gemini\antigravity\brain\ea0bb92a-a455-4fb7-af65-9b97d531439e\scratch\devum-demo"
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

def soft_clip(x: np.ndarray, drive: float = 1.1) -> np.ndarray:
    return np.tanh(x * drive) / np.tanh(drive)

def make_pad_chord(freqs, dur, sr=SR, phase_offset=0.0):
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float64)
    left = np.zeros_like(t)
    right = np.zeros_like(t)
    for idx, f in enumerate(freqs):
        # Gentle detuned unison for lush warmth (no harsh buzzing)
        det = 0.0028 * (1 if idx % 2 == 0 else -1)
        lfo = 1.0 + 0.0012 * np.sin(2 * np.pi * (0.18 + 0.05 * idx) * t + phase_offset)
        w1 = np.sin(2 * np.pi * f * (1 - det) * t * lfo + phase_offset + idx)
        w2 = np.sin(2 * np.pi * f * (1 + det) * t * lfo + phase_offset + idx * 1.7)
        # Subtle warm 2nd harmonic
        w3 = 0.18 * np.sin(2 * np.pi * f * 2 * t + phase_offset)
        amp = 1.0 / (len(freqs) * (1.0 + 0.18 * idx))
        pan = 0.25 + 0.5 * (idx / max(1, len(freqs) - 1))
        left += amp * (0.65 * w1 + 0.35 * w2 + w3) * (1.0 - 0.38 * pan)
        right += amp * (0.35 * w1 + 0.65 * w2 + w3) * (0.62 + 0.38 * pan)
    # Smooth crossfade envelope
    env = np.ones_like(t)
    fi = min(int(sr * 0.9), len(t) // 4)
    fo = min(int(sr * 1.1), len(t) // 4)
    env[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return np.stack([left * env, right * env], axis=1)

def make_pluck(freq, dur=0.38, sr=SR):
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float64)
    env = np.exp(-t * 9.5) * (1 - np.exp(-t * 280))
    sig = (np.sin(2 * np.pi * freq * t) + 0.30 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 18)) * env
    return sig

def make_whoosh(dur=0.45, sr=SR):
    rng = np.random.default_rng(42)
    n = int(sr * dur)
    noise = rng.standard_normal(n)
    # Simple moving-average bandpass sweep feel via FFT filtering
    freqs = np.fft.rfftfreq(n, 1 / sr)
    spec = np.fft.rfft(noise)
    # Warm mid-air whoosh (300 - 2400 Hz)
    mask = np.exp(-0.5 * ((freqs - 950) / 520) ** 2)
    filtered = np.fft.irfft(spec * mask, n=n)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 2.2
    mx = np.max(np.abs(filtered)) + 1e-9
    return (filtered / mx) * env

def make_soft_chime(freq=880.0, dur=0.55, sr=SR):
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float64)
    env = np.exp(-t * 6.5) * (1 - np.exp(-t * 320))
    sig = (0.75 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 1.5 * t) * np.exp(-t * 10)) * env
    return sig

def make_kick(sr=SR):
    dur = 0.22
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float64)
    f = 95 * np.exp(-t * 24) + 38
    phase = 2 * np.pi * np.cumsum(f) / sr
    env = np.exp(-t * 14) * (1 - np.exp(-t * 450))
    return np.sin(phase) * env

def build_mix():
    tl = load_timeline()
    total = float(tl["total_duration"])
    n_samples = int(np.ceil(total * SR))
    music = np.zeros((n_samples, 2), dtype=np.float64)
    sfx = np.zeros((n_samples, 2), dtype=np.float64)
    vo = np.zeros((n_samples, 2), dtype=np.float64)

    # Warm uplifting modern progression (Amaj9 -> F#m9 -> Dmaj9 -> Eadd9)
    chords = [
        [110.00, 164.81, 207.65, 246.94, 277.18],  # A maj9
        [92.50,  138.59, 164.81, 207.65, 220.00],  # F#m9
        [73.42,  146.83, 185.00, 220.00, 277.18],  # D maj9
        [82.41,  123.47, 164.81, 207.65, 246.94],  # E6/9 feel
    ]
    bar = 4.0
    pos = 0.0
    ci = 0
    while pos < total:
        d = min(bar + 0.9, total - pos)
        if d <= 0.2:
            break
        chord = make_pad_chord(chords[ci % len(chords)], d, phase_offset=ci * 0.7)
        s0 = int(pos * SR)
        s1 = min(n_samples, s0 + len(chord))
        music[s0:s1] += chord[:s1 - s0] * 0.42
        ci += 1
        pos += bar

    # Subtle rhythmic crystalline arpeggio (clean Stripe/Linear launch energy)
    arp_notes = [
        [440.00, 554.37, 659.25, 830.61],  # A
        [369.99, 440.00, 554.37, 659.25],  # F#m
        [293.66, 369.99, 440.00, 554.37],  # D
        [329.63, 415.30, 493.88, 659.25],  # E
    ]
    beat = 0.50  # 120 BPM
    step = 0
    t_arp = 0.5
    while t_arp < total - 1.2:
        chord_idx = int(t_arp // bar) % len(arp_notes)
        note = arp_notes[chord_idx][step % 4]
        pl = make_pluck(note, 0.42)
        s0 = int(t_arp * SR)
        s1 = min(n_samples, s0 + len(pl))
        pan = 0.3 + 0.4 * ((step % 4) / 3.0)
        amp = 0.045 if t_arp > 2.0 else 0.025
        sfx_slice = pl[:s1 - s0] * amp
        music[s0:s1, 0] += sfx_slice * (1.0 - pan * 0.5)
        music[s0:s1, 1] += sfx_slice * (0.5 + pan * 0.5)
        step += 1
        t_arp += beat * 0.5

    # Ultra-subtle low pulse kick starting after hook
    kick = make_kick()
    t_k = tl["scenes"][1]["start"]
    while t_k < total - 2.2:
        s0 = int(t_k * SR)
        s1 = min(n_samples, s0 + len(kick))
        k = kick[:s1 - s0] * 0.09
        music[s0:s1, 0] += k
        music[s0:s1, 1] += k
        t_k += 1.0

    # Master fade in/out on music bed
    fi = int(1.0 * SR)
    fo = int(2.2 * SR)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.6

    # Place voiceover tracks + compute sidechain ducking envelope
    vo_env = np.zeros(n_samples, dtype=np.float64)
    for sc in tl["scenes"]:
        mono = decode_mp3_to_mono(sc["file"])
        # Normalize each clip gently for consistent loudness
        rms = np.sqrt(np.mean(mono ** 2)) + 1e-9
        target_rms = 0.16
        mono = mono * min(2.4, target_rms / rms)
        s0 = int(sc["vo_start"] * SR)
        s1 = min(n_samples, s0 + len(mono))
        vo[s0:s1, 0] += mono[:s1 - s0]
        vo[s0:s1, 1] += mono[:s1 - s0]
        # Track active speaking region for gentle ducking
        vo_env[s0:s1] = 1.0

        # Transition SFX on scene change (subtle air whoosh + soft harmonic tick)
        if s0 > SR * 0.8:
            wh = make_whoosh(0.42) * 0.075
            ws0 = max(0, int((sc["start"] - 0.12) * SR))
            ws1 = min(n_samples, ws0 + len(wh))
            sfx[ws0:ws1, 0] += wh[:ws1 - ws0] * 0.85
            sfx[ws0:ws1, 1] += wh[:ws1 - ws0] * 1.0

    # Specific accent chimes (validation pass & live preview drop)
    s4 = tl["scenes"][3]
    for off, freq in [(2.6, 587.33), (3.1, 739.99), (3.6, 880.00)]:
        ch = make_soft_chime(freq, 0.45) * 0.06
        cs0 = min(n_samples - 1, int((s4["start"] + off) * SR))
        cs1 = min(n_samples, cs0 + len(ch))
        sfx[cs0:cs1, 0] += ch[:cs1 - cs0]
        sfx[cs0:cs1, 1] += ch[:cs1 - cs0] * 0.9

    s6 = tl["scenes"][5]
    for off, freq in [(2.8, 659.25), (3.05, 987.77)]:
        ch = make_soft_chime(freq, 0.55) * 0.075
        cs0 = min(n_samples - 1, int((s6["start"] + off) * SR))
        cs1 = min(n_samples, cs0 + len(ch))
        sfx[cs0:cs1, 0] += ch[:cs1 - cs0] * 0.9
        sfx[cs0:cs1, 1] += ch[:cs1 - cs0]

    # Smooth ducking envelope (~280ms moving average via O(N) prefix sum)
    win = int(0.28 * SR)
    csum = np.concatenate(([0.0], np.cumsum(vo_env)))
    half = win // 2
    idx_hi = np.minimum(n_samples, np.arange(n_samples) + half)
    idx_lo = np.maximum(0, np.arange(n_samples) - half)
    smooth_env = (csum[idx_hi] - csum[idx_lo]) / np.maximum(1, idx_hi - idx_lo)
    # Music sits at 0.34 when silent, ducks cleanly to 0.13 while voice speaks
    duck = 0.34 - 0.21 * np.clip(smooth_env * 1.2, 0.0, 1.0)
    mix = vo * 1.05 + music * duck[:, None] + sfx

    # Gentle mastering soft clip & normalize to -1.5 dBFS peak
    mix = soft_clip(mix, 1.05)
    peak = np.max(np.abs(mix)) + 1e-9
    mix = mix * (0.84 / peak)

    out_wav = os.path.join(AUDIO, "master_mix.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Master mix written: {out_wav} ({total:.2f}s, peak={peak:.3f})")

if __name__ == "__main__":
    build_mix()
