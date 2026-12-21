"""iInvited "My Library" ad — Khmer VO (Maly, ads), motion style 2 `bright`, 9:16 (FB) + 16:9.

cd ad_motion && ../.venv/bin/python iinvited_lib/render_lib.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python iinvited_lib/render_lib.py -> 16:9
  STILLS=1 -> iinvited_lib/out/stills_<fmt>/<id>_<pct>.jpg (no video)
Assets: iinvited_lib/assets (copied from ~/Documents/Videos/iInvited/mobile-library). PDFs/Contacts are NOT shown
(marketing.md: PDFs not live; contacts show test names). Optional editor shot: assets/editor.png (scene 03).
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "bright"), str(ROOT / "iinvited")]
import contact  # noqa: E402
import sfx  # noqa: E402
import bright_theme as B  # noqa: E402
from bright_theme import INK, WHITE, PINK, GOLD, MINT, SKY, LILAC, ORANGE, put, pop, seg, ease_out, ease_io, back  # noqa: E402

HORIZ = bool(os.environ.get("HORIZONTAL"))
W, H = (1920, 1080) if HORIZ else (1080, 1920)
FPS = 30
A = D / "assets"
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "iinvited_lib" / "vo"))
OUT_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/iInvited/ads")
LINES = json.loads((D / "script.json").read_text())
SUFFIX = ""
LEAD, GAP, END_HOLD, XF = 0.45, 0.3, 2.2, 0.5
VOICE_FX = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")

# layout: phone centre / inner width, text column, caption line
if HORIZ:
    PH = (600, 520); PW = 370; TX = 1330; TY = 330; CAP = (W / 2, 985); CAPW = 1500; S = 1.0
else:
    PH = (540, 905); PW = 530; TX = 540; TY = 250; CAP = (W / 2, 1610); CAPW = 940; S = 1.0

# ---------------------------------------------------------------- assets (screenshot tiles: 3 cols x 386 px, pitch 398)
CX = (12, 410, 808); RY = (651, 1049, 1447, 1845, 2243); TW = 386


def _tile(im, c, r): return im.crop((CX[c], RY[r], CX[c] + TW, RY[r] + TW))


@functools.lru_cache(maxsize=None)
def shot(name):
    return Image.open(A / name).convert("RGB")


@functools.lru_cache(maxsize=None)
def photos_clean():
    """01-photos with the store badges and the app-screenshot tile replaced by wedding tiles (marketing.md)."""
    im = shot("01-photos.png").copy()
    for (c, r), (sc, sr) in {(0, 3): (2, 1), (1, 3): (0, 1), (0, 4): (0, 2)}.items():
        im.paste(_tile(shot("01-photos.png"), sc, sr), (CX[c], RY[r]))
    return im


SCREENS = {"photos": photos_clean, "videos": lambda: shot("02-videos.png"),
           "fonts": lambda: shot("03-fonts.png"), "music": lambda: shot("04-music.png")}


@functools.lru_cache(maxsize=None)
def screen(name): return SCREENS[name]()


@functools.lru_cache(maxsize=None)
def tile(kind):
    """Real tiles from the screenshots, inner part only (no grey border)."""
    src = {"p1": ("01-photos.png", 1, 1), "p2": ("01-photos.png", 0, 2), "p3": ("01-photos.png", 2, 1),
           "p4": ("01-photos.png", 1, 4), "lotus": ("01-photos.png", 2, 3), "video": ("02-videos.png", 1, 0),
           "font": ("03-fonts.png", 2, 0), "music": ("04-music.png", 1, 0)}[kind]
    t = _tile(shot(src[0]), src[1], src[2])
    return t.crop((6, 6, TW - 6, TW - 6))


@functools.lru_cache(maxsize=None)
def badges():
    """App Store / Google Play badges cut from the screenshot: only the black rounded badge, no white tile edge."""
    im = shot("01-photos.png"); out = []
    for c in (1, 0):
        b = im.crop((CX[c], 1960, CX[c] + TW, 2120)).convert("RGBA")
        a = np.asarray(b.convert("L"))
        ys, xs = np.where(a < 60)                                  # the badge body is black
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        b = b.crop((x0, y0, x1, y1)); w, h = b.size
        m = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), int(h * 4 * 0.16), fill=255)
        b.putalpha(m.resize((w, h), Image.LANCZOS)); out.append(b)
    return out


@functools.lru_cache(maxsize=None)
def logo(size):
    return Image.open(A / "logo.png").convert("RGBA").resize((size, size), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def phone_spr(name, iw=PW):
    return B.phone(screen(name), iw)


def editor_shot():
    for p in (A / "editor.png", *sorted(pathlib.Path("/Users/sareuon/Documents/Videos/iInvited/mobile-library").glob("*editor*.png"))):
        if p.exists(): return Image.open(p).convert("RGB")
    return None


# ---------------------------------------------------------------- timing helpers
def phrase_t(lid, phrase, vo):
    """Seconds after VO start where `phrase` is spoken (by character position)."""
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    i = txt.find(phrase.replace(" ", ""))
    return max(0.0, i / max(1, len(txt)) * vo) if i >= 0 else 0.0


def phone_xy_of(px, py, iw=PW, center=PH, scale=1.0):
    """Canvas position of a screenshot pixel (px, py) inside the phone drawn at `center`."""
    s = iw / 1206 * scale
    return center[0] + (px - 603) * s, center[1] + (py - 1311) * s


def head(img, lt, t0, label, fill=PINK, fg=WHITE, y=None, size=48, icon=None, x=None):
    k = pop(lt, t0)
    put(img, B.pill(label, size, fill, fg, icon), x or TX, y or TY, scale=k, rot=-2 * (1 - k))


def float_y(lt, i, amp=10): return amp * math.sin(lt * 2.0 + i * 1.7)


# ---------------------------------------------------------------- scenes: draw(img, lt, ctx) ; ctx = dict(vs, vo, dur)
def s_hook(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    tp, ts, tf = (vs + phrase_t("00", p, vo) for p in ("រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"))
    if HORIZ:
        spots = [(380, 420, -8, "p1"), (700, 640, 6, "p2"), (1000, 380, -4, "p3"), (1330, 640, 7, "music"), (1600, 380, -6, "font")]
        sz = 250
    else:
        spots = [(300, 560, -8, "p1"), (770, 520, 7, "p2"), (520, 930, -3, "p3"), (290, 1300, 6, "music"), (790, 1300, -6, "font")]
        sz = 330
    starts = [tp, tp + 0.18, tp + 0.36, ts, tf]
    for i, ((x, y, r, kind), t0) in enumerate(zip(spots, starts)):
        k = pop(lt, t0, 0.5)
        if k <= 0: continue
        put(img, B.photo_card(tile(kind), sz), x, y + float_y(lt, i) - (1 - min(1, k)) * 120, scale=k, rot=r)
    labels = [("Your photos", PINK, "photo", tp + 0.2), ("Your song", MINT, "music", ts + 0.1), ("Your font", SKY, "font", tf + 0.1)]
    ys = (170, 860, 860) if HORIZ else (250, 1520, 1520)
    xs = (W / 2, 1330, 1600) if HORIZ else (W / 2, 290, 790)
    ys = (170, 860, 600) if HORIZ else (250, 1490, 1490)
    for (lab, col, ic, t0), x, y in zip(labels, xs, ys):
        k = pop(lt, t0)
        put(img, B.pill(lab, 40, col, WHITE, ic), x, y, scale=k * 0.95)
    for t0, (x, y, *_ ) in zip((tp, ts, tf), (spots[0], spots[3], spots[4])):
        B.confetti(img, lt, t0 + 0.15, x, y, n=12, spread=0.5, seed=int(x))


def s_library(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    # phone springs up from below; hook cards get sucked into it
    k = B.spring(lt - 0.05, 1.3, 5.0)
    py = PH[1] + (1 - k) * H * 0.8
    if HORIZ:
        froms = [(380, 420, "p1"), (700, 640, "p2"), (1000, 380, "p3"), (1330, 640, "music"), (1600, 380, "font")]; sz = 250
    else:
        froms = [(300, 560, "p1"), (770, 520, "p2"), (520, 930, "p3"), (290, 1300, "music"), (790, 1300, "font")]; sz = 330
    for i, (x, y, kind) in enumerate(froms):
        f = ease_io(seg(lt, 0.0 + i * 0.06, 0.55 + i * 0.06))
        if f >= 1: continue
        put(img, B.photo_card(tile(kind), sz), x + (PH[0] - x) * f, y + (PH[1] - y) * f, scale=1 - 0.85 * f, rot=(1 - f) * 8 - f * 20)
    put(img, phone_spr("photos"), PH[0], py, sx=B.squash(lt, 0.45)[0], sy=B.squash(lt, 0.45)[1])
    head(img, lt, vs + 0.0, "All in one place", INK, WHITE, size=46)
    tl = vs + phrase_t("01", "បណ្ណាល័យ", vo)
    if HORIZ:
        put(img, B.with_shadow(logo(150), 8), TX, 560, scale=pop(lt, tl - 0.1))
        head(img, lt, tl, "My Library", PINK, WHITE, y=730, size=60, icon="heart")
    else:
        kl = pop(lt, tl)
        put(img, B.pill("My Library", 54, PINK, WHITE, "heart"), PH[0] + 210, PH[1] - 520, scale=kl, rot=6 * kl)
    B.confetti(img, lt, tl + 0.1, *((TX, 700) if HORIZ else (PH[0] + 210, PH[1] - 520)), n=16, spread=0.6, seed=11)


TABS = [("Photos", "photo", PINK, "photos", "រូបថត"), ("Videos", "video", ORANGE, "videos", "វីដេអូ"),
        ("Fonts", "font", SKY, "fonts", "ពុម្ពអក្សរ"), ("Music", "music", MINT, "music", "តន្ត្រី")]


def s_tabs(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    ts = [vs + phrase_t("02", t[4], vo) - 0.1 for t in TABS]
    act = max([i for i, t in enumerate(ts) if lt >= t] or [0])
    # screen slides from previous tab to active tab
    k = ease_io(seg(lt, ts[act], ts[act] + 0.35)) if act > 0 else 1.0
    cur = phone_spr(TABS[act][3])
    prev = phone_spr(TABS[act - 1][3]) if act > 0 else cur
    if k < 1:
        tmp = Image.new("RGBA", cur.size, (0, 0, 0, 0))
        fr, mask, b = B._phone_parts(PW, int(PW * 2622 / 1206))
        inner_w = PW
        a_ = screen(TABS[act - 1][3]).resize((PW, int(PW * 2622 / 1206))); b_ = screen(TABS[act][3]).resize(a_.size)
        strip = Image.new("RGB", a_.size); off = int(inner_w * k)
        strip.paste(a_, (-off, 0)); strip.paste(b_, (inner_w - off, 0))
        tmp = fr.copy(); s2 = strip.convert("RGBA"); s2.putalpha(mask); tmp.alpha_composite(s2, (b, b))
        cur = tmp
    bob = B.squash(lt, ts[act] + 0.3, 0.3, 0.06)
    put(img, cur, PH[0], PH[1], sx=bob[0], sy=bob[1])
    # tab pills row
    if HORIZ:
        pos = [(TX - 190, 300), (TX + 190, 300), (TX - 190, 460), (TX + 190, 460)]; size = 46
    else:
        pos = [(185, 215), (430, 215), (665, 215), (900, 215)]; size = 32
    for i, ((lab, ic, col, _, _), (x, y)) in enumerate(zip(TABS, pos)):
        kp = pop(lt, ts[i] - 0.05)
        on = i == act
        put(img, B.pill(lab, size, col if on else WHITE, WHITE if on else INK, ic, None if on else col), x,
            y - (8 if on else 0), scale=kp * (1.08 if on else 0.94))
    # 1 GB FREE stamp
    tg = vs + phrase_t("02", "ឥតគិតថ្លៃ", vo) - 0.1
    kg = pop(lt, tg, 0.55, 2.6)
    if kg > 0:
        cx, cy = ((TX, 760) if HORIZ else (PH[0] + 300, PH[1] + 380))
        burst = B.starburst(150 if HORIZ else 135, 14, GOLD)
        put(img, burst, cx, cy, scale=kg, rot=lt * 25)
        put(img, B.text("1 GB", 78, INK), cx, cy - 26, scale=kg, rot=-8)
        put(img, B.text("FREE", 56, PINK), cx, cy + 40, scale=kg, rot=-8)
        B.confetti(img, lt, tg + 0.1, cx, cy, n=22, spread=0.8, seed=5)
    # highlight the "27.3 MB of 1 GB" header in the phone
    kr = seg(lt, tg, tg + 0.3)
    if kr > 0:
        x0, y0 = phone_xy_of(870, 230); x1, y1 = phone_xy_of(1160, 310)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((x0, y0, x1, y1), 18, outline=PINK + (int(255 * kr),), width=6)
        img.alpha_composite(lay)


def _invite_card(w, prog):
    """A flat invitation card; prog = dict of how far photo / music / names have arrived (0..1)."""
    h = int(w * 1.45)
    card = B.box(w, h, 26, (255, 250, 242)).copy(); d = ImageDraw.Draw(card)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 18, outline=PINK + (255,), width=4)
    if prog["photo"] > 0:
        ph = tile("p2").resize((int(w * .72), int(w * .72)))
        m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).ellipse((0, 0, ph.width - 1, ph.height - 1), fill=int(255 * prog["photo"]))
        card.paste(ph, (int(w * .14), int(h * .1)), m)
        d.ellipse((int(w * .14), int(h * .1), int(w * .86), int(h * .1) + ph.height), outline=GOLD + (255,), width=6)
    else:
        d.ellipse((int(w * .14), int(h * .1), int(w * .86), int(h * .1) + int(w * .72)), outline=(230, 215, 205, 255), width=5)
    if prog["font"] > 0:
        t = B.text("សុភា & វិចិត្រ", int(w * .1), PINK)
        t.putalpha(t.getchannel("A").point(lambda v: int(v * prog["font"])))
        card.alpha_composite(t, ((w - t.width) // 2, int(h * .62)))
    else:
        for yy in (.66, .72): d.rounded_rectangle((w * .2, h * yy, w * .8, h * yy + 12), 6, fill=(235, 222, 214, 255))
    yb = int(h * .84)
    d.rounded_rectangle((w * .14, yb, w * .86, yb + int(w * .14)), int(w * .07), fill=(MINT if prog["music"] > 0 else (235, 222, 214)) + (255,))
    if prog["music"] > 0:
        ic = B.icon("music", int(w * .09), WHITE); card.alpha_composite(ic, (int(w * .2), yb + int(w * .025)))
        bars = int(10 * prog["music"])
        for i in range(bars):
            hh = 8 + 18 * abs(math.sin(i * 1.3))
            d.rounded_rectangle((w * .36 + i * w * .045, yb + w * .07 - hh / 2, w * .36 + i * w * .045 + w * .025, yb + w * .07 + hh / 2), 4,
                                fill=WHITE + (255,))
    return card


def s_use(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    tu = vs
    te, tp, tm, tf = (vs + phrase_t("03", p, vo) for p in ("ប្រើបានគ្រប់", "រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"))
    head(img, lt, tu, "Upload once", INK, WHITE, icon="upload", size=46)
    head(img, lt, te, "Use it in every invitation", PINK, WHITE, y=TY + (110 if HORIZ else 120), size=40)
    prog = dict(photo=ease_out(seg(lt, tp + 0.45, tp + 0.8)), music=ease_out(seg(lt, tm + 0.45, tm + 0.9)),
                font=ease_out(seg(lt, tf + 0.45, tf + 0.8)))
    cw = 300 if HORIZ else 330
    cy = (620 if HORIZ else 1000)
    cxs = ([TX - 380, TX, TX + 380] if False else None)
    if HORIZ:
        cards = [(250, cy + 30, -8), (580, cy, 0), (910, cy + 30, 8)]
    else:
        cards = [(250, cy + 60, -9), (540, cy, 0), (830, cy + 60, 9)]
    for i, (x, y, r) in enumerate(cards):
        k = pop(lt, te + i * 0.12, 0.5)
        put(img, _invite_card(cw if i == 1 else int(cw * .82), prog), x, y + float_y(lt, i, 6), scale=k, rot=r * k)
    # library tiles fly into the middle card
    src = (TX, 820) if HORIZ else (540, 1450)
    for kind, t0, dy in (("p2", tp, -120), ("music", tm, 180), ("font", tf, 60)):
        f = seg(lt, t0, t0 + 0.55)
        if 0 < f < 1:
            e = ease_io(f)
            x = src[0] + (cards[1][0] - src[0]) * e; y = src[1] + (cards[1][1] + dy - src[1]) * e - math.sin(e * math.pi) * 160
            put(img, B.photo_card(tile(kind), 150), x, y, scale=1 - 0.4 * e, rot=20 * (1 - e))
        if seg(lt, t0 + 0.5, t0 + 0.9) > 0: B.confetti(img, lt, t0 + 0.5, cards[1][0], cards[1][1] + dy, n=10, spread=0.35, seed=int(t0 * 10))
    ed = editor_shot()
    if ed is not None:      # the user's editor screenshot, as a phone that pops in on the right / bottom
        ke = pop(lt, tf + 0.9, 0.5)
        if ke > 0:
            put(img, B.phone(ed, 260 if HORIZ else 300), *((1640, 600) if HORIZ else (880, 1100)), scale=ke, rot=6)


def s_safe(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    tin, tdel = (vs + phrase_t("04", p, vo) for p in ("ឯកសារដែលកំពុងប្រើ", "លុបចោល"))
    # zoom into the 84 KB couple tile (col 1, row 1) which shows the link icon
    zk = ease_io(seg(lt, tin - 0.2, tin + 0.6))
    sc = 1 + (0.6 if HORIZ else 0.4) * zk
    tx_, ty_ = 603 * 0, 0
    tcx, tcy = CX[1] + TW / 2, RY[1] + TW / 2
    s = PW / 1206
    cx = PH[0] - (tcx - 603) * s * (sc - 1) ; cy = PH[1] - (tcy - 1311) * s * (sc - 1)
    put(img, phone_spr("photos"), cx, cy, scale=sc)
    def at(px, py):  # canvas pos of screenshot pixel under current zoom
        return cx + (px - 603) * s * sc, cy + (py - 1311) * s * sc
    head(img, lt, vs, "Only you see your Library", INK, WHITE, icon="user", size=40)
    # link icon ring + "In use" label
    lx, ly = at(CX[1] + 263, RY[1] + 43)
    kr = pop(lt, tin + 0.5)
    if kr > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); r = 44 * kr
        ImageDraw.Draw(lay).ellipse((lx - r, ly - r, lx + r, ly + r), outline=PINK + (255,), width=8)
        img.alpha_composite(lay)
        put(img, B.pill("In use", 34, PINK, WHITE, "link"), lx + 150, ly - 70, scale=kr)
    # trash tries to delete -> bonks off -> shield
    f = seg(lt, tdel - 0.3, tdel + 0.4)
    bx, by = at(tcx, tcy)
    if f > 0:
        bounce = seg(lt, tdel + 0.4, tdel + 0.9)
        tx = bx + 330 - 250 * ease_io(f) + 260 * ease_out(bounce)
        ty = by + 120 - 60 * ease_io(f) + 200 * bounce ** 2
        tr = B.box(110, 110, 30, (230, 70, 70)).copy(); tr.alpha_composite(B.icon("trash", 70, WHITE), (20, 20))
        if bounce < 1: put(img, tr, tx, ty, rot=-30 * bounce, alpha=1 - seg(bounce, 0.7, 1))
    ks = pop(lt, tdel + 0.35, 0.5, 2.6)
    if ks > 0:
        sh = B.with_shadow(B.icon("shield", 170, MINT), 10); put(img, sh, bx, by, scale=ks)
        put(img, B.icon("check", 90, WHITE), bx, by - 8, scale=ks)
        head(img, lt, tdel + 0.5, "Protected", MINT, WHITE, x=bx, y=by + (150 if HORIZ else 170), size=44)
        B.confetti(img, lt, tdel + 0.4, bx, by, n=18, spread=0.6, seed=9)


def s_close(img, lt, c):
    vs, vo = c["vs"], c["vo"]
    td = vs + phrase_t("05", "ទាញយក", vo)
    k = pop(lt, 0.1, 0.6, 2.4)
    lx, ly = ((560, 470) if HORIZ else (540, 560))
    put(img, B.with_shadow(logo(300 if HORIZ else 340), 12), lx, ly + float_y(lt, 0, 8), scale=k)
    put(img, B.text("Make it yours.", 92 if HORIZ else 96, INK), *((1300, 330) if HORIZ else (540, 860)), scale=pop(lt, vs + 0.2))
    put(img, B.text("iInvited", 120 if HORIZ else 130, PINK), *((1300, 470) if HORIZ else (540, 1010)), scale=pop(lt, vs + 0.5))
    bw = 340 if HORIZ else 380
    for i, bd in enumerate(badges()):
        kb = pop(lt, td + i * 0.15)
        b2 = B.box(bw + 20, int(bw * bd.height / bd.width) + 20, 22, (0, 0, 0)).copy()
        b2.alpha_composite(bd.convert("RGBA").resize((bw, int(bw * bd.height / bd.width))), (10, 10))
        pos = ((1110 + i * 390, 650) if HORIZ else (540, 1230 + i * 150))
        put(img, b2, *pos, scale=kb)
    B.confetti(img, lt, td, *((1300, 650) if HORIZ else (540, 1300)), n=26, spread=0.9, seed=21)
    kc = seg(lt, td + 0.5, td + 0.9)
    if kc > 0:
        ct = B.text(f"{contact.PHONE_LABEL}: {contact.PHONE}   ·   {contact.EMAIL}", 30 if HORIZ else 30, INK, "SemiBold")
        put(img, ct, *((W / 2, 880) if HORIZ else (540, 1560)), alpha=kc)


SCENES = {"hook": s_hook, "library": s_library, "tabs": s_tabs, "use": s_use, "safe": s_safe, "close": s_close}
TRANS = {1: "none", 2: "slide", 3: "wipe", 4: "slide", 5: "wipe"}     # into scene i
CHAPTER_SFX = {"hook": [], "library": [], "tabs": [], "use": [], "safe": [], "close": []}


# ---------------------------------------------------------------- captions
def caption_lines(text, maxw=CAPW, size=44):
    words, out, cur = text.split(" "), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if cur and B.font(size).getlength(cand) > maxw: out.append(cur); cur = w_
        else: cur = cand
    return out + ([cur] if cur else [])


@functools.lru_cache(maxsize=128)
def caption_sprite(txt):
    t = B.text(txt, 44, INK, "SemiBold")
    bx = B.box(t.width + 40, t.height + 16, 24, WHITE, ow=5, shadow=7).copy()
    bx.alpha_composite(t, (20, 8))
    return bx


def draw_caption(img, lt, c, text):
    v = lt - c["vs"]
    if not (-0.1 < v < c["vo"] + 0.25): return
    chunks = caption_lines(text)
    lens = np.array([len(x.replace(" ", "")) for x in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * c["vo"]])
    j = int(np.clip(np.searchsorted(bounds, max(0, v), side="right") - 1, 0, len(chunks) - 1))
    put(img, caption_sprite(chunks[j]), CAP[0], CAP[1], scale=0.9 + 0.1 * back(seg(v - bounds[j], 0, 0.25)))


# ---------------------------------------------------------------- timeline / frames
def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 8, len(e)) * hop] if len(on) else w


def load_vo():
    out = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            out.append((trim(w, sr), sr))
        else:
            out.append((None, 48000))
    return out


def timeline(clips):
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else 4.0
        vs = LEAD if i == 0 else 0.3
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vs=vs, vo=vo)); t += d
    return tl, t


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = B.background((W, H), gt)
    SCENES[LINES[i]["scene"]](img, lt, c)
    draw_caption(img, lt, c, LINES[i]["vo"])
    return img.convert("RGB")


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]; kind = TRANS.get(b, "wipe")
        if kind != "none" and bt - XF / 2 <= gt < bt + XF / 2:
            k = (gt - (bt - XF / 2)) / XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = B.circle_wipe(A_, B_, k) if kind == "wipe" else B.slide_push(A_, B_, k)
    if gt < 0.5:                                        # opening: pink circle reveal
        m = Image.new("L", img.size, 0); r = math.hypot(W, H) / 2 * ease_io(gt / 0.5)
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
        bg = Image.new("RGB", img.size, PINK); bg.paste(img, (0, 0), m); img = bg
    zoom = 1.02 + 0.015 * math.sin(gt * 0.7)            # gentle breathing camera
    return B.camera(img, zoom)


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; vs, vo = c["vs"], c["vo"]; lid = LINES[i]["id"]; sc = LINES[i]["scene"]
        if i > 0 and TRANS.get(i) != "none": out.append((s0 - XF / 2, "whoosh" if TRANS.get(i) == "wipe" else "swipe", -12))
        if sc == "hook":
            for p in ("រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"): out.append((s0 + vs + phrase_t(lid, p, vo), "pop", -10))
        elif sc == "library":
            out += [(s0 + 0.05, "whoosh", -14), (s0 + 0.45, "pop", -10), (s0 + vs + phrase_t(lid, "បណ្ណាល័យ", vo), "sparkle", -12)]
        elif sc == "tabs":
            for t in TABS: out.append((s0 + vs + phrase_t(lid, t[4], vo) - 0.1, "click", -10))
            out.append((s0 + vs + phrase_t(lid, "ឥតគិតថ្លៃ", vo), "stamp", -8))
        elif sc == "use":
            for p in ("រូបថត", "បទចម្រៀង", "ពុម្ពអក្សរ"): out.append((s0 + vs + phrase_t(lid, p, vo) + 0.5, "pop", -11))
        elif sc == "safe":
            td = s0 + vs + phrase_t(lid, "លុបចោល", vo)
            out += [(td + 0.35, "impact", -12), (td + 0.4, "ding", -12)]
        elif sc == "close":
            out += [(s0 + 0.1, "pop", -9), (s0 + vs + phrase_t(lid, "ទាញយក", vo), "sparkle", -10)]
    return out


def _render_chunk(args):
    f0, f1, tl, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_at(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def main():
    clips = load_vo(); tl, total = timeline(clips)
    tag = "16x9" if HORIZ else "9x16"
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}{SUFFIX}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.75").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts:
                frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {VO_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"iInvited_MyLibrary_{tag}{SUFFIX}_KH.mp4"
    tmp = D / "out" / (tag + SUFFIX); tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9)
        w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    n = min(len(vom), len(bus)); sf.write(tmp / "mix.wav", vom[:n] + bus[:n], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(_render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
