"""Crop a Tinkercad recording to the Arduino Uno board, wherever the board sits in the page.

cd ad_motion && ../.venv/bin/python lab/tc_crop.py raw.mp4 out.mp4 [t]
Finds the board by matching prog_syntax/assets/sim/blink.mp4 (board crop 1340x1010 -> 1004x756) on frame t,
then crops 1340x1010 at that spot and scales to 1004x756 (same framing as every Uno clip).
"""
import io, pathlib, subprocess, sys
import numpy as np
from PIL import Image

D = pathlib.Path(__file__).resolve().parent.parent
REF = D / "prog_syntax" / "assets" / "sim" / "blink.mp4"
CW, CH = 1340, 1010


def _frame(path, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(out)).convert("L")


def locate(raw, t=1.0, f=8):
    ref = _frame(REF, 1.5).resize((CW // f, CH // f))
    img = _frame(raw, t)
    R = np.asarray(img.resize((img.width // f, img.height // f)), float)
    r = np.asarray(ref, float); r -= r.mean()
    h, w = r.shape
    best = (-2, 0, 0)
    for y in range(R.shape[0] - h + 1):
        for x in range(R.shape[1] - w + 1):
            p = R[y:y + h, x:x + w]
            s = ((p - p.mean()) * r).sum() / (p.std() * r.std() * r.size + 1e-9)
            if s > best[0]:
                best = (s, x * f, y * f)
    # refine at full resolution +-f px
    s0, x0, y0 = best
    rf = np.asarray(_frame(REF, 1.5).resize((CW // 2, CH // 2)), float); rf -= rf.mean()
    full2 = np.asarray(img.resize((img.width // 2, img.height // 2)), float)
    best2 = (-2, x0, y0)
    for dy in range(-f, f + 1, 2):
        for dx in range(-f, f + 1, 2):
            x, y = (x0 + dx) // 2, (y0 + dy) // 2
            if x < 0 or y < 0 or y + rf.shape[0] > full2.shape[0] or x + rf.shape[1] > full2.shape[1]:
                continue
            p = full2[y:y + rf.shape[0], x:x + rf.shape[1]]
            s = ((p - p.mean()) * rf).sum() / (p.std() * rf.std() * rf.size + 1e-9)
            if s > best2[0]:
                best2 = (s, x * 2, y * 2)
    return best2


def crop(raw, out, t=1.0):
    s, x, y = locate(raw, t)
    assert s > 0.9, f"board not found (match {s:.2f})"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf", f"crop={CW}:{CH}:{x}:{y},scale=1004:756",
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], check=True)
    print(out, f"board at {x},{y} match {s:.3f}")


if __name__ == "__main__":
    crop(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
