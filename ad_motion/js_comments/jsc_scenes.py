"""Comments in JavaScript (JavaScript course, lesson 5, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
A comment is always grey in the code window; the yellow sticky note is its picture; the gear is JavaScript running the code.
Helpers come from lesson 4 (js_datatypes/jsd_scenes.py) and lesson 3 (js_variables/jsv_scenes.py).
"""
import functools, json, math, pathlib, re, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_datatypes"), str(D.parent / "js_variables")]
import jsd_scenes as T  # noqa: E402
from jsd_scenes import (B, CW, DARA, DARK, GOLD, GREEN, H, HOT, INK, K, LEAD, LILAC, MINT, NAVY, ORANGE, P, PAD, PINK, RED, SKY, SKYBG,  # noqa: E402,F401
                        STEEL, TYPES, W, WHITE, YEL, arrow, art, badge, bob, corner, drop, ease_io, ease_out, ghost, heading, logo, output,
                        panel, person, pill, pop, put, rect, seg, switch, tint, txt, vbox, window)

HOLD = {"title": .4, "review": .7, "today": .7, "what": .8, "ignored": .8, "compare": 1.0, "easier": .9, "single": .8, "single_rule": 1.0, "two_places": 1.1,
        "multi": .9, "multi_rule": 1.0, "header": 1.1, "why": .6, "forget": .9, "clear": 1.0, "team": .7, "turn_off": .8, "off_code": 1.1, "back_on": 1.4,
        "recap": 1.3, "final": 1.2, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
GREY, NOTE = (168, 182, 210), (255, 224, 110)


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- code lines (comments may hold Khmer)
KH = re.compile("[\u1780-\u17ff\u200b]+(?: +[\u1780-\u17ff\u200b]+)*")


def parts(s, com):
    """(text, colour) pieces of one line; com = the line is inside /* */ or switched off."""
    if com: return [(s, GREY)]
    m = re.search(r"//|/\*", s); a = m.start() if m else len(s)
    return [(t, T.tcol(t)) for t in T.TOK.findall(s[:a])] + ([(s[a:], GREY)] if m else [])


@functools.lru_cache(maxsize=None)
def line(s, size, com=False):
    """One coloured code line as a sprite (its left edge = the first letter) + its width."""
    out, x = [], 0.0
    for t, c in parts(s, com):
        i = 0
        for m in list(KH.finditer(t)) + [None]:
            e = m.start() if m else len(t); lat = t[i:e]
            if lat.strip():
                q = len(lat) - len(lat.lstrip()); sp = K.code_spr(lat.strip(), size, c); out.append((sp, x + q * size * CW - 4))
            x += len(lat) * size * CW
            if m: f = int(size * .96); sp = B.text(m.group(), f, c); out.append((sp, x - int(f * .3))); x += sp.width - 2 * int(f * .3); i = m.end()
    im = Image.new("RGBA", (int(x) + 12, int(size * 2.2)), (0, 0, 0, 0))
    for sp, a in out: put(im, sp, a + 4 + sp.width / 2, size * 1.1)
    return im, x


def cs(img, s, x, y, size, k=1.0, com=False):
    """Code line, left edge x; k = share already typed (a wipe, so no half Khmer letters)."""
    if not s or k <= .01: return
    im, w = line(s, size, com)
    if k < 1: im = im.crop((0, 0, max(1, int(im.width * k)), im.height))
    put(img, im, x - 4 + im.width / 2, y); K.note(s, x + w * k / 2, y, w * k, size * .9, 1 if k >= 1 else .5, "kh")


def ccs(img, s, x, y, size, k=1.0, com=False): cs(img, s, x - line(s, size, com)[1] / 2, y, size, k, com)


def ed(img, x, y, w, h, lines, size=50, gap=100, hot=None, title="lesson.js", glow=None):
    """Code window. lines = text or (text, typed 0..1); hot = lit line; glow = {line: 0..1} light behind its comment. -> x and y of each line."""
    window(img, x, y, w, h, 1, title); x0, y0 = x - w / 2 + 105, y - h / 2 + 130; block = False
    if hot is not None: rect(img, x, y0 + hot * gap, w - 36, gap * .86, HOT, 14, 0)
    for i, l in enumerate(lines):
        s, k = l if isinstance(l, tuple) else (l, 1.0); yy = y0 + i * gap
        com = block or s.startswith("/*"); block = com and "*/" not in s
        txt(img, str(i + 1), x - w / 2 + 55, yy, int(size * .72), STEEL)
        g = (glow or {}).get(i, 0)
        if g > .01 and k >= 1:
            a = 0 if com else line(s[:s.index("//")], size)[1]; b = line(s, size, com)[1]
            rect(img, x0 + (a + b) / 2, yy, (b - a + 36) * g, gap * .84, (16, 22, 42), 14, 4, out=NOTE)
        cs(img, s, x0, yy, size, k, com)
        if 0 < k < 1: rect(img, x0 + line(s, size, com)[1] * k + 8, yy, 6, size * 1.1, WHITE, 1, 0)
    return x0, [y0 + i * gap for i in range(len(lines))]


def ty(lt, t, d=.6): return seg(lt, t, t + d)


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def _sticky(w, h):
    p = P(w + 20, h + 20); p.rr((16, 18, w + 14, h + 14), 8, INK, 0).poly([(6, 6), (w, 6), (w, h - 70), (w - 70, h), (6, h)], NOTE).poly([(w, h - 70), (w - 70, h), (w - 70, h - 70)], (232, 180, 50))
    return p.done()


def sticky(img, x, y, w, h, k=1.0, rows=(), size=54, rot=0.0, blank=False):
    """Yellow sticky note; rows = text, or grey pen lines when there is none."""
    if k <= .01: return
    im = _sticky(w, h).copy(); n = max(1, len(rows))
    if not rows and not blank:
        d = ImageDraw.Draw(im)
        for i in range(3): d.rounded_rectangle((44, 64 + i * (h - 110) / 3, w - (44 if i < 2 else 130), 76 + i * (h - 110) / 3), 6, fill=(150, 120, 40, 255))
    put(img, im, x, y, k, rot=rot)
    for i, s in enumerate(rows): txt(img, s, x, y - 12 + (i - (n - 1) / 2) * size * 1.45, size, INK, k if k > .9 else 0)


@functools.lru_cache(maxsize=None)
def calendar(col):
    p = P(420, 400); p.rr((14, 40, 406, 386), 30, WHITE, 7).rr((14, 40, 406, 140), 30, col, 7).rr((18, 108, 402, 140), 0, col, 0).line([(17, 140), (403, 140)], INK, 7)
    for x in (110, 310): p.rr((x - 12, 12, x + 12, 78), 12, STEEL)
    for i in range(12): p.rr((52 + i % 4 * 84, 172 + i // 4 * 66, 104 + i % 4 * 84, 218 + i // 4 * 66), 10, tint(col, .72), 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def trash():
    p = P(220, 240); p.poly([(44, 74), (176, 74), (162, 226), (58, 226)], STEEL).rr((28, 48, 192, 78), 12, tint(STEEL, .3)).rr((84, 20, 136, 50), 10, STEEL)
    for x in (86, 110, 134): p.line([(x, 104), (x, 198)], INK, 8)
    return p.done()


def bust(img, x, y, w, h, mood, col, shirt=ORANGE, k=1.0):
    """A student in a card: the body ends at the bottom edge of the card, never in the air."""
    panel(img, x, y, w, h, k, tint(col, .5), 44); s = (h - 60) / 480
    if k > .9: put(img, person(mood, shirt), x, y + h / 2 - 6 - 240 * s, s)


def gear(img, x, y, lt, s=1.0, k=1.0): put(img, K.gear(62), x, y, s * k, rot=-lt * 70)


def key(img, x, y, s, w=170, k=1.0):
    if k > .01: panel(img, x, y, w, 130, k, WHITE, 24); K.code(img, s, x, y, 62, INK, k)


def num_head(img, n, name, col):
    w = B.text(name, 88, NAVY).width; x = W / 2 + 60
    put(img, B.box(110, 110, 55, col, shadow=6), x - w / 2 - 60, 118); txt(img, str(n), x - w / 2 - 63, 114, 62); txt(img, name, x, 115, 88, NAVY)


def slot(img, x, y, w, h, lt, k, r=40):
    """Dashed place of a card that has not landed yet. True = the card can be drawn."""
    if k < 1: ghost(img, x, y, w, h, lt, r)
    return k > .01


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 05", W / 2, 115, 50, NAVY)
    txt(img, "Comments in JavaScript", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ការសរសេរ Comment ក្នុង JavaScript", W / 2, 400, 64, PINK)
    ed(img, 760, 775, 1200, 480, ["// This is a comment", 'let name = "Dara"; // ឈ្មោះ', "let age = 18; // អាយុ"], 60, 118, glow={0: ease_out(seg(lt, q, q + .5))})
    hop = 40 * abs(math.sin((lt - q) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q else 0
    sticky(img, 1615, 775 + bob(lt, 0, 7) - hop, 380, 360, 1, ("Comment",), 70, 4 + 2 * math.sin(lt * 1.5))


def s_review(img, lt, dur):
    t1, t2 = at("review", "ប្រភេទទិន្នន័យ", dur), at("review", "ប្រាប់", dur); heading(img, "Previous Lesson: Data Types", 1)
    for i, (n, v, c) in enumerate(TYPES):
        x, t = 240 + i * 360, t1 + i * .22; hop = 34 * math.sin(math.pi * seg(lt, t, t + .45))
        vbox(img, x, 600 + bob(lt, i, 5) - hop, "", ((v, 1, 0),) if v else (), .76, 1, c); txt(img, n, x, 790, 54, NAVY)
    k = pop(lt, t2)
    if k <= .01: ghost(img, W / 2, 955, 1060, 130, lt, 60)
    pill(img, "Data Type = What Kind of Data", W / 2, 955, 56, NAVY, WHITE, k)


def s_today(img, lt, dur):
    ta, tb, t = at("today", "ខ្លីមួយ", dur), at("today", "សំខាន់", dur), at("today", "Comment", dur); heading(img, "Today's Lesson", 1); k = pop(lt, t - .1)
    if k <= .01: ghost(img, W / 2, 300, 1100, 200, lt, 40)
    txt(img, "COMMENTS", W / 2, 295, 160, (254, 16, 112), k); ed(img, W / 2, 650, 1240, 380, [("// This is a comment", ty(lt, t + .1, .9)), 'let name = "Dara";'], 72, 130, 0)
    for s, x, tt, c in (("Short", 640, ta, SKY), ("Important", 1280, tb, GOLD)):
        q = pop(lt, tt)
        if q <= .01: ghost(img, x, 955, 440, 130, lt, 60)
        pill(img, s, x, 955, 62, c, INK, q)


def s_what(img, lt, dur):
    t1, t2, t3 = at("what", "អត្ថបទ", dur), at("what", "ពន្យល់", dur), at("what", "កត់ចំណាំ", dur); heading(img, "What is a Comment?", 1); q = ease_out(seg(lt, t2, t2 + .5))
    _, ys = ed(img, 660, 530, 1140, 620, [("// អាយុរបស់ User", ty(lt, t1, .8)), "let age = 18;", "console.log(age);"], 72, 160, glow={0: q})
    sticky(img, 1580, 500 + bob(lt, 0, 7), 480, 440, 1, ("អាយុរបស់", "User") if lt > t1 else (), 72, 3 * math.sin(lt * 1.4)); arrow(img, 1330, 440, 890, ys[0] + 12, q, NOTE, 14)
    k = pop(lt, t3)
    if k <= .01: ghost(img, W / 2, 955, 1080, 130, lt, 60)
    pill(img, "Comment = A Note in Your Code", W / 2, 955, 56, NAVY, WHITE, k)


def runner(img, lt, t, ys, skip, x, step=.62):
    """The gear visits the lines from t on; it swings round the lines in `skip`. -> index of the line it is on."""
    f = max(0.0, min(len(ys) - 1.0, (lt - t) / step)); i = int(f); q = ease_io(min(1, (f - i) * 1.4)); j = min(i + 1, len(ys) - 1)
    out = [70 if n in skip else 0 for n in (i, j)]; gear(img, x + out[0] + (out[1] - out[0]) * q, ys[i] + (ys[j] - ys[i]) * q, lt, .85); return j if q > .6 else i


def s_ignored(img, lt, dur):
    t0, t1, t2 = at("ignored", "ដំណើរការ", dur), at("ignored", "រំលង", dur), at("ignored", "សម្រាប់តែ", dur); heading(img, "JavaScript Ignores Comments", 1); st = max(.5, (t2 - t0) / 3.4)
    n = int(max(0, min(3, (lt - t0) / st + .4))); ls = ["// ឈ្មោះរបស់ User", 'let name = "Dara";', "// បង្ហាញឈ្មោះ", "console.log(name);"]
    _, ys = ed(img, 600, 590, 1020, 760, ls, 62, 155, n if n in (1, 3) and lt > t0 else None); runner(img, lt, t0, ys, {0, 2}, 1050, st)
    for i in (0, 2): pill(img, "Skip", 880, ys[i], 40, NOTE, INK, pop(lt, t1 + (0 if i == 0 else .35)))
    output(img, 1520, 360, 660, 300, "Dara" if lt > t0 + 3 * st else ""); k = pop(lt, t2 - .1)
    if slot(img, 1520, 750, 660, 440, lt, k): bust(img, 1360, 750, 330, 440, "happy", MINT, k=k); panel(img, 1690, 750, 320, 440, k, WHITE, 40); txt(img, "Only for", 1690, 705, 60, NAVY, k); txt(img, "People", 1690, 795, 76, PINK, k)


CODE = ["", "let age = 18;", "", "let doubleAge = age * 2;"]


def two_codes(img, y, h, gap, ks=(1, 1), glow=0.0):
    ed(img, 490, y, 860, h, CODE, 48, gap, title="a.js")
    ed(img, 1430, y, 860, h, [("// អាយុរបស់ User", ks[0]), CODE[1], ("// គុណនឹងពីរ", ks[1]), CODE[3]], 48, gap, title="b.js", glow={0: glow, 2: glow})


def s_compare(img, lt, dur):
    t1, t2, t3 = at("compare", "ខាងឆ្វេង", dur), at("compare", "ខាងស្ដាំ", dur), at("compare", "ពន្យល់", dur); heading(img, "Same Code, Two Ways", 1)
    two_codes(img, 620, 640, 132, (ty(lt, t2 + .2, .6), ty(lt, t2 + .7, .6)), ease_out(seg(lt, max(t3, t2 + 1.3), max(t3, t2 + 1.3) + .4)))
    for s, x, t, c in (("Without Comments", 490, t1, ORANGE), ("With Comments", 1430, t2, MINT)):
        k = pop(lt, t)
        if k <= .01: ghost(img, x, 225, 620, 110, lt, 50)
        pill(img, s, x, 225, 52, c, INK, k)


def s_easier(img, lt, dur):
    t1, t2, t3 = at("easier", "ដំណើរការ", dur), at("easier", "ដូចគ្នា", dur), at("easier", "ងាយស្រួល", dur); heading(img, "Same Result", 1); two_codes(img, 430, 500, 98, glow=ease_out(seg(lt, t3, t3 + .4)))
    for x in (490, 1430):
        arrow(img, x, 695, x, 755, ease_out(seg(lt, t1, t1 + .3))); k = pop(lt, t1 + .3)
        if slot(img, x, 835, 640, 130, lt, k): panel(img, x, 835, 640, 130, k, WHITE, 34); K.code(img, "doubleAge = 36", x, 835, 60, INK, k)
    k = pop(lt, t2)
    if k > .01: put(img, B.box(140, 140, 70, YEL), W / 2, 835, k); K.code(img, "=", W / 2, 832, 96, INK, k)
    put(img, badge("ok", 64), 1835, 210, pop(lt, t3)); k = pop(lt, t3 + .1)
    if k <= .01: ghost(img, 1430, 985, 700, 110, lt, 50)
    pill(img, "Easier to Understand", 1430, 985, 52, MINT, INK, k)


def s_single(img, lt, dur):
    t1, t2 = at("single", "ស្លាស", dur), at("single", "ដើម្បី", dur); num_head(img, 1, "Single-Line Comment", SKY); panel(img, W / 2, 470, 1000, 500, 1, SKYBG, 50)
    for i in (0, 1):
        k = pop(lt, t1 + i * .35); x = W / 2 - 130 + i * 260
        if k <= .01: ghost(img, x, 470, 210, 360, lt, 30)
        K.code(img, "/", x, 460, 380, NOTE, k)
    panel(img, W / 2, 885, 1400, 220, 1, SKYBG, 40); cs(img, "// This is a comment", W / 2 - 20 * 92 * CW / 2, 885, 92, ty(lt, t2, .9))


def s_single_rule(img, lt, dur):
    t1, t2, t3 = at("single_rule", "ស្លាស", dur), at("single_rule", "ក្នុងបន្ទាត់", dur), at("single_rule", "រំលង", dur); heading(img, "Everything After // Is a Comment", 1); s = 'let name = "Dara"; // ឈ្មោះរបស់ User'; size = 72
    x0, ys = ed(img, W / 2, 365, 1720, 270, [s], size, 150, glow={0: ease_out(seg(lt, t1, t1 + .5))}); a, b = line(s[:18], size)[1], line(s, size)[1]; c = line(s[:19], size)[1]
    xl, xr = x0 + a / 2, x0 + (b + c) / 2
    for x, w, col, t, name in ((xl, a, MINT, .3, "JavaScript Runs This"), (xr, b - c, NOTE, t3, "JavaScript Ignores This")):
        k = ease_out(seg(lt, t, t + .4)); rect(img, x, 590, max(10, w * k), 18, col, 8, 5) if k > .02 else None
        q = pop(lt, t + .2)
        if q <= .01: ghost(img, x, 680, 680, 110, lt, 50)
        pill(img, name, x, 680, 48, col, INK, q)
    q = ease_io(seg(lt, .5, max(1.2, t2))); gear(img, 250 + 580 * q, 890, lt, 1.4); d = ImageDraw.Draw(img); d.line((170, 985, 930, 985), fill=INK + (255,), width=12)
    panel(img, 975, 890, 26, 210, 1, RED, 10); sticky(img, xr, 890 + bob(lt, 1, 5), 420, 270, pop(lt, t1 + .3) if t1 > .1 else 1, ("ឈ្មោះរបស់", "User"), 56, 3)


def s_two_places(img, lt, dur):
    ts = at("two_places", "ខាងលើ", dur), at("two_places", "ខាងក្រោយ", dur); heading(img, "Two Places for a Comment", 1)
    k0, k1 = ty(lt, ts[0], .6), ty(lt, ts[1], .6); g = [ease_out(seg(lt, t + .6, t + 1)) for t in ts]
    ed(img, 490, 540, 860, 560, [("// ពិន្ទុដំបូង", k0), "let score = 0;", "console.log(score);"], 56, 150, title="a.js", glow={0: g[0]})
    s = "let lives = 3; // ចំនួនជីវិត"; n = line(s[:15], 48)[1] / line(s, 48)[1]; ed(img, 1430, 540, 860, 560, ["", (s, n + (1 - n) * k1 if k1 > 0 else n - .001), "console.log(lives);"], 48, 150, title="b.js", glow={1: g[1]})
    for x, t, a in ((490, ts[0], "Above the Code"), (1430, ts[1], "Beside the Code")):
        k = pop(lt, t + .2)
        if k <= .01: ghost(img, x, 930, 600, 130, lt, 60)
        pill(img, a, x, 930, 60, MINT, INK, k)


def s_multi(img, lt, dur):
    t0, t1, t2 = at("multi", "ច្រើនបន្ទាត់", dur), at("multi", "ស្លាស ផ្កាយ", dur), at("multi", "ផ្កាយ ស្លាស", dur); num_head(img, 2, "Multi-Line Comment", LILAC)
    for s, a, x, t, c in (("/*", "Open", 350, t1, MINT), ("*/", "Close", 1570, t2, ORANGE)):
        k = pop(lt, t - .1)
        if not slot(img, x, 600, 520, 640, lt, k): continue
        panel(img, x, 600, 520, 640, k, tint(c, .4), 50); rect(img, x, 535, 420 * k, 380 * k, SKYBG, 36, 6); K.code(img, s, x, 535, 260, NOTE, k); txt(img, a, x, 600 + 215 * k, 84, INK, k)
    sticky(img, W / 2, 600 + bob(lt, 0, 6), 560, 560, 1, blank=True)
    for i in range(3): pill(img, f"Line {i + 1}", W / 2, 425 + i * 160, 64, WHITE, INK, pop(lt, t0 + i * .2))


def block(img, lt, ls, y=600, h=780, **kw): return ed(img, 640, y, 1100, h, ls, 60, 110, **kw)


def s_multi_rule(img, lt, dur):
    t1, t2, t3, t4 = (at("multi_rule", w, dur) for w in ("សញ្ញាបើក", "សញ្ញាបិទ", "រំលង", "ទោះបី")); heading(img, "JavaScript Ignores the Whole Block", 1)
    ls = ["/*", "  បន្ទាត់ទីមួយ", "  បន្ទាត់ទីពីរ", "  បន្ទាត់ទីបី", "*/", 'let name = "Dara";']; end = lt > t4 + .8
    x0, ys = block(img, lt, ls, hot=5 if end else 0 if t1 < lt < t2 else 4 if t2 < lt < t3 else None); q = ease_io(seg(lt, t4, t4 + .8)); gear(img, 1110, ys[0] + (ys[5] - ys[0]) * q, lt)
    k = ease_out(seg(lt, 0, .5)); d = ImageDraw.Draw(img); m = (ys[0] + ys[4]) / 2; r = (ys[4] - ys[0]) / 2 * k + 30; d.line([(1215, m - r), (1250, m - r), (1250, m + r), (1215, m + r)], fill=INK + (255,), width=12, joint="curve")
    q = pop(lt, t3)
    if slot(img, 1560, m, 540, 330, lt, q): panel(img, 1560, m, 540, 330, q, NOTE, 44); txt(img, "Comment", 1560, m - 60 * q, 80, INK, q); txt(img, "Ignored", 1560, m + 60 * q, 64, NAVY, q)
    q = pop(lt, t4 + .8)
    if slot(img, 1560, ys[5], 540, 150, lt, q, 34): panel(img, 1560, ys[5], 540, 150, q, MINT, 34); txt(img, "Code Runs", 1560, ys[5], 66, INK, q)


def s_header(img, lt, dur):
    t0, tf = at("header", "ពន្យល់", dur), at("header", "ព័ត៌មាន", dur); ts = [at("header", w, dur) for w in ("ឈ្មោះ", "អ្នកសរសេរ", "កាលបរិច្ឆេទ")]; heading(img, "When Do We Use It?", 1); n = sum(lt > t for t in ts)
    block(img, lt, ["/*", ("  ឈ្មោះ: Quiz Game", ty(lt, tf, .4)), ("  អ្នកសរសេរ: Dara", ty(lt, tf + .3, .4)), ("  កាលបរិច្ឆេទ: 2026", ty(lt, tf + .6, .4)), "*/", "let score = 0;"], 530, 740, hot=n or None, title="quiz-game.js")
    for i, (a, c) in enumerate((("Name", SKY), ("Author", GOLD), ("Date", MINT))):
        y, k = 290 + i * 260, pop(lt, ts[i])
        if not slot(img, 1540, y, 600, 230, lt, k): continue
        panel(img, 1540, y, 600, 230, k, tint(c, .4), 40); txt(img, a, 1650, y, 70, INK, k)
        if k < .9: continue
        if i == 0: put(img, art("game"), 1390, y, .95 * k)
        elif i == 1: put(img, person("happy"), 1390, y + 14, .4 * k)
        else: put(img, calendar(PINK), 1390, y, .46 * k)
    for s, x, t, c in (("Explain Code", 390, t0, LILAC), ("File Information", 890, tf, GOLD)): pill(img, s, x, 975, 50, c, INK, pop(lt, t))


def s_why(img, lt, dur):
    t1, t2, t3 = at("why", "ថ្ងៃនេះ", dur), at("why", "មួយខែ", dur), at("why", "ត្រឡប់", dur); heading(img, "Why Use Comments?", 1)
    for x, t, s, c in ((470, -1, "Today", SKY), (1450, t2, "1 Month Later", PINK)):
        k = pop(lt, t)
        if slot(img, x, 420, 480, 440, lt, k): put(img, calendar(c), x, 410, 1.1 * k); pill(img, s, x, 690, 58, c if c == SKY else NAVY, INK if c == SKY else WHITE, k)
        if k > .9: put(img, art("laptop"), x, 890, 1.35)
    put(img, badge("ok", 50), 650, 830, pop(lt, t1 + .2))
    arrow(img, 760, 420, 1160, 420, ease_out(seg(lt, t2 - .5, t2)), INK, 16)
    for i, x in enumerate((1230, 1670)): put(img, badge("q", 60), x, 860 + bob(lt, i, 12), pop(lt, t3 + i * .2), rot=8 * math.sin(lt * 3 + i))


def story(img, lt, ls, size, gap, mood, col, **kw):
    ed(img, 665, 480, 1250, 520, ls, size, gap, **kw); bust(img, 1590, 480, 520, 520, mood, col)


def s_forget(img, lt, dur):
    t1, t2, t3 = at("forget", "មិនច្បាស់", dur), at("forget", "ភ្លេច", dur), at("forget", "ឆ្ងល់", dur); heading(img, "Hard to Understand", 1)
    story(img, lt, ["let p = 50;", "let x = p * 0.1;"], 84, 170, "confused", ORANGE, hot=(int((lt - t1) * 1.5) % 2 if t1 < lt < t2 else None))
    for i, (x, y) in enumerate(((1370, 280), (1815, 290))): put(img, badge("q", 50), x, y + bob(lt, i, 10), pop(lt, t2 + i * .25), rot=8 * math.sin(lt * 3 + i))
    for i, (s, x, t) in enumerate((("p = ?", 390, t1), ("x = ?", 940, t1 + .5), ("What Does It Do?", 1520, t3))):
        w, k = (420, 420, 640)[i], pop(lt, t)
        if slot(img, x, 900, w, 170, lt, k): panel(img, x, 900, w, 170, k, tint((SKY, GOLD, RED)[i], .5), 40); (txt if i == 2 else K.code)(img, s, x, 900, 64 if i == 2 else 84, INK, k)


def s_clear(img, lt, dur):
    t1, t2, t3 = at("clear", "ឈ្មោះ", dur), at("clear", "បន្ថែម", dur), at("clear", "យល់អំពី", dur); heading(img, "Clear Names + Comments", 1); s = "let discount = price * 0.1; // បញ្ចុះតម្លៃ 10%"; n = line(s[:27], 44)[1] / line(s, 44)[1]
    ls = [("let price = 50;", ty(lt, t1, .4)), (s, n * ty(lt, t1 + .4, .6) + (1 - n) * ty(lt, t2 + .2, .6))] if lt > t1 else ["let p = 50;", "let x = p * 0.1;"]
    story(img, lt, ls, 44, 170, "happy" if lt > t3 else "neutral", MINT, glow={1: ease_out(seg(lt, t2 + .8, t2 + 1.2))} if lt > t1 else None); put(img, badge("ok", 60), 1815, 270, pop(lt, t3))
    for a, x, t, c in (("Clear Names", 330, t1 + .3, SKY), ("Comment", 870, t2 + .2, NOTE), ("Easy to Understand", 1520, t3, MINT)):
        w, k = 640 if x > 1500 else 470, pop(lt, t)
        if slot(img, x, 900, w, 170, lt, k): panel(img, x, 900, w, 170, k, tint(c, .2), 40); txt(img, a, x, 900, 62, INK, k)


def s_team(img, lt, dur):
    t1, t2, t3 = at("team", "មិត្តរួមក្រុម", dur), at("team", "យល់ពី", dur), at("team", "បន្តការងារ", dur); heading(img, "Better Teamwork", 1); bust(img, 280, 540, 460, 620, "happy", SKY)
    k = pop(lt, t1 - .1)
    if slot(img, 1640, 540, 460, 620, lt, k): bust(img, 1640, 540, 460, 620, "happy", GOLD, LILAC, k)
    ed(img, W / 2, 540, 820, 620, ["// បញ្ចុះតម្លៃ 10%", "let discount =", "  price * 0.1;", ("console.log(discount);", ty(lt, t3, .8))], 48, 122, title="shop.js", glow={0: ease_out(seg(lt, t2, t2 + .4))})
    put(img, badge("ok", 56), 460, 260, pop(lt, t2)); put(img, badge("ok", 56), 1460, 260, pop(lt, t2 + .25)); k = pop(lt, t3)
    if k <= .01: ghost(img, W / 2, 960, 900, 120, lt, 60)
    pill(img, "Your Team Can Continue the Work", W / 2, 960, 54, NAVY, WHITE, k)


def score_code(img, y, h, q, hot=None, glow=0.0, size=64, gap=135):
    """The three-line example; q = 0 line 2 is on, 1 = it is commented out."""
    x0, ys = ed(img, 640, y, 1100, h, ["let score = 0;", "// score = 100;" if q >= 1 else "", "console.log(score);"], size, gap, hot, glow={1: glow} if q >= 1 else None)
    if q <= 0: cs(img, "score = 100;", x0, ys[1], size)
    elif q < 1:
        e = ease_io(q); put(img, line("//", size, True)[0], x0 + size * .6, ys[1] - 110 * (1 - e), 1, e); cs(img, "score = 100;", x0 + 3 * size * CW * e, ys[1], size, 1, q > .5)
    return x0, ys


def s_turn_off(img, lt, dur):
    t1, t2 = at("turn_off", "បិទកូដ", dur), at("turn_off", "មិនចាំបាច់", dur); heading(img, "Commenting Out Code", 1); q = seg(lt, t1, t1 + .6)
    score_code(img, 590, 700, q, 1, ease_out(seg(lt, t1 + .6, t1 + 1)), 72, 175); panel(img, 1550, 395, 560, 310, 1, tint(MINT if q < .5 else RED, .5), 44); switch(img, 1550, 360, 1 - ease_io(q), 1.25); txt(img, "Line 2: ON" if q < .5 else "Line 2: OFF", 1550, 490, 56, INK)
    k = pop(lt, t2)
    if slot(img, 1550, 765, 560, 350, lt, k): panel(img, 1550, 765, 560, 350, k, WHITE, 44); put(img, trash(), 1550, 725, .95 * k); put(img, badge("no", 50), 1670, 670, k); txt(img, "No Need to Delete", 1550, 765 + 125 * k, 50, NAVY, k)


def s_off_code(img, lt, dur):
    t1, t2, t3, t4 = (at("off_code", w, dur) for w in ("បន្ទាត់ទីពីរ", "មួយរយ", "ស្លាស", "លទ្ធផល")); heading(img, "Line 2 Is Turned Off", 1)
    score_code(img, 590, 700, 1, 0 if lt < t1 else 1 if lt < t4 else 2, ease_out(seg(lt, t3, t3 + .4)), 72, 175); vbox(img, 1550, 560, "score", (("0", 1, 0),), 1.25, 1, MINT)
    k = pop(lt, t2)
    if k > .01: panel(img, 1340, 300, 220, 140, k, WHITE, 30); K.code(img, "100", 1340, 300, 76, (190, 100, 0), k); put(img, badge("no", 44), 1445, 235, pop(lt, t3))
    output(img, 1550, 865, 560, 260, "0" if lt > t4 + .3 else "")


def s_back_on(img, lt, dur):
    t1, t2 = at("back_on", "លុបសញ្ញា", dur), at("back_on", "ដំណើរការ", dur); heading(img, "Turn It Back On", 1); q = 1 - seg(lt, t1 + .2, t1 + .8)
    score_code(img, 470, 560, q, 2 if lt > t2 + .3 else 1, 1.0 if t1 - .3 < lt else 0); on = lt > t2 + .3
    vbox(img, 1550, 450, "score", (("0", 1, seg(lt, t2 - .1, t2 + .3)), ("100", drop(lt, t2 + .1), 0)), 1.0, 1, MINT); output(img, 1550, 675, 560, 190, "100" if on else "0")
    for x, a, b, i in ((500, "Windows", "Ctrl", 0), (1420, "Mac", "Cmd", 1)):
        k = pop(lt, .4 + i * .3)
        if slot(img, x, 905, 820, 190, lt, k): panel(img, x, 905, 820, 190, k, tint((SKY, LILAC)[i], .5), 40)
        if k > .9: txt(img, a, x - 250, 905, 56, NAVY); key(img, x + 20, 905 + 8 * (lt > t1 and lt < t1 + .3), b, 210); txt(img, "+", x + 165, 905, 64, INK); key(img, x + 290, 905 + 8 * (lt > t1 and lt < t1 + .3), "/", 140)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1)
    for i, (cue, s, a, b, c) in enumerate((("Comment", "", "Comment", "A Note in Your Code", NOTE), ("ស្លាស ពីរ", "//", "Single-Line", "One Line", SKY), ("ស្លាស ផ្កាយ", "/* */", "Multi-Line", "Many Lines", LILAC))):
        t = at("recap", cue, dur) - .1; y, k = 290 + i * 235, pop(lt, t)
        if not slot(img, W / 2, y, 1700, 205, lt, k): continue
        panel(img, W / 2, y, 1700, 205, k, tint(c, .4), 44)
        if k < .9: continue
        if s: rect(img, 370, y, 420, 150, SKYBG, 30, 6); K.code(img, s, 370, y, 100, NOTE)
        else: sticky(img, 370, y, 230, 160, 1)
        txt(img, a, 870, y, 74, INK); txt(img, b, 1430, y, 60, NAVY); put(img, badge("ok", 44), 1790, y - 86, pop(lt, t + .4))
    k = pop(lt, at("recap", "រំលង", dur)); pill(img, "JavaScript Ignores It", W / 2, 960, 50, NAVY, WHITE, k)


def s_final(img, lt, dur):
    t1, t2, t3 = at("final", "ខ្លី", dur), at("final", "ច្បាស់", dur), at("final", "ងាយស្រួលអាន", dur); heading(img, "Write Clean Code", 1); g = ease_out(seg(lt, .3, .8))
    ed(img, 670, 535, 1200, 720, ["/* Lesson 5: Comments */", "// ព័ត៌មាន User", 'let name = "Dara"; // ឈ្មោះ', "let age = 18; // អាយុ", "console.log(name);"], 58, 122, glow={0: g, 1: g, 2: g, 3: g})
    bust(img, 1590, 420, 500, 460, "happy", GOLD); put(img, badge("ok", 60), 1815, 230, pop(lt, t3))
    for s, y, t, c in (("Short", 735, t1, SKY), ("Clear", 875, t2, MINT)):
        k = pop(lt, t)
        if k <= .01: ghost(img, 1590, y, 440, 116, lt, 56)
        pill(img, s, 1590, y, 58, c, INK, k)
    k = pop(lt, t3)
    if k <= .01: ghost(img, W / 2, 975, 900, 100, lt, 50)
    pill(img, "Easy to Read, Easy to Understand", W / 2, 975, 48, NAVY, WHITE, k)


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "ប្រមាណវិធី", dur), at("outro", "ប្រៀបធៀប", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Operators in JavaScript", W / 2, 260, 112, NAVY)
        for i, (s, c) in enumerate((("+", SKY), ("-", MINT), ("*", GOLD), ("/", LILAC), (">", ORANGE), ("<", PINK))):
            x, k = 235 + i * 290, pop(lt, t1 + i * .12 if i < 4 else t2 + (i - 4) * .2)
            if slot(img, x, 540, 250, 250, lt, k): panel(img, x, 540 + bob(lt, i, 6), 250, 250, k, c, 44); K.code(img, s, x, 540 + bob(lt, i, 6), 150, WHITE, k)
        for s, x, tt in (("10 + 5", 525, t1 + .5), ("10 > 5", 1395, t2 + .3)):
            panel(img, x, 850, 800, 260, 1, SKYBG, 44); ccs(img, s, x, 850, 130, ty(lt, tt, .5))
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"what": NAVY, "single": SKY, "multi": LILAC, "why": ORANGE, "turn_off": MINT, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["ប្រាប់"], "today": ["ខ្លីមួយ", "សំខាន់", "Comment"], "what": ["កត់ចំណាំ"], "ignored": ["រំលង", "សម្រាប់តែ"], "compare": ["ខាងឆ្វេង", "ខាងស្ដាំ"],
        "easier": ["ដូចគ្នា", "ងាយស្រួល"], "single": ["ស្លាស"], "single_rule": ["រំលង"], "two_places": ["ខាងលើ", "ខាងក្រោយ"], "multi": ["ស្លាស ផ្កាយ", "ផ្កាយ ស្លាស"],
        "multi_rule": ["រំលង"], "header": ["ឈ្មោះ", "អ្នកសរសេរ", "កាលបរិច្ឆេទ"], "why": ["មួយខែ"], "forget": ["ភ្លេច", "ឆ្ងល់"], "clear": ["បន្ថែម", "យល់អំពី"],
        "team": ["មិត្តរួមក្រុម", "បន្តការងារ"], "turn_off": ["បិទកូដ", "មិនចាំបាច់"], "off_code": ["មួយរយ", "លទ្ធផល"], "back_on": ["ដំណើរការ"],
        "recap": ["Comment", "ស្លាស ពីរ", "ស្លាស ផ្កាយ"], "final": ["ខ្លី", "ច្បាស់"], "outro": ["ប្រមាណវិធី", "ប្រៀបធៀប"]}


def clicks(scene, dur):
    """Seconds into the scene of every mouse / key click on screen."""
    return [at("back_on", "លុបសញ្ញា", dur)] if scene == "back_on" else []
