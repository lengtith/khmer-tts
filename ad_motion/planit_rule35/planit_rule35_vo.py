"""jukeleang_ref VO for the PlanIt Rule of 3-5 promo.  cd ad_motion && ../.venv/bin/python planit_rule35/planit_rule35_vo.py
(= VOICE=jukeleang_ref vo_style.record planit_rule35 planit_rule35 documentary; ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "planit_rule35", "planit_rule35", "documentary"],
                         cwd=ROOT, env={**os.environ, "VOICE": "jukeleang_ref"}))
