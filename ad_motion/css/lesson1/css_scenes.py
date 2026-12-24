"""Introduction to CSS (CSS lesson 01, Seksaa Tech): motion style 1 `clean`, same look as html_tags (its helpers are reused).
Scenes fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16), one scene per script line.
Code colours: tag / selector = blue, attribute / property = gold, value = green, content = white.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent.parent / "html_tags")]
import html_scenes as H  # noqa: E402
from html_scenes import (S, T, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, RED, INK, LINK, WHITE, NOTES, background, brand_corner,  # noqa: E402,F401
                         vert, come, seg, ease_io, spring, clamp01, mono, font, text_w, write, txt, pair, heading, shape,
                         card, ring, stem, arrow, mark, code, union, window, finish, logo, bloom, light_layer, paste_alpha)

LEAD, PAD = H.LEAD, H.PAD
HOLD = {"css_syntax": 1.0, "inline_css": 1.0, "internal_css": 1.2, "external_css": 1.5, "summary": 0.8, "outro": 3.0}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
CUES = set()
PURPLE, PINK, TEAL = (92, 70, 214), (236, 84, 140), (26, 170, 160)


def at(scene, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((scene, phrase))
    vo, i = VO[scene]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + i / len(vo) * max(0.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- the example website
@functools.lru_cache(maxsize=32)
def serif(size):
    import matplotlib
    return ImageFont.truetype(str(pathlib.Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSerif.ttf"), int(size))


@functools.lru_cache(maxsize=48)
def site_img(w, h, fl):
    """The same page with some CSS applied. fl letters: b background, t text size + font, c text colour, p spacing,
    l layout (menu bar + cards), n button and rounded cards. "" = plain HTML."""
    w, h = int(w), int(h)
    u = w / 1000
    b, t, c, p, l, n = (x in fl for x in "btcpln")
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    if b:
        for y in range(h):
            k = y / h
            d.line((0, y, w, y), fill=(int(224 + 26 * k), int(232 - 4 * k), 255, 255))
    black = (0, 0, 0)
    pad = (60 if p else 14) * u
    gap = (26 if p else 8) * u
    y = 0
    fn = (lambda s: font(int(s * u), "Medium")) if t else (lambda s: serif(int(s * u * 0.86)))
    items = ("Home", "Lessons", "Contact")
    if l:
        d.rectangle((0, 0, w, 74 * u), fill=PURPLE if b else (232, 235, 242))
        col = WHITE if b else INK
        d.text((pad, 37 * u), "My Website", font=fn(32), fill=col, anchor="lm")
        x = w - pad
        for s in reversed(items):
            d.text((x, 37 * u), s, font=fn(26), fill=col, anchor="rm")
            x -= d.textlength(s, font=fn(26)) + 34 * u
        y = 74 * u
    else:
        x = pad
        for s in items:
            f = fn(26)
            d.text((x, 26 * u), s, font=f, fill=(0, 0, 238), anchor="lm")
            tw = d.textlength(s, font=f)
            d.line((x, 40 * u, x + tw, 40 * u), fill=(0, 0, 238), width=max(1, int(2 * u)))
            x += tw + 14 * u
        y = 48 * u
    y += gap
    f = font(int(66 * u)) if t else serif(int(38 * u))
    d.text((pad, y), "Welcome!", font=f, fill=PURPLE if c else black, anchor="lt")
    y += (74 if t else 44) * u + gap * 0.7
    for s in ("I am learning to build websites", "with HTML and CSS."):
        d.text((pad, y), s, font=fn(30), fill=(70, 80, 116) if c else black, anchor="lt")
        y += 40 * u
    y += gap * 0.6
    bw, bh = ((250, 62) if n else (170, 40))
    box = (pad, y, pad + bw * u, y + bh * u)
    if n:
        d.rounded_rectangle(box, bh * u / 2, fill=PINK)
    else:
        d.rectangle(box, fill=(225, 225, 225), outline=(110, 110, 110), width=max(1, int(2 * u)))
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), "Start now", font=fn(28 if n else 24), fill=WHITE if n else black, anchor="mm")
    y = box[3] + gap * 1.2
    names = (("HTML", SKY), ("CSS", GOLD), ("Projects", TEAL))
    if l:
        g = 24 * u
        cw = (w - 2 * pad - 2 * g) / 3
        ch = min(150 * u, h - y - 18 * u)
        for i, (s, col) in enumerate(names):
            x = pad + i * (cw + g)
            r = 18 * u if n else 0
            d.rounded_rectangle((x, y, x + cw, y + ch), r, fill=col if b else (240, 242, 247), outline=None if b else (190, 196, 208), width=2)
            d.text((x + cw / 2, y + ch / 2), s, font=fn(34), fill=NAVY if b else INK, anchor="mm")
    else:
        for i, (s, _) in enumerate(names):
            d.text((pad + 10 * u, y + (i * 34 + 14) * u), "•  " + s, font=fn(27), fill=(70, 80, 116) if c else black, anchor="lm")
    return img


FULL = "btcpln"


def site(img, box, k, states=(FULL,), p=0.0, url="my-website.html"):
    """Browser window with the page; p moves through `states` (0 = first, 1 = second...), wiping left to right."""
    pg = window(img, box, k, url)
    if k <= 0:
        return pg
    x0, y0, w, h = int(pg[0]) + 3, int(pg[1]), int(pg[2] - pg[0]) - 6, int(pg[3] - pg[1]) - 4
    i = min(int(p), len(states) - 1)
    fr = p - i if i < len(states) - 1 else 0.0
    im = site_img(w, h, states[i]).copy()
    edge = None
    if fr > 0:
        edge = int(w * ease_io(fr))
        im.paste(site_img(w, h, states[i + 1]).crop((0, 0, edge, h)), (0, 0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, -40, w - 1, h - 1), 24, fill=255)
    im.putalpha(m)
    paste_alpha(img, im, (x0, y0), k)
    if edge and 4 < edge < w - 4:
        lay = light_layer(img)
        ImageDraw.Draw(lay).line((x0 + edge, y0, x0 + edge, y0 + h - 8), fill=GOLD + (255,), width=7)
        bloom(img, lay, 16, 0.8)
        paste_alpha(img, lay, (0, 0), 1)
    return pg


def steps(lt, ts, d=0.6):
    """How many of the times have passed, moving smoothly over d seconds (input for site(p=))."""
    return sum(seg(lt, t, t + d) for t in ts)


# ---------------------------------------------------------------- drawn parts
def person(img, cx, cy, s, k, lt=0.0, mood="happy", wave=False, shirt=PURPLE):
    """Simple friendly figure (head and shoulders), s = head radius, (cx, cy) = head centre."""
    if k <= 0:
        return
    q, R = 2, s
    w, h = int(R * 6), int(R * 5)
    lay = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = w / 2, R * 1.5

    def P(x, y):
        return ((ox + x * R) * q, (oy + y * R) * q)

    def el(x, y, rx, ry, col):
        d.ellipse((*P(x - rx, y - ry), *P(x + rx, y + ry)), fill=col + (255,))
    skin, hair = (240, 190, 150), (38, 28, 36)
    W_ = lambda v: max(1, int(v * R * q))
    el(0, -0.12, 1.12, 1.14, hair)
    d.rounded_rectangle((*P(-1.3, 1.25), *P(1.3, 4.2)), W_(0.7), fill=shirt + (255,))
    d.rectangle((*P(-0.3, 0.8), *P(0.3, 1.4)), fill=(222, 170, 130, 255))
    d.polygon([P(-0.42, 1.22), P(0.42, 1.22), P(0, 1.75)], fill=WHITE + (255,))
    if wave:
        a = -1.05 + 0.28 * math.sin(lt * 7)
        ex, ey = 1.75, 1.7
        hx, hy = ex + 1.25 * math.cos(a), ey + 1.25 * math.sin(a)
        d.line([P(1.0, 1.75), P(ex, ey)], fill=shirt + (255,), width=W_(0.5))
        el(ex, ey, 0.25, 0.25, shirt)
        d.line([P(ex, ey), P(hx, hy)], fill=shirt + (255,), width=W_(0.46))
        el(hx, hy, 0.32, 0.32, skin)
    el(0, 0.08, 0.92, 0.98, skin)
    d.pieslice((*P(-1.0, -1.1), *P(1.0, 0.35)), 180, 360, fill=hair + (255,))
    blink = 0.03 if lt % 3.4 > 3.25 else 0.13
    for x in (-0.36, 0.36):
        el(x, 0.12, 0.1, blink, INK)
    if mood == "happy":
        d.arc((*P(-0.38, 0.1), *P(0.38, 0.68)), 20, 160, fill=(150, 60, 60, 255), width=W_(0.09))
    else:
        d.line([P(-0.54, -0.1), P(-0.2, -0.22)], fill=hair + (255,), width=W_(0.08))
        d.line([P(0.2, -0.3), P(0.54, -0.2)], fill=hair + (255,), width=W_(0.08))
        d.arc((*P(-0.28, 0.5), *P(0.28, 0.9)), 200, 340, fill=(150, 60, 60, 255), width=W_(0.09))
    # cut the body off with a soft round bottom
    lay = lay.crop((0, 0, w * q, int((oy + 3.0 * R) * q))).resize((w, int(oy + 3.0 * R)), Image.LANCZOS)
    paste_alpha(img, lay, (cx - ox, cy - oy), clamp01(k))


def laptop(img, box, k, states=(FULL,), p=0.0):
    x0, y0, x1, y1 = box
    shape(img, k, lambda d: (d.rounded_rectangle((x0 - 20, y0 - 20, x1 + 20, y1 + 20), 34, fill=(20, 28, 42, 255), outline=(120, 140, 170, 255), width=3),
                             d.rounded_rectangle((x0 - 90, y1 + 20, x1 + 90, y1 + 58), 18, fill=(176, 188, 206, 255)),
                             d.rounded_rectangle(((x0 + x1) / 2 - 90, y1 + 20, (x0 + x1) / 2 + 90, y1 + 34), 7, fill=(130, 144, 166, 255))))
    site(img, box, k, states, p)


def tag_pill(img, cx, cy, s, size, col, k, ink=NAVY):
    f = font(size)
    w = text_w(s, f) / 2 + size * 0.8
    shape(img, k, lambda d: d.rounded_rectangle((cx - w, cy - size * 0.95, cx + w, cy + size * 0.95), size * 0.95, fill=tuple(col) + (255,)))
    txt(img, (cx, cy), s, size, ink, k)


def editor(img, box, k, name, lines, size, ks=None):
    """Dark code editor with a file name; lines = [[(text, colour)...]], ks = alpha per line. Returns part boxes per line."""
    pg = window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), name, 26, SOFT, k, weight="Medium")
    room_w = pg[2] - pg[0] - 80
    size = min([size] + [H.code_size("".join(a for a, _ in l), size, room_w) for l in lines])
    f, step = mono(size), min(size * 1.6, (pg[3] - pg[1] - 30) / len(lines))
    y = (pg[1] + pg[3]) / 2 - step * (len(lines) - 1) / 2
    out = []
    for i, l in enumerate(lines):
        x, row, a = pg[0] + 40, [], k * (ks[i] if ks else 1)
        for s, col in l:
            w = text_w(s, f)
            if s.strip():
                lead = text_w(s, f) - text_w(s.lstrip(), f)
                write(img, (x + lead, y), s.strip(), f, col, a, "lm")
                row.append((x + lead, y - size * 0.62, x + lead + text_w(s.strip(), f), y + size * 0.62))
            x += w
        out.append(row)
        y += step
    return out


SAMPLE = "Seksaa Tech Academy"      # the heading used in every code example


def page_text(img, pg, size, col, k):
    """The example heading in the middle of a web page, on one line inside the window."""
    size = int(min(size, size * (pg[2] - pg[0] - 80) / text_w(SAMPLE, font(size))))
    write(img, ((pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2), SAMPLE, font(size), col, k)


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def rule(sel, prop, val, ind=""):
    return [(ind + sel + " ", SKY), ("{ ", SOFT), (prop, GOLD), (": ", SOFT), (val, GREEN), ("; ", SOFT), ("}", SOFT)]


def el(tag, text, ind=""):
    return [(f"{ind}<{tag}>", SKY), (text, WHITE), (f"</{tag}>", SKY)]


# ================================================================ intro
def s_hook(img, lt, dur):
    """Frame 0: a plain page. The voice names colour, letters, button -> each appears. Then the big CSS."""
    v, W = vert(), S.W
    t = [at("hook", p, dur) for p in ("ពណ៌ស្អាត", "អក្សររចនា", "ប៊ូតុង")]
    t_c = at("hook", "ស៊ីអេសអេស", dur)
    k = come(lt, t_c - 0.25, 0.5)
    box = (330, 70, 1590, 850) if not v else (50, 480, 1030, 1200)
    a = 1 - 0.92 * k
    base = img.copy() if k > 0 else None
    site(img, box, 1, ("", "bc", "btcp", FULL), steps(lt, t))
    y = 945 if not v else 1310
    for i, (kh, en) in enumerate((("ពណ៌", "Color"), ("អក្សរ", "Text"), ("ប៊ូតុង", "Button"))):
        kk = come(lt, t[i])
        if k < 0.5:
            x = W / 2 + (i - 1) * (420 if not v else 330)
            pair(img, x, y, kh, en, 54, kk, GOLD_HI)
    if base:
        img.paste(Image.blend(img, base, 1 - a))
        cy = 470 if not v else 830
        txt(img, (W / 2, cy - (270 if not v else 250)), "ចម្លើយគឺ", 80, GOLD_HI, k)
        code(img, W / 2, cy, [("CSS", WHITE)], 380 if not v else 400, k, glow=0.9)
    finish(img)


def s_introduction(img, lt, dur):
    v, W = vert(), S.W
    t = at("introduction", "ស្វាគមន៍", dur)
    k0, k = come(lt, 0.0, 0.5), come(lt, t)
    wave = lt < t + 2.0
    if not v:
        person(img, 330, 520, 130, k0, lt, wave=wave)
        laptop(img, (980, 420, 1700, 850), come(lt, 0.3))
        cx, ys, sz = W / 2, (110, 215, 305), 84
    else:
        person(img, 300, 1330, 100, k0, lt, wave=wave)
        laptop(img, (190, 680, 890, 1120), come(lt, 0.3))
        cx, ys, sz = W / 2, (320, 435, 530), 78
    tag_pill(img, cx, ys[0], "មេរៀនទី ១ · Lesson 01", 44, GOLD, k)
    txt(img, (cx, ys[1]), "Introduction to CSS", sz, WHITE, k)
    txt(img, (cx, ys[2]), "ស្គាល់ពី CSS", 50, GOLD_HI, k)
    if v:
        txt(img, (740, 1330), "សួស្តី!", 90, WHITE, k0)
    finish(img)


WORDS = (("C", "ascading"), ("S", "tyle"), ("S", "heets"))


def s_definition(img, lt, dur):
    v = vert()
    heading(img, "CSS ជាអ្វី?", "What is CSS?", come(lt, 0.1))
    t0, t1, t2 = (at("definition", p, dur) for p in ("ស៊ីអេសអេស", "ខាសខេឌីង", "រចនា"))
    ex = [t1, t1 + 0.7, t1 + 1.3]
    x, y0, st, sz = (120, 390, 200, 150) if not v else (150, 540, 165, 140)
    for i, (a, rest) in enumerate(WORDS):
        y, k = y0 + i * st, come(lt, t0 + i * 0.3)
        write(img, (x, y), a, mono(sz), GOLD, k, "lm")
        write(img, (x + text_w(a, mono(sz)) + 6, y + sz * 0.09), rest, mono(sz * 0.62), WHITE, come(lt, ex[i]), "lm")
    box = (960, 300, 1820, 860) if not v else (90, 1010, 990, 1560)
    site(img, box, come(lt, 0.6), ("", FULL), steps(lt, [t2], 1.4))
    finish(img)


FEATURES = [("ពណ៌ផ្ទៃខាងក្រោយ", "background-color", "ពណ៌ផ្ទៃខាងក្រោយ", "b"), ("ទំហំអក្សរ", "font-size", "ទំហំ", "bt"),
            ("ពណ៌អក្សរ", "color", "ពណ៌អក្សរ", "btc"), ("ចម្ងាយ", "margin / padding", "ចម្ងាយ", "btcp"),
            ("ប្លង់", "display: flex", "ការរៀបចំប្លង់", "btcpl"), ("ការតុបតែងផ្សេងៗ", "border-radius ...", "ការតុបតែងផ្សេងៗ", FULL)]


def s_css_features(img, lt, dur):
    v = vert()
    heading(img, "CSS អាចធ្វើអ្វីបាន?", "What can CSS do?", 1)
    ts = [at("css_features", f[2], dur) for f in FEATURES]
    box = (80, 290, 1080, 930) if not v else (90, 480, 990, 1040)
    site(img, box, 1, ("",) + tuple(f[3] for f in FEATURES), steps(lt, ts, 0.5))
    now = sum(lt >= t for t in ts) - 1
    for i, (kh, en, _, _) in enumerate(FEATURES):
        k = 0.35 + 0.65 * come(lt, ts[i])
        if not v:
            x0, y0, w, h = 1130, 290 + i * 109, 710, 95
        else:
            x0, y0, w, h = 60 + (i % 2) * 490, 1085 + (i // 2) * 180, 470, 164
        card(img, (x0, y0, x0 + w, y0 + h), k, GOLD if i == now else WHITE, r=22, glow=1.0 if i == now else 0.0)
        col = GOLD_HI if i <= now else SOFT
        if not v:
            txt(img, (x0 + 30, y0 + h / 2), kh, 38, WHITE, k, "lm")
            write(img, (x0 + w - 26, y0 + h / 2), en, mono(28), col, k, "rm")
        else:
            txt(img, (x0 + w / 2, y0 + 54), kh, 42, WHITE, k)
            write(img, (x0 + w / 2, y0 + 118), en, mono(32), col, k)
    finish(img)


# ================================================================ the house
def house(img, cx, cy, u, k_draw, paint=0.0, door=0.0, win=0.0, deco=0.0):
    """House around (cx, cy), u = half width. k_draw draws the frame; the others dress it."""
    q = 2
    w, h = int(u * 3.2), int(u * 2.7)
    lay = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0))
    ox, oy = w / 2, h * 0.52

    def P(x, y):
        return ((ox + x * u) * q, (oy + y * u) * q)

    def part(a, fn):
        if a > 0:
            l2 = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            fn(ImageDraw.Draw(l2))
            if a < 1:
                l2.putalpha(l2.split()[3].point(lambda z: int(z * a)))
            lay.alpha_composite(l2)
    lw = max(3, int(u * 0.03 * q))
    part(paint, lambda d: (d.rectangle((*P(-0.85, -0.1), *P(0.85, 0.95)), fill=(255, 226, 170, 255)),
                           d.polygon([P(-1.08, -0.1), P(0, -0.95), P(1.08, -0.1)], fill=PINK + (255,)),
                           d.rectangle((*P(-1.4, 0.95), *P(1.4, 1.03)), fill=GREEN + (255,))))
    lines = [[(-0.85, 0.95), (0.85, 0.95)], [(-0.85, 0.95), (-0.85, -0.1)], [(0.85, 0.95), (0.85, -0.1)], [(-1.08, -0.1), (1.08, -0.1)],
             [(-1.08, -0.1), (0, -0.95)], [(1.08, -0.1), (0, -0.95)], [(-0.2, 0.95), (-0.2, 0.3), (0.2, 0.3), (0.2, 0.95)],
             [(-0.7, 0.15), (-0.35, 0.15), (-0.35, 0.5), (-0.7, 0.5), (-0.7, 0.15)], [(0.35, 0.15), (0.7, 0.15), (0.7, 0.5), (0.35, 0.5), (0.35, 0.15)]]
    d = ImageDraw.Draw(lay)
    col = mix(SKY, (120, 70, 60), paint)
    for i, ln in enumerate(lines):
        a = clamp01(k_draw * len(lines) - i)
        for p0, p1 in zip(ln, ln[1:]):
            if a > 0:
                d.line([P(*p0), P(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a)], fill=col + (255,), width=lw)
    part(door, lambda d: (d.rectangle((*P(-0.2, 0.3), *P(0.2, 0.95)), fill=PURPLE + (255,)), d.ellipse((*P(0.08, 0.6), *P(0.15, 0.67)), fill=GOLD + (255,))))

    def panes(d):
        for x in (-0.7, 0.35):
            d.rectangle((*P(x, 0.15), *P(x + 0.35, 0.5)), fill=(150, 215, 255, 255), outline=WHITE + (255,), width=lw)
            d.line([P(x + 0.175, 0.15), P(x + 0.175, 0.5)], fill=WHITE + (255,), width=lw)
    part(win, panes)

    def garden(d):
        for x in (-0.52, 0.52):                                   # potted plants
            d.ellipse((*P(x - 0.13, 0.58), *P(x + 0.13, 0.82)), fill=(60, 170, 100, 255))
            d.polygon([P(x - 0.09, 0.78), P(x + 0.09, 0.78), P(x + 0.06, 0.95), P(x - 0.06, 0.95)], fill=(200, 110, 70, 255))
        d.rounded_rectangle((*P(0.95, 0.62), *P(1.38, 0.72)), 6, fill=TEAL + (255,))     # bench
        d.rounded_rectangle((*P(0.95, 0.76), *P(1.38, 0.82)), 6, fill=TEAL + (255,))
        for x in (0.99, 1.31):
            d.rectangle((*P(x, 0.82), *P(x + 0.04, 0.95)), fill=(20, 110, 105, 255))
    part(deco, garden)
    lay = lay.resize((w, h), Image.LANCZOS)
    paste_alpha(img, lay, (cx - ox, cy - oy), 1)


def s_html_vs_css(img, lt, dur):
    v = vert()
    heading(img, "ប្រៀបដូចជាផ្ទះមួយ", "Think of a house", 1)
    n = "html_vs_css"
    t_h, t_c = at(n, "អេចធីអឹមអិល", dur), at(n, "ស៊ីអេសអេស", dur)
    tp, td, tw, tf = (at(n, p, dur) for p in ("ការលាបពណ៌", "ទ្វារ", "បង្អួច", "គ្រឿងសង្ហារឹម"))
    L, R = ((70, 270, 940, 970), (980, 270, 1850, 970)) if not v else ((60, 480, 1020, 1035), (60, 1065, 1020, 1620))
    draw = seg(lt, t_h - 0.2, t_h + 2.6)
    for box, k, on, name, kh, kw in ((L, come(lt, 0.1), t_h <= lt < t_c, "HTML", "គ្រោង · Structure", {}),
                                     (R, come(lt, t_c - 0.4), lt >= t_c, "CSS", "ការតុបតែង · Styling",
                                      dict(paint=come(lt, tp), door=come(lt, td), win=come(lt, tw), deco=come(lt, tf)))):
        card(img, box, k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        cx = (box[0] + box[2]) / 2
        if not v:
            write(img, (cx, box[1] + 70), name, mono(76), WHITE, k)
            txt(img, (cx, box[1] + 145), kh, 44, GOLD_HI, k)
            hx, hy, u = cx, box[1] + 435, 240
        else:
            write(img, (box[0] + 190, box[1] + 210), name, mono(90), WHITE, k)
            a, b = kh.split(" · ")
            txt(img, (box[0] + 190, box[1] + 310), a, 50, GOLD_HI, k)
            txt(img, (box[0] + 190, box[1] + 378), b, 38, SOFT, k, weight="Medium")
            hx, hy, u = box[0] + 640, box[1] + 280, 210
        if k > 0:
            house(img, hx, hy, u, draw if box is L else k, **kw)
    finish(img)


# ================================================================ without / with CSS
def big_site_box():
    return (420, 270, 1500, 900) if not vert() else (60, 500, 1020, 1130)


def s_importance(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "ហេតុអ្វី CSS សំខាន់?", "Why is CSS important?", 1)
    t = at("importance", "សាកស្រមៃ", dur)
    t2 = at("importance", "គ្មាន ស៊ីអេសអេស", dur)
    t3 = at("importance", "មើលទៅមិនសូវ", dur)
    site(img, big_site_box(), come(lt, t - 0.4), ("",))
    k = come(lt, t2)
    kp = come(lt, 0.2)
    if not v:
        tag_pill(img, W / 2 , 965, "គ្មាន CSS · WITHOUT CSS", 46, RED, k, WHITE)
        person(img, 210, 640, 82, kp, lt, "confused", shirt=TEAL)
        qx, qy = 1690, 560
    else:
        tag_pill(img, W / 2, 1210, "គ្មាន CSS · WITHOUT CSS", 50, RED, k, WHITE)
        person(img, 360, 1415, 72, kp, lt, "confused", shirt=TEAL)
        qx, qy = 740, 1450
    q = come(lt, t3)
    txt(img, (qx, qy + 10 * math.sin(lt * 2)), "?", 240 if not v else 220, GOLD, q)
    finish(img)


BENEFITS = [("ពណ៌ស្អាត", "Beautiful colors", "ពណ៌ស្អាត"), ("រៀបចំត្រឹមត្រូវ", "Well organized", "ការរៀបចំ"),
            ("ទាក់ទាញ", "Attractive", "ទាក់ទាញ"), ("ងាយស្រួលប្រើ", "Easy to use", "ងាយស្រួល")]


def s_css_benefits(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "ពេលប្រើ CSS", "When we use CSS", 1)
    ts = [at("css_benefits", b[2], dur) for b in BENEFITS]
    t0 = at("css_benefits", "ស៊ីអេសអេស", dur)
    box = (80, 270, 1160, 900) if not v else (60, 490, 1020, 1120)
    site(img, box, 1, ("", "bc", "bcpl", "btcpl", FULL), steps(lt, ts))
    cx = (box[0] + box[2]) / 2
    tag_pill(img, cx, 965 if not v else 1195, "មាន CSS · WITH CSS", 46, GREEN, come(lt, t0))
    for i, (kh, en, _) in enumerate(BENEFITS):
        k = come(lt, ts[i])
        x, y = (1270, 350 + i * 155) if not v else (120 + (i % 2) * 490, 1340 + (i // 2) * 160)
        mark(img, x, y, True, k, 34)
        txt(img, (x + 62, y - 24), kh, 48 if not v else 44, WHITE, k, "lm")
        txt(img, (x + 62, y + 34), en, 34, SOFT, k, "lm", "Medium")
    finish(img)


# ================================================================ HTML + CSS code
def s_working_together(img, lt, dur):
    v, W = vert(), S.W
    n = "working_together"
    heading(img, "HTML និង CSS ធ្វើការជាមួយគ្នា" if not v else "HTML + CSS ជាមួយគ្នា", "HTML and CSS work together", 1)
    ts = [at(n, p, dur) for p in ("ចំណងជើង", "កថាខណ្ឌ", "ប៊ូតុង")]
    t0, tc = at(n, "បង្កើត", dur), at(n, "បន្ទាប់មក", dur)
    A, B, C = (((70, 270, 930, 610), (70, 650, 930, 990), (1030, 330, 1850, 930)) if not v else
               ((60, 480, 1020, 800), (60, 830, 1020, 1150), (60, 1200, 1020, 1610)))
    ks = [come(lt, t - 0.1) for t in ts]
    r = editor(img, A, come(lt, 0.2), "index.html", [el("h1", "Hello!"), el("p", "I learn CSS."), el("button", "Click")], 46, ks)
    c = [come(lt, tc + 0.9 + i * 0.7) for i in range(3)]
    editor(img, B, come(lt, 0.4), "style.css", [rule("h1", "color", "purple"), rule("p", "font-size", "24px"), rule("button", "background", "gold")], 42, c)
    for i in range(3):
        nx = ts[i + 1] if i < 2 else ts[2] + 1.2
        ring(img, union(r[i]), GOLD, ks[i] * (1 - come(lt, nx - 0.2, 0.3)), 5, 4)
    pg = window(img, C, come(lt, 0.2), "index.html")
    for bx, big, small, col, a, b in ((A, "HTML", "បង្កើត អេលឺមិន", SKY, at(n, "អេចធីអឹមអិល", dur), ts[0]), (B, "CSS", "កំណត់ ស្តាយ", GOLD, at(n, "ស៊ីអេសអេស", dur), tc + 0.9),
                                      (C, "Web page", "គេហទំព័រ", INK, at(n, "ធ្វើការជាមួយគ្នា", dur), ts[0])):      # names first, then the real code
        kk = come(lt, a, 0.4) * (1 - come(lt, b - 0.5, 0.3))
        mx, my = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2 + 31
        txt(img, (mx, my - 34), big, 96, col, kk)
        txt(img, (mx, my + 58), small, 44, SOFT if bx is not C else (90, 104, 128), kk)
    x, u = pg[0] + 60, (1.0 if not v else 0.68)
    top = pg[1]
    names = ("Heading", "Paragraph", "Button")
    ys = [top + y * u for y in (105, 265, 405)]
    write(img, (x, ys[0]), "Hello!", font(int(100 * u)), mix(INK, (128, 0, 128), c[0]), ks[0], "lm")
    write(img, (x, ys[1]), "I learn CSS.", font(int((38 + 20 * c[1]) * u), "Medium"), INK, ks[1], "lm")
    shape(img, ks[2], lambda d: d.rounded_rectangle((x, ys[2] - 44 * u, x + 230 * u, ys[2] + 44 * u), 8,
                                                    fill=mix((225, 225, 225), (255, 215, 0), c[2]) + (255,), outline=(110, 110, 110, 255), width=2))
    write(img, (x + 115 * u, ys[2]), "Click", font(int(42 * u), "Medium"), INK, ks[2])
    for y, s, k in zip(ys, names, ks):
        txt(img, (pg[2] - 40, y), s, 32, (120, 134, 160), k, "rm", "Medium")
    finish(img)


def s_css_syntax(img, lt, dur):
    v, W = vert(), S.W
    n = "css_syntax"
    heading(img, "របៀបសរសេរ CSS", "CSS syntax", 1)
    t_red, t_w = at(n, "ពណ៌ក្រហម", dur), at(n, "យើងអាចសរសេរ", dur)
    ts = [at(n, p, dur) for p in ("សេឡិចទ័រ", "ប្រូភើធី", "វ៉ាល្យូ")]
    cy = 370 if not v else 600
    b = code(img, W / 2, cy, [("h1", SKY), (" { ", SOFT), ("color", GOLD), (": ", SOFT), ("red", GREEN), ("; }", SOFT)], 130, come(lt, t_w), W - (400 if not v else 110), 0.3)
    ly = b[0][3] + (110 if not v else 130)
    for bx, kh, en, col, t, dx in ((b[0], "សេឡិចទ័រ", "Selector", SKY, ts[0], -30), (b[2], "ប្រូភើធី", "Property", GOLD, ts[1], 0),
                                   (b[4], "វ៉ាល្យូ", "Value", GREEN, ts[2], 20)):
        k = come(lt, t - 0.1)
        ring(img, bx, col, k, 8)
        stem(img, bx, ly - 42, col, k)
        pair(img, (bx[0] + bx[2]) / 2 + (dx if v else 0), ly, kh, en, 52, k)
    box = (560, 690, 1360, 1000) if not v else (100, 1060, 980, 1500)
    pg = window(img, box, 1, "index.html")
    on = come(lt, ts[2] + 0.5)
    hint = come(lt, t_red, 0.4) * (1 - come(lt, t_w - 0.1, 0.4))     # the goal is shown first, then written in code
    page_text(img, pg, 110 if not v else 130, mix(INK, (225, 20, 20), max(on, hint)), 1)
    finish(img)


WAYS = [("អ៊ីនឡាញ", "Inline CSS", [("style", GOLD), ("=", SOFT), ('"…"', GREEN)], "អ៊ីនឡាញ"),
        ("អ៊ីនធើណល", "Internal CSS", [("<style>", SKY)], "អ៊ីនធើណល"), ("អ៊ិចធើណល", "External CSS", [("style.css", GREEN)], "អ៊ិចធើណល")]


def s_css_types_intro(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "របៀបប្រើ CSS ទាំងបី", "Three ways to use CSS", come(lt, 0.1))
    ts = [at("css_types_intro", w[3], dur) for w in WAYS]
    end = at("css_types_intro", "តោះ", dur)
    now = sum(lt >= t for t in ts) - 1 if lt < end else -1
    for i, (kh, en, c, _) in enumerate(WAYS):
        k, g = max(0.3 * come(lt, 0.2 + 0.15 * i), come(lt, ts[i] - 0.15)), 1.0 if i == now else 0.0
        up = 26 * (1 - k)
        if not v:
            cx, y0 = 360 + i * 600, 320 + up
            card(img, (cx - 260, y0, cx + 260, y0 + 540), k, GOLD if g else WHITE, glow=g)
            n, cc, tx, a = (cx, y0 + 90), (cx, y0 + 230), (cx, y0 + 375), "mm"
        else:
            y0 = 520 + i * 350 + up
            card(img, (70, y0, W - 70, y0 + 310), k, GOLD if g else WHITE, glow=g)
            n, cc, tx, a = (160, y0 + 155), (415, y0 + 155), (640, y0 + 115), "lm"
        shape(img, k, lambda d: d.ellipse((n[0] - 48, n[1] - 48, n[0] + 48, n[1] + 48), fill=GOLD + (255,)))
        txt(img, n, str(i + 1), 56, NAVY, k)
        code(img, cc[0], cc[1], c, 76, k, 440 if not v else 370)
        txt(img, tx, kh, 60, WHITE, k, a)
        txt(img, (tx[0], tx[1] + 82), en, 46, GOLD_HI, k, a, "Medium")
    finish(img)


def way_head(img, i, k, english=False):
    """english: only "1. Inline CSS" (lesson 1, user 2026-12-24); lesson 2 keeps Khmer + English."""
    kh, en, _, _ = WAYS[i]
    heading(img, f"{i + 1}. {en}" if english else f"{i + 1}. {kh} CSS", "" if english else en, k)


def s_inline_css(img, lt, dur):
    v, W = vert(), S.W
    n = "inline_css"
    way_head(img, 0, come(lt, 0.1), english=True)
    t0, ta, te = at(n, "វាជាការសរសេរ", dur), at(n, "អាត្រីបយូត", dur), at(n, "ខាល័រ", dur)
    tr = at(n, "ដើម្បីប្ដូរ", dur)
    k = come(lt, t0 - 0.3)
    a = [("<h1 ", SKY), ("style", GOLD), ("=", SOFT), ('"color: red;"', GREEN), (">", SKY)]
    z = [(SAMPLE, WHITE), ("</h1>", SKY)]
    if not v:
        cy = 420
        b = code(img, W / 2, cy, a + z, 78, k, W - 200)
    else:
        cy = 760
        b = code(img, W / 2, cy, a, 64, k, W - 110)
        code(img, W / 2, cy + 120, z, 64, k)
    k1, k2 = come(lt, ta - 0.1), come(lt, te - 0.1)
    ring(img, union(b[1:4]), GOLD, max(k1, k2), 9)
    u = union(b[1:4])
    ly = b[1][3] + 105 if not v else u[1] - 150            # 9:16: label above, the second code line is below
    if not v:
        stem(img, u, ly - 45, GOLD, k1)
    else:
        shape(img, k1, lambda d: d.line(((u[0] + u[2]) / 2, u[1] - 16, (u[0] + u[2]) / 2, u[1] - 52), fill=GOLD + (230,), width=4))
    pair(img, (b[1][0] + b[3][2]) / 2, ly, "អាត្រីបយ៉ូត" if v else "អាត្រីបយ៉ូត style", "The style attribute", 50, k1)
    box = (510, 680, 1410, 1000) if not v else (100, 1070, 980, 1500)
    pg = window(img, box, k, "index.html")
    page_text(img, pg, 120, mix(INK, (225, 20, 20), come(lt, tr)), k)
    finish(img)


def s_internal_css(img, lt, dur):
    v, W = vert(), S.W
    n = "internal_css"
    way_head(img, 1, 1, english=True)
    t0, tt, th = at(n, "វាជាការសរសេរ", dur), at(n, "ថេក ស្តាយ", dur), at(n, "ហេដ", dur)
    tu = at(n, "សាកសម", dur)
    A, B = ((70, 270, 1010, 940), (1100, 330, 1850, 730)) if not v else ((60, 480, 1020, 1050), (60, 1095, 1020, 1420))
    ks = come(lt, tt - 0.2)
    full = [[("<html>", SKY)], [("<head>", SKY)], [("  <style>", SKY)], rule("h1", "color", "blue", "    "), [("  </style>", SKY)], [("</head>", SKY)],
            [("<body>", SKY)], el("h1", SAMPLE, "  "), [("</body>", SKY)], [("</html>", SKY)]]
    r = editor(img, A, come(lt, t0 - 0.3), "index.html", full, 44 if not v else 40, [1, 1, ks, ks, ks, 1, 1, 1, 1, 1])
    in_style = union(r[2] + r[3] + r[4])
    ring(img, in_style, GOLD, ks, 5, 4)
    k_h = come(lt, th - 0.1)
    for row in (r[1], r[5]):
        ring(img, row[0], GREEN, k_h, 3, 4)
    p0, p1 = ((A[2] + 14, 530), (B[0] - 14, 530)) if not v else ((W / 2, A[3] + 4), (W / 2, B[1] - 4))
    if not v:
        arrow(img, p0, p1, come(lt, tt + 0.6), GOLD)
    pg = window(img, B, come(lt, t0 - 0.3), "index.html")
    page_text(img, pg, 110, mix(INK, (0, 40, 255), come(lt, tt + 1.0)), come(lt, t0 - 0.3))
    k = come(lt, tu - 0.1)
    x, y = (1140, 810) if not v else (120, 1500)
    k2 = come(lt, at(n, "សាកល្បង", dur) - 0.1)
    mark(img, x, y, True, k, 30)
    txt(img, (x + 54, y), "គេហទំព័រតូចៗ · Small websites", 40, WHITE, k, "lm")
    mark(img, x, y + 80, True, k2, 30)
    txt(img, (x + 54, y + 80), "សាកល្បងកូដ · Testing code", 40, WHITE, k2, "lm")
    finish(img)


def s_external_css(img, lt, dur):
    v, W = vert(), S.W
    n = "external_css"
    way_head(img, 2, 1, english=True)
    t0, tf, tl, th = (at(n, p, dur) for p in ("ឯកសារដាច់ដោយឡែក", "ស្តាយ ដត", "ថេក លីង", "ហេដ"))
    A, B, C = (((60, 270, 1130, 760), (60, 800, 1130, 1010), (1220, 400, 1860, 880)) if not v else
               ((60, 480, 1020, 920), (60, 950, 1020, 1160), (60, 1230, 1020, 1600)))
    kl = come(lt, tl - 0.2)
    html = [[("<head>", SKY)], [("  <link ", SKY), ("rel", GOLD), ("=", SOFT), ('"stylesheet"', GREEN)], [("        href", GOLD), ("=", SOFT), ('"style.css"', GREEN), (">", SKY)],
            [("</head>", SKY)], [("<body>", SKY)], el("h1", SAMPLE, "  "), [("</body>", SKY)]]
    r = editor(img, A, come(lt, 0.2), "index.html", html, 42 if not v else 38, [1, kl, kl, 1, 1, 1, 1])
    k = come(lt, t0 - 0.2)
    r2 = editor(img, B, k, "style.css", [rule("body", "background-color", "lightblue")], 42)
    ring(img, union(r2[0]), GOLD, come(lt, tf) * (1 - come(lt, tl - 0.4, 0.4)), 10, 4)
    ring(img, union(r[1] + r[2]), GOLD, kl, 5, 4)
    kh = come(lt, th - 0.1)
    for row in (r[0], r[3]):
        ring(img, row[0], GREEN, kh, 3, 4)
    on = come(lt, tl + 0.9)
    pg = window(img, C, come(lt, 0.2), "index.html")
    shape(img, on, lambda d: d.rounded_rectangle((pg[0] + 3, pg[1], pg[2] - 3, pg[3] - 3), 22, fill=(173, 216, 230, 255), corners=(False, False, True, True)))
    page_text(img, pg, 92 if not v else 110, INK, come(lt, 0.2))
    if not v:
        arrow(img, (A[2] + 12, 640), (C[0] - 12, 640), come(lt, tl + 0.4), GOLD)
    finish(img)


# ================================================================ best practice, summary, ending
def s_best_practice(img, lt, dur):
    v, W = vert(), S.W
    n = "best_practice"
    heading(img, "របៀបដែលគេនិយមប្រើ", "The most popular way", 1)
    t = [at(n, p, dur) for p in ("រៀបចំកូដ", "ងាយស្រួលកែប្រែ", "ទំព័រច្រើន")]
    k0 = come(lt, 0.3)
    cy = 345 if not v else 560
    ch = ease_io(seg(lt, t[1] + 0.3, t[1] + 0.8))              # one value changes -> every page follows
    val, col = ("purple", (128, 0, 128)) if ch < 0.5 else ("green", (0, 128, 0))
    cb = (W / 2 - 330, cy - 80, W / 2 + 330, cy + 80)
    card(img, cb, k0, GOLD, glow=0.8)
    txt(img, (W / 2, cy - 42), "style.css", 34, SOFT, k0, weight="Medium")
    b = code(img, W / 2, cy + 24, [("h1", SKY), (" { ", SOFT), ("color", GOLD), (": ", SOFT), (val, GREEN), ("; }", SOFT)], 46, k0)
    ring(img, b[4], GREEN, come(lt, t[1]), 6, 4)
    for i in range(3):
        k = come(lt, 0.7 + i * 0.2)
        w, h = (440, 280) if not v else (300, 290)
        cx, y0 = (W / 2 + (i - 1) * 560, 530) if not v else (W / 2 + (i - 1) * 330, 790)
        arrow(img, (W / 2 + (i - 1) * 200, cb[3] + 12), (cx, y0 - 12), come(lt, 1.1 + i * 0.2), GOLD, 5)
        pg = window(img, (cx - w / 2, y0, cx + w / 2, y0 + h), k)
        txt(img, ((pg[0] + pg[2]) / 2, pg[1] + 62), ("Home", "Lessons", "Contact")[i], 60, col, k)
        shape(img, k, lambda d: [d.rounded_rectangle((pg[0] + 40, pg[1] + 122 + j * 34, pg[2] - 40 - j * 50, pg[1] + 136 + j * 34), 7, fill=(196, 204, 218, 255)) for j in range(3)])
    for i, (kh, en) in enumerate((("កូដមានរបៀប", "Clean"), ("ងាយស្រួលកែប្រែ", "Easy to maintain"), ("ប្រើបានច្រើនទំព័រ", "Reusable"))):
        k = come(lt, t[i])
        x, y = (W / 2 + (i - 1) * 560 - 180, 905) if not v else (250, 1210 + i * 140)
        mark(img, x, y, True, k, 34)
        txt(img, (x + 56, y - 24), kh, 46, WHITE, k, "lm")
        txt(img, (x + 56, y + 34), en, 34, GOLD_HI, k, "lm", "Medium")
    finish(img)


def s_summary(img, lt, dur):
    v, W = vert(), S.W
    n = "summary"
    heading(img, "សង្ខេបមេរៀន", "Summary", 1)
    th, tc = at(n, "អេចធីអឹមអិល", dur), at(n, "ស៊ីអេសអេស", dur)
    tk = at(n, "ចំណុចសំខាន់", dur)
    ts = [at(n, w[3], dur) for w in WAYS]
    box = (80, 270, 960, 790) if not v else (120, 480, 960, 970)
    site(img, box, 1, ("", FULL), steps(lt, [tc + 0.4], 1.2))
    for i, (a, kh, en, t) in enumerate((("HTML", "រចនាសម្ព័ន្ធ", "Structure", th), ("CSS", "រូបរាងស្អាត", "Style", tc))):
        k, on = come(lt, t - 0.1), (th <= lt < tc, tc <= lt < tk)[i]
        c = (1020, 270 + i * 270, 1840, 520 + i * 270) if not v else (60 + i * 490, 1010, 530 + i * 490, 1290)
        card(img, c, k, GOLD if on else WHITE, glow=1.0 if on else 0.0)
        if not v:
            write(img, (c[0] + 190, (c[1] + c[3]) / 2), a, mono(100), (SKY, GOLD)[i], k)
            x, y = c[0] + 375, (c[1] + c[3]) / 2
            txt(img, (x, y - 34), "= " + kh, 54, WHITE, k, "lm")
            txt(img, (x, y + 42), en, 42, SOFT, k, "lm", "Medium")
        else:
            x = (c[0] + c[2]) / 2
            write(img, (x, c[1] + 75), a, mono(86), (SKY, GOLD)[i], k)
            txt(img, (x, c[1] + 165), kh, 50, WHITE, k)
            txt(img, (x, c[1] + 228), en, 38, SOFT, k, weight="Medium")
    for i, (kh, en, _, _) in enumerate(WAYS):
        k = come(lt, ts[i] - 0.1)
        w = 560 if not v else 310
        cx, y0 = (W / 2 + (i - 1) * 600, 840) if not v else (W / 2 + (i - 1) * 325, 1330)
        h = 170 if not v else 270
        card(img, (cx - w / 2, y0, cx + w / 2, y0 + h), k, GOLD, glow=0.5)
        nx, ny = (cx - 200, y0 + 85) if not v else (cx, y0 + 58)
        shape(img, k, lambda d: d.ellipse((nx - 38, ny - 38, nx + 38, ny + 38), fill=GOLD + (255,)))
        txt(img, (nx, ny), str(i + 1), 46, NAVY, k)
        tx, ty, a = (cx - 130, y0 + 58, "lm") if not v else (cx, y0 + 145, "mm")
        txt(img, (tx, ty), kh, 50, WHITE, k, a)
        txt(img, (tx, ty + 62), en, 38, GOLD_HI, k, a, "Medium")
    finish(img)


def s_outro(img, lt, dur):
    v, W = vert(), S.W
    n = "outro"
    t_p, t_b, t_e = at(n, "សូមកុំភ្លេច", dur), at(n, "ជួបគ្នា", dur), dur - 2.9
    out = 1 - come(lt, t_e, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        ks = come(lt, at(n, "ស៊ីអេសអេស សេឡិចទ័រ", dur) - 0.2) * out
        kp, kb = come(lt, t_p) * out, come(lt, t_b) * out
        txt(img, (W / 2, 110 if not v else 330), "មេរៀនបន្ទាប់ · Next lesson", 56, SOFT, k)
        txt(img, (W / 2, 215 if not v else 445), "CSS Selectors", 110, GOLD_HI, ks)
        if not v:
            person(img, 330, 560, 120, k, lt, wave=lt > t_b)
            laptop(img, (980, 340, 1660, 750), k)
            tag_pill(img, 1320, 890, "អនុវត្តកូដដោយខ្លួនឯង · Practice!", 42, GREEN, kp)
            bx, by = 330, 960
        else:
            laptop(img, (190, 580, 890, 1010), k)
            tag_pill(img, W / 2, 1150, "អនុវត្តកូដដោយខ្លួនឯង · Practice!", 46, GREEN, kp)
            person(img, 270, 1375, 84, k, lt, wave=lt > t_b)
            bx, by = 760, 1400
        pop = 1 + 0.05 * math.sin(lt * 5)
        for i, (s, col) in enumerate((("Subscribe", RED), ("Follow", LINK))):
            x, y = (bx - 140 + i * 280, by) if not v else (bx, by + i * 120)
            tag_pill(img, x, y, s, int(40 * pop), col, kb, WHITE)
    k2 = come(lt, t_e + 0.4)
    if k2 > 0:
        c = 400 if not v else 760
        lay = light_layer(img)
        ImageDraw.Draw(lay).ellipse((W / 2 - 190, c - 190, W / 2 + 190, c + 190), fill=GOLD + (150,))
        bloom(img, lay, 60, 0.6 * k2)
        T.paste_center(img, logo(330), W / 2, c, 0.75 + 0.25 * clamp01(spring(lt - t_e - 0.4)), k2)
        txt(img, (W / 2, c + 260), "Seksaa Tech", 96, WHITE, k2)
        txt(img, (W / 2, c + 365), "សូមអរគុណ!", 60, GOLD_HI, k2)
    finish(img)


SCENES = {k[2:]: f for k, f in list(globals().items()) if k.startswith("s_") and callable(f)}
OWN_KEYWORDS = set(SCENES)
