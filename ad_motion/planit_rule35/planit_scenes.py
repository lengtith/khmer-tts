"""PlanIt "Rule of 3-5 tasks" promo (Kasan's 2nd story): motion style 3 `cinematic` in PlanIt blue, cartoon Kasan
(planit_kaizen/kasan.py), REAL PlanIt screens from the app's Storybook (rec_rule35.py). Voice: jukeleang_ref template.
The three leaders are our own drawn silhouettes (no photos: copyright + no implied endorsement). PlanIt has no board
columns: tasks leave "Due Today" by getting tomorrow's date ("Upcoming Tasks"); ticked ones go to "Task History".
Helpers are copied from planit_kaizen/planit_scenes.py; scenes only, render_planit.py renders.
"""
import functools, json, math, os, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(D), str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "cinematic"), str(ROOT / "planit_kaizen")]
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
    "00": ["ធ្លាប់អត់", "ការងារម្ភៃមុខ", "ដល់ល្ងាច", "សំខាន់មួយផង"],
    "01": ["កាសាន", "មួយណាមុន", "អស់ថាមពល", "ហត់នឿយ"],
    "02": ["ស្ទីវ ចប់ស៍", "ម៉ាក ហ្សាក់ឃើប៊ើក", "បារ៉ាក់ អូបាម៉ា", "ដដែលៗ", "រឿងតូចតាច", "សំខាន់បំផុត"],
    "03": ["ផ្លែនអ៊ីត", "ថ្ងៃក្រោយ", "បីទៅប្រាំ", "អស់ជម្រើស", "ម្តងមួយៗ", "ចប់អស់"],
    "04": ["ល្ងាចនោះ", "ញញឹម", "ថាមពល", "គ្រួសារ"],
    "05": ["ឈប់ធ្វើ", "បីទៅប្រាំ", "ផ្លែនអ៊ីត"],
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


# ---------------------------------------------------------------- props for this story
YELLOW = (255, 200, 70)


@functools.lru_cache(maxsize=32)
def battery(level, w):
    """'Brain battery': 🧠 + a battery whose fill drains (green -> yellow -> red). level 0..1 (quantised by caller)."""
    h = int(w * 0.42); S = 2
    im = Image.new("RGBA", ((w + 20) * S, (h + 8) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * S, 4 * S, (w - 6) * S, (h + 4) * S), 16 * S, outline=(235, 242, 255, 255), width=6 * S)
    d.rounded_rectangle(((w - 4) * S, int(h * 0.35) * S, (w + 12) * S, int(h * 0.75) * S), 5 * S, fill=(235, 242, 255, 255))
    col = GREEN if level > 0.5 else YELLOW if level > 0.22 else RED
    fw = int((w - 30) * max(0.04, level))
    d.rounded_rectangle((16 * S, 16 * S, (16 + fw) * S, (h - 8) * S), 9 * S, fill=col + (255,))
    im = im.resize((w + 20, h + 8), Image.LANCZOS)
    e = emoji("🧠", int(h * 0.95))
    out = Image.new("RGBA", (e.width + 14 + im.width, max(e.height, im.height)), (0, 0, 0, 0))
    out.alpha_composite(e, (0, (out.height - e.height) // 2)); out.alpha_composite(im, (e.width + 14, (out.height - im.height) // 2))
    return out


@functools.lru_cache(maxsize=16)
def outfit(kind, w):
    """Our own drawn silhouette of a signature outfit (no photo, no face): 'turtleneck' | 'tshirt' | 'suit'."""
    h = int(w * 1.32); S = 3; W_, H_ = w * S, h * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, H_ - 1), 30 * S, fill=(10, 22, 46, 240), outline=(90, 150, 230, 255), width=3 * S)
    cx = W_ / 2; hr = W_ * 0.15; hy = H_ * 0.27
    skin = (78, 92, 120)                                         # neutral silhouette tone, no face
    body = {"turtleneck": (16, 16, 20), "tshirt": (128, 134, 146), "suit": (26, 42, 84)}[kind]
    sh_y = H_ * 0.52; bot = H_ * 0.80; sw = W_ * 0.36
    d.rounded_rectangle((cx - sw, sh_y, cx + sw, bot + 40 * S), 60 * S, fill=body)        # shoulders + torso
    if kind == "tshirt":                                          # short sleeves + crew neck
        d.polygon([(cx - sw, sh_y + 30 * S), (cx - sw - 26 * S, sh_y + 110 * S), (cx - sw + 20 * S, sh_y + 130 * S)], fill=body)
        d.polygon([(cx + sw, sh_y + 30 * S), (cx + sw + 26 * S, sh_y + 110 * S), (cx + sw - 20 * S, sh_y + 130 * S)], fill=body)
    d.rectangle((cx - hr * 0.42, hy + hr * 0.6, cx + hr * 0.42, sh_y + 10 * S), fill=skin)    # neck
    if kind == "turtleneck":                                      # tall rolled collar
        d.rounded_rectangle((cx - hr * 0.62, hy + hr * 0.95, cx + hr * 0.62, sh_y + 26 * S), 14 * S, fill=(28, 28, 34))
    elif kind == "tshirt":
        d.chord((cx - hr * 0.6, sh_y - hr * 0.35, cx + hr * 0.6, sh_y + hr * 0.45), 0, 180, fill=skin)
    else:                                                         # suit: white shirt V + tie + lapels
        d.polygon([(cx - hr * 0.75, sh_y), (cx + hr * 0.75, sh_y), (cx, sh_y + hr * 2.2)], fill=(235, 238, 245))
        d.polygon([(cx - hr * 0.16, sh_y + 8 * S), (cx + hr * 0.16, sh_y + 8 * S), (cx + hr * 0.24, sh_y + hr * 1.9),
                   (cx, sh_y + hr * 2.15), (cx - hr * 0.24, sh_y + hr * 1.9)], fill=(40, 90, 170))
        d.line([(cx - hr * 0.75, sh_y), (cx - hr * 0.1, sh_y + hr * 2.3)], fill=(14, 24, 52), width=6 * S)
        d.line([(cx + hr * 0.75, sh_y), (cx + hr * 0.1, sh_y + hr * 2.3)], fill=(14, 24, 52), width=6 * S)
    d.ellipse((cx - hr, hy - hr, cx + hr, hy + hr * 1.08), fill=skin)                      # head (no face)
    if kind == "turtleneck":                                      # round rimless glasses: the iconic look
        for s in (-1, 1):
            d.ellipse((cx + s * hr * 0.42 - hr * 0.3, hy - hr * 0.05, cx + s * hr * 0.42 + hr * 0.3, hy + hr * 0.5),
                      outline=(200, 210, 225), width=3 * S)
    im = im.resize((w, h), Image.LANCZOS)
    return im


def leader_card(kind, name, w):
    """Outfit silhouette + name strip."""
    o = outfit(kind, w)
    n = kh(name, int(w * 0.11), WARM_WHITE, "SemiBold")
    if n.width > w - 24: n = n.resize((w - 24, int(n.height * (w - 24) / n.width)), Image.LANCZOS)
    out = o.copy(); out.alpha_composite(n, ((w - n.width) // 2, int(o.height * 0.86) - n.height // 2))
    return out


def finger(img, x, y, k=1.0):
    """Soft touch dot (same look as the one in the screen recordings)."""
    if k <= 0: return
    C.glow_spot(img, x, y, 60, (200, 220, 255), 0.35 * k)
    d = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); ImageDraw.Draw(d).ellipse((6, 6, 58, 58), fill=(150, 160, 190, int(150 * k)),
                                                                           outline=(255, 255, 255, int(220 * k)), width=4)
    put(img, d, x, y)


def warm_evening(img, k):
    """Soft low sunset light for the evening (subtle; the palette stays PlanIt blue)."""
    if k <= 0: return img
    return C.glow_spot(img, W * 0.85, H * 0.35, W * 0.55, (255, 170, 110), 0.22 * k)


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    t_20, t_eve, t_one = pt(c, lid, "ការងារម្ភៃមុខ"), pt(c, lid, "ដល់ល្ងាច"), pt(c, lid, "សំខាន់មួយផង")
    k_ph = ease_out(seg(lt, t_20 - 0.35, t_20 + 0.15))           # quick cut to the overloaded list
    # Kasan rubs his temples at the laptop (9:16: he gives way to the phone, 16:9: phone beside him)
    k_k = 1.0 if HORIZ else 1 - ease_io(seg(lt, t_20 - 0.35, t_20 + 0.1))
    if k_k > 0.02:
        actor(img, lt, k_k * ease_slow(seg(lt, 0, 0.7)), dx=6 * math.sin(lt * 5),
              eyes="tired", brows="worried", mouth="frown", arms="head", sweat=lt > 0.8, slump=0.25)
        set_desk(img, lt, 1.0, 0.9, k_k)
    if k_ph > 0:
        x, y = (PH if HORIZ else (540, 990))
        img = C.glow_spot(img, x, y, PW * 1.2, (200, 60, 70), 0.3 * k_ph)     # red alarm glow: too much
        phone_screen(img, rec_at("overload", "scroll", lt, t_20), x, y, PW, k_ph, 0, lt)
        # task counter keeps counting up while the list scrolls
        n = int(min(18, max(1, 18 * seg(lt, t_20, t_eve))))
        bx, by = x + PW * 0.42, y - IH * 0.46
        put(img, pill(f"{n} tasks", 40, (150, 30, 40), outline=(255, 120, 120)), bx, by, 1.0 + 0.08 * math.sin(lt * 20) * (n < 18), k_ph)
    if lt > t_one - 0.2:                                           # evening, the one important task still undone
        put(img, emoji("🤯", 120), (PH[0] - PW * 0.75) if HORIZ else 200, (PH[1] - 150) if HORIZ else 640,
            0.6 + 0.4 * ease_out(seg(lt, t_one - 0.2, t_one + 0.3)), ease_out(seg(lt, t_one - 0.2, t_one + 0.3)))
    hx = 600 if HORIZ else TX                                      # 16:9: over Kasan's side, clear of the phone
    say(img, lt, 0.3, kh("ដាក់ការងារ ២០ មុខ", 66 if HORIZ else 64, glow=0.6), hx, Y_T)
    say(img, lt, t_eve - 0.2, kh("តែធ្វើមិនបានសម្រេច?", 66 if HORIZ else 64, (255, 200, 200), glow=0.8, gcol=RED), hx, Y_T2)
    return img


def s_problem(img, lt, c):
    lid = "01"
    t_k, t_which, t_empty, t_tired = (pt(c, lid, p) for p in ("កាសាន", "មួយណាមុន", "អស់ថាមពល", "ហត់នឿយ"))
    look = math.sin(lt * 2.6)                                       # eyes go back and forth: can't decide
    if lt < t_empty: pose = dict(eyes="open", brows="worried", mouth="flat", arms="phone", look=look)
    else: pose = dict(eyes="tired", brows="sad", mouth="frown", arms="down", slump=0.6, sweat=True)
    actor(img, lt, 1.0, **pose)
    set_desk(img, lt, 1.0, 0.6)
    lvl = 1 - seg(lt, t_k, t_empty + 0.3)                           # brain battery drains to empty
    bxy = (K_POS[0] - K_SIZE * 0.55, head_top() + 40) if HORIZ else (K_POS[0], head_top() - 70)
    put(img, battery(round(lvl * 20) / 20, 150 if HORIZ else 170), bxy[0], bxy[1], 1.0, ease_out(seg(lt, t_k - 0.3, t_k + 0.2)))
    if HORIZ:                                                        # REAL PlanIt: finger hovers, never taps
        k_ph = ease_slow(seg(lt, 0.0, 0.8))
        img = C.glow_spot(img, PH[0], PH[1], PW * 1.2, (20, 90, 200), 0.45 * k_ph)
        phone_screen(img, rec_at("hover", "hover", lt, t_which - 0.6), PH[0], PH[1], PW, k_ph, 5 * (1 - k_ph), lt)
    else:                                                            # 9:16: glass task cards, finger drifts between them
        opts = [("Fix login bug", RED), ("Reply to 32 emails", (255, 150, 80)), ("Plan next sprint", (90, 170, 255)),
                ("Prepare slides", (255, 210, 90))]
        pos = [(270, 560), (810, 560), (270, 700), (810, 700)]
        for i, ((txt, col), (x, y)) in enumerate(zip(opts, pos)):
            k = ease_out(seg(lt, t_k + i * 0.15, t_k + i * 0.15 + 0.5)) * (1 - ease_io(seg(lt, t_empty, t_empty + 0.6)))
            if k > 0: put(img, card(txt, 420, 96, col, size=34), x, y + 4 * math.sin(lt * 3 + i), 0.9, k * 0.95)
        if t_which - 0.6 < lt < t_empty:
            u = (lt - (t_which - 0.6)) * 0.9; i = int(u) % 4; j = (i + 1) % 4; f = ease_io(u % 1)
            fx = pos[i][0] + (pos[j][0] - pos[i][0]) * f + 60; fy = pos[i][1] + (pos[j][1] - pos[i][1]) * f + 20
            finger(img, fx, fy)
    # Decision Fatigue badge
    k_b = ease_io(seg(lt, t_tired - 0.4, t_tired + 0.4))
    if k_b > 0:
        bx, by = (600, Y_T) if HORIZ else (540, 330)
        blur_in(img, title("Decision Fatigue", 84 if HORIZ else 80, (255, 215, 215), "SemiBold", 0.04, 1.0, RED), bx, by, k_b, 22, 18)
        say(img, lt, t_tired + 0.2, kh("ខួរក្បាលហត់ ព្រោះជម្រើសច្រើនពេក", 46 if HORIZ else 44, CHAMPAGNE), bx, by + (100 if HORIZ else 96))
    return img


LEADERS = [("turtleneck", "Steve Jobs", "ស្ទីវ ចប់ស៍"), ("tshirt", "Mark Zuckerberg", "ម៉ាក ហ្សាក់ឃើប៊ើក"),
           ("suit", "Barack Obama", "បារ៉ាក់ អូបាម៉ា")]


def s_leaders(img, lt, c):
    lid = "02"
    T = {p: pt(c, lid, p) for p in CUES[lid]}
    aha = T["សំខាន់បំផុត"]
    cw = 250 if HORIZ else 290
    xs = [TX - 290, TX, TX + 290] if HORIZ else [190, 540, 890]
    cy = 600 if HORIZ else 700
    n_copies = int(6 * seg(lt, T["ដដែលៗ"] - 0.2, T["ដដែលៗ"] + 1.2))     # same outfit, every day of the week
    for i, (kind, name, cue) in enumerate(LEADERS):
        k = ease_out(seg(lt, T[cue] - 0.35, T[cue] + 0.25))
        if k <= 0: continue
        for j in range(n_copies, 0, -1):                              # identical copies stacked behind
            put(img, outfit(kind, cw), xs[i] + j * 9, cy - j * 11, 1.0, 0.16 + 0.04 * (6 - j))
        put(img, leader_card(kind, name, cw), xs[i], cy + (1 - k) * 60, 0.85 + 0.15 * k, k)
    if n_copies:
        say(img, lt, T["ដដែលៗ"] + 0.3, pill("Mon – Sun = same", 34 if HORIZ else 34, (8, 50, 110)), TX if HORIZ else 540,
            cy + (cw * 1.32) / 2 + 50)
    # Kasan: listening -> 'aha'
    if HORIZ:
        actor(img, lt, ease_slow(seg(lt, 0, 0.7)), dx=-120, size=500,
              eyes="open", brows="up" if lt > aha - 0.3 else "neutral", mouth="grin" if lt > aha else "flat",
              arms="fist" if lt > aha + 0.4 else "down")
    else:
        k_up = ease_out(seg(lt, aha - 0.6, aha))
        actor(img, lt, ease_slow(seg(lt, 0, 0.7)), dy=330 - 80 * k_up, size=int(K_SIZE * 0.9), eyes="open", brows="up", mouth="grin" if lt > aha else "flat",
              arms="fist" if lt > aha + 0.4 else "down")
    if lt > aha - 0.3:                                                # light-bulb moment
        hx, hy = (K_POS[0] - 120, head_top(500) - 40) if HORIZ else (K_POS[0] - 230, head_top() + 260)
        kb = ease_out(seg(lt, aha - 0.3, aha + 0.2))
        img = C.glow_spot(img, hx, hy, 120, (255, 230, 150), 0.5 * kb)
        put(img, emoji("💡", 110), hx, hy, 0.6 + 0.4 * kb, kb)
    say(img, lt, T["រឿងតូចតាច"] - 0.2, kh("កាត់បន្ថយជម្រើស", 62 if HORIZ else 60, glow=0.6), TX if HORIZ else 540, Y_T - 20 if HORIZ else 300)
    say(img, lt, T["រឿងតូចតាច"] + 0.4, kh("= បង្កើនថាមពលខួរក្បាល", 58 if HORIZ else 56, CHAMPAGNE, glow=0.6),
        TX if HORIZ else 540, (Y_T + 70) if HORIZ else 390)
    return img


def s_planit(img, lt, c):
    lid = "03"
    T = {p: pt(c, lid, p) for p in CUES[lid]}
    k_logo = ease_out(seg(lt, T["ផ្លែនអ៊ីត"] - 0.3, T["ផ្លែនអ៊ីត"] + 0.3)) * (1 - ease_io(seg(lt, T["ថ្ងៃក្រោយ"] - 0.9, T["ថ្ងៃក្រោយ"] - 0.4)))
    k_ph = ease_slow(seg(lt, 0.0, 0.9))
    ev = _events("focus")["events"]
    t_tick0 = T["អស់ជម្រើស"]                                         # the ticks start when the clutter is gone
    if lt < t_tick0 - 0.4:                                            # moves to tomorrow, then holds on "4 left"
        lt_rec = min(lt - (T["ថ្ងៃក្រោយ"] - 0.2) + ev.get("move_0", 0), ev.get("tick_0", 6.8) - 0.6)
        scr = rec_frame("focus", int(lt_rec * FPS))
    else:
        scr = rec_at("focus", "tick_0", lt, t_tick0)
    if HORIZ:
        actor(img, lt, ease_slow(seg(lt, 0, 0.8)), dx=-80, dy=60, size=480, eyes="open", brows="up", mouth="smile", arms="phone", look=0.8)
    if k_ph > 0:
        img = C.glow_spot(img, PH[0], PH[1], PW * 1.2, (20, 90, 200), 0.45 * k_ph)
        phone_screen(img, scr, PH[0], PH[1], PW, k_ph, 5 * (1 - k_ph), lt)
    if k_logo > 0: put(img, glow_logo(220 if HORIZ else 260), PH[0], PH[1] - 40, 0.6 + 0.4 * k_logo, k_logo)
    say(img, lt, T["ផ្លែនអ៊ីត"], kh("ច្បាប់ការងារ ៣ ទៅ ៥ មុខ លើ PlanIt", 52 if HORIZ else 50, glow=0.6), 540 if HORIZ else 540,
        Y_T - 10 if HORIZ else 300)
    # "today: 4" chip when the list is down to the few that matter
    say(img, lt, T["បីទៅប្រាំ"], pill("ថ្ងៃនេះ ៤ ការងារ", 36, BLUE, em="🎯"), (PH[0] - PW * 0.62) if HORIZ else 540, (PH[1] - IH * 0.3) if HORIZ else 385, dur=0.5)
    # the three done, one by one, synced to the real ticks
    items = ["បញ្ចប់មុខងារទូទាត់ប្រាក់", "កែសម្រួលផែនការបង្រៀន", "ហាត់ប្រាណ ៣០ នាទី"]
    for i, txt in enumerate(items):
        t_i = t_tick0 + ev.get(f"tick_{i}", 6.8 + 1.95 * i) - ev.get("tick_0", 6.8)
        if HORIZ: x, y = 860, 500 + i * 96
        else: x, y = (300, 1480) if i == 0 else (790, 1480) if i == 1 else (540, 1565)
        say(img, lt, t_i, pill(txt, 36 if HORIZ else 30, (10, 30, 62), em="✅", outline=(120, 200, 150)), x, y, dur=0.45)
    return img


def s_result(img, lt, c):
    lid = "04"
    t_eve, t_smile, t_en, t_fam = (pt(c, lid, p) for p in ("ល្ងាចនោះ", "ញញឹម", "ថាមពល", "គ្រួសារ"))
    img = warm_evening(img, ease_io(seg(lt, 0, 1.5)))
    lid_k = 1 - ease_io(seg(lt, t_smile - 0.4, t_smile + 0.5))
    actor(img, lt, 1.0, eyes="happy" if lt > t_smile else "open", brows="up", mouth="grin" if lt > t_smile else "smile",
          arms="fist" if lt > t_fam else "down", breath=0.5 + 0.5 * math.sin(lt * 1.4))
    set_desk(img, lt, lid_k, lid_k)
    k_bat = ease_out(seg(lt, t_en - 0.3, t_en + 0.3))
    if k_bat > 0:
        bxy = (K_POS[0], head_top() - 70) if HORIZ else (K_POS[0] - K_SIZE * 0.42, head_top() + 40)
        put(img, battery(1.0, 150), bxy[0], bxy[1], 0.7 + 0.3 * k_bat, k_bat)
    if lt > t_fam - 0.2:
        kf = ease_out(seg(lt, t_fam - 0.2, t_fam + 0.3))
        put(img, emoji("💙", 90), K_POS[0] + K_SIZE * 0.42, head_top() - 20 - 30 * kf, 0.6 + 0.4 * kf, kf)
    # REAL PlanIt Task History: today's 3 done
    kh_ = ease_out(seg(lt, 0.4, 1.1))
    if kh_ > 0:
        last = rec_frame("focus", nframes("focus") - 1).crop((0, 1100, 780, 1696))
        x, y = (TX, 620) if HORIZ else (540, 630)
        put(img, C.photo_card(last, 420 if HORIZ else 520), x, y - (1 - kh_) * 60, 1.0, kh_, rot=-2)
    say(img, lt, 0.3, kh("ការងារតិច តែសម្រេចបានច្រើន", 64 if HORIZ else 60, glow=0.8), TX, Y_T if HORIZ else 320)
    return img


def s_cta(img, lt, c):
    lid = "05"
    t_stop, t_35, t_pi = pt(c, lid, "ឈប់ធ្វើ"), pt(c, lid, "បីទៅប្រាំ"), pt(c, lid, "ផ្លែនអ៊ីត")
    k_card = ease_io(seg(lt, t_pi - 0.4, t_pi + 0.5))
    if HORIZ:
        actor(img, lt, 1.0, eyes="open", brows="up", mouth="smile", arms="fist" if lt > t_35 else "down")
        set_desk(img, lt, 0.0, 0.0, 1.0)
        cx = TX
    else:
        kk = 1 - k_card
        if kk > 0.02:
            actor(img, lt, kk, eyes="open", brows="up", mouth="smile", arms="fist" if lt > t_35 else "down")
            set_desk(img, lt, 0.0, 0.0, kk)
        cx = 540
    say(img, lt, t_stop, kh("ឈប់ធ្វើច្រើន តែមិនចប់", 56 if HORIZ else 54, CHAMPAGNE), cx, Y_T if HORIZ else 330, out_t=t_pi - 0.4)
    if k_card > 0:
        ly = 420 if HORIZ else 720
        put(img, glow_logo(200 if HORIZ else 240), cx, ly, 0.7 + 0.3 * k_card, k_card)
        blur_in(img, title("PlanIt", 110, WARM_WHITE, "SemiBold", 0.02, 1.0, BLUE_GLOW), cx, ly + (190 if HORIZ else 230), k_card, 20, 18)
        say(img, lt, t_pi + 0.2, kh("ជ្រើសតែ ៣–៥ ធ្វើឲ្យចប់", 52 if HORIZ else 52), cx, ly + (330 if HORIZ else 400))
        say(img, lt, t_pi + 0.5, pill(URL, 44 if HORIZ else 46, BLUE, em="👉"), cx, ly + (440 if HORIZ else 530))
    return img


SCENES = {"hook": s_hook, "problem": s_problem, "leaders": s_leaders, "planit": s_planit, "result": s_result, "cta": s_cta}
