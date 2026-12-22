"""Scenes for "What is a Magnetic Field?" (Basic Electronics ep. 7): same dark 3D look + Maly tutorial VO as the Atom
and Mass lessons. Engine: quantum/render_quantum.py with the hooks re-used from atom/atom_scenes.py.

All fields are drawn from real physics, not by hand:
  bar magnet / coil = two-pole (dipole-like) field, lines traced N -> S outside;
  straight wire     = circles around the wire, direction by the right-hand rule (current downward -> clockwise from above).
c.at("<Khmer phrase>") = when Maly says it (the test asserts every cue phrase is in the line).
"""
import functools, math, pathlib, sys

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
H = AS.H

RED = (222, 60, 56)          # N pole
BLUE = (52, 96, 210)         # S pole
COPPER = A.COPPER
IRON = (150, 156, 168)
FIELD = (120, 200, 255)      # field-line colour
GOLD, INK, DIM, GREEN = A.GOLD, A.INK, A.DIM, A.GREEN


def setup(state):
    pass


# ================================================================= physics
def dipole_B(x, y, n, s):
    """Field of a bar magnet / coil modelled as +1 pole at n and -1 pole at s (2D, 1/r^2). Arrays in, (Bx, By) out."""
    dx1, dy1 = x - n[0], y - n[1]; r1 = np.maximum((dx1 * dx1 + dy1 * dy1) ** 1.5, 1e-6)
    dx2, dy2 = x - s[0], y - s[1]; r2 = np.maximum((dx2 * dx2 + dy2 * dy2) ** 1.5, 1e-6)
    return dx1 / r1 - dx2 / r2, dy1 / r1 - dy2 / r2


def trace(p, n, s, W, Hh, step=5.0, maxn=1600):
    """Field line from p following B (N -> S) with RK2, until it reaches the S pole or leaves the frame."""
    pts = [p]; x, y = p
    for _ in range(maxn):
        bx, by = dipole_B(x, y, n, s); m = math.hypot(bx, by) or 1e-9
        mx, my = x + bx / m * step / 2, y + by / m * step / 2
        bx, by = dipole_B(mx, my, n, s); m = math.hypot(bx, by) or 1e-9
        x, y = x + bx / m * step, y + by / m * step
        pts.append((x, y))
        if math.hypot(x - s[0], y - s[1]) < step * 2.2 or not (-200 < x < W + 200 and -200 < y < Hh + 200):
            break
    return pts


@functools.lru_cache(maxsize=16)
def field_lines(W, Hh, n, s, count, r0):
    """Lines leaving the N pole at evenly spread angles (not into the magnet body)."""
    ax = math.atan2(s[1] - n[1], s[0] - n[0])                     # direction N -> S (into the body)
    out = []
    for a in np.linspace(math.radians(38), math.radians(322), count):
        ang = ax + a
        out.append(trace((n[0] + r0 * math.cos(ang), n[1] + r0 * math.sin(ang)), n, s, W, Hh))
    return tuple(tuple(l) for l in out)


def draw_lines(img, lines, k=1.0, alpha=1.0, col=FIELD, width=3, arrows=0.0, glow=True):
    """Field lines drawn on with k (0..1 of each line), optional arrowheads (N -> S) at the line middle."""
    if k <= 0.01 or alpha <= 0.01:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for l in lines:
        m = max(2, int(len(l) * k))
        g.line(l[:m], fill=col + (int(220 * alpha),), width=width, joint="curve")
        if arrows > 0 and len(l) > 12:
            i = len(l) // 2
            (x0, y0), (x1, y1) = l[i - 3], l[i + 3]
            a = math.atan2(y1 - y0, x1 - x0); L = 18
            tip = (x1, y1)
            g.polygon([tip, (x1 - L * math.cos(a - 0.45), y1 - L * math.sin(a - 0.45)),
                       (x1 - L * math.cos(a + 0.45), y1 - L * math.sin(a + 0.45))], fill=GOLD + (int(255 * arrows * alpha),))
    if glow:
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    img.alpha_composite(lay)


# ================================================================= sprites
@functools.lru_cache(maxsize=8)
def magnet_sprite(L, h, labels=True):
    """Glossy bar magnet: red N half (left), blue S half (right), lit top face, N / S letters."""
    d = int(h * 0.35); ss = 2
    W_, H_ = (L + d + 4) * ss, (h + d + 4) * ss
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    S = lambda v: int(v * ss)
    for half, col in ((0, RED), (1, BLUE)):
        x0 = half * L / 2; x1 = x0 + L / 2
        c = np.array(col, np.float32)
        g.polygon([(S(x0), S(d)), (S(x0 + d), 0), (S(x1 + d), 0), (S(x1), S(d))], fill=tuple(np.clip(c * 1.35, 0, 255).astype(int)) + (255,))
        g.rectangle((S(x0), S(d), S(x1), S(d + h)), fill=tuple(c.astype(int)) + (255,))
        g.rectangle((S(x0), S(d), S(x1), S(d + h * 0.18)), fill=tuple(np.clip(c * 1.2, 0, 255).astype(int)) + (255,))
    g.polygon([(S(L), S(d)), (S(L + d), 0), (S(L + d), S(h)), (S(L), S(d + h))], fill=tuple((np.array(BLUE) * 0.55).astype(int)) + (255,))
    im = im.resize((W_ // ss, H_ // ss), Image.LANCZOS)
    if labels:
        for half, ch in ((0, "N"), (1, "S")):
            t = Q.text(ch, int(h * 0.62), (255, 255, 255))
            im.alpha_composite(t, (int(half * L / 2 + L / 4 - t.width / 2), int(d + h / 2 - t.height / 2)))
    return im


def put_magnet(img, cx, cy, L, h, alpha=1.0):
    spr = magnet_sprite(int(L), int(h))
    d = int(h * 0.35)
    Q.put(img, spr, cx + d / 2, cy - d / 2, alpha=alpha)      # front face centred on (cx, cy)


@functools.lru_cache(maxsize=4)
def nail_sprite(L=160):
    """Iron nail lying along +x: head on the left, point on the right."""
    ss = 3; h = 16
    im = Image.new("RGBA", (L * ss, h * ss * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cy = h * ss
    g.rectangle((4 * ss, cy - 3 * ss, (L - 14) * ss, cy + 3 * ss), fill=(176, 182, 194, 255))
    g.rectangle((4 * ss, cy - 3 * ss, (L - 14) * ss, cy - 1 * ss), fill=(226, 230, 238, 255))
    g.polygon([((L - 14) * ss, cy - 3 * ss), ((L - 1) * ss, cy), ((L - 14) * ss, cy + 3 * ss)], fill=(160, 166, 178, 255))
    g.rectangle((0, cy - 9 * ss, 5 * ss, cy + 9 * ss), fill=(196, 200, 210, 255))
    return im.resize((L, h * 2), Image.LANCZOS)


def card(w, h, alpha=1.0):
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(14, 20, 42, int(200 * alpha)), outline=(80, 100, 160, int(230 * alpha)), width=3)
    return im


def wire_v(img, x, y0, y1, w=26, col=COPPER, alpha=1.0, glow_k=0.0):
    """Vertical copper wire with a lit cylinder gradient."""
    if y1 <= y0:
        return
    grad = np.linspace(-1, 1, w)
    shade = 0.55 + 0.55 * np.cos(np.clip(grad + 0.35, -1.5, 1.5)) ** 2
    row = np.clip(np.array(col, np.float32)[None, :] * shade[:, None], 0, 255)
    arr = np.repeat(row[None, :, :], int(y1 - y0), axis=0)
    a = np.full(arr.shape[:2] + (1,), 255 * alpha, np.float32)
    spr = Image.fromarray(np.concatenate([arr, a], 2).astype(np.uint8), "RGBA")
    if glow_k > 0:
        Q.put(img, A.glow(int(w * 1.4), GOLD, 0.5), x, (y0 + y1) / 2, alpha=glow_k, scale=1.0)
    img.alpha_composite(spr, (int(x - w / 2), int(y0)))


# ================================================================= 00 hook: magnet pulls nails without touching
def _hook_layout(img):
    W, Hh = img.size
    if H(img):
        return dict(floor=800, nx=560, L=440, h=118, x_start=1500, x_stop=1120, ty=130, my=610)
    return dict(floor=1340, nx=330, L=400, h=110, x_start=800, x_stop=700, ty=250, my=1060)


NAILS = [(-90, 0, -4), (-30, 10, 8), (20, -4, -10), (70, 8, 5), (-60, 22, 14), (40, 24, -6)]   # dx, dy, angle


def hook_nails(img, lt, c):
    W, Hh = img.size; Ly = _hook_layout(img)
    Q.put(img, Q.text("តើដែនម៉ាញេទិចជាអ្វី?", 66, INK), W / 2, Ly["ty"])                  # on screen from frame 0
    Q.put(img, Q.text("What is a Magnetic Field?", 36, GOLD, "Regular"), W / 2, Ly["ty"] + 84)
    t_attr, t_nc = c.at("ទាក់ទាញដែក"), c.at("ដោយមិនចាំបាច់ប៉ះផ្ទាល់")
    fl = Ly["floor"]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line((60, fl + 22, W - 60, fl + 22), fill=(90, 110, 160, 160), width=3)
    img.alpha_composite(lay)
    mk = ease_io(seg(lt, 0.2, max(0.8, t_attr)))                                # magnet slides in, stops short of the nails
    mx = Ly["x_start"] + (Ly["x_stop"] - Ly["x_start"]) * mk
    my = Ly["my"]
    L, h = Ly["L"], Ly["h"]
    pole = (mx - L / 2 + 6, my)                                                 # N face (left end)
    ga = ease_out(seg(lt, t_attr - 0.3, t_attr + 0.6))
    Q.put(img, A.glow(int(L * 0.55), FIELD, 0.35), mx, my, alpha=0.4 + 0.6 * ga)
    for i, (dx, dy, ang) in enumerate(NAILS):
        x0, y0 = Ly["nx"] + dx, fl + dy * 0.4
        t0 = t_attr + 0.08 * i
        k = ease_io(seg(lt, t0, t0 + 0.45))
        fan = (i - 2.5) * 11                                                    # stuck to the N face in a small fan
        tx, ty = pole[0] - 74 * math.cos(math.radians(fan)), pole[1] + (i - 2.5) * 14 + 74 * math.sin(math.radians(fan)) * 0.6
        x = x0 + (tx - x0) * k; y = y0 + (ty - y0) * k - 120 * math.sin(math.pi * k) * 0.4
        a = ang + (fan - ang) * k
        Q.put(img, nail_sprite(), x, y, rot=a)
    put_magnet(img, mx, my, L, h)
    # "no contact" gap marker while the nails are still on the floor
    a = ease_out(seg(lt, t_nc - 0.2, t_nc + 0.3))
    if a > 0:
        A.pop_chip(img, A.chip("No contact needed", GOLD, 36, "the force acts across empty space"), W / 2, (fl + 150) if H(img) else (fl + 200), lt, t_nc - 0.2)


# ================================================================= 01 definition: iron filings line up
def _mag_layout(img):
    W, Hh = img.size
    if H(img):
        return dict(cx=W / 2, cy=560, L=380, h=100)
    return dict(cx=W / 2, cy=880, L=330, h=90)


def _poles(Ly):
    cx, cy, L = Ly["cx"], Ly["cy"], Ly["L"]
    return (cx - L * 0.40, cy), (cx + L * 0.40, cy)


@functools.lru_cache(maxsize=4)
def filings(W, Hh, cx, cy, L, h, n=2600, seed=3):
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, W, n * 2); y = rng.uniform(0, Hh, n * 2)
    keep = ~((abs(x - cx) < L / 2 + 30) & (abs(y - cy) < h / 2 + 30))
    x, y = x[keep][:n], y[keep][:n]
    n_, s_ = (cx - L * 0.40, cy), (cx + L * 0.40, cy)
    bx, by = dipole_B(x, y, n_, s_)
    ang = np.arctan2(by, bx)
    mag = np.hypot(bx, by)
    strength = np.clip((mag / np.percentile(mag, 60)) ** 0.35, 0.25, 1.0)
    a0 = rng.uniform(-math.pi, math.pi, len(x))
    dist = np.hypot(x - cx, y - cy)
    delay = (dist / dist.max()) * 1.2 + rng.uniform(0, 0.3, len(x))
    ln = rng.uniform(9, 15, len(x))
    return x, y, ang, a0, strength, delay, ln


def draw_filings(img, Ly, k_time, alpha=1.0):
    """Filings at random angles turn to the field direction; k_time = seconds since alignment started."""
    if alpha <= 0.01:
        return
    W, Hh = img.size
    x, y, ang, a0, st, delay, ln = filings(W, Hh, Ly["cx"], Ly["cy"], Ly["L"], Ly["h"])
    k = np.clip((k_time - delay) / 1.0, 0, 1); k = k * k * (3 - 2 * k)
    d = (ang - a0 + math.pi) % (2 * math.pi) - math.pi
    a = a0 + d * k
    dx, dy = np.cos(a) * ln / 2, np.sin(a) * ln / 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for i in range(len(x)):
        v = int(150 + 90 * st[i])
        g.line((x[i] - dx[i], y[i] - dy[i], x[i] + dx[i], y[i] + dy[i]), fill=(v, v, v + 10, int(230 * alpha * (0.55 + 0.45 * st[i]))), width=2)
    img.alpha_composite(lay)


def definition(img, lt, c):
    W, Hh = img.size; Ly = _mag_layout(img)
    t_f, t_mag, t_mov, t_force = c.at("ដែនម៉ាញេទិច"), c.at("ជុំវិញមេដែក"), c.at("បន្ទុកអគ្គិសនីដែលមានចលនា"), c.at("កម្លាំងម៉ាញេទិច")
    draw_filings(img, Ly, lt - 0.4)
    put_magnet(img, Ly["cx"], Ly["cy"], Ly["L"], Ly["h"])
    if H(img):
        A.pop_chip(img, A.chip("Magnetic field", FIELD, 44), W / 2, 130, lt, t_f)
        A.pop_chip(img, A.chip("around a magnet", RED, 34), W / 2 - 300, 950, lt, t_mag)
        A.pop_chip(img, A.chip("around moving charges (current)", GOLD, 34), W / 2 + 250, 950, lt, t_mov)
        A.pop_chip(img, A.chip("→ makes a magnetic force", GREEN, 36), W / 2, 1020, lt, t_force)
    else:
        A.pop_chip(img, A.chip("Magnetic field", FIELD, 46), W / 2, 260, lt, t_f)
        A.pop_chip(img, A.chip("around a magnet", RED, 36), W / 2, 1440, lt, t_mag)
        A.pop_chip(img, A.chip("around moving charges (current)", GOLD, 36), W / 2, 1530, lt, t_mov)
        A.pop_chip(img, A.chip("→ makes a magnetic force", GREEN, 38), W / 2, 1620, lt, t_force)


# ================================================================= 02 field lines: direction + strength
def field_lines_scene(img, lt, c):
    W, Hh = img.size; Ly = _mag_layout(img)
    n, s = _poles(Ly)
    t_see, t_lines, t_dir, t_str = c.at("មិនអាចមើលឃើញ"), c.at("ខ្សែដែនម៉ាញេទិច"), c.at("ទិសដៅ"), c.at("កម្រិតខ្លាំងខ្សោយ")
    draw_filings(img, Ly, 99, alpha=1 - ease_io(seg(lt, t_lines - 0.4, t_lines + 0.8)))
    lines = field_lines(W, Hh, n, s, 18, 14.0)
    draw_lines(img, lines, k=ease_io(seg(lt, t_lines - 0.2, t_lines + 1.6)), arrows=ease_out(seg(lt, t_dir, t_dir + 0.5)))
    put_magnet(img, Ly["cx"], Ly["cy"], Ly["L"], Ly["h"])
    top = 130 if H(img) else 260
    A.pop_chip(img, A.chip("We can't see the field", DIM, 38), W / 2, top, lt, t_see)
    a = ease_out(seg(lt, t_lines, t_lines + 0.4)) * (1 - ease_out(seg(lt, t_dir - 0.2, t_dir + 0.2)))
    if a > 0:
        Q.put(img, A.chip("Magnetic field lines", FIELD, 42), W / 2, top + 80, alpha=a)
    if H(img):
        A.pop_chip(img, A.chip("Direction: N → S (outside)", GOLD, 36), W / 2 - 360, 1000, lt, t_dir)
        A.pop_chip(img, A.chip("Dense lines = strong field", GREEN, 36, "near the poles"), W / 2 + 360, 1000, lt, t_str)
    else:
        A.pop_chip(img, A.chip("Direction: N → S (outside)", GOLD, 38), W / 2, 1500, lt, t_dir)
        A.pop_chip(img, A.chip("Dense lines = strong field", GREEN, 38, "near the poles"), W / 2, 1610, lt, t_str)
    ka = ease_out(seg(lt, t_str, t_str + 0.5))
    if ka > 0:
        A.ring(img, n[0] - 24, n[1], 95, GREEN, ka, 4)
        A.ring(img, s[0] + 24, s[1], 95, GREEN, ka, 4)


# ================================================================= 03 straight wire: circular field (right-hand rule)
def _wire_layout(img):
    W, Hh = img.size
    if H(img):
        return dict(x=W * 0.42, top=70, bot=Hh - 60, py=600, rx=430, ry=120)
    return dict(x=W / 2, top=330, bot=1560, py=980, rx=400, ry=115)


def _plate(img, L, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    x, y, rx, ry = L["x"], L["py"], L["rx"] * 1.15, L["ry"] * 1.25
    g.polygon([(x - rx, y), (x - rx * 0.62, y - ry), (x + rx, y - ry), (x + rx * 0.62, y + ry)][::1], fill=(60, 80, 130, int(60 * alpha)))
    img.alpha_composite(lay)


def _compass(img, x, y, ang, alpha=1.0, size=34):
    lay = Image.new("RGBA", (size * 2 + 4, size * 2 + 4), (0, 0, 0, 0)); g = ImageDraw.Draw(lay); c = size + 2
    g.ellipse((2, 2, 2 * size + 2, 2 * size + 2), fill=(20, 26, 46, 230), outline=(170, 180, 200, 255), width=3)
    w = size * 0.28
    g.polygon([(c + size * 0.82, c), (c, c - w), (c, c + w)], fill=RED + (255,))           # red tip = N end of the needle
    g.polygon([(c - size * 0.82, c), (c, c - w), (c, c + w)], fill=(235, 238, 245, 255))
    Q.put(img, lay, x, y, alpha=alpha, rot=-math.degrees(ang))


def wire_current(img, lt, c):
    W, Hh = img.size; L = _wire_layout(img)
    t_not, t_I, t_around = c.at("មិនមែនមានតែមេដែកទេ"), c.at("ចរន្តអគ្គិសនីឆ្លងកាត់"), c.at("ជុំវិញខ្សែនោះ")
    on = ease_out(seg(lt, t_I, t_I + 0.5))
    x, py, rx, ry = L["x"], L["py"], L["rx"], L["ry"]
    wire_v(img, x, py, L["bot"])                                               # lower half (behind the plate)
    _plate(img, L, 1.0)
    # field rings: right-hand rule. Current flows DOWN (-y); B = (-sin t, cos t) in (x, depth): angle t grows = clockwise on screen
    grow = ease_out(seg(lt, t_I + 0.2, t_around + 0.6))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for j, f in enumerate((0.32, 0.52, 0.72, 0.92)):
        kk = seg(grow, j * 0.18, j * 0.18 + 0.5)
        if kk <= 0:
            continue
        a_r, b_r = rx * f, ry * f
        g.ellipse((x - a_r, py - b_r, x + a_r, py + b_r), outline=FIELD + (int(220 * kk * (1.1 - f * 0.4)),), width=3)
        for q in range(4):                                                     # arrowheads moving along +t
            t = (q / 4 * 2 * math.pi + lt * 0.9 * (1.2 - f)) % (2 * math.pi)
            px, py_ = x + a_r * math.cos(t), py + b_r * math.sin(t)
            tx, ty = -a_r * math.sin(t), b_r * math.cos(t); m = math.hypot(tx, ty); tx, ty = tx / m, ty / m
            Lh = 16
            g.polygon([(px + tx * Lh, py_ + ty * Lh), (px - ty * 8, py_ + tx * 8), (px + ty * 8, py_ - tx * 8)], fill=GOLD + (int(255 * kk),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4))); img.alpha_composite(lay)
    # compass needles on the plate: point "north" (right) before the current, then along the field
    for i in range(8):
        t = i / 8 * 2 * math.pi + 0.2
        cx_, cy_ = x + rx * 0.62 * math.cos(t), py + ry * 0.62 * math.sin(t)
        tang = math.atan2(ry * math.cos(t), -rx * math.sin(t))
        k = ease_io(seg(lt, t_I + 0.3 + i * 0.05, t_I + 1.1 + i * 0.05))
        d = (tang - 0 + math.pi) % (2 * math.pi) - math.pi
        _compass(img, cx_, cy_, 0 + d * k, size=28 if H(img) else 26)
    wire_v(img, x, L["top"], py, glow_k=0.35 * on)                             # upper half (in front)
    if on > 0:                                                                 # current: dashes moving down the wire
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        for q in range(14):
            yy = L["top"] + ((q / 14 + lt * 0.35) % 1) * (L["bot"] - L["top"])
            g.line((x, yy, x, yy + 26), fill=(255, 236, 150, int(240 * on)), width=6)
        img.alpha_composite(lay)
        ax = x + 70
        Q.put(img, Q.text("I ↓", 44, GOLD), ax, L["top"] + 120, alpha=on)
    if H(img):
        A.pop_chip(img, A.chip("Not only magnets…", DIM, 38), 1460, 170, lt, t_not)
        A.pop_chip(img, A.chip("Current in a wire", GOLD, 40), 1460, 300, lt, t_I)
        A.pop_chip(img, A.chip("→ circular magnetic field", FIELD, 40, "around the wire"), 1460, 430, lt, t_around)
        A.pop_chip(img, A.chip("Compass needles turn", RED, 32, "they follow the field"), 1460, 870, lt, t_I + 1.0)
    else:
        A.pop_chip(img, A.chip("Not only magnets…", DIM, 38), W / 2, 150, lt, t_not)
        A.pop_chip(img, A.chip("Current in a wire", GOLD, 40), W / 2, 240, lt, t_I)
        A.pop_chip(img, A.chip("→ circular magnetic field", FIELD, 40, "around the wire"), W / 2, 1660, lt, t_around)


# ================================================================= 04 electromagnet: coil + iron core
def _coil_layout(img):
    W, Hh = img.size
    if H(img):
        return dict(cx=W / 2, cy=520, len=560, ry=120, rx=34, n=7)
    return dict(cx=W / 2, cy=820, len=520, ry=115, rx=32, n=7)


def _loop_halves(img, L, i, k, front):
    """One coil turn as an ellipse; back half darker (behind the core), front half bright."""
    if k <= 0:
        return
    x0 = L["cx"] - L["len"] / 2 + L["len"] * (i + 0.5) / L["n"]
    rx, ry, cy = L["rx"], L["ry"], L["cy"]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    box = (x0 - rx, cy - ry, x0 + rx, cy + ry)
    if front:
        g.arc(box, -90, 90, fill=tuple(int(v * 1.0) for v in COPPER) + (int(255 * k),), width=12)
        g.arc(box, -80, 10, fill=(255, 200, 150, int(200 * k)), width=4)
    else:
        g.arc(box, 90, 270, fill=tuple(int(v * 0.55) for v in COPPER) + (int(255 * k),), width=12)
    img.alpha_composite(lay)


def _core(img, L, x_shift, alpha):
    if alpha <= 0.01:
        return
    w, h = L["len"] + 120, L["ry"] * 1.1
    grad = np.linspace(-1, 1, int(h))
    shade = 0.45 + 0.75 * np.clip(1 - (grad + 0.3) ** 2, 0, 1)
    col = np.clip(np.array(IRON, np.float32)[None, :] * shade[:, None], 0, 255)
    arr = np.repeat(col[:, None, :], int(w), axis=1)
    a = np.full(arr.shape[:2] + (1,), 255 * alpha, np.float32)
    spr = Image.fromarray(np.concatenate([arr, a], 2).astype(np.uint8), "RGBA")
    img.alpha_composite(spr, (int(L["cx"] - w / 2 + x_shift), int(L["cy"] - h / 2)))


def electromagnet(img, lt, c):
    W, Hh = img.size; L = _coil_layout(img)
    t_wind, t_join, t_em, t_core, t_str = (c.at("រុំខ្សែចម្លងជារបុំ"), c.at("រួមបញ្ចូលគ្នា"), c.at("មេដែកអគ្គិសនី"),
                                           c.at("ស្នូលដែក"), c.at("កាន់តែខ្លាំង"))
    n = (L["cx"] - L["len"] / 2 - 10, L["cy"]); s = (L["cx"] + L["len"] / 2 + 10, L["cy"])
    fk = ease_io(seg(lt, t_join - 0.3, t_join + 1.2))
    strong = ease_out(seg(lt, t_str - 0.3, t_str + 0.6))
    draw_lines(img, field_lines(W, Hh, n, s, 12, 30.0), k=fk, alpha=0.55 + 0.45 * strong, arrows=fk * 0.9)
    if strong > 0:
        draw_lines(img, field_lines(W, Hh, n, s, 22, 22.0), k=strong, alpha=0.7 * strong, width=2, glow=False)
    wk = [ease_out(seg(lt, t_wind + 0.2 * i, t_wind + 0.2 * i + 0.4)) for i in range(L["n"])]
    for i in range(L["n"]):
        _loop_halves(img, L, i, wk[i], front=False)
    ck = ease_io(seg(lt, t_core - 0.2, t_core + 1.0))
    _core(img, L, (1 - ck) * (W * 0.7), ck)
    for i in range(L["n"]):
        _loop_halves(img, L, i, wk[i], front=True)
    pa = ease_out(seg(lt, t_em - 0.2, t_em + 0.4))
    if pa > 0:
        Q.put(img, A.chip("N", RED, 38), n[0] - 120, n[1] - 90, alpha=pa)
        Q.put(img, A.chip("S", BLUE, 38), s[0] + 120, s[1] - 90, alpha=pa)
    # battery under the coil with leads to the two ends; current dots along the leads
    by = L["cy"] + L["ry"] + (150 if H(img) else 170)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    xa, xb = L["cx"] - L["len"] / 2 + L["len"] / L["n"] / 2, L["cx"] + L["len"] / 2 - L["len"] / L["n"] / 2
    on = wk[-1]
    g.line((xa, L["cy"] + L["ry"], xa, by, L["cx"] - 70, by), fill=COPPER + (int(230 * on),), width=6)
    g.line((xb, L["cy"] + L["ry"], xb, by, L["cx"] + 70, by), fill=COPPER + (int(230 * on),), width=6)
    g.rounded_rectangle((L["cx"] - 70, by - 34, L["cx"] + 70, by + 34), 10, fill=(40, 44, 58, int(255 * on)), outline=(150, 160, 180, int(255 * on)), width=3)
    g.rectangle((L["cx"] - 70, by - 34, L["cx"] - 30, by + 34), fill=(210, 120, 60, int(255 * on)))
    img.alpha_composite(lay)
    if on > 0.5:
        Q.put(img, Q.text("+", 34, INK), L["cx"] - 50, by, alpha=on)
        Q.put(img, Q.text("−", 34, INK), L["cx"] + 50, by, alpha=on)
    # nails jump to the N end once the core makes it strong
    fl = by + (110 if H(img) else 140)
    for i, (dx, dy, ang) in enumerate(NAILS[:4]):
        x0, y0 = n[0] - 60 + dx * 0.9, fl + dy * 0.3
        k = ease_io(seg(lt, t_str + 0.1 + 0.07 * i, t_str + 0.55 + 0.07 * i))
        tx, ty = n[0] - 120, n[1] + 30 + (i - 1.5) * 22
        Q.put(img, nail_sprite(130), x0 + (tx - x0) * k, y0 + (ty - y0) * k, rot=ang * (1 - k) + (i - 1.5) * 8 * k)
    if H(img):
        A.pop_chip(img, A.chip("Coil", COPPER, 40), L["cx"], 200, lt, t_wind)
        A.pop_chip(img, A.chip("Fields of the loops add up", FIELD, 38), L["cx"], 290, lt, t_join)
        A.pop_chip(img, A.chip("Electromagnet", GOLD, 44), 1560, 520, lt, t_em)
        A.pop_chip(img, A.chip("Iron core → stronger field", GREEN, 36), 1560, 640, lt, t_core)
    else:
        A.pop_chip(img, A.chip("Coil", COPPER, 40), W / 2, 250, lt, t_wind)
        A.pop_chip(img, A.chip("Fields of the loops add up", FIELD, 38), W / 2, 340, lt, t_join)
        A.pop_chip(img, A.chip("Electromagnet", GOLD, 44), W / 2, 1520, lt, t_em)
        A.pop_chip(img, A.chip("Iron core → stronger field", GREEN, 38), W / 2, 1620, lt, t_core)


# ================================================================= 05 applications: motor, relay, generator
def _motor(img, x, y, s, lt, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); A_ = int(255 * alpha)
    R = 120 * s
    g.ellipse((x - R, y - R, x + R, y + R), outline=(170, 176, 190, A_), width=int(10 * s))
    g.pieslice((x - R + 8, y - R + 8, x + R - 8, y + R - 8), 130, 230, fill=RED + (A_,))
    g.pieslice((x - R + 8, y - R + 8, x + R - 8, y + R - 8), -50, 50, fill=BLUE + (A_,))
    g.ellipse((x - R * 0.72, y - R * 0.72, x + R * 0.72, y + R * 0.72), fill=(18, 24, 44, A_))
    a = lt * 4.0
    for k in range(3):                                                        # 3-pole rotor
        t = a + k * 2 * math.pi / 3
        ex, ey = x + R * 0.55 * math.cos(t), y + R * 0.55 * math.sin(t)
        g.line((x, y, ex, ey), fill=(190, 196, 210, A_), width=int(12 * s))
        g.ellipse((ex - 24 * s, ey - 24 * s, ex + 24 * s, ey + 24 * s), fill=COPPER + (A_,))
    g.ellipse((x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s), fill=(230, 232, 240, A_))
    img.alpha_composite(lay)
    Q.put(img, Q.text("N", int(30 * s), INK), x - R * 0.86, y, alpha=alpha)
    Q.put(img, Q.text("S", int(30 * s), INK), x + R * 0.86, y, alpha=alpha)


def _relay(img, x, y, s, lt, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); A_ = int(255 * alpha)
    closed = (lt % 1.6) < 0.8
    cx0 = x - 70 * s
    g.rectangle((cx0 - 40 * s, y - 20 * s, cx0 + 40 * s, y + 90 * s), fill=IRON + (A_,))
    for k in range(7):
        yy = y - 10 * s + k * 14 * s
        g.line((cx0 - 46 * s, yy, cx0 + 46 * s, yy), fill=COPPER + (A_,), width=int(8 * s))
    px, py = x + 70 * s, y - 50 * s                                           # armature pivot
    ang = math.radians(8 if closed else -12)
    ex, ey = px - 170 * s * math.cos(ang), py - 170 * s * math.sin(ang) * -1
    g.line((px, py, ex, ey), fill=(200, 205, 220, A_), width=int(12 * s))
    g.ellipse((px - 10 * s, py - 10 * s, px + 10 * s, py + 10 * s), fill=(230, 232, 240, A_))
    cxs, cys = x + 110 * s, y - 90 * s                                       # contact
    g.line((px, py, px + 40 * s, cys + (0 if closed else -26 * s)), fill=(200, 205, 220, A_), width=int(8 * s))
    g.rectangle((cxs - 20 * s, cys - 6 * s, cxs + 20 * s, cys + 6 * s), fill=GOLD + (A_,))
    g.ellipse((x + 120 * s, y + 30 * s, x + 170 * s, y + 80 * s), fill=((255, 220, 120) if closed else (70, 66, 50)) + (A_,))
    img.alpha_composite(lay)
    if closed:
        Q.put(img, A.glow(int(50 * s), GOLD, 0.7), x + 145 * s, y + 55 * s, alpha=alpha)
        Q.put(img, Q.text("click", int(24 * s), GOLD, "Regular"), x + 120 * s, y - 130 * s, alpha=alpha)


def _generator(img, x, y, s, lt, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); A_ = int(255 * alpha)
    R = 110 * s
    g.arc((x - R, y - R, x + R, y + R), 200, 340, fill=COPPER + (A_,), width=int(26 * s))
    g.arc((x - R, y - R, x + R, y + R), 20, 160, fill=COPPER + (A_,), width=int(26 * s))
    img.alpha_composite(lay)
    a = lt * 3.2
    Q.put(img, magnet_sprite(int(150 * s), int(44 * s)), x, y, alpha=alpha, rot=-math.degrees(a))
    led = abs(math.sin(a))                                                     # output peaks twice per turn
    lx, ly = x + R + 70 * s, y
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    g.line((x + R * 0.9, y - R * 0.5, lx, ly - 30 * s), fill=COPPER + (A_,), width=int(5 * s))
    g.line((x + R * 0.9, y + R * 0.5, lx, ly + 30 * s), fill=COPPER + (A_,), width=int(5 * s))
    g.ellipse((lx - 26 * s, ly - 26 * s, lx + 26 * s, ly + 26 * s), fill=(int(90 + 160 * led), int(40 + 60 * led), 40, A_))
    img.alpha_composite(lay)
    Q.put(img, A.glow(int(60 * s), (255, 90, 60), 0.8), lx, ly, alpha=alpha * led)


def applications(img, lt, c):
    W, Hh = img.size
    t_rel, t_m, t_r, t_g, t_mech, t_back = (c.at("ទំនាក់ទំនងរវាងអគ្គិសនី"), c.at("ម៉ូទ័រ"), c.at("រ៉ឺឡេ"), c.at("ម៉ាស៊ីនភ្លើង"),
                                           c.at("ថាមពលមេកានិច"), c.at("ផ្ទុយមកវិញ"))
    items = [("DC motor", "electrical → mechanical", _motor, t_m, t_mech), ("Relay", "a coil moves a switch", _relay, t_r, t_r + 0.6),
             ("Generator", "mechanical → electrical", _generator, t_g, t_back)]
    A.pop_chip(img, A.chip("Electricity + Magnetism", GOLD, 44), W / 2, 110 if H(img) else 230, lt, t_rel)
    for j, (name, sub, fn, t0, t_sub) in enumerate(items):
        if H(img):
            x, y, cw, ch, s = W * (0.2 + 0.3 * j), 560, 520, 600, 1.0
            ox, oy, lx, ly = x, y - 40, x, y + 220
        else:
            x, y, cw, ch, s = W / 2, 560 + 440 * j, 940, 410, 1.1
            ox, oy, lx, ly = x - 210, y, x + 230, y - 40
        a = ease_out(seg(lt, t0 - 0.25, t0 + 0.3))
        if a <= 0:
            continue
        Q.put(img, card(cw, ch), x, y, alpha=a, scale=0.9 + 0.1 * a)
        fn(img, ox, oy, s, lt, a)
        Q.put(img, Q.text(name, 42 if H(img) else 40, INK), lx, ly, alpha=a)
        sa = ease_out(seg(lt, t_sub, t_sub + 0.4))
        Q.put(img, Q.text(sub, 30, GREEN if "→" in sub else DIM, "Regular"), lx, ly + 56, alpha=sa * a)


SCENES = {"hook_nails": hook_nails, "definition": definition, "field_lines": field_lines_scene, "wire_current": wire_current,
          "electromagnet": electromagnet, "applications": applications}

_CUE = {"hook_nails": ["ទាក់ទាញដែក", "ដោយមិនចាំបាច់ប៉ះផ្ទាល់"],
        "definition": ["ដែនម៉ាញេទិច", "ជុំវិញមេដែក", "បន្ទុកអគ្គិសនីដែលមានចលនា", "កម្លាំងម៉ាញេទិច"],
        "field_lines": ["ខ្សែដែនម៉ាញេទិច", "ទិសដៅ", "កម្រិតខ្លាំងខ្សោយ"],
        "wire_current": ["ចរន្តអគ្គិសនីឆ្លងកាត់", "ជុំវិញខ្សែនោះ"],
        "electromagnet": ["រុំខ្សែចម្លងជារបុំ", "រួមបញ្ចូលគ្នា", "មេដែកអគ្គិសនី", "ស្នូលដែក", "កាន់តែខ្លាំង"],
        "applications": ["ម៉ូទ័រ", "រ៉ឺឡេ", "ម៉ាស៊ីនភ្លើង", "ផ្ទុយមកវិញ"]}


def CUES(c):
    return [(c.at(p), "pop", -20) for p in _CUE.get(c["line"]["scene"], [])]
