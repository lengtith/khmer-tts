"""Khmer VO for the Seksaa Tech kids-coding FB ad: Dara (male, designed), style `explainer`.

cd ad_motion && ../.venv/bin/python kids_coding_ad/kids_coding_ad_vo.py        ONLY=2,4 to redo chunks
Writes voices/${VOICE:-dara}/kids_coding_ad/vo/<id>.wav and kids_coding_ad/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent)]
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    record(str(D), "kids_coding_ad", os.environ.get("STYLE", "explainer"), os.environ.get("VOICE", "dara"), 1234,
           int(os.environ.get("CANDS") or 6))
