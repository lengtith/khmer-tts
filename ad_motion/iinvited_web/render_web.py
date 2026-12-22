"""iInvited Web + live-sync ad: Jukeleang (jukeleang_ref template) VO, motion style 7 `sync`, no captions, 9:16 ONLY.

cd ad_motion && ../.venv/bin/python iinvited_web/render_web.py
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> iinvited_web/out/stills_9x16/
VO: ../.venv/bin/python iinvited_web/iinvited_web_vo.py
Audio: jukeleang_ref lines are studio-mastered by the recorder -> vo_style.master.studio_mix (no loudnorm/alimiter).
Frame 0 is the first shot, fully visible (no fade-in from black). Logo = fixed overlay (never inside a scene).
"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent), str(D.parent / "iinvited")]
import web_scenes as S  # noqa: E402
from web_scenes import T, W, H, FPS, LINES, seg, ease_io, put  # noqa: E402
import sfx  # noqa: E402

VOICE = os.environ.get("VOICE", "dara")                 # user 2026-12-21: Dara (Jukeleang mispronounced); jukeleang_ref takes kept in voices/
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / VOICE / "iinvited_web" / "vo"))
VOICE_FX = ("highpass=f=70,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")      # Dara chain (kids_coding_ad)
OUT_DIR = pathlib.Path.home() / "Documents/Videos/iInvited/ads"
OUT_NAME = "iInvited_Web_Sync"
LEAD, GAP, END_HOLD, XF = 0.35, 0.45, 2.5, 0.5
SR = 48000


def load_vo():
    out = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():                                  # recorder already trimmed (0.3 s tail kept): use as is
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            if VOICE.startswith("dara") and os.environ.get("TIGHTEN", "1") != "0": w = tighten(w, sr)
            out.append((w, sr))
        else:
            out.append((None, SR))
    return out


def tighten(w, sr, max_gap=0.32, keep=0.24, thr=30):
    """Shorten Dara's long inner pauses (> max_gap s) to `keep` s (as quantum/render_quantum.tighten)."""
    hop = int(0.01 * sr); n = len(w) // hop
    if n == 0: return w
    e = 20 * np.log10(np.sqrt((w[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    quiet = e < e.max() - thr; out, i = [], 0
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]: j += 1
        seg_ = w[i * hop: j * hop]
        if quiet[i] and 0 < i and j < n and (j - i) * 0.01 > max_gap:
            k = int(keep / 2 * sr); seg_ = np.concatenate([seg_[:k], seg_[-k:]])
        out.append(seg_); i = j
    return np.concatenate(out + [w[n * hop:]])


def est_vo(line):
    """Placeholder VO length before recording: jukeleang_ref reads ~14 Khmer chars/s (iinvited_budget)."""
    return len(line["vo"].replace(" ", "")) / 14.0


def timeline(clips):
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else est_vo(LINES[i])
        vs = LEAD if i == 0 else 0.3
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vs=vs, vo=vo)); t += d
    return tl, t


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = S.background(LINES[i]["scene"], lt, c)
    return S.SCENES[LINES[i]["scene"]](img, lt, c)


def overlay(img, gt, tl):
    """Fixed logo: small top centre; glides down between the couple card and the URL when the download card arrives."""
    c = tl[-1]; t0 = c["start"] + S.cta_split(c); k = ease_io(seg(gt, t0 + 0.2, t0 + 1.0))
    x = 540; y = 330 + (1300 - 330) * k; size = int(210 + (170 - 210) * k)       # end card: big logo (user 2026-12-21)            # bigger (user 2026-12-21: logo too small)            # top centre: clear of the gold kbach
    put(img, S.logo(size), x, y)


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):                         # titles/screens cross-fade; devices already glide
        bt = tl[b]["start"]
        if bt - XF / 2 <= gt < bt + XF / 2:
            k = ease_io((gt - (bt - XF / 2)) / XF)
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = Image.blend(A_, B_, k)
    overlay(img, gt, tl)
    return img.convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + S.pt(c, lid, ph)
        if sc == "before":
            out += [(at("ពិបាកបង់ប្រាក់"), "swipe", -16), (at("ដើម្បីដោះស្រាយ") - 0.2, "whoosh", -14), (at("មុខងារថ្មី"), "pop", -15)]
        elif sc == "web":
            out += [(s0 - 0.2, "swipe", -16)] + [(at(p), "pop", -14) for p in ("ស្អាត", "សាមញ្ញ", "ងាយប្រើ")]
            out += [(at(p), "click", -15) for p in ("អក្សរ", "រូបភាព", "តន្ត្រី", "អេវហ្វេក", "ចលនា")]
            out += [(at("ដោយខ្លួនឯង"), "sparkle", -14)]
        elif sc == "khqr":
            out += [(at("អេប៊ីអេ"), "ding", -13)]
        elif sc == "sync":
            out += [(s0 - 0.2, "whoosh", -15)]
            for s, d, _ in S.pulses(c): out += [(s0 + s, "swipe", -15), (s0 + s + d, "pop", -13)]
            out += [(at("ផលិតដោយកូនខ្មែរ"), "sparkle", -12)]
        elif sc == "cta":
            out += [(s0 + S.cta_split(c), "whoosh", -15), (at("អែបស្ទអ័រ"), "pop", -13), (at("ផ្លេ ស្ទអ័រ"), "pop", -13), (at("ផ្លេ ស្ទអ័រ") + 0.8, "sparkle", -11)]
    return out


def _render_chunk(args):
    f0, f1, tl, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_at(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def main():
    S.ensure_clips()
    clips = load_vo(); tl, total = timeline(clips)
    print(f"total {total:.2f}s (9x16)" + ("  [VO missing: estimated timing]" if any(w is None for w, _ in clips) else ""))
    missing = [k for k in S.CLIPS if not S.have(k)]
    if missing: print("placeholder screens:", ", ".join(missing))
    if os.environ.get("STILLS"):
        out = D / "out" / "stills_9x16"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {VO_DIR}")
    if missing and not os.environ.get("ALLOW_PLACEHOLDER"): raise SystemExit("recordings missing (ALLOW_PLACEHOLDER=1 for a draft)")
    from vo_style.master import studio_mix
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_9x16_KH{'_draft' if missing else ''}.mp4"
    tmp = D / "out" / "9x16"; tmp.mkdir(parents=True, exist_ok=True)
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo = vo[: int(total * SR)]
    bus = sfx.render_bus(cues(tl), total)
    if VOICE.startswith("jukeleang"):                       # studio-mastered by the recorder
        _, mix = studio_mix(vo, bus, SR, bus_db=-14.0); sf.write(tmp / "mix.wav", mix, SR)
    else:                                                   # Dara: EQ/comp + loudnorm, SFX bus under (kids_coding_ad chain)
        vo /= max(1e-6, np.abs(vo).max()) / 0.9; sf.write(tmp / "vo_raw.wav", vo, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                        "-ar", str(SR), tmp / "vo_m.wav"], check=True)
        vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32"); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-14 / 20)
        m_ = min(len(vom), len(bus)); sf.write(tmp / "mix0.wav", vom[:m_] + bus[:m_], SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix0.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                        "-ar", str(SR), tmp / "mix.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(_render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "mix.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
