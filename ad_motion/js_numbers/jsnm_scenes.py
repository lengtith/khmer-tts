"""Numbers & Math (JavaScript course, lesson 12, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
Numbers live on things you can see: a number line, bars, a dice, a square of 5 x 5, a calculator.
Helpers: lesson 11 (js_strings/jsst_scenes.py).
"""
import functools, json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_strings")]
import jsst_scenes as V  # noqa: E402
from jsst_scenes import (B, C, CARD, DARK, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, NAVY, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, arrow, badge, beads, bob, boxed, cards, code, console, corner, ease_io, ease_out, ed, ghost,
                         glyph, heading, lab, logo, panel, pill, pop, put, rect, seg, slot, tile, tint, txt)

HOLD = {"title": .4, "today": .9, "number": 1.2, "infinity": 1.3, "nan": 1.3, "isnan": 1.3, "math": 1.5, "round": 1.3, "roundex": 1.5, "fixed": 1.3, "fixedex": 1.6, "fixednote": 1.5, "maxmin": 1.4,
        "abs": 1.3, "absex": 1.5, "random": 1.3, "dice": 1.1, "steps": 1.7, "between": 1.7, "betweenex": 1.3, "pow": 1.5, "sqrt": 1.5, "tonumber": 1.4, "convert": 1.5, "parse": 1.5, "calc": 1.4,
        "switch": 1.7, "zero": 1.8, "calcrun": 1.6, "recap": 1.5, "recap2": 1.9, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests

# Real times (s) of phrases in the recording, read from its pauses: scene -> (length of that wav, ((phrase, second), ...)).
# Used only while the voice has that length. Empty until the voice is recorded.
SYNC = {}


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase`: letters before it, between the measured times of SYNC."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    n, voice = vo.index(phrase), max(.5, dur - lead - PAD - HOLD.get(scene, 0.0)); length, marks = SYNC.get(scene, (0, ()))
    pts = [(0, 0.0)] + ([(vo.index(p), s) for p, s in marks] if abs(voice - length) < .03 else []) + [(len(vo), voice)]
    a, b = next((a, b) for a, b in zip(pts, pts[1:]) if a[0] <= n <= b[0])
    return lead + a[1] + (n - a[0]) / (b[0] - a[0]) * (b[1] - a[1])


def cue(v, dur, *ps): return [at(v, p, dur) for p in ps]


_parts = C.parts
C.parts = lambda s, com: [(t, (255, 140, 190) if t in ("switch", "case") and not com else c) for t, c in _parts(s, com)]


def res(img, v, x, y, h, k, lt, c=GOLD, fg=INK):
    """Result box, as wide as its text needs."""
    w = max(h, int(len(v) * h * .36 + h * .45))
    if k < 1: ghost(img, x, y, w, h, lt, 36)
    rect(img, x, y, w, h, c, 36, 7, k)
    if k > .5: txt(img, v, x, y - 4, int(h * .6), fg, k)


def row(img, lt, y, h, s, size, out, t, tv, col, oc=None, cw=1080, note=None, rx=1480, rh=None, fg=INK):
    """Card across the frame: code -> result. Lands at t, the result at tv. -> x where the code starts (None = not there yet)."""
    k = pop(lt, t) if t else 1
    if not slot(img, W / 2, y, 1780, h, lt, k, 46): return None
    panel(img, W / 2, y, 1780, h, k, tint(col, .55), 46)
    if k < .9: return None
    x = 105 + cw / 2; code(img, s, x, y, cw, h - 66, size); arrow(img, 105 + cw + 25, y, 105 + cw + 115, y, ease_out(seg(lt, tv - .3, tv)), INK, 14)
    res(img, out, rx, y - (34 if note else 0), rh or h - 62, pop(lt, tv), lt, oc or col, fg)
    if note: txt(img, note, rx, y + h / 2 - 38, 42, NAVY, pop(lt, tv + .2))
    return x - len(s) * size * C.CW / 2


# ---------------------------------------------------------------- pictures
PIPS = {1: (4,), 2: (0, 8), 3: (0, 4, 8), 4: (0, 2, 6, 8), 5: (0, 2, 4, 6, 8), 6: (0, 2, 3, 5, 6, 8)}


@functools.lru_cache(maxsize=None)
def die(n, c=WHITE):
    p = P(260, 260); p.rr((10, 10, 250, 250), 52, c, 10)
    for i in PIPS[n]: p.el(66 + i % 3 * 64, 66 + i // 3 * 64, 21, 21, RED if n == 1 else INK, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def toolbox():
    p = P(380, 330); p.rr((130, 20, 250, 110), 26, GOLD, 9).rr((158, 50, 222, 120), 12, tint(SKY, .6), 8)
    p.rr((20, 90, 360, 310), 30, RED, 10).rr((20, 90, 360, 180), 30, PINK, 10)
    return p.rr((160, 155, 220, 215), 12, GOLD, 8).done()


@functools.lru_cache(maxsize=None)
def monster():
    p = P(240, 240); p.poly([(50, 80), (36, 16), (96, 56)], GOLD, 7).poly([(190, 80), (204, 16), (144, 56)], GOLD, 7).rr((30, 46, 210, 226), 70, LILAC, 9)
    for x in (88, 152): p.el(x, 116, 25, 27, WHITE, 6).el(x, 121, 10, 12, INK, 0)
    return p.rr((78, 164, 162, 194), 14, INK, 0).poly([(92, 166), (110, 166), (101, 184)], WHITE, 0).poly([(130, 166), (148, 166), (139, 184)], WHITE, 0).done()


@functools.lru_cache(maxsize=None)
def gift():
    p = P(240, 240); p.el(92, 46, 32, 22, PINK, 7).el(148, 46, 32, 22, PINK, 7).rr((32, 110, 208, 226), 16, MINT, 9).rr((18, 66, 222, 120), 16, MINT, 9)
    return p.rr((100, 66, 140, 226), 4, GOLD, 7).done()


@functools.lru_cache(maxsize=None)
def sun(noon):
    p = P(240, 240)
    for a in range(0, 360, 45): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); p.line([(120 + 76 * x, 120 + 76 * y), (120 + 106 * x, 120 + 106 * y)], INK, 20).line([(120 + 78 * x, 120 + 78 * y), (120 + 104 * x, 120 + 104 * y)], GOLD, 9)
    return p.el(120, 120, 60, 60, RED if noon else GOLD, 8).done()


KEYS = ("7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "-", "0", ".", "=", "+")


def calculator(img, x, y, s, shown="", lit="", k=1.0):
    """Pocket calculator, 560 x 800 at s = 1. lit = keys that glow."""
    if k <= .01: return
    rect(img, x, y, 560 * s, 800 * s, NAVY, int(54 * s), 8, k)
    if k < .9: return
    rect(img, x, y - 285 * s, 480 * s, 150 * s, (205, 240, 215), int(24 * s), 6)
    if shown: txt(img, shown, x, y - 290 * s, int(92 * s), INK)
    for i, ch in enumerate(KEYS):
        xx, yy = x + (i % 4 - 1.5) * 122 * s, y + (-115 + i // 4 * 130) * s; op = ch in "÷×-+="
        rect(img, xx, yy, 106 * s, 108 * s, (GOLD if ch in lit else RED) if op else GOLD if ch in lit else WHITE, int(24 * s), 5); put(img, glyph(ch, int(64 * s), INK), xx, yy) if ch == "." else txt(img, ch, xx, yy - 3, int(64 * s), WHITE if op and ch not in lit else INK)


def line_(img, x0, x1, y, n, labels, size=60):
    """Number line with n parts. labels = {part: text}."""
    rect(img, (x0 + x1) / 2, y, x1 - x0 + 50, 14, INK, 7, 0)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; big = i in labels; rect(img, x, y, 12 if big else 8, 64 if big else 36, INK, 4, 0)
        if big: txt(img, labels[i], x, y + 76, size, NAVY)


def dot(img, x, y, c, k=1.0, r=30): rect(img, x, y, r * 2, r * 2, c, r, 7, k)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q, = cue("title", dur, "ស្វាគមន៍"); pill(img, "LESSON 12", W / 2, 130, 54, NAVY); txt(img, "Numbers & Math", W / 2, 310, 180, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "គណនាលេខ ក្នុង JavaScript", W / 2, 490, 68, PINK)
    rect(img, W / 2, 790, 1740, 16, INK, 8, 0)
    for i, (s, c) in enumerate((("7", GOLD), ("+", SKY), ("8", MINT), ("=", PINK), ("15", LILAC))):
        hop = 60 * abs(math.sin((lt - q - i * .12) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .12 else 0; x, y = W / 2 + (i - 2) * 325, 785 + bob(lt, i, 9) - hop
        rect(img, x, y, 270, 270, tint(c, .2), 56, 8); txt(img, s, x, y - 8, 170, INK)


def s_today(img, lt, dur):
    v = "today"; t0, t1, t2 = cue(v, dur, "ស្ទ្រីង", "Number", "គណនា"); heading(img, "From Strings to Numbers", 1, 84)
    panel(img, 480, 610, 800, 800, 1, tint(MINT, .6), 56); beads(img, '"Dara"', 480, 510, 112, lambda i: tint(GOLD if i in (0, 5) else MINT, .25), lambda i: bob(lt, i, 8) - 40 * math.sin(math.pi * seg(lt, t0 + i * .1, t0 + i * .1 + .4))); pill(img, "Lesson 11: Strings", 480, 915, 56, NAVY, WHITE)
    arrow(img, 900, 610, 1020, 610, ease_out(seg(lt, t1 - .5, t1)), INK, 20); k = pop(lt, t1)
    if slot(img, 1440, 610, 800, 800, lt, k, 56):
        panel(img, 1440, 610, 800, 800, k, tint(GOLD, .5), 56)
        if k > .9: calculator(img, 1440, 530, .72, "12" if lt > t2 else "0", "+=" if lt > t2 else ""); pill(img, "Lesson 12: Numbers", 1440, 915, 56, NAVY, WHITE)


def s_number(img, lt, dur):
    v = "number"; n, *ts = cue(v, dur, "Number", "ចំនួនគត់", "ចំនួនទសភាគ", "លេខអវិជ្ជមាន"); heading(img, "What is a Number?", 1, 84)
    for j, (s, o, t, c) in enumerate((("let age = 18;", "Integer", ts[0], GOLD), ("let price = 9.99;", "Decimal", ts[1], MINT), ("let temp = -5;", "Negative", ts[2], LILAC))):
        y, k = 335 + j * 275, pop(lt, t)
        if not slot(img, W / 2, y, 1780, 250, lt, k, 46): continue
        panel(img, W / 2, y, 1780, 250, k, tint(c, .55), 46)
        if k > .9: code(img, s, 640, y, 1060, 170, 92); i = s.index("=") + 2; boxed(img, 640 - len(s) * 92 * C.CW / 2, y, 92, s, i, len(s) - i - 1, t + .2, lt, c); lab(img, o, 1500, y, 84, pop(lt, t + .3), lt)


def s_infinity(img, lt, dur):
    v = "infinity"; t0, a, b, c, d = cue(v, dur, "ពីរទៀត", "អ៊ីនហ្វីនីធី", "អនន្ត", "ដប់", "លទ្ធផល"); heading(img, "Two Special Values", 1, 84)
    for x, n, s, t, col in ((490, "1", "Infinity", t0, GOLD), (1430, "2", "NaN", t0 + .3, STEEL)):
        k = pop(lt, t)
        if slot(img, x, 295, 840, 210, lt, k, 46):
            on = n == "1" and lt > a; panel(img, x, 295, 840, 210, k, tint(col, .1 if on else .55), 46)
            if k > .9: res(img, n, x - 290, 295, 130, 1, lt, NAVY, WHITE); txt(img, s, x + 60, 290, 110, INK)
    panel(img, 490, 720, 840, 560, 1, tint(SKY, .6), 50); f = lambda u: (490 + 290 * math.cos(u), 660 + 130 * math.sin(2 * u) * .95)   # noqa: E731
    for w, c2 in ((29, INK), (19, GOLD)):
        for i in range(150): x, y = f(i / 150 * 2 * math.pi); rect(img, x, y, w * 2, w * 2, c2, w, 0)
    x, y = f(lt * 1.5); dot(img, x, y, RED, 1, 32); lab(img, "No End", 490, 910, 68, pop(lt, b), lt)
    s = "console.log(10 / 0);"; z = 60; code(img, s, 1430, 540, 840, 170, z); boxed(img, 1430 - len(s) * z * C.CW / 2, 540, z, s, 12, 6, c, lt, GOLD); console(img, 1430, 825, 840, 350, [("Infinity", d)], lt, 150)


def s_nan(img, lt, dur):
    v = "nan"; a, b, c, d = cue(v, dur, "ណាន់", "មិនមែន", "យកពាក្យ", "គុណ"); heading(img, "NaN", 1, 92)
    for i, (s, l) in enumerate((("N", "Not"), ("a", "a"), ("N", "Number"))):
        x = W / 2 + (i - 1) * 590; panel(img, x, 375, 550, 410, 1, tint((RED, GOLD, SKY)[i], .55), 50); txt(img, s, x, 315, 190, INK, B.squash(lt, a + i * .12, .4, .12)[1]); lab(img, l, x, 510, 72, pop(lt, b + i * .18), lt)
    s = 'let result = "hello" * 5;'; z = 66; x0 = 600 - len(s) * z * C.CW / 2; code(img, s, 600, 810, 1060, 260, z); boxed(img, x0, 810, z, s, 13, 7, c, lt, GOLD); boxed(img, x0, 810, z, s, 21, 3, d, lt, RED); console(img, 1510, 810, 680, 380, [("NaN", d + .7)], lt, 190)


def s_isnan(img, lt, dur):
    v = "isnan"; f, a, b, c, d = cue(v, dur, "អ៊ីសណាន់", "បើមែន", "ធ្រូ", "បើមិនមែន", "false"); heading(img, "isNaN()", 1, 92); s = 'let result = "hello" * 5;'; code(img, s, 590, 285, 1000, 170, 62)
    arrow(img, 1120, 285, 1230, 285, 1, INK, 16); res(img, "NaN", 1460, 285, 150, 1, lt, STEEL); k = pop(lt, f); lab(img, "Is it NaN?", W / 2, 455, 66, k, lt, GOLD, INK)
    for y, s, val, t, tv, col in ((650, "isNaN(result)", "true", a, b, MINT), (900, "isNaN(25)", "false", c, d, RED)):
        row(img, lt, y, 225, s, 92, val, t, tv, col, cw=940, rx=1400, fg=INK if val == "true" else WHITE)
        if lt > tv: put(img, badge("ok" if val == "true" else "no", 66), 1720, y, pop(lt, tv + .15))


def s_math(img, lt, dur):
    v = "math"; a, b, c, d, e = cue(v, dur, "ប្រអប់", "ជាច្រើន", "យើងសរសេរ Math", "ដាក់សញ្ញា", "រួចសរសេរ"); heading(img, "Math", 1, 92); panel(img, W / 2, 410, 1780, 480, 1, tint(SKY, .6), 50)
    put(img, toolbox(), 290, 385 + bob(lt, 0, 6), B.squash(lt, a, .5, .1)[1]); txt(img, "Math Tools", 290, 592, 54, NAVY)
    for i, (s, c2) in enumerate(zip(("round()", "floor()", "ceil()", "max()", "min()", "abs()", "random()", "pow()", "sqrt()"), (SKY, SKY, SKY, LILAC, LILAC, PINK, RED, GOLD, GOLD))):
        x, y, k = 755 + i % 3 * 430, 265 + i // 3 * 145, pop(lt, b + i * .1)
        if slot(img, x, y, 405, 128, lt, k, 34): rect(img, x, y, 405, 128, c2, 34, 6, k); code(img, s, x, y, 365, 92, 54, k, 24)
    s = "Math.round(4.7)"; z = 120; x0 = W / 2 - len(s) * z * C.CW / 2; w = z * C.CW; code(img, "", W / 2, 800, 1280, 210, z) if lt > c - .3 else ghost(img, W / 2, 800, 1280, 210, lt, 34)
    for i, n, t in ((0, 4, c), (4, 1, d), (5, 10, e)):
        q = ease_out(seg(lt, t, t + .35))
        if q > .01: C.cs(img, s[i:i + n], x0 + i * w, 797, z, q)
    if lt > d: boxed(img, x0, 797, z, s, 4, 1, d, lt, GOLD)
    for l, i, t, c2 in (("Math", 2, c, SKY), ("Dot", 4.5, d, GOLD), ("Method", 7.5, e, MINT)): lab(img, l, x0 + i * w, 970, 48, pop(lt, t), lt, c2, INK)


def s_round(img, lt, dur):
    v = "round"; ts = cue(v, dur, "រ៉ោន", "ហ្វ្លរ", "ស៊ីល"); heading(img, "Rounding Numbers", 1, 84)
    for j, (s, l, n, to, t, c) in enumerate((("Math.round()", "Nearest", 4.7, 5, ts[0], SKY), ("Math.floor()", "Always Down", 4.7, 4, ts[1], MINT), ("Math.ceil()", "Always Up", 4.3, 5, ts[2], GOLD))):
        x, k = 340 + j * 620, pop(lt, t)
        if not slot(img, x, 615, 580, 830, lt, k, 56): continue
        panel(img, x, 615, 580, 830, k, tint(c, .5), 56)
        if k < .9: continue
        code(img, s, x, 300, 500, 140, 62); y = lambda q: 800 - 330 * (q - 4)   # noqa: E731
        rect(img, x - 60, 635, 14, 390, INK, 7, 0)
        for q in range(11): rect(img, x - 60, 800 - 33 * q, 70 if q % 10 == 0 else 34, 8, INK, 4, 0)
        for q in (4, 5): hit = lt > t + 1.3 and q == to; txt(img, str(q), x - 155, y(q), 92, RED if hit else NAVY)
        m = ease_io(seg(lt, t + .7, t + 1.3)); yy = y(n + (to - n) * m); dot(img, x - 60, yy, RED); (txt(img, str(n), x + 80, yy, 84, RED) if m < .5 else res(img, str(to), x + 130, 635, 190, pop(lt, t + 1.1), lt, c))
        if m < 1: arrow(img, x + 205, y(n), x + 205, y(n) + (120 if to < n else -95), ease_out(seg(lt, t + .35, t + .65)), INK, 16)
        lab(img, l, x, 950, 60, pop(lt, t + .4), lt)


def s_roundex(img, lt, dur):
    v = "roundex"; n, a, near, b, c = cue(v, dur, "បួនក្បៀស", "រ៉ោន", "ព្រោះ", "ហ្វ្លរ", "ស៊ីល"); heading(img, "Round 4.7", 1, 84); panel(img, W / 2, 375, 1780, 410, 1, tint(SKY, .65), 50); code(img, "let num = 4.7;", W / 2, 245, 640, 110, 62); x0, x1 = 300, 1620
    q = ease_out(seg(lt, near, near + .5)); x = x0 + (x1 - x0) * .7
    if q > 0: rect(img, x + (x1 - x) * q / 2, 455, (x1 - x) * q, 30, MINT, 12, 0)
    line_(img, x0, x1, 455, 10, {0: "4", 10: "5"}, 76); dot(img, x, 455 - 60 * (1 - seg(lt, n, n + .25)), RED, 1, 32); txt(img, "4.7", x, 365, 62, RED, pop(lt, n)); lab(img, "Closer to 5", x + 70, 536, 40, pop(lt, near), lt, MINT, INK)
    for j, (s, o, l, t, c2) in enumerate((("Math.round(num)", "5", "Nearest", a, SKY), ("Math.floor(num)", "4", "Down", b, MINT), ("Math.ceil(num)", "5", "Up", c, GOLD))):
        xx, k = 340 + j * 620, pop(lt, t)
        if not slot(img, xx, 820, 580, 400, lt, k, 50): continue
        panel(img, xx, 820, 580, 400, k, tint(c2, .5), 50)
        if k > .9: code(img, s, xx, 705, 520, 125, 54); txt(img, l, xx - 130, 890, 72); res(img, o, xx + 150, 890, 180, pop(lt, t + .5), lt, c2)


def s_fixed(img, lt, dur):
    v = "fixed"; a, b, c, d = cue(v, dur, "ខ្ទង់ទសភាគ", "លេខនៅក្រោយ", "ធូហ្វីក", "ចំនួនខ្ទង់"); heading(img, "toFixed()", 1, 92); panel(img, W / 2, 395, 1780, 460, 1, tint(MINT, .6), 50); q = ease_io(seg(lt, d, d + .7))
    xs = beads(img, "3.14159265", W / 2, 345, 150, lambda i: GOLD if i >= 2 and lt > b else CARD, lambda i: 90 * q if i > 3 else -14 * seg(lt, d, d + .4), k=lambda i: 1 - .999 * q if i > 3 else 1.0)
    w = ease_out(seg(lt, a, a + .5))
    if w > 0 and q <= 0: rect(img, (xs[2] + xs[9]) / 2, 450, (xs[9] - xs[2] + 130) * w, 14, NAVY, 7, 0)
    (lab(img, "Decimal Digits", (xs[2] + xs[9]) / 2, 535, 60, pop(lt, a), lt) if q <= 0 else pill(img, "2 Digits", (xs[2] + xs[3]) / 2, 535, 60, GOLD, INK, q))
    s = "pi.toFixed(2)"; z = 100; k = pop(lt, c)
    if k < 1: ghost(img, 590, 850, 1000, 280, lt, 34)
    code(img, s, 590, 850, 1000, 280, z, k)
    if k > .9: boxed(img, 590 - len(s) * z * C.CW / 2, 850, z, s, 11, 1, d, lt, GOLD)
    console(img, 1500, 850, 700, 360, [("3.14", d + .7)], lt, 190)


def s_fixedex(img, lt, dur):
    v = "fixedex"; a, b, c, d, e = cue(v, dur, "ដប់ប្រាំបួន", "ពន្ធដប់", "វែងពេក", "ដាក់លេខពីរ", "បង្ហាញ"); heading(img, "Show a Price", 1, 84)
    for x, n, s, t, col in ((340, "Price", "19.3", a, SKY), (960, "Tax", "10%", b, GOLD)):
        panel(img, x, 300, 580, 250, 1, tint(col, .55), 46); txt(img, n, x - 155, 296, 76); res(img, s, x + 115, 300, 150, pop(lt, t), lt, col)
    k = pop(lt, b + .6)
    if k < 1: ghost(img, 1580, 300, 580, 250, lt, 34)
    code(img, "19.3 * 0.1", 1580, 300, 580, 250, 84, k)
    row(img, lt, 580, 245, "tax", 96, "1.9300000000000002", 0, c - .2, RED, tint(RED, .35), cw=400, rx=1170, rh=150)
    s = "tax.toFixed(2)"; x0 = row(img, lt, 870, 265, s, 92, '"1.93"', d, e, MINT, cw=960, rx=1470)
    if x0: boxed(img, x0, 870, 92, s, 12, 1, d + .2, lt, GOLD)


def s_fixednote(img, lt, dur):
    v = "fixednote"; a, b, c, d = cue(v, dur, "ស្ទ្រីង", "មិនមែន", "បូកបន្ត", "បម្លែង"); heading(img, "Be Careful!", 1, 84); put(img, V.V.V.warn(), 1400, 110, .42 * (1 + .06 * math.sin(lt * 8)))
    panel(img, W / 2, 400, 1780, 430, 1, tint(RED, .6), 50); code(img, "tax.toFixed(2)", 500, 400, 800, 200, 86); arrow(img, 930, 400, 1040, 400, 1, INK, 18); res(img, '"1.93"', 1390, 320, 190, 1, lt, CARD)
    lab(img, "String", 1230, 520, 58, pop(lt, a), lt, MINT, INK); lab(img, "Not a Number", 1590, 520, 50, pop(lt, b), lt, RED)
    k = pop(lt, c)
    if slot(img, W / 2, 840, 1780, 370, lt, k, 50):
        panel(img, W / 2, 840, 1780, 370, k, tint(MINT, .5), 50)
        if k > .9: txt(img, "Convert First, Then Add", W / 2, 720, 70); s = 'Number("1.93")'; code(img, s, 500, 890, 800, 180, 86); boxed(img, 500 - 7 * 86 * C.CW, 890, 86, s, 0, 6, d, lt, GOLD); arrow(img, 930, 890, 1040, 890, ease_out(seg(lt, d + .3, d + .6)), INK, 18); res(img, "1.93", 1240, 890, 170, pop(lt, d + .6), lt, GOLD); lab(img, "Number", 1590, 890, 62, pop(lt, d + .8), lt)


def s_maxmin(img, lt, dur):
    v = "maxmin"; a, b, n, c, d = cue(v, dur, "ម៉ាក់", "មីន", "ក្នុងចំណោម", "ប្រាំបួន", "គឺមួយ"); heading(img, "Biggest and Smallest", 1, 84); panel(img, W / 2, 400, 1780, 460, 1, tint(SKY, .65), 50)
    for i, q in enumerate((3, 7, 2, 9, 1)):
        x = 360 + i * 300; h = 34 * q * ease_out(seg(lt, i * .1, .5 + i * .1)) + 8; col = GOLD if q == 9 and lt > c else RED if q == 1 and lt > d else CARD
        rect(img, x, 530 - h / 2, 170, h, col, min(24, int(h / 2.2)), 7); txt(img, str(q), x, 582, 72, INK, 1 + .2 * math.sin(math.pi * seg(lt, n + i * .12, n + i * .12 + .4)))
    lab(img, "Max", 1030, 250, 50, pop(lt, c), lt, GOLD, INK); lab(img, "Min", 1560, 430, 50, pop(lt, d), lt, RED)
    for y, s, o, t, tv, col in ((752, "Math.max(3, 7, 2, 9, 1)", "9", a, c, GOLD), (955, "Math.min(3, 7, 2, 9, 1)", "1", b, d, RED)): row(img, lt, y, 185, s, 72, o, t, tv, col, cw=1130, rx=1540, fg=INK if o == "9" else WHITE)


def s_abs(img, lt, dur):
    v = "abs"; n, a, b, c, d = cue(v, dur, "តម្លៃដាច់ខាត", "ប្ដូរ", "ដកប្រាំ", "ក្លាយ", "ចំណែក"); heading(img, "Math.abs()", 1, 92); panel(img, W / 2, 400, 1780, 460, 1, tint(PINK, .7), 50); X = lambda q: W / 2 + q * 100   # noqa: E731
    line_(img, X(-8), X(8), 480, 16, {i + 8: str(i) for i in (-5, 0, 5, 7)}, 60); q = ease_io(seg(lt, c, c + .7)); dot(img, X(-5 + 10 * q), 480 - 115 * math.sin(math.pi * q), RED, 1, 34)
    if lt > d: dot(img, X(7), 480, GOLD, pop(lt, d), 34)
    lab(img, "Absolute Value", W / 2, 248, 54, pop(lt, n), lt, NAVY)
    for x, s, t in ((300, "Negative", a), (1620, "Positive", a + .5)): lab(img, s, x, 325, 48, pop(lt, t), lt, RED if x < 900 else MINT, WHITE if x < 900 else INK)
    row(img, lt, 752, 185, "Math.abs(-5)", 84, "5", b, c + .6, PINK, cw=900, rx=1400, fg=WHITE); row(img, lt, 955, 185, "Math.abs(7)", 84, "7", d, d + .6, GOLD, cw=900, rx=1400); lab(img, "Same", 1660, 955, 46, pop(lt, d + .8), lt)


def s_absex(img, lt, dur):
    v = "absex"; a, b, c, d, e, f = cue(v, dur, "ពេលព្រឹក", "ពេលថ្ងៃ", "ដប់ប្រាំបី ដក", "ស្មើដក", "អាប់", "ខុសគ្នា"); heading(img, "Temperature Difference", 1, 84)
    for x, n, s, t, col, no in ((490, "Morning", "18°C", a, SKY, False), (1430, "Noon", "30°C", b, GOLD, True)):
        panel(img, x, 370, 840, 400, 1, tint(col, .55), 50); put(img, sun(no), x - 250, 370, 1.05, rot=lt * 12); txt(img, n, x + 120, 265, 72); res(img, s, x + 120, 430, 190, pop(lt, t + .3), lt, col)
    row(img, lt, 705, 215, "18 - 30", 88, "-12", c, d, STEEL, cw=900, rx=1430); row(img, lt, 945, 215, "Math.abs(18 - 30)", 76, "12", e, e + .5, MINT, cw=900, rx=1300); lab(img, "12°C Apart", 1610, 945, 54, pop(lt, f), lt)


def s_random(img, lt, dur):
    v = "random"; a, n, b, c, d, e = cue(v, dur, "រេនដម", "ចៃដន្យ", "ចាប់ពីសូន្យ", "មិនដល់", "រាល់ពេល", "លទ្ធផល"); heading(img, "Math.random()", 1, 92); ts = (n, d, e); vals = ("0.27", "0.84", "0.51"); k = pop(lt, a)
    if k < 1: ghost(img, W / 2, 275, 1000, 180, lt, 34)
    code(img, "Math.random()", W / 2, 275, 1000, 180, 104, k); panel(img, W / 2, 540, 1780, 290, 1, tint(RED, .68), 50); x0, x1 = 300, 1620; line_(img, x0, x1, 515, 10, {0: "0", 10: "1"}, 80)
    dot(img, x0, 515, MINT, pop(lt, b), 30); dot(img, x1, 515, WHITE, pop(lt, c), 30); lab(img, "From 0", x0 + 190, 615, 46, pop(lt, b), lt, MINT, INK); lab(img, "Never 1", x1 - 190, 615, 46, pop(lt, c), lt, RED)
    for i, (s, t, col) in enumerate(zip(vals, ts, (GOLD, SKY, LILAC))):
        x, k = 340 + i * 620, pop(lt, t); dot(img, x0 + (x1 - x0) * float(s), 515, col, k, 26)
        if slot(img, x, 840, 580, 240, lt, k, 46):
            panel(img, x, 840, 580, 240, k, tint(col, .4), 46)
            if k > .9: txt(img, s, x, 835, 140)
    txt(img, "Example values: yours will be different", W / 2, 1024, 42, NAVY, 1, "Medium")


def s_dice(img, lt, dur):
    v = "dice"; a, b, c = cue(v, dur, "ពីមួយ", "ដូចគ្រាប់", "បីជំហាន"); heading(img, "Roll the Dice", 1, 84); panel(img, W / 2, 395, 1780, 460, 1, tint(RED, .65), 50); roll = lt < c
    n = 1 + int(lt * 7) * 5 % 6 if roll else 5; put(img, die(n), W / 2, 395 - (36 * abs(math.sin(lt * 6)) if roll else 0), 1.25, rot=(lt * 260) % 360 if roll else 0)
    for i in range(6):
        x, k = 285 + i * 270, pop(lt, a + i * .13)
        if slot(img, x, 755, 200, 200, lt, k, 42): put(img, die(i + 1, tint(GOLD, .5)), x, 755, .78 * k)
    for i in range(3): lab(img, f"Step {i + 1}", 480 + i * 480, 965, 66, pop(lt, c + i * .2), lt, (SKY, MINT, GOLD)[i], INK)


FORM = "Math.floor(Math.random() * 6) + 1"


def s_steps(img, lt, dur):
    v = "steps"; a, a2, b, b2, c, c2 = cue(v, dur, "ជំហានទីមួយ", "គុណ", "ជំហានទីពីរ", "យើងបានចំនួន", "ជំហានទីបី", "យើងបានលេខ"); heading(img, "Three Steps", 1, 84); z = 78; x0 = W / 2 - len(FORM) * z * C.CW / 2; code(img, FORM, W / 2, 255, 1780, 160, z)
    boxed(img, x0, 255, z, FORM, 11, 17, a, lt, SKY) if lt < b else boxed(img, x0, 255, z, FORM, 0, 10, b, lt, MINT) if lt < c else boxed(img, x0, 255, z, FORM, 30, 3, c, lt, GOLD)
    for j, (s, o, r, t, tv, col) in enumerate((("Math.random() * 6", "4.32", "0 to 5.99", a, a2 + .5, SKY), ("Math.floor(4.32)", "4", "0 to 5", b, b2, MINT), ("4 + 1", "5", "1 to 6", c, c2, GOLD))):
        y, k = 470 + j * 232, pop(lt, t)
        if not slot(img, W / 2, y, 1780, 212, lt, k, 46): continue
        panel(img, W / 2, y, 1780, 212, k, tint(col, .55), 46)
        if k > .9: res(img, str(j + 1), 180, y, 120, 1, lt, NAVY, WHITE); code(img, s, 660, y, 780, 145, 68); arrow(img, 1075, y, 1155, y, ease_out(seg(lt, tv - .3, tv)), INK, 14); res(img, o, 1305, y, 145, pop(lt, tv), lt, col); lab(img, r, 1640, y, 60, pop(lt, tv + .3), lt)


BETWEEN = ["function randomBetween(min, max) {", "  let count = max - min + 1;", "  return Math.floor(Math.random() * count) + min;", "}"]


def s_between(img, lt, dur):
    v = "between"; f, a, b, c = cue(v, dur, "រូបមន្ត", "ប៉ារ៉ាម៉ែត្រ", "លេខតូច", "លេខធំ"); heading(img, "Put It in a Function", 1, 84); z = 55
    x0, ys = ed(img, W / 2, 425, 1780, 510, BETWEEN, z, 102); boxed(img, x0, ys[2], z, BETWEEN[2], 9, 40, f, lt, RED) if lt < a else None
    for r, i, t, c2 in ((0, 23, b, MINT), (0, 28, c, GOLD), (1, 20, b, MINT), (1, 14, c, GOLD), (2, 45, b, MINT)): boxed(img, x0, ys[r], z, BETWEEN[r], i, 3, t, lt, c2)
    cards(img, lt, [("min", "Smallest Number", b, MINT), ("max", "Biggest Number", c, GOLD)], 875, 310)


def s_betweenex(img, lt, dur):
    v = "betweenex"; a, b, g, *ts = cue(v, dur, "ពីមួយ", "ឬពីហាសិប", "ហ្គេម", "គ្រាប់", "សត្រូវ", "រង្វាន់"); heading(img, "Use It Anywhere", 1, 84)
    row(img, lt, 300, 215, "randomBetween(1, 10)", 74, "7", a, a + .8, MINT, cw=1060, rx=1450); row(img, lt, 535, 215, "randomBetween(50, 100)", 74, "83", b, b + .8, GOLD, cw=1060, rx=1450)
    for i, (s, im, t, c) in enumerate((("Dice", die(5), ts[0], RED), ("Enemy", monster(), ts[1], LILAC), ("Prize", gift(), ts[2], MINT))):
        x, k = 340 + i * 620, pop(lt, t)
        if slot(img, x, 850, 580, 360, lt, k, 50):
            panel(img, x, 850, 580, 360, k, tint(c, .55), 50)
            if k > .9: put(img, im, x - 130, 845 + bob(lt, i, 8), .95); txt(img, s, x + 125, 846, 76)


def s_pow(img, lt, dur):
    v = "pow"; p, m, a, b, c, d = cue(v, dur, "ផៅ", "គុណលេខ", "ពីរស្វ័យ", "គឺពីរ", "ស្មើ", "យើងក៏"); heading(img, "Math.pow()", 1, 92); panel(img, W / 2, 375, 1780, 410, 1, tint(GOLD, .6), 50)
    txt(img, "2", 300, 350, 220, INK); txt(img, "3", 415, 265, 115, RED, 1 + .25 * math.sin(math.pi * seg(lt, a, a + .6))); lab(img, "3 Times", 350, 520, 44, pop(lt, m), lt, RED); txt(img, "=", 590, 375, 120)
    for i in range(3):
        x = 770 + i * 230; t = b + i * .45; k = pop(lt, t)
        if slot(img, x, 375, 160, 180, lt, k, 36): rect(img, x, 375, 160, 180, SKY, 36, 7, k); txt(img, "2", x, 370, 120, INK, k)
        if i < 2: txt(img, "×", x + 115, 372, 76)
    txt(img, "=", 1395, 375, 120); res(img, "8", 1590, 375, 210, pop(lt, c), lt, MINT)
    row(img, lt, 710, 215, "Math.pow(2, 3)", 86, "8", p, c, GOLD, cw=900, rx=1380); x0 = row(img, lt, 945, 215, "2 ** 3", 86, "8", d, d + .9, LILAC, cw=900, rx=1380)
    if x0: boxed(img, x0, 945, 86, "2 ** 3", 2, 2, d + .4, lt, GOLD); lab(img, "Same", 1640, 945, 50, pop(lt, d + 1.1), lt)


def s_sqrt(img, lt, dur):
    v = "sqrt"; p, m, a, b, c = cue(v, dur, "ស្គ្វែររូត", "រកលេខ", "ឫសការ៉េនៃ", "គឺប្រាំ", "ព្រោះ"); heading(img, "Math.sqrt()", 1, 92); panel(img, 490, 615, 840, 830, 1, tint(SKY, .6), 56); n = int(25 * seg(lt, a, a + 1.0)) if lt > a else 0; z = 104
    for i in range(25): rect(img, 530 + (i % 5 - 2) * z, 490 + (i // 5 - 2) * z, z - 8, z - 8, GOLD if i < n else CARD, 18, 5)
    for x, y in ((530, 815), (200, 490)): txt(img, "5", x, y, 96, RED, pop(lt, c + (0 if y > 800 else .3)))
    lab(img, "25 Squares", 530, 945, 54, pop(lt, a + 1.0), lt)
    k = pop(lt, p)
    if k < 1: ghost(img, 1430, 300, 840, 200, lt, 34)
    code(img, "Math.sqrt(25)", 1430, 300, 840, 200, 96, k); panel(img, 1430, 565, 840, 270, 1, tint(MINT, .55), 50); txt(img, "Answer", 1220, 560, 80); res(img, "5", 1600, 565, 190, pop(lt, b), lt, MINT)
    panel(img, 1430, 875, 840, 310, 1, tint(GOLD, .6), 50); q = lt > c
    for x, s in ((1120, "5" if q else "?"), (1390, "5" if q else "?")): res(img, s, x, 875, 150, pop(lt, m) if not q else 1, lt, RED if q else STEEL, WHITE if q else INK)
    txt(img, "×", 1255, 870, 90); txt(img, "=", 1525, 870, 90); txt(img, "25", 1685, 870, 120)


def s_tonumber(img, lt, dur):
    v = "tonumber"; a, s_, b, c, d, e = cue(v, dur, "ក្នុងប្រអប់", "ស្ទ្រីង", "សែសិបពីរ", "បូកប្រាំបី", "លទ្ធផល", "ភ្ជាប់"); heading(img, "Input is a String", 1, 84); panel(img, W / 2, 330, 1780, 320, 1, tint(SKY, .6), 50); txt(img, "Your Number", 330, 325, 68)
    rect(img, 870, 330, 560, 170, WHITE, 34, 7); n = int(2 * seg(lt, a + .2, a + .8) + .01); txt(img, "42"[:n], 870, 326, 110, INK) if n else None
    if lt % 1 < .55: rect(img, 870 + n * 36 + 8 if n else 650, 330, 8, 110, NAVY, 3, 0)
    lab(img, '"42" is a String', 1470, 330, 56, pop(lt, s_), lt, MINT, INK)
    panel(img, W / 2, 770, 1780, 510, 1, tint(RED, .65), 50); s = '"42" + 8'; k = pop(lt, c)
    if k < 1: ghost(img, 530, 690, 800, 220, lt, 34)
    code(img, s, 530, 690, 800, 220, 120, k); arrow(img, 960, 690, 1070, 690, ease_out(seg(lt, d - .3, d)), INK, 18); q = ease_io(seg(lt, d, d + .5))
    if lt < d: ghost(img, 1420, 690, 560, 200, lt, 40)
    else:
        for i, ch in enumerate("428"): tile(img, ch, 1420 + (i - 1) * 178 + (90 * (1 - q) if i == 2 else 0), 690, 168, GOLD if i < 2 else SKY)
    lab(img, "Joined, Not Added", 960, 925, 66, pop(lt, e), lt, RED)


def s_convert(img, lt, dur):
    v = "convert"; a, b, c, d = cue(v, dur, "Number", "ទៅជាលេខ", "សែសិបពីរ", "ស្មើ"); heading(img, "Change It to a Number", 1, 84); panel(img, W / 2, 335, 1780, 330, 1, tint(MINT, .6), 50)
    res(img, '"42"', 330, 310, 180, 1, lt, CARD); txt(img, "String", 330, 450, 56, NAVY); arrow(img, 520, 310, 640, 310, ease_out(seg(lt, a, a + .3)), INK, 18); k = pop(lt, a)
    if k < 1: ghost(img, 960, 310, 560, 190, lt, 34)
    code(img, "Number()", 960, 310, 560, 190, 104, k); arrow(img, 1275, 310, 1395, 310, ease_out(seg(lt, b - .2, b + .1)), INK, 18); res(img, "42", 1590, 310, 180, pop(lt, b + .1), lt, GOLD); txt(img, "Number", 1590, 450, 56, NAVY, pop(lt, b + .1))
    ls = ['let num = Number("42");', "console.log(num + 8);"]; z = 68; x0, ys = ed(img, 660, 780, 1160, 480, ls, z, 145, hot=1 if lt > c else 0); boxed(img, x0, ys[0], z, ls[0], 10, 12, a, lt, GOLD); boxed(img, x0, ys[1], z, ls[1], 12, 7, c, lt, MINT); console(img, 1560, 780, 580, 480, [("50", d + .2)], lt, 230)


def s_parse(img, lt, dur):
    v = "parse"; q, a, b, c, d = cue(v, dur, "អក្សរ", "ផាសអ៊ីន", "ផាសហ្វ្លូត", "តែបើ", "ណាន់"); heading(img, "Numbers with Letters", 1, 84)
    for j, (s, o, t, tv, col, i, n, nt) in enumerate((('parseInt("42px")', "42", a, a + .9, SKY, 10, 2, "Integer Only"), ('parseFloat("3.14em")', "3.14", b, b + 1.0, MINT, 12, 4, "Keeps Decimals"), ('parseInt("abc")', "NaN", c, d, RED, 10, 3, "Starts with Letters"))):
        x0 = row(img, lt, 325 + j * 277, 252, s, 80, o, t, tv, col, cw=1060, rx=1510, note=nt, rh=130, fg=WHITE if j == 2 else INK)
        if x0: boxed(img, x0, 325 + j * 277, 80, s, i, n, t + .4, lt, RED if j == 2 else GOLD)


def s_calc(img, lt, dur):
    v = "calc"; a, n, b, c, d = cue(v, dur, "ម៉ាស៊ីន", "តម្លៃបី", "លេខទីមួយ", "លេខទីពីរ", "និងសញ្ញា"); heading(img, "Simple Calculator", 1, 84); calculator(img, 1560, 615, 1.02, "10 + 3" if lt > d else "10", "+-×÷" if lt > d else "", B.squash(lt, a, .5, .06)[1])
    s = "function calculate(a, b, operator) {"; z = 50; x0 = 635 - len(s) * z * C.CW / 2; code(img, s, 635, 285, 1150, 170, z)
    for (i, w, l, e, t, col, y) in ((19, 1, "a", "First Number", b, GOLD, 495), (22, 1, "b", "Second Number", c, MINT, 715), (25, 8, "operator", "+  -  *  /", d, LILAC, 935)):
        boxed(img, x0, 285, z, s, i, w, t, lt, col); k = pop(lt, t)
        if slot(img, 635, y, 1150, 200, lt, k, 46):
            panel(img, 635, y, 1150, 200, k, tint(col, .5), 46)
            if k > .9: code(img, l, 290, y, 400, 130, 72); txt(img, e, 830, y - 4, 76)


def s_switch(img, lt, dur):
    v = "switch"; a, *ts, r = cue(v, dur, "ស្វីច", "បូក", "ដក", "គុណ", "ចែក", "រួចផ្ដល់"); heading(img, "Choose with switch", 1, 84); ls = ["switch (operator) {", '  case "+": return a + b;', '  case "-": return a - b;', '  case "*": return a * b;', '  case "/": // next', "}"]; z = 66
    i = sum(lt > t for t in ts); x0, ys = ed(img, 660, 605, 1160, 890, ls, z, 128, hot=0 if i == 0 else i if lt < r else None); boxed(img, x0, ys[0], z, ls[0], 0, 6, a, lt, GOLD)
    for j in range(3): boxed(img, x0, ys[j + 1], z, ls[j + 1], 12, 6, r + j * .25, lt, MINT)
    for j, (s, n, t, c) in enumerate(zip("+-×÷", ("Add", "Subtract", "Multiply", "Divide"), ts, (GOLD, SKY, MINT, PINK))):
        y, k = 262 + j * 228, pop(lt, t)
        if slot(img, 1560, y, 580, 205, lt, k, 46):
            panel(img, 1560, y, 580, 205, k, tint(c, .5), 46)
            if k > .9: rect(img, 1375, y, 140, 140, c, 36, 7); txt(img, s, 1375, y - 4, 110); txt(img, n, 1645, y - 4, 70)


def s_zero(img, lt, dur):
    v = "zero"; a, p, b, c = cue(v, dur, "ការចែក", "ពិនិត្យ", "ស្មើសូន្យ", "បង្ហាញសារ"); heading(img, "Never Divide by 0", 1, 84); ls = ['case "/":', "  if (b === 0) {", '    return "Cannot divide by 0!";', "  }", "  return (a / b).toFixed(2);"]; z = 62
    x0, ys = ed(img, W / 2, 440, 1780, 540, ls, z, 90, hot=2 if lt > c else 1 if lt > p else 0); boxed(img, x0, ys[1], z, ls[1], 6, 7, p, lt, GOLD); boxed(img, x0, ys[2], z, ls[2], 11, 21, c, lt, RED)
    for x, s, n, t, col in ((490, "b === 0", "Show a Message", b, RED), (1430, "b !== 0", "Divide", c + 1.2, MINT)):
        k = pop(lt, t)
        if slot(img, x, 890, 840, 290, lt, k, 46):
            panel(img, x, 890, 840, 290, k, tint(col, .5), 46)
            if k > .9: code(img, s, x, 830, 480, 130, 76); txt(img, n, x + 40, 968, 70); put(img, badge("no" if x < 900 else "ok", 50), x - 340, 890)


def s_calcrun(img, lt, dur):
    v = "calcrun"; a, a2, b, b2, c, c2, d, d2 = cue(v, dur, "ដប់ បូក", "ដប់បី", "ដប់ ដក", "ប្រាំពីរ", "ដប់ គុណ", "សាមសិប", "ហើយដប់", "កូដ"); heading(img, "Try It!", 1, 84)
    for j, (o, r, t, tv, col) in enumerate((("+", "13", a, a2, GOLD), ("-", "7", b, b2, SKY), ("*", "30", c, c2, MINT))):
        y = 275 + j * 212; s = f'calculate(10, 3, "{o}")'; x0 = row(img, lt, y, 195, s, 78, r, t, tv, col, cw=1160, rx=1550)
        if x0: boxed(img, x0, y, 78, s, 17, 3, t + .3, lt, col)
    k = pop(lt, d)
    if slot(img, W / 2, 925, 1780, 225, lt, k, 46):
        panel(img, W / 2, 925, 1780, 225, k, tint(RED, .55), 46)
        if k > .9: s = 'calculate(10, 0, "/")'; code(img, s, 495, 925, 780, 150, 58); boxed(img, 495 - len(s) * 58 * C.CW / 2, 925, 58, s, 14, 1, d + .5, lt, RED); arrow(img, 905, 925, 985, 925, ease_out(seg(lt, d2 - .3, d2)), INK, 14); lab(img, "Cannot divide by 0!", 1410, 925, 66, pop(lt, d2), lt, RED)


def four(img, lt, items):
    heading(img, "What We Learned Today", 1, 84)
    for i, (s, a, t, c) in enumerate(items):
        x, y, k = 500 + i % 2 * 920, 395 + i // 2 * 420, pop(lt, t)
        if not slot(img, x, y, 880, 380, lt, k, 50): continue
        panel(img, x, y, 880, 380, k, tint(c, .4), 50)
        if k > .9:
            n = len(s); z = min(88 if n == 1 else 62, int(750 / max(map(len, s)) / C.CW))
            for j, q in enumerate(s): code(img, q, x, y - 65 + (j - (n - 1) / 2) * 112, 810, 105 if n > 1 else 150, z, 1, 30)
            txt(img, a, x, y + 112, 62)


def s_recap(img, lt, dur):
    a, b, c, d = cue("recap", dur, "រ៉ោន", "ម៉ាក់", "អាប់", "រេនដម"); four(img, lt, ((("round() floor()", "ceil()"), "Round a Number", a, SKY), (("max()", "min()"), "Biggest and Smallest", b, LILAC), (("abs()",), "Absolute Value", c, PINK), (("random()",), "Random Number", d, RED)))


def s_recap2(img, lt, dur):
    a, b, c, d = cue("recap2", dur, "ផៅ", "ធូហ្វីក", "Number", "ហើយ"); four(img, lt, ((("pow()", "sqrt()"), "Power and Square Root", a, GOLD), (("toFixed()",), "Sets Decimal Digits", b, MINT), (("Number() parseInt()", "parseFloat()"), "String to Number", c, SKY), (("isNaN()",), "Checks for NaN", d, STEEL)))


def s_outro(img, lt, dur):
    a, b, c, t = cue("outro", dur, "អារេ", "តម្លៃច្រើន", "អថេរ", "ជួបគ្នា")
    if lt < t:
        pill(img, "NEXT LESSON", W / 2, 140, 64, NAVY); txt(img, "Arrays", W / 2, 325, 180, NAVY, B.squash(lt, a, .5, .12)[1]); panel(img, W / 2, 720, 1780, 500, 1, tint(SKY, .6), 56); txt(img, "[", 190, 660, 260); txt(img, "]", 1730, 660, 260)
        for i, (s, col) in enumerate((('"Dara"', GOLD), ('"Sokha"', MINT), ('"Lina"', LILAC))):
            x, k = W / 2 + (i - 1) * 470, pop(lt, b + i * .2)
            if slot(img, x, 665, 430, 220, lt, k, 50): rect(img, x, 665 + bob(lt, i, 6), 430, 220, col, 50, 8, k); txt(img, s, x, 660 + bob(lt, i, 6), 92, INK, k)
        lab(img, "One Variable", W / 2, 885, 66, pop(lt, c), lt); return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"number": GOLD, "math": SKY, "fixed": MINT, "maxmin": LILAC, "random": RED, "pow": GOLD, "tonumber": MINT, "calc": SKY, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"today": ["Number"], "number": ["ចំនួនគត់", "ចំនួនទសភាគ", "លេខអវិជ្ជមាន"], "infinity": ["ពីរទៀត", "អនន្ត", "លទ្ធផល"], "nan": ["មិនមែន", "យកពាក្យ"], "isnan": ["ធ្រូ", "false"], "math": ["ជាច្រើន", "យើងសរសេរ Math", "ដាក់សញ្ញា", "រួចសរសេរ"],
        "round": ["រ៉ោន", "ហ្វ្លរ", "ស៊ីល"], "roundex": ["រ៉ោន", "ហ្វ្លរ", "ស៊ីល"], "fixed": ["ធូហ្វីក"], "fixedex": ["វែងពេក", "បង្ហាញ"], "fixednote": ["ស្ទ្រីង", "មិនមែន", "បូកបន្ត"], "maxmin": ["ម៉ាក់", "មីន", "ប្រាំបួន", "គឺមួយ"], "abs": ["ដកប្រាំ", "ចំណែក"],
        "absex": ["ពេលព្រឹក", "ពេលថ្ងៃ", "ស្មើដក", "ខុសគ្នា"], "random": ["រេនដម", "ចៃដន្យ", "រាល់ពេល", "លទ្ធផល"], "dice": ["ពីមួយ", "បីជំហាន"], "steps": ["ជំហានទីមួយ", "ជំហានទីពីរ", "ជំហានទីបី"], "between": ["លេខតូច", "លេខធំ"],
        "betweenex": ["គ្រាប់", "សត្រូវ", "រង្វាន់"], "pow": ["ផៅ", "ស្មើ", "យើងក៏"], "sqrt": ["ស្គ្វែររូត", "គឺប្រាំ"], "tonumber": ["ស្ទ្រីង", "លទ្ធផល", "ភ្ជាប់"], "convert": ["Number", "ស្មើ"], "parse": ["ផាសអ៊ីន", "ផាសហ្វ្លូត", "តែបើ"],
        "calc": ["លេខទីមួយ", "លេខទីពីរ", "និងសញ្ញា"], "switch": ["បូក", "ដក", "គុណ", "ចែក"], "zero": ["ស្មើសូន្យ", "បង្ហាញសារ"], "calcrun": ["ដប់បី", "ប្រាំពីរ", "សាមសិប", "កូដ"], "recap": ["រ៉ោន", "ម៉ាក់", "អាប់", "រេនដម"],
        "recap2": ["ផៅ", "ធូហ្វីក", "Number", "ហើយ"], "outro": ["តម្លៃច្រើន", "អថេរ"]}


def clicks(scene, dur): return []
