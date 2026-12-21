"""Jukeleang (jukeleang_ref template) VO for the iInvited Budget ad.  cd ad_motion && ../.venv/bin/python iinvited_budget/iinvited_budget_vo.py
(= VOICE=jukeleang_ref vo_style.record iinvited_budget iinvited_budget documentary; ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_budget", "iinvited_budget", "documentary"],
                         cwd=ROOT, env={**os.environ, "VOICE": "jukeleang_ref"}))
