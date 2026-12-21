"""Jukeleang studio voice (jukeleang_ref template) for "One Release, Game Over?" (អង្កេត និងវិភាគ).
cd ad_motion && ../.venv/bin/python ai_startups/ai_startups_vo.py   (ONLY=k redoes chunk k)"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "ai_startups", "ai_startups", "documentary"],
                         cwd=ROOT, env={**os.environ, "VOICE": "jukeleang_ref"}))
