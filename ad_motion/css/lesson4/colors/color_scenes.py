"""CSS Colors (CSS lesson 04, first part, Seksaa Tech): motion style 1 `clean`, same look as lessons 8-10. 16:9 only.
One function per script line, s00..s14; SCENES maps the scene names to them. Colour pictures reused from css/lesson4/background_scenes.py.
Screen text is English; only two or three small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
"""
import json, math, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parents[1] / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9)]
import background_scenes as L4  # noqa: E402
from position_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, E, C, PAGE, background, brand_corner, come, mono,  # noqa: E402,F401
                             txt, write, pair, shape, card, ring, union, finish, person, tag_pill, mix, end_card, web, size_of, title, say)
from integration_scenes import ed  # noqa: E402
from background_scenes import (A, B, RED_, GREEN_, BLUE_, PURPLE_, ORANGE_, P0, H0, css, frame, head, lights, mark, para, paste_alpha,  # noqa: E402
                               rgb, stage, val, window, font)

LEAD, PAD = C.LEAD, C.PAD
L4.L3 = types.SimpleNamespace(ed=ed)      # this editor keeps the places of hidden parts, so ";" never slides over the value
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.6, "02": 0.6, "03": 0.6, "04": 0.8, "05": 0.6, "06": 0.8, "07": 0.6, "08": 0.8, "09": 0.8, "10": 0.6, "11": 0.8, "12": 1.0, "13": 1.0, "14": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
LR, LG, LB = (255, 110, 110), (90, 235, 120), (110, 160, 255)     # red, green, blue that can be read on the dark background
CH = [("R", "Red", LR, RED_), ("G", "Green", LG, (0, 255, 0)), ("B", "Blue", LB, BLUE_)]


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def swatch(img, b, col, k, r=26):
    shape(img, k, lambda d: d.rounded_rectangle(b, r, fill=tuple(int(v) for v in col) + (255,), outline=WHITE + (255,), width=3))


# ---------------------------------------------------------------- code + page
def example(img, lt, dur, n, i, sel, value, cues, plain):
    """Code typed as the voice names it. cues = [(phrase, nth, part, colour, big label, small label)]."""
    head(img, i)
    ts = [at(n, p, dur, q) for p, q, *_ in cues]
    a = {part: come(lt, t, 0.6) for (_, _, part, *_), t in zip(cues, ts) if part != "sel"}
    b = css(img, A, come(lt, 0.0, 0.4), sel, [("color", val(value), False)], a, 84)
    for j, ((_, _, part, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        ring(img, b[part], col, come(lt, t + 0.3) * (1 - off), 7, 4)
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, plain)])
    say(img, lt, [(t, big, small, col) for (_, _, _, col, big, small), t in zip(cues, ts)])
    finish(img)


def result(img, lt, i, sel, plain, word, steps, size=84):
    """The value in the code changes and the page with it. steps = [(time, value, page colour, big label, label colour)]."""
    head(img, i)
    now = max([0] + [j for j, s in enumerate(steps) if lt >= s[0]])
    s = steps[now]
    b = css(img, A, 1, sel, [("color", val(s[1]), False)], {"v0": 1.0 if now == 0 else come(lt, s[0], 0.4)}, size)
    mark(img, b, "v0", GREEN, come(lt, s[0]))
    stage(img, B, 1, lt, [(0, plain)] + [(q[0], para(q[2], word)) for q in steps])
    frame(img, B, GOLD, come(lt, steps[0][0]) * (1 - come(lt, steps[0][0] + 1.8, 0.4)), 10, 5)
    say(img, lt, [(q[0], q[3], f"color: {q[1]};", q[4]) for q in steps])
    finish(img)


# ================================================================ 00-01
def site(p, w):
    """A web page; p(j) 0..1 = part j has its colour (grey before)."""
    g = lambda j, c, base=(206, 211, 221): tuple(int(v) for v in mix(base, c, p(j)))
    q = (w - 40 - 2 * 14) / 3
    e = [E(0, 0, w, 30, g(0, (92, 70, 214), (120, 126, 140)), text="My Website", ts=15, tc=WHITE, wt=700),
         E(20, 38, 140, 36, None, text="Welcome", ts=30, tc=g(1, (200, 0, 0), INK), wt=700),
         E(20, 74, 140, 20, None, text="Learn CSS with us", ts=15, tc=g(2, BLUE_, INK))]
    for j, (s, c) in enumerate((("HTML", (255, 136, 0)), ("CSS", (0, 140, 255)), ("JavaScript", (255, 205, 0)))):
        e.append(E(20 + j * (q + 14), 104, q, 66, g(3 + j, c), rad=(7,) * 4, text=s, ts=18, tc=NAVY))
    return e + [E(20, 182, 110, 28, g(6, GREEN_), rad=(14,) * 4, text="Start now", ts=14, tc=tuple(int(v) for v in mix(INK, WHITE, p(6))))]


def s00(img, lt, dur):
    """Everything is on screen from frame 0, in grey; then every part gets its colour."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៤ · Lesson 04", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Colors", 96, WHITE)
    txt(img, (S.W / 2, 296), "Make your website colorful", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    t, box = at(n, "CSS Colors", dur), (660, 375, 1800, 880)
    web(img, box, 1, 2.0, site(lambda j: round(float(come(lt, t + j * 0.35, 0.6)), 3), size_of(box, 2.0)[0]), PAGE)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What is CSS Color?", come(lt, 0.0, 0.4))
    th, t1, t2, t3 = at(n, "HTML", dur), at(n, "ពណ៌អក្សរ", dur), at(n, "ពណ៌ចំណងជើង", dur), at(n, "ពណ៌របស់", dur)
    pg = window(img, (620, 260, 1840, 830), come(lt, 0.1), "index.html")
    k, h = come(lt, 0.1), pg[3] - pg[1]
    k1, k2, k3 = (come(lt, t, 0.6) for t in (t1, t2, t3))
    x, ys = pg[0] + 80, [pg[1] + h * f for f in (0.2, 0.49, 0.79)]
    write(img, (x, ys[0]), "Heading", font(100), mix(INK, (200, 0, 0), k2), k, "lm")
    write(img, (x, ys[1]), "This is a paragraph.", font(58, "Medium"), mix(INK, BLUE_, k1), k, "lm")
    shape(img, k, lambda d: d.rounded_rectangle((x, ys[2] - 48, x + 300, ys[2] + 48), 48, fill=mix((205, 210, 220), GREEN_, k3) + (255,)))
    write(img, (x + 150, ys[2]), "Button", font(46), mix(INK, WHITE, k3), k)
    for s, c, kk, y in (("Heading", "color: #c80000;", k2, ys[0]), ("Text", "color: blue;", k1, ys[1]), ("Button", "green", k3, ys[2])):
        card(img, (80, y - 66, 560, y + 66), max(0.35 * k, kk), GOLD if kk > 0.5 else WHITE, glow=kk)
        txt(img, (320, y - 26), s + " Color" if s != "Button" else "Other Elements", 46, WHITE, max(0.35 * k, kk))
        write(img, (320, y + 36), c if s != "Button" else "button, box, line...", mono(32), GOLD_HI, kk)
    say(img, lt, [(th, "Color for HTML Elements", "ដាក់ពណ៌ទៅលើ HTML Elements", SKY)])
    finish(img)


# ================================================================ 1 colour names
def s02(img, lt, dur):
    n = "02"
    head(img, 0, come(lt, 0.0, 0.4))
    tm = at(n, "ពណ៌ផ្សេងៗ", dur)
    for j, (s, col) in enumerate((("red", RED_), ("blue", BLUE_), ("green", GREEN_))):
        on, x = come(lt, at(n, s, dur)), 120 + j * 590
        k = max(0.35 * come(lt, 0.1 + j * 0.1), on)
        card(img, (x, 260, x + 500, 690), k, col, glow=on)
        swatch(img, (x + 40, 300, x + 460, 530), col, k)
        C.code(img, x + 250, 612, [("color", GOLD), (": ", SOFT), (s, GREEN), (";", SOFT)], 48, k)
    for j, (s, col) in enumerate((("orange", ORANGE_), ("gold", (255, 215, 0)), ("pink", (255, 192, 203)), ("purple", PURPLE_), ("cyan", (0, 255, 255)))):
        k, cx = come(lt, tm + j * 0.15), 288 + j * 336
        swatch(img, (cx - 145, 750, cx + 145, 840), col, k, 45)
        write(img, (cx, 795), s, mono(42), WHITE if s == "purple" else NAVY, k)
    txt(img, (960, 915), "and many more color names", 46, SOFT, come(lt, tm + 0.6))
    finish(img)


def s03(img, lt, dur):
    example(img, lt, dur, "03", 0, "p", "green", [("p ដែល", 0, "sel", SKY, "Selector", "p = paragraph"), ("color", 0, "p0", GOLD, "Property", "color"), ("green", 0, "v0", GREEN, "Value", "green")], P0)


def s04(img, lt, dur):
    n = "04"
    t, t2 = at(n, "យើងនឹងឃើញ", dur), at(n, "ប្តូរទៅប្រើ", dur)
    result(img, lt, 0, "p", P0, "Paragraph", [(t, "green", GREEN_, "Result: Green", GREEN), (t2, "red", RED_, "Change to Red", LR), (t2 + 1.4, "blue", BLUE_, "Change to Blue", LB)])


# ================================================================ 2 HEX
def s05(img, lt, dur):
    n = "05"
    head(img, 1, come(lt, 0.0, 0.4))
    t0, t1, t2, t3 = at(n, "ហិចសា Color គឺ", dur), at(n, "លេខ", dur), at(n, "អក្សរ", dur), at(n, "សញ្ញា", dur)
    b = C.code(img, 960, 390, [("#", GOLD), ("0000", GREEN), ("ff", SKY)], 190, come(lt, 0.2), glow=0.5)
    ring(img, b[1], GREEN, come(lt, t1) * (1 - come(lt, t3 - 0.1, 0.3)), 4, 5)
    ring(img, b[2], SKY, come(lt, t2) * (1 - come(lt, t3 - 0.1, 0.3)), 4, 5)
    ring(img, b[0], GOLD, come(lt, t3), 4 + 3 * math.sin(lt * 4), 6)
    for j, (s, c) in enumerate((("#ff0000", (255, 0, 0)), ("#ff8800", (255, 136, 0)), ("#ffdd00", (255, 221, 0)), ("#00aa55", (0, 170, 85)), ("#0000ff", (0, 0, 255)), ("#8800cc", (136, 0, 204)))):
        kk, cx = max(0.35 * come(lt, 0.2), come(lt, t0 + j * 0.15)), 210 + j * 300
        swatch(img, (cx - 125, 580, cx + 125, 710), c, kk, 24)
        write(img, (cx, 760), s, mono(44), WHITE, kk)
    say(img, lt, [(t0, "HEX Color", "another way to write a color", SKY), (t1, "Numbers and Letters", "លេខ និងអក្សរ", GREEN), (t3, "Starts with #", "the hash sign", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    head(img, 1)
    t6, t1, t2, t3, tb = at(n, "ប្រាំមួយ", dur), at(n, "លេខពី", dur), at(n, "អក្សរ A", dur), at(n, "ឧទាហរណ៍", dur), at(n, "គឺជាកូដ", dur)
    write(img, (300, 390), "#", mono(150), GOLD, come(lt, 0.2))
    for j, s in enumerate("0000ff"):
        k, x, kv = come(lt, t6 + j * 0.1), 400 + j * 175, come(lt, t3 + j * 0.12)
        card(img, (x, 295, x + 155, 485), max(k, 0.25 * come(lt, 0.2)), (LR, LG, LB)[j // 2] if kv > 0 else GOLD, glow=k * 0.5)
        write(img, (x + 77, 390), s, mono(120), WHITE, kv)
        txt(img, (x + 77, 390), str(j + 1), 70, SOFT, k * (1 - come(lt, t3 - 0.3, 0.3)))
    for j, (_, s, c, _) in enumerate(CH):
        txt(img, (400 + 165 + j * 350, 540), s, 44, c, come(lt, t3 + 0.6 + j * 0.15), weight="Medium")
    for chars, t, x0, step, col in (("0123456789", t1, 105, 98, GREEN), ("ABCDEF", t2, 1180, 110, SKY)):
        for j, s in enumerate(chars):
            k, x = come(lt, t + j * 0.09), x0 + j * step
            shape(img, k, lambda d: d.rounded_rectangle((x, 620, x + step - 14, 730), 18, fill=(255, 255, 255, 26), outline=col + (255,), width=3))
            write(img, (x + (step - 14) / 2, 675), s, mono(58), col, k)
    swatch(img, (1500, 295, 1800, 485), BLUE_, come(lt, tb), 30)
    say(img, lt, [(t6, "6 Characters", "after the # sign", GOLD_HI), (t1, "Numbers 0 to 9", "0 1 2 3 4 5 6 7 8 9", GREEN), (t2, "Letters A to F", "A B C D E F", SKY), (t3, "Example", "#0000ff", GOLD_HI), (tb, "Blue", "#0000ff", LB)])
    finish(img)


def s07(img, lt, dur):
    example(img, lt, dur, "07", 1, "h1", "#ff0000", [("h1", 0, "sel", SKY, "Selector", "h1 = heading"), ("color", 0, "p0", GOLD, "Property", "color"), ("សញ្ញាទ្រង់ជ្រូក", 0, "v0", GREEN, "Value", "#ff0000 = red")], H0)


def s08(img, lt, dur):
    n = "08"
    t, t2 = at(n, "អក្សរ Heading", dur), at(n, "ហិចសា", dur)
    result(img, lt, 1, "h1", H0, "Heading", [(t, "#ff0000", (255, 0, 0), "Result: Red", LR), (t2, "#ff8800", (255, 136, 0), "Orange", GOLD_HI),
                                            (t2 + 1.5, "#00aa55", (0, 170, 85), "Green", GREEN), (t2 + 3.0, "#8800cc", (136, 0, 204), "Purple", (200, 140, 255))])


# ================================================================ 3 RGB
def s09(img, lt, dur):
    n = "09"
    head(img, 2, come(lt, 0.0, 0.4))
    ts, tk = [at(n, c[1], dur) for c in CH], [at(n, p, dur) for p in ("ពណ៌ក្រហម", "ពណ៌បៃតង", "ពណ៌ខៀវ")]
    paste_alpha(img, lights(*(4 + int(16 * come(lt, t)) for t in ts)), (180, 265), come(lt, 0.0, 0.4))
    for j, (a, en, c, _) in enumerate(CH):
        k, on, y = come(lt, ts[j]), come(lt, tk[j]) * (1 - (come(lt, tk[j + 1], 0.3) if j < 2 else 0)), 265 + j * 192
        card(img, (900, y, 1800, y + 170), max(k, 0.6 * come(lt, 0.1 + 0.1 * j)), c, glow=on)
        write(img, (1000, y + 85), a, mono(120), c, come(lt, 0.1 + 0.1 * j))
        write(img, (1130, y + 85), "=", mono(70), SOFT, k)
        txt(img, (1230, y + 85), en, 84, WHITE, k, "lm")
        swatch(img, (1590, y + 35, 1750, y + 135), CH[j][3], k, 22)
    say(img, lt, [(tk[0], "3 Lights Make Many Colors", "red + green + blue", GOLD_HI)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    head(img, 2)
    ts = [at(n, c[1], dur) for c in CH]
    t0, tz, tm = at(n, "តម្លៃនីមួយៗ", dur), at(n, "តម្លៃសូន្យ", dur), at(n, "ហើយតម្លៃ", dur)
    b = C.code(img, 960, 340, [("rgb(", SKY), ("red", LR), (", ", SOFT), ("green", LG), (", ", SOFT), ("blue", LB), (")", SKY)], 100, come(lt, 0.2), glow=0.4)
    f = 0.5 - 0.5 * math.cos(max(0, lt - t0) * 2.0)                    # sweep, then 0, then 255
    f = min(1.0, f * (1 - come(lt, tz, 0.6)) + come(lt, tm + 0.3, 1.2))
    for j, (_, en, c, col) in enumerate(CH):
        ring(img, b[1 + 2 * j], c, come(lt, ts[j]) * (1 - come(lt, t0 - 0.2, 0.3)), 2, 4)
        k, y = max(0.35 * come(lt, 0.1), come(lt, ts[j])), 510 + j * 120
        txt(img, (150, y), en, 50, c, k, "lm")
        shape(img, k, lambda d: (d.rounded_rectangle((420, y - 22, 1320, y + 22), 22, fill=(255, 255, 255, 30), outline=(150, 170, 200, 255), width=2),
                                 d.rounded_rectangle((420, y - 22, 464 + 856 * f, y + 22), 22, fill=c + (255,))))
        write(img, (1430, y), str(round(255 * f)), mono(58), WHITE, k)
        swatch(img, (1570, y - 46, 1770, y + 46), [q * f for q in col], k, 22)
    say(img, lt, [(ts[0], "3 Values", "red, green, blue", GOLD_HI), (t0, "From 0 to 255", "for each color", GOLD_HI), (tz, "0 = No Light", "មិនបញ្ចេញពណ៌", SOFT), (tm, "255 = Full Light", "the strongest color", GREEN)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    head(img, 2)
    tp, tc, tv, te = at(n, "p Selector", dur), at(n, "color", dur), at(n, "rgb(", dur), at(n, "ដូច្នេះ", dur)
    tr = [at(n, c + " មានតម្លៃ", dur) for c in ("Red", "Green", "Blue")]
    kv = come(lt, tv, 0.8)
    b = css(img, A, come(lt, 0.0, 0.4), "p", [("color", rgb(0, 0, 255), False)], dict(p0=come(lt, tc), **{q: kv for q in ("fn", "r", "c1", "g", "c2", "b", "fe")}), 57)
    mark(img, b, "sel", SKY, come(lt, tp + 0.3) * (1 - come(lt, tc, 0.3)))
    mark(img, b, "p0", GOLD, come(lt, tc + 0.3) * (1 - come(lt, tv, 0.3)))
    for j, q in enumerate("rgb"):
        mark(img, b, q, CH[j][2], come(lt, tr[j]) * (1 - come(lt, (tr + [te])[j + 1] - 0.1, 0.3)), 6)
    ring(img, union([b["fn"], b["fe"]]), GREEN, come(lt, te), 7, 4)
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, P0), (te + 0.4, para(BLUE_))])
    say(img, lt, [(tp, "Selector", "p", SKY), (tc, "Property", "color", GOLD), (tv, "Value", "rgb(0, 0, 255)", GREEN), (tr[0], "Red = 0", "no red", LR), (tr[1], "Green = 0", "no green", LG),
                  (tr[2], "Blue = 255", "full blue", LB), (te, "The Text is Blue", "rgb(0, 0, 255) = blue", SKY)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    t, t2 = at(n, "អក្សរ Paragraph", dur), at(n, "ផ្លាស់ប្តូរ", dur)
    q = [(t, BLUE_, "Result: Blue", LB), (t2, RED_, "Red", LR), (t2 + 1.4, GREEN_, "Green", GREEN), (t2 + 2.8, PURPLE_, "Purple", (200, 140, 255))]
    result(img, lt, 2, "p", P0, "Paragraph", [(a, "rgb({}, {}, {})".format(*c), c, s, col) for a, c, s, col in q], 57)


# ================================================================ 13-14
def s13(img, lt, dur):
    n = "13"
    title(img, "Summary", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Color Names", "ហិចសា Colors", "RGB Colors")]
    for j, (en, c) in enumerate((("Color Names", "red"), ("HEX Colors", "#ff0000"), ("RGB Colors", "rgb(255, 0, 0)"))):
        x, on = 90 + j * 590, 1.0 if ts[j] <= lt < (ts + [dur])[j + 1] else 0.0
        k = max(0.35 * come(lt, 0.1 + j * 0.1), come(lt, ts[j]))
        card(img, (x, 270, x + 560, 800), k, GOLD if on else WHITE, glow=on)
        swatch(img, (x + 40, 310, x + 520, 530), RED_, k)
        txt(img, (x + 280, 610), en, 60, WHITE, k)
        write(img, (x + 280, 710), c, mono(50), GREEN, k)
    say(img, lt, [(ts[2] + 0.9, "Three Ways, the Same Red", "choose the one you like", GOLD_HI)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    t0, tt, tb, te = at(n, "រចនា", dur), at(n, "សូមអរគុណ", dur), at(n, "នៅមេរៀនបន្ទាប់", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        kn = come(lt, tb) * out
        title(img, "CSS Colors", k * (1 - come(lt, tb - 0.3, 0.3)))
        title(img, "Next Lesson: CSS Backgrounds", kn)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 830)
        web(img, box, k, 2.4, site(lambda j: round(float(come(lt, t0 + j * 0.2, 0.6)), 3), size_of(box, 2.4)[0]), PAGE, "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, kn, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
