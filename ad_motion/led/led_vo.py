"""Khmer Maly VO for the LED explainer (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && CANDS=3 ../.venv/bin/python led/led_vo.py [seed]     ONLY=2,4 to redo chunks
VOICE=maly (default), coach or male. Writes voices/<voice>/led/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "led", os.environ.get("VOICE", "maly"))
