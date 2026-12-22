"""VO for the iInvited branding ad.  cd ad_motion && ../.venv/bin/python iinvited_brand/iinvited_brand_vo.py
Maly, style ads (user 2026-12-22).  ONLY=k redoes chunk k."""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
env = {**os.environ, "VOICE": os.environ.get("VOICE", "maly")}
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_brand", "iinvited_brand", "ads"], cwd=ROOT, env=env))
