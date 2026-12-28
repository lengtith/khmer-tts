"""Render "Conditional Statements" (JavaScript course, lesson 7 part 2, Seksaa Tech): motion style 2 `bright`, LDR engine,
Maly `tutorial` VO. 16:9 ONLY. Soft pops and whooshes + background music (user 2026-12-24) that drops while Maly speaks.

cd ad_motion && ../.venv/bin/python js_conditions_2/render_js_conditions_2.py   -> JS_07_Conditions_Part_2_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record js_conditions_2 js_conditions_2 tutorial   (no GPU: colab/khmer_vo.ipynb)
"""
import os, pathlib, subprocess, sys, types

import numpy as np
from PIL import Image

if os.environ.get("VERTICAL") == "1":
    raise SystemExit("js_conditions_2 is 16:9 only (user choice): unset VERTICAL")
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "bright"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import bright_theme as B  # noqa: E402
import jsc72_scenes as scenes  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))
R.D, R.SCENES, R.FOOTAGE, R.XF, R.VERTICAL = D, scenes.SCENES, set(), 0.6, False
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = set(scenes.CHAPTERS)
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "js_conditions_2" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", VIDEO_ROOT / "Video_Tutorials" / "JS_07_Conditions_Part_2"
                                    / "JS_07_Conditions_Part_2_KH.mp4"))
_engine_durations, _whoosh = R.durations, R.music.whoosh


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (jsc72_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


def draw(i, lt, dur, t):
    img = B.background((scenes.W, scenes.H), t)
    name = R.LINES[i]["scene"]
    scenes.SCENES[name](img, float(lt), float(dur))
    if name != "outro":
        scenes.corner(img)
    return img


def render_frame(i, lt, dur, t):
    img = draw(i, lt, dur, t)
    if i > 0 and lt < R.XF:
        prev = draw(i - 1, R.DURS[i - 1], R.DURS[i - 1], t)
        k, col = lt / R.XF, scenes.CHAPTERS.get(R.LINES[i]["scene"])
        return B.circle_wipe(prev, img, k, col) if col else Image.blend(prev, img, B.ease_io(min(1, k * 1.6)))
    return img


MUSIC_FILE = D.parents[1] / "music_bg" / "Fresh_Start.mp3"      # not in git. No file or NO_MUSIC=1 = pops only
MUSIC_GAIN = float(os.environ.get("MUSIC_GAIN", 1.0))


def song(seconds, sr):
    """The background song, looped if short, faded out so it ends with the picture. The engine ducks it under the voice."""
    n = int(seconds * sr)
    if os.environ.get("NO_MUSIC") == "1" or not MUSIC_FILE.exists():
        print("NOTE: no background song (" + MUSIC_FILE.name + ")", flush=True)
        return np.zeros(n, np.float32)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(MUSIC_FILE), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    m = np.resize(np.frombuffer(raw, np.float32), n) * MUSIC_GAIN
    t = np.arange(n) / sr
    return (m * np.clip((sum(R.DURS) - .1 - t) / 1.6, 0, 1)).astype(np.float32)


def bed(seconds, sr):
    p, m = pops(seconds, sr), song(seconds, sr)
    return p + m


def pops(seconds, sr):
    """Silence + a soft pop when each card lands + a tick for every mouse click on screen."""
    out = np.zeros(int(seconds * sr), np.float32)
    x = np.arange(int(.09 * sr)) / sr
    p = (np.sin(2 * np.pi * (520 * x + 2600 * x ** 2)) * np.exp(-x * 45) * np.minimum(1, x * 400) * .5).astype(np.float32)
    y = np.arange(int(.03 * sr)) / sr
    ck = (np.sin(2 * np.pi * 1900 * y) * np.exp(-y * 220) * .45).astype(np.float32)
    for l, st, dur in zip(R.LINES, R.STARTS, R.DURS):
        for ph in scenes.POPS.get(l["scene"], ()):
            a = int((st + scenes.at(l["scene"], ph, dur) - .05) * sr)
            out[a:a + len(p)] += p[:max(0, len(out) - a)]
        for t in scenes.clicks(l["scene"], dur):
            a = int((st + t) * sr)
            out[a:a + len(ck)] += ck[:max(0, len(out) - a)]
    return out


R.durations, R._draw, R.render_frame = durations, draw, render_frame
R.music = types.SimpleNamespace(bed=bed, whoosh=_whoosh)

if __name__ == "__main__":
    if os.environ.get("STILLS") != "1" and os.environ.get("PREVIEW") != "1":
        R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
