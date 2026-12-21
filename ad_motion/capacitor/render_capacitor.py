"""Render the Capacitor explainer (16:9 lesson + 9:16 FB), motion style 1 `clean`, with the LDR engine.

cd ad_motion && ../.venv/bin/python capacitor/render_capacitor.py            -> Capacitor_KH.mp4
              VERTICAL=1 ../.venv/bin/python capacitor/render_capacitor.py -> Capacitor_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr.
Module-level overrides run in every worker too (spawned workers re-import this file as __mp_main__).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import cap_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Capacitor_Video")


def out_path(vert):
    return _DIR / ("Capacitor_KH_9x16.mp4" if vert else "Capacitor_KH.mp4")


clean_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"title", "bucket", "inside", "flash", "experiment", "recap"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "capacitor" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
durations = R.durations

if __name__ == "__main__":
    R.main()
