"""Render engine for motion style 6 `quantum` (shared by every package in this style).

A package gives: script.json, a scenes module with SCENES {scene: fn(img, lt, c)} and optional CUES(c) -> [(t, sfx, dB)],
and its VO dir. The engine does timing (VO + short gaps = fast pace), background, handle badge, karaoke captions,
fade-zoom transitions, slow push-in camera, end card, audio mix (VO + ducked music bed + SFX) and chunked rendering.

  ENGINE.run(pkg_dir, scenes_module, vo_dir, out_dir, out_name)
  HORIZONTAL=1 -> 16:9 (default 9:16).  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> <pkg>/out/stills_<fmt>/
c (scene context): start, dur, vs (VO start, local), vo (VO length), i, line, at(phrase) -> local time it's spoken.
Optional module hooks (other styles reuse the engine, e.g. atom/ = dark 3D look): background(size, t), BADGE (bool),
end_card(img, k, lt), finish(img_rgb, frame) -> RGB, transition(A, B, k), PUSH (push-in amount),
PACE = dict(lead, gap, end_card, tighten, cps).
"""
import json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(D), str(ROOT), str(ROOT / "iinvited"), str(ROOT / "ldr")]
import quantum_theme as Q  # noqa: E402
import contact  # noqa: E402

HORIZ = bool(os.environ.get("HORIZONTAL"))
W, H = (1920, 1080) if HORIZ else (1080, 1920)
FPS = 30
LEAD, GAP, END_CARD, XF = 0.35, 0.12, 3.2, 0.32
SUBTITLES = False      # user 2026-12-12: no subtitles in style 6 (the karaoke helper stays for other uses)
VOICE_FX = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")

# layout (9:16 keeps the FB safe area: nothing important below y=1640 or above y=120)
if HORIZ:
    LAY = dict(badge=(960, 52), title=(960, 128), stage=(960, 540), cap=(960, 968), capw=1500, cap_size=40,
               guide=(250, 900, 330), unit=1.0)
else:
    LAY = dict(badge=(540, 150), title=(540, 262), stage=(540, 1020), cap=(540, 1540), capw=920, cap_size=40,
               guide=(150, 1450, 330), unit=1.0)

STATE = {}
MISSES = []          # c.at() phrases not found in the line (tests assert this stays empty)


class Ctx(dict):
    __getattr__ = dict.get

    def at(self, phrase, after=None):
        """Local time (scene clock) when `phrase` starts being spoken (same timing as the captions)."""
        vo = self["line"]["vo"]
        ps = Q.phrases(vo); times = Q.phrase_times(vo, self["vo"])
        flat = "".join(ps)
        s = 0
        if after:
            j = flat.find(after.replace(" ", ""))
            s = j + len(after.replace(" ", "")) if j >= 0 else 0
        i = flat.find(phrase.replace(" ", ""), s)
        if i < 0:
            MISSES.append((self["line"]["id"], phrase, after))
            return self["vs"]
        acc = 0
        for k, p in enumerate(ps):                      # phrase containing letter i, then interpolate inside it
            if acc + len(p) > i:
                a, b = times[k]
                return self["vs"] + a + (b - a) * (i - acc) / max(1, len(p))
            acc += len(p)
        return self["vs"] + self["vo"]


# ---------------------------------------------------------------- VO + timeline
def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 6, len(e)) * hop] if len(on) else w


def tighten(w, sr, max_gap=0.25, keep=0.2, thr=30):
    """Shorten pauses longer than max_gap to `keep` s (user 2026-12-12: Dara sounded choppy/breathless)."""
    hop = int(0.01 * sr); n = len(w) // hop
    if n == 0:
        return w
    e = 20 * np.log10(np.sqrt((w[:n * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    sil = e < e.max() - thr
    out, i = [], 0
    while i < n:
        j = i
        while j < n and sil[j] == sil[i]:
            j += 1
        seg = w[i * hop:j * hop]
        if sil[i] and 0 < i and j < n and (j - i) / 100 > max_gap:
            k = int(keep * sr / 2)
            seg = np.concatenate([seg[:k], seg[-k:]])
        out.append(seg); i = j
    return np.concatenate(out + [w[n * hop:]])


def load_vo(lines, vo_dir, tight=True):
    out = []
    for l in lines:
        p = pathlib.Path(vo_dir) / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            w = trim(w, sr)
            out.append((tighten(w, sr) if tight else w, sr))
        else:
            out.append((None, 48000))
    return out


def timeline(lines, clips, pace=None):
    """Fast pace: VO back to back with short gaps; the last line holds for the end card. `pace` overrides."""
    p = {**dict(lead=LEAD, gap=GAP, end_card=END_CARD, cps=13.4), **(pace or {})}
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else max(2.5, len(lines[i]["vo"].replace(" ", "")) / p["cps"])
        vs = p["lead"] if i == 0 else 0.15
        d = vs + vo + (p["end_card"] + 0.6 if i == len(clips) - 1 else p["gap"])
        tl.append(Ctx(start=t, dur=d, vs=vs, vo=vo, i=i, line=lines[i])); t += d
    return tl, t


# ---------------------------------------------------------------- frames
def end_card(img, k, lt):
    """Seksaa end card (fades in with k): logo, brand, contact."""
    over = Q.background(img.size, lt).copy()
    cx, cy = img.width / 2, img.height * (0.42 if not HORIZ else 0.4)
    Q.put(over, Q.logo_disc(260 if not HORIZ else 220), cx, cy, scale=0.85 + 0.15 * Q.ease_out(k))
    Q.put(over, Q.title("Seksaa Tech", 64), cx, cy + (210 if not HORIZ else 180))
    Q.put(over, Q.title("សិក្សាថិច · រៀនបច្ចេកវិទ្យាដោយសប្បាយ", 40, Q.GREY), cx, cy + (290 if not HORIZ else 250))
    Q.put(over, Q.pill(f"{contact.PHONE_LABEL}  {contact.PHONE}", Q.BLUE, 34), cx, cy + (390 if not HORIZ else 335))
    Q.put(over, Q.pill(contact.EMAIL_TECH, Q.TEAL, 34), cx, cy + (470 if not HORIZ else 410))
    a = over.getchannel("A").point(lambda v: int(v * Q.ease_io(k)))
    over.putalpha(a)
    img.alpha_composite(over)


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]; mod = STATE["mod"]
    img = getattr(mod, "background", Q.background)((W, H), gt).copy()
    mod.SCENES[c["line"]["scene"]](img, lt, c)
    if getattr(mod, "BADGE", True):
        Q.put(img, Q.handle_badge(22 if HORIZ else 24), *LAY["badge"])
    if SUBTITLES:
        Q.draw_caption(img, lt - c["vs"], c["line"]["vo"], c["vo"], LAY["cap"][0], LAY["cap"][1], LAY["capw"], LAY["cap_size"])
    if i == len(tl) - 1:
        t_end = c["vs"] + c["vo"] + 0.5
        if lt > t_end:
            getattr(mod, "end_card", end_card)(img, Q.seg(lt, t_end, t_end + 0.6), lt)
    # slow push-in per line
    z = 1.0 + getattr(mod, "PUSH", 0.025) * Q.ease_io(Q.seg(lt, 0, c["dur"]))
    return Q.camera(img, z, W / 2, H * 0.47).convert("RGB")


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if getattr(STATE["mod"], "CUT", set()) and tl[b]["line"]["id"] in STATE["mod"].CUT:
            continue
        if bt - XF / 2 <= gt < bt + XF / 2:
            k = (gt - (bt - XF / 2)) / XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = getattr(STATE["mod"], "transition", Q.fade_zoom)(A_, B_, k)
    fin = getattr(STATE["mod"], "finish", None)
    return fin(img, int(round(gt * FPS))) if fin else img


# ---------------------------------------------------------------- audio
def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]
        if i > 0:
            out.append((s0 - XF / 2, "swipe", -16))
        f = getattr(STATE["mod"], "CUES", None)
        if f:
            out += [(s0 + t, n, g) for t, n, g in f(c)]
    last = tl[-1]
    out.append((last["start"] + last["vs"] + last["vo"] + 0.5, "sparkle", -12))
    return out


def mix_audio(clips, tl, total, tmp):
    sys.path.insert(0, str(ROOT / "iinvited")); import sfx  # noqa: E402
    import music  # noqa: E402
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9); w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32"); n = len(vom)
    bed = music.bed(n / SR, SR)[:n]
    env = np.abs(vom); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode="same"); env /= env.max() + 1e-9
    duck = 10 ** ((-23 - 8 * np.clip(env * 4, 0, 1)) / 20)
    tail = int((tl[-1]["start"] + tl[-1]["vs"] + tl[-1]["vo"]) * SR)
    if tail < n: duck[tail:] = np.linspace(duck[tail], 10 ** (-13 / 20), n - tail)
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-11 / 20)
    m = min(n, len(bus)); sf.write(tmp / "mix.wav", vom[:m] + bed[:m] * duck[:m] + bus[:m], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)


def _render_chunk(args):
    f0, f1, path, pkg, mod_name, vo_dir = args
    _setup(pathlib.Path(pkg), mod_name, vo_dir)
    tl = STATE["tl"]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1):
        enc.stdin.write(np.asarray(frame_at(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def _setup(pkg, mod_name, vo_dir):
    if STATE.get("key") == (str(pkg), mod_name):
        return
    sys.path[:0] = [str(pkg)]
    mod = __import__(mod_name)
    lines = json.loads((pkg / "script.json").read_text())
    pace = getattr(mod, "PACE", {}) or {}
    clips = load_vo(lines, vo_dir, pace.get("tighten", True))
    tl, total = timeline(lines, clips, {k: v for k, v in pace.items() if k != "tighten"})
    STATE.update(key=(str(pkg), mod_name), mod=mod, lines=lines, clips=clips, tl=tl, total=total, lay=LAY, horiz=HORIZ)
    if hasattr(mod, "setup"):
        mod.setup(STATE)


def run(pkg, mod_name, vo_dir, out_dir, out_name):
    pkg = pathlib.Path(pkg)
    _setup(pkg, mod_name, vo_dir)
    tl, total, clips = STATE["tl"], STATE["total"], STATE["clips"]
    tag = "16x9" if HORIZ else "9x16"
    print(f"total {total:.2f}s ({tag})", flush=True)
    if os.environ.get("STILLS"):
        out = pkg / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
        for c in tl:
            if only and c["line"]["id"] not in only:
                continue
            for p in pcts:
                frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{c['line']['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return out
    if any(w is None for w, _ in clips):
        raise SystemExit(f"missing VO in {vo_dir}")
    out_dir = pathlib.Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    outp = out_dir / (f"{out_name}_KH.mp4" if HORIZ else f"{out_name}_KH_9x16.mp4")
    tmp = pkg / "out" / tag; tmp.mkdir(parents=True, exist_ok=True)
    mix_audio(clips, tl, total, tmp)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), str(tmp / f"part{a:05d}.mp4"), str(pkg), mod_name, str(vo_dir))
             for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex:
        paths = list(ex.map(_render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths:
        pathlib.Path(p).unlink()
    print("->", outp)
    return outp
