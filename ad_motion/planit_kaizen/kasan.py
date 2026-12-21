"""Kasan: our own cartoon actor for the PlanIt Kaizen promo (user 2026-12-15: animated cartoon, cinematic style 3).
Waist-up young man, blue hoodie (PlanIt logo blue), drawn flat with PIL at 2x, then lit for the cinematic theme:
soft shade from the left, brand-colour rim light on the right edge.

kasan(eyes, brows, mouth, arms, slump, breath, sweat, look, size) -> RGBA sprite (cached on the rounded pose).
  eyes  : open | closed | tired | happy          brows: neutral | worried | up | sad
  mouth : flat | smile | frown | open | grin     arms : down | head | phone | type | fist
  slump : 0..1 head drops, shoulders sink        breath: 0..1 chest rise (calm breathing)
  look  : -1..1 pupils left/right                sweat: worry drop on the temple
"""
import functools, math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BW, BH, SS = 600, 760, 2                         # base canvas (units) and supersampling
SKIN = (214, 160, 118); SKIN_D = (182, 128, 92)
HAIR = (28, 22, 26); HAIR_HI = (70, 58, 74)
HOOD = (7, 98, 184); HOOD_D = (4, 68, 138); HOOD_L = (60, 140, 220)    # PlanIt logo blue (#0762B8)
INK = (34, 24, 30); WHITE = (255, 255, 255)
RIM = (200, 230, 255)                             # cool ice rim light


def _u(v): return int(round(v * SS))


def _box(cx, cy, rx, ry): return (_u(cx - rx), _u(cy - ry), _u(cx + rx), _u(cy + ry))


def _arc(d, cx, cy, rx, ry, a0, a1, w, col=INK):
    d.arc(_box(cx, cy, rx, ry), a0, a1, fill=col, width=_u(w))


def _limb(d, pts, w, col):
    """Thick rounded polyline (sleeve / forearm)."""
    P = [(_u(x), _u(y)) for x, y in pts]
    d.line(P, fill=col, width=_u(w), joint="curve")
    for x, y in P[:1] + P[-1:]:
        r = _u(w / 2); d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def _hand(d, x, y, r=26, col=SKIN):
    d.ellipse(_box(x, y, r, r * 0.92), fill=col)


def _draw(eyes, brows, mouth, arms, slump, breath, sweat, look):
    im = Image.new("RGBA", (BW * SS, BH * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = 26 * slump                                  # shoulders sink
    hy = 300 + 62 * slump                            # head drops forward
    hx = 300 + 6 * slump
    ch = 1 + 0.035 * breath                          # chest rise

    # ---- torso (hoodie) ----
    top = 470 + sh - 14 * breath
    sw = 205 * ch
    d.rounded_rectangle((_u(300 - sw), _u(top), _u(300 + sw), _u(BH + 40)), _u(120), fill=HOOD)
    d.polygon([(_u(300 - sw + 20), _u(top + 60)), (_u(300 - sw - 8), _u(BH)), (_u(300 - sw + 60), _u(BH))], fill=HOOD_D)
    # hood collar ring + drawstrings
    d.ellipse(_box(300, top + 18, 118, 46), fill=HOOD_D)
    d.ellipse(_box(300, top + 8, 92, 30), fill=SKIN_D)
    for sx in (-34, 34):
        d.line([(_u(300 + sx), _u(top + 40)), (_u(300 + sx * 1.1), _u(top + 150))], fill=(236, 230, 250), width=_u(7))
        d.ellipse(_box(300 + sx * 1.1, top + 156, 7, 9), fill=(236, 230, 250))
    # pocket seam
    d.rounded_rectangle((_u(205), _u(top + 210), _u(395), _u(top + 290)), _u(30), outline=HOOD_D, width=_u(6))

    # ---- neck + head ----
    d.rounded_rectangle((_u(hx - 40), _u(hy + 90), _u(hx + 40), _u(top + 20)), _u(20), fill=SKIN_D)
    for ex in (-128, 128):                           # ears
        d.ellipse(_box(hx + ex, hy + 18, 24, 34), fill=SKIN)
        d.ellipse(_box(hx + ex * 0.97, hy + 18, 11, 18), fill=SKIN_D)
    d.ellipse(_box(hx, hy - 14, 146, 150), fill=HAIR)                      # back of the hair
    d.ellipse(_box(hx, hy, 132, 146), fill=SKIN)
    # hair: cap over the crown, swept fringe ending above the brows, short sideburns
    d.chord(_box(hx, hy - 8, 140, 152), 196, 344, fill=HAIR)
    tips = [(-132, -40), (-104, -52), (-82, -34), (-54, -50), (-26, -30), (8, -46), (40, -26), (74, -44), (104, -30), (134, -42)]
    base = hy - 50
    for (x0, y0), (x1, y1) in zip(tips, tips[1:]):
        d.polygon([(_u(hx + x0), _u(base - 14)), (_u(hx + x1), _u(base - 14)), (_u(hx + x1), _u(hy + y1)),
                   (_u(hx + (x0 + x1) / 2 + 8), _u(hy + min(y0, y1) - 6)), (_u(hx + x0), _u(hy + y0))], fill=HAIR)
    for sx in (-1, 1):
        d.polygon([(_u(hx + sx * 138), _u(hy - 44)), (_u(hx + sx * 124), _u(hy + 14)), (_u(hx + sx * 112), _u(hy - 46))], fill=HAIR)
    _arc(d, hx + 10, hy - 92, 80, 40, 205, 300, 7, HAIR_HI)

    # ---- face ----
    ey = hy + 18; lx, rx_ = hx - 50, hx + 50; px = 7 * look
    for x in (lx, rx_):
        if eyes == "open":
            d.ellipse(_box(x, ey, 17, 21), fill=WHITE)
            d.ellipse(_box(x + px, ey + 2, 11, 13), fill=INK)
            d.ellipse(_box(x + px + 4, ey - 4, 4, 4), fill=WHITE)
        elif eyes == "closed":
            _arc(d, x, ey - 2, 17, 11, 15, 165, 5)
        elif eyes == "happy":
            _arc(d, x, ey + 8, 17, 15, 200, 340, 6)
        else:                                        # tired: heavy half-lids
            d.ellipse(_box(x, ey + 4, 16, 14), fill=WHITE)
            d.ellipse(_box(x + px, ey + 7, 10, 9), fill=INK)
            d.rectangle((_u(x - 20), _u(ey - 20), _u(x + 20), _u(ey + 2)), fill=SKIN)
            d.line([(_u(x - 18), _u(ey + 2)), (_u(x + 18), _u(ey + 2))], fill=INK, width=_u(5))
            _arc(d, x, ey + 26, 14, 6, 20, 160, 3, SKIN_D)
    by = ey - 40
    for x, s in ((lx, -1), (rx_, 1)):
        if brows == "worried":                       # inner end (toward the nose) raised
            d.line([(_u(x + 20 * s), _u(by + 4)), (_u(x - 20 * s), _u(by - 10))], fill=HAIR, width=_u(8))
        elif brows == "up":
            _arc(d, x, by + 4, 22, 12, 200, 340, 8, HAIR)
        elif brows == "sad":
            d.line([(_u(x - 20 * s), _u(by + 4)), (_u(x + 20 * s), _u(by - 2))], fill=HAIR, width=_u(8))
        else:
            d.line([(_u(x - 20), _u(by)), (_u(x + 20), _u(by - 2))], fill=HAIR, width=_u(8))
    d.ellipse(_box(hx, ey + 42, 10, 8), fill=SKIN_D)                        # nose
    for x in (lx - 12, rx_ + 12):                                           # cheeks
        d.ellipse(_box(x, ey + 50, 20, 11), fill=(226, 140, 120))
    my = ey + 82
    if mouth == "smile": _arc(d, hx, my - 12, 34, 22, 20, 160, 7)
    elif mouth == "grin":
        d.chord(_box(hx, my - 14, 40, 30), 0, 180, fill=(110, 30, 40)); d.chord(_box(hx, my - 14, 40, 30), 0, 50, fill=WHITE)
        d.chord(_box(hx, my - 14, 40, 30), 130, 180, fill=WHITE); d.rectangle(_box(hx, my - 10, 30, 5), fill=WHITE)
    elif mouth == "frown": _arc(d, hx, my + 14, 30, 18, 200, 340, 7)
    elif mouth == "open": d.ellipse(_box(hx, my, 16, 20), fill=(110, 30, 40))
    else: d.line([(_u(hx - 24), _u(my)), (_u(hx + 24), _u(my + 2))], fill=INK, width=_u(7))
    if sweat:
        x, y = hx + 128, hy - 40
        d.polygon([(_u(x), _u(y - 26)), (_u(x - 14), _u(y + 4)), (_u(x + 14), _u(y + 4))], fill=(150, 210, 255))
        d.ellipse(_box(x, y + 6, 14, 14), fill=(150, 210, 255)); d.ellipse(_box(x - 4, y + 2, 4, 5), fill=WHITE)

    # ---- arms ----
    ls, rs = (300 - sw + 40, top + 70), (300 + sw - 40, top + 70)
    if arms == "head":                                # hands on the head: overwhelmed
        _limb(d, [ls, (hx - 210, hy + 60), (hx - 130, hy - 40)], 62, HOOD_D)
        _limb(d, [rs, (hx + 210, hy + 60), (hx + 130, hy - 40)], 62, HOOD_D)
        _hand(d, hx - 122, hy - 58, 32); _hand(d, hx + 122, hy - 58, 32)
    elif arms == "type":                              # forearms forward to the desk / laptop
        _limb(d, [ls, (230, BH - 40)], 64, HOOD_D); _limb(d, [rs, (370, BH - 40)], 64, HOOD_D)
    elif arms == "phone":                             # holding a phone at the chest
        _limb(d, [rs, (430, top + 230), (350, top + 180)], 60, HOOD_D)
        d.rounded_rectangle((_u(300), _u(top + 70), _u(380), _u(top + 210)), _u(14), fill=(24, 22, 30))
        d.rounded_rectangle((_u(308), _u(top + 80), _u(372), _u(top + 200)), _u(10), fill=(190, 218, 255))
        _hand(d, 348, top + 196, 30)
    elif arms == "fist":                              # yes! fist raised
        _limb(d, [rs, (470, top - 40), (440, top - 170)], 60, HOOD_D); _hand(d, 440, top - 192, 36)
    return im.resize((BW, BH), Image.LANCZOS)


def _light(spr):
    """Cinematic light: soft shade from the left + cool rim light on the right edge."""
    a = np.asarray(spr, np.float32); A = a[..., 3:4] / 255
    xs = np.linspace(0, 1, spr.width)[None, :, None]
    a[..., :3] *= 0.74 + 0.30 * xs                   # shade the far side
    m = spr.getchannel("A")
    edge = np.clip(np.asarray(m, np.float32) - np.asarray(m.transform(m.size, Image.AFFINE, (1, 0, 9, 0, 1, 3)), np.float32), 0, 255)
    edge = np.asarray(Image.fromarray(edge.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    a[..., :3] = a[..., :3] * (1 - edge * 0.65) + np.array(RIM, np.float32) * edge * 0.65 * 1.15
    a[..., :3] = np.clip(a[..., :3], 0, 255); a[..., 3:4] = A * 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


@functools.lru_cache(maxsize=256)
def _sprite(eyes, brows, mouth, arms, slump, breath, sweat, look, size):
    spr = _light(_draw(eyes, brows, mouth, arms, slump, breath, sweat, look))
    if size != BW: spr = spr.resize((size, int(BH * size / BW)), Image.LANCZOS)
    return spr


def kasan(eyes="open", brows="neutral", mouth="smile", arms="down", slump=0.0, breath=0.0, sweat=False, look=0.0, size=600):
    q = lambda v, n=10: round(float(v) * n) / n      # quantise for the cache
    return _sprite(eyes, brows, mouth, arms, q(slump), q(breath), bool(sweat), q(look, 4), int(size))


def blink(t, every=3.7, seed=0.0):
    """True for ~0.12 s every few seconds (natural blink)."""
    return ((t + seed) % every) < 0.12


if __name__ == "__main__":       # pose sheet for checking the character by eye
    import sys
    poses = [dict(eyes="tired", brows="sad", mouth="flat", arms="down", slump=0.5),
             dict(eyes="open", brows="worried", mouth="open", arms="head", sweat=True),
             dict(eyes="closed", brows="neutral", mouth="flat", breath=1.0),
             dict(eyes="open", brows="up", mouth="smile", arms="phone", look=0.6),
             dict(eyes="happy", brows="up", mouth="grin", arms="fist"),
             dict(eyes="open", brows="neutral", mouth="smile")]
    sheet = Image.new("RGBA", (6 * 320, 420), (40, 20, 50, 255))
    for i, p in enumerate(poses): sheet.alpha_composite(kasan(**p, size=320), (i * 320, 0))
    sheet.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "kasan_poses.png")
