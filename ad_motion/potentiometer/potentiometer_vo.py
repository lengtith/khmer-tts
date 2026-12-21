"""Dara VO (explainer style) for the Potentiometer lesson (Arduino series voice rule, CLAUDE.md 2026-12-19).

cd ad_motion && VOICE=dara CANDS=3 ../.venv/bin/python -m vo_style.record potentiometer potentiometer explainer   ONLY=2,4 to redo
Writes voices/dara/potentiometer/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    os.environ.setdefault("VOICE", "dara")
    res_vo.main(D, "potentiometer", os.environ["VOICE"])
