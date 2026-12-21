"""Render the L298N motor driver lesson (Arduino UNO series), motion style 4 `lab`, 16:9 ONLY (user 2026-12-17).

cd ad_motion && ../.venv/bin/python l298n_driver/render_l298n_driver.py   -> L298N_Motor_Driver_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black (user rule 2026-12-16). No subtitles (lab rule).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import l298n_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/L298N_Motor_Driver_Video")


def out_path(vert=False):
    return _DIR / "L298N_Motor_Driver_KH.mp4"     # 16:9 only: no 9:16 version of this video


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"why", "chip", "pins_power", "hb_intro", "dir_fwd", "pwm", "drop", "wiring", "code"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "l298n_driver" / "vo"))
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
        sys.exit("L298N lesson is 16:9 only (user 2026-12-17): run without VERTICAL=1")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
