"""9:16 (1080x1920) layouts of the science + lab scenes for the Facebook post.
Content stays inside y 140–1640 (FB draws its own UI above/below). Footage scenes come from footage.py (set_layout('v'))."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import style as S
from style import (GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back, clamp01,
                   paste_alpha, draw_text, text_w, glow_text, add_glow, lerp, mix)
import science as SC
import lab as LB

VW, VH = 1080, 1920
FULL_BLEED = {"cold_open"}    # scenery fills the frame; labels still stay inside TOP..BOT
TOP, BOT = 150, 1640          # safe content band


def _layer():
    return Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))


# ================================================================ science
def v_cold_open(img, lt, dur):
    k = ease(lt / max(1.0, dur * 0.55))
    top = mix((255, 150, 90), (6, 16, 40), k)
    bot = mix((255, 205, 140), (14, 34, 70), k)
    g = np.linspace(0, 1, VH)[:, None, None]
    sky = (np.array(top) * (1 - g) + np.array(bot) * g).repeat(VW, 1).astype(np.uint8)
    img.paste(Image.fromarray(sky, "RGB").convert("RGBA"))
    add_glow(img, (700, 900 + 350 * k), 320, (255, 190, 110), 0.8 * (1 - k))
    if k > 0.4:
        layer = _layer(); d = ImageDraw.Draw(layer)
        rng = np.random.default_rng(11)
        for _ in range(160):
            x, y, s = rng.uniform(0, VW), rng.uniform(150, 900), rng.uniform(1, 2.6)
            a = int(255 * clamp01((k - 0.4) / 0.4) * (0.5 + 0.5 * math.sin(lt * 2 + x)))
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, a))
        img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    base = 1330
    for (x, w, h, wins) in SC._BLDS:
        if x > VW:
            break
        h = h * 1.5
        d.rectangle((x, base - h, x + w, base), fill=mix((70, 50, 70), (8, 14, 30), k))
        for j, r in enumerate(wins):
            if r / 1000 < k * 0.9:
                wx = x + 14 + (j % 3) * (w - 28) / 3
                wy = base - h + 24 + (j // 3) * 60
                if wy < base - 20:
                    d.rectangle((wx, wy, wx + 14, wy + 22), fill=(255, 210, 120))
    d.rectangle((0, base, VW, VH), fill=mix((60, 55, 65), (10, 14, 24), k))
    for i in range(6):
        x = (i * 260 - lt * 120) % (VW + 260) - 130
        d.rectangle((x, 1480, x + 120, 1494), fill=(200, 190, 160, 255))
    px = 860
    d.rectangle((px - 10, 700, px + 10, base + 40), fill=(30, 36, 48))
    d.line((px, 712, px - 230, 668), fill=(30, 36, 48), width=15)
    d.rounded_rectangle((px - 330, 648, px - 170, 690), radius=12, fill=(40, 46, 60))
    d.ellipse((px - 15, 684, px + 15, 714), fill=SC.COPPER)
    on_t = dur * 0.6
    if lt > on_t and (lt - on_t > 0.5 or int(lt * 18) % 3 != 0):
        a = clamp01((lt - on_t) / 0.6)
        cone = _layer()
        ImageDraw.Draw(cone).polygon([(px - 320, 690), (px - 180, 690), (px + 60, base + 80), (px - 600, base + 80)],
                                     fill=(255, 210, 120, int(110 * a)))
        img.alpha_composite(cone.filter(ImageFilter.GaussianBlur(26)))
        add_glow(img, (px - 250, 684), 170, GOLD_HI, 0.9 * a)
        add_glow(img, (px - 250, base + 60), 360, (255, 200, 120), 0.35 * a)
    if lt > dur * 0.25:
        S.gold_ring(img, (px, 699), lt - dur * 0.25, r=32)
    S.put_keyword(img, S.keyword("ងងឹត ឬភ្លឺ?", "How does it know?"), VW / 2, 300, lt, delay=dur * 0.3)
    S.vignette(img)


def v_title(img, lt, dur):
    a = clamp01(lt / 0.6)
    SC.rays(img, VW / 2, 720, 18, 560, GOLD_HI, a, lt * 0.6)
    add_glow(img, (VW / 2, 740), 400, GOLD, 0.35 * a)
    art = SC.ldr_art(1.15, 0.4 + 0.4 * math.sin(lt * 1.2) ** 2, 0.35)
    SC.paste_center(img, art, VW / 2, 760 + (1 - ease_out(lt / 1.0)) * 60, a)
    k = clamp01((lt - 0.5) / 0.6)
    glow_text(img, (VW / 2, 1150), "LDR Sensor", font(118), WHITE, GOLD, k, blur=16)
    draw_text(img, (VW / 2, 1270), "ឧបករណ៍ចាប់ពន្លឺ", font(62), GOLD_HI, clamp01((lt - 0.9) / 0.5), anchor="mm")
    badge = S.logo_badge(120)
    paste_alpha(img, badge, (VW / 2 - 60, 190), clamp01((lt - 1.2) / 0.5))
    draw_text(img, (VW / 2, 345), "សិក្សាថិច", font(44), WHITE, clamp01((lt - 1.3) / 0.5), anchor="mm")
    S.vignette(img)


def v_outline(img, lt, dur):
    items = [("I", "តើ LDR ជាអ្វី?", "What is an LDR?"), ("II", "តើវាដំណើរការយ៉ាងដូចម្តេច?", "How does it work?"),
             ("III", "ពិសោធន៍", "Experiment")]
    cw, ch = 960, 400
    for i, (num, kh, en) in enumerate(items):
        delay = 0.35 + i * 0.6 * max(1.0, dur / 9)
        k = ease_out_back(clamp01((lt - delay) / 0.6)); a = clamp01((lt - delay) / 0.35)
        if a <= 0:
            continue
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=30, fill=(8, 32, 62, 230), outline=GOLD + (255,), width=3)
        d.text((44, 60), num, font=font(72), fill=GOLD, anchor="lm")
        card.alpha_composite(SC._icon(i, 280, lt), (40, 100))
        fk = font(50 if text_w(kh, font(50)) < cw - 400 else 40)
        d.text((360, 170), kh, font=fk, fill=WHITE, anchor="lm")
        d.text((360, 250), en, font=font(34, "Medium"), fill=SOFT, anchor="lm")
        paste_alpha(img, card, ((VW - cw) / 2 + (1 - k) * 60, 220 + i * (ch + 60)), a)
    S.vignette(img)


def v_what(img, lt, dur):
    def content(c, t):
        add_glow(c, (VW / 2, 620), 420, (60, 110, 190), 0.5)
        add_glow(c, (VW / 2 + 60, 560), 220, GOLD_HI, 0.18 + 0.12 * math.sin(t * 1.5) ** 2)
        SC.paste_center(c, S.photo("ldr", 860), VW / 2, 640 + 12 * math.sin(t * 1.1), clamp01(t / 0.5))
        glow_text(c, (VW / 2, 1080), "LDR", font(150), WHITE, GOLD, clamp01((t - 0.2) / 0.5), blur=14)
        draw_text(c, (VW / 2, 1200), "Light-Dependent Resistor", font(48, "Medium"), GOLD_HI, clamp01((t - 0.5) / 0.5), anchor="mm")
        draw_text(c, (VW / 2, 1330), "ពន្លឺ ↑  →  រេស៊ីស្តង់ ↓", font(64), WHITE, clamp01((t - 1.2) / 0.6), anchor="mm")
    SC._chapter_then(img, lt, "I", "តើ LDR ជាអ្វី?", "What is an LDR?", content)
    S.vignette(img)


def v_module(img, lt, dur):
    a = clamp01(lt / 0.5); k = ease_out_back(clamp01(lt / 0.7))
    add_glow(img, (VW / 2, 760), 560, (60, 110, 190), 0.4 * a)
    plate = S.photo_plate("ldr_and_module", 1000, 540, pad=24)          # whole original slide image
    z = 1.0 + 0.03 * ease(lt / max(1.0, dur))
    pl = plate.resize((int(plate.width * z), int(plate.height * z)), Image.LANCZOS)
    SC.paste_center(img, pl, VW / 2, 760 + (1 - k) * 60, a)
    S.vignette(img)


def v_anatomy(img, lt, dur):
    z = lerp(1.2, 1.5, ease(lt / max(1.0, dur)))
    art = SC.ldr_art(z, 0.35, 0.45)
    R = int(360 * z) // 2
    ry = int(R * lerp(0.42, 1.0, 0.45))
    cx, cy = VW / 2, 820
    paste_alpha(img, art, (cx - art.width / 2, cy - (20 + ry)), 1.0)
    slots = [(270, 300), (810, 300), (270, 1420), (810, 1420), (540, 1560)]
    per = max(0.9, (dur - 1.0) / len(SC.ANATOMY))
    layer = _layer(); d = ImageDraw.Draw(layer)
    for i, (kh, en, (ax, ay), _) in enumerate(SC.ANATOMY):
        t = lt - 0.6 - i * per
        if t < 0:
            continue
        px, py = cx + ax * R, (cy + ay * ry) if ay < 1 else (cy + ry + ay * R * 0.5)
        lx, ly = slots[i]
        k = ease_out(t / 0.5)
        d.line((px, py, lerp(px, lx, k), lerp(py, ly, k)), fill=GOLD + (230,), width=3)
        d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=GOLD_HI + (255,))
        if k >= 1:
            chip = S.keyword(kh, en)
            sc = min(1.0, 500 / chip.width)
            if sc < 1:
                chip = chip.resize((int(chip.width * sc), int(chip.height * sc)), Image.LANCZOS)
            layer.alpha_composite(chip, (int(lx - chip.width / 2), int(ly - chip.height / 2)))
    img.alpha_composite(layer)
    S.vignette(img)


def v_symbol(img, lt, dur):
    layer = _layer(); d = ImageDraw.Draw(layer)
    for j, (cx, cy) in enumerate(((540, 560), (540, 1160))):
        p = ease((lt - j * 0.5) / 1.4)
        SC._stroke(d, [(cx - 300, cy), (cx - 110, cy)], p * 2, WHITE, 8)
        SC._stroke(d, [(cx + 110, cy), (cx + 300, cy)], p * 2 - 1, WHITE, 8)
        if p > 0.2:
            d.ellipse((cx - 160, cy - 160, cx + 160, cy + 160), outline=(255, 255, 255, int(255 * clamp01((p - 0.2) / 0.3))), width=7)
        if j == 0:
            SC._stroke(d, [(cx - 110, cy - 40), (cx + 110, cy - 40), (cx + 110, cy + 40), (cx - 110, cy + 40), (cx - 110, cy - 40)], (p - 0.3) / 0.7, WHITE, 7)
        else:
            zz = [(cx - 110, cy)] + [(cx - 110 + 220 * (i + 0.5) / 6, cy + (-45 if i % 2 == 0 else 45)) for i in range(6)] + [(cx + 110, cy)]
            SC._stroke(d, zz, (p - 0.3) / 0.7, WHITE, 7)
        for n in range(2):
            ap = clamp01((lt - 1.4 - j * 0.3 - n * 0.2) / 0.5)
            if ap > 0:
                sx, sy, ex, ey = cx + 40 + n * 70, cy - 330, cx - 20 + n * 70, cy - 180
                d.line((sx, sy, lerp(sx, ex, ap), lerp(sy, ey, ap)), fill=GOLD_HI + (255,), width=7)
                if ap >= 1:
                    d.polygon([(ex, ey), (ex - 8, ey - 30), (ex + 22, ey - 18)], fill=GOLD_HI + (255,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(layer)
    S.vignette(img)


SLAB_V = dict(x0=60, x1=880, y0=1180, depth=300, sk=140, th=80, gauge=(540, 470), label=(540, 1450), photon_x=(80, 860))


def v_dark(img, lt, dur):
    SC._chapter_then(img, lt, "II", "តើវាដំណើរការយ៉ាងដូចម្តេច?", "How does it work?",
                     lambda c, t: SC._slab(c, "dark", t, dur, SLAB_V))
    S.vignette(img)


def v_light(img, lt, dur):
    SC._slab(img, "light", lt, dur, SLAB_V); S.vignette(img)


def v_back(img, lt, dur):
    SC._slab(img, "back", lt, dur, SLAB_V); S.vignette(img)


def v_uses(img, lt, dur):
    """Carousel: one use case at a time, full width."""
    panels = [(SC._panel_street, "ភ្លើងផ្លូវ", "Streetlight"), (SC._panel_phone, "អេក្រង់ទូរស័ព្ទ", "Auto-brightness"),
              (SC._panel_garden, "ចង្កៀងសួន", "Garden light")]
    per = max(1.2, (dur - 0.3) / 3)
    i = min(2, int(max(0, lt - 0.2) // per))
    t = lt - 0.2 - i * per
    k = ease_out(clamp01(t / 0.5))
    fn, kh, en = panels[i]
    p = fn(lt, clamp01((t - 0.3) / 0.6)).resize((800, 896), Image.LANCZOS)
    paste_alpha(img, p, ((VW - 800) / 2 + (1 - k) * 200, 240), clamp01(t / 0.3))
    if i > 0 and t < 0.5:     # previous panel slides out
        q = panels[i - 1][0](lt, 1.0).resize((800, 896), Image.LANCZOS)
        paste_alpha(img, q, ((VW - 800) / 2 - k * 300, 240), 1 - clamp01(t / 0.4))
    S.put_keyword(img, S.keyword(kh, en), VW / 2, 1290, t, delay=0.2)
    for j in range(3):          # progress dots
        d = ImageDraw.Draw(img)
        x = VW / 2 + (j - 1) * 50
        d.ellipse((x - 10, 1420 - 10, x + 10, 1420 + 10), fill=GOLD if j == i else (70, 90, 120))
    S.vignette(img)


def v_ch3(img, lt, dur):
    S.chapter_card(img, "III", "ពិសោធន៍", "Experiment", lt)
    S.vignette(img)


# ================================================================ lab
def v_parts(img, lt, dur):
    cw, ch = 480, 400
    per = max(0.35, (dur - 1.5) / 6)
    for i, (en, kh) in enumerate(LB.PARTS):
        t = lt - 0.2 - i * per
        if t < 0:
            continue
        r, c = divmod(i, 2)
        x, y = 40 + c * (cw + 40), 200 + r * (ch + 40)
        k = ease_out_back(clamp01(t / 0.55))
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=26, fill=(8, 32, 62, 235), outline=GOLD + (255,), width=3)
        card.alpha_composite(S.photo_plate(LB.PART_PHOTOS[i], cw - 40, 240), (20, 20))
        fk = font(42 if text_w(kh, font(42)) < cw - 30 else 34)
        d.text((cw / 2, 304), kh, font=fk, fill=WHITE, anchor="mm")
        d.text((cw / 2, 356), en, font=font(28, "Medium"), fill=GOLD_HI, anchor="mm")
        paste_alpha(img, card, (x, y + (1 - k) * 60), clamp01(t / 0.3))
    S.vignette(img)


def v_pins(img, lt, dur):
    layer = _layer(); d = ImageDraw.Draw(layer)
    sy = 260
    d.rounded_rectangle((40, sy - 80, 1040, sy + 60), radius=18, fill=(25, 25, 30, 255))
    pins_x = {"GND": 130, "3V": 290, "P0": 450, "P1": 610}
    for name, x in pins_x.items():
        d.rounded_rectangle((x - 60, sy - 50, x + 60, sy + 40), radius=10, fill=(212, 170, 70, 255))
        d.text((x, sy - 5), name, font=font(40), fill=INK, anchor="mm")
    d.text((860, sy - 10), "micro:bit", font=font(46), fill=WHITE, anchor="mm")
    wires = [
        ((220, 40, 40), [(290, sy + 40), (290, 470), (290, 520)], 0.6),
        ((220, 40, 40), [(290, 604), (290, 740), (450, 740)], 1.0),
        ((240, 140, 30), [(450, sy + 40), (450, 420), (560, 420), (560, 740), (450, 740)], 1.6),
        ((150, 155, 170), [(450, 740), (450, 880)], 2.2),
        ((150, 155, 170), [(450, 964), (450, 1060), (130, 1060), (130, sy + 40)], 2.6),
        ((40, 190, 80), [(610, sy + 40), (610, 380), (820, 380), (820, 520)], 3.2),
        ((40, 190, 80), [(820, 604), (820, 760)], 3.6),
        ((150, 155, 170), [(820, 844), (820, 1060), (450, 1060)], 3.9),
    ]
    scale = max(1.0, (dur - 1.0) / 4.6)
    for col, pts, t0 in wires:
        SC._stroke(d, pts, (lt - t0 * scale) / (0.6 * scale), col + (255,), 10)
    if lt > 1.0 * scale:
        d.ellipse((450 - 15, 740 - 15, 450 + 15, 740 + 15), fill=GOLD_HI + (255,))
    for name, (x, y), col, lab in [("R1", (290, 562), (220, 40, 40), "R 1 kohm"), ("LDR", (450, 922), (240, 140, 30), "LDR"),
                                   ("R2", (820, 562), (40, 190, 80), "R 1 kohm"), ("LED", (820, 802), (230, 60, 60), "LED")]:
        d.rounded_rectangle((x - 100, y - 42, x + 100, y + 42), radius=16, fill=(8, 32, 62, 255), outline=col + (255,), width=4)
        d.text((x, y), lab, font=font(34), fill=WHITE, anchor="mm")
    paste_alpha(img, layer, (0, 0), clamp01(lt / 0.4))
    for i, (comp, pin, fn) in enumerate(LB.PINS):
        t = lt - (0.8 + i * 0.9) * scale
        r, c = divmod(i, 2)
        S.put_keyword(img, S.keyword(f"{pin}  ·  {comp}", fn), 290 + c * 500, 1260 + r * 170, t)
    S.vignette(img)


def _block(text, col, w, h=80, hat=False, fs=40):
    im = Image.new("RGBA", (w + 8, h + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = 18 if hat else 0
    if hat:
        d.rounded_rectangle((0, 0, 230, 60), radius=28, fill=col + (255,))
    d.rounded_rectangle((0, top, w, top + h), radius=12, fill=col + (255,))
    d.rectangle((34, top + h - 2, 80, top + h + 7), fill=col + (255,))
    d.text((24, top + h / 2), text, font=font(fs), fill=WHITE, anchor="lm")
    return im


def _pill(text, col, fg=WHITE, fs=36):
    f = font(fs); w = int(text_w(text, f)) + 44
    im = Image.new("RGBA", (w, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 59), radius=30, fill=col + (255,), outline=(255, 255, 255, 120), width=2)
    d.text((w / 2, 30), text, font=f, fill=fg, anchor="mm")
    return im


def v_code(img, lt, dur):
    S.step_card(img, 8, 8, "សរសេរកូដ", lt)
    x0, y0 = 50, 300
    per = max(0.45, (dur - 1.5) / 7)
    rows = [(0, 0, lambda: _block("on start", LB.C_EVENT, 440, hat=True)),
            (1, 110, lambda: _block("show icon", LB.C_BASIC, 400)),
            (0, 270, lambda: _block("forever", LB.C_EVENT, 440, hat=True)),
            (1, 380, None),
            (2, 590, lambda: _block("digital write pin  P1  to  HIGH", LB.C_OUT, 830, fs=38)),
            (1, 700, lambda: _block("else", LB.C_EVENT, 300)),
            (2, 810, lambda: _block("digital write pin  P1  to  LOW", LB.C_OUT, 830, fs=38))]
    for i, (ind, y, build) in enumerate(rows):
        t = lt - 0.3 - i * per
        if t < 0:
            continue
        k = ease_out_back(clamp01(t / 0.5)); a = clamp01(t / 0.3)
        x = x0 + ind * 60 + (1 - k) * -80
        if build is None:      # "if <read analog pin P0> ≥ 200 then" on two rows
            paste_alpha(img, _block("if", LB.C_EVENT, 960, h=190), (x, y0 + y), a)
            cx = x + 90
            for p in (_pill("read analog pin  P0", LB.C_INPUT), _pill("≥", LB.C_LOGIC), _pill("200", (250, 250, 250), INK)):
                paste_alpha(img, p, (cx, y0 + y + 20), clamp01((t - 0.3) / 0.3)); cx += p.width + 14
            draw_text(img, (x + 90, y0 + y + 140), "then", font(40), WHITE, a, anchor="lm")
            if 0.4 < t < 3.0:
                add_glow(img, (x + 400, y0 + y + 60), 280, GOLD_HI, 0.25 * (1 - clamp01((t - 2.2) / 0.8)))
        else:
            paste_alpha(img, build(), (x, y0 + y), a)
    S.put_keyword(img, S.keyword("ងងឹត → P0 ≥ 200 → LED ភ្លឺ", "Dark → P0 high → LED on"), VW / 2, 1430, lt, delay=0.3 + 7 * per)
    S.vignette(img)


def v_recap(img, lt, dur):
    draw_text(img, (VW / 2, 330), "សរុប", font(90), GOLD, clamp01(lt / 0.4), anchor="mm")
    draw_text(img, (VW / 2, 420), "Recap", font(36, "Medium"), SOFT, clamp01(lt / 0.4), anchor="mm")
    per = max(0.7, (dur * 0.6) / 3)
    for i, line in enumerate(LB.RECAP):
        t = lt - 0.5 - i * per
        if t < 0:
            continue
        k = ease_out(t / 0.5); y = 620 + i * 160
        d = ImageDraw.Draw(img)
        d.ellipse((120 - 36, y - 36, 120 + 36, y + 36), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
        SC._stroke(d, [(102, y), (116, y + 15), (142, y - 15)], t / 0.4, INK + (255,), 8)
        draw_text(img, (190 + (1 - k) * 40, y), line, font(54), WHITE, clamp01(t / 0.4), anchor="lm")
    S.put_keyword(img, S.keyword(LB.CHALLENGE, "Try another number!"), VW / 2, 1250, lt - 0.6 - 3 * per)
    S.vignette(img)


def v_endcard(img, lt, dur):
    a = clamp01(lt / 0.5)
    add_glow(img, (VW / 2, 560), 380, GOLD, 0.3 * a)
    k = ease_out_back(clamp01(lt / 0.7))
    badge = S.logo_badge(300)
    sz = max(1, int(300 * k))
    paste_alpha(img, badge.resize((sz, sz)), (VW / 2 - sz / 2, 560 - sz / 2), a)
    lines = LB.endcard_lines()
    glow_text(img, (VW / 2, 840), lines[0], font(96), WHITE, GOLD, clamp01((lt - 0.4) / 0.5), blur=12, strength=0.5)
    draw_text(img, (VW / 2, 940), lines[1], font(44, "Medium"), GOLD_HI, clamp01((lt - 0.5) / 0.5), anchor="mm")
    for i, ln in enumerate(lines[2:]):
        draw_text(img, (VW / 2, 1090 + i * 90), ln, font(50 if i < 2 else 40), WHITE if i < 2 else SOFT,
                  clamp01((lt - 0.9 - i * 0.25) / 0.5), anchor="mm")
    S.vignette(img)


SCENES = {
    "cold_open": v_cold_open, "title": v_title, "outline": v_outline, "what": v_what, "module": v_module,
    "anatomy": v_anatomy, "symbol": v_symbol, "dark": v_dark, "light": v_light, "back": v_back, "uses": v_uses,
    "ch3": v_ch3, "parts": v_parts, "pins": v_pins, "code": v_code, "recap": v_recap, "endcard": v_endcard,
}
