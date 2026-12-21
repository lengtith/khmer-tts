"""Dara VO (male, designed voice, style `explainer`) for the micro:bit intro (MicroPython) lesson. Run it on the GPU machine.

cd ad_motion && ../.venv/bin/python microbit_intro/microbit_intro_vo.py        ONLY=2,4 to redo chunks
  = VOICE=dara ../.venv/bin/python -m vo_style.record microbit_intro microbit_intro explainer
Writes voices/dara/microbit_intro/vo/<id>.wav and microbit_intro/out/vo_report.txt (read it before rendering).
"""
import os, pathlib, subprocess, sys

D = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-m", "vo_style.record", "microbit_intro", "microbit_intro", "explainer"],
                            cwd=D.parent, env={**os.environ, "VOICE": "dara"}).returncode)
