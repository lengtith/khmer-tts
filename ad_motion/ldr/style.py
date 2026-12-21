"""16:9 cinematic brand kit for the LDR lesson (Seksaa navy + gold)."""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "margin"))
from scenes import font, ease, ease_out, ease_out_back, clamp01, paste_alpha, draw_text, text_w  # noqa: E402,F401

W, H, FPS = 1920, 1080, 30
NAVY = (8, 43, 81)
GOLD = (233, 162, 48)
GOLD_HI = (255, 214, 130)
INK = (4, 18, 38)
ELECTRON = (90, 170, 255)
WHITE = (255, 255, 255)
SOFT = (170, 190, 215)       # secondary text on dark
LOGO = D.parent / "assets" / "seksaa_logo.jpg"


@functools.lru_cache(maxsize=1)
def _cmap():
    from fontTools.ttLib import TTFont
    return set(TTFont(str(D.parent / "fonts" / "KantumruyPro.ttf")).getBestCmap())


def missing_glyphs(text):
    """Characters the brand font cannot draw (whitespace ignored)."""
    return sorted({c for c in text if not c.isspace() and ord(c) not in _cmap()})


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- glow sprites
@functools.lru_cache(maxsize=None)
def glow(radius, color, strength=1.0, power=1.8):
    size = radius * 2
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.sqrt((xx - radius) ** 2 + (yy - radius) ** 2) / radius
    a = np.clip(1 - r, 0, 1) ** power * strength
    arr = np.zeros((size, size, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def add_glow(img, xy, radius, color, strength=1.0, power=1.8):
    g = glow(int(radius), tuple(color), round(float(strength), 2), power)
    img.alpha_composite(g, (int(xy[0] - radius), int(xy[1] - radius)))


# ---------------------------------------------------------------- background
STEP_Y = 40          # top of the step card (vertical: below FB's top bar)


def set_canvas(w, h):
    """Switch every style helper to a w×h canvas (1920x1080 lesson, 1080x1920 vertical)."""
    global W, H, STEP_Y
    W, H = w, h
    STEP_Y = 40 if w > h else 140


@functools.lru_cache(maxsize=None)
def _base_wh(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.75)) ** 2)
    k = np.clip(r, 0, 1)[..., None] ** 1.3
    arr = np.array(NAVY, np.float32) * (1 - k) + np.array(INK, np.float32) * k
    # faint blueprint grid
    grid = ((xx % 80 < 1.2) | (yy % 80 < 1.2)) * (1 - np.clip(r, 0, 1)) * 10
    arr = np.clip(arr + grid[..., None] * np.array([0.6, 0.9, 1.4]), 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def _base():
    return _base_wh(W, H)


_rng = np.random.default_rng(7)
_DUST = [(float(_rng.uniform(0, 1)), float(_rng.uniform(0, 1)), float(_rng.uniform(1.0, 3.2)),
          float(_rng.uniform(6, 22)), float(_rng.uniform(0, 6.28))) for _ in range(70)]


def background(t):
    img = _base().copy()
    for i, (cx, cy, r) in enumerate([(W * 0.2, H * 0.24, 520), (W * 0.83, H * 0.8, 600)]):
        dx, dy = 60 * math.sin(t * 0.21 + i * 2), 40 * math.cos(t * 0.17 + i)
        add_glow(img, (cx + dx, cy + dy), r, (30, 90, 160) if i else (60, 70, 120), 0.35)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y, s, sp, ph in _DUST:
        yy = (y * H - t * sp) % H
        xx = x * W + 14 * math.sin(t * 0.3 + ph)
        a = int(60 + 50 * math.sin(t * 0.8 + ph))
        d.ellipse((xx - s, yy - s, xx + s, yy + s), fill=(200, 215, 240, a))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1.2)))
    return img


@functools.lru_cache(maxsize=None)
def _vig_wh(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a = np.clip((r - 0.75) / 0.7, 0, 1) ** 1.5 * 170
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _vig():
    return _vig_wh(W, H)


def vignette(img):
    img.alpha_composite(_vig())


# ---------------------------------------------------------------- text helpers
def glow_text(img, xy, text, f, fill=WHITE, glow_color=GOLD, alpha=1.0, anchor="mm", blur=10, strength=0.8):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=tuple(glow_color) + (int(255 * alpha * strength),), anchor=anchor)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    draw_text(img, xy, text, f, fill, alpha, anchor)


def keyword(kh, en=None):
    """Gold-edged glass chip: Khmer line with an optional small English line."""
    fk, fe = font(44), font(26, "Medium")
    w = int(max(text_w(kh, fk), text_w(en, fe) if en else 0)) + 64
    h = 84 + (36 if en else 0)
    w = min(w, 900)
    img = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, w + 12, h + 12), radius=22, fill=(6, 26, 52, 215), outline=GOLD + (255,), width=3)
    d.text((w / 2 + 12, 12 + 44), kh, font=fk, fill=WHITE, anchor="mm")
    if en:
        d.text((w / 2 + 12, 12 + 98), en, font=fe, fill=GOLD_HI, anchor="mm")
    return img


def put_keyword(img, chip, cx, cy, lt, delay=0.0):
    k = ease_out_back(clamp01((lt - delay) / 0.45))
    if k <= 0:
        return
    paste_alpha(img, chip, (cx - chip.width / 2, cy - chip.height / 2 + (1 - k) * 30), clamp01((lt - delay) / 0.25))


# ---------------------------------------------------------------- cards
def chapter_card(img, num, kh, en, lt, cy=None):
    """Big roman numeral + Khmer title + English subtitle with a gold light sweep."""
    cy = H / 2 if cy is None else cy
    a = clamp01(lt / 0.5)
    k = ease_out(lt / 0.8)
    glow_text(img, (W / 2, cy - 150 + (1 - k) * 40), num, font(150), GOLD, GOLD, a, blur=18)
    # thin gold rule growing from the middle
    d = ImageDraw.Draw(img)
    half = 360 * ease_out((lt - 0.2) / 0.8)
    if half > 0:
        d.line((W / 2 - half, cy - 40, W / 2 + half, cy - 40), fill=GOLD + (int(220 * a),), width=3)
    glow_text(img, (W / 2, cy + 40), kh, font(84), WHITE, (120, 170, 255), clamp01((lt - 0.25) / 0.5), strength=0.5)
    draw_text(img, (W / 2, cy + 130), en, font(36, "Medium"), SOFT, clamp01((lt - 0.45) / 0.5), anchor="mm")
    # light sweep across the card
    sx = lerp(-400, W + 400, ease((lt - 0.3) / 1.4))
    if 0.3 < lt < 1.7:
        add_glow(img, (sx, cy), 380, GOLD_HI, 0.22)


def step_card(img, n, total, kh, lt):
    """Top-left lower-third: 'ជំហាន n / total' badge + label."""
    k = ease_out(lt / 0.5)
    a = clamp01(lt / 0.3)
    if a <= 0:
        return
    f1, f2 = font(34), font(40)
    badge = f"ជំហាន {n} / {total}"
    bw = int(text_w(badge, f1)) + 44
    lw = int(text_w(kh, f2)) + 50
    x0 = (48 if W > H else 40) - (1 - k) * 80
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y0, ym, y1 = STEP_Y, STEP_Y + 32, STEP_Y + 64
    d.rounded_rectangle((x0 + bw - 10, y0, x0 + bw + lw, y1), radius=18, fill=(6, 26, 52, 235))
    d.rounded_rectangle((x0, y0, x0 + bw, y1), radius=18, fill=GOLD + (255,))
    d.text((x0 + bw / 2, ym), badge, font=f1, fill=INK, anchor="mm")
    d.text((x0 + bw + 20, ym), kh, font=f2, fill=WHITE, anchor="lm")
    paste_alpha(img, layer, (0, 0), a)


def gold_ring(img, xy, lt, r=46):
    """Pulsing click ring: pops in, then breathes."""
    if lt < 0:
        return
    k = ease_out_back(clamp01(lt / 0.35))
    rr = r * k * (1 + 0.08 * math.sin(lt * 6))
    add_glow(img, xy, int(r * 2.2), GOLD, 0.35 * clamp01(lt / 0.3))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=GOLD_HI + (255,), width=6)
    # expanding echo
    e = (lt % 1.0)
    er = rr + 40 * e
    d.ellipse((x - er, y - er, x + er, y + er), outline=GOLD + (int(200 * (1 - e)),), width=3)
    img.alpha_composite(layer)


# ---------------------------------------------------------------- real photos (from the lesson's slide deck)
PHOTOS = D / "assets" / "photos"


@functools.lru_cache(maxsize=None)
def _photo_src(name):
    return Image.open(PHOTOS / f"{name}.png").convert("RGBA")


@functools.lru_cache(maxsize=64)
def photo(name, width):
    """Photo scaled to `width` (keeps transparency)."""
    im = _photo_src(name)
    return im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)


@functools.lru_cache(maxsize=64)
def photo_plate(name, w, h, pad=18):
    """Product-shot plate: photo fitted on a soft white rounded card (for photos with white backgrounds)."""
    plate = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=20, fill=255)
    yy = np.linspace(0, 1, h)[:, None]
    grad = (np.array([255, 255, 255]) * (1 - yy[..., None] * 0.08)).repeat(w, 1).astype(np.uint8)
    plate.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0), m)
    im = _photo_src(name)
    k = min((w - 2 * pad) / im.width, (h - 2 * pad) / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    plate.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return plate


@functools.lru_cache(maxsize=None)
def logo_badge(h):
    lg = Image.open(LOGO).convert("RGBA")
    inner = int(h * 0.86)
    lg = lg.resize((inner, inner), Image.LANCZOS)
    badge = Image.new("RGBA", (h, h), (0, 0, 0, 0))
    m = Image.new("L", (h, h), 0)
    ImageDraw.Draw(m).ellipse((0, 0, h - 1, h - 1), fill=255)
    white = Image.new("RGBA", (h, h), WHITE + (255,))
    badge.paste(white, (0, 0), m)
    lm = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(lm).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    badge.paste(lg, ((h - inner) // 2, (h - inner) // 2), lm)
    return badge
