"""Dara VO for the iInvited product ad.  cd ad_motion && ../.venv/bin/python iinvited_promo/iinvited_promo_vo.py
(= VOICE=dara vo_style.record iinvited_promo iinvited_promo explainer; ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_promo", "iinvited_promo", "explainer"],
                         cwd=ROOT, env={**os.environ, "VOICE": "dara"}))
