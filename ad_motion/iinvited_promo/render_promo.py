"""iInvited product ad: Dara VO, motion style 3 `cinematic`, no captions, 9:16 + 16:9.

cd ad_motion && ../.venv/bin/python iinvited_promo/render_promo.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python iinvited_promo/render_promo.py -> 16:9 (letterboxed)
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> iinvited_promo/out/stills_<fmt>/
VO: VOICE=dara ../.venv/bin/python -m vo_style.record iinvited_promo iinvited_promo explainer
Overrides render_lib at module level so the spawned render workers get them too.
"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "quantum")]
import promo_scenes as S  # noqa: E402
from promo_scenes import A, C, R, W, H, HORIZ, FPS, LINES, ease_io  # noqa: E402
from render_quantum import tighten  # noqa: E402

R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "dara" / "iinvited_promo" / "vo"))
R.END_HOLD = 3.0
OUT_DIR = pathlib.Path.home() / "Documents/Videos/iInvited/ads"
OUT_NAME = "iInvited_Promo"


def load_vo():
    out = []
    for l in LINES:
        p = R.VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            out.append((tighten(R.trim(w, sr), sr), sr))       # Dara: shorten long pauses (user 2026-12-12)
        else:
            out.append((None, 48000))
    return out


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt)
    img = S.SCENES[LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (255, 120, 60), 0.3)
    zoom = 1.0 + 0.045 * ease_io(lt / c["dur"])
    return C.camera(img.convert("RGB"), zoom, W / 2, H / 2, rot=0.4 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.35 if b in (1, 7) else 0.0)
    if gt < 0.8: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.8))
    return Image.fromarray(C.finish(img, int(gt * FPS))).convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + S.pt(c, lid, ph)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -13))
        if sc == "hook":
            out += [(s0 + 0.15, "whoosh", -14), (at("លំដាប់ពិភពលោក"), "pop", -11), (at("កូនខ្មែរ"), "ding", -12),
                    (at("អាយអ៊ីនវ៉ៃធីត"), "sparkle", -10)]
        elif sc == "browse":
            out += [(at(p), "pop", -12) for p in ("រៀបការ", "ថ្ងៃកំណើត", "ឡើងផ្ទះថ្មី", "ច្រើនទៀត")]
        elif sc == "use":
            out += [(at("ជ្រើសយក"), "pop", -11), (at("សាកល្បងប្រើ"), "click", -9)]
        elif sc == "tools":
            out += [(at(p) - 0.1, "click", -11) for p in ("ប្តូររូបថត", "ពុម្ពអក្សរ", "ចុចតែម្តង")]
            out += [(at("ផ្កាធ្លាក់"), "sparkle", -11)]
        elif sc == "easy":
            out += [(at("មិនបាច់រៀន"), "ding", -11)]
        elif sc == "pay":
            out += [(s0 + 0.4, "pop", -11), (at("បង់ប្រាក់"), "ding", -11)]
        elif sc == "manage":
            out += [(at(p), "pop", -12) for p in ("ផ្ញើតំណ", "អ្នកឆ្លើយតប", "ការជូនពរ", "ចំណងដៃ", "ថវិកា")]
        elif sc == "close":
            out += [(s0 + 0.1, "pop", -9), (at("ទាញយក"), "sparkle", -9), (at("ទាញយក") + 0.2, "pop", -11)]
    return out


R.LINES = LINES
R.SCENES = S.SCENES
R.frame_at = frame_at
R.load_vo = load_vo
R.cues = cues


def main():
    S.ensure_clips()
    clips = load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else "9x16"
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_{tag}_KH.mp4"
    tmp = D / "out" / tag; tmp.mkdir(parents=True, exist_ok=True)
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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    bus = A.sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    n = min(len(vom), len(bus)); sf.write(tmp / "mix.wav", vom[:n] + bus[:n], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
