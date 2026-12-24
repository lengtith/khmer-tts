"""HTML & CSS Integration (CSS lesson 02, Seksaa Tech): motion style 1 `clean`; drawing helpers come from lesson1/css_scenes.
Scenes fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16), one scene per script line.
Inline = one wide line of code, Internal = one file beside the browser, External = two files beside the browser.
"""
import json, math, pathlib, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "lesson1")]
import css_scenes as C  # noqa: E402
from css_scenes import (S, T, NAVY, GOLD, GOLD_HI, SKY, SOFT, GREEN, INK, WHITE, PURPLE, NOTES, SAMPLE, WAYS, background,  # noqa: E402,F401
                        brand_corner, vert, come, seg, ease_io, spring, clamp01, mono, font, text_w, txt, write, pair, heading,
                        shape, card, ring, code, union, window, finish, logo, bloom, light_layer, person, tag_pill, mix,
                        arrow, way_head)

LEAD, PAD = C.LEAD, C.PAD
HOLD = {"introduction": 1.0, "inline_style": 1.0, "inline_result": 1.2, "inline_summary": 1.8, "internal_example": 1.0, "internal_summary": 1.8,
        "external_link": 1.0, "external_connect": 1.0, "external_code": 0.8, "external_summary": 1.6,
        "external_more_properties": 0.8, "summary": 3.2}      # extra seconds after the voice, to read the code
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
CUES = set()
PAGE_RED = (225, 20, 20)
HTML_ORANGE, CSS_BLUE = (228, 92, 48), (48, 112, 220)


def at(scene, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((scene, phrase))
    vo, i = VO[scene]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + i / len(vo) * max(0.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- shared parts
def notes(img, lt, x, y, items, size=50):
    """One label at a time (Khmer + English): items = [(time, kh, en, colour)], each replaces the one before."""
    for i, (t, kh, en, col) in enumerate(items):
        out = come(lt, items[i + 1][0] - 0.25, 0.2) if i + 1 < len(items) else 0
        pair(img, x, y, kh, en, size, come(lt, t, 0.35) * (1 - out), col)


def ed(img, box, k, name, lines, size):
    """Code editor; lines = [[(text, colour, alpha)...]]. Hidden parts keep their place. Returns the box of each part."""
    pg = window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), name, 26, SOFT, k, weight="Medium")
    room = pg[2] - pg[0] - 80
    size = min([size] + [C.H.code_size("".join(p[0] for p in l), size, room) for l in lines if l])
    f, step = mono(size), min(size * 1.6, (pg[3] - pg[1] - 30) / max(1, len(lines)))
    y, out = (pg[1] + pg[3]) / 2 - step * (len(lines) - 1) / 2, []
    for l in lines:
        x, row = pg[0] + 40, []
        for s, col, a in l:
            if s.strip():
                x0 = x + text_w(s, f) - text_w(s.lstrip(), f)
                write(img, (x0, y), s.strip(), f, col, a * k, "lm")
                row.append((x0, y - size * 0.62, x0 + text_w(s.strip(), f), y + size * 0.62))
            x += text_w(s, f)
        out.append(row)
        y += step
    return out


def page(img, box, k, red=0.0, scale=1.0):
    """Browser with the example heading. scale 1 = as wide as the window allows."""
    pg = window(img, box, k, "index.html")
    size = 130 * (pg[2] - pg[0] - 80) / text_w(SAMPLE, font(130)) * scale
    write(img, ((pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2), SAMPLE, font(int(size)), mix(INK, PAGE_RED, clamp01(red)), k)
    return pg


def frame(img, box, col, k, pad, w):
    """Outline only: ring() has a light fill that would tint a white page."""
    b = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad)
    shape(img, k, lambda d: d.rounded_rectangle(b, 32, outline=tuple(col) + (255,), width=w))


def summary_card(img, box, i, kh, en, k):
    """Number + name of the method, then what to remember."""
    if k <= 0:
        return
    card(img, box, k, GOLD, glow=1.0)
    cx, w, h = (box[0] + box[2]) / 2, box[2] - box[0] - 70, box[3] - box[1]

    def line(y, s, size, col, weight="Bold"):
        size = int(min(size, size * w / text_w(s, font(size, weight))))
        txt(img, (cx, box[1] + h * y), s, size, col, k, weight=weight)
    n = box[1] + h * 0.17
    r = min(44, h * 0.12)
    shape(img, k, lambda d: d.ellipse((cx - r, n - r, cx + r, n + r), fill=GOLD + (255,)))
    txt(img, (cx, n), str(i + 1), int(r * 1.15), NAVY, k)
    line(0.40, WAYS[i][1], 70, WHITE)
    line(0.62, "= " + kh, 58, GOLD_HI)
    line(0.82, en, 44, SOFT, "Medium")


def end_card(img, k, lt, t):
    if k <= 0:
        return
    W, c = S.W, 380 if not vert() else 760
    lay = light_layer(img)
    ImageDraw.Draw(lay).ellipse((W / 2 - 190, c - 190, W / 2 + 190, c + 190), fill=GOLD + (150,))
    bloom(img, lay, 60, 0.6 * k)
    T.paste_center(img, logo(330), W / 2, c, 0.75 + 0.25 * clamp01(spring(lt - t)), k)
    txt(img, (W / 2, c + 260), "Seksaa Tech", 96, WHITE, k)
    txt(img, (W / 2, c + 365), "សូមអរគុណ!", 60, GOLD_HI, k)
    txt(img, (W / 2, c + 450), "Thank you for watching", 44, SOFT, k, weight="Medium")


# ================================================================ 00 introduction
def s_introduction(img, lt, dur):
    """Title, teacher and the two logos are complete on frame 0; the logos join, then the three cards."""
    v, W, n = vert(), S.W, "introduction"
    t_j = at(n, "ការភ្ជាប់ ស៊ីអេសអេស", dur)
    ts = [at(n, w[3], dur) for w in WAYS]
    ys, sz = ((100, 200, 292), 84) if not v else ((320, 432, 522), 74)
    tag_pill(img, W / 2, ys[0], "មេរៀនទី ២ · Lesson 02", 44, GOLD, 1)
    txt(img, (W / 2, ys[1]), "HTML & CSS Integration", sz, WHITE)
    txt(img, (W / 2, ys[2]), "ការភ្ជាប់ CSS ទៅក្នុង HTML", 50, GOLD_HI)
    if not v:
        person(img, 320, 600, 118, 1, lt, wave=lt < 2.6)
        cx, cy, r = 1230, 520, 100
    else:
        person(img, 210, 1130, 82, 1, lt, wave=lt < 2.6)
        cx, cy, r = W / 2, 730, 105
    j = ease_io(seg(lt, t_j - 0.2, t_j + 0.7))
    gap = (330 - 130 * j) if not v else (290 - 100 * j)
    link = come(lt, t_j + 0.4)
    if link > 0:
        lay = light_layer(img)
        ImageDraw.Draw(lay).line((cx - gap + r, cy, cx - gap + r + (2 * gap - 2 * r) * link, cy), fill=GOLD + (255,), width=16)
        bloom(img, lay, 18, 0.9)
        img.alpha_composite(lay)
    for x, s, col in ((cx - gap, "HTML", HTML_ORANGE), (cx + gap, "CSS", CSS_BLUE)):
        shape(img, 1, lambda d: d.rounded_rectangle((x - r, cy - r, x + r, cy + r), 30, fill=col + (255,)))
        txt(img, (x, cy), s, 56, WHITE)
    now = sum(lt >= t for t in ts) - 1
    for i, (kh, en, c, _) in enumerate(WAYS):
        k, g = come(lt, ts[i] - 0.1), 1.0 if i == now else 0.0
        if not v:
            b = (620 + i * 415, 700, 1010 + i * 415, 970)
            card(img, b, k, GOLD if g else WHITE, glow=g)
            mx = (b[0] + b[2]) / 2
            code(img, mx, b[1] + 68, c, 54, k, 330)
            txt(img, (mx, b[1] + 150), kh, 48, WHITE, k)
            txt(img, (mx, b[1] + 212), f"{i + 1}. {en}", 36, GOLD_HI, k, weight="Medium")
        else:
            b = (440, 920 + i * 175, 1020, 1080 + i * 175)
            card(img, b, k, GOLD if g else WHITE, glow=g)
            shape(img, k, lambda d: d.ellipse((b[0] + 28, b[1] + 44, b[0] + 100, b[1] + 116), fill=GOLD + (255,)))
            txt(img, (b[0] + 64, b[1] + 80), str(i + 1), 44, NAVY, k)
            txt(img, (b[0] + 134, b[1] + 52), kh, 50, WHITE, k, "lm")
            txt(img, (b[0] + 134, b[1] + 114), en, 40, GOLD_HI, k, "lm", "Medium")
    finish(img)


# ================================================================ 01-04 inline
def inline_boxes():
    """Editor, browser, label position."""
    if not vert():
        return (80, 270, 1840, 520), (560, 690, 1360, 1000), (S.W / 2, 575)
    return (60, 490, 1020, 830), (100, 1070, 980, 1480), (S.W / 2, 905)


INLINE = [("<h1", SKY), (" style=", GOLD), ('"', GREEN), ("color: ", GREEN), ("red;", GREEN), ('"', GREEN), (">", SKY),
          (SAMPLE, WHITE), ("</h1>", SKY)]


def inline_code(img, box, k, g_style=1.0, g_color=1.0, g_red=1.0, g_text=1.0):
    """The h1 line in an editor. Each g opens the room for its part and fades it in. Returns boxes by index in INLINE."""
    pg = window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), "index.html", 26, SOFT, k, weight="Medium")
    v = vert()
    g = [1, g_style, g_style, g_color, g_red, g_style, 1, g_text, g_text]
    rows = [range(9)] if not v else [range(7), range(7, 9)]
    size = min(C.H.code_size("".join(INLINE[i][0] for i in r), 66, pg[2] - pg[0] - 80) for r in rows)
    f, out, mid = mono(size), {}, (pg[1] + pg[3]) / 2
    for q, r in enumerate(rows):
        y = mid + (q - (len(rows) - 1) / 2) * size * 1.8
        ws = {i: text_w(INLINE[i][0], f) * (ease_io(g[i]) if i not in (7, 8) else 1) for i in r}
        x = (box[0] + box[2]) / 2 - sum(ws.values()) / 2 if not v else pg[0] + 40
        for i in r:
            s, col = INLINE[i]
            pre = text_w(s, f) - text_w(s.lstrip(), f)
            a = clamp01(g[i] * 2 - 1) if i not in (0, 6) else 1
            write(img, (x + pre * g[i], y), s.strip(), f, col, a * k, "lm", rise=0)
            out[i] = (x + pre * g[i], y - size * 0.62, x + pre * g[i] + max(1, ws[i] - pre * g[i]), y + size * 0.62)
            x += ws[i]
    return out


def s_inline_intro(img, lt, dur):
    n = "inline_intro"
    way_head(img, 0, come(lt, 0.0, 0.4))
    A, B, (nx, ny) = inline_boxes()
    tf, te, th, ts = (at(n, p, dur) for p in ("ហ្វាល់", "អេលឺមិន", "អេចមួយ", "សិក្សាថិច"))
    k = come(lt, 0.3)
    b = inline_code(img, A, k, 0, 0, 0, come(lt, te - 0.2)) if lt >= te - 0.3 else None
    if b is None:
        window(img, A, k, page=False)
        txt(img, ((A[0] + A[2]) / 2, A[1] + 31), "index.html", 26, SOFT, k, weight="Medium")
        code(img, (A[0] + A[2]) / 2, (A[1] + A[3]) / 2 + 31, WAYS[0][2], 90, come(lt, 0.5) * (1 - come(lt, te - 0.65, 0.3)))
    else:
        kh = come(lt, th - 0.1) * (1 - come(lt, ts - 0.2, 0.3))
        ring(img, union([b[0], b[6]]), SKY, kh, 7, 4)
        ring(img, b[8], SKY, kh, 7, 4)
        ring(img, b[7], GOLD, come(lt, ts - 0.05), 7, 4)
    if lt < ts:
        window(img, B, k, "index.html")
    else:
        pg = window(img, B, 1, "index.html")
        C.page_text(img, pg, 130, INK, come(lt, ts))
    notes(img, lt, nx, ny, [(tf, "ហ្វាល់ HTML", "HTML file", GOLD_HI), (te, "អេលឺមិន H1", "H1 element", SKY),
                            (ts, "មាតិកា", "Content", GOLD_HI)])
    finish(img)


def s_inline_style(img, lt, dur):
    n = "inline_style"
    way_head(img, 0, 1)
    A, B, (nx, ny) = inline_boxes()
    t1, to = at(n, "អេចមួយ", dur), at(n, "ថេកបើក", dur)
    ts, tc, tr = at(n, "ចឹងយើងដាក់", dur), at(n, "ស្តាយ ខាល័រ", dur), at(n, "រេដ", dur)
    b = inline_code(img, A, 1, seg(lt, ts, ts + 0.7), seg(lt, tc, tc + 0.7), seg(lt, tr - 0.1, tr + 0.5))
    ring(img, union(list(b.values())) if not vert() else union([b[0], b[6]]), SKY, come(lt, t1) * (1 - come(lt, to - 0.3, 0.3)), 9, 4)
    ring(img, union([b[i] for i in range(7)]), GOLD, come(lt, to - 0.05) * (1 - come(lt, ts - 0.2, 0.3)), 9, 4)
    ring(img, union([b[i] for i in range(1, 6)]), GOLD, come(lt, ts + 0.7), 7, 4)
    page(img, B, 1)
    notes(img, lt, nx, ny, [(to - 0.05, "ថេកបើក", "Opening tag", SKY), (ts, "ស្តាយ", "style attribute", GOLD_HI),
                            (tc, "ខាល័រ", "color = Property", GOLD_HI), (tr, "រេដ", "red = Value", GREEN)])
    finish(img)


def s_inline_result(img, lt, dur):
    n = "inline_result"
    way_head(img, 0, 1)
    A, B, (nx, ny) = inline_boxes()
    t = at(n, "លទ្ធផល", dur)
    b = inline_code(img, A, 1)
    ring(img, union([b[i] for i in range(1, 6)]), GOLD, 1, 7, 4)
    page(img, B, 1, come(lt, t + 0.2, 0.7))
    frame(img, B, GOLD, come(lt, t), 12, 5)
    notes(img, lt, nx, ny, [(-1, "រេដ", "red = Value", GREEN), (t, "លទ្ធផល", "Result", GOLD_HI)])
    finish(img)


def s_inline_summary(img, lt, dur):
    way_head(img, 0, 1)
    A, _, _ = inline_boxes()
    b = inline_code(img, A, 1)
    ring(img, union([b[i] for i in range(1, 6)]), GOLD, 1, 7 + 4 * math.sin(lt * 4), 5)
    box = (510, 590, 1410, 1000) if not vert() else (90, 940, 990, 1400)
    summary_card(img, box, 0, "ស្តាយ នៅក្នុង ថេក HTML", "Style inside the HTML element", come(lt, 0.3))
    finish(img)


# ================================================================ 05-07 internal
def side_boxes():
    if not vert():
        return (60, 270, 1110, 940), (1190, 320, 1860, 740), (1525, 840)
    return (60, 480, 1020, 1070), (60, 1110, 1020, 1440), (S.W / 2, 1510)


def internal_code(img, box, k, k_style=1.0, k_rule=1.0, k_color=1.0):
    p = lambda s, col=SKY, a=1.0: (s, col, a)
    return ed(img, box, k, "index.html", [
        [p("<html>")], [p("<head>")], [p("  <style>", SKY, k_style)],
        [p("    h1 ", SKY, k_rule), p("{ ", SOFT, k_rule), p("color", GOLD, k_color), p(": ", SOFT, k_color), p("red", GREEN, k_color),
         p("; ", SOFT, k_color), p("}", SOFT, k_rule)],
        [p("  </style>", SKY, k_style)], [p("</head>")], [p("<body>")],
        [p("  <h1>"), p(SAMPLE, WHITE), p("</h1>")], [p("</body>")], [p("</html>")]], 44 if not vert() else 40)


def head_rings(img, r, k):
    for i in (1, 5):
        ring(img, r[i][0], GREEN, k, 3, 4)


def s_internal_intro(img, lt, dur):
    n = "internal_intro"
    way_head(img, 1, come(lt, 0.0, 0.4))
    A, B, (nx, ny) = side_boxes()
    ts, th, t1 = at(n, "សរសេរ ស្តាយ", dur), at(n, "ហេដ", dur), at(n, "ថេក អេចមួយ", dur)
    k = come(lt, 0.2)
    ks, k1 = come(lt, ts), come(lt, t1)
    r = internal_code(img, A, k, ks, k1, 0)
    for i in (2, 4):
        ring(img, r[i][0], GOLD, ks * (1 - k1), 4, 4)
    head_rings(img, r, come(lt, th - 0.05))
    ring(img, r[3][0], GOLD, k1, 6, 4)
    page(img, B, k)
    notes(img, lt, nx, ny, [(ts, "ថេក ស្តាយ", "<style> tag", GOLD_HI), (th, "នៅក្នុង ហេដ", "Inside <head>", GREEN),
                            (t1, "ថេក អេចមួយ", "h1 = Selector", SKY)])
    finish(img)


def s_internal_example(img, lt, dur):
    v, n = vert(), "internal_example"
    way_head(img, 1, 1)
    A, B, (nx, ny) = side_boxes()
    tc, tr = at(n, "ខាល័រ រេដ", dur), at(n, "អក្សរពណ៌ក្រហម", dur)
    kc, kr = come(lt, tc), come(lt, tr - 0.2, 0.6)
    r = internal_code(img, A, 1, 1, 1, kc)
    ring(img, union(r[3]), GOLD, kc, 6, 4)
    if not v:
        arrow(img, (A[2] + 12, 530), (B[0] - 12, 530), come(lt, tr - 0.6), GOLD)
    page(img, B, 1, kr)
    frame(img, B, GOLD, come(lt, tr), 10, 5)
    notes(img, lt, nx, ny, [(tc, "ខាល័រ រេដ", "color: red;", GOLD_HI), (tr, "អក្សរពណ៌ក្រហម", "Red text", GOLD_HI)])
    finish(img)


def s_internal_summary(img, lt, dur):
    way_head(img, 1, 1)
    A, _, _ = side_boxes()
    r = internal_code(img, A, 1)
    k = come(lt, 0.3)
    ring(img, union(r[2] + r[3] + r[4]), GOLD, k, 5, 4)
    head_rings(img, r, come(lt, at("internal_summary", "ហេដ", dur) - 0.1))
    box = (1190, 350, 1860, 860) if not vert() else (60, 1120, 1020, 1580)
    summary_card(img, box, 1, "<style> នៅក្នុង <head>", "Style tag inside head", k)
    finish(img)


# ================================================================ 08-13 external
def file_row(img, x, y, w, name, k, on, typed=None):
    html = name.endswith("html")
    if on > 0:
        shape(img, on, lambda d: d.rounded_rectangle((x, y - 36, x + w, y + 36), 12, fill=(60, 100, 160, 150)))
    write(img, (x + 24, y), "<>" if html else "#", mono(32), HTML_ORANGE if html else SKY, k, "lm")
    s = name if typed is None else name[:typed]
    if s:
        write(img, (x + 82, y), s, mono(34), WHITE, k, "lm")
    return x + 82 + (text_w(s, mono(34)) if s else 0)


def s_external_intro(img, lt, dur):
    """VS Code: the explorer on the left; the new file is typed in, then opens in the editor."""
    v, n = vert(), "external_intro"
    way_head(img, 2, come(lt, 0.0, 0.4))
    box = (160, 280, 1760, 880) if not v else (50, 490, 1030, 1270)
    side = 470 if not v else 400
    t_out, t_need = at(n, "នៅខាងក្រៅ", dur), at(n, "មានហ្វាល់", dur)
    t_c, t_n = at(n, "បង្កើតហ្វាល់", dur), at(n, "ស្តាយ ដត", dur)
    k = come(lt, 0.2)
    x0, y0, x1, y1 = window(img, box, k, page=False)
    txt(img, ((box[0] + box[2]) / 2, box[1] + 31), "Visual Studio Code", 26, SOFT, k, weight="Medium")
    shape(img, k, lambda d: d.rectangle((x0 + 3, y0, x0 + side, y1 - 26), fill=(16, 34, 60, 255)))
    txt(img, (x0 + 30, y0 + 48), "EXPLORER", 28, SOFT, k, "lm")
    kc = come(lt, t_c)
    done = come(lt, t_n + 1.0)
    file_row(img, x0 + 14, y0 + 128, side - 28, "index.html", k, k * (1 - done))
    tx, ty = x0 + side, y0
    shape(img, k, lambda d: d.rectangle((tx, ty, x1 - 3, ty + 62), fill=(12, 26, 46, 255)))
    if kc > 0:
        typed = int(clamp01((lt - t_n) / 0.9) * 9)
        cx = file_row(img, x0 + 14, y0 + 208, side - 28, "style.css", 1, kc, typed)
        if done < 1:
            shape(img, kc, lambda d: d.rounded_rectangle((x0 + 14, y0 + 172, x0 + side - 14, y0 + 244), 12, outline=GOLD + (255,), width=3))
            if int(lt * 2.5) % 2 == 0:
                shape(img, 1, lambda d: d.line((cx + 6, y0 + 190, cx + 6, y0 + 226), fill=WHITE + (255,), width=3))
        txt(img, (x0 + 30, y0 + 300), "+ New File", 32, GOLD_HI, kc * (1 - done), "lm", "Medium")
    a = 1 - done
    if a > 0.02:
        txt(img, (tx + 34, ty + 31), "index.html", 28, WHITE, k * a, "lm", "Medium")
        f = mono(38 if not v else 25)
        for i, (s, col) in enumerate((("<html>", SKY), ("<body>", SKY), (f"  <h1>{SAMPLE}</h1>", WHITE), ("</body>", SKY), ("</html>", SKY))):
            ind = text_w("  ", f) if s.startswith(" ") else 0
            write(img, (tx + 34 + ind, ty + 130 + i * 64), s.strip(), f, col, k * a, "lm")
    if done > 0:
        txt(img, (tx + 34, ty + 31), "style.css", 28, WHITE, done, "lm", "Medium")
        write(img, (tx + 34, ty + 130), "1", mono(36), (90, 112, 144), done, "lm")
        shape(img, done, lambda d: d.line((tx + 84, ty + 108, tx + 84, ty + 152), fill=WHITE + (255,), width=3))
        write(img, ((tx + x1) / 2, (ty + y1) / 2 + 30), "style.css", mono(84 if not v else 72), GREEN, done)
    notes(img, lt, S.W / 2, 935 if not v else 1350, [(t_out, "សរសេរ ស្តាយ នៅខាងក្រៅ", "Style outside the HTML file", GOLD_HI),
                                                    (t_need, "ហ្វាល់ CSS មួយ", "One CSS file", GOLD_HI), (t_n, "ស្តាយ ដត ស៊ីអេសអេស", "style.css", GREEN)], 46)
    finish(img)


def two_boxes():
    """index.html, style.css, browser, label position."""
    if not vert():
        return (60, 270, 1130, 760), (60, 800, 1130, 1010), (1220, 330, 1860, 760), (1540, 850)
    return (60, 480, 1020, 910), (60, 940, 1020, 1130), (60, 1170, 1020, 1470), (S.W / 2, 1535)


def link_code(img, box, k, a_link=1.0, a_rel=1.0, a_sheet=1.0, a_href=1.0, a_file=1.0):
    p = lambda s, col=SKY, a=1.0: (s, col, a)
    return ed(img, box, k, "index.html", [
        [p("<head>")], [p("  <link ", SKY, a_link), p("rel=", GOLD, a_rel), p('"stylesheet"', GREEN, a_sheet)],
        [p("        href=", GOLD, a_href), p('"style.css"', GREEN, a_file), p(">", SKY, a_link)],
        [p("</head>")], [p("<body>")], [p("  <h1>"), p(SAMPLE, WHITE), p("</h1>")], [p("</body>")]], 42 if not vert() else 38)


def css_code(img, box, k, a_sel=0.0, a_rule=0.0):
    r = ed(img, box, k, "style.css", [[("h1 ", SKY, a_sel), ("{ ", SOFT, a_sel), ("color", GOLD, a_rule), (": ", SOFT, a_rule),
                                      ("red", GREEN, a_rule), ("; ", SOFT, a_rule), ("}", SOFT, a_sel)]], 54)
    return r[0]


def connect(img, r, box, k):
    """Glowing line from href="style.css" down to the style.css file."""
    if k <= 0:
        return
    b = r[2][1]
    x0, y0, x1, y1 = r[2][2][2] + 14, (b[1] + b[3]) / 2, box[2] - 70, box[1]
    a, c = clamp01(k * 2), clamp01(k * 2 - 1)
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((x0, y0, x0 + (x1 - x0) * a, y0), fill=GOLD + (255,), width=7)
    if c > 0:
        d.line((x1, y0 - 3, x1, y0 + (y1 - 14 - y0) * c), fill=GOLD + (255,), width=7)
    if c >= 1:
        d.polygon([(x1 - 18, y1 - 28), (x1 + 18, y1 - 28), (x1, y1 - 2)], fill=GOLD + (255,))
    bloom(img, lay, 14, 0.8)
    img.alpha_composite(lay)


def s_external_link(img, lt, dur):
    n = "external_link"
    way_head(img, 2, 1)
    A, F, B, (nx, ny) = two_boxes()
    tl, tr, ts = at(n, "សរសេរ លីង", dur), at(n, "រ៉េល", dur), at(n, "ស្តាយ ស៊ីត", dur)
    th, tp = at(n, "អេចរេហ្វ", dur), at(n, "កំណត់ទីតាំង", dur)
    k = come(lt, 0.0, 0.4)
    kl, kr, ks, kh = (come(lt, t - 0.05) for t in (tl, tr, ts, th))
    r = link_code(img, A, k, kl, kr, ks, kh, 0)
    ring(img, r[1][0], SKY, kl * (1 - come(lt, tr - 0.2, 0.3)), 5, 4)
    ring(img, union(r[1][1:]) if lt >= ts else r[1][1], GOLD, kr * (1 - come(lt, th - 0.2, 0.3)), 5, 4)
    ring(img, r[2][0], GOLD, kh, 5, 4)
    css_code(img, F, k)
    ring(img, F, GREEN, come(lt, tp), 8, 5)
    page(img, B, k, 0, 0.64)
    notes(img, lt, nx, ny, [(tl, "ថេក លីង", "<link> tag", SKY), (tr, "រ៉េល", "rel = relationship", GOLD_HI), (ts, "ស្តាយ ស៊ីត", "stylesheet", GREEN),
                            (th, "អេចរេហ្វ", "href attribute", GOLD_HI), (tp, "ទីតាំងហ្វាល់ CSS", "Location of the CSS file", GREEN)], 48)
    finish(img)


def s_external_connect(img, lt, dur):
    n = "external_connect"
    way_head(img, 2, 1)
    A, F, B, (nx, ny) = two_boxes()
    t1, t2, t3 = at(n, "នៅទីនេះ", dur), at(n, "ស្តាយ ដត", dur), at(n, "លីង", dur)
    r = link_code(img, A, 1, 1, 1, 1, 1, come(lt, t2))
    css_code(img, F, 1)
    ring(img, F, GREEN, 1, 8, 5)
    ring(img, r[2][1], GREEN, come(lt, t2 + 0.1), 4, 4)
    connect(img, r, F, seg(lt, t2 + 0.7, t2 + 1.7))
    page(img, B, 1, 0, 0.64)
    notes(img, lt, nx, ny, [(t1, "ហ្វាល់ CSS នៅទីនេះ", "The CSS file is here", GREEN), (t2, "ស្តាយ ដត ស៊ីអេសអេស", "style.css", GREEN),
                            (t3, "លីង រួចហើយ", "Linked!", GOLD_HI)], 48)
    finish(img)


def s_external_code(img, lt, dur):
    n = "external_code"
    way_head(img, 2, 1)
    A, F, B, (nx, ny) = two_boxes()
    t1, tc, tr = at(n, "ថេក អេចមួយ", dur), at(n, "ខាល័រ រេដ", dur), at(n, "យើងឃើញថា", dur)
    r = link_code(img, A, 1)
    connect(img, r, F, 1)
    k1, kc = come(lt, t1), come(lt, tc)
    b = css_code(img, F, 1, k1, kc)
    ring(img, F, GREEN, 1 - k1, 8, 5)
    ring(img, b[0], SKY, k1 * (1 - kc), 6, 4)
    ring(img, union(b[2:6]), GOLD, kc, 6, 4)
    page(img, B, 1, come(lt, tr, 0.6), 0.64)
    frame(img, B, GOLD, come(lt, tr), 10, 5)
    notes(img, lt, nx, ny, [(t1, "ថេក អេចមួយ", "h1 = Selector", SKY), (tc, "ខាល័រ រេដ", "color: red;", GOLD_HI), (tr, "អក្សរពណ៌ក្រហម", "Red text", GOLD_HI)], 48)
    finish(img)


def s_external_summary(img, lt, dur):
    n = "external_summary"
    way_head(img, 2, 1)
    A, F, _, _ = two_boxes()
    r = link_code(img, A, 1)
    connect(img, r, F, 1)
    css_code(img, F, 1, 1, 1)
    ring(img, F, GREEN, come(lt, at(n, "ហ្វាល់", dur)), 8, 5)
    ring(img, union(r[1] + r[2][:2]), GOLD, come(lt, at(n, "លីង", dur)), 5, 4)
    box = (1220, 320, 1860, 880) if not vert() else (60, 1175, 1020, 1615)
    summary_card(img, box, 2, "ហ្វាល់ CSS + ថេក លីង", "Separate file + link tag", come(lt, 0.3))
    finish(img)


def s_external_more_properties(img, lt, dur):
    v, n = vert(), "external_more_properties"
    way_head(img, 2, 1)
    A, B, (nx, ny) = side_boxes()
    tp, tf, t5 = at(n, "ប្រូភើធី", dur), at(n, "ហ្វុនសាយ", dur), at(n, "ហាសិប", dur)
    tr, tc = at(n, "លទ្ធផល", dur), at(n, "អក្សរពណ៌ក្រហម", dur)
    kf, k5 = come(lt, tf), come(lt, t5)
    p = lambda s, col=SKY, a=1.0: (s, col, a)
    r = ed(img, A, 1, "style.css", [[p("h1 "), p("{", SOFT)], [p("  color", GOLD), p(": ", SOFT), p("red", GREEN), p(";", SOFT)],
                                    [p("  font-size", GOLD, kf), p(": ", SOFT, kf), p("50px", GREEN, k5), p(";", SOFT, k5)], [p("}", SOFT)]], 66)
    ring(img, r[1][0], GOLD, come(lt, tp) * (1 - kf), 6, 4)
    ring(img, r[2][0], GOLD, kf * (1 - k5), 6, 4)
    ring(img, union(r[2]), GOLD, k5, 6, 4)
    if not v:
        arrow(img, (A[2] + 12, 530), (B[0] - 12, 530), come(lt, t5 + 0.3), GOLD)
    page(img, B, 1, 1, 0.64 + 0.36 * ease_io(seg(lt, t5 + 0.4, t5 + 1.2)))     # 32px (normal h1) -> 50px, true to scale
    frame(img, B, GOLD, come(lt, tr), 10, 5)
    notes(img, lt, nx, ny, [(tp, "ប្រូភើធី", "Property", GOLD_HI), (tf, "ហ្វុនសាយ", "font-size", GOLD_HI), (t5, "ហាសិប ភិចសែល", "50px", GREEN),
                            (tc, "ពណ៌ក្រហម + 50px", "color + font-size", GOLD_HI)])
    finish(img)


# ================================================================ 14 summary + ending
def s_summary(img, lt, dur):
    v, W, n = vert(), S.W, "summary"
    t_b, t_e = at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, t_e, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        heading(img, "សង្ខេបមេរៀន", "HTML & CSS Integration", k)
        B = (530, 290, 1170, 720) if not v else (120, 480, 960, 810)
        page(img, B, k, 1)
        for i, (kh, en, c, _) in enumerate(WAYS):
            kk = come(lt, 0.3 + i * 0.35) * out
            b = (1210, 290 + i * 215, 1850, 485 + i * 215) if not v else (60, 850 + i * 135, 1020, 970 + i * 135)
            card(img, b, kk, GOLD, glow=0.4)
            my = (b[1] + b[3]) / 2
            shape(img, kk, lambda d: d.ellipse((b[0] + 28, my - 38, b[0] + 104, my + 38), fill=GOLD + (255,)))
            txt(img, (b[0] + 66, my), str(i + 1), 46, NAVY, kk)
            txt(img, (b[0] + 134, my - 26), kh, 46 if not v else 40, WHITE, kk, "lm")
            txt(img, (b[0] + 134, my + 33), en, 36, GOLD_HI, kk, "lm", "Medium")
            code(img, b[2] - (140 if not v else 200), my, c, 44, kk, 230 if not v else 340)
        kb = come(lt, t_b) * out
        if not v:
            person(img, 190, 560, 88, k, lt, wave=lt > t_b)
            pair(img, 850, 830, "ជួបគ្នានៅវីដេអូបន្ទាប់!", "See you in the next video", 56, kb, GOLD_HI)
        else:
            person(img, 230, 1400, 70, k, lt, wave=lt > t_b)
            pair(img, 720, 1430, "ជួបគ្នាវីដេអូបន្ទាប់!", "See you in the next video", 50, kb, GOLD_HI)
    end_card(img, come(lt, t_e + 0.4), lt, t_e + 0.4)
    finish(img)


SCENES = {k[2:]: f for k, f in list(globals().items()) if k.startswith("s_") and callable(f)}
OWN_KEYWORDS = set(SCENES)
