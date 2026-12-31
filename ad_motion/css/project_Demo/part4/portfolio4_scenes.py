"""Portfolio project, part 4: build the About Section (Seksaa Tech): motion style 1 `clean`, helpers from parts 1 to 3.
16:9 only. One function per script line, s00..s22. Screen text is English (few small Khmer lines).
Every web page is a real browser picture (make_assets.py -> assets/site); the CSS values, line numbers and texts come from
css/simple_project. File names on screen follow the voice: styles.css, folder images.
"""
import functools, importlib.util, json, pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "part2"), str(D.parent / "part3"), str(D.parent / "part1")]
import portfolio2_scenes as T  # noqa: E402
from portfolio2_scenes import (P, Q, S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, L4, NAVY_, LEFT, RIGHT, LEAD, PAD, RED,  # noqa: E402,F401
                               background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card, title, say,
                               sign, shape, ease_io, seg, on, browser, vscode, panel, fades, outline, wide, editor, device, marks, line, inline, typed, opens)

_s = importlib.util.spec_from_file_location("part4_assets", D / "make_assets.py")      # parts 2 and 3 have one too
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
SITE = D / "assets" / "site"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 1.0 for i in range(1, 22)}
HOLDS.update({"01": 1.2, "04": 1.2, "07": 1.4, "11": 1.4, "13": 1.4, "14": 1.4, "17": 1.4, "19": 1.4, "20": 1.8, "21": 1.6, "22": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
TABS = ("index.html", "styles.css")
W = {v: q[0] for v, q in M.VIEWS.items()}
BODY_BLUE = (25, 25, 112, 255)
# what a browser shows: (view, x, y, CSS px across); y < 0 = the end of the Hero Section above it
FULL, DESK = ("panel", 0, 0, 1160), ("desktop", 0, 0, 1440)
PHOTO_ZOOM, TEXT_ZOOM, ROW_ZOOM, CARD_ZOOM = ("desktop", 124, 60, 640), ("desktop", 700, 85, 620), ("desktop", 680, 85, 760), ("desktop", 714, 285, 400)
BIG, BIG_ZOOM = T.BIG, ("desktop", 0, -108, 1440)
END = "small3"                                               # the section as it looks at the end


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=1)
def boxes():
    return json.loads((SITE / "boxes.json").read_text(encoding="utf-8"))


@functools.lru_cache(maxsize=48)
def shot(state, w, h, view="desktop", x=0, y=0, cw=1440):
    """w x h px of the page after a step: cw CSS px across, from (x, y). Do not draw on it (cached)."""
    im = Image.open(SITE / f"{view}_{state}.png").convert("RGBA")
    q = im.width / W[view]
    out = Image.new("RGBA", (round(cw * q), round(cw * h / w * q)), BODY_BLUE)
    out.paste(im, (round(-x * q), round(-y * q)))
    if y < 0:
        up = Image.open(SITE / "hero.png").convert("RGBA")
        out.paste(up.resize((im.width, round(up.height * im.width / up.width))), (round(-x * q), round(-y * q) - round(up.height * im.width / up.width)))
    return out.resize((int(w), int(h)), Image.LANCZOS)


def whole(w, h):
    """The finished section at the bottom of the browser, with the end of the Hero Section above it."""
    return shot(END, w, h, "desktop", 0, 573 - 1440 * h / w, 1440)


@functools.lru_cache(maxsize=8)
def flat(name, w, h):
    """hero, tablet or mobile, from the top of the picture."""
    im = Image.open(SITE / f"{name}.png").convert("RGBA")
    return im.crop((0, 0, im.width, round(im.width * h / w))).resize((int(w), int(h)), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def emoji(i, h):
    im = Image.open(SITE / f"icon{i}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def put_emoji(img, i, cx, cy, h, k):
    if k > 0:
        im = emoji(i, int(h))
        L4.paste_alpha(img, im, (int(cx - im.width / 2), int(cy - h / 2)), float(k))


def spot(state, name, pg, zoom):
    """Where a part of the page is on the canvas; pg = the page area of the browser."""
    v, x, y, cw = zoom
    u = (pg[2] - pg[0]) / cw
    a, b, c, d = boxes()[f"{v}_{state}"][name]
    fx, fy = lambda q: min(max(pg[0] + (q - x) * u, pg[0]), pg[2]), lambda q: min(max(pg[1] + (q - y) * u, pg[1]), pg[3])
    return fx(a), fy(b), fx(c), fy(d)


def live(img, lt, k, zoom, *steps, box=RIGHT):
    """The browser going through the steps: first, (time, state)... Returns the page area."""
    return browser(img, box, k, lambda w, h: fades(lt, lambda s: shot(s, w, h, *zoom), *steps))[0]


def zone(img, b, k, s="", size=26, col=None):
    """A space on the page (margin, gap, padding)."""
    shape(img, k, lambda d: d.rectangle(b, fill=col or Q.ORANGE_Z))
    if s:
        write(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), s, mono(size), NAVY_, k)


# ---------------------------------------------------------------- code
SEC, CON, IMG, CNT, TTL, SPAN, PARA, INFO, CARD, HOV, ICON, CH4, CP = range(13)
FINAL = [M.RULES[s] for s in M.SEL]
SIZE = [len(d) + 2 + 2 * (r == CARD) for r, d in enumerate(FINAL)]       # the transition takes three lines
DIV = {IMG: M.DIV}                                           # .about-img, before the rule belongs to the picture


def css(*items, sel=None):
    """The rules of styles.css on screen, in file order: (rule, declarations), (rule, "fold", lines) or a number = lines
    above that are scrolled away. Returns rows and line numbers; the comment of the section is line M.LINE0."""
    rows, nums, ln = [], [], M.LINE0 + 1
    for it in items:
        if isinstance(it, int):
            ln += it
            continue
        r, decl, *n = it
        name = (sel or {}).get(r, M.SEL[r])
        if decl == "fold":
            rows.append([(f"s{r}", name, SKY), (f"s{r}", " { ... }", SOFT)]); nums.append(ln)
            ln += n[0] if n else SIZE[r]
            continue
        rows.append([(f"s{r}", name, SKY), (f"s{r}", " {", SOFT)]); nums.append(ln); ln += 1
        for j, (p, v) in enumerate(decl):
            vs = v.split(", ") if p == "transition" else [v]
            if len(vs) > 1:
                rows.append([(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT)]); nums.append(ln); ln += 1
                for i, x in enumerate(vs):
                    rows.append([(f"v{r}{j}", f"    {x}", GREEN), (f"v{r}{j}", ";" if i == len(vs) - 1 else ",", SOFT)]); nums.append(ln); ln += 1
            else:
                rows.append([(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {v}", GREEN), (f"v{r}{j}", ";", SOFT)]); nums.append(ln); ln += 1
        rows.append([(f"e{r}", "}", SOFT)]); nums.append(ln); ln += 1
    return rows, nums


above = lambda r: sum(SIZE[:r]) + (r >= INFO)                # lines of the finished rules before rule r (empty line before .card-info)


def rows(first, *items):
    """index.html: items = (line of HTML, how many lines it takes in the file)."""
    out, nums, ln = [], [], first
    for r, n in items:
        out.append(r); nums.append(ln)
        ln += n
    return out, nums


def tag(ind, part, name, cls=None, shown=True, after=""):
    """<name class="cls">: the class is its own part, "c" + part."""
    a = [(part, f"{' ' * ind}<{name}" + ("" if cls and shown else ">" + after))]
    return line(*a, *([("c" + part, f' class="{cls}"'), (part, ">" + after)] if cls and shown else []))


end = lambda ind, part, name: line((part, f"{' ' * ind}</{name}>"))
NOTE = [("note", "<!-- about section -->", P.GRAY)]


def code(img, k, rows_, a=None, size=44, html=False):
    area, _ = vscode(img, LEFT, k, tabs=TABS, active=0 if html else 1)
    return editor(img, area, k, *rows_, size, a)


# ================================================================ 00-01 what we build
def s00(img, lt, dur):
    """The Hero Section and the About Section are both on screen from frame 0."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 4", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Build the About Section", 88, WHITE)
    txt(img, (S.W / 2, 280), "with HTML & CSS", 50, GOLD_HI)
    tp, ta = at(n, "មេរៀនមុន", dur), at(n, "About Section", dur)
    a, b = (60, 455, 740, 903), (870, 400, 1860, 1015)
    txt(img, (400, 410), "Last Lessons: Hero Section", 40, SOFT)
    txt(img, (1365, 355), "Part 4: About Section", 40, GOLD_HI)
    browser(img, a, 1, lambda w, h: flat("hero", w, h))
    browser(img, b, 1, whole)
    outline(img, a, on(lt, tp, ta), SOFT, 6, 6, 32)
    P.C.H.arrow(img, (762, 690), (848, 690), 1, GOLD, 12)
    outline(img, b, come(lt, ta), GOLD, 6, 6, 32)
    finish(img)


def big(img, lt, k, *steps):
    return live(img, lt, k, BIG_ZOOM, *steps, box=BIG)


text_of = lambda state, pg, zoom: union([spot(state, "h4", pg, zoom), spot(state, "p", pg, zoom)])


def s01(img, lt, dur):
    n = "01"
    title(img, "What We Will Build", 1)
    k = come(lt, 0.0, 0.4)
    tl, tr, tc, tk = (at(n, s, dur) for s in ("ផ្នែកខាងឆ្វេង", "ផ្នែកខាងស្ដាំ", "Content", "Card ចំនួនបី"))
    pg = big(img, lt, k, END)
    outline(img, spot(END, "img", pg, BIG_ZOOM), come(lt, tl), GREEN, 6)
    outline(img, text_of(END, pg, BIG_ZOOM), come(lt, tc), GOLD, 6)
    outline(img, spot(END, "info", pg, BIG_ZOOM), come(lt, tk), PINK, 7)
    T.side(img, lt, k, (("Image", "on the left", GREEN, tl), ("Content", "heading and text", GOLD_HI, tc), ("3 Cards", "under the text", PINK, tk)), dur + 9)
    say(img, lt, [(0.4, "The About Section", "our design", SKY), (tl, "Left: Image", "រូបភាពនៅខាងឆ្វេង", GREEN), (tr, "Right: Content", "heading and text", GOLD_HI), (tk, "3 Cards Below", "Experience, Projects, Client", PINK)])
    finish(img)


# ================================================================ 02-04 the HTML structure
def diagram(img, k, *b, info=0.0, cards=(0.0, 0.0, 0.0), names=(1, 1, 1, 1), lit=()):
    """The boxes inside each other; b = how far section, container, image and content are there; names = their classes."""
    spots = ((RIGHT, SKY, "section", ".about-section", 36, 252), ((1246, 292, 1834, 804), GOLD, "div", ".about-container", 34, 328),
             ((1268, 366, 1518, 782), GREEN, "div", ".about-img", 28, 404), ((1538, 366, 1812, 782), PINK, "div", ".about-content", 28, 404))
    for i, ((q, col, s, c, size, y), kk, kn) in enumerate(zip(spots, b, names)):
        kk = max(kk * k, 0.25 * k)
        card(img, q, kk, col, glow=1.0 if i in lit else 0.0, r=24)
        x = (q[0] + q[2]) / 2
        if kn < 1:
            write(img, (x, y), f"<{s}>", mono(size), WHITE, float(b[i]) * k * (1 - kn))
        write(img, (x, y), c, mono(size), col, float(b[i]) * k * kn)
    if info > 0:
        q = (1554, 446, 1796, 766)
        card(img, q, info * k, SKY, glow=1.0 if 4 in lit else 0.0, r=20)
        write(img, (1675, 480), ".card-info", mono(28), SKY, info * k)
        for i, c in enumerate(cards):
            y = 512 + i * 82
            card(img, (1572, y, 1778, y + 72), max(c, 0.2 * info) * k, GOLD, glow=1.0 if 5 in lit else 0.0, r=16)
            write(img, (1675, y + 36), ".card", mono(28), GOLD_HI, c * k)


def s02(img, lt, dur):
    n = "02"
    title(img, "The HTML Structure", 1)
    k = come(lt, 0.0, 0.4)
    tf, tn, ts, tb, t2, ti, tc = (at(n, s, dur, q) for s, q in (("ហ្វាល់ Index", 0), ("ដើម្បីបន្ថែម", 0), ("Section Tag", 0), ("Div ធំមួយ", 0), ("Div តូច", 0), ("រូបភាព", 0), ("Content", 0)))
    a = {"note": come(lt, tn), "sec": come(lt, ts), "con": come(lt, tb), "d1": come(lt, t2), "d2": come(lt, t2 + 0.5)}
    b = code(img, k, rows(M.HTML0, (NOTE, 1), (tag(0, "sec", "section"), 1), (tag(2, "con", "div"), 1), (line(("d1", "    <div></div>")), 1), (line(("d2", "    <div></div>")), 1), (end(2, "con", "div"), 1), (end(0, "sec", "section"), 1)), a, 48, True)
    ring(img, wide(b["note"]), SOFT, on(lt, tn, ts), 3, 4)
    for q, t, e, col in (("sec", ts, tb, SKY), ("con", tb, t2, GOLD)):
        ring(img, wide(b[q]), col, on(lt, t, e), 3, 4)
    ring(img, wide(b["d1"], b["d2"]), GREEN, come(lt, t2 + 0.5), 3, 4)
    diagram(img, k, come(lt, ts), come(lt, tb), come(lt, t2), come(lt, t2 + 0.5), names=(0, 0, 0, 0), lit=[i for i, t in enumerate((ts, tb, ti, tc)) if t <= lt < (tb, t2, tc, dur + 9)[i]])
    txt(img, (1393, 574), "Image", 46, WHITE, come(lt, ti))
    txt(img, (1675, 574), "Content", 46, WHITE, come(lt, tc))
    say(img, lt, [(0.4, "Start with HTML", "index.html", SKY), (ts, "The section Tag", "<section> ... </section>", SKY), (tb, "One Big div", "for the whole layout", GOLD_HI), (t2, "2 Small div Tags", "inside the big div", GREEN), (ti, "Image and Content", "one div for each part", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Give Each Element a Class", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, t1, t2 = ts_ = tuple(at(n, s, dur) for s in ("About-section", "About-container", "About-image", "About-content"))
    q = [("sec", 0, "section"), ("con", 2, "div"), ("d1", 4, "div"), ("d2", 4, "div")]
    names = ("about-section", "about-container", "about-img", "about-content")
    r = [tag(i, p, s, c, lt >= t, "</div>" if p in ("d1", "d2") else "") for (p, i, s), c, t in zip(q, names, ts_)]
    b = code(img, k, rows(M.HTML0, (NOTE, 1), *((x, 1) for x in r), (end(2, "con", "div"), 1), (end(0, "sec", "section"), 1)), {"c" + p: come(lt, t) for (p, *_), t in zip(q, ts_)}, 48, True)
    for (p, *_), t, e, col in zip(q, ts_, ts_[1:] + (None,), (SKY, GOLD, GREEN, PINK)):
        if "c" + p in b:
            inline(img, col, on(lt, t, e), b["c" + p])
    diagram(img, k, 1, 1, 1, 1, names=[come(lt, t) for t in ts_], lit=[i for i, t in enumerate(ts_) if t <= lt < (ts_ + (dur + 9,))[i + 1]])
    say(img, lt, [(0.4, "Names for Our Elements", "class", SKY), (ts, "about-section", "the section", SKY), (tb, "about-container", "the big div", GOLD_HI), (t1, "about-img", "the first small div", GREEN), (t2, "about-content", "the second small div", PINK)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "Three Cards", 1)
    k = come(lt, 0.0, 0.4)
    tc, t3, ti, tin, tk, tcl = (at(n, s, dur) for s in ("About-content", "Card ចំនួនបី", "Card-info", "ហើយនៅខាងក្នុង", "Div ចំនួនបី", "Card ដូចគ្នា"))
    a = {"in": come(lt, ti - 0.6), "cin": come(lt, ti)}
    ks = [come(lt, tk + 0.3 * i) for i in range(3)]
    cs = [tag(4, f"k{i}", "div", "card", lt >= tcl, "</div>") for i in range(3)]
    for i in range(3):
        a[f"k{i}"], a[f"ck{i}"] = ks[i], come(lt, tcl)
    b = code(img, k, rows(M.HTML0 + 4, (tag(0, "d2", "div", "about-content"), 1), (tag(2, "in", "div", "card-info"), 1), *((x, 1) for x in cs), (end(2, "in", "div"), 1), (end(0, "d2", "div"), 1)), a, 48, True)
    inline(img, PINK, on(lt, tc, ti - 0.6), b["cd2"])
    inline(img, SKY, on(lt, ti, tk), b["cin"])
    ring(img, wide(*[b[f"k{i}"] for i in range(3)]), GOLD, come(lt, tk + 0.6), 3, 4)
    kc = [come(lt, max(tcl, tk + 0.3 * i)) for i in range(3)]
    diagram(img, k, 1, 1, 1, 1, info=come(lt, ti), cards=kc, lit=[3] if tc <= lt < ti else [4] if ti <= lt < tk else [5] if lt >= tk else [])
    say(img, lt, [(0.4, "Inside about-content", '<div class="about-content">', PINK), (t3, "We Need 3 Cards", "Card ចំនួនបី", GOLD_HI), (ti, "card-info", "one div around the cards", SKY), (tk, "3 div Tags", "inside card-info", GOLD_HI), (tcl, "Class: card", "the same class for all three", GOLD_HI)])
    finish(img)


# ================================================================ 05-09 the layout with test colours
def s05(img, lt, dur):
    n = "05"
    title(img, "Style the Section", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tc, tv = (at(n, s, dur) for s in ("Class About-section", "Background Color", "ពណ៌ខៀវចាស់", "សញ្ញាទ្រង់ជ្រូក"))
    r, nums = css((SEC, FINAL[SEC][:1]))
    a = opens(lt, SEC, ((0, tb, tv),), ts)
    a["note"] = come(lt, 0.6)
    b = code(img, k, ([[("note", "/* about section */", P.GRAY)]] + r, [M.LINE0] + nums), a, 50)
    ring(img, wide(b["s0"]), SKY, on(lt, ts, tb), 4, 4)
    typed(img, lt, b, SEC, ((0, tb, tv),))
    live(img, lt, k, FULL, "blank", (tv + 0.5, "bg"))
    kc = come(lt, tc)
    col = FINAL[SEC][0][1]
    shape(img, kc, lambda d: d.rounded_rectangle((1310, 350, 1770, 610), 30, fill=tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,), outline=WHITE + (255,), width=4))
    txt(img, (1540, 440), "dark blue", 50, WHITE, kc)
    write(img, (1540, 525), col, mono(52), GREEN, come(lt, tv))
    ke = come(lt, tv + 1.6)
    txt(img, (1540, 690), "The section is empty:", 40, WHITE, ke)
    txt(img, (1540, 745), "it has no height yet", 40, SOFT, ke, weight="Medium")
    say(img, lt, [(0.4, "Open styles.css", "the style of the section", SKY), (ts, ".about-section", "the class of the section", SKY), (tb, "background-color", "a dark blue color", GOLD_HI), (tv, col, "the code of the color", GREEN)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Two Test Boxes", 1)
    k = come(lt, 0.0, 0.4)
    t2, tt, t1, tb, tr, tw, tv, tc, tb2, tg, ts, tz = (at(n, s, dur, q) for s, q in (("ពីរផ្នែក", 0), ("សាកល្បង", 0), ("Class About-image", 0), ("Background Color", 0), ("ពណ៌ក្រហម", 0), ("វីត", 0), ("បួនរយ", 0), ("Class About-content", 0), ("Background Color", 1), ("ពណ៌បៃតង", 0), ("ទំហំដូចគ្នា", 0), ("Browser", 0)))
    a = {**opens(lt, IMG, ((0, tb, tr), (1, tw, tv), (2, tw + 0.3, tv + 0.2)), t1), **opens(lt, CNT, ((0, tb2, tg), (1, ts, ts + 0.3), (2, ts + 0.2, ts + 0.5)), tc)}
    b = code(img, k, css((SEC, "fold", 3), (IMG, M.RED), (CNT, M.GREEN), sel=DIV), a, 44)
    ring(img, wide(b["s2"]), SKY, on(lt, t1, tb), 3, 4)
    typed(img, lt, b, IMG, ((0, tb, tr),), tw)
    ring(img, wide(*[b[q] for q in ("p21", "v21", "p22", "v22")]), GREEN, on(lt, tv, tc), 1, 4)
    ring(img, wide(b["s3"]), SKY, on(lt, tc, tb2), 3, 4)
    typed(img, lt, b, CNT, ((0, tb2, tg),), ts)
    ring(img, wide(*[b[q] for q in ("p31", "v31", "p32", "v32")]), GREEN, on(lt, ts + 0.3, tz), 1, 4)
    pg = live(img, lt, k, FULL, "bg", (tv + 0.4, "red"), (ts + 0.6, "green"))
    marks(img, spot("red", "left", pg, FULL), come(lt, tv + 1.0), "450px", "450px")
    marks(img, spot("green", "right", pg, FULL), come(lt, ts + 1.2), "450px", "450px")
    for s, name, t in (("left", ".about-img", tv + 1.0), ("right", ".about-content", ts + 1.2)):
        x0, y0, x1, y1 = spot("green", s, pg, FULL)
        write(img, (x1 + 20, (y0 + y1) / 2), name, mono(34), WHITE, come(lt, t), "lm")
    say(img, lt, [(0.4, "We Want 2 Parts", "left and right", SKY), (tt, "Test Colors First", "to see each box", GOLD_HI), (t1, ".about-img", "a red box", RED), (tw, "450px", "width: 450px; height: 450px;", GREEN), (tc, ".about-content", "a green box", GREEN), (ts, "The Same Size", "450px and 450px", GREEN), (tz, "Look at the Browser", "មើលលទ្ធផល", SKY)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "Flexbox: Left and Right", 1)
    k = come(lt, 0.0, 0.4)
    tb, tl, ts, td, td2, ta, ta2, tg, tg2, tm, tm2 = (at(n, s, dur) for s in ("ប្រអប់", "ខាងឆ្វេង", "Class About-container", "Display", "Flex", "Align Items", "Center", "Gap", "ប៉ែតសិប", "Margin", "សូន្យ"))
    cues = ((0, td, td2), (1, ta, ta2), (2, tg, tg2), (3, tm, tm2))
    b = code(img, k, css((SEC, "fold", 3), (CON, FINAL[CON]), (IMG, "fold", 5), (CNT, "fold", 5), sel=DIV), opens(lt, CON, cues, ts), 46)
    ring(img, wide(b["s1"]), SKY, on(lt, ts, td), 3, 4)
    typed(img, lt, b, CON, cues)
    pg = live(img, lt, k, FULL, "green", (td2 + 0.4, "flex1"), (ta2 + 0.4, "flex2"), (tg2 + 0.4, "flex3"), (tm2 + 0.4, "flex4"))
    for q in ("left", "right"):
        outline(img, spot("green", q, pg, FULL), on(lt, tb, td2 + 0.3), GOLD, -4, 6)
    l, r = spot("flex3", "left", pg, FULL), spot("flex3", "right", pg, FULL)
    kg = come(lt, tg2 + 1.0)
    zone(img, (l[2], l[1], r[0], l[3]), kg)
    write(img, ((l[2] + r[0]) / 2, l[3] + 34), "80px", mono(36), GOLD_HI, kg)
    say(img, lt, [(0.4, "One Above the Other", "red on top, green below", PINK), (tl, "We Want Left and Right", "ឆ្វេង និងស្ដាំ", GOLD_HI), (ts, ".about-container", "the big div around the boxes", SKY), (td, "display: flex", "side by side", GREEN), (ta, "align-items: center", "in the middle, top to bottom", GREEN), (tg, "gap: 80px", "space between the two boxes", GREEN), (tm, "margin: 0 auto", "0 = top and bottom, auto = left and right", GREEN)])
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "Space Around the Layout", 1)
    k = come(lt, 0.0, 0.4)
    ts, tp, tv, th, te = (at(n, s, dur) for s in ("Class About-section", "Padding", "មួយរយ", "ដប់ភាគរយ", "ដើម្បីឱ្យ"))
    b = code(img, k, css((SEC, FINAL[SEC]), (CON, "fold"), (IMG, "fold", 5), (CNT, "fold", 5), sel=DIV), opens(lt, SEC, ((1, tp, tv),)), 48)
    ring(img, wide(b["s0"]), SKY, on(lt, ts, tp), 3, 4)
    typed(img, lt, b, SEC, ((1, tp, tv),))
    pg = live(img, lt, k, FULL, "flex4", (tv + 0.4, "pad"))
    s, c = spot("pad", "sec", pg, FULL), spot("pad", "con", pg, FULL)
    kv, kh = come(lt, tv + 1.0), come(lt, th + 0.3)
    pale = (255, 240, 160, 190)
    zone(img, (s[0], s[1], s[2], c[1]), kv, "100px", 32)
    zone(img, (s[0], c[3], s[2], s[3]), kv, "100px", 32)
    zone(img, (s[0], c[1], c[0], c[3]), kh, "10%", 28, pale)
    zone(img, (c[2], c[1], s[2], c[3]), kh, "10%", 28, pale)
    say(img, lt, [(0.4, "Back to .about-section", "the whole section", SKY), (tp, "padding", "space inside the section", GOLD_HI), (tv, "100px: Top and Bottom", "ខាងលើ និងខាងក្រោម", GREEN), (th, "10%: Left and Right", "ខាងឆ្វេង និងខាងស្ដាំ", GREEN), (te, "Clean Space at the Edges", "padding: 100px 10%;", GREEN)])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    title(img, "A Bigger Content Side", 1)
    k = come(lt, 0.0, 0.4)
    tb, tc, tf, ti, tw, tw2, tm, tm2, th = (at(n, s, dur) for s in ("ធំជាង", "Class About-content", "Flex មួយ", "Class About-image", "ប្ដូរ វីត", "មួយរយភាគរយ", "ម៉ាក់ វីត", "ប្រាំរយ", "ហៃ"))
    top = SIZE[SEC]
    if lt < tw2:
        cs = css(top, (CON, "fold"), (IMG, M.RED), (CNT, M.GREEN2), sel=DIV)
        a, w, h = {"v21": 1 - come(lt, tw2 - 0.35, 0.3)}, ("p21", "v21"), ("p22", "v22")
    else:
        cs = css(top, (CON, "fold"), (IMG, M.RED2), (CNT, M.GREEN2), sel=DIV)
        a, w, h = {"v21": come(lt, tw2), "p22": come(lt, tm), "v22": come(lt, tm2)}, ("p21", "v21"), ("p23", "v23")
    a["p33"] = a["v33"] = come(lt, tf)
    b = code(img, k, cs, a, 42)
    ring(img, wide(b["s3"]), SKY, on(lt, tc, tf), 2, 4)
    ring(img, wide(b["p33"], b["v33"]), GREEN, on(lt, tf + 0.2, ti), 1, 4)
    ring(img, wide(b["s2"]), SKY, on(lt, ti, tw), 2, 4)
    ring(img, wide(*[b[q] for q in w]), GOLD if lt < tw2 else GREEN, on(lt, tw, tm), 1, 4)
    if lt >= tw2:
        ring(img, wide(b["p22"], b["v22"]), GREEN, on(lt, tm2, th), 1, 4)
    ring(img, wide(*[b[q] for q in h]), SOFT, come(lt, th), 1, 4)
    pg = live(img, lt, k, DESK, "pad", (tf + 0.6, "grow"), (tm2 + 0.5, "wide2"))
    kk = come(lt, tm2 + 1.2)
    for q, s in (("left", "500px"), ("right", f"{round(boxes()['desktop_wide2']['right'][2] - boxes()['desktop_wide2']['right'][0])}px")):
        x0, y0, x1, y1 = spot("wide2", q, pg, DESK)
        write(img, ((x0 + x1) / 2, y1 + 32), s, mono(34), WHITE, kk)
    say(img, lt, [(0.4, "Content and Image", "two sides", SKY), (tb, "Content: a Little Bigger", "ធំជាងបន្តិច", GOLD_HI), (tf, "flex: 1.5", "take more of the free space", GREEN), (ti, ".about-img", "the image side", SKY), (tw, "width: 100%", "not 450px any more", GREEN), (tm, "max-width: 500px", "never wider than 500px", GREEN), (th, "height: 450px", "no change", SOFT)])
    finish(img)


# ================================================================ 10-11 the image
def s10(img, lt, dur):
    n = "10"
    title(img, "Add the Image", 1)
    k = come(lt, 0.0, 0.4)
    td, ti, ts, tf, ta, tv, te = (at(n, s, dur) for s in ("Div About-image", "Image Tag", "Image-profile", "Folder Images", "Alt", "About Image", "ដើម្បីពណ៌នា"))
    src = [("im", "  <img"), ("src", ' src="images/img-profile.jpg"')]
    # one line in the file; with the alt it is too long for the window, so it wraps like in an editor
    im = [(line(*src, ("im", " />")), 1)] if lt < ta else [(line(*src), 0), (line(("alt", '       alt="about image"'), ("im", " />")), 1)]
    r, nums = rows(M.HTML0 + 3, (tag(0, "d1", "div", "about-img"), 1), *im, (end(0, "d1", "div"), 1), (tag(0, "d2", "div", "about-content", True, " ... </div>"), 1))
    nums = [q if i == 0 or q != nums[i - 1] else "" for i, q in enumerate(nums)]
    b = code(img, k, (r, nums), {"im": come(lt, ti), "src": come(lt, ts), "alt": come(lt, ta)}, 44, True)
    inline(img, GOLD, on(lt, td, ti), b["cd1"])
    inline(img, GREEN, on(lt, ts, ta), b["src"])
    if "alt" in b:
        inline(img, PINK, come(lt, ta), b["alt"])
    pg = live(img, lt, k, DESK, "wide2", (tf + 0.6, "img"))
    outline(img, spot("wide2", "left", pg, DESK), on(lt, td, tf + 0.4), GOLD, 4, 6)
    say(img, lt, [(0.4, "The Image on the Left", "index.html", SKY), (td, "Inside about-img", '<div class="about-img">', GOLD_HI), (ti, "The img Tag", "<img />", SKY), (ts, "img-profile.jpg", "the name of the image", GREEN), (tf, "From the Folder images", "images/img-profile.jpg", GREEN), (ta, "alt", 'alt="about image"', PINK), (te, "It Describes the Image", "ពណ៌នាអំពីរូបភាព", GOLD_HI)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "Style the Image", 1)
    k = come(lt, 0.0, 0.4)
    tb, tf, tc, ts, td, th, tx, tr, tr2, te = (at(n, s, dur) for s in ("ធំលើស", "ហ្វាល់ ស្តាយ", "ប្ដូរ Selector", "About-image Image", "លុប", "ហៃ", "ចេញ", "Border Radius", "ម្ភៃ", "ដើម្បីឱ្យ"))
    gone, top = tx + 0.3, SIZE[SEC]
    sel = DIV if lt < ts else None
    if lt < gone:
        ko = 1 - come(lt, gone - 0.35, 0.3)
        a = {q: ko for q in ("p20", "v20", "p23", "v23")}
        a["s2"] = come(lt, ts) if lt >= ts else 1
        b = code(img, k, css(top, (CON, "fold"), (IMG, M.RED2), (CNT, "fold", 6), sel=sel), a, 46)
        ring(img, wide(b["s2"]), SKY, on(lt, tc, td), 3, 4)
        ring(img, wide(b["p20"], b["v20"]), PINK, on(lt, td, gone - 0.1), 1, 4)
        ring(img, wide(b["p23"], b["v23"]), PINK, on(lt, th, gone - 0.1), 1, 4)
    else:
        b = code(img, k, css(top, (CON, "fold"), (IMG, FINAL[IMG]), (CNT, "fold", 6)), opens(lt, IMG, ((2, tr, tr2),)), 46)
        typed(img, lt, b, IMG, ((2, tr, tr2),))
    pg = live(img, lt, k, PHOTO_ZOOM, "img", (ts + 0.5, "sel"), (gone + 0.2, "nobox"), (tr2 + 0.4, "round"))
    kb = on(lt, tb, ts + 0.4)
    l = spot("img", "left", pg, PHOTO_ZOOM)
    outline(img, l, kb, GOLD, 2, 6, 6)
    write(img, ((l[0] + l[2]) / 2, l[3] + 26), "the box", mono(30), GOLD_HI, kb)
    outline(img, spot("round", "img", pg, PHOTO_ZOOM), come(lt, te), GREEN, 5, 6, 24)
    say(img, lt, [(0.4, "The Image is There", "but look at the size", SKY), (tb, "Bigger than Its Box", "ធំលើសប្រអប់", PINK), (tf, "Open styles.css", ".about-img", SKY), (ts, ".about-img img", "the image inside the div", SKY), (td, "Delete Red and Height", "background-color and height", PINK), (tr, "border-radius: 20px", "round corners", GREEN), (te, "4 Round Corners", "ជ្រុងកោងស្អាត", GREEN)])
    finish(img)


# ================================================================ 12-15 the text
H4 = lambda cls=False: line(("h", "  <h4"), *([("hc", ' class="section-title"')] if cls else []), ("h", ">"), ("a_", "About "), ("sp", "<span>"), ("m_", "Me"), ("sp", "</span>"), ("h", "</h4>"))
INTRO = "I am a passionate web developer ..."
LN = M.HTML0 + 6                                             # <div class="about-content">


def text_rows(cls=False):
    return rows(LN, (tag(0, "d2", "div", "about-content"), 1), (H4(cls), 1), (line(("p", "  <p>"), ("i_", INTRO), ("p", "</p>")), 7), (tag(2, "in", "div", "card-info", True, " ... </div>"), 5), (end(0, "d2", "div"), 1))


def s12(img, lt, dur):
    n = "12"
    title(img, "Heading and Paragraph", 1)
    k = come(lt, 0.0, 0.4)
    td, tc, th, ta, tm, ts, te, tp, tt = (at(n, s, dur, q) for s, q in (("Div About-content", 0), ("Card-info", 0), ("Heading Tag", 0), ("About Me", 0), ("ពាក្យ Me", 0), ("Span Tag", 0), ("ដើម្បីងាយ", 0), ("Paragraph Tag", 0), ("អត្ថបទ", 0)))
    b = code(img, k, text_rows(), {"h": come(lt, th), "a_": come(lt, ta), "m_": come(lt, ta + 0.2), "sp": come(lt, ts), "p": come(lt, tp), "i_": come(lt, tt)}, 44, True)
    inline(img, GOLD, on(lt, td, tc), b["cd2"])
    inline(img, SKY, on(lt, tc, th), b["cin"])
    ring(img, wide(b["h"]), SKY, on(lt, th, tm), 3, 4)
    inline(img, GREEN, on(lt, tm, ts), b["m_"])
    inline(img, PINK, on(lt, ts, tp), b["sp"], b["m_"])
    ring(img, wide(b["p"], b["i_"]), GREEN, come(lt, tp), 3, 4)
    pg = live(img, lt, k, TEXT_ZOOM, "round", (ta + 0.5, "h4"), (tt + 0.5, "para"))
    outline(img, spot("h4", "span", pg, TEXT_ZOOM), on(lt, ts + 0.3, tp), PINK, 5, 5, 8)
    say(img, lt, [(0.4, "Now the Right Side", "index.html", SKY), (td, "Inside about-content", '<div class="about-content">', GOLD_HI), (tc, "Above card-info", "ពីលើ card-info", SKY), (th, "The h4 Tag", "a heading: About Me", SKY), (tm, "The Word Me", "in a span tag", PINK), (te, "Its Own Color", "ដាក់ពណ៌ដោយឡែក", GOLD_HI), (tp, "The p Tag", "a text about us", GREEN)])
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "Three Cards in a Row", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tv, tw, tw2, tr, td, td2, tc, tg, tg2 = (at(n, s, dur) for s in ("Class Card", "Background Color", "ពណ៌ស", "វីត", "មួយរយហាសិប", "ដើម្បីឱ្យ", "Display", "Flex", "Class Card-info", "Gap", "ម្ភៃ"))
    a = {**opens(lt, CARD, ((0, tb, tv), (1, tw, tw2), (2, tw + 0.3, tw2 + 0.2)), ts), **opens(lt, INFO, ((0, td, td2), (1, tg, tg2)), td - 0.4)}
    b = code(img, k, css(above(IMG), (IMG, "fold"), (CNT, "fold", 6), 1, (INFO, FINAL[INFO]), (CARD, M.WHITE)), a, 42)
    ring(img, wide(b["s8"]), SKY, on(lt, ts, tb), 2, 4)
    typed(img, lt, b, CARD, ((0, tb, tv),), tw)
    ring(img, wide(*[b[q] for q in ("p81", "v81", "p82", "v82")]), GREEN, on(lt, tw2, td), 1, 4)
    typed(img, lt, b, INFO, ((0, td, td2),), tc)
    ring(img, wide(b["s7"]), SKY, on(lt, tc, tg), 2, 4)
    typed(img, lt, b, INFO, ((1, tg, tg2),))
    pg = live(img, lt, k, ROW_ZOOM, "para", (tw2 + 0.5, "white3"), (td2 + 0.5, "row1"), (tg2 + 0.5, "row2"))
    for s, t, e in (("white3", tw2 + 1.1, td2 + 0.4), ("row1", td2 + 1.1, tg2 + 0.4), ("row2", tg2 + 1.1, None)):
        for i in (1, 2, 3):
            q = spot(s, f"card{i}", pg, ROW_ZOOM)
            kk = on(lt, t, e)
            outline(img, q, kk, GOLD if e else GREEN, -3, 5, 6)
            write(img, ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2), str(i), mono(44), NAVY_, kk)
    say(img, lt, [(0.4, "The 3 Cards", "a test style first", SKY), (ts, ".card", "white boxes", SKY), (tw, "150px", "width: 150px; height: 150px;", GREEN), (tr, "We Want One Row", "តម្រៀបជាជួរដេក", GOLD_HI), (td, "display: flex", "on .card-info", GREEN), (tg, "gap: 20px", "space between the cards", GREEN)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    title(img, "Style the Heading", 1)
    k = come(lt, 0.0, 0.4)
    td, tx, ts, tf, tf2, tm, tm2, tp, tc, tn, th, ti = (at(n, s, dur) for s in ("លុប", "ចេញពី", "Class Section-title", "Font Size", "ពីរក្បៀស", "Margin Bottom", "ដប់ ភីកសែល", "ចំណែក Span", "ពណ៌ Deep", "កុំភ្លេច", "អេចបួន", "ហ្វាល់ Index"))
    gone, top = tx + 1.2, above(CNT)
    test = ("p30", "v30", "p31", "v31", "p32", "v32")
    if lt < gone:
        b = code(img, k, css(above(IMG), (IMG, "fold"), (CNT, M.GREEN2), 1, (INFO, "fold"), (CARD, "fold", 5)), {q: 1 - come(lt, gone - 0.35, 0.3) for q in test}, 46)
        ring(img, wide(*[b[q] for q in test]), PINK, on(lt, td, gone - 0.1), 1, 4)
    elif lt < tn:
        a = {**opens(lt, TTL, ((0, tf, tf2), (1, tm, tm2)), ts), **opens(lt, SPAN, ((0, tp + 0.5, tc),), tp)}
        b = code(img, k, css(top, (CNT, FINAL[CNT]), (TTL, FINAL[TTL]), (SPAN, FINAL[SPAN])), a, 46)
        ring(img, wide(b["s4"]), SKY, on(lt, ts, tf), 3, 4)
        typed(img, lt, b, TTL, ((0, tf, tf2), (1, tm, tm2)), tp)
        ring(img, wide(b["s5"]), SKY, on(lt, tp, tc), 3, 4)
        ring(img, wide(b["p50"], b["v50"]), GREEN, on(lt, tc, tn), 1, 4)
    else:
        b = code(img, k, text_rows(True), {"hc": come(lt, tn + 0.6)}, 44, True)
        inline(img, GREEN, come(lt, tn + 0.6), b["hc"])
    pg = live(img, lt, k, TEXT_ZOOM, "row2", (gone, "nogreen"), (tn + 1.4, "title"))
    outline(img, spot("nogreen", "h4", pg, TEXT_ZOOM), on(lt, ts, tn + 1.4), GOLD, 4, 5, 10)
    outline(img, spot("title", "h4", pg, TEXT_ZOOM), come(lt, tn + 2.2), GREEN, 2, 5)
    say(img, lt, [(0.4, "Clean the Test Style", ".about-content", SKY), (td, "Delete Color and Size", "green, width and height", PINK), (ts, ".section-title", "a class for the heading", SKY), (tf, "font-size: 2.5rem", "bigger letters", GREEN), (tm, "margin-bottom: 10px", "space below", GREEN), (tp, ".section-title span", "color: deepskyblue", GREEN), (tn, "Do Not Forget the Class", 'class="section-title" in index.html', GOLD_HI)])
    finish(img)


def s15(img, lt, dur):
    n = "15"
    title(img, "Style the Paragraph", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tf2, tl, tl2, tc, tm, tm2 = (at(n, s, dur) for s in ("Selector", "Font Size", "មួយក្បៀសសូន្យ", "Line ហៃ", "មួយក្បៀសប្រាំបី", "អក្សរពណ៌ស", "Margin Bottom", "សែសិប"))
    cues = ((0, tf, tf2), (1, tl, tl2), (2, tc, tc + 0.4), (3, tm, tm2))
    b = code(img, k, css(above(SPAN), (SPAN, "fold"), (PARA, FINAL[PARA]), 1, (INFO, "fold"), (CARD, "fold", 5)), opens(lt, PARA, cues, ts), 48)
    ring(img, wide(b["s6"]), SKY, on(lt, ts, tf), 3, 4)
    typed(img, lt, b, PARA, cues)
    pg = live(img, lt, k, TEXT_ZOOM, "title", (tf2 + 0.4, "para1"), (tl2 + 0.4, "para2"), (tc + 0.8, "para3"), (tm2 + 0.4, "para4"))
    outline(img, spot("title", "p", pg, TEXT_ZOOM), on(lt, 0.5, tf2 + 0.3), GOLD, 3, 5, 10)
    outline(img, spot("para2", "p", pg, TEXT_ZOOM), on(lt, tl2 + 1.0, tm2 + 0.3), GREEN, 3, 5, 10)
    p, c = spot("para4", "p", pg, TEXT_ZOOM), spot("para4", "info", pg, TEXT_ZOOM)
    zone(img, (p[0], p[3], p[2], c[1]), come(lt, tm2 + 1.0), "margin-bottom: 40px", 26)
    say(img, lt, [(0.4, "The Paragraph", "p", SKY), (ts, ".about-content p", "the p inside .about-content", SKY), (tf, "font-size: 1.05rem", "a little bigger", GREEN), (tl, "line-height: 1.8", "more space between the lines", GREEN), (tc, "color: white", "white letters", GREEN), (tm, "margin-bottom: 40px", "space above the cards", GREEN)])
    finish(img)


# ================================================================ 16-19 the cards
WORDS = [("Experience", "2+ years"), ("Projects", "10+ done"), ("Client", "5+ happy")]


def s16(img, lt, dur):
    n = "16"
    title(img, "Fill the Cards", 1)
    k = come(lt, 0.0, 0.4)
    ta, ti, tc, th, tp, t1, t2, t3 = (at(n, s, dur) for s in ("Card ទាំងបី", "I Tag", "Class Icon", "អេចបួន", "Paragraph", "Card ទីមួយ", "Card ទីពីរ", "Card ទីបី"))
    now = 0 if lt < t2 else 1 if lt < t3 else 2
    first = M.HTML0 + 15                                     # <div class="card-info">
    items = [(tag(0, "in", "div", "card-info"), 1)]
    for i, (h, p) in enumerate(WORDS):
        done = i < now
        if i != now:
            items.append((tag(2, f"k{i}", "div", "card", True, " ... </div>" if done else "</div>"), 5 if done else 1))
            continue
        items += [(tag(2, f"k{i}", "div", "card"), 1), (line(("i", "    <i"), ("ic", ' class="icon"'), ("i", ">"), ("e_", "    "), ("i", "</i>")), 1), (line(("h", "    <h4>"), ("hh_", h), ("h", "</h4>")), 1),
                  (line(("p", "    <p>"), ("pp_", p), ("p", "</p>")), 1), (end(2, f"k{i}", "div"), 1)]
    items.append((end(0, "in", "div"), 1))
    tx = (t1, t2, t3)[now]
    a = {q: come(lt, t) for q, t in (("i", ti), ("ic", tc), ("h", th), ("p", tp))} if not now else {}
    a.update({"hh_": come(lt, tx), "pp_": come(lt, tx + 0.4)})
    b = code(img, k, rows(first, *items), a, 44, True)
    x = b["ic"][2] + 3 * (b["ic"][2] - b["ic"][0]) / len('class="icon"')
    put_emoji(img, now + 1, x, (b["i"][1] + b["i"][3]) / 2, 40, come(lt, tx) * k)
    if not now:
        ring(img, wide(b["i"]), SKY, on(lt, ti, tc), 2, 4)
        inline(img, GREEN, on(lt, tc, th), b["ic"])
        ring(img, wide(b["h"]), SKY, on(lt, th, tp), 2, 4)
        ring(img, wide(b["p"]), SKY, on(lt, tp, t1), 2, 4)
    ring(img, wide(b["i"], b["h"], b["p"]), GOLD, on(lt, tx, (t2, t3, None)[now]), 3, 4)
    z = ("desktop", 700, 296, 620)
    pg = live(img, lt, k, z, "para4", (t1 + 0.6, "fill1"), (t2 + 0.6, "fill2"), (t3 + 0.6, "fill3"))
    for i, t in enumerate((t1, t2, t3)):
        y, kk = 492 + i * 84, come(lt, t)
        card(img, (1250, y, 1830, y + 74), kk, GOLD if now == i else WHITE, glow=1.0 if now == i else 0.0, r=20)
        put_emoji(img, i + 1, 1300, y + 37, 46, kk)
        txt(img, (1350, y + 37), WORDS[i][0], 38, WHITE, kk, "lm")
        txt(img, (1800, y + 37), WORDS[i][1], 34, GOLD_HI, kk, "rm")
    txt(img, (1540, 776), "The text is white on white now", 34, SOFT, come(lt, t3 + 1.6), weight="Medium")
    outline(img, spot("fill3", ("card1", "card2", "card3")[now], pg, z), come(lt, t1), GOLD, 2, 6, 8)
    say(img, lt, [(0.4, "Back to index.html", "the text of the cards", SKY), (ti, "The i Tag", 'class="icon"', SKY), (th, "The h4 Tag", "the title of the card", SKY), (tp, "The p Tag", "a small text", SKY), (t1, "Card 1: Experience", "ជាងពីរឆ្នាំ", GOLD_HI), (t2, "Card 2: Projects", "ជាងដប់", GOLD_HI), (t3, "Card 3: Client", "ជាងប្រាំនាក់", GOLD_HI)])
    finish(img)


def s17(img, lt, dur):
    n = "17"
    title(img, "Glass Cards", 1)
    k = come(lt, 0.0, 0.4)
    tg, td, tb, tr, tf, to, tp, tq, ta, tx, tt = (at(n, s, dur) for s in ("កញ្ចក់", "លុប Style", "Background", "RGBA", "Backdrop", "Border មួយ", "Padding", "Border Radius", "Text Align", "Flex មួយ", "Transition"))
    gone, top = tb - 0.5, above(INFO)
    test = [f"{q}8{j}" for j in range(3) for q in "pv"]
    if lt < gone:
        b = code(img, k, css(top, (INFO, "fold"), (CARD, M.WHITE)), {q: 1 - come(lt, gone - 0.35, 0.3) for q in test}, 46)
        ring(img, wide(*[b[q] for q in test]), PINK, on(lt, td, gone - 0.1), 1, 4)
    else:
        cues = ((0, tb, tr), (1, tf, tf + 1.2), (2, to, to + 0.6), (3, tp, tp + 0.5), (4, tq, tq + 0.7), (5, ta, ta + 0.6), (6, tx, tx + 0.3), (7, tt, tt + 0.7))
        b = code(img, k, css(top, (INFO, "fold"), (CARD, FINAL[CARD])), opens(lt, CARD, cues), 38)
        typed(img, lt, b, CARD, cues)
    pg = live(img, lt, k, CARD_ZOOM, "fill3", (gone, "glass0"), (tr + 0.4, "glass1"), (tf + 1.4, "glass2"), (to + 0.9, "glass3"), (tp + 0.8, "glass4"), (tq + 0.9, "glass5"), (ta + 0.8, "glass6"), (tx + 0.5, "glass7"), (tt + 0.9, "glass8"))
    for i in (1, 2):
        outline(img, spot("glass8", f"card{i}", pg, CARD_ZOOM), come(lt, tx + 1.3), GREEN, 5, 5, 26)
    say(img, lt, [(0.4, "Back to styles.css", ".card", SKY), (tg, "Cards like Glass", "ដូចកញ្ចក់ថ្លា", GOLD_HI), (td, "Delete the Test Style", "white, width and height", PINK), (tb, "background: rgba( ... )", "see-through white", GREEN), (tf, "backdrop-filter: blur(10px)", "blur what is behind the card", GREEN), (to, "border: 1px solid", "a thin line", GREEN), (tp, "padding: 25px", "space inside the card", GREEN), (tq, "border-radius: 15px", "round corners", GREEN),
                  (ta, "text-align: center", "text in the middle", GREEN), (tx, "flex: 1", "the cards share the row", GREEN), (tt, "transition: 0.3s", "a smooth change", GREEN)])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "The Hover Effect", 1)
    k = come(lt, 0.0, 0.4)
    tm, ts, tt, tv, tb, tb2, tg, te = (at(n, s, dur) for s in ("Mouse", "Selector", "Transform", "Translate", "Border Color", "Deep Sky Blue", "Background", "ភ្លឺ"))
    cues = ((0, tt, tv), (1, tb, tb2), (2, tg, te))
    b = code(img, k, css(above(INFO), (INFO, "fold"), (CARD, "fold"), (HOV, FINAL[HOV])), opens(lt, HOV, cues, ts), 38)
    ring(img, wide(b["s9"]), SKY, on(lt, ts, tt), 3, 4)
    typed(img, lt, b, HOV, cues)
    pg = live(img, lt, k, CARD_ZOOM, "glass8", (tv + 1.0, "hov1"), (tb2 + 0.4, "hov2"), (te + 0.4, "hov3"))
    a, h = spot("glass8", "card1", pg, CARD_ZOOM), spot("hov1", "card1", pg, CARD_ZOOM)
    go = ease_io(seg(lt, tm - 0.3, tm + 0.7))
    x, y = 1700 + ((a[0] + a[2]) / 2 + 40 - 1700) * go, 760 + (a[3] - 60 - 760) * go
    kt = come(lt, tv + 1.6)
    c = GOLD_HI + (255,)
    ym = a[3] + 14
    shape(img, on(lt, tv + 1.6, tb), lambda d: d.line((a[0], a[3], a[2], a[3]), fill=c, width=4))
    write(img, ((a[0] + a[2]) / 2, ym + 26), "10px up", mono(34), GOLD_HI, kt)
    P.mouse(img, lambda p, q: (p, q), (x, y), come(lt, 0.8) * k)
    say(img, lt, [(0.4, "A Hover Effect", "for the cards", SKY), (tm, "The Mouse on a Card", "ដាក់ Mouse លើ Card", GOLD_HI), (ts, ".card:hover", "only when the mouse is on it", SKY), (tt, "translateY(-10px)", "the card moves up", GREEN), (tb, "border-color: deepskyblue", "a blue line", GREEN), (tg, "background: 0.05 to 0.1", "a little brighter", GREEN)])
    finish(img)


def s19(img, lt, dur):
    n = "19"
    title(img, "Inside the Cards", 1)
    k = come(lt, 0.0, 0.4)
    ti, tf, tf2, td, td2, tm, tm2, th, hf, hf2, hm, hm2, tp, pf, pf2, pc, pm, pm2 = (at(n, s, dur, q) for s, q in (("Icon", 0), ("Font Size", 0), ("ពីរ អរ", 0), ("Display", 0), ("Block", 0), ("Margin Bottom", 0), ("ដប់ ភីកសែល", 0), ("អេចបួន", 0), ("Font Size", 1), ("មួយក្បៀសមួយ", 0), ("Margin Bottom", 1), ("ប្រាំ ភីកសែល", 0), ("Paragraph", 0), ("Font Size", 2), ("សូន្យក្បៀស", 0), ("ពណ៌ Deep", 0), ("Margin Bottom", 2), ("សូន្យ។", 0)))
    ci, ch, cp = ((0, tf, tf2), (1, td, td2), (2, tm, tm2)), ((0, hf, hf2), (1, hm, hm2)), ((0, pf, pf2), (1, pc, pc + 0.6), (2, pm, pm2))
    a = {**opens(lt, ICON, ci, ti), **opens(lt, CH4, ch, th), **opens(lt, CP, cp, tp)}
    b = code(img, k, css(above(ICON), (ICON, FINAL[ICON]), (CH4, FINAL[CH4]), (CP, FINAL[CP])), a, 40)
    for r, t, e, c, nx in ((ICON, ti, tf, ci, th), (CH4, th, hf, ch, tp), (CP, tp, pf, cp, None)):
        ring(img, wide(b[f"s{r}"]), SKY, on(lt, t, e), 1, 4)
        typed(img, lt, b, r, c, nx)
    pg = live(img, lt, k, CARD_ZOOM, "glass8", (tf2 + 0.4, "icon1"), (td2 + 0.3, "icon2"), (tm2 + 0.4, "icon3"), (hf2 + 0.4, "name1"), (hm2 + 0.4, "name2"), (pf2 + 0.4, "small1"), (pc + 0.8, "small2"), (pm2 + 0.3, "small3"))
    for q, s, t, e in (("i", "icon3", tm2 + 1.0, th + 0.3), ("h4", "name2", hm2 + 1.0, tp + 0.3), ("p", "small3", pm2 + 0.9, None)):
        for i in (1, 2):
            outline(img, spot(s, f"{q}{i}", pg, CARD_ZOOM), on(lt, t, e), GREEN, 2, 4, 8)
    say(img, lt, [(0.4, "The Elements in the Card", "icon, heading, paragraph", SKY), (ti, ".card i", "font-size: 2rem", GOLD_HI), (td, "display: block", "the icon has its own line", GREEN), (tm, "margin-bottom: 10px", "space under the icon", GREEN), (th, ".card h4", "1.1rem and 5px", GOLD_HI), (tp, ".card p", "0.9rem", GOLD_HI), (pc, "color: deepskyblue", "blue letters", GREEN), (pm, "margin-bottom: 0", "no space below", GREEN)])
    finish(img)


# ================================================================ 20-22 result, summary, end
def s20(img, lt, dur):
    n = "20"
    title(img, "The Final Result", 1)
    k = come(lt, 0.0, 0.4)
    ti, tt, tc, tm, tf, td = (at(n, s, dur) for s in ("រូបភាព", "ចំណងជើង", "Card ចំនួនបី", "Mouse", "អណ្ដែត", "ដូចគំរូ"))
    t2, t3 = (tf + (td - tf) * 0.4, td)
    pg = big(img, lt, k, END, (tm + 0.4, "over1"), (t2 + 0.3, "over2"), (t3 + 0.3, "over3"))
    outline(img, spot(END, "img", pg, BIG_ZOOM), on(lt, ti, tt), GREEN, 6)
    outline(img, text_of(END, pg, BIG_ZOOM), on(lt, tt, tc), GOLD, 6)
    outline(img, spot(END, "info", pg, BIG_ZOOM), on(lt, tc, tm), PINK, 7)
    c = [spot(END, f"card{i}", pg, BIG_ZOOM) for i in (1, 2, 3)]
    c = [((q[0] + q[2]) / 2 + 20, q[3] - 34) for q in c]
    x, y = pg[2] - 70, pg[1] + 150
    for (cx, cy), t in zip(c, (tm, t2, t3)):
        g = ease_io(seg(lt, t - 0.4, t + 0.4))
        x, y = x + (cx - x) * g, y + (cy - y) * g
    P.mouse(img, lambda p, q: (p, q), (x, y), come(lt, tc + 0.6) * k)
    items = (("Image", "round corners, left", GREEN, ti), ("Heading + Text", "on the right", GOLD_HI, tt), ("3 Cards", "they move up on hover", PINK, tc))
    T.side(img, lt, k, items, dur + 9)
    for i, (*_, t) in enumerate(items):
        sign(img, 1808, 263 + i * 208, 28, "ok", come(lt, t + 0.3))
    say(img, lt, [(0.4, "Back to the Browser", "លទ្ធផលចុងក្រោយ", SKY), (ti, "Our About Section", "image, text and cards", GOLD_HI), (tm, "The Mouse on a Card", "the card moves up", GREEN), (td, "The Same as Our Design", "ដូចគំរូ Design", GREEN)])
    finish(img)


CHECK = (("HTML Structure", "<section> + <div>", "About Section"), ("Flexbox: 2 Parts", "display: flex;", "Flexbox"), ("Image and Text Style", "border-radius, font-size", "ពីរផ្នែក"), ("3 Cards", ".card-info + .card", "Card ចំនួនបី"),
         ("Glassmorphism", "background: rgba( ... );", "Glassmorphism"), ("Hover Effect", ".card:hover", "Hover Effect"))


def s21(img, lt, dur):
    n = "21"
    title(img, "What We Learned", 1)
    k = come(lt, 0.0, 0.4)
    ts, te = [at(n, q, dur) for *_, q in CHECK], dur - HOLDS[n] - PAD
    for i, ((s, sm, _), t) in enumerate(zip(CHECK, ts)):
        y, kk = 215 + i * 103, max(0.35 * k, come(lt, t))
        lit = t <= lt < (ts + [te])[i + 1]
        card(img, (60, y, 1100, y + 93), kk, GOLD if lit else WHITE, glow=1.0 if lit else 0.0, r=24)
        sign(img, 110, y + 46, 27, "ok", come(lt, t + 0.2))
        txt(img, (162, y + 46), s, 42, GOLD_HI if lit else WHITE, kk, "lm")
        write(img, (1072, y + 46), sm, mono(27), SOFT, kk, "rm")
    box = (1140, 300, 1860, 768)
    browser(img, box, k, whole)
    outline(img, box, come(lt, te), GREEN, 6, 6, 32)
    say(img, lt, [(0.4, "Summary", "សរុប", SKY), (ts[1], "Layout", "left and right", GOLD_HI), (ts[3], "Cards", "glass style and hover effect", GOLD_HI), (te, "About Section: Done", "HTML + CSS", GREEN)])
    finish(img)


def s22(img, lt, dur):
    n = "22"
    th, tr, tk, te = at(n, "យើងនឹងជួបគ្នា", dur), at(n, "Responsive", dur), at(n, "សូមអរគុណ", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Next: Responsive About Section" if lt >= th else "About Section: Done", out * (come(lt, th, 0.35) if lt >= th else 1 - come(lt, th - 0.3, 0.25)))
        a = ease_io(seg(lt, th, th + 0.8))
        x0, w0 = 330 - 270 * a, 1260 - 160 * a               # the browser moves left and makes room for the two devices
        h0 = min(611, w0 * 0.5 + 65)
        box = (int(x0), int(215 + (611 - h0) / 2), int(x0 + w0), int(215 + (611 + h0) / 2))
        browser(img, box, k, whole)
        for x, w, h, s, t in ((1215, 330, 443, "Tablet", tr), (1605, 235, 508, "Mobile", tr + 0.4)):
            q = come(lt, t)
            y = 770 - h
            device(img, x, y, w, h, flat(s.lower(), w, h), a * k, lt >= t, q)
            if q < 1:
                txt(img, (x + w / 2, y + h / 2), "?", 110, SOFT, 0.7 * (1 - q) * a * k)
            txt(img, (x + w / 2, 816), s, 36, GOLD_HI if lt >= t else SOFT, a * k)
        for t, e, s, sm in ((0.4, th, "About Section: Done", "HTML + CSS"), (th, tk, "Next: Responsive About Section", "for Tablet and Mobile"), (tk, None, "Thank You for Watching", "សូមអរគុណ")):
            pair(img, 960, 890, s, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
