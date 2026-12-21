"""Khmer Maly VO for the Programming Programming lesson 13 (functions) (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python prog_fn/prog_fn_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/prog_fn/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "prog_fn", os.environ.get("VOICE", "maly"))
