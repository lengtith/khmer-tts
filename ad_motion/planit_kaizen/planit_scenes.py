"""PlanIt Kaizen promo (Kasan's story): motion style 3 `cinematic`, cartoon Kasan (kasan.py), REAL PlanIt mobile screens
recorded from the app's own Storybook (rec_planit.py) in a glossy phone. Voice: jukeleang_ref (documentary). 9:16 + 16:9.
Scenes only; render_planit.py wires them into render_lib and renders.
"""
import functools, json, math, os, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(D), str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "cinematic")]
import render_lib as R  # noqa: E402  (timeline, VO trim, phrase timing, chunked render, sfx)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_out, ease_slow, title, WARM_WHITE, CHAMPAGNE  # noqa: E402
from kasan import kasan, blink  # noqa: E402

LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
W, H, HORIZ, FPS = R.W, R.H, R.HORIZ, R.FPS
REC = D / "assets" / "rec"
LOGO = D / "assets" / "plan-it-logo.jpg"
URL = "letplanit.com"
# PlanIt brand colours from the logo (#0762B8), user 2026-12-15: "use the plan-it logo colour, not the iInvited style".
# The shared cinematic theme is plum/pink/gold (iInvited): its colours are overridden HERE only (module globals).
BLUE = (7, 98, 184); BLUE_GLOW = (80, 160, 255); ICE = (185, 222, 255); NAVY = (6, 30, 70); NAVY_DEEP = (2, 6, 18)
PURPLE, PURPLE_GLOW = BLUE, BLUE_GLOW          # older names used below = brand blue
WARM_WHITE = (244, 248, 255); CHAMPAGNE = ICE   # cool white / ice text
C.PLUM, C.DEEP, C.PINK_GLOW, C.GOLD, C.CHAMPAGNE = NAVY, NAVY_DEEP, BLUE_GLOW, ICE, (205, 228, 255)
BOKEH = (BLUE_GLOW, ICE, (40, 120, 230))
RED = (235, 70, 80); GREEN = (60, 200, 120)
EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
CJK_FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"

# layout -------------------------------------------------------------------------------------------------------------
if HORIZ:   # 16:9, letterbox bars 81 px
    K_POS, K_SIZE = (520, 640), 560; DESK_Y = 905; TX = 1330; Y_T = 215; Y_T2 = 300
    PH = (1330, 540); PW = 372
else:       # 9:16, Facebook safe area: keep text in y 300..1600
    K_POS, K_SIZE = (540, 1180), 700; DESK_Y = 1500; TX = 540; Y_T = 330; Y_T2 = 430
    PH = (540, 930); PW = 452
IH = int(PW * 1696 / 780)

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["ធ្លាប់អត់", "តាំងចិត្ត", "បីថ្ងៃ", "បោះបង់វិញ"],
    "01": ["កាសាន", "រៀនប្រាំម៉ោង", "ហាត់ប្រាណ", "បោះបង់ទាំងអស់", "ធំពេក"],
    "02": ["កៃហ្សិន", "មួយភាគរយ", "ទម្លាប់តូចៗ"],
    "03": ["ផ្លែនអ៊ីត", "បំបែកគោលដៅធំ", "អានត្រឹម", "សរសេរកូដ", "អាវ៉ង់", "ចុចធីក", "ប្តូរថ្ងៃ", "រៀបលំដាប់"],
    "04": ["បីខែក្រោយមក", "សៀវភៅបួនក្បាល", "កម្មវិធីមួយ"],
    "05": ["កុំចាំ", "ចាប់ផ្តើមពីរឿងតូចបំផុត", "ផ្លែនអ៊ីត"],
}


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


def background(size, t):
    """C.background with PlanIt-blue bokeh (navy stage from the overridden C.PLUM / C.DEEP)."""
    W_, H_ = size; img = C._bg_base(W_, H_).copy().convert("RGBA")
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    for i, (x, y, r, a, sp, c) in enumerate(C._bokeh_spec(W_, H_)):
        x = (x + 22 * t * sp) % (W_ + 200) - 100; y = (y - 9 * t * sp + 14 * math.sin(t * 0.3 + i)) % (H_ + 200) - 100
        m = C._bokeh_sprites(int(r // 8 * 8 + 8))
        tint = Image.new("RGBA", m.size, BOKEH[c] + (0,)); tint.putalpha(m.point(lambda v: int(v * a * 0.5)))
        lay.alpha_composite(tint, (int(x - m.width / 2), int(y - m.height / 2)))
    return C.add(img, lay, 0.85)


# text ---------------------------------------------------------------------------------------------------------------
def _trim(spr):
    b = spr.getchannel("A").getbbox()
    return spr.crop(b) if b else spr


@functools.lru_cache(maxsize=64)
def emoji(ch, size):
    f = ImageFont.truetype(EMOJI_FONT, 160)
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20, 20), ch, font=f, embedded_color=True)
    im = _trim(im)
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


@functools.lru_cache(maxsize=16)
def cjk(txt, size, fill=WARM_WHITE, glow=1.0, gcol=PURPLE_GLOW):
    f = ImageFont.truetype(CJK_FONT, size); pad = size // 2
    w = int(f.getlength(txt)) + 2 * pad
    im = Image.new("RGBA", (w, size + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill=fill + (255,))
    g = Image.new("RGBA", im.size, gcol + (0,)); g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(size * 0.2)))
    g.putalpha(g.getchannel("A").point(lambda v: int(min(255, v * glow)))); g.alpha_composite(im)
    return g


@functools.lru_cache(maxsize=128)
def kh(txt, size, fill=WARM_WHITE, weight="SemiBold", glow=0.0, gcol=PURPLE_GLOW, em=None, em_left=False):
    """Khmer/English line (+ optional emoji after or before it) as one trimmed sprite."""
    t = _trim(title(txt, size, fill, weight, 0.0, glow, gcol))
    if not em: return t
    e = emoji(em, int(size * 1.05)); gap = int(size * 0.3)
    out = Image.new("RGBA", (t.width + gap + e.width, max(t.height, e.height)), (0, 0, 0, 0))
    a, b = (e, t) if em_left else (t, e)
    out.alpha_composite(a, (0, (out.height - a.height) // 2)); out.alpha_composite(b, (a.width + gap, (out.height - b.height) // 2))
    return out


@functools.lru_cache(maxsize=64)
def pill(txt, size, bg, fg=WARM_WHITE, em=None, outline=None):
    t = kh(txt, size, fg, "SemiBold", em=em)
    px, py = int(size * 0.7), int(size * 0.45)
    out = Image.new("RGBA", (t.width + 2 * px, t.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, out.width - 1, out.height - 1), out.height // 2, fill=bg + (225,),
                        outline=(outline or tuple(min(255, v + 70) for v in bg)) + (255,), width=3)
    out.alpha_composite(t, (px, py))
    return out


def say(img, lt, t0, spr, x, y, out_t=None, dur=0.8):
    k = ease_io(seg(lt, t0, t0 + dur))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.35))
    blur_in(img, spr, x, y, k, 18, 26)


# glossy cards / props ----------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=64)
def card(txt, w, h, col, fg=WARM_WHITE, size=None, sub=None):
    """Dark glass schedule card with a coloured edge (the 'too big' tasks)."""
    S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 26 * S, fill=(8, 16, 34, 236), outline=col + (255,), width=4 * S)
    d.rounded_rectangle((0, 0, 14 * S, h * S - 1), 7 * S, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS)
    t = kh(txt, size or int(h * 0.3), fg, "SemiBold")
    if t.width > w - 60: t = t.resize((w - 60, int(t.height * (w - 60) / t.width)), Image.LANCZOS)
    ty = (h - t.height) // 2 if not sub else int(h * 0.22)
    im.alpha_composite(t, (34, ty))
    if sub:
        s = kh(sub, int(h * 0.17), (200, 190, 215), "Regular"); im.alpha_composite(s, (34, ty + t.height + 10))
    g = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); gl = Image.new("RGBA", g.size, col + (0,))
    m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((40, 40, 40 + w, 40 + h), 26, fill=120)
    gl.putalpha(m.filter(ImageFilter.GaussianBlur(18))); g.alpha_composite(gl); g.alpha_composite(im, (40, 40))
    return g


@functools.lru_cache(maxsize=8)
def alarm_phone(w, ringing=True, snoozed=False):
    """Cartoon alarm screen inside the glossy phone (our own drawing, not the PlanIt UI)."""
    sw, sh = 600, 1300
    sc = Image.new("RGB", (sw, sh), (20, 16, 34)); d = ImageDraw.Draw(sc)
    for y in range(sh):
        k = y / sh; d.line([(0, y), (sw, y)], fill=(int(30 + 30 * k), int(20 + 10 * k), int(60 - 20 * k)))
    t = _trim(title("06:00", 190, WARM_WHITE, "Light")); sc.paste(t, ((sw - t.width) // 2, 300), t)
    a = _trim(title("Alarm", 54, (200, 190, 230), "Regular")); sc.paste(a, ((sw - a.width) // 2, 230), a)
    col = (255, 160, 60) if not snoozed else (90, 80, 110)
    d.rounded_rectangle((110, 900, 490, 1010), 55, fill=col)
    s = _trim(title("Snooze", 56, (30, 20, 30), "SemiBold")); sc.paste(s, ((sw - s.width) // 2, 955 - s.height // 2), s)
    if snoozed: sc = Image.eval(sc, lambda v: int(v * 0.55))
    return C.phone(sc, w)


@functools.lru_cache(maxsize=4)
def desk(w):
    h = 220; S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S + 60), 22 * S, fill=(52, 34, 30, 255))
    d.rectangle((0, 0, w * S, 10 * S), fill=(120, 84, 64, 255))
    for i in range(7):
        y = int((30 + i * 26) * S); d.line([(0, y), (w * S, y + 8 * S)], fill=(60, 40, 34, 255), width=S * 2)
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def laptop(w, lid=1.0, glow=1.0):
    """Laptop seen from behind (lid toward camera) with the PlanIt 'pi' logo; lid 0 = closed."""
    lh = int(w * 0.62 * max(0.04, lid)); bh = int(w * 0.06)
    im = Image.new("RGBA", (w + 80, lh + bh + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:   # screen light spilling around the lid
        g = Image.new("L", im.size, 0); ImageDraw.Draw(g).rounded_rectangle((30, 20, w + 50, lh + 50), 30, fill=int(120 * glow))
        gl = Image.new("RGBA", im.size, (150, 170, 255, 0)); gl.putalpha(g.filter(ImageFilter.GaussianBlur(22))); im.alpha_composite(gl)
    d.rounded_rectangle((40, 40, w + 40, 40 + lh), 18, fill=(70, 72, 84, 255), outline=(150, 152, 170, 255), width=3)
    d.rounded_rectangle((20, 40 + lh - 4, w + 60, 40 + lh + bh), 10, fill=(110, 112, 124, 255))
    if lid > 0.35:
        lg = logo(int(min(w, lh) * 0.28)); im.alpha_composite(lg, (40 + (w - lg.width) // 2, 40 + (lh - lg.height) // 2))
    return im


@functools.lru_cache(maxsize=8)
def code_screen(w, lines_on):
    """A small app prototype running on a laptop screen (front view): window, code + a live preview."""
    h = int(w * 0.63)
    im = Image.new("RGBA", (w + 40, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 0, w + 20, h), 16, fill=(18, 20, 30, 255), outline=(120, 124, 150, 255), width=4)
    d.polygon([(0, h + 4), (w + 40, h + 4), (w + 10, h + 60), (30, h + 60)], fill=(110, 112, 124, 255))
    d.rectangle((32, 12, w + 8, 40), fill=(36, 38, 52, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse((44 + i * 22, 20, 58 + i * 22, 34), fill=c)
    cols = [(198, 120, 221), (97, 175, 239), (152, 195, 121), (229, 192, 123), (224, 108, 117)]
    for i in range(min(lines_on, 9)):
        y = 58 + i * 26; x = 44 + (i % 3) * 18
        for j in range(3):
            ln = 30 + ((i * 7 + j * 13) % 60); d.rounded_rectangle((x, y, x + ln, y + 12), 6, fill=cols[(i + j) % 5]); x += ln + 10
    px0 = int(w * 0.62); d.rounded_rectangle((px0, 56, w + 8, h - 14), 12, fill=(240, 238, 250, 255))
    for i in range(3):   # the running app: three ticked rows
        y = 76 + i * 44; d.ellipse((px0 + 14, y, px0 + 38, y + 24), fill=PURPLE)
        d.line([(px0 + 19, y + 12), (px0 + 25, y + 18), (px0 + 34, y + 6)], fill=(255, 255, 255), width=4)
        d.rounded_rectangle((px0 + 48, y + 6, w - 8, y + 18), 6, fill=(200, 196, 220))
    return im


@functools.lru_cache(maxsize=8)
def book(w, col):
    h = int(w * 0.18); S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 8 * S, fill=col + (255,))
    d.rectangle((int(w * 0.9 * S), 6 * S, w * S - 6 * S, h * S - 6 * S), fill=(245, 238, 222, 255))
    d.rectangle((int(w * 0.12 * S), int(h * 0.35 * S), int(w * 0.6 * S), int(h * 0.55 * S)), fill=(255, 230, 170, 255))
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def logo(size, radius=None):
    im = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size * 2 - 1, size * 2 - 1), (radius or size // 4.5) * 2, fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS)); return im


def glow_logo(size):
    lg = logo(size); g = Image.new("RGBA", (size + 120, size + 120), BLUE_GLOW + (0,))
    m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((60, 60, 60 + size, 60 + size), size // 4, fill=200)
    g.putalpha(m.filter(ImageFilter.GaussianBlur(size * 0.18))); g.alpha_composite(lg, (60, 60)); return g


def check_mark(img, cx, cy, r, k, col=GREEN):
    """Green circle + check that draws on (k 0..1)."""
    if k <= 0: return
    S = 2; im = Image.new("RGBA", (int(r * 2.4 * S), int(r * 2.4 * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r * 1.2 * S
    d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), fill=col + (int(255 * min(1, k * 2)),))
    p = [(c - r * 0.45 * S, c), (c - r * 0.1 * S, c + r * 0.35 * S), (c + r * 0.5 * S, c - r * 0.35 * S)]
    kk = clamp01(k * 1.6 - 0.4)
    if kk > 0:
        if kk < 0.4: pts = [p[0], lerp(p[0], p[1], kk / 0.4)]
        else: pts = [p[0], p[1], lerp(p[1], p[2], (kk - 0.4) / 0.6)]
        d.line(pts, fill=(255, 255, 255, 255), width=int(r * 0.22 * S), joint="curve")
    put(img, im.resize((im.width // S, im.height // S), Image.LANCZOS), cx, cy, 0.6 + 0.4 * ease_out(min(1, k * 2)))


def cross_mark(img, cx, cy, r, k):
    if k <= 0: return
    S = 2; im = Image.new("RGBA", (int(r * 2.4 * S),) * 2, (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r * 1.2 * S
    d.ellipse((c - r * S, c - r * S, c + r * S, c + r * S), fill=RED + (255,))
    o = r * 0.4 * S
    d.line([(c - o, c - o), (c + o, c + o)], fill=(255, 255, 255, 255), width=int(r * 0.22 * S))
    d.line([(c - o, c + o), (c + o, c - o)], fill=(255, 255, 255, 255), width=int(r * 0.22 * S))
    put(img, im.resize((im.width // S, im.height // S), Image.LANCZOS), cx, cy, 0.4 + 0.6 * ease_out(k), min(1, k * 2))


def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def shake(lt, t0, amp, dur=0.35):
    k = seg(lt, t0, t0 + dur)
    return 0.0 if k <= 0 or k >= 1 else amp * (1 - k) * math.sin(k * 40)


# PlanIt footage ----------------------------------------------------------------------------------------------------
def _events(name):
    p = REC / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else {"frames": 0, "events": {}}


@functools.lru_cache(maxsize=None)
def nframes(name): return len(list((REC / name).glob("*.png")))


@functools.lru_cache(maxsize=24)
def rec_frame(name, i):
    n = nframes(name)
    if n == 0:   # not recorded yet: dark placeholder
        return Image.new("RGB", (780, 1696), (30, 26, 40))
    return Image.open(REC / name / f"{int(max(0, min(n - 1, i))) + 1:04d}.png").convert("RGB")


def rec_at(name, event, lt, t_event):
    """Frame of recording `name` so that its `event` lands at scene time t_event."""
    ev = _events(name)["events"].get(event, 0.0)
    return rec_frame(name, int((lt - t_event + ev) * FPS))


def phone_screen(img, scr, x, y, w, k_in=1.0, yaw=0.0, lt=0.0, refl=True):
    spr = C.phone(scr, w, (lt * 0.18) % 1.6)
    if yaw: spr = C.tilt(spr, yaw)
    full = C.with_reflection(spr, 8, 0.2, 0.16) if refl else spr
    put(img, full, x, y + (full.height - spr.height) / 2 + (1 - k_in) * 120, 1.0, k_in)


# Kasan + set --------------------------------------------------------------------------------------------------------
def actor(img, lt, k_in=1.0, dx=0.0, dy=0.0, size=None, shadow=True, **pose):
    if pose.get("eyes", "open") == "open" and blink(lt, 3.3, 0.7): pose["eyes"] = "closed"
    spr = kasan(size=size or K_SIZE, **pose)
    x, y = K_POS[0] + dx, K_POS[1] + dy + (1 - k_in) * 80
    if shadow:   # soft glow behind him so he separates from the dark stage
        C.glow_spot(img, x, y - spr.height * 0.1, spr.width * 0.55, (30, 90, 190), 0.35 * k_in)
    put(img, spr, x, y, 1.0, k_in)


def set_desk(img, lt, lid=1.0, glow=1.0, k=1.0, x=None):
    """Desk IN FRONT of Kasan (covers his waist: he sits at it) + laptop on the desk at his left hand side."""
    x = x or K_POS[0]; w = int(K_SIZE * 1.5)
    put(img, desk(w), x, DESK_Y + 110, 1.0, k)
    lp = laptop(int(K_SIZE * 0.46), round(lid, 2), round(glow, 1))
    put(img, lp, x + K_SIZE * 0.5, DESK_Y - lp.height / 2 + 34, 1.0, k)


def head_top(size=None):
    """Canvas y of the top of Kasan's hair (sprite drawn centred on K_POS)."""
    s = size or K_SIZE; h = s * 760 / 600
    return K_POS[1] - h / 2 + 150 / 760 * h


def dim(img, k):
    if k <= 0: return img
    return Image.blend(img.convert("RGB"), Image.new("RGB", img.size, (4, 2, 10)), k).convert("RGBA")


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    t_tam, t_3, t_give = pt(c, lid, "តាំងចិត្ត"), pt(c, lid, "បីថ្ងៃ"), pt(c, lid, "បោះបង់វិញ")
    img = dim(img, 0.45 * (1 - ease_io(seg(lt, 1.6, 3.0))))           # dim morning room, light comes up
    img = C.light_leak(img, lt + 2, 7.0, (170, 205, 255), 0.4 * ease_io(seg(lt, 1.2, 3.0)))   # cool dawn light
    # alarm phone: rings, gets snoozed, slides away
    snooze = 1.15
    if lt < 2.4:
        k_out = ease_io(seg(lt, 1.7, 2.4))
        ring = lt < snooze
        ph = alarm_phone(300 if HORIZ else 360, ring, not ring)
        x = (TX if HORIZ else 540) + shake(lt, 0.0, 14, 1.15) * (1 if ring else 0) * math.sin(lt * 70)
        y = (540 if HORIZ else 820) + 900 * k_out
        put(img, ph, x, y, 1.0, 1 - k_out * 0.5, rot=4 * math.sin(lt * 60) if ring else 0)
        if ring:
            for i in range(3):   # ring waves
                r = 60 + ((lt * 2.2 + i / 3) % 1) * 160
                wv = Image.new("RGBA", (int(r * 2 + 20),) * 2, (0, 0, 0, 0))
                ImageDraw.Draw(wv).arc((10, 10, r * 2 + 10, r * 2 + 10), 200, 340, fill=(255, 190, 120, int(200 * (1 - (r - 60) / 160))), width=6)
                put(img, wv, x, y - ph.height * 0.42, 1.0)
        else:   # finger tap flash on Snooze
            C.glow_spot(img, x, y + ph.height * 0.24, 90, (255, 200, 120), 0.5 * (1 - seg(lt, snooze, snooze + 0.5)))
    # Kasan: tired -> determined fist -> gives up
    k_in = ease_slow(seg(lt, 1.9, 2.8))
    if k_in > 0:
        if lt < t_tam: pose = dict(eyes="tired", brows="sad", mouth="flat", slump=0.4)
        elif lt < t_give: pose = dict(eyes="open", brows="up", mouth="grin", arms="fist", slump=0.0)
        else: pose = dict(eyes="tired", brows="sad", mouth="frown", slump=min(0.8, 0.3 + seg(lt, t_give, t_give + 0.6)), sweat=True)
        actor(img, lt, k_in, **pose)
        set_desk(img, lt, 1.0, 0.8, k_in)
    # Day 1 / Day 2 / Day 3 chips
    xs = [TX - 230, TX, TX + 230] if HORIZ else [300, 540, 780]
    yc = 640 if HORIZ else 560
    for i in range(3):
        t0 = t_3 - 0.6 + i * 0.35
        k = ease_out(seg(lt, t0, t0 + 0.4))
        if k <= 0: continue
        fall = ease_io(seg(lt, t_give, t_give + 0.8)) if i == 2 else 0.0
        put(img, pill(f"Day {i + 1}", 40, (12, 34, 70)), xs[i], yc + fall * 300, 0.7 + 0.3 * k, k * (1 - fall))
        if i < 2: check_mark(img, xs[i] + 84, yc - 40, 26, seg(lt, t0 + 0.2, t0 + 0.7))
        else: cross_mark(img, xs[i] + 84, yc - 40 + fall * 300, 26, seg(lt, t_give - 0.1, t_give + 0.3))
    say(img, lt, t_tam, kh("តាំងចិត្តខ្លាំង តែធ្វើបានតែ ៣ ថ្ងៃ?", 64 if HORIZ else 60, em="😩"), TX, Y_T)
    return img


def s_problem(img, lt, c):
    lid = "01"
    t_k, t_5, t_gym, t_quit, t_big = (pt(c, lid, p) for p in ("កាសាន", "រៀនប្រាំម៉ោង", "ហាត់ប្រាណ", "បោះបង់ទាំងអស់", "ធំពេក"))
    crush = ease_out(seg(lt, t_5 + 0.25, t_5 + 0.55)) * 0.35 + ease_out(seg(lt, t_gym + 0.25, t_gym + 0.55)) * 0.3
    gone = ease_io(seg(lt, t_quit + 0.2, t_quit + 1.0))
    if lt < t_5: pose = dict(eyes="open", brows="neutral", mouth="smile")
    elif lt < t_quit: pose = dict(eyes="open", brows="worried", mouth="open", arms="head", sweat=True, slump=crush)
    else: pose = dict(eyes="tired", brows="sad", mouth="frown", slump=0.75)
    actor(img, lt, 1.0, dy=shake(lt, t_5 + 0.4, 10) + shake(lt, t_gym + 0.4, 10), **pose)
    set_desk(img, lt, 1.0, 0.6)
    # small clutter cards jitter around him
    clutter = [("Gym 5:00 AM", (255, 150, 80)), ("Read 50 pages", (90, 170, 255)), ("Run 10 km", (120, 220, 150)),
               ("No sugar", (255, 110, 160)), ("Wake up 4:30", (255, 210, 90))]
    for i, (txt, col) in enumerate(clutter):
        k = ease_out(seg(lt, t_k + i * 0.18, t_k + i * 0.18 + 0.5)) * (1 - gone)
        if k <= 0: continue
        ox, oy = [(-1, -0.15), (1, -0.05), (-1, 0.35), (1, 0.45), (-0.95, 0.75)][i]
        x = K_POS[0] + ox * (K_SIZE * 0.62 if HORIZ else K_SIZE * 0.5) + 8 * math.sin(lt * 7 + i)
        y = head_top() + oy * K_SIZE * 0.6 + 6 * math.cos(lt * 9 + i)
        put(img, card(txt, 280, 86, col, size=30), x, y, 0.85, k * 0.9, rot=6 * math.sin(i * 2.1))
    # the giant blocks land on his head
    bw = 600 if HORIZ else 720
    for t0, txt, sub, col, off in ((t_5, "5-Hour Coding", "no breaks", RED, 0), (t_gym, "Workout every day", "2 hours", (255, 140, 60), 1)):
        k = ease_out(seg(lt, t0, t0 + 0.45))
        if k <= 0: continue
        top = head_top() - 70 - off * 140                   # rests on his hair, the 2nd on the 1st
        y = -300 + (top + 300) * k + shake(lt, t0 + 0.45, 8)
        y += gone * (H + 400) * (1 + off * 0.3)
        put(img, card(txt, bw, 150, col, size=58, sub=sub), K_POS[0] + (off * 30 - 15), y, 1.0, 1.0, rot=gone * (14 - off * 26))
    say(img, lt, t_big - 0.3, kh("ដាក់គោលដៅធំពេក = ឆាប់បោះបង់", 62 if HORIZ else 58, (255, 200, 200), glow=0.8, gcol=RED),
        TX, Y_T if HORIZ else 300)
    return img


def s_kaizen(img, lt, c):
    lid = "02"
    t_kz, t_1, t_small = pt(c, lid, "កៃហ្សិន"), pt(c, lid, "មួយភាគរយ"), pt(c, lid, "ទម្លាប់តូចៗ")
    calm = ease_slow(seg(lt, 0.0, 2.0))
    img = C.glow_spot(img, K_POS[0], K_POS[1] - K_SIZE * 0.4, K_SIZE * 1.1, (40, 110, 220), 0.45 * calm)
    br = 0.5 + 0.5 * math.sin(lt * 1.6)
    if lt < t_small: pose = dict(eyes="closed", brows="neutral", mouth="flat", breath=br)
    else: pose = dict(eyes="open", brows="up", mouth="smile", breath=br * 0.3)
    actor(img, lt, 1.0, **pose)
    set_desk(img, lt, 1.0, 1.0)
    # KAIZEN title + 改善
    kx, ky = (TX, 230) if HORIZ else (540, 330)
    k = ease_io(seg(lt, t_kz - 0.2, t_kz + 0.8))
    blur_in(img, title("KAIZEN", 110 if HORIZ else 104, WARM_WHITE, "SemiBold", 0.18, 1.2, PURPLE_GLOW), kx, ky, k, 24, 20)
    blur_in(img, cjk("改善", 92 if HORIZ else 86), kx, ky + (120 if HORIZ else 115), ease_io(seg(lt, t_kz + 0.3, t_kz + 1.1)), 20, 16)
    # 1% a day curve (1.01^day)
    kc = ease_io(seg(lt, t_1 - 0.2, t_1 + 2.2))
    if kc > 0:
        gw, gh = (620, 300) if HORIZ else (720, 300)
        gx0, gy0 = (TX - gw / 2, 760) if HORIZ else (540 - gw / 2, 880)
        S = 2; g = Image.new("RGBA", ((gw + 80) * S, (gh + 60) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.line([(30 * S, (gh + 20) * S), ((gw + 40) * S, (gh + 20) * S)], fill=(255, 255, 255, 90), width=3 * S)
        n = int(120 * kc) + 1
        pts = [((30 + gw * i / 120) * S, (gh + 20 - gh * (1.01 ** (i * 365 / 120) - 1) / 36.8) * S) for i in range(n)]
        if len(pts) > 1: d.line(pts, fill=PURPLE_GLOW + (255,), width=7 * S, joint="curve")
        g = g.resize((g.width // S, g.height // S), Image.LANCZOS)
        put(img, g, gx0 + gw / 2 + 10, gy0 - gh / 2 + 10)
        if pts:
            ex, ey = pts[-1][0] / S + gx0 - 30, pts[-1][1] / S + gy0 - gh - 20
            C.glow_spot(img, ex + 10, ey + 10, 40, PURPLE_GLOW, 0.8)
        say(img, lt, t_1 + 1.6, kh("×37 in 1 year", 40, CHAMPAGNE, "SemiBold"), gx0 + gw - 90, gy0 - gh + 75)   # under the curve end
    say(img, lt, t_1, pill("កែលម្អ ១% រៀងរាល់ថ្ងៃ", 46 if HORIZ else 44, (8, 60, 130)),
        TX if HORIZ else 540, 470 if HORIZ else 560)
    return img


def s_planit(img, lt, c):
    lid = "03"
    T = {p: pt(c, lid, p) for p in CUES[lid]}
    # PlanIt logo pops, phone rises
    k_logo = ease_out(seg(lt, T["ផ្លែនអ៊ីត"] - 0.3, T["ផ្លែនអ៊ីត"] + 0.3)) * (1 - ease_io(seg(lt, T["បំបែកគោលដៅធំ"] - 0.3, T["បំបែកគោលដៅធំ"] + 0.2)))
    k_ph = ease_slow(seg(lt, 0.0, 0.9))                          # phone is up from the first second (no empty frame)
    # which recording plays when (each aligned to the phrase it illustrates)
    t_date = T["ចុចធីក"] + 1.6                                   # after the tick: open the date sheet during "easy, no stress"
    if lt < T["អានត្រឹម"]:
        scr = rec_at("create", "tap_title", lt, T["បំបែកគោលដៅធំ"] + 0.2)
    elif lt < t_date:
        scr = rec_at("tasks", "tick_read", lt, T["ចុចធីក"] + 0.25)
    elif lt < T["រៀបលំដាប់"] + 0.2:
        scr = rec_at("create", "tap_tomorrow", lt, T["ប្តូរថ្ងៃ"])     # tomorrow gets picked on "change the day"
    else:
        scr = rec_at("tasks", "drag_push", lt, T["រៀបលំដាប់"] + 0.3)
    if HORIZ:
        actor(img, lt, ease_slow(seg(lt, 0, 0.8)), dx=-80, dy=60, size=480, eyes="open", brows="up", mouth="smile", arms="phone", look=0.8)
    if k_ph > 0:
        img = C.glow_spot(img, PH[0], PH[1], PW * 1.2, (20, 90, 200), 0.45 * k_ph)
        phone_screen(img, scr, PH[0], PH[1], PW, k_ph, 5 * (1 - k_ph), lt)
    if k_logo > 0: put(img, glow_logo(220 if HORIZ else 260), PH[0], PH[1] - 40, 0.6 + 0.4 * k_logo, k_logo)
    # headline + the three habits
    say(img, lt, T["ផ្លែនអ៊ីត"], kh("ប្រើ PlanIt រៀបចំទម្លាប់តូចៗ", 54 if HORIZ else 54, glow=0.6), 540 if HORIZ else 540,
        Y_T - 10 if HORIZ else 300)
    items = [("អាន ៥ ទំព័រ", "អានត្រឹម"), ("កូដ ២០ នាទី", "សរសេរកូដ"), ("អាវ៉ង់ ១៥ ដង", "អាវ៉ង់")]
    for i, (txt, ph) in enumerate(items):
        x, y = (880, 420 + i * 96) if HORIZ else (220 + i * 320, 1560)
        say(img, lt, T[ph], pill(txt, 40 if HORIZ else 34, (10, 30, 62), em="✅", outline=(120, 200, 150)), x, y, dur=0.5)
    return img


def s_result(img, lt, c):
    lid = "04"
    t_3m, t_bk, t_app = pt(c, lid, "បីខែក្រោយមក"), pt(c, lid, "សៀវភៅបួនក្បាល"), pt(c, lid, "កម្មវិធីមួយ")
    actor(img, lt, ease_slow(seg(lt, 0, 0.7)), dy=40 if HORIZ else 120, size=int(K_SIZE * 0.9),
          eyes="happy" if lt > t_app else "open", brows="up", mouth="grin" if lt > t_bk else "smile",
          arms="fist" if lt > t_app + 0.3 else "down")
    say(img, lt, t_3m - 0.2, kh("លទ្ធផល ៣ ខែក្រោយ", 70 if HORIZ else 66, glow=0.8), 1060 if HORIZ else 540, Y_T if HORIZ else 320)
    # books stack (1 -> 4)
    bx, by = (1060, 600) if HORIZ else (290, 900)
    cols = [(200, 70, 80), (60, 130, 200), (230, 170, 60), (90, 170, 110)]
    for i in range(4):
        k = ease_out(seg(lt, t_bk - 0.5 + i * 0.25, t_bk - 0.2 + i * 0.25))
        if k <= 0: continue
        put(img, book(220, cols[i]), bx + (i % 2) * 10 - 5, by - i * 42 - (1 - k) * 260, 1.0, k, rot=(i - 1.5) * 2)
    say(img, lt, t_bk, kh("ចប់សៀវភៅ ៤ ក្បាល", 40 if HORIZ else 38, em="📚", em_left=True), bx, by + 90)
    # laptop: the app he built
    lx, ly = (1600, 700) if HORIZ else (780, 900)
    k = ease_out(seg(lt, t_app - 0.3, t_app + 0.4))
    if k > 0:
        n = int(9 * seg(lt, t_app - 0.2, t_app + 1.4)) + 1
        put(img, code_screen(300, n), lx, ly - (1 - k) * 80, 1.0, k)
        say(img, lt, t_app, kh("បង្កើតបានកម្មវិធីថ្មីមួយ", 40 if HORIZ else 38, em="💻", em_left=True), lx, ly + 150)
    # REAL PlanIt streak: 12-week streak badge from the Productivity Review page
    ks = ease_out(seg(lt, t_app + 1.0, t_app + 1.6))
    if ks > 0:
        st = rec_frame("streak", 0).crop((0, 0, 780, 680))
        sx, sy = (1600, 330) if HORIZ else (760, 600)
        put(img, C.photo_card(st, 340 if HORIZ else 330), sx, sy - (1 - ks) * 60, 1.0, ks, rot=-3)
    return img


def s_cta(img, lt, c):
    lid = "05"
    t_no, t_start, t_pi = pt(c, lid, "កុំចាំ"), pt(c, lid, "ចាប់ផ្តើមពីរឿងតូចបំផុត"), pt(c, lid, "ផ្លែនអ៊ីត")
    lid_k = 1 - ease_io(seg(lt, 0.3, 1.2))                     # he closes the laptop calmly
    stand = ease_slow(seg(lt, 1.0, 2.0))
    k_card = ease_io(seg(lt, t_pi - 0.4, t_pi + 0.5))
    if HORIZ:
        actor(img, lt, 1.0, dy=-60 * stand, eyes="open", brows="up", mouth="smile", arms="fist" if lt > t_start else "down")
        set_desk(img, lt, lid_k, lid_k, 1.0, x=K_POS[0])
        cx = TX
    else:
        kk = 1 - k_card
        if kk > 0.02:
            actor(img, lt, kk, dy=-60 * stand, eyes="open", brows="up", mouth="smile", arms="fist" if lt > t_start else "down")
            set_desk(img, lt, lid_k, lid_k, kk)
        cx = 540
    say(img, lt, t_no, kh("កុំចាំកម្លាំងចិត្ត", 54 if HORIZ else 54, CHAMPAGNE), cx, Y_T if HORIZ else 330, out_t=t_pi - 0.4)
    # end card
    if k_card > 0:
        ly = 420 if HORIZ else 720
        put(img, glow_logo(200 if HORIZ else 240), cx, ly, 0.7 + 0.3 * k_card, k_card)
        blur_in(img, title("PlanIt", 110, WARM_WHITE, "SemiBold", 0.02, 1.0, BLUE_GLOW), cx, ly + (190 if HORIZ else 230), k_card, 20, 18)
        say(img, lt, t_pi + 0.2, kh("ចាប់ផ្តើមពីជំហានតូចបំផុតថ្ងៃនេះ!", 48 if HORIZ else 48), cx, ly + (330 if HORIZ else 400))
        say(img, lt, t_pi + 0.5, pill(URL, 44 if HORIZ else 46, BLUE, em="👉"), cx, ly + (440 if HORIZ else 530))
    return img


SCENES = {"hook": s_hook, "problem": s_problem, "kaizen": s_kaizen, "planit": s_planit, "result": s_result, "cta": s_cta}
