"""CSS Colors & Backgrounds (CSS lesson 04, Seksaa Tech): motion style 1 `clean`, same look as lessons 1-3 (helpers reused).
16:9 only. One function per script line, s00..s31; SCENES maps the script's own scene names to them.
"""
import functools, json, math, pathlib, re, sys

import numpy as np
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "lesson1"), str(D.parent / "lesson2"), str(D.parent / "lesson3")]
import css_scenes as C  # noqa: E402
import selector_scenes as L3  # noqa: E402
from css_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                        come, seg, ease_io, clamp01, mono, font, text_w, txt, write, pair, heading, shape, card, ring,
                        code, union, window, finish, person, tag_pill, mix, paste_alpha)
from integration_scenes import notes, frame, end_card  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"04": 0.6, "08": 0.6, "12": 0.6, "18": 0.8, "25": 0.6, "31": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
RED_, GREEN_, BLUE_ = (255, 0, 0), (0, 128, 0), (0, 0, 255)          # CSS red, green, blue
PURPLE_, ORANGE_ = (128, 0, 128), (255, 165, 0)
A, B, NOTE = (60, 270, 1040, 800), (1100, 270, 1860, 800), (960, 885)   # editor, browser, label
WIDE = (360, 260, 1560, 810)


def _weight(s):
    """Rough speaking time of a piece of text: letters read one by one and digits take longer, a full stop is a pause."""
    return sum(3.5 if m in ("CSS", "RGB", "HTML") else 6 if m in "។!" else 4 if m == "#" or m.isdigit() else len(m)
               for m in re.findall(r"CSS|RGB|HTML|[។!#0-9]|[^។!#0-9]", s))


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + _weight(vo[:i]) / _weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


# ---------------------------------------------------------------- pictures (drawn here, no outside files)
@functools.lru_cache(maxsize=1)
def photo():
    """background.jpg: a sunset over mountains and a lake, the sun in the middle."""
    w, h = 1600, 1000
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip(y / 620, 0, 1)[..., None]
    im = np.array([38, 40, 110], np.float32) * (1 - v) + np.array([255, 150, 110], np.float32) * v
    r = np.hypot(x - 800, y - 430)
    im += (np.exp(-(r / 260) ** 2) * 0.75)[..., None] * np.array([255, 190, 90], np.float32)
    im = np.where((r < 88)[..., None], np.array([255, 240, 190], np.float32), im)
    xs = np.arange(w)
    for base, amp, f, ph, col in ((520, 80, 1.0, 0.4, (138, 82, 130)), (580, 70, 1.7, 2.0, (88, 54, 112)), (640, 48, 2.6, 4.1, (44, 34, 84))):
        t = xs / w * 2 * np.pi * f + ph
        ridge = base - amp * (np.sin(t) + 0.45 * np.sin(2.7 * t + 1) + 0.18 * np.sin(7.3 * t))
        im = np.where((y > ridge[None, :])[..., None], np.array(col, np.float32), im)
    lake = 720
    ref = im[lake - 1:lake - 1 - (h - lake) * 2:-2][: h - lake] * 0.62 + np.array([20, 24, 60], np.float32) * 0.5
    ref += (np.exp(-((x[lake:] - 800) / 90) ** 2) * (np.sin(y[lake:] * 0.35) > -0.1) * 0.5)[..., None] * np.array([255, 190, 110], np.float32)
    im[lake:] = ref
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert("RGBA")


@functools.lru_cache(maxsize=8)
def tile(s):
    """star.png: one flower, s px, on nothing."""
    q = 4
    im = Image.new("RGBA", (s * q, s * q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = s * q / 2, s * q * 0.17
    for i in range(6):
        a = i * math.pi / 3
        px, py = c + 1.25 * r * math.cos(a), c + 1.25 * r * math.sin(a)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(236, 84, 140, 255))
    d.ellipse((c - r * 0.8, c - r * 0.8, c + r * 0.8, c + r * 0.8), fill=(255, 190, 40, 255))
    return im.resize((s, s), Image.LANCZOS)


def cover(w, h):
    p = photo()
    f = max(w / p.width, h / p.height)
    q = p.resize((math.ceil(p.width * f), math.ceil(p.height * f)), Image.LANCZOS)
    x, y = (q.width - w) // 2, (q.height - h) // 2
    return q.crop((x, y, x + w, y + h))


REPEATS = {"repeat": (1, 1), "no-repeat": (0, 0), "repeat-x": (1, 0), "repeat-y": (0, 1)}


@functools.lru_cache(maxsize=40)
def bg_im(w, h, kind, ts=120):
    """Page background: an rgb colour, "cover" (photo), "auto" (photo in its own size, repeated) or a repeat value."""
    if isinstance(kind, tuple):
        return Image.new("RGBA", (w, h), kind + (255,))
    if kind == "cover":
        return cover(w, h)
    if kind == "auto":
        pw = int(w * 0.62)
        p = photo().resize((pw, int(pw * photo().height / photo().width)), Image.LANCZOS)
        im = Image.new("RGBA", (w, h))
        for y in range(0, h, p.height):
            for x in range(0, w, p.width):
                im.paste(p, (x, y))
        return im
    im = Image.new("RGBA", (w, h), (244, 247, 255, 255))
    rx, ry = REPEATS[kind]
    for y in range(0, h if ry else 1, ts):
        for x in range(0, w if rx else 1, ts):
            im.alpha_composite(tile(ts), (x, y))
    return im


@functools.lru_cache(maxsize=60)
def page_im(w, h, st):
    """One state of the web page. st = ("text", rows) with rows = ((text, size, colour)...) or ("bg", kind, ink, panel)."""
    if st[0] == "text":
        im = Image.new("RGBA", (w, h), WHITE + (255,))
        d, n = ImageDraw.Draw(im), len(st[1])
        for j, (s, size, col) in enumerate(st[1]):
            f = font(min(size, int(size * (w - 80) / text_w(s, font(size)))))
            d.text((w / 2, h * (j + 0.5) / n), s, font=f, fill=tuple(col), anchor="mm")
        return im
    _, kind, ink, panel = st
    im = bg_im(w, h, kind, max(70, int(w * 0.16))).copy()
    u = w / 760
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if panel:
        d.rounded_rectangle((w * 0.2, h * 0.17, w * 0.8, h * 0.83), 26 * u, fill=(255, 255, 255, 215))
    d.text((w / 2, h * 0.33), "My Website", font=font(int(70 * u)), fill=tuple(ink) + (255,), anchor="mm")
    d.text((w / 2, h * 0.5), "Welcome to my page", font=font(int(34 * u), "Medium"), fill=tuple(ink) + (255,), anchor="mm")
    d.rounded_rectangle((w / 2 - 105 * u, h * 0.62, w / 2 + 105 * u, h * 0.62 + 58 * u), 29 * u, fill=GOLD + (255,))
    d.text((w / 2, h * 0.62 + 29 * u), "Start now", font=font(int(28 * u)), fill=NAVY + (255,), anchor="mm")
    im.alpha_composite(lay)
    return im


def hello(col, size=96, s="Hello World"):
    return ("text", ((s, size, col),))


PLAIN = ("bg", (255, 255, 255), INK, False)
BLUE_BG = ("bg", BLUE_, WHITE, False)
COVER = ("bg", "cover", INK, True)
AUTO = ("bg", "auto", INK, True)


def tiled(v):
    return ("bg", v, INK, True)


def put(img, pg, im, k):
    """Paste a page picture under the bar of a browser window, with its round corners."""
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, -40, w - 1, h - 1), 23, fill=255)
    im = im.copy()
    im.putalpha(m)
    paste_alpha(img, im, (int(pg[0]) + 3, int(pg[1])), clamp01(k))


def room(pg):
    return int(pg[2] - pg[0]) - 6, int(pg[3] - pg[1]) - 3


def stage(img, box, k, lt, states, url="index.html"):
    """Browser going through states = [(time, state)], each fading into the next."""
    pg = window(img, box, k, url)
    if k <= 0:
        return pg
    w, h = room(pg)
    im = page_im(w, h, states[0][1])
    for t, st in states[1:]:
        a = ease_io(seg(lt, t, t + 0.6))
        if a > 0:
            im = page_im(w, h, st) if a >= 1 else Image.blend(im, page_im(w, h, st), a)
    put(img, pg, im, k)
    return pg


# ---------------------------------------------------------------- a long page that scrolls
@functools.lru_cache(maxsize=4)
def long_content(w, h):
    lay = Image.new("RGBA", (w, h * 2), (0, 0, 0, 0))
    d, u = ImageDraw.Draw(lay), w / 760
    n, ch = 6, h * 2 / 6
    for i in range(n):
        y = i * ch + 16 * u
        d.rounded_rectangle((w * 0.12, y, w * 0.88, y + ch - 32 * u), 20 * u, fill=(255, 255, 255, 225))
        d.text((w * 0.17, y + ch * 0.24), f"Content {i + 1}", font=font(int(40 * u)), fill=INK + (255,), anchor="lm")
        for j, f in enumerate((0.62, 0.48)):
            yy = y + ch * (0.46 + 0.16 * j)
            d.rounded_rectangle((w * 0.17, yy, w * (0.17 + f), yy + 11 * u), 5 * u, fill=(176, 186, 206, 255))
    return lay


@functools.lru_cache(maxsize=4)
def long_photo(w, h):
    im, c = Image.new("RGBA", (w, h * 2)), cover(w, h)
    im.paste(c, (0, 0)); im.paste(c, (0, h))
    return im


def scroller(img, box, k, p, fixed, url="index.html"):
    """Browser with a long page scrolled by p (0..1). fixed: the picture stays; otherwise it moves with the page."""
    pg = window(img, box, k, url)
    if k <= 0:
        return pg
    w, h = room(pg)
    y = int(h * clamp01(p))
    im = cover_cached(w, h).copy() if fixed else long_photo(w, h).crop((0, y, w, y + h))
    im.alpha_composite(long_content(w, h).crop((0, y, w, y + h)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((w - 20, 8, w - 8, h - 14), 6, fill=(225, 230, 240, 255))
    top = 8 + (h - 22) * 0.5 * clamp01(p)
    d.rounded_rectangle((w - 20, top, w - 8, top + (h - 22) * 0.5), 6, fill=(96, 110, 140, 255))
    put(img, pg, im, k)
    return pg


@functools.lru_cache(maxsize=4)
def cover_cached(w, h):
    return cover(w, h)


def swing(lt, t0, period=5.0):
    """Scroll position: down and up again, smoothly, from t0."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * max(0.0, lt - t0) / period)


# ---------------------------------------------------------------- code
def css(img, box, k, sel, decls, a=None, size=64, name="style.css"):
    """Editor with one rule on several lines. decls = [(property, [(part name, text, colour)...], break?)].
    a = {part: open 0..1} (missing = open); parts: sel, p0, p1..., and the names given in decls. Returns {part: box}."""
    a = a or {}
    g = lambda n: float(a.get(n, 1))
    lines, names = [[(sel, SKY, g("sel")), (" {", SOFT, g("sel"))]], [["sel", "{"]]
    for j, (prop, vals, brk) in enumerate(decls):
        row, nm = [("  " + prop, GOLD, g(f"p{j}")), (":", SOFT, g(f"p{j}"))], [f"p{j}", f":{j}"]
        if brk:
            lines.append(row); names.append(nm)
            row, nm = [], []
        for q, (n, s, col) in enumerate(vals):
            row.append((("    " if brk else " ") + s if q == 0 else s, col, g(n)))
            nm.append(n)
        row.append((";", SOFT, g(vals[-1][0]))); nm.append(f";{j}")
        lines.append(row); names.append(nm)
    lines.append([("}", SOFT, g("sel"))]); names.append(["}"])
    out = {}
    for row, nm in zip(L3.ed(img, box, k, name, lines, size), names):
        out.update(zip(nm, row))
    return out


def val(s, n="v0"):
    return [(n, s, GREEN)]


URL = [("u", "url(", SKY), ("f", '"background.jpg"', GREEN), ("u2", ")", SKY)]
STAR = [("u", "url(", SKY), ("f", '"flower.png"', GREEN), ("u2", ")", SKY)]
HEADS = ["Color Names", "HEX Colors", "RGB Colors", "Background Color", "Background Image", "Background Size & Position",
         "Background Repeat", "Background Attachment"]
KH = ["ឈ្មោះពណ៌", "កូដពណ៌ HEX", "ពណ៌ RGB", "ពណ៌ផ្ទៃខាងក្រោយ", "រូបភាពផ្ទៃខាងក្រោយ", "ទំហំ និងទីតាំងរូបភាព", "បង្ហាញរូបភាពដដែលៗ", "ផ្លាស់ទី ឬនៅថេរ"]


def head(img, i, k=1):
    heading(img, f"{i + 1}. {HEADS[i]}", KH[i], k)


def mark(img, b, n, col, k, pad=7):
    if n in b:
        ring(img, b[n], col, k, pad, 4)


def example(img, lt, dur, n, i, sel, decls, cues, plain, size=64):
    """Code typed as the voice names it. cues = [(phrase, nth, part, colour, kh, en, extra parts)]; the parts open and get a ring."""
    head(img, i)
    ts = [at(n, p, dur, q) for p, q, *_ in cues]
    a = {}
    for (_, _, part, _, _, _, more), t in zip(cues, ts):
        for m in (part,) + more:
            a.setdefault(m, come(lt, t, 0.7))
    b = css(img, A, come(lt, 0.0, 0.4), sel, decls, a, size)
    for j, ((_, _, part, col, _, _, more), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        r = [b[m] for m in (part,) + more if m in b and m[0] != "p" or m == part]
        ring(img, union(r), col, come(lt, t + 0.35) * (1 - off), 7, 4)
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, plain)])
    notes(img, lt, *NOTE, [(t, kh, en, col) for (_, _, _, col, kh, en, _), t in zip(cues, ts)], 52)
    finish(img)


def result(img, lt, dur, i, sel, prop, plain, steps):
    """The page changes, and the value in the code with it. steps = [(time, value, state, kh, en, colour)]."""
    head(img, i)
    now = max([0] + [j for j, s in enumerate(steps) if lt >= s[0]])
    s = steps[now]
    k = 1.0 if now == 0 else come(lt, s[0], 0.4)
    b = css(img, A, 1, sel, [(prop, val(s[1]), len(prop) + len(s[1]) > 26)], {"v0": k})
    mark(img, b, "v0", GREEN, come(lt, s[0]))
    stage(img, B, 1, lt, [(0, plain)] + [(q[0], q[2]) for q in steps])
    frame(img, B, GOLD, come(lt, steps[0][0]) * (1 - come(lt, steps[0][0] + 1.8, 0.4)), 10, 5)
    notes(img, lt, *NOTE, [(q[0], q[3], q[4], q[5]) for q in steps], 52)
    finish(img)


# ================================================================ 00-01
def s00(img, lt, dur):
    """All on screen from frame 0; each card lights up when it is named."""
    W, tc, tb, te = S.W, at("00", "CSS Colors", dur), at("00", "Backgrounds", dur), at("00", "ដែលជា", dur)
    tag_pill(img, W / 2, 100, "មេរៀនទី ៤ · Lesson 04", 44, GOLD, 1)
    txt(img, (W / 2, 200), "CSS Colors & Backgrounds", 84, WHITE)
    txt(img, (W / 2, 292), "ពណ៌ និងផ្ទៃខាងក្រោយ", 50, GOLD_HI)
    person(img, 320, 600, 118, 1, lt, wave=lt < 2.6)
    on = (1.0 if tc <= lt < tb else 0.0, 1.0 if tb <= lt < te + 1.5 else 0.0)
    for j, (x, en) in enumerate(((640, "Colors"), (1260, "Backgrounds"))):
        b = (x, 420, x + 570, 900)
        card(img, b, 1, GOLD if on[j] else WHITE, glow=on[j])
        txt(img, (x + 285, 835), en, 60, WHITE)
        if j == 0:
            for q, col in enumerate((RED_, ORANGE_, (255, 215, 0), GREEN_, BLUE_, PURPLE_)):
                cx, cy = x + 125 + (q % 3) * 160, 530 + (q // 3) * 150
                r = 58 + 5 * math.sin(lt * 2.2 + q)
                shape(img, 1, lambda d: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), outline=WHITE + (255,), width=4))
        else:
            stage(img, (x + 50, 455, x + 520, 775), 1, lt, [(0, COVER)])
    finish(img)


def s01(img, lt, dur):
    n = "01"
    heading(img, "CSS Colors", "What is CSS color?", 1 if lt > 0.4 else come(lt, 0.0, 0.4))
    t1, t2, t3 = at(n, "ពណ៌អក្សរ", dur), at(n, "ពណ៌ចំណងជើង", dur), at(n, "ពណ៌របស់", dur)
    box = (560, 260, 1800, 840)
    pg = window(img, box, come(lt, 0.1), "index.html")
    k, h = come(lt, 0.1), pg[3] - pg[1]
    k1, k2, k3 = (come(lt, t, 0.6) for t in (t1, t2, t3))
    x, ys = pg[0] + 80, [pg[1] + h * f for f in (0.2, 0.48, 0.78)]
    write(img, (x, ys[0]), "Heading", font(100), mix(INK, (200, 0, 0), k2), k, "lm")
    write(img, (x, ys[1]), "This is a paragraph.", font(58, "Medium"), mix(INK, BLUE_, k1), k, "lm")
    shape(img, k, lambda d: d.rounded_rectangle((x, ys[2] - 48, x + 300, ys[2] + 48), 48, fill=mix((205, 210, 220), GREEN_, k3) + (255,)))
    write(img, (x + 150, ys[2]), "Button", font(46), mix(INK, WHITE, k3), k)
    for j, (kh, en, kk, y) in enumerate((("ពណ៌ចំណងជើង", "Heading color", k2, ys[0]), ("ពណ៌អក្សរ", "Text color", k1, ys[1]), ("ពណ៌ធាតុផ្សេងៗ", "Other elements", k3, ys[2]))):
        b = (70, y - 75, 500, y + 75)
        card(img, b, 0.3 * k + 0.7 * kk if kk > 0 else 0.3 * k, GOLD if kk > 0.5 else WHITE, glow=kk)
        txt(img, (285, y - 26), kh, 44, WHITE, kk)
        txt(img, (285, y + 34), en, 34, GOLD_HI, kk, weight="Medium")
    notes(img, lt, 1180, 905, [(at(n, "HTML", dur), "ដាក់ពណ៌ទៅលើ HTML Elements", "color on HTML elements", SKY)], 46)
    finish(img)


# ================================================================ 1 colour names
def s02(img, lt, dur):
    n = "02"
    head(img, 0, come(lt, 0.0, 0.4))
    ts = [at(n, c, dur) for c in ("red", "blue", "green")]
    tm = at(n, "ពណ៌ផ្សេងៗ", dur)
    for j, (s, col, kh, t) in enumerate((("red", RED_, "ក្រហម", ts[0]), ("blue", BLUE_, "ខៀវ", ts[1]), ("green", GREEN_, "បៃតង", ts[2]))):
        k, on = max(0.35 * come(lt, 0.4 + j * 0.15), come(lt, t)), come(lt, t)
        x = 120 + j * 590
        b = (x, 270, x + 500, 690)
        card(img, b, k, col, glow=on)
        shape(img, k, lambda d: d.rounded_rectangle((x + 40, 310, x + 460, 500), 26, fill=col + (255,), outline=WHITE + (255,), width=3))
        write(img, (x + 250, 563), s, mono(68), WHITE, k)
        txt(img, (x + 250, 640), kh, 46, GOLD_HI, k)
    for j, (s, col) in enumerate((("orange", ORANGE_), ("gold", (255, 215, 0)), ("pink", (255, 192, 203)), ("purple", PURPLE_), ("cyan", (0, 255, 255)))):
        k = come(lt, tm + j * 0.15)
        cx = 288 + j * 336
        shape(img, k, lambda d: d.rounded_rectangle((cx - 145, 750, cx + 145, 840), 45, fill=col + (255,), outline=WHITE + (255,), width=3))
        write(img, (cx, 795), s, mono(42), WHITE if s == "purple" else NAVY, k)
    txt(img, (960, 915), "និងឈ្មោះពណ៌ជាច្រើនទៀត", 46, SOFT, come(lt, tm + 0.6))
    finish(img)


P0 = hello((0, 0, 0), 96, "Paragraph")


def s03(img, lt, dur):
    example(img, lt, dur, "03", 0, "p", [("color", val("green"), False)],
            [("p ដែល", 0, "sel", SKY, "សេឡិចទ័រ", "p = Selector", ()), ("color", 0, "p0", GOLD, "ប្រូភើធី", "color = Property", ()),
             ("green", 0, "v0", GREEN, "តម្លៃពណ៌បៃតង", "green = Value", ())], P0, 84)


def para(c, s="Paragraph"):
    return hello(c, 96, s)


def s04(img, lt, dur):
    n = "04"
    t, t2 = at(n, "យើងនឹងឃើញ", dur), at(n, "ប្តូរទៅប្រើ", dur)
    result(img, lt, dur, 0, "p", "color", P0, [(t, "green", para(GREEN_), "លទ្ធផល ៖ ពណ៌បៃតង".replace(" ៖", ""), "color: green;", GREEN),
                                              (t2, "red", para(RED_), "ពណ៌ក្រហម", "color: red;", GOLD_HI), (t2 + 1.4, "blue", para(BLUE_), "ពណ៌ខៀវ", "color: blue;", SKY)])


# ================================================================ 2 HEX
def s05(img, lt, dur):
    n = "05"
    head(img, 1, come(lt, 0.0, 0.4))
    t0, t1, t2, t3 = at(n, "ហិចសា Color គឺ", dur), at(n, "លេខ", dur), at(n, "អក្សរ", dur), at(n, "សញ្ញា", dur)
    cols = [("#ff0000", (255, 0, 0)), ("#ff8800", (255, 136, 0)), ("#ffdd00", (255, 221, 0)), ("#00aa55", (0, 170, 85)), ("#0000ff", (0, 0, 255)), ("#8800cc", (136, 0, 204))]
    k = come(lt, 0.3)
    b = code(img, 960, 390, [("#", GOLD), ("0000", GREEN), ("ff", SKY)], 190, k, glow=0.5)
    ring(img, b[1], GREEN, come(lt, t1) * (1 - come(lt, t3 - 0.1, 0.3)), 4, 5)
    ring(img, b[2], SKY, come(lt, t2) * (1 - come(lt, t3 - 0.1, 0.3)), 4, 5)
    ring(img, b[0], GOLD, come(lt, t3), 4 + 3 * math.sin(lt * 4), 6)
    for j, (s, c) in enumerate(cols):
        kk, cx = come(lt, t0 + j * 0.15), 210 + j * 300
        shape(img, kk, lambda d: d.rounded_rectangle((cx - 125, 590, cx + 125, 720), 24, fill=c + (255,), outline=WHITE + (255,), width=3))
        write(img, (cx, 765), s, mono(44), WHITE, kk)
    notes(img, lt, *NOTE, [(t1, "លេខ និងអក្សរ", "numbers + letters", GREEN), (t3, "ចាប់ផ្តើមដោយសញ្ញា #", "starts with # (hash)", GOLD_HI)], 52)
    finish(img)


def s06(img, lt, dur):
    n = "06"
    head(img, 1)
    t6, t1, t2, t3 = at(n, "៦ តួ", dur), at(n, "លេខពី", dur), at(n, "អក្សរ A", dur), at(n, "ឧទាហរណ៍", dur)
    tb = at(n, "គឺជាកូដ", dur)
    write(img, (300, 390), "#", mono(150), GOLD, come(lt, 0.2))
    for j, s in enumerate("0000ff"):
        k, x = come(lt, t6 + j * 0.1), 400 + j * 175
        kv = come(lt, t3 + j * 0.12)
        card(img, (x, 295, x + 155, 485), max(k, 0.25 * come(lt, 0.2)), (RED_, GREEN, SKY)[j // 2] if kv > 0 else GOLD, glow=k * 0.5)
        write(img, (x + 77, 390), s, mono(120), WHITE, kv)
        txt(img, (x + 77, 390), str(j + 1), 70, SOFT, k * (1 - come(lt, t3 - 0.3, 0.3)))
    for j, (s, c) in enumerate((("Red", (255, 120, 120)), ("Green", GREEN), ("Blue", SKY))):
        txt(img, (400 + 165 + j * 350, 535), s, 40, c, come(lt, t3 + 0.6 + j * 0.15), weight="Medium")
    for chars, t, x0, step, col in (("0123456789", t1, 105, 98, GREEN), ("ABCDEF", t2, 1180, 110, SKY)):
        for j, s in enumerate(chars):
            k = come(lt, t + j * 0.09)
            x = x0 + j * step
            shape(img, k, lambda d: d.rounded_rectangle((x, 620, x + step - 14, 730), 18, fill=(255, 255, 255, 26), outline=col + (255,), width=3))
            write(img, (x + (step - 14) / 2, 675), s, mono(58), col, k)
    kb = come(lt, tb)
    shape(img, kb, lambda d: d.rounded_rectangle((1500, 295, 1800, 485), 30, fill=BLUE_ + (255,), outline=WHITE + (255,), width=4))
    notes(img, lt, *NOTE, [(t6, "៦ តួអក្សរ", "6 characters", GOLD_HI), (t1, "លេខ 0 ដល់ 9", "numbers 0 to 9", GREEN), (t2, "អក្សរ A ដល់ F", "letters A to F", SKY),
                           (tb, "#0000ff ជាពណ៌ខៀវ", "#0000ff = blue", SKY)], 52)
    finish(img)


H0 = para((0, 0, 0), "Heading")


def s07(img, lt, dur):
    example(img, lt, dur, "07", 1, "h1", [("color", val("#ff0000"), False)],
            [("h1", 0, "sel", SKY, "សេឡិចទ័រ", "h1 = Selector", ()), ("color", 0, "p0", GOLD, "ប្រូភើធី", "color = Property", ()),
             ("#ff0000", 0, "v0", GREEN, "កូដពណ៌ក្រហម", "#ff0000 = red", ())], H0, 84)


def s08(img, lt, dur):
    n = "08"
    t, t2 = at(n, "អក្សរ Heading", dur), at(n, "ហិចសា", dur)
    q = [(t, "#ff0000", (255, 0, 0), "លទ្ធផល ពណ៌ក្រហម", GREEN), (t2, "#ff8800", (255, 136, 0), "ពណ៌ទឹកក្រូច", GOLD_HI),
         (t2 + 1.5, "#00aa55", (0, 170, 85), "ពណ៌បៃតង", GREEN), (t2 + 3.0, "#8800cc", (136, 0, 204), "ពណ៌ស្វាយ", SKY)]
    result(img, lt, dur, 1, "h1", "color", H0, [(a, s, para(c, "Heading"), kh, f"color: {s};", col) for a, s, c, kh, col in q])


# ================================================================ 3 RGB
@functools.lru_cache(maxsize=64)
def lights(a, b, c):
    """Red, green and blue light circles; where they meet the light adds up. a, b, c = 0..20 strength."""
    s = 560
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    im = np.zeros((s, s, 4), np.float32)
    for ch, (cx, cy), k in ((0, (280, 185), a), (1, (185, 350), b), (2, (375, 350), c)):
        m = np.clip(168 - np.hypot(x - cx, y - cy), 0, 1) * k / 20
        im[..., ch] = m * 255
        im[..., 3] = np.maximum(im[..., 3], m * 255)
    return Image.fromarray(im.astype(np.uint8), "RGBA")


CH = [("R", "Red", "ពណ៌ក្រហម", RED_), ("G", "Green", "ពណ៌បៃតង", (0, 255, 0)), ("B", "Blue", "ពណ៌ខៀវ", BLUE_)]


def s09(img, lt, dur):
    n = "09"
    head(img, 2, come(lt, 0.0, 0.4))
    ts, tk = [at(n, c[1], dur) for c in CH], [at(n, c[2], dur) for c in CH]
    paste_alpha(img, lights(*(int(20 * come(lt, t)) for t in ts)), (180, 300), 1)
    for j, (a, en, kh, col) in enumerate(CH):
        k, on = come(lt, ts[j]), come(lt, tk[j]) * (1 - (come(lt, tk[j + 1], 0.3) if j < 2 else 0))
        c = ((255, 110, 110), (90, 235, 120), (110, 160, 255))[j]
        y = 290 + j * 205
        card(img, (900, y, 1800, y + 180), max(k, 0.6 * come(lt, 0.2 + 0.1 * j)), c, glow=on)
        write(img, (1000, y + 90), a, mono(120), c, come(lt, 0.3 + 0.15 * j))
        write(img, (1110, y + 90), "=", mono(70), SOFT, k)
        txt(img, (1190, y + 58), en, 66, WHITE, k, "lm")
        txt(img, (1190, y + 130), kh, 46, c, come(lt, tk[j]), "lm")
    finish(img)


def s10(img, lt, dur):
    n = "10"
    head(img, 2)
    ts = [at(n, c[1], dur) for c in CH]
    t0, tz, tm = at(n, "តម្លៃនីមួយៗ", dur), at(n, "តម្លៃសូន្យ", dur), at(n, "ហើយតម្លៃ", dur)
    b = code(img, 960, 340, [("rgb(", SKY), ("red", (255, 110, 110)), (", ", SOFT), ("green", (90, 235, 120)), (", ", SOFT), ("blue", (110, 160, 255)), (")", SKY)], 100, come(lt, 0.2), glow=0.4)
    f = 0.5 - 0.5 * math.cos(max(0, lt - t0) * 2.0)                    # sweep, then 0, then 255
    f = f * (1 - come(lt, tz, 0.6)) + come(lt, tm + 0.3, 1.2)
    f = min(1.0, f)
    for j, (_, en, kh, col) in enumerate(CH):
        c = ((255, 110, 110), (90, 235, 120), (110, 160, 255))[j]
        ring(img, b[1 + 2 * j], c, come(lt, ts[j]) * (1 - come(lt, t0 - 0.2, 0.3)), 2, 4)
        k, y = come(lt, max(ts[j], 0.4)), 510 + j * 120
        txt(img, (150, y), en, 50, c, k, "lm")
        shape(img, k, lambda d: (d.rounded_rectangle((420, y - 22, 1320, y + 22), 22, fill=(255, 255, 255, 30), outline=(150, 170, 200, 255), width=2),
                                 d.rounded_rectangle((420, y - 22, 464 + 856 * f, y + 22), 22, fill=c + (255,))))
        write(img, (1430, y), str(round(255 * f)), mono(58), WHITE, k)
        shape(img, k, lambda d: d.rounded_rectangle((1570, y - 46, 1770, y + 46), 22, fill=tuple(int(q * f) for q in col) + (255,), outline=WHITE + (255,), width=3))
    notes(img, lt, *NOTE, [(ts[0], "តម្លៃបី", "3 values", GOLD_HI), (t0, "ពី 0 ដល់ 255", "from 0 to 255", GOLD_HI), (tz, "0 = មិនបញ្ចេញពណ៌", "0 = no light", SOFT),
                           (tm, "255 = ខ្លាំងបំផុត", "255 = full light", GREEN)], 52)
    finish(img)


def rgb(r, g, b):
    return [("fn", "rgb(", SKY), ("r", str(r), (255, 110, 110)), ("c1", ", ", SOFT), ("g", str(g), (90, 235, 120)), ("c2", ", ", SOFT), ("b", str(b), (110, 160, 255)), ("fe", ")", SKY)]


def s11(img, lt, dur):
    n = "11"
    head(img, 2)
    tp, tc, tv = at(n, "p Selector", dur), at(n, "color", dur), at(n, "rgb(", dur)
    tr = [at(n, c + " មានតម្លៃ", dur) for c in ("Red", "Green", "Blue")]
    te = at(n, "ដូច្នេះ", dur)
    kv = come(lt, tv, 0.8)
    b = css(img, A, come(lt, 0.0, 0.4), "p", [("color", rgb(0, 0, 255), False)], dict(sel=come(lt, tp), p0=come(lt, tc), **{q: kv for q in ("fn", "r", "c1", "g", "c2", "b", "fe")}))
    mark(img, b, "sel", SKY, come(lt, tp + 0.3) * (1 - come(lt, tc, 0.3)))
    mark(img, b, "p0", GOLD, come(lt, tc + 0.3) * (1 - come(lt, tv, 0.3)))
    for j, q in enumerate("rgb"):
        mark(img, b, q, CH[j][3] if j != 2 else SKY, come(lt, tr[j]) * (1 - come(lt, (tr + [te])[j + 1] - 0.1, 0.3)), 6)
    ring(img, union([b["fn"], b["fe"]]), GREEN, come(lt, te), 7, 4)
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, P0), (te + 0.4, para(BLUE_))])
    notes(img, lt, *NOTE, [(tp, "សេឡិចទ័រ", "p = Selector", SKY), (tc, "ប្រូភើធី", "color = Property", GOLD), (tr[0], "ក្រហម 0", "Red = 0", (255, 110, 110)),
                           (tr[1], "បៃតង 0", "Green = 0", (90, 235, 120)), (tr[2], "ខៀវ 255", "Blue = 255", (110, 160, 255)), (te, "បង្ហាញជាពណ៌ខៀវ", "rgb(0, 0, 255) = blue", SKY)], 52)
    finish(img)


def s12(img, lt, dur):
    n = "12"
    t, t2 = at(n, "អក្សរ Paragraph", dur), at(n, "ផ្លាស់ប្តូរ", dur)
    q = [(t, (0, 0, 255), "លទ្ធផល ពណ៌ខៀវ", SKY), (t2, (255, 0, 0), "ពណ៌ក្រហម", (255, 110, 110)), (t2 + 1.4, (0, 128, 0), "ពណ៌បៃតង", GREEN), (t2 + 2.8, (128, 0, 128), "ពណ៌ស្វាយ", GOLD_HI)]
    result(img, lt, dur, 2, "p", "color", P0, [(a, "rgb({}, {}, {})".format(*c), para(c), kh, "color: rgb({}, {}, {});".format(*c), col) for a, c, kh, col in q])


# ================================================================ 4 background colour
def s13(img, lt, dur):
    n = "13"
    head(img, 3, come(lt, 0.0, 0.4))
    t, tp = at(n, "កំណត់ពណ៌", dur), at(n, "background-color", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, PLAIN), (t + 0.3, BLUE_BG)])
    frame(img, WIDE, GOLD, come(lt, t), 12, 6)
    notes(img, lt, *NOTE, [(t, "ពណ៌ផ្ទៃខាងក្រោយ", "Background Color", GOLD_HI), (tp, "ប្រូភើធី", "background-color", GOLD)], 52)
    finish(img)


def s14(img, lt, dur):
    example(img, lt, dur, "14", 3, "body", [("background-color", val("blue"), False)],
            [("body", 0, "sel", SKY, "សេឡិចទ័រ", "body = Selector", ()), ("background-color", 0, "p0", GOLD, "ប្រូភើធី", "background-color = Property", ()),
             ("blue", 0, "v0", GREEN, "តម្លៃពណ៌ខៀវ", "blue = Value", ()), ("Body ទាំងមូល", 0, "sel", SKY, "ផ្ទៃខាងក្រោយទាំងមូល", "the whole page", ())], PLAIN, 64)


def s15(img, lt, dur):
    n = "15"
    t = [at(n, p, dur) for p in ("ផ្ទៃខាងក្រោយ", "Color Names", "ហិចសា", "RGB")]
    result(img, lt, dur, 3, "body", "background-color", PLAIN,
           [(t[0], "blue", BLUE_BG, "ផ្ទៃខាងក្រោយពណ៌ខៀវ", "blue background", SKY), (t[1], "blue", BLUE_BG, "ឈ្មោះពណ៌", "Color Name", GOLD_HI),
            (t[2], "#0000ff", BLUE_BG, "កូដពណ៌ HEX", "HEX Color", GOLD_HI), (t[3], "rgb(0, 0, 255)", BLUE_BG, "ពណ៌ RGB", "RGB Color", GOLD_HI)])


# ================================================================ 5 background image
def s16(img, lt, dur):
    n = "16"
    head(img, 4, come(lt, 0.0, 0.4))
    t1, t = at(n, "ក្រៅពី", dur), at(n, "ប្រើរូបភាព", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, PLAIN), (t1, BLUE_BG), (t, COVER)])
    frame(img, WIDE, GOLD, come(lt, t), 12, 6)
    notes(img, lt, *NOTE, [(t1, "ពណ៌ផ្ទៃខាងក្រោយ", "Background Color", SKY), (t, "រូបភាពផ្ទៃខាងក្រោយ", "Background Image", GOLD_HI)], 52)
    finish(img)


def s17(img, lt, dur):
    example(img, lt, dur, "17", 4, "body", [("background-image", URL, True)],
            [("នៅក្នុង Code", 0, "sel", SKY, "សេឡិចទ័រ", "body = Selector", ()), ("background-image", 0, "p0", GOLD, "ប្រូភើធី", "background-image = Property", ()),
             ("url", 0, "u", SKY, "ទីតាំងរូបភាព", "url( ) = where the image is", ("u2",)), ("background.jpg", 0, "f", GREEN, "ឈ្មោះរូបភាព", "background.jpg = file name", ())], PLAIN, 56)


def s18(img, lt, dur):
    n = "18"
    head(img, 4)
    t, t2 = at(n, "រូបភាព", dur), at(n, "Body", dur)
    b = css(img, A, 1, "body", [("background-image", URL, True)], size=56)
    mark(img, b, "f", GREEN, come(lt, t) * (1 - come(lt, t2, 0.3)))
    mark(img, b, "sel", SKY, come(lt, t2))
    stage(img, B, 1, lt, [(0, PLAIN), (t, AUTO)])
    frame(img, B, GOLD, come(lt, t), 10, 5)
    notes(img, lt, *NOTE, [(t, "លទ្ធផល រូបភាពផ្ទៃខាងក្រោយ", "Result: background image", GOLD_HI)], 52)
    finish(img)


# ================================================================ 6 size + position
def s19(img, lt, dur):
    n = "19"
    head(img, 5, come(lt, 0.0, 0.4))
    t1, t2 = at(n, "Background Size", dur), at(n, "Background Position", dur)
    ts, tp = at(n, "កំណត់ទំហំ", dur), at(n, "ទីតាំង", dur)
    for j, (kh, en, t, tt) in enumerate((("ទំហំរូបភាព", "background-size", t1, ts), ("ទីតាំងរូបភាព", "background-position", t2, tp))):
        x0, k = 80 + j * 900, max(0.35 * come(lt, 0.2), come(lt, t))
        on = come(lt, tt) * (1 - (come(lt, tp, 0.3) if j == 0 else 0))
        box = (x0, 270, x0 + 860, 740)
        pg = window(img, box, k, "index.html")
        w, h = room(pg)
        im = Image.new("RGBA", (w, h), (236, 241, 252, 255))
        q = max(0.0, lt - t)
        s = 0.30 + 0.62 * (0.5 - 0.5 * math.cos(q * 1.7)) if j == 0 else 0.42
        ph = photo().resize((int(w * s), int(w * s * 0.5)), Image.BILINEAR)
        fx, fy = (0.5, 0.5) if j == 0 else (0.5 - 0.5 * math.cos(q * 1.5), 0.5 - 0.5 * math.cos(q * 0.75))
        px, py = int((w - ph.width) * fx), int((h - ph.height) * fy)
        im.paste(ph, (px, py))
        ImageDraw.Draw(im).rectangle((px, py, px + ph.width - 1, py + ph.height - 1), outline=GOLD + (255,), width=6)
        put(img, pg, im, k)
        frame(img, box, GOLD, on, 8, 5)
        pair(img, x0 + 430, 830, kh, en, 54, k, GOLD_HI)
    finish(img)


SIZE = [("background-image", URL, True), ("background-size", val("cover"), False), ("background-position", val("center", "v1"), False)]


def s20(img, lt, dur):
    n = "20"
    head(img, 5)
    t1, tv, tw, t2, tc = at(n, "background-size", dur), at(n, "cover", dur), at(n, "គ្របដណ្តប់", dur), at(n, "background-position", dur), at(n, "center", dur)
    b = css(img, A, come(lt, 0.0, 0.4), "body", SIZE, dict(p1=come(lt, t1), v0=come(lt, tv), p2=come(lt, t2), v1=come(lt, tc)), 52)
    off = 1 - come(lt, t2 - 0.1, 0.3)
    mark(img, b, "p1", GOLD, come(lt, t1 + 0.3) * (1 - come(lt, tv + 0.2, 0.3)))
    mark(img, b, "v0", GREEN, come(lt, tv + 0.3) * off)
    mark(img, b, "p2", GOLD, come(lt, t2 + 0.3) * (1 - come(lt, tc + 0.2, 0.3)))
    mark(img, b, "v1", GREEN, come(lt, tc + 0.3))
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, AUTO)])
    notes(img, lt, *NOTE, [(t1, "ទំហំរូបភាព", "background-size", GOLD_HI), (tw, "គ្របដណ្តប់ផ្ទៃទាំងមូល", "cover = fill the whole area", GREEN),
                           (t2, "ទីតាំងរូបភាព", "background-position", GOLD_HI), (tc + 0.5, "ដាក់នៅចំកណ្តាល", "center", GREEN)], 52)
    finish(img)


def s21(img, lt, dur):
    n = "21"
    head(img, 5)
    t, tc, te = at(n, "គ្របដណ្តប់", dur), at(n, "ចំកណ្តាល", dur), at(n, "វាជួយ", dur)
    pg = stage(img, WIDE, 1, lt, [(0, AUTO), (t, COVER)])
    k = come(lt, t) * (1 - come(lt, tc, 0.3))
    frame(img, WIDE, GOLD, k + come(lt, te), 12, 6)
    kc, cx, cy = come(lt, tc) * (1 - come(lt, te, 0.3)), (pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2
    shape(img, kc, lambda d: (d.line((cx, pg[1] + 6, cx, pg[3] - 6), fill=GOLD + (255,), width=5), d.line((pg[0] + 6, cy, pg[2] - 6, cy), fill=GOLD + (255,), width=5)))
    notes(img, lt, *NOTE, [(0.0, "មុនពេលកំណត់", "before", SOFT), (t, "រូបភាពពេញផ្ទៃ", "background-size: cover", GOLD_HI), (tc, "នៅចំកណ្តាល", "background-position: center", GOLD_HI),
                           (te, "សមស្របទៅនឹងផ្ទៃ Website", "fits the website", GREEN)], 52)
    finish(img)


# ================================================================ 7 repeat
def s22(img, lt, dur):
    n = "22"
    head(img, 6, come(lt, 0.0, 0.4))
    t0, t1, t2, td = at(n, "background-repeat", dur), at(n, "ដដែលៗ", dur), at(n, "តែម្តង", dur), at(n, "តម្លៃ Default", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, tiled("no-repeat")), (t1 - 0.2, tiled("repeat")), (t2 - 0.2, tiled("no-repeat")), (td + 0.4, tiled("repeat"))])
    frame(img, WIDE, GOLD, come(lt, td), 12, 6)
    notes(img, lt, *NOTE, [(t0, "ប្រូភើធី", "background-repeat", GOLD), (t1, "បង្ហាញដដែលៗ", "again and again", GOLD_HI), (t2, "បង្ហាញតែម្តង", "only once", GOLD_HI),
                           (td, "តម្លៃលំនាំដើម", "Default: repeat", GREEN)], 52)
    finish(img)


REP = [("repeat", "ទាំងផ្ដេក និងបញ្ឈរ", "ទីមួយ"), ("no-repeat", "មិនបង្ហាញដដែលៗ", "ទីពីរ"), ("repeat-x", "តាមទិសផ្ដេក", "ទីបី"), ("repeat-y", "តាមទិសបញ្ឈរ", "ទីបួន")]


def s23(img, lt, dur):
    n = "23"
    head(img, 6)
    ts = [at(n, r[2], dur) for r in REP]
    now = sum(lt >= t for t in ts) - 1
    for j, (s, kh, _) in enumerate(REP):
        x = 50 + j * 462
        k = max(0.3 * come(lt, 0.2 + j * 0.1), come(lt, ts[j]))
        box = (x, 270, x + 434, 690)
        pg = window(img, box, k, "index.html")
        w, h = room(pg)
        ts_, on = 86, clamp01((lt - ts[j]) / 1.4)
        im = Image.new("RGBA", (w, h), (244, 247, 255, 255))
        rx, ry = REPEATS[s]
        cells = [(a, b) for b in range(5 if ry else 1) for a in range(6 if rx else 1)]
        for a, b in cells:                                           # copies appear one after the other
            if (a + b) / 9 <= on or (a, b) == (0, 0):
                im.alpha_composite(tile(ts_), (a * ts_, b * ts_)) if a * ts_ < w and b * ts_ < h else None
        put(img, pg, im, k)
        frame(img, box, GOLD, 1.0 if j == now else 0.0, 8, 5)
        kk = come(lt, ts[j])
        write(img, (x + 217, 765), s, mono(52), GOLD_HI, k)
        txt(img, (x + 217, 850), kh, 42, WHITE, kk)
    finish(img)


REPT = [("background-image", STAR, True), ("background-repeat", val("no-repeat"), False)]


def s24(img, lt, dur):
    example(img, lt, dur, "24", 6, "body", REPT,
            [("background-image", 0, "p0", GOLD, "ដាក់រូបភាព", "background-image", ("u", "f", "u2")), ("background-repeat", 0, "p1", GOLD, "ប្រូភើធី", "background-repeat", ()),
             ("no-repeat", 0, "v0", GREEN, "បង្ហាញតែម្តង", "no-repeat = only once", ())], PLAIN, 56)


def s25(img, lt, dur):
    n = "25"
    head(img, 6)
    t, t2 = at(n, "រូបភាព Background", dur), at(n, "ហើយមិន", dur)
    for j, (s, kh, col) in enumerate((("no-repeat", "បង្ហាញតែម្តង", GREEN), ("repeat", "បង្ហាញដដែលៗ (Default)", SOFT))):
        x, k = 80 + j * 900, 1.0 if j == 0 else come(lt, t2)
        box = (x, 260, x + 860, 760)
        stage(img, box, k, lt, [(0, PLAIN), (t, tiled(s))] if j == 0 else [(0, tiled(s))])
        if j == 0:
            frame(img, box, GOLD, come(lt, t), 8, 5)
        pair(img, x + 430, 850, kh, f"background-repeat: {s};", 52, come(lt, t if j == 0 else t2), GOLD_HI if j == 0 else WHITE)
    finish(img)


# ================================================================ 8 attachment
def s26(img, lt, dur):
    n = "26"
    head(img, 7, come(lt, 0.0, 0.4))
    t0, tm, tf, ts = at(n, "background-attachment", dur), at(n, "ផ្លាស់ទី", dur), at(n, "នៅថេរ", dur), at(n, "Scroll", dur)
    scroller(img, WIDE, come(lt, 0.1), swing(lt, t0, 6.0), False)
    notes(img, lt, *NOTE, [(t0, "ប្រូភើធី", "background-attachment", GOLD), (tm, "ផ្លាស់ទី ឬនៅថេរ?", "move or stay?", GOLD_HI), (ts, "រំកិលទំព័រ", "Scroll the page", SKY)], 52)
    finish(img)


def s27(img, lt, dur):
    n = "27"
    head(img, 7)
    t1, t2 = at(n, "scroll គឺ", dur), at(n, "ចំណែក fixed", dur)
    a1, a2 = come(lt, at(n, "scroll", dur)), come(lt, at(n, "fixed", dur))
    for j, (s, kh, t, a) in enumerate((("scroll", "ផ្លាស់ទីតាមទំព័រ (Default)", t1, a1), ("fixed", "រូបភាពនៅទីតាំងថេរ", t2, a2))):
        x = 80 + j * 900
        box = (x, 260, x + 860, 760)
        on = come(lt, t) * (1 - (come(lt, t2, 0.3) if j == 0 else 0))
        scroller(img, box, max(0.35, a), swing(lt, t1, 5.0), j == 1)
        frame(img, box, GOLD, on, 8, 5)
        write(img, (x + 430, 840), s, mono(58), GOLD_HI, a)
        txt(img, (x + 430, 920), kh, 46, WHITE, come(lt, t))
    finish(img)


ATT = [("background-image", URL, True), ("background-attachment", val("fixed"), False)]


def s28(img, lt, dur):
    example(img, lt, dur, "28", 7, "body", ATT,
            [("background-image", 0, "p0", GOLD, "ដាក់រូបភាព", "background-image", ("u", "f", "u2")), ("background-attachment", 0, "p1", GOLD, "ប្រូភើធី", "background-attachment", ()),
             ("fixed", 0, "v0", GREEN, "រូបភាពនៅទីតាំងថេរ", "fixed = stays in place", ())], PLAIN, 54)


def s29(img, lt, dur):
    n = "29"
    head(img, 7)
    t, t1, t2 = at(n, "Scroll", dur), at(n, "Background Image", dur), at(n, "មាតិកា", dur)
    scroller(img, WIDE, 1, swing(lt, t, 5.0), True)
    frame(img, WIDE, GOLD, come(lt, t1) * (1 - come(lt, t2, 0.3)), 12, 6)
    notes(img, lt, *NOTE, [(t, "រំកិលទំព័រ", "Scroll the page", SKY), (t1, "ផ្ទៃខាងក្រោយនៅថេរ", "Fixed background", GOLD_HI), (t2, "មាតិកាផ្លាស់ទី", "Content moves", GREEN)], 52)
    finish(img)


# ================================================================ 30-31
SUM = [("Color Names", "ឈ្មោះពណ៌", "Color Names", "red"), ("HEX Colors", "កូដពណ៌ HEX", "ហិចសា", "#0000ff"), ("RGB Colors", "ពណ៌ RGB", "RGB", "rgb(0, 0, 255)"),
       ("Background Color", "ពណ៌ផ្ទៃខាងក្រោយ", "Background Color", "background-color"), ("Background Image", "រូបភាពផ្ទៃខាងក្រោយ", "Background Image", "background-image"),
       ("Background Size", "ទំហំរូបភាព", "Background Size", "background-size"), ("Background Position", "ទីតាំងរូបភាព", "Background Position", "background-position"),
       ("Background Repeat", "បង្ហាញដដែលៗ", "Background Repeat", "background-repeat"), ("Background Attachment", "ផ្លាស់ទី ឬនៅថេរ", "Background Attachment", "background-attachment")]


def s30(img, lt, dur):
    n = "30"
    heading(img, "សង្ខេបមេរៀន", "CSS Colors & Backgrounds", come(lt, 0.0, 0.4))
    ts = [at(n, s[2], dur) for s in SUM]
    now = sum(lt >= t for t in ts) - 1
    for j, (en, kh, _, c) in enumerate(SUM):
        x, y = 70 + (j % 3) * 600, 260 + (j // 3) * 240
        k, on = max(0.3 * come(lt, 0.3 + j * 0.06), come(lt, ts[j] - 0.1)), 1.0 if j == now else 0.0
        card(img, (x, y, x + 580, y + 215), k, GOLD if on else WHITE, glow=on)
        txt(img, (x + 290, y + 52), en, 44, WHITE, k)
        txt(img, (x + 290, y + 112), kh, 40, GOLD_HI, k)
        write(img, (x + 290, y + 170), c, mono(34), GREEN if j < 3 else SKY, k)
    finish(img)


def s31(img, lt, dur):
    n, W = "31", S.W
    t0, tt, tb, te = at(n, "ជួយឱ្យ", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        kn = come(lt, tb) * out
        txt(img, (W / 2, 120), "CSS Colors & Backgrounds", 76, WHITE, k * (1 - come(lt, tb - 0.3, 0.3)))
        txt(img, (W / 2, 80), "មេរៀនបន្ទាប់ · Next lesson", 46, SOFT, kn)
        txt(img, (W / 2, 160), "CSS Typography & Text Styling", 72, GOLD_HI, kn)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        stage(img, (700, 250, 1800, 840), k, lt, [(0, PLAIN), (0.8, BLUE_BG), (t0, COVER)])
        kt = come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out
        pair(img, 330, 915, "សូមអរគុណ!", "Thank you for watching", 54, kt, GOLD_HI)
        pair(img, 330, 915, "ជួបគ្នាមេរៀនបន្ទាប់!", "See you next time", 50, kn, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
