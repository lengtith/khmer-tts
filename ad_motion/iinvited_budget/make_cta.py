"""End-card plate: the pink/gold phone photo from temp/adds_pay with its AI app screen (fake UI, dev prices $99.99 /
$79.99) replaced by a REAL iInvited screen (the Dara & Sokha cover from the QA recording b5_tour.mov).
cd ad_motion && ../.venv/bin/python iinvited_budget/make_cta.py  -> assets/cta_plate.png"""
import pathlib, subprocess, sys, tempfile

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent.parent
SRC = ROOT / "temp/adds_pay/d9dbf13f-a307-4d41-ad16-d283c1f4256e.png"
REC = pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/budget"
SEED = (650, 800)                       # a point inside the photo's phone screen


def screen_mask(im):
    """Screen = the area enclosed by the phone's black bezel ring (holes of the ring component)."""
    a = np.asarray(im.convert("L")).astype(np.float32)
    dark = a < 45
    lab, n = ndimage.label(dark)
    # the bezel: the dark component with the most pixels on the ray from the seed to the right edge
    ray = lab[SEED[1], SEED[0]:]
    ids, cnt = np.unique(ray[ray > 0], return_counts=True)
    best = None
    for i in ids:
        filled = ndimage.binary_fill_holes(lab == i)
        if filled[SEED[1], SEED[0]] and (best is None or filled.sum() < best.sum()):
            best = filled & ~(lab == i)
    assert best is not None, "bezel ring not found"
    return ndimage.binary_opening(best, iterations=2)


def quad(mask):
    ys, xs = np.nonzero(mask)
    s, d = xs + ys, xs - ys
    tl = (xs[s.argmin()], ys[s.argmin()]); br = (xs[s.argmax()], ys[s.argmax()])
    tr = (xs[d.argmax()], ys[d.argmax()]); bl = (xs[d.argmin()], ys[d.argmin()])
    return [tl, tr, br, bl]


def coeffs(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def main():
    im = Image.open(SRC).convert("RGB")
    m = screen_mask(im)
    q = np.array(quad(m), float)
    c = q.mean(0); q = c + (q - c) * 1.04            # rounded corners: the corner extremes sit inside the true corner
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "s.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", str(REC / "b5_tour.mov"), "-frames:v", "1", str(f)], check=True)
        scr = Image.open(f).convert("RGB")
    w, h = scr.size
    warped = scr.transform(im.size, Image.PERSPECTIVE, coeffs([(0, 0), (w, 0), (w, h), (0, h)], [tuple(p) for p in q]),
                           Image.BICUBIC)
    mm = Image.fromarray((ndimage.binary_dilation(m, iterations=1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.composite(warped, im, mm)
    # keep a hint of the photo's glass reflection
    glare = Image.blend(out, im, 0.0)
    out.save(D / "assets/cta_plate.png"); Image.fromarray(m).save(D / "assets/cta_screen_mask.png")
    print("ok", q.round().tolist(), m.sum())


if __name__ == "__main__":
    main()
