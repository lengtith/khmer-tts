"""Maly VO (tutorial style) for the DC Motor 6V lesson.

cd ad_motion && ../.venv/bin/python -m vo_style.record dc_motor dc_motor tutorial     ONLY=2,4 to redo chunks
Writes voices/maly/dc_motor/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "dc_motor", os.environ.get("VOICE", "maly"))
