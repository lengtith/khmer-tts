"""PlanIt "The Bridge of Discipline" ad, 9:16 only: Maly VO (vo_style), motion style 3 `cinematic` on the user's photos,
real PlanIt screens, Khmer + English subtitles (brief), NO music (user adds their own), NO fade from black at the start.

cd ad_motion && ../.venv/bin/python planit_dispin/render_dispin.py
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> planit_dispin/out/stills/
VO: STYLE=tutorial ../.venv/bin/python planit_dispin/planit_dispin_vo.py
"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
import planit_scenes as S  # noqa: E402
from planit_scenes import C, R, W, H, FPS, LINES, ease_io  # noqa: E402

R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "planit_dispin" / "vo"))
R.END_HOLD = 3.0
R.draw_caption = lambda *a, **k: None
OUT = pathlib.Path.home() / "Documents/Videos/PlanIt/ads/PlanIt_Bridge_of_Discipline_9x16_KH.mp4"
WARMTH = [0.0, 0.25, 0.5, 0.6, 0.85]          # colour progression: dark/muted -> golden


def load_vo():
    out = []
    for l in LINES:
        p = R.VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            out.append((w, sr))                     # recorder already trimmed with a 0.3 s tail: no re-trim
        else:
            out.append((None, 48000))
    return out


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = S.SCENES[LINES[i]["scene"]](None, lt, c)
    if WARMTH[i]: img = C.light_leak(img, gt, 9.0, (255, 170, 90), 0.12 + 0.18 * WARMTH[i])
    img = S.captions(img, lt, c, LINES[i])
    return img.convert("RGB")


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 14, 0.0)
            if LINES[b]["scene"] == "bridge":         # warm light transition into the bridge
                img = Image.blend(img, Image.new("RGB", img.size, (255, 225, 180)), 0.35 * (1 - abs(k - 0.5) * 2) ** 2)
    # no fade from black at the start (user 2026-12-16): frame 0 is the first shot
    return Image.fromarray(C.finish(img, int(gt * FPS), letterbox=False)).convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + S.pt(c, lid, ph)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -17))
        if sc == "hook":
            out += [(s0 + 0.2 + k * 1.0, "tick", -18) for k in range(int(c["dur"]) - 1)]     # subtle clock ticking
        elif sc == "bridge":
            out += [(at("វិន័យ"), "riser", -18), (at("ក្តីស្រមៃ") - 0.3, "whoosh", -16)]
        elif sc == "habits":
            for ph in ("រៀបចំផែនការ", "ផ្តោតលើ", "អនុវត្ត"):
                out += [(at(ph) - 0.15, "pop", -14), (at(ph) + 0.55, "tick", -13)]
        elif sc == "planit":
            ev = S._events("tasks"); vo0 = s0 + c["vs"]
            for k in ("tick_0", "tick_1"):
                t = vo0 + (ev.get(k, 3) - (ev.get("list", 2.6) - 1.2)) / 1.15
                if t < at("វឌ្ឍនភាព។") - 0.2: out.append((t, "click", -12))
            out += [(at("វឌ្ឍនភាព។") + 0.6, "click", -13), (at("ហើយវឌ្ឍនភាពនោះ") + 1.0, "sparkle", -15)]
        elif sc == "end":
            te = s0 + c["vs"] + c["vo"] - 0.6
            out += [(te + 0.2, "sparkle", -10), (te + 0.6, "ding", -14)]                    # soft brand reveal chime
    return out


R.LINES = LINES
R.SCENES = S.SCENES
R.frame_at = frame_at
R.load_vo = load_vo
R.cues = cues


def main():
    clips = load_vo(); tl, total = R.timeline(clips)
    print(f"total {total:.2f}s")
    if os.environ.get("STILLS"):
        out = D / "out" / "stills"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = D / "out" / "9x16"; tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    from vo_style.master import studio_mix
    vo = vo[: int(total * SR)]
    _, mix = studio_mix(vo, R.sfx.render_bus(cues(tl), total), SR, bus_db=-14)       # no music: user adds it
    sf.write(tmp / "master.wav", mix.astype(np.float32), SR, subtype="FLOAT")
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-movflags", "+faststart", str(OUT)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", OUT)


if __name__ == "__main__":
    main()
