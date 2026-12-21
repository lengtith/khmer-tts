"""Khmer Maly VO for the iInvited "why install the app" ad (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=ads ../.venv/bin/python iinvited_app/iinvited_app_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/iinvited_app/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "iinvited_app", os.environ.get("VOICE", "maly"))
