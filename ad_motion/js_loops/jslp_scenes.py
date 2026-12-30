"""Loops: while, for, break, continue (JavaScript course, lesson 9, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
while = blue, for = gold, break = red, continue = purple in every scene. Helpers: lesson 8 (js_switch_2/jssw2_scenes.py).
"""
import functools, json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_switch_2")]
import jssw2_scenes as V  # noqa: E402
from jssw2_scenes import (B, C, DARK, GOLD, GREEN, H, INK, K, LEAD, LILAC, MINT, NAVY, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402
                          W, WHITE, arrow, badge, bob, boxed, code, corner, ease_io, ease_out, ed, ghost, heading, logo, num_head,  # noqa: F401
                          panel, pill, pop, put, rect, ring, seg, slot, stop, tint, txt)

tf = V.V.V.tf
HOLD = {"title": .4, "what": 1.0, "sorry": 1.0, "short": 1.3, "types": .9, "while": 1.3, "check": 1.2, "wcode": 1.3, "wrun": 1.2, "wstop": 1.3, "infinite": 1.4, "change": 1.2,
        "for": 1.2, "parts": 1.4, "frun": 1.3, "down": 1.9, "break": 1.4, "continue": 1.4, "recap": 1.8, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
SORRY = "សុំទោស"
WHILE = ["let i = 1;", "while (i <= 5) {", "  console.log(i);", "  i++;", "}"]
FOR = ["for (let i = 1; i <= 5; i++) {", "  console.log(i);", "}"]
DOWN = ["for (let i = 5; i >= 1; i--) {", "  console.log(i);", "}"]
SKIP = ["for (let i = 1; i <= 5; i++) {", "  if (i === 3) {", "    {};", "  }", "  console.log(i);", "}"]

# Real times (s) of phrases in the recording, read from its pauses: scene -> (length of that wav, ((phrase, second), ...)).
# Used only while the voice has that length.
SYNC = {"title": (4.210, (("ស្វាគមន៍", 2.14),)),
        "what": (9.180, (("លូប គឺ", 2.04), ("ដោយយើង", 6.61),)),
        "sorry": (8.480, (("សង្សារ", 1.11), ("ហើយឱ្យ", 2.66), ("បើយើង", 5.57),)),
        "short": (7.070, (("យើងសរសេរ", 1.53), ("ហើយ", 3.66), ("នឹងបង្ហាញ", 4.63),)),
        "types": (5.570, (("មាន", 1.31), ("គឺ", 4.06), ("និង ហ្វ័រ", 4.75), ("ហ្វ័រ", 5.10),)),
        "while": (8.170, (("យើងសរសេរ", 1.24), ("ហើយដាក់", 4.32), ("ដាក់កូដ", 4.68),)),
        "check": (9.820, (("បើលក្ខខណ្ឌ ធ្រូ", 3.88), ("លូប នឹងបន្ត", 5.27), ("បើលក្ខខណ្ឌ false", 7.41), ("លូប នឹងឈប់", 8.51),)),
        "wcode": (8.160, (("ដំបូង", 1.98), ("យើងបង្កើត", 2.79), ("លក្ខខណ្ឌ", 5.85), ("តូចជាង", 7.03),)),
        "wrun": (11.030, (("កូដ", 3.39), ("ហើយ", 4.53), ("មានន័យ", 5.70), ("បន្ទាប់មក", 8.28), ("ពិនិត្យ", 9.53),)),
        "wstop": (9.280, (("រហូត", 1.23), ("ពេលនោះ", 3.27), ("false", 4.69), ("ហើយ", 5.14), ("ដូច្នេះ", 6.30), ("កូដនេះ", 6.87),)),
        "infinite": (10.780, (("ហើយលក្ខខណ្ឌ", 4.17), ("លូប នឹង", 6.05), ("បញ្ហា", 8.54),)),
        "change": (6.400, (("ដើម្បី", 4.81),)),
        "for": (6.230, (("ហ្វ័រ", 0.60), ("យើងប្រើ", 1.22), ("វាមាន", 4.02),)),
        "parts": (10.380, (("ផ្នែកទីពីរ", 3.17), ("ផ្នែកទីបី", 7.10),)),
        "frun": (10.860, (("អាយ ចាប់", 0.95), ("រាល់ជុំ", 2.90), ("កូដ", 3.82), ("ពេល", 6.69),)),
        "down": (7.180, (("យើងចាប់", 2.75), ("លទ្ធផល", 5.18),)),
        "break": (10.450, (("មាន", 0.97), ("ទីមួយ", 2.68), ("ប្រេក", 3.24), ("ប្រើ", 3.64),)),
        "continue": (9.170, (("ឧទាហរណ៍", 4.62), ("ពេល", 5.37), ("ហើយ លូប", 7.69),)),
        "recap": (11.090, (("លូប ជួយ", 1.13), ("យើងប្រើ ហ្វ័រ", 3.78), ("ពេលដឹង", 4.82), ("ចំណែក", 6.48), ("ហើយត្រូវ", 9.12), ("false", 10.78),)),
        "outro": (6.270, (("ជួបគ្នា", 4.95),))}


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
    return [(t, (255, 140, 190) if t in ("while", "for", "continue") and not com else c) for t, c in _parts(s, com)]


C.parts = parts


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=None)
def heart():
    """Broken heart: the angry sweetheart."""
    p = P(300, 280)
    for g, c in ((9, INK), (0, RED)):
        p.el(92, 96, 74 + g, 74 + g, c, 0).el(208, 96, 74 + g, 74 + g, c, 0).poly([(26 - g, 130), (274 + g, 130), (150, 262 + g * 1.3)], c, 0)
    return p.line([(150, 40), (124, 92), (172, 132), (130, 178), (152, 236)], WHITE, 15).done()


@functools.lru_cache(maxsize=None)
def clock():
    p = P(300, 300); p.el(150, 150, 136, 136, WHITE, 12)
    for a in range(0, 360, 30): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p.line([(150 + 106 * c, 150 + 106 * s), (150 + 118 * c, 150 + 118 * s)], INK, 9)
    return p.done()


def timer(img, x, y, s, ang):
    """Clock with a minute hand at `ang` degrees."""
    put(img, clock(), x, y, s)
    for a, r, w in ((ang, 84, 12), (ang / 12, 56, 16)):
        t = math.radians(a - 90); q = P(300, 300); q.line([(150, 150), (150 + r * math.cos(t), 150 + r * math.sin(t))], NAVY, w).el(150, 150, 12, 12, RED, 0); put(img, q.done(), x, y, s)


@functools.lru_cache(maxsize=None)
def warn():
    p = P(320, 290); p.poly([(160, 22), (300, 266), (20, 266)], GOLD, 16).line([(160, 104), (160, 176)], INK, 26).el(160, 222, 15, 15, INK, 0); return p.done()


# ---------------------------------------------------------------- one program, step by step
def track(img, lt, tiles, y=905):
    """One tile per round. tiles = (number, word, time): Print, Skip, Stop, Not Run. Grey until its time."""
    panel(img, 645, y, 1130, 290, 1, tint(SKY, .75), 40); n = len(tiles)
    for j, (v, w, t) in enumerate(tiles):
        x, k = 645 + (j - (n - 1) / 2) * 212, pop(lt, t); c = {"Print": MINT, "Skip": GOLD, "Stop": RED, "Not Run": STEEL}[w]
        panel(img, x, y - 38, 150, 140, 1, c if k > .5 else tint(STEEL, .7), 34); txt(img, str(v), x, y - 42, 84, INK)
        if k < 1: ghost(img, x, y + 88, 180, 66, lt, 33)
        pill(img, w, x, y + 88, 34, c, WHITE if w == "Stop" else INK, k)


def state(img, lt, i, cond, v, outs):
    """Right column: the value of i, the condition with its answer, the numbers in the console."""
    panel(img, 1555, 280, 650, 240, 1, tint(GOLD, .5), 44)
    if i is None: ghost(img, 1555, 280, 480, 160, lt, 34)
    else: code(img, f"i = {i}", 1555, 280, 480, 160, 104)
    panel(img, 1555, 550, 650, 240, 1, tint(SKY, .5), 44); a, b = 1440, 1758
    if cond is None: ghost(img, a, 550, 370, 150, lt, 34)
    else: code(img, cond, a, 550, 370, 150, 72 if len(cond) < 8 else 62)
    tf(img, v or "true", b, 550, 48, 1 if v else 0, lt)
    panel(img, 1555, 865, 650, 330, 1, DARK, 40); txt(img, "Output", 1345, 742, 44, (150, 165, 200), 1, "Medium")
    for j, (s, t) in enumerate(outs): txt(img, str(s), 1555 + (j - 2) * 118, 880, 120, GREEN, pop(lt, t))


def trace(img, lt, ls, size, gap, steps, tiles=None, h=580):
    """Play steps (time, i, hot line, condition, answer, printed?) on the program `ls`. -> x and y of the code lines."""
    now = [s for s in steps if lt >= s[0]] or [steps[0]]; _, i, hot, cond, v, _ = now[-1]
    x0, ys = ed(img, 645, 160 + h / 2, 1130, h, ls, size, gap, hot=hot)
    state(img, lt, i, cond, v, [(s[1], s[0]) for s in now if s[5]])
    if tiles: track(img, lt, tiles)
    return x0, ys


def rounds(t0, t1, vals, chk, prt, op="<= 5", part=.4):
    """Steps of whole rounds between t0 and t1: check the condition, then print."""
    d = (t1 - t0) / len(vals); out = []
    for n, i in enumerate(vals): a = t0 + n * d; out += [(a, i, chk, f"{i} {op}", "true", False), (a + d * part, i, prt, f"{i} {op}", "true", True)]
    return out


def halt(img, lt, t, x=1080, y=280):
    put(img, stop(), x, y, .5 * pop(lt, t))


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); put(img, ring(), 470, 560, 1.4, 1, -lt * 60); txt(img, "1, 2, 3...", 470, 556, 68, NAVY)
    pill(img, "LESSON 09", 1330, 150, 54, NAVY); txt(img, "Loops", 1330, 325, 210, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "ការធ្វើដដែលៗ ក្នុង JavaScript", 1330, 495, 64, PINK)
    for i, (s, c) in enumerate((("while", SKY), ("for", GOLD), ("break", RED), ("continue", LILAC))):
        hop = 30 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0; x, y = 1105 + i % 2 * 450, 700 + i // 2 * 225 + bob(lt, i, 4) - hop
        panel(img, x, y, 420, 195, 1, tint(c, .3), 42); code(img, s, x, y, 360, 135, 70, 1, 28)


def s_what(img, lt, dur):
    t0, t1, t2 = at("what", "ធ្វើការងារ", dur), at("what", "ស្វ័យប្រវត្តិ", dur), at("what", "មិនបាច់", dur); heading(img, "What is a Loop?", 1, 84)
    put(img, ring(), 480, 540, 1.3, 1, -lt * 80); txt(img, "Loop", 480, 536, 92, NAVY); t = at("what", "រង្វិលជុំ", dur); k = pop(lt, t)
    if k < 1: ghost(img, 480, 970, 460, 120, lt, 60)
    pill(img, "រង្វិលជុំ", 480, 970, 66, GOLD, INK, k)
    for y, s, t, c in ((310, "Repeat a Task", t0, SKY), (600, "Automatic", t1, MINT), (890, "Write the Code Once", t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, 1375, y, 960, 240, lt, k, 46): continue
        panel(img, 1375, y, 960, 240, k, tint(c, .45), 46)
        if k > .9: put(img, badge("ok", 58), 990, y); txt(img, s, 1440, y - 2, 68, INK)


def s_sorry(img, lt, dur):
    v = "sorry"; t0, t1, t2, t3 = at(v, "ខឹង", dur), at(v, "សុំទោស", dur), at(v, "បើយើង", dur), at(v, "យូរណាស់", dur); heading(img, "Write It 100 Times?", 1, 84)
    panel(img, 500, 605, 700, 890, 1, NAVY, 70); rect(img, 500, 605, 640, 820, (240, 244, 252), 44, 0); n = sum(lt > t2 + j * .38 for j in range(8))      # phone chat
    put(img, B.box(400, 230, 40, WHITE, shadow=0), 400, 330, 1); put(img, heart(), 400, 330, .66 * (1 + .05 * math.sin(lt * 7)))
    for j in range(5):                                            # the five newest messages
        m = n - 5 + j if n > 5 else j; y = 520 + j * 96; k = pop(lt, t2 + m * .38)
        if k < .5: ghost(img, 610, y, 340, 84, lt, 40)
        if k > .01: put(img, B.box(340, 84, 40, SKY, shadow=0), 610, y, k); txt(img, SORRY, 610, y - 2, 50, INK, k)
    k = pop(lt, t1)
    if slot(img, 1390, 400, 940, 480, lt, k, 50):
        panel(img, 1390, 400, 940, 480, k, tint(RED, .5), 50)
        if k > .9: txt(img, SORRY, 1390, 300, 120, INK); txt(img, "x 100", 1390, 500, 170, INK)
    k = pop(lt, t2)
    if slot(img, 1390, 860, 940, 340, lt, k, 50):
        panel(img, 1390, 860, 940, 340, k, tint(GOLD, .45), 50)
        if k < .9: return
        timer(img, 1090, 860, .86, (lt - t2) * 260); q = pop(lt, t3); txt(img, f"{n} / 100", 1510, 790, 100, INK)
        if q < 1: ghost(img, 1510, 935, 420, 110, lt, 55)
        pill(img, "Too Slow", 1510, 935, 62, RED, WHITE, q)


def s_short(img, lt, dur):
    v = "short"; t1, t2, t3 = at(v, "សរសេរកូដ", dur), at(v, "បង្ហាញសារ", dur), at(v, "មួយរយដង", dur); heading(img, "With a Loop", 1, 84); ls = ["for (let i = 1; i <= 100; i++) {", f'  console.log("{SORRY}");', "}"]
    ed(img, 645, 435, 1130, 550, [(s, seg(lt, t1 - .7 + i * .35, t1 - .3 + i * .35)) for i, s in enumerate(ls)], 50, 130, hot=1 if lt > t2 else None)
    panel(img, 1555, 605, 650, 890, 1, DARK, 40); txt(img, "Output", 1345, 215, 44, (150, 165, 200), 1, "Medium"); n = int(100 * ease_io(seg(lt, t2, t3 + .9)))
    for j in range(min(n, 24)): txt(img, SORRY, 1345 + j % 3 * 210, 300 + j // 3 * 70, 44, GREEN)
    k = pop(lt, t2)
    if k < 1: ghost(img, 1555, 945, 420, 150, lt, 70)
    pill(img, f"{max(1, n)} / 100", 1555, 945, 84, GOLD, INK, k)
    for x, s, t, c in ((355, "3 Lines of Code", t1 + .5, SKY), (935, "100 Messages", t3, MINT)):
        k = pop(lt, t)
        if not slot(img, x, 890, 550, 280, lt, k, 46): continue
        panel(img, x, 890, 550, 280, k, tint(c, .45), 46)
        if k > .9: txt(img, s.split(" ", 1)[0], x, 840, 120, INK); txt(img, s.split(" ", 1)[1], x, 965, 60, INK)


def s_types(img, lt, dur):
    heading(img, "Today's Lesson", 1, 84)
    for x, n, s, cue, c in ((500, 1, "while", "វ៉ាល", SKY), (1420, 2, "for", "ហ្វ័រ", GOLD)):
        k = pop(lt, at("types", cue, dur) - .1)
        if k < .5: ghost(img, x, 610, 800, 800, lt, 56); put(img, ring(), x, 455, .78, 1, -lt * 80); txt(img, str(n), x, 450, 150, NAVY)
        if k <= .01: continue
        panel(img, x, 610, 800, 800, k, tint(c, .45), 56)
        if k < .9: continue
        put(img, ring(), x, 455, .78, 1, -lt * 80); txt(img, str(n), x, 450, 150, NAVY); code(img, s, x, 775, 640, 200, 140); txt(img, "Loop", x, 940, 70, INK)


def s_while(img, lt, dur):
    v = "while"; t0, t1, t2 = at(v, "សរសេរ វ៉ាល", dur), at(v, "ដាក់លក្ខខណ្ឌ", dur), at(v, "ដាក់កូដ", dur); num_head(img, 1, "while Loop", SKY); z = 100; ls = ["while (condition) {", "  // code to run", "}"]
    x0, ys = ed(img, W / 2, 455, 1500, 580, ls, z, 160, hot=1 if lt > t2 else None)
    boxed(img, x0, ys[0], z, ls[0], 0, 5, t0, lt, PINK); boxed(img, x0, ys[0], z, ls[0], 6, 11, t1, lt, SKY); boxed(img, x0, ys[0], z, ls[0], 18, 1, t2 + .3, lt); boxed(img, x0, ys[2], z, ls[2], 0, 1, t2 + .3, lt)
    for x, a, s, t, c in ((500, "( )", "Condition", t1, SKY), (1420, "{ }", "Code to Repeat", t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, x, 905, 860, 240, lt, k, 46): continue
        panel(img, x, 905, 860, 240, k, tint(c, .45), 46)
        if k > .9: code(img, a, x - 280, 905, 220, 160, 90); txt(img, s, x + 130, 903, 68, INK)


def s_check(img, lt, dur):
    v = "check"; t0, t1, t1b, t2, t2b = at(v, "មុនជុំ", dur), at(v, "ធ្រូ", dur), at(v, "បន្ត", dur), at(v, "false", dur), at(v, "នឹងឈប់", dur); heading(img, "Check Before Every Round", 1)
    code(img, "condition", W / 2, 275, 760, 190, 116); put(img, badge("q", 62), W / 2 + 480, 275 + bob(lt, 0, 6), pop(lt, t0))
    for x, w, s, c, t, tb in ((490, "true", "Run Again", MINT, t1, t1b), (1430, "false", "Stop", RED, t2, t2b)):
        side = -1 if x < 900 else 1; arrow(img, W / 2 + side * 230, 385, x - side * 90, 475, ease_out(seg(lt, t - .4, t)), INK, 16); k = pop(lt, t)
        if not slot(img, x, 765, 860, 560, lt, k, 50): continue
        panel(img, x, 765, 860, 560, k, tint(c, .55), 50)
        if k < .9: continue
        tf(img, w, x, 595, 70, 1, lt); q = pop(lt, tb)
        if x < 900: put(img, ring(), x - 215, 820, .72, 1, -max(0, lt - tb) * 120)
        else: put(img, stop(), x - 215, 820, 1.15)
        if q < 1: ghost(img, x + 185, 820, 400, 150, lt, 60)
        txt(img, s, x + 185, 818, 76, INK, q)
    q = ease_out(seg(lt, t1b, t1b + .6))                          # back to the condition
    if q > 0: rect(img, 130, 480 - 102.5 * q, 16, 205 * q, INK, 6, 0)
    arrow(img, 124, 275, 560, 275, ease_out(seg(lt, t1b + .6, t1b + 1.1)), INK, 16)


def s_wcode(img, lt, dur):
    v = "wcode"; t0, t1, t2, t3 = at(v, "បង្កើតអថេរ", dur), at(v, "ស្មើនឹងមួយ", dur), at(v, "លក្ខខណ្ឌ", dur), at(v, "ឬស្មើ", dur); num_head(img, 1, "while Loop Example", SKY)
    x0, ys = trace(img, lt, WHILE, 64, 122, [(0, None, None, None, None, False), (t0, None, 0, None, None, False), (t1, 1, 0, None, None, False), (t2, 1, 1, None, None, False), (t3, 1, 1, "i <= 5", None, False)], h=890)
    boxed(img, x0, ys[0], 64, WHILE[0], 4, 5, t0, lt); boxed(img, x0, ys[1], 64, WHILE[1], 7, 6, t2, lt, SKY)
    k = pop(lt, t2)
    if k < 1: ghost(img, 645, 955, 640, 110, lt, 55)
    pill(img, "Is i Still 5 or Less?", 645, 955, 56, GOLD, INK, k)


def s_wrun(img, lt, dur):
    v = "wrun"; t0, t1, t2, t3 = at(v, "true", dur), at(v, "កូដបង្ហាញ", dur), at(v, "បូកបូក", dur), at(v, "ត្រឡប់", dur); num_head(img, 1, "Round 1", SKY)
    x0, ys = trace(img, lt, WHILE, 64, 122, [(0, 1, 1, "1 <= 5", None, False), (t0, 1, 1, "1 <= 5", "true", False), (t1, 1, 2, "1 <= 5", "true", True), (t2, 1, 3, "1 <= 5", "true", False), (t2 + .4, 2, 3, None, None, False), (t3 + .3, 2, 1, "2 <= 5", None, False)], h=890)
    boxed(img, x0, ys[3], 64, WHILE[3], 2, 3, t2, lt, GOLD); q = ease_out(seg(lt, t3 - .3, t3 + .3))      # back up to the condition
    if q > 0: rect(img, 1050, ys[3] - (ys[3] - ys[1]) * q / 2, 16, (ys[3] - ys[1]) * q, MINT, 6, 0); rect(img, 970, ys[3], 176, 16, MINT, 6, 0)
    arrow(img, 1056, ys[1], 850, ys[1], ease_out(seg(lt, t3 + .3, t3 + .6)), MINT, 16); k = pop(lt, t3 + .4)
    if k < 1: ghost(img, 645, 955, 480, 110, lt, 55)
    pill(img, "Check Again", 645, 955, 56, MINT, INK, k)


def s_wstop(img, lt, dur):
    v = "wstop"; t0, t1, t2 = at(v, "ស្មើប្រាំមួយ", dur), at(v, "false", dur), at(v, "នឹងឈប់", dur); num_head(img, 1, "Until i = 6", SKY); r = rounds(.1, t0 - .1, (2, 3, 4, 5), 1, 2)
    st = [(-9, 1, 2, "1 <= 5", "true", True)] + r + [(t0, 6, 3, None, None, False), (t0 + .5, 6, 1, "6 <= 5", None, False), (t1, 6, 1, "6 <= 5", "false", False), (t2, 6, 4, "6 <= 5", "false", False)]
    trace(img, lt, WHILE, 60, 88, st, plan(st, (1, 2, 3, 4, 5))); halt(img, lt, t2, 1070, 470)


def s_infinite(img, lt, dur):
    v = "infinite"; t0, t1, t2, t3, t4 = at(v, "បូកបូក", dur), at(v, "នៅតែស្មើ", dur), at(v, "true", dur), at(v, "មិនឈប់", dur), at(v, "លូបគ្មាន", dur); heading(img, "Be Careful!", 1, 84); ls = WHILE[:3] + ["", "}"]
    hot = 1 + int(lt * 3) % 2; _, ys = ed(img, 645, 450, 1130, 580, ls, 60, 88, hot=hot); pill(img, "No i++", 400, ys[3], 44, RED, WHITE, pop(lt, t0))
    state(img, lt, 1 if lt > t1 else None, "1 <= 5" if lt > t2 - .5 else None, "true" if lt > t2 else None, [(1, t2 + .2 + j * .3) for j in range(5)] if lt < t3 else [(1, -9)] * 5)
    if lt > t3: txt(img, "...", 1555, 975, 90, GREEN)
    k = pop(lt, t4 - .1); put(img, warn(), 1090, 235, .48 * (1 + .06 * math.sin(lt * 8)))
    if slot(img, 645, 905, 1130, 290, lt, k, 46):
        panel(img, 645, 905, 1130, 290, k, tint(RED, .45), 46)
        if k > .9: put(img, ring(), 250, 905, .44, 1, -lt * 260); txt(img, "Infinite Loop", 760, 902, 104, INK)


def s_change(img, lt, dur):
    v = "change"; t0, t2 = at(v, "ត្រូវបានប្ដូរ", dur), at(v, "អាចឈប់", dur); heading(img, "Change the Variable Every Round", 1); code(img, "i++", W / 2, 290, 520, 200, 130); st = (t2 - t0 - .2) / 5; ts = [-9] + [t0 + j * st for j in range(4)] + [t2]
    for j in range(6):
        x, k, last = 210 + j * 300, pop(lt, ts[j]), j == 5
        if j: arrow(img, x - 200, 580, x - 105, 580, ease_out(seg(lt, ts[j] - .25, ts[j])), INK, 14)
        if slot(img, x, 580, 190, 220, lt, k, 44):
            panel(img, x, 580, 190, 220, k, tint(RED if last else MINT, .35), 44)
            if k > .9: txt(img, str(j + 1), x, 575, 130, INK)
        tf(img, "false" if last else "true", x, 780, 50, pop(lt, ts[j] + .15), lt)
    k = pop(lt, t2 + .3)
    if k < 1: ghost(img, W / 2, 955, 900, 120, lt, 60)
    pill(img, "Now the Loop Can Stop", W / 2, 955, 64, NAVY, WHITE, k)


def s_for(img, lt, dur):
    v = "for"; t1, t2, t3 = at(v, "ដឹងចំនួន", dur), at(v, "សំខាន់បី", dur), at(v, "វង់ក្រចក", dur); num_head(img, 2, "for Loop", GOLD); z = 60; ls = ["for (initialization; condition; increment) {", "  // code to run", "}"]
    x0, ys = ed(img, W / 2, 445, 1780, 560, ls, z, 145)
    for i, n, c, d in ((5, 14, MINT, 0), (21, 9, SKY, .2), (32, 9, GOLD, .4)): boxed(img, x0, ys[0], z, ls[0], i, n, t2 + d, lt, c)
    for x, s, t, c in ((500, "Known Number of Rounds", t1, GOLD), (1420, "3 Parts in ( )", t2, SKY)):
        k = pop(lt, t)
        if not slot(img, x, 890, 860, 250, lt, k, 46): continue
        panel(img, x, 890, 860, 250, k, tint(c, .45), 46)
        if k > .9: txt(img, s, x, 888, 58 if x < 900 else 84, INK)


def s_parts(img, lt, dur):
    v = "parts"; ts = [at(v, s, dur) for s in ("ផ្នែកទីមួយ", "ផ្នែកទីពីរ", "ផ្នែកទីបី")]; num_head(img, 2, "The 3 Parts", GOLD); z = 86; x0, ys = ed(img, W / 2, 420, 1780, 510, FOR, z, 140)
    for j, (i, n, s, a, c) in enumerate(((5, 9, "Initialization", "Start Value", MINT), (16, 6, "Condition", "Keep Going?", SKY), (24, 3, "Increment", "After Every Round", GOLD))):
        x, k = 340 + j * 620, pop(lt, ts[j]); boxed(img, x0, ys[0], z, FOR[0], i, n, ts[j], lt, c)
        if not slot(img, x, 870, 580, 330, lt, k, 46): continue
        panel(img, x, 870, 580, 330, k, tint(c, .45), 46)
        if k > .9: put(img, B.box(92, 92, 46, c, shadow=0), x - 215, 780); txt(img, str(j + 1), x - 217, 776, 54, INK); txt(img, s, x + 45, 776, 56, INK); code(img, FOR[0][i:i + n], x, 890, 440, 110, 66, 1, 28); txt(img, a, x, 990, 46, INK)


def s_frun(img, lt, dur):
    v = "frun"; t0, t1, t2, t3, t4 = at(v, "ចាប់ផ្ដើម", dur), at(v, "រាល់ជុំ", dur), at(v, "ស្មើប្រាំមួយ", dur), at(v, "false", dur), at(v, "នឹងឈប់", dur); num_head(img, 2, "for Loop Example", GOLD)
    st = [(-9, None, None, None, None, False), (t0, 1, 0, None, None, False)] + rounds(t1, t2 - .1, (1, 2, 3, 4, 5), 0, 1) + [(t2, 6, 0, "6 <= 5", None, False), (t3, 6, 0, "6 <= 5", "false", False), (t4, 6, 2, "6 <= 5", "false", False)]
    x0, ys = trace(img, lt, FOR, 54, 150, st, plan(st, (1, 2, 3, 4, 5))); boxed(img, x0, ys[0], 54, FOR[0], 5, 9, t0, lt, MINT) if lt < t1 else boxed(img, x0, ys[0], 54, FOR[0], 16, 6, t2, lt, RED); halt(img, lt, t4, 1070, 600)


def plan(st, vals, word=None, never=9e9):
    """Tiles for all rounds from the start: printed ones light up at their print step. word = {value: (word, time)}."""
    tt = {s[1]: s[0] for s in st if s[5]}; return [(i, *(word or {}).get(i, ("Print", tt.get(i, never)))) for i in vals]


def s_down(img, lt, dur):
    v = "down"; t0, t1 = at(v, "ពីប្រាំ", dur), at(v, "ដកដក", dur); cs = [at(v, s, dur) for s in ("ប្រាំ បួន", "បួន", "បី", "ពីរ", "មួយ។")]; num_head(img, 2, "Count Down", GOLD)
    st = [(-9, None, None, None, None, False), (t0, 5, 0, None, None, False)] + [s for i, c in zip((5, 4, 3, 2, 1), cs) for s in ((c - .12, i, 0, f"{i} >= 1", "true", False), (c, i, 1, f"{i} >= 1", "true", True))] + [(cs[-1] + .8, 0, 0, "0 >= 1", "false", False)]
    x0, ys = trace(img, lt, DOWN, 54, 150, st, plan(st, (5, 4, 3, 2, 1))); boxed(img, x0, ys[0], 54, DOWN[0], 5, 9, t0, lt, MINT); boxed(img, x0, ys[0], 54, DOWN[0], 24, 3, t1, lt, GOLD); halt(img, lt, cs[-1] + 1.0, 1070, 600)


def keyword(img, lt, dur, v, word, t0, t3, tn, vals, tiles):
    """break / continue on the same program: rounds 1 and 2 print, round 3 meets the keyword."""
    ls = [s.replace("{};", word + ";") for s in SKIP]; r = rounds(t3 - 1.7, t3 - .1, (1, 2), 0, 4)
    st = [(-9, None, None, None, None, False)] + r + [(t3, 3, 1, "3 === 3", "true", False), (tn, 3, 2, "3 === 3", "true", False)] + vals
    x0, ys = trace(img, lt, ls, 54, 80, st, plan(st, (1, 2, 3, 4, 5), tiles)); boxed(img, x0, ys[2], 54, ls[2], 4, len(word), t0, lt, RED if word == "break" else LILAC); return ys


def s_break(img, lt, dur):
    v = "break"; t0, t3, t4 = at(v, "ប្រេក", dur), at(v, "ស្មើបី", dur), at(v, "ឈប់ត្រឹម", dur); heading(img, "break = Stop the Loop", 1, 78)
    keyword(img, lt, dur, v, "break", t0, t3, t4 - .3, [], {3: ("Stop", t4), 4: ("Not Run", t4 + .3), 5: ("Not Run", t4 + .45)}); halt(img, lt, t4, 1060, 450)


def s_continue(img, lt, dur):
    v = "continue"; t0, t3, t4, t5 = at(v, "ខនធីញួ", dur), at(v, "ស្មើបី", dur), at(v, "ត្រូវបានរំលង", dur), at(v, "លេខបួន", dur); heading(img, "continue = Skip This Round", 1, 78)
    ys = keyword(img, lt, dur, v, "continue", t0, t3, t4 - .1, rounds(t5 - .2, t5 + 1.0, (4, 5), 0, 4), {3: ("Skip", t4)})
    if lt < t5: pill(img, "Next Round", 1010, ys[2], 36, LILAC, INK, pop(lt, t4 + .1))


def s_recap(img, lt, dur):
    v = "recap"; t0, t1, t2, t3, t4 = at(v, "ខ្លី", dur), at(v, "ងាយស្រួល", dur), at(v, "ហ្វ័រ", dur), at(v, "វ៉ាល", dur), at(v, "ត្រូវបន្ត", dur); heading(img, "What We Learned Today", 1)

    def row(x, y, w, s, a, t, c, cw, z=70):
        k = pop(lt, t)
        if not slot(img, x, y, w, 190, lt, k): return
        panel(img, x, y, w, 190, k, tint(c, .4), 44)
        if k < .9: return
        l = x - w / 2; rect(img, l + 30 + cw / 2, y, cw, 140, SKYBG, 34, 6); C.ccs(img, s, l + 30 + cw / 2, y - 2, 84 if cw > 400 else 66); txt(img, a, (l + 30 + cw + x + w / 2) / 2, y, z, INK)
    for x, s, t in ((525, "Short Code", t0), (1395, "Easy to Change", t1)):
        k = pop(lt, t)
        if slot(img, x, 275, 830, 190, lt, k): panel(img, x, 275, 830, 190, k, tint(MINT, .4), 44); (put(img, badge("ok", 52), x - 330, 275), txt(img, s, x + 45, 273, 76, INK)) if k > .9 else None
    row(W / 2, 495, 1700, "for", "Known Number of Rounds", t2, GOLD, 440); row(W / 2, 715, 1700, "while", "Until the Condition is false", t3, SKY, 440)
    row(525, 935, 830, "break", "Stop", t4 + .3, RED, 350, 76); row(1395, 935, 830, "continue", "Skip", t4 + .8, LILAC, 350, 76)


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "បង្ហាញលេខមួយ", dur), at("outro", "ដល់លេខដប់", dur); heading(img, "Your Turn!", 1, 92); code(img, "for   or   while ?", W / 2, 330, 1240, 220, 100); st = (t2 + .4 - t1) / 9
        for i in range(10):
            x, y, k = 360 + i % 5 * 300, 610 + i // 5 * 200, pop(lt, t1 + i * st)
            if slot(img, x, y, 240, 165, lt, k, 40): panel(img, x, y, 240, 165, k, tint((SKY, MINT, GOLD, LILAC, RED)[i % 5], .4), 40); txt(img, str(i + 1), x, y - 3, 100, INK) if k > .9 else None
        pill(img, "Print 1 to 10", W / 2, 985, 60, NAVY); return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"while": SKY, "infinite": RED, "for": GOLD, "break": LILAC, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"what": ["រង្វិលជុំ", "ធ្វើការងារ", "ស្វ័យប្រវត្តិ", "មិនបាច់"], "sorry": ["សុំទោស", "បើយើង", "យូរណាស់"], "short": ["សរសេរកូដ", "បង្ហាញសារ", "មួយរយដង"], "types": ["វ៉ាល", "ហ្វ័រ"], "while": ["ដាក់លក្ខខណ្ឌ", "ដាក់កូដ"],
        "check": ["ធ្រូ", "false"], "wcode": ["ស្មើនឹងមួយ", "លក្ខខណ្ឌ", "ឬស្មើ"], "wrun": ["true", "កូដបង្ហាញ", "បូកបូក", "ត្រឡប់"], "wstop": ["ស្មើប្រាំមួយ", "false", "នឹងឈប់"], "infinite": ["បូកបូក", "true", "លូបគ្មាន"], "change": ["ត្រូវបានប្ដូរ", "អាចឈប់"],
        "for": ["ដឹងចំនួន", "សំខាន់បី"], "parts": ["ផ្នែកទីមួយ", "ផ្នែកទីពីរ", "ផ្នែកទីបី"], "frun": ["ចាប់ផ្ដើម", "ស្មើប្រាំមួយ", "false", "នឹងឈប់"], "down": ["ពីប្រាំ", "ដកដក", "ប្រាំ បួន"], "break": ["ប្រេក", "ស្មើបី", "ឈប់ត្រឹម"],
        "continue": ["ខនធីញួ", "ស្មើបី", "ត្រូវបានរំលង"], "recap": ["ខ្លី", "ងាយស្រួល", "ហ្វ័រ", "វ៉ាល", "ត្រូវបន្ត"], "outro": ["បង្ហាញលេខមួយ"]}


def clicks(scene, dur): return []
