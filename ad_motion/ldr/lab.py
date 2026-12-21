"""Lab scenes: parts, pin map, code blocks, recap, end card.  fn(img, lt, dur)."""
import math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

import style as S
from style import (W, H, GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back, clamp01,
                   paste_alpha, draw_text, text_w, glow_text, add_glow, lerp, mix)
from science import ldr_art, paste_center, _stroke

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from contact import PHONE, EMAIL, WEBSITE, PHONE_LABEL_KH  # noqa: E402

CODE = [(0, "on start"), (1, "show icon"), (0, "forever"), (1, "if read analog pin P0 ≥ 200 then"),
        (2, "digital write pin P1 to HIGH"), (1, "else"), (2, "digital write pin P1 to LOW")]
PINS = [("LDR", "P0", "Analog Input"), ("LED", "P1", "Digital Output"), ("Power", "3V", "Power"), ("Ground", "GND", "Ground")]
PARTS = [("micro:bit", "បន្ទះ micro:bit"), ("Extension Board", "បន្ទះពង្រីក"), ("Resistor 1 kohm × 2", "រេស៊ីស្ទ័រ"),
         ("Breadboard", "បន្ទះភ្ជាប់សៀគ្វី"), ("LDR", "អិលឌីអរ"), ("LED", "អំពូល LED")]
RECAP = ["LDR ប្តូររេស៊ីស្តង់ តាមពន្លឺ", "micro:bit អានតម្លៃនៅ P0", "ងងឹត → LED ភ្លឺ"]
CHALLENGE = "សាកប្តូរ 200 → ?"
ON_SCREEN = [p for pr in PARTS for p in pr] + RECAP + [CHALLENGE, "សិក្សាថិច", "Seksaa Tech", "Analog Input",
             "Digital Output", "Power", "Ground", "GND", "3V", "P0", "P1", "LDR", "LED", "R 1 kohm", "សរុប", "Recap",
             "Light → P0 → LED"]

C_EVENT = (240, 165, 30)
C_LOGIC = (80, 175, 90)
C_INPUT = (150, 90, 210)
C_OUT = (60, 120, 220)
C_BASIC = (30, 110, 200)


# ================================================================ part icons
def _icon_microbit(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * .12, s * .15, s * .88, s * .78), radius=18, fill=(25, 25, 30))
    d.polygon([(s * .12, s * .15), (s * .3, s * .15), (s * .12, s * .3)], fill=(60, 210, 150))
    for r in range(5):
        for c in range(5):
            x, y = s * .38 + c * s * .06, s * .28 + r * s * .07
            d.rectangle((x, y, x + 6, y + 10), fill=(200, 60, 50) if (r, c) in {(1, 1), (1, 3), (3, 0), (3, 4), (4, 1), (4, 2), (4, 3)} else (70, 70, 74))
    d.rectangle((s * .12, s * .72, s * .88, s * .82), fill=(212, 170, 70))
    return im


def _icon_ext(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * .06, s * .3, s * .94, s * .75), radius=14, fill=(30, 30, 36))
    for i, col in enumerate([(220, 60, 60), (60, 100, 220), (40, 40, 44)]):
        d.rectangle((s * .1, s * .36 + i * s * .08, s * .9, s * .41 + i * s * .08), fill=col)
    d.rectangle((s * .1, s * .62, s * .9, s * .7), fill=(200, 200, 205))
    return im


def _icon_res(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((s * .05, s * .5, s * .95, s * .5), fill=(190, 195, 205), width=6)
    d.rounded_rectangle((s * .28, s * .4, s * .72, s * .6), radius=20, fill=(225, 195, 140))
    for i, col in enumerate([(120, 70, 30), (20, 20, 20), (200, 40, 40), (210, 170, 60)]):
        x = s * .34 + i * s * .09
        d.rectangle((x, s * .4, x + 10, s * .6), fill=col)
    return im


def _icon_bb(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * .04, s * .25, s * .96, s * .8), radius=10, fill=(236, 236, 230))
    d.line((s * .08, s * .3, s * .92, s * .3), fill=(220, 60, 60), width=3)
    d.line((s * .08, s * .75, s * .92, s * .75), fill=(60, 90, 220), width=3)
    for r in range(6):
        for c in range(16):
            x, y = s * .09 + c * s * .053, s * .36 + r * s * .06
            d.rectangle((x, y, x + 4, y + 4), fill=(110, 110, 110))
    return im


def _icon_led(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((s * .44, s * .55, s * .44, s * .92), fill=(180, 185, 195), width=6)
    d.line((s * .56, s * .55, s * .56, s * .85), fill=(180, 185, 195), width=6)
    d.rounded_rectangle((s * .32, s * .15, s * .68, s * .58), radius=int(s * .18), fill=(220, 40, 50))
    d.ellipse((s * .38, s * .2, s * .48, s * .32), fill=(255, 160, 160))
    return im


def _icon_ldr(s):
    a = ldr_art(s / 460, 0.2, 0.4)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    im.alpha_composite(a, (int(s / 2 - a.width / 2), int(s * .1)))
    return im


ICONS = [_icon_microbit, _icon_ext, _icon_res, _icon_bb, _icon_ldr, _icon_led]   # drawn fallbacks
PART_PHOTOS = ["microbit", "extension_board", "resistor", "breadboard", "ldr", "led"]   # real photos (slide deck)


def scene_parts(img, lt, dur):
    cw, ch = 500, 380
    per = max(0.35, (dur - 1.5) / 6)
    for i, (en, kh) in enumerate(PARTS):
        t = lt - 0.2 - i * per
        if t < 0:
            continue
        r, c = divmod(i, 3)
        x, y = 160 + c * (cw + 50), 110 + r * (ch + 60)
        k = ease_out_back(clamp01(t / 0.55))
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=26, fill=(8, 32, 62, 235), outline=GOLD + (255,), width=3)
        card.alpha_composite(S.photo_plate(PART_PHOTOS[i], cw - 48, 232), (24, 22))
        d.text((cw / 2, 290), kh, font=font(42), fill=WHITE, anchor="mm")
        d.text((cw / 2, 340), en, font=font(28, "Medium"), fill=GOLD_HI, anchor="mm")
        paste_alpha(img, card, (x, y + (1 - k) * 60), clamp01(t / 0.3))
    S.vignette(img)


# ================================================================ pin map
def _component_box(d, x, y, label, col):
    d.rounded_rectangle((x - 95, y - 42, x + 95, y + 42), radius=16, fill=(8, 32, 62, 255), outline=col + (255,), width=4)
    d.text((x, y), label, font=font(34), fill=WHITE, anchor="mm")


def scene_pins(img, lt, dur):
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    a = clamp01(lt / 0.4)
    # micro:bit edge strip
    sx0, sy = 260, 230
    d.rounded_rectangle((sx0 - 40, sy - 80, sx0 + 1440, sy + 60), radius=18, fill=(25, 25, 30, 255))
    pins_x = {"GND": sx0 + 60, "3V": sx0 + 220, "P0": sx0 + 380, "P1": sx0 + 540}
    for name, x in pins_x.items():
        d.rounded_rectangle((x - 50, sy - 50, x + 50, sy + 40), radius=10, fill=(212, 170, 70, 255))
        d.text((x, sy - 5), name, font=font(36), fill=INK, anchor="mm")
    d.text((sx0 + 1000, sy - 10), "micro:bit", font=font(50), fill=WHITE, anchor="mm")
    # parts
    pos = {"R1": (480, 560), "J": (640, 700), "LDR": (640, 880), "R2": (1100, 560), "LED": (1100, 760)}
    wires = [  # (color, points, start time, label)
        ((220, 40, 40), [(pins_x["3V"], sy + 40), (pins_x["3V"], 470), (480, 470), (480, 518)], 0.6),
        ((220, 40, 40), [(480, 602), (480, 700), (640, 700)], 1.0),
        ((240, 140, 30), [(pins_x["P0"], sy + 40), (pins_x["P0"], 420), (760, 420), (760, 700), (640, 700)], 1.6),
        ((150, 155, 170), [(640, 700), (640, 838)], 2.2),
        ((150, 155, 170), [(640, 922), (640, 990), (pins_x["GND"], 990), (pins_x["GND"], sy + 40)], 2.6),
        ((40, 190, 80), [(pins_x["P1"], sy + 40), (pins_x["P1"], 380), (1100, 380), (1100, 518)], 3.2),
        ((40, 190, 80), [(1100, 602), (1100, 718)], 3.6),
        ((150, 155, 170), [(1100, 802), (1100, 990), (640, 990)], 3.9),
    ]
    scale = max(1.0, (dur - 1.0) / 4.6)
    for col, pts, t0, in [(w[0], w[1], w[2]) for w in wires]:
        _stroke(d, pts, (lt - t0 * scale) / (0.6 * scale), col + (255,), 9)
    for name, (x, y) in pos.items():
        if name == "J":
            if lt > 1.0 * scale:
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=GOLD_HI + (255,))
            continue
        col = {"R1": (220, 40, 40), "LDR": (240, 140, 30), "R2": (40, 190, 80), "LED": (230, 60, 60)}[name]
        _component_box(d, x, y, {"R1": "R 1 kohm", "R2": "R 1 kohm"}.get(name, name), col)
    paste_alpha(img, layer, (0, 0), a)
    # pin function chips on the right
    for i, (comp, pin, fn) in enumerate(PINS):
        t = lt - (0.8 + i * 0.9) * scale
        S.put_keyword(img, S.keyword(f"{pin}  ·  {comp}", fn), 1560, 470 + i * 150, t)
    S.vignette(img)


# ================================================================ code blocks
def _block(text, col, w, h=64, hat=False):
    im = Image.new("RGBA", (w + 8, h + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = 16 if hat else 0
    if hat:
        d.rounded_rectangle((0, 0, 200, 50), radius=24, fill=col + (255,))
    d.rounded_rectangle((0, top, w, top + h), radius=10, fill=col + (255,))
    d.rectangle((30, top + h - 2, 70, top + h + 6), fill=col + (255,))   # puzzle notch
    d.text((22, top + h / 2), text, font=font(34), fill=WHITE, anchor="lm")
    return im


def _pill(text, col):
    f = font(30)
    w = int(text_w(text, f)) + 40
    im = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 49), radius=25, fill=col + (255,), outline=(255, 255, 255, 120), width=2)
    d.text((w / 2, 25), text, font=f, fill=WHITE, anchor="mm")
    return im


def scene_code(img, lt, dur):
    S.step_card(img, 8, 8, "សរសេរកូដ", lt)
    x0, y0 = 220, 170
    per = max(0.45, (dur - 1.5) / 7)
    rows = [  # (indent, y, builder)
        (0, 0, lambda: _block("on start", C_EVENT, 420, hat=True)),
        (1, 90, lambda: _block("show icon", C_BASIC, 380)),
        (0, 230, lambda: _block("forever", C_EVENT, 420, hat=True)),
        (1, 320, None),     # if row (built specially)
        (2, 410, lambda: _block("digital write pin  P1  to  HIGH", C_OUT, 720)),
        (1, 500, lambda: _block("else", C_EVENT, 300)),
        (2, 590, lambda: _block("digital write pin  P1  to  LOW", C_OUT, 720)),
    ]
    for i, (ind, y, build) in enumerate(rows):
        t = lt - 0.3 - i * per
        if t < 0:
            continue
        k = ease_out_back(clamp01(t / 0.5))
        x = x0 + ind * 70 + (1 - k) * -80
        a = clamp01(t / 0.3)
        if build is None:
            b = _block("if", C_EVENT, 1180)
            paste_alpha(img, b, (x, y0 + y), a)
            p1 = _pill("read analog pin  P0", C_INPUT)
            p2 = _pill("≥", C_LOGIC)
            p3 = _pill("200", (240, 240, 240))
            p3d = ImageDraw.Draw(p3); p3d.rounded_rectangle((0, 0, p3.width - 1, 49), radius=25, fill=(250, 250, 250)); p3d.text((p3.width / 2, 25), "200", font=font(30), fill=INK, anchor="mm")
            cx = x + 80
            for p in (p1, p2, p3):
                paste_alpha(img, p, (cx, y0 + y + 7), clamp01((t - 0.3) / 0.3)); cx += p.width + 12
            draw_text(img, (cx + 10, y0 + y + 32), "then", font(34), WHITE, a, anchor="lm")
            if 0.4 < t < 3.0:
                add_glow(img, (x + 400, y0 + y + 32), 260, GOLD_HI, 0.25 * (1 - clamp01((t - 2.2) / 0.8)))
        else:
            paste_alpha(img, build(), (x, y0 + y), a)
    # side note
    S.put_keyword(img, S.keyword("ងងឹត → P0 ≥ 200 → LED ភ្លឺ", "Dark → P0 high → LED on"), 1500, 950, lt, delay=0.3 + 7 * per)
    S.vignette(img)


# ================================================================ recap + end card
def scene_recap(img, lt, dur):
    draw_text(img, (W / 2, 170), "សរុប", font(80), GOLD, clamp01(lt / 0.4), anchor="mm")
    draw_text(img, (W / 2, 245), "Recap", font(34, "Medium"), SOFT, clamp01(lt / 0.4), anchor="mm")
    per = max(0.7, (dur * 0.6) / 3)
    for i, line in enumerate(RECAP):
        t = lt - 0.5 - i * per
        if t < 0:
            continue
        k = ease_out(t / 0.5)
        y = 380 + i * 140
        d = ImageDraw.Draw(img)
        d.ellipse((520 - 34, y - 34, 520 + 34, y + 34), fill=GOLD + (int(255 * clamp01(t / 0.3)),))
        _stroke(d, [(503, y), (516, y + 14), (540, y - 14)], t / 0.4, INK + (255,), 8)
        draw_text(img, (590 + (1 - k) * 40, y), line, font(56), WHITE, clamp01(t / 0.4), anchor="lm")
    t = lt - 0.6 - 3 * per
    S.put_keyword(img, S.keyword(CHALLENGE, "Try another number!"), W / 2, 870, t)
    S.vignette(img)


def endcard_lines():
    return ["សិក្សាថិច", "Seksaa Tech", f"{PHONE_LABEL_KH}: {PHONE}", EMAIL, WEBSITE]


def scene_endcard(img, lt, dur):
    a = clamp01(lt / 0.5)
    add_glow(img, (W / 2, 330), 360, GOLD, 0.3 * a)
    badge = S.logo_badge(260)
    k = ease_out_back(clamp01(lt / 0.7))
    paste_alpha(img, badge.resize((int(260 * k) or 1, int(260 * k) or 1)), (W / 2 - 130 * k, 330 - 130 * k), a)
    lines = endcard_lines()
    glow_text(img, (W / 2, 560), lines[0], font(84), WHITE, GOLD, clamp01((lt - 0.4) / 0.5), blur=12, strength=0.5)
    draw_text(img, (W / 2, 640), lines[1], font(40, "Medium"), GOLD_HI, clamp01((lt - 0.5) / 0.5), anchor="mm")
    for i, ln in enumerate(lines[2:]):
        draw_text(img, (W / 2, 760 + i * 70), ln, font(48 if i < 2 else 38), WHITE if i < 2 else SOFT,
                  clamp01((lt - 0.9 - i * 0.25) / 0.5), anchor="mm")
    S.vignette(img)


SCENES = {"parts": scene_parts, "pins": scene_pins, "code": scene_code, "recap": scene_recap, "endcard": scene_endcard}
