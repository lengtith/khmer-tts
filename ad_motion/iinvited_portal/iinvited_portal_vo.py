"""Dara VO for the iInvited partner ad.  cd ad_motion && ../.venv/bin/python iinvited_portal/iinvited_portal_vo.py
(= VOICE=dara vo_style.record iinvited_portal iinvited_portal explainer; ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_portal", "iinvited_portal", "explainer"],
                         cwd=ROOT, env={**os.environ, "VOICE": "dara"}))
