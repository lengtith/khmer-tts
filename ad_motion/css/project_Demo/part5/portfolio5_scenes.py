"""Portfolio project, part 5: the About Section on tablet and mobile (Seksaa Tech): motion style 1 `clean`, helpers from parts 1 to 3.
16:9 only. One function per script line, s00..s09. Screen text is English (few small Khmer lines).
Every web page is a real browser picture (make_assets.py -> assets/site); the code and its line numbers are read from
css/simple_project/styles.css. y = 0 of a page is the top of the About Section, so y < 0 shows the end of the Hero Section.
"""
import functools, importlib.util, json, pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "part2"), str(D.parent / "part3"), str(D.parent / "part1")]
import portfolio2_scenes as T  # noqa: E402
from portfolio2_scenes import (P, Q, S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, L4, NAVY_, LEFT, RIGHT, LEAD, PAD,  # noqa: E402,F401
                               background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card, title, say,
                               sign, shape, ease_io, seg, on, browser, vscode, panel, fades, outline, wide, editor, device)

_s = importlib.util.spec_from_file_location("part5_assets", D / "make_assets.py")      # parts 2 to 4 have one too
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
SITE = D / "assets" / "site"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"01": 1.2, "02": 1.4, "03": 1.4, "04": 1.4, "05": 1.2, "06": 1.8, "07": 2.0, "08": 1.6, "09": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
TABS = ("index.html", "styles.css")
W = {v: q[0] for v, q in M.VIEWS.items()}
U = Q.U                                                      # px per CSS px of the window that is resized
INFO = Q.INFO
BLUE = (120, 200, 255, 165)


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


@functools.lru_cache(maxsize=24)
def page(view, state, w):
    im = Image.open(SITE / f"{view}_{state}.png").convert("RGBA")
    return im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)


def shot(view, state, w, h, y=0.0):
    """w x h px of the page, from y CSS px under the top of the About Section."""
    im = page(view, state, w)
    top = round((boxes()[f"{view}_{state}"]["top"] + y) * w / W[view])
    out = Image.new("RGBA", (int(w), int(h)), (25, 25, 112, 255))
    out.paste(im.crop((0, top, int(w), min(im.height, top + int(h)))), (0, 0))
    return out


def last(view, state, w, h):
    """Scroll position with the end of the section at the bottom of a w x h screen."""
    return boxes()[f"{view}_{state}"]["sec"][3] - h * W[view] / w


def spot(view, state, name, scr, y=0.0):
    """Where a part of the page is on the canvas, cut to the screen scr = (x, y, w, h). name: a part or a list of parts."""
    X, Y, w, h = scr
    u = w / W[view]
    b = boxes()[f"{view}_{state}"]
    a, t, c, d = union([b[q] for q in ([name] if isinstance(name, str) else name)])
    fx, fy = lambda v: min(max(X + v * u, X), X + w), lambda v: min(max(Y + (v - y) * u, Y), Y + h)
    return fx(a), fy(t), fx(c), fy(d)


def mark(img, b, k, col, pad=5, w=5, r=14):
    """Outline of a part, only while enough of it is on the screen."""
    if b[3] - b[1] > 12 and b[2] - b[0] > 4:
        outline(img, b, k, col, pad, w, r)


TEXT = ["h4", "p"]


@functools.lru_cache(maxsize=24)
def drag_pic(state, css_w):
    im = Image.open(SITE / f"drag_{state}_{css_w}.png").convert("RGBA")
    return im.resize((round(im.width * U), round(im.height * U)), Image.LANCZOS)


def resized(img, x, y, css_w, state, k, grab=1.0):
    """The browser window at css_w CSS px, with the mouse on its right edge."""
    ww = int(css_w * U)
    im = drag_pic(state, min(M.DRAG, key=lambda v: (v < css_w - 0.01, v)))      # the first picture that is not narrower
    box = (x, y, x + ww + 6, y + 65 + im.height)
    crop = lambda w, h: im.crop((0, 0, w, h))
    if ww > 570:
        browser(img, box, k, crop)
    else:
        pg = P.C.window(img, box, k, "127.0.0.1:5500" if ww > 370 else None)
        L4.put(img, pg, crop(*L4.room(pg)), k)
    P.mouse(img, lambda a, b: (a, b), (box[2] - 4, y + 400), k * grab, down=grab > 0.9)


def zone(img, b, k, s="", size=30, col=None):
    """A space on the page (padding, gap)."""
    if b[3] - b[1] > 1 and b[2] - b[0] > 1:
        shape(img, k, lambda d: d.rectangle(b, fill=col or Q.ORANGE_Z))
        if s:
            write(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), s, mono(size), NAVY_, k)


def facts(img, lt, k, items, end, y0=415, step=139, h=127, size=46):
    """Panels on the right: (big, small, sign, colour, time)."""
    ts = [i[4] for i in items] + [end]
    for i, (big, sm, kind, col, t) in enumerate(items):
        y = y0 + i * step
        panel(img, (1090, y, 1860, y + h), max(0.35 * k, come(lt, t)), t <= lt < ts[i + 1], col, big, sm, size)
        if kind:
            sign(img, 1800, y + h / 2, 32, kind, come(lt, t + 0.3))


# ---------------------------------------------------------------- code
SEC, CON, INF, CRD = range(4)
LINE0 = len(M.BASE.splitlines()) + 2                         # /* tablet and mobile phone */
NOTE0 = LINE0 + len(M.OLD.splitlines())                      # /* about section */


def media(upto, fold=(), hero=False):
    """The @media block with the About rules 0..upto. hero=False: the Hero rules are scrolled away and VS Code keeps the
    @media line at the top. Parts: top m cond open note close s<r> p<r><j> v<r><j> e<r>."""
    out, nums = [[("m", "@media ", PINK), ("cond", "(max-width: 1023px)", GREEN), ("open", " {", SOFT)]], [LINE0 + 1]
    if hero:
        out.insert(0, [("top", "/* tablet and mobile phone */", P.GRAY)]); nums.insert(0, LINE0)
        ln = LINE0 + 2
        for sel, decl in M.HERO_RULES:
            out.append([("hero", "  " + sel, SKY), ("hero", " { ... }", SOFT)]); nums.append(ln)
            ln += len(decl) + 2
    ln = NOTE0
    out.append([("note", "  /* about section */", P.GRAY)]); nums.append(ln)
    ln += 1
    for r, (sel, decl) in enumerate(M.RULES[:upto + 1]):
        if r in fold:
            out.append([(f"s{r}", "  " + sel, SKY), (f"s{r}", " { ... }", SOFT)]); nums.append(ln)
        else:
            for j, q in enumerate(P.rule(sel, decl, r)):
                out.append([(q[0][0], "  " + q[0][1], q[0][2])] + q[1:]); nums.append(ln + j)
        ln += len(decl) + 2
    return out + [[("close", "}", SOFT)]], nums + [ln]


def code(img, k, rows, a=None, size=38):              # 38: room for three-digit line numbers
    area, _ = vscode(img, LEFT, k, tabs=TABS, active=1)
    return editor(img, area, k, *rows, size, a)


def steps(img, lt, b, *items, end=None):
    """Rings that follow the voice: (part, time of the name, time of the value); gold = the name, green = name and value."""
    for i, (q, t, t2) in enumerate(items):
        e = items[i + 1][1] if i + 1 < len(items) else end
        ring(img, b["p" + q], GOLD, on(lt, t, t2), 2, 4)
        ring(img, wide(b["p" + q], b["v" + q]), GREEN, on(lt, t2, e), 1, 4)


# ================================================================ 00-02 the idea
def s00(img, lt, dur):
    """The About Section on a desktop is on screen from frame 0; the tablet and the phone switch on at "Responsive"."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 5", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Responsive About Section", 88, WHITE)
    txt(img, (S.W / 2, 280), "for Tablet and Mobile Phone", 50, GOLD_HI)
    tr, tp, tc, td = (at(n, s, dur) for s in ("Responsive", "រូបភាព", "Content", "Card"))
    pg, _ = browser(img, (60, 350, 1110, 1000), 1, lambda w, h: shot("desktop", "after", w, h, last("desktop", "after", w, h)))
    scr = (pg[0], pg[1], pg[2] - pg[0], pg[3] - pg[1])
    y = last("desktop", "after", scr[2], scr[3])
    mark(img, spot("desktop", "after", "img", scr, y), come(lt, tp), GREEN, 8)
    mark(img, spot("desktop", "after", TEXT, scr, y), come(lt, tc), GOLD, 6)
    mark(img, spot("desktop", "after", "info", scr, y), come(lt, td), PINK, 7)
    for x, w, h, view, s, t in ((1180, 340, 456, "tablet", "Tablet", tr), (1590, 240, 519, "mobile", "Mobile Phone", tr + 0.4)):
        yy, q = 940 - h, come(lt, t)
        device(img, x, yy, w, h, shot(view, "after", w, h), 1, lt >= t, q)
        if q < 1:
            txt(img, (x + w / 2, yy + h / 2), "?", 110, SOFT, 0.7 * (1 - q))
        txt(img, (x + w / 2, 988), s, 36, GOLD_HI if lt >= t else SOFT)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "The Design We Want", 1)
    k = come(lt, 0.0, 0.4)
    tt, tm, tp, tc, td, tf = (at(n, s, dur) for s in ("Tablet", "Mobile Phone", "រូបភាព", "Content", "Card", "Card នីមួយៗ"))
    for v, x, y, w, h, t in (("tablet", 90, 225, 420, 563, tt), ("mobile", 580, 225, 260, 563, tm)):
        end = last(v, "after", w, h)
        sc = min(0, end) + (end - min(0, end)) * ease_io(seg(lt, td - 0.5, td + 0.9))      # scroll down to the cards
        device(img, x, y, w, h, shot(v, "after", w, h, sc), max(0.6 * k, come(lt, t)), t <= lt < (tm if v == "tablet" else tp))
        scr = (x, y, w, h)
        mark(img, spot(v, "after", "img", scr, sc), on(lt, tp, td - 0.4), GREEN)
        mark(img, spot(v, "after", TEXT, scr, sc), on(lt, tc, td - 0.4), GOLD)
        for i in (1, 2, 3):
            mark(img, spot(v, "after", f"card{i}", scr, sc), come(lt, td + 0.9 + 0.15 * i), PINK, 1, 4)
    facts(img, lt, k, (("Image", "at the top", "", GREEN, tp), ("Content", "below the image, centered", "", GOLD_HI, tc), ("3 Cards", "one card in each row", "", PINK, td)), dur + 9, 215, 207, 195, 60)
    say(img, lt, [(0.4, "First, Look at the Design", "គំរូ Design", SKY), (tt, "Tablet and Mobile Phone", "small screens", GOLD_HI), (tp, "The Image Goes to the Top", "រូបភាពនៅខាងលើ", GREEN), (tc, "The Content Goes Below", "centered", GOLD_HI), (td, "The Cards Make a Column", "Experience, Projects, Client", PINK), (tf, "Each Card is Full Width", "លាតពេញទទឹង", PINK)])
    finish(img)


def s02(img, lt, dur):
    """The real window is made smaller; then the tablet and the phone page, closer."""
    n = "02"
    title(img, "The Problem on a Small Screen", 1)
    k = come(lt, 0.0, 0.4)
    tt, tm, tl, tp, tc, tw = (at(n, s, dur, q) for s, q in (("Tablet", 0), ("Mobile Phone", 0), ("យើងឃើញថា", 0), ("រូបភាព", 1), ("Card", 1), ("CSS", 0)))
    css_w = Q.widths(lt, 1440, (tt - 0.9, 1.1, 825), (tm, 1.1, 390))
    gone = come(lt, tl, 0.4)
    if gone < 1:
        resized(img, 60, 215, css_w, "before", k * (1 - gone))
    Q.readout(img, INFO, k, css_w)
    for v, x, w, s in (("tablet", 90, 560, "Tablet: 820px"), ("mobile", 740, 260, "Mobile: 390px")):
        y, h = 230, 530
        sc = last(v, "before", w, h)
        scr = (x, y, w, h)
        device(img, x, y, w, h, shot(v, "before", w, h, sc), gone)
        txt(img, (x + w / 2, 808), s, 34, SOFT, gone, weight="Medium")
        b = spot(v, "before", "img", scr, sc)
        if v == "tablet":
            mark(img, b, on(lt, tp, tw), PINK, 8)
        else:                                                # 0px: nothing is left of the image
            m = (x + 34, (b[1] + b[3]) / 2)
            shape(img, on(lt, tp, tw), lambda d: d.ellipse((m[0] - 28, m[1] - 28, m[0] + 28, m[1] + 28), outline=PINK + (255,), width=5))
            write(img, m, "?", mono(34), PINK, on(lt, tp, tw))
        mark(img, spot(v, "before", "info", scr, sc), on(lt, tc, tw), PINK, 0 if v == "mobile" else 6)
    facts(img, lt, k, (("Image", "too small: 168px, then 0px", "no", PINK, tp), ("3 Cards", "squeezed in one row", "no", PINK, tc), ("We Need CSS", "to make it responsive", "ok", GREEN, tw)), dur + 9)
    say(img, lt, [(0.4, "Make the Browser Smaller", "ទាញ Browser ឱ្យតូច", SKY), (tt, "Tablet Size", "the image and the text stay side by side", GOLD_HI), (tm, "Mobile Phone Size", "390px wide", GOLD_HI), (tl, "The Layout is Not Right", "មិនទាន់ត្រឹមត្រូវ", PINK), (tw, "Write CSS for Small Screens", "Responsive Design", GREEN)])
    finish(img)


# ================================================================ 03-06 the code
def s03(img, lt, dur):
    n = "03"
    title(img, "Padding for the Section", 1)
    k = come(lt, 0.0, 0.4)
    tf, ta, tw, tc, ts, tp, t6, t5 = (at(n, s, dur, q) for s, q in (("ហ្វាល់", 0), ("អែត Media", 0), ("ម៉ាក់ វីត", 0), ("Comment", 0), ("Class", 0), ("Padding", 0), ("ហុកសិប", 0), ("ប្រាំភាគរយ", 0)))
    b = code(img, k, media(SEC, hero=True), {"note": come(lt, tc), "s0": come(lt, ts), "e0": come(lt, ts), "p00": come(lt, tp), "v00": come(lt, t6)})
    ring(img, b["m"], PINK, on(lt, ta, tw), 3, 4)
    ring(img, b["cond"], GREEN, on(lt, tw, tc), 3, 4)
    ring(img, b["note"], SKY, on(lt, tc, ts), 2, 4)
    ring(img, b["s0"], SKY, on(lt, ts, tp), 2, 4)
    steps(img, lt, b, ("00", tp, t6))
    pg, _ = browser(img, RIGHT, k, lambda w, h: fades(lt, lambda s: shot("tablet", s, w, h), "before", (t6 + 0.4, "pad")))
    scr = (pg[0], pg[1], pg[2] - pg[0], pg[3] - pg[1])
    x0, y0, x1, y1 = spot("tablet", "pad", "sec", scr)
    u = scr[2] / 820
    for q in ((x0, y0, x1, y0 + 60 * u), (x0, y1 - 60 * u, x1, y1)):
        zone(img, q, come(lt, t6 + 0.9), "60px", 32)
    for q in ((x0, y0 + 60 * u, x0 + 41 * u, y1 - 60 * u), (x1 - 41 * u, y0 + 60 * u, x1, y1 - 60 * u)):
        zone(img, q, come(lt, t5), col=BLUE)
    write(img, (x0 + 41 * u + 10, y1 - 90 * u), "5%", mono(34), SKY, come(lt, t5), "lm")
    say(img, lt, [(0.4, "Open styles.css", "ហ្វាល់ CSS", SKY), (ta, "Inside @media", "max-width: 1023px", PINK), (tc, "A Comment", "/* about section */", SKY), (ts, ".about-section", "the class of the section", SKY), (tp, "padding", "space inside the section", GOLD_HI), (t6, "60px: Top and Bottom", "ខាងលើ និងខាងក្រោម", GREEN), (t5, "5%: Left and Right", "ខាងឆ្វេង និងខាងស្ដាំ", GREEN)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "Image on Top, Content Below", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tv, tx, tx2, tg, tg2 = (at(n, s, dur) for s in ("Class", "Flex Direction", "Column", "Text Align", "Center", "Gap", "សែសិប"))
    b = code(img, k, media(CON, (SEC,)), {"s1": come(lt, ts), "e1": come(lt, ts), "p10": come(lt, tf), "v10": come(lt, tv), "p11": come(lt, tx), "v11": come(lt, tx2), "p12": come(lt, tg), "v12": come(lt, tg2)})
    ring(img, b["s1"], SKY, on(lt, ts, tf), 3, 4)
    steps(img, lt, b, ("10", tf, tv), ("11", tx, tx2), ("12", tg, tg2))
    y = 45
    pg, _ = browser(img, RIGHT, k, lambda w, h: fades(lt, lambda s: shot("tablet", s, w, h, y), "pad", (tv + 0.4, "col"), (tx2 + 0.3, "text"), (tg2 + 0.3, "stack")))
    scr = (pg[0], pg[1], pg[2] - pg[0], pg[3] - pg[1])
    mark(img, spot("tablet", "col", "img", scr, y), on(lt, tv + 1.0, tx), GREEN)
    mark(img, spot("tablet", "col", "right", scr, y), on(lt, tv + 1.3, tx), GOLD, 2)
    mark(img, spot("tablet", "text", TEXT, scr, y), on(lt, tx2 + 0.9, tg), GREEN, 3)
    for s, kk in (("text", on(lt, tg, tg2 + 0.3)), ("stack", come(lt, tg2 + 0.9))):
        i, c = spot("tablet", s, "img", scr, y), spot("tablet", s, "right", scr, y)
        zone(img, (c[0], i[3], c[2], c[1]), kk, "40px" if s == "stack" else "80px")
    say(img, lt, [(0.4, "Still Inside @media", "{ ... }", PINK), (ts, ".about-container", "the box around the image and the content", SKY), (tf, "flex-direction", "the direction of the items", GOLD_HI), (tv, "column", "ពីលើចុះក្រោម", GREEN), (tx, "text-align: center", "អក្សរនៅចំកណ្ដាល", GREEN), (tg, "gap: 40px", "space between the image and the content", GREEN)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "The First Result", 1)
    k = come(lt, 0.0, 0.4)
    tp, tc, td, tj, tf, te = (at(n, s, dur) for s in ("រូបភាព", "Content", "Card", "ជួរឈរ", "មួយរយភាគរយ", "ដូចនៅក្នុង"))
    y, w, h = 230, 262, 541
    down = ease_io(seg(lt, td - 0.4, td + 0.7))
    for x, s, state, kk in ((100, "Now", "stack", k), (560, "Our Design", "after", max(0.3 * k, come(lt, tj)))):
        sc = max(0.0, last("mobile", state, w, h)) * down
        scr = (x, y, w, h)
        device(img, x, y, w, h, shot("mobile", state, w, h, sc), kk, state == "after" and lt >= tj)
        txt(img, (x + w / 2, 808), s, 38, GOLD_HI if state == "after" else WHITE, kk)
        if state == "stack":
            mark(img, spot("mobile", state, "img", scr, sc), on(lt, tp, td - 0.3), GREEN)
            mark(img, spot("mobile", state, TEXT, scr, sc), on(lt, tc, td - 0.3), GREEN, 2)
            mark(img, spot("mobile", state, "info", scr, sc), come(lt, td + 0.4), PINK, 2)
        else:
            for i in (1, 2, 3):
                mark(img, spot("mobile", state, f"card{i}", scr, sc), come(lt, tj + 0.4 + 0.15 * i), GREEN, 1, 4)
    P.C.H.arrow(img, (425, 500), (510, 500), come(lt, tj), GOLD, 9)
    facts(img, lt, k, (("Image", "on top", "ok", GREEN, tp), ("About Me", "below the image", "ok", GREEN, tc), ("3 Cards", "still in one row", "no", PINK, td), ("What We Want", "a column, each card 100% wide", "", GOLD_HI, tj)), dur + 9, 215, 155, 143, 48)
    say(img, lt, [(0.4, "Look at the Browser", "មើលលទ្ធផល", SKY), (tp, "The Image is on Top", "រូបភាពនៅខាងលើ", GREEN), (tc, "About Me is Below", "heading and text", GREEN), (td, "The Cards are Not Right Yet", "they do not fit the screen", PINK), (tj, "We Want a Column", "តម្រៀបជាជួរឈរ", GOLD_HI), (tf, "100% Wide", "one card in each row", GOLD_HI)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Cards in a Column", 1)
    k = come(lt, 0.0, 0.4)
    ts, tw, tw2, tj, tj2, tg, tg2, tc, tm, te = (at(n, s, dur, q) for s, q in (("Class Card-info", 0), ("Flex Wrap", 0), ("Wrap", 1), ("Justify Content", 0), ("Center", 0), ("Gap", 0), ("ដប់ប្រាំ", 0), ("Class Card", 1), ("មីន វីត", 0), ("លាតពេញ", 0)))
    b = code(img, k, media(CRD, (SEC, CON)), {"s2": come(lt, ts), "e2": come(lt, ts), "p20": come(lt, tw), "v20": come(lt, tw2), "p21": come(lt, tj), "v21": come(lt, tj2), "p22": come(lt, tg), "v22": come(lt, tg2),
                                               "s3": come(lt, tc), "e3": come(lt, tc), "p30": come(lt, tm), "v30": come(lt, tm + 0.5)})
    ring(img, b["s2"], SKY, on(lt, ts, tw), 2, 4)
    steps(img, lt, b, ("20", tw, tw2), ("21", tj, tj2), ("22", tg, tg2), end=tc)
    ring(img, b["s3"], SKY, on(lt, tc, tm), 2, 4)
    steps(img, lt, b, ("30", tm, tm + 0.5))
    x, y, w, h, sc = 1335, 235, 410, 571, 556                # the phone page, close to the cards
    scr = (x, y, w, h)
    device(img, x, y, w, h, fades(lt, lambda s: shot("mobile", s, w, h, sc), "stack", (tw2 + 0.4, "wrap"), (tg2 + 0.3, "gap"), (tm + 0.9, "after")), k, lt >= te)
    mark(img, spot("mobile", "stack", "info", scr, sc), on(lt, ts, tw2 + 0.3), PINK, 0)
    mark(img, spot("mobile", "wrap", "card3", scr, sc), on(lt, tw2 + 1.0, tj), GREEN, 2)
    mark(img, spot("mobile", "wrap", "info", scr, sc), on(lt, tj2, tg), GREEN, 5)
    g = [spot("mobile", "gap", f"card{i}", scr, sc) for i in (1, 2, 3)]
    kk = on(lt, tg2 + 0.8, tm + 0.7)
    zone(img, (g[0][2], g[0][1], g[1][0], g[0][3]), kk)
    zone(img, (g[2][0], g[0][3], g[2][2], g[2][1]), kk)
    for i in (1, 2, 3):
        mark(img, spot("mobile", "after", f"card{i}", scr, sc), come(lt, tm + 1.4 + 0.2 * i), GREEN, 0)
    say(img, lt, [(0.4, "Back to styles.css", "inside @media", PINK), (ts, ".card-info", "the box around the cards", SKY), (tw, "flex-wrap: wrap", "a card can go to the next line", GREEN), (tj, "justify-content: center", "នៅចំកណ្ដាល", GREEN), (tg, "gap: 15px", "space between the cards", GREEN), (tc, ".card", "the class of each card", SKY), (tm, "min-width: 100%", "one card fills the row", GREEN)])
    finish(img)


# ================================================================ 07-09 result, summary, end
def s07(img, lt, dur):
    """The real window again, now with the new CSS; then the phone page scrolls from the image to the cards."""
    n = "07"
    title(img, "The Final Result", 1)
    k = come(lt, 0.0, 0.4)
    tt, tm, tp, tx, tc, te = (at(n, s, dur) for s in ("Tablet", "Mobile Phone", "រូបភាព", "About Me", "Card", "យ៉ាងស្អាត"))
    css_w = Q.widths(lt, 1440, (tt - 0.9, 1.1, 825), (tm, 1.0, 390))
    resized(img, 60, 215, css_w, "after", k, 1 - come(lt, tp - 0.2, 0.3))
    Q.readout(img, INFO, k, css_w, True)
    kz = come(lt, tm + 1.0)
    if kz > 0:                                               # the phone page, bigger, with its scroll
        x, y, w, h = 480, 215, 440, 611
        sc = 0.0
        for t, v in ((tx - 0.5, 235.0), (tc - 0.5, 567.0)):
            sc += (v - sc) * ease_io(seg(lt, t, t + (1.0 if v < 300 else 1.8)))
        L4.paste_alpha(img, shot("mobile", "after", w, h, sc), (x, y), float(kz))
        outline(img, (x, y, x + w, y + h), kz, SOFT, 3, 4, 10)
        scr = (x, y, w, h)
        mark(img, spot("mobile", "after", "img", scr, sc), on(lt, tp, tx - 0.4), GREEN, 0)
        mark(img, spot("mobile", "after", TEXT, scr, sc), on(lt, tx + 0.4, tc - 0.4), GOLD, 0)
        for i in (1, 2, 3):
            mark(img, spot("mobile", "after", f"card{i}", scr, sc), come(lt, tc + 0.9 + 0.2 * i), PINK, 0)
    facts(img, lt, k, (("Image", "on top", "ok", GREEN, tp), ("About Me", "centered text", "ok", GOLD_HI, tx), ("3 Cards", "a column, full width", "ok", PINK, tc)), dur + 9)
    say(img, lt, [(0.4, "Back to the Browser", "លទ្ធផលចុងក្រោយ", SKY), (tt, "Tablet and Mobile Phone", "@media changes the layout", GOLD_HI), (tp, "The Image is on Top", "រូបភាពនៅខាងលើ", GREEN), (tx, "The Text is Centered", "អត្ថបទនៅចំកណ្ដាល", GOLD_HI), (tc, "The Cards Make a Column", "Experience, Projects, Client", PINK), (te + 0.6, "The Same as Our Design", "ដូចគំរូ Design", GREEN)])
    finish(img)


CHECK = (("Section Padding", "padding: 60px 5%;", "About Section"), ("Flex Direction: Column", "flex-direction: column;", "Flex Direction"), ("Center and Gap", "text-align: center; gap: 40px;", "ពីលើចុះក្រោម"),
         ("Flex Wrap", "flex-wrap: wrap;", "Flex Wrap"), ("Full-Width Cards", "min-width: 100%;", "មីន វីត"))


def s08(img, lt, dur):
    n = "08"
    title(img, "What We Learned", 1)
    k = come(lt, 0.0, 0.4)
    ts, te = [at(n, q, dur) for *_, q in CHECK], at(n, "យ៉ាងស្អាត", dur)
    for i, ((big, sm, _), t) in enumerate(zip(CHECK, ts)):
        y, kk = 215 + i * 123, max(0.35 * k, come(lt, t))
        lit = t <= lt < (ts + [te])[i + 1]
        card(img, (60, y, 1180, y + 113), kk, GOLD if lit else WHITE, glow=1.0 if lit else 0.0)
        sign(img, 122, y + 56, 34, "ok", come(lt, t + 0.2))
        txt(img, (185, y + 36), big, 44, GOLD_HI if lit else WHITE, kk, "lm")
        write(img, (185, y + 84), sm, mono(30), SOFT, kk, "lm")
    for v, x, w, h, s in (("tablet", 1240, 335, 459, "Tablet"), ("mobile", 1630, 215, 520, "Mobile")):
        device(img, x, 760 - h, w, h, shot(v, "after", w, h, max(0, last(v, "after", w, h)) * ease_io(seg(lt, ts[3] - 0.5, ts[3] + 1.0))), k, lt >= te)
        txt(img, (x + w / 2, 806), s, 36, GOLD_HI if lt >= te else SOFT, k)
    say(img, lt, [(0.4, "Summary", "សរុប", SKY), (ts[1], "Image on Top, Content Below", "ពីលើចុះក្រោម", GOLD_HI), (ts[3], "Cards in a Column", "តម្រៀបជាជួរឈរ", GOLD_HI), (te, "Responsive About Section: Done", "Tablet and Mobile", GREEN)])
    finish(img)


@functools.lru_cache(maxsize=2)
def skills(w, h):
    im = Image.open(SITE / "skills.png").convert("RGBA")
    im = im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)
    out = Image.new("RGBA", (int(w), int(h)), (25, 25, 112, 255))
    out.paste(im.crop((0, 0, int(w), min(im.height, int(h)))), (0, 0))
    return out


def s09(img, lt, dur):
    n = "09"
    th, tn, tk, te = at(n, "យើងនឹងជួបគ្នា", dur), at(n, "Skills Section", dur), at(n, "សូមអរគុណ", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Next Video: Skills Section" if lt >= th else "Responsive About Section: Done", out * (come(lt, th, 0.35) if lt >= th else 1 - come(lt, th - 0.3, 0.25)))
        a = float(come(lt, th))
        if a < 1:
            for v, x, w, h in (("tablet", 560, 430, 576), ("mobile", 1090, 266, 576)):
                device(img, x, 230, w, h, shot(v, "after", w, h, max(0, last(v, "after", w, h))), k * (1 - a), True)
        if a > 0:
            box = (330, 215, 1590, 826)
            browser(img, box, k * a, skills)
            outline(img, box, come(lt, tn) * out, GOLD, 6, 6, 32)
        for t, e, big, sm in ((0.4, th, "It Works on Every Screen", "Desktop, Tablet, Mobile"), (th, tk, "Next: Build the Skills Section", "HTML & CSS"), (tk, None, "Thank You for Watching", "សូមអរគុណ")):
            pair(img, 960, 890, big, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
