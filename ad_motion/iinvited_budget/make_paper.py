"""Hook asset: the warm paper photo (user's AI image d4b11bf4...png) with its fake handwriting removed and the REAL
13-item expense list (script sample_expenses, total 25,850 USD) written in Khmer handwriting (Freehand, OFL) in the
paper's perspective. AI handwriting is not real Khmer (user review 2026-12-16).
cd ad_motion && ../.venv/bin/python iinvited_budget/make_paper.py -> iinvited_budget/assets/paper_list.png (+ paper_clean.png)
"""
import json, pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
SRC = ROOT.parent / "temp/adds_pay/d4b11bf4-ebfd-49e4-8a87-a3783be365ca.png"
SPEC = ROOT.parent / "temp/adds_pay/event_prepar.valid.script.json"
KH = ROOT / "fonts/Freehand-Regular.ttf"
LATIN = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
QUAD = [(52, 665), (697, 568), (893, 1480), (160, 1590)]      # paper corners TL TR BR BL (source pixels)
OCCLUDERS = [[(712, 640), (745, 615), (941, 600), (941, 1195), (800, 1188), (775, 1160), (760, 900)],   # calculator
             [(0, 950), (60, 950), (175, 1380), (175, 1440), (0, 1440)]]                            # pen
INK = (34, 44, 112)
FLAT = (700, 1000)                                               # flat paper canvas (w, h)

# Khmer handwriting short labels (the paper is a quick note; full names are in the app)
SHORT = {"អាំងប៉ាវសម្រាប់អ្នកហែជំនូន និងអ្នកកាត់សក់": "អាំងប៉ាវអ្នកហែជំនូន", "អ្នកកំដរ + កូនអណ្តើក": "អ្នកកំដរ+កូនអណ្តើក"}


def items():
    s = json.loads(SPEC.read_text())["scenes"][1]
    rows = [(SHORT.get(x["item"], x["item"]), x["amount"]) for x in s["sample_expenses"]]
    assert sum(a for _, a in rows) == s["total_expense"] == 25850 and len(rows) == 13
    return rows


def paper_mask(size):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon(QUAD, fill=255)
    d = ImageDraw.Draw(m)
    m = m.filter(ImageFilter.MinFilter(31))                       # stay well inside the paper edges
    d = ImageDraw.Draw(m)
    for poly in OCCLUDERS:
        d.polygon(poly, fill=0)
    return np.array(m) > 0


def erase_ink(im):
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    bg = ndimage.median_filter(lum, size=31)
    blue = ((bg - lum) > 9) & ((b - r) > 1)                        # navy pen strokes (light ones too)
    redink = ((r - g) > 60) & (b >= g * 0.85)                      # red pen (wood is brown: b < g)
    ink = blue | redink
    ink &= paper_mask(im.size)
    ink = ndimage.binary_dilation(ink, iterations=5)
    keep = (~ink).astype(np.float32)
    out = a.copy()
    for s in (6, 14, 30):                                         # normalized convolution fill, coarse to fine
        num = np.stack([ndimage.gaussian_filter(a[..., c] * keep, s) for c in range(3)], -1)
        den = ndimage.gaussian_filter(keep, s)[..., None]
        fill = num / np.maximum(den, 1e-3)
        out = np.where(ink[..., None] & (den > 0.05), fill, out)
    grain = np.random.default_rng(3).normal(0, 2.0, out.shape[:2])[..., None]
    out = np.where(ink[..., None], out + grain, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def centered(d, x, y, t, f, anchor_x="l"):
    """Draw t so its INK box is vertically centred on y (Khmer glyphs hang far below the font's middle line)."""
    b = d.textbbox((0, 0), t, font=f, anchor="ls")
    yy = y - (b[1] + b[3]) / 2
    xx = x - (b[2] - b[0]) / 2 if anchor_x == "m" else x
    d.text((xx, yy), t, font=f, fill=255, anchor="ls")
    return b[2] - b[0]


def write_flat(rows):
    w, h = FLAT
    lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
    fk = ImageFont.truetype(str(KH), 40, layout_engine=ImageFont.Layout.RAQM)
    fd = ImageFont.truetype(str(KH), 44, layout_engine=ImageFont.Layout.RAQM)
    fl = ImageFont.truetype(LATIN, 36)
    rng = np.random.default_rng(7)
    boxes = []
    top, step = 60, (h - 100) / len(rows)
    for i, (t, amt) in enumerate(rows):
        y = top + i * step + rng.normal(0, 2)
        x = 70 + rng.normal(0, 4)
        assert centered(d, x, y, t, fk) < 440, t                   # label never runs into the amount column
        num = f"{amt}"
        nx = 525 + rng.normal(0, 3)
        centered(d, nx - 36, y, "=", fd)
        nw = centered(d, nx, y, num, fd)
        centered(d, nx + nw + 8, y, "$", fl)
        boxes.append((t, amt, x - 14, y, nx + nw + 40))
        if amt == 10000:                                          # the big one gets the red underline (as on the photo)
            d.line((nx - 8, y + 26, nx + 150, y + 22), fill=254, width=4)
    return lay, boxes


def perspective_coeffs(src, dst):
    """PIL PERSPECTIVE coefficients mapping output (dst quad) -> input (src rect)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def main():
    im = Image.open(SRC).convert("RGB")
    clean = erase_ink(im)
    clean.save(D / "assets/paper_clean.png")
    lay, boxes = write_flat(items())
    w, h = FLAT
    # inset the writing area inside the paper quad (margins like the original note)
    q = np.array(QUAD, float); c = q.mean(0); q = c + (q - c) * 0.84
    coeffs = perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], [tuple(p) for p in q])
    warped = lay.transform(im.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))
    red = warped.point(lambda v: 255 if v == 254 else 0)
    m = np.asarray(warped).astype(np.float32)[..., None] / 255 * 0.92
    occ = paper_mask(im.size)[..., None]
    a = np.asarray(clean).astype(np.float32)
    inkcol = np.array(INK, np.float32)
    out = np.where(occ, a * (1 - m) + inkcol * m, a)
    r = np.asarray(red).astype(np.float32)[..., None] / 255 * 0.85
    out = out * (1 - r) + np.array((205, 45, 50), np.float32) * r
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(D / "assets/paper_list.png")
    fwd = perspective_coeffs([tuple(p) for p in q], [(0, 0), (w, 0), (w, h), (0, h)])   # flat -> photo

    def to_img(x, y):
        a, b, c_, d_, e, f, g, h_ = fwd
        z = g * x + h_ * y + 1
        return [round((a * x + b * y + c_) / z, 1), round((d_ * x + e * y + f) / z, 1)]
    rows = [dict(item=t, amount=amt, left=to_img(x0, y), right=to_img(x1, y)) for t, amt, x0, y, x1 in boxes]
    (D / "assets/paper_rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    print("ok", D / "assets/paper_list.png")


if __name__ == "__main__":
    main()
