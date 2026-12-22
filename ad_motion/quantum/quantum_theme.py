"""Motion style 6 `quantum` (social-media science explainer, look of ad_motion/quantom.mp4 - our own drawing, no copied art):
light grey-white studio background, one glossy 3D-ish hero object floating centre stage, a stick-figure guide with the
Seksaa logo as his head, a Khmer title on top, small outlined pills / numbered question chips, and word-by-word
karaoke captions (dark rounded bar, the spoken phrase turns yellow). Fast pace: something new every 2-4 s.

Pure helpers: every function takes the canvas size from the image it draws on (9:16 and 16:9).
Shapes are drawn 2x and scaled down (anti-aliasing). First used by elec_units/.
"""
import functools, math, pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = str(ROOT / "fonts" / "KantumruyPro.ttf")
LOGO = ROOT / "assets" / "seksaa_logo.jpg"

INK = (236, 240, 248)         # light text / lines (dark theme, user 2026-12-12)
PANEL = (30, 34, 46)          # card / pill fill on the black background
DARKTXT = (22, 30, 56)
WHITE = (255, 255, 255)
YELLOW = (255, 200, 20)       # karaoke highlight
BAR = (46, 50, 62)            # caption bar
GREY = (150, 158, 176)
TEAL = (24, 170, 150)
BLUE = (40, 120, 235)
PURPLE = (126, 78, 228)
ORANGE = (240, 146, 30)
RED = (228, 64, 60)
GREEN = (46, 180, 90)
WATER = (60, 150, 240)
GOLD = (233, 162, 48)
NAVY = (8, 43, 81)
SS = 2                        # supersampling factor


# ---------------------------------------------------------------- curves
def clamp(x, a=0.0, b=1.0): return float(max(a, min(b, x)))
def seg(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def ease_out(x): x = clamp(x); return float(1 - (1 - x) ** 3)
def ease_io(x): x = clamp(x); return float(x * x * (3 - 2 * x))
def back(x, s=1.7): x = clamp(x); return float(1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2)
def pop(t, t0, dur=0.4): return back(seg(t, t0, t0 + dur))
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(round(lerp(a, b, k))) for a, b in zip(c1, c2))


def bob(t, i=0, amp=10.0, speed=1.6):
    """Gentle float (dy, rot degrees) for hero objects."""
    return amp * math.sin(t * speed + i * 1.9), 2.0 * math.sin(t * speed * 0.7 + i)


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=64)
def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


# symbols Kantumruy lacks (Ω, Δ, ✓, ₂): Arial Bold on the Mac, DejaVu Sans Bold on Linux
FALLBACK = next((p for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(p).exists()),
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf")


@functools.lru_cache(maxsize=1)
def _cmap():
    from fontTools.ttLib import TTFont
    return set(TTFont(FONT).getBestCmap())


@functools.lru_cache(maxsize=32)
def _fb(size): return ImageFont.truetype(FALLBACK, int(size * 0.92))


def _runs(txt):
    """Split into (chunk, use_fallback) runs: characters the Khmer font lacks go to the fallback font."""
    cm, out = _cmap(), []
    for ch in txt:
        fb = ord(ch) not in cm and not ch.isspace()
        if out and out[-1][1] == fb:
            out[-1][0] += ch
        else:
            out.append([ch, fb])
    return out


@functools.lru_cache(maxsize=1024)
def text(txt, size, fill=INK, weight="Bold"):
    f = font(size, weight)
    runs = _runs(txt)
    widths = [(_fb(size) if fb else f).getlength(s) for s, fb in runs]
    pad = size // 3
    im = Image.new("RGBA", (int(sum(widths)) + 2 * pad + 4, int(size * 1.75) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for (s, fb), w in zip(runs, widths):
        if fb:
            d.text((x, pad + int(size * 0.18) + int(size * 0.12)), s, font=_fb(size), fill=fill)
        else:
            d.text((x, pad + int(size * 0.18)), s, font=f, fill=fill)
        x += w
    bb = im.getbbox() or (0, 0, 1, 1)
    return im.crop((max(0, bb[0] - 2), max(0, bb[1] - 4), min(im.width, bb[2] + 2), min(im.height, bb[3] + 4)))


def text_w(txt, size, weight="Bold"):
    return sum((_fb(size) if fb else font(size, weight)).getlength(s) for s, fb in _runs(txt))


# ---------------------------------------------------------------- compositing
def put(img, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """Paste an RGBA sprite centred at (cx, cy)."""
    if spr is None or alpha <= 0.003 or scale <= 0.01:
        return
    s = spr
    if abs(scale - 1) > 1e-3:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.LANCZOS)
    if abs(rot) > 0.05:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s = s.copy(); s.putalpha(a)
    img.alpha_composite(s, (int(round(cx - s.width / 2)), int(round(cy - s.height / 2))))


def _canvas(w, h): return Image.new("RGBA", (int(w * SS), int(h * SS)), (0, 0, 0, 0))
def _down(im, w, h): return im.resize((int(w), int(h)), Image.LANCZOS)


def soft_shadow(w, h, strength=0.28, blur=None):
    """Blurred floor-shadow ellipse sprite."""
    pad = int(h * 1.5 + 20)
    im = Image.new("RGBA", (int(w) + 2 * pad, int(h) + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((pad, pad, pad + w, pad + h), fill=(20, 26, 44, int(255 * strength)))
    return im.filter(ImageFilter.GaussianBlur(blur or max(4, h * 0.45)))


def drop_shadow(spr, off=(0, 14), blur=18, strength=0.22):
    """Sprite with a soft drop shadow behind it (same centre)."""
    pad = blur * 2 + max(abs(off[0]), abs(off[1]))
    out = Image.new("RGBA", (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", spr.size, (20, 26, 44, 0))
    sh.putalpha(spr.getchannel("A").point(lambda v: int(v * strength)))
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(spr, (pad, pad))
    return out


# ---------------------------------------------------------------- background
@functools.lru_cache(maxsize=4)
def _bg(W, H):
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    top, mid, bot = np.array([14, 16, 22.]), np.array([24, 27, 36.]), np.array([8, 9, 13.])
    k = np.clip(y / 0.5, 0, 1)[..., None]
    col = np.where(y[..., None] < 0.5, top + (mid - top) * k, mid + (bot - mid) * np.clip((y - 0.5) / 0.5, 0, 1)[..., None])
    vig = 1 - 0.25 * (x ** 2)[..., None]
    arr = np.clip(col * vig, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def background(size, t=0.0):
    W, H = size
    im = _bg(W, H).copy()
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = min(W, H) * 0.42
    cx = W / 2 + 0.04 * W * math.sin(t * 0.25); cy = H * 0.47 + 0.02 * H * math.cos(t * 0.2)
    ImageDraw.Draw(glow).ellipse((cx - r, cy - r, cx + r, cy + r), fill=(70, 90, 140, 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r * 0.45)))
    return im


def camera(img, zoom=1.0, cx=None, cy=None):
    if abs(zoom - 1) < 1e-3:
        return img
    W, H = img.size
    cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    w, h = W / zoom, H / zoom
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)


def fade_zoom(A, B, k):
    """Transition: A fades out while B fades in with a slight zoom settle."""
    k = ease_io(k)
    Bz = camera(B, 1.0 + 0.05 * (1 - k))
    return Image.blend(A.convert("RGB"), Bz.convert("RGB"), k)


# ---------------------------------------------------------------- labels
@functools.lru_cache(maxsize=256)
def title(txt, size=56, fill=INK):
    return text(txt, size, fill, "Bold")


@functools.lru_cache(maxsize=256)
def pill(label, col=TEAL, size=34, fg=None, fill=PANEL, ow=4):
    """White rounded pill with a coloured outline (or solid when fill=col)."""
    t = text(label, size, fg or (INK if fill == PANEL else WHITE), "Bold")
    w, h = t.width + int(size * 1.0), t.height + int(size * 0.55)
    im = _canvas(w, h)
    ImageDraw.Draw(im).rounded_rectangle((ow * SS, ow * SS, (w - ow) * SS, (h - ow) * SS), radius=h * SS // 3,
                                         fill=fill, outline=col, width=ow * SS)
    im = _down(im, w, h)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return drop_shadow(im, (0, 5), 8, 0.16)


NUMS = "❶❷❸❹❺❻"


@functools.lru_cache(maxsize=64)
def qchip(n, label, col, size=38):
    """Numbered question chip: coloured disc with the number + label."""
    t = text(label, size, INK, "Bold")
    d = int(size * 1.25)
    w, h = t.width + d + int(size * 1.1), t.height + int(size * 0.6)
    im = _canvas(w, h)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((3 * SS, 3 * SS, (w - 3) * SS, (h - 3) * SS), radius=h * SS // 3, fill=PANEL, outline=col,
                         width=4 * SS)
    cy = h / 2; x0 = size * 0.4
    dr.ellipse((x0 * SS, (cy - d / 2) * SS, (x0 + d) * SS, (cy + d / 2) * SS), fill=col)
    im = _down(im, w, h)
    nt = text(str(n), int(size * 0.8), WHITE, "Bold")
    im.alpha_composite(nt, (int(x0 + d / 2 - nt.width / 2), int(cy - nt.height / 2)))
    im.alpha_composite(t, (int(x0 + d + size * 0.35), (h - t.height) // 2))
    return drop_shadow(im, (0, 5), 8, 0.16)


@functools.lru_cache(maxsize=4)
def logo_disc(d):
    lg = Image.open(LOGO).convert("RGB").resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d * SS, d * SS), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * SS - 1, d * SS - 1), fill=255)
    lg.putalpha(m.resize((d, d), Image.LANCZOS))
    ring = _canvas(d + 6, d + 6)
    ImageDraw.Draw(ring).ellipse((0, 0, (d + 6) * SS - 1, (d + 6) * SS - 1), fill=WHITE, outline=NAVY, width=3 * SS)
    ring = _down(ring, d + 6, d + 6)
    ring.alpha_composite(lg, (3, 3))
    return ring


@functools.lru_cache(maxsize=2)
def handle_badge(size=22):
    """Small dark pill 'Seksaa Tech' with the logo (top of frame, like a channel handle)."""
    t = text("Seksaa Tech", size, WHITE, "SemiBold")
    lg = logo_disc(int(size * 1.2))
    w, h = t.width + lg.width + int(size * 1.4), max(t.height, lg.height) + int(size * 0.5)
    im = _canvas(w, h)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=h * SS // 2, fill=(90, 96, 110, 220))
    im = _down(im, w, h)
    im.alpha_composite(lg, (int(size * 0.3), (h - lg.height) // 2))
    im.alpha_composite(t, (int(size * 0.3) + lg.width + int(size * 0.4), (h - t.height) // 2))
    return im


# ---------------------------------------------------------------- karaoke captions
def phrases(vo):
    """Caption units: the VO's space-separated phrases (Khmer has no spaces between words)."""
    return [p for p in vo.replace("​", "").split(" ") if p]


def phrase_times(vo, dur):
    """(start, end) of each phrase, proportional to its letters over the spoken duration."""
    ps = phrases(vo)
    n = np.array([max(1, len(p)) for p in ps], float)
    b = np.concatenate([[0], np.cumsum(n) / n.sum() * dur])
    return [(float(b[i]), float(b[i + 1])) for i in range(len(ps))]


def caption_pages(vo, maxw, size):
    """Group phrase indexes into pages that fit one bar line (max 2 lines per page)."""
    ps = phrases(vo)
    sp = text_w(" ", size)
    pages, cur, lines, wcur = [], [], 1, 0.0
    for i, p in enumerate(ps):
        w = text_w(p, size)
        if cur and wcur + sp + w > maxw:              # needs a new row
            if lines == 2:
                pages.append(cur); cur, lines = [], 1
            else:
                lines += 1
            wcur = 0.0
        cur.append(i); wcur += (sp if wcur else 0.0) + w
        if p.endswith(("។", "?", "!")):               # a sentence end closes the page
            pages.append(cur); cur, lines, wcur = [], 1, 0.0
    if cur:
        pages.append(cur)
    return pages


@functools.lru_cache(maxsize=512)
def caption_sprite(words, hi, maxw, size):
    """Dark rounded bar with the page's phrases; phrase `hi` (index into words) in yellow, others white."""
    sp = text_w(" ", size)
    rows, cur, wcur = [], [], 0.0
    for k, wd in enumerate(words):
        w = text_w(wd, size)
        if cur and wcur + sp + w > maxw:
            rows.append(cur); cur, wcur = [], 0.0
        cur.append(k); wcur += (sp if wcur else 0) + w
    rows.append(cur)
    lh = int(size * 1.75)
    rw = [sum(text_w(words[k], size) for k in r) + sp * (len(r) - 1) for r in rows]
    W = int(max(rw) + size * 1.2); H = int(lh * len(rows) + size * 0.55)
    im = _canvas(W, H)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, W * SS - 1, H * SS - 1), radius=int(size * 0.55) * SS, fill=BAR + (240,))
    im = _down(im, W, H)
    f = font(size, "Bold")
    d = ImageDraw.Draw(im)
    for ri, r in enumerate(rows):
        x = (W - rw[ri]) / 2; y = size * 0.28 + ri * lh
        for k in r:
            d.text((x, y), words[k], font=f, fill=YELLOW if k == hi else WHITE)
            x += text_w(words[k], size) + sp
    return drop_shadow(im, (0, 8), 12, 0.25)


def draw_caption(img, v, vo, dur, cx, cy, maxw, size=40):
    """Karaoke caption at speech time v (s since this line's VO started)."""
    if not (-0.05 < v < dur + 0.3):
        return
    times = phrase_times(vo, dur)
    ps = phrases(vo)
    j = int(np.clip(sum(1 for a, _ in times if a <= max(0.0, v)) - 1, 0, len(ps) - 1))
    for page in caption_pages(vo, maxw, size):
        if j in page:
            words = tuple(ps[k] for k in page)
            spr = caption_sprite(words, page.index(j), maxw, size)
            k0 = times[page[0]][0]
            put(img, spr, cx, cy, scale=0.94 + 0.06 * ease_out(seg(v, k0, k0 + 0.2)))
            return


# ---------------------------------------------------------------- guide (stick figure, Seksaa logo head)
def guide(img, x, y, h, t, point=None, wave=0.0, alpha=1.0):
    """Stick figure standing with feet at (x, y), height h. point = (px, py) target for the right arm, wave 0..1."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    lw = max(4, int(h * 0.022)); col = INK + (int(255 * alpha),)
    head = h * 0.22; neck = y - h * 0.78; hip = y - h * 0.38
    sway = 3 * math.sin(t * 1.3)
    d.line((x + sway * 0.3, neck, x, hip), fill=col, width=lw)
    for s in (-1, 1):
        d.line((x, hip, x + s * h * 0.12, y), fill=col, width=lw)
    sh = (x + sway * 0.25, neck + h * 0.06)
    d.line((sh[0], sh[1], sh[0] - h * 0.16, sh[1] + h * 0.2), fill=col, width=lw)   # left arm relaxed
    if point:
        ang = math.atan2(point[1] - sh[1], point[0] - sh[0])
    else:
        ang = math.radians(-60 - 40 * abs(math.sin(t * 8)) * wave) if wave else math.radians(60)
    L = h * 0.3
    d.line((sh[0], sh[1], sh[0] + L * math.cos(ang), sh[1] + L * math.sin(ang)), fill=col, width=lw)
    img.alpha_composite(lay)
    put(img, soft_shadow(h * 0.4, h * 0.05, 0.2 * alpha), x, y + 2)
    put(img, logo_disc(int(head)), x + sway * 0.4, neck - head * 0.5, alpha=alpha, rot=4 * math.sin(t * 1.1))


# ---------------------------------------------------------------- glossy objects
def _vgrad(w, h, c_top, c_bot):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(c_top, float) * (1 - a) + np.array(c_bot, float) * a
    return np.repeat(arr, w, axis=1)


def _hgrad(w, h, stops):
    """Horizontal shading across a cylinder: stops = [(pos 0..1, (r,g,b)), ...]."""
    x = np.linspace(0, 1, w)
    out = np.zeros((w, 3))
    for c in range(3):
        out[:, c] = np.interp(x, [p for p, _ in stops], [col[c] for _, col in stops])
    return np.repeat(out[None, :, :], h, axis=0)


def cylinder_shade(base, w, h, light=0.35):
    """RGB array w x h shaded like a lit cylinder (highlight at `light`)."""
    dark = mix(base, (0, 0, 0), 0.35); hi = mix(base, WHITE, 0.55)
    return _hgrad(w, h, [(0, dark), (light - 0.2, base), (light, hi), (light + 0.18, base), (1, mix(base, (0, 0, 0), 0.45))])


@functools.lru_cache(maxsize=256)
def tank(w, h, level_q, col_q=0):
    """Glass tank (front view, slight top ellipse) filled to level (0..1, quantised to 0.005)."""
    level = level_q / 200
    w, h = max(int(w), 40), max(int(h), 60)       # pop-in from scale ~0: draw at a minimum size (put() scales it)
    e = int(w * 0.18)
    W_, H_ = int(w), int(h + e)
    body = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    # water
    wh = int((h - 10) * level)
    if wh > 2:
        wat = cylinder_shade(WATER, W_ - 12, wh, 0.3)
        wa = Image.fromarray(np.clip(wat, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        wa.putalpha(225)
        m = Image.new("L", (W_ - 12, wh + e), 0)
        md = ImageDraw.Draw(m)
        md.rectangle((0, e // 2, W_ - 12, wh + e // 2), fill=255)
        md.ellipse((0, wh, W_ - 13, wh + e - 1), fill=255)
        wa2 = Image.new("RGBA", (W_ - 12, wh + e), (0, 0, 0, 0))
        wa2.paste(wa, (0, e // 2))
        wa2.putalpha(Image.fromarray(np.minimum(np.array(m), np.array(wa2.getchannel("A")) + 0).astype(np.uint8)))
        body.alpha_composite(wa2, (6, H_ - wh - e - 4 + e // 2 - 2))
        top = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
        ty = H_ - wh - e // 2 - 6
        ImageDraw.Draw(top).ellipse((6, ty - e // 2, W_ - 7, ty + e // 2), fill=mix(WATER, WHITE, 0.45) + (235,))
        body.alpha_composite(top)
    # glass
    gl = _canvas(W_, H_)
    gd = ImageDraw.Draw(gl)
    gd.rounded_rectangle((2 * SS, e // 2 * SS, (W_ - 2) * SS, (H_ - e // 2) * SS), radius=10 * SS,
                         outline=(150, 175, 205, 255), width=4 * SS)
    gd.ellipse((2 * SS, 0, (W_ - 2) * SS, e * SS), outline=(150, 175, 205, 255), width=4 * SS)
    gd.ellipse((2 * SS, (H_ - e) * SS, (W_ - 2) * SS, H_ * SS - 1), outline=(150, 175, 205, 200), width=3 * SS)
    gl = _down(gl, W_, H_)
    sheen = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).rounded_rectangle((int(W_ * 0.14), e, int(W_ * 0.22), H_ - e), radius=6, fill=(255, 255, 255, 110))
    tint = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(tint).rounded_rectangle((4, e // 2, W_ - 4, H_ - e // 2), radius=10, fill=(200, 220, 240, 50))
    out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    out.alpha_composite(tint); out.alpha_composite(body); out.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(3)))
    out.alpha_composite(gl)
    return out


def pipe(img, x0, x1, y, th, flow=0.0, t=0.0, col=(170, 178, 192)):
    """Horizontal metal pipe from x0 to x1 at centre y; flow 0..1 shows moving water dashes."""
    w, h = int(x1 - x0), int(th)
    arr = np.clip(_vgrad(w, h, mix(col, WHITE, 0.5), mix(col, (0, 0, 0), 0.3)), 0, 255).astype(np.uint8)
    p = Image.fromarray(arr, "RGB").convert("RGBA")
    if flow > 0.01:
        lay = ImageDraw.Draw(p)
        inner = (int(h * 0.25), int(h * 0.75))
        lay.rectangle((0, inner[0], w, inner[1]), fill=mix(WATER, WHITE, 0.1))
        step = h * 1.6
        off = (t * 220 * (0.4 + flow)) % step
        for k in range(int(w / step) + 2):
            xx = k * step + off - step
            lay.rounded_rectangle((xx, inner[0] + 3, xx + step * 0.45 * flow + 4, inner[1] - 3), radius=4,
                                  fill=mix(WATER, WHITE, 0.6))
    img.alpha_composite(p, (int(x0), int(y - h / 2)))


@functools.lru_cache(maxsize=64)
def valve(s, open_q):
    """Valve wheel seen from the front: red when closed (open=0), green when open; handle rotated by opening."""
    k = open_q / 100
    col = mix(RED, GREEN, k)
    im = _canvas(s, s)
    d = ImageDraw.Draw(im)
    c = s * SS / 2; r = s * SS * 0.46
    d.ellipse((c - r, c - r, c + r, c + r), outline=col, width=int(s * SS * 0.09))
    ang = math.radians(90 * k)
    for a in (ang, ang + math.pi / 2):
        dx, dy = math.cos(a) * r, math.sin(a) * r
        d.line((c - dx, c - dy, c + dx, c + dy), fill=col, width=int(s * SS * 0.08))
    d.ellipse((c - r * 0.22, c - r * 0.22, c + r * 0.22, c + r * 0.22), fill=mix(col, (0, 0, 0), 0.25))
    return drop_shadow(_down(im, s, s), (0, 4), 6, 0.2)


def water_wheel(s, angle):
    """Paddle wheel (wooden-gold), rotated by angle degrees."""
    im = _canvas(s, s)
    d = ImageDraw.Draw(im)
    c = s * SS / 2; r = s * SS * 0.42
    wood = (196, 140, 70)
    for k in range(8):
        a = math.radians(angle + k * 45)
        x1, y1 = c + math.cos(a) * r, c + math.sin(a) * r
        d.line((c, c, x1, y1), fill=mix(wood, (0, 0, 0), 0.25), width=int(s * SS * 0.04))
        pa = a + math.pi / 2
        px, py = math.cos(pa) * s * SS * 0.1, math.sin(pa) * s * SS * 0.1
        d.polygon([(x1 - px, y1 - py), (x1 + px, y1 + py),
                   (x1 + px - math.cos(a) * s * SS * 0.14, y1 + py - math.sin(a) * s * SS * 0.14),
                   (x1 - px - math.cos(a) * s * SS * 0.14, y1 - py - math.sin(a) * s * SS * 0.14)], fill=wood)
    d.ellipse((c - r * 0.7, c - r * 0.7, c + r * 0.7, c + r * 0.7), outline=wood, width=int(s * SS * 0.035))
    d.ellipse((c - r * 0.16, c - r * 0.16, c + r * 0.16, c + r * 0.16), fill=GOLD)
    return drop_shadow(_down(im, s, s), (0, 6), 8, 0.22)


@functools.lru_cache(maxsize=8)
def battery(h, label="1.5 V"):
    """Upright AA battery, glossy: dark body + gold top band, + and - marks, label."""
    w = int(h * 0.36); cap = int(h * 0.05)
    W_, H_ = w, h + cap
    out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    body = np.clip(cylinder_shade((40, 44, 56), w, h, 0.32), 0, 255).astype(np.uint8)
    b = Image.fromarray(body, "RGB").convert("RGBA")
    band = np.clip(cylinder_shade(GOLD, w, int(h * 0.3), 0.32), 0, 255).astype(np.uint8)
    b.paste(Image.fromarray(band, "RGB").convert("RGBA"), (0, 0))
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=int(w * SS * 0.18), fill=255)
    b.putalpha(m.resize((w, h), Image.LANCZOS))
    out.alpha_composite(b, (0, cap))
    nub = np.clip(cylinder_shade((200, 204, 212), int(w * 0.36), cap + 4, 0.35), 0, 255).astype(np.uint8)
    out.alpha_composite(Image.fromarray(nub, "RGB").convert("RGBA"), (int(w * 0.32), 0))
    lab = text(label, int(w * 0.26), WHITE, "Bold").rotate(90, expand=True)
    out.alpha_composite(lab, ((W_ - lab.width) // 2, cap + int(h * 0.55) - lab.height // 2))
    plus = text("+", int(w * 0.34), DARKTXT, "Bold")
    out.alpha_composite(plus, ((W_ - plus.width) // 2, cap + int(h * 0.15) - plus.height // 2))
    return drop_shadow(out, (6, 14), 14, 0.25)


def bulb(s, on):
    """Light bulb, glass + screw base; on 0..1 = warm glow."""
    W_, H_ = int(s), int(s * 1.45)
    pad = int(s * 1.2)
    out = Image.new("RGBA", (W_ + 2 * pad, H_ + 2 * pad), (0, 0, 0, 0))
    ox, oy = pad, pad
    if on > 0.01:
        g = Image.new("RGBA", out.size, (0, 0, 0, 0))
        r = s * (0.55 + 0.35 * on)
        ImageDraw.Draw(g).ellipse((ox + W_ / 2 - r, oy + s * 0.48 - r, ox + W_ / 2 + r, oy + s * 0.48 + r),
                                  fill=(255, 214, 90, int(170 * on)))
        out.alpha_composite(g.filter(ImageFilter.GaussianBlur(s * 0.18)))
    im = _canvas(W_, H_)
    d = ImageDraw.Draw(im)
    glass = mix((235, 240, 248), (255, 236, 150), on)
    d.ellipse((s * 0.06 * SS, 0, s * 0.94 * SS, s * 0.88 * SS), fill=glass + (235,), outline=(170, 180, 200), width=3 * SS)
    d.polygon([(s * 0.3 * SS, s * 0.78 * SS), (s * 0.7 * SS, s * 0.78 * SS), (s * 0.64 * SS, s * 1.05 * SS),
               (s * 0.36 * SS, s * 1.05 * SS)], fill=glass + (235,))
    fil = mix((120, 110, 100), (255, 150, 20), on)
    d.line((s * 0.42 * SS, s * 1.0 * SS, s * 0.42 * SS, s * 0.55 * SS, s * 0.58 * SS, s * 0.55 * SS, s * 0.58 * SS,
            s * 1.0 * SS), fill=fil, width=3 * SS)
    for k in range(4):
        y = (s * 1.05 + k * s * 0.08) * SS
        d.rounded_rectangle((s * 0.34 * SS, y, s * 0.66 * SS, y + s * 0.07 * SS), radius=4 * SS,
                            fill=mix((190, 194, 204), (120, 124, 136), k / 3))
    d.ellipse((s * 0.44 * SS, s * 1.36 * SS, s * 0.56 * SS, s * 1.44 * SS), fill=(60, 64, 76))
    d.ellipse((s * 0.2 * SS, s * 0.12 * SS, s * 0.34 * SS, s * 0.4 * SS), fill=(255, 255, 255, 150))
    out.alpha_composite(_down(im, W_, H_), (ox, oy))
    return out


@functools.lru_cache(maxsize=8)
def resistor(w):
    """Beige resistor body with colour bands and leads (horizontal)."""
    h = int(w * 0.3); L = int(w * 0.25)
    W_ = w + 2 * L
    out = Image.new("RGBA", (W_, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.line((0, h // 2, W_, h // 2), fill=(160, 164, 172), width=max(3, h // 10))
    body = np.clip(np.transpose(cylinder_shade((222, 196, 150), h, w, 0.3), (1, 0, 2)), 0, 255).astype(np.uint8)
    b = Image.fromarray(body, "RGB").convert("RGBA")
    bd = ImageDraw.Draw(b)
    for k, c in enumerate(((240, 140, 30), (240, 140, 30), (30, 30, 30), GOLD)):
        x = w * (0.22 + 0.15 * k) + (w * 0.08 if k == 3 else 0)
        bd.rectangle((x, 0, x + w * 0.07, h), fill=c)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=255)
    b.putalpha(m)
    out.alpha_composite(b, (L, 0))
    return drop_shadow(out, (0, 10), 10, 0.22)


# ---------------------------------------------------------------- cards / table / equation
@functools.lru_cache(maxsize=128)
def card(lines, w, size=34, col=BLUE):
    """White rounded card with a coloured left stripe; lines = tuple of (text, colour|None)."""
    sprs = [text(t, size if i else int(size * 1.08), c or INK, "Bold" if i == 0 else "SemiBold") for i, (t, c) in enumerate(lines)]
    h = sum(s.height for s in sprs) + int(size * 0.5) * (len(sprs) - 1) + int(size * 1.3)
    im = _canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=22 * SS, fill=PANEL)
    d.rounded_rectangle((0, 0, 14 * SS, h * SS - 1), radius=7 * SS, fill=col)
    im = _down(im, w, h)
    y = int(size * 0.65)
    for s in sprs:
        im.alpha_composite(s, (int(size * 1.0), y)); y += s.height + int(size * 0.5)
    return drop_shadow(im, (0, 10), 14, 0.18)


def eq_row(img, cx, cy, parts, lt, t0, size=64, gap=18, stagger=0.35):
    """Equation built left to right: parts = [(text, colour)], each pops in stagger s apart from t0."""
    sprs = [text(p, size, c, "Bold") for p, c in parts]
    total = sum(s.width for s in sprs) + gap * (len(sprs) - 1)
    x = cx - total / 2
    for k, s in enumerate(sprs):
        tk = t0 + k * stagger
        if lt >= tk:
            put(img, s, x + s.width / 2, cy, scale=pop(lt, tk), alpha=ease_out(seg(lt, tk, tk + 0.2)))
        x += s.width + gap


@functools.lru_cache(maxsize=64)
def table_row(sym, col, line1, line2, w, size=28, hi=True):
    """Compact row: coloured square badge with the unit symbol + two text lines."""
    t1 = text(line1, size, INK, "Bold"); t2 = text(line2, size, INK if hi else GREY, "SemiBold")
    h = t1.height + t2.height + int(size * 1.1)
    im = _canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=18 * SS, fill=PANEL, outline=col if hi else (70, 76, 94),
                        width=3 * SS)
    b = h - int(size * 0.7)
    d.rounded_rectangle((size * 0.35 * SS, size * 0.35 * SS, (size * 0.35 + b) * SS, (size * 0.35 + b) * SS),
                        radius=14 * SS, fill=col)
    im = _down(im, w, h)
    st = text(sym, int(b * 0.55), WHITE, "Bold")
    im.alpha_composite(st, (int(size * 0.35 + b / 2 - st.width / 2), int(size * 0.35 + b / 2 - st.height / 2)))
    x = int(size * 0.35 + b + size * 0.6)
    im.alpha_composite(t1, (x, int(size * 0.45)))
    im.alpha_composite(t2, (x, int(size * 0.45) + t1.height + int(size * 0.25)))
    return drop_shadow(im, (0, 6), 10, 0.16)


@functools.lru_cache(maxsize=32)
def check_row(label, w, col=GREEN, size=34, done=True):
    t = text(label, size, INK, "Bold")
    h = t.height + int(size * 0.7)
    im = _canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=h * SS // 3, fill=PANEL, outline=col, width=3 * SS)
    b = h * 0.62; x0 = h * 0.2; y0 = (h - b) / 2
    d.rounded_rectangle((x0 * SS, y0 * SS, (x0 + b) * SS, (y0 + b) * SS), radius=8 * SS, fill=col if done else PANEL,
                        outline=col, width=3 * SS)
    if done:
        d.line(((x0 + b * 0.22) * SS, (y0 + b * 0.52) * SS, (x0 + b * 0.43) * SS, (y0 + b * 0.74) * SS,
                (x0 + b * 0.8) * SS, (y0 + b * 0.28) * SS), fill=WHITE, width=int(b * 0.14 * SS), joint="curve")
    im = _down(im, w, h)
    im.alpha_composite(t, (int(x0 + b + size * 0.5), (h - t.height) // 2))
    return drop_shadow(im, (0, 6), 10, 0.16)


def dots_along(img, pts, t, speed=160, gap=46, r=7, col=YELLOW, alpha=1.0):
    """Moving charge dots along a closed polyline pts (current flow)."""
    segs, L = [], 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        l = math.dist(a, b); segs.append((a, b, l)); L += l
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    off = (t * speed) % gap
    s = off
    while s < L:
        acc = 0.0
        for a, b, l in segs:
            if acc + l >= s:
                k = (s - acc) / l
                x, y = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * alpha),), outline=(255, 255, 255, int(200 * alpha)))
                break
            acc += l
        s += gap
    img.alpha_composite(lay)
