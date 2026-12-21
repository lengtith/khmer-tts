"""Jukeleang studio voice (jukeleang_ref template) for the Seksaa "Future Creators" ad.
cd ad_motion && ../.venv/bin/python future_creators/future_creators_vo.py   (ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "future_creators", "future_creators", "documentary"],
                         cwd=ROOT, env={**os.environ, "VOICE": "jukeleang_ref"}))
