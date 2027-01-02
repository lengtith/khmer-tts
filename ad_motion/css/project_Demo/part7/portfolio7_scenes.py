"""Portfolio project, part 7: build the Footer Section, the end of the series (Seksaa Tech): motion style 1 `clean`, helpers from
parts 1 to 3. 16:9 only. One function per script line, s00..s14. Screen text is English (few small Khmer lines).
Every web page is a real browser picture (make_assets.py -> assets/site); code, values and line numbers come from css/simple_project.
"""
import functools, importlib.util, json, pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "part2"), str(D.parent / "part3"), str(D.parent / "part1")]
import portfolio2_scenes as T  # noqa: E402
from portfolio2_scenes import (P, Q, S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, L4, NAVY_, LEFT, RIGHT, LEAD, PAD,  # noqa: E402,F401
                               background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card, title, say,
                               sign, shape, ease_io, seg, on, browser, vscode, fades, outline, wide, editor, device, line, inline, typed, opens)

_s = importlib.util.spec_from_file_location("part7_assets", D / "make_assets.py")      # parts 2 to 5 have one too
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
SITE = D / "assets" / "site"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 1.2 for i in range(1, 14)}
HOLDS.update({"02": 1.6, "03": 1.6, "06": 1.4, "09": 1.6, "11": 2.6, "12": 2.4, "13": 2.4, "14": 3.4})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
TABS = ("index.html", "styles.css")
BIG = T.BIG
# what a browser shows of the end of the page: (x, CSS px across) of the 1040 px wide window
WHOLE, LEFT_ZOOM, MID, NEAR, NEXT = (0, 1040), (0, 520), (260, 520), (340, 360), (170, 700)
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


@functools.lru_cache(maxsize=64)
def shot(state, w, h, x=0, cw=1040):
    """w x h px of the end of the page after a step. Do not draw on it (cached)."""
    im = Image.open(SITE / f"{state}.png").convert("RGBA")
    q = im.width / M.WIDE
    return im.crop((round(x * q), im.height - round(cw * h / w * q), round((x + cw) * q), im.height)).resize((int(w), int(h)), Image.LANCZOS)


def spot(state, name, pg, zoom):
    """Where a part of the page is on the canvas; pg = the page area of the browser."""
    x, cw = zoom
    u = (pg[2] - pg[0]) / cw
    a, b, c, d = boxes()[state][name]
    fx, fy = lambda q: min(max(pg[0] + (q - x) * u, pg[0]), pg[2]), lambda q: min(max(pg[3] + q * u, pg[1]), pg[3])
    return fx(a), fy(b), fx(c), fy(d)


def live(img, lt, k, zoom, *steps, box=RIGHT):
    """The browser going through the steps: first, (time, state)... Returns the page area."""
    return browser(img, box, k, lambda w, h: fades(lt, lambda s: shot(s, w, h, *zoom), *steps))[0]


@functools.lru_cache(maxsize=6)
def site(kind, w):
    im = Image.open(SITE / f"full_{kind}.png").convert("RGBA")
    return im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)


def part(kind, w, h, y):
    """w x h px of the finished website, scrolled down by y CSS px."""
    im = site(kind, w)
    y = min(max(0, int(y * w / M.FULL[kind][0])), im.height - int(h))
    return im.crop((0, y, int(w), y + int(h)))


@functools.lru_cache(maxsize=8)
def web(name, w, h):
    """The real cdnjs page, or the page of an icon on fontawesome.com with its banner closed."""
    im = Image.open(SITE / f"web_{name}.png").convert("RGBA")
    H = round(im.width * h / w)
    if name == "cdnjs":
        return im.crop((0, CDN_Y, im.width, CDN_Y + H)).resize((int(w), int(h)), Image.LANCZOS)
    out = Image.new("RGBA", (im.width, H), WHITE + (255,))
    out.paste(im.crop((0, 430, im.width, 515)), (0, 0))       # the title, then the icon and its code
    out.paste(im.crop((0, 770, im.width, 1460)), (0, 100))
    return out.resize((int(w), int(h)), Image.LANCZOS)


CDN_Y = 240
on_web = lambda pg, x, y: (pg[0] + x * (pg[2] - pg[0]) / 1770, pg[1] + y * (pg[2] - pg[0]) / 1770)      # px of the picture -> canvas


def icon_pic(i, size):
    """The icon itself, white, cut out of the finished footer."""
    return _icon(i, int(size))


@functools.lru_cache(maxsize=6)
def _icon(i, size):
    im = Image.open(SITE / "copy2.png").convert("L")
    a, b, c, d = boxes()["copy2"][f"i{i}"]
    im = im.crop([round(v) for v in (a * M.Q, im.height + b * M.Q, c * M.Q, im.height + d * M.Q)])
    lo, hi = im.getextrema()
    im = im.point(lambda v: int(max(0, v - lo - 12) * 255 / (hi - lo - 12))).resize((round(size * im.width / im.height), size), Image.LANCZOS)
    out = Image.new("RGBA", im.size, WHITE + (0,))
    out.putalpha(im)
    return out


def put_icon(img, i, cx, cy, size, k):
    if k > 0:
        im = icon_pic(i, size)
        L4.paste_alpha(img, im, (int(cx - im.width / 2), int(cy - im.height / 2)), float(k))


def zone(img, b, k, s="", size=28, col=None):
    """A space on the page (margin, gap, padding)."""
    if b[3] - b[1] > 1 and b[2] - b[0] > 1:
        shape(img, k, lambda d: d.rectangle(b, fill=col or Q.ORANGE_Z))
        if s:
            write(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), s, mono(size), NAVY_, k)


def pointer(img, k, *stops, lt=0.0, hand=False):
    """The mouse: first place, then (time it arrives, place)..."""
    x, y = stops[0]
    for t, (a, b) in stops[1:]:
        g = ease_io(seg(lt, t - 0.7, t))
        x, y = x + (a - x) * g, y + (b - y) * g
    P.mouse(img, lambda p, q: (p, q), (x, y), k, hand=hand)


mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


# ---------------------------------------------------------------- code
FOOT, LOGO, NAME, SOC, LINK, HOV, COPY = range(7)
FINAL = [M.RULES[s] for s in M.SEL]
NOTE = [("note", "<!-- footer section -->", P.GRAY)]
NOTE_CSS = [("note", "/* footer section */", P.GRAY)]


def css(*items, note=False):
    """The footer rules of styles.css on screen: (rule, declarations), (rule, "fold", lines) or a number = lines above that
    are scrolled away. Returns rows and line numbers."""
    rows, nums, ln = ([NOTE_CSS], [M.LINE0], M.LINE0 + 1) if note else ([], [], M.LINE0 + 1)
    for it in items:
        if isinstance(it, int):
            ln += it
            continue
        r, decl, *n = it
        name = M.SEL[r]
        if decl == "fold":
            rows.append([(f"s{r}", name, SKY), (f"s{r}", " { ... }", SOFT)]); nums.append(ln)
            ln += n[0] if n else len(FINAL[r]) + 2
            continue
        rows.append([(f"s{r}", name, SKY), (f"s{r}", " {", SOFT)]); nums.append(ln); ln += 1
        for p, v in decl:
            j = [q for q, _ in FINAL[r]].index(p)                 # a part keeps its number when a line comes in later
            rows.append([(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {v}", GREEN), (f"v{r}{j}", ";", SOFT)]); nums.append(ln); ln += 1
        rows.append([(f"e{r}", "}", SOFT)]); nums.append(ln); ln += 1
    return rows, nums


above = lambda r: sum(len(d) + 2 for d in FINAL[:r])             # lines of the finished rules before rule r


def rows(first, *items):
    """index.html: items = (line of HTML, how many lines it takes in the file)."""
    out, nums, ln = [], [], first
    for r, n in items:
        out.append(r); nums.append(ln if n else "")
        ln += n
    return out, nums


def code(img, k, rows_, a=None, size=44, html=False):
    area, _ = vscode(img, LEFT, k, tabs=TABS, active=0 if html else 1)
    return editor(img, area, k, *rows_, size if html else min(size, 41), a)      # 41: room for three-digit line numbers


def footer(links=0, icons=0, p=False, cls=(False, False, False), lib=1):
    """index.html from the end of the Skills Section; links = how many <a>, icons = how many of them have their <i>."""
    c = lambda i, s: [(f"c{i}", f' class="{s}"')] if cls[i] else []
    r = [(line(("sk", '<section class="skills-section"> ... </section>')), M.HTML0 - M.SKILLS0), (NOTE, 2),
         (line(("f", "<footer"), *c(0, "footer"), ("f", ">")), 1),
         (line(("h", "  <h2"), *c(1, "footer-logo"), ("h", ">"), ("he_", "Heng "), ("sp", "<span>"), ("ro_", "Rotha"), ("sp", "</span>"), ("h", "</h2>")), 1)]
    if links:
        r.append((line(("d", "  <div"), *c(2, "social-links"), ("d", ">")), 1))
        for i in range(1, links + 1):
            r.append((line((f"a{i}", '    <a href="">'), *([(f"i{i}", f'<i class="fa-brands fa-{M.ICONS[i - 1]}"></i>')] if i <= icons else []), (f"a{i}", "</a>")), 1))
        r.append((line(("d", "  </div>")), 1))
    else:
        r.append((line(("d", "  <div></div>")), 1))
    if p:
        r.append((line(("p", "  <p>"), ("en_", "&copy;"), ("yr_", " 2026 Heng Rotha. All rights reserved."), ("p", "</p>")), 1))
    r.append((line(("f", "</footer>")), 1))
    return rows(M.SKILLS0 - 1 + lib, *r)                      # one line less before the Font Awesome link is there


# ================================================================ 00 what we build
def s00(img, lt, dur):
    """The Skills Section and the finished footer are both on screen from frame 0."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 7", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Build the Footer Section", 88, WHITE)
    txt(img, (S.W / 2, 280), "with HTML & CSS", 50, GOLD_HI)
    tl, tf, tb, tn, ti, tc = (at(n, s, dur) for s in ("មេរៀនមុន", "Footer Section", "មានផ្ទៃខាងក្រោយ", "មានឈ្មោះ Logo", "មាន Icon", "អក្សរ Copyright"))
    a, b = (60, 455, 740, 903), (870, 400, 1860, 1015)
    txt(img, (400, 410), "Last Lesson: Skills Section", 40, SOFT)
    txt(img, (1365, 355), "Part 7: Footer Section", 40, GOLD_HI)
    browser(img, a, 1, lambda w, h: part("desktop", w, h, boxes()["full"]["desktop"][3] - 1440 * h / w))      # without the footer
    pg = live(img, lt, 1, NEXT, "copy2", box=b)
    outline(img, a, on(lt, tl, tf), SOFT, 6, 6, 32)
    P.C.H.arrow(img, (762, 690), (848, 690), 1, GOLD, 12)
    outline(img, b, come(lt, tf), GOLD, 6, 6, 32)
    f = spot("copy2", "foot", pg, NEXT)
    outline(img, (f[0] + 8, f[1] + 8, f[2] - 8, f[3] - 8), on(lt, tb, tn), SKY, 0)
    outline(img, spot("copy2", "logo", pg, NEXT), on(lt, tn, ti), GREEN, 8)
    outline(img, union([spot("copy2", f"a{i}", pg, NEXT) for i in (1, 2, 3)]), on(lt, ti, tc), PINK, 7)
    outline(img, spot("copy2", "p", pg, NEXT), come(lt, tc), GOLD, 8)
    finish(img)


# ================================================================ 01-05 the HTML
def s01(img, lt, dur):
    n = "01"
    title(img, "Create the Footer", 1)
    k = come(lt, 0.0, 0.4)
    tx, ts, tf, th, tw, tr, tp, td = (at(n, s, dur) for s in ("ហ្វាល់ Index", "Skills Section", "Footer Tag", "Heading Tag", "Heng Rotha", "ពាក្យ Rotha", "Span Tag", "Div មួយ"))
    a = {"note": come(lt, ts + 1.2), "f": come(lt, tf), "h": come(lt, th), "he_": come(lt, tw), "ro_": come(lt, tw + 0.2), "sp": come(lt, tp), "d": come(lt, td)}
    b = code(img, k, footer(lib=0), a, 46, True)
    ring(img, wide(b["sk"]), SOFT, on(lt, ts, tf), 2, 4)
    ring(img, wide(b["f"]), SKY, on(lt, tf, th), 2, 4)
    ring(img, wide(b["h"]), GOLD, on(lt, th, tr), 2, 4)
    inline(img, PINK, on(lt, tr, td), b["sp"], b["ro_"])
    ring(img, wide(b["d"]), GREEN, come(lt, td), 2, 4)
    pg = live(img, lt, k, LEFT_ZOOM, "none", (tw + 0.5, "struct"))
    outline(img, spot("struct", "logo", pg, LEFT_ZOOM), on(lt, tw + 1.2, tr), GOLD, -1, 5, 8)
    outline(img, spot("struct", "name", pg, LEFT_ZOOM), on(lt, tr, td), PINK, -1, 5, 8)
    say(img, lt, [(0.4, "Start with HTML", "index.html", SKY), (ts, "Below the Skills Section", "ខាងក្រោម Skills Section", SKY), (tf, "The footer Tag", "<footer> ... </footer>", SKY), (th, "The h2 Tag", "for the name: Heng Rotha", GOLD_HI), (tr, "Rotha in a span Tag", "it gets its own color later", PINK), (td, "An Empty div", "for the icons", GREEN)])
    finish(img)


def search(w, h, typed_):
    """A simple search page; typed_ 0..1 = the words, then the result."""
    im = Image.new("RGBA", (int(w), int(h)), WHITE + (255,))
    s = "font awesome cdn"
    s = s[:int(len(s) * min(1, typed_))]
    INK, GR = (30, 38, 60), (110, 122, 146)
    shape(im, 1, lambda d: d.rounded_rectangle((60, 50, w - 60, 128), 39, fill=(246, 248, 252, 255), outline=(190, 200, 218, 255), width=3))
    shape(im, 1, lambda d: (d.ellipse((92, 74, 118, 100), outline=GR + (255,), width=5), d.line((115, 97, 127, 109), fill=GR + (255,), width=6)))
    keep = len(NOTES)
    txt(im, (150, 89), s + ("|" if typed_ < 1 else ""), 40, INK, 1, "lm", "Medium")
    k = min(1.0, max(0.0, typed_ - 1.1) * 4)
    if k:
        txt(im, (70, 210), "cdnjs.com", 30, GR, k, "lm", "Medium")
        txt(im, (70, 262), "font-awesome - Libraries - cdnjs", 46, (26, 80, 190), k, "lm", "Medium")
        txt(im, (70, 316), "The iconic SVG, font, and CSS toolkit", 30, GR, k, "lm", "Medium")
        for y, c in ((400, 0.55), (440, 0.8), (480, 0.66)):       # other results, not readable on purpose
            shape(im, k, lambda d: d.rounded_rectangle((70, y, 70 + w * c * 0.8, y + 18), 9, fill=(228, 233, 242, 255)))
    del NOTES[keep:]
    return im


def s02(img, lt, dur):
    n = "02"
    title(img, "Connect Font Awesome", 1)
    k = come(lt, 0.0, 0.4)
    tb, ts, tc, tl, tp, th = (at(n, s, dur) for s in ("យើងបើក Browser", "ស្វែងរកពាក្យ", "ស៊ីឌីអិន ជេអេស", "Copy Link Tag", "Paste", "Head Tag"))
    go = tc + 0.3
    if lt < tp - 0.2:
        url = "cdnjs.com/libraries/font-awesome" if lt >= go else "search"

        def draw(w, h):
            old = search(w, h, (lt - ts) / 1.5 if lt > ts else 0.0)
            g = ease_io(seg(lt, go, go + 0.5))
            return old if g <= 0 else web("cdnjs", w, h) if g >= 1 else Image.blend(old, web("cdnjs", w, h), g)
        kb = k * (1 - come(lt, tp - 0.55, 0.3))
        pg, _ = browser(img, BIG, kb, draw, tab="Font Awesome" if lt >= go else "New Tab", url=url)
        res = (pg[0] + 60, pg[1] + 185, pg[0] + 860, pg[1] + 340)
        outline(img, res, on(lt, ts + 2.1, go) * kb, GOLD, 0)
        x0, y0 = on_web(pg, 24, 620 - CDN_Y + 24)
        x1, y1 = on_web(pg, 1750, 710 - CDN_Y - 20)
        outline(img, (x0, y0, x1, y1), on(lt, go + 0.9, tp) * kb, GOLD, 3, 6, 10)
        b = on_web(pg, 1677, 666 - CDN_Y)
        pointer(img, come(lt, ts + 1.8) * kb, (pg[0] + 950, pg[1] + 480), (go - 0.1, (res[0] + 300, res[1] + 80)), (tl, b), lt=lt, hand=True)
        kc = on(lt, tl + 0.15, tp) * kb
        shape(img, kc, lambda d: d.rounded_rectangle((b[0] - 260, b[1] + 46, b[0] + 30, b[1] + 106), 16, fill=(34, 170, 94, 255)))
        txt(img, (b[0] - 115, b[1] + 76), "Copy Link Tag", 34, WHITE, kc)
    else:
        kv = come(lt, tp - 0.2)
        area, _ = vscode(img, BIG, kv, tabs=TABS, active=0)
        fa = [(line(("l", '  <link rel="stylesheet"')), 1), ([("l", "    href=", GOLD), ("l", '"https://cdnjs.cloudflare.com/ajax/libs/', GREEN)], 0), ([("l2", '    font-awesome/7.0.1/css/all.min.css"', GREEN)], 0), (line(("l", '    integrity="sha512-2SwdPD6INVrV/..." ... />')), 0)]
        g = come(lt, tp + 0.3)
        b = editor(img, area, kv, *rows(3, (line(("hd", "<head>")), 1), (line(("m", '  <meta charset="UTF-8" />')), 1), (line(("m", '  <meta name="viewport" content=" ... " />')), 1), (line(("c", '  <link rel="stylesheet" href="styles.css" />')), 1), *fa, (line(("he", "</head>")), 1)), 40, {"l": g, "l2": g})
        ring(img, wide(b["l"], b["l2"]), GREEN, come(lt, tp + 0.6), 4, 5)
        inline(img, GOLD, come(lt, th), b["hd"])
        inline(img, GOLD, come(lt, th), b["he"])
    T.side(img, lt, k, (("1. Search", "font awesome cdn", SKY, ts), ("2. cdnjs.com", "font-awesome", GOLD_HI, tc), ("3. Copy Link Tag", "all.min.css", PINK, tl), ("4. Paste in <head>", "index.html", GREEN, tp)), dur + 9)
    say(img, lt, [(0.4, "We Need the Library", "Font Awesome = icons for websites", SKY), (ts, "Search: font awesome cdn", "ស្វែងរក", SKY), (tc, "Open cdnjs.com", "the library: font-awesome", GOLD_HI), (tl, "Copy Link Tag", "the file all.min.css", PINK), (tp, "Paste It in the head Tag", "index.html", GREEN)])
    finish(img)


def s03(img, lt, dur):
    n = "03"
    title(img, "Add the Social Icons", 1)
    k = come(lt, 0.0, 0.4)
    td, ta, tg, t1, t2, t3, tc, ti = (at(n, s, dur) for s in ("Div នៅក្នុង", "A Tag ចំនួនបី", "យើងចូលទៅគេហទំព័រ", "Facebook", "LinkedIn", "GitHub", "បន្ទាប់មក យើង Copy", "ម្ដងមួយៗ"))
    names = ("Facebook", "LinkedIn", "GitHub")
    if tg <= lt < tc - 0.2:
        kb = come(lt, tg, 0.3) * (1 - come(lt, tc - 0.5, 0.3))
        sw = (t2 - 0.1, t3 - 0.1)
        now = sum(lt >= t for t in sw)
        pg, _ = browser(img, BIG, kb, lambda w, h: fades(lt, lambda s: web(s, w, h), "facebook", (sw[0], "linkedin"), (sw[1], "github")), tab="Font Awesome", url=f"fontawesome.com/icons/{M.ICONS[now]}")
        x0, y0 = on_web(pg, 935, 940 - 670 - 14)
        x1, y1 = on_web(pg, 1455, 985 - 670 + 14)
        outline(img, (x0, y0, x1, y1), come(lt, t1) * kb, GOLD, 2, 6, 10)
        ts = (t1, t2, t3, dur)
        for i, s in enumerate(names):
            y, kk = 215 + i * 208, max(0.4 * kb, come(lt, ts[i]) * kb)
            lit = ts[i] <= lt < ts[i + 1]
            card(img, (1240, y, 1860, y + 195), kk, GOLD if lit else WHITE, glow=1.0 if lit else 0.0)
            put_icon(img, i + 1, 1335, y + 97, 84, kk)
            txt(img, (1420, y + 72), s, 52, GOLD_HI if lit else WHITE, kk, "lm")
            write(img, (1420, y + 134), f"fa-{M.ICONS[i]}", mono(32), SOFT, kk, "lm")
    else:
        kv = k * (1 - come(lt, tg - 0.35, 0.3)) if lt < tg else come(lt, tc - 0.2)
        t_in = [tc + 0.6 + i * max(0.9, (ti - tc) / 3) for i in range(3)]
        here = 0 if lt < tc else 3
        a = {f"a{i}": come(lt, ta + 0.3 * (i - 1)) for i in (1, 2, 3)}
        a.update({f"i{i}": come(lt, t_in[i - 1]) for i in (1, 2, 3)})
        b = code(img, kv, footer(links=3, icons=here), a, 40, True)
        ring(img, wide(b["d"]), SKY, on(lt, td, ta) * kv, 2, 4)
        ring(img, wide(b["a1"], b["a2"], b["a3"]), GOLD, on(lt, ta + 0.6, tg) * kv, 2, 4)
        if here:
            for i in (1, 2, 3):
                inline(img, GREEN, on(lt, t_in[i - 1], t_in[i] if i < 3 else None) * kv, b[f"i{i}"])
        z = (0, 260)
        pg = live(img, lt, kv, z, "struct" if lt < ta else "i0", *((t_in[i] + 0.4, f"i{i + 1}") for i in range(3)))
        if here:
            outline(img, union([spot("i3", f"i{i}", pg, z) for i in (1, 2, 3)]), come(lt, t_in[2] + 1.0) * kv, GREEN, 0, 5, 8)
    say(img, lt, [(0.4, "Back to the div in the Footer", "index.html", SKY), (ta, "3 a Tags", '<a href=""></a>', GOLD_HI), (tg, "Find the 3 Icons", "fontawesome.com", SKY), (tc, "Copy the Code of Each Icon", "paste it inside the a tag", GREEN), (ti, "One by One", "Facebook, LinkedIn, GitHub", GREEN)])
    finish(img)


def s04(img, lt, dur):
    n = "04"
    title(img, "The Copyright Text", 1)
    k = come(lt, 0.0, 0.4)
    td, tp, ts, te, tn, ty = (at(n, s, dur) for s in ("Div របស់ Icon", "Paragraph Tag", "ដើម្បីបង្ហាញ", "Code ពិសេស", "Entity", "ពីរពាន់"))
    b = code(img, k, footer(3, 3, True), {"p": come(lt, tp), "en_": come(lt, te), "yr_": come(lt, ty)}, 40, True)
    ring(img, wide(b["d"], b["a1"], b["i1"]), SOFT, on(lt, td, tp), 2, 4)
    ring(img, wide(b["p"]), SKY, on(lt, tp, ts), 2, 4)
    inline(img, PINK, on(lt, te, ty), b["en_"])
    ring(img, wide(b["p"], b["yr_"]), GREEN, come(lt, ty), 2, 4)
    z = (0, 320)
    pg = live(img, lt, k, z, "i3", (ty + 0.6, "copy"))
    kc = come(lt, te)
    q = (1280, 400, 1800, 520)                                   # on the empty part of the page
    card(img, q, kc, PINK, glow=1.0)
    write(img, (1415, 460), "&copy;", mono(50), PINK, kc)
    P.C.H.arrow(img, (1540, 460), (1620, 460), float(kc), GOLD, 10)
    txt(img, (1705, 460), "©", 76, WHITE, kc)
    outline(img, spot("copy", "p", pg, z), come(lt, ty + 1.3), GREEN, 0, 5, 8)
    say(img, lt, [(0.4, "Below the Icons", "ខាងក្រោម Icon", SKY), (tp, "The p Tag", "<p> ... </p>", SKY), (ts, "The Copyright Sign", "©", GOLD_HI), (tn, "HTML Entity: &copy;", "a code for a special sign", PINK), (ty, "2026 Heng Rotha", "All rights reserved.", GREEN)])
    finish(img)


def s05(img, lt, dur):
    n = "05"
    title(img, "Give Each Element a Class", 1)
    k = come(lt, 0.0, 0.4)
    ts_ = tf, tl, ts = tuple(at(n, s, dur) for s in ("Class ឈ្មោះថា Footer។", "Class ឈ្មោះថា Footer-logo", "Class ឈ្មោះថា Social-links"))
    b = code(img, k, footer(3, 3, True, [lt >= t for t in ts_]), {f"c{i}": come(lt, t) for i, t in enumerate(ts_)}, 40, True)
    cols = (SKY, GOLD, GREEN)
    for i, (t, e, c) in enumerate(zip(ts_, (tl, ts, None), cols)):
        if f"c{i}" in b:
            inline(img, c, on(lt, t, e), b[f"c{i}"])
    z = (0, 320)
    pg = live(img, lt, k, z, "copy")
    f = spot("copy", "foot", pg, z)
    outline(img, (f[0] + 3, f[1], f[2] - 3, f[3] - 3), on(lt, tf, tl), SKY, 0, 6, 8)
    outline(img, spot("copy", "logo", pg, z), on(lt, tl, ts), GOLD, -1, 5, 8)
    outline(img, union([spot("copy", f"i{i}", pg, z) for i in (1, 2, 3)]), come(lt, ts), GREEN, 0, 5, 8)
    say(img, lt, [(0.4, "Names for Our Elements", "class", SKY), (tf, "footer", "the footer tag", SKY), (tl, "footer-logo", "the name: h2", GOLD_HI), (ts, "social-links", "the div with the 3 icons", GREEN)])
    finish(img)


# ================================================================ 06-12 the CSS
def s06(img, lt, dur):
    n = "06"
    title(img, "Style the Footer", 1)
    k = come(lt, 0.0, 0.4)
    ts, tb, tb2, tt, tt2, tp, tp2, t0, tr = (at(n, s, dur) for s in ("Class Footer", "Background Color", "សញ្ញាទ្រង់ជ្រូក", "Text Align", "Center", "Padding", "ហុកសិប", "ហើយ សូន្យ", "ខាងឆ្វេង"))
    cues = ((0, tb, tb2), (1, tt, tt2), (2, tp, tp2))
    a = {**opens(lt, FOOT, cues, ts), "note": come(lt, 1.0)}
    b = code(img, k, css((FOOT, FINAL[FOOT]), note=True), a, 50)
    ring(img, wide(b["s0"]), SKY, on(lt, ts, tb), 4, 4)
    typed(img, lt, b, FOOT, cues)
    pg = live(img, lt, k, WHOLE, "copy", (tb2 + 1.6, "foot1"), (tt2 + 0.4, "foot2"), (tp2 + 0.5, "foot3"))
    kc = on(lt, tb2, None)
    shape(img, kc, lambda d: d.rounded_rectangle((760, 680, 865, 780), 20, fill=(12, 18, 34, 255), outline=WHITE + (255,), width=4))
    write(img, (890, 708), "#0c1222", mono(40), GREEN, kc, "lm")
    txt(img, (890, 754), "a very dark blue", 30, WHITE, kc, "lm", "Medium")
    f, l, p = (spot("foot3", q, pg, WHOLE) for q in ("foot", "logo", "p"))
    kz = come(lt, tp2 + 1.1)
    zone(img, (f[0], f[1], f[2], l[1]), kz, "60px", 26)
    zone(img, (f[0], p[3], f[2], f[3]), kz, "60px", 26)
    say(img, lt, [(0.4, "Open styles.css", "the style of the footer", SKY), (ts, ".footer", "the class of the footer", SKY), (tb, "background-color", "#0c1222", GREEN), (tt, "text-align: center", "អក្សរនៅចំកណ្ដាល", GREEN), (tp, "padding: 60px 0", "60px: top and bottom", GREEN), (t0, "0: Left and Right", "ខាងឆ្វេង និងខាងស្ដាំ", GREEN)])
    finish(img)


def s07(img, lt, dur):
    n = "07"
    title(img, "Style the Name", 1)
    k = come(lt, 0.0, 0.4)
    ts, tf, tf2, tw, tw2, tm, tm2, tr, tp, tc, tc2 = (at(n, s, dur) for s in ("Class Footer-logo", "Font Size", "មួយក្បៀស", "Font Weight", "ប្រាំមួយរយ", "Margin Bottom", "ម្ភៃ", "ពាក្យ Rotha", "Span Tag", "យើងប្ដូរពណ៌", "Deep Sky Blue"))
    cues = ((0, tf, tf2), (1, tw, tw2), (2, tm, tm2))
    b = code(img, k, css((FOOT, "fold"), (LOGO, FINAL[LOGO]), (NAME, FINAL[NAME])), {**opens(lt, LOGO, cues, ts), **opens(lt, NAME, ((0, tc, tc2),), tr)}, 48)
    ring(img, wide(b["s1"]), SKY, on(lt, ts, tf), 3, 4)
    typed(img, lt, b, LOGO, cues, tr)
    ring(img, wide(b["s2"]), SKY, on(lt, tr, tc), 3, 4)
    typed(img, lt, b, NAME, ((0, tc, tc2),))
    pg = live(img, lt, k, MID, "foot3", (tf2 + 0.5, "logo1"), (tw2 + 0.4, "logo2"), (tm2 + 0.4, "logo3"), (tc2 + 0.4, "name1"))
    outline(img, spot("foot3", "logo", pg, MID), on(lt, ts, tf2 + 0.4), GOLD, 5, 5, 10)
    l, q = spot("logo3", "logo", pg, MID), spot("logo3", "i1", pg, MID)
    zone(img, (l[0], l[3], l[2], q[1]), on(lt, tm2 + 1.0, tr), "20px", 22)
    outline(img, spot("name1", "name", pg, MID), come(lt, tc2 + 1.0), GREEN, 5, 5, 10)
    say(img, lt, [(0.4, "The Name in the Footer", "Heng Rotha", SKY), (ts, ".footer-logo", "the class of the h2", SKY), (tf, "font-size: 1.8rem", "bigger letters", GREEN), (tw, "font-weight: 600", "bold letters", GREEN), (tm, "margin-bottom: 20px", "space under the name", GREEN), (tr, ".footer-logo span", "the word Rotha", SKY), (tc, "color: deepskyblue", "like the other headings", GREEN)])
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "Icons in a Row", 1)
    k = come(lt, 0.0, 0.4)
    ts, td, td2, tj, tj2, tr, tg, tg2, tm, tm2 = (at(n, s, dur) for s in ("Class Social-links", "Display", "Flex", "Justify Content", "Center", "ដើម្បីឱ្យ", "Gap", "ដប់ប្រាំ", "Margin Bottom", "ម្ភៃប្រាំ"))
    cues = ((0, td, td2), (1, tj, tj2), (2, tg, tg2), (3, tm, tm2))
    b = code(img, k, css((FOOT, "fold"), (LOGO, "fold"), (NAME, "fold"), (SOC, FINAL[SOC])), opens(lt, SOC, cues, ts), 48)
    ring(img, wide(b["s3"]), SKY, on(lt, ts, td), 3, 4)
    typed(img, lt, b, SOC, cues)
    pg = live(img, lt, k, NEAR, "name1", (td2 + 0.3, "soc1"), (tj2 + 0.4, "soc2"), (tg2 + 0.5, "soc3"), (tm2 + 0.5, "soc4"))
    outline(img, union([spot("name1", f"i{i}", pg, NEAR) for i in (1, 2, 3)]), on(lt, ts, td2 + 0.2), GOLD, 5, 5, 10)
    q = [spot("soc3", f"a{i}", pg, NEAR) for i in (1, 2, 3)]
    kg = on(lt, tg2 + 1.1, tm2 + 0.4)
    for a, c in zip(q, q[1:]):
        zone(img, (a[2], a[1], c[0], a[3]), kg)
    write(img, ((q[0][0] + q[2][2]) / 2, q[0][1] - 24), "15px", mono(28), GOLD_HI, kg)
    d, p = spot("soc4", "soc", pg, NEAR), spot("soc4", "p", pg, NEAR)
    zone(img, (p[0], d[3], p[2], p[1]), come(lt, tm2 + 1.2), "25px", 26)
    say(img, lt, [(0.4, "The 3 Icons", "Facebook, LinkedIn, GitHub", SKY), (ts, ".social-links", "the div around the icons", SKY), (td, "display: flex", "side by side", GREEN), (tj, "justify-content: center", "នៅចំកណ្ដាល", GREEN), (tg, "gap: 15px", "space between the icons", GREEN), (tm, "margin-bottom: 25px", "space above the text below", GREEN)])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    title(img, "Round Icon Buttons", 1)
    k = come(lt, 0.0, 0.4)
    tr, ts, tw, tv, td, ta, tj, tq, tq2, tb, to, tc, tt, tt2, tx, tx2 = (at(n, s, dur) for s in ("ប៊ូតុងរាងមូល", "Selector", "វីត", "សែសិបប្រាំ", "Display Flex", "Align Items", "Justify Content", "Border Radius", "ហាសិប", "Background", "Border ពណ៌", "Icon ពណ៌ស", "Transition", "សូន្យក្បៀស", "Text Decoration", "None"))
    cues = ((0, tw, tv), (1, tw + 0.5, tv + 0.3), (2, td, td + 0.5), (3, ta, ta + 0.7), (4, tj, tj + 0.9), (5, tq, tq2), (6, tb, tb + 0.5), (7, to, to + 0.5), (8, tc, tc + 0.5), (9, tt, tt2), (10, tx, tx2))
    b = code(img, k, css(above(LINK), (LINK, FINAL[LINK])), opens(lt, LINK, cues, ts), 38)
    ring(img, wide(b["s4"]), SKY, on(lt, ts, tw), 1, 4)
    typed(img, lt, b, LINK, cues)
    pg = live(img, lt, k, NEAR, "soc4", (tv + 0.6, "link2"), (td + 0.7, "link3"), (ta + 0.9, "link4"), (tj + 1.1, "link5"), (tq2 + 0.4, "link6"), (tb + 0.7, "link7"), (to + 0.7, "link8"), (tc + 0.7, "link9"), (tt2 + 0.3, "link10"), (tx2 + 0.3, "link11"))
    for i in (1, 2, 3):                                       # the boxes cannot be seen yet
        outline(img, spot("link5", f"a{i}", pg, NEAR), on(lt, tv + 1.1, tq2 + 0.4), GOLD, 0, 3, 2)
        outline(img, spot("link11", f"a{i}", pg, NEAR), on(lt, tq2 + 0.6, tb + 0.7), GOLD, 0, 3, 40)
        outline(img, spot("link11", f"a{i}", pg, NEAR), come(lt, tx2 + 0.8), GREEN, 7, 4, 50)
    q = spot("link5", "a1", pg, NEAR)
    write(img, ((q[0] + spot("link5", "a3", pg, NEAR)[2]) / 2, q[3] + 22), "45px x 45px", mono(26), GOLD_HI, on(lt, tv + 1.1, td + 0.3))
    say(img, lt, [(0.4, "From Icons to Buttons", "ប៊ូតុងរាងមូល", GOLD_HI), (ts, ".social-links a", "every a tag in the div", SKY), (tw, "45px and 45px", "width and height", GREEN), (td, "Flex + Center", "the icon is in the middle", GREEN), (tq, "border-radius: 50%", "a circle", GREEN), (tb, "See-Through White", "background and border: rgba( ... )", GREEN), (tc, "color: white", "white icons", GREEN), (tt, "transition: all 0.3s ease", "a smooth change", GREEN), (tx, "text-decoration: none", "no line under the link", GREEN)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "The Hover Effect", 1)
    k = come(lt, 0.0, 0.4)
    ts, tm, tb, tp, tc, tc2, tx, tx2 = (at(n, s, dur) for s in ("Selector", "Mouse", "Background និង", "Deep Sky Blue", "ហើយ Icon", "ពណ៌ខៀវចាស់", "Box Shadow", "ពណ៌ខៀវស្រាល"))
    hv = M.HOV0
    cues = ((0, tb, tp), (1, tc, tc2), (3, tb + 0.4, tp + 0.4), (4, tx, tx2))
    b = code(img, k, css(above(LINK), (LINK, "fold"), (HOV, hv)), opens(lt, HOV, cues, ts), 42)
    ring(img, wide(b["s5"]), SKY, on(lt, ts, tb), 3, 4)
    for j, t, e in ((0, tb, tc), (3, tb + 0.4, tc), (1, tc, tx), (4, tx, None)):
        ring(img, wide(b[f"p5{j}"], b[f"v5{j}"]), GREEN, on(lt, t, e), 1, 4)
    # the states add background, color, border-color, box-shadow in file order
    pg = live(img, lt, k, NEAR, "link11", (tp + 0.5, "hov1"), (tc2 + 0.4, "hov3"), (tx2 + 0.5, "hov4"))
    a = spot("link11", "a1", pg, NEAR)
    pointer(img, come(lt, 0.8) * k, (1760, 560), (tm + 0.3, (mid(a)[0] + 14, mid(a)[1] + 32)), lt=lt, hand=True)
    say(img, lt, [(0.4, "A Hover Effect", "for the icons", SKY), (ts, ".social-links a:hover", "only when the mouse is on it", SKY), (tm, "The Mouse on an Icon", "ដាក់ Mouse លើ Icon", GOLD_HI), (tb, "background + border-color", "deepskyblue", GREEN), (tc, "color: #0c1222", "like the background of the footer", GREEN), (tx, "box-shadow", "0 10px 20px rgba(0, 191, 255, 0.3)", GREEN)])
    finish(img)


def hover(img, lt, k, first, name, times, t_end, extra=()):
    """The mouse goes over the three icons, one after the other. Returns the page area."""
    steps = [(t, f"{name}{i}") for i, t in enumerate(times, 1)]
    pg = live(img, lt, k, NEAR, first, *extra, *steps, *([(t_end, "copy2")] if t_end else []))
    c = [mid(spot("copy2", f"a{i}", pg, NEAR)) for i in (1, 2, 3)]
    out = [(t_end + 0.6, (1760, 560))] if t_end else []
    pointer(img, come(lt, times[0] - 1.0) * k, (1760, 560), *((t + 0.15, (x + 14, y + 32)) for t, (x, y) in zip(times, c)), *out, lt=lt, hand=True)
    return pg


def s11(img, lt, dur):
    n = "11"
    title(img, "Style the Copyright Text", 1)
    k = come(lt, 0.0, 0.4)
    ts, tc, tc2, tf, tf2, tl = (at(n, s, dur) for s in ("Selector", "យើងដាក់អក្សរ", "សញ្ញាទ្រង់ជ្រូក", "Font Size", "សូន្យក្បៀស", "ឥឡូវនេះ យើងទៅ"))
    b = code(img, k, css((FOOT, "fold"), (LOGO, "fold"), (NAME, "fold"), (SOC, "fold"), (LINK, "fold"), (HOV, "fold", len(M.HOV0) + 2), (COPY, FINAL[COPY])), opens(lt, COPY, ((0, tc, tc2), (1, tf, tf2)), ts), 46)
    ring(img, wide(b["s6"]), SKY, on(lt, ts, tc), 3, 4)
    typed(img, lt, b, COPY, ((0, tc, tc2), (1, tf, tf2)), tl)
    d = (dur - tl - 1.6) / 3
    pg = hover(img, lt, k, "link11", "on", [tl + 1.0 + i * d for i in range(3)], None, ((tc2 + 1.0, "copy1"), (tf2 + 0.4, "copy2")))
    outline(img, spot("copy1", "p", pg, NEAR), on(lt, ts, tf2 + 0.4), GOLD, 5, 5, 10)
    outline(img, spot("copy2", "p", pg, NEAR), on(lt, tf2 + 0.9, tl + 0.3), GREEN, 5, 5, 10)
    say(img, lt, [(0.4, "The Text at the Bottom", "© 2026 Heng Rotha", SKY), (ts, ".footer p", "the p inside .footer", SKY), (tc, "color: #64748b", "a gray color", GREEN), (tf, "font-size: 0.9rem", "a little smaller", GREEN), (tl, "Look at the Browser", "មើលលទ្ធផល", GOLD_HI)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "Icons that Float Up", 1)
    k = come(lt, 0.0, 0.4)
    tu, tm, ts, tt, tt2, tv, tn, tw = (at(n, s, dur, q) for s, q in (("អណ្ដែត", 0), ("Mouse", 0), ("Selector", 0), ("Transform", 0), ("Translate", 0), ("ដក ប្រាំ", 0), ("ឥឡូវនេះ", 0), ("អណ្ដែត", 1)))
    new = lt >= tt - 0.3
    g = come(lt, tt - 0.3, 0.3)
    b = code(img, k, css(above(LINK), (LINK, "fold"), (HOV, FINAL[HOV] if new else M.HOV0), (COPY, "fold")), {"p52": come(lt, tt), "v52": come(lt, tt2)} if new else {}, 42)
    ring(img, wide(b["s5"]), SKY, on(lt, ts, tt), 3, 4)
    if new:
        ring(img, wide(b["p52"], b["v52"]), GREEN, come(lt, tt2) * g, 1, 4)
    d = (dur - tn - 1.4) / 3
    pg = hover(img, lt, k, "copy2", "lift", [tn + 0.9 + i * d for i in range(3)], None)
    a, u = spot("copy2", "a1", pg, NEAR), spot("lift1", "a1", pg, NEAR)
    kt = on(lt, tv, tn + 0.6)
    x = a[0] - 46
    shape(img, kt, lambda d: [d.line((x - 16, y, a[0] - 6, y), fill=GOLD_HI + (255,), width=3) for y in (a[1], u[1])])
    write(img, (x - 26, (a[1] + u[1]) / 2), "-5px", mono(30), GOLD_HI, kt, "rm")
    say(img, lt, [(0.4, "One More Effect", "ចុងក្រោយ", SKY), (tu, "The Icon Floats Up", "អណ្ដែតឡើងលើបន្តិច", GOLD_HI), (ts, "Back to a:hover", ".social-links a:hover", SKY), (tt, "translateY(-5px)", "5px up", GREEN), (tn, "Test It", "ដាក់ Mouse លើ Icon", GOLD_HI), (tw, "Up, with a Blue Shadow", "the footer is done", GREEN)])
    finish(img)


# ================================================================ 13-14 the whole website, the end
SECTIONS = (("Hero Section", "parts 2 and 3", SKY), ("About Section", "parts 4 and 5", GOLD_HI), ("Skills Section", "part 6", PINK), ("Footer Section", "part 7", GREEN))


def s13(img, lt, dur):
    n = "13"
    title(img, "Our Portfolio Website", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, s, dur) for s, *_ in SECTIONS]
    td, tt, tm, tr = (at(n, s, dur) for s in ("Desktop", "Tablet", "Mobile Phone", "Responsive"))
    top = boxes()["full"]["desktop"]
    y = 0.0
    for t, v in zip(ts[1:], (top[1], top[2], 9999)):
        y += (min(v, top[4] - 680) - y) * ease_io(seg(lt, t - 0.5, t + 0.5))
    t0 = tt - 0.7
    a = ease_io(seg(lt, t0, t0 + 0.8))
    y *= 1 - ease_io(seg(lt, t0, t0 + 0.8))
    w0 = 1150 - 50 * a
    h0 = 611 - a * (611 - min(611, w0 * 0.5 + 65))
    box = (60, int(215 + (611 - h0) / 2), int(60 + w0), int(215 + (611 + h0) / 2))
    browser(img, box, k, lambda w, h: part("desktop", w, h, y))
    outline(img, box, on(lt, td, t0), GREEN, 6, 6, 32)
    if a < 1:
        kk = k * (1 - come(lt, t0 - 0.1, 0.4))
        for i, ((s, sm, c), t) in enumerate(zip(SECTIONS, ts)):
            y0, q = 215 + i * 156, max(0.4, come(lt, t)) * kk
            lit = t <= lt < (ts + [td])[i + 1]
            card(img, (1240, y0, 1860, y0 + 142), q, c if lit else WHITE, glow=1.0 if lit else 0.0)
            txt(img, (1280, y0 + 52), s, 46, c, q, "lm")
            txt(img, (1280, y0 + 102), sm, 32, WHITE, q, "lm", "Medium")
            sign(img, 1800, y0 + 71, 28, "ok", come(lt, t + 0.4) * kk)
    if a > 0:
        for x, w, h, kind, s, t in ((1215, 330, 443, "tablet", "Tablet", tt), (1605, 235, 508, "mobile", "Mobile", tm)):
            f = boxes()["full"][kind]
            end_ = f[-1] - h * M.FULL[kind][0] / w
            sc = end_ * ease_io(seg(lt, tm + 0.6, dur - 0.9))
            device(img, x, 770 - h, w, h, part(kind, w, h, sc), a * k, lt >= t, come(lt, t - 0.3))
            txt(img, (x + w / 2, 816), s, 36, GOLD_HI if lt >= t else SOFT, a * k)
    say(img, lt, [(0.4, "The Website is Ready", "រួចរាល់ហើយ", GREEN), (ts[0], "All 4 Sections", "Hero, About, Skills, Footer", GOLD_HI), (td, "Desktop", "ស្អាតនៅលើ Desktop", GREEN), (tt, "Tablet and Mobile Phone", "the layout changes", GOLD_HI), (tr, "Responsive", "it works on every screen", GREEN)])
    finish(img)


PARTS = ("Project Setup", "Hero Section", "Hero: Responsive", "About Section", "About: Responsive", "Skills Section", "Footer Section")


def s14(img, lt, dur):
    n = "14"
    tl, tk, tg, tj, te = (*(at(n, s, dur) for s in ("វីដេអូចុងក្រោយ", "សូមអរគុណ", "សូមជូនពរ", "ជួបគ្នា")), dur - 3.0)
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Series Complete", out)
        top = boxes()["full"]["desktop"]
        y = (top[4] - 680) * ease_io(seg(lt, 1.0, tg))
        browser(img, BIG, k, lambda w, h: part("desktop", w, h, y))
        outline(img, BIG, come(lt, tk) * out, GREEN, 6, 6, 32)
        for i, s in enumerate(PARTS):
            b = (1240, 215 + i * 88, 1860, 215 + i * 88 + 78)
            kk = come(lt, 0.3 + i * 0.22) * out
            card(img, b, kk, GOLD if i == 6 else WHITE, glow=1.0 if i == 6 else 0.0, r=22)
            txt(img, (1275, b[1] + 39), f"Part {i + 1}", 32, SOFT, kk, "lm", "Medium")
            txt(img, (1400, b[1] + 39), s, 40, GOLD_HI if i == 6 else WHITE, kk, "lm")
            sign(img, 1812, b[1] + 39, 24, "ok", kk)
        for t, e, s, sm in ((0.4, tk, "The Last Video of the Series", "Portfolio Website with HTML & CSS"), (tk, tg, "Thank You for Watching", "សូមអរគុណ"), (tg, tj, "Good Luck", "សំណាងល្អ"), (tj, None, "See You in the Next Project", "ជួបគ្នានៅគម្រោងបន្ទាប់")):
            pair(img, 960, 890, s, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
