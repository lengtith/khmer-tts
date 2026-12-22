"""Contact sheet for review.py: every line at 3 moments.  VERTICAL=1 -> 9:16, else 16:9.
cd ad_motion && VERTICAL=1 ../.venv/bin/python magnetic/sheet.py"""
import os, pathlib, sys
V = os.environ.get("VERTICAL") == "1"
if V:
    os.environ.pop("HORIZONTAL", None)
else:
    os.environ["HORIZONTAL"] = "1"
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D)]
import render_quantum as E  # noqa: E402
from PIL import Image  # noqa: E402

E._setup(D, "magnetic_scenes", D.parent / "voices" / "maly" / "magnetic" / "vo")
tl = E.STATE["tl"]
fw = 360 if V else 480; fh = 640 if V else 270
rows = []
for c in tl:
    fr = [E.frame_at(c["start"] + c["dur"] * p, tl).resize((fw, fh)) for p in (0.25, 0.6, 0.95)]
    rows.append(fr)
cols = 3 * (3 if V else 2)
per = cols // 3
sheet = Image.new("RGB", (fw * cols, fh * ((len(rows) + per - 1) // per)), "white")
for i, fr in enumerate(rows):
    for j, im in enumerate(fr):
        sheet.paste(im, (((i % per) * 3 + j) * fw, (i // per) * fh))
out = D / "out" / f"{'v' if V else 'h'}_sheet.png"
sheet.save(out)
print(out)
