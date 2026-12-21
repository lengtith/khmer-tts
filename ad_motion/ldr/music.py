"""Synthesized ambient science bed (no licensing). MUSIC=<file> in render_ldr overrides it."""
import numpy as np

CHORDS = [[220.0, 277.18, 329.63, 440.0], [196.0, 246.94, 293.66, 392.0],
          [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 329.63, 392.0]]   # A  G  F  G(sus)


def bed(seconds, sr):
    n = int(round(seconds * sr))
    t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    seg = 8.0                                     # one chord per 8 s, crossfaded
    for i, ch in enumerate(CHORDS * int(np.ceil(seconds / (seg * len(CHORDS)) + 1))):
        a, b = i * seg - 2.0, (i + 1) * seg + 2.0
        if a > seconds:
            break
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        tt = t[m]
        env = np.clip((tt - a) / 2.0, 0, 1) * np.clip((b - tt) / 2.0, 0, 1)
        sig = np.zeros_like(tt)
        for k, f in enumerate(ch):
            for det in (-0.6, 0.6):                # slight detune = soft pad
                sig += np.sin(2 * np.pi * (f + det) * tt + k) / (k + 1.5)
        sig += 0.25 * np.sin(2 * np.pi * ch[0] / 2 * tt)          # sub
        out[m] += (sig * env).astype(np.float32)
    # slow filter-like swell + shimmer
    out *= (0.75 + 0.25 * np.sin(2 * np.pi * t / 16.0)).astype(np.float32)
    shimmer = 0.04 * np.sin(2 * np.pi * 1760 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5.0)) ** 4
    out += shimmer.astype(np.float32)
    fade = np.minimum(1, np.minimum(t / 2.0, (seconds - t) / 3.0)).clip(0, 1)
    out *= fade.astype(np.float32)
    peak = np.abs(out).max() or 1.0
    return (out / peak * 0.85).astype(np.float32)


def whoosh(sr, length=1.2, seed=0):
    rng = np.random.default_rng(seed)
    n = int(length * sr)
    noise = rng.standard_normal(n).astype(np.float32)
    # crude band-pass sweep: moving average of varying width
    t = np.linspace(0, 1, n)
    out = np.zeros(n, np.float32)
    acc = np.cumsum(noise)
    for i in range(n):
        w = int(2 + 60 * (1 - t[i]))
        j = max(0, i - w)
        out[i] = (acc[i] - acc[j]) / (i - j or 1)
    env = np.sin(np.pi * t) ** 2
    out *= env
    return (out / (np.abs(out).max() or 1) * 0.6).astype(np.float32)
