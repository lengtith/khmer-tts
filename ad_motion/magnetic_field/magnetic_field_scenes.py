"""Magnetic Field lesson scenes (Arduino series, before the DC motor video), motion style 4 `lab`. fn(img, lt, dur), 16:9.

Everything is code-drawn on the lab workbench: fridge magnet + compass, bar magnet, iron filings, field lines traced
from a real dipole field (N -> S outside the magnet, S -> N inside, closed loops), like/unlike poles, a wire with circular
field rings (right-hand rule) + a top view with a compass, a coil (solenoid) electromagnet, reversing / switching off
the current, the Earth + uses tiles, recap + Seksaa Tech end card. Timing: cue(scene, phrase, dur) = when Dara says it.
Shared helpers (chips, heading) come from arduino_uno/au_scenes.py.
"""
import functools, json, math, pathlib, random, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN  # noqa: E402
import clean_theme as CT  # noqa: E402
from au_scenes import chip_at, heading  # noqa: E402

A = D / "assets"
MOTOR_PNG = A / "DC-Motor_crop.png"      # kit icon cropped to the motor (276 x 242), copy of dc_motor/assets

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
NRED, SBLUE = (205, 62, 72), (52, 104, 205)
FIELD = (130, 200, 255)
COPPER = (214, 128, 64)


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    speak = dur - (END_HOLD if scene == LINES[-1]["scene"] else 0.0)
    return lead + (speak - lead - PAD) * text.index(phrase) / len(text)


def label(img, xy, text, size=34, col=WHITE, a=1.0, f=None, anchor="mm", name=None):
    """Plain text label registered for the layout test."""
    if a <= 0:
        return
    f = f or font(size, "Medium")
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w = text_w(text, f)
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - size * 0.55, x + w, xy[1] + size * 0.55), name or ("lbl:" + text), a)


def panel(img, box, a=1.0, col=(70, 90, 90), fill=(8, 16, 18, 225)):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 20, fill=fill, outline=tuple(col) + (255,), width=3)
    paste_alpha(img, lay, (0, 0), a)


def over(lay, shape, box, fill, **kw):
    """Semi-transparent shape composited OVER what the layer already holds (ImageDraw on RGBA replaces pixels)."""
    t = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    getattr(ImageDraw.Draw(t), shape)(box, fill=fill, **kw)
    lay.alpha_composite(t)


def shadow(img, box, a=1.0, blur=18, alpha=170):
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse(box, fill=(0, 0, 0, alpha))
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(blur)), (0, 0), a)


# ================================================================ field-line tracing (real dipole field)
def _field(x, y, charges):
    bx = by = 0.0
    for cx, cy, q in charges:
        dx, dy = x - cx, y - cy
        r2 = dx * dx + dy * dy + 4.0
        f = q / (r2 * math.sqrt(r2))
        bx += f * dx
        by += f * dy
    return bx, by


@functools.lru_cache(maxsize=32)
def trace(charges, seeds, sink, sink_r, bound, step=5.0, maxn=2500):
    """Field lines from each seed along B (RK2) until they reach the sink or leave `bound`. -> ((pts, ended), ...)"""
    out = []
    for sx, sy in seeds:
        x, y, pts, ended = sx, sy, [(sx, sy)], False
        for _ in range(maxn):
            bx, by = _field(x, y, charges)
            n = math.hypot(bx, by) or 1e-12
            mx, my = x + bx / n * step / 2, y + by / n * step / 2
            bx, by = _field(mx, my, charges)
            n = math.hypot(bx, by) or 1e-12
            x, y = x + bx / n * step, y + by / n * step
            pts.append((x, y))
            if math.hypot(x - sink[0], y - sink[1]) < sink_r:
                pts.append(sink)
                ended = True
                break
            if not (bound[0] < x < bound[2] and bound[1] < y < bound[3]):
                break
        out.append((tuple(pts), ended))
    return tuple(out)


@functools.lru_cache(maxsize=16)
def dipole_lines(src, snk, half_w, n_side=7, spread=150, ext=(2100, 1000), mirror=True):
    """Outside field lines of a dipole: source pole `src` (N) -> sink `snk` (S). Lines that stay inside the body
    (|perpendicular offset| < half_w) are dropped (they run inside the magnet). Lines that leave the box are
    completed with their mirror image ending in S (a bar magnet's field is mirror-symmetric).
    -> tuple of polylines, each running N -> S."""
    ax, ay = snk[0] - src[0], snk[1] - src[1]
    L = math.hypot(ax, ay)
    ux, uy = ax / L, ay / L                       # unit N -> S
    cx, cy = (src[0] + snk[0]) / 2, (src[1] + snk[1]) / 2
    seeds = []
    for side in (1, -1):
        for i in range(n_side):
            ph = math.radians(12 + (spread - 12) * i / max(1, n_side - 1))   # angle from the outward axis
            ox, oy = -ux, -uy                       # outward from N
            c, s = math.cos(ph * side), math.sin(ph * side)
            dx, dy = ox * c - oy * s, ox * s + oy * c
            seeds.append((src[0] + dx * 6, src[1] + dy * 6))
    bound = (cx - ext[0], cy - ext[1], cx + ext[0], cy + ext[1])
    res = []
    for pts, ended in trace(((src[0], src[1], 1.0), (snk[0], snk[1], -1.0)), tuple(seeds), snk, 8.0, bound):
        off = max(abs((x - cx) * -uy + (y - cy) * ux) for x, y in pts)
        if off < half_w:
            continue
        if ended:
            res.append(pts)
        elif mirror:          # leaves the box: its mirror image (across the bisector, reversed) comes back into S
            res.append(pts)
            res.append(_mirror(pts, cx, cy, ux, uy))
    return tuple(res)


def _mirror(pts, cx, cy, ux, uy):
    m = []
    for x, y in reversed(pts):
        t = (x - cx) * ux + (y - cy) * uy
        m.append((x - 2 * t * ux, y - 2 * t * uy))
    return tuple(m)


def _cum(pts):
    c = [0.0]
    for i in range(len(pts) - 1):
        c.append(c[-1] + math.dist(pts[i], pts[i + 1]))
    return c


@functools.lru_cache(maxsize=256)
def _cum_c(pts):
    return tuple(_cum(pts))


def point_at(pts, u):
    """(x, y, dx, dy) at fraction u of the polyline length."""
    c = _cum_c(pts)
    s = c[-1] * clamp01(u)
    lo, hi = 0, len(c) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if c[m] <= s:
            lo = m
        else:
            hi = m
    sl = c[hi] - c[lo] or 1e-9
    f = (s - c[lo]) / sl
    (x0, y0), (x1, y1) = pts[lo], pts[hi]
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, (x1 - x0) / sl, (y1 - y0) / sl


def head(d, x, y, dx, dy, col, size=13):
    d.polygon([(x + dx * size, y + dy * size), (x - dx * size * 0.6 - dy * size * 0.7, y - dy * size * 0.6 + dx * size * 0.7),
               (x - dx * size * 0.6 + dy * size * 0.7, y - dy * size * 0.6 - dx * size * 0.7)], fill=col)


def draw_lines(img, lines, a=1.0, k=1.0, lt=0.0, arrows=1, flow=0.0, col=FIELD, w=3, rev=False, glow=0.6, clip=None):
    """Field lines drawn on to fraction k (from N), with `arrows` heads per line (moving if flow > 0).
    rev: the field points the other way (arrows S -> N along the same curves)."""
    if a <= 0 or k <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for pts in lines:
        c = _cum_c(pts)
        if k < 1:
            n = next((i for i, v in enumerate(c) if v >= c[-1] * k), len(pts) - 1)
            sub = pts[:max(2, n + 1)]
        else:
            sub = pts
        d.line(sub, fill=tuple(col) + (200,), width=w, joint="curve")
        for j in range(arrows):
            u = (j + 0.5) / arrows + (lt * flow) % 1.0 / arrows * (-1 if rev else 1)
            u = u % 1.0
            if u > k or u < 0.03 or u > 0.97:
                continue
            x, y, dx, dy = point_at(pts, u)
            if rev:
                dx, dy = -dx, -dy
            head(d, x, y, dx, dy, tuple(col) + (240,), 12 + w)
    if clip is not None:      # keep the lines inside a tile
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).rounded_rectangle(clip, 18, fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
    if glow > 0:
        T.bloom(img, lay, 6, glow * a)
    paste_alpha(img, lay, (0, 0), a)


# ================================================================ drawn objects
def bar(img, cx, cy, L=260, h=70, left="N", a=1.0, size=None, letters=True):
    """Bar magnet (horizontal): left half `left` pole, glossy, contact shadow. -> (n_xy, s_xy) charge points."""
    if a > 0:
        shadow(img, (cx - L, cy + h * 0.6, cx + L, cy + h * 1.5), a)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        lc, rc = (NRED, SBLUE) if left == "N" else (SBLUE, NRED)
        d.rounded_rectangle((cx - L, cy - h, cx + L, cy + h), 14, fill=lc + (255,))
        d.rounded_rectangle((cx, cy - h, cx + L, cy + h), 14, fill=rc + (255,))
        d.rectangle((cx, cy - h, cx + 16, cy + h), fill=rc + (255,))
        d.rectangle((cx - 16, cy - h, cx, cy + h), fill=lc + (255,))
        over(lay, "rounded_rectangle", (cx - L + 10, cy - h + 8, cx + L - 10, cy - h + 22), (255, 255, 255, 60), radius=7)
        d.line(((cx, cy - h), (cx, cy + h)), fill=(255, 255, 255, 90), width=2)
        paste_alpha(img, lay, (0, 0), a)
        if letters:
            f = font(size or int(h * 1.3))
            for x, t in ((cx - L / 2, left), (cx + L / 2, "S" if left == "N" else "N")):
                draw_text(img, (x, cy + 2), t, f, WHITE, a, anchor="mm")
    off = L - 28
    n = (cx - off, cy) if left == "N" else (cx + off, cy)
    s = (cx + off, cy) if left == "N" else (cx - off, cy)
    return n, s


def inside_arrows(img, cx, cy, L, left="N", a=1.0, rev=False):
    """Field inside the magnet: S -> N (closes the loops), dashed white."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    sgn = -1 if left == "N" else 1               # direction S -> N along x
    if rev:
        sgn = -sgn
    for yy in (cy - 56, cy + 56):
        for x in range(int(cx - L + 30), int(cx + L - 30), 30):
            d.line(((x, yy), (x + 16, yy)), fill=(255, 255, 255, 170), width=3)
        for xx in (cx - L * 0.06, cx + L * 0.94 - 40, cx - L * 0.94 + 40):
            head(d, xx, yy, sgn, 0, (255, 255, 255, 235), 11)
    paste_alpha(img, lay, (0, 0), a)


def compass(img, c, r, ang, a=1.0, marks=True, tilt=0.0):
    """Compass: bezel, dial, red N end of the needle at screen angle `ang` (degrees, 0 = up, clockwise)."""
    if a <= 0:
        return
    x, y = c
    shadow(img, (x - r * 0.95, y + r * 0.55, x + r * 0.95, y + r * 1.15), a, blur=max(6, r / 8))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 120, 70, 255))
    d.ellipse((x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9), fill=(236, 232, 220, 255))
    for i in range(36):
        t = math.radians(i * 10)
        r0 = r * (0.74 if i % 9 == 0 else 0.8)
        d.line(((x + r0 * math.sin(t), y - r0 * math.cos(t)), (x + r * 0.86 * math.sin(t), y - r * 0.86 * math.cos(t))),
               fill=(60, 60, 60, 255), width=max(1, int(r / 60)) + (1 if i % 9 == 0 else 0))
    th = math.radians(ang)
    ux, uy = math.sin(th), -math.cos(th)
    px, py = -uy, ux
    L, wdt = r * 0.66, r * 0.11
    d.polygon([(x + ux * L, y + uy * L), (x + px * wdt, y + py * wdt), (x - px * wdt, y - py * wdt)], fill=(215, 40, 45, 255))
    d.polygon([(x - ux * L, y - uy * L), (x + px * wdt, y + py * wdt), (x - px * wdt, y - py * wdt)], fill=(70, 80, 95, 255))
    d.ellipse((x - r * 0.07, y - r * 0.07, x + r * 0.07, y + r * 0.07), fill=(200, 200, 205, 255))
    over(lay, "ellipse", (x - r * 0.8, y - r * 0.8, x + r * 0.15, y - r * 0.25), (255, 255, 255, 30))   # glass glint
    d = ImageDraw.Draw(lay)
    paste_alpha(img, lay, (0, 0), a)
    if marks:
        draw_text(img, (x, y - r * 0.6), "N", font(max(12, int(r * 0.2))), (40, 40, 40), a, anchor="mm")


def paperclip(img, c, ang, a=1.0, s=1.0):
    if a <= 0:
        return
    w, h = int(96 * s), int(34 * s)
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 3, h + 3), h // 2, outline=(205, 210, 218, 255), width=max(2, int(5 * s)))
    d.rounded_rectangle((4 + w * 0.16, 4 + h * 0.26, w + 3 - w * 0.05, h + 3 - h * 0.26), h // 4,
                        outline=(205, 210, 218, 255), width=max(2, int(5 * s)))
    im = im.rotate(-ang, expand=True, resample=Image.BICUBIC)
    paste_alpha(img, im, (c[0] - im.width / 2, c[1] - im.height / 2), a)


def battery(img, c, plus_left=True, a=1.0, k_flip=None):
    """Horizontal cell; + / − marks (they cross-fade when k_flip goes 0 -> 1). -> (left_term, right_term)."""
    x, y = c
    lt_, rt_ = (x - 150, y), (x + 150, y)
    if a <= 0:
        return lt_, rt_
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 130, y - 46, x + 130, y + 46), 14, fill=(40, 44, 50, 255), outline=(120, 130, 140, 255), width=3)
    kp = 0.0 if k_flip is None else k_flip
    d.rectangle((x - 150, y - 16, x - 130, y + 16), fill=(190, 190, 196, 255))
    d.rectangle((x + 130, y - 16, x + 150, y + 16), fill=(190, 190, 196, 255))
    paste_alpha(img, lay, (0, 0), a)
    f = font(54)
    for kk, pl in ((1 - kp, plus_left), (kp, not plus_left)):
        if kk <= 0.01:
            continue
        draw_text(img, (x - 85, y - 2), "+" if pl else "−", f, NRED if pl else (150, 190, 255), a * kk, anchor="mm")
        draw_text(img, (x + 85, y - 2), "−" if pl else "+", f, (150, 190, 255) if pl else NRED, a * kk, anchor="mm")
    return lt_, rt_


def wire(img, pts, col=(184, 115, 51), a=1.0, w=8):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=(60, 40, 25, 255), width=w + 4, joint="curve")
    d.line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)


def dots(img, pts, lt, a=1.0, col=AMBER, speed=150, gap=60, r=6, rev=False):
    """Conventional-current dots moving along pts (pts[0] -> pts[-1]; rev: the other way)."""
    if a <= 0:
        return
    c = _cum(pts)
    L = c[-1]
    if L <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    s = (lt * speed) % gap
    while s < L:
        x, y, _, _ = point_at(tuple(pts), (L - s) / L if rev else s / L)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (255,))
        s += gap
    paste_alpha(img, lay, (0, 0), a)


@functools.lru_cache(maxsize=8)
def _glow_img(w, h, col):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((w * 0.12, h * 0.12, w * 0.88, h * 0.88), fill=tuple(col) + (120,))
    return im.filter(ImageFilter.GaussianBlur(min(w, h) * 0.11))


def soft_glow(img, c, w, h, a, col=CYAN):
    if a > 0:
        g = _glow_img(int(w), int(h), col)
        paste_alpha(img, g, (c[0] - w / 2, c[1] - h / 2), a)


def badge(img, xy, txt, col, a=1.0, size=64):
    """Round pole badge (N red / S blue)."""
    if a <= 0:
        return
    x, y = xy
    r = size * 0.72
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (255,), outline=(255, 255, 255, 200), width=3)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y + 2), txt, font(size), WHITE, a, anchor="mm")
    T.note((x - r, y - r, x + r, y + r), "badge:" + txt + str(int(x)), a)


# ================================================================ 00 hook: fridge magnet + compass, title
FRIDGE = (150, 70, 770, 1010)
HOOK_COMPASS = ((1330, 430), 190)


def fridge(img, a=1.0):
    x0, y0, x1, y1 = FRIDGE
    shadow(img, (x0 - 20, y1 - 40, x1 + 20, y1 + 40), a, blur=20)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for i in range(int(y1 - y0)):
        v = int(214 + 22 * math.exp(-((i / (y1 - y0) - 0.3) / 0.35) ** 2))
        d.line(((x0, y0 + i), (x1, y0 + i)), fill=(v, v, min(255, v + 4), 255))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(FRIDGE, 34, fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x1 - 70, 180, x1 - 46, 520), 12, fill=(170, 176, 186, 255))     # handle
    d.rounded_rectangle(FRIDGE, 34, outline=(150, 156, 164, 255), width=4)
    # note held by a magnet
    note = Image.new("RGBA", (280, 330), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rectangle((0, 0, 279, 329), fill=(250, 240, 200, 255))
    for i in range(7):
        nd.line(((28, 80 + i * 34), (250 - (i % 3) * 30, 80 + i * 34)), fill=(120, 130, 170, 255), width=4)
    note = note.rotate(-5, expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(note, (300, 300))
    for (cx, cy), r, col in (((450, 318), 40, (220, 50, 60)), ((265, 760), 34, (250, 190, 40)), ((560, 840), 30, (60, 170, 110))):
        over(lay, "ellipse", (cx - r + 4, cy - r + 8, cx + r + 4, cy + r + 8), (0, 0, 0, 70))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
        over(lay, "ellipse", (cx - r * 0.6, cy - r * 0.7, cx + r * 0.1, cy - r * 0.2), (255, 255, 255, 110))
    paste_alpha(img, lay, (0, 0), a)


def scene_hook(img, lt, dur):
    """Frame 0 is the full shot: fridge, magnets, compass and title all visible (no pop-in)."""
    fridge(img)
    t_f = cue("hook", "កម្លាំងមើលមិនឃើញ", dur)
    kf = ease_io(seg(lt, t_f, t_f + 1.0))
    pulse = 0.6 + 0.4 * math.sin(lt * 3.0)
    soft_glow(img, (450, 318), 300, 300, kf * pulse)
    (cx, cy), r = HOOK_COMPASS
    soft_glow(img, (cx, cy), r * 2.9, r * 2.9, kf * pulse * 0.8)
    wob = 7 * math.sin(lt * 1.9) * math.exp(-0.15 * lt) + 2 * math.sin(lt * 4.3)
    compass(img, (cx, cy), r, wob)
    chip_at(img, "មេដែកបិទទូទឹកកក", "Fridge magnet", (460, 160), 99, 0, size=32)
    CT.blur_in(img, (cx, 790), "ដែនម៉ាញេទិច", font(104), WHITE, 99, 0)
    CT.blur_in(img, (cx, 890), "Magnetic Field", font(48, "Medium"), CYAN, 99, 0)
    T.note((cx - 300, 720, cx + 300, 920), "title", 1)


# ================================================================ 01-03 bar magnet: field, filings, lines
BAR = (960, 560, 260, 70)


def bar_field_lines():
    cx, cy, L, h = BAR
    return dipole_lines((cx - L + 28, cy), (cx + L - 28, cy), h + 6, 8, 160)


def scene_field(img, lt, dur):
    cx, cy, L, h = BAR
    t_r = cue("field", "តំបន់ជុំវិញមេដែក", dur)
    t_i = cue("field", "យើងមើលមិនឃើញ", dur)
    t_e = cue("field", "ឥទ្ធិពលរបស់វា", dur)
    kg = ease_io(seg(lt, t_r, t_r + 1.2)) * (0.75 + 0.25 * math.sin(lt * 2.2))
    soft_glow(img, (cx, cy), 1300, 760, kg)
    # paper clips pulled to the poles once we "see its effect"
    ke = ease_io(seg(lt, t_e, t_e + 1.1))
    for (sx, sy, sa), (ex, ey, ea) in (((330, 330, 30), (cx - L - 46, cy - 18, 0)),
                                         ((1600, 330, -40), (cx + L + 46, cy - 22, 0)),
                                         ((1560, 800, 70), (cx + L + 46, cy + 24, 0))):
        paperclip(img, (sx + (ex - sx) * ke, sy + (ey - sy) * ke), sa + (ea - sa) * ke)
    bar(img, cx, cy, L, h)
    chip_at(img, "តំបន់ជុំវិញមេដែក", "The region around a magnet", (cx, 220), lt, t_r, size=36)
    chip_at(img, "មើលមិនឃើញ", "Invisible", (470, 900), lt, t_i, size=36)
    chip_at(img, "តែឃើញឥទ្ធិពលរបស់វា", "…but we see its effect", (1450, 960), lt, t_e, size=36)
    heading(img, "ដែនម៉ាញេទិច", "Magnetic field", lt)


@functools.lru_cache(maxsize=2)
def filings():
    """(x, y, x_jit, y_jit, ang0, ang_field, strength, t_off): 70 % along traced lines, 30 % scattered."""
    rnd = random.Random(7)
    cx, cy, L, h = BAR
    n_c, s_c = (cx - L + 28, cy), (cx + L - 28, cy)
    ch = ((n_c[0], n_c[1], 1.0), (s_c[0], s_c[1], -1.0))
    lines = dipole_lines(n_c, s_c, h + 6, 14, 165, mirror=True)
    pts = []
    for ln in lines:
        c = _cum(ln)
        s = 6.0
        while s < c[-1]:
            x, y, dx, dy = point_at(ln, s / c[-1])
            j = rnd.gauss(0, 5)
            pts.append((x - dy * j, y + dx * j))
            s += rnd.uniform(9, 17)
    for _ in range(900):
        pts.append((rnd.uniform(60, 1860), rnd.uniform(200, 1000)))
    out = []
    for x, y in pts:
        if abs(x - cx) < L + 6 and abs(y - cy) < h + 6:
            continue
        if not (20 < x < 1900 and 120 < y < 1060):
            continue
        bx, by = _field(x, y, ch)
        st = math.hypot(bx, by) * 2.6e4
        out.append((x, y, rnd.uniform(-40, 40), rnd.uniform(-60, -10), rnd.uniform(0, math.pi), math.atan2(by, bx),
                    clamp01(0.35 + st), rnd.uniform(0, 0.8)))
    return tuple(out)


def draw_filings(img, lt, t_in, t_al, a=1.0):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for x, y, jx, jy, a0, af, st, toff in filings():
        kin = ease_out(seg(lt, t_in + toff, t_in + toff + 0.5))
        if kin <= 0:
            continue
        kal = ease_io(seg(lt, t_al + toff * 0.6, t_al + toff * 0.6 + 1.0))
        da = (af - a0 + math.pi / 2) % math.pi - math.pi / 2       # filings have no head: align mod 180°
        an = a0 + da * kal
        px, py = x + jx * (1 - kal) * 0.4, y + jy * (1 - kin) + jx * 0 * kal
        ln = 7
        g = int(140 + 90 * st)
        d.line(((px - math.cos(an) * ln, py - math.sin(an) * ln), (px + math.cos(an) * ln, py + math.sin(an) * ln)),
               fill=(g, g, min(255, g + 10), int(255 * kin * (0.55 + 0.45 * st))), width=3)
    paste_alpha(img, lay, (0, 0), a)


def scene_filings(img, lt, dur):
    cx, cy, L, h = BAR
    t_s = cue("filings", "រោយកម្ទេចដែក", dur)
    t_a = cue("filings", "តម្រៀបខ្លួន", dur)
    t_l = cue("filings", "ខ្សែទាំងនេះ", dur)
    draw_filings(img, lt, max(0.0, t_s - 0.2), t_a)
    kl = ease_io(seg(lt, t_l, t_l + 1.2))
    draw_lines(img, bar_field_lines(), 0.55 * kl, kl, lt, arrows=0, glow=0.4)
    bar(img, cx, cy, L, h)
    chip_at(img, "ខ្សែដែនម៉ាញេទិច", "Magnetic field lines", (cx, 960), lt, t_l, size=38)
    heading(img, "កម្ទេចដែក", "Iron filings", lt)


def scene_lines(img, lt, dur):
    cx, cy, L, h = BAR
    t_n = cue("lines", "ចេញពីប៉ូលខាងជើង", dur)
    t_s = cue("lines", "ចូលទៅប៉ូលខាងត្បូង", dur)
    t_d = cue("lines", "ជិតគ្នាខ្លាំង", dur)
    t_w = cue("lines", "ក៏ខ្លាំងដែរ", dur)
    draw_filings(img, lt + 99, -99, -99, 1 - ease_io(seg(lt, 0.0, 1.0)))     # filings give way to the lines
    k = ease_io(seg(lt, 0.0, max(0.8, t_s)))
    draw_lines(img, bar_field_lines(), 1.0, k, lt, arrows=2, flow=0.22 * ease_io(seg(lt, t_n, t_n + 0.5)))
    bar(img, cx, cy, L, h)
    inside_arrows(img, cx, cy, L, "N", ease_io(seg(lt, t_s + 0.4, t_s + 1.0)))
    chip_at(img, "ចេញពីប៉ូលខាងជើង", "Out of the North pole", (330, 860), lt, t_n, size=32)
    chip_at(img, "ចូលប៉ូលខាងត្បូង", "Into the South pole", (1590, 860), lt, t_s, size=32)
    kd = ease_out(seg(lt, t_d, t_d + 0.5))
    if kd > 0:
        for x in (cx - L - 10, cx + L + 10):
            T.pin_ring(img, (x, cy), lt, t_d, col=AMBER, r=90)
    chip_at(img, "ខ្សែជិតគ្នា = ដែនខ្លាំង", "Lines close together = strong field", (cx, 980), lt, t_d + 0.2, size=34)
    chip_at(img, "ខ្សែឆ្ងាយគ្នា = ដែនខ្សោយ", "Lines far apart = weak field", (1550, 215), lt, t_w, size=30)
    heading(img, "ខ្សែដែនម៉ាញេទិច", "Magnetic field lines", lt)


# ================================================================ 04 poles: like repel, unlike attract
def scene_poles(img, lt, dur):
    t_l = cue("poles", "ប៉ូលដូចគ្នា", dur)
    t_u = cue("poles", "ប៉ូលខុសគ្នា", dur)
    L, h, xc = 170, 56, 760
    # row 1: N facing N -> pushed apart
    k1 = ease_out(seg(lt, t_l + 0.2, t_l + 1.2))
    g1 = 40 + 230 * k1 + 6 * math.sin(lt * 9) * k1 * (1 - k1)
    y1 = 400
    bar(img, xc - g1 / 2 - L, y1, L, h, left="S", size=60)
    bar(img, xc + g1 / 2 + L, y1, L, h, left="N", size=60)
    ka = ease_out(seg(lt, t_l + 0.3, t_l + 0.8))
    T.arrow(img, (xc - g1 / 2 - 2 * L - 20, y1), (xc - g1 / 2 - 2 * L - 130, y1), ka, AMBER, 7, 24)
    T.arrow(img, (xc + g1 / 2 + 2 * L + 20, y1), (xc + g1 / 2 + 2 * L + 130, y1), ka, AMBER, 7, 24)
    chip_at(img, "ប៉ូលដូចគ្នា រុញចេញ", "Like poles repel", (1600, y1), lt, t_l, size=38)
    # row 2: N facing S -> pulled together
    k2 = ease_io(seg(lt, t_u + 0.2, t_u + 1.2))
    g2 = 300 - 294 * k2
    y2 = 760
    bar(img, xc - g2 / 2 - L, y2, L, h, left="S", size=60)
    bar(img, xc + g2 / 2 + L, y2, L, h, left="S", size=60)
    kb = ease_out(seg(lt, t_u, t_u + 0.4)) * (1 - ease_io(seg(lt, t_u + 1.0, t_u + 1.3)))
    T.arrow(img, (xc - g2 / 2 - 2 * L - 150, y2), (xc - g2 / 2 - 2 * L - 30, y2), kb, GREEN, 7, 24)
    T.arrow(img, (xc + g2 / 2 + 2 * L + 150, y2), (xc + g2 / 2 + 2 * L + 30, y2), kb, GREEN, 7, 24)
    kc = ease_out(seg(lt, t_u + 1.1, t_u + 1.4))
    if kc > 0:
        T.pin_ring(img, (xc, y2), lt, t_u + 1.1, col=GREEN, r=40)
    chip_at(img, "ប៉ូលខុសគ្នា ទាញចូល", "Opposite poles attract", (1600, y2), lt, t_u, size=38)
    heading(img, "ច្បាប់នៃប៉ូល", "The rule of poles", lt)


# ================================================================ 05 wire: circular field (right-hand rule)
WX, WY0, WY1 = 560, 200, 940          # vertical wire, current flows UP (conventional)
RING_Y = (420, 730)
RING_R = (95, 165, 235)
SQ = 0.3                               # ellipse squash: horizontal rings seen from slightly above
TOP = (1030, 200, 1830, 900)           # top-view panel
TC = (1430, 470)                       # wire in the top view (current towards the viewer)


def ring(img, cy, r, lt, a, front, rev=False):
    """Half of a horizontal field ring around the wire. Current up -> field counter-clockwise seen from above:
    the near (front, lower) half of the ellipse points right, the far half left. rev = current down."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    rng = range(0, 181, 6) if front else range(180, 361, 6)
    pts = [(WX + r * math.cos(math.radians(t)), cy + r * SQ * math.sin(math.radians(t))) for t in rng]
    d.line(pts, fill=FIELD + (230 if front else 120,), width=4 if front else 3, joint="curve")
    for j in range(2):
        ph = (j * 90 + 45 + (lt * 40) * (1 if rev else -1)) % 180     # current up: angle decreases (front -> right)
        t = math.radians(ph if front else ph + 180)
        x, y = WX + r * math.cos(t), cy + r * SQ * math.sin(t)
        dx, dy = (r * math.sin(t), -r * SQ * math.cos(t))          # d/dt with t decreasing
        if rev:
            dx, dy = -dx, -dy
        n = math.hypot(dx, dy) or 1
        head(d, x, y, dx / n, dy / n, FIELD + (240 if front else 140,), 15)
    paste_alpha(img, lay, (0, 0), a)


def top_view(img, lt, k_i, needle, a=1.0):
    """View from above: current comes towards us (⊙), field circles counter-clockwise, compass below the wire."""
    if a <= 0:
        return
    panel(img, TOP, a)
    x, y = TC
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for r in (95, 255):
        d.ellipse((x - r, y - r, x + r, y + r), outline=FIELD + (int(220 * k_i),), width=4)
        for j in range(3):
            t = math.radians(j * 120 - lt * 40)       # counter-clockwise on screen (y down): angle decreasing
            px, py = x + r * math.cos(t), y + r * math.sin(t)
            head(d, px, py, math.sin(t), -math.cos(t), FIELD + (int(240 * k_i),), 15)
    d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=COPPER + (255,), outline=(60, 40, 25, 255), width=4)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(40, 25, 15, 255))
    paste_alpha(img, lay, (0, 0), a)
    compass(img, (x, y + 172), 74, needle, a, marks=False)
    # north marker (top right of the panel)
    T.arrow(img, (TOP[2] - 60, TOP[1] + 170), (TOP[2] - 60, TOP[1] + 80), a, MUTED, 4, 16)
    label(img, (TOP[2] - 60, TOP[1] + 200), "N", 30, MUTED, a, f=font(30), name="northmark")


def scene_wire(img, lt, dur):
    t_i = cue("wire", "ចរន្តអគ្គិសនីឆ្លងកាត់", dur)
    t_r = cue("wire", "ជារង្វង់", dur)
    t_c = cue("wire", "ត្រីវិស័យ", dur)
    t_on = t_i + 0.3
    k_i = ease_io(seg(lt, t_on, t_on + 0.6))
    k_r = ease_io(seg(lt, t_r - 0.4, t_r + 0.8))
    for cy in RING_Y:
        for r in RING_R:
            ring(img, cy, r, lt, k_r, front=False)
    wire(img, [(WX, WY0), (WX, WY1)], w=14)
    if k_i > 0:
        dots(img, [(WX, WY1), (WX, WY0)], lt, k_i)
        T.arrow(img, (WX + 44, 330), (WX + 44, 230), k_i, AMBER, 7, 24)
        label(img, (WX + 86, 280), "I", 48, AMBER, k_i, f=font(48), name="I")
    for cy in RING_Y:
        for r in RING_R:
            ring(img, cy, r, lt, k_r, front=True)
    chip_at(img, "ចរន្តអគ្គិសនី", "Current", (WX - 260, 300), lt, t_i, size=34)
    chip_at(img, "ដែនម៉ាញេទិចជារង្វង់", "Circular magnetic field", (WX, 1000), lt, t_r, size=34)
    # top view: needle points North until the current flows, then swings to the field (right), with a small overshoot
    kv = ease_out(seg(lt, max(0.3, t_i - 0.6), t_i))
    sw = seg(lt, t_c, t_c + 2.4)
    needle = 0.0 if sw <= 0 else 82 * (1 - math.exp(-4 * sw) * math.cos(9 * sw))
    top_view(img, lt, max(k_r, k_i * 0.6), needle, kv)
    chip_at(img, "មើលពីលើ", "Top view (current towards you)", (TOP[0] + 230, TOP[1]), lt, max(0.3, t_i - 0.6), size=26)
    chip_at(img, "ត្រីវិស័យងាក", "The compass turns", (TC[0], TOP[3] - 40), lt, t_c, size=32)
    heading(img, "ចរន្តបង្កើតដែនម៉ាញេទិច", "Current makes a magnetic field", lt)


# ================================================================ 06-07 coil (solenoid) electromagnet
CX0, CX1, CCY, CRY, CRX = 560, 1160, 470, 115, 30
TURNS = 8
BAT = (860, 905)


def helix_pts(n=None):
    """Helix (t = 0..TURNS), current from t = 0 (left) to t = TURNS (right). (Y, Z) = (-cos θ, -sin θ): the
    current circulates counter-clockwise about +x, so the magnetic moment (N) points RIGHT. Front (Z > 0) = current DOWN."""
    n = n or TURNS * 48
    out = []
    pitch = (CX1 - CX0) / TURNS
    for i in range(n + 1):
        t = TURNS * i / n
        th = 2 * math.pi * t
        z = -math.sin(th)
        x = CX0 + pitch * t + CRX * z
        y = CCY + CRY * math.cos(th)            # screen y down: Y_up = -cos θ  ->  y = cy + ry cos θ
        out.append((x, y, z))
    return out


def coil_body(img, lt, k_i, rev=False, a=1.0, front=False):
    """Back (dim) or front (bright) half of the winding, with current dots on the front segments."""
    if a <= 0:
        return
    pts = helix_pts()
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    run = []
    for x, y, z in pts:
        if (z > 0) == front:
            run.append((x, y))
        else:
            if len(run) > 1:
                d.line(run, fill=(60, 40, 25, 255), width=14, joint="curve")
                d.line(run, fill=(COPPER if front else (130, 80, 45)) + (255,), width=10, joint="curve")
            run = []
    if len(run) > 1:
        d.line(run, fill=(60, 40, 25, 255), width=14, joint="curve")
        d.line(run, fill=(COPPER if front else (130, 80, 45)) + (255,), width=10, joint="curve")
    paste_alpha(img, lay, (0, 0), a)
    if front and k_i > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        n = len(pts) - 1
        ph = (lt * 2.0) % 1.0
        ph = 1 - ph if rev else ph                 # dots move along the current
        for j in range(TURNS * 6):
            idx = int(clamp01((j + ph) / 6 / TURNS) * n)
            x, y, z = pts[idx]
            if z > 0.15:
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=AMBER + (255,))
        paste_alpha(img, lay, (0, 0), a * k_i)


def coil_leads(img, lt, k_i, rev=False, a=1.0, k_flip=None, plus_left=True, sw_open=0.0):
    """Leads from both coil ends down to the cell; switch on the right lead. Conventional current leaves +."""
    pts = helix_pts()
    (x0, y0, _), (x1, y1, _) = pts[0], pts[-1]
    bl, br = battery(img, BAT, plus_left, a, k_flip)
    left = [(x0, y0), (x0, y0 + 60), (x0 - 60, y0 + 100), (x0 - 60, BAT[1]), bl]
    sw_a, sw_b = (x1 + 60, BAT[1] - 120), (x1 + 60, BAT[1] - 40)
    right_top = [(x1, y1), (x1, y1 + 60), (x1 + 60, y1 + 100), sw_a]
    right_bot = [sw_b, (x1 + 60, BAT[1]), br]
    for p in (left, right_top, right_bot):
        wire(img, p, a=a)
    # knife switch between sw_a and sw_b
    ang = math.radians(-35 * clamp01(sw_open))
    L = 80
    tip = (sw_b[0] + L * math.sin(ang), sw_b[1] - L * math.cos(ang))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((sw_b, tip), fill=(200, 205, 212, 255), width=9)
    for p in (sw_a, sw_b):
        d.ellipse((p[0] - 10, p[1] - 10, p[0] + 10, p[1] + 10), fill=(90, 96, 104, 255), outline=(200, 205, 212, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)
    if k_i > 0:
        circuit_in = left[::-1]                        # + (left) -> coil start
        circuit_out = right_top + right_bot            # coil end -> − (right)
        if not rev:
            dots(img, circuit_in, lt, k_i * a)
            dots(img, circuit_out, lt, k_i * a)
        else:                                          # + on the right now: current goes the other way round
            dots(img, circuit_out, lt, k_i * a, rev=True)
            dots(img, circuit_in, lt, k_i * a, rev=True)


COIL_DY = (-106, -84, -30, 30, 84, 106)


@functools.lru_cache(maxsize=2)
def coil_lines():
    """Outside field of the solenoid (N at the right end: current DOWN on the front). A solenoid's outside field =
    two uniformly charged end discs (+ at N, − at S). Lines start at the N face and end on the S face; lines that
    leave the box come back mirrored. Inside (INNER) they run straight S -> N at the same heights: closed loops."""
    ys = [CCY + CRY * (-0.9 + 1.8 * i / 8) for i in range(9)]
    ch = tuple((CX1, y, 1 / 9) for y in ys) + tuple((CX0, y, -1 / 9) for y in ys)
    cx = (CX0 + CX1) / 2
    out = []
    for dy in COIL_DY:
        x, y, pts, ended = CX1 + 14, CCY + dy, [(CX1 + 14, CCY + dy)], False
        for _ in range(3000):
            bx, by = _field(x, y, ch)
            n = math.hypot(bx, by) or 1e-12
            mx, my = x + bx / n * 2.5, y + by / n * 2.5
            bx, by = _field(mx, my, ch)
            n = math.hypot(bx, by) or 1e-12
            x, y = x + bx / n * 5, y + by / n * 5
            pts.append((x, y))
            if x <= CX0 - 14 and abs(y - CCY) <= CRY:
                ended = True
                break
            if not (CX0 - 900 < x < CX1 + 900 and CCY - 700 < y < CCY + 700):
                break
        pts = tuple(pts)
        if ended:
            out.append(pts)
        else:
            out += [pts, _mirror(pts, cx, CCY, -1.0, 0.0)]
    return tuple(out)


INNER = tuple(((CX0 - 14, CCY + dy), (CX1 + 14, CCY + dy)) for dy in COIL_DY)   # S -> N inside the coil


def coil_field(img, lt, k, rev=False, a=1.0, flow=0.25):
    if k <= 0 or a <= 0:
        return
    draw_lines(img, coil_lines(), a, k, lt, arrows=2, flow=flow, rev=rev)
    draw_lines(img, INNER, a * 0.9, k, lt, arrows=2, flow=flow, rev=rev, glow=0.3)


def pole_badges(img, a, swapped=0.0):
    """N at the right end for the first current direction; swapped (0..1) cross-fades to N on the left."""
    yl, xl, xr = CCY, CX0 - 120, CX1 + 120
    for kk, (lt_, rt_) in ((1 - swapped, ("S", "N")), (swapped, ("N", "S"))):
        if kk > 0.02:
            badge(img, (xl, yl), lt_, NRED if lt_ == "N" else SBLUE, a * kk, 60)
            badge(img, (xr, yl), rt_, NRED if rt_ == "N" else SBLUE, a * kk, 60)


def scene_coil(img, lt, dur):
    t_w = cue("coil", "រុំខ្សែភ្លើង", dur)
    t_a = cue("coil", "បូកបញ្ចូលគ្នា", dur)
    t_e = cue("coil", "មេដែកអគ្គិសនី", dur)
    t_p = cue("coil", "ប៉ូលខាងជើង", dur)
    kw = ease_out(seg(lt, 0.0, max(0.6, t_w + 0.4)))
    coil_body(img, lt, 1.0, a=kw)
    k_f = ease_io(seg(lt, t_a - 0.3, t_a + 1.4))
    coil_field(img, lt, k_f)
    coil_body(img, lt, 1.0, a=kw, front=True)
    coil_leads(img, lt, 1.0)
    pole_badges(img, ease_out(seg(lt, t_p - 0.2, t_p + 0.3)))
    chip_at(img, "ដែនបូកបញ្ចូលគ្នា", "The fields add up", (1580, 250), lt, t_a, size=34)
    chip_at(img, "មេដែកអគ្គិសនី", "Electromagnet", (1580, 760), lt, t_e, size=40)
    heading(img, "របុំខ្សែភ្លើង", "Wire coil (solenoid)", lt)


def scene_flip(img, lt, dur):
    t_r = cue("flip", "ប្តូរទិសដៅចរន្ត", dur)
    t_o = cue("flip", "ផ្តាច់ចរន្ត", dur)
    t_g = cue("flip", "បាត់ទៅវិញ", dur)
    t_sw = t_r + 0.4
    k_sw = ease_io(seg(lt, t_sw, t_sw + 0.6))
    rev = lt >= t_sw + 0.3
    k_off = ease_io(seg(lt, t_o + 0.2, t_o + 0.6))
    k_i = (1 - ease_io(seg(lt, t_sw - 0.1, t_sw + 0.3)) + ease_io(seg(lt, t_sw + 0.3, t_sw + 0.7))) * (1 - k_off)
    k_i = clamp01(k_i)
    k_fld = 1 - ease_io(seg(lt, t_o + 0.4, t_g + 0.6))
    flip_dip = 1 - 0.8 * (ease_io(seg(lt, t_sw - 0.1, t_sw + 0.3)) - ease_io(seg(lt, t_sw + 0.3, t_sw + 0.8)))
    coil_body(img, lt, 1.0)
    coil_field(img, lt, 1.0, rev=rev, a=k_fld * flip_dip)
    coil_body(img, lt, k_i, rev=rev, front=True)
    coil_leads(img, lt, k_i, rev=rev, k_flip=k_sw, sw_open=k_off)
    pole_badges(img, k_fld, k_sw)
    chip_at(img, "ប្តូរទិសចរន្ត → ប៉ូលប្តូរ", "Reverse the current → the poles swap", (1520, 250), lt, t_r + 0.6, size=32)
    chip_at(img, "ផ្តាច់ចរន្ត → ដែនបាត់", "Switch off → no magnetic field", (1560, 760), lt, t_o + 0.3, size=32)
    heading(img, "ប្តូរ និងផ្តាច់ចរន្ត", "Reverse / switch off", lt)


# ================================================================ 08 uses: Earth + 4 tiles
EARTH = (700, 560, 225)


@functools.lru_cache(maxsize=4)
def earth_lines(cx, cy, R):
    """Earth's field outside: lines leave the southern hemisphere and enter the northern one (a compass N end
    points north). Source below the centre, sink above it."""
    return dipole_lines((cx, cy + R * 0.3), (cx, cy - R * 0.3), R * 1.02, 12, 168, ext=(R * 4.5, R * 4.5), mirror=False)


def earth(img, cx, cy, R, lt, a=1.0, k_lines=1.0, flow=0.0, w=3, clip=None):
    if a <= 0:
        return
    draw_lines(img, earth_lines(cx, cy, R), a, k_lines, lt, arrows=1, flow=flow, w=w, glow=0.4, clip=clip)
    shadow(img, (cx - R, cy + R * 0.85, cx + R, cy + R * 1.2), a, blur=max(8, R / 10), alpha=120)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(40, 110, 200, 255))
    rnd = random.Random(3)
    for _ in range(7):
        u, v = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.65, 0.65)
        rx, ry = rnd.uniform(0.12, 0.32) * R, rnd.uniform(0.1, 0.26) * R
        d.ellipse((cx + u * R - rx, cy + v * R - ry, cx + u * R + rx, cy + v * R + ry), fill=(70, 160, 90, 255))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    al = np.minimum(np.asarray(lay.split()[3]), np.asarray(m))
    lay.putalpha(Image.fromarray(al))
    d = ImageDraw.Draw(lay)
    over(lay, "ellipse", (cx - R * 0.7, cy - R * 0.8, cx + R * 0.0, cy - R * 0.2), (255, 255, 255, 40))
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(150, 200, 255, 255), width=max(2, int(R / 60)))
    d.line(((cx, cy - R - R * 0.18), (cx, cy - R + 4)), fill=(255, 255, 255, 230), width=max(2, int(R / 50)))
    paste_alpha(img, lay, (0, 0), a)


def speaker(img, box, lt, a=1.0):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2 - 40, (y0 + y1) / 2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 120, cy - 150, cx + 120, cy + 150), 18, fill=(36, 38, 44, 255), outline=(110, 116, 126, 255), width=3)
    v = 1 + 0.03 * math.sin(lt * 26)
    for r, col in ((95, (70, 74, 82)), (78 * v, (50, 52, 58)), (40 * v, (90, 94, 102)), (20, (140, 146, 156))):
        d.ellipse((cx - r, cy + 20 - r, cx + r, cy + 20 + r), fill=col + (255,))
    d.ellipse((cx - 26, cy - 118, cx + 26, cy - 66), fill=(70, 74, 82, 255))
    for j in range(3):
        p = ((lt * 0.9 + j / 3) % 1.0)
        r = 120 + 90 * p
        d.arc((cx + 20 - r, cy + 20 - r, cx + 20 + r, cy + 20 + r), -35, 35, fill=CYAN + (int(220 * (1 - p)),), width=5)
    paste_alpha(img, lay, (0, 0), a)


def crane(img, box, lt, a=1.0):
    x0, y0, x1, y1 = box
    cyc = (lt % 4.0) / 4.0
    lift = ease_io(seg(cyc, 0.15, 0.45)) - ease_io(seg(cyc, 0.75, 0.95))
    on = 0.1 < cyc < 0.8
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    gx = x0 + 40
    d.line(((gx + 20, y1 - 20), (gx + 20, y0 + 30)), fill=(240, 180, 40, 255), width=14)        # mast
    d.line(((gx + 20, y0 + 36), (x1 - 40, y0 + 36)), fill=(240, 180, 40, 255), width=12)        # boom
    hx = x1 - 110
    my = y1 - 120 - 150 * lift
    d.line(((hx, y0 + 40), (hx, my - 26)), fill=(180, 184, 190, 255), width=4)
    d.rounded_rectangle((hx - 62, my - 26, hx + 62, my + 6), 10, fill=(70, 74, 82, 255), outline=(150, 156, 166, 255), width=3)
    rnd = random.Random(5)
    for i in range(9):
        px, py = hx + rnd.uniform(-70, 70), y1 - 40 - rnd.uniform(0, 30)
        if on and i < 6 and lift > 0.02:
            px, py = hx - 54 + i * 21, my + 18 + (i % 2) * 10
        pw, ph = rnd.uniform(14, 26), rnd.uniform(8, 14)
        d.polygon([(px - pw, py), (px - pw * 0.3, py - ph), (px + pw, py - ph * 0.4), (px + pw * 0.6, py + ph)],
                  fill=(120 + i * 6, 110 + i * 4, 104, 255))
    paste_alpha(img, lay, (0, 0), a)
    if on:
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((hx - 70, my - 10, hx + 70, my + 40), fill=CYAN + (110,))
        paste_alpha(img, g.filter(ImageFilter.GaussianBlur(14)), (0, 0), a)


TILES = [("ផែនដី និងត្រីវិស័យ", "Earth & compass", "ផែនដី"),
         ("ឧបករណ៍បំពងសំឡេង", "Speaker", "ឧបករណ៍បំពងសំឡេង"),
         ("ស្ទូចមេដែក", "Magnet crane", "ស្ទូចមេដែក"),
         ("ម៉ូទ័រអគ្គិសនី", "Electric motor", "ម៉ូទ័រអគ្គិសនី")]


def tile_box(i):
    w, gap, x0 = 400, 30, (1920 - (4 * 400 + 3 * 30)) / 2
    return (x0 + i * (w + gap), 210, x0 + i * (w + gap) + w, 800)


def scene_uses(img, lt, dur):
    t_c = cue("uses", "ម្ជុលត្រីវិស័យ", dur)
    t_t = cue("uses", "ឧបករណ៍ជាច្រើន", dur)
    k_t = ease_io(seg(lt, t_t - 0.9, t_t - 0.1))
    a1 = 1 - k_t
    if a1 > 0:                                 # Earth, big
        cx, cy, R = EARTH
        earth(img, cx, cy, R, lt, a1, ease_io(seg(lt, 0.2, 1.6)), flow=0.15)
        label(img, (cx + 64, cy - R - 26), "North", 30, WHITE, a1, name="north")
        kc = ease_out(seg(lt, t_c - 0.3, t_c + 0.3))
        sw = seg(lt, t_c, t_c + 2.0)
        needle = 50 * math.exp(-3.5 * sw) * math.cos(8 * sw) if sw > 0 else 50
        compass(img, (1450, 540), 160, needle, a1 * kc)
        if kc * a1 > 0:
            T.arrow(img, (1450, 340), (1450, 260), a1 * kc, AMBER, 6, 20)
        chip_at(img, "ម្ជុលចង្អុលទៅខាងជើង", "The needle points North", (1450, 800), lt, t_c + 0.4, a1, size=34)
        chip_at(img, "ផែនដីក៏ជាមេដែកដែរ", "Earth has a magnetic field", (cx, 960), lt, 0.6, a1, size=34)
    if k_t > 0:
        for i, (kh, en, ph) in enumerate(TILES):
            t0 = t_t - 0.6 if i == 0 else cue("uses", ph, dur)
            k = ease_out(seg(lt, t0, t0 + 0.5)) * k_t
            if k <= 0:
                continue
            b = tile_box(i)
            panel(img, b, k, col=CYAN if i else (70, 90, 90))
            cx, cy = (b[0] + b[2]) / 2, b[1] + 230
            if i == 0:
                earth(img, cx, cy - 20, 78, lt, k, 1.0, flow=0.15, w=2, clip=(b[0] + 4, b[1] + 4, b[2] - 4, b[3] - 140))
                compass(img, (b[2] - 62, b[1] + 380), 44, 0, k, marks=False)
            elif i == 1:
                speaker(img, (b[0], b[1] + 50, b[2], b[1] + 420), lt, k)
            elif i == 2:
                crane(img, (b[0] + 20, b[1] + 30, b[2] - 20, b[1] + 440), lt, k)
            else:
                T.part(img, MOTOR_PNG, cx, cy, 250, lt, t0, k, max_scale=1.4)
            draw_text(img, (cx, b[3] - 98), kh, font(34), WHITE, k, anchor="mm")
            draw_text(img, (cx, b[3] - 50), en, font(26, "Medium"), MUTED, k, anchor="mm")
            T.note((b[0] + 10, b[3] - 125, b[2] - 10, b[3] - 30), "tile:" + kh, k)
        chip_at(img, "មេដែកអគ្គិសនីនៅជុំវិញយើង", "Electromagnets are everywhere", (960, 930), lt, t_t + 0.2, k_t, size=34)
    heading(img, "ការប្រើប្រាស់", "Where we find it", lt)


# ================================================================ 09 recap + end card
END_HOLD = 5.0        # seconds the end card stays after the voice (render adds it to the last scene)
RECAP = [("តំបន់នៃកម្លាំងមើលមិនឃើញ", "A region of invisible force", "តំបន់នៃកម្លាំង", (960, 215)),
         ("ជុំវិញមេដែក", "Around magnets", "ជុំវិញមេដែក", (330, 560)),
         ("ជុំវិញខ្សែភ្លើងមានចរន្ត", "Around current-carrying wires", "ខ្សែភ្លើងដែលមានចរន្ត", (1590, 560)),
         ("ចរន្តអគ្គិសនី → ដែនម៉ាញេទិច", "Current makes a magnetic field", "ចរន្តអគ្គិសនីអាចបង្កើត", (960, 930))]


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech Academy", "Right Start, Right Future",
            f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def end_card(img, lt2):
    cy = 260
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(220 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(240).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 200
    CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    CT.blur_in(img, (S.W / 2, y + 150), lines[2], font(34, "Medium"), AMBER, lt2, 0.55)
    for i, ln in enumerate(lines[3:]):
        CT.blur_in(img, (S.W / 2, y + 250 + i * 70), ln, font(46), WHITE, lt2, 0.8 + i * 0.25)


RECAP_BAR = (960, 560, 220, 60)


def scene_recap(img, lt, dur):
    speak = dur - END_HOLD
    ka = 1 - ease_io(seg(lt, speak - 0.2, speak + 0.4))
    if ka > 0:
        cx, cy, L, h = RECAP_BAR
        lines = dipole_lines((cx - L + 20, cy), (cx + L - 20, cy), h + 4, 7, 155, ext=(520, 300), mirror=False)
        draw_lines(img, lines, ka, ease_io(seg(lt, 0.0, 1.2)), lt, arrows=1, flow=0.15)
        bar(img, cx, cy, L, h, a=ka)
        for kh, en, ph, xy in RECAP:
            chip_at(img, kh, en, xy, lt, cue("recap", ph, dur), ka, size=36)
        heading(img, "សង្ខេប", "Summary", lt, ka)
    if lt >= speak:
        end_card(img, lt - speak)


SCENES = {"hook": scene_hook, "field": scene_field, "filings": scene_filings, "lines": scene_lines,
          "poles": scene_poles, "wire": scene_wire, "coil": scene_coil, "flip": scene_flip, "uses": scene_uses,
          "recap": scene_recap}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"field": "bar", "filings": "bar", "lines": "bar", "coil": "coil", "flip": "coil"}
HARD_CUT_INTO = set()
