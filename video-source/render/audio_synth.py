"""
Original Procedural Cyberpunk Electronic Soundtrack Synthesizer (100% royalty-free / original).
Generates stereo 44.1 kHz 16-bit PCM WAV files for the master intro video and 15-second preview.
"""
import os
import wave
import numpy as np

ROOT = r"c:\Users\rahul\OneDrive\Pictures\Documents\Github_Profile"
OUT_DIR = os.path.join(ROOT, "video-source", "assets")
os.makedirs(OUT_DIR, exist_ok=True)
SR = 44100

def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))

def soft_saw(phase):
    # Warm band-limited sawtooth approximation (sum of first 5 harmonics)
    out = np.sin(phase)
    for k in range(2, 6):
        out += ((-1) ** (k + 1)) * (1.0 / k) * np.sin(k * phase)
    return out * 0.52

def generate_track(duration_sec, out_path, bpm=112.0):
    n_samples = int(duration_sec * SR)
    t = np.linspace(0.0, duration_sec, n_samples, endpoint=False, dtype=np.float64)

    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4.0

    # D minor futuristic sci-fi chord progression (Dm -> Bb -> F -> C -> Gm -> Dm -> C -> A7sus4)
    chords = [
        [50, 57, 62, 65],  # Dm
        [46, 53, 58, 62],  # Bb
        [48, 57, 60, 65],  # F/C
        [48, 55, 60, 64],  # C
        [43, 50, 55, 58],  # Gm
        [50, 57, 62, 65],  # Dm
        [48, 55, 60, 64],  # C
        [45, 52, 57, 62],  # Asus4
    ]

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Lush Stereo Ambient Synth Pad + Deep Sub-Bass
    n_bars = int(np.ceil(duration_sec / bar_dur))
    for bar_i in range(n_bars):
        t0 = bar_i * bar_dur
        t1 = min(duration_sec, (bar_i + 1) * bar_dur)
        i0, i1 = int(t0 * SR), int(t1 * SR)
        if i1 <= i0:
            continue
        tb = t[i0:i1] - t0
        seg_len = t1 - t0
        # Smooth chord envelope
        env = np.minimum(1.0, tb / 0.35) * np.minimum(1.0, (seg_len - tb) / 0.35)
        env = np.clip(env, 0.0, 1.0)
        chord = chords[bar_i % len(chords)]

        # Sub-bass root (octave below)
        root_hz = midi_to_hz(chord[0] - 12)
        bass_pulse = 0.65 + 0.35 * np.sin(2.0 * np.pi * (bpm / 60.0) * tb)
        sub = np.sin(2.0 * np.pi * root_hz * tb) * 0.24 * bass_pulse * env
        left[i0:i1] += sub
        right[i0:i1] += sub

        # Detuned stereo pad voices
        for idx, note in enumerate(chord):
            hz = midi_to_hz(note)
            det = 1.003 if idx % 2 == 0 else 0.997
            pad_l = soft_saw(2.0 * np.pi * hz * tb) * 0.065 * env
            pad_r = soft_saw(2.0 * np.pi * (hz * det) * tb + 0.4) * 0.065 * env
            left[i0:i1] += pad_l
            right[i0:i1] += pad_r

    # 2. Cyberpunk 16th-Note Arpeggiator Pluck
    step_dur = beat_dur / 4.0
    n_steps = int(duration_sec / step_dur)
    arp_pattern = [0, 1, 2, 3, 2, 1, 3, 2]
    for st in range(n_steps):
        ts = st * step_dur
        i0 = int(ts * SR)
        i1 = min(n_samples, int((ts + step_dur * 0.92) * SR))
        if i1 <= i0:
            continue
        ta = t[i0:i1] - ts
        bar_i = int(ts / bar_dur)
        chord = chords[bar_i % len(chords)]
        note = chord[arp_pattern[st % len(arp_pattern)]] + 12
        hz = midi_to_hz(note)
        pluck_env = np.exp(-ta * 15.0) * (1.0 - np.exp(-ta * 220.0))
        sig = (np.sin(2.0 * np.pi * hz * ta) + 0.35 * np.sin(4.0 * np.pi * hz * ta)) * 0.085 * pluck_env
        pan = 0.5 + 0.35 * np.sin(st * 0.7)
        left[i0:i1] += sig * (1.0 - pan * 0.5)
        right[i0:i1] += sig * (0.5 + pan * 0.5)

    # 3. Subtle Electronic Kick Pulse on Beats 1 & 3 + Crisp Hi-Hat on Offbeats
    n_beats = int(duration_sec / beat_dur)
    rng = np.random.default_rng(2026)
    for b in range(n_beats):
        tb0 = b * beat_dur
        i0 = int(tb0 * SR)
        # Soft cyber kick
        k_len = int(0.16 * SR)
        i1 = min(n_samples, i0 + k_len)
        if i1 > i0:
            tk = t[i0:i1] - tb0
            freq_sweep = 48.0 + 75.0 * np.exp(-tk * 28.0)
            phase = 2.0 * np.pi * np.cumsum(freq_sweep) / SR
            kick = np.sin(phase) * np.exp(-tk * 16.0) * (0.24 if b % 2 == 0 else 0.14)
            left[i0:i1] += kick
            right[i0:i1] += kick
        # Subtle offbeat hi-hat tick
        hh0 = int((tb0 + beat_dur * 0.5) * SR)
        hh1 = min(n_samples, hh0 + int(0.035 * SR))
        if hh1 > hh0:
            th = t[hh0:hh1] - (tb0 + beat_dur * 0.5)
            noise = rng.uniform(-1.0, 1.0, hh1 - hh0)
            # High-pass feel via first difference
            hp = np.diff(noise, prepend=0.0)
            hat = hp * np.exp(-th * 95.0) * 0.03
            left[hh0:hh1] += hat * 0.9
            right[hh0:hh1] += hat * 1.1

    # Master smooth fade-in (1.2s) & fade-out (2.0s) + gentle soft limiter
    fade_in = np.minimum(1.0, t / 1.2)
    fade_out = np.minimum(1.0, (duration_sec - t) / 1.8)
    master_env = np.clip(fade_in * fade_out, 0.0, 1.0)
    left = np.tanh(left * master_env * 1.15) * 0.85
    right = np.tanh(right * master_env * 1.15) * 0.85

    interleaved = np.empty(n_samples * 2, dtype=np.int16)
    interleaved[0::2] = (left * 32767.0).astype(np.int16)
    interleaved[1::2] = (right * 32767.0).astype(np.int16)

    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"[AUDIO] Generated {out_path} ({duration_sec:.1f}s, {size_mb:.2f} MB)")

if __name__ == "__main__":
    generate_track(68.0, os.path.join(OUT_DIR, "soundtrack_master.wav"), bpm=112.0)
    generate_track(15.0, os.path.join(OUT_DIR, "soundtrack_preview.wav"), bpm=122.0)
