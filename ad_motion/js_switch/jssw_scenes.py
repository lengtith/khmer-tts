"""switch statement, part 1 (JavaScript course, lesson 8, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
case = blue, break = red, default = purple in every scene. Helpers: lesson 7 (js_conditions/jsc7_scenes.py).
"""
import functools, json, math, pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_conditions")]
import jsc7_scenes as V  # noqa: E402
from jsc7_scenes import (B, C, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, N, NAVY, NOTE, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, arrow, badge, bob, boxed, code, corner, dim, ease_io, ease_out, ed, ghost, heading, logo, panel,
                         pill, pop, put, rect, rows, rule, seg, slot, tag, tf, tint, txt)

HOLD = {"title": .4, "review": .8, "today": .9, "days": 1.2, "long": 1.2, "problem": 1.2, "idea": 1.1, "syntax": 1.2, "keywords": 1.0, "case": 1.2, "break": 1.1,
        "default": 1.1, "rewrite": 1.2, "check": 1.0, "match": 1.3, "nomatch": 1.3, "strict": 1.4, "recap": 1.3, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
DAYS = (("Monday", "ថ្ងៃចន្ទ ចាប់ផ្ដើមសប្ដាហ៍!", SKY), ("Tuesday", "ថ្ងៃអង្គារ", MINT), ("Wednesday", "ថ្ងៃពុធ កណ្ដាលសប្ដាហ៍!", GOLD), ("Thursday", "ថ្ងៃព្រហស្បតិ៍", ORANGE),
        ("Friday", "ថ្ងៃសុក្រ ជិតចុងសប្ដាហ៍ហើយ!", LILAC))
OFF = "ថ្ងៃឈប់សម្រាក!"
CHAIN = [s for i, (d, m, _) in enumerate(DAYS) for s in (f'{"} else " if i else ""}if (day === "{d}") {{', f'  console.log("{m}");')] + ["} else {", f'  console.log("{OFF}");', "}"]
SWITCH = ["switch (day) {"] + [s for d, m, _ in DAYS for s in (f'  case "{d}":', f'    console.log("{m}");', "    break;")] + ["  default:", f'    console.log("{OFF}");', "}"]
FORM = ["switch (value) {", "  case value1:", "    // Code A", "    break;", "  case value2:", "    // Code B", "    break;", "  default:", "    // Code C", "}"]

# Real times (s) of phrases in the recording, read from its pauses: scene -> (length of that wav, ((phrase, second), ...)).
# Used only while the voice has that length. A new take falls back to the letter count.
SYNC = {"title": (4.520, (("ស្វាគមន៍", 2.24),)),
        "today": (6.870, (("ស្វីច", 2.02), ("វាជួយ", 2.71),)),
        "days": (5.610, (("និងបង្ហាញ", 2.89), ("សម្រាប់", 4.76),)),
        "long": (7.200, (("យើងត្រូវ", 2.02), ("ថ្ងៃអង្គារ", 4.90), ("រហូត", 6.12),)),
        "problem": (8.320, (("ប៉ុន្តែ", 1.89), ("ហើយយើង", 5.56),)),
        "idea": (7.910, (("យកតម្លៃ", 0.83), ("ពេលរក", 4.35),)),
        "syntax": (8.080, (("បន្ទាប់មក", 1.59), ("សម្រាប់", 4.65), ("គឺយើង", 5.88),)),
        "keywords": (5.760, (("ខេស", 3.74), ("ប្រេក", 4.47), ("និង ឌី", 4.93),)),
        "case": (10.240, (("ចាវ៉ា", 2.32), ("ជាមួយ", 4.53), ("បើដូចគ្នា", 6.99),)),
        "break": (7.500, (("គឺយើង", 0.73), ("ប្រេក ត្រូវ", 4.93), ("ត្រូវបាន", 5.19),)),
        "default": (5.650, (("វាដំណើរការ", 1.72),)),
        "rewrite": (7.520, (("យើងសរសេរអថេរ", 4.71),)),
        "check": (7.690, (("ចាវ៉ា", 1.97), ("ពិនិត្យ", 2.95), ("ខេស ថ្ងៃចន្ទ", 4.13), ("ខេស ថ្ងៃអង្គារ", 5.89),)),
        "match": (9.280, (("ដូច្នេះ", 3.34), ("កូដនឹង", 3.99), ("ហើយ", 7.18), ("ប្រេក", 7.51),)),
        "nomatch": (8.640, (("ហើយបង្ហាញ", 7.04),)),
        "strict": (6.880, (("ស្វីច", 0.89), ("ដូច្នេះ", 3.64), ("ទាំងតម្លៃ", 4.19), ("ត្រូវតែ", 5.90),)),
        "recap": (10.340, (("ស្វីច", 0.83), ("ប្រៀបធៀប", 1.23), ("ប្រេក", 3.83), ("មាននាទីបញ្ឈប់", 4.15), ("ហើយ", 5.73), ("ពេលដែល", 7.64),)),
        "outro": (6.300, (("ប្រេក", 1.19), ("តើនឹង", 1.55), ("យើងនឹង", 2.96), ("ជួបគ្នា", 4.99),))}


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase`: letters before it, between the measured times of SYNC."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    n, voice = vo.index(phrase), max(.5, dur - lead - PAD - HOLD.get(scene, 0.0)); length, marks = SYNC.get(scene, (0, ()))
    pts = [(0, 0.0)] + ([(vo.index(p), s) for p, s in marks] if abs(voice - length) < .03 else []) + [(len(vo), voice)]
    a, b = next((a, b) for a, b in zip(pts, pts[1:]) if a[0] <= n <= b[0])
    return lead + a[1] + (n - a[0]) / (b[0] - a[0]) * (b[1] - a[1])


def parts(s, com):
    return [(t, (255, 140, 190) if t in ("if", "else", "switch", "case", "break", "default") and not com else c) for t, c in N.parts(s, com)]


C.parts = parts


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def _dial():
    p = P(300, 300); p.el(150, 150, 140, 140, STEEL, 8).el(150, 150, 104, 104, WHITE, 7)
    for a in range(0, 360, 45): p.el(150 + 122 * math.cos(math.radians(a)), 150 + 122 * math.sin(math.radians(a)), 9, 9, INK, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def _knob():
    p = P(300, 300); p.rr((60, 118, 244, 182), 32, NAVY, 0).poly([(226, 104), (280, 150), (226, 196)], NAVY, 0).el(150, 150, 20, 20, NOTE, 0); return p.done()


def dial(img, x, y, ang, s=1.0):
    """Selector switch; the knob points `ang` degrees up from the right."""
    put(img, _dial(), x, y, s); put(img, _knob(), x, y, s, rot=ang)


@functools.lru_cache(maxsize=None)
def stop():
    p = P(300, 300); o = lambda r: [(150 + r * math.cos(math.radians(22.5 + 45 * i)), 150 + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]  # noqa: E731
    p.poly(o(145), INK, 0).poly(o(136), RED, 0).poly(o(122), WHITE, 0).poly(o(114), RED, 0); im = p.done(); put(im, B.text("STOP", 78, WHITE), 150, 148); return im


@functools.lru_cache(maxsize=None)
def compare():
    p = P(340, 300); p.rr((10, 70, 140, 230), 26, SKY, 7).rr((200, 70, 330, 230), 26, SKY, 7).rr((104, 84, 236, 216), 66, NAVY, 0).rr((136, 124, 204, 142), 9, NOTE, 0).rr((136, 160, 204, 178), 9, NOTE, 0); return p.done()


@functools.lru_cache(maxsize=None)
def tray():
    """The box for everything that matched nothing."""
    p = P(340, 300); p.rr((90, 20, 250, 190), 18, WHITE, 7)
    for y in (58, 88): p.rr((116, y, 224, y + 12), 6, STEEL, 0)
    p.poly([(16, 130), (90, 130), (112, 180), (228, 180), (250, 130), (324, 130), (324, 284), (16, 284)], LILAC, 8); im = p.done(); put(im, B.text("Other", 62, INK), 170, 232); return im


ICON = {"case": (compare, SKY, "Compare"), "break": (stop, RED, "Stop"), "default": (tray, LILAC, "No Match")}


def output(img, x, y, w, h, say, k, size=54):
    panel(img, x, y, w, h, 1, (16, 22, 42), 34); txt(img, "Output", x - w / 2 + 100, y - h / 2 + 42, 38, (150, 165, 200), 1, "Medium")
    if say: txt(img, say, x, y + 24, size, GREEN, k)


def scroll(img, x, y, w, h, lines, size, gap, top, hot=None):
    """Code window that shows the part of a long program from line `top` (may be 3.5). -> x of the text, y of every line."""
    C.window(img, x, y, w, h, 1, "lesson.js"); x0, a, b = x - w / 2 + 120, y - h / 2 + 74, y + h / 2 - 16; ys = [a + gap * (i - top + .55) for i in range(len(lines))]
    lay, n = Image.new("RGBA", (W, H), (0, 0, 0, 0)), len(NOTES)
    for i, s in enumerate(lines):
        if not a - gap < ys[i] < b + gap: continue
        if i == hot: rect(lay, x, ys[i], w - 36, gap * .88, C.HOT, 14, 0)
        txt(lay, str(i + 1), x - w / 2 + 62, ys[i], int(size * .72), STEEL); C.cs(lay, s, x0, ys[i], size)
    NOTES[n:] = [q for q in NOTES[n:] if q[1][1] >= a - 4 and q[1][3] <= b + 4]
    box = (int(x - w / 2), int(a), int(x + w / 2), int(b)); img.alpha_composite(lay.crop(box), box[:2])
    if len(lines) * gap > b - a: t = (b - a - 20) * (b - a) / (len(lines) * gap); rect(img, x + w / 2 - 14, a + 10 + t / 2 + (b - a - 20 - t) * top / (len(lines) - (b - a) / gap), 10, t, STEEL, 5, 0)
    return x0, ys


VIEW = (645, 605, 1130, 890, 43, 80)      # the switch program: 10 lines of 20 are visible


def program(img, lt, head, day, top, hot, res, out="", to=9e9, box=(), run=None):
    """Switch program on the left; every case with its answer and the output on the right. res = {row: (word, time)}, row 5 = default."""
    heading(img, head, 1); ls = [f'let day = "{day}";'] + SWITCH; x0, ys = scroll(img, *VIEW[:4], ls, *VIEW[4:], top, hot)
    seen = lambda i: 215 < ys[i] < 1010  # noqa: E731
    for i, a, n, t, c in box: boxed(img, x0, ys[i], VIEW[4], ls[i], a, n, t, lt, c) if seen(i) else None
    if run and seen(run[0]): tag(img, "Run", ys[run[0]], run[1], lt, 1085)
    for i, (n, c) in enumerate([(d, c) for d, _, c in DAYS] + [("default", LILAC)]):
        y = 206 + i * 98; v, t = res.get(i, (None, 9e9)); on = lt > t; good = v in ("Match", "Run")
        panel(img, 1555, y, 650, 84, 1, tint(MINT if good else RED, .55) if on else tint(STEEL, .6), 26); put(img, B.box(34, 56, 12, c, shadow=0), 1275, y)
        w = K.code_spr(n, 50, INK).width; K.code(img, n, 1316 + w / 2, y - 2, 50, INK); q = pop(lt, t)
        if q < 1: ghost(img, 1755, y, 170, 62, lt, 31)
        if v: pill(img, v, 1755, y, 36, MINT if good else RED, INK if good else WHITE, q)
    output(img, 1555, 905, 650, 250, out, pop(lt, to))


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 08 - PART 1", W / 2, 115, 50, NAVY)
    txt(img, "switch Statement", W / 2, 270, 132, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ការជ្រើសរើសជម្រើសច្រើន ក្នុង JavaScript", W / 2, 405, 62, PINK)
    for i, (s, c, z) in enumerate((("switch", GOLD, 84), ("case", SKY, 96), ("break", RED, 90), ("default", LILAC, 78))):
        hop = 38 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0; x, y = 285 + i * 450, 760 + bob(lt, i, 5) - hop
        panel(img, x, y, 410, 450, 1, tint(c, .4), 46)
        if i: put(img, ICON[s][0](), x, y - 75, .82)
        else: dial(img, x, y - 75, 40 * math.sin(lt * 1.6), .84)
        rect(img, x, y + 140, 360, 124, SKYBG, 30, 6); C.ccs(img, s, x, y + 138, z)


def s_review(img, lt, dur):
    heading(img, "Previous Lesson", 1)
    for i, (s, n, cue, c, z) in enumerate((("if", "First", "អ៊ីហ្វ", MINT, 150), ("else if", "Next", "អែលស៍អ៊ីហ្វ", GOLD, 100), ("else", "Last", "និង អែលស៍", RED, 140))):
        x, k = 340 + i * 620, pop(lt, at("review", cue, dur) - .1)
        if not slot(img, x, 510, 560, 600, lt, k, 50): continue
        panel(img, x, 510, 560, 600, k, tint(c, .45), 50)
        if k > .9: rect(img, x, 440, 480, 320, SKYBG, 40, 6); C.ccs(img, s, x, 436, z); txt(img, n, x, 705, 84, INK)
    rule(img, lt, "JavaScript Can Decide", at("review", "ចាវ៉ាស្គ្រីប", dur))


def s_today(img, lt, dur):
    t0, t1, t2 = at("today", "ស្វីច", dur), at("today", "ស្អាត", dur), at("today", "ងាយស្រួល", dur); heading(img, "Today's Lesson", 1); k = pop(lt, t0 - .1)
    if slot(img, W / 2, 440, 1640, 500, lt, k, 50):
        panel(img, W / 2, 440, 1640, 500, k, tint(GOLD, .5), 50)
        if k > .9: dial(img, 440, 440, 45 * math.cos((lt - t0) * 1.8), 1.25); code(img, "switch", 1200, 440, 960, 330, 210, 1, 44)
    for x, s, t, c in ((540, "Clean", t1, MINT), (1380, "Easy to Read", t2, SKY)):
        k = pop(lt, t)
        if not slot(img, x, 865, 800, 230, lt, k, 46): continue
        panel(img, x, 865, 800, 230, k, tint(c, .45), 46)
        if k > .9: txt(img, s, x + 50, 865, 80, INK); put(img, badge("ok", 56), x - 300, 865)


def s_days(img, lt, dur):
    t0, t1 = at("days", "ថ្ងៃក្នុងសប្ដាហ៍", dur), at("days", "សារខុសៗគ្នា", dur); heading(img, "A Message for Each Day", 1)
    for i, (d, m, c) in enumerate(DAYS):
        y, k, q = 260 + i * 168, pop(lt, t0 + i * .18), pop(lt, t1 + i * .22)
        if slot(img, 410, y, 600, 144, lt, k): panel(img, 410, y, 600, 144, k, tint(c, .3), 40); txt(img, d, 410, y - 2, 80, INK) if k > .9 else None
        arrow(img, 735, y, 850, y, ease_out(seg(lt, t1 + i * .22 - .25, t1 + i * .22)), INK, 14)
        if slot(img, 1335, y, 930, 144, lt, q): panel(img, 1335, y, 930, 144, q, (16, 22, 42), 40); txt(img, m, 1335, y, 66, GREEN) if q > .9 else None


def chain(img, lt, tt, hot=None):
    """The long if / else if program; each condition is typed at tt[i], else at tt[5]."""
    ls = [('let day = "Monday";', 1.0)] + [(s, seg(lt, tt[i // 2 if i < 10 else 5] + (i % 2 if i < 10 else i - 10) * .22, tt[i // 2 if i < 10 else 5] + (i % 2 if i < 10 else i - 10) * .22 + .4)) for i, s in enumerate(CHAIN)]
    return ed(img, 660, 605, 1160, 890, ls, 40, 55, hot=hot)


def s_long(img, lt, dur):
    v = "long"; e = at(v, "រហូតដល់ថ្ងៃសុក្រ", dur); tt = [at(v, "ថ្ងៃចន្ទ", dur), at(v, "ថ្ងៃអង្គារ", dur), at(v, "ថ្ងៃពុធ", dur), e, e + .6, e + 1.2]; heading(img, "One Condition for Each Day", 1); n = sum(lt > t for t in tt)
    chain(img, lt, tt, None if not n else 2 * n - 1)
    for i, (d, _, c) in enumerate(DAYS + (("else", "", STEEL),)):
        y, k = 235 + i * 148, pop(lt, tt[i])
        if not slot(img, 1570, y, 620, 126, lt, k, 34): continue
        panel(img, 1570, y, 620, 126, k, tint(c, .4), 34)
        if k > .9: txt(img, d if i < 5 else "Other Days", 1610, y - 2, 64, INK); txt(img, str(i + 1), 1320, y - 2, 64, INK)


def s_problem(img, lt, dur):
    v = "problem"; t0, t1, t2 = at(v, "ដំណើរការ", dur), at(v, "មើលទៅ", dur), at(v, "អថេរដដែល", dur); heading(img, "Works, but Too Long", 1); x0, ys = chain(img, lt, [-9] * 6)
    for i in range(5): boxed(img, x0, ys[1 + 2 * i], 40, CHAIN[2 * i], 11 if i else 4, 7, t2 + i * .3, lt, RED)
    for y, h, t, c, b, s in ((280, 230, t0, MINT, "ok", "It Works"), (540, 230, t1, GOLD, "no", "Too Long")):
        k = pop(lt, t)
        if not slot(img, 1570, y, 620, h, lt, k, 44): continue
        panel(img, 1570, y, 620, h, k, tint(c, .45), 44)
        if k > .9: put(img, badge(b, 56), 1370, y); txt(img, s, 1625, y - 2, 78, INK)
    k = pop(lt, t2)
    if slot(img, 1570, 860, 620, 350, lt, k, 44):
        panel(img, 1570, 860, 620, 350, k, tint(RED, .55), 44)
        if k > .9: code(img, "day ===", 1570, 785, 500, 140, 90); txt(img, f"{min(5, 1 + int(max(0, lt - t2) / .3))} times", 1570, 950, 96, INK)


def s_idea(img, lt, dur):
    v = "idea"; t0, t1, t2, t3 = at(v, "តម្លៃតែមួយ", dur), at(v, "ជម្រើសជាច្រើន", dur), at(v, "រកឃើញ", dur), at(v, "ដំណើរការ", dur); heading(img, "1 Value, Many Choices", 1); yy = [265 + i * 215 for i in range(4)]; k = pop(lt, t0 - .1)
    if slot(img, 340, 590, 540, 380, lt, k, 50):
        panel(img, 340, 590, 540, 380, k, tint(GOLD, .4), 50)
        if k > .9: txt(img, "Value", 340, 485, 80, INK); code(img, '"Wednesday"', 340, 640, 480, 170, 66)
    ang = lambda i: math.degrees(math.atan2(590 - yy[i], 1210 - 830))  # noqa: E731
    st = (t2 - t1) / 3; p = min(2, max(0, (lt - t1 - .5) / max(.4, st))); i = int(min(1.999, p)); f = ease_io(min(1, (p - i) * 1.8)); a = ang(i) + (ang(i + 1) - ang(i)) * f if lt > t1 else ang(0)
    arrow(img, 625, 590, 690, 590, ease_out(seg(lt, t0 + .2, t0 + .5)), INK, 14); dial(img, 850, 590, a, 1.0)
    for j, y in enumerate(yy):
        d, _, c = DAYS[j]; k, hit = pop(lt, t1 + j * .15), j == 2 and lt > t2
        if not slot(img, 1470, y, 760, 185, lt, k, 44): continue
        panel(img, 1470, y, 760, 185, k, MINT if hit else tint(c, .55), 44)
        if k > .9: txt(img, d, 1430 if hit else 1470, y - 2, 74 if hit else 84, INK); (put(img, badge("ok", 50), 1155, y, pop(lt, t2)), pill(img, "Run", 1748, y, 50, NAVY, WHITE, pop(lt, t3))) if hit else None


def s_syntax(img, lt, dur):
    v = "syntax"; t0, t1, t2, t3 = at(v, "ស្វីច", dur), at(v, "ដាក់តម្លៃ", dur), at(v, "ជម្រើសទាំងអស់", dur), at(v, "សញ្ញាដង្កៀប", dur); heading(img, "How to Write switch", 1); z = 108; ls = ["switch (value) {", "  // choices", "}"]
    x0, ys = ed(img, W / 2, 465, 1500, 590, ls, z, 165, hot=1 if t2 < lt < t3 else None); boxed(img, x0, ys[0], z, ls[0], 0, 6, t0, lt, NOTE); boxed(img, x0, ys[0], z, ls[0], 7, 7, t1, lt, MINT)
    boxed(img, x0, ys[0], z, ls[0], 15, 1, t3, lt, SKY); boxed(img, x0, ys[2], z, ls[2], 0, 1, t3, lt, SKY)
    for x, s, n, t, c in ((560, "( )", "Value to Check", t1, MINT), (1360, "{ }", "All Choices", t2, SKY)):
        k = pop(lt, t)
        if not slot(img, x, 905, 760, 210, lt, k, 44): continue
        panel(img, x, 905, 760, 210, k, tint(c, .45), 44)
        if k > .9: code(img, s, x - 245, 905, 210, 150, 80); txt(img, n, x + 118, 903, 58, INK)


def s_keywords(img, lt, dur):
    heading(img, "3 Keywords", 1, 84)
    for i, (s, cue) in enumerate((("case", "ខេស"), ("break", "ប្រេក"), ("default", "ឌីហ្វលត៍"))):
        x, k = 340 + i * 620, pop(lt, at("keywords", cue, dur) - .1); ic, c, n = ICON[s]
        if k < .5: ghost(img, x, 610, 560, 800, lt, 50); put(img, badge("q", 90), x, 610 + bob(lt, i, 8), 1, ease_out(seg(lt, 0, .3)))
        if k <= .01: continue
        panel(img, x, 610, 560, 800, k, tint(c, .5), 50)
        if k > .9: rect(img, x, 345, 480, 190, SKYBG, 40, 6); C.ccs(img, s, x, 342, 98); put(img, ic(), x, 635, 1.15); txt(img, n, x, 915, 84, INK)


def part(img, lt, key, t, hot, marks):
    """The syntax with one keyword explained: code on the left, its card on the right. marks = (line, first letter, letters, time)."""
    ic, c, n = ICON[key]; heading(img, key, 1, 92); x0, ys = ed(img, 620, 605, 1080, 890, FORM, 56, 80, hot=hot)
    for i, a, m, tm in marks: boxed(img, x0, ys[i], 56, FORM[i], a, m, tm, lt, c)
    k = pop(lt, t)
    if slot(img, 1535, 605, 690, 890, lt, k, 50): panel(img, 1535, 605, 690, 890, k, tint(c, .5), 50)
    if k > .9: put(img, ic(), 1535, 350, 1.15); txt(img, n, 1535, 600, 104, INK)
    return ys, k > .9


def s_case(img, lt, dur):
    v = "case"; t1, t2, t3 = at(v, "ប្រៀបធៀប", dur), at(v, "បើដូចគ្នា", dur), at(v, "ដំណើរការ", dur); ys, on = part(img, lt, "case", .15, 2 if lt > t3 else 1 if lt > t1 else None, ((1, 2, 4, .3), (4, 2, 4, .5)))
    tag(img, "Run", ys[2], t3, lt, 1080)
    if not on: return
    k = pop(lt, t1)
    if k < 1: ghost(img, 1535, 770, 620, 140, lt, 34)
    code(img, "value === value1", 1535, 770, 620, 140, 58, k); tf(img, "true", 1535, 935, 66, pop(lt, t2), lt)


def s_break(img, lt, dur):
    v = "break"; t1, t2, t3 = at(v, "បញ្ឈប់", dur), at(v, "បន្ទាប់ពីកូដ", dur), at(v, "ត្រូវបានដាក់", dur); ys, on = part(img, lt, "break", .15, 3 if lt > t3 or lt < t2 else 2, ((3, 4, 6, .3), (6, 4, 6, t3 + .3)))
    if not on: return
    for i, (s, t, c) in enumerate((("Run Code A", t2, MINT), ("Leave switch", t2 + 1.0, RED))):
        y, k = 745 + i * 200, pop(lt, t)
        if slot(img, 1535, y, 580, 120, lt, k, 60): pill(img, s, 1535, y, 64, c, INK if i == 0 else WHITE, k)
    arrow(img, 1535, 812, 1535, 878, ease_out(seg(lt, t2 + .7, t2 + 1.0)), INK, 14)


def s_default(img, lt, dur):
    v = "default"; t1, t2, t3 = at(v, "អែលស៍", dur), at(v, "វាដំណើរការ", dur), at(v, "គ្មាន", dur); ys, on = part(img, lt, "default", .15, 8 if lt > t2 else 7, ((7, 2, 7, .3),)); tag(img, "Run", ys[8], t2, lt, 1080)
    for i in (1, 2, 3, 4, 5, 6): dim(img, ys, i, t3 + i * .06, lt, 1080, 80)
    if not on: return
    k = pop(lt, t1)
    if slot(img, 1535, 835, 580, 260, lt, k, 44):
        code(img, "", 1535, 835, 580 * k, 260 * k, 60, 1, 44)
        if k > .9: txt(img, "Like", 1385, 832, 76, WHITE); C.ccs(img, "else", 1635, 832, 110)


def s_rewrite(img, lt, dur):
    v = "rewrite"; t0, t1, t2 = at(v, "ដោយប្រើ", dur), at(v, "យើងសរសេរអថេរ", dur), at(v, "តែម្ដង", dur); heading(img, "Rewrite with switch", 1); a = max(.9, t0 - 2.4)
    top = 10 * (ease_io(seg(lt, a, t1 - .9)) - ease_io(seg(lt, t1 - .7, t1 + .2))); ls = ['let day = "Monday";'] + SWITCH; x0, ys = scroll(img, 645, 605, 1130, 890, ls, 43, 80, top, 1 if lt > t1 else None)
    if lt > t1 + .2: boxed(img, x0, ys[1], 43, ls[1], 7, 5, t1 + .2, lt, MINT)
    for y, s, n, t, c, b in ((390, "if / else if", "day: 5 times", 0, RED, "no"), (820, "switch", "day: only once", t2, MINT, "ok")):
        k = 1 if t == 0 else pop(lt, t)
        if not slot(img, 1555, y, 650, 390, lt, k, 50): continue
        panel(img, 1555, y, 650, 390, k, tint(c, .5), 50)
        if k > .9: code(img, s, 1555, y - 75, 560, 160, 64); txt(img, n, 1595, y + 95, 62, INK); put(img, badge(b, 44), 1290, y + 97)


def s_check(img, lt, dur):
    v = "check"; t0, t1, t2, t3 = at(v, "ថ្ងៃពុធ", dur), at(v, "ពិនិត្យ", dur), at(v, "ថ្ងៃចន្ទ", dur), at(v, "ថ្ងៃអង្គារ", dur); a, b = at(v, "មិនដូច។ ខេស", dur), at(v, "ក៏មិនដូច", dur)
    program(img, lt, "Check from Top to Bottom", "Wednesday", 0, 5 if lt > t3 else 2 if lt > t2 else 1 if lt > t1 else 0, {0: ("No", a), 1: ("No", b)}, box=((0, 10, 11, t0, NOTE),))


def s_match(img, lt, dur):
    v = "match"; t0, t1, t2, t3, t4 = at(v, "ថ្ងៃពុធ", dur), at(v, "គឺដូចគ្នា", dur), at(v, "កូដនឹង", dur), at(v, "ថ្ងៃពុធ កណ្ដាល", dur), at(v, "ប្រេក", dur)
    program(img, lt, "Stop at the Match", "Wednesday", 5 * ease_io(seg(lt, .2, max(.9, t0))), 10 if lt > t4 else 9 if lt > t2 else 8 if lt > t0 else 5, {0: ("No", -9), 1: ("No", -9), 2: ("Match", t1)}, DAYS[2][1], t3,
            box=((8, 7, 11, t1, MINT), (10, 4, 6, t4, RED)), run=(8, t2)); put(img, stop(), 1085, 900, .62 * pop(lt, t4 + .3))


def s_nomatch(img, lt, dur):
    v = "nomatch"; t0, t1, t2, t3 = at(v, "ថ្ងៃអាទិត្យ", dur), at(v, "មិនមាន ខេស", dur), at(v, "ឌីហ្វលត៍", dur), at(v, "ហើយបង្ហាញ", dur); st = (t2 - t1 - .2) / 5; tt = [t1 + st * i for i in range(5)]; n = sum(lt > t for t in tt)
    program(img, lt, "When Nothing Matches", "Sunday", 10 * ease_io(seg(lt, t1 + .2, t2 - .2)), 18 if lt > t2 + .5 else 17 if lt > t2 - .1 else 3 * n - 1 if n else 0, {**{i: ("No", t) for i, t in enumerate(tt)}, 5: ("Run", t2)}, OFF, t3 + .3,
            box=((0, 10, 8, t0, NOTE), (17, 2, 7, t2, LILAC)), run=(17, t2 + .5))


def s_strict(img, lt, dur):
    v = "strict"; t0, t1, t2, t3 = at(v, "សញ្ញាស្មើ", dur), at(v, "ទាំងតម្លៃ", dur), at(v, "ប្រភេទទិន្នន័យ", dur), at(v, "ត្រូវតែ", dur); heading(img, "switch Uses ===", 1, 84); o = 1 - ease_io(seg(lt, t1 - .35, t1 - .1))
    if o > .02: code(img, "value === case", W / 2, 520, 1500, 420, 150, o, 50); boxed(img, W / 2 - 7 * 150 * C.CW, 520, 150, "value === case", 6, 3, t0, lt, NOTE) if o > .99 else None
    for x, a, b, r, w, t, c, ty in ((490, "1", "1", "Match", "ok", t1, MINT, ("Number", "Number")), (1430, '"1"', "1", "No Match", "no", t2, RED, ("String", "Number"))):
        k = pop(lt, t)
        if lt < t1 - .1 or not slot(img, x, 520, 860, 660, lt, k, 50): continue
        panel(img, x, 520, 860, 660, k, tint(c, .55), 50)
        if k < .9: continue
        for dx, h, s, y in ((-215, "Value", a, ty[0]), (215, "case", b, ty[1])): txt(img, h, x + dx, 262, 60, INK); code(img, s, x + dx, 415, 300, 200, 130); txt(img, y, x + dx, 568, 64, INK)
        txt(img, "=", x, 412, 110, INK) if w == "ok" else K.code(img, "≠", x, 412, 110, INK); q = pop(lt, t + .7)
        if q < 1: ghost(img, x, 735, 560, 140, lt, 70)
        pill(img, r, x + 40, 735, 76, MINT if w == "ok" else RED, INK if w == "ok" else WHITE, q); put(img, badge(w, 52), x - 270, 735, q)
    rule(img, lt, "Same Value and Same Type", t3)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); t = lambda w: at("recap", w, dur) - .1  # noqa: E731
    rows(img, lt, ((t("ខេស នីមួយៗ"), "Compare", SKY), (t("ប្រេក"), "Stop", RED), (t("ឌីហ្វលត៍"), "No Match", LILAC)), ("case", "break", "default"))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1 = at("outro", "ប្រេក", dur); pill(img, "NEXT: PART 2", W / 2, 115, 50, NAVY); txt(img, "What If We Forget break?", W / 2, 255, 104, NAVY)
        ls = ['case "Monday":', '  console.log("ថ្ងៃចន្ទ");', "", 'case "Tuesday":', '  console.log("ថ្ងៃអង្គារ");']; _, ys = ed(img, 700, 685, 1200, 690, ls, 64, 112); k = pop(lt, t1)
        if k < 1: ghost(img, 720, ys[2], 640, 92, lt, 46)
        pill(img, "No break?", 720, ys[2], 54, RED, WHITE, k); panel(img, 1610, 685, 480, 690, 1, tint(RED, .55), 50); put(img, stop(), 1610, 560 + bob(lt, 0, 6), 1.2); q = pop(lt, t1 + .3)
        if q < 1: ghost(img, 1610, 880, 200, 200, lt, 100)
        put(img, badge("q", 90), 1610, 880, q); return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"days": MINT, "idea": GOLD, "keywords": SKY, "rewrite": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["អ៊ីហ្វ", "អែលស៍អ៊ីហ្វ", "និង អែលស៍", "ចាវ៉ាស្គ្រីប"], "today": ["ស្វីច", "ស្អាត", "ងាយស្រួល"], "days": ["ថ្ងៃក្នុងសប្ដាហ៍", "សារខុសៗគ្នា"], "long": ["ថ្ងៃចន្ទ", "ថ្ងៃអង្គារ", "ថ្ងៃពុធ", "រហូតដល់ថ្ងៃសុក្រ"],
        "problem": ["ដំណើរការ", "មើលទៅ", "អថេរដដែល"], "idea": ["តម្លៃតែមួយ", "ជម្រើសជាច្រើន", "រកឃើញ", "ដំណើរការ"], "syntax": ["ដាក់តម្លៃ", "ជម្រើសទាំងអស់"], "keywords": ["ខេស", "ប្រេក", "ឌីហ្វលត៍"],
        "case": ["ប្រៀបធៀប", "បើដូចគ្នា", "ដំណើរការ"], "break": ["បន្ទាប់ពីកូដ"], "default": ["អែលស៍", "វាដំណើរការ"], "rewrite": ["តែម្ដង"], "check": ["មិនដូច។ ខេស", "ក៏មិនដូច"], "match": ["គឺដូចគ្នា", "ថ្ងៃពុធ កណ្ដាល", "ប្រេក"],
        "nomatch": ["ឌីហ្វលត៍", "ហើយបង្ហាញ"], "strict": ["ទាំងតម្លៃ", "ប្រភេទទិន្នន័យ", "ត្រូវតែ"], "recap": ["ខេស នីមួយៗ", "ប្រេក", "ឌីហ្វលត៍"], "outro": ["ប្រេក"]}


def clicks(scene, dur): return []
