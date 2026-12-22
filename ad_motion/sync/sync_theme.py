"""Motion style 7 `sync` (first used by iinvited_web/, 2026-12-21): the "two-screen" world.

Light tint of the iInvited logo pink (#F90561) with Khmer ornaments drawn in code (kbach bands, lotus rosette, Angkor silhouette), a laptop and a phone drawn in code (flat-modern, thin rim, soft
shadow) holding REAL screen recordings, and the signature *sync link*: a thin arc between the devices along which a
light pulse carries every edit from one screen to the other. Smooth ease-in-out glides, no bounce, no grain.
Pure helpers only (no scene logic); the logo goes in the package's fixed overlay, never inside a scene.
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cinematic"))
from cinematic_theme import font, put, seg, ease_io, ease_out, clamp  # noqa: E402,F401

LOGO_PINK = (249, 5, 97)       # #F90561, sampled from the iInvited logo (user 2026-12-21: background light pink like the logo)
PAPER = (254, 232, 241)        # ~10% logo pink on white (top)
BLUSH = (252, 222, 234)        # a touch deeper (bottom)
PINK = LOGO_PINK               # titles, pills, link, rings
PINK_SOFT = (255, 170, 205)
INK = (44, 30, 52)
MUTED = (120, 100, 125)
WHITE = (255, 255, 255)
BODY = (38, 36, 46)            # device body
DECK = (222, 220, 230)         # laptop base


# ---------------------------------------------------------------- background
# ---------------------------------------------------------------- Khmer ornaments (drawn in code, user 2026-12-21 "khmer style design")
ORN_WHITE = (255, 255, 255)
ORN_PINK = (240, 160, 192)


def _qb(p0, c, p1, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]


def _kbach_leaf(d, x, y, h, flip=1, fill=None, line=None):
    """Kbach flame-leaf: a pointed teardrop whose tip curls sideways (flip = +1 right / -1 left), base at (x, y)."""
    w = h * 0.42
    tip = (x + flip * w * 0.55, y - h)
    left = _qb((x - w / 2, y), (x - w * 0.75, y - h * 0.55), tip)
    right = _qb(tip, (x + w * 0.85, y - h * 0.35), (x + w / 2, y))
    d.polygon(left + right, fill=fill, outline=line)
    inner = _qb((x - w * 0.15, y - h * 0.08), (x - w * 0.2, y - h * 0.5), (x + flip * w * 0.3, y - h * 0.72))
    if line: d.line(inner, fill=line, width=3)


def _petal(d, cx, base, w, h, fill=None, line=None, width=2):
    """Pointed lotus petal (ogee arch): base width w, height h."""
    l = _qb((cx - w / 2, base), (cx - w / 2, base - h * 0.75), (cx, base - h))
    r = _qb((cx, base - h), (cx + w / 2, base - h * 0.75), (cx + w / 2, base))
    d.polygon(l + r[1:], fill=fill, outline=None)
    if line: d.line(l + r[1:], fill=line, width=width)


def _band(W, y, h, up=True):
    """Khmer lotus-petal fringe: a row of pointed petals with an inner petal, on a double rule (bottom; flipped on top)."""
    lay = Image.new("RGBA", (W, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    base = h + 6; step = 46
    d.rectangle((0, base, W, base + 24), fill=ORN_WHITE + (150,))
    d.line([(0, base + 8), (W, base + 8)], fill=ORN_PINK + (150,), width=2)
    for x in range(-step, W + step, step):
        _petal(d, x, base, step * 0.96, h, fill=ORN_WHITE + (135,), line=ORN_PINK + (150,), width=2)
        _petal(d, x, base, step * 0.5, h * 0.55, fill=None, line=ORN_PINK + (130,), width=2)
        d.ellipse((x + step / 2 - 4, base - 10, x + step / 2 + 4, base - 2), fill=ORN_PINK + (140,))
    return lay if up else lay.transpose(Image.FLIP_TOP_BOTTOM)


def _rosette(R):
    """Lotus rosette (Khmer ceiling-lotus): rings of pointed petals, thin outlines only."""
    S = 2 * R + 20; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = S / 2
    for n, r0, r1, a in ((24, 0.62, 1.0, 60), (16, 0.36, 0.66, 70), (8, 0.12, 0.40, 80)):
        for k in range(n):
            th = 2 * math.pi * k / n; half = math.pi / n * 0.95
            p0 = (c + R * r0 * math.cos(th - half), c + R * r0 * math.sin(th - half))
            p1 = (c + R * r0 * math.cos(th + half), c + R * r0 * math.sin(th + half))
            tip = (c + R * r1 * math.cos(th), c + R * r1 * math.sin(th))
            ctl_a = (c + R * (r0 + r1) / 2 * math.cos(th - half * 0.9), c + R * (r0 + r1) / 2 * math.sin(th - half * 0.9))
            ctl_b = (c + R * (r0 + r1) / 2 * math.cos(th + half * 0.9), c + R * (r0 + r1) / 2 * math.sin(th + half * 0.9))
            d.line(_qb(p0, ctl_a, tip) + _qb(tip, ctl_b, p1)[1:], fill=ORN_WHITE + (a + 60,), width=4)
            d.line(_qb(p0, ctl_a, tip) + _qb(tip, ctl_b, p1)[1:], fill=ORN_PINK + (a,), width=2)
    d.ellipse((c - R * 0.1, c - R * 0.1, c + R * 0.1, c + R * 0.1), outline=ORN_PINK + (90,), width=3)
    return lay


def _tower(d, cx, base, w, h, col):
    """Angkor prasat: lotus-bud (corncob) profile - bulges above the base, then curves in to a rounded point,
    with tier notches along the sides."""
    n = 60; left, right = [], []
    for i in range(n + 1):
        f = i / n; y = base - h * f
        half = w / 2 * (1.0 + 0.22 * math.sin(math.pi * min(1, f / 0.55))) * (1 - f) ** 0.62
        if 0.1 < f < 0.85 and (i // 5) % 2: half *= 0.94                      # tiers
        left.append((cx - half, y)); right.append((cx + half, y))
    d.polygon(left + right[::-1], fill=col)
    d.rectangle((cx - w * 0.62, base - h * 0.05, cx + w * 0.62, base + 4), fill=col)   # tower base


def _angkor(W, y, col):
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); base = 400
    d.rectangle((W * 0.08, base - 30, W * 0.92, base), fill=col)
    d.rectangle((W * 0.16, base - 70, W * 0.84, base - 30), fill=col)
    for cx, w, h in ((0.5, 120, 300), (0.34, 92, 215), (0.66, 92, 215), (0.21, 74, 160), (0.79, 74, 160)):
        _tower(d, W * cx, base - 60, w, h, col)
    return lay


@functools.lru_cache(maxsize=2)
def _bg(W, H):
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(PAPER, np.float32); b = np.array(BLUSH, np.float32)
    g = a * (1 - y) + b * y                                  # light logo pink, a touch deeper at the bottom
    im = Image.fromarray(np.clip(np.repeat(g, W, axis=1), 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    ros = _rosette(int(W * 0.62)); im.alpha_composite(ros, ((W - ros.width) // 2, int(H * 0.47 - ros.height / 2)))
    ang = _angkor(W, 0, (246, 200, 218, 255)).filter(ImageFilter.GaussianBlur(0.8))
    ang.putalpha(ang.getchannel("A").point(lambda v: int(v * 0.55)))
    im.alpha_composite(ang, (0, H - 150 - ang.height))
    top = _band(W, 0, 54, up=False); im.alpha_composite(top, (0, -4))
    bot = _band(W, 0, 54, up=True); im.alpha_composite(bot, (0, H - bot.height + 4))
    return im


@functools.lru_cache(maxsize=2)
def _glow(W, H):
    """Soft pink light behind the devices. Blur a MASK, then fill with the colour (blurring RGBA with transparent
    black around it turned the old glow into a grey-purple haze, user 2026-12-21 "background is weird")."""
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((W * 0.0, H * 0.28, W * 1.0, H * 0.78), fill=70)
    g = Image.new("RGBA", (W, H), (255, 196, 220, 0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(180)))
    return g


def background(size, t):
    W, H = size
    return _bg(W, H).copy()                                 # flat light logo-pink, no glow / texture (clean)


# ---------------------------------------------------------------- devices
def _shadow(w, h, r, blur, alpha=70):
    m = int(blur * 3)
    mk = Image.new("L", (w + 2 * m, h + 2 * m), 0)
    ImageDraw.Draw(mk).rounded_rectangle((m, m, m + w, m + h), r, fill=alpha)
    s = Image.new("RGBA", mk.size, (150, 70, 105, 0)); s.putalpha(mk.filter(ImageFilter.GaussianBlur(blur)))
    return s, m                                              # blur the mask, not RGBA (no grey fringe)


def _round(im, r):
    m = Image.new("L", (im.width * 3, im.height * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width * 3 - 1, im.height * 3 - 1), r * 3, fill=255)
    im = im.convert("RGBA"); im.putalpha(m.resize(im.size, Image.LANCZOS)); return im


def fit(im, size):
    """Cover-fit: scale and centre-crop to `size` (never stretch a recording)."""
    W, H = size; im = im.convert("RGB"); s = max(W / im.width, H / im.height)
    im = im.resize((max(W, round(im.width * s)), max(H, round(im.height * s))), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def laptop(screen, w):
    """Laptop sprite of width `w` showing `screen` (any size, cover-fitted 16:9). Returns (sprite, screen rect in sprite px)."""
    bez = max(6, int(w * 0.022)); sw = w - 2 * bez; sh = int(sw * 9 / 16)
    lid_h = sh + 2 * bez + int(bez * 0.6)
    deck_h = max(8, int(w * 0.03)); deck_w = int(w * 1.06)          # slim base, just wider than the lid (was 1.12: ran off-canvas)
    blur = w * 0.03
    sh_spr, m = _shadow(deck_w, lid_h + deck_h, int(w * 0.03), blur)
    W_, H_ = sh_spr.size
    spr = Image.new("RGBA", (W_, H_ + int(blur)), (0, 0, 0, 0))
    spr.alpha_composite(sh_spr, (0, int(blur * 0.6)))
    lx = m + (deck_w - w) // 2; ly = m
    lid = Image.new("RGBA", (w, lid_h), BODY + (255,))
    lid = _round(lid, int(w * 0.025))
    ImageDraw.Draw(lid).rounded_rectangle((1, 1, w - 2, lid_h - 2), int(w * 0.025), outline=(90, 88, 104, 255), width=2)
    lid.paste(fit(screen, (sw, sh)), (bez, bez))
    ImageDraw.Draw(lid).ellipse((w // 2 - 3, bez // 2 - 3, w // 2 + 3, bez // 2 + 3), fill=(70, 70, 84, 255))
    spr.alpha_composite(lid, (lx, ly))
    deck = Image.new("RGBA", (deck_w * 3, deck_h * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(deck)
    W3, H3 = deck_w * 3, deck_h * 3; inset = int(W3 * 0.018)
    d.polygon([(0, 0), (W3, 0), (W3 - inset, H3), (inset, H3)], fill=(214, 212, 222, 255))   # tapered aluminium base
    d.rectangle((0, 0, W3, int(H3 * 0.38)), fill=(236, 235, 242, 255))                         # lit top edge
    d.rounded_rectangle((W3 // 2 - W3 // 9, 0, W3 // 2 + W3 // 9, int(H3 * 0.32)), H3 // 6, fill=(198, 196, 208, 255))  # thumb notch
    deck = deck.resize((deck_w, deck_h), Image.LANCZOS)
    spr.alpha_composite(deck, (m, ly + lid_h))
    return spr, (lx + bez, ly + bez, lx + bez + sw, ly + bez + sh)


def phone(screen, w):
    """Phone sprite of width `w` showing `screen` (fitted 9:19.5). Returns (sprite, screen rect in sprite px)."""
    bez = max(5, int(w * 0.035)); sw = w - 2 * bez; sh = int(sw * 19.5 / 9); h = sh + 2 * bez
    blur = w * 0.06
    sh_spr, m = _shadow(w, h, int(w * 0.14), blur)
    spr = Image.new("RGBA", (sh_spr.width, sh_spr.height + int(blur)), (0, 0, 0, 0))
    spr.alpha_composite(sh_spr, (0, int(blur * 0.6)))
    body = _round(Image.new("RGBA", (w, h), BODY + (255,)), int(w * 0.14))
    ImageDraw.Draw(body).rounded_rectangle((1, 1, w - 2, h - 2), int(w * 0.14), outline=(96, 94, 110, 255), width=2)
    scr = _round(fit(screen, (sw, sh)), int(w * 0.11))
    body.alpha_composite(scr, (bez, bez))
    ImageDraw.Draw(body).rounded_rectangle((w // 2 - w // 8, bez + 8, w // 2 + w // 8, bez + 8 + w // 16), w // 32, fill=(12, 12, 16, 255))
    spr.alpha_composite(body, (m, m))
    return spr, (m + bez, m + bez, m + bez + sw, m + bez + sh)


def place(img, spr_rect, cx, cy, scale=1.0, alpha=1.0):
    """Put a device sprite centred at (cx, cy); returns the screen rect on the canvas (for rings / link ends)."""
    spr, (x0, y0, x1, y1) = spr_rect
    put(img, spr, cx, cy, scale, alpha)
    ox = cx - spr.width * scale / 2; oy = cy - spr.height * scale / 2
    return (ox + x0 * scale, oy + y0 * scale, ox + x1 * scale, oy + y1 * scale)


# ---------------------------------------------------------------- the sync link
def _bez(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


def link(img, p0, p1, pulse=None, alpha=1.0, bend=0.25, reverse=False):
    """Thin dashed arc p0 -> p1; `pulse` in 0..1 draws a glowing dot travelling along it (from p1 if reverse)."""
    if alpha <= 0.01: return
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    c = (mx - dy * bend, my + dx * bend)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    n = 60
    pts = [_bez(p0, c, p1, i / n) for i in range(n + 1)]
    for i in range(0, n, 2):
        d.line([pts[i], pts[i + 1]], fill=PINK + (int(170 * alpha),), width=4)
    for p in (p0, p1):
        d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=WHITE + (int(255 * alpha),), outline=PINK + (int(255 * alpha),), width=4)
    if pulse is not None and 0 <= pulse <= 1:
        k = 1 - pulse if reverse else pulse
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
        for j in range(8):                                   # comet trail
            kt = k - (j * 0.025 if not reverse else -j * 0.025)
            if not 0 <= kt <= 1: continue
            x, y = _bez(p0, c, p1, kt); r = 16 - j * 1.6
            g.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(220 * alpha * (1 - j / 8)),))
        lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
        x, y = _bez(p0, c, p1, k)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=WHITE + (int(255 * alpha),))
    img.alpha_composite(lay)


def ring(img, x, y, k, r=60):
    """Change highlight: a pink ring that grows and fades (k 0..1)."""
    if not 0 < k < 1: return
    rr = r * (0.6 + 0.6 * ease_out(k)); a = int(230 * (1 - k))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((x - rr, y - rr, x + rr, y + rr), outline=PINK + (a,), width=6)
    img.alpha_composite(lay)


# ---------------------------------------------------------------- type
@functools.lru_cache(maxsize=256)
def text(txt, size, fill=INK, weight="SemiBold"):
    f = font(size, weight); asc, desc = f.getmetrics(); pad = int(size * 0.35)
    im = Image.new("RGBA", (int(f.getlength(txt)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill=fill + (255,))
    return im


@functools.lru_cache(maxsize=128)
def pill(txt, size, fill=PINK, fg=WHITE, outline=None):
    t = text(txt, size, fg); pad = int(size * 0.5)
    w, h = t.width + pad, int(size * 1.9)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 12, 8 + w, 12 + h), h // 2, fill=(150, 40, 90, 50))
    im = im.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 8 + w, 8 + h), h // 2, fill=fill + (255,), outline=(outline + (255,)) if outline else None, width=3)
    im.alpha_composite(t, (8 + (w - t.width) // 2, 8 + (h - t.height) // 2 - int(size * 0.08)))
    return im


def tag(txt):
    return pill(txt, 30, WHITE, PINK, outline=PINK)


def placeholder(size, label):
    """Clearly-not-real stand-in until the recording arrives (never fake UI)."""
    W, H = size
    im = Image.new("RGB", size, (236, 232, 240)); d = ImageDraw.Draw(im)
    for x in range(-H, W, 48): d.line([(x, 0), (x + H, H)], fill=(226, 220, 232), width=14)
    t = text(label, max(18, int(min(W, H) * 0.07)), MUTED)
    im.paste(t, ((W - t.width) // 2, (H - t.height) // 2), t)
    return im


def wrap(txt, size, maxw, weight="SemiBold"):
    """Split a Khmer title on spaces into lines no wider than maxw."""
    f = font(size, weight); words = txt.split(" "); lines, cur = [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if f.getlength(cand) <= maxw or not cur: cur = cand
        else: lines.append(cur); cur = w_
    return lines + ([cur] if cur else [])
