"""CSS Pseudo-Elements (CSS lesson 13, Seksaa Tech): motion style 1 `clean`, same look as lessons 11-12 (helpers reused). 16:9 only.
One function per script line, s00..s28; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
Paragraphs are wrapped by flow(), which follows the CSS rules (first line, first letter, content before / after, selection),
so the picture is what the code does.
"""
import functools, json, pathlib, sys
from typing import NamedTuple

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 12)]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from typography_scenes import face  # noqa: E402
from state_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, FULL, PAGE, E, C,  # noqa: E402,F401
                          background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill, end_card,
                          web, tile, fr, title, say, size_of, A, B, html, el, path, mouse)

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 0.8, "02": 0.8, "03": 1.2, "04": 0.8, "05": 0.6, "06": 1.0, "07": 0.8, "08": 0.8, "09": 1.2, "10": 0.8, "11": 0.8, "12": 1.2,
         "13": 2.4, "14": 0.8, "15": 0.8, "16": 1.6, "17": 0.8, "18": 1.2, "19": 0.8, "20": 0.8, "21": 1.2, "22": 0.8, "23": 0.8, "24": 1.0,
         "25": 1.2, "26": 1.2, "27": 1.2, "28": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
BLACK, RED, BLUE, YELLOW, CGREEN = (0, 0, 0), (255, 0, 0), (0, 0, 255), (255, 255, 0), (0, 128, 0)      # the CSS colours of the code
SEL = ((0, 120, 215), WHITE)                                 # selected text when no CSS says anything
GRAY = (120, 134, 160)                                       # code in a comment


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- text of the page (CSS px)
class Icon(NamedTuple):
    """content: url(...): a picture that stands in the line like a letter."""
    kind: str
    w: float
    h: float


class Flow(NamedTuple):
    els: tuple
    lines: tuple           # box of each line (x, y, w, h)
    chars: tuple           # (line, x0, x1) of each letter of the text, without before / after
    icons: tuple           # (kind, x, y, w, h)
    gen: tuple             # boxes of the text made by ::before and ::after
    bottom: float


ICON, PHOTO = Icon("icon", 24, 24), Icon("photo", 60, 38)
TS, WT = 16, 500


@functools.lru_cache(maxsize=4000)
def tw(s, ts=TS, wt=WT):
    return face("sans", 100, wt).getlength(s) * ts / 100


@functools.lru_cache(maxsize=4)
def metrics(wt):
    a, d = face("sans", 100, wt).getmetrics()
    return a / 100, d / 100


def word(x, base, s, ts, tc, wt=WT):
    """Text with its baseline at `base` (E centres the text in its box)."""
    a, d = metrics(wt)
    mid = base - (a - d) / 2 * ts
    return E(round(x, 2), round(mid - ts / 2, 2), round(tw(s, ts, wt), 2), ts, None, text=s, ts=ts, tc=tc, wt=wt)


@functools.lru_cache(maxsize=600)
def flow(text, x, y, w, fl=None, lc=None, ls=None, before=None, after=None, gc=None, sel=None, tc=BLACK, ts=TS, wt=WT):
    """<p>text</p>, w wide. fl = first-line colour, lc / ls = first-letter colour / size, before / after = text or Icon, gc = their
    colour, sel = (first letter, end, background, text colour)."""
    units = []                                               # (letter or Icon, size, colour, number in the text)
    for src in (before, None, after):
        if src is before and before is not None or src is after and after is not None:
            units += [(c, ts, gc or tc, -1) for c in ([src] if isinstance(src, Icon) else src)]
        elif src is None and not any(u[3] >= 0 for u in units):
            units += [(c, ls if ls and i == 0 else ts, lc if lc and i == 0 else None, i) for i, c in enumerate(text)]

    def runs(us, key):
        out = []
        for u in us:
            if out and not isinstance(u[0], Icon) and not isinstance(out[-1][0][0], Icon) and key(out[-1][-1]) == key(u):
                out[-1].append(u)
            else:
                out.append([u])
        return out

    def wide(us):
        return sum(r[0][0].w + 4 if isinstance(r[0][0], Icon) else tw("".join(u[0] for u in r), r[0][1], wt) for r in runs(us, lambda u: u[1]))
    words, cur = [], []
    for u in units:
        cur.append(u)
        if u[0] == " ":
            words.append(cur); cur = []
    words.append(cur)
    rows = [[]]
    for wd in words:
        if rows[-1] and wide(rows[-1] + (wd[:-1] if wd and wd[-1][0] == " " else wd)) > w:
            rows.append([])
        rows[-1] = rows[-1] + wd
    els, lines, chars, icons, gen, yy = [], [], {}, [], [], y
    for li, us in enumerate(rows):
        asc = max([ts * 1.02] + [u[0].h if isinstance(u[0], Icon) else u[1] * 1.02 for u in us])
        dsc = max([ts * 0.36] + [0 if isinstance(u[0], Icon) else u[1] * 0.36 for u in us])
        base, h, xx = yy + asc, asc + dsc, x

        def look(u):
            on = sel and sel[0] <= u[3] < sel[1]
            c = sel[3] if on else u[2] or (fl if fl and li == 0 else tc)
            return u[1], c, u[3] < 0
        back, marks = [], []
        for r in runs(us, look):
            if isinstance(r[0][0], Icon):
                ic = r[0][0]
                icons.append((ic.kind, xx, base - ic.h, ic.w, ic.h))
                gen.append((xx, base - ic.h, ic.w, ic.h))
                xx += ic.w + 4
                continue
            s, (sz, col, made) = "".join(u[0] for u in r), look(r[0])
            for i, u in enumerate(r):
                a, b = xx + tw(s[:i], sz, wt), xx + tw(s[:i + 1], sz, wt)
                if u[3] >= 0:
                    chars[u[3]] = (li, a, b)
                    if sel and sel[0] <= u[3] < sel[1]:
                        marks.append((a, b))
            if s.strip():
                els.append(word(xx + tw(s, sz, wt) - tw(s.lstrip(), sz, wt), base, s.strip(), sz, col, wt))
            if made:
                q = s.strip()
                gen.append((xx + tw(s, sz, wt) - tw(s.lstrip(), sz, wt), yy, tw(q, sz, wt), h))
            xx += tw(s, sz, wt)
        if marks:
            a, b = min(m[0] for m in marks), max(m[1] for m in marks)
            back.append(E(round(a, 2), round(yy, 2), round(b - a, 2), round(h, 2), sel[2]))
        n = len([e for e in els if e.y + e.h > yy]) if back else 0
        els[len(els) - n:len(els) - n] = back                # the background is under the letters
        lines.append((x, yy, xx - x, h))
        yy += h
    return Flow(tuple(els), tuple(lines), tuple(chars[i] for i in range(len(text))), tuple(icons), tuple(gen), yy)


def hit(f, tip):
    """Number of the letter under the mouse: where a drag stops."""
    li = 0 if tip[1] < f.lines[0][1] else max(i for i, l in enumerate(f.lines) if l[1] <= tip[1])
    n = [i for i, c in enumerate(f.chars) if c[0] == li]
    return n[0] + sum(1 for i in n if (f.chars[i][1] + f.chars[i][2]) / 2 < tip[0])


def up(els, s):
    """The page scrolled by s px; only what can still be seen."""
    return [e._replace(y=round(e.y - s, 2)) for e in els if e.y + e.h - s > -4]


def listing(kind, items, x, y, mc=BLACK, ms=TS, ts=TS):
    """<ul> / <ol>: elements, boxes of the markers, bottom. mc / ms = li::marker colour and font-size."""
    out, marks, (big) = [], [], max(ts, ms)
    for i, s in enumerate(items):
        base = y + big * 1.02
        if kind == "ul":
            r = ms * 0.36
            out.append(E(round(x + 26 - r / 2, 2), round(base - ms * 0.35 - r / 2, 2), round(r, 2), round(r, 2), mc, rad=(r / 2,) * 4))
        else:
            q = f"{i + 1}."
            out.append(word(x + 34 - tw(q, ms), base, q, ms, mc))
        out.append(word(x + 40, base, s, ts, BLACK))
        marks.append((x + 14, y, 22, big * 1.38))
        y += big * 1.38
    return out, marks, y


@functools.lru_cache(maxsize=8)
def picture(kind, w, h):
    return L4.tile(w) if kind == "icon" else L4.cover(w, h)


def icons(img, to, f, k):
    for kind, x, y, w, h in f.icons:
        a, b = to(x, y), to(x + w, y + h)
        if k > 0:
            L4.paste_alpha(img, picture(kind, int(b[0] - a[0]), int(b[1] - a[1])), (int(a[0]), int(a[1])), min(1.0, float(k)))


def on_tile(box, sc):
    return lambda x, y: (box[0] + x * sc, box[1] + y * sc)


# ---------------------------------------------------------------- the page of the lesson
SC, PW, X0, Y0 = 2.4, 298, 8, 8                              # browser beside the code: 314 x 194 CSS px
TEXT = ("CSS gives style to a web page. It can change the colors, the fonts and the space of every element. "
        "One small rule can style only one part, and we do not add a new HTML tag.")
SRC = ["CSS gives style to a web page. It can", "change the colors, the fonts and the", "space of every element. One small rule",
       "can style only one part, and we do not", "add a new HTML tag."]
SRC_ROWS = [[("<p>", SKY, 1)]] + [[("  " + s, WHITE, 1)] for s in SRC] + [[("</p>", SKY, 1)]]
P2, H2 = "HTML builds the page.", "Seksaa Tech Academy"
SCF, XF, YF = 3.0, 20, 5                                      # the wide page: 505 x 161 CSS px


def para(x=X0, y=Y0, **kw):
    return flow(TEXT, x, y, PW, **kw)


def small(img, k, f, extra=()):
    """Browser beside the code with a paragraph."""
    to = web(img, B, k, SC, list(extra) + list(f.els), PAGE)
    icons(img, to, f, k)
    return to


def wide(img, k, f, name="", extra=(), kn=1.0):
    """One wide page; the selector is written on its right side."""
    to = web(img, FULL, k, SCF, list(extra) + list(f.els), PAGE)
    icons(img, to, f, k)
    if name:
        write(img, to(414, 80), name, mono(52), INKY, k * kn)
    return to


def compare(img, lt, k, t, name, f0, f1, col=GOLD):
    """The page without and with the rule. Returns to_px of both."""
    out = []
    for i, (f, s) in enumerate(((f0, "Without CSS"), (f1, name))):
        x = 80 + i * 890
        kk = k if i == 0 else max(0.4 * k, come(lt, t))
        card(img, (x, 245, x + 870, 815), kk, col if i else WHITE, glow=1.0 if i and lt >= t else 0.0)
        write(img, (x + 435, 297), s, mono(46), GOLD_HI if i else SKY, kk)
        bx = (x + 48, 345, x + 822, 790)
        tile(img, bx, kk, 2.4, list(f.els))
        out.append(on_tile(bx, 2.4))
    return out


# ---------------------------------------------------------------- code
FL = ("p::first-line", [("color", "blue")])
FT = ("p::first-letter", [("color", "red"), ("font-size", "50px")])
BE = ("p::before", [("content", '"HELLO! "'), ("color", "red")])
AF = ("p::after", [("content", '" END!"'), ("color", "red")])
SE = ("::selection", [("background", "yellow"), ("color", "red")])
SH = ("h2::selection", [("background", "green"), ("color", "white")])
MA = ("li::marker", [("color", "red"), ("font-size", "20px")])


def sheet(img, k, rules, a=None, size=54, off=()):
    """style.css. rules = [(selector, [(property, value)])]; parts s0, p00, v00 (rule, line). off = rules inside a comment."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    rows, names = [], []
    for r, (sel, decls) in enumerate(rules):
        q = r in off
        c = lambda col: GRAY if q else col
        rows.append([(("/* " if q else "") + sel, c(SKY), g(f"s{r}")), (" {", c(SOFT), g(f"s{r}"))]); names.append([f"s{r}", ""])
        for j, (p, v) in enumerate(decls):
            pn, vn = f"p{r}{j}", f"v{r}{j}"
            rows.append([("  " + p, c(GOLD), g(pn)), (":", c(SOFT), g(pn)), (" " + v, c(GREEN), g(vn)), (";", c(SOFT), g(vn))]); names.append([pn, "", vn, ""])
        rows.append([("} */" if q else "}", c(SOFT), g(f"s{r}"))]); names.append([f"e{r}"])
    out = {}
    for row, nm in zip(L2.ed(img, A, k, "style.css", rows, size), names):
        out.update(zip(nm, row))
    return out


def typing(img, lt, dur, n, rules, cues, size=54, off=()):
    """CSS typed as the voice names it. cues = [(phrase, nth, "part part", colour, big label, small label)]; parts that no cue
    names are there from the start, "=p00" is only ringed. Returns the boxes of the parts."""
    ts, a = [at(n, p, dur, q) for p, q, *_ in cues], {}
    for (_, _, parts, *_), t in zip(cues, ts):
        for p in parts.split():
            a.setdefault(p.strip("="), 1 if p[0] == "=" else come(lt, t, 0.6))
    b = sheet(img, 1 if n == "06" else come(lt, 0.0, 0.4), rules, a, size, off)
    for j, ((_, _, parts, col, *_), t) in enumerate(zip(cues, ts)):
        gone = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        q = [b[p.strip("=")] for p in parts.split()]
        if q:
            ring(img, union(q), col, come(lt, t + 0.3) * (1 - gone), 6, 4)
    say(img, lt, [(t, big, sm, col) for (_, _, _, col, big, sm), t in zip(cues, ts)])
    return b


# ================================================================ 00-04 the idea, HTML
SITE_P = "CSS makes a web page beautiful and easy to read. One small rule can change only one part of a text."


def site(tip, w, drag=None):
    """A small web site that uses the six pseudo-elements. 225 CSS px high. drag = where the selection starts."""
    f0 = flow(SITE_P, 26, 84, w - 330, fl=(30, 90, 220), lc=(225, 40, 90), ls=44, ts=17)
    sel = None
    if drag is not None:
        a, b = sorted((hit(f0, drag), hit(f0, tip)))
        sel = (a, b, YELLOW, RED) if b > a else None
    f = flow(SITE_P, 26, 84, w - 330, fl=(30, 90, 220), lc=(225, 40, 90), ls=44, ts=17, sel=sel)
    h = flow("Learn CSS", 26, 38, 400, after=" NEW!", gc=(225, 40, 90), ts=30, wt=700, tc=(30, 38, 60))
    out = [E(0, 0, w, 34, PURPLE), word(18, 23, "My Website", 16, WHITE, 700)]
    out += [word(w - 270 + i * 88, 22, s, 15, WHITE, 600) for i, s in enumerate(("Home", "Lessons", "Contact"))]
    out += list(h.els) + list(f.els)
    x = w - 270
    out.append(E(x, 48, 250, 160, WHITE, rad=(10,) * 4, bd=1.5, bdc=(205, 214, 232)))
    out.append(word(x + 18, 74, "Lessons", 18, (30, 38, 60), 700))
    a, _, y = listing("ul", ("HTML", "CSS"), x + 4, 84, (225, 40, 90), 24, 17)
    b, _, _ = listing("ol", ("JavaScript",), x + 4, y + 4, (30, 90, 220), 24, 17)
    return out + a + b, f0


def s00(img, lt, dur):
    """Everything is on screen from frame 0; the mouse then selects some text."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ១៣ · Lesson 13", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Pseudo-Elements", 92, WHITE)
    txt(img, (S.W / 2, 296), "Style only one part of an element", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    w = size_of(box, 1.95)[0]
    f = site((0, 0), w)[1]
    y1, y2 = f.lines[1][1] + 12, f.lines[2][1] + 12
    ts = at(n, "សំខាន់", dur)
    tip = path(lt, (300, 205), (ts - 0.9, (28, y1)), (ts + 0.2, (150, y1)), (ts + 1.0, (190, y2)))
    to = web(img, box, 1, 1.95, site(tip, w, (28, y1) if lt >= ts + 0.1 else None)[0], PAGE)
    mouse(img, to, tip, 1)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What is a Pseudo-Element?", come(lt, 0.0, 0.4))
    tk, ts, tp, tw_ = at(n, "Keyword", dur), at(n, "Style", dur), at(n, "ផ្នែកណាមួយ", dur), at(n, "ទាំងមូលឡើយ", dur)
    k = come(lt, 0.0, 0.4)
    f = para(XF, YF + 8, fl=BLUE if lt >= tp else None)
    to = wide(img, k, f, "::first-line", kn=come(lt, tk))
    whole = (XF - 2, f.lines[0][1], PW + 4, f.bottom - f.lines[0][1])
    fr(img, to, whole, SKY, come(lt, 0.4) * (1 - come(lt, tp, 0.3)))
    x, y, w, h = f.lines[0]
    fr(img, to, (x, y + 1, w, h - 2), HOT, come(lt, tp), 3)
    say(img, lt, [(tk, "CSS Keyword", "Pseudo-Element", GOLD_HI), (ts, "Give a Style", "to one part of the element", SKY), (tp, "Only One Part", "ផ្នែកណាមួយនៃ Element", GOLD_HI), (tw_, "Not the Whole Element", "the other lines stay the same", GREEN)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "Why Use Pseudo-Elements?", 1)
    te, tl, ti, tm = at(n, "បង្កើត Element", dur), at(n, "អក្សរដំបូង", dur), at(n, "បន្ទាត់ដំបូង", dur), at(n, "ផ្នែកផ្សេងៗ", dur)
    k = come(lt, 0.0, 0.4)
    b = html(img, k, SRC_ROWS, 40, A)
    ring(img, union([q for row in b for q in row]), GREEN, come(lt, te) * (1 - come(lt, tl, 0.3)), 8, 5)
    f = para(fl=BLUE if lt >= ti else None, lc=RED if lt >= tl else None, ls=50 if lt >= tl else None, after=" END!" if lt >= tm else None, gc=(200, 60, 160))
    to = small(img, k, f)
    li, a, z = f.chars[0]
    fr(img, to, (a, f.lines[0][1] + 8, z - a, f.lines[0][3] - 12), HOT, come(lt, tl) * (1 - come(lt, ti, 0.3)), 3)
    say(img, lt, [(0.4, "Easy to Style", "with CSS only", GOLD_HI), (te, "No New HTML Element", "the HTML stays the same", GREEN), (tl, "First Letter", "::first-letter", PINK), (ti, "First Line", "::first-line", SKY), (tm, "And More", "::before, ::after ...", GOLD_HI)])
    finish(img)


NAMES = ("first-line", "first-letter", "before", "after", "selection", "marker")
DESC = ("Style the first line", "Style the first letter", "Content in front", "Content at the end", "Style the selected text", "Style the list marker")


def mini(j, w):
    """Small page for each pseudo-element, about 50 CSS px high."""
    if j == 0:
        return flow("The first line is blue, the other line is black.", 10, 3, w - 20, fl=BLUE).els
    if j == 1:
        return flow("Hello CSS", 10, 0, w, lc=RED, ls=34).els
    if j == 2:
        return flow("I am a paragraph.", 10, 14, w, before="HELLO! ", gc=RED).els
    if j == 3:
        return flow("I am a paragraph.", 10, 14, w, after=" END!", gc=RED).els
    if j == 4:
        return flow("Select this text", 10, 14, w, sel=(7, 16, YELLOW, RED)).els
    a, b = listing("ul", ("HTML", "CSS"), 0, 3, RED), listing("ol", ("HTML", "CSS"), 104, 3, RED)
    return a[0] + b[0]


def six(img, lt, k, ts, end, colon=0.0):
    """Six cards; each lights up when its name is said."""
    for j, s in enumerate(NAMES):
        x, y = 75 + (j % 3) * 595, 235 + (j // 3) * 300
        nxt = next((t for t in ts[j + 1:] if t > ts[j]), end)
        on = ts[j] <= lt < nxt
        kk = max(0.45 * k, come(lt, ts[j]))
        card(img, (x, y, x + 580, y + 285), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        f = mono(46)
        w0, w1 = f.getlength("::"), f.getlength(s)
        x0 = x + 290 - (w0 + w1) / 2
        write(img, (x0 + w0 / 2, y + 48), "::", f, PINK if colon > 0.3 else GOLD_HI, kk)
        write(img, (x0 + w0 + w1 / 2, y + 48), s, f, GOLD_HI, kk)
        ring(img, (x0, y + 24, x0 + w0, y + 72), PINK, colon, 6, 4)
        txt(img, (x + 290, y + 104), DESC[j], 34, WHITE, kk, weight="Medium")
        tile(img, (x + 22, y + 138, x + 558, y + 265), kk, 2.5, mini(j, 536 / 2.5))


def s03(img, lt, dur):
    n = "03"
    title(img, "6 Pseudo-Elements", 1)
    ts = [at(n, p, dur) for p in ("First-Line", "First-Letter", "Before", "After", "Selection", "Marker")]
    tc, te = at(n, "នៅពេលសរសេរ", dur), at(n, "ខូឡុន", dur)
    six(img, lt, come(lt, 0.0, 0.4), ts, tc, come(lt, te))
    say(img, lt, [(te, "Double Colon  ::", "ដាក់នៅពីមុខឈ្មោះរបស់វា", PINK)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "HTML Code", 1)
    tp, tl, tc = at(n, "P Element", dur), at(n, "ប្រាំបន្ទាត់", dur), at(n, "ភ្ជាប់", dur)
    k = come(lt, 0.0, 0.4)
    link = [[("<link", SKY, 1), (" rel=", GOLD, 1), ('"stylesheet"', GREEN, 1)], [("      href=", GOLD, 1), ('"style.css"', GREEN, 1), (">", SKY, 1)]]
    b = html(img, k, link + SRC_ROWS, 40, A)
    ring(img, union([q for row in b[2:] for q in row]), GOLD, come(lt, tp) * (1 - come(lt, tc, 0.3)), 6, 4)
    ring(img, union(b[0] + b[1]), PINK, come(lt, tc), 6, 4)
    f = para()
    to = small(img, k, f)
    fr(img, to, (X0, f.lines[0][1], PW, f.bottom - Y0), HOT, come(lt, tp) * (1 - come(lt, tc, 0.3)), 5)
    for i, (x, y, w, h) in enumerate(f.lines):
        write(img, (1070, to(0, y + h / 2)[1]), str(i + 1), mono(40), GOLD_HI, come(lt, tl + i * 0.16))
    say(img, lt, [(tp, "P Element", "<p>", GOLD_HI), (tl, "5 Lines of Text", "ប្រាំបន្ទាត់", GOLD_HI), (tc, "Connected to CSS", "style.css", PINK)])
    finish(img)


# ================================================================ 05-07 ::first-line
def s05(img, lt, dur):
    n = "05"
    title(img, "1. ::first-line", come(lt, 0.0, 0.4))
    t0, tl = at(n, "First-Line", dur), at(n, "បន្ទាត់ដំបូង", dur)
    f = para(XF, YF + 8, fl=BLUE if lt >= tl else None)
    to = wide(img, come(lt, 0.0, 0.4), f, "::first-line", kn=come(lt, t0))
    x, y, w, h = f.lines[0]
    fr(img, to, (x, y + 1, w, h - 2), HOT, come(lt, tl), 3)
    say(img, lt, [(t0, "Pseudo-Element", "::first-line", GOLD_HI), (tl, "Style the First Line", "បន្ទាត់ដំបូងរបស់ Element", SKY)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "p::first-line", 1)
    t1, tb, tc = at(n, "បន្ទាត់ទីមួយ", dur), at(n, "ពណ៌ខៀវ", dur), at(n, "P ខូឡុន", dur)
    f = para(fl=BLUE if lt >= tb + 0.5 else None)
    to = small(img, come(lt, 0.0, 0.4), f)
    x, y, w, h = f.lines[0]
    fr(img, to, (x, y + 1, w, h - 2), HOT, come(lt, t1) * (1 - come(lt, tc, 0.3)) + come(lt, tb + 0.5), 3)
    if lt < tc:                                              # the HTML until the voice comes to the code
        html(img, come(lt, 0.0, 0.4), SRC_ROWS, 40, A)
        say(img, lt, [(at(n, "ប្រាំបន្ទាត់", dur), "5 Lines", "in the P Element", SKY), (t1, "Only the First Line", "តែបន្ទាត់ទីមួយ", GOLD_HI), (tc, "Selector", "p::first-line", SKY)])
    else:
        typing(img, lt, dur, n, [FL], [("P ខូឡុន", 0, "s0", SKY, "Selector", "p::first-line"), ("Color", 0, "p00", GOLD, "Property", "color"), ("ពណ៌ខៀវ", 0, "v00", GREEN, "Blue Text", "color: blue;")], 58)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "The Result", 1)
    to_, tb = at(n, "បន្ទាត់ទីមួយ", dur), at(n, "ពណ៌ខៀវ", dur)
    f = para(10, 12, fl=BLUE)
    to = compare(img, lt, come(lt, 0.0, 0.4), 0.3, "p::first-line", para(10, 12), f)[1]
    x, y, w, h = f.lines[0]
    fr(img, to, (x, y + 1, w, h - 2), HOT, come(lt, to_), 3)
    say(img, lt, [(to_, "Only the First Line", "the other lines stay black", GOLD_HI), (tb, "It Turns Blue", "color: blue;", SKY)])
    finish(img)


# ================================================================ 08-10 ::first-letter
def letter(f):
    _, a, z = f.chars[0]
    x, y, w, h = f.lines[0]
    return (a, y + 2, z - a, h - 4) if h < 40 else (a, y + 11, z - a, h - 25)


def s08(img, lt, dur):
    n = "08"
    title(img, "2. ::first-letter", come(lt, 0.0, 0.4))
    t0, tl = at(n, "First-Letter", dur), at(n, "អក្សរដំបូង", dur)
    big = 16 + round(34 * float(come(lt, tl, 0.7)), 1)
    f = para(XF, round(10 - 10 * (big - 16) / 34, 1), lc=RED if lt >= tl else None, ls=big if big > 16 else None)
    to = wide(img, come(lt, 0.0, 0.4), f, "::first-letter", kn=come(lt, t0))
    fr(img, to, letter(f), HOT, come(lt, tl + 0.7), 3)
    say(img, lt, [(t0, "Pseudo-Element", "::first-letter", GOLD_HI), (tl, "Style the First Letter", "អក្សរដំបូងរបស់ Element", PINK)])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    title(img, "p::first-letter", 1)
    tr, tz = at(n, "ពណ៌ក្រហម", dur), at(n, "50 Pixel", dur)
    big = 16 + round(34 * float(come(lt, tz + 0.4, 0.6)), 1)
    f = para(lc=RED if lt >= tr + 0.5 else None, ls=big if big > 16 else None)
    to = small(img, come(lt, 0.0, 0.4), f)
    fr(img, to, letter(f), HOT, come(lt, tr + 0.5) * (1 - come(lt, tz + 0.2, 0.2)) + come(lt, tz + 1.0), 3)
    typing(img, lt, dur, n, [FT], [("P First-Letter", 0, "s0", SKY, "Selector", "p::first-letter"), ("Color", 0, "p00", GOLD, "Property", "color"), ("ពណ៌ក្រហម", 0, "v00", GREEN, "Red Letter", "color: red;"),
                                   ("Font-Size", 0, "p01", GOLD, "Property", "font-size"), ("50 Pixel", 0, "v01", GREEN, "50 Pixels", "font-size: 50px;")], 56)
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "The Result", 1)
    t0, tr, tz = at(n, "អក្សរដំបូង", dur), at(n, "ពណ៌ក្រហម", dur), at(n, "50 Pixel", dur)
    f = para(10, 8, lc=RED, ls=50)
    to = compare(img, lt, come(lt, 0.0, 0.4), 0.3, "p::first-letter", para(10, 8), f)[1]
    fr(img, to, letter(f), HOT, come(lt, t0), 3)
    say(img, lt, [(t0, "The First Letter", "p::first-letter", GOLD_HI), (tr, "It Is Red", "color: red;", PINK), (tz, "It Is Bigger", "font-size: 50px;", GREEN)])
    finish(img)


# ================================================================ 11-14 ::before
BOXC, BOXB = (226, 237, 255), (120, 160, 225)


def s_place(img, lt, dur, n, name, side, made, tn, tw_, to_):
    """::before / ::after: new content inside the element, beside the first content."""
    title(img, f"{'3' if side == 'before' else '4'}. {name}", come(lt, 0.0, 0.4))
    k = come(lt, 0.0, 0.4)
    kw = {side: made, "gc": RED} if lt >= tw_ else {}
    s = "This is the original content of the element."
    f = flow(s, 34, 50, 290, ts=22, **kw)
    base = flow(s, 34, 50, 290, ts=22, gc=RED, **{side: made})
    box = E(20, 36, 318, base.bottom - 36 + 14, BOXC, rad=(6,) * 4, bd=2, bdc=BOXB)
    to = wide(img, k, f, name, [box], come(lt, 0.4))
    write(img, to(24, 24), "<p>", mono(44), INKY, k, "lm")
    if f.gen:
        x, y, w, h = f.gen[0]
        fr(img, to, (x, y, w, h), HOT, come(lt, tw_ + 0.2), 3)
    return to


def s11(img, lt, dur):
    n = "11"
    tn, ti, tf, to_ = at(n, "Content ថ្មី", dur), at(n, "ខាងក្នុង", dur), at(n, "នៅពីមុខ", dur), at(n, "Content ដើម", dur)
    s_place(img, lt, dur, n, "::before", "before", "HELLO! ", tn, tn, to_)
    say(img, lt, [(tn, "Add New Content", "Content ថ្មី", GOLD_HI), (ti, "Inside the Element", "in the same <p>", SKY), (tf, "In Front", "before the original content", GREEN)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "p::before", 1)
    tx, th, tr = at(n, "បិទ", dur), at(n, "Hello", dur), at(n, "ពណ៌ក្រហម", dur)
    out = lt >= tx + 0.4
    f = para(lc=None if out else RED, ls=None if out else 50, before="HELLO! " if lt >= th + 0.5 else None, gc=RED if lt >= tr + 0.5 else BLACK)
    to = small(img, come(lt, 0.0, 0.4), f)
    if f.gen:
        fr(img, to, f.gen[0], HOT, come(lt, th + 0.6), 2)
    typing(img, lt, dur, n, [FT, BE], [("បិទ", 0, "=s0 =e0 =v01", PINK, "Comment", "/* the old code is off */"), ("P Before", 0, "s1", SKY, "Selector", "p::before"), ("Content", 0, "p10", GOLD, "Property", "content"),
                                       ("Hello", 0, "v10", GREEN, "New Text", 'content: "HELLO! ";'), ("កំណត់ពណ៌", 0, "p11", GOLD, "Property", "color"), ("ពណ៌ក្រហម", 0, "v11", GREEN, "Red Text", "color: red;")], 44, (0,) if out else ())
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "Image or Icon", 1)
    tp, ti = at(n, "រូបភាព", dur), at(n, "Icon", dur)
    k = come(lt, 0.0, 0.4)
    for i, (s, ic, t) in enumerate((("url(photo.jpg)", PHOTO, tp), ("url(icon.png)", ICON, ti))):
        x = 80 + i * 890
        kk = max(0.45 * k, come(lt, t))
        card(img, (x, 245, x + 870, 815), kk, GOLD, glow=1.0 if lt >= t else 0.0)
        write(img, (x + 435, 300), "p::before", mono(46), SKY, kk)
        write(img, (x + 435, 362), f"content: {s};", mono(40), GREEN, kk)
        bx = (x + 48, 415, x + 822, 790)
        f = flow("CSS gives style to a web page. It can change only one part.", 14, 26, 296, before=ic if lt >= t else None, ts=20)
        tile(img, bx, kk, 2.4, list(f.els))
        icons(img, on_tile(bx, 2.4), f, kk)
        if f.gen:
            fr(img, on_tile(bx, 2.4), f.gen[0], HOT, come(lt, t + 0.3), 5)
    say(img, lt, [(tp, "content: url( )", "an image or an icon before the text", GOLD_HI)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    title(img, "Every P Element", 1)
    ta, te, ts = at(n, "ទាំងអស់", dur), at(n, "បន្ថែម", dur), at(n, "Style ដូចគ្នាដែរ", dur)
    k, q = come(lt, 0.0, 0.4), come(lt, te, 0.6)
    b = html(img, k, SRC_ROWS + [[("<p>", SKY, q), (P2, WHITE, q), ("</p>", SKY, q)]], 40, A)
    ring(img, union(b[-1]), GOLD, come(lt, te + 0.3), 6, 4)
    f = para(before="HELLO! ", gc=RED)
    g = flow(P2, X0, f.bottom + 12, PW, before="HELLO! ", gc=RED)
    to = small(img, k, f, g.els if lt >= te + 0.5 else ())
    fr(img, to, f.gen[0], HOT, come(lt, ta), 2)
    fr(img, to, g.gen[0], HOT, come(lt, te + 0.6), 2)
    say(img, lt, [(ta, "All P Elements", "p::before", GOLD_HI), (te, "One More P Element", "<p>", SKY), (ts, "The Same Style", "one rule for every <p>", GREEN)])
    finish(img)


# ================================================================ 15-16 ::after
def s15(img, lt, dur):
    n = "15"
    tn, ti, tf, to_ = at(n, "Content ថ្មី", dur), at(n, "ខាងក្នុង", dur), at(n, "នៅពីក្រោយ", dur), at(n, "Content ដើម", dur)
    s_place(img, lt, dur, n, "::after", "after", " END!", tn, tn, to_)
    say(img, lt, [(tn, "Add New Content", "Content ថ្មី", GOLD_HI), (ti, "Inside the Element", "in the same <p>", SKY), (tf, "At the End", "after the original content", GREEN)])
    finish(img)


def s16(img, lt, dur):
    n = "16"
    title(img, "p::after", 1)
    tb, ta, te, ti = at(n, "Before បន្ថែម", dur), at(n, "After បន្ថែម", dur), at(n, "End", dur), at(n, "Icon", dur)
    ic = lt >= ti + 0.3
    f = para(before="HELLO! ", after=ICON if ic else " END!" if lt >= te + 0.5 else None, gc=RED)
    to = small(img, come(lt, 0.0, 0.4), f)
    fr(img, to, f.gen[0], HOT, come(lt, tb) * (1 - come(lt, ta, 0.3)), 2)
    if len(f.gen) > 1:
        fr(img, to, f.gen[1], HOT, come(lt, te + 0.6), 2)
    after = ("p::after", [("content", "url(icon.png)"), ("color", "red")]) if ic else AF
    typing(img, lt, dur, n, [BE, after], [("Before បន្ថែម", 0, "=s0", SKY, "::before", "in front", ), ("After បន្ថែម", 0, "s1", GOLD, "::after", "at the end"), ("End", 0, "p10 v10 p11 v11", GREEN, "New Text", 'content: " END!";'),
                                          ("Icon", 0, "=v10", GREEN, "Or an Icon", "content: url(icon.png);")], 44)
    finish(img)


# ================================================================ 17-22 ::selection
def drag(f, tip, start, col, on=True):
    """Selection from `start` to the mouse: (first, end, background, text colour)."""
    a, b = sorted((hit(f, start), hit(f, tip)))
    return (a, b) + tuple(col) if on and b > a else None


def s_drag(img, lt, dur, n, head, col, t0):
    """The mouse selects text on the wide page; col = the colours."""
    title(img, head, come(lt, 0.0, 0.4))
    f0 = para(XF, YF + 8)
    y = [l[1] + 13 for l in f0.lines]
    st = (XF + 0.5, y[0])
    tip = path(lt, (330, 140), (t0 - 0.8, st), (t0, (190, y[0])), (t0 + 0.8, (250, y[2])))
    f = para(XF, YF + 8, sel=drag(f0, tip, st, col, lt >= t0 - 0.05))
    to = wide(img, come(lt, 0.0, 0.4), f, "::selection")
    mouse(img, to, tip, come(lt, 0.2), size=4.6)


def s17(img, lt, dur):
    n = "17"
    ts, t0 = at(n, "Style", dur), at(n, "Select ", dur)
    s_drag(img, lt, dur, n, "5. ::selection", SEL if lt < t0 + 1.6 else (YELLOW, RED), t0)
    say(img, lt, [(0.5, "Pseudo-Element", "::selection", GOLD_HI), (t0, "Select or Highlight", "ពេលយើង Select អត្ថបទ", SKY)])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "::selection", 1)
    ty, tr = at(n, "ពណ៌លឿង", dur), at(n, "ពណ៌ក្រហម", dur)
    f0 = para()
    st, y = (X0 + 0.5, f0.lines[1][1] + 12), f0.lines[2][1] + 12
    tip = path(lt, (200, 160), (0.1, st), (0.9, (240, y)))
    any_ = lt >= ty + 0.5
    col = (YELLOW if any_ else SEL[0], RED if lt >= tr + 0.5 else BLACK if any_ else SEL[1])
    f = para(sel=drag(f0, tip, st, col, lt >= 0.85))
    to = small(img, come(lt, 0.0, 0.4), f)
    mouse(img, to, tip, come(lt, 0.0, 0.4))
    typing(img, lt, dur, n, [SE], [("Selection", 0, "s0", SKY, "Selector", "::selection"), ("Background", 0, "p00", GOLD, "Property", "background"), ("ពណ៌លឿង", 0, "v00", GREEN, "Yellow Background", "background: yellow;"),
                                   ("Color", 0, "p01", GOLD, "Property", "color"), ("ពណ៌ក្រហម", 0, "v01", GREEN, "Red Text", "color: red;")], 58)
    finish(img)


def s19(img, lt, dur):
    n = "19"
    t0, ty, tr = at(n, "Select", dur), at(n, "ពណ៌លឿង", dur), at(n, "ពណ៌ក្រហម", dur)
    s_drag(img, lt, dur, n, "The Result", (YELLOW, RED), t0)
    say(img, lt, [(t0, "Select the Text", "with the mouse", SKY), (ty, "Yellow Background", "background: yellow;", GOLD_HI), (tr, "Red Text", "color: red;", PINK)])
    finish(img)


def page_h2(k=1.0, sel=None, x=X0, y=Y0):
    """<h2> above the paragraph; k 0..1 opens its place."""
    h = flow(H2, x, y, PW, ts=24, wt=700, sel=sel)
    f = para(x, round(y + (h.bottom - y + 8) * float(k), 2))
    return h, f


def s20(img, lt, dur):
    n = "20"
    title(img, "One Specific Element", 1)
    te, th, ts = at(n, "ជាក់លាក់", dur), at(n, "អេច ពីរ", dur), at(n, "សិក្សាថិច", dur)
    k, q = come(lt, 0.0, 0.4), come(lt, th, 0.6)
    b = html(img, k, [[("<h2>", SKY, q), (H2, WHITE, q), ("</h2>", SKY, q)]] + SRC_ROWS, 40, A)
    ring(img, union(b[0]), GOLD, come(lt, th + 0.3), 6, 4)
    h, f = page_h2(q)
    to = small(img, k, f, h.els if q > 0.8 else ())
    fr(img, to, h.lines[0], HOT, come(lt, th + 0.7), 3)
    say(img, lt, [(te, "Only the Element We Choose", "Element ជាក់លាក់ណាមួយ", GOLD_HI), (th, "H2 Element", "<h2>", SKY), (ts, "Seksaa Tech Academy", "the text of the heading", GREEN)])
    finish(img)


def s21(img, lt, dur):
    n = "21"
    title(img, "h2::selection", 1)
    tg, tw_ = at(n, "ពណ៌បៃតង", dur), at(n, "ពណ៌ស។", dur)
    h0 = flow(H2, X0, Y0, PW, ts=24, wt=700)
    st = (X0 + 0.5, Y0 + 16)
    tip = path(lt, (200, 100), (0.1, st), (1.0, (h0.lines[0][2] + 14, Y0 + 18)))
    col = (CGREEN if lt >= tg + 0.5 else YELLOW, WHITE if lt >= tw_ + 0.5 else RED)       # ::selection is still there for the rest
    h, f = page_h2(sel=drag(h0, tip, st, col, lt >= 0.9))
    to = small(img, come(lt, 0.0, 0.4), f, h.els)
    mouse(img, to, tip, come(lt, 0.0, 0.4))
    typing(img, lt, dur, n, [SE, SH], [("អេច ពីរ", 0, "s1", SKY, "Selector", "h2::selection"), ("Background", 0, "p10", GOLD, "Property", "background"), ("ពណ៌បៃតង", 0, "v10", GREEN, "Green Background", "background: green;"),
                                       ("Color", 0, "p11", GOLD, "Property", "color"), ("ពណ៌ស។", 0, "v11", GREEN, "White Text", "color: white;")], 44)
    finish(img)


def s22(img, lt, dur):
    n = "22"
    title(img, "The Result", 1)
    t0, tg, tw_ = max(1.0, at(n, "Select", dur)), at(n, "ពណ៌បៃតង", dur), at(n, "ពណ៌ស", dur)
    h0 = flow(H2, XF, YF, PW, ts=24, wt=700)
    st = (XF + 0.5, YF + 16)
    tip = path(lt, (330, 110), (t0 - 0.9, st), (t0, (h0.lines[0][2] + XF + 8, YF + 18)))
    h, f = page_h2(sel=drag(h0, tip, st, (CGREEN, WHITE), lt >= t0 - 0.05), x=XF, y=YF)
    to = wide(img, come(lt, 0.0, 0.4), f, "h2::selection", h.els)
    mouse(img, to, tip, come(lt, 0.1), size=4.6)
    say(img, lt, [(t0, "Select the H2 Element", "with the mouse", SKY), (tg, "Green Background", "background: green;", GREEN), (tw_, "White Text", "color: white;", WHITE)])
    finish(img)


# ================================================================ 23-26 ::marker
UL, OL = ("HTML", "CSS"), ("Learn", "Practice")


def s23(img, lt, dur):
    n = "23"
    title(img, "6. ::marker", come(lt, 0.0, 0.4))
    t0, tb, tn, ti = at(n, "Marker", dur), at(n, "សញ្ញា", dur), at(n, "លេខ", dur), at(n, "Item", dur)
    k = come(lt, 0.0, 0.4)
    for i, (kind, s, items, t) in enumerate((("ul", "Bullets", UL + ("JavaScript",), tb), ("ol", "Numbers", OL + ("Build",), tn))):
        x, on = 80 + i * 890, lt >= t
        card(img, (x, 245, x + 870, 815), k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (x + 435, 300), f"<{kind}>  {s}", mono(46), SKY, k)
        bx = (x + 48, 350, x + 822, 790)
        els, marks, _ = listing(kind, items, 40, 14, RED if on else BLACK, 30, 30)
        tile(img, bx, k, 3.2, els)
        for m in marks:
            fr(img, on_tile(bx, 3.2), (m[0] - (0 if kind == "ul" else 7), m[1] + 3, m[2] + (2 if kind == "ul" else 8), m[3] - 6), HOT, come(lt, t + 0.1), 0)
    say(img, lt, [(t0, "Pseudo-Element", "::marker", GOLD_HI), (tb, "Bullets and Numbers", "in front of every item", SKY), (ti, "List Items", "<li>", GREEN)])
    finish(img)


def lists(ku=1, ko=1, mc=BLACK, ms=TS, s=0.0):
    """The paragraph with the two lists under it, scrolled by s. Returns elements, marker boxes, boxes of the lists."""
    f = para()
    a, ma, y1 = listing("ul", UL, X0, f.bottom + 10, mc, ms)
    b, mb, y2 = listing("ol", OL, X0, y1 + 10, mc, ms)
    els = list(f.els) + (a if ku else []) + (b if ko else [])
    mv = lambda r: (r[0], r[1] - s, r[2], r[3])
    return up(els, s), [mv(m) for m in ma + mb], [mv((X0 + 10, f.bottom + 10, 150, y1 - f.bottom - 10)), mv((X0 + 10, y1 + 10, 150, y2 - y1 - 10))], y2


END = lists()[3] + 8 - size_of(B, SC)[1]                      # how far the page scrolls to show both lists
END20 = lists(ms=20)[3] + 8 - size_of(B, SC)[1]


def s24(img, lt, dur):
    n = "24"
    title(img, "Two Lists", 1)
    ta, tu, to_ = at(n, "List ពីរ", dur), at(n, "យូ អិល", dur), at(n, "អូ អិល", dur)
    k, ku, ko = come(lt, 0.0, 0.4), come(lt, tu, 0.6), come(lt, to_, 0.6)
    rows = [el("p", "CSS gives style ...")]
    for tag, items, a in (("ul", UL, ku), ("ol", OL, ko)):
        rows += [[(f"<{tag}>", SKY, a)]] + [el("li", s, a, None, "  ") for s in items] + [[(f"</{tag}>", SKY, a)]]
    b = html(img, k, rows, 40, A)
    s = round(END * float(come(lt, tu, 0.8)), 1)
    els, _, bx, _ = lists(ku > 0.5, ko > 0.5, s=s)
    to = web(img, B, k, SC, els, PAGE)
    for q, col, t, r in ((b[1:5], GOLD, tu, bx[0]), (b[5:], SKY, to_, bx[1])):
        gone = come(lt, to_ - 0.1, 0.3) if t == tu else 0
        ring(img, union([z for row in q for z in row]), col, come(lt, t + 0.3) * (1 - gone), 4, 4)
        fr(img, to, r, HOT, come(lt, t + 0.8) * (1 - gone), 3)
    say(img, lt, [(ta, "Add Two Lists", "under the P Element", GOLD_HI), (tu, "Unordered List", "<ul> shows bullets", GOLD_HI), (to_, "Ordered List", "<ol> shows numbers", SKY)])
    finish(img)


def s25(img, lt, dur):
    n = "25"
    title(img, "li::marker", 1)
    tr, tz = at(n, "ពណ៌ក្រហម", dur), at(n, "20 Pixel", dur)
    p = float(come(lt, tz + 0.4, 0.6))
    els, marks, _, _ = lists(mc=RED if lt >= tr + 0.5 else BLACK, ms=16 + round(4 * p, 1), s=round(END + (END20 - END) * p, 1))
    to = web(img, B, come(lt, 0.0, 0.4), SC, els, PAGE)
    for m in marks:
        fr(img, to, (m[0], m[1] + 3, m[2], m[3] - 6), HOT, come(lt, tr + 0.5), 0)
    typing(img, lt, dur, n, [MA], [("អិល អៃ", 0, "s0", SKY, "Selector", "li::marker"), ("Color", 0, "p00", GOLD, "Property", "color"), ("ពណ៌ក្រហម", 0, "v00", GREEN, "Red Markers", "color: red;"),
                                   ("Font-Size", 0, "p01", GOLD, "Property", "font-size"), ("20 Pixel", 0, "v01", GREEN, "20 Pixels", "font-size: 20px;")], 58)
    finish(img)


def s26(img, lt, dur):
    n = "26"
    title(img, "The Result", 1)
    tm, tz, tn = at(n, "សញ្ញា", dur), at(n, "ទាំងពណ៌", dur), at(n, "សូមចំណាំ", dur)
    ts = [at(n, p, dur) for p in ("Color,", "Font", "Content")]
    k = come(lt, 0.0, 0.4)
    box = (80, 250, 1080, 805)
    a, ma, y = listing("ul", UL, 20, 10, RED, 20)
    b, mb, _ = listing("ol", OL, 20, y + 14, RED, 20)
    to = web(img, box, k, 3.3, a + b, PAGE)
    for m in ma + mb:
        fr(img, to, (m[0], m[1] + 3, m[2], m[3] - 6), HOT, come(lt, tm), 0)
    for j, (s, d, t) in enumerate((("color", "red, blue ...", ts[0]), ("font", "font-size, font-weight ...", ts[1]), ("content", "text or an icon", ts[2]))):
        yy, on = 250 + j * 190, lt >= t
        kk = max(0.4 * k, come(lt, t))
        card(img, (1140, yy, 1840, yy + 175), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (1190, yy + 62), s, mono(54), GOLD_HI, kk, "lm")
        txt(img, (1190, yy + 125), d, 36, WHITE, kk, "lm", "Medium")
    say(img, lt, [(tm, "Bullets and Numbers", "li::marker", GOLD_HI), (tz, "New Color and Size", "red, 20px", PINK), (tn, "Only Some Properties", "::marker ប្រើបានតែ Property មួយចំនួន", SKY)])
    finish(img)


# ================================================================ 27-28 summary, end
def s27(img, lt, dur):
    n = "27"
    title(img, "Lesson Summary", 1)
    ts = [at(n, p, dur) for p in ("First-Line", "First-Letter", "Before", "After", "Selection", "Marker")]
    six(img, lt, come(lt, 0.0, 0.4), ts, dur + 9)
    say(img, lt, [(ts[0], "First Line and First Letter", "::first-line   ::first-letter", GOLD_HI), (ts[2], "New Content", "::before   ::after", GREEN), (ts[4], "Selected Text", "::selection", SKY), (ts[5], "Bullets and Numbers", "::marker", PINK)])
    finish(img)


def s28(img, lt, dur):
    n = "28"
    tw_, tt, tb, te = at(n, "Website", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Pseudo-Elements", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        box = (700, 240, 1804, 800)
        w = size_of(box, 2.0)[0]
        f = site((0, 0), w)[1]
        y1, y2 = f.lines[1][1] + 12, f.lines[2][1] + 12
        tip = path(lt, (300, 205), (tw_ - 0.4, (28, y1)), (tw_ + 0.6, (150, y1)), (tw_ + 1.4, (190, y2)))
        to = web(img, box, k, 2.0, site(tip, w, (28, y1) if lt >= tw_ + 0.5 else None)[0], PAGE, "my-website.html")
        mouse(img, to, tip, k)
        pair(img, 330, 940, "Beautiful Website", "no extra HTML", 46, k * (1 - come(lt, tt - 0.3, 0.3)), GOLD_HI)
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
