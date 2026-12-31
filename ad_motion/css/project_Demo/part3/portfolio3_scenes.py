"""Portfolio project, part 3: the Hero Section on tablet and mobile (Seksaa Tech): motion style 1 `clean`, helpers from part 1.
16:9 only. One function per script line, s00..s14. Screen text is English (few small Khmer lines).
Every web page is a real browser picture (make_assets.py -> assets/site); the code is read from css/simple_project/styles.css.
"""
import functools, json, pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "part1")]
import make_assets as M  # noqa: E402
import portfolio1_scenes as P  # noqa: E402
from portfolio1_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, C, L4, INK, NAVY_, LEFT, RIGHT, LEAD, PAD,  # noqa: E402,F401
                               background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card, title, say,
                               sign, dim, mouse, shape, ease_io, seg, clamp01, text_w, on, browser, vscode, panel)

SITE = D / "assets" / "site"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 1.0 for i in range(1, 14)}
HOLDS.update({"03": 1.4, "04": 1.4, "06": 1.4, "07": 1.2, "11": 1.6, "12": 2.0, "13": 1.6, "14": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
TABS = ("index.html", "styles.css")
ORANGE_Z = (255, 176, 90, 165)                               # colour of a space on the page
WIDE = {"desktop": 1440, "tablet": 820, "mobile": 390, "panel": 900}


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


@functools.lru_cache(maxsize=40)
def page(view, state, w):
    """A page picture, w px wide (what sticks out on the right of the screen is cut, as on a real phone)."""
    im = Image.open(SITE / f"{view}_{state}.png").convert("RGBA")
    q = M.VIEWS[view][2]
    im = im.crop((0, 0, round(WIDE[view] * q), im.height))
    return im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)


def shot(view, state, w, h, y=0.0):
    """w x h px of the page, scrolled down by y CSS px."""
    im = page(view, state, w)
    y = int(y * w / WIDE[view])
    out = Image.new("RGBA", (int(w), int(h)), (25, 25, 112, 255))
    out.paste(im.crop((0, y, int(w), min(im.height, y + int(h)))), (0, 0))
    return out


def fades(lt, get, *states):
    """states = first, (time, next)...: each fades into the next."""
    im = get(states[0])
    for t, s in states[1:]:
        a = ease_io(seg(lt, t, t + 0.6))
        if a > 0:
            im = get(s) if a >= 1 else Image.blend(im, get(s), a)
    return im


def part_box(view, state, name, x, y, w, scroll=0.0):
    """Where a part of the page is on the canvas when the picture starts at (x, y) and is w px wide."""
    u = w / WIDE[view]
    a, b, c, d = boxes()[f"{view}_{state}"][name]
    return (x + max(a, 0) * u, y + (b - scroll) * u, x + min(c, WIDE[view]) * u, y + (d - scroll) * u)


def device(img, x, y, w, h, im, k, lit=False, dark=1.0):
    """Tablet or phone; (x, y, w, h) = its screen. dark < 1 = the screen is still off."""
    r = 30
    edge = (GOLD if lit else (150, 165, 200)) + (255,)
    shape(img, k, lambda d: d.rounded_rectangle((x - 13, y - 13, x + w + 13, y + h + 13), r, fill=(16, 24, 44, 255), outline=edge, width=5))
    if im is not None and k * dark > 0:
        L4.paste_alpha(img, im, (x, y), float(k * dark))


def outline(img, b, k, col=GOLD, pad=6, w=6, r=18):
    shape(img, k, lambda d: d.rounded_rectangle((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), r, outline=tuple(col) + (255,), width=w))


@functools.lru_cache(maxsize=24)
def drag_pic(state, css_w):
    im = Image.open(SITE / f"drag_{state}_{css_w}.png").convert("RGBA")
    return im.resize((round(im.width * U), round(im.height * U)), Image.LANCZOS)


U = 0.65                                                     # px per CSS px of the window that is resized


def resized(img, x, y, css_w, state, k, grab=1.0):
    """The browser window at css_w CSS px, with the mouse on its right edge. Returns its box."""
    ww = int(css_w * U)
    near = min(M.DRAG, key=lambda v: (v < css_w - 0.01, v))   # the first picture that is not narrower
    im = drag_pic(state, near)
    box = (x, y, x + ww + 6, y + 65 + im.height)
    crop = lambda w, h: im.crop((0, 0, w, h))
    if ww > 570:
        browser(img, box, k, crop)
    else:
        pg = C.window(img, box, k, "127.0.0.1:5500" if ww > 370 else None)
        L4.put(img, pg, crop(*L4.room(pg)), k)
    mouse(img, lambda a, b: (a, b), (box[2] - 4, y + 400), k * grab, down=grab > 0.9)
    return box


def widths(lt, start, *moves):
    """Width of the window: moves = (time, seconds, new width)."""
    v = start
    for t, d, w in moves:
        v += (w - v) * ease_io(seg(lt, t, t + d))
    return v


def readout(img, box, k, css_w, media=False):
    """Width of the window and the device it stands for."""
    w = int(round(css_w))
    small = w <= 1023
    name = "Desktop" if not small else "Tablet" if w >= 768 else "Mobile Phone"
    card(img, box, k, GOLD, glow=1.0)
    write(img, (box[0] + 40, box[1] + 68), f"{w}px", mono(84), GOLD_HI, k, "lm")
    txt(img, (box[2] - 40, box[1] + 68), name, 50, WHITE, k, "rm")
    s = ("@media (max-width: 1023px) is on" if small else "@media is off: wider than 1023px") if media else "the width of the browser"
    txt(img, (box[0] + 40, box[1] + 145), s, 34, (GREEN if small else SOFT) if media else SOFT, k, "lm", "Medium")


# ---------------------------------------------------------------- code
LINE0 = len(M.BASE.splitlines()) + 2                         # the comment comes after an empty line
HERO, CONTENT, H4, PARA, PHOTO = range(5)


def media(upto, fold=(), counts=None):
    """The @media block with rules 0..upto; folded rules take one line, as in VS Code. Returns rows and line numbers.
    Parts: note m cond open close s<r> p<r><j> v<r><j> e<r>."""
    rows, nums, ln = [[("note", "/* tablet and mobile phone */", P.GRAY)], [("m", "@media ", PINK), ("cond", "(max-width: 1023px)", GREEN), ("open", " {", SOFT)]], [LINE0, LINE0 + 1], LINE0 + 2
    for r, (sel, decl) in enumerate(M.RULES[:upto + 1]):
        if r in fold:
            rows.append([(f"s{r}", "  " + sel, SKY), (f"s{r}", " { ... }", SOFT)])
            nums.append(ln)
        else:
            for j, q in enumerate(P.rule(sel, decl, r)):
                rows.append([(q[0][0], "  " + q[0][1], q[0][2])] + q[1:])
                nums.append(ln + j)
        ln += len(decl) + 2
    return rows + [[("close", "}", SOFT)]], nums + [ln]


def editor(img, area, k, rows, nums, size, a=None):
    """part 1's editor with the real line numbers of styles.css. Returns the box of each part."""
    a, out = a or {}, {}
    x0, y0, x1, y1 = area
    size = min([size, (y1 - y0 - 24) / len(rows) / 1.24] + [(x1 - x0 - 110) / (text_w("0" * 100, mono(100)) / 1e4 * len(s)) for s in ("".join(q[1] for q in r) for r in rows)])
    f, st = mono(size), min(size * 1.6, (y1 - y0 - 24) / len(rows))
    y = y0 + 14 + st / 2
    for r, num in zip(rows, nums):
        x = x0 + 84
        write(img, (x0 + 62, y), str(num), mono(size * 0.8), (90, 112, 144), k * max(float(a.get(q[0], 1)) for q in r), "rm")
        for n, s, c in r:
            xs = x + text_w(s, f) - text_w(s.lstrip(), f)
            write(img, (xs, y), s.strip(), f, c, k * float(a.get(n, 1)), "lm")
            b = (xs, y - size * 0.6, xs + text_w(s.strip(), f), y + size * 0.6)
            out[n] = union([out[n], b]) if n in out else b
            x += text_w(s, f)
        y += st
    return out


def code(img, k, rows, a=None, size=46, box=LEFT):
    area, _ = vscode(img, box, k, tabs=TABS, active=1)
    return editor(img, area, k, *rows, size, a)


def wide(*b):
    """Box around pieces of code with some air left and right (the lines above and below are close)."""
    x0, y0, x1, y1 = union(list(b))
    return x0 - 7, y0, x1 + 7, y1


# ================================================================ 00-03 the idea
def s00(img, lt, dur):
    """The Hero Section on a desktop is on screen from frame 0; the tablet and the phone switch on when they are named."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 3", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Responsive Hero Section", 88, WHITE)
    txt(img, (S.W / 2, 280), "for Tablet and Mobile Phone", 50, GOLD_HI)
    tc, tp, tr, tt, tm = (at(n, s, dur) for s in ("Content", "រូបភាព", "Responsive Design", "Tablet", "Mobile Phone"))
    box = (60, 350, 1110, 1000)
    pg, _ = browser(img, box, 1, lambda w, h: shot("desktop", "before", w, h))
    w = pg[2] - pg[0]
    outline(img, part_box("desktop", "before", "content", pg[0], pg[1], w), on(lt, tc, tr), GOLD, 14)
    outline(img, part_box("desktop", "before", "photo", pg[0], pg[1], w), on(lt, tp, tr), GREEN, 8, r=40)
    for x, w, h, view, s, t in ((1180, 340, 456, "tablet", "Tablet", tt), (1590, 240, 519, "mobile", "Mobile Phone", tm)):
        y, q = 940 - h, come(lt, t)
        device(img, x, y, w, h, shot(view, "after", w, h), 1, lt >= t, q)
        if q < 1:
            txt(img, (x + w / 2, y + h / 2), "?", 110, SOFT, 0.7 * (1 - q))
        txt(img, (x + w / 2, 988), s, 36, GOLD_HI if lt >= t else SOFT)
    finish(img)


def s01(img, lt, dur):
    n = "01"
    title(img, "The Design We Want", 1)
    k = come(lt, 0.0, 0.4)
    tt, tm, tp, tc, tb, tz = (at(n, s, dur) for s in ("Tablet", "Mobile Phone", "រូបភាព", "Content", "ប៊ូតុង", "ចំកណ្ដាល"))
    spots = (("tablet", 90, 225, 420, 563, tt), ("mobile", 580, 225, 260, 563, tm))
    for v, x, y, w, h, t in spots:
        device(img, x, y, w, h, shot(v, "after", w, h), max(0.6 * k, come(lt, t)), lit=t <= lt < (tm if v == "tablet" else tp))
        outline(img, part_box(v, "after", "photo", x, y, w), come(lt, tp), GREEN, 6, 5, 40)
        outline(img, part_box(v, "after", "content", x, y, w), come(lt, tc), GOLD, 4, 5)
        cx = x + w / 2
        shape(img, come(lt, tz), lambda d: [d.line((cx, yy, cx, yy + 10), fill=PINK + (255,), width=4) for yy in range(int(y) + 6, int(y + h) - 12, 22)])
    for i, (big, sm, col, t, e) in enumerate((("Profile Image", "at the top", GREEN, tp, tc), ("Content + Button", "under the image", GOLD_HI, tc, tz), ("Centered", "everything is in the middle", PINK, tz, dur + 9))):
        y = 215 + i * 207
        panel(img, (930, y, 1860, y + 195), max(0.4 * k, come(lt, t)), t <= lt < e, col, big, sm, 60)
    say(img, lt, [(0.4, "First, Look at the Design", "គំរូ Design", SKY), (tt, "Tablet and Mobile Phone", "small screens", GOLD_HI), (tp, "The Image Goes to the Top", "រូបភាពនៅខាងលើ", GREEN), (tc, "The Content Goes Below", "heading, text and button", GOLD_HI), (tz, "Everything is Centered", "នៅចំកណ្ដាល", PINK)])
    finish(img)


INFO = (1090, 215, 1860, 400)                                # the width of the window


def s02(img, lt, dur):
    """The real window is made smaller; the layout does not change."""
    n = "02"
    title(img, "The Problem on a Small Screen", 1)
    k = come(lt, 0.0, 0.4)
    tr, tt, tm, tl, tc, tp, tw = (at(n, s, dur) for s in ("Browser", "Tablet", "Mobile Phone", "យើងឃើញថា", "Content", "រូបភាព", "CSS"))
    css_w = widths(lt, 1440, (tr, max(0.8, tt - tr + 0.4), 825), (tm, 1.3, 390))
    resized(img, 60, 215, css_w, "before", k, 1 - come(lt, tl, 0.3))
    readout(img, INFO, k, css_w)
    kz = come(lt, tl + 0.2)
    if kz > 0:                                               # the same page, bigger
        x, y, w, h = 400, 215, 620, 611
        L4.paste_alpha(img, shot("mobile", "before", w, h, 180), (x, y), float(kz))
        outline(img, (x, y, x + w, y + h), kz, SOFT, 3, 4, 10)
        b = part_box("mobile", "before", "content", x, y, w, 180)
        outline(img, (b[0] - 14, b[1], b[2] - 6, y + h - 12), on(lt, tc, tp), PINK, 0)
        b = part_box("mobile", "before", "photo", x, y, w, 180)
        outline(img, (b[0], b[1], b[2] - 6, y + h - 12), come(lt, tp), PINK, 0)
    for i, (big, sm, kind, col, t) in enumerate((("Content", "still on the left", "no", PINK, tc), ("Image", "still on the right, too narrow", "no", PINK, tp), ("We Need CSS", "to make it responsive", "ok", GREEN, tw))):
        y = 415 + i * 139
        kk = max(0.35 * k, come(lt, t))
        panel(img, (1090, y, 1860, y + 127), kk, lt >= t, col, big, sm, 46)
        sign(img, 1800, y + 63, 32, kind, come(lt, t + 0.2))
    say(img, lt, [(0.4, "Make the Browser Smaller", "ទាញ Browser ឱ្យតូច", SKY), (tt, "Tablet Size", "the layout does not change", GOLD_HI), (tm, "Mobile Phone Size", "390px wide", GOLD_HI), (tl, "The Layout is Not Right", "still side by side", PINK), (tw, "Write CSS for Small Screens", "Responsive Design", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Screen Sizes", 1)
    k = come(lt, 0.0, 0.4)
    td, tt, ts, tg, tm, tx = (at(n, s, dur, q) for s, q in (("Desktop", 0), ("Tablet", 0), ("Smartphone", 0), ("Style", 0), ("ម៉ាក់ វីត", 0), ("មួយពាន់", 0)))
    cols = (("Smartphone", "up to 767px", "mobile", 60, 500, 190, ts), ("Tablet", "768px to 1023px", "tablet", 590, 500, 270, tt), ("Desktop", "1024px and wider", "desktop", 1180, 680, 560, td))
    both = come(lt, tg)
    for s, r, v, x, w, pw, t in cols:
        small = v != "desktop"
        kk = max(0.4 * k, come(lt, t)) * (1 - 0.5 * float(both) * (not small))
        lit = (lt >= tg and small) or (t <= lt < {"desktop": tt, "tablet": ts, "mobile": tg}[v])
        card(img, (x, 215, x + w, 690), kk, GREEN if lt >= tg and small else GOLD if lit else WHITE, glow=1.0 if lit else 0.0)
        h = round(pw * M.VIEWS[v][1] / WIDE[v])
        h = min(h, 320)
        device(img, x + (w - pw) / 2, 245, pw, h, shot(v, "before" if v == "desktop" else "after", pw, h), kk, lit)
        txt(img, (x + w / 2, 608), s, 44, GOLD_HI if lit else WHITE, kk)
        txt(img, (x + w / 2, 660), r, 34, SOFT, kk, weight="Medium")
    y = 742
    shape(img, k, lambda d: (d.line((60, y, 1860, y), fill=(150, 165, 200, 255), width=8), d.polygon([(1868, y), (1838, y - 16), (1838, y + 16)], fill=(150, 165, 200, 255))))
    shape(img, both, lambda d: d.line((60, y, 60 + 1075 * float(both), y), fill=GREEN + (255,), width=14))
    shape(img, come(lt, tx), lambda d: d.ellipse((1135 - 20, y - 20, 1135 + 20, y + 20), fill=GOLD + (255,)))
    write(img, (1135, 796), "1023px", mono(44), GOLD_HI, come(lt, tx))
    write(img, (560, 796), "@media (max-width: 1023px)", mono(44), GREEN, come(lt, tm))
    say(img, lt, [(0.4, "Screens Have Different Sizes", "ទំហំអេក្រង់", SKY), (td, "Desktop", "a wide screen", GOLD_HI), (tt, "Tablet", "a smaller screen", GOLD_HI), (ts, "Smartphone", "a small screen", GOLD_HI), (tg, "One Style for Tablet + Smartphone", "we write it once", GREEN), (tm, "max-width: 1023px", "the widest screen for this style", GREEN)])
    finish(img)


# ================================================================ 04-07 @media and the layout
def s04(img, lt, dur):
    n = "04"
    title(img, "Media Query", 1)
    k = come(lt, 0.0, 0.4)
    tb, tq, ta, tc, tm, tu, ti = (at(n, s, dur) for s in ("ចុះមក", "Media Query", "អែត Media", "ម៉ាក់ វីត", "នេះមានន័យ", "នឹងប្រើប្រាស់", "Block"))
    rows, nums = media(-1)
    rows, nums = rows[:2] + [[("in", "  /* our style */", P.GRAY)]] + rows[2:], [LINE0, LINE0 + 1, LINE0 + 2, LINE0 + 3]
    b = code(img, k, (rows, nums), {"note": come(lt, tb), "m": come(lt, ta), "open": come(lt, ta), "close": come(lt, ta), "cond": come(lt, tc), "in": come(lt, ti)}, 48)
    ring(img, b["note"], SKY, on(lt, tb, tq), 5, 4)
    ring(img, b["m"], PINK, on(lt, ta, tc), 5, 4)
    ring(img, b["cond"], GREEN, on(lt, tc, ti), 5, 4)
    ring(img, b["in"], GOLD, come(lt, ti), 8, 4)
    x0, y0, x1, y1 = RIGHT
    txt(img, (1540, 248), "Which screens use it?", 42, WHITE, max(0.4 * k, come(lt, tm)))
    for i, (s, w, ok) in enumerate((("Mobile Phone", 390, 1), ("Tablet", 820, 1), ("Desktop", 1440, 0))):
        y, t = 290 + i * 182, tm + 0.6 + i * 0.7
        kk = max(0.4 * k, come(lt, t))
        card(img, (x0, y, x1, y + 170), kk, (GREEN if ok else PINK) if lt >= tu else GOLD if lt >= t else WHITE, glow=1.0 if lt >= t else 0.0)
        txt(img, (x0 + 40, y + 55), s, 46, WHITE, kk, "lm")
        write(img, (x0 + 40, y + 118), f"{w}px {'<' if ok else '>'} 1023px", mono(38), GOLD_HI, kk, "lm")
        sign(img, x1 - 70, y + 85, 40, "ok" if ok else "no", come(lt, tu + 0.2 * i))
    say(img, lt, [(0.4, "Open styles.css", "ហ្វាល់ CSS", SKY), (tb, "Go to the Bottom", "ផ្នែកខាងក្រោមគេ", SKY), (tq, "Media Query", "CSS for some screen sizes only", GOLD_HI), (ta, "@media", "start of a Media Query", PINK), (tc, "max-width: 1023px", "លក្ខខណ្ឌ", GREEN), (tm, "1023px or Smaller", "the screen width", GOLD_HI), (tu, "These Screens Use the Style", "Desktop does not change", GREEN)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "Change the Direction", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tv, tj, tj2, tx, tx2 = (at(n, s, dur, q) for s, q in (("Class", 0), ("Flex Direction", 0), ("Column Reverse", 0), ("Justify Content", 0), ("Center", 0), ("Text Align", 0), ("Center", 1)))
    rows, nums = media(HERO)
    keep = [i for i, r in enumerate(rows) if r[0][0] not in ("p03", "p04", "p05")]      # three lines come in the next scene
    rows = [rows[i] for i in keep]
    nums = list(range(nums[0], nums[0] + len(rows)))
    b = code(img, k, (rows, nums), {"s0": come(lt, ts), "e0": come(lt, ts), "p00": come(lt, tf), "v00": come(lt, tv), "p01": come(lt, tj), "v01": come(lt, tj2), "p02": come(lt, tx), "v02": come(lt, tx2)}, 44)
    ring(img, b["s0"], SKY, on(lt, ts, tf), 4, 4)
    for p, v, t, t2, e in (("p00", "v00", tf, tv, tj), ("p01", "v01", tj, tj2, tx), ("p02", "v02", tx, tx2, None)):
        ring(img, b[p], GOLD, on(lt, t, t2), 4, 4)
        ring(img, union([b[p], b[v]]), GREEN, on(lt, t2, e), 4, 4)
    browser(img, RIGHT, k, lambda w, h: fades(lt, lambda s: shot("panel", s, w, h), "before", (tv + 0.5, "column"), (tj2 + 0.3, "justify"), (tx2 + 0.3, "text")))
    say(img, lt, [(0.4, "Inside @media", "{ ... }", PINK), (ts, ".hero-section", "the class of the section", SKY), (tf, "flex-direction", "the direction of the items", GOLD_HI), (tv, "column-reverse", "image on top, content below", GREEN), (tj, "justify-content: center", "the items are in the middle", GREEN), (tx, "text-align: center", "អក្សរនៅចំកណ្ដាល", GREEN)])
    finish(img)


def s06(img, lt, dur):
    n = "06"
    title(img, "Padding and Height", 1)
    k = come(lt, 0.0, 0.4)
    tp, t5, tq, th, ta, tm, tv = (at(n, s, dur) for s in ("Padding", "ហាសិប", "ប្រាំភាគរយ", "ហៃ", "Auto", "មីន ហៃ", "មួយរយ"))
    b = code(img, k, media(HERO), {"p03": come(lt, tp), "v03": come(lt, t5), "p04": come(lt, th), "v04": come(lt, ta), "p05": come(lt, tm), "v05": come(lt, tv)}, 40)
    for p, v, t, t2, e in (("p03", "v03", tp, t5, th), ("p04", "v04", th, ta, tm), ("p05", "v05", tm, tv, None)):
        ring(img, b[p], GOLD, on(lt, t, t2), 3, 4)
        ring(img, wide(b[p], b[v]), GREEN, on(lt, t2, e), 1, 4)
    swap = float(come(lt, th - 0.1, 0.4))
    if swap < 1:
        kk = k * (1 - swap)
        pg, _ = browser(img, RIGHT, kk, lambda w, h: shot("panel", "padding", w, h))
        u, (x0, y0, x1, y1) = (pg[2] - pg[0]) / 900, pg
        shape(img, kk * come(lt, t5), lambda d: (d.rectangle((x0, y0, x1, y0 + 50 * u), fill=ORANGE_Z), d.rectangle((x0, y1 - 50 * u, x1, y1), fill=ORANGE_Z)))
        shape(img, kk * come(lt, tq), lambda d: (d.rectangle((x0, y0 + 50 * u, x0 + 45 * u, y1 - 50 * u), fill=(120, 200, 255, 165)), d.rectangle((x1 - 45 * u, y0 + 50 * u, x1, y1 - 50 * u), fill=(120, 200, 255, 165))))
        for yy in (y0 + 25 * u, y1 - 25 * u):
            write(img, ((x0 + x1) / 2, yy), "50px", mono(30), NAVY_, kk * come(lt, t5))
        for xx, an in ((x0 + 45 * u + 12, "lm"), (x1 - 45 * u - 12, "rm")):
            write(img, (xx, (y0 + y1) / 2), "5%", mono(38), WHITE, kk * come(lt, tq), an)
    if swap > 0:                                             # one phone: the section is as tall as the screen, or taller
        card(img, RIGHT, swap, WHITE)
        x, y, w = 1425, 245, 230
        u = w / 390
        g = ease_io(seg(lt, ta + 0.2, ta + 1.0))
        full = 844 + (914 - 844) * g
        im = fades(lt, lambda s: shot("mobile", s, w, int(full * u)), "padding", (ta + 0.2, "hero"))
        L4.paste_alpha(img, im, (x, y), swap)
        outline(img, (x, y, x + w, y + 844 * u), swap, SOFT, 5, 5)
        txt(img, (x + w + 24, y + 30), "the screen", 29, SOFT, swap, "lm", "Medium")
        shape(img, come(lt, ta + 0.9), lambda d: d.rectangle((x, y + 844 * u, x + w, y + 914 * u), outline=GREEN + (255,), width=5))
        txt(img, (x + w + 24, y + 880 * u), "it grows", 36, GREEN, come(lt, ta + 0.9), "lm")
        dim(img, (x - 45, y), (x - 45, y + 844 * u), come(lt, tv), "100vh", -1, 38, GOLD_HI)
    say(img, lt, [(0.4, "Add More Style", ".hero-section", SKY), (tp, "padding: 50px 5%", "space inside the section", GOLD_HI), (t5, "50px", "top and bottom", GOLD_HI), (tq, "5%", "left and right", SKY), (th, "height: auto", "as tall as the content", GREEN), (tm, "min-height: 100vh", "never smaller than the screen", GREEN)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "The First Result", 1)
    k = come(lt, 0.0, 0.4)
    tp, tc, td, tg, tx, ti = (at(n, s, dur) for s in ("រូបភាព", "Content", "គំរូ Design", "គម្លាត", "ទំហំអក្សរ", "ទំហំរូបភាព"))
    y, w, h = 230, 250, 541
    for x, s, state, kk in ((90, "Now", "hero", k), (500, "Our Design", "after", max(0.3 * k, come(lt, td)))):
        device(img, x, y, w, h, shot("mobile", state, w, h), kk, state == "after" and lt >= td)
        txt(img, (x + w / 2, 808), s, 38, GOLD_HI if state == "after" else WHITE, kk)
    b = {q: part_box("mobile", "hero", q, 90, y, w) for q in ("photo", "content", "h4", "p")}
    a = {q: part_box("mobile", "after", q, 500, y, w) for q in ("photo", "content", "h4", "p")}
    low = lambda q: (*q[:3], min(q[3], y + h - 6))
    outline(img, b["photo"], on(lt, tp, tc), GREEN, 2, 5, 40)
    outline(img, low(b["content"]), on(lt, tc, td), GREEN, 2, 5)
    gap = lambda q: (q["photo"][0], q["photo"][3], q["photo"][2], max(q["content"][1], q["photo"][3] + 6))
    for q in (b, a):
        shape(img, on(lt, tg, tx), lambda d: d.rectangle(gap(q), fill=PINK + (230,)))
        outline(img, low(union([q["h4"], q["p"]])), on(lt, tx, ti), PINK, 2, 5)
        outline(img, q["photo"], come(lt, ti), PINK, 2, 5, 40)
    for i, (big, sm, t, e) in enumerate((("Space", "between the image and the text", tg, tx), ("Text Size", "the heading and the paragraph", tx, ti), ("Image Size", "too big for a small screen", ti, dur + 9))):
        yy = 215 + i * 207
        panel(img, (880, yy, 1860, yy + 195), max(0.4 * k, come(lt, t)), t <= lt < e, GOLD_HI, f"{i + 1}. {big}", sm, 60)
    say(img, lt, [(0.4, "Look at the Browser", "មើលលទ្ធផល", SKY), (tp, "The Image is on Top", "រូបភាពនៅខាងលើ", GREEN), (tc, "The Content is Below", "Content នៅខាងក្រោម", GREEN), (td, "Compare with Our Design", "it is not the same yet", GOLD_HI), (tg, "3 Things to Change", "space, text size, image size", PINK)])
    finish(img)


# ================================================================ 08-11 the details
def detail(img, lt, k, r, a, scroll, old, new, t):
    """Code on the left (rules before r are folded), the phone page close up on the right. Returns the code boxes and pos()."""
    b = code(img, k, media(r, range(r)), a, 44)
    pg, _ = browser(img, RIGHT, k, lambda w, h: fades(lt, lambda s: shot("mobile", s, w, h, scroll), old, (t, new)))
    w = pg[2] - pg[0]
    return b, lambda state, q: part_box("mobile", state, q, pg[0], pg[1], w, scroll)


def s08(img, lt, dur):
    n = "08"
    title(img, "Space Above the Content", 1)
    k = come(lt, 0.0, 0.4)
    ta, ts, tm, tv, tw = (at(n, s, dur) for s in ("អែត Media", "Selector", "Margin Top", "សែសិប", "គម្លាត"))
    b, pos = detail(img, lt, k, CONTENT, {"s1": come(lt, ts), "e1": come(lt, ts), "p10": come(lt, tm), "v10": come(lt, tv)}, 330, "hero", "margin", tv + 0.3)
    ring(img, union([b["m"], b["cond"]]), PINK, on(lt, ta, ts), 4, 4)
    ring(img, b["s1"], SKY, on(lt, ts, tm), 4, 4)
    ring(img, b["p10"], GOLD, on(lt, tm, tv), 4, 4)
    ring(img, wide(b["p10"], b["v10"]), GREEN, come(lt, tv), 2, 4)
    p, c = pos("margin", "photo"), pos("margin", "content")
    kk = come(lt, tv + 0.8)
    shape(img, kk, lambda d: d.rectangle((RIGHT[0] + 4, p[3], RIGHT[2] - 4, c[1]), fill=ORANGE_Z))
    write(img, (1540, (p[3] + c[1]) / 2), "margin-top: 40px", mono(36), NAVY_, kk)
    say(img, lt, [(0.4, "Back to styles.css", "ត្រឡប់មក CSS", SKY), (ts, ".hero-content", "the text and the button", SKY), (tm, "margin-top", "space above", GOLD_HI), (tv, "40px", "margin-top: 40px;", GREEN), (tw, "Space Under the Image", "គម្លាតពីរូបភាព", GREEN)])
    finish(img)


def sizes(img, k, y, old, new, kn):
    """Old value -> new value, on the page."""
    b = (1260, y - 46, 1820, y + 46)
    shape(img, k, lambda d: d.rounded_rectangle((RIGHT[0] + 3, y - 66, RIGHT[2] - 3, RIGHT[3] - 3), 23, fill=(4, 16, 44, 255)))
    shape(img, k, lambda d: d.rounded_rectangle(b, 46, fill=NAVY_ + (240,), outline=GOLD + (255,), width=4))
    write(img, (1390, y), old, mono(44), SOFT, k)
    C.H.arrow(img, (1495, y), (1575, y), kn, GOLD, 9)
    write(img, (1690, y), new, mono(48), GREEN, kn)


def s09(img, lt, dur):
    n = "09"
    title(img, "Heading Size", 1)
    k = come(lt, 0.0, 0.4)
    th, ts, tf, tv, te = (at(n, s, dur) for s in ("Heading", "Selector", "Font Size", "ពីរក្បៀស", "ដើម្បី"))
    b, pos = detail(img, lt, k, H4, {"s2": come(lt, ts), "e2": come(lt, ts), "p20": come(lt, tf), "v20": come(lt, tv)}, 500, "margin", "heading", tv + 0.4)
    ring(img, b["s2"], SKY, on(lt, ts, tf), 4, 4)
    ring(img, b["p20"], GOLD, on(lt, tf, tv), 4, 4)
    ring(img, wide(b["p20"], b["v20"]), GREEN, come(lt, tv), 2, 4)
    outline(img, pos("margin", "h4"), on(lt, th, tv + 0.4), GOLD, 4)
    outline(img, pos("heading", "h4"), come(lt, tv + 1.0), GREEN, 4)
    sizes(img, come(lt, tf), 755, "3rem", "2.2rem", come(lt, tv))
    say(img, lt, [(0.4, "The Heading", "h4", SKY), (ts, ".hero-content h4", "the h4 inside .hero-content", SKY), (tf, "font-size", "the size of the letters", GOLD_HI), (tv, "2.2rem", "font-size: 2.2rem;", GREEN), (te, "A Good Size for Small Screens", "ទំហំសមល្មម", GREEN)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "Paragraph Size", 1)
    k = come(lt, 0.0, 0.4)
    th, ts, tf, tv, te = (at(n, s, dur) for s in ("Paragraph", "Selector", "Font Size", "មួយ អរអ៊ីអឹម", "ដើម្បី"))
    b, pos = detail(img, lt, k, PARA, {"s3": come(lt, ts), "e3": come(lt, ts), "p30": come(lt, tf), "v30": come(lt, tv)}, 624, "heading", "para", tv + 0.4)
    ring(img, b["s3"], SKY, on(lt, ts, tf), 4, 4)
    ring(img, b["p30"], GOLD, on(lt, tf, tv), 4, 4)
    ring(img, wide(b["p30"], b["v30"]), GREEN, come(lt, tv), 1, 4)
    outline(img, pos("heading", "p"), on(lt, th + 0.3, tv + 0.4), GOLD, 4)
    outline(img, pos("para", "p"), come(lt, tv + 1.0), GREEN, 4)
    sizes(img, come(lt, tf), 755, "1.1rem", "1rem", come(lt, tv))
    say(img, lt, [(0.4, "The Paragraph", "p", SKY), (ts, ".hero-content p", "the p inside .hero-content", SKY), (tf, "font-size", "the size of the letters", GOLD_HI), (tv, "1rem", "font-size: 1rem;", GREEN), (te, "Easy to Read", "ងាយស្រួលអាន", GREEN)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "Image Size", 1)
    k = come(lt, 0.0, 0.4)
    ts, tw, th, tv, te = (at(n, s, dur) for s in ("Selector", "វីត", "ហៃ", "ពីររយ", "ដើម្បី"))
    b = code(img, k, media(PHOTO, range(PHOTO)), {"s4": come(lt, ts), "e4": come(lt, ts), "p40": come(lt, tw), "p41": come(lt, th), "v40": come(lt, tv), "v41": come(lt, tv + 0.2)}, 44)
    ring(img, b["s4"], SKY, on(lt, ts, tw), 4, 4)
    ring(img, b["p40"], GOLD, on(lt, tw, th), 3, 4)
    ring(img, b["p41"], GOLD, on(lt, th, tv), 3, 4)
    ring(img, wide(*[b[q] for q in ("p40", "v40", "p41", "v41")]), GREEN, come(lt, tv), 0, 4)
    card(img, RIGHT, k, WHITE)
    x, y, w, h = 1300, 245, 255, 551
    t = tv + 0.4
    device(img, x, y, w, h, fades(lt, lambda s: shot("mobile", s, w, h), "para", (t, "after")), k, lt >= t)
    for state, s, col, kk in (("para", "450px", PINK, k * (1 - come(lt, t, 0.3))), ("after", "260px", GREEN, come(lt, t + 0.5))):
        q = part_box("mobile", state, "photo", x, y, w)
        for yy in (q[1], q[3]):
            shape(img, kk, lambda d: d.line((x + w + 22, yy, x + w + 58, yy), fill=col + (255,), width=5))
        shape(img, kk, lambda d: d.line((x + w + 40, q[1], x + w + 40, q[3]), fill=col + (255,), width=5))
        write(img, (x + w + 72, (q[1] + q[3]) / 2), s, mono(52), col, kk, "lm")
        txt(img, (x + w + 72, (q[1] + q[3]) / 2 + 56), "too big" if state == "para" else "good size", 36, WHITE, kk, "lm", "Medium")
    say(img, lt, [(0.4, "Last, the Profile Image", "make it smaller", SKY), (ts, ".img-profile", "the class of the image", SKY), (tw, "width and height", "the same size", GOLD_HI), (tv, "260px", "width: 260px; height: 260px;", GREEN), (te, "Not Too Big on Mobile", "a round image that fits", GREEN)])
    finish(img)


# ================================================================ 12-14 result, summary, end
def s12(img, lt, dur):
    n = "12"
    title(img, "The Final Result", 1)
    k = come(lt, 0.0, 0.4)
    tt, tm, tp, tz, td, te = (at(n, s, dur) for s in ("Tablet", "Mobile Phone", "រូបភាព", "ពង្រីក", "Desktop", "វាក៏"))
    back = dur - 2.3
    css_w = widths(lt, 390, (tt - 0.9, 0.9, 825), (tm, 0.9, 390), (tz, 1.8, 1440), (back, 1.2, 390))
    moving = max(on(lt, tt - 1.0, tm + 1.1), on(lt, tz - 0.3, tz + 2.0), come(lt, back - 0.3))
    resized(img, 60, 215, css_w, "after", k, float(moving))
    kz = k * max(1 - float(come(lt, tt - 1.2, 0.3)), float(on(lt, tm + 1.0, tz - 0.3)))
    if kz > 0:                                               # the phone page, bigger
        L4.paste_alpha(img, shot("mobile", "after", 606, 611, 120), (407, 215), float(kz))
        outline(img, (407, 215, 1013, 826), kz, SOFT, 3, 4, 10)
    readout(img, INFO, k, css_w, True)
    for i, (big, sm, t, e) in enumerate((("Tablet", "image on top, content below", tt, tm), ("Mobile Phone", "image on top, content below", tm, tz), ("Desktop", "content left, image right", td, dur + 9))):
        y = 415 + i * 139
        panel(img, (1090, y, 1860, y + 127), max(0.35 * k, come(lt, t)), t <= lt < e, GREEN, big, sm, 46)
        sign(img, 1800, y + 63, 32, "ok", come(lt, t + 0.3))
    say(img, lt, [(0.4, "Back to the Browser", "លទ្ធផលចុងក្រោយ", SKY), (tt, "Tablet and Mobile Phone", "one column, centered", GREEN), (tz, "Make the Browser Wider", "ពង្រីក Browser", GOLD_HI), (max(te, tz + 1.8), "Desktop is Still the Same", "@media does not change it", GREEN), (back + 0.3, "Good on Every Screen", "Desktop, Tablet, Mobile", GREEN)])
    finish(img)


CHECK = (("Media Query", "@media (max-width: 1023px)", "Media Query"), ("Column Reverse", "flex-direction: column-reverse;", "Flex Direction"), ("Center and Space", "text-align: center; padding: 50px 5%;", "គម្លាត"),
         ("Text Size", "h4: 2.2rem   p: 1rem", "ទំហំអក្សរ"), ("Image Size", "260px x 260px", "ទំហំរូបភាព"))


def s13(img, lt, dur):
    n = "13"
    title(img, "What We Learned", 1)
    k = come(lt, 0.0, 0.4)
    ts, te = [at(n, q, dur) for *_, q in CHECK], at(n, "Tablet", dur)
    for i, ((big, sm, _), t) in enumerate(zip(CHECK, ts)):
        y, kk = 215 + i * 123, max(0.35 * k, come(lt, t))
        lit = t <= lt < (ts + [te])[i + 1]
        card(img, (60, y, 1180, y + 113), kk, GOLD if lit else WHITE, glow=1.0 if lit else 0.0)
        sign(img, 122, y + 56, 34, "ok", come(lt, t + 0.2))
        txt(img, (185, y + 36), big, 44, GOLD_HI if lit else WHITE, kk, "lm")
        write(img, (185, y + 84), sm, mono(30), SOFT, kk, "lm")
    for v, x, w, h, s in (("tablet", 1240, 335, 449, "Tablet"), ("mobile", 1630, 215, 465, "Mobile")):
        device(img, x, 760 - h, w, h, shot(v, "after", w, h), k, lt >= te)
        txt(img, (x + w / 2, 806), s, 36, GOLD_HI if lt >= te else SOFT, k)
    say(img, lt, [(0.4, "Summary", "សរុប", SKY), (ts[0], "Media Query", "style for small screens", GOLD_HI), (ts[1], "flex-direction: column-reverse", "image on top, content below", GOLD_HI), (ts[2], "Space and Sizes", "they fit a small screen", GOLD_HI), (te, "Responsive Hero Section: Done", "Tablet and Mobile", GREEN)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    th, tn, tk, te = at(n, "វីដេអូបន្ទាប់", dur), at(n, "About Section", dur), at(n, "សូមអរគុណ", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Next Video: About Section" if lt >= th else "Responsive Hero Section: Done", out * (come(lt, th, 0.35) if lt >= th else 1 - come(lt, th - 0.3, 0.25)))
        a = float(come(lt, th))
        if a < 1:
            for v, x, w, h in (("tablet", 560, 430, 576), ("mobile", 1090, 266, 576)):
                device(img, x, 230, w, h, shot(v, "after", w, h), k * (1 - a), True)
        if a > 0:
            box = (330, 215, 1590, 826)

            def draw(w, h):
                im = about(w)
                return im.crop((0, (im.height - h) // 2, w, (im.height - h) // 2 + h)) if im.height >= h else im.resize((w, h))
            browser(img, box, k * a, draw)
            outline(img, box, come(lt, tn) * out, GOLD, 6, 6, 32)
        for t, e, big, sm in ((0.4, th, "It Works on Every Screen", "Desktop, Tablet, Mobile"), (th, tk, "Next: Build the About Section", "About Me"), (tk, None, "Thank You for Watching", "សូមអរគុណ")):
            pair(img, 960, 890, big, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


@functools.lru_cache(maxsize=2)
def about(w):
    im = Image.open(SITE / "about.png").convert("RGBA")
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
