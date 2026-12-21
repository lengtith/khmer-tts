"""V / A / Ω / W explainer (two water tanks): Dara VO (explainer), motion style 6 `quantum`.

cd ad_motion && ../.venv/bin/python elec_units/render_elec_units.py               -> 9:16
              HORIZONTAL=1 ../.venv/bin/python elec_units/render_elec_units.py  -> 16:9
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> elec_units/out/stills_<fmt>/
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D)]
import render_quantum as E  # noqa: E402

VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "dara" / "elec_units" / "vo"))
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/Video_Tutorials/Volt_Amp_Ohm_Watt_Video"

if __name__ == "__main__":
    E.run(D, "eu_scenes", VO_DIR, OUT_DIR, "Volt_Amp_Ohm_Watt")
