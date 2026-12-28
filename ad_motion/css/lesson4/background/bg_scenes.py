"""CSS Backgrounds (CSS lesson 04, second part, Seksaa Tech): motion style 1 `clean`, same look as css/lesson4/colors. 16:9 only.
One function per script line, s00..s19; SCENES maps the scene names to them. Pictures reused from css/lesson4/background_scenes.py.
Screen text is English; only two or three small explanation lines are Khmer (user 2026-12-28: not many Khmer titles).
"""
import json, math, pathlib, sys, types

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parents[1] / f"lesson{i}") for i in (1, 2, 3, 4, 5, 6, 7, 9)]
import background_scenes as L4  # noqa: E402
from integration_scenes import ed  # noqa: E402
from position_scenes import (S, GOLD, GOLD_HI, SKY, SOFT, GREEN, WHITE, NOTES, C, background, brand_corner, come, mono, txt, write, pair,  # noqa: E402,F401
                             shape, card, ring, union, finish, person, tag_pill, end_card, title, say)
from background_scenes import (A, B, WIDE, PLAIN, BLUE_BG, COVER, AUTO, URL, STAR, REPEATS, Image, ImageDraw, bg_im, clamp01, css, frame,  # noqa: E402
                               mark, photo, put, room, scroller, stage, swing, tile, tiled, val, window)

LEAD, PAD = C.LEAD, C.PAD
L4.L3 = types.SimpleNamespace(ed=ed)      # this editor keeps the places of hidden parts, so ";" never slides over the value
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
VO = {l["id"]: l for l in LINES}
HOLDS = {**{f"{i:02d}": 0.6 for i in range(1, 18)}, "06": 1.0, "11": 0.8, "13": 1.0, "17": 1.0, "18": 1.0, "19": 3.2}
HOLD = {VO[i]["scene"]: h for i, h in HOLDS.items()}
CUES = set()
HEADS = ["Background Color", "Background Image", "Background Size & Position", "Background Repeat", "Background Attachment"]


def at(n, phrase, dur, nth=0):
    """Seconds into the scene when the voice says `phrase` (its nth place in the line)."""
    CUES.add((n, phrase))
    vo, i = VO[n]["vo"], -1
    for _ in range(nth + 1):
        i = vo.index(phrase, i + 1)
    lead = LEAD if n == "00" else 0.0
    return lead + L4._weight(vo[:i]) / L4._weight(vo) * max(0.5, dur - lead - PAD - HOLDS.get(n, 0.0))


def head(img, i, k=1):
    title(img, f"{i + 1}. {HEADS[i]}", k)


@L4.functools.lru_cache(maxsize=4)
def long_content(w, h):
    """Six content cards on a page two windows long; text and lines stay inside the cards at every window size."""
    lay = Image.new("RGBA", (w, h * 2), (0, 0, 0, 0))
    d, ch = ImageDraw.Draw(lay), h * 2 / 6
    for i in range(6):
        y, c = i * ch + ch * 0.11, ch * 0.78
        d.rounded_rectangle((w * 0.12, y, w * 0.88, y + c), 20, fill=(255, 255, 255, 225))
        d.text((w * 0.17, y + c * 0.28), f"Content {i + 1}", font=L4.font(int(c * 0.34)), fill=L4.INK + (255,), anchor="lm")
        for j, f in enumerate((0.62, 0.48)):
            yy = y + c * (0.56 + 0.2 * j)
            d.rounded_rectangle((w * 0.17, yy, w * (0.17 + f), yy + c * 0.09), 5, fill=(176, 186, 206, 255))
    return lay


L4.long_content = long_content


def example(img, lt, dur, n, i, decls, cues, size=56, shown=PLAIN):
    """Code of the body rule, typed as the voice names it. cues = [(phrase, parts, colour, big label, small label)]."""
    head(img, i)
    ts = [at(n, p, dur) for p, *_ in cues]
    a = {}
    for (_, parts, *_), t in zip(cues, ts):
        for m in parts:
            if m != "sel":
                a.setdefault(m, come(lt, t, 0.6))
    b = css(img, A, come(lt, 0.0, 0.4), "body", decls, a, size)
    for j, ((_, parts, col, *_), t) in enumerate(zip(cues, ts)):
        off = come(lt, ts[j + 1] - 0.1, 0.3) if j + 1 < len(ts) else 0
        ring(img, b[parts[0]] if parts[0] != "u" else union([b[m] for m in parts]), col, come(lt, t + 0.3) * (1 - off), 7, 4)
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, shown)])
    say(img, lt, [(t, big, small, col) for (_, _, col, big, small), t in zip(cues, ts)])
    finish(img)


# ================================================================ 00
def s00(img, lt, dur):
    """Everything is on screen from frame 0; the website gets a colour, then a picture."""
    n = "00"
    tag_pill(img, S.W / 2, 100, "មេរៀនទី ៤ · Lesson 04", 44, GOLD, 1)
    txt(img, (S.W / 2, 200), "CSS Backgrounds", 96, WHITE)
    txt(img, (S.W / 2, 296), "Colors and images behind your page", 46, GOLD_HI)
    person(img, 330, 600, 118, 1, lt, wave=lt < 2.6)
    stage(img, (660, 375, 1800, 880), 1, lt, [(0, PLAIN), (at(n, "កំណត់ពណ៌", dur), BLUE_BG), (at(n, "រូបភាព", dur), COVER)])
    finish(img)


# ================================================================ 1 colour
def s01(img, lt, dur):
    n = "01"
    head(img, 0, come(lt, 0.0, 0.4))
    t, tp = at(n, "កំណត់ពណ៌", dur), at(n, "background-color", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, PLAIN), (t + 0.3, BLUE_BG)])
    frame(img, WIDE, GOLD, come(lt, t), 12, 6)
    say(img, lt, [(t, "The Color Behind the Page", "ពណ៌ផ្ទៃខាងក្រោយ", GOLD_HI), (tp, "Property", "background-color", GOLD)])
    finish(img)


def s02(img, lt, dur):
    example(img, lt, dur, "02", 0, [("background-color", val("blue"), True)],
            [("body", ("sel",), SKY, "Selector", "body"), ("background-color", ("p0",), GOLD, "Property", "background-color"),
             ("blue", ("v0",), GREEN, "Value", "blue"), ("Body ទាំងមូល", ("sel",), SKY, "The Whole Page", "body = everything you see")], 64)


def s03(img, lt, dur):
    n = "03"
    head(img, 0)
    steps = [(at(n, "ផ្ទៃខាងក្រោយ", dur), "blue", "Result: Blue Background", "background-color: blue;", SKY), (at(n, "Color Names", dur), "blue", "Color Name", "blue", GOLD_HI),
             (at(n, "ហិចសា", dur), "#0000ff", "HEX Color", "#0000ff", GOLD_HI), (at(n, "RGB", dur), "rgb(0, 0, 255)", "RGB Color", "rgb(0, 0, 255)", GOLD_HI)]
    now = max([0] + [j for j, s in enumerate(steps) if lt >= s[0]])
    k = 1.0 if now < 2 else come(lt, steps[now][0], 0.4)
    b = css(img, A, 1, "body", [("background-color", val(steps[now][1]), True)], {"v0": k}, 64)
    mark(img, b, "v0", GREEN, come(lt, steps[max(now, 1)][0]) if now else 0)
    stage(img, B, 1, lt, [(0, PLAIN), (steps[0][0], BLUE_BG)])
    frame(img, B, GOLD, come(lt, steps[0][0]) * (1 - come(lt, steps[1][0], 0.4)), 10, 5)
    say(img, lt, [(t, big, small, col) for t, _, big, small, col in steps])
    finish(img)


# ================================================================ 2 image
def s04(img, lt, dur):
    n = "04"
    head(img, 1, come(lt, 0.0, 0.4))
    t1, t = at(n, "ក្រៅពី", dur), at(n, "ប្រើរូបភាព", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, PLAIN), (t1, BLUE_BG), (t, COVER)])
    frame(img, WIDE, GOLD, come(lt, t), 12, 6)
    say(img, lt, [(t1, "Background Color", "a color behind the page", SKY), (t, "Background Image", "a picture behind the page", GOLD_HI)])
    finish(img)


def s05(img, lt, dur):
    example(img, lt, dur, "05", 1, [("background-image", URL, True)],
            [("នៅក្នុង Code", ("sel",), SKY, "Selector", "body"), ("background-image", ("p0",), GOLD, "Property", "background-image"),
             ("url", ("u", "u2"), SKY, "url( )", "ទីតាំងរបស់រូបភាព"), ("background ដត", ("f",), GREEN, "Image File", "background.jpg")])


def s06(img, lt, dur):
    n = "06"
    head(img, 1)
    t, t2 = at(n, "រូបភាព", dur), at(n, "Body", dur)
    b = css(img, A, 1, "body", [("background-image", URL, True)], size=56)
    mark(img, b, "f", GREEN, come(lt, t) * (1 - come(lt, t2, 0.3)))
    mark(img, b, "sel", SKY, come(lt, t2))
    stage(img, B, 1, lt, [(0, PLAIN), (t, AUTO)])
    frame(img, B, GOLD, come(lt, t), 10, 5)
    say(img, lt, [(t, "Result: Background Image", "background.jpg", GOLD_HI)])
    finish(img)


# ================================================================ 3 size + position
@L4.functools.lru_cache(maxsize=2)
def small_photo(w):
    return photo().resize((w, w // 2), Image.LANCZOS)


def s07(img, lt, dur):
    n = "07"
    head(img, 2, come(lt, 0.0, 0.4))
    t1, t2, ts, tp = at(n, "Background Size", dur), at(n, "Background Position", dur), at(n, "កំណត់ទំហំ", dur), at(n, "ទីតាំង", dur)
    for j, (en, small, t, tt) in enumerate((("background-size", "how big is the image?", t1, ts), ("background-position", "where is the image?", t2, tp))):
        x0, k = 80 + j * 900, max(0.35 * come(lt, 0.1), come(lt, t))
        on = come(lt, tt) * (1 - (come(lt, tp, 0.3) if j == 0 else 0))
        box = (x0, 270, x0 + 860, 740)
        pg = window(img, box, k, "index.html")
        w, h = room(pg)
        im, q = Image.new("RGBA", (w, h), (236, 241, 252, 255)), max(0.0, lt - t)
        s = 0.30 + 0.62 * (0.5 - 0.5 * math.cos(q * 1.7)) if j == 0 else 0.42
        ph = photo().resize((int(w * s), int(w * s * 0.5)), Image.BILINEAR)
        fx, fy = (0.5, 0.5) if j == 0 else (0.5 - 0.5 * math.cos(q * 1.5), 0.5 - 0.5 * math.cos(q * 0.75))
        px, py = int((w - ph.width) * fx), int((h - ph.height) * fy)
        im.paste(ph, (px, py))
        ImageDraw.Draw(im).rectangle((px, py, px + ph.width - 1, py + ph.height - 1), outline=GOLD + (255,), width=6)
        put(img, pg, im, k)
        frame(img, box, GOLD, on, 8, 5)
        write(img, (x0 + 430, 825), en, mono(54), GOLD_HI, k)
        txt(img, (x0 + 430, 900), small, 42, WHITE, come(lt, tt), weight="Medium")
    finish(img)


SIZE = [("background-image", URL, True), ("background-size", val("cover"), False), ("background-position", val("center", "v1"), False)]


def s08(img, lt, dur):
    n = "08"
    head(img, 2)
    t1, tv, tw, t2, tc = at(n, "background-size", dur), at(n, "cover", dur), at(n, "គ្របដណ្តប់", dur), at(n, "background-position", dur), at(n, "center", dur)
    b = css(img, A, come(lt, 0.0, 0.4), "body", SIZE, dict(p1=come(lt, t1), v0=come(lt, tv), p2=come(lt, t2), v1=come(lt, tc)), 52)
    mark(img, b, "p1", GOLD, come(lt, t1 + 0.3) * (1 - come(lt, tv + 0.2, 0.3)))
    mark(img, b, "v0", GREEN, come(lt, tv + 0.3) * (1 - come(lt, t2 - 0.1, 0.3)))
    mark(img, b, "p2", GOLD, come(lt, t2 + 0.3) * (1 - come(lt, tc + 0.2, 0.3)))
    mark(img, b, "v1", GREEN, come(lt, tc + 0.3))
    stage(img, B, come(lt, 0.0, 0.4), lt, [(0, AUTO)])
    say(img, lt, [(t1, "Size", "background-size", GOLD_HI), (tw, "cover", "គ្របដណ្តប់ផ្ទៃទាំងមូល", GREEN), (t2, "Position", "background-position", GOLD_HI), (tc + 0.5, "center", "in the middle", GREEN)])
    finish(img)


def s09(img, lt, dur):
    n = "09"
    head(img, 2)
    t, tc, te = at(n, "គ្របដណ្តប់", dur), at(n, "ចំកណ្តាល", dur), at(n, "វាជួយ", dur)
    pg = stage(img, WIDE, 1, lt, [(0, AUTO), (t, COVER)])
    frame(img, WIDE, GOLD, come(lt, t) * (1 - come(lt, tc, 0.3)) + come(lt, te), 12, 6)
    kc, cx, cy = come(lt, tc) * (1 - come(lt, te, 0.3)), (pg[0] + pg[2]) / 2, (pg[1] + pg[3]) / 2
    shape(img, kc, lambda d: (d.line((cx, pg[1] + 6, cx, pg[3] - 6), fill=GOLD + (255,), width=5), d.line((pg[0] + 6, cy, pg[2] - 6, cy), fill=GOLD + (255,), width=5)))
    say(img, lt, [(0.0, "Before", "the image repeats", SOFT), (t, "Full Page", "background-size: cover;", GOLD_HI), (tc, "In the Center", "background-position: center;", GOLD_HI), (te, "Fits the Website", "clean and beautiful", GREEN)])
    finish(img)


# ================================================================ 4 repeat
def s10(img, lt, dur):
    n = "10"
    head(img, 3, come(lt, 0.0, 0.4))
    t0, t1, t2, td = at(n, "background-repeat", dur), at(n, "ដដែលៗ", dur), at(n, "តែម្តង", dur), at(n, "តម្លៃ Default", dur)
    stage(img, WIDE, come(lt, 0.1), lt, [(0, tiled("no-repeat")), (t1 - 0.2, tiled("repeat")), (t2 - 0.2, tiled("no-repeat")), (td + 0.4, tiled("repeat"))])
    frame(img, WIDE, GOLD, come(lt, td), 12, 6)
    say(img, lt, [(t0, "Property", "background-repeat", GOLD), (t1, "Again and Again", "បង្ហាញដដែលៗ", GOLD_HI), (t2, "Only Once", "one image", GOLD_HI), (td, "Default Value", "repeat", GREEN)])
    finish(img)


REP = [("repeat", "both directions", "ទីមួយ"), ("no-repeat", "only once", "ទីពីរ"), ("repeat-x", "left to right", "ទីបី"), ("repeat-y", "top to bottom", "ទីបួន")]


def s11(img, lt, dur):
    n = "11"
    title(img, "background-repeat: 4 Values")
    ts = [at(n, r[2], dur) for r in REP]
    now = sum(lt >= t for t in ts) - 1
    for j, (s, small, _) in enumerate(REP):
        x, k = 50 + j * 462, max(0.35 * come(lt, 0.1 + j * 0.1), come(lt, ts[j]))
        box = (x, 270, x + 434, 690)
        pg = window(img, box, k, "index.html")
        w, h = room(pg)
        q, on = 86, clamp01((lt - ts[j]) / 1.4)
        im = Image.new("RGBA", (w, h), (244, 247, 255, 255))
        rx, ry = REPEATS[s]
        for b in range(5 if ry else 1):
            for a in range(6 if rx else 1):                          # copies appear one after the other
                if ((a + b) / 9 <= on * 1.01 and on > 0 or (a, b) == (0, 0)) and a * q < w and b * q < h:
                    im.alpha_composite(tile(q), (a * q, b * q))
        put(img, pg, im, k)
        frame(img, box, GOLD, 1.0 if j == now else 0.0, 8, 5)
        write(img, (x + 217, 765), s, mono(52), GOLD_HI, k)
        txt(img, (x + 217, 845), small, 42, WHITE, come(lt, ts[j]), weight="Medium")
    finish(img)


def s12(img, lt, dur):
    example(img, lt, dur, "12", 3, [("background-image", STAR, True), ("background-repeat", val("no-repeat"), False)],
            [("background-image", ("p0", "u", "f", "u2"), GOLD, "Add the Image", "background-image"), ("background-repeat", ("p1",), GOLD, "Property", "background-repeat"),
             ("no-repeat", ("v0",), GREEN, "Value", "no-repeat = only once")])


def s13(img, lt, dur):
    n = "13"
    head(img, 3)
    t, t2 = at(n, "រូបភាព Background", dur), at(n, "ហើយមិន", dur)
    for j, (s, small) in enumerate((("no-repeat", "Only Once"), ("repeat", "Again and Again (Default)"))):
        x, k = 80 + j * 900, 1.0 if j == 0 else max(0.35, come(lt, t2))
        box = (x, 260, x + 860, 760)
        stage(img, box, k, lt, [(0, PLAIN), (t, tiled(s))] if j == 0 else [(0, tiled(s))])
        if j == 0:
            frame(img, box, GOLD, come(lt, t), 8, 5)
        pair(img, x + 430, 850, small, f"background-repeat: {s};", 52, come(lt, t if j == 0 else t2), GOLD_HI if j == 0 else WHITE)
    finish(img)


# ================================================================ 5 attachment
def s14(img, lt, dur):
    n = "14"
    head(img, 4, come(lt, 0.0, 0.4))
    t0, tm, ts = at(n, "background-attachment", dur), at(n, "ផ្លាស់ទី", dur), at(n, "Scroll", dur)
    scroller(img, WIDE, come(lt, 0.1), swing(lt, t0, 6.0), False)
    say(img, lt, [(t0, "Property", "background-attachment", GOLD), (tm, "Move or Stay?", "ផ្លាស់ទី ឬនៅថេរ", GOLD_HI), (ts, "Scroll the Page", "watch the background", SKY)])
    finish(img)


def s15(img, lt, dur):
    n = "15"
    title(img, "background-attachment: 2 Values")
    t1, t2 = at(n, "scroll គឺ", dur), at(n, "ចំណែក fixed", dur)
    for j, (s, small, t, a) in enumerate((("scroll", "moves with the page (Default)", t1, come(lt, at(n, "scroll", dur))), ("fixed", "the image stays in place", t2, come(lt, at(n, "fixed", dur))))):
        x = 80 + j * 900
        box = (x, 260, x + 860, 760)
        scroller(img, box, max(0.35, a), swing(lt, t1, 5.0), j == 1)
        frame(img, box, GOLD, come(lt, t) * (1 - (come(lt, t2, 0.3) if j == 0 else 0)), 8, 5)
        write(img, (x + 430, 840), s, mono(58), GOLD_HI, a)
        txt(img, (x + 430, 920), small, 44, WHITE, come(lt, t), weight="Medium")
    finish(img)


def s16(img, lt, dur):
    example(img, lt, dur, "16", 4, [("background-image", URL, True), ("background-attachment", val("fixed"), False)],
            [("background-image", ("p0", "u", "f", "u2"), GOLD, "Add the Image", "background-image"), ("background-attachment", ("p1",), GOLD, "Property", "background-attachment"),
             ("fixed", ("v0",), GREEN, "Value", "fixed = stays in place")], 52)


def s17(img, lt, dur):
    n = "17"
    head(img, 4)
    t, t1, t2 = at(n, "Scroll", dur), at(n, "Background Image", dur), at(n, "មាតិកា", dur)
    scroller(img, WIDE, 1, swing(lt, t, 5.0), True)
    frame(img, WIDE, GOLD, come(lt, t1) * (1 - come(lt, t2, 0.3)), 12, 6)
    say(img, lt, [(t, "Scroll the Page", "up and down", SKY), (t1, "The Background Stays", "background-attachment: fixed;", GOLD_HI), (t2, "The Content Moves", "Content 1, 2, 3...", GREEN)])
    finish(img)


# ================================================================ 18-19
@L4.functools.lru_cache(maxsize=8)
def thumb(j, w=500, h=170):
    """Small picture of one property."""
    if j == 1 or j == 5:
        im = bg_im(w, h, "cover").copy()
        if j == 5:                                                   # content cards that move over the picture
            d = ImageDraw.Draw(im)
            for y in (18, 72, 126):
                d.rounded_rectangle((90, y, w - 90, y + 38), 8, fill=(255, 255, 255, 235))
        return im
    if j == 0:
        return bg_im(w, h, (0, 0, 255)).copy()
    if j == 4:
        return bg_im(w, h, "repeat", 57).copy()
    im = Image.new("RGBA", (w, h), (236, 241, 252, 255))
    pw = 290 if j == 2 else 150
    p, x = small_photo(pw), (w - pw) // 2
    y = (h - pw // 2) // 2
    im.paste(p, (x, y))
    d = ImageDraw.Draw(im)
    d.rectangle((x, y, x + pw - 1, y + pw // 2 - 1), outline=GOLD + (255,), width=4)
    if j == 3:
        d.line((w / 2, 0, w / 2, y), fill=GOLD + (255,), width=3); d.line((w / 2, y + pw // 2, w / 2, h), fill=GOLD + (255,), width=3)
        d.line((0, h / 2, x, h / 2), fill=GOLD + (255,), width=3); d.line((x + pw, h / 2, w, h / 2), fill=GOLD + (255,), width=3)
    return im


SUM = ["Background Color", "Background Image", "Background Size", "Background Position", "Background Repeat", "Background Attachment"]


def s18(img, lt, dur):
    n = "18"
    title(img, "Summary", come(lt, 0.0, 0.4))
    ts = [at(n, s, dur) for s in SUM]
    now = sum(lt >= t for t in ts) - 1
    for j, s in enumerate(SUM):
        x, y = 90 + (j % 3) * 590, 235 + (j // 3) * 375
        k, on = max(0.35 * come(lt, 0.1 + j * 0.06), come(lt, ts[j] - 0.1)), 1.0 if j == now else 0.0
        card(img, (x, y, x + 560, y + 350), k, GOLD if on else WHITE, glow=on)
        L4.paste_alpha(img, thumb(j), (x + 30, y + 28), k)
        txt(img, (x + 280, y + 242), s, 44, WHITE, k)
        write(img, (x + 280, y + 302), s.lower().replace(" ", "-"), mono(35), GREEN, k)
    finish(img)


def s19(img, lt, dur):
    n = "19"
    t0, tt, tb, te = at(n, "រចនា", dur), at(n, "សូមអរគុណ", dur), at(n, "ជួបគ្នា", dur), dur - 3.0
    out = 1 - come(lt, te, 0.5)
    k = come(lt, 0.0, 0.4) * out
    if k > 0:
        title(img, "CSS Backgrounds", k)
        person(img, 330, 520, 120, k, lt, wave=lt > tt)
        stage(img, (700, 240, 1804, 830), k, lt, [(0, PLAIN), (min(0.8, t0 - 1), BLUE_BG), (t0, COVER)], "my-website.html")
        pair(img, 330, 940, "Thank You", "for watching this lesson", 54, come(lt, tt) * (1 - come(lt, tb - 0.3, 0.3)) * out, GOLD_HI)
        pair(img, 330, 940, "See You Next Lesson", "Seksaa Tech", 46, come(lt, tb) * out, GOLD_HI)
    end_card(img, come(lt, te + 0.4), lt, te + 0.4)
    finish(img)


SCENES = {l["scene"]: globals()["s" + l["id"]] for l in LINES}
OWN_KEYWORDS = set(SCENES)
