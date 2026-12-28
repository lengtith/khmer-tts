"""Conditional statements, part 2 (JavaScript course, lesson 7, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
true is always green, false always red. Helpers: part 1 (js_conditions/jsc7_scenes.py).
"""
import functools, json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_conditions")]
import jsc7_scenes as V  # noqa: E402
from jsc7_scenes import (B, C, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, N, NAVY, NOTE, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, YEL, arrow, badge, bob, boxed, code, corner, dim, ease_io, ease_out, ed, ghost, heading, logo, num_head, panel,
                         person, pill, pop, put, rect, rows, rule, seg, slot, tag, tf, tint, txt, ty)

HOLD = {"title": .4, "review": .8, "today": .9, "many": 1.0, "syntax": 1.3, "grades": 1.2, "check": 1.2, "stop": 1.3, "fail": 1.2, "order": 2.3, "logic": .9, "and": 1.1,
        "andcode": 1.3, "or": 1.1, "orcode": 1.3, "login": 1.0, "success": 1.3, "wrong": 1.4, "nouser": 1.4, "safe": 1.2, "recap": 1.3, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
GRADES = (("A", 90, MINT), ("B", 80, SKY), ("C", 70, GOLD), ("D", 50, ORANGE))
CHAIN = ["if (score >= 90) {", '  console.log("កម្រិត A");', "} else if (score >= 80) {", '  console.log("កម្រិត B");', "} else if (score >= 70) {", '  console.log("កម្រិត C");',
         "} else if (score >= 50) {", '  console.log("កម្រិត D");', "} else {", '  console.log("ធ្លាក់");', "}"]
MSG = ("Login បានជោគជ័យ!", "ពាក្យសម្ងាត់មិនត្រឹមត្រូវ!", "រកមិនឃើញអ្នកប្រើនេះទេ។")
LOGIN = ['if (username === "Dara" && password === "1234") {', f'  console.log("{MSG[0]}");', '} else if (username === "Dara" && password !== "1234") {', f'  console.log("{MSG[1]}");',
         "} else {", f'  console.log("{MSG[2]}");', "}"]


# Real times (s) of phrases in the recording, read from its pauses: scene -> (length of that wav, ((phrase, second), ...)).
# Used only while the voice has that length; a new take falls back to the letter count until it is measured again.
SYNC = {"many": (10.45, (("ឧទាហរណ៍", 2.31), ("អេ។", 4.96), ("ប៊ី។", 5.60), ("ស៊ី។", 6.36), ("ឌី។", 6.91), ("ឬធ្លាក់", 7.36), ("ក្នុងករណី", 8.02))),
        "syntax": (9.87, (("បន្ទាប់មក", 3.03), ("ចុងក្រោយ", 6.83))),
        "grades": (11.32, (("អេ។", 3.35), ("ចាប់ពីប៉ែតសិប", 3.94), ("ប៊ី។", 5.27), ("ចាប់ពីចិតសិប", 5.82), ("ស៊ី។", 7.19), ("ចាប់ពីហាសិប", 7.53), ("ឌី។", 8.75), ("ហើយបើ", 9.37))),
        "check": (9.76, (("ចិតសិបប្រាំ ធំ", 4.54), ("ធំជាងឬស្មើប៉ែតសិប", 7.66))),
        "stop": (11.52, (("ដូច្នេះ", 3.14), ("ហើយ ចាវ៉ា", 6.52), ("លក្ខខណ្ឌនៅ", 9.28))),
        "fail": (5.60, (("លក្ខខណ្ឌទាំងអស់", 1.79),)),
        "order": (9.81, (("លំដាប់", .82), ("បើយើងដាក់", 2.71))),
        "and": (10.24, (("ឧទាហរណ៍", 2.16), ("លក្ខខណ្ឌទាំងពីរ", 8.54))),
        "andcode": (10.88, (("លទ្ធផលគឺ true", 2.42), ("ប៉ុន្តែ", 5.33))),
        "or": (8.45, (("ត្រូវការ", 1.38), ("ឧទាហរណ៍", 4.20))),
        "orcode": (6.63, (("លទ្ធផល", 3.12),)),
        "login": (10.80, (("ឧទាហរណ៍", 6.54),)),
        "success": (8.46, (("បើលទ្ធផល", 4.81),)),
        "safe": (7.35, (("នេះគ្រាន់", 1.03), ("ក្នុងគេហទំព័រ", 3.63))),
        "recap": (9.28, (("សញ្ញា និង", 3.78), ("ត្រូវការ true ទាំងពីរ", 5.04), ("ហើយ សញ្ញា", 6.71), ("ត្រូវការ true យ៉ាង", 7.77))),
        "outro": (8.32, (("នៅវីដេអូ", 4.54), ("ជួបគ្នា", 7.12)))}


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase`: letters before it, between the measured times of SYNC."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    n, voice = vo.index(phrase), max(.5, dur - lead - PAD - HOLD.get(scene, 0.0)); length, marks = SYNC.get(scene, (0, ()))
    pts = [(0, 0.0)] + ([(vo.index(p), s) for p, s in marks] if abs(voice - length) < .03 else []) + [(len(vo), voice)]
    a, b = next((a, b) for a, b in zip(pts, pts[1:]) if a[0] <= n <= b[0])
    return lead + a[1] + (n - a[0]) / (b[0] - a[0]) * (b[1] - a[1])


def parts(s, com):
    return [(t, (255, 140, 190) if t in ("if", "else", "switch", "case") and not com else c) for t, c in N.parts(s, com)]


C.parts = parts


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def ticket():
    p = P(420, 240); p.rr((10, 20, 410, 220), 26, GOLD, 7).rr((292, 26, 404, 214), 20, PINK, 0).line([(288, 24), (288, 216)], INK, 6)
    for y in (10, 230): p.el(288, y, 26, 26, tint(GOLD, .5), 6)
    p.d.rectangle(p._s((250, 0, 326, 16)), fill=(0, 0, 0, 0)); p.d.rectangle(p._s((250, 224, 326, 240)), fill=(0, 0, 0, 0)); im = p.done(); put(im, B.text("TICKET", 54, INK), 148, 120); put(im, B.text("1", 66, WHITE), 348, 120); return im


@functools.lru_cache(maxsize=None)
def speaker():
    p = P(240, 340); p.rr((10, 10, 230, 330), 30, NAVY, 7).el(120, 92, 46, 46, STEEL).el(120, 92, 16, 16, INK, 0).el(120, 222, 78, 78, STEEL).el(120, 222, 48, 48, tint(STEEL, .5)).el(120, 222, 18, 18, INK, 0); return p.done()


@functools.lru_cache(maxsize=None)
def note(col):
    p = P(130, 160); p.line([(46, 122), (46, 26), (112, 14), (112, 108)], INK, 12).line([(46, 40), (112, 28)], INK, 16).el(32, 124, 22, 17, col).el(98, 110, 22, 17, col); return p.done()


def form(img, x, y, w, h, user, pw, title=True):
    """Login form with what the user typed."""
    panel(img, x, y, w, h, 1, WHITE, 34); n = 2; top = y - h / 2
    if title: txt(img, "Login", x, top + 62, 60, NAVY); top += 105
    fh = (y + h / 2 - top - 24) / n
    for i, (a, v) in enumerate((("Username", user), ("Password", pw))):
        fy = top + 12 + fh * (i + .5); z = int(min(90, fh * .42)); rect(img, x, fy, w - 44, fh - 16, (235, 240, 250), 18, 5); txt(img, a, x - w / 4 + 6, fy, int(z * .75), STEEL if v == "" else NAVY); K.code(img, v, x + w / 4 - 12, fy - 2, z, INK) if v else None


# ---------------------------------------------------------------- the grade program: all the code left, every check right
def grade(img, lt, score, head, res, hot, out="", to=9e9, skip=(), run=None, age=None):
    """res = {row: (value, time)}; rows 0-3 = A-D, 4 = else. skip = (code line, time); run = (code line, time)."""
    heading(img, head, 1); _, ys = ed(img, 645, 605, 1130, 890, [f"let score = {score};"] + CHAIN, 44, 66, hot=hot)
    for i, t in skip: dim(img, ys, i, t, lt, gap=66)
    if run: tag(img, "Run", ys[run[0]], run[1], lt, 1105)
    for i, (g, n, c) in enumerate(GRADES + (("Fail", 0, RED),)):
        y = 212 + i * 118; v, t = res.get(i, (None, 9e9)); on = lt > t; off = v == "skip" and on; fill = tint(STEEL, .6) if v is None or v == "skip" or not on else tint(MINT if v in ("true", "run") else RED, .55)
        panel(img, 1555, y, 650, 100, 1, fill, 28); put(img, B.box(76, 76, 20, STEEL if off else c, shadow=0), 1290, y) if i < 4 else None
        if i < 4: txt(img, g, 1290, y - 2, 52, INK); K.code(img, f"{score} >= {n}", 1480, y - 2, 50, STEEL if off else INK)
        else: txt(img, "Fail", 1312, y - 2, 48, INK); K.code(img, "else", 1480, y - 2, 50, STEEL if off else INK)
        q = pop(lt, t)
        if v in ("true", "false"): tf(img, v, 1755, y, 38, q, lt)
        elif v: pill(img, "Skip" if v == "skip" else "Run", 1755, y, 38, STEEL if v == "skip" else MINT, WHITE if v == "skip" else INK, q)
        else: ghost(img, 1755, y, 140, 70, lt, 35)
    output(img, 1555, 905, 650, 250, out, pop(lt, to))


def output(img, x, y, w, h, say, k, size=62):
    panel(img, x, y, w, h, 1, (16, 22, 42), 34); txt(img, "Output", x - w / 2 + 100, y - h / 2 + 42, 38, (150, 165, 200), 1, "Medium")
    if say: txt(img, say, x, y + 24, size, GREEN, k)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 07 - PART 2", W / 2, 115, 50, NAVY)
    txt(img, "Conditional Statements", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ឃ្លាលក្ខខណ្ឌ ក្នុង JavaScript", W / 2, 400, 64, PINK)
    for i, (s, n, c, z) in enumerate((("if", "First", MINT, 110), ("else if", "Next", GOLD, 66), ("else", "Last", RED, 100), ("&&", "And", SKY, 120), ("||", "Or", LILAC, 120))):
        hop = 38 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0; x, y = 240 + i * 360, 750 + bob(lt, i, 5) - hop
        panel(img, x, y, 330, 430, 1, tint(c, .35), 44); rect(img, x, y - 55, 294, 250, SKYBG, 34, 6); C.ccs(img, s, x, y - 57, z); txt(img, n, x, y + 142, 62, INK)


def s_review(img, lt, dur):
    t = at("review", "ជ្រើសរើស", dur); heading(img, "Part 1: Two Paths", 1); q = seg(lt, t, t + 1.4)
    V.fork(img, lt, "age >= 18", "if", "else", -20, -1 if q > 0 else 0); V.walk(img, lt, -1, ease_io(q), -20, 1.1)


def s_today(img, lt, dur):
    heading(img, "Today's Lesson", 1)
    for n, x, a, cue, c in ((1, 340, "Many Conditions", "ពិនិត្យលក្ខខណ្ឌច្រើន", MINT), (2, 960, "Combine", "ធ្វើការជាមួយគ្នា", GOLD), (3, 1580, "Login Checker", "បង្កើត", LILAC)):
        k = pop(lt, at("today", cue, dur) - .1)
        if not slot(img, x, 600, 570, 700, lt, k, 50): continue
        panel(img, x, 600, 570, 700, k, tint(c, .5), 50)
        if k < .9: continue
        if n == 1: rect(img, x, 610, 480, 300, SKYBG, 40, 6); C.ccs(img, "else if", x, 606, 100)
        elif n == 2:
            for dx, s in ((-125, "&&"), (125, "||")): rect(img, x + dx, 610, 225, 300, SKYBG, 40, 6); C.ccs(img, s, x + dx, 606, 120)
        else: put(img, V.login_form(), x, 610, .88)
        txt(img, a, x, 860, 60, INK); put(img, B.box(110, 110, 55, c), x, 350); txt(img, str(n), x - 3, 346, 62)


def s_many(img, lt, dur):
    t0, t1 = at("many", "ច្រើនជាងពីរ", dur), at("many", "អែលស៍អ៊ីហ្វ", dur); num_head(img, 1, "else if", MINT); code(img, "score", W / 2, 275, 480, 150, 96)
    for i, (g, c, cue) in enumerate((("A", MINT, "អេ។"), ("B", SKY, "ប៊ី។"), ("C", GOLD, "ស៊ី។"), ("D", ORANGE, "ឌី។"), ("Fail", RED, "ឬធ្លាក់"))):
        x, t = 260 + i * 350, at("many", cue, dur); arrow(img, W / 2 + (i - 2) * 85, 365, W / 2 + (i - 2) * 315, 470, ease_out(seg(lt, t0 + i * .08, t0 + i * .08 + .35)), INK, 14); k = pop(lt, t)
        if not slot(img, x, 620, 310, 270, lt, k): continue
        panel(img, x, 620, 310, 270, k, tint(c, .35), 44)
        if k > .9: txt(img, g, x, 616, 150 if i < 4 else 104, INK)
    k = pop(lt, t0)
    if lt < t1: ghost(img, W / 2, 915, 1000, 180, lt, 50) if k < 1 else None; pill(img, "More Than Two Choices", W / 2, 915, 66, NAVY, WHITE, k)
    else: k = pop(lt, t1); code(img, "if   else if   else", W / 2, 915, 1300, 190, 100, k)


def s_syntax(img, lt, dur):
    v = "syntax"; t1, t2, t3, t4 = at(v, "អ៊ីហ្វ", dur), at(v, "អែលស៍អ៊ីហ្វ", dur), at(v, "ចុងក្រោយ", dur), at(v, "គ្មាន", dur); heading(img, "How to Write else if", 1); z = 68
    ls = ["if (condition1) {", "  // Code A", "} else if (condition2) {", "  // Code B", "} else {", "  // Code C", "}"]; x0, ys = ed(img, 680, 605, 1200, 890, ls, z, 112, hot=4 if lt > t3 else 2 if lt > t2 else 0 if lt > t1 else None)
    boxed(img, x0, ys[0], z, ls[0], 0, 2, t1, lt, MINT); boxed(img, x0, ys[2], z, ls[2], 2, 7, t2, lt, GOLD); boxed(img, x0, ys[4], z, ls[4], 2, 4, t3, lt, RED)
    for y, n, a, b, t, tb, c in ((290, "First", "if", "Condition 1", t1, at(v, "លក្ខខណ្ឌទីមួយ", dur), MINT), (605, "Next", "else if", "Condition 2", t2, at(v, "លក្ខខណ្ឌបន្ត", dur), GOLD), (920, "Last", "else", "All false", t3, t4, RED)):
        k = pop(lt, t)
        if not slot(img, 1590, y, 540, 270, lt, k): continue
        panel(img, 1590, y, 540, 270, k, tint(c, .5), 44)
        if k > .9: txt(img, n, 1440, y - 55, 64, INK); rect(img, 1690, y - 55, 290, 110, SKYBG, 26, 6); C.ccs(img, a, 1690, y - 57, 60); txt(img, b, 1590, y + 72, 58, INK, pop(lt, tb))


def s_grades(img, lt, dur):
    """The card lands with the score, its letter when the voice says the grade."""
    heading(img, "Grade Scale", 1)
    for i, (g, s, c, cue, say) in enumerate((("A", ">= 90", MINT, "កៅសិប", "អេ។"), ("B", ">= 80", SKY, "ប៉ែតសិប", "ប៊ី។"), ("C", ">= 70", GOLD, "ចិតសិប", "ស៊ី។"), ("D", ">= 50", ORANGE, "ហាសិប បាន", "ឌី។"), ("Fail", "< 50", RED, "តិចជាង", "ប្រឡងធ្លាក់"))):
        x, h, k = 260 + i * 350, 800 - i * 115, pop(lt, at("grades", cue, dur)); y = 1010 - h / 2
        if not slot(img, x, y, 320, h, lt, k): continue
        panel(img, x, y, 320, h, k, tint(c, .3), 44)
        if k > .9: txt(img, g, x, 1010 - h + 120, 170 if i < 4 else 104, INK, pop(lt, at("grades", say, dur))); rect(img, x, 920, 270, 120, SKYBG, 28, 6); C.ccs(img, s, x, 918, 74)


def s_check(img, lt, dur):
    v = "check"; t0, t1, t2, t3, t4 = at(v, "ពិនិត្យ", dur), at(v, "ចិតសិបប្រាំ ធំ", dur), at(v, "គឺ false", dur), at(v, "ធំជាងឬស្មើប៉ែតសិប", dur), at(v, "ក៏ false", dur)
    grade(img, lt, 75, "Check from Top to Bottom", {0: ("false", t2), 1: ("false", t4)}, 3 if lt > t3 else 1 if lt > t0 else 0, skip=((2, t2 + .3), (4, t4 + .3)))


def s_stop(img, lt, dur):
    v = "stop"; t1, t2, t3, t4 = at(v, "គឺ true", dur), at(v, "កូដនឹងដំណើរការ", dur), at(v, "ហើយបង្ហាញ", dur), at(v, "លក្ខខណ្ឌនៅ", dur)
    grade(img, lt, 75, "Stop at the First true", {0: ("false", -9), 1: ("false", -9), 2: ("true", t1), 3: ("skip", t4), 4: ("skip", t4 + .25)}, 6 if lt > t2 else 5, "កម្រិត C", t3 + .3,
          ((2, -9), (4, -9)) + tuple((i, t4 + (i - 7) * .1) for i in (7, 8, 9, 10)), (6, t2))


def s_fail(img, lt, dur):
    v = "fail"; t1, t2, t3, t4 = at(v, "លក្ខខណ្ឌទាំងអស់", dur), at(v, "ដូច្នេះ", dur), at(v, "ដំណើរការ", dur), at(v, "ហើយបង្ហាញ", dur); st = (t2 - t1) / 4; tt = [t1 + st * i for i in range(4)]; n = sum(lt > t for t in tt)
    grade(img, lt, 40, "When Everything is false", {**{i: ("false", t) for i, t in enumerate(tt)}, 4: ("run", t3)}, 10 if lt > t3 else 9 if lt > t2 else 2 * n - 1 if n else 0, "ធ្លាក់", t4 + .3, tuple((2 * i + 2, t + .2) for i, t in enumerate(tt)), (10, t3))


def s_order(img, lt, dur):
    v = "order"; t0, t1, t2 = at(v, "បើយើងដាក់", dur), at(v, "នោះអ្នកដែល", dur), at(v, "ត្រឹមតែ", dur); heading(img, "Order Matters!", 1)
    for x, c, b, seq, stop, g, ta, tr in ((490, RED, "no", ((50, "D"), (70, "C"), (80, "B"), (90, "A")), 0, "D", t0, t2), (1430, MINT, "ok", ((90, "A"), (80, "B"), (70, "C"), (50, "D")), 2, "C", t2 + .6, t2 + 1.2)):
        k = 1 if x < 900 else pop(lt, ta)
        if not slot(img, x, 610, 860, 840, lt, k, 50): continue
        panel(img, x, 610, 860, 840, k, tint(c, .6), 50)
        if k < .9: continue
        for i, (n, r) in enumerate(seq):
            y, q = 280 + i * 142, pop(lt, ta + i * .1); go = lt > (t1 if x < 900 else ta + .4)
            if q <= .01: ghost(img, x - 130, y, 520, 118, lt, 30); continue
            code(img, f"score >= {n}", x - 130, y, 520, 118, 66, q, 28)
            if i <= stop: tf(img, "true" if i == stop else "false", x + 275, y, 54, pop(lt, (t1 if x < 900 else ta + .4) + i * .15), lt)
            elif go: txt(img, "Skip", x + 275, y, 52, INK)
        q = pop(lt, tr); txt(img, "Score: 75", x - 200, 930, 66, INK)
        if q < 1: ghost(img, x + 190, 930, 400, 130, lt, 60)
        pill(img, f"Grade {g}", x + 190, 930, 70, c, INK if x > 900 else WHITE, q); put(img, badge(b, 56), x + 395, 215, q)


def s_logic(img, lt, dur):
    t1, t2 = at("logic", "សញ្ញាតក្កវិជ្ជា", dur), at("logic", "ពិនិត្យ", dur); num_head(img, 2, "Logical Operators in if", GOLD)
    for i, (y, s, n, c) in enumerate(((365, "if (A && B)", "AND", SKY), (675, "if (A || B)", "OR", LILAC))):
        k = pop(lt, t1 + i * .5)
        if not slot(img, W / 2, y, 1640, 270, lt, k, 50): continue
        panel(img, W / 2, y, 1640, 270, k, tint(c, .45), 50)
        if k > .9: code(img, s, 730, y, 1080, 200, 130); txt(img, n, 1530, y, 120, INK)
    rule(img, lt, "Check Many Conditions at Once", t2)


def need(img, lt, head, op, items, res, t_op, t_res, foot, t_foot):
    """Card + sign + card -> result. items = (name, draw(x, y), time, colour)."""
    heading(img, head, 1, 84)
    for x, (n, dr, t, c) in zip((345, 1005), items):
        k = pop(lt, t)
        if not slot(img, x, 510, 500, 620, lt, k, 50): continue
        panel(img, x, 510, 500, 620, k, tint(c, .5), 50)
        if k > .9: dr(x, 445); txt(img, n, x, 735, 66, INK)
    k = pop(lt, t_op)
    if k > .01: put(img, B.box(190, 190, 95, NAVY), 675, 510, k); K.code(img, op, 675, 506, 84 * k, NOTE) if k > .9 else None
    arrow(img, 1272, 510, 1362, 510, ease_out(seg(lt, max(t_res - .3, items[1][2] + .5), max(t_res, items[1][2] + .8))), INK, 16); k = pop(lt, t_res)
    if slot(img, 1605, 510, 460, 620, lt, k, 50):
        panel(img, 1605, 510, 460, 620, k, tint(MINT, .4), 50)
        if k > .9: res[1](1605, 445); txt(img, res[0], 1605, 735, 66, INK)
    rule(img, lt, foot, t_foot)


def s_and(img, lt, dur):
    v = "and"; t0, t1, t2, t3 = at(v, "ចូលមើល", dur), at(v, "អាយុចាប់ពី", dur), at(v, "ហើយត្រូវមាន", dur), at(v, "លក្ខខណ្ឌទាំងពីរ", dur)

    def age(x, y): rect(img, x, y, 380, 280, WHITE, 44, 7); K.code(img, "18+", x, y - 4, 150, NAVY)

    def show(x, y):
        put(img, speaker(), x, y, 1.0 + .03 * abs(math.sin(lt * 7)))
        for i, (dx, dy, c) in enumerate(((-165, -60, PINK), (165, -90, GOLD), (165, 80, SKY))): put(img, note(c), x + dx, y + dy + bob(lt, i, 12), .7)
    need(img, lt, "AND  &&", "&&", (("Age 18+", age, t1, SKY), ("Ticket", lambda x, y: put(img, ticket(), x, y, 1.0, rot=-6), t2, GOLD)), ("Concert", show), t2, t0, "Both must be true", t3)


def s_or(img, lt, dur):
    v = "or"; t0, t1, t2, t3 = at(v, "យ៉ាងហោច", dur), at(v, "ចុងសប្ដាហ៍", dur), at(v, "ឬជាថ្ងៃ", dur), at(v, "យើងនឹងបាន", dur)

    def hol(x, y): put(img, C.calendar(PINK), x, y, .85); put(img, B.starburst(70, 10, GOLD), x, y + 60, 1, rot=lt * 12)

    def off(x, y): rect(img, x, y, 350, 340, tint(SKY, .6), 40, 7); put(img, person("happy", ORANGE), x, y + 164 - 240 * .66, .66)
    need(img, lt, "OR  ||", "||", (("Weekend", lambda x, y: put(img, C.calendar(SKY), x, y, .85), t1, SKY), ("Holiday", hol, t2, PINK)), ("Day Off", off), .1, t3, "At least one is true", t0)


def verdict(img, lt, a, op, b, v, t, tv, say, ts):
    """Right column: both values with the sign, the result, and the Output window."""
    k = pop(lt, t)
    if slot(img, 1555, 440, 650, 560, lt, k, 46): panel(img, 1555, 440, 650, 560, k, tint(MINT if v == "true" else RED, .55) if lt > tv else tint(STEEL, .55), 46)
    if k > .9: code(img, f"{a} {op} {b}", 1555, 295, 590, 170, 62); arrow(img, 1555, 400, 1555, 480, ease_out(seg(lt, tv - .3, tv)), INK, 16); tf(img, v, 1555, 595, 96, pop(lt, tv), lt)
    output(img, 1555, 895, 650, 270, say, pop(lt, ts))


def s_andcode(img, lt, dur):
    v = "andcode"; t1, t2, t3, t4, t5, t6, t7 = (at(v, w, dur) for w in ("អាយុម្ភៃ", "និងមាន", "true", "អ្នកចូលបាន", "បើគ្មានសំបុត្រ", "false", "អ្នកមិនអាច")); two = lt > t5; heading(img, "Can You Enter?", 1)
    hot = (5 if lt > t7 else 2 if lt > t6 - .5 else 1) if two else 3 if lt > t4 else 2 if lt > t3 - .5 else 1 if lt > t2 else 0
    _, ys = ed(img, 645, 605, 1130, 890, ["let age = 20;", f"let hasTicket = {'false' if two else 'true'};", "if (age >= 18 && hasTicket) {", '  console.log("ចូលបាន!");', "} else {", '  console.log("ចូលមិនបានទេ។");', "}"], 48, 112, hot=hot)
    a, b, t = (3, 5, t4) if not two else (5, 3, t7); dim(img, ys, b, t, lt, gap=112); tag(img, "Run", ys[a], t, lt, 1105)
    if two: verdict(img, lt, "true", "&&", "false", "false", t5, t6, "ចូលមិនបានទេ។", t7 + .3)
    else: verdict(img, lt, "true", "&&", "true", "true", t2, t3, "ចូលបាន!", t4 + .3)


def s_orcode(img, lt, dur):
    v = "orcode"; t1, t2, t3, t4 = at(v, "ប៉ុន្តែ", dur), at(v, "លទ្ធផល", dur), at(v, "true", dur), at(v, "វាបង្ហាញ", dur); heading(img, "Is Today a Day Off?", 1)
    _, ys = ed(img, 645, 605, 1130, 890, ["let isWeekend = false;", "let isHoliday = true;", "if (isWeekend || isHoliday) {", '  console.log("ថ្ងៃឈប់សម្រាក!");', "} else {", '  console.log("ថ្ងៃធ្វើការ។");', "}"], 48, 112, hot=3 if lt > t4 else 2 if lt > t2 else 1 if lt > t1 else 0)
    dim(img, ys, 5, t4, lt, gap=112); tag(img, "Run", ys[3], t4, lt, 1105); verdict(img, lt, "false", "||", "true", "true", t1, t3, "ថ្ងៃឈប់សម្រាក!", t4 + .3)


def s_login(img, lt, dur):
    v = "login"; t1, t2 = at(v, "ដារ៉ា", dur), at(v, "មួយ ពីរ", dur); num_head(img, 3, "Login Checker", LILAC); panel(img, 560, 610, 1000, 800, 1, tint(LILAC, .5), 50)
    form(img, 560, 610, 880, 680, "Dara" if lt > t1 else "", "1234" if lt > t2 else "")
    for y, n, s, t, c in ((400, "Username", '"Dara"', t1, SKY), (820, "Password", '"1234"', t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, 1465, y, 720, 380, lt, k, 50): continue
        panel(img, 1465, y, 720, 380, k, tint(c, .5), 50)
        if k > .9: txt(img, n, 1465, y - 110, 70, INK); code(img, s, 1465, y + 45, 560, 190, 120)


def attempt(img, lt, head, user, pw, hot, checks, branch, t_run, skips, t_out):
    """The whole login program, what the user typed, the checks and the output."""
    heading(img, head, 1); _, ys = ed(img, 960, 462, 1760, 600, LOGIN, 48, 69, hot=hot)
    for i, t in skips: dim(img, ys, i, t, lt, 1760, 69)
    tag(img, "Run", ys[branch], t_run, lt, 1730); form(img, 325, 912, 490, 262, user, pw, False); panel(img, 955, 912, 730, 262, 1, tint(LILAC, .55), 34)
    for y, (s, v, t) in zip((858, 966) if len(checks) > 1 else (912,), checks): K.code(img, s, 862, y, 42, INK); tf(img, v, 1230, y, 40, pop(lt, t), lt)
    output(img, 1590, 912, 500, 262, MSG[(branch - 1) // 2], pop(lt, t_out), 40)


def s_success(img, lt, dur):
    v = "success"; t1, t2, t3, t4 = at(v, "ឈ្មោះអ្នកប្រើ", dur), at(v, "និងពាក្យ", dur), at(v, "បើលទ្ធផល", dur), at(v, "កូដនឹងបង្ហាញ", dur)
    attempt(img, lt, "1. Both Are Correct", "Dara", "1234", 1 if lt > t4 else 0, (('username === "Dara"', "true", t1 + .4), ('password === "1234"', "true", t2 + .4)), 1, t3 + .3, ((3, t4 + .3), (5, t4 + .4)), t4 + .3)


def s_wrong(img, lt, dur):
    v = "wrong"; t1, t2, t3, t4 = at(v, "ត្រឹមត្រូវ", dur), at(v, "ខុស", dur), at(v, "នឹងដំណើរការ", dur), at(v, "ហើយបង្ហាញ", dur)
    attempt(img, lt, "2. Wrong Password", "Dara", "9999", 3 if lt > t3 else 2 if lt > t1 else 0, (('username === "Dara"', "true", t1), ('password !== "1234"', "true", t2)), 3, t3, ((1, t1), (5, t4 + .3)), t4 + .3)


def s_nouser(img, lt, dur):
    v = "nouser"; t1, t2, t3 = at(v, "មិនមែន", dur), at(v, "នឹងដំណើរការ", dur), at(v, "ហើយបង្ហាញ", dur)
    attempt(img, lt, "3. User Not Found", "Bora", "1234", 5 if lt > t2 else 4 if lt > t1 + .5 else 0, (('username === "Dara"', "false", t1),), 5, t2, ((1, t1 + .3), (3, t1 + .5)), t3 + .3)


def s_safe(img, lt, dur):
    v = "safe"; t1, t2, t3 = at(v, "សម្រាប់រៀន", dur), at(v, "ក្នុងគេហទំព័រ", dur), at(v, "មិនត្រូវ", dur); heading(img, "Keep Passwords Safe", 1)
    for x, n, b, t, tb, c in ((490, "For Learning Only", "ok", 0, t1, MINT), (1430, "Real Website", "no", t2, t3, RED)):
        k = 1 if x < 900 else pop(lt, t)
        if not slot(img, x, 530, 860, 660, lt, k, 50): continue
        panel(img, x, 530, 860, 660, k, tint(c, .55), 50)
        if k < .9: continue
        txt(img, n, x, 285, 76, INK); code(img, 'let password = "1234";', x, 480, 780, 190, 56); q = pop(lt, tb)
        if q < 1: ghost(img, x, 720, 190, 190, lt, 95)
        put(img, badge(b, 90), x, 720, q)
    rule(img, lt, "Never put real passwords in your code", t3)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); t = lambda w: at("recap", w, dur) - .1  # noqa: E731
    rows(img, lt, ((t("អែលស៍អ៊ីហ្វ"), "Many Conditions", MINT), (t("សញ្ញា និង"), "Both true", SKY), (t("ហើយ សញ្ញា ឬ"), "At Least One true", LILAC)), ("else if", "&&", "||"))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1 = at("outro", "នៅវីដេអូ", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "switch Statement", W / 2, 260, 116, NAVY); code(img, "switch (day)", W / 2, 470, 940, 190, 110)
        for i, (n, c) in enumerate((("Monday", SKY), ("Tuesday", MINT), ("Wednesday", GOLD))):
            x, tt = 350 + i * 610, t1 + i * .35; arrow(img, W / 2 + (i - 1) * 240, 580, W / 2 + (i - 1) * 480, 675, ease_out(seg(lt, tt - .3, tt)), INK, 16); k = pop(lt, tt)
            if not slot(img, x, 860, 550, 330, lt, k, 46): continue
            panel(img, x, 860, 550, 330, k, tint(c, .45), 46)
            if k > .9: code(img, f"case {i + 1}", x, 800, 400, 140, 84); txt(img, n, x, 945, 70, INK)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"many": MINT, "logic": GOLD, "login": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"today": ["ពិនិត្យលក្ខខណ្ឌច្រើន", "ធ្វើការជាមួយគ្នា", "បង្កើត"], "many": ["អេ។", "ប៊ី។", "ស៊ី។", "ឌី។", "ឬធ្លាក់", "អែលស៍អ៊ីហ្វ"], "syntax": ["អ៊ីហ្វ", "អែលស៍អ៊ីហ្វ", "ចុងក្រោយ"],
        "grades": ["អេ។", "ប៊ី។", "ស៊ី។", "ឌី។", "ប្រឡងធ្លាក់"], "check": ["គឺ false", "ក៏ false"], "stop": ["គឺ true", "ហើយបង្ហាញ"], "fail": ["ដំណើរការ"],
        "order": ["បើយើងដាក់", "ត្រឹមតែ"], "logic": ["សញ្ញាតក្កវិជ្ជា", "ពិនិត្យ"], "and": ["ចូលមើល", "អាយុចាប់ពី", "ហើយត្រូវមាន", "លក្ខខណ្ឌទាំងពីរ"], "andcode": ["true", "false"],
        "or": ["យ៉ាងហោច", "ចុងសប្ដាហ៍", "ឬជាថ្ងៃ", "យើងនឹងបាន"], "orcode": ["true", "វាបង្ហាញ"], "login": ["ដារ៉ា", "មួយ ពីរ"], "success": ["កូដនឹងបង្ហាញ"], "wrong": ["ខុស", "ហើយបង្ហាញ"],
        "nouser": ["មិនមែន", "ហើយបង្ហាញ"], "safe": ["សម្រាប់រៀន", "មិនត្រូវ"], "recap": ["អែលស៍អ៊ីហ្វ", "សញ្ញា និង", "ហើយ សញ្ញា ឬ"], "outro": ["នៅវីដេអូ"]}


def clicks(scene, dur): return []
