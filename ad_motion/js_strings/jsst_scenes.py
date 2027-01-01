"""Strings & Text (JavaScript course, lesson 11, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
A string is a row of letter tiles: they get counted, flipped, searched, cut, swapped, split and cleaned.
length = gold, upper/lower = blue, search = green, slice = purple, replace = pink, split = red, trim = grey in every scene.
Helpers: lesson 10 (js_functions/jsfn_scenes.py).
"""
import functools, json, math, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_functions")]
from PIL import Image, ImageDraw  # noqa: E402
import jsfn_scenes as V  # noqa: E402
from jsfn_scenes import (B, C, DARK, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, NAVY, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, arrow, badge, bob, cards, code, console, corner, ease_io, ease_out, ed,
                         heading, logo, machine, panel, pill, pop, put, rect, seg, tint, txt)

HOLD = {"title": .4, "today": .9, "review": 1.2, "template": 1.5, "method": 1.3, "length": 1.2, "lenex": 1.5, "lenpw": 1.5, "case": 1.2, "caseex": 1.5, "login": 1.4, "includes": 1.1, "incex": 1.5,
        "email": 1.3, "indexof": 1.3, "idxex": 1.5, "slice": 1.2, "sliceex": 1.5, "sliceend": 1.3, "short": 1.6, "replace": 1.2, "repex": 1.6, "split": 1.3, "splitex": 1.6, "trim": 1.2,
        "trimex": 1.5, "trimuser": 1.5, "combo": 1.5, "profile": 1.9, "recap": 1.4, "recap2": 1.8, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
HELLO, MAIL, LONG = "Hello World", "   dara@gmail.com   ", "JavaScript Programming for Beginners Course"
CARD = (236, 243, 255)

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


def ghost(img, x, y, w, h, lt, r=34): V.ghost(img, x, y, int(w), int(h), lt, int(r))


def slot(img, x, y, w, h, lt, k, r=40):
    """Dashed place of a card that has not landed yet. True = the card can be drawn."""
    if k < 1: ghost(img, x, y, w, h, lt, r)
    return k > .01


def cue(v, dur, *ps): return [at(v, p, dur) for p in ps]


_parts = C.parts
STR = _parts('"a"', False)[0][1]


def parts(s, com):
    """'text' and `text` in the string colour too; ${...} stays white."""
    out = []
    for t in re.split(r"(`[^`]*`|'[^']*')", s) if not com else [s]:
        if t and t[0] in "`'" and not com: out += [(q, WHITE if q.startswith("${") else STR) for q in re.split(r"(\$\{[^}]*\})", t) if q]
        elif t: out += _parts(t, com)
    return out


C.parts = parts


def boxed(img, x0, y, z, s, i, n, t, lt, col=GOLD):
    """Light box behind n letters of a code line; the letters keep their colours (cut from the whole line)."""
    q = ease_out(seg(lt, t, t + .3)); w = n * z * C.CW; cx = x0 + i * z * C.CW + w / 2
    if q <= 0: return
    rect(img, cx, y, (w + 14) * q, z * 1.4, (16, 22, 42), 16, 6, out=col); im = C.line(s, z)[0]; a = 4 + i * z * C.CW
    put(img, im.crop((int(a), 0, int(a + w), im.height)), cx, y, 1, q)


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def glass():
    p = P(300, 300); p.line([(195, 195), (272, 272)], INK, 44).line([(200, 200), (270, 270)], GOLD, 24)
    return p.el(120, 120, 96, 96, (255, 255, 255, 90), 18).arc((58, 58, 182, 182), 190, 250, WHITE, 12).done()


@functools.lru_cache(maxsize=None)
def scissors():
    """Open scissors, blades up."""
    p = P(220, 300)
    p.line([(70, 24), (140, 205)], INK, 30).line([(150, 24), (80, 205)], INK, 30).line([(70, 24), (140, 205)], STEEL, 15).line([(150, 24), (80, 205)], STEEL, 15)
    for x in (62, 158): p.el(x, 238, 42, 42, RED, 8).el(x, 238, 20, 20, WHITE, 8)
    return p.el(110, 128, 10, 10, INK, 0).done()


@functools.lru_cache(maxsize=None)
def face():
    """Student photo."""
    p = P(260, 260); p.rr((8, 8, 252, 252), 40, tint(SKY, .4), 8).rr((58, 186, 202, 270), 50, NAVY, 7).el(130, 118, 62, 66, (255, 214, 170), 7)
    p.poly([(66, 110), (74, 52), (130, 34), (188, 52), (196, 110), (168, 82), (96, 82)], INK, 4).el(108, 122, 7, 9, INK, 0).el(152, 122, 7, 9, INK, 0).arc((106, 120, 154, 162), 20, 160, INK, 7)
    p.d.rectangle(p._s((0, 253, 260, 260)), fill=(0, 0, 0, 0)); return p.done()


# ---------------------------------------------------------------- letter tiles
@functools.lru_cache(maxsize=None)
def glyph(ch, size, fg):
    """One letter on a shared baseline, so . , " and p sit where they do in real text."""
    f = B.font(size); cap = -f.getbbox("H", anchor="ms")[1]; w, h = int(size * 1.5), size * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((w / 2, h / 2 + cap / 2), ch, font=f, fill=fg + (255,), anchor="ms"); return im


def tile(img, ch, x, y, z, c, k=1.0, fg=INK):
    """One character. A space is a pale tile with a small bracket, so students see that it counts."""
    if k <= .01: return
    rect(img, x, y, z * .94, z, c, int(z * .2), 5 if z > 60 else 4, k)
    if k < .5: return
    if ch == " ": a = z * .24; rect(img, x, y + z * .26, a * 2, 7, fg, 3, 0); rect(img, x - a, y + z * .18, 7, z * .2, fg, 3, 0); rect(img, x + a, y + z * .18, 7, z * .2, fg, 3, 0)
    else: put(img, glyph(ch, int(z * .7), tuple(fg)), x, y - z * (.05 if ch in 'gpqy@' else .02), k); K.note(ch, x, y, z * .6 * k, z * .7 * k, k)


def beads(img, s, x, y, z, fill=CARD, dy=None, idx=None, k=None, first=0, icol=None, isz=.46):
    """A string as a row of tiles centred at x. fill / dy / idx / k may be functions of the letter number; idx = scale of
    its number below. -> x of each letter."""
    f = lambda v, i, d: d if v is None else v(i) if callable(v) else v   # noqa: E731
    xs = [x + (i - (len(s) - 1) / 2) * z * 1.06 for i in range(len(s))]
    for i, (ch, a) in enumerate(zip(s, xs)):
        yy = y + f(dy, i, 0); tile(img, ch, a, yy, z, f(fill, i, CARD), f(k, i, 1.0))
        q = f(idx, i, 0)
        if q > .01: txt(img, str(i + first), a, y + z * .88, int(z * isz), f(icol, i, NAVY), q)
    return xs


def lab(img, s, x, y, size, k, lt, fill=NAVY, fg=WHITE):
    """Pill with its empty place while it waits."""
    if k < 1: w = B.pill(s, size, fill, fg).width; ghost(img, x, y, w, int(size * 1.75), lt, int(size * .85))
    pill(img, s, x, y, size, fill, fg, k)


def answer(img, v, x, y, size, k, lt):
    lab(img, v, x, y, size, k, lt, MINT if v == "true" else RED, INK if v == "true" else WHITE)


def num(img, v, x, y, z, k, lt, c=GOLD, fg=INK):
    """Big result in a box."""
    if k < 1: ghost(img, x, y, z * (1.5 if len(v) > 1 else 1), z, lt, 40)
    rect(img, x, y, z * (1.5 if len(v) > 1 else 1), z, c, 40, 8, k)
    if k > .5: txt(img, v, x, y - 4, int(z * .66), fg, k)


def typed(s, lt, t, d=.5): return (s, seg(lt, t, t + d))


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q, = cue("title", dur, "ស្វាគមន៍"); pill(img, "LESSON 11", W / 2, 130, 54, NAVY); txt(img, "Strings & Text", W / 2, 310, 190, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "គ្រប់គ្រងអក្សរ ក្នុង JavaScript", W / 2, 490, 68, PINK)
    s, cs = '"Hello!"', (GOLD, SKY, MINT, PINK, LILAC, SKY, MINT, GOLD); ys = lambda i: 770 + bob(lt, i, 9) - (60 * abs(math.sin((lt - q - i * .09) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .09 else 0)   # noqa: E731
    xs = [W / 2 + (i - 3.5) * 205 for i in range(8)]; rect(img, W / 2, 770, 1740, 16, INK, 8, 0)
    for i, ch in enumerate(s): tile(img, ch, xs[i], ys(i), 184, tint(cs[i], .25))


def s_today(img, lt, dur):
    v = "today"; t0, t1, t2 = cue(v, dur, "ហ្វាំងសិន", "ស្ទ្រីង", "គ្រប់គ្រង"); heading(img, "From Functions to Strings", 1, 84)
    panel(img, 480, 610, 800, 800, 1, tint(SKY, .6), 56); machine(img, 480, 500, 1.0, "function", 60, lt); pill(img, "Lesson 10: Functions", 480, 915, 56, NAVY, WHITE)
    arrow(img, 900, 610, 1020, 610, ease_out(seg(lt, t1 - .5, t1)), INK, 20); k = pop(lt, t1)
    if slot(img, 1440, 610, 800, 800, lt, k, 56):
        panel(img, 1440, 610, 800, 800, k, tint(GOLD, .5), 56)
        if k > .9: beads(img, '"Dara"', 1440, 500, 112, lambda i: tint(GOLD if i in (0, 5) else MINT, .25), lambda i: bob(lt, i, 12) - 46 * math.sin(math.pi * seg(lt, t2 + i * .12, t2 + i * .12 + .5))); pill(img, "Lesson 11: Strings", 1440, 915, 56, NAVY, WHITE)


def s_review(img, lt, dur):
    v = "review"; t0, t1 = cue(v, dur, "បន្តក់មួយ", "បន្តក់ពីរ"); tl = cue(v, dur, "អក្សរ", "ពាក្យ", "ប្រយោគ"); heading(img, "What is a String?", 1, 84); ls = ['let name = "Dara";', "let city = 'Phnom Penh';"]; z = 84
    for i, (s, t) in enumerate(zip(("Letters", "Words", "Sentences"), tl)): lab(img, s, 420 + i * 540, 235, 52, pop(lt, t), lt, (GOLD, MINT, LILAC)[i], INK)
    x0, ys = ed(img, W / 2, 515, 1780, 420, ls, z, 140)
    for i, s, t, c in ((11, ls[1], t0, LILAC), (11, ls[0], t1, GOLD)): r = ls.index(s); n = len(s) - 12; boxed(img, x0, ys[r], z, s, i, n, t, lt, c)
    cards(img, lt, [("'   '", "Single Quotes", t0, LILAC), ('"   "', "Double Quotes", t1, GOLD)], 895, 290)


def s_template(img, lt, dur):
    v = "template"; t0, t1, t2 = cue(v, dur, "ប៊ែកធីក", "ថេមផ្លេត", "អថេរ"); heading(img, "Template Literal", 1, 84); ls = ['let name = "Dara";', "let greeting = `Hello ${name}!`;", "console.log(greeting);"]; z = 76
    x0, ys = ed(img, W / 2, 425, 1780, 510, ls, z, 135)
    for i in (15, 30): boxed(img, x0, ys[1], z, ls[1], i, 1, t0, lt, GOLD)
    boxed(img, x0, ys[1], z, ls[1], 22, 7, t2, lt, MINT)
    for s, a, x, t, c in (("`", "Backtick", 285, t0, GOLD), ("${name}", "Variable", 765, t2, MINT)):
        k = pop(lt, t)
        if slot(img, x, 870, 440, 320, lt, k, 46):
            panel(img, x, 870, 440, 320, k, tint(c, .45), 46)
            if k > .9: code(img, s, x, 815, 350, 135, 76, 1, 30); txt(img, a, x, 960, 64)
    console(img, 1430, 870, 840, 320, [("Hello Dara!", t2 + .8)], lt, 100)


def s_method(img, lt, dur):
    v = "method"; t0, t1, t2, t3 = cue(v, dur, "ជាច្រើន", "មានស្រាប់", "សញ្ញាចុច", "រួចសរសេរ"); heading(img, "String Methods", 1, 84); panel(img, W / 2, 380, 1780, 410, 1, tint(SKY, .6), 50)
    for i, (s, c) in enumerate((("toUpperCase()", SKY), ("includes()", MINT), ("slice()", LILAC), ("replace()", PINK), ("split()", RED), ("trim()", GOLD))):
        x, y, k = W / 2 + (i % 3 - 1) * 570, 285 + i // 3 * 190, pop(lt, t0 + i * .14)
        if slot(img, x, y, 530, 165, lt, k, 40): rect(img, x, y, 530, 165, c, 40, 7, k); code(img, s, x, y, 480, 122, 54, k, 28)
    lab(img, "Built-in Functions", W / 2, 655, 54, pop(lt, t1), lt, NAVY); s = '"Dara".toUpperCase()'; z = 100; x0 = W / 2 - len(s) * z * C.CW / 2
    code(img, "", W / 2, 830, 1480, 180, z); C.cs(img, '"Dara"', x0, 828, z); q = ease_out(seg(lt, t3, t3 + .5))
    if lt > t2: boxed(img, x0, 828, z, s, 6, 1, t2, lt, GOLD)
    if q > .01: C.cs(img, s[7:], x0 + 7 * z * C.CW, 828, z, q)
    for s, x, t, c in (("String", x0 + 3 * z * C.CW, 0, MINT), ("Dot", x0 + 6.5 * z * C.CW, t2, GOLD), ("Method", x0 + 14 * z * C.CW, t3, SKY)): lab(img, s, x, 985, 44, pop(lt, t) if t else 1, lt, c, INK)


def s_length(img, lt, dur):
    v = "length"; t0, t1, t2, t3 = cue(v, dur, "ចំនួន", "ឡេង គឺ", "Property", "មិនត្រូវការ"); heading(img, "length", 1, 92); panel(img, W / 2, 410, 1780, 480, 1, tint(GOLD, .6), 50)
    hit = lambda i: seg(lt, t0 + i * .3, t0 + i * .3 + .35)   # noqa: E731
    beads(img, "Dara", 680, 370, 190, lambda i: GOLD if hit(i) > .3 else CARD, lambda i: -34 * math.sin(math.pi * hit(i)), lambda i: pop(lt, t0 + i * .3), first=1)
    arrow(img, 1150, 370, 1290, 370, ease_out(seg(lt, t0 + 1.2, t0 + 1.5)), INK, 20); num(img, "4", 1470, 370, 220, pop(lt, t0 + 1.5), lt); lab(img, "Characters", 1470, 560, 54, pop(lt, t0 + 1.7), lt)
    s = "name.length"; z = 110; x0 = 620 - len(s) * z * C.CW / 2; code(img, s, 620, 830, 940, 220, z); boxed(img, x0, 828, z, s, 5, 6, t1, lt, GOLD)
    lab(img, "Property", 1470, 770, 64, pop(lt, t2), lt, GOLD, INK); lab(img, "No ( ) Needed", 1470, 920, 64, pop(lt, t3), lt, RED)


def s_lenex(img, lt, dur):
    v = "lenex"; a, b, c, d, e, f, g = cue(v, dur, "ដារ៉ា", "មានបួន", "ភ្នំពេញ", "មានដប់", "ដកឃ្លា", "ទទេ", "សូន្យ"); heading(img, "Count the Characters", 1, 84)
    for j, (s, t, tn, n, col) in enumerate((("Dara", a, b, "4", MINT), ("Phnom Penh", c, d, "10", SKY), ("", f, g, "0", STEEL))):
        y = 315 + j * 275; panel(img, W / 2, y, 1780, 250, 1, tint(col, .55), 46); z = 104; w = (len(s) + 2) * z * 1.06
        for i, ch in enumerate('"' + s + '"'):
            q = ch == '"' and i in (0, len(s) + 1); hot = lt > t + i * .06
            x = 130 + 110 * i if s else 130 + 58 * i
            if q: txt(img, '"', x, y + 10, 110, NAVY)
            else: tile(img, ch, x, y - 12, z, (GOLD if ch == " " and lt > e else tint(col, .1)) if hot else CARD)
            if not q and s: txt(img, str(i), x, y + 78, 44, NAVY, pop(lt, t + .2 + i * .07))
        if j == 2: txt(img, "Empty String", 620, y, 80, INK, pop(lt, t))
        arrow(img, 1400, y, 1505, y, ease_out(seg(lt, tn - .3, tn)), INK, 16); num(img, n, 1670, y, 180, pop(lt, tn), lt)


def s_lenpw(img, lt, dur):
    v = "lenpw"; t0, t1, t2 = cue(v, dur, "តិចជាង", "កូដ", "ខ្លីពេក"); heading(img, "Check a Password", 1, 84); ls = ['let password = "abc";', "if (password.length < 6) {", '  console.log("Password is too short!");', "}"]; z = 64
    x0, ys = ed(img, W / 2, 425, 1780, 510, ls, z, 102, hot=2 if lt > t1 else 1 if lt > t0 else 0); boxed(img, x0, ys[1], z, ls[1], 4, 19, t0, lt, GOLD)
    panel(img, 500, 870, 860, 330, 1, tint(GOLD, .55), 46); txt(img, "Password", 500, 752, 58)
    for i in range(6):
        x = 148 + i * 100
        if i < 3: tile(img, "abc"[i], x, 865, 96, MINT)
        else: ghost(img, x, 865, 90, 96, lt, 20)
        txt(img, str(i + 1), x, 965, 46, NAVY if i < 3 else STEEL)
    lab(img, "3 < 6", 806, 865, 46, pop(lt, t0 + .4), lt, RED); console(img, 1430, 870, 860, 330, [("Password is too short!", t2)], lt, 68)


def s_case(img, lt, dur):
    v = "case"; a, b, c, d = cue(v, dur, "ធូអាប់ពើខេស", "អក្សរធំទាំងអស់", "ធូឡូវើខេស", "អក្សរតូចទាំងអស់"); heading(img, "Change the Case", 1, 84)
    for x, fn, s0, s1, t0, t1, col, n in ((490, "toUpperCase()", "abc", "ABC", a, b, SKY, "All Uppercase"), (1430, "toLowerCase()", "ABC", "abc", c, d, MINT, "All Lowercase")):
        panel(img, x, 610, 880, 830, 1, tint(col, .55), 56); k = pop(lt, t0)
        if k < 1: ghost(img, x, 310, 780, 150, lt, 34)
        code(img, fn, x, 310, 780, 150, 84, k)
        for i in range(3):
            q = seg(lt, t1 - .2 + i * .15, t1 + .25 + i * .15); z = 210; w = abs(math.cos(math.pi * q)); xx = x + (i - 1) * 232
            if w > .5: tile(img, (s1 if q > .5 else s0)[i], xx, 595 - 40 * math.sin(math.pi * q), z, col if q > .5 else CARD)
            else: rect(img, xx, 595 - 40 * math.sin(math.pi * q), max(16, z * .94 * w), z, col, 8, 5)
        lab(img, n, x, 880, 70, pop(lt, t1 + .6), lt, NAVY)


def s_caseex(img, lt, dur):
    v = "caseex"; a, b, c, d = cue(v, dur, "អក្សរធំ", "អក្សរតូច", "ចំណាំ", "មិនប្ដូរ"); heading(img, "A New String Every Time", 1, 84); code(img, 'let name = "Dara Chan";', W / 2, 245, 1240, 150, 78)
    for y, s, o, t, col in ((450, "name.toUpperCase()", "DARA CHAN", a, SKY), (680, "name.toLowerCase()", "dara chan", b, MINT)):
        panel(img, W / 2, y, 1780, 205, 1, tint(col, .55), 46); code(img, s, 460, y, 720, 135, 60); arrow(img, 842, y, 925, y, ease_out(seg(lt, t - .3, t)), INK, 14)
        beads(img, o, 1390, y, 90, lambda i, c=col: c if lt > t + i * .05 else CARD, k=lambda i: pop(lt, t + i * .05) if lt > t else 0)
        if lt < t: ghost(img, 1390, y, 860, 110, lt, 30)
    k = pop(lt, c)
    if slot(img, W / 2, 915, 1780, 205, lt, k, 46):
        panel(img, W / 2, 915, 1780, 205, k, tint(GOLD, .45), 46)
        if k > .9: txt(img, "Original:", 250, 912, 72); beads(img, "Dara Chan", 810, 915, 84, GOLD); lab(img, "Not Changed", 1500, 915, 66, pop(lt, d), lt, NAVY)


def s_login(img, lt, dur):
    v = "login"; a, b, c, d = cue(v, dur, "យើងប្ដូរ", "អក្សរតូច", "ប្រៀបធៀប", "ត្រូវគ្នា"); heading(img, "Compare Usernames", 1, 84)
    for x, n, s, sub in ((490, "inputName", "DARA", "User Types"), (1430, "storedName", "dara", "Saved Name")):
        panel(img, x, 435, 800, 510, 1, tint(SKY if x < 900 else LILAC, .55), 50); txt(img, sub, x, 245, 64); flip = [lt > b + i * .12 for i in range(4)]
        beads(img, "".join(ch.lower() if fl else ch for ch, fl in zip(s, flip)), x, 405, 150, lambda i: MINT if flip[i] else CARD, lambda i: -26 * math.sin(math.pi * seg(lt, b + i * .12 - .15, b + i * .12 + .2)))
        k = pop(lt, a)
        if k < 1: ghost(img, x, 600, 640, 110, lt, 30)
        code(img, n + ".toLowerCase()", x, 600, 740, 110, 46, k)
    k = pop(lt, c); lab(img, "===", W / 2, 405, 60, k, lt, GOLD, INK); console(img, W / 2, 865, 1780, 300, [("Username matched!", d)], lt, 110)
    if lt > d: put(img, badge("ok", 80), 290, 885, pop(lt, d + .2))


def s_includes(img, lt, dur):
    v = "includes"; a, b, c, d, e = cue(v, dur, "អ៊ីនក្លូដ", "រកឃើញ", "ធ្រូ", "រកមិនឃើញ", "false"); heading(img, "includes()", 1, 92); panel(img, W / 2, 385, 1780, 430, 1, tint(MINT, .6), 50)
    s = "I love JavaScript!"; hot = lt > b; xs = beads(img, s, W / 2, 330, 90, lambda i: MINT if hot and 7 <= i <= 16 else CARD)
    sweep = xs[0] + (xs[11] - xs[0]) * ease_io(seg(lt, .2, max(.8, b))); put(img, glass(), sweep + 40 - 330 * ease_io(seg(lt, b, b + .6)), 385 + 75 * ease_io(seg(lt, b, b + .6)) + bob(lt, 0, 8), .8); k = pop(lt, a)
    if k < 1: ghost(img, 1450, 515, 520, 110, lt, 30)
    code(img, "includes()", 1450, 515, 520, 110, 66, k)
    for x, n, val, t, tv, col, g in ((490, "Found", "true", b, c, MINT, "ok"), (1430, "Not Found", "false", d, e, RED, "no")):
        k = pop(lt, t)
        if not slot(img, x, 825, 840, 370, lt, k, 50): continue
        panel(img, x, 825, 840, 370, k, tint(col, .5), 50)
        if k > .9: put(img, badge(g, 70), x - 300, 755); txt(img, n, x + 50, 745, 92); answer(img, val, x + 50, 905, 76, pop(lt, tv), lt)


def s_incex(img, lt, dur):
    v = "incex"; a, b, c, d, e, f = cue(v, dur, "ចាវ៉ាស្គ្រីប", "ធ្រូ", "ផៃថុន", "false", "ចំណាំ", "ក៏ false"); heading(img, "Is the Word There?", 1, 84); s = 'let sentence = "I love JavaScript!";'; z = 72; x0 = W / 2 - len(s) * z * C.CW / 2
    code(img, s, W / 2, 255, 1780, 160, z); boxed(img, x0, 255, z, s, 23, 10, a, lt, MINT)
    for j, (w, val, t, tv) in enumerate((("JavaScript", "true", a, b), ("Python", "false", c, d), ("javascript", "false", e, f))):
        y, k = 470 + j * 225, pop(lt, t); col = MINT if val == "true" else RED
        if not slot(img, W / 2, y, 1780, 200, lt, k, 46): continue
        panel(img, W / 2, y, 1780, 200, k, tint(GOLD if j == 2 else col, .55), 46)
        if k > .9:
            q = f'sentence.includes("{w}")'; code(img, q, 660, y, 1140, 135, 58); answer(img, val, 1400, y, 68, pop(lt, tv), lt)
            if lt > tv: put(img, badge("ok" if val == "true" else "no", 66), 1690, y, pop(lt, tv))
            if j == 2: boxed(img, 660 - len(q) * 58 * C.CW / 2, y, 58, q, 19, 1, f, lt, RED); boxed(img, 660 - len(q) * 58 * C.CW / 2, y, 58, q, 23, 1, f, lt, RED)


def s_email(img, lt, dur):
    v = "email"; a, b, c = cue(v, dur, "អេត", "បើគ្មាន", "មិនត្រឹមត្រូវ"); heading(img, "Check an Email", 1, 84); s = 'email.includes("@")'; code(img, s, W / 2, 255, 1060, 160, 86); boxed(img, W / 2 - len(s) * 86 * C.CW / 2, 255, 86, s, 15, 3, a, lt, GOLD)
    for y, e, val, t, tv, n in ((530, "dara@gmail.com", "true", a, a + .7, "Has @"), (850, "dara.gmail.com", "false", b, c, "No @")):
        col = MINT if val == "true" else RED; panel(img, W / 2, y, 1780, 290, 1, tint(col, .6), 50); txt(img, "Email", 190, y - 95, 50, NAVY)
        beads(img, e, 690, y + 15, 78, lambda i, e=e: GOLD if e[i] == "@" and lt > a else RED if e[i] == "." and i == 4 and lt > b else CARD, lambda i, e=e: -24 * math.sin(math.pi * seg(lt, a, a + .6)) if e[i] == "@" else 0)
        lab(img, n, 1540, y - 82, 44, pop(lt, t + .2), lt, GOLD if val == "true" else STEEL, INK); answer(img, val, 1540, y + 48, 66, pop(lt, tv), lt)


def strip(img, y, lt, z=140, **k):
    """Hello World as tiles with room for the index numbers."""
    panel(img, W / 2, y + 35, 1780, z * 2.35, 1, tint(SKY, .65), 50); return beads(img, HELLO, W / 2, y - 5, z, **k)


def s_indexof(img, lt, dur):
    v = "indexof"; t, a, b, c, d = cue(v, dur, "ទីតាំង", "អ៊ីនដិចអុហ្វ", "លេខរៀង", "សូន្យ", "មិនមែន"); heading(img, "indexOf()", 1, 92)
    xs = strip(img, 340, lt, 146, fill=lambda i: GOLD if i == 0 and lt > c else CARD, idx=lambda i: pop(lt, b + i * .09), icol=lambda i: RED if i == 0 and lt > c else NAVY); k = pop(lt, a)
    if lt < b - .2: put(img, glass(), xs[6] + 30 + 60 * math.sin(lt * 1.6), 395, .9)
    panel(img, 490, 800, 840, 430, 1, tint(MINT, .55), 50)
    if k < 1: ghost(img, 490, 725, 660, 160, lt, 34)
    code(img, "text.indexOf()", 490, 725, 660, 160, 74, k); lab(img, "Finds the Position", 490, 910, 60, k, lt); k = pop(lt, c)
    if slot(img, 1430, 800, 840, 430, lt, k, 50):
        panel(img, 1430, 800, 840, 430, k, tint(GOLD, .45), 50)
        if k > .9: txt(img, "Index Starts at", 1430, 672, 76); num(img, "0", 1230, 870, 190, 1, lt, MINT); num(img, "1", 1570, 870, 190, pop(lt, d), lt, STEEL); put(img, badge("no", 46), 1725, 870, pop(lt, d + .2)); put(img, badge("ok", 46), 1385, 870, 1)


def s_idxex(img, lt, dur):
    v = "idxex"; a, b, c, d = cue(v, dur, "វើល", "ប្រាំមួយ", "តែបើ", "ដកមួយ"); heading(img, "Find the Position", 1, 84)
    strip(img, 340, lt, 146, fill=lambda i: MINT if i >= 6 and lt > a else CARD, dy=lambda i: -18 * ease_out(seg(lt, a, a + .3)) if i >= 6 else 0, idx=1, icol=lambda i: RED if i == 6 and lt > b else NAVY)
    for y, w, n, t, tn, col, note in ((690, "World", "6", a, b, MINT, "Starts Here"), (925, "xyz", "-1", c, d, RED, "Not Found")):
        k = pop(lt, t)
        if not slot(img, W / 2, y, 1780, 210, lt, k, 46): continue
        panel(img, W / 2, y, 1780, 210, k, tint(col, .55), 46)
        if k > .9: code(img, f'text.indexOf("{w}")', 560, y, 940, 140, 68); num(img, n, 1220, y, 150, pop(lt, tn), lt, col, INK if n == "6" else WHITE); lab(img, note, 1570, y, 58, pop(lt, tn + .3), lt)


def s_slice(img, lt, dur):
    v = "slice"; a, b, c, d = cue(v, dur, "ផ្នែកមួយ", "ស្លាយ", "ចាប់ផ្ដើម", "បញ្ចប់"); heading(img, "slice()", 1, 92); q = ease_out(seg(lt, a, a + .5))
    xs = strip(img, 340, lt, 146, fill=lambda i: LILAC if i < 5 and lt > a else CARD, dy=lambda i: -26 * q if i < 5 else 0, idx=1)
    put(img, scissors(), (xs[4] + xs[5]) / 2, 445 + 120 * (1 - q), .62, min(1, q * 2)); s = "text.slice(start, end)"; z = 92; x0 = W / 2 - len(s) * z * C.CW / 2; k = pop(lt, b)
    if k < 1: ghost(img, W / 2, 650, 1340, 165, lt, 34)
    code(img, s, W / 2, 650, 1340, 165, z, k)
    if k > .9: boxed(img, x0, 650, z, s, 11, 5, c, lt, MINT); boxed(img, x0, 650, z, s, 18, 3, d, lt, GOLD)
    cards(img, lt, [("start", "Start Index", c, MINT), ("end", "End Index", d, GOLD)], 902, 290)


def s_sliceex(img, lt, dur):
    v = "sliceex"; a, h, b, c = cue(v, dur, "ពីសូន្យ", "ហេឡូ", "វាយក", "មិនយក"); heading(img, "From 0 to 5", 1, 84); q = ease_out(seg(lt, a, a + .5))
    strip(img, 340, lt, 146, fill=lambda i: LILAC if i < 5 and lt > a else RED if i == 5 and lt > c else CARD, dy=lambda i: -24 * q if i < 5 else 0, idx=lambda i: 1 + .25 * math.sin(math.pi * seg(lt, b + i * .15, b + i * .15 + .4)) if i < 5 else 1,
          icol=lambda i: RED if i == 5 and lt > c else NAVY); s = "text.slice(0, 5)"; z = 84; code(img, s, 530, 680, 880, 180, z); boxed(img, 530 - 8 * z * C.CW, 680, z, s, 11, 4, a, lt, LILAC)
    for s, y, t, c2 in (("Takes 0, 1, 2, 3, 4", 833, b, MINT), ("5 is Not Included", 965, c, RED)): lab(img, s, 530, y, 50, pop(lt, t), lt, c2, INK if c2 == MINT else WHITE)
    console(img, 1440, 800, 820, 430, [("Hello", h)], lt, 170)


def s_sliceend(img, lt, dur):
    v = "sliceend"; a, b, c = cue(v, dur, "ប្រាំមួយ", "រហូត", "វើល"); heading(img, "From 6 to the End", 1, 84); n = 6 + int(5 * seg(lt, b, b + .5)) if lt > b else 6
    strip(img, 340, lt, 146, fill=lambda i: LILAC if 6 <= i <= n and lt > a else CARD, dy=lambda i: -24 * ease_out(seg(lt, b + (i - 6) * .1, b + .3 + (i - 6) * .1)) if i >= 6 else 0, idx=1, icol=lambda i: RED if i == 6 and lt > a else NAVY)
    s = "text.slice(6)"; z = 100; code(img, s, 530, 715, 880, 220, z); boxed(img, 530 - len(s) * z * C.CW / 2, 715, z, s, 11, 1, a, lt, LILAC); lab(img, "To the End", 530, 925, 64, pop(lt, b), lt, LILAC, INK); console(img, 1440, 800, 820, 430, [("World", c)], lt, 170)


def s_short(img, lt, dur):
    v = "short"; a, b, c = cue(v, dur, "កាត់", "ម្ភៃ", "ចុចបី"); heading(img, "Shorten a Long Title", 1, 84); z = 64; w = z * C.CW; x0 = W / 2 - len(LONG) * w / 2; panel(img, W / 2, 330, 1780, 320, 1, tint(SKY, .6), 50)
    q = ease_out(seg(lt, b, b + .7)); rect(img, W / 2, 300, 1720, 130, SKYBG, 30, 6)
    if q > 0: rect(img, x0 + 10 * w * q - 4, 300, 20 * w * q + 10, 96, LILAC, 14, 0)
    C.cs(img, LONG[:20], x0, 300, z); C.cs(img, LONG[20:], x0 + 20 * w, 300, z)
    if q > .5: rect(img, x0 + 31.5 * w, 302, 23 * w * (q - .5) * 2, 9, RED, 4, 0)
    if lt > a: put(img, scissors(), x0 + 20 * w, 425 + 40 * (1 - ease_out(seg(lt, a, a + .4))), .44, seg(lt, a, a + .2))
    lab(img, "First 20 Characters", x0 + 9 * w, 430, 48, pop(lt, b + .3), lt, LILAC, INK); s = 'longTitle.slice(0, 20) + "..."'; z = 76; x0 = W / 2 - len(s) * z * C.CW / 2
    code(img, s, W / 2, 620, 1560, 180, z); boxed(img, x0, 620, z, s, 15, 7, b, lt, LILAC); boxed(img, x0, 620, z, s, 25, 5, c, lt, GOLD); console(img, W / 2, 890, 1780, 290, [("JavaScript Programmi...", c + .5)], lt, 112)


def s_replace(img, lt, dur):
    v = "replace"; a, b, c, d = cue(v, dur, "ជំនួស", "ពាក្យមួយទៀត", "ពាក្យចាស់", "ពាក្យថ្មី"); heading(img, "replace()", 1, 92); panel(img, W / 2, 350, 1780, 360, 1, tint(PINK, .65), 50); q = ease_io(seg(lt, a + .2, a + .9)); k = pop(lt, a + .8)
    txt(img, "Hello", 560, 345, 130, INK); ghost(img, 1180, 350, 740, 210, lt, 40)
    if q < 1: rect(img, 1180, 350 - 120 * q, 600, 180, STEEL, 40, 8, 1 - .9 * q); txt(img, "World", 1180, 345 - 120 * q, 120, INK, 1 - q)
    rect(img, 1180, 350, 700, 190, PINK, 40, 8, k)
    if k > .5: txt(img, "JavaScript", 1180, 345, 120, WHITE, k)
    s = "text.replace(old, new)"; z = 92; x0 = W / 2 - len(s) * z * C.CW / 2; code(img, s, W / 2, 655, 1340, 180, z); boxed(img, x0, 655, z, s, 13, 3, c, lt, STEEL); boxed(img, x0, 655, z, s, 18, 3, d, lt, PINK)
    for x, n, s, t, col in ((490, "1", "Old Text", c, STEEL), (1430, "2", "New Text", d, PINK)):
        k = pop(lt, t)
        if slot(img, x, 900, 840, 240, lt, k, 46):
            panel(img, x, 900, 840, 240, k, tint(col, .5), 46)
            if k > .9: num(img, n, x - 270, 900, 150, 1, lt, NAVY, WHITE); txt(img, s, x + 90, 896, 104)


def s_repex(img, lt, dur):
    v = "repex"; a, b, c, d = cue(v, dur, "វើល", "ចាវ៉ាស្គ្រីប", "ចំណាំ", "ដំបូង"); heading(img, "Replace a Word", 1, 84); ls = ['let message = "Hello World!";', 'message.replace("World", "JavaScript");']; z = 68
    x0, ys = ed(img, W / 2, 335, 1780, 370, ls, z, 125); boxed(img, x0, ys[0], z, ls[0], 21, 5, a, lt, GOLD); boxed(img, x0, ys[1], z, ls[1], 16, 7, a, lt, GOLD); boxed(img, x0, ys[1], z, ls[1], 25, 12, b, lt, PINK)
    console(img, W / 2, 645, 1780, 210, [("Hello JavaScript!", b + .5)], lt, 104); k = pop(lt, c)
    if slot(img, W / 2, 900, 1780, 260, lt, k, 46):
        panel(img, W / 2, 900, 1780, 260, k, tint(GOLD, .5), 46)
        if k > .9:
            lab(img, "First Match Only", 405, 900, 52, pop(lt, d), lt, RED); hot = lt > d + .3
            rect(img, 1010, 900, 520, 150, PINK if hot else CARD, 34, 7); txt(img, "JavaScript" if hot else "World", 1010, 896, 82, WHITE if hot else INK); rect(img, 1500, 900, 380, 150, CARD, 34, 7); txt(img, "World", 1500, 896, 82)


def s_split(img, lt, dur):
    v = "split"; a, b, c, d = cue(v, dur, "ស្ព្លីត", "ផ្នែក", "អារេ", "បញ្ជី"); heading(img, "split()", 1, 92); q = ease_io(seg(lt, b, b + .8)); panel(img, W / 2, 315, 1780, 290, 1, tint(GOLD, .6), 50); txt(img, "String", 230, 312, 80)
    beads(img, '"A,B,C"', 1050, 315, 150, lambda i: RED if i in (2, 4) and lt > a else CARD); arrow(img, W / 2, 480, W / 2, 570, ease_out(seg(lt, b - .2, b + .3)), INK, 20)
    panel(img, W / 2, 745, 1780, 320, 1, tint(RED, .65), 50); k = pop(lt, c); lab(img, "Array", 250, 745, 60, k, lt, RED)
    txt(img, "[", 480, 725, 200, INK); txt(img, "]", 1620, 725, 200, INK)
    for i, ch in enumerate("ABC"):
        x, kk = 720 + i * 330, pop(lt, b + .3 + i * .2)
        if slot(img, x, 720, 250, 180, lt, kk, 36): rect(img, x, 720, 250, 180, (SKY, MINT, LILAC)[i], 36, 7, kk); txt(img, f'"{ch}"', x, 716, 110, INK, kk)
        txt(img, str(i), x, 852, 46, NAVY, kk)
    lab(img, "Array = A List of Values", W / 2, 985, 60, pop(lt, d), lt, NAVY)


def s_splitex(img, lt, dur):
    v = "splitex"; a, b, c, d = cue(v, dur, "សញ្ញាក្បៀស", "បួនផ្នែក", "ប្រយោគ", "ដកឃ្លា"); heading(img, "Split Text into Parts", 1, 84)
    for y, s, sep, items, t0, t1, t2, col in ((375, "Apple,Banana,Mango,Orange", ",", ("Apple", "Banana", "Mango", "Orange"), 0, a, b, RED), (820, "I love JavaScript", " ", ("I", "love", "JavaScript"), c, d, d + .6, LILAC)):
        k = pop(lt, t0) if t0 else 1
        if not slot(img, W / 2, y, 1780, 415, lt, k, 50): continue
        panel(img, W / 2, y, 1780, 415, k, tint(col, .6), 50)
        if k < .9: continue
        q = f'"{s}".split("{sep}")'; z = 64; x0 = W / 2 - len(q) * z * C.CW / 2; code(img, q, W / 2, y - 95, 1640, 140, z)
        for i, ch in enumerate(s):
            if ch == sep: boxed(img, x0, y - 95, z, q, i + 1, 1, t1, lt, GOLD)
        boxed(img, x0, y - 95, z, q, len(q) - 4, 3, t1, lt, GOLD); w = 1560 / len(items)
        for i, it in enumerate(items):
            x, kk = W / 2 + (i - (len(items) - 1) / 2) * w, pop(lt, t2 + i * .15)
            if slot(img, x, y + 90, w - 50, 150, lt, kk, 34): rect(img, x, y + 90, w - 50, 150, (SKY, MINT, GOLD, PINK)[i], 34, 7, kk); txt(img, it, x, y + 86, 76, INK, kk)


def s_trim(img, lt, dur):
    v = "trim"; a, b, c, d = cue(v, dur, "ខាងដើម", "ខាងចុង", "ទ្រីម", "លុប"); heading(img, "trim()", 1, 92); panel(img, W / 2, 400, 1780, 460, 1, tint(SKY, .65), 50); q = ease_io(seg(lt, d, d + .7)); z = 80; xs = [W / 2 + (i - 9.5) * z * 1.06 for i in range(20)]
    beads(img, MAIL, W / 2, 400, z, lambda i: (GOLD if lt > (a if i < 3 else b) else tint(GOLD, .7)) if i < 3 or i > 16 else CARD, lambda i: -110 * q if i < 3 or i > 16 else 0, k=lambda i: 1 - q if i < 3 or i > 16 else 1.0)
    for x, s, t in ((xs[1] + 50, "Extra Spaces", a), (xs[18] - 50, "Extra Spaces", b)): (lab(img, s, x, 540, 40, pop(lt, t), lt, GOLD, INK) if q <= 0 else pill(img, s, x, 540, 40, GOLD, INK, 1 - q))
    k = pop(lt, c)
    if k < 1: ghost(img, 560, 830, 880, 240, lt, 34)
    code(img, "input.trim()", 560, 830, 880, 240, 110, k); k = pop(lt, d)
    if slot(img, 1430, 830, 760, 300, lt, k, 50):
        panel(img, 1430, 830, 760, 300, k, tint(MINT, .45), 50)
        if k > .9: put(img, badge("ok", 70), 1160, 830); txt(img, "Clean Text", 1515, 826, 86)


def s_trimex(img, lt, dur):
    v = "trimex"; a, b, c = cue(v, dur, "ម្ភៃ", "ទ្រីម", "ដប់បួន"); heading(img, "Before and After", 1, 84); z = 66
    for y, s, n, t0, tn, col, cd, off in ((375, MAIL, "20", 0, a, GOLD, "input.length", 1), (820, MAIL.strip(), "14", b, c, MINT, "input.trim().length", 1)):
        k = pop(lt, t0) if t0 else 1
        if not slot(img, W / 2, y, 1780, 415, lt, k, 50): continue
        panel(img, W / 2, y, 1780, 415, k, tint(col, .6), 50)
        if k < .9: continue
        beads(img, s, 780, y - 90, z, lambda i, s=s: GOLD if s[i] == " " else CARD, idx=lambda i: pop(lt, max(tn - 1.0, t0) + i * .04), first=1, isz=.58); code(img, cd, 780, y + 110, 900, 125, 66); arrow(img, 1495, y, 1560, y, ease_out(seg(lt, tn - .2, tn)), INK, 14); num(img, n, 1695, y, 165, pop(lt, tn), lt, col)


def s_trimuser(img, lt, dur):
    v = "trimuser"; a, b, c, d = cue(v, dur, "ទ្រីម", "វាយតែ", "សូន្យ", "ទទេ"); heading(img, "Is the Username Empty?", 1, 84); ls = ['let username = "      ";', "if (username.trim().length === 0) {", '  console.log("Username is empty!");', "}"]; z = 64
    x0, ys = ed(img, W / 2, 425, 1780, 510, ls, z, 102, hot=2 if lt > d else 1 if lt > c else 0); boxed(img, x0, ys[1], z, ls[1], 12, 14, a, lt, GOLD); panel(img, 500, 870, 860, 330, 1, tint(SKY, .6), 46); txt(img, "Username", 500, 752, 58); q = ease_io(seg(lt, c - .6, c - .1))
    rect(img, 320, 880, 470, 120, WHITE, 26, 6); beads(img, "      ", 320, 880, 68, lambda i: GOLD if lt > b + i * .08 else tint(GOLD, .7), lambda i: -60 * q, k=lambda i: 1 - q)
    txt(img, "length", 680, 880, 58); num(img, "0", 850, 880, 120, pop(lt, c), lt, RED, WHITE); console(img, 1430, 870, 860, 330, [("Username is empty!", d)], lt, 78)


def s_combo(img, lt, dur):
    v = "combo"; n0, n1, a, b, c = cue(v, dur, "នាមខ្លួន", "នាមត្រកូល", "ទ្រីម", "លុប", "ធូអាប់ពើខេស"); heading(img, "Use Them Together", 1, 84); panel(img, W / 2, 250, 1780, 180, 1, tint(GOLD, .6), 44)
    s = "let cleanFirst = firstName.trim().toUpperCase();"; z = 56; x0 = W / 2 - len(s) * z * C.CW / 2; code(img, s, W / 2, 250, 1700, 130, z)
    boxed(img, x0, 250, z, s, 26, 7, a, lt, GOLD); boxed(img, x0, 250, z, s, 33, 14, c, lt, SKY)
    q = ease_io(seg(lt, b, b + .6))
    for x, n, s, t, col in ((490, "First Name", "  dara  ", n0, MINT), (1430, "Last Name", "  chan  ", n1, LILAC)):
        panel(img, x, 690, 880, 640, 1, tint(col, .55), 50); k = pop(lt, t); lab(img, n, x, 455, 60, k, lt, NAVY); z2 = 98; flip = lambda i: lt > c + .3 + i * .1   # noqa: E731
        beads(img, "".join(ch.upper() if flip(i) else ch for i, ch in enumerate(s)), x, 660, z2, lambda i, s=s, col=col: GOLD if s[i] == " " else col if flip(i) else CARD,
              lambda i, s=s: -100 * q if s[i] == " " else -24 * math.sin(math.pi * seg(lt, c + .2 + i * .1, c + .5 + i * .1)), k=lambda i, s=s: 1 - q if s[i] == " " else 1.0)
        for xx, w, t2, c2 in ((x - 255, "trim()", b, GOLD), (x + 150, "toUpperCase()", c + .2, SKY)): lab(img, w, xx, 890, 54, pop(lt, t2), lt, c2, INK)


def s_profile(img, lt, dur):
    v = "profile"; a, b, c = cue(v, dur, "ថេមផ្លេត", "ឈ្មោះពេញ", "ពិន្ទុ"); heading(img, "Show the Result", 1, 84); ls = ["let score = 95;", "console.log(`Full Name: ${cleanFirst} ${cleanLast}`);", "console.log(`Score: ${score}/100`);"]; z = 51
    x0, ys = ed(img, W / 2, 400, 1780, 460, ls, z, 112, hot=2 if lt > c else 1 if lt > a else 0); boxed(img, x0, ys[1], z, ls[1], 24, 13, b, lt, MINT); boxed(img, x0, ys[1], z, ls[1], 38, 12, b, lt, LILAC); boxed(img, x0, ys[2], z, ls[2], 20, 8, c, lt, GOLD)
    panel(img, W / 2, 850, 1780, 370, 1, WHITE, 56); put(img, face(), 260, 850, 1.15)
    for x, w, n, s, t, col in ((830, 700, "Full Name", "DARA CHAN", b + .2, MINT), (1500, 520, "Score", "95/100", c + .2, GOLD)):
        txt(img, n, x, 745, 58, NAVY, 1, "Medium"); k = pop(lt, t)
        if slot(img, x, 885, w, 170, lt, k, 36): rect(img, x, 885, w, 170, tint(col, .3), 36, 6, k); txt(img, s, x, 881, 104, INK, k)


def four(img, lt, items):
    heading(img, "What We Learned Today", 1, 84)
    for i, (s, a, t, c) in enumerate(items):
        x, y, k = 500 + i % 2 * 920, 395 + i // 2 * 420, pop(lt, t)
        if not slot(img, x, y, 880, 380, lt, k, 50): continue
        panel(img, x, y, 880, 380, k, tint(c, .4), 50)
        if k > .9:
            for j, q in enumerate(s): n = len(s); code(img, q, x, y - 65 + (j - (n - 1) / 2) * 112, 760, 105 if n > 1 else 150, 66 if n > 1 else 88, 1, 30)
            txt(img, a, x, y + 112, 62)


def s_recap(img, lt, dur):
    a, b, c, d = cue("recap", dur, "ឡេង", "ធូអាប់ពើខេស", "អ៊ីនក្លូដ", "អ៊ីនដិចអុហ្វ"); four(img, lt, ((("length",), "Counts Characters", a, GOLD), (("toUpperCase()", "toLowerCase()"), "Changes the Case", b, SKY), (("includes()",), "Is the Text There?", c, MINT), (("indexOf()",), "Finds the Position", d, LILAC)))


def s_recap2(img, lt, dur):
    a, b, c, d = cue("recap2", dur, "ស្លាយ", "រីផ្លេស", "ស្ព្លីត", "ទ្រីម"); four(img, lt, ((("slice()",), "Takes One Part", a, LILAC), (("replace()",), "Swaps a Word", b, PINK), (("split()",), "String to Array", c, RED), (("trim()",), "Removes Extra Spaces", d, GOLD)))


def s_outro(img, lt, dur):
    a, b, t = cue("outro", dur, "Number", "Math", "ជួបគ្នា")
    if lt < t:
        pill(img, "NEXT LESSON", W / 2, 150, 64, NAVY); txt(img, "Numbers & Math", W / 2, 340, 170, NAVY)
        for i, (s, c, t0) in enumerate((("7", GOLD, a), ("3.14", MINT, a + .2), ("+", SKY, b), ("×", PINK, b + .15), ("÷", LILAC, b + .3))):
            x, y, k = W / 2 + (i - 2) * 335, 740 + bob(lt, i, 12), pop(lt, t0)
            if slot(img, x, 740, 290, 290, lt, k, 60): rect(img, x, y, 290, 290, c, 60, 9, k); txt(img, s, x, y - 6, 120 if len(s) > 1 else 190, INK, k)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"length": GOLD, "case": SKY, "includes": MINT, "slice": LILAC, "replace": PINK, "split": RED, "trim": GOLD, "combo": SKY, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"today": ["ស្ទ្រីង"], "review": ["អក្សរ", "ពាក្យ", "ប្រយោគ", "បន្តក់មួយ", "បន្តក់ពីរ"], "template": ["ប៊ែកធីក", "អថេរ"], "method": ["ជាច្រើន", "មានស្រាប់", "សញ្ញាចុច"], "length": ["ចំនួន", "Property", "មិនត្រូវការ"],
        "lenex": ["មានបួន", "មានដប់", "សូន្យ"], "lenpw": ["តិចជាង", "ខ្លីពេក"], "case": ["អក្សរធំទាំងអស់", "អក្សរតូចទាំងអស់"], "caseex": ["អក្សរធំ", "អក្សរតូច", "ចំណាំ", "មិនប្ដូរ"], "login": ["យើងប្ដូរ", "អក្សរតូច", "ត្រូវគ្នា"],
        "includes": ["រកឃើញ", "រកមិនឃើញ"], "incex": ["ធ្រូ", "ផៃថុន", "false", "ចំណាំ"], "email": ["អេត", "មិនត្រឹមត្រូវ"], "indexof": ["អ៊ីនដិចអុហ្វ", "លេខរៀង", "សូន្យ"], "idxex": ["ប្រាំមួយ", "ដកមួយ"], "slice": ["ផ្នែកមួយ", "ចាប់ផ្ដើម", "បញ្ចប់"],
        "sliceex": ["ហេឡូ", "វាយក", "មិនយក"], "sliceend": ["រហូត", "វើល"], "short": ["កាត់", "ម្ភៃ", "ចុចបី"], "replace": ["ជំនួស", "ពាក្យចាស់", "ពាក្យថ្មី"], "repex": ["ចាវ៉ាស្គ្រីប", "ចំណាំ", "ដំបូង"], "split": ["ផ្នែក", "អារេ", "បញ្ជី"],
        "splitex": ["បួនផ្នែក", "ប្រយោគ", "ដកឃ្លា"], "trim": ["ខាងដើម", "ខាងចុង", "លុប"], "trimex": ["ម្ភៃ", "ដប់បួន"], "trimuser": ["សូន្យ", "ទទេ"], "combo": ["លុប", "ធូអាប់ពើខេស"], "profile": ["ឈ្មោះពេញ", "ពិន្ទុ"],
        "recap": ["ឡេង", "ធូអាប់ពើខេស", "អ៊ីនក្លូដ", "អ៊ីនដិចអុហ្វ"], "recap2": ["ស្លាយ", "រីផ្លេស", "ស្ព្លីត", "ទ្រីម"], "outro": ["Number", "Math"]}


def clicks(scene, dur): return []
