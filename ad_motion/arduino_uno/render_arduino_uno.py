"""Render the Arduino UNO lesson (16:9 lesson + 9:16 FB), motion style 4 `lab`, with the LDR engine.

cd ad_motion && ../.venv/bin/python arduino_uno/render_arduino_uno.py            -> Arduino_UNO_KH.mp4
              VERTICAL=1 ../.venv/bin/python arduino_uno/render_arduino_uno.py -> Arduino_UNO_KH_9x16.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black (user rule 2026-12-16).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import au_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Arduino_UNO_Video")


def out_path(vert):
    return _DIR / ("Arduino_UNO_KH_9x16.mp4" if vert else "Arduino_UNO_KH.mp4")


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"title", "mcu", "pins", "analog", "pwm", "power", "ipo", "example", "program", "apps"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "arduino_uno" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
R.OUT.parent.mkdir(parents=True, exist_ok=True)
_base_durations = R.durations


def durations(lines, vo_secs):
    out = _base_durations(lines, vo_secs)
    out[-1] += scenes.END_HOLD          # end card holds after the last line
    return out


R.durations = durations
set_vertical = R.set_vertical

if __name__ == "__main__":
    R.main()
