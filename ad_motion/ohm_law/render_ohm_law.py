"""Ohm's law explainer (V = I × R, P = V × I): Dara VO (explainer), motion style 6 `quantum`.

cd ad_motion && ../.venv/bin/python ohm_law/render_ohm_law.py               -> 9:16
              HORIZONTAL=1 ../.venv/bin/python ohm_law/render_ohm_law.py  -> 16:9
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> ohm_law/out/stills_<fmt>/
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D)]
import render_quantum as E  # noqa: E402

VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "dara" / "ohm_law" / "vo"))
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/Video_Tutorials/Ohms_Law_Video"

if __name__ == "__main__":
    E.run(D, "oh_scenes", VO_DIR, OUT_DIR, "Ohms_Law")
