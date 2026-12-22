"""Scenes for the Atom lesson (dark 3D look, Maly tutorial VO). Engine: quantum/render_quantum.py with this module's hooks.

c.at("<Khmer phrase>") = when Maly says it (the test asserts every cue phrase is in the line).
Scene 00 uses the AI B-roll clip (Wan 2.2 5B, made on this PC) under our own push-in + title; scenes 01-06 are code-drawn.
"""
import functools, math, pathlib, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "quantum"), str(D.parent)]
import atom3d as A  # noqa: E402
import quantum_theme as Q  # noqa: E402
import contact  # noqa: E402

seg, ease_io, ease_out = A.seg, A.ease_io, A.ease_out

# ---------------------------------------------------------------- engine hooks
BADGE = False
PUSH = 0.03
PACE = dict(lead=0.5, gap=0.45, end_card=3.6, tighten=False, cps=12.0)     # Maly tutorial: calm, keep her pauses
background = A.background
transition = A.transition
finish = A.finish
LOGO = D / "assets" / "seksaa_logo.png"
AI_DIR = D / "assets" / "ai"
HOOK_CLIPS = ("hook_wire_t1.mp4", "hook_wire_test_t1.mp4")                   # final take first, then the test take


def setup(state):
    pass


def H(img):
    return img.width > img.height


# ---------------------------------------------------------------- shared bits
def heading(img, lt, t0, en, kh=None):
    """Top heading: English (white) + optional Khmer line, blurred in."""
    W = img.width; y = 120 if H(img) else 250
    k = ease_out(seg(lt, t0, t0 + 0.7))
    A.C.blur_in(img, Q.text(en, 48 if H(img) else 50, A.INK), W / 2, y, k, max_blur=10, rise=16)
    if kh:
        A.C.blur_in(img, Q.text(kh, 34, A.DIM, "Regular"), W / 2, y + 62, ease_out(seg(lt, t0 + 0.2, t0 + 0.9)),
                    max_blur=8, rise=12)


def note(img, txt, alpha=1.0):
    """Small grey 'not to scale' style note, bottom right (16:9) / above the FB bar (9:16)."""
    if H(img):
        Q.put(img, Q.text(txt, 24, A.DIM, "Regular"), img.width - 170, img.height - 50, alpha=alpha)
    else:
        Q.put(img, Q.text(txt, 26, A.DIM, "Regular"), img.width / 2, 1600, alpha=alpha)


def atom_at(img, cx, cy, R, lt, n_p=6, n_n=6, ns=None, cloud_a=1.0, nuc_a=1.0, n_e=None, e_a=1.0, glow_k=0.0,
            marks=(0, 0), hi=(0, 0), e_label=False, seed=3):
    """Whole atom: cloud + nucleus + wandering electrons."""
    A.electron_cloud(img, cx, cy, R, lt, cloud_a, glow_k)
    A.nucleus(img, cx, cy, ns or R * 0.07, lt, n_p, n_n, marks=marks, hi=hi, alpha=nuc_a, seed=seed)
    for p in A.electron_paths(n_p if n_e is None else n_e):
        x, y = A.electron_pos(p, lt, cx, cy, R)
        A.electron(img, x, y, max(7, R * 0.032), e_a, label=e_label)


# ---------------------------------------------------------------- 00 hook (AI clip + push-in + title)
@functools.lru_cache(maxsize=1)
def hook_frames():
    p = next((AI_DIR / n for n in HOOK_CLIPS if (AI_DIR / n).exists()), None)
    if p is None:
        return None
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def lattice(img, cx, cy, n, gap, col, lt, alpha=1.0, tilt=0.5, rim=(90, 140, 255)):
    """Small 3D crystal (n x n x n grid of spheres), slowly turning."""
    g = (np.arange(n) - (n - 1) / 2) * gap
    P = np.array([(x, y, z) for x in g for y in g for z in g], np.float32)
    P = A._rot(P, lt * 0.35 + 0.5, tilt)
    for i in np.argsort(P[:, 2]):
        x, y, z = P[i]; s = 1 + z / (gap * n * 3)
        dim = round(0.7 + 0.3 * float(np.clip((z / (gap * n) + 0.5), 0, 1)), 2)
        Q.put(img, A.sphere(int(gap * 0.42 * s), col, dim=dim, rim=rim), cx + x * s, cy + y * s, alpha=alpha)


def hook_wire(img, lt, c):
    W, Hh = img.size
    fr = hook_frames()
    if fr is not None:
        n = len(fr); u = seg(lt, 0, c["dur"]) * (n - 1)                # whole clip stretched over the scene (slow motion)
        i = int(u); f = u - i; j = min(n - 1, i + 1)
        a = fr[i].astype(np.float32) * (1 - f) + fr[j].astype(np.float32) * f
        clip = Image.fromarray(a.astype(np.uint8), "RGB")
        s = max(W / clip.width, Hh / clip.height)
        z = 1.0 + 0.22 * ease_io(seg(lt, 0, c["dur"]))                    # our push-in toward the atoms
        cw, ch = W / (s * z), Hh / (s * z)
        fx, fy = (0.45, 0.62) if H(img) else (0.36, 0.62)
        x0 = min(max(0, clip.width * fx - cw / 2), clip.width - cw); y0 = min(max(0, clip.height * fy - ch / 2), clip.height - ch)
        img.alpha_composite(clip.resize((W, Hh), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA"))
    else:                                                                  # no clip on this machine: code-drawn stand-in
        lattice(img, W / 2, Hh * 0.55, 4, 70, A.COPPER, lt, ease_out(seg(lt, 0.3, 1.5)), rim=(255, 170, 120))
    # darken the top for the title
    sh = Image.new("RGBA", (1, 256)); sh.putdata([(0, 0, 0, int(200 * (1 - y / 255) ** 1.5)) for y in range(256)])
    img.alpha_composite(sh.resize((W, int(Hh * (0.36 if H(img) else 0.3)))))
    ty = 150 if H(img) else 300
    k1 = ease_out(seg(lt, 0.3, 1.3))                                        # title from the start (frame 0 = the shot)
    A.C.blur_in(img, Q.text("អាតូម និងធាតុផ្សំរបស់វា", 64 if H(img) else 62, A.INK), W / 2, ty, k1, max_blur=14, rise=20)
    A.C.blur_in(img, Q.text("Atom and Its Components", 36, A.GOLD, "Regular"), W / 2, ty + 82, ease_out(seg(lt, 0.6, 1.6)),
                max_blur=10, rise=14)


# ---------------------------------------------------------------- 01 materials
def _bolt(s):
    """Iron bolt sprite (hex head + threaded shaft), metallic grey."""
    w, h = int(150 * s), int(230 * s); ss = 2
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w * ss / 2; hw = 70 * s * ss; hh = 52 * s * ss
    head = [(cx - hw, hh * 0.3), (cx - hw * 0.5, 0), (cx + hw * 0.5, 0), (cx + hw, hh * 0.3), (cx + hw, hh), (cx - hw, hh)]
    d.polygon(head, fill=(150, 158, 172, 255))
    d.polygon([(cx - hw * 0.5, 0), (cx + hw * 0.5, 0), (cx + hw * 0.35, hh * 0.3), (cx - hw * 0.35, hh * 0.3)], fill=(205, 212, 224, 255))
    d.rectangle((cx - hw, hh * 0.3, cx - hw * 0.5, hh), fill=(110, 118, 132, 255))
    d.rectangle((cx + hw * 0.5, hh * 0.3, cx + hw, hh), fill=(120, 128, 142, 255))
    sw = 32 * s * ss
    d.rectangle((cx - sw, hh, cx + sw, h * ss - 6), fill=(132, 140, 154, 255))
    d.rectangle((cx - sw * 0.2, hh, cx + sw * 0.35, h * ss - 6), fill=(178, 186, 200, 255))
    y = hh + 10 * s * ss
    while y < h * ss - 10:
        d.line((cx - sw, y, cx + sw, y - 8 * s * ss), fill=(92, 98, 112, 255), width=int(4 * s * ss)); y += 14 * s * ss
    return im.resize((w, h), Image.LANCZOS)


def _coil(s):
    """Copper wire coil sprite (stacked glossy loops)."""
    w, h = int(240 * s), int(210 * s); ss = 2
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(7):
        y0 = (30 + i * 22) * s * ss
        box = (20 * s * ss, y0, (w - 20 * s) * ss, y0 + 52 * s * ss)
        d.arc(box, 180, 360, fill=(150, 72, 34, 255), width=int(11 * s * ss))
        d.arc(box, 0, 180, fill=(222, 128, 70, 255), width=int(11 * s * ss))
        d.arc(box, 20, 160, fill=(255, 196, 150, 255), width=int(3 * s * ss))
    return im.resize((w, h), Image.LANCZOS)


def _drop(s):
    """Water drop sprite (blue gradient + highlight)."""
    w, h = int(170 * s), int(230 * s); ss = 2
    m = Image.new("L", (w * ss, h * ss), 0); d = ImageDraw.Draw(m)
    r = 80 * s * ss; cx, cy = w * ss / 2, h * ss - r - 6
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    d.polygon([(cx, 6), (cx - r * 0.93, cy - r * 0.35), (cx + r * 0.93, cy - r * 0.35)], fill=255)
    yy = np.linspace(0, 1, h * ss)[:, None, None]
    grad = np.array([120, 200, 255], np.float32) * (1 - yy) + np.array([30, 90, 210], np.float32) * yy
    rgb = np.broadcast_to(grad, (h * ss, w * ss, 3))
    im = Image.fromarray(np.dstack([rgb, np.asarray(m)]).astype(np.uint8), "RGBA")
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse(
        (cx - r * 0.55, cy - r * 0.6, cx - r * 0.2, cy - r * 0.05), fill=(255, 255, 255, 150))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6 * s)))
    return im.resize((w, h), Image.LANCZOS)


SPRITES = {"iron": _bolt, "copper": _coil, "water": _drop}


@functools.lru_cache(maxsize=12)
def material_sprite(kind, s):
    return SPRITES[kind](s)


def water_molecules(img, cx, cy, R, lt, alpha):
    """A few H2O molecules (red O, two white H at 104.5 degrees), slowly tumbling."""
    rng = np.random.default_rng(1)
    for i in range(5):
        ang = i / 5 * 6.283 + lt * 0.3; rr = R * (0.25 + 0.4 * (i % 2))
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang) * 0.9
        rot = lt * 0.8 + rng.uniform(0, 6.28); ro = R * 0.13; rh = R * 0.085
        for sgn in (-1, 1):
            a = rot + sgn * math.radians(104.5 / 2)
            Q.put(img, A.sphere(int(rh), A.HYDROGEN, dim=0.95), x + math.cos(a) * ro * 1.1, y + math.sin(a) * ro * 1.1, alpha=alpha)
        Q.put(img, A.sphere(int(ro), A.OXYGEN), x, y, alpha=alpha)


def lens(img, cx, cy, R, kind, lt, t0, label, col):
    """Round 'microscope' window: the object, then (from t0) a zoom into its atoms; label under it."""
    k_in = ease_out(seg(lt, t0 - 0.5, t0)); k_zoom = ease_io(seg(lt, t0, t0 + 1.2))
    if k_in <= 0: return
    win = Image.new("RGBA", (2 * R, 2 * R), (8, 12, 28, 235))
    sp = material_sprite(kind, round(R / 190, 2))
    Q.put(win, sp, R, R, scale=1 + 2.5 * k_zoom, alpha=1 - k_zoom)
    if k_zoom > 0:
        if kind == "water":
            water_molecules(win, R, R, R, lt, k_zoom)
        else:
            lattice(win, R, R, 3, R * 0.34, A.COPPER if kind == "copper" else A.IRON, lt, k_zoom,
                    rim=(255, 170, 120) if kind == "copper" else (120, 160, 255))
    m = Image.new("L", win.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    win.putalpha(Image.fromarray(np.minimum(np.asarray(win.getchannel("A")), np.asarray(m))))
    ring_im = Image.new("RGBA", win.size, (0, 0, 0, 0))
    ImageDraw.Draw(ring_im).ellipse((2, 2, 2 * R - 3, 2 * R - 3), outline=col + (230,), width=4)
    win.alpha_composite(ring_im)
    Q.put(img, A.glow(R * 0.9, col, 0.35), cx, cy, alpha=k_in)
    Q.put(img, win, cx, cy, scale=0.85 + 0.15 * k_in, alpha=k_in)
    A.pop_chip(img, A.chip(label, col, 34), cx, cy + R + 50, lt, t0 + 0.3)


def materials(img, lt, c):
    W, Hh = img.size
    heading(img, lt, 0.2, "Atom = the basic unit of an element", "ឯកតាមូលដ្ឋាននៃធាតុគីមី")
    t_first = c.at("ដែក", after="ដូចជា")
    ka = ease_out(seg(lt, 0.2, 1.0)) * (1 - ease_io(seg(lt, t_first - 1.0, t_first - 0.4)))
    if ka > 0.01:                                                          # one atom while the definition is spoken
        atom_at(img, W / 2, 560 if H(img) else 900, 300, lt, cloud_a=ka, nuc_a=ka, e_a=ka)
    items = [("iron", "ដែក", "Iron (Fe)", A.IRON), ("copper", "ស្ពាន់", "Copper (Cu)", A.COPPER), ("water", "ទឹក", "Water (H₂O)", A.ELECTRON)]
    for j, (kind, kh, label, col) in enumerate(items):
        t0 = c.at(kh, after="ដូចជា")
        if H(img):
            lens(img, 480 + 480 * j, 560, 175, kind, lt, t0, label, col)
        else:
            lens(img, 540, 600 + 400 * j, 140, kind, lt, t0, label, col)


# ---------------------------------------------------------------- 02 structure
def structure(img, lt, c):
    W, Hh = img.size
    cx, cy, R = (760, 560, 360) if H(img) else (540, 800, 400)
    k = ease_out(seg(lt, 0, 1.4))
    atom_at(img, cx, cy, R * (0.8 + 0.2 * k), lt, cloud_a=k, nuc_a=ease_out(seg(lt, 0.4, 1.4)), e_a=ease_out(seg(lt, 0.8, 1.8)))
    rows = [("ប្រូតុង", "Proton (+)", A.PROTON, (cx - 12, cy - 6)), ("នឺត្រុង", "Neutron (0)", A.NEUTRON, (cx + 14, cy + 10)),
            ("អេឡិចត្រុង", "Electron (−)", A.ELECTRON, None)]
    p0 = A.electron_paths(6)[0]
    for j, (kh, en, col, tgt) in enumerate(rows):
        t0 = c.at(kh, after="គឺ")
        if tgt is None:
            tgt = A.electron_pos(p0, lt, cx, cy, R)
        if H(img):
            x, y = 1330, 380 + 170 * j
            A.leader(img, (x, y), tgt, col, ease_out(seg(lt, t0 + 0.2, t0 + 0.6)) * 1.0, 2)
            A.pop_chip(img, A.chip(en, col, 38), x, y, lt, t0, "l")
        else:
            x, y = 540, 1330 + 105 * j
            A.pop_chip(img, A.chip(en, col, 36), x, y, lt, t0)
    note(img, "not to scale", ease_out(seg(lt, 1.0, 2.0)) * 0.8)


# ---------------------------------------------------------------- 03 nucleus
def nucleus_scene(img, lt, c):
    W, Hh = img.size
    cx, cy = (760, 560) if H(img) else (540, 820)
    zin = ease_io(seg(lt, 0, 1.6))
    A.electron_cloud(img, cx, cy, 380 + 500 * zin, lt, 1 - 0.75 * zin)
    tp, tn, tc = c.at("ប្រូតុង"), c.at("នឺត្រុង", after="ចំណែក"), c.at("ស្នូលអាតូម")
    mp, mn = ease_out(seg(lt, tp + 0.2, tp + 0.7)), ease_out(seg(lt, tn, tn + 0.5))
    hp = mp * (1 - 0.6 * seg(lt, tn, tn + 0.5)); hn = mn * (1 - 0.6 * seg(lt, tc, tc + 0.5))
    size = 26 + 46 * zin
    A.nucleus(img, cx, cy, size, lt, 6, 6, spin=0.25, marks=(mp, mn), hi=(hp, hn))
    if H(img):
        A.pop_chip(img, A.chip("Proton (+)", A.PROTON, 38, "positive charge"), 1330, 400, lt, tp + 0.2, "l")
        A.pop_chip(img, A.chip("Neutron (0)", A.NEUTRON, 38, "no net charge"), 1330, 580, lt, tn, "l")
    else:
        A.pop_chip(img, A.chip("Proton (+)", A.PROTON, 36, "positive charge"), 300, 1330, lt, tp + 0.2)
        A.pop_chip(img, A.chip("Neutron (0)", A.NEUTRON, 36, "no net charge"), 780, 1330, lt, tn)
    kr = ease_out(seg(lt, tc, tc + 0.9))
    A.ring(img, cx, cy, size * 3.6, A.GOLD, kr, 3)
    if kr > 0:
        y = cy - size * 3.6 - 50
        A.pop_chip(img, A.chip("Nucleus", A.GOLD, 38), cx, y, lt, tc + 0.3)


# ---------------------------------------------------------------- 04 electron
def electron_scene(img, lt, c):
    W, Hh = img.size
    cx, cy, R = (620, 560, 330) if H(img) else (540, 640, 330)
    zout = ease_io(seg(lt, 0, 1.2))
    te, tm, tf = c.at("អវិជ្ជមាន"), c.at("ម៉ាសតូចជាងប្រូតុង"), c.at("ដែនជុំវិញស្នូល")
    g = ease_out(seg(lt, 0.2, 1.0)) * (1 - 0.5 * seg(lt, tm, tm + 0.6)) + 0.6 * ease_out(seg(lt, tf, tf + 0.8))
    atom_at(img, cx, cy, R * (1.3 - 0.3 * zout), lt, n_e=4, glow_k=g, e_label=True)
    if H(img):
        A.pop_chip(img, A.chip("Electron (−)", A.ELECTRON, 38, "negative charge"), 1180, 250, lt, te - 0.2, "l")
        px, py = 1450, 600
    else:
        A.pop_chip(img, A.chip("Electron (−)", A.ELECTRON, 36, "negative charge"), 540, 230 + 0, lt, te - 0.2)
        px, py = 540, 1420
    k = ease_out(seg(lt, tm, tm + 0.6))
    if k > 0:                                                            # mass panel: big proton vs tiny electron
        pw, ph = (560, 330) if H(img) else (880, 330)
        pan = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pan).rounded_rectangle((0, 0, pw - 1, ph - 1), 24, fill=(14, 20, 40, 200), outline=(80, 96, 140, 200), width=2)
        Q.put(img, pan, px, py, alpha=k)
        Q.put(img, A.sphere(90, A.PROTON), px - pw * 0.22, py - 20, alpha=k)
        A.electron(img, px + pw * 0.22, py - 20, 6, alpha=k)
        Q.put(img, Q.text("Proton", 30, A.INK), px - pw * 0.22, py + 105, alpha=k)
        Q.put(img, Q.text("Electron", 30, A.INK), px + pw * 0.22, py + 105, alpha=k)
        A.pop_chip(img, A.chip("≈ 1836 × lighter", A.ELECTRON, 34), px, py - ph / 2 - 50, lt, tm + 0.5)
    kc = ease_out(seg(lt, tf, tf + 0.9))
    A.ring(img, cx, cy, R * 1.05, A.ELECTRON, kc, 3)
    if H(img):
        A.pop_chip(img, A.chip("Electron cloud", A.ELECTRON, 36), cx, cy + R + 90, lt, tf + 0.3)
    else:
        A.pop_chip(img, A.chip("Electron cloud", A.ELECTRON, 34), cx, cy + R + 60, lt, tf + 0.3)


# ---------------------------------------------------------------- 05 neutral (lithium)
def neutral(img, lt, c):
    W, Hh = img.size
    cx, cy, R = (640, 560, 320) if H(img) else (540, 640, 320)
    t_eq, t_zero, t_neu = c.at("ស្មើគ្នា"), c.at("ស្មើសូន្យ"), c.at("អព្យាក្រឹត")
    hp = ease_out(seg(lt, 0.3, 0.9)); he = ease_out(seg(lt, 1.0, 1.6))
    atom_at(img, cx, cy, R, lt, n_p=3, n_n=4, ns=34, n_e=3, marks=(hp, 0.6 * hp), hi=(0.4 * hp, 0), e_label=True, seed=7)
    A.pop_chip(img, A.chip("Lithium (Li)", A.GOLD, 34), cx, cy - R - 60 if H(img) else cy - R - 40, lt, 0.2)
    if H(img):
        x0, y0, dy = 1240, 330, 130
    else:
        x0, y0, dy = 540, 1100, 115
    anchor = "l" if H(img) else "c"
    A.pop_chip(img, A.chip("3 protons  +3", A.PROTON, 38), x0, y0, lt, 0.3, anchor)
    A.pop_chip(img, A.chip("3 electrons  −3", A.ELECTRON, 38), x0, y0 + dy, lt, 1.0, anchor)
    a = ease_out(seg(lt, t_eq, t_eq + 0.4))
    if a > 0 and H(img):
        Q.put(img, Q.text("= equal numbers", 28, A.DIM, "Regular"), x0 + 420, y0 + dy / 2, alpha=a)
    A.pop_chip(img, A.chip("Total charge:  +3 − 3 = 0", A.INK, 38), x0, y0 + 2 * dy + 10, lt, t_zero, anchor)
    A.pop_chip(img, A.chip("Neutral atom", A.GREEN, 42), x0, y0 + 3 * dy + 30, lt, t_neu, anchor)


# ---------------------------------------------------------------- 06 current (free electrons in copper + circuit)
def _wire_layout(img):
    if H(img):
        return dict(tx0=200, tx1=1720, ty=330, th=250, bot=900, bat=(200, 640), led=(1100, 900))
    return dict(tx0=70, tx1=1010, ty=520, th=240, bot=1330, bat=(70, 990), led=(640, 1330))


def current(img, lt, c):
    W, Hh = img.size
    L = _wire_layout(img)
    tx0, tx1, ty, th = L["tx0"], L["tx1"], L["ty"], L["th"]
    t_move, t_dir, t_cur, t_el = c.at("ផ្លាស់ទីបាន"), c.at("ទិសដៅសរុប"), c.at("ចរន្តអគ្គិសនី"), c.at("អេឡិចត្រូនិក")
    k_in = ease_out(seg(lt, 0, 0.8))
    # circuit loop: tube (top) -> right side down -> bottom wire with LED -> battery (left side) -> up into the tube
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    wcol = (200, 112, 60, int(255 * k_in))
    d.line((tx1, ty, tx1, L["bot"], tx0, L["bot"], tx0, ty), fill=wcol, width=10, joint="curve")
    img.alpha_composite(lay)
    # battery on the left side: '-' terminal at the top (towards the tube), '+' at the bottom
    bx, by = L["bat"]; bw, bh = 110, 210
    bat = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(bat)
    bd.rounded_rectangle((0, 14, bw - 1, bh - 1), 16, fill=(40, 46, 60, 255), outline=(150, 160, 180, 255), width=3)
    bd.rectangle((bw / 2 - 18, 0, bw / 2 + 18, 16), fill=(170, 176, 190, 255))
    bd.rounded_rectangle((0, bh * 0.62, bw - 1, bh - 1), 16, fill=(214, 120, 64, 255))
    Q.put(img, bat, bx, by, alpha=k_in)
    Q.put(img, Q.text("−", 46, A.INK), bx + 90, by - 70, alpha=k_in)
    Q.put(img, Q.text("+", 46, A.INK), bx + 90, by + 70, alpha=k_in)
    # LED on the bottom wire: off until the current flows
    on = ease_out(seg(lt, t_cur, t_cur + 0.5))
    lx, ly = L["led"]
    if on > 0:
        Q.put(img, A.glow(140, (255, 80, 60), 0.9), lx, ly - 30, alpha=on)
    led = Image.new("RGBA", (90, 110), (0, 0, 0, 0)); ld = ImageDraw.Draw(led)
    lc = tuple(int(a + (b - a) * on) for a, b in zip((120, 40, 40), (255, 90, 70)))
    ld.pieslice((5, 0, 85, 80), 180, 360, fill=lc + (255,)); ld.rectangle((5, 40, 85, 80), fill=lc + (255,))
    ld.rectangle((0, 80, 90, 92), fill=(190, 190, 200, 255))
    Q.put(img, led, lx, ly - 46, alpha=k_in)
    Q.put(img, Q.text("LED", 30, A.INK), lx, ly + 55, alpha=k_in)
    # the tube = a magnified piece of copper wire
    tube = Image.new("RGBA", (tx1 - tx0, th), (0, 0, 0, 0)); td = ImageDraw.Draw(tube)
    td.rounded_rectangle((0, 0, tube.width - 1, th - 1), th // 2, fill=(40, 22, 14, 235), outline=(230, 140, 80, 255), width=4)
    Q.put(img, tube, (tx0 + tx1) / 2, ty, alpha=k_in)
    nx, ny = (12, 3) if H(img) else (8, 3)
    gx = (tx1 - tx0 - th) / (nx - 1); gy = th * 0.27
    for i in range(nx):
        for j in range(ny):
            x = tx0 + th / 2 + i * gx + 3 * math.sin(lt * 9 + i * 1.7 + j); y = ty + (j - 1) * gy + 3 * math.cos(lt * 8 + i + j * 2)
            Q.put(img, A.sphere(int(th * 0.1), A.COPPER, rim=(255, 170, 120)), x, y, alpha=k_in)
    # free electrons: random jiggle, then a net drift towards the battery '+' side (electrons go - -> +)
    drift = ease_io(seg(lt, t_dir, t_dir + 1.0))
    rng = np.random.default_rng(3); ne = 26 if H(img) else 18
    span = tx1 - tx0 - th * 0.6
    for e in range(ne):
        x0, y0 = rng.uniform(0, span), rng.uniform(-0.38, 0.38) * th
        jx = 18 * math.sin(lt * 3.1 + e * 2.3) + 14 * math.sin(lt * 5.3 + e)
        jy = 10 * math.cos(lt * 2.7 + e * 1.3)
        x = tx0 + th * 0.3 + (x0 + drift * (lt - t_dir) * 110 + jx) % span
        A.electron(img, x, ty + y0 + jy, 10, alpha=ease_out(seg(lt, 0.4, 1.2)))
    # the same flow continues around the loop (small dots) once it is directional
    if drift > 0.05:
        pts = [(tx1, ty), (tx1, L["bot"]), (tx0, L["bot"]), (tx0, ty)]
        per = sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        for q in range(int(per / 70)):
            u = (q * 70 + (lt - t_dir) * 110) % per
            for a, b in zip(pts, pts[1:]):
                L_ = abs(b[0] - a[0]) + abs(b[1] - a[1])
                if u <= L_:
                    f = u / L_; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                    if not (abs(x - bx) < 70 and abs(y - by) < 120):
                        A.electron(img, x, y, 6, alpha=drift)
                    break
                u -= L_
    # labels
    if H(img):
        A.pop_chip(img, A.chip("Copper wire (inside)", A.COPPER, 32), 960, ty - th / 2 - 55, lt, 0.4)
        A.pop_chip(img, A.chip("Free electrons", A.ELECTRON, 34), 560, 690, lt, t_move)
        A.pop_chip(img, A.chip("Electric current", A.GOLD, 38), 1500, 690, lt, t_cur)
        A.pop_chip(img, A.chip("→ Electronics", A.GREEN, 34), 1500, 1010, lt, t_el)
        ka = ease_out(seg(lt, t_dir, t_dir + 0.6))
        Q.put(img, Q.text("electron flow  →", 30, A.INK), 960, ty + th / 2 + 40, alpha=ka)
    else:
        A.pop_chip(img, A.chip("Copper wire (inside)", A.COPPER, 32), 540, ty - th / 2 - 55, lt, 0.4)
        A.pop_chip(img, A.chip("Free electrons", A.ELECTRON, 32), 640, 830, lt, t_move)
        A.pop_chip(img, A.chip("Electric current", A.GOLD, 36), 640, 1460, lt, t_cur)
        A.pop_chip(img, A.chip("→ Electronics", A.GREEN, 32), 640, 1560, lt, t_el)
        ka = ease_out(seg(lt, t_dir, t_dir + 0.6))
        Q.put(img, Q.text("electron flow  →", 28, A.INK), 540, ty + th / 2 + 36, alpha=ka)


# ---------------------------------------------------------------- end card (dark)
@functools.lru_cache(maxsize=2)
def logo_disc(d):
    disc = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse((0, 0, d - 1, d - 1), fill=(246, 246, 250, 255))
    if LOGO.exists():
        lg = Image.open(LOGO).convert("RGBA"); lg.thumbnail((int(d * 0.7), int(d * 0.7)), Image.LANCZOS)
        disc.alpha_composite(lg, ((d - lg.width) // 2, (d - lg.height) // 2))
    return disc


def end_card(img, k, lt):
    over = A.background(img.size, lt)
    W, Hh = img.size; cx = W / 2; cy = Hh * (0.36 if H(img) else 0.4)
    Q.put(over, A.glow(260, A.CLOUD, 0.4), cx, cy)
    Q.put(over, logo_disc(240 if H(img) else 280), cx, cy, scale=0.85 + 0.15 * ease_out(k))
    Q.put(over, Q.text("Seksaa Tech Academy", 60, A.INK), cx, cy + 200)
    Q.put(over, Q.text("សិក្សាថិច អាខាដឹមី", 40, A.DIM, "Regular"), cx, cy + 275)
    Q.put(over, A.chip(f"{contact.PHONE_LABEL}  {contact.PHONE}", A.ELECTRON, 34), cx, cy + 375)
    Q.put(over, A.chip(contact.EMAIL_TECH, A.GREEN, 34), cx, cy + 470)
    over.putalpha(over.getchannel("A").point(lambda v: int(v * ease_io(k))))
    img.alpha_composite(over)


SCENES = {"hook_wire": hook_wire, "materials": materials, "structure": structure, "nucleus": nucleus_scene,
          "electron": electron_scene, "neutral": neutral, "current": current}


def CUES(c):
    """SFX: soft pops when the labels arrive (same phrases as the visuals)."""
    sid = c["line"]["scene"]
    keys = {"materials": [("ដែក", "ដូចជា"), ("ស្ពាន់", "ដូចជា"), ("ទឹក", "ដូចជា")],
            "structure": [("ប្រូតុង", "គឺ"), ("នឺត្រុង", "គឺ"), ("អេឡិចត្រុង", "គឺ")],
            "nucleus": [("ប្រូតុង", None), ("នឺត្រុង", "ចំណែក"), ("ស្នូលអាតូម", None)],
            "electron": [("អវិជ្ជមាន", None), ("ម៉ាសតូចជាងប្រូតុង", None), ("ដែនជុំវិញស្នូល", None)],
            "neutral": [("ស្មើគ្នា", None), ("ស្មើសូន្យ", None), ("អព្យាក្រឹត", None)],
            "current": [("ផ្លាស់ទីបាន", None), ("ទិសដៅសរុប", None), ("ចរន្តអគ្គិសនី", None)]}.get(sid, [])
    return [(c.at(p, after=a), "pop", -20) for p, a in keys]
