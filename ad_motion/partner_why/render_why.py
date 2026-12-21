"""iInvited partner ad "Why iInvited": Khmer VO (Maly, ads), motion style 3 `cinematic`, no captions.
Reuses partner_b2b/render_partner.py (theme, footage cache, paper card, mixing) with its own script + scenes.

cd ad_motion && ../.venv/bin/python partner_why/render_why.py               -> 9:16
              HORIZONTAL=1 ../.venv/bin/python partner_why/render_why.py  -> 16:9
  STILLS=1 [PCTS=..] -> partner_b2b/out/stills_WhyiInvited_<fmt>/
Script (user-approved v2, fact-checked 2026-12-10): ~/Documents/Videos/iInvited/partner-b2b/why-iinvited/Partner_WhyiInvited_Script_KH.md
Rules: no competitor brand names; guests "up to 1,000" (not unlimited); "pay once per invitation, no monthly fee"
(not "buy once keep forever"); price pills in the template gallery are blurred.
"""
import functools, json, math, os, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "partner_b2b"))
import render_partner as P  # noqa: E402
from render_partner import C, R, contact, browser, put, blur_in, seg, ease_io, ease_slow, title, kh, caps, phone, pt, lead, glow_box  # noqa: E402
from render_partner import GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW, PINK_TXT, HORIZ, W, H, PH, PW, TX, Y_SM, Y_BIG, Y_L1, IH  # noqa: E402

LINES = json.loads((D / "script.json").read_text())
P.LINES = R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "partner_why" / "vo"))
P.PIECE = "WhyiInvited"
P.OUT_DIR = P.OUT_DIR / "why-iinvited"
P.CLIPS.update({
    "p8": (P.REC_P / "P8_editor_drag.mp4", 0.3, 9.4, 1.3, None, 620),
    "p9": (P.REC_P / "P9_templates.mp4", 0.2, 9.0, 1.2, None, 620),
    "p10": (P.REC_P / "P10_collab.mp4", 1.5, 8.5, 1.0, None, 620),
})
RED = (235, 70, 70); GREEN = (90, 210, 130)

_orig_clip_frame = P.clip_frame


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    im = _orig_clip_frame(k, i)
    if k in BLUR and k in P.CLIPS:
        t_src = P.CLIPS[k][1] + i / P.FPS * P.CLIPS[k][3]
        for t0, (x0, y0, x1, y1) in BLUR[k]:
            if t_src >= t0:
                bx = (int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))
                im = im.copy(); im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(14)), bx[:2])
    if k != "p9": return im
    a = np.asarray(im, np.int16)          # blur the magenta price pills ($49.99 / $99.99 / Free)
    m = (a[..., 0] > 170) & (a[..., 1] < 90) & (a[..., 2] > 70) & (a[..., 2] < 200)
    mask = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MaxFilter(13))
    im = im.copy(); im.paste(im.filter(ImageFilter.GaussianBlur(9)), (0, 0), mask.filter(ImageFilter.GaussianBlur(3)))
    return im


P.clip_frame = clip_frame


# ---------------------------------------------------------------- helpers
@functools.lru_cache(maxsize=16)
def mark(ok, s):
    """A round ✓ (green) or ✕ (red) badge (drawn, not a font glyph)."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = GREEN if ok else RED
    d.ellipse((2, 2, s - 3, s - 3), fill=col + (255,)); w = max(3, s // 9)
    if ok: d.line([(s * .27, s * .52), (s * .44, s * .69), (s * .74, s * .34)], fill=(255, 255, 255, 255), width=w, joint="curve")
    else:
        d.line([(s * .32, s * .32), (s * .68, s * .68)], fill=(255, 255, 255, 255), width=w)
        d.line([(s * .68, s * .32), (s * .32, s * .68)], fill=(255, 255, 255, 255), width=w)
    return im


@functools.lru_cache(maxsize=32)
def row_spr(ok, txt, size):
    tx = title(txt, size, WARM_WHITE, "SemiBold"); s = int(size * 1.25)
    h = max(tx.height, s) + 18; w = s + 22 + tx.width + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(40, 18, 34, 200), outline=(GOLD if ok else (150, 80, 80)) + (170,), width=2)
    im.alpha_composite(mark(ok, s), (12, (h - s) // 2)); im.alpha_composite(tx, (s + 22, (h - tx.height) // 2))
    return im


def row(img, lt, t0, ok, txt, x, y, size=34, left=False):
    k = ease_io(seg(lt, t0, t0 + 0.5))
    if k <= 0: return
    spr = row_spr(ok, txt, size)
    put(img, spr, (x + spr.width / 2 if left else x) + (1 - k) * 40, y, 1.0, k)


@functools.lru_cache(maxsize=2)
def envelope(w):
    """Back and front-pocket layers of a kraft envelope."""
    h = int(w * 0.62); col = (196, 160, 112)
    back = Image.new("RGBA", (w, h), col + (255,)); ImageDraw.Draw(back).rectangle((0, 0, w - 1, h - 1), outline=(150, 115, 70, 255), width=3)
    front = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(front)
    d.polygon([(0, int(h * 0.25)), (w // 2, int(h * 0.62)), (w, int(h * 0.25)), (w, h), (0, h)], fill=(214, 178, 128, 255))
    d.line([(0, int(h * 0.25)), (w // 2, int(h * 0.62)), (w, int(h * 0.25))], fill=(160, 125, 80, 255), width=3)
    seal = title("ធៀបការ", int(w * 0.07), (150, 30, 60), "Bold"); front.alpha_composite(seal, ((w - seal.width) // 2, int(h * 0.70)))
    return back, front


def envelope_card(u, w):
    """Card rising out of the envelope; u = 0 (inside) .. 1 (out)."""
    back, front = envelope(w)
    card, _, _ = P.paper_card(int(w * 0.84))
    cw, chh = card.size; H2 = back.height + chh
    im = Image.new("RGBA", (max(w, cw), H2), (0, 0, 0, 0)); ox = (im.width - w) // 2
    im.alpha_composite(back, (ox, H2 - back.height))
    cy = int(H2 - back.height - (chh - back.height * 0.2) * u + back.height * 0.05)
    im.alpha_composite(card, ((im.width - cw) // 2, max(0, cy)))
    im.alpha_composite(front, (ox, H2 - front.height))
    return im


@functools.lru_cache(maxsize=2)
def flat_image(w):
    """A design-app export: just a flat picture of the card (no buttons, nothing live)."""
    src = P.clip_frame("tour", 3); src = src.crop((0, int(src.height * 0.12), src.width, int(src.height * 0.88)))
    im = src.resize((w, int(w * 1.3)), Image.LANCZOS).convert("RGBA")
    im = Image.blend(im, im.convert("L").convert("RGBA"), 0.35)
    fr = Image.new("RGBA", (im.width + 24, im.height + 24), (245, 240, 232, 255)); fr.alpha_composite(im, (12, 12))
    lab = title("invitation.png", 20, (90, 80, 80), "Regular"); fr.alpha_composite(lab, (18, fr.height - 40))
    return fr


@functools.lru_cache(maxsize=2)
def site_mock(w):
    """A half-built custom website: skeleton blocks + 'under construction'."""
    h = int(w * 0.62); im = Image.new("RGBA", (w, h), (238, 234, 230, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 50), fill=(210, 205, 200, 255))
    for i, (x0, y0, x1, y1) in enumerate(((30, 80, w * 0.55, 120), (30, 140, w * 0.45, 165), (30, 180, w * 0.5, 205),
                                          (w * 0.62, 80, w - 30, h * 0.62), (30, 240, w * 0.55, h - 40))):
        d.rounded_rectangle((x0, y0, x1, y1), 10, fill=(205, 200, 196, 255))
    for x in range(0, w, 60):    # hazard stripe
        d.polygon([(x, h - 26), (x + 30, h - 26), (x + 10, h), (x - 20, h)], fill=(240, 190, 40, 255))
    t = title("UNDER CONSTRUCTION", int(w * 0.04), (110, 90, 60), "SemiBold", 0.2); im.alpha_composite(t, ((w - t.width) // 2, int(h * 0.42)))
    return im


# ---------------------------------------------------------------- scenes
def w_hook(img, lt, c):
    img, k = lead(img, lt, (170, 120, 30), 0.5)
    u = ease_io(seg(lt, 0.4, 2.2))
    ew = 380 if HORIZ else 640
    ex, ey = ((470, 560) if HORIZ else (540, 900))
    put(img, envelope_card(u, ew), ex, ey, 0.9, k, -3)
    tq = pt(c, "W0", "ឌីជីថល")
    kp = ease_io(seg(lt, tq, tq + 0.8))
    if kp > 0:
        if HORIZ: phone(img, lt - tq, [("tour", 0)], 780, 520, k_in=kp, scale=0.7)
        else: phone(img, lt - tq, [("tour", 0)], 820, 820, k_in=kp, scale=0.6)
    tm = pt(c, "W0", "មិនដឹង")
    km = ease_io(seg(lt, tm, tm + 0.5))
    if km > 0:
        q = title("?", 150, GOLD, "Bold", 0.0, 1.4, GOLD)
        put(img, q, *((780, 170) if HORIZ else (830, 330)), 0.8 + 0.2 * km, km)
    caps(img, lt, 0.2, "FOR PRINT SHOPS", Y_SM)
    kh(img, lt, pt(c, "W0", "អតិថិជន"), "ធៀបក្រដាស + ធៀបឌីជីថល?", Y_BIG, 62 if HORIZ else 58, gcol=GOLD)
    kh(img, lt, tm, "អតិថិជនចង់បាន តែមិនដឹងធ្វើម៉េច", Y_L1, 40 if HORIZ else 38, col=CHAMPAGNE, glow=0.4)
    return img


def problem(img, lt, c, lid, spr, label, head, items):
    img, k = lead(img, lt, (110, 40, 60), 0.4)
    if HORIZ:
        put(img, spr, 560, 470, 1.0, k, -2)
        caps(img, lt, 0.2, label, Y_SM)
        kh(img, lt, 0.4, head, Y_BIG - 40, 56, col=WARM_WHITE, glow=0.6)
        for j, (w, txt) in enumerate(items): row(img, lt, pt(c, lid, w), False, txt, TX - 250, Y_L1 - 20 + j * 90, 34, left=True)
    else:
        put(img, spr, 540, 700, 1.0, k, -2)
        caps(img, lt, 0.2, label, Y_SM)
        kh(img, lt, 0.4, head, 1230, 54, col=WARM_WHITE, glow=0.6)
        for j, (w, txt) in enumerate(items): row(img, lt, pt(c, lid, w), False, txt, 170, 1370 + j * 115, 44, left=True)
    return img


def w_design(img, lt, c):
    img = problem(img, lt, c, "W1", flat_image(400 if HORIZ else 440), "GENERAL DESIGN APPS", "បានតែរូបភាពមួយ",
                  [("គ្មានការឆ្លើយតប", "គ្មានការឆ្លើយតប (RSVP)"), ("គ្មានបញ្ជីភ្ញៀវ", "គ្មានបញ្ជីភ្ញៀវ"), ("គ្មានឧបករណ៍", "គ្មានការគ្រប់គ្រង · តាមដាន")])
    return img


def w_custom(img, lt, c):
    win, bar = P.browser_chrome(*((640, int(640 * 0.62)) if HORIZ else (760, int(760 * 0.62))))
    win = win.copy(); win.paste(site_mock(win.width - 16), (8, bar + 8))
    return problem(img, lt, c, "W2", C.with_reflection(win, 8, 0.18, 0.14), "CUSTOM-BUILT WEBSITE", "ជួលគេធ្វើវេបសាយ?",
                   [("ថ្លៃ", "ថ្លៃ"), ("ចំណាយពេលយូរ", "ចំណាយពេលយូរ"), ("ពិបាកកែប្រែ", "ពិបាកកែប្រែ")])


# partner console footage (recorded by the e-invitation session); falls back to app clips until they exist
CROP = (240, 0, 1920, 1000)                       # drop the left nav; keeps canvas, dialogs, properties panel
for _k, _f, _t0, _t1, _sp, _cr in (("p11", "P11_studio_design.mp4", 1.0, 15.0, 2.0, (440, 0, 1920, 900)),
                                   ("p12", "P12_studio_templates.mp4", 0.3, 9.5, 1.4, CROP),
                                   ("p13", "P13_link_client.mp4", 3.0, 12.0, 3.4, CROP)):
    if (P.REC_P / _f).exists(): P.CLIPS[_k] = (P.REC_P / _f, _t0, _t1, _sp, _cr, 1100)
# privacy blurs (fractions of the cropped frame), active from a source time on
BLUR = {"p12": [(5.5, (0.64, 0.10, 0.74, 0.18))],                                   # template price in the preview
        "p13": [(8.6, (0.25, 0.42, 0.38, 0.64)), (8.6, (0.39, 0.51, 0.58, 0.59)),    # join QR + join link
                (8.6, (0.25, 0.70, 0.56, 0.76))]}
HAS = lambda k: k in P.CLIPS
STUDIO = "p11" if HAS("p11") else "p1"           # partner designing (Studio) / else partner template gallery
GALLERY = "p12" if HAS("p12") else "p1"
LINK = "p13" if HAS("p13") else "p3"


def sync_beam(img, lt, t0, a, b, col=(255, 90, 170)):
    """Light pulses travelling a -> b (console -> phone), showing a live sync."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = ease_io(seg(lt, t0, t0 + 0.5))
    if k <= 0: return img
    d.line([a, b], fill=col + (int(90 * k),), width=3)
    for j in range(3):
        u = ((lt - t0) * 0.8 + j / 3) % 1.0
        x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col + (int(230 * k),))
    img = C.add(img, lay.filter(ImageFilter.GaussianBlur(6)), 1.4)
    return C.add(img, lay.filter(ImageFilter.GaussianBlur(1)), 0.8)


def w_why(img, lt, c):
    img, k = lead(img, lt, (150, 20, 80), 0.5, W / 2, (520 if HORIZ else 620))
    tb = pt(c, "W3", "ទិញគំរូ")
    if HORIZ:
        browser(img, lt, [(STUDIO, 0), (GALLERY, tb)], 760, 480, 980, k, 1.0)
        kp = ease_io(seg(lt, tb, tb + 0.8))
        if kp > 0: phone(img, lt - tb, [("p9", 0)], 1360, 560, k_in=kp, scale=0.62)
        caps(img, lt, 0.2, "PARTNER STUDIO  ·  FOR YOUR SHOP", 140, x=W / 2)
        kh(img, lt, 0.3, "ហេតុអ្វីមិនប្រើ iInvited?", 860, 58, gcol=PINK_GLOW, x=W / 2, out_t=pt(c, "W3", "ឧបករណ៍") - 0.2)
        kh(img, lt, pt(c, "W3", "ឧបករណ៍"), "ឧបករណ៍រចនាស្អាតៗ សម្រាប់ហាង", 860, 52, col=GOLD, glow=0.9, gcol=GOLD, x=W / 2, out_t=tb - 0.3)
        kh(img, lt, tb, "ឬទិញគំរូស្រាប់ ស្អាតៗ", 860, 52, col=GOLD, glow=0.9, gcol=GOLD, x=W / 2)
    else:
        browser(img, lt, [(STUDIO, 0), (GALLERY, tb)], 540, 700, 1000, k, 1.0)
        kp = ease_io(seg(lt, tb, tb + 0.8))
        if kp > 0: phone(img, lt - tb, [("p9", 0)], 820, 1130, k_in=kp, scale=0.5)
        caps(img, lt, 0.2, "PARTNER STUDIO  ·  FOR YOUR SHOP", Y_SM)
        kh(img, lt, 0.3, "ហេតុអ្វីមិនប្រើ iInvited?", Y_BIG, 56, gcol=PINK_GLOW)
        kh(img, lt, pt(c, "W3", "ឧបករណ៍"), "ឧបករណ៍រចនាស្អាតៗ សម្រាប់ហាង", Y_L1, 42, col=GOLD, glow=0.9, gcol=GOLD, out_t=tb - 0.3)
        kh(img, lt, tb, "ឬទិញគំរូស្រាប់ ស្អាតៗ", Y_L1, 42, col=GOLD, glow=0.9, gcol=GOLD)
    return img


def w_features(img, lt, c):
    k = ease_slow(seg(lt, 0.0, 1.0))
    tg = pt(c, "W4", "ភ្ញៀវរហូតដល់")             # until here: console + client app side by side, live sync
    tm = pt(c, "W4", "ជ្រើសរើសតន្ត្រី")
    items = [("ហាង", "ហាង + ម្ចាស់ការ កែជាមួយគ្នា"), ("ភ្ញៀវរហូតដល់", "ភ្ញៀវរហូតដល់ ១,០០០ នាក់"),
             ("បង់ម្តង", "បង់ម្តង · គ្មានថ្លៃប្រចាំខែ"), ("កែប្រែបានគ្រប់ពេល", "កែប្រែឥតគិតថ្លៃ គ្រប់ពេល"), ("ជ្រើសរើសតន្ត្រី", "តន្ត្រី · ផែនទី · RSVP")]
    ko = 1 - ease_io(seg(lt, tg - 0.3, tg + 0.3))        # console fades out, phone moves to centre
    if HORIZ:
        img = C.glow_spot(img, 560, 470, 420, (150, 20, 80), 0.45 * k)
        if ko > 0:
            browser(img, lt, [(LINK, 0), (STUDIO, 2.5)], 470, 470, 640, k * ko, 1.0)
            img = sync_beam(img, lt, 0.8, (800, 470), (1010, 520)) if ko > 0.5 else img
        px = 1080 + (560 - 1080) * (1 - ko)
        phone(img, lt, [("p10", 0), ("map", tm), ("rsvp", tm + 1.4)], px, 520, k_in=k, scale=0.8 + 0.15 * (1 - ko))
        caps(img, lt, 0.2, "SHOP CONSOLE  +  CLIENT APP  ·  LIVE", 150 if ko > 0.5 else Y_SM, x=W / 2 if ko > 0.5 else TX)
        if ko < 1:
            for j, (w, txt) in enumerate(items): row(img, lt, max(pt(c, "W4", w), tg), True, txt, 960, 400 + j * 92, 34, left=True)
        else:
            row(img, lt, pt(c, "W4", "ហាង"), True, items[0][1], W / 2 - 230, 880, 36, left=True)
    else:
        img = C.glow_spot(img, 540, 640, 440, (150, 20, 80), 0.45 * k)
        if ko > 0:
            browser(img, lt, [(LINK, 0), (STUDIO, 2.5)], 540, 470, 980, k * ko, 1.0)
            img = sync_beam(img, lt, 0.8, (540, 760), (760, 860)) if ko > 0.5 else img
        px, py, sc = 540 + 250 * ko, 640 + 340 * ko, 0.72 - 0.24 * ko
        phone(img, lt, [("p10", 0), ("map", tm), ("rsvp", tm + 1.4)], px, py, k_in=k, scale=sc)
        caps(img, lt, 0.2, "SHOP CONSOLE  +  CLIENT APP  ·  LIVE", Y_SM - 60)
        for j, (w, txt) in enumerate(items): row(img, lt, pt(c, "W4", w), True, txt, 110, 1290 + j * 92 - 120 * (1 - ko), 40, left=True)
    return img


def w_qr(img, lt, c):
    card, (qx, qy), q = P.paper_card(520 if HORIZ else 600)
    cx, cy = ((400, 560) if HORIZ else (540, 1000))
    put(img, card, cx, cy, 0.85, 1.0 - 0.5 * ease_io(seg(lt, 1.8, 2.6)), -3)
    tq = pt(c, "W5", "ឃ្យូអា")
    kq = ease_io(seg(lt, tq, tq + 0.5)) * (1 - ease_io(seg(lt, 1.8, 2.4)))
    if kq > 0: img = glow_box(img, cx + qx * 0.85, cy + qy * 0.85, q * 0.6, q * 0.6, kq)
    ts = pt(c, "W5", "ស្កេន")
    u = seg(lt, ts - 0.4, ts + 0.6)
    if 0 < u < 1:
        x, y = cx + qx * 0.85, cy + qy * 0.85; hq = q * 0.85 / 2
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); yy = y - hq + 2 * hq * (0.5 - 0.5 * math.cos(u * 2 * math.pi))
        ImageDraw.Draw(lay).line((x - hq * 1.2, yy, x + hq * 1.2, yy), fill=(255, 80, 150, 255), width=5)
        img = C.add(img, lay.filter(ImageFilter.GaussianBlur(3)), 1.2)
    t1 = max(1.8, ts + 0.4)
    kp = ease_io(seg(lt, t1, t1 + 0.9))
    if HORIZ: phone(img, lt - t1, [("tour", 0)], 760, 520, k_in=kp, scale=0.9)
    else: phone(img, lt - t1, [("tour", 0)], 600, 760, k_in=kp, scale=0.85)
    caps(img, lt, 0.2, "PAPER  +  QR", Y_SM)
    kh(img, lt, 0.3, "ធៀបក្រដាស + QR", Y_BIG - (0 if HORIZ else 0), 60, gcol=GOLD, out_t=t1)
    kh(img, lt, t1 + 0.2, "ស្កេន ឃើញធៀបការឌីជីថលភ្លាម", Y_BIG, 50 if HORIZ else 46, gcol=PINK_GLOW)
    return img


def cta(img, lt, c):
    k = ease_slow(seg(lt, 0.0, 1.2))
    lx, ly = ((W / 2, 280) if HORIZ else (540, 540))
    img = C.glow_spot(img, lx, ly, 300, (200, 20, 100), 0.6 * k)
    put(img, R.logo(200 if HORIZ else 280), lx, ly + 20 * (1 - k), 1.0, k)
    kh(img, lt, 0.2, "សាកសួរព័ត៌មានបន្ថែម", 480 if HORIZ else 860, 62, x=W / 2)
    tu = 0.9
    blur_in(img, title(P.URL, 60 if HORIZ else 58, PINK_TXT, "SemiBold", 0.02, 1.4, PINK_GLOW), W / 2, 600 if HORIZ else 1000,
            ease_io(seg(lt, tu, tu + 1.0)), 22, 20)
    tp = pt(c, "CTA", "សូន្យ")
    blur_in(img, title(f"{contact.PHONE_LABEL_KH}  {contact.PHONE}", 40, WARM_WHITE, "SemiBold", 0.0, 0.6), W / 2,
            720 if HORIZ else 1130, ease_io(seg(lt, tp, tp + 0.8)), 18, 16)
    te = pt(c, "CTA", "អ៊ីមែល")
    blur_in(img, title(contact.EMAIL_TECH, 40, CHAMPAGNE, "SemiBold", 0.02, 0.6), W / 2, 800 if HORIZ else 1220,
            ease_io(seg(lt, te, te + 0.8)), 18, 16)
    img = C.sparks(img, lt, tu, W / 2, 600 if HORIZ else 1000, 30, 2.0, seed=21, spread=0.8)
    return img


P.SCENES = {"w_hook": w_hook, "w_design": w_design, "w_custom": w_custom, "w_why": w_why,
            "w_features": w_features, "w_qr": w_qr, "cta": cta}


# ---------------------------------------------------------------- lighting: lens flares, sweeps, light rays
@functools.lru_cache(maxsize=4)
def _flare_core(r):
    """Hot core + soft halo + 6-point starburst (RGBA, additive)."""
    n = r * 4; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n // 2
    d.ellipse((c - r, c - r, c + r, c + r), fill=(255, 170, 120, 70))
    for j in range(6):
        a = math.pi * j / 6; dx, dy = math.cos(a) * r * 1.9, math.sin(a) * r * 1.9
        d.line([(c - dx, c - dy), (c + dx, c + dy)], fill=(255, 230, 200, 150), width=max(2, r // 30))
    im = im.filter(ImageFilter.GaussianBlur(r / 10))
    d = ImageDraw.Draw(im); q = r // 5; d.ellipse((c - q, c - q, c + q, c + q), fill=(255, 250, 240, 255))
    return im.filter(ImageFilter.GaussianBlur(r / 14))


@functools.lru_cache(maxsize=4)
def _streak(w, h):
    """Anamorphic horizontal streak."""
    im = Image.new("RGBA", (w, h * 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(w):
        a = (1 - abs(i - w / 2) / (w / 2)) ** 2.2
        d.line([(i, h * 4 - h // 2), (i, h * 4 + h // 2)], fill=(255, 150, 200, int(230 * a)))
    return im.filter(ImageFilter.GaussianBlur(h * 0.9))


def lens_flare(img, x, y, k, size=1.0):
    if k <= 0.01: return img
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    core = _flare_core(int(90 * size)); lay.alpha_composite(core, (int(x - core.width / 2), int(y - core.height / 2)))
    st = _streak(int(W * 0.9 * size), int(10 * size)); lay.alpha_composite(st, (int(x - st.width / 2), int(y - st.height / 2)))
    d = ImageDraw.Draw(lay); cx, cy = W / 2, H / 2
    for f, r, col in ((0.45, 26, (120, 200, 255)), (0.8, 54, (255, 120, 190)), (1.25, 18, (255, 220, 140)), (1.6, 90, (150, 110, 255))):
        gx, gy = x + (cx - x) * 2 * f, y + (cy - y) * 2 * f; rr = r * size
        d.ellipse((gx - rr, gy - rr, gx + rr, gy + rr), fill=col + (40,), outline=col + (70,), width=2)
    a = np.asarray(lay, np.float32); a[..., 3] *= k
    return C.add(img, Image.fromarray(a.astype(np.uint8), "RGBA"), 1.0)


@functools.lru_cache(maxsize=2)
def _rays(n):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    rng = np.random.default_rng(4)
    for j in range(18):
        a = 2 * math.pi * j / 18 + rng.uniform(-0.1, 0.1); w = rng.uniform(0.03, 0.07)
        d.polygon([(c, c), (c + math.cos(a - w) * c, c + math.sin(a - w) * c), (c + math.cos(a + w) * c, c + math.sin(a + w) * c)],
                  fill=(255, 190, 150, int(rng.uniform(40, 90))))
    m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).ellipse((0, 0, n, n), fill=255)
    im.putalpha(Image.fromarray((np.asarray(im.getchannel("A"), np.float32) * np.asarray(m.filter(ImageFilter.GaussianBlur(n / 6)), np.float32) / 255).astype(np.uint8)))
    return im.filter(ImageFilter.GaussianBlur(n / 120))


def light_rays(img, cx, cy, t, k, n=None):
    if k <= 0.01: return img
    n = n or int(max(W, H) * 1.1)
    spr = _rays(n).rotate(t * 4 % 360, resample=Image.BILINEAR)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); lay.alpha_composite(spr, (int(cx - n / 2), int(cy - n / 2)))
    a = np.asarray(lay, np.float32); a[..., 3] *= k * 0.55
    return C.add(img, Image.fromarray(a.astype(np.uint8), "RGBA"), 1.0)


def accents(sc, c):
    """(time, x, y, size) accent flares on key reveals per scene."""
    big = Y_BIG if not HORIZ else 860
    if sc == "w_hook": return [(pt(c, "W0", "មិនដឹង"), *((780, 170) if HORIZ else (830, 330)), 0.8)]
    if sc == "w_why": return [(0.3, W / 2, (860 if HORIZ else Y_BIG), 1.1), (pt(c, "W3", "ទិញគំរូ"), *((1360, 300) if HORIZ else (800, 760)), 0.8)]
    if sc == "w_features": return [(pt(c, "W4", "ភ្ញៀវរហូតដល់"), *((560, 200) if HORIZ else (540, 330)), 0.9)]
    if sc == "w_qr": return [(pt(c, "W5", "ស្កេន") + 0.4, *((760, 300) if HORIZ else (600, 420)), 1.0)]
    if sc == "cta": return [(0.9, W / 2, (600 if HORIZ else 1000), 1.3), (0.2, W / 2, (280 if HORIZ else 540), 0.9)]
    return []


RAYS = {"w_why": lambda: (W / 2, 480 if HORIZ else 560), "w_features": lambda: ((560, 470) if HORIZ else (540, 640)),
        "cta": lambda: ((W / 2, 280) if HORIZ else (540, 540)), "w_qr": lambda: ((760, 520) if HORIZ else (600, 760))}
_orig_scene_frame = P.scene_frame


def scene_frame(i, gt, tl):
    img = _orig_scene_frame(i, gt, tl).convert("RGBA")
    c = tl[i]; lt = gt - c["start"]; sc = LINES[i]["scene"]
    if sc in RAYS: img = light_rays(img, *RAYS[sc](), gt, ease_slow(seg(lt, 0.0, 1.5)))
    u = seg(lt, -0.35, 0.95)                                   # flare sweep across each scene change
    if 0 < u < 1 and i > 0: img = lens_flare(img, -0.2 * W + 1.4 * W * ease_io(u), H * (0.28 if not HORIZ else 0.32), math.sin(math.pi * u), 1.2)
    for t0, x, y, sz in accents(sc, c):
        v = seg(lt, t0 - 0.1, t0 + 1.1)
        if 0 < v < 1: img = lens_flare(img, x, y, math.sin(math.pi * v) ** 1.5, sz)
    return img.convert("RGB")


P.scene_frame = scene_frame


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        if i > 0: out.append((s0 - R.XF / 2, "whoosh", -13))
        out.append((s0 + c["vs"], "pop", -16))
        if sc == "w_hook": out += [(s0 + 0.5, "swipe", -15), (s0 + pt(c, lid, "មិនដឹង"), "ding", -14)]
        if sc == "w_design": out += [(s0 + pt(c, lid, w), "tick", -13) for w in ("គ្មានការឆ្លើយតប", "គ្មានបញ្ជីភ្ញៀវ", "គ្មានឧបករណ៍")]
        if sc == "w_custom": out += [(s0 + pt(c, lid, w), "tick", -13) for w in ("ថ្លៃ", "ចំណាយពេលយូរ", "ពិបាកកែប្រែ")]
        if sc == "w_why": out += [(s0 + 0.3, "sparkle", -11), (s0 + pt(c, lid, "ទិញគំរូ"), "swipe", -15)]
        if sc == "w_features": out += [(s0 + pt(c, lid, w), "ding", -15) for w in ("ហាង", "ភ្ញៀវរហូតដល់", "បង់ម្តង", "កែប្រែបានគ្រប់ពេល", "ជ្រើសរើសតន្ត្រី")]
        if sc == "w_qr": out += [(s0 + pt(c, lid, "ស្កេន") - 0.4, "tick", -12), (s0 + pt(c, lid, "ស្កេន") + 0.4, "sparkle", -12)]
        if sc == "cta": out += [(s0 + 0.1, "riser", -16), (s0 + 0.9, "sparkle", -9)]
    return out


P.cues = cues

# ---------------------------------------------------------------- 4:5 feed version (FOURFIVE=1)
# Renders the 9:16 frame, keeps its content band (y 130..1690) and fits it into 1080x1350 over a blurred fill.
FOURFIVE = bool(os.environ.get("FOURFIVE")) and not HORIZ
BAND = (100, 1730)


def frame_45(gt, tl):
    f = P.frame_at(gt, tl)
    band = f.crop((0, BAND[0], W, BAND[1]))
    s = 1350 / band.height; bw = int(W * s)
    fill = f.crop((0, 285, W, 1635)).filter(ImageFilter.GaussianBlur(40))
    fill = Image.blend(fill, Image.new("RGB", fill.size, (0, 0, 0)), 0.35)
    fg = band.resize((bw, 1350), Image.LANCZOS)
    m = Image.new("L", fg.size, 255); d = ImageDraw.Draw(m)
    for x in range(40): d.line([(x, 0), (x, 1350)], fill=int(255 * x / 40)); d.line([(bw - 1 - x, 0), (bw - 1 - x, 1350)], fill=int(255 * x / 40))
    fill.paste(fg, ((1080 - bw) // 2, 0), m)
    return fill


if FOURFIVE:
    R.W, R.H = 1080, 1350
    R.frame_at = frame_45

if __name__ == "__main__":
    if FOURFIVE and os.environ.get("STILLS"):
        P.ensure_clips(); clips = R.load_vo(); tl, total = R.timeline(clips)
        out = P.D / "out" / "stills_WhyiInvited_4x5"; out.mkdir(parents=True, exist_ok=True)
        for i, c in enumerate(tl):
            frame_45(c["start"] + c["dur"] * 0.85, tl).save(out / f"{LINES[i]['id']}_85.jpg", quality=85)
        print("stills ->", out)
    elif FOURFIVE:
        base = P.PIECE; P.PIECE = base + "_4x5"   # own tmp dir; never overwrites the 9:16 file
        P.main()
        (P.OUT_DIR / f"iInvited_Partner_{P.PIECE}_9x16_KH.mp4").rename(P.OUT_DIR / f"iInvited_Partner_{base}_4x5_KH.mp4")
    else:
        P.main()
