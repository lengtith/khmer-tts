"""Measure a take (pitch, speed, level, pauses, intonation) and judge it against a style preset."""
import sys

import os

import numpy as np

from .styles import ROOT

sys.path[:0] = [str(ROOT / "resistor"), str(ROOT / "ldr")]
from res_vo import MAX_PAUSE, profile  # noqa: E402
from ldr_vo import take_ok  # noqa: E402

F0_TOL, FLAT_MIN, CPS_TOL = 0.06, 0.75, 0.12


def intonation(w, sr):
    """Pitch movement in semitones around the take's median f0: SD and 5-95% range. Zeros if hardly voiced."""
    import librosa
    f0, _, _ = librosa.pyin(np.asarray(w, dtype=np.float32), fmin=70, fmax=450, sr=sr, frame_length=2048)
    f = f0[~np.isnan(f0)]
    if len(f) < 20:
        return {"st_sd": 0.0, "st_range": 0.0}
    st = 12 * np.log2(f / np.median(f))
    lo, hi = np.percentile(st, [5, 95])
    return {"st_sd": float(st.std()), "st_range": float(hi - lo)}


def praat_f0(w, sr):
    """Median f0 by Praat autocorrelation. Steadier than pyin on voices with wide intonation (jukeleang_ref: pyin
    read one take 20% low, Praat matched the ear, user 2026-12-15)."""
    import parselmouth
    f = parselmouth.Sound(np.asarray(w, dtype=np.float64), sr).to_pitch_ac(pitch_floor=60, pitch_ceiling=300)
    f = f.selected_array["frequency"]; f = f[f > 0]
    return float(np.median(f)) if len(f) else 0.0


def voice_breaks(w, sr):
    """Voice cracks per minute: jumps > 5 semitones between neighbouring voiced 10 ms frames (Praat), merged within
    0.15 s. User 2026-12-15 'voice is breaking': the accepted PlanIt Kaizen lines sit ~10-25/min, the rejected ~30-40."""
    import parselmouth
    p = parselmouth.Sound(np.asarray(w, dtype=np.float64), sr).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=320)
    f, ts = p.selected_array["frequency"], p.xs()
    last, n = -1.0, 0
    for i in range(1, len(f)):
        if f[i] > 0 and f[i - 1] > 0 and abs(12 * np.log2(f[i] / f[i - 1])) > 5 and ts[i] - last > 0.15:
            n += 1; last = ts[i]
    return n / max(1e-6, len(w) / sr) * 60


def tail_silence(w, sr, below=35.0):
    """Seconds of quiet at the very end of a take. ~0 = the model stopped mid-sound (last word cut off)."""
    w = np.asarray(w, dtype=np.float32); hop = int(0.01 * sr)
    if len(w) < hop * 10:
        return 0.0
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    quiet = e < np.percentile(e, 90) - below
    n = 0
    for q in quiet[::-1]:
        if not q:
            break
        n += 1
    return n / 100


from .asr_check import CUT_TAIL  # noqa: E402

CUT_END = 0.04   # s of end silence below this = cut ending (2026-12-16: chunks 7/14 of llm_intro ended mid-sound)


def measure(w, sr, text, praat=False):
    m = {**profile(w, sr, text), **intonation(w, sr), "tail": tail_silence(w, sr)}
    if os.environ.get("ASR_CHECK", "1") != "0" and text:
        from .asr_check import check as said      # Khmer speech-to-text: was the last part of the line really said?
        m["said_end"] = said(w, sr, text, full=False)["tail"]
    if praat:
        m["f0"] = praat_f0(w, sr)
        m["breaks"] = voice_breaks(w, sr)
    return m


def flags(m, p):
    """Why this take is off the style (empty list = fine)."""
    out = []
    if not p.f0 or abs(m["f0"] - p.f0) / p.f0 > F0_TOL:
        out.append(f"f0 {100 * (m['f0'] - p.f0) / p.f0:+.0f}%")
    if m["st_range"] < FLAT_MIN * p.st_range:
        out.append(f"flat {m['st_range']:.1f}st<{FLAT_MIN * p.st_range:.1f}")
    if abs(m["cps"] - p.cps) / p.cps > CPS_TOL:
        out.append(f"cps {m['cps']:.1f}")
    if m["max_pause"] > MAX_PAUSE:
        out.append(f"pause {m['max_pause']:.1f}s")
    if not take_ok(m["cps"]):
        out.append("too fast")
    if getattr(p, "max_breaks", 0) and m.get("breaks", 0) > p.max_breaks:
        out.append(f"breaks {m['breaks']:.0f}/min")
    if m.get("tail", 1.0) < CUT_END:
        out.append("cut ending")
    if m.get("said_end", 1.0) < CUT_TAIL:
        out.append(f"missing end words {m['said_end']:.1f}")
    return out


def score(m, p):
    """Lower = closer to the style. res_vo's pitch/speed/level/stall terms plus intonation."""
    return (abs(m["f0"] - p.f0) / 12 + abs(m["cps"] - p.cps) / 1.0 + abs(m["rms"] - p.rms) / 6
            + max(0.0, m["max_pause"] - MAX_PAUSE) * 6 + (100 if not take_ok(m["cps"]) else 0)
            + abs(m["st_range"] - p.st_range) / 2 + abs(m["st_sd"] - p.st_sd) / 0.5
            + (max(0.0, m.get("breaks", 0) - p.max_breaks) / 4 if getattr(p, "max_breaks", 0) else 0.0)
            + (5.0 if m.get("tail", 1.0) < CUT_END else 0.0)
            + (50.0 if m.get("said_end", 1.0) < CUT_TAIL else 0.0))     # a take that drops its last words never wins
