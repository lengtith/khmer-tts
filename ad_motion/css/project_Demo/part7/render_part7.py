"""Render the Portfolio project, part 7: build the Footer Section (Seksaa Tech; 16:9 only): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/project_Demo/part7/render_part7.py   -> Portfolio_Part7_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. Voice only: no music, no whooshes (user 2026-12-31). VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/project_Demo/part7 css/project_demo/part7 tutorial
Pictures: run make_assets.py once first.
"""
import os, pathlib, re, subprocess, sys, types

D = pathlib.Path(__file__).resolve().parent
AD = D.parents[2]
sys.path[:0] = [str(D), str(D.parent)] + [str(AD / p) for p in ("clean", "resistor", "ldr", "", "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import portfolio7_scenes as scenes  # noqa: E402
import fast  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Portfolio" / "Part7" / f"Portfolio_Part7_KH{'_9x16' if vert else ''}.mp4"


def overlay(img, i, lt):
    """Corner logo on the finished frame; the ending has the big logo instead."""
    a = 1.0
    if R.LINES[i]["scene"] == "outro":
        a = min(1.0, max(0.0, (R.DURS[i] - 2.5 - lt) / 0.5))
    if a > 0:
        scenes.brand_corner(img, a)


clean_theme.apply(R)
if os.environ.get("SLOW") != "1":
    fast.apply()
R.OVERLAY = overlay
S.background = scenes.background
R.D = D
R.SCENES = scenes.SCENES
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", AD / "voices" / "maly1" / "css" / "project_demo" / "part7" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (portfolio7_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


def vo_secs(l):
    """Length of the take; estimated while it is not recorded yet (review only, the render refuses)."""
    p = R.VO_DIR / f"{l['id']}.wav"
    return R.sf.info(str(p)).duration if p.exists() else len(l["vo"]) / 14


def build_audio(clips, sr, total, tmp):
    """The voice alone, -16 LUFS with one fixed gain; the pauses between words are turned down (no room noise)."""
    vo = R.np.zeros(int((total + 1) * sr), R.np.float32)
    for i, ((w, _), st) in enumerate(zip(clips, R.STARTS)):
        a = int((st + (R.LEAD if i == 0 else 0.0)) * sr)
        vo[a:a + len(w)] += w[:max(0, len(vo) - a)]
    vo *= 0.9 / max(1e-6, float(R.np.abs(vo).max()))
    R.sf.write(tmp / "vo.wav", vo, sr)
    gate = "agate=threshold=0.006:ratio=3:range=0.1:attack=5:release=250"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp / "vo.wav"), "-af", gate + ",ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    gain = -16 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    mix = tmp / "mix.wav"                                     # stereo: the aac of ffmpeg 9.1 can hang on mono at 192k
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "vo.wav"), "-af", f"{gate},volume={gain}dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-ac", "2", str(mix)], check=True)
    return mix


R.durations = durations
R.build_audio = build_audio
if R.VERTICAL:
    raise SystemExit("part 7 is laid out for 16:9 only")

if __name__ == "__main__":
    missing = [l["id"] for l in scenes.LINES if not (R.VO_DIR / f"{l['id']}.wav").exists()]
    if missing and os.environ.get("PREVIEW") != "1" and os.environ.get("STILLS") != "1":
        raise SystemExit(f"no voice for lines {missing}: record them first")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
