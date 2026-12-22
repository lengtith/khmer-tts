"""Scenes for "What is Mass?" (Basic Electronics ep. 2): same dark 3D look and Maly tutorial VO as the Atom lesson.
Engine: quantum/render_quantum.py with the hooks re-used from atom/atom_scenes.py.

c.at("<Khmer phrase>") = when Maly says it (the test asserts every cue phrase is in the line).
Scene 03 uses the AI B-roll clip (Wan 2.2 5B on this PC: invented astronaut, no flags/logos); the rest is code-drawn.
"""
import functools, math, pathlib, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "atom"), str(D.parent / "quantum"), str(D.parent)]
import atom3d as A  # noqa: E402
import atom_scenes as AS  # noqa: E402
import quantum_theme as Q  # noqa: E402

seg, ease_io, ease_out = A.seg, A.ease_io, A.ease_out

# ---------------------------------------------------------------- engine hooks (same look as the Atom lesson)
BADGE, PUSH, PACE = AS.BADGE, AS.PUSH, AS.PACE
background, transition, finish, end_card = AS.background, AS.transition, AS.finish, AS.end_card
AI_DIR = D / "assets" / "ai"
MOON_CLIPS = ("moon_walk_t1.mp4",)
G_EARTH, G_MOON, MASS_KG = 9.8, 1.62, 60
H = AS.H


def setup(state):
    pass


# ---------------------------------------------------------------- shared drawing
def box3d(w, h, d, col, label=None, size=34):
    """Glossy 3D box sprite (front + top + side faces), optional label on the front."""
    ss = 2; W_, H_ = int((w + d) * ss) + 4, int((h + d * 0.6) * ss) + 4
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    c = np.array(col, np.float32)
    dd, dy = d * ss, d * 0.6 * ss
    front = (0, dy, w * ss, dy + h * ss)
    g.polygon([(0, dy), (dd, 0), (w * ss + dd, 0), (w * ss, dy)], fill=tuple(np.clip(c * 1.25, 0, 255).astype(int)) + (255,))
    g.polygon([(w * ss, dy), (w * ss + dd, 0), (w * ss + dd, h * ss), (w * ss, dy + h * ss)], fill=tuple((c * 0.6).astype(int)) + (255,))
    g.rectangle(front, fill=tuple(c.astype(int)) + (255,))
    g.rectangle((front[0], front[1], front[2], front[1] + 6 * ss), fill=tuple(np.clip(c * 1.4, 0, 255).astype(int)) + (255,))
    im = im.resize((W_ // ss, H_ // ss), Image.LANCZOS)
    if label:
        t = Q.text(label, size, (255, 255, 255))
        im.alpha_composite(t, (int(w / 2 - t.width / 2), int(d * 0.6 + h / 2 - t.height / 2)))
    return im


@functools.lru_cache(maxsize=8)
def cart(loaded, s=1.0):
    """Side view of a shopping cart (wire basket, handle, wheels); loaded = boxes inside."""
    w, h = int(300 * s), int(230 * s); ss = 2
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    S = lambda *p: [v * s * ss for v in p]
    metal = (190, 200, 215, 255); lw = int(6 * s * ss)
    g.line(S(10, 20, 40, 20, 70, 150, 250, 150, 270, 50, 40, 50), fill=metal, width=lw, joint="curve")   # handle + basket
    for x in range(70, 271, 30):
        g.line(S(x, 50, x - 6 + (x - 70) * 0.0, 150), fill=(150, 160, 178, 255), width=int(3 * s * ss))
    for y in (80, 115):
        g.line(S(48 + (y - 50) * 0.17, y, 262 - (y - 50) * 0.08, y), fill=(150, 160, 178, 255), width=int(3 * s * ss))
    g.line(S(70, 150, 90, 185, 240, 185, 250, 150), fill=metal, width=lw)
    for x in (95, 235):
        g.ellipse(S(x - 18, 182, x + 18, 218), fill=(30, 34, 44, 255), outline=(120, 130, 150, 255), width=int(4 * s * ss))
    im = im.resize((w, h), Image.LANCZOS)
    if loaded:
        cols = [(214, 150, 80), (190, 110, 60), (226, 170, 100), (170, 120, 70), (210, 140, 90)]
        spots = [(95, 85, 70, 62), (165, 88, 72, 60), (110, 30, 66, 56), (178, 34, 62, 56), (140, -14, 60, 46)]
        for (x, y, bw, bh), c in zip(spots, cols):
            Q.put(im, box3d(bw * s, bh * s, 14 * s, c), (x + bw / 2) * s, (y + bh / 2) * s)
    return im


def arrow(img, x0, y, length, col=A.GOLD, label="F", k=1.0, size=34):
    """Horizontal force arrow pointing right, drawn on with k."""
    if k <= 0.01: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    x1 = x0 + length * k
    g.line((x0, y, x1 - 22, y), fill=col + (255,), width=10)
    g.polygon([(x1, y), (x1 - 30, y - 20), (x1 - 30, y + 20)], fill=col + (255,))
    img.alpha_composite(lay)
    if label and k > 0.6:
        Q.put(img, Q.text(label, size, col), x0 + length * 0.45, y - 38, alpha=seg(k, 0.6, 1))


def floor(img, y, x0=0, x1=None, alpha=1.0):
    x1 = img.width if x1 is None else x1
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.line((x0, y, x1, y), fill=(90, 110, 160, int(180 * alpha)), width=3)
    img.alpha_composite(lay)


def push_x(lt, t0, mass, dist=900):
    """Distance moved after the same push: x = F t^2 / (2 m), capped (smooth)."""
    t = max(0.0, lt - t0)
    return min(dist, 160 * t * t / mass) if t > 0 else 0.0


# ---------------------------------------------------------------- 00 hook: two carts, same push
def hook_cart(img, lt, c):
    W, Hh = img.size
    ty = 130 if H(img) else 250
    Q.put(img, Q.text("តើម៉ាសជាអ្វី?", 66, A.INK), W / 2, ty)                      # on screen from frame 0 (no fade-in)
    Q.put(img, Q.text("What is Mass?", 36, A.GOLD, "Regular"), W / 2, ty + 84)
    t_e, t_l = c.at("រទេះទទេ"), c.at("ផ្ទុកឥវ៉ាន់ច្រើន")
    t_push = t_e + 0.2
    rows = [(False, 1.0, "Empty cart", t_e), (True, 6.0, "Loaded cart", t_l)]
    for j, (loaded, m, lab, tl) in enumerate(rows):
        y = (450 + 380 * j) if H(img) else (760 + 620 * j)
        x0 = 280 if H(img) else 260
        dist = 1180 if H(img) else 480
        sc = 1.25 if H(img) else 1.35
        floor(img, y + 115 * sc, 60, W - 60)
        x = x0 + push_x(lt, t_push, m, dist)
        Q.put(img, cart(loaded, sc), x, y)
        k = ease_out(seg(lt, t_push - 0.3, t_push)) * (1 - ease_io(seg(lt, t_push + 0.9, t_push + 1.4)))
        arrow(img, x - 330 * sc, y - 40 * sc, 170 * sc, k=k, label="F")
        A.pop_chip(img, A.chip(lab, A.ELECTRON if not loaded else A.COPPER, 34), x0 if H(img) else W / 2, y - 170 * sc, lt, tl)
    a = ease_out(seg(lt, t_push, t_push + 0.4)) * (1 - ease_io(seg(lt, t_push + 1.2, t_push + 1.6)))
    if a > 0:
        Q.put(img, Q.text("same push F", 34, A.GOLD, "Regular"), W / 2, (1010 if H(img) else 1660), alpha=a)


# ---------------------------------------------------------------- 01 definition: same force, two masses
def definition(img, lt, c):
    W, Hh = img.size
    t_res, t_kg = c.at("ប្រឆាំងនឹងការផ្លាស់ប្តូរចលនា"), c.at("គីឡូក្រាម")
    t_push = 0.8
    blocks = [(150, 1.0, A.ELECTRON, "1 kg"), (280, 4.0, A.COPPER, "4 kg")]
    for j, (sz, m, col, lab) in enumerate(blocks):
        y = (400 + 380 * j) if H(img) else (700 + 560 * j)
        x0 = 340 if H(img) else 300
        dist = 1080 if H(img) else 480
        floor(img, y + sz / 2 + 6, 60, W - 60, ease_out(seg(lt, 0, 0.6)))
        x = x0 + push_x(lt, t_push, m, dist) * (1 if H(img) else 1)
        Q.put(img, box3d(sz, sz, sz * 0.28, col, lab, int(26 + sz * 0.08)), x, y, alpha=ease_out(seg(lt, 0.1, 0.6)))
        k = ease_out(seg(lt, t_push - 0.3, t_push)) * (1 - ease_io(seg(lt, t_push + 0.8, t_push + 1.3)))
        arrow(img, x - sz / 2 - 200, y, 170, k=k, label="F")
    if H(img):
        A.pop_chip(img, A.chip("Mass = resistance to change in motion", A.GOLD, 38, "inertia · more mass → harder to speed up or stop"),
                   W / 2, 170, lt, t_res - 0.2)
        A.pop_chip(img, A.chip("Unit: kilogram (kg)", A.GREEN, 38), W / 2, 1000, lt, t_kg)
    else:
        A.pop_chip(img, A.chip("Mass = resistance", A.GOLD, 40, "to change in motion (inertia)"), W / 2, 330, lt, t_res - 0.2)
        A.pop_chip(img, A.chip("Unit: kilogram (kg)", A.GREEN, 40), W / 2, 1620, lt, t_kg)


# ---------------------------------------------------------------- 02 particles: everything has mass, nucleus holds most
def particles(img, lt, c):
    W, Hh = img.size
    cx, cy, R = (640, 560, 430) if H(img) else (540, 720, 460)
    t_n = c.at("ស្នូល")
    gk = ease_out(seg(lt, t_n, t_n + 0.8))
    k = ease_out(seg(lt, 0, 1.2))
    AS.atom_at(img, cx, cy, R, lt, ns=44, cloud_a=k * (1 - 0.45 * gk), nuc_a=k, e_a=k, hi=(0.6 * gk, 0.6 * gk))
    if gk > 0:
        Q.put(img, A.glow(130, A.GOLD, 0.6), cx, cy, alpha=gk)
        A.ring(img, cx, cy, 105, A.GOLD, gk, 3)
    rows = [("ប្រូតុង", "Proton", "1836", A.PROTON), ("នឺត្រុង", "Neutron", "1839", A.NEUTRON), ("អេឡិចត្រុង", "Electron", "1", A.ELECTRON)]
    for j, (kh, en, rel, col) in enumerate(rows):
        t0 = c.at(kh)
        if H(img):
            A.pop_chip(img, A.chip(f"{en}  mass {rel}", col, 38), 1180, 330 + 140 * j, lt, t0, "l")
        else:
            A.pop_chip(img, A.chip(f"{en}  mass {rel}", col, 38), W / 2, 1330 + 115 * j, lt, t0)
    sub = "relative mass (electron = 1)"
    a = ease_out(seg(lt, c.at("ប្រូតុង") + 0.3, c.at("ប្រូតុង") + 0.9))
    if H(img):
        Q.put(img, Q.text(sub, 28, A.DIM, "Regular"), 1180 + 200, 245, alpha=a)
        A.pop_chip(img, A.chip("Most of the mass:", A.GOLD, 38, "in the nucleus (≈ 99.9 %)"), 1180, 820, lt, t_n + 0.2, "l")
    else:
        Q.put(img, Q.text(sub, 28, A.DIM, "Regular"), W / 2, 1255, alpha=a)
        A.pop_chip(img, A.chip("Most of the mass:", A.GOLD, 40, "in the nucleus (≈ 99.9 %)"), W / 2, 230, lt, t_n + 0.2)


# ---------------------------------------------------------------- 03 mass vs weight (AI moon clip + cards)
@functools.lru_cache(maxsize=1)
def moon_frames():
    p = next((AI_DIR / n for n in MOON_CLIPS if (AI_DIR / n).exists()), None)
    if p is None:
        return None
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def _moon_fallback(img, lt):
    W, Hh = img.size
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.ellipse((-W * 0.3, Hh * 0.62, W * 1.3, Hh * 1.6), fill=(120, 122, 128, 255))
    img.alpha_composite(lay)
    Q.put(img, A.sphere(int(min(W, Hh) * 0.13), (60, 120, 220)), W * 0.7, Hh * 0.25)


def _weight_card(title, g, w_n, col, lt, t_mass, t_w, size=34):
    rows = [(title, A.INK, 40), (f"Mass  {MASS_KG} kg", A.GREEN, size), (f"Weight ≈ {w_n} N", col, size), (f"g = {g} m/s²", A.DIM, 26)]
    return rows


def mass_weight(img, lt, c):
    W, Hh = img.size
    fr = moon_frames()
    if fr is not None:
        n = len(fr); u = seg(lt, 0, c["dur"]) * (n - 1); i = int(u); f = u - i; j = min(n - 1, i + 1)
        a = fr[i].astype(np.float32) * (1 - f) + fr[j].astype(np.float32) * f
        clip = Image.fromarray(a.astype(np.uint8), "RGB")
        s = max(W / clip.width, Hh / clip.height)
        cw, ch = W / s, Hh / s
        fx = 0.5 if H(img) else 0.40                                  # astronaut walks at ~38-42 % of the clip width
        x0 = min(max(0, clip.width * fx - cw / 2), clip.width - cw); y0 = (clip.height - ch) / 2
        img.alpha_composite(clip.resize((W, Hh), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA"))
    else:
        _moon_fallback(img, lt)
    sh = Image.new("RGBA", (1, 256)); sh.putdata([(0, 0, 0, int(190 * (y / 255) ** 1.4)) for y in range(256)])
    img.alpha_composite(sh.resize((W, int(Hh * 0.5))), (0, int(Hh * 0.5)))
    if not H(img):                                                   # darker sky behind the 9:16 cards
        img.alpha_composite(sh.resize((W, int(Hh * 0.45))).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    t_ne, t_same, t_ch = c.at("មិនដូចគ្នា"), c.at("ម៉ាសនៅតែដដែល"), c.at("ទម្ងន់ប្រែប្រួល")
    A.pop_chip(img, A.chip("Mass ≠ Weight", A.GOLD, 44), W / 2, 120 if H(img) else 200, lt, t_ne - 0.3)
    cards = [("On Earth", G_EARTH, round(MASS_KG * G_EARTH), A.ELECTRON), ("On the Moon", G_MOON, round(MASS_KG * G_MOON), A.NEUTRON)]
    for j, (title, g, wn, col) in enumerate(cards):
        if H(img):
            x, y = (300 + 1320 * j), 850                                   # sides: the astronaut walks in the middle
        else:
            x, y = 540, 370 + 185 * j                                      # dark sky above the astronaut
        A.pop_chip(img, A.chip(title, col, 38), x, y - (80 if H(img) else 70), lt, t_ne + 0.2)
        A.pop_chip(img, A.chip(f"Mass  {MASS_KG} kg", A.GREEN, 34), x - (0 if H(img) else 170), y, lt, t_same + 0.1 * j)
        A.pop_chip(img, A.chip(f"Weight ≈ {wn} N", A.PROTON if j == 0 else A.GOLD, 34, f"g = {g} m/s²"),
                   x + (0 if H(img) else 170), y + (90 if H(img) else 0), lt, t_ch + 0.25 * j)


# ---------------------------------------------------------------- 04 gravity grows with mass
@functools.lru_cache(maxsize=4)
def earth_sprite(r):
    """Glossy Earth: blue sphere + soft green/brown continents + cloud wisps."""
    base = A.sphere(r, (40, 100, 210), rim=(120, 180, 255)).copy()
    S = base.width; rng = np.random.default_rng(8)
    land = Image.new("L", (S, S), 0); g = ImageDraw.Draw(land)
    for _ in range(9):
        x, y, rr = rng.uniform(0.25, 0.75) * S, rng.uniform(0.25, 0.75) * S, rng.uniform(0.06, 0.14) * S
        g.ellipse((x - rr * 1.4, y - rr, x + rr * 1.4, y + rr), fill=200)
    land = land.filter(ImageFilter.GaussianBlur(S / 60))
    green = Image.new("RGBA", (S, S), (70, 150, 80, 0)); green.putalpha(land)
    mask = base.getchannel("A")
    green.putalpha(Image.fromarray(np.minimum(np.asarray(green.getchannel("A")), np.asarray(mask))))
    base.alpha_composite(green)
    shade = A.sphere(r, (0, 0, 0), gloss=0.9).getchannel("A")       # re-apply the spec highlight on top
    hl = A.sphere(r, (40, 100, 210), rim=(120, 180, 255))
    hl_a = np.asarray(hl.convert("L"), np.float32); hl_a = np.clip((hl_a - 170) * 3, 0, 255).astype(np.uint8)
    spec = Image.new("RGBA", (S, S), (255, 255, 255, 0)); spec.putalpha(Image.fromarray(np.minimum(hl_a, np.asarray(shade))))
    base.alpha_composite(spec)
    return base


def gravity(img, lt, c):
    W, Hh = img.size
    cx, cy = (W / 2, 540) if H(img) else (W / 2, 820)
    t_g, t_big = c.at("ឥទ្ធិពលទំនាញ"), c.at("ម៉ាសដ៏ច្រើនសន្ធឹកសន្ធាប់")
    t_earth = c.at("ផែនដី")
    # phase 1: atoms gather into a rock; phase 2: rocks gather into a planet
    k1 = ease_io(seg(lt, 0.3, max(1.5, t_earth - 1.6))); k2 = ease_io(seg(lt, t_earth - 1.0, t_earth + 0.8))
    rng = np.random.default_rng(5)
    if k2 < 0.99:
        for i in range(60):
            a = rng.uniform(0, 6.283); r0 = rng.uniform(300, 700); r1 = rng.uniform(0, 70)
            r = r0 + (r1 - r0) * k1
            x, y = cx - 260 + r * math.cos(a + lt * 0.2), cy + r * math.sin(a + lt * 0.2) * 0.8
            col = (A.COPPER, A.IRON, A.NEUTRON)[i % 3]
            Q.put(img, A.sphere(14, col), x, y, alpha=(1 - k2) * (1 - 0.8 * k1 ** 4))
        rock = A.sphere(110, (120, 112, 104), rim=(160, 150, 140))
        Q.put(img, rock, cx - 260, cy, alpha=k1 * (1 - k2))
        A.pop_chip(img, A.chip("Atoms → rock", A.NEUTRON, 36), cx - 260, cy + 200, lt, 1.2)
    R = int((110 + (190 if H(img) else 250) * k2))
    if k2 > 0.01:
        for i in range(8):                                                 # rocks falling in
            a = i / 8 * 6.283 + 0.4
            r = (520 - 380 * k2)
            Q.put(img, A.sphere(30, (120, 112, 104)), cx + r * math.cos(a), cy + r * math.sin(a) * 0.85, alpha=1 - k2)
        Q.put(img, A.glow(R * 1.25, (90, 150, 255), 0.45), cx, cy, alpha=k2)
        Q.put(img, earth_sprite(R if R % 2 == 0 else R + 1), cx, cy, alpha=k2)
    # gravity arrows pointing in: appear with 'ឥទ្ធិពលទំនាញ', grow with mass
    ga = ease_out(seg(lt, t_g, t_g + 0.6))
    if ga > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        Rb = max(130, R) if k2 > 0.01 else 130
        px, py = (cx, cy) if k2 > 0.01 else (cx - 260, cy)
        n = 12; L = 60 + 120 * k2 + 60 * ease_out(seg(lt, t_big, t_big + 0.8))
        for i in range(n):
            a = i / n * 6.283
            r0, r1 = Rb + 40 + L, Rb + 30
            x0, y0 = px + r0 * math.cos(a), py + r0 * math.sin(a); x1, y1 = px + r1 * math.cos(a), py + r1 * math.sin(a)
            g.line((x0, y0, x1, y1), fill=A.GOLD + (int(220 * ga),), width=5)
            hx, hy = math.cos(a), math.sin(a)
            g.polygon([(x1, y1), (x1 + 18 * hx - 10 * hy, y1 + 18 * hy + 10 * hx), (x1 + 18 * hx + 10 * hy, y1 + 18 * hy - 10 * hx)],
                      fill=A.GOLD + (int(220 * ga),))
        img.alpha_composite(lay)
    if H(img):
        A.pop_chip(img, A.chip("Every mass has gravity", A.GOLD, 36), 1500, 220, lt, t_g)
        A.pop_chip(img, A.chip("Earth: huge mass → strong gravity", A.ELECTRON, 36), W / 2, 960, lt, t_big)
    else:
        A.pop_chip(img, A.chip("Every mass has gravity", A.GOLD, 40), W / 2, 260, lt, t_g)
        A.pop_chip(img, A.chip("Earth: huge mass", A.ELECTRON, 40, "→ strong gravity"), W / 2, 1520, lt, t_big)


# ---------------------------------------------------------------- 05 electron: mass + negative charge
def electron(img, lt, c):
    W, Hh = img.size
    cx, cy = (720, 540) if H(img) else (540, 760)
    t_m, t_q, t_key = c.at("ម៉ាស"), c.at("អវិជ្ជមាន"), c.at("គន្លឹះ")
    k = ease_out(seg(lt, 0, 0.9))
    pulse = 1 + 0.04 * math.sin(lt * 3)
    qa = ease_out(seg(lt, t_q, t_q + 0.7))
    if qa > 0:                                                             # field lines point IN to a negative charge
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        for i in range(16):
            a = i / 16 * 6.283 + 0.1
            for q in range(3):
                u = ((lt * 0.5 + q / 3) % 1)
                r = 330 - 190 * u
                x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                g.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(140, 190, 255, int(200 * qa * (1 - u * 0.6))))
            r0, r1 = 340, 140
            g.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                   fill=(90, 140, 255, int(90 * qa)), width=2)
        img.alpha_composite(lay)
    er = 95 if H(img) else 120
    Q.put(img, A.glow(int(er * 1.9), A.ELECTRON, 0.8), cx, cy, alpha=k, scale=pulse)
    Q.put(img, A.sphere(er, A.ELECTRON, rim=(170, 210, 255)), cx, cy, alpha=k, scale=pulse)
    if qa > 0:
        bar = Image.new("RGBA", (int(er * 0.9), max(8, int(er * 0.16))), (255, 255, 255, 255))
        Q.put(img, bar, cx, cy, alpha=qa, scale=pulse)
    if H(img):
        A.pop_chip(img, A.chip("Electron", A.ELECTRON, 42), cx, cy - 230, lt, 0.3)
        A.pop_chip(img, A.chip("Mass ≈ 9.1 × 10⁻³¹ kg", A.GREEN, 36, "very, very light"), 1240, 380, lt, t_m, "l")
        A.pop_chip(img, A.chip("Charge: negative (−)", A.ELECTRON, 36), 1240, 540, lt, t_q, "l")
        A.pop_chip(img, A.chip("Charge = key to electricity", A.GOLD, 40), W / 2, 930, lt, t_key)
    else:
        A.pop_chip(img, A.chip("Electron", A.ELECTRON, 42), cx, cy - 260, lt, 0.3)
        A.pop_chip(img, A.chip("Mass ≈ 9.1 × 10⁻³¹ kg", A.GREEN, 40, "very, very light"), W / 2, 1200, lt, t_m)
        A.pop_chip(img, A.chip("Charge: negative (−)", A.ELECTRON, 40), W / 2, 1380, lt, t_q)
        A.pop_chip(img, A.chip("Charge = key to electricity", A.GOLD, 42), W / 2, 1560, lt, t_key)


SCENES = {"hook_cart": hook_cart, "definition": definition, "particles": particles, "mass_weight": mass_weight,
          "gravity": gravity, "electron": electron}


def CUES(c):
    sid = c["line"]["scene"]
    keys = {"hook_cart": ["រទេះទទេ", "ផ្ទុកឥវ៉ាន់ច្រើន"], "definition": ["ប្រឆាំងនឹងការផ្លាស់ប្តូរចលនា", "គីឡូក្រាម"],
            "particles": ["ប្រូតុង", "នឺត្រុង", "អេឡិចត្រុង", "ស្នូល"], "mass_weight": ["មិនដូចគ្នា", "ម៉ាសនៅតែដដែល", "ទម្ងន់ប្រែប្រួល"],
            "gravity": ["ឥទ្ធិពលទំនាញ", "ម៉ាសដ៏ច្រើនសន្ធឹកសន្ធាប់"], "electron": ["ម៉ាស", "អវិជ្ជមាន", "គន្លឹះ"]}.get(sid, [])
    return [(c.at(p), "pop", -20) for p in keys]
