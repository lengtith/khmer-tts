"""CSS Syntax & Selectors (CSS lesson 03, Seksaa Tech): motion style 1 `clean`, same look as lessons 1 and 2 (helpers reused).
Scenes fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16), one scene per script line.
Each selector has three scenes on one plan: intro (symbol + which elements it picks), example (HTML + CSS typed), result.
"""
import json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "lesson1"), str(D.parent / "lesson2")]
import css_scenes as C  # noqa: E402
import integration_scenes as I  # noqa: E402
from css_scenes import (S, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, NOTES, background, brand_corner, vert,  # noqa: E402,F401
                        come, seg, ease_io, clamp01, mono, font, text_w, txt, write, pair, heading, shape, card, ring, stem,
                        code, union, window, finish, person, tag_pill, mix, laptop, site, FULL)
from integration_scenes import notes, frame, end_card  # noqa: E402

LEAD, PAD = C.LEAD, C.PAD
HOLD = {"css_syntax_intro": 1.0, "css_syntax_example": 1.2, "css_selectors_intro": 2.2, "element_selector_example": 1.4,
        "class_selector_example": 1.6, "id_selector_example": 1.6, "grouping_selector_example": 1.6, "element_selector_result": 0.6,
        "class_selector_result": 0.6, "id_selector_result": 0.6, "grouping_selector_result": 0.8, "summary": 3.2}
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
CUES = set()
RED_, BLUE_, GREEN_, PURPLE_ = (225, 20, 20), (0, 40, 255), (0, 128, 0), (128, 0, 128)     # CSS colours on the web page
HELLO = "Hello World"
# Khmer name, English name, symbol, what to write, example, colour on the page
SELS = [("អេលឺមិន សេឡិចទ័រ", "Element Selector", "p", ("ប្រើឈ្មោះ ថេក", "Use the tag name"), "p", RED_),
        ("ខ្លាស សេឡិចទ័រ", "Class Selector", ".", ("សញ្ញា ដត", "Dot + class name"), ".title", BLUE_),
        ("អាយឌី សេឡិចទ័រ", "ID Selector", "#", ("សញ្ញា #", "Hash + id name"), "#message", GREEN_),
        ("ហ្គ្រូភីង សេឡិចទ័រ", "Grouping Selector", ",", ("សញ្ញា ខមម៉ា", "Comma between selectors"), "h1, h2, p", PURPLE_)]


def at(scene, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((scene, phrase))
    vo, i = VO[scene]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + i / len(vo) * max(0.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- shared parts
def sel_head(img, i, k=1):
    heading(img, f"{i + 1}. {SELS[i][1]}", "", k)


def ed(img, box, k, name, lines, size):
    """Code editor; lines = [[(text, colour, open)...]]: a part opens its room as it appears. Returns the box of each part."""
    pg = window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), name, 26, SOFT, k, weight="Medium")
    size = min([size] + [C.H.code_size("".join(p[0] for p in l), size, pg[2] - pg[0] - 80) for l in lines])
    f, step = mono(size), min(size * 1.6, (pg[3] - pg[1] - 30) / len(lines))
    y, out = (pg[1] + pg[3]) / 2 - step * (len(lines) - 1) / 2, []
    for l in lines:
        x, row = pg[0] + 40, []
        for s, col, a in l:
            w = text_w(s, f) * ease_io(clamp01(a))
            if s.strip():
                lead = (text_w(s, f) - text_w(s.lstrip(), f)) * clamp01(a)
                write(img, (x + lead, y), s.strip(), f, col, clamp01(a * 2 - 1) * k, "lm", rise=0)
                row.append((x + lead, y - size * 0.62, x + lead + max(1, min(w, text_w(s.strip(), f))), y + size * 0.62))
            x += w
        out.append(row)
        y += step
    return out


def rule(parts, val, a):
    """parts = [(text, colour, open)] of the selector, then the declaration. Boxes: parts..., {, color, :, value, ;, }"""
    return [parts + [(" { ", SOFT, a), ("color", GOLD, a), (": ", SOFT, a), (val, GREEN, a), ("; ", SOFT, a), ("}", SOFT, a)]]


def boxes():
    """index.html, style.css, browser, label position."""
    if not vert():
        return (60, 270, 1110, 560), (60, 620, 1110, 910), (1190, 320, 1860, 740), (1525, 840)
    return (60, 480, 1020, 760), (60, 800, 1020, 1060), (60, 1100, 1020, 1430), (S.W / 2, 1510)


def page(img, box, k, rows, col, on):
    """Browser with rows = [text] on lines; on = 0 plain, 1 coloured. One row = big centred text."""
    pg = window(img, box, k, "index.html")
    h = pg[3] - pg[1]
    if len(rows) == 1:
        write(img, ((pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2), rows[0], font(96), mix(INK, col, on), k)
        return
    for j, (s, size) in enumerate(zip(rows, (80, 58, 42))):
        write(img, (pg[0] + 60, pg[1] + h * (0.22 + 0.29 * j)), s, font(size), mix(INK, col, on), k, "lm")


def code_page(i, a=None):
    """HTML and CSS of selector i, as ed() lines; a = {part: open}."""
    a = a or {}
    g = lambda n: a.get(n, 1)
    if i == 0:
        html = [[("<p>", SKY, 1), (HELLO, WHITE, 1), ("</p>", SKY, 1)]]
        css = rule([("p", SKY, g("sel"))], "red", g("rule"))
    elif i < 3:
        at_, nm, sy, val = (("class", "title", ".", "blue"), ("id", "message", "#", "green"))[i - 1]
        html = [[("<p", SKY, 1), (f" {at_}=", GOLD, g("attr")), (f'"{nm}"', GREEN, g("name")), (">", SKY, 1), (HELLO, WHITE, 1), ("</p>", SKY, 1)]]
        css = rule([(sy, GOLD, g("sym")), (nm, SKY, g("sel"))], val, g("rule"))
    else:
        html = [[(f"<{t}>", SKY, 1), (s, WHITE, 1), (f"</{t}>", SKY, 1)] for t, s in GROUP]
        css = rule([("h1", SKY, g("s0")), (", ", GOLD, g("c0")), ("h2", SKY, g("s1")), (", ", GOLD, g("c1")), ("p", SKY, g("s2"))], "purple", g("rule"))
    return html, css


GROUP = [("h1", "Heading 1"), ("h2", "Heading 2"), ("p", "Paragraph")]


def rows_of(i):
    return [HELLO] if i < 3 else [s for _, s in GROUP]


def sel_card(img, b, i, k, g):
    """Number, symbol and both names of one selector."""
    if k <= 0:
        return
    card(img, b, k, GOLD if g > 0 else WHITE, glow=g)
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    r = 30
    shape(img, k, lambda d: d.ellipse((x0 + 22, y0 + 20, x0 + 22 + 2 * r, y0 + 20 + 2 * r), fill=GOLD + (255,)))
    txt(img, (x0 + 22 + r, y0 + 20 + r), str(i + 1), 36, NAVY, k)
    kh, en, _, _, ex, _ = SELS[i]
    if w > 700:                                          # wide: code left, names right
        code(img, x0 + 265, (y0 + y1) / 2, [(ex, GREEN)], 62, k, 300)
        txt(img, (x0 + 450, (y0 + y1) / 2 - 34), kh, 50, WHITE, k, "lm")
        txt(img, (x0 + 450, (y0 + y1) / 2 + 40), en, 40, GOLD_HI, k, "lm", "Medium")
    else:
        cx = (x0 + x1) / 2
        code(img, cx + 25, y0 + h * 0.27, [(ex, GREEN)], 52, k, w - 170)
        txt(img, (cx, y0 + h * 0.57), kh, 42, WHITE, k)
        txt(img, (cx, y0 + h * 0.82), en, 34, GOLD_HI, k, weight="Medium")


RULE = [("selector", SKY), (" { ", SOFT), ("property", GOLD), (": ", SOFT), ("value", GREEN), ("; }", SOFT)]
PARTS = [(0, "សេឡិចទ័រ", "Selector", "ជ្រើសរើស អេលឺមិន", SKY), (2, "ប្រូភើធី", "Property", "អ្វីដែលចង់កែប្រែ", GOLD), (4, "វ៉ាល្យូ", "Value", "តម្លៃរបស់ ប្រូភើធី", GREEN)]


# ================================================================ 00 introduction
def s_introduction(img, lt, dur):
    """Everything is on screen from frame 0; each topic card lights up when it is named."""
    v, W, n = vert(), S.W, "introduction"
    a, b = "ស៊ីអេសអេស សុីនតាក់", "ស៊ីអេសអេស សេឡិចទ័រ"
    a0, b0, a1, b1, e = at(n, a, dur), at(n, b, dur), at(n, a, dur, 1), at(n, b, dur, 1), at(n, "តោះ", dur)
    now = 0 if a0 <= lt < b0 or a1 <= lt < b1 else 1 if b0 <= lt < b0 + 2.5 or b1 <= lt < e else -1
    ys, sz = ((100, 200, 292), 84) if not v else ((320, 432, 522), 78)
    tag_pill(img, W / 2, ys[0], "មេរៀនទី ៣ · Lesson 03", 44, GOLD, 1)
    txt(img, (W / 2, ys[1]), "CSS Syntax & Selectors", sz, WHITE)
    txt(img, (W / 2, ys[2]), "របៀបសរសេរ និងជ្រើសរើស", 50, GOLD_HI)
    if not v:
        person(img, 320, 600, 118, 1, lt, wave=lt < 2.6)
        bs = [(640, 420, 1210, 900), (1260, 420, 1830, 900)]
    else:
        laptop(img, (210, 640, 870, 1000), 1)
        person(img, 210, 1280, 86, 1, lt, wave=lt < 2.6)
        bs = [(420, 1110, 1020, 1330), (420, 1360, 1020, 1580)]
    for i, (bx, c, en) in enumerate(zip(bs, ([("p", SKY), (" { ", SOFT), ("…", GREEN), (" }", SOFT)], [(".", GOLD), ("  #", GREEN), ("  ,", SKY)]),
                                        ("CSS Syntax", "CSS Selectors"))):
        g = 1.0 if i == now else 0.0
        card(img, bx, 1, GOLD if g else WHITE, glow=g)
        cx, h = (bx[0] + bx[2]) / 2, bx[3] - bx[1]
        code(img, cx, bx[1] + h * 0.36, c, 110 if not v else 72, 1, 440)
        txt(img, (cx, bx[1] + h * 0.76), en, 60 if not v else 52, WHITE)
    finish(img)


# ================================================================ 01-02 syntax
def s_css_syntax_intro(img, lt, dur):
    v, W, n = vert(), S.W, "css_syntax_intro"
    heading(img, "1. CSS Syntax", "", come(lt, 0.0, 0.4))
    t_r, t_s, t_3 = at(n, "រូល Structure", dur), at(n, "Style", dur), at(n, "បីផ្នែក", dur)
    ts = [at(n, p[1], dur) for p in PARTS]
    cy = 340 if not v else 570
    b = code(img, W / 2, cy, RULE, 92, come(lt, t_r), W - (300 if not v else 110), 0.3)
    ring(img, union(b), GOLD, come(lt, t_r + 0.4) * (1 - come(lt, t_3, 0.3)), 14, 4)
    out = 1 - come(lt, t_3 - 0.2, 0.4)
    site(img, (520, 470, 1400, 960) if not v else (90, 760, 990, 1330), come(lt, 0.2) * out, ("", FULL), 1.0 * seg(lt, t_s, t_s + 1.2))
    if out > 0.5 and lt < t_r and lt > 0.3:
        code(img, W / 2, cy, [("{ CSS }", GOLD)], 110, come(lt, 0.3) * (1 - come(lt, t_r - 0.4, 0.3)))
    for i, (j, kh, en, what, col) in enumerate(PARTS):
        k = max(0.3 * come(lt, t_3 + 0.1 + i * 0.12), come(lt, ts[i] - 0.1))
        on = come(lt, ts[i] - 0.1)
        ring(img, b[j], col, on, 6, 4)
        if not v:
            c = (90 + i * 590, 500, 650 + i * 590, 900)
            cx = (c[0] + c[2]) / 2
            card(img, c, k, col, glow=on)
            txt(img, (cx, c[1] + 90), en, 72, col, k)
            txt(img, (cx, c[1] + 205), kh, 56, WHITE, k)
            txt(img, (cx, c[1] + 310), what, 40, SOFT, k, weight="Medium")
        else:
            c = (60, 730 + i * 285, 1020, 990 + i * 285)
            card(img, c, k, col, glow=on)
            shape(img, k, lambda d: d.ellipse((100, c[1] + 82, 196, c[1] + 178), fill=tuple(col) + (255,)))
            txt(img, (148, c[1] + 130), str(i + 1), 56, NAVY, k)
            txt(img, (250, c[1] + 62), en, 62, col, k, "lm")
            txt(img, (250, c[1] + 138), kh, 50, WHITE, k, "lm")
            txt(img, (250, c[1] + 206), what, 40, SOFT, k, "lm", "Medium")
    finish(img)


def s_css_syntax_example(img, lt, dur):
    v, W, n = vert(), S.W, "css_syntax_example"
    heading(img, "1. CSS Syntax", "", 1)
    t_p, t_c, t_q, t_b = (at(n, p, dur) for p in ("ភី", "ខាល័រ", "ស្មើ", "black"))
    ts = [at(n, "សេឡិចទ័រ", dur), at(n, "ប្រូភើធី", dur), at(n, "វ៉ាល្យូ", dur)]
    foc = [at(n, "ភី", dur, 1), at(n, "ខាល័រ", dur, 1), at(n, "black", dur, 1)]
    cy = 370 if not v else 620
    k = [come(lt, t) for t in (t_p, t_c, t_q, t_b)]
    parts, size, mw = [("p", SKY), (" { ", SOFT), ("color", GOLD), (": ", SOFT), ("black", GREEN), ("; }", SOFT)], 130, W - (400 if not v else 110)
    size = C.H.code_size("".join(p for p, _ in parts), size, mw)
    f, s0 = mono(size), "".join(p for p, _ in parts)
    x, b = W / 2 - text_w(s0, f) / 2, []
    for (s, col), a in zip(parts, (k[0], k[0], k[1], k[2], k[3], k[3])):
        lead = text_w(s, f) - text_w(s.lstrip(), f)
        write(img, (x + lead, cy), s.strip(), f, col, a, "lm")
        b.append((x + lead, cy - size * 0.62, x + lead + text_w(s.strip(), f), cy + size * 0.62))
        x += text_w(s, f)
    ly = b[0][3] + (110 if not v else 130)
    kq = k[2] * (1 - come(lt, ts[0] - 0.3, 0.3))                # the sign between them is a colon
    ring(img, b[3], WHITE, kq, 2, 4)
    stem(img, b[3], ly - 42, WHITE, kq)
    pair(img, (b[3][0] + b[3][2]) / 2, ly, "សញ្ញា ខូឡុន", "colon ( : )", 52, kq)
    for (j, kh, en, _, col), t, t0, dx in zip(PARTS, ts, foc, (-30, 0, 20)):
        a = come(lt, t - 0.1)
        ring(img, b[j], col, max(a, come(lt, t0)), 8)
        stem(img, b[j], ly - 42, col, a)
        pair(img, (b[j][0] + b[j][2]) / 2 + (dx if v else 0), ly, kh, en, 52, a)
    page(img, (560, 690, 1360, 1000) if not v else (100, 1080, 980, 1500), 1, [HELLO], (0, 0, 0), k[3])
    finish(img)


# ================================================================ 03 selectors
def s_css_selectors_intro(img, lt, dur):
    """A selector picks one element out of the page, then the four kinds."""
    v, W, n = vert(), S.W, "css_selectors_intro"
    heading(img, "2. CSS Selectors", "", come(lt, 0.0, 0.4))
    t_p, t_s, t_4 = at(n, "ជ្រើសរើស", dur), at(n, "Style", dur), at(n, "ហើយនៅក្នុងមេរៀន", dur)
    out = 1 - come(lt, t_4 - 0.1, 0.4)
    if out > 0:
        k, kp, ks = come(lt, 0.3) * out, come(lt, t_p) * out, come(lt, t_s) * out
        F, B = ((460, 270, 1460, 480), (460, 530, 1460, 900)) if not v else ((60, 480, 1020, 760), (60, 850, 1020, 1390))
        r = ed(img, F, k, "style.css", rule([("p", SKY, 1)], "red", 1), 64)[0]
        ring(img, r[0], GOLD, kp, 10, 5)
        ring(img, union(r[2:5]), GREEN, ks, 8, 4)
        pg = window(img, B, k, "index.html")
        h = pg[3] - pg[1]
        for j, (tag, s, size) in enumerate((("<h1>", "Heading", 76), ("<p>", "Paragraph", 56), ("<button>", "Button", 50))):
            y = pg[1] + h * (0.2 + 0.3 * j)
            hit = j == 1
            write(img, (pg[0] + 70, y), s, font(size), mix(INK, RED_, ks if hit else 0), k, "lm")
            write(img, (pg[2] - 60, y), tag, mono(38), (120, 134, 160), k, "rm")
            if hit:
                frame(img, (pg[0] + 50, y - 38, pg[2] - 40, y + 38), GOLD, kp, 4, 6)
        pair(img, W / 2, 950 if not v else 1480, "ជ្រើសរើស អេលឺមិន" if lt < t_s else "ដាក់ Style", "Pick the element" if lt < t_s else "Apply the style",
             50, ks if lt >= t_s else kp, GOLD_HI)
    for i in range(4):
        k = come(lt, t_4 + 0.3 + i * 0.45)
        b = ((90 + (i % 2) * 890, 290 + (i // 2) * 340, 940 + (i % 2) * 890, 600 + (i // 2) * 340) if not v else
             (60, 480 + i * 285, 1020, 740 + i * 285))
        sel_card(img, b, i, k, k)
    finish(img)


# ================================================================ one selector: intro
PAGES = [[("<h1>", "Heading", 0), ("<p>", "Paragraph 1", 1), ("<p>", "Paragraph 2", 1)],
         [('class="title"', "Heading", 1), ("", "Paragraph 1", 0), ('class="title"', "Paragraph 2", 1)],
         [("", "Heading", 0), ('id="message"', "Paragraph 1", 1), ("", "Paragraph 2", 0)],
         [("<h1>", "Heading 1", 1), ("<h2>", "Heading 2", 1), ("<p>", "Paragraph", 1)]]


def intro(img, lt, dur, i, n, sym, pick, tail):
    """sym = phrase for the symbol, pick = phrase when the elements light up, tail = [(phrase, kh, en)] labels under the page."""
    v = vert()
    kh, en, s, (lk, le), ex, col = SELS[i]
    sel_head(img, i, come(lt, 0.0, 0.4))
    A, B, (nx, ny) = (((90, 280, 800, 900), (880, 280, 1830, 800), (1355, 880)) if not v else
                      ((60, 480, 1020, 840), (60, 890, 1020, 1430), (S.W / 2, 1510)))
    t0, tp = at(n, sym, dur), at(n, pick, dur)
    k, ks, kp = come(lt, 0.2), come(lt, t0), come(lt, tp)
    card(img, A, k, GOLD, glow=ks)
    cx, h = (A[0] + A[2]) / 2, A[3] - A[1]
    txt(img, (cx, A[1] + h * 0.42), kh, 74, WHITE, k * (1 - come(lt, t0 - 0.3, 0.3)))
    if s == "p":
        code(img, cx, A[1] + h * 0.36, [("p", SKY), (" { }", SOFT)], 150, ks, glow=0.5)
    elif s == ",":
        code(img, cx, A[1] + h * 0.36, [("h1", SKY), (",", GOLD), (" h2", SKY), (",", GOLD), (" p", SKY)], 120, ks, 600, 0.5)
    else:
        code(img, cx, A[1] + h * 0.36, [(s, GOLD), (ex[1:], SKY)], 130, ks, 620, 0.5)
    txt(img, (cx, A[1] + h * 0.70), lk, 52, WHITE, ks)
    txt(img, (cx, A[1] + h * 0.86), le, 40, GOLD_HI, ks, weight="Medium")
    pg = window(img, B, k, "index.html")
    hh = pg[3] - pg[1]
    for j, ((tag, text, hit), size) in enumerate(zip(PAGES[i], (70, 54, 54 if i < 3 else 44))):
        y = pg[1] + hh * (0.2 + 0.3 * j)
        write(img, (pg[0] + 60, y), text, font(size), mix(INK, col, come(lt, tp + 0.5) if hit else 0), k, "lm")
        if tag:
            write(img, (pg[2] - 50, y), tag, mono(36), (120, 134, 160), k, "rm")
        if hit:
            frame(img, (pg[0] + 40, y - 48, pg[2] - 30, y + 48), GOLD, kp, 4, 6)
    notes(img, lt, nx, ny, [(at(n, p, dur), a, b, GOLD_HI) for p, a, b in tail], 48)
    finish(img)


def s_element_selector_intro(img, lt, dur):
    intro(img, lt, dur, 0, "element_selector_intro", "ប្រើឈ្មោះ", "កំណត់ Style",
          [("អេចធីអឹមអិល ថេក", "ឈ្មោះ ថេក HTML", "HTML tag name"), ("កំណត់ Style", "គ្រប់ <p> ទាំងអស់", "Every <p> on the page")])


def s_class_selector_intro(img, lt, dur):
    intro(img, lt, dur, 1, "class_selector_intro", "ប្រើសញ្ញា ដត", "ដូចគ្នានេះ",
          [("ដូចគ្នានេះ", "ខ្លាស ដូចគ្នា", "Same class"), ("អេលឺមិន ច្រើន", "អេលឺមិន ច្រើន", "Many elements")])


def s_id_selector_intro(img, lt, dur):
    intro(img, lt, dur, 2, "id_selector_intro", "ប្រើសញ្ញា", "អេលឺមិន មួយ",
          [("អេលឺមិន មួយ", "អេលឺមិន មួយ", "One element"), ("តែមួយគត់", "អាយឌី តែមួយគត់", "Unique in the page")])


def s_grouping_selector_intro(img, lt, dur):
    intro(img, lt, dur, 3, "grouping_selector_intro", "អនុញ្ញាត", "អេលឺមិន ច្រើន",
          [("អេលឺមិន ច្រើន", "អេលឺមិន ច្រើន", "Many elements"), ("Style ដូចគ្នា", "Style ដូចគ្នា", "Same style")])


# ================================================================ one selector: example + result
def draw_code(img, i, a=None, k=1):
    A, F, B, note = boxes()
    html, css = code_page(i, a)
    return ed(img, A, k, "index.html", html, 54 if i < 3 else 44), ed(img, F, k, "style.css", css, 58)[0], B, note


def s_element_selector_example(img, lt, dur):
    n = "element_selector_example"
    sel_head(img, 0)
    tp, te, ts, tc = at(n, "Paragraph", dur), at(n, "ដាក់ Style", dur), at(n, "ភី", dur), at(n, "ស៊ីអេសអេស", dur)
    ks, kr = come(lt, ts), come(lt, tc + 0.3, 0.7)
    h, c, B, (nx, ny) = draw_code(img, 0, dict(sel=ks, rule=kr), come(lt, 0.0, 0.4))
    ring(img, union(h[0]), SKY, come(lt, tp) * (1 - come(lt, te, 0.3)), 8, 4)
    for b in (h[0][0], h[0][2]):
        ring(img, b, GOLD, ks, 4, 4)
    ring(img, c[0], GOLD, ks, 8, 4)
    page(img, B, come(lt, 0.0, 0.4), [HELLO], RED_, 0)
    notes(img, lt, nx, ny, [(tp, "អេលឺមិន Paragraph", "<p> element", SKY), (ts, "សេឡិចទ័រ ភី", "p = Selector", GOLD_HI), (tc + 0.8, "ពណ៌ក្រហម", "color: red;", GREEN)])
    finish(img)


def named_example(img, lt, dur, i, n, word, sym, sign):
    """Class and id: attribute + name in the HTML, then symbol + the same name in the CSS."""
    sel_head(img, i)
    attr, nm, val = (("class", "title", "blue"), ("id", "message", "green"))[i - 1]
    sy = SELS[i][2]
    tp, ta, tn = at(n, "Paragraph", dur), at(n, "អាត្រ៊ីប៊្យូត", dur), at(n, word + " នៅក្នុង", dur)
    ty, tm = at(n, sym, dur), at(n, "បន្តដោយឈ្មោះ", dur)
    ka, kn, ky, km = come(lt, ta, 0.7), come(lt, tn, 0.7), come(lt, ty), come(lt, tm, 0.7)
    h, c, B, (nx, ny) = draw_code(img, i, dict(attr=ka, name=kn, sym=ky, sel=km, rule=come(lt, tm + 1.3, 0.7)), come(lt, 0.0, 0.4))
    ring(img, union(h[0]), SKY, come(lt, tp) * (1 - come(lt, ta - 0.3, 0.3)), 8, 4)
    if ka > 0.5:
        ring(img, union(h[0][1:3]) if kn > 0.5 else h[0][1], GOLD, ka * (1 - come(lt, ty, 0.3)), 6, 4)
    ring(img, h[0][2], GREEN, km, 4, 4)
    ring(img, union(c[:2]) if km > 0.5 else c[0], GOLD, ky, 8, 4)
    page(img, B, come(lt, 0.0, 0.4), [HELLO], SELS[i][5], 0)
    notes(img, lt, nx, ny, [(tp, "អេលឺមិន Paragraph", "<p> element", SKY), (ta, "អាត្រ៊ីប៊្យូត " + word, f"{attr} attribute", GOLD_HI),
                            (tn + 0.2, "ឈ្មោះ " + word, f'{attr}="{nm}"', GREEN), (ty, sign, f"{sy} = {'dot' if i == 1 else 'hash'}", GOLD_HI),
                            (tm + 0.2, "ឈ្មោះដូចគ្នា", f"{sy}{nm}", GREEN)])
    finish(img)


def s_class_selector_example(img, lt, dur):
    named_example(img, lt, dur, 1, "class_selector_example", "ខ្លាស", "ដត", "សញ្ញា ដត")


def s_id_selector_example(img, lt, dur):
    named_example(img, lt, dur, 2, "id_selector_example", "អាយឌី", "សរសេរសញ្ញា", "សញ្ញា #")


def s_grouping_selector_example(img, lt, dur):
    n = "grouping_selector_example"
    sel_head(img, 3)
    ts = [at(n, p, dur) for p in ("អេចមួយ", "អេចពីរ", "ភី")]
    t_a, t_w, t_c = at(n, "ទាំងបី", dur), at(n, "សរសេរឈ្មោះ", dur), at(n, "បំបែក", dur)
    a = {f"s{j}": come(lt, t_w + j * 0.5) for j in range(3)}
    a.update(c0=come(lt, t_c), c1=come(lt, t_c + 0.3), rule=come(lt, at(n, "បែបនេះ", dur), 0.7))
    h, c, B, (nx, ny) = draw_code(img, 3, a, come(lt, 0.0, 0.4))
    for j, t in enumerate(ts):
        end = ts[j + 1] - 0.1 if j < 2 else t_a - 0.2
        ring(img, union(h[j]), SKY, come(lt, t) * (1 - come(lt, end, 0.3)), 3, 4)
        ring(img, c[2 * j], SKY, a[f"s{j}"] * (1 - come(lt, t_c, 0.3)), 6, 4)
    ring(img, union(h[0] + h[1] + h[2]), GOLD, come(lt, t_a), 6, 4)
    for q in (1, 3):
        ring(img, c[q], GOLD, a["c0" if q == 1 else "c1"], 7, 4)
    page(img, B, come(lt, 0.0, 0.4), rows_of(3), PURPLE_, 0)
    notes(img, lt, nx, ny, [(ts[0], "អេចមួយ", "h1", SKY), (ts[1], "អេចពីរ", "h2", SKY), (ts[2], "ភី", "p", SKY), (t_a, "Style ដូចគ្នា", "Same style for all three", GOLD_HI),
                            (t_w, "ឈ្មោះ អេលឺមិន នីមួយៗ", "Each element name", SKY), (t_c, "សញ្ញា ខមម៉ា", "comma ( , )", GOLD_HI)])
    finish(img)


def result(img, lt, dur, i, n, cue, kh, en):
    """Same code as the example; the page changes colour, then the selector is named again."""
    sel_head(img, i)
    tr, tc, te = at(n, "ឃើញហើយ", dur), at(n, cue, dur), at(n, "នេះហើយ", dur)
    h, c, B, (nx, ny) = draw_code(img, i)
    page(img, B, 1, rows_of(i), SELS[i][5], come(lt, tr + 0.2, 0.7))
    frame(img, B, GOLD, come(lt, tr) * (1 - come(lt, te, 0.3)), 10, 5)
    q = {0: 1, 1: 2, 2: 2, 3: 5}[i]                          # parts of the selector in the CSS line
    ring(img, union(c[q + 1:q + 4]), GREEN, come(lt, tc) * (1 - come(lt, te, 0.3)), 6, 4)
    ring(img, union(c[:q]), GOLD, come(lt, te), 8 + 3 * math.sin(lt * 4), 5)
    notes(img, lt, nx, ny, [(tr, "លទ្ធផល", "Result", GOLD_HI), (tc, kh, en, GREEN), (te, SELS[i][0], SELS[i][1], GOLD_HI)])
    finish(img)


def s_element_selector_result(img, lt, dur):
    result(img, lt, dur, 0, "element_selector_result", "ពណ៌ក្រហម", "ពណ៌ក្រហម", "color: red;")


def s_class_selector_result(img, lt, dur):
    result(img, lt, dur, 1, "class_selector_result", "ពណ៌ខៀវ", "ពណ៌ខៀវ", "color: blue;")


def s_id_selector_result(img, lt, dur):
    result(img, lt, dur, 2, "id_selector_result", "ពណ៌បៃតង", "ពណ៌បៃតង", "color: green;")


def s_grouping_selector_result(img, lt, dur):
    result(img, lt, dur, 3, "grouping_selector_result", "ពណ៌ដូចគ្នា", "ពណ៌ដូចគ្នា", "color: purple;")


# ================================================================ 16 summary + ending
def s_summary(img, lt, dur):
    v, W, n = vert(), S.W, "summary"
    ts = [at(n, p[1], dur) for p in PARTS]
    tk = [at(n, p, dur) for p in (SELS[0][0], "ខ្លះសេឡិចទ័រ", SELS[2][0], SELS[3][0])]    # voice spelling of "class" in line 16
    t_u, t_b, t_e = at(n, "ចឹងយើងបានយល់", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, t_e, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        heading(img, "សង្ខេបមេរៀន", "CSS Syntax & Selectors", k)
        cy = 330 if not v else 560
        b = code(img, W / 2, cy, RULE, 84, k, W - (400 if not v else 130))
        for (j, kh, en, _, col), t in zip(PARTS, ts):
            ring(img, b[j], col, come(lt, t) * out, 7, 4)
        now = sum(lt >= t for t in tk) - 1 if lt < t_u else -1
        for i in range(4):
            c = (70 + i * 450, 450, 500 + i * 450, 710) if not v else (60 + (i % 2) * 490, 680 + (i // 2) * 260, 530 + (i % 2) * 490, 915 + (i // 2) * 260)
            kk = max(0.3 * come(lt, 0.3 + i * 0.12), come(lt, tk[i] - 0.1)) * out
            sel_card(img, c, i, kk, out if i == now else 0.0)
        ku, kb = come(lt, t_u) * (1 - come(lt, t_b - 0.3, 0.3)) * out, come(lt, t_b) * out
        x, y, sz = (1000, 850, 56) if not v else (690, 1350, 46)
        person(img, *((330, 850, 60) if not v else (210, 1330, 76)), k, lt, wave=lt > t_b)
        pair(img, x, y, "CSS ដាក់ Style ទៅលើ HTML", "with selectors", sz, ku, GOLD_HI)
        pair(img, x, y, "ជួបគ្នាវីដេអូបន្ទាប់!", "See you in the next video", sz + 2, kb, GOLD_HI)
    end_card(img, come(lt, t_e + 0.4), lt, t_e + 0.4)
    finish(img)


SCENES = {k[2:]: f for k, f in list(globals().items()) if k.startswith("s_") and callable(f)}
OWN_KEYWORDS = set(SCENES)
