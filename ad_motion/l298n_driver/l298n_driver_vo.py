"""Maly VO (tutorial style) for the L298N motor driver lesson.

cd ad_motion && ../.venv/bin/python -m vo_style.record l298n_driver l298n_driver tutorial     ONLY=2,4 to redo chunks
Writes voices/maly/l298n_driver/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "l298n_driver", os.environ.get("VOICE", "maly"))
