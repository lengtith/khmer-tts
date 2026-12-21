"""Khmer Maly VO for the number systems tutorial (decimal, binary, hex, octal) (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python number_systems/number_systems_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/number_systems/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "number_systems", os.environ.get("VOICE", "maly"))
