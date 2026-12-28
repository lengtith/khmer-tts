"""Render "CSS Backgrounds" (CSS lesson 04, Seksaa Tech; 16:9 only): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/lesson4/background/render_background.py            -> Lesson4_Backgrounds_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/lesson4/background css/lesson4/background tutorial
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2] / "clean"), str(D.parents[2] / "resistor"), str(D.parents[2] / "ldr"), str(D.parents[2]),
                str(D.parents[2] / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import bg_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Lesson4" / f"Lesson4_Backgrounds_KH{'_9x16' if vert else ''}.mp4"


def overlay(img, i, lt):
    """Corner logo on the finished frame; the ending has the big logo instead."""
    a = 1.0
    if R.LINES[i]["scene"] == "outro":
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
R.CHAPTER_WHOOSH = {scenes.VO[i]["scene"] for i in ("01", "04", "07", "10", "14", "18")}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parents[2] / "voices" / "maly1" / "css" / "lesson4" / "background" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (bg_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


R.durations = durations
if R.VERTICAL:
    raise SystemExit("lesson 04 is laid out for 16:9 only")

if __name__ == "__main__":
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
