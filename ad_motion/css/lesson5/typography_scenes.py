"""CSS Typography & Text Styling (CSS lesson 05, Seksaa Tech): motion style 1 `clean`, same look as lesson 4 (helpers reused).
16:9 only. One function per script line, s00..s33; SCENES maps the script's own scene names to them.
English terms stay English on screen; numbered headings have no Khmer line (user 2026-12-25).
"""
import functools, json, math, os, pathlib, sys

from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "lesson1"), str(D.parent / "lesson2"), str(D.parent / "lesson3"), str(D.parent / "lesson4")]
import css_scenes as C  # noqa: E402
import background_scenes as L4  # noqa: E402
from background_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                               come, seg, ease_io, clamp01, mono, font, text_w, txt, write, pair, heading, shape, card, ring,
                               code, union, window, finish, person, tag_pill, mix, notes, frame, end_card, put, room, css, val, mark)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"04": 0.6, "09": 1.0, "12": 0.8, "15": 0.8, "16": 1.0, "22": 0.8, "25": 1.0, "27": 0.8, "31": 0.8, "33": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
A, B, NOTE = L4.A, L4.B, L4.NOTE                 # editor, browser, label
WIDE = (360, 260, 1560, 810)
LINK_, PURPLE_ = (0, 0, 238), C.PURPLE
STA = "Seksaa Tech Academy"
LOREM = "CSS makes a website\nbeautiful and easy to read.\nGood spacing helps people\nread every line."


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- text on a web page
WIN = pathlib.Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
KANTUMRUY = D.parent.parent / "fonts" / "KantumruyPro.ttf"
FAMILY = {"arial": "arial.ttf", "times": "times.ttf", "mono": "cour.ttf", "georgia": "georgia.ttf"}


@functools.lru_cache(maxsize=400)
def face(fam, size, wt=400):
    """Web font: the PC's own Arial / Times New Roman / Courier New; "sans" = Kantumruy Pro with its real weights (100-700)."""
    size = max(4, int(size))
    if fam == "sans":
        f = ImageFont.truetype(str(KANTUMRUY), size)
        f.set_variation_by_axes([min(700, max(100, wt))])
        return f
    name = FAMILY[fam]
    if wt >= 600:
        name = {"arial.ttf": "arialbd.ttf", "times.ttf": "timesbd.ttf", "cour.ttf": "courbd.ttf", "georgia.ttf": "georgiab.ttf"}[name]
    if (WIN / name).exists():
        return ImageFont.truetype(str(WIN / name), size)
    import matplotlib                                       # Mac / Linux: closest free font
    alt = {"arial": "DejaVuSans", "times": "DejaVuSerif", "mono": "DejaVuSansMono", "georgia": "DejaVuSerif"}[fam] + ("-Bold" if wt >= 600 else "")
    return ImageFont.truetype(str(pathlib.Path(matplotlib.get_data_path()) / f"fonts/ttf/{alt}.ttf"), size)


def P(text, size, fam="sans", col=INK, wt=400, align="center", deco="", ls=0.0, lh=1.35, grow=1.0):
    """One paragraph: size, letter spacing in picture pixels; grow 0..1 draws the decoration line."""
    return (text, size, fam, tuple(col), wt, align, deco, ls, lh, grow)


def width(s, f, ls):
    return f.getlength(s) + ls * (len(s) - 1)


@functools.lru_cache(maxsize=80)
def page_im(w, h, blocks, bg=WHITE):
    im = Image.new("RGBA", (w, h), tuple(bg) + (255,))
    d = ImageDraw.Draw(im)
    rows = [(s, b, face(b[2], b[1], b[4])) for b in blocks for s in b[0].split("\n")]
    hs = [b[1] * b[8] for _, b, _ in rows]
    y = (h - sum(hs) - 18 * (len(blocks) - 1)) / 2
    last = None
    for (s, b, f), rh in zip(rows, hs):
        _, size, _, col, _, align, deco, ls, _, grow = b
        if last is not None and last is not b:
            y += 18
        last = b
        tw = width(s, f, ls)
        x = {"left": 40, "center": (w - tw) / 2, "right": w - 40 - tw}[align] if not isinstance(align, float) else 40 + (w - 80 - tw) * align
        base = y + rh / 2 + size * 0.34
        if ls:
            cx = x
            for ch in s:
                d.text((cx, base), ch, font=f, fill=col + (255,), anchor="ls")
                cx += f.getlength(ch) + ls
        else:
            d.text((x, base), s, font=f, fill=col + (255,), anchor="ls")
        for name in deco.split():
            ly = {"underline": base + size * 0.13, "overline": base - size * 0.86, "line-through": base - size * 0.27}[name]
            d.line((x, ly, x + tw * grow, ly), fill=col + (255,), width=max(3, int(size * 0.065)))
        y += rh
    return im


def view(img, box, k, blocks, url="index.html"):
    pg = window(img, box, k, url)
    if k > 0:
        put(img, pg, page_im(*room(pg), tuple(blocks)), k)
    return pg


def fade(img, box, k, lt, states, url="index.html"):
    """Browser going through states = [(time, blocks)], each fading into the next."""
    pg = window(img, box, k, url)
    if k <= 0:
        return pg
    r = room(pg)
    im = page_im(*r, tuple(states[0][1]))
    for t, st in states[1:]:
        a = ease_io(seg(lt, t, t + 0.6))
        if a > 0:
            nx = page_im(*r, tuple(st))
            im = nx if a >= 1 else Image.blend(im, nx, a)
    put(img, pg, im, k)
    return pg


def track(lt, keys, d=0.7):
    """A number that moves smoothly: keys = [(time, value)...]."""
    v = keys[0][1]
    for t, x in keys[1:]:
        v += (x - v) * ease_io(seg(lt, t, t + d))
    return round(v, 2)


# ---------------------------------------------------------------- shared parts
HEADS = ["Font Family", "Font Size", "Font Weight", "Text Align", "Text Decoration", "Line Height", "Letter Spacing"]


def head(img, i, k=1, more=""):
    txt(img, (S.W / 2, 145), f"{i + 1}. {HEADS[i]}" + (f": {more}" if more else ""), 80, WHITE, k)


def rules(img, box, k, rs, a=None, size=60, name="style.css"):
    """Editor with several rules: rs = [(selector, property, value)]. Parts: s0, p0, v0, s1, p1, v1..."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    lines, names = [], []
    for j, (s, p, v) in enumerate(rs):
        lines += [[(s, SKY, g(f"s{j}")), (" {", SOFT, g(f"s{j}"))],
                  [("  " + p, GOLD, g(f"p{j}")), (":", SOFT, g(f"p{j}")), (" " + v, GREEN, g(f"v{j}")), (";", SOFT, g(f"v{j}"))],
                  [("}", SOFT, g(f"s{j}"))]]
        names += [[f"s{j}", "{"], [f"p{j}", ":", f"v{j}", ";"], ["}"]]
    out = {}
    for row, nm in zip(L4.L3.ed(img, box, k, name, lines, size), names):
        out.update(zip(nm, row))
    return out


def typed(img, lt, dur, n, rs, cues, size=64, k=None):
    """Rules typed as the voice names them. cues = [(phrase, nth, part, colour, big label, small label, extra parts)]."""
    ts = [at(n, p, dur, q) for p, q, *_ in cues]
    a = {}
    for (_, _, part, _, _, _, more), t in zip(cues, ts):
        for m in (part,) + more:
            a.setdefault(m, come(lt, t, 0.7))
    b = rules(img, A, come(lt, 0.0, 0.4) if k is None else k, rs, a, size)
    for j, ((_, _, part, col, _, _, _), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        mark(img, b, part, col, come(lt, t + 0.35) * (1 - off))
    notes(img, lt, *NOTE, [(t, big, small, col) for (_, _, _, col, big, small, _), t in zip(cues, ts)], 52)
    return ts


def changing(img, lt, i, sel, prop, steps, more=""):
    """The value in the code changes with the page. steps = [(time, value, big label, small label, colour)]."""
    head(img, i, 1, more)
    now = max([0] + [j for j, s in enumerate(steps) if lt >= s[0]])
    k = 1.0 if now == 0 else come(lt, steps[now][0], 0.4)
    b = rules(img, A, 1, [(sel, prop, steps[now][1])], dict(v0=k), 64)
    mark(img, b, "v0", GREEN, come(lt, steps[now][0]))
    notes(img, lt, *NOTE, [(s[0], s[2], s[3], s[4]) for s in steps], 52)


def labelled(img, x0, x1, y0, y1, k, on, title, sub, draw, col=GOLD):
    """Card with a drawing on top, an English term and a line under it."""
    card(img, (x0, y0, x1, y1), k, col if on > 0 else WHITE, glow=on)
    cx = (x0 + x1) / 2
    if k > 0:
        draw(cx, k)
    write(img, (cx, y1 - 125), title, mono(46), GOLD_HI, k)
    txt(img, (cx, y1 - 55), sub, 40, WHITE, k)


def ptext(img, cx, cy, s, size, k, fam="sans", col=WHITE, wt=400, ls=0.0):
    """Sample text straight on the dark background."""
    f = face(fam, size, wt)
    if ls:
        x = cx - width(s, f, ls) / 2
        for ch in s:
            write(img, (x, cy), ch, f, col, k, "lm")
            x += f.getlength(ch) + ls
    else:
        write(img, (cx, cy), s, f, col, k)


# ================================================================ 00-01
def s00(img, lt, dur):
    """All on screen from frame 0; each card lights up when it is named."""
    W, t1, t2, t3 = S.W, at("00", "CSS Typography", dur), at("00", "Text Styling", dur), at("00", "ដែលជួយ", dur)
    tag_pill(img, W / 2, 100, "មេរៀនទី ៥ · Lesson 05", 44, GOLD, 1)
    txt(img, (W / 2, 200), "CSS Typography & Text Styling", 84, WHITE)
    txt(img, (W / 2, 292), "ការរចនាអក្សរ និងអត្ថបទ", 50, GOLD_HI)
    person(img, 320, 600, 118, 1, lt, wave=lt < 2.6)
    on = (1.0 if t1 <= lt < t2 else 0.0, 1.0 if t2 <= lt < t3 + 1.5 else 0.0)
    for j, (x, en) in enumerate(((640, "Typography"), (1260, "Text Styling"))):
        card(img, (x, 420, x + 570, 900), 1, GOLD if on[j] else WHITE, glow=on[j])
        txt(img, (x + 285, 835), en, 60, WHITE)
    for q, (fam, wt, col) in enumerate((("arial", 400, SKY), ("times", 700, GOLD), ("mono", 700, GREEN))):
        ptext(img, 640 + 110 + q * 175, 600 + 10 * math.sin(lt * 2 + q), "Aa", 125, 1, fam, col, wt)
    for q, (s, deco, wt) in enumerate((("Bold", "", 700), ("Underline", "underline", 400), ("S p a c e", "", 400))):
        y = 500 + q * 105
        ptext(img, 1545, y, s, 72, 1, "sans", (GOLD, SKY, GREEN)[q], wt)
        if deco:
            w = width(s, face("sans", 72, wt), 0)
            shape(img, 1, lambda d: d.line((1545 - w / 2, y + 44, 1545 + w / 2, y + 44), fill=SKY + (255,), width=6))
    finish(img)


OV = [("font-family", "ប្រភេទអក្សរ"), ("font-size", "ទំហំអក្សរ"), ("font-weight", "កម្រាស់អក្សរ"), ("line-height", "គម្លាតរវាងបន្ទាត់")]


def s01(img, lt, dur):
    n = "01"
    txt(img, (S.W / 2, 145), "CSS Typography", 80, WHITE, come(lt, 0.0, 0.4))
    ts = [at(n, kh, dur) for _, kh in OV]
    now = sum(lt >= t for t in ts) - 1

    def st(i):
        fam = "arial" if i >= 1 else "times"
        body = "This is a website with text.\nCSS makes it easy to read."
        return (P("Hello World", 92 if i >= 2 else 52, fam, PURPLE_ if i >= 3 else INK, 700 if i >= 3 else 400, "left"),
                P(body, 44, fam, INK, 400, "left", lh=1.75 if i >= 4 else 1.12))
    fade(img, (760, 260, 1840, 860), come(lt, 0.1), lt, [(0, st(0))] + [(t, st(i + 1)) for i, t in enumerate(ts)])
    for j, (en, kh) in enumerate(OV):
        k, y = max(0.3 * come(lt, 0.3 + j * 0.1), come(lt, ts[j])), 260 + j * 155
        card(img, (80, y, 700, y + 135), k, GOLD if j == now else WHITE, glow=1.0 if j == now else 0.0)
        write(img, (120, y + 45), en, mono(44), GOLD_HI, k, "lm")
        txt(img, (120, y + 98), kh, 40, WHITE, k, "lm")
    finish(img)


# ================================================================ 1 font-family
FONTS = [("Arial", "arial"), ("Times New Roman", "times"), ("Monospace", "mono")]


def s02(img, lt, dur):
    n = "02"
    head(img, 0, come(lt, 0.0, 0.4))
    t0, t1 = at(n, "font-family គឺ", dur), at(n, "ប្រភេទអក្សរ", dur)
    for j, (name, fam) in enumerate(FONTS):
        k, x = come(lt, 0.3 + j * 0.35), 90 + j * 590
        on = 0.7 if lt >= t1 + j * 0.5 and (j == 2 or lt < t1 + (j + 1) * 0.5) else 0.0
        card(img, (x, 270, x + 560, 780), k, GOLD if on else WHITE, glow=on)
        ptext(img, x + 280, 420, "Aa", 210, k, fam, (SKY, GOLD, GREEN)[j])
        ptext(img, x + 280, 595, STA, 42, k, fam)
        txt(img, (x + 280, 705), name, 46, GOLD_HI, k)
    notes(img, lt, *NOTE, [(t0, "Property", "font-family", GOLD), (t1, "កំណត់ប្រភេទអក្សរ", "which font to use", GOLD_HI)], 52)
    finish(img)


def sta(fam, col=INK):
    return (P(STA, 55, fam, col),)


def s03(img, lt, dur):
    n = "03"
    head(img, 0)
    tp, td, tc, tf, ta, tm = (at(n, p, dur) for p in ("Paragraph Element", "Default Font", "ឥឡូវនេះ", "font-family", "Arial", "Monospace"))
    k = come(lt, 0.0, 0.4)
    mono_on = lt >= tm
    kv = come(lt, tm, 0.4) if mono_on else come(lt, ta, 0.7)
    b = rules(img, A, k, [("p", "font-family", "monospace" if mono_on else "Arial")], dict(s0=come(lt, tc), p0=come(lt, tf), v0=kv), 64)
    mark(img, b, "p0", GOLD, come(lt, tf + 0.3) * (1 - come(lt, ta, 0.3)))
    mark(img, b, "v0", GREEN, come(lt, ta + 0.3))
    pg = fade(img, B, k, lt, [(0, sta("times"))])
    cy = (pg[1] + pg[3]) / 2
    frame(img, (pg[0] + 40, cy - 60, pg[2] - 40, cy + 60), GOLD, come(lt, tp) * (1 - come(lt, tc, 0.3)), 0, 5)
    notes(img, lt, *NOTE, [(tp, "Paragraph Element", "<p> " + STA + " </p>", SKY), (td, "Default Font", "អក្សរដើមរបស់ Browser", SOFT),
                           (tf, "Property", "font-family", GOLD), (ta, "ឈ្មោះ Font", "Arial", GREEN), (tm, "ឈ្មោះ Font", "monospace", GREEN)], 52)
    finish(img)


def s04(img, lt, dur):
    n = "04"
    t, t2 = at(n, "នឹងប្តូរ", dur), at(n, "ហើយយើង", dur)
    steps = [(t, "Arial", "លទ្ធផល", "font-family: Arial;", GREEN), (t2 + 0.4, "monospace", "ប្តូរ Font", "font-family: monospace;", GOLD_HI),
             (t2 + 2.2, "Georgia", "ប្តូរ Font", "font-family: Georgia;", SKY)]
    changing(img, lt, 0, "p", "font-family", steps)
    fade(img, B, 1, lt, [(0, sta("times")), (t, sta("arial")), (t2 + 0.4, sta("mono")), (t2 + 2.2, sta("georgia"))])
    frame(img, B, GOLD, come(lt, t) * (1 - come(lt, t + 1.8, 0.4)), 10, 5)
    finish(img)


# ================================================================ 2 font-size
def s05(img, lt, dur):
    n = "05"
    head(img, 1, come(lt, 0.0, 0.4))
    t0, ts, tb = at(n, "font-size គឺ", dur), at(n, "តូច", dur), at(n, "ធំ", dur)
    size = track(lt, [(0, 90), (ts, 46), (tb, 170)], 0.6)
    view(img, WIDE, come(lt, 0.1), (P("Hello World", size, "sans", PURPLE_, 700),))
    notes(img, lt, *NOTE, [(t0, "Property", "font-size", GOLD), (ts, "អក្សរតូច", "small", SKY), (tb, "អក្សរធំ", "large", GOLD_HI)], 52)
    finish(img)


def s06(img, lt, dur):
    n = "06"
    head(img, 1, 1, "px, em, rem")
    ts = [at(n, "ភីអិច", dur), at(n, "អុី អឹម", dur), at(n, "អរ អុី អឹម", dur)]
    tk = [at(n, "Pixel", dur), at(n, "Parent", dur), at(n, "Root", dur)]
    for j, (u, en, kh, col) in enumerate((("px", "Pixel", "ទំហំជាក់លាក់", SKY), ("em", "Parent Element", "អាស្រ័យលើ Parent", GOLD), ("rem", "Root Element", "អាស្រ័យលើ Root", GREEN))):
        x, k, kk = 90 + j * 590, max(0.3 * come(lt, 0.3 + j * 0.1), come(lt, ts[j])), come(lt, tk[j])
        on = 1.0 if lt >= ts[j] and (j == 2 or lt < ts[j + 1]) else 0.0
        card(img, (x, 280, x + 560, 860), k, col, glow=on)
        write(img, (x + 280, 450), u, mono(170), col, k)
        txt(img, (x + 280, 655), en, 58, WHITE, kk)
        txt(img, (x + 280, 755), kh, 46, GOLD_HI, kk)
    finish(img)


SC = 2.6                                  # 1 CSS px on the drawn page (real 16 px text would be too small in a video)


def s07(img, lt, dur):
    n = "07"
    head(img, 1, 1, "px")
    t0 = at(n, "px គឺ", dur)
    ts = [at(n, p, dur) for p in ("ដប់ប្រាំមួយ px", "ម៉ាភី px", "សាម សិប px")]
    td = at(n, "Default Font Size", dur)
    write(img, (960, 330), "px = Pixel", mono(100), SKY, come(lt, 0.3))
    for j, (px, t) in enumerate(zip((16, 20, 30), ts)):
        k, y = max(0.25 * come(lt, 0.5), come(lt, t)), 440 + j * 135
        g = come(lt, td) if j == 0 else 0.0
        card(img, (210, y, 1710, y + 120), k, GOLD if g > 0 else WHITE, glow=g)
        write(img, (270, y + 60), f"{px}px", mono(60), GREEN, k, "lm")
        write(img, (560, y + 60), "Hello World", face("sans", px * SC, 500), WHITE, k, "lm")
        if j == 0:
            tag_pill(img, 1510, y + 60, "Default", 42, GOLD, g)
    notes(img, lt, 960, 905, [(t0, "ទំហំជាក់លាក់", "a fixed size", SKY), (td, "ទំហំដើមក្នុង Browser", "default = 16px", GOLD_HI)], 48)
    finish(img)


def para(px, s="Paragraph", col=INK, wt=500):
    return (P(s, round(px * SC, 1), "sans", col, wt),)


def s08(img, lt, dur):
    n = "08"
    head(img, 1, 1, "px")
    view(img, B, come(lt, 0.0, 0.4), para(16))
    typed(img, lt, dur, n, [("p", "font-size", "32px")],
          [("p Selector", 0, "s0", SKY, "Selector", "p", ()), ("font-size", 0, "p0", GOLD, "Property", "font-size", ()), ("32px", 0, "v0", GREEN, "ទំហំអក្សរ 32 Pixel", "font-size: 32px;", ())], 70)
    finish(img)


def s09(img, lt, dur):
    n = "09"
    t, t2 = at(n, "មានទំហំធំ", dur), at(n, "ប្តូរតម្លៃ", dur)
    changing(img, lt, 1, "p", "font-size", [(t, "32px", "អក្សរធំជាងមុន", "font-size: 32px;", GREEN), (t2, "20px", "តូចជាង", "font-size: 20px;", SKY), (t2 + 1.8, "30px", "ធំជាង", "font-size: 30px;", GOLD_HI)], "px")
    view(img, B, 1, para(track(lt, [(0, 16), (t, 32), (t2, 20), (t2 + 1.8, 30)])))
    frame(img, B, GOLD, come(lt, t) * (1 - come(lt, t + 1.8, 0.4)), 10, 5)
    finish(img)


def nest(img, box, k, name, role, col, on=0.0, kr=None):
    """One element drawn as a box with its tag, and its role (Parent, Child, Root)."""
    card(img, box, k, col, glow=on, fill=16)
    write(img, (box[0] + 40, box[1] + 55), f"<{name}>", mono(54), col, k, "lm")
    if role:
        tag_pill(img, box[2] - 165, box[1] + 55, role, 38, col, k if kr is None else kr)


def s10(img, lt, dur):
    n = "10"
    head(img, 1, come(lt, 0.0, 0.4), "em")
    t0, tp = at(n, "អុី អឹម គឺ", dur), at(n, "Parent Element", dur)
    k, kp = come(lt, 0.2), come(lt, tp)
    write(img, (430, 520), "em", mono(230), GOLD, k)
    txt(img, (430, 700), "ខ្នាតទំហំអក្សរ", 50, WHITE, come(lt, t0))
    nest(img, (800, 280, 1800, 810), k, "body", "Parent", SKY, kp, kp)
    nest(img, (920, 480, 1680, 730), k, "p", "Child", GREEN, 0, kp)
    write(img, (1300, 650), "Paragraph", face("sans", 76, 500), WHITE, k)
    a = kp * (0.75 + 0.25 * math.sin(lt * 5))
    shape(img, a, lambda d: (d.line((1300, 478, 1300, 400), fill=GOLD + (255,), width=9), d.polygon([(1272, 408), (1328, 408), (1300, 362)], fill=GOLD + (255,))))
    notes(img, lt, *NOTE, [(tp, "យោងតាម Parent Element", "em = parent font-size", GOLD_HI)], 52)
    finish(img)


def s11(img, lt, dur):
    n = "11"
    head(img, 1, 1, "em")
    t = at(n, "25px", dur)
    view(img, B, come(lt, 0.0, 0.4), para(track(lt, [(0, 16), (t + 0.4, 25)])))
    typed(img, lt, dur, n, [("body", "font-size", "25px"), ("p", "font-size", "1em")],
          [("body ជា", 0, "s0", SKY, "Parent Element", "body", ()), ("font-size", 0, "p0", GOLD, "Property", "font-size", ()), ("25px", 0, "v0", GREEN, "ទំហំអក្សររបស់ body", "25px", ()),
           ("font-size", 1, "p1", GOLD, "Child Element", "p", ("s1",)), ("1em", 0, "v1", GREEN, "ទំហំអក្សររបស់ p", "1em", ())], 50)
    finish(img)


def calc(img, lt, k, unit, base, who, t1, r1, t2, m2, r2, col, more):
    """1 unit x base = base, then 2 units x base = double, with the text growing."""
    head(img, 1, 1, more)
    for j, (m, t, tr) in enumerate(((1, t1, r1), (2, t2, r2))):
        y, kk = 270 + j * 290, max(0.2 * k, come(lt, t))
        on = 1.0 if lt >= t and (j == 1 or lt < t2) else 0.0
        card(img, (90, y, 1130, y + 250), kk, GOLD if on else WHITE, glow=on)
        bx = code(img, 610, y + 90, [(f"{m}{unit}", GOLD), (" = ", SOFT), (f"{m}", WHITE), (" × ", SOFT), (f"{base}px", SKY)], 82, kk, 980)
        a = come(lt, tr)
        ring(img, bx[4], SKY, come(lt, t + 0.6) * (1 - a), 4, 4)
        code(img, 610, y + 188, [("= ", SOFT), (f"{m * base}px", GREEN)], 84, a)
    size = track(lt, [(0, 16 if base != 16 else 15.9), (r1, base), (r2, base * 2)])
    view(img, (1190, 270, 1850, 810), k, para(size))
    notes(img, lt, *NOTE, [(t1, f"{who} = {base}px", f"1{unit} = {base}px", SKY), (m2, f"2 × {base} = {2 * base}", f"2{unit} = {2 * base}px", GREEN)], 52)
    finish(img)


def s12(img, lt, dur):
    n = "12"
    calc(img, lt, 1, "em", 25, "Parent", at(n, "មានន័យថា", dur), at(n, "25 Pixel", dur), at(n, "ប៉ុន្តែ", dur), at(n, "50 Pixel", dur), at(n, "50 Pixel", dur), GOLD, "em")


def s13(img, lt, dur):
    n = "13"
    head(img, 1, come(lt, 0.0, 0.4), "rem")
    tr, tn, ty, th = at(n, "Root", dur), at(n, "មិនយក", dur), at(n, "យោង", dur), at(n, "អេច ធី", dur)
    k, kn, ky = come(lt, 0.2), come(lt, tn), come(lt, ty)
    write(img, (400, 480), "rem", mono(200), GREEN, k)
    write(img, (400, 650), "Root em", mono(70), GOLD_HI, come(lt, tr))
    nest(img, (760, 265, 1840, 815), k, "html", "Root", GREEN, ky, max(come(lt, tr) * 0.999, ky))
    nest(img, (860, 405, 1740, 775), k, "body", "Parent", SKY, 0, kn)
    nest(img, (960, 545, 1640, 735), k, "p", "", GOLD)
    write(img, (1360, 660), "Paragraph", face("sans", 70, 500), WHITE, k)
    q = kn * (1 - come(lt, ty, 0.3))
    shape(img, q, lambda d: (d.line((1520, 425, 1620, 505), fill=C.RED + (255,), width=11), d.line((1620, 425, 1520, 505), fill=C.RED + (255,), width=11)))
    a = ky * (0.75 + 0.25 * math.sin(lt * 5))
    shape(img, a, lambda d: (d.line((1300, 543, 1300, 385), fill=GOLD + (255,), width=9), d.polygon([(1272, 390), (1328, 390), (1300, 345)], fill=GOLD + (255,))))
    notes(img, lt, *NOTE, [(tr, "rem = Root em", "root + em", GOLD_HI), (tn, "មិនយកទំហំរបស់ Parent", "not from the parent", C.RED), (ty, "យោងតាម Root Element", "from the root", GREEN),
                           (th, "Root Element", "<html>", GREEN)], 52)
    finish(img)


def s14(img, lt, dur):
    n = "14"
    head(img, 1, 1, "rem")
    view(img, B, come(lt, 0.0, 0.4), para(16))
    typed(img, lt, dur, n, [("html", "font-size", "16px"), ("p", "font-size", "1rem")],
          [("html Selector", 0, "s0", SKY, "Root Element", "html", ()), ("font-size", 0, "p0", GOLD, "Property", "font-size", ()), ("16 ភី អិច", 0, "v0", GREEN, "ទំហំអក្សររបស់ html", "16px", ()),
           ("font-size", 1, "p1", GOLD, "Paragraph", "p", ("s1",)), ("1 អរ", 0, "v1", GREEN, "ទំហំអក្សររបស់ p", "1rem", ())], 50)
    finish(img)


def s15(img, lt, dur):
    n = "15"
    calc(img, lt, 1, "rem", 16, "Root", at(n, "Root", dur), at(n, "ស្មើនឹង 16", dur), at(n, "ហើយបើ", dur), at(n, "32 Pixel", dur), at(n, "32 Pixel", dur), GREEN, "rem")


def s16(img, lt, dur):
    n = "16"
    head(img, 1, 1, "em vs rem")
    tb, te, tr, td = at(n, "100px", dur), at(n, "Paragraph ដែលប្រើ អុី", dur), at(n, "ប៉ុន្តែ", dur), at(n, "នេះគឺ", dur)
    done = lt >= tb
    big = track(lt, [(0, 16), (te + 0.5, 100)], 1.0)
    for j, (u, who, base, col, t) in enumerate((("em", "body", "100px" if done else "16px", GOLD, te), ("rem", "html", "16px", GREEN, tr))):
        x = 80 + j * 900
        box = (x, 400, x + 860, 800)
        k = come(lt, 0.1)
        on = come(lt, t) * (1 - (come(lt, tr, 0.3) if j == 0 else 0)) if lt < td else 1.0
        write(img, (x + 430, 285), f"p {{ font-size: 1{u}; }}", mono(52), col, k)
        kb = come(lt, tb, 0.4) if j == 0 and done else k
        code(img, x + 430, 350, [(f"{who} = ", SOFT), (base, SKY)], 42, kb)
        view(img, box, k, (P("Paragraph", round((big if j == 0 else 16) * 1.5, 1), "sans", INK, 500),))
        frame(img, box, col, on, 8, 5)
        pair(img, x + 430, 870, ("ប្តូរតាម Parent", "នៅដដែលតាម html")[j], ("em follows the parent", "rem follows the root")[j], 52, come(lt, t), col)
    finish(img)


# ================================================================ 3 font-weight
def s17(img, lt, dur):
    n = "17"
    head(img, 2, come(lt, 0.0, 0.4))
    t0, t1, t2 = at(n, "font-weight គឺ", dur), at(n, "ស្តើង", dur), at(n, "ដិត", dur)
    wt = int(track(lt, [(0, 400), (t1, 100), (t2, 700)], 0.7))
    view(img, WIDE, come(lt, 0.1), (P("Hello World", 150, "sans", INK, wt),))
    notes(img, lt, *NOTE, [(t0, "Property", "font-weight", GOLD), (t1, "អក្សរស្តើង", "thin", SKY), (t2, "អក្សរដិត", "bold", GOLD_HI)], 52)
    finish(img)


def s18(img, lt, dur):
    n = "18"
    head(img, 2)
    tn, tb, ts, tg, tf = at(n, "normal", dur), at(n, "bold", dur), at(n, "100", dur), at(n, "លេខកាន់តែធំ", dur), at(n, "ប៉ុន្តែ", dur)
    for j in range(9):
        w, x = (j + 1) * 100, 70 + j * 200
        named = {400: come(lt, tn), 700: come(lt, tb)}.get(w, 0)
        k = max(0.25 * come(lt, 0.2), named, come(lt, ts + j * 0.16))
        on = (1.0 if w == 400 and tn <= lt < tb or w == 700 and tb <= lt < ts else 0.0)
        if lt >= tg:
            on = 1.0 if int((lt - tg) / 0.28) == j else 0.0
        card(img, (x, 300, x + 180, 640), k, GOLD if on else WHITE, glow=on)
        ptext(img, x + 90, 430, "Aa", 112, k, "sans", WHITE, w)
        write(img, (x + 90, 575), str(w), mono(50), GREEN, k)
        if w in (400, 700):
            tag_pill(img, x + 90, 715, "normal" if w == 400 else "bold", 42, SKY if w == 400 else GOLD, named)
    notes(img, lt, 960, 850, [(tn, "Default", "normal = 400", SKY), (tb, "អក្សរដិត", "bold = 700", GOLD_HI), (ts, "ប្រើជាលេខ", "100 to 900", GREEN), (tg, "លេខធំ អក្សរក្រាស់", "bigger number = thicker", GOLD_HI),
                              (tf, "អាស្រ័យលើ Font", "this font stops at 700", SOFT)], 52)
    finish(img)


def s19(img, lt, dur):
    n = "19"
    head(img, 2)
    tb = at(n, "bold", dur)
    k = come(lt, 0.0, 0.4)
    wt = int(track(lt, [(0, 400), (tb, 700)], 0.5))
    view(img, B, k, (P("Paragraph", 120, "sans", INK, wt),))
    if lt < tb:
        typed(img, lt, dur, n, [("p", "font-weight", "normal")],
              [("p Selector", 0, "s0", SKY, "Selector", "p", ()), ("font-weight", 0, "p0", GOLD, "Property", "font-weight", ()), ("normal", 0, "v0", GREEN, "កម្រាស់ធម្មតា", "font-weight: normal;", ())], 64)
    else:
        b = rules(img, A, 1, [("p", "font-weight", "bold")], dict(v0=come(lt, tb, 0.4)), 64)
        mark(img, b, "v0", GREEN, come(lt, tb))
        notes(img, lt, *NOTE, [(tb, "អក្សរដិត", "font-weight: bold;", GOLD_HI)], 52)
        frame(img, B, GOLD, come(lt, tb), 10, 5)
    finish(img)


# ================================================================ 4 text-align
SHORT = "Hello World\nCSS is fun\nText Align"


def s20(img, lt, dur):
    n = "20"
    head(img, 3, come(lt, 0.0, 0.4))
    t0, tl, tc, tr = at(n, "text-align គឺ", dur), at(n, "នៅខាងឆ្វេង", dur), at(n, "កណ្ដាល", dur), at(n, "ខាងស្ដាំ", dur)
    a = track(lt, [(0, 0.0), (tc, 0.5), (tr, 1.0)], 0.6)
    view(img, WIDE, come(lt, 0.1), (P(SHORT, 88, "sans", INK, 500, float(a)),))
    notes(img, lt, *NOTE, [(t0, "Property", "text-align", GOLD), (tl, "ខាងឆ្វេង", "left", SKY), (tc, "កណ្ដាល", "center", GOLD_HI), (tr, "ខាងស្ដាំ", "right", GREEN)], 52)
    finish(img)


def s21(img, lt, dur):
    n = "21"
    head(img, 3)
    ts = [at(n, p, dur) for p in ("left", "center", "right")]
    td = at(n, "តម្លៃ Default", dur)
    for j, (s, kh) in enumerate((("left", "ខាងឆ្វេង"), ("center", "ចំកណ្ដាល"), ("right", "ខាងស្ដាំ"))):
        x, k = 60 + j * 610, max(0.3 * come(lt, 0.2 + j * 0.1), come(lt, ts[j]))
        box = (x, 270, x + 580, 720)
        on = 1.0 if lt >= ts[j] and lt < (ts + [td])[j + 1] or j == 0 and lt >= td else 0.0
        view(img, box, k, (P(SHORT, 60, "sans", INK, 500, float(track(lt, [(0, 0.0), (ts[j], j / 2)], 0.7))),))
        frame(img, box, GOLD, on, 8, 5)
        write(img, (x + 290, 795), s, mono(60), GOLD_HI, k)
        txt(img, (x + 290, 875), kh, 46, WHITE, come(lt, ts[j]))
    tag_pill(img, 350, 965, "Default", 42, GOLD, come(lt, td))
    finish(img)


def s22(img, lt, dur):
    n = "22"
    head(img, 3)
    t = at(n, "ដូច្នេះ", dur)
    view(img, B, come(lt, 0.0, 0.4), (P("Paragraph", 90, "sans", INK, 500, float(track(lt, [(0, 0.0), (t, 0.5)]))),))
    typed(img, lt, dur, n, [("p", "text-align", "center")],
          [("p Selector", 0, "s0", SKY, "Selector", "p", ()), ("text-align", 0, "p0", GOLD, "Property", "text-align", ()), ("center", 0, "v0", GREEN, "ចំកណ្ដាល", "text-align: center;", ())], 64)
    frame(img, B, GOLD, come(lt, t), 10, 5)
    finish(img)


# ================================================================ 5 text-decoration
def s23(img, lt, dur):
    n = "23"
    head(img, 4, come(lt, 0.0, 0.4))
    t0, tu, to, tt = at(n, "text-decoration គឺ", dur), at(n, "បន្ទាត់នៅពីក្រោម", dur), at(n, "បន្ទាត់នៅពីលើ", dur), at(n, "ឬបន្ទាត់កាត់", dur)
    d, t = ("", 0) if lt < tu else ("underline", tu) if lt < to else ("overline", to) if lt < tt else ("line-through", tt)
    view(img, WIDE, come(lt, 0.1), (P("Seksaa Tech", 150, "sans", PURPLE_, 700, deco=d, grow=round(ease_io(seg(lt, t, t + 0.6)), 2)),))
    notes(img, lt, *NOTE, [(t0, "Property", "text-decoration", GOLD), (tu, "បន្ទាត់ពីក្រោម", "underline", SKY), (to, "បន្ទាត់ពីលើ", "overline", GOLD_HI), (tt, "បន្ទាត់កាត់កណ្ដាល", "line-through", GREEN)], 52)
    finish(img)


def s24(img, lt, dur):
    n = "24"
    head(img, 4)
    ts = [at(n, p, dur) for p in ("ទីមួយ", "ទីពីរ", "ទីបី", "ទីបួន")]
    now = sum(lt >= t for t in ts) - 1
    for j, (s, kh) in enumerate((("underline", "បន្ទាត់ពីក្រោម"), ("overline", "បន្ទាត់ពីលើ"), ("line-through", "បន្ទាត់កាត់កណ្ដាល"), ("none", "គ្មានបន្ទាត់"))):
        x, k = 50 + j * 462, max(0.3 * come(lt, 0.2 + j * 0.1), come(lt, ts[j]))
        box = (x, 290, x + 434, 660)
        view(img, box, k, (P("Hello", 120, "sans", INK, 600, deco="" if s == "none" else s, grow=round(ease_io(seg(lt, ts[j] + 0.2, ts[j] + 1.0)), 2)),))
        frame(img, box, GOLD, 1.0 if j == now else 0.0, 8, 5)
        write(img, (x + 217, 745), s, mono(50), GOLD_HI, k)
        txt(img, (x + 217, 835), kh, 44, WHITE, come(lt, ts[j]))
    finish(img)


def s25(img, lt, dur):
    n = "25"
    head(img, 4)
    tl, tg = at(n, "Link", dur), at(n, "បន្ទាត់នោះ", dur)
    g = round(1 - ease_io(seg(lt, tg, tg + 0.8)), 2)
    pg = view(img, B, come(lt, 0.0, 0.4), (P("Click here", 110, "sans", LINK_, 500, deco="underline" if g > 0 else "", grow=g),))
    cy = (pg[1] + pg[3]) / 2
    frame(img, (pg[0] + 60, cy + 30, pg[2] - 60, cy + 85), GOLD, come(lt, tl) * (1 - come(lt, tg, 0.3)), 0, 5)
    typed(img, lt, dur, n, [("a", "text-decoration", "none")],
          [("a Selector", 0, "s0", SKY, "Selector", "a (Link)", ()), ("text-decoration", 0, "p0", GOLD, "Property", "text-decoration", ()), ("none", 0, "v0", GREEN, "គ្មានបន្ទាត់", "text-decoration: none;", ()),
           ("Link", 0, "v0", GREEN, "Link មានបន្ទាត់ពីក្រោម", "default: underline", ()), ("បន្ទាត់នោះ", 0, "v0", GREEN, "បន្ទាត់បាត់ទៅ", "no underline", ())], 60)
    finish(img)


# ================================================================ 6 line-height
def lorem(lh, size=52):
    return (P(LOREM, size, "sans", INK, 400, "left", lh=lh),)


def s26(img, lt, dur):
    n = "26"
    head(img, 5, come(lt, 0.0, 0.4))
    t0, tg, te, tn = at(n, "line-height គឺ", dur), at(n, "គម្លាត", dur), at(n, "ងាយស្រួល", dur), at(n, "ចង្អៀត", dur)
    lh = track(lt, [(0, 0.95), (tg, 1.75)], 1.0)
    pg = view(img, WIDE, come(lt, 0.1), lorem(lh, 66))
    kg = come(lt, tg + 0.8)
    cy, stp = (pg[1] + pg[3]) / 2, 66 * lh
    for q in (-1, 0, 1):                                   # arrows between the lines
        y = cy + q * stp
        shape(img, kg, lambda d: (d.line((1480, y - stp * 0.42, 1480, y + stp * 0.42), fill=GOLD + (255,), width=6), d.polygon([(1466, y - stp * 0.3), (1494, y - stp * 0.3), (1480, y - stp * 0.5)], fill=GOLD + (255,)),
                                  d.polygon([(1466, y + stp * 0.3), (1494, y + stp * 0.3), (1480, y + stp * 0.5)], fill=GOLD + (255,))))
    notes(img, lt, *NOTE, [(t0, "Property", "line-height", GOLD), (tg, "គម្លាតរវាងបន្ទាត់", "space between lines", GOLD_HI), (te, "ងាយស្រួលអាន", "easy to read", GREEN)], 52)
    finish(img)


def s27(img, lt, dur):
    n = "27"
    head(img, 5)
    tv, t2, t3 = at(n, "មានន័យថា", dur), at(n, "ទៅជា 2", dur), at(n, "ឬ 3", dur)
    view(img, B, come(lt, 0.0, 0.4), (P("CSS makes a website\neasy to read.\nGood spacing helps.", 48, "sans", INK, 400, "left", lh=track(lt, [(0, 1.0), (tv, 1.6), (t2, 2.0), (t3, 3.0)])),))
    if lt < t2:
        typed(img, lt, dur, n, [("p", "line-height", "1.6")],
              [("p Selector", 0, "s0", SKY, "Selector", "p", ()), ("line-height", 0, "p0", GOLD, "Property", "line-height", ()), ("1.6", 0, "v0", GREEN, "1.6 ដងនៃទំហំអក្សរ", "line-height: 1.6;", ())], 66)
    else:
        v, t = ("2", t2) if lt < t3 else ("3", t3)
        b = rules(img, A, 1, [("p", "line-height", v)], dict(v0=come(lt, t, 0.4)), 66)
        mark(img, b, "v0", GREEN, come(lt, t))
        notes(img, lt, *NOTE, [(t2, "គម្លាតធំជាង", "line-height: 2;", GOLD_HI), (t3, "គម្លាតធំជាងទៀត", "line-height: 3;", SKY)], 52)
    finish(img)


def s28(img, lt, dur):
    n = "28"
    head(img, 5)
    t, te = at(n, "មានគម្លាត", dur), at(n, "ងាយស្រួល", dur)
    for j, (s, kh, en, k) in enumerate(((1.0, "មុន", "line-height: 1;", 1.0), (1.6, "ក្រោយ", "line-height: 1.6;", come(lt, t)))):
        x = 80 + j * 900
        box = (x, 260, x + 860, 770)
        view(img, box, k, lorem(s, 54))
        if j:
            frame(img, box, GOLD, k, 8, 5)
        pair(img, x + 430, 855, kh, en, 54, k, GOLD_HI if j else SOFT)
    shape(img, come(lt, te), lambda d: (d.ellipse((1755, 285 + 60, 1815, 345 + 60), fill=(40, 170, 90, 255)), d.line((1770, 376, 1782, 389, 1801, 363), fill=WHITE + (255,), width=8, joint="curve")))
    finish(img)


# ================================================================ 7 letter-spacing
def s29(img, lt, dur):
    n = "29"
    head(img, 6, come(lt, 0.0, 0.4))
    t0, tg = at(n, "letter-spacing គឺ", dur), at(n, "គម្លាត", dur)
    ls = track(lt, [(0, 0.0), (tg, 44.0)], 1.6)
    view(img, WIDE, come(lt, 0.1), (P("WELCOME", 150, "sans", PURPLE_, 700, ls=ls),))
    notes(img, lt, *NOTE, [(t0, "Property", "letter-spacing", GOLD), (tg, "គម្លាតរវាងអក្សរ", "space between letters", GOLD_HI)], 52)
    finish(img)


def wel(ls):
    return (P("WELCOME", 88, "sans", INK, 700, ls=round(ls * 6.0, 1)),)


def s30(img, lt, dur):
    n = "30"
    head(img, 6)
    view(img, B, come(lt, 0.0, 0.4), wel(0))
    typed(img, lt, dur, n, [("h1", "letter-spacing", "2px")],
          [("អេច 1", 0, "s0", SKY, "Selector", "h1", ()), ("letter-spacing", 0, "p0", GOLD, "Property", "letter-spacing", ()), ("2 ភិច សែល", 0, "v0", GREEN, "បន្ថែមគម្លាត 2 Pixel", "letter-spacing: 2px;", ())], 62)
    finish(img)


def s31(img, lt, dur):
    n = "31"
    t, t3, t4 = at(n, "នឹងមានគម្លាត", dur), at(n, "3 ភិច សែល", dur), at(n, "4 ភិច សែល", dur)
    changing(img, lt, 6, "h1", "letter-spacing", [(t, "2px", "គម្លាតច្បាស់ជាងមុន", "letter-spacing: 2px;", GREEN), (t3, "3px", "គម្លាត 3 Pixel", "letter-spacing: 3px;", GOLD_HI), (t4, "4px", "គម្លាត 4 Pixel", "letter-spacing: 4px;", SKY)])
    view(img, B, 1, wel(track(lt, [(0, 0.0), (t, 2.0), (t3, 3.0), (t4, 4.0)])))
    frame(img, B, GOLD, come(lt, t) * (1 - come(lt, t + 1.8, 0.4)), 10, 5)
    finish(img)


# ================================================================ 32-33
SUM = [("font-family", "ប្រភេទអក្សរ"), ("font-size", "ទំហំអក្សរ"), ("font-weight", "កម្រាស់អក្សរ"), ("text-align", "តម្រឹមអត្ថបទ"), ("text-decoration", "តុបតែងបន្ទាត់"),
       ("line-height", "គម្លាតបន្ទាត់"), ("letter-spacing", "គម្លាតរវាងអក្សរ")]


def mini(img, j, cx, cy, k):
    """Small picture of what each property does."""
    if j == 0:
        for q, (f, c) in enumerate((("arial", SKY), ("times", GOLD), ("mono", GREEN))):
            ptext(img, cx - 115 + q * 115, cy, "Aa", 80, k, f, c)
    elif j == 1:
        for q, s in enumerate((40, 66, 100)):
            ptext(img, cx - 95 + q * 88, cy, "A", s, k, "sans", WHITE, 600)
    elif j == 2:
        for q, w in enumerate((100, 400, 700)):
            ptext(img, cx - 115 + q * 115, cy, "Aa", 80, k, "sans", WHITE, w)
    elif j == 3:
        shape(img, k, lambda d: [d.rounded_rectangle((cx - w, cy - 40 + q * 26, cx + w, cy - 28 + q * 26), 6, fill=SKY + (255,)) for q, w in enumerate((110, 65, 90, 50))])
    elif j == 4:
        ptext(img, cx, cy - 5, "Text", 80, k, "sans", WHITE, 600)
        shape(img, k, lambda d: d.line((cx - 82, cy + 42, cx + 82, cy + 42), fill=GOLD + (255,), width=7))
    elif j == 5:
        shape(img, k, lambda d: [d.rounded_rectangle((cx - 110, cy - 46 + q * 42, cx + 70, cy - 34 + q * 42), 6, fill=WHITE + (255,)) for q in range(3)] +
              [d.line((cx + 105, cy - 40, cx + 105, cy + 44), fill=GOLD + (255,), width=6)])
    else:
        ptext(img, cx, cy, "ABC", 76, k, "sans", WHITE, 700, 28)


def s32(img, lt, dur):
    n = "32"
    heading(img, "សង្ខេបមេរៀន", "CSS Typography & Text Styling", come(lt, 0.0, 0.4))
    ts = [at(n, s[0], dur) for s in SUM]
    now = sum(lt >= t for t in ts) - 1
    for j, (en, kh) in enumerate(SUM):
        w, y = 435, 260 + (j >= 4) * 365
        x = (60 + j * 455) if j < 4 else (288 + (j - 4) * 455)
        k, on = max(0.3 * come(lt, 0.3 + j * 0.06), come(lt, ts[j] - 0.1)), 1.0 if j == now else 0.0
        card(img, (x, y, x + w, y + 340), k, GOLD if on else WHITE, glow=on)
        mini(img, j, x + w / 2, y + 105, k)
        write(img, (x + w / 2, y + 218), en, mono(42), GOLD_HI, k)
        txt(img, (x + w / 2, y + 285), kh, 42, WHITE, k)
    finish(img)


def s33(img, lt, dur):
    n, W = "33", S.W
    t0, tt, tb, te = at(n, "ជួយឱ្យ", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        kn = come(lt, tb) * out
        txt(img, (W / 2, 120), "CSS Typography & Text Styling", 76, WHITE, k * (1 - come(lt, tb - 0.3, 0.3)))
        txt(img, (W / 2, 80), "មេរៀនបន្ទាប់ · Next lesson", 46, SOFT, kn)
        txt(img, (W / 2, 160), "CSS Box Model", 76, GOLD_HI, kn)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        body = "I am learning to build websites\nwith HTML and CSS."
        fade(img, (700, 250, 1800, 840), k, lt, [(0, (P("My Website", 60, "times"), P(body, 40, "times", lh=1.1))),
                                                (t0, (P("My Website", 130, "sans", PURPLE_, 700, ls=4.0), P(body, 50, "sans", (70, 80, 116), 400, lh=1.7)))])
        kt = come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out
        pair(img, 330, 915, "សូមអរគុណ!", "Thank you for watching", 54, kt, GOLD_HI)
        pair(img, 330, 915, "ជួបគ្នាមេរៀនបន្ទាប់!", "See you next time", 50, kn, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
