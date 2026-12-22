"""Khmer VO for the Atom lesson: Maly (woman, cloned with consent), style `tutorial` (soft, calm explaining).

cd ad_motion && ../.venv/bin/python atom/atom_vo.py        ONLY=2 to redo a chunk
Writes voices/maly/atom/vo/<id>.wav and atom/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent)]
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    record(str(D), "atom", "tutorial", "maly", 4234, int(os.environ.get("CANDS") or 6))
