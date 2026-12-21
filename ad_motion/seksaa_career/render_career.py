"""Seksaa "your child's future career starts now" — research documentary, motion style 3 `cinematic` + animated data charts.

cd ad_motion && ../.venv/bin/python seksaa_career/render_career.py               -> 9:16
              HORIZONTAL=1 ../.venv/bin/python seksaa_career/render_career.py  -> 16:9
  STILLS=1 [PCTS=..] [ONLY=..] -> seksaa_career/out/stills_<fmt>/
Reuses seksaa_kids7/render_kids7.py (footage grade/cache, captions, VO+music mix, render loop) and overrides its
lines, shots, titles, end card and SFX cues at module level (spawned workers re-import this file, so they get them too).
Every number on screen carries its source line.
"""
import functools, json, math, os, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "seksaa_kids7")]
import render_kids7 as K  # noqa: E402
from render_kids7 import C, put, blur_in, seg, ease_io, ease_out, title, WARM_WHITE, GOLD, W, H, HORIZ, back_ease, glow  # noqa: E402

K.LINES = json.loads((D / "script.json").read_text())
K.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", K.ROOT / "voices" / "maly" / "seksaa_career" / "vo"))
K.WORK = D / "out"
K.OUT_NAME = "Seksaa_FutureCareer_Doc"
LINES = K.LINES
F = K.F
K.SHOTS = {
    "intro":    [(F("12.18.29"), 60.0), ("IMG_4029.MOV", 2.0)],
    "policy":   [(F("12.17.09"), 38.0), (F("12.19.57"), 12.0)],
    "skills":   [(F("12.16.59"), 12.0), (F("12.16.50"), 5.0)],
    "grads":    [(F("12.18.29"), 92.0), (F("12.20.01"), 9.0)],
    "demand":   [(F("12.17.04"), 10.0), (F("12.18.12"), 9.0)],
    "years":    [("IMG_4032.MOV", 11.0), (F("12.16.50"), 18.0)],
    "timeline": [("IMG_3865.MOV", 10.0), (F("12.18.00"), 19.0), ("video_.mp4", 4.0)],
    "close":    [(F("12.18.42"), 20.0)],
}
K.TEXT = {sc: ("", "", []) for sc in K.SHOTS}            # cues()/title_pos() look these up; titles are drawn here
K.TPOS_H = {}

GRADE_DIM = 0.52                                         # how far data scenes push the footage back (dark + blur)
DATA = {"policy", "skills", "grads", "demand", "timeline"}
LABEL = {"intro": "A RESEARCH STORY", "policy": "THE NATIONAL PLAN", "skills": "DIGITAL SKILLS TODAY",
         "grads": "DIGITAL GRADUATES PER YEAR", "demand": "DEMAND FOR DIGITAL SKILLS", "years": "WHAT IT TAKES",
         "timeline": "START AT 7"}
SOURCE = {"policy": "Source: Digital Economy & Society Policy Framework 2021–2035, Royal Government of Cambodia",
          "skills": "Source: Digital Government Policy 2022–2035",
          "grads": "Source: Roadmap for Digital Skills Development in Cambodia 2024–2035 (MPTC)",
          "demand": "Source: CDRI, Demand for and Supply of Digital Skills in Cambodia (UNDP-supported)"}

if HORIZ:
    TOP = 190; MID = (W / 2, 540); SRC_Y = 905; SC = 1.0
else:
    TOP = 330; MID = (540, 880); SRC_Y = 1430; SC = 1.0


def ph_t(i, c, p): return c["vs"] + K.phrase_t(LINES[i]["vo"], p, c["vo"])


def push_back(img, k):
    """Data scenes: blur + darken the footage so the chart reads like a documentary graphic."""
    if k <= 0.01: return img
    im = img.filter(ImageFilter.GaussianBlur(9 * k))
    a = np.asarray(im.convert("RGB"), np.float32) * (1 - GRADE_DIM * k)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def header(img, lt, sc, out, cx=None, y=None):
    if sc in LABEL:
        blur_in(img, title(LABEL[sc], 30 if len(LABEL[sc]) < 22 else 26, GOLD, "Medium", 0.32), cx or W / 2, y or TOP,
                ease_io(seg(lt, 0.3, 1.1)), alpha=out)


def source(img, lt, sc, out):
    if sc in SOURCE:
        s = SOURCE[sc]; size = 22
        if not HORIZ and len(s) > 62:                                  # 9:16: wrap at the comma
            a, b = s.split(", ", 1) if ", " in s else (s[:len(s) // 2], s[len(s) // 2:])
            for k, ln in enumerate((a + ("," if ", " in s else ""), b)):
                blur_in(img, title(ln, size, (205, 200, 190), "Regular", 0.04), W / 2, SRC_Y + k * 30, ease_io(seg(lt, 1.6, 2.4)), 6, 6, 0.85 * out)
        else:
            blur_in(img, title(s, size, (205, 200, 190), "Regular", 0.04), W / 2, SRC_Y, ease_io(seg(lt, 1.6, 2.4)), 6, 6, 0.85 * out)


def big_text(img, txt, cx, cy, k, size, col=WARM_WHITE, glow_=1.0, alpha=1.0):
    blur_in(img, title(txt, size, col, "SemiBold", 0.0, glow_, GOLD), cx, cy, k, 20, 22, alpha=alpha)


# ---------------------------------------------------------------- charts
def ch_policy(img, lay, ld, lt, c, i, out):
    cx, cy = MID; bw = 860 if HORIZ else 860; x0 = cx - bw / 2
    k = ease_io(seg(lt, 0.8, 2.6))
    big_text(img, "Digital Economy & Society", cx, cy - 170, ease_io(seg(lt, 0.6, 1.5)), 54 if HORIZ else 50, alpha=out)
    big_text(img, "Policy Framework", cx, cy - 105, ease_io(seg(lt, 0.8, 1.7)), 54 if HORIZ else 50, alpha=out)
    ld.line((x0, cy, x0 + bw, cy), fill=(255, 255, 255, int(70 * out)), width=4)
    ld.line((x0, cy, x0 + bw * k, cy), fill=GOLD + (int(255 * out),), width=6)
    for yr, u in ((2021, 0.0), (2026, 5 / 14), (2030, 9 / 14), (2035, 1.0)):
        kk = seg(k, u - 0.02, u + 0.06)
        if kk <= 0: continue
        x = x0 + bw * u; r = 12 if yr in (2021, 2035) else 8
        ld.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 230, 180, int(255 * kk * out)))
        put(lay, title(str(yr), 40 if yr in (2021, 2035) else 30, WARM_WHITE, "SemiBold"), x, cy + 52, 1.0, kk * out)
    kn = ease_out(seg(lt, 2.4, 3.2))
    if kn > 0:
        x = x0 + bw * 5 / 14
        ld.line((x, cy - 18, x, cy - 70), fill=GOLD + (int(255 * kn * out),), width=3)
        put(lay, title("TODAY", 24, GOLD, "Medium", 0.3), x, cy - 90, 1.0, kn * out)


def ch_skills(img, lay, ld, lt, c, i, out):
    cx, cy = MID; r = 230 if HORIZ else 250; wd = 34
    k = ease_out(seg(lt, ph_t(i, c, "សាមសិប") - 0.6, ph_t(i, c, "សាមសិប") + 0.9))
    box = (cx - r, cy - r, cx + r, cy + r)
    ld.arc(box, 0, 360, fill=(255, 255, 255, int(45 * out)), width=wd)
    if k > 0: ld.arc(box, -90, -90 + 360 * 0.30 * k, fill=GOLD + (int(255 * out),), width=wd)
    pct = int(round(30 * k))
    big_text(img, f"{pct}%", cx, cy - 18, ease_io(seg(lt, 0.6, 1.2)), 150 if not HORIZ else 130, alpha=out)
    blur_in(img, title("have some digital skills", 34, WARM_WHITE, "Regular", 0.02), cx, cy + 95, ease_io(seg(lt, 1.2, 2.0)), alpha=out)


def ch_grads(img, lay, ld, lt, c, i, out):
    cx, cy = MID; bh_max = 330 if HORIZ else 380; bw = 170; base = cy + bh_max / 2 - 40
    t0 = ph_t(i, c, "ឆ្នាំ") - 0.2
    for n, (yr, v) in enumerate(((2018, 2818), (2022, 3863))):
        k = ease_out(seg(lt, t0 + n * 0.5, t0 + n * 0.5 + 1.2)); x = cx + (n - 0.5) * 300
        h = bh_max * v / 3863 * k
        col = (255, 255, 255, int(150 * out)) if n == 0 else GOLD + (int(255 * out),)
        if h > 2: ld.rounded_rectangle((x - bw / 2, base - h, x + bw / 2, base), 12, fill=col)
        if k > 0:
            put(lay, title(f"{int(v * k):,}", 54, WARM_WHITE, "SemiBold"), x, base - h - 46, 1.0, min(1, k * 3) * out)
            put(lay, title(str(yr), 34, (220, 215, 205), "Medium"), x, base + 40, 1.0, min(1, k * 3) * out)
    ld.line((cx - 330, base, cx + 330, base), fill=(255, 255, 255, int(90 * out)), width=3)
    tc = ph_t(i, c, "ក្រុមហ៊ុន") - 0.2; kc = ease_io(seg(lt, tc, tc + 0.9))
    yq = base + 120
    blur_in(img, title("202 companies surveyed:", 34, GOLD, "Medium", 0.02), cx, yq, kc, alpha=out)
    blur_in(img, title("not enough digital talent", 46, WARM_WHITE, "SemiBold", 0.0, 0.8, GOLD), cx, yq + 58, kc, alpha=out)


def ch_demand(img, lay, ld, lt, c, i, out):
    cx, cy = MID; gw, gh = (760, 380) if HORIZ else (820, 460); x0, y0 = cx - gw / 2, cy + gh / 2
    t0 = ph_t(i, c, "កើនឡើង") - 0.8; k = ease_io(seg(lt, t0, t0 + 2.0))
    ld.line((x0, y0, x0 + gw, y0), fill=(255, 255, 255, int(90 * out)), width=3)
    ld.line((x0, y0, x0, y0 - gh), fill=(255, 255, 255, int(60 * out)), width=2)
    pts = [(x0 + gw * u, y0 - gh * (1.3 ** (5 * u) - 1) / (1.3 ** 5 - 1) * 0.92 - 18) for u in np.linspace(0, 1, 60)]
    m = max(2, int(len(pts) * k))
    if k > 0:
        ld.line(pts[:m], fill=GOLD + (int(255 * out),), width=7, joint="curve")
        hx, hy = pts[m - 1]; ld.ellipse((hx - 11, hy - 11, hx + 11, hy + 11), fill=(255, 235, 190, int(255 * out)))
    for yv in range(6):
        kk = seg(k, yv / 5 - 0.05, yv / 5 + 0.05)
        if kk > 0: put(lay, title(f"Y{yv}" if yv else "Now", 22, (210, 205, 195), "Regular"), x0 + gw * yv / 5, y0 + 30, 1.0, kk * out)
    big_text(img, "+30% / year", cx - (gw * 0.18), y0 - gh + 20, ease_io(seg(lt, t0 + 0.6, t0 + 1.4)), 76 if not HORIZ else 70, alpha=out)


TL_NODES = [(7, "Scratch", "ប្លុកកូដ"), (9, "micro:bit", "បន្ទះឈីប"), (13, "Python", "ភាសាកម្មវិធី"), (15, "AI & careers", None)]


def ch_timeline(img, lay, ld, lt, c, i, out):
    cx, cy = MID
    if HORIZ:
        bw = 1100; x0 = cx - bw / 2
        pos = lambda age: (x0 + bw * (age - 7) / 8, cy)
    else:
        bh = 720; y0 = cy - bh / 2
        pos = lambda age: (cx - 170, y0 + bh * (age - 7) / 8)
    a, b = pos(7), pos(15)
    ld.line((*a, *b), fill=(255, 255, 255, int(70 * out)), width=4)
    t_first = ph_t(i, c, "ប្រាំពីរ") - 0.2
    for n, (age, lab, ph) in enumerate(TL_NODES):
        t_ = ph_t(i, c, ph) - 0.2 if ph else ph_t(i, c, "ពិតៗ") + 0.1
        if n == 0: t_ = min(t_, t_first)
        k = ease_out(seg(lt, t_, t_ + 0.6))
        if k <= 0: continue
        x, y = pos(age)
        if n > 0:
            px, py = pos(TL_NODES[n - 1][0]); ld.line((px, py, px + (x - px) * k, py + (y - py) * k), fill=GOLD + (int(255 * out),), width=6)
        r = 14 * (0.6 + 0.4 * back_ease(k))
        ld.ellipse((x - r, y - r, x + r, y + r), fill=(255, 230, 180, int(255 * k * out)))
        agel = f"Age {age}+" if n == 3 else f"Age {age}"
        if HORIZ:
            put(lay, title(agel, 28, GOLD, "Medium", 0.15), x, y - 56, 1.0, k * out)
            put(lay, title(lab, 44, WARM_WHITE, "SemiBold"), x, y + 58, 1.0, k * out)
        else:
            put(lay, title(agel, 30, GOLD, "Medium", 0.15), x - 110, y, 1.0, k * out)
            tl = title(lab, 52, WARM_WHITE, "SemiBold"); put(lay, tl, x + 50 + tl.width / 2 - 30, y, 1.0, k * out)


CHARTS = {"policy": ch_policy, "skills": ch_skills, "grads": ch_grads, "demand": ch_demand, "timeline": ch_timeline}


def draw_titles(img, lt, c, sc, i):
    out = 1 - seg(lt, c["dur"] - 0.6, c["dur"] - 0.1)
    if sc in DATA:
        img = push_back(img, ease_io(seg(lt, 0.0, 0.8)) * out + (1 - out) * 0)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    if sc == "intro":
        cx, ty = (1330, 330) if HORIZ else (W / 2, TOP)
        img = K.scrim(img, ty - 120, ty + 380, 0.6 * out, cx - 640, cx + 640)
        header(img, lt, sc, out, cx, ty)
        big_text(img, "The future of work", cx, ty + 95, ease_io(seg(lt, 0.5, 1.5)), 84, alpha=out)
        big_text(img, "in Cambodia", cx, ty + 195, ease_io(seg(lt, 0.8, 1.8)), 84, GOLD, 1.2, alpha=out)
        kq = ease_io(seg(lt, ph_t(i, c, "តើ") - 0.1, ph_t(i, c, "តើ") + 0.7))
        blur_in(img, title("What will the job market need?", 40, WARM_WHITE, "Regular", 0.02), cx, ty + 300, kq, alpha=out)
        ku = ease_out(seg(lt, 1.4, 2.2)); uw = 420 * ku
        if ku > 0: ld.line((cx - uw / 2, ty + 250, cx + uw / 2, ty + 250), fill=GOLD + (int(255 * out),), width=4)
        return glow(img, lay)
    if sc == "years":
        cx, cy = K.title_pos(sc)
        img = K.scrim(img, cy - 150, cy + 420, 0.62 * out, cx - 620, cx + 620)
        header(img, lt, sc, out, cx, cy)
        for n, (ph, word) in enumerate((("ឡូជីខល", "Logic"), ("ដោះស្រាយ", "Problem solving"), ("អនុវត្ត", "Years of practice"))):
            t_ = ph_t(i, c, ph) - 0.2; k = ease_io(seg(lt, t_, t_ + 0.6)); yy = cy + 100 + 100 * n
            blur_in(img, title(word, 66, WARM_WHITE, "SemiBold", 0.0, 0.9, GOLD), cx, yy, k, 18, 20, alpha=out)
            if k > 0: ld.ellipse((cx - 330 - 8, yy + 6 - 8, cx - 330 + 8, yy + 6 + 8), fill=GOLD + (int(255 * k * out),)) if not HORIZ else None
        return glow(img, lay)
    if sc in CHARTS:
        header(img, lt, sc, out)
        CHARTS[sc](img, lay, ld, lt, c, i, out)
        img = glow(img, lay)
        source(img, lt, sc, out)
        if sc == "grads": img = C.sparks(img, lt, ph_t(i, c, "ក្រុមហ៊ុន") + 0.3, W / 2, MID[1] + 260, 18, 1.4, seed=4, col=GOLD, spread=0.5)
        return img
    return img


def end_card(img, lt, c):
    t0 = c["vs"] + 0.1
    k = ease_io(seg(lt, t0 - 0.4, t0 + 1.0))
    if k > 0.02: img = img.filter(ImageFilter.GaussianBlur(10 * k))
    a = np.asarray(img.convert("RGB"), np.float32); a = a * (1 - 0.8 * k) + np.array(K.NAVY, np.float32) * 0.25 * k
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if HORIZ: lx, ly, tx, ty0 = 560, 520, 1260, 330
    else: lx, ly, tx, ty0 = 540, 560, 540, 860
    vo = LINES[-1]["vo"]
    p1 = c["vs"] + 0.1; p2 = c["vs"] + K.phrase_t(vo, "ចាប់ផ្តើម", c["vo"]); p3 = c["vs"] + K.phrase_t(vo, "សិក្សាថិច", c["vo"])
    blur_in(img, title("Your child's future career", 66 if HORIZ else 64, WARM_WHITE, "SemiBold", 0, 0.8, GOLD), tx, ty0, ease_io(seg(lt, p1, p1 + 0.9)))
    blur_in(img, title("starts today.", 80 if HORIZ else 82, GOLD, "SemiBold", 0, 1.0, GOLD), tx, ty0 + 100, ease_io(seg(lt, p2, p2 + 0.9)))
    kl = ease_out(seg(lt, p3 - 0.2, p3 + 0.9))
    if kl > 0:
        img = C.glow_spot(img, lx, ly, 260, GOLD, 0.35 * kl)
        put(img, K.logo_badge(), lx, ly + 20 * (1 - kl), (0.62 if HORIZ else 0.7) * (0.9 + 0.1 * kl), kl)
        img = C.sparks(img, lt, p3, lx, ly, 26, 1.8, seed=11, col=GOLD, spread=0.8)
    yb = ty0 + 230 if HORIZ else ty0 + 240
    blur_in(img, title("SEKSAA TECH ACADEMY", 40, WARM_WHITE, "Medium", 0.28), tx, yb, ease_io(seg(lt, p3, p3 + 0.9)))
    blur_in(img, title("AGES 7–15   ·   CODING · ROBOTICS · AI", 26, GOLD, "Medium", 0.22), tx, yb + 62, ease_io(seg(lt, p3 + 0.3, p3 + 1.2)))
    blur_in(img, title(f"{K.contact.PHONE_LABEL.upper()}  {K.contact.PHONE}   ·   {K.contact.EMAIL_TECH}", 26, WARM_WHITE, "Regular", 0.1),
            tx, yb + 118, ease_io(seg(lt, p3 + 0.6, p3 + 1.5)))
    return img


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; sc = LINES[i]["scene"]
        if i > 0: out.append((s0 - K.XF / 2, "whoosh", -16))
        if sc == "intro": out += [(s0 + 0.5, "impact", -16), (s0 + 1.4, "sparkle", -18)]
        if sc == "policy": out += [(s0 + 0.8 + k * 0.45, "tick", -20) for k in range(4)]
        if sc == "skills": out.append((s0 + ph_t(i, c, "សាមសិប") - 0.6, "riser", -18))
        if sc == "grads": out += [(s0 + ph_t(i, c, "ឆ្នាំ") - 0.2, "pop", -16), (s0 + ph_t(i, c, "ឆ្នាំ") + 0.3, "pop", -16),
                                  (s0 + ph_t(i, c, "ក្រុមហ៊ុន"), "ding", -18)]
        if sc == "demand": out.append((s0 + ph_t(i, c, "កើនឡើង") - 0.8, "riser", -16))
        if sc == "years": out += [(s0 + ph_t(i, c, p) - 0.2, "tick", -16) for p in ("ឡូជីខល", "ដោះស្រាយ", "អនុវត្ត")]
        if sc == "timeline": out += [(s0 + ph_t(i, c, p) - 0.2, "pop", -16) for p in ("ប្រាំពីរ", "បន្ទះឈីប", "ភាសាកម្មវិធី")]
        if sc == "close": out.append((s0 + c["vs"] + K.phrase_t(LINES[i]["vo"], "សិក្សាថិច", c["vo"]), "sparkle", -14))
    return out


K.draw_titles = draw_titles
K.end_card = end_card
K.cues = cues

if __name__ == "__main__":
    K.main()
