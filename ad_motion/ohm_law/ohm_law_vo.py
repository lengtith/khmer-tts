"""Khmer VO for the Ohm law explainer: Dara (male, designed), style `explainer`, motion style 6 `quantum`.

cd ad_motion && ../.venv/bin/python ohm_law/ohm_law_vo.py        ONLY=2,4 to redo chunks
Writes voices/dara/ohm_law/vo/<id>.wav and ohm_law/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent)]
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    record(str(D), "ohm_law", "explainer", "dara", 1234, int(os.environ.get("CANDS") or 6))
