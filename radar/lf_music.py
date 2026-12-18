"""Bright background music for radar long-form, synthesized here (no third-party audio).

Owner 2026-12-15: the old slow pad felt gloomy; he wants something brighter.
Major key, I-V-vi-IV (C G Am F), about 104 BPM, plucked 8th-note arpeggio, soft bass and a light shaker.
"""
import numpy as np

CHORDS = [  # root (bass) and three chord tones, Hz
    (65.41, [261.63, 329.63, 392.00]),   # C
    (49.00, [246.94, 293.66, 392.00]),   # G
    (55.00, [220.00, 261.63, 329.63]),   # Am
    (43.65, [220.00, 261.63, 349.23]),   # F
]


def _pluck(f, sr, dur, rng):
    """Karplus-Strong string: a warm plucked note (ukulele/kalimba-like)."""
    p = max(2, int(sr / f)); n = int(sr * dur)
    buf = rng.uniform(-1, 1, p); out = np.empty(n)
    for i in range(0, n, p):
        k = min(p, n - i); out[i:i + k] = buf[:k]
        buf = 0.996 * 0.5 * (buf + np.roll(buf, -1))
    return out


def _bell(f, sr, dur):
    t = np.arange(int(sr * dur)) / sr
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 5)


def bright_bed(n, sr, seed=0, style='pluck', bpm=104):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm; bar = 4 * beat; out = np.zeros(n + sr * 2)
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]  # 8th notes over chord tones
    notes = {}
    for i in range(int(n / sr / bar) + 1):
        root, tones = CHORDS[i % 4]; a = int(i * bar * sr)
        for k, idx in enumerate(pattern):
            f = tones[idx] * (2 if (k == 7 and i % 2) else 1)
            key = (round(f, 2), style)
            if key not in notes:
                notes[key] = _pluck(f, sr, 0.6, rng) * 0.5 if style == 'pluck' else _bell(f, sr, 0.6)
            s = a + int(k * beat / 2 * sr); y = notes[key] * (1.0 if k % 2 == 0 else 0.75)
            out[s:s + len(y)] += y[: max(0, len(out) - s)]
        for k in (0, 2):  # soft bass on beats 1 and 3
            t = np.arange(int(sr * beat * 1.8)) / sr
            y = 0.9 * np.sin(2 * np.pi * root * 2 * t) * np.minimum(1, t / 0.02) * np.exp(-t * 2.2)
            s = a + int(k * beat * sr); out[s:s + len(y)] += y[: max(0, len(out) - s)]
        for k in range(8):  # shaker on the off-beats
            if k % 2:
                L = int(0.05 * sr); y = rng.standard_normal(L) * np.exp(-np.arange(L) / (0.012 * sr)) * 0.12
                y = np.diff(y, prepend=0)  # brighter
                s = a + int(k * beat / 2 * sr); out[s:s + L] += y[: max(0, len(out) - s)]
    out = out[:n]
    fade = int(sr * 2); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return (out / max(1e-6, np.abs(out).max()) * 0.11).astype(np.float32)
