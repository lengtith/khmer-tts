"""Motion style 1 `clean` (Apple-style) for the LDR engine: apply(R) once in a render_<video>.py.

Look: deep navy radial gradient, soft drifting light, glass chips, blur-in text, additive glow/bloom,
glossy shaded 3D parts, a slow camera push-in per scene and a blur dissolve between scenes.
Scenes use the helpers below (all lay out from S.W / S.H, so 16:9 and 9:16 both work).
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "ldr"), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, draw_text, text_w, paste_alpha  # noqa: E402

BG_TOP, BG_DEEP = (24, 34, 68), (4, 6, 15)
WHITE = (255, 255, 255)
MUTED = (150, 172, 222)          # secondary text
BLUE = (80, 150, 255)            # glow / rim
CYAN = (160, 225, 255)           # current
WARM = (255, 192, 96)            # energy / light
GREEN = (90, 230, 140)           # electrons (kit Fig 6 draws them green)
GLASS = (255, 255, 255, 22)
GLASS_EDGE = (255, 255, 255, 70)
PUSH = 0.035                     # camera push-in over one scene
XF = 0.5                         # blur-dissolve length (s)


# ---------------------------------------------------------------- motion curves
def ease_out(x):
    x = float(clamp01(x))
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = float(clamp01(x))
    return x * x * (3 - 2 * x)


def spring(x, f=1.5, d=6.0):
    """0 -> 1 with a natural overshoot that settles (x = seconds since start)."""
    x = float(x)
    if x <= 0:
        return 0.0
    return 1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x)


def seg(t, t0, t1):
    return float(clamp01((t - t0) / max(1e-6, t1 - t0)))


# ---------------------------------------------------------------- background / vignette
@functools.lru_cache(maxsize=None)
def _base(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / (W * 0.7)) ** 2 + ((yy - H * 0.4) / (H * 0.85)) ** 2)
    k = np.clip(r, 0, 1)[..., None] ** 1.2
    arr = np.array(BG_TOP, np.float32) * (1 - k) + np.array(BG_DEEP, np.float32) * k
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


@functools.lru_cache(maxsize=None)
def _orb(r, col):
    return S.glow(r, col, 1.0)


def background(t):
    W, H = S.W, S.H
    img = _base(W, H).copy()
    for i, (fx, fy, r, col) in enumerate(((0.22, 0.2, 620, (50, 80, 190)), (0.82, 0.78, 700, (70, 50, 150)))):
        x = fx * W + 70 * math.sin(t * 0.13 + i * 2.1)
        y = fy * H + 50 * math.cos(t * 0.11 + i)
        S.add_glow(img, (x, y), r, col, 0.32)
    return img


@functools.lru_cache(maxsize=None)
def _vig(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 3] = (np.clip((r - 0.8) / 0.6, 0, 1) ** 1.6 * 150).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def vignette(img):
    img.alpha_composite(_vig(S.W, S.H))


# ---------------------------------------------------------------- light
def bloom(img, layer, radius=18, strength=1.0):
    """Additive light: blurred `layer` (RGBA) added onto img in place."""
    bl = np.asarray(layer.filter(ImageFilter.GaussianBlur(radius)), np.float32)
    base = np.asarray(img, np.float32)
    rgb = np.clip(base[..., :3] + bl[..., :3] * (bl[..., 3:4] / 255) * strength, 0, 255)
    img.paste(Image.fromarray(np.dstack([rgb, base[..., 3]]).astype(np.uint8), "RGBA"))


def light_layer(img):
    return Image.new("RGBA", img.size, (0, 0, 0, 0))


def glow_dot(d, x, y, r, col, a=1.0):
    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (int(255 * clamp01(a)),))


# ---------------------------------------------------------------- text
def blur_in(img, xy, text, f, fill=WHITE, lt=0.0, delay=0.0, anchor="mm", dur=0.7, rise=28, max_blur=14, tracking=0):
    """Text arriving: blurred -> sharp while rising and fading in."""
    k = ease_out(seg(lt, delay, delay + dur))
    if k <= 0:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x, y = xy[0], xy[1] + rise * (1 - k)
    if tracking:
        tw = sum(d.textlength(c, font=f) for c in text) + tracking * (len(text) - 1)
        x = x - tw / 2 if anchor[0] == "m" else x - tw if anchor[0] == "r" else x
        for c in text:
            d.text((x, y), c, font=f, fill=tuple(fill) + (255,), anchor="l" + anchor[1])
            x += d.textlength(c, font=f) + tracking
    else:
        d.text((x, y), text, font=f, fill=tuple(fill) + (255,), anchor=anchor)
    if k < 1:
        lay = lay.filter(ImageFilter.GaussianBlur(max_blur * (1 - k)))
    paste_alpha(img, lay, (0, 0), k)


def title(img, kh, en, cx, cy, lt, delay=0.0, size=96):
    blur_in(img, (cx, cy), kh, font(size), WHITE, lt, delay)
    if en:
        blur_in(img, (cx, cy + size * 0.95), en.upper(), font(int(size * 0.32), "Medium"), MUTED, lt, delay + 0.2,
                tracking=int(size * 0.1))


def label(img, xy, kh, en, lt, delay=0.0, size=40, anchor="mm"):
    """Khmer label + small tracked English under it."""
    blur_in(img, xy, kh, font(size), WHITE, lt, delay, anchor=anchor, rise=16, max_blur=8)
    if en:
        blur_in(img, (xy[0], xy[1] + size * 0.95), en.upper(), font(int(size * 0.5), "Medium"), MUTED, lt, delay + 0.15,
                anchor=anchor, rise=16, max_blur=8, tracking=4)


# ---------------------------------------------------------------- glass
def glass(img, box, a=1.0, radius=28):
    if a <= 0:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius, fill=GLASS, outline=GLASS_EDGE, width=2)
    paste_alpha(img, lay, (0, 0), a)


def keyword(kh, en=None):
    """Glass chip: Khmer + tracked English, no gold."""
    fk, fe = font(44), font(24, "Medium")
    en_txt = (en or "").upper()
    ew = sum(text_w(c, fe) for c in en_txt) + 4 * max(0, len(en_txt) - 1)
    w = min(int(max(text_w(kh, fk), ew)) + 72, 960)
    h = 84 + (36 if en else 0)
    img = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, w + 12, h + 12), radius=h // 2 if not en else 34, fill=(255, 255, 255, 26),
                        outline=GLASS_EDGE, width=2)
    d.text((w / 2 + 12, 12 + 44), kh, font=fk, fill=WHITE, anchor="mm")
    if en:
        x = w / 2 + 12 - ew / 2
        for c in en_txt:
            d.text((x, 12 + 100), c, font=fe, fill=MUTED, anchor="lm")
            x += text_w(c, fe) + 4
    return img


def put_keyword(img, chip, cx, cy, lt, delay=0.0):
    k = ease_out(seg(lt, delay, delay + 0.6))
    if k <= 0:
        return
    ch = chip if k >= 1 else chip.filter(ImageFilter.GaussianBlur(8 * (1 - k)))
    paste_alpha(img, ch, (cx - chip.width / 2, cy - chip.height / 2 + 24 * (1 - k)), k)


# ---------------------------------------------------------------- glossy 3D parts
@functools.lru_cache(maxsize=64)
def cylinder(length, radius, body, band=None, band_x=(0.12, 0.26), light=(-0.35, -0.75), spec=1.0, rim=BLUE):
    """Shaded cylinder, axis horizontal, as RGBA. band = (rgb) painted between band_x fractions."""
    h, w = 2 * radius, length
    ny = (np.arange(h, dtype=np.float32) - radius + 0.5) / radius
    nz = np.sqrt(np.clip(1 - ny ** 2, 0, 1))
    lx, ly = light
    lz = math.sqrt(max(0.0, 1 - lx * lx - ly * ly))
    diff = np.clip(ny * ly + nz * lz, 0, 1)
    sp = np.clip(2 * diff * nz - lz, 0, 1) ** 40 * spec
    col = np.zeros((h, w, 3), np.float32) + np.array(body, np.float32)
    if band:
        col[:, int(band_x[0] * w):int(band_x[1] * w)] = band
    out = col * (0.2 + 0.8 * diff)[:, None, None] + sp[:, None, None] * 255
    if rim:
        out += ((np.clip(np.abs(ny) - 0.72, 0, 1) / 0.28) ** 2)[:, None, None] * np.array(rim, np.float32)
    xs = (np.arange(w, dtype=np.float32) + 0.5) / w
    endk = np.clip(np.minimum(xs, 1 - xs) * w / (radius * 0.5), 0, 1) ** 0.6
    alpha = np.clip(nz * 3, 0, 1)[:, None] * endk[None, :] * 255
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), alpha]).astype(np.uint8), "RGBA")


def paste_center(img, sprite, cx, cy, scale=1.0, a=1.0):
    if a <= 0 or scale <= 0.01:
        return
    sp = sprite if abs(scale - 1) < 1e-3 else sprite.resize((max(1, int(sprite.width * scale)),
                                                             max(1, int(sprite.height * scale))), Image.BICUBIC)
    paste_alpha(img, sp, (cx - sp.width / 2, cy - sp.height / 2), a)


def sheen(img, box, k, radius=40):
    """One bright diagonal light sweep across box (k 0..1), clipped to the rounded box."""
    if not 0 < k < 1:
        return
    x0, y0, x1, y1 = box
    sx = x0 - 60 + (x1 - x0 + 120) * ease_io(k)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([(sx - 14, y0), (sx + 26, y0), (sx + 4, y1), (sx - 36, y1)], fill=(255, 255, 255, 110))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius, fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))


def lead(d, p0, p1, w=6, col=(196, 202, 214)):
    d.line((p0, p1), fill=tuple(col) + (255,), width=w)


# ---------------------------------------------------------------- engine hooks
def apply(R):
    """Switch a render module (render_ldr as R) to the clean look."""
    S.background = background
    S.vignette = vignette
    S.keyword = keyword
    S.put_keyword = put_keyword
    R.XF = XF
    base_draw = R._draw

    def _draw(i, lt, dur, t):
        img = base_draw(i, lt, dur, t)
        z = 1 + PUSH * ease_io(lt / max(dur, 1e-6))
        if z > 1.0005:
            W, H = img.size
            w, h = W / z, H / z
            img = img.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        return img

    def render_frame(i, lt, dur, t):
        img = _draw(i, lt, dur, t)
        if i > 0 and lt < R.XF:
            prev = _draw(i - 1, R.DURS[i - 1], R.DURS[i - 1], t)
            k = ease_io(lt / R.XF)
            prev = prev.filter(ImageFilter.GaussianBlur(10 * k))
            cur = img.filter(ImageFilter.GaussianBlur(10 * (1 - k))) if k < 0.98 else img
            img = Image.blend(prev, cur, k)
        ov = getattr(R, "OVERLAY", None)
        if ov:      # fixed overlays (logo badge...) go HERE, after push-in + dissolve: drawn inside a scene they zoom
            img = img.convert("RGBA")   # differently per scene and show double in every transition (user 2026-12-16)
            ov(img, i, lt)
        return img

    R._draw = _draw
    R.render_frame = render_frame
