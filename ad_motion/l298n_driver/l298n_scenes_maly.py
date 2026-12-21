"""L298N motor driver lesson scenes (Arduino UNO series), motion style 4 `lab`. fn(img, lt, dur), 16:9 only (user 2026-12-17).

Hero: a code-drawn top view of the standard red L298N module (black heatsink, blue screw terminals, header with
ENA/ENB jumpers). User reference images (assets/ref) as framed cards with a slow push-in. Timing: cue(scene, phrase, dur)
= when Maly says the phrase (characters spread evenly over the spoken part).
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
import au_scenes as AU  # noqa: E402   (Arduino UNO episode: board geometry + small helpers)
from au_scenes import mono, glow, chip_at, heading, caption, fan, place, draw_uno, dpin, panel_h  # noqa: E402

A = D / "assets"
REF = A / "ref"
MOTOR = A / "DC-Motor.png"            # 407x461, white background
R_TRIO = "uno_l298n_motor.png"
R_CLOSE = "l298n_closeup_jumper.png"
R_DUAL = "dual_hbridge_two_motors.png"
R_HEAT = "l298n_heat.png"
R_KIT = "kit_flatlay_psu_wires.png"

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
BRIEF = json.loads((D / "brief.json").read_text())["additional_section"]
CODE = BRIEF["arduino_example"]["code_lines"]
VIOLET = (190, 140, 255)


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


# ================================================================ reference image card (push-in, exact point mapping)
@functools.lru_cache(maxsize=8)
def _ref(name):
    return Image.open(REF / name).convert("RGB")


def _crop(name, box, z, focus):
    src = _ref(name)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sc = max(w / src.width, h / src.height) * z
    cw, ch = w / sc, h / sc
    left = min(max(src.width * focus[0] - cw / 2, 0), src.width - cw)
    top = min(max(src.height * focus[1] - ch / 2, 0), src.height - ch)
    return sc, left, top, cw, ch


def _zoom(lt, dur, zoom):
    return zoom[0] + (zoom[1] - zoom[0]) * ease_io(clamp01(lt / max(dur, 1e-6)))


def card(img, name, box, lt, dur, delay=0.0, a=1.0, zoom=(1.0, 1.08), focus=(0.5, 0.5), pop=True):
    """User reference image in a rounded frame, slow push-in towards `focus`. pop=False: on screen from frame 0."""
    k = ease_out(seg(lt, delay, delay + 0.6)) if pop else 1.0
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    sc, left, top, cw, ch = _crop(name, box, _zoom(lt, dur, zoom), focus)
    im = _ref(name).resize((w, h), Image.LANCZOS, box=(left, top, left + cw, top + ch)).convert("RGBA")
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


def card_pt(name, box, xy, lt, dur, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
    """Source pixel of a card image -> canvas point at this moment of the push-in."""
    sc, left, top, _, _ = _crop(name, box, _zoom(lt, dur, zoom), focus)
    return box[0] + (xy[0] - left) * sc, box[1] + (xy[1] - top) * sc


def callout(img, anchor, xy, kh, en, lt, delay=0.0, a=1.0, size=32, col=CYAN):
    """Ring on the real feature -> leader line -> chip centred at xy."""
    kd = ease_out(seg(lt, delay, delay + 0.3))
    if kd <= 0 or a <= 0:
        return
    kl = ease_out(seg(lt, delay + 0.1, delay + 0.5))
    ax, ay = anchor
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((ax - 13, ay - 13, ax + 13, ay + 13), outline=col + (255,), width=4)
    d.ellipse((ax - 5, ay - 5, ax + 5, ay + 5), fill=WHITE + (255,))
    d.line(((ax, ay), (ax + (xy[0] - ax) * kl, ay + (xy[1] - ay) * kl)), fill=col + (230,), width=3)
    T.bloom(img, lay, 6, 0.7 * a)
    paste_alpha(img, lay, (0, 0), kd * a)
    chip_at(img, kh, en, xy, lt, delay + 0.4, a, size)


def label(img, xy, text, size=26, col=WHITE, a=1.0, anchor="mm", f=None, name=None):
    """Plain Latin/mono label (noted for the overlap test)."""
    if a <= 0:
        return
    f = f or mono(size)
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w, h = text_w(text, f), size * 1.1
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - h / 2, x + w, xy[1] + h / 2), name or text, a)


# ================================================================ the L298N module (code-drawn, top view, 1000x1000 units)
MOD = 1000
MXY = {"ic": (500, 375), "heatsink": (500, 170), "out1": (150, 445), "out2": (150, 575), "out3": (850, 445),
       "out4": (850, 575), "vs": (180, 845), "gnd": (300, 845), "5v": (420, 845), "ena": (560, 835),
       "in1": (624, 872), "in2": (688, 872), "in3": (752, 872), "in4": (816, 872), "enb": (880, 835),
       "j5v": (140, 690), "reg": (500, 640)}
HEADER_X = [560, 624, 688, 752, 816, 880]
HEADER_NAMES = ["ENA", "IN1", "IN2", "IN3", "IN4", "ENB"]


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
    # PCB with a lighter top edge, mounting holes, silkscreen frame
    d.rounded_rectangle((60, 60, 940, 940), 34, fill=(150, 18, 24, 255))
    d.rounded_rectangle((60, 54, 934, 930), 34, fill=(205, 32, 38, 255))
    d.rounded_rectangle((84, 78, 910, 906), 26, outline=(240, 220, 220, 120), width=2)
    for x, y in ((112, 106), (882, 106), (112, 878), (882, 878)):
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(225, 210, 150, 255))
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(24, 26, 30, 255))
    # SMD diodes (4 per side)
    for x in (205, 795):
        for i in range(4):
            y = 175 + i * 52
            d.rectangle((x - 34, y - 14, x + 34, y + 14), fill=(24, 24, 28, 255))
            d.rectangle((x - 46, y - 10, x - 34, y + 10), fill=(200, 200, 205, 255))
            d.rectangle((x + 34, y - 10, x + 46, y + 10), fill=(200, 200, 205, 255))
            d.rectangle((x + 18, y - 14, x + 24, y + 14), fill=(170, 170, 170, 255))
    # chip legs (Multiwatt-15), drawn first so the body covers their tops
    for i in range(15):
        x = 372 + i * 18.3
        y1 = 520 if i % 2 == 0 else 498
        d.rectangle((x - 4, 410, x + 4, y1), fill=(205, 210, 216, 255))
        d.ellipse((x - 8, y1 - 8, x + 8, y1 + 8), fill=(225, 228, 232, 255))
    # heatsink: black plate with fins (seen from above) + chip tab
    d.rounded_rectangle((300, 36, 700, 300), 10, fill=(22, 23, 26, 255), outline=(60, 62, 68, 255), width=3)
    for i in range(7):
        x = 330 + i * 57
        d.rectangle((x, 46, x + 26, 292), fill=(48, 50, 56, 255))
        d.line((x + 2, 50, x + 2, 288), fill=(95, 98, 106, 255), width=3)
    d.rectangle((345, 290, 655, 312), fill=(150, 154, 160, 255))
    d.rounded_rectangle((350, 300, 650, 420), 8, fill=(30, 31, 35, 255), outline=(70, 72, 78, 255), width=2)
    _screw(d, 500, 248, 26)
    d.text((500, 368), "L298N", font=font(44, "Medium"), fill=(205, 208, 214, 255), anchor="mm")
    # electrolytic capacitors (top view)
    for cx in (350, 650):
        cy = 618
        d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=(20, 22, 30, 255))
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), fill=(190, 196, 204, 255))
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), outline=(150, 156, 164, 255), width=4)
        d.line((cx - 25, cy, cx + 25, cy), fill=(120, 126, 134, 255), width=5)
        d.line((cx, cy - 25, cx, cy + 25), fill=(120, 126, 134, 255), width=5)
        d.pieslice((cx - 52, cy - 52, cx + 52, cy + 52), 200, 250, fill=(60, 70, 110, 255))
    # 78M05 regulator
    d.rectangle((455, 600, 545, 680), fill=(28, 28, 32, 255))
    d.rectangle((470, 580, 530, 600), fill=(190, 195, 200, 255))
    d.text((500, 640), "78M05", font=font(18, "Medium"), fill=(170, 170, 175, 255), anchor="mm")
    # screw terminals
    _terminal(d, (70, 370, 232, 650), [(150, 445), (150, 575)])
    _terminal(d, (768, 370, 930, 650), [(850, 445), (850, 575)])
    _terminal(d, (118, 776, 484, 918), [(180, 845), (300, 845), (420, 845)])
    # 5V-EN jumper pins + header pins (ENA, IN1..IN4, ENB front row; 5V pins behind ENA / ENB)
    hd = [(110, 690), (170, 690)] + [(x, 872) for x in HEADER_X] + [(560, 800), (880, 800)]
    for x, y in hd:
        d.rectangle((x - 27, y - 27, x + 27, y + 27), fill=(20, 20, 22, 255))
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(222, 190, 90, 255))
    # silkscreen
    f, fs = font(26, "Medium"), font(22, "Medium")
    sk = (250, 245, 240, 255)
    d.text((245, 418), "OUT1", font=f, fill=sk, anchor="lm")
    d.text((245, 548), "OUT2", font=f, fill=sk, anchor="lm")
    d.text((755, 418), "OUT3", font=f, fill=sk, anchor="rm")
    d.text((755, 548), "OUT4", font=f, fill=sk, anchor="rm")
    for x, t in ((180, "12V"), (300, "GND"), (420, "5V")):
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
    cb = tuple(v * s for v in box)
    cb = (x0 + cb[0], y0 + cb[1], x0 + cb[2], y0 + cb[3])
    d.rounded_rectangle((cb[0] + 4, cb[1] + 6, cb[2] + 4, cb[3] + 6), 6, fill=(0, 0, 0, 120))
    d.rounded_rectangle(cb, 6, fill=(240, 190, 30, 255), outline=(150, 110, 10, 255), width=2)
    d.rectangle((cb[0] + 6 * s, cb[1] + 8 * s, cb[2] - 6 * s, cb[1] + 18 * s), fill=(255, 225, 110, 255))
    paste_alpha(img, lay, (0, 0), a * (1 - 0.7 * lift))


def draw_module(img, pl, lt=99.0, delay=0.0, a=1.0, ena_jumper=1.0, ena_lift=0.0):
    x0, y0, s = pl
    T.part(img, module_image(), x0 + MOD * s / 2, y0 + MOD * s / 2, MOD * s, lt, delay, a, max_scale=s)
    k = ease_out(seg(lt, delay, delay + 0.6)) * a
    if k > 0:
        draw_jumper(img, pl, (110, 690), (170, 690), k)                    # 5V-EN (regulator) jumper
        draw_jumper(img, pl, (880, 800), (880, 872), k)                    # ENB jumper
        draw_jumper(img, pl, (560, 800), (560, 872), k * ena_jumper, ena_lift)   # ENA jumper
    return pl


# ================================================================ small drawn parts
def motor_part(img, cx, cy, h, lt=99.0, delay=0.0, a=1.0):
    """Real DC motor photo; returns the canvas points of its two tabs."""
    x0, y0, s = T.part(img, MOTOR, cx, cy, h, lt, delay, a, max_scale=1.6)
    return (x0 + 298 * s, y0 + 107 * s), (x0 + 315 * s, y0 + 207 * s)


def wire(img, pts, col, a=1.0, w=6):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=(0, 0, 0, 120), width=w + 4, joint="curve")
    d.line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)


def dots(img, pts, lt, a=1.0, col=AMBER, n=3, period=1.2, r=9, reverse=False):
    """Glowing charge dots running along a polyline."""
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


def panel(img, box, a=1.0, outline=(70, 90, 90), fill=(8, 16, 18, 235), r=18):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=tuple(outline) + (255,), width=3)
    paste_alpha(img, lay, (0, 0), a)


def meter(img, box, value, a=1.0):
    """Hand-held multimeter: yellow body, LCD value."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 22, fill=(240, 180, 30, 255), outline=(120, 80, 10, 255), width=3)
    d.rounded_rectangle((x0 + 18, y0 + 18, x1 - 18, y0 + (y1 - y0) * 0.62), 10, fill=(150, 170, 140, 255))
    d.ellipse(((x0 + x1) / 2 - 22, y1 - 52, (x0 + x1) / 2 + 22, y1 - 8), fill=(40, 40, 44, 255))
    paste_alpha(img, lay, (0, 0), a)
    lh = (y1 - y0) * 0.62 - 18
    draw_text(img, ((x0 + x1) / 2, y0 + 18 + lh / 2), value, mono(int(lh * 0.55)), (20, 30, 20), a, anchor="mm")
    T.note(box, "meter:" + value, a)


def battery(img, box, text, a=1.0):
    """External supply: dark pack, red + / black - marks."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 16, fill=(30, 30, 34, 255), outline=AMBER + (255,), width=3)
    d.rectangle((x0, y0, x1, y0 + 46), fill=AMBER + (255,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, ((x0 + x1) / 2, (y0 + y1) / 2 + 22), text, font(44, "Medium"), WHITE, a, anchor="mm")
    T.note(box, "battery", a)


def pill(img, xy, kh, en, on, a=1.0, size=30):
    """Signal state chip: green when HIGH, grey when LOW."""
    if a <= 0:
        return
    c = T.chip(kh, en, size)
    x, y = xy[0] - c.width / 2, xy[1] - c.height / 2
    if on:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x - 4, y - 4, x + c.width + 4, y + c.height + 4), 20, outline=GREEN + (255,),
                                              width=5)
        T.bloom(img, lay, 10, 0.9 * a)
        paste_alpha(img, lay, (0, 0), a)
    paste_alpha(img, c, (x, y), a * (1.0 if on else 0.75))
    T.note((x, y, x + c.width, y + c.height), "pill:" + kh, a)


def code_panel(img, box, lines, a=1.0, chars=None, title="L298N_Motor.ino", size=22, active=()):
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
        d.rectangle((x0 + 8, y - 5, x1 - 8, y + lh - 7), fill=AMBER + (60,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x1 - 20, y0 + 23), title, font(22, "Medium"), MUTED, a, anchor="rm")
    f = mono(size)
    left = 10 ** 9 if chars is None else int(chars)
    for i, ln in enumerate(lines):
        txt = ln[:max(0, left)]
        left -= len(ln)
        if txt:
            draw_text(img, (x0 + 26, y0 + 58 + i * lh), txt, f, AMBER if i in active else WHITE, a, anchor="lt")
        elif left < 0:
            break
    T.note(box, "code:" + title, a)


# ================================================================ 00 intro (user photo: UNO + L298N + motor)
TRIO = [("អាឌុយណូ អ៊ូណូ", "Arduino UNO", 0.215, "អាឌុយណូ"), ("ម៉ូទ័រ ដ្រាយវ័រ", "L298N Motor Driver", 0.56, "តើយើងត្រូវធ្វើ"),
        ("ម៉ូទ័រ ៦ វ៉ុល", "6V DC Motor", 0.86, "ម៉ូទ័រ ឌីស៊ី")]


def scene_intro(img, lt, dur):
    box = (170, 80, 1750, 970)
    card(img, R_TRIO, box, lt, dur, pop=False, zoom=(1.0, 1.05))
    for kh, en, fx, ph in TRIO:
        chip_at(img, kh, en, (box[0] + (box[2] - box[0]) * fx, 905), lt, cue("intro", ph, dur), size=36)


# ================================================================ 01 why a driver
def scene_why(img, lt, dur):
    pl = place(0.48, 430, 600)
    draw_uno(img, pl)
    t_weak = cue("why", "មិនអាចផ្គត់ផ្គង់", dur)
    t_drv = cue("why", "ម៉ូទ័រ ដ្រាយវ័រ", dur)
    tab1, tab2 = motor_part(img, 1620, 580, 520)
    p7 = dpin(pl, 7)
    k_old = 1 - ease_io(seg(lt, t_drv - 0.2, t_drv + 0.3))
    if k_old > 0:
        pts = [p7, (p7[0], 300), (tab1[0], 300), tab1]
        T.wire_pulse(img, pts, lt, (lt % 2.4) / 2.4, CYAN, k_old, w=3)
        chip_at(img, "ព្រិន អាឌុយណូ", "≈ 20 mA (max 40 mA)", (330, 215), lt, 0.6, k_old, size=30)
        chip_at(img, "ម៉ូទ័រ", "needs 100s of mA", (1600, 215), lt, 0.9, k_old, size=30)
        kx = ease_out(seg(lt, t_weak, t_weak + 0.4)) * k_old
        if kx > 0:
            lay = T.light_layer(img)
            d = ImageDraw.Draw(lay)
            d.line((1060, 260, 1140, 340), fill=RED + (255,), width=9)
            d.line((1060, 340, 1140, 260), fill=RED + (255,), width=9)
            T.bloom(img, lay, 8, kx)
            paste_alpha(img, lay, (0, 0), kx)
            chip_at(img, "ចរន្តមិនគ្រប់គ្រាន់", "Not enough current", (1100, 430), lt, t_weak + 0.2, k_old, size=34)
    k = ease_out(seg(lt, t_drv, t_drv + 0.6))
    if k > 0:
        mp = draw_module(img, mplace(0.36, 1110, 560), lt, t_drv)
        in1 = MP(mp, "in1")
        w1 = [p7, (p7[0], 300), (860, 300), (860, 800), (in1[0], 800), in1]
        out = MP(mp, "out3")
        w2 = [out, (1350, out[1]), (1350, 300), (tab1[0], 300), tab1]
        T.wire_pulse(img, w1, lt, (lt % 1.6) / 1.6, CYAN, k, w=4)
        wire(img, w2, (200, 40, 40), k, w=7)
        dots(img, w2, lt, k, AMBER, n=4, period=0.9, r=11)
        CT.blur_in(img, (S.W / 2, 905), "ស្វែងយល់ពី L298N Motor Driver", font(70), WHITE, lt, t_drv + 0.3)
        CT.blur_in(img, (S.W / 2, 990), "Understanding the L298N Motor Driver", font(40, "Medium"), CYAN, lt, t_drv + 0.5)
        T.note((560, 860, 1360, 1015), "title", k)


# ================================================================ 02 the L298N IC (user close-up)
CLOSE_BOX = (170, 80, 1750, 970)
CLOSE_ZOOM, CLOSE_FOCUS = (1.0, 1.1), (0.48, 0.45)


def scene_chip(img, lt, dur):
    card(img, R_CLOSE, CLOSE_BOX, lt, dur, pop=False, zoom=CLOSE_ZOOM, focus=CLOSE_FOCUS)

    def pt(xy):
        return card_pt(R_CLOSE, CLOSE_BOX, xy, lt, dur, CLOSE_ZOOM, CLOSE_FOCUS)
    t0 = cue("chip", "បន្ទះឈីប", dur)
    callout(img, pt((800, 388)), (1450, 300), "បន្ទះឈីប", "L298N IC", lt, t0, size=34)
    callout(img, pt((760, 110)), (430, 230), "ឧបករណ៍បញ្ចេញកម្តៅ", "Heatsink", lt, cue("chip", "ចរន្តអគ្គិសនីខ្ពស់", dur), size=32)
    callout(img, pt((770, 725)), (1420, 880), "ច្រកតភ្ជាប់", "Screw terminals", lt, cue("chip", "សញ្ញាបញ្ជា", dur), size=32)


# ================================================================ 03 dual H-bridge (user illustration)
DUAL_BOX = (170, 80, 1750, 970)


def scene_dual(img, lt, dur):
    card(img, R_DUAL, DUAL_BOX, lt, dur, zoom=(1.0, 1.04))

    def pt(xy):
        return card_pt(R_DUAL, DUAL_BOX, xy, lt, dur, (1.0, 1.04))
    t_hb = cue("dual", "អេច ប្រ៊ីជ", dur)
    t_m = cue("dual", "ម៉ូទ័រ ឌីស៊ី ចំនួនពីរ", dur)
    t_sd = cue("dual", "ទាំងល្បឿន", dur)
    for xy in ((418, 200), (1254, 200)):
        T.pin_ring(img, pt(xy), lt, t_hb, col=GREEN, r=40)
    for xy in ((230, 470), (1442, 470)):
        T.pin_ring(img, pt(xy), lt, t_m, col=AMBER, r=46)
    chip_at(img, "អេច ប្រ៊ីជ ពីរ", "Dual H-Bridge", (960, 160), lt, t_hb, size=40)
    chip_at(img, "ម៉ូទ័រ ឌីស៊ី ពីរ", "Two DC Motors", (560, 900), lt, t_m, size=36)
    chip_at(img, "ល្បឿន + ទិសដៅ", "Speed + direction, each motor", (1360, 900), lt, t_sd, size=36)


# ================================================================ 04-06 pins (module + pin table)
PIN_PL = (0.78, 560, 600)
PIN_ROWS = [("12V · VS", "ថាមពលម៉ូទ័រ", "Motor power supply", ("vs",), "pins_power", "ម៉ូទ័រ ផៅវ័រ"),
            ("GND", "ចំណុចយោងរួម", "Common ground", ("gnd",), "pins_power", "ជីអិនឌី"),
            ("5V", "សៀគ្វីបញ្ជា", "5V logic (in or out: jumper)", ("5v",), "pins_power", "ប្រាំ វ៉ុល"),
            ("IN1 · IN2", "ទិសដៅម៉ូទ័រទីមួយ", "Motor A direction", ("in1", "in2"), "pins_in", "អ៊ិន មួយ"),
            ("IN3 · IN4", "ទិសដៅម៉ូទ័រទីពីរ", "Motor B direction", ("in3", "in4"), "pins_in", "អ៊ិន បី"),
            ("ENA · ENB", "បើក បិទ · ល្បឿន", "Enable + PWM speed", ("ena", "enb"), "pins_en", "អ៊ីអិនអេ"),
            ("OUT1–OUT4", "ច្រកម៉ូទ័រ", "A: OUT1·2   B: OUT3·4", ("out1", "out2", "out3", "out4"), "pins_en", "អៅ មួយ")]
PIN_ORDER = ["pins_power", "pins_in", "pins_en"]
ROW_X0, ROW_X1, ROW_Y0, ROW_H = 1020, 1860, 200, 112


def pins_scene(img, lt, dur, scene):
    pl = draw_module(img, mplace(*PIN_PL))
    now = PIN_ORDER.index(scene)
    times = []
    for row in PIN_ROWS:
        idx = PIN_ORDER.index(row[4])
        times.append(-9.0 if idx < now else (cue(scene, row[5], dur) if idx == now else None))
    active = max((i for i, t in enumerate(times) if t is not None and lt >= t), default=None)
    for i, (pin, kh, en, anchors, _, _) in enumerate(PIN_ROWS):
        t0 = times[i]
        if t0 is None:
            continue
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        y0 = ROW_Y0 + i * ROW_H
        box = (ROW_X0, y0, ROW_X1, y0 + ROW_H - 14)
        on = i == active
        panel(img, box, k, AMBER if on else (60, 80, 84), (12, 24, 28, 235), 14)
        cy = (box[1] + box[3]) / 2
        label(img, (ROW_X0 + 26, cy), pin, 30, AMBER if on else CYAN, k, anchor="lm")
        draw_text(img, (ROW_X0 + 300, cy - 15), kh, font(32), WHITE, k, anchor="lm")
        draw_text(img, (ROW_X0 + 300, cy + 24), en, font(20, "Medium"), MUTED, k, anchor="lm")
        T.note((ROW_X0 + 300, cy - 38, ROW_X1 - 10, cy + 38), "row:" + kh, k)
        col = AMBER if on else CYAN
        for nm in anchors:
            T.pin_ring(img, MP(pl, nm), lt, t0, col=col, a=1.0 if on else 0.45, r=22)
        if on:
            kl = ease_out(seg(lt, t0 + 0.1, t0 + 0.6))
            a0 = MP(pl, anchors[0])
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).line((a0, (a0[0] + (ROW_X0 - a0[0]) * kl, a0[1] + (cy - a0[1]) * kl)),
                                     fill=AMBER + (200,), width=3)
            paste_alpha(img, lay, (0, 0), 1)
    heading(img, "ព្រិនសំខាន់ៗ", "L298N pins", lt)


def scene_pins_power(img, lt, dur):
    pins_scene(img, lt, dur, "pins_power")


def scene_pins_in(img, lt, dur):
    pins_scene(img, lt, dur, "pins_in")


def scene_pins_en(img, lt, dur):
    pins_scene(img, lt, dur, "pins_en")


# ================================================================ 07-09 H-bridge
XL, XR, YT, YB, YM, MX, MR = 620, 1300, 250, 870, 560, 960, 105
SW = {"Q1": (XL, 405), "Q2": (XR, 405), "Q3": (XL, 715), "Q4": (XR, 715)}
FWD = [(MX, YT), (XL, YT), (XL, YM), (MX - MR, YM), (MX + MR, YM), (XR, YM), (XR, YB), (MX, YB)]
REV = [(MX, YT), (XR, YT), (XR, YM), (MX + MR, YM), (MX - MR, YM), (XL, YM), (XL, YB), (MX, YB)]


def hbridge(img, lt, closed, appear=-9.0, motor_a=1.0, h_glow=0.0, path=None, path_a=0.0, angle=0.0, direction=0):
    """closed: dict switch -> 0..1 (1 = on). path: FWD / REV current path, drawn with dots at path_a."""
    k = ease_out(seg(lt, appear, appear + 0.5))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    wc = (150, 170, 178, 255)
    for seg_ in (((XL, YT), (XR, YT)), ((XL, YB), (XR, YB)), ((XL, YT), (XL, 355)), ((XL, 455), (XL, 665)),
                 ((XL, 765), (XL, YB)), ((XR, YT), (XR, 355)), ((XR, 455), (XR, 665)), ((XR, 765), (XR, YB)),
                 ((XL, YM), (MX - MR, YM)), ((MX + MR, YM), (XR, YM))):
        d.line(seg_, fill=wc, width=6)
    paste_alpha(img, lay, (0, 0), 1)
    label(img, (MX, YT - 42), "+VS", 34, AMBER)
    label(img, (MX, YB + 42), "GND", 34, MUTED)
    if h_glow > 0:
        T._glow_line(img, [(XL, YT + 20), (XL, YB - 20)], AMBER, 10, h_glow)
        T._glow_line(img, [(XR, YT + 20), (XR, YB - 20)], AMBER, 10, h_glow)
        T._glow_line(img, [(XL, YM), (XR, YM)], AMBER, 10, h_glow)
    if path is not None and path_a > 0:
        T._glow_line(img, path, AMBER, 7, path_a)
        dots(img, path, lt, path_a, AMBER, n=5, period=1.6, r=10)
    for i, (nm, (x, y)) in enumerate(SW.items()):
        ks = ease_out(seg(lt, appear + i * 0.25, appear + i * 0.25 + 0.4))
        if ks <= 0:
            continue
        c = clamp01(closed.get(nm, 0.0))
        col = GREEN if c > 0.5 else (120, 140, 150)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x - 62, y - 82, x + 62, y + 82), 16, fill=(10, 18, 22, 240), outline=tuple(col) + (255,), width=3)
        d.ellipse((x - 9, y - 59, x + 9, y - 41), fill=WHITE + (255,))
        d.ellipse((x - 9, y + 41, x + 9, y + 59), fill=WHITE + (255,))
        ang = math.radians(32 * (1 - c))
        d.line(((x, y + 50), (x - 100 * math.sin(ang) * (1 if x < MX else -1), y + 50 - 100 * math.cos(ang))),
               fill=tuple(col) + (255,), width=8)
        if c > 0.5:
            T.bloom(img, lay, 10, 0.7 * ks)
        paste_alpha(img, lay, (0, 0), ks)
        label(img, (x - 108 if x < MX else x + 108, y), nm, 30, col, ks)
    if motor_a > 0:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).ellipse((MX - MR, YM - MR, MX + MR, YM + MR), fill=(14, 22, 26, 255), outline=(200, 205, 210, 255),
                                    width=5)
        paste_alpha(img, lay, (0, 0), motor_a)
        fan(img, (MX, YM), MR - 14, angle, motor_a, col=CYAN)
        spin_arrow(img, (MX, YM), MR + 32, direction, motor_a)


def hb_speed(t, t_on, t_off=1e9, sign=1):
    return sign * 0.9 * clamp01((t - t_on) / 0.6) * (1 - clamp01((t - t_off) / 0.8))


def scene_hb_intro(img, lt, dur):
    t_sw = cue("hb_intro", "កុងតាក់អេឡិចត្រូនិក", dur)
    t_h = cue("hb_intro", "អក្សរ អេច", dur)
    hgl = ease_out(seg(lt, t_h, t_h + 0.5))
    hbridge(img, lt, {}, appear=t_sw, h_glow=hgl * (0.6 + 0.4 * math.sin(lt * 3) ** 2))
    chip_at(img, "កុងតាក់ ៤", "4 electronic switches", (300, 560), lt, t_sw + 0.3, size=34)
    chip_at(img, "អេច ប្រ៊ីជ", "H-Bridge", (1640, 560), lt, t_h, size=44)
    heading(img, "អេច ប្រ៊ីជ", "How an H-Bridge works", lt)


def scene_hb_fwd(img, lt, dur):
    t_on = cue("hb_fwd", "ត្រូវបានបើក", dur)
    t_i = cue("hb_fwd", "ចរន្តអគ្គិសនី", dur)
    t_d = cue("hb_fwd", "ទិសដៅមួយ", dur)
    c = ease_out(seg(lt, t_on, t_on + 0.4))
    pa = ease_out(seg(lt, t_i, t_i + 0.5))
    ang = spin(lt, lambda t: hb_speed(t, t_i))
    hbridge(img, lt, {"Q1": c, "Q4": c}, path=FWD, path_a=pa, angle=ang, direction=1 if lt > t_i else 0)
    chip_at(img, "Q1 + Q4 បើក", "Diagonal pair ON", (300, 560), lt, t_on, size=34)
    chip_at(img, "ទិសដៅមួយ", "Forward (direction A)", (1640, 470), lt, t_d, size=36)
    chip_at(img, "ទិសដៅចរន្ត", "Current direction →", (1640, 650), lt, t_i, size=30)
    heading(img, "អេច ប្រ៊ីជ", "Forward", lt)


def scene_hb_rev(img, lt, dur):
    t_off = cue("hb_rev", "បិទកុងតាក់", dur)
    t_on = cue("hb_rev", "បើកកុងតាក់មួយគូទៀត", dur)
    t_i = cue("hb_rev", "ចរន្តអគ្គិសនី", dur)
    t_no = cue("hb_rev", "ដោយមិនចាំបាច់", dur)
    c1 = 1 - ease_out(seg(lt, t_off, t_off + 0.4))
    c2 = ease_out(seg(lt, t_on, t_on + 0.4))
    if lt < t_on:
        path, pa = FWD, c1
    else:
        path, pa = REV, ease_out(seg(lt, t_i, t_i + 0.5))
    ang = spin(lt, lambda t: hb_speed(t, -1, t_off) + hb_speed(t, t_i, sign=-1))
    direction = 1 if lt < t_off + 0.4 else (-1 if lt > t_i else 0)
    hbridge(img, lt, {"Q1": c1, "Q4": c1, "Q2": c2, "Q3": c2}, path=path, path_a=pa, angle=ang, direction=direction)
    if lt < t_on:
        chip_at(img, "Q1 + Q4 បិទ", "First pair OFF", (300, 560), lt, t_off, size=34)
    else:
        chip_at(img, "Q2 + Q3 បើក", "Other pair ON", (300, 560), lt, t_on, size=34)
    chip_at(img, "ទិសដៅផ្ទុយ", "Reverse (direction B)", (1640, 470), lt, t_i, size=36)
    chip_at(img, "មិនចាំបាច់ប្តូរខ្សែ", "No rewiring by hand", (1640, 650), lt, t_no, size=30)
    chip_at(img, "កុំបើក Q1 + Q3 (ឬ Q2 + Q4) ជាមួយគ្នា", "Never both switches on one side: short circuit!", (960, 1000),
            lt, t_no + 0.4, size=28)
    heading(img, "អេច ប្រ៊ីជ", "Reverse", lt)


# ================================================================ 10-11 direction control (IN1 / IN2 truth table)
TRUTH = [(1, 1, 0, "ទិសដៅមួយ", "Direction A (forward)"), (1, 0, 1, "ទិសដៅផ្ទុយ", "Direction B (reverse)"),
         (1, 0, 0, "ហ្វ្រាំង", "Brake"), (1, 1, 1, "ហ្វ្រាំង", "Brake"), (0, "X", "X", "បិទ · វិលបន្តរហូតឈប់", "Off · motor coasts")]
TT_X0, TT_X1, TT_Y0, TT_RH = 980, 1860, 230, 112
TT_COLS = (1060, 1170, 1280)


def truth_table(img, active, a=1.0):
    panel(img, (TT_X0, TT_Y0, TT_X1, TT_Y0 + 80 + TT_RH * len(TRUTH)), a)
    for x, h in zip(TT_COLS, ("ENA", "IN1", "IN2")):
        label(img, (x, TT_Y0 + 42), h, 28, MUTED, a)
    label(img, (1580, TT_Y0 + 42), "Motor", 28, MUTED, a, f=font(26, "Medium"))
    for i, (e, i1, i2, kh, en) in enumerate(TRUTH):
        y = TT_Y0 + 80 + i * TT_RH
        on = i in active
        if on:
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((TT_X0 + 10, y + 4, TT_X1 - 10, y + TT_RH - 8), 12, fill=AMBER + (70,),
                                                  outline=AMBER + (255,), width=3)
            paste_alpha(img, lay, (0, 0), a)
        cy = y + TT_RH / 2 - 2
        for x, v in zip(TT_COLS, (e, i1, i2)):
            label(img, (x, cy), str(v), 34, AMBER if on else WHITE, a, name=f"tt{i}{x}")
        draw_text(img, (1400, cy - 15), kh, font(30), WHITE, a, anchor="lm")
        draw_text(img, (1400, cy + 22), en, font(20, "Medium"), MUTED, a, anchor="lm")
        T.note((1400, cy - 36, TT_X1 - 14, cy + 36), "tt:" + kh + str(i), a)


def direction_scene(img, lt, in1, in2, ena, active, ang, direction, state):
    pill(img, (260, 330), "អ៊ិន ១ · " + ("ហាយ" if in1 else "ឡូ"), "IN1 = " + ("HIGH" if in1 else "LOW"), in1)
    pill(img, (260, 500), "អ៊ិន ២ · " + ("ហាយ" if in2 else "ឡូ"), "IN2 = " + ("HIGH" if in2 else "LOW"), in2)
    pill(img, (260, 670), "អ៊ីអិនអេ · បើក", "ENA = 1 (on)", ena)
    for y in (330, 500):
        T.arrow(img, (420, y), (520, 470 + (y - 415) * 0.3), 1, MUTED, 3, 12)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((560, 320, 860, 620), fill=(14, 22, 26, 255), outline=(200, 205, 210, 255), width=5)
    paste_alpha(img, lay, (0, 0), 1)
    fan(img, (710, 470), 136, ang, 1, col=CYAN)
    spin_arrow(img, (710, 470), 182, direction)
    if state:
        chip_at(img, state[0], state[1], (710, 760), lt, -9, size=34)
    truth_table(img, active)
    heading(img, "បញ្ជាទិសដៅ", "Direction control", lt)


def scene_dir_fwd(img, lt, dur):
    t_in = cue("dir_fwd", "ព្រិន អ៊ិន មួយ", dur)
    t_hi = cue("dir_fwd", "ទទួលសញ្ញា ហាយ", dur)
    t_run = cue("dir_fwd", "ម៉ូទ័រនឹងវិល", dur)
    on = lt > t_hi
    ang = spin(lt, lambda t: hb_speed(t, t_run))
    direction_scene(img, lt, on, False, lt > t_in, [0] if on else [], ang, 1 if lt > t_run else 0,
                    TRUTH[0][3:] if lt > t_run else None)


def scene_dir_rev(img, lt, dur):
    t_sw = cue("dir_rev", "អ៊ិន មួយ ទៅ ឡូ", dur)
    t_rev = cue("dir_rev", "ម៉ូទ័រនឹងវិល", dur)
    t_same = cue("dir_rev", "សញ្ញាទាំងពីរ", dur)
    t_br = cue("dir_rev", "ហ្វ្រាំង", dur)
    if lt < t_sw:
        in1, in2, active, state = True, False, [0], TRUTH[0][3:]
    elif lt < t_same:
        in1, in2, active, state = False, True, [1], (TRUTH[1][3:] if lt > t_rev else None)
    else:
        both = ((lt - t_same) % 2.4) > 1.2
        in1 = in2 = both
        active, state = [3 if both else 2], (TRUTH[2][3:] if lt > t_br else None)
    ang = spin(lt, lambda t: (hb_speed(t, -1, t_sw - 0.4) + hb_speed(t, t_rev, t_same, sign=-1)))
    direction = 1 if lt < t_sw - 0.2 else (-1 if t_rev < lt < t_same + 0.6 else 0)
    direction_scene(img, lt, in1, in2, True, active, ang, direction, state)


# ================================================================ 12 PWM
def pwm_wave(img, box, lt, duty, a=1.0, col=AMBER, cycles=4, scroll=0.6, labels=False):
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


def scene_pwm(img, lt, dur):
    box = (140, 230, 1240, 640)
    panel(img, box)
    hi, lo = pwm_wave(img, box, lt, 0.5)
    label(img, (1300, hi), "ON", 30, GREEN, anchor="lm")
    label(img, (1300, lo), "OFF", 30, MUTED, anchor="lm")
    ang = spin(lt, lambda t: 0.5)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((1460, 290, 1740, 570), fill=(14, 22, 26, 255), outline=(200, 205, 210, 255), width=5)
    paste_alpha(img, lay, (0, 0), 1)
    fan(img, (1600, 430), 126, ang, 1)
    t_sp = cue("pwm", "ល្បឿនម៉ូទ័រ", dur)
    t_p = cue("pwm", "ភីដាប់បលយូអឹម", dur)
    t_f = cue("pwm", "ផាល់", dur)
    t_fast = cue("pwm", "យ៉ាងលឿន", dur)
    chip_at(img, "បញ្ជាល្បឿន", "Speed control", (1600, 680), lt, t_sp, size=34)
    chip_at(img, "ភីដាប់បលយូអឹម", "PWM", (480, 770), lt, t_p, size=40)
    chip_at(img, "ផាល់ វីដ ម៉ូឌុយឡេសិន", "Pulse Width Modulation", (1000, 770), lt, t_f, size=34)
    chip_at(img, "បើក · បិទ យ៉ាងលឿន", "Power switched ON / OFF very fast", (740, 930), lt, t_fast, size=34)
    chip_at(img, "ព្រិន ~៥ → អ៊ីអិនអេ", "Arduino ~D5 → ENA", (1600, 880), lt, t_p + 0.6, size=30)
    heading(img, "ភីដាប់បលយូអឹម", "Speed control with PWM", lt)


# ================================================================ 13 duty cycle
DUTY = [(25, 64, 0.15), (50, 128, 0.45), (75, 191, 0.72), (100, 255, 1.0)]
DUTY_Y = [330, 490, 650, 810]


def scene_duty(img, lt, dur):
    t_dc = cue("duty", "ឌូធី សាយខល។", dur)
    t_avg = cue("duty", "តង់ស្យុងមធ្យម", dur)
    t_sp = cue("duty", "ល្បឿនរបស់វា", dur)
    chip_at(img, "ភាគរយពេល ហាយ", "Duty cycle = HIGH time ÷ period", (1380, 150), lt, cue("duty", "ភាគរយ", dur), size=32)
    for i, ((pc, val, sp), y) in enumerate(zip(DUTY, DUTY_Y)):
        k = ease_out(seg(lt, t_dc + i * 0.3, t_dc + i * 0.3 + 0.5))
        if k <= 0:
            continue
        box = (290, y - 62, 1160, y + 62)
        panel(img, box, k)
        hi, lo = pwm_wave(img, box, lt, pc / 100, k, cycles=5, scroll=0.4)
        label(img, (200, y), f"{pc}%", 40, AMBER, k)
        label(img, (1200, y), f"analogWrite {val}", 26, WHITE, k, anchor="lm")
        ka = ease_out(seg(lt, t_avg + i * 0.2, t_avg + i * 0.2 + 0.5)) * k
        if ka > 0:
            ya = lo - (lo - hi) * pc / 100
            lay = T.light_layer(img)
            d = ImageDraw.Draw(lay)
            for xx in range(310, 1140, 28):
                d.line(((xx, ya), (xx + 14, ya)), fill=CYAN + (255,), width=4)
            paste_alpha(img, lay, (0, 0), ka)
        kf = ease_out(seg(lt, t_sp + i * 0.2, t_sp + i * 0.2 + 0.5)) * k
        fan(img, (1720, y), 58, spin(lt, lambda t, s=sp: s * clamp01((t - t_sp) / 0.8)), max(k * 0.5, kf))
    ka = ease_out(seg(lt, t_avg, t_avg + 0.5))
    if ka > 0:
        label(img, (1160, 920), "- - -  average voltage", 26, CYAN, ka, anchor="rm", f=font(26, "Medium"))
    k = ease_out(seg(lt, t_sp, t_sp + 0.5))
    if k > 0:
        caption(img, (1500, 940), "ល្បឿនមិនសមាមាត្រត្រង់", "Speed is not exactly proportional to duty cycle", k, size=30)
    heading(img, "ឌូធី សាយខល", "Duty Cycle", lt)


# ================================================================ 14 voltage drop
def scene_drop(img, lt, dur):
    t6 = cue("drop", "ម៉ូទ័រ ប្រាំមួយ វ៉ុល", dur)
    t_drop = cue("drop", "ការធ្លាក់ចុះតង់ស្យុង", dur)
    t_low = cue("drop", "ទាបជាងប្រភព", dur)
    t_mot = cue("drop", "ម៉ូទ័រអាចទទួល", dur)
    battery(img, (160, 330, 390, 600), "6 V")
    pl = draw_module(img, mplace(0.55, 880, 450))
    vs, gnd = MP(pl, "vs"), MP(pl, "gnd")
    wp = [(300, 330), (300, 260), (520, 260), (520, 800), (vs[0], 800), (vs[0], vs[1] + 24)]
    wire(img, wp, (210, 40, 40))
    wire(img, [(250, 330), (250, 230), (490, 230), (490, 830), (gnd[0], 830), (gnd[0], gnd[1] + 24)], (40, 40, 46))
    tab1, tab2 = motor_part(img, 1590, 420, 480)
    o3, o4 = MP(pl, "out3"), MP(pl, "out4")
    wire(img, [o3, (1270, o3[1]), (1270, 150), (tab1[0], 150), tab1], (210, 40, 40))
    wire(img, [o4, (1310, o4[1]), (1310, 650), (1800, 650), (1800, tab2[1]), tab2], (40, 40, 46))
    dots(img, wp, lt, 0.8, AMBER, n=3, period=1.6, r=8)
    k6 = ease_out(seg(lt, t6, t6 + 0.5))
    meter(img, (150, 690, 400, 870), "6.0 V", k6)
    caption(img, (275, 915), "ប្រភពផ្គត់ផ្គង់", "Supply", k6, size=30)
    km = ease_out(seg(lt, t_mot, t_mot + 0.5))
    meter(img, (1465, 700, 1715, 880), "≈4.2 V", km)
    caption(img, (1590, 925), "ម៉ូទ័រ", "Motor", km, size=30)
    if km > 0:
        label(img, (1590, 1020), "example at ~1 A (L298N typ. drop ≈ 1.8 V)", 20, MUTED, km, f=font(20, "Medium"))
    if lt > t_drop:
        T.pin_ring(img, MP(pl, "ic"), lt, t_drop, col=RED, r=44)
    chip_at(img, "តង់ស្យុងធ្លាក់ចុះ", "Voltage Drop (output transistors)", (880, 105), lt, t_drop, size=34)
    chip_at(img, "ម៉ូទ័រ < ប្រភព", "Motor voltage < supply voltage", (880, 960), lt, t_low, size=34)
    heading(img, "ការប្រុងប្រយ័ត្ន", "6V motor + L298N", lt)


# ================================================================ 15 heat (user photo)
def scene_heat(img, lt, dur):
    card(img, R_HEAT, (170, 80, 1750, 970), lt, dur, zoom=(1.0, 1.08), focus=(0.5, 0.35))
    chip_at(img, "បាត់បង់ថាមពល → កម្តៅ", "Power Loss → Heat", (470, 905), lt, cue("heat", "កម្តៅ", dur), size=34)
    chip_at(img, "ឧបករណ៍បញ្ចេញកម្តៅ", "Heat dissipation (heatsink)", (960, 905), lt, cue("heat", "កម្តៅ", dur) + 0.6, size=34)
    chip_at(img, "ម៉ូទ័រ < ៦ វ៉ុល", "Motor gets less than 6 V", (1450, 905), lt, cue("heat", "ម៉ូទ័រមិនប្រាកដ", dur), size=34)


# ================================================================ 16 wiring (exactly arduino_example.wiring)
WIRE_ROWS = [("D5 → ENA", "ព្រិន ប្រាំ របស់"), ("D7 → IN1", "ព្រិន ប្រាំពីរ"), ("D8 → IN2", "ព្រិន ប្រាំបី"),
             ("Motor → OUT1 · OUT2", "ម៉ូទ័រភ្ជាប់"), ("Supply + → 12V (VS)", "ប្រភពថាមពលខាងក្រៅ"),
             ("Supply − → GND", "ច្រកថាមពលម៉ូទ័រ"), ("Arduino GND → GND", "ជីអិនឌី របស់ អាឌុយណូ")]
UNO_GND_TOP = (610, 48)        # GND pin next to pin 13 on the top header (uno.png source px)


def wiring_geo():
    upl = place(0.4, 470, 828)
    mpl = mplace(0.5, 1250, 300)
    return upl, mpl


def scene_wiring(img, lt, dur):
    upl, mpl = wiring_geo()
    draw_uno(img, upl)
    draw_module(img, mpl, ena_jumper=0.0)
    ts = [cue("wiring", ph, dur) for _, ph in WIRE_ROWS]
    tab1, tab2 = motor_part(img, 820, 300, 240, lt, ts[3])
    battery(img, (380, 110, 560, 300), "6 V", ease_out(seg(lt, ts[4], ts[4] + 0.5)))
    hx = lambda nm: MP(mpl, nm)  # noqa: E731
    d5, d7, d8, ug = dpin(upl, 5), dpin(upl, 7), dpin(upl, 8), T.to_canvas(upl, UNO_GND_TOP)
    ena, in1, in2, vs, gnd = hx("ena"), hx("in1"), hx("in2"), hx("vs"), hx("gnd")
    hy = MP(mpl, "in1")[1]
    routes = [
        ([d5, (d5[0], 560), (ena[0], 560), (ena[0], hy)], AMBER),
        ([d7, (d7[0], 585), (in1[0], 585), (in1[0], hy)], CYAN),
        ([d8, (d8[0], 610), (in2[0], 610), (in2[0], hy)], GREEN),
        (None, None),
        ([(500, 300), (500, 535), (vs[0], 535), (vs[0], vs[1] + 18)], (220, 50, 50)),
        ([(440, 300), (440, 548), (gnd[0] - 10, 548), (gnd[0] - 10, gnd[1] + 18)], (60, 60, 70)),
        ([ug, (ug[0], 635), (gnd[0] + 10, 635), (gnd[0] + 10, gnd[1] + 18)], (60, 60, 70)),
    ]
    o1, o2 = MP(mpl, "out1"), MP(mpl, "out2")
    for i, (pts, col) in enumerate(routes):
        k = ease_out(seg(lt, ts[i], ts[i] + 0.6))
        if k <= 0:
            continue
        if pts is None:
            wire(img, [o1, (960, o1[1]), (960, tab1[1]), tab1], (210, 40, 40), k)
            wire(img, [o2, (990, o2[1]), (990, tab2[1] + 30), (tab2[0], tab2[1] + 30), tab2], (40, 40, 46), k)
            continue
        wire(img, pts, col, k, w=5)
        if i < 3:
            dots(img, pts, lt + i * 0.3, k, col, n=2, period=1.6, r=8)
            T.pin_ring(img, pts[0], lt, ts[i], col=col, r=12)
    if lt > ts[6]:
        T.pin_ring(img, gnd, lt, ts[6], col=GREEN, r=24)
    # wiring table
    x0, y0, rh = 1440, 600, 62
    kp = ease_out(seg(lt, ts[0] - 0.4, ts[0]))
    panel(img, (x0, y0 - 10, 1880, y0 + rh * len(WIRE_ROWS) + 4), kp)
    for i, (txt, _) in enumerate(WIRE_ROWS):
        k = ease_out(seg(lt, ts[i], ts[i] + 0.4))
        label(img, (x0 + 22, y0 + 26 + i * rh), txt, 25, AMBER if i == 6 else WHITE, k, anchor="lm")
    heading(img, "ការតភ្ជាប់", "Wiring: one DC motor", lt)


# ================================================================ 17 setup notes
NOTES = [("ដកជាំពឺរ ENA ចេញ", "Remove the ENA jumper before connecting PWM", "ដកជាំពឺរ", "ena"),
         ("កំណត់ជាំពឺរ 5V តាមឯកសារ", "Set the 5V regulator jumper per the module docs", "កំណត់ជាំពឺរ", "j5v"),
         ("ប្រើ 5V ខាងក្រៅ បើចាំបាច់", "6 V may be too low for the onboard 5V regulator", "តាមឯកសារ", "5v"),
         ("GND រួម", "Arduino and L298N share a common ground", "ម៉ូឌុល", "gnd"),
         ("ពិនិត្យតង់ស្យុង និងចរន្ត", "Check motor voltage and current limits", "ពិនិត្យតង់ស្យុង", "vs")]


def scene_setup_notes(img, lt, dur):
    t_rm = cue("setup_notes", "ដកជាំពឺរ", dur)
    lift = ease_io(seg(lt, t_rm + 0.4, t_rm + 1.4))
    pl = draw_module(img, mplace(0.72, 520, 590), ena_lift=lift)
    x0, y0, rh = 960, 220, 150
    for i, (kh, en, ph, anc) in enumerate(NOTES):
        t0 = cue("setup_notes", ph, dur) + (0.9 if i == 3 else 0.0)
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        y = y0 + i * rh
        panel(img, (x0, y, 1860, y + rh - 18), k, GREEN, (12, 24, 28, 235), 14)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.ellipse((x0 + 24, y + 38, x0 + 80, y + 94), outline=GREEN + (255,), width=4)
        kt = ease_out(seg(lt, t0 + 0.3, t0 + 0.7))
        if kt > 0:
            d.line(((x0 + 36, y + 66), (x0 + 49, y + 80), (x0 + 49 + 20 * kt, y + 80 - 28 * kt)), fill=GREEN + (255,), width=6)
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x0 + 110, y + 48), kh, font(32), WHITE, k, anchor="lm")
        draw_text(img, (x0 + 110, y + 92), en, font(22, "Medium"), MUTED, k, anchor="lm")
        T.note((x0 + 110, y + 20, 1850, y + 112), "note:" + kh, k)
        T.pin_ring(img, MP(pl, anc), lt, t0, col=GREEN, a=1.0 - 0.6 * clamp01((lt - t0 - 2.5) / 0.5), r=26)
    heading(img, "មុនបើកភ្លើង", "Setup notes", lt)


# ================================================================ 18 code
CODE_ACTIVE = {"setup": (5, 6, 7, 8), "fwd": (12, 13, 14, 15), "stop1": (17, 18), "rev": (20, 21, 22, 23),
               "stop2": (25, 26), "speed": (14, 22)}


def scene_code(img, lt, dur):
    t = {k: cue("code", ph, dur) for k, ph in (("setup", "សេតអាប់"), ("fwd", "លូប"), ("stop1", "ឈប់ ពីរ"),
                                                ("rev", "ទិសដៅផ្ទុយ"), ("stop2", "ឈប់ម្តងទៀត"), ("speed", "មួយរយប៉ែតសិប"))}
    total = sum(len(x) for x in CODE)
    chars = total * clamp01(lt / max(t["fwd"] - 0.3, 1.5))
    phase = None
    for k in ("setup", "fwd", "stop1", "rev", "stop2", "speed"):
        if lt >= t[k]:
            phase = k
    active = CODE_ACTIVE[phase] if phase and chars >= total else ()
    code_panel(img, (90, 46, 830, 46 + panel_h(len(CODE), 22)), CODE, 1, chars=chars, active=active)
    in1 = phase in ("fwd", "stop1", "speed")
    in2 = phase in ("rev", "stop2")
    ena = 180 if phase in ("fwd", "rev", "speed") else 0
    pill(img, (1110, 200), "អ៊ិន ១ · " + ("ហាយ" if in1 else "ឡូ"), "IN1 = " + ("HIGH" if in1 else "LOW"), in1)
    pill(img, (1480, 200), "អ៊ិន ២ · " + ("ហាយ" if in2 else "ឡូ"), "IN2 = " + ("HIGH" if in2 else "LOW"), in2)
    bx = (980, 330, 1800, 420)
    panel(img, bx)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((bx[0] + 14, bx[1] + 14, bx[0] + 14 + (bx[2] - bx[0] - 28) * ena / 255, bx[3] - 14),
                                          10, fill=AMBER + (255,))
    paste_alpha(img, lay, (0, 0), 1 if ena else 0)
    label(img, (1390, 470), f"ENA (D5) = analogWrite {ena}", 26, AMBER)

    def speed(tt):
        if tt < t["fwd"]:
            return 0.0
        if tt < t["stop1"]:
            return 0.7 * clamp01((tt - t["fwd"]) / 0.6)
        if tt < t["rev"]:
            return 0.7 * (1 - clamp01((tt - t["stop1"]) / 0.9))
        if tt < t["stop2"]:
            return -0.7 * clamp01((tt - t["rev"]) / 0.6)
        if tt < t["speed"]:
            return -0.7 * (1 - clamp01((tt - t["stop2"]) / 0.9))
        return 0.7 * clamp01((tt - t["speed"]) / 0.6)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((1250, 560, 1530, 840), fill=(14, 22, 26, 255), outline=(200, 205, 210, 255), width=5)
    paste_alpha(img, lay, (0, 0), 1)
    fan(img, (1390, 700), 126, spin(lt, speed), 1)
    sp = speed(lt)
    spin_arrow(img, (1390, 700), 172, (1 if sp > 0.05 else (-1 if sp < -0.05 else 0)))
    state = {"fwd": ("ទិសដៅមួយ · ៣ វិនាទី", "Direction A · 3 s"), "stop1": ("ឈប់ · ២ វិនាទី", "Stop · 2 s"),
             "rev": ("ទិសដៅផ្ទុយ · ៣ វិនាទី", "Direction B · 3 s"), "stop2": ("ឈប់ · ២ វិនាទី", "Stop · 2 s"),
             "speed": ("ល្បឿន ១៨០ / ២៥៥", "Speed 180 of 255 (≈ 70%)"), "setup": ("ព្រិនជាទិន្នផល", "pinMode → OUTPUT")}
    if phase:
        chip_at(img, *state[phase], (1390, 960), lt, -9, size=34)


# ================================================================ 19 safety note + end card
END_HOLD = 4.5


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def stop_graph(img, box, lt, a=1.0):
    """Speed vs time: direction A -> coast to 0 -> wait -> direction B."""
    if a <= 0:
        return
    panel(img, box, a, (70, 90, 90), (6, 14, 12, 235))
    x0, y0, x1, y1 = box
    mid = (y0 + y1) / 2
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(((x0 + 20, mid), (x1 - 20, mid)), fill=MUTED + (200,), width=2)
    paste_alpha(img, lay, (0, 0), a)
    amp = (y1 - y0) * 0.32
    pts = []
    n = 120
    prog = clamp01(lt / 3.0)
    for i in range(int(n * prog) + 1):
        u = i / n
        if u < 0.2:
            v = 1
        elif u < 0.5:
            v = math.exp(-(u - 0.2) * 14)
        elif u < 0.62:
            v = 0
        else:
            v = -clamp01((u - 0.62) / 0.12)
        pts.append((x0 + 20 + (x1 - x0 - 40) * u, mid - amp * v))
    if len(pts) > 1:
        T._glow_line(img, pts, AMBER, 5, a)
    label(img, (x0 + 24, y0 + 26), "speed", 20, MUTED, a, anchor="lm", f=font(20, "Medium"))
    label(img, (x1 - 24, y1 - 26), "time", 20, MUTED, a, anchor="rm", f=font(20, "Medium"))


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    t_card = speak + 0.2
    ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
    if ka > 0:
        card(img, R_KIT, (170, 80, 1750, 970), lt, speak, a=ka, pop=False, zoom=(1.0, 1.06))
        stop_graph(img, (1180, 120, 1700, 400), lt, ka)
        t0 = (speak - PAD) * VO["end"].index("ទុកពេល") / len(VO["end"])
        t1 = (speak - PAD) * VO["end"].index("អាស្រ័យ") / len(VO["end"])
        chip_at(img, "ឱ្យម៉ូទ័រឈប់សិន មុនប្តូរទិសដៅ", "Let the motor stop before reversing", (700, 820), lt, t0, ka, size=38)
        chip_at(img, "អាស្រ័យលើបន្ទុក និងនិចលភាព", "Stopping time depends on load and inertia", (1260, 930), lt, t1, ka,
                size=30)
    if lt < t_card:
        return
    lt2 = lt - t_card
    cy = 330
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(240 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(260).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 210
    CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    for i, ln in enumerate(lines[2:]):
        CT.blur_in(img, (S.W / 2, y + 190 + i * 70), ln, font(46), WHITE, lt2, 0.7 + i * 0.25)


SCENES = {"intro": scene_intro, "why": scene_why, "chip": scene_chip, "dual": scene_dual,
          "pins_power": scene_pins_power, "pins_in": scene_pins_in, "pins_en": scene_pins_en,
          "hb_intro": scene_hb_intro, "hb_fwd": scene_hb_fwd, "hb_rev": scene_hb_rev,
          "dir_fwd": scene_dir_fwd, "dir_rev": scene_dir_rev, "pwm": scene_pwm, "duty": scene_duty,
          "drop": scene_drop, "heat": scene_heat, "wiring": scene_wiring, "setup_notes": scene_setup_notes,
          "code": scene_code, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"pins_power": "pins", "pins_in": "pins", "pins_en": "pins", "hb_intro": "hb", "hb_fwd": "hb", "hb_rev": "hb",
            "dir_fwd": "dir", "dir_rev": "dir"}
HARD_CUT_INTO = set()
