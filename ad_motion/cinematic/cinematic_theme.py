"""Motion style 3 `cinematic` (3d / film / movie): dark warm scene lit by brand-colored light, glossy 3D-lit
devices with floor reflections, depth-of-field photo cards, bokeh, sparks, light leaks, wide-tracked titles that
blur in, slow dolly, film grain + vignette (+ letterbox in 16:9).

Pure helpers; every function takes the canvas size from the image it draws on (9:16 and 16:9).
First used by iinvited_lib/render_cine.py. Sample: Motion_Style_Samples/3_cinematic.mp4.
Pixel rule: partially transparent shapes go on their own RGBA layer, then alpha_composite / add.
"""
import functools, math, pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = str(ROOT / "fonts" / "KantumruyPro.ttf")

WARM_WHITE = (255, 244, 232)
CHAMPAGNE = (232, 206, 168)
GOLD = (255, 196, 110)
PINK = (254, 16, 112)
PINK_GLOW = (255, 70, 150)
DEEP = (6, 3, 7)
PLUM = (58, 16, 40)


# ---------------------------------------------------------------- curves (plain floats)
def clamp(x, a=0.0, b=1.0): return float(max(a, min(b, x)))
def seg(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def ease_out(x): x = clamp(x); return float(1 - (1 - x) ** 3)
def ease_io(x): x = clamp(x); return float(x * x * (3 - 2 * x))
def ease_slow(x): x = clamp(x); return float(1 - (1 - x) ** 5)      # long, gentle settle (film feel)


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=None)
def font(size, weight="Regular"):
    f = ImageFont.truetype(FONT, max(1, int(size)), layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


@functools.lru_cache(maxsize=256)
def title(txt, size, fill=WARM_WHITE, weight="Regular", tracking=0.0, glow=0.0, glow_col=None):
    """Text sprite with optional letter tracking (fraction of size) and a soft glow."""
    f = font(size, weight); tr = tracking * size
    widths = [f.getlength(ch) for ch in txt]
    tw = int(sum(widths) + tr * max(0, len(txt) - 1)) if tr else int(f.getlength(txt))
    asc, desc = f.getmetrics(); pad = int(size * 0.6)
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if tr:
        x = pad
        for ch, w in zip(txt, widths): d.text((x, pad), ch, font=f, fill=fill + (255,)); x += w + tr
    else:
        d.text((pad, pad), txt, font=f, fill=fill + (255,))
    if glow:
        g = Image.new("RGBA", im.size, (glow_col or fill) + (0,)); g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(size * 0.25)))
        g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * glow))))
        g.alpha_composite(im); im = g
    return im


def put(img, spr, cx, cy, scale=1.0, alpha=1.0, blur=0.0, rot=0.0):
    if spr is None or alpha <= 0.003 or scale <= 0.01: return
    w, h = max(1, int(spr.width * scale)), max(1, int(spr.height * scale))
    if (w, h) != spr.size: spr = spr.resize((w, h), Image.BICUBIC)
    if rot: spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if blur > 0.3:
        m = int(blur * 2.5) + 2; big = Image.new("RGBA", (spr.width + 2 * m, spr.height + 2 * m), (0, 0, 0, 0))
        big.alpha_composite(spr, (m, m)); spr = big.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(round(cx - spr.width / 2)), int(round(cy - spr.height / 2))
    W, H = img.size
    sx, sy = max(0, -x), max(0, -y); ex, ey = min(spr.width, W - x), min(spr.height, H - y)
    if ex <= sx or ey <= sy: return
    if (sx, sy, ex, ey) != (0, 0, spr.width, spr.height): spr = spr.crop((sx, sy, ex, ey))
    img.alpha_composite(spr, (x + sx, y + sy))


def blur_in(img, spr, cx, cy, k, max_blur=16, rise=30, scale=1.0, alpha=1.0):
    """Film title arrival: out of focus -> sharp, rising slightly, fading in."""
    k = clamp(k)
    if k <= 0: return
    put(img, spr, cx, cy + rise * (1 - k), scale * (1.04 - 0.04 * k), alpha * k, max_blur * (1 - k))


# ---------------------------------------------------------------- light
def add(base, layer, strength=1.0):
    """Additive light: base.rgb + layer.rgb * layer.alpha * strength. Returns RGBA."""
    b = np.asarray(base.convert("RGB"), np.float32); l = np.asarray(layer, np.float32)
    out = b + l[..., :3] * (l[..., 3:4] / 255) * strength
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def bloom(base, layer, radius, strength):
    return add(base, layer.filter(ImageFilter.GaussianBlur(radius)), strength)


@functools.lru_cache(maxsize=4)
def _bg_base(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.3) / H) ** 2 * 0.8)
    k = np.clip(r / 0.75, 0, 1)[..., None] ** 0.9
    base = np.array(PLUM, np.float32) * (1 - k) + np.array(DEEP, np.float32) * k
    return Image.fromarray(base.astype(np.uint8), "RGB")


def _bokeh_spec(W, H, n=22, seed=7):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.018, 0.06) * min(W, H) * 1.6, rng.uniform(0.25, 0.7),
             rng.uniform(0.3, 1.0), i % 3) for i in range(n)]


@functools.lru_cache(maxsize=4)
def _bokeh_sprites(r_q):
    """Pre-blurred disc (soft edge with a faint brighter rim, like a lens)."""
    S = int(r_q * 2 + 40); im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse((c - r_q, c - r_q, c + r_q, c + r_q), fill=150); d.ellipse((c - r_q, c - r_q, c + r_q, c + r_q), outline=230, width=3)
    return im.filter(ImageFilter.GaussianBlur(4))


def background(size, t):
    """Dark warm stage + drifting out-of-focus brand lights."""
    W, H = size; img = _bg_base(W, H).copy().convert("RGBA")
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    for i, (x, y, r, a, sp, c) in enumerate(_bokeh_spec(W, H)):
        x = (x + 22 * t * sp) % (W + 200) - 100; y = y - 9 * t * sp + 14 * math.sin(t * 0.3 + i)
        y = y % (H + 200) - 100
        col = (PINK_GLOW, GOLD, (255, 150, 120))[c]
        m = _bokeh_sprites(int(r // 8 * 8 + 8))
        tint = Image.new("RGBA", m.size, col + (0,)); tint.putalpha(m.point(lambda v: int(v * a * 0.55)))
        lay.alpha_composite(tint, (int(x - m.width / 2), int(y - m.height / 2)))
    return add(img, lay, 0.9)


def light_leak(img, t, period=9.0, col=(255, 120, 60), strength=0.35):
    """A warm film light leak drifting across the top-left/right."""
    W, H = img.size; u = (t % period) / period
    lay = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    lx = (-0.3 + 1.6 * u) * W / 4
    ImageDraw.Draw(lay).ellipse((lx - W / 7, -H / 10, lx + W / 7, H / 9), fill=col + (int(255 * math.sin(u * math.pi)),))
    lay = lay.filter(ImageFilter.GaussianBlur(W / 30)).resize((W, H), Image.BICUBIC)
    return add(img, lay, strength)


def glow_spot(img, cx, cy, r, col, strength=0.6):
    lay = Image.new("RGBA", (int(r * 2), int(r * 2)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((r * 0.3, r * 0.3, r * 1.7, r * 1.7), fill=col + (255,))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.35))
    full = Image.new("RGBA", img.size, (0, 0, 0, 0)); put(full, lay, cx, cy)
    return add(img, full, strength)


def sparks(img, t, t0, cx, cy, n=24, dur=1.6, seed=1, col=GOLD, spread=1.0):
    """Hot sparks with motion streaks bursting from (cx, cy); returns new image (additive)."""
    k = (t - t0) / dur
    if k <= 0 or k >= 1: return img
    rng = np.random.default_rng(seed); m = min(img.size) * 0.42 * spread
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(0.3, 1.0) * m
        e = ease_out(k); e0 = ease_out(max(0, k - 0.06))
        x, y = cx + math.cos(a) * v * e, cy + math.sin(a) * v * e + 0.2 * m * k * k
        px, py = cx + math.cos(a) * v * e0, cy + math.sin(a) * v * e0 + 0.2 * m * max(0, k - 0.06) ** 2
        al = int(255 * (1 - k) ** 1.3)
        d.line((px, py, x, y), fill=col + (al,), width=3)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 240, 210, al))
    return bloom(add(img, lay, 1.0), lay, 6, 1.2)


# ---------------------------------------------------------------- 3D-ish objects
def _coeffs(dst, src):
    """PIL PERSPECTIVE coefficients mapping output quad `dst` back to input quad `src`."""
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def tilt(spr, yaw=0.0, pitch=0.0):
    """Fake 3D rotation of a flat sprite (yaw/pitch in degrees, small angles) by a perspective warp."""
    if abs(yaw) < 0.05 and abs(pitch) < 0.05: return spr
    w, h = spr.size; fy = math.sin(math.radians(yaw)); fp = math.sin(math.radians(pitch))
    cx, cy = w / 2, h / 2
    def P(x, y):   # far edge shrinks toward the centre line (never grows past the canvas)
        z = 1 + abs(fy) * (1 + (x - cx) / cx * (1 if yaw > 0 else -1)) * 0.5 + abs(fp) * (1 + (y - cy) / cy * (1 if pitch > 0 else -1)) * 0.5
        return cx + (x - cx) * math.cos(math.radians(yaw)) / z, cy + (y - cy) / z
    dst = [P(0, 0), P(w, 0), P(w, h), P(0, h)]
    return spr.transform((w, h), Image.PERSPECTIVE, _coeffs(dst, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)


@functools.lru_cache(maxsize=8)
def _phone_parts(iw, ih):
    b = max(8, int(iw * 0.04)); r = int(iw * 0.14); fw, fh = iw + 2 * b, ih + 2 * b
    S = 2; fr = Image.new("RGBA", (fw * S, fh * S), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((0, 0, fw * S - 1, fh * S - 1), r * S, fill=(14, 12, 16, 255))
    # brushed-metal rim: light from top-left (champagne) to bottom-right (pink)
    rim = Image.new("RGBA", fr.size, (0, 0, 0, 0)); rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle((0, 0, fw * S - 1, fh * S - 1), r * S, outline=(255, 255, 255, 255), width=5 * S)
    g = np.linspace(0, 1, fh * S)[:, None] * 0.6 + np.linspace(0, 1, fw * S)[None, :] * 0.4
    col = np.array(CHAMPAGNE, float) * (1 - g[..., None]) + np.array(PINK_GLOW, float) * g[..., None]
    rimc = Image.fromarray(np.concatenate([col, np.asarray(rim)[..., 3:4]], 2).astype(np.uint8), "RGBA")
    fr.alpha_composite(rimc)
    fr = fr.resize((fw, fh), Image.LANCZOS)
    mask = Image.new("L", (iw * 2, ih * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw * 2 - 1, ih * 2 - 1], (r - b) * 2, fill=255)
    return fr, mask.resize((iw, ih), Image.LANCZOS), b


def phone(screen, iw, sheen=0.0, dim=1.0):
    """Glossy phone: dark body, metallic rim, screen + moving diagonal glass sheen (sheen = 0..1 position)."""
    ih = int(iw * screen.height / screen.width)
    fr, mask, b = _phone_parts(iw, ih); out = fr.copy()
    sc = screen.convert("RGB").resize((iw, ih), Image.LANCZOS)
    if dim < 1: sc = Image.eval(sc, lambda v: int(v * dim))
    sc = sc.convert("RGBA"); sc.putalpha(mask); out.alpha_composite(sc, (b, b))
    gl = Image.new("RGBA", (iw, ih), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    x = -iw + (2.6 * iw) * sheen
    gd.polygon([(x, 0), (x + iw * 0.35, 0), (x + iw * 0.35 - ih * 0.5, ih), (x - ih * 0.5, ih)], fill=(255, 255, 255, 34))
    gl = gl.filter(ImageFilter.GaussianBlur(iw * 0.03)); gl.putalpha(Image.fromarray(np.minimum(np.asarray(gl.getchannel("A")), np.asarray(mask))))
    out.alpha_composite(gl, (b, b))
    isl = Image.new("RGBA", (int(iw * .3), int(iw * .085)), (0, 0, 0, 0))
    ImageDraw.Draw(isl).rounded_rectangle((0, 0, isl.width - 1, isl.height - 1), isl.height // 2, fill=(4, 4, 6, 255))
    out.alpha_composite(isl, (b + (iw - isl.width) // 2, b + int(iw * .025)))
    return out


def with_reflection(spr, gap=6, frac=0.35, strength=0.22):
    """Sprite + a faded mirror reflection under it (glossy floor)."""
    rh = int(spr.height * frac)
    refl = spr.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, spr.width, rh)).filter(ImageFilter.GaussianBlur(3))
    ramp = np.linspace(strength, 0, rh)[:, None] * 255
    refl.putalpha(Image.fromarray(np.minimum(np.asarray(refl.getchannel("A"), np.float32), ramp).astype(np.uint8)))
    out = Image.new("RGBA", (spr.width, spr.height + gap + rh), (0, 0, 0, 0))
    out.alpha_composite(spr, (0, 0)); out.alpha_composite(refl, (0, spr.height + gap))
    return out


def photo_card(im, w, radius=None, edge=(255, 230, 200)):
    """Photo print with rounded corners, thin warm edge light and a soft contact shadow."""
    h = int(w * im.height / im.width); r = radius or max(8, w // 16); m = int(w * 0.12)
    out = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((m, m + w * 0.04, m + w, m + h + w * 0.04), r, fill=170)
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(w * 0.05))); out.putalpha(sh.filter(ImageFilter.GaussianBlur(w * 0.05)))
    pic = im.convert("RGBA").resize((w, h), Image.LANCZOS)
    mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); pic.putalpha(mk)
    out.alpha_composite(pic, (m, m))
    ed = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(ed).rounded_rectangle((m, m, m + w - 1, m + h - 1), r, outline=edge + (110,), width=2)
    out.alpha_composite(ed)
    return out


# ---------------------------------------------------------------- camera / transitions / film finish
def camera(img, zoom=1.0, cx=None, cy=None, rot=0.0):
    W, H = img.size; cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    if rot: img = img.rotate(rot, Image.BICUBIC, center=(cx, cy))
    if zoom <= 1.0005: return img
    w, h = W / zoom, H / zoom; x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def dissolve(A, B, k, blur=14, flash=0.0):
    """Cross-dissolve through a defocus (and optional warm flash at the midpoint)."""
    f = 1 - abs(k - 0.5) * 2
    a = A.filter(ImageFilter.GaussianBlur(blur * ease_io(min(1, k * 2)))) if blur else A
    b = B.filter(ImageFilter.GaussianBlur(blur * ease_io(min(1, (1 - k) * 2)))) if blur else B
    out = Image.blend(a.convert("RGB"), b.convert("RGB"), ease_io(k))
    if flash: out = Image.blend(out, Image.new("RGB", out.size, (255, 214, 170)), flash * f ** 2)
    return out


@functools.lru_cache(maxsize=4)
def _vignette(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.35, 0, 1)
    return v[..., None]


@functools.lru_cache(maxsize=4)
def _grain(W, H, s):
    return np.random.default_rng(s).normal(0, 6.5, (H, W, 1)).astype(np.float32)


def finish(img, frame, letterbox=True):
    """Vignette + film grain (+ 2.35-ish letterbox bars in landscape). Returns RGB uint8 array."""
    W, H = img.size
    a = np.asarray(img.convert("RGB"), np.float32) * _vignette(W, H) + _grain(W, H, frame % 6)
    if letterbox and W > H:
        bar = int(H * 0.075); a[:bar] = 0; a[H - bar:] = 0
    return np.clip(a, 0, 255).astype(np.uint8)
