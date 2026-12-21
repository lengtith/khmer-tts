"""iInvited product ad (journey: browse -> use -> edit tools -> pay when ready -> one app runs the event -> download).
Motion style 3 `cinematic`, Dara voice, NO captions. Real simulator footage (DEV/QA account, made-up names) in a glossy phone.
Scenes only; render_promo.py wires them into render_lib and renders.
"""
import functools, json, os, pathlib, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "iinvited_app"), str(ROOT / "cinematic")]
import render_app as A  # noqa: E402  (render_lib R, couple photo, bottom_fade)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402

R = A.R
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
W, H, HORIZ, FPS = A.W, A.H, A.HORIZ, A.FPS
contact = A.contact

REC = pathlib.Path(os.environ.get("PROMO_REC", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/promo"))
CACHE = D / "out" / "clips"
# key -> (file, t0, t1 or None = to the end, speed)
CLIPS = {   # cut points picked from 1-fps contact sheets of the 2026-12-13 recordings
    "hero": ("p00_hero.mov", 0.5, 10.5, 1.8),           # Curtain Green: curtain splits -> gold light -> Angkor cover
    "browse": ("p01_browse.mov", 0.5, 13.5, 2.2),       # All -> Wedding -> Engagement -> Wedding -> scroll
    "preview": ("p02_preview.mov", 3.3, 13.5, 2.8),     # preview -> curtain -> Use Template -> editor
    "text": ("p03c_style.mov", 10.0, 13.0, 1.5),        # "Dara & Sophea" in Great Vibes grows
    "image": ("p03b_image.mov", 9.0, 13.0, 2.0),        # photo replaced
    "style": ("p03c_style.mov", 14.0, 19.5, 3.0),       # colour -> gold
    "animate": ("p03d_animate.mov", 2.0, 8.0, 3.0),     # Rise / Pop
    "effects": ("p03e_effects.mov", 3.0, 12.0, 3.0),    # Falling petals -> Flying butterflies
    "finished": ("p03e_effects.mov", 10.0, 15.2, 1.0),  # butterflies + petals over the edited page
    "pay": ("p05_pay.mov", 2.0, 5.0, 1.0),              # Publish -> "Publish invitation" sheet (price blurred)
    "guests": ("p06a_guests.mov", 0.5, 9.9, 2.0),       # donut -> Guests -> Send invitation sheet
    "wishes": ("p06b_wishes.mov", 4.0, 10.5, 2.0),      # guest wishes
    "budget": ("p06c_budget_collab.mov", 1.5, 11.3, 2.5),  # Budget -> Collab
}
PRICE_BOX = (0.25, 0.715, 0.75, 0.775)   # pay sheet price (dev catalog, not a production price) -> blurred
KW_LABEL = D / "assets" / "kw_label.png"  # "Khmer Wedding" card label: its photo carries a TikTok watermark -> blurred

if HORIZ:
    PH = (600, 520); PW = 360; TX = 1330; Y_SM = 300; Y_BIG = 430; Y_L = 560
else:
    PH = (540, 850); PW = 520; TX = 540; Y_SM = 215; Y_BIG = 1540; Y_L = 1640
IH = int(PW * 2622 / 1206)
PINK_TXT = (255, 90, 160)

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["លំដាប់ពិភពលោក", "កូនខ្មែរ", "អាយអ៊ីនវ៉ៃធីត"],
    "01": ["រៀបការ", "ថ្ងៃកំណើត", "ឡើងផ្ទះថ្មី", "ច្រើនទៀត"],
    "02": ["ជ្រើសយក", "សាកល្បងប្រើ"],
    "03": ["ដាក់ឈ្មោះ", "ប្តូររូបថត", "ពុម្ពអក្សរ", "ពណ៌", "ចុចតែម្តង", "ផ្កាធ្លាក់"],
    "04": ["ខេនវ៉ា", "មិនបាច់រៀន"],
    "05": ["ឥតគិតថ្លៃ", "បង់ប្រាក់", "ត្រៀមប្រើ"],
    "06": ["តែមួយ", "ផ្ញើតំណ", "អ្នកឆ្លើយតប", "ការជូនពរ", "ចំណងដៃ", "ថវិកា"],
    "07": ["ទាញយក", "ទូរស័ព្ទ", "អ៊ីមែល"],
}


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


# ---------------------------------------------------------------- footage
def ensure_clips():
    for k, (f, t0, t1, sp) in CLIPS.items():
        d = CACHE / k
        if d.exists() and any(d.iterdir()): continue
        src = REC / f
        if not src.exists(): raise SystemExit(f"missing footage {src}")
        d.mkdir(parents=True, exist_ok=True)
        cut = ["-ss", f"{t0}"] + (["-t", f"{t1 - t0}"] if t1 else [])
        subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", str(src), "-vf",
                        f"setpts=PTS/{sp},fps={FPS},scale=620:-2:flags=lanczos", "-q:v", "3", str(d / "%04d.jpg")], check=True)
        if k in ("browse", "preview", "pay"):
            for f in sorted(d.glob("*.jpg")):
                im = Image.open(f).convert("RGB"); im2 = clean(k, im)
                if im2 is not im: im2.save(f, quality=92)


def find_kw_card(im):
    """Top-left y of the 'Khmer Wedding' card label in a 620-wide frame, or None (numpy template match, column fixed)."""
    import numpy as np
    T = np.asarray(Image.open(KW_LABEL).convert("L"), np.float32)
    G = np.asarray(im.convert("L"), np.float32)
    h, w = T.shape; best = (1e9, None, None)
    for x in range(329, 342, 2):
        win = np.lib.stride_tricks.sliding_window_view(G[:, x:x + w][:, ::4], (h, (w + 3) // 4))[::2, 0]
        dd = np.abs(win[:, ::4] - T[::4, ::4]).mean((1, 2))
        j = int(dd.argmin())
        if dd[j] < best[0]: best = (dd[j], j * 2, x)
    return best[1:] if best[0] < 14 else None


def clean(k, im):
    if k == "pay":
        W_, H_ = im.size; b = (int(PRICE_BOX[0] * W_), int(PRICE_BOX[1] * H_), int(PRICE_BOX[2] * W_), int(PRICE_BOX[3] * H_))
        im = im.copy(); im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(12)), b[:2]); return im
    hit = find_kw_card(im)
    if not hit: return im
    y, x = hit; b = (x - 13, max(0, y - 390), min(im.width, x + 260), y)
    if b[3] <= b[1]: return im
    im = im.copy(); im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(18)), b[:2]); return im


@functools.lru_cache(maxsize=None)
def nframes(k): return len(list((CACHE / k).glob("*.jpg")))


def clip_dur(k): return nframes(k) / FPS


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    n = nframes(k)
    if n == 0:                                            # footage not recorded yet: dark placeholder screen
        im = Image.new("RGB", (620, int(620 * 2622 / 1206)), (40, 30, 36))
        ImageDraw.Draw(im).text((40, 600), k.upper(), fill=(200, 200, 200))
        return im
    return Image.open(CACHE / k / f"{int(max(0, min(n - 1, i))) + 1:04d}.jpg").convert("RGB")


# ---------------------------------------------------------------- helpers
def stitle(img, lt, t0, txt, y, size=34, x=None, col=CHAMPAGNE, tracking=0.3, dur=0.9, out_t=None):
    k = ease_io(seg(lt, t0, t0 + dur))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    if k > 0: blur_in(img, title(txt, size, col, "Regular", tracking), x or TX, y, k)


def big(img, lt, t0, txt, y, size=96, x=None, col=WARM_WHITE, glow=1.2, gcol=PINK_GLOW, out_t=None):
    k = ease_io(seg(lt, t0, t0 + 1.0))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    if k > 0: blur_in(img, title(txt, size, col, "SemiBold", 0.02, glow, gcol), x or TX, y, k, 22, 20)


def phone_at(img, lt, segs, k_in=1.0, yaw=0.0):
    """segs: [(clip key, local start)] in order; the last one started plays (freezes on its last frame)."""
    key, st = segs[0]
    for kk, s in segs:
        if lt >= s: key, st = kk, s
    spr = C.phone(clip_frame(key, (lt - st) * FPS), PW, (lt * 0.18) % 1.6)
    if yaw: spr = C.tilt(spr, yaw)
    full = C.with_reflection(spr, 8, 0.22, 0.18)
    put(img, full, PH[0], PH[1] + (full.height - spr.height) / 2 + (1 - k_in) * 90, 1.0, k_in)


def lead_in(img, lt, col=(150, 20, 80), s=0.5):
    k = ease_slow(seg(lt, 0.0, 1.2))
    return C.glow_spot(img, PH[0], PH[1] - IH * 0.1, PW * 1.3, col, s * k), k


def word_list(img, lt, items, y0, size=None):
    """Tracked caps words appearing one by one (16:9: two columns; 9:16: rows of 3 under the phone)."""
    for i, (txt, t0) in enumerate(items):
        if HORIZ: x, y = TX + (-170 if i % 2 == 0 else 170), y0 + (i // 2) * 80
        else: x, y = 540 + (i % 3 - 1) * 330, y0 + (i // 3) * 64
        stitle(img, lt, t0, txt, y, size or (30 if HORIZ else 32), x=x)


def tap(img, lt, t0, fx, fy):
    """Pink ring pulse at a point of the phone screen (fractions)."""
    u = seg(lt, t0, t0 + 0.55)
    if not 0 < u < 1: return img
    x, y = PH[0] + (fx - 0.5) * PW, PH[1] + (fy - 0.5) * IH
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); r = 14 + 42 * u
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), outline=(255, 120, 180, int(255 * (1 - u))), width=6)
    return C.add(img, lay.filter(ImageFilter.GaussianBlur(2)), 1.0)


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    img, k = lead_in(img, lt)
    phone_at(img, lt, [("hero", 0)], k, 6 * (1 - k))
    stitle(img, lt, pt(c, lid, "លំដាប់ពិភពលោក"), "WORLD-CLASS", Y_SM, 36)
    tk = pt(c, lid, "កូនខ្មែរ")
    tb = pt(c, lid, "អាយអ៊ីនវ៉ៃធីត")
    if HORIZ:
        big(img, lt, tk, "Made by Khmer.", Y_BIG, 84, glow=1.0, gcol=GOLD)
        big(img, lt, tb, "iInvited", 640, 120, col=PINK_TXT, glow=1.4)
        img = C.sparks(img, lt, tb, TX, 640, 26, 1.8, seed=4, spread=0.6)
    else:
        big(img, lt, tk, "Made by Khmer.", Y_BIG, 80, glow=1.0, gcol=GOLD)
        big(img, lt, tb, "iInvited", 1680, 110, col=PINK_TXT, glow=1.4)
        img = C.sparks(img, lt, tb, 540, 1680, 26, 1.8, seed=4, spread=0.6)
    return img


def s_browse(img, lt, c):
    lid = "01"
    img, k = lead_in(img, lt, (120, 30, 110), 0.5)
    phone_at(img, lt, [("browse", 0)], k)
    stitle(img, lt, 0.2, "STEP 1  ·  BROWSE", Y_SM)
    big(img, lt, 0.4, "Templates", Y_BIG, 104)
    items = [("WEDDING", "រៀបការ"), ("BIRTHDAY", "ថ្ងៃកំណើត"), ("HOUSEWARMING", "ឡើងផ្ទះថ្មី"), ("& MORE", "ច្រើនទៀត")]
    if HORIZ: word_list(img, lt, [(t, pt(c, lid, p)) for t, p in items], Y_L)
    else:
        for i, (t, p) in enumerate(items):                 # one line under the title, swapped word by word
            t0 = pt(c, lid, p); nxt = pt(c, lid, items[i + 1][1]) if i + 1 < len(items) else None
            stitle(img, lt, t0, t, Y_L, 34, dur=0.5, out_t=None if nxt is None else nxt - 0.3)
    return img


def s_use(img, lt, c):
    lid = "02"
    img, k = lead_in(img, lt, (40, 110, 80), 0.45)
    phone_at(img, lt, [("preview", 0)], k)
    stitle(img, lt, 0.2, "STEP 2  ·  PREVIEW", Y_SM)
    tu = pt(c, lid, "សាកល្បងប្រើ")
    big(img, lt, pt(c, lid, "ជ្រើសយក"), "Love it?", Y_BIG, 100, gcol=GOLD, out_t=tu - 0.3)
    big(img, lt, tu, "Use Template", Y_BIG, 96)
    return img


TOOLS = [("text", "ដាក់ឈ្មោះ", "NAMES"), ("image", "ប្តូររូបថត", "PHOTO"), ("style", "ពុម្ពអក្សរ", "FONT  ·  COLORS"),
         ("animate", "ចុចតែម្តង", "ANIMATE"), ("effects", "ផ្កាធ្លាក់", "EFFECTS")]


def s_tools(img, lt, c):
    lid = "03"
    img, k = lead_in(img, lt, (170, 30, 90), 0.55)
    ts = [pt(c, lid, p) - 0.25 for _, p, _ in TOOLS]
    ts[0] = 0.0
    phone_at(img, lt, [(key, t) for (key, _, _), t in zip(TOOLS, ts)], k)
    stitle(img, lt, 0.2, "STEP 3  ·  MAKE IT YOURS", Y_SM, 32)
    for i, ((_, _, lab), t) in enumerate(zip(TOOLS, ts)):   # current tool as the big word
        nxt = ts[i + 1] if i + 1 < len(ts) else None
        big(img, lt, t + 0.15, lab.title().replace("  ·  ", " · "), Y_BIG, 92, out_t=None if nxt is None else nxt - 0.1)
    if HORIZ: word_list(img, lt, [(lab, t + 0.15) for (_, _, lab), t in zip(TOOLS, ts)], Y_L, 26)
    img = C.sparks(img, lt, ts[4] + 0.3, PH[0], PH[1] - IH * 0.2, 30, 2.0, seed=11, col=(255, 150, 190), spread=0.9)
    return img


def s_easy(img, lt, c):
    lid = "04"
    img, k = lead_in(img, lt, (150, 90, 30), 0.5)
    phone_at(img, lt, [("finished", 0)], k)
    stitle(img, lt, 0.2, "TAP  ·  EDIT  ·  DONE", Y_SM)
    big(img, lt, pt(c, lid, "មិនបាច់រៀន"), "No learning needed.", Y_BIG, 84 if HORIZ else 76, gcol=GOLD)
    return img


def s_pay(img, lt, c):
    lid = "05"
    img, k = lead_in(img, lt, (40, 120, 90), 0.45)
    tp = pt(c, lid, "បង់ប្រាក់")
    phone_at(img, lt, [("pay", tp - 2.6)], k)          # the sheet lands on "pay"
    stitle(img, lt, 0.2, "BROWSE  ·  PREVIEW  ·  EDIT", Y_SM, 32)
    big(img, lt, 0.4, "Free", Y_BIG, 120, col=(150, 235, 180), gcol=(80, 220, 140), out_t=tp - 0.3)
    big(img, lt, tp, "Pay when you love it", Y_BIG, 78 if HORIZ else 70, gcol=GOLD)
    stitle(img, lt, pt(c, lid, "ត្រៀមប្រើ"), "ONCE PER INVITATION", Y_L + (0 if HORIZ else 20), 30)
    return img


def s_manage(img, lt, c):
    lid = "06"
    img, k = lead_in(img, lt, (170, 120, 30), 0.5)
    phone_at(img, lt, [("guests", 0), ("wishes", pt(c, lid, "ការជូនពរ") - 0.2), ("budget", pt(c, lid, "ថវិកា") - 0.2)], k)
    stitle(img, lt, 0.2, "ONE APP  ·  THE WHOLE EVENT", Y_SM, 32)
    big(img, lt, pt(c, lid, "តែមួយ"), "Run your event", Y_BIG, 88 if HORIZ else 80, gcol=GOLD)
    items = [("GUEST LINKS", "ផ្ញើតំណ"), ("RSVP", "អ្នកឆ្លើយតប"), ("WISHES", "ការជូនពរ"), ("GIFTS", "ចំណងដៃ"),
             ("BUDGET", "ថវិកា")]
    tl = [(t, pt(c, lid, p)) for t, p in items] + [("FAMILY HELPERS", pt(c, lid, "ថវិកា") + 0.6)]
    word_list(img, lt, tl, Y_L - (0 if HORIZ else 10), 28 if not HORIZ else None)
    return img


def s_close(img, lt, c):
    td = pt(c, "07", "ទាញយក")
    k = ease_io(seg(lt, 0.0, 0.8))
    bg = A.couple_layer(lt, c["dur"], (10, 4, 8))
    bg = A.bottom_fade(bg, 560 if HORIZ else 1000, 1000 if HORIZ else 1300, (8, 3, 6), 0.9)
    img = Image.blend(img.convert("RGB"), bg.convert("RGB"), k).convert("RGBA")
    if HORIZ:
        stitle(img, lt, c["vs"], "DOWNLOAD NOW", 770, 28, x=420)
        big(img, lt, td - 0.1, "iInvited", 860, 110, x=420, col=PINK_TXT, glow=1.4)
        put(img, R.logo(120), 150, 860, 1.0, ease_slow(seg(lt, td - 0.2, td + 0.8)))
        pos = [(1180, 860), (1550, 860)]; bw = 330; cy = 945
    else:
        stitle(img, lt, c["vs"], "DOWNLOAD NOW", 1180, 32)
        big(img, lt, td - 0.1, "iInvited", 1310, 124, x=620, col=PINK_TXT, glow=1.4)
        put(img, R.logo(140), 300, 1310, 1.0, ease_slow(seg(lt, td - 0.2, td + 0.8)))
        pos = [(540, 1470), (540, 1600)]; bw = 360; cy = 1700
    for i, (bd, p) in enumerate(zip(R.badges(), pos)):
        kb = ease_slow(seg(lt, td + 0.2 + i * 0.2, td + 1.1 + i * 0.2))
        put(img, bd.convert("RGBA").resize((bw, int(bw * bd.height / bd.width))), p[0], p[1], 1.0, kb, 8 * (1 - kb))
    img = C.sparks(img, lt, td, *((420, 860) if HORIZ else (620, 1310)), 30, 2.0, seed=21, spread=0.8)
    if HORIZ:                                              # one row, clear of the letterbox
        stitle(img, lt, pt(c, "07", "ទូរស័ព្ទ"), f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}", 945, 24, x=700, tracking=0.12)
        stitle(img, lt, pt(c, "07", "អ៊ីមែល"), contact.EMAIL_TECH, 945, 24, x=1330, tracking=0.12, col=WARM_WHITE)
    else:
        stitle(img, lt, pt(c, "07", "ទូរស័ព្ទ"), f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}", cy, 26, x=540, tracking=0.12)
        stitle(img, lt, pt(c, "07", "អ៊ីមែល"), contact.EMAIL_TECH, cy + 50, 26, x=540, tracking=0.12, col=WARM_WHITE)
    return img


SCENES = {"hook": s_hook, "browse": s_browse, "use": s_use, "tools": s_tools, "easy": s_easy, "pay": s_pay,
          "manage": s_manage, "close": s_close}
