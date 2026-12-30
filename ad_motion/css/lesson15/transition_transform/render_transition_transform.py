"""Render "CSS Transition & Transform" (CSS lesson 15, part transition_transform, Seksaa Tech; 16:9 only): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/lesson15/transition_transform/render_transition_transform.py            -> Lesson15_Transition_Transform_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr. VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/lesson15/transition_transform css/lesson15/transition_transform tutorial
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2] / "clean"), str(D.parents[2] / "resistor"), str(D.parents[2] / "ldr"), str(D.parents[2]),
                str(D.parents[2] / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import transition_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Lesson15" / f"Lesson15_Transition_Transform_KH{'_9x16' if vert else ''}.mp4"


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
R.CHAPTER_WHOOSH = {scenes.VO[i]["scene"] for i in ("01", "02", "03", "06", "07", "12", "17", "18", "21", "22", "24", "26", "29", "31")}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parents[2] / "voices" / "maly1" / "css" / "lesson15" / "transition_transform" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (transition_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


def vo_secs(l):
    """Length of the take; estimated while it is not recorded yet (review only, the render refuses)."""
    p = R.VO_DIR / f"{l['id']}.wav"
    return R.sf.info(str(p)).duration if p.exists() else len(l["vo"]) / 14


R.durations = durations
if R.VERTICAL:
    raise SystemExit("lesson 15 is laid out for 16:9 only")

if __name__ == "__main__":
    missing = [l["id"] for l in scenes.LINES if not (R.VO_DIR / f"{l['id']}.wav").exists()]
    if missing and os.environ.get("PREVIEW") != "1" and os.environ.get("STILLS") != "1":
        raise SystemExit(f"no voice for lines {missing}: record them first")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
