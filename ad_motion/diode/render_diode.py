"""Render the Diode explainer (16:9 lesson + 9:16 FB) with the LDR engine (ldr/render_ldr.py).

cd ad_motion && ../.venv/bin/python diode/render_diode.py            -> Diode_KH.mp4
              VERTICAL=1 ../.venv/bin/python diode/render_diode.py -> Diode_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr.
Module-level overrides run in every worker too (spawned workers re-import this file as __mp_main__).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "led"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import diode_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Diode_Video")


def out_path(vert):
    return _DIR / ("Diode_KH_9x16.mp4" if vert else "Diode_KH.mp4")


R.D = D                                   # script.json, out/stills, out/preview live here
R.SCENES = scenes.SCENES
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)            # scenes are responsive (S.W / S.H)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"title", "legs", "inside", "threshold", "types", "experiment", "endcard"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "diode" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
durations = R.durations

if __name__ == "__main__":
    R.main()
