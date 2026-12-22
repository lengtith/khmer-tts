"""Khmer VO for the Magnetic Field lesson: Maly (woman, cloned with consent), style `tutorial` (soft, calm explaining).

cd ad_motion && ../.venv/bin/python magnetic/magnetic_vo.py        ONLY=2 to redo a chunk
Writes voices/maly/magnetic/vo/<id>.wav and magnetic/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent)]
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    record(str(D), "magnetic", "tutorial", "maly", 6234, int(os.environ.get("CANDS") or 6))
