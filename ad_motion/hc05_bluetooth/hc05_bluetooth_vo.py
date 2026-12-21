"""Maly VO (tutorial style) for the HC-05 Bluetooth lesson.

cd ad_motion && ../.venv/bin/python -m vo_style.record hc05_bluetooth hc05_bluetooth tutorial     ONLY=2,4 to redo chunks
Writes voices/maly/hc05_bluetooth/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "hc05_bluetooth", os.environ.get("VOICE", "maly"))
