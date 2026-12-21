"""Khmer Maly VO for the iInvited partner B2B campaign videos (A, B, C) (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=ads ../.venv/bin/python partner_b2b/partner_b2b_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/partner_b2b/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "partner_b2b", os.environ.get("VOICE", "maly"))
