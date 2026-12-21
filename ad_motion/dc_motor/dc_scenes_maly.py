"""DC Motor 6V lesson scenes, motion style 4 `lab` (next episode after arduino_uno). fn(img, lt, dur), 16:9 only.

User reference images (assets/ref) as framed cards with push-in; everything else is code-drawn (motor, wires,
magnets + rotating coil, commutator, power supply, graphs, H-bridge). Timing: cue(scene, phrase, dur) = when Maly
says the phrase. Shared helpers (chips, callouts, Uno board, fan) come from arduino_uno/au_scenes.py.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import au_scenes as AU  # noqa: E402
from au_scenes import chip_at, callout, caption, heading, glow, mono, place, draw_uno, dpin  # noqa: E402,F401

A = D / "assets"
REF = A / "ref"
MOTOR_PNG = A / "DC-Motor_crop.png"      # kit icon cropped to the motor (276 x 242)
R_FAN, R_CUT, R_EXP = "fan_battery_bench.png", "motor_energy_cutaway.png", "motor_exploded.png"
R_AA, R_4V = "aa_series_multimeter.png", "voltage_speed_4panel.png"

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
BLUE = (80, 140, 255)
COPPER = (214, 128, 64)
NRED, SBLUE = (205, 62, 72), (52, 104, 205)


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


def integ(speed, lt, step=1 / 30):
    """Angle = integral of speed(t) dt from 0 to lt (so a fan never jumps when its speed changes)."""
    n = int(max(0.0, lt) / step)
    return sum(speed(i * step) for i in range(n)) * step


# ---------------------------------------------------------------- reference image card
@functools.lru_cache(maxsize=8)
def _ref(name):
    return Image.open(REF / name).convert("RGB")


def card(img, name, box, lt, dur, delay=0.0, a=1.0, zoom=(1.0, 1.06), focus=(0.5, 0.5), pop=True):
    """User reference image in a rounded frame with a slow push-in. Returns source px -> canvas point."""
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    src = _ref(name)
    z = zoom[0] + (zoom[1] - zoom[0]) * ease_io(lt / max(dur, 1e-6))
    sc = max(w / src.width, h / src.height) * z
    cw, ch = w / sc, h / sc
    cw, ch = min(cw, src.width), min(ch, src.height)
    left = max(0.0, min(src.width * focus[0] - cw / 2, src.width - cw))
    top = max(0.0, min(src.height * focus[1] - ch / 2, src.height - ch))
    k = ease_out(seg(lt, delay, delay + 0.6)) if pop else 1.0
    dy = 20 * (1 - k)

    def to(xy):
        return x0 + (xy[0] - left) * sc, y0 + dy + (xy[1] - top) * sc

    if k <= 0 or a <= 0:
        return to
    im = src.resize((w, h), Image.LANCZOS, box=(left, top, left + cw, top + ch)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=255)
    im.putalpha(m)
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 26, x1 + 8, y1 + 30), 30, fill=(0, 0, 0, 180))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(24)), (0, 0), k * a)
    paste_alpha(img, im, (x0, y0 + dy), k * a)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + dy, x1 - 1, y1 - 1 + dy), 28, outline=CYAN + (130,), width=2)
    paste_alpha(img, lay, (0, 0), k * a)
    return to


# ---------------------------------------------------------------- drawn parts
def label(img, xy, text, size=34, col=WHITE, a=1.0, f=None, anchor="mm", name=None):
    """Plain text label registered for the layout test."""
    if a <= 0:
        return
    f = f or font(size, "Medium")
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w = text_w(text, f)
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - size * 0.55, x + w, xy[1] + size * 0.55), name or ("lbl:" + text), a)


def motor(img, cx, cy, s=1.0, a=1.0, heat=0.0):
    """Side view of a small brushed DC motor: silver can, yellow end cap with 2 tabs (left), shaft (right)."""
    bw, bh = 300 * s, 190 * s
    x0, x1, y0, y1 = cx - bw / 2, cx + bw / 2, cy - bh / 2, cy + bh / 2
    geo = dict(t1=(x0 - 52 * s, cy - 55 * s), t2=(x0 - 52 * s, cy + 55 * s), shaft=(x1 + 95 * s, cy),
               box=(x0 - 52 * s, y0, x1 + 95 * s, y1))
    if a <= 0:
        return geo
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rectangle((x1 - 4, cy - 9 * s, x1 + 95 * s, cy + 9 * s), fill=(200, 205, 212, 255))       # shaft
    d.ellipse((x1 - 16 * s, cy - 30 * s, x1 + 16 * s, cy + 30 * s), fill=(150, 156, 164, 255))  # bearing boss
    d.rounded_rectangle((x0, y0, x1, y1), 22 * s, fill=(170, 176, 184, 255))
    for i in range(int(bh)):                                     # brushed-metal vertical gradient
        u = i / bh
        v = 0.55 + 0.45 * math.exp(-((u - 0.28) / 0.13) ** 2) - 0.25 * u
        c = tuple(int(min(255, 150 + 105 * v)) for _ in range(3))
        d.line(((x0 + 14 * s, y0 + i), (x1 - 14 * s, y0 + i)), fill=c + (255,))
    d.rounded_rectangle((x0 - 34 * s, y0 + 6 * s, x0 + 8 * s, y1 - 6 * s), 16 * s, fill=(236, 190, 40, 255))
    for ty in (cy - 55 * s, cy + 55 * s):
        d.rectangle((x0 - 52 * s, ty - 9 * s, x0 - 30 * s, ty + 9 * s), fill=(205, 205, 210, 255))
    if heat > 0:
        d.rounded_rectangle((x0, y0, x1, y1), 22 * s, outline=(255, 60, 30, int(255 * clamp01(heat))), width=int(6 * s))
    paste_alpha(img, lay, (0, 0), a)
    if heat > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).rounded_rectangle((x0, y0, x1, y1), 22 * s, fill=(255, 70, 30, int(150 * clamp01(heat))))
        T.bloom(img, g, 30 * s, 1.6 * heat * a)
        paste_alpha(img, g, (0, 0), 0.6 * a)
    return geo


def prop(img, xy, r, ang, speed=0.0, a=1.0, col=CYAN):
    """Front view propeller (fan) with a blur disc when fast."""
    if a <= 0:
        return
    if speed > 4:
        lay = T.light_layer(img)
        x, y = xy
        ImageDraw.Draw(lay).ellipse((x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9),
                                    fill=tuple(col) + (int(min(90, speed * 6)),))
        paste_alpha(img, lay, (0, 0), a)
    AU.fan(img, xy, r, ang, a * (1.0 if speed < 8 else 0.75), col)


def rot_arrow(img, c, r, cw=True, a=1.0, col=AMBER, start=-150, span=250, w=6):
    """Curved arrow around c showing rotation (screen angles, clockwise = increasing)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = c
    d.arc((x - r, y - r, x + r, y + r), start, start + span, fill=tuple(col) + (255,), width=w)
    th = math.radians(start + span if cw else start)
    px, py = x + r * math.cos(th), y + r * math.sin(th)
    tx, ty = (-math.sin(th), math.cos(th)) if cw else (math.sin(th), -math.cos(th))
    nx, ny = math.cos(th), math.sin(th)
    hl = 22
    d.polygon([(px + tx * hl, py + ty * hl), (px + nx * hl * 0.7, py + ny * hl * 0.7), (px - nx * hl * 0.7, py - ny * hl * 0.7)],
              fill=tuple(col) + (255,))
    T.bloom(img, lay, 6, 0.6 * a)
    paste_alpha(img, lay, (0, 0), a)


def poly_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def wire(img, pts, col, a=1.0, w=7):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    if sum(col[:3]) < 200:
        d.line(pts, fill=(120, 130, 140, 255), width=w + 4, joint="curve")
    d.line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)


def current_dots(img, pts, lt, a=1.0, col=AMBER, speed=170, gap=70, r=7):
    """Charges moving along a wire polyline (conventional current, from pts[0] to pts[-1])."""
    if a <= 0:
        return
    L = poly_len(pts)
    if L <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    off = (lt * speed) % gap
    s = off
    while s < L:
        x, y = T._poly_point(pts, s / L)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (255,))
        s += gap
    T.bloom(img, lay, 8, 1.0 * a)
    paste_alpha(img, lay, (0, 0), a)


def aa_pack(img, box, a=1.0, lit=False):
    """Four AA cells in a black holder (like the user's photo). -> dict(plus, minus) lead points on the right edge."""
    x0, y0, x1, y1 = box
    if a > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle(box, 16, fill=(22, 22, 26, 255), outline=(70, 70, 78, 255), width=3)
        cw = (x1 - x0 - 50) / 4
        for i in range(4):
            cx0 = x0 + 25 + i * cw + 6
            cx1 = cx0 + cw - 12
            top_pos = i % 2 == 0
            d.rounded_rectangle((cx0, y0 + 26, cx1, y1 - 26), 12, fill=(40, 90, 200, 255))
            band = (y0 + 26, y0 + 26 + (y1 - y0) * 0.16) if top_pos else (y1 - 26 - (y1 - y0) * 0.16, y1 - 26)
            d.rectangle((cx0, band[0], cx1, band[1]), fill=(225, 170, 60, 255))
            ny = y0 + 18 if top_pos else y1 - 26
            d.rectangle(((cx0 + cx1) / 2 - 8, ny, (cx0 + cx1) / 2 + 8, ny + 8), fill=(200, 200, 205, 255))
            d.line(((cx0 + 8, y0 + 40), (cx0 + 8, y1 - 40)), fill=(140, 180, 255, 180), width=3)
        paste_alpha(img, lay, (0, 0), a)
    return dict(plus=(x1, y0 + (y1 - y0) * 0.3), minus=(x1, y0 + (y1 - y0) * 0.7))


def dial(img, c, r, k, a=1.0, unit="A", red_from=0.75):
    """Analog ammeter: arc scale, red zone, needle at fraction k."""
    if a <= 0:
        return
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - r - 30, y - r - 30, x + r + 30, y + r * 0.55), 22, fill=(236, 190, 40, 255))
    d.rounded_rectangle((x - r - 14, y - r - 14, x + r + 14, y + r * 0.42), 14, fill=(232, 236, 230, 255))
    a0, a1 = 200, 340
    d.arc((x - r, y - r, x + r, y + r), a0, a0 + (a1 - a0) * red_from, fill=(40, 44, 50, 255), width=5)
    d.arc((x - r, y - r, x + r, y + r), a0 + (a1 - a0) * red_from, a1, fill=(220, 40, 40, 255), width=9)
    for i in range(11):
        th = math.radians(a0 + (a1 - a0) * i / 10)
        d.line(((x + r * 0.86 * math.cos(th), y + r * 0.86 * math.sin(th)), (x + r * math.cos(th), y + r * math.sin(th))),
               fill=(40, 44, 50, 255), width=3)
    th = math.radians(a0 + (a1 - a0) * clamp01(k))
    d.line(((x, y), (x + r * 0.95 * math.cos(th), y + r * 0.95 * math.sin(th))), fill=(200, 30, 30, 255), width=6)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(30, 30, 34, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y + r * 0.22), unit, mono(int(r * 0.32)), (30, 30, 34), a, anchor="mm")


def display(img, box, text, col=(255, 60, 60), a=1.0, size=None):
    """Seven-segment style readout (dark window, bright mono digits)."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 10, fill=(10, 10, 12, 255), outline=(60, 60, 66, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)
    f = mono(size or int(min((y1 - y0) * 0.62, (x1 - x0 - 30) / (0.62 * max(len(text), 1)))))
    g = T.light_layer(img)
    ImageDraw.Draw(g).text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=f, fill=tuple(col) + (255,), anchor="mm")
    T.bloom(img, g, 8, 0.9 * a)
    paste_alpha(img, g, (0, 0), a)
    T.note(box, "disp:" + text, a)


def psu(img, box, vtext, a=1.0):
    """Bench power supply: grey case, red V display, knobs, red/black posts. -> dict(plus, minus)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if a > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle(box, 20, fill=(214, 218, 222, 255), outline=(150, 156, 162, 255), width=4)
        for i in range(6):
            d.line((x0 + 16, y0 + 50 + i * 18, x0 + 40, y0 + 50 + i * 18), fill=(150, 156, 162, 255), width=4)
        for kx, ky in ((x0 + w * 0.82, y0 + h * 0.28), (x0 + w * 0.82, y0 + h * 0.55)):
            d.ellipse((kx - 38, ky - 38, kx + 38, ky + 38), fill=(240, 240, 242, 255), outline=(140, 140, 146, 255), width=4)
        for px, col in ((x0 + w * 0.3, (30, 30, 34)), (x0 + w * 0.52, (210, 40, 40))):
            d.ellipse((px - 30, y1 - 90, px + 30, y1 - 30), fill=col + (255,))
        paste_alpha(img, lay, (0, 0), a)
        display(img, (x0 + w * 0.1, y0 + h * 0.12, x0 + w * 0.66, y0 + h * 0.52), vtext, a=a)
    return dict(minus=(x0 + w * 0.3, y1 - 60), plus=(x0 + w * 0.52, y1 - 60))


def tick(img, xy, r, good, a=1.0):
    """Drawn check mark (green) or cross (red) - the brand font has no glyphs for them."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(GREEN if good else RED) + (255,), width=5)
    if good:
        d.line(((x - r * 0.5, y), (x - r * 0.12, y + r * 0.4), (x + r * 0.55, y - r * 0.45)), fill=GREEN + (255,), width=8,
               joint="curve")
    else:
        for s in (1, -1):
            d.line(((x - r * 0.45, y - s * r * 0.45), (x + r * 0.45, y + s * r * 0.45)), fill=RED + (255,), width=8)
    T.bloom(img, lay, 6, 0.6 * a)
    paste_alpha(img, lay, (0, 0), a)


def big_x(img, xy, r, a=1.0):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for s in (1, -1):
        d.line(((x - r, y - s * r), (x + r, y + s * r)), fill=RED + (255,), width=16)
    T.bloom(img, lay, 10, 1.0 * a)
    paste_alpha(img, lay, (0, 0), a)


def warn_tri(img, xy, r, a=1.0):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.polygon([(x, y - r), (x + r * 1.1, y + r * 0.8), (x - r * 1.1, y + r * 0.8)], fill=AMBER + (255,))
    d.rectangle((x - r * 0.09, y - r * 0.45, x + r * 0.09, y + r * 0.3), fill=(30, 30, 30, 255))
    d.ellipse((x - r * 0.1, y + r * 0.45, x + r * 0.1, y + r * 0.65), fill=(30, 30, 30, 255))
    paste_alpha(img, lay, (0, 0), a)


def panel(img, box, a=1.0, col=(70, 90, 90), fill=(8, 16, 18, 225)):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 20, fill=fill + (255,) if len(fill) == 3 else fill,
                                          outline=tuple(col) + (255,), width=3)
    paste_alpha(img, lay, (0, 0), a)


def graph(img, box, a, xlab, ylab):
    """Axes with arrows + Khmer/English axis labels. Returns (u, v) in 0..1 -> canvas."""
    x0, y0, x1, y1 = box
    ox, oy = x0 + 90, y1 - 90
    ex, ey = x1 - 40, y0 + 60

    def to(u, v):
        return ox + (ex - 30 - ox) * u, oy - (oy - ey - 20) * v

    if a > 0:
        panel(img, box, a)
        T.arrow(img, (ox, oy), (ex, oy), a, MUTED, 4, 16)
        T.arrow(img, (ox, oy), (ox, ey), a, MUTED, 4, 16)
        caption(img, ((ox + ex) / 2, oy + 36), xlab[0], xlab[1], a, size=28)
        lbl = Image.new("RGBA", (420, 90), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lbl)
        dd.text((210, 28), ylab[0], font=font(28), fill=WHITE + (255,), anchor="mm")
        dd.text((210, 66), ylab[1], font=font(18, "Medium"), fill=MUTED + (255,), anchor="mm")
        lbl = lbl.rotate(90, expand=True)
        paste_alpha(img, lbl, (x0 + 4, (ey + oy) / 2 - lbl.height / 2), a)
    return to


def curve(img, to, fn, k=1.0, col=CYAN, a=1.0, n=80):
    if a <= 0 or k <= 0:
        return
    pts = [to(u, fn(u)) for u in (i / n * k for i in range(n + 1))]
    T._glow_line(img, pts, col, 5, a)


# ================================================================ 00-02 hook + title
def scene_hook(img, lt, dur):
    box = (100, 56, 1820, 1024)
    to = card(img, R_FAN, box, lt, dur, pop=False, zoom=(1.0, 1.08), focus=(0.42, 0.55))
    t_w = cue("hook", "ខ្សែភ្លើងពីរ", dur)
    t_s = cue("hook", "ចាប់ផ្តើមវិល", dur)
    T.pin_ring(img, to((985, 520)), lt, t_w, col=RED, r=30)
    T.pin_ring(img, to((945, 625)), lt, t_w + 0.25, col=CYAN, r=30)
    chip_at(img, "ខ្សែភ្លើងពីរ", "Two wires", (1180, 880), lt, t_w + 0.2, size=40)
    T.pin_ring(img, to((385, 520)), lt, t_s, col=AMBER, r=60)
    chip_at(img, "វិល!", "It spins", (420, 880), lt, t_s + 0.2, size=40)


def flip_circuit(img, lt, t_swap, show_dots=True, a=1.0, fan_xy=(1560, 620), base=(0, 0)):
    """Battery pack -> motor -> fan; polarity swaps at t_swap (wires cross), fan direction flips."""
    bx, by = base
    pk = aa_pack(img, (220 + bx, 500 + by, 700 + bx, 760 + by), a)
    m = motor(img, 1130 + bx, 630 + by, 1.0, a)
    k = ease_io(seg(lt, t_swap, t_swap + 0.7))
    p, n = pk["plus"], pk["minus"]
    t1, t2 = m["t1"], m["t2"]
    normal = ([p, (820 + bx, p[1]), (860 + bx, t1[1]), t1], [n, (820 + bx, n[1]), (860 + bx, t2[1]), t2])
    swapped = ([p, (790 + bx, p[1]), (870 + bx, t2[1]), t2], [n, (790 + bx, n[1]), (870 + bx, t1[1]), t1])
    for (rp, bp), al in ((normal, 1 - k), (swapped, k)):
        if al > 0.01:
            wire(img, rp, (220, 40, 40), a * al)
            wire(img, bp, (30, 30, 34), a * al, w=7)
            wire(img, bp, (110, 110, 120), a * al * 0.6, w=2)
            if show_dots and al > 0.6:
                current_dots(img, rp, lt, a * al)
                current_dots(img, list(reversed(bp)), lt, a * al)
    label(img, (p[0] + 38, p[1] - 40), "+", 52, RED, a, f=font(52), name="plus")
    label(img, (n[0] + 38, n[1] + 40), "−", 52, BLUE, a, f=font(52), name="minus")
    # shaft to fan hub
    sx, sy = m["shaft"]
    wire(img, [(sx, sy), (fan_xy[0], sy)], (200, 205, 212), a, w=14)
    w0 = 9.0

    def spd(t):
        if t < t_swap - 0.4:
            return w0
        if t < t_swap + 0.6:
            return w0 * (1 - 2 * clamp01((t - t_swap + 0.4) / 1.0))
        return -w0
    ang = integ(spd, lt)
    sp = spd(lt)
    prop(img, fan_xy, 150, ang, abs(sp), a)
    rot_arrow(img, fan_xy, 190, cw=sp >= 0, a=a * min(1, abs(sp) / w0), col=AMBER)
    return m, sp


def scene_hook_flip(img, lt, dur):
    t_p = cue("hook_flip", "ប៉ូលវិជ្ជមាន", dur)
    t_n = cue("hook_flip", "ប៉ូលអវិជ្ជមាន", dur)
    t_d = cue("hook_flip", "ប្តូរទិសដៅ", dur)
    t_sw = cue("hook_flip", "ប្តូរប៉ូល", dur) + 0.3
    flip_circuit(img, lt, t_sw)
    chip_at(img, "ប៉ូលវិជ្ជមាន", "Positive (+)", (330, 380), lt, t_p, size=34)
    chip_at(img, "ប៉ូលអវិជ្ជមាន", "Negative (−)", (600, 880), lt, t_n, size=34)
    chip_at(img, "ប្តូរទិសដៅវិល?", "Direction reverses?", (1560, 300), lt, t_d, size=38)


def scene_title(img, lt, dur):
    T.part(img, MOTOR_PNG, 960, 370, 420, lt, 0.0, max_scale=1.75)
    t0 = cue("title", "ឌីស៊ី ម៉ូទ័រ", dur)
    CT.blur_in(img, (S.W / 2, 760), "ស្វែងយល់ពី DC Motor 6V", font(88), WHITE, lt, max(0.2, t0 - 0.6))
    CT.blur_in(img, (S.W / 2, 870), "និងគោលការណ៍ដំណើរការ", font(54), CYAN, lt, max(0.4, t0 - 0.4))
    CT.blur_in(img, (S.W / 2, 960), "How does it work?", font(36, "Medium"), MUTED, lt, max(0.6, t0 - 0.2))
    T.note((560, 700, 1360, 1000), "title", 1)


# ================================================================ 03-04 what is a DC motor
def scene_what(img, lt, dur):
    to = card(img, R_CUT, (70, 190, 1190, 820), lt, dur)
    t_dc = cue("what", "ចរន្តអគ្គិសនីជាប់", dur)
    t_e = cue("what", "បម្លែងថាមពល", dur)
    t_m = cue("what", "ថាមពលមេកានិច", dur)
    T.pin_ring(img, to((330, 300)), lt, t_dc, col=AMBER, r=34)
    chip_at(img, "ចរន្តជាប់", "DC = Direct Current", (1530, 270), lt, t_dc, size=40)
    T.block(img, (1300, 400, 1760, 540), "ថាមពលអគ្គិសនី", "Electrical energy", ease_out(seg(lt, t_e, t_e + 0.5)), AMBER,
            size=36)
    ka = ease_out(seg(lt, t_m, t_m + 0.4))
    T.arrow(img, (1530, 548), (1530, 640), ka, MUTED, 5, 18)
    if ka > 0:
        AU.flow_pulse(img, [(1530, 548), (1530, 636)], lt, ka, period=0.9)
    T.block(img, (1300, 650, 1760, 790), "ថាមពលមេកានិច", "Mechanical energy", ka, CYAN, size=36)
    T.pin_ring(img, to((1400, 480)), lt, t_m, col=CYAN, r=50)
    heading(img, "ឌីស៊ី ម៉ូទ័រ ជាអ្វី?", "What is a DC motor?", lt)


def wheel(img, c, r, ang, a=1.0):
    if a <= 0:
        return
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(30, 30, 34, 255))
    d.ellipse((x - r * 0.68, y - r * 0.68, x + r * 0.68, y + r * 0.68), fill=(236, 190, 40, 255))
    for j in range(5):
        th = ang + j * 2 * math.pi / 5
        d.line(((x, y), (x + r * 0.62 * math.cos(th), y + r * 0.62 * math.sin(th))), fill=(150, 110, 20, 255), width=8)
    d.ellipse((x - r * 0.16, y - r * 0.16, x + r * 0.16, y + r * 0.16), fill=(200, 205, 212, 255))
    paste_alpha(img, lay, (0, 0), a)


def pump(img, c, r, ang, lt, a=1.0):
    if a <= 0:
        return
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rectangle((x + r * 0.6, y - r - 30, x + r * 0.95, y - r * 0.3), fill=(90, 100, 110, 255))   # outlet pipe
    d.ellipse((x - r, y - r, x + r, y + r), fill=(70, 80, 90, 255), outline=(150, 160, 170, 255), width=4)
    for j in range(6):
        th = ang + j * math.pi / 3
        d.line(((x, y), (x + r * 0.85 * math.cos(th), y + r * 0.85 * math.sin(th))), fill=(120, 200, 255, 255), width=10)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(200, 205, 212, 255))
    for j in range(4):                                            # water drops leaving the outlet
        u = ((lt * 1.2 + j / 4) % 1.0)
        dx, dy = x + r * 0.78 + 50 * u, y - r - 30 - 40 * math.sin(math.pi * u) + 70 * u * u
        d.ellipse((dx - 9, dy - 9, dx + 9, dy + 9), fill=(80, 170, 255, int(255 * (1 - u))))
    paste_alpha(img, lay, (0, 0), a)


USES = [("កង្ហារ", "Fan", "កង្ហារ"), ("កង់រថយន្តរ៉ូបូត", "Robot car wheel", "កង់រថយន្តរ៉ូបូត"),
        ("ប្រព័ន្ធបូមទឹក", "Water pump", "ប្រព័ន្ធបូមទឹក")]


def scene_uses(img, lt, dur):
    t_rot = cue("uses", "ចលនាវិល", dur)
    for i, (kh, en, ph) in enumerate(USES):
        t0 = min(cue("uses", ph, dur), t_rot + 0.8 + i * 0.5)
        k = ease_out(seg(lt, t0, t0 + 0.5))
        cx = 400 + i * 560
        panel(img, (cx - 250, 220, cx + 250, 760), k)
        if k > 0:
            if i == 0:
                prop(img, (cx, 490), 190, lt * 10, 10, k)
            elif i == 1:
                wheel(img, (cx, 490), 180, lt * 4, k)
            else:
                pump(img, (cx, 520), 160, lt * 5, lt, k)
        chip_at(img, kh, en, (cx, 850), lt, t0 + 0.2, size=40)
    chip_at(img, "និងឧបករណ៍ជាច្រើនទៀត", "and many more", (960, 990), lt, cue("uses", "ឧបករណ៍ជាច្រើនទៀត", dur), size=32)
    heading(img, "ចលនាវិល", "Rotation at work", lt)


# ================================================================ 05-10 inside: exploded view (user image)
EXP_BOX = (60, 170, 1380, 913)          # 1320 x 743 = the image's own 16:9 (no crop)
PARTS = [("stator", "ស្តាទ័រ", "Stator"), ("rotor", "រ៉ូទ័រ", "Rotor"), ("winding", "របុំខ្សែទង់ដែង", "Copper Winding"),
         ("brushes", "ប្រ៊ាស", "Brushes"), ("commutator", "កុំមុយតាទ័រ", "Commutator"), ("shaft", "ស្ហាហ្វ (អ័ក្សវិល)", "Shaft")]
# feature points on motor_exploded.png (1672 x 941 source px)
EXP = {"can": (205, 470), "magnet_n": (585, 350), "magnet_s": (585, 600), "rotor": (800, 395), "winding": (930, 560),
       "commutator": (1068, 478), "brush_top": (1196, 400), "brush_bot": (1196, 548), "shaft": (640, 472)}


def exp_card(img, lt, dur, pop=False):
    return card(img, R_EXP, EXP_BOX, lt, dur, zoom=(1.0, 1.0), pop=pop)


def parts_list(img, lt, active=(), a=1.0, reveal=-9.0):
    for i, (key, kh, en) in enumerate(PARTS):
        k = ease_out(seg(lt, reveal + i * 0.15, reveal + i * 0.15 + 0.4)) * a
        if k <= 0:
            continue
        on = key in active
        box = (1430, 190 + i * 118, 1860, 290 + i * 118)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(box, 14, fill=(10, 20, 24, 230),
                                              outline=(AMBER if on else (70, 96, 104)) + (255,), width=3 if on else 2)
        if on:
            T.bloom(img, lay, 12, 0.6 * k)
        paste_alpha(img, lay, (0, 0), k)
        dim = 1.0 if (on or not active) else 0.55
        draw_text(img, (box[0] + 24, box[1] + 34), f"{i + 1}. {kh}", font(32), WHITE, k * dim, anchor="lm")
        draw_text(img, (box[0] + 52, box[1] + 74), en, font(22, "Medium"), AMBER if on else MUTED, k * dim, anchor="lm")
        T.note((box[0], box[1], box[2], box[3]), "part:" + en, k)


def scene_parts(img, lt, dur):
    exp_card(img, lt, dur, pop=True)
    parts_list(img, lt, reveal=cue("parts", "សមាសធាតុសំខាន់ៗ", dur))
    heading(img, "នៅខាងក្នុងម៉ូទ័រ", "Inside a DC motor", lt)


def scene_stator(img, lt, dur):
    to = exp_card(img, lt, dur)
    parts_list(img, lt, ("stator",))
    t_s = cue("stator", "ស្តាទ័រ", dur)
    t_m = cue("stator", "មេដែកអចិន្ត្រៃយ៍", dur)
    callout(img, to(EXP["can"]), (225, 840), "ស្តាទ័រ", "Stator · stays still", lt, t_s, size=30)
    callout(img, to(EXP["magnet_s"]), (560, 840), "មេដែកអចិន្ត្រៃយ៍", "Permanent magnets", lt, t_m, size=30)
    T.pin_ring(img, to(EXP["magnet_n"]), lt, t_m + 0.3, col=CYAN, r=22)
    heading(img, "ទីមួយ", "Stator", lt)


def scene_rotor(img, lt, dur):
    to = exp_card(img, lt, dur)
    t_r = cue("rotor", "រ៉ូទ័រ", dur)
    t_w = cue("rotor", "របុំខ្សែទង់ដែង", dur)
    parts_list(img, lt, ("rotor", "winding") if lt > t_w else ("rotor",))
    callout(img, to(EXP["rotor"]), (760, 245), "រ៉ូទ័រ", "Rotor · spins", lt, t_r, size=30)
    callout(img, to(EXP["winding"]), (790, 840), "របុំខ្សែទង់ដែង", "Copper winding", lt, t_w, size=30)
    heading(img, "ទីពីរ", "Rotor", lt)


def scene_brushes(img, lt, dur):
    to = exp_card(img, lt, dur)
    parts_list(img, lt, ("brushes",))
    t_b = cue("brushes", "ប្រ៊ាស", dur)
    t_c = cue("brushes", "កុំមុយតាទ័រ", dur)
    T.pin_ring(img, to(EXP["brush_top"]), lt, t_b, col=AMBER, r=22)
    callout(img, to(EXP["brush_bot"]), (1100, 840), "ប្រ៊ាស", "Brushes · carry current in", lt, t_b, size=30)
    k = ease_out(seg(lt, t_c, t_c + 0.4))
    if k > 0:
        b, c = to(EXP["brush_top"]), to(EXP["commutator"])
        AU.flow_pulse(img, [b, c], lt, k, col=AMBER, period=0.8)
        AU.flow_pulse(img, [to(EXP["brush_bot"]), c], lt + 0.4, k, col=AMBER, period=0.8)
    heading(img, "ទីបី", "Brushes", lt)


def scene_commutator(img, lt, dur):
    to = exp_card(img, lt, dur)
    parts_list(img, lt, ("commutator",))
    t_c = cue("commutator", "កុំមុយតាទ័រ", dur)
    t_d = cue("commutator", "ប្តូរទិសដៅចរន្ត", dur)
    callout(img, to(EXP["commutator"]), (1040, 245), "កុំមុយតាទ័រ", "Commutator", lt, t_c, size=30)
    chip_at(img, "ប្តូរទិសដៅចរន្ត", "Switches the current direction", (900, 840), lt, t_d, size=30)
    heading(img, "ទីបួន", "Commutator", lt)


def scene_shaft(img, lt, dur):
    to = exp_card(img, lt, dur)
    parts_list(img, lt, ("shaft",))
    t_s = cue("shaft", "ស្ហាហ្វ", dur)
    t_o = cue("shaft", "ឧបករណ៍ខាងក្រៅ", dur)
    sx, sy = to(EXP["shaft"])
    callout(img, (sx, sy), (520, 245), "ស្ហាហ្វ", "Shaft (axle)", lt, t_s, size=30)
    rot_arrow(img, (sx, sy), 46, True, ease_out(seg(lt, t_s + 0.4, t_s + 0.9)), AMBER, w=5)
    chip_at(img, "បញ្ជូនចលនាវិលទៅខាងក្រៅ", "Delivers rotation to the load", (700, 840), lt, t_o, size=30)
    heading(img, "ចុងក្រោយ", "Shaft", lt)


# ================================================================ 11-15 how it works: magnets + coil (end-on view)
C = (960, 540)
RC = 170                 # coil radius (conductor distance from the shaft)


def field_stage(img, lt, k_mag=1.0, k_field=1.0):
    """N (left) and S (right) magnets, field lines N -> S with moving arrows."""
    if k_mag > 0:
        for (x0, x1), col, txt in (((330, 560), NRED, "N"), ((1360, 1590), SBLUE, "S")):
            dx = (-120 if txt == "N" else 120) * (1 - k_mag)
            lay = T.light_layer(img)
            d = ImageDraw.Draw(lay)
            d.rounded_rectangle((x0 + dx, 290, x1 + dx, 790), 18, fill=col + (255,), outline=(255, 255, 255, 60), width=3)
            paste_alpha(img, lay, (0, 0), k_mag)
            draw_text(img, ((x0 + x1) / 2 + dx, 540), txt, font(120), WHITE, k_mag, anchor="mm")
    if k_field > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for y in (370, 455, 540, 625, 710):
            xe = 575 + (1345 - 575) * k_field
            for xx in range(575, int(xe), 30):
                d.line(((xx, y), (xx + 14, y)), fill=(130, 200, 255, 170), width=3)
            for j in range(3):
                u = ((lt * 0.35 + j / 3) % 1.0)
                ax = 575 + (1345 - 575) * u
                if ax < xe:
                    d.polygon([(ax + 16, y), (ax - 6, y - 10), (ax - 6, y + 10)], fill=(150, 215, 255, 230))
        T.bloom(img, lay, 6, 0.5)
        paste_alpha(img, lay, (0, 0), 1.0)


def conductor_xy(phi):
    return C[0] + RC * math.cos(phi), C[1] + RC * math.sin(phi)


def coil(img, phi, lt, a=1.0, rings=0.0, forces=0.0):
    """End-on coil: two conductors joined through the shaft. The conductor on the right (fed from the + brush)
    carries current INTO the page, the left one OUT of it (commutator keeps it so)."""
    if a <= 0:
        return
    pa, pb = conductor_xy(phi), conductor_xy(phi + math.pi)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((pa, pb), fill=COPPER + (255,), width=16)
    d.ellipse((C[0] - 22, C[1] - 22, C[0] + 22, C[1] + 22), fill=(190, 196, 204, 255))
    paste_alpha(img, lay, (0, 0), a)
    for p in (pa, pb):
        into = p[0] > C[0] + 1e-6 or (abs(p[0] - C[0]) <= 1e-6 and p[1] < C[1])
        col = NRED if into else SBLUE
        x, y = p
        if rings > 0:                                           # magnetic field circling the conductor
            rl = T.light_layer(img)
            rd = ImageDraw.Draw(rl)
            for rr in (58, 86):
                rd.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(150, 215, 255, 150), width=3)
                th = (lt * 1.5) * (1 if into else -1)
                for j in range(2):
                    t2 = th + j * math.pi
                    hx, hy = x + rr * math.cos(t2), y + rr * math.sin(t2)
                    tx, ty = (-math.sin(t2), math.cos(t2)) if into else (math.sin(t2), -math.cos(t2))
                    rd.polygon([(hx + tx * 14, hy + ty * 14), (hx - ty * 8, hy + tx * 8), (hx + ty * 8, hy - tx * 8)],
                               fill=(170, 225, 255, 220))
            paste_alpha(img, rl, (0, 0), a * rings)
        cl = T.light_layer(img)
        cd = ImageDraw.Draw(cl)
        cd.ellipse((x - 34, y - 34, x + 34, y + 34), fill=COPPER + (255,), outline=col + (255,), width=6)
        if into:
            for s in (1, -1):
                cd.line(((x - 16, y - 16 * s), (x + 16, y + 16 * s)), fill=(30, 20, 15, 255), width=6)
        else:
            cd.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(30, 20, 15, 255))
        paste_alpha(img, cl, (0, 0), a)
        if forces > 0:                                          # F = I L x B: up on the "out" side, down on the "in"
            fy = 1 if into else -1
            T.arrow(img, (x + 50, y + fy * 16), (x + 50, y + fy * 106), forces * a, GREEN, 7, 22)
            label(img, (x + 90, y + fy * 80), "F", 40, GREEN, forces * a, f=font(40), name="F" + ("in" if into else "out"))


def legend(img, a=1.0):
    if a <= 0:
        return
    panel(img, (90, 850, 640, 1010), a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for (x, y), into in (((140, 895), False), ((140, 965), True)):
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=COPPER + (255,), outline=(NRED if into else SBLUE) + (255,), width=4)
        if into:
            for s in (1, -1):
                d.line(((x - 10, y - 10 * s), (x + 10, y + 10 * s)), fill=(30, 20, 15, 255), width=4)
        else:
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(30, 20, 15, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (180, 895), "ចរន្តចេញមក · current out", font(26, "Medium"), WHITE, a, anchor="lm")
    draw_text(img, (180, 965), "ចរន្តចូលទៅ · current in", font(26, "Medium"), WHITE, a, anchor="lm")
    T.note((90, 850, 640, 1010), "legend", a)


def commutator_inset(img, phi, a=1.0):
    """Split-ring commutator seen end-on, + brush right, - brush left. The half touching + is red."""
    if a <= 0:
        return
    panel(img, (700, 845, 1220, 1040), a)
    cx, cy, r = 960, 950, 56
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    deg = math.degrees(phi)
    for off in (0, 180):
        mid = deg + off
        right = math.cos(math.radians(mid)) > 0
        d.pieslice((cx - r, cy - r, cx + r, cy + r), mid - 84, mid + 84, fill=(NRED if right else SBLUE) + (255,))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(190, 196, 204, 255))
    flash = clamp01(1 - abs(math.cos(phi)) / 0.15)
    for sx, col, txt in ((cx + r + 4, NRED, "+"), (cx - r - 34, SBLUE, "−")):
        d.rectangle((sx, cy - 16, sx + 30, cy + 16), fill=(60, 60, 64, 255), outline=(255, 255, 255, int(255 * flash)), width=3)
    paste_alpha(img, lay, (0, 0), a)
    if flash > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), outline=AMBER + (255,), width=8)
        T.bloom(img, g, 14, 1.5 * flash * a)
    draw_text(img, (cx + r + 56, cy), "+", font(44), NRED, a, anchor="mm")
    draw_text(img, (cx - r - 56, cy), "−", font(44), SBLUE, a, anchor="mm")
    draw_text(img, (790, 880), "កុំមុយតាទ័រ", font(24), WHITE, a, anchor="mm")
    draw_text(img, (1130, 880), "Commutator", font(20, "Medium"), MUTED, a, anchor="mm")
    T.note((700, 845, 1220, 1040), "commutator", a)


def scene_principle(img, lt, dur):
    t_i = cue("principle", "ចរន្តអគ្គិសនី", dur)
    t_f = cue("principle", "ដែនម៉ាញេទិច", dur)
    field_stage(img, lt, ease_out(seg(lt, 0.0, 0.8)), ease_io(seg(lt, t_f, t_f + 1.2)))
    chip_at(img, "ចរន្តអគ្គិសនី", "Electric current", (520, 930), lt, t_i, size=36)
    chip_at(img, "ដែនម៉ាញេទិច", "Magnetic Field", (1400, 930), lt, t_f, size=36)
    heading(img, "គោលការណ៍ដំណើរការ", "Electromagnetism", lt)


def scene_electromagnet(img, lt, dur):
    field_stage(img, lt)
    t_c = cue("electromagnet", "ឆ្លងកាត់របុំខ្សែ", dur)
    t_r = cue("electromagnet", "បង្កើតដែនម៉ាញេទិច", dur)
    t_e = cue("electromagnet", "មេដែកអគ្គិសនី", dur)
    coil(img, math.pi, lt, ease_out(seg(lt, max(0.2, t_c - 0.4), t_c + 0.2)), rings=ease_io(seg(lt, t_r, t_r + 0.8)))
    legend(img, ease_out(seg(lt, t_c + 0.3, t_c + 0.8)))
    chip_at(img, "មេដែកអគ្គិសនី", "Electromagnet", (1480, 930), lt, t_e, size=38)
    heading(img, "របុំខ្សែទង់ដែង", "Copper coil", lt)


def scene_force(img, lt, dur):
    field_stage(img, lt)
    t_f = cue("force", "បង្កើតកម្លាំង", dur)
    t_r = cue("force", "ធ្វើឱ្យ រ៉ូទ័រ វិល", dur)
    phi = math.pi + math.radians(70) * ease_io(seg(lt, t_r, t_r + 2.4))
    coil(img, phi, lt, 1.0, rings=1 - ease_io(seg(lt, t_f, t_f + 0.6)), forces=ease_out(seg(lt, t_f, t_f + 0.5)))
    legend(img)
    rot_arrow(img, C, 290, True, ease_out(seg(lt, t_r, t_r + 0.5)), AMBER, start=200, span=110)
    chip_at(img, "កម្លាំងអេឡិចត្រូម៉ាញេទិច", "Electromagnetic Force", (1460, 930), lt, t_f, size=34)
    heading(img, "កម្លាំងបង្វិល", "Force → rotation", lt)


def scene_commutate(img, lt, dur):
    field_stage(img, lt)
    t_c = cue("commutate", "កុំមុយតាទ័រ", dur)
    t_s = cue("commutate", "ប្តូរទិសដៅចរន្ត", dur)
    n = max(1, round(120 * (dur - 0.7) / 180))           # whole half turns: the line ends where 'rotation' starts
    w = math.radians(n * 180) / max(dur - 0.7, 0.1)
    u = max(0.0, lt - 0.2)
    phi = math.pi + math.radians(70) + w * (u - 0.5 + 0.5 * max(0.0, 1 - u) ** 2 if u < 1 else u - 0.5)
    coil(img, phi, lt, 1.0, forces=1.0)
    legend(img)
    commutator_inset(img, phi, ease_out(seg(lt, t_c - 0.2, t_c + 0.4)))
    rot_arrow(img, C, 290, True, 1.0, AMBER, start=200, span=110)
    chip_at(img, "ប្តូរទិសដៅចរន្តរៀងរាល់កន្លះជុំ", "Current flips every half turn", (1500, 930), lt, t_s, size=30)
    heading(img, "កុំមុយតាទ័រ", "Commutator", lt)


def scene_rotation(img, lt, dur):
    field_stage(img, lt)
    phi = math.radians(250) + math.radians(200) * lt
    coil(img, phi, lt, 1.0, forces=1.0)
    commutator_inset(img, phi)
    legend(img)
    rot_arrow(img, C, 290, True, 1.0, AMBER, start=200, span=110)
    t_e = cue("rotation", "ថាមពលអគ្គិសនី", dur)
    chip_at(img, "ថាមពលអគ្គិសនី → ចលនាវិល", "Electrical energy → Rotation", (1460, 200), lt, t_e, size=34)
    heading(img, "ចលនាវិលជាប់", "Continuous rotation", lt)


# ================================================================ 16-18 what does 6V mean
def motor_hero(img, lt, cx, cy, h, delay=0.0, a=1.0):
    return T.part(img, MOTOR_PNG, cx, cy, h, lt, delay, a, max_scale=1.7)


def badge(img, xy, text, a=1.0, size=56):
    if a <= 0:
        return
    f = font(size)
    w = text_w(text, f) + 40
    x, y = xy
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x - w / 2, y - size * 0.75, x + w / 2, y + size * 0.75), 14,
                                          fill=(236, 190, 40, 255), outline=(40, 30, 10, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y + 2), text, f, (30, 24, 10), a, anchor="mm")
    T.note((x - w / 2, y - size * 0.75, x + w / 2, y + size * 0.75), "badge:" + text, a)


def scene_rated(img, lt, dur):
    motor_hero(img, lt, 560, 560, 420)
    t6 = cue("rated", "ប្រាំមួយ វ៉ុលរបស់យើង", dur)
    tq = cue("rated", "តើលេខ", dur)
    tr = cue("rated", "តង់ស្យុងកំណត់", dur)
    badge(img, (600, 520), "6V DC", ease_out(seg(lt, t6, t6 + 0.5)))
    chip_at(img, "៦ វ៉ុល មានន័យដូចម្តេច?", "What does 6V mean?", (1400, 360), lt, tq, size=42)
    chip_at(img, "តង់ស្យុងកំណត់ = ៦ វ៉ុល", "Rated Voltage = 6V", (1400, 640), lt, tr, size=46)
    k = ease_out(seg(lt, tr + 0.3, tr + 0.8))
    if k > 0:
        caption(img, (1400, 800), "ម៉ូទ័ររចនាឱ្យដំណើរការនៅ ៦ វ៉ុល", "Designed to run at 6V", k, size=30)
    heading(img, "តង់ស្យុងកំណត់", "Rated voltage", lt)


def strike_card(img, box, kh, en, a=1.0, k_strike=0.0, good=False):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    panel(img, box, a, col=(GREEN if good else (110, 70, 70)))
    draw_text(img, (x0 + 130, (y0 + y1) / 2 - 18), kh, font(36), WHITE, a, anchor="lm")
    draw_text(img, (x0 + 130, (y0 + y1) / 2 + 26), en, font(24, "Medium"), MUTED, a, anchor="lm")
    tick(img, (x0 + 66, (y0 + y1) / 2), 34, good, a)
    if k_strike > 0:
        lay = T.light_layer(img)
        yy = (y0 + y1) / 2
        ImageDraw.Draw(lay).line(((x0 + 120, yy), (x0 + 120 + (x1 - x0 - 150) * k_strike, yy)), fill=RED + (255,), width=6)
        paste_alpha(img, lay, (0, 0), a)
    T.note(box, "strike:" + en, a)


def scene_not_mean(img, lt, dur):
    motor_hero(img, lt, 420, 560, 380)
    badge(img, (450, 530), "6V DC", 1.0, 48)
    t_e = cue("not_mean", "ផ្ទុកថាមពល", dur)
    t_a = cue("not_mean", "ប្រើប្រាស់ចរន្ត", dur)
    strike_card(img, (820, 250, 1820, 410), "មិនមែនផ្ទុកថាមពល ៦ វ៉ុល", "It does not store \"6 volts\" of energy",
                ease_out(seg(lt, t_e, t_e + 0.5)), ease_io(seg(lt, t_e + 0.8, t_e + 1.4)))
    strike_card(img, (820, 460, 1820, 620), "មិនមែនប្រើចរន្ត ៦ អំពែ", "It does not use 6 A of current",
                ease_out(seg(lt, t_a, t_a + 0.5)), ease_io(seg(lt, t_a + 0.8, t_a + 1.4)))
    tg = t_a + 1.6
    strike_card(img, (820, 700, 1820, 860), "តង់ស្យុងកំណត់ = ៦ វ៉ុល", "6V = the voltage it is designed to run at",
                ease_out(seg(lt, tg, tg + 0.5)), good=True)
    heading(img, "៦ វ៉ុល មិនមែន…", "6V does not mean…", lt)


def scene_series(img, lt, dur):
    to = card(img, R_AA, (70, 190, 1210, 832), lt, dur, zoom=(1.0, 1.05), focus=(0.45, 0.45))
    t_b = cue("series", "ថ្ម មួយក្បៀសប្រាំ", dur)
    t_4 = cue("series", "បួនគ្រាប់", dur)
    t_s = cue("series", "តភ្ជាប់ជាស៊េរី", dur)
    T.pin_ring(img, to((345, 395)), lt, t_b, col=AMBER, r=60)
    f = mono(52)
    for i in range(4):
        k = ease_out(seg(lt, t_b + 0.3 + i * 0.35, t_b + 0.7 + i * 0.35))
        y = 270 + i * 110
        if k > 0:
            panel(img, (1330, y - 42, 1620, y + 42), k, col=(70, 110, 200))
            draw_text(img, (1475, y), "1.5 V", f, WHITE, k, anchor="mm")
            T.note((1330, y - 42, 1620, y + 42), f"cell{i}", k)
            if i > 0:
                draw_text(img, (1290, y - 55), "+", font(48), AMBER, k, anchor="mm")
    ks = ease_out(seg(lt, t_4 + 0.6, t_4 + 1.1))
    if ks > 0:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line(((1300, 708), (1650, 708)), fill=AMBER + (255,), width=4)
        paste_alpha(img, lay, (0, 0), ks)
        draw_text(img, (1475, 770), "= 6 V", mono(64), AMBER, ks, anchor="mm")
        T.note((1360, 730, 1590, 810), "sum", ks)
        T.pin_ring(img, to((1380, 178)), lt, t_4 + 0.6, col=GREEN, r=70)
    chip_at(img, "តភ្ជាប់ជាស៊េរី", "Series connection", (1475, 920), lt, t_s, size=36)
    heading(img, "ថ្ម ៤ គ្រាប់ = ៦ វ៉ុល", "4 × AA in series", lt)


# ================================================================ 19-21 voltage and speed
def bench(img, lt, vtext, speed_fn, a=1.0):
    p = psu(img, (150, 300, 720, 790), vtext, a)
    m = motor(img, 1160, 560, 0.95, a)
    wire(img, [p["plus"], (p["plus"][0], 880), (900, 880), (900, m["t2"][1]), m["t2"]], (220, 40, 40), a)
    wire(img, [p["minus"], (p["minus"][0], 920), (940, 920), (940, m["t1"][1]), m["t1"]], (30, 30, 34), a)
    sx, sy = m["shaft"]
    wire(img, [(sx, sy), (1560, sy)], (200, 205, 212), a, w=13)
    sp = speed_fn(lt)
    prop(img, (1560, 560), 165, integ(speed_fn, lt), sp, a)
    return sp


def scene_v_low(img, lt, dur):
    t_q = cue("v_low", "តង់ស្យុងខុសៗគ្នា", dur)
    t_15 = cue("v_low", "មួយក្បៀសប្រាំ", dur)
    t_s = cue("v_low", "ម៉ូទ័រអាចវិលយឺត", dur)

    def spd(t):
        if t < t_15 + 0.4:
            return 0.0
        return 1.4 * (0.6 + 0.4 * math.sin(t * 3.1) ** 2)
    bench(img, lt, "1.50 V" if lt > t_15 else "0.00 V", spd)
    chip_at(img, "តង់ស្យុងខុសៗគ្នា?", "Different voltages?", (1400, 210), lt, t_q, size=38)
    chip_at(img, "វិលយឺត ឬមិនចាប់ផ្តើមវិល", "1.5V: slow, or may not start", (1500, 880), lt, t_s, size=32)
    heading(img, "តង់ស្យុង និងល្បឿន", "Voltage and speed", lt)


V4 = [("1.5V", (157, 200), None), ("3V", (993, 200), "បី វ៉ុល"), ("4.5V", (157, 670), "បួនក្បៀសប្រាំ"),
      ("6V · rated", (993, 670), "ផ្គត់ផ្គង់តង់ស្យុង ប្រាំមួយ")]      # source px of each panel's V display


def scene_v_up(img, lt, dur):
    box = (200, 175, 1720, 1030)
    to = card(img, R_4V, box, lt, dur, zoom=(1.0, 1.0))
    for i, (txt, sxy, ph) in enumerate(V4):
        t0 = 0.3 if ph is None else cue("v_up", ph, dur)
        T.pin_ring(img, to(sxy), lt, t0, col=AMBER if i < 3 else GREEN, r=60)
        qx, qy = box[0] + (i % 2) * 760, box[1] + (i // 2) * 427
        chip_at(img, txt, None, (qx + 0.8 * 760, qy + 0.13 * 427), lt, t0 + 0.2, size=34)
    t_f = cue("v_up", "ល្បឿនរបស់ម៉ូទ័រនឹងកើនឡើង", dur)
    chip_at(img, "តង់ស្យុងកើន → ល្បឿនកើន", "Higher voltage → faster", (960, 990), lt, t_f, size=32)
    heading(img, "បង្កើនតង់ស្យុង", "More voltage", lt)


def _light(u):
    v = u * 6
    return clamp01((v - 0.7) / 5.3) * 0.92


def _heavy(u):
    v = u * 6
    return clamp01((v - 1.4) / 4.6) * 0.62


def scene_v_load(img, lt, dur):
    to = graph(img, (110, 210, 1150, 960), 1.0, ("តង់ស្យុង", "Voltage (V)"), ("ល្បឿន", "Speed"))
    for i, v in enumerate(("1.5", "3", "4.5", "6")):
        x, y = to((i + 1) / 4, 0)
        draw_text(img, (x, y - 24), v, mono(24), MUTED, 1, anchor="mm")
    t_v = cue("v_load", "តង់ស្យុងគឺជាកត្តា", dur)
    t_l = cue("v_load", "បន្ទុកដែលម៉ូទ័រ", dur)
    kv = ease_io(seg(lt, 0.2, max(0.3, t_v + 1.0)))
    curve(img, to, _light, kv, CYAN)
    kh = ease_io(seg(lt, t_l, t_l + 1.2))
    curve(img, to, _heavy, kh, AMBER)
    if kv > 0.95:
        label(img, to(1.0, _light(1.0) + 0.07), "បន្ទុកស្រាល", 26, CYAN, 1, f=font(26), anchor="rm")
    if kh > 0.95:
        label(img, to(1.0, _heavy(1.0) - 0.08), "បន្ទុកធ្ងន់", 26, AMBER, 1, f=font(26), anchor="rm")
    draw_text(img, (1120, 240), "ក្រាបគំនិត · conceptual", font(22, "Medium"), MUTED, 1, anchor="ra")
    T.note((820, 232, 1120, 270), "conceptual", 1)
    u = (lt / 6.0) % 1.0
    spd = _light(u)
    x, y = to(u, spd)
    glow(img, (x, y), kv, CYAN, 10, 1.2)
    prop(img, (1510, 430), 150, integ(lambda t: 16 * _light((t / 6.0) % 1.0), lt), 16 * spd, 1, col=CYAN)
    display(img, (1390, 620, 1630, 690), f"{u * 6:.1f} V", col=(255, 60, 60), a=1)
    chip_at(img, "តង់ស្យុង → ល្បឿន", "Voltage affects motor speed", (1510, 790), lt, t_v, size=32)
    chip_at(img, "ល្បឿនអាស្រ័យលើបន្ទុកដែរ", "Speed also depends on load", (1510, 930), lt, t_l, size=32)


# ================================================================ 22-23 polarity + robot car
def scene_polarity(img, lt, dur):
    t_e = cue("polarity", "ប្តូរទិសដៅនៃការវិល", dur)
    t_sw = cue("polarity", "ប្តូរការតភ្ជាប់", dur) + 0.3
    t_i = cue("polarity", "ទិសដៅចរន្តអគ្គិសនី", dur)
    _, sp = flip_circuit(img, lt, t_sw, base=(0, 20), fan_xy=(1560, 640))
    chip_at(img, "ប៉ូល", "Polarity", (460, 420), lt, 0.4, size=36)
    if lt < t_sw + 0.3:
        chip_at(img, "ស្របទ្រនិចនាឡិកា", "Clockwise", (1560, 300), lt, t_e, size=34)
    else:
        chip_at(img, "ច្រាសទ្រនិចនាឡិកា", "Counterclockwise", (1560, 300), lt, t_sw + 0.4, size=34)
    draw_text(img, (1560, 880), "viewed from the shaft end", font(20, "Medium"), MUTED, 1, anchor="mm")
    T.note((1430, 868, 1690, 892), "view", 1)
    chip_at(img, "ប្តូរប៉ូល = ប្តូរទិសវិល", "Reverse Polarity = Reverse Direction", (900, 960), lt, t_i, size=34)
    heading(img, "ប្តូរទិសដៅ", "Changing direction", lt)


def car(img, x, ground, roll, a=1.0, s=1.35):
    r = 82 * s
    y = ground - r
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 280 * s, y - 150 * s, x + 280 * s, y - 30 * s), 26, fill=(40, 120, 200, 255),
                        outline=(160, 210, 255, 255), width=4)
    d.rounded_rectangle((x - 150 * s, y - 250 * s, x + 120 * s, y - 150 * s), 18, fill=(26, 90, 60, 255),
                        outline=(90, 200, 140, 255), width=3)
    for i in range(6):
        d.rectangle((x + (-130 + i * 40) * s, y - 256 * s, x + (-120 + i * 40) * s, y - 246 * s), fill=(30, 30, 30, 255))
    paste_alpha(img, lay, (0, 0), a)
    motor(img, x + 30 * s, y - 90 * s, 0.34 * s, a)
    wheel(img, (x - 200 * s, y), r, roll, a)
    wheel(img, (x + 200 * s, y), r, roll, a)


def scene_robot_car(img, lt, dur):
    ground = 960
    t_t = cue("robot_car", "ទិសដៅកម្លាំងបង្វិល", dur)
    t_go = cue("robot_car", "រថយន្តរ៉ូបូត", dur)
    t_f = cue("robot_car", "ទៅមុខ", dur)
    t_b = cue("robot_car", "ថយក្រោយ", dur)
    back = max(0.8, dur - t_b - 0.1)
    x = 860 + 300 * ease_io(seg(lt, t_go, t_b)) - 400 * ease_io(seg(lt, t_b, t_b + back))
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(((80, ground), (1840, ground)), fill=(110, 130, 140, 255), width=4)
    paste_alpha(img, lay, (0, 0), 1)
    car(img, x, ground, (x - 860) / (82 * 1.35))
    k = ease_out(seg(lt, t_t, t_t + 0.5))
    if k > 0:
        rot_arrow(img, (860, 290), 70, True, k, AMBER, start=-160, span=240)
        rot_arrow(img, (1060, 290), 70, False, k, CYAN, start=-80, span=240)
        caption(img, (960, 420), "ទិសកម្លាំងបង្វិលប្តូរ", "Torque direction reverses", k, size=30)
    chip_at(img, "ទៅមុខ →", "Forward", (1560, 330), lt, t_f, size=40)
    chip_at(img, "← ថយក្រោយ", "Backward", (360, 330), lt, t_b, size=40)
    heading(img, "រថយន្តរ៉ូបូត", "Robot car", lt)


# ================================================================ 24-27 current, load, torque
def pulley_rig(img, cx, cy, s, ang, lift, a=1.0, weight=1.0):
    """Motor + front pulley on its shaft + string + weight (lift 0..1 = how high the weight is)."""
    m = motor(img, cx, cy, s, a)
    px, py = m["shaft"][0] + 70 * s, cy
    r = 70 * s
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((px - r, py - r, px + r, py + r), fill=(90, 96, 104, 255), outline=(200, 205, 212, 255), width=4)
    d.line(((px, py), (px + r * 0.9 * math.cos(ang), py + r * 0.9 * math.sin(ang))), fill=AMBER + (255,), width=6)
    wy = py + 300 * s - 170 * s * lift
    d.line(((px + r, py), (px + r, wy)), fill=(220, 220, 220, 255), width=3)
    ww = 90 * s * (0.8 + 0.4 * weight)
    d.rounded_rectangle((px + r - ww / 2, wy, px + r + ww / 2, wy + ww), 8, fill=(110, 110, 118, 255),
                        outline=(180, 180, 190, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)
    return m, (px + r, wy + ww / 2)


TRIO = [("ចរន្តអគ្គិសនី", "Current (A)", "ចរន្តអគ្គិសនី"), ("បន្ទុក", "Mechanical Load", "បន្ទុក"),
        ("កម្លាំងបង្វិល", "Torque (N·m)", "កម្លាំងបង្វិលរបស់ម៉ូទ័រ")]


def scene_no_load(img, lt, dur):
    for i, (kh, en, ph) in enumerate(TRIO):
        chip_at(img, kh, en, (760 + i * 420, 200), lt, cue("no_load", ph, dur), size=32)
    t_n = cue("no_load", "គ្មានបន្ទុក", dur)
    t_h = cue("no_load", "វត្ថុធ្ងន់", dur)
    kn = ease_out(seg(lt, t_n - 0.3, t_n + 0.3))
    if kn > 0:
        panel(img, (110, 300, 930, 960), kn)
        m = motor(img, 360, 600, 0.75, kn)
        sx, sy = m["shaft"]
        wire(img, [(sx, sy), (620, sy)], (200, 205, 212), kn, w=11)
        prop(img, (640, 600), 110, lt * 14, 14, kn)
        dial(img, (780, 420), 80, 0.18 + 0.02 * math.sin(lt * 7), kn)
        caption(img, (520, 860), "គ្មានបន្ទុក · ចរន្តតិច", "No-load current: low", kn, size=32)
    kh = ease_out(seg(lt, t_h - 0.3, t_h + 0.3))
    if kh > 0:
        panel(img, (990, 300, 1810, 960), kh)
        lift = ((lt - t_h) * 0.18) % 1.0 if lt > t_h else 0.0
        pulley_rig(img, 1210, 520, 0.75, -lt * 2.5, lift, kh)
        dial(img, (1660, 420), 80, 0.55 + 0.03 * math.sin(lt * 5), kh)
        caption(img, (1400, 860), "មានបន្ទុក · ចរន្តច្រើន", "With load: higher current", kh, size=32)
    heading(img, "ចរន្ត និងបន្ទុក", "Current & load", lt)


def scene_load_graph(img, lt, dur):
    to = graph(img, (110, 210, 1150, 960), 1.0, ("បន្ទុក (កម្លាំងបង្វិល)", "Load (torque)"), ("ល្បឿន / ចរន្ត", "Speed / Current"))
    t_s = cue("load_graph", "ល្បឿនម៉ូទ័រអាចថយចុះ", dur)
    t_i = cue("load_graph", "ចរន្តអគ្គិសនីដែលឆ្លងកាត់", dur)
    ks = ease_io(seg(lt, t_s, t_s + 1.2))
    ki = ease_io(seg(lt, t_i, t_i + 1.2))
    curve(img, to, lambda u: 0.9 * (1 - u), ks, CYAN)
    curve(img, to, lambda u: 0.12 + 0.82 * u, ki, AMBER)
    if ks > 0.95:
        label(img, to(0.02, 0.98), "ល្បឿន · speed", 26, CYAN, 1, f=font(26), anchor="lm")
    if ki > 0.95:
        label(img, to(0.62, 0.98), "ចរន្ត · current", 26, AMBER, 1, f=font(26), anchor="lm")
    draw_text(img, (1120, 240), "ក្រាបគំនិត · conceptual", font(22, "Medium"), MUTED, 1, anchor="ra")
    T.note((820, 232, 1120, 270), "conceptual", 1)
    u = 0.5 - 0.42 * math.cos(lt * 0.9)
    k_m = ease_out(seg(lt, 0.2, 0.8))
    lay = T.light_layer(img)
    x0, y0 = to(u, 0)
    x1, y1 = to(u, 1.0)
    ImageDraw.Draw(lay).line(((x0, y0), (x1, y1)), fill=(255, 255, 255, 90), width=2)
    paste_alpha(img, lay, (0, 0), k_m)
    if ks > 0.5:
        glow(img, to(u, 0.9 * (1 - u)), 1, CYAN, 9, 1.2)
    if ki > 0.5:
        glow(img, to(u, 0.12 + 0.82 * u), 1, AMBER, 9, 1.2)
    pulley_rig(img, 1380, 380, 0.62, -integ(lambda t: 3.5 * (1 - (0.5 - 0.42 * math.cos(t * 0.9))), lt), 0.4, k_m, weight=u)
    dial(img, (1500, 830), 85, 0.12 + 0.82 * u, k_m)
    heading(img, "បន្ទុកកើនឡើង", "More load", lt)


def scene_torque(img, lt, dur):
    t_t = cue("torque", "ថក", dur)
    t_a = cue("torque", "ជុំវិញអ័ក្ស", dur)
    cx, cy, r = 700, 560, 230
    ang = -integ(lambda t: 0.8 if t > t_t else 0.0, lt)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 66, 74, 255), outline=(200, 205, 212, 255), width=6)
    for j in range(4):
        th = ang + j * math.pi / 2
        d.line(((cx, cy), (cx + r * 0.9 * math.cos(th), cy + r * 0.9 * math.sin(th))), fill=(120, 126, 134, 255), width=8)
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(200, 205, 212, 255))
    paste_alpha(img, lay, (0, 0), 1)
    kf = ease_out(seg(lt, t_t + 0.2, t_t + 0.7))
    kr = ease_out(seg(lt, t_a, t_a + 0.5))
    T.arrow(img, (cx, cy), (cx + r, cy), kr, CYAN, 5, 18)
    label(img, (cx + r / 2, cy + 36), "r", 40, CYAN, kr, f=font(40), name="r")
    T.arrow(img, (cx + r + 14, cy + 60), (cx + r + 14, cy - 170), kf, GREEN, 8, 24)
    label(img, (cx + r + 60, cy - 120), "F", 44, GREEN, kf, f=font(44), name="F")
    rot_arrow(img, (cx, cy), r + 60, False, kf, AMBER, start=200, span=120)
    label(img, (cx - r - 40, cy - r + 10), "τ", 52, AMBER, kf, f=mono(52), name="tau")
    k = ease_out(seg(lt, t_t, t_t + 0.5))
    if k > 0:
        panel(img, (1150, 250, 1810, 470), k, col=AMBER)
        draw_text(img, (1480, 360), "τ = F × r", mono(80), AMBER, k, anchor="mm")
        T.note((1150, 250, 1810, 470), "formula", k)
    chip_at(img, "ថក ឬកម្លាំងបង្វិល", "Torque (N·m)", (1480, 580), lt, t_t, size=40)
    ka = ease_out(seg(lt, t_a, t_a + 0.5))
    if ka > 0:
        caption(img, (1480, 730), "F = កម្លាំង", "force (N)", ka, size=32)
        caption(img, (1480, 870), "r = ចម្ងាយពីអ័ក្ស", "distance from the axis (m)", ka, size=32)
    heading(img, "ថក", "Torque", lt)


def scene_stall(img, lt, dur):
    t_h = cue("stall", "បន្ទុកធ្ងន់ពេក", dur)
    t_x = cue("stall", "មិនអាចវិលបាន", dur)
    t_i = cue("stall", "ចរន្តអគ្គិសនីអាចកើនឡើងខ្លាំង", dur)
    t_d = cue("stall", "ឡើងកម្តៅ", dur)
    heat = ease_io(seg(lt, t_i, t_d + 1.0))
    spin = 1 - ease_io(seg(lt, t_h, t_x))
    ang = -integ(lambda t: 3.0 * (1 - ease_io(seg(t, t_h, t_x))), lt)
    m, wxy = pulley_rig(img, 640, 470, 1.0, ang, 0.35 * spin, 1.0, weight=0.6 + 2.2 * ease_io(seg(lt, t_h - 0.3, t_h + 0.6)))
    motor(img, 640, 470, 1.0, 1.0, heat=heat)
    if heat > 0.2:                                              # heat shimmer above the can
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for j in range(3):
            pts = [(520 + j * 110 + 14 * math.sin(lt * 5 + yy * 0.06), 340 - yy) for yy in range(0, 120, 6)]
            d.line(pts, fill=(255, 120, 60, int(200 * heat)), width=5)
        paste_alpha(img, lay, (0, 0), 1)
    chip_at(img, "ធ្ងន់ពេក", "Too heavy", (wxy[0] - 230, wxy[1]), lt, t_h + 0.3, size=32)
    big_x(img, (912, 470), 40, ease_out(seg(lt, t_x, t_x + 0.4)) * (0.6 + 0.4 * math.sin(lt * 6) ** 2))
    k_i = 0.25 + 0.75 * ease_io(seg(lt, t_i, t_i + 1.2))
    dial(img, (1480, 430), 130, k_i)
    chip_at(img, "ចរន្តជាប់គាំង", "Stall Current", (1480, 670), lt, t_i, size=40)
    k_d = ease_out(seg(lt, t_d, t_d + 0.5))
    if k_d > 0:
        warn_tri(img, (1290, 860), 50, k_d)
        caption(img, (1560, 845), "ឡើងកម្តៅ → ខូចខាត", "Overheating → damage", k_d, size=34)
    heading(img, "ម៉ូទ័រគាំង", "Motor stall", lt)


# ================================================================ 28-30 electrical power
def scene_power(img, lt, dur):
    t_q = cue("power", "ថាមពលអគ្គិសនីក្នុងមួយវិនាទី", dur)
    t_p = cue("power", "គណនាអានុភាព", dur)
    t_v = cue("power", "តង់ស្យុងគុណ", dur)
    chip_at(img, "ថាមពលក្នុងមួយវិនាទី?", "Energy used per second?", (960, 250), lt, t_q, size=40)
    motor_hero(img, lt, 960, 560, 300, 0.0, 1 - ease_io(seg(lt, t_p - 0.5, t_p)))
    f = mono(150)
    parts = [("P", AMBER, t_p), (" = ", WHITE, t_v), ("V", CYAN, t_v), (" × ", WHITE, t_v + 0.4), ("I", GREEN, t_v + 0.8)]
    total = sum(text_w(p, f) for p, _, _ in parts)
    x = 960 - total / 2
    xs = {}
    for p, col, t0 in parts:
        k = ease_out(seg(lt, t0, t0 + 0.5))
        draw_text(img, (x, 520), p, f, col, k, anchor="lm")
        xs[p.strip()] = x + text_w(p, f) / 2
        x += text_w(p, f)
    T.note((960 - total / 2, 440, 960 + total / 2, 600), "P=VI", 1 if lt > t_p else 0)
    for key, kh, en, t0 in (("P", "អានុភាព", "Power (W)", t_p + 0.3), ("V", "តង់ស្យុង", "Voltage (V)", t_v + 0.2),
                            ("I", "ចរន្ត", "Current (A)", t_v + 1.0)):
        caption(img, (xs[key], 690), kh, en, ease_out(seg(lt, t0, t0 + 0.5)), size=34)
    chip_at(img, "អានុភាពអគ្គិសនីបញ្ចូល", "Electrical Input Power", (960, 900), lt, t_p + 0.5, size=38)
    heading(img, "អានុភាពអគ្គិសនី", "Electrical power", lt)


def scene_power_ex(img, lt, dur):
    t_6 = cue("power_ex", "ប្រាំមួយ វ៉ុល", dur)
    t_a = cue("power_ex", "សូន្យក្បៀសប្រាំ", dur)
    t_w = cue("power_ex", "បី វ៉ាត់", dur)
    kv = ease_out(seg(lt, t_6 - 0.3, t_6 + 0.3))
    ka = ease_out(seg(lt, t_a - 0.3, t_a + 0.3))
    panel(img, (250, 240, 830, 560), kv)
    display(img, (300, 300, 780, 440), "6.00 V", (255, 60, 60), kv)
    if kv > 0:
        caption(img, (540, 495), "តង់ស្យុង", None, kv, size=34)
    panel(img, (1090, 240, 1670, 560), ka)
    display(img, (1140, 300, 1620, 440), "0.50 A", (70, 230, 120), ka)
    if ka > 0:
        caption(img, (1380, 495), "ចរន្ត", None, ka, size=34)
    draw_text(img, (960, 400), "×", font(90), WHITE, ka, anchor="mm")
    f = mono(84)
    segs = [("P = 6 V", WHITE, t_6), (" × 0.5 A", WHITE, t_a), (" = 3 W", AMBER, t_w)]
    total = sum(text_w(s, f) for s, _, _ in segs)
    x = 960 - total / 2
    for s, col, t0 in segs:
        draw_text(img, (x, 720), s, f, col, ease_out(seg(lt, t0 + 0.2, t0 + 0.7)), anchor="lm")
        x += text_w(s, f)
    T.note((960 - total / 2, 670, 960 + total / 2, 770), "example", 1 if lt > t_6 + 0.4 else 0)
    k3 = ease_out(seg(lt, t_w + 0.2, t_w + 0.7))
    if k3 > 0:
        x1 = 960 + total / 2
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line(((x1 - text_w("3 W", f), 775), (x1, 775)), fill=AMBER + (255,), width=6)
        T.bloom(img, lay, 10, 1.2 * k3)
        paste_alpha(img, lay, (0, 0), k3)
    caption(img, (960, 900), "ឧទាហរណ៍", "Illustrative example", ease_out(seg(lt, 0.2, 0.7)), size=32)
    heading(img, "ឧទាហរណ៍", "Example", lt)


def scene_losses(img, lt, dur):
    t_n = cue("losses", "មិនមែនថាមពល", dur)
    t_h = cue("losses", "កម្តៅ", dur)
    t_f = cue("losses", "ការកកិត", dur)
    T.block(img, (110, 380, 520, 560), "ថាមពលអគ្គិសនី", "Electrical energy in", 1.0, AMBER, size=36)
    motor_hero(img, lt, 960, 470, 300)
    ko = ease_out(seg(lt, t_n, t_n + 0.5))
    T.block(img, (1400, 380, 1810, 560), "ថាមពលមេកានិច", "Mechanical energy out", ko, CYAN, size=36)
    AU.flow_pulse(img, [(530, 470), (780, 470)], lt, 1.0, col=AMBER, period=1.0)
    if ko > 0:
        AU.flow_pulse(img, [(1140, 470), (1390, 470)], lt, ko, col=CYAN, period=1.0)
    for (t0, box, kh, en, col) in ((t_h, (560, 800, 940, 960), "កម្តៅ", "Heat", RED),
                                   (t_f, (980, 800, 1360, 960), "ការកកិត", "Friction", AMBER)):
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k > 0:
            cx = (box[0] + box[2]) / 2
            AU.flow_pulse(img, [(960, 620), (cx, 700), (cx, 790)], lt, k, col=col, period=1.1)
            T.block(img, box, kh, en, k, col, size=36)
    heading(img, "ថាមពលបាត់បង់", "Energy losses", lt)


# ================================================================ 31-33 Arduino + motor driver
def scene_arduino(img, lt, dur):
    pl = place(0.5, 620, 580)
    draw_uno(img, pl)
    t_q = cue("arduino", "តើយើងត្រូវធ្វើដូចម្តេច", dur)
    t_x = cue("arduino", "យើងមិនគួរភ្ជាប់", dur)
    t_g = cue("arduino", "ជីភីអាយអូ ព្រិន", dur)
    t_i = cue("arduino", "ចរន្តច្រើនជាង", dur)
    m = motor(img, 1480, 600, 0.9)
    p9 = dpin(pl, 9)
    gnd = AU.P(pl, "GND")
    w1 = [p9, (p9[0], 270), (1300, 270), (1300, m["t1"][1]), m["t1"]]
    w2 = [gnd, (gnd[0], 900), (1300, 900), (1300, m["t2"][1]), m["t2"]]
    kw = ease_out(seg(lt, 0.2, 0.8))
    wire(img, w1, (220, 40, 40), kw)
    wire(img, w2, (30, 30, 34), kw)
    T.pin_ring(img, p9, lt, t_g, col=AMBER, r=14)
    chip_at(img, "ជីភីអាយអូ ព្រិន", "GPIO pin: about 20 mA (max 40 mA)", (840, 175), lt, t_g, size=32)
    chip_at(img, "បញ្ជាល្បឿន និងទិសដៅ?", "Control speed & direction?", (1480, 400), lt, t_q, size=34)
    big_x(img, (1000, 270), 46, ease_out(seg(lt, t_x, t_x + 0.4)))
    chip_at(img, "ម៉ូទ័រត្រូវការចរន្តច្រើនជាង", "A motor often needs hundreds of mA", (1480, 790), lt, t_i, size=32)
    heading(img, "បញ្ជាដោយ អាឌុយណូ", "Arduino control", lt)


def driver_board(img, box, a=1.0):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 14, fill=(150, 30, 60, 255), outline=(230, 120, 150, 255), width=3)
    d.rounded_rectangle((x0 + 100, y0 + 70, x1 - 100, y1 - 70), 8, fill=(25, 25, 28, 255))
    for i in range(7):
        for yy in (y0 + 14, y1 - 30):
            d.rectangle((x0 + 30 + i * 44, yy, x0 + 46 + i * 44, yy + 16), fill=(220, 190, 80, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, ((x0 + x1) / 2, (y0 + y1) / 2 - 14), "Motor Driver", font(28, "Medium"), WHITE, a, anchor="mm")
    draw_text(img, ((x0 + x1) / 2, (y0 + y1) / 2 + 22), "H-Bridge", font(20, "Medium"), MUTED, a, anchor="mm")
    T.note((x0 + 100, y0 + 70, x1 - 100, y1 - 70), "driver", a)


DRV = (820, 380, 1180, 660)


def scene_driver(img, lt, dur):
    pl = place(0.42, 400, 520)
    draw_uno(img, pl)
    t_d = cue("driver", "ម៉ូទ័រ ដ្រាយវ័រ", dur)
    t_s = cue("driver", "សញ្ញាបញ្ជា", dur)
    t_p = cue("driver", "ប្រភពថាមពលខាងក្រៅ", dur)
    t_m = cue("driver", "ទៅកាន់ម៉ូទ័រ", dur)
    kd = ease_out(seg(lt, t_d, t_d + 0.5))
    driver_board(img, DRV, kd)
    ks = ease_out(seg(lt, t_s, t_s + 0.5))
    for j, (n, txt) in enumerate(((9, "PWM"), (8, "IN1"), (7, "IN2"))):
        p = dpin(pl, n)
        yr, xr, yi = 270 + j * 15, 760 - j * 20, 440 + j * 50
        pts = [p, (p[0], yr), (xr, yr), (xr, yi), (DRV[0], yi)]
        wire(img, pts, CYAN, ks, w=4)
        if ks > 0.5:
            current_dots(img, pts, lt + j * 0.2, ks, CYAN, speed=200, gap=110, r=5)
        draw_text(img, (DRV[0] + 14, yi), txt, font(18, "Medium"), WHITE, ks * kd, anchor="lm")
    chip_at(img, "សញ្ញាបញ្ជា", "Control signals (PWM ~9, IN1 8, IN2 7)", (265, 830), lt, t_s, size=30)
    kp = ease_out(seg(lt, t_p, t_p + 0.5))
    pk = aa_pack(img, (820, 800, 1180, 980), kp)
    gnd = AU.P(pl, "GND")
    vm = [pk["plus"], (1240, pk["plus"][1]), (1240, 700), (1140, 700), (1140, DRV[3])]
    gnd_bus = [(gnd[0], gnd[1]), (gnd[0], 1020), (1270, 1020), (1270, pk["minus"][1]), pk["minus"]]
    wire(img, vm, (220, 40, 40), kp)
    wire(img, gnd_bus, (30, 30, 34), kp)
    wire(img, [(880, DRV[3]), (880, 740), (790, 740), (790, 1020)], (30, 30, 34), kp)
    if kp > 0:
        draw_text(img, (DRV[2] - 14, DRV[3] - 40), "VM", font(18, "Medium"), WHITE, kp * kd, anchor="rm")
        draw_text(img, (DRV[0] + 14, DRV[3] - 40), "GND", font(18, "Medium"), WHITE, kp * kd, anchor="lm")
        chip_at(img, "ប្រភពថាមពលខាងក្រៅ ៦ វ៉ុល", "External Power Supply 6V", (1590, 900), lt, t_p, size=30)
        label(img, (630, 992), "GND រួម · common ground", 22, MUTED, kp, f=font(22, "Medium"))
    chip_at(img, "ម៉ូទ័រ ដ្រាយវ័រ", "Motor Driver (e.g. TB6612FNG)", (1000, 300), lt, t_d, size=30)
    km = ease_out(seg(lt, t_m, t_m + 0.4))
    m = motor(img, 1560, 520, 0.8, kd)
    outs = [[(DRV[2], 470), (1300, 470), (1300, m["t1"][1]), m["t1"]], [(DRV[2], 570), (1300, 570), (1300, m["t2"][1]), m["t2"]]]
    wire(img, outs[0], (220, 40, 40), kd)
    wire(img, outs[1], (30, 30, 34), kd)
    if km > 0:
        current_dots(img, vm, lt, km)
        current_dots(img, outs[0], lt, km)
        current_dots(img, list(reversed(outs[1])), lt, km)
        rot_arrow(img, (m["shaft"][0] + 10, 520), 60, True, km, AMBER, start=-160, span=250, w=5)
    heading(img, "ម៉ូទ័រ ដ្រាយវ័រ", "Motor driver", lt)


def hbridge(img, box, state, lt, a=1.0):
    """H-bridge: 4 switches, motor in the middle. state 0: S1+S4 on (current left->right), 1: S3+S2 on."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    panel(img, box, a)
    top, bot = y0 + 90, y1 - 90
    lx, rx = x0 + 150, x1 - 150
    my = (top + bot) / 2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    grey = (120, 140, 150, 255)
    d.line(((lx, top), (rx, top)), fill=grey, width=5)
    d.line(((lx, bot), (rx, bot)), fill=grey, width=5)
    on = {"S1", "S4"} if state == 0 else {"S3", "S2"}
    sw = {"S1": (lx, top, my), "S2": (lx, my, bot), "S3": (rx, top, my), "S4": (rx, my, bot)}
    for name, (x, ya, yb) in sw.items():
        m1, m2 = ya + (yb - ya) * 0.3, ya + (yb - ya) * 0.7
        d.line(((x, ya), (x, m1)), fill=grey, width=5)
        d.line(((x, m2), (x, yb)), fill=grey, width=5)
        if name in on:
            d.line(((x, m1), (x, m2)), fill=GREEN + (255,), width=7)
        else:
            d.line(((x, m1), (x + 34, m2 - 8)), fill=(200, 80, 80, 255), width=6)
        d.ellipse((x - 6, m1 - 6, x + 6, m1 + 6), fill=WHITE + (255,))
    d.line(((lx, my), (rx, my)), fill=grey, width=5)
    mx = (lx + rx) / 2
    d.ellipse((mx - 60, my - 60, mx + 60, my + 60), fill=(30, 40, 46, 255), outline=CYAN + (255,), width=5)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (mx, my), "M", font(56), WHITE, a, anchor="mm")
    for name, (x, ya, yb) in sw.items():
        draw_text(img, (x - 30, (ya + yb) / 2), name, mono(26), MUTED, a, anchor="rm")
    draw_text(img, (mx, top - 34), "+6V", mono(28), RED, a, anchor="mm")
    draw_text(img, (mx, bot + 34), "GND", mono(28), MUTED, a, anchor="mm")
    if state == 0:
        path = [(mx - 120, top), (lx, top), (lx, my), (mx - 62, my), (mx + 62, my), (rx, my), (rx, bot), (mx + 120, bot)]
    else:
        path = [(mx + 120, top), (rx, top), (rx, my), (mx + 62, my), (mx - 62, my), (lx, my), (lx, bot), (mx - 120, bot)]
    current_dots(img, path, lt, a, AMBER, speed=200, gap=60, r=6)
    rot_arrow(img, (mx, my), 92, state == 0, a, AMBER, start=-160, span=230, w=5)
    T.note(box, "hbridge", a)


def scene_pwm_hbridge(img, lt, dur):
    t_p = cue("pwm_hbridge", "ភីដាប់បលយូអឹម", dur)
    t_s = cue("pwm_hbridge", "គ្រប់គ្រងល្បឿន", dur)
    t_h = cue("pwm_hbridge", "អេច ប្រ៊ីជ", dur)
    kp = ease_out(seg(lt, t_p - 0.2, t_p + 0.4))
    if kp > 0:
        dd = AU.duty(lt)
        box = (90, 220, 880, 520)
        x0, y0, x1, y1 = box
        panel(img, box, kp)
        hi, lo, per = y0 + 90, y1 - 50, (x1 - x0 - 60) / 4
        pts = []
        for c in range(4):
            xs = x0 + 30 + c * per
            pts += [(xs, lo), (xs, hi), (xs + per * dd, hi), (xs + per * dd, lo), (xs + per, lo)]
        T._glow_line(img, pts, AMBER, 5, kp)
        draw_text(img, ((x0 + x1) / 2, y0 + 42), f"PWM  {round(dd * 100):d}%", mono(36), AMBER, kp, anchor="mm")
        T.note((x0 + 200, y0 + 18, x1 - 200, y0 + 66), "duty", kp)
        ks = ease_out(seg(lt, t_s, t_s + 0.5))
        prop(img, (485, 720), 130, integ(lambda t: 16 * AU.duty(t), lt), 16 * dd, ks)
        chip_at(img, "ភីដាប់បលយូអឹម → ល្បឿន", "PWM: Pulse Width Modulation → speed", (485, 945), lt, t_s, size=30)
    kh = ease_out(seg(lt, t_h - 0.2, t_h + 0.4))
    state = 0 if ((lt - t_h) % 4.0) < 2.0 else 1
    hbridge(img, (1000, 200, 1820, 820), state, lt, kh)
    chip_at(img, "អេច ប្រ៊ីជ → ទិសដៅ", "H-Bridge → direction", (1410, 945), lt, t_h + 0.2, size=32)
    heading(img, "ល្បឿន និងទិសដៅ", "Speed & direction", lt)


# ================================================================ 34-35 safety
def icon_over(img, c, a):
    dial(img, c, 70, 0.92, a, unit="V")


def icon_stall(img, c, a):
    x, y = c
    motor(img, x - 20, y, 0.42, a, heat=0.8)
    big_x(img, (x + 85, y), 26, a)


def icon_gpio(img, c, a):
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rectangle((x - 110, y - 40, x - 60, y + 40), fill=(20, 110, 130, 255))
    for i in range(3):
        d.rectangle((x - 70, y - 30 + i * 25, x - 56, y - 20 + i * 25), fill=(200, 200, 205, 255))
    d.line(((x - 56, y - 5), (x + 20, y - 5)), fill=(220, 40, 40, 255), width=6)
    paste_alpha(img, lay, (0, 0), a)
    motor(img, x + 70, y, 0.3, a)
    big_x(img, (x - 20, y - 5), 24, a)


def icon_diode(img, c, a):
    """Flyback diode across the motor: cathode (bar) to the + side."""
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(((x - 90, y - 60), (x + 90, y - 60)), fill=(220, 40, 40, 255), width=5)
    d.line(((x - 90, y + 60), (x + 90, y + 60)), fill=(150, 150, 160, 255), width=5)
    d.line(((x - 60, y - 60), (x - 60, y + 60)), fill=(150, 150, 160, 255), width=4)
    d.line(((x + 60, y - 60), (x + 60, y + 60)), fill=(150, 150, 160, 255), width=4)
    d.ellipse((x - 92, y - 30, x - 28, y + 30), fill=(30, 40, 46, 255), outline=CYAN + (255,), width=4)
    d.polygon([(x + 40, y + 18), (x + 80, y + 18), (x + 60, y - 14)], fill=AMBER + (255,))     # anode below, points up
    d.line(((x + 38, y - 16), (x + 82, y - 16)), fill=AMBER + (255,), width=6)                # cathode bar to +
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x - 60, y), "M", font(30), WHITE, a, anchor="mm")
    draw_text(img, (x + 104, y - 60), "+", font(30), RED, a, anchor="lm")


SAFETY = [("ទីមួយ", icon_over, "កុំផ្គត់ផ្គង់លើសតង់ស្យុងកំណត់", "Avoid Overvoltage"),
          ("ទីពីរ", icon_stall, "កុំរារាំងអ័ក្សម៉ូទ័រ", "Avoid Motor Stall"),
          ("ទីបី", icon_gpio, "កុំភ្ជាប់ផ្ទាល់នឹង GPIO", "Do Not Connect Directly to GPIO"),
          ("ទីបួន", icon_diode, "ការពារតង់ស្យុងពីរបុំខ្សែ", "Inductive Voltage Protection (flyback diode)")]


def safety_tiles(img, lt, times):
    for i, ((_, icon, kh, en), t0) in enumerate(zip(SAFETY, times)):
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        x0 = 100 + (i % 2) * 870
        y0 = 210 + (i // 2) * 420
        box = (x0, y0, x0 + 840, y0 + 380)
        panel(img, box, k, col=AMBER)
        warn_tri(img, (x0 + 56, y0 + 60), 26, k)
        icon(img, (x0 + 200, y0 + 220), k)
        draw_text(img, (x0 + 390, y0 + 190), kh, font(34), WHITE, k, anchor="lm")
        for j, ln in enumerate(en.replace(" (", "\n(").split("\n")):
            draw_text(img, (x0 + 390, y0 + 245 + j * 32), ln, font(22, "Medium"), MUTED, k, anchor="lm")
        draw_text(img, (x0 + 100, y0 + 62), f"{i + 1}", font(36), AMBER, k, anchor="mm")
        T.note((x0 + 380, y0 + 160, x0 + 830, y0 + 270), "safety:" + en, k)


def scene_safety1(img, lt, dur):
    safety_tiles(img, lt, (cue("safety1", "ទីមួយ", dur), cue("safety1", "ទីពីរ", dur), 99, 99))
    heading(img, "សុវត្ថិភាព", "Safety", lt)


def scene_safety2(img, lt, dur):
    safety_tiles(img, lt, (-9, -9, cue("safety2", "ទីបី", dur), cue("safety2", "និងទីបួន", dur)))
    heading(img, "សុវត្ថិភាព", "Safety", lt)


# ================================================================ 36-37 summary + end card
RECAP = [("តង់ស្យុង", "Voltage (V)", "ការយល់ដឹងពីតង់ស្យុង", (470, 420)), ("ចរន្តអគ្គិសនី", "Current (A)", "ចរន្តអគ្គិសនី ល្បឿន", (1450, 420)),
         ("ល្បឿន", "Speed", "ល្បឿន និង", (470, 690)), ("កម្លាំងបង្វិល", "Torque", "និងកម្លាំងបង្វិល", (1450, 690))]


def scene_summary(img, lt, dur):
    motor_hero(img, lt, 960, 540, 400)
    t_e = cue("summary", "អេឡិចត្រូម៉ាញេទិច", dur)
    chip_at(img, "អគ្គិសនី → មេកានិច", "Electromagnetism: electrical → mechanical", (960, 200), lt, t_e - 0.8, size=36)
    for kh, en, ph, xy in RECAP:
        t0 = cue("summary", ph, dur)
        k = ease_out(seg(lt, t0, t0 + 0.4))
        if k > 0:
            T._glow_line(img, [(960 + (-230 if xy[0] < 960 else 230), 540), (xy[0] + (160 if xy[0] < 960 else -160), xy[1])],
                         CYAN, 2, 0.6 * k)
        chip_at(img, kh, en, xy, lt, t0, size=36)
    t_f = cue("summary", "អេឡិចត្រូនិក រ៉ូបូត", dur)
    chip_at(img, "អេឡិចត្រូនិក · រ៉ូបូត · វិស្វកម្ម", "Electronics · Robotics · Engineering", (960, 930), lt, t_f, size=36)


END_HOLD = 4.5        # seconds the end card stays after the voice (render adds it to the last scene)
END_CHIPS = [("យល់ដឹងពីបច្ចេកវិទ្យា", "Understand Technology", "ការយល់ដឹង"),
             ("បង្កើតបច្ចេកវិទ្យា", "Build Technology", "បង្កើតអ្វីដែលថ្មី")]


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech Academy", "Right Start, Right Future",
            f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    t_card = (speak - PAD) * VO["end"].index("សិក្សាថិច") / len(VO["end"])
    ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
    if ka > 0:
        card(img, R_FAN, (210, 90, 1710, 934), lt, speak, a=ka, zoom=(1.08, 1.0))
        for i, (kh, en, ph) in enumerate(END_CHIPS):
            t0 = (speak - PAD) * VO["end"].index(ph) / len(VO["end"])
            chip_at(img, kh, en, (S.W / 2 + (i - 0.5) * 620, 960), lt, t0, ka, size=38)
    if lt < t_card:
        return
    lt2 = lt - t_card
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


SCENES = {"hook": scene_hook, "hook_flip": scene_hook_flip, "title": scene_title, "what": scene_what, "uses": scene_uses,
          "parts": scene_parts, "stator": scene_stator, "rotor": scene_rotor, "brushes": scene_brushes,
          "commutator": scene_commutator, "shaft": scene_shaft, "principle": scene_principle,
          "electromagnet": scene_electromagnet, "force": scene_force, "commutate": scene_commutate,
          "rotation": scene_rotation, "rated": scene_rated, "not_mean": scene_not_mean, "series": scene_series,
          "v_low": scene_v_low, "v_up": scene_v_up, "v_load": scene_v_load, "polarity": scene_polarity,
          "robot_car": scene_robot_car, "no_load": scene_no_load, "load_graph": scene_load_graph,
          "torque": scene_torque, "stall": scene_stall, "power": scene_power, "power_ex": scene_power_ex,
          "losses": scene_losses, "arduino": scene_arduino, "driver": scene_driver, "pwm_hbridge": scene_pwm_hbridge,
          "safety1": scene_safety1, "safety2": scene_safety2, "summary": scene_summary, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"parts": "exp", "stator": "exp", "rotor": "exp", "brushes": "exp", "commutator": "exp", "shaft": "exp",
            "principle": "field", "electromagnet": "field", "force": "field", "commutate": "field", "rotation": "field",
            "safety1": "safety", "safety2": "safety"}
HARD_CUT_INTO = set()
