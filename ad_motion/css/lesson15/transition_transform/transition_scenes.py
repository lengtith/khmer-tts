"""CSS Transition & Transform (CSS lesson 15, part `transition_transform`, Seksaa Tech): motion style 1 `clean`, same look as the
keyframes part (helpers reused). 16:9 only. One function per script line, s00..s32; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
The box follows hov(): the real duration, delay and timing function of the CSS, so the picture is what the code does.
"""
import json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "keyframes")]
from PIL import Image, ImageDraw  # noqa: E402
import keyframes_scenes as KS  # noqa: E402
from keyframes_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, FULL, PAGE, E, C, L2, L4,  # noqa: E402,F401
                              background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill, end_card,
                              web, tile, title, say, size_of, A, B, path, mouse, word, ease, mix, rule, css, graph, FUNCS, EL, ER, INK, GRAY, RAIL)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 1.0 for i in range(33)}
HOLDS.update({"04": 1.8, "05": 1.4, "07": 1.4, "17": 3.6, "18": 1.6, "19": 3.4, "20": 1.6, "23": 1.6, "24": 1.8, "25": 3.4, "27": 1.8, "28": 1.6,
              "29": 1.6, "30": 2.4, "31": 1.4, "32": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
RED, BLUE = (255, 0, 0), (0, 0, 255)                         # the CSS colours of the code


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def typing(img, lt, dur, n, rows, cues, size=48, box=A, k=None):
    """CSS typed as the voice names it (see keyframes_scenes.typing, with the cues of this script)."""
    ts, a = [at(n, q[0], dur, q[1]) if isinstance(q, tuple) else at(n, q, dur) if isinstance(q, str) else q for q, *_ in cues], {}
    for (_, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = css(img, box, come(lt, 0.0, 0.4) if k is None else k, rows, size, a)
    for j, ((_, parts, col, *_), t) in enumerate(zip(cues, ts)):
        gone = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split() if p.strip("=") in b]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - gone), 6, 4)
    say(img, lt, [(t, big, sm, col) for (_, _, col, big, sm), t in zip(cues, ts) if big])
    return b


# ---------------------------------------------------------------- the box and the transition, as the browser runs it
def hov(lt, spans, fn="ease-in-out", dur=0.5, delay=0.3):
    """How far the hover style is reached (0..1). spans = [(mouse in, mouse out)]; dur 0 = no transition: it jumps."""
    v = 0.0
    for a, b in spans:
        for t, up in ((a, 1), (b, 0)):
            if lt >= t:
                x = (lt - t - delay) / dur if dur else 1.0
                q = ease(fn, x)
                v = q if up else 1 - q
    return v


def loops(t0, t1, on=1.9, off=1.5):
    out, t = [], t0
    while t < t1:
        out.append((t, t + on))
        t += on + off
    return out


SC = 0.9                                                     # page beside the code: 838 x 572 CSS px
CX, CY = 419, 286                                            # centre of the page
M_IN, M_OUT = (450, 325), (665, 480)                         # the mouse on the box / beside it


def sq(img, x, y, size, ang=0.0, col=RED, k=1.0, line=0):
    """Square around (x, y) in picture px, turned by ang degrees clockwise (CSS). line > 0 = only a frame."""
    if k <= 0 or size <= 0:
        return
    r, q = size * 0.75 + 4, 3
    ox, oy = int(x - r), int(y - r)
    n = int(2 * r) + 3
    lay = Image.new("RGBA", (n * q, n * q), tuple(col) + (0,))
    a, h = math.radians(ang), size / 2
    pts = [((x - ox + u * h * math.cos(a) - v * h * math.sin(a)) * q, (y - oy + u * h * math.sin(a) + v * h * math.cos(a)) * q) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d = ImageDraw.Draw(lay)
    if line:
        d.line(pts + pts[:2], fill=tuple(col) + (255,), width=line * q, joint="curve")
    else:
        d.polygon(pts, fill=tuple(col) + (255,))
    L4.paste_alpha(img, lay.resize((n, n), Image.LANCZOS), (ox, oy), min(1.0, k))


def look(h, size=200, scale=1.0, ang=0.0, dx=0.0, dy=0.0, col=BLUE):
    """The box at h of its hover style: centre offset, size (CSS px), angle, colour."""
    return dx * h, dy * h, (200 + (size - 200) * h) * (1 + (scale - 1) * h), ang * h, mix(RED, col, h)


def stage(img, k, st, ghost=False):
    """Browser beside the code, the box in the middle (flexbox)."""
    to = web(img, B, k, SC, [], PAGE)
    x, y, s, a, c = st
    sq(img, *to(CX, CY), 0, 0) if s <= 0 else None
    u, v = to(0, 0)
    sq(img, u + (CX + x) * SC, v + (CY + y) * SC, s * SC, a, c, k)
    if ghost:
        sq(img, u + CX * SC, v + CY * SC, 200 * SC, 0, GRAY, k, 4)
    return to


def tip_of(lt, spans, a=M_IN, b=M_OUT):
    mv = []
    for t0, t1 in spans:
        mv += [(t0 - 0.22, a), (t1 - 0.2, b)]
    return path(lt, b, *mv)


def live(img, lt, k, spans, end, ghost=False, **tr):
    """Browser with the mouse that goes over the box; tr = fn, dur, delay of the transition."""
    h = hov(lt, spans, **tr)
    to = stage(img, k, look(h, **end), ghost)
    mouse(img, to, tip_of(lt, spans), k)
    return to


def tile_box(img, bx, k, cx, cy, size, ang=0.0, col=RED):
    """Tile with a box; cx, cy, size in picture px from the middle of the tile."""
    tile(img, bx, k, 1.0, [])
    sq(img, (bx[0] + bx[2]) / 2 + cx, (bx[1] + bx[3]) / 2 + cy, size, ang, col, k)


BIG = {"size": 300}
FOUR = ("transition-property", "transition-duration", "transition-delay", "transition-timing-function")
D4 = ("What will move", "How long it takes", "Wait before the start", "Speed from start to end")
SIZE = [("width", "200px"), ("height", "200px"), ("background", "red")]
HOVER = [("width", "300px"), ("height", "300px"), ("background", "blue")]
SHORT = ("transition", "all 0.5s ease-in-out 0.3s")


# ================================================================ 00-02 the idea
def site(t, w):
    """A small web site, 225 CSS px high; the mouse goes over the button and the cards. Returns elements and the mouse."""
    P = 8.0
    t = float(t) % P
    cw = (w - 26 * 2 - 2 * 16) / 3
    cards = [26 + i * (cw + 16) for i in range(3)]
    stops = [(0.3, (120, 92))] + [(2.3 + i * 1.7, (cards[i] + cw * 0.72, 178)) for i in range(3)]
    tip = path(t, (cards[2] + cw * 0.72, 178), *stops)
    H = lambda a, b: ease("ease", (t - a - 0.4) / 0.4) * (1 - ease("ease", (t - b - 0.15) / 0.4))
    q = H(0.3, 2.3)
    out = [E(0, 0, w, 34, PURPLE), word(18, 23, "My Website", 16, WHITE, 700)]
    out += [word(w - 270 + i * 88, 22, s, 15, WHITE, 600) for i, s in enumerate(("Home", "Lessons", "Contact"))]
    out.append(word(w - 250, 92, "Learn CSS", 34, INK, 700))
    g = 6 * q
    out.append(E(round(26 - g, 2), round(62 - g / 2, 2), round(150 + 2 * g, 2), round(42 + g, 2), mix((236, 84, 140), (92, 70, 214), q), rad=(21,) * 4,
                 sh=(0, 3 + 3 * q, 8 + 6 * q, (80, 30, 100, 0.4)), text="Start now", ts=round(18 + q, 2), tc=WHITE, wt=700))
    for i, (x, s, c) in enumerate(zip(cards, ("HTML", "CSS", "JavaScript"), ((255, 165, 0), (60, 130, 240), (26, 170, 160)))):
        v = H(2.3, 4.0) if i == 0 else H(4.0, 5.7) if i == 1 else (H(5.7, 8.2) if t > 1 else 1 - ease("ease", (t - 0.45) / 0.4))
        y = round(132 - 9 * v, 2)
        out += [E(round(x, 2), y, round(cw, 2), 74, WHITE, rad=(10,) * 4, bd=1.5, bdc=(205, 214, 232), sh=(0, 3 + 6 * v, 6 + 12 * v, (30, 40, 90, 0.28))),
                E(round(x + 12, 2), y + 12, 30, 30, c, rad=(7,) * 4), word(x + 52, y + 33, s, 17, INK, 700), E(round(x + 12, 2), y + 54, round(cw - 24, 2), 7, (222, 228, 240), rad=(3,) * 4)]
    return out, tip


def show_site(img, box, sc, k, t, url="index.html"):
    els, tip = site(t, size_of(box, sc)[0])
    to = web(img, box, k, sc, els, PAGE, url)
    mouse(img, to, tip, k)


def s00(img, lt, dur):
    """Everything is on screen from frame 0."""
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១៥ · Lesson 15", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Transition & Transform", 92, WHITE)
    txt(img, (S.W / 2, 296), "Smooth changes for your website", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    show_site(img, (660, 375, 1800, 880), 1.95, 1, lt)
    finish(img)


def two_cards(img, k, names, on, y0=245):
    """Two cards with a tile each; returns the tiles."""
    out = []
    for i, s in enumerate(names):
        x = 80 + i * 890
        card(img, (x, y0, x + 870, 815), k, GOLD if on == i else WHITE, glow=1.0 if on == i else 0.0)
        write(img, (x + 435, y0 + 52), s, mono(50), GOLD_HI if i else SKY, k)
        out.append((x + 48, y0 + 100, x + 822, 790))
    return out


def s01(img, lt, dur):
    n = "01"
    title(img, "2 Topics of This Lesson", 1)
    t1, t2, a, b, c = at(n, "Transition", dur), at(n, "Transform", dur), at(n, "ប្ដូរទំហំ", dur), at(n, "បង្វិល", dur), at(n, "ផ្លាស់ទី", dur)
    k = come(lt, 0.0, 0.4)
    u, v = two_cards(img, k, ("1. transition", "2. transform"), 0 if t1 <= lt < t2 else 1 if lt >= t2 else None)
    h = hov(lt, loops(0.4, dur + 9, 1.5, 1.5), dur=0.7, delay=0)
    tile_box(img, u, k, 0, 0, 180 + 90 * h, 0, mix(RED, BLUE, h))
    q, r, m = come(lt, a, 0.6), come(lt, b, 0.6), come(lt, c, 0.6)
    tile_box(img, v, k, -110 + 220 * m, 0, 170 + 75 * q, 45 * r, (92, 70, 214))
    say(img, lt, [(t1, "Smooth Changes", "transition", SKY), (a, "Change the Size", "scale", GOLD_HI), (b, "Turn", "rotate", GOLD_HI), (c, "Move", "translate", GOLD_HI)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "1. transition", 1)
    t0, ts, th = at(n, "Transition", dur), at(n, "រលូន", dur), at(n, "Hover", dur)
    k = come(lt, 0.0, 0.4)
    bx = two_cards(img, k, ("no transition", "transition"), 1 if lt >= t0 else None)
    spans = loops(0.8, dur + 9, 1.6, 1.4)
    for i, r in enumerate(bx):
        h = hov(lt, spans, dur=0.0 if i == 0 else 0.8, delay=0)
        tile_box(img, r, k, 0, 0, 240, 0, mix(RED, BLUE, h))
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        mouse(img, lambda x, y, cx=cx, cy=cy: (cx + x, cy + y), tip_of(lt, spans, (35, 35), (230, 120)), k)
    say(img, lt, [(t0, "CSS Property", "transition", GOLD_HI), (ts, "The Style Changes Smoothly", "ផ្លាស់ប្ដូរដោយរលូន", GREEN), (th, "When the Mouse Is on It", ":hover", SKY)])
    finish(img)


# ================================================================ 03-06 the box, the problem, the solution
def s03(img, lt, dur):
    n = "03"
    title(img, "HTML and CSS", 1)
    td, tb, tw, th, tr = at(n, "Div", dur), at(n, "Class", dur), at(n, "ទទឹង", dur), at(n, "កម្ពស់", dur), at(n, "Background", dur)
    k = come(lt, 0.0, 0.4)
    g1, g2 = come(lt, td, 0.6), come(lt, tb, 0.6)
    (row,) = L2.ed(img, (60, 250, 1040, 420), k, "index.html", [[("<div", SKY, g1), (" class=", GOLD, g2), ('"box"', GREEN, g2), ("></div>", SKY, g1)]], 48)
    b = css(img, (60, 445, 1040, 830), k, rule(".box", SIZE), 46, {"p00": come(lt, tw), "v00": come(lt, tw), "p01": come(lt, th), "v01": come(lt, th), "p02": come(lt, tr), "v02": come(lt, tr)})
    ring(img, union(row), SKY, come(lt, td + 0.3) * (1 - come(lt, tb, 0.3)), 6, 4)
    ring(img, union(row[1:3]), GREEN, come(lt, tb + 0.3) * (1 - come(lt, tw, 0.3)), 6, 4)
    for t, e, j in ((tw, th, 0), (th, tr, 1), (tr, dur + 9, 2)):
        ring(img, union([b[f"p0{j}"], b[f"v0{j}"]]), GREEN, come(lt, t + 0.3) * (1 - come(lt, e, 0.3)), 6, 4)
    to = web(img, B, k, SC, [], PAGE)                        # no flexbox yet: the box is in the corner (body margin 8px)
    p = to(108, 108)
    w, h = 200 * float(come(lt, tw, 0.6)), 200 * float(come(lt, th, 0.6))
    if w > 1:
        q0, q1 = to(8, 8), to(8 + w, 8 + h)
        L4.shape(img, k * (1 - come(lt, tr, 0.4)), lambda d: d.rectangle((*q0, *q1), outline=GRAY + (255,), width=4))
    sq(img, *p, 200 * SC, 0, RED, come(lt, tr, 0.5))
    write(img, to(108, 245), "width: 200px", mono(34), INKY, come(lt, tw))
    write(img, to(230, 108), "height: 200px", mono(34), INKY, come(lt, th), "lm")
    say(img, lt, [(td, "One <div>", "index.html", SKY), (tb, "Its Class Name", 'class="box"', GREEN), (tw, "Width and Height", "200px", GOLD_HI), (tr, "Red Background", "background: red;", PINK)])
    finish(img)


BODY = [("display", "flex"), ("justify-content", "center"), ("align-items", "center"), ("height", "100vh")]


def s04(img, lt, dur):
    n = "04"
    title(img, "Center the Box, Then Hover", 1)
    tf, tc, th, tw, tb = at(n, "Flexbox", dur), at(n, "ដើម្បីដាក់", dur), at(n, "Hover", dur), at(n, "ទទឹង", dur), at(n, "ហើយ Background", dur)
    k = come(lt, 0.0, 0.4)
    m = float(come(lt, tc, 0.9))
    spans = [(tb + 1.3, dur + 9)]
    h = hov(lt, spans, dur=0, delay=0)
    x, y, s, a, c = look(h, **BIG)
    to = stage(img, k, (x + (108 - CX) * (1 - m), y + (108 - CY) * (1 - m), s, a, c))
    mouse(img, to, tip_of(lt, spans), k * come(lt, th))
    if h:
        write(img, to(CX, 480), "300px", mono(38), INKY)
    typing(img, lt, dur, n, rule("body", BODY, 0) + rule(".box:hover", HOVER, 1),
           [("Flexbox", "p00 v00", GREEN, "Flexbox", "display: flex;"), ("ដើម្បីដាក់", "p01 v01 p02 v02 p03 v03", GREEN, "The Middle of the Page", "ចំកណ្ដាលអេក្រង់"),
            ("Hover", "s1", SKY, "On Hover", ".box:hover"), ("ទទឹង", "p10 v10 p11 v11", GREEN, "Width and Height", "300px"), ("ហើយ Background", "p12 v12", GREEN, "Blue Background", "background: blue;")], 40)
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "The Box Jumps", 1)
    t0, tj, tq = at(n, "សាកល្បង", dur), at(n, "ភ្លាមៗ", dur), at(n, "ដូច្នេះ", dur)
    live(img, lt, 1.0, loops(max(0.6, t0), dur + 9, 1.5, 1.3), BIG, dur=0, delay=0)
    css(img, A, 1.0, rule(".box", SIZE, 0) + rule(".box:hover", HOVER, 1), 42)
    say(img, lt, [(t0, "Try the Hover", ".box:hover", SKY), (tj, "It Changes at Once", "ប្ដូរភ្លាមៗ", PINK), (tq, "How to Make It Smooth?", "ប្ដូរបន្តិចម្ដងៗ", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "The Solution: transition", 1)
    t0, td, ts = at(n, "Transition", dur), at(n, "រយៈពេល", dur), at(n, "របៀប", dur)
    k = come(lt, 0.0, 0.4)
    bx = two_cards(img, k, ("before", "after"), 1 if lt >= t0 else 0)
    P, a = 3.4, 0.5                                          # one round: 0.7 s wait, 1.2 s of change
    t = max(0.0, lt - a) % P
    u = min(1.0, t / 2.6)
    for i, r in enumerate(bx):
        f = (lambda z: 1.0 if z >= 0.27 else 0.0) if i == 0 else (lambda z: ease("ease-in-out", (z - 0.27) / 0.46))
        h = f(u)
        tile(img, r, k, 1.0, [])
        cy = (r[1] + r[3]) / 2
        sq(img, r[0] + 190, cy, 170 + 85 * h, 0, mix(RED, BLUE, h), k)
        x0, x1, y0, y1 = r[0] + 400, r[2] - 50, r[1] + 80, r[3] - 80
        Q = lambda z: (x0 + (x1 - x0) * z, y1 - (y1 - y0) * f(z))

        def d_(d):
            d.line((x0, y0 - 20, x0, y1 + 10, x1, y1 + 10), fill=GRAY + (255,), width=4)
            d.line([Q(j / 120) for j in range(121)], fill=INKY + (255,), width=8, joint="curve")
            x, y = Q(u)
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=HOT + (255,), outline=INK + (255,), width=3)
        L4.shape(img, k, d_)
        txt(img, ((x0 + x1) / 2, y1 + 42), "Time", 32, INK, k)
        txt(img, ((x0 + x1) / 2, y0 - 40), "Size", 32, INK, k)
    say(img, lt, [(t0, "Use transition", "CSS Property", GOLD_HI), (td, "How Long It Takes", "រយៈពេល", SKY), (ts, "How the Style Changes", "របៀបផ្លាស់ប្ដូរ", GREEN)])
    finish(img)


# ================================================================ 07-11 the four properties
def s07(img, lt, dur):
    n = "07"
    title(img, "4 Transition Properties", 1)
    ts = [at(n, p, dur) for p in ("Transition-property", "Transition-duration", "Transition-delay", "Transition-timing-function")]
    te = at(n, "ឥឡូវនេះ", dur)
    k = come(lt, 0.0, 0.4)
    for j, s in enumerate(FOUR):
        x, y = 75 + (j % 2) * 895, 260 + (j // 2) * 280
        end = ts[j + 1] if j < 3 else te
        on = ts[j] <= lt < end
        kk = max(0.45 * k, come(lt, ts[j]))
        card(img, (x, y, x + 875, y + 255), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 62, y + 128), str(j + 1), mono(70), SKY, kk)
        write(img, (x + 125, y + 95), s, mono(44), GOLD_HI, kk, "lm")
        txt(img, (x + 125, y + 170), D4[j], 42, WHITE, kk, "lm", "Medium")
    say(img, lt, [(at(n, "ចំនួនបួន", dur), "4 Properties", "for one smooth change", GOLD_HI), (te, "One by One", "ម្ដងមួយៗ", GREEN)])
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "1. transition-property", 1)
    t0, ts, td, ta, te = at(n, "Transition-property", dur), [at(n, p, dur) for p in ("Background-color", "វីត", "ហៃ")], at(n, "Default", dur), at(n, "All", dur), at(n, "មានន័យថា", dur)
    k = come(lt, 0.0, 0.4)
    al = lt >= ta
    V = lambda s, x, e: [(s, "    " + x, GREEN), (s, e, SOFT)]
    head = [[("s0", ".box", SKY), ("s0", " {", SOFT)], [("p", "  transition-property", GOLD), ("p", ":", SOFT)]]
    rows = head + ([V("all", "all", ";"), [], []] if al else [V("v0", "background-color", ","), V("v1", "width", ","), V("v2", "height", ";")]) + [[("s0", "}", SOFT)]]
    b = css(img, A, k, rows, 52, {"v0": come(lt, ts[0]), "v1": come(lt, ts[1]), "v2": come(lt, ts[2]), "all": come(lt, ta, 0.4)})
    ring(img, b["p"], GOLD, come(lt, t0) * (1 - come(lt, ts[0], 0.3)), 6, 4)
    if al:
        ring(img, b["all"], GREEN, come(lt, ta + 0.2), 6, 4)
    else:
        for j in range(3):
            ring(img, b[f"v{j}"], GREEN, come(lt, ts[j] + 0.2) * (1 - come(lt, (ts + [td])[j + 1], 0.3)), 6, 4)
    for j, s in enumerate(("background-color", "width", "height")):
        y = 250 + j * 196
        on = al or ts[j] <= lt < (ts + [td])[j + 1]
        kk = max(0.45 * k, come(lt, ts[j]))
        card(img, (1080, y, 1860, y + 182), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (1110, y + 91), s, mono(40), GOLD_HI, kk, "lm")
        h = hov(lt, loops(ts[j] + 0.2, dur + 9, 0.9, 0.9), dur=0.6, delay=0)
        w_, h_ = 80 + 110 * h * (j == 1), 60 + 70 * h * (j == 2)
        tile(img, (1560, y + 16, 1840, y + 166), kk, 1.0, [E(round(140 - w_ / 2, 2), round(75 - h_ / 2, 2), round(w_, 2), round(h_, 2), mix(RED, BLUE, h if j == 0 else 0))])
    say(img, lt, [(t0, "What Will Move?", "transition-property", GOLD_HI), (ts[0], "Choose the Properties", "background-color, width, height", GREEN), (td, "Default Value", "all", SKY), (te, "Every Property That Can Move", "គ្រប់ Property", GREEN)])
    finish(img)


TL0, TL1 = 330, 1590                                         # time line on the wide page (picture px)


def line_x(img, k, y, p, stops):
    """Time line with the time now at p (0..1); stops = [(place, label)]."""
    X = lambda q: TL0 + (TL1 - TL0) * q

    def d_(d):
        d.line((TL0, y, TL1, y), fill=RAIL + (255,), width=12)
        if p > 0:
            d.line((TL0, y, X(p), y), fill=HOT + (255,), width=12)
        for q, _ in stops:
            d.ellipse((X(q) - 13, y - 13, X(q) + 13, y + 13), fill=WHITE + (255,), outline=INK + (255,), width=4)
        d.ellipse((X(p) - 24, y - 24, X(p) + 24, y + 24), fill=(255, 224, 178, 255), outline=HOT + (255,), width=6)
    L4.shape(img, k, d_)
    for q, s in stops:
        write(img, (X(q), y + 62), s, mono(40), INKY, k)


def s09(img, lt, dur):
    n = "09"
    title(img, "2. transition-duration", 1)
    t0, te, tu, ts, tm, tq = at(n, "រយៈពេល", dur), at(n, "ឧទាហរណ៍", dur), at(n, "យើងអាចប្រើឯកតា", dur), at(n, "Seconds", dur), at(n, "Milliseconds", dur), at(n, "មួយវិនាទី", dur)
    k = come(lt, 0.0, 0.4)
    a = k * (1 - come(lt, tu - 0.3, 0.3))
    if lt < tu:
        web(img, FULL, k, 1.0, [], PAGE)
        p = min(1.0, max(0.0, lt - 0.8) % 1.9 / 0.5)         # the real half second, again and again
        write(img, (960, 385), "transition-duration: 0.5s;", mono(56), INKY, a)
        x = TL0 + (TL1 - TL0) * p
        sq(img, x, 545, 90 + 45 * p, 0, mix(RED, BLUE, p), a)
        line_x(img, a, 670, p, [(0, "0ms"), (1, "500ms")])
    else:
        for x, u, name, v, t, col in ((80, "s", "Seconds", "1s", ts, SKY), (1050, "ms", "Milliseconds", "1000ms", tm, GOLD_HI)):
            kk = max(0.45 * come(lt, tu, 0.4), come(lt, t))
            on = t <= lt < (tm if t == ts else tq) or lt >= tq
            card(img, (x, 260, x + 790, 810), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
            write(img, (x + 395, 385), u, mono(130), col, kk)
            txt(img, (x + 395, 520), name, 60, WHITE, kk)
            write(img, (x + 395, 690), v, mono(100), GREEN, come(lt, tq))
        write(img, (960, 690), "=", mono(110), WHITE, come(lt, tq))
    say(img, lt, [(t0, "How Long It Takes", "រយៈពេល", GOLD_HI), (te, "Half a Second", "0.5s = 500ms", GREEN), (tu, "2 Units", "s, ms", GOLD_HI), (tq, "1 Second = 1000 Milliseconds", "1s = 1000ms", GREEN)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "3. transition-delay", 1)
    t0, te, tw = at(n, "រយៈពេលរង់ចាំ", dur), at(n, "ឧទាហរណ៍", dur), at(n, "វានឹងរង់ចាំ", dur)
    k = come(lt, 0.0, 0.4)
    web(img, FULL, k, 1.0, [], PAGE)
    t = max(0.0, lt - 0.8) % 5.2 / 5                         # 5 times slower than the browser
    t = min(0.8, t)
    h = ease("ease-in-out", (t - 0.3) / 0.5)
    write(img, (960, 372), "transition-delay: 0.3s;", mono(56), INKY, k)
    sq(img, 960, 515, 110 + 55 * h, 0, mix(RED, BLUE, h), k)
    mouse(img, lambda x, y: (x, y), (985, 530), k)
    X = lambda q: TL0 + (TL1 - TL0) * q
    L4.shape(img, k, lambda d: (d.rounded_rectangle((X(0), 618, X(0.375) - 4, 664), 8, fill=(214, 219, 232, 255)), d.rounded_rectangle((X(0.375) + 4, 618, X(1), 664), 8, fill=(255, 214, 140, 255))))
    txt(img, (X(0.1875), 640), "Wait", 32, INK, k)
    txt(img, (X(0.6875), 640), "Transition", 32, INK, k)
    line_x(img, k, 706, t / 0.8, [(0, "0s"), (0.375, "0.3s"), (1, "0.8s")])
    write(img, (430, 470), f"{t:.1f}s", mono(80), HOT, k)
    txt(img, (430, 540), "5x slower", 34, (100, 112, 140), k)
    say(img, lt, [(t0, "Wait Before the Start", "រយៈពេលរង់ចាំ", GOLD_HI), (te, "Wait 0.3 Seconds", "transition-delay: 0.3s;", SKY), (tw, "First Wait, Then Start", "រង់ចាំសិន ទើបចាប់ផ្ដើម", GREEN)])
    finish(img)


def beat(lt, move=1.8, rest=0.7):
    """Repeated progress 0..1 with a stop at the end."""
    return min(1.0, max(0.0, float(lt)) % (move + rest) / move)


def s11(img, lt, dur):
    n = "11"
    title(img, "4. transition-timing-function", 1)
    t0, tv, te = at(n, "ល្បឿន", dur), at(n, "ចំនួនប្រាំ", dur), at(n, "ដែលយើងនឹង", dur)
    k = come(lt, 0.0, 0.4)
    q = beat(lt - 0.4)
    for j, s in enumerate(FUNCS):
        x = 48 + j * 367
        t = tv + j * 0.35
        on = t <= lt < t + 0.35
        kk = max(0.6 * k, come(lt, t))
        card(img, (x, 245, x + 355, 815), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 177, 305), s, mono(44), GOLD_HI, kk)
        graph(img, (x + 58, 375, x + 298, 615), s, kk, q)
        tile(img, (x + 25, 675, x + 330, 775), kk, 1.0, [E(12, 46, 281, 6, RAIL, rad=(3,) * 4), E(round(12 + 233 * ease(s, q), 2), 26, 48, 48, RED)])
    say(img, lt, [(t0, "Speed from Start to End", "ល្បឿន", GOLD_HI), (tv, "5 Values", "the same time, a different speed", SKY), (te, "One by One", "ម្ដងមួយៗ", GREEN)])
    finish(img)


# ================================================================ 12-16 the timing functions
def speed(img, lt, dur, n, name, no, cues, box_at=None):
    """Big graph + a box that moves with it; the stamps are the places after equal times. box_at = then show our own box."""
    title(img, f"{no}. {name}", 1)
    k = 1.0
    q = beat(lt - 0.3, 2.0, 0.7)
    card(img, (80, 245, 760, 815), k, GOLD, glow=0.6)
    graph(img, (190, 330, 690, 700), name, k, q, GOLD_HI)
    txt(img, (440, 755), "Time", 36, SOFT, k)
    txt(img, (190, 292), "Progress", 36, SOFT, k, "lm")
    bx = (800, 245, 1840, 815)
    web(img, bx, k, 1.0, [], PAGE)
    x0, x1 = 900, 1740
    if box_at is None or lt < box_at:
        L4.shape(img, k, lambda d: d.line((x0, 520, x1, 520), fill=RAIL + (255,), width=6))
        for i in range(9):
            if q >= i / 8:
                sq(img, x0 + (x1 - x0) * ease(name, i / 8), 660, 60, 0, (214, 60, 60), k, 4)
        sq(img, x0 + (x1 - x0) * ease(name, q), 460, 114, 0, RED, k)
        txt(img, (1320, 748), "The place after equal times", 34, INK, k)
        write(img, (1320, 360), f"transition-timing-function: {name};", mono(36), INKY, k)
    else:
        h = hov(lt, loops(box_at + 0.6, dur + 9, 1.7, 1.4))
        sq(img, 1320, 560, 200 + 100 * h, 0, mix(RED, BLUE, h), k)
        write(img, (1320, 360), f"transition-timing-function: {name};", mono(36), INKY, k)
        mouse(img, lambda x, y: (1320 + x, 560 + y), tip_of(lt, loops(box_at + 0.6, dur + 9, 1.7, 1.4), (30, 40), (250, 160)), k)
    say(img, lt, [(at(n, p, dur), a, b, c) for p, a, b, c in cues])
    finish(img)


def s12(img, lt, dur):
    speed(img, lt, dur, "12", "linear", 1, [("Linear", "The Same Speed", "ល្បឿនស្មើគ្នា", GOLD_HI), ("តាំងពីដើម", "From Start to End", "linear", GREEN)])


def s13(img, lt, dur):
    speed(img, lt, dur, "13", "ease", 2, [("ចាប់ផ្ដើមយឺត", "A Little Slow at First", "ចាប់ផ្ដើមយឺតបន្តិច", GOLD_HI), ("លឿនឡើង", "Then Quickly Faster", "លឿនឡើងយ៉ាងរហ័ស", PINK), ("ថយល្បឿន", "Then Slower and Slower", "ថយល្បឿនបន្តិចម្ដងៗ", SKY)])


def s14(img, lt, dur):
    speed(img, lt, dur, "14", "ease-in", 3, [("ចាប់ផ្ដើមយឺត", "Slow at the Start", "ចាប់ផ្ដើមយឺត", GOLD_HI), ("លឿនឡើង", "Faster and Faster", "លឿនឡើងបន្តិចម្ដងៗ", PINK)])


def s15(img, lt, dur):
    speed(img, lt, dur, "15", "ease-out", 4, [("ចាប់ផ្ដើមលឿន", "Fast at the Start", "ចាប់ផ្ដើមលឿន", PINK), ("ថយល្បឿន", "Slower and Slower", "ថយល្បឿនបន្តិចម្ដងៗ", SKY)])


def s16(img, lt, dur):
    speed(img, lt, dur, "16", "ease-in-out", 5, [("ចាប់ផ្ដើមយឺត", "Slow at the Start", "ចាប់ផ្ដើមយឺត", GOLD_HI), ("លឿននៅ", "Fast in the Middle", "លឿននៅពាក់កណ្ដាល", PINK), ("យឺតវិញ", "Slow at the End", "យឺតវិញ", SKY),
                                                 ("ក្នុងឧទាហរណ៍", "We Use ease-in-out", "for our box", GREEN)], at("16", "ក្នុងឧទាហរណ៍", dur))


# ================================================================ 17-20 all together, shorthand
def four_rows(ind="  ", sel=True):
    """The four declarations; the first value is on two lines so that the code stays big."""
    P = lambda i, s: [(f"p{i}", ind + s, GOLD), (f"p{i}", ":", SOFT)]
    V = lambda s, v, e=";": [(s, v, GREEN), (s + "x", e, SOFT)]
    rows = [P(0, FOUR[0]) + V("a", " background-color", ","), V("b", ind + "  width, height"), P(1, FOUR[1]) + V("v1", " 0.5s"), P(2, FOUR[2]) + V("v2", " 0.3s"), P(3, FOUR[3]) + V("v3", " ease-in-out")]
    return [[("s0", ".box", SKY), ("s0", " {", SOFT)]] + rows + [[("s0", "}", SOFT)]] if sel else rows


def s17(img, lt, dur):
    n = "17"
    title(img, "All 4 Properties Together", 1)
    te = at(n, "Ease-in-out", dur)
    live(img, lt, come(lt, 0.0, 0.4), loops(te + 0.9, dur + 9), BIG)
    typing(img, lt, dur, n, four_rows(), [("Transition-property", "p0", GOLD, "Property", "transition-property"), ("Background-color", "a b ax bx", GREEN, "What Will Move", "background-color, width, height"), ("Transition-duration", "p1 v1 v1x", GREEN, "0.5 Seconds", "transition-duration: 0.5s;"),
                                          ("Transition-delay", "p2 v2 v2x", GREEN, "Wait 0.3 Seconds", "transition-delay: 0.3s;"), ("Transition-timing-function", "p3 v3 v3x", GREEN, "The Speed", "ease-in-out")], 48)
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "Transition Shorthand", 1)
    ts = [at(n, p, dur) for p in ("Property", "Duration", "Timing-function", "Delay")]
    t0, tw, to_ = at(n, "Shorthand", dur), at(n, "យើងសរសេរ", dur), at(n, "តាមលំដាប់", dur)
    k = come(lt, 0.0, 0.4)
    names, vals = ("property", "duration", "timing-function", "delay"), ("all", "0.5s", "ease-in-out", "0.3s")
    cols = (SKY, GREEN, PINK, GOLD_HI)
    row = [("transition:", GOLD, 1)] + [(" " + s, c, max(0.35, float(come(lt, t)))) for s, c, t in zip(names, cols, ts)] + [(";", SOFT, 1)]
    (b,) = L2.ed(img, (60, 250, 1860, 470), k, "style.css", [row], 54)
    ring(img, b[0], GOLD, come(lt, tw) * (1 - come(lt, ts[0], 0.3)), 6, 4)
    for j in range(4):
        end = ts[j + 1] if j < 3 else dur + 9
        x = 60 + j * 455
        on = ts[j] <= lt < end
        kk = max(0.45 * k, come(lt, ts[j]))
        ring(img, b[j + 1], cols[j], come(lt, ts[j]) * (1 - come(lt, end, 0.3)), 6, 4)
        card(img, (x, 505, x + 435, 815), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 217, 565), str(j + 1), mono(56), cols[j], kk)
        write(img, (x + 217, 650), names[j], mono(40), WHITE, kk)
        write(img, (x + 217, 745), vals[j], mono(50), GREEN, kk)
    say(img, lt, [(t0, "Shorthand", "ទម្រង់ខ្លី", GOLD_HI), (to_, "Keep This Order", "តាមលំដាប់", GREEN)])
    finish(img)


def short_row(sel=True, ind="  "):
    v = [("w0", " all", GREEN), ("w1", " 0.5s", GREEN), ("w2", " ease-in-out", GREEN), ("w3", " 0.3s", GREEN), ("w4", ";", SOFT)]
    return [("t", ind + "transition", GOLD), ("t", ":", SOFT)] + v


def s19(img, lt, dur):
    n = "19"
    title(img, "Four Lines Become One", 1)
    tl, tn, ta = at(n, "លុប", dur), at(n, "Shorthand", dur), at(n, "Transition All", dur)
    t1, t2, t3 = at(n, "សូន្យក្បៀសប្រាំ", dur), at(n, "Ease-in-out", dur), at(n, "សូន្យក្បៀសបី", dur)
    live(img, lt, 1.0, loops(t3 + 1.0, dur + 9), BIG)
    if lt < tn:
        a = 1 - float(come(lt, tl + 0.9, 0.5))
        rows = four_rows()
        g = {p: a for row in rows for p, *_ in row if p != "s0"}
        b = css(img, A, 1.0, rows, 48, g)
        ring(img, union([v for p, v in b.items() if p != "s0"]), PINK, come(lt, tl) * a, 6, 4)
    else:
        rows = [[("s0", ".box", SKY), ("s0", " {", SOFT)], [], [], short_row(), [], [], [("s0", "}", SOFT)]]
        ts = (ta, ta + 0.4, t1, t2, t3)
        names = ("t", "w0", "w1", "w2", "w3")
        b = css(img, A, 1.0, rows, 48, {**{p: come(lt, t) for p, t in zip(names, ts)}, "w4": come(lt, t3)})
        for j, p in enumerate(names):
            end = ts[j + 1] if j < 4 else t3 + 1.2
            ring(img, b[p], GOLD if p == "t" else GREEN, come(lt, ts[j]) * (1 - come(lt, end, 0.3)), 6, 4)
    say(img, lt, [(tl, "Remove the 4 Properties", "លុបចោល", PINK), (tn, "Write the Shorthand", "transition", GOLD_HI), (t1, "Duration", "0.5s", GREEN), (t2, "Timing Function", "ease-in-out", GREEN), (t3, "Delay", "0.3s", GREEN)])
    finish(img)


def s20(img, lt, dur):
    n = "20"
    title(img, "The Same Result", 1)
    t0, tp, tc = at(n, "ដូចគ្នា", dur), at(n, "Property", dur), at(n, "ប៉ុន្តែ", dur)
    live(img, lt, 1.0, loops(0.5, dur + 9), BIG)
    b = css(img, (60, 250, 1040, 620), 1.0, four_rows("", False), 40)
    c = css(img, (60, 645, 1040, 830), 1.0, [short_row(ind="")], 40)
    ring(img, union(list(b.values())), SKY, come(lt, tp) * (1 - come(lt, tc, 0.3)), 6, 4)
    ring(img, union(list(c.values())), GREEN, come(lt, tc), 8, 4)
    say(img, lt, [(t0, "The Same Result", "លទ្ធផលដូចគ្នា", GOLD_HI), (tc, "Shorter and Easier to Read", "transition: all 0.5s ease-in-out 0.3s;", GREEN)])
    finish(img)


# ================================================================ 21-25 transform: scale, rotate
def s21(img, lt, dur):
    n = "21"
    title(img, "2. transform", 1)
    t0, tl = at(n, "Transform", dur), at(n, "ដោយមិនប៉ះពាល់", dur)
    ts = [at(n, p, dur) for p in ("Scale", "Rotate", "Translate")]
    k = come(lt, 0.0, 0.4)
    h = hov(lt, loops(0.5, dur + 9, 1.5, 1.4), dur=0.6, delay=0)
    for j, s in enumerate(("scale()", "rotate()", "translate()")):
        x = 60 + j * 606
        end = ts[j + 1] if j < 2 else dur + 9
        on = ts[j] <= lt < end
        card(img, (x, 245, x + 588, 815), k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 294, 302), s, mono(54), GOLD_HI, k)
        bx = (x + 30, 355, x + 558, 785)
        tile(img, bx, k, 1.0, [E(24, 155, 120, 120, (205, 214, 232)), E(384, 155, 120, 120, (205, 214, 232))])      # the neighbours never move
        cx, cy = x + 294, 570
        sq(img, cx, cy, 120, 0, GRAY, k, 4)
        sq(img, cx, cy - 95 * h * (j == 2), 120 * (1 + 0.5 * h * (j == 0)), 45 * h * (j == 1), RED, k)
    say(img, lt, [(t0, "CSS Property", "transform", GOLD_HI), (tl, "The Layout Around It Stays", "មិនប៉ះពាល់ Layout", GREEN), (ts[0], "Bigger or Smaller", "scale()", GOLD_HI), (ts[1], "Turn", "rotate()", GOLD_HI), (ts[2], "Move", "translate()", GOLD_HI)])
    finish(img)


def tf_rows(*decl, sel=".box:hover"):
    return rule(sel, [("background", "blue"), *decl])


def s22(img, lt, dur):
    n = "22"
    title(img, "1. scale()", 1)
    t0, tl, tt, td = at(n, "Scale", dur), at(n, "យើងលុប", dur), at(n, "ហើយប្រើ", dur), at(n, "Default", dur)
    ts, tb, te = at(n, "បើតម្លៃតូចជាងមួយ", dur), at(n, "បើតម្លៃធំជាងមួយ", dur), at(n, "ឧទាហរណ៍", dur)
    k = come(lt, 0.0, 0.4)
    if lt < tt:
        a = 1 - float(come(lt, tl + 1.2, 0.5))
        b = css(img, A, k, rule(".box:hover", [("background", "blue"), ("width", "300px"), ("height", "300px")]), 54, {p: a for p in ("p01", "v01", "p02", "v02")})
        ring(img, union([b[p] for p in ("p01", "v01", "p02", "v02")]), PINK, come(lt, tl) * a, 6, 4)
    else:
        rows = tf_rows(("transform", "scale(1.5)"))
        rows.insert(3, [])
        b = css(img, A, k, rows, 54, {"p01": come(lt, tt), "v01": come(lt, tt + 0.4)})
        ring(img, union([b["p01"], b["v01"]]), GOLD, come(lt, tt + 0.5) * (1 - come(lt, td, 0.3)), 6, 4)
        ring(img, b["v01"], GREEN, come(lt, te), 6, 4)
    to = web(img, B, k, SC, [], PAGE)
    for x, v, t, end in ((130, 0.5, ts, tb), (375, 1, td, ts), (665, 1.5, tb, dur + 9)):
        q = float(come(lt, t, 0.7)) if v != 1 else 1
        c = to(x, 250)
        kk = k if v == 1 else k * max(0.0, float(come(lt, t, 0.3)))
        sq(img, *c, 180 * (1 + (v - 1) * q) * SC, 0, RED, kk)
        sq(img, *c, 180 * SC, 0, GRAY, k, 4)
        write(img, to(x, 440), f"scale({v})", mono(34), INKY if t <= lt < end or (v == 1.5 and lt >= tb) else (120, 130, 158), k)
    say(img, lt, [(t0, "Bigger or Smaller", "scale()", GOLD_HI), (tl, "Remove Width and Height", "លុបចោល", PINK), (tt, "Use transform", "transform: scale(1.5);", GOLD_HI), (td, "Default Value = 1", "scale(1)", SKY), (ts, "Less Than 1 = Smaller", "scale(0.5)", PINK), (tb, "More Than 1 = Bigger", "scale(1.5)", GREEN)])
    finish(img)


def with_tr(*decl):
    """The whole code: the transition is on .box, the transform on :hover."""
    return [[("q", ".box", SKY), ("q", " {", SOFT)], short_row(), [("q", "}", SOFT)]] + tf_rows(*decl)


def s23(img, lt, dur):
    n = "23"
    title(img, "The Result: scale(1.5)", 1)
    th, tb = at(n, "Hover", dur), at(n, "វារីកធំ", dur)
    live(img, lt, 1.0, loops(max(0.5, th - 0.2), dur + 9), {"scale": 1.5}, True)
    b = css(img, A, 1.0, with_tr(("transform", "scale(1.5)")), 44)
    ring(img, union([b["p01"], b["v01"]]), GREEN, come(lt, tb), 6, 4)
    say(img, lt, [(th, "Hover", ".box:hover", SKY), (tb, "1.5 Times Bigger", "មួយក្បៀសប្រាំដង", GREEN)])
    finish(img)


def s24(img, lt, dur):
    n = "24"
    title(img, "2. rotate()", 1)
    tr, ta, te, tv = at(n, "Rotate", dur), at(n, "កំណត់មុំ", dur), at(n, "ឧទាហរណ៍", dur), at(n, "សែសិបប្រាំ", dur)
    spans = loops(tv + 0.8, dur + 9, 2.2, 1.5)
    to = live(img, lt, come(lt, 0.0, 0.4), spans, {"ang": 45})
    h = hov(lt, spans)
    if h > 0:
        c = to(CX, CY)
        L4.shape(img, 1, lambda d: d.arc((c[0] - 165, c[1] - 165, c[0] + 165, c[1] + 165), -90, -90 + 45 * h, fill=HOT + (255,), width=9))
        write(img, to(CX + 120, CY - 185), "45°", mono(46), INKY, h, "lm")
    typing(img, lt, dur, n, tf_rows(("transform", "scale(1.5)"), ("transform", "rotate(45deg)")), [("ចង់បង្វិល", "", GOLD_HI, "Turn the Box", "បង្វិល"), ("Rotate", "p02", GOLD, "Use rotate", "rotate()"), ("កំណត់មុំ", "", SKY, "Set the Angle", "មុំ"), ("សែសិបប្រាំ", "v02", GREEN, "45 Degrees", "transform: rotate(45deg);")], 50)
    finish(img)


def s25(img, lt, dur):
    n = "25"
    title(img, "One transform Only", 1)
    tb, tw, tr, tf, to_ = at(n, "វិលមែន", dur), at(n, "ពីរដង", dur), at(n, "តម្លៃក្រោយ", dur), at(n, "ដើម្បីឱ្យ", dur), at(n, "ត្រូវដាក់", dur)
    fixed = lt >= tf
    live(img, lt, 1.0, loops(0.5, tf - 2.6, 1.7, 1.3) if not fixed else loops(to_ + 1.6, dur + 9, 2.0, 1.5), {"ang": 45, "scale": 1.5 if fixed else 1.0}, True)
    if not fixed:
        b = css(img, A, 1.0, tf_rows(("transform", "scale(1.5)"), ("transform", "rotate(45deg)")), 50, {"p01": 1 - 0.55 * float(come(lt, tr)), "v01": 1 - 0.55 * float(come(lt, tr))})
        u, v = union([b["p01"], b["v01"]]), union([b["p02"], b["v02"]])
        ring(img, union([u, v]), PINK, come(lt, tw) * (1 - come(lt, tr, 0.3)), 6, 4)
        q = float(come(lt, tr, 0.5))
        if q > 0:
            y = (u[1] + u[3]) / 2
            L4.shape(img, 1, lambda d: d.line((u[0], y, u[0] + (u[2] - u[0]) * q, y), fill=PINK + (255,), width=7))
        ring(img, v, GREEN, come(lt, tr), 6, 4)
    else:
        rows = tf_rows(("transform", "scale(1.5) rotate(45deg)"))
        rows.insert(3, [])
        b = css(img, A, 1.0, rows, 50, {"p01": come(lt, tf), "v01": come(lt, to_)})
        ring(img, union([b["p01"], b["v01"]]), GREEN, come(lt, to_ + 0.3), 6, 4)
    say(img, lt, [(tb, "It Turns, but It Does Not Grow", "មិនរីកធំទៀតទេ", PINK), (tw, "transform Is Written Twice", "ពីរដង", PINK), (tr, "The Last One Wins", "តម្លៃក្រោយជំនួសតម្លៃមុន", GOLD_HI), (to_, "Put Both in One transform", "scale(1.5) rotate(45deg)", GREEN)])
    finish(img)


# ================================================================ 26-28 translate
def s26(img, lt, dur):
    n = "26"
    title(img, "3. translate()", 1)
    t0, tv, tx, tl, tr, ty, tu, td = (at(n, "Translate", dur), at(n, "តម្លៃពីរ", dur), at(n, "តម្លៃ X", dur), at(n, "ទៅឆ្វេង", dur), at(n, "ឬស្ដាំ", dur), at(n, "តម្លៃ Y", dur), at(n, "ឡើងលើ", dur), at(n, "ឬចុះក្រោម", dur))
    k = come(lt, 0.0, 0.4)
    web(img, FULL, k, 1.0, [], PAGE)
    cx, cy = 960, 540
    x = -300 * float(come(lt, tl, 0.6)) + 600 * float(come(lt, tr, 0.6)) - 300 * float(come(lt, ty - 0.3, 0.6))
    y = -110 * float(come(lt, tu, 0.6)) + 220 * float(come(lt, td, 0.6))
    gx, gy = max(0.35, float(come(lt, tx))) * k, max(0.35, float(come(lt, ty))) * k
    C.H.arrow(img, (330, cy), (1590, cy), 1, HOT if lt >= tx else GRAY, 8)
    C.H.arrow(img, (cx, 345), (cx, 775), 1, (30, 90, 220) if lt >= ty else GRAY, 8)
    write(img, (1630, cy), "X", mono(60), INKY, gx)
    write(img, (cx + 45, 765), "Y", mono(60), (30, 90, 220), gy)
    txt(img, (420, cy - 45), "Left  -", 38, INK, gx)
    txt(img, (1500, cy - 45), "Right  +", 38, INK, gx)
    txt(img, (cx + 45, 355), "Up  -", 38, INK, gy, "lm")
    txt(img, (cx - 45, 765), "Down  +", 38, INK, gy, "rm")
    sq(img, cx + x, cy + y, 130, 0, RED, k)
    say(img, lt, [(t0, "Move the Element", "translate()", GOLD_HI), (tv, "2 Values", "translate(X, Y)", GOLD_HI), (tx, "X = Left or Right", "ឆ្វេង ឬស្ដាំ", GOLD_HI), (ty, "Y = Up or Down", "លើ ឬក្រោម", SKY)])
    finish(img)


ZS = 1.45                                                    # bigger page for 30px / 50px: 520 x 355 CSS px


def moved(img, to, cx, cy, dx, dy, sz, k, sc):
    """Box moved by (dx, dy) CSS px from its place, with the old place as a frame."""
    u, v = to(0, 0)
    sq(img, u + (cx + dx) * sc, v + (cy + dy) * sc, sz * sc, 0, RED, k)
    sq(img, u + cx * sc, v + cy * sc, sz * sc, 0, (120, 130, 158), k, 4)


def s27(img, lt, dur):
    n = "27"
    title(img, "translate(30px, 50px)", 1)
    te, tr, td, tn, tm = at(n, "Translate", dur), at(n, "ទៅស្ដាំ", dur), at(n, "ចុះក្រោម", dur), at(n, "បើយើងចង់", dur), at(n, "ដកសាមសិប", dur)
    k = come(lt, 0.0, 0.4)
    neg = lt >= tm
    dx, dy = 30 * float(come(lt, tr, 0.7)) - 60 * float(come(lt, tm + 0.3, 0.8)), 50 * float(come(lt, td, 0.7))
    to = web(img, B, k, ZS, [], PAGE)
    moved(img, to, 260, 150, dx, dy, 170, k, ZS)
    c = to(260, 150)
    if abs(dx) > 3:
        C.H.arrow(img, c, (c[0] + dx * ZS, c[1]), 1, WHITE, 7)
    if dy > 3:
        C.H.arrow(img, (c[0] + dx * ZS, c[1]), (c[0] + dx * ZS, c[1] + dy * ZS), 1, WHITE, 7)
    write(img, to(500, 40), "X: -30px" if neg else "X: 30px", mono(38), INKY, come(lt, tr), "rm")
    write(img, to(500, 78), "Y: 50px", mono(38), INKY, come(lt, td), "rm")
    rows = tf_rows(("transform", "translate(-30px, 50px)" if neg else "translate(30px, 50px)"))
    b = css(img, A, k, rows, 50, {"p01": come(lt, te), "v01": come(lt, te + 0.3)})
    ring(img, b["v01"], PINK if neg else GREEN, come(lt, te + 0.6) if not neg else come(lt, tm), 6, 4)
    say(img, lt, [(te, "X First, Then Y", "translate(30px, 50px)", GOLD_HI), (tr, "30px to the Right", "ទៅស្ដាំ", GREEN), (td, "50px Down", "ចុះក្រោម", GREEN), (tn, "To the Left?", "ទៅឆ្វេងវិញ", SKY), (tm, "Use a Negative Value", "translate(-30px, 50px)", PINK)])
    finish(img)


def s28(img, lt, dur):
    n = "28"
    title(img, "translate, translateX, translateY", 1)
    ts = [at(n, "Translate សាមសិប", dur), at(n, "Translate X", dur), at(n, "Translate Y", dur)]
    ta = at(n, "តាមអ័ក្ស X", dur)
    k = come(lt, 0.0, 0.4)
    for j, (s, dx, dy) in enumerate((("translate(30px)", 30, 0), ("translateX(30px)", 30, 0), ("translateY(50px)", 0, 50))):
        x = 60 + j * 606
        end = ts[j + 1] if j < 2 else dur + 9
        on = ts[j] <= lt < end
        kk = max(0.5 * k, come(lt, ts[j]))
        card(img, (x, 245, x + 588, 815), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 294, 302), s, mono(48), GOLD_HI, kk)
        bx = (x + 30, 355, x + 558, 785)
        tile(img, bx, kk, 1.0, [])
        h = hov(lt, loops(ts[j] + 0.4, dur + 9, 1.8, 1.0), delay=0)
        to = lambda a, b, bx=bx: (bx[0] + a, bx[1] + b)
        moved(img, to, 264 / 1.6, 105, dx * h, dy * h, 120, kk, 1.6)
        txt(img, (x + 294, 745), "X only" if dx else "Y only", 40, INK, kk)
    say(img, lt, [(ts[0], "One Value", "translate(30px)", GOLD_HI), (ta, "It Moves Along X", "អ័ក្ស X", GOLD_HI), (ts[1], "Only X", "translateX(30px)", GREEN), (ts[2], "Only Y", "translateY(50px)", SKY)])
    finish(img)


# ================================================================ 29-32 everything together, end
def all_rows():
    V = lambda s, v, e="": [(s, "    " + v, GREEN)] + ([(s + "x", e, SOFT)] if e else [])
    return [[("s0", ".box:hover", SKY), ("s0", " {", SOFT)], [("bg", "  background", GOLD), ("bg", ":", SOFT), ("bg2", " blue", GREEN), ("bg2", ";", SOFT)], [("p", "  transform", GOLD), ("p", ":", SOFT)],
            V("a", "translate(30px, 50px)"), V("b", "scale(1.5)"), V("c", "rotate(45deg)", ";"), [("s0", "}", SOFT)]]


def s29(img, lt, dur):
    n = "29"
    title(img, "All 3 Functions Together", 1)
    t3, tf, a, b, c = at(n, "រួមគ្នា", dur), at(n, "Transform", dur), at(n, "Translate សាមសិប", dur), at(n, "Scale មួយ", dur), at(n, "Rotate សែសិប", dur)
    q, r, s = float(come(lt, a + 0.4, 0.7)), float(come(lt, b + 0.4, 0.7)), float(come(lt, c + 0.4, 0.7))
    stage(img, come(lt, 0.0, 0.4), (30 * q, 50 * q, 200 * (1 + 0.5 * r), 45 * s, BLUE), True)
    typing(img, lt, dur, n, all_rows(), [("រួមគ្នា", "", GOLD_HI, "Work Together", "scale, rotate, translate"), ("Transform", "p", GOLD, "One transform", "transform"), ("Translate សាមសិប", "a", GREEN, "Move", "translate(30px, 50px)"), ("Scale មួយ", "b", GREEN, "Grow", "scale(1.5)"), ("Rotate សែសិប", "c cx", GREEN, "Turn", "rotate(45deg)")], 50)
    finish(img)


def s30(img, lt, dur):
    n = "30"
    title(img, "The Result", 1)
    ts = [at(n, p, dur) for p in ("រីកធំ", "វិល ", "ផ្លាស់ទី", "ក្នុងពេល")]
    live(img, lt, 1.0, loops(0.6, dur + 9, 2.0, 1.4), {"scale": 1.5, "ang": 45, "dx": 30, "dy": 50}, True)
    b = css(img, A, 1.0, all_rows(), 50)
    for p, t, e in (("b", ts[0], ts[1]), ("c", ts[1], ts[2]), ("a", ts[2], ts[3])):
        ring(img, b[p], GREEN, come(lt, t, 0.25) * (1 - come(lt, e, 0.2)), 6, 4)
    ring(img, union([b["a"], b["b"], b["c"]]), GOLD, come(lt, ts[3]), 6, 4)
    say(img, lt, [(ts[0], "It Grows", "scale(1.5)", GREEN), (ts[1], "It Turns", "rotate(45deg)", GREEN), (ts[2], "It Moves", "translate(30px, 50px)", GREEN), (ts[3], "All at the Same Time", "ក្នុងពេលតែមួយ", GOLD_HI)])
    finish(img)


def s31(img, lt, dur):
    n = "31"
    title(img, "Lesson Summary", 1)
    t1, t2 = at(n, "Transition", dur), at(n, "Transform", dur)
    ts = [at(n, p, dur) for p in ("Scale", "Rotate", "Translate")]
    k = come(lt, 0.0, 0.4)
    u, v = two_cards(img, k, ("transition", "transform"), 0 if t1 <= lt < t2 else 1 if lt >= t2 else None)
    spans = loops(0.4, dur + 9, 1.5, 1.4)
    h = hov(lt, spans, dur=0.7, delay=0)
    tile(img, u, k, 1.0, [])
    sq(img, (u[0] + u[2]) / 2, u[1] + 185, 170 + 85 * h, 0, mix(RED, BLUE, h), k)
    write(img, ((u[0] + u[2]) / 2, u[3] - 55), "all 0.5s ease-in-out 0.3s", mono(40), INKY, k)
    tile(img, v, k, 1.0, [])
    for j, s in enumerate(("scale", "rotate", "translate")):
        cx = v[0] + 130 + j * 257
        sq(img, cx, v[1] + 185 - 60 * h * (j == 2), 120 * (1 + 0.5 * h * (j == 0)), 45 * h * (j == 1), RED, k)
        write(img, (cx, v[3] - 55), s, mono(38), INKY if lt >= ts[j] else (120, 130, 158), k)
    say(img, lt, [(t1, "Smooth Changes", "transition", SKY), (t2, "Size, Turn, Move", "ប្ដូរទំហំ បង្វិល និងផ្លាស់ទី", GOLD_HI)])
    finish(img)


def s32(img, lt, dur):
    n = "32"
    tt, tb, te = at(n, "សូមអរគុណ", dur), at(n, "នៅមេរៀនបន្ទាប់", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Transition & Transform", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        show_site(img, (700, 240, 1804, 800), 2.0, k, lt, "my-website.html")
        pair(img, 330, 940, "Smooth Website", "transition + transform", 46, k * (1 - come(lt, tt - 0.3, 0.3)), GOLD_HI)
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 960, 890, "Next: CSS Keyframes & Animation", "Seksaa Tech", 54, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
