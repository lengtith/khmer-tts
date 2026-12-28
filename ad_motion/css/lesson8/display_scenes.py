"""CSS Display & Visibility (CSS lesson 08, Seksaa Tech): motion style 1 `clean`, same look as lesson 9 (helpers reused). 16:9 only.
One function per script line, s00..s36; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Web pages are drawn in CSS px x a scale, so 100px on screen is 100px in the code.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9)]
import css_scenes as C  # noqa: E402
import integration_scenes as L2  # noqa: E402
import background_scenes as L4  # noqa: E402
import position_scenes as L9  # noqa: E402
from position_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, PINK, PURPLE, RED, HOT, INKY, COL, NOTE, FULL, LEFT,  # noqa: E402,F401
                             PAGE, E, background, brand_corner, come, mono, txt, write, pair, shape, card, ring, union, finish, person, tag_pill,
                             mix, end_card, track, face, web, tile, ghost, bx, btn, fr, dim, title, say, info, size_of, sheet)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.6, "02": 0.6, "04": 0.8, "06": 0.4, "07": 0.6, "08": 0.8, "09": 0.8, "10": 0.6, "12": 0.4, "13": 0.8, "14": 0.6, "15": 0.8, "16": 0.6,
         "17": 0.6, "18": 0.8, "19": 0.6, "21": 0.8, "22": 0.6, "25": 0.6, "26": 0.8, "27": 0.6, "28": 0.6, "30": 0.8, "31": 0.8, "33": 0.8,
         "34": 0.8, "35": 0.8, "36": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
A, B = (60, 250, 1040, 830), (1100, 250, 1860, 830)          # editor, browser (466 x 322 CSS px at scale 1.6)
CG, CR = (0, 128, 0), (255, 0, 0)                            # CSS green and red
BLACK = (0, 0, 0)
HEADS = ["display: block", "display: inline", "display: inline-block", "display: none", "visibility"]


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def head(img, i, k=1, more=""):
    title(img, f"{i + 1}. {HEADS[i]}" + (f" {more}" if more else ""), k)


# ---------------------------------------------------------------- elements on the page (CSS px)
TS, LH, X0, Y0 = 26, 34, 14, 10                               # text size, line height, page margin
PW = 466 - 2 * X0                                             # width of the parent


def tw(s, ts=TS):
    return face("sans", 100, 600).getlength(s) * ts / 100


def inline(names, w=None, h=LH, gap=7):
    """Boxes on one line, as wide as their text (or w x h: inline-block)."""
    out, x = [], X0
    for s in names:
        ww = w or tw(s) + 2
        out.append((x, Y0, ww, h))
        x += ww + gap
    return out


def block(names, w=PW, h=LH, bd=0):
    """Every box on its own line, no space between them (as in the browser)."""
    return [(X0, Y0 + i * (h + 2 * bd), w + 2 * bd, h + 2 * bd) for i in range(len(names))]


def between(a, b, p):
    return [tuple(round(u + (v - u) * p, 2) for u, v in zip(q, r)) for q, r in zip(a, b)]


def draw(rects, names, fill=None, tc=BLACK, bd=0.0):
    """Elements with the text at the top left, like real HTML."""
    out = []
    for (x, y, w, h), s in zip(rects, names):
        if fill or bd:
            out.append(E(x, y, w, h, tuple(int(v) for v in fill) if fill else PAGE, bd=bd, bdc=BLACK))
        out.append(E(x + bd + 1, y + bd, tw(s), LH, None, text=s, ts=TS, tc=tc))
    return out


SPANS, DIVS = ["Span 1", "Span 2", "Span 3"], ["Div 1", "Div 2", "Div 3"]


def browser(img, k, els, sc=1.6, box=B):
    return web(img, box, k, sc, els, PAGE)


def color(k, c):
    """Page colour -> c, as the background appears."""
    return mix(PAGE, c, k) if k > 0 else None


def html(img, k, rows, size=56, box=A):
    return L2.ed(img, box, k, "index.html", rows, size)


def el(tag, s, a=1, attr=None, ind=""):
    """<tag attr>s</tag> as editor parts."""
    mid = [(f" {attr[0]}=", GOLD, a), (f'"{attr[1]}"', GREEN, a)] if attr else []
    return [(f"{ind}<{tag}", SKY, a), *mid, (">", SKY, a), (s, WHITE, a), (f"</{tag}>", SKY, a)]


def typing(img, lt, dur, n, rules, cues, size=54):
    """CSS typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]; parts that no cue
    names are there from the start, "+p00" opens a part without a ring. Returns the cue times."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            if p[0] != "s":                                  # selectors are there from the start
                a.setdefault(p.strip("=+"), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = sheet(img, come(lt, 0.0, 0.4), rules, a, size, A)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split() if p[0] != "+"]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - off), 6, 4)
    say(img, lt, [(t, big, small, col) for (_, _, _, col, big, small), t in zip(cues, ts)])
    return ts


def two(img, lt, k, items):
    """Two panels: items = [(code line, page elements, time, colour)] -> [to_px of each page]. Page = 320 x 160 CSS px."""
    return L9.two(img, lt, k, items)


# ---------------------------------------------------------------- small pictures of the values
VALUES = ["block", "inline", "inline-block", "none", "visible", "hidden", "collapse"]
DESC = ["A new line for each", "All on one line", "One line + a size", "No box, no space", "Shows the element", "Hides, keeps the space", "Removes a table row"]
DATA = [("Row 1", "HTML"), ("Row 2", "CSS"), ("Row 3", "JavaScript")]


def table(x, y, w, h=34, p=0.0, hl=0.0, ts=15):
    """Table with three rows; p 0..1 = the second row collapses. hl = colour of the second row."""
    out, yy = [], y
    for i, row in enumerate(DATA):
        hh = h * (1 - p) if i == 1 else h
        if hh > 4:                                           # thinner than its own two borders cannot be drawn
            f = tuple(int(v) for v in mix((226, 237, 255) if i % 2 == 0 else WHITE, GOLD, hl if i == 1 else 0))
            for j, s in enumerate(row):
                cw = w * (0.42 if j == 0 else 0.58)
                out.append(E(x + (0 if j == 0 else w * 0.42), round(yy, 2), cw, round(hh, 2), f, bd=1, bdc=(120, 136, 170), text=s if hh > ts * 1.3 else "", ts=ts, tc=NAVY))
        yy += hh
    return out


def mini(img, j, box, k, p=1.0, sc=2.4):
    """Light panel showing VALUES[j]; p 0..1 plays it."""
    p = 1.0 if j < 2 else round(float(p), 3)                  # block / inline: never the opposite picture
    w, h = (box[2] - box[0]) / sc, (box[3] - box[1]) / sc
    m, g = w * 0.08, w * 0.04
    q = (w - 2 * m - 2 * g) / 3
    line = [(m + i * (q + g), h * 0.38, q, h * 0.24) for i in range(3)]
    if j == 0:
        r = between(line, [(m, h * (0.13 + 0.26 * i), w - 2 * m, h * 0.21) for i in range(3)], p)
    elif j == 1:
        r = between([(m, h * (0.13 + 0.26 * i), w - 2 * m, h * 0.21) for i in range(3)], line, p)
    elif j == 2:
        r = between(line, [(m + i * (q + g), h / 2 - q / 2, q, q) for i in range(3)], p)
    else:
        r = [(m + i * (q + g), h / 2 - q / 2, q, q) for i in range(3)]
    if j == 6:
        e = table(w * 0.1, h * 0.14, w * 0.8, h * 0.24, p, 1 - p if p > 0 else 0, h * 0.11)
    else:
        e = [E(*q_, COL[i], rad=(3,) * 4) for i, q_ in enumerate(r)]
        if j in (3, 5):
            x, y, ww, hh = r[1]
            e[1] = E(x, y, ww, hh, tuple(int(v) for v in mix(GOLD, PAGE, p)), rad=(3,) * 4)
            if j == 3:
                x3 = r[2][0] - (q + g) * max(0.0, p * 2 - 1)
                e = [e[0], e[1], E(round(x3, 2), *r[2][1:], COL[2], rad=(3,) * 4)] if p < 1 else [e[0], E(round(x3, 2), *r[2][1:], COL[2], rad=(3,) * 4)]
            elif p > 0.9:
                e[1] = ghost(x, y, ww, hh)
    tile(img, box, k, sc, e)


def cards(img, lt, which, ts, end, k0=0.3):
    """Three cards; each is lit and played when it is named."""
    for i, (j, t) in enumerate(zip(which, ts)):
        x, on = 90 + i * 590, 1.0 if t <= lt < (list(ts) + [end])[i + 1] else 0.0
        k = max(k0 * come(lt, 0.0, 0.4), come(lt, t))
        card(img, (x, 260, x + 560, 830), k, GOLD if on else WHITE, glow=on)
        mini(img, j, (x + 30, 290, x + 530, 610), k, come(lt, t + 0.4, 1.2))
        prop = "display: " if j < 4 else "visibility: "
        write(img, (x + 280, 678), prop + VALUES[j], mono(38), GOLD_HI, k)
        txt(img, (x + 280, 762), DESC[j], 42, WHITE, k, weight="Medium")


STAGE = (360, 420, 1560, 820)                                # 480 x 160 CSS px at scale 2.5


def concept(img, lt, n, i, dur, cue, a, b, labels, big, small, kh=None):
    """A new value: the big code line, and three boxes that change from a to b."""
    head(img, i, come(lt, 0.0, 0.4))
    t = at(n, cue, dur)
    C.code(img, 960, 315, [("display", GOLD), (": ", SOFT), (VALUES[i], GREEN), (";", SOFT)], 96, come(lt, 0.2), glow=0.4)
    p = come(lt, t + 0.4, 1.1)
    tile(img, STAGE, come(lt, 0.1), 2.5, [E(*q, COL[j], rad=(4,) * 4, text=s, ts=18, tc=NAVY) for j, (q, s) in enumerate(zip(between(a, b, p), labels))])
    say(img, lt, [(t, big, small, GOLD_HI)])


ROWS3 = [(24, 14 + i * 46, 432, 40) for i in range(3)]
LINE3 = [(24 + i * 148, 60, 136, 40) for i in range(3)]


# ================================================================ 00-03 review
def s00(img, lt, dur):
    """Everything is on screen from frame 0; then elements hide and come back."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៨ · Lesson 08", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Display & Visibility", 92, WHITE)
    txt(img, (S.W / 2, 296), "Show, hide and arrange HTML Elements", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    td, th, te = at(n, "Display", dur), at(n, "លាក់", dur), at(n, "Web Page", dur)
    box = (660, 375, 1800, 880)
    w, _ = size_of(box, 2.5)
    off = come(lt, th, 0.7) * (1 - come(lt, te, 0.7))
    els = [E(0, 0, w, 28, WHITE, sh=(0, 2, 7, (40, 60, 110, 0.2))), E(14, 8, 80, 12, None, text="My Website", ts=11, wt=700)]
    for i in range(3):
        c = COL[i] if i != 1 else tuple(int(v) for v in mix(GOLD, PAGE, off))
        els.append(E(20 + i * 143, 44, 128, 62, c, rad=(5,) * 4, text=("Block", "Element", "Inline")[i] if i != 1 or off < 0.4 else "", ts=16, tc=NAVY))
    if off > 0.6:
        els.append(ghost(163, 44, 128, 62))
    els += [E(20, 122, 300, 7, (190, 198, 216), rad=(3,) * 4), E(20, 138, 230, 7, (190, 198, 216), rad=(3,) * 4), btn(20, 148, 76, 20, "Start", ts=11)]
    to = web(img, box, 1, 2.5, els, PAGE)
    fr(img, to, (163, 44, 128, 62), HOT, come(lt, td), 6)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "Quick Review", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Block Element", "Inline Element")]
    for i, (s, tags, d, t, col) in enumerate((("Block Element", "<div>  <h1>  <p>", "a new line for each one", ts[0], SKY), ("Inline Element", "<span>  <a>  <b>", "side by side on one line", ts[1], GOLD))):
        x, on = 80 + i * 890, 1.0 if (i == 0 and ts[0] <= lt < ts[1]) or (i == 1 and lt >= ts[1]) else 0.0
        k = max(0.4 * come(lt, 0.0, 0.4), come(lt, t))
        card(img, (x, 255, x + 870, 900), k, col, glow=on)
        mini(img, i, (x + 135, 290, x + 735, 610), k, come(lt, t + 0.2, 1.0))
        txt(img, (x + 435, 680), s, 60, col, k)
        write(img, (x + 435, 765), tags, mono(42), WHITE, k)
        txt(img, (x + 435, 840), d, 40, SOFT, k, weight="Medium")
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "Block Element", come(lt, 0.0, 0.4))
    tn, tw_, tp = at(n, "បន្ទាត់ថ្មី", dur), at(n, "ពង្រីក", dur), at(n, "Parent Element", dur)
    g = come(lt, tw_, 1.0)
    w = round(200 + 326 * g, 2)
    to = web(img, FULL, come(lt, 0.1), 2.5, [L9.parent(30, 10, 546, 172), *[E(40, 24 + i * 54, w, 46, COL[i], rad=(4,) * 4, text=f"div {i + 1}", ts=20, tc=NAVY) for i in range(2)]], PAGE)
    for i in range(2):
        fr(img, to, (40, 24 + i * 54, w, 46), HOT, come(lt, tn + i * 0.5) * (1 - come(lt, tw_, 0.3)), 4)
    dim(img, to(40, 156), to(566, 156), come(lt, tw_ + 0.6), "full width", -1, 40)
    fr(img, to, (30, 10, 546, 172), HOT, come(lt, tp), 4)
    say(img, lt, [(tn, "New Line", "ចាប់ផ្តើមនៅបន្ទាត់ថ្មី", SKY), (tw_, "Full Width", "one whole row", GOLD_HI), (tp, "Parent Element", "as wide as its parent", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Inline Element", come(lt, 0.0, 0.4))
    tn, tt, tl = at(n, "មិនចាប់ផ្តើម", dur), at(n, "អត្ថបទ", dur), at(n, "បន្ទាត់តែមួយ", dur)
    els, x, marks = [], 40, []
    for s, c in (("Learn", None), ("span 1", SKY), ("and", None), ("span 2", GOLD), ("with", None), ("span 3", GREEN)):
        w = tw(s, 28) + (10 if c else 0)
        els.append(E(x, 76, w, 40, c, rad=(4,) * 4, text=s, ts=28, tc=NAVY if c else INK))
        if c:
            marks.append((x, 76, w, 40))
        x += w + 11
    to = web(img, FULL, come(lt, 0.1), 2.5, els, PAGE)
    for i, m in enumerate(marks):
        fr(img, to, m, HOT, come(lt, tn + i * 0.35) * (1 - come(lt, tt, 0.3)), 5)
    fr(img, to, (32, 66, x - 35, 60), HOT, come(lt, tl), 6)
    say(img, lt, [(tn, "No New Line", "span stays in the line", SKY), (tt, "With text or other elements", "side by side", GOLD_HI), (tl, "One Line", "នៅក្នុងបន្ទាត់តែមួយ", GREEN)])
    finish(img)


# ================================================================ 1 display: block
def s04(img, lt, dur):
    concept(img, lt, "04", 0, dur, "Display Block", LINE3, ROWS3, ("1", "2", "3"), "Display Block", "each element on a new line")
    finish(img)


def s05(img, lt, dur):
    n = "05"
    head(img, 0)
    tb, tc, ts, tr, tl = (at(n, p, dur) for p in ("បម្លែង Element", "Simple Code", "Span Element", "លទ្ធផល", "បន្ទាត់តែមួយ"))
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [el("span", s) for s in SPANS])
    for i in range(3):
        ring(img, union(b[i]), SKY, come(lt, ts + i * 0.25) * (1 - come(lt, tr, 0.3)), 4, 4)
    r = inline(SPANS)
    to = browser(img, k, draw(r, SPANS) if lt >= tr else [])
    fr(img, to, (r[0][0] - 2, Y0, r[2][0] + r[2][2] - r[0][0] + 4, LH), HOT, come(lt, tl), 6)
    say(img, lt, [(tb, "Change to Block", "display: block;", GOLD_HI), (tc, "Simple Code", "index.html", SOFT), (ts, "3 Span Elements", "<span>", SKY), (tr, "Result", "all on one line", GREEN)])
    finish(img)


BGG, BGR = ("background-color", "green"), ("background-color", "red")
SIZE = [("width", "150px"), ("height", "100px")]


def s06(img, lt, dur):
    n = "06"
    head(img, 0)
    t = at(n, "ពណ៌បៃតង", dur)
    browser(img, come(lt, 0.0, 0.4), draw(inline(SPANS), SPANS, color(come(lt, t + 0.2), CG), BLACK if lt < t + 0.4 else WHITE))
    typing(img, lt, dur, n, [("span", [BGG])], [("Background Color", 0, "p00", GOLD, "Property", "background-color"), ("ពណ៌បៃតង", 0, "v00", GREEN, "Value", "green")])
    finish(img)


def no_effect(img, lt, t, rects, to):
    """The boxes stay as big as their text."""
    for r in rects:
        fr(img, to, r, HOT, come(lt, t), 4)
    C.H.mark(img, 1170, 760, False, come(lt, t), 34)
    write(img, (1225, 760), "150px x 100px", mono(38), (190, 40, 50), come(lt, t), "lm")


def s07(img, lt, dur):
    n = "07"
    head(img, 0, 1, "(before)")
    r = inline(SPANS)
    to = browser(img, come(lt, 0.0, 0.4), draw(r, SPANS, CG, WHITE))
    ts = typing(img, lt, dur, n, [("span", [BGG] + SIZE)],
                [("Span", 0, "s0", SKY, "Inline Element", "span"), ("វីត", 0, "p01 v01", GOLD, "Width", "150px"), ("ហៃ", 0, "p02 v02", GOLD, "Height", "100px"),
                 ("ដំណើរការ", 0, "p01 v01 p02 v02", PINK, "No effect", "an inline element ignores width and height")])
    no_effect(img, lt, ts[3], r, to)
    finish(img)


def s08(img, lt, dur):
    n = "08"
    head(img, 0)
    tb, tn, tw_, th = at(n, "Block វិញ", dur), at(n, "នីមួយៗ", dur), at(n, "វីត", dur), at(n, "ហៃ", dur)
    r = between(inline(SPANS), block(SPANS, 150, 100), come(lt, tb + 0.4, 1.2))
    to = browser(img, come(lt, 0.0, 0.4), draw(r, SPANS, CG, WHITE))
    for i in range(3):
        fr(img, to, r[i], HOT, come(lt, tn + i * 0.4) * (1 - come(lt, tn + 0.4 + i * 0.4, 0.3)), 0)
    dim(img, to(X0 + 175, Y0), to(X0 + 175, Y0 + 100), come(lt, th), "100px", 1, 40)
    dim(img, to(X0 + 3, Y0 + 152), to(X0 + 147, Y0 + 152), come(lt, tw_), "150px", 1, 40, WHITE)
    typing(img, lt, dur, n, [("span", [BGG] + SIZE + [("display", "block")])],
           [("Display", 0, "p03", GOLD, "Property", "display"), ("Block វិញ", 0, "v03", GREEN, "Value", "block"), ("នីមួយៗ", 0, "s0", SKY, "New Line", "for each span"),
            ("វីត", 0, "=p01 =v01", GOLD_HI, "Width works", "150px"), ("ហៃ", 0, "=p02 =v02", GOLD_HI, "Height works", "100px")])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    head(img, 0)
    t = at(n, "Border", dur)
    k = come(lt, t + 0.4)
    browser(img, come(lt, 0.0, 0.4), draw(between(block(SPANS, 150, 100), block(SPANS, 150, 100, 1), k), SPANS, CG, WHITE, round(1.4 * k, 2)))
    typing(img, lt, dur, n, [("span", [BGG] + SIZE + [("display", "block"), ("border", "1px solid black")])],
           [("Border", 0, "p04 v04", GOLD, "Border", "now each box is easy to see"), ("នេះគឺជា", 0, "=p03 =v03", GREEN, "Display Block", "new line + width + height")], 50)
    finish(img)


# ================================================================ 2 display: inline
def s10(img, lt, dur):
    concept(img, lt, "10", 1, dur, "បម្លែង Block", ROWS3, LINE3, ("1", "2", "3"), "Block to Inline", "all elements on one line")
    finish(img)


def s11(img, lt, dur):
    n = "11"
    head(img, 1)
    td, tl, tb = at(n, "Div Element", dur), at(n, "បន្ទាត់ដាច់", dur), at(n, "Block Element", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [el("div", s, come(lt, td + i * 0.3)) for i, s in enumerate(DIVS)])
    r = block(DIVS)
    to = browser(img, k, [e for i in range(3) if lt >= td + 0.3 + i * 0.3 for e in draw(r[i:i + 1], DIVS[i:i + 1])])
    for i in range(3):
        on = come(lt, tl + i * 0.4)
        ring(img, union(b[i]), SKY, on, 4, 4)
        fr(img, to, r[i], HOT, on, -1)
    say(img, lt, [(td, "3 Div Elements", "<div>", SKY), (tl, "Separate Lines", "one row for each div", GOLD_HI), (tb, "Block Element", "div is a block element", GREEN)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    head(img, 1)
    t = at(n, "ពណ៌ក្រហម", dur)
    browser(img, come(lt, 0.0, 0.4), draw(block(DIVS), DIVS, color(come(lt, t + 0.2), CR), BLACK if lt < t + 0.4 else WHITE))
    typing(img, lt, dur, n, [("div", [BGR])], [("Background Color", 0, "p00", GOLD, "Property", "background-color"), ("ពណ៌ក្រហម", 0, "v00", GREEN, "Value", "red")])
    finish(img)


def s13(img, lt, dur):
    n = "13"
    head(img, 1)
    t = at(n, "Display Inline", dur)
    r = between(block(DIVS), inline(DIVS), come(lt, t + 0.6, 1.2))
    to = browser(img, come(lt, 0.0, 0.4), draw(r, DIVS, CR, WHITE))
    typing(img, lt, dur, n, [("div", [BGR, ("display", "inline")])],
           [("Div Element", 0, "s0", SKY, "3 Div Elements", "now on separate lines"), ("បន្ទាត់តែមួយ", 0, "s0", SKY, "One Line?", "we want them side by side"), ("Display Inline", 0, "p01 v01", GREEN, "Display Inline", "all on one line")])
    fr(img, to, (r[0][0], Y0, r[2][0] + r[2][2] - X0, LH), HOT, come(lt, t + 1.9), 6)
    finish(img)


def s14(img, lt, dur):
    n = "14"
    head(img, 1)
    r = inline(DIVS)
    to = browser(img, come(lt, 0.0, 0.4), draw(r, DIVS, CR, WHITE))
    ts = typing(img, lt, dur, n, [("div", [BGR, ("display", "inline")] + SIZE)],
                [("Inline Element", 0, "=p01 =v01", SKY, "Inline Element", "display: inline;"), ("វីត", 0, "p02 v02", GOLD, "Width", "150px"), ("ហៃ", 0, "p03 v03", GOLD, "Height", "100px"),
                 ("មិនអាច", 0, "p02 v02 p03 v03", PINK, "No effect", "inline ignores width and height")])
    no_effect(img, lt, ts[3], r, to)
    finish(img)


# ================================================================ 3 display: inline-block
def s15(img, lt, dur):
    n = "15"
    head(img, 2, come(lt, 0.0, 0.4))
    t0, ti, tb = at(n, "Inline Block", dur), at(n, "Inline និង", dur), at(n, "Block។", dur)
    m = come(lt, tb + 0.6, 0.9)
    for i, (s, d, t, col, x) in enumerate((("inline", "on one line", ti, SKY, 420), ("block", "has width and height", tb, GOLD, 1500))):
        k = max(0.35 * come(lt, 0.1), come(lt, t))
        card(img, (x - 340, 270, x + 340, 720), k, col, glow=1.0 if lt >= t else 0.0)
        mini(img, 1 if i == 0 else 0, (x - 240, 300, x + 240, 540), k, come(lt, t + 0.1, 0.8))
        write(img, (x, 600), s, mono(56), col, k)
        txt(img, (x, 670), d, 38, WHITE, k, weight="Medium")
    txt(img, (960, 495), "+", 130, WHITE, come(lt, tb))
    C.H.arrow(img, (960, 600), (960, 770), m, GREEN, 9)
    C.code(img, 960, 850, [("display", GOLD), (": ", SOFT), ("inline-block", GREEN), (";", SOFT)], 84, max(0.35 * come(lt, t0), m), glow=0.4 * m)
    txt(img, (960, 950), "On one line, with width and height", 46, GOLD_HI, m)
    finish(img)


def pg_inline(names, sq=False, sc=1.0):
    """Three red divs for the 320 x 160 panels."""
    out, x = [], 22
    for s in names:
        w, h = (84, 84) if sq else (tw(s, 20) + 2, 26)
        out += [E(x, 38 if sq else 62, w, h, CR), E(x + 1, 38 if sq else 62, tw(s, 20), 26, None, text=s, ts=20, tc=WHITE)]
        x += w + 7
    return out


def s16(img, lt, dur):
    n = "16"
    head(img, 2, 1)
    ti, tx, tl, ts, tb = (at(n, p, dur) for p in ("Display Inline", "មិនអាចកំណត់", "បន្ទាត់តែមួយ", "អាចកំណត់ទំហំ", "Display Inline Block"))
    a, b = two(img, lt, come(lt, 0.0, 0.4), [("display: inline", pg_inline(DIVS), ti, PINK), ("display: inline-block", pg_inline(DIVS, True), tl, GREEN)])
    C.H.mark(img, 165, 730, False, come(lt, tx))
    write(img, (215, 730), "width, height", mono(38), (190, 40, 50), come(lt, tx), "lm")
    C.H.mark(img, 1055, 730, True, come(lt, ts))
    write(img, (1105, 730), "width, height", mono(38), (20, 120, 70), come(lt, ts), "lm")
    fr(img, b, (22, 38, 266, 84), HOT, come(lt, tl + 0.3) * (1 - come(lt, ts, 0.3)), 6)
    dim(img, b(22, 28), b(106, 28), come(lt, ts), "", 1)
    say(img, lt, [(ti, "Display Inline", "one line", SKY), (tx, "No Width, No Height", "the size does not change", PINK), (tl, "One Line", "and also...", SKY), (ts, "With a Size", "width and height work", GREEN), (tb, "Display Inline Block", "both together", GOLD_HI)])
    finish(img)


def s17(img, lt, dur):
    n = "17"
    head(img, 2)
    tb, tw_, th = at(n, "Inline Block", dur), at(n, "វីត", dur), at(n, "ហៃ", dur)
    p, q = come(lt, tw_ + 0.4, 0.8), come(lt, th + 0.4, 0.8)
    a, b = inline(DIVS), inline(DIVS, 100, 100)
    r = [(x0 + (x1 - x0) * p, y, w0 + (w1 - w0) * p, h0 + (h1 - h0) * q) for (x0, y, w0, h0), (x1, _, w1, h1) in zip(a, b)]
    to = browser(img, come(lt, 0.0, 0.4), draw([tuple(round(v, 2) for v in z) for z in r], DIVS, CR, WHITE))
    dim(img, to(X0, 128), to(X0 + 100, 128), come(lt, tw_ + 1.0), "100px", 1, 36)
    dim(img, to(X0 + 330, Y0), to(X0 + 330, Y0 + 100), come(lt, th + 1.0), "100px", 1, 36)
    typing(img, lt, dur, n, [("div", [BGR, ("display", "inline-block"), ("width", "100px"), ("height", "100px")])],
           [("Display", 0, "p01", GOLD, "Property", "display"), ("Inline Block", 0, "v01", GREEN, "Value", "inline-block"), ("វីត", 0, "p02 v02", GOLD_HI, "Width", "100px"), ("ហៃ", 0, "p03 v03", GOLD_HI, "Height", "100px")])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    head(img, 2, 1, "(result)")
    tl, tw_, th = at(n, "បន្ទាត់តែមួយ", dur), at(n, "វីត", dur), at(n, "ហៃ", dur)
    r = [(140 + i * 108, 30, 100, 100) for i in range(3)]
    to = web(img, FULL, 1, 2.5, [e for i, q in enumerate(r) for e in (E(*q, CR), E(q[0] + 2, q[1], tw(DIVS[i]), LH, None, text=DIVS[i], ts=TS, tc=WHITE))], PAGE)
    fr(img, to, (140, 30, 316, 100), HOT, come(lt, tl) * (1 - come(lt, tw_, 0.3)), 9)
    dim(img, to(140, 144), to(240, 144), come(lt, tw_), "width: 100px", 1, 40)
    dim(img, to(472, 30), to(472, 130), come(lt, th), "100px", 1, 40)
    say(img, lt, [(tl, "On One Line", "like inline", SKY), (tw_, "Width and Height", "like block", GOLD_HI)])
    finish(img)


# ================================================================ 4 display: none
def s19(img, lt, dur):
    n = "19"
    head(img, 3, come(lt, 0.0, 0.4))
    t = at(n, "លាក់ Element", dur)
    C.code(img, 960, 315, [("display", GOLD), (": ", SOFT), ("none", GREEN), (";", SOFT)], 96, come(lt, 0.2), glow=0.4)
    off = come(lt, t + 0.5, 0.9)
    e = [] if off >= 1 else [E(140, 40, 200, 80, tuple(int(v) for v in mix(CR, PAGE, off)), text="Div Element" if off < 0.5 else "", ts=24, tc=WHITE)]
    tile(img, STAGE, come(lt, 0.1), 2.5, e)
    say(img, lt, [(t, "Hide an Element", "លាក់ចេញពី Web Page", GOLD_HI)])
    finish(img)


def lesson(p, sc=1.0, x=X0, y=12):
    """A red div and the heading under it. p 0..1 = the div is gone and the heading moves up."""
    f, up = min(1.0, p * 2), max(0.0, p * 2 - 1)
    w, h = 200 * sc, 90 * sc
    e = [] if f >= 1 else [E(x, y, w, h, tuple(int(v) for v in mix(CR, PAGE, f)), text="Div Element" if f < 0.5 else "", ts=26 * sc, tc=WHITE)]
    return e + [E(x, round(y + (h + 16 * sc) * (1 - up), 2), tw("CSS Lesson", 44 * sc), 56 * sc, None, text="CSS Lesson", ts=44 * sc, tc=INK, wt=700)]


def s20(img, lt, dur):
    n = "20"
    head(img, 3)
    th, tc, tr = at(n, "Heading", dur), at(n, "CSS Lesson", dur), at(n, "លទ្ធផល", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [el("div", "Div Element"), el("h1", "CSS Lesson", come(lt, th))], 54)
    e = lesson(0)
    to = browser(img, k, e if lt >= th + 0.3 else e[:1])
    ring(img, union(b[1]), GOLD, come(lt, th + 0.3) * (1 - come(lt, tr, 0.3)), 6, 4)
    fr(img, to, e[1][:4], HOT, come(lt, tc), 5)
    say(img, lt, [(th, "Add a Heading", "<h1>", SKY), (tc, "CSS Lesson", "text of the heading", GOLD_HI), (tr, "Result", "both elements are visible", GREEN)])
    finish(img)


def s21(img, lt, dur):
    n = "21"
    head(img, 3)
    t = at(n, "None", dur)
    browser(img, come(lt, 0.0, 0.4), lesson(come(lt, t + 0.4, 1.4)))
    typing(img, lt, dur, n, [("div", [BGR, ("display", "none")])],
           [("Div Element", 0, "s0", SKY, "Selector", "div"), ("Display", 0, "p01", GOLD, "Property", "display"), ("None", 0, "v01", GREEN, "Value", "none")])
    finish(img)


def s22(img, lt, dur):
    n = "22"
    head(img, 3, 1, "(result)")
    tg, tp, tk = at(n, "បានបាត់", dur), at(n, "ទីតាំង", dur), at(n, "មិនត្រូវ", dur)
    a, b = two(img, lt, come(lt, 0.0, 0.4), [("Before", lesson(0, 0.9, 20, 14), 0.1, SKY), ("display: none", lesson(track(lt, [(0, 0), (tg, 0.5), (tp, 1)], 0.8), 0.9, 20, 14), tg - 0.4, GOLD)])
    fr(img, a, (20, 14, 180, 81), HOT, come(lt, tg) * (1 - come(lt, tk, 0.3)), 5)
    fr(img, b, (20, 14, tw("CSS Lesson", 39.6), 50), HOT, come(lt, tk + 0.3), 5)
    say(img, lt, [(tg, "The div is gone", "completely removed from the page", PINK), (tp, "No Space Kept", "the heading moves up", GOLD_HI)])
    finish(img)


# ================================================================ 5 visibility
def boxes3(p=1.0, w=128, h=90, x=30, y=52, gap=12, ts=22, hid=0.0):
    """Box 1-3 side by side; hid 0..1 = Box 2 is hidden, its place stays."""
    out = []
    for i in range(3):
        c = COL[i] if i != 1 else tuple(int(v) for v in mix(GOLD, PAGE, hid))
        out.append(E(x + i * (w + gap), y, w, h, c, rad=(4,) * 4, text=f"Box {i + 1}" if i != 1 or hid < 0.5 else "", ts=ts, tc=NAVY))
    return out


def s23(img, lt, dur):
    n = "23"
    head(img, 4, come(lt, 0.0, 0.4))
    tv, ts, th = at(n, "Visibility Property", dur), at(n, "ការបង្ហាញ", dur), at(n, "ការលាក់", dur)
    hid = come(lt, th, 0.7)
    e = boxes3(1, 160, 100, 50, 46, 12, 24, hid)
    to = web(img, FULL, come(lt, 0.1), 2.5, e, PAGE)
    for i in range(3):
        fr(img, to, e[i][:4], HOT, come(lt, ts + i * 0.15) * (1 - come(lt, th - 0.2, 0.3)), 5)
    fr(img, to, e[1][:4], RED, hid, 5)
    say(img, lt, [(tv, "Property", "visibility", GOLD), (ts, "Show", "visibility: visible;", GREEN), (th, "Hide", "visibility: hidden;", PINK)])
    finish(img)


SM = dict(w=132, h=100, x=14, y=14, gap=8, ts=26)             # Box 1-3 in the small browser


def s24(img, lt, dur):
    n = "24"
    head(img, 4)
    td, tc, t1, t2, t3, ts, tr = (at(n, p, dur) for p in ("Div Element", "Class", "Box One", "Box Two", "Box Three", "Style", "លទ្ធផល"))
    k, a = come(lt, 0.0, 0.4), [come(lt, t) for t in (t1, t2, t3)]
    rows = []
    for i in range(3):
        d = come(lt, td + i * 0.25)
        rows.append([("<div", SKY, d), (" class=", GOLD, come(lt, tc)), (f'"box{i + 1}"', GREEN, a[i]), (">", SKY, d), (f"Box {i + 1}", WHITE, d), ("</div>", SKY, d)])
    b = html(img, k, rows, 56)
    for i, t in enumerate((t1, t2, t3)):
        ring(img, b[i][2], GREEN, a[i] * (1 - come(lt, (t2, t3, ts)[i], 0.3)), 5, 4)
    names = ["Box 1", "Box 2", "Box 3"]
    p = come(lt, ts + 0.2, 1.2)
    if p <= 0:
        els = draw(block(names), names) if lt > td + 0.4 else []
    else:
        z = boxes3(**SM)
        els = [e._replace(x=q[0], y=q[1], w=q[2], h=q[3], fill=tuple(int(v) for v in mix(PAGE, COL[i], p)), rad=(4 * p,) * 4)
               for i, (e, q) in enumerate(zip(z, between([(X0, Y0 + i * LH, tw(names[i]) + 2, LH) for i in range(3)], [e[:4] for e in z], p)))]
    browser(img, k, els)
    say(img, lt, [(td, "3 Div Elements", "<div>", SKY), (tc, "Class", "a name for each box", GOLD), (t1, "Class Names", "box1, box2, box3", GREEN), (ts, "Add Some Style", "color, width, height", GOLD_HI), (tr, "Result", "3 boxes side by side", SKY)])
    finish(img)


def s25(img, lt, dur):
    n = "25"
    title(img, "visibility: visible", come(lt, 0.0, 0.4))
    t2 = at(n, "Box Two", dur)
    e = boxes3(**SM)
    to = browser(img, come(lt, 0.0, 0.4), e)
    typing(img, lt, dur, n, [(".box2", [("visibility", "visible")])],
           [("Visibility Visible", 0, "s0", SKY, "Normal View", "បង្ហាញធម្មតា"), ("Visibility ទៅជា", 0, "p00", GOLD, "Property", "visibility"), ("Visible នៅលើ", 0, "v00", GREEN, "Value", "visible"), ("Box Two", 0, "s0", SKY, "Box 2", "we can see it")])
    fr(img, to, e[1][:4], HOT, come(lt, t2), 5)
    finish(img)


def s26(img, lt, dur):
    n = "26"
    title(img, "visibility: hidden", come(lt, 0.0, 0.4))
    t2, t = at(n, "Box Two", dur), at(n, "Hidden", dur)
    e = boxes3(**SM, hid=come(lt, t + 0.4, 0.9))
    to = browser(img, come(lt, 0.0, 0.4), e)
    typing(img, lt, dur, n, [(".box2", [("visibility", "hidden")])],
           [("Box Two", 0, "s0", SKY, "Selector", ".box2"), ("Visibility", 0, "p00", GOLD, "Property", "visibility"), ("Hidden", 0, "v00", GREEN, "Value", "hidden")])
    fr(img, to, e[1][:4], HOT, come(lt, t2) * (1 - come(lt, t + 0.4, 0.5)), 5)
    finish(img)


def s27(img, lt, dur):
    n = "27"
    title(img, "hidden keeps the space", come(lt, 0.0, 0.4))
    th, tk, ts = at(n, "លាក់តែ", dur), at(n, "ប៉ុន្តែ", dur), at(n, "ចន្លោះ", dur)
    e = boxes3(1, 160, 90, 50, 30, 12, 24, 1.0)
    x, y, w, h = e[1][:4]
    if lt >= tk:
        e[1] = ghost(x, y, w, h, "Box 2 is still here", 13, RED)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, e, PAGE)
    fr(img, to, (x, y, w, h), HOT, come(lt, th) * (1 - come(lt, tk, 0.3)), 5)
    dim(img, to(x, 138), to(x + w, 138), come(lt, ts), "space", 1, 44, RED)
    say(img, lt, [(th, "Only the view is hidden", "visibility: hidden;", GOLD_HI), (tk, "The Space Stays", "នៅតែរក្សាទុកចន្លោះ", PINK)])
    finish(img)


# ---------------------------------------------------------------- collapse
def s28(img, lt, dur):
    n = "28"
    title(img, "visibility: collapse", come(lt, 0.0, 0.4))
    tt, tr, tc, tn = at(n, "Table Element", dur), at(n, "Table Row", dur), at(n, "Table Column", dur), at(n, "ដោយមិនទុក", dur)
    T = (140, 26, 330, 46)
    p = come(lt, tn + 0.2, 1.0)
    to = web(img, FULL, come(lt, 0.1), 2.5, table(*T, p, come(lt, tr), 20), PAGE)
    fr(img, to, (T[0], T[1], T[2], T[3] * 3), HOT, come(lt, tt) * (1 - come(lt, tr, 0.3)), 6)
    fr(img, to, (T[0], T[1] + T[3], T[2], T[3]), HOT, come(lt, tr) * (1 - come(lt, tc, 0.3)), 2)
    fr(img, to, (T[0] + T[2] * 0.42, T[1], T[2] * 0.58, T[3] * 3), HOT, come(lt, tc) * (1 - come(lt, tn, 0.3)), 4)
    say(img, lt, [(tt, "For Tables", "<table>", SKY), (tr, "Table Row", "<tr>", GOLD_HI), (tc, "Table Column", "<col>", GOLD_HI), (tn, "No Empty Space", "not like hidden", GREEN)])
    finish(img)


WA, WB = (60, 250, 1200, 830), (1240, 250, 1860, 830)         # wide editor for the table, small browser (307 x 257 at scale 2)
TB = (14, 16, 278, 48)


def s29(img, lt, dur):
    n = "29"
    title(img, "visibility: collapse", 1)
    tt, t3, th, tc = at(n, "Table", dur), at(n, "ចំនួនបីជួរដេក", dur), at(n, "លាក់ជួរដេក", dur), at(n, "បន្ថែម Class", dur)
    k, a = come(lt, 0.0, 0.4), come(lt, tc)
    row = lambda i, at_: [("  <tr", SKY, 1), *at_, (">", SKY, 1), *[p for s in DATA[i] for p in (("<td>", SKY, 1), (s, WHITE, 1), ("</td>", SKY, 1))], ("</tr>", SKY, 1)]
    r2 = row(1, [])
    full = "".join(q[0] for q in row(1, [(' class="hide-row"', GREEN, 1)]))
    size = C.H.code_size(full, 44, WA[2] - WA[0] - 80)        # same size before and after the class
    b = html(img, k, [[("<table>", SKY, 1)], row(0, []), r2, row(2, []), [("</table>", SKY, 1)]] if a <= 0 else
             [[("<table>", SKY, 1)], row(0, []), row(1, [(' class=', GOLD, a), ('"hide-row"', GREEN, a)]), row(2, []), [("</table>", SKY, 1)]], size, WA)
    to = web(img, WB, k, 2, table(*TB, 0, come(lt, th), 22), PAGE)
    for i in range(3):
        off = come(lt, t3 + (i + 1) * 0.35, 0.3) if i < 2 else come(lt, th, 0.3)
        fr(img, to, (TB[0], TB[1] + i * TB[3], TB[2], TB[3]), HOT, come(lt, t3 + i * 0.35) * (1 - off), 2)
    fr(img, to, (TB[0], TB[1] + TB[3], TB[2], TB[3]), HOT, come(lt, th), 3)
    if a > 0:
        ring(img, union(b[2][1:3]), GOLD, come(lt, tc + 0.3), 6, 4)
    say(img, lt, [(tt, "Table", "<table>", SKY), (t3, "3 Rows of Data", "<tr>", SKY), (th, "Hide One Row", "the second row", GOLD_HI), (tc, "Add a Class", 'class="hide-row"', GREEN)])
    finish(img)


def s30(img, lt, dur):
    n = "30"
    title(img, "visibility: collapse", 1)
    t = at(n, "Collapse", dur)
    p = come(lt, t + 0.4, 1.0)
    web(img, B, come(lt, 0.0, 0.4), 2, table(20, 20, 330, 56, p, 1 - p, 25), PAGE)
    typing(img, lt, dur, n, [(".hide-row", [("visibility", "collapse")])],
           [("Class", 0, "s0", SKY, "Class Selector", ".hide-row"), ("Visibility", 0, "p00", GOLD, "Property", "visibility"), ("Collapse", 0, "v00", GREEN, "Value", "collapse")])
    finish(img)


def s31(img, lt, dur):
    n = "31"
    title(img, "collapse (result)", 1)
    th, tm, tn = at(n, "ជួរដេកទីពីរ", dur), at(n, "នៅសល់", dur), at(n, "ដោយមិនទុក", dur)
    p = come(lt, th + 0.3, 1.1)
    T = (40, 12, 240, 44)
    a, b = two(img, lt, come(lt, 0.0, 0.4), [("Before", table(*T, 0, 1, 19), 0.1, SKY), ("visibility: collapse", table(*T, p, 1 - p, 19), 0.3, GOLD)])
    fr(img, a, (T[0], T[1] + T[3], T[2], T[3]), HOT, come(lt, th) * (1 - come(lt, tm, 0.3)), 3)
    fr(img, b, (T[0], T[1], T[2], T[3] * 2), HOT, come(lt, max(tm, th + 1.4)), 6)
    say(img, lt, [(th, "Row 2 is hidden", "the second row", PINK), (tm, "The rows move together", "Row 1 and Row 3", SKY), (tn, "No Empty Space", "the gap is closed", GREEN)])
    finish(img)


# ================================================================ summary
def s32(img, lt, dur):
    n = "32"
    title(img, "Summary", come(lt, 0.0, 0.4))
    t = at(n, "សង្ខេប", dur)
    for i, (s, vals, col) in enumerate((("display", VALUES[:4], GOLD), ("visibility", VALUES[4:], SKY))):
        x, k = 80 + i * 890, come(lt, 0.1 + i * 0.2)
        card(img, (x, 260, x + 870, 880), k, col, glow=k)
        write(img, (x + 435, 345), s, mono(76), col, k)
        for j, v in enumerate(vals):
            kk = come(lt, t + (i * 4 + j) * 0.22)
            tag_pill(img, x + 435, 460 + j * 105 + (30 if i else 0), v, 46, GREEN, kk)
    finish(img)


def s33(img, lt, dur):
    n = "33"
    title(img, "Summary: display", come(lt, 0.0, 0.4))
    cards(img, lt, (0, 1, 2), [at(n, p, dur) for p in ("Display Block", "Display Inline", "Display Inline Block")], dur)
    finish(img)


def s34(img, lt, dur):
    n = "34"
    title(img, "Summary: hide and show", come(lt, 0.0, 0.4))
    cards(img, lt, (3, 4, 5), [at(n, p, dur) for p in ("Display None", "Visibility Visible", "Visibility Hidden")], dur)
    finish(img)


def s35(img, lt, dur):
    n = "35"
    title(img, "Summary: collapse", come(lt, 0.0, 0.4))
    tc, tr, tn = at(n, "Visibility Collapse", dur), at(n, "Row", dur), at(n, "ដោយមិនទុក", dur)
    T = (140, 26, 330, 46)
    p = come(lt, tn + 0.1, 1.0)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, table(*T, p, come(lt, tr), 20), PAGE)
    fr(img, to, (T[0], T[1] + T[3], T[2], T[3]), HOT, come(lt, tr) * (1 - come(lt, tn, 0.3)), 2)
    say(img, lt, [(tc, "visibility: collapse;", "for tables", GOLD_HI), (tr, "Row or Column", "hides it", PINK), (tn, "No Empty Space", "the other rows move together", GREEN)])
    finish(img)


def site(p, w):
    """A small web site; p 0..1 = plain stacked elements -> a clean layout."""
    p = round(float(p), 3)
    r = between([(20, 78 + i * 38, 180, 32) for i in range(3)], [(20 + i * ((w - 64) / 3 + 12), 92, (w - 64) / 3, 86) for i in range(3)], p)
    els = [E(0, 0, w, 28, PURPLE, text="Home      Lessons      Contact", ts=13, tc=WHITE), E(20, 40, tw("Welcome", 28), 36, None, text="Welcome", ts=28, wt=700)]
    els += [E(*q, COL[i], rad=(6 * p,) * 4, text=("HTML", "CSS", "JavaScript")[i], ts=18, tc=NAVY) for i, q in enumerate(r)]
    return els + [btn(20, 194, 104, 28, "Start now", ts=14)]


def s36(img, lt, dur):
    n = "36"
    tl, tt, tb, te = at(n, "Layout", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Display & Visibility", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 890)
        web(img, box, k, 2.5, site(come(lt, tl, 1.4), size_of(box, 2.5)[0]), PAGE, "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
