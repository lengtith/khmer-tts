"""Find the screen of the phone in assets/photos/phone.png (AI photo with a fake app) so the REAL PlanIt screen can be
warped into it. Screen = bright, low-saturation pixels connected to SEED (fingers are skin, so they stay on top).
-> assets/phone_screen.json (quad TL,TR,BR,BL in image px) + assets/phone_mask.png (soft alpha)
cd ad_motion && ../.venv/bin/python planit_dispin/make_phone.py
"""
import json, pathlib

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
SRC = D / "assets" / "photos" / "phone.png"
SEED = (520, 780)


def main():
    im = np.asarray(Image.open(SRC).convert("RGB")).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    mx, mn = im.max(-1), im.min(-1)
    bright = (mn > 175) & (mx - mn < 40)                             # white/grey app background
    ui = (b > 150) & (b - r > 60)                                    # the fake app's blue checks / buttons
    green = (g > 120) & (g - r > 50) & (g - b > 30)
    m = bright | ui | green
    m = ndimage.binary_closing(m, iterations=3)
    lab, _ = ndimage.label(m)
    m = lab == lab[SEED[1], SEED[0]]
    m = ndimage.binary_fill_holes(m)
    ys, xs = np.nonzero(m)
    pts = np.stack([xs, ys], 1)
    s, d = xs + ys, xs - ys
    quad = [pts[s.argmin()], pts[d.argmax()], pts[s.argmax()], pts[d.argmin()]]   # TL, TR, BR, BL
    # the bottom-right corner is under the finger: use the parallelogram from the other three
    tl, tr, br, bl = [np.array(q, float) for q in quad]
    br = tr + (bl - tl)
    quad = [tl, tr, br, bl]
    # grow the mask slightly into the anti-aliased screen edge
    m = ndimage.binary_dilation(m, iterations=2)
    a = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    a.save(D / "assets" / "phone_mask.png")
    (D / "assets" / "phone_screen.json").write_text(json.dumps([[round(float(x), 1), round(float(y), 1)] for x, y in quad]))
    print("quad", [[int(x), int(y)] for x, y in quad], "mask px", int(m.sum()))


if __name__ == "__main__":
    main()
