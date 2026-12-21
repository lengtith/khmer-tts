"""Build the Maly style presets once:  cd ad_motion && ../.venv/bin/python vo_style/build_presets.py

tutorial = the Diode 01:10 chunk (user: "clean and best"), transcript known -> also a continuation prompt.
ads      = identity reference: the original Maly ad clip (no transcript).
           golden prompt: the shipped iInvited "secure" ad lines 00-03 (lines/, text known) joined;
           all targets measured on that prompt.
"""
import json, shutil, sys

import numpy as np, soundfile as sf

from styles import ROOT, style_dir  # noqa: E402  (run as a script from ad_motion/)

sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation, profile  # noqa: E402


def mono(path):
    w, sr = sf.read(path, dtype="float32")
    return (w.mean(1) if w.ndim > 1 else w), sr


ADS_LINES = ("00_hook", "01_anyone", "02_noclose", "03_turn")
GAP = 0.25


def write(style, ref_src, stats, prompt=None, prompt_wav=None):
    d = style_dir("maly", style)
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(ref_src, d / "reference.wav")
    if prompt:
        (d / "prompt.txt").write_text(prompt + "\n")
    if prompt_wav is not None:
        sf.write(d / "prompt.wav", *prompt_wav)
    stats = {k: round(float(v), 2) for k, v in stats.items()}
    (d / "preset.json").write_text(json.dumps({**stats, "source": str(ref_src.relative_to(ROOT))}, indent=1))
    print(style, stats)


def main():
    # tutorial
    src = ROOT / "diode" / "out" / "ref_chunk5.wav"
    text = " ".join(l["vo"] for l in json.loads((ROOT / "diode" / "script.json").read_text()) if l["chunk"] == 5)
    w, sr = mono(src)
    p = profile(w, sr, text)
    write("tutorial", src, {**{k: p[k] for k in ("f0", "cps", "rms", "max_pause")}, **intonation(w, sr)}, text)

    # ads: identity = Upvia Maly clip; style anchor = the shipped iInvited ad lines (text known)
    texts = {l["id"]: l["vo"] for l in json.loads((ROOT / "iinvited_secure" / "script.json").read_text())}
    parts, sr = [], None
    for i in ADS_LINES:
        w, sr = mono(ROOT / "voices" / "maly" / "iinvited_secure" / "lines" / f"{i}.wav")
        parts += [w, np.zeros(int(GAP * sr), np.float32)]
    w = np.concatenate(parts[:-1])
    text = " ".join(texts[i] for i in ADS_LINES)
    p = profile(w, sr, text)
    write("ads", ROOT / "voices" / "maly" / "reference.wav",
          {**{k: p[k] for k in ("f0", "cps", "rms", "max_pause")}, **intonation(w, sr)}, text, (w, sr))

if __name__ == "__main__":
    main()
