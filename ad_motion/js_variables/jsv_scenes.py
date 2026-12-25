"""Variables in JavaScript (JavaScript course, lesson 3, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
One picture carries the lesson: the storage box (vbox) = a variable, its label = the name, the card inside = the value.
Helpers come from lesson 1 (js_programming/jsp_scenes.py) and lesson 2 (js_intro/jsi_scenes.py: browser, cursor...).
"""
import functools, json, math, pathlib, re, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_intro"), str(D.parent / "js_programming")]
import jsi_scenes as J  # noqa: E402
import jsp_scenes as K  # noqa: E402
from jsp_scenes import (B, DARK, LEAD, NAVY, P, PAD, RED, YEL, H, STEEL, W, arrow, art, badge, bob, bubble, corner, face, gear,  # noqa: E402,F401
                        ghost, heading, logo, monitor, panel, person, pill, table, txt, window)
from jsi_scenes import browser, button, cursor, press, rect, site, typed  # noqa: E402
from bright_theme import GOLD, INK, LILAC, MINT, ORANGE, SKY, WHITE, ease_io, ease_out, pop, put, seg  # noqa: E402

HOLD = {"title": .3, "review": .9, "today": .4, "name_box": .6, "recall": .6, "kinds": .8, "use_let": .8, "examples": 1.0, "syntax": .8, "syntax_value": 1.0,
        "code_box": .8, "log": 1.0, "change": 1.0, "why": .5, "two_words": .5, "let_ok": .9, "const_no": 1.1, "rule": 1.0, "game": .6,
        "game_code": 1.1, "memory": .8, "naming": .3, "good": .9, "bad": .9, "readable": .9, "recap": 1.2, "foundation": .5, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
PINK, GREEN, KRAFT, KRAFT_D = (254, 16, 112), (150, 240, 205), (226, 170, 110), (120, 78, 50)
DARA, SOPHEA = '"Dara"', '"Sophea"'


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- code
CW = .602                        # letter width of the code font / size
TOK = re.compile(r'//.*|"[^"]*"?|\b(?:let|const)\b|\b\d[\d.]*\b|\w+|\s+|.')


def tcol(t):
    if t.startswith("//"): return (135, 150, 180)
    if t.startswith('"'): return GREEN
    if t in ("let", "const"): return (255, 140, 190)
    if t[0].isdigit() and not t[-1].isalpha(): return (255, 214, 110)
    if t in ("console", "log"): return (150, 205, 255)
    return WHITE


def src(img, s, x, y, size, k=1.0, light=False):
    """One coloured code line, left edge x. light = for white cards."""
    if not s or k <= .01: return
    i = 0
    for t in TOK.findall(s):
        c = tcol(t)
        if light: c = {WHITE: INK, GREEN: (20, 140, 100), (255, 140, 190): (200, 20, 100), (255, 214, 110): (190, 100, 0)}.get(c, NAVY)
        if t.strip():
            sp = K.code_spr(t, size, c); put(img, sp, x + (i * size * CW - 4 + sp.width / 2) * 1, y, k)
        i += len(t)
    w = len(s.rstrip()) * size * CW; K.note(s, x + w / 2, y, w, size * .9, k, "mono")


def caret(img, s, x, y, size, lt):
    if int(lt * 3) % 2 == 0: rect(img, x + len(s) * size * CW + 5, y, 6, size * 1.1, WHITE, 1, 0)


def editor(img, x, y, w, h, lines, size=50, gap=100, hot=None, k=1.0, title="lesson.js", nums=True):
    """Code window; lines = text or None (not typed yet); hot = index of the lit line."""
    window(img, x, y, w, h, k, title)
    if k < .95: return
    x0 = x - w / 2 + (105 if nums else 50); y0 = y - h / 2 + 130
    if hot is not None: rect(img, x, y0 + hot * gap, w - 36, gap * .86, (58, 76, 118), 14, 0)
    for i, s in enumerate(lines):
        if nums: txt(img, str(i + 1), x - w / 2 + 55, y0 + i * gap, int(size * .72), STEEL)
        if s: src(img, s, x0, y0 + i * gap, size)


def output(img, x, y, w, h, s, k=1.0, col=GREEN):
    panel(img, x, y, w, h, k, DARK, 26)
    if k > .7: txt(img, "Output", x - w / 2 + 95, y - h / 2 + 38, 32, (150, 165, 200), 1, "Medium")
    if s and k > .7: K.code(img, s, x, y + 22, 72, col, 1)


# ---------------------------------------------------------------- the storage box
@functools.lru_cache(maxsize=None)
def _front(w, h, col):
    im = B.box(w, h, 20, col).copy(); d = ImageDraw.Draw(im)
    d.rectangle((w // 2 - 34, 6, w // 2 + 34, int(h * .2)), fill=tuple(int(c * .84) for c in col) + (255,)); return im


@functools.lru_cache(maxsize=None)
def _back(w):
    p = P(w + 90, 130)
    p.poly([(45, 124), (8, 34), (w // 2 + 20, 20), (w + 82, 34), (w + 45, 124)], KRAFT_D, 6); return p.done()


@functools.lru_cache(maxsize=None)
def padlock(s=1.0):
    p = P(130, 150)
    p.arc((33, 12, 97, 96), 180, 360, INK, 16); p.line([(41, 54), (41, 76)], INK, 16).line([(89, 54), (89, 76)], INK, 16)
    p.rr((14, 66, 116, 140), 16, GOLD).el(65, 96, 10, fill=INK, ow=0).line([(65, 98), (65, 120)], INK, 8); return p.done()


@functools.lru_cache(maxsize=None)
def card(s, size=62, col=WHITE):
    """Value card: the text sits in the upper part, the lower part disappears in the box."""
    w = max(150, int(len(s) * size * CW) + 70); im = B.box(w, 210, 20, col, shadow=6).copy()
    put(im, K.code_spr(s, size, {'"': (20, 140, 100)}.get(s[0], (190, 100, 0) if s[0].isdigit() else INK)), w / 2, 66); return im


def vbox(img, x, y, label="", items=(), s=1.0, k=1.0, col=KRAFT, lock=False):
    """Box with its front centred at (x, y), 380 x 230 at s = 1. items = (text, drop 0..1, out 0..1) value cards."""
    if k <= .01: return
    z = s * k; w, h = 380, 230
    put(img, _back(w), x, y - (h / 2 + 34) * z, z)
    for t, drop, out in items:
        if drop <= 0 or out >= 1: continue
        e = ease_io(drop); yy = y - (h / 2 + 32) * z - 170 * (1 - e) * s - 110 * ease_io(out) * s
        put(img, card(t), x + 260 * ease_io(out) * s, yy, z, min(1, drop * 5) * (1 - out), rot=-24 * out + 8 * (1 - e))
        if drop >= .99 and out <= 0: K.note(t, x, yy - 38 * z, len(t) * 62 * CW * z, 50 * z, k, "mono")
    put(img, _front(w, h, col), x + 5 * z, y + 5 * z, z)
    if label:
        lw = max(170, int(len(label) * 36) + 60); rect(img, x, y + 12 * z, lw * z, 92 * z, WHITE, max(4, int(16 * z)), max(2, int(5 * z)))
        K.code(img, label, x, y + 14 * z, int(56 * s), INK, k)
    if lock: put(img, padlock(), x + 165 * z, y + 78 * z, .85 * z)


def drop(lt, t, d=.55): return seg(lt, t, t + d)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur)
    pill(img, "LESSON 03", W / 2, 115, 50, NAVY)
    txt(img, "Variables in JavaScript", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "អថេរ ក្នុង JavaScript", W / 2, 400, 64, (200, 60, 110))
    for i, (n, v, c) in enumerate((("name", DARA, KRAFT), ("age", "18", SKY), ("score", "100", MINT))):
        hop = 40 * abs(math.sin((lt - q - i * .12) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .12 else 0
        vbox(img, 380 + i * 580, 850 + bob(lt, i, 6) - hop, n, ((v, 1, 0),), 1.1, 1, c)


def s_review(img, lt, dur):
    t1, t2 = at("review", "មានជីវិត", dur), at("review", "ចុចប៊ូតុង", dur)
    heading(img, "Previous Lesson: JavaScript", 1); live = lt > t1; x, y, w, h = W / 2, 540, 1240, 660
    browser(img, x, y, w, h, 1, bar=SKY if live else STEEL); bx, by = site(img, x, y, w, h, live, lt, t_live=t1); on = lt > t2
    button(img, bx, by, 300, 96, "Hello!" if on else "Click", (MINT if on else ORANGE) if live else STEEL, WHITE, press(lt, t2))
    cursor(img, lt, [(.2, 1560, 960), (t2 - .1, bx + 40, by + 10), (t2 + 9, bx + 40, by + 10)], (t2,))
    if on: B.confetti(img, lt, t2, bx, by - 130, 16, .6)
    pill(img, "JavaScript makes websites interactive.", W / 2, 965, 50, NAVY, WHITE, pop(lt, t1))


def s_today(img, lt, dur):
    t1, t2, t3 = at("today", "Variable", dur), at("today", "ឬ អថេរ", dur), at("today", "តើអថេរ", dur)
    heading(img, "Today's Lesson", 1); k1 = pop(lt, t1 - .1)
    if k1 <= .01: ghost(img, W / 2, 270, 900, 190, lt, 40)
    if lt < t3: txt(img, "VARIABLE", W / 2, 260, 150, PINK, k1); txt(img, "អថេរ", W / 2, 400, 76, NAVY, pop(lt, t2))
    else: txt(img, "តើ Variable គឺជាអ្វី?", W / 2, 320, 112, NAVY, pop(lt, t3))
    put(img, B.starburst(270, 18, YEL), W / 2, 790, 1, rot=lt * 6); vbox(img, W / 2, 850 + bob(lt, 0, 6), "", (("?", 1, 0),), 1.05, B.squash(lt, t1, .5, .15)[1])
    for i, (x, y) in enumerate(((420, 640), (1500, 640), (330, 880), (1590, 880))): put(img, badge("q", 56), x, y + bob(lt, i, 14), pop(lt, t3 + .1 + i * .12), rot=10 * math.sin(lt * 3 + i))
    for i, (s, x, c) in enumerate((("let", 340, SKY), ("=", 1580, MINT))):
        if lt < t3: panel(img, x, 760 + bob(lt, i, 12), 250, 170, 1, c); K.code(img, s, x, 760 + bob(lt, i, 12), 80, INK)


def s_box(img, lt, dur):
    t = at("box", "ផ្ទុក", dur); heading(img, "What is a Variable?", 1)
    vbox(img, W / 2, 690, "Variable", (("Data", drop(lt, t), 0),), 1.55, B.squash(lt, t + .5, .4, .12)[1])
    for i, (s, x, y, c) in enumerate(((DARA, 330, 420, SKY), ("18", 330, 740, GOLD), ("100", 1590, 420, MINT), ("true", 1590, 740, LILAC))):
        panel(img, x, y + bob(lt, i, 12), 330, 170, pop(lt, .1 + i * .12), c); K.code(img, s, x, y + bob(lt, i, 12), 72, INK, pop(lt, .1 + i * .12))
    pill(img, "Variable = A Container for Data", W / 2, 975, 54, NAVY, WHITE, pop(lt, t + .3))


def s_name_box(img, lt, dur):
    t0, t1, t2 = at("name_box", "បង្កើតអថេរ", dur), at("name_box", "name", dur), at("name_box", "ដារ៉ា", dur)
    heading(img, "ឧទាហរណ៍៖ ផ្ទុកឈ្មោះ", 1); put(img, person("happy"), 330, 836 + bob(lt, 1, 4), 1.15)
    q = seg(lt, t2 - .1, t2 + .7)
    if lt < t2 - .1 or q < 1:         # the name leaves the person's bubble and flies to the box
        k = pop(lt, .35)
        if lt < t2 - .1: put(img, bubble(False), 560, 420, k * .95); K.code(img, DARA, 560, 396, 64, (20, 140, 100), k)
        else: put(img, card(DARA), 560 + 480 * ease_io(q), 420 - 170 * math.sin(q * math.pi) - 60 * q, 1.2, 1, rot=8 * (1 - q))
    if lt < t0: ghost(img, 1040, 720, 540, 340, lt, 40)
    vbox(img, 1040, 740, "name" if lt > t1 else "", ((DARA, 1 if lt > t2 + .7 else 0, 0),), 1.25, pop(lt, t0))
    for i, (a, b, t, c) in enumerate((("Variable", "name", t1, SKY), ("Value", DARA, t2 + .6, MINT))):
        k = pop(lt, t); y = 430 + i * 270
        if k > .01: panel(img, 1610, y, 460, 220, k, c); txt(img, a, 1610, y - 50 * k, 44, NAVY, k); K.code(img, b, 1610, y + 38 * k, 64, INK, k)


def s_recall(img, lt, dur):
    t1, t2 = at("recall", "name", dur), at("recall", "ដារ៉ា", dur); heading(img, "ហៅ Variable មកប្រើ", 1)
    vbox(img, 560, 730, "name", ((DARA, 1, 0),), 1.45, 1 + .05 * press(lt, t1)); panel(img, 1390, 610, 760, 520, 1, WHITE, 40)
    if lt > t1: K.code(img, "name", 1390, 450, 96, SKY, pop(lt, t1))
    else: txt(img, "?", 1390, 600, 200, STEEL)
    arrow(img, 1390, 520, 1390, 640, ease_out(seg(lt, t1 + .2, t1 + .6)), INK, 12)
    q = seg(lt, t2 - .3, t2 + .4)
    if 0 < q < 1: put(img, card(DARA), 560 + 830 * ease_io(q), 500 + 230 * q - 200 * math.sin(q * math.pi), 1.2)
    if q >= 1: K.code(img, DARA, 1390, 740, 110, (20, 140, 100), pop(lt, t2 + .35))
    cursor(img, lt, [(.15, 980, 960), (t1 - .1, 610, 750), (t1 + .9, 610, 750), (t1 + 1.5, 800, 930)], (t1,))
    pill(img, "JavaScript", 1390, 965, 50, GOLD, INK, pop(lt, at("recall", "ចាវ៉ាស្គ្រីប", dur)))


TRIO = [("ឈ្មោះ", "name", DARA, KRAFT, 'let name = "Dara";'), ("អាយុ", "age", "18", SKY, "let age = 18;"), ("ពិន្ទុ", "score", "100", MINT, "let score = 100;")]


def s_kinds(img, lt, dur):
    heading(img, "Variable ផ្ទុកបានច្រើនប្រភេទ", 1)
    for i, (cue, n, v, c, _) in enumerate(TRIO):
        x, t = 360 + i * 600, at("kinds", cue, dur) - .15
        vbox(img, x, 690 + bob(lt, i, 5), n, ((v, drop(lt, t), 0),), 1.25, pop(lt, .05 + i * .12), c)
        k = pop(lt, t + .5)
        if k > .01: panel(img, x, 940, 470, 110, k, WHITE, 24); src(img, f"{n} = {v}", x - len(f"{n} = {v}") * 46 * CW / 2, 940, 46, k, True)


def s_use_let(img, lt, dur):
    t = at("use_let", "let", dur); heading(img, "How to Create a Variable?", 1); s = typed("let", lt, t - .15, t + .3)
    window(img, 600, 580, 940, 600, 1, "lesson.js")
    if s: rect(img, 235 + 90 * len(s) + 40, 600, 180 * len(s) + 20, 270, (58, 76, 118), 26, 0); src(img, s, 270, 600, 260)
    caret(img, s, 270, 600, 220 if not s else 262, lt)
    k = pop(lt, t + .5); arrow(img, 1110, 600, 1240, 600, ease_out(seg(lt, t + .3, t + .6)))
    if k < 1: ghost(img, 1550, 660, 560, 420, lt, 40)
    vbox(img, 1550, 700, "?", (), 1.2, k); pill(img, "Variable", 1550, 950, 54, GOLD, INK, pop(lt, t + .7))


def s_examples(img, lt, dur):
    heading(img, "សូមមើលឧទាហរណ៍", 1); ts = [at("examples", c[0], dur) - .35 for c in TRIO]; ts[0] = min(ts[0], at("examples", "យើងបង្កើត", dur) + .1)
    window(img, 640, 625, 1060, 800, 1, "lesson.js"); hot = sum(lt > t for t in ts) - 1; ys = (370, 630, 890)
    if hot >= 0: rect(img, 640, ys[hot], 1020, 130, (58, 76, 118), 16, 0)
    for i, (_, n, v, c, line) in enumerate(TRIO):
        s = typed(line, lt, ts[i], ts[i] + .6); src(img, s, 215, ys[i], 72); txt(img, str(i + 1), 160, ys[i], 44, STEEL)
        if s and len(s) < len(line): caret(img, s, 215, ys[i], 72, 0)
        arrow(img, 1200, ys[i], 1340, ys[i], ease_out(seg(lt, ts[i] + .5, ts[i] + .8)))
        if lt < ts[i] + .65: ghost(img, 1560, ys[i] + 20, 330, 190, lt, 30)
        vbox(img, 1560, ys[i] + 45, n, ((v, drop(lt, ts[i] + .9, .4), 0),), .68, pop(lt, ts[i] + .65), c)


LINE = 'let name = "Dara";'
PARTS = [(0, 3, "Keyword", SKY), (4, 8, "Variable Name", GOLD), (9, 10, "Assignment Operator", LILAC), (11, 17, "Value", MINT)]


def anatomy(img, lt, ts):
    """The code line with a coloured frame, a line and a label for every part (ts = start times)."""
    size, y = 118, 380; x0 = W / 2 - len(LINE) * size * CW / 2; panel(img, W / 2, y, 1560, 230, 1, (28, 40, 66), 34); xs = (270, 700, 1190, 1660)
    d = ImageDraw.Draw(img); now = max([i for i in range(4) if lt > ts[i]], default=-1)
    for i, (a, b, s, c) in enumerate(PARTS):
        k = pop(lt, ts[i])
        if k <= .01: ghost(img, xs[i], 790, 380, 170, 9, 30); continue
        cx, w = x0 + (a + b) / 2 * size * CW, (b - a) * size * CW + 16
        rect(img, cx, y, w, 150, tuple(int(v * .45) for v in c), 18, 7, min(1, k), c)
        e = ease_out(seg(lt, ts[i], ts[i] + .35)); d.line((cx, y + 78, cx + (xs[i] - cx) * e, y + 78 + (700 - y - 78) * e), fill=INK + (255,), width=10)
        kk = pop(lt, ts[i] + .25) * (1 + .04 * math.sin(lt * 6) if i == now else 1); size2 = 44 if len(s) < 15 else 38
        if kk > .01: panel(img, xs[i], 790, 430 if i == 2 else 380, 170, kk, c, 30); txt(img, s, xs[i], 790, size2, INK, kk)
    src(img, LINE, x0, y, size)


def s_syntax(img, lt, dur):
    heading(img, "មើលមួយបន្ទាត់ឱ្យច្បាស់", 1); t1, t2 = at("syntax", "let", dur), at("syntax", "name", dur)
    anatomy(img, lt, (t1 - .1, t2 - .1, 99, 99))


def s_syntax_value(img, lt, dur):
    heading(img, "មើលមួយបន្ទាត់ឱ្យច្បាស់", 1); anatomy(img, lt, (-9, -9, .1, at("syntax_value", "ដារ៉ា", dur) - .1))


def s_code_box(img, lt, dur):
    t0, t1, t2 = at("code_box", "បង្កើតប្រអប់", dur), at("code_box", "name", dur), at("code_box", "ដារ៉ា", dur)
    size = 84; y = 260; x0 = W / 2 - len(LINE) * size * CW / 2; heading(img, "Code = Box", 1); panel(img, W / 2, y, 1180, 150, 1, (28, 40, 66), 30); src(img, LINE, x0, y, size)
    vbox(img, W / 2, 800, "name" if lt > t1 + .5 else "", ((DARA, 1 if lt > t2 + .6 else 0, 0),), 1.35, pop(lt, t0))
    if lt < t0: ghost(img, W / 2, 760, 560, 400, lt, 40)
    q = seg(lt, t1, t1 + .5)
    if 0 < q < 1: K.code(img, "name", x0 + 6 * size * CW, y + (815 - y) * ease_io(q), 80, GOLD)
    q = seg(lt, t2, t2 + .6); sx = x0 + 14 * size * CW
    if 0 < q < 1: put(img, card(DARA), sx + (W / 2 - sx) * ease_io(q), y + 60 + 260 * ease_io(q), 1.2)
    k1, k2 = pop(lt, t0 + .1), pop(lt, t2 + .4)
    for x, s, n, k, c in ((330, "Create Box", "1", k1, SKY), (1590, "Store Value", "2", k2, MINT)):
        if k <= .01: ghost(img, x, 760, 480, 230, lt, 34); continue
        panel(img, x, 760, 480, 230, k, c, 34); txt(img, n, x, 760 - 50 * k, 64, WHITE, k); txt(img, s, x, 760 + 40 * k, 56, INK, k)


def s_log(img, lt, dur):
    t1, t2, t3 = at("log", "console log", dur), at("log", "ពេលដែលកូដ", dur), at("log", "វាបង្ហាញ", dur)
    heading(img, "Using a Variable", 1); s = typed("console.log(name);", lt, t1 - .1, t1 + .9)
    hot = 1 if t1 < lt < t2 else (0 if t2 <= lt < t2 + .5 else 1 if lt >= t2 + .5 else None)
    editor(img, 640, 430, 1060, 420, [LINE, s], 66, 130, hot); output(img, 640, 850, 1060, 260, "Dara" if lt > t3 + .5 else "", 1)
    vbox(img, 1530, 700, "name", ((DARA, 1, 0),), 1.3); q = seg(lt, t3 - .1, t3 + .5)
    if 0 < q < 1: put(img, card(DARA), 1530 - 890 * ease_io(q), 540 + 330 * q - 120 * math.sin(q * math.pi), 1.0, min(1, 5 * (1 - q)))
    if lt > t3 + .5: put(img, badge("ok", 44), 1165, 730, pop(lt, t3 + .6))


def s_change(img, lt, dur):
    t1, t2 = at("change", "ប្ដូរ", dur), at("change", "សុភា", dur); heading(img, "Change the Value", 1); t3 = t2 + 1.3
    lines = [LINE, typed('name = "Sophea";', lt, t1, t1 + .9), "console.log(name);"]
    editor(img, 640, 455, 1060, 490, lines, 62, 115, 1 if t1 < lt < t3 else 2 if lt >= t3 else 0); output(img, 640, 870, 1060, 240, "Sophea" if lt > t3 + .1 else "Dara", 1, GREEN if lt > t3 + .1 else STEEL)
    vbox(img, 1530, 720, "name", ((DARA, 1, seg(lt, t2 - .2, t2 + .4)), (SOPHEA, drop(lt, t2 + .2), 0)), 1.3, B.squash(lt, t2 + .7, .4, .12)[1])


def s_why(img, lt, dur):
    vals = (DARA, SOPHEA, "18", "100", '"Hi"', "20"); p = .95; n = int(lt / p); q = lt - n * p; heading(img, "Variable = A Changeable Value", 1, 74)
    put(img, B.starburst(400, 20, YEL), W / 2, 640, 1, rot=lt * 6)
    vbox(img, W / 2, 740, "Variable", ((vals[(n - 1) % 6], 1 if n else 0, min(1, q / .35)), (vals[n % 6], 1 if n == 0 else seg(q, .1, .5), 0)), 1.55)
    for i, (x, s) in enumerate(((330, vals[(n + 1) % 6]), (1590, vals[(n + 2) % 6]))):
        panel(img, x, 640 + bob(lt, i, 12), 420, 180, 1, (SKY, MINT)[i]); K.code(img, s, x, 640 + bob(lt, i, 12), 68, INK)
    pill(img, "អថេរ", W / 2, 1000, 50, NAVY, WHITE, pop(lt, at("why", "អថេរ", dur)))


def s_two_words(img, lt, dur):
    t1, t2 = at("two_words", "let", dur) - .1, at("two_words", "const", dur) - .1; heading(img, "let vs const", 1, 84)
    for i, (s, c, t, x) in enumerate((("let", SKY, t1, 490), ("const", ORANGE, t2, 1430))):
        k = pop(lt, t); panel(img, x, 610, 820, 740, 1, tuple(int(v + (255 - v) * .62) for v in c), 50)
        vbox(img, x, 790, s if lt > t else "?", (("?", 1, 0),) if lt < t else (("0" if i == 0 else "3.14", 1, 0),), 1.15, 1, c, i == 1 and lt > t)
        if k <= .01: ghost(img, x, 380, 480, 170, lt, 34)
        K.code(img, s, x, 380, 170, INK, k)
    put(img, B.box(150, 150, 75, YEL), W / 2, 610); txt(img, "vs", W / 2, 606, 64, INK)


def s_let_ok(img, lt, dur):
    t1, t2 = at("let_ok", "ឧទាហរណ៍", dur), at("let_ok", "ទៅដប់", dur); heading(img, "let", 1, 92)
    editor(img, 620, 540, 1020, 460, ["let score = 0;", typed("score = 10;", lt, t1, t1 + .9)], 76, 140, 1 if lt > t1 else 0)
    vbox(img, 1500, 700, "score", (("0", 1, seg(lt, t2 - .2, t2 + .3)), ("10", drop(lt, t2 + .15), 0)), 1.35, 1, SKY)
    k = pop(lt, t2 + .6); put(img, badge("ok", 70), 1770, 420, k); pill(img, "Value Can Change", 620, 910, 60, MINT, INK, k)


def s_const_no(img, lt, dur):
    t1, t2, t3, t4 = at("const_no", "ភី", dur), at("const_no", "បើយើងព្យាយាម", dur), at("const_no", "ជាប្រាំ", dur), at("const_no", "Error", dur)
    err = lt > t3 + .45; heading(img, "const", 1, 92); shake = 16 * math.sin((lt - t3 - .4) * 45) * max(0, 1 - (lt - t3 - .4) / .5) if lt > t3 + .4 else 0
    editor(img, 620, 520, 1020, 460, [typed("const PI = 3.14;", lt, t1 - .3, t1 + .5) if lt > t1 - .3 else typed("const", lt, 0, .4), typed("PI = 5;", lt, t2, t2 + .6)], 76, 140, 1 if lt > t2 else 0)
    vbox(img, 1500 + shake, 720, "PI", (("3.14", drop(lt, t1 + .4), 0),), 1.35, 1, ORANGE, True); q = lt - t3 + .1
    if 0 < q < 1.3:                # the 5 falls on the full, locked box and is thrown away
        a = seg(q, 0, .5); b = seg(q, .5, 1.3); put(img, card("5", col=(255, 210, 210)), 1500 + 330 * b, 60 + 230 * a * a - 160 * math.sin(b * math.pi * .8) + 160 * b, 1.1, 1 - seg(b, .6, 1), rot=-160 * b)
    if err: put(img, badge("no", 60), 1790, 560, pop(lt, t3 + .5))
    k = pop(lt, t4 - .15)
    if k > .01: rect(img, 620, 900, 1020, 150, (255, 226, 226), 28, 8, k, RED); put(img, badge("no", 40), 620 - 430 * k, 900, k); txt(img, "Error: Cannot Reassign", 660, 900, 66, (200, 40, 50), k)


def s_rule(img, lt, dur):
    t2 = at("rule", "បើយើងត្រូវការ", dur); ts = (at("rule", "const", dur) - .3, t2); heading(img, "Simple Rule", 1, 84)
    for i, (s, code_s, c) in enumerate((("Use const first.", "const", ORANGE), ("Use let when the value needs to change.", "let", SKY))):
        y, k = 390 + i * 330, pop(lt, ts[i])
        if k < 1: ghost(img, W / 2, y, 1640, 270, lt, 44)
        if k <= .01: continue
        panel(img, W / 2, y, 1640, 270, k, tuple(int(v + (255 - v) * .5) for v in c), 44); put(img, B.box(130, 130, 65, WHITE, shadow=0), W / 2 - 700 * k, y, k); txt(img, str(i + 1), W / 2 - 700 * k, y, 72, INK, k)
        K.code(img, code_s, W / 2 + 60, y - 50 * k, 96, INK, k); txt(img, s, W / 2 + 60, y + 65 * k, 52, NAVY, k)
        if i == 0: put(img, padlock(), W / 2 + 700 * k, y, 1.1 * k)
        else: J.reload_icon(img, W / 2 + 700, y, 44, NAVY, -lt * 120) if k > .9 else None


# ---------------------------------------------------------------- game
@functools.lru_cache(maxsize=None)
def hero(step):
    p = P(170, 190); dx = (-16, 0, 16, 0)[step]
    p.line([(62, 140), (62 + dx, 178)], INK, 16).line([(108, 140), (108 - dx, 178)], INK, 16).rr((20, 20, 150, 148), 34, ORANGE, 7); face(p, 92, 72, 26, "happy"); return p.done()


@functools.lru_cache(maxsize=None)
def coin():
    p = P(90, 90); p.el(45, 45, 38, fill=GOLD, ow=6).el(45, 45, 24, fill=YEL, ow=4); return p.done()


def game(img, lt, x, y, w, h, total, n=5):
    """The hero runs, jumps and takes n coins (+10 each). Returns the score."""
    panel(img, x, y, w, h, 1, (190, 225, 255), 40); l, top = x - w / 2, y - h / 2; d = ImageDraw.Draw(img); g = y + h / 2 - 130
    d.rounded_rectangle((l + 6, g, l + w - 7, y + h / 2 - 7), 34, fill=(90, 185, 120, 255)); d.rectangle((l + 6, g, l + w - 7, g + 40), fill=(90, 185, 120, 255)); d.line((l + 6, g, l + w - 7, g), fill=INK + (255,), width=7)
    for cx, cy, r in ((.2, .2, 42), (.24, .17, 54), (.28, .2, 42), (.62, .3, 36), (.655, .27, 48), (.69, .3, 36)): d.ellipse((l + w * cx - r, top + h * cy - r, l + w * cx + r, top + h * cy + r), fill=WHITE + (255,))
    v = (w - 300) / total; hx = l + 130 + v * min(lt, total); got = 0; jump = 0
    for i in range(n):
        tc = total * (i + .75) / (n + .3); cx = l + 130 + v * tc
        if lt >= tc:
            got += 1; q = lt - tc
            if q < .8: txt(img, "+10", cx, g - 330 - 90 * q, 54, PINK, min(1, q * 8), "Bold")
        else: put(img, coin(), cx, g - 230 + bob(lt, i, 8), abs(math.cos(lt * 2 + i)) * .25 + .85)
        u = (lt - tc) / .34
        if abs(u) < 1: jump = 120 * (1 - u * u)
    put(img, hero(int(lt * 10) % 4 if lt < total and jump == 0 else 1), hx, g - 88 - jump); return got * 10


def s_game(img, lt, dur):
    heading(img, "Real-Life Example", 1); sc = game(img, lt, W / 2, 620, 1640, 760, dur - .5)
    panel(img, 1500, 330, 380, 120, 1, YEL, 30); txt(img, f"Score: {sc}", 1500, 330, 60, INK)


GAME = ["let score = 0;", "score = score + 10;", "console.log(score); // 10", "score = score + 10;", "console.log(score); // 20"]


def s_game_code(img, lt, dur):
    t0, t1, t3, t4 = at("game_code", "score", dur), at("game_code", "បន្ថែមដប់ ទៅលើ", dur), at("game_code", "ពេលយើងបន្ថែម", dur) + .3, at("game_code", "ម្ភៃ", dur) - .3
    t2 = min(at("game_code", "ក្លាយជាដប់", dur), t3 - .4); ts = (t0 - .3, t1, t2, t3, t4); hot = sum(lt > t for t in ts) - 1; heading(img, "Game Score ក្នុង Code", 1)
    editor(img, 610, 610, 1040, 800, GAME, 56, 132, max(0, hot), title="game.js"); a, b = t1 + .5, t3 + .5
    vbox(img, 1520, 570, "score", (("0", drop(lt, t0), seg(lt, a, a + .35)), ("10", drop(lt, a + .2, .4), seg(lt, b, b + .35)), ("20", drop(lt, b + .2, .4), 0)), 1.3, 1, MINT)
    for t in (t1, t3):
        q = seg(lt, t, t + .7)
        if 0 < q < 1: txt(img, "+10", 1770 - 60 * ease_io(q), 270 - 40 * q, 80, PINK, min(1, 5 * q, 5 * (1 - q)))
    output(img, 1520, 880, 700, 250, "20" if lt > t4 else "10" if lt > t2 else "", 1)


def s_memory(img, lt, dur):
    t1, t2 = at("memory", "រក្សាទុក", dur), at("memory", "ចងចាំ", dur); heading(img, "Variable Stores Updated Data", 1, 74)
    vbox(img, 540, 760, "score", (("10", 1, seg(lt, t1 - .2, t1 + .2)), ("20", drop(lt, t1 + .1), 0)), 1.45, B.squash(lt, t1 + .6, .4, .12)[1], MINT)
    if lt < t1 - .1: K.code(img, "10 + 10 = 20", 540, 290, 92, NAVY, pop(lt, .1))
    put(img, monitor("happy"), 1400, 760, .95); k = pop(lt, t2 - .1)
    if k > .01: put(img, bubble(False), 1590, 330, 1.25 * k); K.code(img, "score = 20", 1590, 298, 60, INK, k)
    else: put(img, badge("q", 50), 1590, 380, pop(lt, .2), rot=8 * math.sin(lt * 4))
    arrow(img, 860, 760, 1030, 760, ease_out(seg(lt, t1 + .7, t1 + 1.1)))


def column(img, x, good, k=1.0):
    c = MINT if good else RED; panel(img, x, 620, 800, 720, k, tuple(int(v + (255 - v) * .7) for v in c), 46); pill(img, "Good" if good else "Bad", x, 270, 58, c, INK if good else WHITE, k)


def s_naming(img, lt, dur):
    heading(img, "Variable Naming Rules", 1); column(img, 490, True); column(img, 1430, False)
    for i, (s, g) in enumerate((("name", 1), ("1name", 0), ("firstName", 1), ("first-name", 0), ("userAge", 1), ("let", 0))):
        t = .3 + i * .5; q = ease_io(seg(lt, t + .15, t + .5)); x1, y1 = 490 if g else 1430, 430 + i // 2 * 190
        if lt < t: continue               # one card at a time, straight to its own row
        x, y = W / 2 + (x1 - W / 2) * q, y1; panel(img, x, y, 460, 140, .9 + .1 * q, WHITE, 26)
        if q in (0, 1): K.code(img, s, x, y, 60, INK, .9 + .1 * q)
        else: put(img, K.code_spr(s, 60, INK), x, y)
        put(img, badge("ok" if g else "no", 34), x1 + 225, y1 - 60, pop(lt, t + .5))


def rows(img, lt, ts, data, ok):
    c = MINT if ok else RED
    for i, (s, a, b, note) in enumerate(data):
        y, k = 340 + i * 260, pop(lt, ts[i])
        if k < 1: ghost(img, W / 2, y, 1640, 210, lt, 36)
        if k <= .01: continue
        panel(img, W / 2, y, 1640, 210, k, tuple(int(v + (255 - v) * .72) for v in c), 36)
        if k < .9: continue
        rect(img, 590, y, 830, 140, (28, 40, 66), 24, 5); x0 = 230; w = (b - a) * 78 * CW
        kk = pop(lt, ts[i] + .35); rect(img, x0 + (a + b) / 2 * 78 * CW, y, (w + 14) * min(1, kk), 104, tuple(int(v * .55) for v in c), 12, 6, min(1, kk), GOLD if ok else RED)
        src(img, s, x0, y, 78); txt(img, note, 1330, y, 50, INK, pop(lt, ts[i] + .3)); put(img, badge("ok" if ok else "no", 46), 1690, y, pop(lt, ts[i] + .5))


def s_good(img, lt, dur):
    heading(img, "Correct Examples", 1); ts = (.1, at("good", "camelCase", dur) - .2, at("good", "ហើយត្រូវជ្រើសរើស", dur))
    rows(img, lt, ts, (("let name;", 4, 5, "ចាប់ផ្ដើមដោយអក្សរ"), ("let firstName;", 9, 10, "camelCase"), ("let userAge;", 4, 11, "មានន័យច្បាស់លាស់")), True)


def s_bad(img, lt, dur):
    heading(img, "Incorrect Examples", 1); ts = (.1, at("bad", "កុំប្រើសញ្ញា", dur) - .1, at("bad", "ហើយកុំ", dur))
    rows(img, lt, ts, (("let 1name;", 4, 5, "ចាប់ផ្ដើមដោយលេខ"), ("let first-name;", 9, 10, "មានសញ្ញាដក"), ("let let;", 4, 7, "ពាក្យរបស់ JavaScript")), False)


def s_readable(img, lt, dur):
    t = at("readable", "ងាយស្រួលអាន", dur) - .2; heading(img, "Good Names = Readable Code", 1, 74)
    for x, s, m, t0, c, b in ((490, "let x = 18;", "confused", .05, RED, "q"), (1430, "let userAge = 18;", "happy", t, MINT, "ok")):
        k = pop(lt, t0)
        if k < 1: ghost(img, x, 400, 840, 260, lt, 40)
        put(img, person(m if lt > t0 else "idle", ORANGE if x < 900 else SKY), x, 866 + bob(lt, x, 4), 1.05)
        if k <= .01: continue
        panel(img, x, 400, 840, 260, k, (28, 40, 66), 40)
        if k > .9: src(img, s, x - len(s) * 74 * CW / 2, 400, 74)
        put(img, badge(b, 56), x + 390, 285, pop(lt, t0 + .35))


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); ts = (at("recap", "ប្រអប់", dur) - .3, at("recap", "let", dur) - .1, at("recap", "const", dur) - .1)
    for i, (a, b, c) in enumerate((("Variable", "A Container for Data", GOLD), ("let", "Changeable Value", SKY), ("const", "Cannot Reassign", ORANGE))):
        y, k = 350 + i * 265, pop(lt, ts[i])
        if k < 1: ghost(img, W / 2, y, 1640, 220, lt, 40)
        if k <= .01: continue
        panel(img, W / 2, y, 1640, 220, k, tuple(int(v + (255 - v) * .45) for v in c), 40)
        if k < .9: continue
        rect(img, 480, y, 560, 140, WHITE, 26, 6); (txt if i == 0 else K.code)(img, a, 480, y, 84, INK); txt(img, "=", 820, y, 84, INK); txt(img, b, 1240, y, 62, NAVY); put(img, badge("ok", 48), 1700, y - 95, pop(lt, ts[i] + .4))


def s_foundation(img, lt, dur):
    t = at("foundation", "មូលដ្ឋានគ្រឹះ", dur); heading(img, "Variables Are a Foundation of Programming!", 1, 64)
    put(img, B.starburst(320, 18, YEL), W / 2, 640, 1 + .02 * math.sin(lt * 3), rot=lt * 5); hop = 24 * abs(math.sin((lt - t) * 5)) * (1 - seg(lt, t + 1, t + 2)) if lt > t else 0
    put(img, person("happy"), W / 2, 610 - hop, 1.2); table(img); put(img, art("laptop"), W / 2, 830, 1.7)
    k = pop(lt, .2); panel(img, 350, 520, 520, 330, k, (28, 40, 66), 34)
    if k > .9: src(img, LINE, 125, 470, 40); src(img, "console.log(name);", 125, 550, 40)
    k = pop(lt, t); panel(img, 1570, 520, 520, 330, k, DARK, 34)
    if k <= .01: ghost(img, 1570, 520, 520, 330, lt)
    if k > .7: txt(img, "Output", 1570, 430, 36, (150, 165, 200), 1, "Medium"); K.code(img, "Dara", 1570, 540, 96, GREEN); put(img, badge("ok", 56), 1810, 370, pop(lt, t + .3))
    for j, x in enumerate((480, 1440)): B.confetti(img, lt, t + .3 + j * .2, x, 300, 18, .8, 4 + j)


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Data Types in JavaScript", W / 2, 260, 108, NAVY, 1); t1 = at("outro", "ប្រភេទទិន្នន័យ", dur)
        txt(img, "ប្រភេទទិន្នន័យក្នុង JavaScript", W / 2, 390, 60, (200, 60, 110), pop(lt, t1))
        for i, (n, v, c) in enumerate((("Text", '"Hello"', KRAFT), ("Number", "25", SKY), ("Boolean", "true", MINT))):
            vbox(img, 380 + i * 580, 850 + bob(lt, i, 5), n, ((v, drop(lt, t1 + .2 + i * .35), 0),), 1.1, pop(lt, .05 + i * .1), c)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"box": NAVY, "use_let": GOLD, "log": MINT, "two_words": SKY, "game": GOLD, "naming": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"today": ["Variable"], "box": ["ផ្ទុក"], "name_box": ["ដារ៉ា"], "kinds": [c[0] for c in TRIO], "use_let": ["let"], "examples": [c[0] for c in TRIO[1:]],
        "syntax": ["let", "name"], "syntax_value": ["ដារ៉ា"], "code_box": ["name", "ដារ៉ា"], "log": ["វាបង្ហាញ"], "change": ["សុភា"],
        "two_words": ["let", "const"], "let_ok": ["ទៅដប់"], "const_no": ["ភី", "Error"], "rule": ["const", "បើយើងត្រូវការ"],
        "good": ["camelCase", "ហើយត្រូវជ្រើសរើស"], "bad": ["កុំប្រើសញ្ញា", "ហើយកុំ"], "readable": ["ងាយស្រួលអាន"], "recap": ["ប្រអប់", "let", "const"], "memory": ["រក្សាទុក", "ចងចាំ"]}


def clicks(scene, dur):
    """Seconds into the scene of every mouse click on screen (the renderer adds a soft click sound)."""
    return {"review": lambda: [at("review", "ចុចប៊ូតុង", dur)], "recall": lambda: [at("recall", "name", dur)]}.get(scene, list)()
