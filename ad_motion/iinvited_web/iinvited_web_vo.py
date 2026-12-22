"""VO for the iInvited Web + sync ad.  cd ad_motion && ../.venv/bin/python iinvited_web/iinvited_web_vo.py
Dara (default since 2026-12-21, user: Jukeleang mispronounced): VOICE=dara CANDS=3 vo_style.record ... explainer.
VOICE=jukeleang_ref -> documentary (the earlier takes).  ONLY=k redoes chunk k."""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
voice = os.environ.get("VOICE", "dara")
style = "documentary" if voice.startswith("jukeleang") else "explainer"
env = {**os.environ, "VOICE": voice}
if voice.startswith("dara"): env.setdefault("CANDS", "3")
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "iinvited_web", "iinvited_web", style], cwd=ROOT, env=env))
