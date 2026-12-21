"""Dara VO (male, designed voice, style `explainer`) for the L298N micro:bit lesson. Run it on the GPU machine.

cd ad_motion && ../.venv/bin/python l298n_microbit/l298n_microbit_vo.py        ONLY=2,4 to redo chunks
  = VOICE=dara ../.venv/bin/python -m vo_style.record l298n_microbit l298n_microbit explainer
Writes voices/dara/l298n_microbit/vo/<id>.wav and l298n_microbit/out/vo_report.txt (read it before rendering).
"""
import os, pathlib, subprocess, sys

D = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-m", "vo_style.record", "l298n_microbit", "l298n_microbit", "explainer"],
                            cwd=D.parent, env={**os.environ, "VOICE": "dara"}).returncode)
