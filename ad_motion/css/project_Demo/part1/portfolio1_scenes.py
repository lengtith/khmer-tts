"""Portfolio project, part 1: project setup (Seksaa Tech): motion style 1 `clean`, same look as CSS lessons 11-16 (helpers reused).
16:9 only. One function per script line, s00..s21; SCENES maps the scene names to them. Screen text is English (few small Khmer lines).
The website and every browser result are real pictures (make_assets.py -> assets/site); VS Code and the folders are drawn.
"""
import functools, json, pathlib, sys

from PIL import Image, ImageOps

D = pathlib.Path(__file__).resolve().parent
CSS = D.parents[1]
sys.path[:0] = [str(CSS / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 12, 13)] + [str(CSS / "lesson15" / "keyframes"), str(CSS / "lesson16")]
import background_scenes as L4  # noqa: E402
from practices_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, PINK, HOT, C,  # noqa: E402,F401
                              background, brand_corner, come, mono, txt, write, pair, card, ring, union, finish, tag_pill, end_card,
                              title, say, sign, tok)
from position_scenes import dim  # noqa: E402
from state_scenes import mouse, path  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
SITE = D / "assets" / "site"
PHOTOS = CSS / "simple_project" / "images"
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {f"{i:02d}": 0.8 for i in range(1, 21)}
HOLDS.update({"01": 1.4, "02": 1.0, "03": 1.4, "06": 1.0, "09": 1.4, "11": 1.0, "13": 1.4, "14": 1.4, "15": 1.4, "16": 1.6, "17": 1.2, "18": 1.4, "19": 1.4, "20": 1.6, "21": 3.2})
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
NAVY_, INK, GRAY = (10, 24, 44), (30, 38, 60), (120, 134, 160)
ORANGE, BLUE = (228, 92, 48), (48, 112, 220)
FULLV = (60, 215, 1860, 826)                                 # one big window
LEFT, RIGHT = (60, 215, 1180, 826), (1220, 215, 1860, 826)   # VS Code, browser
HELLO = "Welcome to My Portfolio"
shape, ease_io, seg, clamp01, text_w, font = L4.shape, L4.ease_io, L4.seg, L4.clamp01, L4.text_w, L4.font


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def on(lt, a, b=None):
    """1 between the times a and b."""
    return come(lt, a) * (1 - (come(lt, b - 0.1, 0.3) if b is not None else 0))


# ---------------------------------------------------------------- pictures
@functools.lru_cache(maxsize=12)
def site(kind, w):
    """The finished website, w px wide, full length."""
    im = Image.open(SITE / f"site_{kind}.png").convert("RGBA")
    return im.resize((int(w), round(im.height * w / im.width)), Image.LANCZOS)


@functools.lru_cache(maxsize=24)
def step(css_w, state, w, h):
    """The page of this video after a step, w x h px (css_w = how many CSS px fit in w)."""
    im = Image.open(SITE / f"step_{css_w}_{state}.png").convert("RGBA")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), im.getpixel((w - 2, im.height - 2)))
    out.paste(im, (0, 0))
    return out


@functools.lru_cache(maxsize=8)
def photo(name, w, h):
    return ImageOps.fit(Image.open(PHOTOS / name).convert("RGBA"), (int(w), int(h)), Image.LANCZOS)


def part(kind, w, h, y):
    """w x h px of the website, scrolled down by y CSS px."""
    im = site(kind, w)
    y = min(max(0, int(y * w / {"desktop": 1440, "tablet": 820, "mobile": 390}[kind])), im.height - h)
    return im.crop((0, y, w, y + h))


def browser(img, box, k, draw, tab="My Portfolio", url="127.0.0.1:5500", k_tab=1.0):
    """Browser with a tab; draw(w, h) gives the page. Returns the page area and the box of the tab."""
    pg = C.window(img, box, k)
    x0, y0 = box[0], box[1]
    tw = max(210, text_w(tab, font(24, "Medium")) + 50)
    t = (x0 + 128, y0 + 12, x0 + 128 + tw, y0 + 62)
    shape(img, k, lambda d: (d.rectangle((x0 + 124, y0 + 6, box[2] - 16, y0 + 58), fill=(222, 229, 240, 255)), d.rounded_rectangle((t[0], t[1], t[2], t[3] + 10), 14, fill=WHITE + (255,)),
                             d.rectangle((t[0] - 2, y0 + 62, t[2] + 2, y0 + 73), fill=(250, 251, 254, 255)), d.rounded_rectangle((t[2] + 18, y0 + 13, box[2] - 22, y0 + 51), 19, fill=WHITE + (255,))))
    txt(img, ((t[0] + t[2]) / 2, y0 + 38), tab, 24, INK, k * k_tab, weight="Medium")
    txt(img, (t[2] + 38, y0 + 32), url, 22, (80, 92, 112), k, "lm", "Medium")
    w, h = L4.room(pg)
    if k > 0:
        L4.put(img, pg, draw(w, h), k)
    return (int(pg[0]) + 3, int(pg[1]), int(pg[0]) + 3 + w, int(pg[1]) + h), t


def result(lt, css_w, *states):
    """draw() for browser(): states = "default", (time, "reset")...; each fades into the next. "" = an empty page."""
    def draw(w, h):
        get = lambda s: step(css_w, s, w, h) if s else Image.new("RGBA", (w, h), WHITE + (255,))
        im = get(states[0])
        for t, s in states[1:]:
            a = ease_io(seg(lt, t, t + 0.5))
            if a > 0:
                im = get(s) if a >= 1 else Image.blend(im, get(s), a)
        return im
    return draw


# ---------------------------------------------------------------- folders and files
def folder(img, cx, cy, w, k, lit=0.0):
    h = w * 0.72
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if lit > 0:
        card(img, (x0 - w * 0.22, y0 - w * 0.2, x1 + w * 0.22, y1 + w * 0.52), lit, HOT, r=24, glow=0.0)
    r = w * 0.07
    shape(img, k, lambda d: (d.rounded_rectangle((x0, y0, x0 + w * 0.46, y0 + h * 0.4), r, fill=(226, 158, 30, 255)), d.rounded_rectangle((x0, y0 + h * 0.13, x1, y1), r, fill=(236, 172, 44, 255)),
                             d.rounded_rectangle((x0, y0 + h * 0.27, x1, y1), r, fill=(255, 205, 92, 255))))


def icon(img, x, y, kind, k, size=28):
    """Small file mark in the tree; (x, y) = left middle."""
    if kind == "folder":
        folder(img, x + size * 0.55, y, size * 1.1, k)
    elif kind == "img":
        w, h = size * 1.05, size * 0.84
        shape(img, k, lambda d: (d.rounded_rectangle((x, y - h / 2, x + w, y + h / 2), 5, fill=(150, 120, 230, 255)), d.ellipse((x + w * 0.62, y - h * 0.32, x + w * 0.82, y - h * 0.32 + w * 0.2), fill=(255, 236, 150, 255)),
                                 d.polygon([(x + w * 0.1, y + h * 0.36), (x + w * 0.4, y - h * 0.16), (x + w * 0.62, y + h * 0.14), (x + w * 0.74, y - h * 0.02), (x + w * 0.92, y + h * 0.36)], fill=WHITE + (255,))))
    else:
        write(img, (x, y), "<>" if kind == "html" else "#", mono(size), ORANGE if kind == "html" else SKY, k, "lm")


def tree(img, x, y, w, k, rows, ts=28, gap=52):
    """File list; rows = (indent, kind, name, alpha, lit) or with a 6th value = letters typed. Returns the box of each row."""
    out = []
    for i, (ind, kind, name, a, lit, *n) in enumerate(rows):
        yy, xx = y + i * gap, x + 16 + ind * 30
        b = (x, yy - gap / 2 + 3, x + w, yy + gap / 2 - 3)
        shape(img, k * a * lit, lambda d: d.rounded_rectangle(b, 10, fill=(60, 100, 160, 150)))
        icon(img, xx, yy, kind, k * a, ts)
        s = name if not n or n[0] is None else name[:n[0]]
        if s:
            txt(img, (xx + ts * 1.5, yy), s, ts, WHITE, k * a, "lm", "Medium")
        if n and n[0] is not None and n[0] < len(name) and a > 0:
            cx = xx + ts * 1.5 + (text_w(s, font(ts, "Medium")) if s else 0) + 4
            shape(img, 1, lambda d: (d.rounded_rectangle(b, 10, outline=GOLD + (255,), width=3), d.line((cx, yy - 16, cx, yy + 16), fill=WHITE + (255,), width=3)))
        out.append(b)
    return out


IMGS = [(1, "img", "img-background.jpg"), (1, "img", "img-profile.jpg")]


def project(html=1.0, css=1.0, lit="", kimg=1.0, n_html=None, n_css=None):
    """Rows of the project folder."""
    g = lambda name: 1.0 if lit == name else 0.0
    return ([(0, "folder", "Image", kimg, g("Image"))] + [(*q, kimg, g("img")) for q in IMGS]
            + [(0, "html", "index.html", html, g("index.html"), n_html), (0, "css", "style.css", css, g("style.css"), n_css)])


def vscode(img, box, k, side=0, rows=None, tabs=(), active=0, name="Portfolio", menu=False, head="Visual Studio Code"):
    """VS Code window: file list on the left (side = its width), tabs. Returns the editor area and the boxes of the rows."""
    x0, y0, x1, y1 = C.window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), head, 26, SOFT, k, weight="Medium")
    if menu:
        txt(img, (box[0] + 140, box[1] + 31), "File", 26, WHITE, k, "lm", "Medium")
        txt(img, (box[0] + 215, box[1] + 31), "Edit", 26, SOFT, k, "lm", "Medium")
        txt(img, (box[0] + 290, box[1] + 31), "View", 26, SOFT, k, "lm", "Medium")
    b = []
    if side:
        shape(img, k, lambda d: (d.rounded_rectangle((x0 + 3, y0, x0 + side, y1 - 3), 24, fill=(16, 34, 60, 255)), d.rectangle((x0 + 3, y0, x0 + side, y1 - 30), fill=(16, 34, 60, 255)), d.rectangle((x0 + side - 30, y0, x0 + side, y1 - 3), fill=(16, 34, 60, 255))))
        txt(img, (x0 + 26, y0 + 34), "EXPLORER", 24, SOFT, k, "lm", "Medium")
        if rows is not None:
            txt(img, (x0 + 26, y0 + 82), name.upper(), 27, WHITE, k, "lm")
            b = tree(img, x0 + 12, y0 + 136, side - 24, k, rows)
    ex, ey = x0 + side, y0
    if tabs:
        shape(img, k, lambda d: d.rectangle((ex + (0 if side else 3), y0, x1 - 3, y0 + 54), fill=(12, 26, 46, 255)))
        for i, s in enumerate(tabs):
            tx = ex + (0 if side else 3) + i * 230
            if i == active:
                shape(img, k, lambda d: (d.rectangle((tx, y0, tx + 230, y0 + 54), fill=(28, 54, 92, 255)), d.rectangle((tx, y0, tx + 230, y0 + 4), fill=GOLD + (255,))))
            icon(img, tx + 22, y0 + 28, s.split(".")[-1], k, 22)
            txt(img, (tx + 62, y0 + 28), s, 25, WHITE if i == active else SOFT, k, "lm", "Medium")
        ey = y0 + 54
    return (ex, ey, x1, y1), b


def editor(img, area, k, rows, size, a=None, nums=True, mid=False):
    """Code with line numbers; rows of (part, text, colour), a = {part: open}. Returns the box of each part."""
    a, out = a or {}, {}
    x0, y0, x1, y1 = area
    gut = 74 if nums else 30
    size = min([size, (y1 - y0 - 24) / len(rows) / 1.24] + [(x1 - x0 - gut - 30) / (text_w("0" * 100, mono(100)) / 1e4 * len(s)) for s in ("".join(q[1] for q in r) for r in rows) if s])
    f, st = mono(size), min(size * 1.6, (y1 - y0 - 24) / len(rows))
    y = (y0 + y1) / 2 - st * (len(rows) - 1) / 2 if mid else y0 + 14 + st / 2
    for i, r in enumerate(rows):
        x = x0 + gut
        if nums:
            write(img, (x0 + 52, y), str(i + 1), mono(size * 0.8), (90, 112, 144), k * max([float(a.get(q[0], 1)) for q in r] or [1]), "rm")
        for n, s, c in r:
            if s.strip():
                xs = x + text_w(s, f) - text_w(s.lstrip(), f)
                write(img, (xs, y), s.strip(), f, c, k * float(a.get(n, 1)), "lm")
                b = (xs, y - size * 0.6, xs + text_w(s.strip(), f), y + size * 0.6)
                out[n] = union([out[n], b]) if n in out else b
            x += text_w(s, f)
        y += st
    return out


def tag(s, n):
    return (n, s, SKY)


def index(ttl="My Portfolio", link=True, p=True, full=False):
    """index.html. Parts: doc html head meta link rel sheet href file title name body p text."""
    vp = [tag("  <meta ", "meta"), ("meta", 'name="viewport" ', GOLD), ("meta", 'content="width=device-width, initial-scale=1.0"' if full else 'content="..."', GREEN), tag(">", "meta")]
    rows = [[tag("<!DOCTYPE html>", "doc")], [tag("<html ", "html"), ("html", 'lang="en"', GOLD), tag(">", "html")], [tag("<head>", "head")],
            [tag("  <meta ", "meta"), ("meta", 'charset="UTF-8"', GOLD), tag(">", "meta")], vp]
    if link:
        rows.append([tag("  <link ", "link"), ("rel", "rel=", GOLD), ("sheet", '"stylesheet"', GREEN), ("href", " href=", GOLD), ("file", '"style.css"', GREEN), tag(">", "end")])
    rows += [[tag("  <title>", "title"), ("name", ttl, WHITE), tag("</title>", "title2")], [tag("</head>", "head2")], [tag("<body>", "body")]]
    rows.append([tag("  <p>", "p"), ("text", HELLO, WHITE), tag("</p>", "p2")] if p else [("gap", "", WHITE)])
    return rows + [[tag("</body>", "body2")], [tag("</html>", "html2")]]


def rule(sel, decls, r):
    rows = [[(f"s{r}", sel, SKY), (f"s{r}", " {", SOFT)]]
    for j, (p, v) in enumerate(decls):
        rows.append([(f"p{r}{j}", f"  {p}", GOLD), (f"p{r}{j}", ":", SOFT), (f"v{r}{j}", f" {v}", GREEN), (f"v{r}{j}", ";", SOFT)])
    return rows + [[(f"e{r}", "}", SOFT)]]


STAR = [("margin", "0"), ("padding", "0"), ("box-sizing", "border-box")]
BODY = [("font-family", "sans-serif"), ("background-color", "midnightblue"), ("color", "white")]
TABS = ("index.html", "style.css")


def key(img, cx, cy, s, w, k, down=0.0):
    """Keyboard key."""
    y = cy + 8 * down
    shape(img, k, lambda d: (d.rounded_rectangle((cx - w / 2, cy - 50, cx + w / 2, cy + 62), 20, fill=(120, 134, 164, 255)), d.rounded_rectangle((cx - w / 2, y - 54, cx + w / 2, y + 48), 20, fill=(240, 244, 252, 255))))
    write(img, (cx, y - 3), s, mono(50), INK, k)


def panel(img, box, k, lit, col, big, small, size=50):
    card(img, box, k, col if lit else WHITE, glow=1.0 if lit else 0.0)
    x, h = box[0] + 40, box[3] - box[1]
    txt(img, (x, box[1] + h * 0.36), big, size, col, k, "lm")
    txt(img, (x, box[1] + h * 0.73), small, int(size * 0.7), WHITE, k, "lm", "Medium")


# ================================================================ 00-03 the finished website
SECT = (("Hero Section", "introduce yourself", 0, 810), ("About Section", "information about you", 810, 593), ("Skills Section", "what you can do", 1403, 595), ("Footer Section", "the bottom of the website", 1997, 259))


def s00(img, lt, dur):
    """The finished website is on screen from frame 0."""
    n = "00"
    tag_pill(img, S.W / 2, 90, "គម្រោង Portfolio · Part 1", 42, GOLD, 1)
    txt(img, (S.W / 2, 188), "Build a Portfolio Website", 88, WHITE)
    txt(img, (S.W / 2, 280), "with HTML & CSS", 50, GOLD_HI)
    th, tc, tp, ts = at(n, "អេចធីអឹមអិល", dur), at(n, "CSS", dur), at(n, "ការរៀបចំ Project", dur), at(n, "Style", dur)
    y = 1450 * ease_io(seg(lt, 2.0, tp + 1.0)) * (1 - ease_io(seg(lt, ts, dur - 0.6)))
    browser(img, (450, 345, 1470, 975), 1, lambda w, h: part("desktop", w, h, y))
    for x, s, sm, col, t, t2, big in ((235, "HTML", "structure", ORANGE, th, tp, "Project Setup"), (1685, "CSS", "style", BLUE, tc, ts, "First Style")):
        q = 1 + 0.1 * float(come(lt, t, 0.3) * (1 - come(lt, t + 0.5, 0.5)))
        r = 112 * q
        shape(img, 1, lambda d: d.rounded_rectangle((x - r, 520 - r, x + r, 520 + r), 40, fill=col + (255,)))
        write(img, (x, 505), s, mono(66), WHITE)
        txt(img, (x, 572), sm, 34, WHITE, weight="Medium")
        ring(img, (x - 112, 408, x + 112, 632), GOLD, on(lt, t, t + 2.0), 8, 6)
        kk = come(lt, t2)
        card(img, (x - 185, 710, x + 185, 820), kk, GOLD, glow=1.0)
        txt(img, (x, 765), big, 44, GOLD_HI, kk)
    finish(img)


def s01(img, lt, dur):
    """The page scrolls once from top to bottom; the small map on the right shows where we are, then the 4 parts."""
    n = "01"
    title(img, "Our Portfolio Website", 1)
    k = come(lt, 0.0, 0.4)
    t4, t0 = at(n, "បួន Section", dur), at(n, "រូបរាង", dur)
    box = (60, 215, 1330, 826)
    vh = (box[3] - box[1] - 65) * 1440 / (box[2] - box[0] - 6)
    y = (2256 - vh) * ease_io(seg(lt, t0, t4 + 0.2)) * (1 - ease_io(seg(lt, t4 + 0.6, dur - 0.4)))
    browser(img, box, k, lambda w, h: part("desktop", w, h, y))
    mw = 388
    im = site("desktop", mw)
    x0, y0, u = 1420, 218, mw / 1440
    if k > 0:
        L4.paste_alpha(img, im, (x0, y0), float(k))
    shape(img, k * (1 - come(lt, t4 - 0.1, 0.3)), lambda d: d.rounded_rectangle((x0 - 6, y0 + y * u - 4, x0 + mw + 6, y0 + (y + vh) * u + 4), 10, outline=GOLD + (255,), width=6))
    for i, (s, _, a, h) in enumerate(SECT):
        kk = come(lt, t4 + 0.3 * i)
        shape(img, kk, lambda d: (d.rounded_rectangle((x0 - 2, y0 + a * u + 3, x0 + mw + 2, y0 + (a + h) * u - 3), 10, outline=GOLD + (255,), width=5), d.ellipse((x0 - 62, y0 + (a + h / 2) * u - 26, x0 - 10, y0 + (a + h / 2) * u + 26), fill=GOLD + (255,))))
        txt(img, (x0 - 36, y0 + (a + h / 2) * u), str(i + 1), 34, NAVY_, kk)
    say(img, lt, [(0.4, "What We Will Build", "from top to bottom", GOLD_HI), (t4, "4 Sections", "Website មាន ៤ ផ្នែក", GREEN)])
    finish(img)


def s02(img, lt, dur):
    n = "02"
    title(img, "4 Sections of the Website", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, f"{s}", dur) for s, *_ in SECT]
    t0 = [at(n, "Section ទី" + s, dur) for s in ("មួយ", "ពីរ", "បី", "បួន")]
    box = (60, 215, 1210, 826)
    w, vh = box[2] - box[0] - 6, (box[3] - box[1] - 65) * 1440 / (box[2] - box[0] - 6)
    y, tops = 0.0, [min(2256 - vh, max(0, a - (vh - h) / 2 if h < vh else a)) for _, _, a, h in SECT]
    for i in (1, 2, 3):
        y += (tops[i] - tops[i - 1]) * ease_io(seg(lt, t0[i] - 0.1, t0[i] + 0.7))
    pg, _ = browser(img, box, k, lambda w, h: part("desktop", w, h, y))
    u = w / 1440
    for i, (s, sm, a, h) in enumerate(SECT):
        e = t0[i + 1] if i < 3 else None
        kk = on(lt, ts[i], e)
        f0, f1 = max(pg[1] + 6, pg[1] + (a - y) * u + 4), min(pg[3] - 6, pg[1] + (a + h - y) * u - 4)
        if f1 > f0 + 20:
            shape(img, kk, lambda d: d.rounded_rectangle((pg[0] + 6, f0, pg[2] - 6, f1), 16, outline=GOLD + (255,), width=7))
        yy, lit = 215 + i * 154, lt >= t0[i] and (e is None or lt < e)
        kc = max(0.4 * k, come(lt, t0[i]))
        card(img, (1250, yy, 1860, yy + 145), kc, GOLD if lit else WHITE, glow=1.0 if lit else 0.0)
        write(img, (1305, yy + 72), str(i + 1), mono(64), GOLD_HI, kc)
        txt(img, (1365, yy + 50), s, 50, WHITE, kc, "lm")
        txt(img, (1365, yy + 104), sm, 34, SOFT, kc, "lm", "Medium")
    say(img, lt, [(t0[0], "1. Hero Section", "ណែនាំខ្លួន", GOLD_HI), (t0[1], "2. About Section", "អំពីខ្លួនយើង", GOLD_HI), (t0[2], "3. Skills Section", "ជំនាញ", GOLD_HI), (t0[3], "4. Footer Section", "ផ្នែកខាងក្រោម", GOLD_HI)])
    finish(img)


DEV = (("desktop", "Desktop", 80, 850, 478, 754), ("tablet", "Tablet", 1040, 392, 526, 1100), ("mobile", "Mobile", 1542, 266, 526, 844))


def s03(img, lt, dur):
    n = "03"
    title(img, "Responsive Design", 1)
    k = come(lt, 0.0, 0.4)
    ts, tl, te = [at(n, s, dur) for s in ("Desktop", "Tablet", "Mobile")], at(n, "នៅពេលប្ដូរ", dur), at(n, "Layout", dur)
    p = ease_io(seg(lt, te - 0.6, te + 0.8))
    for i, ((kind, s, x, w, h, about), t) in enumerate(zip(DEV, ts)):
        kk = max(0.65 * k, come(lt, t))
        lit = t <= lt < (ts[i + 1] if i < 2 else tl) or (lt >= tl and i > 0)
        y1 = 752
        edge = (GOLD if lit else (150, 165, 200)) + (255,)
        shape(img, kk, lambda d: d.rounded_rectangle((x - 13, y1 - h - 13, x + w + 13, y1 + 13), 24, fill=(16, 24, 44, 255), outline=edge, width=5))
        L4.paste_alpha(img, part(kind, w, h, about * p), (x, y1 - h), float(kk))
        txt(img, (x + w / 2, 806), s, 42, GOLD_HI if lit else SOFT, kk)
    say(img, lt, [(0.4, "Responsive Design", "one website for every screen", GOLD_HI), (ts[0], "Desktop", "a wide screen", SKY), (ts[1], "Tablet", "a smaller screen", SKY), (ts[2], "Mobile", "a small screen", SKY),
                  (tl, "The Screen Changes", "ទំហំ Screen ផ្លាស់ប្ដូរ", GOLD_HI), (te, "The Layout Changes Too", "side by side, then one column", GREEN)])
    finish(img)


# ================================================================ 04-08 the project
def empty_vs(img, box, k, side, lit=0.0, note=0.0, menu=False):
    """VS Code with no project."""
    area, _ = vscode(img, box, k, side, menu=menu)
    x = box[0] + side / 2
    txt(img, (box[0] + 26, box[1] + 150), "No folder opened", 28, WHITE, k, "lm", "Medium")
    b = (box[0] + 24, box[1] + 190, box[0] + side - 24, box[1] + 252)
    shape(img, k, lambda d: d.rounded_rectangle(b, 12, fill=(38, 110, 200, 255)))
    txt(img, (x, box[1] + 221), "Open Folder", 28, WHITE, k)
    cx, cy = (area[0] + area[2]) / 2, (area[1] + area[3]) / 2
    ring(img, (box[0] + 24, box[1] + 128, box[0] + side - 24, box[1] + 172), PINK, note, 4, 4)
    return cx, cy, b


def s04(img, lt, dur):
    n = "04"
    title(img, "Project Setup", 1)
    k = come(lt, 0.0, 0.4)
    tv, tb = at(n, "Visual Studio Code", dur), at(n, "Build", dur)
    cx, cy, _ = empty_vs(img, (260, 215, 1660, 826), k, 340)
    write(img, (cx, cy - 40), "VS Code", mono(110), SKY, max(0.35 * k, come(lt, tv)))
    txt(img, (cx, cy + 60), "the program where we write our code", 38, SOFT, come(lt, tv + 0.4), weight="Medium")
    say(img, lt, [(0.4, "Let's Start", "ចាប់ផ្ដើម", GOLD_HI), (tv, "Visual Studio Code", "VS Code", SKY), (tb, "Build Project Portfolio", "step by step", GREEN)])
    finish(img)


def files(img, box, k, where, count=""):
    """Folder window; where = the path in the bar. Returns the area inside."""
    pg = C.window(img, box, k)
    txt(img, (box[0] + 155, box[1] + 31), where, 27, INK, k, "lm", "Medium")
    if count:
        txt(img, (box[2] - 44, box[1] + 31), count, 24, (90, 102, 128), k, "rm", "Medium")
    return pg


def s05(img, lt, dur):
    n = "05"
    title(img, "The Project Folder", 1)
    k = come(lt, 0.0, 0.4)
    tn, tf, tp, ti, tg = at(n, "មិនទាន់មាន", dur), at(n, "យើងត្រូវរៀបចំ", dur), at(n, "Portfolio", dur), at(n, "នៅខាងក្នុង", dur), at(n, "Image", dur)
    kv = k * (1 - 0.55 * float(come(lt, tf)))
    dx = 480 * (1 - float(come(lt, tf, 0.6)))                # in the middle first, then beside the folder window
    cx, cy, _ = empty_vs(img, (60 + dx, 215, 900 + dx, 826), kv, 300, note=on(lt, tn, tf))
    txt(img, (cx, cy), "No Project", 60, SOFT, kv)
    box, kf = (960, 215, 1860, 826), come(lt, tf + 0.3)
    inside = ti + 0.5
    if lt < inside:
        files(img, box, kf, "This PC", "1 folder")
        a, named = come(lt, tf + 0.7), lt >= tp
        folder(img, 1410, 500, 240, a, on(lt, tp, None))
        txt(img, (1410, 655), "Portfolio" if named else "New folder", 48, INK if named else (110, 122, 148), come(lt, tp) if named else a)
    else:
        files(img, box, 1, "This PC  >  Portfolio", "1 folder")
        a = come(lt, inside + 0.1)
        folder(img, 1410, 500, 240, a, on(lt, tg, None))
        txt(img, (1410, 655), "Image", 48, INK, a)
    if ti - 0.6 <= lt < inside + 0.5:
        mouse(img, lambda a, b: (a, b), path(lt, (1650, 760), (ti - 0.6, (1430, 510))), come(lt, ti - 0.6, 0.3), down=lt >= ti + 0.2)
    say(img, lt, [(0.4, "Open VS Code", "for the first time", SKY), (tn, "No Project Yet", "មិនទាន់មាន Project", PINK), (tf, "First, Prepare a Folder", "for the project", GOLD_HI), (tp, "Folder: Portfolio", "the main folder", GREEN), (tg, "Folder: Image", "inside Portfolio", GREEN)])
    finish(img)


PICS = (("img-background.jpg", "the background of the Hero Section"), ("img-profile.jpg", "the photo of the person"))


def s06(img, lt, dur):
    n = "06"
    title(img, "Two Images", 1)
    k = come(lt, 0.0, 0.4)
    t2, tw = at(n, "រូបភាព", dur), at(n, "យកទៅប្រើ", dur)
    files(img, (160, 215, 1760, 826), k, "This PC  >  Portfolio  >  Image", "2 images")
    for i, (s, sm) in enumerate(PICS):
        x, a = 230 + i * 760, max(0.35 * k, come(lt, t2 + 0.5 * i))
        L4.paste_alpha(img, photo(s, 700, 394), (x, 312), float(a))
        lit = on(lt, t2 + 0.5 * i, t2 + 0.5 if i == 0 else tw) + come(lt, tw)
        shape(img, clamp01(float(lit)), lambda d: d.rounded_rectangle((x - 9, 303, x + 709, 715), 14, outline=HOT + (255,), width=6))
        txt(img, (x + 350, 750), s, 36, INK, a, weight="Medium")
        txt(img, (x + 350, 795), sm, 28, (90, 102, 128), a, weight="Medium")
    say(img, lt, [(0.4, "Inside the Image Folder", "នៅក្នុង Folder Image", GOLD_HI), (t2, "2 Images", "background and profile", GREEN), (tw, "For Our Website", "we use them later", SKY)])
    finish(img)


def s07(img, lt, dur):
    """File > Open Folder > Portfolio, then the project is in the list."""
    n = "07"
    title(img, "Open the Project in VS Code", 1)
    k = come(lt, 0.0, 0.4)
    to, tp, ta, ti, tg = at(n, "Open Folder", dur), at(n, "Folder Portfolio", dur, 1), at(n, "បន្ទាប់ពី", dur), at(n, "Folder Image", dur), at(n, "រូបភាពទាំងពីរ", dur)
    box, side = FULLV, 440
    tm = to - 0.7                                            # the File menu opens
    opened = come(lt, ta)
    if opened > 0:
        area, b = vscode(img, box, 1, side, [(q[0], q[1], q[2], float(come(lt, t)) if j else 1.0, 0.0) for j, (q, t) in enumerate(zip([(0, "folder", "Image")] + IMGS, (ta, ti, ti + 0.3)))], menu=True)
        ring(img, b[0], GOLD, on(lt, ti, tg), 2, 5)
        ring(img, union(b[1:]), GREEN, come(lt, tg), 2, 5)
        cx, cy = (area[0] + area[2]) / 2, (area[1] + area[3]) / 2
        folder(img, cx, cy - 50, 210, opened)
        txt(img, (cx, cy + 90), "Portfolio is open", 50, WHITE, opened)
        sign(img, cx + 105, cy + 20, 36, "ok", come(lt, ta + 0.3))
    else:
        empty_vs(img, box, k, side, menu=True)
        km = on(lt, tm, tp - 0.2)
        m = (190, 282, 620, 512)
        shape(img, km, lambda d: d.rounded_rectangle(m, 16, fill=(32, 56, 94, 255), outline=(120, 150, 200, 255), width=2))
        shape(img, on(lt, to, tp - 0.2), lambda d: d.rounded_rectangle((200, 418, 610, 498), 12, fill=(38, 110, 200, 255)))
        for j, s in enumerate(("New File...", "Open File...", "Open Folder...")):
            txt(img, (220, 320 + j * 69), s, 34, WHITE if j == 2 else SOFT, km, "lm", "Medium")
        kd = come(lt, tp - 0.1)
        if kd > 0:
            files(img, (640, 330, 1560, 800), kd, "Open Folder", "")
            folder(img, 1100, 520, 170, kd, on(lt, tp + 0.3))
            txt(img, (1100, 632), "Portfolio", 40, INK, kd)
            shape(img, kd, lambda d: d.rounded_rectangle((1270, 710, 1520, 774), 12, fill=(38, 110, 200, 255)))
            txt(img, (1395, 742), "Select Folder", 30, WHITE, kd)
        tip = path(lt, (900, 600), (0.6, (215, 250)), (to - 0.2, (420, 465)), (tp, (1110, 530)), (ta - 0.9, (1400, 750)))
        down = tm - 0.1 <= lt < tm + 0.2 or to + 0.5 <= lt < to + 0.8 or tp + 0.7 <= lt < tp + 1.0 or lt >= ta - 0.25
        mouse(img, lambda a, b: (a, b), tip, k, down=down)
    say(img, lt, [(0.4, "Open the Folder", "in VS Code", SKY), (to, "File > Open Folder", "បើក Folder", GOLD_HI), (tp, "Choose Portfolio", "ជ្រើសរើស Folder Portfolio", GOLD_HI), (ta, "The Project is Open", "EXPLORER shows the files", GREEN), (ti, "Folder Image", "it is in the project", GOLD_HI), (tg, "And the Two Images", "img-background.jpg, img-profile.jpg", GREEN)])
    finish(img)


def s08(img, lt, dur):
    n = "08"
    title(img, "Create Two Files", 1)
    k = come(lt, 0.0, 0.4)
    t2, th, ts, tc, tl = at(n, "ចំនួនពីរ", dur), at(n, "Index", dur), at(n, "Structure", dur), at(n, "Style ដត", dur), at(n, "កំណត់ Style", dur)
    nh, nc = (int(clamp01((lt - t) / 0.9) * len(s)) for s, t in ((TABS[0], th), (TABS[1], tc)))
    lit = "index.html" if th + 0.9 <= lt < tc else "style.css" if lt >= tc + 0.9 else ""
    area, b = vscode(img, FULLV, k, 440, project(come(lt, th - 0.3), come(lt, tc - 0.3), lit, 1, nh, nc))
    for i, (s, big, sm, col, t, tt) in enumerate(((TABS[0], "Structure", "what is on the page", ORANGE, th, ts), (TABS[1], "Style", "how the page looks", SKY, tc, tl))):
        x = 555 + i * 650
        kk = max(0.35 * k, come(lt, t))
        now = t <= lt and (i == 1 or lt < tc)
        card(img, (x, 320, x + 620, 780), kk, col if now else WHITE, glow=1.0 if now else 0.0)
        write(img, (x + 310, 420), "<>" if i == 0 else "{ }", mono(100), col, kk)
        write(img, (x + 310, 545), s, mono(58), WHITE, kk)
        txt(img, (x + 310, 645), big, 58, GOLD_HI, come(lt, tt))
        txt(img, (x + 310, 715), sm, 36, SOFT, come(lt, tt), weight="Medium")
    say(img, lt, [(0.4, "Start to Write Code", "ចាប់ផ្ដើមសរសេរ Code", SKY), (t2, "We Need 2 Files", "HTML and CSS", GOLD_HI), (th, "File 1: index.html", "the structure of the website", GOLD_HI), (tc, "File 2: style.css", "the style of the website", GREEN)])
    finish(img)


# ================================================================ 09-14 index.html
def s09(img, lt, dur):
    n = "09"
    title(img, "HTML Document Structure", 1)
    k = come(lt, 0.0, 0.4)
    td, tx, te, tb = at(n, "Document Structure", dur), at(n, "សញ្ញាឧទាន", dur), at(n, "Enter", dur), at(n, "វានឹង", dur)
    ts = [at(n, "ដុកថាយ", dur), at(n, "អេច ធីអឹមអិល", dur, 1), at(n, "Head", dur), at(n, "Body", dur)]
    area, _ = vscode(img, FULLV, k, 400, project(lit="index.html"), TABS)
    if lt < tb:
        write(img, (area[0] + 52, area[1] + 44), "1", mono(40), (90, 112, 144), k, "rm")
        kx = come(lt, tx, 0.3)
        write(img, (area[0] + 84, area[1] + 44), "!", mono(48), WHITE, kx, "lm")
        cx = area[0] + (120 if lt >= tx else 84)
        if int(lt * 2.5) % 2 == 0:
            shape(img, k, lambda d: d.line((cx, area[1] + 20, cx, area[1] + 70), fill=WHITE + (255,), width=4))
        for x, s, w, t in ((980, "!", 130, tx), (1290, "Enter", 260, te)):
            key(img, x, 590, s, w, max(0.3 * k, come(lt, t, 0.3)), float(come(lt, t, 0.15) * (1 - come(lt, t + 0.25, 0.2))))
        txt(img, (1095, 588), "+", 60, SOFT, max(0.3 * k, come(lt, te, 0.3)))
    else:
        parts = {p: come(lt, tb + 0.06 * j, 0.4) for j, p in enumerate(("doc", "html", "head", "meta", "title", "name", "title2", "head2", "body", "gap", "body2", "html2"))}
        b = editor(img, area, 1, index("Document", False, False, True), 34, parts)
        for (q, col), t, e in zip((("doc", GOLD), ("html html2", SKY), ("head head2", GREEN), ("body body2", PINK)), ts, ts[1:] + [None]):
            for p in q.split():
                ring(img, b[p], col, on(lt, t, e), 3, 4)
    say(img, lt, [(0.4, "Open index.html", "the HTML file", GOLD_HI), (td, "Document Structure", "every HTML page needs it", GOLD_HI), (tx, "Type  !", "សញ្ញាឧទាន", SKY), (te, "Press Enter", "ចុច Enter", SKY), (tb, "Boilerplate", "VS Code writes it for us", GREEN),
                  (ts[0], "DOCTYPE", "this is an HTML5 page", GOLD_HI), (ts[1], "html", "the whole page", SKY), (ts[2], "head", "information about the page", GREEN), (ts[3], "body", "what we see on the page", PINK)])
    finish(img)


def s10(img, lt, dur):
    n = "10"
    title(img, "Change the Title", 1)
    k = come(lt, 0.0, 0.4)
    th, tt, tm, tb = at(n, "Head", dur), at(n, "Tag Title", dur), at(n, "My Portfolio", dur), at(n, "បង្ហាញនៅលើ", dur)
    area, _ = vscode(img, LEFT, k, tabs=TABS)
    new = lt >= tm
    kn = come(lt, tm + 0.2) if new else 1 - come(lt, tm - 0.35, 0.3)
    b = editor(img, area, k, index("My Portfolio" if new else "Document", False, False), 34, {"name": kn})
    line = union([b["title"], b["name"], b["title2"]])
    ring(img, union([b["head"], b["head2"], line]), GREEN, on(lt, th, tt), 5, 4)
    ring(img, line, GOLD, on(lt, tt, tm), 6, 4)
    ring(img, b["name"], GREEN, come(lt, tm + 0.3), 5, 4)
    kt = come(lt, tm + 0.5) if lt >= tm + 0.5 else 1 - come(lt, tm + 0.2, 0.3)
    _, t = browser(img, RIGHT, k, result(lt, 240, ""), "My Portfolio" if lt >= tm + 0.5 else "Document", "127.0.0.1:5500", kt)
    ring(img, (t[0], t[1], t[2], t[3] - 4), HOT, come(lt, tb), 5, 6)
    C.H.arrow(img, (1310, 470), (1440, 296), come(lt, tb + 0.2), HOT, 12)
    txt(img, (1540, 530), "Browser Tab", 54, (190, 90, 0), come(lt, tb + 0.2))
    say(img, lt, [(0.4, "Inside the head", "<head> ... </head>", GREEN), (tt, "The title Tag", "<title> ... </title>", GOLD_HI), (tm, "My Portfolio", "ឈ្មោះ Website", GREEN), (tb, "Shown on the Browser Tab", "the name of our website", GOLD_HI)])
    finish(img)


def s11(img, lt, dur):
    n = "11"
    title(img, "The First Content", 1)
    k = come(lt, 0.0, 0.4)
    tb, tp, tt, tw, tc = at(n, "Body", dur), at(n, "Paragraph", dur), at(n, "Tag P", dur), at(n, "Welcome", dur), at(n, "Content", dur)
    area, _ = vscode(img, LEFT, k, tabs=TABS)
    b = editor(img, area, k, index(link=False), 34, {"p": come(lt, tt), "p2": come(lt, tt), "text": come(lt, tw)})
    line = union([b["p"], b["text"], b["p2"]])
    ring(img, union([b["body"], b["body2"], line]), PINK, on(lt, tb, tt), 5, 4)
    for q in ("p", "p2"):
        ring(img, b[q], GOLD, on(lt, tt, tw), 3, 4)
    ring(img, b["text"], GREEN, on(lt, tw, tc), 4, 4)
    ring(img, line, GREEN, come(lt, tc), 6, 5)
    ts = (tp, tt, tw)
    for i, ((big, sm, col), t) in enumerate(zip((("Paragraph", "a line or block of text", SKY), ("<p> ... </p>", "opening and closing tag", GOLD_HI), ("Content", HELLO, GREEN)), ts)):
        y, e = 215 + i * 207, (ts + (dur + 9,))[i + 1]
        panel(img, (1220, y, 1860, y + 195), max(0.4 * k, come(lt, t)), t <= lt < e, col, big, sm)
    say(img, lt, [(0.4, "Inside the body", "<body> ... </body>", PINK), (tp, "Create a Paragraph", "បង្កើត Paragraph មួយ", SKY), (tt, "Use the p Tag", "<p> ... </p>", GOLD_HI), (tw, "Write the Text", HELLO, GREEN), (tc, "Our First Content", "Content ដំបូង", GREEN)])
    finish(img)


def s12(img, lt, dur):
    n = "12"
    title(img, "Run the Website", 1)
    k = come(lt, 0.0, 0.4)
    tr, tl, ts, tb = at(n, "Run", dur), at(n, "Live Server", dur), at(n, "យើងឃើញថា", dur), at(n, "បង្ហាញនៅលើ", dur)
    area, _ = vscode(img, LEFT, k, tabs=TABS)
    b = editor(img, (area[0], area[1], area[2], area[3] - 62), k, index(link=False), 34)
    y = LEFT[3] - 34
    shape(img, k, lambda d: d.rectangle((LEFT[0] + 3, y - 28, LEFT[2] - 3, y + 8), fill=(38, 110, 200, 255)))
    shape(img, k, lambda d: d.rounded_rectangle((LEFT[0] + 3, y - 14, LEFT[2] - 3, y + 31), 22, fill=(38, 110, 200, 255)))
    go = (LEFT[2] - 200, y - 22, LEFT[2] - 40, y + 24)
    txt(img, (LEFT[0] + 40, y + 1), "index.html", 26, WHITE, k, "lm", "Medium")
    click = tl + 0.9
    txt(img, ((go[0] + go[2]) / 2, y + 1), "Port: 5500" if lt >= click + 0.2 else "Go Live", 28, WHITE, k)
    ring(img, go, GOLD, on(lt, tl, None), 2, 5)
    kb = come(lt, click + 0.3)
    card(img, RIGHT, k * (1 - kb), WHITE)
    txt(img, (1540, 520), "Browser", 60, SOFT, 0.7 * k * (1 - come(lt, click, 0.3)))
    pg, _ = browser(img, RIGHT, kb, result(lt, 240, "default" if lt >= click + 0.3 else ""), k_tab=1 if lt >= click + 0.3 else 0)
    u = (pg[2] - pg[0]) / 240
    shape(img, come(lt, max(ts, click + 0.8)), lambda d: d.rounded_rectangle((pg[0] + 4 * u, pg[1] + 11 * u, pg[0] + 178 * u, pg[1] + 39 * u), 16, outline=HOT + (255,), width=6))
    ring(img, b["text"], GREEN, come(lt, ts), 4, 4)
    if lt < click + 1.2:
        mouse(img, lambda a, b: (a, b), path(lt, (900, 640), (tl, (go[0] + 90, y + 6))), k * (1 - come(lt, click + 0.7, 0.4)), down=click - 0.1 <= lt < click + 0.3)
    say(img, lt, [(0.4, "Run Our Website", "សាកល្បងមើល", SKY), (tl, "Live Server", "a VS Code extension: click Go Live", GOLD_HI), (max(ts, click + 0.8), HELLO, "the text is on the page", GREEN), (max(tb, click + 2.0), "It Works in the Browser", "បង្ហាញនៅលើ Browser", GREEN)])
    finish(img)


def s13(img, lt, dur):
    """The real page, 400 CSS px wide: body margin 8px, p margin 16px."""
    n = "13"
    title(img, "Space Around the Content", 1)
    k = come(lt, 0.0, 0.4)
    ts = [at(n, s, dur) for s in ("ខាងលើ", "ខាងស្ដាំ", "ខាងក្រោម", "ខាងឆ្វេង")]
    tm, tp, tb = at(n, "Default Margin", dur), at(n, "Padding", dur), at(n, "ស្វ័យប្រវត្តិ", dur)
    pg, _ = browser(img, (210, 215, 1710, 590), k, result(lt, 400, "default"))
    u = (pg[2] - pg[0]) / 400
    P = lambda x, y: (pg[0] + x * u, pg[1] + y * u)
    zones = (((0, 0, 400, 16), "top: 16px", (200, 8), "mm"), ((392, 16, 400, 34), "right: 8px", (388, 25), "rm"), ((0, 34, 400, 50), "bottom: 16px", (200, 42), "mm"), ((0, 16, 8, 34), "left: 8px", (4, 60), "lm"))
    for (z, s, xy, an), t in zip(zones, ts):
        kk = come(lt, t)
        shape(img, kk, lambda d: d.rectangle((*P(z[0], z[1]), *P(z[2], z[3])), fill=(255, 176, 90, 190)))
        write(img, P(*xy), s, mono(34), (150, 66, 0), kk, an)
    for x, big, sm, t, col in ((210, "Default Margin", "space outside an element", tm, GOLD_HI), (980, "Default Padding", "space inside an element", tp, SKY)):
        panel(img, (x, 630, x + 730, 815), max(0.35 * k, come(lt, t)), lt >= t, col, big, sm, 54)
    say(img, lt, [(0.4, "Look at the Page", "there is space around the text", GOLD_HI), (ts[0], "Space on Every Side", "ចន្លោះនៅជុំវិញ Content", PINK), (tm, "Where is It From?", "margin and padding", GOLD_HI), (tb, "The Browser Adds It", "to some elements, by itself", GREEN)])
    finish(img)


def s14(img, lt, dur):
    n = "14"
    title(img, "Link the CSS File", 1)
    k = come(lt, 0.0, 0.4)
    tj, th, tl, tr, ts, tf, tc = (at(n, s, dur) for s in ("ត្រូវភ្ជាប់", "Head", "Tag Link", "Rel", "Stylesheet", "អេច រ៉េហ្វ", "Style ដត"))
    area, _ = vscode(img, LEFT, k, tabs=TABS)
    b = editor(img, area, k, index(), 34, {"link": come(lt, tl), "rel": come(lt, tr), "sheet": come(lt, ts), "href": come(lt, tf), "file": come(lt, tc), "end": come(lt, tc)})
    ring(img, union([b["head"], b["head2"], b["file"]]), GREEN, on(lt, th, tl), 5, 4)
    for q, col, t, e in (("link", SKY, tl, tr), ("rel", GOLD, tr, ts), ("sheet", GREEN, ts, tf), ("href", GOLD, tf, tc), ("file", GREEN, tc, None)):
        ring(img, b[q], col, on(lt, t, e), 3, 4)
    joined = come(lt, tc + 0.5)
    for y, s, kind, col, lit in ((215, "index.html", "<>", ORANGE, joined), (636, "style.css", "#", SKY, max(joined, on(lt, tj, th)))):
        card(img, (1260, y, 1820, y + 190), k, GREEN if lit > 0 else WHITE, glow=float(lit))
        write(img, (1355, y + 95), kind, mono(70), col, k)
        write(img, (1440, y + 95), s, mono(50), WHITE, k, "lm")
    shape(img, 0.5 * k * (1 - joined), lambda d: [d.line((1540, yy, 1540, yy + 18), fill=SOFT + (255,), width=6) for yy in range(425, 620, 36)])
    C.H.arrow(img, (1540, 418), (1540, 626), joined, GREEN, 14)
    txt(img, (1570, 520), "linked" if lt >= tc + 0.5 else "not linked yet", 42, GREEN if lt >= tc + 0.5 else SOFT, joined if lt >= tc + 0.5 else k, "lm")
    say(img, lt, [(0.4, "Change the Style of HTML", "with CSS", GOLD_HI), (tj, "First, Link the CSS File", "ភ្ជាប់ CSS ទៅ HTML", GOLD_HI), (th, "Inside the head", "<head> ... </head>", GREEN), (tl, "The link Tag", "<link>", SKY), (tr, "rel", "what kind of file it is", GOLD_HI), (ts, "stylesheet", 'rel="stylesheet"', GREEN), (tf, "href", "where the file is", GOLD_HI), (tc, "style.css", 'href="style.css"', GREEN)])
    finish(img)


# ================================================================ 15-19 style.css
def css(img, lt, k, rows, a, size=46):
    area, _ = vscode(img, LEFT, k, tabs=TABS, active=1)
    return editor(img, area, k, rows, size, a)


def s15(img, lt, dur):
    n = "15"
    title(img, "CSS Reset", 1)
    k = come(lt, 0.0, 0.4)
    tu, ts, te, tm, tp, tz, tx = (at(n, s, dur) for s in ("Universal", "សញ្ញាផ្កាយ", "Elements", "Margin", "Padding", "សូន្យ", "ដើម្បីដក"))
    b = css(img, lt, k, rule("*", STAR[:2], 0), {"s0": come(lt, ts), "e0": come(lt, ts), "p00": come(lt, tm), "p01": come(lt, tp), "v00": come(lt, tz), "v01": come(lt, tz + 0.2)}, 60)
    if lt < ts:                                              # an empty file with the cursor
        write(img, (b["s0"][0] - 22, (b["s0"][1] + b["s0"][3]) / 2), "1", mono(48), (90, 112, 144), k * (1 - come(lt, ts - 0.2, 0.2)), "rm")
        if int(lt * 2.5) % 2 == 0:
            shape(img, k, lambda d: d.line((b["s0"][0] + 4, b["s0"][1], b["s0"][0] + 4, b["s0"][3]), fill=WHITE + (255,), width=4))
    star = (b["s0"][0], b["s0"][1], b["s0"][0] + 38, b["s0"][3])
    ring(img, star, SKY, on(lt, ts, tm), 8, 5)
    ring(img, b["p00"], GOLD, on(lt, tm, tp), 5, 4)
    ring(img, b["p01"], GOLD, on(lt, tp, tz), 5, 4)
    ring(img, union([b["v00"], b["v01"]]), GREEN, come(lt, tz), 6, 5)
    done = max(tx, tz + 0.5)
    pg, _ = browser(img, RIGHT, k, result(lt, 240, "default", (done, "reset")))
    u = (pg[2] - pg[0]) / 240
    kz = max(0.0, 1 - float(come(lt, done, 0.4)))
    shape(img, k * kz, lambda d: (d.rectangle((pg[0], pg[1], pg[2], pg[1] + 16 * u), fill=(255, 176, 90, 170)), d.rectangle((pg[0], pg[1] + 16 * u, pg[0] + 8 * u, pg[1] + 34 * u), fill=(255, 176, 90, 170))))
    txt(img, (1540, 620), "the default space" if lt < done else "no space now", 42, (190, 90, 0) if lt < done else (20, 130, 70), k * kz if lt < done else come(lt, done + 0.3))
    say(img, lt, [(0.4, "Open style.css", "start with the style", SKY), (tu, "Universal Selector", "*", GOLD_HI), (ts, "The Star  *", "សញ្ញាផ្កាយ", SKY), (te, "It Selects All Elements", "every element on the page", GOLD_HI), (tm, "margin", "space outside", GOLD_HI), (tp, "padding", "space inside", GOLD_HI), (tz, "Both are 0", "ស្មើនឹងសូន្យ", GREEN), (done + 0.2, "The Default Space is Gone", "the text is in the corner", GREEN)])
    finish(img)


def s16(img, lt, dur):
    n = "16"
    title(img, "box-sizing: border-box", 1)
    k = come(lt, 0.0, 0.4)
    tb, tv, te, tp, to, tw, th = (at(n, s, dur) for s in ("Box Sizing", "Border Box", "ការគណនា", "Padding", "Border ត្រូវ", "វីត", "ហៃ"))
    b = css(img, lt, k, rule("*", STAR, 0), {"p02": come(lt, tb), "v02": come(lt, tv)}, 56)
    ring(img, b["p02"], GOLD, on(lt, tb, tv), 6, 4)
    ring(img, union([b["p02"], b["v02"]]), GREEN, come(lt, tv), 6, 5)
    card(img, RIGHT, k, WHITE)
    x0, y0, x1, y1 = 1440, 360, 1820, 740
    kp, ko = max(0.35, float(come(lt, tp))), max(0.35, float(come(lt, to)))
    shape(img, k * ko, lambda d: d.rectangle((x0, y0, x1, y1), fill=(236, 172, 44, 255)))
    shape(img, k, lambda d: d.rectangle((x0 + 50, y0 + 50, x1 - 50, y1 - 50), fill=NAVY_ + (255,)))
    shape(img, k * kp, lambda d: d.rectangle((x0 + 50, y0 + 50, x1 - 50, y1 - 50), fill=(66, 160, 110, 255)))
    shape(img, k, lambda d: d.rectangle((x0 + 112, y0 + 112, x1 - 112, y1 - 112), fill=(92, 140, 230, 255)))
    cx = (x0 + x1) / 2
    txt(img, (cx, y0 + 25), "border", 34, NAVY_, k * ko)
    txt(img, (cx, y0 + 81), "padding", 34, WHITE, k * kp)
    txt(img, (cx, (y0 + y1) / 2), "content", 34, WHITE, k)
    dim(img, (x0, 312), (x1, 312), come(lt, tw), "width", -1, 38, GOLD_HI)
    dim(img, (1398, y0), (1398, y1), come(lt, th), "height", -1, 38, GOLD_HI)
    txt(img, (1540, 786), "all inside the size we set", 36, GREEN, come(lt, th + 0.6))
    say(img, lt, [(0.4, "The Same Selector", "* { ... }", SKY), (tb, "box-sizing", "how the size is counted", GOLD_HI), (tv, "border-box", "box-sizing: border-box;", GREEN), (te, "Easy to Calculate", "ងាយស្រួលគណនា", GOLD_HI), (tp, "padding + border", "are counted inside", GOLD_HI), (tw, "Inside width and height", "the size we set is the real size", GREEN)])
    finish(img)


def body_rows(m):
    return rule("*", STAR, 0) + rule("body", BODY[:m], 1)


def s17(img, lt, dur):
    n = "17"
    title(img, "Style the body", 1)
    k = come(lt, 0.0, 0.4)
    tb, tf, ts, tc, tm = (at(n, s, dur) for s in ("Body", "Font Family", "Sans-serif", "Background Color", "Midnight Blue"))
    b = css(img, lt, k, body_rows(2), {"s1": come(lt, tb), "e1": come(lt, tb), "p10": come(lt, tf), "v10": come(lt, ts), "p11": come(lt, tc), "v11": come(lt, tm)}, 42)
    for q, col, t, e in (("s1", SKY, tb, tf), ("p10", GOLD, tf, ts), ("v10", GREEN, ts, tc), ("p11", GOLD, tc, tm), ("v11", GREEN, tm, None)):
        ring(img, b[q], col, on(lt, t, e), 3, 4)
    browser(img, RIGHT, k, result(lt, 240, "reset", (ts + 0.4, "sans"), (tm + 0.4, "blue")))
    say(img, lt, [(0.4, "The body of the Website", "body { ... }", SKY), (tf, "font-family", "the kind of letters", GOLD_HI), (ts, "sans-serif", "simple, clean letters", GREEN), (tc, "background-color", "ពណ៌ផ្ទៃខាងក្រោយ", GOLD_HI), (tm, "midnightblue", "a dark blue", GREEN)])
    finish(img)


def s18(img, lt, dur):
    n = "18"
    title(img, "Text Color", 1)
    k = come(lt, 0.0, 0.4)
    tc, tw, ta = at(n, "Color", dur), at(n, "White", dur), at(n, "ប្ដូរពណ៌", dur)
    b = css(img, lt, k, body_rows(3), {"p12": come(lt, tc), "v12": come(lt, tw)}, 42)
    ring(img, b["p12"], GOLD, on(lt, tc, tw), 3, 4)
    ring(img, union([b["p12"], b["v12"]]), GREEN, come(lt, tw), 4, 5)
    pg, _ = browser(img, RIGHT, k, result(lt, 240, "blue", (tw + 0.4, "white")))
    u = (pg[2] - pg[0]) / 240
    shape(img, come(lt, max(ta, tw + 0.8)), lambda d: d.rounded_rectangle((pg[0] + 4, pg[1] + 4, pg[0] + 184 * u, pg[1] + 23 * u), 14, outline=GOLD + (255,), width=6))
    say(img, lt, [(0.4, "Last Step", "ចុងក្រោយ", SKY), (tc, "color", "the color of the text", GOLD_HI), (tw, "white", "color: white;", GREEN), (max(ta, tw + 0.8), "All Text in the body is White", "អក្សរពណ៌ស", GREEN)])
    finish(img)


def s19(img, lt, dur):
    n = "19"
    title(img, "The Result", 1)
    k = come(lt, 0.0, 0.4)
    t0, tw, tb, tg, tm = (at(n, s, dur) for s in ("មើលលទ្ធផល", "ពណ៌ស", "Background", "ចន្លោះ", "Margin"))
    pg, _ = browser(img, (210, 215, 1710, 660), k, result(lt, 400, "default", (t0, "white")))
    u = (pg[2] - pg[0]) / 400
    shape(img, on(lt, tw, tb), lambda d: d.rounded_rectangle((pg[0] + 4, pg[1] + 4, pg[0] + 184 * u, pg[1] + 23 * u), 14, outline=GOLD + (255,), width=7))
    shape(img, on(lt, tb, tg), lambda d: d.rounded_rectangle((203, 208, 1717, 667), 32, outline=GOLD + (255,), width=7))
    kc = come(lt, tg)
    C.H.arrow(img, (pg[0] + 270, pg[1] + 270), (pg[0] + 34, pg[1] + 90), kc, GOLD, 14)
    txt(img, (pg[0] + 300, pg[1] + 285), "starts at the top-left corner", 44, GOLD_HI, kc, "lm")
    for i, ((big, sm, col), t, e) in enumerate(zip((("White Text", "color: white;", WHITE), ("Blue Background", "midnightblue", SKY), ("No Space", "margin: 0; padding: 0;", GREEN)), (tw, tb, tg), (tb, tg, dur + 9))):
        x = 210 + i * 507
        panel(img, (x, 685, x + 486, 826), max(0.35 * k, come(lt, t)), t <= lt < e, col, big, sm, 41)
        sign(img, x + 444, 735, 22, "ok", come(lt, t + 0.2))
    say(img, lt, [(0.4, "Back to the Browser", "ត្រឡប់មក Browser", SKY), (tw, "The Text is White", "អក្សរពណ៌ស", GOLD_HI), (tb, "The Background is Midnight Blue", "background-color: midnightblue;", GOLD_HI), (tg, "The Space is Gone", "ចន្លោះត្រូវបានដកចេញ", GREEN), (tm, "margin and padding are 0", "* { margin: 0; padding: 0; }", GREEN)])
    finish(img)


# ================================================================ 20-21 summary, end
def s20(img, lt, dur):
    n = "20"
    title(img, "Project Setup Completed", 1)
    k = come(lt, 0.0, 0.4)
    t0, th, tc, tl, ts = at(n, "Project Portfolio", dur), at(n, "ហ្វាល់ អេច", dur), at(n, "ហ្វាល់ CSS", dur), at(n, "ភ្ជាប់", dur), at(n, "កំណត់ Style", dur)
    _, b = vscode(img, (60, 215, 480, 826), k, 417, project(lit="index.html" if th <= lt < tc else "style.css" if tc <= lt < tl else ""), head="Files")
    ring(img, union(b), GOLD, on(lt, t0, th), 2, 5)
    boxes = ((505, 215, 1225, 826), (1250, 215, 1860, 826))
    out = []
    for i, (box, rows, t) in enumerate(zip(boxes, (index(), body_rows(3)), (th, tc))):
        kk = max(0.4 * k, come(lt, t))
        area, _ = vscode(img, box, kk, tabs=(TABS[i],))
        out.append(editor(img, area, kk, rows, 32, nums=False, mid=True))
        edge = (on(lt, th, tc), on(lt, tc, tl))[i]
        shape(img, edge, lambda d: d.rounded_rectangle((box[0] - 5, box[1] - 5, box[2] + 5, box[3] + 5), 30, outline=GOLD + (255,), width=6))
    ring(img, union([out[0][q] for q in ("link", "end")]), GREEN, come(lt, tl), 4, 5)
    ring(img, union([out[1][q] for q in ("s0", "p02", "v02", "e0")]), SKY, come(lt, ts), 4, 4)
    ring(img, union([out[1][q] for q in ("s1", "p11", "v11", "e1")]), GREEN, come(lt, ts + 0.3), 4, 4)
    say(img, lt, [(0.4, "Project Setup Completed", "Portfolio is ready", GREEN), (th, "index.html", "the HTML file", GOLD_HI), (tc, "style.css", "the CSS file", SKY), (tl, "CSS is Linked to HTML", '<link rel="stylesheet" href="style.css">', GREEN), (ts, "The First Style", "Style ដំបូង", GREEN)])
    finish(img)


def s21(img, lt, dur):
    n = "21"
    th, tk, tb, te = at(n, "នៅក្នុងវីដេអូបន្ទាប់", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    tb2 = at(n, "ចាប់ផ្ដើមបង្កើត", dur)
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "Next Video: Hero Section" if lt >= th else "Project Setup: Done", out * (come(lt, th, 0.35) if lt >= th else 1 - come(lt, th - 0.3, 0.25)))
        a = ease_io(seg(lt, th, th + 0.8))

        def draw(w, h):
            old = step(400, "white", w, h)
            new = part("desktop", w, h, 90) if a > 0 else old
            return new if a >= 1 else Image.blend(old, new, a)
        box = (330, 215, 1590, 826)
        browser(img, box, k, draw)
        shape(img, come(lt, tb2) * out, lambda d: d.rounded_rectangle((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6), 32, outline=GOLD + (255,), width=6))
        for t, e, big, sm in ((0.4, th, "Project Setup: Done", "HTML + CSS are ready"), (th, tk, "Next: Build the Hero Section", "more beautiful, more attractive"), (tk, tb, "Thank You for Watching", "សូមអរគុណ"), (tb, None, "See You in the Next Video", "Seksaa Tech")):
            pair(img, 960, 890, big, sm, 52, come(lt, t) * (1 - (come(lt, e - 0.3, 0.3) if e else 0)) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
