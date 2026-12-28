"""CSS Box Model (CSS lesson 06, Seksaa Tech): motion style 1 `clean`, same look as lesson 5 (helpers reused). 16:9 only.
One function per script line, s00..s22; SCENES maps the scene names to them. English terms stay English on screen.
Layer colours are the same in every scene: Content blue, Padding green, Border purple, Margin orange.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5)]
import css_scenes as C  # noqa: E402
import background_scenes as L4  # noqa: E402
import typography_scenes as L5  # noqa: E402
from background_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                               come, seg, ease_io, mono, text_w, txt, write, pair, heading, shape, card, ring,
                               code, union, window, finish, person, tag_pill, mix, notes, frame, end_card, put, room, css, val, mark)
from typography_scenes import track, face  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"02": 0.8, "05": 0.8, "08": 0.6, "09": 0.8, "10": 1.0, "13": 0.8, "16": 1.0, "18": 1.0, "19": 0.8, "21": 0.8, "22": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
A, B, NOTE = L4.A, L4.B, L4.NOTE                 # editor, browser, label
PURPLE, ORANGE, PINK = (150, 124, 255), (246, 170, 92), (255, 130, 170)
COL = {"Margin": ORANGE, "Border": PURPLE, "Padding": GREEN, "Content": SKY}
LAYERS = ("Margin", "Border", "Padding", "Content")
GRAY, LIGHTBLUE, BLUE = (128, 128, 128), (173, 216, 230), (0, 0, 255)     # the CSS colours of these names
PADC = (186, 236, 200)                           # padding shown on a web page
HEADS = ["Content", "Border", "Padding", "Margin", "Width & Height", "Box Sizing"]


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def head(img, i, k=1, more=""):
    txt(img, (S.W / 2, 145), f"{i + 1}. {HEADS[i]}" + (f": {more}" if more else ""), 80, WHITE, k)


# ---------------------------------------------------------------- the box model picture
def nested(img, box, k, bands, on=None, ks=None, size=44, names=LAYERS, labels=True):
    """Boxes inside each other, `box` = the outside of names[0]. bands = thickness of each layer but the last.
    on = {layer: 0..1 lit} (None = all lit), ks = {layer: 0..1 shown}. Returns {layer: its outer box}."""
    x0, y0, x1, y1 = box
    out = {}
    for name, b in zip(names, tuple(bands) + (0,)):
        out[name] = (x0, y0, x1, y1)
        x0, y0, x1, y1 = x0 + b, y0 + b, x1 - b, y1 - b
    lit = {n: 1.0 if on is None else float(on.get(n, 0)) for n in names}
    show = {n: float((ks or {}).get(n, 1)) for n in names}

    def draw(d):
        for n in names:                          # inner layers replace the outer colour, they do not mix with it
            if show[n] > 0:
                d.rounded_rectangle(out[n], 14, fill=COL[n] + (int((50 + 190 * lit[n]) * show[n]),),
                                    outline=mix(COL[n], WHITE, 0.6 * lit[n]) + (int(255 * show[n]),), width=3)
    shape(img, k, draw)
    if labels:
        for n, b in zip(names, tuple(bands) + (0,)):
            x, (_, t, _, bt) = (box[0] + box[2]) / 2, out[n]
            y = t + b / 2 if b else (t + bt) / 2
            txt(img, (x, y), n, size if b else int(size * 1.25), NAVY if lit[n] > 0.5 else WHITE, k * show[n])
    return out


def model(img, box, k, on=None, ks=None, size=44):
    h = box[3] - box[1]
    return nested(img, box, k, (h * 0.135, h * 0.115, h * 0.135), on, ks, size)


def lit(name, a):
    """Every layer lit at first, then only `name`, as a goes 0 -> 1."""
    return {n: 1.0 if n == name else 1.0 - 0.95 * a for n in LAYERS}


def dim(img, p, q, s, k, col=WHITE, size=44, side=1):
    """Measure line with two arrow heads. Horizontal: the label sits in the line; vertical: beside it (side 1 right, -1 left)."""
    if k <= 0:
        return
    (x0, y0), (x1, y1) = p, q
    f, a = mono(size), 17
    c = tuple(col) + (255,)
    if y0 == y1:
        g = text_w(s, f) / 2 + 16
        m = (x0 + x1) / 2

        def d_(d):
            for e, w, z in ((x0, m - g, 1), (x1, m + g, -1)):
                d.line((e, y0 - 20, e, y0 + 20), fill=c, width=4)
                if (w - e) * z > a:
                    d.line((e, y0, w, y0), fill=c, width=5)
                    d.polygon([(e + 3 * z, y0), (e + (a + 6) * z, y0 - 12), (e + (a + 6) * z, y0 + 12)], fill=c)
        shape(img, k, d_)
        write(img, (m, y0), s, f, col, k, rise=0)
    else:
        def d_(d):
            d.line((x0, y0, x0, y1), fill=c, width=5)
            for e, z in ((y0, 1), (y1, -1)):
                d.line((x0 - 20, e, x0 + 20, e), fill=c, width=4)
                d.polygon([(x0, e + 3 * z), (x0 - 12, e + (a + 6) * z), (x0 + 12, e + (a + 6) * z)], fill=c)
        shape(img, k, d_)
        write(img, (x0 + 30 * side, (y0 + y1) / 2), s, f, col, k, "lm" if side > 0 else "rm", rise=0)


def guide(img, pts, k, col=SOFT):
    """Thin help lines from the box to its measure line."""
    shape(img, 0.7 * k, lambda d: [d.line(p, fill=tuple(col) + (255,), width=2) for p in pts])


# ---------------------------------------------------------------- boxes on a web page
def bx(x, y, cw, ch, pad=(0, 0, 0, 0), bd=0.0, fill=LIGHTBLUE, padc=None, text="Hello World", ts=16.0, bdc=BLUE):
    """One element in CSS px: place of its border edge, content size, padding (top right bottom left), border."""
    r = lambda v: round(float(v), 2)
    return (r(x), r(y), r(cw), r(ch), tuple(r(p) for p in pad), r(bd), fill, padc or fill, text, r(ts), bdc)


def outer(b):
    return b[2] + b[4][1] + b[4][3] + 2 * b[5], b[3] + b[4][0] + b[4][2] + 2 * b[5]


@functools.lru_cache(maxsize=40)
def web_im(w, h, sc, boxes):
    q = 2
    im = Image.new("RGBA", (w * q, h * q), WHITE + (255,))
    d, z = ImageDraw.Draw(im), sc * q
    for b in boxes:
        x, y, cw, ch, (t, r, bt, l), bd, fill, padc, text, ts, bdc = b
        ow, oh = outer(b)

        def rect(x0, y0, x1, y1, col):
            if x1 > x0 and y1 > y0:
                d.rectangle((x0 * z, y0 * z, x1 * z - 1, y1 * z - 1), fill=tuple(col) + (255,))
        if bd > 0:
            rect(x, y, x + ow, y + oh, bdc)
        rect(x + bd, y + bd, x + ow - bd, y + oh - bd, padc)
        cx, cy = x + bd + l, y + bd + t
        if fill:
            rect(cx, cy, cx + cw, cy + ch, fill)
        if text:
            d.text(((cx + 2) * z, (cy + ts * 0.68) * z), text, font=face("sans", ts * z, 500), fill=INK + (255,), anchor="lm")
    return im.resize((w, h), Image.LANCZOS)


def web(img, box, k, sc, boxes):
    """Browser with the boxes; returns to_px(x, y): page position (CSS px) -> picture position."""
    pg = window(img, box, k, "index.html")
    if k > 0:
        put(img, pg, web_im(*room(pg), sc, tuple(boxes)), k)
    return lambda x, y: (int(pg[0]) + 3 + x * sc, int(pg[1]) + y * sc)


def typing(img, lt, dur, n, decls, cues, size=60, sel="div"):
    """Rule typed as the voice names it (parts that no cue names are there from the start).
    cues = [(phrase, nth, part, colour, big label, small label, extra parts)]."""
    ts = [at(n, p, dur, q) for p, q, *_ in cues]
    a = {}
    for (_, _, part, _, _, _, more), t in zip(cues, ts):
        for m in (part,) + more:
            a.setdefault(m, come(lt, t, 0.7))
    b = css(img, A, come(lt, 0.0, 0.4), sel, decls, a, size)
    for j, ((_, _, part, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        mark(img, b, part, col, come(lt, t + 0.35) * (1 - off))
    notes(img, lt, *NOTE, [(t, big, small, col) for (_, _, _, col, big, small, _), t in zip(cues, ts)], 52)
    return ts


def info(img, y, k, en, kh, col, h=150):
    """Card on the right of the box model: English term + Khmer line."""
    card(img, (1200, y, 1840, y + h), k, col)
    txt(img, (1240, y + h * 0.33), en, 50, col, k, "lm")
    txt(img, (1240, y + h * 0.72), kh, 40, WHITE, k, "lm")


LEFT = (80, 270, 1130, 810)                       # box model beside the cards


# ================================================================ 00
def s00(img, lt, dur):
    """All on screen from frame 0; then one layer after the other lights up."""
    t = at("00", "Box Model ជា", dur)
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៦ · Lesson 06", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Box Model", 92, WHITE)
    txt(img, (S.W / 2, 296), "ទំហំ និងចន្លោះរបស់ HTML Elements", 50, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    a, on = come(lt, t), None
    if a > 0:
        p = (lt - t) / 0.9
        on = {n: 1 - a * 0.85 * (1 - max(0.0, 1 - abs((p % 4) - 0.5 - i) * 1.4 if p < 8 else 1.0)) for i, n in enumerate(reversed(LAYERS))}
    model(img, (660, 380, 1780, 940), 1, on)
    finish(img)


# ================================================================ 1 Content
def s01(img, lt, dur):
    n = "01"
    head(img, 0, come(lt, 0.0, 0.4))
    t0, tt, ti, tm = (at(n, p, dur) for p in ("Content គឺ", "អត្ថបទ", "រូបភាព", "ឬមាតិការ"))
    model(img, LEFT, come(lt, 0.1), lit("Content", come(lt, t0)))
    for j, (en, kh, t) in enumerate((("Text", "អត្ថបទ", tt), ("Image", "រូបភាព", ti), ("Other content", "មាតិកាផ្សេងៗ", tm))):
        info(img, 270 + j * 195, max(0.25 * come(lt, 0.3), come(lt, t)), en, kh, SKY)
    notes(img, lt, *NOTE, [(t0, "ផ្នែកខាងក្នុងរបស់ Element", "the inside of an element", SKY)], 52)
    finish(img)


def s02(img, lt, dur):
    n, sc = "02", 1.6
    head(img, 0, 1)
    tb, tw, th, te = (at(n, p, dur) for p in ("ពណ៌ប្រផេះ", "វីត 200px", "ហៃ 200px", "ទទឹង"))
    g = come(lt, tb + 0.2)
    b = bx(8, 8, track(lt, [(0, 455), (tw + 0.3, 200)]), track(lt, [(0, 36), (th + 0.3, 200)]), fill=mix(WHITE, GRAY, g), ts=26)
    to = web(img, B, come(lt, 0.0, 0.4), sc, [b])
    dim(img, to(8, 232), to(208, 232), "200px", come(lt, te), INK, 38)
    dim(img, to(232, 8), to(232, 208), "200px", come(lt, te + 0.8), INK, 38)
    typing(img, lt, dur, n, [("background-color", val("gray"), False), ("width", val("200px", "v1"), False), ("height", val("200px", "v2"), False)],
           [("ឌី អៃ វី", 0, "sel", SKY, "Element", "<div>", ()), ("background-color", 0, "p0", GOLD, "Property", "background-color", ()),
            ("ពណ៌ប្រផេះ", 0, "v0", GREEN, "ពណ៌ប្រផេះ", "gray", ()), ("វីត 200px", 0, "v1", GREEN, "ទទឹង", "width: 200px;", ("p1",)),
            ("ហៃ 200px", 0, "v2", GREEN, "កម្ពស់", "height: 200px;", ("p2",))], 56)
    finish(img)


# ================================================================ 2 Border
def s03(img, lt, dur):
    n = "03"
    head(img, 1, come(lt, 0.0, 0.4))
    t0, tw, ts, tc = (at(n, p, dur) for p in ("Border គឺ", "កម្រាស់", "រូបរាង", "ពណ៌"))
    model(img, LEFT, come(lt, 0.1), lit("Border", come(lt, t0)))
    for j, (en, kh, t) in enumerate((("Width", "កម្រាស់", tw), ("Style", "រូបរាង", ts), ("Color", "ពណ៌", tc))):
        info(img, 270 + j * 195, max(0.25 * come(lt, 0.3), come(lt, t)), en, kh, PURPLE)
    notes(img, lt, *NOTE, [(t0, "ស៊ុមជុំវិញ Element", "the line around an element", PURPLE)], 52)
    finish(img)


BORDER = ("border", [("w", "2px", GREEN), ("s", " solid", GOLD_HI), ("c", " blue", SKY)], False)


def s04(img, lt, dur):
    n = "04"
    head(img, 1)
    t = at(n, "blue", dur)
    web(img, B, come(lt, 0.0, 0.4), 4, [bx(8, 8, 172 - 2 * track(lt, [(0, 0), (t + 0.3, 2)]), 24, bd=track(lt, [(0, 0), (t + 0.3, 2)]), fill=WHITE)])
    typing(img, lt, dur, n, [BORDER],
           [("border", 0, "p0", GOLD, "Property", "border", ()), ("2 ភី", 0, "w", GREEN, "តម្លៃទី 1", "2px", ()), ("សូរ លីត", 0, "s", GOLD_HI, "តម្លៃទី 2", "solid", ()),
            ("blue", 0, "c", SKY, "តម្លៃទី 3", "blue", ()), ("កម្រាស់ 2", 0, "w", GREEN, "កម្រាស់ 2 Pixel", "border width", ()),
            ("រូបរាង solid", 0, "s", GOLD_HI, "រូបរាង solid", "border style", ()), ("ពណ៌ខៀវ", 0, "c", SKY, "ពណ៌ខៀវ", "border color", ())], 60)
    finish(img)


def styled(d, box, st, col, w=10):
    """Rectangle with a CSS border style."""
    x0, y0, x1, y1 = box
    c = tuple(col) + (255,)
    if st == "solid":
        d.rectangle(box, outline=c, width=w)
    elif st == "double":
        d.rectangle(box, outline=c, width=4)
        d.rectangle((x0 + 11, y0 + 11, x1 - 11, y1 - 11), outline=c, width=4)
    else:
        u = w * (2 if st == "dashed" else 1)      # mark length; the gap is about as long
        for horiz, (a, b) in ((True, (x0, x1)), (False, (y0, y1))):
            m = max(1, round((b - a - u) / (u * 2)))
            for i in range(m + 1):
                p = a + (b - a - u) * i / m
                for e in ((y0, y1 - w) if horiz else (x0, x1 - w)):
                    r = (p, e, p + u, e + w) if horiz else (e, p, e + w, p + u)
                    d.rectangle(r, fill=c) if st == "dashed" else d.ellipse(r, fill=c)


def s05(img, lt, dur):
    n = "05"
    head(img, 1, 1, "Styles & Radius")
    st = ("solid", "dashed", "dotted", "double")
    ts = [at(n, s, dur) for s in st]
    tr, tc, tm = at(n, "border-radius", dur), at(n, "រាងកោង", dur), at(n, "ឬមូល", dur)
    for j, (s, col) in enumerate(zip(st, (SKY, GOLD, GREEN, PINK))):
        x, k = 90 + j * 445, max(0.3 * come(lt, 0.0, 0.4), come(lt, ts[j]))
        on = 1.0 if lt >= ts[j] and lt < (ts + [tr])[j + 1] else 0.0
        card(img, (x, 245, x + 405, 525), k, col, glow=on)
        shape(img, k, lambda d: styled(d, (x + 70, 285, x + 335, 425), s, col))
        write(img, (x + 202, 478), s, mono(46), WHITE, k)
    k, w = max(0.25 * come(lt, 0.2), come(lt, tr)), 300
    card(img, (90, 565, 1830, 935), k, GOLD if lt >= tr else WHITE)
    r = track(lt, [(0, 0), (tc, 45), (tm, w / 2)], 1.0)
    v = "0" if lt < tc else "30px" if lt < tm else "50%"
    kv = 1.0 if lt < tc else come(lt, tc if lt < tm else tm, 0.4)
    f, y = mono(68), 715
    write(img, (150, y), "border-radius:", f, GOLD, k, "lm")
    write(img, (150 + text_w("border-radius: ", f), y), v + ";", f, GREEN, k * kv, "lm")
    txt(img, (150, 825), "ជ្រុងកោង ឬមូល", 50, WHITE, k * come(lt, tc), "lm")
    shape(img, k, lambda d: d.rounded_rectangle((1370, 600, 1370 + w, 600 + w), r, fill=SKY + (70,), outline=SKY + (255,), width=10))
    finish(img)


# ================================================================ 3 Padding
def s06(img, lt, dur):
    n = "06"
    head(img, 2, come(lt, 0.0, 0.4))
    t0, tc, tg = at(n, "Padding គឺ", dur), at(n, "រវាង Content", dur), at(n, "វាជួយ", dur)
    b = model(img, LEFT, come(lt, 0.1), lit("Padding", come(lt, t0)))
    k = come(lt, tc)
    y = (b["Content"][1] + b["Content"][3]) / 2
    for x0, x1 in ((b["Padding"][0], b["Content"][0]), (b["Content"][2], b["Padding"][2])):
        shape(img, k, lambda d: (d.line((x0 + 8, y, x1 - 8, y), fill=NAVY + (255,), width=6), d.polygon([(x0 + 4, y), (x0 + 22, y - 13), (x0 + 22, y + 13)], fill=NAVY + (255,)),
                                 d.polygon([(x1 - 4, y), (x1 - 22, y - 13), (x1 - 22, y + 13)], fill=NAVY + (255,))))
    for j, (gap, kh, t) in enumerate(((0, "គ្មាន Padding", tc), (34, "មាន Padding", tg))):
        x, y0, kk = 1200, 270 + j * 280, max(0.25 * come(lt, 0.3), come(lt, t))
        card(img, (x, y0, 1840, y0 + 260), kk, GREEN if j else WHITE)
        w = text_w("Content", mono(54)) / 2
        shape(img, kk, lambda d: (d.rectangle((1520 - w - 14 - gap, y0 + 104 - 38 - gap, 1520 + w + 14 + gap, y0 + 104 + 38 + gap), fill=GREEN + (90 if gap else 0,), outline=PURPLE + (255,), width=8),
                                  d.rectangle((1520 - w - 5, y0 + 104 - 30, 1520 + w + 5, y0 + 104 + 30), fill=(24, 56, 100, 255))))
        write(img, (1520, y0 + 104), "Content", mono(54), WHITE, kk)
        txt(img, (1520, y0 + 218), kh, 42, GREEN if j else SOFT, kk)
    notes(img, lt, *NOTE, [(t0, "ចន្លោះខាងក្នុង", "space inside, between content and border", GREEN), (tg, "គម្លាតរវាងមាតិកា និងស៊ុម", "room around the content", GOLD_HI)], 52)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    head(img, 2)
    t = at(n, "20 ភិច សែល", dur)
    ts = [at(n, p, dur) for p in ("ខាងលើ", "ខាងស្ដាំ", "ខាងក្រោម", "ខាងឆ្វេង")]
    p = track(lt, [(0, 0), (t + 0.3, 20)], 0.9)
    to = web(img, B, come(lt, 0.0, 0.4), 4, [bx(8, 8, 168 - 2 * p, 24, (p,) * 4, 2, fill=WHITE, padc=PADC)])
    w, h, x, y = 172, 28 + 40, 8, 8
    f = mono(30)
    for (cx, cy), tt in zip(((x + w / 2, y + 12), (x + w - 12, y + h / 2), (x + w / 2, y + h - 12), (x + 12, y + h / 2)), ts):
        write(img, to(cx, cy), "20px", f, (10, 90, 50), come(lt, tt))
    typing(img, lt, dur, n, [BORDER, ("padding", val("20px", "v1"), False)],
           [("padding", 0, "p1", GOLD, "Property", "padding", ()), ("20 ភិច សែល", 0, "v1", GREEN, "ចន្លោះខាងក្នុង 20 Pixel", "padding: 20px;", ()),
            ("គ្រប់ទិស", 0, "v1", GREEN, "គ្រប់ទិសទាំងបួន", "top, right, bottom, left", ())], 60)
    finish(img)


SIDES = (("ខាងលើ", "Top"), ("ខាងស្ដាំ", "Right"), ("ខាងក្រោម", "Bottom"), ("ខាងឆ្វេង", "Left"))
VCOL = (GOLD, SKY, GREEN, PINK)
WHICH = {2: (0, 1, 0, 1), 3: (0, 1, 2, 1), 4: (0, 1, 2, 3)}       # which value each side takes


def sides(img, lt, dur, n, old, vals, tv, ts):
    """padding: a b c d; the values are typed at tv; each side opens (old -> new) and gets its label at ts (top right bottom left)."""
    head(img, 2, 1, "Shorthand")
    parts = [("padding:", WHITE)] + [(f" {v}px", VCOL[i]) for i, v in enumerate(vals)] + [(";", SOFT)]
    t0, f = come(lt, 0.0, 0.4), mono(84)
    bs = code(img, 960, 290, parts, 84, 0)
    for (s, col), b, k in zip(parts, bs, [t0] + [come(lt, t) for t in tv] + [come(lt, tv[-1] + 0.2)]):
        write(img, (b[0], 290), s, f, col, k * t0, "lm")
    which, sc, c = WHICH[len(vals)], 4.5, (610, 525, 1310, 695)
    p = [track(lt, [(0, o), (t, vals[w])], 0.8) * sc for o, t, w in zip(old, ts, which)]
    o = (c[0] - p[3], c[1] - p[0], c[2] + p[1], c[3] + p[2])
    ks = [come(lt, t) for t in ts]

    def draw(d):
        d.rectangle((o[0] - 8, o[1] - 8, o[2] + 8, o[3] + 8), fill=PURPLE + (255,))
        d.rectangle(o, fill=(30, 74, 92, 255))
        for k, w, r in zip(ks, which, ((o[0], o[1], o[2], c[1]), (c[2], o[1], o[2], o[3]), (o[0], c[3], o[2], o[3]), (o[0], o[1], c[0], o[3]))):
            if r[2] > r[0] and r[3] > r[1] and k > 0:
                d.rectangle(r, fill=mix((30, 74, 92), VCOL[w], 0.8 * k) + (255,))
        d.rectangle(c, fill=(24, 48, 84, 255))
    shape(img, t0, draw)
    txt(img, (960, 610), "Content", 60, WHITE, t0)
    for (kh, en), k, w, (x, y, an) in zip(SIDES, ks, which, ((960, o[1] - 48, "mm"), (o[2] + 34, 610, "lm"), (960, o[3] + 50, "mm"), (o[0] - 34, 610, "rm"))):
        if an == "mm":
            txt(img, (x, y), f"{kh} · {en} {vals[w]}px", 46, VCOL[w], k)
        else:
            txt(img, (x, y - 32), f"{kh} · {en}", 46, VCOL[w], k, an)
            write(img, (x, y + 34), f"{vals[w]}px", mono(50), VCOL[w], k, an)
    finish(img)


def s08(img, lt, dur):
    n = "08"
    t1, t2 = at(n, "20 ភិច សែល", dur, 1), at(n, "10 ភិច សែល", dur, 1)
    sides(img, lt, dur, n, (0,) * 4, (20, 10), [at(n, "20 ភិច សែល", dur), at(n, "10 ភិច សែល", dur)], (t1, t2, t1, t2))


def s09(img, lt, dur):
    n = "09"
    t1, t2, t3 = at(n, "20 ភិច សែល", dur, 1), at(n, "10 ភិច សែល", dur, 1), at(n, "5 ភិច សែល", dur, 1)
    sides(img, lt, dur, n, (20, 10, 20, 10), (20, 10, 5), [at(n, f"{v} ភិច សែល", dur) for v in (20, 10, 5)], (t1, t2, t3, t2))


def s10(img, lt, dur):
    n = "10"
    sides(img, lt, dur, n, (20, 10, 5, 10), (20, 10, 5, 30), [at(n, f"{v} ភិច សែល", dur) for v in (20, 10, 5, 30)], [at(n, kh, dur) for kh, _ in SIDES])


# ================================================================ 4 Margin
def s11(img, lt, dur):
    n = "11"
    head(img, 3, come(lt, 0.0, 0.4))
    t0, tg, te = at(n, "Margin គឺ", dur), at(n, "បង្កើតគម្លាត", dur), at(n, "ដើម្បី", dur)
    model(img, LEFT, come(lt, 0.1), lit("Margin", come(lt, t0)))
    k = come(lt, 0.3)
    g = track(lt, [(0, 0), (tg + 0.4, 70)], 0.9)
    card(img, (1200, 270, 1840, 810), k, WHITE)
    for j, y0 in enumerate((540 - g / 2 - 160, 540 + g / 2)):
        shape(img, k, lambda d: d.rectangle((1270, y0, 1770, y0 + 160), fill=SKY + (70,), outline=PURPLE + (255,), width=8))
        txt(img, (1520, y0 + 80), f"Element {j + 1}", 54, WHITE, k)
    if g > 40:
        txt(img, (1520, 540), "Margin", 44, ORANGE, come(lt, tg + 1.0))
    notes(img, lt, *NOTE, [(t0, "ចន្លោះខាងក្រៅ", "space outside the border", ORANGE), (tg, "គម្លាតរវាង Element", "space between elements", GOLD_HI), (te, "មិននៅជាប់គ្នា", "not touching", GREEN)], 52)
    finish(img)


def s12(img, lt, dur):
    """Two normal divs are stacked; the margins between them collapse, so the gap is 10px (not 20px)."""
    n, sc = "12", 4
    head(img, 3)
    t = at(n, "10 Pixel", dur)
    m = track(lt, [(0, 0), (t + 0.2, 10)], 0.9)
    y0 = max(8, m)
    a = bx(8 + m, y0, 172 - 2 * m, 30, text="Box 1", ts=20)
    b = bx(8 + m, y0 + 30 + m, 172 - 2 * m, 30, text="Box 2", ts=20)
    to = web(img, B, come(lt, 0.0, 0.4), sc, [a, b])
    write(img, to(94, 45), "10px", mono(32), (190, 100, 10), come(lt, t + 1.0))
    typing(img, lt, dur, n, [("background-color", val("lightblue"), False), ("margin", val("10px", "v1"), False)],
           [("ប្រអប់ពីរ", 0, "sel", SKY, "ប្រអប់ពីរ", "two <div> elements", ("{",)), ("margin", 0, "p1", GOLD, "Property", "margin", ()),
            ("10 Pixel", 0, "v1", GREEN, "ចន្លោះខាងក្រៅ 10 Pixel", "margin: 10px;", ())], 52)
    finish(img)


def s13(img, lt, dur):
    n = "13"
    heading(img, "Margin និង Padding ខុសគ្នា", "Margin vs Padding", come(lt, 0.0, 0.4))
    tm, tp = at(n, "Margin គឺ", dur), at(n, "ចំណែក Padding", dur)
    for j, (name, kh, en, t) in enumerate((("Margin", "ចន្លោះខាងក្រៅ", "outside the border", tm), ("Padding", "ចន្លោះខាងក្នុង", "inside the border", tp))):
        x, k = 80 + j * 900, come(lt, 0.1)
        on = 1.0 if lt >= t and (j or lt < tp) else 0.0
        card(img, (x, 255, x + 860, 960), k, COL[name] if lt >= t else WHITE, glow=on)
        a = come(lt, t)
        model(img, (x + 60, 300, x + 800, 740), k, {q: (a if q == name else 0.0) for q in LAYERS}, size=38)
        pair(img, x + 430, 825, f"{name} = {kh}", en, 54, a, COL[name])
    finish(img)


# ================================================================ 5 Width & Height
def s14(img, lt, dur):
    n = "14"
    head(img, 4, come(lt, 0.0, 0.4))
    tw, th, td, tp = (at(n, p, dur) for p in ("វីត ប្រើ", "ហៃ ប្រើ", "តាមលំនាំដើម", "ដោយមិនរាប់"))
    k, a = come(lt, 0.1), come(lt, tp)
    names, bands = ("Border", "Padding", "Content"), (48, 60)
    c = nested(img, (452, 332, 1468, 768), k, bands, {"Content": 1.0}, {"Border": a, "Padding": a}, 40, names)["Content"]
    kw, kh = come(lt, tw), come(lt, th)
    guide(img, [(c[0], 280, c[0], c[1]), (c[2], 280, c[2], c[1])], kw)
    guide(img, [(c[2], c[1], 1560, c[1]), (c[2], c[3], 1560, c[3])], kh)
    dim(img, (c[0], 270), (c[2], 270), "width", kw, GOLD, 50)
    dim(img, (1550, c[1]), (1550, c[3]), "height", kh, GOLD, 50)
    notes(img, lt, *NOTE, [(tw, "ទទឹង", "width", GOLD), (th, "កម្ពស់", "height", GOLD), (td, "កំណត់ទំហំ Content ប៉ុណ្ណោះ", "default: only the content", SKY),
                           (tp, "មិនរាប់ Padding និង Border", "padding and border are not counted", GOLD_HI)], 52)
    finish(img)


def s15(img, lt, dur):
    n, sc = "15", 1.6
    head(img, 4)
    tw, th, tr, tq = (at(n, p, dur) for p in ("100%", "150 Pixel", "ទទឹងស្មើ", "កម្ពស់ 150"))
    b = bx(8, 8, track(lt, [(0, 200), (tw + 0.2, 455)], 0.9), track(lt, [(0, 200), (th + 0.2, 150)], 0.9), fill=GRAY, ts=26)
    k = come(lt, 0.0, 0.4)
    to = web(img, B, k, sc, [b])
    dim(img, to(8, 185), to(463, 185), "100%", come(lt, tr), INK, 40)
    dim(img, to(350, 8), to(350, 158), "150px", come(lt, tq), WHITE, 36, -1)
    w2, h2 = lt >= tw, lt >= th
    c = css(img, A, k, "div", [("background-color", val("gray"), False), ("width", val("100%" if w2 else "200px", "v1"), False), ("height", val("150px" if h2 else "200px", "v2"), False)],
            {"v1": come(lt, tw, 0.4) if w2 else 1, "v2": come(lt, th, 0.4) if h2 else 1}, 56)
    mark(img, c, "v1", GREEN, come(lt, tw + 0.2) * (1 - come(lt, th - 0.1, 0.3)))
    mark(img, c, "v2", GREEN, come(lt, th + 0.2) * (1 - come(lt, tr - 0.1, 0.3)))
    notes(img, lt, *NOTE, [(tw, "ទទឹង", "width: 100%;", GREEN), (th, "កម្ពស់", "height: 150px;", GREEN), (tr, "ទទឹងពេញទំហំដែលមាន", "100% of the available width", GOLD_HI),
                           (tq, "កម្ពស់ 150 Pixel", "height: 150px;", GOLD_HI)], 52)
    finish(img)


def s16(img, lt, dur):
    n = "16"
    head(img, 4, 1, "Total Size")
    tp, tb, tt = at(n, "Padding", dur), at(n, "Border", dur), at(n, "ទំហំខាងក្រៅ", dur)
    k = come(lt, 0.0, 0.4)
    card(img, (80, 270, 960, 810), k, WHITE)
    f = mono(50)
    for j, (l, v, col, t) in enumerate((("width", "200px", SKY, 0.0), ("+ padding", "2 × 20px", GREEN, tp), ("+ border", "2 × 2px", PURPLE, tb), ("= total", "244px", GOLD_HI, tt))):
        kk, y = come(lt, t, 0.4) if t else k, 335 + j * 128 + (12 if j == 3 else 0)
        write(img, (130, y), l, f, col, kk, "lm")
        write(img, (910, y), v, f, WHITE if j < 3 else GOLD_HI, kk, "rm")
    shape(img, come(lt, tt), lambda d: d.line((130, 668, 910, 668), fill=SOFT + (255,), width=4))
    p, b = track(lt, [(0, 0), (tp + 0.2, 20)], 0.8), track(lt, [(0, 0), (tb + 0.2, 2)], 0.6)
    sc, cx, cy = 2.4, 1420, 565
    w, h = 100 * sc, 62 * sc

    def draw(d):
        for e, col in ((p + b, BLUE if b else PADC), (p, PADC), (0, SKY)):
            if e or col == SKY:
                e *= sc
                d.rectangle((cx - w - e, cy - h - e, cx + w + e, cy + h + e), fill=tuple(col) + (255,))
    shape(img, k, draw)
    txt(img, (cx, cy), "Content", 60, NAVY, k)
    if p >= 19:
        txt(img, (cx, cy + h + 25), "Padding", 34, (10, 90, 50), come(lt, tp + 0.9))
    e = (p + b) * sc
    dim(img, (cx - w - e, 315), (cx + w + e, 315), f"{round(200 + 2 * p + 2 * b)}px", k, GOLD_HI, 50)
    guide(img, [(cx - w - e, 335, cx - w - e, cy - h - e), (cx + w + e, 335, cx + w + e, cy - h - e)], k)
    notes(img, lt, *NOTE, [(tp, "បន្ថែម Padding និង Border", "add padding and border", GREEN), (tt, "ទំហំខាងក្រៅកើនឡើង", "200px becomes 244px", GOLD_HI)], 52)
    finish(img)


# ================================================================ 6 box-sizing
def s17(img, lt, dur):
    n = "17"
    head(img, 5, come(lt, 0.0, 0.4))
    t0, tc, tw = at(n, "box-sizing", dur), at(n, "កំណត់របៀប", dur), at(n, "វីត", dur)
    names, bands = ("Border", "Padding", "Content"), (46, 56)
    for j, (v, what) in enumerate((("content-box", "width = Content"), ("border-box", "width = Content + Padding + Border"))):
        x, k = 80 + j * 900, come(lt, 0.2)
        card(img, (x, 255, x + 860, 810), k, GOLD if j else SKY, glow=0.6 * come(lt, tc))
        write(img, (x + 430, 315), v, mono(56), GOLD_HI if j else SKY, k)
        a = come(lt, tw)
        o = nested(img, (x + 90, 450, x + 770, 720), k, bands, {q: 1.0 if j or q == "Content" else 1 - 0.95 * a for q in names}, None, 32, names)
        e = o["Border" if j else "Content"]
        guide(img, [(e[0], 410, e[0], e[1]), (e[2], 410, e[2], e[1])], a)
        dim(img, (e[0], 400), (e[2], 400), "width", a, WHITE, 42)
        txt(img, (x + 430, 766), what, 40, WHITE, a)
    notes(img, lt, *NOTE, [(t0, "Property", "box-sizing", GOLD), (tc, "កំណត់របៀបគណនាទំហំ", "how width and height are counted", GOLD_HI)], 52)
    finish(img)


def s18(img, lt, dur):
    n, sc = "18", 2
    head(img, 5)
    tp, tb = at(n, "បន្ថែម Padding", dur), at(n, "Border នោះទេ", dur)
    p, b = track(lt, [(0, 0), (tp + 0.4, 20)], 0.8), track(lt, [(0, 0), (tb + 0.3, 2)], 0.5)
    e = p + b
    to = web(img, B, come(lt, 0.0, 0.4), sc, [bx(8, 8, 200 - 2 * e, 120 - 2 * e, (p,) * 4, b, padc=PADC, text="Content", ts=26)])
    dim(img, to(8, 155), to(208, 155), "200px", come(lt, 0.3), INK, 42)
    typing(img, lt, dur, n, [("width", val("200px", "vw"), False), ("height", val("120px", "vh"), False), ("box-sizing", val("border-box", "v1"), False), ("padding", val("20px", "v2"), False),
                             ("border", [("v3", "2px solid blue", GREEN)], False)],
           [("box-sizing", 0, "p2", GOLD, "Property", "box-sizing", ()), ("border-box", 0, "v1", GREEN, "តម្លៃ", "border-box", ()),
            ("រួមបញ្ចូល", 0, "v1", GREEN, "រួមបញ្ចូលទាំងអស់", "Content + Padding + Border", ()), ("បន្ថែម Padding", 0, "v2", GREEN, "បន្ថែម Padding", "padding: 20px;", ("p3",)),
            ("Border នោះទេ", 0, "v3", GREEN, "ទំហំខាងក្រៅនៅដដែល", "still 200px", ("p4",))], 46)
    finish(img)


PARTS = ((20, 18, 734, 70, "nav"), (20, 88, 480, 150, "h1"), (20, 168, 560, 212, "p"), (20, 230, 220, 284, "button"),
         (20, 306, 246, 440, "div"), (264, 306, 490, 440, "div"), (508, 306, 734, 440, "div"))


def s19(img, lt, dur):
    n = "19"
    head(img, 5, 1, "All Elements")
    tb, tu, te = at(n, "box-sizing", dur), at(n, "Universal", dur), at(n, "Element ទាំងអស់", dur)
    k, a, u = come(lt, 0.0, 0.4), come(lt, tb, 0.7), 1
    lines = [[("*", SKY, 1), (",", SOFT, u)], [("*::before", SKY, u), (",", SOFT, u)], [("*::after", SKY, u), (" {", SOFT, 1)],
             [("  box-sizing", GOLD, a), (":", SOFT, a), (" border-box", GREEN, a), (";", SOFT, a)], [("}", SOFT, 1)]]
    b = L4.L3.ed(img, A, k, "style.css", lines, 56)
    ring(img, union(b[3]), GOLD, come(lt, tb + 0.4) * (1 - come(lt, tu - 0.1, 0.3)), 7, 4)
    ring(img, union(b[0] + b[1] + b[2][:1]), SKY, come(lt, tu + 0.4), 7, 4)
    pg = window(img, B, k, "index.html")
    for i, (x0, y0, x1, y1, s) in enumerate(PARTS):
        r, on = (pg[0] + 3 + x0, pg[1] + y0, pg[0] + 3 + x1, pg[1] + y1), come(lt, te + i * 0.15)
        shape(img, k, lambda d: d.rounded_rectangle(r, 10, fill=mix((226, 231, 241), (255, 226, 160), on) + (255,), outline=mix((176, 186, 206), (226, 140, 20), on) + (255,), width=3 + int(3 * on)))
        write(img, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), s, mono(32), INK, k)
    notes(img, lt, *NOTE, [(tb, "Developer ប្រើញឹកញាប់", "box-sizing: border-box;", GOLD_HI), (tu, "Universal Selector", "*  =  all elements", SKY), (te, "Element ទាំងអស់គណនាដូចគ្នា", "the same for all elements", GREEN)], 52)
    finish(img)


# ================================================================ 20-22
def s20(img, lt, dur):
    n = "20"
    heading(img, "Box Model ទាំងមូល", "from inside to outside", come(lt, 0.0, 0.4))
    order = ("Content", "Padding", "Border", "Margin")
    ts = [at(n, "Content,", dur), at(n, "Padding,", dur), at(n, "Border", dur), at(n, "Margin", dur)]
    k = come(lt, 0.1)
    model(img, (360, 260, 1560, 850), k, {q: come(lt, t) for q, t in zip(order, ts)}, None, 48)
    for j, (q, t) in enumerate(zip(order, ts)):
        x = 510 + j * 300
        tag_pill(img, x, 945, f"{j + 1}. {q}", 42, COL[q], max(0.25 * k, come(lt, t)))
    finish(img)


SUM = [("Content", "មាតិកាខាងក្នុង", "Content"), ("Padding", "ចន្លោះខាងក្នុង", "Padding"), ("Border", "ស៊ុមជុំវិញ", "Border"), ("Margin", "ចន្លោះខាងក្រៅ", "Margin"),
       ("width / height", "ទទឹង និងកម្ពស់", "វីត"), ("box-sizing", "របៀបគណនាទំហំ", "box-sizing")]


def mini(img, j, cx, cy, k):
    """Small picture of each idea."""
    if j < 4:
        nested(img, (cx - 150, cy - 78, cx + 150, cy + 78), k, (20, 16, 20), {SUM[j][0]: 1.0}, labels=False)
        return
    box = (cx - 120, cy - 60, cx + 90, cy + 40)
    if j == 4:
        shape(img, k, lambda d: d.rectangle(box, fill=SKY + (230,)))
        dim(img, (box[2] + 32, box[1]), (box[2] + 32, box[3]), "", k, GOLD)
    else:
        nested(img, box, k, (12, 18), None, names=("Border", "Padding", "Content"), labels=False)
    y = box[3] + 32
    shape(img, k, lambda d: (d.line((box[0], y, box[2], y), fill=GOLD + (255,), width=5), d.line((box[0], y - 16, box[0], y + 16), fill=GOLD + (255,), width=4),
                             d.line((box[2], y - 16, box[2], y + 16), fill=GOLD + (255,), width=4)))


def s21(img, lt, dur):
    n = "21"
    heading(img, "សង្ខេបមេរៀន", "CSS Box Model", come(lt, 0.0, 0.4))
    ts = [at(n, s[2], dur) for s in SUM]
    now = sum(lt >= t for t in ts) - 1
    for j, (en, kh, _) in enumerate(SUM):
        x, y = 120 + (j % 3) * 570, 250 + (j // 3) * 380
        k, on = max(0.3 * come(lt, 0.2 + j * 0.06), come(lt, ts[j] - 0.1)), 1.0 if j == now else 0.0
        card(img, (x, y, x + 540, y + 360), k, GOLD if on else WHITE, glow=on)
        mini(img, j, x + 270, y + 110, k)
        write(img, (x + 270, y + 240), en, mono(48), GOLD_HI, k)
        txt(img, (x + 270, y + 308), kh, 44, WHITE, k)
    finish(img)


def s22(img, lt, dur):
    n, W = "22", S.W
    t0, tt, tb, te = at(n, "គ្រប់គ្រង", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        txt(img, (W / 2, 130), "CSS Box Model", 84, WHITE, k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        C.site(img, (700, 240, 1800, 900), k, ("btc", C.FULL), seg(lt, t0, t0 + 1.4))
        pair(img, 330, 940, "សូមអរគុណ!", "Thank you", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "ជួបគ្នាមេរៀនបន្ទាប់!", "See you in the next lesson", 50, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
