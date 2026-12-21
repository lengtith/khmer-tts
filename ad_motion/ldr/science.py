"""Cinematic science scenes: cold open → chapter I/II → uses → chapter III.  fn(img, lt, dur)."""
import functools, math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import style as S
from style import (W, H, NAVY, GOLD, GOLD_HI, INK, ELECTRON, WHITE, SOFT, font, ease, ease_out, ease_out_back,
                   clamp01, paste_alpha, draw_text, text_w, glow_text, add_glow, lerp, mix)

COPPER = (205, 112, 58)
COPPER_D = (150, 72, 34)
TRACK = (232, 120, 60)
FILM = (58, 60, 66)
SILVER = (205, 210, 220)

ON_SCREEN = ["LDR Sensor", "ឧបករណ៍ចាប់ពន្លឺ", "តើ LDR ជាអ្វី?", "តើវាដំណើរការយ៉ាងដូចម្តេច?", "ពិសោធន៍",
             "What is an LDR?", "How does it work?", "Experiment", "ពន្លឺ ↑  →  រេស៊ីស្តង់ ↓", "Light-Dependent Resistor",
             "LDR", "LDR Module", "រេស៊ីស្តង់", "ohm", "ងងឹត", "ភ្លឺ", "Streetlight", "Auto-brightness", "Garden light",
             "ភ្លើងផ្លូវ", "អេក្រង់ទូរស័ព្ទ", "ចង្កៀងសួន", "ចរន្ត", "I", "II", "III"]
OWN_KEYWORDS = {"anatomy", "uses", "cold_open", "title"}   # these scenes place their own labels


# ================================================================ the LDR, pseudo-3D
@functools.lru_cache(maxsize=64)
def _ldr_art(size, light_q, tilt_q):
    light, tilt = light_q / 20, tilt_q / 20
    R = size // 2
    ry = int(R * lerp(0.42, 1.0, tilt))          # tilt 0 = low 3/4 view, 1 = straight top view
    thick = int(R * 0.22 * (1 - tilt) + 4)
    leg = int(R * 1.5 * (1 - tilt * 0.8))
    Wd, Hd = size + 40, ry * 2 + thick + leg + 40
    img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = Wd // 2, 20 + ry
    # legs
    for dx in (-R * 0.42, R * 0.42):
        d.rounded_rectangle((cx + dx - 7, cy, cx + dx + 7, cy + thick + leg), radius=6, fill=(170, 175, 185, 255))
        d.line((cx + dx - 3, cy, cx + dx - 3, cy + thick + leg), fill=(225, 230, 240, 255), width=3)
    # side band (thickness)
    for i in range(thick, 0, -1):
        d.ellipse((cx - R, cy - ry + i, cx + R, cy + ry + i), fill=mix(COPPER_D, COPPER, 1 - i / max(1, thick)) + (255,))
    # top face: ceramic rim + dark film
    d.ellipse((cx - R, cy - ry, cx + R, cy + ry), fill=COPPER + (255,))
    rr, rry = int(R * 0.86), int(ry * 0.86)
    d.ellipse((cx - rr, cy - rry, cx + rr, cy + rry), fill=FILM + (255,))
    # serpentine photoconductive track
    n = 7
    track = mix(TRACK, GOLD_HI, light)
    pts = []
    for i in range(n):
        y = cy - rry * 0.72 + i * (rry * 1.44 / (n - 1))
        half = rr * math.sqrt(max(0.0, 1 - ((y - cy) / max(1, rry)) ** 2)) * 0.78
        xs = (cx - half, cx + half) if i % 2 == 0 else (cx + half, cx - half)
        pts += [(xs[0], y), (xs[1], y)]
    d.line(pts, fill=track + (255,), width=max(4, int(R * 0.09)), joint="curve")
    # electrode pads
    for sx in (-1, 1):
        px = cx + sx * rr * 0.62
        d.ellipse((px - R * 0.1, cy - rry * 0.1 - 6, px + R * 0.1, cy + rry * 0.1 - 6), fill=(140, 142, 150, 255))
        d.ellipse((px - R * 0.1, cy - rry * 0.1 - 12, px + R * 0.1, cy + rry * 0.1 - 12), fill=SILVER + (255,))
    # clear coating highlight
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((cx - R * 0.7, cy - ry * 0.85, cx + R * 0.1, cy - ry * 0.35), fill=(255, 255, 255, 60))
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(R * 0.08)))
    if light > 0:
        g = S.glow(int(R * 1.3), GOLD_HI, round(0.55 * light, 2))
        img.alpha_composite(g.crop((0, 0, g.width, g.height)).resize((Wd, int(Wd * 0.8))), (0, max(0, cy - int(Wd * 0.4))))
    return img


def ldr_art(scale, light, tilt):
    """Pseudo-3D LDR (disc centre at (w/2, 20 + ry)). scale 1 ≈ 360 px disc."""
    return _ldr_art(int(360 * scale) // 2 * 2, int(round(clamp01(light) * 20)), int(round(clamp01(tilt) * 20)))


def paste_center(img, art, cx, cy, alpha=1.0):
    paste_alpha(img, art, (cx - art.width / 2, cy - art.height / 2), alpha)


def rays(img, cx, cy, n, length, color, a, t, spread=math.pi * 2, start=0.0, width=6):
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(n):
        ang = start + spread * i / n + 0.08 * math.sin(t + i)
        L = length * (0.7 + 0.3 * math.sin(t * 1.3 + i * 1.7))
        d.line((cx, cy, cx + L * math.cos(ang), cy + L * math.sin(ang)), fill=color + (int(70 * a),), width=width)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(10)))


# ================================================================ chapter cards
def _chapter_then(img, lt, num, kh, en, content):
    """Chapter card for the first 1.7 s, then the scene content (with its own clock starting at 0)."""
    if lt < 1.9:
        a = 1 - clamp01((lt - 1.45) / 0.45)
        layer = S.background(lt) if a < 1 else img
        tmp = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
        S.chapter_card(tmp, num, kh, en, lt)
        paste_alpha(img, tmp, (0, 0), a)
    if lt > 1.5:
        tmp = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
        content(tmp, lt - 1.5)
        paste_alpha(img, tmp, (0, 0), clamp01((lt - 1.5) / 0.4))


# ================================================================ scenes
def _skyline(seed=3):
    rng = np.random.default_rng(seed)
    blds, x = [], -20
    while x < W:
        w = int(rng.uniform(70, 170)); h = int(rng.uniform(120, 380))
        blds.append((x, w, h, [(int(rng.uniform(0, 1) * 1000)) for _ in range(12)]))
        x += w + int(rng.uniform(4, 20))
    return blds


_BLDS = _skyline()


def scene_cold_open(img, lt, dur):
    k = ease(lt / max(1.0, dur * 0.55))                  # dusk -> night
    top = mix((255, 150, 90), (6, 16, 40), k)
    bot = mix((255, 205, 140), (14, 34, 70), k)
    g = np.linspace(0, 1, H)[:, None, None]
    sky = (np.array(top) * (1 - g) + np.array(bot) * g).repeat(W, 1).astype(np.uint8)
    img.paste(Image.fromarray(sky, "RGB").convert("RGBA"))
    # sun sinking
    add_glow(img, (1300, 640 + 300 * k), 320, (255, 190, 110), 0.8 * (1 - k))
    # stars
    if k > 0.4:
        layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        rng = np.random.default_rng(11)
        for _ in range(140):
            x, y, s = rng.uniform(0, W), rng.uniform(0, 520), rng.uniform(1, 2.6)
            a = int(255 * clamp01((k - 0.4) / 0.4) * (0.5 + 0.5 * math.sin(lt * 2 + x)))
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, a))
        img.alpha_composite(layer)
    # skyline with windows lighting up
    d = ImageDraw.Draw(img)
    base = 840
    for (x, w, h, wins) in _BLDS:
        d.rectangle((x, base - h, x + w, base), fill=mix((70, 50, 70), (8, 14, 30), k))
        for j, r in enumerate(wins):
            if r / 1000 < k * 0.9:
                wx = x + 14 + (j % 3) * (w - 28) / 3
                wy = base - h + 24 + (j // 3) * 50
                if wy < base - 20:
                    d.rectangle((wx, wy, wx + 14, wy + 20), fill=(255, 210, 120))
    # road
    d.rectangle((0, base, W, H), fill=mix((60, 55, 65), (10, 14, 24), k))
    for i in range(8):
        x = (i * 300 - lt * 120) % (W + 300) - 150
        d.rectangle((x, 960, x + 140, 972), fill=(200, 190, 160, 255))
    # streetlight
    px = 1500
    d.rectangle((px - 9, 360, px + 9, base + 40), fill=(30, 36, 48))
    d.line((px, 370, px - 210, 330), fill=(30, 36, 48), width=14)
    d.rounded_rectangle((px - 300, 312, px - 160, 350), radius=12, fill=(40, 46, 60))
    # tiny LDR "eye" on top of the pole
    d.ellipse((px - 14, 344, px + 14, 372), fill=COPPER)
    on_t = dur * 0.6
    flick = lt > on_t and (lt - on_t > 0.5 or int(lt * 18) % 3 != 0)
    if flick:
        a = clamp01((lt - on_t) / 0.6)
        cone = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
        ImageDraw.Draw(cone).polygon([(px - 290, 350), (px - 170, 350), (px + 40, base + 60), (px - 520, base + 60)],
                                     fill=(255, 210, 120, int(110 * a)))
        img.alpha_composite(cone.filter(ImageFilter.GaussianBlur(26)))
        add_glow(img, (px - 230, 345), 160, GOLD_HI, 0.9 * a)
        add_glow(img, (px - 230, base + 40), 340, (255, 200, 120), 0.35 * a)
    # LDR highlight + question
    if lt > dur * 0.25:
        S.gold_ring(img, (px, 358), lt - dur * 0.25, r=30)
    S.put_keyword(img, S.keyword("ងងឹត ឬភ្លឺ?", "How does it know?"), W / 2, 150, lt, delay=dur * 0.3)
    S.vignette(img)


def scene_title(img, lt, dur):
    a = clamp01(lt / 0.6)
    rays(img, W / 2, 400, 18, 520, GOLD_HI, a, lt * 0.6)
    add_glow(img, (W / 2, 420), 380, GOLD, 0.35 * a)
    art = ldr_art(0.95, 0.4 + 0.4 * math.sin(lt * 1.2) ** 2, 0.35)
    paste_center(img, art, W / 2, 430 + (1 - ease_out(lt / 1.0)) * 60, a)
    k = clamp01((lt - 0.5) / 0.6)
    glow_text(img, (W / 2, 760), "LDR Sensor", font(120), WHITE, GOLD, k, blur=16)
    draw_text(img, (W / 2, 860), "ឧបករណ៍ចាប់ពន្លឺ", font(56), GOLD_HI, clamp01((lt - 0.9) / 0.5), anchor="mm")
    badge = S.logo_badge(110)
    paste_alpha(img, badge, (W - 170, 50), clamp01((lt - 1.2) / 0.5))
    draw_text(img, (W - 190, 105), "សិក្សាថិច", font(40), WHITE, clamp01((lt - 1.3) / 0.5), anchor="rm")
    if 0.8 < lt < 2.6:
        add_glow(img, (lerp(-300, W + 300, ease((lt - 0.8) / 1.8)), 770), 300, GOLD_HI, 0.25)
    S.vignette(img)


def _icon(kind, size, t):
    ic = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    c = size / 2
    if kind == 0:
        art = ldr_art(size / 520, 0.3, 0.4)
        ic.alpha_composite(art.resize((int(art.width * 0.9), int(art.height * 0.9))), (int(c - art.width * 0.45), 4))
    elif kind == 1:
        for i in range(5):
            x = 30 + i * (size - 60) / 4
            d.line((x - 30, 10 + (i % 2) * 20, x + 10, 80 + (i % 2) * 20), fill=GOLD_HI, width=6)
        for j in range(6):
            x = (j * 47 + t * 60) % (size - 40) + 20
            d.ellipse((x - 9, size * 0.7 - 9, x + 9, size * 0.7 + 9), fill=ELECTRON)
    else:
        d.rounded_rectangle((20, size * 0.35, size - 20, size - 20), radius=14, fill=(235, 235, 228))
        for r in range(4):
            for q in range(9):
                d.ellipse((38 + q * (size - 76) / 8 - 4, size * 0.45 + r * 26 - 4, 38 + q * (size - 76) / 8 + 4, size * 0.45 + r * 26 + 4), fill=(120, 120, 120))
        d.line((50, size * 0.47, 50, 30, size - 60, 30, size - 60, size * 0.55), fill=(60, 200, 90), width=6)
    return ic


def scene_outline(img, lt, dur):
    items = [("I", "តើ LDR ជាអ្វី?", "What is an LDR?"), ("II", "តើវាដំណើរការយ៉ាងដូចម្តេច?", "How does it work?"),
             ("III", "ពិសោធន៍", "Experiment")]
    cw, ch, gap = 520, 560, 50
    x0 = (W - (3 * cw + 2 * gap)) / 2
    for i, (num, kh, en) in enumerate(items):
        delay = 0.35 + i * 0.6 * max(1.0, dur / 9)
        k = ease_out_back(clamp01((lt - delay) / 0.6))
        a = clamp01((lt - delay) / 0.35)
        if a <= 0:
            continue
        x, y = x0 + i * (cw + gap), 250 + (1 - k) * 80
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=30, fill=(8, 32, 62, 230), outline=GOLD + (255,), width=3)
        d.text((40, 60), num, font=font(72), fill=GOLD, anchor="lm")
        card.alpha_composite(_icon(i, 240, lt), (cw // 2 - 120, 110))
        fk = font(44 if text_w(kh, font(44)) < cw - 60 else 34)
        d.text((cw / 2, 420), kh, font=fk, fill=WHITE, anchor="mm")
        d.text((cw / 2, 490), en, font=font(30, "Medium"), fill=SOFT, anchor="mm")
        paste_alpha(img, card, (x, y), a)
    S.vignette(img)


def scene_what(img, lt, dur):
    def content(c, t):
        art = S.photo("ldr", 680)                                  # real photo from the slide deck
        add_glow(c, (560, 470), 380, (60, 110, 190), 0.5)
        add_glow(c, (600, 420), 200, GOLD_HI, 0.18 + 0.12 * math.sin(t * 1.5) ** 2)
        paste_center(c, art, 560, 500 + 12 * math.sin(t * 1.1), clamp01(t / 0.5))
        glow_text(c, (1340, 330), "LDR", font(150), WHITE, GOLD, clamp01((t - 0.2) / 0.5), blur=14)
        draw_text(c, (1340, 450), "Light-Dependent Resistor", font(48, "Medium"), GOLD_HI, clamp01((t - 0.5) / 0.5), anchor="mm")
        k = clamp01((t - 1.2) / 0.6)
        draw_text(c, (1340, 590), "ពន្លឺ ↑  →  រេស៊ីស្តង់ ↓", font(64), WHITE, k, anchor="mm")
    _chapter_then(img, lt, "I", "តើ LDR ជាអ្វី?", "What is an LDR?", content)
    S.vignette(img)


def _module(scale=1.0):
    w, h = int(520 * scale), int(250 * scale)
    m = Image.new("RGBA", (w + 200, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((120, 20, 120 + w, 20 + h), radius=18, fill=(22, 80, 170, 255), outline=(10, 50, 120, 255), width=4)
    for i in range(3):
        y = 20 + h * (0.3 + i * 0.2)
        d.rectangle((120 + w, y - 8, 120 + w + 70, y + 8), fill=(200, 170, 60))
        d.rectangle((120 + w - 40, y - 18, 120 + w, y + 18), fill=(25, 25, 30))
    d.rectangle((120 + w * 0.35, 20 + h * 0.25, 120 + w * 0.55, 20 + h * 0.55), fill=(40, 120, 220), outline=(220, 220, 230), width=3)
    d.ellipse((120 + w * 0.42, 20 + h * 0.32, 120 + w * 0.48, 20 + h * 0.45), fill=(240, 240, 240))
    d.rectangle((120 + w * 0.62, 20 + h * 0.6, 120 + w * 0.82, 20 + h * 0.85), fill=(20, 20, 24))
    art = ldr_art(0.36 * scale, 0.3, 0.9)
    art = art.rotate(90, expand=True)
    m.alpha_composite(art, (0, int(20 + h / 2 - art.height / 2)))
    return m


def scene_module(img, lt, dur):
    """The slide's original LDR + LDR-module photo, shown whole (never cropped)."""
    a = clamp01(lt / 0.5)
    k = ease_out_back(clamp01(lt / 0.7))
    add_glow(img, (W / 2, 470), 620, (60, 110, 190), 0.4 * a)
    plate = S.photo_plate("ldr_and_module", 1400, 760, pad=30)
    z = 1.0 + 0.03 * ease(lt / max(1.0, dur))              # gentle push-in of the whole plate (no crop)
    pl = plate.resize((int(plate.width * z), int(plate.height * z)), Image.LANCZOS)
    paste_center(img, pl, W / 2, 470 + (1 - k) * 60, a)
    S.vignette(img)


ANATOMY = [  # (khmer, english, anchor on the art (relative to disc centre, in R units), label side)
    ("សារធាតុប្រែប្រួលនឹងពន្លឺ", "Photoconductive track", (-0.1, -0.35), "L"),
    ("អេឡិចត្រូត", "Electrodes", (0.53, -0.08), "R"),
    ("មូលដ្ឋានសេរ៉ាមិច", "Ceramic base", (-0.9, 0.25), "L"),
    ("ស្រទាប់ថ្លា", "Clear coating", (-0.35, -0.6), "R"),
    ("ជើងខ្សែ", "Wire leads", (0.42, 1.25), "R"),
]


def scene_anatomy(img, lt, dur):
    z = lerp(1.15, 1.6, ease(lt / max(1.0, dur)))
    art = ldr_art(z, 0.35, 0.45)
    R = int(360 * z) // 2
    ry = int(R * lerp(0.42, 1.0, 0.45))
    cx, cy = W / 2, 430
    paste_alpha(img, art, (cx - art.width / 2, cy - (20 + ry)), 1.0)
    per = max(0.9, (dur - 1.0) / len(ANATOMY))
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, (kh, en, (ax, ay), side) in enumerate(ANATOMY):
        t = lt - 0.6 - i * per
        if t < 0:
            continue
        px, py = cx + ax * R, cy + ay * ry if ay < 1 else cy + ry + ay * R * 0.5
        lx = 330 if side == "L" else W - 330
        ly = 230 + i * 150
        k = ease_out(t / 0.5)
        ex, ey = lerp(px, lx, k), lerp(py, ly, k)
        d.line((px, py, ex, ey), fill=GOLD + (230,), width=3)
        d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=GOLD_HI + (255,))
        if k >= 1:
            chip = S.keyword(kh, en)
            layer.alpha_composite(chip, (int(lx - chip.width / 2), int(ly - chip.height / 2)))
    paste_alpha(img, layer, (0, 0), 1.0)
    S.vignette(img)


def _stroke(d, pts, prog, color, width):
    """Draw a polyline up to fraction prog of its length."""
    segs = list(zip(pts, pts[1:]))
    total = sum(math.dist(a, b) for a, b in segs)
    left = total * clamp01(prog)
    for a, b in segs:
        L = math.dist(a, b)
        if left <= 0:
            break
        if L == 0:
            continue
        f = min(1, left / L)
        d.line((a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)), fill=color, width=width)
        left -= L


def scene_symbol(img, lt, dur):
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for j, cx in enumerate((620, 1300)):
        p = ease((lt - j * 0.5) / 1.4)
        cy = 520
        _stroke(d, [(cx - 300, cy), (cx - 110, cy)], p * 2, WHITE, 8)
        _stroke(d, [(cx + 110, cy), (cx + 300, cy)], p * 2 - 1, WHITE, 8)
        if p > 0.2:
            d.ellipse((cx - 160, cy - 160, cx + 160, cy + 160), outline=(255, 255, 255, int(255 * clamp01((p - 0.2) / 0.3))), width=7)
        if j == 0:
            _stroke(d, [(cx - 110, cy - 40), (cx + 110, cy - 40), (cx + 110, cy + 40), (cx - 110, cy + 40), (cx - 110, cy - 40)], (p - 0.3) / 0.7, WHITE, 7)
        else:
            zz = [(cx - 110, cy)] + [(cx - 110 + 220 * (i + 0.5) / 6, cy + (-45 if i % 2 == 0 else 45)) for i in range(6)] + [(cx + 110, cy)]
            _stroke(d, zz, (p - 0.3) / 0.7, WHITE, 7)
        # light arrows
        for n in range(2):
            ap = clamp01((lt - 1.4 - j * 0.3 - n * 0.2) / 0.5)
            if ap > 0:
                sx, sy = cx + 40 + n * 70, cy - 330
                ex, ey = cx - 20 + n * 70, cy - 180
                mx, my = lerp(sx, ex, ap), lerp(sy, ey, ap)
                d.line((sx, sy, mx, my), fill=GOLD_HI + (255,), width=7)
                if ap >= 1:
                    d.polygon([(ex, ey), (ex - 8, ey - 30), (ex + 22, ey - 18)], fill=GOLD_HI + (255,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(layer)
    S.vignette(img)


# ---------------------------------------------------------------- how it works (macro slab)
_rng = np.random.default_rng(5)
ATOMS = [(x, y) for y in range(0, 4) for x in range(0, 11)]
EL = [(float(_rng.uniform(0, 6.28)), float(_rng.uniform(0.6, 1.4))) for _ in ATOMS]


def gauge_ohms(scene, lt):
    hi, lo = 1_000_000.0, 500.0
    if scene == "dark":
        return hi
    if scene == "light":
        return math.exp(lerp(math.log(hi), math.log(lo), ease((lt - 0.8) / 2.0)))
    if scene == "back":
        return math.exp(lerp(math.log(lo), math.log(hi), ease((lt - 0.6) / 2.2)))
    return hi


def _freed(scene, lt):
    if scene == "dark":
        return 0.0
    if scene == "light":
        return ease((lt - 0.6) / 1.6)
    return 1 - ease((lt - 0.4) / 1.8)


def _fmt_ohm(v):
    if v >= 999_500:
        return f"{v / 1e6:.1f} M ohm"
    if v >= 1e3:
        return f"{v / 1e3:.0f} k ohm"
    return f"{v:.0f} ohm"


def _gauge(img, cx, cy, r, ohms, a=1.0):
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((cx - r - 40, cy - r - 70, cx + r + 40, cy + 120), radius=26, fill=(6, 26, 52, 235), outline=GOLD + (255,), width=3)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(60, 80, 110), width=18)
    k = clamp01((math.log10(ohms) - math.log10(500)) / (6 - math.log10(500)))
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 180 + 180 * k, fill=GOLD_HI, width=18)
    ang = math.pi + math.pi * k
    d.line((cx, cy, cx + (r - 30) * math.cos(ang), cy + (r - 30) * math.sin(ang)), fill=WHITE, width=8)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=WHITE)
    d.text((cx, cy - r - 40), "រេស៊ីស្តង់", font=font(36), fill=WHITE, anchor="mm")
    d.text((cx, cy + 60), _fmt_ohm(ohms), font=font(44), fill=GOLD_HI, anchor="mm")
    paste_alpha(img, layer, (0, 0), a)


SLAB_H = dict(x0=260, x1=1300, y0=560, depth=260, sk=160, th=90, gauge=(1620, 430), label=(1620, 770), photon_x=(300, 1100))


def _slab(img, scene, lt, dur, geo=None):
    g = geo or SLAB_H
    freed = _freed(scene, lt)
    light = freed
    # slab geometry (top face parallelogram + front face)
    x0, x1, y0 = g["x0"], g["x1"], g["y0"]
    depth, sk, th = g["depth"], g["sk"], g["th"]
    top = [(x0 + sk, y0 - depth), (x1 + sk, y0 - depth), (x1, y0), (x0, y0)]
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(top, fill=mix((40, 70, 110), (90, 120, 150), light * 0.6) + (240,))
    d.polygon([(x0, y0), (x1, y0), (x1, y0 + th), (x0, y0 + th)], fill=(20, 40, 70, 250))
    d.polygon([(x1, y0), (x1 + sk, y0 - depth), (x1 + sk, y0 - depth + th), (x1, y0 + th)], fill=(14, 30, 56, 250))
    # electrodes at both ends
    for ex in (x0 + 30, x1 - 60):
        d.polygon([(ex + sk, y0 - depth), (ex + sk + 30, y0 - depth), (ex + 30, y0), (ex, y0)], fill=SILVER + (255,))
    img.alpha_composite(layer)
    # atoms + electrons
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, (ax, ay) in enumerate(ATOMS):
        u, v = (ax + 0.5) / 11, (ay + 0.5) / 4
        px = lerp(x0 + 110, x1 - 110, u) + sk * (1 - v)
        py = y0 - depth * (1 - v)
        d.ellipse((px - 16, py - 10, px + 16, py + 10), fill=(150, 165, 190, 255))
        ph, sp = EL[i]
        if (i * 0.618) % 1 < freed:     # this electron is free: drifts toward + electrode (current)
            drift = (lt * 140 * sp + i * 97) % (x1 - x0 - 200)
            ex = x0 + 100 + drift + sk * (1 - v)
            ey = py + 14 * math.sin(lt * 3 + ph)
            S.add_glow(layer, (ex, ey), 26, ELECTRON, 0.8)
        else:                                 # bound: jiggles around its atom
            ex = px + 20 * math.cos(lt * 4 * sp + ph)
            ey = py + 10 * math.sin(lt * 4 * sp + ph)
        d.ellipse((ex - 8, ey - 8, ex + 8, ey + 8), fill=ELECTRON + (255,))
    img.alpha_composite(layer)
    # photons
    if light > 0.02:
        layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for j in range(26):
            ph = (lt * 0.9 + j * 0.137) % 1.0
            sx = g["photon_x"][0] + (j * 173) % g["photon_x"][1]
            px, py = sx + 260 * ph, (y0 - depth - 500) + 620 * ph
            d.line((px - 60 * 0.6, py - 60, px, py), fill=GOLD_HI + (int(230 * light),), width=5)
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(2)))
        add_glow(img, ((x0 + x1) / 2, y0 - depth - 160), 520, GOLD_HI, 0.25 * light)
    # current arrow under slab
    if freed > 0.3:
        a = clamp01((freed - 0.3) / 0.4)
        y = y0 + th + 60
        d = ImageDraw.Draw(img)
        d.line((x0 + 100, y, x1 - 120, y), fill=ELECTRON + (int(255 * a),), width=6)
        d.polygon([(x1 - 120, y - 16), (x1 - 80, y), (x1 - 120, y + 16)], fill=ELECTRON + (int(255 * a),))
        draw_text(img, ((x0 + x1) / 2, y + 44), "ចរន្ត", font(36), ELECTRON, a, anchor="mm")
    _gauge(img, g["gauge"][0], g["gauge"][1], 170, gauge_ohms(scene, lt))
    lab = "ភ្លឺ" if light > 0.5 else "ងងឹត"
    draw_text(img, g["label"], lab, font(54), GOLD_HI if light > 0.5 else SOFT, 1.0, anchor="mm")


def scene_dark(img, lt, dur):
    def content(c, t):
        _slab(c, "dark", t, dur)
    _chapter_then(img, lt, "II", "តើវាដំណើរការយ៉ាងដូចម្តេច?", "How does it work?", content)
    S.vignette(img)


def scene_light(img, lt, dur):
    _slab(img, "light", lt, dur)
    S.vignette(img)


def scene_back(img, lt, dur):
    _slab(img, "back", lt, dur)
    S.vignette(img)


# ---------------------------------------------------------------- uses
def _panel_street(t, a):
    p = Image.new("RGBA", (500, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 499, 559), radius=28, fill=(6, 16, 36, 255))
    d.rectangle((0, 440, 500, 560), fill=(18, 22, 32))
    d.rectangle((300, 120, 314, 440), fill=(60, 66, 80)); d.line((307, 126, 180, 100), fill=(60, 66, 80), width=10)
    d.rounded_rectangle((120, 88, 220, 112), radius=8, fill=(80, 86, 100))
    cone = Image.new("RGBA", p.size, (0, 0, 0, 0))
    ImageDraw.Draw(cone).polygon([(125, 110), (215, 110), (330, 450), (20, 450)], fill=(255, 210, 120, int(120 * a)))
    p.alpha_composite(cone.filter(ImageFilter.GaussianBlur(16)))
    S.add_glow(p, (170, 108), 90, GOLD_HI, 0.9 * a)
    return p


def _panel_phone(t, a):
    p = Image.new("RGBA", (500, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 499, 559), radius=28, fill=(6, 16, 36, 255))
    br = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.6))
    d.rounded_rectangle((150, 50, 350, 510), radius=34, fill=(20, 20, 26))
    d.rounded_rectangle((164, 70, 336, 490), radius=22, fill=mix((30, 40, 60), (210, 225, 245), br))
    d.rounded_rectangle((190, 250, 310, 268), radius=9, fill=(80, 90, 110))
    d.rounded_rectangle((190, 250, 190 + 120 * br, 268), radius=9, fill=GOLD)
    S.add_glow(p, (250, 150), 60, GOLD_HI, 0.7 * a)   # sensor near the camera
    return p


def _panel_garden(t, a):
    p = Image.new("RGBA", (500, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 499, 559), radius=28, fill=(6, 16, 36, 255))
    d.rectangle((0, 420, 500, 560), fill=(14, 40, 26))
    for i in range(12):
        x = 20 + i * 40; d.polygon([(x, 430), (x + 12, 360 - (i % 3) * 20), (x + 24, 430)], fill=(24, 70, 40))
    d.rectangle((242, 300, 258, 440), fill=(50, 50, 56))
    d.rounded_rectangle((220, 250, 280, 300), radius=10, fill=(230, 210, 150) if a > 0.5 else (90, 90, 96))
    S.add_glow(p, (250, 275), 120, GOLD_HI, 0.8 * a)
    return p


def scene_uses(img, lt, dur):
    panels = [(_panel_street, "ភ្លើងផ្លូវ", "Streetlight"), (_panel_phone, "អេក្រង់ទូរស័ព្ទ", "Auto-brightness"),
              (_panel_garden, "ចង្កៀងសួន", "Garden light")]
    per = max(0.8, (dur - 1.0) / 3)
    for i, (fn, kh, en) in enumerate(panels):
        t = lt - 0.2 - i * per
        if t < 0:
            continue
        k = ease_out_back(clamp01(t / 0.6))
        p = fn(lt, clamp01((t - 0.4) / 0.6))
        x = 160 + i * 560
        paste_alpha(img, p, (x, 170 + (1 - k) * 80), clamp01(t / 0.35))
        S.put_keyword(img, S.keyword(kh, en), x + 250, 840, t, delay=0.3)
    S.vignette(img)


def scene_ch3(img, lt, dur):
    S.chapter_card(img, "III", "ពិសោធន៍", "Experiment", lt)
    S.vignette(img)


SCENES = {
    "cold_open": scene_cold_open, "title": scene_title, "outline": scene_outline, "what": scene_what,
    "module": scene_module, "anatomy": scene_anatomy, "symbol": scene_symbol, "dark": scene_dark,
    "light": scene_light, "back": scene_back, "uses": scene_uses, "ch3": scene_ch3,
}
