"""HC-05 Bluetooth module lesson scenes (Arduino UNO series), motion style 4 `lab`. fn(img, lt, dur), 16:9 only.

Hero: the user's top-down HC-05 photo with its header rebuilt to the real 6 pins (assets/hc05_6pin.png, see
make_assets.py), the Tinkercad Uno R3 from arduino_uno/assets, code-drawn phone / robot car / L298N / resistors.
Timing: cue(scene, phrase, dur) = when Maly says the phrase (the test checks every phrase is in that line's vo).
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
import au_scenes as AU  # noqa: E402  (helpers only: chip_at, caption, code_panel, place/draw_uno, glow, ...)
from au_scenes import chip_at, caption, code_panel, panel_h, flow_pulse, glow, mono, place, draw_uno, dpin  # noqa: E402

A = D / "assets"
REF = A / "ref"
HC05 = A / "hc05_6pin.png"                 # 1774x887, antenna left, 6-pin header right
HW, HH = 1774, 887
MOTOR = D.parent / "arduino_uno" / "assets" / "DC-Motor.png"
# feature points on hc05_6pin.png (source px)
HXY = {"antenna": (215, 465), "chip": (660, 445), "chip2": (975, 445), "button": (1285, 245), "led": (1155, 665),
       "header": (1412, 462)}
HPINS = ["EN", "VCC", "GND", "TXD", "RXD", "STATE"]          # top -> bottom in the photo (ZS-040 order)
PIN_Y = [262, 342, 422, 502, 582, 662]
PIN_TIP_X = 1650
UNO_GND_TOP = (610, 48)                                     # GND next to pin 13 on uno.png
BT_BLUE = (30, 120, 235)

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


def heading(img, kh, en, lt, a=1.0):
    T.title_chip(img, kh, en, lt, a)


def label(img, xy, text, size=22, col=MUTED, a=1.0, anchor="mm", weight="Medium", note=True):
    """Small single-line label (Latin pin names, units)."""
    if a <= 0:
        return
    f = font(size, weight)
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    if note:
        w = text_w(text, f)
        x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
        T.note((x, xy[1] - size * 0.6, x + w, xy[1] + size * 0.6), "lbl:" + text, a)


# ---------------------------------------------------------------- HC-05 module (real photo)
@functools.lru_cache(maxsize=4)
def hc05_sprite(rot=False):
    sp = T.sprite(str(HC05), True)
    return sp.rotate(180) if rot else sp


def hc05(img, cx, cy, s, lt=99.0, delay=0.0, a=1.0, rot=False):
    """Draw the module at scale s centred on (cx, cy). Returns placement (x0, y0, s, rot)."""
    T.part(img, hc05_sprite(rot), cx, cy, HH * s, lt, delay, a, max_scale=s)
    return (cx - HW * s / 2, cy - HH * s / 2, s, rot)


def hpt(pl, xy):
    x0, y0, s, rot = pl
    x, y = xy
    if rot:
        x, y = HW - x, HH - y
    return (x0 + x * s, y0 + y * s)


def hfeat(pl, name):
    return hpt(pl, HXY[name])


def hpin(pl, name, tip=True):
    return hpt(pl, (PIN_TIP_X if tip else 1440, PIN_Y[HPINS.index(name)]))


def hled(img, pl, k, col=(255, 60, 60)):
    glow(img, hfeat(pl, "led"), k, col, r=max(5, 14 * pl[2]), strength=1.8)


def blink_fast(lt):
    return 1.0 if (lt * 2.5) % 1.0 < 0.5 else 0.0          # ~2.5 Hz: waiting to pair


def blink_double(lt):
    p = lt % 2.0                                            # two short flashes every 2 s: connected
    return 1.0 if (p < 0.12 or 0.3 < p < 0.42) else 0.0


# ---------------------------------------------------------------- drawn parts
def phone(img, cx, cy, h, a=1.0):
    """Smartphone body; returns the screen box."""
    w = h * 0.5
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if a > 0:
        sh = T.light_layer(img)
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24, x1 + 10, y1 + 28), w * 0.16, fill=(0, 0, 0, 170))
        paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), a)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0, y0, x1, y1), w * 0.16, fill=(24, 28, 34, 255), outline=(110, 120, 130, 255), width=3)
        d.rounded_rectangle((x0 + w * 0.05, y0 + h * 0.06, x1 - w * 0.05, y1 - h * 0.05), w * 0.06, fill=(12, 22, 36, 255))
        d.rounded_rectangle((cx - w * 0.12, y0 + h * 0.022, cx + w * 0.12, y0 + h * 0.035), 4, fill=(60, 66, 74, 255))
        paste_alpha(img, lay, (0, 0), a)
    return (x0 + w * 0.05, y0 + h * 0.06, x1 - w * 0.05, y1 - h * 0.05)


def pad_screen(img, sb, active=None, a=1.0, press=0.0):
    """Robot remote: arrows + stop. active in F/B/L/R/S."""
    if a <= 0:
        return
    x0, y0, x1, y1 = sb
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.58
    u = (x1 - x0) * 0.2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    pos = {"F": (cx, cy - u * 1.25), "B": (cx, cy + u * 1.25), "L": (cx - u * 1.25, cy), "R": (cx + u * 1.25, cy), "S": (cx, cy)}
    for k, (x, y) in pos.items():
        on = k == active
        fill = (CYAN + (255,)) if on else (30, 44, 58, 255)
        d.rounded_rectangle((x - u * 0.55, y - u * 0.55, x + u * 0.55, y + u * 0.55), u * 0.2, fill=fill,
                            outline=(90, 130, 150, 255), width=2)
        c = (10, 20, 30, 255) if on else (200, 220, 230, 255)
        r = u * 0.28
        if k == "F":
            d.polygon([(x, y - r), (x - r, y + r * 0.7), (x + r, y + r * 0.7)], fill=c)
        elif k == "B":
            d.polygon([(x, y + r), (x - r, y - r * 0.7), (x + r, y - r * 0.7)], fill=c)
        elif k == "L":
            d.polygon([(x - r, y), (x + r * 0.7, y - r), (x + r * 0.7, y + r)], fill=c)
        elif k == "R":
            d.polygon([(x + r, y), (x - r * 0.7, y - r), (x - r * 0.7, y + r)], fill=c)
        else:
            d.rectangle((x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7), fill=c)
    paste_alpha(img, lay, (0, 0), a)
    if active in pos and press > 0:
        x, y = pos[active]
        rr = u * (0.6 + 0.6 * press)
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((x - rr, y - rr, x + rr, y + rr), outline=CYAN + (int(220 * (1 - press)),), width=4)
        paste_alpha(img, g, (0, 0), a)
    draw_text(img, (cx, y0 + (y1 - y0) * 0.1), "Robot Control", font(int((x1 - x0) * 0.085), "Medium"), MUTED, a,
              anchor="mm")
    bt_logo(img, (cx, y0 + (y1 - y0) * 0.22), (x1 - x0) * 0.06, a)


def term_screen(img, sb, rows, a=1.0, title="Bluetooth Terminal", hl=None):
    """Serial-terminal app: title bar + monospaced rows (hl = index of the highlighted row)."""
    if a <= 0:
        return
    x0, y0, x1, y1 = sb
    w = x1 - x0
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x1, y0 + w * 0.16), fill=(20, 60, 110, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x0 + w * 0.06, y0 + w * 0.08), title, font(int(w * 0.07), "Medium"), WHITE, a, anchor="lm")
    f = mono(max(10, int(w * 0.09)))
    for i, r in enumerate(rows):
        y = y0 + w * 0.26 + i * w * 0.13
        col = AMBER if i == hl else (CYAN if r.startswith(">") else (200, 215, 225))
        draw_text(img, (x0 + w * 0.06, y), r, f, col, a, anchor="lm")


def bt_logo(img, xy, r, a=1.0, glow_k=0.0):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((x - r, y - r, x + r, y + r), fill=BT_BLUE + (255,))
    s = r * 0.5
    w = max(2, int(r * 0.13))
    pts = [(x - s * 0.62, y - s * 0.5), (x + s * 0.62, y + s * 0.5), (x, y + s), (x, y - s), (x + s * 0.62, y - s * 0.5),
           (x - s * 0.62, y + s * 0.5)]
    d.line(pts, fill=(255, 255, 255, 255), width=w, joint="curve")
    if glow_k > 0:
        T.bloom(img, lay, r * 0.6, glow_k * a)
    paste_alpha(img, lay, (0, 0), a)


def radio(img, origin, ang, lt, a=1.0, col=CYAN, n=3, spread=34, rmax=320, period=1.3, r0=20):
    """Expanding radio arcs from origin towards angle `ang` (degrees, 0 = right, 90 = down)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = origin
    for k in range(n):
        p = ((lt / period) + k / n) % 1.0
        r = r0 + (rmax - r0) * p
        al = int(255 * (1 - p) ** 1.2)
        d.arc((x - r, y - r, x + r, y + r), ang - spread, ang + spread, fill=tuple(col) + (al,), width=5)
    T.bloom(img, lay, 8, 0.7 * a)
    paste_alpha(img, lay, (0, 0), a)


def fsk_wave(img, p0, p1, lt, a=1.0, bits="01000110", col=CYAN, amp=34):
    """Modulated radio wave between two points: frequency shifts with the bits (illustrative)."""
    if a <= 0:
        return
    (xa, ya), (xb, yb) = p0, p1
    n = 260
    pts, ph = [], 0.0
    for i in range(n + 1):
        u = i / n
        b = bits[int((u * len(bits) - lt * 2.0) % len(bits))]
        ph += (0.30 if b == "1" else 0.18)
        x, y = xa + (xb - xa) * u, ya + (yb - ya) * u
        env = math.sin(math.pi * u) ** 0.4
        pts.append((x, y - amp * env * math.sin(ph - lt * 9)))
    T._glow_line(img, pts, col, 4, a)


def resistor(img, c, horiz, bands, a=1.0, length=110):
    """Through-hole resistor body (beige, colour bands) centred at c."""
    if a <= 0:
        return
    x, y = c
    L, Wd = length, length * 0.3
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    box = (x - L / 2, y - Wd / 2, x + L / 2, y + Wd / 2) if horiz else (x - Wd / 2, y - L / 2, x + Wd / 2, y + L / 2)
    d.rounded_rectangle(box, Wd * 0.45, fill=(214, 190, 140, 255), outline=(120, 100, 70, 255), width=2)
    for i, col in enumerate(bands):
        o = -L * 0.28 + i * L * 0.16 if i < 3 else L * 0.3
        if horiz:
            d.rectangle((x + o - 5, y - Wd / 2 + 2, x + o + 5, y + Wd / 2 - 2), fill=col + (255,))
        else:
            d.rectangle((x - Wd / 2 + 2, y + o - 5, x + Wd / 2 - 2, y + o + 5), fill=col + (255,))
    paste_alpha(img, lay, (0, 0), a)


BROWN, BLACK, REDB, GOLD = (120, 70, 30), (20, 20, 20), (200, 30, 30), (200, 160, 40)


def l298n(img, xy, s, a=1.0):
    """L298N motor-driver board (top view, drawn)."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), s * 0.05, fill=(180, 30, 40, 255),
                        outline=(240, 90, 90, 255), width=2)
    d.rectangle((x - s * 0.3, y - s * 0.48, x + s * 0.3, y - s * 0.12), fill=(30, 32, 36, 255))
    for i in range(7):
        xx = x - s * 0.27 + i * s * 0.09
        d.line(((xx, y - s * 0.46), (xx, y - s * 0.14)), fill=(70, 74, 80, 255), width=2)
    for sx in (-1, 1):
        d.rectangle((x + sx * s * 0.47 - s * 0.07, y - s * 0.05, x + sx * s * 0.47 + s * 0.07, y + s * 0.3),
                    fill=(30, 90, 200, 255))
    d.rectangle((x - s * 0.22, y + s * 0.34, x + s * 0.22, y + s * 0.46), fill=(30, 90, 200, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y + s * 0.12), "L298N", font(max(12, int(s * 0.14)), "Medium"), WHITE, a, anchor="mm")


def battery(img, xy, w, h, a=1.0):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 10, fill=(30, 30, 34, 255), outline=AMBER + (255,), width=3)
    d.rectangle((x - w / 2, y - h / 2, x - w / 2 + w * 0.3, y + h / 2), fill=AMBER + (255,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x + w * 0.15, y), "+  −", font(int(h * 0.45), "Medium"), WHITE, a, anchor="mm")


@functools.lru_cache(maxsize=2)
def car_sprite():
    """Robot car, top view, front = up (chassis, 2 driven wheels, caster, battery, Uno, L298N, HC-05)."""
    W, H = 280, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((34, 20, W - 34, H - 20), 40, fill=(235, 190, 50, 255), outline=(120, 90, 20, 255), width=3)
    for x0 in (2, W - 34):
        d.rounded_rectangle((x0, 210, x0 + 32, 340), 8, fill=(20, 20, 22, 255))
        for yy in range(218, 336, 14):
            d.line(((x0 + 4, yy), (x0 + 28, yy)), fill=(60, 60, 64, 255), width=3)
    d.ellipse((W / 2 - 20, 30, W / 2 + 20, 70), fill=(150, 150, 155, 255), outline=(60, 60, 60, 255), width=2)
    d.rounded_rectangle((80, 78, 200, 120), 6, fill=(30, 30, 34, 255))
    d.rectangle((80, 78, 112, 120), fill=AMBER + (255,))
    d.rounded_rectangle((62, 132, 218, 236), 8, fill=(0, 110, 160, 255), outline=(150, 210, 230, 255), width=2)
    d.rectangle((70, 140, 100, 160), fill=(200, 200, 205, 255))
    d.rounded_rectangle((90, 252, 190, 330), 6, fill=(180, 30, 40, 255))
    d.rectangle((105, 256, 175, 286), fill=(30, 32, 36, 255))
    d.rounded_rectangle((196, 150, 236, 230), 5, fill=(30, 110, 190, 255))
    d.rectangle((200, 154, 232, 180), fill=(40, 140, 60, 255))
    return im


def car(img, xy, ang, s=1.0, a=1.0):
    """Robot car centred at xy, heading ang degrees clockwise from up."""
    if a <= 0:
        return
    sp = car_sprite()
    if abs(s - 1) > 1e-3:
        sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.LANCZOS)
    sp = sp.rotate(-ang, Image.BICUBIC, expand=True)
    x, y = xy
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).ellipse((x - sp.width * 0.42, y - sp.height * 0.42, x + sp.width * 0.42, y + sp.height * 0.46),
                               fill=(0, 0, 0, 120))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(20)), (0, 0), a)
    paste_alpha(img, sp, (x - sp.width / 2, y - sp.height / 2), a)


def icon(img, kind, xy, s, a=1.0, col=CYAN):
    """Line icons for Bluetooth devices: headphones, speaker, keyboard, mouse."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    c, f, w = tuple(col) + (255,), (14, 26, 32, 255), max(3, int(s * 0.05))
    if kind == "headphones":
        d.arc((x - s * 0.45, y - s * 0.5, x + s * 0.45, y + s * 0.4), 180, 360, fill=c, width=w * 2)
        for sx in (-1, 1):
            d.rounded_rectangle((x + sx * s * 0.45 - s * 0.12, y - s * 0.1, x + sx * s * 0.45 + s * 0.12, y + s * 0.32),
                                s * 0.06, fill=f, outline=c, width=w)
    elif kind == "speaker":
        d.rounded_rectangle((x - s * 0.3, y - s * 0.45, x + s * 0.3, y + s * 0.45), s * 0.08, fill=f, outline=c, width=w)
        d.ellipse((x - s * 0.18, y - s * 0.02, x + s * 0.18, y + s * 0.34), outline=c, width=w)
        d.ellipse((x - s * 0.08, y - s * 0.32, x + s * 0.08, y - s * 0.16), outline=c, width=w)
    elif kind == "keyboard":
        d.rounded_rectangle((x - s * 0.55, y - s * 0.25, x + s * 0.55, y + s * 0.25), s * 0.05, fill=f, outline=c, width=w)
        for r in range(3):
            for k in range(8):
                kx, ky = x - s * 0.46 + k * s * 0.12, y - s * 0.16 + r * s * 0.12
                d.rectangle((kx, ky, kx + s * 0.08, ky + s * 0.07), fill=c)
    elif kind == "mouse":
        d.rounded_rectangle((x - s * 0.22, y - s * 0.4, x + s * 0.22, y + s * 0.4), s * 0.2, fill=f, outline=c, width=w)
        d.line(((x, y - s * 0.4), (x, y - s * 0.1)), fill=c, width=w)
        d.line(((x - s * 0.22, y - s * 0.1), (x + s * 0.22, y - s * 0.1)), fill=c, width=w)
    T.bloom(img, lay, 6, 0.6 * a)
    paste_alpha(img, lay, (0, 0), a)


def mark(img, xy, ok, r=26, a=1.0):
    """Green check / red cross drawn with lines (no glyph needed)."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    col = GREEN if ok else RED
    d.ellipse((x - r, y - r, x + r, y + r), fill=(10, 18, 22, 235), outline=col + (255,), width=4)
    if ok:
        d.line(((x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)), fill=col + (255,),
               width=max(3, int(r * 0.18)), joint="curve")
    else:
        for sx in (-1, 1):
            d.line(((x - r * 0.4, y - sx * r * 0.4), (x + r * 0.4, y + sx * r * 0.4)), fill=col + (255,),
                   width=max(3, int(r * 0.18)))
    paste_alpha(img, lay, (0, 0), a)


def rchip(img, text, xy, lt, delay=0.0, a=1.0, size=26):
    """Resistor value chip in Menlo (the brand font has no Ω)."""
    k = ease_out(seg(lt, delay, delay + 0.45)) * a
    if k <= 0:
        return
    f = mono(size)
    w, h = text_w(text, f) + 36, size * 2
    x, y = xy[0] - w / 2, xy[1] - h / 2 + 10 * (1 - k)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x, y, x + w, y + h), 14, fill=(10, 18, 22, 215), outline=AMBER + (170,), width=2)
    paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (xy[0], y + h / 2), text, f, AMBER, k, anchor="mm")
    T.note((x, y, x + w, y + h), "r:" + text, k)


def token(img, xy, text, a=1.0, col=AMBER, size=40):
    """A data byte riding a wire / wave: glowing rounded tag."""
    if a <= 0:
        return
    f = mono(size)
    w = text_w(text, f) + size * 0.8
    x, y = xy
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x - w / 2, y - size * 0.75, x + w / 2, y + size * 0.75), size * 0.3,
                                          fill=(14, 20, 24, 240), outline=tuple(col) + (255,), width=3)
    T.bloom(img, lay, 10, 0.8 * a)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y), text, f, col, a, anchor="mm")


def wire(img, pts, col=(150, 165, 175), a=1.0, w=5, pulse=None, pcol=None):
    """Coloured wire; pulse = fraction along it (None: no pulse)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)
    if pulse is not None and 0 <= pulse <= 1:
        x, y = T._poly_point(pts, pulse)
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((x - 9, y - 9, x + 9, y + 9), fill=tuple(pcol or CYAN) + (255,))
        T.bloom(img, g, 12, 1.3 * a)
        paste_alpha(img, g, (0, 0), a)


def card(img, name, box, lt, dur, crop=None, delay=0.0, a=1.0, zoom=(1.0, 1.06), pop=True):
    """User reference image (optionally a crop of it) in a rounded frame with a slow push-in."""
    k = ease_out(seg(lt, delay, delay + 0.6)) if pop else 1.0
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    src = _ref(name, crop)
    z = zoom[0] + (zoom[1] - zoom[0]) * ease_io(lt / max(dur, 1e-6))
    sc = max(w / src.width, h / src.height) * z
    cw, ch = w / sc, h / sc
    left, top = (src.width - cw) / 2, (src.height - ch) / 2
    im = src.resize((w, h), Image.LANCZOS, box=(left, top, left + cw, top + ch)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=255)
    im.putalpha(m)
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 26, x1 + 8, y1 + 30), 30, fill=(0, 0, 0, 180))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(24)), (0, 0), k * a)
    dy = 20 * (1 - k)
    paste_alpha(img, im, (x0, y0 + dy), k * a)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + dy, x1 - 1, y1 - 1 + dy), 28, outline=CYAN + (130,), width=2)
    paste_alpha(img, lay, (0, 0), k * a)


@functools.lru_cache(maxsize=8)
def _ref(name, crop=None):
    im = Image.open(REF / name).convert("RGB")
    return im.crop(crop) if crop else im


HERO_B = ("hc05_design_sheet_b.png", (8, 6, 978, 541))       # big hero panel of the user's design sheets
HERO_A = ("hc05_design_sheet_a.png", (8, 6, 1006, 528))


# ================================================================ 00 hook: phone drives a robot car
def hook_state(lt, dur):
    """Car pose + active command from the VO: forward, backward, turn left / right, then stop."""
    tf, tb = cue("hook", "ទៅមុខ", dur), cue("hook", "ថយក្រោយ", dur)
    tt, ts = cue("hook", "បត់ឆ្វេងស្តាំ", dur), cue("hook", "ដោយមិនចាំបាច់", dur)
    tm = (tt + ts) / 2
    y = 600 - 170 * ease_io(seg(lt, tf, tb)) + 170 * ease_io(seg(lt, tb, tt))
    ang = -40 * ease_io(seg(lt, tt, tm)) + 80 * ease_io(seg(lt, tm, ts)) - 40 * ease_io(seg(lt, ts, ts + 0.8))
    cmd = None
    for t0, c in ((tf, "F"), (tb, "B"), (tt, "L"), (tm, "R"), (ts, "S")):
        if lt >= t0:
            cmd = c
    return y, ang, cmd, max(t for t in (tf, tb, tt, tm, ts, -9) if t <= lt) if lt >= tf else None


CMD_KH = {"F": ("ទៅមុខ", "F · Forward"), "B": ("ថយក្រោយ", "B · Backward"), "L": ("បត់ឆ្វេង", "L · Left"),
          "R": ("បត់ស្តាំ", "R · Right"), "S": ("ឈប់", "S · Stop")}


def scene_hook(img, lt, dur):
    y, ang, cmd, t0 = hook_state(lt, dur)
    sb = phone(img, 380, 560, 720)
    press = clamp01((lt - t0) / 0.5) if t0 is not None else 0.0
    pad_screen(img, sb, cmd, 1.0, press if press < 1 else 0.0)
    car(img, (1300, y), ang, 1.6)
    if cmd and cmd != "S":
        radio(img, (560, 330), math.degrees(math.atan2(y - 330, 1300 - 560)), lt, 1.0, rmax=560, spread=26, period=1.0)
    if cmd:
        kh, en = CMD_KH[cmd]
        chip_at(img, kh, en, (1300, 980), lt, t0, size=36)
    ts = cue("hook", "ដោយមិនចាំបាច់", dur)
    chip_at(img, "បញ្ជារ៉ូបូតដោយឥតខ្សែ", "Wireless Robot Control", (820, 140), lt, ts, size=38)


# ================================================================ 01 title
def scene_title(img, lt, dur):
    th = cue("title", "អេចស៊ី សូន្យប្រាំ ប៊្លូធូស", dur)
    ka = 1 - ease_io(seg(lt, th - 0.4, th + 0.2))
    if ka > 0:
        sb = phone(img, 420, 540, 560, ka)
        term_screen(img, sb, ["> ?"], ka)
        pl = place(0.48, 1430, 540)
        draw_uno(img, pl, a=ka)
        chip_at(img, "?", None, (920, 540), lt, 0.3, ka, size=80)
        tu = cue("title", "អាឌុយណូ ដោយរបៀបណា", dur)
        if lt > tu:
            T.pin_ring(img, AU.P(pl, "mcu"), lt, tu, a=ka, r=30)
    card(img, *HERO_B[:1], (400, 70, 1520, 717), lt, dur, crop=HERO_B[1], delay=th)
    CT.blur_in(img, (960, 830), "ម៉ូឌុលប៊្លូធូស HC-05", font(80), WHITE, lt, th + 0.2)
    CT.blur_in(img, (960, 930), "HC-05 Bluetooth Module", font(44, "Medium"), CYAN, lt, th + 0.4)
    if lt > th + 0.3:
        T.note((560, 770, 1360, 960), "title", 1)


# ================================================================ 02 wired vs wireless
def device(img, box, kh, en, a=1.0, col=CYAN):
    T.block(img, box, kh, en, a, col, size=30)


def scene_wired(img, lt, dur):
    tw, tr = cue("wired", "តាមរយៈខ្សែ", dur), cue("wired", "ដោយឥតខ្សែ", dur)
    k0 = ease_out(seg(lt, 0.2, 0.8))
    for side, (x0, t0) in enumerate(((100, tw), (1010, tr))):
        k = ease_out(seg(lt, t0, t0 + 0.6))
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x0, 260, x0 + 810, 860), 24, fill=(10, 20, 24, 150),
                                              outline=(CYAN if k > 0.5 else MUTED) + (150,), width=2)
        paste_alpha(img, lay, (0, 0), k0)
        a_box, b_box = (x0 + 50, 470, x0 + 290, 630), (x0 + 520, 470, x0 + 760, 630)
        device(img, a_box, "ឧបករណ៍ A", "Device A", k0)
        device(img, b_box, "ឧបករណ៍ B", "Device B", k0)
        if side == 0 and k > 0:
            pts = [(a_box[2], 550), (b_box[0], 550)]
            wire(img, pts, (120, 130, 140), k, 9, ((lt * 0.7) % 1.0))
        if side == 1 and k > 0:
            radio(img, (a_box[2] + 6, 550), 0, lt, k, rmax=230, spread=30)
        kh, en = (("តាមរយៈខ្សែ", "Wired Communication"), ("ដោយឥតខ្សែ", "Wireless Communication"))[side]
        chip_at(img, kh, en, (x0 + 405, 760), lt, t0, size=36)
    heading(img, "ការទំនាក់ទំនង", "Communication between devices", lt)


# ================================================================ 03 radio waves
def antenna(img, xy, h, a=1.0):
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(((x, y), (x, y - h)), fill=(190, 200, 210, 255), width=8)
    d.polygon([(x - 50, y + 40), (x + 50, y + 40), (x, y)], fill=(80, 90, 100, 255))
    d.ellipse((x - 12, y - h - 12, x + 12, y - h + 12), fill=CYAN + (255,))
    paste_alpha(img, lay, (0, 0), a)


def scene_waves(img, lt, dur):
    tem, tbt = cue("waves", "រលកអេឡិចត្រូម៉ាញេទិច", dur), cue("waves", "ប៊្លូធូស គឺជា", dur)
    antenna(img, (330, 640), 200)
    antenna(img, (1590, 640), 200)
    caption(img, (330, 760), "ឧបករណ៍បញ្ជូន", "Transmitter", 1, size=32)
    caption(img, (1590, 760), "ឧបករណ៍ទទួល", "Receiver", 1, size=32)
    k = ease_out(seg(lt, tem - 0.2, tem + 0.6))
    if k > 0:
        n, pts = 300, []
        for i in range(n + 1):
            u = i / n
            pts.append((380 + 1160 * u, 440 - 80 * math.sin(2 * math.pi * (u * 5 - lt * 1.2))))
        T._glow_line(img, pts[: int(n * k) + 1], CYAN, 4, 1)
    chip_at(img, "រលកអេឡិចត្រូម៉ាញេទិច", "Electromagnetic waves", (960, 600), lt, tem, size=36)
    kb = ease_out(seg(lt, tbt, tbt + 0.5))
    if kb > 0:
        bt_logo(img, (960, 820), 56, kb, 0.6)
        chip_at(img, "រលកវិទ្យុ · ចម្ងាយខ្លី", "Radio waves · short range", (960, 960), lt, tbt + 0.3, size=34)
    heading(img, "រលកវិទ្យុ", "Radio waves", lt)


# ================================================================ 04 Bluetooth 2.4 GHz
def scene_bt(img, lt, dur):
    bt_logo(img, (640, 520), 150, 1, 0.5 + 0.3 * math.sin(lt * 3) ** 2)
    for k in range(3):
        p = ((lt / 2.0) + k / 3) % 1
        r = 170 + 260 * p
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).ellipse((640 - r, 520 - r, 640 + r, 520 + r), outline=CYAN + (int(200 * (1 - p)),), width=3)
        paste_alpha(img, lay, (0, 0), 1)
    caption(img, (640, 760), "ប៊្លូធូស", "Bluetooth · wireless", 1, size=40)
    t = cue("bt", "ពីរចុចបួន", dur)
    AU._tile(img, (1180, 330, 1760, 700), "2.4 GHz", "ប្រេកង់រលកវិទ្យុ", "Radio frequency band", ease_out(seg(lt, t, t + 0.5)), AMBER)
    heading(img, "ប៊្លូធូស", "Bluetooth", lt)


# ================================================================ 05 Bluetooth devices
DEVICES = [("headphones", (440, 330), "កាសស្តាប់ត្រចៀក", "Headphones", "កាសស្តាប់ត្រចៀក"),
           ("speaker", (1480, 330), "ឧបករណ៍បំពងសំឡេង", "Speaker", "ឧបករណ៍បំពងសំឡេង"),
           ("keyboard", (440, 740), "ក្តារចុច", "Keyboard", "ក្តារចុច"),
           ("mouse", (1480, 740), "កណ្តុរ", "Mouse", "កណ្តុរកុំព្យូទ័រ")]


def scene_bt_devices(img, lt, dur):
    sb = phone(img, 960, 520, 400)
    bt_logo(img, ((sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2), 50, 1, 0.4)
    for kind, (x, y), kh, en, ph in DEVICES:
        t0 = cue("bt_devices", ph, dur)
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        flow_pulse(img, [(960 + (-130 if x < 960 else 130), y + (0 if y > 500 else 40)), (x + (150 if x < 960 else -150), y)],
                   lt, k, period=1.1)
        icon(img, kind, (x, y - 20), 170, k)
        caption(img, (x, y + 110), kh, en, k, size=32)
    t = cue("bt_devices", "ឧបករណ៍ឆ្លាតវៃ", dur)
    chip_at(img, "+ ឧបករណ៍ឆ្លាតវៃ", "+ smart devices", (960, 800), lt, t, size=30)
    t = cue("bt_devices", "គោលបំណងសំខាន់", dur)
    chip_at(img, "ផ្លាស់ប្តូរទិន្នន័យ ដោយមិនប្រើខ្សែ", "Short-range communication · no cables", (960, 960), lt, t, size=34)
    heading(img, "ប៊្លូធូស", "Bluetooth devices", lt)


# ================================================================ 06 what is HC-05
def scene_hc05(img, lt, dur):
    pl = hc05(img, 700, 560, 0.66, lt, 0.0)
    hled(img, pl, blink_fast(lt))
    rows = [("ម៉ូឌុលប៊្លូធូស", "Bluetooth module", "ប៊្លូធូស ម៉ូឌុល"), ("ប៊្លូធូស ក្លាសិក", "Bluetooth Classic (2.0 + EDR)", "ក្លាសិក"),
            ("ស៊ែរៀល ផត ប្រូហ្វាយ", "Serial Port Profile (SPP)", "ស៊ែរៀល ផត")]
    for i, (kh, en, ph) in enumerate(rows):
        chip_at(img, kh, en, (1620, 330 + i * 170), lt, cue("hc05", ph, dur), size=34)
    t = cue("hc05", "ស៊ែរៀល ផត", dur) + 0.9
    chip_at(img, "យូអាត", "UART interface", (1620, 840), lt, t, size=34)
    tm = cue("hc05", "មីក្រូកុងត្រូល័រ ដូចជា អាឌុយណូ", dur)
    radio(img, hfeat(pl, "antenna"), 180, lt, ease_out(seg(lt, tm, tm + 0.5)), rmax=200, spread=40)
    heading(img, "HC-05", "Bluetooth module", lt)


# ================================================================ 07 bridge: wireless <-> wired
def scene_bridge(img, lt, dur):
    sb = phone(img, 230, 580, 460)
    pad_screen(img, sb, "F")
    pl = hc05(img, 860, 580, 0.34)
    hled(img, pl, blink_double(lt))
    ul = place(0.42, 1580, 600)
    draw_uno(img, ul)
    tx, rx = hpin(pl, "TXD"), hpin(pl, "RXD")
    d10, d11 = dpin(ul, 10), dpin(ul, 11)
    wire(img, [tx, (1250, tx[1]), (1250, 250), (d10[0], 250), d10], GREEN, 1, 5, (lt * 0.6) % 1, GREEN)
    wire(img, [d11, (d11[0], 300), (1220, 300), (1220, rx[1]), rx], AMBER, 1, 5)
    radio(img, (360, 470), 0, lt, 1, rmax=300, spread=26)
    tw = cue("bridge", "ការទំនាក់ទំនងដោយឥតខ្សែ", dur)
    chip_at(img, "ឥតខ្សែ · ប៊្លូធូស", "Wireless (Bluetooth)", (520, 300), lt, tw, size=32)
    tc = cue("bridge", "តាមរយៈខ្សែ", dur)
    chip_at(img, "ខ្សែ · យូអាត", "Wired (UART)", (1250, 150), lt, tc, size=32)
    tb = cue("bridge", "ស្ពានតភ្ជាប់", dur)
    chip_at(img, "ស្ពានតភ្ជាប់", "Bridge", (860, 830), lt, tb, size=38)
    tn = cue("bridge", "មិនចាំបាច់គ្រប់គ្រង", dur)
    chip_at(img, "មិនចាំបាច់គ្រប់គ្រងប៊្លូធូស", "Arduino only reads serial data", (1580, 900), lt, tn, size=30)


# ================================================================ 08 components
def scene_parts(img, lt, dur):
    pl = hc05(img, 830, 540, 0.85)
    items = [("chip", "បន្ទះឈីបប៊្លូធូស", "Bluetooth chip", "បន្ទះឈីប", (700, 960)),
             ("antenna", "អង់តែន", "PCB antenna", "អង់តែនសម្រាប់", (280, 960)),
             ("led", "អំពូល LED", "Status LED", "អំពូល អិលអ៊ីឌី", (1160, 960)),
             ("header", "ព្រិន", "Connection pins", "និង ព្រិន", (1700, 540))]
    for key, kh, en, ph, xy in items:
        t0 = cue("parts", ph, dur)
        AU.callout(img, hfeat(pl, key), xy, kh, en, lt, t0, size=32)
        if key == "antenna" and lt > t0:
            radio(img, hfeat(pl, key), 180, lt, ease_out(seg(lt, t0, t0 + 0.5)), rmax=170, spread=40)
        if key == "led" and lt > t0:
            hled(img, pl, blink_fast(lt))
    heading(img, "សមាសធាតុ", "Components", lt)


# ================================================================ 09-10 the six pins
PIN_INFO = {"EN": ("EN / KEY · របៀបកំណត់", "configuration mode (depends on board)", "ឃី ឬ អ៊ីអិន"),
            "VCC": ("VCC · ថាមពល", "power input", "វីស៊ីស៊ី"),
            "GND": ("GND · ចំណុចយោង", "ground reference (0 V)", "ជីអិនឌី"),
            "TXD": ("TXD · បញ្ជូន", "transmit data", "ធីអិចឌី"),
            "RXD": ("RXD · ទទួល", "receive data", "អាអិចឌី"),
            "STATE": ("STATE · ស្ថានភាព", "connection status", "ស្ទេត")}
PIN_COL = {"EN": MUTED, "VCC": RED, "GND": (170, 180, 190), "TXD": GREEN, "RXD": AMBER, "STATE": CYAN}


def pins_scene(img, lt, dur, scene, shown):
    pl = hc05(img, 680, 560, 0.62)
    for i, name in enumerate(HPINS):
        kh, en, ph = PIN_INFO[name]
        tip = hpin(pl, name)
        ly = 240 + i * 126
        if name in shown:
            t0 = cue(scene, ph, dur)
            a = 1.0
        else:
            t0, a = -9.0, 0.45 if scene == "pins_ctrl" else 0.0
        if a <= 0:
            continue
        T.pin_ring(img, tip, lt, t0, PIN_COL[name], a, r=9)
        T.callout(img, tip, (1330, ly), kh, en, lt, t0 + 0.1, a, size=28)
    if scene == "pins_ctrl":
        ts = cue("pins_ctrl", "ស្ទេត", dur)
        hled(img, pl, blink_double(lt) if lt > ts else blink_fast(lt))
    heading(img, "ព្រិនទាំង ៦", "6 pins", lt)


def scene_pins_data(img, lt, dur):
    pins_scene(img, lt, dur, "pins_data", {"VCC", "GND", "TXD", "RXD"})


def scene_pins_ctrl(img, lt, dur):
    pins_scene(img, lt, dur, "pins_ctrl", {"EN", "STATE"})


# ================================================================ 11 phone sends 'F'
def scene_send_f(img, lt, dur):
    tp = cue("send_f", "ចុចប៊ូតុងទៅមុខ", dur)
    tf = cue("send_f", "តួអក្សរ អែហ្វ", dur)
    tw = cue("send_f", "ហ្វរវើដ", dur)
    sb = phone(img, 480, 560, 760)
    pad_screen(img, sb, "F" if lt > tp else None, 1, clamp01((lt - tp) / 0.6) if tp < lt < tp + 0.6 else 0.0)
    k = ease_out(seg(lt, tf, tf + 0.8))
    if k > 0:
        x = 700 + (1240 - 700) * k
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x - 140, 340, x + 140, 620), 30, fill=(12, 20, 26, 240), outline=AMBER + (255,), width=4)
        T.bloom(img, lay, 14, 0.8)
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x, 480), "F", mono(200), AMBER, k, anchor="mm")
        T.note((x - 140, 340, x + 140, 620), "F", k)
    chip_at(img, "តួអក្សរ F", "character 'F'", (1240, 720), lt, tf + 0.6, size=36)
    chip_at(img, "F = ទៅមុខ", "F = Forward", (1240, 870), lt, tw, size=36)
    tq = 0.3
    chip_at(img, "ទូរស័ព្ទ → អាឌុយណូ ?", "Phone → Arduino ?", (1240, 180), lt, tq, 1 - ease_io(seg(lt, tf - 0.3, tf)), size=34)


# ================================================================ 12 radio modulation -> antenna -> chip
def scene_radio(img, lt, dur):
    tm = cue("radio", "កែប្រែលក្ខណៈ", dur)
    ta = cue("radio", "អង់តែនរបស់", dur)
    tc = cue("radio", "ទាញយកទិន្នន័យដើម", dur)
    sb = phone(img, 260, 560, 560)
    term_screen(img, sb, ["> F"])
    pl = hc05(img, 1330, 560, 0.52)
    hled(img, pl, blink_double(lt))
    ant = hfeat(pl, "antenna")
    fsk_wave(img, (sb[2] + 30, 560), (ant[0] - 30, ant[1]), lt, ease_out(seg(lt, tm, tm + 0.6)))
    chip_at(img, "កែប្រែរលកវិទ្យុ", "Radio modulation", (640, 330), lt, tm, size=34)
    if lt > ta:
        T.pin_ring(img, ant, lt, ta, CYAN, r=26)
    AU.callout(img, ant, (ant[0], 870), "អង់តែនទទួល", "Antenna receives", lt, ta, size=32)
    if lt > tc:
        T.pin_ring(img, hfeat(pl, "chip"), lt, tc, AMBER, r=40)
    kb = ease_out(seg(lt, tc + 0.3, tc + 0.9))
    if kb > 0:
        T.bits(img, (1180, 250), lt, kb, "01000110", 40, tc + 0.3, AMBER)
        token(img, (1580, 250), "'F'", kb)
    AU.callout(img, hfeat(pl, "chip"), (1440, 900), "ទិន្នន័យដើម", "Data recovered: 'F'", lt, tc, size=32)


# ================================================================ 13 HC-05 -> UART -> Arduino
def scene_to_uno(img, lt, dur):
    tu = cue("to_uno", "យូអាត", dur)
    tr = cue("to_uno", "អាឌុយណូ អានទិន្នន័យ", dur)
    tp = cue("to_uno", "អនុវត្តតាមកម្មវិធី", dur)
    pl = hc05(img, 480, 600, 0.47)
    hled(img, pl, blink_double(lt))
    ul = place(0.5, 1440, 620)
    draw_uno(img, ul)
    tx, d10 = hpin(pl, "TXD"), dpin(ul, 10)
    pts = [tx, (1000, tx[1]), (1000, 260), (d10[0], 260), d10]
    wire(img, pts, GREEN, 1, 6)
    label(img, (tx[0] + 8, tx[1] - 24), "TXD", 22, GREEN, anchor="lm")
    label(img, (d10[0] + 14, 300), "D10 (RX)", 22, GREEN, anchor="lm")
    k = clamp01((lt - tu) / 1.6)
    if 0 < k < 1:
        token(img, T._poly_point(pts, k), "F", 1, GREEN, 34)
    chip_at(img, "យូអាត", "UART", (1000, 160), lt, tu, size=34)
    if lt > tr:
        T.pin_ring(img, AU.P(ul, "mcu"), lt, tr, AMBER, r=32)
    chip_at(img, "អាឌុយណូ អាន 'F'", "Arduino reads 'F'", (1440, 975), lt, tr, size=32)
    chip_at(img, "→ អនុវត្តកម្មវិធី", "→ runs our program", (480, 975), lt, tp, size=32)
    if lt > tp:
        glow(img, AU.P(ul, "L"), 1.0 if (lt * 2) % 1 < 0.5 else 0.0, r=8)


# ================================================================ 14 UART = serial, one bit at a time
F_BITS = [0, 1, 1, 0, 0, 0, 1, 0]          # 'F' = 0x46, LSB first


def scene_uart(img, lt, dur):
    tb = cue("uart", "ប៊ីតម្តងមួយៗ", dur)
    a_box, b_box = (140, 430, 500, 630), (1420, 430, 1780, 630)
    T.block(img, a_box, "ឧបករណ៍ A", "TX", 1, CYAN, size=32)
    T.block(img, b_box, "ឧបករណ៍ B", "RX", 1, CYAN, size=32)
    pts = [(a_box[2] + 4, 530), (b_box[0] - 4, 530)]
    wire(img, pts, (120, 140, 150), 1, 6)
    for j, b in enumerate(F_BITS):
        t0 = tb - 0.6 + j * 0.45
        u = clamp01((lt - t0) / 2.2)
        if 0 < u < 1:
            x = pts[0][0] + (pts[1][0] - pts[0][0]) * u
            token(img, (x, 530), str(b), 1, AMBER, 34)
    chip_at(img, "យូអាត", "Universal Asynchronous Receiver-Transmitter", (960, 250), lt, 0.3, size=40)
    chip_at(img, "ម្តងមួយប៊ីត", "one bit at a time (serial)", (960, 800), lt, tb, size=36)
    heading(img, "ទំនាក់ទំនងជាស៊េរី", "Serial communication", lt)


# ================================================================ 15 TX -> RX crossover + common GND
def scene_txrx(img, lt, dur):
    t_tx = cue("txrx", "ធីអិច មានន័យថា", dur)
    t_rx = cue("txrx", "អាអិច មានន័យថា", dur)
    t_x = cue("txrx", "ដូច្នេះ ធីអិច", dur)
    t_g = cue("txrx", "ជីអិនឌី រួមគ្នា", dur)
    L, R = (220, 300, 640, 820), (1280, 300, 1700, 820)
    T.block(img, L, "HC-05", None, 1, CYAN, size=40, top=True)
    T.block(img, R, "Arduino UNO", None, 1, CYAN, size=40, top=True)
    pins_l = {"TX": 470, "RX": 600, "GND": 740}
    pins_r = {"RX": 600, "TX": 470, "GND": 740}
    for name, y in pins_l.items():
        label(img, (L[2] - 24, y), name, 30, WHITE, anchor="rm")
        T.pin_ring(img, (L[2], y), lt, {"TX": t_tx, "RX": t_rx, "GND": t_g}[name], GREEN if name == "TX" else AMBER, r=10)
    for name, y in pins_r.items():
        label(img, (R[0] + 24, y), name, 30, WHITE, anchor="lm")
        T.pin_ring(img, (R[0], y), lt, {"TX": t_tx, "RX": t_rx, "GND": t_g}[name], GREEN if name == "TX" else AMBER, r=10)
    kx = ease_out(seg(lt, t_x, t_x + 0.6))
    if kx > 0:
        a1 = [(L[2] + 12, 470), (800, 470), (1120, 600), (R[0] - 12, 600)]
        a2 = [(R[0] - 12, 470), (1120, 470), (800, 600), (L[2] + 12, 600)]
        wire(img, a1, GREEN, kx, 6, (lt * 0.7) % 1, GREEN)
        wire(img, a2, AMBER, kx, 6, (lt * 0.7 + 0.5) % 1, AMBER)
    kg = ease_out(seg(lt, t_g, t_g + 0.6))
    if kg > 0:
        wire(img, [(L[2] + 12, 740), (R[0] - 12, 740)], (170, 180, 190), kg, 6)
    chip_at(img, "ធីអិច = បញ្ជូន", "TX = Transmit", (700, 190), lt, t_tx, size=34)
    chip_at(img, "អាអិច = ទទួល", "RX = Receive", (1220, 190), lt, t_rx, size=34)
    chip_at(img, "ធីអិច → អាអិច", "TX → RX (crossed)", (960, 900), lt, t_x, 1 - ease_io(seg(lt, t_g - 0.3, t_g)), size=34)
    chip_at(img, "ជីអិនឌី រួមគ្នា", "Common GND", (960, 900), lt, t_g, size=34)


# ================================================================ 16 baud rate, 9600 baud, 8N1 frame of 'F'
def scene_baud(img, lt, dur):
    tb = cue("baud", "បូដ រេត", dur)
    t96 = cue("baud", "ប្រាំបួនពាន់ប្រាំមួយរយ បូដ", dur)
    box = (120, 200, 1800, 640)
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 20, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
    paste_alpha(img, lay, (0, 0), 1)
    bits = [1, 0] + F_BITS + [1, 1]
    names = ["idle", "Start"] + [f"b{i}" for i in range(8)] + ["Stop", "idle"]
    cw = (x1 - x0 - 80) / len(bits)
    hi, lo = y0 + 150, y0 + 290
    prog = clamp01(lt / max(min(dur * 0.45, 5.0), 0.1))
    n = max(1, int(len(bits) * prog + 0.999))
    pts = []
    for i, b in enumerate(bits[:n]):
        xa, xb = x0 + 40 + i * cw, x0 + 40 + (i + 1) * cw
        y = hi if b else lo
        if pts and pts[-1][1] != y:
            pts.append((xa, y))
        pts += [(xa, y), (xb, y)]
    T._glow_line(img, pts, GREEN, 5, 1)
    f = mono(30)
    for i, (b, nm) in enumerate(zip(bits[:n], names)):
        cx = x0 + 40 + (i + 0.5) * cw
        if nm not in ("idle",):
            draw_text(img, (cx, hi - 50), str(b), mono(36), AMBER, 1, anchor="mm")
        draw_text(img, (cx, lo + 60), nm, font(24, "Medium"), MUTED, 1, anchor="mm")
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line(((x0 + 40 + i * cw, hi - 20), (x0 + 40 + i * cw, lo + 30)), fill=(50, 80, 70, 200), width=1)
        paste_alpha(img, lay, (0, 0), 1)
    draw_text(img, (x0 + 40, y0 + 36), "'F' = 70 = 0b01000110  ·  sent LSB first", f, CYAN, 1, anchor="lm")
    T.note((x0 + 20, y0 + 10, x1 - 20, y1 - 10), "frame", 1)
    chip_at(img, "បូដ រេត · ល្បឿនដូចគ្នា", "Baud rate: same on both devices", (520, 790), lt, tb, size=34)
    chip_at(img, "៩៦០០ បូដ", "9600 bits / second · 1 bit ≈ 104 µs", (1400, 790), lt, t96, size=34)
    chip_at(img, "ស៊ុម 8N1", "start + 8 data bits + stop · no parity", (960, 950), lt, t96 + 1.2, size=30)


# ================================================================ 17 pairing
def scene_pair(img, lt, dur):
    tf = cue("pair", "ស្វែងរកឧបករណ៍", dur)
    tp = cue("pair", "ធ្វើការផ្គូផ្គង", dur)
    tc = cue("pair", "បង្កើតការតភ្ជាប់", dur)
    sb = phone(img, 420, 560, 780)
    x0, y0, x1, y1 = sb
    w = x1 - x0
    if lt < tc:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rectangle((x0, y0, x1, y0 + w * 0.16), fill=(20, 60, 110, 255))
        paste_alpha(img, lay, (0, 0), 1)
        draw_text(img, (x0 + w * 0.06, y0 + w * 0.08), "Bluetooth", font(int(w * 0.08), "Medium"), WHITE, 1, anchor="lm")
        draw_text(img, (x0 + w * 0.06, y0 + w * 0.26), "Available devices", font(int(w * 0.06), "Medium"), MUTED, 1, anchor="lm")
        if lt > tf:
            rows = [("HC-05", 0.0), ("Speaker", 0.5), ("Laptop", 0.9)]
            for i, (nm, dl) in enumerate(rows):
                k = ease_out(seg(lt, tf + dl, tf + dl + 0.4))
                yy = y0 + w * 0.42 + i * w * 0.2
                hl = nm == "HC-05" and lt > tp
                lay = T.light_layer(img)
                ImageDraw.Draw(lay).rounded_rectangle((x0 + w * 0.04, yy - w * 0.08, x1 - w * 0.04, yy + w * 0.08), 10,
                                                      fill=((30, 80, 140, 255) if hl else (24, 34, 46, 255)))
                paste_alpha(img, lay, (0, 0), k)
                bt_logo(img, (x0 + w * 0.14, yy), w * 0.05, k)
                draw_text(img, (x0 + w * 0.25, yy), nm, font(int(w * 0.075), "Medium"), WHITE, k, anchor="lm")
        if lt > tp:
            k = ease_out(seg(lt, tp + 0.4, tp + 0.9))
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((x0 + w * 0.08, y0 + w * 1.15, x1 - w * 0.08, y0 + w * 1.6), 16,
                                                  fill=(36, 46, 60, 250), outline=CYAN + (200,), width=2)
            paste_alpha(img, lay, (0, 0), k)
            draw_text(img, ((x0 + x1) / 2, y0 + w * 1.27), "Pair with HC-05?", font(int(w * 0.065), "Medium"), WHITE, k, anchor="mm")
            draw_text(img, ((x0 + x1) / 2, y0 + w * 1.45), "PIN: 1234", mono(int(w * 0.09)), AMBER, k, anchor="mm")
    else:
        term_screen(img, sb, ["Connected: HC-05", "> F", "> S"], 1, hl=0)
    pl = hc05(img, 1320, 470, 0.5)
    connected = lt > tc + 0.4
    hled(img, pl, blink_double(lt) if connected else blink_fast(lt))
    if lt > tf:
        radio(img, (x1 + 20, y0 + 60), -10, lt, 1, rmax=420, spread=20)
    cap = ("LED ភ្លឹបពីរដង", "double blink = connected") if connected else ("LED ភ្លឹបលឿន", "fast blink = waiting to pair")
    caption(img, (1320, 760), cap[0], cap[1], 1, size=34)
    for i, (kh, en, t0) in enumerate((("ស្វែងរក", "1 · Discover", tf), ("ផ្គូផ្គង", "2 · Pair", tp), ("តភ្ជាប់", "3 · Connect", tc))):
        chip_at(img, kh, en, (1000 + i * 320, 940), lt, t0, size=34)
    heading(img, "ការផ្គូផ្គង", "Bluetooth pairing", lt)


# ================================================================ 18 Data mode / AT mode
AT_LINES = ["> AT", "OK", "> AT+NAME=SEKSAA_ROBOT", "OK", "> AT+PSWD?", "+PSWD:1234", "> AT+UART?",
            "+UART:9600,0,0", "> AT+ROLE=0", "OK   // 0 = Slave, 1 = Master"]
AT_HL = [("ឈ្មោះឧបករណ៍", 2), ("លេខសម្ងាត់", 4), ("ល្បឿន យូអាត", 6), ("ម៉ាស្ទ័រ", 8)]


def scene_modes(img, lt, dur):
    td = cue("modes", "ដាតា មូដ", dur)
    ta = cue("modes", "អេធី មូដ", dur)
    kd = ease_out(seg(lt, td, td + 0.5))
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((90, 200, 880, 900), 24, fill=(10, 20, 24, 150), outline=CYAN + (150,), width=2)
    paste_alpha(img, lay, (0, 0), kd)
    if kd > 0:
        sb = phone(img, 270, 600, 400, kd)
        term_screen(img, sb, ["> F", "> B", "> S"], kd)
        pl = hc05(img, 680, 600, 0.22, a=kd)
        hled(img, pl, blink_double(lt) * kd)
        flow_pulse(img, [(380, 560), (560, 560)], lt, kd, period=1.0)
        flow_pulse(img, [(560, 640), (380, 640)], lt + 0.5, kd, period=1.0, col=GREEN)
        label(img, (485, 830), "9600 baud (common default)", 24, MUTED, kd)
    chip_at(img, "ដាតា មូដ", "Data Mode · send & receive", (485, 290), lt, td, size=36)
    hl = None
    for ph, i in AT_HL:
        if lt > cue("modes", ph, dur):
            hl = i
    ka = ease_out(seg(lt, ta, ta + 0.5))
    code_panel(img, (990, 330, 1830, 330 + panel_h(len(AT_LINES), 26)), AT_LINES, lt, ka, size=26,
               title="AT Mode · 38400 baud", active=hl)
    chip_at(img, "អេធី មូដ", "AT Mode · configure the module", (1410, 245), lt, ta, size=36)
    heading(img, "របៀបពីរ", "2 modes", lt)


# ================================================================ 19-21 wiring to the Uno, voltage divider
def rig():
    ul = place(0.42, 400, 640)
    pl = (1450 - HW * 0.25, 520 - HH * 0.25, 0.5, True)
    p = {n: hpin(pl, n) for n in HPINS}
    d10, d11 = dpin(ul, 10), dpin(ul, 11)
    gnd_top = T.to_canvas(ul, UNO_GND_TOP)
    v5, gnd = AU.P(ul, "5V"), AU.P(ul, "GND")
    J = (800, 230)
    return dict(ul=ul, pl=pl, p=p, J=J,
                r1=[d11, (d11[0], J[1]), J], r1c=((d11[0] + J[0]) / 2, J[1]),
                rx=[J, (990, J[1]), (990, p["RXD"][1]), p["RXD"]],
                r2=[J, (J[0], 90), (gnd_top[0], 90), gnd_top], r2c=(J[0], 160),
                direct=[d11, (d11[0], J[1]), (990, J[1]), (990, p["RXD"][1]), p["RXD"]],
                tx=[p["TXD"], (960, p["TXD"][1]), (960, 300), (d10[0], 300), d10],
                gnd=[p["GND"], (1000, p["GND"][1]), (1000, 920), (gnd[0], 920), gnd],
                vcc=[p["VCC"], (1030, p["VCC"][1]), (1030, 960), (v5[0], 960), v5])


def draw_rig(img, lt, power=1.0, divider=1.0, direct=0.0, txk=1.0, pulse_rx=False, pulse_tx=False):
    g = rig()
    draw_uno(img, g["ul"])
    hc05(img, 1450, 520, 0.5, rot=True)
    hled(img, g["pl"], blink_double(lt))
    wire(img, g["vcc"], RED, power, 5)
    wire(img, g["gnd"], (90, 100, 110), power, 5)
    wire(img, g["tx"], GREEN, txk, 5, (lt * 0.6) % 1 if pulse_tx else None, GREEN)
    if direct > 0:
        wire(img, g["direct"], RED, direct, 5, (lt * 0.8) % 1, RED)
    if divider > 0:
        wire(img, g["r1"], AMBER, divider, 5, (lt * 0.6) % 1 if pulse_rx else None, AMBER)
        wire(img, g["rx"], AMBER, divider, 5, (lt * 0.6) % 1 if pulse_rx else None, (255, 230, 150))
        wire(img, g["r2"], (90, 100, 110), divider, 5)
        resistor(img, g["r1c"], True, (BROWN, BLACK, REDB, GOLD), divider, 120)
        resistor(img, g["r2c"], False, (REDB, BLACK, REDB, GOLD), divider, 84)
        j = T.light_layer(img)
        ImageDraw.Draw(j).ellipse((g["J"][0] - 8, g["J"][1] - 8, g["J"][0] + 8, g["J"][1] + 8), fill=AMBER + (255,))
        paste_alpha(img, j, (0, 0), divider)
    for n in ("RXD", "TXD", "GND", "VCC"):
        x, y = g["p"][n]
        label(img, (x - 8, y - 16), n, 20, WHITE, 1, anchor="rm")
    return g


def scene_levels(img, lt, dur):
    t5 = cue("levels", "ប្រាំ វ៉ុល", dur)
    t3 = cue("levels", "បីចុចបី វ៉ុល", dur)
    tw = cue("levels", "ប្រុងប្រយ័ត្ន", dur)
    ul = place(0.42, 430, 440)
    draw_uno(img, ul)
    pl = hc05(img, 1400, 440, 0.45)
    hled(img, pl, blink_fast(lt))
    for (box, amp, t0, col, txt) in (((160, 690, 700, 860), 1.0, t5, AMBER, "5 V"), ((1130, 690, 1670, 860), 0.66, t3, CYAN, "3.3 V")):
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        x0, y0, x1, y1 = box
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(box, 14, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
        paste_alpha(img, lay, (0, 0), k)
        base, top = y1 - 25, y1 - 25 - (y1 - y0 - 50) * amp
        pts = []
        for i in range(9):
            xa, xb = x0 + 20 + i * (x1 - x0 - 40) / 8, x0 + 20 + (i + 1) * (x1 - x0 - 40) / 8
            y = top if i % 2 else base
            pts += [(xa, y), (xb, y)]
        T._glow_line(img, pts, col, 4, k)
        draw_text(img, (x1 + 20, top), txt, mono(34), col, k, anchor="lm")
        T.note((x1 + 15, top - 20, x1 + 130, top + 20), "v" + txt, k)
    chip_at(img, "ឡូជីក 5 V", "Arduino UNO logic", (430, 975), lt, t5, size=32)
    chip_at(img, "ឡូជីក ≈ 3.3 V", "HC-05 logic level", (1400, 975), lt, t3, size=32)
    chip_at(img, "ប្រុងប្រយ័ត្នកម្រិតតង់ស្យុង", "Check signal voltage levels", (920, 140), lt, tw, size=34)


def scene_divider(img, lt, dur):
    tno = cue("divider", "ដោយផ្ទាល់ទេ", dur)
    tr = cue("divider", "រេស៊ីស្ទ័រពីរ", dur)
    tv = cue("divider", "វ៉ុលធេច ឌីវាយឌ័រ", dur)
    kdir = ease_out(seg(lt, 0.3, 0.9)) * (1 - ease_io(seg(lt, tr - 0.3, tr + 0.2)))
    kdiv = ease_out(seg(lt, tr, tr + 0.6))
    g = draw_rig(img, lt, divider=kdiv, direct=kdir, pulse_rx=True)
    if kdir > 0 and lt > tno:
        mark(img, (990, (g["J"][1] + g["p"]["RXD"][1]) / 2), False, 30, kdir)
    chip_at(img, "កុំភ្ជាប់ 5 V ដោយផ្ទាល់", "No 5 V straight into RXD", (1450, 830), lt, tno, kdir if lt > tno else 1, size=32)
    rchip(img, "R1 = 1 kΩ", (g["r1c"][0], 160), lt, tr + 0.3)
    rchip(img, "R2 = 2 kΩ", (905, 160), lt, tr + 0.5)
    chip_at(img, "សៀគ្វីបែងចែកតង់ស្យុង", "Voltage Divider", (1450, 830), lt, tv, size=34)


def scene_divider_out(img, lt, dur):
    tt = cue("divider_out", "ធីអិចឌី ដែលចេញពី", dur)
    g = draw_rig(img, lt, pulse_rx=lt < tt, pulse_tx=lt > tt)
    rchip(img, "R1 = 1 kΩ", (g["r1c"][0], 160), lt, -9)
    rchip(img, "R2 = 2 kΩ", (905, 160), lt, -9)
    label(img, (g["r1"][0][0] - 14, 400), "5 V", 26, AMBER, anchor="rm")
    label(img, (g["J"][0] + 14, 262), "3.3 V", 26, AMBER, anchor="lm")
    chip_at(img, "5 V → 3.3 V", "Vout = 5 V × 2k / (1k + 2k) ≈ 3.3 V", (1450, 830), lt, 0.3, size=34)
    chip_at(img, "TXD → D10 ផ្ទាល់", "HC-05 TXD → Arduino D10 (RX), direct", (1450, 970), lt, tt, size=30)
    label(img, (737, 898), "GND រួម · Common GND", 22, MUTED, 1)
    label(img, (742, 990), "VCC → 5 V (regulated breakout)", 22, MUTED, 1)


# ================================================================ 22-23 LED experiment
CODE = ["#include <SoftwareSerial.h>", "", "SoftwareSerial bluetooth(10, 11);", "const int LED_PIN = 13;", "",
        "void setup() {", "  pinMode(LED_PIN, OUTPUT);", "  digitalWrite(LED_PIN, LOW);", "  Serial.begin(9600);",
        "  bluetooth.begin(9600);", "}", "", "void loop() {", "  if (bluetooth.available()) {",
        "    char command = bluetooth.read();", "    Serial.println(command);", "", "    if (command == '1') {",
        "      digitalWrite(LED_PIN, HIGH);", "    }", "", "    if (command == '0') {",
        "      digitalWrite(LED_PIN, LOW);", "    }", "  }", "}"]


def scene_led_on(img, lt, dur):
    tl = cue("led_on", "អំពូល អិលអ៊ីឌី", dur)
    t1 = cue("led_on", "តួអក្សរលេខ មួយ", dur)
    ta = cue("led_on", "បញ្ជូនទៅ អាឌុយណូ", dur)
    sb = phone(img, 260, 560, 600)
    term_screen(img, sb, ["> 1"] if lt > t1 else [], 1)
    pl = hc05(img, 790, 560, 0.34)
    hled(img, pl, blink_double(lt))
    ul = place(0.5, 1480, 600)
    draw_uno(img, ul)
    tx, d10 = hpin(pl, "TXD"), dpin(ul, 10)
    pts = [tx, (1090, tx[1]), (1090, 250), (d10[0], 250), d10]
    wire(img, pts, GREEN, 1, 5)
    radio(img, (sb[2] + 10, 450), 10, lt, 1 if lt > t1 else 0.35, rmax=260, spread=22)
    k = clamp01((lt - t1) / max(ta - t1, 0.5))
    if 0 < k < 0.45:
        u = k / 0.45
        token(img, (sb[2] + 40 + (hfeat(pl, "antenna")[0] - sb[2] - 60) * u, 450 + 100 * u), "1", 1, AMBER, 34)
    elif 0.45 <= k < 1:
        token(img, T._poly_point(pts, (k - 0.45) / 0.55), "1", 1, GREEN, 34)
    led = AU.P(ul, "L")
    on = lt > ta
    glow(img, led, 1.0 if on else 0.0, (255, 190, 70), r=10, strength=2.2)
    AU.callout(img, led, (1290, 950), "LED ព្រិន 13", "built-in LED · pin 13", lt, tl, size=30)
    chip_at(img, "ផ្ញើ 1 → LED ភ្លឺ", "Send 1 = LED ON", (1700, 950), lt, ta, size=30)
    heading(img, "ពិសោធន៍ LED", "Experiment: LED", lt)


def scene_led_code(img, lt, dur):
    ton = cue("led_code", "ភ្លឺ", dur)
    toff = cue("led_code", "លេខ សូន្យ", dur)
    tw = cue("led_code", "ការបញ្ជាឧបករណ៍ដោយឥតខ្សែ", dur)
    active = 14 if lt < ton else (18 if lt < toff else 22)
    code_panel(img, (50, 100, 650, 100 + panel_h(len(CODE), 22)), CODE, lt, 1, size=22, title="BluetoothLED.ino", active=active)
    ul = place(0.46, 1180, 470)
    draw_uno(img, ul)
    sb = phone(img, 1740, 600, 500)
    rows = ["> 1"] + (["> 0"] if lt > toff else [])
    term_screen(img, sb, rows, 1, hl=len(rows) - 1)
    radio(img, (sb[0] - 10, 450), 180, lt, 1, rmax=160, spread=20)
    on = ton < lt < toff + 0.4 or lt < ton
    glow(img, AU.P(ul, "L"), 1.0 if on else 0.0, (255, 190, 70), r=10, strength=2.2)
    chip_at(img, "ផ្ញើ 1 → LED ភ្លឺ", "Send 1 = LED ON", (1010, 850), lt, ton, size=30)
    chip_at(img, "ផ្ញើ 0 → LED រលត់", "Send 0 = LED OFF", (1010, 975), lt, toff, size=30)
    chip_at(img, "ការបញ្ជាដោយឥតខ្សែ", "Wireless control", (1460, 975), lt, tw, size=30)


# ================================================================ 24-25 robot car system
CHAIN_X = [190, 560, 950, 1340, 1720]
CHAIN_Y = 420
ROLES = [("ទូរស័ព្ទ", "sends commands"), ("HC-05", "wireless link"), ("អាឌុយណូ អ៊ូណូ", "direction & speed"),
         ("L298N", "motor power & direction"), ("ម៉ូទ័រ DC", "movement")]
CMDS = [("F", "ទៅមុខ", "Forward"), ("B", "ថយក្រោយ", "Backward"), ("L", "ឆ្វេង", "Left"), ("R", "ស្តាំ", "Right"),
        ("S", "ឈប់", "Stop")]


def chain(img, lt, ts, glow_i=None, flow=False):
    """ts = appear time per item."""
    ks = [ease_out(seg(lt, t, t + 0.5)) for t in ts]
    x = CHAIN_X
    if ks[0] > 0:
        sb = phone(img, x[0], CHAIN_Y, 300, ks[0])
        pad_screen(img, sb, "F", ks[0])
    if ks[1] > 0:
        pl = hc05(img, x[1], CHAIN_Y, 0.18, lt, ts[1])
        hled(img, pl, blink_double(lt) * ks[1])
    if ks[2] > 0:
        draw_uno(img, place(0.24, x[2], CHAIN_Y), lt, ts[2])
    if ks[3] > 0:
        l298n(img, (x[3], CHAIN_Y), 200, ks[3])
        battery(img, (x[3], 700), 150, 60, ks[3])
        wire(img, [(x[3], 670), (x[3], CHAIN_Y + 100)], RED, ks[3], 5)
        caption(img, (x[3] + 175, 700), "ថ្ម", "External battery", ks[3], size=28)
    if ks[4] > 0:
        T.part(img, MOTOR, x[4], CHAIN_Y, 200, lt, ts[4], max_scale=1.8)
    for i in range(4):
        ka = min(ks[i], ks[i + 1])
        p0, p1 = (x[i] + 120 + (40 if i == 0 else 0) - 40, CHAIN_Y), (x[i + 1] - 125, CHAIN_Y)
        if i == 1:
            p0 = (x[1] + 145, CHAIN_Y)
        if i == 0:
            p0 = (x[0] + 95, CHAIN_Y)
            radio(img, (x[0] + 85, CHAIN_Y - 40), 0, lt, ka, rmax=150, spread=24)
            continue
        T.arrow(img, p0, p1, ka, MUTED, 4, 14)
        if flow and ka > 0:
            flow_pulse(img, [p0, p1], lt + i * 0.3, ka, period=1.0)
    for i, (kh, en) in enumerate(ROLES):
        caption(img, (x[i], 590), kh, en, ks[i], size=30)
        if glow_i == i and ks[i] > 0:
            T.pin_ring(img, (x[i], CHAIN_Y), lt, ts[i], AMBER, r=40)


def scene_robot(img, lt, dur):
    tp = cue("robot", "ទូរស័ព្ទមានតួនាទី", dur)
    th = cue("robot", "មានតួនាទីទទួលទិន្នន័យ", dur)
    ta = cue("robot", "ហើយបញ្ជូនទៅ អាឌុយណូ", dur)
    kc = 1 - ease_io(seg(lt, tp - 0.5, tp))
    if kc > 0:              # first sentence: the robot car itself
        car(img, (960, 560 - 60 * ease_io(seg(lt, 0.3, tp))), 0, 1.6, kc)
        chip_at(img, "រថយន្តរ៉ូបូត", "Robot car", (960, 960), lt, 0.4, kc, size=38)
    chain(img, lt, [tp, th, ta, 99, 99], glow_i=0 if lt < th else (1 if lt < ta else 2))
    heading(img, "ប្រព័ន្ធរថយន្តរ៉ូបូត", "Robot car system", lt)


def scene_robot_chain(img, lt, dur):
    ta = cue("robot_chain", "អាឌុយណូ មានតួនាទី", dur)
    td = cue("robot_chain", "ទិសដៅណា", dur)
    tl = cue("robot_chain", "អិល ពីរ ប្រាំបួន", dur)
    tm = cue("robot_chain", "ទៅកាន់ម៉ូទ័រ", dur)
    tw = cue("robot_chain", "ធ្វើការរួមគ្នា", dur)
    gi = 2 if lt < tl else (3 if lt < tm else 4)
    chain(img, lt, [-9, -9, -9, tl, tm], glow_i=None if lt > tw else gi, flow=lt > tw)
    for i, (c, kh, en) in enumerate(CMDS):
        chip_at(img, f"{c} · {kh}", en, (170 + i * 200, 900), lt, td + i * 0.12, size=26)
    chip_at(img, "ធ្វើការរួមគ្នា", "One system", (1500, 900), lt, tw, size=34)
    heading(img, "ប្រព័ន្ធរថយន្តរ៉ូបូត", "Robot car system", lt)


# ================================================================ 26-27 limits and safety
def scene_limits(img, lt, dur):
    tr = cue("limits", "ចម្ងាយទំនាក់ទំនង", dur)
    tb = cue("limits", "ប៊្លូធូស ឡូ អេនើជី", dur)
    ti = cue("limits", "អាយហ្វូន", dur)
    pl = hc05(img, 260, 540, 0.17)
    hled(img, pl, blink_double(lt))
    kr = ease_out(seg(lt, tr, tr + 0.5))
    if kr > 0:
        for k in range(4):
            p = ((lt / 2.4) + k / 4) % 1
            r = 90 + 560 * p
            al = int(230 * (1 - p) * (0.35 if 300 + r * 0 > 0 and r > 380 else 1.0))
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).arc((260 - r, 540 - r, 260 + r, 540 + r), -45, 45, fill=CYAN + (al,), width=4)
            paste_alpha(img, lay, (0, 0), kr)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((620, 330, 660, 750), 6, fill=(110, 100, 95, 255), outline=(160, 150, 140, 255), width=2)
        paste_alpha(img, lay, (0, 0), kr)
        caption(img, (640, 800), "ជញ្ជាំង", "obstacle", kr, size=28)
    chip_at(img, "ចម្ងាយ ≈ 10 m", "Range ≈ 10 m · depends on walls & obstacles", (440, 960), lt, tr, size=30)
    kb = ease_out(seg(lt, tb, tb + 0.5))
    if kb > 0:
        chip_at(img, "ប៊្លូធូស ក្លាសិក", "Bluetooth Classic · not BLE", (1430, 250), lt, tb, size=34)
    ka = ease_out(seg(lt, ti, ti + 0.5))
    if ka > 0:
        for x, name, ok, en in ((1230, "Android", True, "SPP apps work"), (1630, "iPhone", False, "no SPP apps")):
            sb = phone(img, x, 560, 300, ka)
            term_screen(img, sb, ["> F"] if ok else [], ka, title=name)
            mark(img, (x + 75, 440), ok, 30, ka)
            caption(img, (x, 770), name, en, ka, size=30)
    heading(img, "ដែនកំណត់", "Limitations", lt)


TIMEOUT_CODE = ["if (bluetooth.available()) {", "  command = bluetooth.read();", "  lastCommand = millis();", "}",
                "if (millis() - lastCommand > 500) {", "  stopMotors();   // timeout", "}"]


def scene_timeout(img, lt, dur):
    tl = cue("timeout", "លែងទទួលបានសញ្ញា", dur)
    tk = cue("timeout", "រយៈពេលកំណត់", dur)
    tstop = tk + 0.6
    sb = phone(img, 200, 600, 420)
    pad_screen(img, sb, "F")
    y = 820 - 360 * ease_io(seg(lt, 0.2, tstop)) if lt < tstop else 460
    y = 820 - 360 * clamp01((min(lt, tstop) - 0.2) / max(tstop - 0.2, 0.1))
    car(img, (640, y), 0, 0.75)
    if lt < tl:
        radio(img, (sb[2] + 10, 480), -20, lt, 1, rmax=320, spread=20)
    else:
        mark(img, (420, 420), False, 30, ease_out(seg(lt, tl, tl + 0.4)))
    if lt > tl:
        k = clamp01((lt - tl) / max(tstop - tl, 0.2))
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).arc((860, 380, 980, 500), -90, -90 + 360 * k, fill=AMBER + (255,), width=10)
        paste_alpha(img, lay, (0, 0), 1)
        label(img, (920, 530), "500 ms", 24, AMBER)
    code_panel(img, (1060, 230, 1860, 230 + panel_h(len(TIMEOUT_CODE), 24)), TIMEOUT_CODE, lt,
               ease_out(seg(lt, 0.4, 1.0)), size=24, title="safety", active=5 if lt > tk else None)
    chip_at(img, "បាត់សញ្ញា → ឈប់ម៉ូទ័រ", "Signal lost → motors stop", (1460, 720), lt, tk, size=34)
    heading(img, "សុវត្ថិភាព", "Safety: command timeout", lt)


# ================================================================ 28 summary
SUMMARY = [("ការទំនាក់ទំនង", "Communication · HC-05", "ការទំនាក់ទំនង"),
           ("ដំណើរការទិន្នន័យ", "Processing · Arduino", "ការដំណើរការទិន្នន័យ"),
           ("ការគ្រប់គ្រង", "Control · L298N", "ការគ្រប់គ្រងម៉ូទ័រ"),
           ("ចលនា", "Movement · motors", "បញ្ជាពីចម្ងាយ")]


def scene_summary(img, lt, dur):
    xs = [300, 740, 1180, 1620]
    for i, (kh, en, ph) in enumerate(SUMMARY):
        t0 = cue("summary", ph, dur)
        k = 0.3 + 0.7 * ease_out(seg(lt, t0, t0 + 0.5))
        k *= ease_out(seg(lt, 0.2 + 0.15 * i, 0.7 + 0.15 * i))
        x = xs[i]
        if k > 0:
            if i == 0:
                hc05(img, x, 380, 0.2, a=k)
            elif i == 1:
                draw_uno(img, place(0.26, x, 380), a=k)
            elif i == 2:
                l298n(img, (x, 380), 190, k)
            else:
                car(img, (x, 380 - 30 * ease_io(seg(lt, t0, t0 + 2))), 0, 0.55, k)
        T.block(img, (x - 190, 580, x + 190, 740), kh, en, k, AMBER if i == 3 else CYAN, size=32)
        if i < 3:
            T.arrow(img, (x + 196, 660), (xs[i + 1] - 196, 660), k, MUTED, 4, 12)
    tb = cue("summary", "ប៊្លូធូស។", dur)
    chip_at(img, "អាឌុយណូ + ប៊្លូធូស", "HC-05: Arduino talks over Bluetooth", (960, 160), lt, tb - 0.8, size=34)
    t = cue("summary", "បញ្ជាពីចម្ងាយ", dur)
    chip_at(img, "រ៉ូបូតបញ្ជាពីចម្ងាយ", "Remote-controlled robot", (960, 900), lt, t + 0.3, size=38)


# ================================================================ 29 conclusion + end card
END_HOLD = 4.5


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    t_card = speak + 0.2
    ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
    if ka > 0:
        card(img, HERO_A[0], (380, 70, 1540, 678), lt, speak, crop=HERO_A[1], a=ka)
        t0 = (speak - PAD) * VO["end"].index("មូលដ្ឋានគ្រឹះ") / len(VO["end"])
        chip_at(img, "មូលដ្ឋានគ្រឹះនៃវិស្វកម្មរ៉ូបូត", "Foundation of robotics engineering", (960, 800), lt, t0, ka, size=36)
        t1 = (speak - PAD) * VO["end"].index("សិក្សាថិច") / len(VO["end"])
        chip_at(img, "សិក្សាថិច អាខាដឹមី", "Seksaa Tech Academy · Right Start, Right Future", (960, 960), lt, t1, ka, size=34)
    if lt < t_card:
        return
    lt2 = lt - t_card
    cy = 250
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(220 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(240).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    CT.blur_in(img, (S.W / 2, 450), lines[0], font(84), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, 535), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    CT.blur_in(img, (S.W / 2, 610), "Right Start, Right Future", font(38, "Medium"), AMBER, lt2, 0.55)
    for i, ln in enumerate(lines[2:]):
        CT.blur_in(img, (S.W / 2, 720 + i * 70), ln, font(46), WHITE, lt2, 0.7 + i * 0.25)


SCENES = {"hook": scene_hook, "title": scene_title, "wired": scene_wired, "waves": scene_waves, "bt": scene_bt,
          "bt_devices": scene_bt_devices, "hc05": scene_hc05, "bridge": scene_bridge, "parts": scene_parts,
          "pins_data": scene_pins_data, "pins_ctrl": scene_pins_ctrl, "send_f": scene_send_f, "radio": scene_radio,
          "to_uno": scene_to_uno, "uart": scene_uart, "txrx": scene_txrx, "baud": scene_baud, "pair": scene_pair,
          "modes": scene_modes, "levels": scene_levels, "divider": scene_divider, "divider_out": scene_divider_out,
          "led_on": scene_led_on, "led_code": scene_led_code, "robot": scene_robot, "robot_chain": scene_robot_chain,
          "limits": scene_limits, "timeout": scene_timeout, "summary": scene_summary, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"pins_data": "pins", "pins_ctrl": "pins", "divider": "div", "divider_out": "div", "robot": "rob",
            "robot_chain": "rob"}
HARD_CUT_INTO = set()
