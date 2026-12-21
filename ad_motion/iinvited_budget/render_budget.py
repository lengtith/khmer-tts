"""iInvited Budget ad: Jukeleang (jukeleang_ref template) VO, motion style 3 `cinematic`, no captions, 9:16 ONLY.

cd ad_motion && ../.venv/bin/python iinvited_budget/render_budget.py
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> iinvited_budget/out/stills_9x16/
VO: ../.venv/bin/python iinvited_budget/iinvited_budget_vo.py
Audio: jukeleang_ref lines are studio-mastered by the recorder -> vo_style.master.studio_mix (no loudnorm/alimiter).
"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
import budget_scenes as S  # noqa: E402
from budget_scenes import A, C, R, W, H, FPS, LINES, ease_io  # noqa: E402

R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "jukeleang_ref" / "iinvited_budget" / "vo"))
R.END_HOLD = 3.0
OUT_DIR = pathlib.Path.home() / "Documents/Videos/iInvited/ads"
OUT_NAME = "iInvited_Budget"


def load_vo():
    out = []
    for l in LINES:
        p = R.VO_DIR / f"{l['id']}.wav"
        if p.exists():                                  # recorder already trimmed (0.3 s tail kept): use as is
            w, sr = sf.read(p, dtype="float32"); out.append((w.mean(1) if w.ndim > 1 else w, sr))
        else:
            out.append((None, 48000))
    return out


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt)
    img = S.SCENES[LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (255, 120, 60), 0.25)
    zoom = 1.0 + 0.03 * ease_io(lt / c["dur"])
    return C.camera(img.convert("RGB"), zoom, W / 2, H / 2, rot=0.3 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.35 if b in (2, 4) else 0.0)
    if gt < 0.5: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.5))
    return Image.fromarray(C.finish(img, int(gt * FPS))).convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + S.pt(c, lid, ph)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -14))
        if sc == "wedding":
            out += [(at("តែម្តងគត់"), "sparkle", -14)]
        elif sc == "plan":
            out += [(at(p), "pop", -14) for p in ("ថ្លៃរោង", "ថ្លៃសម្អាង", "ថ្លៃចុងភៅ")]
        elif sc == "budget":
            out += [(at(p), "click", -12) for p in ("ថ្លៃរោង", "ថ្លៃសម្អាង", "ថ្លៃចុងភៅ")]
            out += [(at("គណនាចំណាយសរុប") + 1.8, "ding", -11)]
        elif sc == "allinone":
            out += [(at(p) - 0.15, "pop", -13) for p in ("ផ្ញើធៀប", "បញ្ជីឈ្មោះភ្ញៀវ", "ចំណងដៃ")]
            out += [(at("ប្រមូលផ្តុំ") - 0.3, "sparkle", -11)]
        elif sc == "cta":
            out += [(at("ទាញយក"), "sparkle", -10), (at("ទាញយក") + 0.3, "pop", -12)]
    return out


R.LINES = LINES
R.SCENES = S.SCENES
R.frame_at = frame_at
R.load_vo = load_vo
R.cues = cues


def main():
    S.ensure_clips()
    clips = load_vo(); tl, total = R.timeline(clips)
    print(f"total {total:.2f}s (9x16)")
    if os.environ.get("STILLS"):
        out = D / "out" / "stills_9x16"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    from vo_style.master import studio_mix
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_9x16_KH.mp4"
    tmp = D / "out" / "9x16"; tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo = vo[: int(total * SR)]
    bus = A.sfx.render_bus(cues(tl), total)
    _, mix = studio_mix(vo, bus, SR, bus_db=-14.0)
    sf.write(tmp / "mix.wav", mix, SR)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "mix.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
