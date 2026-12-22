"""What is a Magnetic Field? (Basic Electronics ep. 7): Maly VO (tutorial), dark 3D look (cinematic-style, code-drawn
code-drawn fields, no AI clips). Engine: quantum/render_quantum.py with the hooks in magnetic_scenes.py.

cd ad_motion && HORIZONTAL=1 ../.venv/bin/python magnetic/render_magnetic.py    -> 16:9
              ../.venv/bin/python magnetic/render_magnetic.py                 -> 9:16
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> magnetic/out/stills_<fmt>/
Videos go to $VIDEO_ROOT/Video_Tutorials/Magnetic_Field_Video (default: /media/mylabs/Data/AI-Generate-Video/seksaahub on the Linux PC,
~/Documents/Videos/seksaahub on the Mac).
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D)]
import render_quantum as E  # noqa: E402

VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "magnetic" / "vo"))
_LINUX_ROOT = pathlib.Path("/media/mylabs/Data/AI-Generate-Video/seksaahub")
VIDEO_ROOT = pathlib.Path(os.environ.get("VIDEO_ROOT") or (_LINUX_ROOT if _LINUX_ROOT.parent.exists()
                                                          else pathlib.Path.home() / "Documents/Videos/seksaahub"))
OUT_DIR = VIDEO_ROOT / "Video_Tutorials" / "Magnetic_Field_Video"

if __name__ == "__main__":
    E.run(D, "magnetic_scenes", VO_DIR, OUT_DIR, "Magnetic_Field")
