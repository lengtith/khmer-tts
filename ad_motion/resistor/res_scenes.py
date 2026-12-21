"""Resistor explainer scenes. fn(img, lt, dur); every scene lays itself out from S.W / S.H (16:9 and 9:16).

Kit figures (https://kit.seksaatech.com/ → Resistor) are shown whole on white plates, never cropped.
Units (Ω, µ) use Arial — the Khmer font has no Ω.
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import (GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back,  # noqa: E402
                   clamp01, paste_alpha, draw_text, glow_text, add_glow, lerp, mix)
from science import _stroke  # noqa: E402
import lab  # noqa: E402

KIT = D / "assets" / "kit"
KIT_USED = ["Resistor", "Figure-1-Resistor", "Figure-2-of-resistor", "Figure-4-Experiment"]
ARIAL = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
WIRE = (205, 215, 230)
RED = (255, 60, 50)

RECAP = ["រេស៊ីស្ទ័រ បន្ថយចរន្ត", "ការពារអំពូល LED", "R ធំ → ចរន្តតូច"]
USES = [("ការពារ LED", "Protect LEDs"), ("គ្រប់គ្រងចរន្ត", "Control current"),
        ("ចែកតង់ស្យុង", "Split voltage"), ("ពន្យារពេល", "Time delay")]
ON_SCREEN = RECAP + [k for k, _ in USES] + [e for _, e in USES] + [
    "រេស៊ីស្ទ័រ", "Resistor", "សិក្សាថិច", "សរុប", "Recap", "ពិសោធន៍ក្នុង Tinkercad", "រេស៊ីស្តង់ ↑", "ចរន្ត ↓", "?", "លឿន", "យឺត"]
OWN_KEYWORDS = {"title", "uses", "recap", "endcard"}


def vert():
    return S.H > S.W


@functools.lru_cache(maxsize=None)
def numfont(size):
    return ImageFont.truetype(ARIAL, int(size))


# ---------------------------------------------------------------- units / experiment numbers (kit Figure 4)
I_1K, I_10K, V_1K, V_10K = 3.11e-3, 323e-6, 1.89, 1.77


def fmt_current(i):
    return f"{i * 1e3:.2f} mA" if i >= 1e-3 else f"{i * 1e6:.0f} µA"


def fmt_ohm(r):
    return f"{r // 1000:g} kΩ" if r >= 1000 else f"{r:g} Ω"


def exp_current(k):
    """1 kΩ → 10 kΩ sweep (k 0..1): geometric, so the meter falls fast then settles; exact at both ends."""
    if k <= 0:
        return I_1K
    if k >= 1:
        return I_10K
    return I_1K * (I_10K / I_1K) ** k


def exp_voltage(k):
    return lerp(V_1K, V_10K, clamp01(k))


def led_level(i):
    return (i / I_1K) ** 0.45


# ---------------------------------------------------------------- kit figures
@functools.lru_cache(maxsize=None)
def kit_src(name):
    return Image.open(KIT / f"{name}.png").convert("RGBA")


@functools.lru_cache(maxsize=64)
def kit_plate(name, w, h, pad=18):
    """Whole figure fitted (never cropped) on a soft white rounded plate."""
    w, h = int(w), int(h)
    plate = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=255)
    plate.paste(Image.new("RGBA", (w, h), (250, 251, 253, 255)), (0, 0), m)
    im = kit_src(name)
    k = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    plate.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return plate


def plate_map(name, w, h, pad=18):
    """Figure px -> plate px (same fit as kit_plate)."""
    im = kit_src(name)
    k = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    ox, oy = (w - im.width * k) / 2, (h - im.height * k) / 2
    return lambda x, y: (ox + x * k, oy + y * k)


def show_plate(img, name, cx, cy, w, h, lt, delay=0.0):
    a = clamp01((lt - delay) / 0.5)
    if a <= 0:
        return
    k = ease_out(clamp01((lt - delay) / 0.7))
    pl = kit_plate(name, w, h)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((cx - w / 2, cy - h / 2 + 14, cx + w / 2, cy + h / 2 + 22), radius=26,
                                         fill=(0, 0, 0, 150))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(16)), (0, 0), a)
    paste_alpha(img, pl, (cx - w / 2, cy - h / 2 + (1 - k) * 30), a)


# ---------------------------------------------------------------- parts
BANDS = {1000: [(120, 70, 30), (20, 20, 20), (200, 40, 40), (212, 175, 55)],
         10000: [(120, 70, 30), (20, 20, 20), (240, 125, 30), (212, 175, 55)]}


def draw_resistor(img, cx, cy, length, ohms=1000, heat=0.0, alpha=1.0, dy=0.0):
    """Horizontal dog-bone resistor body with colour bands (leads are the wire)."""
    if alpha <= 0:
        return
    th = length * 0.34
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    body = mix((232, 198, 140), (255, 120, 40), heat)
    x0, x1, y = cx - length / 2, cx + length / 2, cy + dy
    d.rounded_rectangle((x0, y - th / 2, x0 + length * 0.3, y + th / 2), radius=th / 2.2, fill=body + (255,))
    d.rounded_rectangle((x1 - length * 0.3, y - th / 2, x1, y + th / 2), radius=th / 2.2, fill=body + (255,))
    d.rectangle((x0 + length * 0.2, y - th * 0.36, x1 - length * 0.2, y + th * 0.36), fill=body + (255,))
    bw = length * 0.06
    for j, col in enumerate(BANDS.get(ohms, BANDS[1000])):
        bx = x0 + length * (0.17 + j * 0.2) if j < 3 else x1 - length * 0.17 - bw
        hh = th / 2 if j in (0, 3) else th * 0.36
        d.rectangle((bx, y - hh, bx + bw, y + hh), fill=col + (255,))
    d.rounded_rectangle((x0 + length * 0.05, y - th * 0.42, x1 - length * 0.05, y - th * 0.3), radius=4,
                        fill=(255, 255, 255, 60))
    if heat > 0:
        add_glow(img, (cx, y), int(length * 0.8), (255, 110, 40), 0.55 * heat * alpha)
    paste_alpha(img, lay, (0, 0), alpha)


LED_PNG = D / "assets" / "led.png"          # the user's LED picture
LED_DOME = 2.12                              # dome centre sits 2.12 × dome-width above the leg tips


@functools.lru_cache(maxsize=None)
def _led_src():
    im = Image.open(LED_PNG).convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())          # trims only the empty transparent margin


@functools.lru_cache(maxsize=256)
def _led_sprite(s, rot, q, broken):
    im = _led_src()
    k = s / im.width
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    rgb, a = im.convert("RGB"), im.getchannel("A")
    if broken:
        g = rgb.convert("L").convert("RGB")
        rgb = Image.blend(g, Image.new("RGB", rgb.size, (40, 30, 30)), 0.55)
    else:
        rgb = Image.blend(Image.new("RGB", rgb.size, (0, 0, 0)), rgb, 0.4 + 0.6 * q / 20)
    out = rgb.convert("RGBA"); out.putalpha(a)
    if broken:                                   # crack across the dome
        d = ImageDraw.Draw(out)
        w = out.width
        d.line([(w * .3, w * .25), (w * .55, w * .6), (w * .4, w * .8), (w * .65, w * 1.1)], fill=(15, 12, 12, 255),
               width=max(3, int(w * .05)))
    return out.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else out


def led_sprite(s, rot, level, broken):
    return _led_sprite(int(s), rot, int(round(clamp01(level) * 20)), broken)


def led_center(cx, cy, s, rot=0):
    return (cx, cy - LED_DOME * s) if rot == 0 else (cx - LED_DOME * s, cy)


LEG_IN = 0.17          # inner edges of the legs sit ±0.18 × dome-width from the centre (measured from led.png)


def led_gap(cx, cy, s, rot=0):
    """Wire to cut between the LED's legs, so the current has to go through the LED."""
    h = LEG_IN * s
    return (cx - h, cy - 12, cx + h, cy + 12) if rot == 0 else (cx - 12, cy - h, cx + 12, cy + h)


def res_gap(cx, cy, length):
    """Wire hidden under a resistor body: an open circuit while the resistor is lifted out."""
    return (cx - 0.44 * length, cy - 12, cx + 0.44 * length, cy + 12)


def draw_led(img, cx, cy, s, level, broken=False, alpha=1.0, rot=0):
    """The user's LED picture, leg tips on the wire at (cx, cy). rot 0 = standing up, 90 = pointing left.
    level 0..1.6 (>1 = too bright). Returns the dome centre."""
    dx, dy = led_center(cx, cy, s, rot)
    if alpha <= 0:
        return dx, dy
    if not broken and level > 0.02:
        add_glow(img, (dx, dy), int(s * (1.4 + 1.4 * level)), RED, min(1.0, 0.75 * level) * alpha)
    sp = led_sprite(s, rot, level, broken)
    pos = (cx - sp.width / 2, cy - sp.height) if rot == 0 else (cx - sp.width, cy - sp.height / 2)
    paste_alpha(img, sp, pos, alpha)
    if not broken and level > 1.0:               # overdriven: white-hot core
        add_glow(img, (dx, dy), int(s * 0.9), (255, 240, 225), min(1.0, level - 1.0))
    return dx, dy


def draw_battery(img, cx, cy, w, h, label="5V", alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h * 0.25, fill=(32, 36, 44, 255),
                        outline=(120, 130, 150, 255), width=3)
    d.rounded_rectangle((cx + w * 0.18, cy - h / 2, cx + w / 2, cy + h / 2), radius=h * 0.25, fill=GOLD + (255,))
    d.rectangle((cx + w / 2, cy - h * 0.18, cx + w / 2 + 10, cy + h * 0.18), fill=(190, 195, 205, 255))
    d.text((cx - w * 0.15, cy), label, font=numfont(h * 0.5), fill=WHITE, anchor="mm")
    d.text((cx + w * 0.34, cy), "+", font=numfont(h * 0.55), fill=INK, anchor="mm")
    paste_alpha(img, lay, (0, 0), alpha)


def _lcd(d, box, text, size):
    d.rounded_rectangle(box, radius=8, fill=(208, 222, 212, 255), outline=(90, 100, 95, 255), width=2)
    d.text((box[2] - 14, (box[1] + box[3]) / 2), text, font=numfont(size), fill=(30, 40, 35), anchor="rm")


def draw_supply(img, cx, cy, w, amps_txt, alpha=1.0):
    """Tinkercad-style bench supply: 5.00 V and the live current."""
    h = w * 0.78
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=14, fill=(226, 230, 236, 255),
                        outline=(150, 158, 170, 255), width=3)
    p = w * 0.08
    _lcd(d, (cx - w / 2 + p, cy - h / 2 + p, cx + w / 2 - p, cy - p * 0.4), "5.00 V", w * 0.15)
    _lcd(d, (cx - w / 2 + p, cy + p * 0.4, cx + w / 2 - p, cy + h / 2 - p), amps_txt, w * 0.15)
    paste_alpha(img, lay, (0, 0), alpha)
    return (cx - w / 2 + p, cy + p * 0.4, cx + w / 2 - p, cy + h / 2 - p)     # the current readout


def highlight(img, box, lt, t0, show=1.8):
    """Pulsing gold frame around a readout (a ring would cover the digits)."""
    t = lt - t0
    if not 0 <= t <= show:
        return
    k = ease_out_back(clamp01(t / 0.35))
    pad = 10 + 4 * math.sin(t * 6)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * k + pad, (y1 - y0) / 2 * k + pad
    add_glow(img, (cx, cy), int(hw * 1.4), GOLD, 0.35 * clamp01(t / 0.3))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=14, outline=GOLD_HI + (255,), width=6)
    img.alpha_composite(lay)


def draw_meter(img, cx, cy, w, txt, alpha=1.0):
    h = w * 0.42
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=14, fill=(240, 180, 40, 255),
                        outline=(160, 110, 20, 255), width=3)
    _lcd(d, (cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 14), txt, h * 0.42)
    paste_alpha(img, lay, (0, 0), alpha)


# ---------------------------------------------------------------- wires and electrons
def rect_point(box, u):
    """Point at fraction u (0..1) clockwise around box, starting top-left."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    p = (u % 1.0) * 2 * (w + h)
    if p < w:
        return x0 + p, y0
    p -= w
    if p < h:
        return x1, y0 + p
    p -= h
    if p < w:
        return x1 - p, y1
    return x0, y1 - (p - w)


def _in(gaps, x, y, m=0):
    return any(g[0] - m <= x <= g[2] + m and g[1] - m <= y <= g[3] + m for g in gaps)


def draw_loop(img, box, phase, n=26, alpha=1.0, color=ELECTRON, wire=WIRE, r=7, gaps=()):
    """Wire loop with electrons; `gaps` are cut out of the wire (series parts sit there) and carry no electrons."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius=10, outline=wire + (255,), width=8)
    for g in gaps:
        d.rectangle(g, fill=(0, 0, 0, 0))
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    if n:
        for i in range(n):
            x, y = rect_point(box, i / n + phase)
            if _in(gaps, x, y, r):
                continue
            dd.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    lay.alpha_composite(dots.filter(ImageFilter.GaussianBlur(6)))
    lay.alpha_composite(dots)
    paste_alpha(img, lay, (0, 0), alpha)


def wire_flow(x0, x1, bx0, bx1, slow, n, lt, v0=380.0):
    """Electrons along a straight wire, v0 outside the resistor body and v0*slow inside (they bunch up)."""
    t1, t2, t3 = (bx0 - x0) / v0, (bx1 - bx0) / (v0 * slow), (x1 - bx1) / v0
    T = t1 + t2 + t3
    xs = []
    for i in range(n):
        tau = (i * T / n + lt) % T
        if tau < t1:
            xs.append((x0 + tau * v0, False))
        elif tau < t1 + t2:
            xs.append((bx0 + (tau - t1) * v0 * slow, True))
        else:
            xs.append((bx1 + (tau - t1 - t2) * v0, False))
    return xs


# ---------------------------------------------------------------- layout
def content_box():
    """Area scenes draw in; keyword chips sit below it (render: y 975 / 1560)."""
    return (140, 110, S.W - 140, 860) if not vert() else (50, 190, S.W - 50, 1440)


def finish(img):
    if not vert():
        S.vignette(img)


def ring(img, xy, lt, t0, show=1.6):
    if t0 <= lt <= t0 + show:
        S.gold_ring(img, xy, lt - t0, r=50)


# ================================================================ scenes
def _hook_geo():
    return (460, 400, 1460, 790) if not vert() else (150, 600, 930, 1250)


def _hook_led():
    x0, y0, x1, y1 = _hook_geo()
    return x0 + (x1 - x0) * 0.65, y0, (88 if not vert() else 100)


def _hook_slot():
    x0, y0, x1, y1 = _hook_geo()
    return x0 + (x1 - x0) * 0.3, y0, (190 if not vert() else 200)


def _uses_led_geo():
    box = (1080, 340, 1700, 760) if not vert() else (180, 1080, 900, 1400)
    x0, y0, x1, y1 = box
    return box, (x0 + (x1 - x0) * 0.3, y0, 150), (x0 + (x1 - x0) * 0.72, y0, 66)


def _exp_led():
    g = _exp_geo()
    x0, y0, x1, y1 = g["box"]
    return x1, (y0 + y1) / 2, g["led"]


def led_wire_probes(where):
    """(point, wire expected?) pairs: the gap between the LED legs, and the wire just outside a leg."""
    if where == "hook":
        cx, cy, s = _hook_led(); rot = 0
    elif where == "uses_led":
        _, _, (cx, cy, s) = _uses_led_geo(); rot = 0
    else:
        cx, cy, s = _exp_led(); rot = 90
    out = 0.45 * s + 40
    if rot == 0:              # loop wire is 8 px wide, drawn inside the box edge: its centre line is 4 px in
        cy += 4
        return [((cx, cy), False), ((cx + out, cy), True), ((cx - out, cy), True)]
    cx -= 4
    return [((cx, cy), False), ((cx, cy + out), True), ((cx, cy - out), True)]


def scene_hook(img, lt, dur):
    box = _hook_geo()
    t_pop = max(2.5, dur * 0.66)
    popped = lt >= t_pop
    a = clamp01(lt / 0.5)
    if popped:
        phase = 0.12 * t_pop + 0.04 * t_pop ** 2
    else:
        phase = 0.12 * lt + 0.04 * lt ** 2
    lx, ly, s = _hook_led()
    draw_loop(img, box, phase, n=0 if popped else 30, alpha=a, gaps=[led_gap(lx, ly, s)])
    x0, y0, x1, y1 = box
    bw = (x1 - x0) * 0.42
    draw_battery(img, (x0 + x1) / 2, y1, bw, bw * 0.34, "5V", a)
    level = 0.3 + 1.3 * ease(clamp01(lt / t_pop)) + (0.25 * math.sin(lt * 40) if lt > t_pop - 0.8 else 0)
    lx, ly = draw_led(img, lx, ly, s, 0 if popped else level, broken=popped, alpha=a)
    if popped:
        tp = lt - t_pop
        add_glow(img, (lx, ly), 520, (255, 240, 220), max(0.0, 1.0 - tp / 0.45))
        rng = np.random.default_rng(5)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for i in range(14):
            age = tp - i * 0.06
            if not 0 <= age <= 2.2:
                continue
            px = lx + rng.uniform(-30, 30) + age * rng.uniform(-40, 40)
            py = ly - 40 - age * rng.uniform(90, 170)
            pr = 14 + age * 26
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(150, 155, 165, int(150 * (1 - age / 2.2))))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
    finish(img)


def scene_hook_q(img, lt, dur):
    box = _hook_geo()
    x0, y0, x1, y1 = box
    lx, ly, s = _hook_led()
    sx, _, L = _hook_slot()
    k = clamp01((lt - 0.8) / 0.5)
    gaps = [led_gap(lx, ly, s)] + ([res_gap(sx, y0, L)] if k > 0 else [])
    draw_loop(img, box, 0, n=0, gaps=gaps)
    bw = (x1 - x0) * 0.42
    draw_battery(img, (x0 + x1) / 2, y1, bw, bw * 0.34, "5V")
    draw_led(img, lx, ly, s, 0, broken=True)
    # the empty slot where a resistor will go (the wire is open there)
    if k > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        pulse = 0.7 + 0.3 * math.sin(lt * 5)
        for j in range(0, int(L), 24):
            d.line((sx - L / 2 + j, y0 - 40, sx - L / 2 + j + 12, y0 - 40), fill=GOLD_HI + (255,), width=5)
            d.line((sx - L / 2 + j, y0 + 40, sx - L / 2 + j + 12, y0 + 40), fill=GOLD_HI + (255,), width=5)
        d.line((sx - L / 2, y0 - 40, sx - L / 2, y0 + 40), fill=GOLD_HI + (255,), width=5)
        d.line((sx + L / 2, y0 - 40, sx + L / 2, y0 + 40), fill=GOLD_HI + (255,), width=5)
        add_glow(img, (sx, y0), 200, GOLD, 0.3 * k * pulse)
        paste_alpha(img, lay, (0, 0), k * pulse)
    qa = clamp01((lt - 0.2) / 0.4)
    qk = ease_out_back(clamp01((lt - 0.2) / 0.6))
    glow_text(img, ((x0 + x1) / 2, (y0 + y1) / 2 - 10), "?", font(int(200 * max(qk, 0.01))), GOLD_HI, GOLD, qa, blur=18)
    finish(img)


def scene_title(img, lt, dur):
    a = clamp01(lt / 0.6)
    v = vert()
    cx = S.W / 2
    cy = 330 if not v else 640
    ih = 520 if not v else 620
    add_glow(img, (cx, cy), int(ih * 0.9), GOLD, 0.35 * a)
    ic = kit_src("Resistor")
    ic = ic.crop(ic.getchannel("A").getbbox())        # trims only the empty transparent margin
    k = ease_out(clamp01(lt / 1.0))
    icon = ic.resize((int(ic.width * ih / ic.height), ih), Image.LANCZOS)
    paste_alpha(img, icon, (cx - icon.width / 2, cy - ih / 2 + (1 - k) * 60), a)
    ty = cy + ih / 2 + (100 if not v else 150)
    kt = clamp01((lt - 0.5) / 0.6)
    glow_text(img, (cx, ty), "រេស៊ីស្ទ័រ", font(120 if not v else 140), WHITE, GOLD, kt, blur=16)
    draw_text(img, (cx, ty + (110 if not v else 130)), "Resistor", font(52, "Medium"), GOLD_HI,
              clamp01((lt - 0.9) / 0.5), anchor="mm")
    badge = S.logo_badge(110)
    bx, by = (S.W - 170, 50) if not v else (S.W - 160, 170)
    paste_alpha(img, badge, (bx, by), clamp01((lt - 1.2) / 0.5))
    draw_text(img, (bx - 20, by + 55), "សិក្សាថិច", font(40), WHITE, clamp01((lt - 1.3) / 0.5), anchor="rm")
    if 0.8 < lt < 2.6:
        add_glow(img, (lerp(-300, S.W + 300, ease((lt - 0.8) / 1.8)), ty), 300, GOLD_HI, 0.25)
    finish(img)


def scene_what(img, lt, dur):
    if not vert():
        show_plate(img, "Figure-1-Resistor", 500, 420, 680, 500, lt, 0.1)
        add_glow(img, (1340, 430), 320, (40, 110, 190), 0.25)
        draw_wire_scene_at(img, lt, 1340, 430, 340, x0=1000, x1=1780, alpha=clamp01((lt - 0.5) / 0.5))
    else:
        show_plate(img, "Figure-1-Resistor", S.W / 2, 560, 900, 680, lt, 0.1)
        draw_wire_scene_at(img, lt, S.W / 2, 1150, 380, x0=50, x1=S.W - 50, alpha=clamp01((lt - 0.5) / 0.5))
    finish(img)


def draw_wire_scene_at(img, lt, cx, cy, length, x0, x1, alpha=1.0, slow=0.25, heat=0.0, jitter=0.0, n=22):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line((x0, cy, x1, cy), fill=WIRE + (255,), width=10)
    paste_alpha(img, lay, (0, 0), alpha)
    draw_resistor(img, cx, cy, length, heat=heat, alpha=alpha)
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for i, (x, inside) in enumerate(wire_flow(x0, x1, cx - length / 2, cx + length / 2, slow, n, lt)):
        y = cy + (math.sin(lt * 9 + i * 1.7) * length * 0.07 * jitter if inside else 0)
        col = mix(ELECTRON, (255, 200, 120), heat * 0.7) if inside else ELECTRON
        dd.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (255,))
    paste_alpha(img, dots.filter(ImageFilter.GaussianBlur(7)), (0, 0), alpha)
    paste_alpha(img, dots, (0, 0), alpha)


def _big_wire_geo():
    return (S.W / 2, 470, 700) if not vert() else (S.W / 2, 820, 620)


def scene_gate(img, lt, dur):
    cx, cy, L = _big_wire_geo()
    add_glow(img, (cx, cy), int(L * 0.9), (40, 110, 190), 0.3)
    draw_wire_scene_at(img, lt, cx, cy, L, 40, S.W - 40, slow=0.22, n=34)
    # fast on the wire, slow inside the resistor
    k = clamp01((lt - 0.8) / 0.5)
    ly = cy - L * 0.17 - 70
    draw_text(img, (cx, ly), "យឺត", font(56), GOLD_HI, k, anchor="mm")
    wx = (40 + cx - L / 2) / 2
    draw_text(img, (wx, cy - 70), "លឿន", font(56), ELECTRON, k, anchor="mm")
    draw_text(img, (S.W - wx, cy - 70), "លឿន", font(56), ELECTRON, k, anchor="mm")
    finish(img)


def scene_heat(img, lt, dur):
    cx, cy, L = _big_wire_geo()
    heat = ease(clamp01((lt - 0.4) / max(1.0, dur * 0.6)))
    draw_wire_scene_at(img, lt, cx, cy, L, 40, S.W - 40, slow=0.22, heat=heat, jitter=1.0, n=34)
    # collision sparks inside the body
    rng = np.random.default_rng(int(lt * 8))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(int(3 + 5 * heat)):
        sx, sy = cx + rng.uniform(-L * 0.35, L * 0.35), cy + rng.uniform(-L * 0.1, L * 0.1)
        r = rng.uniform(8, 16)
        d.line((sx - r, sy, sx + r, sy), fill=GOLD_HI + (230,), width=3)
        d.line((sx, sy - r, sx, sy + r), fill=GOLD_HI + (230,), width=3)
    img.alpha_composite(lay)
    # heat waves rising
    if heat > 0.05:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for j in range(5):
            xb = cx + (j - 2) * L * 0.16
            pts = []
            for q in range(30):
                yy = cy - L * 0.22 - q * 9
                pts.append((xb + 14 * math.sin(q * 0.5 - lt * 6 + j), yy))
            d.line(pts, fill=(255, 150, 70, int(200 * heat)), width=6)
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    finish(img)


# ---------------------------------------------------------------- water
def _pipe_geo():
    return ((980, 230, 1700, 740), (500, 450, 600, 620)) if not vert() else ((120, 830, 960, 1400), (S.W / 2, 430, 440, 440))


def _pipe(img, lt, speed_phase, closing=0.0, alpha=1.0):
    box, _ = _pipe_geo()
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius=60, outline=(70, 130, 200, 255), width=58)
    d.rounded_rectangle(box, radius=60, outline=(150, 200, 245, 255), width=40)
    for i in range(22):
        x, y = rect_point((x0 + 20, y0 + 20, x1 - 20, y1 - 20), i / 22 + speed_phase)
        if (x0 + 60 < x < x1 - 60) or (y0 + 60 < y < y1 - 60):
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(40, 120, 220, 255))
    # pump (bottom middle)
    pw = (x1 - x0) * 0.34
    px, py = (x0 + x1) / 2, y1
    d.rounded_rectangle((px - pw / 2, py - pw * 0.36, px + pw / 2, py + pw * 0.36), radius=22, fill=(245, 125, 20, 255))
    ax = px + (pw * 0.18) * math.sin(lt * 4) * 0.2
    d.polygon([(ax - pw * 0.25, py), (ax - pw * 0.05, py - 22), (ax - pw * 0.05, py + 22)], fill=WHITE + (255,))
    d.rectangle((ax - pw * 0.05, py - 8, ax + pw * 0.22, py + 8), fill=WHITE + (255,))
    paste_alpha(img, lay, (0, 0), alpha)
    _tap(img, (x0 + x1) / 2, y0, closing, alpha)


def _tap(img, cx, cy, closing, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 60, cy - 46, cx + 60, cy + 46), radius=12, fill=(150, 156, 168, 255), outline=(90, 95, 105, 255), width=3)
    gate = 40 * closing
    if gate > 1:
        d.rectangle((cx - 16, cy - 20, cx + 16, cy - 20 + gate), fill=(70, 74, 84, 255))
    d.rectangle((cx - 8, cy - 100, cx + 8, cy - 46), fill=(120, 126, 138, 255))
    ang = math.radians(90 * closing)
    hx, hy = math.cos(ang) * 70, math.sin(ang) * 18
    d.line((cx - hx, cy - 100 - hy, cx + hx, cy - 100 + hy), fill=(210, 60, 50, 255), width=16)
    d.ellipse((cx - 14, cy - 114, cx + 14, cy - 86), fill=(180, 40, 35, 255))
    paste_alpha(img, lay, (0, 0), alpha)


def scene_water(img, lt, dur):
    _, (fx, fy, fw, fh) = _pipe_geo()
    show_plate(img, "Figure-2-of-resistor", fx, fy, fw, fh, lt, 0.1)
    _pipe(img, lt, 0.09 * lt, 0.0, clamp01((lt - 0.4) / 0.5))
    finish(img)


TAP_T0, TAP_T1 = 0.6, 2.0


def _tap_phase(lt):
    """Water phase while the tap closes: speed falls from 0.09 to 0.03 loops/s (integrated)."""
    steps = 60
    tot, dt = 0.0, lt / steps if lt > 0 else 0
    for i in range(steps):
        t = (i + 0.5) * dt
        tot += (0.09 - 0.06 * ease(clamp01((t - TAP_T0) / (TAP_T1 - TAP_T0)))) * dt
    return tot


def scene_tap(img, lt, dur):
    box, (fx, fy, fw, fh) = _pipe_geo()
    show_plate(img, "Figure-2-of-resistor", fx, fy, fw, fh, 10.0)
    closing = 0.75 * ease(clamp01((lt - TAP_T0) / (TAP_T1 - TAP_T0)))
    _pipe(img, lt, _tap_phase(lt), closing)
    x0, y0, x1, y1 = box
    ring(img, ((x0 + x1) / 2, y0 - 50), lt, 0.3, 2.0)
    # tap = resistor
    k = clamp01((lt - dur * 0.55) / 0.5)
    if k > 0:
        rx = (x0 + x1) / 2 + (230 if not vert() else 250)
        ry = y0 - 60
        draw_text(img, (rx - 115, ry), "=", numfont(70), GOLD_HI, k, anchor="mm")
        draw_resistor(img, rx + 30, ry, 160, alpha=k)
    finish(img)


# ---------------------------------------------------------------- uses
def _icon_use(i, s, lt):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c = s / 2
    if i == 0:          # LED inside a shield
        d = ImageDraw.Draw(im)
        d.polygon([(c, s * .08), (s * .88, s * .22), (s * .8, s * .66), (c, s * .94), (s * .2, s * .66), (s * .12, s * .22)],
                  outline=GOLD_HI + (255,), fill=(20, 50, 90, 255))
        d.line([(c, s * .08), (s * .88, s * .22), (s * .8, s * .66), (c, s * .94), (s * .2, s * .66), (s * .12, s * .22), (c, s * .08)],
               fill=GOLD_HI + (255,), width=6)
        draw_led(im, c, s * .86, s * .2, 0.8)
    elif i == 1:        # gauge
        d = ImageDraw.Draw(im)
        d.arc((s * .12, s * .2, s * .88, s * .96), 200, 340, fill=GOLD + (255,), width=12)
        ang = math.radians(200 + 140 * (0.5 + 0.35 * math.sin(lt * 1.6)))
        d.line((c, s * .58, c + math.cos(ang) * s * .32, s * .58 + math.sin(ang) * s * .32), fill=WHITE + (255,), width=8)
        d.ellipse((c - 12, s * .58 - 12, c + 12, s * .58 + 12), fill=WHITE + (255,))
        d.text((c, s * .8), "A", font=numfont(s * .16), fill=GOLD_HI, anchor="mm")
    elif i == 2:        # two resistors splitting voltage
        d = ImageDraw.Draw(im)
        d.line((c, s * .06, c, s * .94), fill=WIRE + (255,), width=8)
        for yy, lab_ in ((s * .3, "V1"), (s * .7, "V2")):
            d.rounded_rectangle((c - s * .1, yy - s * .14, c + s * .1, yy + s * .14), radius=12, fill=(232, 198, 140, 255))
            d.text((c + s * .2, yy), lab_, font=numfont(s * .14), fill=GOLD_HI, anchor="lm")
    else:               # clock
        d = ImageDraw.Draw(im)
        d.ellipse((s * .14, s * .14, s * .86, s * .86), outline=GOLD_HI + (255,), width=10, fill=(20, 50, 90, 255))
        for a_, ln in ((lt * 2.0, .28), (lt * 0.3, .18)):
            d.line((c, c, c + math.cos(a_ - math.pi / 2) * s * ln, c + math.sin(a_ - math.pi / 2) * s * ln),
                   fill=WHITE + (255,), width=8)
    return im


def _card(img, i, cx, cy, w, h, a, lt, scale=1.0):
    if a <= 0:
        return
    w, h = w * scale, h * scale
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=26, fill=(6, 26, 52, 225),
                        outline=GOLD + (255,), width=3)
    ic = _icon_use(i, int(w * 0.55), lt)
    lay.alpha_composite(ic, (int(cx - ic.width / 2), int(cy - h / 2 + h * 0.08)))
    kh, en = USES[i]
    d.text((cx, cy + h * 0.27), kh, font=font(44 * scale), fill=WHITE, anchor="mm")
    d.text((cx, cy + h * 0.4), en, font=font(28 * scale, "Medium"), fill=GOLD_HI, anchor="mm")
    paste_alpha(img, lay, (0, 0), a)


def _uses_slots():
    if not vert():
        return [(S.W / 2 + (i - 1.5) * 420, 470) for i in range(4)], (380, 470)
    return [(290 + (i % 2) * 500, 560 + (i // 2) * 560) for i in range(4)], (450, 520)


def _use_t(i, dur):
    return dur * (0.28 + 0.16 * i)


def scene_uses(img, lt, dur):
    slots, (w, h) = _uses_slots()
    draw_text(img, (S.W / 2, 140 if not vert() else 220), "?", font(80), GOLD_HI, clamp01(lt / 0.4) * clamp01((dur * 0.3 - lt) / 0.4), anchor="mm")
    for i, (cx, cy) in enumerate(slots):
        t = lt - _use_t(i, dur)
        k = ease_out_back(clamp01(t / 0.5))
        _card(img, i, cx, cy + (1 - k) * 40, w, h, clamp01(t / 0.3), lt)
    finish(img)


def scene_uses_led(img, lt, dur):
    slots, (w, h) = _uses_slots()
    k = ease(clamp01(lt / 0.9))
    for i in (1, 2, 3):
        cx, cy = slots[i]
        _card(img, i, cx, cy, w, h, 1 - k, lt)
    v = vert()
    tx, ty = (560, 470) if not v else (S.W / 2, 520)
    cx, cy = slots[0]
    _card(img, 0, lerp(cx, tx, k), lerp(cy, ty, k), w, h, 1.0, lt, scale=lerp(1.0, 1.2, k))
    # a healthy circuit: battery -> resistor -> LED
    a = clamp01((lt - 0.9) / 0.5)
    if a > 0:
        box, (rx, ry, rl), (lx, ly, ls) = _uses_led_geo()
        x0, y0, x1, y1 = box
        draw_loop(img, box, 0.1 * lt, n=18, alpha=a, gaps=[res_gap(rx, ry, rl), led_gap(lx, ly, ls)])
        bw = (x1 - x0) * 0.4
        draw_battery(img, (x0 + x1) / 2, y1, bw, bw * 0.34, "5V", a)
        draw_resistor(img, rx, ry, rl, alpha=a)
        draw_led(img, lx, ly, ls, 0.85, alpha=a)
        t = lt - 1.6
        if t > 0:
            ccx, ccy = (x0 + x1) / 2, (y0 + y1) / 2
            d = ImageDraw.Draw(img)
            d.ellipse((ccx - 46, ccy - 46, ccx + 46, ccy + 46), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
            _stroke(d, [(ccx - 22, ccy), (ccx - 6, ccy + 18), (ccx + 24, ccy - 16)], t / 0.4, INK + (255,), 10)
    finish(img)


# ---------------------------------------------------------------- experiment
def scene_exp_setup(img, lt, dur):
    v = vert()
    w = 1640 if not v else 1000
    h = int((w - 36) * 392 / 1354) + 36
    cx, cy = S.W / 2, (470 if not v else 760)
    draw_text(img, (cx, cy - h / 2 - 70), "ពិសោធន៍ក្នុង Tinkercad", font(64), GOLD_HI, clamp01(lt / 0.5), anchor="mm")
    show_plate(img, "Figure-4-Experiment", cx, cy, w, h, lt, 0.1)
    m = plate_map("Figure-4-Experiment", w, h)
    ox, oy = cx - w / 2, cy - h / 2
    for j, (fx, fy) in enumerate([(90, 140), (357, 228), (348, 150), (355, 38)]):   # supply, resistor, LED, meter
        px, py = m(fx, fy)
        ring(img, (ox + px, oy + py), lt, dur * (0.42 + 0.13 * j), 1.3)
    finish(img)


def _exp_geo():
    if not vert():
        return dict(box=(640, 230, 1300, 740), meter=(1580, 485), mw=330, sw=260, rl=200, led=96)
    return dict(box=(230, 420, 800, 1080), meter=(S.W - 260, 1270), mw=330, sw=230, rl=190, led=92)


def draw_exp(img, lt, k_sweep, swap=0.0, on=1.0, alpha=1.0, ring_amp=None, ring_led=None, phase=0.0):
    """Experiment circuit: supply (left) → resistor (top) → LED (right), meter probes on the LED."""
    g = _exp_geo()
    x0, y0, x1, y1 = g["box"]
    open_circuit = 0.0 < swap < 1.0              # resistor lifted out: no path, no current
    cur = 0.0 if open_circuit else exp_current(k_sweep) * on
    elx, ely, els = _exp_led()
    gaps = [res_gap((x0 + x1) / 2, y0, g["rl"]), led_gap(elx, ely, els, rot=90)]
    draw_loop(img, g["box"], phase, n=22 if cur > 0 else 0, alpha=alpha, gaps=gaps)
    amp_box = draw_supply(img, x0, (y0 + y1) / 2, g["sw"], fmt_current(cur) if cur > 0 else "0.00 mA", alpha)
    rx = (x0 + x1) / 2
    # resistor swap: 1 kΩ lifts away, 10 kΩ drops in; the label fades through the swap
    if swap < 0.5:
        k = ease(swap * 2)
        draw_resistor(img, rx, y0, g["rl"], 1000, alpha=alpha * (1 - k), dy=-k * 120)
        lbl, la = fmt_ohm(1000), 1 - k
    else:
        k = ease(swap * 2 - 1)
        draw_resistor(img, rx, y0, g["rl"], 10000, alpha=alpha * k, dy=-(1 - k) * 120)
        lbl, la = fmt_ohm(10000), k
    draw_text(img, (rx, y0 - g["rl"] * 0.34 - 46), lbl, numfont(54), GOLD_HI, alpha * la, anchor="mm")
    lx, ly = x1, (y0 + y1) / 2
    mx, my = g["meter"]
    mh = g["mw"] * 0.42
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    leg = 0.22 * g["led"]                        # probes clip onto the two leg tips (not between them)
    for off, col in ((-leg, (220, 50, 50)), (leg, (30, 30, 30))):
        if not vert():          # meter to the right: straight horizontal probes
            d.line((lx, ly + off, mx - g["mw"] / 2, my + off), fill=col + (255,), width=5)
        else:                   # meter below: out to the right of the loop, then down
            px = lx + 60 + off
            d.line([(lx, ly + off), (px, ly + off), (px, my - mh / 2)], fill=col + (255,), width=5, joint="curve")
    paste_alpha(img, lay, (0, 0), alpha)
    led_xy = draw_led(img, lx, ly, g["led"], led_level(cur) if cur > 0 else 0, alpha=alpha, rot=90)
    draw_meter(img, mx, my, g["mw"], f"{exp_voltage(k_sweep):.2f} V" if cur > 0 else "0.00 V", alpha)
    if ring_amp is not None:
        highlight(img, amp_box, lt, ring_amp)
    if ring_led is not None:
        ring(img, led_xy, lt, ring_led, 1.8)


def _exp_phase(lt, k_of_t, on_of_t):
    steps, tot = 60, 0.0
    dt = lt / steps if lt > 0 else 0
    for i in range(steps):
        t = (i + 0.5) * dt
        tot += 0.16 * (exp_current(k_of_t(t)) / I_1K) ** 0.7 * on_of_t(t) * dt
    return tot


def scene_exp_1k(img, lt, dur):
    on = lambda t: ease(clamp01((t - 0.3) / 1.0))  # noqa: E731
    draw_exp(img, lt, 0.0, on=max(on(lt), 1e-9) if lt > 0.3 else 0.0, alpha=clamp01(lt / 0.4),
             ring_amp=dur * 0.45, ring_led=dur * 0.75, phase=_exp_phase(lt, lambda t: 0.0, on))
    finish(img)


SWAP0, SWAP1, SWEEP1 = 0.5, 1.5, 3.6


def _k10(t):
    return ease(clamp01((t - SWAP1) / (SWEEP1 - SWAP1)))


def scene_exp_10k(img, lt, dur):
    swap = clamp01((lt - SWAP0) / (SWAP1 - SWAP0))
    draw_exp(img, lt, _k10(lt), swap=swap, ring_amp=dur * 0.5, ring_led=dur * 0.78,
             phase=_exp_phase(lt, _k10, lambda t: 1.0))
    finish(img)


def scene_exp_rule(img, lt, dur):
    k = ease(clamp01(lt / 0.8))
    draw_exp(img, lt, 1.0, swap=1.0, alpha=1 - 0.65 * k, phase=_exp_phase(lt, lambda t: 1.0, lambda t: 1.0))
    v = vert()
    cx, cy = (S.W / 2, 480) if not v else (S.W / 2, 760)
    pw, ph = (1000, 420) if not v else (940, 520)
    if k <= 0:
        return finish(img)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2), radius=28, fill=(6, 26, 52, 235),
                        outline=GOLD + (255,), width=3)
    g = ease(clamp01((lt - 0.6) / 1.4))
    rows = [("រេស៊ីស្តង់ ↑", (232, 198, 140), 0.25 + 0.7 * g), ("ចរន្ត ↓", ELECTRON, 0.95 - 0.8 * g)]
    for j, (txt, col, frac) in enumerate(rows):
        yy = cy - ph / 4 + j * ph / 2
        d.text((cx - pw / 2 + 40, yy), txt, font=font(52), fill=WHITE, anchor="lm")
        bx0, bx1 = cx - pw / 2 + (380 if not v else 360), cx + pw / 2 - 40
        d.rounded_rectangle((bx0, yy - 26, bx1, yy + 26), radius=26, fill=(20, 40, 70, 255))
        d.rounded_rectangle((bx0, yy - 26, bx0 + (bx1 - bx0) * frac, yy + 26), radius=26, fill=col + (255,))
    paste_alpha(img, lay, (0, 0), k)
    finish(img)


# ---------------------------------------------------------------- recap / endcard
def scene_recap(img, lt, dur):
    v = vert()
    top = 170 if not v else 330
    draw_text(img, (S.W / 2, top), "សរុប", font(80), GOLD, clamp01(lt / 0.4), anchor="mm")
    draw_text(img, (S.W / 2, top + 75), "Recap", font(34, "Medium"), SOFT, clamp01(lt / 0.4), anchor="mm")
    per = max(0.7, (dur * 0.6) / 3)
    x = 560 if not v else 120
    for i, line in enumerate(RECAP):
        t = lt - 0.5 - i * per
        if t < 0:
            continue
        kk = ease_out(t / 0.5)
        y = (400 if not v else 640) + i * (150 if not v else 200)
        d = ImageDraw.Draw(img)
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
        _stroke(d, [(x - 17, y), (x - 4, y + 14), (x + 20, y - 14)], t / 0.4, INK + (255,), 8)
        draw_text(img, (x + 70 + (1 - kk) * 40, y), line, font(60), WHITE, clamp01(t / 0.4), anchor="lm")
    finish(img)


def scene_endcard(img, lt, dur):
    v = vert()
    cy = 330 if not v else 560
    a = clamp01(lt / 0.5)
    add_glow(img, (S.W / 2, cy), 360, GOLD, 0.3 * a)
    k = ease_out_back(clamp01(lt / 0.7))
    sz = max(1, int(260 * k))
    paste_alpha(img, S.logo_badge(260).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), a)
    lines = lab.endcard_lines()
    y = cy + 230
    glow_text(img, (S.W / 2, y), lines[0], font(84), WHITE, GOLD, clamp01((lt - 0.4) / 0.5), blur=12, strength=0.5)
    draw_text(img, (S.W / 2, y + 80), lines[1], font(40, "Medium"), GOLD_HI, clamp01((lt - 0.5) / 0.5), anchor="mm")
    for i, ln in enumerate(lines[2:]):
        draw_text(img, (S.W / 2, y + 200 + i * 70), ln, font(48 if i < 2 else 38), WHITE if i < 2 else SOFT,
                  clamp01((lt - 0.9 - i * 0.25) / 0.5), anchor="mm")
    finish(img)


SCENES = {"hook": scene_hook, "hook_q": scene_hook_q, "title": scene_title, "what": scene_what, "gate": scene_gate,
          "heat": scene_heat, "water": scene_water, "tap": scene_tap, "uses": scene_uses, "uses_led": scene_uses_led,
          "exp_setup": scene_exp_setup, "exp_1k": scene_exp_1k, "exp_10k": scene_exp_10k, "exp_rule": scene_exp_rule,
          "recap": scene_recap, "endcard": scene_endcard}
