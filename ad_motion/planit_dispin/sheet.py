"""Contact sheet for lab/review.py: every line at 3 moments. 9:16 only.
cd ad_motion && ../.venv/bin/python planit_dispin/sheet.py"""
import os, pathlib, sys
os.environ.pop("HORIZONTAL", None)
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_dispin as P  # noqa: E402
from PIL import Image  # noqa: E402

tl, _ = P.R.timeline(P.load_vo())
fw, fh = 360, 640
rows = [[P.frame_at(c["start"] + c["dur"] * p, tl).resize((fw, fh)) for p in (0.25, 0.6, 0.95)] for c in tl]
per = 2
sheet = Image.new("RGB", (fw * 3 * per, fh * ((len(rows) + per - 1) // per)), "white")
for i, fr in enumerate(rows):
    for j, im in enumerate(fr): sheet.paste(im, (((i % per) * 3 + j) * fw, (i // per) * fh))
out = D / "out" / "v_sheet.png"; out.parent.mkdir(exist_ok=True); sheet.save(out); print(out)
