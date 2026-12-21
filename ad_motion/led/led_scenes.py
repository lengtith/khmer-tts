"""LED explainer scenes. fn(img, lt, dur); every scene lays itself out from S.W / S.H (16:9 and 9:16).

Kit figures (https://kit.seksaatech.com/ → LED) are shown whole on white plates, never cropped.
Every LED is the user's picture (resistor/assets/led.png) via res_scenes.draw_led.
Parts, wires and plates come from resistor/res_scenes.py (imported as R).
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import (GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back,  # noqa: E402
                   clamp01, paste_alpha, draw_text, glow_text, add_glow, lerp, mix)
from science import _stroke  # noqa: E402
import res_scenes as R  # noqa: E402
from res_scenes import vert, numfont, finish, ring  # noqa: E402

KIT = D / "assets" / "kit"
KIT_USED = ["LED-icon", "Figure-24", "Figure-25", "Figure-26-(A)", "Figure-26-LED-Color", "Figure-27"]
RED = (255, 60, 50)
GREEN = (70, 220, 120)
BLUE_LIGHT = (70, 120, 255)
YELLOW = (255, 220, 60)

HOOK = [("ឆ្នាំងសាក", "Charger"), ("ផ្លាកសញ្ញា", "Sign"), ("ភ្លើងហ្វ្រាំង", "Brake light"), ("ទូរទស្សន៍", "TV")]
PARTS = ["សំបកជ័រថ្លា", "បន្ទះឈីប", "ខ្សែតូចល្អិត", "ជើងអាណូត"]
WHY = [("ប្រើបានយូរ", "Long life"), ("រឹងមាំ", "Tough"), ("សន្សំថាមពល", "Saves energy")]
RECAP = ["LED បញ្ចេញពន្លឺ", "ចរន្តហូរតែមួយទិស", "ជើងវែង → បូក (+)", "ប្រើរេស៊ីស្ទ័រជានិច្ច"]
ON_SCREEN = ([k for k, _ in HOOK] + [e for _, e in HOOK] + PARTS + [k for k, _ in WHY] + [e for _, e in WHY] + RECAP + [
    "អំពូល LED", "Light-Emitting Diode", "ឌីយ៉ូតបញ្ចេញពន្លឺ", "សិក្សាថិច", "សរុប", "Recap", "?",
    "អាណូត", "កាតូត", "Anode", "Cathode", "ជើងវែង", "ជើងខ្លី", "ចន្លោះទំនេរ (Hole)", "អេឡិចត្រុង", "ភូតុង", "ភូតុង = ពន្លឺ", "Photon = particle of light", "ថាមពលខ្ពស់", "ថាមពលទាប", "p", "n", "ពន្លឺ", "កំដៅ",
    "ក្រហម · ថាមពលតិច", "ខៀវ · ថាមពលច្រើន",
    "LED ខៀវ", "ស្រទាប់លឿង", "ពន្លឺស", "ផ្នែកសំប៉ែត", "= កាតូត", "+", "=", "−"])
OWN_KEYWORDS = {"title", "photon", "why", "recap", "endcard"}


# ---------------------------------------------------------------- kit figures (whole, on plates)
def _kn(name):
    return str(KIT / name)          # R.kit_src does KIT_resistor / f"{name}.png"; an absolute path wins


def kit(name):
    return R.kit_src(_kn(name))


def plate(name, w, h):
    return R.kit_plate(_kn(name), int(w), int(h))


def fit(name, w=None, h=None, pad=18):
    """Plate size for the figure at width w or height h (keeps the figure's aspect, so no empty band)."""
    im = kit(name)
    if w is not None:
        return int(w), int((w - 2 * pad) * im.height / im.width + 2 * pad)
    return int((h - 2 * pad) * im.width / im.height + 2 * pad), int(h)


def show(img, name, cx, cy, w, h, lt, delay=0.0):
    R.show_plate(img, _kn(name), cx, cy, int(w), int(h), lt, delay)


def fig_xy(name, cx, cy, w, h, fx, fy):
    px, py = R.plate_map(_kn(name), int(w), int(h))(fx, fy)
    return cx - int(w) / 2 + px, cy - int(h) / 2 + py


# ---------------------------------------------------------------- small parts
def draw_cell(img, cx, cy, w, h, plus_left=True, squash=1.0, alpha=1.0):
    """Battery with its + cap on the left or right; squash (0..1) narrows it for the flip animation."""
    w2 = max(6.0, w * squash)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w2 / 2, cy - h / 2, cx + w2 / 2, cy + h / 2), radius=h * 0.25, fill=(32, 36, 44, 255),
                        outline=(120, 130, 150, 255), width=3)
    s = -1 if plus_left else 1
    cap = (cx + s * w2 * 0.18, cy - h / 2, cx + s * w2 / 2, cy + h / 2)
    d.rounded_rectangle((min(cap[0], cap[2]), cap[1], max(cap[0], cap[2]), cap[3]), radius=h * 0.25, fill=GOLD + (255,))
    if squash > 0.5:
        d.text((cx + s * w2 * 0.34, cy), "+", font=numfont(h * 0.55), fill=INK, anchor="mm")
        d.text((cx - s * w2 * 0.3, cy), "−", font=numfont(h * 0.55), fill=WHITE, anchor="mm")
        d.text((cx - s * w2 * 0.02, cy), "5V", font=numfont(h * 0.4), fill=WHITE, anchor="mm")
    paste_alpha(img, lay, (0, 0), alpha)


def check_mark(img, xy, t, r=40):
    if t <= 0:
        return
    x, y = xy
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=GREEN + (int(255 * clamp01(t / 0.3)),))
    _stroke(d, [(x - r * .48, y), (x - r * .13, y + r * .38), (x + r * .52, y - r * .35)], t / 0.4, INK + (255,), int(r * .22))


def cross_mark(img, xy, t, r=40):
    if t <= 0:
        return
    x, y = xy
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, y - r, x + r, y + r), fill=RED + (int(255 * clamp01(t / 0.3)),))
    k = clamp01(t / 0.4)
    q = r * 0.42
    d.line((x - q, y - q, x - q + 2 * q * k, y - q + 2 * q * k), fill=WHITE + (255,), width=int(r * .22))
    if k >= 1:
        d.line((x + q, y - q, x - q, y + q), fill=WHITE + (255,), width=int(r * .22))


# ---------------------------------------------------------------- 00/01 hook: LEDs everywhere
def _icon(i, s, lt):
    """Charger / sign / brake light / TV, each with its LEDs lit. Returns (layer, [(x, y, colour), ...] lights)."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lights = []
    if i == 0:      # charger brick with prongs and an indicator LED
        d.rectangle((s * .4, s * .1, s * .46, s * .28), fill=(190, 195, 205, 255))
        d.rectangle((s * .54, s * .1, s * .6, s * .28), fill=(190, 195, 205, 255))
        d.rounded_rectangle((s * .22, s * .26, s * .78, s * .78), radius=s * .08, fill=(235, 238, 244, 255))
        d.line((s * .5, s * .78, s * .5, s * .95), fill=(235, 238, 244, 255), width=int(s * .05))
        lights.append((s * .5, s * .62, GREEN, s * .045))
    elif i == 1:    # shop sign framed with LEDs, chasing
        d.rounded_rectangle((s * .06, s * .24, s * .94, s * .76), radius=s * .06, fill=(20, 24, 40, 255),
                            outline=(90, 100, 130, 255), width=4)
        d.text((s * .5, s * .5), "OPEN", font=numfont(s * .2), fill=(255, 90, 120), anchor="mm")
        n = 14
        for j in range(n):
            u = j / n
            x, y = R.rect_point((s * .12, s * .3, s * .88, s * .7), u)
            on = (j + int(lt * 8)) % 3 == 0
            lights.append((x, y, (255, 200, 60) if on else (90, 70, 30), s * .025))
    elif i == 2:    # car rear with brake lights
        d.rounded_rectangle((s * .1, s * .3, s * .9, s * .78), radius=s * .1, fill=(200, 40, 45, 255))
        d.rounded_rectangle((s * .22, s * .14, s * .78, s * .36), radius=s * .08, fill=(170, 30, 35, 255))
        d.rounded_rectangle((s * .26, s * .18, s * .74, s * .33), radius=s * .05, fill=(40, 60, 90, 255))
        d.rectangle((s * .34, s * .55, s * .66, s * .66), fill=(235, 235, 235, 255))
        for x in (s * .2, s * .8):
            d.rounded_rectangle((x - s * .08, s * .42, x + s * .08, s * .5), radius=6, fill=(255, 70, 60, 255))
            lights.append((x, s * .46, RED, s * .05))
        d.rectangle((s * .16, s * .78, s * .3, s * .88), fill=(30, 30, 34, 255))
        d.rectangle((s * .7, s * .78, s * .84, s * .88), fill=(30, 30, 34, 255))
    else:           # TV with an LED-lit picture
        d.rounded_rectangle((s * .06, s * .16, s * .94, s * .74), radius=s * .04, fill=(20, 22, 30, 255))
        scr = (int(s * .1), int(s * .2), int(s * .9), int(s * .7))
        g = Image.new("RGBA", (scr[2] - scr[0], scr[3] - scr[1]))
        gd = ImageDraw.Draw(g)
        for x in range(g.width):
            hue = (x / g.width + lt * 0.15) % 1.0
            c = tuple(int(255 * (0.5 + 0.5 * math.cos(2 * math.pi * (hue - o)))) for o in (0, 1 / 3, 2 / 3))
            gd.line((x, 0, x, g.height), fill=c + (255,))
        im.alpha_composite(g, scr[:2])
        d.rectangle((s * .46, s * .74, s * .54, s * .84), fill=(60, 64, 76, 255))
        d.rectangle((s * .3, s * .84, s * .7, s * .88), fill=(60, 64, 76, 255))
        lights.append((s * .5, s * .45, (200, 220, 255), s * .3))
    return im, lights


def _hook_slots():
    if not vert():
        return [(S.W / 2 + (i - 1.5) * 400, 440) for i in range(4)], 300
    return [(300 + (i % 2) * 480, 560 + (i // 2) * 520) for i in range(4)], 340


def _draw_icon(img, i, cx, cy, s, a, lt, label=True):
    if a <= 0:
        return
    ic, lights = _icon(i, int(s), lt)
    ox, oy = cx - ic.width / 2, cy - ic.height / 2
    for (x, y, col, r) in lights:
        add_glow(img, (ox + x, oy + y), int(max(40, r * 4)), col, 0.55 * a)
    paste_alpha(img, ic, (ox, oy), a)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (x, y, col, r) in lights:
        if r < s * .1:
            d.ellipse((ox + x - r, oy + y - r, ox + x + r, oy + y + r), fill=col + (255,))
    paste_alpha(img, lay, (0, 0), a)
    if label:
        kh, en = HOOK[i]
        draw_text(img, (cx, cy + s * 0.62), kh, font(int(s * 0.15)), WHITE, a, anchor="mm")
        draw_text(img, (cx, cy + s * 0.78), en, font(int(s * 0.1), "Medium"), GOLD_HI, a, anchor="mm")


def scene_hook(img, lt, dur):
    slots, s = _hook_slots()
    for i, (cx, cy) in enumerate(slots):
        t = lt - (0.3 + i * min(1.2, dur * 0.17))
        k = ease_out_back(clamp01(t / 0.5))
        _draw_icon(img, i, cx, cy + (1 - k) * 40, s * (0.85 + 0.15 * k), clamp01(t / 0.3), lt)
    finish(img)


def _hero():
    return (S.W / 2, 700, 150) if not vert() else (S.W / 2, 1150, 190)      # leg tips x, y, dome width


def scene_hook_q(img, lt, dur):
    slots, s = _hook_slots()
    k = ease(clamp01(lt / 0.8))
    hx, hy, hs = _hero()
    for i, (cx, cy) in enumerate(slots):
        _draw_icon(img, i, lerp(cx, hx, k), lerp(cy, hy - hs * 2, k), s * (1 - 0.7 * k), 1 - k, lt, label=k < 0.3)
    a = clamp01((lt - 0.5) / 0.5)
    level = 0.8 + 0.15 * math.sin(lt * 3)
    dx, dy = R.draw_led(img, hx, hy + (1 - ease_out(a)) * 60, hs, level * a, alpha=a)
    qa = clamp01((lt - 0.9) / 0.4)
    qk = ease_out_back(clamp01((lt - 0.9) / 0.6))
    qx = hx + (hs * 1.6 if not vert() else hs * 1.3)
    glow_text(img, (qx, dy - hs * 0.9), "?", font(int(200 * max(qk, 0.01))), GOLD_HI, GOLD, qa, blur=18)
    finish(img)


# ---------------------------------------------------------------- 02 title
def scene_title(img, lt, dur):
    a = clamp01(lt / 0.6)
    v = vert()
    cx = S.W / 2
    cy = 330 if not v else 640
    ih = 500 if not v else 620
    add_glow(img, (cx, cy), int(ih * 0.9), RED, 0.4 * a)
    ic = kit("LED-icon")
    ic = ic.crop(ic.getchannel("A").getbbox())        # trims only the empty transparent margin
    k = ease_out(clamp01(lt / 1.0))
    icon = ic.resize((int(ic.width * ih / ic.height), ih), Image.LANCZOS)
    paste_alpha(img, icon, (cx - icon.width / 2, cy - ih / 2 + (1 - k) * 60), a)
    ty = cy + ih / 2 + (95 if not v else 140)
    kt = clamp01((lt - 0.5) / 0.6)
    glow_text(img, (cx, ty), "អំពូល LED", font(116 if not v else 130), WHITE, GOLD, kt, blur=16)
    draw_text(img, (cx, ty + (100 if not v else 125)), "Light-Emitting Diode", font(52, "Medium"), GOLD_HI,
              clamp01((lt - 0.9) / 0.5), anchor="mm")
    draw_text(img, (cx, ty + (170 if not v else 205)), "ឌីយ៉ូតបញ្ចេញពន្លឺ", font(46), SOFT,
              clamp01((lt - 1.3) / 0.5), anchor="mm")
    badge = S.logo_badge(110)
    bx, by = (S.W - 170, 50) if not v else (S.W - 160, 170)
    paste_alpha(img, badge, (bx, by), clamp01((lt - 1.2) / 0.5))
    draw_text(img, (bx - 20, by + 55), "សិក្សាថិច", font(40), WHITE, clamp01((lt - 1.3) / 0.5), anchor="rm")
    if 0.8 < lt < 2.6:
        add_glow(img, (lerp(-300, S.W + 300, ease((lt - 0.8) / 1.8)), ty), 300, GOLD_HI, 0.25)
    finish(img)


# ---------------------------------------------------------------- 03 what: figure 24 + a lit circuit
def _circuit(img, box, lt, level, alpha=1.0, led_s=70, res_l=150, n=18, plus_left=True, squash=1.0, flow=True):
    """Battery (bottom) → resistor (top left) → LED (top right). Electrons leave − and go round counter-clockwise."""
    x0, y0, x1, y1 = box
    rx, lx = x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.72
    gaps = [R.res_gap(rx, y0, res_l), R.led_gap(lx, y0, led_s)]
    R.draw_loop(img, box, -0.1 * lt, n=n if flow else 0, alpha=alpha, gaps=gaps)
    bw = (x1 - x0) * 0.4
    draw_cell(img, (x0 + x1) / 2, y1, bw, bw * 0.34, plus_left, squash, alpha)
    R.draw_resistor(img, rx, y0, res_l, alpha=alpha)
    return R.draw_led(img, lx, y0, led_s, level, alpha=alpha)


def scene_what(img, lt, dur):
    if not vert():
        w, h = fit("Figure-24", w=820)
        show(img, "Figure-24", 540, 460, w, h, lt, 0.1)
        _circuit(img, (1140, 360, 1720, 740), lt, 0.9 * clamp01((lt - 0.9) / 0.6), alpha=clamp01((lt - 0.5) / 0.5))
    else:
        w, h = fit("Figure-24", w=960)
        show(img, "Figure-24", S.W / 2, 450, w, h, lt, 0.1)
        _circuit(img, (200, 930, 880, 1370), lt, 0.9 * clamp01((lt - 0.9) / 0.6), alpha=clamp01((lt - 0.5) / 0.5),
                 led_s=80, res_l=170)
    finish(img)


# ---------------------------------------------------------------- 04 one-way door
def _diode(d, cx, cy, s, col):
    d.polygon([(cx - s / 2, cy - s / 2), (cx - s / 2, cy + s / 2), (cx + s / 2, cy)], fill=col + (255,))
    d.line((cx + s / 2, cy - s / 2, cx + s / 2, cy + s / 2), fill=col + (255,), width=max(6, int(s * 0.1)))


def _oneway_rows():
    if not vert():
        return [(380, True), (680, False)], (160, S.W - 160), 150
    return [(620, True), (1120, False)], (80, S.W - 80), 150


def scene_oneway(img, lt, dur):
    rows, (xa, xb), s = _oneway_rows()
    cx = S.W / 2
    for j, (y, ok) in enumerate(rows):
        a = clamp01((lt - 0.2 - j * dur * 0.3) / 0.5)
        if a <= 0:
            continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.line((xa, y, cx - s / 2, y), fill=R.WIRE + (255,), width=10)
        d.line((cx + s / 2, y, xb, y), fill=R.WIRE + (255,), width=10)
        _diode(d, cx, y, s, GOLD if ok else (150, 160, 180))
        paste_alpha(img, lay, (0, 0), a)
        dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(dots)
        t = lt - 0.2 - j * dur * 0.3
        n = 9
        if ok:          # the way the arrow points: straight through
            span = xb - xa
            for i in range(n):
                x = xa + ((i / n) * span + t * 260) % span
                dd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=ELECTRON + (255,))
        else:           # against the arrow: they pile up at the bar and stop
            wall = cx + s / 2 + 18
            for i in range(n):
                x = max(wall + i * 30, xb - t * 260 + i * 70)
                if x > xb:
                    continue
                dd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=ELECTRON + (255,))
        paste_alpha(img, dots.filter(ImageFilter.GaussianBlur(6)), (0, 0), a)
        paste_alpha(img, dots, (0, 0), a)
        mark_xy = (cx, y - s / 2 - 70)
        (check_mark if ok else cross_mark)(img, mark_xy, t - 0.8, 44)
    finish(img)


# ---------------------------------------------------------------- 05 legs: long = anode (+), short = cathode (−)
LEG_X = 0.22        # leg centres sit ±0.22 × dome-width from the centre (measured from led.png)
LONG = 0.55         # the anode leg is drawn this much (× dome-width) longer


def leg_tips(cx, cy, s):
    """Anode (left, long) and cathode (right, short) tip positions when the cathode tip is at (·, cy)."""
    return (cx - LEG_X * s, cy + LONG * s), (cx + LEG_X * s, cy)


def _long_leg(img, cx, cy, s, alpha):
    """Lengthen the left leg using the picture's own leg pixels (the picture itself stays whole)."""
    sp = R.led_sprite(s, 0, 0.6, False)
    x = sp.width / 2 - LEG_X * s
    seg = sp.crop((int(x - 0.07 * s), int(sp.height - 0.5 * s), int(x + 0.07 * s), sp.height))
    seg = seg.resize((seg.width, int(LONG * s) + 2), Image.BICUBIC)
    paste_alpha(img, seg, (cx - sp.width / 2 + int(x - 0.07 * s), cy - 1), alpha)


def _legs_geo():
    return (S.W / 2, 700, 210) if not vert() else (S.W / 2, 1080, 230)


def scene_legs(img, lt, dur):
    cx, cy, s = _legs_geo()
    a = clamp01(lt / 0.5)
    add_glow(img, (cx, cy - 2.1 * s), int(2.2 * s), RED, 0.25 * a)
    _long_leg(img, cx, cy, s, a)
    R.draw_led(img, cx, cy, s, 0.6, alpha=a)
    (ax, ay), (kx, ky) = leg_tips(cx, cy, s)
    v = vert()
    for j, (tx, ty, kh, en, sign, side, len_kh) in enumerate([
            (ax, ay, "អាណូត", "Anode", "+", -1, "ជើងវែង"), (kx, ky, "កាតូត", "Cathode", "−", 1, "ជើងខ្លី")]):
        t = lt - dur * (0.12 + 0.42 * j)
        k = clamp01(t / 0.5)
        if k <= 0:
            continue
        lx = tx + side * (380 if not v else 250)
        ly = ty - (180 if not v else 330) - j * (0 if not v else 40)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.line([(tx, ty - 0.25 * s), (lx - side * 150, ly)], fill=GOLD_HI + (255,), width=4)
        d.ellipse((tx - 9, ty - 0.25 * s - 9, tx + 9, ty - 0.25 * s + 9), fill=GOLD_HI + (255,))
        col = RED if sign == "+" else (40, 40, 48)
        d.ellipse((lx - side * 150 - 36, ly - 36, lx - side * 150 + 36, ly + 36), fill=col + (255,),
                  outline=WHITE + (255,), width=3)
        d.text((lx - side * 150, ly), sign, font=numfont(54), fill=WHITE, anchor="mm")
        paste_alpha(img, lay, (0, 0), k)
        anc = "lm" if side > 0 else "rm"
        tx2 = lx - side * 150 + side * 56
        draw_text(img, (tx2, ly - 26), kh, font(56), WHITE, k, anchor=anc)
        draw_text(img, (tx2, ly + 34), f"{en} · ", font(32, "Medium"), GOLD_HI, 0, anchor=anc)
        draw_text(img, (tx2, ly + 38), len_kh, font(38), GOLD_HI, k, anchor=anc)
        if j == 0:      # measure the long leg
            m = clamp01((t - 0.4) / 0.6)
            if m > 0:
                bx = ax - 0.18 * s
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                d = ImageDraw.Draw(lay)
                d.line((bx, ky, bx, ky + (ay - ky) * m), fill=GOLD + (255,), width=5)
                d.line((bx - 14, ky, bx + 14, ky), fill=GOLD + (255,), width=4)
                if m >= 1:
                    d.line((bx - 14, ay, bx + 14, ay), fill=GOLD + (255,), width=4)
                img.alpha_composite(lay)
    finish(img)


# ---------------------------------------------------------------- 06 polarity: backwards = dark, right way = light
def _pol_box():
    return (560, 330, 1360, 800) if not vert() else (150, 620, 930, 1260)


def polarity_flip(dur):
    t0 = max(1.6, dur * 0.42)
    return t0, t0 + 0.7


def polarity_state(lt, dur):
    """(forward?, LED level). Backwards until the battery has turned round, then the LED fades up."""
    _, t1 = polarity_flip(dur)
    if lt < t1:
        return False, 0
    return True, 0.95 * ease(clamp01((lt - t1) / 0.5))


def _pol_led():
    x0, y0, x1, y1 = _pol_box()
    return x0 + (x1 - x0) * 0.72, y0, (90 if not vert() else 96)


def led_wire_probes():
    """(point, wire expected?): the gap between the LED legs, and the wire just outside each leg (scene 06)."""
    cx, cy, s = _pol_led()
    cy += 4                  # the loop wire (8 px) is drawn inside the box edge: centre line 4 px in
    out = 0.45 * s + 40
    return [((cx, cy), False), ((cx + out, cy), True), ((cx - out, cy), True)]


def scene_polarity(img, lt, dur):
    box = _pol_box()
    t0, t1 = polarity_flip(dur)
    fwd, level = polarity_state(lt, dur)
    if lt < t0:
        squash, plus_left = 1.0, False
    elif lt < t1:
        u = (lt - t0) / (t1 - t0)
        squash, plus_left = abs(math.cos(math.pi * u)), u >= 0.5
    else:
        squash, plus_left = 1.0, True
    _, _, s = _pol_led()
    a = clamp01(lt / 0.4)
    led_xy = _circuit(img, box, lt - t1, level, alpha=a, led_s=s, res_l=(170 if not vert() else 180),
                      n=22, plus_left=plus_left, squash=squash, flow=fwd)
    x0, y0, x1, y1 = box
    mx = x1 + (110 if not vert() else -60)
    my = y0 - (150 if not vert() else 170)
    if lt < t0 + 0.2:
        cross_mark(img, (led_xy[0] + (170 if not vert() else 130), led_xy[1]), lt - 0.6, 46)
    if fwd:
        check_mark(img, (led_xy[0] + (170 if not vert() else 130), led_xy[1]), lt - t1 - 0.3, 46)
        ring(img, ((x0 + x1) / 2 - (x1 - x0) * 0.2 * 0.4, y1), lt, t1 + 0.1, 1.2)
    _ = mx, my
    finish(img)


# ---------------------------------------------------------------- 07 inside / 08 hole / 09 photon
HOLE = "ចន្លោះទំនេរ (Hole)"


def _sign(d, xy, sign, r=30):
    x, y = xy
    col = RED if sign == "+" else (40, 40, 48)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=WHITE + (255,), width=3)
    d.text((x, y), sign, font=numfont(r * 1.5), fill=WHITE, anchor="mm")


def junction(img, box, lt, alpha=1.0, n=7, bias=True):
    """p region (holes) | n region (electrons). Forward bias: + on p, − on n. Electrons from n cross the junction
    and fill holes just inside the p side; each filled hole gives off a photon."""
    x0, y0, x1, y1 = box
    xj = (x0 + x1) / 2
    xf = xj - 34                       # where the holes wait, near the junction on the p side
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, xj, y1), radius=18, fill=(120, 40, 60, 255))
    d.rounded_rectangle((xj, y0, x1, y1), radius=18, fill=(25, 70, 140, 255))
    d.rectangle((xj - 18, y0, xj + 18, y1), fill=(60, 50, 90, 255))
    for yy in range(int(y0) + 6, int(y1) - 6, 22):
        d.line((xj, yy, xj, yy + 11), fill=WHITE + (200,), width=3)
    d.text((x0 + 34, y0 + 30), "p", font=numfont(40), fill=WHITE, anchor="mm")
    d.text((x1 - 34, y0 + 30), "n", font=numfont(40), fill=WHITE, anchor="mm")
    if bias:
        _sign(d, (x0 + 40, y0 - 48), "+")
        _sign(d, (x1 - 40, y0 - 48), "−")
    paste_alpha(img, lay, (0, 0), alpha)
    photons = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd, dd = ImageDraw.Draw(photons), ImageDraw.Draw(dots)
    T = 2.6
    rng = np.random.default_rng(3)
    ys = rng.uniform(y0 + 60, y1 - 30, n)
    for i in range(n):
        p = ((lt + i * T / n) / T) % 1.0
        y = ys[i]
        if p < 0.6:
            q = ease(p / 0.6)
            ex, hx = lerp(x1 - 50, xf, q), lerp(x0 + 60, xf, min(1.0, q * 1.6))
            dd.ellipse((hx - 14, y - 14, hx + 14, y + 14), outline=WHITE + (255,), width=4)
            dd.ellipse((ex - 13, y - 13, ex + 13, y + 13), fill=ELECTRON + (255,))
            dd.line((ex - 6, y, ex + 6, y), fill=INK + (255,), width=3)
        else:           # hole filled: a flash and a photon wiggling up and out
            q = (p - 0.6) / 0.4
            if q < 0.25:
                add_glow(img, (xf, y), 90, YELLOW, 0.8 * (1 - q / 0.25) * alpha)
            top = y - q * (y - y0 + 160)
            pts = [(xf + 12 * math.sin((top + k * 6) * 0.12), top + k * 6) for k in range(16)]
            pd.line(pts, fill=YELLOW + (int(255 * (1 - q * 0.6)),), width=5)
            add_glow(img, pts[0], 34, YELLOW, 0.6 * (1 - q) * alpha)
    paste_alpha(img, dots, (0, 0), alpha)
    paste_alpha(img, photons, (0, 0), alpha)


def _inside_geo():
    if not vert():
        return dict(fig=(520, 470), fw=760, jbox=(1040, 360, 1760, 720), lab_y=780)
    return dict(fig=(S.W / 2, 450), fw=960, jbox=(110, 1000, 970, 1320), lab_y=1380)


def scene_inside(img, lt, dur):
    g = _inside_geo()
    w, h = fit("Figure-26-(A)", w=g["fw"])
    show(img, "Figure-26-(A)", g["fig"][0], g["fig"][1], w, h, lt, 0.1)
    a = clamp01((lt - 0.5) / 0.5)
    junction(img, g["jbox"], lt, a)
    x0, _, x1, _ = g["jbox"]
    xj = (x0 + x1) / 2
    draw_text(img, ((x0 + xj) / 2, g["lab_y"]), HOLE, font(40), WHITE, a, anchor="mm")
    draw_text(img, ((xj + x1) / 2, g["lab_y"]), "អេឡិចត្រុង", font(44), ELECTRON, a, anchor="mm")
    finish(img)


def scene_hole(img, lt, dur):
    """A hole = a place missing an electron: a grid of electrons with a few empty seats."""
    v = vert()
    x0, y0, x1, y1 = (360, 200, 1560, 760) if not v else (100, 420, 980, 1280)
    a = clamp01(lt / 0.4)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=(120, 40, 60, 235), outline=(200, 110, 130, 255), width=3)
    d.text((x0 + 40, y0 + 38), "p", font=numfont(48), fill=WHITE, anchor="mm")
    cols, rows = (9, 5) if not v else (6, 7)
    gx, gy = (x1 - x0) / (cols + 1), (y1 - y0) / (rows + 1)
    holes = {(2, 1), (6, 3), (4, 4)} if not v else {(1, 2), (4, 1), (3, 5)}
    r = 20
    centres = []
    for cx_ in range(cols):
        for cy_ in range(rows):
            x, y = x0 + gx * (cx_ + 1), y0 + gy * (cy_ + 1)
            if (cx_, cy_) in holes:
                centres.append((x, y))
                for k in range(12):             # dashed empty seat
                    a0 = k * 30
                    d.arc((x - r, y - r, x + r, y + r), a0, a0 + 16, fill=WHITE + (255,), width=4)
            else:
                d.ellipse((x - r * .7, y - r * .7, x + r * .7, y + r * .7), fill=ELECTRON + (255,))
                d.line((x - 7, y, x + 7, y), fill=INK + (255,), width=3)
    paste_alpha(img, lay, (0, 0), a)
    for j, c in enumerate(centres):
        t = lt - 0.6 - j * 0.35
        if t > 0:
            add_glow(img, c, 70, GOLD, 0.35 * clamp01(t / 0.4) * (0.75 + 0.25 * math.sin(lt * 5)))
        ring(img, c, lt, 0.6 + j * 0.35, 1.4)
    k = clamp01((lt - 0.8) / 0.5)
    hx, hy = max(centres, key=lambda c: c[1])          # point at the hole nearest the bottom edge
    lx, ly = hx, y1 + (70 if not v else 80)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line((hx, hy + r + 6, lx, ly - 40), fill=GOLD_HI + (255,), width=4)
    paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (lx, ly), HOLE, font(52), WHITE, k, anchor="mm")
    finish(img)


def _photon_geo():
    if not vert():
        return dict(x0=260, x1=1660, yu=300, yl=640, xs=(620, 960, 1300), lab_x=250)
    return dict(x0=80, x1=1000, yu=640, yl=1120, xs=(300, 540, 780), lab_x=80)


def scene_photon(img, lt, dur):
    """Energy levels: an electron drops from the higher level into a hole on the lower level and gives off a photon."""
    g = _photon_geo()
    v = vert()
    a = clamp01(lt / 0.5)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bh = 70
    d.rounded_rectangle((g["x0"], g["yu"] - bh / 2, g["x1"], g["yu"] + bh / 2), radius=16, fill=(30, 70, 130, 230))
    d.rounded_rectangle((g["x0"], g["yl"] - bh / 2, g["x1"], g["yl"] + bh / 2), radius=16, fill=(70, 50, 90, 230))
    # energy axis
    ax = g["x0"] - (40 if not v else -10)
    if not v:
        d.line((ax, g["yl"] + 60, ax, g["yu"] - 70), fill=SOFT + (255,), width=5)
        d.polygon([(ax - 14, g["yu"] - 62), (ax + 14, g["yu"] - 62), (ax, g["yu"] - 90)], fill=SOFT + (255,))
    paste_alpha(img, lay, (0, 0), a)
    ty_u, ty_l = g["yu"] - bh / 2 - 40, g["yl"] + bh / 2 + 40
    draw_text(img, (g["x0"] + 10, ty_u), "ថាមពលខ្ពស់", font(42), SOFT, a, anchor="lm")
    draw_text(img, (g["x0"] + 10, ty_l), "ថាមពលទាប", font(42), SOFT, a, anchor="lm")
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    T = 3.0
    for i, x in enumerate(g["xs"]):
        t = lt - 0.4 - i * 0.6
        if t < 0:
            continue
        p = (t / T) % 1.0
        fill_y = g["yl"]
        if p < 0.6:          # hole waits on the lower level
            dd.ellipse((x - 18, fill_y - 18, x + 18, fill_y + 18), outline=WHITE + (255,), width=4)
        if p < 0.35:
            ex, ey = x + 10 * math.sin(lt * 4 + i), g["yu"]
        elif p < 0.6:
            q = ease((p - 0.35) / 0.25)
            ex, ey = x, lerp(g["yu"], fill_y, q)
        else:
            ex, ey = x, fill_y
            q = (p - 0.6) / 0.4
            if q < 0.25:
                add_glow(img, (x, fill_y), 120, YELLOW, 0.9 * (1 - q / 0.25) * a)
            # photon: a wiggle flying up and to the right
            px, py = x + q * 260, fill_y - 40 - q * (fill_y - g["yu"] + 40)
            pts = [(px - k * 7, py + k * 7 + 10 * math.sin(k * 0.9 - lt * 12)) for k in range(14)]
            lay2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay2).line(pts, fill=YELLOW + (255,), width=6)
            paste_alpha(img, lay2, (0, 0), a * (1 - q * 0.5))
            add_glow(img, (px, py), 46, YELLOW, 0.7 * (1 - q) * a)
        dd.ellipse((ex - 17, ey - 17, ex + 17, ey + 17), fill=ELECTRON + (255,))
        dd.line((ex - 8, ey, ex + 8, ey), fill=INK + (255,), width=4)
    paste_alpha(img, dots.filter(ImageFilter.GaussianBlur(6)), (0, 0), a)
    paste_alpha(img, dots, (0, 0), a)
    k = clamp01((lt - dur * 0.45) / 0.5)
    py = g["yl"] + (200 if not v else 230)
    glow_text(img, (S.W / 2, py), "ភូតុង = ពន្លឺ", font(72 if not v else 66), WHITE, YELLOW, k, blur=14)
    draw_text(img, (S.W / 2, py + 75), "Photon = particle of light", font(36, "Medium"), GOLD_HI, k, anchor="mm")
    finish(img)


# ---------------------------------------------------------------- 09 colours / 10 white
def _wave(img, x0, x1, y, wl, col, lt, amp=46, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pts = [(x, y + amp * math.sin(2 * math.pi * (x - x0) / wl - lt * 5)) for x in range(int(x0), int(x1), 3)]
    ImageDraw.Draw(lay).line(pts, fill=col + (255,), width=8)
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(5)), (0, 0), alpha)
    paste_alpha(img, lay, (0, 0), alpha)


def _bar(img, x0, x1, y, frac, col, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y - 14, x1, y + 14), radius=14, fill=(20, 40, 70, 255))
    d.rounded_rectangle((x0, y - 14, x0 + max(28, (x1 - x0) * frac), y + 14), radius=14, fill=col + (255,))
    paste_alpha(img, lay, (0, 0), alpha)


def scene_colors(img, lt, dur):
    v = vert()
    if not v:
        w, h = fit("Figure-26-LED-Color", h=720)
        show(img, "Figure-26-LED-Color", 520, 480, w, h, lt, 0.1)
        xa, xb, rows = 1020, 1760, (360, 650)
    else:
        w, h = fit("Figure-26-LED-Color", w=820)
        show(img, "Figure-26-LED-Color", S.W / 2, 545, w, h, lt, 0.1)
        xa, xb, rows = 110, 970, (1090, 1340)
    for j, (wl, col, label, frac) in enumerate([(260, RED, "ក្រហម · ថាមពលតិច", 0.3), (95, BLUE_LIGHT, "ខៀវ · ថាមពលច្រើន", 0.92)]):
        t = lt - dur * (0.35 + 0.22 * j)
        a = clamp01(t / 0.5)
        if a <= 0:
            continue
        y = rows[j]
        draw_text(img, (xa, y - 80), label, font(46 if not v else 44), WHITE, a, anchor="lm")
        _wave(img, xa, xb, y, wl, col, lt, amp=36, alpha=a)
        _bar(img, xa, xb, y + 74, frac * ease(clamp01(t / 0.8)), col, a)
    finish(img)


def scene_white(img, lt, dur):
    v = vert()
    cy = 450 if not v else 820
    xs = [S.W / 2 - 600, S.W / 2, S.W / 2 + 600] if not v else [S.W / 2 - 220, S.W / 2 + 220, S.W / 2]
    r = 120 if not v else 100
    items = [(BLUE_LIGHT, "LED ខៀវ"), (YELLOW, "ស្រទាប់លឿង"), ((255, 255, 250), "ពន្លឺស")]
    ops = ["+", "="]
    for j, (col, lab) in enumerate(items):
        t = lt - dur * (0.1 + 0.26 * j)
        a = clamp01(t / 0.5)
        if a <= 0:
            continue
        k = ease_out_back(clamp01(t / 0.6))
        x = xs[j]
        y = cy if not v else cy + (0 if j < 2 else 430)
        add_glow(img, (x, y), int(r * (2.6 if j == 2 else 1.9)), col, (0.9 if j == 2 else 0.6) * a)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        rr = r * k
        ImageDraw.Draw(lay).ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (255,))
        paste_alpha(img, lay, (0, 0), a)
        draw_text(img, (x, y + r + 60), lab, font(48), WHITE, a, anchor="mm")
        if j < 2:
            ot = clamp01((lt - dur * (0.1 + 0.26 * (j + 1)) + 0.3) / 0.3)
            if not v:
                ox, oy = (xs[j] + xs[j + 1]) / 2, cy
            else:
                ox, oy = ((xs[0] + xs[1]) / 2, cy) if j == 0 else (S.W / 2, cy + 250)
            draw_text(img, (ox, oy), ops[j], numfont(90), GOLD_HI, ot, anchor="mm")
    finish(img)


# ---------------------------------------------------------------- 11 parts (photo) / 12 flat spot
PARTS_XY = [(220, 75), (265, 258), (318, 240), (350, 262)]      # Figure 25 px: casing, die, bond wire, anode


def scene_parts(img, lt, dur):
    v = vert()
    cx, cy = (S.W / 2, 470) if not v else (S.W / 2, 640)
    w, h = fit("Figure-25", w=1240 if not v else 1000)
    show(img, "Figure-25", cx, cy, w, h, lt, 0.1)
    ly = cy + h / 2 + (70 if not v else 90)
    for i, (fx, fy) in enumerate(PARTS_XY):
        t0 = dur * (0.22 + 0.19 * i)
        t1 = dur * (0.22 + 0.19 * (i + 1)) if i < 3 else dur + 1
        ring(img, fig_xy("Figure-25", cx, cy, w, h, fx, fy), lt, t0, 1.5)
        a = clamp01((lt - t0) / 0.3) * clamp01((t1 - lt) / 0.25)
        if a > 0:
            glow_text(img, (cx, ly), PARTS[i], font(64), WHITE, GOLD, a, blur=12, strength=0.5)
    finish(img)


def _top_view(img, cx, cy, r, lt, t_hi, alpha=1.0):
    """The LED seen from above: round rim with one flat edge (the cathode side)."""
    s = int(r * 2 + 40)
    m = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(m)
    md.ellipse((20, 20, s - 20, s - 20), fill=255)
    md.rectangle((20 + r * 1.8, 0, s, s), fill=0)
    col = Image.new("RGBA", (s, s), (205, 45, 45, 255))
    ImageDraw.Draw(col).ellipse((20 + r * .3, 20 + r * .3, s - 20 - r * .3, s - 20 - r * .3), fill=(240, 90, 80, 255))
    col.putalpha(m)
    paste_alpha(img, col, (cx - s / 2, cy - s / 2), alpha)
    k = clamp01((lt - t_hi) / 0.4)
    if k > 0:
        fx = cx - r + r * 1.8
        hh = math.sqrt(max(0.0, r * r - (fx - cx) ** 2))
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).line((fx, cy - hh, fx, cy + hh), fill=GOLD_HI + (255,), width=10)
        add_glow(img, (fx, cy), int(hh * 1.4), GOLD, 0.4 * k * alpha)
        paste_alpha(img, lay, (0, 0), k * alpha)
        return fx, hh, k
    return cx - r + r * 1.8, 0, 0


FLAT_XY = [(236, 125), (205, 170)]      # Figure 27 px: flat spot on the rim, cathode leg


def scene_flat(img, lt, dur):
    v = vert()
    if not v:
        w, h = fit("Figure-27", h=740)
        fc = (560, 480)
        tv = (1300, 420, 190)
    else:
        w, h = fit("Figure-27", h=720)
        fc = (S.W / 2, 560)
        tv = (S.W / 2 - 120, 1190, 150)
    show(img, "Figure-27", fc[0], fc[1], w, h, lt, 0.1)
    for j, (fx, fy) in enumerate(FLAT_XY):
        ring(img, fig_xy("Figure-27", fc[0], fc[1], w, h, fx, fy), lt, dur * (0.3 + 0.35 * j), 1.6)
    a = clamp01((lt - 0.4) / 0.5)
    x, y, r = tv
    fx, hh, k = _top_view(img, x, y, r, lt, dur * 0.3, a)
    if k > 0:
        tx = fx + 50
        draw_text(img, (tx, y - 40), "ផ្នែកសំប៉ែត", font(54 if not v else 46), WHITE, k, anchor="lm")
        draw_text(img, (tx, y + 30), "= កាតូត", font(54 if not v else 46), GOLD_HI, clamp01((lt - dur * 0.6) / 0.4),
                  anchor="lm")
        if not v:
            draw_text(img, (tx, y + 90), "Cathode (−)", numfont(34), SOFT, clamp01((lt - dur * 0.6) / 0.4), anchor="lm")
    finish(img)


# ---------------------------------------------------------------- 13 why LEDs
def _why_icon(i, s, lt):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    if i == 0:          # hourglass
        d.line((s * .25, s * .12, s * .75, s * .12), fill=GOLD_HI + (255,), width=10)
        d.line((s * .25, s * .88, s * .75, s * .88), fill=GOLD_HI + (255,), width=10)
        d.polygon([(s * .3, s * .15), (s * .7, s * .15), (c, s * .5), (s * .7, s * .85), (s * .3, s * .85), (c, s * .5)],
                  outline=GOLD_HI + (255,), width=6)
        f = (lt * 0.25) % 1.0
        d.polygon([(s * .3 + s * .2 * f, s * .15 + s * .35 * f), (s * .7 - s * .2 * f, s * .15 + s * .35 * f), (c, s * .48)],
                  fill=(240, 200, 120, 255))
        d.polygon([(c, s * .85 - s * .3 * f), (s * .3 + s * .2 * (1 - f) * .3, s * .84), (s * .7 - s * .2 * (1 - f) * .3, s * .84)],
                  fill=(240, 200, 120, 255))
    elif i == 1:        # shield
        d.polygon([(c, s * .08), (s * .88, s * .22), (s * .8, s * .66), (c, s * .94), (s * .2, s * .66), (s * .12, s * .22)],
                  fill=(20, 50, 90, 255))
        d.line([(c, s * .08), (s * .88, s * .22), (s * .8, s * .66), (c, s * .94), (s * .2, s * .66), (s * .12, s * .22), (c, s * .08)],
               fill=GOLD_HI + (255,), width=8)
        R.draw_led(im, c, s * .8, s * .2, 0.8)
    else:               # light vs heat bars
        for j, (lab, frac, col) in enumerate((("ពន្លឺ", 0.85, YELLOW), ("កំដៅ", 0.18, (255, 110, 50)))):
            y = s * (.32 + .36 * j)
            d.text((s * .04, y), lab, font=font(int(s * .13)), fill=WHITE, anchor="lm")
            d.rounded_rectangle((s * .36, y - s * .07, s * .96, y + s * .07), radius=s * .07, fill=(20, 40, 70, 255))
            d.rounded_rectangle((s * .36, y - s * .07, s * .36 + s * .6 * frac, y + s * .07), radius=s * .07, fill=col + (255,))
    return im


def scene_why(img, lt, dur):
    v = vert()
    for i, (kh, en) in enumerate(WHY):
        t = lt - dur * (0.22 + 0.17 * i)
        a = clamp01(t / 0.3)
        if a <= 0:
            continue
        k = ease_out_back(clamp01(t / 0.5))
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if not v:
            cx, cy, w, h = S.W / 2 + (i - 1) * 540, 470 + (1 - k) * 40, 460, 540
            d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=26, fill=(6, 26, 52, 225),
                                outline=GOLD + (255,), width=3)
            ic = _why_icon(i, 280, lt)
            lay.alpha_composite(ic, (int(cx - 140), int(cy - h / 2 + 40)))
            d.text((cx, cy + h * 0.25), kh, font=font(54), fill=WHITE, anchor="mm")
            d.text((cx, cy + h * 0.38), en, font=font(32, "Medium"), fill=GOLD_HI, anchor="mm")
        else:
            cx, cy, w, h = S.W / 2, 420 + i * 380 + (1 - k) * 40, 900, 330
            d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=26, fill=(6, 26, 52, 225),
                                outline=GOLD + (255,), width=3)
            ic = _why_icon(i, 260, lt)
            lay.alpha_composite(ic, (int(cx - w / 2 + 30), int(cy - 130)))
            d.text((cx - w / 2 + 330, cy - 30), kh, font=font(60), fill=WHITE, anchor="lm")
            d.text((cx - w / 2 + 330, cy + 50), en, font=font(36, "Medium"), fill=GOLD_HI, anchor="lm")
        paste_alpha(img, lay, (0, 0), a)
    finish(img)


# ---------------------------------------------------------------- 14 recap / 15 endcard
def scene_recap(img, lt, dur):
    v = vert()
    top = 160 if not v else 330
    draw_text(img, (S.W / 2, top), "សរុប", font(80), GOLD, clamp01(lt / 0.4), anchor="mm")
    draw_text(img, (S.W / 2, top + 75), "Recap", font(34, "Medium"), SOFT, clamp01(lt / 0.4), anchor="mm")
    per = max(0.7, (dur * 0.7) / len(RECAP))
    x = 600 if not v else 110
    for i, line in enumerate(RECAP):
        t = lt - 0.5 - i * per
        if t < 0:
            continue
        kk = ease_out(t / 0.5)
        y = (360 if not v else 620) + i * (125 if not v else 190)
        d = ImageDraw.Draw(img)
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
        _stroke(d, [(x - 17, y), (x - 4, y + 14), (x + 20, y - 14)], t / 0.4, INK + (255,), 8)
        draw_text(img, (x + 70 + (1 - kk) * 40, y), line, font(58 if not v else 56), WHITE, clamp01(t / 0.4), anchor="lm")
    finish(img)


SCENES = {"hook": scene_hook, "hook_q": scene_hook_q, "title": scene_title, "what": scene_what, "oneway": scene_oneway,
          "legs": scene_legs, "polarity": scene_polarity, "inside": scene_inside, "hole": scene_hole, "photon": scene_photon,
          "colors": scene_colors, "white": scene_white, "parts": scene_parts, "flat": scene_flat, "why": scene_why,
          "recap": scene_recap, "endcard": R.scene_endcard}
