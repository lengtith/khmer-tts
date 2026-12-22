"""iInvited BRANDING ad: scenes.  9:16 only, Maly `ads` voice, no subtitles, no music (user adds).

Purpose card: purpose.json (branding; one message: a rich, world-class app built by Cambodian experts).
Look (NEW, 2026-12-22): bright ivory gallery space, soft depth of field, glossy cards; brand pink only in the
logo/accents. Earlier ads were all dark or pink/maroon: never borrow their backgrounds.

Thumbnails = the 76 published PRODUCTION templates (e-invitation session, 2026-12-22, read-only, owner OK),
in rec/brand/thumbs/<occasion>_<name>.png. Real counts: 76 total; wedding 52, birthday 7, housewarming 4,
ceremony 4, engagement 2, graduation 2, anniversary 2, grand-opening 2, baby-shower 1.
- EXCLUDE (never loaded): BNI (another organisation's logo), Kenor Cafe (a business name).
- BACK ONLY (small, blurred back layer; never hero/front): burned designs (SN = royal-burgundy, angkor),
  cover-only designs, and designs with an English typo (graduation "Caremony", soksan "INVITAION").
The phone's home screen is REDRAWN from the real app layout (rec/promo/p01_browse) with these thumbnails, because
the dev app draws broken cards (user OK 2026-12-22 to build it in code). No prices, no "uses", no template names.
"""
import functools, json, math, os, pathlib, random, sys

os.environ.pop("HORIZONTAL", None)                       # 9:16 only
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "sync"), str(ROOT)]
import sync_theme as T  # noqa: E402
from sync_theme import put, seg, ease_io, ease_out, PINK, INK, WHITE, MUTED  # noqa: E402

W, H, FPS = 1080, 1920, 30
LINES = json.loads((D / "script.json").read_text())
THUMBS = pathlib.Path(os.environ.get("BRAND_THUMBS", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/brand/thumbs"))

EXCLUDE = {"wedding_bni-business-marching", "grand-opening_first-impression"}
BACK_ONLY = {"wedding_royal-burgundy", "wedding_angkor", "wedding_curtain-blue", "wedding_floral", "wedding_olive-green",
             "wedding_olives-green", "wedding_nisay", "wedding_soksan", "graduation_gradly", "graduation_success-story"}
HERO = {                                                # the occasion fans, in the order Maly says them
    "មង្គលការ": ["wedding_royal-romance", "wedding_khmer-style", "wedding_blue-royal"],
    "ភ្ជាប់ពាក្យ": ["engagement_the-promise", "engagement_vintage"],
    "ខួបកំណើត": ["birthday_rose-balloon-party", "birthday_forever-young", "birthday_little-sunshine"],
    "ឡើងគេហដ្ឋាន": ["housewarming_home-warming", "housewarming_royal-residence", "housewarming_new-beginnings"],
    "ច្រើនទៀត": ["anniversary_lavender-butterfly", "ceremony_kathin-devotion", "baby-shower_little-angel", "grand-opening_bright-future"],
}
COUNTS = {"All": 76, "Wedding": 52, "Engagement": 2, "Birthday": 7, "House": 4}   # real production counts

CUES = {
    "00": ["ជាច្រើន", "មង្គលការ", "ភ្ជាប់ពាក្យ", "ខួបកំណើត", "ឡើងគេហដ្ឋាន", "ច្រើនទៀត"],
    "01": ["កម្មវិធីតែមួយ", "ឧបករណ៍រចនាទំនើប", "ពុម្ពអក្សរផ្ទាល់ខ្លួន", "រូបភាព និងវីដេអូ"],
    "02": ["ជំនាញខ្មែរ", "គុណភាពអន្តរជាតិ", "ដត អាយអូ", "អែបស្ទអ័រ", "ផ្លេ ស្ទអ័រ"],
}
TITLES = {
    "gallery": [("គំរូស្អាតៗ", "plum"), (" ជាច្រើន", "pink")],   # user 2026-12-22: say "many", never a number
    "occasion": {"មង្គលការ": "មង្គលការ", "ភ្ជាប់ពាក្យ": "ភ្ជាប់ពាក្យ", "ខួបកំណើត": "ខួបកំណើត",
                 "ឡើងគេហដ្ឋាន": "ឡើងគេហដ្ឋាន", "ច្រើនទៀត": "និងច្រើនទៀត"},
    "app": [("ទាំងអស់", "pink"), (" ក្នុងកម្មវិធីតែមួយ", "plum")],
    "pills": ["ឧបករណ៍រចនា", "ពុម្ពអក្សរ", "រូបភាព និងវីដេអូ"],
    "end_a": [("បង្កើតដោយ", "plum"), ("អ្នកជំនាញខ្មែរ", "pink")],
    "end_b": [("គុណភាពអន្តរជាតិ", "plum")],
    "url": "iinvited.io",
}
TITLE_Y = 500                                            # under the logo (FB safe 230..1580)
IVORY_T, IVORY_B = (253, 250, 244), (242, 234, 222)
GOLD = (196, 160, 104)


# ---------------------------------------------------------------- timing helpers (as the other iInvited packages)
def phrase_t(lid, phrase, vo):
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    i = txt.find(phrase.replace(" ", ""))
    return max(0.0, i / max(1, len(txt)) * vo) if i >= 0 else 0.0


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + phrase_t(lid, phrase, c["vo"])


# ---------------------------------------------------------------- thumbnails
def names():
    return sorted(p.stem for p in THUMBS.glob("*.png") if p.stem not in EXCLUDE)


@functools.lru_cache(maxsize=None)
def _thumb(name):
    return Image.open(THUMBS / f"{name}.png").convert("RGB")


@functools.lru_cache(maxsize=512)
def card(name, w, rot=0.0, blur=0.0):
    """Glossy invitation card: rounded thumbnail, thin white rim, soft warm shadow; optional tilt + depth blur."""
    h = int(w * 16 / 9); r = max(6, int(w * 0.07))
    im = _thumb(name).resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS))
    gl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.polygon([(0, 0), (w * 0.55, 0), (0, h * 0.35)], fill=(255, 255, 255, 34))         # soft gloss corner
    im.alpha_composite(Image.composite(gl, Image.new("RGBA", (w, h), (0, 0, 0, 0)), im.getchannel("A")))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, outline=(255, 255, 255, 200), width=max(2, w // 90))
    pad = int(w * 0.22); out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + w * 0.06, pad + w, pad + h + w * 0.06), r, fill=95)
    shadow = Image.new("RGBA", out.size, (110, 80, 60, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(w * 0.07)))
    out.alpha_composite(shadow); out.alpha_composite(im, (pad, pad))
    if rot: out = out.rotate(rot, Image.BICUBIC, expand=True)
    if blur: out = out.filter(ImageFilter.GaussianBlur(blur))
    return out


# ---------------------------------------------------------------- background: ivory gallery + floating layers
@functools.lru_cache(maxsize=1)
def _ivory():
    g = Image.linear_gradient("L").resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), IVORY_B), Image.new("RGB", (W, H), IVORY_T), g)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((-200, -500, W + 200, 900), fill=120)
    im = Image.composite(Image.new("RGB", (W, H), (255, 253, 248)), im, glow.filter(ImageFilter.GaussianBlur(160)))
    return im.convert("RGBA")


# (count, card width, speed px/s, blur, alpha); back -> front
LAYERS = [(16, 150, 26, 3.2, 0.55), (11, 215, 46, 1.2, 0.85), (6, 290, 72, 0.0, 1.0)]
SPAN = 2700


@functools.lru_cache(maxsize=1)
def _float_cards():
    rnd = random.Random(7); ns = names(); front_ok = [n for n in ns if n not in BACK_ONLY]
    out = []
    for li, (n, w, sp, bl, a) in enumerate(LAYERS):
        pool = ns if li == 0 else front_ok
        pick = rnd.sample(pool, min(n, len(pool)))
        for k, name in enumerate(pick):
            x = (k + rnd.uniform(0.1, 0.9)) / n * (W + 240) - 120
            out.append(dict(name=name, layer=li, w=w, sp=sp, blur=bl, a=a, x=x, y0=rnd.uniform(0, SPAN),
                            rot=rnd.uniform(-7, 7), d=rnd.uniform(0.0, 0.7)))
    return out


PHONE_C = (540, 1080)


def _floats(img, gt, scene, lt):
    for f in _float_cards():
        y = (f["y0"] - f["sp"] * gt) % SPAN - 420
        x = f["x"] + 18 * math.sin(gt * 0.5 + f["y0"]); a = f["a"]; s = 1.0
        if scene == "into_app" and f["layer"] > 0:                       # mid + front cards fly INTO the phone
            k = ease_io(seg(lt, 0.15 + f["d"], 0.15 + f["d"] + 0.9))
            x += (PHONE_C[0] - x) * k; y += (PHONE_C[1] - y) * k; s = 1 - 0.8 * k; a *= 1 - k
        elif scene == "into_app": a *= 1 - 0.45 * ease_io(seg(lt, 0, 1.2))
        elif scene == "end": a *= 0.35 if f["layer"] == 0 else 0.0
        if a < 0.02: continue
        put(img, card(f["name"], f["w"], round(f["rot"]), f["blur"]), x, y, alpha=a, scale=s)


@functools.lru_cache(maxsize=1)
def _top_veil():
    """Ivory fade over the floating cards behind the logo + title (keeps them readable)."""
    a = Image.new("L", (1, H), 0)
    for y in range(H): a.putpixel((0, y), int(255 * max(0.0, min(1.0, (720 - y) / 300))))
    v = Image.new("RGBA", (W, H), IVORY_T + (0,)); v.putalpha(a.resize((W, H)))
    return v


def background(scene, lt, c, gt=0.0):
    img = _ivory().copy()
    _floats(img, gt, scene, lt)
    img.alpha_composite(_top_veil())
    wv = ui("wave", W / 1016); img.alpha_composite(wv, (0, H - wv.height))
    return img


# ---------------------------------------------------------------- text (style from the user's reference, 2026-12-22:
# pink + deep plum two-tone, thick white outline, soft plum shadow, gold swoosh; pills = pink gradient + gold rim)
PLUM = (58, 14, 52)
HOT = (236, 20, 110)
COLS = {"pink": HOT, "plum": PLUM}
UI = D / "assets" / "ui"


def _gold_swoosh(w, h):
    """Tapered gold brush stroke (thick in the middle, fading thin ends), light-to-deep gold."""
    S = 3; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = 120
    for i in range(n):
        t = i / (n - 1); x = t * w * S; y = (h * S) * (0.75 - 0.5 * math.sin(t * math.pi * 0.9 + 0.15))
        r = max(1, (h * S) * 0.16 * math.sin(t * math.pi) ** 0.8)
        g = (int(232 - 40 * t), int(180 - 50 * t), int(70 - 30 * t), 255)
        d.ellipse((x - r * 2.2, y - r, x + r * 2.2, y + r), fill=g)
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(maxsize=64)
def brand_text(parts, size, swoosh=False):
    """parts: ((text, "pink"|"plum"), ...) -> one RGBA sprite."""
    f = T.font(size, "Bold"); sw = max(4, int(size * 0.10)); asc, desc = f.getmetrics()
    widths = [int(f.getlength(t)) for t, _ in parts]; tw = sum(widths); pad = sw + int(size * 0.35)
    hh = asc + desc + 2 * pad + (int(size * 0.45) if swoosh else 0)
    lay = Image.new("RGBA", (tw + 2 * pad, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = pad
    for (t, c), w in zip(parts, widths):
        d.text((x, pad), t, font=f, fill=COLS[c] + (255,), stroke_width=sw, stroke_fill=(255, 255, 255, 255)); x += w
    sh = Image.new("RGBA", lay.size, (90, 20, 70, 0)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.45)))
    out = Image.new("RGBA", (lay.width + 20, lay.height + 24), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.09)), (10, 18))
    if swoosh:
        sw_w = int(tw * 0.5); sp = _gold_swoosh(sw_w, int(size * 0.42))
        out.alpha_composite(sp, (10 + pad + int(tw * 0.42), 10 + pad + asc + desc - int(size * 0.18)))
    out.alpha_composite(lay, (10, 10))
    return out


def _title(img, parts, lt, t0, y=TITLE_Y, size=82, t_out=None, swoosh=True):
    k = ease_out(seg(lt, t0, t0 + 0.5))
    if t_out is not None: k *= 1 - ease_io(seg(lt, t_out, t_out + 0.35))
    if k <= 0.01: return
    im = brand_text(tuple(parts), size, swoosh)
    sc = min(1.0, 1000 / im.width)
    put(img, im, W / 2, y + 24 * (1 - k) + (im.height * sc) * 0.12, alpha=k, scale=sc)


@functools.lru_cache(maxsize=32)
def brand_pill(txt, size=54):
    """Code pill in the reference style: pink gradient, thin gold rim, white outer edge, soft shadow, white text."""
    f = T.font(size, "Bold"); tw = int(f.getlength(txt)); asc, desc = f.getmetrics()
    w, h = tw + int(size * 1.4), int(size * 1.85); m = 26; S = 2
    im = Image.new("RGBA", ((w + 2 * m) * S, (h + 2 * m) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = h * S // 2; box = (m * S, m * S, (m + w) * S, (m + h) * S)
    d.rounded_rectangle(box, R, fill=(255, 255, 255, 255))
    gb = (box[0] + 5 * S, box[1] + 5 * S, box[2] - 5 * S, box[3] - 5 * S); d.rounded_rectangle(gb, R, fill=(222, 176, 82, 255))
    ib = (gb[0] + 3 * S, gb[1] + 3 * S, gb[2] - 3 * S, gb[3] - 3 * S)
    grad = Image.linear_gradient("L").resize((ib[2] - ib[0], ib[3] - ib[1]))
    fill = Image.composite(Image.new("RGBA", grad.size, (212, 8, 92, 255)), Image.new("RGBA", grad.size, (255, 72, 146, 255)), grad)
    mk = Image.new("L", grad.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, grad.width - 1, grad.height - 1), R - 8 * S, fill=255)
    im.paste(fill, ib[:2], mk)
    gl = Image.new("L", grad.size, 0); ImageDraw.Draw(gl).rounded_rectangle((grad.width * 0.04, 4, grad.width * 0.96, grad.height * 0.45), R, fill=60)
    im.paste(Image.new("RGBA", grad.size, (255, 255, 255, 255)), ib[:2], Image.composite(gl, Image.new("L", grad.size, 0), mk))
    im = im.resize((w + 2 * m, h + 2 * m), Image.LANCZOS)
    sh = Image.new("RGBA", im.size, (120, 10, 60, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.35)))
    out = Image.new("RGBA", (im.width, im.height + 10), (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (0, 10))
    out.alpha_composite(im); ImageDraw.Draw(out).text((m + (w - tw) / 2, m + (h - asc - desc) / 2 - size * 0.05), txt, font=f, fill=(255, 255, 255, 255))
    return out


@functools.lru_cache(maxsize=8)
def ui(name, scale=1.0):
    im = Image.open(UI / f"{name}.png").convert("RGBA")
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS) if scale != 1.0 else im


@functools.lru_cache(maxsize=1)
def _veil():
    v = Image.new("L", (1000, 900), 0); ImageDraw.Draw(v).ellipse((60, 60, 940, 840), fill=190)
    im = Image.new("RGBA", v.size, IVORY_T + (0,)); im.putalpha(v.filter(ImageFilter.GaussianBlur(90)))
    return im


def _pop(img, im, x, y, lt, t0, t_out=None, s0=0.6, rot=0.0, fast=False):
    a, b = (0.2, 0.15) if fast else (0.4, 0.3)
    k = ease_out(seg(lt, t0, t0 + a)); sp = 1 + 0.08 * math.sin(min(1, seg(lt, t0, t0 + a * 1.5)) * math.pi)
    if t_out is not None: k *= 1 - ease_io(seg(lt, t_out, t_out + b))
    if k > 0.01: put(img, im, x, y, alpha=k, scale=(s0 + (1 - s0) * k) * sp)


# ---------------------------------------------------------------- the app home screen, redrawn (real layout, real thumbnails)
SW, SH = 603, 1311                                       # = the real screen recording, so coordinates match it
BG_APP = (249, 246, 243)
CHIPS = [("All", "grid"), ("Wedding", "heart"), ("Engagement", "diamond"), ("Birthday", "cake"), ("House", "house")]
CHIP_X = [90, 204, 329, 453, 572]
TAB_OCC = {"All": None, "Wedding": "wedding", "Engagement": "engagement", "Birthday": "birthday", "House": "housewarming"}


def _icon(d, kind, cx, cy, s, col, width=3):
    if kind == "grid":
        for dx in (-1, 1):
            for dy in (-1, 1): d.rounded_rectangle((cx + dx * s * .55 - s * .42, cy + dy * s * .55 - s * .42, cx + dx * s * .55 + s * .42, cy + dy * s * .55 + s * .42), 4, outline=col, width=width)
    elif kind == "heart":
        pts = [(cx + s * 16 * math.sin(t) ** 3 / 17, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
               for t in [i / 40 * 2 * math.pi for i in range(41)]]
        d.line(pts, fill=col, width=width, joint="curve")
    elif kind == "diamond":
        d.polygon([(cx - s, cy - s * .35), (cx - s * .5, cy - s * .9), (cx + s * .5, cy - s * .9), (cx + s, cy - s * .35), (cx, cy + s)], outline=col, width=width)
        d.line([(cx - s, cy - s * .35), (cx + s, cy - s * .35)], fill=col, width=width)
    elif kind == "cake":
        d.rectangle((cx - s, cy - s * .1, cx + s, cy + s * .8), outline=col, width=width)
        d.line([(cx - s, cy + s * .3), (cx + s, cy + s * .3)], fill=col, width=width)
        for dx in (-.5, 0, .5): d.line([(cx + s * dx, cy - s * .1), (cx + s * dx, cy - s * .6)], fill=col, width=width)
    elif kind == "house":
        d.polygon([(cx - s, cy), (cx, cy - s * .9), (cx + s, cy)], outline=col, width=width)
        d.rectangle((cx - s * .7, cy, cx + s * .7, cy + s * .85), outline=col, width=width)
    elif kind == "search":
        d.ellipse((cx - s * .7, cy - s * .7, cx + s * .4, cy + s * .4), outline=col, width=width)
        d.line([(cx + s * .3, cy + s * .3), (cx + s * .9, cy + s * .9)], fill=col, width=width)
    elif kind == "bell":
        d.arc((cx - s * .7, cy - s * .9, cx + s * .7, cy + s * .7), 180, 360, fill=col, width=width)
        d.line([(cx - s * .7, cy - s * .1), (cx - s * .7, cy + s * .5), (cx - s * .95, cy + s * .7), (cx + s * .95, cy + s * .7), (cx + s * .7, cy + s * .5), (cx + s * .7, cy - s * .1)], fill=col, width=width)
        d.arc((cx - s * .25, cy + s * .55, cx + s * .25, cy + s * 1.05), 0, 180, fill=col, width=width)
    elif kind == "user":
        d.ellipse((cx - s * .4, cy - s * .9, cx + s * .4, cy - s * .1), outline=col, width=width)
        d.arc((cx - s * .8, cy, cx + s * .8, cy + s * 1.4), 180, 360, fill=col, width=width)
    elif kind == "home":
        d.polygon([(cx - s * .8, cy - s * .1), (cx, cy - s * .8), (cx + s * .8, cy - s * .1), (cx + s * .8, cy + s * .8), (cx - s * .8, cy + s * .8)], fill=col)


def _tab_cards(tab):
    occ = TAB_OCC[tab]; ns = [n for n in names() if n not in BACK_ONLY]
    if occ: return [n for n in ns if n.startswith(occ + "_")]
    by = {}
    for n in ns: by.setdefault(n.split("_")[0], []).append(n)
    out, i = [], 0                                       # All: interleave occasions so the variety shows
    while len(out) < 20 and any(by.values()):
        for k in sorted(by, key=lambda k: -len(by[k])):
            if by[k]: out.append(by[k].pop(0))
    return out[:20]


CARD_W, CARD_H, GRID_Y, GAP = 266, 475, 463, 22


@functools.lru_cache(maxsize=8)
def _content(tab):
    """Scrolling part of the home screen (category card is drawn separately: it sticks under the status bar)."""
    cards = _tab_cards(tab); rows = (len(cards) + 1) // 2
    im = Image.new("RGBA", (SW, GRID_Y + rows * (CARD_H + GAP) + 260), BG_APP + (255,)); d = ImageDraw.Draw(im)
    put(im, T.text("iInvited", 30, PINK, "Bold"), 25 + T.text("iInvited", 30, PINK, "Bold").width / 2 - 10, 137)
    _icon(d, "search", 491, 137, 16, INK); _icon(d, "bell", 552, 137, 16, INK)
    cnt = T.text(f"{COUNTS[tab]} templates", 22, INK, "Bold"); im.alpha_composite(cnt, (25 - 8, 413 - cnt.height // 2))
    for (x0, x1, lab) in ((254, 387, "Filters"), (401, 578, "Popular")):
        d.rounded_rectangle((x0, 385, x1, 443), 14, outline=(222, 214, 208), width=2)
        t = T.text(lab, 20, INK); im.alpha_composite(t, (int((x0 + x1) / 2 - t.width / 2), 414 - t.height // 2))
    for i, n in enumerate(cards):
        x, y = 25 + (i % 2) * (CARD_W + 21), GRID_Y + (i // 2) * (CARD_H + GAP)
        c = _thumb(n).resize((CARD_W, int(CARD_W * 16 / 9)), Image.LANCZOS).crop((0, 0, CARD_W, CARD_H)).convert("RGBA")
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), 22, fill=255); c.putalpha(m)
        im.alpha_composite(c, (x, y))
        occ = n.split("_")[0].replace("-", " ").title().replace("Housewarming", "House")
        tg = T.text(occ, 17, INK); tw = tg.width + 18
        d.rounded_rectangle((x + 12, y + 14, x + 12 + tw, y + 48), 17, fill=(255, 255, 255, 225))
        im.alpha_composite(tg, (x + 12 + 24 - 8, y + 31 - tg.height // 2))
        _icon(d, "diamond", x + 26, y + 31, 6, PINK, 2)
        d.ellipse((x + CARD_W - 58, y + 14, x + CARD_W - 14, y + 58), fill=(255, 255, 255, 200)); _icon(d, "heart", x + CARD_W - 36, y + 37, 13, INK, 2)
    return im


@functools.lru_cache(maxsize=8)
def _chips(sel):
    im = Image.new("RGBA", (SW, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((25, 4, 578, 144), 22, fill=(253, 252, 250, 255), outline=(238, 232, 226, 255))
    for (lab, ic), x in zip(CHIPS, CHIP_X):
        on = lab == sel
        d.rounded_rectangle((x - 33, 20, x + 33, 86), 18, fill=PINK + (255,) if on else (242, 238, 234, 255))
        _icon(d, ic, x, 53 if ic != "heart" else 51, 15, WHITE if on else (110, 105, 105), 3)
        t = T.text(lab, 18, PINK if on else INK); im.alpha_composite(t, (int(x - t.width / 2), 107 - t.height // 2))
    return im


@functools.lru_cache(maxsize=1)
def _chrome():
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, SW, 92), fill=BG_APP + (255,))
    t = T.text("9:41", 26, INK, "SemiBold"); im.alpha_composite(t, (110 - t.width // 2, 48 - t.height // 2))
    d.rounded_rectangle((510, 40, 548, 58), 5, fill=INK); d.rounded_rectangle((470, 42, 500, 58), 3, fill=INK)
    sh = Image.new("L", (SW, SH), 0); ImageDraw.Draw(sh).rounded_rectangle((25, 1172, 578, 1267), 26, fill=70)
    shadow = Image.new("RGBA", (SW, SH), (90, 60, 50, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(shadow); d = ImageDraw.Draw(im)
    d.rounded_rectangle((25, 1165, 578, 1260), 26, fill=(255, 255, 255, 255))
    for (lab, ic), x in zip((("Home", "home"), ("My Invitations", "grid"), ("Invited", "heart"), ("Profile", "user")), (108, 237, 366, 494)):
        col = PINK if lab == "Home" else (125, 118, 118)
        _icon(d, ic, x, 1200, 12 if ic != "grid" else 10, col, 2)
        t = T.text(lab, 15, col); im.alpha_composite(t, (int(x - t.width / 2), 1232 - t.height // 2))
    return im


# browsing script inside the phone: (start s, tab, scroll px over the segment, segment length)
BROWSE = [(0.0, "All", 1500, 3.0), (3.0, "Wedding", 1000, 1.8), (4.8, "Birthday", 520, 1.6), (6.4, "House", 260, 2.2)]


def home_screen(u):
    """The app home at browse time u (s): tab, eased scroll, tap ripple on the chip when the tab changes."""
    i = max(j for j, b in enumerate(BROWSE) if b[0] <= max(0.0, u))
    t0, tab, dist, dur = BROWSE[i]
    off = dist * ease_io(seg(u, t0 + 0.25, t0 + dur))
    scr = Image.new("RGBA", (SW, SH), BG_APP + (255,))
    con = _content(tab); scr.alpha_composite(con.crop((0, int(off), SW, int(off) + SH)), (0, 0))
    scr.alpha_composite(_chips(tab), (0, int(max(96, 186 - off))))
    if i > 0:
        k = seg(u, t0 - 0.15, t0 + 0.35)
        if 0 < k < 1:
            x = CHIP_X[[c[0] for c in CHIPS].index(tab)]; cy = max(96, 186 - off) + 53; r = 20 + 40 * k
            rp = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            ImageDraw.Draw(rp).ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 255, 255, int(150 * (1 - k))))
            scr.alpha_composite(rp)
    scr.alpha_composite(_chrome())
    return scr.convert("RGB")


# ---------------------------------------------------------------- scenes
def s_gallery(img, lt, c):
    _title(img, TITLES["gallery"], lt, -1.0, size=92)                     # on screen from frame 0 (no pop-in)
    occ = list(HERO); ts = [pt(c, "00", o) for o in occ] + [c["dur"] + 1]
    for j, o in enumerate(occ):
        t0, t1 = ts[j] - 0.15, ts[j + 1] - 0.15                         # hold until the next occasion snaps in
        if not (t0 - 0.05 <= lt < t1 + 0.2): continue
        k = ease_out(seg(lt, t0, t0 + 0.2)) * (1 - ease_io(seg(lt, t1, t1 + 0.15)))
        put(img, _veil(), W / 2, 1060, alpha=k)
        hs = HERO[o]; n = len(hs); spread = 230 if n <= 3 else 190
        for m, name in enumerate(hs):
            off = m - (n - 1) / 2; dl = 0.07 * m
            _pop(img, card(name, 300 if n <= 3 else 250, -off * 7), W / 2 + off * spread, 1040 + abs(off) * 40, lt, t0 + dl * 0.5, t_out=t1, s0=0.8, fast=True)
        _pop(img, brand_pill(TITLES["occasion"][o], 58), W / 2, 1440, lt, t0 + 0.05, t_out=t1, s0=0.85, fast=True)
    return img


PILL_POS = [(172, 830), (912, 1010), (172, 1230)]


def s_into_app(img, lt, c):
    _title(img, TITLES["app"], lt, 0.2)
    k = ease_out(seg(lt, 0.0, 0.8))
    spr = T.phone(home_screen(lt - 0.9), 470)
    T.place(img, spr, PHONE_C[0], PHONE_C[1] + 700 * (1 - k), 1.0, min(1.0, k * 1.5))
    for (x, y), nm, ph in zip(PILL_POS, ("pill_design", "pill_font", "pill_media"), CUES["01"][1:]):
        _pop(img, ui(nm, 1.12), x, y, lt, pt(c, "01", ph) - 0.05, s0=0.7)                 # the user's own pill art
    return img


def s_end(img, lt, c):
    _title(img, TITLES["end_a"], lt, pt(c, "02", "ជំនាញខ្មែរ") - 0.4, y=880, size=84, swoosh=False)
    _title(img, TITLES["end_b"], lt, pt(c, "02", "គុណភាពអន្តរជាតិ") - 0.3, y=995, size=84)
    _pop(img, brand_text((("iinvited.io", "plum"),), 66), W / 2, 1215, lt, pt(c, "02", "ដត អាយអូ") - 0.4, s0=0.8)
    b = store_badges()
    _pop(img, b[0], W / 2 - 165, 1360, lt, pt(c, "02", "អែបស្ទអ័រ") - 0.1, s0=0.7)
    _pop(img, b[1], W / 2 + 165, 1360, lt, pt(c, "02", "ផ្លេ ស្ទអ័រ") - 0.1, s0=0.7)
    return img


@functools.lru_cache(maxsize=1)
def store_badges():
    sys.path.insert(0, str(ROOT / "iinvited_lib"))
    import render_lib as RL
    return [b.resize((300, int(b.height * 300 / b.width)), Image.LANCZOS) for b in RL.badges()]


@functools.lru_cache(maxsize=4)
def logo(size):
    return Image.open(ROOT / "iinvited_lib" / "assets" / "logo.png").convert("RGBA").resize((size, size), Image.LANCZOS)


SCENES = {"gallery": s_gallery, "into_app": s_into_app, "end": s_end}
