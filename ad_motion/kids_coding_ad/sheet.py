"""Contact sheet for lab/review.py: every line at 3 moments + frame 0. 9:16 ONLY (VERTICAL=0 also makes the 9:16 sheet).
cd ad_motion && ../.venv/bin/python kids_coding_ad/sheet.py"""
import os, pathlib, sys
os.environ.pop("HORIZONTAL", None)
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_kids_coding_ad as R  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def main():
    tl, scenes, total = R.timeline(R.load_vo()); R.prepare(scenes)
    fw, fh = 360, 640
    shots = [("frame 0", 0.0)] + [(f"{R.LINES[i]['id']} {int(p * 100)}%", c["start"] + c["dur"] * p)
                                  for i, c in enumerate(tl) for p in (0.25, 0.6, 0.95)]
    cols = 6; rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (fw * cols, (fh + 26) * rows), "white"); d = ImageDraw.Draw(sheet)
    for k, (name, t) in enumerate(shots):
        x, y = (k % cols) * fw, (k // cols) * (fh + 26)
        im = R.frame_at(t, scenes).resize((fw, fh))
        dd = ImageDraw.Draw(im)                                   # FB safe area for text (dashed guide)
        s = fw / R.W; x0, y0, x1, y1 = (v * s for v in R.SAFE)
        dd.rectangle((x0, y0, x1, y1), outline=(255, 0, 0))
        sheet.paste(im, (x, y + 26)); d.text((x + 6, y + 6), f"{name}  t={t:.2f}s", fill="black")
    out = D / "out" / "v_sheet.png"; out.parent.mkdir(exist_ok=True); sheet.save(out); print(out)


if __name__ == "__main__":
    main()
