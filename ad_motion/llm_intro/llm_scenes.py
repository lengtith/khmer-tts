"""LLM Introduction (Seksaa Tech): motion style 1 `clean` recoloured to the Seksaa Tech brand (navy #082B51 + gold
#E9A230, from assets/seksaa_logo.jpg). Scenes fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16).
Script adapted from ~/Videos/LLM/01 - Introduction/01. Introduction.script.json (our own Khmer explainer; no footage
from the source course video is used).
"""
import functools, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import clean_theme as T  # noqa: E402
from clean_theme import WHITE, ease_out, ease_io, spring, seg, blur_in, glass, bloom, light_layer  # noqa: E402
import contact  # noqa: E402

# ---------------------------------------------------------------- Seksaa Tech colour system
NAVY = (8, 43, 81)               # brand navy (logo)
GOLD = (233, 162, 48)            # brand gold (logo)
GOLD_HI = (255, 214, 130)
SKY = (110, 170, 240)            # light navy-blue for glows / lines
SOFT = (176, 196, 224)           # secondary text
GREEN = (90, 215, 140)
RED = (240, 90, 90)
T.BG_TOP, T.BG_DEEP = (14, 56, 104), (3, 12, 26)   # clean gradient in brand navy
T.MUTED, T.BLUE = SOFT, SKY
EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
LOGO = D.parent / "assets" / "seksaa_logo.jpg"


def background(t):
    """Brand-navy clean background: one navy-blue and one faint gold light drifting."""
    W, H = S.W, S.H
    img = T._base(W, H).copy()
    for i, (fx, fy, r, col, a) in enumerate(((0.2, 0.18, 640, (40, 90, 170), 0.34), (0.84, 0.8, 680, (150, 100, 30), 0.22))):
        x = fx * W + 70 * math.sin(t * 0.13 + i * 2.1); y = fy * H + 50 * math.cos(t * 0.11 + i)
        S.add_glow(img, (x, y), r, col, a)
    return img


def vert():
    return S.H > S.W


def finish(img):
    T.vignette(img)


# ---------------------------------------------------------------- small toolkit
def txt(img, xy, s, size, fill=WHITE, a=1.0, anchor="mm", weight="Bold"):
    if a <= 0 or size < 2:          # popping text starts at size 0 (2026-12-16 render crash)
        return
    draw_text(img, xy, s, font(size, weight), fill, a, anchor)


def wrap(s, f, maxw):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and text_w(t, f) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    return lines


@functools.lru_cache(maxsize=64)
def emoji(ch, size):
    f = ImageFont.truetype(EMOJI_FONT, 160)
    im = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20, 20), ch, font=f, embedded_color=True)
    b = im.getchannel("A").getbbox(); im = im.crop(b) if b else im
    return im.resize((size, max(1, int(size * im.height / im.width))), Image.LANCZOS)


def put(img, spr, cx, cy, a=1.0, scale=1.0):
    T.paste_center(img, spr, cx, cy, scale, a)


def pop(lt, t0, d=0.5):
    return clamp01(spring(lt - t0, 1.3, 6.0)) if lt > t0 else 0.0


def pill(img, cx, cy, s, size, k, bg=GOLD, fg=NAVY, em=None, weight="Bold"):
    """Rounded pill (gold by default) with optional emoji in front; pops with k. 1.25x in 9:16."""
    if k <= 0: return
    if vert(): size = int(size * 1.25)
    f = font(size, weight); tw = text_w(s, f); ew = int(size * 1.15) if em else 0
    w, h = tw + ew + size * 1.4 + (size * 0.3 if em else 0), size * 1.9
    lay = light_layer(img); d = ImageDraw.Draw(lay)
    sc = 0.8 + 0.2 * k; w2, h2 = w * sc, h * sc
    d.rounded_rectangle((cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2), h2 / 2, fill=tuple(bg) + (240,),
                        outline=tuple(min(255, c + 60) for c in bg) + (255,), width=2)
    paste_alpha(img, lay, (0, 0), clamp01(k))
    x0 = cx - (tw + ew + (size * 0.3 if em else 0)) * sc / 2
    if em: put(img, emoji(em, int(ew * sc)), x0 + ew * sc / 2, cy, clamp01(k)); x0 += (ew + size * 0.3) * sc
    if int(size * sc) >= 2: draw_text(img, (x0, cy), s, font(int(size * sc), weight), fg, clamp01(k), "lm")


def bubble(img, x, y, w, s, side, k, size=38, typed=1.0):
    """Chat bubble; top-left (x, y), width w. side 'me' = gold (right), 'ai' = glass (left). Returns its height."""
    f = font(size, "Regular" if side == "ai" else "Bold")
    words = s.split(" ")
    shown = " ".join(words[: max(1, int(round(len(words) * clamp01(typed))))]) if typed < 1 else s
    lines = wrap(s, f, w - size * 1.4)
    lh = size * 1.5; h = len(lines) * lh + size * 1.0
    if k <= 0: return h
    lay = light_layer(img); d = ImageDraw.Draw(lay)
    if side == "me":
        d.rounded_rectangle((x, y, x + w, y + h), 30, fill=GOLD + (245,))
    else:
        d.rounded_rectangle((x, y, x + w, y + h), 30, fill=(255, 255, 255, 30), outline=(255, 255, 255, 80), width=2)
    paste_alpha(img, lay, (0, (1 - k) * 30), k)
    shown_lines = wrap(shown, f, w - size * 1.4)
    for i, ln in enumerate(shown_lines):
        draw_text(img, (x + size * 0.7, y + size * 0.5 + i * lh + (1 - k) * 30), ln, f, NAVY if side == "me" else WHITE, k, "la")
    return h


def arrow(img, p0, p1, a, col=SKY, w=5):
    if a <= 0: return
    lay = light_layer(img); d = ImageDraw.Draw(lay)
    x0, y0 = p0; x1 = x0 + (p1[0] - x0) * a; y1 = y0 + (p1[1] - y0) * a
    d.line((x0, y0, x1, y1), fill=col + (230,), width=w)
    ang = math.atan2(y1 - y0, x1 - x0); s = 18
    d.polygon([(x1, y1), (x1 - s * math.cos(ang - 0.45), y1 - s * math.sin(ang - 0.45)),
               (x1 - s * math.cos(ang + 0.45), y1 - s * math.sin(ang + 0.45))], fill=col + (230,))
    img.alpha_composite(lay)


def node(img, cx, cy, w, h, em, kh, en, k, edge=SKY):
    """Glass card with an emoji and a Khmer label (+ small English). 9:16 draws it 1.35x (read on a phone)."""
    if k <= 0: return
    if vert(): w, h = w * 1.35, h * 1.35
    y = cy + (1 - k) * 30
    lay = light_layer(img); ImageDraw.Draw(lay).rounded_rectangle((cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), 32, fill=edge + (90,))
    bloom(img, lay, 30, 0.35 * k)
    glass(img, (cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), k, 32)
    if em: put(img, emoji(em, int(h * 0.34)), cx, y - h * 0.18, k)
    txt(img, (cx, y + h * (0.2 if em else 0.0)), kh, int(h * 0.15) if em else int(h * 0.2), WHITE, k)
    if en: txt(img, (cx, y + h * (0.36 if em else 0.24)), en, int(h * 0.09), SOFT, k, weight="Medium")


def check(img, x, y, k, r=24, ok=True):
    if k <= 0: return
    lay = light_layer(img); d = ImageDraw.Draw(lay); col = GREEN if ok else RED
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * min(1, k * 2)),))
    if ok: d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], fill=(255, 255, 255, 255), width=int(r * 0.25))
    else:
        o = r * 0.4; d.line([(x - o, y - o), (x + o, y + o)], fill=(255, 255, 255, 255), width=int(r * 0.25))
        d.line([(x - o, y + o), (x + o, y - o)], fill=(255, 255, 255, 255), width=int(r * 0.25))
    img.alpha_composite(lay)


def heading(img, kh, en, lt, delay=0.1, y=None, size=None):
    v = vert()
    T.title(img, kh, en, S.W / 2, y or (130 if not v else 300), lt, delay, size or (74 if not v else 68))


@functools.lru_cache(maxsize=4)
def logo_badge(h):
    lg = Image.open(LOGO).convert("RGBA").resize((int(h * 0.86),) * 2, Image.LANCZOS)
    b = Image.new("RGBA", (h, h), (0, 0, 0, 0)); m = Image.new("L", (h, h), 0)
    ImageDraw.Draw(m).ellipse((0, 0, h - 1, h - 1), fill=255)
    b.paste(Image.new("RGBA", (h, h), WHITE + (255,)), (0, 0), m)
    lm = Image.new("L", lg.size, 0); ImageDraw.Draw(lm).ellipse((0, 0, lg.width - 1, lg.height - 1), fill=255)
    b.paste(lg, ((h - lg.width) // 2, (h - lg.height) // 2), lm)
    return b


def brand_corner(img, a=0.9):
    """Small Seksaa Tech badge in the corner (inside the FB safe area in 9:16). Drawn ONCE on the finished frame by
    render_llm (after push-in + dissolve), never inside a scene: per-scene badges zoomed differently and showed double
    during every transition (user 2026-12-16)."""
    h = 70 if not vert() else 84
    x, y = (S.W - 70, 70) if not vert() else (S.W - 90, 230)
    put(img, logo_badge(h), x, y, a)


# ================================================================ scenes
def s_intro(img, lt, dur):
    v = vert(); W = S.W
    bw = 760 if not v else 860; x0 = (W - bw) / 2 + (60 if not v else 50)
    y0 = 300 if not v else 620
    h1 = bubble(img, x0 + bw * 0.28, y0, bw * 0.72, "អេអាយ អាចធ្វើអ្វីបានខ្លះ?", "me", ease_out(seg(lt, 0.4, 1.0)), 40)
    bubble(img, x0, y0 + h1 + 30, bw, "ខ្ញុំអាចឆ្លើយសំណួរ ជួយសរសេរអត្ថបទ បកប្រែភាសា និងពន្យល់មេរៀនឱ្យងាយយល់ ដូចជាកំពុងជជែកជាមួយមិត្តម្នាក់។",
           "ai", ease_out(seg(lt, 1.4, 1.9)), 38, seg(lt, 1.6, dur * 0.42))
    put(img, emoji("🤖", 70 if not v else 84), x0 - 60, y0 + h1 + 70, ease_out(seg(lt, 1.4, 1.9)))
    k = ease_out(seg(lt, dur * 0.5, dur * 0.5 + 0.6))
    if k > 0:
        qy = (y0 + h1 + 330) if not v else 1300
        txt(img, (W / 2, qy), "តើវាធ្វើបានដោយរបៀបណា?", 56 if not v else 58, GOLD_HI, k)
    heading(img, "ស្គាល់ AI និង LLM", "តាមរបៀបងាយយល់", lt, 0.1)
    finish(img)


def s_ai_llm(img, lt, dur):
    v = vert(); cx = S.W / 2; cy = 600 if not v else 1000
    R = 330 if not v else 440
    k = ease_out(seg(lt, 0.2, 1.0))
    if k > 0:
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.ellipse((cx - R * k, cy - R * k, cx + R * k, cy + R * k), fill=(40, 90, 170, 70), outline=SKY + (220,), width=5)
        img.alpha_composite(lay)
        txt(img, (cx, cy - R * 0.72), "AI · បញ្ញាសិប្បនិម្មិត", 46 if not v else 48, WHITE, k)
    for i, (em, s) in enumerate((("🖼️", "ស្គាល់រូបភាព"), ("💬", "ប្រើភាសា"))):
        kk = ease_out(seg(lt, dur * 0.3 + i * 0.4, dur * 0.3 + i * 0.4 + 0.5))
        pill(img, cx + (-1 if i == 0 else 1) * R * 0.48, cy - R * 0.3, s, 32, kk, (255, 255, 255), NAVY, em)
    r2 = R * 0.42; k2 = pop(lt, dur * 0.72)
    if k2 > 0:
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.ellipse((cx - r2 * k2, cy + R * 0.25 - r2 * k2, cx + r2 * k2, cy + R * 0.25 + r2 * k2), fill=GOLD + (235,))
        bloom(img, lay, 40, 0.6); img.alpha_composite(lay)
        txt(img, (cx, cy + R * 0.25), "LLM", int(88 * k2), NAVY, clamp01(k2))
    heading(img, "AI និង LLM", "AI · LLM", lt)
    finish(img)


def s_llm_name(img, lt, dur):
    v = vert(); W = S.W
    words = [("L", "Large", "ធំ"), ("L", "Language", "ភាសា"), ("M", "Model", "ម៉ូដែល")]
    gap = 520 if not v else 330; cy = 420 if not v else 760
    for i, (c, en, kh) in enumerate(words):
        x = W / 2 + (i - 1) * gap
        k = pop(lt, 0.2 + i * 0.25)
        txt(img, (x, cy), c, int(150 * max(0.1, k)), GOLD, clamp01(k))
        ke = ease_out(seg(lt, 1.2 + i * 0.3, 1.8 + i * 0.3))
        txt(img, (x, cy + 120), en, 52 if not v else 44, WHITE, ke, weight="SemiBold")
        txt(img, (x, cy + 190), kh, 44 if not v else 40, SOFT, ke)
    k = ease_out(seg(lt, dur * 0.22, dur * 0.22 + 0.6))
    pill(img, W / 2, cy + (300 if not v else 310), "= ម៉ូដែលភាសាធំ", 48, k)
    jobs = [("📘", "ពន្យល់មេរៀន"), ("📝", "សង្ខេបអត្ថបទ"), ("✉️", "ព្រាងសារ")]
    for i, (em, s) in enumerate(jobs):
        t0 = dur * 0.62 + i * 0.45
        x, y = (W / 2 + (i - 1) * 520, 880) if not v else (W / 2, 1300 + i * 120)
        pill(img, x, y, s, 38, ease_out(seg(lt, t0, t0 + 0.5)), (255, 255, 255), NAVY, em)
    finish(img)


def s_next_word(img, lt, dur):
    v = vert(); W = S.W
    cy = 470 if not v else 820
    f = font(70 if not v else 62)
    s = "ពេលស្រេកទឹក ខ្ញុំចង់ផឹក"
    sw = text_w(s, f); bw = 220
    x0 = W / 2 - (sw + 30 + bw) / 2
    k = ease_out(seg(lt, 0.2, 0.8))
    draw_text(img, (x0, cy), s, f, WHITE, k, "lm")
    bx = x0 + sw + 30
    t_drop = dur * 0.32
    if lt < t_drop:
        blink = 0.5 + 0.5 * math.sin(lt * 7)
        lay = light_layer(img); ImageDraw.Draw(lay).rounded_rectangle((bx, cy - 55, bx + bw, cy + 55), 20, outline=GOLD + (int(255 * blink * k),), width=5)
        img.alpha_composite(lay)
        txt(img, (bx + bw / 2, cy), "?", 70, GOLD, k * blink)
    else:
        kk = pop(lt, t_drop)
        lay = light_layer(img); ImageDraw.Draw(lay).rounded_rectangle((bx, cy - 55, bx + bw, cy + 55), 20, fill=GOLD + (240,))
        bloom(img, lay, 30, 0.6 * clamp01(kk)); paste_alpha(img, lay, (0, -(1 - clamp01(kk)) * 120), clamp01(kk))
        txt(img, (bx + bw / 2, cy - (1 - clamp01(kk)) * 120), "ទឹក", 66, NAVY, clamp01(kk))
    k2 = ease_out(seg(lt, dur * 0.48, dur * 0.48 + 0.6)); k3 = ease_out(seg(lt, dur * 0.62, dur * 0.62 + 0.6))
    ka = ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.5))
    if not v:
        yy = cy + 230
        node(img, W / 2 - 330, yy, 380, 190, "🧩", "បរិបទ", "Context", k2)
        arrow(img, (W / 2 - 120, yy), (W / 2 + 120, yy), ka, GOLD)
        node(img, W / 2 + 330, yy, 380, 190, "➡️", "បំណែកបន្ទាប់", "Next piece", k3)
    else:
        node(img, W / 2, 1100, 420, 190, "🧩", "បរិបទ", "Context", k2)
        arrow(img, (W / 2, 1240), (W / 2, 1300), ka, GOLD)
        node(img, W / 2, 1440, 420, 190, "➡️", "បំណែកបន្ទាប់", "Next piece", k3)
    heading(img, "ហេតុអ្វីវាអាចតពាក្យបាន?", "Predicting the next piece", lt)
    finish(img)


TOK_ANS = ["ទំនិញ", "នឹង", "មក", "យឺត", "មួយ", "ថ្ងៃ", "។"]


def token_row(img, toks, cx, cy, n_on, size, cols=(GOLD, SKY), gap=16, a=1.0):
    f = font(size); ws = [text_w(t, f) + size * 0.9 for t in toks]
    tot = sum(ws) + gap * (len(toks) - 1); x = cx - tot / 2
    for i, (t, w) in enumerate(zip(toks, ws)):
        k = clamp01(n_on - i)
        if k > 0:
            lay = light_layer(img); col = cols[i % len(cols)]
            ImageDraw.Draw(lay).rounded_rectangle((x, cy - size * 0.8, x + w, cy + size * 0.8), 16, fill=col + (60,), outline=col + (255,), width=3)
            paste_alpha(img, lay, (0, (1 - k) * 20), k * a)
            draw_text(img, (x + w / 2, cy + (1 - k) * 20), t, f, WHITE, k * a, "mm")
        x += w + gap


def s_predict(img, lt, dur):
    v = vert(); W = S.W
    cy = 400 if not v else 760
    n = seg(lt, 0.2, dur * 0.38) * len(TOK_ANS)
    token_row(img, TOK_ANS, W / 2, cy, n, 50 if not v else 44)
    txt(img, (W / 2, cy - 110), "ម្តងបន្តិចៗ រហូតបានជាចម្លើយ", 40, SOFT, ease_out(seg(lt, 0.3, 0.9)))
    # phone keyboard suggestions vs LLM context
    k = ease_out(seg(lt, dur * 0.42, dur * 0.42 + 0.6))
    if k > 0:
        px, py = (W / 2 - 420, 760) if not v else (W / 2, 1060)
        glass(img, (px - 300, py - 90, px + 300, py + 90), k, 30)
        for i, s in enumerate(("ទឹក", "កាហ្វេ", "តែ")):
            txt(img, (px - 200 + i * 200, py), s, 40, WHITE, k)
        txt(img, (px, py + 130), "ណែនាំពាក្យលើទូរស័ព្ទ", 34, SOFT, k)
        k2 = ease_out(seg(lt, dur * 0.6, dur * 0.6 + 0.6))
        qx, qy = (W / 2 + 420, 760) if not v else (W / 2, 1420)
        node(img, qx, qy, 560, 210, "🧠", "LLM · បរិបទវែង ស្មុគស្មាញ", "Long, complex context", k2, GOLD)
    heading(img, "បង្កើតចម្លើយម្តងមួយបំណែក", "One piece at a time", lt)
    finish(img)


def s_tokens(img, lt, dur):
    v = vert(); W = S.W
    toks = ["AI", " ជួយ", "យើង", "រៀន", "!"] if True else []
    cy = 470 if not v else 720
    full = "AI ជួយយើងរៀន!"
    t_split = dur * 0.2
    if lt < t_split:
        txt(img, (W / 2, cy), full, 90 if not v else 80, WHITE, ease_out(seg(lt, 0.1, 0.6)))
    else:
        token_row(img, ["AI", "ជួយ", "យើង", "រៀន", "!"], W / 2, cy, 5, 74 if not v else 62, (GOLD, SKY, GREEN, (200, 140, 255), RED),
                  gap=int(16 + 30 * ease_out(seg(lt, t_split, t_split + 0.6)) * (1 - ease_io(seg(lt, dur * 0.7, dur * 0.82)))))
    pill(img, W / 2, cy + (170 if not v else 170), "Token = បំណែកអត្ថបទ", 44, pop(lt, dur * 0.1))
    kinds = [("ពាក្យទាំងមូល", "whole word"), ("ផ្នែកនៃពាក្យ", "part of a word"), ("សញ្ញាវណ្ណយុត្តិ", "punctuation")]
    for i, (kh, en) in enumerate(kinds):
        t0 = dur * 0.3 + i * 0.4
        x, y = (W / 2 + (i - 1) * 520, 820) if not v else (W / 2, 1075 + i * 190)
        node(img, x, y, 460 if not v else 520, 160 if not v else 130, None, kh, en, ease_out(seg(lt, t0, t0 + 0.5)))
    pill(img, W / 2, (960 if not v else 1610), "រូបភាពប្រៀបធៀប", 30, ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.5)), (255, 255, 255), NAVY, "🧩")
    heading(img, "Token ជាបំណែកអត្ថបទ", "Tokens", lt)
    finish(img)


def flow3(img, lt, dur, items, t0s, y, w=420, h=230):
    v = vert(); W = S.W
    if not v:
        xs = [W / 2 - 600, W / 2, W / 2 + 600]; ys = [y] * 3
    else:
        xs = [W / 2] * 3; ys = [y, y + 380, y + 760]
    for i, ((em, kh, en), t0) in enumerate(zip(items, t0s)):
        node(img, xs[i], ys[i], w, h, em, kh, en, ease_out(seg(lt, t0, t0 + 0.6)), GOLD if i == 2 else SKY)
        if i < 2:
            a = ease_out(seg(lt, t0 + 0.4, t0 + 0.9))
            if not v: arrow(img, (xs[i] + w / 2 + 20, y), (xs[i + 1] - w / 2 - 20, y), a, GOLD)
            else: arrow(img, (W / 2, ys[i] + h / 2 + 10), (W / 2, ys[i + 1] - h / 2 - 10), a, GOLD)
    return xs, ys


def dials(img, cx, cy, lt, k, n=3, r=34):
    if k <= 0: return
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * (r * 2.8)
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 255, 255, 30), outline=GOLD + (255,), width=4)
        a = lt * (1.2 + i * 0.5) + i
        d.line((x, cy, x + r * 0.75 * math.cos(a), cy + r * 0.75 * math.sin(a)), fill=GOLD_HI + (255,), width=6)
        paste_alpha(img, lay, (0, 0), k)


def s_training(img, lt, dur):
    v = vert()
    xs, ys = flow3(img, lt, dur, [("📚", "អត្ថបទគំរូ", "Sample text"), ("⚙️", "ការហ្វឹកហាត់", "Training"), ("🧠", "ម៉ូដែល", "Model")],
                   [0.3, dur * 0.25, dur * 0.45], 520 if not v else 560)
    k = ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.5))
    dy = 190 if not v else 0
    dx = 0 if not v else 0
    if not v: dials(img, xs[1], ys[1] + dy, lt, k)
    else: dials(img, S.W / 2, ys[2] + 250, lt, k, r=44)
    txt(img, (xs[1] if not v else S.W / 2, (ys[1] + dy + 80) if not v else ys[2] + 350), "កែតម្រូវតម្លៃខាងក្នុង បន្តិចម្តងៗ", 36 if not v else 44, SOFT, k)
    heading(img, "វារៀនមកពីណា?", "Training", lt)
    finish(img)


def s_finetune(img, lt, dur):
    v = vert(); W = S.W
    x = (W / 2 - 420) if not v else W / 2 - 200
    y0 = 330 if not v else 560
    marks = [False, False, True, True, True]
    for i, ok in enumerate(marks):
        t0 = 0.3 + i * (dur * 0.35 / 5)
        k = ease_out(seg(lt, t0, t0 + 0.4))
        yy = y0 + i * (90 if not v else 100)
        glass(img, (x - 60, yy - 36, x + 400, yy + 36), k * 0.8, 30)
        txt(img, (x + 20, yy), f"លំហាត់ {i + 1}", 36, WHITE, k, "lm")
        check(img, x + 340, yy, seg(lt, t0 + 0.2, t0 + 0.6), 24, ok)
    k2 = ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.6))
    bx, by, bw = ((W / 2 + 80), 360, 700) if not v else (90, 1130, 900)
    h = bubble(img, bx, by, bw, "សូមជួយពន្យល់មេរៀននេះ ឱ្យខ្លី និងងាយយល់", "me", k2, 36)
    bubble(img, bx, by + h + 24, bw, "បាទ! នេះជាការពន្យល់ខ្លីៗ ៣ ចំណុច...", "ai", ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.5)), 36)
    pill(img, W / 2, 960 if not v else 1560, "ហ្វឹកហាត់ មិនមែនចាំគ្រប់យ៉ាងត្រឹមត្រូវទេ", 36, ease_out(seg(lt, dur * 0.75, dur * 0.75 + 0.5)), RED, WHITE, "⚠️")
    heading(img, "រៀនពីកំហុស និងធ្វើតាមសំណើ", "Practice and fine-tuning", lt)
    finish(img)


def network(img, cx, cy, w, h, lt, k, layers=(4, 6, 6, 4), glow_col=GOLD):
    if k <= 0: return
    lay = light_layer(img); d = ImageDraw.Draw(lay)
    pts = []
    for i, n in enumerate(layers):
        x = cx - w / 2 + w * i / (len(layers) - 1)
        pts.append([(x, cy - h / 2 + h * (j + 0.5) / n) for j in range(n)])
    for a, b in zip(pts, pts[1:]):
        for p in a:
            for q in b: d.line((p, q), fill=SKY + (60,), width=2)
    pulse = (lt * 1.2) % 1
    for i, col in enumerate(pts):
        on = abs(i / (len(pts) - 1) - pulse) < 0.18
        for (x, y) in col:
            r = 12
            d.ellipse((x - r, y - r, x + r, y + r), fill=(glow_col if on else SKY) + (255,))
    bloom(img, lay, 14, 0.6 * k); paste_alpha(img, lay, (0, 0), k)


def s_models(img, lt, dur):
    v = vert(); W = S.W
    t_cards = dur * 0.42
    a = 1 - ease_io(seg(lt, t_cards - 0.4, t_cards))
    if a > 0:
        y = 520 if not v else 900
        if not v:
            node(img, W / 2 - 640, y, 340, 200, "❓", "សំណួរ", "Question", ease_out(seg(lt, 0.2, 0.7)) * a)
            network(img, W / 2, y, 560, 360, lt, ease_out(seg(lt, 0.6, 1.2)) * a)
            node(img, W / 2 + 640, y, 340, 200, "💬", "ចម្លើយ", "Answer", ease_out(seg(lt, 1.2, 1.7)) * a, GOLD)
            arrow(img, (W / 2 - 460, y), (W / 2 - 300, y), a * ease_out(seg(lt, 0.5, 0.9)), GOLD)
            arrow(img, (W / 2 + 300, y), (W / 2 + 460, y), a * ease_out(seg(lt, 1.1, 1.5)), GOLD)
        else:
            node(img, W / 2, y - 420, 420, 200, "❓", "សំណួរ", "Question", ease_out(seg(lt, 0.2, 0.7)) * a)
            network(img, W / 2, y, 700, 420, lt, ease_out(seg(lt, 0.6, 1.2)) * a)
            node(img, W / 2, y + 420, 420, 200, "💬", "ចម្លើយ", "Answer", ease_out(seg(lt, 1.2, 1.7)) * a, GOLD)
    cards = [("⚡", "ឆ្លើយលឿន", "Fast"), ("🧩", "ការងារស្មុគស្មាញ", "Complex tasks"), ("🌐", "ពូកែភាសា", "Languages")]
    for i, (em, kh, en) in enumerate(cards):
        t0 = t_cards + 0.2 + i * 0.5
        k = ease_out(seg(lt, t0, t0 + 0.6))
        x, y = (W / 2 + (i - 1) * 520, 540) if not v else (W / 2, 620 + i * 350)
        node(img, x, y, 440 if not v else 560, 260 if not v else 230, em, kh, en, k, [SKY, GOLD, GREEN][i])
    pill(img, W / 2, 900 if not v else 1560, "សាកជាមួយការងារដែលអ្នកចង់ធ្វើ", 36, ease_out(seg(lt, dur * 0.82, dur * 0.82 + 0.5)))
    heading(img, "ម៉ូដែលនីមួយៗ មិនដូចគ្នា", "Inside the model · Different models", lt)
    finish(img)


def s_scaling(img, lt, dur):
    v = vert(); W = S.W
    bars = [("📚", "ទិន្នន័យ"), ("🧠", "ទំហំម៉ូដែល"), ("🖥️", "កុំព្យូទ័រ")]
    base = 760 if not v else 980
    for i, (em, s) in enumerate(bars):
        x = (W / 2 - 700 + i * 200) if not v else (W / 2 - 300 + i * 300)
        g = ease_out(seg(lt, 0.3 + i * 0.3, dur * 0.4))
        hh = (80 + 300 * g) if not v else (80 + 320 * g)
        lay = light_layer(img); ImageDraw.Draw(lay).rounded_rectangle((x - 50, base - hh, x + 50, base), 16, fill=GOLD + (220,))
        bloom(img, lay, 20, 0.4); img.alpha_composite(lay)
        put(img, emoji(em, 54), x, base - hh - 50, clamp01(g * 3))
        txt(img, (x, base + 46), s, 30, SOFT, 1.0)
    # capability curve: rises then flattens
    k = ease_out(seg(lt, dur * 0.25, dur * 0.7))
    gx, gy, gw, gh = ((W / 2 + 40, 360, 700, 400) if not v else (W / 2 - 380, 1120, 760, 300))
    if k > 0:
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.line((gx, gy + gh, gx + gw, gy + gh), fill=(255, 255, 255, 120), width=3); d.line((gx, gy, gx, gy + gh), fill=(255, 255, 255, 120), width=3)
        n = max(2, int(80 * k)); pts = [(gx + gw * i / 80, gy + gh - gh * (1 - math.exp(-3.2 * i / 80)) / (1 - math.exp(-3.2))) for i in range(n)]
        d.line(pts, fill=SKY + (255,), width=7, joint="curve")
        bloom(img, lay, 10, 0.5); img.alpha_composite(lay)
        txt(img, (gx + gw / 2, gy + gh + 50), "សមត្ថភាព ↑ តែមិនគ្មានដែនកំណត់", 30, SOFT, k)
    pill(img, W / 2, 960 if not v else 1580, "ធំ មិនមែនល្អគ្រប់ការងារទេ", 40, ease_out(seg(lt, dur * 0.74, dur * 0.74 + 0.5)), RED, WHITE)
    heading(img, "ពង្រីកម៉ូដែល", "Scaling Laws", lt)
    finish(img)


def s_inside(img, lt, dur):
    v = vert(); W = S.W
    cx, cy = W / 2, (560 if not v else 980)
    bw, bh = (900, 520) if not v else (860, 620)
    lid = ease_io(seg(lt, dur * 0.4, dur * 0.4 + 1.0))
    network(img, cx, cy, bw * 0.7, bh * 0.6, lt, 0.25 + 0.75 * lid)
    lay = light_layer(img); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 30, outline=SKY + (230,), width=5)
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 30, fill=(10, 30, 60, int(220 * (1 - lid))))
    img.alpha_composite(lay)
    if lid < 1:
        txt(img, (cx, cy), "ប្រអប់ខ្មៅ?", 60, SOFT, 1 - lid)
    # magnifier gliding over the network
    km = ease_out(seg(lt, dur * 0.5, dur * 0.5 + 0.5))
    if km > 0:
        mx = cx + bw * 0.25 * math.sin(lt * 0.9); my = cy + bh * 0.15 * math.cos(lt * 1.1)
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.ellipse((mx - 90, my - 90, mx + 90, my + 90), outline=GOLD + (255,), width=10, fill=(255, 255, 255, 25))
        d.line((mx + 64, my + 64, mx + 150, my + 150), fill=GOLD + (255,), width=18)
        paste_alpha(img, lay, (0, 0), km)
    pill(img, W / 2, (950 if not v else 1500), "យល់ទាំងសមត្ថភាព និងដែនកំណត់", 36, ease_out(seg(lt, dur * 0.75, dur * 0.75 + 0.5)))
    heading(img, "បើកមើលប្រអប់ខាងក្នុង", "Interpretability", lt)
    finish(img)


def s_daily(img, lt, dur):
    v = vert(); W = S.W
    bw = 900 if not v else 940; x0 = (W - bw) / 2
    y0 = 270 if not v else 520
    h1 = bubble(img, x0 + 100, y0, bw - 100, "ជួយសរសេរសារជូនអតិថិជនថា ទំនិញនឹងមកយឺតមួយថ្ងៃ។ សូមប្រើពាក្យសមរម្យ និងខ្លីៗ",
                "me", ease_out(seg(lt, 0.3, 0.9)), 36 if not v else 38)
    bubble(img, x0, y0 + h1 + 26, bw - 100, "ជម្រាបសួរ! សូមអភ័យទោស ទំនិញរបស់លោកអ្នកនឹងមកដល់យឺតមួយថ្ងៃ។ អរគុណសម្រាប់ការអត់ធ្មត់!",
           "ai", ease_out(seg(lt, 1.4, 1.9)), 36 if not v else 38, seg(lt, 1.6, dur * 0.4))
    tips = [("🎯", "គោលបំណង"), ("🧩", "បរិបទ"), ("📋", "ទម្រង់ចម្លើយ")]
    for i, (em, s) in enumerate(tips):
        t0 = dur * 0.55 + i * 0.5
        x, y = (W / 2 + (i - 1) * 420, 850) if not v else (W / 2, 1180 + i * 120)
        pill(img, x, y, s, 40, ease_out(seg(lt, t0, t0 + 0.5)), (255, 255, 255), NAVY, em)
    pill(img, W / 2, 965 if not v else 1560, "អានពិនិត្យ ហើយកែសម្រួល", 32, ease_out(seg(lt, dur * 0.86, dur * 0.86 + 0.5)), GREEN, NAVY, "✅")
    heading(img, "ប្រើវាក្នុងជីវិតប្រចាំថ្ងៃ", "Everyday use", lt, y=(110 if not v else 300))
    finish(img)


def s_verify(img, lt, dur):
    v = vert(); W = S.W
    bw = 900; x0 = (W - bw) / 2
    y0 = 320 if not v else 600
    put(img, emoji("🤖", 70), x0 - 60, y0 + 40, ease_out(seg(lt, 0.3, 0.8)))
    h = bubble(img, x0, y0, bw, "ប្រាសាទនេះសាងសង់នៅឆ្នាំ ១៩៩៩ ដោយមនុស្ស ៣ នាក់ ប្រាកដណាស់!", "ai", ease_out(seg(lt, 0.3, 0.8)), 40)
    k = ease_out(seg(lt, dur * 0.3, dur * 0.3 + 0.4))
    if k > 0:   # the wrong facts get circled
        lay = light_layer(img); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0 - 10, y0 - 10, x0 + bw + 10, y0 + h + 10), 34, outline=RED + (255,), width=6)
        paste_alpha(img, lay, (0, 0), k)
        pill(img, x0 + bw - 120, y0 - 20, "ខុស!", 34, k, RED, WHITE, "⚠️")
    k2 = ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.6))
    yy = y0 + h + (200 if not v else 260)
    node(img, W / 2 - (300 if not v else 0), yy if not v else yy, 460, 220, "📖", "ប្រភពទុកចិត្តបាន", "Trusted source", k2, GREEN)
    if not v:
        arrow(img, (W / 2 - 40, yy), (W / 2 + 120, yy), ease_out(seg(lt, dur * 0.65, dur * 0.65 + 0.4)), GREEN)
        check(img, W / 2 + 230, yy, seg(lt, dur * 0.7, dur * 0.7 + 0.5), 60)
    else:
        check(img, W / 2 + 290, yy, seg(lt, dur * 0.7, dur * 0.7 + 0.5), 50)
    heading(img, "រលូន មិនមែនមានន័យថាត្រឹមត្រូវ", "Always verify", lt)
    finish(img)


RECAP = [("🗣️", "សួរឱ្យច្បាស់"), ("🔍", "ពិនិត្យចម្លើយ"), ("🧠", "ប្រើការវិនិច្ឆ័យរបស់យើង")]


def s_recap(img, lt, dur):
    v = vert(); W = S.W
    x = 560 if not v else 140
    for i, (em, s) in enumerate(RECAP):
        t0 = 0.4 + i * dur * 0.15
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0: continue
        y = (380 if not v else 700) + i * (150 if not v else 200)
        glass(img, (x - 50, y - 56, W - x + 50, y + 56), k * 0.85, 50)
        check(img, x + 10, y, seg(lt, t0, t0 + 0.6), 28)
        put(img, emoji(em, 56), x + 100, y, k)
        draw_text(img, (x + 160 + (1 - k) * 30, y), s, font(54 if not v else 48), WHITE, k, "lm")
    pill(img, W / 2, 900 if not v else 1460, "អរគុណដែលបានទស្សនា!", 44, ease_out(seg(lt, dur * 0.62, dur * 0.62 + 0.5)))
    heading(img, "ចំណុចត្រូវចងចាំ", "Remember", lt)
    finish(img)


def s_follow(img, lt, dur):
    v = vert(); W = S.W
    cy = 230 if not v else 640
    k = pop(lt, 0.2)
    lay = light_layer(img); ImageDraw.Draw(lay).ellipse((W / 2 - 170, cy - 170, W / 2 + 170, cy + 170), fill=GOLD + (160,))
    bloom(img, lay, 60, 0.6 * clamp01(k))
    put(img, logo_badge(220 if not v else 300), W / 2, cy, clamp01(k), 0.6 + 0.4 * clamp01(k))
    T.title(img, "Seksaa Tech", "សិក្សាថិច", W / 2, cy + (190 if not v else 270), lt, 0.5, 76 if not v else 80)
    txt(img, (W / 2, cy + (320 if not v else 440)), "តាមដាន ដើម្បីរៀនអំពីបច្ចេកវិទ្យាថ្មីៗ", 46 if not v else 48, WHITE,
        ease_out(seg(lt, 0.9, 1.5)))
    kb = pop(lt, 1.5)
    pill(img, W / 2, cy + (420 if not v else 580), "Follow · Subscribe", 46, kb, GOLD, NAVY, "🔔")
    kc = ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.6))
    cy2 = cy + (540 if not v else 780)
    txt(img, (W / 2, cy2), f"{contact.PHONE_LABEL_KH}  {contact.PHONE}", 38, SOFT, kc, weight="SemiBold")
    txt(img, (W / 2, cy2 + 60), contact.EMAIL_TECH, 38, SOFT, kc, weight="SemiBold")
    txt(img, (W / 2, cy2 + (130 if not v else 170)), "ប្រាប់យើងក្នុងមតិយោបល់ ពីប្រធានបទបន្ទាប់", 36, GOLD_HI,
        ease_out(seg(lt, dur * 0.55, dur * 0.55 + 0.6)))
    finish(img)


SCENES = {"intro": s_intro, "ai_llm": s_ai_llm, "llm_name": s_llm_name, "next_word": s_next_word, "predict": s_predict,
          "tokens": s_tokens, "training": s_training, "finetune": s_finetune, "models": s_models, "scaling": s_scaling,
          "inside": s_inside, "daily": s_daily, "verify": s_verify, "recap": s_recap, "follow": s_follow}
OWN_KEYWORDS = set(SCENES)
