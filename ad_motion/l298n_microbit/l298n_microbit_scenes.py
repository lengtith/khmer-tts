"""L298N motor driver with micro:bit (MicroPython) lesson scenes, motion style 4 `lab`. fn(img, lt, dur), 16:9 only.

Hero parts: micro:bit V2 photo (back view, Seksaa Tech slide deck) + GPIO edge-connector breakout photo (docked like the
microcontroller lesson: micro:bit flipped, edge up in the slot), the code-drawn L298N module (copied from l298n_driver),
the kit DC motor photo, and a code-drawn micro:bit FRONT (5x5 LEDs, buttons A/B, printed pads 0 1 2 3V GND) wherever
the front matters. Wiring = exactly brief.json scene 5: P2 -> ENA (jumper removed), P8 -> IN1, P16 -> IN2,
micro:bit GND -> L298N GND, motor -> OUT1/OUT2, external supply -> motor supply (12V/VS) + GND.
Timing: cue(scene, phrase, dur) = when Dara says the phrase (characters spread evenly over the spoken part).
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
from au_scenes import mono, chip_at, heading, fan, panel_h  # noqa: E402

A = D / "assets"
MB = A / "microbit.png"               # 474x381, micro:bit V2 BACK view (printed labels)
EB = A / "extension_board.png"        # 537x369, white background keyed
MOTOR = A / "DC-Motor.png"            # 407x461, transparent

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
BRIEF = json.loads((D / "brief.json").read_text())
CODE = BRIEF["microbit_example"]["code"]
END_HOLD = 5.0
WIRE_RED, WIRE_BLACK = (210, 40, 40), (52, 52, 60)


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    speak = dur - (END_HOLD if scene == LINES[-1]["scene"] else 0.0)
    return lead + (speak - lead - PAD) * text.index(phrase) / len(text)


def label(img, xy, text, size=26, col=WHITE, a=1.0, anchor="mm", f=None, name=None):
    """Plain Latin/mono label (noted for the overlap test)."""
    if a <= 0:
        return
    f = f or mono(size)
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w, h = text_w(text, f), size * 1.1
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - h / 2, x + w, xy[1] + h / 2), name or text, a)


def panel(img, box, a=1.0, outline=(70, 90, 90), fill=(8, 16, 18, 235), r=18):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=tuple(outline) + (255,), width=3)
    paste_alpha(img, lay, (0, 0), a)


def red_x(img, xy, r, a=1.0, w=10):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((x - r, y - r, x + r, y + r), fill=RED + (255,), width=w)
    d.line((x - r, y + r, x + r, y - r), fill=RED + (255,), width=w)
    T.bloom(img, lay, 8, a)
    paste_alpha(img, lay, (0, 0), a)


def check(img, xy, r, a=1.0, col=GREEN):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((x - r, y - r, x + r, y + r), outline=tuple(col) + (255,), width=6)
    d.line(((x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)), fill=tuple(col) + (255,),
           width=9, joint="curve")
    T.bloom(img, lay, 10, a)
    paste_alpha(img, lay, (0, 0), a)


# ================================================================ the L298N module (copied from l298n_driver, unchanged)
MOD = 1000
MXY = {"ic": (500, 375), "heatsink": (500, 170), "out1": (150, 445), "out2": (150, 575), "out3": (850, 445),
       "out4": (850, 575), "vs": (180, 845), "gnd": (300, 845), "5v": (420, 845), "ena": (560, 872),
       "in1": (624, 872), "in2": (688, 872), "in3": (752, 872), "in4": (816, 872), "enb": (880, 872),
       "j5v": (140, 690), "reg": (500, 640)}
HEADER_X = [560, 624, 688, 752, 816, 880]
HEADER_NAMES = ["ENA", "IN1", "IN2", "IN3", "IN4", "ENB"]
TERM_NAMES = ["12V", "GND", "5V"]          # bottom screw terminal: motor supply (VS), ground, 5V


def _screw(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(176, 182, 190, 255), outline=(90, 96, 104, 255), width=3)
    d.ellipse((x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72), outline=(210, 215, 222, 255), width=2)
    d.line((x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62), fill=(70, 74, 82, 255), width=6)
    d.line((x - r * 0.62, y + r * 0.62, x + r * 0.62, y - r * 0.62), fill=(70, 74, 82, 255), width=6)


def _terminal(d, box, screws):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 10), 10, fill=(10, 30, 70, 255))
    d.rounded_rectangle(box, 10, fill=(30, 100, 205, 255), outline=(18, 60, 140, 255), width=3)
    d.rounded_rectangle((x0 + 8, y0 + 8, x1 - 8, y0 + 22), 6, fill=(80, 150, 235, 255))
    for x, y in screws:
        d.rounded_rectangle((x - 46, y - 46, x + 46, y + 46), 8, fill=(22, 80, 175, 255))
        _screw(d, x, y, 36)


@functools.lru_cache(maxsize=2)
def module_image():
    im = Image.new("RGBA", (MOD, MOD), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 60, 940, 940), 34, fill=(150, 18, 24, 255))
    d.rounded_rectangle((60, 54, 934, 930), 34, fill=(205, 32, 38, 255))
    d.rounded_rectangle((84, 78, 910, 906), 26, outline=(240, 220, 220, 120), width=2)
    for x, y in ((112, 106), (882, 106), (112, 878), (882, 878)):
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(225, 210, 150, 255))
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(24, 26, 30, 255))
    for x in (205, 795):
        for i in range(4):
            y = 175 + i * 52
            d.rectangle((x - 34, y - 14, x + 34, y + 14), fill=(24, 24, 28, 255))
            d.rectangle((x - 46, y - 10, x - 34, y + 10), fill=(200, 200, 205, 255))
            d.rectangle((x + 34, y - 10, x + 46, y + 10), fill=(200, 200, 205, 255))
            d.rectangle((x + 18, y - 14, x + 24, y + 14), fill=(170, 170, 170, 255))
    for i in range(15):
        x = 372 + i * 18.3
        y1 = 520 if i % 2 == 0 else 498
        d.rectangle((x - 4, 410, x + 4, y1), fill=(205, 210, 216, 255))
        d.ellipse((x - 8, y1 - 8, x + 8, y1 + 8), fill=(225, 228, 232, 255))
    d.rounded_rectangle((300, 36, 700, 300), 10, fill=(22, 23, 26, 255), outline=(60, 62, 68, 255), width=3)
    for i in range(7):
        x = 330 + i * 57
        d.rectangle((x, 46, x + 26, 292), fill=(48, 50, 56, 255))
        d.line((x + 2, 50, x + 2, 288), fill=(95, 98, 106, 255), width=3)
    d.rectangle((345, 290, 655, 312), fill=(150, 154, 160, 255))
    d.rounded_rectangle((350, 300, 650, 420), 8, fill=(30, 31, 35, 255), outline=(70, 72, 78, 255), width=2)
    _screw(d, 500, 248, 26)
    d.text((500, 368), "L298N", font=font(44, "Medium"), fill=(205, 208, 214, 255), anchor="mm")
    for cx in (350, 650):
        cy = 618
        d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=(20, 22, 30, 255))
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), fill=(190, 196, 204, 255))
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), outline=(150, 156, 164, 255), width=4)
        d.line((cx - 25, cy, cx + 25, cy), fill=(120, 126, 134, 255), width=5)
        d.line((cx, cy - 25, cx, cy + 25), fill=(120, 126, 134, 255), width=5)
        d.pieslice((cx - 52, cy - 52, cx + 52, cy + 52), 200, 250, fill=(60, 70, 110, 255))
    d.rectangle((455, 600, 545, 680), fill=(28, 28, 32, 255))
    d.rectangle((470, 580, 530, 600), fill=(190, 195, 200, 255))
    d.text((500, 640), "78M05", font=font(18, "Medium"), fill=(170, 170, 175, 255), anchor="mm")
    _terminal(d, (70, 370, 232, 650), [(150, 445), (150, 575)])
    _terminal(d, (768, 370, 930, 650), [(850, 445), (850, 575)])
    _terminal(d, (118, 776, 484, 918), [(180, 845), (300, 845), (420, 845)])
    hd = [(110, 690), (170, 690)] + [(x, 872) for x in HEADER_X] + [(560, 800), (880, 800)]
    for x, y in hd:
        d.rectangle((x - 27, y - 27, x + 27, y + 27), fill=(20, 20, 22, 255))
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(222, 190, 90, 255))
    f, fs = font(26, "Medium"), font(22, "Medium")
    sk = (250, 245, 240, 255)
    d.text((245, 418), "OUT1", font=f, fill=sk, anchor="lm")
    d.text((245, 548), "OUT2", font=f, fill=sk, anchor="lm")
    d.text((755, 418), "OUT3", font=f, fill=sk, anchor="rm")
    d.text((755, 548), "OUT4", font=f, fill=sk, anchor="rm")
    for x, t in zip((180, 300, 420), TERM_NAMES):
        d.text((x, 760), t, font=f, fill=sk, anchor="mb")
    for x, t in zip(HEADER_X, HEADER_NAMES):
        d.text((x, 912), t, font=fs, fill=sk, anchor="mm")
    d.text((212, 690), "5V-EN", font=fs, fill=sk, anchor="lm")
    return im


def mplace(s, cx, cy):
    return (cx - MOD * s / 2, cy - MOD * s / 2, s)


def MP(pl, name):
    return T.to_canvas(pl, MXY[name])


def draw_jumper(img, pl, xy_a, xy_b, a=1.0, lift=0.0):
    """Yellow jumper cap over two pins (source coords); lift 0..1 pulls it up and away."""
    if a <= 0:
        return
    x0, y0, s = pl
    (ax, ay), (bx, by) = xy_a, xy_b
    dy = -220 * lift
    box = (min(ax, bx) - 34, min(ay, by) - 34 + dy, max(ax, bx) + 34, max(ay, by) + 34 + dy)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    cb = (x0 + box[0] * s, y0 + box[1] * s, x0 + box[2] * s, y0 + box[3] * s)
    d.rounded_rectangle((cb[0] + 4, cb[1] + 6, cb[2] + 4, cb[3] + 6), 6, fill=(0, 0, 0, 120))
    d.rounded_rectangle(cb, 6, fill=(240, 190, 30, 255), outline=(150, 110, 10, 255), width=2)
    d.rectangle((cb[0] + 6 * s, cb[1] + 8 * s, cb[2] - 6 * s, cb[1] + 18 * s), fill=(255, 225, 110, 255))
    paste_alpha(img, lay, (0, 0), a * (1 - 0.7 * lift))


def draw_module(img, pl, lt=99.0, delay=-9.0, a=1.0, ena_jumper=1.0, ena_lift=0.0):
    x0, y0, s = pl
    T.part(img, module_image(), x0 + MOD * s / 2, y0 + MOD * s / 2, MOD * s, lt, delay, a, max_scale=s)
    k = ease_out(seg(lt, delay, delay + 0.6)) * a
    if k > 0:
        draw_jumper(img, pl, (110, 690), (170, 690), k)                    # 5V-EN (regulator) jumper
        draw_jumper(img, pl, (880, 800), (880, 872), k)                    # ENB jumper (motor B unused)
        draw_jumper(img, pl, (560, 800), (560, 872), k * ena_jumper, ena_lift)   # ENA jumper
    return pl


# ================================================================ small parts
@functools.lru_cache(maxsize=1)
def _motor_mirrored():
    return T.sprite(str(MOTOR)).transpose(Image.FLIP_LEFT_RIGHT)


def motor_part(img, cx, cy, h, lt=99.0, delay=-9.0, a=1.0, mirror=False):
    """Real DC motor photo (mirror: tabs on the left); returns the canvas points of its two tabs."""
    x0, y0, s = T.part(img, _motor_mirrored() if mirror else MOTOR, cx, cy, h, lt, delay, a, max_scale=1.6)
    if mirror:
        return (x0 + (407 - 298) * s, y0 + 107 * s), (x0 + (407 - 315) * s, y0 + 207 * s)
    return (x0 + 298 * s, y0 + 107 * s), (x0 + 315 * s, y0 + 207 * s)


def bezier(p0, p1, p2, p3, n=40):
    return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1])
            for t in (i / n for i in range(n + 1))]


def wire(img, pts, col, a=1.0, w=6, k=1.0, ends=True):
    """Jumper wire along pts, drawn up to fraction k; Dupont tips at the ends."""
    if a <= 0 or k <= 0:
        return
    n = max(2, int(round(len(pts) * clamp01(k))))
    p = pts[:n]
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    dark = sum(col) < 250
    d.line(p, fill=(150, 156, 166, 230) if dark else (0, 0, 0, 120), width=w + (3 if dark else 4), joint="curve")
    d.line(p, fill=tuple(col) + (255,), width=w, joint="curve")
    if ends:
        for q in ([p[0]] + ([p[-1]] if k >= 1 else [])):
            d.rounded_rectangle((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), 3, fill=(24, 24, 28, 255),
                                outline=tuple(col) + (255,), width=2)
    paste_alpha(img, lay, (0, 0), a)


def dots(img, pts, lt, a=1.0, col=AMBER, n=3, period=1.2, r=9, reverse=False):
    """Glowing dots running along a polyline (signal / current flow)."""
    if a <= 0:
        return
    path = list(reversed(pts)) if reverse else pts
    g = T.light_layer(img)
    gd = ImageDraw.Draw(g)
    for j in range(n):
        x, y = T._poly_point(path, ((lt / period) + j / n) % 1.0)
        gd.ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (255,))
    T.bloom(img, g, 12, 1.3 * a)
    paste_alpha(img, g, (0, 0), a)


def spin(lt, speed, fps=30):
    """Integrated rotation angle for a speed(t) profile (turns/s), so the fan never jumps."""
    ang, n = 0.0, int(lt * fps)
    for i in range(0, n, 2):
        ang += speed(i / fps) * 2 * math.pi * 2 / fps
    return ang


def spin_arrow(img, xy, r, direction, a=1.0, col=AMBER):
    """Curved arrow around a fan: direction +1 clockwise, -1 counter-clockwise."""
    if a <= 0 or direction == 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    st, en = (-150, -30)
    d.arc((x - r, y - r, x + r, y + r), st, en, fill=tuple(col) + (255,), width=7)
    end = math.radians(en if direction > 0 else st)
    px, py = x + r * math.cos(end), y + r * math.sin(end)
    tang = end + (math.pi / 2 if direction > 0 else -math.pi / 2)
    hx, hy = math.cos(tang), math.sin(tang)
    nx, ny = -hy, hx
    pts = [(px + hx * 26, py + hy * 26), (px + nx * 16, py + ny * 16), (px - nx * 16, py - ny * 16)]
    d.polygon(pts, fill=tuple(col) + (255,))
    T.bloom(img, lay, 8, 0.8 * a)
    paste_alpha(img, lay, (0, 0), a)


def motor_disk(img, xy, r, ang, direction, a=1.0, stop=False):
    """Motor seen from the front: disc + fan + direction arrow (or a red X when stopped)."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=(14, 22, 26, 255), outline=(200, 205, 210, 255), width=5)
    paste_alpha(img, lay, (0, 0), a)
    fan(img, xy, r - 14, ang, a, col=CYAN)
    spin_arrow(img, xy, r + 34, direction, a)
    if stop:
        red_x(img, (x + r * 0.95, y - r * 0.95), 22, a, w=8)


def battery(img, box, text, a=1.0):
    """External supply: dark pack, + / - terminals on top. -> (plus, minus) canvas points."""
    x0, y0, x1, y1 = box
    plus, minus = (x0 + (x1 - x0) * 0.32, y0), (x0 + (x1 - x0) * 0.68, y0)
    if a <= 0:
        return plus, minus
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 16, fill=(30, 30, 34, 255), outline=AMBER + (255,), width=3)
    d.rectangle((x0 + 3, y0 + 3, x1 - 3, y0 + 40), fill=AMBER + (255,))
    for p, c in ((plus, (220, 50, 50)), (minus, (40, 40, 46))):
        d.rounded_rectangle((p[0] - 16, p[1] - 14, p[0] + 16, p[1] + 6), 4, fill=c + (255,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (plus[0], y0 + 22), "+", font(34, "Medium"), (40, 20, 10), a, anchor="mm")
    draw_text(img, (minus[0], y0 + 22), "−", font(34, "Medium"), (40, 20, 10), a, anchor="mm")
    draw_text(img, ((x0 + x1) / 2, (y0 + 40 + y1) / 2), text, font(34, "Medium"), WHITE, a, anchor="mm")
    T.note(box, "battery", a)
    return plus, minus


def code_panel(img, box, lines, a=1.0, chars=None, title="main.py  ·  MicroPython", size=17, active=()):
    """Editor panel; `chars` = characters typed so far (None: all); `active` = highlighted line indices."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(8, 13, 16, 242), outline=(70, 96, 104, 255), width=2)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x0 + 20 + i * 26, y0 + 16, x0 + 34 + i * 26, y0 + 30), fill=c + (255,))
    lh = size * 1.42
    for i in active:
        y = y0 + 58 + i * lh
        d.rectangle((x0 + 8, y - 4, x1 - 8, y + lh - 5), fill=AMBER + (60,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x1 - 20, y0 + 23), title, font(20, "Medium"), MUTED, a, anchor="rm")
    f = mono(size)
    left = 10 ** 9 if chars is None else int(chars)
    for i, ln in enumerate(lines):
        txt = ln[:max(0, left)]
        left -= len(ln) + 1
        if txt:
            draw_text(img, (x0 + 26, y0 + 58 + i * lh), txt, f, AMBER if i in active else WHITE, a, anchor="lt")
        elif left < 0:
            break
    T.note(box, "code:" + title, a)


def pwm_wave(img, box, lt, duty, a=1.0, col=AMBER, cycles=4, scroll=0.6):
    x0, y0, x1, y1 = box
    hi, lo = y0 + (y1 - y0) * 0.2, y1 - (y1 - y0) * 0.2
    per = (x1 - x0 - 40) / cycles
    off = (lt * scroll) % 1.0 * per
    if duty >= 1:
        T._glow_line(img, [(x0 + 20, lo), (x0 + 20, hi), (x1 - 20, hi)], col, 5, a)
        return hi, lo
    pts = [(x0 + 20, lo)]
    for c in range(-1, cycles + 1):
        xs = x0 + 20 + c * per + off
        for x, y in ((xs, lo), (xs, hi), (xs + per * duty, hi), (xs + per * duty, lo)):
            pts.append((min(max(x, x0 + 20), x1 - 20), y))
    pts.append((x1 - 20, lo))
    T._glow_line(img, pts, col, 5, a)
    return hi, lo


# ================================================================ micro:bit: photo (back) + code-drawn front
MB_W, MB_H = 474, 381
MB_BACK_XY = {"usb": (235, 22), "battery": (375, 50), "edge": (237, 330)}
FRONT_PADS = {"P0": 52, "P1": 143, "P2": 237, "3V": 331, "GND": 422}      # big ring pads (front, left -> right)
FRONT_PAD_Y = 322
LED_PITCH = 40
ARROW_N = "00900:09990:90909:00900:00900"      # MicroPython Image.ARROW_N
ARROW_S = "00900:00900:90909:09990:00900"      # Image.ARROW_S
IMG_NO = "90009:09090:00900:09090:90009"       # Image.NO


def mb_photo(img, cx, cy, h, lt=99.0, delay=-9.0, a=1.0):
    return T.part(img, MB, cx, cy, h, lt, delay, a, max_scale=1.8)


@functools.lru_cache(maxsize=8)
def _front(leds, press_a, press_b):
    im = Image.new("RGBA", (MB_W, MB_H + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    oy = 30
    d.rounded_rectangle((207, 6, 267, 40), 6, fill=(170, 175, 182, 255), outline=(110, 114, 120, 255), width=2)  # USB
    d.rounded_rectangle((0, oy, MB_W, MB_H + oy), 34, fill=(32, 33, 38, 255), outline=(70, 72, 80, 255), width=3)
    # edge connector: thin gold fingers + 5 big ring pads with printed labels
    for i in range(46):
        x = 14 + i * 9.9
        d.rectangle((x, MB_H + oy - 46, x + 5, MB_H + oy - 2), fill=(200, 160, 60, 255))
    fl = font(24, "Medium")
    for name, x in FRONT_PADS.items():
        y = FRONT_PAD_Y + oy
        d.rounded_rectangle((x - 36, y - 36, x + 36, MB_H + oy - 2), 8, fill=(222, 180, 70, 255))
        d.ellipse((x - 21, y - 21, x + 21, y + 21), fill=(20, 20, 24, 255), outline=(245, 215, 120, 255), width=4)
        d.text((x, MB_H + oy - 16), name.replace("P", ""), font=fl, fill=(40, 30, 10, 255), anchor="mm")
    # 5x5 LED display
    rows = (leds or "00000:00000:00000:00000:00000").split(":")
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            x, y = 157 + c * LED_PITCH, 70 + oy + r * LED_PITCH
            on = v != "0"
            d.rounded_rectangle((x - 6, y - 11, x + 6, y + 11), 3, fill=(255, 60, 50, 255) if on else (70, 40, 40, 255))
    # buttons A / B
    for x, nm, pr in ((60, "A", press_a), (414, "B", press_b)):
        y = 150 + oy
        d.rounded_rectangle((x - 32, y - 32, x + 32, y + 32), 8, fill=(190, 195, 200, 255))
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(255, 190, 80, 255) if pr else (30, 30, 34, 255))
        d.text((x, y - 56), nm, font=font(30, "Medium"), fill=(235, 235, 240, 255), anchor="mm")
    d.text((237, 300 + oy - 30), "micro:bit", font=font(26, "Medium"), fill=(220, 222, 228, 255), anchor="mm")
    return im


def mb_front(img, cx, cy, s, leds=None, press=(False, False), a=1.0, glow_leds=True):
    """Code-drawn micro:bit front at scale s centred on (cx, cy). -> place (x0, y0, s) of the board (USB tab above)."""
    im = _front(leds, bool(press[0]), bool(press[1]))
    w, h = int(im.width * s), int(im.height * s)
    x0, y0 = cx - MB_W * s / 2, cy - MB_H * s / 2 - 30 * s
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).ellipse((cx - MB_W * s * 0.46, y0 + h * 0.92, cx + MB_W * s * 0.46, y0 + h * 1.05), fill=(0, 0, 0, 170))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), a)
    paste_alpha(img, im.resize((w, h), Image.LANCZOS), (x0, y0), a)
    pl = (x0, y0 + 30 * s, s)
    if leds and glow_leds:
        lay = T.light_layer(img)
        dd = ImageDraw.Draw(lay)
        for r, row in enumerate(leds.split(":")):
            for c, v in enumerate(row):
                if v != "0":
                    x, y = T.to_canvas(pl, (157 + c * LED_PITCH, 70 + r * LED_PITCH))
                    dd.ellipse((x - 9 * s, y - 13 * s, x + 9 * s, y + 13 * s), fill=(255, 80, 60, 255))
        T.bloom(img, lay, 10 * s, 1.2 * a)
    return pl


def front_pad(pl, name):
    return T.to_canvas(pl, (FRONT_PADS[name], FRONT_PAD_Y))


def front_btn(pl, which):
    return T.to_canvas(pl, ((60, 150) if which == "A" else (414, 150)))


# ================================================================ edge-connector breakout (docked like microcontroller/)
EB_PIN = {"P2": (432, 246), "P8": (291, 246), "P16": (102, 246), "P0": (478, 246), "P1": (455, 246)}
EB_GND = (478, 196)              # GND row (top, black) in the P0 column
SLOT_Y, MB_EDGE_IN = 300, 70     # board y of the slot; px of the micro:bit edge hidden in it (microcontroller/mc_scenes)


@functools.lru_cache(maxsize=1)
def _mb_flipped():
    return T.sprite(str(MB)).rotate(180)


def draw_dock(img, bx, by, s, lt=99.0, rise=1.0, a=1.0):
    """Breakout board (top-left bx, by, scale s) with the micro:bit pushed edge-first into its slot from below."""
    mx = bx + (537 - MB_W) / 2 * s
    my = by + (SLOT_Y - MB_EDGE_IN) * s + 260 * (1 - ease_io(rise))
    T.part(img, _mb_flipped(), mx + MB_W * s / 2, my + MB_H * s / 2, MB_H * s, lt, -9, a * clamp01(0.3 + rise),
           max_scale=s, shadow=False)
    T.part(img, EB, bx + 537 * s / 2, by + 369 * s / 2, 369 * s, lt, -9, a, max_scale=s, key_white=True)
    return (bx, by, s)


# ================================================================ 00-01 intro: micro:bit + L298N + DC motor on the bench
TRIO = [("មីក្រូប៊ីត", "micro:bit", (380, 800), "មីក្រូប៊ីត"),
        ("ម៉ូទ័រ ដ្រាយវ័រ", "L298N Motor Driver", (960, 800), "ម៉ូទ័រ ដ្រាយវ័រ"),
        ("ម៉ូទ័រ ឌីស៊ី", "DC Motor", (1560, 800), "ម៉ូទ័រ ឌីស៊ី")]


def trio(img, lt, a=1.0):
    mb_photo(img, 380, 470, 400, a=a)
    draw_module(img, mplace(0.56, 960, 440), a=a)
    motor_part(img, 1560, 470, 440, a=a)


def scene_intro(img, lt, dur):
    trio(img, lt)
    for kh, en, xy, ph in TRIO:
        chip_at(img, kh, en, xy, lt, cue("intro", ph, dur), size=36)


def scene_python(img, lt, dur):
    trio(img, lt)
    for kh, en, xy, ph in TRIO:
        chip_at(img, kh, en, xy, lt, -9, 1 - ease_io(seg(lt, 0.0, 0.5)), size=36)
    t = cue("python", "មីក្រូផៃថុន", dur)
    CT.blur_in(img, (S.W / 2, 860), "ការប្រើ L298N Motor Driver ជាមួយ micro:bit", font(62), WHITE, lt, 0.2)
    CT.blur_in(img, (S.W / 2, 945), "Using the L298N Motor Driver with micro:bit", font(36, "Medium"), CYAN, lt, 0.4)
    T.note((420, 815, 1500, 970), "title", ease_out(seg(lt, 0.2, 0.7)))
    chip_at(img, "ភាសា មីក្រូផៃថុន", "MicroPython", (S.W / 2, 110), lt, t, size=40)


# ================================================================ 02-03 why a motor driver
def scene_why_weak(img, lt, dur):
    t_pin = cue("why_weak", "ផ្តល់ចរន្ត", dur)
    t_mot = cue("why_weak", "ម៉ូទ័រត្រូវការ", dur)
    pl = mb_photo(img, 420, 470, 330)
    edge = T.to_canvas(pl, MB_BACK_XY["edge"])
    tab1, tab2 = motor_part(img, 1540, 470, 400)
    pts = [(edge[0], edge[1] + 10), (edge[0], 760), (1300, 760), (1300, tab1[1]), tab1]
    T.wire_pulse(img, pts, lt, (lt % 2.0) / 2.0, CYAN, ease_out(seg(lt, t_pin - 0.2, t_pin + 0.3)), w=3)
    chip_at(img, "ចរន្តតិចតួច · 3.3V", "Small current · 3.3 V signal", (430, 880), lt, t_pin, size=34)
    k = ease_out(seg(lt, t_mot, t_mot + 0.4))
    if k > 0:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line(((1060, 760), (1290, 760)), fill=AMBER + (255,), width=26)
        T.bloom(img, lay, 10, 0.8 * k)
        paste_alpha(img, lay, (0, 0), k)
        red_x(img, (1010, 760), 40, k)
        chip_at(img, "ត្រូវការចរន្តច្រើនជាងឆ្ងាយ", "The motor needs far more current", (1540, 880), lt, t_mot, size=34)
    heading(img, "ហេតុអ្វីត្រូវការ Motor Driver?", "Why a motor driver?", lt)


def scene_why_roles(img, lt, dur):
    t_sig = cue("why_roles", "ផ្ញើសញ្ញាបញ្ជា", dur)
    t_ext = cue("why_roles", "ប្រភពខាងក្រៅ", dur)
    t_out = cue("why_roles", "ផ្គត់ផ្គង់ទៅម៉ូទ័រ", dur)
    pl = mb_photo(img, 290, 520, 280)
    edge = T.to_canvas(pl, MB_BACK_XY["edge"])
    mpl = draw_module(img, mplace(0.5, 960, 470))
    tab1, tab2 = motor_part(img, 1640, 470, 340, mirror=True)
    in1 = MP(mpl, "in1")
    sig = bezier((edge[0], edge[1] + 8), (edge[0], 860), (in1[0], 940), in1)
    ks = ease_out(seg(lt, t_sig - 0.3, t_sig + 0.4))
    wire(img, sig, CYAN, ks, w=4, k=ks)
    if ks >= 1:
        dots(img, sig, lt, 1, CYAN, n=2, period=1.6, r=7)
    chip_at(img, "សញ្ញាបញ្ជា", "Control signal", (520, 880), lt, t_sig, size=34)
    plus, minus = battery(img, (1120, 860, 1330, 1030), "Supply", ease_out(seg(lt, t_ext, t_ext + 0.5)))
    vs, gnd = MP(mpl, "vs"), MP(mpl, "gnd")
    ke = ease_out(seg(lt, t_ext, t_ext + 0.6))
    wire(img, bezier((vs[0], vs[1] + 26), (vs[0], vs[1] + 120), (plus[0], plus[1] - 120), plus), WIRE_RED, ke, w=6, k=ke)
    wire(img, bezier((gnd[0], gnd[1] + 26), (gnd[0], gnd[1] + 100), (minus[0], minus[1] - 140), minus), WIRE_BLACK, ke, w=6,
         k=ke)
    chip_at(img, "ប្រភពខាងក្រៅ", "External supply", (1560, 960), lt, t_ext, size=34)
    o1 = MP(mpl, "out1")
    pw = [(o1[0] - 40, o1[1]), (o1[0] - 95, o1[1]), (o1[0] - 95, 190), (tab1[0] - 70, 190), (tab1[0] - 70, tab1[1]), tab1]
    ko = ease_out(seg(lt, t_out - 0.2, t_out + 0.4))
    if ko > 0:
        wire(img, pw, WIRE_RED, ko, w=10, ends=False)
        dots(img, pw, lt, ko, AMBER, n=4, period=0.9, r=12)
        chip_at(img, "ថាមពលម៉ូទ័រ", "Motor power", (1320, 115), lt, t_out, size=34)
    heading(img, "តួនាទី", "micro:bit = signal · L298N = power", lt)


# ================================================================ 04-05 is 3.3 V enough? (L298 datasheet: input HIGH >= 2.3 V)
SC_X, SC_Y0, SC_Y5 = 860, 900, 230       # voltage scale: x, y at 0 V, y at 5 V


def vy(v):
    return SC_Y0 + (SC_Y5 - SC_Y0) * v / 5.0


def volt_scale(img, lt, high=0.0, mark=1.0, ok=0.0):
    panel(img, (SC_X - 70, SC_Y5 - 50, SC_X + 70, SC_Y0 + 50))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((SC_X - 22, SC_Y5, SC_X + 22, SC_Y0), 10, fill=(40, 52, 58, 255))
    if high > 0:
        d.rounded_rectangle((SC_X - 22, SC_Y5, SC_X + 22, vy(2.3)), 10, fill=GREEN + (int(200 * high),))
    for v in range(6):
        d.line(((SC_X - 40, vy(v)), (SC_X - 26, vy(v))), fill=MUTED + (255,), width=3)
    paste_alpha(img, lay, (0, 0), 1)
    for v in (0, 5):
        label(img, (SC_X - 52, vy(v)), f"{v}V", 24, MUTED, anchor="rm")
    if high > 0:
        T._glow_line(img, [(SC_X - 40, vy(2.3)), (SC_X + 60, vy(2.3))], GREEN, 4, high)
        label(img, (SC_X + 80, vy(2.3)), "2.3V", 26, GREEN, high, anchor="lm")
        chip_at(img, "សញ្ញា ហាយ", "HIGH > 2.3V", (SC_X + 300, vy(3.9)), lt, -9, high, size=34)
    if mark > 0:
        T._glow_line(img, [(SC_X - 60, vy(3.3)), (SC_X + 60, vy(3.3))], AMBER, 6, mark)
        label(img, (SC_X + 80, vy(3.3)), "3.3V", 30, AMBER, mark, anchor="lm")
    if ok > 0:
        check(img, (SC_X + 300, vy(2.5)), 46, ok)
        label(img, (SC_X + 380, vy(2.5)), "OK", 40, GREEN, ok, anchor="lm")


def mb_to_scale(img, lt, a=1.0):
    pl = mb_photo(img, 380, 560, 300)
    T.arrow(img, (560, vy(3.3)), (SC_X - 78, vy(3.3)), a, AMBER, 5, 18)
    chip_at(img, "មីក្រូប៊ីត = 3.3V", "micro:bit = 3.3V", (380, 820), lt, -9, a, size=34)
    return pl


def scene_logic_q(img, lt, dur):
    t_ans = cue("logic_q", "ចម្លើយគឺ", dur)
    t_q = cue("logic_q", "ខ្លាំងគ្រប់គ្រាន់", dur)
    mb_to_scale(img, lt)
    volt_scale(img, lt, ok=ease_out(seg(lt, t_ans, t_ans + 0.5)))
    kq = ease_out(seg(lt, t_q, t_q + 0.4)) * (1 - ease_out(seg(lt, t_ans, t_ans + 0.4)))
    if kq > 0:
        chip_at(img, "ខ្លាំងគ្រប់គ្រាន់ ?", "Strong enough for the L298N?", (SC_X + 380, vy(3.3) - 120), lt, t_q, kq, size=36)
    draw_module(img, mplace(0.42, 1620, 560))
    heading(img, "3.3V គ្រប់គ្រាន់ទេ?", "Is 3.3 V enough?", lt)


def scene_logic_high(img, lt, dur):
    t_hi = cue("logic_high", "ពីរក្បៀសបី", dur)
    t_pins = cue("logic_high", "ភ្ជាប់ ភីន", dur)
    mb_to_scale(img, lt)
    volt_scale(img, lt, high=ease_out(seg(lt, t_hi, t_hi + 0.6)), ok=1.0)
    mpl = draw_module(img, mplace(0.42, 1620, 560))
    for i, nm in enumerate(("ena", "in1", "in2")):
        T.pin_ring(img, MP(mpl, nm), lt, t_pins + 0.2 * i, col=CYAN, r=14)
    chip_at(img, "ភ្ជាប់ដោយផ្ទាល់", "micro:bit pins → IN1 · IN2 · ENA directly", (1560, 940), lt, t_pins, size=32)
    chip_at(img, "L298 datasheet", "Input HIGH: min 2.3 V", (1620, 180), lt, t_hi + 0.4, size=28)
    heading(img, "3.3V គ្រប់គ្រាន់ទេ?", "Is 3.3 V enough?", lt)


# ================================================================ 06-07 big pins, then the edge-connector breakout
PAD_ORDER = ["P0", "P1", "P2", "3V", "GND"]
PAD_PH = {"P0": "ភីសូន្យ", "P1": "ភីមួយ", "P2": "ភីពីរ", "3V": "បីវ៉ុល", "GND": "ជីអិនឌី"}


def scene_edge_pins(img, lt, dur):
    pl = mb_front(img, 960, 500, 1.6)
    for nm in PAD_ORDER:
        t0 = cue("edge_pins", PAD_PH[nm], dur)
        p = front_pad(pl, nm)
        T.pin_ring(img, p, lt, t0, col=AMBER, r=40)
        k = ease_out(seg(lt, t0, t0 + 0.4))
        label(img, (p[0], p[1] + 150), nm, 40, AMBER, k)
    chip_at(img, "ភីនធំៗ ៥", "5 big pins", (1600, 260), lt, cue("edge_pins", "ធំៗ", dur), size=38)
    heading(img, "ភីន micro:bit", "micro:bit pins", lt)


DOCK = (560, 70, 1.4)


def scene_edge_board(img, lt, dur):
    t_small = cue("edge_board", "តូចៗ", dur)
    t_dock = cue("edge_board", "ដោត", dur)
    rise = ease_io(seg(lt, t_dock, t_dock + 1.2))
    g = draw_dock(img, *DOCK, lt=lt, rise=rise)
    for nm, ph, xy in (("P8", "ភីប្រាំបី", (470, 640)), ("P16", "ភីដប់ប្រាំមួយ", (470, 520))):
        t0 = max(cue("edge_board", ph, dur), t_dock + 1.0)
        p = T.to_canvas(g, EB_PIN[nm])
        T.pin_ring(img, p, lt, t0, col=AMBER, r=16)
        k = ease_out(seg(lt, t0, t0 + 0.4))
        if k > 0:
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).line(((xy[0] + 40, xy[1]), p), fill=AMBER + (220,), width=3)
            paste_alpha(img, lay, (0, 0), k)
        label(img, xy, nm, 40, AMBER, k, anchor="rm")
    chip_at(img, "ភីនតូចៗ", "Small pins: need a breakout", (1620, 300), lt, t_small, size=34)
    chip_at(img, "Edge Connector Breakout", "micro:bit plugs into the slot", (1620, 860), lt, t_dock, size=32)
    heading(img, "បន្ទះភ្ជាប់ភីន", "Edge connector breakout", lt)


# ================================================================ 08-12 wiring (exactly brief scene 5) + 24 recap
BOARD = (70, 300, 0.9)                       # breakout top-left + scale
MPL = mplace(0.62, 1290, 540)                # L298N
MOTOR_XY, MOTOR_H = (790, 180), 230
BATT_BOX = (1000, 935, 1260, 1068)
WIRES = [  # (name, source, target, colour, line where it appears)
    ("P2 → ENA", "P2", "ena", AMBER, "wire_ena"),
    ("P8 → IN1", "P8", "in1", CYAN, "wire_in"),
    ("P16 → IN2", "P16", "in2", GREEN, "wire_in"),
]
WIRE_PH = {"P2": ("wire_ena", "ភីពីរ"), "P8": ("wire_in", "ភីប្រាំបី"), "P16": ("wire_in", "ភីដប់ប្រាំមួយ")}
ORDER = ["wire_ena", "wire_in", "wire_jumper", "wire_power", "wire_gnd", "recap"]


def wiring_routes():
    """Canvas polylines of every wire (geometry only)."""
    pts = {}
    edge = BOARD[0] + 537 * BOARD[2] + 30                       # just right of the breakout
    for name, src, dst, col, _ in WIRES:
        a, b = T.to_canvas(BOARD, EB_PIN[src]), MP(MPL, dst)
        lane = a[1] + {"P2": 34, "P8": 52, "P16": 70}[src]      # along the black slot, P16 outermost
        pts[src] = ([a, (a[0], lane)] + bezier((a[0] + 0.01, lane), (edge, lane), (edge, lane), (edge, lane), 2)[1:]
                    + bezier((edge, lane), (edge + 120, lane + 330), (b[0] - 120, b[1] + 250), b, 60)[1:])
    g0, g1 = T.to_canvas(BOARD, EB_GND), MP(MPL, "gnd")
    g1 = (g1[0] + 8, g1[1] + 20)
    gx = BOARD[0] + 537 * BOARD[2] + 10
    pts["GND"] = [g0, (gx, g0[1])] + bezier((gx, g0[1]), (gx + 160, g0[1] + 300), (g1[0] - 140, g1[1] + 240), g1, 60)[1:]
    return pts


def motor_routes(mpl, tab1, tab2):
    o1, o2 = MP(mpl, "out1"), MP(mpl, "out2")
    return (bezier((o1[0] - 40, o1[1]), (o1[0] - 180, o1[1]), (tab1[0] + 160, tab1[1]), tab1),
            bezier((o2[0] - 40, o2[1]), (o2[0] - 220, o2[1]), (tab2[0] + 200, tab2[1]), tab2))


def motor_tabs(cx, cy, h):
    """Tab points of motor_part(..., cx, cy, h) without drawing it."""
    s = min(h / 461, 1.6, T.UPSCALE_MAX)
    x0, y0 = cx - 407 * s / 2, cy - 461 * s / 2
    return (x0 + 298 * s, y0 + 107 * s), (x0 + 315 * s, y0 + 207 * s)


def wiring(img, lt, upto, dur=None, scene=None, a=1.0, dots_on=True):
    """Draw the circuit with every wire whose line is <= `upto`; wires of the current line draw in on their cue."""
    now = ORDER.index(upto)
    draw_dock(img, *BOARD, lt=lt, a=a)
    mpl = draw_module(img, MPL, a=a, ena_jumper=0.0)
    routes = wiring_routes()

    def k_of(line, ph):
        i = ORDER.index(line)
        if i < now:
            return 1.0
        if i > now:
            return 0.0
        t0 = cue(scene, ph, dur)
        return ease_io(seg(lt, t0, t0 + 0.9))
    # motor + supply (wire_power)
    kp_m = k_of("wire_power", "ម៉ូទ័រភ្ជាប់")
    kp_s = k_of("wire_power", "ប្រភពថាមពលខាងក្រៅ")
    tab1, tab2 = motor_part(img, *MOTOR_XY, MOTOR_H, a=a * kp_m) if kp_m > 0 else ((0, 0), (0, 0))
    if kp_m > 0:
        r1, r2 = motor_routes(mpl, tab1, tab2)
        wire(img, r1, WIRE_RED, a, 7, kp_m)
        wire(img, r2, WIRE_BLACK, a, 7, kp_m)
    plus, minus = battery(img, BATT_BOX, "Supply", a * kp_s)
    if kp_s > 0:
        vs, gnd = MP(mpl, "vs"), MP(mpl, "gnd")
        wire(img, bezier((vs[0], vs[1] + 26), (vs[0], vs[1] + 80), (plus[0], plus[1] - 60), plus), WIRE_RED, a, 7, kp_s)
        wire(img, bezier((gnd[0] - 8, gnd[1] + 26), (gnd[0] - 8, gnd[1] + 80), (minus[0], minus[1] - 60), minus),
             WIRE_BLACK, a, 7, kp_s)
    # signal wires
    for name, src, dst, col, line in WIRES:
        ln, ph = WIRE_PH[src]
        k = k_of(ln, ph)
        wire(img, routes[src], col, a, 5, k)
        if k >= 1 and dots_on:
            dots(img, routes[src], lt + 0.3 * HEADER_NAMES.index(dst.upper()), a, col, n=2, period=1.8, r=7)
    kg = k_of("wire_gnd", "ជីអិនឌី របស់ មីក្រូប៊ីត")
    wire(img, routes["GND"], WIRE_BLACK, a, 6, kg)
    return mpl, kp_m, kp_s, kg


def tag(img, xy, text, col, a=1.0, size=24):
    """Small mono label on a dark backing (readable over the busy breakout photo)."""
    if a <= 0:
        return
    f = mono(size)
    w = text_w(text, f)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((xy[0] - w / 2 - 8, xy[1] - size * 0.75, xy[0] + w / 2 + 8, xy[1] + size * 0.75), 8,
                                          fill=(8, 14, 16, 235), outline=tuple(col) + (255,), width=2)
    paste_alpha(img, lay, (0, 0), a)
    label(img, xy, text, size, col, a, name="tag:" + text)


def pin_labels(img, a=1.0):
    for nm, (txt, src, dst, col, line) in zip(("P2", "P8", "P16"), WIRES):
        p = T.to_canvas(BOARD, EB_PIN[nm])
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line((p, (p[0], p[1] - 112)), fill=tuple(col) + (230,), width=2)
        paste_alpha(img, lay, (0, 0), a)
        tag(img, (p[0], p[1] - 130), nm, col, a)
    p = T.to_canvas(BOARD, EB_GND)
    tag(img, (BOARD[0] + 537 * BOARD[2] + 60, p[1] - 40), "GND", WHITE, a)


def wire_table(img, lt, upto, dur, scene):
    now = ORDER.index(upto)
    x0, y0, rh = 1640, 250, 64
    panel(img, (x0, y0 - 14, 1890, y0 + rh * 3))
    for i, (txt, src, dst, col, line) in enumerate(WIRES):
        ln, ph = WIRE_PH[src]
        k = 1.0 if ORDER.index(ln) < now else (ease_out(seg(lt, cue(scene, ph, dur), cue(scene, ph, dur) + 0.4))
                                                if ln == upto else 0.0)
        label(img, (x0 + 20, y0 + 22 + i * rh), txt, 26, col, k, anchor="lm")


def wiring_scene(img, lt, dur, scene):
    mpl, kp_m, kp_s, kg = wiring(img, lt, scene, dur, scene)
    pin_labels(img)
    wire_table(img, lt, scene, dur, scene)
    heading(img, "ការតភ្ជាប់", "Wiring", lt)
    return mpl


def scene_wire_ena(img, lt, dur):
    mpl = wiring_scene(img, lt, dur, "wire_ena")
    T.pin_ring(img, MP(mpl, "ena"), lt, cue("wire_ena", "អ៊ីអិនអេ", dur), col=AMBER, r=14)
    chip_at(img, "បញ្ជាល្បឿន", "Speed control", (1760, 520), lt, cue("wire_ena", "បញ្ជាល្បឿន", dur), size=30)


def scene_wire_in(img, lt, dur):
    mpl = wiring_scene(img, lt, dur, "wire_in")
    t = cue("wire_in", "បញ្ជាទិសដៅ", dur)
    for nm in ("in1", "in2"):
        T.pin_ring(img, MP(mpl, nm), lt, t, col=CYAN, r=14)
    chip_at(img, "បញ្ជាទិសដៅ", "Direction control", (1760, 520), lt, t, size=30)


INSET = (1615, 480, 1890, 790)


def jumper_inset(img, lt, t0, a=1.0):
    """Close-up of the ENA header: the yellow jumper lifts off."""
    if a <= 0:
        return
    panel(img, INSET, a, AMBER)
    x0, y0, x1, y1 = INSET
    crop = (490, 690, 730, 960)
    s = (x1 - x0 - 30) / (crop[2] - crop[0])
    sub = module_image().crop(crop)
    sub = sub.resize((int(sub.width * s), int(sub.height * s)), Image.LANCZOS)
    lift = ease_io(seg(lt, t0 + 0.3, t0 + 1.3))
    draw_jumper(sub, (-crop[0] * s, -crop[1] * s, s), (560, 800), (560, 872), 1.0, 0.45 * lift)
    paste_alpha(img, sub, (x0 + 15, y0 + 15), a)
    T.note((x0, y0, x1, y1), "inset", a)


def scene_wire_jumper(img, lt, dur):
    mpl = wiring_scene(img, lt, dur, "wire_jumper")
    t0 = cue("wire_jumper", "ជាំពឺរ", dur)
    k = ease_out(seg(lt, t0 - 0.3, t0 + 0.2))
    T.pin_ring(img, MP(mpl, "ena"), lt, t0, col=RED, r=18)
    if k > 0:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line((MP(mpl, "ena"), (INSET[0], (INSET[1] + INSET[3]) / 2)), fill=AMBER + (200,), width=3)
        paste_alpha(img, lay, (0, 0), k)
    jumper_inset(img, lt, t0, k)
    chip_at(img, "ដក Jumper ចេញពី ENA", "Remove ENA jumper", (1700, 1010), lt, t0, size=28)


def scene_wire_power(img, lt, dur):
    mpl = wiring_scene(img, lt, dur, "wire_power")
    t_m = cue("wire_power", "ម៉ូទ័រភ្ជាប់", dur)
    t_s = cue("wire_power", "ប្រភពថាមពលខាងក្រៅ", dur)
    for nm in ("out1", "out2"):
        T.pin_ring(img, MP(mpl, nm), lt, t_m + 0.4, col=AMBER, r=22)
    chip_at(img, "ម៉ូទ័រ → OUT1 · OUT2", "Motor → OUT1 / OUT2", (500, 110), lt, t_m + 0.3, size=30)
    T.pin_ring(img, MP(mpl, "vs"), lt, t_s + 0.5, col=RED, r=22)
    chip_at(img, "ប្រភពខាងក្រៅ → 12V", "Motor power input", (1480, 1005), lt, t_s + 0.4, size=26)


def scene_wire_gnd(img, lt, dur):
    mpl = wiring_scene(img, lt, dur, "wire_gnd")
    t = cue("wire_gnd", "ជីអិនឌី របស់ មីក្រូប៊ីត", dur)
    T.pin_ring(img, MP(mpl, "gnd"), lt, t + 0.8, col=GREEN, r=24)
    T.pin_ring(img, T.to_canvas(BOARD, EB_GND), lt, t, col=GREEN, r=14)
    chip_at(img, "GND រួម", "Common GND", (1700, 560), lt, t + 0.8, size=36)


def scene_recap(img, lt, dur):
    mpl, *_ = wiring(img, lt, "recap", dur, "recap")
    pin_labels(img)
    t_sig = cue("recap", "ផ្ញើសញ្ញាបញ្ជា", dur)
    t_pow = cue("recap", "ផ្គត់ផ្គង់ថាមពល", dur)
    chip_at(img, "សញ្ញាបញ្ជា 3.3V", "3.3 V control signals", (840, 520), lt, t_sig, size=32)
    k = ease_out(seg(lt, t_pow, t_pow + 0.4))
    if k > 0:
        r1, r2 = motor_routes(mpl, *motor_tabs(*MOTOR_XY, MOTOR_H))
        dots(img, r1, lt, k, AMBER, n=3, period=1.0, r=10)
    chip_at(img, "ថាមពលទៅម៉ូទ័រ", "L298N powers the motor", (1700, 300), lt, t_pow, size=32)
    heading(img, "សរុប", "Summary", lt)


# ================================================================ 13-14 warning: never 5 V into micro:bit
def scene_warn_5v(img, lt, dur):
    t_5v = cue("warn_5v", "ច្រក ប្រាំ វ៉ុល", dur)
    t_no = cue("warn_5v", "មិនត្រូវភ្ជាប់", dur)
    t_max = cue("warn_5v", "បីក្បៀសប្រាំមួយ", dur)
    mpl = draw_module(img, mplace(0.6, 520, 580))
    pl = mb_front(img, 1430, 540, 1.15)
    p5, p3 = MP(mpl, "5v"), front_pad(pl, "3V")
    T.pin_ring(img, p5, lt, t_5v, col=RED, r=26)
    kw = ease_out(seg(lt, t_no - 0.2, t_no + 0.6))
    route = bezier((p5[0], p5[1] + 26), (p5[0], 1000), (p3[0], 1000), (p3[0], p3[1] + 30))
    if kw > 0:
        n = max(2, int(len(route) * kw))
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for i in range(0, n - 1, 2):
            d.line((route[i], route[i + 1]), fill=RED + (255,), width=6)
        paste_alpha(img, lay, (0, 0), 1)
    kx = ease_out(seg(lt, t_no + 0.6, t_no + 1.0))
    red_x(img, route[len(route) // 2], 56, kx, w=14)
    T.pin_ring(img, p3, lt, t_no + 0.4, col=RED, r=30)
    if kx > 0:
        label(img, (700, 160), "L298N 5V", 40, RED, kx, anchor="rm")
        red_x(img, (760, 160), 22, kx, w=8)
        label(img, (820, 160), "micro:bit 3V", 40, RED, kx, anchor="lm")
    chip_at(img, "អតិបរមា 3.6V", "Max 3.6 V", (1430, 120), lt, t_max, size=38)
    heading(img, "ប្រយ័ត្ន!", "Warning", lt)


def scene_warn_usb(img, lt, dur):
    t_usb = cue("warn_usb", "យូអេសប៊ី", dur)
    t_bat = cue("warn_usb", "ប្រអប់ថ្ម", dur)
    pl = mb_photo(img, 820, 620, 480)
    usb = T.to_canvas(pl, MB_BACK_XY["usb"])
    jst = T.to_canvas(pl, MB_BACK_XY["battery"])
    ku = ease_out(seg(lt, t_usb - 0.2, t_usb + 0.5))
    if ku > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        top = usb[1] - 40 - 60 * (1 - ku)
        d.line(((usb[0], top - 60), (usb[0], -20)), fill=(60, 64, 72, 255), width=16)
        d.rounded_rectangle((usb[0] - 26, top - 70, usb[0] + 26, top + 18), 8, fill=(200, 204, 210, 255))
        paste_alpha(img, lay, (0, 0), ku)
        chip_at(img, "ខ្សែ USB", "USB cable", (560, 260), lt, t_usb, size=34)
    kb = ease_out(seg(lt, t_bat - 0.2, t_bat + 0.5))
    if kb > 0:
        bx = (1380, 380, 1700, 560)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle(bx, 18, fill=(36, 38, 44, 255), outline=(120, 124, 132, 255), width=3)
        for i in range(2):
            y = 420 + i * 70
            d.rounded_rectangle((1410, y, 1670, y + 50), 24, fill=(70, 150, 90, 255))
            d.rectangle((1662, y + 15, 1676, y + 35), fill=(200, 200, 205, 255))
        d.line(((1380, 470), (1200, 470), (1200, jst[1]), (jst[0] + 22, jst[1])), fill=(210, 40, 40, 255), width=7)
        d.line(((1380, 490), (1215, 490), (1215, jst[1] + 14), (jst[0] + 22, jst[1] + 14)), fill=(40, 40, 46, 255), width=7)
        paste_alpha(img, lay, (0, 0), kb)
        chip_at(img, "ប្រអប់ថ្ម", "Battery pack", (1540, 660), lt, t_bat, size=34)
    chip_at(img, "ផ្គត់ផ្គង់ micro:bit តាម USB ឬប្រអប់ថ្ម", "Power by USB or battery pack", (960, 990), lt,
            cue("warn_usb", "សូមផ្គត់ផ្គង់", dur) + 0.3, size=34)
    heading(img, "ថាមពល micro:bit", "Powering the micro:bit", lt)


# ================================================================ 15-20 MicroPython: direction + speed (code panel right)
CODE_BOX = (1290, 30, 1890, 30 + panel_h(len(CODE), 17))
CODE_ACTIVE = {"digital": (10, 11), "fwd": (22, 23, 27, 28, 29), "rev": (24, 25, 30, 31, 32), "pause": (8, 9),
               "stop": (20, 21, 33, 34, 35), "analog": (5, 12), "range": (2, 12), "duty": (12,)}
TRUTH = [(1, 0, "SPEED", "ទៅមុខ", "Forward"), (0, 1, "SPEED", "ថយក្រោយ", "Reverse"), ("–", "–", 0, "ឈប់", "Stop")]
TT_BOX = (70, 170, 1240, 520)
TT_COLS = (250, 470, 690)


def truth_table(img, active, a=1.0):
    x0, y0, x1, y1 = TT_BOX
    panel(img, TT_BOX, a)
    for x, h in zip(TT_COLS, ("P8 (IN1)", "P16 (IN2)", "P2 (ENA)")):
        label(img, (x, y0 + 42), h, 26, MUTED, a)
    label(img, (980, y0 + 42), "Motor", 26, MUTED, a, f=font(26, "Medium"))
    rh = (y1 - y0 - 80) / 3
    for i, (i1, i2, en, kh, en_txt) in enumerate(TRUTH):
        y = y0 + 76 + i * rh
        on = i == active
        if on:
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((x0 + 10, y + 2, x1 - 10, y + rh - 6), 12, fill=AMBER + (70,),
                                                  outline=AMBER + (255,), width=3)
            paste_alpha(img, lay, (0, 0), a)
        cy = y + rh / 2 - 2
        for x, v in zip(TT_COLS, (i1, i2, en)):
            label(img, (x, cy), str(v), 32, AMBER if on else WHITE, a, name=f"tt{i}{x}")
        draw_text(img, (930, cy - 14), kh, font(30), WHITE, a, anchor="lm")
        draw_text(img, (930, cy + 22), en_txt, font(20, "Medium"), MUTED, a, anchor="lm")
        T.note((930, cy - 36, x1 - 14, cy + 36), "tt:" + kh, a)


def code_state(img, lt, mode, speed, leds=None, press=(False, False)):
    """Lower-left: micro:bit front (buttons, LEDs) -> motor."""
    pl = mb_front(img, 330, 800, 0.62, leds, press)
    motor_disk(img, (920, 800), 120, spin(lt, speed), (1 if speed(lt) > 0.05 else (-1 if speed(lt) < -0.05 else 0)),
               stop=mode == "stop")
    T.arrow(img, (520, 800), (760, 800), 1, MUTED, 4, 16)
    return pl


def ramp(t, t_on, sign=1, t_off=1e9):
    return sign * 0.8 * clamp01((t - t_on) / 0.6) * (1 - clamp01((t - t_off) / 0.6))


def scene_code_fwd(img, lt, dur):
    t_dg = cue("code_fwd", "រ៉ាយ ឌីជីថល", dur)
    t_a = cue("code_fwd", "ប៊ូតុង អេ", dur)
    t_run = cue("code_fwd", "ម៉ូទ័រវិលទៅមុខ", dur)
    total = sum(len(x) + 1 for x in CODE)
    chars = total * clamp01(lt / max(t_a - 0.4, 1.5))
    active = CODE_ACTIVE["fwd"] if lt >= t_a else (CODE_ACTIVE["digital"] if lt >= t_dg else ())
    code_panel(img, CODE_BOX, CODE, chars=chars, active=active if chars >= total else ())
    truth_table(img, 0 if lt >= t_run else None)
    code_state(img, lt, "fwd" if lt >= t_run else None, lambda t: ramp(t, t_run),
               ARROW_N if lt >= t_run else None, (lt >= t_a, False))
    label(img, (650, 690), "pin8 = 1   pin16 = 0", 26, AMBER, ease_out(seg(lt, t_a + 0.5, t_a + 0.9)))
    chip_at(img, "ប៊ូតុង A = ទៅមុខ", "Button A = Forward", (650, 1000), lt, t_a, size=30)
    heading(img, "ទិសដៅ · write_digital", "Direction in MicroPython", lt)


def scene_code_rev(img, lt, dur):
    t_b = cue("code_rev", "ប៊ូតុង ប៊ី", dur)
    t_run = cue("code_rev", "ម៉ូទ័រវិលក្នុងទិសដៅផ្ទុយ", dur)
    code_panel(img, CODE_BOX, CODE, active=CODE_ACTIVE["rev"] if lt >= t_b else CODE_ACTIVE["fwd"])
    truth_table(img, 1 if lt >= t_b else 0)
    sp = lambda t: ramp(t, -9, 1, t_b) + ramp(t, t_run, -1)  # noqa: E731
    code_state(img, lt, None, sp, ARROW_S if lt >= t_run else ARROW_N, (lt < t_b, lt >= t_b))
    label(img, (650, 690), "pin8 = 0   pin16 = 1" if lt >= t_b else "pin8 = 1   pin16 = 0", 26, AMBER)
    chip_at(img, "ប៊ូតុង B = ថយក្រោយ", "Button B = Reverse", (650, 1000), lt, t_b, size=30)
    heading(img, "ទិសដៅ · write_digital", "Direction in MicroPython", lt)


def scene_code_stop(img, lt, dur):
    t_p = cue("code_stop", "បញ្ឈប់ម៉ូទ័រ", dur)
    t_ab = cue("code_stop", "អេ និង ប៊ី", dur)
    t_st = cue("code_stop", "ម៉ូទ័រឈប់", dur)
    act = CODE_ACTIVE["stop"] if lt >= t_ab else (CODE_ACTIVE["pause"] if lt >= t_p else CODE_ACTIVE["rev"])
    code_panel(img, CODE_BOX, CODE, active=act)
    truth_table(img, 2 if lt >= t_st else 1)
    sp = lambda t: ramp(t, -9, -1, t_p)  # noqa: E731
    code_state(img, lt, "stop" if lt >= t_st else None, sp, IMG_NO if lt >= t_st else ARROW_S, (lt >= t_ab, lt >= t_ab))
    if t_p <= lt < t_ab:
        chip_at(img, "ឈប់បន្តិចសិន", "stop() + sleep(300) before a new direction", (650, 690), lt, t_p, size=26)
    chip_at(img, "A + B = ឈប់", "A+B = Stop", (650, 1000), lt, t_ab, size=30)
    heading(img, "ទិសដៅ · write_digital", "Direction in MicroPython", lt)


DUTY = [(512, "512 ≈ 50%", 0.5), (1023, "1023 = 100%", 1.0)]


def speed_panel(img, lt, t_range, t_duty, a_range=1.0, duty_too=True):
    """0-1023 (micro:bit) vs 0-255 (Arduino) bars + PWM at 512 and 1023."""
    k = ease_out(seg(lt, t_range, t_range + 0.5)) * a_range
    if k > 0:
        for i, (x1v, txt, col) in enumerate(((1023, "micro:bit  0 - 1023", GREEN), (255, "Arduino  0 - 255", MUTED))):
            y = (300 if duty_too else 330) + i * 130 - (90 if duty_too else 0)
            panel(img, (70, y - 40, 1240, y + 40), k)
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((420, y - 14, 420 + 780 * x1v / 1023, y + 14), 8,
                                                  fill=tuple(col) + (255,))
            paste_alpha(img, lay, (0, 0), k)
            label(img, (96, y), txt, 26, col, k, anchor="lm")
        red_x(img, (1200, (300 if duty_too else 330) + 130 - (90 if duty_too else 0)), 20, k if lt > t_range + 1.0 else 0, w=6)
    for i, (val, txt, duty) in enumerate(DUTY):
        t0 = t_duty + i * 0.8
        kd = ease_out(seg(lt, t0, t0 + 0.5))
        if kd <= 0:
            continue
        y = 560 + i * 200
        box = (300, y, 1000, y + 150)
        panel(img, box, kd)
        pwm_wave(img, box, lt, duty, kd, cycles=5, scroll=0.4)
        label(img, (90, y + 75), txt, 30, AMBER, kd, anchor="lm")
        fan(img, (1130, y + 75), 62, spin(lt, lambda t, s=duty: 1.2 * s * clamp01((t - t0) / 0.6)), kd)


def scene_speed_pin(img, lt, dur):
    t_an = cue("speed_pin", "រ៉ាយ អាណាឡូក", dur)
    t_ena = cue("speed_pin", "អ៊ីអិនអេ", dur)
    code_panel(img, CODE_BOX, CODE, active=CODE_ACTIVE["analog"] if lt >= t_an else ())
    chip_at(img, "pin2.write_analog()", "P2 → ENA = speed", (650, 230), lt, t_an, size=40)
    pl = mb_front(img, 300, 600, 0.6)
    mpl = draw_module(img, mplace(0.44, 930, 600), ena_jumper=0.0)
    p2, ena = front_pad(pl, "P2"), MP(mpl, "ena")
    route = bezier(p2, (p2[0], p2[1] + 260), (ena[0], ena[1] + 230), ena)
    wire(img, route, AMBER, w=5)
    k = ease_out(seg(lt, t_ena, t_ena + 0.4))
    dots(img, route, lt, k, AMBER, n=3, period=1.4, r=8)
    T.pin_ring(img, ena, lt, t_ena, col=AMBER, r=16)
    T.pin_ring(img, p2, lt, t_an, col=AMBER, r=22)
    heading(img, "ល្បឿន · write_analog", "Speed with write_analog", lt)


def scene_speed_range(img, lt, dur):
    t_r = cue("speed_range", "សូន្យ ដល់ មួយពាន់", dur)
    code_panel(img, CODE_BOX, CODE, active=CODE_ACTIVE["range"])
    speed_panel(img, lt, t_r, 1e9, duty_too=False)
    chip_at(img, "0 - 1023", "micro:bit write_analog range", (650, 700), lt, t_r + 0.4, size=44)
    heading(img, "ល្បឿន · write_analog", "Speed with write_analog", lt)


def scene_speed_duty(img, lt, dur):
    t_100 = cue("speed_duty", "មួយពាន់", dur)
    t_50 = cue("speed_duty", "ប្រាំរយដប់ពីរ", dur)
    code_panel(img, CODE_BOX, CODE, active=CODE_ACTIVE["duty"])
    speed_panel(img, lt, -9, min(t_100, t_50) - 0.6)
    chip_at(img, "Duty Cycle", "1023 = 100%  ·  512 ≈ 50%", (650, 990), lt, t_100, size=34)
    heading(img, "ល្បឿន · write_analog", "Speed with write_analog", lt)


# ================================================================ 21-23 test
TEST_ROWS = [("A → ទៅមុខ", "A → Forward"), ("B → ថយក្រោយ", "B → Reverse"), ("A+B → ឈប់", "A+B → Stop")]


def test_layout(img, lt, leds, press, speed, stop, active):
    mb_front(img, 560, 560, 1.25, leds, press)
    motor_disk(img, (1300, 560), 170, spin(lt, speed), (1 if speed(lt) > 0.05 else (-1 if speed(lt) < -0.05 else 0)),
               stop=stop)
    for i, (kh, en) in enumerate(TEST_ROWS):
        if i <= active:
            chip_at(img, kh, en, (460 + i * 500, 960), lt, -9, 1.0 if i == active else 0.55, size=32)


def scene_test_a(img, lt, dur):
    t_a = cue("test_a", "ចុច អេ", dur)
    t_arr = cue("test_a", "អេក្រង់បង្ហាញព្រួញ", dur)
    t_up = cue("test_a", "បញ្ចូលកម្មវិធី", dur)
    test_layout(img, lt, ARROW_N if lt >= t_a + 0.3 else None, (lt >= t_a, False), lambda t: ramp(t, t_a + 0.3),
                False, 0 if lt >= t_a else -1)
    if lt < t_a:
        chip_at(img, "បញ្ចូលកម្មវិធី", "Flash the program to the micro:bit", (960, 960), lt, t_up, size=32)
    if lt >= t_arr:
        T.pin_ring(img, (560, 480), lt, t_arr, col=RED, r=110)
    heading(img, "សាកល្បង", "Test", lt)


def scene_test_b(img, lt, dur):
    t_b = cue("test_b", "ចុច ប៊ី", dur)
    t_ab = cue("test_b", "អេ និង ប៊ី", dur)
    if lt < t_ab:
        test_layout(img, lt, ARROW_S, (False, True), lambda t: ramp(t, -9, 1, t_b) + ramp(t, t_b + 0.6, -1), False, 1)
    else:
        test_layout(img, lt, IMG_NO, (True, True), lambda t: ramp(t, t_b + 0.6, -1, t_ab), True, 2)
    heading(img, "សាកល្បង", "Test", lt)


def scene_test_swap(img, lt, dur):
    t_wrong = cue("test_swap", "ខុសទិស", dur)
    t_sw = cue("test_swap", "ប្តូរខ្សែ", dur)
    mpl = draw_module(img, mplace(0.62, 1250, 540), ena_jumper=0.0)
    tab1, tab2 = motor_part(img, 420, 540, 380)
    o1, o2 = MP(mpl, "out1"), MP(mpl, "out2")
    k = ease_io(seg(lt, t_sw, t_sw + 1.0))
    ys = (o1[1] + (o2[1] - o1[1]) * k, o2[1] + (o1[1] - o2[1]) * k)    # wire ends slide to the other screw
    wire(img, bezier((o1[0] - 40, ys[0]), (750, ys[0]), (tab1[0] + 160, tab1[1]), tab1), WIRE_RED, w=8)
    wire(img, bezier((o2[0] - 40, ys[1]), (720, ys[1]), (tab2[0] + 200, tab2[1]), tab2), WIRE_BLACK, w=8)
    for nm in ("out1", "out2"):
        T.pin_ring(img, MP(mpl, nm), lt, t_sw, col=AMBER, r=24)
    sp = lambda t: ramp(t, -9, -1, t_sw) + ramp(t, t_sw + 1.0, 1)  # noqa: E731
    motor_disk(img, (420, 900), 90, spin(lt, sp), (-1 if lt < t_sw + 0.4 else (1 if lt > t_sw + 1.0 else 0)))
    if lt < t_sw:
        chip_at(img, "វិលខុសទិស?", "Spinning the wrong way?", (1250, 120), lt, t_wrong, size=34)
    else:
        chip_at(img, "ប្តូរខ្សែ OUT1 ↔ OUT2", "Swap the motor wires at OUT1 / OUT2", (1250, 120), lt, t_sw, size=34)
    heading(img, "ខុសទិស?", "Wrong direction?", lt)


# ================================================================ 25 three points + Seksaa Tech end card
CHECKS = [("ភ្ជាប់ GND រួមគ្នា", "Common GND", "ទីមួយ"),
          ("ដក Jumper ENA ពេលប្រើ PWM", "Remove ENA jumper for PWM", "ទីពីរ"),
          ("កុំភ្ជាប់ 5V ទៅ micro:bit", "Never 5V into micro:bit", "ទីបី")]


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
    T.note((S.W / 2 - 400, y - 50, S.W / 2 + 400, y + 420), "endcard", k)


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    ka = 1 - ease_io(seg(lt, speak - 0.2, speak + 0.4))
    if ka > 0:
        x0, x1 = 360, 1560
        for i, (kh, en, ph) in enumerate(CHECKS):
            t0 = cue("end", ph, dur)
            k = ease_out(seg(lt, t0, t0 + 0.5))
            if k <= 0:
                continue
            y = 250 + i * 230
            panel(img, (x0, y, x1, y + 180), k * ka, RED if i == 2 else GREEN, (12, 24, 28, 235), 20)
            lay = T.light_layer(img)
            d = ImageDraw.Draw(lay)
            d.ellipse((x0 + 40, y + 55, x0 + 110, y + 125), outline=GREEN + (255,), width=5)
            kt = ease_out(seg(lt, t0 + 0.3, t0 + 0.7))
            if kt > 0:
                d.line(((x0 + 55, y + 90), (x0 + 70, y + 106), (x0 + 70 + 25 * kt, y + 106 - 34 * kt)), fill=GREEN + (255,),
                       width=7)
            paste_alpha(img, lay, (0, 0), k * ka)
            label(img, (x0 + 170, y + 90), str(i + 1), 60, AMBER, k * ka, f=font(60, "Medium"), name=f"n{i}")
            draw_text(img, (x0 + 240, y + 70), kh, font(44), WHITE, k * ka, anchor="lm")
            draw_text(img, (x0 + 240, y + 130), en, font(28, "Medium"), MUTED, k * ka, anchor="lm")
            T.note((x0 + 240, y + 30, x1 - 20, y + 155), "check:" + en, k * ka)
        heading(img, "ចងចាំបីចំណុច", "Remember 3 things", lt, ka)
    if lt >= speak:
        end_card(img, lt - speak)


SCENES = {"intro": scene_intro, "python": scene_python, "why_weak": scene_why_weak, "why_roles": scene_why_roles,
          "logic_q": scene_logic_q, "logic_high": scene_logic_high, "edge_pins": scene_edge_pins,
          "edge_board": scene_edge_board, "wire_ena": scene_wire_ena, "wire_in": scene_wire_in,
          "wire_jumper": scene_wire_jumper, "wire_power": scene_wire_power, "wire_gnd": scene_wire_gnd,
          "warn_5v": scene_warn_5v, "warn_usb": scene_warn_usb, "code_fwd": scene_code_fwd, "code_rev": scene_code_rev,
          "code_stop": scene_code_stop, "speed_pin": scene_speed_pin, "speed_range": scene_speed_range,
          "speed_duty": scene_speed_duty, "test_a": scene_test_a, "test_b": scene_test_b, "test_swap": scene_test_swap,
          "recap": scene_recap, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"intro": "intro", "python": "intro", "logic_q": "logic", "logic_high": "logic",
            "wire_ena": "wire", "wire_in": "wire", "wire_jumper": "wire", "wire_power": "wire", "wire_gnd": "wire",
            "code_fwd": "code", "code_rev": "code", "code_stop": "code", "speed_pin": "code", "speed_range": "code",
            "speed_duty": "code", "test_a": "test", "test_b": "test"}
HARD_CUT_INTO = set()
