"""Khmer Maly VO for the Seksaa kids-coding-at-7 parent video (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python seksaa_kids7/seksaa_kids7_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/seksaa_kids7/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "seksaa_kids7", os.environ.get("VOICE", "maly"))
