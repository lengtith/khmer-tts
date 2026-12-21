"""Render the Programming Week 8 mini-project (LED Pattern Player) (16:9 lesson + 9:16 FB), motion style 4 `lab`, with the LDR engine.

cd ad_motion && ../.venv/bin/python prog_project/render_prog_project.py            -> LED_Pattern_Player_KH.mp4
              VERTICAL=1 ../.venv/bin/python prog_project/render_prog_project.py -> LED_Pattern_Player_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS / MUSIC as in render_ldr.
Module-level overrides run in every worker too (spawned workers re-import this file as __mp_main__).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "prog_fn"), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "prog_math"), str(D.parent / "prog_if"), str(D.parent / "prog_loops"), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import pp_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/LED_Pattern_Player_Video")


def out_path(vert):
    return _DIR / ("LED_Pattern_Player_KH_9x16.mp4" if vert else "LED_Pattern_Player_KH.mp4")


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO     # these scenes continue the previous frame themselves
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"wiring", "flowchart", "setup", "run"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "prog_project" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
set_vertical = R.set_vertical
durations = R.durations

if __name__ == "__main__":
    R.main()
