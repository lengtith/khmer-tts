"""Render "HTML Tags and Elements" (Lesson 2, Seksaa Tech; 16:9 lesson + 9:16 FB): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python html_tags/render_html_tags.py            -> HTML_02_Tags_Elements_KH.mp4
              VERTICAL=1 ../.venv/bin/python html_tags/render_html_tags.py -> HTML_02_Tags_Elements_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record html_tags html_tags tutorial
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import html_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "HTML_02_Tags_Elements" / f"HTML_02_Tags_Elements_KH{'_9x16' if vert else ''}.mp4"


def overlay(img, i, lt):
    """Corner logo on the finished frame; the ending has the big logo instead."""
    a = max(0.0, 1 - lt / R.XF) if R.LINES[i]["scene"] == "outro" else 1.0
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
R.CHAPTER_WHOOSH = {"tag", "paired", "element", "attr", "sum_tag", "outro"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "html_tags" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (html_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


R.durations = durations

if __name__ == "__main__":
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
