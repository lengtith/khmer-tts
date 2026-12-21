"""Diode explainer scenes. fn(img, lt, dur); every scene lays itself out from S.W / S.H (16:9 and 9:16).

Kit figures (https://kit.seksaatech.com/ → Diode) are shown whole on white plates, never cropped.
Fig 14 (wrong carrier labels) and the types-of-diode table (wrong Standard symbol, duplicate rows) are NOT shown:
the junction and the symbols are drawn here instead.
Plates, endcard and fonts come from resistor/res_scenes.py (R) and led/led_scenes.py (L).
"""
import math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "led"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import (GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back,  # noqa: E402
                   clamp01, paste_alpha, draw_text, glow_text, add_glow, lerp)
from science import _stroke  # noqa: E402
import res_scenes as R  # noqa: E402
from res_scenes import vert, numfont, finish, ring  # noqa: E402
import led_scenes as L  # noqa: E402
from led_scenes import check_mark, cross_mark, draw_cell, RED, GREEN, YELLOW  # noqa: E402

KIT = D / "assets" / "kit"
KIT_USED = ["Figure-11", "Figure-13", "Figure-15", "Figure-16", "Figure-17", "Figure-18", "test1", "test2"]
P_COL, N_COL, DEP_COL = (120, 40, 60), (25, 70, 140), (70, 60, 100)
WIRE = R.WIRE
HOLE = "ចន្លោះទំនេរ (Hole)"

HOOK = [("ថ្មបញ្ច្រាស", "Battery backwards"), ("ឆ្នាំងសាក", "Charger")]
TYPES = [("std", "ឌីយ៉ូតធម្មតា", "Standard"), ("zener", "ហ្សេនើរ · វ៉ុលថេរ", "Zener"),
         ("schottky", "ស្កុតគី · ប្តូរលឿន", "Schottky"), ("led", "LED · បញ្ចេញពន្លឺ", "LED")]
USES = [("ប្តូរ AC → DC", "Rectifier"), ("ការពារសៀគ្វី", "Protection")]
RECAP = ["ចរន្តហូរតែមួយទិស", "ឆ្នូត = កាតូត (−)", "បូក → អាណូត = បើក", "ភ្ជាប់បញ្ច្រាស = បិទ"]
ON_SCREEN = ([k for k, _ in HOOK] + [e for _, e in HOOK] + [k for _, k, _ in TYPES] + [e for _, _, e in TYPES]
             + [k for k, _ in USES] + [e for _, e in USES] + RECAP + [
    "ឌីយ៉ូត", "Diode", "សិក្សាថិច", "សរុប", "Recap", "?", "មិនខូច", "ភ្លើងផ្ទះ", "ទូរស័ព្ទ",
    "អាណូត", "កាតូត", "Anode (+)", "Cathode (−)", "ឆ្នូត", "ព្រួញ", "បន្ទាត់ឈរ", "ទិសចរន្ត",
    HOLE, "អេឡិចត្រុង", "p", "n", "របាំង", "Depletion Region", "បើក · ON", "បិទ · OFF",
    "វ៉ុល", "ចរន្ត", "≈ 0.7 V", "ភ្ជាប់ត្រូវទិស", "ភ្ជាប់បញ្ច្រាស", "1.46 mA", "0.00 A", "+", "−"])
OWN_KEYWORDS = {"title", "types", "uses", "experiment", "recap", "endcard"}


# ---------------------------------------------------------------- kit figures (whole, on plates)
def _kn(name):
    return str(KIT / name)


def kit(name):
    return R.kit_src(_kn(name))


def plate(name, w, h):
    return R.kit_plate(_kn(name), int(w), int(h))


def fit(name, w=None, h=None, pad=18):
    im = kit(name)
    if w is not None:
        return int(w), int((w - 2 * pad) * im.height / im.width + 2 * pad)
    return int((h - 2 * pad) * im.width / im.height + 2 * pad), int(h)


def fit_box(name, w, h):
    """Largest plate of the figure's own aspect that fits in w × h."""
    fw, fh = fit(name, w=w)
    return (fw, fh) if fh <= h else fit(name, h=h)


def show(img, name, cx, cy, w, h, lt, delay=0.0):
    R.show_plate(img, _kn(name), cx, cy, int(w), int(h), lt, delay)


def fig_xy(name, cx, cy, w, h, fx, fy):
    px, py = R.plate_map(_kn(name), int(w), int(h))(fx, fy)
    return cx - int(w) / 2 + px, cy - int(h) / 2 + py


# ---------------------------------------------------------------- the diode part and its symbol
def draw_part(img, cx, cy, length, alpha=1.0, stripe_glow=0.0, lead=None):
    """A 1N4001-style diode lying flat: black body, silver stripe on the right (cathode) end, grey leads."""
    if alpha <= 0:
        return
    h = length * 0.36
    lead = length * 0.55 if lead is None else lead
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    lw = max(4, int(h * 0.16))
    d.line((cx - length / 2 - lead, cy, cx + length / 2 + lead, cy), fill=(185, 190, 198, 255), width=lw)
    x0, x1 = cx - length / 2, cx + length / 2
    d.rounded_rectangle((x0, cy - h / 2, x1, cy + h / 2), radius=h * 0.3, fill=(30, 32, 38, 255))
    d.rounded_rectangle((x0 + h * 0.15, cy - h / 2 + h * 0.12, x1 - h * 0.15, cy - h / 2 + h * 0.3), radius=h * 0.08,
                        fill=(78, 82, 92, 255))              # highlight
    sx0, sx1 = x1 - length * 0.24, x1 - length * 0.12
    d.rectangle((sx0, cy - h / 2, sx1, cy + h / 2), fill=(200, 205, 212, 255))
    paste_alpha(img, lay, (0, 0), alpha)
    if stripe_glow > 0:
        add_glow(img, ((sx0 + sx1) / 2, cy), int(h * 1.3), GOLD, 0.6 * stripe_glow * alpha)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((sx0 - 8, cy - h / 2 - 8, sx1 + 8, cy + h / 2 + 8), radius=8,
                                               outline=GOLD_HI + (255,), width=5)
        paste_alpha(img, lay, (0, 0), stripe_glow * alpha)
    return (sx0 + sx1) / 2


def symbol(d, cx, cy, s, col=WHITE, kind="std", lead=None, width=None, fill=False):
    """Diode symbol: triangle pointing right (anode left), bar on the right (cathode)."""
    w = width or max(5, int(s * 0.08))
    lead = s * 0.9 if lead is None else lead
    c = col + (255,)
    xa, xb = cx - s / 2, cx + s / 2
    d.line((xa - lead, cy, xa, cy), fill=c, width=w)
    d.line((xb, cy, xb + lead, cy), fill=c, width=w)
    tri = [(xa, cy - s / 2), (xa, cy + s / 2), (xb, cy)]
    if fill:
        d.polygon(tri, fill=c)
    else:
        d.line(tri + [tri[0]], fill=c, width=w, joint="curve")
    d.line((xb, cy - s / 2, xb, cy + s / 2), fill=c, width=w)
    hk = s * 0.18
    if kind == "zener":         # bent ends (a flattened Z)
        d.line((xb, cy - s / 2, xb - hk, cy - s / 2 - hk * 0.6), fill=c, width=w)
        d.line((xb, cy + s / 2, xb + hk, cy + s / 2 + hk * 0.6), fill=c, width=w)
    elif kind == "schottky":    # S-shaped hooks
        d.line([(xb, cy - s / 2), (xb + hk, cy - s / 2), (xb + hk, cy - s / 2 + hk)], fill=c, width=w)
        d.line([(xb, cy + s / 2), (xb - hk, cy + s / 2), (xb - hk, cy + s / 2 - hk)], fill=c, width=w)
    elif kind == "led":         # two arrows pointing out
        for k in (0, 1):
            ox = cx - s * 0.05 + k * s * 0.28
            x0, y0 = ox, cy - s * 0.55
            x1, y1 = ox + s * 0.32, cy - s * 0.95
            d.line((x0, y0, x1, y1), fill=c, width=max(3, w - 1))
            a = math.atan2(y1 - y0, x1 - x0)
            hh = s * 0.13
            d.polygon([(x1, y1), (x1 - hh * math.cos(a - 0.5), y1 - hh * math.sin(a - 0.5)),
                       (x1 - hh * math.cos(a + 0.5), y1 - hh * math.sin(a + 0.5))], fill=c)


def flow_dots(img, x0, x1, y, lt, n=9, speed=260, col=GOLD_HI, r=10, alpha=1.0, stop_at=None):
    """Current dots along a straight wire, left → right; stop_at = an x they pile up against."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    span = x1 - x0
    for i in range(n):
        if stop_at is None:
            x = x0 + ((i / n) * span + lt * speed) % span
        else:
            x = min(stop_at - i * 2.6 * r, x0 + lt * speed - i * span / n)
            if x < x0:
                continue
        dd.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(6)), (0, 0), alpha)
    paste_alpha(img, lay, (0, 0), alpha)


# ---------------------------------------------------------------- 00 hook / 01 question
def _hook_slots():
    if not vert():
        return [(560, 450), (1360, 450)], 560
    return [(S.W / 2, 680), (S.W / 2, 1260)], 500


def _toy(img, cx, cy, s, lt, t_flip, alpha):
    """A remote with a battery going in backwards; the diode blocks it and the remote is fine."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    w, h = s * 0.42, s * 0.78
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=w * 0.25, fill=(40, 46, 60, 255),
                        outline=(110, 120, 140, 255), width=4)
    for j in range(3):
        for i in range(2):
            bx, by = cx - w * 0.18 + i * w * 0.36, cy - h * 0.28 + j * h * 0.13
            d.ellipse((bx - w * .1, by - w * .1, bx + w * .1, by + w * .1), fill=(90, 100, 120, 255))
    d.rounded_rectangle((cx - w * .36, cy + h * .06, cx + w * .36, cy + h * .42), radius=10, fill=(18, 20, 28, 255))
    paste_alpha(img, lay, (0, 0), alpha)
    k = ease(clamp01((lt - t_flip) / 0.7))
    bx, by = cx, lerp(cy + h * 0.24 - s * 0.5, cy + h * 0.24, k)
    draw_cell(img, bx, by, w * 0.62, w * 0.26, plus_left=False, alpha=alpha * clamp01((lt - t_flip + 0.3) / 0.3))
    sk = clamp01((lt - t_flip - 0.9) / 0.4)
    if sk > 0:
        sx, sy = cx + w * 0.75, cy - h * 0.25
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        r = s * 0.13
        d.ellipse((sx - r * 1.3, sy - r * 1.3, sx + r * 1.3, sy + r * 1.3), fill=(6, 26, 52, 240), outline=GOLD + (255,),
                  width=4)
        symbol(d, sx, sy, r * 0.8, GOLD_HI, lead=r * 0.35, width=5, fill=True)
        paste_alpha(img, lay, (0, 0), sk * alpha)
        yb = cy + h / 2 + 50
        check_mark(img, (cx - 70, yb), lt - t_flip - 1.3, 32)
        draw_text(img, (cx - 25, yb), "មិនខូច", font(44), GREEN, clamp01((lt - t_flip - 1.4) / 0.4) * alpha,
                  anchor="lm")


def _wave_pts(x0, x1, y, amp, wl, lt, ac=True):
    if ac:
        return [(x, y + amp * math.sin(2 * math.pi * (x - x0) / wl - lt * 4)) for x in range(int(x0), int(x1), 3)]
    return [(x0, y), (x1, y)]


def _charger(img, cx, cy, s, lt, t0, alpha):
    """Wall socket (AC wave) → charger → phone (flat DC line)."""
    a = alpha * clamp01((lt - t0) / 0.4)
    if a <= 0:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    q = s * 0.5
    # socket
    sx = cx - q * 0.95
    d.rounded_rectangle((sx - q * .22, cy - q * .3, sx + q * .22, cy + q * .3), radius=14, fill=(235, 238, 244, 255))
    for oy in (-q * .1, q * .1):
        d.rectangle((sx - q * .1, cy + oy - 5, sx + q * .1, cy + oy + 5), fill=(60, 64, 76, 255))
    # charger brick
    d.rounded_rectangle((cx - q * .2, cy - q * .26, cx + q * .2, cy + q * .26), radius=12, fill=(235, 238, 244, 255))
    symbol(d, cx, cy, q * .18, INK, lead=q * .06, width=4, fill=True)
    # phone
    px = cx + q * 0.95
    d.rounded_rectangle((px - q * .2, cy - q * .38, px + q * .2, cy + q * .38), radius=14, fill=(20, 22, 30, 255),
                        outline=(150, 160, 180, 255), width=4)
    fill = clamp01((lt - t0 - 0.8) / 2.0)
    d.rounded_rectangle((px - q * .1, cy - q * .2, px + q * .1, cy + q * .22), radius=6, outline=WHITE + (255,), width=3)
    d.rectangle((px - q * .07, cy + q * .19 - q * .38 * fill, px + q * .07, cy + q * .19), fill=GREEN + (255,))
    paste_alpha(img, lay, (0, 0), a)
    # AC wave in, DC line out
    wl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wl)
    wd.line(_wave_pts(sx + q * .26, cx - q * .24, cy, q * .14, q * .28, lt), fill=YELLOW + (255,), width=6)
    wd.line((cx + q * .24, cy, px - q * .24, cy), fill=GREEN + (255,), width=6)
    paste_alpha(img, wl, (0, 0), a)
    draw_text(img, (sx, cy + q * .45), "ភ្លើងផ្ទះ", font(34), SOFT, a, anchor="mm")
    draw_text(img, (px, cy + q * .55), "ទូរស័ព្ទ", font(34), SOFT, a, anchor="mm")


def scene_hook(img, lt, dur):
    slots, s = _hook_slots()
    t1 = dur * 0.45
    for i, (cx, cy) in enumerate(slots):
        t0 = 0.2 if i == 0 else t1
        a = clamp01((lt - t0) / 0.4)
        if a <= 0:
            continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        w, h = (s * 1.25, s * 1.15) if not vert() else (s * 1.9, s * 1.05)
        ImageDraw.Draw(lay).rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=28,
                                               fill=(6, 26, 52, 200), outline=GOLD + (200,), width=3)
        paste_alpha(img, lay, (0, 0), a)
        kh, en = HOOK[i]
        draw_text(img, (cx, cy - h / 2 + 55), kh, font(52), WHITE, a, anchor="mm")
        draw_text(img, (cx, cy - h / 2 + 108), en, font(30, "Medium"), GOLD_HI, a, anchor="mm")
        if i == 0:
            _toy(img, cx, cy + 20, s * 0.8, lt, t0 + 0.4, a)
        else:
            _charger(img, cx, cy + 40, s * (1.05 if not vert() else 1.2), lt, t0, a)
    finish(img)


def _hero():
    return (S.W / 2, 560, 360) if not vert() else (S.W / 2, 900, 380)


def scene_hook_q(img, lt, dur):
    k = ease(clamp01(lt / 0.6))
    if k < 1:
        slots, s = _hook_slots()
        for i, (cx, cy) in enumerate(slots):
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            w, h = (s * 1.25, s * 1.15) if not vert() else (s * 1.9, s * 1.05)
            ImageDraw.Draw(lay).rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=28,
                                                   fill=(6, 26, 52, 200), outline=GOLD + (200,), width=3)
            paste_alpha(img, lay, (0, 0), 1 - k)
    hx, hy, L_ = _hero()
    a = clamp01((lt - 0.3) / 0.5)
    add_glow(img, (hx, hy), int(L_ * 1.1), GOLD, 0.25 * a)
    draw_part(img, hx, hy + (1 - ease_out(a)) * 60, L_, a)
    qk = ease_out_back(clamp01((lt - 0.7) / 0.6))
    qy = hy - L_ * 0.75
    glow_text(img, (hx, qy), "?", font(int(220 * max(qk, 0.01))), GOLD_HI, GOLD, clamp01((lt - 0.7) / 0.4), blur=18)
    finish(img)


# ---------------------------------------------------------------- 02 title
def scene_title(img, lt, dur):
    v = vert()
    cx, cy = S.W / 2, (380 if not v else 700)
    L_ = 440 if not v else 420
    a = clamp01(lt / 0.5)
    add_glow(img, (cx, cy), int(L_), GOLD, 0.3 * a)
    draw_part(img, cx, cy + (1 - ease_out(clamp01(lt / 0.8))) * 50, L_, a, stripe_glow=0)
    ty = cy + (230 if not v else 300)
    glow_text(img, (cx, ty), "ឌីយ៉ូត", font(130 if not v else 150), WHITE, GOLD, clamp01((lt - 0.3) / 0.5), blur=16)
    draw_text(img, (cx, ty + (115 if not v else 140)), "Diode", font(58, "Medium"), GOLD_HI,
              clamp01((lt - 0.6) / 0.5), anchor="mm")
    badge = S.logo_badge(110)
    bx, by = (S.W - 170, 50) if not v else (S.W - 160, 170)
    paste_alpha(img, badge, (bx, by), clamp01((lt - 0.8) / 0.5))
    draw_text(img, (bx - 20, by + 55), "សិក្សាថិច", font(40), WHITE, clamp01((lt - 0.9) / 0.5), anchor="rm")
    if 0.4 < lt < 2.2:
        add_glow(img, (lerp(-300, S.W + 300, ease((lt - 0.4) / 1.8)), ty), 300, GOLD_HI, 0.25)
    finish(img)


# ---------------------------------------------------------------- 03 what: one-way street (Fig 11)
def _oneway(img, rows, xa, xb, s, lt, dur):
    cx = (xa + xb) / 2
    for j, (y, ok) in enumerate(rows):
        t = lt - 0.6 - j * dur * 0.28
        a = clamp01(t / 0.5)
        if a <= 0:
            continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.line((xa, y, cx - s / 2, y), fill=WIRE + (255,), width=10)
        d.line((cx + s / 2, y, xb, y), fill=WIRE + (255,), width=10)
        symbol(d, cx, y, s, GOLD if ok else (150, 160, 180), lead=0, width=9, fill=True)
        paste_alpha(img, lay, (0, 0), a)
        if ok:
            flow_dots(img, xa, xb, y, t, alpha=a)
        else:           # pushed from the right, against the arrow: they pile up at the bar
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            wall = cx + s / 2 + 18
            for i in range(8):
                x = max(wall + i * 30, xb - t * 260 + i * 70)
                if x <= xb:
                    dd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=GOLD_HI + (255,))
            paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(6)), (0, 0), a)
            paste_alpha(img, lay, (0, 0), a)
        (check_mark if ok else cross_mark)(img, (cx, y - s / 2 - 60), t - 0.8, 40)


def scene_what(img, lt, dur):
    if not vert():
        w, h = fit("Figure-11", w=760)
        show(img, "Figure-11", 520, 470, w, h, lt, 0.1)
        _oneway(img, [(380, True), (640, False)], 1060, 1760, 130, lt, dur)
    else:
        w, h = fit("Figure-11", w=900)
        show(img, "Figure-11", S.W / 2, 470, w, h, lt, 0.1)
        _oneway(img, [(1000, True), (1300, False)], 90, S.W - 90, 130, lt, dur)
    finish(img)


# ---------------------------------------------------------------- 04 legs + stripe (Fig 18)
STRIPE_18 = (271, 102)        # Figure 18 px: the band on the photo (cathode end)


def scene_legs(img, lt, dur):
    v = vert()
    if not v:
        w, h = fit("Figure-18", w=1000)
        fc = (S.W / 2, 330)
        part = (S.W / 2, 720, 420)
    else:
        w, h = fit("Figure-18", w=960)
        fc = (S.W / 2, 560)
        part = (S.W / 2, 1150, 380)
    show(img, "Figure-18", fc[0], fc[1], w, h, lt, 0.1)
    a = clamp01((lt - 0.4) / 0.5)
    px, py, L_ = part
    t_stripe = dur * 0.55
    sg = clamp01((lt - t_stripe) / 0.4)
    sx = draw_part(img, px, py, L_, a, stripe_glow=sg)
    lead = L_ * 0.55
    for j, (x, kh, sign, col) in enumerate([(px - L_ / 2 - lead, "អាណូត", "+", RED), (px + L_ / 2 + lead, "កាតូត", "−", (40, 40, 48))]):
        k = clamp01((lt - dur * (0.12 + 0.2 * j)) / 0.4)
        if k <= 0:
            continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        yy = py + (120 if not v else 130)
        d.ellipse((x - 34, yy - 34, x + 34, yy + 34), fill=col + (255,), outline=WHITE + (255,), width=3)
        d.text((x, yy), sign, font=numfont(50), fill=WHITE, anchor="mm")
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x, yy + 80), kh, font(50), WHITE, k, anchor="mm")
    ring(img, fig_xy("Figure-18", fc[0], fc[1], w, h, *STRIPE_18), lt, t_stripe, 1.6)
    if sg > 0:
        draw_text(img, (sx, py - L_ * 0.18 - 48), "ឆ្នូត", font(50), GOLD_HI, sg, anchor="mm")
    finish(img)


# ---------------------------------------------------------------- 05 symbol: arrow = current, bar = cathode
def scene_symbol(img, lt, dur):
    v = vert()
    cx, cy = S.W / 2, (420 if not v else 840)
    s = 260 if not v else 240
    lead = 420 if not v else 300
    k = clamp01(lt / 1.0)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    symbol(d, cx, cy, s, WHITE, lead=lead * ease(k), width=12)
    paste_alpha(img, lay, (0, 0), clamp01(lt / 0.4))
    t_arrow, t_bar = dur * 0.18, dur * 0.55
    ka = clamp01((lt - t_arrow) / 0.4)
    if ka > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(cx - s / 2, cy - s / 2), (cx - s / 2, cy + s / 2), (cx + s / 2, cy)],
                                    fill=GOLD + (255,))
        paste_alpha(img, lay, (0, 0), ka * 0.85)
        flow_dots(img, cx - s / 2 - lead, cx + s / 2 + lead, cy, lt - t_arrow, n=10, alpha=ka)
        draw_text(img, (cx - s * 0.9, cy - s * 0.95), "ព្រួញ", font(54), GOLD_HI, ka, anchor="mm")
        draw_text(img, (cx - s * 0.9, cy - s * 0.95 + 62), "ទិសចរន្ត", font(36), SOFT, ka, anchor="mm")
    kb = clamp01((lt - t_bar) / 0.4)
    if kb > 0:
        add_glow(img, (cx + s / 2, cy), int(s * 0.7), GOLD, 0.5 * kb)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).line((cx + s / 2, cy - s / 2 - 10, cx + s / 2, cy + s / 2 + 10), fill=GOLD_HI + (255,), width=16)
        paste_alpha(img, lay, (0, 0), kb)
        draw_text(img, (cx + s * 0.9, cy - s * 0.95), "បន្ទាត់ឈរ", font(50), GOLD_HI, kb, anchor="mm")
        draw_text(img, (cx + s * 0.9, cy - s * 0.95 + 62), "កាតូត", font(40), SOFT, kb, anchor="mm")
        # the real part lines up underneath: stripe ↔ bar
        pk = clamp01((lt - t_bar - 0.4) / 0.5)
        L_ = s * 1.25
        py = cy + s * 0.5 + (180 if not v else 200)
        # stripe centre sits 0.18·L left of the body's right end; put it under the bar
        draw_part(img, cx + s / 2 - L_ / 2 + L_ * 0.18, py, L_, pk, stripe_glow=pk)
    finish(img)


# ---------------------------------------------------------------- 06–10 inside the diode: p | n junction
def _carriers(seed, n=9):
    """n carriers on a jittered 3 × 3 grid (fractions of the free room), so they never overlap."""
    rng = np.random.default_rng(seed)
    g = np.array([(i, j) for i in range(3) for j in range(3)], float)[:n]
    u = (g[:, 0] + 0.5 + rng.uniform(-0.25, 0.25, n)) / 3
    v = (g[:, 1] + 0.5 + rng.uniform(-0.2, 0.2, n)) / 3
    return u, v


def pn(img, box, lt, dep=0.0, drift=0.0, alpha=1.0, labels=True, dep_label=0.0):
    """p region (holes) | depletion band of width dep (× box width) | n region (electrons).
    drift > 0: carriers stream across (forward bias) — electrons right → left, holes left → right."""
    x0, y0, x1, y1 = box
    W = x1 - x0
    xj = (x0 + x1) / 2
    wd = dep * W
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, xj, y1), radius=18, fill=P_COL + (255,))
    d.rounded_rectangle((xj, y0, x1, y1), radius=18, fill=N_COL + (255,))
    d.rectangle((xj - 20, y0, xj + 20, y1), fill=P_COL + (255,))
    d.rectangle((xj, y0, xj + 20, y1), fill=N_COL + (255,))
    if wd > 2:
        d.rectangle((xj - wd / 2, y0, xj + wd / 2, y1), fill=DEP_COL + (255,))
        for yy in range(int(y0) + 8, int(y1) - 8, 24):
            d.line((xj - wd / 2, yy, xj - wd / 2, yy + 12), fill=WHITE + (160,), width=3)
            d.line((xj + wd / 2, yy, xj + wd / 2, yy + 12), fill=WHITE + (160,), width=3)
    if labels:
        d.text((x0 + 36, y0 + 34), "p", font=numfont(44), fill=WHITE, anchor="mm")
        d.text((x1 - 36, y0 + 34), "n", font=numfont(44), fill=WHITE, anchor="mm")
    paste_alpha(img, lay, (0, 0), alpha)
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    m = 26
    pl, pr = x0 + m, xj - wd / 2 - m          # free room for holes
    nl, nr = xj + wd / 2 + m, x1 - m          # free room for electrons
    ys = lambda v: y0 + 50 + v * (y1 - y0 - 70)
    hu, hv = _carriers(5, 9)
    eu, ev = _carriers(9, 9)
    r = 16
    for u, v in zip(hu, hv):
        x_rest = pl + u * max(0, pr - pl)
        x_run = x0 + m + ((u + lt * 0.22) % 1.0) * (W - 2 * m)
        x = lerp(x_rest, x_run, drift)
        y = ys(v)
        dd.ellipse((x - r, y - r, x + r, y + r), outline=WHITE + (255,), width=4)
    for u, v in zip(eu, ev):
        x_rest = nl + u * max(0, nr - nl)
        x_run = x1 - m - ((1 - u + lt * 0.22) % 1.0) * (W - 2 * m)
        x = lerp(x_rest, x_run, drift)
        y = ys(v)
        dd.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r - 1), fill=ELECTRON + (255,))
        dd.line((x - 7, y, x + 7, y), fill=INK + (255,), width=3)
    paste_alpha(img, dots, (0, 0), alpha)
    if dep_label > 0 and wd > 10:
        add_glow(img, (xj, (y0 + y1) / 2), int(max(wd, 60)), GOLD, 0.25 * dep_label * alpha)
        draw_text(img, (xj, y1 + 46), "របាំង", font(46), GOLD_HI, dep_label * alpha, anchor="mm")
        draw_text(img, (xj, y1 + 98), "Depletion Region", font(30, "Medium"), SOFT, dep_label * alpha, anchor="mm")


def _labels_under(img, box, a, y):
    x0, _, x1, _ = box
    xj = (x0 + x1) / 2
    draw_text(img, ((x0 + xj) / 2, y), HOLE, font(40), WHITE, a, anchor="mm")
    draw_text(img, ((xj + x1) / 2, y), "អេឡិចត្រុង", font(44), ELECTRON, a, anchor="mm")


def scene_inside(img, lt, dur):
    v = vert()
    if not v:
        w, h = fit("Figure-13", w=900)
        show(img, "Figure-13", S.W / 2, 230, w, h, lt, 0.1)
        box = (460, 470, 1460, 760)
        ly = 810
    else:
        w, h = fit("Figure-13", w=980)
        show(img, "Figure-13", S.W / 2, 400, w, h, lt, 0.1)
        box = (90, 760, 990, 1180)
        ly = 1240
    a = clamp01((lt - 0.6) / 0.5)
    pn(img, box, lt, dep=0.0, alpha=a)
    _labels_under(img, box, clamp01((lt - dur * 0.35) / 0.4), ly)
    finish(img)


def _jbox():
    return (360, 250, 1560, 640) if not vert() else (90, 660, 990, 1140)


def scene_barrier(img, lt, dur):
    box = _jbox()
    k = ease(clamp01((lt - dur * 0.15) / (dur * 0.5)))
    pn(img, box, lt, dep=0.13 * k, alpha=clamp01(lt / 0.3), dep_label=clamp01((lt - dur * 0.6) / 0.4))
    # electrons hop across the join into nearby holes while the band forms
    x0, y0, x1, y1 = box
    xj = (x0 + x1) / 2
    if 0 < k < 1:
        for i in range(3):
            q = (lt * 1.2 + i / 3) % 1.0
            y = y0 + 90 + i * (y1 - y0 - 160) / 2
            x = lerp(xj + 120, xj - 60, ease(q))
            add_glow(img, (x, y), 40, ELECTRON, 0.5 * (1 - q))
    finish(img)


def _bias_layout():
    """(figure centre, figure w×h, junction box, battery y)."""
    if not vert():
        return dict(fig=(470, 470), fbox=(760, 720), jbox=(1000, 260, 1780, 560), by=720)
    return dict(fig=(S.W / 2, 450), fbox=(980, 560), jbox=(120, 900, 960, 1180), by=1330)


def bias(img, lt, dur, forward, fig):
    g = _bias_layout()
    fw, fh = fit_box(fig, *g["fbox"])
    show(img, fig, g["fig"][0], g["fig"][1], fw, fh, lt, 0.1)
    box = g["jbox"]
    a = clamp01((lt - 0.4) / 0.5)
    t_push = dur * 0.4
    k = ease(clamp01((lt - t_push) / 1.0))
    dep = 0.13 * (1 - 0.8 * k) if forward else 0.13 + 0.2 * k
    drift = ease(clamp01((lt - t_push - 0.8) / 0.8)) if forward else 0.0
    x0, y0, x1, y1 = box
    by = g["by"]
    # wires from the ends down to the battery
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx = (x0 + x1) / 2
    bw = (x1 - x0) * 0.32
    d.line([(x0, (y0 + y1) / 2), (x0 - 40, (y0 + y1) / 2), (x0 - 40, by), (cx - bw / 2, by)], fill=WIRE + (255,), width=8)
    d.line([(x1, (y0 + y1) / 2), (x1 + 40, (y0 + y1) / 2), (x1 + 40, by), (cx + bw / 2, by)], fill=WIRE + (255,), width=8)
    paste_alpha(img, lay, (0, 0), a)
    draw_cell(img, cx, by, bw, bw * 0.34, plus_left=forward, alpha=a)
    pn(img, box, lt, dep=dep, drift=drift, alpha=a, labels=True, dep_label=0.0)
    if forward:
        # current dots along the bottom wire once the barrier is down
        flow_dots(img, x0 - 40, cx - bw / 2, by, lt, n=4, speed=-150, alpha=drift * a)  # out of + (left) toward p
    mark = (x1 + (40 if not vert() else -40), y0 - 70)
    t_mark = t_push + 1.6
    (check_mark if forward else cross_mark)(img, mark, lt - t_mark, 44)
    lab = "បើក · ON" if forward else "បិទ · OFF"
    draw_text(img, (mark[0] - 70, mark[1]), lab, font(44), GREEN if forward else RED, clamp01((lt - t_mark) / 0.4),
              anchor="rm")
    finish(img)


def scene_forward(img, lt, dur):
    bias(img, lt, dur, True, "Figure-15")


def scene_reverse(img, lt, dur):
    bias(img, lt, dur, False, "Figure-16")


# ---------------------------------------------------------------- 09 threshold ≈ 0.7 V (Fig 17)
def iv(vv):
    """Silicon diode current (mA, display scale) at vv volts: ~0 until ~0.6 V, then steep."""
    if vv < 0.6:
        return 0.0
    if vv < 0.7:                                   # the knee
        return 0.6 * ((vv - 0.6) / 0.1) ** 2
    return 0.6 + 38 * (vv - 0.7)                   # past ≈0.7 V the current climbs fast


def threshold_v(lt, dur):
    return 1.0 * ease(clamp01((lt - 0.6) / (dur * 0.75)))


def scene_threshold(img, lt, dur):
    v = vert()
    if not v:
        fw, fh = fit("Figure-17", h=760)
        show(img, "Figure-17", 480, 480, fw, fh, lt, 0.1)
        gx0, gy0, gx1, gy1 = 1000, 200, 1740, 720
    else:
        fw, fh = fit("Figure-17", w=700)
        show(img, "Figure-17", S.W / 2, 560, fw, fh, lt, 0.1)
        gx0, gy0, gx1, gy1 = 170, 1000, 930, 1400
    a = clamp01((lt - 0.4) / 0.5)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line((gx0, gy1, gx1 + 20, gy1), fill=SOFT + (255,), width=5)
    d.line((gx0, gy1, gx0, gy0 - 20), fill=SOFT + (255,), width=5)
    X = lambda vv: gx0 + vv * (gx1 - gx0)
    Y = lambda i: gy1 - i / 12 * (gy1 - gy0)
    vv = threshold_v(lt, dur)
    pts = [(X(u / 100), Y(iv(u / 100))) for u in range(0, int(vv * 100) + 1)]
    if len(pts) > 1:
        d.line(pts, fill=GREEN + (255,), width=7)
    x7 = X(0.7)
    for yy in range(int(gy0), int(gy1), 22):
        d.line((x7, yy, x7, yy + 11), fill=GOLD + (200,), width=3)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (gx1 + 10, gy1 + 40), "វ៉ុល", font(36), SOFT, a, anchor="rm")
    draw_text(img, (gx0 - 16, gy0), "ចរន្ត", font(36), SOFT, a, anchor="rm")
    dot = (X(vv), Y(iv(vv)))
    add_glow(img, dot, 40, GOLD_HI, 0.7 * a)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((dot[0] - 12, dot[1] - 12, dot[0] + 12, dot[1] + 12), fill=GOLD_HI + (255,))
    paste_alpha(img, lay, (0, 0), a)
    # live readout
    draw_text(img, (gx0 + 40, gy0 + 60), f"{vv:.2f} V", numfont(54), WHITE, a, anchor="lm")
    k7 = clamp01((vv - 0.68) / 0.05)
    draw_text(img, (x7 - 16, gy1 - 50), "≈ 0.7 V", numfont(44), GOLD_HI, k7 * a, anchor="rm")
    finish(img)


# ---------------------------------------------------------------- 11 types (own symbols; the kit table has errors)
def scene_types(img, lt, dur):
    v = vert()
    n = len(TYPES)
    for i, (kind, kh, en) in enumerate(TYPES):
        t = lt - 0.2 - (0 if i == 0 else dur * (0.12 + 0.24 * (i - 1)))
        a = clamp01(t / 0.4)
        if a <= 0:
            continue
        k = ease_out_back(clamp01(t / 0.5))
        if not v:
            cx, cy, w, h = S.W / 2 + (i - (n - 1) / 2) * 420, 460 + (1 - k) * 40, 390, 520
        else:
            cx, cy, w, h = S.W / 2 + (i % 2 - 0.5) * 470, 560 + (i // 2) * 560 + (1 - k) * 40, 440, 500
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=26, fill=(6, 26, 52, 225),
                            outline=GOLD + (255,), width=3)
        sy = cy - h * 0.1
        col = RED if kind == "led" else WHITE
        symbol(d, cx - 10, sy, 110, col, kind=kind, lead=70, width=8)
        paste_alpha(img, lay, (0, 0), a)
        if kind == "led":
            add_glow(img, (cx + 20, sy - 80), 90, RED, 0.5 * a * (0.8 + 0.2 * math.sin(lt * 4)))
        draw_text(img, (cx, cy + h * 0.26), kh, font(40 if not v else 40), WHITE, a, anchor="mm")
        draw_text(img, (cx, cy + h * 0.39), en, font(30, "Medium"), GOLD_HI, a, anchor="mm")
    finish(img)


# ---------------------------------------------------------------- 12 uses: AC → DC, reverse protection
def scene_uses(img, lt, dur):
    v = vert()
    slots = [(S.W / 2 - 440, 470), (S.W / 2 + 440, 470)] if not v else [(S.W / 2, 600), (S.W / 2, 1220)]
    w, h = (800, 620) if not v else (940, 560)
    for i, (cx, cy) in enumerate(slots):
        t = lt - (0.2 if i == 0 else dur * 0.55)
        a = clamp01(t / 0.4)
        if a <= 0:
            continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=26, fill=(6, 26, 52, 215),
                            outline=GOLD + (255,), width=3)
        paste_alpha(img, lay, (0, 0), a)
        kh, en = USES[i]
        draw_text(img, (cx, cy - h / 2 + 60), kh, font(54), WHITE, a, anchor="mm")
        draw_text(img, (cx, cy - h / 2 + 115), en, font(30, "Medium"), GOLD_HI, a, anchor="mm")
        my = cy + 50
        if i == 0:      # AC sine in, only the top halves come out
            xa, xb = cx - w * 0.42, cx + w * 0.42
            xm = cx
            amp, wl = 80, 180
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.line(_wave_pts(xa, xm - 70, my, amp, wl, lt), fill=YELLOW + (255,), width=6)
            out = [(x, min(y, my)) for x, y in _wave_pts(xm + 70, xb, my, amp, wl, lt)]
            d.line(out, fill=GREEN + (255,), width=6)
            d.line((xm + 70, my, xb, my), fill=SOFT + (120,), width=2)
            symbol(d, xm, my, 70, GOLD_HI, lead=0, width=7, fill=True)
            paste_alpha(img, lay, (0, 0), a)
            draw_text(img, ((xa + xm - 70) / 2, my + 140), "AC", numfont(44), YELLOW, a, anchor="mm")
            draw_text(img, ((xm + 70 + xb) / 2, my + 140), "DC", numfont(44), GREEN, a, anchor="mm")
        else:           # battery in backwards: the diode blocks, the board is safe
            bx = cx - w * 0.25
            draw_cell(img, bx, my, 220, 76, plus_left=False, alpha=a)
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            dx = cx + 40
            d.line((bx + 112, my, dx - 50, my), fill=WIRE + (255,), width=8)
            symbol(d, dx, my, 80, GOLD_HI, lead=0, width=7, fill=True)
            px = cx + w * 0.3
            d.line((dx + 40, my, px - 70, my), fill=WIRE + (255,), width=8)
            d.rounded_rectangle((px - 70, my - 60, px + 70, my + 60), radius=12, fill=(20, 90, 60, 255),
                                outline=(80, 180, 120, 255), width=3)
            for j in range(3):
                d.rectangle((px - 45 + j * 32, my - 20, px - 25 + j * 32, my + 20), fill=(30, 30, 36, 255))
            paste_alpha(img, lay, (0, 0), a)
            check_mark(img, (px, my - 120), t - 1.0, 38)
    finish(img)


# ---------------------------------------------------------------- 13 Tinkercad experiment (test1 / test2)
METER_T1 = (316, 113)       # test1 px: the ammeter reading 1.46 mA
METER_T2 = (478, 137)       # test2 px: the ammeter reading 0.00 A


def exp_switch(dur):
    return dur * 0.55


def scene_experiment(img, lt, dur):
    v = vert()
    ts = exp_switch(dur)
    box = (S.W - 280, 700) if not v else (1000, 700)
    cx, cy = (S.W / 2, 440) if not v else (S.W / 2, 760)
    for j, (name, mxy, txt, ok, lab) in enumerate([("test1", METER_T1, "1.46 mA", True, "ភ្ជាប់ត្រូវទិស"),
                                                    ("test2", METER_T2, "0.00 A", False, "ភ្ជាប់បញ្ច្រាស")]):
        if (j == 0 and lt > ts + 0.4) or (j == 1 and lt < ts):
            continue
        fw, fh = fit_box(name, *box)
        if j == 0:
            out = clamp01((lt - ts) / 0.4)
            pl = plate(name, fw, fh)
            if out <= 0:
                show(img, name, cx, cy, fw, fh, lt, 0.1)
            else:
                paste_alpha(img, pl, (cx - fw / 2, cy - fh / 2), 1 - out)
        else:
            show(img, name, cx, cy, fw, fh, lt - ts, 0.0)
        tt = (lt - (dur * 0.2 if j == 0 else ts))
        ring(img, fig_xy(name, cx, cy, fw, fh, *mxy), lt, (dur * 0.25 if j == 0 else ts + 0.5), 1.6)
        k = clamp01((tt - 0.6) / 0.4) * (1 if j == 1 else clamp01((ts - lt) / 0.3))
        ly = cy + fh / 2 + (70 if not v else 110)
        draw_text(img, (S.W / 2 - 30, ly), lab, font(52), WHITE, k, anchor="rm")
        draw_text(img, (S.W / 2 + 30, ly), txt, numfont(56), GREEN if ok else RED, k, anchor="lm")
        (check_mark if ok else cross_mark)(img, (S.W / 2 + (330 if not v else 300), ly), tt - 0.9 if k > 0 else -1, 36)
    finish(img)


# ---------------------------------------------------------------- 14 recap
def scene_recap(img, lt, dur):
    v = vert()
    top = 160 if not v else 330
    draw_text(img, (S.W / 2, top), "សរុប", font(80), GOLD, clamp01(lt / 0.4), anchor="mm")
    draw_text(img, (S.W / 2, top + 75), "Recap", font(34, "Medium"), SOFT, clamp01(lt / 0.4), anchor="mm")
    per = max(0.7, (dur * 0.75) / len(RECAP))
    x = 600 if not v else 110
    for i, line in enumerate(RECAP):
        t = lt - 0.4 - i * per
        if t < 0:
            continue
        kk = ease_out(t / 0.5)
        y = (360 if not v else 620) + i * (125 if not v else 190)
        d = ImageDraw.Draw(img)
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
        _stroke(d, [(x - 17, y), (x - 4, y + 14), (x + 20, y - 14)], t / 0.4, INK + (255,), 8)
        draw_text(img, (x + 70 + (1 - kk) * 40, y), line, font(58 if not v else 56), WHITE, clamp01(t / 0.4), anchor="lm")
    finish(img)


SCENES = {"hook": scene_hook, "hook_q": scene_hook_q, "title": scene_title, "what": scene_what, "legs": scene_legs,
          "symbol": scene_symbol, "inside": scene_inside, "barrier": scene_barrier, "forward": scene_forward,
          "threshold": scene_threshold, "reverse": scene_reverse, "types": scene_types, "uses": scene_uses,
          "experiment": scene_experiment, "recap": scene_recap, "endcard": R.scene_endcard}
