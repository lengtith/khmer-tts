"""Capacitor explainer scenes, motion style 1 `clean`. fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16).

Kit figures (https://kit.seksaatech.com/ -> Capacitor) are shown whole on plates: Fig 5 (types), Fig 7 (Tinkercad).
Fig 6 is NOT shown (misspells "Dielectric", third-party watermark): the inside of the capacitor is drawn here.
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import clean_theme as T  # noqa: E402
from clean_theme import (WHITE, MUTED, BLUE, CYAN, WARM, GREEN, ease_out, ease_io, spring, seg, blur_in, label,  # noqa: E402
                         glass, bloom, light_layer, glow_dot, paste_center, sheen)
import res_scenes as R  # noqa: E402
from res_scenes import numfont  # noqa: E402  (Arial: has Ω µ %, Kantumruy does not)

KIT = D / "assets" / "kit"
KIT_USED = ["Figure-5-capacitor", "Figure-7"]
YELLOW = (255, 214, 70)
RED = (255, 80, 90)
RECAP = ["ស្តុកថាមពលទុក", "សាកលឿន · បញ្ចេញលឿន", "បន្ទះពីរ + ស្រទាប់អ៊ីសូឡង់", "ហ្វ្លាស · រលូន · កំណត់ពេល"]
ON_SCREEN = RECAP + ["កុងដង់", "Capacitor", "ថ្ម", "Battery", "យឺតពេក", "Too slow", "?", "បន្ទះលោហៈ", "Metal plate",
                     "ស្រទាប់អ៊ីសូឡង់", "Dielectric", "អេឡិចត្រុង", "Electrons", "សាកពេញ", "Fully charged", "+", "−",
                     "ធ្វើឲ្យភ្លើងរលូន", "Smoothing", "កំណត់ពេល", "Timer", "9V", "1kΩ", "LED", "1000µF", "បើក · ON",
                     "បិទ · OFF", "សរុប", "Recap", "ហ្វ្លាស", "Flash", "កៅស៊ូទាញតឹង", "Stretched band", "100%"]
OWN_KEYWORDS = {"hook", "hook_q", "title", "inside", "fill_dump", "uses", "experiment", "fade", "recap"}


def vert():
    return S.H > S.W


def finish(img):
    T.vignette(img)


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


def show(img, name, cx, cy, w, h, lt, delay=0.0, a=1.0):
    """Kit plate with a soft glow halo, blur-in rise."""
    k = ease_out(seg(lt, delay, delay + 0.8))
    if k <= 0 or a <= 0:
        return
    halo = light_layer(img)
    ImageDraw.Draw(halo).rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 30, fill=BLUE + (120,))
    bloom(img, halo, 40, 0.5 * k * a)
    pl = plate(name, w, h)
    if k < 1:
        pl = pl.filter(ImageFilter.GaussianBlur(8 * (1 - k)))
    paste_alpha(img, pl, (cx - w / 2, cy - h / 2 + 30 * (1 - k)), k * a)


# ---------------------------------------------------------------- parts
@functools.lru_cache(maxsize=16)
def cap_sprite(s):
    """Electrolytic capacitor body (no leads): s = body height px. Grey stripe with − marks = negative side."""
    r = int(s * 0.3)
    body = T.cylinder(int(s), r, (30, 42, 70), light=(-0.75, -0.35), rim=BLUE).rotate(90, expand=True)
    img = Image.new("RGBA", (body.width, body.height + r), (0, 0, 0, 0))
    img.alpha_composite(body, (0, r // 2))
    d = ImageDraw.Draw(img)
    w = img.width
    x0, x1 = int(w * 0.66), int(w * 0.84)
    y0, y1 = r // 2 + int(s * 0.12), r // 2 + int(s * 0.9)
    d.rectangle((x0, y0, x1, y1), fill=(170, 186, 212, 190))
    for k in range(4):
        yy = y0 + (k + 0.5) * (y1 - y0) / 4
        d.line((x0 + 6, yy, x1 - 6, yy), fill=(30, 42, 70, 255), width=max(2, s // 60))
    cap_h = int(r * 0.42)
    d.ellipse((w * 0.08, r // 2 - cap_h / 2 + 4, w * 0.92, r // 2 + cap_h / 2 + 4), fill=(196, 204, 220, 255),
              outline=(120, 140, 175, 255), width=2)
    d.line((w * 0.35, r // 2 + 4, w * 0.65, r // 2 + 4), fill=(140, 150, 170, 255), width=2)
    return img


def draw_cap(img, cx, cy, s, a=1.0, scale=1.0, legs=True, glow=0.0):
    """Capacitor standing on (cx, cy) = body centre. Long + leg left, short − leg right (stripe side)."""
    if a <= 0 or scale <= 0.01:
        return
    sp = cap_sprite(int(s))
    k = scale
    if glow > 0:
        lay = light_layer(img)
        ImageDraw.Draw(lay).ellipse((cx - s * 0.5 * k, cy - s * 0.6 * k, cx + s * 0.5 * k, cy + s * 0.6 * k),
                                    fill=WARM + (int(200 * clamp01(glow)),))
        bloom(img, lay, int(s * 0.25), 0.9)
    if legs:
        lay = light_layer(img)
        d = ImageDraw.Draw(lay)
        bot = cy + sp.height * k / 2 - 6
        lw = max(3, int(s * 0.03 * k))
        d.line((cx - sp.width * 0.22 * k, bot, cx - sp.width * 0.22 * k, bot + s * 0.55 * k), fill=(196, 202, 214, int(255 * a)), width=lw)
        d.line((cx + sp.width * 0.22 * k, bot, cx + sp.width * 0.22 * k, bot + s * 0.4 * k), fill=(196, 202, 214, int(255 * a)), width=lw)
        img.alpha_composite(lay)
    paste_center(img, sp, cx, cy, k, a)


@functools.lru_cache(maxsize=8)
def batt_sprite(L):
    """Horizontal battery, + end (gold) on the right."""
    return T.cylinder(int(L), int(L * 0.24), (28, 28, 34), band=(212, 160, 60), band_x=(0.8, 1.0), rim=(90, 110, 160))


def draw_batt(img, cx, cy, L, a=1.0, txt="9V"):
    if a <= 0:
        return
    sp = batt_sprite(int(L))
    paste_center(img, sp, cx, cy, 1.0, a)
    draw_text(img, (cx - L * 0.1, cy), txt, numfont(int(L * 0.17)), WHITE, a, anchor="mm")
    draw_text(img, (cx + L * 0.58, cy), "+", font(int(L * 0.22)), WARM, a, anchor="mm")


def camera_icon(img, cx, cy, s, a=1.0, dim=0.0):
    """Glass line camera; returns the flash window centre."""
    if a <= 0:
        return (cx, cy)
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    col = tuple(int(c * (1 - 0.6 * dim)) for c in (225, 232, 250)) + (255,)
    w, h = s, s * 0.64
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(s * 0.1), fill=(255, 255, 255, 18),
                        outline=col, width=max(3, int(s * 0.022)))
    d.rounded_rectangle((cx - w * 0.18, cy - h / 2 - s * 0.1, cx + w * 0.1, cy - h / 2 + 4), 8, outline=col,
                        width=max(3, int(s * 0.022)))
    r = s * 0.2
    d.ellipse((cx - r, cy - r + s * 0.03, cx + r, cy + r + s * 0.03), outline=col, width=max(3, int(s * 0.022)))
    d.ellipse((cx - r * 0.55, cy - r * 0.55 + s * 0.03, cx + r * 0.55, cy + r * 0.55 + s * 0.03), fill=BLUE + (120,))
    fx, fy = cx + w * 0.32, cy - h * 0.28
    d.rectangle((fx - s * 0.07, fy - s * 0.04, fx + s * 0.07, fy + s * 0.04), fill=(255, 240, 200, 220))
    paste_alpha(img, lay, (0, 0), a)
    return (fx, fy)


def flash_burst(img, xy, k, s):
    """Camera flash: quick white bloom + rays (k 0..1 over the burst)."""
    if not 0 < k < 1:
        return
    p = math.sin(math.pi * k) ** 0.6
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = xy
    r = s * (0.06 + 0.16 * k)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 235, int(255 * p)))
    for i in range(12):
        an = i * math.pi / 6 + 0.2
        d.line((x + r * 1.3 * math.cos(an), y + r * 1.3 * math.sin(an), x + r * (2.2 + 1.2 * k) * math.cos(an),
                y + r * (2.2 + 1.2 * k) * math.sin(an)), fill=(255, 240, 200, int(220 * p)), width=5)
    img.alpha_composite(lay)
    bloom(img, lay, int(s * 0.2), 1.3 * p)


def flow(img, pts, lt, n, speed, col=CYAN, a=1.0, r=7, light=None):
    """Glowing dots with short trails moving along polyline pts (speed: fraction of path / s)."""
    if a <= 0 or len(pts) < 2:
        return
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(segs) or 1

    def at(u):
        dd = (u % 1.0) * tot
        for i, s in enumerate(segs):
            if dd <= s:
                k = dd / s if s else 0
                return pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
            dd -= s
        return pts[-1]

    lay = light_layer(img)
    dots = light_layer(img)
    d = ImageDraw.Draw(dots)
    g = ImageDraw.Draw(lay)
    for i in range(n):
        for j, (dt, aa) in enumerate(((0, 1.0), (0.012, 0.45), (0.024, 0.2))):
            x, y = at(i / n + speed * lt - dt)
            rr = r * (1 - 0.25 * j)
            glow_dot(d, x, y, rr, col, a * aa)
            if j == 0:
                glow_dot(g, x, y, r * 2.4, col, a * 0.6)
    img.alpha_composite(dots)
    bloom(img, lay, 10, 0.9)


def wire(img, pts, a=1.0, w=5):
    if a <= 0:
        return
    lay = light_layer(img)
    ImageDraw.Draw(lay).line(pts, fill=(205, 216, 240, int(230 * a)), width=w, joint="curve")
    img.alpha_composite(lay)


def meter(img, box, k, a=1.0, col=CYAN, text=True):
    """Glass charge bar (vertical) filling to k."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    glass(img, box, a, radius=int((x1 - x0) / 2))
    fill_top = y1 - 6 - (y1 - y0 - 12) * clamp01(k)
    lay = light_layer(img)
    if k > 0.01:
        ImageDraw.Draw(lay).rounded_rectangle((x0 + 6, fill_top, x1 - 6, y1 - 6), int((x1 - x0) / 2) - 6,
                                              fill=tuple(col) + (255,))
    paste_alpha(img, lay, (0, 0), a)
    bloom(img, lay, 14, 0.5 * a)
    if text:
        draw_text(img, ((x0 + x1) / 2, y0 - 34), f"{int(round(100 * clamp01(k)))}%", numfont(30), WHITE, a, anchor="mm")


def led(img, cx, cy, r, level, a=1.0):
    """Red LED dome seen from the front: glows with level 0..1."""
    if a <= 0:
        return
    lv = clamp01(level)
    if lv > 0.02:
        lay = light_layer(img)
        ImageDraw.Draw(lay).ellipse((cx - r * 2.6, cy - r * 2.6, cx + r * 2.6, cy + r * 2.6), fill=(255, 70, 80, int(230 * lv)))
        bloom(img, lay, int(r * 1.3), 1.2)
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    base = tuple(int(c0 + (c1 - c0) * lv) for c0, c1 in zip((90, 30, 40), (255, 120, 120)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=base + (int(255 * a),), outline=(255, 190, 190, int(200 * a)), width=3)
    d.ellipse((cx - r * 0.5, cy - r * 0.6, cx - r * 0.1, cy - r * 0.25), fill=(255, 255, 255, int(120 * a)))
    img.alpha_composite(lay)


def check(img, x, y, k, s=30, col=GREEN):
    if k <= 0:
        return
    d = ImageDraw.Draw(img)
    p0, p1, p2 = (x - s * 0.55, y), (x - s * 0.1, y + s * 0.45), (x + s * 0.65, y - s * 0.5)
    k1 = clamp01(k * 2)
    d.line((p0, (p0[0] + (p1[0] - p0[0]) * k1, p0[1] + (p1[1] - p0[1]) * k1)), fill=col + (255,), width=8)
    if k > 0.5:
        k2 = clamp01(k * 2 - 1)
        d.line((p1, (p1[0] + (p2[0] - p1[0]) * k2, p1[1] + (p2[1] - p1[1]) * k2)), fill=col + (255,), width=8)


# ================================================================ 00-02 hook / question / title
def _hook_geo():
    if not vert():
        return dict(cam=(S.W / 2 + 260, 440), cs=360, bat=(S.W / 2 - 360, 470), bl=300)
    return dict(cam=(S.W / 2, 620), cs=420, bat=(S.W / 2, 1180), bl=320)


def scene_hook(img, lt, dur):
    g = _hook_geo()
    a = ease_out(seg(lt, 0, 0.5))
    fxy = camera_icon(img, *g["cam"], g["cs"], a)
    flash_burst(img, fxy, seg(lt, 0.5, 1.3), g["cs"])
    flash_burst(img, fxy, seg(lt, 1.9, 2.6), g["cs"] * 0.8)
    ba = ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.6))
    if ba > 0:
        bx, by = g["bat"]
        draw_batt(img, bx, by, g["bl"], ba)
        cx, cy = g["cam"]
        if not vert():
            pts = [(bx + g["bl"] * 0.55, by), (cx - g["cs"] * 0.55, by), (cx - g["cs"] * 0.55, cy)]
        else:
            pts = [(bx, by - 80), (bx, cy + g["cs"] * 0.4)]
        wire(img, pts, ba * 0.6, 3)
        flow(img, pts, lt, 3, 0.05, WARM, ba, 6)                              # a slow trickle
        sx, sy = (bx, by + 120) if not vert() else (bx, by + 150)
        label(img, (sx, sy), "យឺតពេក", "Too slow", lt, dur * 0.6)
    finish(img)


def scene_hook_q(img, lt, dur):
    g = _hook_geo()
    camera_icon(img, *g["cam"], g["cs"], 1.0, dim=ease_io(seg(lt, 0, 0.8)))
    draw_batt(img, *g["bat"], g["bl"], 1 - 0.5 * ease_io(seg(lt, 0, 0.8)))
    q = (S.W / 2, 470) if not vert() else (S.W / 2, 900)
    k = spring(lt - 0.3, 1.2, 5)
    if k > 0:
        lay = light_layer(img)
        ImageDraw.Draw(lay).ellipse((q[0] - 160, q[1] - 160, q[0] + 160, q[1] + 160), fill=BLUE + (150,))
        bloom(img, lay, 60, 0.7 * clamp01(k))
        blur_in(img, q, "?", font(int(260 * max(0.2, k))), WHITE, lt, 0.3, dur=0.5)
    finish(img)


def _hero():
    return (S.W / 2, 330, 260) if not vert() else (S.W / 2, 640, 340)


def scene_title(img, lt, dur):
    cx, cy, s = _hero()
    k = spring(lt - 0.1, 1.3, 5.5)
    draw_cap(img, cx, cy, s, clamp01(k * 2), max(0.01, k), glow=0.5 * ease_out(seg(lt, 0.2, 1.2)))
    sp = cap_sprite(int(s))
    sheen(img, (cx - sp.width / 2, cy - sp.height / 2, cx + sp.width / 2, cy + sp.height / 2), seg(lt, 0.8, 1.7), 30)
    ty = cy + sp.height / 2 + s * 0.55 + (70 if not vert() else 110)
    T.title(img, "កុងដង់", "Capacitor", cx, ty, lt, 0.5, 110)
    finish(img)


# ================================================================ 03-04 what it is
def scene_what(img, lt, dur):
    v = vert()
    if not v:
        fw, fh = fit("Figure-5-capacitor", w=700)
        show(img, "Figure-5-capacitor", 600, 470, fw, fh, lt, 0.1)
        cx, cy, s, mb = 1320, 430, 240, (1530, 280, 1580, 640)
    else:
        fw, fh = fit("Figure-5-capacitor", w=880)
        show(img, "Figure-5-capacitor", S.W / 2, 560, fw, fh, lt, 0.1)
        cx, cy, s, mb = 440, 1130, 230, (760, 990, 810, 1330)
    a = ease_out(seg(lt, 0.6, 1.3))
    charge = ease_io(seg(lt, 1.2, dur * 0.85))
    draw_cap(img, cx, cy, s, a, glow=0.8 * charge)
    meter(img, mb, charge, a)
    finish(img)


def _two_up():
    """Left/right (16:9) or top/bottom (9:16) slots."""
    if not vert():
        return [(S.W / 2 - 420, 450), (S.W / 2 + 420, 450)]
    return [(S.W / 2, 520), (S.W / 2, 1150)]


def scene_vs_battery(img, lt, dur):
    (bx, by), (cx, cy) = _two_up()
    a1, a2 = ease_out(seg(lt, 0.1, 0.8)), ease_out(seg(lt, 0.5, 1.2))
    draw_batt(img, bx, by - 60, 280, a1)
    label(img, (bx, by + 120), "ថ្ម", "Battery", lt, 0.3)
    # battery: a steady slow stream; capacitor: holds, then a fast burst every few seconds
    flow(img, [(bx - 200, by + 230), (bx + 200, by + 230)], lt, 6, 0.12, WARM, a1, 7)
    draw_cap(img, cx, cy - 150, 180, a2)
    label(img, (cx, cy + 120), "កុងដង់", "Capacitor", lt, 0.6)
    ph = (lt - 1.2) % 2.6
    if lt > 1.2:
        k = clamp01(ph / 0.45)
        if k < 1:
            lay = light_layer(img)
            g = ImageDraw.Draw(lay)
            for i in range(10):
                x = cx - 200 + 400 * ((i / 10 + k) % 1)
                glow_dot(g, x, cy + 230, 18, CYAN, 1 - k)
            bloom(img, lay, 8, 1.4)
    glass(img, (bx - 220, by + 200, bx + 220, by + 260), 0.5 * a1, 30)
    glass(img, (cx - 220, cy + 200, cx + 220, cy + 260), 0.5 * a2, 30)
    finish(img)


# ================================================================ 05-06 pipe and bucket
def _pipe_bucket():
    if not vert():
        return dict(p0=(260, 330), p1=(1040, 330), bucket=(1300, 600), bw=300, bh=300)
    return dict(p0=(120, 420), p1=(760, 420), bucket=(S.W / 2, 1050), bw=360, bh=360)


def draw_pipe(img, p0, p1, lt, a=1.0, flowing=1.0, spout=False):
    x0, y = p0
    x1 = p1[0]
    glass(img, (x0, y - 34, x1, y + 34), a, 34)
    if flowing > 0:
        lay = light_layer(img)
        g = ImageDraw.Draw(lay)
        g.rounded_rectangle((x0 + 8, y - 24, x1 - 8, y + 24), 24, fill=(70, 150, 255, int(160 * a * flowing)))
        for i in range(14):
            xx = x0 + 20 + ((i / 14 + 0.35 * lt) % 1) * (x1 - x0 - 40)
            g.line((xx, y - 10, xx + 34, y - 10), fill=(200, 240, 255, int(220 * a * flowing)), width=5)
        paste_alpha(img, lay, (0, 0), 1)
        bloom(img, lay, 12, 0.4)
    if spout and flowing > 0:                       # water falls from the pipe end
        lay = light_layer(img)
        ImageDraw.Draw(lay).rectangle((x1 - 34, y + 30, x1 - 6, y + 300), fill=(80, 160, 255, int(170 * a * flowing)))
        bloom(img, lay, 6, 0.6)
        paste_alpha(img, lay, (0, 0), 1)


def draw_bucket(img, cx, cy, w, h, level, a=1.0, tilt=0.0):
    """Glass bucket (trapezoid), water level 0..1, tilt in degrees (dumping)."""
    if a <= 0:
        return
    pad = 40
    lay = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    top, bot = w / 2, w * 0.38
    ox, oy = pad + w / 2, pad
    poly = [(ox - top, oy), (ox + top, oy), (ox + bot, oy + h), (ox - bot, oy + h)]
    lv = clamp01(level)
    if lv > 0.01:
        yl = oy + h * (1 - lv)
        wl = bot + (top - bot) * (1 - (yl - oy) / h)
        d.polygon([(ox - wl, yl), (ox + wl, yl), (ox + bot, oy + h), (ox - bot, oy + h)], fill=(70, 150, 255, 200))
        d.line((ox - wl, yl, ox + wl, yl), fill=(200, 240, 255, 255), width=4)
    d.polygon(poly, outline=(225, 232, 250, 255), width=5)
    d.arc((ox - top, oy - h * 0.5, ox + top, oy + h * 0.35), 200, 340, fill=(225, 232, 250, 255), width=4)
    if tilt:
        lay = lay.rotate(tilt, resample=Image.BICUBIC, center=(ox, oy + h))
    paste_alpha(img, lay, (cx - lay.width / 2, cy - lay.height / 2), a)


def scene_bucket(img, lt, dur):
    g = _pipe_bucket()
    a1, a2 = ease_out(seg(lt, 0.1, 0.8)), ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.7))
    if a1 > 0:
        draw_pipe(img, g["p0"], g["p1"], lt, a1)
        label(img, ((g["p0"][0] + g["p1"][0]) / 2, g["p0"][1] + 110), "ថ្ម", "Battery", lt, 0.4)
    bx, by = g["bucket"]
    draw_bucket(img, bx, by, g["bw"], g["bh"], 0.0, a2)
    label(img, (bx, by + g["bh"] / 2 + 70), "កុងដង់", "Capacitor", lt, dur * 0.45 + 0.3)
    finish(img)


def scene_fill_dump(img, lt, dur):
    g = _pipe_bucket()
    bx, by = g["bucket"]
    t_fill, t_dump = dur * 0.42, dur * 0.55
    level = ease_io(seg(lt, 0.3, t_fill)) * (1 - ease_io(seg(lt, t_dump + 0.3, t_dump + 1.4)))
    tilt = -55 * ease_io(seg(lt, t_dump, t_dump + 0.6)) * (1 - ease_io(seg(lt, dur - 1.0, dur - 0.3)))
    p1 = (bx + 17, g["p1"][1]) if not vert() else (bx + 17, g["p1"][1])
    draw_pipe(img, g["p0"], p1, lt, 1.0, flowing=1.0 - ease_io(seg(lt, t_fill, t_fill + 0.4)), spout=lt < t_fill + 0.3)
    draw_bucket(img, bx, by, g["bw"], g["bh"], level, 1.0, tilt)
    if tilt < -20:                                  # the water pouring out
        k = clamp01((-tilt - 20) / 35) * (1 - ease_io(seg(lt, t_dump + 1.2, t_dump + 1.6)))
        lay = light_layer(img)
        ex, ey = bx - g["bw"] * 0.62, by - g["bh"] * 0.05
        ImageDraw.Draw(lay).polygon([(ex, ey), (ex + 40, ey), (ex - 30, ey + 280), (ex - 90, ey + 280)],
                                    fill=(80, 160, 255, int(190 * k)))
        paste_alpha(img, lay, (0, 0), 1)
        bloom(img, lay, 10, 0.5)
    lx, ly = (bx + g["bw"] * 0.95, by) if not vert() else (bx, by + g["bh"] / 2 + 80)
    anc = "lm" if not vert() else "mm"
    if lt < t_dump:
        label(img, (lx, ly), "សាក", "Charge", lt, 0.5, 52, anchor=anc)
    else:
        label(img, (lx, ly), "បញ្ចេញ", "Discharge", lt, t_dump, 52, anchor=anc)
    finish(img)


# ================================================================ 07-10 inside the capacitor
def _plates():
    if not vert():
        cx, cy, h, gap = S.W / 2, 400, 400, 170
    else:
        cx, cy, h, gap = S.W / 2, 700, 520, 190
    pw = 36
    L = (cx - gap / 2 - pw, cy - h / 2, cx - gap / 2, cy + h / 2)
    Rr = (cx + gap / 2, cy - h / 2, cx + gap / 2 + pw, cy + h / 2)
    Dd = (cx - gap / 2 + 14, cy - h / 2 + 20, cx + gap / 2 - 14, cy + h / 2 - 20)
    return dict(cx=cx, cy=cy, h=h, L=L, R=Rr, D=Dd)


def draw_plates(img, lt, slide=1.0, diel=1.0, a=1.0):
    p = _plates()
    off = (1 - slide) * (S.W * 0.35)
    met = light_layer(img)
    d = ImageDraw.Draw(met)
    for box, s in ((p["L"], -1), (p["R"], 1)):
        x0, y0, x1, y1 = box
        x0, x1 = x0 + s * off, x1 + s * off
        arr = np.linspace(150, 235, int(x1 - x0) or 1)
        for i, c in enumerate(arr):                 # brushed-metal gradient across the plate
            d.line((x0 + i, y0, x0 + i, y1), fill=(int(c * 0.82), int(c * 0.86), int(c), int(255 * a)))
        lay = light_layer(img)
        ImageDraw.Draw(lay).rectangle((x0, y0, x1, y1), fill=BLUE + (140,))
        bloom(img, lay, 16, 0.35 * a)
    img.alpha_composite(met)
    met = light_layer(img)
    d = ImageDraw.Draw(met)
    if diel > 0:
        x0, y0, x1, y1 = p["D"]
        lay = light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x0, y0, x1, y1), 10, fill=(200, 130, 60, 150),
                                              outline=(255, 190, 120, 200), width=2)
        paste_alpha(img, lay, (0, 0), diel * a)
    # terminals down to the bottom
    for box in (p["L"], p["R"]):
        xm = (box[0] + box[2]) / 2 + (-off if box is p["L"] else off)
        d.line((xm, box[3], xm, box[3] + 90), fill=(196, 202, 214, int(255 * a)), width=6)
    img.alpha_composite(met)
    return p


def electrons(img, k, a=1.0):
    """Green electrons stacking on the left plate (k 0..1) and + marks on the right."""
    if k <= 0:
        return
    p = _plates()
    n = int(round(12 * clamp01(k)))
    x0, y0, x1, y1 = p["L"]
    lay = light_layer(img)
    g = ImageDraw.Draw(lay)
    d = ImageDraw.Draw(img)
    step = (y1 - y0 - 40) / 11
    for i in range(n):
        y = y0 + 20 + i * step
        d.rounded_rectangle((x1 + 6, y - 9, x1 + 24, y + 9), 4, fill=GREEN + (int(255 * a),))
        glow_dot(g, x1 + 15, y, 16, GREEN, 0.6 * a)
        rx0 = p["R"][0]
        d.text((rx0 - 16, y), "+", font=font(34, "Medium"), fill=WARM + (int(255 * a),), anchor="mm")
    bloom(img, lay, 8, 0.8)


def field_lines(img, lt, k, a=1.0):
    """Yellow arrows from + plate to − plate, pulsing (kit Fig 6's 'electric field attraction')."""
    if k <= 0:
        return
    p = _plates()
    x0, x1 = p["L"][2] + 34, p["R"][0] - 30
    y0, y1 = p["L"][1] + 40, p["L"][3] - 40
    lay = light_layer(img)
    g = ImageDraw.Draw(lay)
    for i in range(7):
        y = y0 + i * (y1 - y0) / 6
        pulse = 0.55 + 0.45 * math.sin(lt * 4 - i * 0.6)
        al = int(255 * a * k * pulse)
        g.line((x1, y, x0 + 12, y), fill=YELLOW + (al,), width=4)
        g.polygon([(x0, y), (x0 + 18, y - 9), (x0 + 18, y + 9)], fill=YELLOW + (al,))
    img.alpha_composite(lay)
    bloom(img, lay, 10, 0.6)


def scene_inside(img, lt, dur):
    slide = spring(lt - 0.2, 1.2, 6)
    diel = ease_out(seg(lt, dur * 0.5, dur * 0.5 + 0.8))
    p = draw_plates(img, lt, slide, diel)
    v = vert()
    lx = p["L"][0] - 40 if not v else p["cx"]
    rx = p["R"][2] + 40 if not v else p["cx"]
    if not v:
        label(img, (lx, p["cy"] - 60), "បន្ទះលោហៈ", "Metal plate", lt, 0.9, 40, anchor="rm")
        label(img, (rx, p["cy"] - 60), "បន្ទះលោហៈ", "Metal plate", lt, 1.1, 40, anchor="lm")
    else:
        label(img, (p["cx"], p["cy"] - p["h"] / 2 - 120), "បន្ទះលោហៈ · Metal plate", None, lt, 0.9, 40)
    dy = p["cy"] + p["h"] / 2 + (150 if not v else 190)
    label(img, (p["cx"], dy), "ស្រទាប់អ៊ីសូឡង់", "Dielectric", lt, dur * 0.5 + 0.3, 44)
    finish(img)


def _charge_wires():
    p = _plates()
    by = p["cy"] + p["h"] / 2 + (230 if not vert() else 330)
    lx = (p["L"][0] + p["L"][2]) / 2
    rx = (p["R"][0] + p["R"][2]) / 2
    bot = p["L"][3] + 90
    left = [(p["cx"] - 150, by), (lx - 160, by), (lx - 160, bot), (lx, bot), (lx, p["L"][3])]
    right = [(rx, p["R"][3]), (rx, bot), (rx + 160, bot), (rx + 160, by), (p["cx"] + 150, by)]
    return dict(by=by, left=left, right=right)


def charge_level(lt, t0, tau):
    return 0.0 if lt < t0 else 1 - math.exp(-(lt - t0) / tau)


def scene_charge(img, lt, dur):
    p = draw_plates(img, lt)
    w = _charge_wires()
    a = ease_out(seg(lt, 0.1, 0.7))
    wire(img, w["left"], a); wire(img, w["right"], a)
    draw_batt(img, p["cx"], w["by"], 300, a)
    q = charge_level(lt, 0.8, dur * 0.35)
    sp = 0.25 * (1 - q) + 0.02
    flow(img, w["left"], lt, 4, sp, GREEN, a * (1 - q * 0.8), 8)
    flow(img, w["right"], lt, 4, sp, GREEN, a * (1 - q * 0.8), 8)
    electrons(img, q)
    lx = p["L"][0] - 40 if not vert() else p["cx"]
    if not vert():
        label(img, (lx, p["cy"]), "អេឡិចត្រុង", "Electrons", lt, 1.2, 40, anchor="rm")
    finish(img)


def scene_field(img, lt, dur):
    p = draw_plates(img, lt)
    electrons(img, 1.0)
    field_lines(img, lt, ease_out(seg(lt, 0.3, 1.2)))
    # a stretched rubber band (bezier) beside the plates: the stored "tension"
    k = ease_io(seg(lt, dur * 0.5, dur * 0.5 + 0.9))
    if k > 0:
        if not vert():
            cx, cy, half = p["R"][2] + 330, p["cy"], 130
        else:
            cx, cy, half = p["cx"], p["cy"] + p["h"] / 2 + 230, 170
        d = ImageDraw.Draw(img)
        sag = 70 * k
        pts = [(cx - half + 2 * half * i / 30, cy + sag * math.sin(math.pi * i / 30)) for i in range(31)]
        d.line(pts, fill=(255, 150, 90, 255), width=8, joint="curve")
        for x in (cx - half, cx + half):
            glow_dot(d, x, cy, 12, WHITE)
        label(img, (cx, cy + 140 if not vert() else cy + 150), "កៅស៊ូទាញតឹង", "Stretched band", lt, dur * 0.5 + 0.3, 36)
    finish(img)


def scene_full(img, lt, dur):
    p = draw_plates(img, lt)
    w = _charge_wires()
    wire(img, w["left"]); wire(img, w["right"])
    draw_batt(img, p["cx"], w["by"], 300)
    electrons(img, 1.0)
    field_lines(img, lt, 0.6)
    q = 0.85 + 0.15 * ease_out(seg(lt, 0.3, dur * 0.45))
    flow(img, w["left"], lt, 3, 0.03 * (1 - q), GREEN, 1 - ease_io(seg(lt, 0.3, dur * 0.45)), 8)
    mb = (p["R"][2] + 260, p["cy"] - 170, p["R"][2] + 310, p["cy"] + 170) if not vert() else \
        (p["R"][2] + 140, p["cy"] - 200, p["R"][2] + 190, p["cy"] + 200)
    meter(img, mb, q, 1.0, GREEN)
    check(img, (mb[0] + mb[2]) / 2, mb[3] + 60, seg(lt, dur * 0.45, dur * 0.45 + 0.5), 32)
    finish(img)


# ================================================================ 11-12 uses
def scene_flash(img, lt, dur):
    v = vert()
    if not v:
        bat, cap, cam = (380, 470), (S.W / 2, 450), (1500, 450)
    else:
        bat, cap, cam = (S.W / 2, 1300), (S.W / 2, 870), (S.W / 2, 420)
    t_click = dur * 0.62
    q = ease_io(seg(lt, 0.5, t_click)) * (1 - ease_out(seg(lt, t_click, t_click + 0.25)))
    draw_batt(img, *bat, 260)
    draw_cap(img, *cap, 200, glow=0.9 * q)
    fxy = camera_icon(img, *cam, 300)
    if not v:
        p1 = [(bat[0] + 150, bat[1]), (cap[0] - 90, bat[1])]
        p2 = [(cap[0] + 90, cap[1]), (cam[0] - 170, cap[1])]
    else:
        p1 = [(bat[0], bat[1] - 70), (bat[0], cap[1] + 170)]
        p2 = [(cap[0], cap[1] - 150), (cam[0], cam[1] + 110)]
    wire(img, p1, 0.6, 3); wire(img, p2, 0.6, 3)
    if lt < t_click:
        flow(img, p1, lt, 3, 0.08, WARM, 1, 6)                   # slow charge
    else:
        flow(img, p2, lt, 10, 1.8, WARM, 1 - seg(lt, t_click + 0.2, t_click + 0.6), 9)   # instant dump
    flash_burst(img, fxy, seg(lt, t_click + 0.05, t_click + 0.8), 300)
    mb = (cap[0] + 150, cap[1] - 120, cap[0] + 190, cap[1] + 120) if not v else (cap[0] + 170, cap[1] - 120, cap[0] + 210, cap[1] + 120)
    meter(img, mb, q, 1.0, WARM)
    lx = (cam[0], cam[1] + 220) if not v else (cam[0] + 330, cam[1])
    label(img, lx, "ហ្វ្លាស", "Flash", lt, 0.4, 40)
    finish(img)


def _wave(t, smooth, x0, x1, y, amp, n=160):
    pts = []
    for i in range(n + 1):
        u = i / n
        bump = abs(math.sin(u * 6 * math.pi + t * 2)) * 2 - 1           # rectified, bumpy
        val = (1 - smooth) * bump + smooth * 0.82 + smooth * 0.06 * math.sin(u * 12 * math.pi + t * 2)
        pts.append((x0 + (x1 - x0) * u, y - amp * val))
    return pts


def scene_uses(img, lt, dur):
    v = vert()
    if not v:
        c1, c2, cw, ch = (S.W / 2 - 430, 450), (S.W / 2 + 430, 450), 760, 520
    else:
        c1, c2, cw, ch = (S.W / 2, 600), (S.W / 2, 1180), 900, 500
    t2 = dur * 0.5
    for (cx, cy), t0, kh, en in ((c1, 0.1, "ធ្វើឲ្យភ្លើងរលូន", "Smoothing"), (c2, t2, "កំណត់ពេល", "Timer")):
        a = ease_out(seg(lt, t0, t0 + 0.6))
        glass(img, (cx - cw / 2, cy - ch / 2 + 30 * (1 - a), cx + cw / 2, cy + ch / 2 + 30 * (1 - a)), a, 34)
        if a > 0:
            label(img, (cx, cy + ch / 2 - 70), kh, en, lt, t0 + 0.2, 40)
    # card 1: bumpy supply -> smooth after the capacitor
    a1 = ease_out(seg(lt, 0.3, 0.9))
    if a1 > 0:
        sm = ease_io(seg(lt, 1.6, dur * 0.4))
        pts = _wave(lt, sm, c1[0] - cw / 2 + 60, c1[0] + cw / 2 - 60, c1[1] - 20, 110)
        col = tuple(int(a + (b - a) * sm) for a, b in zip(RED, CYAN))
        lay = light_layer(img)
        ImageDraw.Draw(lay).line(pts, fill=col + (int(255 * a1),), width=6, joint="curve")
        img.alpha_composite(lay)
        bloom(img, lay, 10, 0.7)
    # card 2: a blinking light timed by the capacitor filling and emptying
    a2 = ease_out(seg(lt, t2 + 0.3, t2 + 0.9))
    if a2 > 0:
        ph = ((lt - t2) % 1.6) / 1.6
        q = ph / 0.8 if ph < 0.8 else 1 - (ph - 0.8) / 0.2 if ph < 1.0 else 0.0
        draw_cap(img, c2[0] - 140, c2[1] - 60, 130, a2, legs=False, glow=0.6 * q)
        meter(img, (c2[0] - 40, c2[1] - 160, c2[0] - 10, c2[1] + 40), q, a2, CYAN, text=False)
        led(img, c2[0] + 170, c2[1] - 60, 46, 1.0 if 0.8 <= ph < 1.0 else 0.05, a2)
    finish(img)


# ================================================================ 13-14 Tinkercad experiment (kit Fig 7)
def _exp_geo():
    if not vert():
        fw, fh = fit("Figure-7", h=740)
        return dict(fig=(150 + fw / 2, 480, fw, fh), box=(760, 190, 1790, 790))
    fw, fh = fit("Figure-7", h=600)
    return dict(fig=(S.W / 2, 500, fw, fh), box=(70, 860, S.W - 70, 1430))


def _circuit(img, lt, on, level, q, a=1.0):
    """Schematic: 9V, switch, 1kΩ, LED with the 1000µF capacitor across it. on 0/1, LED level, cap charge q."""
    x0, y0, x1, y1 = _exp_geo()["box"]
    glass(img, (x0, y0, x1, y1), a, 34)
    m = 90
    X0, Y0, X1, Y1 = x0 + m + 40, y0 + m + 20, x1 - m, y1 - m - 20
    xc = X1 - (X1 - X0) * 0.34                       # capacitor branch
    ink = light_layer(img)
    d = ImageDraw.Draw(ink)
    col = (205, 216, 240, int(230 * a))
    sw_x = X0 + (X1 - X0) * 0.18
    rx = X0 + (X1 - X0) * 0.42
    ym = (Y0 + Y1) / 2
    # wires
    d.line((X0, ym - 50, X0, Y0, sw_x - 40, Y0), fill=col, width=5)
    d.line((sw_x + 40, Y0, rx - 70, Y0), fill=col, width=5)
    d.line((rx + 70, Y0, X1, Y0, X1, ym - 46), fill=col, width=5)
    d.line((X1, ym + 46, X1, Y1, X0, Y1, X0, ym + 50), fill=col, width=5)
    d.line((xc, Y0, xc, ym - 18), fill=col, width=5)
    d.line((xc, ym + 18, xc, Y1), fill=col, width=5)
    # battery symbol + label
    d.line((X0 - 40, ym - 14, X0 + 40, ym - 14), fill=(235, 240, 255, int(255 * a)), width=6)
    d.line((X0 - 22, ym + 14, X0 + 22, ym + 14), fill=(235, 240, 255, int(255 * a)), width=10)
    # switch
    ang = math.radians(-35 * (1 - on))
    d.ellipse((sw_x - 46, Y0 - 6, sw_x - 34, Y0 + 6), fill=col)
    d.line((sw_x - 40, Y0, sw_x - 40 + 84 * math.cos(ang), Y0 + 84 * math.sin(ang)), fill=(255, 255, 255, int(255 * a)), width=6)
    sw_lbl = ("បើក · ON", GREEN) if on > 0.5 else ("បិទ · OFF", RED)
    # resistor zigzag
    zz = [(rx - 70, Y0)] + [(rx - 55 + 110 * i / 7, Y0 + (-18 if i % 2 else 18)) for i in range(8)] + [(rx + 70, Y0)]
    d.line(zz, fill=(255, 214, 140, int(255 * a)), width=5, joint="curve")
    # capacitor symbol (two plates) + label + small charge bar
    d.line((xc - 46, ym - 18, xc + 46, ym - 18), fill=(235, 240, 255, int(255 * a)), width=7)
    d.line((xc - 46, ym + 18, xc + 46, ym + 18), fill=(235, 240, 255, int(255 * a)), width=7)
    img.alpha_composite(ink)
    draw_text(img, (X0 - 60, ym), "9V", numfont(34), WHITE, a, anchor="rm")
    draw_text(img, (sw_x, Y0 - 60), sw_lbl[0], font(32), sw_lbl[1], a, anchor="mm")
    draw_text(img, (rx, Y0 - 50), "1kΩ", numfont(32), WHITE, a, anchor="mm")
    draw_text(img, (xc - 70, ym), "1000µF", numfont(30), WHITE, a, anchor="rm")
    meter(img, (xc + 66, ym - 70, xc + 90, ym + 70), q, a, CYAN, text=False)
    # LED
    led(img, X1, ym, 40, level, a)
    draw_text(img, (X1 + 60, ym), "LED", numfont(30), WHITE, a, anchor="lm")
    loop = [(X0, ym - 50), (X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, ym + 50)]
    small = [(xc, ym - 18), (xc, Y0), (X1, Y0), (X1, Y1), (xc, Y1), (xc, ym + 18)]
    return loop, small


def scene_experiment(img, lt, dur):
    g = _exp_geo()
    fx, fy, fw, fh = g["fig"]
    show(img, "Figure-7", fx, fy, fw, fh, lt, 0.1)
    a = ease_out(seg(lt, 0.6, 1.3))
    on = 1.0 if lt > dur * 0.45 else 0.0
    q = charge_level(lt, dur * 0.45, 0.6)
    loop, _ = _circuit(img, lt, on, q, q, a)
    if on:
        flow(img, loop, lt, 10, 0.25, CYAN, a, 6)
    finish(img)


def led_fade(lt, t_off, tau):
    return 1.0 if lt < t_off else math.exp(-(lt - t_off) / tau)


def scene_fade(img, lt, dur):
    g = _exp_geo()
    fx, fy, fw, fh = g["fig"]
    show(img, "Figure-7", fx, fy, fw, fh, 10.0, 0.0, a=0.55)
    t_off = 0.8
    lv = led_fade(lt, t_off, dur * 0.22)
    loop, small = _circuit(img, lt, 1.0 if lt < t_off else 0.0, lv, lv)
    if lt < t_off:
        flow(img, loop, lt, 10, 0.25, CYAN, 1, 6)
    else:
        flow(img, small, lt, 6, 0.3 * lv + 0.02, CYAN, lv, 6)   # the capacitor feeds the LED, slower and slower
    finish(img)


# ================================================================ 15 recap + end card
def scene_recap(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        top = 170 if not v else 330
        T.title(img, "សរុប", "Recap", S.W / 2, top, lt, 0.0, 80)
        x = 560 if not v else 110
        per = max(0.5, (t_end - 0.6) / len(RECAP))
        for i, line in enumerate(RECAP):
            t0 = 0.4 + i * per
            k = ease_out(seg(lt, t0, t0 + 0.5))
            if k <= 0:
                continue
            y = (380 if not v else 640) + i * (120 if not v else 180)
            glass(img, (x - 50, y - 46, S.W - x + 50, y + 46), k * a * 0.8, 46)
            check(img, x, y, seg(lt, t0, t0 + 0.6) * a, 24)
            draw_text(img, (x + 60 + (1 - k) * 30, y), line, font(50 if not v else 46), WHITE, k * a, anchor="lm")
    if lt > t_end:
        sub = T.background(lt)
        R.scene_endcard(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))
    finish(img)


SCENES = {"hook": scene_hook, "hook_q": scene_hook_q, "title": scene_title, "what": scene_what,
          "vs_battery": scene_vs_battery, "bucket": scene_bucket, "fill_dump": scene_fill_dump, "inside": scene_inside,
          "charge": scene_charge, "field": scene_field, "full": scene_full, "flash": scene_flash, "uses": scene_uses,
          "experiment": scene_experiment, "fade": scene_fade, "recap": scene_recap}
