"""Build Dara's `explainer` preset (DESIGNED male voice, no clone). User picks 2026-12-12: dara_A_42 first, then the
smoother re-design dara2_404 (A_42 sounded breathless/choppy; old preset kept in styles/explainer_v1_A42).

cd ad_motion && ../.venv/bin/python vo_style/build_dara.py
reference.wav = the designed anchor (identity); prompt.wav/prompt.txt = the explainer sample cloned from it (golden clip,
transcript known); targets measured on that clip.
"""
import json, pathlib, shutil, sys

import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation, profile  # noqa: E402
from vo_style.styles import style_dir  # noqa: E402
from voices.dara_audition import ANCHOR_TEXT, SAMPLE  # noqa: E402

PICK = ROOT / "voices" / "dara2_404"
AUDITION = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/dara/dara2_404.wav"
GAP = 0.6


def main():
    d = style_dir("dara", "explainer")
    d.mkdir(parents=True, exist_ok=True)
    anchor, sr = sf.read(PICK / "anchor.wav", dtype="float32")
    full, sr2 = sf.read(AUDITION, dtype="float32")
    assert sr == sr2
    sample = full[len(anchor) + int(sr * GAP):]          # audition = anchor + 0.6 s silence + sample
    shutil.copy(PICK / "anchor.wav", d / "reference.wav")
    shutil.copy(PICK / "SOURCE.txt", d.parent.parent / "SOURCE.txt")
    sf.write(d / "prompt.wav", sample, sr)
    (d / "prompt.txt").write_text(SAMPLE + "\n")
    p = profile(sample, sr, SAMPLE)
    stats = {**{k: p[k] for k in ("f0", "cps", "rms", "max_pause")}, **intonation(sample, sr)}
    stats = {k: round(float(v), 2) for k, v in stats.items()}
    (d / "preset.json").write_text(json.dumps({**stats, "source": "voices/dara2_404 (designed, seed 404)",
                                              "anchor_text": ANCHOR_TEXT}, ensure_ascii=False, indent=1))
    print("dara explainer", stats, f"prompt {len(sample) / sr:.1f}s")


if __name__ == "__main__":
    main()
