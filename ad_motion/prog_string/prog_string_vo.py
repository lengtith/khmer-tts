"""Dara VO (explainer style) for S4 Forge2C prog_string (Arduino series voice rule, user 2026-12-19).

cd ad_motion && VOICE=dara CANDS=3 ../.venv/bin/python prog_string/prog_string_vo.py   ONLY=2,4 to redo chunks
Same as: -m vo_style.record prog_string prog_string explainer. Writes voices/dara/prog_string/vo/<id>.wav + prog_string/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent))
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    os.environ.setdefault("VOICE", "dara")
    record(D, "prog_string", "explainer", os.environ["VOICE"], 1234, int(os.environ.get("CANDS") or 3))
