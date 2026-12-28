"""CSS Flexbox Layout (CSS lesson 10, Seksaa Tech): motion style 1 `clean`, same look as lessons 8 and 9 (helpers reused). 16:9 only.
One function per script line, s00..s49; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Pages are drawn in CSS px x a scale and the boxes are placed by flex(), which follows the CSS rules, so the picture is what the code does.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8)]
import background_scenes as L4  # noqa: E402
import position_scenes as L9  # noqa: E402
import display_scenes as L8  # noqa: E402
from position_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, PINK, PURPLE, RED, HOT, INKY, COL, FULL,  # noqa: E402,F401
                             PAGE, E, C, background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill,
                             mix, end_card, track, web, tile, ghost, btn, fr, dim, title, say, size_of, sheet)
from display_scenes import A, B, between, html, el, tw  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"02": 0.6, "03": 0.4, "04": 0.6, "06": 0.8, "07": 0.8, "08": 0.6, "10": 1.0, "11": 0.8, "13": 0.8, "16": 0.6, "17": 0.8, "18": 0.8,
         "19": 0.8, "21": 0.8, "23": 0.8, "24": 0.6, "26": 1.0, "27": 0.8, "28": 0.6, "29": 0.6, "31": 0.8, "33": 0.8, "35": 0.8, "36": 0.6,
         "37": 0.6, "38": 0.8, "39": 0.8, "40": 0.6, "42": 0.8, "43": 0.8, "44": 0.8, "46": 0.8, "47": 1.0, "48": 1.0, "49": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- flex layout, as the browser does it
def flex(n=3, W=800, H=320, w=120, h=100, dir="row", wrap="nowrap", just="flex-start", align="flex-start", gap=(0, 0), grow=None, shrink=1, basis=None):
    """Boxes (x, y, w, h) of n items (w x h) in a W x H container. H None = as high as the lines (row only). gap = (row, column)."""
    col, grow, basis = dir.startswith("column"), grow or {}, basis or {}
    M, X = (H, W) if col else (W, H)
    base = [basis.get(i, h if col else w) for i in range(n)]
    cs = w if col else h
    mg, xg = gap if col else gap[::-1]
    lines, cur = [], []
    for i in range(n):
        if wrap != "nowrap" and cur and sum(base[j] for j in cur) + base[i] + mg * len(cur) > M + 1e-6:
            lines.append(cur); cur = []
        cur.append(i)
    lines.append(cur)
    nl = len(lines)
    if X is None:
        X = nl * cs + (nl - 1) * xg
    lc = X if wrap == "nowrap" else cs + (X - nl * cs - (nl - 1) * xg) / nl      # align-content: stretch
    out = [None] * n
    for r, ln in enumerate(lines):
        size = {i: base[i] for i in ln}
        free = M - sum(size.values()) - mg * (len(ln) - 1)
        g = sum(grow.get(i, 0) for i in ln)
        if free < 0 and shrink:
            t = sum(size.values())
            size = {i: s + free * s / t for i, s in size.items()}
        elif free > 0 and g:
            size = {i: s + free * grow.get(i, 0) / max(1, g) for i, s in size.items()}
        free = M - sum(size.values()) - mg * (len(ln) - 1)
        q = len(ln)
        lead, sp = {"flex-start": (0, 0), "center": (free / 2, 0), "flex-end": (free, 0), "space-between": (0, free / max(1, q - 1)),
                    "space-around": (free / q / 2, free / q), "space-evenly": (free / (q + 1),) * 2}[just]
        m = lead
        for i in ln:
            c = r * (lc + xg)
            s = lc if align == "stretch" else cs
            c += {"center": (lc - s) / 2, "flex-end": lc - s}.get(align, 0)
            mm = M - m - size[i] if dir.endswith("reverse") else m
            cc = X - c - s if wrap == "wrap-reverse" else c
            out[i] = tuple(round(v, 2) for v in ((cc, mm, s, size[i]) if col else (mm, cc, size[i], s)))
            m += size[i] + mg + sp
    return out


def block(n=3, w=120, h=100):
    """The same boxes without flex: one under the other."""
    return [(0, i * h, w, h) for i in range(n)]


PFILL = (226, 237, 255)


def els(rects, W, H, x=0.0, y=0.0, names=None, ts=34, par=1.0, fill=1.0):
    """Container + boxes as page elements. par / fill 0..1 = their colours are there."""
    out = [E(round(x, 2), round(y, 2), W, round(H, 2), tuple(int(v) for v in mix(PAGE, PFILL, par)), rad=(4,) * 4, bd=2 * par, bdc=SKY)] if par > 0.02 else []
    for i, (a, b, w, h) in enumerate(rects):
        s = names[i] if names else f"Box {i + 1}"
        out.append(E(round(x + a, 2), round(y + b, 2), w, h, tuple(int(v) for v in mix(PAGE, COL[i % 3], fill)), rad=(4,) * 4, text=s, ts=ts, tc=NAVY))
    return out


OX, OY, SC = 18, 14, 0.9                                      # the parent on the page of the small browser (837 x 572 CSS px)


def at_parent(to, x=OX, y=OY):
    """Page coordinates counted from the corner of the parent."""
    return lambda a, b: to(a + x, b + y)


def small(img, k, rects, H=320, W=800, sc=SC, extra=(), par=1.0, fill=1.0, ts=34, sx=0.0):
    """Browser beside the code. sx = scrolled to the right. Returns to_px from the corner of the parent."""
    to = web(img, B, k, sc, els(rects, W, H, OX - sx, OY, ts=ts, par=par, fill=fill) + list(extra), PAGE)
    return at_parent(to, OX - sx)


def big(img, k, rects, H=240, W=800, x=45, y=20, ts=30, back=()):
    """One wide browser (890 x 285 CSS px). back = things under the boxes, from the corner of the parent."""
    e = els(rects, W, H, x, y, ts=ts)
    e[1:1] = [q._replace(x=q.x + x, y=q.y + y) for q in back]
    return at_parent(web(img, FULL, k, 1.7, e, PAGE), x, y)


def arrow(img, to, p, q, k, col=INKY):
    C.H.arrow(img, to(*p), to(*q), k, col, 9)


def typing(img, lt, dur, n, rules, cues, size=54):
    """CSS typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]; parts that no cue
    names are there from the start ("=p00" = there from the start, only ringed). Returns the cue times."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            if p[0] != "s":
                a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = sheet(img, come(lt, 0.0, 0.4), rules, a, size, A)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split()]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - off), 6, 4)
    say(img, lt, [(t, big_, small_, col) for (_, _, _, col, big_, small_), t in zip(cues, ts)])
    return ts


FLEX = ("display", "flex")
DIV = ".parent div"


# ---------------------------------------------------------------- small pictures of the values
def pic(img, box, k, sc=2.0, **kw):
    """Light panel with a small flex container. w, h of the boxes are shares of the container."""
    W, H = (box[2] - box[0]) / sc - 16, (box[3] - box[1]) / sc - 16
    n = kw.pop("n", 3)
    r = flex(n, W, H, W * kw.pop("w", 0.2), H * kw.pop("h", 0.4), **kw)
    tile(img, box, k, sc, els(r, round(W, 2), round(H, 2), 8, 8, [str(i + 1) for i in range(n)], min(18, H * 0.2)))


def cards(img, lt, items, ts, end):
    """items = [(label, small line or "", flex values)]; each card is lit when it is named."""
    n = len(items)
    cols = {3: 3, 4: 4, 6: 3, 10: 5}[n]
    g, one = 22, n <= 4
    cw, y0, ch = (1800 - (cols - 1) * g) / cols, 270 if one else 232, 540 if one else 330
    for i, ((lab, small_, kw), t) in enumerate(zip(items, ts)):
        x, y = 60 + (i % cols) * (cw + g), y0 + (i // cols) * (ch + g)
        on = 1.0 if t <= lt < (list(ts) + [end])[i + 1] else 0.0
        k = max(0.35 * come(lt, 0.0, 0.4), come(lt, t))
        card(img, (x, y, x + cw, y + ch), k, GOLD if on else WHITE, glow=on)
        b = y + ch - (170 if one else 80)
        pic(img, (int(x + 22), int(y + 22), int(x + cw - 22), int(b)), k, **dict(kw))
        write(img, (x + cw / 2, b + (62 if one else 42)), lab, mono(int(min(42, (cw - 40) / (0.605 * len(lab))))), GOLD_HI, k)
        if one:
            txt(img, (x + cw / 2, b + 122), small_, 36, WHITE, k, weight="Medium")


# ================================================================ 00-07 the idea, HTML, CSS, display: flex
def s00(img, lt, dur):
    """Everything is on screen from frame 0; then the stacked boxes become a row."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១០ · Lesson 10", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Flexbox Layout", 92, WHITE)
    txt(img, (S.W / 2, 296), "Arrange elements the easy way", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    web(img, box, 1, 1.95, L8.site(come(lt, at(n, "រៀបចំ", dur), 1.3), size_of(box, 1.95)[0]), PAGE)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What is Flexbox?", come(lt, 0.0, 0.4))
    tm, ta, tc = at(n, "CSS", dur), at(n, "រៀបចំ", dur), at(n, "Container", dur)
    p, q = come(lt, ta, 1.1), come(lt, tc, 1.0)
    r = between(between(block(3, 120, 70), flex(H=240, h=70), p), flex(H=240, h=70, just="space-evenly", align="center"), q)
    to = big(img, come(lt, 0.0, 0.4), r)
    fr(img, to, (0, 0, 800, 240), HOT, come(lt, tc + 0.9), 5)
    say(img, lt, [(tm, "CSS Layout Model", "display: flex;", GOLD_HI), (ta, "Arrange Elements", "រៀបចំទីតាំងរបស់ Elements", SKY), (tc, "In One Container", "the boxes stay inside it", GREEN)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "Parent and Child", come(lt, 0.0, 0.4))
    tp, tc = at(n, "Parent Element", dur), at(n, "Child Element", dur)
    r = flex(H=240, just="space-evenly", align="center", w=170)
    to = big(img, come(lt, 0.0, 0.4), r)
    fr(img, to, (0, 0, 800, 240), HOT, come(lt, tp) * (1 - come(lt, tc, 0.3)), 5)
    for i, q in enumerate(r):
        fr(img, to, q, HOT, come(lt, tc + i * 0.2), 6)
    say(img, lt, [(tp, "Parent Element", "the big box: Flex Container", SKY), (tc, "Child Elements", "the boxes inside: Flex Items", GOLD_HI)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "HTML Code", 1)
    tp, tc, t1, t2, t3 = (at(n, p, dur) for p in ("Parent", "ចំនួនបី", "Box 1", "Box 2", "Box 3"))
    k = come(lt, 0.0, 0.4)
    tag = lambda c: [("<div", SKY, 1), (" class=", GOLD, 1), (f'"{c}"', GREEN, 1), (">", SKY, 1)]
    b = html(img, k, [tag("parent"), *[el("div", f"Box {i + 1}", 1, ("class", f"box{i + 1}"), "  ") for i in range(3)], [("</div>", SKY, 1)]], 54)
    ring(img, union(b[0]), SKY, come(lt, tp) * (1 - come(lt, tc, 0.3)), 6, 4)
    ring(img, b[4][0], SKY, come(lt, tp) * (1 - come(lt, tc, 0.3)), 6, 4)
    ring(img, union(b[1] + b[2] + b[3]), GOLD, come(lt, tc) * (1 - come(lt, t1, 0.3)), 8, 4)
    to = web(img, B, k, 1.6, L8.draw(L8.block(["Box 1"] * 3), ["Box 1", "Box 2", "Box 3"]), PAGE)
    for i, t in enumerate((t1, t2, t3)):
        on = come(lt, t) * (1 - (come(lt, (t2, t3)[i], 0.3) if i < 2 else 0))
        ring(img, union(b[i + 1]), GREEN, on, 6, 4)
        fr(img, to, (L8.X0, L8.Y0 + i * L8.LH, L8.tw("Box 1") + 4, L8.LH), HOT, on, 1)
    say(img, lt, [(tp, "Parent", 'class="parent"', SKY), (tc, "3 Child Elements", "inside the parent", GOLD_HI), (t1, "Class Names", "box1, box2, box3", GREEN)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "Connect the CSS File", 1)
    tf, ts, te = at(n, "CSS File", dur), at(n, "ស្តាយ ដត", dur), at(n, "Style", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, [[("<head>", SKY, 1)], [("  <link", SKY, 1), (" rel=", GOLD, 1), ('"stylesheet"', GREEN, 1)], [("        href=", GOLD, 1), ('"style.css"', GREEN, 1), (">", SKY, 1)], [("</head>", SKY, 1)]], 54)
    ring(img, union(b[1] + b[2]), GOLD, come(lt, tf) * (1 - come(lt, ts, 0.3)), 8, 4)
    ring(img, b[2][1], GREEN, come(lt, ts), 6, 4)
    sheet(img, max(0.3 * k, come(lt, ts)), [(".parent", []), (".box1", []), (".box2", []), (".box3", [])], None, 46, B)
    say(img, lt, [(tf, "Link the CSS File", '<link rel="stylesheet">', GOLD_HI), (ts, "style.css", "the file for our styles", GREEN), (te, "Write the Style", "for the parent and the boxes", SKY)])
    finish(img)


def hexa(c):
    return "#%02x%02x%02x" % tuple(int(v) for v in c)


def s05(img, lt, dur):
    n = "05"
    title(img, "Style the Boxes", 1)
    tw_, th, tb, tp, tx = (at(n, p, dur) for p in ("វីត", "ហៃ", "Background Color", "Parent", "Box នីមួយៗ"))
    c, h = come(lt, tb + 0.2, 0.8), come(lt, th + 0.1, 0.7)
    to = small(img, come(lt, 0.0, 0.4), block(3, 120, round(44 + 56 * h, 2)), par=c, fill=c)
    size = lambda w, hh, col: [("width", w), ("height", hh), ("background-color", col)]
    typing(img, lt, dur, n, [(".parent", size("800px", "320px", hexa(PFILL))), (".box1", size("120px", "100px", hexa(COL[0])))],
           [("វីត", 0, "p00 v00 p10 v10", GOLD, "Width", "width"), ("ហៃ", 0, "p01 v01 p11 v11", GOLD, "Height", "height"), ("Background Color", 0, "p02 v02 p12 v12", GREEN, "Background Color", "background-color"),
            ("Parent", 0, "s0", SKY, "Parent", ".parent"), ("Box នីមួយៗ", 0, "s1", SKY, "Every Box", ".box1, .box2, .box3")], 35)
    fr(img, to, (0, 0, 800, 320), HOT, come(lt, tp) * (1 - come(lt, tx, 0.3)), 4)
    for i in range(3):
        fr(img, to, (0, i * 100, 120, 100), HOT, come(lt, tx + i * 0.15), 0)
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "1. Flex Container", come(lt, 0.0, 0.4))
    tc = at(n, "Flex Container", dur)
    to = small(img, come(lt, 0.0, 0.4), block())
    typing(img, lt, dur, n, [(".parent", [FLEX])], [("Flex Container", 0, "s0", SKY, "Flex Container", "the parent element"), ("Display Property", 0, "p00", GOLD, "Property", "display"), ("Flex។", 0, "v00", GREEN, "Value", "flex")])
    fr(img, to, (0, 0, 800, 320), HOT, come(lt, tc) * (1 - come(lt, at(n, "Display Property", dur), 0.3)), 4)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "display: flex", 1)
    tf, tr, ta = at(n, "Flex", dur), at(n, "ជាជួរដេក", dur), at(n, "ពីឆ្វេង", dur)
    r = between(block(), flex(), come(lt, tf + 0.6, 1.2))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [FLEX])], [("Flex", 0, "=p00 =v00", GREEN, "Display Flex", "display: flex;"), ("ជាជួរដេក", 0, "", SKY, "One Row", "រៀបជាជួរដេក"), ("ពីឆ្វេង", 0, "", GOLD_HI, "Left to Right", "this is the default")])
    fr(img, to, (0, 0, 360, 100), HOT, come(lt, max(tr, tf + 1.8)) * (1 - come(lt, ta, 0.3)), 5)
    arrow(img, to, (10, 150), (360, 150), come(lt, ta, 0.7))
    finish(img)


# ================================================================ 08-11 flex-basis
def s08(img, lt, dur):
    n = "08"
    title(img, "2. flex-basis", come(lt, 0.0, 0.4))
    tb, ts, ti = at(n, "Flex-Basis", dur), at(n, "ទំហំដើម", dur), at(n, "Flex Item", dur)
    r = between(flex(H=240), flex(H=240, basis={1: 400}), come(lt, ts, 1.0))
    to = big(img, come(lt, 0.0, 0.4), r)
    x, _, w, _ = r[1]
    dim(img, to(x, 124), to(x + w, 124), come(lt, ts + 0.4), "flex-basis", 1, 42)
    fr(img, to, r[1], HOT, come(lt, ti), 5)
    say(img, lt, [(tb, "Property", "flex-basis", GOLD), (ts, "Starting Size", "ទំហំដើមរបស់ Item", GOLD_HI), (ti, "Flex Item", "a child element", SKY)])
    finish(img)


def nth(i):
    return f"{DIV}:nth-of-type({i})"


def s09(img, lt, dur):
    n = "09"
    title(img, "Select a Box", 1)
    tn, tb = at(n, "nth-of-type", dur), at(n, "Box តាមលំដាប់", dur)
    r = flex()
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(nth(2), [])], [("nth-of-type", 0, "s0", SKY, "Selector", "nth-of-type"), ("Parent", 0, "s0", SKY, "div in the Parent", ".parent div"), ("Box តាមលំដាប់", 0, "s0", GOLD, "By its Order", "1, 2, 3")])
    for i in range(3):
        write(img, to(60 + i * 120, 140), str(i + 1), mono(46), HOT if i == 1 else INKY, come(lt, tb + i * 0.2))
    fr(img, to, r[1], HOT, come(lt, tb + 0.7), 5)
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "2. flex-basis", 1)
    tb, tv = at(n, "Box ទីពីរ", dur), at(n, "500 Pixel", dur)
    r = between(flex(), flex(basis={1: 500}), come(lt, tv + 0.4, 1.0))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(nth(2), [("flex-basis", "500px")])], [("nth-of-type", 0, "s0", SKY, "Selector", "nth-of-type(2)"), ("Box ទីពីរ", 0, "s0", SKY, "Box 2", "the second child"), ("Flex-Basis", 0, "p00", GOLD, "Property", "flex-basis"), ("500 Pixel", 0, "v00", GREEN, "Value", "500px")])
    fr(img, to, r[1], HOT, come(lt, tb), 5)
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "flex-basis: 500px", 1)
    tp, ti, t3, tb = at(n, "500 Pixel", dur), at(n, "លេខ Index", dur), at(n, "លេខបី", dur), at(n, "Box ទីបី", dur)
    p = come(lt, t3 + 0.4, 1.0)
    r = between(flex(basis={1: 500}), flex(basis={2: 500}), p)
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(nth(3 if lt >= t3 else 2), [("flex-basis", "500px")])],
           [("Box ទីពីរ", 0, "s0", SKY, "Box 2", "nth-of-type(2)"), ("500 Pixel", 0, "=p00 =v00", GREEN, "500px on the Main Axis", "from left to right"), ("លេខ Index", 0, "s0", GOLD, "Change the Number", "from 2 to 3"), ("Box ទីបី", 0, "s0", GOLD_HI, "Box 3", "nth-of-type(3)")])
    dim(img, to(120, 124), to(620, 124), come(lt, tp) * (1 - come(lt, t3, 0.3)), "500px", 1, 40)
    dim(img, to(240, 124), to(740, 124), come(lt, t3 + 1.4), "500px", 1, 40)
    fr(img, to, r[2] if lt >= t3 else r[1], HOT, come(lt, tb) if lt >= t3 else 1 - come(lt, ti, 0.3), 5)
    finish(img)


# ================================================================ 12-18 flex-direction
def s12(img, lt, dur):
    n = "12"
    title(img, "3. flex-direction", come(lt, 0.0, 0.4))
    tb, td, ti = at(n, "Flex-Direction", dur), at(n, "ទិសដៅ", dur), at(n, "Flex Items", dur)
    r = between(flex(H=240, h=70), flex(H=240, h=70, dir="column"), come(lt, ti, 1.1))
    to = big(img, come(lt, 0.0, 0.4), r)
    arrow(img, to, (10, 110), (360, 110), come(lt, td, 0.7) * (1 - come(lt, ti - 0.2, 0.3)))
    arrow(img, to, (165, 10), (165, 205), come(lt, ti + 0.9, 0.7))
    say(img, lt, [(tb, "Property", "flex-direction", GOLD), (td, "Direction", "ទិសដៅនៃការរៀបចំ", GOLD_HI), (ti, "Row or Column", "for all flex items", SKY)])
    finish(img)


DIRS = [("row", "Left to right", dict(w=0.24)), ("row-reverse", "Right to left", dict(w=0.24, dir="row-reverse")),
        ("column", "Top to bottom", dict(h=0.28, w=0.5, dir="column")), ("column-reverse", "Bottom to top", dict(h=0.28, w=0.5, dir="column-reverse"))]


def s13(img, lt, dur):
    n = "13"
    title(img, "flex-direction: 4 Values", come(lt, 0.0, 0.4))
    cards(img, lt, DIRS, [at(n, p, dur) for p in ("Row,", "Row-Reverse", "Column និង", "Column-Reverse")], dur)
    finish(img)


def s14(img, lt, dur):
    n = "14"
    title(img, "Default: row", 1)
    ta = at(n, "ពីឆ្វេង", dur)
    to = small(img, come(lt, 0.0, 0.4), flex())
    typing(img, lt, dur, n, [(".parent", [FLEX])], [("Default", 0, "", GOLD, "Default Value", "flex-direction"), ("Row។", 0, "", GREEN, "Row", "flex-direction: row;"), ("មិនបានកំណត់", 0, "s0", SKY, "Not in the code?", "the browser uses row"), ("ពីឆ្វេង", 0, "", GOLD_HI, "Left to Right", "one row")])
    arrow(img, to, (10, 150), (360, 150), come(lt, ta, 0.7))
    finish(img)


def direction(img, lt, dur, n, val, cues, a, b, t):
    """Code with flex-direction: val; the boxes go from a to b at t."""
    title(img, f"flex-direction: {val}", 1)
    to = small(img, come(lt, 0.0, 0.4), between(a, b, come(lt, t + 0.4, 1.2)))
    typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-direction", val)])], cues)
    return to


def s15(img, lt, dur):
    n = "15"
    t = at(n, "មិនមាន", dur)
    to = direction(img, lt, dur, n, "row", [("Flex-Direction", 0, "p01", GOLD, "Property", "flex-direction"), ("Row", 0, "v01", GREEN, "Value", "row"), ("មិនមាន", 0, "", SKY, "No Change", "the boxes stay in place"), ("Default", 0, "", GOLD_HI, "Same as Default", "row = default")], flex(), flex(), 0)
    fr(img, to, (0, 0, 360, 100), HOT, come(lt, t), 5)
    finish(img)


def s16(img, lt, dur):
    n = "16"
    t, tr, tl = at(n, "Row-Reverse", dur), at(n, "ខាងស្ដាំ", dur), at(n, "ខាងឆ្វេង", dur)
    r = flex(dir="row-reverse")
    to = direction(img, lt, dur, n, "row-reverse", [("Row-Reverse", 0, "=p01 v01", GREEN, "Value", "row-reverse"), ("ខាងស្ដាំ", 0, "", SKY, "Start at the Right", "Box 1 is on the right"), ("ខាងឆ្វេង", 0, "", GOLD_HI, "Right to Left", "the order is reversed")], flex(), r, t)
    fr(img, to, r[0], HOT, come(lt, max(tr, t + 1.6)) * (1 - come(lt, tl, 0.3)), 5)
    arrow(img, to, (790, 150), (440, 150), come(lt, tl, 0.7))
    finish(img)


def s17(img, lt, dur):
    n = "17"
    t, td = at(n, "Column", dur), at(n, "ពីលើ", dur)
    to = direction(img, lt, dur, n, "column", [("Column", 0, "=p01 v01", GREEN, "Value", "column"), ("ជួរឈរ", 0, "", SKY, "One Column", "រៀបជាជួរឈរ"), ("ពីលើ", 0, "", GOLD_HI, "Top to Bottom", "Box 1 is at the top")], flex(), flex(dir="column"), t)
    arrow(img, to, (170, 10), (170, 300), come(lt, td, 0.7))
    finish(img)


def s18(img, lt, dur):
    n = "18"
    t, td = at(n, "Column-Reverse", dur), at(n, "ពីក្រោម", dur)
    to = direction(img, lt, dur, n, "column-reverse", [("Column-Reverse", 0, "=p01 v01", GREEN, "Value", "column-reverse"), ("បញ្ច្រាស", 0, "", SKY, "Reversed Order", "3, 2, 1"), ("ពីក្រោម", 0, "", GOLD_HI, "Bottom to Top", "Box 1 is at the bottom")], flex(dir="column"), flex(dir="column-reverse"), t)
    arrow(img, to, (170, 310), (170, 20), come(lt, td, 0.7))
    finish(img)


# ================================================================ 19-21 flex-flow
def s19(img, lt, dur):
    n = "19"
    title(img, "4. flex-flow", come(lt, 0.0, 0.4))
    ts, td, tw_, to_ = at(n, "Shorthand", dur), at(n, "Flex-Direction", dur), at(n, "Flex រ៉េប", dur), at(n, "Property តែមួយ", dur)
    for s, v, d, t, col, x in (("flex-direction", "row", "the direction", td, SKY, 480), ("flex-wrap", "wrap", "one line or more", tw_, GOLD, 1440)):
        k = max(0.35 * come(lt, 0.1), come(lt, t))
        card(img, (x - 420, 280, x + 420, 520), k, col, glow=1.0 if lt >= t else 0.0)
        C.code(img, x, 370, [(s, GOLD), (": ", SOFT), (v, GREEN), (";", SOFT)], 56, k)
        txt(img, (x, 460), d, 40, WHITE, k, weight="Medium")
    txt(img, (960, 400), "+", 110, WHITE, come(lt, tw_))
    m = come(lt, to_)
    C.H.arrow(img, (960, 540), (960, 660), m, GREEN, 9)
    C.code(img, 960, 750, [("flex-flow", GOLD), (": ", SOFT), ("row wrap", GREEN), (";", SOFT)], 92, max(0.35 * come(lt, 0.1), come(lt, ts)), glow=0.4 * m)
    say(img, lt, [(ts, "Shorthand Property", "two properties in one line", GOLD_HI)])
    finish(img)


W3 = (DIV, [("width", "300px")])


def s20(img, lt, dur):
    n = "20"
    title(img, "flex-flow: row nowrap", 1)
    tr, tu, tn, tl = at(n, "លុប", dur), at(n, "Flex-Flow", dur), at(n, "No រ៉េប", dur), at(n, "តែមួយជួរ", dur)
    to = small(img, come(lt, 0.0, 0.4), flex(w=300))
    if lt < tu:
        b = sheet(img, come(lt, 0.0, 0.4), [(".parent", [FLEX, ("flex-direction", "row")]), W3], {"p01": 1 - come(lt, tu - 0.35, 0.3), "v01": 1 - come(lt, tu - 0.35, 0.3)}, 54, A)
        ring(img, union([b["p01"], b["v01"]]), PINK, come(lt, tr) * (1 - come(lt, tu - 0.35, 0.3)), 6, 4)
        say(img, lt, [(tr, "Remove", "flex-direction", PINK)])
        CUES.update((n, p) for p in ("Row", "Default"))
    else:
        typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-flow", "row nowrap")]), W3],
               [("Flex-Flow", 0, "p01", GOLD, "Use flex-flow", "in one line"), ("Row", 0, "v01", GREEN, "row", "the direction"), ("No រ៉េប", 0, "v01", GREEN, "nowrap", "no new line"), ("Default", 0, "v01", SKY, "Default Value", "nowrap")])
    fr(img, to, (0, 0, 800, 100), HOT, come(lt, tl), 5)
    finish(img)


def wrapping(img, lt, t, a, b):
    """300px boxes: the last one moves to the new line at t."""
    r = between(a, b, come(lt, t, 1.2))
    return r, small(img, come(lt, 0.0, 0.4), r)


def s21(img, lt, dur):
    n = "21"
    title(img, "flex-flow: row wrap", 1)
    tl = at(n, "បន្ទាត់ថ្មី", dur)
    r, to = wrapping(img, lt, tl, flex(w=300), flex(w=300, wrap="wrap"))
    typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-flow", "row wrap")]), W3],
           [("រ៉េប វិញ", 0, "=p01 v01", GREEN, "Value", "row wrap"), ("បន្ទាត់ថ្មី", 0, "", SKY, "New Line", "ចុះទៅបន្ទាត់ថ្មី"), ("មិនមានចន្លោះ", 0, "=p10 =v10", GOLD_HI, "Not enough space", "3 x 300px is more than 800px")])
    fr(img, to, r[2], HOT, come(lt, tl + 1.2), 5)
    finish(img)


# ================================================================ 22-24 flex-grow
def free_space(k, x, w, h=100, y=0, ts=24):
    """Dashed place of the free space on the page."""
    return [ghost(x, y, w, h, "free space" if w > 200 else "", ts, HOT)] if k > 0.02 and w > 12 else []


def s22(img, lt, dur):
    n = "22"
    title(img, "5. flex-grow", come(lt, 0.0, 0.4))
    tg, tp, ts = at(n, "Flex-Grow", dur), at(n, "ពង្រីក", dur), at(n, "ចន្លោះទំនេរ", dur)
    p = come(lt, ts + 0.5, 1.1)
    r = between(flex(H=240, w=150), flex(H=240, w=150, grow={0: 1}), p)
    x = r[2][0] + r[2][2]
    to = big(img, come(lt, 0.0, 0.4), r, back=free_space(1, x, 800 - x))
    arrow(img, to, (150, 130), (150 + 350 * max(p, 0.3), 130), come(lt, tp, 0.6))
    fr(img, to, r[0], HOT, come(lt, tp), 5)
    say(img, lt, [(tg, "Property", "flex-grow", GOLD), (tp, "Grow", "how much an item can grow", GOLD_HI), (ts, "Free Space", "the item takes the empty space", GREEN)])
    finish(img)


W150 = (DIV, [("width", "150px")])


def s23(img, lt, dur):
    n = "23"
    title(img, "flex-grow: 1", 1)
    ts, tg, tb = at(n, "ចន្លោះទំនេរ", dur), at(n, "Flex-Grow", dur), at(n, "Box ទីមួយ", dur)
    r = between(flex(w=150), flex(w=150, grow={0: 1}), come(lt, tb + 0.2, 1.0))
    x = r[2][0] + r[2][2]
    to = small(img, come(lt, 0.0, 0.4), r, extra=[q._replace(x=q.x + OX, y=q.y + OY) for q in free_space(1, x, 800 - x, ts=36)])
    if x < 790:
        fr(img, to, (x, 0, 800 - x, 100), HOT, come(lt, ts) * (1 - come(lt, tg, 0.3)), 5)
    typing(img, lt, dur, n, [W150, (".box1", [("flex-grow", "1")])],
           [("ចន្លោះទំនេរ", 0, "", GOLD_HI, "Free Space", "350px is empty"), ("Flex-Grow", 0, "p10 v10", GREEN, "Flex Grow", "flex-grow: 1;"), ("Box ទីមួយ", 0, "s1", SKY, "Box 1", "takes all the free space")])
    fr(img, to, r[0], HOT, come(lt, tb), 5)
    finish(img)


def s24(img, lt, dur):
    n = "24"
    title(img, "flex-grow on Two Boxes", 1)
    t3, ts, tf = at(n, "Box ទីបីផង", dur), at(n, "ចែករំលែក", dur), at(n, "បំពេញ", dur)
    r = between(flex(w=150, grow={0: 1}), flex(w=150, grow={0: 1, 2: 1}), come(lt, t3 + 0.5, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [W150, (".box1", [("flex-grow", "1")]), (".box3", [("flex-grow", "1")])],
           [("Box ទីបីផង", 0, "p20 v20", GREEN, "Box 3 grows too", "flex-grow: 1;"), ("ចែករំលែក", 0, "=p10 =v10 =p20 =v20", GOLD_HI, "Share the Space", "175px + 175px"), ("បំពេញ", 0, "", SKY, "The Row is Full", "no empty space")], 46)
    for i in (0, 2):
        x, _, w, _ = r[i]
        dim(img, to(x + 3, 126), to(x + w - 3, 126), come(lt, ts), "325px", 1, 38)
    fr(img, to, (0, 0, 800, 100), HOT, come(lt, tf), 5)
    finish(img)


# ================================================================ 25-27 flex-shrink
def s25(img, lt, dur):
    n = "25"
    title(img, "6. flex-shrink", come(lt, 0.0, 0.4))
    tg, ts, tb = at(n, "Flex-Shrink", dur), at(n, "បង្រួម", dur), at(n, "ធំជាង", dur)
    to = big(img, come(lt, 0.0, 0.4), flex(W=500, H=200, w=260, shrink=0), 200, 500, 55, 30)
    fr(img, to, (0, 0, 500, 200), HOT, come(lt, ts) * (1 - come(lt, tb, 0.3)), 5)
    fr(img, to, (500, 0, 280, 100), RED, come(lt, tb), 5)
    write(img, to(640, 140), "too wide", mono(46), RED, come(lt, tb))
    say(img, lt, [(tg, "Property", "flex-shrink", GOLD), (ts, "Shrink", "can the items get smaller?", GOLD_HI), (tb, "Items wider than the Parent", "they do not fit", PINK)])
    finish(img)


W350 = ("width", "350px")


def s26(img, lt, dur):
    n = "26"
    title(img, "flex-shrink: 0", 1)
    t0, tk, tb, ts = at(n, "ស្មើនឹងសូន្យ", dur), at(n, "មិនត្រូវបង្រួម", dur), at(n, "ធំជាង", dur), at(n, "Horizontal Scrollbar", dur)
    r = between(flex(w=350), flex(w=350, shrink=0), come(lt, t0 + 0.4, 1.0))
    w, h = size_of(B, SC)
    top, sx = OX + 1050 - w, track(lt, [(0, 0), (ts + 0.5, 1)], 1.3)
    bar = come(lt, ts) > 0.02
    n_ = w * w / (OX + 1050)
    ex = [E(4, h - 24, w - 8, 18, (225, 230, 240), rad=(9,) * 4), E(round(4 + (w - 8 - n_) * sx, 2), h - 24, round(n_, 2), 18, (120, 132, 160), rad=(9,) * 4)] if bar else []
    to = small(img, come(lt, 0.0, 0.4), r, extra=ex, sx=round(top * sx, 2))
    typing(img, lt, dur, n, [(DIV, [W350, ("flex-shrink", "0")])],
           [("Flex-Shrink", 0, "p01", GOLD, "Property", "flex-shrink"), ("ស្មើនឹងសូន្យ", 0, "v01", GREEN, "Value", "0"), ("មិនត្រូវបង្រួម", 0, "=p00 =v00", SKY, "Do not Shrink", "every box stays 350px"), ("ធំជាង", 0, "", PINK, "Wider than the Parent", "3 x 350px = 1050px"),
            ("Horizontal Scrollbar", 0, "", GOLD_HI, "Horizontal Scrollbar", "scroll to see Box 3")])
    fr(img, at_parent(lambda x, y: (B[0] + 3 + x * SC, B[1] + 62 + y * SC), 0, 0), (4, h - 24, w - 8, 18), HOT, come(lt, ts), 6)
    dim(img, to(0, 126), to(350, 126), come(lt, tk) * (1 - come(lt, tb, 0.3)), "350px", 1, 40)
    finish(img)


def s27(img, lt, dur):
    n = "27"
    title(img, "flex-shrink: 1", 1)
    ts, tf = at(n, "អាចបង្រួម", dur), at(n, "ឱ្យស្រប", dur)
    r = between(flex(w=350, shrink=0), flex(w=350), come(lt, ts, 1.2))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(DIV, [W350, ("flex-shrink", "1")])],
           [("Flex-Shrink", 0, "=p01", GOLD, "Property", "flex-shrink"), ("ស្មើនឹងមួយ", 0, "v01", GREEN, "Value", "1"), ("អាចបង្រួម", 0, "", SKY, "Items can Shrink", "350px becomes 267px"), ("ឱ្យស្រប", 0, "", GOLD_HI, "Fit in the Parent", "all 3 boxes in 800px")])
    fr(img, to, (0, 0, 800, 100), HOT, come(lt, max(tf, ts + 1.2)), 5)
    finish(img)


# ================================================================ 28-31 flex-wrap
def s28(img, lt, dur):
    n = "28"
    title(img, "7. flex-wrap", come(lt, 0.0, 0.4))
    tg, ts, tl, tm = at(n, "Flex រ៉េប", dur), at(n, "ជួរដដែល", dur), at(n, "បន្ទាត់ថ្មី", dur), at(n, "Items ច្រើន", dur)
    r = between(flex(5, H=240, w=220), flex(5, H=240, w=220, wrap="wrap"), come(lt, tl, 1.1))
    to = big(img, come(lt, 0.0, 0.4), r)
    fr(img, to, (0, 0, 800, 100), HOT, come(lt, ts) * (1 - come(lt, tl - 0.1, 0.3)), 5)
    for i in (3, 4):
        fr(img, to, r[i], HOT, come(lt, tl + 1.1), 5)
    say(img, lt, [(tg, "Property", "flex-wrap", GOLD), (ts, "Same Line", "nowrap", SKY), (tl, "Or a New Line", "wrap", GOLD_HI), (tm, "For Many Items", "when they do not fit", GREEN)])
    finish(img)


WR = dict(n=5, w=0.3, h=0.36)


def s29(img, lt, dur):
    n = "29"
    title(img, "flex-wrap: 3 Values", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("No រ៉េប,", "រ៉េប និង", "រ៉េប Reverse")]
    td = at(n, "Default", dur)
    cards(img, lt, [("nowrap", "One line", dict(WR)), ("wrap", "New line below", dict(WR, wrap="wrap")), ("wrap-reverse", "New line above", dict(WR, wrap="wrap-reverse"))], ts, td)
    k = come(lt, td)
    if k > 0:
        ring(img, (60, 270, 645, 810), GOLD, k, 0, 5)
        tag_pill(img, 352, 875, "Default", 44, GOLD, k)
    finish(img)


def s30(img, lt, dur):
    n = "30"
    title(img, "flex-wrap: nowrap", 1)
    tl, ts = at(n, "ជួរដេកតែមួយ", dur), at(n, "បង្រួម", dur)
    r = between(flex(w=300, shrink=0), flex(w=300), come(lt, ts, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-wrap", "nowrap")]), W3],
           [("No រ៉េប", 0, "p01 v01", GREEN, "No Wrap", "flex-wrap: nowrap;"), ("ជួរដេកតែមួយ", 0, "", SKY, "Only One Row", "no new line"), ("បង្រួម", 0, "=p10 =v10", GOLD_HI, "The Items Shrink", "300px becomes 267px"), ("Flex-Shrink", 0, "", GREEN, "If flex-shrink allows it", "flex-shrink: 1;")])
    if lt < ts + 1.1:
        fr(img, to, (0, 0, 812, 100), HOT, come(lt, tl) * (1 - come(lt, ts - 0.1, 0.3)), 3)
    fr(img, to, (0, 0, 800, 100), HOT, come(lt, ts + 1.1), 5)
    finish(img)


def s31(img, lt, dur):
    n = "31"
    title(img, "flex-wrap: wrap", 1)
    tw_, tl = at(n, "ជា រ៉េប", dur), at(n, "បន្ទាត់ថ្មី", dur)
    r, to = wrapping(img, lt, tw_ + 0.6, flex(w=300), flex(w=300, wrap="wrap"))
    typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-wrap", "wrap")]), W3],
           [("រក្សាទំហំ", 0, "=p10 =v10", SKY, "Keep the Size", "300px"), ("Flex រ៉េប", 0, "p01", GOLD, "Property", "flex-wrap"), ("ជា រ៉េប", 0, "v01", GREEN, "Value", "wrap"), ("មិនមានចន្លោះ", 0, "", PINK, "Not enough space", "for 3 x 300px"), ("បន្ទាត់ថ្មី", 0, "", GOLD_HI, "New Line", "Box 3 moves down")])
    fr(img, to, r[2], HOT, come(lt, tl), 5)
    finish(img)


# ================================================================ 32-39 justify-content
def s32(img, lt, dur):
    n = "32"
    title(img, "8. justify-content", come(lt, 0.0, 0.4))
    tg, tm, tr, th = at(n, "Justify-Content", dur), at(n, "Main Axis", dur), at(n, "Flex-Direction", dur), at(n, "ទិសដេក", dur)
    st = lambda j: flex(H=240, just=j)
    r = between(between(st("flex-start"), st("center"), come(lt, tr, 0.9)), st("flex-end"), come(lt, th, 0.9))
    to = big(img, come(lt, 0.0, 0.4), r)
    arrow(img, to, (20, 150), (780, 150), come(lt, tm, 0.8))
    write(img, to(400, 192), "Main Axis", mono(46), INKY, come(lt, tm + 0.3))
    say(img, lt, [(tg, "Property", "justify-content", GOLD), (tm, "Main Axis", "the direction of the items", GOLD_HI), (tr, "flex-direction: row", "the main axis is horizontal", SKY), (th, "Left and Right", "តាមទិសដេក", GREEN)])
    finish(img)


JUST = ["flex-start", "center", "flex-end", "space-between", "space-around", "space-evenly"]


def s33(img, lt, dur):
    n = "33"
    title(img, "justify-content: 6 Values", come(lt, 0.0, 0.4))
    cards(img, lt, [(j, "", dict(just=j, w=0.18, h=0.5, align="center")) for j in JUST],
          [at(n, p, dur) for p in ("Flex-Start", "Center", "Flex-End", "Space-Between", "Space-Around", "Space-Evenly")], dur)
    finish(img)


def justify(img, lt, dur, n, val, old, t, cues):
    title(img, f"justify-content: {val}", 1)
    r = between(flex(just=old), flex(just=val), come(lt, t + 0.4, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("justify-content", val)])], cues)
    return r, to


def s34(img, lt, dur):
    n = "34"
    ts, tk = at(n, "ចាប់ផ្តើម", dur), at(n, "មិនមាន", dur)
    r, to = justify(img, lt, dur, n, "flex-start", "flex-start", 0, [("Flex-Start", 0, "p01 v01", GREEN, "Flex Start", "justify-content: flex-start;"), ("Default", 0, "", GOLD, "Default Value", "flex-start"), ("ចាប់ផ្តើម", 0, "", SKY, "Start of the Main Axis", "on the left"), ("មិនមាន", 0, "", GOLD_HI, "No Change", "the boxes stay in place")])
    fr(img, to, (0, 0, 360, 100), HOT, come(lt, ts), 5)
    arrow(img, to, (10, 150), (790, 150), come(lt, ts, 0.8))
    finish(img)


def s35(img, lt, dur):
    n = "35"
    t, tc = at(n, "Center", dur), at(n, "ចំកណ្ដាល", dur)
    r, to = justify(img, lt, dur, n, "center", "flex-start", t, [("Center", 0, "=p01 v01", GREEN, "Value", "center"), ("ចំកណ្ដាល", 0, "", GOLD_HI, "Center of the Main Axis", "ចំកណ្ដាល")])
    k = come(lt, max(tc, t + 1.5))
    dim(img, to(4, 50), to(216, 50), k, "220px", 1, 38)
    dim(img, to(584, 50), to(796, 50), k, "220px", 1, 38)
    finish(img)


def s36(img, lt, dur):
    n = "36"
    t, tr = at(n, "Flex-End", dur), at(n, "ខាងស្ដាំ", dur)
    r, to = justify(img, lt, dur, n, "flex-end", "center", t, [("Flex-End", 0, "=p01 v01", GREEN, "Value", "flex-end"), ("ចុងបញ្ចប់", 0, "", SKY, "End of the Main Axis", "the last side"), ("ខាងស្ដាំ", 0, "", GOLD_HI, "On the Right", "when the direction is row")])
    arrow(img, to, (10, 150), (790, 150), come(lt, at(n, "ចុងបញ្ចប់", dur), 0.8))
    fr(img, to, (440, 0, 360, 100), HOT, come(lt, tr), 5)
    finish(img)


def s37(img, lt, dur):
    n = "37"
    t, te, tn = at(n, "Space-Between", dur), at(n, "ស្មើៗ", dur), at(n, "ប៉ុន្តែ", dur)
    r, to = justify(img, lt, dur, n, "space-between", "flex-start", t, [("Space-Between", 0, "=p01 v01", GREEN, "Value", "space-between"), ("ស្មើៗ", 0, "", GOLD_HI, "Equal Space Between", "220px and 220px"), ("ប៉ុន្តែ", 0, "", PINK, "No Space at the Edges", "Box 1 and Box 3 touch the edges")])
    for x in (120, 460):
        dim(img, to(x + 4, 50), to(x + 216, 50), come(lt, max(te, t + 1.5)), "220px", 1, 38)
    fr(img, to, r[0], HOT, come(lt, tn), 0)
    fr(img, to, r[2], HOT, come(lt, tn), 0)
    finish(img)


def s38(img, lt, dur):
    n = "38"
    t, ta, tb, t2 = at(n, "Space-Around", dur), at(n, "ជុំវិញ", dur), at(n, "ចន្លោះរវាង", dur), at(n, "ពីរដង", dur)
    r, to = justify(img, lt, dur, n, "space-around", "space-between", t, [("Space-Around", 0, "=p01 v01", GREEN, "Value", "space-around"), ("ជុំវិញ", 0, "", SKY, "Space Around Each Item", "the same on both sides"), ("ចន្លោះរវាង", 0, "", GOLD_HI, "Between: 2x", "the middle spaces are bigger"), ("ពីរដង", 0, "", GOLD_HI, "Two Times", "edge = 1x, between = 2x")])
    e = 440 / 6
    k1, k2 = come(lt, max(ta, t + 1.6)), come(lt, tb)
    for x, w, s, k in ((0, e, "1x", k1), (800 - e, e, "1x", k1), (e + 120, 2 * e, "2x", k2), (3 * e + 240, 2 * e, "2x", k2)):
        dim(img, to(x + 5, 50), to(x + w - 5, 50), k, s, 1, 40)
    finish(img)


def s39(img, lt, dur):
    n = "39"
    t, te = at(n, "Space-Evenly", dur), at(n, "ស្មើៗ", dur)
    r, to = justify(img, lt, dur, n, "space-evenly", "space-around", t, [("Space-Evenly", 0, "=p01 v01", GREEN, "Value", "space-evenly"), ("ស្មើៗ", 0, "", GOLD_HI, "All Spaces are Equal", "110px everywhere"), ("ទាំងនៅគែម", 0, "", SKY, "Edges and Between", "the same size")])
    for i in range(4):
        x = i * 230
        dim(img, to(x + 4, 50), to(x + 106, 50), come(lt, max(te, t + 1.6) + i * 0.15), "1x", 1, 40)
    finish(img)


# ================================================================ 40-44 align-items
def s40(img, lt, dur):
    n = "40"
    title(img, "9. align-items", come(lt, 0.0, 0.4))
    tg, tc, tr, tv = at(n, "Align-Items", dur), at(n, "Cross Axis", dur), at(n, "Flex-Direction", dur), at(n, "ទិសឈរ", dur)
    st = lambda j: flex(H=240, h=80, align=j)
    r = between(between(st("flex-start"), st("center"), come(lt, tr, 0.9)), st("flex-end"), come(lt, tv, 0.9))
    to = big(img, come(lt, 0.0, 0.4), r)
    arrow(img, to, (430, 12), (430, 228), come(lt, tc, 0.8))
    write(img, to(455, 120), "Cross Axis", mono(46), INKY, come(lt, tc + 0.3), "lm")
    say(img, lt, [(tg, "Property", "align-items", GOLD), (tc, "Cross Axis", "crosses the main axis", GOLD_HI), (tr, "flex-direction: row", "the cross axis is vertical", SKY), (tv, "Up and Down", "តាមទិសឈរ", GREEN)])
    finish(img)


def s41(img, lt, dur):
    n = "41"
    title(img, "Give the Parent a Height", 1)
    th, tp, tv = at(n, "ហៃ", dur), at(n, "Parent Container", dur), at(n, "មានកន្លែង", dur)
    H = round(100 + 300 * come(lt, tp, 1.0), 2)
    ex = [q._replace(x=q.x + OX, y=q.y + OY) for q in free_space(1, 10, 780, 270, 115, 40)] if lt >= tv and H > 395 else []
    to = small(img, come(lt, 0.0, 0.4), flex(H=100), H, extra=ex)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("height", "400px")])], [("ហៃ", 0, "p01 v01", GREEN, "Height", "height: 400px;"), ("Parent Container", 0, "s0", SKY, "On the Parent", "100px becomes 400px"), ("មានកន្លែង", 0, "", GOLD_HI, "Space to Move", "up and down")])
    dim(img, to(560, 6), to(560, 394), come(lt, tp + 0.9) * (1 - come(lt, tv - 0.1, 0.3)), "400px", 1, 40)
    finish(img)


def s42(img, lt, dur):
    n = "42"
    title(img, "align-items: flex-start or stretch", 1)
    ts, tt, td, th = at(n, "Flex-Start", dur), at(n, "ផ្នែកដើម", dur), at(n, "Default", dur), at(n, "Stretch", dur)
    W, H = 284, 132
    pn = lambda r: els(r, W, H, 18, 14, ts=18)
    fs, sr = flex(W=W, H=H, w=70, h=52), flex(W=W, H=H, w=70, h=52, align="stretch")
    a, b = L8.two(img, lt, come(lt, 0.0, 0.4), [("align-items: flex-start", pn(fs), ts, GREEN), ("align-items: stretch", pn(sr), td, GOLD)])
    fr(img, at_parent(a, 18, 14), (0, 0, 210, 52), HOT, come(lt, tt) * (1 - come(lt, td, 0.3)), 5)
    fr(img, at_parent(b, 18, 14), (0, 0, 210, H), HOT, come(lt, th + 0.3), 5)
    say(img, lt, [(ts, "Flex Start", "align-items: flex-start;", GREEN), (tt, "Start of the Cross Axis", "at the top", SKY), (td, "Default: stretch", "fills the height", GOLD_HI), (at(n, "មិនបានកំណត់", dur), "Only without a Height", "the boxes have no height in CSS", PINK)])
    finish(img)


def align(img, lt, dur, n, val, old, t, cues):
    title(img, f"align-items: {val}", 1)
    r = between(flex(H=400, align=old), flex(H=400, align=val), come(lt, t + 0.4, 1.1))
    to = small(img, come(lt, 0.0, 0.4), r, 400)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("height", "400px"), ("align-items", val)])], cues)
    return r, to


def s43(img, lt, dur):
    n = "43"
    t, tc = at(n, "Center", dur), at(n, "ចំកណ្ដាល", dur)
    r, to = align(img, lt, dur, n, "center", "flex-start", t, [("Center", 0, "p02 v02", GREEN, "Value", "center"), ("ចំកណ្ដាល", 0, "", GOLD_HI, "Vertical Center", "the same space above and below")])
    k = come(lt, max(tc, t + 1.5))
    dim(img, to(180, 5), to(180, 145), k, "150px", 1, 38)
    dim(img, to(180, 255), to(180, 395), k, "150px", 1, 38)
    finish(img)


def s44(img, lt, dur):
    n = "44"
    t, tb = at(n, "Flex-End", dur), at(n, "ខាងក្រោម", dur)
    r, to = align(img, lt, dur, n, "flex-end", "center", t, [("Flex-End", 0, "=p02 v02", GREEN, "Value", "flex-end"), ("ចុងបញ្ចប់", 0, "", SKY, "End of the Cross Axis", "the last side"), ("ខាងក្រោម", 0, "", GOLD_HI, "At the Bottom", "when the direction is row")])
    arrow(img, to, (450, 12), (450, 388), come(lt, at(n, "ចុងបញ្ចប់", dur), 0.8))
    fr(img, to, (0, 300, 360, 100), HOT, come(lt, tb), 5)
    finish(img)


# ================================================================ 45-47 gap
def s45(img, lt, dur):
    n = "45"
    title(img, "10. gap", come(lt, 0.0, 0.4))
    tg, tp, ts = at(n, "Gap", dur), at(n, "Property", dur), at(n, "ចន្លោះ", dur)
    r = between(flex(H=240, w=180), flex(H=240, w=180, gap=(0, 60)), come(lt, ts, 1.0))
    to = big(img, come(lt, 0.0, 0.4), r)
    for i in (1, 2):
        dim(img, to(r[i][0] - 57, 50), to(r[i][0] - 3, 50), come(lt, ts + 1.0), "gap", 1, 42)
    say(img, lt, [(tp, "Property", "gap", GOLD), (ts, "Space Between Items", "ចន្លោះរវាង Items", GOLD_HI)])
    finish(img)


GP = (OX, OY)


def s46(img, lt, dur):
    n = "46"
    title(img, "gap: 10px", 1)
    tv, ts = at(n, "10 Pixel", dur), at(n, "ចន្លោះ", dur)
    r = between(flex(), flex(gap=(10, 10)), come(lt, tv + 0.4, 0.9))
    to = small(img, come(lt, 0.0, 0.4), r, sc=1.6, ts=28)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("gap", "10px")])], [("Gap", 0, "p01", GOLD, "Property", "gap"), ("10 Pixel", 0, "v01", GREEN, "Value", "10px"), ("ចន្លោះ", 0, "", GOLD_HI, "10px Between the Boxes", "every space is the same")])
    k = come(lt, max(ts, tv + 1.4))
    for x in (125, 255):
        arrow(img, to, (x, 165), (x, 108), k)
        write(img, to(x, 185), "10px", mono(40), INKY, k)
    finish(img)


def s47(img, lt, dur):
    n = "47"
    title(img, "gap: 10px 30px", 1)
    t0, t1, t2 = at(n, "10 Pixel", dur), at(n, "តម្លៃទីមួយ", dur), at(n, "តម្លៃទីពីរ", dur)
    r = between(flex(5, 430, 200, wrap="wrap"), flex(5, 430, 210, wrap="wrap", gap=(10, 30)), come(lt, t0 + 0.4, 1.0))
    a, b = 1 if t1 <= lt < t2 else 0, 1 if lt >= t2 else 0
    ex = [E(OX, OY + 100, 420, 10, RED)] * a + [E(OX + 120 + i * 150, OY + j * 110, 30, 100, RED) for i in range(2) for j in range(2)] * b
    to = small(img, come(lt, 0.0, 0.4), r, 200 + 10 * come(lt, t0 + 0.4, 1.0), 430, 1.6, ex, ts=28)
    typing(img, lt, dur, n, [(".parent", [FLEX, ("flex-wrap", "wrap"), ("width", "430px"), ("height", "auto"), ("gap", "10px 30px")])],
           [("Gap", 0, "p04", GOLD, "Property", "gap"), ("10 Pixel", 0, "v04", GREEN, "Two Values", "10px 30px"), ("តម្លៃទីមួយ", 0, "v04", GOLD_HI, "Row Gap: 10px", "between the rows"), ("តម្លៃទីពីរ", 0, "v04", GOLD_HI, "Column Gap: 30px", "between the columns")], 50)
    if a:
        write(img, to(210, 245), "row gap 10px", mono(44), RED, come(lt, t1))
    if b:
        write(img, to(210, 245), "column gap 30px", mono(44), RED, come(lt, t2))
    finish(img)


# ================================================================ 48-49 summary, end
def s48(img, lt, dur):
    n = "48"
    title(img, "Flexbox Summary", come(lt, 0.0, 0.4))
    q = dict(w=0.22, h=0.42)
    items = [("display: flex", dict(q)), ("flex-basis", dict(q, basis=None)), ("flex-direction", dict(w=0.4, h=0.28, dir="column")), ("flex-flow", dict(n=4, w=0.4, h=0.36, wrap="wrap")),
             ("flex-grow", dict(q, grow={0: 1})), ("flex-shrink", dict(w=0.5, h=0.42)), ("flex-wrap", dict(WR, wrap="wrap")), ("justify-content", dict(q, just="space-between")),
             ("align-items", dict(q, align="center")), ("gap", dict(q, gap=(8, 14)))]
    items[1][1]["basis"] = {1: 80}
    cards(img, lt, [(a, "", b) for a, b in items], [at(n, p, dur) for p in ("Flex Container", "Flex-Basis", "Flex-Direction", "Flex-Flow", "Flex-Grow", "Flex-Shrink", "Flex រ៉េប", "Justify-Content", "Align-Items", "Gap")], dur)
    finish(img)


def site(p, w):
    """A web site made with flexbox; p 0..1 = plain stacked elements -> the finished layout."""
    p = round(float(p), 3)
    g = (w - 40 - 2 * 14) / 3
    cards_ = between([(20, 104 + i * 32, 150, 28) for i in range(3)], [(20 + i * (g + 14), 112, g, 74) for i in range(3)], p)
    nav = between([(12 + i * 62, 5, 58, 18) for i in range(3)], [(w - 200 + i * 64, 5, 58, 18) for i in range(3)], p)
    e = [E(0, 0, w, 28, PURPLE)] + [E(*q, None, text=s, ts=12, tc=WHITE) for q, s in zip(nav, ("Home", "Lessons", "Contact"))]
    if p > 0.9:
        e.append(E(14, 5, 70, 18, None, text="My Website", ts=12, tc=WHITE, wt=700))
    e += [E(20, 38, tw("Welcome", 28), 36, None, text="Welcome", ts=28, wt=700), E(20, 80, 250, 7, (190, 198, 216), rad=(3,) * 4), E(20, 93, 180, 7, (190, 198, 216), rad=(3,) * 4)]
    e += [E(*q, COL[i], rad=(6 * p,) * 4, text=("HTML", "CSS", "JavaScript")[i], ts=17, tc=NAVY) for i, q in enumerate(cards_)]
    return e + [btn(20, 201, 104, 26, "Start now", ts=13)]


def s49(img, lt, dur):
    n = "49"
    tl, tt, tb, te = at(n, "ឡេអៅ", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Flexbox Layout", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 890)
        web(img, box, k, 2.5, site(come(lt, tl, 1.4), size_of(box, 2.5)[0]), PAGE, "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
