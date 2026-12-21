"""Khmer Maly VO for the Seksaa Tech "What is a Tech Bubble?" explainer (same chunked pipeline as resistor/res_vo.py).

cd ad_motion && STYLE=tutorial ../.venv/bin/python tech_bubble/tech_bubble_vo.py [seed]     ONLY=2,4 to redo chunks
Writes voices/<voice>/tech_bubble/vo/<id>.wav
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "resistor"))
import res_vo  # noqa: E402

if __name__ == "__main__":
    res_vo.main(D, "tech_bubble", os.environ.get("VOICE", "maly"))
