"""Drawing primitives + scene functions for the Upvia "What is Margin?" video.

Style matches Upvia_Just_Click_4x5_KH_voice_hype.mp4 (cream bg, soft glows,
logo top-left, step dots top-right, EN headline + Khmer subline, phone mockup,
dark-green caption bar).
"""
import functools, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
ROOT = D.parent
FONT = str(ROOT / "fonts" / "KantumruyPro.ttf")
LOGO = ROOT / "assets" / "upvia_logo.png"

W, H, FPS = 1080, 1350, 30
CREAM = (247, 246, 245)
CREAM2 = (239, 237, 228)
GREEN = (8, 155, 115)
DARK = (12, 42, 30)
CAPTION_BG = (30, 58, 46)
BLUE = (40, 124, 253)
CORAL = (240, 95, 90)
GREY = (150, 156, 152)
WHITE = (255, 255, 255)
PURPLE = (124, 92, 230)
AMBER = (226, 146, 20)
TEAL = (14, 140, 160)
STEP_COLORS = {1: GREEN, 2: BLUE, 3: PURPLE, 4: AMBER, 5: CORAL, 6: TEAL}

NUMBERS = {"sales": 5000, "cogs": 1750, "gross": 3250, "var": 500,
           "contrib": 2750, "fixed": 2500, "net": 250}

CONTENT_TOP, CONTENT_BOTTOM = 380, 1080   # free area between header and caption


# ---------------------------------------------------------------- basics
@functools.lru_cache(maxsize=None)
def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, int(size), layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_out_back(t, s=1.6):
    t = max(0.0, min(1.0, t)) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def clamp01(x):
    return max(0.0, min(1.0, x))


def paste_alpha(base, over, xy, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        over = over.copy()
        over.putalpha(over.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(over, (int(round(xy[0])), int(round(xy[1]))))


def text_w(text, f):
    return ImageDraw.Draw(Image.new("RGBA", (4, 4))).textlength(text, font=f)


def draw_text(img, xy, text, f, fill, alpha=1.0, anchor="la"):
    """Text with alpha onto an RGBA image (alpha-correct)."""
    if alpha <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor)
    img.alpha_composite(layer)


def bar_fractions():
    s = NUMBERS["sales"]
    return {k: NUMBERS[k] / s for k in ("gross", "contrib", "net")}


def count_text(v_from, v_to, k, fmt="{:,.0f}"):
    return fmt.format(v_from + (v_to - v_from) * clamp01(k))


# ---------------------------------------------------------------- background
@functools.lru_cache(maxsize=None)
def _glow(radius, color, strength):
    size = radius * 2
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.sqrt((xx - radius) ** 2 + (yy - radius) ** 2) / radius
    a = np.clip(1 - r, 0, 1) ** 1.8 * strength
    arr = np.zeros((size, size, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


@functools.lru_cache(maxsize=None)
def _base():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(CREAM) * (1 - g) + np.array(CREAM2) * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def background(t):
    img = _base().copy()
    glows = [  # (radius, color, strength, cx, cy, drift)
        (620, (150, 205, 175), 0.85, -80, 60, 40),
        (560, (160, 190, 238), 0.80, 1160, 900, 50),
        (420, (246, 170, 160), 0.45, 120, 1350, 35),
    ]
    for i, (r, c, s, cx, cy, dr) in enumerate(glows):
        dx = dr * math.sin(t * 0.35 + i * 2.1)
        dy = dr * math.cos(t * 0.28 + i * 1.3)
        img.alpha_composite(_glow(r, c, s), (int(cx - r + dx), int(cy - r + dy)))
    return img


# ---------------------------------------------------------------- header
@functools.lru_cache(maxsize=None)
def logo(height):
    lg = Image.open(LOGO).convert("RGBA")
    return lg.resize((int(lg.width * height / lg.height), height), Image.LANCZOS)


def pill(text, color, size=30):
    f = font(size, "Bold")
    tw = text_w(text, f)
    h = int(size * 1.75)
    img = Image.new("RGBA", (int(tw + 56), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, h - 1), radius=h // 2, fill=tuple(color) + (255,))
    d.text((img.width / 2, h / 2), text, font=f, fill=WHITE, anchor="mm")
    return img


def step_dots(img, step, alpha=1.0):
    r = 24
    n = len(STEP_COLORS)
    for i in range(1, n + 1):
        cx = W - 48 - r - (n - i) * 56
        cy = 84
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        done = step is not None and i <= step
        fill = STEP_COLORS[i] if done else WHITE
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill + (int(255 * alpha),))
        d.text((cx, cy), str(i), font=font(23, "Bold"),
               fill=(WHITE if done else GREY) + (int(255 * alpha),), anchor="mm")
        img.alpha_composite(layer)


def header(img, step, pill_text, pill_color, title_en, sub_kh, sub_color, lt, title_size=72):
    """Logo + step dots are always on; pill/title/subline slide in over ~0.6s."""
    paste_alpha(img, logo(80), (56, 52))
    step_dots(img, step)
    if pill_text:
        p = pill(pill_text, pill_color)
        k = ease_out_back(lt / 0.45)
        paste_alpha(img, p, (70 - (1 - k) * 120, 150), clamp01(lt / 0.25))
    k = ease_out(clamp01((lt - 0.08) / 0.5))
    draw_text(img, (68 + (1 - k) * 60, 218 + (72 - title_size) * 0.6), title_en, font(title_size, "Bold"), DARK, clamp01((lt - 0.08) / 0.3))
    k = ease_out(clamp01((lt - 0.18) / 0.5))
    draw_text(img, (70 + (1 - k) * 60, 302), sub_kh, font(42, "Bold"), sub_color, clamp01((lt - 0.18) / 0.3))


# ---------------------------------------------------------------- caption bar
@functools.lru_cache(maxsize=None)
def caption_bar(text):
    BW, maxw = 960, 880
    parts = [p.strip() for p in text.split("\n")]
    size = 50
    while size > 44 and max(text_w(p, font(size, "SemiBold")) for p in parts) > maxw:
        size -= 1
    f = font(size, "SemiBold")
    rows = []
    for p in parts:  # wrap anything still too wide
        cur = ""
        for word in p.split(" "):
            test = (cur + " " + word).strip()
            if text_w(test, f) <= maxw or not cur:
                cur = test
            else:
                rows.append(cur)
                cur = word
        rows.append(cur)
    rows = rows[:3]
    lh = int(size * 1.55)
    bh = lh * len(rows) + 50
    img = Image.new("RGBA", (BW, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, BW - 1, bh - 1), radius=34, fill=CAPTION_BG + (255,))
    y = 25 + lh / 2
    for r in rows:
        d.text((BW / 2, y), r, font=f, fill=WHITE, anchor="mm")
        y += lh
    return img


# ---------------------------------------------------------------- money bar
def hatch(w, h, color=(205, 208, 204)):
    img = Image.new("RGBA", (max(1, w), max(1, h)), color + (255,))
    d = ImageDraw.Draw(img)
    for x in range(-h, w, 16):
        d.line((x, h, x + h, 0), fill=(225, 227, 224, 255), width=6)
    return img


def money_bar(img, box, segments, radius=22, total=None):
    """segments: list of dicts {value, color, alpha, cut(bool), label(str|None)}.
    Full box width == NUMBERS['sales']. Drawn left to right."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (int(bw), int(bh)), (0, 0, 0, 0))
    track = Image.new("L", layer.size, 0)
    ImageDraw.Draw(track).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=radius, fill=255)
    total = total or NUMBERS["sales"]
    x = 0.0
    labels = []
    for s in segments:
        w = bw * s["value"] / total
        if s.get("alpha", 1) > 0 and w >= 1:
            if s.get("cut"):
                seg = hatch(int(w), int(bh))
            else:
                seg = Image.new("RGBA", (int(math.ceil(w)), int(bh)), tuple(s["color"]) + (255,))
            a = s.get("alpha", 1)
            if a < 1:
                seg.putalpha(seg.getchannel("A").point(lambda v: int(v * a)))
            layer.alpha_composite(seg, (int(x), 0))
            if s.get("label"):
                labels.append((x + w / 2, s))
        x += w
    layer.putalpha(Image.fromarray(np.minimum(np.asarray(layer.getchannel("A")), np.asarray(track))))
    # soft shadow
    sh = Image.new("RGBA", (int(bw) + 60, int(bh) + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, bw + 30, bh + 30), radius=radius, fill=(12, 42, 30, 40))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (int(x0 - 30), int(y0 - 30)))
    img.alpha_composite(layer, (int(x0), int(y0)))
    for cx, s in labels:
        draw_text(img, (x0 + cx, y0 + bh / 2), s["label"], font(34, "Bold"),
                  s.get("label_color", WHITE), s.get("alpha", 1), anchor="mm")


# ---------------------------------------------------------------- cards / phone
def card(w, h, fill=WHITE, radius=30, shadow=True):
    img = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    if shadow:
        ImageDraw.Draw(img).rounded_rectangle((30, 40, w + 30, h + 34), radius=radius, fill=(12, 42, 30, 45))
        img = img.filter(ImageFilter.GaussianBlur(14))
    ImageDraw.Draw(img).rounded_rectangle((30, 30, w + 30, h + 30), radius=radius, fill=tuple(fill) + (255,))
    return img  # paste at (x-30, y-30)


PHONE_W, PHONE_H = 480, 760
BEZEL = (11, 40, 30)


def phone(img, center, scale, draw_screen, alpha=1.0):
    """Just-Click style phone. draw_screen(screen_img) draws on a
    (PHONE_W-28)x(PHONE_H-28) RGBA image below a 90px Upvia header."""
    pw, ph = PHONE_W, PHONE_H
    ph_img = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph_img)
    d.rounded_rectangle((40, 56, pw + 40, ph + 50), radius=64, fill=(12, 42, 30, 70))
    ph_img = ph_img.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(ph_img)
    d.rounded_rectangle((40, 40, pw + 40, ph + 40), radius=64, fill=BEZEL + (255,))
    sw, sh = pw - 28, ph - 28
    screen = Image.new("RGBA", (sw, sh), (244, 246, 245, 255))
    sd = ImageDraw.Draw(screen)
    sd.rectangle((0, 0, sw, 82), fill=(250, 251, 250, 255))
    sd.line((0, 82, sw, 82), fill=(228, 232, 229, 255), width=2)
    screen.alpha_composite(logo(40), (26, 22))
    draw_screen(screen)
    m = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=50, fill=255)
    screen.putalpha(Image.fromarray(np.minimum(np.asarray(screen.getchannel("A")), np.asarray(m))))
    ph_img.alpha_composite(screen, (54, 54))
    if scale != 1:
        ph_img = ph_img.resize((max(1, int(ph_img.width * scale)), max(1, int(ph_img.height * scale))), Image.LANCZOS)
    paste_alpha(img, ph_img, (center[0] - ph_img.width / 2, center[1] - ph_img.height / 2), alpha)


# ================================================================ scenes
BAR = (90, 470, 990, 570)
CUTS = [  # (stage, value, label, items) — the waterfall, in order
    ("gross", 1750, "−$1,750", ["គ្រាប់កាហ្វេ", "ទឹកដោះគោ", "កែវ"]),
    ("contrib", 500, "−$500", ["កម្រៃ App ដឹក", "វេចខ្ចប់"]),
    ("ebitda", 2200, "−$2,200", ["ថ្លៃជួលហាង", "ប្រាក់ខែ", "ទឹកភ្លើង"]),
    ("operating", 100, "−$100", ["រំលោះម៉ាស៊ីនកាហ្វេ"]),
    ("net", 200, "−$200", ["ការប្រាក់", "ពន្ធ"]),
]
STAGE_IDX = {c[0]: i for i, c in enumerate(CUTS)}
STAGES = {  # stage -> (step, title, khmer sub)
    "gross": (1, "Gross Margin", "ចំណេញក្រោយដកថ្លៃដើមទំនិញ"),
    "contrib": (2, "Contribution Margin", "ចំណេញក្រោយដកថ្លៃអថេរ"),
    "ebitda": (3, "EBITDA Margin", "មុនការប្រាក់ ពន្ធ និងរំលោះ"),
    "operating": (4, "Operating Margin", "ក្រោយចំណាយប្រតិបត្តិការទាំងអស់"),
    "net": (5, "Net Margin", "ចំណេញសុទ្ធ ក្រោយដកចំណាយទាំងអស់"),
}
KPI = {
    "gross": ("Are my prices right?", "តម្លៃលក់ គ្របថ្លៃដើមទំនិញឬទេ?", "Check every month. Falling = fix cost or price."),
    "contrib": ("Is each sale worth it?", "ការលក់នីមួយៗ ចំណេញពិតឬអត់?", "Check before every promo or discount."),
    "ebitda": ("Do daily operations make money?", "ប្រតិបត្តិការប្រចាំថ្ងៃ រកលុយបានទេ?", "Before interest, tax & depreciation."),
    "operating": ("Is the core business profitable?", "អាជីវកម្មស្នូល ចំណេញពិតទេ?", "All operating costs, before interest & tax."),
    "net": ("Is my business healthy?", "អាជីវកម្មរបស់អ្នក មានសុខភាពល្អទេ?", "The real number you take home."),
    "cltv": ("Is my marketing worth it?", "ការចំណាយលើទីផ្សារ មានតម្លៃទេ?", "Compare what a customer spends vs. cost to win them."),
}
MARGINS = [  # recap / app: (name, pct, colour, khmer question)
    ("Gross", 65, GREEN, "តម្លៃលក់"), ("Contribution", 55, BLUE, "ការលក់នីមួយៗ"),
    ("EBITDA", 11, PURPLE, "ប្រតិបត្តិការប្រចាំថ្ងៃ"), ("Operating", 9, AMBER, "អាជីវកម្មស្នូល"),
    ("Net", 5, CORAL, "ចំណេញពិត"), ("CLTV", 90, TEAL, "តម្លៃទីផ្សារ"),
]
MUTED = (110, 116, 112)


def kept_after(stage):
    return NUMBERS["sales"] - sum(c[1] for c in CUTS[:STAGE_IDX[stage] + 1])


def _bar(img, n_done, k, color):
    """Bar with the first n_done cuts done and cut n_done at progress k. Only the newest cut is labelled."""
    cut_vals = [c[1] for c in CUTS[:n_done]] + ([CUTS[n_done][1] * k] if n_done < len(CUTS) else [])
    kept = NUMBERS["sales"] - sum(cut_vals)
    segs = [{"value": kept, "color": color, "label": f"${kept:,.0f}" if kept > 900 else None}]
    segs += [{"value": v, "cut": True} for v in reversed(cut_vals)]
    money_bar(img, BAR, segs)
    if cut_vals:
        i = len(cut_vals) - 1
        bw = BAR[2] - BAR[0]
        x = BAR[0] + bw * kept / NUMBERS["sales"] + bw * cut_vals[i] / NUMBERS["sales"] / 2
        x = min(max(x, BAR[0] + 70), BAR[2] - 70)
        a = 1.0 if i < n_done else clamp01((k - 0.5) / 0.3)
        draw_text(img, (x, BAR[3] + 30), CUTS[i][2], font(30, "Bold"), (120, 126, 122), a, anchor="mm")
    draw_text(img, (BAR[0], BAR[1] - 28), "Sales  $5,000", font(30, "SemiBold"), MUTED, 1, anchor="lm")


def _chips(img, items, y, lt, start, color):
    f = font(32, "SemiBold")
    ws = [text_w("− " + t, f) + 48 for t in items]
    gap = 14
    total = sum(ws) + gap * (len(ws) - 1)
    x = (W - total) / 2
    for i, (t, w) in enumerate(zip(items, ws)):
        k = ease_out_back((lt - start - i * 0.18) / 0.4)
        a = clamp01((lt - start - i * 0.18) / 0.2)
        if a > 0:
            c = Image.new("RGBA", (int(w), 60), (0, 0, 0, 0))
            cd = ImageDraw.Draw(c)
            cd.rounded_rectangle((0, 0, w - 1, 59), radius=30, fill=WHITE + (255,), outline=color + (255,), width=3)
            cd.text((w / 2, 30), "− " + t, font=f, fill=DARK, anchor="mm")
            paste_alpha(img, c, (x, y + (1 - k) * 30), a)
        x += w + gap


def _kpi_card(img, name, color, lt, y=780):
    en, kh, note = KPI[name]
    k = ease_out_back(lt / 0.5)
    a = clamp01(lt / 0.25)
    if a <= 0:
        return
    cw, ch = 900, 240
    c = card(cw, ch)
    cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((30, 30, 44, 30 + ch), radius=7, fill=color + (255,))
    c.alpha_composite(pill("KPI TO WATCH", color, 24), (74, 50))
    cd.text((74, 130), en, font=font(48, "Bold"), fill=DARK, anchor="lm")
    cd.text((74, 192), kh, font=font(36, "Bold"), fill=color, anchor="lm")
    cd.text((74, 240), note, font=font(26, "Medium"), fill=MUTED, anchor="lm")
    paste_alpha(img, c, ((W - cw) / 2 - 30, y - 30 + (1 - k) * 60), a)


def _stage_header(name, img, lt):
    step, title, sub = STAGES[name]
    col = STEP_COLORS[step]
    header(img, step, f"STEP {step}", col, title, sub, col, lt)
    return step, col


def _stage(name, img, lt, dur, with_kpi=False):
    """Cut scene. with_kpi: compact layout + KPI card in the same scene (EBITDA, Operating)."""
    step, col = _stage_header(name, img, lt)
    n = STAGE_IDX[name]
    before = NUMBERS["sales"] - sum(c[1] for c in CUTS[:n])
    t_cut = max(1.0, dur * (0.3 if with_kpi else 0.55))
    k = ease(clamp01((lt - t_cut) / 1.0))
    _bar(img, n, k, col)
    _chips(img, CUTS[n][3], 632, lt, 0.6, col)
    left = before - CUTS[n][1] * k
    pct = count_text(100 * before / NUMBERS["sales"], 100 * kept_after(name) / NUMBERS["sales"], k, "{:.0f}%")
    if with_kpi:
        draw_text(img, (W / 2, 758), pct, font(88, "Bold"), col, 1, anchor="mm")
        _kpi_card(img, name, col, lt - max(t_cut + 1.2, dur * 0.55), y=828)
    else:
        draw_text(img, (W / 2, 830), pct, font(170, "Bold"), col, 1, anchor="mm")
        draw_text(img, (W / 2, 950), f"${left:,.0f} left of $5,000", font(38, "SemiBold"), MUTED, 1, anchor="mm")


def _stage_kpi(name, img, lt, dur):
    step, col = _stage_header(name, img, 10)   # same header as previous scene, no re-animation
    _bar(img, STAGE_IDX[name] + 1, 0, col)
    draw_text(img, (W / 2, 700), f"{round(100 * kept_after(name) / NUMBERS['sales'])}%", font(110, "Bold"), col, 1, anchor="mm")
    _kpi_card(img, name, col, lt - 0.15)


def scene_hook(img, lt, dur):
    header(img, None, "MARGIN 101", DARK, "Sold a lot.", "ប៉ុន្តែហេតុអ្វីលុយនៅសល់តិច?", CORAL, lt)
    k = ease_out(clamp01((lt - 0.3) / 1.4))
    a = clamp01((lt - 0.2) / 0.3)
    c = card(820, 230)
    cd = ImageDraw.Draw(c)
    cd.text((70, 95), "Sales this month", font=font(36, "SemiBold"), fill=MUTED, anchor="lm")
    cd.text((70, 175), count_text(0, 5000, k, "${:,.0f}"), font=font(96, "Bold"), fill=GREEN, anchor="lm")
    cd.polygon([(740, 200), (800, 200), (770, 150)], fill=GREEN + (255,))
    paste_alpha(img, c, (130 - 30, 420 - 30), a)
    t2 = dur * 0.45
    a2 = clamp01((lt - t2) / 0.3)
    if a2 > 0:
        d = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(d)
        ln = 90 * ease_out(clamp01((lt - t2) / 0.5))
        dd.line((540, 680, 540, 680 + ln), fill=CORAL + (255,), width=10)
        if ln > 60:
            dd.polygon([(515, 680 + ln - 10), (565, 680 + ln - 10), (540, 680 + ln + 20)], fill=CORAL + (255,))
        paste_alpha(img, d, (0, 0), a2)
    t3 = t2 + 0.5
    a3 = clamp01((lt - t3) / 0.3)
    if a3 > 0:
        shake = 10 * math.sin((lt - t3) * 40) * max(0, 1 - (lt - t3) / 0.8)
        c = card(820, 230)
        cd = ImageDraw.Draw(c)
        cd.text((70, 95), "Left in your pocket", font=font(36, "SemiBold"), fill=MUTED, anchor="lm")
        cd.text((70, 175), "$250 ?", font=font(96, "Bold"), fill=CORAL, anchor="lm")
        k3 = ease_out_back((lt - t3) / 0.5)
        paste_alpha(img, c, (130 - 30 + shake, 820 - 30 + (1 - k3) * 50), a3)


def scene_formula(img, lt, dur):
    header(img, None, "WHAT IS A MARGIN?", DARK, "What is a Margin?", "Margin ជាអ្វី?", GREEN, lt)
    terms = [("Profit", "ចំណេញ", GREEN, 250), ("÷", None, DARK, 110), ("Revenue", "ចំណូល", BLUE, 270),
             ("=", None, DARK, 100), ("%", "Margin", CORAL, 170)]
    x = (W - sum(t[3] for t in terms)) / 2
    for i, (t, kh, col, w) in enumerate(terms):
        st = 0.5 + i * max(0.25, dur * 0.07)
        k = ease_out_back((lt - st) / 0.45)
        a = clamp01((lt - st) / 0.2)
        cx = x + w / 2
        if kh:
            c = card(int(w - 20), 150, fill=col)
            cd = ImageDraw.Draw(c)
            cd.text((30 + (w - 20) / 2, 30 + 75), t, font=font(50 if len(t) > 2 else 80, "Bold"), fill=WHITE, anchor="mm")
            paste_alpha(img, c, (cx - (w - 20) / 2 - 30, 520 - 30 + (1 - k) * 40), a)
            draw_text(img, (cx, 720), kh, font(34, "Bold"), col, a, anchor="mm")
        else:
            draw_text(img, (cx, 595), t, font(90, "Bold"), col, a, anchor="mm")
        x += w
    st = dur * 0.6
    a = clamp01((lt - st) / 0.4)
    k = ease_out((lt - st) / 0.6)
    draw_text(img, (W / 2, 860 + (1 - k) * 30), "Sell $100 → how much do you keep?", font(44, "Bold"), DARK, a, anchor="mm")
    draw_text(img, (W / 2, 935 + (1 - k) * 30), "លក់ $100 → អ្នកទុកបានប៉ុន្មាន?", font(40, "Bold"), GREEN, a, anchor="mm")


def _cup(d, x, y, s=1.0):
    d.rounded_rectangle((x, y, x + 110 * s, y + 130 * s), radius=int(22 * s), fill=(120, 78, 52, 255))
    d.ellipse((x + 95 * s, y + 30 * s, x + 150 * s, y + 90 * s), outline=(120, 78, 52, 255), width=int(14 * s))
    d.rectangle((x - 10 * s, y + 130 * s, x + 120 * s, y + 142 * s), fill=(90, 58, 40, 255))
    for i in range(3):
        xx = x + (25 + i * 30) * s
        d.arc((xx - 10 * s, y - 60 * s, xx + 10 * s, y - 20 * s), 100, 260, fill=(170, 150, 140, 255), width=int(6 * s))


def scene_shop(img, lt, dur):
    header(img, None, "EXAMPLE", DARK, "A coffee shop", "ហាងកាហ្វេមួយ · ១ ខែ", GREEN, lt)
    a = clamp01((lt - 0.2) / 0.3)
    k = ease_out_back((lt - 0.2) / 0.5)
    c = card(900, 260)
    cd = ImageDraw.Draw(c)
    _cup(cd, 90, 110)
    cd.text((300, 120), "Sales this month", font=font(36, "SemiBold"), fill=MUTED, anchor="lm")
    kk = ease_out(clamp01((lt - 0.5) / 1.6))
    cd.text((300, 205), count_text(0, 5000, kk, "${:,.0f}"), font=font(100, "Bold"), fill=GREEN, anchor="lm")
    paste_alpha(img, c, (90 - 30, 640 - 30 + (1 - k) * 50), a)
    if kk > 0:
        money_bar(img, (BAR[0], BAR[1], BAR[0] + max(46, (BAR[2] - BAR[0]) * kk), BAR[3]),
                  [{"value": NUMBERS["sales"], "color": GREEN}])
    draw_text(img, (BAR[0], BAR[1] - 28), "Sales  $5,000", font(30, "SemiBold"), MUTED, a, anchor="lm")
    draw_text(img, (W / 2, 990), "Let’s see how much the owner really keeps.", font(36, "SemiBold"), MUTED,
              clamp01((lt - dur * 0.5) / 0.4), anchor="mm")


def _person(d, cx, cy, col):
    d.ellipse((cx - 34, cy - 70, cx + 34, cy - 2), fill=col + (255,))
    d.rounded_rectangle((cx - 60, cy + 6, cx + 60, cy + 90), radius=40, fill=col + (255,))


def scene_cltv(img, lt, dur):
    header(img, 6, "STEP 6", TEAL, "CLTV Margin", "តម្លៃអតិថិជនពេញមួយជីវិត", TEAL, lt)
    a = clamp01((lt - 0.2) / 0.3)
    k = ease_out_back((lt - 0.2) / 0.5)
    c = card(900, 160)
    cd = ImageDraw.Draw(c)
    _person(cd, 140, 100, TEAL)
    cd.text((240, 78), "1 regular customer", font=font(32, "SemiBold"), fill=MUTED, anchor="lm")
    kk = ease_out(clamp01((lt - 0.6) / 1.2))
    cd.text((240, 142), count_text(0, 300, kk, "${:,.0f}") + " lifetime", font=font(58, "Bold"), fill=TEAL, anchor="lm")
    paste_alpha(img, c, (90 - 30, 395 - 30 + (1 - k) * 40), a)
    t_cut = max(1.5, dur * 0.4)
    kc = ease(clamp01((lt - t_cut) / 1.0))
    box = (90, 600, 990, 680)
    money_bar(img, box, [{"value": 300 - 30 * kc, "color": TEAL, "label": f"${300 - 30 * kc:,.0f}"},
                         {"value": 30 * kc, "cut": True}], total=300)
    draw_text(img, (box[2] - 45, box[3] + 30), "−$30 ads (CAC)", font(30, "Bold"), (120, 126, 122),
              clamp01((kc - 0.5) / 0.3), anchor="rm")
    draw_text(img, (W / 2, 772), count_text(100, 90, kc, "{:.0f}%"), font(90, "Bold"), TEAL, a, anchor="mm")
    _kpi_card(img, "cltv", TEAL, lt - max(t_cut + 1.2, dur * 0.62), y=840)


def scene_recap(img, lt, dur):
    header(img, None, "RECAP", DARK, "Track all 6", "តាមដានទាំង ៦ រៀងរាល់ខែ", GREEN, lt)
    cw, ch = 440, 200
    for i, (name, pct, col, kh) in enumerate(MARGINS):
        st = 0.3 + i * max(0.2, dur * 0.08)
        k = ease_out_back((lt - st) / 0.5)
        a = clamp01((lt - st) / 0.25)
        c = card(cw, ch)
        cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((30, 30, 44, 30 + ch), radius=7, fill=col + (255,))
        cd.text((70, 30 + 50), name, font=font(34, "Bold"), fill=DARK, anchor="lm")
        cd.text((70, 30 + 150), kh, font=font(30, "Bold"), fill=col, anchor="lm")
        cd.text((30 + cw - 28, 30 + 95), f"{pct}%", font=font(58, "Bold"), fill=col, anchor="rm")
        x = 90 + (i % 2) * (cw + 20)
        y = 395 + (i // 2) * (ch + 22)
        paste_alpha(img, c, (x - 30, y - 30 + (1 - k) * 50), a)


def scene_app(img, lt, dur):
    header(img, None, "WITH UPVIA", GREEN, "All 6 in one place", "មើល Margin ទាំង ៦ នៅកន្លែងតែមួយ", GREEN, lt)

    def screen(s):
        d = ImageDraw.Draw(s)
        sw = s.width
        d.text((26, 112), "THIS MONTH", font=font(22, "Bold"), fill=(140, 146, 142), anchor="lm")
        k = ease_out(clamp01((lt - 0.4) / 1.0))
        half = (sw - 36 - 12) / 2
        for j, (name, v, col) in enumerate([("Sales", 5000, GREEN), ("Costs", 4750, CORAL)]):
            x0 = 18 + j * (half + 12)
            d.rounded_rectangle((x0, 135, x0 + half, 215), radius=18, fill=WHITE + (255,))
            d.text((x0 + 20, 158), name, font=font(24, "SemiBold"), fill=MUTED, anchor="lm")
            d.text((x0 + 20, 194), count_text(0, v, k, "${:,.0f}"), font=font(32, "Bold"), fill=col, anchor="lm")
        d.text((26, 245), "MARGINS", font=font(22, "Bold"), fill=(140, 146, 142), anchor="lm")
        y = 268
        for i, (name, pct, col, _) in enumerate(MARGINS):
            kk = ease_out(clamp01((lt - 1.0 - i * 0.25) / 0.9))
            d.rounded_rectangle((18, y, sw - 18, y + 66), radius=16, fill=WHITE + (255,))
            d.text((36, y + 22), name, font=font(25, "SemiBold"), fill=DARK, anchor="lm")
            d.text((sw - 36, y + 22), f"{pct * kk:.0f}%", font=font(27, "Bold"), fill=col, anchor="rm")
            d.rounded_rectangle((36, y + 44, sw - 36, y + 54), radius=5, fill=(230, 234, 231, 255))
            bw = (sw - 72) * pct / 100 * kk
            if bw > 2:
                d.rounded_rectangle((36, y + 44, 36 + max(10, bw), y + 54), radius=5, fill=col + (255,))
            y += 74

    k = ease_out_back((lt - 0.1) / 0.6)
    phone(img, (540, 728 + (1 - k) * 80), 0.86, screen, clamp01((lt - 0.1) / 0.3))


def scene_endcard(img, lt, dur):
    paste_alpha(img, logo(80), (56, 52))
    k = ease_out_back(lt / 0.6)
    lg = logo(170)
    s = max(0.05, k)
    lgs = lg.resize((max(1, int(lg.width * s)), max(1, int(lg.height * s))), Image.LANCZOS)
    paste_alpha(img, lgs, ((W - lgs.width) / 2, 380 + (lg.height - lgs.height) / 2), clamp01(lt / 0.3))
    k1 = ease_out(clamp01((lt - 0.25) / 0.5))
    draw_text(img, (W / 2, 660 + (1 - k1) * 40), "Know your margins.", font(70, "Bold"), DARK, clamp01((lt - 0.25) / 0.3), anchor="mm")
    k2 = ease_out(clamp01((lt - 0.4) / 0.5))
    draw_text(img, (W / 2, 750 + (1 - k2) * 40), "Try Upvia today", font(70, "Bold"), GREEN, clamp01((lt - 0.4) / 0.3), anchor="mm")
    draw_text(img, (W / 2, 835 + (1 - k2) * 40), "សាកល្បងប្រើ Upvia ថ្ងៃនេះ", font(46, "Bold"), DARK, clamp01((lt - 0.5) / 0.3), anchor="mm")
    if lt > 0.8:
        k3 = ease_out_back((lt - 0.8) / 0.5)
        pulse = 1 + 0.035 * math.sin((lt - 1.3) * 2 * math.pi * 1.1) if lt > 1.3 else k3
        bw, bh = 640 * pulse, 130 * pulse
        b = Image.new("RGBA", img.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((W / 2 - bw / 2, 960, W / 2 + bw / 2, 960 + bh), radius=int(bh / 2), fill=GREEN + (255,))
        bd.text((W / 2, 960 + bh / 2), "ចាប់ផ្តើមឥឡូវនេះ  →", font=font(52, "Bold"), fill=WHITE, anchor="mm")
        img.alpha_composite(b)
    draw_text(img, (W / 2, 1180), "Track sales & costs  •  See all 6 margins in one place",
              font(30, "SemiBold"), MUTED, clamp01((lt - 1.1) / 0.4), anchor="mm")


SCENES = {
    "hook": scene_hook,
    "formula": scene_formula,
    "shop": scene_shop,
    "gross": lambda img, lt, dur: _stage("gross", img, lt, dur),
    "gross_kpi": lambda img, lt, dur: _stage_kpi("gross", img, lt, dur),
    "contrib": lambda img, lt, dur: _stage("contrib", img, lt, dur),
    "contrib_kpi": lambda img, lt, dur: _stage_kpi("contrib", img, lt, dur),
    "ebitda": lambda img, lt, dur: _stage("ebitda", img, lt, dur, with_kpi=True),
    "operating": lambda img, lt, dur: _stage("operating", img, lt, dur, with_kpi=True),
    "net": lambda img, lt, dur: _stage("net", img, lt, dur),
    "net_kpi": lambda img, lt, dur: _stage_kpi("net", img, lt, dur),
    "cltv": scene_cltv,
    "recap": scene_recap,
    "app": scene_app,
    "endcard": scene_endcard,
}
