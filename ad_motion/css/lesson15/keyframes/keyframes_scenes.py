"""CSS Keyframes & Animation (CSS lesson 15, part `keyframes`, Seksaa Tech): motion style 1 `clean`, same look as lessons 11-13
(helpers reused). 16:9 only. One function per script line, s00..s28; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
The box is moved by play() + state(), which follow the CSS rules (keyframes, duration in real seconds, delay, count, direction,
timing function between two keyframes), so the picture is what the code does.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parents[1] / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 12, 13)]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from pseudo_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, FULL, PAGE, E, C,  # noqa: E402,F401
                           background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill, end_card,
                           web, tile, fr, title, say, size_of, A, B, path, mouse, word)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.8, "02": 1.6, "03": 1.4, "04": 1.0, "05": 1.0, "06": 1.2, "07": 2.6, "08": 1.0, "09": 1.2, "10": 1.2, "11": 1.0, "12": 1.0,
         "13": 1.2, "14": 1.2, "15": 1.2, "16": 1.4, "17": 1.4, "18": 0.8, "19": 1.0, "20": 3.6, "21": 3.0, "22": 1.6, "23": 1.6, "24": 3.4,
         "25": 1.0, "26": 3.6, "27": 1.4, "28": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
ORANGE, YELLOW, BLUE, CGREEN = (255, 165, 0), (255, 255, 0), (0, 0, 255), (0, 128, 0)      # the CSS colours of the code
INK, GRAY, RAIL = (30, 38, 60), (190, 198, 216), (205, 213, 230)
CFILL, CBD = (226, 237, 255), (120, 160, 225)                # the container


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- the animation, as the browser runs it
BEZ = {"linear": (0, 0, 1, 1), "ease": (.25, .1, .25, 1), "ease-in": (.42, 0, 1, 1), "ease-out": (0, 0, .58, 1), "ease-in-out": (.42, 0, .58, 1)}
STEPS = ((0.0, 0, 0, ORANGE), (0.25, 400, 0, YELLOW), (0.5, 400, 400, BLUE), (0.75, 0, 400, CGREEN), (1.0, 0, 0, ORANGE))      # @keyframes moveBox


def ease(name, x):
    """cubic-bezier: progress in time -> progress of the change."""
    x = min(1.0, max(0.0, float(x)))
    if x in (0.0, 1.0):
        return x
    x1, y1, x2, y2 = BEZ[name]
    f = lambda a, b, t: 3 * a * t * (1 - t) ** 2 + 3 * b * t * t * (1 - t) + t ** 3
    lo, hi = 0.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(x1, x2, m) < x else (lo, m)
    return f(y1, y2, (lo + hi) / 2)


def play(t, dur=5.0, count=None, direction="normal", delay=0.0):
    """Time since the animation was set -> (place in the keyframes 0..1, round 1.., running). count None = infinite."""
    t = float(t) - delay
    if t < 0:
        return 0.0, 1, False
    if count is not None and t >= dur * count:
        r, q, on = count, 1.0, False
    else:
        r, q, on = int(t // dur) + 1, t % dur / dur, True
    back = {"normal": False, "reverse": True, "alternate": r % 2 == 0, "alternate-reverse": r % 2 == 1}[direction]
    return 1 - q if back else q, r, on


def mix(a, b, q):
    return tuple(int(round(u + (v - u) * q)) for u, v in zip(a, b))


def state(p, fn="ease"):
    """left, top, colour of the box at p of moveBox; the timing function works between two keyframes."""
    i = min(3, int(p * 4))
    _, x0, y0, c0 = STEPS[i]
    _, x1, y1, c1 = STEPS[i + 1]
    q = ease(fn, p * 4 - i)
    return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, mix(c0, c1, q)


# ---------------------------------------------------------------- the page: container 500 x 500, box 100 x 100 (CSS px)
SC, X0, Y0 = 0.86, 20, 20
TX, TY, TH = 600, 56, 380                                    # the time line beside the container
START = (0, 0, ORANGE)


def dark(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] < 110


def boxes(st, x0=X0, y0=Y0, u=1.0, ts=30):
    """Container and box; u = size of 1 CSS px."""
    x, y, c = st
    return [E(x0, y0, 500 * u, 500 * u, CFILL, bd=3 * u, bdc=CBD),
            E(round(x0 + x * u, 2), round(y0 + y * u, 2), 100 * u, 100 * u, c, rad=(6 * u,) * 4, text="Box", ts=ts * u, tc=WHITE if dark(c) else INK)]


def rail(p, lit=5):
    """Vertical time line 0% .. 100%; a dot in the colour of each keyframe (lit = how many are written), p = where we are."""
    out = [E(TX - 3, TY, 6, TH, RAIL, rad=(3,) * 4)]
    if p is not None:
        out += [E(TX - 3, TY, 6, max(1, round(TH * p, 1)), HOT, rad=(3,) * 4), E(TX - 24, round(TY + TH * p - 24, 2), 48, 48, (255, 224, 178), rad=(24,) * 4, bd=5, bdc=HOT)]
    for i, (q, _, _, c) in enumerate(STEPS):
        r = 13
        out.append(E(TX - r, TY + TH * q - r, 2 * r, 2 * r, c if i < lit else WHITE, rad=(r,) * 4, bd=2.5, bdc=INK if i < lit else GRAY))
    return out


def stage(img, k, st=START, p=None, lit=5, line=True, now=None, extra=()):
    """Browser beside the code. now = number of the keyframe that is explained."""
    to = web(img, B, k, SC, boxes(st) + (rail(p, lit) if line else []) + list(extra), PAGE)
    if line:
        for i, (q, *_) in enumerate(STEPS):
            write(img, to(TX + 42, TY + TH * q), f"{int(q * 100)}%", mono(40), INKY if now in (None, i) and i < lit else GRAY, k, "lm")
    return to


def run(img, k, t, fn="ease", rounds=True, **kw):
    """Browser with the running animation; returns to, p, round, running."""
    p, r, on = play(t, **kw)
    to = stage(img, k, state(p, fn), p)
    if rounds and t >= kw.get("delay", 0):
        write(img, to(TX + 80, 508), f"Round {r}", mono(40), INKY, k)
    return to, p, r, on


# ---------------------------------------------------------------- code: rows of (part name, text, colour)
def rule(sel, decls, r=0, ind=""):
    rows = [[(f"s{r}", ind + sel, SKY), (f"s{r}", " {", SOFT)]]
    for j, (p, v) in enumerate(decls):
        rows.append([(f"p{r}{j}", f"{ind}  {p}", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {v}", GREEN), (f"v{r}{j}", ";", SOFT)])
    return rows + [[(f"s{r}", ind + "}", SOFT)]]


def css(img, box, k, rows, size, a=None):
    """style.css; a = {part: open}. Returns the box of each part (its first piece)."""
    a, out = a or {}, {}
    got = L2.ed(img, box, k, "style.css", [[(s, c, float(a.get(n, 1))) for n, s, c in row] for row in rows], size)
    for row, bx in zip(rows, got):
        for (n, s, _), b in zip([q for q in row if q[1].strip()], bx):
            out.setdefault(n, b)
    return out


def typing(img, lt, dur, n, rows, cues, size=54, box=A, k=None):
    """CSS typed as the voice names it. cues = [(phrase or seconds, "part part", colour, big label, small label)]; parts that no
    cue names are there from the start, "=p00" is only ringed. Returns the boxes of the parts."""
    ts, a = [at(n, q[0], dur, q[1]) if isinstance(q, tuple) else at(n, q, dur) if isinstance(q, str) else q for q, *_ in cues], {}
    for (_, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = css(img, box, come(lt, 0.0, 0.4) if k is None else k, rows, size, a)
    for j, ((_, parts, col, *_), t) in enumerate(zip(cues, ts)):
        gone = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split()]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - gone), 6, 4)
    say(img, lt, [(t, big, sm, col) for (_, _, col, big, sm), t in zip(cues, ts)])
    return b


KF = [[("background", c), ("left", x), ("top", y)] for c, x, y in
      (("orange", "0", "0"), ("yellow", "400px", "0"), ("blue", "400px", "400px"), ("green", "0", "400px"), ("orange", "0", "0"))]
NAMES = ("animation-name", "animation-duration", "animation-timing-function", "animation-delay", "animation-iteration-count", "animation-direction")
DESC = ("Which @keyframes", "Time of one round", "Speed of the movement", "Wait before the start", "How many rounds", "Forward or backward")
NAME, DURA, ITER = (NAMES[0], "moveBox"), (NAMES[1], "5s"), (NAMES[4], "infinite")


def frame_rows(i):
    """@keyframes moveBox with one keyframe open."""
    return [[("k", "@keyframes", PINK), ("n", " moveBox", SKY), ("k", " {", SOFT)]] + rule(f"{i * 25}%", KF[i], 0, "  ") + [[("k", "}", SOFT)]]


# ================================================================ 00-03 the idea
def site(t, w):
    """A small web site with moving parts, 225 CSS px high."""
    p, _, _ = play(t, 4.0)
    q = ease("ease-in-out", play(t, 1.2, direction="alternate")[0])
    out = [E(0, 0, w, 34, PURPLE), word(18, 23, "My Website", 16, WHITE, 700)]
    out += [word(w - 270 + i * 88, 22, s, 15, WHITE, 600) for i, s in enumerate(("Home", "Lessons", "Contact"))]
    out += [word(26, 76, "Learn CSS", 32, INK, 700), word(26, 104, "Websites that move", 18, (30, 90, 220), 600)]
    g = 5 * q
    out.append(E(round(26 - g, 2), round(128 - g / 2, 2), round(130 + 2 * g, 2), round(38 + g, 2), (236, 84, 140), rad=(20,) * 4, sh=(0, 3 + 3 * q, 8 + 6 * q, (120, 30, 80, 0.4)), text="Start now", ts=17 + q, tc=WHITE, wt=700))
    out.append(E(26, 188, 230, 12, (222, 228, 240), rad=(6,) * 4))
    out.append(E(26, 188, round(12 + 218 * ease("ease-in-out", play(t + 1.4, 3.0, direction="alternate")[0]), 2), 12, (26, 170, 160), rad=(6,) * 4))
    cx, cy = w - 270, 46
    out.append(E(cx, cy, 250, 166, WHITE, rad=(10,) * 4, bd=1.5, bdc=(205, 214, 232)))
    x, y, c = state(p)
    out += [E(cx + 16, cy + 18, 130, 130, CFILL, rad=(6,) * 4, bd=1.5, bdc=CBD), E(round(cx + 16 + x * 0.26, 2), round(cy + 18 + y * 0.26, 2), 26, 26, c, rad=(5,) * 4)]
    for i, c in enumerate(((255, 165, 0), (236, 84, 140), (92, 70, 214))):
        h = 26 + 96 * ease("ease-in-out", play(t + 0.4 * i, 0.9 + 0.15 * i, direction="alternate")[0])
        out.append(E(cx + 164 + i * 26, round(cy + 148 - h, 2), 18, round(h, 2), c, rad=(4,) * 4))
    return out


def s00(img, lt, dur):
    """Everything is on screen from frame 0 and moves by itself."""
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១៥ · Lesson 15", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Keyframes & Animation", 92, WHITE)
    txt(img, (S.W / 2, 296), "Make your website move", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    web(img, box, 1, 1.95, site(lt + 1.0, size_of(box, 1.95)[0]), PAGE)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "Transition vs Animation", come(lt, 0.0, 0.4))
    tt, th, ta, tn = at(n, "Transition ដំណើរការ", dur), at(n, "Hover", dur), at(n, "ចំណែក Animation", dur), at(n, "ដោយមិនចាំបាច់", dur)
    k = come(lt, 0.0, 0.4)
    # left: the box changes only while the mouse is over it
    tip = path(lt, (270, 150), (tt + 0.6, (172, 92)), (ta - 0.1, (270, 150)))
    h = ease("ease", (lt - tt - 0.95) / 0.5) * (1 - ease("ease", (lt - ta - 0.15) / 0.5))
    s = 70 * (1 + 0.35 * h)
    for i, (name, t, end) in enumerate((("transition", tt, ta), ("animation", ta, dur + 9))):
        x, on = 80 + i * 890, t <= lt < end
        card(img, (x, 245, x + 870, 815), k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 435, 297), name, mono(50), GOLD_HI if i else SKY, k)
        bx = (x + 48, 345, x + 822, 790)
        if i == 0:
            tile(img, bx, k, 2.4, [E(round(161 - s / 2, 2), round(88 - s / 2, 2), round(s, 2), round(s, 2), mix(ORANGE, BLUE, h), rad=(6,) * 4, text="Box", ts=20 * s / 70, tc=WHITE if h > 0.5 else INK)])
            mouse(img, lambda a, b: (bx[0] + a * 2.4, bx[1] + b * 2.4), tip, k)
        else:
            tile(img, bx, k, 2.4, boxes(state(play(lt, 4.0)[0]), 81, 13, 0.32, 36))
    say(img, lt, [(tt, "When the Style Changes", "transition", SKY), (th, "It Needs a Hover", ":hover", GOLD_HI), (ta, "It Runs by Itself", "animation", GREEN), (tn, "No Hover Needed", "មិនចាំបាច់ Hover", GREEN)])
    finish(img)


def wide_line(els, x0, x1, y, stops, p):
    """Horizontal line with stops [(place 0..1, colour)]; p = place of the time now."""
    els += [E(x0, y - 2, x1 - x0, 4, RAIL, rad=(2,) * 4), E(x0, y - 2, max(1, round((x1 - x0) * p, 2)), 4, HOT, rad=(2,) * 4)]
    els.append(E(round(x0 + (x1 - x0) * p - 11, 2), y - 11, 22, 22, (255, 224, 178), rad=(11,) * 4, bd=2.5, bdc=HOT))
    for q, c in stops:
        els.append(E(x0 + (x1 - x0) * q - 6, y - 6, 12, 12, c, rad=(6,) * 4, bd=1.2, bdc=INK))


WS = 2.6                                                     # the wide page: 582 x 186 CSS px
WX0, WX1 = 70, 512


def s02(img, lt, dur):
    n = "02"
    title(img, "@keyframes", 1)
    td, t0, t1, t2, tm = at(n, "ជំហាន", dur), at(n, "ពេលចាប់ផ្ដើម", dur), at(n, "ពាក់កណ្ដាល", dur), at(n, "ពេលបញ្ចប់", dur), at(n, "ដើម្បីបង្កើត", dur)
    k = come(lt, 0.0, 0.4)
    if lt < t0:
        p = play(lt, 3.4, direction="alternate")[0]
    elif lt < tm:
        p = 0.5 * float(come(lt, t1, 0.7)) + 0.5 * float(come(lt, t2, 0.7))
        if lt < t1:                                          # back to the start for the first step
            q0 = play(t0, 3.4, direction="alternate")[0]
            p = q0 * (1 - float(come(lt, t0, 0.5)))
    else:
        p = play(lt - tm, 3.4, direction="alternate-reverse")[0]
    look = ((38, 6, ORANGE), (62, 31, BLUE), (38, 19, CGREEN))      # size, radius, colour of the three steps
    i = 0 if p < 0.5 else 1
    q = ease("ease-in-out", p * 2 - i)
    a, b = look[i], look[i + 1]
    s, r, c = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, mix(a[2], b[2], q)
    pp = (i + q) / 2
    x = WX0 + (WX1 - WX0) * pp
    els = []
    wide_line(els, WX0, WX1, 128, [(0, ORANGE), (0.5, BLUE), (1, CGREEN)], pp)
    els.append(E(round(x - s / 2, 2), round(66 - s / 2, 2), round(s, 2), round(s, 2), c, rad=(round(r, 2),) * 4))
    to = web(img, FULL, k, WS, els, PAGE)
    for j, (s_, t) in enumerate((("Start", t0), ("Middle", t1), ("End", t2))):
        xx = WX0 + (WX1 - WX0) * j / 2
        on = lt >= t
        write(img, to(xx, 150), f"{j * 50}%", mono(48), INKY, k)
        txt(img, to(xx, 170), s_, 38, INKY if on else (120, 130, 158), k)
    say(img, lt, [(td, "Every Step of the Animation", "ជំហាននីមួយៗ", GOLD_HI), (t0, "At the Start", "0%", GOLD_HI), (t1, "In the Middle", "50%", SKY), (t2, "At the End", "100%", GREEN), (tm, "Our Own Movement", "@keyframes", GOLD_HI)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "6 Animation Properties", 1)
    t0 = at(n, "Animation Properties", dur)
    k = come(lt, 0.0, 0.4)
    for j, s in enumerate(NAMES):
        x, y = 75 + (j % 2) * 895, 245 + (j // 2) * 195
        t = t0 + j * 0.45
        on = lt >= t
        kk = max(0.45 * k, come(lt, t))
        card(img, (x, y, x + 875, y + 178), kk, GOLD if on else WHITE, glow=1.0 if t <= lt < t + 0.45 else 0.0)
        write(img, (x + 62, y + 89), str(j + 1), mono(64), SKY, kk)
        write(img, (x + 125, y + 62), s, mono(46), GOLD_HI, kk, "lm")
        txt(img, (x + 125, y + 126), DESC[j], 38, WHITE, kk, "lm", "Medium")
    say(img, lt, [(t0, "Learn These First", "មុនពេលប្រើ @keyframes", GOLD_HI)])
    finish(img)


# ================================================================ 04-09 the six properties
EL, ER = (60, 270, 930, 800), (990, 270, 1860, 800)          # two editors


def s04(img, lt, dur):
    n = "04"
    title(img, "1. animation-name", come(lt, 0.0, 0.4))
    t0, te, tk, tn = at(n, "Animation-name", dur), at(n, "Element", dur), at(n, "Keyframes", dur), at(n, "តាមឈ្មោះ", dur)
    k = come(lt, 0.0, 0.4)
    b = css(img, EL, k, rule(".box", [NAME]), 48)
    rows = [[("k", "@keyframes", PINK), ("n", " moveBox", GREEN), ("k", " {", SOFT)], [("a", "  0%", SKY), ("a", "   { left: 0; }", SOFT)], [("b", "  100%", SKY), ("b", " { left: 400px; }", SOFT)], [("k", "}", SOFT)]]
    c = css(img, ER, k, rows, 48)
    ring(img, b["p00"], GOLD, come(lt, t0) * (1 - come(lt, te, 0.3)), 6, 4)
    ring(img, b["s0"], SKY, come(lt, te) * (1 - come(lt, tn, 0.3)), 6, 4)
    ring(img, c["k"], PINK, come(lt, tk) * (1 - come(lt, tn, 0.3)), 6, 4)
    ring(img, b["v00"], GREEN, come(lt, tn), 6, 4)
    ring(img, c["n"], GREEN, come(lt, tn), 6, 4)
    v, w = b["v00"], c["n"]
    # from the value up, over the code, down to the name of the keyframes
    q = come(lt, tn + 0.2, 0.8)
    x0, x1, y0, y1 = (v[0] + v[2]) / 2, (w[0] + w[2]) / 2, v[1] - 12, 372
    if q > 0:
        L4.shape(img, min(1, q * 3), lambda d: (d.line((x0, y0, x0, y0 + (y1 - y0) * min(1, q * 3)), fill=GREEN + (255,), width=8),
                                                q > 1 / 3 and d.line((x0 - 4, y1, x0 + (x1 - x0) * min(1, q * 3 - 1), y1), fill=GREEN + (255,), width=8)))
        if q > 2 / 3:
            C.H.arrow(img, (x1, y1 - 4), (x1, w[1] - 12), min(1, q * 3 - 2), GREEN, 8)
    say(img, lt, [(t0, "Connect Them", "animation-name", GOLD_HI), (te, "The Element", ".box", SKY), (tk, "The Keyframes", "@keyframes", PINK), (tn, "The Same Name", "moveBox", GREEN)])
    finish(img)


def seconds(img, to, k, total, x0=WX0, x1=WX1, y=152):
    for i in range(total + 1):
        write(img, to(x0 + (x1 - x0) * i / total, y), f"{i}s", mono(40), INKY, k)


def s05(img, lt, dur):
    n = "05"
    title(img, "2. animation-duration", come(lt, 0.0, 0.4))
    t0, t5 = at(n, "រយៈពេល", dur), at(n, "ឧទាហរណ៍", dur)
    k = come(lt, 0.0, 0.4)
    p = play(lt - t0, 5.0, 1)[0]
    x = WX0 + (WX1 - WX0) * p
    els = [E(round(x - 20, 2), 66, 40, 40, mix(ORANGE, BLUE, p), rad=(5,) * 4)]
    wide_line(els, WX0, WX1, 128, [(0, ORANGE), (1, BLUE)], p)
    to = web(img, FULL, k, WS, els, PAGE)
    write(img, to(291, 32), "animation-duration: 5s;", mono(56), INKY, k)
    seconds(img, to, k, 5)
    say(img, lt, [(t0, "Time of One Round", "រយៈពេលមួយជុំ", GOLD_HI), (t5, "5 Seconds", "animation-duration: 5s;", GREEN)])
    finish(img)


def graph(img, box, name, k, q=None, col=GOLD, grid=WHITE):
    """Speed graph of a timing function; q = time now (0..1)."""
    if k <= 0:
        return
    x0, y0, x1, y1 = box
    P = lambda u: (x0 + (x1 - x0) * u, y1 - (y1 - y0) * ease(name, u))

    def d_(d):
        d.line((x0, y0, x0, y1, x1, y1), fill=tuple(grid) + (170,), width=4)
        d.line([P(i / 40) for i in range(41)], fill=tuple(col) + (255,), width=8, joint="curve")
        if q is not None:
            x, y = P(q)
            d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=HOT + (255,), outline=WHITE + (255,), width=4)
    L4.shape(img, k, d_)


FUNCS = ("linear", "ease", "ease-in", "ease-out", "ease-in-out")


def s06(img, lt, dur):
    n = "06"
    title(img, "3. animation-timing-function", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Linear", "Ease,", "Ease-in,", "Ease-out", "Ease-in-out")]
    tv, tt = at(n, "ល្បឿន", dur), at(n, "ដូច Transition", dur)
    k = come(lt, 0.0, 0.4)
    q = play(lt, 2.4, direction="alternate")[0]
    for j, s in enumerate(FUNCS):
        x = 48 + j * 367
        on = ts[j] <= lt and (j == 4 or lt < ts[j + 1])
        kk = max(0.6 * k, come(lt, ts[j]))
        card(img, (x, 245, x + 355, 815), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 177, 305), s, mono(44), GOLD_HI, kk)
        graph(img, (x + 58, 375, x + 298, 615), s, kk, q)
        els = [E(12, 46, 281, 6, RAIL, rad=(3,) * 4), E(round(12 + 233 * ease(s, q), 2), 25, 48, 48, ORANGE, rad=(8,) * 4)]
        tile(img, (x + 25, 675, x + 330, 775), kk, 1.0, els)
    say(img, lt, [(tv, "Speed of the Animation", "animation-timing-function", GOLD_HI), (tt, "Same Values as Transition", "transition-timing-function", SKY), (ts[0], "5 Values", "the same time, a different speed", GOLD_HI)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "4. animation-delay", come(lt, 0.0, 0.4))
    tw_, te = at(n, "រយៈពេលរង់ចាំ", dur), at(n, "បើយើងកំណត់", dur)
    k = come(lt, 0.0, 0.4)
    t = max(0.0, min(9.0, lt - te))                          # 4 s of delay, then 5 s of animation
    p = max(0.0, t - 4) / 5
    xm = WX0 + (WX1 - WX0) * 4 / 9
    els = [E(WX0, 106, xm - WX0, 14, (214, 219, 232), rad=(3,) * 4, text="delay", ts=11, tc=INK), E(xm, 106, WX1 - xm, 14, (255, 214, 140), rad=(3,) * 4, text="animation", ts=11, tc=INK)]
    wide_line(els, WX0, WX1, 134, [(0, WHITE), (4 / 9, ORANGE), (1, BLUE)], t / 9)
    els.append(E(round(xm + (WX1 - xm) * p - 19, 2), 58, 38, 38, mix(ORANGE, BLUE, p), rad=(5,) * 4))
    to = web(img, FULL, k, WS, els, PAGE)
    write(img, to(291, 28), "animation-delay: 4s;", mono(56), INKY, k)
    seconds(img, to, k, 9, y=158)
    if te <= lt < te + 4:
        write(img, to((WX0 + xm) / 2, 78), str(4 - int(lt - te)), mono(120), INKY, k)
    say(img, lt, [(tw_, "Wait Before the Start", "រយៈពេលរង់ចាំ", GOLD_HI), (te, "Wait 4 Seconds", "animation-delay: 4s;", SKY), (te + 4, "Now It Starts", "after 4 seconds", GREEN)])
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "5. animation-iteration-count", come(lt, 0.0, 0.4))
    tn, td, t1, ti, tl = at(n, "ចំនួនដង", dur), at(n, "Default", dur), at(n, "តែម្ដង", dur), at(n, "Infinite", dur), at(n, "ជាបន្តបន្ទាប់", dur)
    k = come(lt, 0.0, 0.4)
    for i, (s, t, cnt) in enumerate((("1", td, 1), ("infinite", ti, None))):
        x, on = 80 + i * 890, lt >= t
        kk = max(0.45 * k, come(lt, t))
        card(img, (x, 245, x + 870, 815), kk, GOLD if on else WHITE, glow=1.0 if on and (i or lt < ti) else 0.0)
        write(img, (x + 435, 297), s, mono(56), GOLD_HI, kk)
        p, r, run_ = play(lt - t, 2.0, cnt)
        bx = (x + 48, 345, x + 822, 790)
        tile(img, bx, kk, 2.4, boxes(state(p), 18, 13, 0.32, 36))
        tx = x + 48 + 252 * 2.4
        txt(img, (tx, 480), "Round", 44, INKY, kk)
        write(img, (tx, 575), str(r) if on else "0", mono(110), INKY, kk)
        if i == 0:
            txt(img, (tx, 675), "Stop", 44, (200, 40, 60), come(lt, td + 2.0))
    say(img, lt, [(tn, "How Many Rounds", "ចំនួនដង", GOLD_HI), (td, "Default Value", "animation-iteration-count: 1;", SKY), (t1, "Only One Time", "តែម្ដង", SKY), (ti, "Infinite", "animation-iteration-count: infinite;", GOLD_HI), (tl, "It Never Stops", "ដោយមិនឈប់", GREEN)])
    finish(img)


DIRS = (("normal", "0% to 100%"), ("reverse", "100% to 0%"), ("alternate", "forward, then backward"), ("alternate-reverse", "backward, then forward"))


def s09(img, lt, dur):
    n = "09"
    title(img, "6. animation-direction", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Normal", "Reverse", "Alternate ", "Alternate-reverse")]
    td, te = at(n, "ទិសដៅ", dur), at(n, "បន្តិចទៀត", dur)
    k = come(lt, 0.0, 0.4)
    for j, (s, d) in enumerate(DIRS):
        x, y = 80 + (j % 2) * 890, 245 + (j // 2) * 292
        end = ts[j + 1] if j < 3 else te
        on = ts[j] <= lt < end
        kk = max(0.5 * k, come(lt, ts[j]))
        card(img, (x, y, x + 870, y + 278), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 40, y + 52), s, mono(46), GOLD_HI, kk, "lm")
        txt(img, (x + 40, y + 108), d, 36, WHITE, kk, "lm", "Medium")
        p = play(lt, 1.8, direction=s)[0]
        q = ease("ease-in-out", p)
        tile(img, (x + 35, y + 145, x + 835, y + 253), kk, 1.0, [E(120, 51, 560, 6, RAIL, rad=(3,) * 4), E(round(120 + 500 * q, 2), 24, 60, 60, mix(ORANGE, BLUE, q), rad=(8,) * 4)])
        write(img, (x + 92, y + 199), "0%", mono(34), INKY, kk)
        write(img, (x + 775, y + 199), "100%", mono(34), INKY, kk)
    say(img, lt, [(td, "Direction of the Animation", "ទិសដៅ", GOLD_HI), (ts[0], "4 Values", "animation-direction", GOLD_HI), (te, "We Will Try Them Soon", "with our own box", GREEN)])
    finish(img)


# ================================================================ 10-17 @keyframes
def s10(img, lt, dur):
    n = "10"
    title(img, "How to Write @keyframes", 1)
    t1, p0, p1, t2, f0, f1 = at(n, "បែបទីមួយ", dur), at(n, "សូន្យភាគរយ", dur), at(n, "មួយរយភាគរយ", dur), at(n, "បែបទីពីរ", dur), at(n, "From", dur), at(n, "To ", dur)
    k = come(lt, 0.0, 0.4)
    for i, (box, a, b, t, ta, tb, end) in enumerate(((EL, "0%", "100%", t1, p0, p1, t2), (ER, "from", "to", t2, f0, f1, dur + 9))):
        kk = max(0.45 * k, come(lt, t))
        rows = [[("k", "@keyframes", PINK), ("n", " moveBox", SKY), ("k", " {", SOFT)], [("a", f"  {a}".ljust(7), GOLD), ("a", "{ left: 0; }", SOFT)],
                [("b", f"  {b}".ljust(7), GOLD), ("b", "{ left: 400px; }", SOFT)], [("k", "}", SOFT)]]
        g = css(img, box, kk, rows, 48)
        ring(img, g["a"], GOLD, come(lt, ta) * (1 - come(lt, tb, 0.3)), 6, 4)
        ring(img, g["b"], GREEN, come(lt, tb) * (1 - come(lt, end, 0.3)), 6, 4)
    say(img, lt, [(at(n, "ពីរបែប", dur), "Two Ways", "to write the steps", GOLD_HI), (t1, "1. Percent", "ភាគរយ", GOLD_HI), (p0, "Start", "0%", GOLD_HI), (p1, "End", "100%", GREEN), (t2, "2. From and To", "from, to", GOLD_HI), (f0, "Start", "from = 0%", GOLD_HI), (f1, "End", "to = 100%", GREEN)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "Set Up the Box", 1)
    ts, tp, ta, tl, tt = at(n, "ជារាងការ៉េ", dur), at(n, "Position", dur), at(n, "Absolute", dur), at(n, "Left", dur), at(n, "Top", dur)
    k = come(lt, 0.0, 0.4)
    two = lambda r, j, a, b: [(f"p{r}{j}", "  width", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {a}", GREEN), (f"v{r}{j}", ";", SOFT), (f"q{r}", " height", GOLD), (f"q{r}", ":", SOFT), (f"w{r}", f" {b}", GREEN), (f"w{r}", ";", SOFT)]
    a, b = rule(".container", [("position", "relative")], 0), rule(".box", [("position", "absolute"), ("background", "orange")], 1)
    a[2:2] = [two(0, 1, "500px", "500px")]
    b[2:2] = [two(1, 5, "100px", "100px")]
    x, y = 150 * float(come(lt, tl, 0.6)), 150 * float(come(lt, tt, 0.6))
    to = stage(img, k, (x, y, ORANGE), line=False)
    if lt < tp:                                              # the way of the box: a square
        q = float(come(lt, ts, 1.0)) * 4
        c = [(120, 50), (380, 50), (450, 120), (450, 380), (380, 450), (120, 450), (50, 380), (50, 120)]
        for j in range(4):
            u, v = c[2 * j], c[2 * j + 1]
            C.H.arrow(img, to(X0 + u[0], Y0 + u[1]), to(X0 + v[0], Y0 + v[1]), min(1, max(0, q - j)) * (1 - come(lt, tp - 0.3, 0.3)), HOT, 8)
    for g, u, v, s, xy, an in ((come(lt, tl), (0, y + 50), (x, y + 50), "left", (535, 200), "lm"), (come(lt, tt), (x + 50, 0), (x + 50, y), "top", (535, 270), "lm")):
        if g > 0:
            C.H.arrow(img, to(X0 + u[0], Y0 + u[1]), to(X0 + v[0], Y0 + v[1]), 1, INKY, 8)
            write(img, to(*xy), s + ": 150px", mono(36), INKY, g, an)
    typing(img, lt, dur, n, a + b, [("ជារាងការ៉េ", "", GOLD_HI, "Move in a Square", "ជារាងការ៉េ"), ("Position", "p10", GOLD, "Property", "position"), ("Absolute", "v10", GREEN, "Position Absolute", "position: absolute;"),
                                    ("Left", "", SKY, "Move with Left and Top", "left, top")], 38)
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "@keyframes moveBox", 1)
    k = come(lt, 0.0, 0.4)
    t0 = at(n, "សូន្យភាគរយ", dur)
    to = stage(img, k, START, 0.0 if lt >= t0 else None, 1 if lt >= t0 else 0, now=0)
    te = at(n, "នេះជាចំណុច", dur)
    fr(img, to, (X0, Y0, 100, 100), HOT, come(lt, te), 8)
    typing(img, lt, dur, n, frame_rows(0), [("Keyframes", "k", PINK, "Make the Keyframes", "@keyframes"), ("Move Box", "n", SKY, "Its Name", "moveBox"), ("សូន្យភាគរយ", "s0", SKY, "First Step", "0%"), ("Background", "p00 v00", GREEN, "Orange", "background: orange;"),
                                            ("Left", "p01 v01 p02 v02", GREEN, "Left and Top = 0", "left: 0; top: 0;"), ("នេះជាចំណុច", "=s0", GOLD_HI, "Starting Point", "ចំណុចចាប់ផ្ដើម")], 48)
    finish(img)


def step(img, lt, dur, n, i, tc, tm, cues):
    """Keyframe i: the colour changes at tc, the box moves at tm."""
    title(img, f"Keyframe {i * 25}%", 1)
    k = 1.0
    _, x0, y0, c0 = STEPS[i - 1]
    _, x1, y1, c1 = STEPS[i]
    q = ease("ease", (lt - tm) / 1.2)
    tn = at(n, VO[n]["vo"].split(" ")[1] if i < 4 else "មួយរយភាគរយ", dur)
    st = (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, mix(c0, c1, float(come(lt, tc + 0.4, 0.5))))
    to = stage(img, k, st, (i - 1 + q) / 4, i + (1 if lt >= tn else 0), now=i if lt >= tn else i - 1)
    dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
    u = (X0 + x0 + 50 + dx * 65, Y0 + y0 + 50 + dy * 65)
    v = (X0 + x1 + 50 - dx * 65, Y0 + y1 + 50 - dy * 65)
    g = come(lt, tm - 1.0, 0.7)
    if g > 0 and q < 0.02:                                   # the way, until the box starts to move
        C.H.arrow(img, to(*u), to(*v), g, HOT, 9)
    typing(img, lt, dur, n, frame_rows(i), cues, 48, k=1.0)
    finish(img)


def s13(img, lt, dur):
    n = "13"
    step(img, lt, dur, n, 1, at(n, "ពណ៌លឿង", dur), at(n, "ដូច្នេះ", dur), [("ម្ភៃប្រាំភាគរយ", "s0", SKY, "Second Step", "25%"), ("Background", "p00 v00", GREEN, "Yellow", "background: yellow;"), ("Left", "p01 v01", GREEN, "Left = 400px", "left: 400px;"),
                                                                            ("Top", "p02 v02", GREEN, "Top = 0", "top: 0;"), ("ដូច្នេះ", "", GOLD_HI, "Move to the Right", "ទៅខាងស្ដាំ")])


def s14(img, lt, dur):
    n = "14"
    step(img, lt, dur, n, 2, at(n, "ពណ៌ខៀវ", dur), at(n, "ដូច្នេះ", dur), [("ហាសិបភាគរយ", "s0", SKY, "Third Step", "50%"), ("Background", "p00 v00", GREEN, "Blue", "background: blue;"), ("Left", "p01 v01", GREEN, "Left Stays the Same", "left: 400px;"),
                                                                           ("Top", "p02 v02", GREEN, "Top = 400px", "top: 400px;"), ("ដូច្នេះ", "", GOLD_HI, "Move Down", "ចុះក្រោម")])


def s15(img, lt, dur):
    n = "15"
    step(img, lt, dur, n, 3, at(n, "ពណ៌បៃតង", dur), at(n, "ដូច្នេះ", dur), [("ចិតសិបប្រាំភាគរយ", "s0", SKY, "Fourth Step", "75%"), ("Background", "p00 v00", GREEN, "Green", "background: green;"), ("Left", "p01 v01", GREEN, "Left = 0", "left: 0;"),
                                                                            ("Top", "p02 v02", GREEN, "Top Stays the Same", "top: 400px;"), ("ដូច្នេះ", "", GOLD_HI, "Move to the Left", "ទៅខាងឆ្វេង")])


def s16(img, lt, dur):
    n = "16"
    step(img, lt, dur, n, 4, at(n, "ពណ៌ទឹកក្រូច", dur), at(n, "ត្រឡប់", dur), [("មួយរយភាគរយ", "s0", SKY, "Last Step", "100%"), ("Background", "p00 v00", GREEN, "Orange Again", "background: orange;"), ("Left", "p01 v01 p02 v02", GREEN, "Left and Top = 0", "left: 0; top: 0;"),
                                                                              ("ត្រឡប់", "", GOLD_HI, "Back to the Start", "ត្រឡប់ទៅកន្លែងដើម")])


def full_rows():
    """The whole @keyframes, one line per step."""
    rows = [[("k", "@keyframes", PINK), ("n", " moveBox", SKY), ("k", " {", SOFT)]]
    for i, d in enumerate(KF):
        row = [(f"r{i}", f"  {i * 25}%".ljust(7), SKY), (f"r{i}", "{", SOFT)]
        for p, v in d:
            row += [(f"r{i}", f" {p}", GOLD), (f"r{i}", ":", SOFT), (f"r{i}", f" {v}", GREEN), (f"e{i}", ";", SOFT)]
        rows.append(row + [(f"z{i}", " }", SOFT)])
    return rows + [[("k", "}", SOFT)]]


def s17(img, lt, dur):
    n = "17"
    title(img, "The Complete Keyframes", 1)
    ts = [at(n, p, dur) for p in ("សូន្យ,", "ម្ភៃប្រាំ,", "ហាសិប,", "ចិតសិបប្រាំ", "មួយរយភាគរយ")]
    t5, tc, tp = at(n, "ប្រាំជំហាន", dur), at(n, "កំណត់ពណ៌", dur), at(n, "ទីតាំង", dur)
    k = come(lt, 0.0, 0.4)
    b = css(img, (50, 270, 1330, 800), k, full_rows(), 42)
    p = sum(0.25 * float(come(lt, t, 0.45)) for t in ts[1:])
    web(img, (1360, 270, 1870, 800), k, SC, boxes(state(p), 45, 20), PAGE)
    for i, t in enumerate(ts):
        end = ts[i + 1] if i < 4 else tc
        ring(img, union([b[f"r{i}"], b[f"z{i}"]]), GOLD, come(lt, t) * (1 - come(lt, end - 0.05, 0.2)), 4, 4)
    say(img, lt, [(t5, "5 Steps", "ប្រាំជំហាន", GOLD_HI), (tc, "A Color for Every Step", "background", GREEN), (tp, "A Place for Every Step", "left, top", SKY)])
    finish(img)


# ================================================================ 18-21 connect, loop, delay
def s18(img, lt, dur):
    n = "18"
    title(img, "The Box Does Not Move Yet", 1)
    td = at(n, "មិនទាន់ដំណើរការ", dur)
    to = stage(img, come(lt, 0.0, 0.4), START, 0.0)
    fr(img, to, (X0, Y0, 100, 100), (225, 40, 50), come(lt, td) * (1 - come(lt, at(n, "ដូច្នេះ", dur), 0.3)), 8)
    typing(img, lt, dur, n, rule(".box", [NAME, DURA]) , [("មិនទាន់ដំណើរការ", "", PINK, "Not Running Yet", "មិនទាន់ដំណើរការ"), ("ព្រោះ", "=s0", SKY, "Not Connected", ".box and @keyframes"), ("Animation-name", "p00", GOLD, "Connect the Keyframes", "animation-name"),
                                                         ("Animation-duration", "p01", GOLD, "Set the Time", "animation-duration"), (dur + 9, "v00 v01", GREEN, "", "")], 48)
    finish(img)


def s19(img, lt, dur):
    n = "19"
    title(img, "Play the Animation", 1)
    t0 = at(n, "ឥឡូវនេះ", dur)
    run(img, 1.0, lt - t0, count=1)
    typing(img, lt, dur, n, rule(".box", [NAME, DURA]), [("Animation-name", "=p00", GOLD, "Property", "animation-name"), ("Move Box", "v00", GREEN, "Name of the Keyframes", "moveBox"), ("ប្រាំវិនាទី", "v01", GREEN, "5 Seconds", "animation-duration: 5s;"),
                                                         ("ឥឡូវនេះ", "", GOLD_HI, "The Box Moves", "step by step"), ("ប៉ុន្តែ", "", PINK, "Only One Round", "តែមួយជុំប៉ុណ្ណោះ")], 48, k=1.0)
    finish(img)


def s20(img, lt, dur):
    n = "20"
    title(img, "Loop the Animation", 1)
    ti = at(n, "Infinite", dur)
    loop = lt >= ti + 0.5
    if loop:
        run(img, 1.0, lt - ti - 0.5)
    else:
        run(img, 1.0, lt - 0.2, count=1)
    typing(img, lt, dur, n, rule(".box", [NAME, DURA, (NAMES[4], "infinite" if lt >= ti else "1")]), [("Loop", "", GOLD_HI, "Loop", "ជាបន្តបន្ទាប់"), ("Animation-iteration-count", "p02", GOLD, "Property", "animation-iteration-count"), ("មួយ ", "v02", GREEN, "One Round", "1 (default)"),
                                                                                                    ("Infinite", "=v02", GREEN, "It Never Stops", "animation-iteration-count: infinite;")], 38)
    finish(img)


def s21(img, lt, dur):
    n = "21"
    title(img, "Wait Before the Start", 1)
    t4 = at(n, "បួនវិនាទី", dur) + 0.5
    to, *_ = run(img, come(lt, 0.0, 0.4), lt - t4, delay=4.0)
    if t4 <= lt < t4 + 4:
        write(img, to(X0 + 250, Y0 + 250), str(4 - int(lt - t4)), mono(190), INKY)
    typing(img, lt, dur, n, rule(".box", [NAME, DURA, ITER, (NAMES[3], "4s")]), [("រង់ចាំ", "", GOLD_HI, "Wait First", "រង់ចាំមុនពេលចាប់ផ្ដើម"), ("Animation-delay", "p03", GOLD, "Property", "animation-delay"), ("បួនវិនាទី", "v03", GREEN, "Wait 4 Seconds", "animation-delay: 4s;"),
                                                                                (t4 + 4, "", GREEN, "Now It Starts", "after 4 seconds")], 48)
    finish(img)


# ================================================================ 22-24 direction
def dir_rows(v):
    return rule(".box", [NAME, DURA, ITER, (NAMES[5], v)])


def s22(img, lt, dur):
    n = "22"
    title(img, "animation-direction: normal", 1)
    tr = at(n, "ជុំបន្ទាប់", dur)
    run(img, come(lt, 0.0, 0.4), lt - (tr - 5.0))            # the second round starts when the voice says it
    typing(img, lt, dur, n, dir_rows("normal"), [("Animation-direction", "p03", GOLD, "Property", "animation-direction"), ("Default", "v03", GREEN, "Default Value", "normal"), ("វាដំណើរការ", "", SKY, "From 0% to 100%", "forward"),
                                                 ("Infinite", "=v02", GREEN, "With Infinite", "animation-iteration-count: infinite;"), ("ជុំបន្ទាប់", "", GOLD_HI, "Start Again from 0%", "ចាប់ផ្ដើមពីដើម")], 48)
    finish(img)


def s23(img, lt, dur):
    n = "23"
    title(img, "animation-direction: reverse", 1)
    t = at(n, "Reverse", dur)
    if lt >= t + 0.4:
        run(img, 1.0, lt - t - 0.4, direction="reverse")
    else:
        stage(img, 1.0, START, 0.0)
    typing(img, lt, dur, n, dir_rows("reverse"), [("Reverse", "v03", GREEN, "Reverse", "animation-direction: reverse;"), ("បញ្ច្រាស", "", GOLD_HI, "From 100% to 0%", "បញ្ច្រាស")], 48, k=1.0)
    finish(img)


def s24(img, lt, dur):
    n = "24"
    title(img, "animation-direction: alternate", 1)
    t = at(n, "Alternate", dur)
    t0 = t + 0.4
    run(img, 1.0, max(0, lt - t0), direction="alternate")
    typing(img, lt, dur, n, dir_rows("alternate"), [("Alternate", "v03", GREEN, "Alternate", "animation-direction: alternate;"), ("ដំណើរការទៅមុខ", "", SKY, "Forward", "from 0% to 100%"), (t0 + 5, "", GOLD_HI, "Then Backward", "from 100% to 0%"), (t0 + 10, "", SKY, "Forward Again", "and so on")], 48, k=1.0)
    finish(img)


# ================================================================ 25-26 timing function, everything together
def s25(img, lt, dur):
    n = "25"
    title(img, "Smooth Movement", 1)
    te = at(n, "Ease-in-out", dur)
    ts, tf, tz = at(n, "ចាប់ផ្ដើមយឺត", dur), at(n, "លឿននៅ", dur), at(n, "យឺតវិញ", dur)
    k = come(lt, 0.0, 0.4)
    p, _, _ = play(max(0, lt - te - 0.4))
    to = web(img, B, k, SC, boxes(state(p, "ease-in-out")), PAGE)
    a, b = to(575, 180), to(845, 450)
    graph(img, (a[0], a[1], b[0], b[1]), "ease-in-out", k * come(lt, te), p * 4 % 1, HOT, (120, 130, 158))
    write(img, to(710, 130), "ease-in-out", mono(34), INKY, k * come(lt, te))
    txt(img, to(710, 490), "One step", 32, INKY, k * come(lt, te))
    typing(img, lt, dur, n, rule(".box", [NAME, DURA, ITER, (NAMES[2], "ease-in-out")]), [("Animation-timing-function", "p03", GOLD, "Property", "animation-timing-function"), ("ដូច Transition", "", SKY, "Same as Transition", "transition-timing-function"), ("Ease-in-out", "v03", GREEN, "Ease-in-out", "for every step"),
                                                                                        ("ចាប់ផ្ដើមយឺត", "", GOLD_HI, "Slow at the Start", "ចាប់ផ្ដើមយឺត"), ("លឿននៅ", "", PINK, "Fast in the Middle", "លឿននៅពាក់កណ្ដាល"), ("យឺតវិញ", "", GOLD_HI, "Slow at the End", "យឺតវិញ")], 48)
    finish(img)


def s26(img, lt, dur):
    n = "26"
    title(img, "All 6 Properties Together", 1)
    t6, tm = at(n, "Animation Properties", dur), at(n, "ដើម្បីបង្កើត", dur)
    rows = rule(".box", list(zip(NAMES, ("moveBox", "5s", "ease-in-out", "1s", "infinite", "alternate"))))
    k = come(lt, 0.0, 0.4)
    run(img, k, lt, "ease-in-out", direction="alternate", delay=1.0)
    b = css(img, A, k, rows, 44)
    for j in range(6):
        t = t6 + j * 0.35
        ring(img, union([b[f"p0{j}"], b[f"v0{j}"]]), GOLD, come(lt, t, 0.2) * (1 - come(lt, t + 0.35, 0.2)), 3, 4)
    say(img, lt, [(t6, "Animation Properties", "use them together", GOLD_HI), (tm, "Our Own Animation", "បង្កើតចលនាតាមដែលយើងចង់បាន", GREEN)])
    finish(img)


# ================================================================ 27-28 summary, end
def s27(img, lt, dur):
    n = "27"
    title(img, "Lesson Summary", 1)
    tk, ta = at(n, "Keyframes", dur), at(n, "ចំណែក", dur)
    ts = [at(n, p, dur) for p in ("ភ្ជាប់", "រយៈពេល", "ល្បឿន", "ពេលរង់ចាំ", "ចំនួនដង", "ទិសដៅ")]
    k = come(lt, 0.0, 0.4)
    on = lt < ta
    card(img, (70, 245, 850, 815), k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
    write(img, (460, 300), "@keyframes", mono(54), PINK, k)
    txt(img, (460, 362), "Every step of the animation", 38, WHITE, k, weight="Medium")
    p = play(lt)[0]
    tile(img, (115, 405, 805, 790), k, 0.7, boxes(state(p), 60, 25))
    for i, (q, _, _, c) in enumerate(STEPS):
        y = 445 + i * 76
        L4.shape(img, k, lambda d, y=y, c=c: d.ellipse((585, y - 16, 617, y + 16), fill=tuple(c) + (255,), outline=INK + (255,), width=3))
        write(img, (640, y), f"{i * 25}%", mono(42), INKY, k, "lm")
    card(img, (880, 245, 1850, 815), k, WHITE if on else GOLD, glow=0.0 if on else 1.0)
    write(img, (1365, 300), "Animation Properties", mono(50), GOLD_HI, k)
    for j, s in enumerate(NAMES):
        y = 385 + j * 74
        g = lt >= ts[j]
        kk = max(0.55 * k, come(lt, ts[j]))
        write(img, (930, y), str(j + 1), mono(42), SKY, kk, "lm")
        write(img, (985, y), s, mono(42), GOLD_HI if g else WHITE, kk, "lm")
        end = ts[j + 1] if j < 5 else dur + 9
        ring(img, (985, y - 26, 985 + mono(42).getlength(s), y + 26), GOLD, come(lt, ts[j], 0.2) * (1 - come(lt, end, 0.2)), 5, 4)
    says = (("Connect to the Element", "animation-name"), ("Time of One Round", "animation-duration"), ("Speed", "animation-timing-function"), ("Wait", "animation-delay"), ("Rounds", "animation-iteration-count"), ("Direction", "animation-direction"))
    say(img, lt, [(tk, "Steps of the Animation", "@keyframes", PINK)] + [(t, a, b, GOLD_HI) for t, (a, b) in zip(ts, says)])
    finish(img)


def s28(img, lt, dur):
    n = "28"
    tt, tb, te = at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Keyframes & Animation", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 800)
        web(img, box, k, 2.0, site(lt + 1.0, size_of(box, 2.0)[0]), PAGE, "my-website.html")
        pair(img, 330, 940, "Lively Website", "with @keyframes", 46, k * (1 - come(lt, tt - 0.3, 0.3)), GOLD_HI)
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
