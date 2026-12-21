"""Dara VO (male, designed voice, style `explainer`) for the Magnetic Field lesson. Run it on the GPU machine.

cd ad_motion && ../.venv/bin/python magnetic_field/magnetic_field_vo.py        ONLY=2,4 to redo chunks
  = VOICE=dara ../.venv/bin/python -m vo_style.record magnetic_field magnetic_field explainer
Writes voices/dara/magnetic_field/vo/<id>.wav and magnetic_field/out/vo_report.txt (read it before rendering).
"""
import os, pathlib, subprocess, sys

D = pathlib.Path(__file__).resolve().parent

if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-m", "vo_style.record", "magnetic_field", "magnetic_field", "explainer"],
                            cwd=D.parent, env={**os.environ, "VOICE": "dara"}).returncode)
