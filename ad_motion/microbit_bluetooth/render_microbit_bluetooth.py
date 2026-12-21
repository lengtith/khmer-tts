"""Render the micro:bit built-in Bluetooth lesson (MakeCode + bluetooth extension), motion style 4 `lab`, 16:9 ONLY.

cd ad_motion && ../.venv/bin/python microbit_bluetooth/render_microbit_bluetooth.py   -> Microbit_Bluetooth_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black (user rule 2026-12-16). No subtitles (lab rule).
  Voice: Dara (male, designed), read from voices/dara/microbit_bluetooth/vo/<id>.wav (VOICE / VO_DIR override it).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "hc05_bluetooth"), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import microbit_bluetooth_scenes as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Microbit_Bluetooth_Video")
VOICE = os.environ.get("VOICE", "dara")      # Dara: VOICE=dara -m vo_style.record microbit_bluetooth microbit_bluetooth explainer


def out_path(vert=False):
    return _DIR / "Microbit_Bluetooth_KH.mp4"     # 16:9 only: no 9:16 version of this video


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"ble", "no_python", "extension", "settings", "uart", "receive", "app", "motor", "limits", "summary"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / VOICE / "microbit_bluetooth" / "vo"))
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
        sys.exit("micro:bit Bluetooth lesson is 16:9 only: run without VERTICAL=1")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
