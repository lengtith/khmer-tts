"""PlanIt "The Bridge of Discipline" (ស្ពាននៃវិន័យ), 9:16 only. Motion style 3 `cinematic` on the user's own photos
(temp/planit_dispin, copied to assets/photos), REAL PlanIt screens from the app's Storybook (rec_dispin.py), voice Maly.
Brief = brief.json (user-validated): dark/muted -> golden colour progression, Khmer + English subtitles, keyword
highlights, on-screen text per scene, end card with logo, letplanit.com and store badges.
No fade from black at the start (user 2026-12-16). Scenes only; render_dispin.py renders.
"""
import functools, json, math, os, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
os.environ.pop("HORIZONTAL", None)                          # 9:16 only
sys.path[:0] = [str(D), str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "cinematic")]
import render_lib as R  # noqa: E402  (timeline, phrase timing, chunked render, sfx, store badges)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_out, ease_slow, title  # noqa: E402

LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
W, H, FPS = R.W, R.H, R.FPS
assert (W, H) == (1080, 1920), (W, H)
REC = D / "assets" / "rec"
PHOTOS = D / "assets" / "photos"
LOGO = D / "assets" / "plan-it-logo.jpg"
URL = "letplanit.com"

BLUE = (7, 98, 184); BLUE_GLOW = (80, 160, 255); ICE = (200, 226, 255)
GOLD = (255, 200, 110); WARM_WHITE = (255, 246, 236); SOFT = (225, 225, 230)
KEYWORDS = ["គោលដៅ", "វិន័យ", "ផែនការ", "វឌ្ឍនភាព", "សមិទ្ធផល"]        # brief: highlight_keywords

# Facebook Reels safe area: text between y 300 and 1600
Y_T = 330; CAP_BOTTOM = 1590

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["ធ្លាប់សួរ", "ហេតុអ្វី", "សម្រេចបាន"],
    "01": ["វិន័យ", "សមិទ្ធផល", "ក្តីស្រមៃ"],
    "02": ["រឿងតូចៗ", "រៀបចំផែនការ", "ផ្តោតលើ", "អនុវត្ត", "ជាប់លាប់"],
    "03": ["បន្តិចម្តង", "បានបំពេញ", "វឌ្ឍនភាព។", "ហើយវឌ្ឍនភាពនោះ", "ខិតជិតគោលដៅ"],
    "04": ["ភាពជោគជ័យ", "ប៉ុន្តែ", "ជារៀងរាល់ថ្ងៃ"],
}


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


# photos + camera ------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=8)
def photo(name):
    return Image.open(PHOTOS / f"{name}.png").convert("RGB")


def shot(src, zoom, cx, cy):
    """9:16 camera on a source photo: zoom 1 = whole photo; (cx, cy) = centre in source px (clamped)."""
    sw, sh = src.size
    w = sw / zoom; h = w * H / W
    if h > sh: h = sh; w = h * W / H
    x0 = min(max(cx - w / 2, 0), sw - w); y0 = min(max(cy - h / 2, 0), sh - h)
    return src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def grade(img, dark=0.0, warm=0.0, sat=1.0):
    """dark: 0..1 crush (low-key), warm: 0..1 golden tint, sat: saturation."""
    img = img.convert("RGB")
    if sat != 1.0: img = ImageEnhance.Color(img).enhance(sat)
    a = np.asarray(img, np.float32)
    if dark: a = a * (1 - 0.35 * dark) - 6 * dark
    if warm: a = a * (1 + np.array([0.08, 0.02, -0.08]) * warm)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shade(img, y0, y1, alpha, top=True, col=(0, 0, 0)):
    """Soft dark gradient band for text contrast (top: dark at y0 fading to y1)."""
    h = max(1, y1 - y0)
    g = np.linspace(1, 0, h) if top else np.linspace(0, 1, h)
    a = (g ** 1.4 * alpha).astype(np.uint8)
    band = Image.new("RGBA", (W, h), col + (0,)); band.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1)))
    base = img.convert("RGBA"); base.alpha_composite(band, (0, y0)); return base


# real PlanIt screens ------------------------------------------------------------------------------------------------
def _events(name):
    p = REC / f"{name}.json"
    return json.loads(p.read_text())["events"] if p.exists() else {}


@functools.lru_cache(maxsize=None)
def nframes(name): return len(list((REC / name).glob("*.png")))


@functools.lru_cache(maxsize=16)
def rec_frame(name, i):
    n = nframes(name)
    if n == 0: return Image.new("RGB", (780, 1696), (240, 240, 245))
    return Image.open(REC / name / f"{int(max(0, min(n - 1, i))) + 1:04d}.png").convert("RGB")


def rec_at(name, t):
    """Frame at recording time t (s)."""
    return rec_frame(name, int(t * FPS))


@functools.lru_cache(maxsize=1)
def _phone_geom():
    quad = json.loads((D / "assets" / "phone_screen.json").read_text())
    q = np.array(quad, float); c = q.mean(0); q = c + (q - c) * 1.06          # rounded corners: overfill, mask clips
    mask = Image.open(D / "assets" / "phone_mask.png").convert("L")
    return q.tolist(), mask


def phone_photo(scr):
    """assets/photos/phone.png with the real PlanIt screen warped into its screen (fingers stay on top)."""
    src = photo("phone"); quad, mask = _phone_geom()
    s = scr.copy(); top = Image.new("RGB", (s.width, s.height + 90), (255, 255, 255)); top.paste(s, (0, 90))  # notch room
    sw, sh = top.size
    warped = top.transform(src.size, Image.PERSPECTIVE, C._coeffs(quad, [(0, 0), (sw, 0), (sw, sh), (0, sh)]), Image.BICUBIC)
    out = src.copy(); out.paste(warped, (0, 0), mask); return out


def glossy_phone(img, scr, x, y, w, k_in=1.0, lt=0.0):
    spr = C.phone(scr, w, (lt * 0.18) % 1.6)
    full = C.with_reflection(spr, 8, 0.2, 0.16)
    put(img, full, x, y + (full.height - spr.height) / 2 + (1 - k_in) * 120, 1.0, k_in)


# text -----------------------------------------------------------------------------------------------------------------
def _trim(spr):
    b = spr.getchannel("A").getbbox()
    return spr.crop(b) if b else spr


@functools.lru_cache(maxsize=128)
def kh(txt, size, fill=WARM_WHITE, weight="SemiBold", glow=0.9, gcol=(0, 0, 0)):
    """Khmer/English title with a dark soft shadow glow for contrast on photos. Tracking 0 (Khmer shaping)."""
    return _trim(title(txt, size, fill, weight, 0.0, glow, gcol))


def runs(txt, size, base=WARM_WHITE, hi=GOLD, weight="SemiBold"):
    """One caption line with the brief's keywords in gold: word runs laid out side by side."""
    parts, i = [], 0
    while i < len(txt):
        k = min(((txt.find(w, i), w) for w in KEYWORDS if txt.find(w, i) >= 0), default=None)
        if k is None: parts.append((txt[i:], base)); break
        if k[0] > i: parts.append((txt[i:k[0]], base))
        parts.append((k[1], hi)); i = k[0] + len(k[1])
    sprs = [(title(p, size, col, weight, 0.0, 1.0, (0, 0, 0)), p) for p, col in parts if p]
    pad = int(size * 0.6)
    wsum = sum(s.width - 2 * pad for s, _ in sprs) + 2 * pad
    out = Image.new("RGBA", (wsum, sprs[0][0].height), (0, 0, 0, 0)); x = 0
    for s, _ in sprs:
        out.alpha_composite(s, (x, 0)); x += s.width - 2 * pad
    return out


def wrap(txt, size, maxw, weight="SemiBold"):
    """Split at spaces into lines narrower than maxw (Khmer has spaces between phrases)."""
    f = C.font(size, weight); words = txt.split(" "); lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if cur and f.getlength(t) > maxw: lines.append(cur); cur = w_
        else: cur = t
    if cur: lines.append(cur)
    return lines


def sentences(vo):
    out, cur = [], ""
    for ch in vo:
        cur += ch
        if ch in "។?!": out.append(cur.strip()); cur = ""
    if cur.strip(): out.append(cur.strip())
    return out


@functools.lru_cache(maxsize=64)
def caption_sprite(kh_txt, en_txt):
    """Khmer subtitle (keywords gold) + small English line under it (brief: Khmer primary, English secondary)."""
    kl = [runs(l, 46) for l in wrap(kh_txt, 46, 940)]
    el = [kh(l, 30, SOFT, "Regular", 1.0) for l in (wrap(en_txt, 30, 900, "Regular") if en_txt else [])]
    gap = 6; hk = 64; he = 40
    hgt = len(kl) * hk + (12 + len(el) * he if el else 0)
    out = Image.new("RGBA", (1060, hgt + 40), (0, 0, 0, 0)); y = 20
    for s in kl:
        s = _trim(s); out.alpha_composite(s, ((1060 - s.width) // 2, y + (hk - s.height) // 2)); y += hk
    y += 12
    for s in el:
        out.alpha_composite(s, ((1060 - s.width) // 2, y + (he - s.height) // 2)); y += he
    return out


def captions(img, lt, c, line):
    v = lt - c["vs"]
    if not (-0.05 < v < c["vo"] + 0.3): return img
    ss = sentences(line["vo"]); lens = np.array([len(s.replace(" ", "")) for s in ss], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * c["vo"]])
    j = int(np.clip(np.searchsorted(bounds, max(0, v), side="right") - 1, 0, len(ss) - 1))
    en = line.get("en", "")
    spr = caption_sprite(ss[j], en)
    img = shade(img, CAP_BOTTOM - spr.height - 60, H, 150, top=False)
    k = ease_out(seg(v - bounds[j], 0, 0.25))
    put(img, spr, W / 2, CAP_BOTTOM - spr.height / 2, 0.97 + 0.03 * k, k)
    return img


def heading(img, lt, t0, lines, y=Y_T, size=60, en=None, col=WARM_WHITE):
    """Blur-in on-screen title (Khmer lines + optional English) under a soft top shade."""
    k = ease_slow(seg(lt, t0, t0 + 0.9))
    if k <= 0: return img
    hgt = len(lines) * int(size * 1.45) + (60 if en else 0)
    img = shade(img, 0, y + hgt + 140, int(165 * k), top=True)
    for i, l in enumerate(lines):
        spr = runs(l, size, col)
        blur_in(img, _trim(spr), W / 2, y + i * size * 1.45, ease_slow(seg(lt, t0 + 0.12 * i, t0 + 0.9 + 0.12 * i)))
    if en:
        blur_in(img, kh(en, 32, ICE, "Regular", 1.0), W / 2, y + len(lines) * size * 1.45 + 6,
                ease_slow(seg(lt, t0 + 0.35, t0 + 1.2)))
    return img


def check_ring(img, cx, cy, r, k, col=(60, 200, 120)):
    """Animated check mark in a circle (k: 0..1)."""
    if k <= 0: return
    lay = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((r, r, 3 * r, 3 * r), fill=col + (int(255 * min(1, k * 2)),))
    pts = [(1.55 * r, 2.05 * r), (1.9 * r, 2.4 * r), (2.5 * r, 1.65 * r)]
    kk = max(0, k * 2 - 1)
    if kk > 0:
        a = pts[0]; b = pts[1] if kk < 0.4 else pts[1]
        seg1 = min(1, kk / 0.4); p1 = (a[0] + (pts[1][0] - a[0]) * seg1, a[1] + (pts[1][1] - a[1]) * seg1)
        d.line([a, p1], fill=(255, 255, 255, 255), width=max(3, r // 4))
        if kk > 0.4:
            s2 = (kk - 0.4) / 0.6; p2 = (pts[1][0] + (pts[2][0] - pts[1][0]) * s2, pts[1][1] + (pts[2][1] - pts[1][1]) * s2)
            d.line([pts[1], p2], fill=(255, 255, 255, 255), width=max(3, r // 4))
    put(img, lay, cx, cy, 0.8 + 0.2 * ease_out(min(1, k * 2)))


def chip(kh_txt, en_txt, w=640, left=120):
    """Glass pill: Khmer label + small English tag (brief's PLAN / FOCUS / REPEAT). w=None: fit the text."""
    h = 104; a = kh(kh_txt, 44, WARM_WHITE, "SemiBold", 0.0); b = kh(en_txt, 26, GOLD, "Bold", 0.0)
    if w is None: w = left + a.width + 50 + b.width + 44
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(12, 22, 40, 170), outline=(255, 220, 160, 200), width=2)
    im.alpha_composite(a, (left, (h - a.height) // 2 - 2))
    im.alpha_composite(b, (w - b.width - 40, (h - b.height) // 2))
    return im


# scenes -------------------------------------------------------------------------------------------------------------
def s_hook(img, lt, c):
    """Dark room: notebook close-up push-in, then the character (medium close-up, subtle forward move)."""
    d = c["dur"]; tx = pt(c, "00", "ហេតុអ្វី") - 0.2
    src = photo("hook")
    a = shot(src, 1.55 + 0.12 * ease_io(lt / tx), 600, 1290)
    if lt < tx + 0.7:
        out = a
        if lt > tx:
            b = shot(src, 1.05 + 0.08 * ease_io(seg(lt, tx, d)), 470, 760)
            out = C.dissolve(a, b, ease_io(seg(lt, tx, tx + 0.7)), 10, 0.0)
    else:
        out = shot(src, 1.05 + 0.08 * ease_io(seg(lt, tx, d)), 470, 760)
    out = grade(out, dark=0.35, sat=0.8)
    out = heading(out, lt, pt(c, "00", "ហេតុអ្វី") + 0.3, ["ហេតុអ្វីយើងមិនទាន់", "សម្រេចគោលដៅ?"], en="What is holding us back?")
    return out


def s_bridge(img, lt, c):
    """The bridge: wide pullback, then the first step toward the golden light."""
    d = c["dur"]; tx = pt(c, "01", "ក្តីស្រមៃ") - 0.3
    a = lambda: grade(shot(photo("bridge_start"), 1.28 - 0.2 * ease_io(seg(lt, 0, tx + 0.7)), 470, 860), dark=0.1, warm=0.2)
    b = lambda: grade(shot(photo("bridge_walk"), 1.02 + 0.12 * ease_io(seg(lt, tx, d)), 480, 1040), warm=0.35)
    if lt < tx: out = a()
    elif lt < tx + 0.8:
        k = ease_io(seg(lt, tx, tx + 0.8)); out = C.dissolve(a(), b(), k, 10, 0.0)
        out = Image.blend(out, Image.new("RGB", out.size, (255, 220, 170)), 0.3 * (1 - abs(k - 0.5) * 2) ** 2)
    else: out = b()
    out = C.glow_spot(out, 760 if lt < tx else 700, 700 if lt < tx else 1050, 340, (255, 170, 80), 0.35)
    out = heading(out, lt, pt(c, "01", "វិន័យ") - 0.1, ["វិន័យ គឺជាស្ពានតភ្ជាប់", "រវាងគោលដៅ និងសមិទ្ធផល"], size=64,
                  en="Discipline is the bridge between goals and accomplishment.")
    return out


HABITS = [("រៀបចំផែនការ", "PLAN", "រៀបចំផែនការ"), ("ផ្តោតអារម្មណ៍", "FOCUS", "ផ្តោតលើ"), ("អនុវត្តជាប្រចាំ", "REPEAT", "អនុវត្ត")]


def s_habits(img, lt, c):
    """Bright morning desk: plan, focus, repeat (chips tick off one by one)."""
    d = c["dur"]
    out = grade(shot(photo("writing"), 1.04 + 0.12 * ease_io(lt / d), 470, 1000), warm=0.3)
    out = shade(out, 0, 900, 120)
    out = C.light_leak(out, lt + 3, 9.0, (255, 180, 100), 0.2)
    for i, (k_, e_, ph) in enumerate(HABITS):
        t0 = pt(c, "02", ph) - 0.15
        k = ease_slow(seg(lt, t0, t0 + 0.7))
        if k <= 0: continue
        y = 360 + i * 140
        blur_in(out, chip(k_, e_), W / 2, y, k, rise=24)
        check_ring(out, W / 2 - 320 + 62, y, 30, seg(lt, t0 + 0.6, t0 + 1.2))
    return out


def s_planit(img, lt, c):
    """PlanIt in the routine: today's tasks on the phone (photo), then Pomodoro focus and the weekly review."""
    d = c["dur"]; vo0 = c["vs"]
    t1 = pt(c, "03", "វឌ្ឍនភាព។") - 0.2          # -> Pomodoro
    t2 = pt(c, "03", "ខិតជិតគោលដៅ") - 0.9          # -> review
    if lt < t1 + 0.6:
        ev = _events("tasks"); rt = ev.get("list", 2.6) - 1.2 + (lt - vo0) * 1.15
        a = grade(shot(phone_photo(rec_at("tasks", max(0, rt))), 1.12 + 0.3 * ease_io(lt / t1), 560, 760), warm=0.2)
        a = a.convert("RGBA"); kl = ease_slow(seg(lt, 0.9, 1.6))
        if kl > 0: put(a, chip("ការងារសំខាន់ប្រចាំថ្ងៃ", "PLAN", None, 50), W / 2, 520, 0.8, kl)
        out = a
        if lt > t1:
            out = C.dissolve(a, _planit_b(lt, c, t1, t2), ease_io(seg(lt, t1, t1 + 0.6)), 12, 0.0)
    else:
        out = _planit_b(lt, c, t1, t2)
    out = heading(out, lt, 0.2, ["រីកចម្រើនបន្តិចម្តងៗ", "ជារៀងរាល់ថ្ងៃ"], size=58)
    return out


@functools.lru_cache(maxsize=1)
def _soft_bg():
    b = shot(photo("phone"), 1.0, 470, 836).filter(ImageFilter.GaussianBlur(26))
    return grade(b, dark=0.55, warm=0.3)


def _planit_b(lt, c, t1, t2):
    out = _soft_bg().copy()
    out = C.glow_spot(out, W / 2, 1000, 520, BLUE_GLOW, 0.35)
    k_in = ease_slow(seg(lt, t1, t1 + 0.8))
    if lt < t2:
        ev = _events("pomodoro"); scr = rec_at("pomodoro", ev.get("start", 1.45) - 0.4 + (lt - t1))
        label = ("ផ្តោតអារម្មណ៍ Pomodoro", "FOCUS")
    else:
        ev = _events("review"); scr = rec_at("review", ev.get("star_0", 1.7) - 0.3 + (lt - t2) * 1.7)
        label = ("វាយតម្លៃប្រចាំសប្តាហ៍", "REVIEW")
    glossy_phone(out, scr, W / 2, 990, 330, k_in, lt)
    ts = t1 if lt < t2 else t2
    kl = ease_slow(seg(lt, ts + 0.3, ts + 1.0))
    if kl > 0: put(out, chip(label[0], label[1], None, 50), W / 2, 535, 0.8, kl)
    return out


def s_end(img, lt, c):
    """Walking across the bridge into the sunrise, then the PlanIt end card."""
    d = c["dur"]; te = c["vs"] + c["vo"] - 0.6
    walk = lambda: C.glow_spot(grade(shot(photo("bridge_walk"), 1.08 + 0.22 * ease_io(seg(lt, 0, te + 0.8)), 560, 1000),
                                     warm=0.5), 700, 1050, 380, (255, 190, 100), 0.45)
    if lt < te: return walk()
    card = end_card(lt - te)
    if lt < te + 0.8:
        return C.dissolve(walk(), card, ease_io(seg(lt, te, te + 0.8)), 14, 0.15)
    return card


@functools.lru_cache(maxsize=1)
def _end_bg():
    b = shot(photo("bridge_walk"), 1.0, 470, 836).filter(ImageFilter.GaussianBlur(22))
    a = np.asarray(b, np.float32) * 0.5 + np.array([4, 10, 26], np.float32) * 0.5
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@functools.lru_cache(maxsize=2)
def _logo(size):
    im = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), size, fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS)); return im


def end_card(t):
    out = _end_bg().copy()
    out = C.glow_spot(out, W / 2, 640, 420, BLUE_GLOW, 0.4)
    out = C.glow_spot(out, W / 2, 1050, 520, (255, 180, 90), 0.25)
    e = lambda a: ease_slow(seg(t, a, a + 0.9))
    blur_in(out, _logo(190), W / 2, 520, e(0.2), rise=20)
    blur_in(out, kh("PlanIt", 96, WARM_WHITE, "Bold", 0.6, BLUE_GLOW), W / 2, 700, e(0.4))
    blur_in(out, kh("The rhythm of progress.", 34, ICE, "Regular", 0.0), W / 2, 785, e(0.55))
    blur_in(out, _trim(runs("វិន័យថ្ងៃនេះ សមិទ្ធផលថ្ងៃស្អែក", 62, WARM_WHITE, GOLD)), W / 2, 940, e(0.8))
    blur_in(out, kh("Discipline today. Accomplishment tomorrow.", 32, SOFT, "Regular", 0.0), W / 2, 1020, e(0.95))
    pill = Image.new("RGBA", (560, 96), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((0, 0, 559, 95), 48, fill=BLUE + (255,))
    s = kh("ចាប់ផ្តើមពីថ្ងៃនេះ", 44, (255, 255, 255), "SemiBold", 0.0); pill.alpha_composite(s, ((560 - s.width) // 2, (96 - s.height) // 2 - 2))
    blur_in(out, pill, W / 2, 1170, e(1.15), rise=16)
    blur_in(out, kh(URL, 44, WARM_WHITE, "SemiBold", 0.6, BLUE_GLOW), W / 2, 1290, e(1.3))
    for i, bd in enumerate(R.badges()):
        bw = 300; spr = bd.resize((bw, int(bd.height * bw / bd.width)), Image.LANCZOS)
        blur_in(out, spr, W / 2 + (i - 0.5) * 340, 1420, e(1.45 + 0.12 * i), rise=14)
    if t > 0.4: out = C.sparks(out, t, 0.5, W / 2, 600, n=20, dur=2.0, col=GOLD)
    return out


SCENES = {"hook": s_hook, "bridge": s_bridge, "habits": s_habits, "planit": s_planit, "end": s_end}
