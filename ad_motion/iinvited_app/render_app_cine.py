"""iInvited "why install the app" ad: motion style 3 `cinematic` version (same VO, footage, timing and SFX as render_app.py).

cd ad_motion && ../.venv/bin/python iinvited_app/render_app_cine.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python iinvited_app/render_app_cine.py -> 16:9 (letterboxed)
  STILLS=1 [ONLY=..] [PCTS=..] -> iinvited_app/out/stills_<fmt>/   (no captions: user asked for none)
Overrides render_lib's scenes / frame_at at module level, so the spawned render workers get them too.
"""
import math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "cinematic")]
import render_app as A  # noqa: E402  (sets up render_lib overrides, clips, cues)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402

R = A.R
W, H, HORIZ = A.W, A.H, A.HORIZ
A.OUT_NAME = "iInvited_WhyApp_cine"
if HORIZ:
    PH = (600, 520); PW = 360; TX = 1330; Y_SM = 300; Y_BIG = 430; Y_L1 = 560; Y_L2 = 640; Y_L3 = 720
else:
    PH = (540, 850); PW = 520; TX = 540; Y_SM = 215; Y_BIG = 1530; Y_L1 = 1625; Y_L2 = 1625; Y_L3 = 1625
IH = int(PW * 2622 / 1206)
PINK_TXT = (255, 90, 160)


def pt(c, lid, p): return A.pt(c, lid, p)


def stitle(img, lt, t0, txt, y, size=34, x=None, col=CHAMPAGNE, tracking=0.3, dur=0.9, out_t=None):
    k = ease_io(seg(lt, t0, t0 + dur))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    blur_in(img, title(txt, size, col, "Regular", tracking), x or TX, y, k)


def big(img, lt, t0, txt, y, size=96, x=None, col=WARM_WHITE, glow=1.2, gcol=PINK_GLOW, out_t=None):
    k = ease_io(seg(lt, t0, t0 + 1.0))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    blur_in(img, title(txt, size, col, "SemiBold", 0.02, glow, gcol), x or TX, y, k, 22, 20)


def phone_at(img, lt, segs, k_in=1.0, yaw=0.0):
    key, st = segs[0]
    for kk, s in segs:
        if lt >= s: key, st = kk, s
    scr = A.clip_frame(key, (lt - st) * A.FPS)
    spr = C.phone(scr, PW, (lt * 0.18) % 1.6)
    if yaw: spr = C.tilt(spr, yaw)
    full = C.with_reflection(spr, 8, 0.22, 0.18)
    put(img, full, PH[0], PH[1] + (full.height - spr.height) / 2 + (1 - k_in) * 90, 1.0, k_in)


def screen_xy(fx, fy): return PH[0] + (fx - 0.5) * PW, PH[1] + (fy - 0.5) * IH


def lead_in(img, lt, col=(150, 20, 80), s=0.5):
    k = ease_slow(seg(lt, 0.0, 1.2))
    return C.glow_spot(img, PH[0], PH[1] - IH * 0.1, PW * 1.3, col, s * k), k


def word_list(img, lt, items, y0):
    """Tracked caps words appearing one by one (16:9: a column; 9:16: two centred rows)."""
    for i, (txt, t0) in enumerate(items):
        if HORIZ: x, y = TX + (-170 if i % 2 == 0 else 170), y0 + (i // 2) * 80
        else: x, y = 540 + (i % 3 - 1) * 320, y0 + (i // 3) * 64
        stitle(img, lt, t0, txt, y, 32 if HORIZ else 34, x=x)


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    img, k = lead_in(img, lt)
    tb = pt(c, lid, "អាយអ៊ីនវ៉ៃធីត")
    phone_at(img, lt, [("browse", 0), ("named", pt(c, lid, "ផ្ញើ")), ("map", pt(c, lid, "ផែនទី") - 0.1),
                       ("aba", pt(c, lid, "ឃ្យូអា") - 0.1), ("wish", pt(c, lid, "ការជូនពរ") - 0.1)], k, 6 * (1 - k))
    stitle(img, lt, pt(c, lid, "រៀបការ"), "WEDDING  ·  PARTY", Y_SM, 34)
    items = [("DESIGN", "ធ្វើសំបុត្រ"), ("SEND", "ផ្ញើ"), ("RSVP", "ដឹងថា"), ("MAP", "ផែនទី"), ("GIFT QR", "ឃ្យូអា"), ("WISHES", "ការជូនពរ")]
    word_list(img, lt, [(t, pt(c, lid, p)) for t, p in items], (Y_BIG - 40) if HORIZ else 1490)
    if HORIZ: big(img, lt, tb, "iInvited", 800, 120, col=PINK_TXT, glow=1.4)
    else:
        big(img, lt, tb, "iInvited", 1650, 110, col=PINK_TXT, glow=1.4)
    img = C.sparks(img, lt, tb, *((TX, 800) if HORIZ else (540, 1650)), 26, 1.8, seed=4, spread=0.6)
    return img


def s_animate(img, lt, c):
    lid = "01"
    img, k = lead_in(img, lt, (170, 30, 90), 0.55)
    phone_at(img, lt, [("animate", 0), ("animate2", A.clip_dur("animate"))], k)
    stitle(img, lt, 0.2, "NEW  ·  ONE TAP", Y_SM)
    big(img, lt, 0.5, "Animate", Y_BIG, 104, glow=1.3)
    tm = pt(c, lid, "តន្ត្រី")
    stitle(img, lt, tm, "MUSIC  ·  PETALS  ·  BUTTERFLIES", Y_L1 if HORIZ else 1625, 30 if HORIZ else 30)
    img = C.sparks(img, lt, pt(c, lid, "ផ្កាធ្លាក់"), PH[0], PH[1] - IH * 0.2, 30, 2.0, seed=11, col=(255, 150, 190), spread=0.9)
    # tap pulse on the Animate button
    u = seg(lt, 0.45, 1.0)
    if 0 < u < 1:
        x, y = screen_xy(0.21, 0.935); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); r = 16 + 46 * u
        ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), outline=(255, 120, 180, int(255 * (1 - u))), width=6)
        img = C.add(img, lay.filter(ImageFilter.GaussianBlur(2)), 1.0)
    return img


def s_personal(img, lt, c):
    lid = "02"
    tn = pt(c, lid, "មានឈ្មោះ")
    img, k = lead_in(img, lt)
    phone_at(img, lt, [("send", 0), ("named", tn - 0.2)], k)
    stitle(img, lt, 0.2, "A PERSONAL LINK FOR EVERY GUEST", Y_SM, 30 if not HORIZ else 32)
    kn = ease_io(seg(lt, tn + 0.3, tn + 1.0))
    if kn > 0:                                             # warm glow around the guest-name pill on the cover
        x, y = screen_xy(A.NAME_PILL[0], A.NAME_PILL[1]); w2, h2 = PW * A.NAME_PILL[2], PW * 0.075
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((x - w2, y - h2, x + w2, y + h2), int(h2), outline=GOLD + (int(255 * kn),), width=6)
        img = C.add(img, lay.filter(ImageFilter.GaussianBlur(3)), 1.0)
        img = C.glow_spot(img, x, y, w2 * 1.2, (255, 170, 80), 0.35 * kn)
    big(img, lt, tn + 0.3, "Their name on it.", Y_BIG, 84 if HORIZ else 80, glow=1.0, gcol=GOLD)
    stitle(img, lt, pt(c, lid, "តេឡេក្រាម"), "TELEGRAM  ·  FACEBOOK", Y_L1 if HORIZ else 1625, 30)
    stitle(img, lt, pt(c, lid, "ដោយមិនចាំបាច់"), "NO APP NEEDED", Y_L2 + (60 if HORIZ else 70), 34, col=WARM_WHITE)
    return img


def s_rsvp(img, lt, c):
    lid = "03"
    t_conf = A.clip_dur("rsvp"); t_ov = t_conf + 0.9
    img, k = lead_in(img, lt, (40, 120, 90), 0.45)
    phone_at(img, lt, [("rsvp", 0), ("confirm", t_conf), ("overview", t_ov)], k)
    stitle(img, lt, 0.2, "ONLINE RSVP", Y_SM)
    stitle(img, lt, t_conf, "GOING  ·  2 PEOPLE", Y_L1 if HORIZ else 1625, 30, col=(150, 235, 180), out_t=None if HORIZ else t_ov - 0.3)
    n = int(round(17 * ease_slow(seg(lt, t_ov, t_ov + 1.4))))
    if lt >= t_ov:
        big(img, lt, t_ov, f"{n} coming", Y_BIG, 104, glow=1.2, gcol=(80, 220, 140))
    stitle(img, lt, pt(c, lid, "មិនបាច់តេ"), "NO MORE PHONE CALLS", (Y_L2 + 60) if HORIZ else 1625, 32)
    return img


def s_gift(img, lt, c):
    lid = "04"
    img, k = lead_in(img, lt, (170, 120, 30), 0.5)
    phone_at(img, lt, [("aba", 0)], k)
    stitle(img, lt, 0.2, "GIFTS, RIGHT ON THE INVITATION", Y_SM, 30 if not HORIZ else 32)
    big(img, lt, 0.5, "Gift QR", Y_BIG, 110, glow=1.3, gcol=GOLD)
    stitle(img, lt, pt(c, lid, "ស្កេន"), "KHQR  ·  ABA  ·  WING  ·  BAKONG", Y_L1 if HORIZ else 1625, 30)
    ts = pt(c, lid, "សុវត្ថិភាព")
    if HORIZ: stitle(img, lt, ts, "SAFE", Y_L3, 34, col=WARM_WHITE)
    img = C.sparks(img, lt, ts, *((TX, Y_BIG) if HORIZ else (540, 1530)), 22, 1.6, seed=9, spread=0.5)
    return img


def s_close(img, lt, c):
    td = pt(c, "05", "ទាញយក")
    k = ease_io(seg(lt, 0.0, 0.8))
    bg = A.couple_layer(lt, c["dur"], (10, 4, 8))
    bg = A.bottom_fade(bg, 560 if HORIZ else 1000, 1000 if HORIZ else 1300, (8, 3, 6), 0.9)
    img = Image.blend(img.convert("RGB"), bg.convert("RGB"), k).convert("RGBA")
    if HORIZ:
        stitle(img, lt, c["vs"], "FREE TEMPLATES TO START", 770, 28, x=420)
        big(img, lt, td - 0.1, "iInvited", 860, 110, x=420, col=PINK_TXT, glow=1.4)
        put(img, R.logo(120), 150, 860, 1.0, ease_slow(seg(lt, td - 0.2, td + 0.8)))
        pos = [(1180, 860), (1550, 860)]; bw = 330; cy = 965
    else:
        stitle(img, lt, c["vs"], "FREE TEMPLATES TO START", 1180, 32)
        big(img, lt, td - 0.1, "iInvited", 1310, 124, x=620, col=PINK_TXT, glow=1.4)
        put(img, R.logo(140), 300, 1310, 1.0, ease_slow(seg(lt, td - 0.2, td + 0.8)))
        pos = [(540, 1470), (540, 1600)]; bw = 360; cy = 1700
    for i, (bd, p) in enumerate(zip(R.badges(), pos)):
        kb = ease_slow(seg(lt, td + 0.2 + i * 0.2, td + 1.1 + i * 0.2))
        put(img, bd.convert("RGBA").resize((bw, int(bw * bd.height / bd.width))), p[0], p[1], 1.0, kb, 8 * (1 - kb))
    img = C.sparks(img, lt, td, *((420, 860) if HORIZ else (620, 1310)), 30, 2.0, seed=21, spread=0.8)
    stitle(img, lt, td + 0.7, f"{A.contact.PHONE_LABEL.upper()}  {A.contact.PHONE}   ·   {A.contact.EMAIL}",
           cy, 22, x=W / 2 if HORIZ else 540, tracking=0.12)
    return img


SCENES = {"hook": s_hook, "animate": s_animate, "personal": s_personal, "rsvp": s_rsvp, "gift": s_gift, "close": s_close}


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt)
    img = SCENES[R.LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (255, 120, 60), 0.3)
    zoom = 1.0 + 0.045 * ease_io(lt / c["dur"])
    return C.camera(img.convert("RGB"), zoom, W / 2, H / 2, rot=0.4 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.35 if b in (1, 5) else 0.0)
    if gt < 0.8: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.8))
    return Image.fromarray(C.finish(img, int(gt * A.FPS))).convert("RGB")


R.SCENES = SCENES
R.frame_at = frame_at
R.TRANS = {i: "wipe" for i in range(1, 6)}        # SFX: a whoosh on every dissolve

if __name__ == "__main__":
    A.main()
