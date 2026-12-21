"""Render the Scratch pilot "Jumping Game" (16:9 + 9:16), motion style 5 `screencast`.

cd ad_motion && ../.venv/bin/python sc_jump/render_sc_jump.py            -> Scratch_Jumping_KH.mp4
              VERTICAL=1 ../.venv/bin/python sc_jump/render_sc_jump.py -> Scratch_Jumping_KH_9x16.mp4
Needs sc_jump/assets/rec/ (../.venv/bin/python screencast/mk_record.py sc_jump --intro).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
from screencast import sc_theme as SC, sc_scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Scratch_Jumping_Video")


def out_path(vert):
    return _DIR / ("Scratch_Jumping_KH_9x16.mp4" if vert else "Scratch_Jumping_KH.mp4")


SC.apply(R, sc_scenes.STATE)
PKG = sc_scenes.Package(D, R)
R.D = D
R.SCENES = PKG.scenes()
R.GROUP_OF = {}
R.HARD_CUT_INTO = set()
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=R.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=set(R.SCENES))
R.CHAPTER_WHOOSH = set()
R.durations = PKG.durations(R.durations)
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "sc_jump" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
R.OUT.parent.mkdir(parents=True, exist_ok=True)       # a new video's folder does not exist yet
set_vertical = R.set_vertical
slots = PKG.slots

if __name__ == "__main__":
    R.main()
