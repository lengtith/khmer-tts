"""Render "CSS Syntax & Selectors" (CSS lesson 03, Seksaa Tech; 16:9 lesson + 9:16 FB): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/lesson3/render_lesson3.py            -> Lesson3_KH.mp4
              VERTICAL=1 ../.venv/bin/python css/lesson3/render_lesson3.py -> Lesson3_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/lesson3 css/lesson3 tutorial
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent.parent / "clean"), str(D.parent.parent / "resistor"), str(D.parent.parent / "ldr"), str(D.parent.parent),
                str(D.parent.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import selector_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Lesson3" / f"Lesson3_KH{'_9x16' if vert else ''}.mp4"


def overlay(img, i, lt):
    """Corner logo on the finished frame; the ending has the big logo instead."""
    a = 1.0
    if R.LINES[i]["scene"] == "summary":
        a = min(1.0, max(0.0, (R.DURS[i] - 2.5 - lt) / 0.5))
    if a > 0:
        scenes.brand_corner(img, a)


clean_theme.apply(R)
R.OVERLAY = overlay
S.background = scenes.background
R.D = D
R.SCENES = scenes.SCENES
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"css_syntax_intro", "css_selectors_intro", "element_selector_intro", "class_selector_intro", "id_selector_intro", "grouping_selector_intro", "summary"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent.parent / "voices" / "maly1" / "css" / "lesson3" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (selector_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


R.durations = durations

if __name__ == "__main__":
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
