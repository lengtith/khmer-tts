"""CSS Pseudo-Classes (CSS lesson 12, Seksaa Tech): motion style 1 `clean`, same look as lesson 11 (helpers reused). 16:9 only.
One function per script line, s00..s10; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
The page is drawn from the place of the mouse and the CSS rules that are already typed (demo), so the picture is what the code does.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11)]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from grid_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, FULL, PAGE, E, C,  # noqa: E402,F401
                         background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill, end_card,
                         web, tile, fr, title, say, size_of, A, B, html, el, tw)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.8, "02": 0.8, "03": 2.6, "04": 1.0, "05": 1.2, "06": 1.4, "07": 1.4, "08": 1.4, "09": 1.2, "10": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
ORANGE, BLUE, RED, YELLOW = (255, 165, 0), (0, 0, 255), (255, 0, 0), (255, 255, 0)      # the CSS colours of the code
BLACK, BTN, BTN_BD, LINK = (0, 0, 0), (239, 239, 239), (118, 118, 118), (0, 0, 238)      # what the browser uses without CSS


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- the mouse
def path(lt, start, *moves):
    """Tip of the mouse (CSS px). moves = [(time, (x, y))], each takes 0.7 s."""
    x, y = start
    for t, (a, b) in moves:
        p = come(lt, t, 0.7)
        x, y = x + (a - x) * p, y + (b - y) * p
    return float(x), float(y)


def over(tip, r):
    return r[0] <= tip[0] <= r[0] + r[2] and r[1] <= tip[1] <= r[1] + r[3]


ARROW = [(0, 0), (0, 17), (4, 13.2), (6.7, 19.3), (9.3, 18.2), (6.7, 12.2), (12.2, 12.2)]


def mouse(img, to, tip, k=1, down=False, hand=False, size=4.2):
    """Arrow, or the hand that a browser shows on a link. down = the button is pressed: rings around the tip."""
    if k <= 0:
        return
    x, y = to(*tip)
    if down:
        for r, w, c in ((34, 7, HOT), (54, 4, HOT)):
            L4.shape(img, k * (1 if r < 40 else 0.6), lambda d, r=r, w=w, c=c: d.ellipse((x - r, y - r, x + r, y + r), outline=tuple(c) + (255,), width=w))
        size *= 0.88
    dark, white = (10, 20, 36, 255), (255, 255, 255, 255)
    if not hand:
        pts = [(x + a * size, y + b * size) for a, b in ARROW]

        def draw(d):
            d.line(pts + pts[:2], fill=white, width=int(size * 2.6), joint="curve")
            d.polygon(pts, fill=dark)
        L4.shape(img, k, draw)
        return
    s = size * 0.95
    parts = [(-2, 0, 2, 13, 2), (2, 6, 5.6, 14, 1.8), (5.6, 7, 9.2, 15, 1.8), (9.2, 8, 12.6, 16, 1.7), (-2, 10, 12.6, 20, 4), (-6, 9, -1.5, 16, 2.2)]

    def draw_hand(d):
        for grow, c in ((s * 0.9, dark), (0, white)):
            for a, b, e, f, r in parts:
                d.rounded_rectangle((x + a * s - grow, y + b * s - grow, x + e * s + grow, y + f * s + grow), r * s, fill=c)
        for a in (2, 5.6, 9.2):
            d.line((x + a * s, y + 9 * s, x + a * s, y + 14 * s), fill=dark, width=max(2, int(s * 0.6)))
    L4.shape(img, k, draw_hand)


# ---------------------------------------------------------------- the page of the lesson: button, link, list (CSS px)
SC = 2.4                                                     # browser beside the code: 314 x 214 CSS px
R_BTN, R_LINK = (16, 16, 118, 42), (150, 22, tw("Link", 22), 30)
R_LI = [(56, 82 + i * 38, 240, 38) for i in range(3)]        # the bullets stand outside the <li> boxes, as in the browser
ON_BTN, ON_LINK = (104, 44), (174, 40)


def ON_LI(i):
    return (190, R_LI[i][1] + 20)


def button(r, tip, down, css, s="Button", ts=22):
    """<button> with the typed rules: css holds bh (button:hover background), bc (its text colour), ba (button:active)."""
    on = over(tip, r)
    f, t = (ORANGE if on and "bh" in css else BTN), (WHITE if on and "bc" in css else BLACK)
    if on and down and "ba" in css:
        f = BLUE
    return E(*r, f, rad=(5,) * 4, bd=1.4, bdc=BTN_BD, text=s, ts=ts, tc=t)


def demo(tip=(-9, -9), down=False, css=()):
    x, y, w, h = R_LINK
    c = RED if over(tip, R_LINK) and "ah" in css else LINK
    out = [button(R_BTN, tip, down, css), E(x, y, w, h, None, text="Link", ts=22, tc=c), E(x, y + 25, w, 1.8, c)]
    for i, r in enumerate(R_LI):
        if over(tip, r) and "lh" in css:
            out.append(E(*r, YELLOW))
        out += [E(38, r[1] + 16, 7, 7, BLACK, rad=(3.5,) * 4), E(r[0] + 2, r[1], tw(f"Item {i + 1}", 22), r[3], None, text=f"Item {i + 1}", ts=22, tc=BLACK)]
    return out


def small(img, lt, k, tip, down=False, css=()):
    """Browser beside the code with the mouse on it."""
    to = web(img, B, k, SC, demo(tip, down, css), PAGE)
    mouse(img, to, tip, k, down, over(tip, R_LINK))
    return to


# ---------------------------------------------------------------- code
HOVER = ("button:hover", [("background-color", "orange"), ("color", "white")])
ACTIVE = ("button:active", [("background-color", "blue")])


def sheet(img, k, rules, a=None, size=54):
    """style.css. rules = [(selector, [(property, value)])]; parts s0, p00, v00 (rule, line)."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    rows, names = [], []
    for r, (sel, decls) in enumerate(rules):
        rows.append([(sel, SKY, g(f"s{r}")), (" {", SOFT, g(f"s{r}"))]); names.append([f"s{r}", ""])
        for j, (p, v) in enumerate(decls):
            pn, vn = f"p{r}{j}", f"v{r}{j}"
            rows.append([("  " + p, GOLD, g(pn)), (":", SOFT, g(pn)), (" " + v, GREEN, g(vn)), (";", SOFT, g(vn))]); names.append([pn, "", vn, ""])
        rows.append([("}", SOFT, g(f"s{r}"))]); names.append([f"e{r}"])
    out = {}
    for row, nm in zip(L2.ed(img, A, k, "style.css", rows, size), names):
        out.update(zip(nm, row))
    return out


def typing(img, lt, dur, n, rules, cues, size=54):
    """CSS typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]; parts that no cue
    names are there from the start, "=p00" is only ringed. Returns the boxes of the parts."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = sheet(img, come(lt, 0.0, 0.4), rules, a, size)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split()]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - off), 6, 4)
    say(img, lt, [(t, big_, small_, col) for (_, _, _, col, big_, small_), t in zip(cues, ts)])
    return b


# ================================================================ 00-01 the idea, HTML
ALL = ("bh", "bc", "ba", "ah", "lh")


def site(tip, down, w):
    """A small web site with a menu, a button and a list. 225 CSS px high. Returns elements, places of the parts."""
    nav = [(w - 270 + i * 88, 4, 80, 26) for i in range(3)]
    go = (26, 134, 150, 44)
    li = [(w - 232, 82 + i * 36, 206, 32) for i in range(3)]
    out = [E(0, 0, w, 34, PURPLE), E(18, 4, 110, 26, None, text="My Website", ts=16, tc=WHITE, wt=700)]
    out += [E(*r, None, text=s, ts=15, tc=YELLOW if over(tip, r) else WHITE) for r, s in zip(nav, ("Home", "Lessons", "Contact"))]
    out += [E(26, 50, tw("Learn CSS", 34), 42, None, text="Learn CSS", ts=34, tc=(30, 38, 60), wt=700),
            E(26, 98, 196, 7, (190, 198, 216), rad=(3,) * 4), E(26, 112, 150, 7, (190, 198, 216), rad=(3,) * 4), button(go, tip, down, ALL, "Start now", 20)]
    out.append(E(w - 246, 46, 234, 150, WHITE, rad=(10,) * 4, bd=1.5, bdc=(205, 214, 232)))
    out.append(E(w - 230, 52, tw("Lessons", 17) + 2, 26, None, text="Lessons", ts=17, tc=(30, 38, 60), wt=700))
    for r, s in zip(li, ("HTML", "CSS", "JavaScript")):
        out.append(E(*r, YELLOW if over(tip, r) else (238, 243, 252), rad=(5,) * 4, text=s, ts=17, tc=(30, 38, 60)))
    return out, nav, go, li


def mid(r, x=0.62, y=0.6):
    return r[0] + r[2] * x, r[1] + r[3] * y


def s00(img, lt, dur):
    """Everything is on screen from frame 0; the mouse then goes over the list and the button, and clicks."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១២ · Lesson 12", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Pseudo-Classes", 92, WHITE)
    txt(img, (S.W / 2, 296), "Change the style when the state changes", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    w = size_of(box, 1.95)[0]
    _, nav, go, li = site((-9, -9), False, w)
    t, th, tc = at(n, "Style", dur), at(n, "Mouse", dur), at(n, "ចុចលើ", dur)
    tip = path(lt, (300, 170), (t - 1.2, mid(li[0], 0.8)), (t, mid(li[1], 0.8)), (t + 1.2, mid(li[2], 0.8)), (th - 0.2, mid(go, 0.78)))
    down = lt >= tc
    to = web(img, box, 1, 1.95, site(tip, down, w)[0], PAGE)
    mouse(img, to, tip, 1, down)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "HTML Code", 1)
    tb, ta, tl, tc = at(n, "Button", dur), at(n, "Anchor Tag", dur), at(n, "List", dur), at(n, "ភ្ជាប់", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [[("<link", SKY, 1), (" rel=", GOLD, 1), ('"stylesheet"', GREEN, 1)], [("      href=", GOLD, 1), ('"style.css"', GREEN, 1), (">", SKY, 1)],
                      el("button", "Button"), el("a", "Link", 1, ("href", "#")), [("<ul>", SKY, 1)], *[el("li", f"Item {i + 1}", 1, None, "  ") for i in range(3)], [("</ul>", SKY, 1)]], 48)
    on = [come(lt, t) * (1 - (come(lt, e - 0.1, 0.3) if e else 0)) for t, e in ((tb, ta), (ta, tl), (tl, tc), (tc, None))]
    ring(img, union(b[2]), GOLD, on[0], 5, 4)
    ring(img, union(b[3]), SKY, on[1], 5, 4)
    ring(img, union([q for row in b[4:] for q in row]), GREEN, on[2], 5, 4)
    ring(img, union(b[0] + b[1]), PINK, on[3], 5, 4)
    to = web(img, B, k, SC, demo(), PAGE)
    fr(img, to, R_BTN, HOT, on[0])
    fr(img, to, R_LINK, HOT, on[1])
    fr(img, to, (32, 82, 264, 114), HOT, on[2])
    say(img, lt, [(tb, "Button", "<button>", GOLD_HI), (ta, "Anchor Tag", "<a>", SKY), (tl, "List", "<ul> and <li>", GREEN), (tc, "Connected to CSS", "style.css", PINK)])
    finish(img)


# ================================================================ 02-03 :hover
def s02(img, lt, dur):
    n = "02"
    title(img, "1. :hover", come(lt, 0.0, 0.4))
    th, tc, tm = at(n, "Hover", dur), at(n, "Style", dur), at(n, "Mouse", dur)
    k = come(lt, 0.0, 0.4)
    r = (176, 30, 230, 80)
    tip = path(lt, (500, 150), (tm, (350, 84)))
    to = web(img, FULL, k, 2.6, [button(r, tip, False, ALL, ts=40)], PAGE)
    on = over(tip, r)
    write(img, to(291, 148), "button:hover" if on else "button", mono(58), INKY, k)
    fr(img, to, r, HOT, 1.0 if on else 0.0, 8)
    mouse(img, to, tip, k, size=5)
    say(img, lt, [(th, "Pseudo-Class", ":hover", GOLD_HI), (tc, "Change the Style", "only in this state", SKY), (tm, "Mouse over the Element", "ដាក់ Mouse នៅពីលើ Element", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "button:hover", 1)
    ts, to_, tw_ = at(n, "Button Hover", dur), at(n, "ពណ៌ទឹកក្រូច", dur), at(n, "ពណ៌ស។", dur)
    css = [c for c, t in (("bh", to_ + 0.5), ("bc", tw_ + 0.5)) if lt >= t]
    tip = path(lt, (250, 190), (ts, ON_BTN), (tw_ + 1.5, (250, 190)), (tw_ + 2.6, ON_BTN))
    small(img, lt, come(lt, 0.0, 0.4), tip, False, css)
    typing(img, lt, dur, n, [HOVER], [("Button Hover", 0, "s0", SKY, "Selector", "button:hover"), ("Background Color", 0, "p00", GOLD, "Property", "background-color"), ("ពណ៌ទឹកក្រូច", 0, "v00", GREEN, "Orange Background", "background-color: orange;"),
                                      ("Text Color", 0, "p01", GOLD, "Property", "color"), ("ពណ៌ស។", 0, "v01", GREEN, "White Text", "color: white;")])
    finish(img)


# ================================================================ 04-06 :active
def s04(img, lt, dur):
    """The same button in its three states."""
    n = "04"
    title(img, "2. :active", come(lt, 0.0, 0.4))
    ta, tc, tp = at(n, "Active", dur), at(n, "Style", dur), at(n, "កំពុងចុច", dur)
    k = come(lt, 0.0, 0.4)
    r, lab = (22, 42, 180, 66), ("button", "button:hover", "button:active")
    for i in range(3):
        x = 60 + i * 607
        hot = i == 2 and lt >= ta
        kk = k if i < 2 else max(0.45 * k, come(lt, ta))
        card(img, (x, 255, x + 586, 805), kk, GOLD if hot else WHITE, glow=1.0 if hot else 0.0)
        write(img, (x + 293, 318), lab[i], mono(46), GOLD_HI if i == 2 else SKY, kk)
        tip = ((112, 142), (160, 88), path(lt, (112, 142), (tc, (160, 88))))[i]
        down = i == 2 and lt >= tp
        tile(img, (x + 25, 375, x + 561, 775), kk, 2.4, [button(r, tip, down, ALL, ts=32)])
        mouse(img, lambda a, b, x=x: (x + 25 + a * 2.4, 375 + b * 2.4), tip, kk, down)
    say(img, lt, [(ta, "Pseudo-Class", ":active", GOLD_HI), (tc, "Change the Style", "only in this state", SKY), (tp, "While We Press", "កំពុងចុចលើ Element", GREEN)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "button:active", 1)
    tb, tp = at(n, "ពណ៌ខៀវ", dur), at(n, "ចុចលើ", dur)
    down = lt >= tp
    small(img, lt, come(lt, 0.0, 0.4), ON_BTN, down, ("bh", "bc") + (("ba",) if lt >= tb + 0.5 else ()))
    typing(img, lt, dur, n, [HOVER, ACTIVE], [("Button Active", 0, "s1", SKY, "Selector", "button:active"), ("Background Color", 0, "p10", GOLD, "Property", "background-color"), ("ពណ៌ខៀវ", 0, "v10", GREEN, "Blue Background", "background-color: blue;"),
                                              ("ចុចលើ", 0, "=s1", GOLD_HI, "Press the Button", "it turns blue")], 48)
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Order of the Rules", 1)
    ts, th, tn, tb, tw_ = (at(n, p, dur) for p in ("ឈប់ចុច", "Hover", "សូមចំណាំ", "នៅខាងក្រោម", "ត្រឹមត្រូវ"))
    k = come(lt, 0.0, 0.4)
    small(img, lt, k, ON_BTN, lt < ts + 0.3, ALL)
    b = sheet(img, k, [HOVER, ACTIVE], size=48)
    ring(img, b["s0"], GREEN, come(lt, th) * (1 - come(lt, tn, 0.3)), 6, 4)
    q = come(lt, tn + 0.2)
    for i, (s, c) in enumerate((("s0", SKY), ("s1", GOLD))):
        kk = q if i == 0 else come(lt, tb)
        ring(img, b[s], c, kk, 6, 4)
        write(img, (965, (b[s][1] + b[s][3]) / 2), str(i + 1), mono(64), c, kk)
    y0, y1 = b["s0"][3] + 26, b["s1"][1] - 26
    C.H.arrow(img, (965, y0), (965, y1), come(lt, tb), GOLD, 9)
    say(img, lt, [(ts, "Stop Pressing", ":active ends", SKY), (th, "Back to :hover", "the mouse is still over it", GREEN), (tn, "Order Matters", "1. :hover   2. :active", GOLD_HI), (tb, ":active below :hover", "Active នៅខាងក្រោម Hover", GOLD_HI), (tw_, "Works Correctly", "the later rule wins", GREEN)])
    finish(img)


# ================================================================ 07-08 link and list
def s07(img, lt, dur):
    n = "07"
    title(img, "a:hover", 1)
    te, tm, tr = at(n, "ឧទាហរណ៍", dur), at(n, "Mouse", dur), at(n, "ពណ៌ក្រហម", dur)
    tip = path(lt, (262, 66), (max(tm, te + 0.4), ON_LINK), (tr + 1.0, (262, 66)), (tr + 1.9, ON_LINK))
    small(img, lt, come(lt, 0.0, 0.4), tip, False, ("ah",) if lt >= te + 0.5 else ())
    typing(img, lt, dur, n, [("a:hover", [("color", "red")])], [("Hover", 0, "s0", SKY, "Selector", "a:hover"), ("A Tag", 0, "=s0", SKY, "A Tag", "<a>"), ("ឧទាហរណ៍", 0, "p00 v00", GREEN, "Red Text", "color: red;"),
                                                               ("Mouse", 0, "", GOLD_HI, "Mouse over the Link", "ដាក់ Mouse លើ Link"), ("ពណ៌ក្រហម", 0, "=v00", GREEN, "The Text Turns Red", "color: red;")], 62)
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "li:hover", 1)
    tl, tm, to_, ty = at(n, "List Item", dur), at(n, "Mouse", dur), at(n, "មានតែ", dur), at(n, "ពណ៌លឿង", dur)
    tip = path(lt, (280, 60), (tm, ON_LI(0)), (to_, ON_LI(1)), (ty, ON_LI(2)))
    small(img, lt, come(lt, 0.0, 0.4), tip, False, ("lh",) if lt >= tl + 0.5 else ())
    typing(img, lt, dur, n, [("li:hover", [("background-color", "yellow")])], [("Hover", 0, "s0", SKY, "Selector", "li:hover"), ("List Item", 0, "p00 v00", GOLD, "List Item", "<li>"), ("Mouse", 0, "", SKY, "Mouse over an Item", "ដាក់ Mouse លើ Item"),
                                                                             ("មានតែ", 0, "", GOLD_HI, "Only That Item", "the others stay the same"), ("Background Color", 0, "=p00 =v00", GREEN, "Yellow Background", "background-color: yellow;")])
    finish(img)


# ================================================================ 09-10 summary, end
def s09(img, lt, dur):
    n = "09"
    title(img, "Lesson Summary", 1)
    th, tm, ta, tp = at(n, "Hover", dur), at(n, "Mouse", dur), at(n, "Active", dur), at(n, "កំពុងចុច", dur)
    r, k = (75, 45, 190, 70), come(lt, 0.0, 0.4)
    for i, (s, t, t2, end) in enumerate(((":hover", th, tm, ta), (":active", ta, tp, dur + 9))):
        x = 80 + i * 890
        on = t <= lt < end
        kk = max(0.4 * k, come(lt, t))
        card(img, (x, 255, x + 870, 805), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 435, 312), s, mono(56), GOLD_HI, kk)
        tip = path(lt, (290, 145), ((t2 if i == 0 else t) - 0.1, (222, 92)))
        down = i == 1 and lt >= tp
        tile(img, (x + 35, 365, x + 835, 780), kk, 2.5, [button(r, tip, down, ALL, ts=34)])
        mouse(img, lambda a, b, x=x: (x + 35 + a * 2.5, 365 + b * 2.5), tip, kk, down)
    say(img, lt, [(th, ":hover", "the mouse is over the element", GOLD_HI), (ta, ":active", "while we press the element", GOLD_HI)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    tw_, tt, tb, te = at(n, "Website", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Pseudo-Classes", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 800)
        w = size_of(box, 2.2)[0]
        _, nav, go, li = site((-9, -9), False, w)
        tip = path(lt, mid(nav[1]), (tw_, mid(li[0], 0.8)), (tw_ + 0.8, mid(li[1], 0.8)), (tw_ + 1.6, mid(li[2], 0.8)), (tt, mid(go, 0.78)))
        down = tt + 1.2 <= lt < tt + 2.0
        to = web(img, box, k, 2.2, site(tip, down, w)[0], PAGE, "my-website.html")
        mouse(img, to, tip, k, down, over(tip, nav[1]))
        pair(img, 330, 940, "Interactive Website", "easy to use", 46, k * (1 - come(lt, tt - 0.3, 0.3)), GOLD_HI)
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
