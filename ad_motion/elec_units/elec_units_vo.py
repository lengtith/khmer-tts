"""Khmer VO for the V/A/Ω/W explainer: Dara (male, designed), style `explainer`, motion style 6 `quantum`.

cd ad_motion && ../.venv/bin/python elec_units/elec_units_vo.py        ONLY=2,4 to redo chunks
Writes voices/dara/elec_units/vo/<id>.wav and elec_units/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent)]
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    record(str(D), "elec_units", "explainer", "dara", 1234, int(os.environ.get("CANDS") or 6))
