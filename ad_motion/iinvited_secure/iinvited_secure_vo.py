"""VO for the iInvited security ad.  cd ad_motion && ../.venv/bin/python iinvited_secure/iinvited_secure_vo.py
Maly, style ads (user 2026-12-21).  ONLY=k redoes chunk k."""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
env = {**os.environ, "VOICE": os.environ.get("VOICE", "maly")}
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_secure", "iinvited_secure", "ads"], cwd=ROOT, env=env))
