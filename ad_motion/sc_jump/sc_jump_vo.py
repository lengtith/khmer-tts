"""Khmer Maly VO for the Programming Scratch screencast pilot (jumping game) (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python sc_jump/sc_jump_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/sc_jump/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "sc_jump", os.environ.get("VOICE", "maly"))
