"""Render "HTML & CSS Integration" (CSS lesson 02, Seksaa Tech; 16:9 lesson + 9:16 FB): motion style 1 `clean` in the Seksaa
Tech colours, LDR engine, Maly `tutorial` VO.

cd ad_motion && ../.venv/bin/python css/lesson2/render_lesson2.py            -> Lesson2_KH.mp4
              VERTICAL=1 ../.venv/bin/python css/lesson2/render_lesson2.py -> Lesson2_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / AUDIO_ONLY=1 as in render_ldr. Voice only: no music, no whooshes (user 2027-01-02). VIDEO_ROOT = output root (see atom/render_atom.py).
VO: ../.venv/bin/python -m vo_style.record css/lesson2 css/lesson2 tutorial
"""
import os, pathlib, re, subprocess, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent.parent / "clean"), str(D.parent.parent / "resistor"), str(D.parent.parent / "ldr"), str(D.parent.parent),
                str(D.parent.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import integration_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))


def out_path(vert):
    return VIDEO_ROOT / "Video_Tutorials" / "CSS" / "Lesson2" / f"Lesson2_KH{'_9x16' if vert else ''}.mp4"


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
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent.parent / "voices" / "maly1" / "css" / "lesson2" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
_engine_durations = R.durations


def durations(lines, vo_secs):
    """Engine length + the reading time of the scene (integration_scenes.HOLD)."""
    return [d + scenes.HOLD.get(l["scene"], 0.0) for l, d in zip(lines, _engine_durations(lines, vo_secs))]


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
    mix = tmp / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "vo.wav"), "-af", f"{gate},volume={gain}dB,alimiter=limit=0.84:level=false", "-ar", "48000", "-ac", "2", str(mix)], check=True)  # stereo: ffmpeg 9.1 aac hangs on this mix in mono at 192k
    return mix


R.durations = durations
R.build_audio = build_audio

if __name__ == "__main__":
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
