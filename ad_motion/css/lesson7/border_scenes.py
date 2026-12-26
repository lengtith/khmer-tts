"""CSS Borders and Shadows (CSS lesson 07, Seksaa Tech): motion style 1 `clean`, same look as lesson 6 (helpers reused). 16:9 only.
One function per script line, s00..s20; SCENES maps the scene names to them. English terms stay English on screen.
Web pages are drawn in CSS px x a scale; shadows follow the CSS rule (blur radius B = Gaussian with sigma B / 2).
"""
import functools, json, math, pathlib, sys
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6)]
import css_scenes as C  # noqa: E402
import background_scenes as L4  # noqa: E402
from background_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                               come, seg, mono, text_w, txt, write, pair, heading, shape, card,
                               code, window, finish, person, tag_pill, mix, notes, frame, end_card, put, room, css, mark)
from typography_scenes import track, face  # noqa: E402
from box_scenes import styled, info  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {"03": 0.8, "04": 0.6, "06": 0.8, "07": 0.8, "08": 0.8, "09": 0.8, "11": 1.0, "13": 0.6, "14": 0.6, "16": 0.8, "18": 1.0, "19": 0.8, "20": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
A, B, NOTE = L4.A, L4.B, L4.NOTE                 # editor, browser, label
PINK = (255, 130, 170)
RED, BLUE, GRAY, LIGHTBLUE = (255, 0, 0), (0, 0, 255), (128, 128, 128), (173, 216, 230)     # the CSS colours of these names
PAGE = (246, 248, 253)
HEADS = ["Border", "Border Radius", "Box Shadow", "Text Shadow"]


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


# ---------------------------------------------------------------- elements on a web page (CSS px)
class E(NamedTuple):
    x: float
    y: float
    w: float
    h: float
    fill: tuple = LIGHTBLUE
    rad: tuple = (0, 0, 0, 0)                    # top-left, top-right, bottom-right, bottom-left
    bd: float = 0
    bdc: tuple = RED
    st: str = "solid"
    sh: tuple = None                             # (x, y, blur, (r, g, b, a 0..1))
    text: str = ""
    ts: float = 16
    tc: tuple = INK
    tsh: tuple = None                            # text shadow, same form as sh
    wt: int = 600


def rr(size, box, rad):
    """Mask of a box with its own radius at each corner."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = box
    if x1 <= x0 or y1 <= y0:
        return m
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=255)
    for r, cx, cy, sx, sy in ((rad[0], x0, y0, 1, 1), (rad[1], x1, y0, -1, 1), (rad[2], x1, y1, -1, -1), (rad[3], x0, y1, 1, -1)):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        if r >= 1:
            ox, oy = cx + sx * r, cy + sy * r
            d.rectangle((min(cx, ox), min(cy, oy), max(cx, ox), max(cy, oy)), fill=0)
            q = Image.new("L", size, 0)
            ImageDraw.Draw(q).ellipse((ox - r, oy - r, ox + r - 1, oy + r - 1), fill=255)
            c = tuple(int(v) for v in (min(cx, ox), min(cy, oy), max(cx, ox) + 1, max(cy, oy) + 1))
            m.paste(255, c[:2], q.crop(c))
    return m


def shade(im, mask, sh, z):
    """Shadow of a mask: moved by x, y and blurred with sigma = blur / 2."""
    dx, dy, bl, col = sh
    m = Image.new("L", im.size, 0)
    m.paste(mask, (round(dx * z), round(dy * z)))
    if bl > 0:
        m = m.filter(ImageFilter.GaussianBlur(bl * z / 2))
    a = col[3]
    im.paste(Image.new("RGBA", im.size, tuple(col[:3]) + (255,)), (0, 0), m.point(lambda v: int(v * a)))


@functools.lru_cache(maxsize=40)
def page(w, h, sc, els, bg=WHITE):
    q = 2
    im = Image.new("RGBA", (w * q, h * q), tuple(bg) + (255,))
    z = sc * q
    for e in els:
        mg = 40 + int(z * max([0] + [abs(s[0]) + abs(s[1]) + 1.6 * s[2] for s in (e.sh, e.tsh) if s]))
        ox, oy = int(e.x * z) - mg, int(e.y * z) - mg                  # only the part of the page around the element
        size = (int(e.w * z) + 2 * mg, int(e.h * z) + 2 * mg)
        p = Image.new("RGBA", size, tuple(bg) + (255,))
        p.paste(im, (-ox, -oy))
        b = (e.x * z - ox, e.y * z - oy, (e.x + e.w) * z - ox, (e.y + e.h) * z - oy)
        if e.fill:
            m = rr(size, b, [r * z for r in e.rad])
            if e.sh and e.sh[3][3] > 0:
                shade(p, m, e.sh, z)
            if e.bd > 0 and e.st == "solid":
                p.paste(tuple(e.bdc) + (255,), (0, 0), m)
                i = e.bd * z
                m = rr(size, (b[0] + i, b[1] + i, b[2] - i, b[3] - i), [max(0, r * z - i) for r in e.rad])
            p.paste(tuple(e.fill) + (255,), (0, 0), m)
            if e.bd > 0 and e.st != "solid":
                styled(ImageDraw.Draw(p), b, e.st, e.bdc, max(2, int(e.bd * z)))
        if e.text:
            t = Image.new("L", size, 0)
            ImageDraw.Draw(t).text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), e.text, font=face("sans", e.ts * z, e.wt), fill=255, anchor="mm")
            if e.tsh and e.tsh[3][3] > 0:
                shade(p, t, e.tsh, z)
            p.paste(tuple(e.tc) + (255,), (0, 0), t)
        im.paste(p, (ox, oy))
    return im.resize((w, h), Image.LANCZOS)


def web(img, box, k, sc, els, bg=WHITE, url="index.html"):
    """Browser with elements; returns to_px(x, y): page position (CSS px) -> picture position."""
    pg = window(img, box, k, url)
    if k > 0:
        put(img, pg, page(*room(pg), sc, tuple(els), bg), k)
    return lambda x, y: (int(pg[0]) + 3 + x * sc, int(pg[1]) + y * sc)


def tile(img, box, k, sc, els, bg=PAGE):
    """Light panel without a browser bar."""
    if k <= 0:
        return
    x0, y0, x1, y1 = (int(v) for v in box)
    im = page(x1 - x0, y1 - y0, sc, tuple(els), bg).copy()
    im.putalpha(rr(im.size, (0, 0) + im.size, (24,) * 4))
    L4.paste_alpha(img, im, (x0, y0), min(1.0, k))


def typing(img, lt, dur, n, decls, cues, size=60, sel="div"):
    """Rule typed as the voice names it. cues = [(phrase, nth, part, colour, big label, small label)]."""
    ts = [at(n, p, dur, q) for p, q, *_ in cues]
    a = {}
    for (_, _, part, *_), t in zip(cues, ts):
        a.setdefault(part, come(lt, t, 0.7))
    b = css(img, A, come(lt, 0.0, 0.4), sel, decls, a, size)
    for j, ((_, _, part, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        mark(img, b, part, col, come(lt, t + 0.35) * (1 - off))
    notes(img, lt, *NOTE, [(t, big, small, col) for (_, _, _, col, big, small), t in zip(cues, ts)], 52)
    return ts


def gray(a=1.0, c=GRAY):
    return tuple(c) + (round(float(a), 2),)


# ---------------------------------------------------------------- small pictures of the four properties
def mini(img, j, box, k, p=1.0):
    """Light panel showing property j; p 0..1 = without -> with it."""
    w, h = (box[2] - box[0]) / 3, (box[3] - box[1]) / 3
    x, y, ew, eh = w * 0.24, h * 0.24, w * 0.52, h * 0.52
    p = round(float(p), 2)
    e = [E(x, y, ew, eh, WHITE, bd=3 * p, bdc=RED),
         E(x, y, ew, eh, SKY, rad=(16 * p,) * 4),
         E(x, y, ew, eh, WHITE, rad=(4,) * 4, sh=(4, 5, 10, gray(p))),
         E(x, y, ew, eh, None, text="Text", ts=min(30, eh * 0.9), wt=700, tsh=(3, 3, 6, gray(p, BLUE)))][j]
    tile(img, box, k, 3, [e])


def ui_cards(sc_w, y, h, on=(1, 1, 1)):
    """Three web cards in a row: picture, title lines and a button."""
    out, w = [], (sc_w - 80) / 3
    for j, col in enumerate(((255, 176, 120), (120, 190, 255), (150, 220, 170))):
        x, p = 20 + j * (w + 20), round(float(on[j]), 2)
        out += [E(x, y, w, h, WHITE, rad=(14 * p,) * 4, bd=1.5 * p, bdc=(190, 202, 224), sh=(0, 5, 14, (40, 60, 110, round(0.35 * p, 2)))),
                E(x + 10, y + 10, w - 20, h * 0.4, col, rad=(9 * p,) * 4),
                E(x + 10, y + h * 0.55, w * 0.62, 6, (70, 84, 116), rad=(3 * p,) * 4),
                E(x + 10, y + h * 0.65, w * 0.78, 4, (182, 192, 212), rad=(2 * p,) * 4),
                E(x + 10, y + h * 0.78, w * 0.48, h * 0.14, GOLD, rad=(h * 0.07 * p,) * 4, text="Button", ts=h * 0.075, tc=NAVY)]
    return out


# ================================================================ intro
def s00(img, lt, dur):
    """All on screen from frame 0; then the three effects are named one by one."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៧ · Lesson 07", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "Borders and Shadows", 92, WHITE)
    txt(img, (S.W / 2, 296), "ស៊ុម និងស្រមោលក្នុង CSS", 50, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    box = (660, 375, 1800, 880)
    to = web(img, box, 1, 3, ui_cards(378, 18, 112), PAGE)
    ts = [at(n, p, dur) for p in ("ស៊ុមស្អាត", "ជ្រុងមូល", "មានស្រមោល")]
    end = at(n, "តើគេប្រើ", dur)
    w = (378 - 80) / 3
    for j, (s, col) in enumerate((("Border", GOLD), ("Rounded corners", SKY), ("Shadow", GREEN))):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j < 2 else come(lt, end, 0.4)
        x0, y0 = to(20 + j * (w + 20), 18)
        x1, y1 = to(20 + j * (w + 20) + w, 130)
        frame(img, (x0, y0, x1, y1), (226, 130, 10) if j == 0 else (30, 110, 230) if j == 1 else (10, 150, 80), come(lt, ts[j]) * (1 - off), 9, 6)
        tag_pill(img, (x0 + x1) / 2, 955, s, 38, col, come(lt, ts[j]))
    finish(img)


NAMES = [("Border", "ស៊ុម"), ("Border Radius", "ជ្រុងមូល"), ("Box Shadow", "ស្រមោលប្រអប់"), ("Text Shadow", "ស្រមោលអក្សរ")]


def s01(img, lt, dur):
    n = "01"
    heading(img, "CSS Properties សំខាន់ៗ ៤", "4 important properties", come(lt, 0.0, 0.4))
    ts = [at(n, p, dur) for p in ("Border,", "Border Radius,", "Box Shadow", "Text Shadow")]
    te = at(n, "ដែលជួយ", dur)
    for j, ((en, kh), t) in enumerate(zip(NAMES, ts)):
        x, on = 80 + j * 445, 1.0 if t <= lt < (ts + [te])[j + 1] else 0.0
        k = max(0.5 * come(lt, 0.1 + j * 0.08), come(lt, t))
        card(img, (x, 270, x + 425, 800), k, GOLD if on else WHITE, glow=on)
        mini(img, j, (x + 30, 300, x + 395, 560), k, come(lt, t + 0.3, 0.9))
        txt(img, (x + 212, 640), en, 50, GOLD_HI, k)
        txt(img, (x + 212, 725), kh, 46, WHITE, k)
    notes(img, lt, *NOTE, [(te, "រចនា UI ឱ្យស្អាត និងទាក់ទាញ", "for a beautiful User Interface", SKY)], 52)
    finish(img)


# ================================================================ 1 Border
def s02(img, lt, dur):
    n = "02"
    head(img, 0, come(lt, 0.0, 0.4))
    t0, ta, tw, ts, tc = (at(n, p, dur) for p in ("Border គឺ", "ជុំវិញ", "កម្រាស់", "ប្រភេទ", "ពណ៌"))
    box, k = (80, 270, 1130, 810), come(lt, 0.1)
    bd = track(lt, [(0, 0), (tw, 5)], 0.6)
    bdc = mix((226, 140, 20), RED, come(lt, tc))
    st = "dashed" if ts <= lt < tc else "solid"
    e = E(70, 32, 210, 96, LIGHTBLUE, bd=bd, bdc=tuple(int(v) for v in bdc), st=st, text="HTML Element", ts=20)
    to = web(img, box, k, 3, [e])
    (x0, y0), (x1, y1) = to(70, 32), to(280, 128)
    edges = ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0))
    for j, (ax, ay, bx, by) in enumerate(edges):                       # the line goes around the element
        p = seg(lt, t0 + 0.2 + j * 0.45, t0 + 0.65 + j * 0.45)
        if p > 0 and bd < 4.9:
            shape(img, 1, lambda d: d.line((ax, ay, ax + (bx - ax) * p, ay + (by - ay) * p), fill=(226, 140, 20, 255), width=8))
    for j, (en, kh, t) in enumerate((("Width", "កម្រាស់", tw), ("Style", "ប្រភេទបន្ទាត់", ts), ("Color", "ពណ៌", tc))):
        info(img, 270 + j * 195, max(0.25 * come(lt, 0.3), come(lt, t)), en, kh, (GREEN, GOLD_HI, SKY)[j])
    notes(img, lt, *NOTE, [(t0, "បន្ទាត់ ឬស៊ុម", "a line around the element", GOLD_HI), (ta, "នៅជុំវិញ HTML Element", "on all four sides", SKY), (tw, "កំណត់តាមតម្រូវការ", "set each one as you need", GREEN)], 52)
    finish(img)


BORDER = ("border", [("w", "2px", GREEN), ("s", " solid", GOLD_HI), ("c", " red", PINK)], False)
BW, BH = 188, 115                                 # CSS px of the small browser page at scale 4


def s03(img, lt, dur):
    n = "03"
    head(img, 0)
    t = at(n, "red", dur)
    bd = track(lt, [(0, 0), (t + 0.3, 2)], 0.8)
    web(img, B, come(lt, 0.0, 0.4), 4, [E(29, 28, 130, 58, WHITE if bd else (238, 242, 250), bd=bd, text="Hello World", ts=16)])
    typing(img, lt, dur, n, [BORDER],
           [("ឌី អៃ វី", 0, "sel", SKY, "Element", "<div>"), ("border ហើយ", 0, "p0", GOLD, "Property", "border"),
            ("2 Pixel", 0, "w", GREEN, "តម្លៃទី 1", "2px"), ("សូរ លីត", 0, "s", GOLD_HI, "តម្លៃទី 2", "solid"), ("red", 0, "c", PINK, "តម្លៃទី 3", "red"),
            ("2 Pixel", 1, "w", GREEN, "កម្រាស់របស់ស៊ុម", "2px = border width"), ("សូរ លីត", 1, "s", GOLD_HI, "បន្ទាត់ជាប់គ្នា", "solid = border style"),
            ("red", 1, "c", PINK, "ពណ៌ក្រហម", "red = border color")], 60)
    finish(img)


def s04(img, lt, dur):
    n = "04"
    head(img, 0, 1, "Styles")
    st = (("solid", "បន្ទាត់ជាប់គ្នា", "សូរ លីត"), ("dotted", "ចំណុចៗ", "dotted"), ("dashed", "ដាច់ៗ", "dashed"), ("double", "ពីរជាន់", "double"))
    ts = [at(n, s[2], dur) for s in st]
    te = at(n, "យើងអាចជ្រើស", dur)
    for j, ((s, kh, _), col) in enumerate(zip(st, (SKY, GOLD, GREEN, PINK))):
        x, k = 80 + j * 445, max(0.3 * come(lt, 0.0, 0.4), come(lt, ts[j]))
        on = 1.0 if ts[j] <= lt < (ts + [te])[j + 1] else 0.0
        card(img, (x, 260, x + 425, 800), k, col, glow=on)
        shape(img, k, lambda d: styled(d, (x + 55, 315, x + 370, 535), s, col, 12))
        write(img, (x + 212, 630), s, mono(56), WHITE, k)
        txt(img, (x + 212, 720), kh, 46, col, k)
    notes(img, lt, *NOTE, [(te, "ជ្រើសរើសតាមការរចនា", "choose the one that fits your design", GOLD_HI)], 52)
    finish(img)


# ================================================================ 2 Border Radius
def s05(img, lt, dur):
    n = "05"
    head(img, 1, come(lt, 0.0, 0.4))
    tr, tb, tu, tc = (at(n, p, dur) for p in ("រាងមូល", "ប្រអប់", "Button", "Card"))
    r = track(lt, [(0, 0), (tr, 26)], 1.0)
    rb, rc = track(lt, [(0, 0), (tu, 17)], 0.8), track(lt, [(0, 0), (tc, 16)], 0.8)
    els = [E(40, 28, 116, 100, SKY, rad=(r,) * 4, text="Box", ts=20, tc=NAVY),
           E(206, 61, 124, 34, GOLD, rad=(rb,) * 4, text="Button", ts=16, tc=NAVY),
           E(380, 20, 116, 116, WHITE, rad=(rc,) * 4, bd=1.5, bdc=(170, 184, 210)),
           E(388, 28, 100, 52, (150, 220, 170), rad=(rc * 0.6,) * 4),
           E(388, 92, 66, 7, (70, 84, 116), rad=(rc * 0.2,) * 4), E(388, 108, 88, 5, (182, 192, 212), rad=(rc * 0.15,) * 4)]
    to = web(img, (155, 255, 1765, 810), come(lt, 0.1), 3, els)
    for (x0, y0, x1, y1), t, u in (((40, 28, 156, 128), tb, tu), ((206, 61, 330, 95), tu, tc), ((380, 20, 496, 136), tc, 999)):
        frame(img, to(x0, y0) + to(x1, y1), (226, 130, 10), come(lt, t) * (1 - come(lt, u - 0.1, 0.3)), 12, 5)
    notes(img, lt, *NOTE, [(at(n, "Border Radius", dur), "ជ្រុងរបស់ Element", "border-radius", GOLD_HI), (tr, "ជ្រុងមូល ឬកោង", "rounded corners", SKY),
                           (tb, "មើលទៅទន់ និងស្អាត", "softer and nicer", GREEN)], 52)
    finish(img)


def arc(img, box, j, r, col, k, ext=60, w=11):
    """Coloured line along corner j (top-left, top-right, bottom-right, bottom-left) of a box with radius r."""
    x0, y0, x1, y1 = box
    cx, cy, sx, sy, a = ((x0, y0, 1, 1, 180), (x1, y0, -1, 1, 270), (x1, y1, -1, -1, 0), (x0, y1, 1, -1, 90))[j]
    ox, oy, c = cx + sx * r, cy + sy * r, tuple(int(v) for v in col) + (255,)

    def d_(d):
        if r > 2:
            d.arc((ox - r - w / 2, oy - r - w / 2, ox + r + w / 2, oy + r + w / 2), a - 1, a + 91, fill=c, width=w)
        d.line((ox, cy, ox + sx * ext, cy), fill=c, width=w)
        d.line((cx, oy, cx, oy + sy * ext), fill=c, width=w)
        if r <= 2:
            d.rectangle((cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2), fill=c)
    shape(img, k, d_)


def s06(img, lt, dur):
    n = "06"
    head(img, 1)
    t, te = at(n, "10 Pixel", dur), at(n, "ជ្រុងទាំងបួនរបស់វា", dur)
    r = track(lt, [(0, 0), (t + 0.3, 10)], 0.9)
    to = web(img, B, come(lt, 0.0, 0.4), 4, [E(34, 25, 120, 64, LIGHTBLUE, rad=(r,) * 4, text="Hello World", ts=16)])
    b = to(34, 25) + to(154, 89)
    for j in range(4):
        k = come(lt, te + j * 0.3)
        arc(img, b, j, r * 4, (226, 110, 0), k, 30)
        write(img, (b[0] + 40 if j in (0, 3) else b[2] - 40, b[1] - 42 if j < 2 else b[3] + 42), "10px", mono(38), (190, 90, 0), k)
    typing(img, lt, dur, n, [("border-radius", [("v0", "10px", GREEN)], False)],
           [("ឌី អៃ វី", 0, "sel", SKY, "ជ្រុងទាំងបួនរបស់", "<div>"), ("border-radius", 0, "p0", GOLD, "Property", "border-radius"),
            ("10 Pixel", 0, "v0", GREEN, "តម្លៃ", "10px"), ("ជ្រុងទាំងបួនរបស់វា", 0, "v0", GREEN, "ជ្រុងទាំងបួនកោងស្មើគ្នា", "all four corners: 10px", )], 56)
    finish(img)


CORNERS = (("ខាងលើឆ្វេង", "Top Left"), ("ខាងលើស្តាំ", "Top Right"), ("ខាងក្រោមស្តាំ", "Bottom Right"), ("ខាងក្រោមឆ្វេង", "Bottom Left"))
VCOL = (GOLD, SKY, GREEN, PINK)
WHICH = {2: (0, 1, 0, 1), 3: (0, 1, 2, 1), 4: (0, 1, 2, 3)}       # which value each corner takes


def corners(img, lt, dur, n, old, vals, word, say=()):
    """border-radius: a b c d; each corner goes old -> new when the voice names it. say = cues of the values read aloud."""
    head(img, 1, 1, f"{len(vals)} Values")
    k0, tv, f, y = come(lt, 0.0, 0.4), at(n, word, dur), mono(76), 275
    parts = [("border-radius:", WHITE)] + [(f" {v}px", VCOL[i]) for i, v in enumerate(vals)] + [(";", SOFT)]
    bs = code(img, 960, y, parts, 76, 0)
    for i, ((s, col), b) in enumerate(zip(parts, bs)):
        write(img, (b[0], y), s, f, col, k0 * (1 if i == 0 else come(lt, tv + 0.12 * i)), "lm")
    for i, t in enumerate(say):                   # the number itself, without the space in front of it
        b = bs[i + 1]
        off = come(lt, say[i + 1] - 0.1, 0.25) if i + 1 < len(say) else 0
        C.H.ring(img, (b[0] + text_w(" ", f), b[1], b[2], b[3]), VCOL[i], come(lt, t, 0.3) * (1 - off), 6, 4)
    ts, which, sc = [at(n, kh, dur) for kh, _ in CORNERS], WHICH[len(vals)], 4.5
    rad = [track(lt, [(0, o), (t, vals[w])], 0.8) * sc for o, t, w in zip(old, ts, which)]
    box = (610, 375, 1310, 795)

    def fill():
        im = Image.new("RGBA", (704, 424), (0, 0, 0, 0))
        m = rr((1408, 848), (4, 4, 1404, 844), [r * 2 for r in rad]).resize((704, 424), Image.LANCZOS)
        im.paste((34, 72, 122, 255), (0, 0), m)
        return im
    L4.paste_alpha(img, fill(), (608, 373), k0)
    txt(img, (960, 585), "div", 70, WHITE, k0)
    for j, ((kh, en), t, w) in enumerate(zip(CORNERS, ts, which)):
        k, left, top = come(lt, t), j in (0, 3), j < 2
        arc(img, box, j, rad[j], mix((120, 150, 190), VCOL[w], k), k0, 70)
        x, y0, an = box[0] - 46 if left else box[2] + 46, 400 if top else 650, "rm" if left else "lm"
        txt(img, (x, y0), kh, 48, WHITE, k, an)
        txt(img, (x, y0 + 56), en, 36, SOFT, k, an, weight="Medium")
        write(img, (x, y0 + 122), f"{vals[w]}px", mono(60), VCOL[w], k, an)
    finish(img)


def s07(img, lt, dur):
    n = "07"
    notes(img, lt, *NOTE, [(at(n, "ឱ្យជ្រុងនីមួយៗ", dur), "ជ្រុងនីមួយៗអាចខុសគ្នា", "each corner can be different", SKY), (at(n, "ពីរតម្លៃ", dur), "ពីរតម្លៃ", "2 values: diagonal corners", GOLD_HI)], 52)
    corners(img, lt, dur, n, (10,) * 4, (10, 30), "ពីរតម្លៃ")


def s08(img, lt, dur):
    n = "08"
    notes(img, lt, *NOTE, [(at(n, "បីតម្លៃ", dur), "បីតម្លៃ", "3 values", GOLD_HI)], 52)
    corners(img, lt, dur, n, (10, 30, 10, 30), (10, 30, 3), "បីតម្លៃ")


def s09(img, lt, dur):
    n = "09"
    notes(img, lt, *NOTE, [(at(n, "តាមលំដាប់", dur), "តាមលំដាប់", "clockwise from the top left", GOLD_HI)], 52)
    # "10 Pixel" ... are read one by one at the end; "3 Pixel" is the one after "30 Pixel"
    corners(img, lt, dur, n, (10, 30, 3, 30), (10, 30, 3, 15), "បួនតម្លៃ", [at(n, p, dur) for p in ("10 Pixel", "30 Pixel", "3 Pixel", "15 Pixel")])


# ================================================================ 3 Box Shadow
def s10(img, lt, dur):
    n = "10"
    head(img, 2, come(lt, 0.0, 0.4))
    t0, ts, td = at(n, "Box Shadow គឺ", dur), at(n, "បន្ថែមស្រមោល", dur), at(n, "ជម្រៅ", dur)
    a, up = come(lt, ts, 1.0), track(lt, [(0, 0), (td, 1)], 0.9)
    k = come(lt, 0.1)
    els = [E(70, 30, 150, 84, WHITE, rad=(10,) * 4, text="Card", ts=24),
           E(312, 30 - 4 * up, 150, 84, WHITE, rad=(10,) * 4, text="Card", ts=24, sh=(0, 5 + 5 * up, 12 + 10 * up, (40, 60, 100, round(0.5 * float(a), 2))))]
    to = web(img, (155, 255, 1765, 810), k, 3, els, PAGE)
    for x, s, kk in ((145, "គ្មានស្រមោល", k), (387, "មានស្រមោល", come(lt, ts))):
        txt(img, to(x, 145), s, 44, (70, 84, 116) if x < 200 else (170, 90, 0), kk)
    notes(img, lt, *NOTE, [(t0, "Property", "box-shadow", GOLD), (ts, "បន្ថែមស្រមោលទៅលើប្រអប់", "a shadow for the box", SKY), (td, "មានជម្រៅ និងលេចធ្លោ", "depth: the box stands out", GOLD_HI)], 52)
    finish(img)


def shadow_rule(x="5px", y="6px", b="10px", c="gray"):
    return [("box-shadow", [("x", x, GREEN), ("y", " " + y, GOLD_HI), ("b", " " + b, PINK), ("c", " " + c, SKY)], True)]


BX = (44, 30, 100, 54)                             # the box on the small page (scale 4)


def s11(img, lt, dur):
    n = "11"
    head(img, 2)
    t = [at(n, p, dur) for p in ("5 Pixel", "6 Pixel", "10 Pixel", "gray")]
    v = [track(lt, [(0, 0), (q + 0.3, x)], 0.7) for q, x in zip(t, (5, 6, 10))]
    col = tuple(int(q) for q in mix((0, 0, 0), GRAY, come(lt, t[3] + 0.3)))
    to = web(img, B, come(lt, 0.0, 0.4), 4, [E(*BX, LIGHTBLUE, text="div", ts=18, sh=(*v, gray(1 if v[0] else 0, col)))])
    tx, ty = at(n, "5 Pixel", dur, 1), at(n, "6 Pixel", dur, 1)
    H = C.H
    H.arrow(img, to(152, 40), to(176, 40), come(lt, tx), (10, 130, 70), 8)
    write(img, to(165, 30), "5px", mono(36), (10, 130, 70), come(lt, tx))
    H.arrow(img, to(60, 92), to(60, 110), come(lt, ty), (200, 110, 0), 8)
    write(img, to(76, 102), "6px", mono(36), (200, 110, 0), come(lt, ty))
    typing(img, lt, dur, n, shadow_rule(),
           [("box-shadow", 0, "p0", GOLD, "Property", "box-shadow"), ("5 Pixel", 0, "x", GREEN, "តម្លៃទី 1", "5px"), ("6 Pixel", 0, "y", GOLD_HI, "តម្លៃទី 2", "6px"),
            ("10 Pixel", 0, "b", PINK, "តម្លៃទី 3", "10px"), ("gray", 0, "c", SKY, "តម្លៃទី 4", "gray"),
            ("5 Pixel", 1, "x", GREEN, "ចម្ងាយតាមទិសផ្ដេក", "horizontal offset: 5px"), ("6 Pixel", 1, "y", GOLD_HI, "ចម្ងាយតាមទិសបញ្ឈរ", "vertical offset: 6px"),
            ("10 Pixel", 1, "b", PINK, "កម្រិតព្រាល", "blur: 10px"), ("gray", 1, "c", SKY, "ពណ៌របស់ស្រមោល", "color: gray")], 60)
    finish(img)


def moving(img, lt, dur, n, part, col, steps):
    """One value of box-shadow changes: steps = [(time, value, big label, small label)]; the shadow and an arrow follow it."""
    head(img, 2, 1, "Horizontal" if part == "x" else "Vertical")
    now = max(j for j, s in enumerate(steps) if lt >= s[0] or j == 0)
    t, v = steps[now][0], steps[now][1]
    k = come(lt, 0.0, 0.4)
    c = css(img, A, k, "div", shadow_rule(**{part: f"{v}px"}), {part: come(lt, t, 0.4) if now else 1}, 60)
    mark(img, c, part, col, come(lt, steps[0][0] + 0.2))
    val = track(lt, [(0, steps[0][1])] + [(s[0] + 0.2, s[1]) for s in steps[1:]], 1.2)
    x, y = (val, 6) if part == "x" else (5, val)
    to = web(img, B, k, 4, [E(*BX, LIGHTBLUE, text="div", ts=18, sh=(x, y, 10, gray()))])
    if now:
        a, ink = come(lt, t + 0.6), (190, 90, 0)
        if part == "x":
            p, q = (to(154, 20), to(180, 20)) if v > 0 else (to(34, 20), to(8, 20))
            write(img, ((p[0] + q[0]) / 2, p[1] - 40), f"{v}px", mono(36), ink, a)
        else:
            p, q = (to(8, 74), to(8, 104)) if v > 0 else (to(8, 40), to(8, 10))
            write(img, to(12, (74 + 104) / 2 if v > 0 else 25), f"{v}px", mono(36), ink, a, "lm")
        C.H.arrow(img, p, q, a, ink, 9)
    notes(img, lt, *NOTE, [(s[0], s[2], s[3], col) for s in steps], 52)
    finish(img)


def s12(img, lt, dur):
    n = "12"
    moving(img, lt, dur, n, "x", GREEN, [(at(n, "5 Pixel ដែល", dur), 5, "ទៅឆ្វេង ឬស្តាំ", "horizontal offset"), (at(n, "15 Pixel", dur), 15, "ទៅខាងស្តាំ", "15px = right"),
                                         (at(n, "ដក 15 Pixel", dur), -15, "ទៅខាងឆ្វេងវិញ", "-15px = left")])


def s13(img, lt, dur):
    n = "13"
    moving(img, lt, dur, n, "y", GOLD_HI, [(at(n, "ទិសបញ្ឈរ", dur), 6, "ទិសបញ្ឈរ", "vertical offset"), (at(n, "20 Pixel", dur), 20, "ទៅខាងក្រោម", "20px = down"),
                                           (at(n, "20 Pixel", dur, 1), -20, "ទៅខាងលើវិញ", "-20px = up")])


def three(img, lt, k, ts, end, items):
    """Three light panels: items = [(shadow, code, Khmer line, colour)], each lit when named."""
    for j, ((sh, s, kh, col), t) in enumerate(zip(items, ts)):
        x, on = 90 + j * 590, 1.0 if t <= lt < (list(ts) + [end])[j + 1] else 0.0
        kk = max(0.5 * k, come(lt, t))
        card(img, (x, 260, x + 560, 800), kk, col, glow=on)
        a = round(float(come(lt, t, 0.8)), 2)
        tile(img, (x + 30, 290, x + 530, 610), kk, 4, [E(30, 17, 65, 42, LIGHTBLUE, rad=(3,) * 4, sh=sh[:3] + (sh[3][:3] + (round(sh[3][3] * a, 2),),))])
        write(img, (x + 280, 670), s, mono(54 if len(s) < 8 else 34), WHITE, kk)
        txt(img, (x + 280, 748), kh, 42, col, kk)


def s14(img, lt, dur):
    n = "14"
    head(img, 2, 1, "Blur")
    t0, te = at(n, "កម្រិតព្រាល", dur), at(n, "ស្រមោលនឹងកាន់តែ", dur)
    ts = [at(n, f"{v} Pixel", dur, q) for v, q in ((0, 0), (10, 0), (20, 0))]
    three(img, lt, come(lt, 0.0, 0.4), ts, te, [((6, 7, v) + (gray(),), f"{v}px", kh, col) for v, kh, col in ((0, "គែមច្បាស់", GREEN), (10, "ព្រាល", GOLD_HI), (20, "ព្រាល និងទន់ជាង", PINK))])
    notes(img, lt, *NOTE, [(t0, "តម្លៃទីបី កម្រិតព្រាល", "third value: blur radius", PINK), (te, "លេខកាន់តែធំ កាន់តែព្រាល", "bigger number = softer shadow", GOLD_HI)], 52)
    finish(img)


def s15(img, lt, dur):
    n = "15"
    head(img, 2, 1, "Color")
    t0, te = at(n, "កំណត់ពណ៌", dur), at(n, "កម្រិតថ្លា", dur)
    ts = [at(n, p, dur) for p in ("gray", "red", "RGBA")]
    three(img, lt, come(lt, 0.0, 0.4), ts, 999, [((5, 6, 10, gray()), "gray", "ពណ៌ប្រផេះ", SOFT), ((5, 6, 10, gray(1, RED)), "red", "ពណ៌ក្រហម", PINK),
                                                ((5, 6, 10, gray(0.4, RED)), "rgba(255, 0, 0, 0.4)", "ពណ៌ថ្លាជាងមុន", GOLD_HI)])
    notes(img, lt, *NOTE, [(t0, "តម្លៃចុងក្រោយ ពណ៌ស្រមោល", "last value: shadow color", SKY), (te, "គ្រប់គ្រងភាពស្រអាប់", "a = opacity, from 0 to 1", GOLD_HI)], 52)
    finish(img)


def s16(img, lt, dur):
    n = "16"
    head(img, 2, 1, "RGBA")
    tb, tc, te = at(n, "15 Pixel", dur), at(n, "ពណ៌ខ្មៅ", dur), at(n, "ជុំវិញប្រអប់", dur)
    a = 0.3 * come(lt, tc + 0.3, 0.9)
    to = web(img, B, come(lt, 0.0, 0.4), 4, [E(*BX, WHITE if a else (238, 242, 250), rad=(2,) * 4, text="div", ts=18, sh=(0, 0, 15, gray(a, (0, 0, 0))))])
    k, ink = come(lt, te), (190, 90, 0)
    x0, y0, x1, y1 = BX[0], BX[1], BX[0] + BX[2], BX[1] + BX[3]
    for p, q in (((94, y0 - 3), (94, y0 - 19)), ((94, y1 + 3), (94, y1 + 19)), ((x0 - 3, 57), (x0 - 24, 57)), ((x1 + 3, 57), (x1 + 24, 57))):
        C.H.arrow(img, to(*p), to(*q), k, ink, 8)
    typing(img, lt, dur, n, [("box-shadow", [("o", "0 0", GREEN), ("b", " 15px", PINK), ("c", " rgba(0, 0, 0, 0.3)", SKY)], True)],
           [("box-shadow", 0, "p0", GOLD, "Property", "box-shadow"), ("សូន្យ", 0, "o", GREEN, "តម្លៃពីរដំបូង", "0 0"), ("15 Pixel", 0, "b", PINK, "កម្រិតព្រាល", "15px"),
            ("ពណ៌ខ្មៅ", 0, "c", SKY, "ពណ៌ខ្មៅ", "rgba(0, 0, 0, ...)"), ("30 ភាគរយ", 0, "c", SKY, "ភាពស្រអាប់ 30%", "0.3 = 30% opacity"),
            ("មិនផ្លាស់ទី", 0, "o", GREEN, "ស្រមោលមិនផ្លាស់ទី", "0 0 = no offset"), ("ជុំវិញប្រអប់", 0, "b", PINK, "ស្រមោលជុំវិញប្រអប់", "around the whole box")], 60)
    finish(img)


# ================================================================ 4 Text Shadow
def s17(img, lt, dur):
    n = "17"
    head(img, 3, come(lt, 0.0, 0.4))
    tb, tt, te = at(n, "Box Shadow", dur), at(n, "បន្ថែមស្រមោលទៅលើអក្សរ", dur), at(n, "លេចធ្លោ", dur)
    a = round(float(come(lt, tt, 1.0)), 2)
    for j, (en, kh, e, t, col) in enumerate((("box-shadow", "ស្រមោលរបស់ប្រអប់", E(62, 16, 76, 46, WHITE, rad=(4,) * 4, sh=(4, 5, 10, gray())), tb, SKY),
                                            ("text-shadow", "ស្រមោលរបស់អក្សរ", E(10, 6, 180, 66, None, text="Hello", ts=46, wt=700, tsh=(3, 3, 6, gray(a, BLUE))), 0.1, GOLD))):
        x = 1000 - j * 920
        k = max(0.3 * come(lt, 0.1), come(lt, t))
        on = 1.0 if (j and lt >= tt) or (not j and tb <= lt < tt) else 0.0
        card(img, (x, 260, x + 860, 800), k, col, glow=on)
        tile(img, (x + 30, 290, x + 830, 620), k, 4, [e], WHITE)
        write(img, (x + 430, 678), en, mono(56), col, k)
        txt(img, (x + 430, 750), kh, 44, WHITE, k)
    notes(img, lt, *NOTE, [(tb, "ស្រដៀងគ្នា", "they work in a similar way", SKY), (tt, "បន្ថែមស្រមោលទៅលើអក្សរ", "a shadow for the text", GOLD_HI), (te, "អត្ថបទលេចធ្លោ", "the text stands out", GREEN)], 52)
    finish(img)


def s18(img, lt, dur):
    n = "18"
    head(img, 3)
    q = [at(n, "5 Pixel", dur), at(n, "5 Pixel", dur, 1), at(n, "10 Pixel", dur), at(n, "blue", dur)]
    v = [track(lt, [(0, 0), (t + 0.3, x)], 0.7) for t, x in zip(q, (5, 5, 10))]
    col = tuple(int(c) for c in mix((0, 0, 0), BLUE, come(lt, q[3] + 0.3)))
    tx, ty = at(n, "ខាងស្តាំ", dur), at(n, "ខាងក្រោម", dur)
    to = web(img, B, come(lt, 0.0, 0.4), 3, [E(15, 38, 220, 70, None, text="Hello World", ts=36, wt=700, tsh=(*v, gray(1 if v[0] else 0, col)))])
    C.H.arrow(img, to(100, 26), to(140, 26), come(lt, tx), (10, 130, 70), 9)
    write(img, to(147, 26), "5px", mono(38), (10, 130, 70), come(lt, tx), "lm")
    C.H.arrow(img, to(115, 114), to(115, 142), come(lt, ty), (200, 110, 0), 9)
    write(img, to(123, 128), "5px", mono(38), (200, 110, 0), come(lt, ty), "lm")
    typing(img, lt, dur, n, [("text-shadow", [("x", "5px", GREEN), ("y", " 5px", GOLD_HI), ("b", " 10px", PINK), ("c", " blue", SKY)], True)],
           [("អេចមួយ", 0, "sel", SKY, "Element", "<h1>"), ("text-shadow", 0, "p0", GOLD, "Property", "text-shadow"), ("5 Pixel", 0, "x", GREEN, "តម្លៃទី 1", "5px"),
            ("5 Pixel", 1, "y", GOLD_HI, "តម្លៃទី 2", "5px"), ("10 Pixel", 0, "b", PINK, "តម្លៃទី 3", "10px"), ("blue", 0, "c", SKY, "តម្លៃទី 4", "blue"),
            ("ខាងស្តាំ", 0, "x", GREEN, "ទៅខាងស្តាំ 5px", "horizontal offset"), ("ខាងក្រោម", 0, "y", GOLD_HI, "ទៅខាងក្រោម 5px", "vertical offset"),
            ("កម្រិតព្រាល", 0, "b", PINK, "កម្រិតព្រាល 10px", "blur"), ("ពណ៌ខៀវ", 0, "c", SKY, "ពណ៌ខៀវ", "blue")], 60, "h1")
    finish(img)


# ================================================================ end
DESC = ("បន្ថែមស៊ុមជុំវិញ Element", "ធ្វើឱ្យជ្រុងមានរាងមូល", "បន្ថែមស្រមោលលើប្រអប់", "បន្ថែមស្រមោលលើអក្សរ")


def s19(img, lt, dur):
    n = "19"
    heading(img, "សង្ខេបមេរៀន", "Borders and Shadows", come(lt, 0.0, 0.4))
    ts = [at(n, f"{en} ប្រើ", dur) for en, _ in NAMES]
    now = sum(lt >= t for t in ts) - 1
    for j, (en, _) in enumerate(NAMES):
        x, y = 80 + (j % 2) * 890, 255 + (j // 2) * 385
        k, on = max(0.3 * come(lt, 0.1 + j * 0.06), come(lt, ts[j] - 0.1)), 1.0 if j == now else 0.0
        card(img, (x, y, x + 870, y + 360), k, GOLD if on else WHITE, glow=on)
        mini(img, j, (x + 30, y + 40, x + 330, y + 320), k, come(lt, ts[j] + 0.2, 0.9))
        write(img, (x + 365, y + 135), en.lower().replace(" ", "-"), mono(54), GOLD_HI, k, "lm")
        txt(img, (x + 365, y + 230), DESC[j], 42, WHITE, k, "lm")
    finish(img)


def site(p):
    """A small web site; p 0..1 = plain -> with borders, round corners and shadows."""
    p = round(float(p), 2)
    return [E(0, 0, 366, 22, WHITE, sh=(0, 2, 8, (40, 60, 110, round(0.25 * p, 2)))), E(14, 6, 60, 10, None, text="My Website", ts=10, wt=700),
            E(296, 5, 56, 13, SKY, rad=(6.5 * p,) * 4, text="Sign up", ts=7.5, tc=NAVY),
            E(60, 32, 246, 26, None, text="Welcome", ts=24, wt=700, tsh=(2, 2, 5, (60, 110, 255, round(0.7 * p, 2))))] + ui_cards(366, 68, 118, (p,) * 3)


def s20(img, lt, dur):
    n, W = "20", S.W
    t0, tt, tb, te = at(n, "រចនា Website", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        txt(img, (W / 2, 130), "Borders and Shadows", 84, WHITE, k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        web(img, (700, 240, 1804, 890), k, 3, site(come(lt, t0, 1.4)), PAGE, "my-website.html")
        pair(img, 330, 940, "សូមអរគុណ!", "Thank you", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "ជួបគ្នាមេរៀនបន្ទាប់!", "See you in the next lesson", 50, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
