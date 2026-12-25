"""Data Types in JavaScript (JavaScript course, lesson 4, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
Every type keeps one colour: String gold, Number blue, Boolean green, Null purple, Undefined orange.
The storage box, code editor and output panel come from lesson 3 (js_variables/jsv_scenes.py).
"""
import functools, json, math, pathlib, re, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_variables")]
import jsv_scenes as V  # noqa: E402
from jsv_scenes import (B, CW, DARK, GOLD, GREEN, H, INK, J, K, KRAFT, LEAD, LILAC, MINT, NAVY, ORANGE, P, PAD, RED, SKY, STEEL, W, WHITE,  # noqa: E402,F401
                        YEL, arrow, art, badge, bob, card, caret, corner, cursor, drop, ease_io, ease_out, editor, ghost, heading,
                        logo, output, panel, person, pill, pop, put, rect, seg, table, txt, typed, vbox, window)

HOLD = {"title": .3, "review": .5, "today": .4, "kinds": .8, "five": 1.0, "string": .7, "string_code": .8, "quotes": .8, "text_or_number": 1.0,
        "number": .7, "number_code": .9, "math": 1.0, "join": 1.1, "boolean": .6, "boolean_code": .9, "decision": .7, "empty": .6, "null_box": .9,
        "undefined_box": .9, "compare": .9, "typeof": .7, "typeof_code": 1.1, "typeof_null": 1.0, "profile": 1.0, "output": 1.0, "recap": 1.3,
        "why": .6, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
SKYBG, HOT, PINK = (28, 40, 66), (58, 76, 118), (200, 60, 110)
DARA = '"Dara"'
TYPES = [("String", DARA, GOLD), ("Number", "18", SKY), ("Boolean", "true", MINT), ("Null", "null", LILAC), ("Undefined", "", ORANGE)]
COL = {n: c for n, _, c in TYPES}


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


def tint(c, k=.6): return tuple(int(v + (255 - v) * k) for v in c)


# ---------------------------------------------------------------- code: also colours true/false/null/typeof, 'text' and Khmer text
TOK = re.compile(r"""//.*|"[^"]*"?|'[^']*'?|\b\d[\d.]*\b|\w+|\s+|.""")
KW, VAL = {"let", "const", "typeof"}, {"true", "false", "null", "undefined"}


def tcol(t):
    if t.startswith("//"): return (150, 165, 195)
    if t[0] in "\"'": return GREEN
    if t in KW: return (255, 140, 190)
    if t in VAL: return (255, 170, 110)
    if t[0].isdigit(): return (255, 214, 110)
    if t in ("console", "log"): return (150, 205, 255)
    return WHITE


def src(img, s, x, y, size, k=1.0, light=False):
    """One coloured code line, left edge x. Khmer inside quotes is drawn with the Khmer font."""
    if not s or k <= .01: return
    x0 = x
    for t in TOK.findall(s):
        c = tcol(t)
        if light: c = INK if c == WHITE else (20, 140, 100) if c == GREEN else (190, 100, 0)
        if re.search("[\u1780-\u17ff]", t):
            spr = B.text(t.strip('"'), int(size * .98), c); w = spr.width - 2 * int(int(size * .98) * .3)
            for q in (0, 1): put(img, K.code_spr('"', size, c), x + q * (w + size * CW) + size * CW / 2, y)
            put(img, spr, x + size * CW + w / 2, y); x += w + 2 * size * CW; continue
        if t.strip():
            sp = K.code_spr(t, size, c); put(img, sp, x - 4 + sp.width / 2, y, k)
        x += len(t) * size * CW
    K.note(s, (x0 + x) / 2, y, x - x0, size * .9, k, "mono")


V.src = src                      # the editor of lesson 3 now uses this colouring


def cline(img, s, x, y, size, k=1.0, light=False): src(img, s, x - len(s) * size * CW / 2, y, size, k, light)


def vb(img, x, y, label="", items=(), s=1.0, k=1.0, col=KRAFT):
    """vbox with a label that shrinks when the name is long (selectedItem)."""
    if len(label) <= 8: return vbox(img, x, y, label, items, s, k, col)
    vbox(img, x, y, "", items, s, k, col)
    if k > .01: rect(img, x, y + 12 * s * k, 356 * s * k, 92 * s * k, WHITE, int(16 * s), int(5 * s)); K.code(img, label, x, y + 14 * s * k, int(330 * s / len(label) / CW), INK, k)


def head(img, n, name, k=1.0):
    """Chapter heading: number in the colour of the type + its name."""
    w = B.text(name, 92, NAVY).width; x = W / 2 + 60
    put(img, B.box(110, 110, 55, COL[name], shadow=6), x - w / 2 - 60, 118, k); txt(img, str(n), x - w / 2 - 63, 114, 62, INK, k); txt(img, name, x, 115, 92, NAVY, k)


# ---------------------------------------------------------------- pictures
def switch(img, x, y, on, s=1.0, k=1.0):
    """ON/OFF switch, 260 x 130 at s = 1; on = 0..1."""
    z = s * k
    if k <= .01: return
    c = tuple(int(a + (b - a) * on) for a, b in zip(STEEL, MINT)); panel(img, x, y, 260 * s, 130 * s, k, c, int(65 * s))
    put(img, B.box(int(96 * s), int(96 * s), int(48 * s), WHITE, shadow=0), x + (-65 + 130 * on) * z, y, k)


@functools.lru_cache(maxsize=None)
def pic(name):
    """Small pictures on a 220 x 200 board."""
    p = P(220, 200)
    if name == "cake":
        p.rr((30, 100, 190, 180), 14, (255, 190, 205)).rr((30, 88, 190, 124), 14, WHITE)
        for x in (72, 110, 148): p.line([(x, 88), (x, 56)], SKY, 9).el(x, 42, 8, 12, GOLD, 3)
    elif name == "tag":
        p.poly([(24, 100), (76, 40), (200, 40), (200, 160), (76, 160)], GOLD).el(76, 100, 13, fill=WHITE, ow=5); p.line([(120, 80), (175, 80)], INK, 8).line([(120, 118), (160, 118)], INK, 8)
    elif name == "cold":
        p.rr((90, 14, 130, 140), 20, WHITE).el(110, 156, 32, fill=SKY).rr((101, 100, 119, 150), 8, SKY, 0)
        for y in (44, 68, 92): p.line([(136, y), (156, y)], INK, 6)
    elif name == "city":
        p.rr((20, 80, 80, 184), 6, SKY).rr((140, 60, 200, 184), 6, ORANGE).rr((72, 24, 148, 184), 6, GOLD)
        for x, y in ((92, 48), (118, 48), (92, 84), (118, 84), (92, 120), (118, 120), (40, 104), (40, 140), (162, 88), (162, 124)): p.rr((x, y, x + 14, y + 20), 2, WHITE, 0)
    elif name == "bug":
        for y, e in ((74, 52), (106, 106), (138, 160)): p.line([(110, 106), (36, e)], INK, 8).line([(110, 106), (184, e)], INK, 8)
        p.line([(96, 44), (78, 16)], INK, 7).line([(124, 44), (142, 16)], INK, 7).el(110, 56, 30, 26, INK, 0).el(110, 118, 52, 62, RED)
        p.line([(110, 62), (110, 176)], INK, 6)
        for x, y in ((84, 100), (136, 100), (86, 140), (134, 140)): p.el(x, y, 9, fill=INK, ow=0)
    return p.done()


@functools.lru_cache(maxsize=None)
def lens():
    p = P(330, 330); p.line([(226, 226), (306, 306)], INK, 40).line([(228, 228), (304, 304)], ORANGE, 22).el(140, 140, 118, fill=(255, 255, 255, 60), ow=20).el(140, 140, 112, fill=None, ow=8, out=STEEL); return p.done()


def bulb(img, x, y, on, s): put(img, art("bulb") if on else J._off_bulb(), x, y, s)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 04", W / 2, 115, 50, NAVY)
    txt(img, "Data Types in JavaScript", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ប្រភេទទិន្នន័យ ក្នុង JavaScript", W / 2, 400, 64, PINK)
    for i, (n, v, c) in enumerate(TYPES):
        x = 240 + i * 360; hop = 36 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0
        vbox(img, x, 780 + bob(lt, i, 5) - hop, "", ((v, 1, 0),) if v else (), .74, 1, c); txt(img, n, x, 950, 48, NAVY)


def s_review(img, lt, dur):
    t = at("review", "ផ្ទុក", dur); heading(img, "Previous Lesson: Variables", 1)
    vbox(img, W / 2, 690, "Variable", (("Data", drop(lt, t), 0),), 1.55, B.squash(lt, t + .5, .4, .12)[1])
    for i, (s, x, y, c) in enumerate(((DARA, 330, 420, GOLD), ("18", 330, 740, SKY), ("9.99", 1590, 420, SKY), ("true", 1590, 740, MINT))):
        yy = y + bob(lt, i, 12); panel(img, x, yy, 330, 170, 1, c); K.code(img, s, x, yy, 72, INK)
    pill(img, "Variable = A Container for Data", W / 2, 975, 54, NAVY, WHITE, pop(lt, t + .3))


def s_today(img, lt, dur):
    t1, t2 = at("today", "ប្រភេទទិន្នន័យ", dur), at("today", "អាចផ្ទុក", dur); heading(img, "Today's Lesson", 1); k = pop(lt, t1 - .1)
    if k <= .01: ghost(img, W / 2, 300, 1100, 230, lt, 40)
    txt(img, "DATA TYPES", W / 2, 270, 150, (254, 16, 112), k); txt(img, "ប្រភេទទិន្នន័យ", W / 2, 415, 72, NAVY, pop(lt, t1 + .3))
    for i, (n, v, c) in enumerate((("Text", '"A"', GOLD), ("Number", "18", SKY), ("Boolean", "true", MINT))):
        t = t2 + i * .3; vbox(img, 380 + i * 580, 840 + bob(lt, i, 6), n if lt > t else "?", (("?", 1, seg(lt, t - .2, t + .15)), (v, drop(lt, t, .4), 0)), 1.1, 1, c)


def s_kinds(img, lt, dur):
    heading(img, "ទិន្នន័យមានច្រើនប្រភេទ", 1); ts = (at("kinds", "ដារ៉ា", dur) - .3, at("kinds", "ដប់ប្រាំបី", dur) - .3, at("kinds", "Login", dur) - .4); te = at("kinds", "ពិត ឬ", dur)
    for i, (n, v, q, c) in enumerate((("Text", DARA, "Name", GOLD), ("Number", "18", "Age", SKY), ("Boolean", "true / false", "Logged In?", MINT))):
        x, k = 350 + i * 610, pop(lt, ts[i])
        if k < 1: ghost(img, x, 590, 550, 760, lt, 46)
        if k <= .01: continue
        panel(img, x, 590, 550, 760, k, tint(c), 46)
        if k < .9: continue
        txt(img, q, x, 280, 56, NAVY); on = int(lt * 1.3) % 2 == 0
        if i == 0: put(img, person("happy"), x, 510, .72)
        elif i == 1: put(img, pic("cake"), x, 500 + bob(lt, 1, 5), 1.6)
        else: switch(img, x, 500, 1.0 if on else 0.0, 1.3)
        rect(img, x, 760, 480, 130, WHITE, 26, 6); cline(img, v, x, 760, 78 if i < 2 else 58, 1, True); pill(img, n, x, 892, 48, c, INK, pop(lt, (te if i == 2 else ts[i] + .5)))


def s_five(img, lt, dur):
    t1, t2 = at("five", "ជាអ្វី", dur), at("five", "មូលដ្ឋាន", dur) - .4; heading(img, "5 Basic Data Types", 1)
    vals = ((DARA, "String"), ("18", "Number"), ("true", "Boolean")); n = min(2, int(lt / 1.7)); v, ty = vals[n]; q = lt - n * 1.7
    vbox(img, 720, 510, "Variable", ((v, seg(q, 0, .45) if n else 1, 0),), 1.05, 1); arrow(img, 1000, 480, 1130, 480, 1)
    panel(img, 1380, 480, 440, 170, 1, WHITE, 34); show = q > .55 or lt > t1; txt(img, ty if show else "?", 1380, 480, 76, NAVY)
    for i, (s, v, c) in enumerate(TYPES):
        x, k = 240 + i * 360, pop(lt, t2 + i * .28)
        if k < 1: ghost(img, x, 850, 330, 260, lt, 36)
        if k > .01: panel(img, x, 850, 330, 260, k, c, 36); txt(img, str(i + 1), x, 850 - 50 * k, 62, WHITE, k); txt(img, s, x, 850 + 45 * k, 54, INK, k)


def s_string(img, lt, dur):
    t = [at("string", w, dur) for w in ("អក្សរ", "ពាក្យ", "ប្រយោគ", "ស្ថិតនៅ")]; head(img, 1, "String"); panel(img, W / 2, 420, 1240, 330, 1, SKYBG, 44); s0 = 190; x0 = W / 2 - 7 * s0 * CW / 2
    glow = 1 + .12 * abs(math.sin((lt - t[3]) * 5)) if lt > t[3] else 1
    for i in (0, 6): put(img, K.code_spr('"', s0, (255, 214, 110) if lt > t[3] else GREEN), x0 + (i + .5) * s0 * CW, 430, glow)
    for i, c in enumerate("Hello"):
        q = ease_out(seg(lt, .5 + i * .22, 1.0 + i * .22)); xx = x0 + (i + 1.5) * s0 * CW
        if q > 0: put(img, K.code_spr(c, s0, GREEN), xx, 430 - 220 * (1 - q), 1, q)
    if lt > 2: K.note('"Hello"', W / 2, 420, 7 * s0 * CW, 170, 1, "mono")
    for i, (a, b) in enumerate((("Text", '"A"'), ("Words", '"Hello"'), ("Sentences", '"I am Dara."'))):
        x, k = 350 + i * 610, pop(lt, t[i] - .1)
        if k < 1: ghost(img, x, 820, 550, 300, lt, 40)
        if k > .01: panel(img, x, 820, 550, 300, k, tint(GOLD, .45), 40); txt(img, a, x, 820 - 65 * k, 58, NAVY, k); cline(img, b, x, 875, 58, k, True) if k > .9 else None


def code_rows(img, lt, ts, lines, size, w=1100, ys=(370, 630, 890), title="lesson.js"):
    """Code window with far-apart lines that are typed at ts; the lit line = the last started one."""
    x = 90 + w / 2; h = ys[-1] - ys[0] + 270; window(img, x, (ys[0] + ys[-1]) / 2 - 10, w, h, 1, title); hot = sum(lt > t for t in ts) - 1
    if hot >= 0: rect(img, x, ys[hot], w - 40, 130, HOT, 16, 0)
    for i, l in enumerate(lines):
        s = typed(l, lt, ts[i], ts[i] + .6); txt(img, str(i + 1), 160, ys[i], 44, STEEL)
        if re.search("[\u1780-\u17ff]", s): s = l                      # Khmer comes in one piece, never half a cluster
        src(img, s, 215, ys[i], size)
        if s and len(s) < len(l): caret(img, s, 215, ys[i], size, 0)
        arrow(img, x + w / 2 + 25, ys[i], x + w / 2 + 135, ys[i], ease_out(seg(lt, ts[i] + .5, ts[i] + .8)))


def s_string_code(img, lt, dur):
    heading(img, "String Examples", 1); ts = [max(.1, at("string_code", w, dur) - .2) for w in ("ឈ្មោះមនុស្ស", "ឈ្មោះទីក្រុង", "អក្សរខ្មែរ")]
    code_rows(img, lt, ts, ('let name = "Dara";', 'let city = "Phnom Penh";', 'let greeting = "សួស្ដី!";'), 64)
    for i, y in enumerate((370, 630, 890)):
        k = pop(lt, ts[i] + .65)
        if k < 1: ghost(img, 1590, y, 420, 220, lt, 34)
        if k <= .01: continue
        panel(img, 1590, y, 420, 220, k, (tint(GOLD), tint(SKY), tint(MINT))[i], 34)
        if i == 0: put(img, person("happy"), 1590, y + 2, .42 * k)
        elif i == 1: put(img, pic("city"), 1590, y, .95 * k)
        else: txt(img, "សួស្ដី!", 1590, y, 84, NAVY, k)


def s_quotes(img, lt, dur):
    t = (.1, at("quotes", "ឬសញ្ញា", dur), at("quotes", "ចាត់ទុក", dur)); heading(img, "Quotation Marks", 1)
    for i, (a, b, c) in enumerate((("Double Quotes", '"Hello"', GOLD), ("Single Quotes", "'Hello'", ORANGE))):
        x, k = 490 + i * 940, pop(lt, t[i])
        if k < 1: ghost(img, x, 420, 820, 440, lt, 46)
        if k > .01: panel(img, x, 420, 820, 440, k, tint(c, .5), 46)
        if k > .9: txt(img, a, x, 280, 62, NAVY); rect(img, x, 470, 660, 210, SKYBG, 34, 6); cline(img, b, x, 470, 130)
        arrow(img, x, 670, W / 2 + (-190 if i == 0 else 190), 800, ease_out(seg(lt, t[2], t[2] + .4)))
    k = pop(lt, t[2] + .3)
    if k < 1: ghost(img, W / 2, 900, 620, 190, lt, 60)
    if k > .01: panel(img, W / 2, 900, 620, 190, k, GOLD, 60); txt(img, "String", W / 2, 896, 100, INK, k)


def s_text_or_number(img, lt, dur):
    t1, t2, t3 = at("text_or_number", "ដែលមាន", dur), at("text_or_number", "ដែលគ្មាន", dur), at("text_or_number", "លក្ខណៈពីរ", dur); heading(img, "String or Number?", 1)
    for i, (s, v, n, t, title) in enumerate((('let age = "18";', '"18"', "String", t1, "a.js"), ("let age = 18;", "18", "Number", t2, "b.js"))):
        x = 490 + i * 940; window(img, x, 340, 820, 280, 1, title); src(img, s if lt > (.2 if i == 0 else t1 + 1) else "", x - 350, 370, 76)
        k = pop(lt, t); ks = at("text_or_number", "គឺជា ស្ទ្រីង", dur) if i == 0 else at("text_or_number", "គឺជាលេខ", dur)
        if k < 1: ghost(img, x, 680, 480, 260, lt, 40)
        if k > .01: panel(img, x, 680, 480, 260, k, WHITE, 40); cline(img, v, x, 680, 150, k, True)
        pill(img, n, x, 920, 66, COL[n], INK, pop(lt, ks))
        if pop(lt, ks) <= .01: ghost(img, x, 920, 340, 130, lt, 60)
    k = pop(lt, t3)
    if k > .01: put(img, B.box(190, 190, 95, RED), W / 2, 680, k * (1 + .05 * math.sin(lt * 6))); K.code(img, "≠", W / 2, 676, 130, WHITE, k)


def s_number(img, lt, dur):
    ts = [at("number", w, dur) - .1 for w in ("ចំនួនគត់", "ចំនួនទសភាគ", "លេខអវិជ្ជមាន")]; head(img, 2, "Number"); y = 780; d = ImageDraw.Draw(img); fx = lambda v: W / 2 + 160 * (v - 2.5)  # noqa: E731
    e = ease_out(seg(lt, 0, .5)); a, b = fx(2.5) - 880 * e, fx(2.5) + 880 * e; d.line((a, y, b, y), fill=INK + (255,), width=14)
    for v in range(-2, 8):
        if a < fx(v) < b: d.line((fx(v), y - 26, fx(v), y + 26), fill=INK + (255,), width=9); K.code(img, str(v), fx(v), y + 80, 56, NAVY if v >= 0 else (200, 60, 60))
    for i, (v, s, n, c, yy) in enumerate(((6, "6", "Integer", SKY, 470), (2.5, "2.5", "Decimal", MINT, 470), (-1, "-1", "Negative", ORANGE, 470))):
        k = pop(lt, ts[i]); x = fx(v)
        if k <= .01: ghost(img, x, yy, 400, 250, lt, 40); continue
        d.line((x, yy + 125 * k, x, y - 30), fill=INK + (255,), width=9); panel(img, x, yy, 400, 250, k, c, 40)
        K.code(img, s, x, yy - 45 * k, 110, WHITE, k); txt(img, n, x, yy + 65 * k, 56, INK, k); put(img, B.box(52, 52, 26, c, shadow=0), x, y, k)


def s_number_code(img, lt, dur):
    heading(img, "Number Examples", 1); ts = [max(.1, at("number_code", w, dur) - .2) for w in ("អាយុ", "តម្លៃ", "សីតុណ្ហភាព")]
    code_rows(img, lt, ts, ("let age = 18;", "let price = 9.99;", "let temperature = -5;"), 68)
    for i, (y, a, n, c) in enumerate(((370, "cake", "Integer", SKY), (630, "tag", "Decimal", MINT), (890, "cold", "Negative", ORANGE))):
        k = pop(lt, ts[i] + .65)
        if k < 1: ghost(img, 1595, y, 500, 220, lt, 34)
        if k <= .01: continue
        panel(img, 1595, y, 500, 220, k, tint(c), 34); put(img, pic(a), 1595 - 140 * k, y, .85 * k); txt(img, n, 1595 + 95 * k, y, 54, INK, k)


def s_math(img, lt, dur):
    heading(img, "Number = Can Calculate", 1); window(img, W / 2, 300, 1180, 230, 1, "lesson.js"); src(img, "let x = 10;", 430, 325, 78); src(img, "let y = 3;", 1000, 325, 78)
    for i, (w, s, r, c) in enumerate((("បូក", "x + y", "13", SKY), ("ដក", "x - y", "7", MINT), ("គុណ", "x * y", "30", GOLD), ("ចែក", "x / y", "3.33", LILAC))):
        x, y, t = 490 + i % 2 * 940, 590 + i // 2 * 280, at("math", w, dur) - .1; k = pop(lt, t)
        if k < 1: ghost(img, x, y, 860, 240, lt, 40)
        if k <= .01: continue
        panel(img, x, y, 860, 240, k, tint(c, .4), 40)
        if k > .9: K.code(img, s, x - 235, y, 92, INK); K.code(img, "≈" if i == 3 else "=", x - 5, y, 92, INK); K.code(img, r, x + 225, y, 104, NAVY, pop(lt, t + .3))


def s_join(img, lt, dur):
    t0, t1, t2, t3, t4 = (at("join", w, dur) for w in ("ស្ទ្រីង", "លេខប្រាំ", "លទ្ធផល", "ភ្ជាប់", "មួយ សូន្យ")); heading(img, "String + Number", 1)
    editor(img, 600, 420, 1020, 480, [typed('let a = "10";', lt, 0, .5), typed("let b = 5;", lt, t1 - .4, t1 + .1), typed("console.log(a + b);", lt, t2 - .5, t2 + .3)], 66, 118, 2 if lt > t2 - .5 else 1 if lt > t1 - .4 else 0)
    output(img, 600, 850, 1020, 280, "105" if lt > t4 else "", 1); q = ease_io(seg(lt, t3, t3 + .6)); y = 400
    k1, k2 = pop(lt, t0 - .1), pop(lt, t1 - .1); xa, xb = 1350 + 55 * q, 1690 - 55 * q
    if k1 <= .01: ghost(img, 1350, y, 270, 230, lt, 36)
    if k2 <= .01: ghost(img, 1690, y, 190, 230, lt, 36)
    if lt < t4:
        for x, w, s, n, c, k in ((xa, 270, '"10"', "String", GOLD, k1), (xb, 190, "5", "Number", SKY, k2)):
            if k > .01: panel(img, x, y, w, 230, k, c, 36); K.code(img, s, x, y - 25 * k, 88, INK, k); txt(img, n, x, y + 70 * k, 40, NAVY, k)
        if q == 0: txt(img, "+", 1540, y, 96, NAVY, k2)
    else: k = pop(lt, t4); panel(img, 1520, y, 440, 230, k, GOLD, 36); K.code(img, '"105"', 1520, y - 25 * k, 104, INK, k); txt(img, "String", 1520, y + 70 * k, 44, NAVY, k)
    k = pop(lt, t2 + .3)
    if k <= .01: ghost(img, 1520, 780, 560, 250, lt, 40)
    else: panel(img, 1520, 780, 560, 250, k, (255, 226, 226), 40); K.code(img, "15", 1450, 780, 130, (200, 40, 50), k); put(img, badge("no", 60), 1650, 780, k)


def s_boolean(img, lt, dur):
    t1, t2, t3, t4 = (at("boolean", w, dur) for w in ("true", "false", "បើក", "បិទ")); head(img, 3, "Boolean")
    on = 1 - ease_io(seg(lt, t2 - .1, t2 + .1)) if lt > t1 else 0.0
    if lt <= t2: on = ease_io(seg(lt, t1 - .1, t1 + .1))
    elif lt > t4: on = 1 - ease_io(seg(lt, t4 - .1, t4 + .1))
    elif lt > t3 - .1: on = ease_io(seg(lt, t3 - .1, t3 + .1))
    if on > .5: put(img, B.starburst(270, 18, YEL), W / 2, 440, 1, rot=lt * 8)
    bulb(img, W / 2, 440, on > .5, 1.8); switch(img, W / 2, 830, on, 1.5)
    for x, s, n, c, t, lit in ((370, "true", "ON", MINT, t1, on > .5), (1550, "false", "OFF", RED, t2, on <= .5)):
        k = pop(lt, t - .1)
        if k <= .01: ghost(img, x, 600, 520, 380, lt, 46); continue
        panel(img, x, 600, 520, 380, k, c if lit else tint(c, .72), 46); K.code(img, s, x, 600 - 45 * k, 130, INK, k); txt(img, n, x, 600 + 100 * k, 62, NAVY, k)


def s_boolean_code(img, lt, dur):
    heading(img, "Boolean Examples", 1); ts = [max(.1, at("boolean_code", w, dur) - .2) for w in ("អ្នកប្រើ", "ហ្គេម")]; ys = (400, 800)
    code_rows(img, lt, ts, ("let isLoggedIn = true;", "let isGameOver = false;"), 66, ys=ys)
    for i, (q, ok, tv) in enumerate((("User Logged In?", 1, at("boolean_code", "true", dur)), ("Game Over?", 0, at("boolean_code", "false", dur)))):
        k, y = pop(lt, ts[i] + .6), ys[i]
        if k < 1: ghost(img, 1595, y, 500, 320, lt, 40)
        if k <= .01: continue
        panel(img, 1595, y, 500, 320, k, tint(MINT if ok else RED), 40); txt(img, q, 1595, y - 85 * k, 52, NAVY, k); switch(img, 1595, y + 50, ease_io(seg(lt, tv, tv + .2)) if ok else 0.0, .95, k)
        put(img, badge("ok" if ok else "no", 46), 1825, y - 155, pop(lt, tv + .1))


def s_decision(img, lt, dur):
    t0, t1, t2 = at("decision", "សម្រេចចិត្ត", dur), at("decision", "បើ true", dur), at("decision", "បើ false", dur); heading(img, "Boolean = Making a Decision", 1); p = P(640, 300)
    p.poly([(320, 12), (628, 150), (320, 288), (12, 150)], tint(MINT, .35), 7); put(img, p.done(), W / 2, 360, B.squash(lt, t0, .5, .14)[1]); txt(img, "true or false?", W / 2, 360, 58, INK)
    for i, (s, a, c, t, x) in enumerate((("true", "Action A", MINT, t1, 480), ("false", "Action B", RED, t2, 1440))):
        g = 1 if i == 0 else -1; arrow(img, W / 2 - 240 * g, 440, x + 60 * g, 555, ease_out(seg(lt, t, t + .4)), INK, 14); k = pop(lt, t + .25)
        if k < 1: ghost(img, x, 800, 700, 420, lt, 46)
        if k <= .01: continue
        panel(img, x, 800, 700, 420, k, tint(c, .5), 46); K.code(img, s, x, 800 - 110 * k, 100, INK, k); pill(img, a, x, 880, 72, c, INK, pop(lt, t + .7))


VARS = {"Null": "selectedItem", "Undefined": "userName"}       # the label on a box is always the variable name


def s_empty(img, lt, dur):
    t1, t2, t3, t4 = (at("empty", w, dur) for w in ("null", "undefined", "គ្មានតម្លៃ", "អត្ថន័យ")); heading(img, "Null / Undefined", 1, 84)
    for i, (n, x, t) in enumerate((("Null", 490, t1), ("Undefined", 1430, t2))):
        k = pop(lt, t - .1); panel(img, x, 600, 820, 740, 1, tint(COL[n], .62), 50)
        if k <= .01: ghost(img, x, 330, 560, 130, lt, 34); vbox(img, x, 690, "?", (), 1.3, 1, COL[n]); continue
        put(img, B.box(110, 110, 55, COL[n], shadow=6), x - 250, 335, k); txt(img, str(4 + i), x - 253, 331, 62, INK, k); txt(img, n, x + 50, 332, 86, NAVY, k)
        vb(img, x, 690, VARS[n], (), 1.3, B.squash(lt, t, .4, .12)[1], COL[n])
    k = pop(lt, t3)
    for x in (490, 1430): pill(img, "No Value", x, 912, 46, WHITE, INK, k)
    k = pop(lt, t4)
    if k > .01: put(img, B.box(170, 170, 85, YEL), W / 2, 600, k); K.code(img, "≠", W / 2, 596, 110, INK, k)


def s_null_box(img, lt, dur):
    t0, t1, t2 = at("null_box", "ចេតនា", dur), at("null_box", "អ្នកទិញ", dur), at("null_box", "យើងដាក់", dur); heading(img, "null", 1, 92)
    window(img, 600, 300, 1020, 220, 1, "shop.js"); src(img, typed("let selectedItem = null;", lt, t2 - .5, t2 + .3) if lt > t2 + .1 else typed("let selectedItem", lt, 0, .5), 135, 328, 64)
    panel(img, 600, 690, 1020, 440, 1, WHITE, 40); txt(img, "Shop", 600, 530, 52, NAVY)
    for i, a in enumerate(("phone", "watch", "laptop")):
        x = 285 + i * 315; hov = lt > t1 and int((lt - t1) / .7) % 3 == i; rect(img, x, 730, 280, 280, tint((SKY, GOLD, MINT)[i], .55), 28, 5); put(img, art(a), x, 730, 1.0 + .06 * hov)
    cursor(img, lt, [(t1 - .3, 1000, 940), (t1 + .5, 320, 800), (t1 + 1.2, 640, 800), (t1 + 1.9, 950, 800), (t1 + 2.6, 1080, 935)])
    vb(img, 1530, 720, "selectedItem", (("null", drop(lt, t2), 0),), 1.3, 1, LILAC); pill(img, "null = Intentionally Empty", W / 2, 990, 54, NAVY, WHITE, pop(lt, t0 + .2))


def s_undefined_box(img, lt, dur):
    t1, t2, t3 = at("undefined_box", "បង្កើត", dur), at("undefined_box", "ប៉ុន្តែ", dur), at("undefined_box", "ដាក់តម្លៃ", dur); heading(img, "undefined", 1, 92)
    editor(img, 620, 390, 1040, 400, [typed("let userName;", lt, .1, .8), typed("console.log(userName);", lt, t2 - .5, t2 + .3)], 66, 130, 1 if lt > t2 - .5 else 0)
    output(img, 620, 750, 1040, 260, "undefined" if lt > t3 else "", 1); k = pop(lt, t1)
    if k < .6: ghost(img, 1530, 640, 560, 420, lt, 40)
    vbox(img, 1530, 700, "userName", (), 1.35, k, ORANGE); put(img, badge("q", 56), 1530, 440 + bob(lt, 0, 10), pop(lt, t2)); pill(img, "undefined = No Value Yet", W / 2, 975, 54, NAVY, WHITE, pop(lt, t3 + .3))


def s_compare(img, lt, dur):
    ts = at("compare", "null", dur) - .1, at("compare", "undefined", dur) - .1; te = at("compare", "ចេតនា", dur), at("compare", "មិនទាន់", dur); heading(img, "null vs undefined", 1, 84)
    for i, (n, x, s) in enumerate((("Null", 490, "Intentionally Empty"), ("Undefined", 1430, "No Value Yet"))):
        lit = lt > ts[i]; panel(img, x, 610, 820, 760, 1, tint(COL[n], .45 if lit else .75), 50)
        txt(img, n.lower(), x, 300, 76, INK); vb(img, x, 670, VARS[n], (("null", drop(lt, te[0] - .1), 0),) if i == 0 else (), 1.2, B.squash(lt, ts[i], .4, .12)[1], COL[n])
        if i == 1: put(img, badge("q", 50), x, 460 + bob(lt, 1, 8), pop(lt, te[1]))
        k = pop(lt, te[i] + .1)
        if k <= .01: ghost(img, x, 915, 640, 120, lt, 50)
        pill(img, s, x, 915, 54, NAVY, WHITE, k)
    put(img, B.box(150, 150, 75, YEL), W / 2, 610); txt(img, "vs", W / 2, 606, 64, INK)


def s_typeof(img, lt, dur):
    t1, t2 = at("typeof", "ប្រភេទអ្វី", dur), at("typeof", "typeof", dur); heading(img, "Which Data Type?", 1)
    vbox(img, 560, 760, "name", ((DARA, 1, 0),), 1.5); q = ease_io(seg(lt, .3, 1.3)); mx, my = 1000 - 390 * q, 900 - 385 * q
    put(img, lens(), mx + 18 * math.sin(lt * 1.6), my + 10 * math.cos(lt * 1.9), 1.15); put(img, badge("q", 60), 880, 420 + bob(lt, 1, 10), pop(lt, t1) if lt < t2 else 0)
    k = pop(lt, t2 - .1)
    if k <= .01: ghost(img, 1400, 480, 820, 260, lt, 44); ghost(img, 1400, 830, 520, 220, lt, 44)
    else:
        panel(img, 1400, 480, 820, 260, k, SKYBG, 44)
        if k > .9: cline(img, "typeof name", 1400, 480, 108)
        arrow(img, 1400, 625, 1400, 715, ease_out(seg(lt, t2 + .2, t2 + .5))); k = pop(lt, t2 + .4); panel(img, 1400, 830, 520, 200, k, GOLD, 44); K.code(img, '"string"', 1400, 830, 92, INK, k)


def s_typeof_code(img, lt, dur):
    heading(img, "typeof", 1, 92); ts = [at("typeof_code", w, dur) - .2 for w in ("ឈ្មោះ", "អាយុ", "ជាសិស្ស", "ហើយ អថេរ")]
    for i, (a, b, r, n) in enumerate((('let name = "Dara";', "typeof name", '"string"', "String"), ("let age = 18;", "typeof age", '"number"', "Number"),
                                      ("let isStudent = true;", "typeof isStudent", '"boolean"', "Boolean"), ("let job;", "typeof job", '"undefined"', "Undefined"))):
        y, k = 300 + i * 210, pop(lt, ts[i])
        if k < 1: ghost(img, W / 2, y, 1780, 180, lt, 36)
        if k <= .01: continue
        panel(img, W / 2, y, 1780, 180, k, tint(COL[n], .5), 36)
        if k < .9: continue
        rect(img, 700, y, 1220, 130, SKYBG, 24, 5); src(img, a, 125, y, 44); src(img, b, 760, y, 50 if len(b) < 14 else 46)
        arrow(img, 1325, y, 1400, y, ease_out(seg(lt, ts[i] + .3, ts[i] + .5)), INK, 10); K.code(img, r, 1635, y, 56, INK, pop(lt, ts[i] + .5))


def s_typeof_null(img, lt, dur):
    t1, t2, t3, t4 = (at("typeof_null", w, dur) for w in ("typeof", "object", "មិនមែន", "កំហុសចាស់")); heading(img, "A Special Case", 1)
    k = pop(lt, t1 - .2)
    if k <= .01: ghost(img, 520, 440, 860, 300, lt, 44)
    panel(img, 520, 440, 860, 300, k, SKYBG, 44)
    if k > .9: cline(img, "typeof null", 520, 440, 104)
    arrow(img, 985, 440, 1120, 440, ease_out(seg(lt, t2 - .4, t2 - .1)), INK, 14); k = pop(lt, t2 - .1)
    if k <= .01: ghost(img, 1470, 440, 640, 300, lt, 44)
    panel(img, 1470, 440, 640, 300, k, LILAC, 44); K.code(img, '"object"', 1470, 440, 112, INK, k); k = pop(lt, t3)
    if k > .01: panel(img, 1470, 760, 420, 180, k, (255, 226, 226), 36); K.code(img, '"null"', 1440, 760, 78, (200, 40, 50), k); put(img, badge("no", 44), 1680, 680, k)
    else: ghost(img, 1470, 760, 420, 180, lt, 36)
    k = pop(lt, t4)
    if k <= .01: ghost(img, 520, 810, 860, 330, lt, 44); return
    panel(img, 520, 810, 860, 330, k, tint(GOLD, .45), 44); put(img, pic("bug"), 270, 810, 1.15 * k, rot=6 * math.sin(lt * 7)); txt(img, "An old", 520 + 130 * k, 810 - 45 * k, 62, NAVY, k); txt(img, "JavaScript bug", 520 + 130 * k, 810 + 45 * k, 62, NAVY, k)


PROFILE = [('let userName = "Sophea";', "សុភា", "Name", "Sophea", GOLD), ("let userAge = 20;", "ម្ភៃ", "Age", "20", SKY), ("let isLoggedIn = true;", "Login", "Logged In", "true", MINT),
           ("let selectedProduct = null;", "មិនទាន់ជ្រើសរើស", "Product", "null", LILAC), ("let shippingAddress;", "ហើយអាសយដ្ឋាន", "Address", "undefined", ORANGE)]


def s_profile(img, lt, dur):
    heading(img, "User Profile", 1); ts = [at("profile", c[1], dur) - .3 for c in PROFILE]; tt = [.4] + ts[1:]; hot = sum(lt > t for t in tt) - 1
    editor(img, 560, 610, 960, 800, [typed(c[0], lt, t, t + .5) for c, t in zip(PROFILE, tt)], 50, 134, hot if hot >= 0 else None, title="user.js")
    panel(img, 1480, 610, 740, 800, 1, WHITE, 46); put(img, person("happy", LILAC), 1480, 312, .42)
    for i, (_, _, n, v, c) in enumerate(PROFILE):
        y = 488 + i * 112; rect(img, 1480, y, 660, 96, tint(c, .6), 22, 5); txt(img, n, 1300, y, 42, NAVY, 1, "SemiBold"); K.code(img, v, 1625, y, 48, INK, pop(lt, ts[i] + .45))


def s_output(img, lt, dur):
    t = at("output", "console log", dur); t2 = at("output", "បង្ហាញ", dur); heading(img, "Show the Values", 1); names = ("userName", "userAge", "isLoggedIn", "selectedProduct", "shippingAddress")
    st = (dur - PAD - HOLD["output"] - t2) / 5.2; ts = [t2 + i * st for i in range(5)]; hot = sum(lt > x for x in ts) - 1
    editor(img, 610, 610, 1060, 800, [typed(f"console.log({n});", lt, t - .3 + i * .15, t + .2 + i * .15) for i, n in enumerate(names)], 50, 134, hot if hot >= 0 else None, title="user.js")
    panel(img, 1510, 610, 660, 800, 1, DARK, 34); txt(img, "Output", 1300, 262, 40, (150, 165, 200), 1, "Medium")
    for i, c in enumerate(PROFILE):
        y = 340 + i * 134; k = pop(lt, ts[i] + .1); arrow(img, 1092, y, 1172, y, ease_out(seg(lt, ts[i] - .05, ts[i] + .15)) if i == hot else 0, GOLD, 10); K.code(img, c[3], 1510, y, 74, tint(c[4], .3), k)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); cues = ("ស្ទ្រីង", "Number", "ប៊ូលៀន", "null", "undefined")
    for i, (n, v, m) in enumerate((("String", DARA, "Text"), ("Number", "18", "Integer, Decimal"), ("Boolean", "true / false", "ពិត ឬ មិនពិត"), ("Null", "null", "Intentionally Empty"), ("Undefined", "undefined", "No Value Yet"))):
        t = at("recap", cues[i], dur) - .15; y, k = 260 + i * 168, pop(lt, t)
        if k < 1: ghost(img, W / 2, y, 1700, 146, lt, 34)
        if k <= .01: continue
        panel(img, W / 2, y, 1700, 146, k, tint(COL[n], .4), 34)
        if k < .9: continue
        txt(img, n, 340, y, 64, INK); rect(img, 830, y, 520, 104, WHITE, 22, 5); cline(img, v, 830, y, 56, 1, True); txt(img, m, 1420, y, 52, NAVY); put(img, badge("ok", 36), 1790, y - 60, pop(lt, t + .4))


def s_why(img, lt, dur):
    t1, t2 = at("why", "ត្រឹមត្រូវ", dur), at("why", "រកកំហុស", dur); heading(img, "Know Your Data Types = Fewer Bugs", 1, 68)
    put(img, B.starburst(320, 18, YEL), W / 2, 640, 1 + .02 * math.sin(lt * 3), rot=lt * 5); put(img, person("happy"), W / 2, 610 + bob(lt, 0, 5), 1.2); table(img); put(img, art("laptop"), W / 2, 830, 1.7)
    panel(img, 350, 520, 540, 330, 1, SKYBG, 34); src(img, "let age = 18;", 125, 465, 50); src(img, "typeof age;", 125, 565, 50)
    k = pop(lt, t1 - .1); panel(img, 1570, 520, 540, 330, k, DARK, 34)
    if k <= .01: ghost(img, 1570, 520, 540, 330, lt)
    if k > .7: txt(img, "Result", 1570, 430, 36, (150, 165, 200), 1, "Medium"); K.code(img, '"number"', 1570, 540, 86, GREEN); put(img, badge("ok", 56), 1815, 370, pop(lt, t1 + .3))
    q = seg(lt, t2 + .2, t2 + 1.4); put(img, pic("bug"), 350 - 560 * ease_io(q), 800, .9, rot=8 * math.sin(lt * 9)); K_ = pop(lt, t2 + .9)
    if K_ > .01 and q > .5: put(img, badge("ok", 60), 350, 800, K_)
    for j, x in enumerate((480, 1440)): B.confetti(img, lt, t2 + .8 + j * .2, x, 300, 18, .8, 4 + j)


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "Comment", dur), at("outro", "សរសេរ", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Comments in JavaScript", W / 2, 260, 112, NAVY)
        editor(img, W / 2, 680, 1300, 520, [typed("// This is a comment", lt, t1, t1 + 1.1), typed('let name = "Dara";', lt, t2, t2 + .8)], 84, 160, 1 if lt > t2 else 0)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"kinds": NAVY, "string": GOLD, "number": SKY, "boolean": MINT, "empty": LILAC, "typeof": ORANGE, "profile": GOLD, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["ផ្ទុក"], "today": ["ប្រភេទទិន្នន័យ"], "kinds": ["ដារ៉ា", "ដប់ប្រាំបី", "Login"], "five": ["មូលដ្ឋាន"], "string": ["អក្សរ", "ពាក្យ", "ប្រយោគ"],
        "string_code": ["ឈ្មោះទីក្រុង", "អក្សរខ្មែរ"], "quotes": ["ឬសញ្ញា", "ចាត់ទុក"], "text_or_number": ["ដែលមាន", "ដែលគ្មាន", "លក្ខណៈពីរ"],
        "number": ["ចំនួនគត់", "ចំនួនទសភាគ", "លេខអវិជ្ជមាន"], "number_code": ["តម្លៃ", "សីតុណ្ហភាព"], "math": ["បូក", "ដក", "គុណ", "ចែក"],
        "join": ["លេខប្រាំ", "ភ្ជាប់", "មួយ សូន្យ"], "boolean": ["true", "false"], "boolean_code": ["true", "false"], "decision": ["បើ true", "បើ false"],
        "empty": ["null", "undefined", "អត្ថន័យ"], "null_box": ["យើងដាក់"], "undefined_box": ["បង្កើត", "ដាក់តម្លៃ"], "compare": ["ចេតនា", "មិនទាន់"], "typeof": ["typeof"],
        "typeof_code": ["ឈ្មោះ", "អាយុ", "ជាសិស្ស", "ហើយ អថេរ"], "typeof_null": ["object", "កំហុសចាស់"], "profile": [c[1] for c in PROFILE],
        "recap": ["ស្ទ្រីង", "Number", "ប៊ូលៀន", "null", "undefined"], "why": ["ត្រឹមត្រូវ"]}


def clicks(scene, dur):
    """Seconds into the scene of every mouse click on screen (the renderer adds a soft click sound)."""
    if scene != "boolean": return []
    return [at("boolean", w, dur) for w in ("បើក", "បិទ")]
