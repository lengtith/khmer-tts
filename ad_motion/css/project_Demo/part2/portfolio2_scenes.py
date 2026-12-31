"""Portfolio project, part 2: build the Hero Section (Seksaa Tech): motion style 1 `clean`, helpers from parts 1 and 3.
16:9 only. One function per script line, s00..s24. Screen text is English (few small Khmer lines).
Every web page is a real browser picture (make_assets.py -> assets/site); the CSS values come from css/simple_project/styles.css.
File names on screen follow the voice and part 1: style.css, folder Image.
"""
import functools, importlib.util, json, pathlib, re, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "part3"), str(D.parent / "part1")]
import portfolio3_scenes as Q  # noqa: E402
from portfolio3_scenes import (P, S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, L4, NAVY_, LEFT, RIGHT, LEAD, PAD,  # noqa: E402,F401
                               background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card, title, say,
                               sign, dim, shape, ease_io, seg, clamp01, on, browser, vscode, panel, fades, outline, wide, editor, device)

_s = importlib.util.spec_from_file_location("part2_assets", D / "make_assets.py")      # part 3 has a make_assets too
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
SITE = D / "assets" / "site"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 0.9 for i in range(1, 24)}
HOLDS.update({"01": 1.2, "03": 1.2, "04": 1.2, "07": 1.4, "09": 1.2, "10": 1.4, "12": 1.2, "18": 1.2, "20": 1.2, "21": 1.4, "22": 1.6, "23": 1.6, "24": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
TABS = P.TABS
RED = (255, 120, 120)
W = {v: q[0] for v, q in M.VIEWS.items()}
FULL = ("panel", 0, 0, 1160)                                 # what the small browser shows: (view, x, y, CSS px across)
TEXT_ZOOM, PHOTO_ZOOM = ("desktop", 60, 110, 700), ("desktop", 780, 147, 660)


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
    ch = cw * h / w
    return im.crop((round(x * q), round(y * q), round((x + cw) * q), round((y + ch) * q))).resize((int(w), int(h)), Image.LANCZOS)


def spot(state, name, pg, zoom):
    """Where a part of the page is on the canvas; pg = the page area of the browser."""
    v, x, y, cw = zoom
    u = (pg[2] - pg[0]) / cw
    a, b, c, d = boxes()[f"{v}_{state}"][name]
    fx, fy = lambda q: min(max(pg[0] + (q - x) * u, pg[0]), pg[2]), lambda q: min(max(pg[1] + (q - y) * u, pg[1]), pg[3])
    return fx(a), fy(b), fx(c), fy(d)


def live(img, lt, k, zoom, *steps):
    """The browser on the right going through the steps: first, (time, state)... Returns the page area."""
    pg, _ = browser(img, RIGHT, k, lambda w, h: fades(lt, lambda s: shot(s, w, h, *zoom), *steps))
    return pg


def marks(img, b, k, text_w_, text_h, col=GOLD_HI):
    """Width and height of a box, written inside it."""
    x0, y0, x1, y1 = b
    c = tuple(col) + (255,)
    y, x = y1 - 34, x0 + 30
    shape(img, k, lambda d: (d.line((x0 + 6, y, x1 - 6, y), fill=c, width=4), d.line((x0 + 6, y - 12, x0 + 6, y + 12), fill=c, width=4), d.line((x1 - 6, y - 12, x1 - 6, y + 12), fill=c, width=4),
                             d.line((x, y0 + 6, x, y1 - 58), fill=c, width=4), d.line((x - 12, y0 + 6, x + 12, y0 + 6), fill=c, width=4), d.line((x - 12, y1 - 58, x + 12, y1 - 58), fill=c, width=4)))
    write(img, ((x0 + x1) / 2 + 24, y - 30), text_w_, mono(34), WHITE, k)
    write(img, (x + 20, (y0 + y1) / 2 - 24), text_h, mono(34), WHITE, k, "lm")


# ---------------------------------------------------------------- code
CSS0 = 11                                                    # .hero-section starts here: * and body are lines 1-10 (part 1)
IMAGE = "Image/"                                             # the folder of part 1 (simple_project: images/)
HERO, TEXT, H4, NAME, PARA, BTN, PHOTO, IMG = range(8)
FINAL = [[(p, v.replace("images/", IMAGE)) for p, v in M.RULES[s]] for s in M.SEL]
FINAL[HERO][0] = ("background", M.OVERLAY.replace("images/", IMAGE))


def css(*rules):
    """rules = (number, declarations) or (number, "fold" / "done", lines): the rules of style.css on screen, in file order.
    Returns rows and line numbers. A background with two layers takes two lines; the second one is wrapped by the editor."""
    rows, nums, ln = [], [], CSS0
    for r, decl, *n in rules:
        if decl == "fold":
            rows.append([(f"s{r}", M.SEL[r], SKY), (f"s{r}", " { ... }", SOFT)])
            nums.append(ln)
            ln += n[0]
            continue
        rows.append([(f"s{r}", M.SEL[r], SKY), (f"s{r}", " {", SOFT)]); nums.append(ln); ln += 1
        for j, (p, v) in enumerate(decl):
            if "gradient" in v:
                g, url = v.split(", url")
                rows += [[(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT)], [(f"g{r}{j}", "    " + g, GREEN), (f"g{r}{j}", ",", SOFT)], [(f"v{r}{j}", "    url" + url, GREEN), (f"v{r}{j}", ";", SOFT)]]
                nums += [ln, ln + 1, ""]
                ln += 2
            else:
                rows.append([(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {v}", GREEN), (f"v{r}{j}", ";", SOFT)])
                nums.append(ln); ln += 1
        rows.append([(f"e{r}", "}", SOFT)]); nums.append(ln); ln += 1
    return rows, nums


def folded(upto):
    """Rules 0..upto-1 closed, as they are at the end of the video."""
    size = [len(d) + 2 + (r == HERO) for r, d in enumerate(FINAL)]
    return [(r, "fold", size[r]) for r in range(upto)]


_TOK = re.compile(r'(?P<str>"[^"]*")|(?P<attr>[\w-]+=)|(?P<tag></?\w+|/?>)|(?P<other>.)')


def line(*parts):
    """One line of HTML: (part, text) pairs; a part name ending in "_" is plain text."""
    col, out = dict(str=GREEN, attr=GOLD, tag=SKY, other=WHITE), []
    for n, s in parts:
        if n.endswith("_"):
            out.append((n, s, WHITE))
        else:
            lead = s[:len(s) - len(s.lstrip())]
            buf = [[lead, None]]
            for m in _TOK.finditer(s.lstrip()):
                c = col[m.lastgroup]
                if m.group() == " " or buf[-1][1] in (c, None):
                    buf[-1][0] += m.group(); buf[-1][1] = buf[-1][1] or (c if m.group() != " " else None)
                else:
                    buf.append([m.group(), c])
            out += [(n, t, c or WHITE) for t, c in buf]
    return out


INTRO = "I am a passionate developer ..."


def page(level):
    """index.html from <body> on; level = start, section, divs, h4, text, img."""
    n = ("section", "divs", "h4", "text", "img").index(level)
    rows = [line(("body", "<body>")), line(("sec", '  <section class='), ("cls", '"hero-section"'), ("sec", ">"))]
    if n > 0:
        rows.append(line(("d1", "    <div class="), ("c1", '"hero-content"'), ("d1", ">")))
        if n > 1:
            rows.append(line(("h", "      <h4>"), ("w_", "Welcome to "), ("sp", "<span>"), ("n_", "Heng Rotha"), ("sp", "</span>"), ("h", "</h4>")))
        if n > 2:
            rows += [line(("p", "      <p>"), ("i_", INTRO), ("p", "</p>")), line(("b", "      <button"), ("bc", ' class="btn"'), ("b", ">"), ("bt_", "View My Work"), ("b", "</button>"))]
        rows += [line(("d1", "    </div>")), line(("d2", "    <div class="), ("c2", '"img-profile"'), ("d2", ">"))]
        if n > 3:
            rows.append(line(("im", "      <img"), ("src", f' src="{IMAGE}img-profile.jpg"'), ("alt", ' alt="Profile picture"'), ("im", ">")))
        rows.append(line(("d2", "    </div>")))
    rows += [line(("sec", "  </section>")), line(("body", "</body>")), line(("body", "</html>"))]
    return rows, list(range(9, 9 + len(rows)))               # <body> is line 9 of part 1's file


def code(img, k, rows, a=None, size=44, html=False):
    area, _ = vscode(img, LEFT, k, tabs=TABS, active=0 if html else 1)
    return editor(img, area, k, *rows, size, a)


def typed(img, lt, b, r, cues, end=None):
    """Ring on each declaration while it is explained: cues = (declaration, time of the property, time of the value)."""
    for i, (j, t, t2) in enumerate(cues):
        e = cues[i + 1][1] if i + 1 < len(cues) else end
        ring(img, wide(b[f"p{r}{j}"]), GOLD, on(lt, t, t2), 1, 4)
        ring(img, wide(b[f"p{r}{j}"], b[f"v{r}{j}"]), GREEN, on(lt, t2, e), 1, 4)


def inline(img, col, k, *b):
    """Ring around a piece inside a line of HTML, close enough to leave the next signs free."""
    outline(img, union(list(b)), k, col, 3, 3, 7)


def opens(lt, r, cues, t_sel=None):
    """{part: open} for the same cues."""
    a = {}
    for j, t, t2 in cues:
        a[f"p{r}{j}"], a[f"v{r}{j}"] = come(lt, t), come(lt, t2)
    if t_sel is not None:
        a[f"s{r}"] = a[f"e{r}"] = come(lt, t_sel)
    return a


# ================================================================ 00-01 what we build
def s00(img, lt, dur):
    """The page of part 1 and the Hero Section are both on screen from frame 0."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 2", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Build the Hero Section", 88, WHITE)
    txt(img, (S.W / 2, 280), "with HTML & CSS", 50, GOLD_HI)
    tp, tn, th, tf = at(n, "នៅក្នុងវីដេអូមុន", dur), at(n, "សម្រាប់វីដេអូនេះ", dur), at(n, "Hero Section", dur), at(n, "ផ្នែកដំបូង", dur)
    a, b = (60, 455, 740, 903), (870, 400, 1860, 1015)
    txt(img, (400, 410), "Part 1: Project Setup", 40, SOFT)
    kf = come(lt, tf, 0.4)
    if kf < 1:
        txt(img, (1365, 355), "Part 2: Hero Section", 40, GOLD_HI, 1 - kf)
    txt(img, (1365, 355), "The First Part of the Website", 40, GOLD_HI, kf)
    browser(img, a, 1, lambda w, h: shot("start", w, h, "desktop", 0, 0, 480))
    browser(img, b, 1, lambda w, h: shot("fit3", w, h))
    outline(img, a, on(lt, tp, tn), SOFT, 6, 6, 32)
    P.C.H.arrow(img, (762, 690), (848, 690), 1, GOLD, 12)
    outline(img, b, come(lt, th), GOLD, 6, 6, 32)
    finish(img)


BIG = (60, 215, 1210, 826)
BIG_ZOOM = ("desktop", 0, 61, 1440)


def big(img, lt, k, *steps):
    pg, _ = browser(img, BIG, k, lambda w, h: fades(lt, lambda s: shot(s, w, h, *BIG_ZOOM), *steps))
    return pg


def side(img, lt, k, items, end):
    """Cards on the right: (big, small, colour, time)."""
    m = len(items)
    h = (611 - 14 * (m - 1)) / m
    ts = [q[3] for q in items] + [end]
    for i, (s, sm, col, t) in enumerate(items):
        y = 215 + i * (h + 14)
        panel(img, (1240, y, 1860, y + h), max(0.4 * k, come(lt, t)), t <= lt < ts[i + 1], col, s, sm, 48 if m < 4 else 42)


def s01(img, lt, dur):
    n = "01"
    title(img, "What We Will Build", 1)
    k = come(lt, 0.0, 0.4)
    tb, t2, tl, tu, tr = (at(n, s, dur) for s in ("Background", "ពីរផ្នែក", "ផ្នែកខាងឆ្វេង", "ប៊ូតុង", "ផ្នែកខាងស្ដាំ"))
    pg = big(img, lt, k, "fit3")
    outline(img, (pg[0] + 8, pg[1] + 8, pg[2] - 8, pg[3] - 8), on(lt, tb, t2), SKY, 0)
    x = (pg[0] + pg[2]) / 2 + 40
    shape(img, come(lt, t2), lambda d: [d.line((x, y, x, y + 14), fill=WHITE + (255,), width=4) for y in range(int(pg[1]) + 10, int(pg[3]) - 20, 28)])
    outline(img, spot("fit3", "text", pg, BIG_ZOOM), come(lt, tl), GOLD, 12)
    outline(img, spot("fit3", "btn", pg, BIG_ZOOM), on(lt, tu, tr), PINK, 5, 5)
    outline(img, spot("fit3", "photo", pg, BIG_ZOOM), come(lt, tr), GREEN, 8, 6, 40)
    side(img, lt, k, (("Background Image", "behind everything", SKY, tb), ("Content", "left: text and a button", GOLD_HI, tl), ("Profile Image", "right: our photo", GREEN, tr)), dur + 9)
    say(img, lt, [(0.4, "The Hero Section", "our design", SKY), (tb, "Background Image", "រូបភាពផ្ទៃខាងក្រោយ", SKY), (t2, "2 Parts", "left and right", GOLD_HI), (tl, "Left: Content", "ណែនាំខ្លួន", GOLD_HI), (tr, "Right: Profile Image", "រូបភាពរបស់យើង", GREEN)])
    finish(img)


# ================================================================ 02-03 the HTML structure
def s02(img, lt, dur):
    n = "02"
    title(img, "Create the Section", 1)
    k = come(lt, 0.0, 0.4)
    td, tx, ts, tc, te = (at(n, s, dur) for s in ("លុប", "ចេញសិន", "Tag Section", "Class", "ដើម្បី"))
    gone = tx + 0.5
    if lt < gone + 0.4:
        rows = [line(("body", "<body>")), line(("p", "  <p>"), ("t_", P.HELLO), ("p", "</p>")), line(("body", "</body>")), line(("body", "</html>"))]
        ko = 1 - come(lt, gone, 0.35)
        b = code(img, k, (rows, [9, 10, 11, 12]), {"p": ko, "t_": ko}, html=True)
        ring(img, wide(b["p"], b["t_"]), PINK, on(lt, td, gone + 0.2), 6, 4)
    else:
        b = code(img, k, page("section"), {"sec": come(lt, ts), "cls": come(lt, tc)}, html=True)
        ring(img, wide(b["sec"], b["cls"]), SKY, on(lt, ts, tc), 6, 4)
        inline(img, GREEN, come(lt, tc), b["cls"])
    pg = live(img, lt, k, ("desktop", 0, 0, 260), "start", (gone, "blank"))
    ke = come(lt, gone + 0.6)
    txt(img, (1540, 540), "an empty page", 46, SOFT, ke)
    say(img, lt, [(0.4, "Start with HTML", "index.html", SKY), (td, "Delete the Old Paragraph", "លុប Paragraph ចាស់", PINK), (ts, "The section Tag", "<section> ... </section>", SKY), (tc, "Class: hero-section", 'class="hero-section"', GREEN), (te, "We Use the Class in CSS", "for the style of the section", GOLD_HI)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Two Parts in the Section", 1)
    k = come(lt, 0.0, 0.4)
    t2, t1c, tl, t2d, t2c, tr = (at(n, s, dur) for s in ("Div ចំនួនពីរ", "Hero-content", "ខាងឆ្វេង", "ចំណែកឯ", "Image-profile", "ខាងស្ដាំ"))
    b = code(img, k, page("divs"), {"d1": come(lt, t2), "d2": come(lt, t2 + 0.3), "c1": come(lt, t1c), "c2": come(lt, t2c)}, html=True)
    inline(img, GOLD, on(lt, t1c, t2d), b["c1"])
    inline(img, GREEN, come(lt, t2c), b["c2"])
    card(img, RIGHT, k, SKY)
    write(img, (1540, 258), "section.hero-section", mono(38), SKY, k)
    for x, s, sm, col, t, t0, lit in ((1250, "div", "Content", GOLD, t1c, t2, on(lt, t1c, t2d)), (1550, "div", "Image", GREEN, t2c, t2 + 0.3, come(lt, t2c))):
        kk = come(lt, t0)
        card(img, (x, 310, x + 280, 790), max(0.3 * k, kk), col, glow=float(lit))
        write(img, (x + 140, 370), s, mono(48), WHITE, kk)
        write(img, (x + 140, 550), ".hero-content" if x < 1500 else ".img-profile", mono(32), GOLD_HI if x < 1500 else GREEN, come(lt, t))
        txt(img, (x + 140, 650), sm, 46, WHITE, come(lt, tl if x < 1500 else tr))
        txt(img, (x + 140, 715), "left" if x < 1500 else "right", 38, SOFT, come(lt, tl if x < 1500 else tr), weight="Medium")
    say(img, lt, [(0.4, "Inside the section", "<section> ... </section>", SKY), (t2, "2 div Tags", "one for each part", GOLD_HI), (t1c, "Class: hero-content", "the text on the left", GOLD_HI), (t2c, "Class: img-profile", "the photo on the right", GREEN)])
    finish(img)


# ================================================================ 04-07 the layout with test colours
def s04(img, lt, dur):
    n = "04"
    title(img, "Style the Section", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tg, tw, tw2, th, th2, tv = (at(n, s, dur) for s in ("Class Hero-section", "Background Color", "ពណ៌បៃតង", "វីត", "មួយរយភាគរយ", "ហៃ", "មួយរយ វី អេច", "Viewport"))
    cues = ((0, tb, tg), (1, tw, tw2), (2, th, th2))
    b = code(img, k, css((HERO, M.GREEN)), opens(lt, HERO, cues, ts), 54)
    ring(img, wide(b["s0"]), SKY, on(lt, ts, tb), 4, 4)
    typed(img, lt, b, HERO, cues)
    pg = live(img, lt, k, FULL, "blank", (th2 + 0.4, "green"))
    kn = on(lt, tg + 0.4, th2 + 0.3)
    txt(img, (1540, 520), "no green yet:", 44, WHITE, kn)
    txt(img, (1540, 580), "the section has no height", 40, SOFT, kn, weight="Medium")
    marks(img, pg, come(lt, th2 + 1.1), "100%", "100vh")
    say(img, lt, [(0.4, "Open style.css", "the style of the section", SKY), (ts, ".hero-section", "the class of the section", SKY), (tb, "background-color: green", "a test color, to see the size", GOLD_HI), (tw, "width: 100%", "ទទឹងពេញ Screen", GOLD_HI), (th, "height: 100vh", "as tall as the browser screen", GREEN)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "The Content Box", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tr, tw, th, tv, tt = (at(n, s, dur) for s in ("Hero-content", "Background Color", "ពណ៌ក្រហម", "វីត", "ហៃ", "បួនរយ", "គ្រាន់តែ"))
    a = opens(lt, TEXT, ((0, tb, tr), (1, tw, tv), (2, th, tv + 0.2)), ts)
    b = code(img, k, css((HERO, "fold", 5), (TEXT, M.RED)), a, 50)
    ring(img, wide(b["s1"]), SKY, on(lt, ts, tb), 4, 4)
    typed(img, lt, b, TEXT, ((0, tb, tr),), tw)
    ring(img, wide(b["p11"], b["p12"]), GOLD, on(lt, tw, tv), 1, 4)
    ring(img, wide(*[b[q] for q in ("p11", "v11", "p12", "v12")]), GREEN, come(lt, tv), 1, 4)
    pg = live(img, lt, k, FULL, "green", (tv + 0.4, "red"))
    marks(img, spot("red", "text", pg, FULL), come(lt, tv + 1.0), "450px", "450px")
    say(img, lt, [(0.4, "The First div", ".hero-content", SKY), (tb, "background-color: red", "a test color", RED), (tw, "width and height", "the same size", GOLD_HI), (tv, "450px", "width: 450px; height: 450px;", GREEN), (tt, "Only a Test Color", "to see the size of each element", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "The Image Box", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tr, tw, th, tv, tx = (at(n, s, dur) for s in ("Image-profile", "Background Color", "ពណ៌ខៀវ", "វីត", "ហៃ", "បួនរយ", "ឥឡូវនេះ"))
    a = opens(lt, PHOTO, ((0, tb, tr), (1, tw, tv), (2, th, tv + 0.2)), ts)
    b = code(img, k, css((HERO, "fold", 5), (TEXT, "fold", 5), (PHOTO, M.BLUE)), a, 50)
    ring(img, wide(b["s6"]), SKY, on(lt, ts, tb), 4, 4)
    typed(img, lt, b, PHOTO, ((0, tb, tr),), tw)
    ring(img, wide(b["p61"], b["p62"]), GOLD, on(lt, tw, tv), 1, 4)
    ring(img, wide(*[b[q] for q in ("p61", "v61", "p62", "v62")]), GREEN, come(lt, tv), 1, 4)
    pg = live(img, lt, k, FULL, "red", (tv + 0.4, "blue"))
    kk = come(lt, tv + 1.0)
    for s, name in (("text", ".hero-content"), ("photo", ".img-profile")):
        x0, y0, x1, y1 = spot("blue", s, pg, FULL)
        write(img, (x1 + 20, (y0 + y1) / 2), name, mono(36), WHITE, kk, "lm")
    say(img, lt, [(0.4, "The Second div", ".img-profile", SKY), (tb, "background-color: blue", "a test color", SKY), (tw, "450px", "width: 450px; height: 450px;", GREEN), (tx, "Look at the Browser", "red box and blue box", GOLD_HI)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "Flexbox Layout", 1)
    k = come(lt, 0.0, 0.4)
    tv, tf, td, td2, tj, tj2, ta, ta2 = (at(n, s, dur) for s in ("នៅលើ", "Flexbox", "Display", "Flex។", "Justify-Content", "Space-Around", "Align-Items", "Center"))
    cues = ((3, td, td2), (4, tj, tj2), (5, ta, ta2))
    b = code(img, k, css((HERO, M.GREEN + M.FLEX)), opens(lt, HERO, cues), 50)
    typed(img, lt, b, HERO, cues)
    pg = live(img, lt, k, FULL, "blue", (td2 + 0.4, "flex1"), (tj2 + 0.4, "flex2"), (ta2 + 0.4, "flex3"))
    outline(img, spot("blue", "text", pg, FULL), on(lt, tv, td), GOLD, -4, 6)
    outline(img, spot("blue", "photo", pg, FULL), on(lt, tv + 0.4, td), GOLD, -4, 6)
    r, p = spot("flex2", "text", pg, FULL), spot("flex2", "photo", pg, FULL)
    ks, y = on(lt, tj2 + 1.0, ta), (r[1] + r[3]) / 2
    shape(img, ks, lambda d: [d.rectangle(q, fill=(255, 205, 92, 150)) for q in ((pg[0], r[1], r[0], r[3]), (r[2], r[1], p[0], r[3]), (p[2], r[1], pg[2], r[3]))])
    write(img, ((r[2] + p[0]) / 2, y), "space", mono(30), NAVY_, ks)
    kc, y = come(lt, ta2 + 1.0), (pg[1] + pg[3]) / 2
    shape(img, kc, lambda d: [d.line((x, y, x + 14, y), fill=WHITE + (255,), width=4) for x in range(int(pg[0]) + 6, int(pg[2]) - 14, 28)])
    say(img, lt, [(0.4, "One Above the Other", "red on top, blue below", PINK), (tf, "We Need Flexbox", "left and right", GOLD_HI), (td, "display: flex", "side by side", GREEN), (tj, "justify-content: space-around", "space around the two boxes", GREEN), (ta, "align-items: center", "in the middle, top to bottom", GREEN)])
    finish(img)


# ================================================================ 08-10 the background image
def hero_css(bg, more):
    return [("background", bg)] * bool(bg) + FINAL[HERO][1:1 + more] + FINAL[HERO][3:]


URL = M.URL.replace("images/", IMAGE)


def s08(img, lt, dur):
    n = "08"
    title(img, "Background Image", 1)
    k = come(lt, 0.0, 0.4)
    tl, tc, td, tp, tu, tf, ta = (at(n, s, dur) for s in ("Layout", "ប្ដូរ Background", "លុប Background Color", "Property Background", "URL", "Folder Image", "Path"))
    gone = tp - 0.3
    if lt < gone:
        b = code(img, k, css((HERO, M.GREEN + M.FLEX)), {q: 1 - come(lt, gone - 0.35, 0.3) for q in ("p00", "v00")}, 44)
        ring(img, wide(b["p00"], b["v00"]), PINK, on(lt, td, gone - 0.1), 1, 4)
    else:
        b = code(img, k, css((HERO, hero_css(URL, 0))), {"p00": come(lt, tp), "v00": come(lt, tu)}, 44)
        ring(img, wide(b["p00"]), GOLD, on(lt, tp, tu), 1, 4)
        ring(img, wide(b["p00"], b["v00"]), GREEN, come(lt, tu), 1, 4)
    live(img, lt, k, FULL, "flex3", (gone, "nobg"), (tf + 0.4, "url"))
    say(img, lt, [(0.4, "The Layout is Ready", "left and right", GREEN), (tc, "From Green to an Image", "ប្ដូរទៅជារូបភាព", GOLD_HI), (td, "Delete background-color", "the test color", PINK), (tp, "background", "with url( ... )", GOLD_HI), (tf, "From the Folder Image", "img-background.jpg", GREEN), (ta, "The Path of the Image", '"Image/img-background.jpg"', GREEN)])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    title(img, "Repeat and Size", 1)
    k = come(lt, 0.0, 0.4)
    tn, tr, tr2, ts, ts2, tc = (at(n, s, dur) for s in ("ប៉ុន្តែ", "Background Repeat", "No Repeat", "Background Size", "Cover", "គ្របពេញ"))
    cues = ((1, tr, tr2), (2, ts, ts2))
    b = code(img, k, css((HERO, hero_css(URL, 2))), opens(lt, HERO, cues), 44)
    typed(img, lt, b, HERO, cues)
    pg = live(img, lt, k, FULL, "url", (tr2 + 0.4, "norepeat"), (ts2 + 0.4, "cover"))
    u = (pg[2] - pg[0]) / 1160
    x, y = pg[0] + 1024 * u, pg[1] + 682 * u                 # the picture is 1024 x 682: it starts again here
    kk = on(lt, tn, tr2 + 0.4)
    shape(img, kk, lambda d: (d.line((x, pg[1], x, pg[3]), fill=PINK + (255,), width=6), d.line((pg[0], y, pg[2], y), fill=PINK + (255,), width=6)))
    txt(img, (pg[0] + 512 * u, y + 60), "the image starts again", 38, WHITE, kk)
    txt(img, (pg[0] + 512 * u, y + 60), "empty space", 38, WHITE, on(lt, tr2 + 1.0, ts2 + 0.4))
    say(img, lt, [(0.4, "We See the Image", "the background works", GREEN), (tn, "But It Is Not Nice Yet", "it repeats", PINK), (tr, "background-repeat: no-repeat", "show the image one time", GREEN), (ts, "background-size: cover", "fill the whole section", GREEN)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "A Darker Background", 1)
    k = come(lt, 0.0, 0.4)
    td, tl, tr, ta, tu, to = (at(n, s, dur, q) for s, q in (("ងងឹត", 0), ("លីនៀរ Gradient", 0), ("RGBA", 0), ("កម្រិតថ្លា", 0), ("នៅខាងមុខ URL", 0), ("ស្រទាប់", 0)))
    kn = come(lt, tl)
    b = code(img, k, css((HERO, hero_css(M.OVERLAY.replace("images/", IMAGE), 2))), {"g00": kn}, 40)
    ring(img, wide(b["v00"]), SKY, on(lt, 0.5, tl), 1, 4)
    ring(img, wide(b["g00"]), GREEN, on(lt, tl, tu), 1, 4)
    ring(img, wide(b["g00"], b["v00"]), GOLD, come(lt, tu), 1, 4)
    pg = live(img, lt, k, FULL, "cover", (to, "overlay"))
    # the four numbers of rgba()
    ka = on(lt, tr, to)
    c = (1250, 625, 1830, 800)
    shape(img, ka, lambda d: d.rounded_rectangle(c, 26, fill=NAVY_ + (245,), outline=GOLD + (255,), width=4))
    write(img, (1540, 672), M.SHADE, mono(42), GREEN, ka)
    txt(img, (1395, 748), "black", 36, WHITE, ka)
    txt(img, (1650, 748), "half see-through", 33, GOLD_HI, ka * come(lt, ta))
    say(img, lt, [(0.4, "White Text Needs a Dark Background", "easy to read", SKY), (tl, "linear-gradient", "a layer of color", GOLD_HI), (tr, "rgba: a Black Color", "the last number: how see-through", GOLD_HI), (tu, "Before the url", "gradient first, then the image", GREEN), (to, "A Dark Layer on the Image", "ងងឹតជាងមុន", GREEN)])
    finish(img)


# ================================================================ 11-13 the content
def s11(img, lt, dur):
    n = "11"
    title(img, "The Heading", 1)
    k = come(lt, 0.0, 0.4)
    td, th, tw, tn, ts, te = (at(n, s, dur) for s in ("Hero-content", "Tag អេចបួន", "Welcome", "Heng Rotha", "Tag Span", "ដើម្បី"))
    b = code(img, k, page("h4"), {"h": come(lt, th), "w_": come(lt, tw), "n_": come(lt, tn), "sp": come(lt, ts)}, html=True)
    inline(img, GOLD, on(lt, td, th), b["c1"])
    ring(img, wide(b["h"]), SKY, on(lt, th, tw), 4, 4)
    inline(img, GREEN, on(lt, tw, tn), b["w_"])
    inline(img, GREEN, on(lt, tn, ts), b["n_"])
    inline(img, PINK, come(lt, ts), b["sp"], b["n_"])
    pg = live(img, lt, k, ("desktop", 125, 165, 260), "overlay", (tw + 0.4, "raw_welcome"), (tn + 0.4, "raw_name"))
    x0, y0, x1, y1 = spot("raw_name", "name", pg, ("desktop", 125, 165, 260))
    outline(img, (x0, y0, x1, y1), come(lt, ts + 0.3), GOLD, 6, 5)
    say(img, lt, [(0.4, "The Content on the Left", "index.html", SKY), (td, "Inside hero-content", '<div class="hero-content">', GOLD_HI), (th, "The h4 Tag", "a heading", SKY), (tw, "Welcome to", "the text of the heading", GREEN), (tn, "Heng Rotha", "the name", GREEN), (ts, "The span Tag", "around the name", PINK), (te, "Its Own Color and Style", "only for the name", GOLD_HI)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "Paragraph and Button", 1)
    k = come(lt, 0.0, 0.4)
    tp, tt, tb, tv, tc = (at(n, s, dur) for s in ("Tag P", "អត្ថបទ", "ប៊ូតុង", "View My Work", "ប៊ី ធី អិន"))
    b = code(img, k, page("text"), {"p": come(lt, tp), "i_": come(lt, tt), "b": come(lt, tb), "bt_": come(lt, tv), "bc": come(lt, tc)}, html=True)
    ring(img, wide(b["p"]), SKY, on(lt, tp, tt), 2, 4)
    ring(img, wide(b["p"], b["i_"]), GREEN, on(lt, tt, tb), 2, 4)
    ring(img, wide(b["b"]), SKY, on(lt, tb, tv), 2, 4)
    inline(img, GREEN, on(lt, tv, tc), b["bt_"])
    inline(img, PINK, come(lt, tc), b["bc"])
    z = ("desktop", 115, 150, 490)
    pg = live(img, lt, k, z, "raw_name", (tt + 0.4, "raw_para"), (tv + 0.4, "raw_btn"))
    outline(img, spot("raw_btn", "p", pg, z), on(lt, tt + 0.9, tb), GOLD, 2, 5)
    outline(img, spot("raw_btn", "btn", pg, z), come(lt, tv + 0.9), GOLD, 5, 5)
    say(img, lt, [(0.4, "Now the Paragraph", "under the heading", SKY), (tp, "The p Tag", "<p> ... </p>", SKY), (tt, "A Text About Us", "អត្ថបទណែនាំខ្លួន", GREEN), (tb, "The button Tag", "<button> ... </button>", SKY), (tv, "View My Work", "the text on the button", GREEN), (tc, "Class: btn", 'class="btn"', PINK)])
    finish(img)


def s13(img, lt, dur):
    n = "13"
    title(img, "The First Result", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, s, dur) for s in ("Heading", "Paragraph", "ប៊ូតុង")]
    tn, te = at(n, "ប៉ុន្តែ", dur), at(n, "ចាប់ផ្ដើម", dur)
    pg = big(img, lt, k, "raw_btn")
    for q, t, e in zip(("h4", "p", "btn"), ts, ts[1:] + [tn]):
        outline(img, spot("raw_btn", q, pg, BIG_ZOOM), on(lt, t, e), GOLD, 4, 5)
    outline(img, spot("raw_btn", "text", pg, BIG_ZOOM), come(lt, tn), PINK, 5, 6)
    side(img, lt, k, (("Heading", "small letters", GOLD_HI, ts[0]), ("Paragraph", "the lines are too close", GOLD_HI, ts[1]), ("Button", "a plain button", GOLD_HI, ts[2])), tn)
    say(img, lt, [(0.4, "Look at the Browser", "មើលលទ្ធផល", SKY), (ts[0], "The Content is There", "heading, paragraph and button", GREEN), (tn, "But It Is Not Nice Yet", "no style", PINK), (te, "Let's Style Each Element", "one by one", GOLD_HI)])
    finish(img)


# ================================================================ 14-18 the style of the content
def s14(img, lt, dur):
    n = "14"
    title(img, "The Width of the Content", 1)
    k = come(lt, 0.0, 0.4)
    ts, td, tx, tm, tv, te = (at(n, s, dur) for s in ("Hero-content", "លុប", "ចេញ។", "ម៉ាក់ វីត", "ប្រាំមួយរយ", "ដើម្បី"))
    gone = tx + 0.2
    if lt < gone + 0.35:
        ko = 1 - come(lt, gone, 0.3)
        b = code(img, k, css(*folded(1), (TEXT, M.RED)), {q: ko for q in ("p10", "v10", "p11", "v11", "p12", "v12")}, 50)
        ring(img, wide(*[b[q] for q in ("p10", "v10", "p11", "v11", "p12", "v12")]), PINK, on(lt, td, gone + 0.2), 1, 4)
    else:
        b = code(img, k, css(*folded(1), (TEXT, FINAL[TEXT])), {"p10": come(lt, tm), "v10": come(lt, tv)}, 50)
        typed(img, lt, b, TEXT, ((0, tm, tv),))
    ring(img, wide(b["s1"]), SKY, on(lt, ts, td), 4, 4)
    pg = live(img, lt, k, FULL, "raw_btn", (gone, "nobox"), (tv + 0.4, "max"))
    outline(img, spot("nobox", "text", pg, FULL), on(lt, gone + 0.7, tv + 0.4), PINK, -3, 5)
    x0, y0, x1, y1 = spot("max", "text", pg, FULL)
    km = come(lt, tv + 1.0)
    outline(img, (x0, y0, x1, y1), km, GREEN, 5, 5)
    write(img, ((x0 + x1) / 2, y1 + 42), "max 600px", mono(36), GREEN, km)
    say(img, lt, [(0.4, "Back to style.css", ".hero-content", SKY), (td, "Delete the Test Style", "color, width and height", PINK), (tm, "max-width", "the biggest width", GOLD_HI), (tv, "600px", "max-width: 600px;", GREEN), (te, "Not Wider Than 600px", "ទទឹងមិនលើសពីនេះ", GREEN)])
    finish(img)


def content(img, lt, k, r, cues, t_sel, *steps, size=44):
    """One rule of the text: code on the left, the text close up on the right. Returns the code boxes and the page area."""
    b = code(img, k, css(*folded(r), (r, FINAL[r])), opens(lt, r, cues, t_sel), size)
    ring(img, wide(b[f"s{r}"]), SKY, on(lt, t_sel, cues[0][1]), 3, 4)
    typed(img, lt, b, r, cues)
    return b, live(img, lt, k, TEXT_ZOOM, *steps)


def s15(img, lt, dur):
    n = "15"
    title(img, "Style the Heading", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tf2, tw, tw2, tm, tm2, tx = (at(n, s, dur) for s in ("Selector", "Font Size", "បី អរអ៊ីអឹម", "Font Weight", "ប្រាំមួយរយ", "Margin Bottom", "ម្ភៃ ភីកសែល", "Text Shadow"))
    b, pg = content(img, lt, k, H4, ((0, tf, tf2), (1, tw, tw2), (2, tm, tm2), (3, tx, tx + 0.7)), ts, "max", (tf2 + 0.4, "h41"), (tw2 + 0.4, "h42"), (tm2 + 0.4, "h43"), (tx + 1.0, "h44"))
    h, p = spot("h43", "h4", pg, TEXT_ZOOM), spot("h43", "p", pg, TEXT_ZOOM)
    km = on(lt, tm2 + 1.0, tx)
    shape(img, km, lambda d: d.rectangle((h[0], h[3], h[2], p[1]), fill=Q.ORANGE_Z))
    write(img, (h[2] - 10, (h[3] + p[1]) / 2), "20px", mono(20), NAVY_, km, "rm")
    outline(img, spot("max", "h4", pg, TEXT_ZOOM), on(lt, 0.5, tf2 + 0.3), GOLD, 5, 5)
    outline(img, h, come(lt, tx + 1.6), GREEN, 3, 5)
    say(img, lt, [(0.4, "The Heading", "h4", SKY), (ts, ".hero-content h4", "the h4 inside .hero-content", SKY), (tf, "font-size: 3rem", "bigger letters", GREEN), (tw, "font-weight: 600", "bold letters", GREEN), (tm, "margin-bottom: 20px", "space below", GREEN), (tx, "text-shadow", "ស្រមោលអក្សរ", GREEN)])
    finish(img)


def s16(img, lt, dur):
    n = "16"
    title(img, "The Color of the Name", 1)
    k = come(lt, 0.0, 0.4)
    tn, ts, tp, tc, tc2, tx, te = (at(n, s, dur) for s in ("Heng Rotha", "Selector", "ដើម្បីជ្រើសរើស", "Color", "Deep Sky Blue", "Text Shadow", "លេចធ្លោ"))
    b, pg = content(img, lt, k, NAME, ((0, tc, tc2), (1, tx, tx + 0.7)), ts, "h44", (tc2 + 0.4, "span1"), (tx + 1.0, "span2"))
    outline(img, spot("h44", "name", pg, TEXT_ZOOM), on(lt, tn, tc2 + 0.3), GOLD, 5, 5)
    outline(img, spot("span2", "name", pg, TEXT_ZOOM), come(lt, te), GREEN, 9, 5)
    say(img, lt, [(0.4, "The Name: Heng Rotha", "a different color", GOLD_HI), (ts, ".hero-content h4 span", "the span inside the heading", SKY), (tc, "color: deepskyblue", "the color of the letters", GREEN), (tx, "text-shadow", "a light blue shadow", GREEN), (te, "The Name Stands Out", "លេចធ្លោ", GREEN)])
    finish(img)


def s17(img, lt, dur):
    n = "17"
    title(img, "Style the Paragraph", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tf2, tl, tl2, tm, tm2 = (at(n, s, dur) for s in ("Selector", "Font Size", "មួយក្បៀសមួយ", "Line Height", "មួយក្បៀសប្រាំមួយ", "Margin Bottom", "សាមសិប"))
    b, pg = content(img, lt, k, PARA, ((0, tf, tf2), (1, tl, tl2), (2, tm, tm2)), ts, "span2", (tf2 + 0.4, "p1"), (tl2 + 0.4, "p2"), (tm2 + 0.4, "p3"))
    outline(img, spot("span2", "p", pg, TEXT_ZOOM), on(lt, 0.5, tf2 + 0.3), GOLD, 5, 5)
    outline(img, spot("p2", "p", pg, TEXT_ZOOM), on(lt, tl2 + 1.0, tm2 + 0.3), GREEN, 3, 5)
    p, q = spot("p3", "p", pg, TEXT_ZOOM), spot("p3", "btn", pg, TEXT_ZOOM)
    km = come(lt, tm2 + 1.0)
    shape(img, km, lambda d: d.rectangle((p[0], p[3], p[2], q[1]), fill=Q.ORANGE_Z))
    write(img, ((p[0] + p[2]) / 2, (p[3] + q[1]) / 2), "margin-bottom: 30px", mono(24), NAVY_, km)
    say(img, lt, [(0.4, "The Paragraph", "p", SKY), (ts, ".hero-content p", "the p inside .hero-content", SKY), (tf, "font-size: 1.1rem", "a little bigger", GREEN), (tl, "line-height: 1.6", "more space between the lines", GREEN), (tm, "margin-bottom: 30px", "space above the button", GREEN)])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "Style the Button", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tb2, tp, tp1, tp2, tr, tr2, td, td2 = (at(n, s, dur, q) for s, q in (("Class", 0), ("Background Color", 0), ("Deep Sky Blue", 0), ("Padding", 0), ("ដប់ ភីកសែល", 0), ("ម្ភៃ ភីកសែល", 0), ("Border Radius", 0), ("ម្ភៃ ភីកសែល", 1), ("Border ជា", 0), ("None", 0)))
    cues = ((0, tb, tb2), (1, tp, tp1), (2, tr, tr2), (3, td, td2))
    b = code(img, k, css(*folded(BTN), (BTN, FINAL[BTN])), opens(lt, BTN, cues, ts), 44)
    ring(img, wide(b["s5"]), SKY, on(lt, ts, tb), 3, 4)
    typed(img, lt, b, BTN, cues)
    z = ("desktop", 37, 456, 250)                            # the button, close up
    pg = live(img, lt, k, z, "p3", (tb2 + 0.4, "btn1"), (tp1 + 0.4, "btn2"), (tr2 + 0.4, "btn3"), (td2 + 0.4, "btn4"))
    x0, y0, x1, y1 = spot("btn2", "btn", pg, z)
    u = (pg[2] - pg[0]) / 250
    kv, kh = on(lt, tp1 + 0.9, tr), on(lt, tp2 + 0.3, tr)
    shape(img, kv, lambda d: (d.rectangle((x0, y0, x1, y0 + 12 * u), fill=Q.ORANGE_Z), d.rectangle((x0, y1 - 12 * u, x1, y1), fill=Q.ORANGE_Z)))
    shape(img, kh, lambda d: (d.rectangle((x0, y0 + 12 * u, x0 + 22 * u, y1 - 12 * u), fill=(255, 240, 160, 200)), d.rectangle((x1 - 22 * u, y0 + 12 * u, x1, y1 - 12 * u), fill=(255, 240, 160, 200))))
    write(img, ((x0 + x1) / 2, y0 - 34), "10px top and bottom", mono(32), GOLD_HI, kv)
    write(img, ((x0 + x1) / 2, y1 + 38), "20px left and right", mono(32), GOLD_HI, kh)
    say(img, lt, [(0.4, "The Button", ".btn", SKY), (tb, "background-color: deepskyblue", "the color of the button", GREEN), (tp, "padding: 10px 20px", "space inside the button", GREEN), (tr, "border-radius: 20px", "round corners", GREEN), (td, "border: none", "no border", GREEN)])
    finish(img)


# ================================================================ 19-21 the profile image
def s19(img, lt, dur):
    n = "19"
    title(img, "The Profile Image", 1)
    k = come(lt, 0.0, 0.4)
    td, ti, ts, tp, tf, ta, tt = (at(n, s, dur) for s in ("Div", "Tag Image", "អេស អរ ស៊ី", "Path", "Folder Image", "Attribute អាល់", "ដើម្បី"))
    b = code(img, k, page("img"), {"im": come(lt, ti), "src": come(lt, ts), "alt": come(lt, ta)}, html=True)
    inline(img, GOLD, on(lt, td, ti), b["c2"])
    ring(img, wide(b["im"]), SKY, on(lt, ti, ts), 2, 4)
    inline(img, GREEN, on(lt, ts, ta), b["src"])
    inline(img, PINK, come(lt, ta), b["alt"])
    pg = live(img, lt, k, PHOTO_ZOOM, "btn4", (tf + 0.4, "img"))
    outline(img, spot("btn4", "photo", pg, PHOTO_ZOOM), on(lt, td, tf + 0.3), GOLD, 5, 6)
    say(img, lt, [(0.4, "Now the Right Side", "the profile image", SKY), (td, "Inside img-profile", '<div class="img-profile">', GOLD_HI), (ti, "The img Tag", "<img>", SKY), (ts, "src", "where the image is", GREEN), (tf, "Image/img-profile.jpg", "in the folder Image", GREEN), (ta, "alt", 'alt="Profile picture"', PINK), (tt, "It Describes the Image", "ពណ៌នាអំពីរូបភាព", GOLD_HI)])
    finish(img)


def s20(img, lt, dur):
    n = "20"
    title(img, "A Round Frame", 1)
    k = come(lt, 0.0, 0.4)
    td, tr, tr2, tb, tb2, to, te = (at(n, s, dur) for s in ("លុប", "Border Radius", "ហាសិប", "Border ប្រាំ", "Solid", "Overflow Hidden", "ដើម្បីលាក់"))
    gone = tr - 0.6
    if lt < gone:
        b = code(img, k, css(*folded(PHOTO), (PHOTO, M.BLUE)), {q: 1 - come(lt, gone - 0.35, 0.3) for q in ("p60", "v60")}, 40)
        ring(img, wide(b["p60"], b["v60"]), PINK, on(lt, td, gone - 0.1), 1, 4)
    else:
        cues = ((2, tr, tr2), (3, tb, tb2), (4, to, to + 0.6))
        b = code(img, k, css(*folded(PHOTO), (PHOTO, FINAL[PHOTO])), opens(lt, PHOTO, cues), 40)
        typed(img, lt, b, PHOTO, cues)
    pg = live(img, lt, k, PHOTO_ZOOM, "img", (gone, "photo2"), (tr2 + 0.4, "photo3"), (tb2 + 0.4, "photo4"), (to + 0.9, "photo5"))
    x0, y0, x1, y1 = spot("photo5", "photo", pg, PHOTO_ZOOM)
    shape(img, on(lt, tr2 + 0.9, to + 0.9), lambda d: d.ellipse((x0, y0, x1, y1), outline=GOLD + (255,), width=6))
    txt(img, ((x0 + x1) / 2, y1 + 34), "the image still sticks out", 34, WHITE, on(lt, tr2 + 0.9, to + 0.6))
    say(img, lt, [(0.4, "Back to style.css", ".img-profile", SKY), (td, "Delete the Blue Color", "the test color", PINK), (tr, "border-radius: 50%", "a round box", GREEN), (tb, "border: 5px solid", "a light blue line around it", GREEN), (to, "overflow: hidden", "hide what is outside the circle", GREEN)])
    finish(img)


def s21(img, lt, dur):
    n = "21"
    title(img, "Fit the Image", 1)
    k = come(lt, 0.0, 0.4)
    tn, ts, tw, th, tv, to, tc, te = (at(n, s, dur) for s in ("មិនទាន់សម", "Selector", "វីត", "ហៃ", "មួយរយភាគរយ", "Object Fit", "Cover", "ដោយមិនខូច"))
    b = code(img, k, css(*folded(IMG), (IMG, FINAL[IMG])), opens(lt, IMG, ((0, tw, tv), (1, th, tv + 0.2), (2, to, tc)), ts), 40)
    ring(img, wide(b["s7"]), SKY, on(lt, ts, tw), 3, 4)
    ring(img, wide(b["p70"], b["p71"]), GOLD, on(lt, tw, tv), 1, 4)
    ring(img, wide(*[b[q] for q in ("p70", "v70", "p71", "v71")]), GREEN, on(lt, tv, to), 1, 4)
    typed(img, lt, b, IMG, ((2, to, tc),))
    pg = live(img, lt, k, PHOTO_ZOOM, "photo5", (tv + 0.4, "fit2"), (tc + 0.4, "fit3"))
    x0, y0, x1, y1 = spot("photo5", "photo", pg, PHOTO_ZOOM)
    c = ((x0 + x1) / 2, y1 + 34)
    for s, col, q in (("the image does not fit", WHITE, on(lt, tn, tv + 0.3)), ("full, but too thin", WHITE, on(lt, tv + 1.0, tc + 0.3)), ("a perfect fit", GREEN, come(lt, tc + 1.0))):
        txt(img, c, s, 36, col, q)
    say(img, lt, [(0.4, "Look at the Image", "inside the circle", SKY), (tn, "It Does Not Fit Yet", "មិនទាន់សមនឹងស៊ុម", PINK), (ts, ".img-profile img", "the image inside the frame", SKY), (tw, "width and height: 100%", "as big as the frame", GREEN), (to, "object-fit: cover", "fill the frame", GREEN), (te, "The Shape is Not Changed", "មិនខូចទ្រង់ទ្រាយ", GREEN)])
    finish(img)


# ================================================================ 22-24 result, summary, end
def s22(img, lt, dur):
    n = "22"
    title(img, "The Final Result", 1)
    k = come(lt, 0.0, 0.4)
    tb, tc, tp, td = (at(n, s, dur) for s in ("Background", "Content", "រូបភាព ប្រូហ្វាល់", "Design"))
    pg = big(img, lt, k, "fit3")
    outline(img, (pg[0] + 8, pg[1] + 8, pg[2] - 8, pg[3] - 8), on(lt, tb, tc), SKY, 0)
    outline(img, spot("fit3", "text", pg, BIG_ZOOM), on(lt, tc, tp), GOLD, 12)
    outline(img, spot("fit3", "photo", pg, BIG_ZOOM), on(lt, tp, td), GREEN, 8, 6, 40)
    outline(img, BIG, come(lt, td), GREEN, 6, 6, 32)
    items = (("Background Image", "dark and full size", SKY, tb), ("Content", "heading, text, button", GOLD_HI, tc), ("Profile Image", "round, on the right", GREEN, tp))
    side(img, lt, k, items, td)
    for i, (*_, t) in enumerate(items):
        sign(img, 1808, 263 + i * 208, 28, "ok", come(lt, t + 0.3))
    say(img, lt, [(0.4, "Back to the Browser", "លទ្ធផលចុងក្រោយ", SKY), (tb, "Our Hero Section", "background, content, image", GOLD_HI), (td, "The Same as Our Design", "ដូច Design ដែលយើងចង់បាន", GREEN)])
    finish(img)


CHECK = (("HTML Structure", "<section> + 2 <div>", "អេច ធី អឹម អិល"), ("Flexbox Layout", "display: flex;", "Flexbox"), ("Background Image", "background: url( ... );", "Background Image"), ("Linear Gradient", "a dark layer", "លីនៀរ Gradient"),
         ("Text Styling", "heading and paragraph", "Heading"), ("Button Styling", ".btn", "ប៊ូតុង"), ("Round Profile Image", "border-radius: 50%;", "រូបភាព ប្រូហ្វាល់"))


def s23(img, lt, dur):
    n = "23"
    title(img, "What We Learned", 1)
    k = come(lt, 0.0, 0.4)
    ts, te = [at(n, q, dur) for *_, q in CHECK], dur - HOLDS[n] - PAD
    for i, ((s, sm, _), t) in enumerate(zip(CHECK, ts)):
        y, kk = 212 + i * 88, max(0.35 * k, come(lt, t))
        lit = t <= lt < (ts + [te])[i + 1]
        card(img, (60, y, 1100, y + 80), kk, GOLD if lit else WHITE, glow=1.0 if lit else 0.0, r=24)
        sign(img, 108, y + 40, 25, "ok", come(lt, t + 0.2))
        txt(img, (158, y + 40), s, 38, GOLD_HI if lit else WHITE, kk, "lm")
        write(img, (1072, y + 40), sm, mono(26), SOFT, kk, "rm")
    box = (1140, 300, 1860, 768)
    browser(img, box, k, lambda w, h: shot("fit3", w, h))
    outline(img, box, come(lt, te), GREEN, 6, 6, 32)
    say(img, lt, [(0.4, "Summary", "សរុប", SKY), (ts[1], "Layout", "left and right", GOLD_HI), (ts[2], "Background", "image + dark layer", GOLD_HI), (ts[4], "Style of the Content", "text, button and image", GOLD_HI), (te, "Hero Section: Done", "HTML + CSS", GREEN)])
    finish(img)


def s24(img, lt, dur):
    n = "24"
    th, tt, tm, tk, te = at(n, "នៅក្នុងវីដេអូបន្ទាប់", dur), at(n, "Tablet", dur), at(n, "Mobile", dur), at(n, "សូមអរគុណ", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Next Video: Responsive Design" if lt >= th else "Hero Section: Done", out * (come(lt, th, 0.35) if lt >= th else 1 - come(lt, th - 0.3, 0.25)))
        a = ease_io(seg(lt, th, th + 0.8))
        x0, w0 = 330 - 270 * a, 1260 - 160 * a               # the browser moves left and makes room for the two devices
        h0 = min(611, w0 * 0.5625 + 65)
        box = (int(x0), int(215 + (611 - h0) / 2), int(x0 + w0), int(215 + (611 + h0) / 2))
        browser(img, box, k, lambda w, h: shot("fit3", w, h, "desktop", 0, max(0, 405 - 720 * h / w), 1440))
        for x, w, h, view, s, t in ((1215, 330, 443, "tablet", "Tablet", tt), (1605, 235, 508, "mobile", "Mobile", tm)):
            q = come(lt, t)
            y = 770 - h
            device(img, x, y, w, h, Q.shot(view, "after", w, h), a * k, lt >= t, q)
            if q < 1:
                txt(img, (x + w / 2, y + h / 2), "?", 110, SOFT, 0.7 * (1 - q) * a * k)
            txt(img, (x + w / 2, 816), s, 36, GOLD_HI if lt >= t else SOFT, a * k)
        for t, e, s, sm in ((0.4, th, "Hero Section: Done", "HTML + CSS"), (th, tk, "Next: Responsive Design", "for Tablet and Mobile"), (tk, None, "Thank You for Watching", "សូមអរគុណ")):
            pair(img, 960, 890, s, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
