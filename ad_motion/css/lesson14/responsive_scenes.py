"""CSS Responsive Design (CSS lesson 14, Seksaa Tech): motion style 1 `clean`, same look as lessons 11-15 (helpers reused). 16:9 only.
One function per script line, s00..s30; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Pages are drawn by site() from the width of the viewport and the CSS rules that are active, so the picture is what the code does.
"""
import json, pathlib, sys
from typing import NamedTuple

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 12, 13)] + [str(D.parent / "lesson15" / "keyframes")]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from keyframes_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, PAGE, E, C,  # noqa: E402,F401
                              background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill,
                              end_card, web, tile, fr, title, say, A, B, rule, mix)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 0.8 for i in range(1, 30)}
HOLDS.update({"02": 1.6, "09": 1.4, "12": 1.4, "13": 1.2, "14": 1.2, "17": 1.2, "18": 1.4, "22": 1.4, "23": 1.2, "26": 1.2, "28": 1.6, "30": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
LIGHT, RED, ORANGE, YELLOW, CGREEN = (173, 216, 230), (255, 0, 0), (255, 165, 0), (255, 255, 0), (0, 128, 0)      # CSS colours of the boxes
INK, ASIDE, MAIN, FOOT = (30, 38, 60), (255, 214, 140), (232, 238, 250), (70, 84, 120)
NAMES = ("Desktop", "Tablet", "Mobile")
VWS = (1280, 768, 375)


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- the page of the lesson (CSS px)
class Mode(NamedTuple):
    aside: bool = True                           # display: block / none
    side: int = 300                              # first grid column; 0 = grid-template-columns: 1fr
    cols: int = 4                                # flex of the boxes: 25%, 50%, 100%
    col: tuple = LIGHT


OLD, TAB, MOB = Mode(), Mode(cols=2, col=RED), Mode(False, 0, 1, ORANGE)
BASE, TAB2, DESK2 = Mode(False, 0, 1), Mode(cols=2, col=YELLOW), Mode(cols=4, col=CGREEN)


def first(vw):
    """Desktop first: the queries of lines 08-13."""
    return MOB if vw <= 600 else TAB if vw <= 1024 else OLD


def second(vw):
    """Mobile first: the queries of lines 18-26."""
    return DESK2 if vw >= 1025 else TAB2 if vw >= 768 else BASE


def fixed(m):
    return lambda vw: m


NAV_H, FOOT_H, BOX_H, GAP = 54, 46, 62, 10


def places(vw, vh, m):
    mid = vh - NAV_H - FOOT_H
    r = {"nav": (0, 0, vw, NAV_H), "aside": (0, NAV_H, m.side, mid), "main": (m.side, NAV_H, vw - m.side, mid), "footer": (0, vh - FOOT_H, vw, FOOT_H)}
    x, y, w = m.side + 14, NAV_H + 14, vw - m.side - 28
    bw = w if m.cols == 1 else max(3.0, w / m.cols - 10)
    x += 0 if m.cols == 1 else (w - m.cols * bw - (m.cols - 1) * GAP) / 2
    r["divs"] = [(x + (i % m.cols) * (bw + GAP), y + (i // m.cols) * (BOX_H + GAP), bw, BOX_H) for i in range(4)]
    return r


def site(vw, vh, m):
    r = places(vw, vh, m)
    e = lambda q, c, s="", ts=22, tc=INK, **k: E(*(round(v, 2) for v in q), c, text=s, ts=ts, tc=tc, **k)
    out = [e(r["nav"], PURPLE, "nav", 24, WHITE), e(r["main"], MAIN), e(r["footer"], FOOT, "footer", 22, WHITE)]
    if m.aside and m.side:
        out.append(e(r["aside"], ASIDE, "aside", 24))
    lum = 0.3 * m.col[0] + 0.59 * m.col[1] + 0.11 * m.col[2]
    for i, q in enumerate(r["divs"]):
        s = f"Box {i + 1}" if q[2] > 62 else str(i + 1) if q[2] > 18 else ""
        out.append(e(q, m.col, s, 22, WHITE if lum < 110 else INK, rad=(min(6, q[2] / 2),) * 4))
    return out


def dev(img, kind, x, bottom, sc, m, k, hot=False, vw=None, vh=None):
    """Device with the page on it; x = left of the screen, bottom = lower edge of the device. Returns to_px, box of the screen."""
    vw = vw or VWS[kind]
    vh = vh or (720, 860, 700)[kind]
    w, h = vw * sc, vh * sc
    b = 14 if kind else 12
    y1 = bottom - (50 if kind == 0 else b)
    y0 = y1 - h
    if k > 0:
        edge = (GOLD if hot else (150, 165, 200)) + (255,)

        def body(d):
            if kind == 0:
                cx = x + w / 2
                d.rectangle((cx - 45, y1, cx + 45, y1 + 38), fill=(60, 74, 108, 255))
                d.rounded_rectangle((cx - 130, y1 + 34, cx + 130, y1 + 50), 8, fill=(84, 100, 140, 255))
            d.rounded_rectangle((x - b, y0 - b, x + w + b, y1 + b), 22, fill=(16, 24, 44, 255), outline=edge, width=4)
        L4.shape(img, k, body)
        tile(img, (x, y0, x + w, y1), k, sc, site(vw, vh, m), WHITE)
    return (lambda a, c: (x + a * sc, y0 + c * sc)), (x, y0, x + w, y1)


def three(img, k, modes, on=None, sc=0.52, bottom=752, order=(0, 1, 2), ks=(1, 1, 1), gap=100):
    """Desktop, tablet and phone in one row with the same scale. on = the device that lights up. Returns centre x of each kind."""
    x, cs = (1920 - sum(VWS) * sc - 2 * gap) / 2, {}
    for j in order:
        dev(img, j, x, bottom, sc, modes(VWS[j]), k * ks[j], on == j)
        cs[j] = x + VWS[j] * sc / 2
        x += VWS[j] * sc + gap
    return cs


def labels(img, cs, k, small, y=798, ks=(1, 1, 1), on=None):
    for j, c in cs.items():
        write(img, (c, y), small[j], mono(36), GOLD_HI if on in (None, j) else SOFT, k * ks[j])


def chips(img, vw, k):
    """Device toolbar: the width of the viewport now."""
    now = 2 if vw <= 600 else 1 if vw <= 1024 else 0
    for j, s in enumerate(NAMES):
        x = 460 + j * 340
        card(img, (x, 212, x + 320, 274), k, GOLD if j == now else WHITE, glow=1.0 if j == now else 0.0)
        write(img, (x + 160, 243), f"{s} {int(round(vw))}px" if j == now else s, mono(34), GOLD_HI if j == now else SOFT, k)


def viewport(img, k, vw, modes, top=292):
    """Browser window that is as wide as the viewport (chips above)."""
    vw = round(float(vw), 1)
    chips(img, vw, k)
    sc = 1.1
    w = vw * sc + 6
    box = ((1920 - w) / 2, top, (1920 + w) / 2, 826)
    vh = (box[3] - box[1] - 65) / sc
    to = web(img, box, k, sc, site(vw, vh, modes(vw)), WHITE, f"{int(round(vw))}px")
    return to, places(vw, vh, modes(vw))


def glide(lt, start, *moves, d=1.4):
    """Width that moves to each value at its time."""
    v = start
    for t, w in moves:
        v += (w - v) * float(come(lt, t, d))
    return v


def small(img, k, m, vw):
    """Result beside the code: phone, or a browser of vw px."""
    if vw <= 600:
        to, b = dev(img, 2, 1480 - 375 * 0.76 / 2, 806, 0.76, m, k)
        vh = 700
    else:
        sc = (B[2] - B[0] - 6) / vw
        vh = (B[3] - B[1] - 65) / sc
        to = web(img, B, k, sc, site(vw, vh, m), WHITE, f"index.html   {vw}px")
    if vw <= 600:
        write(img, (1750, 540), f"{vw}px", mono(38), SKY, k)
    return to, places(vw, vh, m)


# ---------------------------------------------------------------- code
def code(img, box, k, rows, size, a=None, name="style.css"):
    """Editor; rows of (part name, text, colour), a = {part: open}. Returns the box of each part."""
    a, out = a or {}, {}
    got = L2.ed(img, box, k, name, [[(s, c, float(a.get(n, 1))) for n, s, c in row] for row in rows], size)
    for row, bx in zip(rows, got):
        for (n, s, c), b in zip([q for q in row if q[1].strip()], bx):
            if c != SOFT or n not in out and s.strip() not in "{};":      # rings go around the words, not the brackets
                out[n] = union([out[n], b]) if n in out else b
    return out


def typing(img, lt, dur, n, rows, cues, size=46, box=A, name="style.css"):
    """Code typed as the voice names it. cues = [(phrase, (phrase, nth) or seconds, "part part", colour, big label, small label)];
    "=p00" is there from the start and only ringed."""
    ts, a = [at(n, q[0], dur, q[1]) if isinstance(q, tuple) else at(n, q, dur) if isinstance(q, str) else q for q, *_ in cues], {}
    for (_, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = code(img, box, come(lt, 0.0, 0.4), rows, size, a, name)
    for j, ((_, parts, col, *_), t) in enumerate(zip(cues, ts)):
        gone = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        if parts:
            ring(img, union([b[p.strip("=")] for p in parts.split()]), col, come(lt, t + 0.3) * (1 - gone), 5, 4)
    say(img, lt, [(t, big, sm, col) for (_, _, col, big, sm), t in zip(cues, ts)])
    return b


def media(*conds):
    """@media line(s): m = the word, c0, c1 = the conditions."""
    rows = [[("m", "@media", PINK), ("c0", f" {conds[0]}", GREEN)]]
    if len(conds) > 1:
        rows.append([("c1", f"  and {conds[1]}", GREEN)])
    rows[-1].append((f"c{len(conds) - 1}", " {", SOFT))
    return rows


TALL = (60, 215, 1040, 826)                                 # editor for long code
END = [[("m1", "}", SOFT)]]


def areas(r, j, names, ind=""):
    """grid-template-areas on its own lines."""
    rows = [[(f"p{r}{j}", f"{ind}  grid-template-areas:", GOLD)]]
    return rows + [[(f"v{r}{j}", f'{ind}    "{s}"', GREEN)] + ([(f"v{r}{j}", ";", SOFT)] if i == len(names) - 1 else []) for i, s in enumerate(names)]


def body_rule(r, cols, names, ind=""):
    b = rule("body", [("grid-template-columns", cols)], r, ind)
    return b[:-1] + areas(r, 1, names, ind) + b[-1:]


# ---------------------------------------------------------------- ruler of the widths
RX0, RX1, RMAX = 160, 1760, 1400


def rx(px):
    return RX0 + (RX1 - RX0) * px / RMAX


def ruler(img, lt, k, zones, marks, y=600):
    """zones = [(from, to, name, colour, time)], marks = [(px, time)]."""
    L4.shape(img, k, lambda d: (d.rounded_rectangle((RX0, y, RX1, y + 110), 16, fill=(18, 34, 66, 255), outline=(120, 140, 185, 255), width=3),
                                [d.line((rx(p), y + 110, rx(p), y + (132 if p % 200 == 0 else 122)), fill=(150, 168, 205, 255), width=3) for p in range(0, 1401, 100)]))
    for a, b, s, c, t in zones:
        q = float(come(lt, t, 0.7))
        if q > 0.02:
            x0, x1 = rx(a), rx(a) + (rx(b) - rx(a)) * q
            L4.shape(img, k * min(1, q * 2), lambda d: d.rounded_rectangle((x0 + 3, y + 4, max(x0 + 8, x1 - 3), y + 106), 12, fill=tuple(c) + (255,)))
            txt(img, ((rx(a) + rx(b)) / 2, y + 55), s, 46, INK, k * come(lt, t + 0.4))
    for p, t in marks:
        q = k * come(lt, t)
        if q > 0:
            L4.shape(img, q, lambda d: d.line((rx(p), y - 22, rx(p), y + 140), fill=HOT + (255,), width=6))
            write(img, (rx(p), y + 170), f"{p}px", mono(44), GOLD_HI, q)


def query(img, lt, k, conds, ts, size=52):
    """The @media line in a wide card; each condition opens at its time."""
    card(img, (110, 270, 1810, 430), k, GOLD, glow=1.0)
    f = mono(size)
    parts = [("@media ", PINK, 0.3)]
    for i, (c, t) in enumerate(zip(conds, ts)):
        if i:
            parts.append(("and ", PINK, t))
        parts.append((c + " ", GREEN, t))
    x = 960 - f.getlength("".join(p[0] for p in parts).rstrip()) / 2
    for s, c, t in parts:
        write(img, (x, 350), s.rstrip(), f, c, k * come(lt, t), "lm")
        x += f.getlength(s)


# ================================================================ 00-03 viewport and media queries
def s00(img, lt, dur):
    """Everything is on screen from frame 0; the devices light up as they are named."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "មេរៀនទី ១៤ · Lesson 14", 44, GOLD, 1)
    txt(img, (S.W / 2, 185), "CSS Responsive Design", 92, WHITE)
    txt(img, (S.W / 2, 278), "One website for every screen", 46, GOLD_HI)
    tm, tt, tc, te = (at(n, p, dur) for p in ("ទូរស័ព្ទដៃ", "Tablet", "Computer", "ដូច្នេះ"))
    on = None if lt < tm or lt >= te else 2 if lt < tt else 1 if lt < tc else 0
    cs = three(img, 1, second, on, 0.52, 850)
    labels(img, cs, 1, NAMES, 905, on=on)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What is a Viewport?", 1)
    tv, td = at(n, "Viewport គឺជា", dur), at(n, "ទំហំរបស់វា", dur)
    if lt < td:
        to, _ = viewport(img, come(lt, 0.0, 0.4), 1280, second)
        a, b = to(0, 0), to(1280, (826 - 292 - 65) / 1.1)
        k = come(lt, tv)
        L4.shape(img, k, lambda d: d.rounded_rectangle((a[0] - 4, a[1] - 2, b[0] + 2, b[1]), 14, outline=HOT + (255,), width=10))
    else:
        cs = three(img, come(lt, td, 0.4), second)
        labels(img, cs, come(lt, td + 0.3), ("1280px", "768px", "375px"))
    say(img, lt, [(0.4, "Viewport", "Learn this first", GOLD_HI), (tv, "The Part We Can See", "ផ្ទៃនៃ Website នៅក្នុង Browser", GOLD_HI), (td, "Every Device is Different", "ទំហំខុសៗគ្នា", SKY)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "Viewport Meta Tag", 1)
    rows = [[("h", "<head>", SKY)], [("m", "  <meta", SKY), ("n", " name=", GOLD), ("n", '"viewport"', GREEN)], [("w", "        content=", GOLD), ("w", '"width=device-width,', GREEN)],
            [("i", "                 initial-scale=1.0", GREEN), ("i", '"', GREEN), ("m2", ">", SKY)], [("h2", "</head>", SKY)]]
    t = at(n, "ដូចដែល", dur)
    typing(img, lt, dur, n, rows, [("Website", "", SKY, "Every Device", "correct on every screen"), ("វ្យូផត មេតា", "m n w i m2", GOLD, "Viewport Meta Tag", '<meta name="viewport">'), ("ហេដ ថេក", "=h", SKY, "Inside the Head Tag", "<head>"),
                                   (t, "=w", GREEN, "Width of the Device", "width=device-width"), (t + 1.7, "=i", GREEN, "Normal Zoom", "initial-scale=1.0")], 58, (240, 262, 1680, 808), "index.html")
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Media Queries", 1)
    ts = at(n, "ទំហំអេក្រង់", dur)
    j = 0 if lt < ts else int((lt - ts) / 1.7 + 1) % 3
    small(img, come(lt, 0.0, 0.4), first(VWS[j]), VWS[j])
    rows = [[("m", "@media", PINK), ("c", " (max-width: 600px)", GREEN), ("m", " {", SOFT)], [("r", "  .box {", SKY)], [("r", "    background: orange;", GOLD)], [("r", "  }", SKY)], [("m2", "}", SOFT)]]
    typing(img, lt, dur, n, rows, [("Media Queries", "=m", PINK, "Media Queries", "@media"), ("Style", "r", GOLD, "Different Styles", "Style ខុសៗគ្នា"), ("លក្ខខណ្ឌ", "c", GREEN, "A Condition", "លក្ខខណ្ឌ"),
                                   ("ទំហំអេក្រង់", "=c", GREEN, "Screen Size", "max-width: 600px"), ("ដូច្នេះ", "", GOLD_HI, "Good on Every Device", "គ្រប់ឧបករណ៍")], 50)
    finish(img)


# ================================================================ 04-07 the page before
def s04(img, lt, dur):
    n = "04"
    title(img, "HTML Code", 1)
    ts = [at(n, p, dur) for p in ("ណាវ", "អាសាយ", "មេន និង", "ហ្វូតធ័រ")]
    td = at(n, "Div", dur)
    k = come(lt, 0.0, 0.4)
    to, r = small(img, k, OLD, 1280)
    for i, q in enumerate(("nav", "aside", "main", "footer")):
        end = ts[i + 1] if i < 3 else td - 0.4
        fr(img, to, r[q], HOT, come(lt, ts[i], 0.3) * (1 - come(lt, end, 0.2)), -4)
    for q in r["divs"]:
        fr(img, to, q, HOT, come(lt, td), 3)
    t1 = lambda s, p: [(p, f"<{s}>", SKY), (p, s, WHITE), (p, f"</{s}>", SKY)]
    rows = [t1("nav", "a"), t1("aside", "b"), [("c", "<main>", SKY)]] + [[("d", "  <div>", SKY), ("d", f"Box {i}", WHITE), ("d", "</div>", SKY)] for i in range(1, 5)] + [[("c2", "</main>", SKY)], t1("footer", "e")]
    typing(img, lt, dur, n, rows, [("Element", "", GOLD_HI, "4 Main Elements", "ធាតុសំខាន់ៗបួន"), ("ណាវ", "=a", GOLD, "Nav", "<nav>"), ("អាសាយ", "=b", GOLD, "Aside", "<aside>"), ("មេន និង", "=c =d =c2", GOLD, "Main", "<main>"), ("ហ្វូតធ័រ", "=e", GOLD, "Footer", "<footer>"),
                                   ("Div", "=d", GREEN, "4 Child Elements", "<div> inside <main>")], 40, name="index.html")
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "Our First Result", 1)
    viewport(img, come(lt, 0.0, 0.4), 1280, fixed(OLD))
    say(img, lt, [(0.4, "Connected to CSS", "style.css", SKY), (at(n, "Background Color", dur), "Background Color", "background-color", GOLD_HI), (at(n, "Layout", dur), "Layout and Position", "grid, flex", SKY),
                  (at(n, "ទំហំរបស់", dur), "Size", "width, height", GREEN), (at(n, "នេះជា", dur), "The First Result", "លទ្ធផលដំបូង", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Test the Screen Size", 1)
    ti, td, tt, tm = at(n, "Inspect", dur), at(n, "Desktop", dur), at(n, "Tablet", dur), at(n, "Mobile", dur)
    viewport(img, come(lt, 0.0, 0.4), glide(lt, 1280, (tt, 768), (tm, 375), d=0.8), fixed(OLD))
    say(img, lt, [(ti, "Open Developer Tools", "Right-click, then Inspect (or F12)", GOLD_HI), (at(n, "ប្ដូរទំហំ", dur), "Toggle Device Toolbar", "ប្ដូរទំហំអេក្រង់", SKY), (td, "Desktop", "1280px", GREEN), (tt, "Tablet", "768px", GREEN), (tm, "Mobile", "375px", GREEN)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "Not Responsive Yet", 1)
    tz, tl, tr = at(n, "ពង្រីក", dur), at(n, "Layout", dur), at(n, "មានន័យថា", dur)
    if lt < tr:
        viewport(img, come(lt, 0.0, 0.4), glide(lt, 1280, (tz - 0.4, 768), (tz + 1.4, 375)), fixed(OLD))
    else:
        cs = three(img, come(lt, tr, 0.4), fixed(OLD), 2 if lt >= tr + 1 else None)
        labels(img, cs, come(lt, tr + 0.3), ("1280px", "768px", "375px"))
    say(img, lt, [(tz, "Change the Width", "ពង្រីក ឬបង្រួមអេក្រង់", SKY), (tl, "The Layout Stays the Same", "នៅតែដដែល", PINK), (tr, "The Boxes Are Too Narrow", "on a small screen", PINK)])
    finish(img)


# ================================================================ 08-14 desktop first
def s08(img, lt, dur):
    n = "08"
    title(img, "Tablet: Media Query", 1)
    k = come(lt, 0.0, 0.4)
    t0, tq, t1, t2 = at(n, "Tablet", dur), at(n, "Media Query", dur), at(n, "មីន វីត", dur), at(n, "ម៉ាក់ វីត", dur)
    query(img, lt, k, ("(min-width: 601px)", "(max-width: 1024px)"), (t1, t2))
    ruler(img, lt, k, [(601, 1024, "Tablet", ORANGE, t2)], [(601, t1), (1024, t2)])
    say(img, lt, [(t0, "Style for Tablet", "អេក្រង់ទំហំ Tablet", SKY), (tq, "Media Query", "@media", PINK), (t1, "From 601px", "min-width: 601px", GREEN), (t2, "Up to 1024px", "max-width: 1024px", GREEN)])
    finish(img)


BOX = "main div"


def s09(img, lt, dur):
    n = "09"
    title(img, "Tablet: The Code", 1)
    tr, tc = at(n, "ពណ៌ក្រហម", dur), at(n, "ពីរជួរឈរ", dur)
    small(img, come(lt, 0.0, 0.4), Mode(cols=2 if lt >= tc + 0.4 else 4, col=mix(LIGHT, RED, float(come(lt, tr + 0.3, 0.4)))), 768)
    rows = media("(min-width: 601px)", "(max-width: 1024px)") + rule(BOX, [("background-color", "red"), ("flex", "0 0 calc(50% - 10px)")], 0, "  ") + END
    typing(img, lt, dur, n, rows, [("Media Query", "=m", PINK, "Media Query", "@media"), ("មីន វីត", "c0", GREEN, "From 601px", "min-width: 601px"), ("ម៉ាក់ វីត", "c1", GREEN, "Up to 1024px", "max-width: 1024px"), ("Background", "s0 p00", GOLD, "Style of the Box", "background-color"),
                                   ("ពណ៌ក្រហម", "v00", GREEN, "Red", "background-color: red;"), ("ពីរជួរឈរ", "p01 v01", GREEN, "2 Columns", "flex: 0 0 calc(50% - 10px);")])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "Tablet: The Result", 1)
    t1, t2, ts, tb, tr = at(n, "ប្រាំមួយរយ", dur), at(n, "មួយពាន់", dur), at(n, "ទើប Style", dur), at(n, "ពីរជួរឈរ", dur), at(n, "ពណ៌ក្រហម", dur)
    viewport(img, come(lt, 0.0, 0.4), glide(lt, 1200, (t1 - 0.6, 601), (t2 - 0.3, 1024), (tb - 0.6, 768)), first)
    say(img, lt, [(t1, "From 601px", "min-width", GREEN), (t2, "Up to 1024px", "max-width", GREEN), (ts, "Now the Style Works", "@media", PINK), (tb, "2 Columns", "ពីរជួរឈរ", GOLD_HI), (tr, "Red Background", "background-color: red;", PINK)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "Mobile: Media Query", 1)
    k = come(lt, 0.0, 0.4)
    t0, t1, tm = at(n, "Mobile", dur), at(n, "ម៉ាក់ វីត", dur), at(n, "មានន័យថា", dur)
    query(img, lt, k, ("(max-width: 600px)",), (t1,), 62)
    ruler(img, lt, k, [(0, 600, "Mobile", GOLD, t1 + 0.5), (601, 1024, "Tablet", (120, 140, 185), 0.2)], [(600, t1)])
    say(img, lt, [(t0, "Style for Mobile", "ទូរស័ព្ទដៃ", SKY), (t1, "Only Max-width", "max-width: 600px", GREEN), (tm, "600px or Smaller", "600px ឬតូចជាងនេះ", GOLD_HI)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "Mobile: The Code", 1)
    ta, tc, tg = at(n, "Display None", dur), at(n, "1FR", dur), at(n, "Grid Template Areas", dur)
    m = Mode(lt < ta + 0.4, 0 if lt >= tc + 0.4 else 300, 4)
    small(img, come(lt, 0.0, 0.4), m, 375)
    rows = media("(max-width: 600px)") + rule("aside", [("display", "none")], 0, "  ") + body_rule(1, "1fr", ("nav", "main", "footer"), "  ") + END
    typing(img, lt, dur, n, rows, [("Aside", "s0", SKY, "Hide the Sidebar", "aside"), ("Display None", "p00 v00", GREEN, "Hidden", "display: none;"), ("Body", "s1", SKY, "Body", "the grid container"), ("Grid Template Columns", "p10", GOLD, "Property", "grid-template-columns"),
                                   ("1FR", "v10", GREEN, "1 Column", "grid-template-columns: 1fr;"), ("Grid Template Areas", "p11", GOLD, "Property", "grid-template-areas"), ("Nav, Main", "v11", GREEN, "Nav, Main, Footer", "no aside")], 40, TALL)
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "Mobile: The Boxes", 1)
    to_, tf = at(n, "ពណ៌ទឹកក្រូច", dur), at(n, "100%", dur)
    small(img, come(lt, 0.0, 0.4), Mode(False, 0, 1 if lt >= tf + 0.4 else 4, mix(LIGHT, ORANGE, float(come(lt, to_ + 0.3, 0.4)))), 375)
    rows = media("(max-width: 600px)") + rule(BOX, [("background-color", "orange"), ("flex", "0 0 100%")], 0, "  ") + END
    typing(img, lt, dur, n, rows, [("Box", "=s0", SKY, "Boxes in Main", "main div"), ("Background", "p00", GOLD, "Property", "background-color"), ("ពណ៌ទឹកក្រូច", "v00", GREEN, "Orange", "background-color: orange;"), ("Flex", "p01", GOLD, "Property", "flex"),
                                   ("100%", "v01", GREEN, "Full Width", "flex: 0 0 100%;")])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    title(img, "The Result on 3 Screens", 1)
    tm, tt, td, te = at(n, "Mobile", dur), at(n, "Tablet", dur), at(n, "Desktop", dur), at(n, "នេះហើយ", dur)
    cs = three(img, come(lt, 0.0, 0.4), first, None if lt < tm or lt >= te else 2 if lt < tt else 1 if lt < td else 0)
    labels(img, cs, come(lt, 0.3), ("1280px", "768px", "375px"))
    say(img, lt, [(tm, "Mobile: 1 Column", "no sidebar", GOLD_HI), (tt, "Tablet: 2 Columns", "ពីរជួរឈរ", PINK), (td, "Desktop: First Layout", "រក្សា Layout ដើម", SKY), (te, "Media Queries", "a style for every screen size", GREEN)])
    finish(img)


# ================================================================ 15-20 mobile first
def s15(img, lt, dur):
    n = "15"
    title(img, "Mobile-First Design", 1)
    tm, tt, td = at(n, "អេក្រង់ Mobile", dur), at(n, "Tablet", dur), at(n, "Desktop", dur)
    k = come(lt, 0.0, 0.4)
    ks = [max(0.35, float(come(lt, t))) for t in (td, tt, tm)]
    sc, gap = 0.52, 110
    cs = three(img, k, second, 2 if tm <= lt < tt else 1 if tt <= lt < td else 0 if lt >= td else None, sc, order=(2, 1, 0), ks=ks, gap=gap)
    labels(img, cs, k, ("3. Desktop", "2. Tablet", "1. Mobile"), ks=ks)
    for a, b, t in ((2, 1, tt), (1, 0, td)):
        C.H.arrow(img, (cs[a] + VWS[a] * sc / 2 + 22, 600), (cs[b] - VWS[b] * sc / 2 - 22, 600), come(lt, t - 0.2), GOLD, 10)
    say(img, lt, [(tm, "Start with Mobile", "ចាប់ផ្ដើមពីអេក្រង់ Mobile", GOLD_HI), (tt, "Then Tablet", "add more CSS", SKY), (td, "Then Desktop", "add more CSS", GREEN)])
    finish(img)


def flow_row(img, lt, y, name, kinds, ts, k, on):
    card(img, (110, y, 1810, y + 270), k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
    write(img, (380, y + 135), name, mono(52), GOLD_HI if on else SOFT, k)
    for i, (j, t) in enumerate(zip(kinds, ts)):
        x, kk = 830 + i * 390, k * max(0.35, float(come(lt, t)))
        w, h = ((170, 104), (92, 122), (62, 116))[j]
        L4.shape(img, kk, lambda d: (d.rounded_rectangle((x - w / 2, y + 96 - h / 2, x + w / 2, y + 96 + h / 2), 14, fill=PAGE + (255,), outline=SKY + (255,), width=8),
                                     j == 0 and d.rounded_rectangle((x - 50, y + 156, x + 50, y + 166), 5, fill=SKY + (255,))))
        txt(img, (x, y + 215), NAMES[j], 44, WHITE, kk)
        if i:
            C.H.arrow(img, (x - 270, y + 96), (x - 120, y + 96), come(lt, t - 0.2), GOLD, 10)


def s16(img, lt, dur):
    n = "16"
    title(img, "Desktop-First vs Mobile-First", 1)
    k = come(lt, 0.0, 0.4)
    a = [at(n, p, dur) for p in ("Desktop មុន", "Tablet", "Mobile។")]
    tm, t0, t1 = at(n, "ចំណែក", dur), at(n, "ពីអេក្រង់តូច", dur), at(n, "អេក្រង់ធំ", dur)
    flow_row(img, lt, 245, "Desktop-First", (0, 1, 2), a, k, lt < tm)
    flow_row(img, lt, 545, "Mobile-First", (2, 1, 0), (t0, (t0 + t1) / 2, t1), k, lt >= tm)
    say(img, lt, [(a[0], "Desktop First", "what we did before", SKY), (tm, "Mobile First", "the opposite way", GOLD_HI), (t0, "Small Screen First", "ពីអេក្រង់តូច ទៅអេក្រង់ធំ", GREEN)])
    finish(img)


def s17(img, lt, dur):
    n = "17"
    title(img, "Start Again", 1)
    td, ts = at(n, "លុប", dur), at(n, "ចាប់ផ្ដើម", dur)
    old = media("(min-width: 601px)", "(max-width: 1024px)") + [[("x", "  main div { ... }", SKY)]] + END + media("(max-width: 600px)") + [[("x", "  aside, body, main div { ... }", SKY)]] + END
    out = float(come(lt, td + 1.3, 0.7))
    box = (300, 255, 1620, 815)
    if out < 0.99:
        b = code(img, box, come(lt, 0.0, 0.4), old, 48, {p: 1 - out for p in ("m", "m1", "c0", "c1", "x")})
        ring(img, union(list(b.values())), PINK, come(lt, td) * (1 - out), 8, 5)
    else:
        code(img, box, 1, [[("a", "/* Mobile-First */", SOFT)], [("b", "", SOFT)], [("a", "", SOFT)]], 60, {"a": come(lt, ts, 0.5)})
    say(img, lt, [(td, "Delete the Old Media Queries", "លុប Media Query ចាស់", PINK), (ts, "Write a New Style", "សរសេរ Style ជាថ្មី", GOLD_HI), (at(n, "Mobile-First", dur), "Mobile-First", "start with the small screen", GREEN)])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "Base Style: Layout", 1)
    ta, tc = at(n, "Display None", dur), at(n, "Column តែមួយ", dur)
    small(img, come(lt, 0.0, 0.4), Mode(lt < ta + 0.4, 0 if lt >= tc + 0.4 else 300, 4), 375)
    rows = rule("aside", [("display", "none")], 0) + body_rule(1, "1fr", ("nav", "main", "footer"))
    typing(img, lt, dur, n, rows, [("អាសាយ", "s0", SKY, "Hide the Sidebar", "aside"), ("Display None", "p00 v00", GREEN, "Hidden", "display: none;"), ("Body", "s1", SKY, "Body", "the grid container"), ("Grid Template Columns", "p10", GOLD, "Property", "grid-template-columns"),
                                   ("Column តែមួយ", "v10", GREEN, "1 Column", "grid-template-columns: 1fr;"), ("Grid Template Areas", "p11", GOLD, "Property", "grid-template-areas"), ("ណាវ", "v11", GREEN, "From Top to Bottom", "nav, main, footer")], 42, TALL)
    finish(img)


def s19(img, lt, dur):
    n = "19"
    title(img, "Base Style: The Boxes", 1)
    tf = at(n, "100%", dur)
    small(img, come(lt, 0.0, 0.4), Mode(False, 0, 1 if lt >= tf + 0.4 else 4), 375)
    typing(img, lt, dur, n, rule(BOX, [("flex", "0 0 100%")]), [("Box", "=s0", SKY, "Boxes in Main", "main div"), ("Flex", "p00", GOLD, "Property", "flex"), ("100%", "v00", GREEN, "Full Width", "flex: 0 0 100%;"),
                                                               ("Base Style", "", GOLD_HI, "Base Style", "Style គោល"), ("សម្រាប់ Mobile", "", SKY, "For Mobile First", "no @media here")], 58)
    finish(img)


def s20(img, lt, dur):
    n = "20"
    title(img, "The Base Style on Every Screen", 1)
    tm, tz, tt, td, ts, tb = (at(n, p, dur) for p in ("Mobile", "ពង្រីក", "Tablet", "Desktop", "វានៅតែ", "ព្រោះ"))
    viewport(img, come(lt, 0.0, 0.4), glide(lt, 375, (tt - 0.5, 768), (td - 0.1, 1280)), fixed(BASE))
    say(img, lt, [(tm, "Good on Mobile", "375px", GREEN), (tz, "Make the Screen Bigger", "Tablet, Desktop", SKY), (ts, "Still 1 Column", "ជួរឈរតែមួយដដែល", PINK), (tb, "No Style for Big Screens Yet", "we need Media Queries", GOLD_HI)])
    finish(img)


# ================================================================ 21-27 bigger screens
def s21(img, lt, dur):
    n = "21"
    title(img, "Tablet: 768px and Up", 1)
    k = come(lt, 0.0, 0.4)
    tt, tq, t1, tm = at(n, "Tablet", dur), at(n, "Media Query", dur), at(n, "មីន វីត", dur), at(n, "មានន័យថា", dur)
    query(img, lt, k, ("(min-width: 768px)",), (t1,), 62)
    ruler(img, lt, k, [(0, 767, "Mobile", (120, 140, 185), 0.2), (768, 1400, "768px and up", GOLD, tm)], [(768, t1)])
    say(img, lt, [(tt, "From Tablet Size", "ចាប់ពីទំហំ Tablet ឡើងទៅ", SKY), (tq, "Media Query", "@media", PINK), (t1, "Min-width", "min-width: 768px", GREEN), (tm, "768px or Bigger", "768px ឡើងទៅ", GOLD_HI)])
    finish(img)


def s22(img, lt, dur):
    n = "22"
    title(img, "Tablet: Layout", 1)
    tc = at(n, "300 Pixel", dur)
    small(img, come(lt, 0.0, 0.4), Mode(False, 300 if lt >= tc + 0.4 else 0, 1), 768)
    rows = media("(min-width: 768px)") + body_rule(0, "300px 1fr", ("nav nav", "aside main", "footer footer"), "  ") + END
    typing(img, lt, dur, n, rows, [("Body", "=s0", SKY, "Body", "the grid container"), ("Grid Template Columns", "p00", GOLD, "Property", "grid-template-columns"), ("300 Pixel", "v00", GREEN, "2 Columns", "300px and 1fr"), ("Grid Template Areas", "p01", GOLD, "Property", "grid-template-areas"),
                                   ("Nav", "v01", GREEN, "A Place for Every Element", "nav / aside main / footer")], 40)
    finish(img)


def s23(img, lt, dur):
    n = "23"
    title(img, "Tablet: Aside and Boxes", 1)
    ta, tf, ty = at(n, "Display Block", dur), at(n, "50%", dur), at(n, "ពណ៌លឿង", dur)
    small(img, come(lt, 0.0, 0.4), Mode(lt >= ta + 0.4, 300, 2 if lt >= tf + 0.4 else 1, mix(LIGHT, YELLOW, float(come(lt, ty + 0.3, 0.4)))), 768)
    rows = media("(min-width: 768px)") + rule("aside", [("display", "block")], 0, "  ") + rule(BOX, [("flex", "0 0 calc(50% - 10px)"), ("background-color", "yellow")], 1, "  ") + END
    typing(img, lt, dur, n, rows, [("Aside", "s0", SKY, "Show the Sidebar", "aside"), ("Display Block", "p00 v00", GREEN, "Visible Again", "display: block;"), ("Box", "s1", SKY, "Boxes in Main", "main div"), ("Flex", "p10", GOLD, "Property", "flex"),
                                   ("50%", "v10", GREEN, "2 Columns", "calc(50% - 10px)"), ("ពណ៌លឿង", "p11 v11", GREEN, "Yellow", "background-color: yellow;")], 42)
    finish(img)


def s24(img, lt, dur):
    n = "24"
    title(img, "Tablet: The Result", 1)
    t1, ts, tb, ty = at(n, "ប្រាំពីររយ", dur), at(n, "Sidebar", dur), at(n, "Box", dur), at(n, "ពណ៌លឿង", dur)
    viewport(img, come(lt, 0.0, 0.4), glide(lt, 480, (t1 - 1.3, 768), (t1 + 1.6, 960)), second)
    say(img, lt, [(t1, "768px and Up", "min-width: 768px", GREEN), (ts, "The Sidebar is Back", "display: block;", GOLD_HI), (tb, "2 Columns", "ពីរជួរឈរ", SKY), (ty, "Yellow Background", "background-color: yellow;", GOLD_HI)])
    finish(img)


def s25(img, lt, dur):
    n = "25"
    title(img, "Desktop: 1025px and Up", 1)
    k = come(lt, 0.0, 0.4)
    td, tq, t1, tm = at(n, "Desktop", dur), at(n, "Media Query", dur), at(n, "មីន វីត", dur), at(n, "មានន័យថា", dur)
    query(img, lt, k, ("(min-width: 1025px)",), (t1,), 62)
    ruler(img, lt, k, [(0, 767, "Mobile", (120, 140, 185), 0.2), (768, 1024, "Tablet", (150, 168, 205), 0.2), (1025, 1400, "Desktop", GOLD, tm)], [(1025, t1)])
    say(img, lt, [(td, "Style for Desktop", "the big screen", SKY), (tq, "One More Media Query", "@media", PINK), (t1, "Min-width", "min-width: 1025px", GREEN), (tm, "1025px or Bigger", "1025px ឡើងទៅ", GOLD_HI)])
    finish(img)


def s26(img, lt, dur):
    n = "26"
    title(img, "Desktop: The Code", 1)
    tf, tg = at(n, "25%", dur), at(n, "ពណ៌បៃតង", dur)
    small(img, come(lt, 0.0, 0.4), Mode(cols=4 if lt >= tf + 0.4 else 2, col=mix(YELLOW, CGREEN, float(come(lt, tg + 0.3, 0.4)))), 1280)
    rows = media("(min-width: 1025px)") + rule(BOX, [("flex", "0 0 calc(25% - 10px)"), ("background-color", "green")], 0, "  ") + END
    typing(img, lt, dur, n, rows, [("Body", "", SKY, "Body and Aside", "the same as Tablet"), ("សម្រាប់ Box", "s0", SKY, "Boxes in Main", "main div"), ("Flex", "p00", GOLD, "Property", "flex"), ("25%", "v00", GREEN, "4 Columns", "calc(25% - 10px)"),
                                   ("ពណ៌បៃតង", "p01 v01", GREEN, "Green", "background-color: green;")])
    finish(img)


def s27(img, lt, dur):
    n = "27"
    title(img, "Desktop: The Result", 1)
    ts, tb, tg = at(n, "Sidebar", dur), at(n, "Box", dur), at(n, "ពណ៌បៃតង", dur)
    to, r = viewport(img, come(lt, 0.0, 0.4), glide(lt, 960, (0.3, 1280)), second)
    if lt > 1.8:
        fr(img, to, r["aside"], HOT, come(lt, ts) * (1 - come(lt, tb, 0.3)), -4)
        for q in r["divs"]:
            fr(img, to, q, HOT, come(lt, tb), 4)
    say(img, lt, [(0.4, "Desktop", "1025px and up", SKY), (ts, "The Sidebar Stays", "aside", GOLD_HI), (tb, "4 Boxes in One Row", "ជួរដេកតែមួយ", GREEN), (tg, "Green Background", "background-color: green;", GREEN)])
    finish(img)


# ================================================================ 28-30 summary, end
def s28(img, lt, dur):
    n = "28"
    title(img, "3 Layouts for 3 Screens", 1)
    tm, tt, td = at(n, "Mobile", dur), at(n, "Tablet", dur), at(n, "Desktop", dur)
    ks = [max(0.4, float(come(lt, t))) for t in (td, tt, tm)]
    cs = three(img, come(lt, 0.0, 0.4), second, 2 if tm <= lt < tt else 1 if tt <= lt < td else 0 if lt >= td else None, order=(2, 1, 0), ks=ks)
    labels(img, cs, 1, ("1025px and up", "768px - 1024px", "up to 767px"), ks=ks)
    say(img, lt, [(tm, "Mobile: 1 Column", "ជួរឈរតែមួយ", GOLD_HI), (tt, "Tablet: 2 Columns", "ពីរជួរឈរ", GOLD_HI), (td, "Desktop: 4 Columns", "បួនជួរឈរ", GREEN)])
    finish(img)


def s29(img, lt, dur):
    n = "29"
    title(img, "Lesson Summary", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, p, dur) for p in ("Viewport", "Media Queries", "Mobile-First")]
    tm, tt, td, te = at(n, "Mobile", dur), at(n, "Tablet", dur), at(n, "Desktop", dur), at(n, "ក្នុងមេរៀន", dur)
    if lt < te:
        cs = three(img, k, second, 2 if tm <= lt < tt else 1 if tt <= lt < td else 0 if td <= lt else None)
        labels(img, cs, k, NAMES)
    else:
        for i, (s, a, b, t) in enumerate((("Viewport", "The part of the website", "we can see", ts[0]), ("Media Queries", "A style for", "every screen size", ts[1]), ("Mobile-First", "Start small,", "then go bigger", ts[2]))):
            x, on = 75 + i * 595, lt >= t
            kk = max(0.4 * come(lt, te, 0.4), come(lt, t))
            card(img, (x, 260, x + 580, 800), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
            txt(img, (x + 290, 340), s, 60, GOLD_HI, kk)
            c = x + 290
            if i == 0:
                L4.shape(img, kk, lambda d: (d.rounded_rectangle((c - 150, 410, c + 150, 610), 18, fill=PAGE + (255,), outline=SKY + (255,), width=6), d.rectangle((c - 128, 450, c + 128, 592), outline=HOT + (255,), width=8)))
            elif i == 1:
                write(img, (c, 470), "@media", mono(64), PINK, kk)
                write(img, (c, 560), "(min-width: 768px)", mono(42), GREEN, kk)
            else:
                L4.shape(img, kk, lambda d: [d.rounded_rectangle((c + a_ - w / 2, 610 - h, c + a_ + w / 2, 610), 12, fill=PAGE + (255,), outline=SKY + (255,), width=6) for a_, w, h in ((-185, 66, 120), (-70, 108, 150), (115, 210, 180))])
            txt(img, (c, 680), a, 40, WHITE, kk, weight="Medium")
            txt(img, (c, 735), b, 40, WHITE, kk, weight="Medium")
    say(img, lt, [(0.4, "Responsive Design", "one website for every screen", GOLD_HI), (te, "What We Learned", "ក្នុងមេរៀននេះ", SKY), (at(n, "ស្អាត", dur), "Beautiful and Easy to Use", "on every device", GREEN)])
    finish(img)


def s30(img, lt, dur):
    n = "30"
    tt, tb, te = at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Responsive Design", k)
        person(img, 300, 520, 120, k, lt, wave=lt > tt)
        for j, x in ((0, 620), (1, 1255), (2, 1650)):
            dev(img, j, x, 790, 0.44, second(VWS[j]), k)
        pair(img, 300, 940, "Responsive Design", "one website for every screen", 46, k * (1 - come(lt, tt - 0.3, 0.3)), GOLD_HI)
        pair(img, 300, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 300, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
