"""Render the Upvia "What is Margin?" 4:5 video.

cd ad_motion && PAD_AFTER=0 ../.venv/bin/python margin/render_margin.py [out.mp4]
STILLS=1 → one PNG per scene (at 70% of its duration) in margin/out/stills/, then exit.
VO_DIR defaults to voices/maly/margin/vo (missing clips → 6s placeholder, stills only).
"""
import json, os, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import scenes as S

ROOT = D.parent
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "margin" / "vo"))
PAD_AFTER = float(os.environ.get("PAD_AFTER", 0))
LEAD, END_HOLD, XFADE, MAX_LEN = 0.3, 1.6, 0.25, 118.0
TARGET_DB = -20.0
# voice mastering: rumble cut, less mud, more presence, firm compression, broadcast loudness
VOICE_FX = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2,"
            "loudnorm=I=-14:TP=-1.5:LRA=7")


def active_db(w):
    """Mean RMS (dBFS) over the voiced part (20 ms frames above 10% of the peak frame)."""
    n = 320
    fr = w[: len(w) // n * n].reshape(-1, n)
    rms = np.sqrt((fr ** 2).mean(1))
    act = rms[rms > rms.max() * 0.1]
    return 20 * np.log10(act.mean() + 1e-9)


def match_level(w):
    """Scale a line so its voiced loudness equals TARGET_DB (keeps every line equally strong)."""
    return (w * 10 ** ((TARGET_DB - active_db(w)) / 20)).astype(np.float32)


def build_timeline(durs, lead=LEAD, end_hold=END_HOLD):
    tl, t = [], 0.0
    for i, d in enumerate(durs):
        d = d + (lead if i == 0 else 0) + (end_hold if i == len(durs) - 1 else 0)
        tl.append((t, d))
        t += d
    return tl


def total_len(tl):
    return tl[-1][0] + tl[-1][1]


def check_length(tl):
    if total_len(tl) > MAX_LEN:
        raise SystemExit(f"timeline {total_len(tl):.1f} s > {MAX_LEN:.0f} s")


VH, V_OFF = 1920, 230   # 9:16 canvas; 4:5 layout placed clear of the Reels top bar and bottom caption area


def render_scene(line, lt, dur, t_global, sc=None, vertical=False):
    sc = sc or S
    img = sc.background(t_global) if not vertical else Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    sc.SCENES[line["scene"]](img, lt, dur)
    if line["scene"] != "endcard":
        cap = S.caption_bar(line["caption"])
        k = S.ease_out_back(lt / 0.45)
        S.paste_alpha(img, cap, ((S.W - cap.width) / 2, 1298 - cap.height + (1 - k) * 40), S.clamp01(lt / 0.25))
    if vertical:
        tall = sc.background(t_global).resize((S.W, VH), Image.BICUBIC)
        tall.alpha_composite(img, (0, V_OFF))
        return tall
    return img


def main(script=None, sc=None, vo_dir=None, out=None, stills_dir=None):
    lines = json.loads(pathlib.Path(script or D / "script.json").read_text())
    VO_DIR = pathlib.Path(vo_dir) if vo_dir else globals()["VO_DIR"]
    clips = []
    for ln in lines:
        p = VO_DIR / f"{ln['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32")
            clips.append((match_level(w.mean(1) if w.ndim > 1 else w), sr))
        else:
            clips.append((None, None))
    stills = os.environ.get("STILLS") == "1"
    vert = os.environ.get("VERTICAL") == "1"
    FH = VH if vert else S.H
    if not stills and any(c[0] is None for c in clips):
        raise SystemExit(f"missing VO clips in {VO_DIR}")
    durs = [len(w) / sr + PAD_AFTER if w is not None else 6.0 for w, sr in clips]
    tl = build_timeline(durs)
    total = total_len(tl)
    print(f"total {total:.2f}s")

    if stills:
        out = pathlib.Path(stills_dir or D / "out" / "stills")
        out.mkdir(parents=True, exist_ok=True)
        for ln, (st, dur) in zip(lines, tl):
            render_scene(ln, dur * 0.7, dur, st, sc, vert).convert("RGB").save(out / f"{ln['id']}_{ln['scene']}.png")
        print("stills ->", out)
        return
    check_length(tl)

    OUT = out or (sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "Upvia_Margin_4x5_KH.mp4"))
    sr = clips[0][1]
    mix = np.zeros(int((total + 0.5) * sr), np.float32)
    for i, ((w, _), (st, _)) in enumerate(zip(clips, tl)):
        a = int((st + (LEAD if i == 0 else 0)) * sr)
        mix[a:a + len(w)] += w
    mix /= max(1e-6, np.abs(mix).max()) / 0.92
    vo_path = pathlib.Path(OUT).with_suffix(".vo_mix.wav")
    sf.write(vo_path, mix, sr)

    enc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.W}x{FH}", "-r", str(S.FPS), "-i", "-",
        "-i", str(vo_path), "-af", VOICE_FX,
        "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", OUT,
    ], stdin=subprocess.PIPE)
    nfr = int(round(total * S.FPS))
    si = 0
    for f in range(nfr):
        gt = f / S.FPS
        while si < len(tl) - 1 and gt >= tl[si + 1][0]:
            si += 1
        st, dur = tl[si]
        lt = gt - st
        frame = render_scene(lines[si], lt, dur, gt, sc, vert)
        if si > 0 and lt < XFADE:
            pst, pdur = tl[si - 1]
            prev = render_scene(lines[si - 1], gt - pst, pdur, gt, sc, vert)
            frame = Image.blend(prev, frame, S.ease(lt / XFADE))
        enc.stdin.write(frame.convert("RGB").tobytes())
        if f % 300 == 0:
            print(f"frame {f}/{nfr}", flush=True)
    enc.stdin.close()
    enc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
