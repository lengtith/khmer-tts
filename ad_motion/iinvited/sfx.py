"""Synthesized sound effects (no music) for the iInvited partner ad.  All return float32 mono @ SR."""
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def _norm(x, peak=0.9):
    return (x / (np.abs(x).max() + 1e-9) * peak).astype(np.float32)


def whoosh(d=0.5, f0=250, f1=4000, peak_at=0.65, up=True):
    """Air swoosh: noise through a band-pass that sweeps, bell envelope."""
    n = int(d * SR); noise = rng.standard_normal(n)
    f, tt, Z = signal.stft(noise, SR, nperseg=1024)
    k = np.clip(tt / d, 0, 1)
    k = k if up else 1 - k
    fc = f0 * (f1 / f0) ** k                                   # centre per frame
    lf = np.log2(np.maximum(f, 20))[:, None]
    Z *= np.exp(-((lf - np.log2(fc)[None, :]) ** 2) / (2 * 0.7 ** 2))   # ~1-octave gaussian band
    out = signal.istft(Z, SR, nperseg=1024)[1][:n]
    out = np.pad(out, (0, n - len(out)))
    t = np.linspace(0, 1, n)
    e = np.where(t < peak_at, (t / peak_at) ** 2, ((1 - t) / (1 - peak_at)) ** 1.5)
    return _norm(_lp(out * e, 9000), 0.8)


def swipe(d=0.22):
    return _norm(whoosh(d, 1200, 7000, 0.4), 0.6)


def pop(f0=900, f1=320, d=0.09):
    t = _t(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 38)
    x[: int(0.002 * SR)] += rng.standard_normal(int(0.002 * SR)) * 0.3
    return _norm(x, 0.85)


def click(d=0.03):
    t = _t(d)
    x = np.sin(2 * np.pi * 3800 * t) * np.exp(-t * 300)
    nb = _hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 700)
    return _norm(x * 0.6 + nb, 0.7)


def tick():
    t = _t(0.02)
    return _norm(np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 400), 0.5)


def impact(d=0.9):
    t = _t(d)
    f = 110 * (36 / 110) ** np.clip(t / 0.35, 0, 1)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5)
    hit = _lp(rng.standard_normal(len(t)), 2200) * np.exp(-t * 35)
    x = np.tanh(1.6 * (sub + 0.6 * hit))
    return _norm(x, 0.95)


def ding(f=1568, d=1.6, bright=1.0):
    t = _t(d)
    x = np.zeros_like(t)
    for mult, amp, dec in ((1, 1.0, 3.2), (2.0, 0.45 * bright, 4.5), (3.01, 0.25 * bright, 6), (4.2, 0.12 * bright, 9)):
        x += amp * np.sin(2 * np.pi * f * mult * t) * np.exp(-t * dec)
    x *= np.clip(t / 0.003, 0, 1)
    return _norm(x, 0.7)


def sparkle(d=0.8, n=14):
    out = np.zeros(int(d * SR))
    for i in range(n):
        st = int((i / n) * (d - 0.15) * SR + rng.uniform(0, 0.03) * SR)
        f = rng.uniform(2600, 4200) * (1 + 0.6 * i / n)
        t = _t(0.12)
        b = np.sin(2 * np.pi * f * t) * np.exp(-t * 35) * rng.uniform(0.4, 1)
        out[st:st + len(b)] += b[: len(out) - st]
    return _norm(out, 0.55)


def kaching():
    a = click(0.04)
    b = ding(2093, 1.2, 1.2); c = ding(2637, 1.2, 1.2)
    met = _bp(rng.standard_normal(int(0.25 * SR)), 4000, 9000) * np.exp(-_t(0.25) * 18)
    out = np.zeros(int(1.4 * SR))
    out[: len(a)] += a
    out[int(0.05 * SR):][: len(b)] += b[: len(out) - int(0.05 * SR)]
    s = int(0.12 * SR); out[s:s + len(c)] += c[: len(out) - s]
    out[: len(met)] += met * 0.6
    return _norm(out, 0.8)


def riser(d=1.2):
    n = int(d * SR); t = np.linspace(0, 1, n)
    nz = whoosh(d, 300, 6000, 0.97)
    f = 180 * (900 / 180) ** t
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    return _norm((nz + tone) * t ** 1.5, 0.7)


def stamp():
    a = impact(0.6)
    th = _lp(rng.standard_normal(int(0.08 * SR)), 900) * np.exp(-_t(0.08) * 40)
    a[: len(th)] += th * 0.8
    return _norm(a, 0.95)


def typing(d=1.0, n=9):
    out = np.zeros(int(d * SR))
    for i in range(n):
        st = int(rng.uniform(0, d - 0.05) * SR)
        c = click(0.025) * rng.uniform(0.3, 0.7)
        out[st:st + len(c)] += c
    return _norm(out, 0.5)


def heart_pops(d=1.2, n=6):
    out = np.zeros(int(d * SR))
    for i in range(n):
        st = int(i / n * (d - 0.12) * SR)
        p = pop(rng.uniform(900, 1400), rng.uniform(500, 700), 0.07) * 0.5
        out[st:st + len(p)] += p
    return _norm(out, 0.5)


BANK = {"whoosh": whoosh, "swipe": swipe, "pop": pop, "click": click, "tick": tick, "impact": impact,
        "ding": ding, "sparkle": sparkle, "kaching": kaching, "riser": riser, "stamp": stamp,
        "typing": typing, "hearts": heart_pops,
        "whoosh_down": lambda: whoosh(0.5, 3500, 300, 0.35)}


def reverb(x, mix=0.14, decay=0.28, length=1.0):
    t = _t(length)
    ir = rng.standard_normal(len(t)) * np.exp(-t / decay)
    ir = _lp(ir, 6000); ir /= np.abs(ir).sum() ** 0.5 * 6
    wet = signal.fftconvolve(x, ir)[: len(x)]
    return x + mix * wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max()


def render_bus(cues, total):
    """cues: list of (time_s, name, gain_db). Returns float32 mono bus."""
    bus = np.zeros(int((total + 2) * SR), np.float32)
    cache = {}
    for t, name, gdb in cues:
        if name not in cache:
            cache[name] = BANK[name]()
        s = cache[name] * 10 ** (gdb / 20)
        a = int(max(0, t) * SR)
        bus[a:a + len(s)] += s[: len(bus) - a]
    return reverb(bus).astype(np.float32)[: int(total * SR)]
