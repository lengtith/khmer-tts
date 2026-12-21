"""Maly VO for the PlanIt "Bridge of Discipline" ad.  cd ad_motion && ../.venv/bin/python planit_dispin/planit_dispin_vo.py
(= vo_style.record planit_dispin planit_dispin <STYLE, default tutorial>; ONLY=k redoes chunk k).
tutorial = soft, calm storytelling: the brief asks for a warm, calm narrator and no aggressive sales tone."""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "planit_dispin", "planit_dispin",
                          os.environ.get("STYLE", "tutorial")], cwd=ROOT, env={k: v for k, v in os.environ.items() if k != "VOICE"}))
