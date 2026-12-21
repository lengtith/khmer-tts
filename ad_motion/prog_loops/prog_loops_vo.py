"""Khmer Maly VO for the Programming Programming lesson 10 (loops) (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python prog_loops/prog_loops_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/prog_loops/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "prog_loops", os.environ.get("VOICE", "maly"))
