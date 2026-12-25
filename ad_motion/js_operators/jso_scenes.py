"""Operators in JavaScript, part 1 (JavaScript course, lesson 6, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
Every operator keeps one colour: + blue, - green, * gold, / purple, % orange. Code editor and helpers: lesson 5 (js_comments/jsc_scenes.py).
"""
import functools, json, math, pathlib, re, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_comments")]
import jsc_scenes as C  # noqa: E402
from jsc_scenes import (B, CW, DARK, GOLD, GREEN, GREY, H, INK, K, LEAD, LILAC, MINT, NAVY, NOTE, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                        W, WHITE, YEL, arrow, badge, bob, corner, drop, ease_io, ease_out, ed, ghost, heading, line, logo, num_head, output, panel,
                        person, pill, pop, put, rect, seg, slot, sticky, tint, txt, ty, vbox)

HOLD = {"title": .4, "review": .7, "today": .8, "what": .8, "parts": 1.0, "arith": .8, "symbols": 1.0, "vars": .7, "results": 1.1, "remainder": .7, "candy": 1.2,
        "even": 1.0, "short": 1.0, "same": 1.0, "others": 1.0, "trace": 1.1, "plusplus": .9, "count": 1.0, "join": .9, "fullname": 1.1, "template": 1.2, "fill": 1.3,
        "recap": 1.3, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
OPS = [("+", "Add", SKY), ("-", "Subtract", MINT), ("*", "Multiply", GOLD), ("/", "Divide", LILAC), ("%", "Remainder", ORANGE)]
OPC = (255, 160, 90)


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- code colours: operators orange, ${name} inside `text`
TOK = re.compile(r'"[^"]*"?|[+\-*/%]=|\+\+|--|[+\-*/%]|\$\{\w*\}?|\b\d[\d.]*\b|\w+|\s+|.')


def parts(s, com):
    if com: return [(s, GREY)]
    m = re.search(r"//|/\*", s); a = m.start() if m else len(s); out, tick = [], False
    for t in TOK.findall(s[:a]):
        if t == "`": tick = not tick; out.append((t, NOTE)); continue
        if t.startswith("${"): c = (150, 205, 255)
        elif tick: c = GREEN
        elif t[0] in "+-*/%": c = OPC
        else: c = C.T.tcol(t)
        out.append((t, c))
    return out + ([(s[a:], GREY)] if m else [])


C.parts = parts                  # the editor of lesson 5 now uses this colouring


# ---------------------------------------------------------------- pictures
def opc(img, x, y, w, h, s, name, col, k=1.0, size=170, sub=54):
    """Operator card: dark window with the symbol, its name below."""
    if k <= .01: return
    panel(img, x, y, w, h, k, tint(col, .35), 44); rect(img, x, y - 45 * k, (w - 60) * k, (h - 170) * k, SKYBG, 30, 6)
    K.code(img, s, x, y - 45 * k, size, NOTE, k)
    if k > .9: txt(img, name, x, y + h / 2 - 58, sub, INK)


@functools.lru_cache(maxsize=None)
def _calc():
    p = P(460, 640); p.rr((8, 8, 452, 632), 44, NAVY, 8).rr((40, 40, 420, 170), 20, (205, 240, 225), 6)
    return p.done()


def calc(img, x, y, s, text, lit=""):
    put(img, _calc(), x, y, s); K.code(img, text, x, y - 215 * s, int(78 * s), INK)
    for i, ch in enumerate("789/456*123-0.=+"):
        cx, cy = x + (i % 4 - 1.5) * 96 * s, y + (-90 + i // 4 * 106) * s; c = {"/": LILAC, "*": GOLD, "-": MINT, "+": SKY, "=": ORANGE}.get(ch, WHITE)
        put(img, B.box(int(82 * s), int(88 * s), 18, YEL if ch in lit else c, shadow=0), cx, cy + (5 if ch in lit else 0)); K.code(img, ch, cx, cy + (5 if ch in lit else 0), int(52 * s), INK)


@functools.lru_cache(maxsize=None)
def candy(i):
    p = P(130, 80); c = (PINK, SKY, ORANGE, MINT, LILAC)[i % 5]
    p.poly([(38, 40), (6, 12), (6, 68)], tint(c, .4), 5).poly([(92, 40), (124, 12), (124, 68)], tint(c, .4), 5).el(65, 40, 33, 30, c, 6).arc((50, 22, 80, 50), 180, 270, WHITE, 6); return p.done()


def eq(img, s, x, y, size, k=1.0, w=None):
    """Code on a dark card, centred."""
    w = w or len(s) * size * CW + 110
    if k > .01: panel(img, x, y, w, size * 1.9, k, SKYBG, 36)
    if k > .9: C.ccs(img, s, x, y, size)


def oprow(img, lt, y, ks, w=320, h=430, hop=None):
    for i, (s, n, c) in enumerate(OPS):
        x = 240 + i * 360
        if slot(img, x, y, w, h, lt, ks[i], 44): opc(img, x, y + bob(lt, i, 5) - (hop[i] if hop else 0), w, h, s, n, c, ks[i])


def tline(img, lt, x, y, w, h, lines, t_line, t_val, size, gap):
    """Code whose results appear as comments (// 15) when the voice says them; the spoken line is lit."""
    ls = [lines[0]]
    for (s, v), a in zip(lines[1:], t_val):
        full = f"{s} // {v}"; n = line(s + " ", size)[1] / line(full, size)[1]; q = seg(lt, a, a + .3); ls.append((full, n + (1 - n) * q) if q > 0 else s)
    ed(img, x, y, w, h, ls, size, gap, hot=sum(lt > t for t in t_line) if lt > t_line[0] else 0)


def value(img, lt, x, y, name, vals, ts, s, col):
    """Storage box whose value card is swapped at ts."""
    n = sum(lt > t for t in ts); items = [(vals[n], 1 if n == 0 else drop(lt, ts[n - 1], .45), 0)]
    if n and lt < ts[n - 1] + .4: items.insert(0, (vals[n - 1], 1, seg(lt, ts[n - 1], ts[n - 1] + .3)))
    vbox(img, x, y, name, items, s, 1, col)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 06 - PART 1", W / 2, 115, 50, NAVY)
    txt(img, "Operators in JavaScript", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "សញ្ញាប្រមាណវិធី ក្នុង JavaScript", W / 2, 400, 64, PINK)
    oprow(img, lt, 760, [1] * 5, hop=[38 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0 for i in range(5)])


def s_review(img, lt, dur):
    t, t2 = at("review", "Comment", dur), at("review", "ការកត់ចំណាំ", dur); heading(img, "Previous Lesson: Comments", 1); g = ease_out(seg(lt, t, t + .5))
    ed(img, 680, 530, 1180, 660, ["// One line", "/*", "  Many lines", "*/", 'let name = "Dara";'], 60, 110, glow={0: g, 1: g, 2: g, 3: g})
    sticky(img, 1590, 510 + bob(lt, 0, 7), 440, 400, 1, ("Comment",), 72, 3 * math.sin(lt * 1.4)); k = pop(lt, t2)
    if k <= .01: ghost(img, W / 2, 965, 1080, 130, lt, 60)
    pill(img, "Comment = A Note in Your Code", W / 2, 965, 56, NAVY, WHITE, k)


def s_today(img, lt, dur):
    t, t2, t3 = at("today", "សញ្ញា", dur), at("today", "គណនា", dur), at("today", "ម៉ាស៊ីន", dur); heading(img, "Today's Lesson", 1); k = pop(lt, t - .1)
    if k <= .01: ghost(img, 610, 400, 900, 200, lt, 40)
    txt(img, "OPERATORS", 610, 395, 140, (254, 16, 112), k)
    for i, (s, _, c) in enumerate(OPS):
        q = pop(lt, t2 + i * .13); x = 230 + i * 190
        if slot(img, x, 740, 165, 190, lt, q): panel(img, x, 740 + bob(lt, i, 6), 165, 190, q, c, 34); K.code(img, s, x, 740 + bob(lt, i, 6), 110, WHITE, q)
    n = max(0, int((lt - t3) / .28) + 1) if lt > t3 else 0; calc(img, 1480, 590, 1.28, ["0", "10", "10+", "10+5", "15"][min(4, n)], ["", "10", "+", "5", "="][n] if n < 5 else "")


def s_what(img, lt, dur):
    t0, t1, t2, t3 = at("what", "គឺជាសញ្ញា", dur), at("what", "ឬពាក្យ", dur), at("what", "តម្លៃ", dur), at("what", "ឬ អថេរ", dur); heading(img, "What is an Operator?", 1)
    for x, s, n, c, t in ((400, "10", "Value", SKY, t2), (W / 2, "+", "Operator", ORANGE, t0), (1520, "5", "Value", SKY, t2 + .2)):
        k = pop(lt, t)
        if slot(img, x, 430, 440, 480, lt, k): opc(img, x, 430, 440, 480, s, n, c, k, 200, 66)
    for x, a, b, t, c in ((490, "Symbol", "+", t0 + .3, GOLD), (1430, "Word", "typeof", t1, LILAC)):
        k = pop(lt, t)
        if slot(img, x, 860, 820, 210, lt, k): panel(img, x, 860, 820, 210, k, tint(c, .4), 44)
        if k > .9: txt(img, a, x - 215, 860, 72, INK); rect(img, x + 170, 860, 400, 140, SKYBG, 28, 6); C.ccs(img, b, x + 170, 860, 90)


def s_parts(img, lt, dur):
    t1, t2, t3 = at("parts", "ដប់ និង", dur), at("parts", "សញ្ញាបូក", dur), at("parts", "លទ្ធផល", dur); heading(img, "Value + Operator + Value", 1); s, z = "let result = 10 + 5;", 118
    x0, ys = ed(img, W / 2, 335, 1700, 330, [s], z, 150); cx = lambda i, n=1: x0 + (i + n / 2) * z * CW  # noqa: E731
    for i, n, px, a, t, c in ((13, 2, 930, "Value", t1, SKY), (16, 1, 1320, "Operator", t2, ORANGE), (18, 1, 1690, "Value", t1 + .3, SKY)):
        k = pop(lt, t); q = ease_out(seg(lt, t, t + .4))
        if q > 0: rect(img, cx(i, n), ys[0] + 78, n * z * CW, 12, c, 5, 0)
        arrow(img, cx(i, n), 520, px, 625, q, INK, 12)
        if k <= .01: ghost(img, px, 690, 340, 130, lt, 60)
        pill(img, a, px, 690, 62, c, INK, k)
    vbox(img, 420, 870, "result", (("15", drop(lt, t3 + .2), 0),), 1.15, 1, GOLD); k = pop(lt, t3 + .5)
    if slot(img, 1240, 900, 860, 190, lt, k): eq(img, "10 + 5 = 15", 1240, 900, 100, k, 860)


def s_arith(img, lt, dur):
    num_head(img, 1, "Arithmetic Operators", SKY); ts = [at("arith", w, dur) - .1 for w in ("បូក", "ដក", "គុណ", "ចែក", "និងសំណល់")]; oprow(img, lt, 560, [pop(lt, t) for t in ts], h=520)
    k = pop(lt, at("arith", "គណនា", dur))
    if k <= .01: ghost(img, W / 2, 945, 900, 130, lt, 60)
    pill(img, "Used to Calculate Numbers", W / 2, 945, 58, NAVY, WHITE, k)


def s_symbols(img, lt, dur):
    heading(img, "Math Symbols in Code", 1)
    for i, (m, s, n, c, cue, cue2) in enumerate((("×", "*", "Multiply", GOLD, "សញ្ញាគុណ", "ផ្កាយ"), ("÷", "/", "Divide", LILAC, "សញ្ញាចែក", "ស្លាស"), ("R", "%", "Remainder", ORANGE, "សញ្ញាសំណល់", "សញ្ញាភាគរយ"))):
        x = 350 + i * 610; t, t2 = at("symbols", cue, dur), at("symbols", cue2, dur); k = pop(lt, t)
        if not slot(img, x, 590, 550, 820, lt, k, 46): continue
        panel(img, x, 590, 550, 820, k, tint(c, .45), 46)
        if k < .9: continue
        txt(img, n, x, 245, 62, INK); rect(img, x, 405, 400, 200, WHITE, 34, 6)
        if i < 2: K.code(img, m, x, 405, 170, NAVY)
        else: txt(img, "1 left", x, 405, 92, NAVY)
        arrow(img, x, 525, x, 625, ease_out(seg(lt, t2 - .2, t2 + .1)), INK, 14); rect(img, x, 780, 400, 270, SKYBG, 34, 6); K.code(img, s, x, 780, 200, NOTE, pop(lt, t2)) if lt > t2 else txt(img, "?", x, 780, 130, STEEL)


def s_vars(img, lt, dur):
    t1, t2 = at("vars", "អេ ស្មើ", dur), at("vars", "ប៊ី ស្មើ", dur); heading(img, "Let's Try!", 1)
    ed(img, 540, 560, 900, 480, [("let a = 10;", ty(lt, t1, .5)), ("let b = 3;", ty(lt, t2, .5))], 96, 165, hot=1 if lt > t2 else 0)
    for x, n, v, t, c in ((1235, "a", "10", t1, SKY), (1660, "b", "3", t2, MINT)): vbox(img, x, 680 + bob(lt, x, 5), n, ((v, drop(lt, t + .4), 0),), .86, 1, c)


def s_results(img, lt, dur):
    heading(img, "Arithmetic in JavaScript", 1); panel(img, W / 2, 270, 1180, 170, 1, SKYBG, 34); C.ccs(img, "let a = 10;", 670, 270, 80); C.ccs(img, "let b = 3;", 1250, 270, 80)
    for i, (w, w2, s, r) in enumerate((("អេ បូក", "បានដប់បី", "a + b", "13"), ("អេ ដក", "បានប្រាំពីរ", "a - b", "7"), ("អេ គុណ", "បានសាមសិប", "a * b", "30"), ("អេ ចែក", "បានប្រហែល", "a / b", "3.33"))):
        x, y, t = 490 + i % 2 * 940, 545 + i // 2 * 310, at("results", w, dur) - (0 if i else .0); k = pop(lt, t)
        if not slot(img, x, y, 860, 260, lt, k): continue
        panel(img, x, y, 860, 260, k, tint(OPS[i][2], .4), 40)
        if k > .9: rect(img, x - 215, y, 370, 170, SKYBG, 30, 6); C.ccs(img, s, x - 215, y, 98); K.code(img, "≈" if i == 3 else "=", x + 35, y, 98, INK); K.code(img, r, x + 245, y, 116, NAVY, pop(lt, at("results", w2, dur)))


def s_remainder(img, lt, dur):
    t = at("remainder", "នៅសល់", dur); heading(img, "What is a Remainder?", 1); opc(img, 370, 560, 540, 720, "%", "Remainder", ORANGE, 1, 330, 76); panel(img, 1260, 560, 1120, 720, 1, WHITE, 50); txt(img, "10 candies in packs of 3", 1260, 270, 58, NAVY)
    q = ease_io(seg(lt, .4, 1.5))
    for g in range(3):
        x = 920 + g * 340; k = pop(lt, 1.3 + g * .12); rect(img, x, 490, 300 * k, 170 * k, tint(SKY, .6), 36, 6) if k > .01 else None
        for j in range(3): n = g * 3 + j; put(img, candy(n), 790 + n * 104 + (x - 90 + j * 90 - 790 - n * 104) * q, 490, .82)
    put(img, B.starburst(140, 14, YEL), 1090, 740, pop(lt, t), rot=lt * 12) if lt > t else None
    put(img, candy(9), 790 + 9 * 104 + (1090 - 790 - 9 * 104) * q, 490 + 250 * q, .82 + .4 * pop(lt, t)); k = pop(lt, t + .2)
    if k <= .01: ghost(img, 1500, 740, 400, 130, lt, 60)
    pill(img, "Left Over", 1500, 740, 64, ORANGE, INK, k)


def s_candy(img, lt, dur):
    t0, t1, t2, t3, t4 = (at("candy", w, dur) for w in ("ចែកឱ្យ", "ម្នាក់ៗ", "នៅសល់", "ដូច្នេះ", "គឺស្មើ")); heading(img, "10 Candies, 3 Friends", 1); st = max(.12, (t2 - t0 - .3) / 10)
    for i, c in enumerate((SKY, GOLD, LILAC)):
        x = 300 + i * 440; panel(img, x, 520, 390, 320, 1, tint(c, .5), 40); put(img, person("happy", c), x, 520 + 154 - 240 * .56, .56); rect(img, x, 765, 390, 120, WHITE, 28, 6); pill(img, str(min(3, sum(lt > t0 + (n + 1) * st for n in range(i, 9, 3)))), x + 150, 410, 40, NAVY, WHITE)
    k = pop(lt, t2); panel(img, 1630, 600, 420, 480, 1, tint(ORANGE, .3 if lt > t2 else .75), 44); txt(img, "1 Left", 1630, 780, 74, INK, k)
    if lt > t2: put(img, B.starburst(135, 14, YEL), 1630, 570, k, rot=lt * 12)
    for n in range(10):
        q = ease_io(seg(lt, t0 + n * st, t0 + n * st + .4)) if n < 9 else ease_io(seg(lt, t2 - .3, t2 + .1)); x0, y0 = 330 + n * 140, 270; x1, y1 = (300 + n % 3 * 440 + (n // 3 - 1) * 118, 765) if n < 9 else (1630, 570)
        put(img, candy(n), x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 60 * math.sin(math.pi * q), .85 + (.45 * q if n == 9 else 0))
    k = pop(lt, t3)
    if slot(img, W / 2, 950, 900, 160, lt, k): panel(img, W / 2, 950, 900, 160, k, SKYBG, 40)
    if k > .9: C.cs(img, "10 % 3 = 1" if lt > t4 else "10 % 3 =", W / 2 - 10 * 104 * CW / 2, 950, 104)


def s_even(img, lt, dur):
    t1, t2, t0 = at("even", "បើសំណល់សូន្យ", dur), at("even", "បើសំណល់មួយ", dur), at("even", "យើងយក", dur); te, to = at("even", "វាជាលេខគូ", dur), at("even", "វាជាលេខសេស", dur); heading(img, "Even or Odd?", 1)
    for x, n, r, name, t, tn, c in ((490, 8, "0", "Even", t1, te, MINT), (1430, 7, "1", "Odd", t2, to, ORANGE)):
        panel(img, x, 600, 860, 800, 1, tint(c, .55), 50); q = ease_io(seg(lt, t0, t0 + .8)); rect(img, x, 315, 640, 150, SKYBG, 34, 6); C.cs(img, f"{n} % 2 = {r}" if lt > t else f"{n} % 2 =", x - 9 * 96 * CW / 2, 315, 96)
        for i in range(n):
            a, b = i // 2, i % 2; alone = n == 7 and i == 6
            gx, gy = x - 300 + a * 200, 530 + b * 125
            if b == 0 and q > .9 and not alone: rect(img, gx, gy + 62, 130, 250, WHITE, 60, 6)
        for i in range(n):
            a, b = i // 2, i % 2; alone = n == 7 and i == 6; gx, gy = x - 300 + a * 200, 530 + b * 125 + (62 if alone else 0); sx = x - 350 + i * 100
            if alone and lt > t: put(img, B.starburst(95, 12, YEL), gx, gy, pop(lt, t), rot=lt * 14)
            put(img, B.box(88, 88, 44, RED if alone and lt > t else c, shadow=0), sx + (gx - sx) * q, 590 + (gy - 590) * q)
        k = pop(lt, tn)
        if k <= .01: ghost(img, x, 875, 420, 150, lt, 60)
        pill(img, name, x, 875, 86, c, INK, k)


def s_short(img, lt, dur):
    t1, t2 = .5, at("short", "អាចសរសេរ", dur); num_head(img, 2, "Shorthand Operators", MINT)
    for y, s, t, a, c in ((390, "score = score + 10;", t1, "Long", ORANGE), (840, "score += 10;", t2 + .5, "Short", MINT)):
        panel(img, 1080, y, 1500, 290, 1, SKYBG, 44); C.cs(img, s, 420, y, 116, ty(lt, t, .8)); pill(img, a, 170, y, 56, c, INK)
    arrow(img, W / 2 + 100, 550, W / 2 + 100, 680, ease_out(seg(lt, t2, t2 + .4)), INK, 18); g = ease_out(seg(lt, t2 + 1.3, t2 + 1.6))
    if g > 0: rect(img, 420 + 7 * 116 * CW, 915, 2 * 116 * CW * g, 14, NOTE, 6, 0)


def s_same(img, lt, dur):
    t1, t2, t3 = at("same", "បន្ថែមដប់", dur), at("same", "ដូចគ្នា", dur), at("same", "ខ្លីជាង", dur); heading(img, "Same Result", 1)
    for x, s, n in ((490, "score = score + 10;", "a.js"), (1430, "score += 10;", "b.js")): ed(img, x, 385, 860, 400, ["let score = 0;", s], 62, 150, hot=1 if lt > t1 else 0, title=n); value(img, lt, x, 800, "score", ["0", "10"], [t1 + .3], .85, MINT)
    k = pop(lt, t2)
    if k > .01: put(img, B.box(150, 150, 75, YEL), W / 2, 780, k); K.code(img, "=", W / 2, 777, 104, INK, k)
    put(img, badge("ok", 60), 1835, 210, pop(lt, t3)); k = pop(lt, t3)
    if k <= .01: ghost(img, 1430, 985, 520, 110, lt, 50)
    pill(img, "Shorter Code", 1430, 985, 54, MINT, INK, k)


def s_others(img, lt, dur):
    heading(img, "More Shorthand Operators", 1); td = at("others", "ដែលប្រើ", dur)
    for i, (w, s, a, b) in enumerate((("ដកស្មើ", "-=", "x -= 3;", "x = x - 3;"), ("គុណស្មើ", "*=", "x *= 2;", "x = x * 2;"), ("ចែកស្មើ", "/=", "x /= 4;", "x = x / 4;"), ("និងសំណល់ស្មើ", "%=", "x %= 4;", "x = x % 4;"))):
        x, k, c = 265 + i * 463, pop(lt, at("others", w, dur) - .1), OPS[i + 1][2]
        if not slot(img, x, 590, 425, 800, lt, k): continue
        panel(img, x, 590, 425, 800, k, tint(c, .4), 46)
        if k < .9: continue
        rect(img, x, 355, 350, 260, SKYBG, 34, 6); K.code(img, s, x, 355, 170, NOTE); rect(img, x, 620, 370, 130, WHITE, 26, 6); K.code(img, a, x, 620, 66, INK)
        q = pop(lt, td + i * .12); K.code(img, "=", x, 730, 70, INK, q); rect(img, x, 850, 370 * min(1, max(q, .01)), 130, WHITE, 26, 6) if q > .05 else None; K.code(img, b, x, 850, 54, NAVY, q)


def s_trace(img, lt, dur):
    heading(img, "Shorthand in Action", 1); tl = [at("trace", w, dur) for w in ("អ៊ិច បូកស្មើ", "អ៊ិច ដកស្មើ", "អ៊ិច គុណស្មើ")]; tv = [at("trace", w, dur) for w in ("បានដប់ប្រាំ", "បានដប់ពីរ", "បានម្ភៃបួន")]
    tline(img, lt, 650, 590, 1120, 780, ["let x = 10;", ("x += 5;", 15), ("x -= 3;", 12), ("x *= 2;", 24)], tl, tv, 86, 170); value(img, lt, 1550, 680, "x", ["10", "15", "12", "24"], tv, 1.35, SKY)


def s_plusplus(img, lt, dur):
    t1, t2 = at("plusplus", "បូកបូក", dur), at("plusplus", "ដកដក", dur); heading(img, "Add 1 or Subtract 1", 1)
    for x, s, n, r, t, c, t0 in ((490, "++", "Add 1", "6", t1, SKY, .1), (1430, "--", "Subtract 1", "4", t2, ORANGE, at("plusplus", "បើយើងចង់ដក", dur))):
        k = pop(lt, t0) if x > 900 else 1
        if not slot(img, x, 600, 860, 800, lt, k): continue
        panel(img, x, 600, 860, 800, k, tint(c, .5), 50)
        if k < .9: continue
        rect(img, x, 390, 560, 300, SKYBG, 40, 6); K.code(img, s, x, 390, 230, NOTE, pop(lt, t)) if lt > t else txt(img, "?", x, 390, 150, STEEL)
        txt(img, n, x, 620, 84, INK)
        for q, v, z in ((x - 220, "5", 1), (x + 220, r, pop(lt, t + .4))): rect(img, q, 830, 220, 200, WHITE, 34, 6); K.code(img, v, q, 830, 130, NAVY, z)
        arrow(img, x - 80, 830, x + 80, 830, ease_out(seg(lt, t + .1, t + .4)), INK, 16)


def s_count(img, lt, dur):
    heading(img, "Counting with ++ and --", 1); v = VO["count"]["vo"]; again = "បូកបូក ម្ដងទៀត"; tl = [at("count", w, dur) for w in ("បូកបូក បានមួយ", again, "ដកដក")]; tv = [at("count", w, dur) for w in ("បានមួយ", "បានពីរ", "មកមួយវិញ")]
    tline(img, lt, 650, 590, 1120, 780, ["let count = 0;", ("count++;", 1), ("count++;", 2), ("count--;", 1)], tl, tv, 86, 170); value(img, lt, 1550, 680, "count", ["0", "1", "2", "1"], tv, 1.35, MINT)


def s_join(img, lt, dur):
    t1, t2 = at("join", "ភ្ជាប់", dur), at("join", "ពីរចូលគ្នា", dur); num_head(img, 3, "Joining Strings", GOLD); q = ease_io(seg(lt, t2, t2 + .6)); done = q >= 1
    for x0, x1, s, c, w in ((430, 640, '"Java"', GOLD, 560), (1490, 1275, '"Script"', SKY, 700)): panel(img, x0 + (x1 - x0) * q, 450 + bob(lt, x0, 6) * (1 - q), w, 300, 1, tint(c, .3), 46); K.code(img, s, x0 + (x1 - x0) * q, 450 + bob(lt, x0, 6) * (1 - q), 130, INK)
    if q < .3: put(img, B.box(170, 170, 85, NAVY), 925, 450, B.squash(lt, t1, .5, .2)[1]); K.code(img, "+", 925, 446, 130, WHITE)
    arrow(img, W / 2, 635, W / 2, 730, ease_out(seg(lt, t2 + .5, t2 + .8)), INK, 16); k = pop(lt, t2 + .8)
    if slot(img, W / 2, 870, 1160, 230, lt, k): panel(img, W / 2, 870, 1160, 230, k, SKYBG, 46)
    if k > .9: C.ccs(img, '"JavaScript"', W / 2, 870, 136)


def s_fullname(img, lt, dur):
    t1, t2, t3, t4 = (at("fullname", w, dur) for w in ("ដារ៉ា", "ដកឃ្លា", "ច័ន្ទ", "យើងទទួល")); heading(img, "Make a Full Name", 1)
    ed(img, W / 2, 390, 1720, 440, ['let firstName = "Dara";', 'let lastName = "Chan";', 'let fullName = firstName + " " + lastName;'], 60, 110, hot=2 if lt > t2 else 0 if lt > t1 and lt < t2 else None)
    for x, w, s, n, t, c in ((400, 440, '"Dara"', "First Name", t1, GOLD), (W / 2, 300, '" "', "Space", t2, MINT), (1520, 440, '"Chan"', "Last Name", t3, SKY)):
        k = pop(lt, t)
        if slot(img, x, 735, w, 200, lt, k): panel(img, x, 735, w, 200, k, tint(c, .3), 40); K.code(img, s, x, 735 - 25 * k, 92, INK, k); txt(img, n, x, 735 + 62 * k, 42, NAVY, k)
    for x, t in ((720, t2), (1205, t3)): K.code(img, "+", x, 735, 100, NAVY, pop(lt, t))
    k = pop(lt, t4 + .2); output(img, W / 2, 955, 900, 170, "Dara Chan" if lt > t4 + .2 else "")


def s_template(img, lt, dur):
    t0, t1, t2, t3 = (at("template", w, dur) for w in ("ថេមផ្លេត", "ប៊ែកធីក", "ហើយដាក់", "សញ្ញាដុល្លារ")); heading(img, "Template Literal", 1, 84); s, z = "`Hello ${name}!`", 140; cw = z * CW; x0 = W / 2 - len(s) * cw / 2; panel(img, W / 2, 420, 1660, 380, 1, SKYBG, 50)
    for i, ch in enumerate(s):
        t, c, on = (t1, NOTE, 0) if ch == "`" else (t3, (255, 140, 190), 2) if ch == "$" else (t2, (150, 205, 255), 1) if 8 <= i <= 13 else (t0, GREEN, -1)
        x = x0 + (i + .5) * cw; k = pop(lt, t)
        if on >= 0 and lt > t and (ch in "`${}"): rect(img, x, 420, cw + 6, 200, (16, 22, 42), 16, 5, out=c)
        if ch.strip() and k > .01: put(img, K.code_spr(ch, z, c), x, 420, k)
    if lt > t3 + .5: K.note(s, W / 2, 420, len(s) * cw, z, 1, "mono")
    for x, a, b, t, c in ((350, "` `", "Backticks", t1, NOTE), (W / 2, "{ }", "Curly Braces", t2, SKY), (1570, "$", "Dollar Sign", t3, PINK)):
        k = pop(lt, t)
        if slot(img, x, 825, 540, 340, lt, k): panel(img, x, 825, 540, 340, k, tint(c, .4), 46)
        if k > .9: rect(img, x, 770, 320, 170, SKYBG, 30, 6); K.code(img, a, x, 770, 110, tint(c, .3)); txt(img, b, x, 930, 60, INK)


def s_fill(img, lt, dur):
    t1, t2 = at("fill", "យកតម្លៃ", dur), at("fill", "ទៅដាក់", dur); heading(img, "JavaScript Fills in the Values", 1); z = 54; s = "console.log(`Name: ${name}, Age: ${age}`);"
    x0, ys = ed(img, W / 2, 440, 1720, 540, ['let name = "Sophea";', "let age = 20;", s], z, 140, hot=2 if lt > t2 else None); panel(img, W / 2, 870, 1500, 260, 1, DARK, 40); txt(img, "Output", 310, 780, 36, (150, 165, 200), 1, "Medium")
    o, oz = "Name: Sophea, Age: 20", 92; ox = W / 2 - len(o) * oz * CW / 2; q = ease_io(seg(lt, t2, t2 + .9)); g = lambda i, n: ox + (i + n / 2) * oz * CW  # noqa: E731
    for i, a in ((0, "Name:"), (12, ","), (14, "Age:")): K.code(img, a, g(i, len(a)), 880, oz, GREEN, pop(lt, t2 - .2))
    for i, a, sx, sy in ((6, "Sophea", x0 + 15 * z * CW, ys[0]), (19, "20", x0 + 11 * z * CW, ys[1])):
        c = (255, 214, 110) if a == "20" else (150, 205, 255); k = pop(lt, t1)
        if lt > t1: (rect(img, sx, sy, len(a) * z * CW + 8, 84, (16, 22, 42), 14, 5, out=NOTE), put(img, K.code_spr(a, z, c), sx, sy))
        if q > 0: put(img, K.code_spr(a, int(z + (oz - z) * q), c), sx + (g(i, len(a)) - sx) * q, sy + (880 - sy) * q)
        if q >= 1: K.note(a, g(i, len(a)), 880, len(a) * oz * CW, oz * .9, 1, "mono")


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1)
    for i, (cue, s, a, c) in enumerate((("បូក ដក", "+ - * / %", "Calculate", SKY), ("បូកស្មើ", "+=  ++  --", "Shorter Code", MINT), ("ហើយសញ្ញាបូក", '"A" + "B"', "Join Strings", GOLD))):
        t = at("recap", cue, dur) - .1; y, k = 330 + i * 275, pop(lt, t)
        if not slot(img, W / 2, y, 1700, 240, lt, k): continue
        panel(img, W / 2, y, 1700, 240, k, tint(c, .4), 44)
        if k < .9: continue
        rect(img, 560, y, 800, 176, SKYBG, 34, 6); C.ccs(img, s, 560, y, 104); txt(img, a, 1370, y, 80, INK); put(img, badge("ok", 46), 1790, y - 102, pop(lt, t + .4))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "ប្រៀបធៀប", dur), at("outro", "ផ្សំ", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Operators, Part 2", W / 2, 260, 118, NAVY)
        for x, a, syms, tt, c, e in ((490, "Compare Values", (">", "<", "==="), t1, SKY, "10 > 5"), (1430, "Combine Conditions", ("&&", "||", "!"), t2, LILAC, "true && true")):
            k = pop(lt, tt)
            if not slot(img, x, 690, 860, 640, lt, k): continue
            panel(img, x, 690, 860, 640, k, tint(c, .5), 50)
            if k < .9: continue
            txt(img, a, x, 455, 66, INK)
            for i, s in enumerate(syms): panel(img, x - 265 + i * 265, 635 + bob(lt, i, 5), 235, 200, 1, c, 36); K.code(img, s, x - 265 + i * 265, 635 + bob(lt, i, 5), 100, WHITE)
            rect(img, x, 880, 740, 160, SKYBG, 34, 6); C.ccs(img, e, x, 880, 88)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"what": NAVY, "arith": SKY, "remainder": ORANGE, "short": MINT, "join": GOLD, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["ការកត់ចំណាំ"], "today": ["សញ្ញា", "គណនា"], "what": ["គឺជាសញ្ញា", "ឬពាក្យ", "តម្លៃ"], "parts": ["ដប់ និង", "សញ្ញាបូក", "លទ្ធផល"],
        "arith": ["បូក", "ដក", "គុណ", "ចែក", "និងសំណល់"], "symbols": ["ផ្កាយ", "ស្លាស", "សញ្ញាភាគរយ"], "vars": ["អេ ស្មើ", "ប៊ី ស្មើ"],
        "results": ["បានដប់បី", "បានប្រាំពីរ", "បានសាមសិប", "បានប្រហែល"], "remainder": ["នៅសល់"], "candy": ["នៅសល់", "ដូច្នេះ"], "even": ["វាជាលេខគូ", "វាជាលេខសេស"],
        "short": ["អាចសរសេរ"], "same": ["ដូចគ្នា", "ខ្លីជាង"], "others": ["ដកស្មើ", "គុណស្មើ", "ចែកស្មើ", "និងសំណល់ស្មើ"], "trace": ["បានដប់ប្រាំ", "បានដប់ពីរ", "បានម្ភៃបួន"],
        "plusplus": ["បូកបូក", "ដកដក"], "count": ["បានមួយ", "បានពីរ", "មកមួយវិញ"], "join": ["ពីរចូលគ្នា"], "fullname": ["ដារ៉ា", "ដកឃ្លា", "ច័ន្ទ"],
        "template": ["ប៊ែកធីក", "ហើយដាក់", "សញ្ញាដុល្លារ"], "fill": ["ទៅដាក់"], "recap": ["បូក ដក", "បូកស្មើ", "ហើយសញ្ញាបូក"], "outro": ["ប្រៀបធៀប", "ផ្សំ"]}


def clicks(scene, dur):
    """Seconds into the scene of every calculator key press."""
    return [at("today", "ម៉ាស៊ីន", dur) + i * .28 for i in range(4)] if scene == "today" else []
