"""Seksaa Tech "What is a Tech Bubble?" explainer: Khmer VO (Maly, tutorial), motion style 2 `bright`.

cd ad_motion && ../.venv/bin/python tech_bubble/render_bubble.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python tech_bubble/render_bubble.py -> 16:9
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> tech_bubble/out/stills_<fmt>/<id>_<pct>.jpg
Remake (with voice + real logo) of the text-only video from the claude.ai share "Tech bubble video tutorial".
Script (approved v1): ~/Documents/Videos/seksaahub/tech_bubble/TechBubble_Script_KH.md
Facts: Reuters 7 Dec 2026 (Giorgetti); ECB Financial Stability Review Nov 2026; Nasdaq ~5,048 (Mar 2000) -> ~1,114 (Oct 2002), -78%.
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "ldr")]
import render_lib as R  # noqa: E402
import contact  # noqa: E402
import music  # noqa: E402
from render_lib import B, sfx, put, pop, seg, ease_out, ease_io, INK, WHITE, GOLD, MINT, SKY, LILAC, ORANGE, PINK  # noqa: E402

HORIZ, W, H, FPS = R.HORIZ, R.W, R.H, R.FPS
NAVY = (8, 43, 81)
BRAND_GOLD = (233, 162, 48)
RED = (235, 70, 60)
GREEN = (40, 170, 100)
GREY = (200, 192, 185)
BUBBLE = (120, 200, 255)
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "tech_bubble" / "vo"))
R.END_HOLD = 3.2
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/tech_bubble"
OUT_NAME = "SeksaaTech_TechBubble"
LOGO = ROOT / "assets" / "seksaa_logo.jpg"

if HORIZ:
    HEAD = (960, 120); SC = (960, 540)
else:
    HEAD = (540, 330); SC = (540, 960)
CX = W / 2


# ---------------------------------------------------------------- timing / small helpers
def pt(c, lid, phrase, after=None):
    """Local time when `phrase` is spoken (char-proportional); `after` = search only after that phrase."""
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    s = 0
    if after:
        j = txt.find(after.replace(" ", ""))
        s = j + len(after.replace(" ", "")) if j >= 0 else 0
    i = txt.find(phrase.replace(" ", ""), s)
    return c["vs"] + (i / max(1, len(txt)) * c["vo"] if i >= 0 else 0.0)


def fade_out(lt, t0, d=0.35): return 1 - seg(lt, t0, t0 + d)
def bob(lt, i, amp=6): return amp * math.sin(lt * 2.2 + i * 1.3)


def head(img, lt, t0, txt, fill, fg=WHITE, xy=None, size=None, alpha=1.0):
    k = pop(lt, t0)
    put(img, B.pill(txt, size or (50 if HORIZ else 52), fill, fg), *(xy or HEAD), scale=k, rot=-2 * (1 - k), alpha=alpha)


@functools.lru_cache(maxsize=128)
def label(txt, size=34, fill=INK, weight="Bold"): return B.text(txt, size, fill, weight)


@functools.lru_cache(maxsize=64)
def card(lines, w, fill=WHITE, size=40, sub=None, sub_size=30, icon_key=None, pad=28):
    """White rounded card with ink outline: optional icon on the left (icon_key = ('num', n, col) or (name, s, col))."""
    icon_spr = None
    if icon_key is not None:
        icon_spr = num_badge(*icon_key[1:]) if icon_key[0] == "num" else icon_tile(*icon_key)
    ts = [B.text(t, size, INK) for t in lines]
    ss = B.text(sub, sub_size, (110, 90, 100), "SemiBold") if sub else None
    th = sum(t.height for t in ts) + (ss.height + 4 if ss else 0)
    ih = icon_spr.height if icon_spr is not None else 0
    h = max(th, ih) + 2 * pad
    bx = B.box(w, h, 30, fill).copy()
    x = pad + (icon_spr.width + 22 if icon_spr is not None else 0)
    if icon_spr is not None: bx.alpha_composite(icon_spr, (pad, (h - icon_spr.height) // 2))
    y = (h - th) // 2
    for t in ts: bx.alpha_composite(t, (x, y)); y += t.height
    if ss: bx.alpha_composite(ss, (x, y + 4))
    return bx


@functools.lru_cache(maxsize=8)
def num_badge(n, col):
    num = B.box(110, 110, 55, col).copy(); t = B.text(n, 60, WHITE); num.alpha_composite(t, ((110 - t.width) // 2, (110 - t.height) // 2 - 4))
    return num


@functools.lru_cache(maxsize=4)
def logo_spr(s):
    lg = Image.open(LOGO).convert("RGB").resize((s, s), Image.LANCZOS)
    bx = B.box(s + 30, s + 30, 34, WHITE).copy(); bx.paste(lg, (15, 15)); return bx


# ---------------------------------------------------------------- sprites
@functools.lru_cache(maxsize=64)
def bubble(r, empty=False, txt=None, tsize=40):
    """Glossy soap bubble: light-blue fill, ink outline, white highlight; optional label inside."""
    S = 2; R_ = int(r * S); n = 2 * R_ + 20
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    d.ellipse((c - R_, c - R_, c + R_, c + R_), fill=BUBBLE + (110 if empty else 170,), outline=INK + (255,), width=6 * S)
    d.arc((c - R_ * 0.72, c - R_ * 0.72, c + R_ * 0.72, c + R_ * 0.72), 200, 250, fill=(255, 255, 255, 230), width=int(R_ * 0.09))
    d.ellipse((c - R_ * 0.55, c - R_ * 0.62, c - R_ * 0.38, c - R_ * 0.45), fill=(255, 255, 255, 240))
    im = im.resize((n // S, n // S), Image.LANCZOS)
    if txt:
        t = B.text(txt, tsize, INK); im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


@functools.lru_cache(maxsize=16)
def coin_box(s, txt="$"):
    bx = B.box(s, s, s // 6, GOLD).copy()
    t = B.text(txt, int(s * 0.5), INK); bx.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 - 4))
    return bx


@functools.lru_cache(maxsize=16)
def pop_burst(r):
    """Cartoon 'POP!' splash: starburst + droplets."""
    im = B.starburst(r, n=12, fill=WHITE, inner=0.62).copy()
    t = B.text("POP!", int(r * 0.48), RED); im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


@functools.lru_cache(maxsize=32)
def icon_tile(name, s, fill):
    bx = B.box(s, s, s // 4, fill).copy()
    S = s * 3; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255); lw = S // 18
    if name == "chip":
        d.rounded_rectangle((S * .26, S * .26, S * .74, S * .74), S * .06, outline=w, width=lw)
        d.rectangle((S * .38, S * .38, S * .62, S * .62), fill=w)
        for k in range(3):
            o = S * (.34 + .16 * k)
            for a, b in (((o, S * .1), (o, S * .26)), ((o, S * .74), (o, S * .9)), ((S * .1, o), (S * .26, o)), ((S * .74, o), (S * .9, o))):
                d.line((a, b), fill=w, width=lw)
    elif name == "server":
        for k in range(3):
            y = S * (.16 + .24 * k); d.rounded_rectangle((S * .18, y, S * .82, y + S * .19), S * .04, outline=w, width=lw)
            d.ellipse((S * .66, y + S * .07, S * .72, y + S * .13), fill=w)
    elif name == "debt":
        d.ellipse((S * .2, S * .3, S * .8, S * .9), fill=w); d.polygon([(S * .36, S * .32), (S * .5, S * .1), (S * .64, S * .32)], fill=w)
        t = B.text("$", int(S * .34), fill); im.alpha_composite(t, (int(S * .5 - t.width / 2), int(S * .6 - t.height / 2)))
    elif name == "bank":
        d.polygon([(S * .5, S * .1), (S * .9, S * .32), (S * .1, S * .32)], fill=w)
        for x in (.22, .42, .58, .78): d.rectangle((S * (x - .05), S * .38, S * (x + .05), S * .74), fill=w)
        d.rectangle((S * .1, S * .78, S * .9, S * .88), fill=w)
    elif name == "house":
        d.polygon([(S * .5, S * .12), (S * .9, S * .48), (S * .1, S * .48)], fill=w); d.rectangle((S * .22, S * .48, S * .78, S * .86), fill=w)
        d.rectangle((S * .44, S * .62, S * .56, S * .86), fill=fill + (255,))
    elif name == "globe":
        d.ellipse((S * .12, S * .12, S * .88, S * .88), outline=w, width=lw); d.ellipse((S * .34, S * .12, S * .66, S * .88), outline=w, width=lw // 1)
        d.line((S * .12, S * .5, S * .88, S * .5), fill=w, width=lw)
    elif name == "ai":
        t = B.text("AI", int(S * .46), (255, 255, 255)); im.alpha_composite(t, (int(S * .5 - t.width / 2), int(S * .5 - t.height / 2)))
    elif name == "up":
        d.line((S * .2, S * .78, S * .46, S * .5, S * .6, S * .62, S * .84, S * .26), fill=w, width=lw * 2, joint="curve")
        d.polygon([(S * .88, S * .18), (S * .9, S * .42), (S * .68, S * .26)], fill=w)
    elif name == "down":
        d.line((S * .16, S * .22, S * .42, S * .5, S * .56, S * .38, S * .84, S * .74), fill=w, width=lw * 2, joint="curve")
        d.polygon([(S * .9, S * .84), (S * .66, S * .82), (S * .86, S * .6)], fill=w)
    elif name == "crowd":
        for x, y, r in ((.3, .36, .12), (.7, .36, .12), (.5, .3, .14)):
            d.ellipse((S * (x - r), S * (y - r), S * (x + r), S * (y + r)), fill=w)
            d.pieslice((S * (x - r * 1.8), S * (y + r * 1.2), S * (x + r * 1.8), S * (y + r * 5)), 180, 360, fill=w)
    else:
        ic = B.icon(name, int(S * .7), (255, 255, 255)); im.alpha_composite(ic, ((S - ic.width) // 2, (S - ic.height) // 2))
    im = im.resize((int(s * .78), int(s * .78)), Image.LANCZOS)
    bx.alpha_composite(im, ((s - im.width) // 2 - 3, (s - im.height) // 2 - 3))
    return bx


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    for i, (fx, fy, r) in enumerate(((0.12, 0.2, 50), (0.85, 0.28, 70), (0.2, 0.75, 40), (0.8, 0.8, 60), (0.5, 0.1, 34))):
        y = (fy * H - lt * (30 + 10 * i)) % (H + 200) - 100
        put(img, bubble(r), fx * W + bob(lt, i, 14), y, alpha=0.75)
    tq = pt(c, lid, "តើពពុះ")
    k = pop(lt, 0.3) * fade_out(lt, tq - 0.3)
    cw = 1100 if HORIZ else 900
    news = card(("Italy's economy minister:", "\"A tech bubble could cause", "a crisis like 2008\""), cw, WHITE, 46 if HORIZ else 44,
                "Reuters · 7 Dec 2026")
    put(img, news, CX, SC[1] - (20 if HORIZ else 60), scale=k, rot=-1.5)
    put(img, B.pill("NEWS", 40, RED), CX - cw / 2 + 100, SC[1] - news.height / 2 - (60 if HORIZ else 100), scale=k, rot=-6)
    put(img, B.pill("2008", 54, NAVY), CX + cw / 2 - 90, SC[1] + news.height / 2 - (20 if HORIZ else 60), scale=pop(lt, pt(c, lid, "ដូចឆ្នាំ")) * fade_out(lt, tq - 0.3), rot=5)
    kt = pop(lt, tq)
    put(img, bubble(250 if HORIZ else 330), CX, SC[1] - (70 if HORIZ else 80) + bob(lt, 0, 10), scale=kt)
    put(img, label("Tech Bubble", 80, NAVY), CX, SC[1] - (70 if HORIZ else 80), scale=kt)
    put(img, B.pill("តើ Tech Bubble ជាអ្វី?", 54, PINK), CX, SC[1] + (300 if HORIZ else 360), scale=pop(lt, tq + 0.25))


def s_define(img, lt, c):
    lid = "01"
    head(img, lt, 0.2, "Tech Bubble = ?", NAVY)
    g = ease_out(seg(lt, 0.6, c["vs"] + c["vo"] * 0.75))
    r = (110 + 190 * g) * (1 if HORIZ else 1.05)
    bx_, by_ = (CX - 260, SC[1] + 20) if HORIZ else (CX, SC[1] - 100)
    empty = lt >= pt(c, lid, "ខាងក្នុងទទេ")
    put(img, bubble(int(r), empty), bx_, by_ + bob(lt, 0, 8), scale=pop(lt, 0.5))
    put(img, label("តម្លៃភាគហ៊ុន", 46, NAVY), bx_, by_, scale=pop(lt, 0.7))
    put(img, label("Share price", 32, (60, 90, 130), "SemiBold"), bx_, by_ + 48, scale=pop(lt, 0.7))
    if empty: put(img, B.pill("ខាងក្នុងទទេ!", 40, RED), bx_ + r * 0.55, by_ - r * 0.85, scale=pop(lt, pt(c, lid, "ខាងក្នុងទទេ")), rot=6)
    tp = pt(c, lid, "ប្រាក់ចំណេញពិត")
    px, py = (CX + 380, SC[1] + 160) if HORIZ else (CX, SC[1] + 330)
    put(img, coin_box(130), px, py, scale=pop(lt, tp))
    put(img, label("ប្រាក់ចំណេញពិត", 44, INK), px, py + 120, scale=pop(lt, tp + 0.1))
    put(img, label("Real profit", 30, (110, 90, 100), "SemiBold"), px, py + 168, scale=pop(lt, tp + 0.1))
    tb = pt(c, lid, "ហួស")
    put(img, B.pill("Price  >>  Profit", 44, ORANGE, INK), *((CX + 380, SC[1] - 180) if HORIZ else (CX, 450)), scale=pop(lt, tb))


def s_form(img, lt, c):
    lid = "02"
    head(img, lt, 0.2, "How a bubble forms", NAVY)
    steps = (("ដំបូង", "spark", MINT, "បច្ចេកវិទ្យាថ្មី", "New tech"), ("បន្ទាប់មក", "crowd", SKY, "អ្នកទិញច្រើន", "Everyone buys"),
             ("ចុងក្រោយ", "down", RED, "ប្រញាប់លក់", "Panic selling"))
    ts = [pt(c, lid, s[0]) for s in steps]
    tpop = pt(c, lid, "ពពុះផ្ទុះ")
    for i, (w, ic, col, kh, en) in enumerate(steps):
        k = pop(lt, ts[i])
        if HORIZ: x, y = CX - 560 + i * 560, SC[1] + 250
        else: x, y = CX, SC[1] + 60 + i * 175
        put(img, card((kh,), 470 if HORIZ else 760, WHITE, 42, en, 28, (ic, 96, col)), x, y, scale=k)
        if HORIZ and i < 2: put(img, label("→", 70), x + 280, y, scale=pop(lt, ts[i + 1] - 0.2))
    grow = 0.35 + 0.65 * ease_out(seg(lt, ts[1], ts[2]))
    by_ = SC[1] - (150 if HORIZ else 330)
    if lt < tpop:
        jit = (math.sin(lt * 40) * 4) if lt > ts[2] else 0
        put(img, bubble(int(210 * grow)), CX + jit, by_ + bob(lt, 1, 6), scale=pop(lt, ts[0]))
        put(img, label("$$$", int(40 + 30 * grow), NAVY), CX + jit, by_, scale=pop(lt, ts[0]))
    else:
        k = seg(lt, tpop, tpop + 0.25)
        put(img, pop_burst(190), CX, by_, scale=0.5 + 0.7 * ease_out(k), alpha=fade_out(lt, tpop + 1.6, 0.5))
        B.confetti(img, lt, tpop, CX, by_, n=22, spread=0.9, seed=9, dur=1.2)


NASDAQ = [(1995.0, 1000), (1996.0, 1050), (1997.0, 1290), (1998.0, 1570), (1998.8, 1500), (1999.0, 2190), (1999.5, 2600),
          (1999.9, 4000), (2000.2, 5048), (2000.5, 3900), (2000.9, 2600), (2001.3, 2000), (2001.7, 1500), (2002.0, 1950),
          (2002.5, 1400), (2002.8, 1114)]


def chart(img, lt, x0, y0, w, h, prog, t_drop):
    """Nasdaq-style line chart drawn progressively up to fraction `prog` of its length."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 - 30, y0 - 40, x0 + w + 30, y0 + h + 70), 26, fill=WHITE + (255,), outline=INK + (255,), width=6)
    for yr in (1995, 2000, 2002):
        x = x0 + (yr - 1995) / 8.0 * w
        t = B.text(str(yr), 30, (110, 90, 100), "SemiBold"); lay.alpha_composite(t, (int(max(x - t.width / 2, x0 - 10)), int(y0 + h + 12)))
    pts = [(x0 + (yr - 1995) / 8.0 * w, y0 + h - v / 5400 * h) for yr, v in NASDAQ]
    total = len(pts) - 1; n = prog * total
    seg_pts = pts[: int(n) + 1]
    if int(n) < total:
        a, b = pts[int(n)], pts[int(n) + 1]; f = n - int(n)
        seg_pts = seg_pts + [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)]
    peak = 8
    up = seg_pts[: peak + 1]; down = seg_pts[peak:]
    if len(up) > 1: d.line(up, fill=GREEN + (255,), width=10, joint="curve")
    if len(down) > 1: d.line(down, fill=RED + (255,), width=10, joint="curve")
    if seg_pts: x, y = seg_pts[-1]; d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=INK + (255,))
    img.alpha_composite(lay)
    return pts[peak], pts[-1]


def s_dotcom(img, lt, c):
    lid = "03"
    head(img, lt, 0.2, "Dot-com bubble · 2000", NAVY)
    t_burst = pt(c, lid, "ពេលពពុះផ្ទុះ"); t80 = pt(c, lid, "ប៉ែតសិប"); tam = pt(c, lid, "អាម៉ាហ្សូន")
    if HORIZ: x0, y0, w, h = 260, 260, 900, 520
    else: x0, y0, w, h = 120, 560, 840, 560
    prog = 0.5 * ease_io(seg(lt, 0.6, t_burst)) + 0.5 * ease_io(seg(lt, t_burst, t80 + 0.3))
    peak, end = chart(img, lt, x0, y0, w, h, prog, t_burst)
    put(img, label("Nasdaq", 34, NAVY), x0 + 70, y0 + 10, scale=pop(lt, 0.6))
    for i, (dx, dy) in enumerate(((0.1, 0.55), (0.3, 0.3), (0.55, 0.12))):
        k = pop(lt, pt(c, lid, "ដតខម") + 0.2 * i) * fade_out(lt, t_burst)
        put(img, B.pill(".com", 34, SKY), x0 + dx * w, y0 + dy * h + bob(lt, i), scale=k)
    if lt > t_burst - 0.2: put(img, B.pill("2000 peak", 32, GOLD, INK), peak[0], peak[1] - 50, scale=pop(lt, t_burst - 0.2))
    put(img, B.pill("−78%", 64, RED), *((end[0] - 60, end[1] - 120) if True else (0, 0)), scale=pop(lt, t80), rot=-4)
    if HORIZ: ax, ay, dyy = 1480, 380, 130
    else: ax, ay, dyy = CX - 200, 1330, 0
    for i, nm in enumerate(("Amazon", "Google")):
        k = pop(lt, tam + 0.35 * i)
        if HORIZ: put(img, B.pill(nm, 44, MINT, icon_name="check", icol=WHITE), ax, ay + i * dyy, scale=k)
        else: put(img, B.pill(nm, 42, MINT, icon_name="check", icol=WHITE), ax + i * 400, ay, scale=k)
    if lt > tam: put(img, label("បានរស់រានមានជីវិត", 40, GREEN), *((ax, ay + 2 * dyy) if HORIZ else (CX, ay + 110)), scale=pop(lt, tam + 0.6))


def s_ai(img, lt, c):
    lid = "04"
    head(img, lt, 0.2, "Today: AI bubble?", PINK)
    items = (("បន្ទះឈីប", "chip", "AI chips", SKY), ("មជ្ឈមណ្ឌលទិន្នន័យ", "server", "Data centers", LILAC), ("លុយខ្ចី", "debt", "Borrowed money", ORANGE))
    for i, (w, ic, en, col) in enumerate(items):
        k = pop(lt, pt(c, lid, w) - 0.15)
        if HORIZ: x, y = CX - 520 + i * 520, SC[1] - 40
        else: x, y = CX, SC[1] - 400 + i * 200
        put(img, icon_tile(ic, 170 if HORIZ else 150, col), x if HORIZ else x - 260, y + bob(lt, i), scale=k)
        put(img, label(en, 40, INK), x if HORIZ else x + 110, y + (150 if HORIZ else 0), scale=k)
    tq = pt(c, lid, "សំណួរគឺ")
    k = pop(lt, tq)
    put(img, B.starburst(80, fill=GOLD), *((CX - 300, SC[1] + 260) if HORIZ else (CX, SC[1] + 240)), scale=k * (1 + 0.05 * math.sin(lt * 5)))
    put(img, label("?", 100), *((CX - 300, SC[1] + 255) if HORIZ else (CX, SC[1] + 235)), scale=k)
    put(img, B.pill("AI profit ≥ cost ?", 46, NAVY), *((CX + 120, SC[1] + 260) if HORIZ else (CX, SC[1] + 410)), scale=pop(lt, tq + 0.4))


def s_crisis(img, lt, c):
    lid = "05"
    head(img, lt, 0.2, "2008  vs  Today", NAVY)
    tsp = pt(c, lid, "រាលដាល"); tecb = pt(c, lid, "ធនាគារកណ្តាលអឺរ៉ុប")
    cols = (("2008", ("house", "Home loans", ORANGE), ("bank", "Banks", SKY), ("globe", "Economy", RED)),
            ("Today", ("ai", "AI + debt", PINK), ("bank", "Banks", SKY), ("globe", "Economy", RED)))
    for j, (ttl, *chain) in enumerate(cols):
        x = (CX - 420 + j * 840) if HORIZ else (CX - 230 + j * 460)
        y0 = SC[1] - (250 if HORIZ else 430)
        put(img, B.pill(ttl, 48, NAVY if j == 0 else PINK), x, y0, scale=pop(lt, 0.5 + 0.3 * j))
        for i, (ic, en, col) in enumerate(chain):
            ti = 0.9 + 0.3 * j if i == 0 else tsp + 0.4 * i + 0.15 * j
            y = y0 + (140 if HORIZ else 190) + i * (145 if HORIZ else 215)
            shake = math.sin(lt * 30) * 5 * seg(lt, ti, ti + 0.3) * fade_out(lt, ti + 0.6) if i else 0
            put(img, icon_tile(ic, 110 if HORIZ else 130, col), x - (120 if HORIZ else 0) + shake, y, scale=pop(lt, ti))
            put(img, label(en, 34, INK), x + (60 if HORIZ else 0), y + (0 if HORIZ else 92), scale=pop(lt, ti + 0.05))
            if i: put(img, label("↓", 40, RED), x - (120 if HORIZ else 0), y - (73 if HORIZ else 84), scale=pop(lt, ti - 0.15))
    put(img, B.pill("ECB, Nov 2026: AI boom has \"parallels\"", 34, GOLD, INK), *((CX, 885) if HORIZ else (CX, 1440)), scale=pop(lt, tecb))


def s_other(img, lt, c):
    lid = "06"
    head(img, lt, 0.2, "The other side", MINT)
    tilt = 10 * math.sin(lt * 1.4) * ease_io(seg(lt, 0.6, 1.4))
    cx, cy = SC[0], SC[1] + (40 if HORIZ else 60)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    arm = 520 if HORIZ else 400; a = math.radians(tilt)
    lx, ly = cx - arm * math.cos(a), cy - arm * math.sin(a); rx, ry = cx + arm * math.cos(a), cy + arm * math.sin(a)
    d.polygon([(cx, cy), (cx - 80, cy + 300), (cx + 80, cy + 300)], fill=GREY + (255,), outline=INK + (255,))
    d.line((lx, ly, rx, ry), fill=INK + (255,), width=14)
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=GOLD + (255,), outline=INK + (255,), width=5)
    img.alpha_composite(lay)
    k = pop(lt, 0.5)
    put(img, bubble(130 if HORIZ else 120, txt="Bubble?", tsize=36), lx, ly - 140, scale=k)
    put(img, icon_tile("up", 200 if HORIZ else 180, GREEN), rx, ry - 130, scale=pop(lt, pt(c, lid, "កំណើនពិតប្រាកដ")))
    put(img, label("Real growth?", 38, GREEN), rx, ry + 70, scale=pop(lt, pt(c, lid, "កំណើនពិតប្រាកដ") + 0.1))
    tq = pt(c, lid, "គ្មាននរណា")
    put(img, B.pill("គ្មាននរណាដឹងច្បាស់", 46, NAVY), *((CX, 250) if HORIZ else (CX, SC[1] + 460)), scale=pop(lt, tq))


def s_lessons(img, lt, c):
    lid = "07"
    head(img, lt, 0.2, "3 lessons", GOLD, INK)
    L = (("ទីមួយ", "1", "តម្លៃខ្ពស់ ≠ រកលុយបានច្រើន", "High price ≠ high profit", SKY),
         ("ទីពីរ", "2", "ការរំភើបហួសហេតុ → ពពុះ", "Hype can make a bubble", PINK),
         ("ទីបី", "3", "ស្វែងយល់ មុនសម្រេចចិត្ត", "Understand before deciding", MINT))
    for i, (w, n, kh, en, col) in enumerate(L):
        k = pop(lt, pt(c, lid, w) - 0.1)
        y = SC[1] - (200 if HORIZ else 330) + i * (210 if HORIZ else 260)
        put(img, card((kh,), 1150 if HORIZ else 920, WHITE, 44, en, 30, ("num", n, col)), CX, y, scale=k, rot=(-1.5 if i % 2 else 1.5) * (1 - k))


def s_cta(img, lt, c):
    k = pop(lt, 0.1, 0.6, 2.4)
    lx, ly = ((560, 470) if HORIZ else (540, 620))
    put(img, B.with_shadow(logo_spr(300 if HORIZ else 330), 0), lx, ly + bob(lt, 0, 8), scale=k)
    put(img, B.text("Follow", 70, INK), *((1300, 330) if HORIZ else (540, 940)), scale=pop(lt, 0.3))
    put(img, B.text("Seksaa Tech", 120, NAVY), *((1300, 470) if HORIZ else (540, 1080)), scale=pop(lt, 0.6))
    put(img, B.pill("រៀនបច្ចេកវិទ្យាថ្មីៗ ជារៀងរាល់សប្តាហ៍", 38, BRAND_GOLD, INK), *((1300, 620) if HORIZ else (540, 1240)), scale=pop(lt, 0.9))
    kc = seg(lt, 1.2, 1.6)
    if kc > 0:
        ct = B.text(f"{contact.PHONE_LABEL}: {contact.PHONE}   ·   {contact.EMAIL_TECH}", 34 if HORIZ else 30, INK, "SemiBold")
        put(img, ct, *((W / 2, 860) if HORIZ else (540, 1400)), alpha=kc)
    B.confetti(img, lt, 0.7, *((1300, 470) if HORIZ else (540, 1080)), n=26, spread=0.9, seed=21)


SCENES = {"hook": s_hook, "define": s_define, "form": s_form, "dotcom": s_dotcom, "ai": s_ai, "crisis": s_crisis,
          "other": s_other, "lessons": s_lessons, "cta": s_cta}
TRANS = {1: "wipe", 2: "slide", 3: "wipe", 4: "slide", 5: "wipe", 6: "slide", 7: "wipe", 8: "wipe"}
R.SCENES, R.TRANS = SCENES, TRANS


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = R.scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]; kind = TRANS.get(b, "wipe")
        if kind != "none" and bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = R.scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else R.scene_frame(b, gt, tl)
            col = (SKY, MINT, PINK, GOLD)[b % 4]
            img = B.circle_wipe(A_, B_, k, col) if kind == "wipe" else B.slide_push(A_, B_, k)
    if gt < 0.5:
        m = Image.new("L", img.size, 0); r = math.hypot(W, H) / 2 * ease_io(gt / 0.5)
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
        bg = Image.new("RGB", img.size, NAVY); bg.paste(img, (0, 0), m); img = bg
    return B.camera(img, 1.02 + 0.012 * math.sin(gt * 0.7))


R.frame_at = frame_at

# ---------------------------------------------------------------- 4:5 feed version (FOURFIVE=1): 9:16 content band on a 1080x1350 canvas
FOURFIVE = bool(os.environ.get("FOURFIVE")) and not HORIZ
BAND = (250, 1730)


def frame_45(gt, tl):
    f = frame_at(gt, tl)
    band = f.crop((0, BAND[0], W, BAND[1]))
    s = 1350 / band.height; bw = int(W * s)
    bg = B.background((1080, 1350), gt).convert("RGB")
    fg = band.resize((bw, 1350), Image.LANCZOS)
    m = Image.new("L", fg.size, 255); d = ImageDraw.Draw(m)
    for x in range(30): d.line([(x, 0), (x, 1350)], fill=int(255 * x / 30)); d.line([(bw - 1 - x, 0), (bw - 1 - x, 1350)], fill=int(255 * x / 30))
    bg.paste(fg, ((1080 - bw) // 2, 0), m)
    return bg


def render_chunk_45(args):
    f0, f1, tl, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1350", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_45(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


SHOT = frame_45 if FOURFIVE else frame_at          # stills
CHUNK = render_chunk_45 if FOURFIVE else R._render_chunk


def cover():
    """1080x1350 feed cover; key content inside the centre 1:1 square (y 135..1215)."""
    img = B.background((1080, 1350), 2.0)
    for i, (x, y, r) in enumerate(((150, 240, 46), (930, 300, 60), (120, 1000, 38), (960, 1050, 52))): put(img, bubble(r), x, y, alpha=0.8)
    put(img, B.pill("Seksaa Tech · Explainer", 34, NAVY), 540, 190)
    put(img, bubble(270), 540, 560)
    put(img, label("Tech Bubble", 76, NAVY), 540, 545)
    put(img, B.pill("AI · Dot-com · 2008", 34, GOLD, INK), 540, 650)
    put(img, B.pill("តើ Tech Bubble ជាអ្វី?", 66, PINK), 540, 920, rot=-2)
    put(img, label("ពពុះបច្ចេកវិទ្យា ពន្យល់ងាយៗ ជាភាសាខ្មែរ", 44, INK), 540, 1050)
    put(img, B.starburst(64, fill=RED), 850, 360, rot=10)
    put(img, label("POP!", 34, WHITE), 850, 358, rot=10)
    put(img, B.with_shadow(logo_spr(120), 0), 120, 1240)
    put(img, label("Seksaa Tech", 46, NAVY), 360, 1240)
    return img.convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph, after=None: s0 + pt(c, lid, ph, after)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh" if TRANS.get(i) == "wipe" else "swipe", -14))
        if sc == "hook": out += [(s0 + 0.3, "pop", -11), (at("តើពពុះ"), "ding", -14)]
        elif sc == "define": out += [(s0 + 0.5, "pop", -11), (at("ប្រាក់ចំណេញពិត"), "kaching", -14), (at("ខាងក្នុងទទេ"), "pop", -12)]
        elif sc == "form": out += [(at(w) - 0.05, "pop", -11) for w in ("ដំបូង", "បន្ទាប់មក", "ចុងក្រោយ")] + [(at("ពពុះផ្ទុះ"), "impact", -10)]
        elif sc == "dotcom": out += [(at("ពេលពពុះផ្ទុះ"), "whoosh", -14), (at("ប៉ែតសិប"), "impact", -12), (at("អាម៉ាហ្សូន"), "ding", -14)]
        elif sc == "ai": out += [(at(w) - 0.15, "pop", -11) for w in ("បន្ទះឈីប", "មជ្ឈមណ្ឌលទិន្នន័យ", "លុយខ្ចី")] + [(at("សំណួរគឺ"), "ding", -15)]
        elif sc == "crisis": out += [(at("រាលដាល") + 0.4 * k, "click", -12) for k in (1, 2)] + [(at("ធនាគារកណ្តាលអឺរ៉ុប"), "pop", -12)]
        elif sc == "other": out += [(s0 + 0.5, "pop", -12), (at("កំណើនពិតប្រាកដ"), "sparkle", -13), (at("គ្មាននរណា"), "ding", -15)]
        elif sc == "lessons": out += [(at(w) - 0.1, "pop", -10) for w in ("ទីមួយ", "ទីពីរ", "ទីបី")]
        elif sc == "cta": out += [(s0 + 0.1, "pop", -9), (s0 + 0.7, "sparkle", -10)]
    return out


R.cues = cues


def main():
    if os.environ.get("COVER"):
        OUT_DIR.mkdir(parents=True, exist_ok=True); p = OUT_DIR / f"{OUT_NAME}_cover_1080x1350.png"; cover().save(p); print("->", p); return
    clips = R.load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else ("4x5" if FOURFIVE else "9x16")
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: SHOT(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_{tag}_KH.mp4"
    tmp = D / "out" / tag; tmp.mkdir(parents=True, exist_ok=True)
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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32"); n = len(vom)
    bed = music.bed(n / SR, SR)[:n]
    env = np.abs(vom); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode="same"); env /= env.max() + 1e-9
    duck = 10 ** ((-22 - 8 * np.clip(env * 4, 0, 1)) / 20)
    tail = int((tl[-1]["start"] + tl[-1]["vs"] + tl[-1]["vo"]) * SR)
    if tail < n: duck[tail:] = np.linspace(duck[tail], 10 ** (-13 / 20), n - tail)
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-10 / 20)
    m = min(n, len(bus)); sf.write(tmp / "mix.wav", vom[:m] + bed[:m] * duck[:m] + bus[:m], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(CHUNK, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
