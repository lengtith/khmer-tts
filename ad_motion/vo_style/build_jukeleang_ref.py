"""Build `jukeleang_ref` `documentary` preset: clone of the reference video's AI/TTS narrator (user 2026-12-15: not a
human voice, user takes responsibility). `jukeleang` (designed) is a separate voice and stays unchanged.
Golden clip (user picks): seed 71 first; since 2026-12-15 the PlanIt promo chunk-5 take ("right voice, tone and stress
from 0:53") = cands/planit_chunk5.wav. Both clips cleaned (vo_style/clean.py: high-pass, spectral denoise, gap gate).
cd ad_motion && ../.venv/bin/python vo_style/build_jukeleang_ref.py   (after vo_style/jukeleang_ref_audition.py)
"""
import json, os, pathlib, sys

import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation, profile  # noqa: E402
from vo_style.clean import clean  # noqa: E402
from vo_style.dara_documentary_audition import TEXT  # noqa: E402
from vo_style.styles import style_dir  # noqa: E402

CANDS = ROOT / "voices/jukeleang_ref/cands"
PICK = "planit_chunk5"           # was 71
PICK_TEXT = json.loads((ROOT / "planit_kaizen/script.json").read_text())[5]["vo"]   # transcript of that take


def main():
    d = style_dir("jukeleang_ref", "documentary")
    if (d / "preset.json").exists() and "template" in json.loads((d / "preset.json").read_text()) \
            and os.environ.get("FORCE") != "1":
        raise SystemExit("jukeleang_ref documentary is the user's LOCKED template (2026-12-15); FORCE=1 only if they ask")
    d.mkdir(parents=True, exist_ok=True)
    for src, dst in (("reference", "reference"), (str(PICK), "prompt")):
        w, sr = sf.read(CANDS / f"{src}.wav", dtype="float32")
        sf.write(d / f"{dst}.wav", clean(w, sr), sr)
    (d / "prompt.txt").write_text(PICK_TEXT + "\n")
    (d.parent.parent / "SOURCE.txt").write_text(
        "Clone of the AI/TTS narrator in ad_motion/AQOwpe….mp4 (user 2026-12-15: not a human voice; user takes "
        f"responsibility). Reference = demucs vocals 88.6-102.6 s, cleaned. Golden clip = cands/{PICK}.wav, cleaned.\n")
    w, sr = sf.read(d / "prompt.wav", dtype="float32")
    p = profile(w, sr, PICK_TEXT)
    stats = {**{k: p[k] for k in ("f0", "cps", "rms", "max_pause")}, **intonation(w, sr)}
    stats = {k: round(float(v), 2) for k, v in stats.items()}
    from vo_style.check import praat_f0
    stats["f0"] = round(praat_f0(w, sr), 2)      # f0_praat preset: target f0 measured the same way as the takes
    (d / "preset.json").write_text(json.dumps({**stats, "master": True, "pitch_match": False, "f0_praat": True, "source": f"reference video clone, seed {PICK}"},
                                             ensure_ascii=False, indent=1))
    print("jukeleang_ref documentary", stats, f"prompt {len(w) / sr:.1f}s")


if __name__ == "__main__":
    main()
