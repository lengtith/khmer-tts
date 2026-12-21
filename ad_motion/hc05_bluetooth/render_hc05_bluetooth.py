"""Render the HC-05 Bluetooth lesson (Arduino UNO series), 16:9 only (user 2026-12-17), motion style 4 `lab`,
with the LDR engine.

cd ad_motion && ../.venv/bin/python hc05_bluetooth/render_hc05_bluetooth.py   -> HC05_Bluetooth_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black (user rule 2026-12-16). No subtitles (lab).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import hc05_scenes as scenes  # noqa: E402

OUT_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/HC05_Bluetooth_Video")
OUT_FILE = OUT_DIR / "HC05_Bluetooth_KH.mp4"

lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"title", "wired", "bt", "hc05", "parts", "send_f", "uart", "pair", "levels", "led_on", "robot",
                    "limits", "summary"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "maly") / "hc05_bluetooth" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", OUT_FILE))
R.OUT.parent.mkdir(parents=True, exist_ok=True)
_base_durations = R.durations


def durations(lines, vo_secs):
    out = _base_durations(lines, vo_secs)
    out[-1] += scenes.END_HOLD          # end card holds after the last line
    return out


R.durations = durations
set_vertical = R.set_vertical

if __name__ == "__main__":
    if R.VERTICAL:
        raise SystemExit("HC-05 lesson is 16:9 only (user 2026-12-17): run without VERTICAL=1")
    R.main()
