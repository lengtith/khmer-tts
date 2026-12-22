"""Closing shot: the AI couple clip (fal kling3 take 1, assets/ai/couple_phone_t1.mp4) with the REAL iInvited home screen
(released app, promo recording p01_browse.mov) laid into the phone; the AI-drawn screen is never shown.

cd ad_motion && ../.venv/bin/python iinvited_web/make_couple.py   -> iinvited_web/out/couple_comp/%04d.jpg + couple_preview.mp4
Tracking without OpenCV: the screen is the bright area inside the dark phone; per-frame box, then a quadratic fit
over time per edge (smooth, no jitter). Fingers at the screen edges (skin colour within EDGE px) stay on top.
"""
import glob, pathlib, subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
SRC = D / "assets" / "ai" / "couple_phone_t1.mp4"
HOME = pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/promo/p01_browse.mov"
OUT = D / "out" / "couple_comp"
ROI = (840, 360, 1040, 700)          # search area around the phone (source px)
EDGE = 10
HOME_LAST = 92                       # home recording: All -> Wedding; the Engagement tap (~97) shows only 2 sparse templates


def frames(path, folder, vf="", fps=None):
    folder.mkdir(parents=True, exist_ok=True)
    if not any(folder.iterdir()):
        args = ["ffmpeg", "-v", "error", "-y", "-i", str(path)]
        if vf or fps: args += ["-vf", ",".join(x for x in (f"fps={fps}" if fps else "", vf) if x)]
        subprocess.run(args + ["-q:v", "2", str(folder / "%04d.png")], check=True)
    return sorted(glob.glob(str(folder / "*.png")))


def measure(fs):
    x0, y0, x1, y1 = ROI; out = []
    for f in fs:
        a = np.asarray(Image.open(f).convert("RGB"))[y0:y1, x0:x1].astype(int)
        m = a.min(2) > 205
        r = np.where(m.sum(1) > 35)[0]; c = np.where(m.sum(0) > 60)[0]
        out.append((x0 + c.min(), y0 + r.min(), x0 + c.max() + 1, y0 + r.max() + 1))
    b = np.array(out, float); t = np.arange(len(b))
    return np.stack([np.polyval(np.polyfit(t, b[:, k], 2), t) for k in range(4)], 1)


def skin(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 120) & (r > g + 15) & (g > b) & (r - b > 40)


def main():
    src = frames(SRC, D / "out" / "couple_src")
    home = frames(HOME, D / "out" / "home_src", vf="scale=600:-2", fps=24)
    boxes = measure(src)
    OUT.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(src):
        im = Image.open(f).convert("RGB")
        x0, y0, x1, y1 = boxes[i]
        X0, Y0, X1, Y1 = int(round(x0)) - 1, int(round(y0)) - 1, int(round(x1)) + 1, int(round(y1)) + 1
        w, h = X1 - X0, Y1 - Y0
        hs = Image.open(home[round(i * HOME_LAST / max(1, len(src) - 1))]).convert("RGB")
        hs = hs.resize((w, int(hs.height * w / hs.width)), Image.LANCZOS).crop((0, 0, w, h))   # top-aligned (status bar)
        m = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), int(w * 4 * 0.12), fill=255)
        m = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(float) / 255
        orig = np.asarray(im)[Y0:Y1, X0:X1]
        edge = np.zeros((h, w), bool); edge[:, :EDGE] = edge[:, -EDGE:] = True; edge[-EDGE:, :] = True
        keep = skin(orig) & edge                                    # her fingers over the screen edge stay
        keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        m[keep] = 0
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(float)[..., None] / 255
        comp = orig * (1 - m) + np.asarray(hs) * m
        a = np.asarray(im).copy(); a[Y0:Y1, X0:X1] = comp.astype(np.uint8)
        Image.fromarray(a).save(OUT / f"{i + 1:04d}.jpg", quality=93)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", str(OUT / "%04d.jpg"), "-c:v", "libx264",
                    "-crf", "18", "-pix_fmt", "yuv420p", str(D / "out" / "couple_preview.mp4")], check=True)
    print(len(src), "frames ->", OUT)


if __name__ == "__main__":
    main()
