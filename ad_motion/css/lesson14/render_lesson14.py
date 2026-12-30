"""Render "CSS Responsive Design" (CSS lesson 14, Seksaa Tech; 16:9 only): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/lesson14/render_lesson14.py            -> Lesson14_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/lesson14 css/lesson14 tutorial
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent.parent / "clean"), str(D.parent.parent / "resistor"), str(D.parent.parent / "ldr"), str(D.parent.parent),
                str(D.parent.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import responsive_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Lesson14" / f"Lesson14_KH{'_9x16' if vert else ''}.mp4"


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
R.CHAPTER_WHOOSH = {scenes.VO[i]["scene"] for i in ("01", "03", "04", "08", "11", "15", "18", "21", "25", "28")}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent.parent / "voices" / "maly1" / "css" / "lesson14" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (responsive_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


def vo_secs(l):
    """Length of the take; estimated while it is not recorded yet (review only, the render refuses)."""
    p = R.VO_DIR / f"{l['id']}.wav"
    return R.sf.info(str(p)).duration if p.exists() else len(l["vo"]) / 14


R.durations = durations
if R.VERTICAL:
    raise SystemExit("lesson 14 is laid out for 16:9 only")

if __name__ == "__main__":
    missing = [l["id"] for l in scenes.LINES if not (R.VO_DIR / f"{l['id']}.wav").exists()]
    if missing and os.environ.get("PREVIEW") != "1" and os.environ.get("STILLS") != "1":
        raise SystemExit(f"no voice for lines {missing}: record them first")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
