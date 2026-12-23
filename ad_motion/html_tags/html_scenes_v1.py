"""HTML Tags and Elements (Lesson 2, Seksaa Tech): motion style 1 `clean` in the Seksaa Tech navy + gold.
Scenes fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16), one scene per script line.
at(scene, phrase, dur) = when the voice reaches that phrase (its place in the line), so highlights follow the VO.
Code colours: tag = blue, attribute = gold, value = green, content = white.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, text_w  # noqa: E402
import clean_theme as T  # noqa: E402
from clean_theme import WHITE, ease_out, ease_io, spring, seg, bloom, light_layer  # noqa: E402

NAVY, GOLD, GOLD_HI = (8, 43, 81), (233, 162, 48), (255, 214, 130)      # logo colours
SKY, SOFT, GREEN, RED = (120, 185, 255), (176, 196, 224), (110, 225, 155), (245, 105, 105)
INK, LINK = (28, 36, 52), (20, 90, 210)                                 # text / link on a white web page
T.BG_TOP, T.BG_DEEP = (14, 56, 104), (3, 12, 26)
LEAD, PAD = 0.5, 0.7             # same as the engine: silence before the first line / after every line
VO = {l["scene"]: l for l in json.loads((D / "script_v1.json").read_text(encoding="utf-8"))}
NOTES = []                       # (text, box, alpha) of everything written in the last frame: read by the tests
CUES = set()                     # (scene, phrase) used: read by the tests


def vert():
    return S.H > S.W


def background(t):
    """Brand-navy clean background: one blue and one faint gold light drifting."""
    W, H = S.W, S.H
    img = T._base(W, H).copy()
    for i, (fx, fy, r, col, a) in enumerate(((0.2, 0.18, 640, (40, 90, 170), 0.34), (0.84, 0.8, 680, (150, 100, 30), 0.22))):
        S.add_glow(img, (fx * W + 70 * math.sin(t * 0.13 + i * 2.1), fy * H + 50 * math.cos(t * 0.11 + i)), r, col, a)
    return img


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, first = VO[scene]["vo"], VO[scene]["id"] == "00"
    lead = LEAD if first else 0.0
    return lead + vo.index(phrase) / len(vo) * max(0.5, dur - lead - PAD)


def come(lt, t0, d=0.5):
    return ease_out(seg(lt, t0, t0 + d))


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=64)
def mono(size):
    """DejaVu Sans Mono Bold from matplotlib (in requirements.txt): the same code font on Mac, Linux and Windows."""
    import matplotlib
    return ImageFont.truetype(str(pathlib.Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSansMono-Bold.ttf"), int(size))


def write(img, xy, s, f, fill=WHITE, k=1.0, anchor="mm", rise=18):
    """Text that fades in, rising and sharpening, as k goes 0 -> 1."""
    if k <= 0:
        return
    x, y = xy[0], xy[1] + rise * (1 - k)
    b = ImageDraw.Draw(img).textbbox((x, y), s, font=f, anchor=anchor)
    m = 24
    w, h = int(b[2] - b[0]) + 2 * m, int(b[3] - b[1]) + 2 * m
    ox, oy = int(b[0]) - m, int(b[1]) - m
    lay = Image.new("RGBA", (w, h), tuple(fill[:3]) + (0,))
    ImageDraw.Draw(lay).text((x - ox, y - oy), s, font=f, fill=tuple(fill[:3]) + (255,), anchor=anchor)
    if k < 1:
        lay = lay.filter(ImageFilter.GaussianBlur(7 * (1 - k)))
    full = light_layer(img)
    full.paste(lay, (ox, oy))
    paste_alpha(img, full, (0, 0), k)
    NOTES.append((s, tuple(b), k))


def txt(img, xy, s, size, fill=WHITE, k=1.0, anchor="mm", weight="Bold"):
    write(img, xy, s, font(size, weight), fill, k, anchor)


def pair(img, cx, y, kh, en, size, k, col=WHITE, clamp=True):
    """Khmer label with the English term under it, kept inside the canvas."""
    if k <= 0:
        return
    fk, fe = font(size), font(int(size * 0.68), "Medium")
    if clamp:
        half = max(text_w(kh, fk), text_w(en, fe)) / 2 + 56
        cx = min(max(cx, half), S.W - half)
    write(img, (cx, y), kh, fk, col, k)
    write(img, (cx, y + size * 1.2), en, fe, SOFT, k)


def heading(img, kh, en, k=1.0):
    y, sz = (120, 70) if not vert() else (330, 74)
    txt(img, (S.W / 2, y), kh, sz, WHITE, k)
    txt(img, (S.W / 2, y + sz * 1.08), en, int(sz * 0.55), GOLD_HI, k, weight="Medium")


# ---------------------------------------------------------------- shapes
def shape(img, k, draw):
    """Draw half-transparent shapes on their own layer (never straight on the frame)."""
    if k <= 0:
        return
    lay = light_layer(img)
    draw(ImageDraw.Draw(lay))
    paste_alpha(img, lay, (0, 0), clamp01(k))


def card(img, box, k, edge=(255, 255, 255), r=34, fill=22, glow=0.0):
    if k <= 0:
        return
    if glow > 0:
        lay = light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=tuple(edge) + (120,))
        bloom(img, lay, 34, 0.2 * glow * k)
    shape(img, k, lambda d: d.rounded_rectangle(box, r, fill=(255, 255, 255, fill), outline=tuple(edge) + (110 + int(120 * clamp01(glow)),),
                                               width=3))


def ring(img, box, col, k, pad=14, w=5):
    """Highlight around a piece of code."""
    x0, y0, x1, y1 = box
    p = pad + 16 * (1 - clamp01(k))
    b = (x0 - p, y0 - p, x1 + p, y1 + p)
    shape(img, k, lambda d: d.rounded_rectangle(b, 18, fill=tuple(col) + (22,), outline=tuple(col) + (255,), width=w))


def stem(img, box, y1, col, k):
    """Short line from under a highlight to its label."""
    x, y0 = (box[0] + box[2]) / 2, box[3] + 16
    shape(img, k, lambda d: d.line((x, y0, x, y0 + (y1 - y0) * clamp01(k)), fill=tuple(col) + (230,), width=4))


def arrow(img, p0, p1, k, col=SKY, w=7):
    if k <= 0:
        return
    x0, y0 = p0
    x1, y1 = x0 + (p1[0] - x0) * k, y0 + (p1[1] - y0) * k
    an, s = math.atan2(p1[1] - y0, p1[0] - x0), 26

    def d_(d):
        d.line((x0, y0, x1 - s * 0.6 * math.cos(an), y1 - s * 0.6 * math.sin(an)), fill=tuple(col) + (255,), width=w)
        d.polygon([(x1, y1)] + [(x1 - s * math.cos(an + q), y1 - s * math.sin(an + q)) for q in (-0.5, 0.5)], fill=tuple(col) + (255,))
    shape(img, min(1, k * 3), d_)


def mark(img, x, y, ok, k, r=30):
    """Green tick or red cross."""
    col = GREEN if ok else RED
    r = r * (0.7 + 0.3 * clamp01(k))

    def d_(d):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
        w = max(4, int(r * 0.22))
        if ok:
            d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=NAVY + (255,), width=w, joint="curve")
        else:
            o = r * 0.38
            d.line((x - o, y - o, x + o, y + o), fill=WHITE + (255,), width=w)
            d.line((x - o, y + o, x + o, y - o), fill=WHITE + (255,), width=w)
    shape(img, k, d_)


# ---------------------------------------------------------------- code + browser
def code_size(s, size, maxw):
    return int(min(size, size * maxw / max(1, text_w(s, mono(size)))))


def code(img, cx, cy, parts, size, k=1.0, maxw=None, glow=0.0):
    """One line of code centred on (cx, cy). parts = [(text, colour)] -> [box of each part]."""
    s = "".join(p for p, _ in parts)
    size = code_size(s, size, maxw or S.W - 120)
    f = mono(size)
    x, boxes = cx - text_w(s, f) / 2, []
    if glow > 0 and k > 0:
        lay = light_layer(img)
        ImageDraw.Draw(lay).text((x, cy), s, font=f, fill=SKY + (255,), anchor="lm")
        bloom(img, lay, 26, glow * k)
    for p, col in parts:
        w = text_w(p, f)
        if p.strip():
            write(img, (x, cy), p, f, col, k, "lm")
        boxes.append((x, cy - size * 0.62, x + w, cy + size * 0.62))
        x += w
    return boxes


def union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def window(img, box, k, url=None, page=True):
    """Browser window (page=True, white page) or code editor (dark). Returns the box under the top bar."""
    x0, y0, x1, y1 = box
    bar = 62

    def d_(d):
        d.rounded_rectangle(box, 26, fill=(250, 251, 254, 255) if page else (7, 18, 34, 245), outline=(150, 180, 220, 255), width=2)
        d.rounded_rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + bar), 25, fill=(222, 229, 240, 255) if page else (18, 38, 66, 255))
        d.rectangle((x0 + 2, y0 + bar - 26, x1 - 2, y0 + bar), fill=(222, 229, 240, 255) if page else (18, 38, 66, 255))
        for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            d.ellipse((x0 + 24 + i * 30, y0 + 22, x0 + 42 + i * 30, y0 + 40), fill=c + (255,))
        if page:
            d.rounded_rectangle((x0 + 130, y0 + 12, x1 - 24, y0 + bar - 12), 19, fill=(255, 255, 255, 255))
    shape(img, k, d_)
    if url:
        txt(img, (x0 + 152, y0 + bar / 2), url, 24, (80, 92, 112), k, "lm", "Medium")
    return (x0, y0 + bar, x1, y1)


P_ = [("<p>", SKY), ("This is a paragraph", WHITE), ("</p>", SKY)]
A_ = [("<", SKY), ("a ", SKY), ("href", GOLD), ("=", SOFT), ('"https://seksaatech.com"', GREEN), (">", SKY)]


@functools.lru_cache(maxsize=8)
def logo(h):
    return S.logo_badge(int(h))


def brand_corner(img, a=1.0):
    """Drawn once on the finished frame by the renderer (R.OVERLAY), never inside a scene."""
    x, y, h = (S.W - 76, 76, 76) if not vert() else (S.W - 96, 218, 92)
    T.paste_center(img, logo(h), x, y, 1.0, a)


def finish(img):
    T.vignette(img)


# ================================================================ 00-01 intro
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in); the brackets open slowly around HTML."""
    v = vert()
    W, cy = S.W, 440 if not v else 780
    size = 230 if not v else 210
    gap = 24 + 34 * ease_io(seg(lt, 0, dur))
    b = code(img, W / 2, cy, [("HTML", WHITE)], size, 1.0, glow=0.55)[0]
    write(img, (b[0] - gap, cy), "<", mono(size), GOLD, 1, "rm")
    write(img, (b[2] + gap, cy), ">", mono(size), GOLD, 1, "lm")
    txt(img, (W / 2, cy + 230), "Tags and Elements", 92 if not v else 96, WHITE)
    y = cy - 240
    shape(img, 1, lambda d: d.rounded_rectangle((W / 2 - 170, y - 44, W / 2 + 170, y + 44), 44, fill=GOLD + (255,)))
    txt(img, (W / 2, y), "មេរៀនទី ២", 50, NAVY)
    txt(img, (W / 2, cy + 350), "Lesson 2", 44, SOFT, weight="Medium")
    finish(img)


CARDS = [("ថេក", "Tag", [("<p>", SKY)]), ("អេលឺមិន", "Element", [("<p>", SKY), ("Hi", WHITE), ("</p>", SKY)]),
         ("អាទ្រីប៊ីត", "Attribute", [("href", GOLD), ("=", SOFT), ('"…"', GREEN)])]


def three_cards(img, ks, glows, lines=None):
    """Tag / Element / Attribute cards: a row in 16:9, a column in 9:16. lines = short definition per card."""
    v, W = vert(), S.W
    for i, (kh, en, c) in enumerate(CARDS):
        k, g = ks[i], glows[i]
        if k <= 0:
            continue
        up = 26 * (1 - k)
        if not v:
            cx, w, y0, y1 = 360 + i * 600, 520, 300 + up, 850 + up
            card(img, (cx - w / 2, y0, cx + w / 2, y1), k, GOLD if g > 0 else WHITE, glow=g)
            code(img, cx, y0 + 130, c, 76, k, w - 70)
            txt(img, (cx, y0 + 275), kh, 62, WHITE, k)
            txt(img, (cx, y0 + 350), en, 42, GOLD_HI, k, weight="Medium")
            if lines:
                for j, s in enumerate(lines[i]):
                    txt(img, (cx, y0 + 430 + j * 58), s, 38, SOFT, k, weight="Medium")
        else:
            y0, h = 520 + i * 350 + up, 310
            card(img, (70, y0, W - 70, y0 + h), k, GOLD if g > 0 else WHITE, glow=g)
            code(img, 300, y0 + h / 2, c, 80, k, 370)
            x = 540
            top = y0 + (h / 2 - 40 if not lines else 66)
            txt(img, (x, top), kh, 60, WHITE, k, "lm")
            txt(img, (x, top + 72), en, 42, GOLD_HI, k, "lm", "Medium")
            if lines:
                for j, s in enumerate(lines[i]):
                    txt(img, (x, top + 138 + j * 52), s, 38, SOFT, k, "lm", "Medium")


def s_topics(img, lt, dur):
    t = [at("topics", p, dur) for p in ("ថេក", "អេលឺមិន", "អាទ្រីប៊ីត")]
    heading(img, "ថ្ងៃនេះយើងរៀនអ្វី?", "In this lesson", come(lt, 0.1))
    ks = [come(lt, x - 0.15) for x in t]
    now = sum(lt >= x for x in t) - 1
    three_cards(img, ks, [1.0 if i == now and lt < t[2] + 1.6 else 0.0 for i in range(3)])
    finish(img)


# ================================================================ 02-03 tag
def big_tag(img, cx, cy, size, k_br, k_p, k_glow=0.5):
    """< > first, close together; they open and the p lands between them."""
    f = mono(size)
    w = text_w("p", f)
    half = w * (0.12 + 0.42 * ease_io(k_p))
    lay = light_layer(img)
    ImageDraw.Draw(lay).ellipse((cx - size, cy - size * 0.6, cx + size, cy + size * 0.6), fill=SKY + (70,))
    bloom(img, lay, 60, k_glow * k_br)
    write(img, (cx - half, cy), "<", f, SKY, k_br, "rm")
    write(img, (cx + half, cy), ">", f, SKY, k_br, "lm")
    write(img, (cx, cy), "p", f, WHITE, k_p, "mm", rise=60)


def s_tag(img, lt, dur):
    v, W = vert(), S.W
    t_br, t_b = at("tag", "អេងហ្គល", dur), at("tag", "ប្រោស័រ", dur)
    t_c = at("tag", "មាតិកា", dur)
    heading(img, "ថេក ជាអ្វី?", "What is a tag?", come(lt, 0.1))
    k_b = come(lt, t_b - 0.2)
    cx = W / 2 - (430 * ease_io(k_b) if not v else 0)
    cy = 520 if not v else 720
    big_tag(img, cx, cy, 300 if not v else 320, come(lt, 0.7), come(lt, t_c - 0.1, 0.6))
    pair(img, cx, cy + (240 if not v else 230), "សញ្ញា < >", "Angle brackets", 54, come(lt, t_br - 0.1) if lt < t_br + 9 else 1)
    if k_b > 0:
        box = (1040, 330, 1740, 800) if not v else (140, 1170, W - 140, 1560)
        pg = window(img, box, k_b)
        p0, p1 = ((cx + 260, cy), (box[0] - 24, cy)) if not v else ((W / 2, 1050), (W / 2, box[1] - 14))
        arrow(img, p0, p1, come(lt, t_b, 0.5), GOLD)
        mx, my = (pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2
        txt(img, (mx, my - 46), "ប្រោស័រ", 60, INK, k_b)
        txt(img, (mx, my + 36), "Browser", 42, (90, 104, 128), k_b, weight="Medium")
    finish(img)


def s_tag_p(img, lt, dur):
    v, W = vert(), S.W
    t = at("tag_p", "កថាខណ្ឌ", dur)
    heading(img, "ថេក សម្រាប់កថាខណ្ឌ", "The paragraph tag", 1)
    cx, cy = (530, 520) if not v else (W / 2, 720)
    big_tag(img, cx, cy, 300 if not v else 320, 1, 1)
    pair(img, cx, cy + (240 if not v else 230), "ថេក p", "p = paragraph", 54, come(lt, 0.3))
    box = (1040, 330, 1740, 800) if not v else (140, 1170, W - 140, 1560)
    pg = window(img, box, 1)
    p0, p1 = ((cx + 260, cy), (box[0] - 24, cy)) if not v else ((W / 2, 1050), (W / 2, box[1] - 14))
    arrow(img, p0, p1, 1, GOLD)
    x, y = pg[0] + 60, pg[1] + 90
    n = clamp01((lt - t + 0.5) / 0.9)
    for i, s in enumerate(("This is a paragraph.", "It is a block of text", "on a web page.")):
        txt(img, (x, y + i * 72), s, 46, INK, ease_out(clamp01(n * 3 - i)), "lm", "Medium")
    finish(img)


# ================================================================ 04-06 two types of tags
def halves():
    return ((70, 270, 940, 960), (980, 270, 1850, 960)) if not vert() else ((60, 480, 1020, 950), (60, 990, 1020, 1600))


def type_head(img, box, n, kh, en, k, on):
    x0, y0, x1, _ = box
    card(img, box, k, GOLD if on else WHITE, glow=1.0 if on else 0.0, fill=26 if on else 12)
    col = GOLD if on else (90, 118, 156)
    shape(img, k, lambda d: d.ellipse((x0 + 36, y0 + 36, x0 + 108, y0 + 108), fill=col + (255,)))
    txt(img, (x0 + 72, y0 + 72), n, 44, NAVY, k)
    txt(img, (x0 + 136, y0 + 54), kh, 50, WHITE if on else SOFT, k, "lm")
    txt(img, (x0 + 136, y0 + 112), en, 34, GOLD_HI if on else SOFT, k, "lm", "Medium")


def paired_body(img, box, ks, on=True):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * (0.5 if not vert() else 0.47)
    b = code(img, cx, cy, [("<p>", SKY), (" … ", WHITE), ("</p>", SKY)], 92, ks[0], x1 - x0 - 120)
    for bx, kh, en, k in ((b[0], "ថេកបើក", "Opening tag", ks[1]), (b[2], "ថេកបិទ", "Closing tag", ks[2])):
        ring(img, bx, GOLD, k, 10)
        ly = bx[3] + (120 if not vert() else 82)
        stem(img, bx, ly - 40, GOLD, k)
        pair(img, (bx[0] + bx[2]) / 2 + (-34 if bx is b[0] else 34), ly, kh, en, 46, k, clamp=False)


def s_paired(img, lt, dur):
    L, Rr = halves()
    heading(img, "ថេក មានពីរប្រភេទ", "Two types of tags", come(lt, 0.1))
    k1 = come(lt, at("paired", "ពីរប្រភេទ", dur))
    t = at("paired", "ប្រភេទទីមួយ", dur)
    on = lt >= t
    type_head(img, L, "1", "ថេកជាគូ", "Paired (container) tags", k1, on)
    type_head(img, Rr, "2", "ថេកទទេ", "Empty (self-closing) tags", k1, False)
    paired_body(img, L, (come(lt, t + 0.2), come(lt, at("paired", "ថេកបើក", dur)), come(lt, at("paired", "ថេកបិទ", dur))))
    finish(img)


def s_paired_ex(img, lt, dur):
    v, W = vert(), S.W
    t1, t2 = at("paired_ex", "អេចមួយ", dur), at("paired_ex", "ភី", dur)
    r1, r2 = at("paired_ex", "វែលខាំ", dur), at("paired_ex", "សិក្សាថិច", dur)
    heading(img, "ឧទាហរណ៍ ថេកជាគូ", "Paired tags: example", 1)
    e, b = ((90, 320, 990, 800), (1130, 320, 1830, 800)) if not v else ((60, 520, 1020, 950), (60, 1100, 1020, 1560))
    ke = come(lt, 0.0, 0.4)
    ed, pg = window(img, e, ke, page=False), window(img, b, ke)
    ex, ey = (ed[0] + ed[2]) / 2, (ed[1] + ed[3]) / 2
    l1 = code(img, ex, ey - 75, [("<h1>", SKY), ("Welcome", WHITE), ("</h1>", SKY)], 68, come(lt, t1 - 0.2), 800)
    l2 = code(img, ex, ey + 75, [("<p>", SKY), ("SeksaaTech", WHITE), ("</p>", SKY)], 68, come(lt, t2 - 0.2), 800)
    ring(img, union(l1), GOLD, come(lt, t1) * (1 - come(lt, t2 - 0.3, 0.3)), 8)
    ring(img, union(l2), GOLD, come(lt, t2), 8)
    p0, p1 = ((e[2] + 16, 560), (b[0] - 16, 560)) if not v else ((W / 2, e[3] + 16), (W / 2, b[1] - 16))
    arrow(img, p0, p1, come(lt, r1 - 0.3), GOLD)
    txt(img, (pg[0] + 60, pg[1] + 130), "Welcome", 92, INK, come(lt, r1), "lm")
    txt(img, (pg[0] + 60, pg[1] + 260), "SeksaaTech", 48, INK, come(lt, r2), "lm", "Medium")
    finish(img)


EMPTY = [("<br>", "ចុះបន្ទាត់", "Line break", "ប៊ីអរ"), ("<hr>", "បន្ទាត់ផ្ដេក", "Horizontal line", "អេចអរ"),
         ("<img>", "រូបភាព", "Image", "អាយអឹមជី")]


def picto(img, kind, cx, cy, k):
    def d_(d):
        c = SKY + (255,)
        if kind == "<br>":
            d.line([(cx + 34, cy - 26), (cx + 34, cy + 10), (cx - 26, cy + 10)], fill=c, width=7, joint="curve")
            d.polygon([(cx - 44, cy + 10), (cx - 20, cy - 8), (cx - 20, cy + 28)], fill=c)
        elif kind == "<hr>":
            for y, w in ((-26, 5), (26, 5)):
                d.line((cx - 40, cy + y, cx + 40, cy + y), fill=SOFT + (150,), width=w)
            d.line((cx - 48, cy, cx + 48, cy), fill=c, width=9)
        else:
            d.rounded_rectangle((cx - 48, cy - 36, cx + 48, cy + 36), 10, outline=c, width=6)
            d.ellipse((cx + 10, cy - 22, cx + 28, cy - 4), fill=GOLD + (255,))
            d.polygon([(cx - 38, cy + 26), (cx - 10, cy - 12), (cx + 12, cy + 12), (cx + 22, cy + 2), (cx + 38, cy + 26)], fill=c)
    shape(img, k, d_)


def s_empty(img, lt, dur):
    v = vert()
    L, Rr = halves()
    heading(img, "ថេក មានពីរប្រភេទ", "Two types of tags", 1)
    type_head(img, L, "1", "ថេកជាគូ", "Paired (container) tags", 1, False)
    paired_body(img, L, (1, 0, 0))
    type_head(img, Rr, "2", "ថេកទទេ", "Empty (self-closing) tags", 1, True)
    x0, y0, x1, y1 = Rr
    top, step = y0 + (225 if not v else 205), 135 if not v else 120
    for i, (tag, kh, en, cue) in enumerate(EMPTY):
        k, y = come(lt, at("empty", cue, dur) - 0.1), top + i * step
        f = mono(66 if not v else 60)
        write(img, (x0 + 60, y), tag, f, SKY, k, "lm")
        picto(img, tag, x0 + 370, y, k)
        txt(img, (x0 + 460, y - 24), kh, 42 if not v else 40, WHITE, k, "lm")
        txt(img, (x0 + 460, y + 28), en, 30, SOFT, k, "lm", "Medium")
    k = come(lt, at("empty", "មិនមានថេកបិទ", dur))
    yb = y1 - (68 if not v else 62)
    mark(img, x0 + 90, yb, False, k, 26)
    txt(img, (x0 + 136, yb), "មិនមានថេកបិទ · No closing tag", 36, WHITE, k, "lm")
    finish(img)


# ================================================================ 07-10 element
def s_element(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "អេលឺមិន ជាអ្វី?", "What is an element?", come(lt, 0.1))
    items = [("<p>", SKY, "ថេកបើក", "Opening tag", "ថេកបើក"), ("Text", WHITE, "មាតិកា", "Content", "មាតិកា"),
             ("</p>", SKY, "ថេកបិទ", "Closing tag", "ថេកបិទ")]
    ts = [at("element", c, dur) for *_, c in items]
    k0 = come(lt, 0.4) * (1 - come(lt, ts[0] - 0.55, 0.4))       # the finished element first, then its parts
    if k0 > 0:
        cy = 520 if not v else 820
        b = union(code(img, W / 2, cy, P_, 96, k0, W - (300 if not v else 210), glow=0.3))
        ring(img, b, GOLD, k0, 40 if not v else 26)
        pair(img, W / 2, b[3] + 150, "អេលឺមិន", "Element", 72, k0, GOLD_HI)
    for i, (c, col, kh, en, _) in enumerate(items):
        k = come(lt, ts[i] - 0.15)
        if not v:
            cx, cy, w, h = 400 + i * 560, 510, 440, 380
        else:
            cx, cy, w, h = W / 2, 610 + i * 275, 860, 215
        card(img, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), k, col, glow=0.5)
        if not v:
            code(img, cx, cy - 70, [(c, col)], 100, k)
            pair(img, cx, cy + 62, kh, en, 52, k)
        else:
            code(img, cx - 215, cy, [(c, col)], 96, k)
            pair(img, cx + 200, cy - 28, kh, en, 54, k)
        if i < 2:
            px, py = (cx + 280, cy) if not v else (cx, cy + 137)
            txt(img, (px, py), "+", 80 if not v else 64, GOLD, come(lt, ts[i + 1] - 0.2))
    k = come(lt, ts[2] + 0.6)
    y = 860 if not v else 1430
    shape(img, k, lambda d: d.rounded_rectangle((W / 2 - 330, y - 62, W / 2 + 330, y + 62), 62, fill=GOLD + (255,)))
    txt(img, (W / 2, y), "= អេលឺមិន · Element", 54, NAVY, k)
    finish(img)


def p_line(img, k=1.0):
    cy = 480 if not vert() else 820
    return code(img, S.W / 2, cy, P_, 96, k, S.W - (200 if not vert() else 210), glow=0.3)


PARTS = [("ថេកបើក", "Opening tag", GOLD, "ខាងដើម"), ("មាតិកា", "Content", GREEN, "ចំកណ្ដាល"), ("ថេកបិទ", "Closing tag", GOLD, "ស្លាស")]


def s_parts(img, lt, dur):
    heading(img, "ផ្នែកទាំងបី", "The three parts", come(lt, 0.0, 0.4))
    b = p_line(img, come(lt, 0.1))
    ly = b[0][3] + (170 if not vert() else 190)
    for bx, (kh, en, col, cue) in zip(b, PARTS):
        k = come(lt, at("parts", cue, dur) - 0.1)
        ring(img, bx, col, k, 6)
        stem(img, bx, ly - 50, col, k)
        pair(img, (bx[0] + bx[2]) / 2, ly, kh, en, 54, k)
    k = come(lt, at("parts", "ស្លាស", dur) + 0.3)
    y = 905 if not vert() else 1330
    code(img, S.W / 2 - 150, y, [("<", SKY), ("/", GOLD), ("p>", SKY)], 80, k)
    txt(img, (S.W / 2 + 10, y), "/ = Slash", 50, GOLD_HI, k, "lm", "Medium")
    finish(img)


def s_whole(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "អេលឺមិនមួយពេញ", "One complete element", 1)
    b = p_line(img)
    fade = 1 - come(lt, 0.2, 0.8)
    for bx, (_, _, col, _) in zip(b, PARTS):
        ring(img, bx, col, fade, 6)
    x0, y0, x1, y1 = union(b)
    px, py = (54, 54) if not v else (26, 60)
    x0, y0, x1, y1 = x0 - px, y0 - py, x1 + px, y1 + py
    p = ease_io(seg(lt, 0.5, max(1.4, at("whole", "បង្កើតបាន", dur))))
    # border drawn all the way round
    pts, per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 2 * (x1 - x0 + y1 - y0)
    left, path = per * p, [pts[0]]
    for a, c in zip(pts, pts[1:]):
        n = math.hypot(c[0] - a[0], c[1] - a[1])
        if left <= 0:
            break
        f = min(1, left / n)
        path.append((a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f))
        left -= n
    lay = light_layer(img)
    ImageDraw.Draw(lay).line(path, fill=GOLD + (255,), width=8, joint="curve")
    bloom(img, lay, 18, 0.8)
    img.alpha_composite(lay)
    k = come(lt, at("whole", "អេលឺមិនកថាខណ្ឌ", dur) - 0.1)
    pair(img, W / 2, y1 + (120 if not v else 130), "អេលឺមិនកថាខណ្ឌ", "Paragraph element", 72, k, GOLD_HI)
    finish(img)


def s_void(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "ថេកទទេ ក៏ជាអេលឺមិន", "Empty tags are elements too", come(lt, 0.1))
    cx, cy = (560, 550) if not v else (W / 2, 720)
    k = come(lt, 0.2)
    b = code(img, cx, cy, [("<br>", SKY)], 200 if not v else 190, k, glow=0.4)[0]
    ke = come(lt, at("void", "អេលឺមិន", dur) - 0.1)
    ring(img, b, GOLD, ke, 44, 7)
    pair(img, cx, b[3] + 120, "អេលឺមិន", "Element", 60, ke, GOLD_HI)
    x, y = (1060, 400) if not v else (170, 1180)
    rows = [(True, "ជាអេលឺមិន", "It is an element", "អេលឺមិន"), (False, "មិនមានមាតិកា", "No content", "មាតិកា"),
            (False, "មិនមានថេកបិទ", "No closing tag", "ថេកបិទ")]
    for i, (ok, kh, en, cue) in enumerate(rows):
        kr, yy = come(lt, at("void", cue, dur)), y + i * 155
        mark(img, x + 30, yy, ok, kr, 36)
        txt(img, (x + 100, yy - 26), kh, 54, WHITE, kr, "lm")
        txt(img, (x + 100, yy + 38), en, 36, SOFT, kr, "lm", "Medium")
    finish(img)


# ================================================================ 11-13 attribute
def s_attr(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "អាទ្រីប៊ីត ជាអ្វី?", "What is an attribute?", come(lt, 0.1))
    cy = 490 if not v else 790
    k1, k2 = come(lt, 0.4), come(lt, at("attr", "ព័ត៌មានបន្ថែម", dur) - 0.2)
    b = code(img, W / 2, cy, [("<tag ", SKY), ('name="value"', (0, 0, 0)), (">", SKY)], 118, 0, W - (240 if not v else 110))
    f = mono(code_size('<tag name="value">', 118, W - (240 if not v else 110)))
    write(img, (b[0][0], cy), "<tag", f, SKY, k1, "lm")
    write(img, (b[2][0], cy), ">", f, SKY, k1, "lm")
    x = b[1][0]
    for s, col in (("name", GOLD), ("=", SOFT), ('"value"', GREEN)):
        write(img, (x, cy), s, f, col, k2, "lm", rise=-60)
        x += text_w(s, f)
    ring(img, b[1], GOLD, k2, 8)
    ly = b[1][3] + (140 if not v else 150)
    stem(img, b[1], ly - 48, GOLD, k2)
    pair(img, (b[1][0] + b[1][2]) / 2, ly, "អាទ្រីប៊ីត", "Attribute = extra information", 62, k2, GOLD_HI)
    k3 = come(lt, at("attr", "ថេកបើក", dur) - 0.2)
    x0, y0, x1, y1 = union(b)
    yb = y0 - 34
    shape(img, k3, lambda d: d.line([(x0 - 6, y0 - 8), (x0 - 6, yb), (x1 + 6, yb), (x1 + 6, y0 - 8)], fill=SKY + (255,), width=5, joint="curve"))
    y = 885 if not v else 1330
    mark(img, W / 2 - (360 if not v else 380), y, True, k3, 34)
    txt(img, (W / 2 - (300 if not v else 320), y), "សរសេរនៅក្នុងថេកបើក", 50, WHITE, k3, "lm")
    txt(img, (W / 2 - (300 if not v else 320), y + 66), "Inside the opening tag", 36, SOFT, k3, "lm", "Medium")
    finish(img)


def a_lines(img, k=1.0):
    """<a href="https://seksaatech.com">Seksaa</a>: one line in 16:9, two in 9:16."""
    W = S.W
    end = [("Seksaa", WHITE), ("</a>", SKY)]
    if not vert():
        return code(img, W / 2, 540, A_ + end, 72, k, W - 160)
    return code(img, W / 2, 740, A_, 60, k, W - 90) + code(img, W / 2, 850, end, 60, k)


def s_href(img, lt, dur):
    v = vert()
    heading(img, "ថេក a និង href", "The anchor tag and href", come(lt, 0.0, 0.4))
    b = a_lines(img, come(lt, 0.1))
    t = [at("href", p, dur) for p in ("អែងខ័រ", "អេចរេហ្វ", "តំណភ្ជាប់")]
    y0 = b[0][3]
    ly = y0 + (190 if not v else 300)
    items = [((b[0][0], b[0][1], b[1][2] - (b[1][2] - b[1][0]) / 2, b[0][3]), "អែងខ័រ", "Anchor tag", SKY, 0),
             (b[2], "អាទ្រីប៊ីត", "Attribute", GOLD, 1), (b[4], "តំណភ្ជាប់", "Link address (URL)", GREEN, 2)]
    for bx, kh, en, col, i in items:
        k = come(lt, t[i] - 0.1)
        ring(img, bx, col, k, 7, 4)
        if not v:                              # the first label goes above: <a and href are close together
            if i == 0:
                shape(img, k, lambda d: d.line(((bx[0] + bx[2]) / 2, bx[1] - 16, (bx[0] + bx[2]) / 2, bx[1] - 60), fill=col + (230,), width=4))
                pair(img, (bx[0] + bx[2]) / 2, bx[1] - 150, kh, en, 52, k)
            else:
                stem(img, bx, ly - 50, col, k)
                pair(img, (bx[0] + bx[2]) / 2, ly, kh, en, 52, k)
        else:                                  # 9:16: a list under the code, one colour per part
            y = 1060 + i * 170
            shape(img, k, lambda d: d.rounded_rectangle((130, y - 52, 144, y + 62), 7, fill=col + (255,)))
            txt(img, (185, y - 22), kh, 56, WHITE, k, "lm")
            txt(img, (185, y + 42), en, 38, SOFT, k, "lm", "Medium")
    finish(img)


def cursor(img, x, y, k, press=0.0):
    s = 1.9 * (1 - 0.14 * press)
    p = [(0, 0), (0, 34), (8, 27), (14, 40), (20, 37), (14, 25), (25, 25)]
    q = [(x + a * s, y + b * s) for a, b in p]

    def d_(d):
        d.polygon(q, fill=(255, 255, 255, 255))
        d.line(q + [q[0]], fill=(10, 20, 36, 255), width=4, joint="curve")
    shape(img, k, d_)


def s_click(img, lt, dur):
    v, W = vert(), S.W
    heading(img, "ចុចលើតំណភ្ជាប់", "Click the link", come(lt, 0.0, 0.4))
    box = (360, 270, 1560, 830) if not v else (60, 520, 1020, 1240)
    t_c = at("click", "សិក្សា", dur) + 0.35
    t_go = at("click", "វានឹងនាំ", dur) + 0.4
    go = ease_io(seg(lt, t_go, t_go + 0.5))
    pg = window(img, box, 1)
    mx, my = (pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2
    txt(img, (box[0] + 152, box[1] + 31), "my-page.html" if go < 0.5 else "https://seksaatech.com", 24, (80, 92, 112), abs(2 * go - 1), "lm", "Medium")
    if go < 0.5:
        k = 1 - 2 * go
        f = font(110)
        hot = lt > t_c - 0.2
        write(img, (mx, my), "Seksaa", f, (180, 60, 30) if lt > t_c else LINK, k)
        w = text_w("Seksaa", f)
        shape(img, k, lambda d: d.line((mx - w / 2, my + 62, mx + w / 2, my + 62), fill=LINK + (255,), width=8 if hot else 5))
        m = ease_io(seg(lt, 0.3, t_c - 0.1))
        x, y = mx + 380 * (1 - m) + 40, my + 210 * (1 - m) + 20
        press = max(0.0, 1 - abs(lt - t_c) / 0.18)
        e = seg(lt, t_c, t_c + 0.6)
        if 0 < e < 1:
            shape(img, 1 - e, lambda d: d.ellipse((x - 90 * e, y - 90 * e, x + 90 * e, y + 90 * e), outline=GOLD + (255,), width=8))
        cursor(img, x, y, k, press)
    else:
        k = 2 * go - 1
        T.paste_center(img, logo(210), mx, my - 60, 0.9 + 0.1 * k, k)
        txt(img, (mx, my + 110), "Seksaa Tech", 72, NAVY, k)
    y = 930 if not v else 1400
    code(img, W / 2, y, [("href", GOLD), ("=", SOFT), ('"https://seksaatech.com"', GREEN)], 52, come(lt, at("click", "អេចរេហ្វ", dur) - 0.3))
    finish(img)


# ================================================================ 14-16 summary + ending
DEFS = [("ប្រាប់ ប្រោស័រ", "អំពីប្រភេទមាតិកា"), ("ផ្នែកពេញលេញមួយ", "បង្កើតដោយថេក"), ("ព័ត៌មានបន្ថែម", "នៅក្នុងថេកបើក")]


def s_sum_tag(img, lt, dur):
    heading(img, "សង្ខេបមេរៀន", "Summary", come(lt, 0.1))
    on = come(lt, at("sum_tag", "ថេក", dur) - 0.1)
    three_cards(img, [come(lt, 0.3 + 0.2 * i) for i in range(3)], [on, 0, 0], DEFS)
    finish(img)


def s_sum_rest(img, lt, dur):
    heading(img, "សង្ខេបមេរៀន", "Summary", 1)
    a = come(lt, at("sum_rest", "អាទ្រីប៊ីត", dur) - 0.1)
    three_cards(img, [1, 1, 1], [0, 1 - a, a], DEFS)
    finish(img)


def s_outro(img, lt, dur):
    v, W = vert(), S.W
    t_n, t_e = at("outro", "ជួបគ្នា", dur), at("outro", "សូមអរគុណ", dur) - 0.5
    out = 1 - come(lt, t_e, 0.5)
    k0 = come(lt, 0.0, 0.4) * (1 - come(lt, t_n - 0.4, 0.4))
    cy = 470 if not v else 800
    if k0 > 0:
        for i, (kh, en, c) in enumerate(CARDS):
            x, y = (W / 2 + (i - 1) * 520, cy) if not v else (W / 2, cy - 220 + i * 240)
            code(img, x, y, c, 84, k0, 440)
            txt(img, (x, y + 100), en, 44, GOLD_HI, k0, weight="Medium")
    k1 = come(lt, t_n) * out
    if k1 > 0:
        txt(img, (W / 2, 200 if not v else 440), "មេរៀនបន្ទាប់", 60, WHITE, k1)
        txt(img, (W / 2, 285 if not v else 530), "Next lesson", 40, SOFT, k1, weight="Medium")
        for i, sz in enumerate((150, 112, 80)):
            k = come(lt, t_n + 0.4 + i * 0.25) * out
            code(img, W / 2, (450 if not v else 740) + (0, 160, 285)[i], [(f"<h{i + 1}>", SKY)], sz, k)
        k = come(lt, at("outro", "ថេកចំណងជើង", dur) - 0.2) * out
        pair(img, W / 2, 860 if not v else 1240, "ថេកចំណងជើង", "HTML Heading Tags", 78, k, GOLD_HI)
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


SCENES = {"title": s_title, "topics": s_topics, "tag": s_tag, "tag_p": s_tag_p, "paired": s_paired, "paired_ex": s_paired_ex,
          "empty": s_empty, "element": s_element, "parts": s_parts, "whole": s_whole, "void": s_void, "attr": s_attr,
          "href": s_href, "click": s_click, "sum_tag": s_sum_tag, "sum_rest": s_sum_rest, "outro": s_outro}
OWN_KEYWORDS = set(SCENES)
