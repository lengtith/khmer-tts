"""Build Jukeleang's `documentary` preset (DESIGNED male voice, no clone; Dara stays unchanged).
User picks 2026-12-15: designed seed 5 (voices/jukeleang_5), pitched down 2 st; golden clip = v2 candidate deep_3
(slow, deep, serious documentary read). Delivery targets came from a reference video's prosody only.

cd ad_motion && ../.venv/bin/python vo_style/build_jukeleang.py
reference.wav = identity (seed-5 anchor, -2 st); prompt.wav/prompt.txt = raw golden clip + transcript;
preset.json targets measured on the clip; "master": true -> vo_style.master.master() on the written lines.
"""
import json, pathlib, shutil, sys

import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation, profile  # noqa: E402
from vo_style.dara_documentary_audition import TEXT  # noqa: E402
from vo_style.styles import style_dir  # noqa: E402

CANDS = ROOT / "voices/jukeleang/cands"
PICK = "deep_3"


def main():
    d = style_dir("jukeleang", "documentary")
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(CANDS / "ref_deep.wav", d / "reference.wav")
    shutil.copy(CANDS / f"{PICK}.wav", d / "prompt.wav")
    (d / "prompt.txt").write_text(TEXT + "\n")
    src = (ROOT / "voices/jukeleang_5/SOURCE.txt").read_text().strip()
    (d.parent.parent / "SOURCE.txt").write_text(
        f"{src}\nreference.wav = that anchor pitched -2 semitones; golden clip = {PICK} (voices/jukeleang/cands).\n"
        "Not a clone of anyone: only delivery (pace/pitch/stress/mix) was modelled on a reference video.\n")
    w, sr = sf.read(d / "prompt.wav", dtype="float32")
    p = profile(w, sr, TEXT)
    stats = {**{k: p[k] for k in ("f0", "cps", "rms", "max_pause")}, **intonation(w, sr)}
    stats = {k: round(float(v), 2) for k, v in stats.items()}
    (d / "preset.json").write_text(json.dumps({**stats, "master": True,
                                              "source": f"voices/jukeleang_5 (designed, seed 5, -2 st), clip {PICK}"},
                                             ensure_ascii=False, indent=1))
    print("jukeleang documentary", stats, f"prompt {len(w) / sr:.1f}s")


if __name__ == "__main__":
    main()
