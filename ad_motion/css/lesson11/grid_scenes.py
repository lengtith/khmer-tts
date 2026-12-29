"""CSS Grid (CSS lesson 11, Seksaa Tech): motion style 1 `clean`, same look as lesson 10 (helpers reused). 16:9 only.
One function per script line, s00..s24; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Pages are drawn in CSS px x a scale and the boxes are placed by grid(), which follows the CSS rules, so the picture is what the code does.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10)]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
import display_scenes as L8  # noqa: E402
from flexbox_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, RED, HOT, INKY, FULL,  # noqa: E402,F401
                            PAGE, PFILL, E, C, background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill,
                            mix, end_card, web, tile, fr, dim, title, say, size_of, A, B, between, html, el, tw, arrow, at_parent)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.6, "02": 0.8, "03": 0.6, "04": 0.8, "05": 0.6, "06": 0.8, "07": 0.8, "08": 1.0, "09": 1.0, "10": 0.8, "11": 0.8, "12": 1.0,
         "13": 0.8, "14": 0.8, "15": 1.0, "16": 1.0, "17": 1.2, "18": 1.2, "19": 0.8, "20": 1.0, "21": 1.0, "22": 1.0, "23": 1.0, "24": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
COL6 = (SKY, GOLD, GREEN, (255, 160, 190), (190, 170, 255), (120, 220, 225))      # one colour per box


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- grid layout, as the browser does it
def frs(W, n=3, gap=0.0):
    """repeat(n, 1fr) in px."""
    return [(W - gap * (n - 1)) / n] * n


def autos(W, names, ts, n=3, pad=0.0):
    """auto columns: as wide as the content, the free space is shared equally (justify-content: normal)."""
    w = [max(tw(s, ts) for s in names[c::n]) + pad for c in range(n)]
    return [v + (W - sum(w)) / n for v in w]


def grid(cols, rh=52, gap=(0, 0), first=None, areas=None, n=6):
    """Boxes (x, y, w, h). cols = column widths, rh = row height, gap = (row, column).
    first = (columns, rows) that Box 1 spans from the corner; areas = [[box number]] = grid-template-areas."""
    put, taken = {}, set()
    if areas:
        for b in {v for r in areas for v in r}:
            cells = [(c, r) for r, row in enumerate(areas) for c, v in enumerate(row) if v == b]
            cs, rs = [c for c, _ in cells], [r for _, r in cells]
            put[b - 1] = (min(cs), min(rs), max(cs) - min(cs) + 1, max(rs) - min(rs) + 1)
            assert put[b - 1][2] * put[b - 1][3] == len(cells), "an area must be a rectangle"
    else:
        cur = 0
        for i in range(n):
            cs, rs = first if first and i == 0 else (1, 1)
            while True:
                c, r = cur % len(cols), cur // len(cols)
                cells = {(c + a, r + b) for a in range(cs) for b in range(rs)}
                if c + cs <= len(cols) and not cells & taken:
                    break
                cur += 1
            taken |= cells
            put[i] = (c, r, cs, rs)
    x = [sum(cols[:c]) + gap[1] * c for c in range(len(cols))]
    return [(round(x[c], 2), round(r * (rh + gap[0]), 2), round(sum(cols[c:c + a]) + gap[1] * (a - 1), 2), round(rh * b + gap[0] * (b - 1), 2))
            for c, r, a, b in (put[i] for i in range(n))]


def high(rects):
    """Height of the parent (height: auto)."""
    return round(max(y + h for _, y, _, h in rects), 2)


def stack(W, rh=52):
    return grid([W], rh)


def els(rects, W, x=0.0, y=0.0, H=None, names=None, ts=26):
    """Container + boxes as page elements."""
    out = [E(round(x, 2), round(y, 2), round(W, 2), H or high(rects), PFILL, rad=(4,) * 4, bd=2, bdc=SKY)]
    for i, (a, b, w, h) in enumerate(rects):
        out.append(E(round(x + a, 2), round(y + b, 2), w, h, COL6[i], rad=(4,) * 4, text=names[i] if names else f"Box {i + 1}", ts=ts, tc=NAVY))
    return out


W0, SC = 500, 1.4                                             # the parent in the browser beside the code (538 x 368 CSS px)


def small(img, k, rects, W=W0, x=18, y=14, **kw):
    """Browser beside the code. Returns to_px from the corner of the parent."""
    return at_parent(web(img, B, k, SC, els(rects, W, x, y, **kw), PAGE), x, y)


def big(img, k, rects, W=800, x=45, y=22, **kw):
    """One wide browser (890 x 285 CSS px)."""
    return at_parent(web(img, FULL, k, 1.7, els(rects, W, x, y, **kw), PAGE), x, y)


# ---------------------------------------------------------------- code
def sheet(img, k, rules, a=None, size=54):
    """style.css. rules = [(selector, [(property, value)])]; a value that is a list goes on its own lines under the property, each line
    a string or a tuple of pieces. Parts: s0, p00, v00 (rule, line) and the pieces v00a, v00b..."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    rows, names = [], []
    for r, (sel, decls) in enumerate(rules):
        rows.append([(sel, SKY, g(f"s{r}")), (" {", SOFT, g(f"s{r}"))]); names.append([f"s{r}", ""])
        for j, (p, v) in enumerate(decls):
            pn, vn = f"p{r}{j}", f"v{r}{j}"
            if isinstance(v, str):
                rows.append([("  " + p, GOLD, g(pn)), (":", SOFT, g(pn)), (" " + v, GREEN, g(vn)), (";", SOFT, g(vn))]); names.append([pn, "", vn, ""])
                continue
            rows.append([("  " + p, GOLD, g(pn)), (":", SOFT, g(pn))]); names.append([pn, ""])
            c = 0
            for m, line in enumerate(v):
                pieces = (line,) if isinstance(line, str) else line
                row, nm = [("    ", GREEN, 0)], []
                for q in pieces:
                    row.append((q, GREEN, g(vn))); nm.append(vn + chr(97 + c)); c += 1
                if m == len(v) - 1:
                    row.append((";", SOFT, g(vn))); nm.append("")
                rows.append(row); names.append(nm)
        rows.append([("}", SOFT, g(f"s{r}"))]); names.append([""])
    out = {}
    for row, nm in zip(L2.ed(img, A, k, "style.css", rows, size), names):
        out.update(zip(nm, row))
    for n in {q[:-1] for q in out if q[:1] == "v" and q[-1].isalpha()}:
        out[n] = union([b for q, b in out.items() if q[:-1] == n and q[-1].isalpha()])
    return out


def typing(img, lt, dur, n, rules, cues, size=54):
    """CSS typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]; parts that no cue
    names are there from the start ("=p00" = there from the start, only ringed). "a|b" = two rings."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.replace("|", " ").split():
            if p[-1].isdigit() and p[0] != "s":
                a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = sheet(img, come(lt, 0.0, 0.4), rules, a, size)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        for group in parts.split("|"):
            q = [b[p.strip("=")] for p in group.split()]
            if q:
                ring(img, union(q), col, come(lt, t + 0.3) * (1 - off), 6, 4)
    say(img, lt, [(t, big_, small_, col) for (_, _, _, col, big_, small_), t in zip(cues, ts)])
    return ts


GRID = ("display", "grid")
GTC = "grid-template-columns"
C150 = [150] * 3
R3 = (GTC, ["repeat(3, 1fr)"])


# ================================================================ 00-04 the idea, HTML, display: grid
def gsite(p, w):
    """A web site made with grid; p 0..1 = plain stacked elements -> the finished layout. 225 CSS px high."""
    p = round(float(p), 3)
    names = ("Header", "Menu", "HTML", "CSS", "JavaScript", "Lessons", "Footer")
    m, g = w - 24, 8
    sx, cw = 12 + 110 + g, (m - 110 - g - 2 * g) / 3
    done = [(12, 10, m, 34), (12, 52, 110, 114), *[(sx + i * (cw + g), 52, cw, 53) for i in range(3)], (sx, 113, m - 110 - g, 53), (12, 174, m, 34)]
    r = between([(12, 8 + i * 30, m, 26) for i in range(7)], done, p)
    fill = (PURPLE, COL6[3], SKY, GOLD, GREEN, COL6[5], PURPLE)
    return [E(*q, f, rad=(5,) * 4, text=s, ts=15, tc=WHITE if f == PURPLE else NAVY) for q, f, s in zip(r, fill, names)]


def s00(img, lt, dur):
    """Everything is on screen from frame 0; then the stacked boxes become a grid."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១១ · Lesson 11", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Grid", 92, WHITE)
    txt(img, (S.W / 2, 296), "Layouts with rows and columns", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    web(img, box, 1, 1.95, gsite(come(lt, at(n, "រៀបចំ", dur), 1.3), size_of(box, 1.95)[0]), PAGE)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What is CSS Grid?", come(lt, 0.0, 0.4))
    te, tr, tc = at(n, "រៀបចំ", dur), at(n, "ជួរដេក", dur), at(n, "ជួរឈរ", dur)
    W = 690
    r = between(stack(W, 30), grid(frs(W, 3, 10), 85, (10, 10)), come(lt, te, 1.0))
    to = big(img, come(lt, 0.0, 0.4), r, W, 150, 72)
    off = 1 - come(lt, tc - 0.1, 0.3)
    for i in range(2):
        k = come(lt, max(tr, te + 1.0) + i * 0.2)
        write(img, to(-15, 42 + i * 95), f"Row {i + 1}", mono(42), INKY, k, "rm")
        fr(img, to, (0, i * 95, W, 85), HOT, k * off, 3)
    for i in range(3):
        k = come(lt, tc + i * 0.2)
        write(img, to(r[i][0] + r[i][2] / 2, -30), f"Column {i + 1}", mono(42), INKY, k)
        fr(img, to, (r[i][0], 0, r[i][2], 180), HOT, k, 3)
    say(img, lt, [(te, "Arrange Elements", "display: grid;", GOLD_HI), (tr, "Rows", "ជួរដេក", SKY), (tc, "Columns", "ជួរឈរ", GREEN)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "Flexbox and CSS Grid", come(lt, 0.0, 0.4))
    tf, tg, tr, tc = at(n, "Flexbox", dur), at(n, "Grid អាច", dur), at(n, "Row", dur), at(n, "Column", dur)
    W, x, y = 270, 25, 25
    fl, gr = grid([80] * 3, 50, (0, 8), n=3), grid(frs(W, 3, 8), 50, (8, 8))
    a, b = L8.two(img, lt, come(lt, 0.0, 0.4), [("display: flex", els(fl, W, x, y, 108, ts=18), tf, SKY), ("display: grid", els(gr, W, x, y, ts=18), tg, GREEN)])
    a, b = at_parent(a, x, y), at_parent(b, x, y)
    arrow(img, a, (5, 78), (250, 78), come(lt, tf + 0.5, 0.7))
    arrow(img, b, (0, -12), (W, -12), come(lt, tr, 0.7))
    arrow(img, b, (-12, 0), (-12, 108), come(lt, tc, 0.7))
    say(img, lt, [(tf, "Flexbox: One Dimension", "a row or a column", SKY), (tg, "Grid: Two Dimensions", "ក្នុងពេលតែមួយ", GREEN), (tr, "Rows and Columns", "at the same time", GOLD_HI)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "HTML Code", 1)
    tp, tn, tc = at(n, "ឌី អៃ វី", dur), at(n, "Parent", dur), at(n, "Box", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [[("<div", SKY, 1), (" class=", GOLD, 1), ('"parent"', GREEN, 1), (">", SKY, 1)],
                      *[el("div", f"Box {i + 1}", 1, ("class", f"box{i + 1}"), "  ") for i in range(6)], [("</div>", SKY, 1)]], 48)
    on = come(lt, tp) * (1 - come(lt, tc, 0.3))
    ring(img, union(b[0]), SKY, on, 4, 4)
    ring(img, b[7][0], SKY, on, 4, 4)
    ring(img, union([q for row in b[1:7] for q in row]), GOLD, come(lt, tc), 6, 4)
    r = stack(W0)
    to = small(img, k, r)
    fr(img, to, (0, 0, W0, high(r)), HOT, on, 4)
    for i, q in enumerate(r):
        fr(img, to, q, HOT, come(lt, tc + i * 0.15), -2)
    say(img, lt, [(tp, "One Big div", "<div> ... </div>", SKY), (tn, "Parent", 'class="parent"', GOLD_HI), (tc, "6 Child Elements", "Box 1 to Box 6", GREEN)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "1. display: grid", come(lt, 0.0, 0.4))
    tc = at(n, "Grid Container", dur)
    r = stack(W0)
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID])], [("Class Parent", 0, "s0", SKY, "The Parent", ".parent"), ("Display", 0, "p00", GOLD, "Property", "display"), ("Grid ដើម្បី", 0, "v00", GREEN, "Value", "grid"),
                                                    ("Grid Container", 0, "", GOLD_HI, "Grid Container", "one column for now")])
    fr(img, to, (0, 0, W0, high(r)), HOT, come(lt, tc), 4)
    finish(img)


# ================================================================ 05-08 columns and gaps
def s05(img, lt, dur):
    n = "05"
    title(img, "2. grid-template-columns", come(lt, 0.0, 0.4))
    tg, tn, tw_ = at(n, "Grid-Template-Columns", dur), at(n, "ចំនួនជួរឈរ", dur), at(n, "ទំហំ", dur)
    r = between(stack(800, 34), grid([200, 350, 250], 75), come(lt, tn - 0.3, 1.0))
    to = big(img, come(lt, 0.0, 0.4), r)
    for i in range(3):
        x, _, w, _ = r[i]
        fr(img, to, (x, 0, w, 150), HOT, come(lt, tn + 0.7 + i * 0.2) * (1 - come(lt, tw_ - 0.1, 0.3)), -2)
        dim(img, to(x + 5, 176), to(x + w - 5, 176), come(lt, max(tw_, tn + 0.9) + i * 0.2), ("200px", "350px", "250px")[i], 1, 42)
    say(img, lt, [(tg, "Property", "grid-template-columns", GOLD), (tn, "How Many Columns", "ចំនួនជួរឈរ", SKY), (tw_, "Size of Each Column", "one value for each column", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Three Columns", 1)
    tv, tc, ts = at(n, "150 Pixel", dur), at(n, "បីជួរឈរ", dur), at(n, "មួយៗ", dur)
    r = between(stack(W0), grid(C150), come(lt, tv + 0.5, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTC, ["150px 150px 150px"])])],
           [("កំណត់តម្លៃ", 0, "p01", GOLD, "Property", "grid-template-columns"), ("150 Pixel", 0, "v01", GREEN, "3 Values", "150px 150px 150px"), ("បីជួរឈរ", 0, "", SKY, "3 Columns", "one for each value"), ("មួយៗ", 0, "", GOLD_HI, "150px Each", "the same width")])
    for i in range(3):
        fr(img, to, (i * 150, 0, 150, 104), HOT, come(lt, max(tc, tv + 1.6) + i * 0.15) * (1 - come(lt, ts - 0.1, 0.3)), -2)
        dim(img, to(i * 150 + 4, 128), to(i * 150 + 146, 128), come(lt, ts + i * 0.15), "150px", 1, 42)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "3. gap", come(lt, 0.0, 0.4))
    tg, ts, ti = at(n, "Gap", dur), at(n, "ចន្លោះ", dur), at(n, "Grid Items", dur)
    r = between(grid(C150), grid(C150, gap=(15, 15)), come(lt, tg + 0.6, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTC, ["150px 150px 150px"]), ("gap", "15px")])],
           [("Gap", 0, "p02 v02", GREEN, "Property", "gap: 15px;"), ("ចន្លោះ", 0, "", GOLD_HI, "Space Between Boxes", "15px"), ("Grid Items", 0, "", SKY, "Grid Items", "the boxes inside the grid")])
    k = come(lt, max(ts, tg + 1.6))
    for x in (157.5, 322.5):
        arrow(img, to, (x, 185), (x, 124), k)
        write(img, to(x, 203), "15px", mono(42), INKY, k)
    for i, q in enumerate(r):
        fr(img, to, q, HOT, come(lt, ti + i * 0.08), 0)
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "row-gap and column-gap", 1)
    tr, tc = at(n, "Row-Gap", dur), at(n, "Column-Gap", dur)
    p, q = come(lt, tr + 0.3, 0.8), come(lt, tc + 0.3, 0.8)
    r = grid(C150, 70, (30 * p, 25 * q))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTC, ["150px 150px 150px"]), ("row-gap", "30px"), ("column-gap", "25px")])],
           [("Row-Gap", 0, "p02 v02", SKY, "Row Gap", "ចន្លោះរវាងជួរដេក"), ("Column-Gap", 0, "p03 v03", GREEN, "Column Gap", "ចន្លោះរវាងជួរឈរ")])
    k = come(lt, tr + 1.0) * (1 - come(lt, tc - 0.1, 0.3))
    fr(img, to, (0, 70, 450, 30 * p), RED, k, 0)
    write(img, to(225, 200), "row gap 30px", mono(46), RED, k)
    k = come(lt, tc + 1.0)
    for i in (1, 2):
        fr(img, to, (r[i][0] - 25 * q, 0, 25 * q, 170), RED, k, 0)
    write(img, to(250, 200), "column gap 25px", mono(46), RED, k)
    finish(img)


# ================================================================ 09-13 repeat, fr, auto, auto rows
def s09(img, lt, dur):
    n = "09"
    title(img, "4. repeat()", come(lt, 0.0, 0.4))
    tr, t1, t2 = at(n, "Repeat Function", dur), at(n, "តម្លៃទីមួយ", dur), at(n, "តម្លៃទីពីរ", dur)
    r = grid(C150, gap=(15, 15))
    to = small(img, come(lt, 0.0, 0.4), r)
    val = [("150px 150px 150px",)] if lt < tr else [("repeat(", "3", ",", " 150px", ")")]
    rules = [(".parent", [GRID, (GTC, val), ("gap", "15px")])]
    if lt < tr:
        b = sheet(img, come(lt, 0.0, 0.4), rules)
        ring(img, b["v01"], PINK, come(lt, 0.8) * (1 - come(lt, tr - 0.3, 0.3)), 6, 4)
        say(img, lt, [(at(n, "ទំហំដូចគ្នា", dur), "The Same Size", "150px, three times", PINK)])
        CUES.update((n, p) for p in ("Repeat Function", "ឱ្យខ្លី"))
    else:
        typing(img, lt, dur, n, rules, [("Repeat Function", 0, "v01", GREEN, "repeat() Function", "repeat(3, 150px)"), ("ឱ្យខ្លី", 0, "=v01", GOLD_HI, "Shorter Code", "the same result"),
                                        ("តម្លៃទីមួយ", 0, "v01b", SKY, "First Value: 3", "ចំនួនជួរឈរ"), ("តម្លៃទីពីរ", 0, "v01d", GOLD, "Second Value: 150px", "ទំហំ Column នីមួយៗ")])
    for i in range(3):
        write(img, to(i * 165 + 75, 150), str(i + 1), mono(60), INKY, come(lt, t1 + 0.3 + i * 0.25) * (1 - come(lt, t2 - 0.1, 0.3)))
        dim(img, to(i * 165 + 4, 143), to(i * 165 + 146, 143), come(lt, t2 + 0.3 + i * 0.15), "150px", 1, 42)
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "5. fr", come(lt, 0.0, 0.4))
    tf, ts, tu, td = at(n, "Fraction", dur), at(n, "FR", dur), at(n, "Unit", dur), at(n, "ចែកចន្លោះ", dur)
    r = between(grid([150] * 3, 75), grid(frs(800), 75), come(lt, td, 1.1))
    to = big(img, come(lt, 0.0, 0.4), r)
    fr(img, to, (450, 0, 350, 150), HOT, come(lt, tu) * (1 - come(lt, td - 0.2, 0.3)), -3)
    write(img, to(625, 75), "free space", mono(46), INKY, come(lt, tu) * (1 - come(lt, td - 0.2, 0.3)))
    for i in range(3):
        x, _, w, _ = r[i]
        dim(img, to(x + 5, 176), to(x + w - 5, 176), come(lt, td + 1.1 + i * 0.15), "1fr", 1, 46)
    say(img, lt, [(tf, "Fraction", "a part of the space", GOLD), (ts, "fr", "short for fraction", GREEN), (tu, "A Unit", "for the free space", SKY), (td, "Share the Free Space", "1fr + 1fr + 1fr", GOLD_HI)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "repeat(3, 1fr)", 1)
    tf, te, tg, ts = at(n, "1FR", dur), at(n, "ស្មើគ្នា", dur), at(n, "ពង្រីក", dur), at(n, "បង្រួម", dur)
    W = 380 + 120 * come(lt, tg, 0.9) - 200 * come(lt, max(ts, tg + 1.0), 1.0)
    r = between(stack(W), grid(frs(W, 3, 15), gap=(15, 15)), come(lt, tf + 0.3, 0.9))
    to = small(img, come(lt, 0.0, 0.4), r, W)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTC, ["repeat(3, 1fr)"]), ("gap", "15px")])],
           [("Repeat", 0, "=p01", GOLD, "Property", "grid-template-columns"), ("1FR", 0, "v01", GREEN, "Value", "repeat(3, 1fr)"), ("ស្មើគ្នា", 0, "", SKY, "3 Equal Columns", "1fr = 1fr = 1fr"), ("ពង្រីក", 0, "", GOLD_HI, "Wide Container", "the columns grow"), ("បង្រួម", 0, "", GOLD_HI, "Narrow Container", "the columns shrink")])
    k = come(lt, max(te, tf + 1.2))
    for i in range(3):
        x, _, w, _ = r[i]
        dim(img, to(x + 3, 143), to(x + w - 3, 143), k, "1fr", 1, 42)
    arrow(img, to, (W / 2, 215), (W, 215), come(lt, tg, 0.5))
    arrow(img, to, (W / 2, 215), (0, 215), come(lt, tg, 0.5))
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "6. auto", come(lt, 0.0, 0.4))
    ta, tb, tc, ts = at(n, "Auto", dur), at(n, "Browser", dur), at(n, "Content", dur), at(n, "ចន្លោះទំនេរ", dur)
    a, b = ["HTML", "CSS", "JS", "Box 4", "Box 5", "Box 6"], ["HTML", "CSS", "JavaScript Lesson", "Box 4", "Box 5", "Box 6"]
    cols = lambda nm: autos(W0 - 30, nm, 26)
    p = come(lt, tc + 0.2, 0.9)
    r = between(grid(cols(a), gap=(15, 15)), grid(cols(b), gap=(15, 15)), p)
    to = small(img, come(lt, 0.0, 0.4), r, names=b if p > 0.6 else a)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTC, ["auto auto auto"]), ("gap", "15px")])],
           [("Auto", 0, "v01", GREEN, "Value", "auto"), ("Browser", 0, "", SKY, "The Browser Decides", "no fixed size in the code"), ("Content", 0, "", GOLD_HI, "Size of the Content", "longer text, wider column"), ("ចន្លោះទំនេរ", 0, "", GOLD_HI, "And the Free Space", "shared by the auto columns")])
    x, _, w, _ = r[2]
    fr(img, to, (x, 0, w, 119), HOT, come(lt, tc) * (1 - come(lt, ts, 0.3)), 5)
    for q in r[:3]:
        dim(img, to(q[0] + 3, 143), to(q[0] + q[2] - 3, 143), come(lt, tb), "auto", 1, 42)
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "7. grid-auto-rows", come(lt, 0.0, 0.4))
    tg, ta, tv = at(n, "Grid-Auto-Rows", dur), at(n, "ស្វ័យប្រវត្តិ", dur), at(n, "150 Pixel", dur)
    cols = frs(W0, 3, 15)
    r = between(grid(cols, gap=(15, 15)), grid(cols, 150, (15, 15)), come(lt, tv + 0.3, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID, R3, ("gap", "15px"), ("grid-auto-rows", "150px")])],
           [("Grid-Auto-Rows", 0, "p03", GOLD, "Property", "grid-auto-rows"), ("កម្ពស់", 0, "", SKY, "Height of the Rows", "កម្ពស់របស់ Rows"), ("ស្វ័យប្រវត្តិ", 0, "", GOLD_HI, "Automatic Rows", "the browser makes them"), ("150 Pixel", 0, "v03", GREEN, "Value", "150px")])
    for i in range(2):
        q = r[i * 3]
        fr(img, to, (0, q[1], W0, q[3]), HOT, come(lt, ta + i * 0.2) * (1 - come(lt, tv - 0.1, 0.3)), 3)
        dim(img, to(20, q[1] + 5), to(20, q[1] + q[3] - 5), come(lt, tv + 1.3), "", 1, 38, NAVY)
        write(img, to(75, q[1] + 118), "150px", mono(40), NAVY, come(lt, tv + 1.4))
    finish(img)


# ================================================================ 14-18 grid lines, shorthand, span
def vlines(img, to, xs, y0, y1, k, on=(), up=24, size=44):
    """Numbered column lines."""
    for i, x in enumerate(xs):
        c = RED if i + 1 in on else INKY
        kk = come(k, i * 0.12, 0.4)
        L4.shape(img, kk, lambda d, a=to(x, y0), b=to(x, y1), c=c, w=9 if i + 1 in on else 5: d.line(a + b, fill=tuple(c) + (255,), width=w))
        write(img, to(x, y0 - up), str(i + 1), mono(size), c, kk)


def hlines(img, to, ys, x0, x1, k, on=(), left=20, size=44):
    """Numbered row lines."""
    for i, y in enumerate(ys):
        c = RED if i + 1 in on else INKY
        kk = come(k, i * 0.12, 0.4)
        L4.shape(img, kk, lambda d, a=to(x0, y), b=to(x1, y), c=c, w=9 if i + 1 in on else 5: d.line(a + b, fill=tuple(c) + (255,), width=w))
        write(img, to(x0 - left, y), str(i + 1), mono(size), c, kk)


FREE1 = [""] + [f"Box {i}" for i in range(2, 7)]


def box1(img, to, w, h, size, k):
    """Name of Box 1 in its first cell, so that no grid line crosses it when the box spans."""
    txt(img, to(w / 2, h / 2), "Box 1", size, NAVY, k, weight="SemiBold")


def s14(img, lt, dur):
    n = "14"
    title(img, "8. grid-column", come(lt, 0.0, 0.4))
    tb, ts, te, t1, t2, tl = (at(n, p, dur) for p in ("Box", "Grid-Column-Start", "Grid-Column-End", "ចាប់ផ្តើម", "បញ្ចប់", "Column Line"))
    W, cols = 780, frs(780)
    r = between(grid(cols, 58), grid(cols, 58, first=(2, 1)), come(lt, t2, 0.9))
    to = big(img, come(lt, 0.0, 0.4), r, W, 55, 62, names=FREE1)
    box1(img, to, 260, 58, 44, come(lt, 0.0, 0.4))
    fr(img, to, r[0], HOT, come(lt, tb) * (1 - come(lt, ts, 0.3)), 0)
    on = ((1,) if lt >= t1 else ()) + ((3,) if lt >= t2 else ())
    vlines(img, to, [i * 260 for i in range(4)], -10, 184, max(0.0, lt - ts), on)
    say(img, lt, [(tb, "Position of a Box", "ទីតាំងរបស់ Box", SKY), (ts, "Two Properties", "grid-column-start", GOLD), (te, "Two Properties", "grid-column-end", GOLD), (t1, "Start Line", "Box 1 starts at line 1", GREEN), (t2, "End Line", "Box 1 ends at line 3", GOLD_HI), (tl, "Column Lines", "1, 2, 3, 4", SKY)])
    finish(img)


def s15(img, lt, dur):
    n = "15"
    title(img, "Start 1, End 3", 1)
    t1, t3, tr = at(n, "ស្មើនឹងមួយ", dur), at(n, "ស្មើនឹងបី", dur), at(n, "លាតសន្ធឹង", dur)
    cols, W = frs(W0), W0
    r = between(grid(cols, 70), grid(cols, 70, first=(2, 1)), come(lt, t3 + 0.3, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r, W, 18, 55, names=FREE1)
    box1(img, to, W / 3, 70, 36, come(lt, 0.0, 0.4))
    typing(img, lt, dur, n, [(".box1", [("grid-column-start", "1"), ("grid-column-end", "3")])],
           [("Box 1", 0, "s0", SKY, "Box 1", ".box1"), ("Grid-Column-Start", 0, "p00", GOLD, "Start", "grid-column-start"), ("ស្មើនឹងមួយ", 0, "v00", GREEN, "Line 1", "grid-column-start: 1;"), ("Grid-Column-End", 0, "p01", GOLD, "End", "grid-column-end"), ("ស្មើនឹងបី", 0, "v01", GREEN, "Line 3", "grid-column-end: 3;"),
            ("លាតសន្ធឹង", 0, "", GOLD_HI, "Two Columns", "from line 1 to line 3")])
    fr(img, to, r[0], HOT, come(lt, max(tr, t3 + 1.3)), -4)
    vlines(img, to, [i * W / 3 for i in range(4)], -14, 225, lt, ((1,) if lt >= t1 else ()) + ((3,) if lt >= t3 else ()), 18)
    finish(img)


def s16(img, lt, dur):
    n = "16"
    title(img, "9. grid-row", come(lt, 0.0, 0.4))
    t1, t3, tr = at(n, "Grid-Row-Start", dur), at(n, "Grid-Row-End", dur), at(n, "ជួរដេក", dur)
    W = 450
    r = between(grid(C150, 90), grid(C150, 90, first=(1, 2)), come(lt, t3 + 0.4, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r, W, 62, 22, names=FREE1)
    box1(img, to, 150, 90, 36, come(lt, 0.0, 0.4))
    typing(img, lt, dur, n, [(".box1", [("grid-row-start", "1"), ("grid-row-end", "3")])],
           [("Grid-Row-Start", 0, "p00 v00", GREEN, "Start: Line 1", "grid-row-start: 1;"), ("Grid-Row-End", 0, "p01 v01", GREEN, "End: Line 3", "grid-row-end: 3;"), ("ទីតាំង", 0, "", SKY, "Position of the Box", "ទីតាំងរបស់ Box"), ("ជួរដេក", 0, "", GOLD_HI, "Two Rows", "from line 1 to line 3")])
    fr(img, to, r[0], HOT, come(lt, max(tr, t3 + 1.4)), -4)
    hlines(img, to, [i * 90 for i in range(4 if high(r) > 260 else 3)], -14, W, lt, ((1,) if lt >= t1 else ()) + ((3,) if lt >= t3 else ()), 16)
    finish(img)


def s17(img, lt, dur):
    n = "17"
    title(img, "Shorthand", 1)
    tc, tr = at(n, "Grid-Column", dur), at(n, "Grid-Row", dur)
    c, one, two_ = frs(W0), (2, 1), (2, 2)
    r = between(between(grid(c, 90), grid(c, 90, first=one), come(lt, tc + 0.5, 0.8)), grid(c, 90, first=two_), come(lt, tr + 0.5, 0.8))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".box1", [("grid-column", "1 / 3"), ("grid-row", "1 / 3")])],
           [("សរសេរកាត់", 0, "s0", SKY, "Shorthand", "start and end in one line"), ("Grid-Column", 0, "p00 v00", GREEN, "grid-column: 1 / 3", "grid-column-start: 1; grid-column-end: 3;"), ("Grid-Row", 0, "p01 v01", GREEN, "grid-row: 1 / 3", "grid-row-start: 1; grid-row-end: 3;")], 62)
    fr(img, to, r[0], HOT, come(lt, tc + 1.2), -4)
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "10. span", come(lt, 0.0, 0.4))
    ts, tl, te = at(n, "Span ពីរ", dur), at(n, "ពីរជួរ", dur), at(n, "Start", dur)
    c = frs(W0)
    p = come(lt, tl + 0.4, 0.8)
    r = between(between(grid(c, 90), grid(c, 90, first=(2, 1)), come(lt, ts + 0.4, 0.8)), grid(c, 90, first=(1, 2)), p)
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".box1", [("grid-row" if lt >= tl else "grid-column", "span 2")])],
           [("Span ពីរ", 0, "p00 v00", GREEN, "Two Columns", "grid-column: span 2;"), ("ពីរជួរ", 0, "=p00 =v00", GREEN, "Two Rows", "grid-row: span 2;"), ("Start", 0, "=v00", GOLD_HI, "No Start and End", "no line numbers needed")], 62)
    fr(img, to, r[0], HOT, come(lt, ts + 1.0), -4)
    finish(img)


# ================================================================ 19-22 named areas
def s19(img, lt, dur):
    n = "19"
    title(img, "11. grid-area", come(lt, 0.0, 0.4))
    tg, tn, tb, tu = at(n, "Grid អេរៀ", dur), at(n, "ដាក់ឈ្មោះ", dur), at(n, "Box នីមួយៗ", dur), at(n, "ជំនួស", dur)
    k = come(lt, 0.0, 0.4)
    ks = [come(lt, tg if i == 0 else tb + (i - 1) * 0.18, 0.5) for i in range(6)]
    b = L2.ed(img, A, k, "style.css", [[(f".box{i + 1}", SKY, 1), (" { ", SOFT, 1), ("grid-area", GOLD, q), (": ", SOFT, q), (f"box{i + 1}", GREEN, q), (";", SOFT, q), (" }", SOFT, 1)] for i, q in enumerate(ks)], 54)
    ring(img, union(b[0][2:5]), GOLD, come(lt, tg + 0.3) * (1 - come(lt, tn - 0.1, 0.3)), 6, 4)
    ring(img, b[0][4], GREEN, come(lt, tn) * (1 - come(lt, tb - 0.1, 0.3)), 6, 4)
    ring(img, union([row[4] for row in b]), GREEN, come(lt, tb + 1.2), 8, 4)
    r = grid(frs(W0, 3, 15), 110, (15, 15))
    to = small(img, k, r)
    for i, q in enumerate(r):
        t = tn if i == 0 else tb + (i - 1) * 0.18
        write(img, to(q[0] + q[2] / 2, q[1] + 88), f"box{i + 1}", mono(38), NAVY, come(lt, t + 0.2))
        fr(img, to, q, HOT, come(lt, t + 0.2) * (1 - come(lt, tu, 0.3)), 0)
    say(img, lt, [(tg, "Property", "grid-area", GOLD), (tn, "A Name for the Box", "grid-area: box1;", GREEN), (tb, "Every Box", "box1 to box6", SKY), (tu, "Names, not Numbers", "ប្រើឈ្មោះជំនួសឱ្យលេខ", GOLD_HI)])
    finish(img)


GTA = "grid-template-areas"
A0 = [[1, 2, 3], [4, 5, 6]]
A1 = [[1, 1, 2], [3, 4, 5], [6, 6, 6]]
A2 = [[1, 1, 2], [3, 4, 5], [3, 4, 6]]


def area_grid(areas, rh=90):
    return grid(frs(W0, 3, 15), rh, (15, 15), areas=areas)


def s20(img, lt, dur):
    n = "20"
    title(img, "grid-template-areas", 1)
    tg, tn, tq = at(n, "Grid Template", dur), at(n, "សរសេរឈ្មោះ", dur), at(n, "Double Quotes", dur)
    r = between([(0, i * 52, W0, 52) for i in range(6)], area_grid(A0), come(lt, tn + 0.4, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [GRID, (GTA, ['"box1 box2 box3"', '"box4 box5 box6"']), ("gap", "15px")])],
           [("Grid Template", 0, "p01", GOLD, "Property", "grid-template-areas"), ("Parent", 0, "s0", SKY, "On the Parent", ".parent"), ("សរសេរឈ្មោះ", 0, "v01", GREEN, "Write the Names", "one line = one row"), ("Double Quotes", 0, "v01a|v01b", GOLD_HI, "Double Quotes", '"box1 box2 box3"')])
    for i in range(2):
        fr(img, to, (0, i * 105, W0, 90), HOT, come(lt, max(tq, tn + 1.4) + i * 0.3), 3)
    finish(img)


def s21(img, lt, dur):
    n = "21"
    title(img, "One Name, Two Columns", 1)
    t1, t2, tr = at(n, "Box ទីមួយ", dur), at(n, "ពីរដង", dur), at(n, "លាតសន្ធឹង", dur)
    r = between(area_grid(A0), area_grid(A1), come(lt, t2 + 0.5, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    if lt < t2:
        v = [('"', "box1", ' box2 box3"'), '"box4 box5 box6"']
    else:
        v = [('"', "box1 box1", ' box2"'), '"box3 box4 box5"', '"box6 box6 box6"']
    typing(img, lt, dur, n, [(".parent", [GRID, (GTA, v), ("gap", "15px")])],
           [("Box ទីមួយ", 0, "v01b", SKY, "The Name of Box 1", "box1"), ("ពីរដង", 0, "v01b", GREEN, "Two Times", "box1 box1"), ("ជួរដេក", 0, "v01a v01b v01c", GOLD, "In the Same Row", "ក្នុងជួរដេកតែមួយ"), ("លាតសន្ធឹង", 0, "v01b", GOLD_HI, "Two Columns", "Box 1 is wider")])
    fr(img, to, r[0], HOT, come(lt, t1), 0)
    finish(img)


def s22(img, lt, dur):
    n = "22"
    title(img, "One Name, Two Rows", 1)
    t3, t4, tp, tr = at(n, "Box 3", dur), at(n, "Box 4", dur), at(n, "ទីតាំងដដែល", dur), at(n, "លាតសន្ធឹង", dur)
    r = between(area_grid(A1), area_grid(A2), come(lt, tp + 0.5, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    v = ['"box1 box1 box2"', ('"', "box3", " box4", ' box5"'), ('"', "box6", " box6", ' box6"') if lt < tp else ('"', "box3", " box4", ' box6"')]
    two_ = "v01c v01g|v01d v01h"
    typing(img, lt, dur, n, [(".parent", [GRID, (GTA, v), ("gap", "15px")])],
           [("Box 3", 0, "v01c", GREEN, "Box 3", "box3"), ("Box 4", 0, "v01d", GREEN, "Box 4", "box4"), ("ទីតាំងដដែល", 0, two_, SKY, "The Same Place", "in the next row"), ("លាតសន្ធឹង", 0, two_, GOLD_HI, "Two Rows", "Box 3 and Box 4 are taller")])
    fr(img, to, r[2], HOT, come(lt, t3), 0)
    fr(img, to, r[3], HOT, come(lt, t4), 0)
    finish(img)


# ================================================================ 23-24 summary, end
def s23(img, lt, dur):
    n = "23"
    title(img, "CSS Grid Summary", come(lt, 0.0, 0.4))
    W, g = 186, 6
    f, two_ = frs(W, 3, g), dict(gap=(g, g))
    items = [("Display Grid", "display: grid", stack(W, 11)), ("Grid-Template-Columns", GTC, grid([40, 90, 56], 32)), ("Gap", "gap", grid(frs(W, 3, 14), 26, (14, 14))), ("Repeat", "repeat()", grid([50] * 3, 30, **two_)),
             ("Fraction", "fr", grid(f, 30, **two_)), ("Auto", "auto", grid([42, 42, 90], 30, **two_)), ("Grid-Auto-Rows", "grid-auto-rows", grid([50] * 3, 32, **two_)), ("Grid-Column", "grid-column", grid(f, 18, first=(2, 1), **two_)),
             ("Grid-Row", "grid-row", grid(f, 18, first=(1, 2), **two_)), ("Span", "span", grid(f, 18, first=(2, 2), **two_)), ("Grid អេរៀ", "grid-area", grid(f, 18, areas=A2, **two_))]
    ts = [at(n, p, dur) for p, *_ in items]
    cw, ch, gx = 433, 246, 22
    for i, ((_, lab, r), t) in enumerate(zip(items, ts)):
        row = i // 4
        x = 60 + (i % 4) * (cw + gx) + ((cw + gx) / 2 if row == 2 else 0)
        y = 226 + row * (ch + 20)
        on = 1.0 if t <= lt < (ts + [dur + 1])[i + 1] else 0.0
        k = max(0.35 * come(lt, 0.0, 0.4), come(lt, t))
        card(img, (x, y, x + cw, y + ch), k, GOLD if on else WHITE, glow=on)
        tile(img, (int(x + 22), int(y + 18), int(x + cw - 22), int(y + 184)), k, 1.95, els(r, W, 7, 7, names=[str(j + 1) for j in range(6)], ts=11))
        write(img, (x + cw / 2, y + 214), lab, mono(int(min(38, (cw - 40) / (0.605 * len(lab))))), GOLD_HI, k)
    finish(img)


def s24(img, lt, dur):
    n = "24"
    tl, tb, te = at(n, "មេរៀន CSS Grid", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Grid", k)
        person(img, 330, 520, 120, k, lt, wave=True)
        box = (700, 240, 1804, 830)
        web(img, box, k, 2.4, gsite(come(lt, tl - 0.6, 1.3), size_of(box, 2.4)[0]), PAGE, "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, k * (1 - come(lt, tb - 0.3, 0.3)), GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
