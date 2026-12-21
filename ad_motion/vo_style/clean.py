"""Noise cleanup for voice clips (user 2026-12-15: "make sure no noise").
denoise(w, sr): high-pass + mild spectral noise reduction (noise profile = the clip's own quietest frames).
gate(w, sr): silence the gaps between phrases (smooth 10 ms ramps; speech untouched).
"""
import numpy as np


def _frames_db(w, hop):
    fr = w[: len(w) // hop * hop].reshape(-1, hop)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)


def gate(w, sr, below=38.0, hold=0.06, floor_db=-80.0):
    """Frames more than `below` dB under the loud speech level (90th pct) are faded to `floor_db`."""
    w = np.asarray(w, dtype=np.float32)
    hop = int(0.01 * sr)
    e = _frames_db(w, hop)
    open_ = e > np.percentile(e, 90) - below
    k = max(1, int(hold * 100))                      # keep the gate open a little around speech
    open_ = np.convolve(open_.astype(float), np.ones(2 * k + 1), "same") > 0
    g = np.where(open_, 1.0, 10 ** (floor_db / 20))
    g = np.convolve(g, np.ones(3) / 3, "same")        # ~10 ms ramps between frames
    env = np.repeat(g, hop)
    env = np.concatenate([env, np.full(len(w) - len(env), env[-1] if len(env) else 1.0)])
    return (w * env).astype(np.float32)


def denoise(w, sr, strength=0.7):
    import noisereduce as nr
    from pedalboard import HighpassFilter, Pedalboard
    w = Pedalboard([HighpassFilter(cutoff_frequency_hz=70)])(np.asarray(w, dtype=np.float32), sr)
    hop = int(0.01 * sr)
    e = _frames_db(w, hop)
    quiet = np.where(e < np.percentile(e, 15))[0]
    noise = np.concatenate([w[i * hop:(i + 1) * hop] for i in quiet]) if len(quiet) > 20 else None
    y = nr.reduce_noise(y=w, sr=sr, y_noise=noise, stationary=noise is not None, prop_decrease=strength)
    return y.astype(np.float32)


def clean(w, sr):
    return gate(denoise(w, sr), sr)
