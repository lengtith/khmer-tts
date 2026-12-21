"""Maly VO (tutorial style) for the Mobile -> Arduino (Bluetooth) lesson.

cd ad_motion && ../.venv/bin/python -m vo_style.record mobile_to_arduino mobile_to_arduino tutorial     ONLY=2,4 to redo chunks
Writes voices/maly/mobile_to_arduino/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "mobile_to_arduino", os.environ.get("VOICE", "maly"))
