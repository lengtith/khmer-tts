"""Functions (JavaScript course, lesson 10, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
A function is a machine: values go in on the left, the answer comes out on the right.
function = blue, parameter = gold, argument = green, return = red, default = purple in every scene. Helpers: lesson 9 (js_loops/jslp_scenes.py).
"""
import functools, json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_loops")]
import jslp_scenes as V  # noqa: E402
from jslp_scenes import (B, C, DARK, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, NAVY, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, arrow, badge, bob, boxed, code, corner, ease_io, ease_out, ed, ghost, heading, logo,
                         panel, pill, pop, put, rect, seg, slot, stop, tint, txt, warn)

HOLD = {"title": .4, "what": 1.0, "why": 1.0, "create": 1.4, "regular": 1.2, "call": 1.0, "crun": 1.2, "many": 1.3, "problem": 1.1, "param": 1.3, "arg": 1.2, "argrun": 1.4, "others": 1.4,
        "two": 1.3, "order": 2.2, "default": 1.3, "defno": 1.9, "defyes": 1.9, "return": 1.2, "add": 1.3, "store": 1.3, "stop": 1.3, "arrow": 1.3, "compare": 1.6, "recap": 2.4, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
GREET = ["function greeting() {", '  console.log("Hello World");', "}"]
NAME = ["function greeting(name) {", '  console.log("Hello " + name);', "}"]
INTRO = ["function introduce(name, age) {", '  console.log("My name is " + name +', '    " and I am " + age + " years old.");', "}"]
INTRO18 = ["function introduce(name, age = 18) {"] + INTRO[1:]
ADD = ["function add(a, b) {", "  return a + b;", "}"]
ARROW = ["const add = (a, b) => {", "  return a + b;", "};"]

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


_parts = C.parts


def parts(s, com):
    return [(t, (255, 140, 190) if t in ("function", "return", "const") and not com else c) for t, c in _parts(s, com)]


C.parts = parts


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def body():
    """The function machine, 640 x 520: pipe in, screen, pipe out."""
    p = P(640, 520)
    p.rr((170, 440, 230, 510), 12, NAVY, 0).rr((410, 440, 470, 510), 12, NAVY, 0)
    p.rr((20, 210, 130, 320), 18, STEEL, 8).rr((510, 210, 620, 320), 18, STEEL, 8).rr((8, 192, 48, 338), 14, GOLD, 8).rr((592, 192, 632, 338), 14, RED, 8)
    p.line([(320, 60), (320, 24)], INK, 12).el(320, 24, 20, 20, RED, 7).rr((110, 60, 530, 460), 56, SKY, 9).rr((150, 110, 490, 310), 28, DARK, 8)
    return p.el(400, 385, 17, 17, GOLD, 6).el(450, 385, 17, 17, MINT, 6).done()


@functools.lru_cache(maxsize=None)
def gear():
    p = P(200, 200)
    for c, w, g in ((INK, 46, 0), (GOLD, 30, 7)):
        for a in range(0, 360, 45): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); p.line([(100 + 40 * x, 100 + 40 * y), (100 + (76 - g / 2) * x, 100 + (76 - g / 2) * y)], c, w)
        p.el(100, 100, 66 - g, 66 - g, c, 0)
    return p.el(100, 100, 24, 24, WHITE, 7).done()


def machine(img, x, y, s, label, size, lt, on=True):
    put(img, body(), x, y, s); put(img, gear(), x - 90 * s, y + 125 * s, .5 * s, rot=-lt * 160 if on else 0); C.ccs(img, label, x, y - 50 * s, size)


def chip(img, s, x, y, c, k=1.0, w=150, z=100):
    if k > .01: rect(img, x, y, w, 150, c, 40, 8, k)
    if k > .3: txt(img, s, x, y - 4 * k, z, INK, k)


def console(img, x, y, w, h, outs, lt, size=80, gap=130):
    """Output window. outs = (text, time)."""
    panel(img, x, y, w, h, 1, DARK, 40); txt(img, "Output", x - w / 2 + 115, y - h / 2 + 42, 44, (150, 165, 200), 1, "Medium")
    for j, (s, t) in enumerate(outs): txt(img, s, x, y + 14 + (j - (len(outs) - 1) / 2) * gap, size, GREEN, pop(lt, t))


def cards(img, lt, items, y=870, h=330):
    """A row of cards: (code or None, words, time, colour)."""
    n = len(items); w = 1780 / n - 40
    for j, (s, a, t, c) in enumerate(items):
        x, k = W / 2 + (j - (n - 1) / 2) * (1780 / n + 10), pop(lt, t); w = int(1780 / n - 40)
        if not slot(img, x, y, w, h, lt, k, 46): continue
        panel(img, x, y, w, h, k, tint(c, .45), 46)
        if k < .9: continue
        z = min(64, int(w / max(8, len(a)) * 1.55))
        if s: cw = min(w - 50, max(200, int(len(s) * 46 + 90))); code(img, s, x, y - 55, cw, 130, min(76, int((cw - 50) / len(s) / C.CW)), 1, 30); txt(img, a, x, y + 85, z, INK)
        else: txt(img, a, x, y - 3, min(88, int(w / max(8, len(a)) * 1.5)), INK)


def back_up(img, lt, t, y0, y1, x=1168):
    """Line that runs from the call back up to the function."""
    q = ease_out(seg(lt, t, t + .5))
    if q > 0: rect(img, x, y0 - (y0 - y1) * q / 2, 16, (y0 - y1) * q, MINT, 6, 0); rect(img, x - 20, y0, 56, 16, MINT, 6, 0)
    arrow(img, x + 6, y1, x - 95, y1, ease_out(seg(lt, t + .5, t + .75)), MINT, 16)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); machine(img, 480, 570, 1.22, "function", 72, lt)
    pill(img, "LESSON 10", 1380, 150, 54, NAVY); txt(img, "Functions", 1380, 325, 176, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "សរសេរម្ដង ប្រើបានច្រើនដង", 1380, 495, 64, PINK)
    for i, (s, c) in enumerate((("parameter", GOLD), ("argument", MINT), ("return", RED), ("=>", LILAC))):
        hop = 30 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0; x, y = 1155 + i % 2 * 450, 700 + i // 2 * 225 + bob(lt, i, 4) - hop
        panel(img, x, y, 420, 195, 1, tint(c, .3), 42); code(img, s, x, y, 360, 135, 56, 1, 28)


def s_what(img, lt, dur):
    v = "what"; t0, t1, t2 = at(v, "សរសេរតែម្ដង", dur), at(v, "ហៅប្រើ", dur), at(v, "ច្រើនដង", dur); heading(img, "What is a Function?", 1, 84)
    panel(img, 500, 610, 800, 830, 1, tint(SKY, .6), 56); machine(img, 500, 520, 1.08, "function", 64, lt); k = pop(lt, t0)
    if k < 1: ghost(img, 500, 930, 480, 120, lt, 60)
    pill(img, "Write Once", 500, 930, 64, NAVY, WHITE, k)
    for i in range(3):
        y, t = 295 + i * 225, t1 + i * .3; arrow(img, 925, 520 + (i - 1) * 60, 1045, y + (520 - y) * .15, ease_out(seg(lt, t - .25, t)), INK, 14); k = pop(lt, t)
        if not slot(img, 1445, y, 760, 195, lt, k, 44): continue
        panel(img, 1445, y, 760, 195, k, tint(MINT, .45), 44)
        if k > .9: code(img, "greeting();", 1400, y, 560, 130, 76); put(img, badge("ok", 48), 1755, y)
    k = pop(lt, max(t2, t1 + .9))
    if k < 1: ghost(img, 1445, 965, 640, 120, lt, 60)
    pill(img, "Use Many Times", 1445, 965, 64, GOLD, INK, k)


def s_why(img, lt, dur):
    v = "why"; heading(img, "Why Use Functions?", 1, 84)
    for j, (a, b, cue, c) in enumerate((("No Repeated", "Code", "មិនបាច់", SKY), ("Clean", "Code", "ស្អាត", MINT), ("Easy to", "Manage", "ងាយស្រួល", GOLD))):
        x, k = 340 + j * 620, pop(lt, at(v, cue, dur))
        if not slot(img, x, 610, 570, 780, lt, k, 56): continue
        panel(img, x, 610, 570, 780, k, tint(c, .45), 56)
        if k < .9: continue
        if j == 2: put(img, gear(), x - 60, 430, 1.35, rot=-lt * 60); put(img, gear(), x + 118, 525, .8, rot=lt * 100 + 20)
        else:
            for d in ((60, 30, 0) if j == 0 else (0,)):                 # copies behind = the same code again and again
                rect(img, x - 20 + d, 455 - d * .9, 330, 250, SKYBG, 30, 7)
            for i, (w, e) in enumerate(((190, PINK), (130, GOLD), (170, GREEN))): rect(img, x - 150 + w / 2, 395 + i * 58, w, 24, e, 12, 0)
            put(img, badge("no" if j == 0 else "ok", 62), x + 150, 575)
        txt(img, a, x, 760, 78, INK); txt(img, b, x, 870, 78, INK)


def s_create(img, lt, dur):
    v = "create"; ts = [at(v, s, dur) for s in ("ប្រើពាក្យ", "ដាក់ឈ្មោះ", "វង់ក្រចក", "សញ្ញាដង្កៀប")]; tc = at(v, "សរសេរកូដ", dur); heading(img, "Create a Function", 1, 84); z = 86
    x0, ys = ed(img, W / 2, 425, 1780, 510, GREET, z, 140, hot=1 if tc < lt < ts[3] + .8 else None)
    for (i, n), t, c in zip(((0, 8), (9, 8), (17, 2), (20, 1)), ts, (SKY, GOLD, MINT, LILAC)): boxed(img, x0, ys[0], z, GREET[0], i, n, t, lt, c)
    boxed(img, x0, ys[2], z, GREET[2], 0, 1, ts[3], lt, LILAC)
    cards(img, lt, [(s, a, t, c) for (s, a, c), t in zip((("function", "Keyword", SKY), ("greeting", "Name", GOLD), ("( )", "Parentheses", MINT), ("{ }", "Curly Braces", LILAC)), ts)])


def s_regular(img, lt, dur):
    k = pop(lt, at("regular", "ធម្មតា", dur) - .2); heading(img, "Regular Function", 1, 84); ed(img, W / 2, 425, 1780, 510, GREET, 86, 140)
    if slot(img, W / 2, 870, 1240, 300, lt, k, 56):
        panel(img, W / 2, 870, 1240, 300, k, tint(SKY, .45), 56)
        if k > .9: code(img, "function", W / 2 - 330, 870, 460, 150, 84); txt(img, "= Regular", W / 2 + 250, 866, 104, INK)


def s_call(img, lt, dur):
    v = "call"; t0, t1, t2 = at(v, "មិនដំណើរការ", dur), at(v, "សរសេរឈ្មោះ", dur), at(v, "បន្ថែម", dur); heading(img, "Call a Function", 1, 84)
    ed(img, 645, 400, 1130, 480, GREET, 54, 115); panel(img, 645, 855, 1130, 370, 1, tint(SKY, .6), 46); z = 110; w = z * .602; x0 = 645 - 5.5 * w; q = seg(lt, t1, t1 + .7)
    code(img, "", 645, 800, 860, 190, z)
    if q > 0: C.cs(img, "greeting" if lt < t2 else "greeting();", x0, 800, z, q if lt < t2 else 1) if hasattr(C, "cs") else None
    for s, x, t, c in (("Name", x0 + 4 * w, t1 + .4, GOLD), ("( )", x0 + 9 * w, t2 + .1, MINT)):
        k = pop(lt, t)
        if k < 1: ghost(img, x, 970, 230, 100, lt, 50)
        pill(img, s, x, 970, 52, c, INK, k)
    console(img, 1555, 605, 650, 890, [], lt); k = pop(lt, t0)
    if k < 1: ghost(img, 1555, 605, 500, 130, lt, 60)
    pill(img, "Not Running", 1555, 605, 64, RED, WHITE, k)


def s_crun(img, lt, dur):
    v = "crun"; t0, t1, t2 = at(v, "ហៅវា", dur), at(v, "ដំណើរការ", dur), at(v, "បង្ហាញ", dur); heading(img, "Run the Function", 1, 84)
    _, ys = ed(img, 645, 605, 1130, 890, GREET + ["", "greeting();"], 54, 122, hot=1 if lt > t1 else 0 if lt > t0 + .7 else 4)
    back_up(img, lt, t0, ys[4], ys[0]); console(img, 1555, 605, 650, 890, [("Hello World", t2)], lt, 88); k = pop(lt, t1)
    if k < 1: ghost(img, 645, 955, 480, 110, lt, 55)
    pill(img, "Running", 645, 955, 56, MINT, INK, k)


def calls(img, lt, head, ls, items, size, note, tn):
    """The function, then one call after another. items = (call, output, time it runs)."""
    heading(img, head, 1, 84); n = len(ls) + 1; now = [i for i, c in enumerate(items) if lt >= c[2]]
    rows = ls + [""] + [(c, 1 if t < 0 else seg(lt, t - .45, t - .1)) for c, _, t in items]
    ed(img, 645, 605, 1130, 890, rows, size, 100, hot=n + now[-1] if now else None); console(img, 1555, 605, 650, 890, [(o, t) for _, o, t in items], lt, 84, 150)
    k = pop(lt, tn)
    if k < 1: ghost(img, 1555, 955, 440, 110, lt, 55)
    pill(img, note, 1555, 955, 56, GOLD, INK, k)


def s_many(img, lt, dur):
    v = "many"; t0, t1 = at(v, "ហៅបីដង", dur), at(v, "បង្ហាញបីដង", dur); calls(img, lt, "Use It Again", GREET, [("greeting();", "Hello World", t) for t in (t0, (t0 + t1) / 2, t1)], 54, "3 Times", t1 + .5)


def s_problem(img, lt, dur):
    v = "problem"; t0, t1 = at(v, "ដដែល", dur), at(v, "ចុះបើ", dur); heading(img, "One Small Problem", 1, 84)
    panel(img, 500, 610, 860, 830, 1, tint(RED, .6), 56); console(img, 500, 510, 760, 540, [("Hello World", -9)] * 3, lt, 84, 130); k = pop(lt, t0)
    if k < 1: ghost(img, 500, 915, 640, 130, lt, 60)
    pill(img, "Always the Same", 500, 915, 64, RED, WHITE, k); k = pop(lt, t1)
    if slot(img, 1420, 610, 860, 830, lt, k, 56):
        panel(img, 1420, 610, 860, 830, k, tint(GOLD, .5), 56)
        if k > .9: put(img, badge("q", 150), 1420, 460 + bob(lt, 0, 10)); txt(img, "Different", 1420, 740, 112, INK); txt(img, "Message?", 1420, 880, 112, INK)


def s_param(img, lt, dur):
    v = "param"; t0, t1, t2 = at(v, "ប៉ារ៉ាម៉ែត្រ។", dur), at(v, "អថេរ", dur), at(v, "ទទួលទិន្នន័យ", dur); heading(img, "Parameter", 1, 84); z = 84
    x0, ys = ed(img, W / 2, 425, 1780, 510, NAME, z, 140); boxed(img, x0, ys[0], z, NAME[0], 18, 4, t0, lt, GOLD); boxed(img, x0, ys[1], z, NAME[1], 25, 4, t2, lt, GOLD)
    cards(img, lt, [("name", "Parameter", t0, GOLD), ("( )", "Variable", t1, SKY), ("name", "Receives Data", t2, MINT)])


def s_arg(img, lt, dur):
    """"Dara" is typed in the call, goes into the parameter `name`, and then gets its name: Argument."""
    v = "arg"; t0, t1, t2, t3 = at(v, "ដារ៉ា", dur), at(v, "តម្លៃពិត", dur), at(v, "ផ្ដល់ទៅឱ្យ", dur), at(v, "អាគុយម៉ង់", dur); heading(img, "Argument", 1, 84); s = 'greeting("Dara");' if lt > t0 else "greeting();"; z = 104
    x0 = W / 2 - 17 * z * C.CW / 2; code(img, "", W / 2, 285, 1240, 200, z); C.cs(img, s, x0, 283, z)
    if lt > t0: boxed(img, x0, 283, z, s, 9, 6, t0, lt, MINT)
    machine(img, 1420, 745, 1.12, "greeting", 66, lt, lt > t2); k = pop(lt, t1)
    if slot(img, 480, 745, 780, 590, lt, k, 56):
        panel(img, 480, 745, 780, 590, k, tint(MINT, .45), 56)
        if k > .9:
            code(img, '"Dara"', 480, 580, 460, 160, 96); txt(img, "Real Value", 480, 740, 80, INK); q = pop(lt, t3)
            if q < 1: ghost(img, 480, 915, 560, 160, lt, 70)
            pill(img, "= Argument", 480, 915, 78, NAVY, WHITE, q)
    q = ease_io(seg(lt, t2, t2 + 1.1)); k = pop(lt, t2 + .5)
    if k < 1: ghost(img, 1045, 565, 220, 100, lt, 50)
    pill(img, "name", 1045, 565, 56, GOLD, INK, k)
    if 0 < q < 1: chip(img, "Dara", 860 + 230 * q, 750, MINT, 1 - .35 * q, 270, 84)


def s_argrun(img, lt, dur):
    v = "argrun"; t0, t1 = at(v, "ទទួល", dur), at(v, "ហេឡូ", dur); heading(img, "Parameter Gets the Value", 1, 84); z = 50
    x0, ys = ed(img, 645, 605, 1130, 890, NAME + ["", 'greeting("Dara");'], z, 130, hot=1 if lt > t1 - .3 else 0 if lt > t0 else 4)
    boxed(img, x0, ys[4], z, 'greeting("Dara");', 9, 6, 0, lt, MINT); boxed(img, x0, ys[0], z, NAME[0], 18, 4, t0, lt, GOLD); back_up(img, lt, t0 - .5, ys[4], ys[0])
    panel(img, 1555, 325, 650, 330, 1, tint(GOLD, .5), 44); k = pop(lt, t0 + .3)
    if k < 1: ghost(img, 1555, 325, 560, 170, lt, 34)
    code(img, 'name = "Dara"', 1555, 325, 560, 170, 62, k); console(img, 1555, 780, 650, 540, [("Hello Dara", t1 + .2)], lt, 96)


def s_others(img, lt, dur):
    v = "others"; t0, t1 = at(v, "សុខា", dur), at(v, "លីណា", dur); calls(img, lt, "Any Value You Want", NAME, [('greeting("Dara");', "Hello Dara", -9), ('greeting("Sokha");', "Hello Sokha", t0), ('greeting("Lina");', "Hello Lina", t1 + .1)], 50, "Same Function", t1 + .6)


def s_two(img, lt, dur):
    v = "two"; t0, t1, t2 = at(v, "ឈ្មោះ", dur), at(v, "និងអាយុ", dur), at(v, "សញ្ញាក្បៀស", dur); heading(img, "Multiple Parameters", 1, 84); z = 62
    x0, ys = ed(img, W / 2, 425, 1780, 510, INTRO, z, 102); boxed(img, x0, ys[0], z, INTRO[0], 19, 4, t0, lt, GOLD); boxed(img, x0, ys[0], z, INTRO[0], 25, 3, t1, lt, MINT); boxed(img, x0, ys[0], z, INTRO[0], 23, 1, t2, lt, LILAC)
    cards(img, lt, [("name", "Parameter 1", t0, GOLD), ("age", "Parameter 2", t1, MINT), (",", "Comma", t2, LILAC)])


def s_order(img, lt, dur):
    v = "order"; t0, t1 = at(v, "ដារ៉ា", dur), at(v, "ម្ភៃ", dur); heading(img, "Same Order", 1, 84); s = 'introduce("Dara", 20);'; z = 84; w = z * C.CW; x0 = W / 2 - len(s) * w / 2
    code(img, s, W / 2, 275, 1280, 180, z)
    for i, n, x, a, b, t, c in ((10, 6, 500, "1", 'name = "Dara"', t0, GOLD), (18, 2, 1420, "2", "age = 20", t1, MINT)):
        boxed(img, x0, 273, z, s, i, n, t, lt, c); arrow(img, x0 + (i + n / 2) * w, 375, x + (150 if x < 900 else 0), 475, ease_out(seg(lt, t, t + .35)), INK, 14); k = pop(lt, t + .3)
        if not slot(img, x, 595, 860, 220, lt, k, 46): continue
        panel(img, x, 595, 860, 220, k, tint(c, .45), 46)
        if k > .9: txt(img, a, x - 350, 590, 110, INK); code(img, b, x + 55, 595, 640, 150, 70)
    console(img, W / 2, 890, 1780, 280, [("My name is Dara and I am 20 years old.", t1 + .9)], lt, 80)


def s_default(img, lt, dur):
    v = "default"; t0, t1, t2 = at(v, "មិនចាំបាច់", dur), at(v, "កំណត់តម្លៃ", dur), at(v, "ឌីហ្វល", dur); heading(img, "Default Parameter", 1, 84); z = 62; ls = INTRO18 if lt > t1 else INTRO
    x0, ys = ed(img, W / 2, 425, 1780, 510, ls, z, 102)
    if lt > t1: boxed(img, x0, ys[0], z, INTRO18[0], 25, 8, t1, lt, LILAC)
    cards(img, lt, [('introduce("Dara");', "No age Given?", t0, GOLD), ("age = 18", "Default Parameter", t2, LILAC)])


def given(img, lt, head, call, age, note, ta, tb, to, c, box=None):
    """introduce() with a default age: what age becomes, and what the console shows."""
    heading(img, head, 1, 84); z = 54; x0, ys = ed(img, W / 2, 470, 1780, 620, INTRO18 + ["", call], z, 86, hot=1 if lt > to else 0 if lt > tb else 5)
    boxed(img, x0, ys[0], z, INTRO18[0], 25, 8, box, lt, LILAC) if box is not None else boxed(img, x0, ys[5], z, call, 18, 2, ta, lt, c)
    pill(img, note, 1120, ys[5], 48, c, INK, pop(lt, ta)); k = pop(lt, tb)
    if k < 1: ghost(img, 1585, ys[4] + 20, 440, 160, lt, 34)
    code(img, f"age = {age}", 1585, ys[4] + 20, 440, 160, 80, k); console(img, W / 2, 925, 1780, 230, [(f"My name is Dara and I am {age} years old.", to)], lt, 76)


def s_defno(img, lt, dur):
    v = "defno"; t0, t1 = at(v, "មិនផ្ដល់", dur), at(v, "នឹងប្រើ", dur); given(img, lt, "No age? Use the Default", 'introduce("Dara");', 18, "No age", t0, t1, t1 + .9, GOLD, at(v, "ស្មើ", dur))


def s_defyes(img, lt, dur):
    v = "defyes"; t0, t1 = at(v, "ផ្ដល់តម្លៃ", dur), at(v, "នឹងប្រើ", dur); given(img, lt, "New age? Use the New One", 'introduce("Dara", 25);', 25, "New age", t0, t1, t1 + .9, MINT)


def s_return(img, lt, dur):
    v = "return"; t0, t1, t2 = at(v, "បង្ហាញ", dur), at(v, "ផ្ដល់តម្លៃ", dur), at(v, "រីធើន", dur); heading(img, "return", 1, 92); z = 92
    x0, ys = ed(img, W / 2, 425, 1780, 510, ADD, z, 140, hot=1 if lt > t2 else None); boxed(img, x0, ys[1], z, ADD[1], 2, 6, t2, lt, RED)
    cards(img, lt, [("console.log", "Shows a Value", t0, SKY), ("return", "Gives a Value Back", t1, RED)])


def s_add(img, lt, dur):
    v = "add"; t0, t1, t2, t3, t4 = at(v, "អេ បូក", dur), at(v, "ប្រាំ និង", dur), at(v, "លេខបី", dur), at(v, "នឹងផ្ដល់", dur), at(v, "លេខប្រាំបី", dur); heading(img, "Two Numbers In, One Out", 1, 84)
    code(img, "add(5, 3)", W / 2, 245, 640, 140, 88, max(.92, pop(lt, t1)) if lt > t1 else 1); machine(img, W / 2, 650, 1.2, "a + b" if lt > t0 else "add", 96, lt, lt > t3 - .2); q = ease_io(seg(lt, t3 - .2, t3 + .4))
    for s, y, t, c in (("5", 540, t1, GOLD), ("3", 770, t2, MINT)):
        k = pop(lt, t)
        if k < 1: ghost(img, 330, y, 170, 170, lt, 40)
        if q < 1: chip(img, s, 330 + 260 * q, y + (655 - y) * q, c, k * (1 - .45 * q), 170, 120)
    q = ease_out(seg(lt, t4 - .1, t4 + .5))
    if q < 1: ghost(img, 1590, 655, 230, 230, lt, 50)
    if q > 0: rect(img, 1360 + 230 * q, 655, 230, 230, RED, 50, 8, .4 + .6 * q)
    if q > .9: txt(img, "8", 1590, 650, 170, WHITE)
    k = pop(lt, t4 + .3)
    if k < 1: ghost(img, 1590, 880, 400, 110, lt, 55)
    pill(img, "return 8", 1590, 880, 60, NAVY, WHITE, k)


def s_store(img, lt, dur):
    v = "store"; t0, t1, t2 = at(v, "រក្សាទុក", dur), at(v, "console", dur), at(v, "គឺលេខប្រាំបី", dur); heading(img, "Keep the Result", 1, 84); ls = ["let result = add(5, 3);", "console.log(result);"]; z = 66
    x0, ys = ed(img, 645, 365, 1130, 410, ls, z, 130, hot=1 if lt > t1 else 0); boxed(img, x0, ys[0], z, ls[0], 4, 6, t0, lt, GOLD); panel(img, 645, 825, 1130, 430, 1, tint(GOLD, .5), 50)
    k = pop(lt, at(v, "ប្រើពេលក្រោយ", dur)); (ghost(img, 910, 685, 420, 90, lt, 45) if k < 1 else None); pill(img, "Use It Later", 910, 685, 50, NAVY, WHITE, k)
    txt(img, "Variable", 380, 690, 64, INK); code(img, "result", 380, 875, 460, 170, 100); txt(img, "=", 700, 870, 130, INK); k = ease_out(seg(lt, t0, t0 + .5)); ghost(img, 910, 875, 210, 210, lt, 50)
    if k > 0: rect(img, 910, 875 - 60 * (1 - k), 210, 210, RED, 50, 8, .6 + .4 * k)
    if k > .9: txt(img, "8", 910, 870, 160, WHITE)
    console(img, 1555, 605, 650, 890, [("8", t2)], lt, 260)


def s_stop(img, lt, dur):
    v = "stop"; t0, t1, t2, t3 = at(v, "រីធើន", dur), at(v, "ឈប់ធ្វើការ", dur), at(v, "កូដដែល", dur), at(v, "មិនដំណើរការ", dur); heading(img, "Be Careful!", 1, 84); ls = [ADD[0], ADD[1], '  console.log("Done");', "}"]; z = 78
    put(img, warn(), 1420, 110, .42 * (1 + .06 * math.sin(lt * 8))); x0, ys = ed(img, W / 2, 445, 1780, 550, ls, z, 112, hot=1 if lt > t0 else 0); boxed(img, x0, ys[1], z, ls[1], 2, 6, t0, lt, RED); put(img, stop(), 1130, ys[1], .5 * pop(lt, t1))
    q = ease_out(seg(lt, t3, t3 + .4)); w = 20 * z * C.CW
    if q > 0: rect(img, x0 + 2 * z * C.CW + w * q / 2, ys[2], w * q, 10, RED, 5, 0)
    pill(img, "Not Run", 1470, ys[2], 54, STEEL, INK, pop(lt, t3))
    cards(img, lt, [("return", "Stop Here", t1, RED), (None, "Code Below: Not Run", t3, STEEL)], 890, 300)


def s_arrow(img, lt, dur):
    v = "arrow"; t0, t1, t2, t3 = at(v, "អែរ៉ូ", dur), at(v, "ស្មើ", dur), at(v, "ធំជាង", dur), at(v, "ព្រួញ", dur); heading(img, "Arrow Function", 1, 84); z = 92
    x0, ys = ed(img, W / 2, 425, 1780, 510, ARROW, z, 140); boxed(img, x0, ys[0], z, ARROW[0], 19, 2, t1, lt, LILAC); cards_y = 870
    for s, x, t, c in (("=", 330, t1, SKY), (">", 750, t2, GOLD)):
        k = pop(lt, t)
        if slot(img, x, cards_y, 290, 290, lt, k, 50): panel(img, x, cards_y, 290, 290, k, tint(c, .45), 50); code(img, s, x, cards_y, 220, 190, 150, k)
    txt(img, "+", 540, 865, 110, INK); txt(img, "=", 985, 865, 110, INK); k = pop(lt, t3)
    if slot(img, 1450, cards_y, 760, 300, lt, k, 50):
        panel(img, 1450, cards_y, 760, 300, k, tint(LILAC, .4), 50)
        if k > .9: code(img, "=>", 1270, cards_y, 280, 190, 150); arrow(img, 1480 + bob(lt, 0, 12), cards_y, 1760 + bob(lt, 0, 12), cards_y, 1, INK, 26)


def s_compare(img, lt, dur):
    v = "compare"; t0, t1 = at(v, "លទ្ធផល", dur), at(v, "របៀបសរសេរ", dur); heading(img, "Two Ways to Write It", 1, 84)
    for x, ls, s, f, c, b in ((490, ADD, "Regular Function", "regular.js", SKY, (0, 8)), (1430, ARROW, "Arrow Function", "arrow.js", LILAC, (19, 2))):
        x0, ys = ed(img, x, 390, 890, 440, ls, 52, 110, title=f); boxed(img, x0, ys[0], 52, ls[0], *b, t1, lt, c); pill(img, s, x, 690, 60, c, INK); k = pop(lt, t0)
        if not slot(img, x, 855, 890, 170, lt, k, 46): continue
        panel(img, x, 855, 890, 170, k, tint(c, .5), 46)
        if k > .9: code(img, "add(5, 3)", x - 170, 855, 440, 125, 72); arrow(img, x + 75, 855, x + 200, 855, 1, INK, 16); txt(img, "8", x + 300, 850, 130, INK)
    k = pop(lt, t0 + .5)
    if k < 1: ghost(img, W / 2, 1000, 420, 80, lt, 40)
    pill(img, "Same Result", W / 2, 1000, 42, MINT, INK, k)


def s_recap(img, lt, dur):
    v = "recap"; t3 = at(v, "រីធើន", dur); heading(img, "What We Learned Today", 1, 84)
    for i, (s, a, t, c) in enumerate((("Function", "Write Once, Use Many Times", at(v, "ហ្វាំងសិន", dur), SKY), ("Parameter", "Receives Data", at(v, "ប៉ារ៉ាម៉ែត្រ", dur), GOLD), ("Argument", "The Value We Give", at(v, "អាគុយម៉ង់", dur), MINT),
                                      ("return", "Gives a Value Back", t3, RED), ("Default Parameter", "Used When No Value is Given", t3 + 1.4, LILAC), ("Arrow Function", "Another Way to Write It", t3 + 2.0, STEEL))):
        x, y, k = 500 + i % 2 * 920, 325 + i // 2 * 275, pop(lt, t)
        if not slot(img, x, y, 880, 245, lt, k, 46): continue
        panel(img, x, y, 880, 245, k, tint(c, .4), 46)
        if k > .9: txt(img, s, x, y - 45, 80, INK); txt(img, a, x, y + 58, 52, INK, 1, "Medium")


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1 = at("outro", "សរសេរ", dur) - .5; st = (t - .5 - t1) / 4; heading(img, "Your Turn!", 1, 92); ls = ["function hello() {", "  // your code", "}", "", "hello();"]
        ed(img, W / 2, 525, 1500, 710, [(s, seg(lt, t1 + i * st, t1 + (i + .8) * st)) if s else "" for i, s in zip((0, 1, 2, 2, 3), ls)], 84, 118); pill(img, "Write Your Own Function", W / 2, 980, 60, NAVY); return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"create": SKY, "param": GOLD, "default": LILAC, "return": RED, "arrow": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"what": ["សរសេរតែម្ដង", "ហៅប្រើ"], "why": ["មិនបាច់", "ស្អាត", "ងាយស្រួល"], "create": ["ប្រើពាក្យ", "ដាក់ឈ្មោះ", "វង់ក្រចក", "សញ្ញាដង្កៀប"], "regular": ["ធម្មតា"], "call": ["មិនដំណើរការ", "សរសេរឈ្មោះ", "បន្ថែម"],
        "crun": ["ដំណើរការ", "បង្ហាញ"], "many": ["ហៅបីដង", "បង្ហាញបីដង"], "problem": ["ដដែល", "ចុះបើ"], "param": ["ប៉ារ៉ាម៉ែត្រ។", "អថេរ", "ទទួលទិន្នន័យ"], "arg": ["ដារ៉ា", "តម្លៃពិត", "អាគុយម៉ង់"], "argrun": ["ទទួល", "ហេឡូ"],
        "others": ["សុខា", "លីណា"], "two": ["ឈ្មោះ", "និងអាយុ", "សញ្ញាក្បៀស"], "order": ["ដារ៉ា", "ម្ភៃ"], "default": ["មិនចាំបាច់", "កំណត់តម្លៃ", "ឌីហ្វល"], "defno": ["ស្មើ", "មិនផ្ដល់", "នឹងប្រើ"], "defyes": ["ផ្ដល់តម្លៃ", "នឹងប្រើ"],
        "return": ["បង្ហាញ", "ផ្ដល់តម្លៃ", "រីធើន"], "add": ["ប្រាំ និង", "លេខបី", "លេខប្រាំបី"], "store": ["រក្សាទុក", "ប្រើពេលក្រោយ", "គឺលេខប្រាំបី"], "stop": ["ឈប់ធ្វើការ", "មិនដំណើរការ"], "arrow": ["ស្មើ", "ធំជាង", "ព្រួញ"], "compare": ["លទ្ធផល"],
        "recap": ["ហ្វាំងសិន", "ប៉ារ៉ាម៉ែត្រ", "អាគុយម៉ង់", "រីធើន"]}


def clicks(scene, dur): return []
