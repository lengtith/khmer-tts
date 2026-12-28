"""Conditional statements, part 1 (JavaScript course, lesson 7, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
true is always green (left path), false always red (right path). Helpers: lesson 6 part 2 (js_operators_2/jso2_scenes.py).
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_operators_2")]
import jso2_scenes as N  # noqa: E402
from jso2_scenes import (B, C, CW, GOLD, GREEN, GREY, H, INK, K, LEAD, LILAC, MINT, NAVY, NOTE, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, YEL, arrow, badge, bob, check, code, corner, drop, ease_io, ease_out, ed, ghost, heading, hero, logo, num_head, panel,
                         person, pill, pop, put, rect, rows, rule, seg, slot, tf, tint, txt, ty, vbox)

HOLD = {"title": .4, "review": .8, "today": .9, "daily": 1.0, "exam": 1.0, "fork": 1.1, "if": 1.0, "syntax": 1.3, "code": 1.4, "iftrue": 1.2, "iffalse": 1.2,
        "why": 1.0, "elsesyntax": 1.3, "elsefalse": 1.3, "elsetrue": 1.2, "onepath": 1.0, "recap": 1.3, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
YES, NO = "អ្នកពេញវ័យហើយ!", "អ្នកមិនទាន់ពេញវ័យទេ។"
IF = ["if (age >= 18) {", f'  console.log("{YES}");', "}"]
ELSE = IF[:2] + ["} else {", f'  console.log("{NO}");', "}"]


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


def parts(s, com):
    """Colours of lesson 6 + if / else in the keyword colour."""
    return [(t, (255, 140, 190) if t in ("if", "else") and not com else c) for t, c in N.parts(s, com)]


C.parts = parts


# ---------------------------------------------------------------- the road that splits in two
def _bez(p, n=40):
    return [tuple(sum(c * q[i] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for i in (0, 1)) for t in (k / n for k in range(n + 1))]


def path(side, dy=0):
    """Junction -> card; side -1 = true (left), 1 = false (right)."""
    j = 830 + dy; return _bez(((W / 2, j), (W / 2 + side * 60, j - 150), (W / 2 + side * 520, j - 20), (W / 2 + side * 560, 590 + dy)))


@functools.lru_cache(maxsize=None)
def _road(dy, lit):
    im = Image.new("RGBA", (W, H + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ps = [[(W / 2, 830 + dy), (W / 2, H + 50)], path(-1, dy), path(1, dy)]
    for w, cs in ((132, (INK,) * 3), (116, ((112, 122, 145), tint(MINT, .1) if lit == -1 else (112, 122, 145), tint(RED, .1) if lit == 1 else (112, 122, 145)))):
        for p, c in zip(ps[1:] + ps[:1], cs[1:] + cs[:1]):
            for x, y in p if len(p) > 2 else [(p[0][0], p[0][1] + i * 6) for i in range(int((p[1][1] - p[0][1]) / 6))]: d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c + (255,))
            d.line(p, fill=c + (255,), width=w, joint="curve")
    for p in ps[1:]:
        for i in range(6, 36, 6): d.line((p[i], p[i + 2]), fill=WHITE + (255,), width=9)
    for y in range(int(880 + dy), H + 40, 60): d.line((W / 2, y, W / 2, y + 28), fill=WHITE + (255,), width=9)
    return im


def fork(img, lt, cond, left, right, dy=0, lit=0, kl=1.0, kr=1.0):
    """Road, condition sign in the middle, a true card and a false card at the ends."""
    put(img, _road(dy, lit), W / 2, (H + 60) / 2); cw = max(430, len(cond) * 66 * CW + 70); rect(img, W / 2, 560 + dy, 16, 170, INK, 6, 0); code(img, cond, W / 2, 440 + dy, cw, 150, 66)
    for x, v, s, k, c in ((W / 2 - 560, "true", left, kl, MINT), (W / 2 + 560, "false", right, kr, RED)):
        if not slot(img, x, 440 + dy, 560, 240, lt, k, 44): continue
        panel(img, x, 440 + dy, 560, 240, k, tint(c, .5), 44)
        if k > .9: tf(img, v, x - 135, 440 + dy, 54, 1); rect(img, x + 125, 440 + dy, 250, 150, SKYBG, 28, 6); K.code(img, s, x + 125, 438 + dy, 86 if len(s) < 5 else 56, NOTE)


def walk(img, lt, side, q, dy=0, s=1.0):
    """The hero on the road: q 0 = junction, 1 = at the card."""
    p = path(side or 1, dy); i = min(39.999, max(0, q) * 25); a, b = p[int(i)], p[int(i) + 1]; f = i - int(i); moving = 0 < q < 1
    put(img, hero(int(lt * 10) % 4 if moving else 1), a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - 62 * s - (8 * abs(math.sin(lt * 10)) if moving else 0), s)


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def cloud():
    p = P(420, 220); b = [(110, 140, 78), (200, 96, 88), (300, 128, 82)]
    for x, y, r in b: p.el(x, y, r + 7, r + 7, INK, 0)
    p.rr((33, 133, 385, 215), 40, INK, 0)
    for x, y, r in b: p.el(x, y, r, r, (188, 202, 226), 0)
    p.rr((40, 140, 378, 208), 34, (188, 202, 226), 0); return p.done()


@functools.lru_cache(maxsize=None)
def umbrella():
    p = P(400, 400); p.line([(200, 60), (200, 340)], INK, 16).arc((200, 306, 260, 376), 0, 180, INK, 16)
    p.d.pieslice(p._s((22, 40, 378, 360)), 180, 360, fill=INK); p.d.pieslice(p._s((30, 48, 370, 352)), 180, 360, fill=PINK)
    for a, b in ((30, 143), (143, 257), (257, 370)): p.d.ellipse(p._s((a, 178, b, 226)), fill=INK)
    p.arc((130, 48, 270, 340), 180, 360, INK, 6); p.line([(200, 34), (200, 56)], INK, 12)
    p.d.rectangle(p._s((0, 209, 400, 230)), fill=(0, 0, 0, 0)); p.line([(200, 200), (200, 340)], INK, 16); return p.done()


@functools.lru_cache(maxsize=None)
def glass():
    p = P(260, 340); p.poly([(30, 20), (230, 20), (205, 325), (55, 325)], WHITE, 8).poly([(40, 100), (220, 100), (202, 316), (58, 316)], (120, 190, 255), 0)
    p.rr((90, 130, 142, 182), 10, (205, 232, 255), 4).rr((130, 190, 182, 242), 10, (205, 232, 255), 4).line([(150, 6), (120, 270)], ORANGE, 14); return p.done()


@functools.lru_cache(maxsize=None)
def login_form():
    p = P(560, 300); p.rr((8, 8, 552, 292), 30, WHITE, 7).rr((40, 40, 520, 110), 16, (235, 240, 250), 5).rr((40, 126, 520, 196), 16, (235, 240, 250), 5).rr((40, 212, 520, 274), 20, SKY, 5)
    p.el(78, 68, 12, 12, STEEL, 0).rr((60, 82, 96, 98), 8, STEEL, 0).rr((116, 66, 280, 84), 9, STEEL, 0)
    for i in range(6): p.el(130 + i * 34, 161, 9, 9, INK, 0)
    p.rr((64, 156, 92, 180), 6, GOLD, 4).arc((68, 140, 88, 168), 180, 360, INK, 5); im = p.done(); put(im, B.text("Login", 38, WHITE), 280, 242); return im


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 07 - PART 1", W / 2, 100, 48, NAVY)
    txt(img, "Conditional Statements", W / 2, 240, 116, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ឃ្លាលក្ខខណ្ឌ ក្នុង JavaScript", W / 2, 360, 60, PINK)
    fork(img, lt, "age >= 18", "if", "else", 150); hop = 60 * abs(math.sin((lt - q) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q else 0; put(img, hero(1), W / 2, 935 - hop, 1.1)


def s_review(img, lt, dur):
    t1, t2, t3, t4 = (at("review", w, dur) for w in ("ប្រៀបធៀប", "ផ្សំ", "true", "false")); heading(img, "Previous Lesson: Operators", 1)
    check(img, lt, W / 2, 350, 1600, "10 > 5", "true", t1, t3, SKY, 110, 260); check(img, lt, W / 2, 670, 1600, "true && false", "false", t2, t4, LILAC, 104, 260); rule(img, lt, "The Result is true or false", at("review", "ដែលឱ្យ", dur))


def s_today(img, lt, dur):
    t0, t1, t2 = at("today", "ចេះសម្រេចចិត្ត", dur), at("today", "អ៊ីហ្វ", dur), at("today", "អែលស៍", dur); heading(img, "Today's Lesson", 1); k = pop(lt, t0)
    if k <= .01: tf(img, "true", 740, 285, 88, 1); tf(img, "false", 1180, 285, 88, 1)
    txt(img, "MAKING DECISIONS", W / 2, 285, 126, (254, 16, 112), k)
    for n, x, s, a, t, c in ((1, 490, "if", "One Path", t1, MINT), (2, 1430, "if / else", "Two Paths", t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, x, 720, 860, 560, lt, k, 50): continue
        panel(img, x, 720, 860, 560, k, tint(c, .5), 50)
        if k > .9: rect(img, x, 670, 700, 270, SKYBG, 40, 6); C.ccs(img, s, x, 670, 116); txt(img, a, x, 905, 72, INK); put(img, B.box(110, 110, 55, c), x - 350, 520); txt(img, str(n), x - 353, 516, 62)


def s_daily(img, lt, dur):
    heading(img, "Everyday Decisions", 1); d = ImageDraw.Draw(img)
    for x, n, a, tc, t, c in ((490, "Rain", "Umbrella", at("daily", "បើថ្ងៃនេះមេឃភ្លៀង", dur), at("daily", "យើងត្រូវយកឆ័ត្រ", dur), SKY), (1430, "Hot", "Drink Water", at("daily", "បើអាកាសធាតុ", dur), at("daily", "យើងត្រូវផឹកទឹក", dur), ORANGE)):
        panel(img, x, 605, 860, 810, 1, tint(c, .55), 50); z = 1 + .08 * math.sin(math.pi * seg(lt, tc, tc + .5)); ax = x - 215
        if x < 900:
            for i in range(14):
                u = (lt * 1.5 + i * .37) % 1; rx, ry = ax - 135 + i % 7 * 45, 440 + u * 230; d.line((rx, ry, rx - 10, ry + 34), fill=(60, 120, 230, 255), width=8)
            put(img, cloud(), ax, 370, .88 * z)
        else: put(img, B.starburst(int(165), 14, GOLD), ax, 460, z, rot=lt * 14); put(img, B.box(190, 190, 95, YEL, shadow=0), ax, 456, z)
        txt(img, n, ax, 770, 84, INK); arrow(img, x - 40, 480, x + 50, 480, ease_out(seg(lt, t - .3, t)), INK, 16); k = pop(lt, t)
        if slot(img, x + 220, 480, 330, 430, lt, k): panel(img, x + 220, 480, 330, 430, k, WHITE, 40); put(img, umbrella() if x < 900 else glass(), x + 220, 480, (.76 if x < 900 else 1.05) * k)
        if k <= .01: ghost(img, x, 925, 700, 120, lt, 56)
        pill(img, a, x, 925, 62, c, INK, k)


def s_exam(img, lt, dur):
    t1, t2, t3 = at("exam", "យើងប្រឡងជាប់", dur), at("exam", "បើតិចជាង", dur), at("exam", "យើងប្រឡងធ្លាក់", dur); heading(img, "Pass or Fail?", 1); code(img, "score >= 50", W / 2, 270, 800, 170, 100)
    for x, v, n, a, m, c, t, tp in ((490, "true", "75", "Pass", "happy", MINT, t1, 0), (1430, "false", "40", "Fail", "flat", RED, t3, t2)):
        arrow(img, W / 2 + (-240 if x < 900 else 240), 368, x + (150 if x < 900 else -150), 440, ease_out(seg(lt, t - .3, t)) if x < 900 else ease_out(seg(lt, tp - .2, tp + .1)), INK, 16); k = 1 if x < 900 else pop(lt, tp)
        if not slot(img, x, 750, 860, 560, lt, k, 50): continue
        panel(img, x, 750, 860, 560, k, tint(c, .55), 50)
        if k < .9: continue
        put(img, person(m, ORANGE if x < 900 else SKY), x - 215, 1024 - 240 * .92, .92); rect(img, x + 190, 600, 300, 190, WHITE, 30, 6); txt(img, "Score", x + 190, 538, 38, NAVY); K.code(img, n, x + 190, 624, 110, NAVY)
        q = pop(lt, t); tf(img, v, x + 190, 775, 62, q, lt)
        if q <= .01: ghost(img, x + 190, 930, 300, 130, lt, 60)
        pill(img, a, x + 190, 930, 66, WHITE, INK, q)


def s_fork(img, lt, dur):
    t1, t1b, t2, t2b = at("fork", "true", dur), at("fork", "វាដំណើរការ", dur), at("fork", "បើលក្ខខណ្ឌគឺ false", dur), at("fork", "វាអាច", dur); heading(img, "Conditional Statement", 1)
    side = 1 if lt > t2 else -1; q = seg(lt, t1b, t1b + 1.4) if side < 0 else seg(lt, t2b, t2b + 1.4); fork(img, lt, "condition", "Code A", "Code B", -20, side if q > 0 else 0, pop(lt, t1), pop(lt, at("fork", "false", dur))); walk(img, lt, side, ease_io(q), -20, 1.1)


def flow(img, lt, y, v, t, tr, col, draw, first=False):
    """Row: Condition -> true / false -> what happens."""
    k = 1 if first else pop(lt, t)
    if not slot(img, 1190, y, 1300, 330, lt, k, 50): return
    panel(img, 1190, y, 1300, 330, k, tint(col, .6), 50)
    if k < .9: return
    tf(img, v, 760, y, 82, 1); arrow(img, 950, y, 1090, y, ease_out(seg(lt, tr - .3, tr)), INK, 16); q = pop(lt, tr)
    if q < 1: ghost(img, 1450, y, 640, 220, lt, 40)
    if q > .01: draw(q, 1450, y)


def action(img, s, lt, spin=True, col=WHITE):
    def go(q, x, y):
        panel(img, x, y, 640, 220, q, col, 40)
        if q > .9: C.gear(img, x - 225, y, lt if spin else 0, 1.0) if spin else put(img, badge("no", 54), x - 225, y); txt(img, s, x + 70, y, 62, INK)
    return go


def big(img, s, lt, t, col=GOLD):
    panel(img, 290, 600, 420, 760, 1, tint(col, .45), 50); z = B.squash(lt, t, .5, .15)[1]; rect(img, 290, 540, 330, 480, SKYBG, 40, 6); put(img, K.code_spr(s, 170 if len(s) < 3 else 120, (255, 140, 190)), 290, 536, z); K.note(s, 290, 536, 220, 150, 1, "mono"); txt(img, "Keyword", 290, 880, 64, INK)


def s_if(img, lt, dur):
    t0, t1, t2 = at("if", "វាដំណើរការ", dur), at("if", "true", dur), at("if", "ប៉ុណ្ណោះ", dur); num_head(img, 1, "if Statement", MINT); big(img, "if", lt, .3)
    flow(img, lt, 400, "true", 0, t0, MINT, action(img, "Run the Code", lt), True); flow(img, lt, 800, "false", t1 + .2, t2, RED, action(img, "Skip", lt, False))


def boxed(img, x0, y, z, s, i, n, t, lt, col=NOTE):
    """Light box behind n letters of a code line, with the letters drawn again on top."""
    q = ease_out(seg(lt, t, t + .3)); w = n * z * CW; cx = x0 + i * z * CW + w / 2
    if q > 0: rect(img, cx, y, (w + 14) * q, z * 1.4, (16, 22, 42), 16, 6, out=col); put(img, C.line(s[i:i + n], z)[0], cx, y, 1, q)


def s_syntax(img, lt, dur):
    t0, t1, t2 = at("syntax", "អ៊ីហ្វ", dur), at("syntax", "លក្ខខណ្ឌ", dur), at("syntax", "ដាក់កូដ", dur); t3 = at("syntax", "សញ្ញាដង្កៀប", dur); heading(img, "How to Write if", 1); z = 104; ls = ["if (condition) {", "  // code", "}"]
    x0, ys = ed(img, W / 2, 465, 1500, 590, ls, z, 165)
    boxed(img, x0, ys[0], z, ls[0], 0, 2, t0, lt, PINK); boxed(img, x0, ys[0], z, ls[0], 3, 11, t1, lt, SKY); boxed(img, x0, ys[0], z, ls[0], 15, 1, t3, lt); boxed(img, x0, ys[2], z, ls[2], 0, 1, t3, lt)
    for x, a, b, t, c in ((330, "if", "Keyword", t0, PINK), (W / 2, "( )", "Condition", t1, SKY), (1590, "{ }", "Code to Run", t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, x, 910, 590, 210, lt, k): continue
        panel(img, x, 910, 590, 210, k, tint(c, .5), 40)
        if k > .9: rect(img, x - 180, 910, 180, 140, SKYBG, 26, 6); K.code(img, a, x - 180, 908, 80, NOTE); txt(img, b, x + 95, 910, 54, INK)


def editor(img, lines, hot=None, size=50, gap=118, w=1130, y=590, h=None):
    return ed(img, 80 + w / 2, y, w, h or 150 + gap * len(lines), lines, size, gap, hot=hot)


def s_code(img, lt, dur):
    t0, t1, t2, t3 = at("code", "មានតម្លៃ", dur), at("code", "យើងចង់", dur), at("code", "អ្នកពេញវ័យ", dur), at("code", "ប្រសិនបើ", dur); heading(img, "Let's Write the Code", 1)
    editor(img, [("let age = 20;", ty(lt, .2, .7)), (IF[0], ty(lt, t1, .6)), (IF[1], ty(lt, t1 + .6, .8)), (IF[2], ty(lt, t1 + 1.4, .1))], 1 if lt > t3 else 2 if lt > t2 else 1 if lt > t1 else 0, 54, 160, 1160, 590, 780)
    vbox(img, 1575, 690, "age", (("20", drop(lt, t0), 0),), 1.25, 1, SKY)


def side(img, lt, cond, v, t, tv, say, ts):
    """Right column: the condition with its result, and the Output window (say = "" -> stays empty)."""
    k = pop(lt, t)
    if slot(img, 1555, 385, 650, 400, lt, k, 46): panel(img, 1555, 385, 650, 400, k, tint(MINT if v == "true" else RED, .55) if lt > tv else tint(STEEL, .55), 46)
    if k > .9: code(img, cond, 1555, 290, 560, 150, 82); tf(img, v, 1555, 480, 80, pop(lt, tv), lt)
    panel(img, 1555, 810, 650, 340, 1, (16, 22, 42), 34); txt(img, "Output", 1330, 695, 40, (150, 165, 200), 1, "Medium"); q = pop(lt, ts)
    if say: txt(img, say, 1555, 830, 60, GREEN, q)
    elif q > .01: txt(img, "(empty)", 1555, 830, 60, STEEL, q)


def dim(img, ys, i, t, lt, w=1130, gap=118):
    """Grey veil over a skipped line."""
    q = ease_out(seg(lt, t, t + .4))
    if q > 0: put(img, B.box(w - 130, int(gap * .8), 14, SKYBG, None, 0, 0), 80 + w / 2 + 40, ys[i], 1, .68 * q)


def tag(img, s, y, t, lt, x=1080): pill(img, s, x, y, 42, MINT if s == "Run" else RED, INK if s == "Run" else WHITE, pop(lt, t))


def s_iftrue(img, lt, dur):
    t1, t2, t3 = at("iftrue", "true", dur), at("iftrue", "ដំណើរការ", dur), at("iftrue", "បង្ហាញ", dur); heading(img, "When the Condition is true", 1)
    _, ys = editor(img, ["let age = 20;"] + IF, 2 if lt > t2 else 1, 52, 160, h=780); tag(img, "Run", ys[1], t2, lt); side(img, lt, "20 >= 18", "true", 0.05, t1, YES, t3)


def s_iffalse(img, lt, dur):
    t0, t1, t2, t3 = at("iffalse", "ដប់ប្រាំ", dur), at("iffalse", "false", dur), at("iffalse", "រំលង", dur), at("iffalse", "ហើយមិន", dur); heading(img, "When the Condition is false", 1)
    _, ys = editor(img, [f"let age = {15 if lt > t0 else 20};"] + IF, None if lt > t2 else 1 if lt > t0 + .8 else 0, 52, 160, h=780); dim(img, ys, 2, t2, lt, gap=160); tag(img, "Skip", ys[1], t2, lt); side(img, lt, "15 >= 18", "false", t0 + .3, t1, "", t3)


def s_why(img, lt, dur):
    t1, t2, t3 = at("why", "ធ្វើអ្វីមួយ", dur), at("why", "false", dur), at("why", "អែលស៍", dur); num_head(img, 2, "if / else", GOLD)
    panel(img, 290, 600, 420, 760, 1, tint(GOLD, .45), 50)
    for y, s, k in ((400, "if", 1), (800, "else", pop(lt, t3))):
        rect(img, 290, y, 330, 260, SKYBG, 40, 6)
        if k > .01: put(img, K.code_spr(s, 120, (255, 140, 190)), 290, y - 4, k); K.note(s, 290, y, 280 * k, 110 * k, k, "mono")
        elif y > 700: txt(img, "?", 290, y, 130, STEEL)
    flow(img, lt, 400, "true", 0, .2, MINT, action(img, "Run Code A", lt), True)
    flow(img, lt, 800, "false", 0, t3 + .3 if lt > t3 else 1e6, RED, action(img, "Run Code B", lt), True)
    if t1 < lt < t3 + .3: txt(img, "?", 1450, 800, 150, NAVY, pop(lt, min(t1, t2)))


def s_elsesyntax(img, lt, dur):
    v = "elsesyntax"; t1, t2, t3, t4, t5 = at(v, "កូដក្រោម អ៊ីហ្វ", dur) + .2, at(v, "true", dur), at(v, "កូដក្រោម អែលស៍", dur), at(v, "false", dur), at(v, "អែលស៍ មិន", dur); heading(img, "How to Write if / else", 1); z = 84
    ls = ["if (condition) {", "  // Code A", "} else {", "  // Code B", "}"]; x0, ys = ed(img, 680, 590, 1180, 800, ls, z, 143, hot=2 if lt > t5 else 3 if lt > t3 else 1 if lt > t1 else None); boxed(img, x0, ys[0], z, ls[0], 0, 2, t1, lt, MINT); boxed(img, x0, ys[2], z, ls[2], 2, 4, t3, lt, RED)
    for y, val, s, t, tv, c in ((330, "true", "Code A", t1, t2, MINT), (620, "false", "Code B", t3, t4, RED)):
        k = pop(lt, t)
        if not slot(img, 1590, y, 560, 250, lt, k): continue
        panel(img, 1590, y, 560, 250, k, tint(c, .55), 44)
        if k > .9: tf(img, val, 1590 - 125, y, 58, pop(lt, tv), lt); txt(img, s, 1590 + 135, y, 56, INK)
    k = pop(lt, t5)
    if slot(img, 1590, 880, 560, 210, lt, k): panel(img, 1590, 880, 560, 210, k, tint(GOLD, .4), 44); txt(img, "else has no ( )", 1590, 835 if k > .9 else 880, 58, INK, k)
    if k > .9: txt(img, "No Condition", 1590, 925, 50, NAVY)


def both(img, lt, age, head, hots, run, t_skip, t_run):
    """if / else code; run = 0 (if) or 1 (else)."""
    heading(img, head, 1); _, ys = editor(img, [f"let age = {age};"] + ELSE, hots, 48, 124, y=595, h=850); a, b = (2, 4) if run == 0 else (4, 2); dim(img, ys, b, t_skip, lt, gap=124); tag(img, "Run", ys[a - 1], t_run, lt); tag(img, "Skip", ys[b - 1], t_skip, lt)


def s_elsefalse(img, lt, dur):
    v = "elsefalse"; t1, t2, t3, t4 = at(v, "false", dur), at(v, "រំលង", dur), at(v, "ដំណើរការ", dur), at(v, "វាបង្ហាញ", dur)
    both(img, lt, 15, "false: Run else", 4 if lt > t3 else 1 if lt > t1 - .8 else 0, 1, t2, t3); side(img, lt, "15 >= 18", "false", max(.1, t1 - .8), t1, NO, t4 + .3)


def s_elsetrue(img, lt, dur):
    v = "elsetrue"; t0, t1, t2, t3 = at(v, "ម្ភៃ", dur), at(v, "true", dur), at(v, "ដំណើរការ", dur), at(v, "រំលង", dur)
    both(img, lt, 20 if lt > t0 else 15, "true: Run if", 2 if lt > t2 else 1 if lt > t1 - .6 else 0, 0, t3, t2); side(img, lt, "20 >= 18", "true", t0 + .2, t1, YES, t2 + .5)


def s_onepath(img, lt, dur):
    t1, t2 = at("onepath", "ជ្រើសរើស", dur), at("onepath", "វាមិន", dur); heading(img, "Two Paths, Only One Runs", 1); q = seg(lt, t1, t1 + 1.4)
    fork(img, lt, "age >= 18", "if", "else", -20, -1 if q > 0 else 0); k = pop(lt, t2)
    if k > .01: put(img, badge("no", 80), 1500, 665, k)
    walk(img, lt, -1, ease_io(q), -20, 1.1); k = pop(lt, t2 + .2)
    if k <= .01: ghost(img, 1500, 950, 560, 120, lt, 56)
    pill(img, "if OR else", 1500, 950, 62, NAVY, WHITE, k)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); t = lambda w: at("recap", w, dur) - .1  # noqa: E731
    rows(img, lt, ((t("អ៊ីហ្វ"), "Runs when true", MINT), (t("អែលស៍"), "Runs when false", tint(RED, .2)), (t("ហើយ ចាវ៉ា"), "Only One Path", GOLD)), ("if", "else", "if / else"))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "លក្ខខណ្ឌច្រើន", dur), at("outro", "កម្មវិធី", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Conditional Statements, Part 2", W / 2, 260, 96, NAVY)
        for x, a, tt, c in ((490, "Many Conditions", t1, SKY), (1430, "Login Checker", t2, LILAC)):
            k = pop(lt, tt)
            if not slot(img, x, 690, 860, 640, lt, k, 50): continue
            panel(img, x, 690, 860, 640, k, tint(c, .5), 50)
            if k < .9: continue
            txt(img, a, x, 455, 68, INK)
            if x < 900: code(img, "else if", x, 645, 700, 210, 120); code(img, "&&", x - 185, 875, 330, 180, 110); code(img, "||", x + 185, 875, 330, 180, 110)
            else: put(img, login_form(), x, 745, 1.35)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"daily": SKY, "if": MINT, "why": GOLD, "onepath": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["ប្រៀបធៀប", "ផ្សំ", "true", "false"], "today": ["ចេះសម្រេចចិត្ត", "អ៊ីហ្វ", "អែលស៍"], "daily": ["យើងត្រូវយកឆ័ត្រ", "យើងត្រូវផឹកទឹក"], "exam": ["យើងប្រឡងជាប់", "បើតិចជាង", "យើងប្រឡងធ្លាក់"],
        "fork": ["true", "false"], "if": ["វាដំណើរការ", "ប៉ុណ្ណោះ"], "syntax": ["អ៊ីហ្វ", "លក្ខខណ្ឌ", "ដាក់កូដ"], "code": ["មានតម្លៃ"], "iftrue": ["true", "បង្ហាញ"], "iffalse": ["false", "រំលង"],
        "why": ["ធ្វើអ្វីមួយ", "អែលស៍"], "elsesyntax": ["true", "false", "អែលស៍ មិន"], "elsefalse": ["false", "វាបង្ហាញ"], "elsetrue": ["true", "ដំណើរការ"], "onepath": ["វាមិន"],
        "recap": ["អ៊ីហ្វ", "អែលស៍", "ហើយ ចាវ៉ា"], "outro": ["លក្ខខណ្ឌច្រើន", "កម្មវិធី"]}


def clicks(scene, dur): return []
