"""iInvited PARTNER ad (custom designs from $0.99 -> partner portal Studio -> private + shop brand -> remote "Use for a client" -> copy).
Motion style 3 `cinematic`, Dara voice, NO captions. Real partner-console footage (DEV/QA partner account, made-up shop
"Sokha Print House" with our own made-up logo assets/sokha_logo.png) in a glossy laptop; the client's Connect in a phone.
Scenes only; render_portal.py wires them into render_lib and renders.
"""
import functools, json, os, pathlib, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "iinvited_app"), str(ROOT / "cinematic")]
import render_app as A  # noqa: E402  (render_lib R)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402

R = A.R
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
W, H, HORIZ, FPS = A.W, A.H, A.HORIZ, A.FPS
contact = A.contact

REC = pathlib.Path(os.environ.get("PORTAL_REC", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/portal"))
CACHE = D / "out" / "clips"
LOGO = D / "assets" / "sokha_logo.png"      # made-up partner shop logo (our own art)
SHOP = "Sokha Print House"
SIGNUP = None                               # partner sign-up URL: shown only once e-invitation confirms the production one
TIERS = [("5 pages", "$0.99"), ("9 pages", "$9.99"), ("No limit", "$19.99")]   # paid per client use; building is free

# key -> (file, t0, t1 or None = to the end, speed, kind)   kind: "web" (1920x1080 console) | "app" (iPhone)
CLIPS = {   # cut points picked from 1-fps contact sheets of the 2026-12-13 recordings
    "profile": ("q00_profile_logo.mp4", 1.0, 12.4, 1.6, "web"),        # Profile -> Your shop: SP logo + "Sokha Print House"
    "dialog": ("q01_new_design.mp4", 9.0, 23.0, 3.0, "web"),           # "Start a new design": Free to build, 3 types
    "studio": ("q01_new_design.mp4", 27.0, 48.5, 3.2, "web"),
    "mine2": ("r02_my_designs_new.mp4", 0.5, 8.1, 3.0, "web"),
    "mine3": ("r03_my_designs_grid.mp4", 0.0, 7.5, 1.6, "web"),       # My designs grid with the new designs (line 02)        # My designs with the new designs, slow scroll
    "popup2": ("r02_my_designs_new.mp4", 10.4, 14.8, 1.3, "web"),      # "Start a new design" popup over the new designs          # Studio: names -> Dara & Lina, peacock art placed
    "mine": ("q02_my_designs.mp4", 0.5, 6.5, 1.5, "web"),              # My designs grid: price + "Use for a client"
    "endpage": ("q02_my_designs.mp4", 21.5, 30.5, 1.0, "web"),         # preview end page: Made with iInvited · Designed by
    "link": ("q03_client_link.mp4", 3.5, 18.5, 2.4, "web"),            # Add New Client -> Client added + share link (QR blurred)
    "connect": ("q04_phone_connect.mp4", 3.5, 11.5, 1.3, "app"),       # "Connect to Sokha Print House" -> You're connected
    "assign": ("q05_use_for_client.mp4", 3.0, 18.9, 2.6, "web"),     # Use for a client -> pick Dara & Lina -> Create project
    "copymenu": ("q06_copy.mp4", 5.6, 7.05, 1.3, "web"),             # card menu -> Copy (zoomed in: the other test projects stay out)
    "copy": ("q06_copy.mp4", 8.4, 24.3, 6.0, "web"),                 # Copy dialog -> Vibol & Sreymom -> Create project                 # project ... -> Copy -> Vibol & Sreymom -> Create project
}
WEB_CROP = 0.918                            # the recordings end in a grey strip below the page: keep the top 91.8 %
NAME_BOX = (0.88, 0.0, 1.0, 0.05)          # top-right staff name "QA Test Partner" (every console page)
# key -> [(from source s, boxes, only when a QR is on screen)]   boxes = fractions of the cropped page
BLUR = {
    "link": [(12.4, [(0.345, 0.42, 0.458, 0.65), (0.468, 0.52, 0.615, 0.59)], True)],          # join QR + join URL
    "copymenu": [(0.0, [(0.368, 0.08, 0.56, 0.7)], False)],      # the next test project card ("Tour Test Wedding" art)
    "studio": [(34.8, [(0.035, 0.2, 0.205, 1.0)], False)],    # whole Upload panel: dev-library people photos          # from the dev library
}
WEB_W, APP_W = 1920, 620                    # cached frame widths

if HORIZ:
    LX, LY, LW = 600, 540, 900              # laptop centre + screen width
    PH = (930, 600); PW = 220               # client phone (over the laptop's right edge)
    TX = 1470; Y_SM = 300; Y_BIG = 420; Y_L = 540
else:
    LX, LY, LW = 540, 800, 960
    PH = (780, 980); PW = 330
    TX = 540; Y_SM = 330; Y_BIG = 1420; Y_L = 1530
PINK_TXT = (255, 90, 160)

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["ហាងការ", "ហាងបោះពុម្ព", "ផ្ទាល់ខ្លួន", "កៅសិបប្រាំបួនសេន"],
    "01": ["ផតថលដៃគូ", "រចនាម៉ូដថ្មីៗ", "ស្ទូឌីយោ"],
    "02": ["ឯកជន", "អតិថិជនរបស់អ្នក", "ឈ្មោះហាង"],
    "03": ["ផ្ញើតំណភ្ជាប់", "ផ្ជាប់ម៉ូដធៀប", "ទូរស័ព្ទ", "មិនបាច់មកហាង"],
    "04": ["ចម្លង", "ភ្លាមៗ"],
    "05": ["ឥតគិតថ្លៃ", "រចនាម៉ូដក៏ឥតគិតថ្លៃ", "បង់តែពេលប្រើ", "កំណត់តម្លៃ", "ចុះឈ្មោះ", "ទូរស័ព្ទ"],
}


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


# ---------------------------------------------------------------- footage
def ensure_clips():
    for k, (f, t0, t1, sp, kind) in CLIPS.items():
        d = CACHE / k
        if d.exists() and any(d.iterdir()): continue
        src = REC / f
        if not src.exists(): print("footage not recorded yet:", src); continue
        d.mkdir(parents=True, exist_ok=True)
        cut = ["-ss", f"{t0}"] + (["-t", f"{t1 - t0}"] if t1 else [])
        vf = f"setpts=PTS/{sp},fps={FPS}," + (f"crop=iw:trunc(ih*{WEB_CROP}/2)*2:0:0,scale={WEB_W}:-2" if kind == "web"
                                               else f"scale={APP_W}:-2") + ":flags=lanczos"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", str(src), "-vf", vf, "-q:v", "3", str(d / "%04d.jpg")], check=True)
        rules = BLUR.get(k, []) + ([(0.0, [NAME_BOX], False)] if kind == "web" else [])
        for n, f in enumerate(sorted(d.glob("*.jpg")) if rules else []):
            ts = t0 + n / FPS * sp; im = Image.open(f).convert("RGB")
            for start, boxes, need_qr in rules:
                if ts < start: continue
                if need_qr:                                    # QR = many dark modules; the add-client form has almost none
                    q = boxes[0]; qb = np.asarray(im.crop((int(q[0] * im.width), int(q[1] * im.height), int(q[2] * im.width),
                                                           int(q[3] * im.height))).convert("L"), np.float32)
                    if (qb < 60).mean() < 0.1: continue
                for x0, y0, x1, y1 in boxes:
                    bx = (int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))
                    im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(14)), bx[:2])
            im.save(f, quality=92)


@functools.lru_cache(maxsize=None)
def nframes(k): return len(list((CACHE / k).glob("*.jpg")))


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    n = nframes(k)
    if n == 0:                                            # footage not recorded yet: dark placeholder screen
        web = CLIPS[k][4] == "web"
        im = Image.new("RGB", (WEB_W, 720) if web else (APP_W, int(APP_W * 2622 / 1206)), (36, 30, 40))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 220, im.height), fill=(28, 22, 32)) if web else None
        dr.text((im.width // 2 - 40, im.height // 2), k.upper(), fill=(200, 200, 200))
        return im
    return Image.open(CACHE / k / f"{int(max(0, min(n - 1, i))) + 1:04d}.jpg").convert("RGB")


# ---------------------------------------------------------------- devices
@functools.lru_cache(maxsize=4)
def _laptop_parts(iw, ih):
    b = max(10, int(iw * 0.022)); r = int(iw * 0.025); fw, fh = iw + 2 * b, ih + 2 * b + int(iw * 0.01)
    base_h = int(iw * 0.045); ow = int(fw * 1.16)
    out = Image.new("RGBA", (ow, fh + base_h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    x0 = (ow - fw) // 2
    d.rounded_rectangle((x0, 0, x0 + fw - 1, fh - 1), r, fill=(14, 12, 16, 255))
    g = np.linspace(0, 1, fw)[None, :] * np.ones((fh, 1))
    col = np.array(CHAMPAGNE, float) * (1 - g[..., None]) + np.array(PINK_GLOW, float) * g[..., None]
    rim = Image.new("L", (fw, fh), 0); ImageDraw.Draw(rim).rounded_rectangle((0, 0, fw - 1, fh - 1), r, outline=200, width=3)
    out.alpha_composite(Image.fromarray(np.concatenate([col, np.asarray(rim)[..., None]], 2).astype(np.uint8), "RGBA"), (x0, 0))
    # deck: a thin metal slab wider than the lid, with a finger notch
    deck = Image.new("RGBA", (ow, base_h), (0, 0, 0, 0)); dd = ImageDraw.Draw(deck)
    dd.rounded_rectangle((0, 0, ow - 1, base_h - 1), base_h // 2, fill=(70, 62, 70, 255))
    gl = np.linspace(1.25, 0.55, base_h)[:, None, None]
    arr = np.asarray(deck).astype(float); arr[..., :3] = np.clip(arr[..., :3] * gl + np.array(CHAMPAGNE) * 0.25 * (gl - 0.5), 0, 255)
    deck = Image.fromarray(arr.astype(np.uint8), "RGBA"); dd = ImageDraw.Draw(deck)
    dd.rounded_rectangle((ow // 2 - iw * 0.08, 0, ow // 2 + iw * 0.08, base_h * 0.35), 6, fill=(40, 34, 40, 255))
    out.alpha_composite(deck, (0, fh))
    return out, x0 + b, b


def laptop(screen, iw, sheen=0.0):
    ih = int(iw * screen.height / screen.width)
    body, sx, sy = _laptop_parts(iw, ih); out = body.copy()
    out.alpha_composite(screen.convert("RGB").resize((iw, ih), Image.LANCZOS).convert("RGBA"), (sx, sy))
    gl = Image.new("RGBA", (iw, ih), (0, 0, 0, 0)); x = -iw + 2.4 * iw * sheen
    ImageDraw.Draw(gl).polygon([(x, 0), (x + iw * .25, 0), (x + iw * .25 - ih * .6, ih), (x - ih * .6, ih)], fill=(255, 255, 255, 22))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(iw * 0.02)), (sx, sy))
    return out


def zoom_crop(im, z, fx, fy):
    """Crop the screen to 1/z of its size around (fx, fy) fractions (z = 1 -> whole screen)."""
    if z <= 1.001: return im
    w, h = im.width / z, im.height / z
    x0 = min(max(0, fx * im.width - w / 2), im.width - w); y0 = min(max(0, fy * im.height - h / 2), im.height - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize(im.size, Image.LANCZOS)


def active(segs, lt):
    key, st = segs[0][:2]; extra = segs[0][2:]
    for s in segs:
        if lt >= s[1]: key, st, extra = s[0], s[1], s[2:]
    return key, st, (extra[0] if extra else None)


def laptop_at(img, lt, segs, k_in=1.0, yaw=0.0, x=None, y=None, w=None):
    """segs: [(clip key, local start[, zoom=(z, fx, fy, t_zoom_start)])]; the last one started plays."""
    key, st, zm = active(segs, lt)
    scr = clip_frame(key, (lt - st) * FPS)
    if zm:
        z, fx, fy, tz = zm; k = ease_io(seg(lt, tz, tz + 0.9))
        scr = zoom_crop(scr, 1 + (z - 1) * k, 0.5 + (fx - 0.5) * k, 0.5 + (fy - 0.5) * k)
    spr = laptop(scr, w or LW, (lt * 0.15) % 1.6)
    if yaw: spr = C.tilt(spr, yaw)
    full = C.with_reflection(spr, 4, 0.16, 0.14)
    put(img, full, x or LX, (y or LY) + (full.height - spr.height) / 2 + (1 - k_in) * 80, 1.0, k_in)


def phone_at(img, lt, key, st, k_in=1.0, x=None, y=None, w=None):
    spr = C.phone(clip_frame(key, (lt - st) * FPS), w or PW, (lt * 0.18) % 1.6)
    full = C.with_reflection(spr, 8, 0.2, 0.16)
    put(img, full, x or PH[0], (y or PH[1]) + (full.height - spr.height) / 2 + (1 - k_in) * 90, 1.0, k_in)


@functools.lru_cache(maxsize=8)
def logo_badge(size):
    return Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- helpers
def stitle(img, lt, t0, txt, y, size=34, x=None, col=CHAMPAGNE, tracking=0.3, dur=0.9, out_t=None):
    k = ease_io(seg(lt, t0, t0 + dur))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    if k > 0: blur_in(img, title(txt, size, col, "Regular", tracking), x or TX, y, k)


def big(img, lt, t0, txt, y, size=96, x=None, col=WARM_WHITE, glow=1.2, gcol=PINK_GLOW, out_t=None):
    k = ease_io(seg(lt, t0, t0 + 1.0))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    if k > 0: blur_in(img, title(txt, size, col, "SemiBold", 0.02, glow, gcol), x or TX, y, k, 22, 20)


def lead_in(img, lt, col=(150, 20, 80), s=0.5, cx=None, cy=None, r=None):
    k = ease_slow(seg(lt, 0.0, 1.2))
    return C.glow_spot(img, cx or LX, cy or LY, r or LW * 0.8, col, s * k), k


def word_list(img, lt, items, y0, size=None):
    for i, (txt, t0) in enumerate(items):
        if HORIZ: x, y = TX, y0 + i * 64
        else: x, y = 540 + (i % 2 * 2 - 1) * 240 if len(items) > 1 else 540, y0 + (i // 2) * 60
        stitle(img, lt, t0, txt, y, size or 28, x=x)


def tier_card(w, h, label, price, hi=False):
    S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 22 * S, fill=(40, 16, 30, 215) if hi else (24, 18, 26, 200),
                        outline=GOLD + (255,) if hi else CHAMPAGNE + (110,), width=3 * S)
    im = im.resize((w, h), Image.LANCZOS)
    p = title(price, int(h * 0.34), WARM_WHITE if not hi else (255, 236, 200), "SemiBold", 0.02)
    l = title(label.upper(), int(h * 0.15), CHAMPAGNE, "Regular", 0.25)
    im.alpha_composite(p, ((w - p.width) // 2, int(h * 0.18)))
    im.alpha_composite(l, ((w - l.width) // 2, int(h * 0.64)))
    return im


THUMBS = sorted((D / "assets" / "thumbs").glob("t*.png"))   # 25 template cards from the user's screenshots (prices cropped)
PIC7 = D / "assets" / "poster.png"                            # user's image #7: iInvited Khmer-wedding poster, beside the contact info


@functools.lru_cache(maxsize=8)
def _strip(h, start, gap=None):
    """One long row of rounded template cards (height h), starting at card `start`; cached."""
    gap = gap or int(h * 0.09); cards = []
    for f in THUMBS[start:] + THUMBS[:start]:
        im = Image.open(f).convert("RGB"); w = int(h * im.width / im.height)
        im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), int(h * 0.06) * 2, fill=255)
        im.putalpha(m.resize((w, h), Image.LANCZOS)); cards.append(im)
    out = Image.new("RGBA", (sum(c.width for c in cards) + gap * len(cards), h), (0, 0, 0, 0)); x = 0
    for c in cards: out.alpha_composite(c, (x, 0)); x += c.width + gap
    return out


@functools.lru_cache(maxsize=4)
def poster_card(w):
    return C.photo_card(Image.open(PIC7).convert("RGB"), w, radius=max(10, w // 30))


def marquee(img, lt, cy, h, speed, start=0, alpha=1.0):
    """A row of template cards drifting sideways (speed px/s; negative = to the left)."""
    if alpha <= 0.01 or not THUMBS: return
    st = _strip(h, start % len(THUMBS)); x = -((lt * abs(speed)) % st.width)
    if speed > 0: x = -st.width - x
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); y = int(cy - h / 2)
    while x < img.width:
        lay.alpha_composite(st, (int(x), y)) if x >= 0 else lay.alpha_composite(st.crop((int(-x), 0, st.width, h)), (0, y))
        x += st.width
    if alpha < 1: lay.putalpha(Image.eval(lay.getchannel("A"), lambda v: int(v * alpha)))
    img.alpha_composite(lay)


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    tp = pt(c, lid, "កៅសិបប្រាំបួនសេន")
    k = ease_slow(seg(lt, 0.0, 1.2))
    img = C.glow_spot(img, W / 2, H * (0.42 if HORIZ else 0.40), 700, (150, 20, 80), 0.5 * k)
    if HORIZ:
        stitle(img, lt, pt(c, lid, "ហាងការ"), "WEDDING SHOPS", 250, 32, x=W / 2 - 260, out_t=None)
        stitle(img, lt, pt(c, lid, "ហាងបោះពុម្ព"), "PRINT SHOPS", 250, 32, x=W / 2 + 260)
        big(img, lt, pt(c, lid, "ផ្ទាល់ខ្លួន"), "Your own designs", 360, 92, x=W / 2, out_t=tp - 0.2)
        big(img, lt, tp, "from $0.99", 360, 120, x=W / 2, col=(255, 236, 200), gcol=GOLD, glow=1.5)
        cy, cw, ch, gap = 640, 330, 190, 380
    else:
        stitle(img, lt, pt(c, lid, "ហាងការ"), "WEDDING SHOPS", 380, 34, x=540)
        stitle(img, lt, pt(c, lid, "ហាងបោះពុម្ព"), "PRINT SHOPS", 440, 34, x=540)
        big(img, lt, pt(c, lid, "ផ្ទាល់ខ្លួន"), "Your own designs", 640, 88, x=540, out_t=tp - 0.2)
        big(img, lt, tp, "from $0.99", 640, 124, x=540, col=(255, 236, 200), gcol=GOLD, glow=1.5)
        cy, cw, ch, gap = 1000, 300, 180, 0
    for i, (lab, pr) in enumerate(TIERS):
        kk = ease_slow(seg(lt, tp - 1.3 + i * 0.3, tp - 0.5 + i * 0.3))     # all three in by the time "99 cents" lands
        if kk <= 0: continue
        card = tier_card(cw, ch, lab, pr, i == 0)
        if HORIZ: x, y = W / 2 + (i - 1) * gap, cy
        else: x, y = 540, cy + i * (ch + 40)
        put(img, card, x, y + (1 - kk) * 40, 1.0, kk)
    stitle(img, lt, tp + 0.2, "BUILD FREE  ·  PAY PER CLIENT", 820 if HORIZ else 1640, 26, x=W / 2)
    img = C.sparks(img, lt, tp, W / 2, 360 if HORIZ else 640, 26, 1.8, seed=4, spread=0.7)
    return img


def s_portal(img, lt, c):
    lid = "01"
    img, k = lead_in(img, lt, (120, 30, 110), 0.5)
    ts = pt(c, lid, "ស្ទូឌីយោ")
    tn = pt(c, lid, "រចនាម៉ូដថ្មីៗ")
    kw = ease_slow(seg(lt, 0.0, 0.9)) * (1 - 0.6 * ease_io(seg(lt, tn - 0.3, tn + 0.4)))   # template wall, dims at the popup
    if HORIZ:
        marquee(img, lt, 330, 300, -70, 0, 0.5 * kw); marquee(img, lt, 760, 300, 60, 12, 0.5 * kw)
        shade = Image.new("RGBA", img.size, (0, 0, 0, 0))            # dark pool behind the right-hand titles
        ImageDraw.Draw(shade).ellipse((TX - 430, Y_SM - 170, TX + 430, Y_L + 170), fill=(12, 4, 10, int(200 * kw)))
        img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60)))
    else:
        marquee(img, lt, 400, 210, -60, 0, 0.8 * kw); marquee(img, lt, 1180, 250, 55, 12, 0.8 * kw)
    laptop_at(img, lt, [("mine2", 0), ("popup2", tn - 0.4, (1.6, 0.5, 0.58, tn)),
                        ("studio", ts - 0.6, (1.35, 0.42, 0.5, ts))], k, 5 * (1 - k))
    stitle(img, lt, 0.2, "YOUR PARTNER PORTAL", Y_SM if HORIZ else 220)
    big(img, lt, tn, "Build free", Y_BIG, 96 if HORIZ else 92, out_t=ts - 0.2)
    big(img, lt, ts, "Pro Studio", Y_BIG, 96 if HORIZ else 92, gcol=GOLD)
    stitle(img, lt, ts + 0.3, "SAME TOOLS AS THE iINVITED TEAM", Y_L, 24 if HORIZ else 28, tracking=0.2)
    return img


def s_private(img, lt, c):
    lid = "02"
    img, k = lead_in(img, lt, (40, 90, 120), 0.45)
    th = pt(c, lid, "ឈ្មោះហាង")
    laptop_at(img, lt, [("mine3", 0, (1.3, 0.55, 0.45, 0.3)), ("endpage", th - 0.8, (2.2, 0.5, 0.5, th - 0.5))], k)
    stitle(img, lt, 0.2, "PRIVATE  ·  YOUR CLIENTS ONLY", Y_SM if HORIZ else 220, 26 if HORIZ else 30)
    big(img, lt, pt(c, lid, "ឯកជន"), "Private", Y_BIG, 104, gcol=(120, 180, 255), out_t=th - 0.2)
    big(img, lt, th, "Your brand", Y_BIG, 96, gcol=GOLD)
    kk = ease_slow(seg(lt, th + 0.2, th + 1.1))
    if kk > 0:
        lg = logo_badge(120 if HORIZ else 130)
        if HORIZ:
            put(img, lg, TX - 150, Y_L + 40, 1.0, kk)
            stitle(img, lt, th + 0.4, "DESIGNED BY", Y_L + 10, 22, x=TX + 70, tracking=0.25)
            stitle(img, lt, th + 0.5, SHOP, Y_L + 55, 30, x=TX + 70, col=WARM_WHITE, tracking=0.05)
        else:
            put(img, lg, 300, Y_L + 60, 1.0, kk)
            stitle(img, lt, th + 0.4, "DESIGNED BY", Y_L + 30, 26, x=620, tracking=0.25)
            stitle(img, lt, th + 0.5, SHOP, Y_L + 80, 36, x=620, col=WARM_WHITE, tracking=0.05)
        img = C.sparks(img, lt, th + 0.2, TX - 150 if HORIZ else 300, Y_L + (40 if HORIZ else 60), 18, 1.4, seed=9, spread=0.5)
    return img


def s_remote(img, lt, c):
    lid = "03"
    img, k = lead_in(img, lt, (150, 40, 90), 0.5)
    tl_, ta, tph, tn = (pt(c, lid, p) for p in ("ផ្ញើតំណភ្ជាប់", "ផ្ជាប់ម៉ូដធៀប", "ទូរស័ព្ទ", "មិនបាច់មកហាង"))
    laptop_at(img, lt, [("link", 0, (1.6, 0.5, 0.5, 0.6)), ("assign", ta - 0.3, (1.8, 0.5, 0.56, ta))], k)
    kp = ease_slow(seg(lt, tph - 0.5, tph + 0.4)) * (1 - ease_io(seg(lt, tn + 0.8, tn + 1.3)))
    if kp > 0: phone_at(img, lt, "connect", tph - 0.5, kp)
    stitle(img, lt, 0.2, "REMOTE  ·  BY LINK", Y_SM if HORIZ else 220)
    if HORIZ:
        word_list(img, lt, [("SEND THE LINK", tl_), ("USE FOR THIS CLIENT", ta), ("CLIENT CONNECTS BY PHONE", tph)], Y_SM + 90)
        big(img, lt, tn, "No shop visit", 760, 84, gcol=GOLD)
    else:
        stitle(img, lt, tl_, "SEND LINK", 1370, 30, x=230, tracking=0.2)
        stitle(img, lt, ta, "USE IT", 1370, 30, x=540, tracking=0.2)
        stitle(img, lt, tph, "CONNECT", 1370, 30, x=850, tracking=0.2)
        big(img, lt, tn, "No shop visit", 1530, 92, gcol=GOLD)
    return img


def s_copy(img, lt, c):
    lid = "04"
    img, k = lead_in(img, lt, (150, 90, 30), 0.5)
    tc = pt(c, lid, "ចម្លង")
    laptop_at(img, lt, [("copymenu", 0, (4.2, 0.258, 0.44, -1.0)), ("copy", 1.1, (1.7, 0.5, 0.55, 0.0))], k)
    stitle(img, lt, 0.2, "ONE DESIGN  ·  MANY CLIENTS", Y_SM if HORIZ else 220, 26 if HORIZ else 30)
    big(img, lt, pt(c, lid, "ចម្លង"), "Copy", Y_BIG, 110, gcol=GOLD)
    stitle(img, lt, pt(c, lid, "ភ្លាមៗ"), "FOR YOUR NEXT CLIENT", Y_L, 26 if HORIZ else 30)
    return img


def s_close(img, lt, c):
    lid = "05"
    tf, tb, tu, tset, tr, tph = (pt(c, lid, p) for p in ("ឥតគិតថ្លៃ", "រចនាម៉ូដក៏ឥតគិតថ្លៃ", "បង់តែពេលប្រើ", "កំណត់តម្លៃ", "ចុះឈ្មោះ", "ទូរស័ព្ទ"))
    k = ease_slow(seg(lt, 0.0, 1.2))
    if HORIZ:
        for i, (cy, sp) in enumerate(((240, -55), (540, 45), (840, -50))): marquee(img, lt + 3, cy, 270, sp, i * 8, 0.32 * k)
    else:
        for i, (cy, sp) in enumerate(((330, -50), (720, 45), (1110, -50), (1500, 45))): marquee(img, lt + 3, cy, 360, sp, i * 6, 0.3 * k)
    shade = Image.new("RGBA", img.size, (12, 4, 10, 0)); sd = ImageDraw.Draw(shade)   # darken the middle so text stays readable
    cx = 1290 if HORIZ else W / 2                                   # 16:9: text column right, poster left
    sd.ellipse((cx - W * 0.36, H * 0.1, cx + W * 0.36, H * 0.9) if HORIZ else (W * 0.12, H * 0.1, W * 0.88, H * 0.9),
               fill=(12, 4, 10, int(150 * k)))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(W * 0.08)))
    img = C.glow_spot(img, cx, H * 0.42, 720, (150, 20, 80), 0.5 * k)
    kp = ease_slow(seg(lt, tr - 0.2, tr + 0.9))
    if HORIZ:
        if kp > 0: put(img, poster_card(470), 560, 540 + (1 - kp) * 50, 1.0, kp)
        put(img, R.logo(120), cx - 230, 300, 1.0, ease_slow(seg(lt, 0.1, 1.0)))
        big(img, lt, 0.2, "iInvited", 300, 110, x=cx + 70, col=PINK_TXT, glow=1.4)
        stitle(img, lt, 0.5, "PARTNER PROGRAM", 400, 32, x=cx)
        rows = [("FREE TO JOIN", tf), ("BUILD FREE", tb), ("FROM $0.99 PER CLIENT", tu), ("YOU SET YOUR PRICE", tset)]
        for i, (txt, t0) in enumerate(rows): stitle(img, lt, t0, txt, 480 + i * 50, 28, x=cx, col=WARM_WHITE, tracking=0.2)
        big(img, lt, tr, "Join today", 720, 84, x=cx, gcol=GOLD)
        if SIGNUP: stitle(img, lt, tr + 0.3, SIGNUP, 800, 26, x=cx, tracking=0.1)
        stitle(img, lt, tph, f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}", 835, 26, x=cx, tracking=0.12)
        stitle(img, lt, tph + 0.3, contact.EMAIL_TECH, 885, 26, x=cx, tracking=0.12, col=WARM_WHITE)
        sx, sy = cx, 720
    else:
        put(img, R.logo(150), 290, 470, 1.0, ease_slow(seg(lt, 0.1, 1.0)))
        big(img, lt, 0.2, "iInvited", 470, 124, x=610, col=PINK_TXT, glow=1.4)
        stitle(img, lt, 0.5, "PARTNER PROGRAM", 600, 36, x=540)
        rows = [("FREE TO JOIN", tf), ("BUILD FREE", tb), ("FROM $0.99 PER CLIENT", tu), ("YOU SET YOUR PRICE", tset)]
        for i, (txt, t0) in enumerate(rows): stitle(img, lt, t0, txt, 760 + i * 76, 38, x=540, col=WARM_WHITE, tracking=0.2)
        big(img, lt, tr, "Join today", 1130, 100, x=540, gcol=GOLD)
        if kp > 0: put(img, poster_card(380), 300, 1530 + (1 - kp) * 50, 1.0, kp)      # poster left, contact right
        if SIGNUP: stitle(img, lt, tr + 0.3, SIGNUP, 1230, 32, x=540, tracking=0.1)
        stitle(img, lt, tph, contact.PHONE_LABEL.upper(), 1420, 26, x=770, tracking=0.2)
        stitle(img, lt, tph + 0.1, contact.PHONE, 1490, 50, x=770, col=WARM_WHITE, tracking=0.05)
        stitle(img, lt, tph + 0.3, "EMAIL", 1590, 26, x=770, tracking=0.2)
        stitle(img, lt, tph + 0.4, contact.EMAIL_TECH, 1645, 30, x=770, col=WARM_WHITE, tracking=0.05)
        sx, sy = 540, 1130
    img = C.sparks(img, lt, tr, sx, sy, 30, 2.0, seed=21, spread=0.8)
    return img


SCENES = {"hook": s_hook, "portal": s_portal, "private": s_private, "remote": s_remote, "copy": s_copy, "close": s_close}
