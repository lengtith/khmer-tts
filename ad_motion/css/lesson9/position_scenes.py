"""CSS Positioning (CSS lesson 09, Seksaa Tech): motion style 1 `clean`, same look as lessons 3-7 (helpers reused). 16:9 only.
One function per script line, s00..s46; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Web pages are drawn in CSS px x a scale, so 20px on screen is 20px in the code.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7)]
import css_scenes as C  # noqa: E402
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from background_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                               come, seg, mono, txt, write, pair, shape, card, ring, union,
                               code, finish, person, tag_pill, mix, notes, frame, end_card)
from typography_scenes import track, face  # noqa: E402
from border_scenes import E, web, tile, PAGE  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"03": 0.8, "05": 0.4, "07": 0.6, "09": 2.4, "11": 0.6, "12": 0.6, "14": 0.6, "16": 0.8, "18": 0.8, "20": 0.6, "21": 0.6, "22": 0.6,
         "23": 0.6, "25": 1.0, "27": 0.8, "28": 1.4, "29": 0.8, "32": 0.6, "33": 1.0, "34": 0.6, "36": 0.8, "37": 0.8, "40": 0.6, "42": 1.0,
         "43": 0.8, "44": 0.8, "45": 0.8, "46": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
A, B, NOTE = L4.A, L4.B, L4.NOTE                 # editor, browser, label
LEFT, FULL = (80, 270, 1130, 810), (200, 260, 1720, 810)
PINK, PURPLE, RED = (255, 130, 170), (92, 70, 214), (225, 40, 50)
HOT, INKY = (226, 130, 10), (190, 90, 0)          # frame and measure colours on a white page
LINE, GHOST = (150, 160, 185), (234, 238, 247)
HEADS = ["Static", "Relative", "Absolute", "Fixed", "Sticky", "z-index"]


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def title(img, s, k=1):
    txt(img, (S.W / 2, 145), s, 80, WHITE, k)


def head(img, i, k=1, more=""):
    title(img, f"{i + 1}. {HEADS[i]}" + (f": {more}" if more else ""), k)


# ---------------------------------------------------------------- things on a web page (CSS px)
COL = (SKY, GOLD, GREEN)


def bx(i, x, y, w=130, h=46, s=None, ts=15):
    return E(x, y, w, h, COL[i], rad=(4,) * 4, text=s if s is not None else f"Box {i + 1}", ts=ts, tc=NAVY)


def ghost(x, y, w, h, s="", ts=11, col=LINE):
    return E(x, y, w, h, GHOST, bd=1.4 if col == LINE else 2.4, bdc=tuple(int(v) for v in col), st="dashed", text=s, ts=ts, tc=(110, 120, 150))


def stack(x=20, y=12, w=130, h=46, gap=10, dx=0.0, dy=0.0, gh=False, up=0.0, ts=15):
    """Box 1-3 in normal flow. dx, dy move Box 2; gh = its first place (True or a colour); up 0..1 = Box 3 closes the gap (Box 2 left the flow)."""
    st = h + gap
    out = [bx(0, x, y, w, h, ts=ts), bx(2, x, round(y + st * (2 - up), 2), w, h, ts=ts)]
    if gh and abs(dx) + abs(dy) > 0.3:               # nothing to see under the box before it moves
        out.insert(0, ghost(x, y + st, w, h, col=LINE if gh is True else gh))
    return out + [bx(1, round(x + dx, 2), round(y + st + dy, 2), w, h, ts=ts)]


def parent(x, y, w, h, s="", col=SKY):
    return E(x, y, w, h, (226, 237, 255), rad=(5,) * 4, bd=2, bdc=tuple(col), text=s, ts=13, tc=(70, 100, 160))


def lines_(w, s, y0, h, n=9, x=16, step=44, right=16):
    """Content of a long page, scrolled by s; only what can be seen (page height h)."""
    out = []
    for i in range(n):
        y = round(y0 + i * step - s, 2)
        if -step < y < h:
            cw = w - x - right
            out += [E(x, y, cw, step - 8, WHITE, rad=(4,) * 4, bd=1, bdc=(208, 216, 232)),
                    E(x + 9, y + 8, cw * (0.3 + 0.07 * (i % 3)), 6, (92, 104, 134), rad=(3,) * 4),
                    E(x + 9, y + 21, cw * (0.62 + 0.08 * (i % 2)), 4, (190, 198, 216), rad=(2,) * 4)]
    return out


def bar(w, h, s, top):
    """Scroll bar: s of top px scrolled."""
    n = h * 0.45
    return [E(w - 7, 3, 5, h - 6, (225, 230, 240), rad=(2.5,) * 4), E(w - 7, round(3 + (h - 6 - n) * s / top, 2), 5, n, (120, 132, 160), rad=(2.5,) * 4)]


def btn(x, y, w=74, h=26, s="Button", col=GOLD, tc=NAVY, ts=12):
    return E(x, y, w, h, col, rad=(h / 2,) * 4, sh=(0, 3, 7, (40, 60, 110, 0.35)), text=s, ts=ts, tc=tc)


def header(x, y, w, h=26, s="Header"):
    return E(x, y, w, h, PURPLE, rad=(3,) * 4, sh=(0, 2, 6, (40, 60, 110, 0.3)), text=s, ts=13, tc=WHITE)


def size_of(box, sc):
    """Page size in CSS px of a browser box (62 px bar)."""
    return (box[2] - box[0] - 6) / sc, (box[3] - box[1] - 65) / sc


def fr(img, to, e, col, k, pad=6):
    a, b = to(e[0], e[1]), to(e[0] + e[2], e[1] + e[3])
    shape(img, k, lambda d: d.rounded_rectangle((a[0] - pad, a[1] - pad, b[0] + pad, b[1] + pad), min(12 + pad, (b[1] - a[1]) / 2 + pad), outline=tuple(col) + (255,), width=5))


def dim(img, p, q, k, s, side=1, size=36, col=INKY):
    """Measure line p -> q with end ticks and a label beside it."""
    if k <= 0:
        return
    v = abs(p[0] - q[0]) < 2
    q = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)

    def d_(d):
        d.line(p + q, fill=col + (255,), width=6)
        for x, y in (p, q):
            d.line((x - 11, y, x + 11, y) if v else (x, y - 11, x, y + 11), fill=col + (255,), width=5)
    shape(img, 1, d_)
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if v:
        write(img, (m[0] + 22 * side, m[1]), s, mono(size), col, k, "lm" if side > 0 else "rm")
    else:
        write(img, (m[0], m[1] + 34 * side), s, mono(size), col, k)


def edges(img, to, out, inn, ks, names=("top", "right", "bottom", "left")):
    """Four measures from the edges of `out` to the element `inn` (x, y, w, h)."""
    ox, oy, ow, oh = out
    x, y, w, h = inn
    cx, cy = x + w / 2, y + h / 2
    for j, (p, q, sd) in enumerate((((cx, oy), (cx, y), 1), ((ox + ow, cy), (x + w, cy), -1), ((cx, oy + oh), (cx, y + h), 1), ((ox, cy), (x, cy), -1))):
        dim(img, to(*p), to(*q), ks[j], names[j], sd)


# ---------------------------------------------------------------- code
def sheet(img, k, rules, a=None, size=58, box=A):
    """style.css with rules [(selector, [(property, value)...])]. Parts: s0, p00, v00, p01... (rule, line). a = {part: open}."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    rows, names = [], []
    for r, (sel, decls) in enumerate(rules):
        rows.append([(sel, SKY, g(f"s{r}")), (" {", SOFT, g(f"s{r}"))]); names.append([f"s{r}", "{"])
        for j, (p, v) in enumerate(decls):
            pn, vn = f"p{r}{j}", f"v{r}{j}"
            rows.append([("  " + p, GOLD, g(pn)), (":", SOFT, g(pn)), (" " + v, GREEN, g(vn)), (";", SOFT, g(vn))]); names.append([pn, ":", vn, ";"])
        rows.append([("}", SOFT, g(f"s{r}"))]); names.append(["}"])
    out = {}
    for row, nm in zip(L2.ed(img, box, k, "style.css", rows, size), names):
        out.update(zip(nm, row))
    return out


def typing(img, lt, dur, n, rules, cues, size=58):
    """Code typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]. Returns the cue times."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            if p == "s0" and t > ts[0]:             # the selector is there from the start; the cue only rings it
                continue
            a.setdefault(p, come(lt, t, 0.7))
    if n == "32":
        a.update(p00=1, v00=1)                    # the position line is there first: z-index needs it
    b = sheet(img, come(lt, 0.0, 0.4), rules, a, size)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        ring(img, union([b[p] for p in parts.split()]), col, come(lt, t + 0.35) * (1 - off), 7, 4)
    notes(img, lt, *NOTE, [(t, big, small, col) for (_, _, _, col, big, small), t in zip(cues, ts)], 52)
    return ts


def say(img, lt, items):
    notes(img, lt, *NOTE, items, 52)


def info(img, y, k, en, small, col, on=0.0, h=150):
    """Card beside the page: code or term + a short line."""
    card(img, (1190, y, 1840, y + h), k, col, glow=on)
    txt(img, (1230, y + h * 0.34), en, 48, col, k, "lm")
    txt(img, (1230, y + h * 0.73), small, 36, WHITE, k, "lm", "Medium")


# ---------------------------------------------------------------- the five values (and z-index) as small pictures
DESC = ("Normal flow", "Moves from its place", "Placed in a parent", "Stays on the screen", "Sticks on scroll", "Front and back")


def mini(img, j, box, k, p=1.0, sc=2.4):
    """Light panel showing value j; p 0..1 plays it."""
    p = round(float(p), 3)
    w, h = (box[2] - box[0]) / sc, (box[3] - box[1]) / sc
    bw, bh = w * 0.5, h * 0.22
    if j < 2:
        x, y, st = w * 0.2, h * 0.11, bh + h * 0.06
        e = [bx(0, x, y, bw, bh, "1", 12), bx(2, x, y + 2 * st, bw, bh, "3", 12)]
        e = ([ghost(x, y + st, bw, bh)] if j and p > 0.03 else []) + e + [bx(1, x + 26 * p * j, y + st + 9 * p * j, bw, bh, "2", 12)]
    elif j == 2:
        x, y, pw, ph = w * 0.14, h * 0.16, w * 0.72, h * 0.68
        cw, ch = w * 0.24, h * 0.22
        e = [parent(x, y, pw, ph), bx(1, x + 6 + (pw - cw - 12) * p, y + 6, cw, ch, "", 12)]
    elif j == 3:
        e = lines_(w, 60 * p, 6, h, 6, 8, 34, 14) + bar(w, h, p, 1) + [btn(w - 52, h - 26, 38, 18, "")]
    elif j == 4:
        y = max(4.0, 34 - 60 * p)
        e = lines_(w, 60 * p, 60, h, 6, 8, 34, 14) + bar(w, h, p, 1) + [header(8, y, w - 22, 20, "")]
    else:
        e = [bx(i, w * (0.14 + 0.17 * i), h * (0.12 + 0.19 * i), w * 0.38, h * 0.38, "", 14) for i in range(3)]
    tile(img, box, k, sc, e)


def five(img, lt, ts, end, k0=0.35):
    """Five cards in a row, each lit when it is named."""
    for j, t in enumerate(ts):
        x, on = 60 + j * 364, 1.0 if t <= lt < (list(ts) + [end])[j + 1] else 0.0
        k = max(k0 * come(lt, 0.1 + j * 0.06), come(lt, t))
        card(img, (x, 270, x + 344, 790), k, GOLD if on else WHITE, glow=on)
        mini(img, j, (x + 20, 295, x + 324, 555), k, come(lt, t + 0.2, 1.3))
        txt(img, (x + 172, 635), HEADS[j], 50, GOLD_HI, k)
        txt(img, (x + 172, 715), DESC[j], 30, WHITE, k, weight="Medium")


def two(img, lt, k, items):
    """Two panels: items = [(code line, page elements, time, colour)] -> [to_px of each page]. Page = 320 x 160 CSS px."""
    out = []
    for j, (s, els, t, col) in enumerate(items):
        x = 80 + j * 890
        kk = max(0.4 * k, come(lt, t))
        card(img, (x, 255, x + 870, 805), kk, col, glow=1.0 if lt >= t else 0.0)
        write(img, (x + 435, 312), s, mono(44), col, kk)
        tile(img, (x + 35, 365, x + 835, 780), kk, 2.5, els)
        out.append(lambda px, py, x=x: (x + 35 + px * 2.5, 365 + py * 2.5))
    return out


# ================================================================ 00-03 what positioning is
def s00(img, lt, dur):
    """Everything is on screen from frame 0; then one element goes to a new position."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៩ · Lesson 09", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Positioning", 92, WHITE)
    txt(img, (S.W / 2, 296), "Static · Relative · Absolute · Fixed · Sticky", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    t, t2 = at(n, "CSS Positioning", dur), at(n, "កំណត់ទីតាំង", dur)
    p = track(lt, [(0, 0), (t2, 1)], 1.2)
    w, h = size_of((660, 375, 1800, 880), 2.5)
    e = (165 + 143 * p, 62 + 62 * p, 120, 44)
    els = [E(0, 0, w, 28, WHITE, sh=(0, 2, 7, (40, 60, 110, 0.2))), E(14, 8, 80, 12, None, text="My Website", ts=11, wt=700)]
    els += [bx(0, 20, 62, 120, 44, "", 13), *([ghost(165, 62, 120, 44)] if p > 0.02 else []), bx(2, 310, 62, 120, 44, "", 13)]
    els += [E(20, 126, 250, 7, (190, 198, 216), rad=(3,) * 4), E(20, 144, 200, 7, (190, 198, 216), rad=(3,) * 4), bx(1, *(round(v, 2) for v in e), "Element", 15)]
    to = web(img, (660, 375, 1800, 880), 1, 2.5, els, PAGE)
    fr(img, to, e, HOT, come(lt, t))
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "CSS Positioning", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("កំណត់ទីតាំង", "គ្រប់គ្រង", "កន្លែងណា")]
    spots = [(30, 20), (430, 24), (240, 74), (430, 128)]
    x = track(lt, [(0, 30)] + [(t, q[0]) for t, q in zip(ts, spots[1:])], 0.9)
    y = track(lt, [(0, 20)] + [(t, q[1]) for t, q in zip(ts, spots[1:])], 0.9)
    to = web(img, FULL, come(lt, 0.1), 2.5, [ghost(*q, 130, 46) for q in spots if abs(q[0] - x) + abs(q[1] - y) > 4] + [bx(1, x, y, 130, 46, "Element", 17)], PAGE)
    fr(img, to, (x, y, 130, 46), HOT, come(lt, ts[0] - 0.3))
    say(img, lt, [(ts[0], "Position of an Element", "where it shows on the Web Page", GOLD_HI), (ts[1], "You are in control", "choose the place with CSS", SKY)])
    finish(img)


def s02(img, lt, dur):
    title(img, "The position Property", come(lt, 0.0, 0.4))
    web(img, B, come(lt, 0.0, 0.4), 2.5, stack(), PAGE)
    typing(img, lt, dur, "02", [(".box", [("position", "static")])],
           [("CSS", 0, "s0", SKY, "Selector", ".box"), ("Position", 0, "p00", GOLD, "Property", "position"), ("របៀប", 0, "v00", GREEN, "Value", "how the element is placed")], 62)
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "5 Position Values", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in HEADS[:5]]
    five(img, lt, ts, dur)
    write(img, (960, 890), "position: " + HEADS[max(0, sum(lt >= t for t in ts) - 1)].lower() + ";", mono(56), GREEN, come(lt, ts[0]))
    finish(img)


# ================================================================ 1 Static
def s04(img, lt, dur):
    n = "04"
    head(img, 0, come(lt, 0.0, 0.4))
    td, tl = at(n, "Default Position", dur), at(n, "លំដាប់ធម្មតា", dur)
    to = web(img, FULL, come(lt, 0.1), 2.5, stack(24, 14, 470, 46, 10, ts=18), PAGE)
    for j in range(3):
        fr(img, to, (24, 14 + 56 * j, 470, 46), HOT, come(lt, tl + j * 0.45) * (1 - (come(lt, tl + (j + 1) * 0.45, 0.3) if j < 2 else 0)), 4)
    C.H.arrow(img, to(550, 18), to(550, 172), come(lt, tl, 1.4), HOT, 10)
    say(img, lt, [(td, "Default Position", "position: static;", GOLD_HI), (tl, "Normal Flow", "តាមលំដាប់ធម្មតា", SKY)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    head(img, 0)
    td, tl, tm = at(n, "ឌី អៃ វី", dur), at(n, "លំដាប់", dur), at(n, "ដោយមិនមាន", dur)
    k = come(lt, 0.0, 0.4)
    rows = [[("<div>", SKY, come(lt, td + j * 0.35)), (f"Box {j + 1}", WHITE, come(lt, td + j * 0.35)), ("</div>", SKY, come(lt, td + j * 0.35))] for j in range(3)]
    L2.ed(img, A, k, "index.html", rows, 58)
    full = stack()
    order = [full[0], full[2], full[1]]
    to = web(img, B, k, 2.5, [e for j, e in enumerate(order) if lt >= td + 0.3 + j * 0.35], PAGE)
    C.H.arrow(img, to(180, 18), to(180, 172), come(lt, tl, 1.2), HOT, 10)
    say(img, lt, [(td, "3 div Elements", "Box 1, Box 2, Box 3", SKY), (tl, "Top to Bottom", "one after the other", GOLD_HI), (tm, "No Special Position", "every box stays in its place", GREEN)])
    finish(img)


def s06(img, lt, dur):
    head(img, 0)
    web(img, B, come(lt, 0.0, 0.4), 2.5, stack(), PAGE)
    typing(img, lt, dur, "06", [(".box", [("position", "static")])],
           [("CSS", 0, "s0", SKY, "Selector", ".box"), ("Position", 0, "p00", GOLD, "Property", "position"), ("Static", 0, "v00", GREEN, "Value", "static")], 62)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    head(img, 0, 1, "Default Value")
    td, tn, ts = at(n, "Default Value", dur), at(n, "មិនសរសេរ", dur), at(n, "នៅតែប្រើ", dur)
    e = stack(95, 8, 130, 42, 8)
    two(img, lt, come(lt, 0.0, 0.4), [(".box { }", e, tn, SKY), (".box { position: static; }", e, td, GREEN)])
    say(img, lt, [(td, "Default Value", "static", GREEN), (tn, "No position written", "the browser uses static", SKY), (ts, "Same Result", "both are in the normal flow", GOLD_HI)])
    finish(img)


# ================================================================ 2 Relative
def s08(img, lt, dur):
    n = "08"
    head(img, 1, come(lt, 0.0, 0.4))
    tm, to_ = at(n, "ផ្លាស់ប្តូរ", dur), at(n, "ទីតាំងដើម", dur)
    p = track(lt, [(0, 0), (tm, 1)], 1.0)
    x, y, w, h = 232, 40, 140, 62
    to = web(img, FULL, come(lt, 0.1), 2.5, [bx(0, 52, y, w, h, ts=18), *([ghost(x, y, w, h, "original place" if p > 0.6 else "", 12)] if p > 0.02 else []), bx(2, 412, y, w, h, ts=18),
                                             bx(1, x + 42 * p, y + 66 * p, w, h, ts=18)], PAGE)
    fr(img, to, (x, y, w, h), HOT, come(lt, to_), 5)
    say(img, lt, [(at(n, "Relative", dur, 1), "Relative", "ផ្លាស់ទីពីទីតាំងដើម", GOLD_HI), (to_, "Original Position", "the box moves from its own place", SKY)])
    finish(img)


MOVES = (("top: 20px", "moves down", 0, 1), ("right: 20px", "moves left", -1, 0), ("bottom: 20px", "moves up", 0, -1), ("left: 20px", "moves right", 1, 0))


def s09(img, lt, dur):
    """top pushes the box DOWN, right pushes it LEFT...: named quickly by the voice, then shown again slowly."""
    n = "09"
    head(img, 1, 1, "Offsets")
    ts = [at(n, p, dur) for p in ("Top,", "Right,", "Bottom", "Left")]
    te = at(n, "ដើម្បីកំណត់", dur)
    step = max(0.8, (dur - PAD - te) / 4)
    times = ts + [te + j * step for j in range(4)]
    now = sum(lt >= t for t in times) - 1
    x = track(lt, [(0, 0)] + [(t, 20 * MOVES[j % 4][2]) for j, t in enumerate(times)], 0.4)
    y = track(lt, [(0, 0)] + [(t, 20 * MOVES[j % 4][3]) for j, t in enumerate(times)], 0.4)
    k = come(lt, 0.0, 0.4)
    w, h = size_of(LEFT, 3)
    cx, cy = w / 2 - 65, h / 2 - 26
    to = web(img, LEFT, k, 3, ([ghost(cx, cy, 130, 52)] if abs(x) + abs(y) > 0.3 else []) + [bx(1, cx + x, cy + y, 130, 52, "Element", 18)], PAGE)
    if now >= 0:
        _, _, dx, dy = MOVES[now % 4]
        a = come(lt, times[now], 0.35)
        m = (w / 2 + dx * 92, h / 2 + dy * 51)
        C.H.arrow(img, to(*m), to(m[0] + dx * 30, m[1] + dy * 24), a, HOT, 10)
    for j, (c, s, _, _) in enumerate(MOVES):
        on = 1.0 if now >= 0 and now % 4 == j else 0.0
        info(img, 270 + j * 138, max(0.35 * k, come(lt, ts[j])), c, s, GOLD if on else SKY, on, 126)
    say(img, lt, [(at(n, "Relative", dur), "Offset Properties", "top, right, bottom, left", GOLD_HI)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    head(img, 1)
    p = track(lt, [(0, 0), (at(n, "ម្ភៃ", dur) + 0.5, 20)], 0.9)
    web(img, B, come(lt, 0.0, 0.4), 2.5, stack(dy=p, gh=True), PAGE)
    typing(img, lt, dur, n, [(".box", [("position", "relative"), ("top", "20px")])],
           [("Position", 0, "p00", GOLD, "Property", "position"), ("Relative", 0, "v00", GREEN, "Value", "relative"), ("Top", 0, "p01", GOLD, "Property", "top"),
            ("ម្ភៃ", 0, "v01", GREEN, "Value", "20px")], 58)
    finish(img)


def moved(img, lt, k, p, t_down, t_space):
    """Box 2 is 20px lower; its first place stays empty."""
    to = web(img, LEFT, k, 2.5, stack(95, 12, 180, 46, 12, dy=p, gh=mix(LINE, RED, come(lt, t_space)), ts=18), PAGE)
    dim(img, to(292, 70), to(292, 90), come(lt, t_down + 0.6), "20px", 1, 44)
    dim(img, to(82, 70), to(82, 116), come(lt, t_space), "space", -1, 40, RED)


def s11(img, lt, dur):
    n = "11"
    head(img, 1, 1, "Result")
    td, ts = at(n, "ផ្លាស់ទីចុះក្រោម", dur), at(n, "ប៉ុន្តែ", dur)
    moved(img, lt, 1, track(lt, [(0, 0), (td, 20)], 1.0), td, ts)
    info(img, 340, max(0.3, come(lt, td)), "top: 20px", "The box moves down", GOLD, 1.0 if td <= lt < ts else 0.0, 170)
    info(img, 560, max(0.3, come(lt, ts)), "Original Space", "Still reserved", PINK, 1.0 if lt >= ts else 0.0, 170)
    say(img, lt, [(td, "Moves down 20px", "from its original position", GOLD_HI), (ts, "The Space Stays", "Box 3 does not move", PINK)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    head(img, 1, 1, "Remember")
    tv, tk = at(n, "ផ្លាស់ប្តូរ", dur), at(n, "ប៉ុន្តែ", dur)
    moved(img, lt, 1, 20, -9, tk)
    info(img, 340, max(0.3, come(lt, tv)), "What we see", "Changes", GOLD, 1.0 if tv <= lt < tk else 0.0, 170)
    info(img, 560, max(0.3, come(lt, tk)), "Document Flow", "Does not change", GREEN, 1.0 if lt >= tk else 0.0, 170)
    say(img, lt, [(tv, "Only the view moves", "position: relative;", GOLD_HI), (tk, "The space is kept", "in the Document Flow", GREEN)])
    finish(img)


# ================================================================ 3 Absolute
def s13(img, lt, dur):
    n = "13"
    head(img, 2, come(lt, 0.0, 0.4))
    tp, tr = at(n, "នៅទីតាំងជាក់លាក់", dur), at(n, "ដោយមិនរក្សា", dur)
    p, up = track(lt, [(0, 0), (tp, 1)], 1.0), track(lt, [(0, 0), (tr, 1)], 0.9)
    to = web(img, FULL, come(lt, 0.1), 2.5, stack(40, 14, 180, 46, 10, dx=350 * p, dy=-40 * p, gh=up < 0.05 and p > 0.02, up=up, ts=18), PAGE)
    fr(img, to, (390, 30, 180, 46), HOT, come(lt, tp + 0.9), 5)
    say(img, lt, [(at(n, "Absolute", dur, 1), "Absolute", "ដាក់នៅទីតាំងជាក់លាក់", GOLD_HI), (tr, "Out of the Document Flow", "no space is kept: Box 3 moves up", PINK)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    head(img, 2, 1, "Offsets")
    ts = [at(n, p, dur) for p in ("Top,", "Right,", "Bottom", "Left")]
    P, c = (60, 10, 485, 174), (212, 70, 180, 54)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, [parent(*P), bx(1, *c, "Element", 18)], PAGE)
    edges(img, to, P, c, [come(lt, t) for t in ts])
    say(img, lt, [(at(n, "Absolute", dur), "Offset Properties", "top, right, bottom, left", GOLD_HI), (at(n, "ដើម្បីកំណត់", dur), "Distance from each edge", "of the parent", SKY)])
    finish(img)


def s15(img, lt, dur):
    n = "15"
    head(img, 2, 1, "Parent Element")
    tp, ts = at(n, "Parent Element", dur), at(n, "Static", dur)
    P = (90, 14, 425, 166)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, [parent(*P, "Parent"), bx(1, 375, 24, 130, 46, "Child", 17)], PAGE)
    fr(img, to, P, HOT, come(lt, tp), 7)
    write(img, to(104, 32), "position: relative", mono(34), (40, 90, 190), come(lt, ts), "lm")
    txt(img, (960, 868), "Parent with a position that is not static", 44, GOLD_HI, come(lt, ts))
    for j, (s, col) in enumerate(zip(("Relative,", "Absolute,", "Fixed", "Sticky"), (GOLD, SKY, GREEN, PINK))):
        tag_pill(img, 510 + j * 300, 955, s.strip(",").lower(), 40, col, come(lt, at(n, s, dur)))
    finish(img)


PC = [(".parent", [("position", "relative")]), (".child", [("position", "absolute"), ("top", "10px"), ("right", "10px")])]
PB = (30, 16, 240, 152)                          # the parent on the small page


def s16(img, lt, dur):
    n = "16"
    head(img, 2)
    tt, tr = at(n, "Top", dur), at(n, "Right", dur)
    tc = at(n, "Child", dur)
    x, y = track(lt, [(0, 0), (tr + 0.3, 240 - 90 - 10)], 0.9), track(lt, [(0, 0), (tt + 0.3, 10)], 0.7)
    web(img, B, come(lt, 0.0, 0.4), 2.5, [parent(*PB, "Parent")] + ([bx(1, PB[0] + x, PB[1] + y, 90, 38, "Child")] if lt > tc else []), PAGE)
    typing(img, lt, dur, n, PC, [("Parent", 0, "s0", SKY, "Selector", ".parent"), ("Relative", 0, "p00 v00", GOLD, "Parent", "position: relative;"), ("Child", 0, "s1", SKY, "Selector", ".child"),
                                 ("Absolute", 0, "p10 v10", GOLD, "Child", "position: absolute;"), ("Top", 0, "p11 v11", GREEN, "From the top", "10px"),
                                 ("Right", 0, "p12 v12", GREEN, "From the right", "10px")], 44)
    finish(img)


def s17(img, lt, dur):
    n = "17"
    head(img, 2, 1, "Result")
    tc, tt, tr = at(n, "Child Element", dur), at(n, "ខាងលើ", dur), at(n, "ខាងស្តាំ", dur)
    P = (100, 12, 300, 134)
    c = (P[0] + P[2] - 110 - 10, P[1] + 10, 110, 42)
    to = web(img, FULL, 1, 3, [parent(*P, "Parent Container"), bx(1, *c, "Child", 18)], PAGE)
    fr(img, to, c, HOT, come(lt, tc) * (1 - come(lt, tt - 0.1, 0.3)), 5)
    dim(img, to(c[0] + 20, P[1]), to(c[0] + 20, c[1]), come(lt, tt), "10px", -1, 34)
    dim(img, to(P[0] + P[2], c[1] + 21), to(c[0] + c[2], c[1] + 21), come(lt, tr), "", 1)
    write(img, to(P[0] + P[2] + 8, c[1] + 21), "10px", mono(34), INKY, come(lt, tr), "lm")
    say(img, lt, [(tc, "Child Element", "position: absolute;", SKY), (tt, "Top-Right Corner", "of the Parent Container", GOLD_HI)])
    finish(img)


def bag(x, y, u):
    """Simple shopping bag, about 60 x 70 units of size u."""
    return [E(x + 17 * u, y, 26 * u, 34 * u, None if u < 0 else (255, 214, 170), rad=(13 * u,) * 4, bd=4 * u, bdc=(160, 84, 40)),
            E(x, y + 20 * u, 60 * u, 50 * u, (232, 120, 60), rad=(5 * u, 5 * u, 9 * u, 9 * u)), E(x + 12 * u, y + 38 * u, 36 * u, 5 * u, (255, 214, 170), rad=(2 * u,) * 4)]


def badge(x, y, s="SALE", w=44, h=20):
    return E(x, y, w, h, RED, rad=(4,) * 4, text=s, ts=h * 0.58, tc=WHITE, wt=700)


PH = 0.47                                        # picture height of the product card


def left(x, y, s, ts, col=INK):
    """Bold text that starts at x."""
    return E(x, y, face("sans", 100, 700).getlength(s) * ts / 100, ts * 1.2, None, text=s, ts=ts, tc=col, wt=700)


def product(x, y, w=130, h=160):
    """Product card: picture, title, price, button."""
    ph = h * PH
    return [E(x, y, w, h, WHITE, rad=(8,) * 4, bd=1.2, bdc=(196, 206, 226), sh=(0, 4, 12, (40, 60, 110, 0.28))), E(x + 7, y + 7, w - 14, ph, (255, 214, 170), rad=(5,) * 4),
            *bag(x + w / 2 - 30 * ph / 92, y + 7 + ph * 0.12, ph / 92), left(x + 9, y + ph + 11, "School Bag", h * 0.085), left(x + 9, y + ph + 12 + h * 0.115, "$25", h * 0.085, (20, 140, 80)),
            E(x + 7, y + h - h * 0.14 - 7, w - 14, h * 0.14, SKY, rad=(h * 0.07,) * 4, text="Buy", ts=h * 0.08, tc=NAVY)]


def s18(img, lt, dur):
    n = "18"
    head(img, 2, 1, "Uses")
    ts = [at(n, p, dur) for p in ("Badge", "Icon", "ដាក់ Element", )]
    for j, ((s, d, col), t) in enumerate(zip((("Badge", "on an image", GOLD), ("Icon", "in the corner of a card", SKY), ("Element", "in an exact place", GREEN)), ts)):
        x, on = 90 + j * 590, 1.0 if t <= lt < (ts + [999])[j + 1] else 0.0
        k, p = max(0.4 * come(lt, 0.0, 0.4), come(lt, t)), track(lt, [(0, 0), (t, 1)], 0.7)
        card(img, (x, 260, x + 560, 800), k, col, glow=on)
        e = [E(30, 12, 140, 104, (255, 214, 170), rad=(6,) * 4), *bag(66, 24, 1.15)] if j == 0 else \
            [E(30, 12, 140, 104, WHITE, rad=(6,) * 4, bd=1.2, bdc=(196, 206, 226)), E(42, 58, 80, 8, (92, 104, 134), rad=(4,) * 4), E(42, 76, 112, 6, (190, 198, 216), rad=(3,) * 4), E(42, 90, 96, 6, (190, 198, 216), rad=(3,) * 4)] if j == 1 else \
            [parent(20, 10, 160, 108)]
        if p > 0:
            e.append([badge(170 - 52, 12 + 8 - 14 * (1 - p)), E(170 - 32, 20 - 14 * (1 - p), 24, 24, PURPLE, rad=(12,) * 4, text="i", ts=16, tc=WHITE, wt=700), bx(1, 20 + 60 * p, 10 + 50 * p, 70, 32, "", 12)][j])
        tile(img, (x + 30, 290, x + 530, 610), k, 2.5, e)
        txt(img, (x + 280, 675), s, 54, col, k)
        txt(img, (x + 280, 747), d, 36, WHITE, k, weight="Medium")
    say(img, lt, [(at(n, "Absolute", dur), "position: absolute;", "used very often", GOLD_HI)])
    finish(img)


# ================================================================ 4 Fixed
def scroll_page(img, box, k, sc, s, extra, top=200, y0=12, n=9, right=18):
    """Long page scrolled by s, with elements that stay on top of it."""
    w, h = size_of(box, sc)
    return web(img, box, k, sc, lines_(w, s, y0, h, n, right=right) + bar(w, h, s, top) + extra, PAGE)


def swing(lt, t0, top=200, period=5.0):
    return round(top * L4.swing(lt, t0, period), 2)


FW, FH = 605.6, 194.0                            # page size of FULL at scale 2.5


def s19(img, lt, dur):
    n = "19"
    head(img, 3, come(lt, 0.0, 0.4))
    tv, ts = at(n, "Browser Viewport", dur), at(n, "ទោះបី", dur)
    b = (FW - 118, FH - 48, 92, 32)
    to = scroll_page(img, FULL, come(lt, 0.1), 2.5, swing(lt, ts, 180, 4.0), [btn(*b)], 180)
    frame(img, to(0, 0) + to(FW, FH), HOT, come(lt, tv) * (1 - come(lt, ts, 0.4)), -8, 6)
    fr(img, to, b, HOT, come(lt, ts), 7)
    say(img, lt, [(at(n, "Fixed", dur, 1), "Fixed", "នៅជាប់ទីតាំងដដែលពេល Scroll", GOLD_HI), (tv, "Browser Viewport", "the part of the page we can see", SKY), (ts, "The page scrolls", "the button stays", GREEN)])
    finish(img)


def s20(img, lt, dur):
    n = "20"
    head(img, 3, 1, "Offsets")
    ts = [at(n, p, dur) for p in ("Top,", "Right,", "Bottom", "Left")]
    c = (FW / 2 - 90, 70, 180, 54)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, [E(*c, GOLD, rad=(27,) * 4, text="Fixed Element", ts=18, tc=NAVY)], PAGE)
    edges(img, to, (2, 2, FW - 4, FH - 4), c, [come(lt, t) for t in ts])
    say(img, lt, [(ts[0], "Offset Properties", "top, right, bottom, left", GOLD_HI), (at(n, "ដើម្បីកំណត់", dur), "Distance from each edge", "of the screen (viewport)", SKY)])
    finish(img)


def s21(img, lt, dur):
    n = "21"
    head(img, 3)
    w, h = size_of(B, 2.5)
    tb, tr = at(n, "Bottom", dur), at(n, "Right", dur)
    x, y = track(lt, [(0, 20), (tr + 0.3, w - 84 - 20)], 0.9), track(lt, [(0, 20), (tb + 0.3, h - 30 - 20)], 0.8)
    to = web(img, B, come(lt, 0.0, 0.4), 2.5, lines_(w, 0, 12, h, 5) + [btn(x, y, 84, 30)], PAGE)
    t = typing(img, lt, dur, n, [(".button", [("position", "fixed"), ("bottom", "20px"), ("right", "20px")])],
               [("Position", 0, "p00", GOLD, "Property", "position"), ("Fixed", 0, "v00", GREEN, "Value", "fixed"), ("Bottom", 0, "p01 v01", GOLD_HI, "From the bottom", "20px"),
                ("Right", 0, "p02 v02", GOLD_HI, "From the right", "20px"), ("ជ្រុងខាងក្រោម", 0, "s0", SKY, "Bottom-Right Corner", "of the screen")], 58)
    fr(img, to, (w - 104, h - 50, 84, 30), HOT, come(lt, t[4]), 6)
    finish(img)


def s22(img, lt, dur):
    n = "22"
    head(img, 3, 1, "Result")
    ts, tb = at(n, "Scroll", dur), at(n, "Button នោះ", dur)
    w, h = size_of(LEFT, 2.5)
    s = swing(lt, ts, 200, 4.2)
    b = (w - 124, h - 54, 92, 34)
    to = scroll_page(img, LEFT, 1, 2.5, s, [btn(*b)])
    fr(img, to, b, HOT, come(lt, tb), 7)
    info(img, 340, max(0.3, come(lt, ts)), "Page", f"Scrolls: {int(s)}px", SKY, 1.0 if ts <= lt < tb else 0.0, 170)
    info(img, 560, max(0.3, come(lt, tb)), "Button", "Stays in the same place", GOLD, 1.0 if lt >= tb else 0.0, 170)
    say(img, lt, [(ts, "Scroll up or down", "the content moves", SKY), (tb, "Fixed Button", "position: fixed;", GOLD_HI)])
    finish(img)


def s23(img, lt, dur):
    n = "23"
    head(img, 3, 1, "Uses")
    ts = [at(n, p, dur) for p in ("Navigation Bar", "Chat Button", "Back to Top")]
    te = at(n, "ដែលយើង", dur)
    nav, chat, top = (0, 0, FW, 30), (FW - 122, FH - 46, 92, 30), (26, FH - 46, 112, 30)
    to = scroll_page(img, FULL, come(lt, 0.0, 0.4), 2.5, swing(lt, 0.3, 180, 6.0), [E(*nav, PURPLE, sh=(0, 2, 6, (40, 60, 110, 0.3)), text="Home      Lessons      Contact", ts=13, tc=WHITE),
                     btn(*chat, "Chat", GREEN, ts=14), btn(*top, "Back to Top", ts=13)], 180, 44)
    for j, (e, t) in enumerate(zip((nav, chat, top), ts)):
        off = come(lt, (ts + [te])[j + 1] - 0.1, 0.3)
        fr(img, to, e, HOT, max(come(lt, t) * (1 - off), come(lt, te)), 0 if j == 0 else 6)
    say(img, lt, [(ts[0], "Navigation Bar", "always at the top", SKY), (ts[1], "Chat Button", "always ready to click", GREEN), (ts[2], "Back to Top Button", "one click to the top", GOLD_HI), (te, "Always on the screen", "position: fixed;", GOLD_HI)])
    finish(img)


# ================================================================ 5 Sticky
def sticky(img, box, k, sc, s, y0=62, before=1, top=200, s_="Header"):
    """Page with content, a sticky header (its own place is y0) and more content. Returns (to, header box, stuck?)."""
    w, h = size_of(box, sc)
    y = max(0.0, y0 - s)
    els = lines_(w, s, 12, h, before, right=18) + lines_(w, s, y0 + 38, h, 8, right=18)
    e = (10, y, w - 28, 30)
    return web(img, box, k, sc, els + bar(w, h, s, top) + [header(*e, s_)], PAGE), e, s >= y0


def s24(img, lt, dur):
    n = "24"
    head(img, 4, come(lt, 0.0, 0.4))
    t0, tr, tf = at(n, "Sticky", dur, 1), at(n, "Relative", dur), at(n, "Fixed", dur)
    to, e, _ = sticky(img, FULL, come(lt, 0.1), 2.5, track(lt, [(0, 0), (t0, 150)], max(1.5, dur - t0 - 0.8)), s_="Section Title")
    fr(img, to, e, HOT, come(lt, t0), 2)
    k = come(lt, tr)
    say(img, lt, [(t0, "Sticky", "ជាប់នៅខាងលើពេល Scroll", GOLD_HI), (tr - 0.05, "", "", WHITE)])
    tag_pill(img, 760, 905, "Relative", 46, SKY, k)
    txt(img, (965, 905), "+", 70, WHITE, come(lt, tf - 0.1))
    tag_pill(img, 1140, 905, "Fixed", 46, GOLD, come(lt, tf))
    finish(img)


def s25(img, lt, dur):
    n = "25"
    head(img, 4, 1, "How it works")
    tn, ts, tj = at(n, "ទីតាំងធម្មតា", dur), at(n, "Scroll", dur), at(n, "វានឹងជាប់", dur)
    s = track(lt, [(0, 0), (ts, 62), (tj, 170)], max(1.2, tj - ts))
    to, e, _ = sticky(img, FULL, come(lt, 0.0, 0.4), 2.5, s)
    fr(img, to, e, HOT if lt < tj else (20, 150, 90), come(lt, tn), 2)
    say(img, lt, [(tn, "Normal Position", "at first, like relative", SKY), (ts, "Scroll", "the header moves up with the page", GOLD_HI), (tj, "It sticks here", "like fixed", GREEN)])
    finish(img)


def s26(img, lt, dur):
    n = "26"
    head(img, 4)
    tt, te = at(n, "Top", dur), at(n, "ដើម្បីប្រាប់", dur)
    sticky(img, B, come(lt, 0.0, 0.4), 2.5, track(lt, [(0, 0), (te, 150)], max(1.2, dur - te - 0.3)))
    typing(img, lt, dur, n, [(".header", [("position", "sticky"), ("top", "0")])],
           [("Position", 0, "p00", GOLD, "Property", "position"), ("Sticky ហើយ", 0, "v00", GREEN, "Value", "sticky"), ("Top", 0, "p01 v01", GOLD_HI, "Where it sticks", "top: 0;"),
            ("Bottom", 0, "p01 v01", GOLD_HI, "top or bottom", "sticky needs one of them")], 60)
    finish(img)


def s27(img, lt, dur):
    n = "27"
    head(img, 4, 1, "Result")
    tz, tj, ts = at(n, "ស្មើនឹងសូន្យ", dur), at(n, "Header", dur), at(n, "Scroll", dur)
    w, _ = size_of(LEFT, 2.5)
    s = track(lt, [(0, 0), (tz, 62), (tj + 0.6, 190)], max(1.2, tj + 0.4 - tz))
    to, e, stuck = sticky(img, LEFT, 1, 2.5, s)
    y = to(0, 0)[1]
    shape(img, come(lt, tz), lambda d: d.line((to(0, 0)[0], y + 3, to(w, 0)[0] - 6, y + 3), fill=RED + (255,), width=7))
    fr(img, to, e, HOT, come(lt, tj), 0)
    info(img, 340, max(0.3, come(lt, tz)), "top: 0", "0px from the top edge", GOLD, 1.0 if tz <= lt < tj else 0.0, 170)
    info(img, 560, max(0.3, come(lt, tj)), "Header", "Stuck at the top" if stuck else "Moving up", GREEN if stuck else SKY, 1.0 if lt >= tj else 0.0, 170)
    say(img, lt, [(tz, "top: 0;", "the top of the screen", GOLD_HI), (tj, "Sticky Header", "stays while the page scrolls", GREEN)])
    finish(img)


def s28(img, lt, dur):
    """The header sticks only while its parent is on the screen; the end of the parent pushes it away."""
    n = "28"
    head(img, 4, 1, "Parent Container")
    te, tp = at(n, "ទំហំ", dur), at(n, "Parent Container", dur)
    w, h = size_of(FULL, 2.5)
    s = track(lt, [(0, 0), (0.6, 60), (tp, 172)], max(1.2, (dur - tp - 0.6) * 0.8))
    P = (16, round(24 - s, 2), w - 40, 176)
    y = round(min(max(P[1] + 6, 0.0), P[1] + P[3] - 36), 2)
    els = [parent(*P)] + [E(30, P[1] + 46 + j * 42, w - 68, 34, WHITE, rad=(4,) * 4, bd=1, bdc=(208, 216, 232)) for j in range(3)]
    els += lines_(w, s, 214, h, 5, right=24) + bar(w, h, s, 190) + [header(24, y, w - 56, 30, "Sticky Element")]
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, els, PAGE)
    y0, y1 = max(4, P[1]), min(h - 5, P[1] + P[3])
    if y1 - y0 > 50:
        fr(img, to, (P[0], y0, P[2], y1 - y0), HOT, come(lt, te), 2)
    say(img, lt, [(at(n, "Sticky Element", dur), "Sticky Element", "sticks inside its parent", GOLD_HI), (tp, "End of the Parent", "the element leaves with it", PINK)])
    finish(img)


def s29(img, lt, dur):
    n = "29"
    head(img, 4, 1, "Uses")
    ts = [at(n, p, dur) for p in ("Header", "Menu", "Section Title")]
    te = at(n, "ដែលយើង", dur)
    w, h = size_of(FULL, 2.5)
    s = track(lt, [(0, 0), (te, 150)], max(1.5, dur - te - 0.6))
    hd, mn, tt = (0, 0, w, 28), (12, 38, 130, 112), (156, round(max(34, 66 - s), 2), w - 180, 28)
    els = [E(x, y, cw, 36, WHITE, rad=(4,) * 4, bd=1, bdc=(208, 216, 232)) for j in range(7) for x, y, cw in ((156, round((38 if j == 0 else 60 + j * 42) - s - (12 if j == 0 else 0), 2), w - 180),) if -40 < y < h]
    els += [E(*mn, WHITE, rad=(5,) * 4, bd=1.2, bdc=(170, 184, 210))] + [E(24, 50 + j * 24, 104, 14, (226, 237, 255), rad=(3,) * 4, text=q, ts=10, tc=(50, 80, 150)) for j, q in enumerate(("Static", "Relative", "Absolute", "Fixed"))]
    els += [E(*tt, SKY, rad=(4,) * 4, text="Section Title", ts=14, tc=NAVY), E(*hd, PURPLE, sh=(0, 2, 6, (40, 60, 110, 0.3)), text="Header", ts=14, tc=WHITE)] + bar(w, h, s, 160)
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, els, PAGE)
    for j, e in enumerate((hd, mn, tt)):
        off = come(lt, (ts + [te])[j + 1] - 0.1, 0.3)
        fr(img, to, e, HOT, max(come(lt, ts[j]) * (1 - off), come(lt, te)), 0 if j != 1 else 5)
    say(img, lt, [(ts[0], "Header", "", GOLD_HI), (ts[1], "Menu", "", SKY), (ts[2], "Section Title", "", GREEN), (te, "Stay at the top", "while the user scrolls", GOLD_HI)])
    finish(img)


# ================================================================ 6 z-index
def pile(order, x=170, y=14, w=170, h=92, dx=62, dy=34, names=None, ts=18):
    """Three overlapping boxes drawn in `order` (last = front)."""
    return [bx(i, x + i * dx, y + i * dy, w, h, names[i] if names else f"Box {i + 1}", ts) for i in order]


def s30(img, lt, dur):
    n = "30"
    head(img, 5, come(lt, 0.0, 0.4))
    tz, tf, tb = at(n, "Z អិនដិច", dur), at(n, "ខាងមុខ", dur), at(n, "ខាងក្រោយ", dur)
    order = (0, 1, 2) if lt < tf else (2, 1, 0)
    to = web(img, FULL, come(lt, 0.1), 2.5, pile(order, names=("", "", "")), PAGE)
    for i in range(3):                             # on the corner that is never covered
        front = lt >= tf
        write(img, to(170 + i * 62 + (162 if front else 8), 14 + i * 34 + (76 if front else 17)), f"Box {i + 1}", mono(34), NAVY, come(lt, 0.1), "rm" if front else "lm")
    fr(img, to, (170, 14, 170, 92), HOT, come(lt, tf) * (1 - come(lt, tb, 0.3)), 3)
    say(img, lt, [(tz, "Property", "z-index", GOLD), (tf, "Front", "Box 1 is on top now", GOLD_HI), (tb, "Front and Back", "លំដាប់ខាងមុខ និងខាងក្រោយ", SKY)])
    finish(img)


def s31(img, lt, dur):
    n = "31"
    head(img, 5, 1, "Higher Number")
    th, tl, tc = at(n, "ខ្ពស់ជាង", dur), at(n, "ទាបជាង", dur), at(n, "Stacking Context", dur)
    w, h = size_of(LEFT, 2.5)
    to = web(img, LEFT, come(lt, 0.0, 0.4), 2.5, pile((0, 1, 2), 45, 14, names=("", "", "z-index: 3")), PAGE)
    for i in (0, 1):
        write(img, to(45 + i * 62 + (8), 14 + i * 34 + 17), f"z-index: {i + 1}", mono(30), NAVY, come(lt, 0.0, 0.4), "lm")
    fr(img, to, (45 + 124, 14 + 68, 170, 92), HOT, come(lt, th) * (1 - come(lt, tl, 0.3)), 3)
    frame(img, to(0, 0) + to(w, h), HOT, come(lt, tc), -8, 6)
    for j, (c, col) in enumerate(((3, GREEN), (2, GOLD), (1, SKY))):
        on = 1.0 if (j == 0 and th <= lt < tl) or (j > 0 and tl <= lt < tc) else 0.0
        info(img, 285 + j * 178, max(0.35 * come(lt, 0.0, 0.4), come(lt, th if j == 0 else tl)), f"z-index: {c}", f"Box {c}" + (": front" if c == 3 else ": back" if c == 1 else ""), col, on, 160)
    say(img, lt, [(th, "Higher Number", "shows in front", GREEN), (tl, "Lower Number", "shows behind", SKY), (tc, "Same Stacking Context", "compare boxes in the same group", GOLD_HI)])
    finish(img)


def s32(img, lt, dur):
    n = "32"
    head(img, 5)
    tu = at(n, "ពីលើ", dur)
    up = lt >= tu + 0.3
    a, b = bx(1, 40, 24, 140, 90, ".box", 17), bx(0, 110, 72, 150, 90, "", 15)
    to = web(img, B, come(lt, 0.0, 0.4), 2.5, [b, a] if up else [a, b], PAGE)
    write(img, to(252, 150), "z-index: 1", mono(28), NAVY, come(lt, 0.0, 0.4), "rm")
    fr(img, to, (40, 24, 140, 90), HOT, come(lt, tu + 0.3), 4)
    typing(img, lt, dur, n, [(".box", [("position", "relative"), ("z-index", "10")])],
           [("Z អិនដិច", 0, "p01", GOLD, "Property", "z-index"), ("ដប់", 0, "v01", GREEN, "Value", "10"), ("ពីលើ", 0, "p01 v01", GREEN, "In Front", "10 is higher than 1"),
            ("Position ផ្សេង", 0, "p00 v00", GOLD_HI, "Position First", "it must not be static")], 58)
    finish(img)


def s33(img, lt, dur):
    """Child 999 lives in Parent A (z-index 1), so Parent B (z-index 2) still covers it."""
    n = "33"
    head(img, 5, 1, "Stacking Context")
    th, ta = at(n, "តម្លៃខ្ពស់ជាង", dur), at(n, "ព្រោះ", dur)
    PA, CH, PB_ = (60, 14, 270, 150), (150, 70, 230, 60), (300, 34, 250, 146)
    g = come(lt, ta)                               # the groups light up inside the page, so B still covers A
    pa = parent(*PA)._replace(bd=round(2 + 2.5 * g, 2), bdc=tuple(int(v) for v in mix(SKY, (40, 90, 200), g)))
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, [pa, bx(1, *CH, "", 15), E(*PB_, (206, 240, 220), rad=(5,) * 4, bd=round(2 + 2.5 * come(lt, ta + 0.4), 2), bdc=(20, 140, 80))], PAGE)
    k = come(lt, 0.1)
    for x, y, s, c in ((70, 32, "Parent A: 1", (40, 80, 170)), (158, 92, "Child: 999", NAVY), (322, 56, "Parent B: 2", (20, 110, 65))):
        write(img, to(x, y), s, mono(34), c, k, "lm")
    fr(img, to, (CH[0], CH[1], PB_[0] - CH[0] - 2, CH[3]), RED, come(lt, th) * (1 - come(lt, ta, 0.3)), 4)
    say(img, lt, [(th, "999 is not always in front", "the child is still behind Parent B", PINK), (ta, "Stacking Context", "Parent A (1) is below Parent B (2)", GOLD_HI)])
    finish(img)


# ================================================================ comparison
def s34(img, lt, dur):
    n = "34"
    title(img, "Compare the 5 Positions", come(lt, 0.0, 0.4))
    t = at(n, "Position", dur)
    five(img, lt, [t + j * 0.45 for j in range(5)], t + 2.4)
    finish(img)


def s35(img, lt, dur):
    n = "35"
    title(img, "Static and Relative", 1)
    t0, t1, t2 = at(n, "Static", dur), at(n, "Relative", dur), at(n, "ប៉ុន្តែ", dur)
    p = track(lt, [(0, 0), (t1 + 0.4, 1)], 0.9)
    two(img, lt, come(lt, 0.0, 0.4), [("position: static", stack(95, 8, 130, 42, 8), t0, SKY), ("position: relative", stack(95, 8, 130, 42, 8, 40 * p, 20 * p, mix(LINE, RED, come(lt, t2))), t1, GOLD)])
    say(img, lt, [(t0, "Static", "normal position", SKY), (t1, "Relative", "moves from its original position", GOLD_HI), (t2, "Relative keeps its space", "its original place is reserved", PINK)])
    finish(img)


def s36(img, lt, dur):
    """Left: the absolute child scrolls away with its parent. Right: the fixed button stays."""
    n = "36"
    title(img, "Absolute and Fixed", 1)
    t0, ta, t1, ts = at(n, "Absolute", dur), at(n, "Positioning Ancestor", dur), at(n, "Fixed", dur), at(n, "ហើយនៅជាប់", dur)
    s = swing(lt, ts, 70, 3.4)
    P = (30, round(14 - s, 2), 250, 126)
    a = [parent(*P, "Parent"), bx(1, 188, P[1] + 8, 84, 34, "Absolute", 13)] + lines_(320, s, 152, 166, 3, 30, right=40) + bar(320, 166, s, 70)
    f = lines_(320, s, 14, 166, 7, right=18) + bar(320, 166, s, 70) + [btn(216, 122, 84, 30, "Fixed", ts=14)]
    toa, tof = two(img, lt, come(lt, 0.0, 0.4), [("position: absolute", a, t0, SKY), ("position: fixed", f, t1, GOLD)])
    if s < 6:
        fr(img, toa, P, HOT, come(lt, ta) * (1 - come(lt, t1, 0.3)), 5)
    fr(img, tof, (216, 122, 84, 30), HOT, come(lt, t1 + 0.4), 6)
    say(img, lt, [(t0, "Absolute", "an exact place", SKY), (ta, "Positioning Ancestor", "the nearest parent that is not static", GOLD_HI), (t1, "Fixed", "placed from the viewport", GOLD), (ts, "On Scroll", "absolute moves with the page, fixed stays", GREEN)])
    finish(img)


def s37(img, lt, dur):
    n = "37"
    title(img, "Sticky", 1)
    t0, t1 = at(n, "ដំបូង", dur), at(n, "បន្ទាប់មក", dur)

    def pg(s):
        return lines_(320, s, 10, 166, 1, right=18) + lines_(320, s, 92, 166, 6, right=18) + bar(320, 166, s, 110) + [header(10, round(max(0, 56 - s), 2), 292, 28)]
    s = track(lt, [(0, 0), (t1, 100)], max(1.5, dur - t1 - 1.6))
    a, b = two(img, lt, come(lt, 0.0, 0.4), [("Before scroll", pg(0), t0, SKY), ("After scroll", pg(s), t1, GOLD)])
    fr(img, a, (10, 56, 292, 28), HOT, come(lt, t0 + 0.4), 2)
    fr(img, b, (10, max(0, 56 - s), 292, 28), HOT, come(lt, t1 + 0.4), 0)
    say(img, lt, [(t0, "Normal Flow", "first, in its normal place", SKY), (t1, "Sticks", "when the scroll reaches it", GOLD_HI)])
    finish(img)


# ================================================================ product card
def s38(img, lt, dur):
    n = "38"
    title(img, "Example: Product Card", come(lt, 0.0, 0.4))
    t = at(n, "Product Card", dur)
    x, y, w, h = 218, 10, 170, 174
    to = web(img, FULL, come(lt, 0.0, 0.4), 2.5, product(x, y, w, h) + [badge(x + w - 58, y + 10, w=48, h=22)], PAGE)
    ph = h * PH
    for j, (s, p, q, lf) in enumerate((("Image", (150, 50), (x + 22, 50), 1), ("Title", (150, y + ph + 20), (x + 6, y + ph + 20), 1), ("Sale Badge", (450, 31), (x + w - 6, 31), 0),
                                         ("Price", (450, y + ph + 41), (x + 44, y + ph + 41), 0))):
        k = come(lt, t + j * 0.25)
        C.H.arrow(img, to(*p), to(*q), k, HOT, 7)
        txt(img, (to(*p)[0] + (-18 if lf else 18), to(*p)[1]), s, 44, INK, k, "rm" if lf else "lm")
    say(img, lt, [(at(n, "Position", dur), "Relative + Absolute", "working together", GOLD_HI)])
    finish(img)


CX, CY, CW, CH_ = 85, 8, 130, 170                 # the product card on the small page


def s39(img, lt, dur):
    n = "39"
    title(img, "Product Card: Parent", come(lt, 0.0, 0.4))
    to = web(img, B, come(lt, 0.0, 0.4), 2.5, product(CX, CY, CW, CH_), PAGE)
    t = typing(img, lt, dur, n, [(".product-card", [("position", "relative")])],
               [("Product Card", 0, "s0", SKY, "Selector", ".product-card"), ("Position", 0, "p00", GOLD, "Property", "position"), ("Relative", 0, "v00", GREEN, "Value", "relative"),
                ("Parent", 0, "s0", SKY, "The card is the Parent", "for the elements inside")], 60)
    fr(img, to, (CX, CY, CW, CH_), HOT, come(lt, t[3]), 5)
    finish(img)


def s40(img, lt, dur):
    n = "40"
    title(img, "Sale Badge: Child", 1)
    t0, tt, tr = at(n, "Sale Badge", dur), at(n, "ខាងលើ", dur), at(n, "ខាងស្តាំ", dur)
    y, x = track(lt, [(0, 0), (tt, 10)], 0.6), track(lt, [(0, 0), (tr, CW - 44 - 10)], 0.8)
    to = web(img, B, 1, 2.5, product(CX, CY, CW, CH_) + ([badge(CX + x, CY + y)] if lt >= t0 else []), PAGE)
    typing(img, lt, dur, n, [(".sale-badge", [("position", "absolute"), ("top", "10px"), ("right", "10px")])],
           [("Sale Badge", 0, "s0", SKY, "Selector", ".sale-badge"), ("Position", 0, "p00", GOLD, "Property", "position"), ("Absolute", 0, "v00", GREEN, "Value", "absolute"),
            ("ខាងលើ", 0, "p01 v01", GOLD_HI, "From the top", "10px"), ("ខាងស្តាំ", 0, "p02 v02", GOLD_HI, "From the right", "10px")], 58)
    fr(img, to, (CX + CW - 54, CY + 10, 44, 20), HOT, come(lt, tr + 0.8), 5)
    finish(img)


def s41(img, lt, dur):
    n = "41"
    title(img, "Product Card: Result", 1)
    tc, tn = at(n, "ជ្រុងខាងលើ", dur), at(n, "ដោយមិន", dur)
    w, h = size_of(LEFT, 2.5)
    x, y = w / 2 - 80, 8
    to = web(img, LEFT, 1, 2.5, product(x, y, 160, 174) + [badge(x + 160 - 58, y + 10, w=48, h=22)], PAGE)
    fr(img, to, (x + 102, y + 10, 48, 22), HOT, come(lt, tc) * (1 - come(lt, tn, 0.3)), 6)
    fr(img, to, (x + 4, y + 174 * PH + 9, 152, 80), (20, 150, 90), come(lt, tn), 0)
    info(img, 340, max(0.3, come(lt, tc)), "Sale Badge", "In the top-right corner", GOLD, 1.0 if tc <= lt < tn else 0.0, 170)
    info(img, 560, max(0.3, come(lt, tn)), "Other Elements", "Do not move", GREEN, 1.0 if lt >= tn else 0.0, 170)
    say(img, lt, [(tc, "Top-Right Corner", "of the Product Card", GOLD_HI), (tn, "Out of the flow", "title, price and button keep their place", GREEN)])
    finish(img)


def s42(img, lt, dur):
    n = "42"
    title(img, "Common Mistake", come(lt, 0.0, 0.4))
    ta, tm, tf = at(n, "Absolute", dur), at(n, "ដោយមិនបាន", dur), at(n, "ឱ្យបានត្រឹមត្រូវ", dur)
    P = (50, 48, 200, 104)
    c = bx(1, 320 - 70 - 10, 10, 70, 30, "Child", 13)
    good = bx(1, P[0] + P[2] - 80, P[1] + 10, 70, 30, "Child", 13)
    a, b = two(img, lt, come(lt, 0.0, 0.4), [(".parent { }", [parent(*P, "Parent"), c], ta, PINK), (".parent { position: relative; }", [parent(*P, "Parent"), good], tf, GREEN)])
    fr(img, a, (240, 10, 70, 30), RED, come(lt, tm), 5)
    fr(img, b, (P[0] + P[2] - 80, P[1] + 10, 70, 30), (20, 150, 90), come(lt, tf + 0.4), 5)
    C.H.mark(img, 165, 730, False, come(lt, tm))
    C.H.mark(img, 1055, 730, True, come(lt, tf))
    say(img, lt, [(ta, "position: absolute;", "on the child only", SKY), (tm, "Parent has no position", "the child goes to the corner of the page", PINK), (tf, "Fix: position the parent", "position: relative;", GREEN)])
    finish(img)


def s43(img, lt, dur):
    n = "43"
    title(img, "Best Practice", come(lt, 0.0, 0.4))
    tr, tc = at(n, "Relative", dur), at(n, "Child", dur)
    ok = track(lt, [(0, 0), (tc + 0.3, 1)], 0.9)
    to = web(img, B, come(lt, 0.0, 0.4), 2.5, [parent(*PB, "Parent"), bx(1, PB[0] + 140 * ok, PB[1] + 10 * ok, 90, 38, "Child")], PAGE)
    typing(img, lt, dur, n, PC, [("Parent Element", 0, "s0", SKY, "1. Check the Parent", "does it have a position?"), ("Relative", 0, "p00 v00", GOLD, "2. Parent", "position: relative;"),
                                 ("Child", 0, "s1 p10 v10 p11 v11 p12 v12", GREEN, "3. Child", "position: absolute;")], 44)
    fr(img, to, PB, HOT, come(lt, tr), 5)
    finish(img)


# ================================================================ end
def s44(img, lt, dur):
    n = "44"
    title(img, "Summary", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Static,", "Relative,", "Absolute,", "Fixed,", "Sticky", "Z អិនដិច")]
    te = at(n, "ដែលជា", dur)
    for j, t in enumerate(ts):
        x, y = 60 + (j % 3) * 610, 250 + (j // 3) * 385
        on = 1.0 if t <= lt < (ts + [te])[j + 1] else 0.0
        k = max(0.35 * come(lt, 0.1 + j * 0.05), come(lt, t))
        card(img, (x, y, x + 580, y + 360), k, GOLD if on else WHITE, glow=on)
        mini(img, j, (x + 140, y + 24, x + 440, y + 228), k, come(lt, t + 0.1, 1.2), 2.2)
        txt(img, (x + 290, y + 272), HEADS[j], 46, GOLD_HI, k)
        txt(img, (x + 290, y + 325), DESC[j], 30, WHITE, k, weight="Medium")
    finish(img)


def s45(img, lt, dur):
    n = "45"
    title(img, "Practice", come(lt, 0.0, 0.4))
    t0, t1 = at(n, "សាកល្បង", dur), at(n, "ដើម្បីស្វែងយល់", dur)
    step = max(0.9, (dur - t0 - 0.4) / 5)
    j = min(4, max(0, int((lt - t0) / step)))
    t = t0 + j * step
    k = come(lt, 0.0, 0.4)
    b = sheet(img, k, [(".box", [("position", HEADS[j].lower())])], {"v00": come(lt, t, 0.35) if lt >= t0 else 1}, 58, (60, 270, 960, 640))
    ring(img, b["v00"], GREEN, come(lt, t + 0.2) if lt >= t0 else 0, 7, 4)
    person(img, 330, 790, 74, k, lt, wave=lt > t1)
    txt(img, (570, 790), "Your turn", 60, GOLD_HI, k, "lm")
    txt(img, (570, 865), "Try every value", 40, WHITE, k, "lm", "Medium")
    card(img, (1020, 270, 1860, 900), k, GOLD, glow=1.0)
    mini(img, j, (1060, 310, 1820, 780), k, come(lt, t + 0.2, step * 0.8) if lt >= t0 else 0, 5)
    txt(img, (1440, 840), f"{HEADS[j]}: {DESC[j]}", 44, WHITE, k)
    finish(img)


def s46(img, lt, dur):
    n = "46"
    tb, te = at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Positioning", k)
        person(img, 330, 520, 120, k, lt, wave=True)
        s = swing(lt, 0.0, 120, 6.0)
        w, h = size_of((700, 240, 1804, 890), 2.5)
        y = round(max(0, 40 - s), 2)
        web(img, (700, 240, 1804, 890), k, 2.5, lines_(w, s, 76, h, 8, right=18) + bar(w, h, s, 130) + [header(10, y, w - 28, 28, "Sticky Header"), btn(w - 124, h - 50, 96, 32, "Fixed", ts=14)], PAGE, "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, (1 - come(lt, tb - 0.3, 0.3)) * k, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
