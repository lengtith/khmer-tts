"""CSS Best Practices (CSS lesson 16, Seksaa Tech): motion style 1 `clean`, same look as lessons 11-15 (helpers reused). 16:9 only.
One function per script line, s00..s19; SCENES maps the scene names to them.
Screen text is English; only a few small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 12, 13)] + [str(D.parent / "lesson15" / "keyframes")]
import background_scenes as L4  # noqa: E402
import integration_scenes as L2  # noqa: E402
from keyframes_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, PURPLE, HOT, INKY, PAGE, E, C,  # noqa: E402,F401
                              background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, person, tag_pill,
                              end_card, web, fr, title, say, size_of, A, B, rule, mix)
from position_scenes import dim  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 0.8 for i in range(1, 19)}
HOLDS.update({"03": 1.2, "04": 1.4, "07": 1.0, "10": 1.2, "12": 1.2, "13": 1.2, "14": 1.6, "16": 1.4, "17": 1.2, "18": 1.4, "19": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
INK, GRAY, RED = (30, 38, 60), (120, 134, 160), (255, 0, 0)
TALL = (60, 215, 1040, 826)                                  # editor for long code
WIDE = (110, 270, 1810, 640)


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- code
_TOK = re.compile(r"(?P<note>/\*.*?\*/)|(?P<sel>[.#]?[a-z][\w-]*)(?=\s*\{)|(?P<prop>[a-z-]+)(?=:)|(?<=:)(?P<val>[^;}]+)|(?P<other>[{};:]|\s+|[^\s{};:]+)")


def tok(s, part="x"):
    """One line of CSS as coloured pieces."""
    col = dict(note=GRAY, sel=SKY, prop=GOLD, val=GREEN, other=SOFT)
    return [(part, m.group(), col[m.lastgroup]) for m in _TOK.finditer(s)]


def code(img, box, k, rows, size, a=None, name="style.css"):
    """Editor; rows of (part name, text, colour), a = {part: open}. Returns the box of each part."""
    a, out = a or {}, {}
    got = L2.ed(img, box, k, name, [[(s, c, float(a.get(n, 1))) for n, s, c in row] for row in rows], size)
    for row, bx in zip(rows, got):
        for (n, s, c), b in zip([q for q in row if q[1].strip()], bx):
            if c != SOFT:                                    # rings go around the words, not the brackets
                out[n] = union([out[n], b]) if n in out else b
    return out


def typing(img, lt, dur, n, rows, cues, size=54, box=A, name="style.css"):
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
            ring(img, union([b[p.strip("=")] for p in parts.split()]), col, come(lt, t + 0.3) * (1 - gone), 6, 4)
    say(img, lt, [(t, big, sm, col) for (_, _, col, big, sm), t in zip(cues, ts)])
    return b


def swap(img, box, k, lt, t, old, new, size0, size1, name="style.css"):
    """The code `old` goes out at t and `new` comes in its place. Returns the open amount of `new`."""
    out, inn = float(come(lt, t, 0.35)), float(come(lt, t + 0.35, 0.5))
    if inn <= 0:
        code(img, box, k, [tok(s, "o") for s in old], size0, {"o": 1 - out}, name)
    else:
        code(img, box, k, [tok(s, "n") for s in new], size1, {"n": inn}, name)
    return inn


MESSY = [".header{color:white;background:navy;padding:20px}.a1{", "color:red;font-size:30px;margin-top:10px;margin-right:", "10px;margin-bottom:10px;margin-left:10px}.box{color:",
         "red;background:blue;width:100px;height:100px}.a2{width:", "300px;color:green;padding:5px}.x{color:gray;margin:0}"]
CLEAN = ["/* Header Section */", ".header {", "  color: white;", "  background: navy;", "}", ".header-title {", "  font-size: 30px;", "}"]


# ---------------------------------------------------------------- signs
def sign(img, x, y, r, kind, k):
    """ok = green check, no = red cross, warn = yellow triangle, ask = question mark."""
    if k <= 0:
        return
    r = r * (0.6 + 0.4 * float(min(1, k)))
    w = max(3, int(r * 0.22))
    if kind == "warn":
        L4.shape(img, k, lambda d: (d.polygon([(x, y - r), (x + r * 1.08, y + r * 0.85), (x - r * 1.08, y + r * 0.85)], fill=GOLD + (255,)),
                                    d.line((x, y - r * 0.4, x, y + r * 0.25), fill=INK + (255,), width=w), d.ellipse((x - w * 0.6, y + r * 0.46, x + w * 0.6, y + r * 0.46 + w * 1.2), fill=INK + (255,))))
        return
    col = dict(ok=(34, 170, 94), no=(220, 60, 80), ask=(70, 110, 200))[kind]
    L4.shape(img, k, lambda d: d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,)))
    if kind == "ok":
        L4.shape(img, k, lambda d: d.line((x - r * 0.45, y + r * 0.02, x - r * 0.1, y + r * 0.38, x + r * 0.48, y - r * 0.34), fill=WHITE + (255,), width=w, joint="curve"))
    elif kind == "no":
        q = r * 0.38
        L4.shape(img, k, lambda d: (d.line((x - q, y - q, x + q, y + q), fill=WHITE + (255,), width=w), d.line((x - q, y + q, x + q, y - q), fill=WHITE + (255,), width=w)))
    else:
        txt(img, (x, y), "?", int(r * 1.3), WHITE, k)


# ---------------------------------------------------------------- small web site
SECT = ("Navbar", "Homepage", "About", "Skills", "Contact")
SCOL = (PURPLE, (255, 214, 140), (190, 226, 255), (200, 240, 210), (70, 84, 120))


def sections(w, h):
    """Boxes of the five sections (x, y, w, h)."""
    hs = [0.14, 0.27, 0.21, 0.22, 0.16]
    y, out = 0.0, []
    for q in hs:
        out.append((0, y * h, w, q * h)); y += q
    return out


def site(w, h, ts=20):
    out = []
    for i, (q, s) in enumerate(zip(sections(w, h), SECT)):
        out.append(E(*(round(v, 2) for v in q), SCOL[i], text=s, ts=ts, tc=WHITE if i in (0, 4) else INK, wt=700))
    return out


def polished(w, h):
    """A finished page: header, big title, three cards."""
    out = [E(0, 0, w, 40, PURPLE), E(14, 8, 130, 24, None, text="My Website", ts=17, tc=WHITE, wt=700)]
    out += [E(w - 210 + i * 68, 8, 62, 24, None, text=s, ts=13, tc=WHITE) for i, s in enumerate(("Home", "About", "Contact"))]
    out += [E(0, 40, w, 92, (255, 226, 168)), E(0, 52, w, 36, None, text="Learn CSS", ts=30, tc=INK, wt=700), E(0, 92, w, 24, None, text="Clean and easy", ts=16, tc=(90, 100, 130))]
    cw = (w - 56) / 3
    for i, (s, c) in enumerate((("HTML", (255, 190, 150)), ("CSS", (160, 205, 255)), ("JavaScript", (255, 232, 130)))):
        x = 14 + i * (cw + 14)
        out += [E(x, 148, cw, h - 164, WHITE, rad=(8,) * 4, bd=1.5, bdc=(205, 214, 232)), E(x + 10, 158, cw - 20, (h - 164) * 0.5, c, rad=(5,) * 4), E(x, 158 + (h - 164) * 0.56, cw, 26, None, text=s, ts=16, tc=INK, wt=700)]
    return out


# ================================================================ 00-01 the idea
def s00(img, lt, dur):
    """Messy code is on screen from frame 0; it becomes clean when the voice names the topic."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "មេរៀនទី ១៦ · Lesson 16", 44, GOLD, 1)
    txt(img, (S.W / 2, 190), "CSS Best Practices", 92, WHITE)
    txt(img, (S.W / 2, 286), "Clean code is easy to read and easy to change", 46, GOLD_HI)
    t = at(n, "ក្នុងមេរៀន", dur)
    done = lt > t + 0.5
    person(img, 300, 600, 118, 1, lt, mood="happy" if done or lt < 2.4 else "sad", wave=lt < 2.4)
    q = swap(img, (640, 370, 1820, 900), 1, lt, t, MESSY, CLEAN, 34, 40)
    sign(img, 1760, 830, 42, "warn", (1 - come(lt, t, 0.3)))
    sign(img, 1760, 830, 42, "ok", q)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "What are CSS Best Practices?", 1)
    k = come(lt, 0.0, 0.4)
    tm, th, tc, tg = at(n, "ប្រសិនបើ", dur), at(n, "ពិបាកអាន", dur), at(n, "ពិបាកកែប្រែ", dur), at(n, "ដូច្នេះ", dur)
    person(img, 1590, 430, 122, k, lt, mood="sad" if tm <= lt < tg + 0.3 else "happy")
    box = (60, 270, 1200, 800)
    if lt < tm - 0.4:
        code(img, box, k, [tok(s) for s in CLEAN], 44)
    else:
        if lt < tg - 0.3:
            swap(img, box, 1, lt, tm - 0.4, CLEAN, MESSY, 44, 34)
        else:
            swap(img, box, 1, lt, tg, MESSY, CLEAN, 34, 44)
        for i, (x, y, t) in enumerate(((1290, 380, tm + 0.6), (1290, 540, th), (1290, 700, tc))):
            sign(img, x, y, 46, "warn", come(lt, t) * (1 - come(lt, tg - 0.1, 0.3)))
            sign(img, x, y, 46, "ok", come(lt, tg + 0.7 + 0.35 * i))
    say(img, lt, [(0.4, "Good Ways to Write CSS", "វិធីល្អៗក្នុងការសរសេរ CSS", GOLD_HI), (tm, "Messy Code", "no spaces, no order", PINK), (th, "Hard to Read", "ពិបាកអាន", PINK), (tc, "Hard to Change", "ពិបាកកែប្រែ", PINK), (tg, "Good Quality Code", "clean and organized", GREEN)])
    finish(img)


# ================================================================ 02-04 clean and organized
BOX = [("color", "red"), ("background", "blue"), ("width", "100px"), ("height", "100px")]
ONE = ".box{color:red;background:blue;width:100px;height:100px}"


def gaps(b, which):
    """Boxes of the empty places in a rule: "space" after each colon, "indent" before each property."""
    out = []
    for j, (p, v) in enumerate(BOX):
        x0, y0, x1, y1 = b[f"p0{j}"]
        cw = (x1 - x0) / len(p)
        out.append((x0 - 2 * cw, y0, x0 - 2, y1) if which == "indent" else (b[f"v0{j}"][0] - cw, y0, b[f"v0{j}"][0], y1))
    return out


def paint(img, boxes, col, k):
    L4.shape(img, k, lambda d: [d.rounded_rectangle((a, y0 + 3, c, y1 - 3), 6, fill=tuple(col) + (150,), outline=tuple(col) + (255,), width=3) for a, y0, c, y1 in boxes])


def s02(img, lt, dur):
    n = "02"
    title(img, "1. Clean and Organized CSS", 1)
    k = come(lt, 0.0, 0.4)
    t0, t3 = at(n, "ឱ្យស្អាត", dur), at(n, "អ្នកដទៃ", dur)
    ts = [t0, t0 + (t3 - t0) / 3, t0 + 2 * (t3 - t0) / 3]
    b = code(img, A, k, rule(".box", BOX), 58)
    on = [come(lt, t) * (1 - come(lt, e - 0.1, 0.3)) for t, e in zip(ts, ts[1:] + [t3])]
    L4.shape(img, on[0], lambda d: [d.line((b[f"p0{j}"][0], b[f"p0{j}"][3] + 5, b[f"v0{j}"][2] + 34, b[f"p0{j}"][3] + 5), fill=GREEN + (255,), width=5) for j in range(4)])
    paint(img, gaps(b, "space"), GOLD, on[1])
    paint(img, gaps(b, "indent"), SKY, on[2])
    for i, (s, sm, c) in enumerate((("Line Breaks", "one property on one line", GREEN), ("Spaces", "after the colon", GOLD_HI), ("Indentation", "2 spaces before a property", SKY))):
        y, kk = 270 + i * 180, max(0.4 * k, come(lt, ts[i]))
        lit = ts[i] <= lt < (ts + [t3])[i + 1]
        card(img, (1100, y, 1860, y + 165), kk, c if lit else WHITE, glow=1.0 if lit else 0.0)
        txt(img, (1150, y + 58), s, 52, c, kk, "lm")
        txt(img, (1150, y + 116), sm, 36, WHITE, kk, "lm", "Medium")
        sign(img, 1790, y + 82, 36, "ok", come(lt, ts[i] + 0.3))
    say(img, lt, [(0.4, "Clean and Organized", "ស្អាត និងមានរបៀបរៀបរយ", GOLD_HI), (t3, "Easy for You and Others", "to read and understand", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Messy CSS", 1)
    k = come(lt, 0.0, 0.4)
    t1, t2, t3 = at(n, "បន្ទាត់តែមួយ", dur), at(n, "រញ៉េរញ៉ៃ", dur), at(n, "ពិបាកអាន", dur)
    b = code(img, WIDE, k, [tok(ONE)], 46)
    x0, y0, x1, y1 = b["x"]
    ring(img, (x0, y0, x1 + (x1 - x0) / (len(ONE) - 1), y1), PINK, come(lt, t1), 12, 6)      # with the last bracket
    sign(img, 960, 735, 58, "no", come(lt, t2))
    say(img, lt, [(0.4, "Every Property", "of the .box", SKY), (t1, "All on One Line", "នៅលើបន្ទាត់តែមួយ", PINK), (t2, "Messy", "no spaces, no line breaks", PINK), (t3, "Hard to Read", "ពិបាកអាន", PINK)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "Organized CSS", 1)
    k = come(lt, 0.0, 0.4)
    t1, tc, tl, ti, te = at(n, "បន្ទាត់មួយ", dur), at(n, "ដកឃ្លា", dur), at(n, "ចុះបន្ទាត់", dur), at(n, "Indentation", dur), at(n, "ធ្វើបែបនេះ", dur)
    code(img, (110, 215, 1810, 375), k, [tok(ONE)], 44)
    sign(img, 1755, 335, 26, "no", k)
    a = {"s0": come(lt, 0.3)}
    for j in range(4):
        a[f"p0{j}"] = a[f"v0{j}"] = come(lt, 0.5 + (t1 + 0.6 - 0.5) * j / 3)
    b = code(img, (460, 395, 1460, 826), k, rule(".box", BOX), 48, a)
    paint(img, gaps(b, "space"), GOLD, come(lt, tc) * (1 - come(lt, tl - 0.1, 0.3)))
    L4.shape(img, come(lt, tl) * (1 - come(lt, ti - 0.1, 0.3)), lambda d: [d.line((b[f"p0{j}"][0], b[f"p0{j}"][3] + 2, b[f"v0{j}"][2] + 28, b[f"p0{j}"][3] + 2), fill=GREEN + (255,), width=5) for j in range(4)])
    paint(img, gaps(b, "indent"), SKY, come(lt, ti) * (1 - come(lt, te - 0.1, 0.3)))
    sign(img, 1385, 750, 44, "ok", come(lt, te))
    say(img, lt, [(0.4, "One Property, One Line", "Property មួយ នៅលើបន្ទាត់មួយ", GOLD_HI), (tc, "Space After the Colon", "color: red;", GOLD_HI), (tl, "Line Break", "after every property", GREEN), (ti, "Indentation", "2 spaces before a property", SKY), (te, "Clean and Easy to Read", "ងាយស្រួលអាន", GREEN)])
    finish(img)


# ================================================================ 05-07 names
def attr(tag, key, name, text="", part="c", close=True):
    out = [("t", f"<{tag}", SKY), ("t", f" {key}=", GOLD), (part, f'"{name}"', GREEN), ("t", ">", SKY)]
    return out + ([("t", text, WHITE)] if text else []) + ([("t", f"</{tag}>", SKY)] if close else [])


def names_page(w, h, tc=INK):
    return [E(0, 0, w, h * 0.3, (255, 226, 168)), E(0, 0, w, h * 0.3, None, text="My Website", ts=30, tc=tc, wt=700),
            E(0, h * 0.3, w, h * 0.18, PURPLE, text="Home     About     Contact", ts=17, tc=WHITE), E(w * 0.32, h * 0.64, w * 0.36, h * 0.18, (34, 150, 94), rad=(10,) * 4, text="Send", ts=22, tc=WHITE, wt=700)]


def s05(img, lt, dur):
    n = "05"
    title(img, "2. Naming Conventions", 1)
    k = come(lt, 0.0, 0.4)
    rows = [attr("header", "class", "header", part="c0", close=False), [("t", "  ", SKY)] + attr("h1", "class", "header-title", part="c1", close=False), [("t", "    My Website", WHITE)], [("t", "  </h1>", SKY)], [("t", "</header>", SKY)],
            attr("nav", "id", "navbar", part="i0", close=False), [("t", "  ...", WHITE)], [("t", "</nav>", SKY)], attr("button", "class", "send-button", part="c2", close=False), [("t", "  Send", WHITE)], [("t", "</button>", SKY)]]
    b = code(img, TALL, k, rows, 38, name="index.html")
    tc, ti, tm, tg = at(n, "Class", dur), at(n, "ID", dur), at(n, "មានអត្ថន័យ", dur), at(n, "ឈ្មោះល្អ", dur)
    for q, t, e in (("c0", tc, ti), ("c1", tc, ti), ("c2", tc, ti), ("i0", ti, tm)):
        ring(img, b[q], GOLD if q[0] == "c" else PINK, come(lt, t) * (1 - come(lt, e - 0.1, 0.3)), 4, 4)
    w, h = size_of(B, 1.6)
    to = web(img, B, k, 1.6, names_page(w, h), PAGE)
    step = max(0.5, (at(n, "តួនាទី", dur) - tg) / 3)
    for j, (q, e) in enumerate((("c1", (w * 0.3, h * 0.05, w * 0.4, h * 0.2)), ("i0", (6, h * 0.31, w - 12, h * 0.16)), ("c2", (w * 0.32, h * 0.64, w * 0.36, h * 0.18)))):
        t = tg + j * step
        kk = come(lt, t) * (1 - (come(lt, t + step - 0.1, 0.25) if j < 2 else 0))
        ring(img, b[q], GREEN, kk, 4, 4)
        fr(img, to, e, HOT, kk, 3)
    say(img, lt, [(0.4, "Naming Conventions", "how to choose names", GOLD_HI), (tc, "Class", 'class="..."', GOLD_HI), (ti, "ID", 'id="..."', PINK), (tm, "Clear Meaning", "មានអត្ថន័យច្បាស់លាស់", GREEN), (tg, "A Good Name Tells the Job", "of every element", GREEN)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Bad Names", 1)
    k = come(lt, 0.0, 0.4)
    t1, t2, tq, td = at(n, "អេ មួយ", dur), at(n, "អេ ពីរ", dur), at(n, "មិនដឹងទេ", dur), at(n, "ដូច្នេះ", dur)
    rows = rule(".a1", [("color", "red")], 0) + rule(".a2", [("color", "blue")], 1)
    b = code(img, A, k, rows, 60, {"s0": come(lt, t1), "p00": come(lt, t1), "v00": come(lt, t1), "s1": come(lt, t2), "p10": come(lt, t2), "v10": come(lt, t2)})
    for i, (s, t) in enumerate(((".a1", t1), (".a2", t2))):
        y, kk = 270 + i * 272, max(0.3 * k, come(lt, t))
        card(img, (1100, y, 1860, y + 258), kk, PINK if lt >= td else WHITE, glow=1.0 if lt >= td else 0.0)
        write(img, (1300, y + 129), s, mono(96), SKY, kk)
        sign(img, 1530, y + 129, 58, "ask", come(lt, tq + 0.25 * i))
        sign(img, 1730, y + 129, 58, "no", come(lt, td + 0.25 * i))
    say(img, lt, [(t1, "Class  .a1", "a short name", SKY), (t2, "Class  .a2", "another short name", SKY), (tq, "What is It For?", "យើងមិនដឹងទេ", GOLD_HI), (td, "Not a Good Name", "it has no meaning", PINK)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "Good Names", 1)
    k = come(lt, 0.0, 0.4)
    th, tt, tm, tk, td = at(n, "Header", dur), at(n, "Title", dur), at(n, "ចំណងជើង", dur), at(n, "ពេលឃើញ", dur), at(n, "ដូច្នេះ", dur)
    card(img, (60, 245, 400, 395), k * 0.75, PINK)
    write(img, (185, 320), ".a1", mono(60), SKY, k * 0.75)
    sign(img, 335, 320, 34, "no", k)
    g = come(lt, 0.5)
    card(img, (420, 245, 1040, 395), max(0.3 * k, g), GREEN, glow=float(g))
    f = mono(54)
    x = 450
    write(img, (x, 320), ".header", f, GREEN, g, "lm")
    write(img, (x + f.getlength(".header"), 320), "-title", f, GREEN, g, "lm")
    sign(img, 978, 320, 34, "ok", come(lt, 1.0))
    code(img, (60, 415, 1040, 815), k, rule(".header-title", [("color", "red")]), 60, {"s0": come(lt, th - 0.4), "p00": come(lt, tm), "v00": come(lt, tm)})
    w, h = size_of((1100, 245, 1860, 815), 1.6)
    q = float(come(lt, tm + 0.4, 0.4))
    to = web(img, (1100, 245, 1860, 815), k, 1.6, names_page(w, h, mix(INK, RED, q)), PAGE)
    fr(img, to, (2, 2, w - 4, h * 0.3 - 4), HOT, come(lt, th) * (1 - come(lt, tt, 0.25)), -2)
    fr(img, to, (w * 0.27, h * 0.05, w * 0.46, h * 0.2), HOT, come(lt, tt) * (1 - come(lt, td, 0.3)), 0)
    say(img, lt, [(0.4, "Names with a Clear Meaning", "មានអត្ថន័យច្បាស់លាស់", GOLD_HI), (th, "Header", "the top of the page", SKY), (tt, "Header + Title", ".header-title", GREEN), (tm, "The Title in the Header", "ចំណងជើងនៅក្នុង Header", GOLD_HI), (tk, "Clear at Once", "we know what it is for", GREEN), (td, "Choose a Clear Class Name", "it tells the job of the element", GOLD_HI)])
    finish(img)


# ================================================================ 08-10 mistakes
def s08(img, lt, dur):
    n = "08"
    title(img, "3. Avoiding Common Mistakes", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, "Property", dur), at(n, "Value", dur), at(n, "ត្រឹមត្រូវ", dur)]
    tb = at(n, "អ្នកដែល", dur)
    items = (("Wrong Property", "colr", "red", 0, "color"), ("Wrong Value", "color", "rad", 1, "red"), ("Missing Unit", "width", "100", 1, "100px"))
    for i, ((s, p, v, bad, good), t) in enumerate(zip(items, ts)):
        x, on = 75 + i * 595, lt >= t
        kk = come(lt, 0.5 + 0.8 * i)
        card(img, (x, 255, x + 580, 805), kk, PINK if on else WHITE, glow=1.0 if on else 0.0)
        sign(img, x + 290, 350, 56, "warn", kk)
        txt(img, (x + 290, 465), s, 50, GOLD_HI, kk)
        f = mono(50)
        x0 = x + 290 - f.getlength(f"{p}: {v};") / 2
        xv = x0 + f.getlength(f"{p}: ")
        write(img, (x0, 580), p, f, PINK if bad == 0 else GOLD, kk, "lm")
        write(img, (x0 + f.getlength(p), 580), ":", f, SOFT, kk, "lm")
        write(img, (xv, 580), v, f, PINK if bad else GREEN, kk, "lm")
        write(img, (xv + f.getlength(v), 580), ";", f, SOFT, kk, "lm")
        a, z = (x0, x0 + f.getlength(p)) if bad == 0 else (xv, xv + f.getlength(v))
        L4.shape(img, come(lt, t + 0.2), lambda d: d.line((a, 618, z, 618), fill=PINK + (255,), width=6))
        g = come(lt, t + 0.6)
        sign(img, x + 175, 715, 26, "ok", g)
        write(img, (x + 225, 715), good, mono(48), GREEN, g, "lm")
    say(img, lt, [(0.4, "Common Mistakes", "កំហុសដែលជួបញឹកញាប់", PINK), (tb, "Learning CSS?", "check these first", SKY), (ts[0], "Check the Property", "the name must be correct", GOLD_HI), (ts[1], "Check the Value", "the value must be correct", GREEN)])
    finish(img)


CARD_H = 0.5


def card_page(w, h, cw):
    """The .card on the page; cw = its width in CSS px."""
    return [E(20, h * 0.24, round(cw, 2), round(h * CARD_H, 2), (160, 205, 255), rad=(8,) * 4, bd=2, bdc=(70, 120, 200), text="Card", ts=24, tc=INK, wt=700)]


def s09(img, lt, dur):
    n = "09"
    title(img, "Missing Unit", 1)
    k = come(lt, 0.0, 0.4)
    tu, ts, te = at(n, "Unit", dur), [at(n, p, dur) for p in ("Pixel", "Percent", "REM")], at(n, "ឧទាហរណ៍", dur)
    t1, tn, tw, tb = at(n, "មួយរយ", dur), at(n, "ដោយមិនដាក់", dur), at(n, "នឹងមិនដំណើរការ", dur), at(n, "ព្រោះ", dur)
    if lt < te:
        for i, ((u, s, sm), t) in enumerate(zip((("px", "Pixel", "width: 100px;"), ("%", "Percent", "width: 100%;"), ("rem", "REM", "width: 10rem;")), ts)):
            x, on = 75 + i * 595, lt >= t
            kk = max(0.4 * k, come(lt, t))
            card(img, (x, 275, x + 580, 790), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
            write(img, (x + 290, 420), u, mono(140), GREEN, kk)
            txt(img, (x + 290, 590), s, 60, GOLD_HI, kk)
            write(img, (x + 290, 700), sm, mono(42), SOFT, kk)
    else:
        kk = come(lt, te, 0.4)
        b = code(img, A, kk, rule(".card", [("width", "100")]), 66)
        ring(img, b["v00"], PINK, come(lt, t1), 8, 5)
        w, h = size_of(B, 2.2)
        web(img, B, kk, 2.2, card_page(w, h, w - 40), PAGE)
        sign(img, 1795, 757, 34, "no", come(lt, tw))
        sign(img, 960, 700, 46, "warn", come(lt, tn))
    say(img, lt, [(0.4, "Common Mistake", "we forget the unit", PINK), (tu, "Unit", "ឯកតា", GOLD_HI), (te, "Example", ".card", SKY), (tn, "Missing Unit", "width: 100;", PINK), (tw, "The Width Does Not Work", "the card stays full width", PINK), (tb, "CSS Does Not Know the Unit", "px, % or rem?", GOLD_HI)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "Correct Unit", 1)
    k = come(lt, 0.0, 0.4)
    t1, tc, tp, tv = at(n, "មួយរយ", dur), at(n, "Card", dur), at(n, "ឈ្មោះ Property", dur), at(n, "តម្លៃ", dur)
    rows = [[("s0", ".card", SKY), ("s0", " {", SOFT)], [("p", "  width", GOLD), ("p", ":", SOFT), ("v", " 100", GREEN), ("u", "px", GREEN), ("u", ";", SOFT)], [("s0", "}", SOFT)]]
    b = code(img, A, k, rows, 66, {"u": come(lt, t1)})
    ring(img, b["u"], GREEN, come(lt, t1 + 0.2) * (1 - come(lt, tp - 0.1, 0.3)), 8, 5)
    ring(img, b["p"], GOLD, come(lt, tp) * (1 - come(lt, tv - 0.1, 0.3)), 8, 5)
    ring(img, union([b["v"], b["u"]]), GREEN, come(lt, tv), 8, 5)
    w, h = size_of(B, 2.2)
    cw = (w - 40) + (100 - (w - 40)) * float(come(lt, t1 + 0.4, 0.8))
    to = web(img, B, k, 2.2, card_page(w, h, cw), PAGE)
    dim(img, to(20, h * 0.83), to(120, h * 0.83), come(lt, tc), "100px", 1, 40)
    sign(img, 1795, 757, 34, "ok", come(lt, tc))
    say(img, lt, [(0.4, "Add the Unit", "ដាក់ Unit ឱ្យបានត្រឹមត្រូវ", GOLD_HI), (t1, "100px", "width: 100px;", GREEN), (tc, "The Card is 100px Wide", "now the width works", GREEN), (tp, "Check the Property Name", "width", GOLD_HI), (tv, "Check the Value", "100px", GREEN)])
    finish(img)


# ================================================================ 11-14 shorthand
SIDES = ("top", "right", "bottom", "left")
LONG = rule(".box", [(f"margin-{s}", "10px") for s in SIDES])
SHORT = rule(".box", [("margin", "10px")])
SAND = (255, 206, 140)


def margins(img, k, m, ks=(1, 1, 1, 1), sc=7.0, box=B, bw=50, bh=24):
    """.box with its margin m = (top, right, bottom, left) in CSS px; ks = how much each side is lit."""
    w, h = size_of(box, sc)
    x, y = (w - bw - m[1] - m[3]) / 2 + m[3], (h - bh - m[0] - m[2]) / 2 + m[0]
    parts = ((x - m[3], y - m[0], bw + m[1] + m[3], m[0]), (x + bw, y, m[1], bh), (x - m[3], y + bh, bw + m[1] + m[3], m[2]), (x - m[3], y, m[3], bh))
    els = [E(*(round(v, 2) for v in p), tuple(int(v) for v in mix((236, 240, 248), SAND, float(q)))) for p, q in zip(parts, ks)]
    to = web(img, box, k, sc, els + [E(round(x, 2), round(y, 2), bw, bh, PURPLE, text=".box", ts=8, tc=WHITE, wt=700)], PAGE)
    (x0, y0), (x1, y1) = to(x - m[3], y - m[0]), to(x + bw + m[1], y + bh + m[2])
    cx, cy = (to(x, y)[0] + to(x + bw, y)[0]) / 2, (to(x, y)[1] + to(x, y + bh)[1]) / 2
    for v, q, xy, an in zip(m, ks, ((cx, y0 - 26), (x1 + 12, cy), (cx, y1 + 26), (x0 - 12, cy)), ("mm", "lm", "mm", "rm")):
        write(img, xy, f"{v}px", mono(34), INKY, k * q, an)


def s11(img, lt, dur):
    n = "11"
    title(img, "CSS Shorthand", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tc, te = at(n, "Shorthand", dur), at(n, "ទម្រង់ខ្លី", dur), at(n, "ខ្លីជាងមុន", dur), at(n, "ងាយស្រួលកែប្រែ", dur)
    b = code(img, (60, 270, 890, 740), k, LONG, 46)
    code(img, (1030, 270, 1860, 740), max(0.35 * k, come(lt, ts)), SHORT, 60, {p: come(lt, ts + 0.5) for p in ("s0", "p00", "v00")})
    ring(img, union([b[f"{q}0{j}"] for q in "pv" for j in range(4)]), PINK, come(lt, 0.8) * (1 - come(lt, ts, 0.3)), 10, 5)
    C.H.arrow(img, (902, 505), (1018, 505), come(lt, ts + 0.2), GOLD, 12)
    txt(img, (475, 790), "Longhand: 6 lines", 42, SOFT, k)
    txt(img, (1445, 790), "Shorthand: 3 lines", 42, GREEN, come(lt, tf))
    say(img, lt, [(0.4, "One More Good Habit", "ចំណុចមួយទៀត", SKY), (ts, "Shorthand", "a short way to write CSS", GOLD_HI), (tc, "Shorter Code", "Code ខ្លីជាងមុន", GREEN), (te, "Easy to Change", "one value in one place", GREEN)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "Longhand Margin", 1)
    ts = [at(n, f"Margin {s}", dur) for s in ("Top", "Right", "Bottom", "Left")]
    t1, tk, tm = at(n, "ដប់", dur), at(n, "មិនខុសទេ", dur), at(n, "ច្រើនបន្ទាត់", dur)
    lit = [max(come(lt, t), come(lt, t1) * (1 - come(lt, ts[0] - 0.5, 0.3))) for t in ts]
    margins(img, come(lt, 0.0, 0.4), (10,) * 4, lit)
    cues = [("ដប់", "", GOLD_HI, "10px on All 4 Sides", "ស្មើគ្នាទាំងបួនទិស")] + [(f"Margin {s}", f"p0{j} v0{j}", GOLD, f"Margin {s}", f"margin-{s.lower()}: 10px;") for j, s in enumerate(("Top", "Right", "Bottom", "Left"))]
    cues += [("មិនខុសទេ", "", GREEN, "This is Correct", "it works"), ("ច្រើនបន្ទាត់", " ".join(f"=p0{j} =v0{j}" for j in range(4)), PINK, "But Many Lines", "4 lines for one margin")]
    typing(img, lt, dur, n, LONG, cues, 52)
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "Shorthand Margin", 1)
    ts, ta, te = at(n, "សរសេរតែ", dur), at(n, "ទាំងបួនទិស", dur), at(n, "Code របស់", dur)
    k = come(lt, 0.0, 0.4)
    out = float(come(lt, ts - 0.4, 0.35))
    if out < 0.99:
        code(img, A, k, LONG, 52, {f"{q}0{j}": 1 - out for q in "pv" for j in range(4)})
    else:
        b = code(img, A, 1, SHORT, 66, {p: come(lt, ts) for p in ("p00", "v00")})
        ring(img, union([b["p00"], b["v00"]]), GREEN, come(lt, ts + 0.3), 8, 5)
    margins(img, k, (10,) * 4, [max(0.25, float(come(lt, ta + 0.2 * j))) if lt >= ts else 1 for j in range(4)])
    say(img, lt, [(0.4, "Use the Shorthand", "margin", GOLD_HI), (ts, "Only One Line", "margin: 10px;", GREEN), (ta, "10px on All 4 Sides", "ទាំងបួនទិស", GOLD_HI), (te, "Shorter and Easy to Change", "the same result", GREEN)])
    finish(img)


VALS = (("10px", (10, 10, 10, 10), "1 value: all 4 sides"), ("10px 20px", (10, 20, 10, 20), "2 values: top + bottom, left + right"),
        ("10px 20px 30px", (10, 20, 30, 20), "3 values: top, left + right, bottom"), ("10px 20px 30px 40px", (10, 20, 30, 40), "4 values: top, right, bottom, left"))


def s14(img, lt, dur):
    n = "14"
    title(img, "Margin Shorthand: 1 to 4 Values", 1)
    k = come(lt, 0.0, 0.4)
    t1, t4 = at(n, "ពីមួយ", dur), at(n, "បើយើង", dur)
    tp = [at(n, p, dur) for p in ("លើ។", "ស្ដាំ។", "ក្រោម។", "និងឆ្វេង")]
    tb = at(n, "ដូចដែល", dur)
    ts = [t1 + (t4 - t1) * j / 3 for j in range(4)]
    j = sum(lt >= t for t in ts[1:])
    rows = []
    for i, (v, *_) in enumerate(VALS):
        rows.append([(f"p{i}", "margin", GOLD), (f"p{i}", ":", SOFT)] + [(f"v{i}{q}", " " + s, GREEN) for q, s in enumerate(v.split())] + [(f"v{i}0", ";", SOFT)])
    b = code(img, A, k, rows, 50, {f"{a}{i}{c}": max(0.35, float(come(lt, ts[i]))) for i in range(4) for a, c in [("p", "")] + [("v", str(q)) for q in range(4)]})
    if lt < tp[0]:
        ring(img, union([b[f"p{j}"]] + [b[f"v{j}{q}"] for q in range(j + 1)]), GOLD, come(lt, ts[j]), 8, 5)
        ks = [1] * 4
    else:
        ks = [max(0.2, float(come(lt, t))) for t in tp]
        for q in range(4):
            end = come(lt, tp[q + 1] - 0.1, 0.25) if q < 3 else come(lt, tb, 0.3)
            ring(img, b[f"v3{q}"], GREEN, come(lt, tp[q]) * (1 - end), 6, 5)
    margins(img, k, VALS[j][1], ks, 5.0)
    small = [s.split(": ") for *_, s in VALS]
    say(img, lt, [(ts[i], small[i][0][0].upper() + small[i][0][1:], small[i][1], GOLD_HI) for i in range(4)] + [(t, f"{q + 1}. {s}", v, GREEN) for q, (t, s, v) in enumerate(zip(tp, ("Top", "Right", "Bottom", "Left"), ("10px", "20px", "30px", "40px")))] + [(tb, "Like in the Box Model Lesson", "top, right, bottom, left", SKY)])
    finish(img)


# ================================================================ 15-17 large files
def _big():
    out = []
    for i in range(24):
        s = ("header", "nav-link", "box", "title", "card", "image", "button", "list")[i % 8]
        out += [f".{s} {{", f"  color: {('red', 'navy', 'gray')[i % 3]};", f"  padding: {5 + i % 4 * 5}px;", "}"]
    return out


BIG = _big()


def s15(img, lt, dur):
    n = "15"
    title(img, "4. Structuring Large CSS Files", 1)
    k = come(lt, 0.0, 0.4)
    tp, tb, th, tf, tc = at(n, "នៅពេល Project", dur), at(n, "CSS Code", dur), at(n, "ប្រសិនបើ", dur), at(n, "ពិបាកស្វែងរក", dur), at(n, "ពិបាកកែប្រែ", dur)
    p = min(1.0, max(0.0, (lt - tp) / max(0.5, th - tp)))
    p = p * p * (3 - 2 * p)
    count = int(120 + 1080 * p)
    first = int(60 * p) + int(max(0.0, lt - tf) * 7) % 25 * (lt >= tf)
    rows = [[("n", f"{count - 120 + i + 1:>4}  ", GRAY)] + tok(BIG[(first + i) % len(BIG)]) for i in range(11)]
    code(img, TALL, k, rows, 38)
    card(img, (1100, 235, 1860, 440), k, PINK if lt >= th else GOLD, glow=1.0 if lt >= tb else 0.0)
    write(img, (1480, 310), f"{count:,} lines", mono(72), PINK if lt >= th else GOLD_HI, k)
    write(img, (1480, 392), "style.css", mono(38), SOFT, k)
    person(img, 1480, 580, 82, k, lt, mood="sad" if lt >= th else "happy")
    for x, t in ((1260, tf), (1700, tf + 0.3)):
        sign(img, x, 580, 46, "ask", come(lt, t))
    say(img, lt, [(0.4, "Large CSS Files", "how to organize them", GOLD_HI), (tp, "A Bigger Project", "Project កាន់តែធំ", SKY), (tb, "More CSS Code", "CSS Code កាន់តែច្រើន", GOLD_HI), (th, "Not Organized", "every rule in one long list", PINK), (tf, "Hard to Find Code", "ពិបាកស្វែងរក", PINK), (tc, "Hard to Change", "ពិបាកកែប្រែ", PINK)])
    finish(img)


def s16(img, lt, dur):
    n = "16"
    title(img, "CSS Sections", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, s, dur) for s in SECT]
    tc, tw = at(n, "Comment", dur), at(n, "ធ្វើបែបនេះ", dur)
    rows, a = [], {}
    for i, s in enumerate(SECT):
        rows += [[(f"c{i}", f"/* {s} Section */", GRAY)], [(f"r{i}", f".{s.lower()}", SKY), (f"r{i}", " { ... }", SOFT)]]
        a[f"c{i}"] = a[f"r{i}"] = max(0.0, float(come(lt, ts[i])))
    b = code(img, TALL, k, rows, 42, a)
    w, h = size_of((1100, 215, 1860, 826), 1.6)
    to = web(img, (1100, 215, 1860, 826), k, 1.6, site(w, h, 24), PAGE)
    q = sections(w, h)
    step = (dur - PAD - HOLDS[n] - tw) / 5
    for i in range(5):
        e = ts[i + 1] if i < 4 else tc
        one = come(lt, ts[i]) * (1 - come(lt, e - 0.1, 0.25))
        t2 = tw + i * step
        two = come(lt, t2) * (1 - (come(lt, t2 + step - 0.1, 0.25) if i < 4 else 0))
        kk = max(one, two)
        ring(img, union([b[f"c{i}"], b[f"r{i}"]]), GOLD, kk, 3, 4)
        ring(img, b[f"c{i}"], GREEN, come(lt, tc + 0.12 * i) * (1 - come(lt, tw - 0.1, 0.3)), 2, 4)
        fr(img, to, (q[i][0] + 3, q[i][1] + 3, q[i][2] - 6, q[i][3] - 6), HOT, kk, 0)
    say(img, lt, [(0.4, "Divide the Code into Sections", "បែងចែកជា Section", GOLD_HI)] + [(t, f"{s} Section", f".{s.lower()}", SKY) for s, t in zip(SECT, ts)] + [(tc, "Use a Comment", "/* name of the section */", GREEN), (tw, "Code and Page Match", "which code is for which part", GOLD_HI)])
    finish(img)


def s17(img, lt, dur):
    n = "17"
    title(img, "Benefits of CSS Sections", 1)
    k = come(lt, 0.0, 0.4)
    items = (("Easy to Find Code", "go to the section", "ស្វែងរក"), ("Easy to Maintain", "change only one section", "ងាយស្រួលកែប្រែ"), ("Clear Structure", "every section has a name", "រចនាសម្ព័ន្ធ"), ("Better Teamwork", "others understand your code", "ជាក្រុម"))
    ts = [at(n, q[2], dur) for q in items]
    for i, ((s, sm, _), t) in enumerate(zip(items, ts)):
        x, y = 75 + (i % 2) * 895, 245 + (i // 2) * 290
        on = lt >= t and (i == 3 or lt < ts[i + 1])
        kk = max(0.4 * k, come(lt, t))
        card(img, (x, y, x + 875, y + 275), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        sign(img, x + 120, y + 137, 60, "ok", max(0.3 * k, come(lt, t)))
        txt(img, (x + 225, y + 105), s, 58, GOLD_HI, kk, "lm")
        txt(img, (x + 225, y + 180), sm, 40, WHITE, kk, "lm", "Medium")
    say(img, lt, [(0.4, "4 Benefits", "អត្ថប្រយោជន៍", GOLD_HI)])
    finish(img)


# ================================================================ 18-19 summary, end
def s18(img, lt, dur):
    n = "18"
    title(img, "Lesson Summary", 1)
    k = come(lt, 0.0, 0.4)
    items = (("Clean and Organized CSS", "spaces, line breaks, indentation", "រៀបចំ Code"), ("Naming Conventions", "class and ID names with a meaning", "ដាក់ឈ្មោះ"), ("Avoiding Common Mistakes", "property, value, unit and shorthand", "ជៀសវាង"), ("Structuring Large CSS Files", "sections with comments", "បែងចែក"))
    ts, th = [at(n, q[2], dur) for q in items], at(n, "Shorthand", dur)
    for i, ((s, sm, _), t) in enumerate(zip(items, ts)):
        y = 235 + i * 150
        on = lt >= t and (i == 3 or lt < ts[i + 1])
        kk = max(0.4 * k, come(lt, t))
        card(img, (230, y, 1690, y + 138), kk, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        write(img, (310, y + 69), f"{i + 1}.", mono(64), GOLD_HI, kk)
        txt(img, (400, y + 46), s, 50, WHITE, kk, "lm")
        txt(img, (400, y + 101), sm, 34, SOFT, kk, "lm", "Medium")
        sign(img, 1600, y + 69, 42, "ok", come(lt, t + 0.2))
    say(img, lt, [(0.4, "CSS Best Practices", "write better CSS", GOLD_HI), (ts[0], "Clean Code", "ស្អាត", GREEN), (ts[1], "Clear Names", "class, id", GREEN), (ts[2], "No Mistakes", "check the property and the value", GREEN), (th, "Correct Shorthand", "margin: 10px;", GREEN), (ts[3], "Clear Sections", "/* Navbar Section */", GREEN)])
    finish(img)


def s19(img, lt, dur):
    n = "19"
    ta, tt, tb, te = at(n, "ងាយអាន", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Best Practices", k)
        person(img, 280, 480, 112, k, lt)
        code(img, (540, 245, 1190, 800), k, [tok(s) for s in CLEAN], 36)
        w, h = size_of((1220, 245, 1870, 800), 1.6)
        web(img, (1220, 245, 1870, 800), k, 1.6, polished(w, h), PAGE)
        sign(img, 1140, 750, 34, "ok", come(lt, ta) * out)
        for t, e, big, sm, sz in ((0.4, tt, "Clean, Easy to Read, Easy to Change", "for you and your team", 46), (tt, tb, "Thank You for Watching", "សូមអរគុណ", 52), (tb, None, "See You Next Lesson", "Seksaa Tech", 52)):
            pair(img, 960, 890, big, sm, sz, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
