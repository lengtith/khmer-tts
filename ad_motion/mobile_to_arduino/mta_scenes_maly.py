"""Mobile -> Arduino (Bluetooth HC-05) lesson scenes, motion style 4 `lab`, 16:9 only. fn(img, lt, dur).

Series: Arduino UNO (after the HC-05 episode). Hero parts: Tinkercad Uno R3 (../arduino_uno/assets/uno.png, real printed
labels), a code-drawn HC-05 breakout for the wiring (6 labelled pins), crops of the user's asset sheets (assets/*.png)
and the user's L298N photo. Phones are code-drawn with generic screens (no app branding); real app UI only from the
user's images. Timing: cue(scene, phrase, dur) = when Maly says the phrase.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
AU = D.parent / "arduino_uno"
sys.path[:0] = [str(AU), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import au_scenes as AUS  # noqa: E402   (helpers only: board geometry, chips, callouts, code panel)
from au_scenes import place, draw_uno, P, dpin, glow, chip_at, callout, caption, mono, code_panel, panel_h, fan  # noqa: E402,F401

A = D / "assets"
REF = A / "ref"
UNO_PHOTO = REF / "arduino_uno_r3_photo.jpg"
L298N_PHOTO = REF / "l298n_two_motors_uno_wiring.jpg"
LED, RES = AU / "assets" / "led.png", AU / "assets" / "resistor.png"
TEMP, LDR = AU / "assets" / "Temperature-Sensor.png", AU / "assets" / "ldr.png"
HC05, L298N, MOTOR, CAR = A / "hc05_front.png", A / "l298n.png", A / "motor.png", A / "car_chassis.png"
ULTRA, ANDROID = A / "ultrasonic.png", A / "android_play.png"
UNO_TOP_GND = (610, 48)             # GND pin on the top header of uno.png (left of 13)
UNO_BOT = {"5V": (825, 940), "GND": (870, 940)}

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
DARK = (14, 18, 24)


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


def heading(img, kh, en, lt, a=1.0):
    T.title_chip(img, kh, en, lt, a)


def label(img, xy, txt, size=24, col=WHITE, a=1.0, anchor="mm", name=None, f=None):
    """Small English/number tag; tracked for the overlap test."""
    if a <= 0:
        return
    f = f or font(size, "Medium")
    draw_text(img, xy, txt, f, col, a, anchor=anchor)
    w, h = text_w(txt, f), size * 1.2
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - h / 2, x + w, xy[1] + h / 2), name or ("lbl:" + txt), a)


# ---------------------------------------------------------------- images
@functools.lru_cache(maxsize=16)
def _img(path):
    return Image.open(path).convert("RGB")


def card(img, path, box, lt, dur, delay=0.0, a=1.0, zoom=(1.0, 1.06), focus=(0.5, 0.5), pop=True):
    """User image in a rounded frame with a slow push-in towards `focus`. pop=False: on screen from frame 0."""
    k = ease_out(seg(lt, delay, delay + 0.6)) if pop else 1.0
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    src = _img(str(path))
    z = zoom[0] + (zoom[1] - zoom[0]) * ease_io(lt / max(dur, 1e-6))
    sc = max(w / src.width, h / src.height) * z
    cw, ch = w / sc, h / sc
    left = min(max(src.width * focus[0] - cw / 2, 0), src.width - cw)
    top = min(max(src.height * focus[1] - ch / 2, 0), src.height - ch)
    im = src.resize((w, h), Image.LANCZOS, box=(left, top, left + cw, top + ch))
    if sc > 1.3:
        im = im.filter(ImageFilter.UnsharpMask(2, 70, 2))
    im = im.convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=255)
    im.putalpha(m)
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 24, x1 + 8, y1 + 28), 28, fill=(0, 0, 0, 180))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(22)), (0, 0), k * a)
    dy = 18 * (1 - k)
    paste_alpha(img, im, (x0, y0 + dy), k * a)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + dy, x1 - 1, y1 - 1 + dy), 24, outline=CYAN + (130,), width=2)
    paste_alpha(img, lay, (0, 0), k * a)
    T.note((x0, y0, x1, y1), "card:" + pathlib.Path(path).stem, 0.0)   # pictures are not labels


_ALPHA = {}


def draw_link(img, lt, a=1.0, screen=None, pulse=True):
    g = link_geo()
    phone(img, g["pc"][0], g["pc"][1], 700, a, screen)
    draw_uno(img, g["pl"], a=a)
    sprite_part(img, HC05, g["hc"][0], g["hc"][1], 360, a=a)
    wire(img, g["tx"], 1, AMBER, a, w=5, pulse=((lt * 0.6) % 1) if pulse else None)
    wire(img, g["rx"], 1, CYAN, a, w=5, pulse=((lt * 0.6 + 0.5) % 1) if pulse else None, reverse=True)
    return g


def card_pt(path, box, xy, zoom=1.0, focus=(0.5, 0.5)):
    """Source pixel of a card image -> canvas point (at the given zoom)."""
    src = _img(str(path))
    x0, y0, x1, y1 = box
    sc = max((x1 - x0) / src.width, (y1 - y0) / src.height) * zoom
    cw, ch = (x1 - x0) / sc, (y1 - y0) / sc
    left = min(max(src.width * focus[0] - cw / 2, 0), src.width - cw)
    top = min(max(src.height * focus[1] - ch / 2, 0), src.height - ch)
    return x0 + (xy[0] - left) * sc, y0 + (xy[1] - top) * sc


def sprite_part(img, path, cx, cy, h, lt=99.0, delay=0.0, a=1.0, max_scale=1.8):
    """Real part image; white photo backgrounds are keyed out, PNGs with their own alpha are kept as they are."""
    p = str(path)
    if p not in _ALPHA:
        im = Image.open(p)
        _ALPHA[p] = im.mode == "RGBA" and im.getchannel("A").getextrema()[0] < 250
    return T.part(img, path, cx, cy, h, lt, delay, a, max_scale=max_scale, key_white=not _ALPHA[p])
def phone(img, cx, cy, h, a=1.0, screen=None, light=False):
    """Code-drawn smartphone; `screen(img, sbox, a)` paints the display. Returns the screen box."""
    w = h * 0.49
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    sb = (x0 + w * 0.06, y0 + h * 0.055, x1 - w * 0.06, y1 - h * 0.055)
    if a <= 0:
        return sb
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 26, x1 + 10, y1 + 30), int(w * 0.16), fill=(0, 0, 0, 190))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(20)), (0, 0), a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), int(w * 0.16), fill=(22, 26, 32, 255), outline=(120, 132, 142, 255), width=3)
    d.rounded_rectangle(sb, int(w * 0.09), fill=(236, 242, 248, 255) if light else (12, 30, 58, 255))
    paste_alpha(img, lay, (0, 0), a)
    if screen is not None:
        screen(img, sb, a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    nw = w * 0.26
    d.rounded_rectangle((cx - nw / 2, sb[1] + 6, cx + nw / 2, sb[1] + 6 + h * 0.022), 10, fill=(22, 26, 32, 255))
    paste_alpha(img, lay, (0, 0), a)
    T.note((x0, y0, x1, y1), "phone", 0.0)
    return sb


def _bar(img, sb, title, a, dot=True, light=False):
    x0, y0, x1, y1 = sb
    w = x1 - x0
    hh = w * 0.2
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rectangle((x0, y0 + w * 0.09, x1, y0 + w * 0.09 + hh), fill=(32, 86, 170, 255) if not light else (250, 252, 255, 255))
    paste_alpha(img, lay, (0, 0), a)
    yy = y0 + w * 0.09 + hh / 2
    draw_text(img, (x0 + w * 0.08, yy), title, font(int(w * 0.075), "Medium"), WHITE if not light else (30, 40, 55), a, anchor="lm")
    if dot:
        glow(img, (x1 - w * 0.1, yy), a, GREEN, int(w * 0.025), 0.8)
    return y0 + w * 0.09 + hh


def scr_controller(pressed=None, k_press=0.0):
    """D-pad remote screen (generic). pressed in 'F','B','L','R','S'."""
    def fn(img, sb, a):
        x0, y0, x1, y1 = sb
        w = x1 - x0
        top = _bar(img, sb, "Controller", a)
        cx, cy = (x0 + x1) / 2, (top + y1) / 2
        R = w * 0.36
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(24, 58, 110, 255))
        br = w * 0.1
        keys = {"F": (cx, cy - R * 0.62), "B": (cx, cy + R * 0.62), "L": (cx - R * 0.62, cy), "R": (cx + R * 0.62, cy), "S": (cx, cy)}
        for key, (kx, ky) in keys.items():
            on = key == pressed and k_press > 0
            col = (90, 230, 140) if on else (40, 130, 240)
            rr = br * (1 + 0.15 * k_press if on else 1)
            d.ellipse((kx - rr, ky - rr, kx + rr, ky + rr), fill=col + (255,))
            s = br * 0.5
            if key == "S":
                d.rectangle((kx - s * 0.7, ky - s * 0.7, kx + s * 0.7, ky + s * 0.7), fill=(255, 255, 255, 255))
            else:
                ang = {"F": -math.pi / 2, "B": math.pi / 2, "L": math.pi, "R": 0}[key]
                pts = [(kx + s * math.cos(ang), ky + s * math.sin(ang)),
                       (kx + s * math.cos(ang + 2.4), ky + s * math.sin(ang + 2.4)),
                       (kx + s * math.cos(ang - 2.4), ky + s * math.sin(ang - 2.4))]
                d.polygon(pts, fill=(255, 255, 255, 255))
        paste_alpha(img, lay, (0, 0), a)
    return fn


def scr_apps(img, sb, a):
    """Home screen: a grid of app tiles (touchscreen / computer)."""
    x0, y0, x1, y1 = sb
    w = x1 - x0
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    cols = [(64, 150, 240), (90, 210, 140), (255, 180, 70), (240, 90, 100), (150, 110, 240), (60, 200, 220)]
    s = w * 0.2
    for i in range(12):
        r, c = divmod(i, 3)
        tx = x0 + w * 0.12 + c * (s + w * 0.08)
        ty = y0 + w * 0.32 + r * (s + w * 0.12)
        d.rounded_rectangle((tx, ty, tx + s, ty + s), int(s * 0.25), fill=cols[i % 6] + (255,))
    paste_alpha(img, lay, (0, 0), a)


def scr_terminal(log, typed="", k_send=0.0):
    """Generic serial-terminal screen: device bar, log rows [(text, col)], input box + Send."""
    def fn(img, sb, a):
        x0, y0, x1, y1 = sb
        w = x1 - x0
        top = _bar(img, sb, "HC-05", a)
        f = mono(int(w * 0.075))
        for i, (txt, col) in enumerate(log[-7:]):
            draw_text(img, (x0 + w * 0.07, top + w * 0.1 + i * w * 0.12), txt, f, col, a, anchor="lm")
        iy0, iy1 = y1 - w * 0.26, y1 - w * 0.1
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0 + w * 0.05, iy0, x1 - w * 0.3, iy1), 10, fill=(30, 44, 70, 255))
        sc = (60, 150, 255) if k_send <= 0 else (90, 230, 140)
        d.rounded_rectangle((x1 - w * 0.27, iy0, x1 - w * 0.05, iy1), 10, fill=sc + (255,))
        paste_alpha(img, lay, (0, 0), a)
        draw_text(img, (x0 + w * 0.09, (iy0 + iy1) / 2), typed or "Type…", f if typed else font(int(w * 0.06), "Medium"),
                  WHITE if typed else MUTED, a, anchor="lm")
        draw_text(img, (x1 - w * 0.16, (iy0 + iy1) / 2), "Send", font(int(w * 0.06), "Medium"), WHITE, a, anchor="mm")
    return fn


def scr_send(pressed=None, response="", k=0.0):
    """Two big command buttons 1 / 0 and a response box."""
    def fn(img, sb, a):
        x0, y0, x1, y1 = sb
        w = x1 - x0
        top = _bar(img, sb, "HC-05", a)
        draw_text(img, (x0 + w * 0.08, top + w * 0.14), "Send command", font(int(w * 0.07), "Medium"), MUTED, a, anchor="lm")
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        by0, by1 = top + w * 0.26, top + w * 0.6
        for j, (lab, col) in enumerate((("1", (40, 170, 90)), ("0", (220, 60, 70)))):
            bx0 = x0 + w * 0.07 + j * w * 0.45
            on = pressed == lab and k > 0
            c = tuple(min(255, v + 60) for v in col) if on else col
            d.rounded_rectangle((bx0, by0, bx0 + w * 0.41, by1), 14, fill=c + (255,),
                                outline=(255, 255, 255, 255) if on else None, width=4)
        ry0 = by1 + w * 0.3
        d.rounded_rectangle((x0 + w * 0.07, ry0, x1 - w * 0.07, ry0 + w * 0.26), 12, fill=(24, 40, 66, 255))
        paste_alpha(img, lay, (0, 0), a)
        for j, lab in enumerate(("1", "0")):
            draw_text(img, (x0 + w * 0.275 + j * w * 0.45, (by0 + by1) / 2), lab, mono(int(w * 0.16)), WHITE, a, anchor="mm")
        draw_text(img, (x0 + w * 0.08, by1 + w * 0.17), "Response", font(int(w * 0.07), "Medium"), MUTED, a, anchor="lm")
        if response:
            draw_text(img, (x0 + w * 0.12, ry0 + w * 0.13), response, mono(int(w * 0.085)), GREEN, a, anchor="lm")
    return fn


def scr_pin(typed, k_ok=0.0, connected=0.0):
    """Light Bluetooth settings page with a PIN dialog (generic Android look)."""
    def fn(img, sb, a):
        x0, y0, x1, y1 = sb
        w = x1 - x0
        top = _bar(img, sb, "Bluetooth", a, dot=False, light=True)
        dark = (30, 40, 55)
        rows = [("Paired devices", MUTED, 0.1), ("HC-05", dark, 0.22), ("Available devices", MUTED, 0.4)]
        for txt, col, yy in rows:
            draw_text(img, (x0 + w * 0.08, top + w * yy), txt, font(int(w * 0.07 if col == dark else w * 0.055), "Medium"), col, a, anchor="lm")
        if connected > 0:
            draw_text(img, (x0 + w * 0.08, top + w * 0.3), "Connected", font(int(w * 0.05), "Medium"), (40, 140, 80), a * connected, anchor="lm")
        kd = a * (1 - connected)
        if kd <= 0:
            return
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rectangle(sb, fill=(0, 0, 0, 110))
        dy0 = y0 + (y1 - y0) * 0.33
        d.rounded_rectangle((x0 + w * 0.06, dy0, x1 - w * 0.06, dy0 + w * 0.95), 18, fill=(250, 252, 255, 255))
        d.rounded_rectangle((x0 + w * 0.12, dy0 + w * 0.42, x1 - w * 0.12, dy0 + w * 0.6), 8, outline=(40, 120, 220, 255), width=3)
        okc = (40, 120, 220) if k_ok <= 0 else (40, 170, 90)
        d.rounded_rectangle((x1 - w * 0.4, dy0 + w * 0.72, x1 - w * 0.12, dy0 + w * 0.86), 10, fill=okc + (255,))
        paste_alpha(img, lay, (0, 0), kd)
        draw_text(img, (x0 + w * 0.12, dy0 + w * 0.12), "Pair with HC-05?", font(int(w * 0.065), "Medium"), dark, kd, anchor="lm")
        draw_text(img, (x0 + w * 0.12, dy0 + w * 0.3), "PIN", font(int(w * 0.055), "Medium"), MUTED, kd, anchor="lm")
        draw_text(img, (x0 + w * 0.17, dy0 + w * 0.51), typed, mono(int(w * 0.1)), dark, kd, anchor="lm")
        draw_text(img, (x1 - w * 0.26, dy0 + w * 0.79), "OK", font(int(w * 0.06), "Medium"), WHITE, kd, anchor="mm")
    return fn


def scr_sensors(k):
    def fn(img, sb, a):
        x0, y0, x1, y1 = sb
        w = x1 - x0
        top = _bar(img, sb, "HC-05", a)
        rows = [("Temperature", "28 °C", AMBER), ("Distance", "12 cm", CYAN), ("Light", "650", GREEN)]
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for i in range(3):
            ry = top + w * 0.12 + i * w * 0.42
            d.rounded_rectangle((x0 + w * 0.07, ry, x1 - w * 0.07, ry + w * 0.34), 14, fill=(24, 44, 72, 255))
        paste_alpha(img, lay, (0, 0), a)
        for i, (n, v, col) in enumerate(rows):
            kk = a * clamp01(k * 3 - i)
            ry = top + w * 0.12 + i * w * 0.42
            draw_text(img, (x0 + w * 0.13, ry + w * 0.1), n, font(int(w * 0.06), "Medium"), MUTED, kk, anchor="lm")
            draw_text(img, (x0 + w * 0.13, ry + w * 0.23), v, mono(int(w * 0.1)), col, kk, anchor="lm")
    return fn


def remote(img, cx, cy, h, a=1.0):
    """Classic physical remote control: body, IR window, rubber buttons."""
    if a <= 0:
        return
    w = h * 0.36
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 24, x1 + 8, y1 + 28), int(w * 0.3), fill=(0, 0, 0, 180))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), int(w * 0.3), fill=(46, 50, 58, 255), outline=(110, 118, 128, 255), width=3)
    d.rounded_rectangle((cx - w * 0.2, y0 + h * 0.03, cx + w * 0.2, y0 + h * 0.07), 8, fill=(120, 20, 30, 255))
    d.ellipse((cx - w * 0.12, y0 + h * 0.11, cx + w * 0.12, y0 + h * 0.11 + w * 0.24), fill=(220, 60, 60, 255))
    for r in range(5):
        for c in range(3):
            bx = x0 + w * (0.2 + c * 0.3)
            by = y0 + h * (0.3 + r * 0.12)
            d.rounded_rectangle((bx - w * 0.1, by - h * 0.035, bx + w * 0.1, by + h * 0.035), 10, fill=(150, 158, 168, 255))
    paste_alpha(img, lay, (0, 0), a)


def switch(img, cx, cy, s, on, a=1.0):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - s, cy - s * 1.3, cx + s, cy + s * 1.3), 14, fill=(230, 232, 236, 255), outline=(150, 155, 160, 255), width=3)
    ty = cy - s * 0.45 if on else cy + s * 0.45
    d.rounded_rectangle((cx - s * 0.5, ty - s * 0.55, cx + s * 0.5, ty + s * 0.55), 10, fill=(190, 194, 200, 255), outline=(120, 124, 130, 255), width=2)
    paste_alpha(img, lay, (0, 0), a)


def bt_waves(img, xy, lt, a=1.0, direction=0.0, col=CYAN, r0=26, n=3, spread=0.9):
    """Bluetooth radio arcs leaving xy towards `direction` (rad), animated outwards."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = xy
    deg = math.degrees(direction)
    for i in range(n):
        ph = (lt * 0.9 + i / n) % 1.0
        r = r0 + 70 * ph
        al = int(255 * (1 - ph) * a)
        d.arc((x - r, y - r, x + r, y + r), deg - math.degrees(spread) / 2 * 1.0, deg + math.degrees(spread) / 2,
              fill=tuple(col) + (al,), width=5)
    T.bloom(img, lay, 8, 0.8 * a)
    paste_alpha(img, lay, (0, 0), 1)


def radio_link(img, p0, p1, lt, a=1.0, col=CYAN, reverse=False):
    """Dotted radio path p0 -> p1 with arcs travelling along it."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    L = math.dist(p0, p1)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for j in range(int(L / 26)):
        u = j * 26 / L
        x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
        d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=tuple(col) + (110,))
    paste_alpha(img, lay, (0, 0), a)
    for i in range(3):
        u = (lt * 0.7 + i / 3) % 1.0
        if reverse:
            u = 1 - u
        x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
        lay = T.light_layer(img)
        dd = ImageDraw.Draw(lay)
        r = 26
        dg = math.degrees(ang + (math.pi if reverse else 0))
        for rr in (r * 0.55, r):
            dd.arc((x - rr, y - rr, x + rr, y + rr), dg - 40, dg + 40, fill=tuple(col) + (int(255 * math.sin(math.pi * u) * a),), width=4)
        T.bloom(img, lay, 6, 0.7 * a)
        paste_alpha(img, lay, (0, 0), 1)


def packet(img, pts, k, text, col=CYAN, a=1.0, size=34):
    """Data packet (pill with text) at fraction k along the polyline."""
    if a <= 0 or not 0 <= k <= 1:
        return
    x, y = T._poly_point(pts, ease_io(k))
    f = mono(size)
    w = text_w(text, f) + 30
    h = size * 1.5
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(h / 2), fill=(8, 16, 20, 240), outline=tuple(col) + (255,), width=3)
    T.bloom(img, lay, 10, 0.9 * a)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x, y), text, f, col, a, anchor="mm")


def wire(img, pts, k=1.0, col=CYAN, a=1.0, w=6, pulse=None, reverse=False, dashed=False):
    """Jumper wire drawing itself on (k 0..1) + optional glowing pulse at fraction `pulse`."""
    if a <= 0 or k <= 0:
        return
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L, out, acc = sum(segs) * clamp01(k), [pts[0]], 0.0
    for i, sl in enumerate(segs):
        if acc + sl >= L:
            f = 0 if sl == 0 else (L - acc) / sl
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            break
        out.append(pts[i + 1])
        acc += sl
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    if dashed:
        for i in range(len(out) - 1):
            (ax, ay), (bx, by) = out[i], out[i + 1]
            n = max(1, int(math.dist(out[i], out[i + 1]) / 22))
            for j in range(0, n, 2):
                d.line(((ax + (bx - ax) * j / n, ay + (by - ay) * j / n), (ax + (bx - ax) * (j + 1) / n, ay + (by - ay) * (j + 1) / n)),
                       fill=tuple(col) + (255,), width=w)
    else:
        d.line(out, fill=(0, 0, 0, 200), width=w + 4, joint="curve")
        d.line(out, fill=tuple(col) + (255,), width=w, joint="curve")
    T.bloom(img, lay, 5, 0.35 * a)
    paste_alpha(img, lay, (0, 0), a)
    if pulse is not None and k >= 1 and 0 <= pulse <= 1:
        x, y = T._poly_point(list(reversed(pts)) if reverse else pts, pulse)
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255, 255))
        T.bloom(img, g, 14, 1.5 * a)
        paste_alpha(img, g, (0, 0), a)


def dot(img, xy, a=1.0, col=WHITE, r=7):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=tuple(col) + (255,))
    paste_alpha(img, lay, (0, 0), a)


BANDS = {"1kΩ": [(140, 80, 30), (20, 20, 20), (210, 40, 40), (212, 175, 55)],
         "2kΩ": [(210, 40, 40), (20, 20, 20), (210, 40, 40), (212, 175, 55)],
         "220Ω": [(210, 40, 40), (210, 40, 40), (140, 80, 30), (212, 175, 55)]}


def resistor(img, c, val, vertical=False, a=1.0, L=110):
    """Through-hole resistor body with the real colour bands for `val` (1kΩ brown-black-red, 2kΩ red-black-red)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = c
    t = 30
    box = (x - L / 2, y - t / 2, x + L / 2, y + t / 2) if not vertical else (x - t / 2, y - L / 2, x + t / 2, y + L / 2)
    d.rounded_rectangle(box, 12, fill=(222, 196, 150, 255), outline=(120, 100, 70, 255), width=2)
    for i, col in enumerate(BANDS[val]):
        u = -L * 0.3 + i * L * 0.17 + (L * 0.08 if i == 3 else 0)
        if not vertical:
            d.rectangle((x + u - 5, y - t / 2 + 1, x + u + 5, y + t / 2 - 1), fill=col + (255,))
        else:
            d.rectangle((x - t / 2 + 1, y + u - 5, x + t / 2 - 1, y + u + 5), fill=col + (255,))
    paste_alpha(img, lay, (0, 0), a)


# HC-05 breakout, code-drawn (front: module on a blue carrier, 6-pin header). Pin order of the common ZS-040 board.
HC_PINS = ["STATE", "RXD", "TXD", "GND", "VCC", "EN"]


def hc05_geo(box):
    x0, y0, x1, y1 = box
    n = len(HC_PINS)
    sp = (x1 - x0) / (n + 0.6)
    xs = [x0 + sp * (0.8 + i) for i in range(n)]
    tip = y1 + 40
    return {p: (x, tip) for p, x in zip(HC_PINS, xs)}


def hc05(img, box, a=1.0, led=0.0, labels=True):
    """Draw the HC-05 board in box (pins point down below the box). Returns {pin: tip xy}."""
    pins = hc05_geo(box)
    if a <= 0:
        return pins
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sh = T.light_layer(img)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 8, y0 + 22, x1 + 8, y1 + 26), 14, fill=(0, 0, 0, 170))
    paste_alpha(img, sh.filter(ImageFilter.GaussianBlur(16)), (0, 0), a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for p, (x, ty) in pins.items():
        d.rectangle((x - 5, y1 - 6, x + 5, ty), fill=(205, 175, 90, 255))
        d.rectangle((x - 9, y1 - 2, x + 9, y1 + 14), fill=(25, 25, 28, 255))
    d.rounded_rectangle(box, 10, fill=(28, 92, 170, 255), outline=(90, 150, 220, 255), width=2)
    mx0, mx1 = x0 + w * 0.08, x1 - w * 0.2
    my0, my1 = y0 + h * 0.05, y0 + h * 0.4
    d.rectangle((mx0, my0, mx1, my1), fill=(24, 120, 80, 255), outline=(150, 200, 160, 255), width=2)
    zz, n = [], 7                                   # PCB antenna zig-zag
    for i in range(n + 1):
        xx = mx0 + 12 + (mx1 - mx0 - 24) * i / n
        zz += [(xx, my0 + 10), (xx, my0 + 34)] if i % 2 == 0 else [(xx, my0 + 34), (xx, my0 + 10)]
    d.line(zz, fill=(225, 190, 90, 255), width=5)
    d.rectangle((mx0 + (mx1 - mx0) * 0.3, my0 + 44, mx0 + (mx1 - mx0) * 0.7, my1 - 6), fill=(22, 26, 30, 255))
    lx, ly = x1 - w * 0.1, y0 + h * 0.18
    d.rectangle((lx - 9, ly - 6, lx + 9, ly + 6), fill=(200, 60, 60, 255))
    paste_alpha(img, lay, (0, 0), a)
    if led > 0:
        glow(img, (lx, ly), led * a, RED, 9, 1.6)
    draw_text(img, ((x0 + x1) / 2, y0 + h * 0.5), "HC-05", font(int(w * 0.085), "Medium"), WHITE, a, anchor="mm")
    if labels:
        f = font(19, "Medium")
        for p, (x, ty) in pins.items():
            t = Image.new("RGBA", (int(text_w(p, f)) + 8, 26), (0, 0, 0, 0))
            ImageDraw.Draw(t).text((4, 13), p, font=f, fill=WHITE + (255,), anchor="lm")
            t = t.rotate(90, expand=True)
            paste_alpha(img, t, (x - t.width / 2, y1 - 8 - t.height), a)
    return pins
def wiring_geo():
    pl = place(0.5, 560, 660)
    hb = (1010, 70, 1300, 300)
    pins = hc05_geo(hb)
    d11, d10 = dpin(pl, 11), dpin(pl, 10)
    gtop = T.to_canvas(pl, UNO_TOP_GND)
    v5, gbot = T.to_canvas(pl, UNO_BOT["5V"]), T.to_canvas(pl, UNO_BOT["GND"])
    yr, yt = pins["RXD"][1] + 28, pins["TXD"][1] + 62
    node = (950, yr)
    return dict(pl=pl, hb=hb, pins=pins, node=node, r1=((d11[0] + node[0]) / 2 + 20, yr), r2=(node[0], 255),
                rx=[pins["RXD"], (pins["RXD"][0], yr), (d11[0], yr), d11],
                tx=[pins["TXD"], (pins["TXD"][0], yt), (d10[0], yt), d10],
                div=[node, (node[0], 170), (gtop[0], 170), gtop],
                gnd=[pins["GND"], (pins["GND"][0], 950), (gbot[0], 950), gbot],
                vcc=[pins["VCC"], (pins["VCC"][0], 990), (v5[0], 990), v5])


GREY = (175, 182, 190)
VCC_RED = (240, 80, 80)


def draw_wiring(img, lt, t_gnd=99, t_tx=99, t_rx=99, t_div=99, t_vcc=None, a=1.0, data=True):
    """t_* = when each wire draws on (-9: already there, 99: not yet)."""
    g = wiring_geo()
    draw_uno(img, g["pl"], a=a)
    pins = hc05(img, g["hb"], a, led=(1.0 if (lt * 3) % 1 < 0.5 else 0.2))
    k = lambda t0: ease_io(seg(lt, t0, t0 + 1.0))
    wire(img, g["gnd"], k(t_gnd), GREY, a)
    wire(img, g["tx"], k(t_tx), AMBER, a, pulse=((lt * 0.7) % 1) if data else None, reverse=False)
    wire(img, g["rx"], k(t_rx), CYAN, a, pulse=((lt * 0.7 + 0.5) % 1) if data else None, reverse=True)
    kr = ease_out(seg(lt, t_rx + 0.6, t_rx + 1.0))
    resistor(img, g["r1"], "1kΩ", False, kr * a)
    kd = k(t_div)
    wire(img, g["div"], kd, GREY, a)
    resistor(img, g["r2"], "2kΩ", True, ease_out(seg(lt, t_div + 0.3, t_div + 0.7)) * a)
    dot(img, g["node"], kd * a)
    if kr > 0:
        label(img, (g["r1"][0], g["r1"][1] - 40), "1kΩ", 24, WHITE, kr * a, f=mono(24))
    if kd > 0:
        label(img, (g["r2"][0] - 62, g["r2"][1]), "2kΩ", 24, WHITE, kd * a, f=mono(24))
    if t_vcc is not None:
        wire(img, g["vcc"], k(t_vcc), VCC_RED, a, dashed=True)
    for p, t0 in (("GND", t_gnd), ("TXD", t_tx), ("RXD", t_rx)):
        if t0 > -5:
            T.pin_ring(img, pins[p], lt, t0, col=CYAN, a=a, r=10)
    return g


# ================================================================ 00 hook
HOOK = [("អំពូល", "LED", "បញ្ជាឱ្យអំពូលភ្លឺ"), ("ម៉ូទ័រ", "Motor / fan", "បញ្ជាឱ្យម៉ូទ័រវិល"),
        ("រថយន្តរ៉ូបូត", "Robot car", "បញ្ជារថយន្តរ៉ូបូត")]


def scene_hook(img, lt, dur):
    pc = (330, 560)
    t = [cue("hook", ph, dur) for _, _, ph in HOOK]
    press = ["F", "S", "F"][sum(lt > x for x in t) - 1] if lt > t[0] else None
    phone(img, pc[0], pc[1], 760, 1.0, scr_controller(press, 1.0 if press else 0.0))
    targets = [(1010, 330), (1010, 760), (1520, 560)]
    for i, ((kh, en, ph), (x, y)) in enumerate(zip(HOOK, targets)):
        k = ease_out(seg(lt, t[i], t[i] + 0.5))
        dim = 0.45 + 0.55 * k                      # all three on the bench from frame 0, each wakes up on its cue
        if k > 0:
            radio_link(img, (pc[0] + 200, pc[1] - 150 + i * 150), (x - 150, y), lt + i * 0.3, k)
        if i == 0:
            sprite_part(img, LED, x, y, 300, a=dim)
            glow(img, (x, y - 70), k, (255, 50, 50), 44, 3.0)
            chip_at(img, kh, en, (x, y + 210), lt, t[i] + 0.2, size=34)
        elif i == 1:
            fan(img, (x, y), 115, (lt - t[i]) * 7 * (k > 0), dim)
            chip_at(img, kh, en, (x, y + 190), lt, t[i] + 0.2, size=34)
        else:
            dx = 40 * math.sin((lt - t[i]) * 1.3) * k
            sprite_part(img, CAR, x + dx, y, 360, a=dim)
            chip_at(img, kh, en, (x, y + 250), lt, t[i] + 0.2, size=34)
    chip_at(img, "គ្មានខ្សែ", "No cable · wireless", (pc[0], 1010), lt, t[0] + 0.6, size=30)
    t_rc = cue("hook", "ឧបករណ៍បញ្ជាម៉ាស៊ីន", dur)
    bt_waves(img, (pc[0] + 190, pc[1] - 40), lt, ease_out(seg(lt, t_rc, t_rc + 0.5)), 0.0, CYAN, 30, 3)
    chip_at(img, "ទូរស័ព្ទ = ឧបករណ៍បញ្ជា", "Your phone as a remote control", (1010, 110), lt, t_rc, size=34)


# ================================================================ 01 title
def scene_title(img, lt, dur):
    box = (360, 60, 1560, 652)
    card(img, A / "hook_phone_uno_hc05.png", box, lt, dur, pop=False, zoom=(1.0, 1.05))
    t_ar = cue("title", "អាឌុយណូ អ៊ូណូ", dur)
    t_hc = cue("title", "អេចស៊ី", dur)
    t_t = cue("title", "តើប្រព័ន្ធ", dur) + 0.6
    CT.blur_in(img, (S.W / 2, 770), "ទូរស័ព្ទ + អាឌុយណូ", font(84), WHITE, lt, t_t)
    CT.blur_in(img, (S.W / 2, 870), "Smartphone + Arduino  ·  Wireless Control", font(40, "Medium"), CYAN, lt, t_t + 0.2)
    T.note((S.W / 2 - 420, 720, S.W / 2 + 420, 900), "title", 1 if lt > t_t else 0)
    chip_at(img, "អាឌុយណូ អ៊ូណូ", "Arduino UNO R3", (720, 990), lt, t_ar, size=30)
    chip_at(img, "ម៉ូឌុល ប៊្លូធូស", "HC-05 Bluetooth module", (1200, 990), lt, t_hc, size=30)


# ================================================================ 02 physical controls vs phone
PHONE_FEAT = [("អេក្រង់ប៉ះ", "Touchscreen", "អេក្រង់ប៉ះ"), ("ដំណើរការទិន្នន័យ", "Processor", "ប្រព័ន្ធដំណើរការ"),
              ("ឥតខ្សែ", "Wireless · Bluetooth", "ដោយឥតខ្សែ")]


def scene_remote(img, lt, dur):
    t_btn = cue("remote", "ប៊ូតុង", dur)
    t_ph = cue("remote", "ប៉ុន្តែទូរស័ព្ទ", dur)
    remote(img, 300, 540, 560, 1.0)
    switch(img, 560, 470, 60, (lt * 0.8) % 2 < 1, 1.0)
    chip_at(img, "ប៊ូតុង · កុងតាក់ · រីម៉ូត", "Buttons · switches · remote", (420, 930), lt, t_btn, size=32)
    k = ease_out(seg(lt, t_ph, t_ph + 0.6))
    phone(img, 1060, 540, 760, k, scr_apps)
    for i, (kh, en, ph) in enumerate(PHONE_FEAT):
        chip_at(img, kh, en, (1560, 330 + i * 200), lt, cue("remote", ph, dur), size=36)
    heading(img, "ការបញ្ជាឧបករណ៍", "Controlling devices", lt)


# ================================================================ 03 virtual controller = User Interface
def scene_ui(img, lt, dur):
    t_app = cue("ui", "បង្កើតកម្មវិធី", dur)
    t_ui = cue("ui", "យូសឺ", dur)
    remote(img, 420, 520, 520, 0.55)
    caption(img, (420, 880), "ឧបករណ៍បញ្ជាធម្មតា", "Physical Controller", 1, size=34)
    k = ease_out(seg(lt, t_app, t_app + 0.5))
    T.arrow(img, (620, 520), (900, 520), k, MUTED, 5, 20)
    pk = "F" if (lt * 0.8) % 2 < 0.5 else ("R" if (lt * 0.8) % 2 < 1.0 else None)
    phone(img, 1150, 500, 720, k, scr_controller(pk, 1.0 if pk else 0.0))
    caption(img, (1150, 940), "ឧបករណ៍បញ្ជានិម្មិត", "Virtual Controller", k, size=34)
    chip_at(img, "យូសឺ អ៊ីនធើហ្វេស", "User Interface (UI)", (1620, 500), lt, t_ui, size=40)
    heading(img, "ផ្ទាំងបញ្ជា", "User Interface", lt)


# ================================================================ 04 Uno has no Bluetooth
def scene_no_bt(img, lt, dur):
    t_no = cue("no_bt", "មិនមានប្រព័ន្ធ", dur)
    t_rx = cue("no_bt", "ដូច្នេះ", dur)
    phone(img, 330, 560, 680, 1.0, scr_controller())
    pl = place(0.5, 1360, 560)
    draw_uno(img, pl)
    k = ease_out(seg(lt, t_rx, t_rx + 0.5))
    bt_waves(img, (530, 520), lt, 1.0, 0.0, CYAN, 30, 3)
    if k > 0:                                       # radio reaches the gap and fades: nothing receives it
        for i in range(4):
            u = (lt * 0.6 + i / 4) % 1.0
            x = 620 + 330 * u
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).arc((x - 40, 480, x + 40, 560), -45, 45, fill=CYAN + (int(255 * (1 - u) * k),), width=5)
            paste_alpha(img, lay, (0, 0), 1)
    kx = ease_out(seg(lt, t_rx + 0.4, t_rx + 0.8))
    if kx > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        cx, cy, r = 920, 520, 46
        d.line(((cx - r, cy - r), (cx + r, cy + r)), fill=RED + (255,), width=12)
        d.line(((cx - r, cy + r), (cx + r, cy - r)), fill=RED + (255,), width=12)
        T.bloom(img, lay, 10, 0.8)
        paste_alpha(img, lay, (0, 0), kx)
    chip_at(img, "គ្មាន ប៊្លូធូស", "UNO R3 · no built-in Bluetooth", (1360, 920), lt, t_no, size=38)
    heading(img, "អាឌុយណូ អ៊ូណូ អាថ្រី", "Arduino UNO R3", lt)


# ================================================================ 05 HC-05 = the bridge (Bluetooth <-> UART)
def scene_bridge(img, lt, dur):
    t_hc = cue("bridge", "យើងត្រូវប្រើ", dur)
    t_br = cue("bridge", "ស្ពានទំនាក់ទំនង", dur)
    t_bt = cue("bridge", "តាមរយៈ ប៊្លូធូស", dur)
    t_ua = cue("bridge", "យូអាត", dur)
    g = link_geo()
    phone(img, g["pc"][0], g["pc"][1], 700, 1.0, scr_controller())
    draw_uno(img, g["pl"])
    sprite_part(img, HC05, g["hc"][0], g["hc"][1], 360, lt, t_hc)
    kb = ease_out(seg(lt, t_bt, t_bt + 0.5))
    radio_link(img, g["air_f"][0], g["air_f"][1], lt, kb)
    t_w = cue("bridge", "ចំណែក", dur)
    ku = ease_io(seg(lt, t_w, t_w + 1.0))
    wire(img, g["tx"], ku, AMBER, 1, w=5, pulse=(lt * 0.6) % 1)
    wire(img, g["rx"], ku, CYAN, 1, w=5, pulse=(lt * 0.6 + 0.5) % 1, reverse=True)
    chip_at(img, "ស្ពានទំនាក់ទំនង", "Communication Bridge", (g["hc"][0], 170), lt, t_br, size=40)
    chip_at(img, "ប៊្លូធូស", "Bluetooth (wireless)", (620, 390), lt, t_bt + 0.2, size=32)
    chip_at(img, "យូអាត", "UART (wired TX / RX)", (930, 960), lt, t_w + 0.6, size=32)
WIRE_CHIPS_X = 1610


def scene_wire_gnd(img, lt, dur):
    t_g = cue("wire_gnd", "ជីអិនឌី", dur)
    t_t = cue("wire_gnd", "ធីអិចឌី", dur)
    draw_wiring(img, lt, t_gnd=t_g, t_tx=t_t, data=False)
    chip_at(img, "ជីអិនឌី → ជីអិនឌី", "HC-05 GND → Arduino GND", (WIRE_CHIPS_X, 420), lt, t_g + 0.6, size=30)
    chip_at(img, "ធីអិចឌី → ព្រិន ១០", "HC-05 TXD → Arduino D10", (WIRE_CHIPS_X, 560), lt, t_t + 0.6, size=30)
    heading(img, "តភ្ជាប់សៀគ្វី", "Wiring", lt)


def scene_wire_rx(img, lt, dur):
    t_r = cue("wire_rx", "ព្រិន លេខ ដប់មួយ", dur)
    t_d = cue("wire_rx", "សៀគ្វីបែងចែកតង់ស្យុង", dur)
    draw_wiring(img, lt, -9, -9, t_rx=t_r, t_div=t_d + 0.6, data=False)
    chip_at(img, "ជីអិនឌី → ជីអិនឌី", "HC-05 GND → Arduino GND", (WIRE_CHIPS_X, 420), lt, -9, size=30)
    chip_at(img, "ធីអិចឌី → ព្រិន ១០", "HC-05 TXD → Arduino D10", (WIRE_CHIPS_X, 560), lt, -9, size=30)
    chip_at(img, "ព្រិន ១១ → អាអិចឌី", "Arduino D11 → HC-05 RXD", (WIRE_CHIPS_X, 700), lt, t_r + 0.6, size=30)
    chip_at(img, "សៀគ្វីបែងចែកតង់ស្យុង", "Voltage divider · 1k + 2k ohm", (WIRE_CHIPS_X, 840), lt, t_d, size=30)
    heading(img, "តភ្ជាប់សៀគ្វី", "Wiring", lt)


def divider_inset(img, box, lt, a):
    """Schematic: D11 (5 V) -> 1kΩ -> RXD (3.3 V) -> 2kΩ -> GND, with the numbers."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 18, fill=(8, 16, 20, 235), outline=CYAN + (170,), width=2)
    paste_alpha(img, lay, (0, 0), a)
    cx = x0 + 120
    top, mid, bot = y0 + 50, (y0 + y1) / 2, y1 - 50
    wire(img, [(cx, top), (cx, bot)], 1, GREY, a, w=4)
    resistor(img, (cx, (top + mid) / 2), "1kΩ", True, a, L=90)
    resistor(img, (cx, (mid + bot) / 2), "2kΩ", True, a, L=90)
    wire(img, [(cx, mid), (cx + 70, mid)], 1, CYAN, a, w=4)
    dot(img, (cx, mid), a)
    label(img, (cx + 34, top), "D11 · 5 V", 24, AMBER, a, anchor="lm")
    label(img, (cx + 80, mid), "RXD ≈ 3.3 V", 26, GREEN, a, anchor="lm")
    label(img, (cx + 34, bot), "GND · 0 V", 24, MUTED, a, anchor="lm")
    label(img, (cx - 60, (top + mid) / 2), "1kΩ", 22, WHITE, a, anchor="rm", f=mono(22))
    label(img, (cx - 60, (mid + bot) / 2), "2kΩ", 22, WHITE, a, anchor="rm", f=mono(22))
    label(img, ((x0 + x1) / 2 + 40, y1 + 34), "5 V × 2k / (1k + 2k) ≈ 3.3 V", 26, WHITE, a, f=mono(24))


def scene_divider(img, lt, dur):
    t5 = cue("divider", "ឡូជីក ប្រាំ វ៉ុល", dur)
    t3 = cue("divider", "បី ចុច បី វ៉ុល", dur)
    tv = cue("divider", "វីស៊ីស៊ី", dur)
    draw_wiring(img, lt, -9, -9, -9, -9, t_vcc=tv, data=False)
    g = wiring_geo()
    k5 = ease_out(seg(lt, t5, t5 + 0.5))
    T.pin_ring(img, dpin(g["pl"], 11), lt, t5, col=AMBER, r=12)
    chip_at(img, "ឡូជីក ៥ វ៉ុល", "Arduino UNO · 5 V logic", (1610, 170), lt, t5, size=30)
    chip_at(img, "ឡូជីក ~៣.៣ វ៉ុល", "HC-05 · ~3.3 V logic", (1610, 310), lt, t3, size=30)
    divider_inset(img, (1350, 420, 1870, 780), lt, ease_out(seg(lt, t3 + 0.4, t3 + 1.0)) * k5)
    chip_at(img, "វីស៊ីស៊ី · ពិនិត្យបន្ទះ", "VCC: check your board's rating", (1610, 940), lt, tv + 0.4, size=30)
    heading(img, "ហេតុអ្វីបែងចែកតង់ស្យុង?", "Why a divider?", lt)
def scene_app(img, lt, dur):
    t_app = cue("app", "យើងត្រូវការកម្មវិធី", dur)
    t_name = cue("app", "ស៊ីរៀល ធើមីណល", dur)
    t_and = cue("app", "អេនដ្រយ", dur)
    t_sr = cue("app", "បញ្ជូន និងទទួល", dur)
    phone(img, 330, 560, 720, 1.0, scr_terminal([("LED ON", GREEN), ("LED OFF", GREEN)]))
    ks = ease_out(seg(lt, t_sr, t_sr + 0.5))
    hx = 1580
    sprite_part(img, HC05, hx, 600, 380, lt, t_sr)
    if ks > 0:
        T.arrow(img, (530, 650), (hx - 110, 650), ks, CYAN, 5, 18)
        T.arrow(img, (hx - 110, 730), (530, 730), ks, GREEN, 5, 18)
        packet(img, [(530, 650), (hx - 110, 650)], (lt * 0.5) % 1, "1", CYAN, ks, 26)
        packet(img, [(hx - 110, 730), (530, 730)], (lt * 0.5 + 0.5) % 1, "LED ON", GREEN, ks, 22)
        label(img, (1000, 610), "send", 26, CYAN, ks)
        label(img, (1000, 775), "receive", 26, GREEN, ks)
    card(img, A / "bt_terminal_panel.png", (780, 140, 1200, 485), lt, dur, t_name, zoom=(1.0, 1.0))
    card(img, ANDROID, (1190, 870, 1430, 1020), lt, dur, t_and, zoom=(1.0, 1.0))
    chip_at(img, "ប៊្លូធូស ស៊ីរៀល ធើមីណល", "Bluetooth Serial Terminal app", (880, 940), lt, t_name + 0.3, size=32)
    chip_at(img, "កម្មវិធីលើទូរស័ព្ទ", "Phone app", (330, 1000), lt, t_app, size=30)
    heading(img, "កម្មវិធីទូរស័ព្ទ", "Smartphone app", lt)
def link_geo():
    """Phone ~radio~ HC-05 -> jumper wires into the Uno header: HC TXD -> D10 (amber), D11 -> HC RXD (cyan)."""
    pl = place(0.46, 1380, 690)
    d10, d11 = dpin(pl, 10), dpin(pl, 11)
    hc = (840, 560)
    yT, yR = d10[1] - 80, d10[1] - 45
    tx = [(852, 738), (852, 790), (1000, 790), (1000, yT), (d10[0], yT), d10]
    rx = [(822, 738), (822, 825), (1030, 825), (1030, yR), (d11[0], yR), d11]
    return dict(pc=(290, 540), hc=hc, pl=pl, tx=tx, rx=rx, air_f=[(470, 500), (770, 500)], air_b=[(770, 620), (470, 620)])


def scene_terminal(img, lt, dur):
    t_type = cue("terminal", "វាយបញ្ចូល", dur)
    t_send = cue("terminal", "បញ្ជូនទៅកាន់", dur)
    t_back = cue("terminal", "បញ្ជូនទិន្នន័យត្រឡប់", dur)
    t_see = cue("terminal", "មើលទិន្នន័យ", dur)
    typed = "1" if t_type + 0.6 < lt < t_send + 0.3 else ""
    log = [("> 1", CYAN)] if lt > t_send + 0.3 else []
    if lt > t_see:
        log.append(("LED ON", GREEN))
    ks = ease_out(seg(lt, t_send, t_send + 0.3)) * (lt < t_send + 0.6)
    g = draw_link(img, lt, 1.0, scr_terminal(log, typed, ks), pulse=False)
    radio_link(img, g["air_f"][0], g["air_f"][1], lt, 1.0)
    kf = clamp01((lt - t_send) / 2.2)
    if 0 < kf < 1:
        packet(img, g["air_f"] + g["tx"], kf, "1", CYAN)
    kb = clamp01((lt - t_back) / 2.2)
    if 0 < kb < 1:
        packet(img, list(reversed(g["rx"])) + g["air_b"], kb, "LED ON", GREEN, 1, 26)
    chip_at(img, "វាយ ហើយបញ្ជូន", "Type a character → Send", (g["pc"][0], 1000), lt, t_type, size=30)
    chip_at(img, "ទិន្នន័យត្រឡប់មកវិញ", "Reply shown on the phone", (1380, 990), lt, t_see, size=30)
STEPS = [("បើកថាមពល", "Power on Arduino + HC-05"), ("បើក ប៊្លូធូស", "Enable Bluetooth"),
         ("ស្វែងរក HC-05", "Discover HC-05"), ("ផ្គូផ្គង", "Pair (Pairing)"),
         ("បើក ស៊ីរៀល ធើមីណល", "Open the serial terminal"), ("ជ្រើស HC-05", "Select the paired HC-05"),
         ("តភ្ជាប់", "Connect (SPP)")]


def steps_list(img, x, y0, rows, t_on, lt, gap=118, size=30):
    """Numbered steps; row i appears at t_on[i]; the newest one glows, older ones get a tick."""
    newest = max([i for i, t in enumerate(t_on) if lt >= t] or [-1])
    for i, ((kh, en), t) in enumerate(zip(rows, t_on)):
        k = ease_out(seg(lt, t, t + 0.4))
        if k <= 0:
            continue
        y = y0 + i * gap
        on = i == newest
        col = AMBER if on else GREEN
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(10, 18, 22, 240), outline=col + (255,), width=3)
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x, y), str(i + 1) if on else "✓", font(30, "Medium") if on else mono(30), col, k, anchor="mm")
        c = T.chip(kh, en, size)
        paste_alpha(img, c, (x + 50, y - c.height / 2), k * (1 if on else 0.75))
        T.note((x + 50, y - c.height / 2, x + 50 + c.width, y + c.height / 2), kh, k)


def scene_pair(img, lt, dur):
    t = [0.3, cue("pair", "យើងបើក", dur), cue("pair", "ស្វែងរក", dur), cue("pair", "ផ្គូផ្គង", dur)]
    card(img, A / "phone_bt_settings.png", (120, 110, 700, 700), lt, dur, pop=False, zoom=(1.0, 1.08), focus=(0.55, 0.45))
    sprite_part(img, A / "hc05_leds.png", 410, 880, 300, lt, 0.0)
    caption(img, (620, 880), "HC-05", None, 1, size=34)
    steps_list(img, 900, 260, STEPS[:4], t, lt)
    chip_at(img, "ភែរីង", "Pairing", (1400, 900), lt, t[3] + 0.4, size=40)
    heading(img, "ផ្គូផ្គង", "Pairing", lt)


def scene_pin_code(img, lt, dur):
    t_pin = cue("pin_code", "លេខសម្ងាត់", dur)
    t_1 = cue("pin_code", "មួយ ពីរ", dur)
    t_0 = cue("pin_code", "សូន្យ សូន្យ", dur)
    t_after = cue("pin_code", "ក្រោយពីផ្គូផ្គង", dur)
    t_open = cue("pin_code", "យើងបើកកម្មវិធី", dur)
    t_conn = cue("pin_code", "បង្កើតការតភ្ជាប់", dur)
    if lt < t_after:
        n = int(clamp01((lt - t_1) / 1.2) * 4)
        typed = "1234"[:n] if lt < t_0 else "0000"[:int(clamp01((lt - t_0) / 1.2) * 4)]
        phone(img, 330, 560, 760, 1.0, scr_pin(typed, 1.0 if lt > t_0 + 1.4 else 0.0), light=True)
    else:
        ka = ease_out(seg(lt, t_open, t_open + 0.5))
        log = [("Connected to HC-05", GREEN)] if lt > t_conn + 0.4 else [("Connecting…", MUTED)] if ka > 0 else []
        if ka > 0:
            phone(img, 330, 560, 760, 1.0, scr_terminal(log))
        else:
            phone(img, 330, 560, 760, 1.0, scr_pin("1234", 1.0, ease_out(seg(lt, t_after, t_after + 0.5))), light=True)
    chip_at(img, "លេខសម្ងាត់", "Default PIN 1234 or 0000", (1000, 160), lt, t_pin, size=34)
    t = [-9, -9, -9, -9, t_open, cue("pin_code", "ហើយបង្កើត", dur), t_conn]
    steps_list(img, 780, 300, STEPS, t, lt, gap=104, size=28)
    card(img, A / "phone_pair_select.png", (1320, 330, 1860, 711), lt, dur, t_open + 0.2, zoom=(1.0, 1.0))
def scene_data_q(img, lt, dur):
    t_tap = cue("data_q", "ចុចប៊ូតុង", dur)
    t_q = cue("data_q", "តើ អាឌុយណូ", dur)
    t_img = cue("data_q", "មិនបានទទួលរូបភាព", dur)
    t_dig = cue("data_q", "ទិន្នន័យឌីជីថល", dur)
    t_f = cue("data_q", "តួអក្សរ អេហ្វ", dur)
    pressed = "F" if lt > t_tap else None
    phone(img, 330, 560, 760, 1.0, scr_controller(pressed, 1.0 if pressed and (lt - t_tap) % 2 < 1 else 0.0))
    pl = place(0.42, 1560, 560)
    draw_uno(img, pl)
    chip_at(img, "?", None, (1560, 250), lt, t_q, 1 - ease_io(seg(lt, t_img - 0.3, t_img)), size=60)
    ki = ease_out(seg(lt, t_img, t_img + 0.4)) * (1 - ease_io(seg(lt, t_dig + 0.4, t_dig + 0.8)))
    if ki > 0:                                     # a picture of the button does NOT travel
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        cx, cy = 900, 360
        d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill=(40, 130, 240, 255))
        d.polygon([(cx, cy - 34), (cx - 30, cy + 20), (cx + 30, cy + 20)], fill=(255, 255, 255, 255))
        d.line(((cx - 80, cy - 80), (cx + 80, cy + 80)), fill=RED + (255,), width=12)
        paste_alpha(img, lay, (0, 0), ki)
        caption(img, (cx, 480), "មិនមែនរូបភាព", "not a picture", ki, size=30)
    kd = ease_out(seg(lt, t_dig, t_dig + 0.5))
    if kd > 0:
        packet(img, [(570, 560), (1250, 560)], (lt * 0.4) % 1, "01000110", CYAN, kd, 30)
        chip_at(img, "ទិន្នន័យឌីជីថល", "Digital data", (900, 700), lt, t_dig, size=34)
    kf = ease_out(seg(lt, t_f, t_f + 0.5))
    if kf > 0:
        draw_text(img, (900, 860), "'F'", mono(110), AMBER, kf, anchor="mm")
        T.note((820, 800, 980, 920), "F", kf)
        chip_at(img, "ទៅមុខ", "Forward → send 'F'", (1250, 880), lt, t_f + 0.3, size=32)


def bit_cells(img, box, bits, lt, t0, a=1.0):
    x0, y0, x1, y1 = box
    n = len(bits)
    cw = (x1 - x0) / n
    for i, b in enumerate(bits):
        k = ease_out(seg(lt, t0 + i * 0.12, t0 + i * 0.12 + 0.3)) * a
        if k <= 0:
            continue
        lay = T.light_layer(img)
        on = b == "1"
        ImageDraw.Draw(lay).rounded_rectangle((x0 + i * cw + 5, y0, x0 + (i + 1) * cw - 5, y1), 10,
                                              fill=((40, 110, 70) if on else (20, 30, 36)) + (240,),
                                              outline=(GREEN if on else MUTED) + (255,), width=3)
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x0 + (i + 0.5) * cw, (y0 + y1) / 2), b, mono(int((y1 - y0) * 0.55)), WHITE, k, anchor="mm")
    T.note(box, "bits", a)


def scene_ascii(img, lt, dur):
    t70 = cue("ascii", "ចិតសិប", dur)
    t_as = cue("ascii", "អាស្គី", dur)
    t_bin = cue("ascii", "លេខគោលពីរ", dur)
    T.block(img, (140, 300, 520, 620), "'F'", "Character", 1, AMBER, glow=0.3, size=76)
    k70 = ease_out(seg(lt, t70, t70 + 0.5))
    T.arrow(img, (540, 460), (680, 460), k70, MUTED, 5, 18)
    T.block(img, (700, 300, 1080, 620), "70", "ASCII", k70, CYAN, size=76)
    kb = ease_out(seg(lt, t_bin, t_bin + 0.5))
    T.arrow(img, (1100, 460), (1240, 460), kb, MUTED, 5, 18)
    bit_cells(img, (1260, 390, 1840, 530), "01000110", lt, t_bin)
    if kb > 0:
        caption(img, (1550, 600), "លេខគោលពីរ", "Binary · 1 byte", kb, size=32)
    chip_at(img, "តួអក្សរ", "Character", (330, 730), lt, 0.2, size=32)
    chip_at(img, "អាស្គី", "ASCII code (decimal)", (890, 730), lt, t_as, size=32)
    label(img, (S.W / 2, 920), "'F' = 70 = 0x46 = 0100 0110", 40, AMBER, kb, f=mono(40))
    heading(img, "តួអក្សរ → លេខ → ប៊ីត", "Character → ASCII → Binary", lt)


def scene_data_path(img, lt, dur):
    t_hc = cue("data_path", "ទៅ អេចស៊ី", dur)
    t_ua = cue("data_path", "យូអាត", dur)
    t_prog = cue("data_path", "កម្មវិធីនៅក្នុង", dur)
    g = draw_link(img, lt, 1.0, scr_controller("F", 1.0 if (lt % 2) < 1 else 0.0), pulse=False)
    radio_link(img, g["air_f"][0], g["air_f"][1], lt, 1.0)
    kf = clamp01((lt - 0.4) / 2.0)
    if kf < 1:
        packet(img, g["air_f"], kf, "01000110", CYAN, 1, 24)
    else:
        packet(img, g["air_f"], (lt * 0.4) % 1, "01000110", CYAN, 1, 24)
    ku = clamp01((lt - t_ua) / 2.0)
    if 0 < ku < 1:
        packet(img, g["tx"], ku, "'F'", AMBER, 1, 30)
    chip_at(img, "ប៊្លូធូស", "Bluetooth", (620, 380), lt, 0.3, size=32)
    chip_at(img, "យូអាត", "UART", (930, 920), lt, t_ua, size=32)
    kp = ease_out(seg(lt, t_prog, t_prog + 0.5))
    if kp > 0:
        code_panel(img, (1150, 140, 1860, 140 + panel_h(2, 26)), ["if (command == 'F')", "  // forward"], lt, kp,
                   title="your program", size=26)
    chip_at(img, "កម្មវិធីសម្រេច", "The Arduino program decides", (1400, 975), lt, t_prog + 0.3, size=30)
    heading(img, "ផ្លូវរបស់ទិន្នន័យ", "Data path", lt)
CODE = ["#include <SoftwareSerial.h>", "", "SoftwareSerial bluetooth(10, 11);", "const int LED_PIN = 13;", "",
        "void setup() {", "  pinMode(LED_PIN, OUTPUT);", "  digitalWrite(LED_PIN, LOW);", "  Serial.begin(9600);",
        "  bluetooth.begin(9600);", "}", "", "void loop() {", "  if (bluetooth.available()) {",
        "    char command = bluetooth.read();", "    Serial.println(command);", "", "    if (command == '1') {",
        "      digitalWrite(LED_PIN, HIGH);", "      bluetooth.println(\"LED ON\");", "    }",
        "    else if (command == '0') {", "      digitalWrite(LED_PIN, LOW);", "      bluetooth.println(\"LED OFF\");",
        "    }", "    else if (command != '\\r' && command != '\\n') {", "      bluetooth.println(\"Unknown command\");",
        "    }", "  }", "}"]
SETUP, LOOP = CODE[:11], CODE[12:]
CS = 24
BOX_SETUP = (60, 150, 690, 150 + panel_h(len(SETUP), CS))
BOX_LOOP = (760, 150, 1860, 150 + panel_h(len(LOOP), CS))


def code_both(img, lt, chars=None, act_setup=None, act_loop=None, a=1.0):
    n1 = sum(len(x) for x in SETUP)
    c1 = None if chars is None else min(chars, n1)
    c2 = None if chars is None else max(0, chars - n1)
    code_panel(img, BOX_SETUP, SETUP, lt, a, chars=c1, title="BluetoothLED.ino", size=CS, active=act_setup)
    if chars is None or c2 > 0:
        code_panel(img, BOX_LOOP, LOOP, lt, a, chars=c2, title="loop()", size=CS, active=act_loop)


def scene_code_need(img, lt, dur):
    t_w = cue("code_need", "យើងត្រូវសរសេរ", dur)
    total = sum(len(x) for x in CODE)
    chars = total * clamp01((lt - 0.3) / max(dur - 1.2, 1.0))
    code_both(img, lt, chars)
    chip_at(img, "សរសេរកម្មវិធី", "Arduino IDE · C/C++", (375, 820), lt, t_w, size=34)


def scene_code_sw(img, lt, dur):
    t_sw = cue("code_sw", "សហ្វវែរ", dur)
    t_p = cue("code_sw", "ព្រិន លេខ ដប់", dur)
    code_both(img, lt, None, act_setup=2 if lt > t_sw else 0)
    chip_at(img, "សហ្វវែរ ស៊ីរៀល", "SoftwareSerial bluetooth(10, 11)", (375, 690), lt, t_sw, size=30)
    k = ease_out(seg(lt, t_p, t_p + 0.5))
    if k > 0:
        pl = place(0.24, 375, 915)
        draw_uno(img, pl, lt, t_p)
        T.pin_ring(img, dpin(pl, 10), lt, t_p + 0.3, col=AMBER, r=8)
        T.pin_ring(img, dpin(pl, 11), lt, t_p + 0.3, col=CYAN, r=8)
        label(img, (dpin(pl, 10)[0] + 62, dpin(pl, 10)[1] - 32), "10 = RX", 22, AMBER, k)
        label(img, (dpin(pl, 11)[0] - 62, dpin(pl, 11)[1] - 32), "11 = TX", 22, CYAN, k)


LOOP_STEPS = [("ទិន្នន័យថ្មី", "available()", 1), ("អានទិន្នន័យ", "read()", 2), ("អ៊ីហ្វ", "if / else if", 5)]


def scene_code_loop(img, lt, dur):
    ts = [cue("code_loop", ph, dur) for ph, _, _ in LOOP_STEPS]
    act = None
    for (kh, en, line), t in zip(LOOP_STEPS, ts):
        if lt > t:
            act = line
    if act == 5 and (lt - ts[2]) % 2.4 > 1.2:
        act = 9
    code_both(img, lt, None, act_loop=act)
    for i, ((kh, en, line), t) in enumerate(zip(LOOP_STEPS, ts)):
        k = ease_out(seg(lt, t, t + 0.4))
        y = BOX_SETUP[3] + 90 + i * 130
        T.block(img, (120, y - 46, 630, y + 46), kh, en, k, AMBER if act is not None and act in (line, line + 4) else CYAN, size=30)
        if i < 2:
            T.arrow(img, (375, y + 50), (375, y + 80), ease_out(seg(lt, ts[i + 1], ts[i + 1] + 0.4)), MUTED, 4, 12)
    heading(img, "លូប", "loop()", lt, 0)


# ================================================================ 19-20 LED test rig
def rig_geo():
    """LED test rig, mirrored so no wire crosses: LED + 220Ω (left) <- D13 | Uno | HC-05 + phone (right).
    HC TXD -> D10 (amber), D11 -> HC RXD (cyan), D13 -> 220Ω -> LED."""
    pl = place(0.46, 700, 690)
    d10, d11, p13 = dpin(pl, 10), dpin(pl, 11), dpin(pl, 13)
    yT, yR = d10[1] - 80, d10[1] - 115
    tx = [(1268, 738), (1268, 825), (1100, 825), (1100, yT), (d10[0], yT), d10]
    rx = [(1238, 738), (1238, 790), (1130, 790), (1130, yR), (d11[0], yR), d11]
    return dict(pc=(1640, 540), hc=(1250, 560), pl=pl, p13=p13, tx=tx, rx=rx, led=(220, 560), res=(440, 300),
                air_f=[(1460, 500), (1340, 500)], air_b=[(1340, 620), (1460, 620)],
                w13=[p13, (p13[0], 300), (490, 300)], w13b=[(390, 300), (100, 300), (100, 720), (210, 720)])


def draw_rig(img, lt, on, pressed=None, response="", a=1.0, pulse=False):
    g = rig_geo()
    phone(img, g["pc"][0], g["pc"][1], 700, a, scr_send(pressed, response, 1.0))
    draw_uno(img, g["pl"], a=a)
    sprite_part(img, HC05, g["hc"][0], g["hc"][1], 360, a=a)
    wire(img, g["tx"], 1, AMBER, a, w=5)
    wire(img, g["rx"], 1, CYAN, a, w=5)
    radio_link(img, (1460, 560), (1335, 560), lt, a, reverse=False)
    wire(img, g["w13"], 1, GREEN if on else GREY, a, w=5, pulse=((lt * 0.8) % 1) if (on and pulse) else None)
    wire(img, g["w13b"], 1, GREEN if on else GREY, a, w=5)
    resistor(img, g["res"], "220Ω", False, a, L=100)
    label(img, (g["res"][0], g["res"][1] - 40), "220Ω", 22, WHITE, a, f=mono(22))
    x, y = g["led"]
    sprite_part(img, LED, x, y, 300, a=a)
    glow(img, (x, y - 70), (1.0 if on else 0.0) * a, (255, 50, 50), 44, 3.0)
    label(img, (g["p13"][0] - 46, 340), "D13", 22, GREEN if on else MUTED, a)
    return g


def scene_led_on(img, lt, dur):
    t1 = cue("led_on", "លេខ មួយ", dur)
    t_on = cue("led_on", "ភ្លឺ", dur)
    t0 = cue("led_on", "លេខ សូន្យ", dur)
    t_off = cue("led_on", "រលត់", dur)
    on = t_on - 0.3 < lt < t_off - 0.2
    pressed = "1" if t1 < lt < t1 + 1.0 else ("0" if t0 < lt < t0 + 1.0 else None)
    g = draw_rig(img, lt, on, pressed)
    for t, ch, col in ((t1, "1", CYAN), (t0, "0", RED)):
        k = clamp01((lt - t) / 2.0)
        if 0 < k < 1:
            packet(img, g["air_f"] + g["tx"], k, ch, col)
    chip_at(img, "'1' → ភ្លឺ", "'1' → LED ON", (260, 990), lt, t_on, size=32)
    chip_at(img, "'0' → រលត់", "'0' → LED OFF", (640, 990), lt, t_off, size=32)
    chip_at(img, "អិលអ៊ីឌី", "LED + 220 ohm resistor · pin 13", (330, 150), lt, 0.6, size=30)


def scene_led_info(img, lt, dur):
    t_pw = cue("led_info", "ទូរស័ព្ទមិនបាន", dur)
    t_info = cue("led_info", "បញ្ជូនព័ត៌មាន", dur)
    t_ar = cue("led_info", "ដំណើរការព័ត៌មាន", dur)
    g = draw_rig(img, lt, True, pulse=lt > t_ar)
    if lt > t_info:
        packet(img, g["air_f"], (lt * 0.5) % 1, "1", CYAN)
    chip_at(img, "មិនផ្គត់ផ្គង់ថាមពល", "The phone does not power the LED", (1560, 1000), lt, t_pw, size=30)
    chip_at(img, "បញ្ជូនព័ត៌មាន", "Phone: sends information", (1600, 120), lt, t_info, size=30)
    chip_at(img, "ដំណើរការ + បញ្ជា", "Arduino: processes + controls", (700, 990), lt, t_ar, size=30)
    T.pin_ring(img, g["p13"], lt, t_ar, col=GREEN, r=10)
def scene_twoway(img, lt, dur):
    t_back = cue("twoway", "ក៏អាចបញ្ជូន", dur)
    t_on = cue("twoway", "អិលអ៊ីឌី ភ្លឺ", dur)
    t_ack = cue("twoway", "សារបញ្ជាក់", dur)
    resp = "LED ON" if lt > t_ack + 2.2 else ""
    g = draw_rig(img, lt, lt > t_on, "1" if t_on - 2.0 < lt < t_on else None, resp)
    k = clamp01((lt - (t_on - 2.0)) / 2.0)
    if 0 < k < 1:
        packet(img, g["air_f"] + g["tx"], k, "1", CYAN)
    kb = clamp01((lt - t_ack) / 2.2)
    if 0 < kb < 1:
        packet(img, list(reversed(g["rx"])) + g["air_b"], kb, "LED ON", GREEN, 1, 26)
    ka = ease_out(seg(lt, t_back, t_back + 0.5))
    T.arrow(img, (1500, 955), (1080, 955), ka, CYAN, 5, 18)
    T.arrow(img, (1080, 1015), (1500, 1015), ka, GREEN, 5, 18)
    label(img, (1050, 955), "Phone → Arduino : '1'", 26, CYAN, ka, anchor="rm")
    label(img, (1050, 1015), "Arduino → Phone : \"LED ON\"", 26, GREEN, ka, anchor="rm")
    chip_at(img, "សារបញ្ជាក់", "Acknowledgment: LED ON", (1640, 120), lt, t_ack, size=32)
    heading(img, "ទំនាក់ទំនងពីរទិស", "Two-way", lt, 0)


SENS = [("សីតុណ្ហភាព", "Temperature", "សីតុណ្ហភាព", TEMP), ("ចម្ងាយ", "Distance", "ចម្ងាយ", ULTRA),
        ("ពន្លឺ", "Light", "កម្រិតពន្លឺ", LDR)]


def scene_sensors(img, lt, dur):
    t_show = cue("sensors", "បង្ហាញនៅលើទូរស័ព្ទ", dur)
    t_two = cue("sensors", "ការទំនាក់ទំនងពីរទិសដៅ", dur)
    pl = place(0.4, 900, 600)
    draw_uno(img, pl)
    d13, d12, d11, a0 = dpin(pl, 13), dpin(pl, 12), dpin(pl, 11), AUS.apin(pl, 0)
    routes = [[(310, 250), (d12[0], 250), d12],                                  # temperature
              [(290, 540), (560, 540), (560, 300), (d13[0], 300), d13],          # distance
              [(300, 830), (a0[0], 830), a0]]                                     # light
    for i, (kh, en, ph, src) in enumerate(SENS):
        t0 = cue("sensors", ph, dur)
        y = 250 + i * 290
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        sprite_part(img, src, 200, y, 180, lt, t0, max_scale=1.6)
        wire(img, routes[i], 1, (AMBER, CYAN, GREEN)[i], k, w=4, pulse=(lt * 0.6 + i * 0.3) % 1)
        chip_at(img, kh, en, (200, y + 125), lt, t0 + 0.2, size=28)
    hx = 1300
    sprite_part(img, HC05, hx, 590, 260)
    wire(img, [d11, (d11[0], 340), (hx - 40, 340), (hx - 40, 470)], 1, CYAN, 1, w=4, pulse=(lt * 0.6) % 1)
    ks = clamp01((lt - t_show + 0.6) / 1.4)
    phone(img, 1650, 560, 720, 1.0, scr_sensors(ks))
    radio_link(img, (hx + 60, 560), (1460, 560), lt, 1.0)
    if lt > t_show - 0.6:
        packet(img, [(hx + 60, 640), (1460, 640)], (lt * 0.6) % 1, "28", GREEN, 1, 22)
    chip_at(img, "ការទំនាក់ទំនងពីរទិសដៅ", "Two-way communication ↔", (960, 985), lt, t_two, size=34)
    chip_at(img, "សិនស័រ", "Sensors", (700, 150), lt, cue("sensors", "សិនស័រ", dur), size=34)
def scene_robot(img, lt, dur):
    t_led = cue("robot", "ជំនួសឱ្យ", dur)
    t_drv = cue("robot", "អិល ពីរ", dur)
    t_mot = cue("robot", "ម៉ូទ័រ ឌីស៊ី", dur)
    box = (150, 175, 1770, 765)
    card(img, L298N_PHOTO, box, lt, dur, pop=False, zoom=(1.0, 1.0), focus=(0.5, 0.0))
    callout(img, card_pt(L298N_PHOTO, box, (505, 240), focus=(0.5, 0.0)), (960, 850),
            "អិល ពីរ ប្រាំបួន ប្រាំបី អិន", "L298N Motor Driver", lt, t_drv, size=32)
    callout(img, card_pt(L298N_PHOTO, box, (140, 255), focus=(0.5, 0.0)), (420, 850), "ម៉ូទ័រ ឌីស៊ី", "DC motor", lt, t_mot, size=32)
    callout(img, card_pt(L298N_PHOTO, box, (880, 240), focus=(0.5, 0.0)), (1500, 850), "ម៉ូទ័រ ឌីស៊ី", "DC motor", lt, t_mot + 0.3, size=32)
    chip_at(img, "ជំនួស អិលអ៊ីឌី", "Instead of the LED", (960, 995), lt, t_led, size=28)
    heading(img, "ពី អិលអ៊ីឌី ទៅ រ៉ូបូត", "From LED to robot", lt)


CHAIN = [("ទូរស័ព្ទ", "Command", "ទូរស័ព្ទបង្កើត"), ("HC-05", "Receives", "ទទួលទិន្នន័យ"), ("អាឌុយណូ", "Processes", "ដំណើរការទិន្នន័យ"),
         ("L298N", "Drives current", "គ្រប់គ្រងការផ្គត់ផ្គង់"), ("ម៉ូទ័រ", "Motion", "ម៉ូទ័របង្កើតចលនា")]
ROBOT_CMDS = "F ↑ Forward   B ↓ Backward   L ← Left   R → Right   S ■ Stop"


def scene_chain(img, lt, dur):
    xs = [190, 545, 900, 1255, 1640]
    y = 470
    ts = [cue("chain", ph, dur) for _, _, ph in CHAIN]
    newest = max([i for i, t in enumerate(ts) if lt >= t] or [-1])
    for i, ((kh, en, ph), x, t) in enumerate(zip(CHAIN, xs, ts)):
        k = ease_out(seg(lt, t, t + 0.5))
        if k <= 0:
            continue
        if i == 0:
            phone(img, x, y, 360, k, scr_controller("F", 1.0))
        elif i == 1:
            sprite_part(img, HC05, x, y, 300, lt, t)
        elif i == 2:
            draw_uno(img, place(0.22, x, y), lt, t)
        elif i == 3:
            sprite_part(img, L298N, x, y, 250, lt, t)
        else:
            sprite_part(img, MOTOR, x, y, 160, lt, t)
            fan(img, (x - 85, y + 5), 48, lt * 8, k * 0.9)
        if i > 0:
            T.arrow(img, (xs[i - 1] + 120, y), (x - 130, y), k, MUTED, 4, 16)
            if newest >= i:
                packet(img, [(xs[i - 1] + 120, y), (x - 130, y)], (lt * 0.7) % 1, "F", AMBER, k, 22)
        caption(img, (x, 730), kh, en, k, size=34)
        if i == newest:
            T.pin_ring(img, (x, 820), lt, t, col=AMBER, r=8)
    t_sys = cue("chain", "ប្រព័ន្ធរ៉ូបូត", dur)
    kk = ease_out(seg(lt, t_sys, t_sys + 0.5))
    chip_at(img, "ប្រព័ន្ធរ៉ូបូត", "Robot system", (960, 160), lt, t_sys, size=38)
    label(img, (960, 950), ROBOT_CMDS, 30, MUTED, kk, f=mono(26))


# ================================================================ 25-26 summary + end card
SUMMARY = [("កម្មវិធី", "App", "កម្មវិធី"), ("ទំនាក់ទំនងទិន្នន័យ", "Communication", "ការទំនាក់ទំនងទិន្នន័យ"),
           ("ដំណើរការទិន្នន័យ", "Processing", "ការដំណើរការទិន្នន័យ"), ("គ្រប់គ្រងឧបករណ៍", "Control", "ការគ្រប់គ្រងឧបករណ៍")]


def scene_summary(img, lt, dur):
    card(img, A / "car_phone_a.png", (360, 80, 1560, 690), lt, dur, pop=True, zoom=(1.0, 1.06))
    for i, (kh, en, ph) in enumerate(SUMMARY):
        chip_at(img, kh, en, (300 + i * 440, 860), lt, cue("summary", ph, dur), size=34)
        if i < 3:
            T.arrow(img, (300 + i * 440 + 170, 860), (300 + (i + 1) * 440 - 170, 860),
                    ease_out(seg(lt, cue("summary", SUMMARY[i + 1][2], dur), cue("summary", SUMMARY[i + 1][2], dur) + 0.4)), MUTED, 4, 14)
    heading(img, "សរុប", "Summary", lt)


END_HOLD = 4.5        # seconds the end card stays after the voice (render adds it to the last scene)


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech Academy", "Right Start, Right Future", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}",
            contact.EMAIL_TECH]


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    t_card = cue_end = (speak - PAD) * VO["end"].index("សិក្សាថិច") / len(VO["end"])
    ka = 1 - ease_io(seg(lt, t_card - 0.5, t_card))
    if ka > 0:
        card(img, A / "car_phone_photo.png", (360, 80, 1560, 690), lt, speak, a=ka, pop=False, zoom=(1.0, 1.05))
        t_use = (speak - PAD) * VO["end"].index("ប្រើប្រាស់") / len(VO["end"])
        t_make = (speak - PAD) * VO["end"].index("ក៏អាចបង្កើត") / len(VO["end"])
        chip_at(img, "ប្រើបច្ចេកវិទ្យា", "Use technology", (700, 860), lt, t_use, ka, size=36)
        chip_at(img, "បង្កើតបច្ចេកវិទ្យា", "Create technology", (1220, 860), lt, t_make, ka, size=36)
    if lt < cue_end:
        return
    lt2 = lt - cue_end
    cy = 270
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(220 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(240).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 190
    CT.blur_in(img, (S.W / 2, y), lines[0], font(80), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, y + 82), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    CT.blur_in(img, (S.W / 2, y + 140), lines[2], font(34, "Medium"), AMBER, lt2, 0.5)
    for i, ln in enumerate(lines[3:]):
        CT.blur_in(img, (S.W / 2, y + 240 + i * 66), ln, font(44), WHITE, lt2, 0.8 + i * 0.25)


SCENES = {"hook": scene_hook, "title": scene_title, "remote": scene_remote, "ui": scene_ui, "no_bt": scene_no_bt,
          "bridge": scene_bridge, "wire_gnd": scene_wire_gnd, "wire_rx": scene_wire_rx, "divider": scene_divider,
          "app": scene_app, "terminal": scene_terminal, "pair": scene_pair, "pin_code": scene_pin_code,
          "data_q": scene_data_q, "ascii": scene_ascii, "data_path": scene_data_path, "code_need": scene_code_need,
          "code_sw": scene_code_sw, "code_loop": scene_code_loop, "led_on": scene_led_on, "led_info": scene_led_info,
          "twoway": scene_twoway, "sensors": scene_sensors, "robot": scene_robot, "chain": scene_chain,
          "summary": scene_summary, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"wire_gnd": "wire", "wire_rx": "wire", "divider": "wire", "code_need": "code", "code_sw": "code",
            "code_loop": "code", "led_on": "led", "led_info": "led"}
HARD_CUT_INTO = set()
