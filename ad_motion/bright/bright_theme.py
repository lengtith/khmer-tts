"""Motion style 2 `bright` (kurzgesagt-style / colorful explainer): cream background with drifting soft blobs,
thick ink outlines, flat colors, hard offset shadows, bounce/squash pops, pop pills, circle-wipe transitions.

Pure helpers for any renderer: every function takes the canvas size from the image it draws on, so the same
code serves 9:16 and 16:9. First used by iinvited_lib/render_lib.py. Sample: Motion_Style_Samples/2_bright.mp4.

Pixel rule: partially transparent shapes are drawn on their own RGBA layer and alpha_composited (drawing them
straight onto an RGBA image replaces pixels and shows white/see-through holes).
"""
import functools, math, pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = str(ROOT / "fonts" / "KantumruyPro.ttf")

CREAM = (255, 244, 224)
INK = (40, 22, 34)
WHITE = (255, 255, 255)
PINK = (254, 16, 112)
PINK_L = (255, 150, 190)
GOLD = (255, 190, 40)
ORANGE = (255, 120, 60)
MINT = (32, 178, 170)
SKY = (90, 150, 255)
LILAC = (170, 130, 255)
OUT_W = 6            # outline width (px at 1080 short side)
SHADOW = 10          # hard shadow offset
BLOBS = ((0.09, 0.08, 0.14, (255, 226, 190), 6), (0.92, 0.86, 0.18, (208, 238, 230), 10),
         (0.90, 0.12, 0.10, (255, 214, 220), 14), (0.10, 0.88, 0.11, (222, 228, 255), 9),
         (0.55, 0.50, 0.08, (255, 236, 200), 7))


# ---------------------------------------------------------------- curves (all return plain floats)
def clamp(x, a=0.0, b=1.0): return float(max(a, min(b, x)))
def seg(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def ease_out(x): x = clamp(x); return float(1 - (1 - x) ** 3)
def ease_io(x): x = clamp(x); return float(x * x * (3 - 2 * x))
def back(x, s=1.9): x = clamp(x); return float(1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2)


def spring(x, f=1.6, d=5.5):
    """0 -> 1 with overshoot and settle; x in seconds since start."""
    if x <= 0: return 0.0
    return float(1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x))


def pop(t, t0, dur=0.45, s=2.2):
    """Scale for a pop-in starting at t0 (0 before, overshoots, 1 after)."""
    return back(seg(t, t0, t0 + dur), s)


def squash(t, t0, dur=0.35, amt=0.22):
    """(sx, sy) squash-and-stretch after a landing at t0."""
    k = seg(t, t0, t0 + dur)
    if k <= 0 or k >= 1: return 1.0, 1.0
    a = amt * math.sin(k * math.pi) * (1 - k)
    return 1 + a, 1 - a


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=None)
def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, max(1, int(size)), layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


@functools.lru_cache(maxsize=512)
def text(txt, size, fill=INK, weight="Bold"):
    f = font(size, weight)
    l, t, r, b = f.getbbox(txt)
    pad = int(size * 0.3)
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=fill + (255,))
    return im


# ---------------------------------------------------------------- compositing
def put(img, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0, sx=1.0, sy=1.0):
    """Composite sprite centred at (cx, cy), with scale / squash (sx, sy) / rotation / alpha; clipped to canvas."""
    if spr is None or alpha <= 0.003 or scale <= 0.01: return
    w, h = max(1, int(spr.width * scale * sx)), max(1, int(spr.height * scale * sy))
    if (w, h) != spr.size: spr = spr.resize((w, h), Image.BICUBIC)
    if rot: spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(round(cx - spr.width / 2)), int(round(cy - spr.height / 2))
    W, H = img.size
    sx0, sy0 = max(0, -x), max(0, -y)
    ex, ey = min(spr.width, W - x), min(spr.height, H - y)
    if ex <= sx0 or ey <= sy0: return
    if (sx0, sy0, ex, ey) != (0, 0, spr.width, spr.height): spr = spr.crop((sx0, sy0, ex, ey))
    img.alpha_composite(spr, (x + sx0, y + sy0))


def with_shadow(spr, off=SHADOW, alpha=255):
    """Add the style's hard flat ink shadow (down-right) under a sprite."""
    out = Image.new("RGBA", (spr.width + off, spr.height + off), (0, 0, 0, 0))
    sh = Image.new("RGBA", spr.size, INK + (0,)); sh.putalpha(spr.getchannel("A").point(lambda v: v * alpha // 255))
    out.alpha_composite(sh, (off, off)); out.alpha_composite(spr, (0, 0))
    return out


@functools.lru_cache(maxsize=256)
def box(w, h, r, fill=WHITE, outline=INK, ow=OUT_W, shadow=SHADOW):
    """Flat rounded box with thick outline + hard shadow (drawn 2x, downsampled for smooth edges)."""
    S = 2; im = Image.new("RGBA", ((w + shadow) * S, (h + shadow) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.rounded_rectangle((shadow * S, shadow * S, (w + shadow) * S - 1, (h + shadow) * S - 1), r * S, fill=INK + (255,))
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=fill + (255,), outline=(outline + (255,)) if outline else None,
                        width=ow * S)
    return im.resize((w + shadow, h + shadow), Image.LANCZOS)


@functools.lru_cache(maxsize=256)
def pill(label, size=46, fill=PINK, fg=WHITE, icon_name=None, icol=None):
    """Pop pill: rounded label with outline + hard shadow, optional round icon badge on the left."""
    ts = text(label, size, fg)
    h = int(size * 2.0); pad = int(size * 0.75)
    iw = int(h * 0.66) if icon_name else 0
    w = ts.width - int(size * 0.6) + 2 * pad + (iw + int(size * 0.35) if icon_name else 0)
    im = box(w, h, h // 2, fill).copy()
    x = pad - int(size * 0.3)
    if icon_name:
        c = box(iw, iw, iw // 2, icol or WHITE, ow=4, shadow=0)
        im.alpha_composite(c, (pad - int(size * 0.35), (h - iw) // 2))
        ic = icon(icon_name, int(iw * 0.62), fill if (icol or WHITE) == WHITE else WHITE)
        im.alpha_composite(ic, (pad - int(size * 0.35) + (iw - ic.width) // 2, (h - ic.height) // 2))
        x += iw + int(size * 0.35)
    im.alpha_composite(ts, (x, (h - ts.height) // 2))
    return im


@functools.lru_cache(maxsize=32)
def starburst(r, n=14, fill=GOLD, inner=0.78):
    S = 2; R = r * S; im = Image.new("RGBA", (2 * R + 2 * SHADOW * S, 2 * R + 2 * SHADOW * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); c = R + SHADOW * S
    pts = [(c + (R if k % 2 == 0 else R * inner) * math.cos(math.pi * k / n),
            c + (R if k % 2 == 0 else R * inner) * math.sin(math.pi * k / n)) for k in range(2 * n)]
    d.polygon([(x + SHADOW * S, y + SHADOW * S) for x, y in pts], fill=INK + (255,))
    d.polygon(pts, fill=fill + (255,), outline=INK + (255,), width=OUT_W * S)
    d.line(pts + [pts[0]], fill=INK + (255,), width=OUT_W * S, joint="curve")
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


# ---------------------------------------------------------------- icons (flat, drawn 4x)
@functools.lru_cache(maxsize=None)
def icon(name, s, color=WHITE):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = color + (255,)
    lw = max(4, S // 11)
    if name == "photo":
        d.rounded_rectangle([S*.08, S*.16, S*.92, S*.84], S*.08, outline=c, width=lw)
        d.polygon([(S*.16, S*.76), (S*.4, S*.44), (S*.58, S*.66), (S*.7, S*.52), (S*.86, S*.76)], fill=c)
        d.ellipse([S*.62, S*.26, S*.76, S*.4], fill=c)
    elif name == "video":
        d.rounded_rectangle([S*.06, S*.24, S*.66, S*.76], S*.08, outline=c, width=lw)
        d.polygon([(S*.7, S*.5), (S*.94, S*.3), (S*.94, S*.7)], fill=c)
    elif name == "font":
        d.text((S / 2, S / 2), "Aa", font=font(int(S * .62)), fill=c, anchor="mm")
    elif name == "music":
        d.ellipse([S*.12, S*.62, S*.4, S*.86], fill=c); d.ellipse([S*.56, S*.54, S*.84, S*.78], fill=c)
        d.rectangle([S*.34, S*.16, S*.4, S*.74], fill=c); d.rectangle([S*.78, S*.08, S*.84, S*.66], fill=c)
        d.polygon([(S*.34, S*.16), (S*.84, S*.08), (S*.84, S*.24), (S*.34, S*.32)], fill=c)
    elif name == "check":
        d.line([S*.18, S*.52, S*.42, S*.74, S*.84, S*.28], fill=c, width=int(lw * 1.5), joint="curve")
    elif name == "shield":
        d.polygon([(S*.5, S*.06), (S*.9, S*.2), (S*.84, S*.6), (S*.5, S*.94), (S*.16, S*.6), (S*.1, S*.2)], fill=c)
    elif name == "user":
        d.ellipse([S*.3, S*.08, S*.7, S*.48], fill=c); d.pieslice([S*.1, S*.54, S*.9, S*1.3], 180, 360, fill=c)
    elif name == "link":
        d.rounded_rectangle([S*.04, S*.32, S*.56, S*.68], S*.18, outline=c, width=lw)
        d.rounded_rectangle([S*.44, S*.32, S*.96, S*.68], S*.18, outline=c, width=lw)
    elif name == "trash":
        d.rectangle([S*.2, S*.3, S*.8, S*.92], outline=c, width=lw); d.line([S*.1, S*.22, S*.9, S*.22], fill=c, width=lw)
        d.rectangle([S*.38, S*.08, S*.62, S*.22], outline=c, width=lw)
        for x in (.38, .5, .62): d.line([S*x, S*.42, S*x, S*.8], fill=c, width=lw // 2)
    elif name == "upload":
        d.line([S*.5, S*.1, S*.5, S*.66], fill=c, width=lw); d.line([S*.26, S*.34, S*.5, S*.1, S*.74, S*.34], fill=c, width=lw, joint="curve")
        d.line([S*.12, S*.6, S*.12, S*.88, S*.88, S*.88, S*.88, S*.6], fill=c, width=lw, joint="curve")
    elif name == "heart":
        d.ellipse([S*.1, S*.18, S*.52, S*.6], fill=c); d.ellipse([S*.48, S*.18, S*.9, S*.6], fill=c)
        d.polygon([(S*.13, S*.48), (S*.87, S*.48), (S*.5, S*.88)], fill=c)
    elif name == "spark":
        cx = cy = S / 2
        d.polygon([(cx, S*.04), (cx+S*.1, cy-S*.1), (S*.96, cy), (cx+S*.1, cy+S*.1), (cx, S*.96), (cx-S*.1, cy+S*.1),
                   (S*.04, cy), (cx-S*.1, cy-S*.1)], fill=c)
    return im.resize((s, s), Image.LANCZOS)


# ---------------------------------------------------------------- background & camera
def background(size, t):
    """Cream field with slowly drifting soft blobs (parallax: bigger blobs move less)."""
    W, H = size; img = Image.new("RGB", size, CREAM); d = ImageDraw.Draw(img); m = min(W, H)
    for bx, by, br, col, sp in BLOBS:
        x = bx * W + sp * 3 * math.sin(t * 0.6 + bx * 9); y = by * H + sp * 3 * math.cos(t * 0.5 + by * 7); r = br * m * 1.6
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return img.convert("RGBA")


def confetti(img, t, t0, cx, cy, n=18, spread=1.0, seed=3, dur=1.4):
    """Burst of flat confetti bits from (cx, cy) starting at t0."""
    k = (t - t0) / dur
    if k <= 0 or k >= 1: return
    rng = np.random.default_rng(seed); m = min(img.size) * spread
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cols = (PINK, GOLD, MINT, SKY, LILAC, ORANGE)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(0.25, 0.5) * m
        e = ease_out(k)
        x = cx + math.cos(a) * v * e; y = cy + math.sin(a) * v * e + 0.25 * m * k * k
        r = rng.uniform(7, 14) * (1 - k * 0.6); rot = rng.uniform(0, 6) + k * 8
        col = cols[i % len(cols)] + (int(255 * (1 - seg(k, 0.7, 1))),)
        if i % 3 == 0: d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        else:
            pts = [(x + r * 1.4 * math.cos(rot + q * math.pi / 2), y + r * 0.7 * math.sin(rot + q * math.pi / 2)) for q in range(4)]
            d.polygon(pts, fill=col)
    img.alpha_composite(lay)


def camera(img, zoom=1.0, cx=None, cy=None):
    """Zoom about (cx, cy) keeping the frame size (zoom >= 1)."""
    if zoom <= 1.0005: return img
    W, H = img.size; cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    w, h = W / zoom, H / zoom
    x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)


def circle_wipe(A, B, k, color=PINK, cx=None, cy=None):
    """Transition A -> B: a brand-color circle grows over A, then B is revealed by a second circle."""
    W, H = A.size; cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    R = math.hypot(W, H) / 2 + 40
    m = Image.new("L", A.size, 0)
    if k < 0.5:
        r = R * ease_io(k / 0.5); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        out = A.copy(); out.paste(Image.new(A.mode, A.size, color + ((255,) if A.mode == "RGBA" else ())), (0, 0), m)
    else:
        r = R * ease_io((k - 0.5) / 0.5); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        out = Image.new(A.mode, A.size, color + ((255,) if A.mode == "RGBA" else ())); out.paste(B, (0, 0), m)
    return out


def slide_push(A, B, k, dirx=-1):
    """Transition: B pushes A sideways with an overshoot."""
    W, _ = A.size; e = back(k, 1.2)
    out = Image.new(A.mode, A.size, CREAM)
    out.paste(A, (int(dirx * W * e), 0)); out.paste(B, (int(-dirx * W * (1 - e)), 0))
    return out


# ---------------------------------------------------------------- devices
@functools.lru_cache(maxsize=8)
def _phone_parts(iw, ih):
    b = max(8, int(iw * 0.035)); r = int(iw * 0.13)
    frame = box(iw + 2 * b, ih + 2 * b, r, (44, 30, 40), outline=INK, ow=OUT_W, shadow=SHADOW + 4)
    mask = Image.new("L", (iw * 2, ih * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw * 2 - 1, ih * 2 - 1], (r - b) * 2, fill=255)
    return frame, mask.resize((iw, ih), Image.LANCZOS), b


def phone(screen, iw):
    """Flat cartoon phone (thick ink outline, hard shadow) showing `screen` (PIL image), inner width iw."""
    ih = int(iw * screen.height / screen.width)
    frame, mask, b = _phone_parts(iw, ih)
    out = frame.copy()
    sc = screen.convert("RGBA").resize((iw, ih), Image.LANCZOS); sc.putalpha(mask)
    out.alpha_composite(sc, (b, b))
    return out


def photo_card(im, w, rot_seed=0, border=None):
    """A photo as a sticker card: white border, ink outline, hard shadow."""
    bw = max(6, w // 18)
    h = int(w * im.height / im.width)
    card = box(w + 2 * bw, h + 2 * bw, max(10, w // 12), border or WHITE).copy()
    pic = im.convert("RGBA").resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), max(6, w // 18), fill=255)
    pic.putalpha(m)
    card.alpha_composite(pic, (bw, bw))
    return card


def blur(img, r):
    return img.filter(ImageFilter.GaussianBlur(r)) if r > 0.3 else img
