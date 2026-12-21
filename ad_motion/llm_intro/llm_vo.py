"""Dara `explainer` VO for LLM 01 - Introduction (vo_style, golden-clip continuation).
cd ad_motion && ../.venv/bin/python llm_intro/llm_vo.py      (ONLY=k redoes chunk k)
= STYLE=tutorial ../.venv/bin/python -m vo_style.record llm_intro llm_intro tutorial"""
import os, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.exit(subprocess.call([sys.executable, "-m", "vo_style.record", "llm_intro", "llm_intro", "explainer"], cwd=ROOT,
                         env={**os.environ, "VOICE": os.environ.get("VOICE", "dara")}))
