"""iInvited PARTNER (B2B) campaign videos A / B / C: Khmer VO (Maly, ads), motion style 3 `cinematic`, no captions.

cd ad_motion && PIECE=A ../.venv/bin/python partner_b2b/render_partner.py              -> 9:16
              PIECE=A HORIZONTAL=1 ../.venv/bin/python partner_b2b/render_partner.py -> 16:9 (letterboxed)
  STILLS=1 [PCTS=..] -> partner_b2b/out/stills_<piece>_<fmt>/
Script (owner-approved 2026-12-10): ~/Documents/Videos/iInvited/partner-b2b/Partner_Campaign_Script_KH.md
Footage (DEV/QA only): partner console  ~/Documents/Videos/iInvited/partner-b2b/rec/P*.mp4
                       consumer app     ~/Documents/Videos/iInvited/app-promo/rec/g_*.mov (green template)
Rules: no commission %, no $ profit figure, no "set your price in the app" (the partner charges the client outside
the app), no real shop names; printing is the shop's own business. QR codes are always blurred / fake.
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "cinematic")]
import render_lib as R  # noqa: E402
import cinematic_theme as C  # noqa: E402
import contact  # noqa: E402
from render_lib import sfx  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_out, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402

PIECE = os.environ.get("PIECE", "A").upper()
HORIZ, W, H, FPS = R.HORIZ, R.W, R.H, R.FPS
ALL = json.loads((D / "script.json").read_text())
LINES = [l for l in ALL if l["id"].startswith(PIECE)] + [l for l in ALL if l["id"] == "CTA"]
R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "partner_b2b" / "vo"))
R.END_HOLD = 2.8
R.draw_caption = lambda *a, **k: None
OUT_DIR = pathlib.Path.home() / "Documents/Videos/iInvited/partner-b2b"
REC_P = OUT_DIR / "rec"
REC_APP = pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec"
CACHE = D / "out" / "clips"
URL = "partner.iinvited.io"
PINK_TXT = (255, 90, 160)
KH = "Bold"

if HORIZ:
    PH = (600, 520); PW = 360; TX = 1330; Y_SM = 290; Y_BIG = 420; Y_L1 = 560; Y_L2 = 650
else:
    PH = (540, 860); PW = 500; TX = 540; Y_SM = 215; Y_BIG = 1545; Y_L1 = 1640; Y_L2 = 1700
IH = int(PW * 2622 / 1206)

# ---------------------------------------------------------------- footage
# key: (file, t0, t1, speed, crop box in source px or None, width to cache)
CLIPS = {
    "intro": (REC_APP / "g_intro.mov", 6.8, 20.8, 2.2, None, 620),       # light reveal -> Angkor -> couple cover
    "tour": (REC_APP / "g_tour.mov", 0.2, 11.8, 1.6, None, 620),
    "map": (REC_APP / "g_map.mov", 2.3, 6.5, 1.0, None, 620),
    "animate": (REC_APP / "g_animate.mov", 0.3, 6.0, 1.6, None, 620),
    "rsvp": (REC_APP / "c_rsvp.mov", 0.3, 13.3, 3.2, None, 620),
    "p1": (REC_P / "P1_templates.mp4", 0.2, 8.8, 1.0, (440, 140, 1720, 860), 1100),
    "p3": (REC_P / "P3_clients.mp4", 2.3, 8.5, 1.0, (600, 250, 1330, 840), 900),
}
P1_PRICE = (0.40, 0.95)       # the Curtain Green card's partner price (fraction of the p1 crop)
P3_QR = (0.10, 0.30, 0.38, 0.62)   # join-QR area in the p3 crop (blurred)


def ensure_clips():
    for k, (f, t0, t1, sp, crop, w) in CLIPS.items():
        d = CACHE / k
        if d.exists() and any(d.iterdir()): continue
        if not f.exists(): continue
        d.mkdir(parents=True, exist_ok=True)
        vf = (f"crop={crop[2] - crop[0]}:{crop[3] - crop[1]}:{crop[0]}:{crop[1]}," if crop else "") + \
             f"setpts=PTS/{sp},fps={FPS},scale={w}:-2:flags=lanczos"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(f), "-vf", vf,
                        "-q:v", "3", str(d / "%04d.jpg")], check=True)


@functools.lru_cache(maxsize=None)
def nframes(k): return len(list((CACHE / k).glob("*.jpg")))


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    n = nframes(k)
    if n == 0: return Image.new("RGB", (620, 1348), (40, 20, 30))
    im = Image.open(CACHE / k / f"{int(max(0, min(n - 1, i))) + 1:04d}.jpg").convert("RGB")
    if k == "p3":
        x0, y0, x1, y1 = (int(P3_QR[0] * im.width), int(P3_QR[1] * im.height), int(P3_QR[2] * im.width), int(P3_QR[3] * im.height))
        im.paste(im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(10)), (x0, y0))
    return im


def clip_dur(k): return nframes(k) / FPS


def at_clip(lt, segs):
    key, st = segs[0]
    for kk, s in segs:
        if lt >= s: key, st = kk, s
    return clip_frame(key, (lt - st) * FPS)


# ---------------------------------------------------------------- drawing helpers
def pt(c, lid, p): return c["vs"] + R.phrase_t(lid, p, c["vo"])


def kh(img, lt, t0, txt, y, size=72, x=None, col=WARM_WHITE, glow=1.0, gcol=PINK_GLOW, out_t=None, dur=0.9):
    """Khmer title (no letter tracking: tracking breaks Khmer shaping)."""
    k = ease_io(seg(lt, t0, t0 + dur))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    blur_in(img, title(txt, size, col, KH, 0.0, glow, gcol), x or TX, y, k, 18, 18)


def caps(img, lt, t0, txt, y, size=30, x=None, col=CHAMPAGNE, out_t=None):
    k = ease_io(seg(lt, t0, t0 + 0.9))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    blur_in(img, title(txt, size, col, "Regular", 0.3), x or TX, y, k)


def phone(img, lt, segs, cx=None, cy=None, k_in=1.0, scale=1.0, yaw=0.0, refl=True):
    spr = C.phone(at_clip(lt, segs), PW, (lt * 0.18) % 1.6)
    if yaw: spr = C.tilt(spr, yaw)
    full = C.with_reflection(spr, 8, 0.22, 0.18) if refl else spr
    put(img, full, cx or PH[0], (cy or PH[1]) + (full.height - spr.height) / 2 * scale + (1 - k_in) * 90, scale, k_in)


@functools.lru_cache(maxsize=4)
def browser_chrome(w, h):
    """A dark glossy browser window frame (desktop console shots)."""
    bar = 34; im = Image.new("RGBA", (w + 16, h + bar + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 15, h + bar + 15), 18, fill=(28, 22, 30, 255), outline=(120, 90, 80, 255), width=2)
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): d.ellipse((16 + i * 20, 12, 28 + i * 20, 24), fill=col + (255,))
    d.rounded_rectangle((90, 9, w - 60, 27), 9, fill=(50, 42, 52, 255))
    return im, bar


def browser(img, lt, segs, cx, cy, w, k_in=1.0, zoom=1.0, focus=(0.5, 0.5)):
    fr = at_clip(lt, segs)
    if zoom > 1.001:
        vw, vh = fr.width / zoom, fr.height / zoom
        x0 = min(max(focus[0] * fr.width - vw / 2, 0), fr.width - vw); y0 = min(max(focus[1] * fr.height - vh / 2, 0), fr.height - vh)
        fr = fr.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh)))
    h = int(w * fr.height / fr.width)
    win, bar = browser_chrome(w, h); win = win.copy()
    win.paste(fr.resize((w, h), Image.LANCZOS), (8, bar + 8))
    url = title(URL, 15, (200, 190, 190), "Regular", 0.05); win.alpha_composite(url, (100, 4))
    put(img, C.with_reflection(win, 8, 0.18, 0.14), cx, cy + win.height * 0.09 + (1 - k_in) * 60, 1.0, k_in)


def glow_box(img, x, y, w2, h2, k, col=GOLD):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((x - w2, y - h2, x + w2, y + h2), int(min(h2, 30)), outline=col + (int(255 * k),), width=6)
    img = C.add(img, lay.filter(ImageFilter.GaussianBlur(3)), 1.0)
    return C.glow_spot(img, x, y, w2 * 1.2, col, 0.3 * k)


def lead(img, lt, col=(150, 20, 80), s=0.5, cx=None, cy=None):
    k = ease_slow(seg(lt, 0.0, 1.2))
    return C.glow_spot(img, cx or PH[0], cy or (PH[1] - IH * 0.1), PW * 1.4, col, s * k), k


@functools.lru_cache(maxsize=2)
def paper_card(w):
    """A printed wedding card (from the green template's invitation page) on textured paper, with a printed QR."""
    src = clip_frame("tour", 3)                      # invitation page
    h = int(w * 1.4)
    card = Image.new("RGBA", (w, h), (250, 244, 228, 255))
    noise = (np.random.default_rng(2).normal(0, 6, (h, w, 1)) * np.ones((1, 1, 3))).astype(np.float32)
    a = np.asarray(card, np.float32); a[..., :3] = np.clip(a[..., :3] + noise, 0, 255); card = Image.fromarray(a.astype(np.uint8), "RGBA")
    art = src.crop((0, int(src.height * 0.08), src.width, int(src.height * 0.92))).resize((int(w * 0.86), int(h * 0.80)), Image.LANCZOS)
    card.paste(art, (int(w * 0.07), int(h * 0.04)))
    d = ImageDraw.Draw(card)
    d.rectangle((6, 6, w - 7, h - 7), outline=(190, 150, 70, 255), width=4)
    q = int(w * 0.22); qx, qy = w - q - int(w * 0.07), h - q - int(h * 0.03)        # fake (unscannable) QR
    d.rectangle((qx - 6, qy - 6, qx + q + 6, qy + q + 6), fill=(255, 255, 255, 255))
    rng = np.random.default_rng(5); n = 21; cs = q / n
    for i in range(n):
        for j in range(n):
            fin = (i < 7 and j < 7) or (i < 7 and j >= n - 7) or (i >= n - 7 and j < 7)
            on = ((i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4)) if fin and (i < 7 and j < 7) else
                  (((i in (0, 6) or j in (n - 7, n - 1)) or (2 <= i <= 4 and n - 5 <= j <= n - 3)) if fin and i < 7 else
                   ((i in (n - 7, n - 1) or j in (0, 6) or (n - 5 <= i <= n - 3 and 2 <= j <= 4)) if fin else rng.random() < 0.45)))
            if on: d.rectangle((qx + j * cs, qy + i * cs, qx + (j + 1) * cs - 1, qy + (i + 1) * cs - 1), fill=(30, 30, 30, 255))
    cap = title("ស្កេនមើលធៀបវីដេអូ", int(w * 0.045), (120, 90, 40), "SemiBold"); card.alpha_composite(cap, (int(w * 0.06), qy + q // 2 - cap.height // 2))
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, w + 30, h + 40), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(card, (30, 30))
    return sh, (qx + q / 2 + 30 - (w + 60) / 2, qy + q / 2 + 30 - (h + 60) / 2), q


@functools.lru_cache(maxsize=2)
def designed_by_page(w):
    """MOCK of the invitation's last page credit ("Designed by {shop}") until the P5 recording arrives."""
    src = clip_frame("tour", nframes("tour") - 2)
    h = int(w * src.height / src.width)
    page = src.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).convert("RGBA")
    ov = Image.new("RGBA", page.size, (250, 244, 228, 215)); page.alpha_composite(ov)
    d = ImageDraw.Draw(page)
    lg = R.logo(int(w * 0.3)); page.alpha_composite(lg, ((w - lg.width) // 2, int(h * 0.30)))
    for txt, y, sz, col in (("Designed by", 0.52, 0.06, (120, 100, 80)), ("[ឈ្មោះហាង]", 0.585, 0.085, (150, 30, 70)),
                            ("Your shop logo here", 0.67, 0.04, (140, 120, 100))):
        t = title(txt, int(w * sz), col, "SemiBold"); page.alpha_composite(t, ((w - t.width) // 2, int(h * y)))
    d.rounded_rectangle((w * 0.3, h * 0.72, w * 0.7, h * 0.80), 16, outline=(190, 150, 70, 255), width=3)
    return page


# ---------------------------------------------------------------- scenes, piece A
def a_hook(img, lt, c):
    img, k = lead(img, lt)
    phone(img, lt, [("intro", 0)], k_in=k)
    caps(img, lt, 0.2, "FOR PRINT SHOPS", Y_SM)
    kh(img, lt, pt(c, "A0", "ម្ចាស់ហាង"), "ម្ចាស់ហាងបោះពុម្ពធៀបការ!", Y_BIG, 64 if HORIZ else 60)
    kh(img, lt, pt(c, "A0", "អតិថិជន"), "អតិថិជនសួររកធៀបការវីដេអូ?", Y_L1 if HORIZ else Y_L1, 42 if HORIZ else 40, col=CHAMPAGNE, glow=0.4)
    return img


def a_price(img, lt, c):
    k = ease_slow(seg(lt, 0.0, 1.0))
    zoom = 1.0 + 1.4 * ease_io(seg(lt, 1.6, 3.2))
    if HORIZ: browser(img, lt, [("p1", 0)], 640, 500, 900, k, zoom, (P1_PRICE[0], 0.62))
    else: browser(img, lt, [("p1", 0)], 540, 820, 1000, k, zoom, (P1_PRICE[0], 0.62))
    caps(img, lt, 0.2, "PARTNER CONSOLE", Y_SM)
    kh(img, lt, pt(c, "A1", "តម្លៃដៃគូ"), "ទិញក្នុងតម្លៃដៃគូ", Y_BIG, 72, gcol=GOLD)
    kh(img, lt, pt(c, "A1", "ថោកជាង"), "ថោកជាងតម្លៃក្នុងកម្មវិធី", Y_L1, 42, col=CHAMPAGNE, glow=0.4)
    return img


def a_profit(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.5)
    phone(img, lt, [("tour", 0)], k_in=k)
    caps(img, lt, 0.2, "YOU DECIDE THE PRICE", Y_SM)
    kh(img, lt, pt(c, "A2", "អ្នកជាអ្នកសម្រេច"), "តម្លៃលក់ អ្នកជាអ្នកសម្រេច", Y_BIG, 60 if HORIZ else 56, gcol=GOLD)
    tp = pt(c, "A2", "ប្រាក់ចំណេញ")
    kh(img, lt, tp, "ប្រាក់ចំណេញ ជារបស់អ្នក", Y_L1 + (20 if HORIZ else 0), 52 if HORIZ else 48, col=GOLD, glow=1.2, gcol=GOLD)
    img = C.sparks(img, lt, tp, *((TX, Y_L1) if HORIZ else (540, Y_L1)), 26, 1.8, seed=3, spread=0.6)
    return img


def a_noink(img, lt, c):
    img, k = lead(img, lt)
    tm = pt(c, "A3", "ធៀបការវីដេអូ")
    phone(img, lt, [("animate", 0), ("map", tm), ("rsvp", tm + 1.6)], k_in=k)
    kh(img, lt, 0.2, "មិនបាច់ស្តុកក្រដាស · មិនបាច់ទឹកថ្នាំ", Y_SM if not HORIZ else Y_BIG, 44 if HORIZ else 40, col=CHAMPAGNE, glow=0.5,
       x=TX)
    caps(img, lt, tm, "MUSIC  ·  MAP  ·  RSVP", Y_L1 if HORIZ else Y_BIG, 32)
    return img


# ---------------------------------------------------------------- piece B
def b_hook(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.45)
    card, _, _ = paper_card(420 if HORIZ else 520)
    sw = ease_io(seg(lt, 1.2, 2.4))
    if HORIZ:
        put(img, card, 430 + 60 * sw, 540, 0.85, k, -6)
        phone(img, lt, [("tour", 0)], 820, 520, k_in=sw, scale=0.85)
    else:
        put(img, card, 540 - 200 * sw, 860, 0.9, k, -6)
        phone(img, lt, [("tour", 0)], 540 + 210 * sw, 880, k_in=sw, scale=0.78)
    caps(img, lt, 0.2, "PAPER  +  VIDEO", Y_SM)
    kh(img, lt, pt(c, "B0", "ឥឡូវ"), "លក់បានទាំងពីរ", Y_BIG, 76, gcol=GOLD)
    return img


def b_print(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.5, PH[0], PH[1])
    card, (qx, qy), q = paper_card(520 if HORIZ else 640)
    cx, cy = ((620, 530) if HORIZ else (540, 860))
    s = 0.9 + 0.08 * ease_io(lt / c["dur"])
    put(img, card, cx, cy, s, k, -3)
    tq = pt(c, "B1", "ឃ្យូអា")
    kq = ease_io(seg(lt, tq, tq + 0.6))
    if kq > 0: img = glow_box(img, cx + qx * s, cy + qy * s, q * s * 0.7, q * s * 0.7, kq)
    caps(img, lt, 0.2, "PRINT AS USUAL", Y_SM)
    kh(img, lt, tq, "+ កូដ QR លើធៀប", Y_BIG, 72, gcol=GOLD)
    return img


def b_scan(img, lt, c):
    card, (qx, qy), q = paper_card(520 if HORIZ else 600)
    cx, cy = ((480, 560) if HORIZ else (540, 1080))
    k = ease_slow(seg(lt, 0.0, 0.8))
    put(img, card, cx, cy, 0.85, 1.0 - 0.5 * ease_io(seg(lt, 1.6, 2.4)), -3)
    u = seg(lt, 0.3, 1.5)
    if 0 < u < 1:                                       # scan beam over the QR
        x, y = cx + qx * 0.85, cy + qy * 0.85; hq = q * 0.85 / 2
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); yy = y - hq + 2 * hq * (0.5 - 0.5 * math.cos(u * 2 * math.pi))
        ImageDraw.Draw(lay).line((x - hq * 1.2, yy, x + hq * 1.2, yy), fill=(255, 80, 150, 255), width=5)
        img = C.add(img, lay.filter(ImageFilter.GaussianBlur(3)), 1.2)
    kp = ease_io(seg(lt, 1.3, 2.3))
    tm = pt(c, "B2", "តន្ត្រី")
    if HORIZ: phone(img, lt - 1.3, [("intro", 0), ("map", tm - 1.3)], 900, 520, k_in=kp, scale=0.9)
    else: phone(img, lt - 1.3, [("intro", 0), ("map", tm - 1.3)], 600, 760, k_in=kp, scale=0.85)
    caps(img, lt, 0.2, "GUESTS SCAN", Y_SM)
    kh(img, lt, 1.6, "ឃើញធៀបការវីដេអូភ្លាម", Y_BIG if HORIZ else Y_BIG, 56 if HORIZ else 52, gcol=PINK_GLOW)
    caps(img, lt, tm, "MUSIC  ·  MAP  ·  RSVP", Y_L1 if HORIZ else Y_L1 + 20, 30)
    return img


def b_two(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.5)
    card, _, _ = paper_card(420 if HORIZ else 460)
    if HORIZ:
        put(img, card, 380, 540, 0.85, k, -6); phone(img, lt, [("tour", 0)], 760, 520, k_in=k, scale=0.85)
    else:
        put(img, card, 300, 870, 0.85, k, -6); phone(img, lt, [("tour", 0)], 760, 880, k_in=k, scale=0.72)
    kh(img, lt, 0.3, "មួយការ លក់បានពីរដង", Y_BIG, 72 if HORIZ else 68, gcol=GOLD)
    caps(img, lt, 0.7, "1 WEDDING  =  2 SALES", Y_SM)
    kh(img, lt, pt(c, "B3", "បន្ថែម"), "ឌីជីថល បន្ថែមលើការបោះពុម្ព", Y_L1, 40 if HORIZ else 38, col=CHAMPAGNE, glow=0.4)
    img = C.sparks(img, lt, 0.3, *((TX, Y_BIG) if HORIZ else (540, Y_BIG)), 26, 1.8, seed=8, spread=0.6)
    return img


# ---------------------------------------------------------------- piece C
def phone_wall(img, lt, t0, n_cols, n_rows, cell, cx, cy, k):
    """Many small phones lighting up one by one, each showing the shop credit page."""
    page = designed_by_page(160)
    mini = C.phone(page, int(cell * 0.62))
    rng = np.random.default_rng(1)
    for r in range(n_rows):
        for q in range(n_cols):
            d = rng.uniform(0, 1.6); kk = ease_io(seg(lt, t0 + d, t0 + d + 0.5)) * k
            if kk <= 0: continue
            x = cx + (q - (n_cols - 1) / 2) * cell; y = cy + (r - (n_rows - 1) / 2) * cell * 1.9
            put(img, mini, x, y, 0.9 + 0.1 * kk, kk * (0.55 + 0.45 * (1 - abs(q - n_cols / 2) / n_cols)))


def scrim(img, y0, y1):
    """Dark band behind a title that sits over busy imagery."""
    a = np.asarray(img, np.float32); ys = np.arange(H)
    m = np.clip(1 - np.abs(ys - (y0 + y1) / 2) / ((y1 - y0) / 2), 0, 1) ** 0.6 * 0.8
    a[..., :3] *= (1 - m)[:, None, None]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def c_hook(img, lt, c):
    img = C.glow_spot(img, W / 2, H * 0.45, min(W, H) * 0.6, (150, 20, 80), 0.4)
    phone_wall(img, lt, 0.3, 9 if HORIZ else 5, 2 if HORIZ else 4, 200 if HORIZ else 210, W / 2, 470 if HORIZ else 860, 1.0)
    img = scrim(img, *((800, 1000) if HORIZ else (1440, 1650)))
    caps(img, lt, 0.2, "FREE PROMOTION", 830 if HORIZ else 1465, x=W / 2 if HORIZ else None)
    kh(img, lt, pt(c, "C0", "មនុស្សរាប់រយនាក់"), "មនុស្សរាប់រយនាក់ ស្គាល់ហាងអ្នក", 900 if HORIZ else Y_BIG, 60 if HORIZ else 52,
       x=W / 2 if HORIZ else None)
    return img


def c_logo(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.5)
    page = designed_by_page(620)
    spr = C.phone(page, PW, (lt * 0.18) % 1.6); full = C.with_reflection(spr, 8, 0.22, 0.18)
    put(img, full, PH[0], PH[1] + (full.height - spr.height) / 2 + (1 - k) * 90, 1.0, k)
    tl = pt(c, "C1", "បង្ហាញឈ្មោះ")
    kg = ease_io(seg(lt, tl, tl + 0.7))
    if kg > 0: img = glow_box(img, PH[0], PH[1] - IH / 2 + IH * 0.62, PW * 0.42, PW * 0.12, kg)
    caps(img, lt, 0.2, "DESIGNED BY YOUR SHOP", Y_SM)
    kh(img, lt, tl, "ឈ្មោះ និងស្លាកសញ្ញាហាងអ្នក", Y_BIG, 58 if HORIZ else 52, gcol=GOLD)
    kh(img, lt, pt(c, "C1", "ទំព័រចុងក្រោយ"), "នៅទំព័រចុងក្រោយ", Y_L1, 40, col=CHAMPAGNE, glow=0.4)
    return img


def c_guests(img, lt, c):
    img = C.glow_spot(img, W / 2, H * 0.45, min(W, H) * 0.7, (170, 120, 30), 0.35)
    zoom_out = ease_io(seg(lt, 0.0, 2.5))
    phone_wall(img, lt, 0.0, 11 if HORIZ else 6, 3 if HORIZ else 5, (170 if HORIZ else 180) * (1.15 - 0.15 * zoom_out),
               W / 2, 470 if HORIZ else 860, 1.0)
    img = scrim(img, *((760, 990) if HORIZ else (1440, 1700)))
    kh(img, lt, pt(c, "C2", "ភ្ញៀវរាប់រយនាក់"), "ភ្ញៀវរាប់រយនាក់", 860 if HORIZ else Y_BIG, 84, x=W / 2 if HORIZ else None, gcol=GOLD)
    caps(img, lt, pt(c, "C2", "អាចឃើញ"), "CAN SEE YOUR SHOP'S NAME", 940 if HORIZ else 1640, x=W / 2 if HORIZ else None)
    return img


def c_tomorrow(img, lt, c):
    img, k = lead(img, lt)
    phone(img, lt, [("tour", 0)], k_in=k)
    kh(img, lt, 0.3, "ភ្ញៀវថ្ងៃនេះ", Y_SM + 40 if not HORIZ else Y_BIG - 60, 60, col=CHAMPAGNE, glow=0.5)
    kh(img, lt, pt(c, "C3", "អតិថិជន"), "អតិថិជនថ្ងៃស្អែក", Y_BIG + (40 if HORIZ else 0), 72, gcol=GOLD)
    return img


# ---------------------------------------------------------------- shared CTA
def cta(img, lt, c):
    k = ease_slow(seg(lt, 0.0, 1.2))
    lx, ly = ((W / 2, 300) if HORIZ else (540, 560))
    img = C.glow_spot(img, lx, ly, 300, (200, 20, 100), 0.6 * k)
    put(img, R.logo(220 if HORIZ else 300), lx, ly + 20 * (1 - k), 1.0, k)
    kh(img, lt, c["vs"], "ចុះឈ្មោះជាដៃគូ ឥតគិតថ្លៃ", 520 if HORIZ else 900, 66 if HORIZ else 64, x=W / 2 if HORIZ else None)
    tu = c["vs"] + 0.8
    blur_in(img, title(URL, 64 if HORIZ else 60, PINK_TXT, "SemiBold", 0.02, 1.4, PINK_GLOW), W / 2, 650 if HORIZ else 1060,
            ease_io(seg(lt, tu, tu + 1.0)), 22, 20)
    caps(img, lt, tu + 0.5, "FREE TO JOIN  ·  PARTNER PRICES  ·  DESIGNED BY YOUR SHOP", 760 if HORIZ else 1180, 22, x=W / 2)
    caps(img, lt, tu + 0.9, f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}", 840 if HORIZ else 1270, 26, x=W / 2, col=WARM_WHITE)
    img = C.sparks(img, lt, tu, W / 2, 650 if HORIZ else 1060, 30, 2.0, seed=21, spread=0.8)
    return img


SCENES = {"a_hook": a_hook, "a_price": a_price, "a_profit": a_profit, "a_noink": a_noink,
          "b_hook": b_hook, "b_print": b_print, "b_scan": b_scan, "b_two": b_two,
          "c_hook": c_hook, "c_logo": c_logo, "c_guests": c_guests, "c_tomorrow": c_tomorrow, "cta": cta}


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt)
    img = SCENES[LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (255, 120, 60), 0.3)
    return C.camera(img.convert("RGB"), 1.0 + 0.045 * ease_io(lt / c["dur"]), W / 2, H / 2, rot=0.4 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.35 if b in (1, len(tl) - 1) else 0.0)
    if gt < 0.6: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.6))
    return Image.fromarray(C.finish(img, int(gt * FPS))).convert("RGB")


R.frame_at = frame_at


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -13))
        out.append((s0 + c["vs"], "pop", -16))
        if sc in ("a_profit",): out.append((s0 + pt(c, lid, "ប្រាក់ចំណេញ"), "kaching", -12))
        if sc == "a_price": out.append((s0 + 1.6, "swipe", -15))
        if sc == "b_print": out.append((s0 + pt(c, lid, "ឃ្យូអា"), "ding", -13))
        if sc == "b_scan": out += [(s0 + 0.3, "tick", -12), (s0 + 1.3, "whoosh", -14), (s0 + 1.6, "sparkle", -12)]
        if sc == "b_two": out.append((s0 + 0.3, "sparkle", -11))
        if sc in ("c_hook", "c_guests"): out += [(s0 + 0.4 + 0.12 * k, "tick", -18) for k in range(10)]
        if sc == "c_logo": out.append((s0 + pt(c, lid, "បង្ហាញឈ្មោះ"), "ding", -12))
        if sc == "cta": out += [(s0 + 0.1, "riser", -16), (s0 + c["vs"] + 0.8, "sparkle", -9)]
    return out


def main():
    ensure_clips()
    clips = R.load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else "9x16"
    print(f"piece {PIECE}: total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{PIECE}_{tag}"; out.mkdir(parents=True, exist_ok=True)
        for i, c in enumerate(tl):
            for p in [float(x) for x in os.environ.get("PCTS", "0.3,0.85").split(",")]:
                frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    outp = OUT_DIR / f"iInvited_Partner_{PIECE}_{tag}_KH.mp4"
    tmp = D / "out" / f"{PIECE}_{tag}"; tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9); w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    n = min(len(vom), len(bus)); sf.write(tmp / "mix.wav", vom[:n] + bus[:n], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "21", "-maxrate", "14M",
                    "-bufsize", "28M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
