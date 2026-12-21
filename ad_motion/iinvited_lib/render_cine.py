"""iInvited "My Library" ad — motion style 3 `cinematic` (same VO / timing / assets / SFX as render_lib.py).

cd ad_motion && ../.venv/bin/python iinvited_lib/render_cine.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python iinvited_lib/render_cine.py -> 16:9 (letterboxed, subtitles in the bar)
  STILLS=1 [PCTS=0.3,0.8] [ONLY=00,03] -> iinvited_lib/out/stills_<fmt>_cine/
Overrides render_lib's scenes / frame_at at module level, so spawned render workers (which re-import this file as
__mp_main__) get them too.
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "cinematic")]
import render_lib as L  # noqa: E402
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_out, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402

W, H, HORIZ = L.W, L.H, L.HORIZ
L.SUFFIX = "_cine"
if HORIZ:
    PH = (600, 540); PW = 360; TX = 1330; TY = 260; CAP_Y = 1040
else:
    PH = (540, 880); PW = 520; TX = 540; TY = 230; CAP_Y = 1600
IH = int(PW * 2622 / 1206)


def phrase(lid, p, c): return c["vs"] + L.phrase_t(lid, p, c["vo"])


@functools.lru_cache(maxsize=64)
def phone_spr(name, sheen_q=0, dim_q=10):
    return C.phone(L.screen(name), PW, sheen_q / 20, dim_q / 10)


def phone_at(img, name, cx, cy, lt, alpha=1.0, scale=1.0, yaw=0.0, refl=True, dim=1.0):
    spr = phone_spr(name, int((lt * 0.18 % 1.6) * 20), int(round(dim * 10)))
    if yaw: spr = C.tilt(spr, yaw)
    if refl: spr = C.with_reflection(spr, 8, 0.28, 0.2)
    off = (spr.height - phone_spr(name).height) / 2 * scale if refl else 0
    put(img, spr, cx, cy + off, scale, alpha)


def stitle(img, lt, t0, txt, y, size=40, x=None, col=CHAMPAGNE, tracking=0.32, dur=1.0, weight="Regular", glow=0.0):
    blur_in(img, title(txt, size, col, weight, tracking, glow), x or TX, y, ease_io(seg(lt, t0, t0 + dur)))


def big(img, lt, t0, txt, y, size=96, x=None, col=WARM_WHITE, glow=1.2, dur=1.1, gcol=PINK_GLOW):
    blur_in(img, title(txt, size, col, "SemiBold", 0.02, glow, gcol), x or TX, y, ease_io(seg(lt, t0, t0 + dur)), 22, 20)


# ---------------------------------------------------------------- scenes  (return the image: additive light makes new ones)
# hook items: (x, y, depth, rot, kind, target screenshot pixel in the photos screen)
_T = lambda c_, r_: (L.CX[c_] + L.TW / 2, L.RY[r_] + L.TW / 2)
HOOK = ([(250, 300, 0.95, -6, "p1", _T(1, 1)), (960, 290, 1.0, 5, "p2", _T(0, 2)), (240, 780, 0.9, -4, "p3", _T(2, 1)),
         (960, 790, 0.95, 6, "music", (603, 420)), (1190, 545, 1.0, -5, "font", (603, 420))] if HORIZ else
        [(185, 520, 0.95, -6, "p1", _T(1, 1)), (895, 480, 1.0, 5, "p2", _T(0, 2)), (175, 990, 0.9, -4, "p3", _T(2, 1)),
         (905, 1020, 0.95, 6, "music", (603, 420)), (540, 1440, 1.0, -4, "font", (603, 420))])
HOOK_SZ = 250 if HORIZ else 270
FLY = 0.85                                                           # seconds of flight
HOOK_PHONE = 0.68                                                    # phone starts pushed back, camera moves in at the end


def hook_flights(c):
    tp, ts, tf = (phrase("00", p, c) for p in ("រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"))
    return [tp + 0.15, tp + 0.5, tp + 0.85, ts + 0.3, tf + 0.3]       # when each item leaves for the phone


def hook_scale(lt, c):
    return HOOK_PHONE + (1 - HOOK_PHONE) * ease_io(seg(lt, c["dur"] - 1.3, c["dur"] + 0.25))


def s_hook(img, lt, c):
    fl = hook_flights(c); hs = hook_scale(lt, c); s = PW / 1206 * hs
    k = ease_slow(seg(lt, 0.0, 1.2))
    img = C.glow_spot(img, PH[0], PH[1] - IH * 0.1 * hs, PW * 1.3 * hs, (150, 20, 80), 0.5 * k)
    phone_at(img, "photos", PH[0], PH[1] + (1 - k) * 120, lt, alpha=k, scale=hs, yaw=6 * (1 - k))
    for t1 in fl:                                                     # landing pulses
        u = seg(lt, t1 + FLY - 0.05, t1 + FLY + 0.6)
        if 0 < u < 1:
            i = fl.index(t1); px, py = HOOK[i][5]
            x, y = PH[0] + (px - 603) * s, PH[1] + (py - 1311) * s
            img = C.glow_spot(img, x, y, 140, GOLD, 0.6 * (1 - u))
            img = C.sparks(img, lt, t1 + FLY, x, y, 12, 0.9, seed=i + 3, spread=0.3)
    arc = 150 if HORIZ else 200
    for i in sorted(range(5), key=lambda i: HOOK[i][2]):
        x, y, z, r, kind, (px, py) = HOOK[i]
        t1 = fl[i]
        appear = ease_slow(seg(lt, 0.15 + i * 0.12, 1.0 + i * 0.12))
        focus = ease_slow(seg(lt, t1 - 0.6, t1))                    # sharpens just before it leaves
        f = seg(lt, t1, t1 + FLY)
        if f >= 1: continue
        e = ease_io(f)
        tx, ty = PH[0] + (px - 603) * s, PH[1] + (py - 1311) * s
        bob = (1 - e) * 10 * math.sin(lt * 0.9 + i * 1.3)
        path = lambda ee: (x + (tx - x) * ee, y + (ty - y) * ee - math.sin(ee * math.pi) * arc)
        fx, fy = path(e); fy += bob
        if f > 0:                                                     # light trail
            pts = [path(ease_io(max(0.0, f - d))) for d in (0.18, 0.12, 0.06, 0.0)]
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).line(pts, fill=GOLD + (int(210 * (1 - e * 0.6)),), width=8, joint="curve")
            img = C.bloom(img, lay, 9, 1.1)
        target = (L.TW * s) / HOOK_SZ if kind.startswith("p") else 0.22
        sc = z * (0.9 + 0.1 * focus) * (1 - e) + target * e
        put(img, C.photo_card(L.tile(kind), HOOK_SZ), fx, fy, sc, appear * (0.55 + 0.45 * focus) * (1 - seg(f, 0.88, 1.0)),
            (1 - focus) * 5 * (1 - e), r * (1 - e))
    tp = fl[0] - 0.15; ts = fl[3] - 0.3; tf = fl[4] - 0.3
    for j, (txt, t0) in enumerate((("YOUR PHOTOS", tp), ("YOUR SONG", ts), ("YOUR FONT", tf))):
        out_ = 1 - seg(lt, c["dur"] - 0.9, c["dur"] - 0.2)
        if HORIZ: blur_in(img, title(txt, 34, CHAMPAGNE, "Regular", 0.32), 1580, 470 + j * 62, ease_io(seg(lt, t0, t0 + 1.0)), alpha=out_)
        else: blur_in(img, title(txt, 36, CHAMPAGNE, "Regular", 0.32), W / 2, 150 + j * 58, ease_io(seg(lt, t0, t0 + 1.0)), alpha=out_)
    return img


def s_library(img, lt, c):
    tl = phrase("01", "បណ្ណាល័យ", c)
    img = C.glow_spot(img, PH[0], PH[1] - IH * 0.1, PW * 1.3, (150, 20, 80), 0.5 + 0.2 * ease_io(seg(lt, tl, tl + 0.8)))
    phone_at(img, "photos", PH[0], PH[1], lt)
    if HORIZ:
        stitle(img, lt, c["vs"], "ALL IN ONE PLACE", TY + 40, 34)
        put(img, L.logo(130), TX, 470, 1.0, ease_io(seg(lt, tl - 0.3, tl + 0.6)))
        big(img, lt, tl, "My Library", 640, 100)
    else:
        stitle(img, lt, c["vs"], "ALL IN ONE PLACE", 150, 34)
        big(img, lt, tl, "My Library", 255, 88)
    return img


TABS = [("PHOTOS", "photos", "រូបថត"), ("VIDEOS", "videos", "វីដេអូ"), ("FONTS", "fonts", "ពុម្ពអក្សរ"), ("MUSIC", "music", "តន្ត្រី")]


def s_tabs(img, lt, c):
    ts = [phrase("02", t[2], c) - 0.1 for t in TABS]
    act = max([i for i, t in enumerate(ts) if lt >= t] or [0])
    tg = phrase("02", "ឥតគិតថ្លៃ", c) - 0.1
    gk = ease_io(seg(lt, tg, tg + 0.8))
    yaw = 7 * math.sin(lt * 0.5)
    img = C.glow_spot(img, PH[0], PH[1], PW * 1.2, (120, 16, 64), 0.5)
    k = ease_io(seg(lt, ts[act], ts[act] + 0.45)) if act > 0 else 1.0
    dim = 1 - 0.75 * gk
    if k < 1: phone_at(img, TABS[act - 1][1], PH[0], PH[1], lt, 1.0, yaw=yaw, dim=dim)
    phone_at(img, TABS[act][1], PH[0], PH[1], lt, k, yaw=yaw, dim=dim)
    # tab names: active one bright with a gold underline
    for i, (lab, _, _) in enumerate(TABS):
        if HORIZ: x, y = TX - 330 + i * 220, TY
        else: x, y = 150 + i * 260, 160
        on = i == act and lt >= ts[0]
        a = ease_io(seg(lt, ts[i] - 0.1, ts[i] + 0.5)) * (1 - 0.6 * gk)
        put(img, title(lab, 30, GOLD if on else CHAMPAGNE, "Medium" if on else "Light", 0.28, 0.8 if on else 0), x, y,
            1.0, a * (1.0 if on else 0.55))
        if on:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).line((x - 60, y + 32, x + 60, y + 32), fill=GOLD + (int(255 * a),), width=3)
            img = C.bloom(img, lay, 4, 1.0); img.alpha_composite(lay)
    # 1 GB FREE
    if gk > 0:
        cy = (560 if HORIZ else 900); cx = (TX if HORIZ else W / 2)
        blur_in(img, title("1 GB", 230 if HORIZ else 250, (255, 226, 170), "Bold", 0.0, 1.6, GOLD), cx, cy, gk, 30, 30)
        blur_in(img, title("FREE", 64, WARM_WHITE, "Light", 0.6, 1.0, PINK_GLOW), cx, cy + (170 if HORIZ else 185),
                ease_io(seg(lt, tg + 0.3, tg + 1.1)))
        img = C.sparks(img, lt, tg + 0.15, cx, cy, 34, 1.8, seed=4)
    return img


@functools.lru_cache(maxsize=32)
def invite_card(w, ph_q, mu_q, fo_q):
    """Dark-luxe invitation: plum card, gold frame, round couple photo, gold Khmer names, music line."""
    ph, mu, fo = ph_q / 10, mu_q / 10, fo_q / 10
    h = int(w * 1.5); S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 22 * S, fill=(40, 12, 30, 255))
    d.rounded_rectangle((14 * S, 14 * S, (w - 14) * S, (h - 14) * S), 14 * S, outline=GOLD + (230,), width=2 * S)
    d.rounded_rectangle((22 * S, 22 * S, (w - 22) * S, (h - 22) * S), 10 * S, outline=GOLD + (90,), width=1 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    cw = int(w * .62); x0, y0 = (w - cw) // 2, int(h * .1)
    d.ellipse((x0 - 4, y0 - 4, x0 + cw + 4, y0 + cw + 4), outline=GOLD + (200,), width=3)
    if ph > 0:
        p = L.tile("p2").crop((40, 72, 282, 314)).resize((cw, cw)).convert("RGBA")
        m = Image.new("L", (cw, cw), 0); ImageDraw.Draw(m).ellipse((0, 0, cw - 1, cw - 1), fill=int(255 * ph)); p.putalpha(m)
        im.alpha_composite(p, (x0, y0))
    if fo > 0:
        t = title("សុភា & វិចិត្រ", int(w * .1), GOLD, "Medium", 0.0, 0.6)
        t.putalpha(t.getchannel("A").point(lambda v: int(v * fo))); im.alpha_composite(t, ((w - t.width) // 2, int(h * .55)))
    else:
        d.line((w * .3, h * .68, w * .7, h * .68), fill=GOLD + (60,), width=2)
    yb = int(h * .85)
    d.line((w * .2, yb, w * .8, yb), fill=GOLD + (60,), width=2)
    if mu > 0:
        n = int(14 * mu)
        for i in range(n):
            hh = 4 + 16 * abs(math.sin(i * 1.7)); x = w * .22 + i * w * .04
            d.line((x, yb - hh / 2, x, yb + hh / 2), fill=GOLD + (255,), width=3)
    return im


def s_use(img, lt, c):
    te, tp, tm, tf = (phrase("03", p, c) for p in ("ប្រើបានគ្រប់", "រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"))
    q = lambda t0: int(round(10 * ease_out(seg(lt, t0 + 0.45, t0 + 0.95))))
    pr = (q(tp), q(tm), q(tf))
    cy = 600 if HORIZ else 960; cw = 280 if HORIZ else 320
    xs = (300, 640, 980) if HORIZ else (220, 540, 860)
    img = C.glow_spot(img, xs[1], cy, cw * 1.6, (110, 14, 60), 0.5)
    for i, (x, yaw) in enumerate(zip(xs, (24, 0, -24))):
        if i == 1: continue
        k = ease_slow(seg(lt, te + (i / 2) * 0.2, te + 1.2))
        if k > 0:
            spr = C.with_reflection(C.tilt(invite_card(int(cw * .85), *pr), yaw), 8, 0.25, 0.18)
            put(img, spr, x + (xs[1] - x) * (1 - k) * 0.6, cy + 60 + (spr.height - spr.height / 1.25) / 2 * 0, 1.0, k, (1 - k) * 8)
    k1 = ease_slow(seg(lt, 0.0, 1.2))
    put(img, C.with_reflection(invite_card(cw, *pr), 8, 0.25, 0.2), xs[1], cy + 40, 1.0, k1)
    src = (TX + 260, 880) if HORIZ else (W / 2, 1500)
    for t0, dy in ((tp, -cw * .3), (tm, cw * .6), (tf, cw * .2)):      # glowing orbs fly into the centre card
        f = seg(lt, t0, t0 + 0.55)
        if 0 < f < 1:
            e = ease_io(f); x = src[0] + (xs[1] - src[0]) * e; y = src[1] + (cy + dy - src[1]) * e - math.sin(e * math.pi) * 200
            img = C.glow_spot(img, x, y, 60, GOLD, 0.9)
        img = C.sparks(img, lt, t0 + 0.5, xs[1], cy + dy, 14, 1.0, seed=int(t0 * 10), spread=0.4)
    if HORIZ:
        stitle(img, lt, c["vs"], "UPLOAD ONCE", TY, 40, x=TX + 120)
        big(img, lt, te, "Use it in every", 900 - 520, 64, x=TX + 120, glow=0.8)
        big(img, lt, te + 0.2, "invitation.", 900 - 440, 64, x=TX + 120, glow=0.8)
    else:
        stitle(img, lt, c["vs"], "UPLOAD ONCE", 190, 40)
        big(img, lt, te, "Use it in every invitation.", 290, 58, glow=0.8)
    ed = L.editor_shot()
    if ed is not None:
        ke = ease_slow(seg(lt, tf + 0.8, tf + 1.8))
        if ke > 0: put(img, C.with_reflection(C.phone(ed, 240 if HORIZ else 280), 8, .25, .18), *((1600, 640) if HORIZ else (860, 1100)), 1.0, ke)
    return img


def s_safe(img, lt, c):
    tin, tdel = phrase("04", "ឯកសារដែលកំពុងប្រើ", c), phrase("04", "លុបចោល", c)
    zk = ease_io(seg(lt, tin - 0.4, tin + 1.0)); sc = 1 + (0.6 if HORIZ else 0.28) * zk
    tcx, tcy = L.CX[1] + L.TW / 2, L.RY[1] + L.TW / 2; s = PW / 1206
    cx = PH[0] - (tcx - 603) * s * (sc - 1); cy = PH[1] - (tcy - 1311) * s * (sc - 1)
    img = C.glow_spot(img, PH[0], PH[1], PW * 1.2, (110, 14, 60), 0.45)
    ks = ease_slow(seg(lt, tdel + 0.35, tdel + 1.1))
    red = seg(lt, tdel - 0.1, tdel + 0.25) * (1 - seg(lt, tdel + 0.4, tdel + 0.9))
    phone_at(img, "photos", cx, cy, lt, 1.0, sc, refl=zk < 0.05, dim=1 - 0.2 * zk - 0.45 * ks)
    at = lambda px, py: (cx + (px - 603) * s * sc, cy + (py - 1311) * s * sc)
    bx, by = at(tcx, tcy); lx, ly = at(L.CX[1] + 263, L.RY[1] + 43); tw = L.TW * s * sc
    # spotlight the protected tile
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    kr = ease_io(seg(lt, tin + 0.4, tin + 1.0))
    if kr > 0:
        d.rounded_rectangle((bx - tw / 2, by - tw / 2, bx + tw / 2, by + tw / 2), 14, outline=GOLD + (int(230 * kr),), width=3)
        r = 34 * sc * (1 + 0.15 * math.sin(lt * 5))
        d.ellipse((lx - r, ly - r, lx + r, ly + r), outline=GOLD + (int(255 * kr),), width=3)
    if red > 0:
        d.rounded_rectangle((bx - tw / 2, by - tw / 2, bx + tw / 2, by + tw / 2), 14, fill=(255, 40, 60, int(90 * red)))
    img = C.bloom(img, lay, 8, 1.2); img.alpha_composite(lay)
    ks = ease_slow(seg(lt, tdel + 0.35, tdel + 1.1))
    if ks > 0:
        sh = Image.new("RGBA", (220, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        pts = [(110, 8), (204, 42), (190, 140), (110, 230), (30, 140), (16, 42)]
        sd.polygon(pts, fill=(30, 10, 22, 210)); sd.line(pts + [pts[0]], fill=GOLD + (255,), width=6, joint="curve")
        sd.line((66, 122, 100, 156, 160, 88), fill=GOLD + (255,), width=12, joint="curve")
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); put(glow, sh, bx, by, ks * 0.9)
        img = C.bloom(img, glow, 16, 1.0 * ks); put(img, sh, bx, by, ks * 0.9, ks)
        img = C.sparks(img, lt, tdel + 0.4, bx, by, 26, 1.5, seed=9, spread=0.6)
    if HORIZ:
        stitle(img, lt, c["vs"], "ONLY YOU SEE YOUR LIBRARY", TY, 34, x=TX + 140)
        big(img, lt, tdel + 0.4, "Protected.", 560, 96, x=TX + 140, glow=1.0, gcol=GOLD)
        stitle(img, lt, tdel + 0.8, "FILES IN USE CAN'T BE DELETED", 680, 28, x=TX + 140)
    else:
        blur_in(img, title("ONLY YOU SEE YOUR LIBRARY", 34, CHAMPAGNE, "Regular", 0.32), TX, 150,
                ease_io(seg(lt, c["vs"], c["vs"] + 1.0)), alpha=1 - zk)
        big(img, lt, tdel + 0.4, "Protected.", 1420, 92, glow=1.0, gcol=GOLD)
        stitle(img, lt, tdel + 0.8, "FILES IN USE CAN'T BE DELETED", 1510, 28)
    return img


def s_close(img, lt, c):
    td = phrase("05", "ទាញយក", c)
    lx, ly = ((560, 520) if HORIZ else (540, 560))
    k = ease_slow(seg(lt, 0.0, 1.4))
    img = C.glow_spot(img, lx, ly, 320, (200, 20, 100), 0.6 * k)
    put(img, L.logo(300 if HORIZ else 330), lx, ly + 20 * (1 - k), 1.0, k, 10 * (1 - k))
    # light sweep across the logo
    u = seg(lt, 0.8, 2.0)
    if 0 < u < 1:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); x = lx - 260 + 520 * u
        ImageDraw.Draw(lay).polygon([(x - 30, ly - 200), (x + 30, ly - 200), (x - 30 + 60, ly + 200), (x - 90 + 60, ly + 200)],
                                    fill=(255, 230, 200, int(160 * math.sin(u * math.pi))))
        img = C.add(img, lay.filter(ImageFilter.GaussianBlur(14)), 1.0)
    if HORIZ:
        big(img, lt, c["vs"] + 0.1, "Make it yours.", 380, 90, x=1300, glow=0.6)
        big(img, lt, c["vs"] + 0.6, "iInvited", 510, 120, x=1300, col=(255, 90, 160), glow=1.4)
        pos = [(1110, 680), (1490, 680)]; bw = 330
    else:
        big(img, lt, c["vs"] + 0.1, "Make it yours.", 860, 90, glow=0.6)
        big(img, lt, c["vs"] + 0.6, "iInvited", 1000, 124, col=(255, 90, 160), glow=1.4)
        pos = [(540, 1200), (540, 1340)]; bw = 360
    for i, (bd, p) in enumerate(zip(L.badges(), pos)):
        kb = ease_slow(seg(lt, td + i * 0.2, td + i * 0.2 + 0.9))
        b2 = bd.convert("RGBA").resize((bw, int(bw * bd.height / bd.width)))
        put(img, b2, p[0], p[1], 1.0, kb, 8 * (1 - kb))
    img = C.sparks(img, lt, td, *((1300, 510) if HORIZ else (540, 1000)), 30, 2.0, seed=21, spread=0.8)
    stitle(img, lt, td + 0.6, f"{L.contact.PHONE_LABEL.upper()}  {L.contact.PHONE}   ·   {L.contact.EMAIL}",
           (950 if HORIZ else 1480), 22, x=W / 2 if HORIZ else 540, tracking=0.12)
    return img


SCENES = {"hook": s_hook, "library": s_library, "tabs": s_tabs, "use": s_use, "safe": s_safe, "close": s_close}


# ---------------------------------------------------------------- captions (no box: clean subtitle, in the bar in 16:9)
@functools.lru_cache(maxsize=128)
def cap_sprite(txt):
    t = title(txt, 40 if HORIZ else 44, WARM_WHITE, "Medium")
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0)); sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2)))
    out = Image.new("RGBA", t.size, (0, 0, 0, 0)); out.alpha_composite(sh); out.alpha_composite(t)
    return out


def draw_caption(img, lt, c, text):
    v = lt - c["vs"]
    if not (-0.1 < v < c["vo"] + 0.3): return
    chunks = L.caption_lines(text, 1500 if HORIZ else 900, 40 if HORIZ else 44)
    lens = np.array([len(x.replace(" ", "")) for x in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * c["vo"]])
    j = int(np.clip(np.searchsorted(bounds, max(0, v), side="right") - 1, 0, len(chunks) - 1))
    k = ease_io(seg(v - bounds[j], 0, 0.22)); out = 1 - seg(v, c["vo"] + 0.05, c["vo"] + 0.3)
    put(img, cap_sprite(chunks[j]), W / 2, CAP_Y, 1.0, k * out, 6 * (1 - k))


# ---------------------------------------------------------------- frames
def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt)
    img = SCENES[L.LINES[i]["scene"]](img, lt, c)
    img = C.light_leak(img, gt, 9.0, (255, 120, 60), 0.32)
    zoom = 1.0 + 0.05 * ease_io(lt / c["dur"])                       # slow dolly in on every shot
    img = C.camera(img.convert("RGB"), zoom, W / 2, H / 2, rot=0.4 * math.sin(gt * 0.3)).convert("RGBA")
    return img.convert("RGB")


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - L.XF / 2 <= gt < bt + L.XF / 2:
            k = (gt - (bt - L.XF / 2)) / L.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 0 if b == 1 else 16, 0.35 if b in (2, 5) else 0.0)
    if gt < 1.0:                                                         # fade up from black
        img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 1.0))
    out = Image.fromarray(C.finish(img, int(gt * L.FPS))).convert("RGBA")
    draw_caption(out, gt - tl[i]["start"], tl[i], L.LINES[i]["vo"])    # after the bars: subtitles sit in the 16:9 bar
    return out.convert("RGB")


L.SCENES = SCENES
L.frame_at = frame_at
L.TRANS = {i: "wipe" for i in range(1, 6)}

if __name__ == "__main__":
    L.main()
