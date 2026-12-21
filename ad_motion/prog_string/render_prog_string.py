"""Render S4 Forge2C prog_string (motion style 4 `lab`, 16:9 ONLY, Dara voice) with the LDR engine.

cd ad_motion && ../.venv/bin/python prog_string/render_prog_string.py   -> String_Object_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black. No subtitles (lab rule).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c"), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"),
                str(D.parent / "l298n_driver"), str(D.parent / "arduino_uno"), str(D.parent / "microcontroller"),
                str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import st_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/String_Object_Video")


def out_path(vert=False):
    return _DIR / "String_Object_KH.mp4"     # 16:9 only (Arduino lesson series, user 2026-12-19)


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {'create', 'upper', 'indexof', 'object', 'challenge', 'concat', 'report_build', 'reference', 'memory'}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "dara") / "prog_string" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path()))
_base_durations = R.durations


def durations(lines, vo_secs):
    out = _base_durations(lines, vo_secs)
    out[-1] += scenes.END_HOLD          # end card holds after the last line
    return out


R.durations = durations
set_vertical = R.set_vertical

if __name__ == "__main__":
    if R.VERTICAL:
        sys.exit("prog_string is 16:9 only: run without VERTICAL=1")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
