"""Operators in JavaScript, part 2 (JavaScript course, lesson 6, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
true is always green, false always red; comparison is blue, logic is purple. Helpers: part 1 (js_operators/jso_scenes.py).
"""
import functools, json, math, pathlib, re, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path += [str(D.parent / "js_operators")]
import jso_scenes as O  # noqa: E402
from jso_scenes import (B, C, CW, GOLD, GREEN, GREY, H, INK, K, LEAD, LILAC, MINT, NAVY, NOTE, OPC, ORANGE, P, PAD, PINK, RED, SKY, SKYBG, STEEL,  # noqa: E402,F401
                        W, WHITE, YEL, arrow, badge, bob, corner, drop, ease_io, ease_out, ed, ghost, heading, logo, num_head, opc, panel,
                        person, pill, pop, put, rect, seg, slot, tint, txt, ty, vbox)

switch, hero = C.T.switch, C.T.V.hero
HOLD = {"title": .4, "review": .7, "today": .8, "compare": .8, "bool": 1.0, "bigger": 1.0, "orequal": 1.1, "age": 1.1, "assign": 1.0, "loose": 1.1, "strict": 1.1,
        "prefer": .8, "notequal": 1.0, "logic": 1.0, "and": 1.1, "andex": 1.2, "or": 1.1, "orex": 1.1, "not": 1.0, "notex": 1.1, "game": .9, "gamecheck": 1.1,
        "gameplay": 1.2, "recap": 1.3, "outro": .7}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
SYMS = [(">", "Greater", SKY), ("<", "Less", SKY), ("===", "Equal", SKY), ("&&", "And", LILAC), ("||", "Or", LILAC), ("!", "Not", LILAC)]


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- code colours: comparison and logic signs orange, a single = stays white
TOK = re.compile(r'"[^"]*"?|===|!==|==|!=|>=|<=|&&|\|\||[+\-*/%]=|[+\-*/%<>!]|\b\d[\d.]*\b|\w+|\s+|.')


def parts(s, com):
    if com: return [(s, GREY)]
    m = re.search(r"//|/\*", s); a = m.start() if m else len(s)
    return [(t, OPC if t != "=" and t[0] in "=!<>&|+-*/%" else C.T.tcol(t)) for t in TOK.findall(s[:a])] + ([(s[a:], GREY)] if m else [])


C.parts = parts                  # the editor of lesson 5 now uses this colouring


# ---------------------------------------------------------------- pictures
def tf(img, v, x, y, size, k, lt=0.0):
    """true / false pill; its empty place before it lands."""
    if k < 1: ghost(img, x, y, int(size * 3.7), size * 2, lt, size)
    pill(img, v, x, y, size, MINT if v == "true" else RED, INK if v == "true" else WHITE, k)


def code(img, s, x, y, w, h, size, k=1.0, r=34):
    """Code on a dark card, centred at x."""
    if k > .01: rect(img, x, y, w * k, h * k, SKYBG, r, 6)
    if k > .9: C.ccs(img, s, x, y, size)


def check(img, lt, x, y, w, s, v, t, tv, col, size=88, h=230):
    """Card: code -> true / false."""
    k = pop(lt, t)
    if not slot(img, x, y, w, h, lt, k): return
    panel(img, x, y, w, h, k, tint(col, .5), 44)
    if k < .9: return
    cw = w - 540; code(img, s, x - w / 2 + 45 + cw / 2, y, cw, h - 70, size); a = x + w / 2 - 470
    arrow(img, a, y, a + 105, y, ease_out(seg(lt, tv - .3, tv)), INK, 14); tf(img, v, x + w / 2 - 195, y, 72, pop(lt, tv), lt)


def dots(img, x, y, n, col, lt, t, u=37):
    """Column of n blocks, growing from the ground at y."""
    for i in range(n):
        k = pop(lt, t + i * .05)
        if k > .01: rect(img, x, y - u / 2 - i * u, 170 * k, (u - 3) * k, col, 10, 4)


def versus(img, lt, x, title, a, s, b, v, t, tv, col, first=False):
    """Two block towers with the comparison under them and its result."""
    k = 1 if first else pop(lt, t)
    if not slot(img, x, 600, 860, 800, lt, k, 50): return
    panel(img, x, 600, 860, 800, k, tint(col, .55), 50)
    if k < .9: return
    txt(img, title, x, 258, 60, INK); q = t if first else t + .15
    for dx, n, c in ((-220, a, SKY), (220, b, GOLD)): dots(img, x + dx, 690, n, c, lt, q, 37 if max(a, b) > 5 else 66)
    code(img, f"{a} {s} {b}", x - 180, 860, 430, 170, 100); tf(img, v, x + 260, 860, 70, pop(lt, tv), lt)
    d = ImageDraw.Draw(img); d.line((x - 360, 694, x + 360, 694), fill=INK + (255,), width=8)


@functools.lru_cache(maxsize=None)
def id_card():
    p = P(420, 270); p.rr((8, 8, 412, 262), 28, WHITE, 7).rr((8, 8, 412, 74), 28, SKY, 7).rr((12, 50, 408, 74), 0, SKY, 0).line([(10, 74), (410, 74)], INK, 6).rr((38, 100, 158, 236), 14, tint(GOLD, .5), 5)
    p.rr((66, 196, 130, 234), 14, ORANGE, 0).el(98, 158, 30, 34, (255, 214, 178), 4)
    for y, w in ((116, 180), (156, 140), (196, 160)): p.rr((190, y, 190 + w, y + 18), 9, STEEL, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def heart(on=True):
    p = P(110, 100); c = RED if on else STEEL
    pts = [(55 + 44 * math.sin(a) ** 3, 45 - 2.75 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (i * math.pi / 30 for i in range(60))]
    p.poly(pts, c, 6).el(38, 32, 7, 6, WHITE, 0); return p.done()


def stage(img, x, y, w, h):
    """Game screen: sky, clouds, grass."""
    panel(img, x, y, w, h, 1, (190, 225, 255), 40); l, top, g = x - w / 2, y - h / 2, y + h / 2 - 110; d = ImageDraw.Draw(img)
    d.rounded_rectangle((l + 6, g, l + w - 7, y + h / 2 - 7), 34, fill=(90, 185, 120, 255)); d.rectangle((l + 6, g, l + w - 7, g + 40), fill=(90, 185, 120, 255)); d.line((l + 6, g, l + w - 7, g), fill=INK + (255,), width=7)
    for cx, r in ((.14, 28), (.19, 38), (.24, 28)): d.ellipse((l + w * cx - r, top + h * .3 - r, l + w * cx + r, top + h * .3 + r), fill=WHITE + (255,))
    return g


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ស្វាគមន៍", dur); pill(img, "LESSON 06 - PART 2", W / 2, 115, 50, NAVY)
    txt(img, "Operators in JavaScript", W / 2, 270, 122, NAVY, B.squash(lt, q, .5, .12)[1]); txt(img, "សញ្ញាប្រមាណវិធី ក្នុង JavaScript", W / 2, 400, 64, PINK)
    for i, (s, n, c) in enumerate(SYMS):
        hop = 38 * abs(math.sin((lt - q - i * .1) * 5)) * (1 - seg(lt, q + .8, q + 1.8)) if lt > q + i * .1 else 0
        opc(img, 210 + i * 300, 760 + bob(lt, i, 5) - hop, 270, 430, s, n, c, 1, 105, 54)


def rows(img, lt, items, codes):
    """Three wide cards: code on the left, what it does on the right."""
    for i, ((t, a, c), s) in enumerate(zip(items, codes)):
        y, k = 330 + i * 275, pop(lt, t)
        if not slot(img, W / 2, y, 1700, 240, lt, k): continue
        panel(img, W / 2, y, 1700, 240, k, tint(c, .4), 44)
        if k < .9: continue
        rect(img, 560, y, 800, 176, SKYBG, 34, 6); C.ccs(img, s, 560, y, 104); txt(img, a, 1370, y, 80, INK); put(img, badge("ok", 46), 1790, y - 102, pop(lt, t + .4))


def s_review(img, lt, dur):
    heading(img, "Part 1: What We Know", 1); t = lambda w: at("review", w, dur) - .1  # noqa: E731
    rows(img, lt, ((t("សញ្ញាសម្រាប់"), "Calculate", SKY), (t("វិធីសរសេរ"), "Shorter Code", MINT), (t("ការភ្ជាប់"), "Join Strings", GOLD)), ("+ - * / %", "+=  ++  --", '"A" + "B"'))


def s_today(img, lt, dur):
    heading(img, "Today's Lesson", 1)
    for n, x, name, syms, e, cue, c in ((1, 490, "Comparison", (">", "<", "==="), "10 > 5", "ប្រៀបធៀប", SKY), (2, 1430, "Logical", ("&&", "||", "!"), "true && true", "ផ្សំ", LILAC)):
        k = pop(lt, at("today", cue, dur) - .1)
        if not slot(img, x, 600, 860, 760, lt, k, 50): continue
        panel(img, x, 600, 860, 760, k, tint(c, .5), 50)
        if k < .9: continue
        put(img, B.box(110, 110, 55, c), x - 330, 325); txt(img, str(n), x - 333, 321, 62); txt(img, name, x + 40, 322, 84, NAVY)
        for i, s in enumerate(syms): panel(img, x - 265 + i * 265, 560 + bob(lt, i, 5), 235, 220, 1, c, 36); K.code(img, s, x - 265 + i * 265, 560 + bob(lt, i, 5), 105, WHITE)
        code(img, e, x, 835, 760, 170, 90)


def s_compare(img, lt, dur):
    num_head(img, 1, "Comparison Operators", SKY); ts = [at("compare", w, dur) - .1 for w in ("ស្មើគ្នា", "ធំជាង", "តូចជាង")]; t0 = at("compare", "តម្លៃពីរ", dur)
    for i, (x, n, c) in enumerate(((430, "10", SKY), (1490, "5", GOLD))):
        hop = 40 * math.sin(math.pi * seg(lt, t0 + i * .2, t0 + i * .2 + .45)); panel(img, x, 440 + bob(lt, i, 6) - hop, 460, 420, 1, tint(c, .4), 50); K.code(img, n, x, 440 + bob(lt, i, 6) - hop, 230, INK)
    n = sum(lt > t for t in ts); z = B.squash(lt, ts[n - 1], .4, .2)[1] if n else 1
    put(img, B.box(300, 300, 150, NAVY), W / 2, 440, z); K.code(img, ("?", "===", ">", "<", "?")[n + (n == 3 and lt > ts[2] + 1.1)], W / 2, 436, 120, NOTE)
    for i, (s, c) in enumerate((("Equal?", MINT), ("Greater?", SKY), ("Less?", GOLD))):
        x, k = 430 + i * 530, pop(lt, ts[i])
        if k < 1: ghost(img, x, 850, 440, 160, lt, 70)
        pill(img, s, x, 850, 72, c, INK, k)


def s_bool(img, lt, dur):
    t0, t1, t2 = at("bool", "ប៊ូលៀន", dur), at("bool", "true", dur), at("bool", "false", dur); heading(img, "Comparison Gives a Boolean", 1)
    panel(img, W / 2, 310, 760, 210, 1, SKYBG, 44); C.ccs(img, "a > b", W / 2, 310, 130)
    for x, v, kh, t, tk, c in ((490, "true", "ពិត", t1, at("bool", "ពិត ឬ", dur), MINT), (1430, "false", "មិនពិត", t2, at("bool", "មិនពិត", dur), RED)):
        arrow(img, W / 2 + (-150 if x < 900 else 150), 440, x + (140 if x < 900 else -140), 560, ease_out(seg(lt, t0, t0 + .5)), INK, 16); k = pop(lt, t)
        if not slot(img, x, 780, 760, 400, lt, k, 50): continue
        panel(img, x, 780, 760, 400, k, tint(c, .55), 50)
        if k > .9: pill(img, v, x, 705, 90, c, INK if v == "true" else WHITE); txt(img, kh, x, 890, 84, INK, pop(lt, tk))


def s_bigger(img, lt, dur):
    heading(img, "Greater or Less?", 1)
    versus(img, lt, 490, "Greater Than", 10, ">", 5, "true", .1, at("bigger", "true", dur), SKY, True); versus(img, lt, 1430, "Less Than", 8, "<", 3, "false", at("bigger", "ប្រាំបី", dur), at("bigger", "false", dur), LILAC)


def s_orequal(img, lt, dur):
    heading(img, "Or Equal", 1); v = VO["orequal"]["vo"]; assert v.count("true") == 1
    versus(img, lt, 490, "Greater or Equal", 5, ">=", 5, "true", .1, at("orequal", "true", dur), SKY, True); versus(img, lt, 1430, "Less or Equal", 3, "<=", 2, "false", at("orequal", "និងតូចជាងឬស្មើ", dur), at("orequal", "false", dur), LILAC)


def rowed(img, lt, x, y, w, h, lines, size, gap, res, hot, title="lesson.js"):
    """Editor with true / false pills at the right end of its lines. res = (line, value, time)."""
    _, ys = ed(img, x, y, w, h, lines, size, gap, hot=hot, title=title)
    for i, v, t in res: tf(img, v, x + w / 2 - 175, ys[i], 56, pop(lt, t), lt)


def s_age(img, lt, dur):
    t0, t1, t2, t3, t4 = (at("age", w, dur) for w in ("ស្មើនឹង", "អាយុ ធំជាងឬស្មើ", "true", "អាយុ ធំជាងម្ភៃ", "false")); heading(img, "Let's Try!", 1)
    rowed(img, lt, 650, 590, 1140, 700, ["let age = 18;", ("age >= 18", ty(lt, t1, .5)), ("age > 20", ty(lt, t3, .5))], 92, 195, ((1, "true", t2), (2, "false", t4)), 2 if lt > t3 else 1 if lt > t1 else 0)
    vbox(img, 1560, 690, "age", (("18", drop(lt, t0), 0),), 1.3, 1, SKY)


def s_assign(img, lt, dur):
    t1, t2 = at("assign", "ដាក់តម្លៃ", dur), at("assign", "វាមិនមែន", dur); heading(img, "One = Stores a Value", 1)
    panel(img, 560, 590, 960, 780, 1, tint(MINT, .6), 50); code(img, "age = 18", 560, 325, 800, 180, 120); x = 560 + (4.5 - 4) * 120 * CW; g = ease_out(seg(lt, .3, .7))
    if g > 0: rect(img, x, 325, 84, 130 * g, (16, 22, 42), 16, 6, out=NOTE); put(img, K.code_spr("=", 120, NOTE), x, 325, g)
    vbox(img, 560, 690, "age", (("18", drop(lt, t1), 0),), 1.05, 1, SKY); k = pop(lt, t1 + .4)
    if k < 1: ghost(img, 560, 900, 560, 110, lt, 50)
    pill(img, "Store a Value", 560, 900, 56, MINT, INK, k); k = pop(lt, t2)
    if slot(img, 1470, 590, 720, 780, lt, k, 50): panel(img, 1470, 590, 720, 780, k, tint(RED, .65), 50)
    if k > .9:
        for dx, s in ((-215, "age"), (215, "18")): rect(img, 1470 + dx, 440, 230, 200, WHITE, 36, 6); K.code(img, s, 1470 + dx, 440, 90, NAVY)
        K.code(img, "=", 1470, 440, 130, INK); put(img, badge("no", 90), 1470, 670, pop(lt, t2 + .4)); txt(img, "Not for", 1470, 815, 64, INK); txt(img, "Comparing", 1470, 895, 64, INK)


def duo(img, lt, op, conv=0.0):
    """Number 5 and String "5" on both sides of the sign; conv 0..1 = the String is turned into a Number."""
    for x, s, n, c in ((420, "5", "Number", SKY), (1500, '"5"' if conv < .5 else "5", "String" if conv < .5 else "Number", GOLD if conv < .5 else SKY)):
        z = max(.06, abs(math.cos(math.pi * conv))) if x > 900 else 1; y = 430 + bob(lt, x, 5)
        panel(img, x, y, 520 * z, 440, 1, tint(c, .4), 46)
        if z > .85: rect(img, x, y - 50, 400, 250, WHITE, 34, 6); K.code(img, s, x, y - 50, 170, NAVY); txt(img, n, x, y + 148, 66, INK)
    put(img, B.box(300, 300, 150, NAVY), W / 2, 430); K.code(img, op, W / 2, 426, 125, NOTE)


def s_loose(img, lt, dur):
    t1, t2, t3 = at("loose", "បម្លែង", dur), at("loose", "ដូច្នេះ", dur), at("loose", "true", dur); heading(img, "== Converts the Type First", 1); duo(img, lt, "==", ease_io(seg(lt, t1, t1 + .7))); k = pop(lt, t1)
    if k < 1: ghost(img, 1500, 725, 520, 100, lt, 48)
    pill(img, "String to Number", 1500, 725, 48, ORANGE, INK, k); check(img, lt, W / 2, 900, 1500, '5 == "5"', "true", t2, t3, MINT, 120)


def s_strict(img, lt, dur):
    t1, t2, t3, t4 = at("strict", "ទាំងតម្លៃ", dur), at("strict", "និងប្រភេទទិន្នន័យ", dur), at("strict", "លេខ និង", dur), at("strict", "false", dur); heading(img, "=== Checks Value and Type", 1); duo(img, lt, "===")
    for x, s, b, t, tb in ((W / 2 - 165, "Value", "ok", t1, t1 + .3), (W / 2 + 165, "Type", "no", t2, at("strict", "មិនមែន", dur))):
        k = pop(lt, t)
        if k < 1: ghost(img, x, 710, 290, 110, lt, 50)
        pill(img, s, x, 710, 54, WHITE, INK, k); put(img, badge(b, 38), x + 115, 662, pop(lt, tb))
    check(img, lt, W / 2, 900, 1500, '5 === "5"', "false", t3, t4, RED, 120)


def s_prefer(img, lt, dur):
    t1, t2 = at("prefer", "ស្មើបីដង", dur), at("prefer", "កុំឱ្យ", dur); heading(img, "Which One Should We Use?", 1); q = ease_out(seg(lt, t1, t1 + .4))
    panel(img, 480, 560, 720, 600, 1, tint(STEEL, .5), 50); rect(img, 480, 480, 520, 320, SKYBG, 44, 6); K.code(img, "==", 480, 476, 190, STEEL if lt > t1 else NOTE); txt(img, "Value", 480, 755, 68, INK)
    if q > 0: put(img, B.starburst(390, 20, YEL), 1400, 565, q, rot=lt * 5)
    panel(img, 1400, 560, 720, 600, 1 + .04 * math.sin(math.pi * seg(lt, t1, t1 + .4)), tint(MINT, .35), 50); rect(img, 1400, 480, 520, 320, SKYBG, 44, 6); K.code(img, "===", 1400, 476, 190, NOTE); txt(img, "Value + Type", 1400, 755, 68, INK)
    put(img, badge("ok", 76), 1735, 285, pop(lt, t1 + .2)); k = pop(lt, t2)
    if k < 1: ghost(img, W / 2, 975, 860, 120, lt, 56)
    pill(img, "Prefer === for Safer Code", W / 2, 975, 58, NAVY, WHITE, k)


def s_notequal(img, lt, dur):
    t1, t2, t3, t4 = (at("notequal", w, dur) for w in ("សញ្ញាឧទាន", "សញ្ញាស្មើពីរដង", "ឧទាហរណ៍", "true")); heading(img, "Not Equal", 1)
    for x, s, n, c, t, w in ((330, "!", "Not", ORANGE, t1, 440), (890, "==", "Equal", SKY, t2, 440), (1520, "!==", "Not Equal", GOLD, t2 + .6, 560)):
        k = pop(lt, t)
        if slot(img, x, 440, w, 480, lt, k): opc(img, x, 440, w, 480, s, n, c, k, 170, 66)
    K.code(img, "+", 610, 440, 120, NAVY); K.code(img, "=", 1175, 440, 120, NAVY); check(img, lt, W / 2, 880, 1500, "5 !== 3", "true", t3, t4, MINT, 120)


def s_logic(img, lt, dur):
    num_head(img, 2, "Logical Operators", LILAC); ts = [at("logic", w, dur) - .1 for w in ("គឺ និង", "ឬ មិន", "មិន។")]
    for i, (s, n, kh, c) in enumerate((("&&", "AND", "និង", SKY), ("||", "OR", "ឬ", GOLD), ("!", "NOT", "មិន", ORANGE))):
        x, k = 350 + i * 610, pop(lt, ts[i])
        if not slot(img, x, 500, 550, 600, lt, k, 46): continue
        panel(img, x, 500, 550, 600, k, tint(c, .4), 46)
        if k > .9: rect(img, x, 390, 460, 310, SKYBG, 34, 6); K.code(img, s, x, 386, 200, NOTE); txt(img, n, x, 625, 88, INK); txt(img, kh, x, 730, 60, NAVY)
    for x, s, t in ((560, "Combine Conditions", at("logic", "ផ្សំ", dur)), (1390, "Flip the Result", at("logic", "បញ្ច្រាស", dur))):
        k = pop(lt, t)
        if k < 1: ghost(img, x, 930, 760, 130, lt, 60)
        pill(img, s, x, 930, 60, NAVY, WHITE, k)


def truth(img, lt, y, a, op, b, r, t, tr, col, first=False):
    """true && false = false, as big pills in a card."""
    k = 1 if first else pop(lt, t)
    if not slot(img, W / 2, y, 1720, 270, lt, k, 50): return
    panel(img, W / 2, y, 1720, 270, k, tint(col, .55), 50)
    if k < .9: return
    tf(img, a, 340, y, 82, 1); rect(img, 660, y, 210, 170, SKYBG, 34, 6); K.code(img, op, 660, y - 3, 110, NOTE); tf(img, b, 980, y, 82, 1)
    arrow(img, 1190, y, 1330, y, ease_out(seg(lt, tr - .3, tr)), INK, 16); tf(img, r, 1560, y, 94, pop(lt, tr), lt)


def rule(img, lt, s, t):
    k = pop(lt, t)
    if k < 1: ghost(img, W / 2, 955, 1000, 130, lt, 60)
    pill(img, s, W / 2, 955, 62, NAVY, WHITE, k)


def s_and(img, lt, dur):
    t1, t2, t3, t4 = at("and", "true", dur), at("and", "ទាំងពីរ", dur), at("and", "បើមាន", dur), at("and", "លទ្ធផលគឺ false", dur); heading(img, "AND  &&", 1, 84)
    truth(img, lt, 370, "true", "&&", "true", "true", 0, t1, SKY, True); truth(img, lt, 690, "true", "&&", "false", "false", t3, t4, SKY); rule(img, lt, "Both must be true", t2)


def s_or(img, lt, dur):
    t1, t2, t3, t4 = at("or", "true", dur), at("or", "យ៉ាងហោច", dur), at("or", "មួយជា", dur), at("or", "ជា true", dur); heading(img, "OR  ||", 1, 84)
    truth(img, lt, 370, "true", "||", "false", "true", 0, t1, GOLD, True); truth(img, lt, 690, "false", "||", "false", "false", t3, t4 + .4, GOLD); rule(img, lt, "At least one is true", t2)


def s_andex(img, lt, dur):
    ta, tb, t1, t2, t3 = (at("andex", w, dur) for w in ("អាយុចាប់ពី", "ហើយត្រូវមាន", "បើអ្នកមានអាយុ", "និងមានអត្ត", "true")); heading(img, "Can You Enter the Event?", 1)
    ed(img, W / 2, 330, 1720, 300, ["let age = 20;", "let hasID = true;"], 68, 100, hot=1 if lt > t2 else 0 if lt > t1 else None, title="event.js")
    for x, n, t, tok, c in ((375, "18 or Older", ta, t1, SKY), (925, "ID Card", tb, t2, GOLD)):
        k = pop(lt, t)
        if not slot(img, x, 665, 510, 310, lt, k): continue
        panel(img, x, 665, 510, 310, k, tint(c, .5), 44)
        if k < .9: continue
        if x < 900: rect(img, x, 625, 260, 160, WHITE, 34, 6); K.code(img, "20", x, 623, 110, NAVY)
        else: put(img, id_card(), x, 622, .68)
        txt(img, n, x, 765, 54, INK); put(img, badge("ok", 50), x + 215, 540, pop(lt, tok + .3))
    panel(img, 1500, 665, 560, 310, 1, tint(MINT, .55 if lt > t3 else .85), 44); put(img, person("happy", ORANGE), 1385, 665 + 149 - 240 * .56, .56); txt(img, "Come In", 1625, 665, 56, INK, pop(lt, t3 + .3))
    check(img, lt, W / 2, 945, 1720, "age >= 18 && hasID", "true", t1, t3, SKY, 96, 200)


def s_orex(img, lt, dur):
    t1, t2, t3 = at("orex", "មិនមែន", dur), at("orex", "ប៉ុន្តែ", dur), at("orex", "ដូច្នេះ", dur); heading(img, "Is Today a Day Off?", 1)
    for x, n, v, s, t, c in ((490, "Weekend", "false", "let isWeekend = false;", t1, SKY), (1430, "Holiday", "true", "let isHoliday = true;", t2, PINK)):
        panel(img, x, 480, 860, 580, 1, tint(c, .6), 50); code(img, s, x, 285, 800, 130, 54); put(img, C.calendar(c), x - 200, 545, .82); txt(img, n, x + 190, 465, 76, INK); tf(img, v, x + 190, 620, 72, pop(lt, t), lt)
    check(img, lt, W / 2, 910, 1720, "isWeekend || isHoliday", "true", t2 + .5, t3 + .3, GOLD, 82)


def s_not(img, lt, dur):
    t0, t1, t2 = at("not", "សញ្ញាឧទាន", dur), at("not", "ពី true", dur), at("not", "ពី false", dur); heading(img, "NOT  !", 1, 84)
    opc(img, 370, 600, 560, 780, "!", "Flip It", ORANGE, 1, int(360 * B.squash(lt, t0, .5, .2)[1]), 84)
    for y, a, b, t in ((400, "true", "false", t1), (800, "false", "true", t2)):
        k = pop(lt, t)
        if not slot(img, 1290, y, 1160, 360, lt, k, 50): continue
        panel(img, 1290, y, 1160, 360, k, tint(MINT if b == "true" else RED, .65), 50)
        if k < .9: continue
        on = ease_io(seg(lt, t + .5, t + .9)); code(img, "!" + a, 1000, y, 490, 200, 112); switch(img, 1385, y, on if b == "true" else 1 - on, .75); tf(img, b, 1680, y, 76, pop(lt, t + .8), lt)


def s_notex(img, lt, dur):
    t1, t2, t3 = at("notex", "false", dur), at("notex", "សញ្ញាឧទាន", dur), at("notex", "true", dur); heading(img, "Has the User Logged In?", 1)
    panel(img, 440, 590, 720, 780, 1, tint(SKY, .5), 50); put(img, person("happy", ORANGE), 440, 640 - 240 * .8 + 70, .8); rect(img, 440, 735, 640, 90, tint(SKY, .5), 0, 0); rect(img, 440, 696, 640, 6, INK, 0, 0)
    switch(img, 440, 790, 0, .8); txt(img, "Not Logged In", 440, 905, 60, INK)
    ed(img, 1340, 380, 980, 360, ["let isLoggedIn = false;"], 58, 100, hot=0 if lt > t1 and lt < t2 else None)
    k = pop(lt, t2)
    if slot(img, 1340, 780, 980, 400, lt, k, 50): panel(img, 1340, 780, 980, 400, k, tint(MINT, .5), 50)
    if k > .9: code(img, "!isLoggedIn", 1340, 685, 860, 160, 104); arrow(img, 1100, 880, 1210, 880, ease_out(seg(lt, t3 - .3, t3)), INK, 14); tf(img, "true", 1410, 880, 76, pop(lt, t3), lt)


def s_game(img, lt, dur):
    t1, t2, t3 = at("game", "អ្នកលេង", dur), at("game", "ដប់ពិន្ទុ", dur), at("game", "ពិន្ទុសរុប", dur); heading(img, "Real-Life Example: Game", 1); g = stage(img, 480, 590, 760, 780); u = seg(lt, t2, t2 + .7)
    put(img, C.T.V.coin(), 640, g - 330, 1.1 * (1 - seg(lt, t2 + .3, t2 + .45)) + .001) if lt < t2 + .44 else None
    put(img, hero(int(lt * 8) % 4 if u in (0, 1) else 1), 640 if lt > t2 else 480 + 160 * ease_io(seg(lt, t1, t2)), g - 105 - 190 * math.sin(math.pi * u), 1.25)
    q = seg(lt, t2 + .35, t2 + 1.4)
    if 0 < q < 1: txt(img, "+10", 640, g - 400 - 50 * q, 80, PINK, min(1, q * 8, 5 * (1 - q)))
    panel(img, 480, 285, 460, 120, 1, YEL, 36); txt(img, f"Score: {95 if lt > t3 else 85}", 480, 285, 66, INK, B.squash(lt, t3, .4, .15)[1])
    ed(img, 1390, 400, 940, 400, ["let playerScore = 85;", ("playerScore += 10;", ty(lt, t2, .7))], 58, 130, hot=1 if lt > t2 else 0, title="game.js"); O.value(img, lt, 1390, 850, "playerScore", ["85", "95"], [t3], 1.0, MINT)


def s_gamecheck(img, lt, dur):
    t2, v = at("gamecheck", "តើស្មើ", dur), VO["gamecheck"]["vo"]; assert v.count("true") == 1; heading(img, "Check the Score", 1)
    for x, n, val, c in ((490, "playerScore", 95, MINT), (1430, "highScore", 100, GOLD)):
        panel(img, x, 345, 860, 310, 1, tint(c, .5), 46); K.code(img, n, x - 140, 265, 62, INK); K.code(img, str(val), x + 300, 265, 100, NAVY); rect(img, x, 400, 740, 80, WHITE, 38, 6); f = 716 * val / 100 * ease_out(seg(lt, 0, .8))
        if f > 60: rect(img, x - 358 + f / 2, 400, f, 56, c, 28, 0)
    check(img, lt, W / 2, 655, 1720, "playerScore >= 90", "true", .1, at("gamecheck", "true", dur), SKY, 92); check(img, lt, W / 2, 925, 1720, "playerScore === highScore", "false", t2, at("gamecheck", "false", dur), SKY, 70)


def s_gameplay(img, lt, dur):
    t1, t2, t3, t4 = (at("gameplay", w, dur) for w in ("មិនទាន់ចប់", "នៅសល់", "true", "អាចលេង")); heading(img, "Can We Keep Playing?", 1)
    g = stage(img, 480, 460, 760, 560); go = lt > t4; hop = 70 * abs(math.sin((lt - t4) * 4)) if go else 0; put(img, hero(int(lt * 8) % 4 if go else 1), 480, g - 86 - hop, 1.0)
    for i in range(3): put(img, heart(), 370 + i * 110, 265 - 26 * math.sin(math.pi * seg(lt, t2 + i * .12, t2 + i * .12 + .4)), .9)
    k = pop(lt, t4); pill(img, "Keep Playing", 480, 686, 42, MINT, INK, k)
    ed(img, 1390, 460, 940, 560, ["let isGameOver = false;", "let livesLeft = 3;"], 58, 170, hot=1 if lt > t2 else 0 if lt > t1 else None, title="game.js")
    check(img, lt, W / 2, 900, 1720, "!isGameOver && livesLeft > 0", "true", t2 + .5, t3, LILAC, 66)


def s_recap(img, lt, dur):
    heading(img, "What We Learned Today", 1); t = lambda w: at("recap", w, dur) - .1  # noqa: E731
    rows(img, lt, ((t("សញ្ញាប្រៀបធៀប"), "Compare", SKY), (t("យើងគួរប្រើ"), "Value + Type", MINT), (t("ហើយ សញ្ញា"), "Logic", LILAC)), ("> < >= <=", "===  !==", "&&  ||  !"))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        t1, t2 = at("outro", "សម្រេចចិត្ត", dur), at("outro", "តាមលក្ខខណ្ឌ", dur); pill(img, "NEXT LESSON", W / 2, 115, 50, NAVY); txt(img, "Conditional Statements", W / 2, 260, 112, NAVY)
        panel(img, W / 2, 465, 760, 180, 1, SKYBG, 40); C.ccs(img, "score >= 50", W / 2, 465, 100)
        for x, v, s, tt, c in ((490, "true", "if", t1, MINT), (1430, "false", "else", t2, RED)):
            d = -1 if x < 900 else 1; arrow(img, W / 2 + d * 200, 575, x - d * 120, 665, ease_out(seg(lt, tt - .3, tt + .1)), INK, 16); k = pop(lt, tt)
            if not slot(img, x, 850, 760, 340, lt, k): continue
            panel(img, x, 850, 760, 340, k, tint(c, .55), 50)
            if k > .9: tf(img, v, x - 185, 850, 74, 1); rect(img, x + 175, 850, 330, 200, SKYBG, 34, 6); K.code(img, s, x + 175, 847, 100, NOTE)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {n: globals()["s_" + n] for n in VO}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"compare": SKY, "assign": ORANGE, "logic": LILAC, "game": MINT, "recap": NAVY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"review": ["សញ្ញាសម្រាប់", "វិធីសរសេរ", "ការភ្ជាប់"], "today": ["ប្រៀបធៀប", "ផ្សំ"], "compare": ["ស្មើគ្នា", "ធំជាង", "តូចជាង"], "bool": ["true", "false"], "bigger": ["true", "false"],
        "orequal": ["true", "false"], "age": ["true", "false"], "assign": ["ដាក់តម្លៃ", "វាមិនមែន"], "loose": ["បម្លែង", "true"], "strict": ["ទាំងតម្លៃ", "និងប្រភេទទិន្នន័យ", "false"],
        "prefer": ["ស្មើបីដង"], "notequal": ["សញ្ញាឧទាន", "សញ្ញាស្មើពីរដង", "true"], "logic": ["ផ្សំ", "បញ្ច្រាស", "គឺ និង", "ឬ មិន", "មិន។"], "and": ["true", "ទាំងពីរ", "លទ្ធផលគឺ false"],
        "andex": ["អាយុចាប់ពី", "ហើយត្រូវមាន", "true"], "or": ["true", "យ៉ាងហោច"], "orex": ["មិនមែន", "ប៉ុន្តែ", "ដូច្នេះ"], "not": ["ពី true", "ពី false"], "notex": ["សញ្ញាឧទាន", "true"],
        "game": ["ដប់ពិន្ទុ", "ពិន្ទុសរុប"], "gamecheck": ["true", "false"], "gameplay": ["នៅសល់", "true", "អាចលេង"], "recap": ["សញ្ញាប្រៀបធៀប", "យើងគួរប្រើ", "ហើយ សញ្ញា"], "outro": ["សម្រេចចិត្ត", "តាមលក្ខខណ្ឌ"]}


def clicks(scene, dur): return []
