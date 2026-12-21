"""Number systems tutorial (decimal, binary, hex, octal): Khmer VO (Maly, tutorial), motion style 2 `bright`.

cd ad_motion && ../.venv/bin/python number_systems/render_numsys.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python number_systems/render_numsys.py -> 16:9
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> number_systems/out/stills_<fmt>/<id>_<pct>.jpg
Reuses iinvited_lib/render_lib (captions, timeline, VO trim, chunked render) via module overrides.
Script: ~/Documents/Videos/seksaahub/number_systems/NumberSystems_Script_KH.md (approved v2).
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
from render_lib import B, sfx, put, pop, seg, ease_out, ease_io, back, INK, WHITE, GOLD, MINT, SKY, LILAC, ORANGE, PINK  # noqa: E402

HORIZ, W, H, FPS = R.HORIZ, R.W, R.H, R.FPS
NAVY = (8, 43, 81)
RED = (235, 70, 60)
GREY = (190, 180, 175)
C10, C2, C16, C8 = SKY, MINT, ORANGE, LILAC
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "number_systems" / "vo"))
R.END_HOLD = 3.0
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/number_systems"
OUT_NAME = "Seksaa_NumberSystems"
LOGO = ROOT / "assets" / "seksaa_logo.jpg"

# layout: header pill, stage centre
if HORIZ:
    HEAD = (960, 115); SC = (960, 500); U = 1.0
else:
    HEAD = (540, 330); SC = (540, 930); U = 1.0
CX = W / 2


# ---------------------------------------------------------------- timing
def pt(c, lid, phrase, after=None):
    """Local time (scene clock) when `phrase` is spoken; `after` = search only after that phrase."""
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    s = 0
    if after:
        j = txt.find(after.replace(" ", ""))
        s = j + len(after.replace(" ", "")) if j >= 0 else 0
    i = txt.find(phrase.replace(" ", ""), s)
    return c["vs"] + (i / max(1, len(txt)) * c["vo"] if i >= 0 else 0.0)


def head(img, lt, t0, label, fill, fg=WHITE, xy=None, size=None, alpha=1.0):
    k = pop(lt, t0)
    put(img, B.pill(label, size or (50 if HORIZ else 54), fill, fg), *(xy or HEAD), scale=k, rot=-2 * (1 - k), alpha=alpha)


def fade_out(lt, t0, d=0.35): return 1 - seg(lt, t0, t0 + d)


def bob(lt, i, amp=6): return amp * math.sin(lt * 2.2 + i * 1.3)


# ---------------------------------------------------------------- sprites
@functools.lru_cache(maxsize=512)
def tile(txt, s, fill=WHITE, fg=INK, size=None, r=None):
    """Square-ish digit tile with outline + hard shadow."""
    t = B.text(txt, size or int(s * 0.56), fg)
    w = max(s, t.width + 10)
    bx = B.box(w, s, r or s // 5, fill).copy()
    bx.alpha_composite(t, ((w - t.width) // 2, (s - t.height) // 2 - 2))
    return bx


@functools.lru_cache(maxsize=64)
def label(txt, size=34, fill=INK, weight="Bold"): return B.text(txt, size, fill, weight)


@functools.lru_cache(maxsize=8)
def hand(s, flip=False):
    S = s * 3; im = Image.new("RGBA", (S, int(S * 1.25)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(6, S // 28); col = (255, 214, 170, 255); ink = INK + (255,)
    fingers = [(0.10, 0.42, 0.30), (0.30, 0.10, 0.48), (0.47, 0.04, 0.64), (0.64, 0.10, 0.80), (0.80, 0.30, 0.96)]
    for x0, y0, x1 in fingers[1:]:
        d.rounded_rectangle((S * x0, S * y0, S * x1 - S * 0.02, S * 0.75), S * 0.08, fill=col, outline=ink, width=ow)
    d.rounded_rectangle((S * 0.03, S * 0.52, S * 0.40, S * 0.70), S * 0.08, fill=col, outline=ink, width=ow)  # thumb
    d.rounded_rectangle((S * 0.20, S * 0.50, S * 0.94, S * 1.2), S * 0.18, fill=col, outline=ink, width=ow)
    d.rectangle((S * 0.24, S * 0.48, S * 0.90, S * 0.62), fill=col)
    im = im.resize((s, int(s * 1.25)), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


@functools.lru_cache(maxsize=16)
def bulb(s, on):
    S = s * 3; im = Image.new("RGBA", (S, int(S * 1.45)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(6, S // 26); ink = INK + (255,)
    glass = (255, 222, 60, 255) if on else (225, 222, 215, 255)
    if on:
        for a in range(8):
            ang = a * math.pi / 4 - math.pi / 2
            x0, y0 = S / 2 + math.cos(ang) * S * 0.47, S * 0.46 + math.sin(ang) * S * 0.47
            x1, y1 = S / 2 + math.cos(ang) * S * 0.6, S * 0.46 + math.sin(ang) * S * 0.6
            d.line((x0, y0, x1, y1), fill=GOLD + (255,), width=ow * 2)
    d.ellipse((S * 0.14, S * 0.10, S * 0.86, S * 0.82), fill=glass, outline=ink, width=ow)
    d.rectangle((S * 0.34, S * 0.80, S * 0.66, S * 1.12), fill=(150, 150, 160, 255), outline=ink, width=ow)
    d.line((S * 0.34, S * 0.91, S * 0.66, S * 0.91), fill=ink, width=ow // 2)
    d.line((S * 0.34, S * 1.01, S * 0.66, S * 1.01), fill=ink, width=ow // 2)
    d.line((S * 0.40, S * 0.62, S * 0.45, S * 0.42, S * 0.55, S * 0.42, S * 0.60, S * 0.62), fill=ink, width=ow // 2)
    return im.resize((s, int(s * 1.45)), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def led(s, on, col=RED):
    S = s * 3; im = Image.new("RGBA", (S, int(S * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(6, S // 24); ink = INK + (255,)
    if on:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((-S * 0.2, -S * 0.25, S * 1.2, S * 1.1), fill=col + (90,))
        im.alpha_composite(g.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(S * 0.08)))
    body = col if on else tuple(int(v * 0.45 + 120) for v in col)
    d.rounded_rectangle((S * 0.15, S * 0.05, S * 0.85, S * 0.85), S * 0.34, fill=body + (255,), outline=ink, width=ow)
    d.rectangle((S * 0.15, S * 0.55, S * 0.85, S * 0.85), fill=body + (255,))
    d.line((S * 0.15, S * 0.55, S * 0.15, S * 0.85), fill=ink, width=ow); d.line((S * 0.85, S * 0.55, S * 0.85, S * 0.85), fill=ink, width=ow)
    d.rounded_rectangle((S * 0.05, S * 0.82, S * 0.95, S * 0.95), S * 0.03, fill=body + (255,), outline=ink, width=ow)
    d.line((S * 0.35, S * 0.95, S * 0.35, S * 1.55), fill=(120, 120, 130, 255), width=ow)
    d.line((S * 0.65, S * 0.95, S * 0.65, S * 1.45), fill=(120, 120, 130, 255), width=ow)
    if on: d.ellipse((S * 0.3, S * 0.16, S * 0.45, S * 0.4), fill=(255, 255, 255, 200))
    return im.resize((s, int(s * 1.6)), Image.LANCZOS)


@functools.lru_cache(maxsize=4)
def chip(s):
    S = s * 2; pad = int(S * 0.14); im = Image.new("RGBA", (S + 2 * pad, S + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ow = max(5, S // 40); ink = INK + (255,)
    for k in range(7):
        p = pad + S * (0.14 + k * 0.12)
        for a, b in (((p - 6, 0), (p + 6, pad + 4)), ((p - 6, S + pad - 4), (p + 6, S + 2 * pad)),
                     ((0, p - 6), (pad + 4, p + 6)), ((S + pad - 4, p - 6), (S + 2 * pad, p + 6))):
            d.rectangle((*a, *b), fill=(200, 200, 210, 255), outline=ink, width=max(2, ow // 2))
    d.rounded_rectangle((pad, pad, S + pad, S + pad), S * 0.06, fill=(52, 58, 82, 255), outline=ink, width=ow)
    g = 12; cell = S * 0.72 / g; o = pad + S * 0.14
    for i in range(g):
        for j in range(g):
            v = (i * 7 + j * 13) % 5
            col = (120, 230, 200, 255) if v in (0, 2) else (90, 100, 130, 255)
            d.rectangle((o + i * cell + 2, o + j * cell + 2, o + (i + 1) * cell - 2, o + (j + 1) * cell - 2), fill=col)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


def switch_spr(s, closed):
    """Knife switch between two terminals; closed = lever down on the contact."""
    im = Image.new("RGBA", (s * 3, s * 3 // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = INK + (255,)
    y = int(s * 1.0); ow = max(6, s // 9)
    d.line((0, y, s * 0.9, y), fill=ink, width=ow); d.line((s * 2.1, y, s * 3, y), fill=ink, width=ow)
    for x in (s * 0.9, s * 2.1): d.ellipse((x - s * 0.12, y - s * 0.12, x + s * 0.12, y + s * 0.12), fill=WHITE + (255,), outline=ink, width=ow // 2)
    ang = 0 if closed else -32
    ex = s * 0.9 + math.cos(math.radians(ang)) * s * 1.2; ey = y + math.sin(math.radians(ang)) * s * 1.2
    d.line((s * 0.9, y, ex, ey), fill=(MINT if closed else GREY) + (255,), width=int(ow * 1.6))
    return im


def arrow_spr(length, col=INK, txt=None, size=34, up=False):
    """Curved hop arrow pointing LEFT with a label above it."""
    w, h = int(length), 70
    im = Image.new("RGBA", (w + 20, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(w - 10 - (w - 30) * k / 20, 60 + h * 0.55 - math.sin(k / 20 * math.pi) * h * 0.55) for k in range(21)]
    d.line(pts, fill=col + (255,), width=7, joint="curve")
    x, y = pts[-1]; d.polygon([(x - 6, y + 2), (x + 20, y - 12), (x + 16, y + 16)], fill=col + (255,))
    if txt:
        t = B.text(txt, size, col); im.alpha_composite(t, (int(w / 2 - t.width / 2 + 10), max(0, int(60 + h * 0.0 - t.height + 18))))
    return im


@functools.lru_cache(maxsize=4)
def logo_spr(s):
    lg = Image.open(LOGO).convert("RGB").resize((s, s), Image.LANCZOS)
    bx = B.box(s + 30, s + 30, 34, WHITE).copy(); bx.paste(lg, (15, 15)); return bx


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    # rain of 0/1 behind
    rng = np.random.default_rng(4)
    cols = 14 if HORIZ else 9; lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for i in range(cols):
        x = (i + 0.5) * W / cols; sp = rng.uniform(120, 220); off = rng.uniform(0, H)
        for j in range(6):
            y = (off + lt * sp + j * 150) % (H + 200) - 100
            ch = "1" if (i * 3 + j) % 2 else "0"
            t = B.text(ch, 48, MINT if ch == "1" else SKY)
            put(lay, t, x, y, alpha=0.35)
    img.alpha_composite(lay)
    t0, t1 = pt(c, lid, "សូន្យ"), pt(c, lid, "លេខមួយ")
    kt = pop(lt, 0.3) * fade_out(lt, t0 - 0.4)
    put(img, B.pill("Number Systems", 72 if HORIZ else 64, INK, WHITE), CX, SC[1] - (40 if HORIZ else 120), scale=kt)
    put(img, label("10 · 2 · 16 · 8", 60, INK), CX, SC[1] + (110 if HORIZ else 40), scale=kt)
    tq = pt(c, lid, "ហេតុអ្វី"); t4 = pt(c, lid, "បួនប្រភេទ")
    out = fade_out(lt, t4 - 0.2)
    s = 260 if HORIZ else 300
    for k, (ch, t, col) in enumerate((("0", t0, SKY), ("1", t1, MINT))):
        x = CX + (-1 if k == 0 else 1) * s * 0.62
        sx, sy = B.squash(lt, t + 0.3)
        put(img, tile(ch, s, col, WHITE), x, SC[1] - (60 if HORIZ else 120) + bob(lt, k), scale=pop(lt, t), sx=sx, sy=sy, alpha=out)
    kq = pop(lt, tq)
    put(img, B.starburst(70, fill=GOLD), CX, SC[1] + (210 if HORIZ else 180), scale=kq * (1 + 0.05 * math.sin(lt * 5)), alpha=out)
    put(img, label("?", 90), CX, SC[1] + (205 if HORIZ else 175), scale=kq, alpha=out)
    names = (("Decimal", C10), ("Binary", C2), ("Hexadecimal", C16), ("Octal", C8))
    for i, (n, col) in enumerate(names):
        if HORIZ: x, y = CX + (i - 1.5) * 430, SC[1]
        else: x, y = CX, SC[1] - 330 + i * 170
        put(img, B.pill(n, 50, col), x, y + bob(lt, i), scale=pop(lt, t4 + 0.18 * i), rot=(-3 if i % 2 else 3) * (1 - pop(lt, t4 + 0.18 * i)))


def draw_digits(img, lt, t0, digits, fill, s, cx, cy, per_row, gap=1.15, stagger=0.07, hi=None, alpha=1.0, fg=INK):
    n = len(digits); rows = math.ceil(n / per_row)
    for k, ch in enumerate(digits):
        r, q = divmod(k, per_row); m = min(per_row, n - r * per_row)
        x = cx + (q - (m - 1) / 2) * s * gap; y = cy + (r - (rows - 1) / 2) * s * gap
        f = fill(ch) if callable(fill) else fill
        put(img, tile(ch, s, f, fg if f == WHITE else WHITE), x, y, scale=pop(lt, t0 + k * stagger) * (1.12 if hi == k else 1), alpha=alpha)


def s_decimal(img, lt, c):
    lid = "01"
    head(img, lt, 0.15, "Decimal · Base 10", C10)
    td = pt(c, lid, "សូន្យដល់ប្រាំបួន"); th = pt(c, lid, "ម្រាមដៃ"); to = pt(c, lid, "ពេលរាប់ហួស")
    if HORIZ: draw_digits(img, lt, td, "0123456789", WHITE, 118, CX, 330, 10)
    else: draw_digits(img, lt, td, "0123456789", WHITE, 150, CX, 640, 5)
    # ten fingers
    kh = pop(lt, th); hx, hy = ((520, 700) if HORIZ else (540, 990))
    for k in (-1, 1): put(img, hand(170 if HORIZ else 190, k > 0), hx + k * (110 if HORIZ else 125), hy, scale=kh, rot=k * 8)
    put(img, B.pill("10 fingers", 36, C10), hx, hy + (175 if HORIZ else 180), scale=pop(lt, th + 0.25))
    # odometer 09 -> 10
    ko = pop(lt, to); ox, oy = ((1400, 690) if HORIZ else (540, 1440))
    roll = ease_io(seg(lt, to + 1.0, to + 1.8))
    s = 170
    for q in range(2):
        x = ox + (q - 0.5) * s * 1.08
        frame = B.box(s, int(s * 1.2), 24, WHITE).copy()
        cell = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        a, b = ("0", "1") if q == 0 else ("9", "0")
        for dd, y in ((a, -roll), (b, 1 - roll)):
            t = B.text(dd, 120, C10 if (q == 0 and dd == "1") else INK)
            cell.alpha_composite(t, ((s - t.width) // 2, int((s * 1.2 - t.height) / 2 + y * s * 1.2) + 0)) if abs(y) < 1 else None
        m = Image.new("L", frame.size, 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, s - 8, int(s * 1.2) - 8), 18, fill=255)
        frame.paste(cell, (0, 0), Image.composite(cell.getchannel("A"), Image.new("L", frame.size, 0), m))
        put(img, frame, x, oy, scale=ko)
    put(img, label("tens  ·  ones", 34, INK, "SemiBold"), ox, oy - s * 0.85, scale=ko)
    if roll >= 1: B.confetti(img, lt, to + 1.8, ox, oy, n=14, spread=0.4, seed=5)


def s_decimal_use(img, lt, c):
    lid = "02"
    head(img, lt, 0.1, "We use Base 10 for…", C10)
    items = (("5,000៛", "Money", "លុយ", (60, 170, 90)), ("$2.50", "Prices", "តម្លៃ", ORANGE),
             ("10:30", "Time", "ម៉ោង", SKY), ("95/100", "Scores", "ពិន្ទុ", LILAC))
    for i, (big, name, ph, col) in enumerate(items):
        t0 = pt(c, lid, ph) - 0.15
        if HORIZ: x, y = 300 + i * 440, 520
        else: x, y = 540 + (-1 if i % 2 == 0 else 1) * 235, 760 + (i // 2) * 420
        bw, bh = (380, 330) if HORIZ else (420, 360)
        card = B.box(bw, bh, 36, WHITE).copy()
        band = B.box(bw, 90, 36, col, shadow=0); card.alpha_composite(band, (0, 0))
        n = B.text(name, 44, WHITE); card.alpha_composite(n, ((bw - n.width) // 2, (90 - n.height) // 2))
        bt = B.text(big, 84 if len(big) < 7 else 72, INK); card.alpha_composite(bt, ((bw - bt.width) // 2, 90 + (bh - 90 - bt.height) // 2))
        k = pop(lt, t0)
        put(img, card, x, y + bob(lt, i, 5), scale=k, rot=(2 if i % 2 else -2) * k)


PV10 = ("1000", "100", "10", "1"); PV2 = ("8", "4", "2", "1")
if HORIZ: ROW10_Y, ROW2_Y, ROWX, PS = 420, 720, 1060, 200
else: ROW10_Y, ROW2_Y, ROWX, PS = 760, 1180, 540, 168


def pv_row(img, lt, y, vals, col, times, arrow_txt, row_label, t_label, alpha=1.0):
    """Row of 4 place boxes; box k (right to left) appears at times[k]; ×N arrows hop leftwards."""
    gap = PS * 1.12 if HORIZ else PS * 1.22
    xs = [ROWX + (q - 1.5) * gap for q in range(4)]
    put(img, B.pill(row_label, 38, col), (ROWX - 2.5 * gap - 70) if HORIZ else CX, y if HORIZ else y - PS * 1.45,
        scale=pop(lt, t_label), alpha=alpha)
    for r in range(4):                       # r = 0 rightmost
        q = 3 - r; t = times[r]
        k = pop(lt, t)
        hi = 0.12 * math.exp(-max(0, lt - t) * 3) if lt > t else 0
        put(img, tile(vals[q], PS, col if r == 0 else WHITE, WHITE if r == 0 else INK, size=int(PS * (0.42 if len(vals[q]) > 2 else 0.5))),
            xs[q], y, scale=k * (1 + hi), alpha=alpha)
        if r > 0:
            ka = seg(lt, t - 0.35, t)
            if ka > 0:
                a = arrow_spr(gap * 0.95, col, arrow_txt, 34)
                put(img, a, (xs[q] + xs[q + 1]) / 2, y - PS * 0.72, alpha=ka * alpha, scale=0.8 + 0.2 * ka)


def s_place10(img, lt, c):
    lid = "03"
    tpv = pt(c, lid, "ចូរយើងមើល")
    a = fade_out(lt, tpv)
    head(img, lt, 0.1, "Binary · Base 2", C2, alpha=a)
    s = 240
    for k, ch in enumerate("01"):
        put(img, tile(ch, s, C2, WHITE), CX + (k - 0.5) * s * 1.3, SC[1], scale=pop(lt, pt(c, lid, "លេខសូន្យ" if k == 0 else "លេខមួយ")), alpha=a)
    if lt < tpv: return
    head(img, lt, tpv, "Place value", GOLD, INK)
    tr = pt(c, lid, "ខ្ទង់ស្តាំបំផុត"); t10 = pt(c, lid, "ដប់", after="គឺមួយ"); t100 = pt(c, lid, "មួយរយ"); t1k = pt(c, lid, "មួយពាន់")
    pv_row(img, lt, ROW10_Y, PV10, C10, (tr, t10, t100, t1k), "×10", "Base 10", tpv + 0.3)
    if HORIZ:
        put(img, label("← move left", 32, INK, "SemiBold"), ROWX, ROW10_Y + PS * 0.8, alpha=seg(lt, t10 - 0.6, t10))


def s_place2(img, lt, c):
    lid = "04"
    head(img, lt, -1, "Place value", GOLD, INK)
    pv_row(img, lt, ROW10_Y, PV10, C10, (-9, -9, -9, -9), "×10", "Base 10", -9)
    t1 = pt(c, lid, "គឺមួយ"); t2 = pt(c, lid, "ពីរ", after="គឺមួយ"); t4 = pt(c, lid, "បួន", after="គឺមួយ"); t8 = pt(c, lid, "ប្រាំបី")
    pv_row(img, lt, ROW2_Y, PV2, C2, (t1, t2, t4, t8), "×2", "Base 2", 0.2)
    tb = pt(c, lid, "ប៊ីត")
    kb = pop(lt, tb)
    if kb > 0:
        on = int((lt - tb) / 0.6) % 2 == 1
        bx, by = ((1720, 720) if HORIZ else (420, 1500))
        put(img, tile("1" if on else "0", 130, C2 if on else WHITE, WHITE if on else INK), bx, by, scale=kb)
        lx, ly = ((1720, 840) if HORIZ else (700, 1500))
        put(img, B.pill("bit = 0 or 1", 36, INK, WHITE), lx, ly, scale=pop(lt, tb + 0.2))


def s_transistor(img, lt, c):
    lid = "05"
    head(img, lt, 0.05, "Why binary?", GOLD, INK)
    tt = pt(c, lid, "ត្រង់ស៊ីស្ទ័រ"); toff = pt(c, lid, "បិទ"); ton = pt(c, lid, "បើក"); tb = pt(c, lid, "អំពូល")
    kc = pop(lt, 0.3)
    mv = ease_io(seg(lt, tt - 0.2, tt + 0.6))
    cs = 300 if HORIZ else 340
    if HORIZ: cx, cy = CX + (-560 * mv), 520
    else: cx, cy = CX, 760 - 230 * mv
    put(img, chip(cs), cx, cy, scale=kc * (1 - 0.35 * mv))
    put(img, B.pill("billions of switches", 32, INK, WHITE), cx, cy + cs * (0.75 - 0.25 * mv), scale=pop(lt, pt(c, lid, "រាប់ពាន់លាន")) * (1 - mv))
    if lt < tt: return
    state_on = lt >= ton and (lt < tb + 0.8 or int((lt - tb - 0.8) / 0.7) % 2 == 0)
    if lt < toff: state_on = False
    k = pop(lt, tt)
    if HORIZ: sx, sy, bx, by, dx, dy = 900, 560, 1330, 500, 1700, 520
    else: sx, sy, bx, by, dx, dy = 330, 1130, 760, 1090, 540, 1340
    put(img, B.pill("Transistor = switch", 36, C2), (sx + bx) / 2 if HORIZ else 540, (sy - 260) if HORIZ else 860, scale=k)
    put(img, switch_spr(110, state_on), sx, sy, scale=k)
    put(img, bulb(200 if HORIZ else 210, state_on), bx, by, scale=k)
    kd = pop(lt, toff)
    lab = ("ON = 1" if state_on else "OFF = 0")
    put(img, tile("1" if state_on else "0", 150, C2 if state_on else WHITE, WHITE if state_on else INK), dx, dy, scale=kd)
    put(img, label(lab, 40), dx, dy + 120, scale=kd)


def wave_panel(w, h, levels, lt, col, bad):
    """Scrolling noisy signal over `levels` horizontal level lines."""
    pnl = B.box(w, h, 30, WHITE).copy(); d = ImageDraw.Draw(pnl)
    m = 40; top, bot = m + 30, h - m
    for L in range(levels):
        y = bot - (bot - top) * L / (levels - 1)
        d.line((m, y, w - m, y), fill=(210, 200, 195, 255), width=3)
    rng = np.random.default_rng(levels)
    seq = rng.integers(0, levels, 64) if levels > 2 else rng.integers(0, 2, 64)
    pts = []
    for k in range(0, w - 2 * m, 4):
        u = (k + lt * 160) / 70.0
        L = seq[int(u) % 64]
        noise = 0.11 * math.sin(u * 13.1) + 0.08 * math.sin(u * 29.7 + 1) + 0.06 * math.sin(u * 51.3 + 2)
        v = L / (levels - 1) + noise * (1.0 if levels == 2 else 1.0)
        pts.append((m + k, bot - (bot - top) * min(1.08, max(-0.08, v))))
    d.line(pts, fill=col + (255,), width=7, joint="curve")
    return pnl


def s_why2(img, lt, c):
    lid = "06"
    t10 = pt(c, lid, "បើប្រើដប់កម្រិត")
    if HORIZ: p1, p2, pw, ph = (500, 520), (1420, 520), 760, 430
    else: p1, p2, pw, ph = (540, 760), (540, 1300), 860, 400
    k1 = pop(lt, 0.2)
    put(img, wave_panel(pw, ph, 2, lt, C2, False), *p1, scale=k1)
    put(img, B.pill("2 levels: easy to read", 38, C2), p1[0], p1[1] - ph / 2 - 10, scale=pop(lt, 0.4))
    tok = pt(c, lid, "មិនសូវច្រឡំ")
    ko = pop(lt, tok)
    if ko > 0:
        put(img, B.box(120, 120, 60, MINT), p1[0] + pw / 2 - 40, p1[1] + ph / 2 - 40, scale=ko)
        put(img, B.icon("check", 80, WHITE), p1[0] + pw / 2 - 45, p1[1] + ph / 2 - 45, scale=ko)
    for lab, y in (("1", 0), ("0", 1)):
        put(img, label(lab, 46, C2), p1[0] - pw / 2 - 40, p1[1] - ph / 2 + 70 + y * (ph - 110), scale=k1)
    k2 = pop(lt, t10)
    put(img, wave_panel(pw, ph, 10, lt, RED, True), *p2, scale=k2)
    put(img, B.pill("10 levels: easy to confuse", 38, RED), p2[0], p2[1] - ph / 2 - 10, scale=pop(lt, t10 + 0.2))
    kx = pop(lt, pt(c, lid, "ងាយមានកំហុស"))
    if kx > 0:
        put(img, B.box(120, 120, 60, RED), p2[0] + pw / 2 - 40, p2[1] + ph / 2 - 40, scale=kx)
        put(img, label("✕", 80, WHITE), p2[0] + pw / 2 - 45, p2[1] + ph / 2 - 48, scale=kx)


def s_example(img, lt, c):
    lid = "07"
    head(img, lt, 0.05, "13 in Base 2", C2)
    ts = [pt(c, lid, "មួយ", after="គឺ")]
    ts.append(pt(c, lid, "មួយ", after="គឺមួយ")); ts.append(pt(c, lid, "សូន្យ", after="គឺមួយមួយ")); ts.append(pt(c, lid, "មួយ", after="មួយមួយសូន្យ"))
    tsum = pt(c, lid, "ព្រោះ"); teq = pt(c, lid, "ស្មើនឹង")
    bits = (1, 1, 0, 1)
    g = 230 if HORIZ else 230
    y = 470 if HORIZ else 880
    for q in range(4):
        x = CX + (q - 1.5) * g
        on = bits[q] == 1 and lt >= ts[q]
        put(img, tile(PV2[q], 110, C2, WHITE), x, y - 250, scale=pop(lt, 0.25 + q * 0.08))
        put(img, led(110, on, RED), x, y, scale=pop(lt, 0.3 + q * 0.08) * (1.08 if on and lt - ts[q] < 0.25 else 1))
        kd = pop(lt, ts[q])
        put(img, tile(str(bits[q]), 110, WHITE), x, y + 190, scale=kd)
    ks = pop(lt, tsum)
    eq = "8 + 4 + 1 = 13"
    put(img, B.pill(eq, 52, GOLD, INK), CX, y + 370 if not HORIZ else y + 350, scale=ks)
    if lt > teq: B.confetti(img, lt, teq, CX, y + 350, n=16, spread=0.5, seed=8)


HEXD = "0123456789ABCDEF"


def s_hex(img, lt, c):
    lid = "08"
    tlong = 0.2; tdig = pt(c, lid, "លេខសូន្យដល់ប្រាំបួន"); tlet = pt(c, lid, "អក្សរ"); t4 = pt(c, lid, "ខ្ទង់មួយ"); tD = pt(c, lid, "ឌី")
    a = fade_out(lt, tdig - 0.3)
    groups = ("1101", "0110", "1011", "1110"); hx = ("D", "6", "B", "E")
    if lt < tdig:
        put(img, B.pill("Long binary is hard to read", 40, INK, WHITE), CX, HEAD[1], scale=pop(lt, tlong), alpha=a)
        s = "".join(groups)
        put(img, label(s, 92 if HORIZ else 64, INK), CX, SC[1], scale=pop(lt, tlong + 0.2), alpha=a)
        return
    head(img, lt, tdig - 0.2, "Hexadecimal · Base 16", C16)
    mv = ease_io(seg(lt, t4 - 0.3, t4 + 0.3))
    fill = lambda ch: C16 if ch.isalpha() and lt >= tlet else WHITE
    if HORIZ: cy = 400 - 130 * mv; draw_digits(img, lt, tdig, HEXD, fill, 105, CX, cy, 8, stagger=0.06, alpha=1 - 0.6 * mv)
    else: cy = 820 - 110 * mv; draw_digits(img, lt, tdig, HEXD, fill, 130, CX, cy, 4, stagger=0.06, alpha=1 - 0.6 * mv)
    if lt < t4: return
    # 4 bits -> 1 hex digit
    g = 400 if HORIZ else 245; y = 580 if HORIZ else 1170
    for q in range(4):
        x = CX + (q - 1.5) * g
        k = pop(lt, t4 + 0.2 * q)
        hl = q == 0 and lt >= tD
        put(img, B.pill(groups[q], 40 if HORIZ else 34, C2 if hl else WHITE, WHITE if hl else INK), x, y, scale=k)
        ka = seg(lt, t4 + 0.2 * q + 0.3, t4 + 0.2 * q + 0.6)
        d = ImageDraw.Draw(img);
        if ka > 0:
            d.line((x, y + 55, x, y + 55 + 60 * ka), fill=INK + (255,), width=6)
            put(img, tile(hx[q], 120 if HORIZ else 110, C16, WHITE), x, y + 175, scale=pop(lt, t4 + 0.2 * q + 0.5) * (1.15 if hl else 1))
    put(img, B.pill("4 bits = 1 hex digit", 36, INK, WHITE), CX, y + (275 if HORIZ else 290), scale=pop(lt, t4 + 1.2))
    if lt >= tD: B.confetti(img, lt, tD, CX - 1.5 * g, y + 175, n=14, spread=0.35, seed=12)


def s_hex_use(img, lt, c):
    lid = "09"
    head(img, lt, 0.05, "Where we see Base 16", C16)
    items = [("កូដពណ៌", "Web colour", "#FF0000"), ("អង្គចងចាំ", "Memory address", "0x7FFE1A2C"), ("បណ្តាញ", "Network (MAC) address", "3C:22:FB:9A:10:4E")]
    for i, (ph, name, code) in enumerate(items):
        t0 = pt(c, lid, ph) - 0.2
        bw, bh = (520, 330) if HORIZ else (860, 300)
        x, y = ((380 + i * 580, 540) if HORIZ else (540, 700 + i * 360))
        card = B.box(bw, bh, 34, WHITE).copy()
        n = B.text(name, 40, C16); card.alpha_composite(n, ((bw - n.width) // 2, 24))
        ct = B.text(code, 54 if len(code) < 12 else 46, INK); card.alpha_composite(ct, ((bw - ct.width) // 2, bh // 2 - ct.height // 2 + 20))
        if i == 0:
            sw = B.box(110, 70, 16, (255, 0, 0), shadow=0); card.alpha_composite(sw, (bw // 2 - 55, bh - 100))
            ct2 = B.text("= red", 36, INK, "SemiBold"); card.alpha_composite(ct2, (bw // 2 + 70, bh - 100))
        k = pop(lt, t0)
        put(img, card, x, y + bob(lt, i, 4), scale=k, rot=(1.5 if i % 2 else -1.5) * k)


def s_octal(img, lt, c):
    lid = "10"
    head(img, lt, 0.05, "Octal · Base 8", C8)
    t3 = pt(c, lid, "ខ្ទង់មួយ"); tlx = pt(c, lid, "លីនុច"); t755 = pt(c, lid, "សិទ្ធិឯកសារ")
    mv = ease_io(seg(lt, tlx - 0.3, tlx + 0.3))
    a = 1 - mv
    if HORIZ: draw_digits(img, lt, pt(c, lid, "សូន្យដល់ប្រាំពីរ"), "01234567", WHITE, 115, CX, 330, 8, alpha=a)
    else: draw_digits(img, lt, pt(c, lid, "សូន្យដល់ប្រាំពីរ"), "01234567", WHITE, 140, CX, 640, 4, alpha=a)
    g = 300; y = 650 if HORIZ else 1090
    for q, (bits, dg) in enumerate((("001", "1"), ("101", "5"))):
        x = CX + (q - 0.5) * g
        put(img, B.pill(bits, 44, WHITE, INK), x, y, scale=pop(lt, t3 + 0.2 * q), alpha=a)
        put(img, tile(dg, 110, C8, WHITE), x, y + 150, scale=pop(lt, t3 + 0.4 + 0.2 * q), alpha=a)
    put(img, B.pill("3 bits = 1 octal digit  ·  13 = 15₈", 34, INK, WHITE), CX, y + 290, scale=pop(lt, t3 + 1.0), alpha=a)
    if lt < tlx - 0.3: return
    kt = pop(lt, tlx)
    tw, th = (980, 440) if HORIZ else (900, 560)
    term = B.box(tw, th, 30, (34, 30, 44)).copy(); d = ImageDraw.Draw(term)
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): d.ellipse((30 + i * 44, 26, 58 + i * 44, 54), fill=col + (255,))
    ty = 0.5
    typed = "$ chmod 755 file.sh"
    n = int(len(typed) * seg(lt, tlx + 0.3, tlx + 1.3))
    term.alpha_composite(B.text(typed[:n] + ("▌" if int(lt * 3) % 2 else ""), 46, (120, 240, 170), "SemiBold"), (40, 80))
    rows = (("7", "rwx", "owner"), ("5", "r-x", "group"), ("5", "r-x", "others"))
    for i, (dg, rwx, who) in enumerate(rows):
        k = seg(lt, t755 + i * 0.35, t755 + i * 0.35 + 0.3)
        if k > 0:
            yy = 180 + i * (75 if HORIZ else 110)
            t1 = B.text(dg, 52, C8); t2 = B.text(f"= {rwx}", 46, WHITE, "SemiBold"); t3_ = B.text(who, 40, (180, 175, 190), "SemiBold")
            for spr, x in ((t1, 70), (t2, 150), (t3_, 420 if HORIZ else 400)):
                s2 = spr.copy(); s2.putalpha(s2.getchannel("A").point(lambda v: int(v * k))); term.alpha_composite(s2, (x, yy))
    put(img, term, CX, (560 if HORIZ else 1050), scale=kt)


def s_summary(img, lt, c):
    lid = "11"
    tsame = pt(c, lid, "លេខដប់បីដដែល")
    a = fade_out(lt, tsame - 0.3)
    head(img, lt, 0.05, "In short", GOLD, INK, alpha=1)
    rows = (("Base 10", C10, "people", "user", pt(c, lid, "សម្រាប់មនុស្ស")),
            ("Base 2", C2, "computers", None, pt(c, lid, "សម្រាប់កុំព្យូទ័រ")),
            ("Base 16 · Base 8", C16, "short binary", None, pt(c, lid, "គោលដប់ប្រាំមួយ", after="កុំព្យូទ័រ")))
    for i, (b, col, who, ic, t0) in enumerate(rows):
        y = (330 + i * 180) if HORIZ else (650 + i * 240)
        k = pop(lt, t0)
        put(img, B.pill(b, 46, col), CX - (330 if HORIZ else 200), y, scale=k, alpha=a)
        put(img, label("→", 60), CX + (-40 if HORIZ else 40), y, scale=k, alpha=a)
        put(img, B.pill(who, 42, WHITE, INK), CX + (250 if HORIZ else 260), y, scale=pop(lt, t0 + 0.25), alpha=a)
    if lt < tsame - 0.3: return
    vals = (("13", C10, "Base 10"), ("1101", C2, "Base 2"), ("D", C16, "Base 16"), ("15", C8, "Base 8"))
    for i, (v, col, b) in enumerate(vals):
        if HORIZ: x, y = 300 + i * 440, 520
        else: x, y = 540 + (-1 if i % 2 == 0 else 1) * 230, 800 + (i // 2) * 420
        k = pop(lt, tsame + 0.25 * i)
        put(img, tile(v, 220, col, WHITE, size=110 if len(v) < 3 else 88), x, y + bob(lt, i, 5), scale=k)
        put(img, label(b, 36, INK, "SemiBold"), x, y + 160, scale=k)
        if i < 3 and HORIZ: put(img, label("=", 80), x + 220, y, scale=pop(lt, tsame + 0.25 * i + 0.15))
    if HORIZ is False:
        put(img, label("13 = 1101 = D = 15", 56), 540, 1330, scale=pop(lt, tsame + 1.2))
    B.confetti(img, lt, tsame + 0.9, CX, 520 if HORIZ else 1000, n=22, spread=0.8, seed=14)


def s_close(img, lt, c):
    k = pop(lt, 0.1, 0.6, 2.4)
    lx, ly = ((560, 470) if HORIZ else (540, 600))
    put(img, B.with_shadow(logo_spr(300 if HORIZ else 330), 0), lx, ly + bob(lt, 0, 8), scale=k)
    put(img, B.text("Learn more with", 70, INK), *((1300, 340) if HORIZ else (540, 920)), scale=pop(lt, 0.3))
    put(img, B.text("Seksaa Tech", 120, NAVY), *((1300, 480) if HORIZ else (540, 1060)), scale=pop(lt, 0.6))
    put(img, B.pill("Coding · Electronics · Ages 7–15", 36, GOLD, INK), *((1300, 620) if HORIZ else (540, 1210)), scale=pop(lt, 0.9))
    kc = seg(lt, 1.2, 1.6)
    if kc > 0:
        ct = B.text(f"{contact.PHONE_LABEL}: {contact.PHONE}   ·   {contact.EMAIL_TECH}", 34 if HORIZ else 30, INK, "SemiBold")
        put(img, ct, *((W / 2, 860) if HORIZ else (540, 1360)), alpha=kc)
    B.confetti(img, lt, 0.7, *((1300, 480) if HORIZ else (540, 1060)), n=26, spread=0.9, seed=21)


SCENES = {"hook": s_hook, "decimal": s_decimal, "decimal_use": s_decimal_use, "place10": s_place10, "place2": s_place2,
          "transistor": s_transistor, "why2": s_why2, "example": s_example, "hex": s_hex, "hex_use": s_hex_use,
          "octal": s_octal, "summary": s_summary, "close": s_close}
TRANS = {1: "wipe", 2: "slide", 3: "wipe", 4: "none", 5: "wipe", 6: "slide", 7: "slide", 8: "wipe", 9: "slide",
         10: "wipe", 11: "wipe", 12: "wipe"}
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
            col = (C10, C2, C16, C8)[b % 4]
            img = B.circle_wipe(A_, B_, k, col) if kind == "wipe" else B.slide_push(A_, B_, k)
    if gt < 0.5:
        m = Image.new("L", img.size, 0); r = math.hypot(W, H) / 2 * ease_io(gt / 0.5)
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
        bg = Image.new("RGB", img.size, NAVY); bg.paste(img, (0, 0), m); img = bg
    return B.camera(img, 1.02 + 0.012 * math.sin(gt * 0.7))


R.frame_at = frame_at


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; L = LINES[i]; lid, sc = L["id"], L["scene"]
        at = lambda ph, after=None: s0 + pt(c, lid, ph, after)
        if i > 0 and TRANS.get(i) != "none": out.append((s0 - R.XF / 2, "whoosh" if TRANS[i] == "wipe" else "swipe", -14))
        if sc == "hook": out += [(at("សូន្យ"), "pop", -10), (at("លេខមួយ"), "pop", -10), (at("ហេតុអ្វី"), "ding", -16)] + \
                [(at("បួនប្រភេទ") + 0.18 * k, "pop", -12) for k in range(4)]
        elif sc == "decimal": out += [(at("សូន្យដល់ប្រាំបួន") + 0.07 * k, "tick", -16) for k in range(10)] + \
                [(at("ម្រាមដៃ"), "pop", -11), (at("ពេលរាប់ហួស") + 1.0, "click", -10), (at("ពេលរាប់ហួស") + 1.8, "sparkle", -14)]
        elif sc == "decimal_use": out += [(at(p) - 0.15, "pop", -11) for p in ("លុយ", "តម្លៃ", "ម៉ោង", "ពិន្ទុ")]
        elif sc == "place10": out += [(at("ខ្ទង់ស្តាំបំផុត"), "pop", -10), (at("ដប់", "គឺមួយ"), "pop", -10), (at("មួយរយ"), "pop", -10), (at("មួយពាន់"), "pop", -10)]
        elif sc == "place2": out += [(at("គឺមួយ"), "pop", -10), (at("ពីរ", "គឺមួយ"), "pop", -10), (at("បួន", "គឺមួយ"), "pop", -10),
                                     (at("ប្រាំបី"), "pop", -10), (at("ប៊ីត"), "click", -10)]
        elif sc == "transistor": out += [(s0 + 0.3, "pop", -12), (at("ត្រង់ស៊ីស្ទ័រ"), "whoosh", -16), (at("បិទ"), "click", -8), (at("បើក"), "click", -8),
                                         (at("បើក") + 0.05, "ding", -18)]
        elif sc == "why2": out += [(s0 + 0.2, "pop", -12), (at("មិនសូវច្រឡំ"), "ding", -14), (at("បើប្រើដប់កម្រិត"), "pop", -12), (at("ងាយមានកំហុស"), "impact", -16)]
        elif sc == "example": out += [(at("មួយ", "គឺ"), "click", -9), (at("មួយ", "គឺមួយ"), "click", -9), (at("មួយ", "មួយមួយសូន្យ"), "click", -9),
                                      (at("ព្រោះ"), "pop", -10), (at("ស្មើនឹង"), "sparkle", -13)]
        elif sc == "hex": out += [(s0 + 0.4, "pop", -12), (at("ខ្ទង់មួយ"), "swipe", -14), (at("ឌី"), "ding", -14)]
        elif sc == "hex_use": out += [(at(p) - 0.2, "pop", -11) for p in ("កូដពណ៌", "អង្គចងចាំ", "បណ្តាញ")]
        elif sc == "octal": out += [(at("ខ្ទង់មួយ"), "pop", -11), (at("លីនុច") + 0.3, "typing", -14), (at("សិទ្ធិឯកសារ"), "ding", -16)]
        elif sc == "summary":
            ts = at("លេខដប់បីដដែល")
            out += [(at("សម្រាប់មនុស្ស"), "pop", -11), (at("សម្រាប់កុំព្យូទ័រ"), "pop", -11)]
            out += [(ts + 0.25 * k, "pop", -10) for k in range(4)] + [(ts + 0.9, "sparkle", -12)]
        elif sc == "close": out += [(s0 + 0.1, "pop", -9), (s0 + 0.7, "sparkle", -10)]
    return out


R.cues = cues


def main():
    clips = R.load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else "9x16"
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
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
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
