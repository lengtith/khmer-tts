"""Maly VO (tutorial style) for the Arduino UNO lesson.

cd ad_motion && ../.venv/bin/python -m vo_style.record arduino_uno arduino_uno tutorial     ONLY=2,4 to redo chunks
Writes voices/maly/arduino_uno/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "arduino_uno", os.environ.get("VOICE", "maly"))
