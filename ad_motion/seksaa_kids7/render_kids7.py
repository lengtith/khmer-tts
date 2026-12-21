"""Seksaa "why start coding at 7" parent video — motion style 3 `cinematic` over real class footage.

cd ad_motion && ../.venv/bin/python seksaa_kids7/render_kids7.py               -> 9:16
              HORIZONTAL=1 ../.venv/bin/python seksaa_kids7/render_kids7.py  -> 16:9 (letterbox, subtitles in the bar)
  STILLS=1 [PCTS=0.3,0.8] [ONLY=00,03] -> seksaa_kids7/out/stills_<fmt>/
Footage: ~/Documents/Videos/KidsActivity. Each shot is graded + scaled once by ffmpeg into out/shots/<fmt>/<name>/
(cached), then composited per frame with cinematic_theme (titles, light leak, grain, vignette, letterbox).
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "cinematic"), str(ROOT / "iinvited"), str(ROOT / "ldr")]
import contact  # noqa: E402
import sfx  # noqa: E402
import music  # noqa: E402
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_out, title, WARM_WHITE  # noqa: E402

HORIZ = bool(os.environ.get("HORIZONTAL"))
W, H = (1920, 1080) if HORIZ else (1080, 1920)
TAG = "16x9" if HORIZ else "9x16"
FPS = 30
SRC = pathlib.Path.home() / "Documents/Videos/KidsActivity"
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "seksaa_kids7" / "vo"))
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/kids7"
LINES = json.loads((D / "script.json").read_text())
WORK = D / "out"                            # shot cache / stills / temp (overridable by reusing renderers)
OUT_NAME = "Seksaa_Kids7_WhyCode"
LEAD, GAP, END_HOLD, XF, CUT = 0.6, 0.35, 3.0, 0.5, 0.3
GOLD = (233, 162, 48)                       # Seksaa brand gold
NAVY = (8, 43, 81)
LOGO = ROOT / "assets" / "seksaa_logo.jpg"
VOICE_FX = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")
GRADE = ("eq=contrast=1.07:brightness=-0.035:saturation=0.9:gamma=0.97,"
         "colorbalance=rs=-0.03:gs=0.0:bs=0.04:rm=0.02:bm=-0.01:rh=0.05:gh=0.02:bh=-0.04")

if HORIZ:
    CAP_Y = 1040; CAPW = 1500; CAPS = 38
else:
    CAP_Y = 1540; CAPW = 900; CAPS = 44

# ---------------------------------------------------------------- shots: scene -> [(file, src start s), ...]
F = lambda s: f"2026-12-01 {s}.mp4"
SHOTS = {
    "hook":       [("IMG_3865.MOV", 2.5), ("IMG_4030.MOV", 3.5)],
    "play":       [(F("12.19.57"), 0.5), (F("12.19.08"), 6.0)],
    "blocks":     [("IMG_4032.MOV", 5.0), ("IMG_3871.MOV", 1.5)],
    "logic":      [(F("12.18.34"), 44.0), (F("12.18.12"), 0.3)],
    "patience":   [(F("12.18.07"), 2.5), (F("12.18.03"), 5.5)],
    "creator":    [(F("12.18.00"), 11.0), ("video.mp4", 1.5), ("video_.mp4", 18.5)],
    "confidence": [(F("12.18.37"), 168.0), (F("12.18.37"), 328.0)],
    "future":     [(F("12.17.09"), 18.0), (F("12.17.09"), 79.0)],
    "close":      [(F("12.18.42"), 13.0)],
}

# on-screen text per scene: (small label, big title, [(phrase in VO, extra word)...] for timed beats)
TEXT = {
    "hook":       ("AGE", "The best time to begin.", []),
    "play":       ("", "Learn through play", []),
    "blocks":     ("BLOCK CODING", "", [("ជំហាន", "Step by step"), ("បើ", "If / Then"), ("ម្តងហើយ", "Repeat")]),
    "logic":      ("01", "Logical thinking", []),
    "patience":   ("02", "Patience", [("ស្វែងរក", "Find it."), ("កែវា", "Fix it."), ("សាកម្តង", "Try again.")]),
    "creator":    ("03", "From user to creator", []),
    "confidence": ("04", "Confidence", []),
    "future":     ("DIGITAL ECONOMY & SOCIETY POLICY FRAMEWORK", "2021 – 2035", []),
    "close":      ("", "", []),
}


@functools.lru_cache(maxsize=None)
def probe(name):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                   "-of", "csv=p=0", str(SRC / name)]).decode().strip().split(",")
    return int(out[0]), int(out[1])


def mode(name):
    w, h = probe(name)
    return "fill" if (w > h) == HORIZ else "frame"


def frame_box(name):
    """Sharp-footage box size for 'frame' mode (orientation mismatch): landscape in 9:16, portrait in 16:9."""
    if HORIZ: return 592, 740                          # portrait source cropped to 4:5
    return 1000, 1000                                  # landscape source cropped to 1:1


def extract(name, start, length, key):
    """Graded, scaled frames for one shot (cached). fill -> cover W*1.08; frame -> fitted box * 1.04."""
    d = WORK / "shots" / TAG / key
    n = int(math.ceil(length * FPS))
    if d.exists() and len(list(d.glob("*.jpg"))) >= n: return d
    d.mkdir(parents=True, exist_ok=True)
    if mode(name) == "fill":
        tw, th = int(W * 1.08) // 2 * 2, int(H * 1.08) // 2 * 2
        sc = f"scale={tw}:{th}:force_original_aspect_ratio=increase:flags=lanczos,crop={tw}:{th}"
    else:
        bw, bh = frame_box(name); sw, sh = probe(name)
        cw = min(sw, sh * bw / bh); ch = cw * bh / bw; fx = CROP_X.get(name, 0.5)
        sc = (f"crop={int(cw) // 2 * 2}:{int(ch) // 2 * 2}:{int((sw - cw) * fx)}:{int((sh - ch) / 2)},"
              f"scale={int(bw * 1.04) // 2 * 2}:{int(bh * 1.04) // 2 * 2}:flags=lanczos")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-i", str(SRC / name), "-t", f"{length + 0.2:.2f}",
                    "-vf", f"fps={FPS},{sc},{GRADE}", "-an", "-q:v", "3", str(d / "%05d.jpg")], check=True)
    return d


def shot_plan(tl):
    """[(scene i, shot j, t0 global, t1 global, file, src start, key)] — each scene split evenly between its shots."""
    plan = []
    for i, c in enumerate(tl):
        shots = SHOTS[LINES[i]["scene"]]; per = c["dur"] / len(shots)
        for j, (f, s) in enumerate(shots):
            t0 = c["start"] + j * per; t1 = t0 + per
            plan.append((i, j, t0, t1, f, s, f"{LINES[i]['id']}_{j}"))
    return plan


@functools.lru_cache(maxsize=48)
def shot_frame(key, idx):
    d = WORK / "shots" / TAG / key
    fs = sorted(d.glob("*.jpg")); idx = max(0, min(len(fs) - 1, idx))
    return Image.open(fs[idx]).convert("RGB")


def render_shot(p, gt):
    """One footage shot at global time gt as a full canvas RGB image (with slow push-in)."""
    i, j, t0, t1, f, s, key = p
    lt = gt - t0 + XF / 2                                    # shots start XF/2 early so dissolves have frames
    fr = shot_frame(key, int(lt * FPS))
    k = ease_io(seg(gt, t0 - XF / 2, t1 + XF / 2))
    if mode(f) == "fill":
        z = 1.02 + 0.05 * k                                  # slow dolly in on every shot
        w, h = fr.width / z, fr.height / z
        drift = (0.5 - k) * 18 * (1 if j % 2 else -1)
        x0 = min(max(0, (fr.width - w) / 2 + drift), fr.width - w); y0 = (fr.height - h) / 2
        return fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    # frame mode: blurred, dark copy fills the canvas; sharp footage in a lit frame on top
    bw, bh = frame_box(f)
    small = fr.resize((max(8, fr.width // 10), max(8, fr.height // 10)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    sc = max(W / small.width, H / small.height) * 1.1
    bg = small.resize((int(small.width * sc), int(small.height * sc)), Image.BICUBIC)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 8, 12)), 0.55).convert("RGBA")
    z = 1.0 + 0.035 * k
    cw, ch = fr.width / 1.04 / z * 1.0, fr.height / 1.04 / z
    x0, y0 = (fr.width - cw) / 2, (fr.height - ch) / 2
    sharp = fr.resize((bw, bh), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    card = C.photo_card(sharp, bw, 22, (255, 225, 180))
    cx, cy = FRAME_C
    put(bg, card, cx, cy, 1.0 + 0.02 * k)
    return bg.convert("RGB")


CROP_X = {}                                            # per-file horizontal crop centre (0..1) for frame mode
# frame-mode card centre: 9:16 -> middle-ish (titles above, captions below); 16:9 -> left third (titles right)
FRAME_C = (600, 525) if HORIZ else (540, 930)


# ---------------------------------------------------------------- text
def phrase_t(text, p, vo):
    i = text.find(p)
    if i < 0: return 0.0
    n = len(text.replace(" ", "")); return vo * len(text[:i].replace(" ", "")) / max(1, n)


def scrim(img, y0, y1, strength=0.55, x0=0, x1=None):
    """Soft dark band behind titles (keeps white text readable on bright classroom footage)."""
    x1 = W if x1 is None else x1
    m = np.zeros((H, W), np.float32)
    ys = np.arange(H)[:, None]; xs = np.arange(W)[None, :]
    band = np.clip(1 - np.abs((ys - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1) ** 0.8
    side = np.clip(1 - np.abs((xs - (x0 + x1) / 2) / ((x1 - x0) / 2)), 0, 1) ** 0.5
    m = (band * side * strength)[..., None]
    a = np.asarray(img.convert("RGB"), np.float32) * (1 - m)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


TPOS_H = {"confidence": (W / 2, 790), "future": (W / 2, 790)}   # 16:9: keep titles off the class TV


def title_pos(sc):
    """Where the label/title column sits for this scene's current shot layout."""
    if HORIZ:
        if sc in TPOS_H: return TPOS_H[sc]
        return (1330, 430) if any(mode(f) == "frame" for f, _ in SHOTS[sc]) else (W / 2, 250)
    return (540, 330)


SCRATCH = {"Step by step": (76, 151, 255), "If / Then": (255, 171, 25), "Repeat": (153, 102, 255)}
HEART = ["01010", "11111", "11111", "01110", "00100"]


def back_ease(x, s=1.6):
    x = C.clamp(x) - 1; return float(1 + (s + 1) * x ** 3 + s * x ** 2)


def ph_t(i, c, p): return c["vs"] + phrase_t(LINES[i]["vo"], p, c["vo"])


@functools.lru_cache(maxsize=16)
def block_spr(label, w=640, h=96):
    col = SCRATCH.get(label, GOLD); nx = 36
    m = Image.new("L", (w, h + 14), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=255)
    d.rounded_rectangle((nx, -6, nx + 60, 12), 6, fill=0)                 # notch on top
    d.rounded_rectangle((nx, h - 8, nx + 60, h + 12), 6, fill=255)       # tab below
    spr = Image.new("RGBA", m.size, col + (0,))
    spr.putalpha(m.point(lambda v: int(v * 0.93)))
    edge = Image.new("RGBA", m.size, (255, 255, 255, 0))
    edge.putalpha(Image.eval(m, lambda v: v).point(lambda v: v) .filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v * 2)))
    spr.alpha_composite(edge)
    t = title(label, 48, (255, 255, 255), "SemiBold")
    spr.alpha_composite(t, (nx + 80 - t.width // 2 + t.width // 2 - 40, (h - t.height) // 2))
    return spr


def glow(img, lay, r=9, s=0.9):
    img = C.bloom(img, lay, r, s); img.alpha_composite(lay); return img


def icon(kind, s, lt):
    """Line icon sprite (gold), size s."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); wd = max(4, s // 11); g = GOLD + (255,)
    if kind == "find":
        d.ellipse((s * .1, s * .1, s * .62, s * .62), outline=g, width=wd); d.line((s * .56, s * .56, s * .9, s * .9), fill=g, width=wd + 2)
    elif kind == "fix":
        d.line((s * .15, s * .52, s * .4, s * .78, s * .88, s * .22), fill=(120, 230, 140, 255), width=wd + 2, joint="curve")
    else:
        d.arc((s * .12, s * .12, s * .88, s * .88), 40, 330, fill=g, width=wd)
        d.polygon([(s * .80, s * .14), (s * .94, s * .44), (s * .62, s * .40)], fill=g)
        im = im.rotate(-lt * 160 % 360, Image.BICUBIC)
    return im


def draw_titles(img, lt, c, sc, i):
    lab, big, beats = TEXT[sc]
    if not (lab or big or beats): return img
    cx, cy = title_pos(sc)
    out = 1 - seg(lt, c["dur"] - 0.6, c["dur"] - 0.1)
    span = {"hook": 640, "blocks": 470, "logic": 470, "creator": 520, "patience": 300}.get(sc, 260)
    if HORIZ and sc in TPOS_H: img = scrim(img, cy - 130, cy + 230, 0.62 * out, cx - 700, cx + 700)
    else: img = scrim(img, cy - 150, cy + span - 40, 0.62 * out, cx - 620, cx + 620)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    y = cy
    if sc == "hook":                                                        # big glowing 7 punches in
        y = cy - 40
        blur_in(img, title("AGE", 34, GOLD, "Medium", 0.4), cx, y, ease_io(seg(lt, 0.1, 0.6)), alpha=out)
        k7 = seg(lt, 0.15, 0.75)
        if k7 > 0:
            put(lay, title("7", 330, GOLD, "SemiBold", 0, 1.8, (255, 150, 60)), cx, y + 250, 1.6 - 0.6 * back_ease(k7, 1.2),
                min(1, k7 * 2.5) * out, 14 * (1 - min(1, k7 * 1.6)))
        img = glow(img, lay, 14, 0.8); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        img = C.sparks(img, lt, 0.55, cx, y + 250, 30, 1.6, seed=3, col=GOLD, spread=0.7)
        y += 430
    elif lab:
        blur_in(img, title(lab, 30 if len(lab) < 20 else 24, GOLD, "Medium", 0.3), cx, y, ease_io(seg(lt, 0.35, 1.2)), alpha=out)
        y += 70
    if sc == "future":                                                      # rolling year counter + progress line
        t0 = ph_t(i, c, "រហូតដល់ឆ្នាំ") - 0.6; kf = ease_io(seg(lt, t0, t0 + 1.8))
        yr = 2021 + int(round(14 * kf))
        sz = 92 if not HORIZ else 84
        blur_in(img, title(f"2021 – {yr}", sz, WARM_WHITE, "SemiBold", 0.0, 1.0, GOLD), cx, y + 20, ease_io(seg(lt, 0.6, 1.4)), 22, 24, alpha=out)
        bw = 560; x0 = cx - bw / 2; yb = y + 20 + sz * 0.72
        ld.line((x0, yb, x0 + bw, yb), fill=(255, 255, 255, int(60 * out)), width=4)
        if kf > 0:
            ld.line((x0, yb, x0 + bw * kf, yb), fill=GOLD + (int(255 * out),), width=6)
            ld.ellipse((x0 + bw * kf - 9, yb - 9, x0 + bw * kf + 9, yb + 9), fill=(255, 230, 180, int(255 * out)))
        return glow(img, lay)
    if big:
        sz = 92 if len(big) < 16 else 76
        if HORIZ and title_pos(sc)[0] != W / 2: sz = int(sz * 0.85)
        tb = title(big, sz, WARM_WHITE, "SemiBold", 0.0, 1.0, GOLD)
        t_in = 0.9 if sc == "hook" else 0.6
        blur_in(img, tb, cx, y + 20, ease_io(seg(lt, t_in, t_in + 1.0)), 22, 24, alpha=out)
        ku = ease_out(seg(lt, t_in + 0.5, t_in + 1.3)); uw = (tb.width - sz * 1.2) * 0.55 * ku; yu = y + 20 + sz * 0.68
        if ku > 0: ld.line((cx - uw / 2, yu, cx + uw / 2, yu), fill=GOLD + (int(255 * out),), width=4)
        y += 120
    if sc == "blocks":                                                      # Scratch blocks drop in and snap
        for k_, (ph, word) in enumerate(beats):
            t_ = ph_t(i, c, ph) - 0.25; kb = seg(lt, t_, t_ + 0.45)
            if kb <= 0: continue
            yy = y + 50 + 96 * k_ - 130 * (1 - back_ease(kb, 1.4))
            put(img, block_spr(word), cx, yy, 1.0, min(1, kb * 3) * out)
        return glow(img, lay)
    if sc == "patience":
        for k_, (ph, word) in enumerate(beats):
            t_ = ph_t(i, c, ph) - 0.15; kb = ease_io(seg(lt, t_, t_ + 0.6))
            tw = title(word, 52, WARM_WHITE, "SemiBold", 0.0, 0.8, GOLD); yy = y + 30
            xw = cx + (k_ - 1) * (330 if not HORIZ or title_pos(sc)[0] == W / 2 else 250) + 26
            blur_in(img, tw, xw, yy, kb, 18, 20, alpha=out)
            if kb > 0: put(lay, icon(("find", "fix", "retry")[k_], 54, lt), xw - tw.width / 2 + 34, yy + 4, 0.6 + 0.4 * back_ease(kb), kb * out)
        return glow(img, lay)
    if sc == "logic":                                                       # big problem -> 3 small steps
        ka = ease_io(seg(lt, 1.2, 1.8)); ks = ease_out(seg(lt, ph_t(i, c, "បំបែក") - 0.1, ph_t(i, c, "បំបែក") + 0.8))
        yb = y + 50
        if ka > 0 and ks < 1:
            a = int(255 * ka * (1 - ks) * out); bw = 440
            ld.rounded_rectangle((cx - bw / 2, yb - 40, cx + bw / 2, yb + 40), 16, fill=(12, 14, 20, int(a * 0.75)), outline=GOLD + (a,), width=4)
            put(lay, title("BIG PROBLEM", 30, WARM_WHITE, "Medium", 0.25), cx, yb, 1.0, ka * (1 - ks) * out)
        if ks > 0:
            for n in range(3):
                x = cx + (n - 1) * 170 * ks; yy = yb + 20 * ks
                ld.rounded_rectangle((x - 66, yy - 40, x + 66, yy + 40), 14, fill=(12, 14, 20, int(190 * ks * out)), outline=GOLD + (int(255 * ks * out),), width=4)
                put(lay, title(str(n + 1), 44, WARM_WHITE, "SemiBold"), x, yy, 1.0, ks * out)
                if n < 2 and ks > 0.7: ld.line((x + 74, yy, x + 170 * ks - 74, yy), fill=GOLD + (int(255 * (ks - 0.7) / 0.3 * out),), width=3)
        return glow(img, lay)
    if sc == "creator":                                                     # micro:bit LED grid lights a heart
        t0 = ph_t(i, c, "អំពូលភ្លើង") - 0.2; kb = ease_io(seg(lt, t0 - 0.4, t0))
        if kb > 0:
            p = 46; gx, gy = cx - 2 * p, y + 70 - 2 * p + 60
            bd = Image.new("RGBA", img.size, (0, 0, 0, 0)); bdd = ImageDraw.Draw(bd)
            bdd.rounded_rectangle((gx - 40, gy - 40, gx + 4 * p + 40, gy + 4 * p + 40), 22, fill=(12, 14, 20, int(200 * kb * out)),
                                  outline=GOLD + (int(200 * kb * out),), width=3)
            img.alpha_composite(bd)
            on = [(r, q) for r in range(5) for q in range(5) if HEART[r][q] == "1"]
            for r in range(5):
                for q in range(5):
                    x, yy = gx + q * p, gy + r * p
                    idx = on.index((r, q)) if (r, q) in on else -1
                    kl = seg(lt, t0 + idx * 0.07, t0 + idx * 0.07 + 0.15) if idx >= 0 else 0
                    col = (255, 60, 40, int(255 * kl * out)) if kl > 0 else (90, 30, 26, int(150 * kb * out))
                    ld.rounded_rectangle((x - 9, yy - 14, x + 9, yy + 14), 5, fill=col)
            img = glow(img, lay, 12, 1.1)
            return C.sparks(img, lt, t0 + len(on) * 0.07, cx, gy + 2 * p, 22, 1.4, seed=8, col=(255, 120, 80), spread=0.5)
        return glow(img, lay)
    if sc == "confidence":
        return C.sparks(glow(img, lay), lt, 1.0, cx, y - 60, 26, 1.8, seed=5, col=GOLD, spread=0.8)
    return glow(img, lay)


@functools.lru_cache(maxsize=1)
def logo_badge():
    lg = Image.open(LOGO).convert("RGB").resize((300, 300), Image.LANCZOS)
    m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 299, 299), fill=255)
    out = Image.new("RGBA", (340, 340), (0, 0, 0, 0))
    ring = Image.new("L", (340, 340), 0); ImageDraw.Draw(ring).ellipse((0, 0, 339, 339), fill=255)
    out.paste(Image.new("RGBA", (340, 340), GOLD + (255,)), (0, 0), ring)
    disk = Image.new("L", (340, 340), 0); ImageDraw.Draw(disk).ellipse((8, 8, 331, 331), fill=255)
    out.paste(Image.new("RGBA", (340, 340), (255, 255, 255, 255)), (0, 0), disk)
    out.paste(lg, (20, 20), m)
    return out


def end_card(img, lt, c):
    t0 = c["vs"] + 0.2
    k = ease_io(seg(lt, t0 - 0.4, t0 + 1.0))
    if k > 0.02: img = img.filter(ImageFilter.GaussianBlur(10 * k))
    a = np.asarray(img.convert("RGB"), np.float32)
    a = a * (1 - 0.8 * k) + np.array(NAVY, np.float32) * 0.25 * k
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    if HORIZ: lx, ly, tx, ty0 = 560, 520, 1260, 330
    else: lx, ly, tx, ty0 = 540, 560, 540, 860
    ph1 = c["vs"] + 0.2; ph2 = c["vs"] + phrase_t(LINES[-1]["vo"], "ធំឡើង", c["vo"]); ph3 = c["vs"] + phrase_t(LINES[-1]["vo"], "សិក្សាថិច", c["vo"])
    blur_in(img, title("Start with play.", 76 if HORIZ else 80, WARM_WHITE, "SemiBold", 0, 0.8, GOLD), tx, ty0, ease_io(seg(lt, ph1, ph1 + 0.9)))
    blur_in(img, title("Grow into a creator.", 76 if HORIZ else 80, GOLD, "SemiBold", 0, 1.0, GOLD), tx, ty0 + 105, ease_io(seg(lt, ph2, ph2 + 0.9)))
    kl = ease_out(seg(lt, ph3 - 0.2, ph3 + 0.9))
    if kl > 0:
        img = C.glow_spot(img, lx, ly, 260, GOLD, 0.35 * kl)
        put(img, logo_badge(), lx, ly + 20 * (1 - kl), (0.62 if HORIZ else 0.7) * (0.9 + 0.1 * kl), kl)
        img = C.sparks(img, lt, ph3, lx, ly, 26, 1.8, seed=11, col=GOLD, spread=0.8)
    yb = (ty0 + 230) if HORIZ else (ty0 + 240)
    blur_in(img, title("SEKSAA TECH ACADEMY", 40, WARM_WHITE, "Medium", 0.28), tx, yb, ease_io(seg(lt, ph3, ph3 + 0.9)))
    blur_in(img, title("AGES 7+   ·   CODING · ROBOTICS · AI", 26, GOLD, "Medium", 0.22), tx, yb + 62, ease_io(seg(lt, ph3 + 0.3, ph3 + 1.2)))
    blur_in(img, title(f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}   ·   {contact.EMAIL_TECH}", 26, WARM_WHITE, "Regular", 0.1),
            tx, yb + 118, ease_io(seg(lt, ph3 + 0.6, ph3 + 1.5)))
    return img


# ---------------------------------------------------------------- captions (Khmer subtitles, no box)
def caption_lines(text, maxw, size):
    f = C.font(size, "Medium"); words, out, cur = text.split(" "), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if cur and f.getlength(cand) > maxw: out.append(cur); cur = w_
        else: cur = cand
    return out + ([cur] if cur else [])


@functools.lru_cache(maxsize=128)
def cap_sprite(txt):
    t = title(txt, CAPS, WARM_WHITE, "Medium")
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2.4)))
    out = Image.new("RGBA", t.size, (0, 0, 0, 0)); out.alpha_composite(sh); out.alpha_composite(t)
    return out


def draw_caption(img, lt, c, text):
    v = lt - c["vs"]
    if not (-0.1 < v < c["vo"] + 0.3): return
    chunks = caption_lines(text, CAPW, CAPS)
    lens = np.array([len(x.replace(" ", "")) for x in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * c["vo"]])
    j = int(np.clip(np.searchsorted(bounds, max(0, v), side="right") - 1, 0, len(chunks) - 1))
    k = ease_io(seg(v - bounds[j], 0, 0.22)); out = 1 - seg(v, c["vo"] + 0.05, c["vo"] + 0.3)
    put(img, cap_sprite(chunks[j]), W / 2, CAP_Y, 1.0, k * out, 6 * (1 - k))


# ---------------------------------------------------------------- timeline / frames
def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 8, len(e)) * hop] if len(on) else w


def load_vo():
    out = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            out.append((trim(w, sr), sr))
        else:
            out.append((None, 48000))
    return out


def timeline(clips):
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else max(3.0, len(LINES[i]["vo"]) / 13.9)
        vs = LEAD if i == 0 else 0.35
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vs=vs, vo=vo)); t += d
    return tl, t


PLAN = []          # filled in main() / worker init


def footage_at(gt):
    """Footage layer at gt: current shot, dissolving into the next one around each boundary."""
    cur = max((p for p in PLAN if p[2] <= gt + 1e-9), key=lambda p: p[2])
    k_i = PLAN.index(cur)
    img = render_shot(cur, gt)
    if k_i + 1 < len(PLAN):
        nxt = PLAN[k_i + 1]; xf = XF if nxt[1] == 0 else CUT; b = nxt[2]
        if gt >= b - xf / 2:
            k = (gt - (b - xf / 2)) / xf
            img = C.dissolve(img, render_shot(nxt, gt), k, 14 if nxt[1] == 0 else 0, 0.35 if nxt[1] == 0 else 0)
    if k_i > 0:
        b = cur[2]; xf = XF if cur[1] == 0 else CUT
        if gt < b + xf / 2:
            prv = PLAN[k_i - 1]; k = (gt - (b - xf / 2)) / xf
            img = C.dissolve(render_shot(prv, gt), img, k, 14 if cur[1] == 0 else 0, 0.35 if cur[1] == 0 else 0)
    dt = gt - cur[2]
    if 0 <= dt < 0.7 and k_i > 0: img = C.camera(img, 1 + 0.05 * math.exp(-dt / 0.16))     # punch-in on every cut
    return img


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    c = tl[i]; lt = gt - c["start"]; sc = LINES[i]["scene"]
    img = footage_at(gt).convert("RGBA")
    img = C.light_leak(img, gt, 11.0, (255, 150, 70), 0.22)
    if sc == "close": img = end_card(img, lt, c)
    else: img = draw_titles(img, lt, c, sc, i)
    if i + 1 < len(tl) and gt > tl[i + 1]["start"] - XF / 2:      # next scene's titles never pre-show; previous fade out
        pass
    img = img.convert("RGB")
    if gt < 0.3: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease_io(gt / 0.3))
    total = tl[-1]["start"] + tl[-1]["dur"]
    if gt > total - 0.8: img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), ease_io((gt - (total - 0.8)) / 0.8))
    out = Image.fromarray(C.finish(img, int(gt * FPS))).convert("RGBA")
    draw_caption(out, lt, c, LINES[i]["vo"])
    return out.convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        if i > 0: out.append((c["start"] - XF / 2, "whoosh", -15))
        sc = LINES[i]["scene"]
        for ph, _ in TEXT[sc][2]: out.append((c["start"] + c["vs"] + phrase_t(LINES[i]["vo"], ph, c["vo"]) - 0.1, "tick", -16))
        s0 = c["start"]
        if sc == "hook": out += [(s0 + 0.2, "impact", -14), (s0 + 0.55, "sparkle", -14)]
        if sc == "logic": out.append((s0 + ph_t(i, c, "បំបែក"), "pop", -14))
        if sc == "creator":
            t0 = s0 + ph_t(i, c, "អំពូលភ្លើង") - 0.2; out += [(t0 + k * 0.07, "tick", -20) for k in range(16)]
        if sc == "future": out.append((s0 + ph_t(i, c, "រហូតដល់ឆ្នាំ") + 1.2, "ding", -16))
        if sc == "confidence": out.append((s0 + 1.0, "sparkle", -14))
        if sc == "close": out.append((c["start"] + c["vs"] + phrase_t(LINES[i]["vo"], "សិក្សាថិច", c["vo"]), "sparkle", -14))
    return out


def _init(plan):
    PLAN[:] = plan


def _render_chunk(args):
    f0, f1, tl, plan, path = args
    PLAN[:] = plan
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_at(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def prepare(tl):
    plan = shot_plan(tl); PLAN[:] = plan
    jobs = [(f, s - XF / 2 if s >= XF / 2 else s, (t1 - t0) + XF + 0.2, key) for (_, _, t0, t1, f, s, key) in plan]
    with ProcessPoolExecutor(6) as ex: list(ex.map(_extract_job, jobs))
    return plan


def _extract_job(a):
    f, s, ln, key = a
    return extract(f, s, ln, key)


def mix(tl, total, tmp):
    clips = load_vo(); SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9)
        w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    n = len(vom)
    bed = music.bed(n / SR, SR)[:n]
    env = np.abs(vom); k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same"); env = env / (env.max() + 1e-9)
    duck = 10 ** ((-20 - 8 * np.clip(env * 4, 0, 1)) / 20)            # bed -20 dB, ducks to -28 under voice
    tail = int((tl[-1]["start"] + tl[-1]["vs"] + tl[-1]["vo"]) * SR)
    duck[tail:] = np.linspace(duck[tail], 10 ** (-12 / 20), n - tail) if tail < n else duck[tail:]
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-12 / 20)
    m = min(n, len(bus)); out = vom[:m] + bed[:m] * duck[:m] + bus[:m]
    sf.write(tmp / "mix.wav", out, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)


def main():
    clips = load_vo(); tl, total = timeline(clips)
    print(f"total {total:.2f}s ({TAG})")
    plan = prepare(tl)
    if os.environ.get("STILLS"):
        out = WORK / f"stills_{TAG}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {VO_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_{TAG}_KH.mp4"
    tmp = WORK / TAG; tmp.mkdir(parents=True, exist_ok=True)
    mix(tl, total, tmp)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, plan, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(_render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
