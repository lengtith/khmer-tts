"""Contact sheet for lab/review.py: every line at 3 moments.  VERTICAL=1 -> 9:16, else 16:9.
cd ad_motion && VERTICAL=1 ../.venv/bin/python iinvited_portal/sheet.py"""
import os, pathlib, sys
V = os.environ.get("VERTICAL") == "1"
if V: os.environ.pop("HORIZONTAL", None)
else: os.environ["HORIZONTAL"] = "1"
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_portal as P  # noqa: E402
from PIL import Image  # noqa: E402

P.S.ensure_clips()
tl, _ = P.R.timeline(P.load_vo())
fw, fh = (360, 640) if V else (480, 270)
rows = [[P.frame_at(c["start"] + c["dur"] * p, tl).resize((fw, fh)) for p in (0.25, 0.6, 0.95)] for c in tl]
per = 3 if V else 2
sheet = Image.new("RGB", (fw * 3 * per, fh * ((len(rows) + per - 1) // per)), "white")
for i, fr in enumerate(rows):
    for j, im in enumerate(fr): sheet.paste(im, (((i % per) * 3 + j) * fw, (i // per) * fh))
out = D / "out" / f"{'v' if V else 'h'}_sheet.png"; out.parent.mkdir(exist_ok=True); sheet.save(out); print(out)
