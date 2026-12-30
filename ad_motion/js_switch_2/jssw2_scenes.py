"""switch statement, part 2 (JavaScript course, lesson 8, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
case = blue, break = red, default = purple, as in part 1. Helpers: part 1 (js_switch/jssw_scenes.py).
"""
import functools, json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_switch")]
import jssw_scenes as V  # noqa: E402
from jssw_scenes import (B, C, GOLD, GREEN, H, ICON, INK, K, LEAD, LILAC, MINT, NAVY, NOTE, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                         W, WHITE, arrow, badge, bob, boxed, code, compare, corner, dial, dim, ease_io, ease_out, ed, ghost, heading, logo, output,
                         panel, pill, pop, put, rect, scroll, seg, slot, stop, tag, tint, txt)

cloud, umbrella = V.V.cloud, V.V.umbrella
HOLD = {"title": .4, "review": .8, "today": 1.0, "forget": 1.4, "fall": 1.3, "nocheck": 1.2, "fix": 1.2, "share": 1.1, "stack": 1.4, "saturday": 1.2, "which": .8,
        "useswitch": 1.1, "useif": 1.2, "menu": 1.0, "menurun": 1.3, "menubad": 1.3, "season": 1.5, "recap": 1.4, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
WATER, DARK = (120, 190, 255), (16, 22, 42)
MON, TUE, WED, WORK, OFF = "ថ្ងៃចន្ទ", "ថ្ងៃអង្គារ", "ថ្ងៃពុធ", "ថ្ងៃធ្វើការ!", "ថ្ងៃឈប់សម្រាក!"
FALL = ['let day = "Monday";', "switch (day) {", '  case "Monday":', f'    console.log("{MON}");', "", '  case "Tuesday":', f'    console.log("{TUE}");', "",
        '  case "Wednesday":', f'    console.log("{WED}");', "    break;", "}"]
STACK = ['let day = "Saturday";', "switch (day) {"] + [f'  case "{d}":' for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")] + [f'    console.log("{WORK}");', "    break;",
         '  case "Saturday":', '  case "Sunday":', f'    console.log("{OFF}");', "    break;", "  default:", '    console.log("រកមិនឃើញថ្ងៃនេះទេ។");', "}"]
ITEMS = (("ទំព័រដើម", SKY), ("ព័ត៌មានគណនី", MINT), ("ការកំណត់", GOLD), ("ចាកចេញ", RED))
BAD = "ជម្រើសមិនត្រឹមត្រូវ"
MENU = ["switch (menuChoice) {"] + [s for i, (n, _) in enumerate(ITEMS) for s in (f"  case {i + 1}:", f'    console.log("{n}");', "    break;")] + ["  default:", f'    console.log("{BAD}");', "}"]
RAIN = "ភ្លៀង! យកឆ័ត្រ"
SEASON = ['let season = "រដូវវស្សា";', "switch (season) {", '  case "រដូវក្ដៅ":', '    console.log("ក្ដៅ! ផឹកទឹកច្រើន");', "    break;", '  case "រដូវវស្សា":', f'    console.log("{RAIN}");', "    break;",
          '  case "រដូវរងា":', '    console.log("ត្រជាក់! ពាក់អាវវែង");', "    break;", "  default:", '    console.log("រកមិនឃើញរដូវនេះទេ។");', "}"]

# Real times (s) of phrases in the recording, read from its pauses: scene -> (length of that wav, ((phrase, second), ...)).
# Used only while the voice has that length. A new take falls back to the letter count.
SYNC = {"title": (4.530, (("ស្វាគមន៍", 2.31),)),
        "review": (6.070, (("ខេស", 4.15), ("ប្រេក", 4.72), ("និង ឌី", 5.21),)),
        "today": (9.160, (("ពេលយើង", 2.75), ("ប្រេក", 3.78), ("របៀប", 4.73), ("ហើយពេលណា", 7.17),)),
        "forget": (7.640, (("ប៉ុន្តែ", 1.81), ("តើកូដ", 5.98),)),
        "fall": (9.380, (("ប៉ុន្តែ", 2.79), ("វាបង្ហាញ ថ្ងៃអង្គារ", 6.73), ("និងបន្ត", 7.73),)),
        "nocheck": (8.040, (("វាដំណើរការ", 4.82), ("រហូត", 6.25), ("ប្រេក", 7.05), ("ឬចប់", 7.33),)),
        "fix": (7.200, (("ប្រេក", 2.34), ("នៅចុង", 2.65), ("ឥឡូវ", 5.16),)),
        "share": (9.760, (("ឧទាហរណ៍", 3.58), ("ពីថ្ងៃ", 4.13), ("គឺជាថ្ងៃធ្វើ", 5.50), ("ចំណែក", 6.96), ("គឺជាថ្ងៃឈប់", 8.35),)),
        "stack": (10.430, (("ខេស", 1.14), ("ហើយដាក់", 3.49), ("និង ប្រេក", 4.17), ("ដូច្នេះ", 7.48), ("យើងមិន", 8.28),)),
        "saturday": (7.090, (("ថ្ងៃសៅរ៍ ហើយ", 2.52), ("ហើយបន្ត", 3.10), ("វាបង្ហាញ", 5.29),)),
        "which": (4.210, (("យើងមាន", 0.74), ("និង", 1.72), ("តើ", 2.59),)),
        "useswitch": (6.720, (("ពេលយើង", 1.51),)),
        "useif": (10.580, (("ធំជាង", 4.97), ("ឧទាហរណ៍", 7.21),)),
        "menu": (11.970, (("លេខមួយ", 5.35), ("លេខពីរ", 6.84), ("លេខបួន", 9.85),)),
        "menurun": (5.030, (("ហើយបង្ហាញ", 3.73),)),
        "menubad": (7.510, (("ដោយសារ", 2.33), ("ឌីហ្វល", 4.27),)),
        "season": (14.600, (("តើកូដ", 5.24), ("ចម្លើយ", 6.79), ("ដូច្នេះ", 9.06), ("យកឆ័ត្រ", 11.03), ("មានន័យ", 11.79),)),
        "recap": (11.100, (("កុំភ្លេច", 0.84), ("ប្រេក", 1.58), ("នៅចុង", 1.86), ("ខេស ច្រើន", 3.18), ("យើងប្រើ ស្វីច", 5.11), ("ហើយយើង", 8.95), ("អ៊ីហ្វ", 9.53),)),
        "outro": (7.360, (("យើងនឹង", 1.34), ("ជួបគ្នា", 6.11),))}


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase`: letters before it, between the measured times of SYNC."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    n, voice = vo.index(phrase), max(.5, dur - lead - PAD - HOLD.get(scene, 0.0)); length, marks = SYNC.get(scene, (0, ()))
    pts = [(0, 0.0)] + ([(vo.index(p), s) for p, s in marks] if abs(voice - length) < .03 else []) + [(len(vo), voice)]
    a, b = next((a, b) for a, b in zip(pts, pts[1:]) if a[0] <= n <= b[0])
    return lead + a[1] + (n - a[0]) / (b[0] - a[0]) * (b[1] - a[1])


def num_head(img, n, name, col):
    """Chapter number + title, small enough to stay clear of the code window below."""
    w = B.text(name, 78, NAVY).width; x = W / 2 + 50
    put(img, B.box(92, 92, 46, col, shadow=5), x - w / 2 - 50, 92); txt(img, str(n), x - w / 2 - 52, 89, 52); txt(img, name, x, 92, 78, NAVY)


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def split():
    """One road that becomes two: if / else."""
    p = P(300, 300)
    for c, w in ((INK, 46), (GOLD, 30)):
        p.line([(150, 290 if c == INK else 281), (150, 180)], c, w).line([(150, 184), (62, 84)], c, w).line([(150, 184), (238, 84)], c, w).el(150, 184, w / 2, w / 2, c, 0)
    p.el(58, 70, 50, 50, MINT, 7).el(242, 70, 50, 50, RED, 7); return p.done()


@functools.lru_cache(maxsize=None)
def work():
    p = P(300, 260); p.rr((100, 20, 200, 90), 20, WHITE, 9).rr((16, 64, 284, 244), 28, ORANGE, 8).line([(16, 146), (284, 146)], INK, 8).rr((126, 124, 174, 170), 10, NOTE, 7); return p.done()


@functools.lru_cache(maxsize=None)
def sun():
    p = P(300, 300)
    for a in range(0, 360, 45): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p.line([(150 + 96 * c, 150 + 96 * s), (150 + 136 * c, 150 + 136 * s)], INK, 18)
    p.el(150, 150, 76, 76, GOLD, 8); return p.done()


@functools.lru_cache(maxsize=None)
def icon(i):
    """Menu pictures: home, account, settings, exit (200 x 200)."""
    p = P(200, 200)
    if i == 0: p.rr((48, 88, 152, 182), 10, WHITE, 7).poly([(100, 18), (188, 98), (12, 98)], RED, 7).rr((84, 126, 116, 182), 6, NAVY, 0)
    elif i == 1: p.rr((30, 116, 170, 186), 34, SKY, 7).el(100, 66, 42, 42, (255, 214, 170), 7)
    elif i == 2:
        for a in range(0, 360, 45): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p.line([(100 + 50 * c, 100 + 50 * s), (100 + 84 * c, 100 + 84 * s)], INK, 30)
        p.el(100, 100, 62, 62, STEEL, 7).el(100, 100, 24, 24, WHITE, 7)
    else: p.rr((24, 14, 124, 186), 10, ORANGE, 7).el(102, 104, 8, 8, INK, 0).line([(120, 100), (170, 100)], INK, 16).poly([(156, 70), (194, 100), (156, 130)], INK, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def ring():
    """Two arrows that chase each other: a loop."""
    p = P(520, 520)
    for a in (0, 180):
        p.arc((60, 60, 460, 460), a + 12, a + 150, INK, 62); p.arc((66, 66, 454, 454), a + 14, a + 148, MINT if a else SKY, 48); e = math.radians(a + 150); c, s = math.cos(e), math.sin(e); x, y = 260 + 172 * c, 260 + 172 * s
        p.poly([(x + 72 * c, y + 72 * s), (x - 72 * c, y - 72 * s), (x - 92 * s, y + 92 * c)], MINT if a else SKY, 7)
    return p.done()


def water(img, lt, x, y0, y1, q):
    """The program runs on, like water: a blue stream with moving drops from y0 down to y1."""
    if q <= .01: return
    y2 = y0 + (y1 - y0) * q; h = max(44, y2 - y0); rect(img, x, y0 + h / 2, 44, h, WATER, 22, 6)
    for i in range(int(h // 70)): put(img, B.box(12, 26, 6, WHITE, None, 0, 0), x, y0 + 22 + (i * 70 + lt * 160) % max(1, h - 44))
    p = P(90, 60); p.poly([(6, 6), (84, 6), (45, 54)], WATER, 6); put(img, p.done(), x, y2 + 14)


def bracket(img, x, y0, y1, q, col):
    if q <= .02: return
    h = (y1 - y0) * q; rect(img, x, y0 + h / 2, 10, h + 10, col, 5, 0); rect(img, x - 18, y0, 36, 10, col, 5, 0)
    if q > .98: rect(img, x - 18, y1, 36, 10, col, 5, 0)


# ---------------------------------------------------------------- program without break
def fall(img, head, hot, brk=(0, 0), num=True):
    if num: num_head(img, 1, head, RED)
    else: heading(img, head, 1)
    ls = list(FALL)
    for i, k in zip((4, 7), brk): ls[i] = ("    break;", k) if k > 0 else ""
    return ed(img, 645, 605, 1130, 890, ls, 45, 66, hot=hot)[1]


def missing(img, lt, ys, times):
    for i, t in zip((4, 7), times):
        pill(img, "No break", 430, ys[i], 34, RED, WHITE, pop(lt, t))


def results(img, lt, tt, ask=None):
    """The console: each day and if we wanted it. tt = time of each line (None = never)."""
    panel(img, 1555, 605, 650, 890, 1, DARK, 40); txt(img, "Output", 1345, 215, 44, (150, 165, 200), 1, "Medium")
    if ask is not None: put(img, badge("q", 150), 1555, 610 + bob(lt, 0, 8), pop(lt, ask)); return
    for i, (s, t) in enumerate(zip((MON, TUE, WED), tt)):
        if t is None: continue
        y, k, q = 340 + i * 235, pop(lt, t), pop(lt, t + .5); txt(img, s, 1500, y, 84, GREEN if i == 0 else (255, 150, 150), k)
        pill(img, "Correct" if i == 0 else "Not Wanted", 1500, y + 95, 40, MINT if i == 0 else RED, INK if i == 0 else WHITE, q); put(img, badge("ok" if i == 0 else "no", 50), 1775, y + 30, q)


# ---------------------------------------------------------------- the menu program
def item(img, i, x, y, w, h, size, k=1.0, col=None):
    panel(img, x, y, w, h, k, col or tint(ITEMS[i][1], .5), 36)
    if k < .9: return
    code(img, str(i + 1), x - w / 2 + h * .56, y, h * .74, h * .7, size, 1, 24); put(img, icon(i), x - w / 2 + h * 1.5, y, h * .72 / 200)


def menu(img, lt, head, choice, hot, res, out, to, box=(), run=None):
    """Code on the left, the app menu with the answer of every case and the output on the right."""
    heading(img, head, 1); ls = [f"let menuChoice = {choice};"] + MENU; x0, ys = scroll(img, 645, 605, 1130, 890, ls, 37, 47, 0, hot)
    for i, a, n, t, c in box: boxed(img, x0, ys[i], 37, ls[i], a, n, t, lt, c)
    if run: tag(img, "Run", ys[run[0]], run[1], lt, 1085)
    for i, (n, _) in enumerate(ITEMS):
        y = 228 + i * 146; v, t = res.get(i, (None, 9e9)); on = lt > t; item(img, i, 1555, y, 650, 126, 60, 1, tint(MINT if v == "Match" else RED, .5) if on else tint(STEEL, .6))
        txt(img, n, 1572, y, 40, INK); q = pop(lt, t)
        if v: pill(img, v, 1796, y, 28, MINT if v == "Match" else RED, INK if v == "Match" else WHITE, q)
    output(img, 1555, 905, 650, 250, out, pop(lt, to))


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 08 - PART 2", W / 2, 115, 50, NAVY)
    txt(img, "switch Statement", W / 2, 270, 132, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ការជ្រើសរើសជម្រើសច្រើន ក្នុង JavaScript", W / 2, 405, 62, PINK)
    for i, (s, c) in enumerate((("No break?", RED), ("Many case", SKY), ("switch or if?", GOLD))):
        hop = 38 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0; x, y = 360 + i * 600, 760 + bob(lt, i, 5) - hop
        panel(img, x, y, 540, 450, 1, tint(c, .4), 46); txt(img, s, x, y + 150, 76, INK)
        if i < 2: put(img, (stop, compare)[i](), x, y - 60, .95)
        else: dial(img, x - 115, y - 60, 40 * math.sin(lt * 1.6), .72); put(img, split(), x + 120, y - 60, .72)


def s_review(img, lt, dur):
    heading(img, "Part 1: switch", 1, 84)
    for i, (s, cue) in enumerate((("case", "ខេស"), ("break", "ប្រេក"), ("default", "ឌីហ្វល"))):
        x, k = 340 + i * 620, pop(lt, at("review", cue, dur) - .1); ic, c, n = ICON[s]
        if k < .5: put(img, badge("q", 90), x, 610 + bob(lt, i, 8), 1, ease_out(seg(lt, 0, .3)))
        if not slot(img, x, 610, 560, 800, lt, k, 50): continue
        panel(img, x, 610, 560, 800, k, tint(c, .5), 50)
        if k > .9: rect(img, x, 345, 480, 190, SKYBG, 40, 6); C.ccs(img, s, x, 342, 98); put(img, ic(), x, 635, 1.15); txt(img, n, x, 915, 84, INK)


def s_today(img, lt, dur):
    heading(img, "Today's Lesson", 1)
    for i, (s, cue, c) in enumerate((("No break?", "ពេលយើងភ្លេច", RED), ("Many case, One Code", "របៀបប្រើកូដ", SKY), ("switch or if?", "ពេលណា", GOLD))):
        y, k = 325 + i * 280, pop(lt, at("today", cue, dur) - .1)
        if not slot(img, W / 2, y, 1640, 245, lt, k, 46): continue
        panel(img, W / 2, y, 1640, 245, k, tint(c, .45), 46)
        if k < .9: continue
        put(img, B.box(140, 140, 70, c, shadow=0), 260, y); txt(img, str(i + 1), 257, y - 4, 82, INK); txt(img, s, 890, y - 4, 92, INK)
        if i < 2: put(img, (stop, compare)[i](), 1590, y, .68)
        else: dial(img, 1470, y, 40 * math.sin(lt * 1.6), .6); put(img, split(), 1655, y, .6)


def s_forget(img, lt, dur):
    v = "forget"; t1, t2, t3 = at(v, "ខេស ថ្ងៃចន្ទ", dur), at(v, "ខេស ថ្ងៃអង្គារ", dur), at(v, "តើកូដ", dur); ys = fall(img, "No break?", 4 if t1 < lt < t2 else 7 if t2 < lt < t3 else None)
    boxed(img, 185, ys[0], 45, FALL[0], 10, 8, .3, lt); missing(img, lt, ys, (t1, t2)); results(img, lt, (), t3)


def s_fall(img, lt, dur):
    v = "fall"; t0, t1, t2, t3, t4 = at(v, "វាបង្ហាញ ថ្ងៃចន្ទ", dur), at(v, "គ្មាន ប្រេក", dur), at(v, "បន្តដំណើរការ", dur), at(v, "ថ្ងៃអង្គារ", dur), at(v, "ថ្ងៃពុធ", dur)
    ys = fall(img, "Fall-through", 9 if lt > t4 else 6 if lt > t3 else 4 if lt > t1 else 3 if lt > t0 else 2); missing(img, lt, ys, (-9, -9)); boxed(img, 185, ys[2], 45, FALL[2], 7, 8, .3, lt, MINT)
    f = lambda i, t: ease_io(seg(lt, t - .5, t))  # noqa: E731
    water(img, lt, 1080, ys[3], ys[10] - 14, .35 * ease_io(seg(lt, t2, t2 + 1)) + .3 * f(6, t3) + .35 * f(9, t4)); results(img, lt, (t0 + .2, t3, t4))


def s_nocheck(img, lt, dur):
    v = "nocheck"; t0, t1, t2, t3, t4 = at(v, "ហូរចុះ", dur), at(v, "មិនពិនិត្យ", dur), at(v, "វាដំណើរការ", dur), at(v, "ជួប ប្រេក", dur), at(v, "ឬចប់", dur)
    ys = fall(img, "Fall-through", 11 if lt > t4 else 10 if lt > t3 else None); missing(img, lt, ys, (-9, -9)); water(img, lt, 1080, ys[3], ys[10] - 14, ease_io(seg(lt, t0 - .4, t0 + 1.2)))
    for i, t in ((5, t1), (8, t1 + .35)): pill(img, "Not Checked", 890, ys[i], 34, GOLD, INK, pop(lt, t))
    boxed(img, 185, ys[10], 45, FALL[10], 4, 6, t3, lt, RED); k = pop(lt, t1)
    if slot(img, 1555, 330, 650, 340, lt, k, 46):
        panel(img, 1555, 330, 650, 340, k, tint(GOLD, .45), 46)
        if k > .9: put(img, badge("no", 60), 1555, 255); txt(img, "No More Checking", 1555, 405, 64, INK)
    k = pop(lt, t2)
    if slot(img, 1555, 790, 650, 520, lt, k, 46):
        panel(img, 1555, 790, 650, 520, k, tint(SKY, .5), 46)
        if k < .9: return
        txt(img, "Runs Until", 1555, 595, 72, INK)
        for y, s, t in ((725, "break;", t3), (945, "}", t4)):
            q = pop(lt, t)
            if slot(img, 1555, y, 460, 130, lt, q, 34): code(img, s, 1555, y, 460, 130, 80, q)
        txt(img, "or", 1555, 833, 54, INK)


def s_fix(img, lt, dur):
    v = "fix"; t1, t2, t3 = at(v, "យើងដាក់", dur), at(v, "ឥឡូវនេះ", dur), at(v, "កូដបង្ហាញ", dur); a, b = seg(lt, t1, t1 + .6), seg(lt, t1 + .8, t1 + 1.4)
    ys = fall(img, "Add break to Each case", 4 if lt > t3 + .4 or t1 < lt < t1 + .8 else 7 if t1 < lt < t2 else 3 if lt > t2 else None, (a, b)); n = FALL[10]
    if a <= 0: missing(img, lt, ys, (-9, -9))
    elif b <= 0: pill(img, "No break", 430, ys[7], 34, RED)
    for i, t in ((4, t1 + .6), (7, t1 + 1.4)): boxed(img, 185, ys[i], 45, n, 4, 6, t, lt, RED)
    for i in range(5, 11): dim(img, ys, i, t3 + .7 + i * .04, lt, 1130, 66)
    put(img, stop(), 1060, ys[4], .42 * pop(lt, t3 + .4)); results(img, lt, (t3, None, None))
    pill(img, "Only the Match", 1555, 850, 60, MINT, INK, pop(lt, t3 + .8))


def s_share(img, lt, dur):
    v = "share"; t1, t2, t3, t4 = at(v, "ពីថ្ងៃចន្ទ", dur), at(v, "គឺជាថ្ងៃធ្វើការ", dur), at(v, "ថ្ងៃសៅរ៍", dur), at(v, "គឺជាថ្ងៃឈប់", dur); num_head(img, 2, "Many case, One Code", SKY); yy = [235 + i * 126 for i in range(7)]
    for i, d in enumerate(("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")):
        k = pop(lt, t1 + i * .15 if i < 5 else t3 + (i - 5) * .4)
        if slot(img, 420, yy[i], 600, 108, lt, k, 34):
            panel(img, 420, yy[i], 600, 108, k, tint(SKY if i < 5 else GOLD, .4), 34)
            if k > .9: txt(img, d, 420, yy[i] - 2, 66, INK)
    for a, b, t, s, c, ic, h in ((0, 4, t2, WORK, SKY, work, 420), (5, 6, t4, OFF, GOLD, sun, 230)):
        y, k = (yy[a] + yy[b]) / 2, pop(lt, t); bracket(img, 790, yy[a] - 30, yy[b] + 30, ease_out(seg(lt, t - .4, t)), INK); arrow(img, 800, y, 905, y, ease_out(seg(lt, t - .15, t + .1)), INK, 14)
        if not slot(img, 1370, y, 880, h, lt, k, 46): continue
        panel(img, 1370, y, 880, h, k, tint(c, .5), 46)
        if k > .9: put(img, ic(), 1100, y, .9 if a == 0 else .66); rect(img, 1510, y, 520, 150, DARK, 34, 6); txt(img, s, 1510, y, 64, GREEN)


def stack(img, lt, head, hot):
    num_head(img, 2, head, SKY); return ed(img, 645, 605, 1130, 890, STACK, 38, 49.5, hot=hot)


def s_stack(img, lt, dur):
    v = "stack"; t1, t2, t3, t4 = at(v, "តម្រៀបគ្នា", dur), at(v, "ដាក់កូដ", dur), at(v, "ប្រេក", dur), at(v, "ដូច្នេះ", dur); x0, ys = stack(img, lt, "Many case, One Code", 7 if t2 < lt < t3 else 8 if t3 < lt < t4 else None)
    for a, b, l, t, tc, n, c, y in ((2, 6, 7, t1, t2, "5", SKY, 370), (9, 10, 11, t4, t4 + .5, "2", GOLD, 840)):
        bracket(img, 690, ys[a] - 12, ys[b] + 12, ease_out(seg(lt, t, t + .6)), c); pill(img, "Group " + ("1" if a == 2 else "2"), 860, (ys[a] + ys[b]) / 2, 40, c, INK, pop(lt, t + .4)); k = pop(lt, t + .4)
        if not slot(img, 1555, y, 650, 420, lt, k, 46): continue
        panel(img, 1555, y, 650, 420, k, tint(c, .5), 46)
        if k < .9: continue
        code(img, n + " case", 1555, y - 110, 460, 130, 78); q = pop(lt, tc + .2); arrow(img, 1555, y - 30, 1555, y + 38, ease_out(seg(lt, tc, tc + .2)), INK, 14)
        if slot(img, 1555, y + 115, 500, 130, lt, q, 60): pill(img, "One Code", 1555, y + 115, 66, MINT, INK, q)


def s_saturday(img, lt, dur):
    v = "saturday"; t0, t1, t2, t3 = at(v, "ថ្ងៃសៅរ៍", dur), at(v, "វាត្រូវ", dur), at(v, "ហើយបន្ត", dur), at(v, "វាបង្ហាញ", dur); x0, ys = stack(img, lt, "Many case, One Code", 11 if lt > t3 - .2 else 10 if lt > t2 + .4 else 9 if lt > t1 else 0)
    boxed(img, x0, ys[0], 38, STACK[0], 10, 10, t0, lt); boxed(img, x0, ys[9], 38, STACK[9], 7, 10, t1, lt, MINT); arrow(img, 1080, ys[9] - 10, 1080, ys[11] + 14, ease_io(seg(lt, t2, t3 - .2)), WATER, 16); pill(img, "Run", 960, ys[11], 36, MINT, INK, pop(lt, t3))
    for i, (s, w, t, c) in enumerate((("Monday - Friday", "No", t1 - .2, RED), ("Saturday", "Match", t1 + .3, MINT))):
        y, on = 285 + i * 240, lt > t; panel(img, 1555, y, 650, 210, 1, tint(c, .55) if on else tint(STEEL, .6), 40); txt(img, s, 1555, y - 42, 60, INK); q = pop(lt, t)
        if q < 1: ghost(img, 1555, y + 50, 240, 76, lt, 38)
        pill(img, w, 1555, y + 50, 42, c, INK if i else WHITE, q)
    output(img, 1555, 845, 650, 370, OFF, pop(lt, t3 + .3), 68)


def s_which(img, lt, dur):
    v = "which"; num_head(img, 3, "switch or if?", GOLD)
    for x, s, cue, c, z in ((500, "switch", "ស្វីច", SKY, 130), (1420, "if / else", "អ៊ីហ្វ", GOLD, 104)):
        k = pop(lt, at(v, cue, dur) - .1)
        if not slot(img, x, 580, 740, 660, lt, k, 50): continue
        panel(img, x, 580, 740, 660, k, tint(c, .45), 50)
        if k < .9: continue
        dial(img, x, 440, 40 * math.sin(lt * 1.6), 1.05) if s == "switch" else put(img, split(), x, 440, 1.05); code(img, s, x, 770, 620, 200, z)
    put(img, badge("q", 90), W / 2, 580 + bob(lt, 0, 8), pop(lt, at(v, "តើ", dur)))
    k = pop(lt, at(v, "តើ", dur) + .3)
    if k < 1: ghost(img, W / 2, 985, 900, 110, lt, 55)
    pill(img, "When to Use Which?", W / 2, 985, 54, NAVY, WHITE, k)


def cards(img, lt, y, h, items, size=76):
    """Two cards side by side with a green check."""
    for x, (s, t, c) in zip((500, 1420), items):
        k = pop(lt, t)
        if not slot(img, x, y, 860, h, lt, k, 44): continue
        panel(img, x, y, 860, h, k, tint(c, .45), 44)
        if k > .9: put(img, badge("ok", 52), x - 345, y); txt(img, s, x + 45, y - 2, size, INK)


def s_useswitch(img, lt, dur):
    v = "useswitch"; t0, t1, t2, t3 = at(v, "តម្លៃតែមួយ", dur), at(v, "ជម្រើសច្រើន", dur), at(v, "ឈ្មោះថ្ងៃ", dur), at(v, "ម៉ឺនុយ", dur); heading(img, "Use switch", 1, 84); code(img, "switch (day) { ... }", W / 2, 295, 1780, 200, 100)
    cards(img, lt, 545, 210, (("1 Value", t0, MINT), ("Many Choices", t1, MINT)))
    for x, s, t, c, ls in ((500, "Days", t2, SKY, ('"Monday"', '"Tuesday"')), (1420, "Menu Numbers", t3, GOLD, ("1", "2", "3", "4"))):
        k = pop(lt, t)
        if not slot(img, x, 850, 860, 330, lt, k, 44): continue
        panel(img, x, 850, 860, 330, k, tint(c, .45), 44)
        if k < .9: continue
        txt(img, s, x, 760, 70, INK); n = len(ls); w = 780 / n
        for i, l in enumerate(ls): code(img, l, x + (i - (n - 1) / 2) * w, 900, w - 24, 150, 58 if n == 2 else 84, 1, 30)


def s_useif(img, lt, dur):
    v = "useif"; t0, t1, t2, t3, t4, t5, t6 = (at(v, w, dur) for w in ("ជម្រើសតិច", "លក្ខខណ្ឌស្មុគ", "ធំជាង", "តូចជាង", "សញ្ញា និង", "អាយុ", "ហើយមាន")); heading(img, "Use if / else", 1, 84); s = "if (age >= 18 && hasID) { ... }"
    cards(img, lt, 285, 200, (("Few Choices", t0, MINT), ("Complex Conditions", t1, MINT)), 62)
    for x, c, n, t in ((370, ">", "Greater", t2), (960, "<", "Less", t3), (1550, "&&", "AND", t4)):
        k = pop(lt, t)
        if not slot(img, x, 565, 560, 260, lt, k, 44): continue
        panel(img, x, 565, 560, 260, k, tint(GOLD, .45), 44)
        if k > .9: code(img, c, x - 135, 565, 220, 180, 100); txt(img, n, x + 125, 563, 60, INK)
    code(img, s, W / 2, 865, 1800, 230, 88); z = 88; x0 = W / 2 - len(s) * z * C.CW / 2; boxed(img, x0, 865, z, s, 4, 9, t5, lt, MINT); boxed(img, x0, 865, z, s, 17, 5, t6, lt, SKY)


def s_menu(img, lt, dur):
    heading(img, "Real Example: Menu", 1)
    for i, ((n, _), cue) in enumerate(zip(ITEMS, ("លេខមួយ", "លេខពីរ", "លេខបី", "លេខបួន"))):
        y, k = 275 + i * 215, pop(lt, at("menu", cue, dur) - .1)
        if k < .5: ghost(img, W / 2, y, 1400, 185, lt, 40); code(img, str(i + 1), W / 2 - 700 + 185 * .56, y, 185 * .74, 185 * .7, 96, 1, 24)
        if k <= .01: continue
        item(img, i, W / 2, y, 1400, 185, 96, k)
        if k > .9: txt(img, n, 1140, y, 84, INK)


def s_menurun(img, lt, dur):
    v = "menurun"; t0, t1, t2 = at(v, "លេខពីរ", dur), at(v, "នឹងរកឃើញ", dur), at(v, "ហើយបង្ហាញ", dur); m = (t0 + t1) / 2 + .2
    menu(img, lt, "The User Picks 2", 2, 6 if lt > t2 else 5 if lt > t1 else 2 if lt > m else 0, {0: ("No", m), 1: ("Match", t1 + .3)}, ITEMS[1][0], t2 + .4, ((0, 17, 1, t0, NOTE), (5, 7, 1, t1, MINT)), (6, t2))


def s_menubad(img, lt, dur):
    v = "menubad"; t0, t1, t2, t3 = at(v, "លេខប្រាំបួន", dur), at(v, "ដោយសារ", dur), at(v, "ឌីហ្វល", dur), at(v, "ហើយបង្ហាញ", dur); st = (t2 - t1 - .2) / 4; tt = [t1 + i * st for i in range(4)]; n = sum(lt > t for t in tt)
    menu(img, lt, "The User Picks 9", 9, 15 if lt > t2 + .5 else 14 if lt > t2 else 3 * n - 1 if n else 0, {i: ("No", t) for i, t in enumerate(tt)}, BAD, t3 + .3, ((0, 17, 1, t0, NOTE), (14, 2, 7, t2, LILAC)), (15, t2 + .5))


def s_season(img, lt, dur):
    v = "season"; t1, t2, t3, t4 = at(v, "រដូវវស្សា", dur), at(v, "តើកូដ", dur), at(v, "ចម្លើយ", dur), at(v, "ភ្លៀង", dur); heading(img, "Your Turn!", 1, 84)
    _, ys = ed(img, 645, 605, 1130, 890, SEASON, 41, 56.5, hot=6 if lt > t4 else 5 if lt > t3 else 0 if lt > t1 else None); tag(img, "Run", ys[6], t4, lt, 1085)
    panel(img, 1555, 455, 650, 590, 1, tint(SKY, .5), 50); k = pop(lt, t4)
    if k <= .01: put(img, badge("q", 150), 1555, 455 + bob(lt, 0, 8), pop(lt, t2) if lt > t2 else 1, 1 if lt > t2 else .35)
    else:
        put(img, cloud(), 1555, 305, .9 * k)
        for i in range(5): y = (lt * 260 + i * 97) % 330; rect(img, 1415 + i * 70, 400 + y, 10, 34, WATER, 5, 0)
        put(img, umbrella(), 1555, 555, .85 * k)
    output(img, 1555, 905, 650, 250, RAIN, pop(lt, t4 + .3), 62)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1)
    for i, (s, a, cue, c) in enumerate((("break", "Do Not Forget", "ប្រេក", RED), ("case", "Many case, One Code", "ខេស ច្រើន", SKY), ("switch", "1 Value, Many Choices", "ប្រើ ស្វីច", LILAC), ("if", "Complex Conditions", "ប្រើ អ៊ីហ្វ", GOLD))):
        y, t = 275 + i * 215, at("recap", cue, dur) - .1; k = pop(lt, t)
        if not slot(img, W / 2, y, 1700, 185, lt, k): continue
        panel(img, W / 2, y, 1700, 185, k, tint(c, .4), 44)
        if k > .9: rect(img, 400, y, 500, 140, SKYBG, 34, 6); C.ccs(img, s, 400, y - 2, 92); txt(img, a, 1190, y, 76, INK); put(img, badge("ok", 44), 1790, y - 78, pop(lt, t + .4))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "លូប", dur), at("outro", "ដដែលៗ", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); k = pop(lt, t1 - .1)
        put(img, ring(), W / 2, 545, 1.35, 1, -lt * 70)
        if k < 1: ghost(img, W / 2, 545, 290, 130, lt, 60)
        txt(img, "Loops", W / 2, 541, 84, NAVY, k); q = pop(lt, t2)
        if q < 1: ghost(img, W / 2, 960, 900, 120, lt, 60)
        pill(img, "Do It Again and Again", W / 2, 960, 60, GOLD, INK, q); return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"forget": RED, "share": SKY, "which": GOLD, "menu": MINT, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["ខេស", "ប្រេក", "ឌីហ្វល"], "today": ["ពេលយើងភ្លេច", "របៀបប្រើកូដ", "ពេលណា"], "forget": ["ខេស ថ្ងៃចន្ទ", "ខេស ថ្ងៃអង្គារ", "តើកូដ"], "fall": ["វាបង្ហាញ ថ្ងៃចន្ទ", "ថ្ងៃអង្គារ", "ថ្ងៃពុធ"],
        "nocheck": ["មិនពិនិត្យ", "វាដំណើរការ", "ជួប ប្រេក", "ឬចប់"], "fix": ["យើងដាក់", "កូដបង្ហាញ"], "share": ["ពីថ្ងៃចន្ទ", "គឺជាថ្ងៃធ្វើការ", "ថ្ងៃសៅរ៍", "គឺជាថ្ងៃឈប់"], "stack": ["តម្រៀបគ្នា", "ដាក់កូដ", "ដូច្នេះ"],
        "saturday": ["វាត្រូវ", "វាបង្ហាញ"], "which": ["ស្វីច", "អ៊ីហ្វ", "តើ"], "useswitch": ["តម្លៃតែមួយ", "ជម្រើសច្រើន", "ឈ្មោះថ្ងៃ", "ម៉ឺនុយ"], "useif": ["ជម្រើសតិច", "លក្ខខណ្ឌស្មុគ", "ធំជាង", "តូចជាង", "សញ្ញា និង"],
        "menu": ["លេខមួយ", "លេខពីរ", "លេខបី", "លេខបួន"], "menurun": ["នឹងរកឃើញ", "ហើយបង្ហាញ"], "menubad": ["ឌីហ្វល", "ហើយបង្ហាញ"], "season": ["តើកូដ", "ភ្លៀង"], "recap": ["ប្រេក", "ខេស ច្រើន", "ប្រើ ស្វីច", "ប្រើ អ៊ីហ្វ"], "outro": ["លូប", "ដដែលៗ"]}


def clicks(scene, dur): return []
