"""Render the Mobile -> Arduino (Bluetooth HC-05) lesson, 16:9 ONLY (user 2026-12-17), motion style 4 `lab`, LDR engine.

cd ad_motion && ../.venv/bin/python mobile_to_arduino/render_mobile_to_arduino.py   -> Mobile_to_Arduino_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black (user rule 2026-12-16). No 9:16 version.
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import mta_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Mobile_to_Arduino_Video")


def out_path():
    return _DIR / "Mobile_to_Arduino_KH.mp4"


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"title", "no_bt", "wire_gnd", "app", "pair", "data_q", "code_need", "led_on", "twoway", "robot", "summary"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "mobile_to_arduino" / "vo"))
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
        sys.exit("This lesson is 16:9 only (user 2026-12-17): run without VERTICAL=1.")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
