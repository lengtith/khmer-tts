"""Documentary voice mastering (Jukeleang, user 2026-12-15): warm low end, presence + air, steady compression,
light room, loudness -17 LUFS. Targets measured from the reference video's mix (fuller 120-500 Hz, brighter 4 kHz+,
~14.5 dB dynamics, -17.2 LUFS); applied partly, since that mix also carries music.
master(w, sr) -> float32 mono, same length.
"""
import numpy as np


def peak_limit(y, sr, ceiling_db=-1.5, look_ms=2.5):
    """Transparent look-ahead peak limiter: gain dips smoothly over ~2*look_ms around a peak, never clips or bends the
    wave. For the deep male voice's 0.1-0.6 ms glottal spikes (17 dB over the speech) that capped loudness per line."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    y = np.asarray(y, dtype=np.float32); c = 10 ** (ceiling_db / 20)
    need = np.minimum(1.0, c / np.maximum(np.abs(y), 1e-9))
    L = max(3, int(sr * look_ms / 1000) * 2 + 1)
    g = uniform_filter1d(minimum_filter1d(need, L), L)        # box-average of the min-filter: <= need at every sample
    g = uniform_filter1d(minimum_filter1d(g, L), L)           # second pass: smoother, still <= need
    return (y * g).astype(np.float32)


def master(w, sr, lufs=-20.0, room=0.05, gate_gaps=True, dehiss=0.75, peak_db=-3.0):
    import pyloudnorm as pyln
    from pedalboard import (Compressor, HighpassFilter, HighShelfFilter, LowpassFilter, PeakFilter,
                            Pedalboard, Reverb)
    w = np.asarray(w, dtype=np.float32)
    if dehiss:              # user 2026-12-15 "voice still has noise": the clone carries a 7-16 kHz hiss haze UNDER the
        import noisereduce as nr    # words (gaps are already silent), so a gap-profile denoise can't see it: track it
        w = nr.reduce_noise(y=w, sr=sr, stationary=False, prop_decrease=dehiss,     # over time instead
                            freq_mask_smooth_hz=300, time_mask_smooth_ms=60).astype(np.float32)
    chain = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=80),
        PeakFilter(cutoff_frequency_hz=200, gain_db=3.5, q=0.8),
        PeakFilter(cutoff_frequency_hz=380, gain_db=2.0, q=1.0),
        PeakFilter(cutoff_frequency_hz=3200, gain_db=2.5, q=0.9),
        HighShelfFilter(cutoff_frequency_hz=5000, gain_db=2.0, q=0.7),     # was +7: it lifted the hiss
        LowpassFilter(cutoff_frequency_hz=11000),
        Compressor(threshold_db=-26, ratio=2.0, attack_ms=15, release_ms=150),   # gentle: no pumping
        Reverb(room_size=0.18, damping=0.7, wet_level=room, dry_level=1.0 - room / 2, width=0.0),
    ])
    y = chain(w, sr)
    meter = pyln.Meter(sr)
    # studio-clean gain only (user 2026-12-15 "សំលេងបែក"): the old tanh soft-clip bent 60-240 peaks per line = distortion.
    # Loudness by plain gain; if that would put a peak above peak_db, use less gain (never clip, never limit).
    y = peak_limit(y * 10 ** ((lufs - meter.integrated_loudness(y)) / 20), sr, peak_db)   # same loudness every line
    if gate_gaps:           # compression + room lift the noise floor: silence the gaps again (user: no noise)
        from .clean import gate
        y = gate(y, sr, floor_db=-70)
    return y[: len(w)].astype(np.float32)


def trim_pauses(w, sr, keep=0.55, longer_than=0.7, below=38.0):
    """Shorten every pause inside a line that is longer than `longer_than` s to `keep` s (cut from its silent middle).
    Template step for jukeleang_ref (user 2026-12-15): long 0.8-0.9 s stalls were trimmed by hand before."""
    w = np.asarray(w, dtype=np.float32); hop = int(0.01 * sr)
    fr = w[: len(w) // hop * hop].reshape(-1, hop)
    e = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    quiet = e < np.percentile(e, 90) - below
    runs, s = [], None
    for i, q in enumerate(quiet):
        if q and s is None: s = i
        if not q and s is not None: runs.append((s, i)); s = None
    out, pos = [], 0
    for a, b in runs:
        if a <= 5 or b >= len(quiet) - 5 or (b - a) / 100 <= longer_than:     # leading/trailing silence stays
            continue
        cut = (b - a - int(keep * 100)) * hop; m = (a + b) // 2 * hop
        out.append(w[pos:m - cut // 2]); pos = m - cut // 2 + cut
    out.append(w[pos:])
    return np.concatenate(out).astype(np.float32)


def studio_mix(vo, bus, sr, lufs=-16.0, bus_db=-12.0, ceiling_db=-1.5):
    """Video soundtrack the studio way (PlanIt promo template, user 2026-12-15 "voice is good now"): the lines are
    mastered once (master()); here only plain gain to `lufs`, SFX bus `bus_db` under, one transparent peak_limit.
    Never loudnorm/alimiter on top (they pumped and cracked the voice). Returns (vo_gained, mix)."""
    import pyloudnorm as pyln
    meter = pyln.Meter(sr)
    vo = np.asarray(vo, dtype=np.float32)
    vom = vo * 10 ** ((lufs - meter.integrated_loudness(vo)) / 20)
    n = len(vom)
    if bus is not None and len(bus):
        b = np.zeros(n, np.float32); m = min(n, len(bus))
        b[:m] = bus[:m] / (np.abs(bus[:m]).max() + 1e-9) * 10 ** (bus_db / 20)
        mix = vom + b
    else:
        mix = vom.copy()
    return vom.astype(np.float32), peak_limit(mix, sr, ceiling_db)
