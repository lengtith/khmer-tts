"""iInvited Partner Program — Khmer VO motion ad, 9:16 (TikTok / FB-IG Reels).

cd ad_motion && ../.venv/bin/python iinvited/render.py [out.mp4]
  STILLS=1   → iinvited/out/stills/<id>_<pct>.png (no video)
  VO_DIR     → default voices/maly/iinvited/vo
No music: synthesized SFX (iinvited/sfx.py) + mastered Maly VO.
"""
import functools, json, math, os, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(D))
import contact  # noqa: E402  single source of truth for phone/email
import sfx      # noqa: E402

W, H, FPS = 1080, 1920, 30
REC = pathlib.Path("/Users/sareuon/Documents/Videos/iInvited/partner-signup")
SCREENS = pathlib.Path("/Users/sareuon/Documents/iInvited/tvc-assets/product-screens")
LOGO = D / "assets" / "logo.png"
FONT = str(ROOT / "fonts" / "KantumruyPro.ttf")
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "iinvited_v2" / "vo"))

PINK = (254, 16, 112); PINK_D = (190, 8, 84); PINK_L = (255, 120, 170)
GOLD = (243, 188, 82); GOLD_L = (255, 226, 160)
PLUM = (28, 6, 22); PLUM2 = (74, 12, 50)
WHITE = (255, 255, 255); CREAM = (252, 247, 241); INK = (40, 22, 34); GREY = (150, 140, 146)

LEAD, GAP, END_HOLD, XF = 0.35, 0.32, 2.4, 0.34
CAP_Y = 1545
VOICE_FX = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")


# ---------------------------------------------------------------- easing
def cl(x): return max(0.0, min(1.0, x))
def ease(t): return 0.5 - 0.5 * math.cos(math.pi * cl(t))
def eout(t): t = cl(t); return 1 - (1 - t) ** 3
def eback(t, s=1.7): t = cl(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2
def lerp(a, b, k): return a + (b - a) * k


def spring(t, f=2.2, damp=5.0):
    """0→1 with overshoot wobble (for stamps / pops)."""
    if t <= 0: return 0.0
    return 1 - math.exp(-damp * t) * math.cos(2 * math.pi * f * t)


# ---------------------------------------------------------------- text & sprites
@functools.lru_cache(maxsize=None)
def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, int(size), layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_name(weight)
    return f


@functools.lru_cache(maxsize=512)
def text_sprite(text, size, color=WHITE, weight="Bold", glow=None, shadow=True, track=0):
    f = font(size, weight)
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d0.textbbox((0, 0), text, font=f)
    pad = int(size * 0.5)
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=color + (255,))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.55)))
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.08))
        out.alpha_composite(sh, (0, int(size * 0.05)))
    if glow:
        g = Image.new("RGBA", im.size, glow + (0,))
        g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(size * 0.22)).point(lambda v: min(255, v * 2)))
        out.alpha_composite(g)
    out.alpha_composite(im)
    return out


def put(img, spr, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    """Composite a sprite centred at (cx, cy)."""
    if alpha <= 0.003 or scale <= 0.01:
        return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if rot:
        spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(round(cx - spr.width / 2)), int(round(cy - spr.height / 2))
    # clip to canvas
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(spr.width, W - x), min(spr.height, H - y)
    if ex <= sx or ey <= sy:
        return
    if (sx, sy, ex, ey) != (0, 0, spr.width, spr.height):
        spr = spr.crop((sx, sy, ex, ey))
    img.alpha_composite(spr, (x + sx, y + sy))


@functools.lru_cache(maxsize=256)
def rrect(w, h, r, fill=WHITE, outline=None, ow=0, shadow=0, grad=None):
    """Rounded rect sprite, optional drop shadow + vertical gradient (grad=(top,bottom))."""
    m = shadow * 2
    im = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("L", im.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle([m, m + shadow // 2, m + w, m + h + shadow // 2], r, fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(shadow / 2))
        im.paste((0, 0, 0, 255), (0, 0), sh)
        im.putalpha(sh)
    body = Image.new("RGBA", (w, h), fill + (255,))
    if grad:
        g = np.linspace(0, 1, h)[:, None, None]
        arr = (np.array(grad[0]) * (1 - g) + np.array(grad[1]) * g).repeat(w, 1)
        body = Image.fromarray(np.concatenate([arr, np.full((h, w, 1), 255)], 2).astype(np.uint8), "RGBA")
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], r * 2, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    body.putalpha(mask)
    im.alpha_composite(body, (m, m))
    if outline:
        ol = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle([ow, ow, w * 2 - 1 - ow, h * 2 - 1 - ow], r * 2, outline=outline + (255,), width=ow * 2)
        im.alpha_composite(ol.resize((w, h), Image.LANCZOS), (m, m))
    return im


@functools.lru_cache(maxsize=64)
def glow(radius, color, strength=1.0):
    s = radius * 2
    yy, xx = np.mgrid[0:s, 0:s]
    r = np.sqrt((xx - radius) ** 2 + (yy - radius) ** 2) / radius
    a = np.clip(1 - r, 0, 1) ** 2 * strength
    arr = np.zeros((s, s, 4), np.uint8); arr[..., :3] = color; arr[..., 3] = (a * 255).clip(0, 255)
    return Image.fromarray(arr, "RGBA")


@functools.lru_cache(maxsize=None)
def logo(size):
    im = Image.open(LOGO).convert("RGBA")
    big = im.resize((size, size), Image.LANCZOS)
    return big.filter(ImageFilter.UnsharpMask(2, 80, 2))


# ---------------------------------------------------------------- vector icons (drawn 4x, downsampled)
@functools.lru_cache(maxsize=None)
def icon(name, s, color=WHITE):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = color + (255,)
    lw = max(4, S // 14)
    if name == "envelope":
        d.rounded_rectangle([S*.1, S*.24, S*.9, S*.78], S*.06, outline=c, width=lw)
        d.line([S*.12, S*.28, S*.5, S*.55, S*.88, S*.28], fill=c, width=lw, joint="curve")
    elif name == "print":
        d.rectangle([S*.28, S*.12, S*.72, S*.36], outline=c, width=lw)
        d.rounded_rectangle([S*.1, S*.36, S*.9, S*.7], S*.06, outline=c, width=lw)
        d.rectangle([S*.28, S*.56, S*.72, S*.88], fill=(0, 0, 0, 0), outline=c, width=lw)
    elif name == "camera":
        d.rounded_rectangle([S*.08, S*.28, S*.92, S*.82], S*.08, outline=c, width=lw)
        d.rectangle([S*.34, S*.18, S*.62, S*.3], fill=c)
        d.ellipse([S*.32, S*.38, S*.68, S*.74], outline=c, width=lw)
    elif name == "rings":
        d.ellipse([S*.08, S*.3, S*.56, S*.78], outline=c, width=lw)
        d.ellipse([S*.44, S*.3, S*.92, S*.78], outline=c, width=lw)
        d.polygon([(S*.26, S*.3), (S*.32, S*.16), (S*.38, S*.3)], fill=c)
    elif name == "heart":
        d.ellipse([S*.1, S*.18, S*.52, S*.6], fill=c); d.ellipse([S*.48, S*.18, S*.9, S*.6], fill=c)
        d.polygon([(S*.13, S*.48), (S*.87, S*.48), (S*.5, S*.88)], fill=c)
    elif name == "phone":
        d.rounded_rectangle([S*.28, S*.08, S*.72, S*.92], S*.08, outline=c, width=lw)
        d.ellipse([S*.46, S*.78, S*.54, S*.86], fill=c)
    elif name == "plane":
        d.polygon([(S*.06, S*.46), (S*.94, S*.12), (S*.7, S*.88), (S*.46, S*.6)], fill=c)
        d.polygon([(S*.46, S*.6), (S*.94, S*.12), (S*.4, S*.82)], fill=tuple(int(v*.75) for v in color) + (255,))
    elif name == "text":
        f = ImageFont.truetype(FONT, int(S * .62)); f.set_variation_by_name("Bold")
        d.text((S / 2, S / 2), "Aa", font=f, fill=c, anchor="mm")
    elif name == "photo":
        d.rounded_rectangle([S*.08, S*.16, S*.92, S*.84], S*.08, outline=c, width=lw)
        d.polygon([(S*.16, S*.76), (S*.4, S*.44), (S*.58, S*.66), (S*.7, S*.52), (S*.86, S*.76)], fill=c)
        d.ellipse([S*.62, S*.26, S*.76, S*.4], fill=c)
    elif name == "palette":
        for (x, y, col) in ((.3, .3, (255, 90, 140)), (.7, .3, GOLD), (.3, .7, (120, 170, 255)), (.7, .7, (110, 210, 150))):
            d.ellipse([S*(x-.18), S*(y-.18), S*(x+.18), S*(y+.18)], fill=col + (255,))
    elif name == "music":
        d.ellipse([S*.12, S*.62, S*.4, S*.86], fill=c); d.ellipse([S*.56, S*.54, S*.84, S*.78], fill=c)
        d.rectangle([S*.34, S*.16, S*.4, S*.74], fill=c); d.rectangle([S*.78, S*.08, S*.84, S*.66], fill=c)
        d.polygon([(S*.34, S*.16), (S*.84, S*.08), (S*.84, S*.24), (S*.34, S*.32)], fill=c)
    elif name == "mail":
        return icon("envelope", s, color)
    elif name == "check":
        d.line([S*.18, S*.52, S*.42, S*.74, S*.84, S*.28], fill=c, width=int(lw * 1.4), joint="curve")
    elif name == "pin":
        d.ellipse([S*.24, S*.08, S*.76, S*.6], fill=c)
        d.polygon([(S*.28, S*.44), (S*.72, S*.44), (S*.5, S*.92)], fill=c)
        d.ellipse([S*.4, S*.22, S*.6, S*.42], fill=(0, 0, 0, 0))
    elif name == "qr":
        for (x, y) in ((.08, .08), (.6, .08), (.08, .6)):
            d.rectangle([S*x, S*y, S*(x+.32), S*(y+.32)], outline=c, width=lw)
            d.rectangle([S*(x+.11), S*(y+.11), S*(x+.21), S*(y+.21)], fill=c)
        for (x, y) in ((.62, .62), (.8, .62), (.62, .8), (.8, .82), (.71, .71)):
            d.rectangle([S*x, S*y, S*(x+.1), S*(y+.1)], fill=c)
    elif name == "users":
        d.ellipse([S*.18, S*.14, S*.46, S*.42], fill=c); d.ellipse([S*.54, S*.14, S*.82, S*.42], fill=c)
        d.pieslice([S*.04, S*.48, S*.6, S*1.1], 180, 360, fill=c); d.pieslice([S*.4, S*.48, S*.96, S*1.1], 180, 360, fill=c)
    elif name == "spark":
        cx = cy = S / 2
        d.polygon([(cx, S*.04), (cx+S*.1, cy-S*.1), (S*.96, cy), (cx+S*.1, cy+S*.1), (cx, S*.96), (cx-S*.1, cy+S*.1), (S*.04, cy), (cx-S*.1, cy-S*.1)], fill=c)
    elif name == "tag":
        d.polygon([(S*.1, S*.5), (S*.42, S*.12), (S*.9, S*.12), (S*.9, S*.6), (S*.52, S*.9)], outline=c, width=lw)
        d.ellipse([S*.66, S*.26, S*.78, S*.38], fill=c)
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def chip(label, ic=None, size=46, fill=WHITE, fg=INK, icol=PINK, pad=34, h=None):
    ts = text_sprite(label, size, fg, "Bold", shadow=False)
    h = h or int(size * 2.2)
    iw = int(h * 0.62) if ic else 0
    w = int(ts.width - size + pad * 2 + (iw + 20 if ic else 0))
    im = rrect(w, h, h // 2, fill, shadow=18).copy()
    m = 36
    x = m + pad
    if ic:
        circ = rrect(iw + 18, iw + 18, (iw + 18) // 2, icol)
        im.alpha_composite(circ, (x - 8, m + (h - iw - 18) // 2))
        im.alpha_composite(icon(ic, int(iw * 0.72), WHITE), (x - 8 + (iw + 18 - int(iw * .72)) // 2, m + (h - int(iw * .72)) // 2))
        x += iw + 26
    im.alpha_composite(ts, (x - size // 2, m + (h - ts.height) // 2))
    return im


# ---------------------------------------------------------------- devices
@functools.lru_cache(maxsize=8)
def phone_frame(iw, ih):
    b = int(iw * 0.045); r = int(iw * 0.14)
    fw, fh = iw + 2 * b, ih + 2 * b
    fr = rrect(fw, fh, r, (18, 14, 18), shadow=40, outline=(70, 60, 70), ow=3).copy()
    mask = Image.new("L", (iw * 2, ih * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw * 2 - 1, ih * 2 - 1], (r - b) * 2, fill=255)
    return fr, mask.resize((iw, ih), Image.LANCZOS), b


def phone(screen, iw):
    """Return RGBA sprite of a phone showing `screen` (PIL image), inner width iw."""
    ih = int(iw * 1280 / 591)
    fr, mask, b = phone_frame(iw, ih)
    out = fr.copy(); m = 80
    sc = screen.convert("RGBA").resize((iw, ih), Image.BICUBIC); sc.putalpha(mask)
    out.alpha_composite(sc, (m + b, m + b))
    isl = rrect(int(iw * .3), int(iw * .07), int(iw * .035), (8, 8, 8))
    out.alpha_composite(isl, (m + b + (iw - isl.width) // 2, m + b + int(iw * .02)))
    return out


@functools.lru_cache(maxsize=8)
def browser_chrome(w, h):
    bar = 54
    im = rrect(w, h + bar, 26, WHITE, shadow=44).copy()
    d = ImageDraw.Draw(im); m = 88
    for i, col in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse([m + 26 + i * 30, m + 19, m + 42 + i * 30, m + 35], fill=col)
    url = rrect(int(w * .5), 32, 16, (242, 238, 240))
    im.alpha_composite(url, (m + (w - url.width) // 2 - 36, m + 11 - 36 + 0))
    ts = text_sprite("partner.iinvited.io", 20, (120, 110, 116), "Medium", shadow=False)
    im.alpha_composite(ts, (m + (w - ts.width) // 2, m + 27 - ts.height // 2))
    return im, bar, m


def browser(content, w):
    """content: PIL RGB frame → card sprite of width w (content scaled to w)."""
    h = int(content.height * w / content.width)
    im, bar, m = browser_chrome(w, h)
    im = im.copy()
    c = content.convert("RGBA").resize((w, h), Image.BICUBIC)
    mask = Image.new("L", (w, h), 255)
    ImageDraw.Draw(mask).rounded_rectangle([0, -40, w - 1, h - 1], 26, fill=255)
    mk = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mk).rounded_rectangle([0, -80, w * 2 - 1, h * 2 - 1], 52, fill=255)
    c.putalpha(mk.resize((w, h), Image.LANCZOS))
    im.alpha_composite(c, (m, m + bar))
    return im


# ---------------------------------------------------------------- screen-recording reader
class Rec:
    """Sequential reader of a cropped, sped-up segment of a recording."""

    def __init__(self, name, t0, t1, crop, out_w, speed=1.0):
        self.args = (name, t0, t1, crop, out_w, speed)
        cw, ch = crop[2], crop[3]
        self.w = out_w; self.h = int(round(ch * out_w / cw / 2)) * 2
        self.n = max(1, int((t1 - t0) / speed * FPS))
        self.proc = None; self.idx = -1; self.last = None

    def _open(self):
        name, t0, t1, (x, y, cw, ch), ow, sp = self.args
        vf = f"crop={cw}:{ch}:{x}:{y},scale={self.w}:{self.h}:flags=lanczos,setpts=(PTS-STARTPTS)/{sp},fps={FPS}"
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", str(REC / name),
                                      "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.idx = -1

    def get(self, lt):
        want = min(self.n - 1, max(0, int(lt * FPS)))
        if self.proc is None or want < self.idx:
            if self.proc: self.proc.kill()
            self._open()
        fs = self.w * self.h * 3
        while self.idx < want:
            buf = self.proc.stdout.read(fs)
            if len(buf) < fs:
                self.n = self.idx + 1; break
            self.last = Image.frombuffer("RGB", (self.w, self.h), buf); self.idx += 1
        return self.last


@functools.lru_cache(maxsize=None)
def screen(name):
    if name.startswith("@"):
        return Image.open(D / "assets" / name[1:]).convert("RGB")
    return Image.open(SCREENS / f"{name}.jpg").convert("RGB")


# ---------------------------------------------------------------- user's poster as a cinematic backdrop
@functools.lru_cache(maxsize=None)
def poster_layers():
    im = Image.open(D / "assets" / "poster.png").convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    sharp = im.crop((x, y, x + W, y + H))
    blur = sharp.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    g = np.linspace(0, 1, H)[:, None, None]
    shade = np.zeros((H, W, 4), np.float32); shade[..., :3] = PLUM
    shade[..., 3] = 255 * (0.55 + 0.45 * g[..., 0] ** 1.4)
    return sharp, blur, Image.fromarray(shade.astype(np.uint8), "RGBA")


@functools.lru_cache(maxsize=None)
def console_layers():
    im = Image.open(D / "assets" / "console_templates.png").convert("RGB")
    im = im.crop((0, 60, im.width, im.height))                     # drop the black strip at the top
    s = H / im.height
    big = im.resize((int(im.width * s), H), Image.BILINEAR)
    x = int(big.width * 0.62 - W / 2)                               # centre on the template cards
    cover = big.crop((x, 0, x + W, H))
    blur = cover.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    return im, blur


@functools.lru_cache(maxsize=None)
def console_card():
    im = Image.open(D / "assets" / "console_templates.png").convert("RGB")
    crop = im.crop((1020, 420, 3024, 1964))                         # categories + template cards (incl. -90%)
    cw = 1000
    return browser(crop.resize((cw, int(cw * crop.height / crop.width)), Image.LANCZOS), cw)


def console_bg(img, lt, dur, kb):
    """First frame: the partner console (template cards) in a browser window over its own blurred copy;
    it pushes back and fades as the hook labels arrive."""
    _, blur = console_layers()
    img.paste(blur.convert("RGBA"), (0, 0))
    img.alpha_composite(Image.new("RGBA", (W, H), PLUM + (int(255 * lerp(0.62, 0.8, kb)),)))
    put(img, glow(560, PINK, 0.45 * (1 - kb)), W / 2, 960)
    sc = (1.04 + 0.04 * lt) * lerp(1.0, 0.85, kb)
    put(img, console_card(), W / 2, lerp(960, 1000, kb), lerp(1.0, 0.2, kb), sc)
    if kb < 0.6:
        a = 1 - kb / 0.6
        put(img, lockup(50), W / 2, 330, a)
        put(img, text_sprite("Partner Console", 40, GOLD_L, "SemiBold"), W / 2, 445, a)


def poster_bg(img, blur_k, dark, zoom=1.0):
    sharp, blur, shade = poster_layers()
    base = Image.blend(sharp, blur, cl(blur_k)) if 0 < blur_k < 1 else (blur if blur_k >= 1 else sharp)
    if zoom != 1.0:
        w, h = int(W / zoom), int(H / zoom)
        base = base.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.BILINEAR)
    img.paste(base.convert("RGBA"), (0, 0))
    sh = shade.copy(); sh.putalpha(shade.getchannel("A").point(lambda v: int(v * dark)))
    img.alpha_composite(sh)


@functools.lru_cache(maxsize=None)
def rec_still(name, t, crop):
    x, y, w, h = crop
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(REC / name), "-frames:v", "1",
                                   "-vf", f"crop={w}:{h}:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return Image.frombuffer("RGB", (w, h), raw)


# ---------------------------------------------------------------- background + post
def _bg_base():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = yy / H
    base = np.array(PLUM2, np.float32) * (1 - k[..., None]) * 0.9 + np.array(PLUM, np.float32) * k[..., None]
    r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .32) / H) ** 2)
    base += np.clip(1 - r * 2.2, 0, 1)[..., None] ** 2 * np.array([120, 10, 60], np.float32)
    return Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA")


BG = None
BOKEH = [(np.random.default_rng(i).uniform(0, W), np.random.default_rng(i + 99).uniform(0, H),
          int(np.random.default_rng(i + 7).uniform(60, 190)), i % 3) for i in range(14)]


def background(t):
    global BG
    if BG is None:
        BG = _bg_base()
    img = BG.copy()
    for i, (x, y, r, c) in enumerate(BOKEH):
        col = (PINK, GOLD, PINK_L)[c]
        yy = (y - t * (18 + i * 3)) % (H + 400) - 200
        xx = x + 40 * math.sin(t * .4 + i)
        put(img, glow(r, col, 0.18 + 0.1 * (i % 2)), xx, yy)
    return img


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = (1 - 0.38 * np.clip((((_xx - W / 2) / (W * .75)) ** 2 + ((_yy - H / 2) / (H * .72)) ** 2) - 0.15, 0, 1))[..., None]
GRAIN = [np.random.default_rng(s).normal(0, 4.0, (H, W, 1)).astype(np.float32) for s in range(4)]
del _yy, _xx


def post(img, f):
    a = np.asarray(img.convert("RGB"), np.float32) * VIGNETTE + GRAIN[f % 4]
    return a.clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------- script / timing
LINES = json.loads(pathlib.Path(os.environ.get("SCRIPT", D / "script.json")).read_text())
IDX = {l["id"]: l for l in LINES}


def phrase_t(lid, phrase, vo_dur):
    """Approx time (from VO start) where `phrase` is spoken, by character position."""
    txt = IDX[lid]["vo"].replace(" ", "")
    i = txt.find(phrase.replace(" ", ""))
    off = LEAD if lid == LINES[0]["id"] else 0.12        # scene time where the VO starts (see timeline())
    return off + (max(0.0, i / max(1, len(txt)) * vo_dur) if i >= 0 else 0.0)


def caption_chunks(text, maxw=820, size=50):
    words = text.split(" "); out, cur = [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if cur and font(size).getlength(cand) > maxw:
            out.append(cur); cur = w_
        else:
            cur = cand
    if cur: out.append(cur)
    return out


@functools.lru_cache(maxsize=128)
def caption_sprite(text):
    ts = text_sprite(text, 50, WHITE, "SemiBold", shadow=False)
    w, h = ts.width - 50 + 60, ts.height - 50 + 34
    box = rrect(w, h, 26, (24, 4, 18), shadow=0).copy()
    box.putalpha(box.getchannel("A").point(lambda v: int(v * 0.78)))
    box.alpha_composite(ts, ((w - ts.width) // 2, (h - ts.height) // 2))
    return box


# ---------------------------------------------------------------- shared scene bits
def head(img, lt, step_txt, title, sub=None, y=330):
    """Step pill + headline block, animated in."""
    k = eback(lt / 0.45)
    if step_txt:
        put(img, chip(step_txt, None, 34, PINK, WHITE, pad=26, h=66), W / 2, y, cl(lt / 0.2), 0.6 + 0.4 * k)
    put(img, text_sprite(title, 84, WHITE, glow=PINK), W / 2, y + 108 + (1 - eout(lt / 0.5)) * 40, cl((lt - 0.08) / 0.3))
    if sub:
        put(img, text_sprite(sub, 50, GOLD_L, "SemiBold"), W / 2, y + 200 + (1 - eout((lt - .15) / .5)) * 30, cl((lt - 0.2) / 0.3))


def num_badge(img, lt, n, title, sub=None):
    """Benefit header: gold number + title."""
    k = eback(lt / 0.5)
    put(img, text_sprite(f"0{n}", 150, GOLD, "Bold", glow=GOLD), W / 2, 330, cl(lt / .2), 0.5 + 0.5 * k)
    put(img, text_sprite("អត្ថប្រយោជន៍", 34, GOLD_L, "Medium"), W / 2, 225, cl(lt / .3) * 0.85)
    put(img, text_sprite(title, 80, WHITE, glow=PINK), W / 2, 470 + (1 - eout((lt - .1) / .5)) * 40, cl((lt - .1) / .3))
    if sub:
        put(img, text_sprite(sub, 50, GOLD_L, "SemiBold"), W / 2, 560 + (1 - eout((lt - .2) / .5)) * 30, cl((lt - .25) / .3))
    # 4 progress dots
    for i in range(4):
        on = i < n
        put(img, rrect(46 if i == n - 1 else 18, 18, 9, GOLD if on else (110, 60, 90)), W / 2 - 60 + i * 40 + (14 if i >= n else 0) - (0 if i < n - 1 else 0), 150, cl(lt / .3))


BENEFITS = [("ចូលរួមឥតគិតថ្លៃ", "heart"), ("ឈ្មោះហាងលើធៀប", "envelope"), ("តម្លៃពិសេសដៃគូ", "tag"), ("រចនាផ្ទាល់ខ្លួន", "palette")]
ROW_Y, ROW_GAP = 455, 430


def benefit_row(img, lt, k):
    """Continuous benefit carousel shared by the 4 benefit scenes (k = index of this scene's benefit).
    At a scene start the row is where the previous scene left it, then slides one step left."""
    first = k == 0
    put(img, text_sprite("អត្ថប្រយោជន៍សម្រាប់ដៃគូ", 44, GOLD_L, "SemiBold"), W / 2, 215, cl(lt / .3) if first else 1)
    pos = k - 1 + eout((lt - 0.05) / 0.5) if not first else 0.0
    for i, (title, ic) in enumerate(BENEFITS):
        d = i - pos
        act = max(0.0, 1 - abs(d))
        x = W / 2 + d * ROW_GAP
        sc = 0.8 + 0.25 * act
        al = 0.45 + 0.55 * act
        if first:   # row enters from the right on the first benefit
            e = eout((lt - i * 0.07) / 0.55)
            x += (1 - e) * 900; al *= cl((lt - i * .07) / .25)
        if act > 0.5:
            put(img, glow(260, PINK, 0.45 * act), x, ROW_Y)
        put(img, benefit_card(i, title, ic), x, ROW_Y, al, sc)
    # progress dots
    for i in range(4):
        cur = pos if not first else 0
        on = i <= round(cur)
        put(img, rrect(18, 18, 9, GOLD if on else (110, 60, 90)), W / 2 - 60 + i * 40, 640, cl(lt / .3) if first else 1)


@functools.lru_cache(maxsize=None)
def benefit_card(i, title, ic):
    w, h = 400, 230
    b = rrect(w, h, 36, WHITE, shadow=26).copy(); m = 52
    circ = rrect(96, 96, 48, PINK, grad=(PINK_L, PINK)); b.alpha_composite(circ, (m + 34, m + 30))
    b.alpha_composite(icon(ic, 60, WHITE), (m + 52, m + 48))
    put_local(b, text_sprite(f"0{i + 1}", 76, GOLD, "Bold", shadow=False), m + w - 90, m + 78)
    put_local(b, text_sprite(title, 44, INK, "Bold", shadow=False), m + w / 2, m + 175)
    return b


def sparkle_field(img, lt, cx, cy, spread=360, n=14, seed=1, col=GOLD_L):
    r = np.random.default_rng(seed)
    for i in range(n):
        ph = (lt * 0.9 + r.uniform(0, 1)) % 1.0
        x = cx + r.uniform(-spread, spread); y = cy + r.uniform(-spread, spread) - ph * 120
        s = math.sin(ph * math.pi)
        put(img, star(int(r.uniform(18, 40))), x, y, s * 0.9, 0.4 + 0.6 * s, rot=lt * 90)


@functools.lru_cache(maxsize=None)
def star(s, col=GOLD_L):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2
    pts = []
    for i in range(8):
        a = i * math.pi / 4; rr = c if i % 2 == 0 else c * 0.22
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=col + (255,))
    im = im.resize((s, s), Image.LANCZOS)
    g = glow(s, col, 0.5).resize((s * 2, s * 2))
    out = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(im, (s // 2, s // 2))
    return out


@functools.lru_cache(maxsize=None)
def coin(s):
    im = Image.new("RGBA", (s * 4, s * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s * 4 - 1, s * 4 - 1], fill=(214, 150, 40, 255))
    d.ellipse([s * .35, s * .35, s * 3.65, s * 3.65], fill=GOLD + (255,))
    f = font(int(s * 2.6)); d.text((s * 2, s * 2.05), "$", font=f, fill=(150, 96, 10, 255), anchor="mm")
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def rays(r, col=GOLD, n=16):
    S = r * 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        a0 = i * 2 * math.pi / n; a1 = a0 + math.pi / n * 0.55
        d.polygon([(r, r), (r + r * math.cos(a0), r + r * math.sin(a0)), (r + r * math.cos(a1), r + r * math.sin(a1))], fill=col + (60,))
    m = Image.fromarray((np.clip(1 - np.sqrt(((np.mgrid[0:S, 0:S] - r) ** 2).sum(0)) / r, 0, 1) * 255).astype(np.uint8))
    a = np.asarray(im.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def float_hearts(img, lt, cx, cy, n=10, seed=3):
    r = np.random.default_rng(seed)
    for i in range(n):
        ph = (lt * 0.45 + i / n) % 1.0
        x = cx + r.uniform(-330, 330) + 30 * math.sin(lt * 2 + i)
        y = cy + 380 - ph * 900
        put(img, icon("heart", int(r.uniform(34, 70)), PINK_L if i % 2 else PINK), x, y, math.sin(ph * math.pi) * 0.85)


# ---------------------------------------------------------------- scenes  (draw(img, lt, dur, vo)) + cues(dur, vo)
class Scene:
    recs = {}

    def cues(self, dur, vo): return []


class Hook(Scene):
    items = [("ហាងធៀប", "envelope"), ("ហាងព្រីន", "print"), ("អ្នកថតរូប", "camera"), ("អ្នករៀបចំពិធីមង្គលការ", "rings")]

    def times(self, vo):
        return [0.05 + phrase_t("00_hook", p, vo) for p, _ in self.items]

    def draw(self, img, lt, dur, vo):
        t1 = self.times(vo)[0]
        kb = ease((lt - t1 + 0.25) / 0.55)
        console_bg(img, lt, dur, kb)
        put(img, text_sprite("សម្រាប់ម្ចាស់អាជីវកម្ម", 44, GOLD_L, "SemiBold"), W / 2, 360, cl((lt - t1 + .2) / .3))
        for i, (t0, (label, ic)) in enumerate(zip(self.times(vo), self.items)):
            k = eback((lt - t0) / 0.42)
            x0 = -500 if i % 2 == 0 else W + 500
            x = lerp(x0, W / 2 + (-40 if i % 2 == 0 else 40), eout((lt - t0) / 0.38))
            put(img, chip(label, ic, 54, h=128), x, 600 + i * 190, cl((lt - t0) / .12), 0.85 + 0.15 * k,
                rot=(-2.5 if i % 2 == 0 else 2.5) * (1 - eout((lt - t0) / .5)))

    def cues(self, dur, vo):
        c = [(0.0, "riser", -16)]
        for t in self.times(vo):
            c += [(t - 0.12, "swipe", -10), (t + 0.05, "pop", -8)]
        return c


@functools.lru_cache(maxsize=None)
def lockup(size=56):
    lg = logo(int(size * 1.5)); ts = text_sprite("iInvited", size, INK, "Bold", shadow=False)
    w = lg.width + ts.width - size + 70; h = int(size * 2.1)
    box = rrect(w, h, h // 2, WHITE, shadow=24).copy(); m = 48
    box.alpha_composite(lg, (m + 22, m + (h - lg.height) // 2))
    box.alpha_composite(ts, (m + 22 + lg.width + 4 - size // 2, m + (h - ts.height) // 2))
    return box


class Free(Scene):
    def draw(self, img, lt, dur, vo):
        benefit_row(img, lt, 0)
        ks = eout((lt - 0.35) / 0.3); k2 = spring((lt - 0.35) / 1.2, 1.4, 5)
        put(img, rays(470), W / 2, 960, cl((lt - .4) / .4), 1.0, rot=lt * 12)
        put(img, glow(380, GOLD, 0.35), W / 2, 960, cl((lt - .4) / .4))
        put(img, seal(), W / 2, 960, cl((lt - .35) / .1), 2.0 - 1.0 * k2, rot=-8 * (1 - ks))
        put(img, text_sprite("ឥតគិតថ្លៃ", 96, GOLD_L, glow=GOLD), W / 2, 1330, cl((lt - .6) / .3), 0.9 + 0.1 * eback((lt - .6) / .4))
        sparkle_field(img, lt, W / 2, 960, 380, 10, 4)

    def cues(self, dur, vo):
        return [(0.0, "whoosh", -12), (0.33, "stamp", -5), (0.6, "sparkle", -14)]


@functools.lru_cache(maxsize=None)
def seal():
    r = 250; S = r * 2 + 40
    im = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S
    pts = []
    for i in range(48):
        a = i * math.pi / 24; rr = (r if i % 2 == 0 else r * 0.93) * 2
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=(222, 158, 44, 255))
    d.ellipse([c - r * 1.7, c - r * 1.7, c + r * 1.7, c + r * 1.7], fill=GOLD + (255,))
    d.ellipse([c - r * 1.58, c - r * 1.58, c + r * 1.58, c + r * 1.58], outline=(255, 240, 200, 255), width=8)
    im = im.resize((S, S), Image.LANCZOS)
    t1 = text_sprite("$0", 190, (120, 60, 0), "Bold", shadow=False)
    put_local(im, t1, S / 2, S / 2 - 30)
    t2 = text_sprite("FREE", 58, (120, 60, 0), "Bold", shadow=False)
    put_local(im, t2, S / 2, S / 2 + 110)
    return im


def put_local(base, spr, cx, cy):
    base.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


class Deal(Scene):
    CROP = (1052, 905, 1920, 820)            # template row in the partner console screenshot
    BADGE = (1043, 95)                       # "-90%" badge, in crop coordinates
    FOCUS = (0.66, 0.45)                     # Olive Green card (fraction of crop)
    CW = 960

    @functools.lru_cache(maxsize=None)
    def shot(self):
        im = Image.open(D / "assets" / "console_templates.png").convert("RGB")
        x, y, w, h = self.CROP
        return im.crop((x, y, x + w, y + h))

    OLIVE = (977, 0, 1431, 820)             # Olive Green card span in crop coords (x0, y0, x1, y1)

    def draw(self, img, lt, dur, vo):
        benefit_row(img, lt, 2)
        k = eout((lt - .2) / .6)
        st = self.shot()
        z = 1.0 + 0.04 * ease(lt / max(dur, 1))
        vw, vh = st.width / z, st.height / z
        x0, y0 = (st.width - vw) / 2, (st.height - vh) / 2
        view = st.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((self.CW, int(self.CW * st.height / st.width)), Image.BICUBIC)
        card = browser(view, self.CW)
        cyc = lerp(1500, 1000, k)
        put(img, card, W / 2, cyc, cl((lt - .2) / .3))
        ch = view.height
        to_x = lambda x: W / 2 - self.CW / 2 + (x - x0) / vw * self.CW
        to_y = lambda y: cyc - (ch + 54) / 2 + 54 + (y - y0) / vh * ch
        ks = cl((lt - 1.1) / .3)
        if ks > 0:   # spotlight the -90% card
            x1, y1, x2, y2 = to_x(self.OLIVE[0]), to_y(self.OLIVE[1]), to_x(self.OLIVE[2]), to_y(self.OLIVE[3])
            dim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dim)
            dd.rectangle([W / 2 - self.CW / 2, to_y(y0), W / 2 + self.CW / 2, to_y(y0 + vh)], fill=(20, 4, 16, int(150 * ks)))
            dd.rounded_rectangle([x1, y1 + 2, x2, y2 - 2], 18, fill=(0, 0, 0, 0))
            img.alpha_composite(dim)
            ol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ol).rounded_rectangle([x1 - 4, y1 - 2, x2 + 4, y2 + 2], 20, outline=GOLD + (int(255 * ks),), width=7)
            img.alpha_composite(ol)
            bx, by = to_x(self.BADGE[0]), to_y(self.BADGE[1])
            ph = (lt - 1.1) % 1.0
            put(img, ring(), bx, by, (1 - ph) * ks, 0.4 + ph * 0.7)
            kc = eback((lt - 1.4) / .45)
            put(img, price_callout(), (x1 + x2) / 2, to_y(self.OLIVE[3]) + 95, cl((lt - 1.4) / .15), 0.6 + 0.4 * kc)
        kt = spring((lt - 1.0) / 1.0, 1.6, 5)
        put(img, sticker(), 830, 770, cl((lt - 1.0) / .1), 1.6 - 0.6 * kt, rot=12)
        sparkle_field(img, lt, W / 2, 1000, 420, 8, 12)

    def cues(self, dur, vo):
        return [(0.15, "whoosh", -10), (1.0, "stamp", -8), (1.05, "sparkle", -14), (1.1, "swipe", -14), (1.4, "kaching", -10)]


@functools.lru_cache(maxsize=None)
def price_callout():
    old = text_sprite("$99.99", 44, GREY, "SemiBold", shadow=False)
    new = text_sprite("$10.00", 60, PINK, "Bold", shadow=False)
    tag = chip("-90%", None, 32, PINK, WHITE, pad=16, h=60)
    w = old.width + new.width + tag.width - 44 - 60 - 72 + 120; h = 116
    b = rrect(w, h, h // 2, WHITE, shadow=26).copy(); m = 52; x = m + 30
    b.alpha_composite(old, (x - 22, m + (h - old.height) // 2)); ImageDraw.Draw(b).line(
        [x, m + h / 2, x + old.width - 44, m + h / 2], fill=GREY + (255,), width=4)
    x += old.width - 44 + 24
    b.alpha_composite(new, (x - 30, m + (h - new.height) // 2)); x += new.width - 60 + 20
    b.alpha_composite(tag, (x - 36, m + (h - tag.height) // 2))
    return b


@functools.lru_cache(maxsize=None)
def sticker():
    ts = text_sprite("តម្លៃដៃគូ", 48, WHITE, "Bold", shadow=False)
    w, h = ts.width - 48 + 70, 104
    b = rrect(w, h, 22, PINK, shadow=20, outline=WHITE, ow=4).copy()
    put_local(b, ts, b.width / 2, b.height / 2)
    return b


class Custom(Scene):
    tiers = [("រហូតដល់ ៥ ទំព័រ", 0.99), ("រហូតដល់ ៩ ទំព័រ", 9.99), ("មិនកំណត់ទំព័រ", 19.99)]

    def draw(self, img, lt, dur, vo):
        benefit_row(img, lt, 3)
        th = phrase_t("07_custom", "ចាប់ពី", vo)
        for i, (label, price) in enumerate(self.tiers):
            t0 = 0.45 + i * 0.22
            k = eout((lt - t0) / .45)
            y = 790 + i * 205
            hi = i == 0 and lt > th
            pulse = 1 + 0.035 * math.sin((lt - th) * 7) * cl((lt - th) / .3) if hi else 1.0
            put(img, tier_card(label, price, hi), lerp(W + 520, W / 2, k), y, cl((lt - t0) / .2), pulse)
        if lt > th:
            put(img, chip("ចាប់ពី", None, 36, GOLD, INK, pad=24, h=70), 225, 690, cl((lt - th) / .15), eback((lt - th) / .4))
            sparkle_field(img, lt, W / 2, 790, 300, 6, 21)
        put(img, text_sprite("បង់តែម្តង សម្រាប់ធៀបនីមួយៗ", 40, (230, 200, 215), "Medium"), W / 2, 1420, cl((lt - 1.2) / .4))

    def cues(self, dur, vo):
        th = phrase_t("07_custom", "ចាប់ពី", vo)
        return [(0.4 + i * 0.22, "swipe", -12) for i in range(3)] + [(th, "kaching", -8)]


@functools.lru_cache(maxsize=None)
def tier_card(label, price, hi):
    w, h = 860, 170
    b = rrect(w, h, 34, WHITE, shadow=26, outline=PINK if hi else None, ow=6).copy(); m = 52
    if hi:
        g = glow(500, PINK, 0.0)
    put_local(b, text_sprite(label, 46, INK, "SemiBold", shadow=False), m + 40 + text_sprite(label, 46, INK, "SemiBold", shadow=False).width / 2 - 23, m + h / 2)
    ps = text_sprite(f"${price:.2f}", 70, PINK if hi else INK, "Bold", shadow=False)
    put_local(b, ps, m + w - 40 - ps.width / 2 + 35, m + h / 2)
    return b


class RecScene(Scene):
    """Step scene: header + browser card playing recording segments + chips."""
    step = title = ""
    segs = []          # list of Rec kwargs; played back-to-back
    card_w = 760
    card_y = 960
    chips = []         # (label, icon, phrase)
    lid = ""

    def __init__(self):
        self._recs = None

    def recs(self):
        if self._recs is None:
            self._recs = [Rec(**s) for s in self.segs]
        return self._recs

    def seg_at(self, lt):
        t = max(0.0, lt - 0.25)
        for i, r in enumerate(self.recs()):
            d = r.n / FPS
            if t < d or i == len(self.recs()) - 1:
                return i, r, t
            t -= d

    def draw(self, img, lt, dur, vo):
        head(img, lt, self.step, self.title)
        i, r, t = self.seg_at(lt)
        fr = r.get(t)
        k = eout((lt - .1) / .55)
        card = browser(fr, self.card_w)
        # gentle push-in
        sc = 0.96 + 0.04 * ease(lt / max(1, dur))
        put(img, card, W / 2, lerp(1700, self.card_y, k), cl((lt - .1) / .25), sc)
        # cut flash between segments
        if i > 0:
            tcut = 0.25 + sum(x.n / FPS for x in self.recs()[:i])
            f = 1 - cl((lt - tcut) / .18)
            if f > 0:
                put(img, glow(700, WHITE, 0.7 * f), W / 2, self.card_y)
        self.extra(img, lt, dur, vo)
        n = len(self.chips)
        for j, (label, ic, phrase) in enumerate(self.chips):
            t0 = phrase_t(self.lid, phrase, vo) + LEAD * 0
            kk = eback((lt - t0) / .4)
            cols = 2 if n == 4 else n
            row, col = divmod(j, cols)
            x = W / 2 + (col - (cols - 1) / 2) * 400
            y = 1330 + row * 120 - (60 if n > 2 else 0)
            put(img, chip(label, ic, 44, h=100), x, y + (1 - eout((lt - t0) / .3)) * 40, cl((lt - t0) / .12), 0.7 + 0.3 * kk)

    def extra(self, img, lt, dur, vo):
        pass

    def cues(self, dur, vo):
        c = [(0.0, "whoosh", -11)]
        for j, (_, _, phrase) in enumerate(self.chips):
            c.append((phrase_t(self.lid, phrase, vo), "pop", -9))
        acc = 0.25
        for r in self.recs()[:-1]:
            acc += r.n / FPS; c.append((acc, "swipe", -12))
        return c


class Signup(RecScene):
    step, title, lid = "ជំហានទី ១", "ចុះឈ្មោះ ក្នុងប៉ុន្មាននាទី", "08_signup"
    segs = [dict(name="signup.mp4", t0=3.0, t1=22.0, crop=(690, 40, 470, 700), out_w=760, speed=4.2),
            dict(name="signup.mp4", t0=86.5, t1=96.0, crop=(380, 70, 520, 700), out_w=760, speed=3.6)]
    card_w, card_y = 560, 1000
    chips = [("អ៊ីមែល", "mail", "អ៊ីមែល"), ("ទូរស័ព្ទ", "phone", "លេខទូរស័ព្ទ"),
             ("Google", None, "ហ្គូហ្គល"), ("Apple", None, "អាប់ផល")]

    def cues(self, dur, vo):
        return super().cues(dur, vo) + [(0.5, "typing", -16), (1.6, "typing", -16), (2.9, "click", -10)]


class Design(RecScene):
    step, title, lid = "ជំហានទី ២", "រចនាធៀបងាយៗ", "09_design"
    segs = [dict(name="design.mp4", t0=6.0, t1=7.4, crop=(320, 60, 960, 560), out_w=760, speed=1.0),
            dict(name="design.mp4", t0=12.5, t1=33.0, crop=(390, 100, 500, 590), out_w=760, speed=5.0),
            dict(name="design.mp4", t0=35.0, t1=44.0, crop=(330, 30, 640, 760), out_w=760, speed=3.0)]
    card_w, card_y = 640, 1010
    chips = [("អក្សរ", "text", "អក្សរ"), ("រូបថត", "photo", "រូបថត"), ("ពណ៌", "palette", "ពណ៌"), ("តន្ត្រី", "music", "តន្ត្រី")]

    def extra(self, img, lt, dur, vo):
        t0 = phrase_t(self.lid, "មិនចាំបាច់", vo)
        k = spring((lt - t0) / 1.0, 1.6, 5)
        if lt > t0:
            put(img, badge_check("មិនចាំបាច់ចេះរចនា"), W / 2, 560, cl((lt - t0) / .1), 1.5 - 0.5 * k, rot=-4)

    def cues(self, dur, vo):
        return super().cues(dur, vo) + [(phrase_t(self.lid, "មិនចាំបាច់", vo), "stamp", -9)]


@functools.lru_cache(maxsize=None)
def badge_check(text):
    return chip(text, "check", 44, GOLD, INK, icol=(30, 160, 90), h=104)


class Share(RecScene):
    step, title, lid = "ជំហានទី ៣", "ផ្ញើឲ្យអតិថិជន", "10_share"
    segs = [dict(name="share.mp4", t0=13.4, t1=22.0, crop=(370, 0, 540, 560), out_w=760, speed=3.2)]
    card_w, card_y = 800, 1000
    chips = []
    TOAST = 0.25 + (19.6 - 13.4) / 3.2

    def extra(self, img, lt, dur, vo):
        # copied toast ring + Telegram plane flight
        if lt > self.TOAST:
            k = cl((lt - self.TOAST) / 0.5)
            put(img, glow(160, (80, 220, 140), 0.6 * (1 - k)), W / 2 + 100, 1040, 1, 0.6 + k)
        tp = self.TOAST + 0.35
        ph = (lt - tp) / 1.1
        if 0 < ph < 1.2:
            p = eout(ph)
            x = lerp(200, 900, p); y = lerp(1350, 380, p) - 160 * math.sin(p * math.pi)
            for j in range(6):  # trail
                pj = eout(max(0, ph - j * 0.035))
                xj = lerp(200, 900, pj); yj = lerp(1350, 380, pj) - 160 * math.sin(pj * math.pi)
                put(img, glow(26, (90, 180, 255), 0.6), xj, yj, (1 - j / 6) * (1 - cl(ph - .9) * 3))
            put(img, plane_badge(), x, y, 1 - cl((ph - 0.95) / .2), 1.0, rot=10 - 30 * p)
        put(img, chip("Telegram", "plane", 44, WHITE, INK, icol=(40, 160, 230), h=100), W / 2, 1400,
            cl((lt - tp) / .15), 0.7 + 0.3 * eback((lt - tp) / .4))

    def cues(self, dur, vo):
        return [(0.0, "whoosh", -11), (self.TOAST - 0.05, "click", -8), (self.TOAST, "ding", -12),
                (self.TOAST + 0.35, "whoosh", -8), (self.TOAST + 0.4, "pop", -10)]


@functools.lru_cache(maxsize=None)
def plane_badge():
    b = rrect(130, 130, 65, (40, 160, 230), shadow=18).copy()
    put_local(b, icon("plane", 70, WHITE), b.width / 2 - 4, b.height / 2 + 2)
    return b


class Guest(Scene):
    shots = ["@app_templates.jpg", "@app_templates2.png", "02-template-preview"]

    def draw(self, img, lt, dur, vo):
        put(img, text_sprite("ភ្ញៀវបើកមើលបានភ្លាមៗ", 80, WHITE, glow=PINK), W / 2, 300 + (1 - eout(lt / .5)) * 40, cl(lt / .3))
        float_hearts(img, lt, W / 2, 1000)
        k = eout(lt / .6)
        seg = max(0.9, (dur - 0.4) / len(self.shots))
        i = min(len(self.shots) - 1, int(max(0, lt - 0.2) // seg))
        tt = max(0, lt - 0.2) - i * seg
        cur = screen(self.shots[i])
        if i > 0 and tt < 0.3:  # swipe between screens
            prev = screen(self.shots[i - 1]); p = ease(tt / 0.3)
            comp = Image.new("RGB", cur.size)
            off = int(p * cur.width)
            comp.paste(prev, (-off, 0)); comp.paste(cur, (cur.width - off, 0))
            cur = comp
        put(img, glow(420, PINK, 0.4), W / 2, 985, k)
        put(img, phone(cur, 380), W / 2, lerp(1900, 985, k) - 8 * math.sin(lt * 1.5), 1.0, rot=-2 * math.sin(lt * .8))
        # feature strip scrolling left (from the iInvited poster)
        strip = feature_strip()
        off = (lt * 170) % strip.width
        a = cl((lt - .3) / .4)
        for j in (0, 1, 2):
            put(img, strip, -off + j * strip.width + strip.width / 2, 1455, a)
        # notification drop
        kn = eback((lt - 0.5) / .45)
        put(img, notif(), W / 2, lerp(420, 520, eout((lt - .5) / .4)), cl((lt - .5) / .15), 0.9 + 0.1 * kn)

    def cues(self, dur, vo):
        seg = max(0.9, (dur - 0.4) / len(self.shots))
        return ([(0.0, "whoosh", -12), (0.5, "ding", -9), (0.6, "hearts", -16)]
                + [(0.2 + i * seg, "swipe", -12) for i in range(1, len(self.shots))])


GUEST_FEATURES = [("គំរូធៀបបែបខ្មែរ", "heart"), ("ចែករំលែកតាម Telegram", "plane"), ("RSVP ភ្ញៀវ", "users"),
                  ("QR Check-in", "qr"), ("ផែនទីទៅកម្មវិធី", "pin"), ("AI ជួយសរសេរ", "spark")]


@functools.lru_cache(maxsize=None)
def feature_strip():
    chips = [chip(t, ic, 36, h=84) for t, ic in GUEST_FEATURES]
    gap = -40                                    # chip sprites carry ~36px transparent margin each side
    w = sum(c.width for c in chips) + gap * len(chips)
    out = Image.new("RGBA", (w, max(c.height for c in chips)), (0, 0, 0, 0)); x = 0
    for c in chips:
        out.alpha_composite(c, (x, (out.height - c.height) // 2)); x += c.width + gap
    return out


@functools.lru_cache(maxsize=None)
def notif():
    w, h = 720, 120
    b = rrect(w, h, 30, (250, 248, 250), shadow=24).copy(); m = 48
    b.alpha_composite(logo(84), (m + 20, m + 18))
    t1 = text_sprite("iInvited", 34, INK, "Bold", shadow=False)
    t2 = text_sprite("អ្នកទទួលបានធៀបអញ្ជើញថ្មី", 32, (90, 80, 86), "Medium", shadow=False)
    b.alpha_composite(t1, (m + 120 - 17, m + 4))
    b.alpha_composite(t2, (m + 120 - 16, m + 50))
    return b


class CTA(Scene):
    def draw(self, img, lt, dur, vo):
        poster_bg(img, 1.0, 0.8, 1.06 - 0.05 * lt / max(dur, 1))
        k = spring((lt - 0.05) / 1.1, 1.3, 5)
        put(img, rays(560, PINK, 20), W / 2, 420, cl(lt / .4) * 0.8, 1.0, rot=lt * 10)
        put(img, glow(330, PINK, 0.6), W / 2, 420, cl(lt / .3))
        put(img, logo(250), W / 2, 400, cl(lt / .12), 0.3 + 0.7 * k)
        put(img, text_sprite("iInvited", 92, WHITE, glow=PINK), W / 2, 590, cl((lt - .25) / .3))
        put(img, text_sprite("PARTNER PROGRAM", 34, GOLD, "SemiBold"), W / 2, 668, cl((lt - .35) / .3))
        put(img, text_sprite("ក្លាយជាដៃគូ ឥតគិតថ្លៃ", 76, GOLD_L, glow=GOLD), W / 2, 800 + (1 - eout((lt - .45) / .5)) * 30, cl((lt - .45) / .3))
        # pulsing button + tap
        kb = eback((lt - .75) / .45)
        pulse = 1 + 0.04 * math.sin(max(0, lt - 1.2) * 6.5)
        put(img, glow(340, PINK, 0.5 * cl((lt - .8) / .4)), W / 2, 960)
        put(img, cta_button(), W / 2, 960, cl((lt - .75) / .15), (0.6 + 0.4 * kb) * pulse)
        tap = (lt - 1.6) % 2.6
        if lt > 1.6 and tap < 0.6:
            put(img, ring(), W / 2 + 150, 985, 1 - tap / 0.6, 0.5 + tap * 1.6)
        put(img, text_sprite("iinvited.io/km/partners", 44, WHITE, "SemiBold"), W / 2, 1090, cl((lt - 1.0) / .3))
        # contact card
        kc = eout((lt - 1.3) / .5)
        put(img, contact_card(), W / 2, lerp(1420, 1300, kc), cl((lt - 1.3) / .3))
        sparkle_field(img, lt, W / 2, 500, 420, 10, 31)

    def cues(self, dur, vo):
        c = [(0.0, "impact", -5), (0.05, "sparkle", -13), (0.75, "pop", -8), (1.3, "whoosh", -14)]
        t = 1.6
        while t < dur - 0.5:
            c.append((t, "click", -12)); t += 2.6
        return c


@functools.lru_cache(maxsize=None)
def cta_button():
    ts = text_sprite("ចុះឈ្មោះឥតគិតថ្លៃ", 52, WHITE, "Bold", shadow=False)
    w, h = ts.width - 52 + 120, 128
    b = rrect(w, h, h // 2, PINK, shadow=30, grad=(PINK_L, PINK)).copy()
    put_local(b, ts, b.width / 2, b.height / 2)
    return b


@functools.lru_cache(maxsize=None)
def ring():
    S = 200; im = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([20, 20, S * 4 - 20, S * 4 - 20], outline=(255, 255, 255, 230), width=22)
    im = im.resize((S, S), Image.LANCZOS)
    dot = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
    ImageDraw.Draw(dot).ellipse([S * 1.4, S * 1.4, S * 2.6, S * 2.6], fill=(255, 255, 255, 200))
    im.alpha_composite(dot.resize((S, S), Image.LANCZOS))
    return im


@functools.lru_cache(maxsize=None)
def contact_card():
    w, h = 860, 250
    b = rrect(w, h, 36, (255, 255, 255), shadow=30).copy(); m = 60
    rows = [("phone", contact.PHONE_LABEL_KH, contact.PHONE), ("mail", "អ៊ីមែល", contact.EMAIL)]
    for i, (ic, lab, val) in enumerate(rows):
        y = m + 30 + i * 105
        circ = rrect(80, 80, 40, PINK); b.alpha_composite(circ, (m + 34, y))
        b.alpha_composite(icon(ic, 52, WHITE), (m + 48, y + 14))
        tl = text_sprite(lab, 28, GREY, "Medium", shadow=False)
        tv = text_sprite(val, 46, INK, "Bold", shadow=False)
        b.alpha_composite(tl, (m + 140 - 14, y - 16))
        b.alpha_composite(tv, (m + 140 - 23, y + 14))
    return b



# ---------------------------------------------------------------- v2 (premium / one-stop angle)
class Premium(Scene):
    def draw(self, img, lt, dur, vo):
        put(img, text_sprite("សេវាកម្មរបស់អ្នក", 62, WHITE), W / 2, 330 + (1 - eout(lt / .5)) * 30, cl(lt / .3))
        kk = spring((lt - 0.25) / 1.0, 1.6, 5)
        put(img, text_sprite("កាន់តែពិសេស", 104, WHITE, glow=PINK), W / 2, 450, cl((lt - .25) / .12), 1.3 - 0.3 * kk)
        tp = phrase_t("01_premium", "ប្រណិត", vo)
        kp = spring((lt - tp) / 1.0, 1.6, 5)
        put(img, text_sprite("កាន់តែប្រណិត", 112, GOLD, glow=GOLD), W / 2, 650, cl((lt - tp) / .12), 1.3 - 0.3 * kp)
        # premium badge + stars
        kb = eout((lt - .4) / .6)
        put(img, rays(470, GOLD, 18), W / 2, 1080, cl((lt - .4) / .5) * .9, 1.0, rot=lt * 10)
        put(img, glow(360, GOLD, .35), W / 2, 1080, kb)
        put(img, premium_badge(), W / 2, lerp(1320, 1080, kb), cl((lt - .4) / .25), 0.85 + 0.15 * eback((lt - .4) / .5))
        for i in range(5):
            ts = 0.9 + i * 0.16
            k = eback((lt - ts) / .35)
            put(img, star_solid(78), W / 2 + (i - 2) * 96, 1360 - (abs(i - 2) == 0) * 12, cl((lt - ts) / .1), 0.4 + 0.6 * k)
        sparkle_field(img, lt, W / 2, 1050, 380, 10, 41)

    def cues(self, dur, vo):
        tp = phrase_t("01_premium", "ប្រណិត", vo)
        return ([(0.2, "impact", -8), (tp, "whoosh", -12), (tp + 0.05, "pop", -9), (0.4, "sparkle", -14)]
                + [(0.9 + i * 0.16, "tick", -8) for i in range(5)] + [(1.75, "ding", -11)])


@functools.lru_cache(maxsize=None)
def star_solid(s, col=GOLD):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    pts = [(c + (c if i % 2 == 0 else c * .42) * math.cos(-math.pi / 2 + i * math.pi / 5),
            c + (c if i % 2 == 0 else c * .42) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=col + (255,))
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def premium_badge():
    w, h = 640, 300
    b = rrect(w, h, 46, WHITE, shadow=30, grad=((255, 236, 190), GOLD), outline=(255, 248, 225), ow=5).copy()
    put_local(b, text_sprite("PREMIUM", 104, (120, 60, 0), "Bold", shadow=False), b.width / 2, b.height / 2 - 34)
    put_local(b, text_sprite("SERVICE", 46, (150, 90, 20), "SemiBold", shadow=False), b.width / 2, b.height / 2 + 62)
    return b


@functools.lru_cache(maxsize=None)
def gift_parts():
    """(box body, lid) sprites."""
    bw, bh = 460, 340
    body = rrect(bw, bh, 26, PINK, shadow=30, grad=(PINK, PINK_D)).copy(); m = 60
    d = ImageDraw.Draw(body)
    d.rectangle([m + bw / 2 - 34, m, m + bw / 2 + 34, m + bh], fill=GOLD + (255,))
    lw, lh = 520, 110
    lid = rrect(lw, lh, 22, PINK_L, shadow=20, grad=(PINK_L, PINK)).copy(); ml = 40
    d2 = ImageDraw.Draw(lid)
    d2.rectangle([ml + lw / 2 - 38, ml, ml + lw / 2 + 38, ml + lh], fill=GOLD + (255,))
    bow = Image.new("RGBA", (400, 200), (0, 0, 0, 0)); db = ImageDraw.Draw(bow)
    db.ellipse([20, 20, 200, 180], outline=GOLD + (255,), width=34); db.ellipse([200, 20, 380, 180], outline=GOLD + (255,), width=34)
    db.ellipse([165, 60, 235, 140], fill=(222, 158, 44, 255))
    lid2 = Image.new("RGBA", (lid.width, lid.height + 150), (0, 0, 0, 0))
    lid2.alpha_composite(bow.resize((260, 130), Image.LANCZOS), ((lid.width - 260) // 2, 40))
    lid2.alpha_composite(lid, (0, 150))
    return body, lid2


class Gift(Scene):
    def draw(self, img, lt, dur, vo):
        put(img, text_sprite("ជូនធៀបឌីជីថល", 96, WHITE, glow=PINK), W / 2, 320 + (1 - eout(lt / .5)) * 30, cl(lt / .3))
        put(img, chip("ឥតគិតថ្លៃ", "heart", 50, GOLD, INK, icol=PINK, h=110), W / 2, 450, cl((lt - .25) / .15), 0.6 + 0.4 * eback((lt - .25) / .4))
        body, lid = gift_parts()
        to = 0.9                                         # lid pops
        shake = 6 * math.sin(lt * 45) * cl(lt / .3) * (1 - cl((lt - to + .1) / .1)) if lt < to else 0
        ko = eout((lt - to) / .5)
        kp = eout((lt - to - .1) / .8)
        # phone rises out of the box (drawn behind the box front)
        if lt > to:
            put(img, glow(420, GOLD, .5 * ko), W / 2, 1150)
            ph = phone(screen("@app_templates2.png"), 360)
            put(img, ph, W / 2, lerp(1380, 930, kp), cl((lt - to) / .15), 0.7 + 0.3 * kp)
        put(img, body, W / 2 + shake, 1390, 1, 1 - 0.0 * ko)
        put(img, lid, W / 2 + shake + 260 * ko, lerp(1180, 820, ko) + 400 * max(0, ko - 0.5) ** 2, cl(1 - (lt - to - .45) / .3), 1, rot=-35 * ko)
        if lt > to:
            sparkle_field(img, lt, W / 2, 1000, 330, 14, 51)
        tb = phrase_t("02_gift", "អាយអ៊ីនវ៉ៃធីត", vo) - 0.1
        put(img, lockup(52), W / 2, 1500 - 40, cl((lt - tb) / .15), 0.6 + 0.4 * eback((lt - tb) / .45))

    def cues(self, dur, vo):
        tb = phrase_t("02_gift", "អាយអ៊ីនវ៉ៃធីត", vo) - 0.1
        return [(0.0, "whoosh", -12), (0.25, "pop", -9), (0.2, "typing", -20), (0.9, "impact", -9), (0.92, "sparkle", -11),
                (1.0, "whoosh", -12), (tb, "ding", -10)]


class OneStop(Scene):
    """Features in one horizontal row; the row scrolls left so the feature being spoken is centred.
    Then the row zooms out to show all of them together under 'your shop'."""
    items = [("ធៀបក្រដាស", "print", "ធៀបក្រដាស"), ("រូបថត", "camera", "រូបថត"), ("ពិធីការ", "rings", "ពិធីការ"), ("ធៀបឌីជីថល", "phone", "ធៀបឌីជីថល")]
    GAP = 450

    def times(self, vo):
        return [phrase_t("03_onestop", ph, vo) - 0.12 for _, _, ph in self.items]

    def draw(self, img, lt, dur, vo):
        put(img, text_sprite("ONE-STOP SERVICE", 40, GOLD, "SemiBold"), W / 2, 250, cl(lt / .3))
        put(img, text_sprite("គ្រប់យ៉ាង នៅហាងតែមួយ", 84, WHITE, glow=PINK), W / 2, 350 + (1 - eout(lt / .5)) * 30, cl(lt / .3))
        ts = self.times(vo)
        t_all = phrase_t("03_onestop", "គ្រប់យ៉ាង", vo) - 0.1          # zoom out to show the whole row
        # continuous scroll position: eases from item i to i+1 over 0.45 s starting at its spoken time
        pos = 0.0
        for i in range(1, len(ts)):
            pos += eout((lt - ts[i]) / 0.45) if lt > ts[i] else 0.0
        za = ease((lt - t_all) / 0.6)                                   # 0 = carousel, 1 = overview
        n = len(self.items)
        cy = 980
        for i, (label, ic, _) in enumerate(self.items):
            # carousel layout
            d = i - pos
            x_c = W / 2 + d * self.GAP
            act = max(0.0, 1 - abs(d))                                   # 1 when centred
            s_c = 0.78 + 0.27 * act
            a_c = 0.45 + 0.55 * act
            # overview layout (all four in one row, smaller)
            x_o = W / 2 + (i - (n - 1) / 2) * 240
            s_o = 0.52
            x = lerp(x_c, x_o, za); sc = lerp(s_c, s_o, za); al = lerp(a_c, 1.0, za)
            appear = cl((lt - (ts[0] - 0.25)) / 0.3) if i == 0 else cl((lt - 0.0) / 0.4)
            hi = ic == "phone"
            if act > 0.6 and za < 0.5:
                put(img, glow(330, GOLD if hi else PINK, 0.5 * act * (1 - za)), x, cy)
            put(img, feature_card(label, ic, hi), x, cy + (1 - appear) * 80, al * appear, sc)
        # arrow hint + 'your shop' badge in the overview
        if za > 0:
            put(img, rrect(940, 8, 4, GOLD), W / 2, 1150, za)
            put(img, glow(260, PINK, .5 * za), W / 2, 1290)
            put(img, hub(), W / 2, 1290, cl((lt - t_all - .2) / .15), 0.4 + 0.6 * eback((lt - t_all - .2) / .45) * 0.75)
            if lt > t_all + .4:
                sparkle_field(img, lt, W / 2, 1100, 420, 10, 61)

    def cues(self, dur, vo):
        ts = self.times(vo)
        t_all = phrase_t("03_onestop", "គ្រប់យ៉ាង", vo) - 0.1
        c = [(0.0, "whoosh", -12), (ts[0], "pop", -9)]
        for t in ts[1:]:
            c += [(t - 0.05, "swipe", -10), (t + 0.1, "pop", -10)]
        return c + [(t_all, "whoosh_down", -12), (t_all + 0.25, "kaching", -11)]


@functools.lru_cache(maxsize=None)
def feature_card(label, ic, hi):
    w, h = 380, 440
    b = rrect(w, h, 44, WHITE, shadow=30, outline=GOLD if hi else None, ow=7).copy(); m = 60
    circ = rrect(200, 200, 100, PINK, grad=(PINK_L, PINK))
    b.alpha_composite(circ, (m + (w - 200) // 2, m + 60))
    b.alpha_composite(icon(ic, 120, WHITE), (m + (w - 120) // 2, m + 100))
    put_local(b, text_sprite(label, 52, INK, "Bold", shadow=False), m + w / 2, m + 340)
    if hi:
        tag = chip("ថ្មី", None, 30, GOLD, INK, pad=18, h=58)
        put_local(b, tag, m + w - 40, m + 30)
    return b


@functools.lru_cache(maxsize=None)
def hub():
    r = 150; b = rrect(r * 2, r * 2, r, WHITE, shadow=30, outline=GOLD, ow=8).copy(); m = 60
    lg = logo(150); b.alpha_composite(lg, (m + r - 75, m + 38))
    put_local(b, text_sprite("ហាងរបស់អ្នក", 38, INK, "Bold", shadow=False), m + r, m + r + 72)
    return b


class Brand(Scene):
    CROP = (150, 1204, 906, 216)

    def draw(self, img, lt, dur, vo):
        benefit_row(img, lt, 1)
        fr = rec_still("phone-iphone.mp4", 40.0, (0, 0, 1206, 2622))
        k = eout((lt - .2) / .6)
        put(img, glow(380, PINK, .35), 360, 1100, k)
        put(img, phone(fr, 330), lerp(-300, 330, k), 1100, 1.0, rot=-4)
        # magnifier callout
        t0 = 1.0
        kc = eback((lt - t0) / .5)
        if lt > t0:
            ln = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ln).line([330, 1150, lerp(330, 700, eout((lt - t0) / .4)), lerp(1150, 1000, eout((lt - t0) / .4))], fill=GOLD + (220,), width=5)
            img.alpha_composite(ln)
        put(img, brand_callout(), 700, 1000, cl((lt - t0) / .15), 0.5 + 0.5 * kc)
        tl = t0 + 0.6
        put(img, chip("ហាងរបស់អ្នក", "check", 40, GOLD, INK, icol=(30, 160, 90), h=96), 740, 1230, cl((lt - tl) / .12), 0.6 + 0.4 * eback((lt - tl) / .4))

    def cues(self, dur, vo):
        return [(0.1, "whoosh", -11), (1.0, "pop", -8), (1.0, "sparkle", -14), (1.6, "ding", -11)]


@functools.lru_cache(maxsize=None)
def brand_callout():
    crop = rec_still("phone-iphone.mp4", 40.0, Brand.CROP)
    w = 600; h = int(crop.height * w / crop.width)
    b = rrect(w + 24, h + 24, 28, WHITE, shadow=30, outline=PINK, ow=6).copy(); m = 60
    b.alpha_composite(crop.convert("RGBA").resize((w, h), Image.LANCZOS), (m + 12, m + 12))
    return b


class HowTo(Scene):
    """30s cut: fast 3-step montage from the user's screen recordings, switched on the spoken words."""
    lid = "13_howto"
    steps = [("ចុះឈ្មោះ", "ចុះឈ្មោះ", dict(name="signup.mp4", t0=3.0, t1=21.0, crop=(690, 40, 470, 700), out_w=760, speed=7.0), 560),
             ("រចនា", "រចនាធៀប", dict(name="design.mp4", t0=12.5, t1=44.0, crop=(390, 100, 500, 590), out_w=760, speed=11.0), 640),
             ("ផ្ញើ", "ផ្ញើឲ្យអតិថិជន", dict(name="share.mp4", t0=13.4, t1=22.0, crop=(370, 0, 540, 560), out_w=760, speed=3.4), 780)]

    def __init__(self):
        self._recs = None

    def draw(self, img, lt, dur, vo):
        if self._recs is None:
            self._recs = [Rec(**st[2]) for st in self.steps]
        put(img, text_sprite("ងាយៗ ៣ ជំហាន", 84, WHITE, glow=PINK), W / 2, 300 + (1 - eout(lt / .5)) * 30, cl(lt / .3))
        ts = [max(0.0, phrase_t(self.lid, st[1], vo) - 0.15) for st in self.steps]
        cur = max([i for i, t in enumerate(ts) if lt >= t] or [0])
        # step chips row
        for i, (label, _, _, _) in enumerate(self.steps):
            on = i == cur
            spr = chip(f"{'១២៣'[i]}  {label}", None, 38, PINK if on else WHITE, WHITE if on else INK, pad=26, h=82)
            put(img, spr, W / 2 + (i - 1) * 300, 430, cl((lt - i * .08) / .2), 1.08 if on else 0.92)
        r = self._recs[cur]; t_in = lt - ts[cur]
        fr = r.get(t_in)
        k = eout(t_in / .35) if cur > 0 else eout((lt - .1) / .45)
        card = browser(fr, self.steps[cur][3])
        put(img, card, W / 2 + (1 - k) * 700 * (1 if cur > 0 else 0), lerp(1700, 1000, k) if cur == 0 else 1000, cl(k * 3), 0.97 + 0.03 * ease(t_in / 2))
        if cur > 0 and t_in < .2:
            put(img, glow(700, WHITE, 0.6 * (1 - t_in / .2)), W / 2, 1000)

    def cues(self, dur, vo):
        ts = [max(0.0, phrase_t(self.lid, st[1], vo) - 0.15) for st in self.steps]
        return [(0.0, "whoosh", -11), (0.3, "typing", -17)] + [(t, "swipe", -10) for t in ts[1:]] + [(t + .05, "click", -9) for t in ts]


SCENES = {"00_hook": Hook(), "01_premium": Premium(), "02_gift": Gift(), "03_onestop": OneStop(), "04_free": Free(),
          "05_brand": Brand(), "06_deal": Deal(), "07_custom": Custom(), "08_signup": Signup(), "09_design": Design(),
          "10_share": Share(), "11_guest": Guest(), "12_cta": CTA(), "12_cta30": CTA(), "13_howto": HowTo()}
TRANS = ["zoom", "slide", "zoom", "flash", "fade", "fade", "fade", "flash", "slide", "slide", "zoom", "flash"]


# ---------------------------------------------------------------- transitions
def _blur(im, r):
    if r < 0.5: return im
    s = max(1, int(r))
    small = im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
    return small.resize((W, H), Image.BILINEAR)


def _zoomed(im, z):
    if abs(z - 1) < 1e-3: return im
    w, h = int(W * z), int(H * z)
    big = im.resize((w, h), Image.BILINEAR)
    if z > 1:
        x, y = (w - W) // 2, (h - H) // 2
        return big.crop((x, y, x + W, y + H))
    out = background(0).convert("RGB"); out.paste(big, ((W - w) // 2, (H - h) // 2)); return out


def _vblur(im, amt):
    """Vertical motion blur by averaging shifted copies."""
    if amt < 2: return im
    a = np.asarray(im, np.float32); acc = np.zeros_like(a); n = 6
    for i in range(n):
        acc += np.roll(a, int((i - n / 2) * amt / n), axis=0)
    return Image.fromarray((acc / n).astype(np.uint8))


BEN_IDS = {"04_free", "05_brand", "06_deal", "07_custom"}


def trans_kind(b):
    """Transition into scene b. 'fade' only between benefit scenes (the shared row stays put); else slide."""
    k = TRANS[(b - 1) % len(TRANS)]
    if k == "fade" and not (LINES[b - 1]["id"] in BEN_IDS and LINES[b]["id"] in BEN_IDS):
        k = "slide"
    return k


def transition(kind, A, B, k):
    """k: 0..1 across the transition window. A, B RGB images."""
    if kind == "zoom":
        if k < 0.5:
            p = k / 0.5
            return _blur(_zoomed(A, 1 + 0.35 * p ** 2), 24 * p)
        p = (k - 0.5) / 0.5
        return _blur(_zoomed(B, 0.82 + 0.18 * eout(p) if p < 1 else 1), 24 * (1 - p))
    if kind == "slide":
        p = ease(k)
        off = int(p * H)
        out = Image.new("RGB", (W, H))
        out.paste(A, (0, -off)); out.paste(B, (0, H - off))
        return _vblur(out, 160 * math.sin(p * math.pi))
    if kind == "fade":
        return Image.blend(A, B, ease(k))
    # flash
    base = A if k < 0.5 else B
    f = 1 - abs(k - 0.5) * 2
    return Image.blend(base, Image.new("RGB", (W, H), (255, 230, 240)), 0.85 * f ** 1.5)


# ---------------------------------------------------------------- build
def load_vo():
    clips = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32")
            w = w.mean(1) if w.ndim > 1 else w
            clips.append((trim(w, sr), sr))
        else:
            clips.append((None, 48000))
    return clips


def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 8, len(e)) * hop] if len(on) else w


def active_db(w):
    n = 320; fr = w[: len(w) // n * n].reshape(-1, n); rms = np.sqrt((fr ** 2).mean(1))
    return 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9)


def timeline(clips):
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else 4.0
        vo_start = t + (LEAD if i == 0 else 0.12)
        d = (vo_start - t) + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vo_start=vo_start - t, vo=vo))
        t += d
    return tl, t


def render_frame(si, gt, tl):
    seg = tl[si]; lid = LINES[si]["id"]
    lt = gt - seg["start"]
    img = background(gt)
    sc = SCENES[lid]
    sc.draw(img, max(0.0, lt), seg["dur"], seg["vo"]) if lid not in ("00_hook",) else sc.draw(img, max(0.0, lt), seg["dur"], seg["vo"])
    # captions
    vlt = lt - seg["vo_start"]
    chunks = caption_chunks(LINES[si]["vo"])
    lens = np.array([len(c.replace(" ", "")) for c in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * seg["vo"]])
    if -0.1 < vlt < seg["vo"] + 0.25:
        j = int(np.clip(np.searchsorted(bounds, max(0, vlt), side="right") - 1, 0, len(chunks) - 1))
        tj = vlt - bounds[j]
        put(img, caption_sprite(chunks[j]), W / 2, CAP_Y + (1 - eout(tj / .18)) * 14, cl((vlt + 0.1) / .12), 0.94 + 0.06 * eback(tj / .25))
    return img


def frame_at(gt, tl):
    si = max(i for i, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = render_frame(si, gt, tl).convert("RGB")
    # transition windows around boundaries
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - XF / 2 <= gt < bt + XF / 2:
            k = (gt - (bt - XF / 2)) / XF
            A = render_frame(b - 1, gt, tl).convert("RGB") if si == b else img
            B = img if si == b else render_frame(b, gt, tl).convert("RGB")
            img = transition(trans_kind(b), A, B, k)
    return img


def scene_cues(tl):
    cues = []
    for i, seg in enumerate(tl):
        lid = LINES[i]["id"]
        for t, n, g in SCENES[lid].cues(seg["dur"], seg["vo"]):
            # cues phrased against VO time get the VO offset (phrase-based ones); others are scene time
            cues.append((seg["start"] + t, n, g))
        if i > 0:
            kind = trans_kind(i)
            cues.append((seg["start"] - XF / 2, {"zoom": "whoosh", "slide": "swipe", "flash": "whoosh_down", "fade": "swipe"}[kind], -13))
    return cues


def main():
    clips = load_vo()
    tl, total = timeline(clips)
    # phrase-based timings are relative to VO start: shift via a wrapper
    for i, seg in enumerate(tl):
        pass
    print(f"total {total:.2f}s")
    if os.environ.get("STILLS") == "1":
        out = D / "out" / "stills"; out.mkdir(parents=True, exist_ok=True)
        for i, seg in enumerate(tl):
            for pct in (0.35, 0.8):
                gt = seg["start"] + seg["dur"] * pct
                Image.fromarray(post(frame_at(gt, tl), 0)).save(out / f"{LINES[i]['id']}_{int(pct*100)}.jpg", quality=88)
        print("stills ->", out); return
    if any(c[0] is None for c in clips):
        raise SystemExit(f"missing VO in {VO_DIR}")
    OUT = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "iInvited_Partner_9x16_KH.mp4")
    tmp = D / "out"; tmp.mkdir(exist_ok=True)
    SR = 48000
    # ---- VO bus (level-matched lines → mastered)
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), seg in zip(clips, tl):
        if sr != SR:
            import librosa
            w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        w = w * 10 ** ((-20 - active_db(w)) / 20)
        a = int((seg["start"] + seg["vo_start"]) * SR)
        vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    # ---- SFX bus
    bus = sfx.render_bus(scene_cues(tl), total)
    bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-7 / 20)
    n = min(len(vom), len(bus))
    mix = vom[:n] + bus[:n]
    sf.write(tmp / "mix.wav", mix, SR)
    sf.write(tmp / "sfx.wav", bus, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    # ---- video
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", str(tmp / "master.wav"), "-map", "0:v", "-map", "1:a",
                            "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT],
                           stdin=subprocess.PIPE)
    nfr = int(round(total * FPS))
    for f in range(nfr):
        enc.stdin.write(post(frame_at(f / FPS, tl), f).tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{nfr}", flush=True)
    enc.stdin.close(); enc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
