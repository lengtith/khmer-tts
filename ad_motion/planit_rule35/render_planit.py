"""PlanIt Rule of 3-5 promo (Kasan's 2nd story): jukeleang_ref VO (documentary), motion style 3 `cinematic`, cartoon Kasan, real PlanIt screens,
NO music (user adds their own), no captions (on-screen text from the brief only). 9:16 + 16:9.

cd ad_motion && ../.venv/bin/python planit_rule35/render_planit.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python planit_rule35/render_planit.py -> 16:9 (letterboxed)
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> planit_rule35/out/stills_<fmt>/
VO: VOICE=jukeleang_ref ../.venv/bin/python -m vo_style.record planit_rule35 planit_rule35 documentary
"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
import planit_scenes as S  # noqa: E402
from planit_scenes import C, R, W, H, HORIZ, FPS, LINES, ease_io  # noqa: E402

R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "jukeleang_ref" / "planit_rule35" / "vo"))
R.END_HOLD = 3.2
R.draw_caption = lambda *a, **k: None
OUT_DIR = pathlib.Path.home() / "Documents/Videos/PlanIt/ads"
OUT_NAME = "PlanIt_Rule35_Kasan"
TURN_SCENE = "leaders"           # the story turns here (light flash on the dissolve)


def load_vo():
    out = []
    for l in LINES:
        p = R.VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            out.append((R.trim(w, sr), sr))
        else:
            out.append((None, 48000))
    return out


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = S.background((W, H), gt)
    img = S.SCENES[LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (90, 160, 255), 0.22)        # cool brand-blue leak
    zoom = 1.0 + 0.04 * ease_io(lt / c["dur"])                     # slow dolly in
    return C.camera(img.convert("RGB"), zoom, W / 2, H / 2, rot=0.35 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.0)
            if LINES[b]["scene"] in (TURN_SCENE, "result"):       # cool blue flash (the theme's flash is warm)
                img = Image.blend(img, Image.new("RGB", img.size, (200, 228, 255)), 0.35 * (1 - abs(k - 0.5) * 2) ** 2)
    if gt < 0.8: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.8))
    return Image.fromarray(C.finish(img, int(gt * FPS))).convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + S.pt(c, lid, ph)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -14))
        if sc == "hook":
            out += [(s0 + 0.15 + k * 0.5, "tick", -15) for k in range(6)]                  # clock ticking (tense)
            out += [(at("ការងារម្ភៃមុខ"), "whoosh", -12), (at("ការងារម្ភៃមុខ") + 0.2, "swipe", -13),
                    (at("សំខាន់មួយផង"), "impact", -16)]
        elif sc == "problem":
            out += [(at("មួយណាមុន") + k * 1.1, "tick", -16) for k in range(4)]
            out += [(at("អស់ថាមពល"), "whoosh", -14), (at("ហត់នឿយ"), "impact", -13)]
        elif sc == "leaders":
            out += [(at(p), "pop", -12) for p in ("ស្ទីវ ចប់ស៍", "ម៉ាក ហ្សាក់ឃើប៊ើក", "បារ៉ាក់ អូបាម៉ា")]
            out += [(at("ដដែលៗ"), "swipe", -14), (at("សំខាន់បំផុត"), "ding", -10), (at("សំខាន់បំផុត") + 0.2, "sparkle", -12)]
        elif sc == "planit":
            ev = S._events("focus")["events"]; t0 = at("អស់ជម្រើស")
            out += [(at("ផ្លែនអ៊ីត"), "sparkle", -11), (at("ថ្ងៃក្រោយ"), "swipe", -13), (at("ថ្ងៃក្រោយ") + 1.2, "swipe", -14),
                    (at("ថ្ងៃក្រោយ") + 2.4, "swipe", -14), (at("បីទៅប្រាំ"), "pop", -12)]
            out += [(t0 + ev.get(f"tick_{i}", 6.8 + 1.95 * i) - ev.get("tick_0", 6.8), "tick", -9) for i in range(3)]
        elif sc == "result":
            out += [(s0 + 0.5, "whoosh", -16), (at("ញញឹម"), "click", -12), (at("ថាមពល"), "riser", -16), (at("គ្រួសារ"), "ding", -13)]
        elif sc == "cta":
            out += [(at("បីទៅប្រាំ"), "pop", -12), (at("ផ្លែនអ៊ីត"), "sparkle", -9), (at("ផ្លែនអ៊ីត") + 0.5, "pop", -11)]
    return out


R.LINES = LINES
R.SCENES = S.SCENES
R.frame_at = frame_at
R.load_vo = load_vo
R.cues = cues


def main():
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
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    # studio-clean audio (user 2026-12-15 "សំលេងបែក" -> "clear like a studio"): the lines are mastered once (vo_style.master,
    # no clipping); here only plain gain. No loudnorm (its dynamic mode pumps), no limiter squashing the voice.
    from vo_style.master import studio_mix
    vo = vo[: int(total * SR)]
    sf.write(tmp / "vo_raw.wav", vo, SR)
    vom, mix = studio_mix(vo, R.sfx.render_bus(cues(tl), total), SR)            # template: gain + one clean limiter
    sf.write(tmp / "vo_m.wav", vom, SR)
    sf.write(tmp / "mix.wav", mix, SR)                                          # no music: user adds it
    import pyloudnorm as pyln; meter = pyln.Meter(SR)
    print(f"audio: {meter.integrated_loudness(mix):.1f} LUFS, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
    sf.write(tmp / "master.wav", mix.astype(np.float32), SR, subtype="FLOAT")
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
