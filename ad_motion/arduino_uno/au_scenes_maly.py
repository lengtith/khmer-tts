"""Arduino UNO lesson scenes, motion style 4 `lab`. fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16).

Hero: Tinkercad Arduino Uno R3 (assets/uno.png, real printed labels). User reference images (assets/ref) as framed
cards for the hook / examples / applications. Timing: cue(scene, phrase, dur) = when Maly says the phrase.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402

A = D / "assets"
REF = A / "ref"
UNO = A / "uno.png"                      # 1389x989
LDR, LED, RES = A / "ldr.png", A / "led.png", A / "resistor.png"
MOTOR, TEMP, SWITCH = A / "DC-Motor.png", A / "Temperature-Sensor.png", A / "Electronic-Switch.png"
TILES = [A / "tile_light.png", A / "tile_temp.png", A / "tile_soil.png"]
R_APPS_H, R_APPS_V = "d9a71757-36d0-4c79-b2ef-480ada3ea99c.png", "ea3167c1-082b-44c2-af54-7831ae0a7b87.png"
R_IO_H, R_IO_V = "7c4387ec-d9d5-431b-b9e9-41bc37716238.png", "8f6ac935-1cd0-491f-a404-2d18aede9c06.png"
R_BOARD_H, R_BOARD_V = "86ccb990-63e1-4b74-a7b2-2126712c4b6c.png", "bb49ff85-3ca7-47d0-9d72-b235ece1dbf9.png"

# feature points on uno.png (source px, measured on a grid)
UXY = {"usb": (155, 325), "jack": (200, 855), "reg": (255, 675), "xtal": (462, 508), "reset": (238, 98),
       "mcu": (975, 695), "L": (637, 228), "on": (1225, 317), "5V": (825, 940), "GND": (870, 940), "Vin": (965, 940)}
DPIN = {13: 657, 12: 705, 11: 750, 10: 797, 9: 843, 8: 890, 7: 965, 6: 1013, 5: 1060, 4: 1105, 3: 1152, 2: 1198,
        1: 1245, 0: 1292}
DPIN_Y = 48
APIN = [1058, 1105, 1152, 1198, 1245, 1292]
APIN_Y = 940
PWM = [3, 5, 6, 9, 10, 11]

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7


def vert():
    return S.H > S.W


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


@functools.lru_cache(maxsize=8)
def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size)


# ---------------------------------------------------------------- board
def place(s, cx, cy):
    return (cx - 1389 * s / 2, cy - 989 * s / 2, s)


def draw_uno(img, pl, lt=99.0, delay=0.0, a=1.0):
    x0, y0, s = pl
    T.part(img, UNO, x0 + 1389 * s / 2, y0 + 989 * s / 2, 989 * s, lt, delay, a, max_scale=s)
    return pl


def P(pl, name):
    return T.to_canvas(pl, UXY[name])


def dpin(pl, n):
    return T.to_canvas(pl, (DPIN[n], DPIN_Y))


def apin(pl, i):
    return T.to_canvas(pl, (APIN[i], APIN_Y))


def glow(img, xy, k, col=(255, 190, 70), r=14, strength=1.6):
    """Lit SMD LED / LED head: bright dot + bloom."""
    if k <= 0:
        return
    lay = T.light_layer(img)
    x, y = xy
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (255,))
    T.bloom(img, lay, r * 2.2, strength * k)
    paste_alpha(img, lay, (0, 0), k)


# ---------------------------------------------------------------- text
def chip_at(img, kh, en, xy, lt, delay=0.0, a=1.0, size=38):
    k = ease_out(seg(lt, delay, delay + 0.45))
    if k <= 0 or a <= 0:
        return None
    c = T.chip(kh, en, size)
    x, y = xy[0] - c.width / 2, xy[1] - c.height / 2
    paste_alpha(img, c, (x, y + 10 * (1 - k)), k * a)
    T.note((x, y, x + c.width, y + c.height), kh, k * a)
    return c


def heading(img, kh, en, lt, a=1.0):
    """Scene title chip, 16:9 only (9:16 keeps the top for the picture)."""
    if not vert():
        T.title_chip(img, kh, en, lt, a)


def callout(img, anchor, xy, kh, en, lt, delay=0.0, a=1.0, size=32):
    """Ring on the real feature -> leader line -> chip centred at xy."""
    kd = ease_out(seg(lt, delay, delay + 0.3))
    if kd <= 0 or a <= 0:
        return
    kl = ease_out(seg(lt, delay + 0.1, delay + 0.5))
    ax, ay = anchor
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((ax - 11, ay - 11, ax + 11, ay + 11), outline=CYAN + (255,), width=3)
    d.ellipse((ax - 4, ay - 4, ax + 4, ay + 4), fill=WHITE + (255,))
    d.line(((ax, ay), (ax + (xy[0] - ax) * kl, ay + (xy[1] - ay) * kl)), fill=CYAN + (230,), width=3)
    T.bloom(img, lay, 6, 0.7 * a)
    paste_alpha(img, lay, (0, 0), kd * a)
    chip_at(img, kh, en, xy, lt, delay + 0.4, a, size)


def caption(img, xy, kh, en, a=1.0, size=34):
    if a <= 0:
        return
    draw_text(img, xy, kh, font(size), WHITE, a, anchor="mm")
    if en:
        draw_text(img, (xy[0], xy[1] + size * 1.05), en, font(int(size * 0.62), "Medium"), MUTED, a, anchor="mm")
    T.note((xy[0] - 150, xy[1] - size * 0.6, xy[0] + 150, xy[1] + size * 1.4), "cap:" + kh, a)


# ---------------------------------------------------------------- reference image card
@functools.lru_cache(maxsize=8)
def _ref(name):
    return Image.open(REF / name).convert("RGB")


def card(img, name, box, lt, dur, delay=0.0, a=1.0, zoom=(1.0, 1.08), focus=(0.5, 0.5), pop=True):
    """User reference image in a rounded frame, slow push-in towards `focus`. pop=False: on screen from frame 0."""
    k = ease_out(seg(lt, delay, delay + 0.6)) if pop else 1.0
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    src = _ref(name)
    z = zoom[0] + (zoom[1] - zoom[0]) * ease_io(lt / max(dur, 1e-6))
    sc = max(w / src.width, h / src.height) * z
    cw, ch = w / sc, h / sc
    left = min(max(src.width * focus[0] - cw / 2, 0), src.width - cw)
    top = min(max(src.height * focus[1] - ch / 2, 0), src.height - ch)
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


def card_pt(name, box, xy, zoom=1.0):
    """Source pixel of a card image -> canvas point (zoom 1, centred focus)."""
    src = _ref(name)
    x0, y0, x1, y1 = box
    sc = max((x1 - x0) / src.width, (y1 - y0) / src.height) * zoom
    cw, ch = (x1 - x0) / sc, (y1 - y0) / sc
    left, top = (src.width - cw) / 2, (src.height - ch) / 2
    return x0 + (xy[0] - left) * sc, y0 + (xy[1] - top) * sc


# ---------------------------------------------------------------- drawn parts
def dip(img, box, label, a=1.0, pins=14):
    """ATmega328P-style DIP chip: black body, notch, silver legs top + bottom."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    pw = (x1 - x0 - 40) / pins
    for i in range(pins):
        px = x0 + 20 + i * pw + pw * 0.25
        d.rectangle((px, y0 - 14, px + pw * 0.5, y0 + 4), fill=(190, 195, 200, 255))
        d.rectangle((px, y1 - 4, px + pw * 0.5, y1 + 14), fill=(190, 195, 200, 255))
    d.rounded_rectangle(box, 10, fill=(28, 30, 34, 255), outline=(70, 74, 80, 255), width=2)
    cy = (y0 + y1) / 2
    d.ellipse((x0 + 10, cy - 14, x0 + 38, cy + 14), fill=(16, 17, 20, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, ((x0 + x1) / 2, cy), label, font(int((y1 - y0) * 0.34), "Medium"), (210, 215, 220), a, anchor="mm")
    T.note(box, "dip:" + label, a)


def fan(img, xy, r, angle, a=1.0, col=CYAN):
    """Motor fan seen from the front: hub + 3 blades, rotated by angle (rad)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), outline=(90, 110, 120, 255), width=3)
    for j in range(3):
        t = angle + j * 2 * math.pi / 3
        pts = [(x, y)]
        for u in range(9):
            tt = t + (u / 8) * 0.9
            pts.append((x + r * 0.9 * math.cos(tt), y + r * 0.9 * math.sin(tt)))
        d.polygon(pts, fill=tuple(col) + (150,))
    d.ellipse((x - r * 0.16, y - r * 0.16, x + r * 0.16, y + r * 0.16), fill=(220, 230, 235, 255))
    paste_alpha(img, lay, (0, 0), a)


def lcd(img, box, text, a=1.0):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 8, fill=(18, 60, 30, 255), outline=(40, 120, 60, 255), width=4)
    d.rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), fill=(60, 140, 70, 255))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, ((x0 + x1) / 2, (y0 + y1) / 2), text, mono(int((y1 - y0) * 0.28)), (10, 30, 12), a, anchor="mm")


def code_panel(img, box, lines, lt, a=1.0, chars=None, title="AutoLight.ino", size=28, active=None):
    """Editor panel; `chars` = how many characters are typed so far (None: all)."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(8, 13, 16, 242), outline=(70, 96, 104, 255), width=2)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x0 + 20 + i * 26, y0 + 16, x0 + 34 + i * 26, y0 + 30), fill=c + (255,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x1 - 20, y0 + 23), title, font(22, "Medium"), MUTED, a, anchor="rm")
    f, lh = mono(size), size * 1.42
    left = 10 ** 9 if chars is None else int(chars)
    for i, ln in enumerate(lines):
        y = y0 + 58 + i * lh
        if active is not None and i == active:
            hl = T.light_layer(img)
            ImageDraw.Draw(hl).rectangle((x0 + 8, y - 5, x1 - 8, y + lh - 7), fill=AMBER + (60,))
            paste_alpha(img, hl, (0, 0), a)
        txt = ln[:max(0, left)]
        left -= len(ln)
        if not txt:
            if left < 0:
                break
            continue
        col = MUTED if txt.lstrip().startswith("//") else WHITE
        draw_text(img, (x0 + 26, y), txt, f, col, a, anchor="lt")
    T.note(box, "code:" + title, a)


def panel_h(n, size=28):
    return 58 + n * size * 1.42 + 20


def bits_panel(img, box, lt, a=1.0, rows=5, size=26):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 16, fill=(8, 18, 20, 235), outline=CYAN + (170,), width=2)
    paste_alpha(img, lay, (0, 0), a)
    f = mono(size)
    pat = "0100100001100101011011000110110001101111001000000101011101101111"
    n = int((x1 - x0 - 40) / f.getlength("0"))
    lh = (y1 - y0 - 30) / rows
    for r in range(rows):
        off = int(lt * 1.6 * (1 + r % 3)) + r * 7
        line = (pat[off % len(pat):] + pat)[:n]
        draw_text(img, (x0 + 20, y0 + 18 + r * lh), line, f, CYAN, a * (0.55 + 0.45 * (r % 2)), anchor="lt")
    T.note(box, "bits", a)


def flow_pulse(img, pts, lt, a=1.0, period=1.4, col=CYAN):
    if a > 0:
        T.wire_pulse(img, pts, lt, (lt % period) / period, col, a)


# ================================================================ geometry shared by many scenes
def geo_main():
    return place(0.62, 960, 560) if not vert() else place(0.72, 540, 640)


# ================================================================ 00 hook
HOOK = [("មនុស្សយន្ត", "Robot", "មនុស្សយន្ត"), ("អំពូលស្វ័យប្រវត្តិ", "Automatic light", "អំពូលភ្លើង"),
        ("ស្រោចទឹកស្វ័យប្រវត្តិ", "Auto watering", "ប្រព័ន្ធស្រោចទឹក")]


def scene_hook(img, lt, dur):
    v = vert()
    if not v:
        card(img, R_APPS_H, (170, 80, 1750, 970), lt, dur, 0.0, pop=False)
    else:
        card(img, R_APPS_V, (90, 170, 990, 1500), lt, dur, 0.0, pop=False)
    for i, (kh, en, ph) in enumerate(HOOK):
        xy = (S.W / 2 + (i - 1) * 520, 900) if not v else (S.W / 2, 1180 + i * 140)
        chip_at(img, kh, en, xy, lt, cue("hook", ph, dur), size=40)


# ================================================================ 01 title
def scene_title(img, lt, dur):
    v = vert()
    pl = place(0.55, 960, 420) if not v else place(0.72, 540, 720)
    draw_uno(img, pl, lt, 0.0)
    t_title = cue("title", "អាឌុយណូ អ៊ូណូ", dur)
    code_xy = (250, 300) if not v else (S.W / 2, 230)
    k_code = 1 - ease_io(seg(lt, t_title, t_title + 0.6))
    c = chip_at(img, "កូដ", "Code", code_xy, lt, 0.5, k_code, size=40)
    led = P(pl, "L")
    if c is not None:
        start = (code_xy[0] + c.width / 2 + 6, code_xy[1]) if not v else (code_xy[0], code_xy[1] + c.height / 2 + 6)
        mid = (led[0], start[1]) if not v else (start[0], led[1] - 120)
        pts = [start, mid, led] if not v else [start, mid, (led[0], led[1] - 120), led]
        flow_pulse(img, pts, lt, k_code)
    if lt > 1.2:
        glow(img, led, (1.0 if (lt * 1.6) % 2 < 1 else 0.0), r=9)
    ty = 820 if not v else 1240
    CT.blur_in(img, (S.W / 2, ty), "អាឌុយណូ អ៊ូណូ", font(96), WHITE, lt, t_title)
    CT.blur_in(img, (S.W / 2, ty + 105), "Arduino UNO", font(48, "Medium"), CYAN, lt, t_title + 0.2)


# ================================================================ 02 development board
PURPOSE = [("សរសេរកម្មវិធី", "Programming", "ការសរសេរកម្មវិធីបញ្ជា"), ("សិក្សាអេឡិចត្រូនិក", "Learn electronics", "ការសិក្សាអេឡិចត្រូនិក"),
           ("បង្កើតប្រព័ន្ធ", "Build systems", "ការបង្កើតប្រព័ន្ធ")]


def scene_board(img, lt, dur):
    v = vert()
    pl = place(0.56, 700, 600) if not v else place(0.66, 540, 780)
    draw_uno(img, pl)
    t0 = cue("board", "បន្ទះអភិវឌ្ឍន៍", dur)
    hxy = (960, 170) if not v else (540, 260)
    chip_at(img, "បន្ទះអភិវឌ្ឍន៍មីក្រូកុងត្រូល័រ", "Microcontroller Development Board", hxy, lt, t0, size=44)
    for i, (kh, en, ph) in enumerate(PURPOSE):
        xy = (1560, 420 + i * 180) if not v else (540, 1210 + i * 140)
        chip_at(img, kh, en, xy, lt, cue("board", ph, dur), size=38)


# ================================================================ 03 board = microcontroller + helper parts
HELPERS = [("reset", "ប៊ូតុងរីសិត", "Reset button"), ("usb", "រន្ធយូអេសប៊ី", "USB port"),
           ("xtal", "គ្រីស្តាល់", "16 MHz crystal"), ("reg", "ឧបករណ៍គ្រប់គ្រងតង់ស្យុង", "Voltage regulator"),
           ("jack", "រន្ធភ្លើង", "Power jack")]
HELP_XY_H = {"reset": (300, 210), "usb": (300, 390), "xtal": (300, 570), "reg": (300, 750), "jack": (300, 930)}
HELP_XY_V = {"reset": (270, 205), "xtal": (800, 205), "usb": (270, 1130), "reg": (270, 1290), "jack": (270, 1450)}


def scene_board_parts(img, lt, dur):
    v = vert()
    pl = geo_main()
    draw_uno(img, pl)
    t_mcu = cue("board_parts", "ដែលមានមីក្រូកុងត្រូល័រ", dur)
    mxy = (1560, 170) if not v else (800, 1200)
    callout(img, P(pl, "mcu"), mxy, "មីក្រូកុងត្រូល័រ", "Microcontroller", lt, t_mcu, size=36)
    t_h = cue("board_parts", "សមាសធាតុអេឡិចត្រូនិកជំនួយ", dur)
    for i, (k, kh, en) in enumerate(HELPERS):
        xy = (HELP_XY_V if v else HELP_XY_H)[k]
        callout(img, P(pl, k), xy, kh, en, lt, t_h + i * 0.35, size=30)


# ================================================================ 04 inside the ATmega328P
def mcu_geo():
    if not vert():
        return dict(pl=place(0.42, 420, 560), panel=(860, 190, 1820, 930), dip=(900, 220, 1780, 340),
                    cpu=(1130, 430, 1550, 590), mem=(910, 720, 1290, 880), io=(1390, 720, 1770, 880))
    return dict(pl=place(0.5, 540, 460), panel=(80, 780, 1000, 1610), dip=(120, 810, 960, 930),
                cpu=(330, 1010, 750, 1170), mem=(110, 1380, 510, 1560), io=(570, 1380, 970, 1560))


def scene_mcu(img, lt, dur):
    g = mcu_geo()
    pl = g["pl"]
    draw_uno(img, pl)
    t_name = cue("mcu", "អេធីមេហ្គា", dur)
    T.pin_ring(img, P(pl, "mcu"), lt, 0.2, r=30)
    k = ease_out(seg(lt, 0.4, 1.1))
    if k > 0:
        x0, y0, x1, y1 = g["panel"]
        mx, my = P(pl, "mcu")
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for corner in ((x0, y0), (x0, y1)) if not vert() else ((x0, y0), (x1, y0)):
            d.line(((mx, my), corner), fill=CYAN + (110,), width=2)
        d.rounded_rectangle(g["panel"], 22, fill=(10, 20, 24, 225), outline=CYAN + (160,), width=2)
        paste_alpha(img, lay, (0, 0), k)
    dip(img, g["dip"], "ATmega328P", ease_out(seg(lt, t_name, t_name + 0.5)))
    parts = [("cpu", "ស៊ីភីយូ", "CPU", "ស៊ីភីយូ"), ("mem", "អង្គចងចាំ", "Memory", "អង្គចងចាំ"),
             ("io", "ទទួល និងបញ្ជូន", "Input / Output", "ប្រព័ន្ធទទួល")]
    ts = {}
    for key, kh, en, ph in parts:
        ts[key] = cue("mcu", ph, dur)
        kb = ease_out(seg(lt, ts[key], ts[key] + 0.5))
        T.block(img, g[key], kh, en, kb, AMBER if key == "cpu" else CYAN, glow=0.4 if key == "cpu" else 0.0, size=36)
    c = g["cpu"]
    for key in ("mem", "io"):
        b = g[key]
        ka = ease_out(seg(lt, ts[key] + 0.3, ts[key] + 0.8))
        if ka > 0:
            flow_pulse(img, [((c[0] + c[2]) / 2, c[3]), ((b[0] + b[2]) / 2, b[1])], lt, ka)
    heading(img, "ខួរក្បាលរបស់បន្ទះ", "The brain of the board", lt)


# ================================================================ 05 specs
def _tile(img, box, big, kh, en, a, col=CYAN, bar=None):
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(12, 24, 28, 235), outline=tuple(col) + (220,), width=3)
    if bar is not None:
        bw = (x1 - x0 - 60) * bar
        d.rounded_rectangle((x0 + 30, y1 - 44, x0 + 30 + max(10, bw), y1 - 26), 8, fill=tuple(col) + (255,))
    paste_alpha(img, lay, (0, 0), a)
    h = y1 - y0
    cx = (x0 + x1) / 2
    draw_text(img, (cx, y0 + h * 0.30), big, font(int(min(70, h * 0.3)), "Medium"), col, a, anchor="mm")
    draw_text(img, (cx, y0 + h * 0.58), kh, font(34), WHITE, a, anchor="mm")
    draw_text(img, (cx, y0 + h * 0.58 + 40), en, font(22, "Medium"), MUTED, a, anchor="mm")
    T.note(box, "tile:" + big, a)


SPECS = [("8-bit", "អង្គដំណើរការ", "Processor", "ប្រាំបី ប៊ីត", None),
         ("16 MHz", "ប្រេកង់នាឡិកា", "Clock speed", "ដប់ប្រាំមួយ", None),
         ("Flash 32 KB", "ផ្ទុកកម្មវិធី", "Stores the program", "អង្គចងចាំហ្វ្លាស", 1.0),
         ("SRAM 2 KB", "ទិន្នន័យបណ្ដោះអាសន្ន", "Temporary data", "អេសរ៉េម", 2 / 32),
         ("EEPROM 1 KB", "មិនបាត់ពេលផ្ដាច់ភ្លើង", "Kept when power is off", "អ៊ីអ៊ីប្រូម", 1 / 32)]


def spec_boxes():
    if not vert():
        return [(260, 190, 900, 460), (1020, 190, 1660, 460), (150, 520, 650, 900), (710, 520, 1210, 900),
                (1270, 520, 1770, 900)]
    return [(110, 220, 520, 490), (560, 220, 970, 490), (110, 530, 970, 860), (110, 900, 970, 1230),
            (110, 1270, 970, 1600)]


def scene_specs(img, lt, dur):
    for box, (big, kh, en, ph, bar) in zip(spec_boxes(), SPECS):
        t0 = cue("specs", ph, dur)
        k = ease_out(seg(lt, t0, t0 + 0.5))
        grow = None if bar is None else bar * ease_out(seg(lt, t0 + 0.3, t0 + 1.2))
        _tile(img, box, big, kh, en, k, AMBER if bar is None else CYAN, grow)
        if big == "16 MHz" and k > 0:          # ticking clock trace under the number
            x0, y0, x1, y1 = box
            pts, n = [], 40
            for i in range(n + 1):
                u = i / n
                hi = ((u * 8 - lt * 2) % 1.0) < 0.5
                pts.append((x0 + 40 + (x1 - x0 - 80) * u, y1 - 28 - (14 if hi else 0)))
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).line(pts, fill=AMBER + (200,), width=2)
            paste_alpha(img, lay, (0, 0), k)
    heading(img, "ATmega328P", "Specs", lt)


# ================================================================ 06 pins
def scene_pins(img, lt, dur):
    v = vert()
    pl = place(0.62, 960, 600) if not v else place(0.72, 540, 760)
    draw_uno(img, pl)
    t_pin = cue("pins", "ព្រិន", dur)
    t_14 = cue("pins", "ដប់បួន", dur)
    a13, a0 = dpin(pl, 13), dpin(pl, 0)
    k = ease_out(seg(lt, t_pin, t_pin + 0.6))
    if k > 0:
        y = a13[1] - 34
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.line(((a13[0] - 14, y), (a13[0] - 14 + (a0[0] - a13[0] + 28) * k, y)), fill=CYAN + (255,), width=4)
        T.bloom(img, lay, 6, 0.8)
        paste_alpha(img, lay, (0, 0), 1)
        chip_at(img, "ព្រិន", "Pin", ((a13[0] + a0[0]) / 2, y - 70), lt, t_pin, size=40)
    for n in range(14):
        T.pin_ring(img, dpin(pl, n), lt, t_14 + n * 0.09, r=10)
    xy = (1650, 620) if not v else (540, 1330)
    chip_at(img, "ជើងឌីជីថល ១៤", "Digital I/O · pins 0–13", xy, lt, t_14 + 0.4, size=40)


# ================================================================ 07 digital signal HIGH / LOW
def scene_digital(img, lt, dur):
    v = vert()
    box = (200, 250, 1450, 820) if not v else (90, 330, 990, 1150)
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 20, fill=(8, 16, 18, 235), outline=(70, 90, 90, 255), width=3)
    hi_y, lo_y = y0 + (y1 - y0) * 0.28, y0 + (y1 - y0) * 0.75
    for yy in (hi_y, lo_y):
        for xx in range(int(x0 + 30), int(x1 - 30), 24):
            d.line(((xx, yy), (xx + 12, yy)), fill=(90, 110, 110, 200), width=2)
    paste_alpha(img, lay, (0, 0), 1)
    prog = clamp01(lt / max(dur * 0.6, 1))
    pts, n = [], 400
    for i in range(int(n * prog) + 1):
        u = i / n
        hi = (u * 4) % 1.0 < 0.5
        pts.append((x0 + 40 + (x1 - x0 - 80) * u, hi_y if hi else lo_y))
    if len(pts) > 1:
        T._glow_line(img, pts, GREEN, 5, 1.0)
    t_hi, t_lo = cue("digital", "ហាយ", dur), cue("digital", "ឡូ", dur)
    t_bits = cue("digital", "មួយ និង", dur)
    seg_w = (x1 - x0 - 80) / 8
    for j in range(8):
        kb = ease_out(seg(lt, t_bits + j * 0.08, t_bits + j * 0.08 + 0.3))
        if kb > 0:
            draw_text(img, (x0 + 40 + seg_w * (j + 0.5), (hi_y if j % 2 == 0 else lo_y) - 40), "1" if j % 2 == 0 else "0",
                      mono(40), AMBER, kb, anchor="mm")
    if not v:
        chip_at(img, "ហាយ", "HIGH = 1 · 5 V", (1660, hi_y), lt, t_hi, size=40)
        chip_at(img, "ឡូ", "LOW = 0 · 0 V", (1660, lo_y), lt, t_lo, size=40)
    else:
        chip_at(img, "ហាយ", "HIGH = 1 · 5 V", (290, 1300), lt, t_hi, size=40)
        chip_at(img, "ឡូ", "LOW = 0 · 0 V", (790, 1300), lt, t_lo, size=40)
    heading(img, "សញ្ញាឌីជីថល", "Digital signal", lt)


# ================================================================ 08 button -> LED (user reference image)
def scene_button_led(img, lt, dur):
    v = vert()
    t_in = cue("button_led", "ការបញ្ចូល", dur)
    t_out = cue("button_led", "ការបញ្ចេញ", dur)
    t_on = cue("button_led", "ភ្លឺ", dur)
    if not v:
        box = (210, 150, 1710, 994)
        card(img, R_IO_H, box, lt, dur, zoom=(1.0, 1.0))
        chip_at(img, "ការបញ្ចូលឌីជីថល", "Digital Input", (card_pt(R_IO_H, box, (240, 0))[0], 130), lt, t_in, size=36)
        chip_at(img, "ការបញ្ចេញឌីជីថល", "Digital Output", (card_pt(R_IO_H, box, (1480, 0))[0], 130), lt, t_out, size=36)
        T.pin_ring(img, card_pt(R_IO_H, box, (150, 498)), lt, t_in + 0.3, col=AMBER, r=40)
        T.pin_ring(img, card_pt(R_IO_H, box, (1474, 468)), lt, t_on, col=RED, r=46)
    else:
        box = (217, 190, 864, 1340)
        card(img, R_IO_V, box, lt, dur, zoom=(1.0, 1.0))
        chip_at(img, "ការបញ្ចូលឌីជីថល", "Digital Input", (300, 1450), lt, t_in, size=34)
        chip_at(img, "ការបញ្ចេញឌីជីថល", "Digital Output", (780, 1450), lt, t_out, size=34)
        T.pin_ring(img, card_pt(R_IO_V, box, (153, 1296)), lt, t_in + 0.3, col=AMBER, r=32)
        T.pin_ring(img, card_pt(R_IO_V, box, (808, 1282)), lt, t_on, col=RED, r=36)


# ================================================================ 09 analog pins
def sine_box(img, box, lt, a=1.0, col=GREEN, period=3.0, dot=True):
    """Box with a sine trace; returns the current value 0..1 (the dot at the right end)."""
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 18, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)
    amp, mid = (y1 - y0) * 0.32, (y0 + y1) / 2
    pts = []
    for i in range(160):
        u = i / 159
        ph = (u * 1.2 - lt / period)
        pts.append((x0 + 24 + (x1 - x0 - 48) * u, mid - amp * math.sin(2 * math.pi * ph)))
    T._glow_line(img, pts, col, 4, a)
    val = 0.5 + 0.5 * math.sin(2 * math.pi * (1.2 - lt / period))
    if dot:
        glow(img, pts[-1], a, col, r=8, strength=1.2)
    return val


def scene_analog(img, lt, dur):
    v = vert()
    pl = place(0.62, 1060, 520) if not v else place(0.72, 540, 560)
    draw_uno(img, pl)
    t0 = cue("analog", "អេសូន្យ", dur)
    for i in range(6):
        T.pin_ring(img, apin(pl, i), lt, t0 + i * 0.12, col=AMBER, r=10)
    xy = (apin(pl, 0)[0] + apin(pl, 5)[0]) / 2, apin(pl, 0)[1] + (130 if not v else 150)
    chip_at(img, "ជើងអាណាឡូក ៦", "Analog Input · A0–A5", xy, lt, t0 + 0.3, size=38)
    t1 = cue("analog", "វាស់តង់ស្យុង", dur)
    k = ease_out(seg(lt, t1, t1 + 0.6))
    if k > 0:
        box = (80, 400, 560, 700) if not v else (140, 1170, 940, 1440)
        sine_box(img, box, lt, k)
        cxy = ((box[0] + box[2]) / 2, box[3] + 60) if not v else (540, 1520)
        chip_at(img, "តង់ស្យុងប្រែប្រួល", "Varying voltage", cxy, lt, t1 + 0.3, size=34)
    heading(img, "សញ្ញាអាណាឡូក", "Analog input", lt)


# ================================================================ 10 ADC
def adc_geo():
    if not vert():
        return dict(scope=(100, 300, 620, 620), frame=(720, 250, 1200, 680), adc=(780, 330, 1140, 600),
                    num=(1300, 300, 1820, 620), cap_y=(720, 740, 720))
    return dict(scope=(190, 240, 890, 520), frame=(230, 690, 850, 1010), adc=(290, 770, 790, 960),
                num=(190, 1170, 890, 1430), cap_y=(570, 1060, 1480))


def adc_flow(img, lt, dur, t_adc, t_num, a=1.0):
    g = adc_geo()
    v = vert()
    val = sine_box(img, g["scope"], lt, a)
    s = g["scope"]
    cy = g["cap_y"]
    caption(img, ((s[0] + s[2]) / 2, cy[0]), "តង់ស្យុងអាណាឡូក", "Analog voltage", a)
    ka = ease_out(seg(lt, t_adc, t_adc + 0.5)) * a
    if ka > 0:
        f = g["frame"]
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(f, 20, outline=MUTED + (160,), width=2)
        paste_alpha(img, lay, (0, 0), ka)
        draw_text(img, (f[0] + 20, f[1] + 22), "ATmega328P", font(22, "Medium"), MUTED, ka, anchor="lm")
        T.block(img, g["adc"], "ADC", "Analog → Digital", ka, AMBER, glow=0.3 + 0.3 * math.sin(lt * 4) ** 2, size=46)
        caption(img, ((f[0] + f[2]) / 2, cy[1]), "ឧបករណ៍បម្លែង", "Analog-to-Digital Converter", ka)
        p0 = (s[2] + 8, (s[1] + s[3]) / 2) if not v else ((s[0] + s[2]) / 2, s[3] + 90)
        p1 = (g["adc"][0] - 8, p0[1]) if not v else (p0[0], g["adc"][1] - 8)
        flow_pulse(img, [p0, p1], lt, ka, col=GREEN)
    kn = ease_out(seg(lt, t_num, t_num + 0.5)) * a
    if kn > 0:
        n = g["num"]
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(n, 18, fill=(8, 14, 18, 240), outline=CYAN + (200,), width=3)
        paste_alpha(img, lay, (0, 0), kn)
        draw_text(img, ((n[0] + n[2]) / 2, (n[1] + n[3]) / 2), f"{round(val * 1023):4d}", mono(110), CYAN, kn, anchor="mm")
        caption(img, ((n[0] + n[2]) / 2, cy[2]), "តម្លៃលេខ", "0 – 1023", kn)
        b = g["adc"]
        p0 = (b[2] + 8, (b[1] + b[3]) / 2) if not v else ((b[0] + b[2]) / 2, g["frame"][3] + 90)
        p1 = (n[0] - 8, p0[1]) if not v else (p0[0], n[1] - 8)
        flow_pulse(img, [p0, p1], lt, kn)


def scene_adc(img, lt, dur):
    adc_flow(img, lt, dur, cue("adc", "ឧបករណ៍បម្លែង", dur), cue("adc", "តម្លៃលេខ", dur))
    heading(img, "អេឌីស៊ី", "ADC", lt)


# ================================================================ 11 0..1023 <-> 0..5 V
def scene_adc_scale(img, lt, dur):
    v = vert()
    x0, x1 = (260, 1660) if not v else (130, 950)
    yv, yn = (420, 680) if not v else (640, 960)
    t1 = cue("adc_scale", "តម្លៃ សូន្យ", dur)
    t2 = cue("adc_scale", "ហើយតម្លៃ", dur)
    p = 0.5 - 0.5 * ease_io(seg(lt, t1 - 0.3, t1 + 0.6))
    p += ease_io(seg(lt, t2 + 0.2, t2 + 1.6))
    if lt > t2 + 2.4:
        p = 1 - 0.5 * ease_io(seg(lt, t2 + 2.4, t2 + 3.6))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for y in (yv, yn):
        d.line(((x0, y), (x1, y)), fill=(140, 160, 165, 255), width=4)
        for i in range(11):
            x = x0 + (x1 - x0) * i / 10
            d.line(((x, y - 12), (x, y + 12)), fill=(140, 160, 165, 255), width=3)
    px = x0 + (x1 - x0) * p
    d.line(((px, yv), (px, yn)), fill=AMBER + (255,), width=4)
    paste_alpha(img, lay, (0, 0), 1)
    glow(img, (px, yv), 1, AMBER, 10, 1.0)
    glow(img, (px, yn), 1, CYAN, 10, 1.0)
    f = mono(34)
    for x, txt in ((x0, "0 V"), (x1, "5 V")):
        draw_text(img, (x, yv - 50), txt, f, WHITE, 1, anchor="mm")
    for x, txt in ((x0, "0"), (x1, "1023")):
        draw_text(img, (x, yn + 50), txt, f, WHITE, 1, anchor="mm")
    caption(img, ((x0 + x1) / 2, yv - 120), "តង់ស្យុង", "Voltage", 1)
    caption(img, ((x0 + x1) / 2, yn + 110), "តម្លៃលេខ", "Value", 1)
    ry = 900 if not v else 1350
    draw_text(img, (S.W / 2, ry), f"{p * 5:.2f} V  →  {round(p * 1023)}", mono(64), AMBER, 1, anchor="mm")
    T.note((S.W / 2 - 330, ry - 40, S.W / 2 + 330, ry + 40), "readout", 1)
    heading(img, "តង់ស្យុងយោង ៥ វ៉ុល", "5 V reference", lt)


# ================================================================ 12 analog sensors
SENS = [("ពន្លឺ", "Light", "ពន្លឺ"), ("សីតុណ្ហភាព", "Temperature", "សីតុណ្ហភាព"), ("សំណើមដី", "Soil moisture", "សំណើមដី")]


def scene_sensors(img, lt, dur):
    v = vert()
    if not v:
        pl = place(0.5, 1440, 520)
        tiles = [(250 + i * 300, 420) for i in range(3)]
        th, chip_y, bus_y = 300, 680, 900
    else:
        pl = place(0.72, 540, 560)
        tiles = [(220 + i * 320, 1220) for i in range(3)]
        th, chip_y, bus_y = 300, 1460, None
    draw_uno(img, pl)
    for i, ((kh, en, ph), (cx, cy)) in enumerate(zip(SENS, tiles)):
        t0 = cue("sensors", ph, dur)
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        T.part(img, TILES[i], cx, cy, th, lt, t0, max_scale=1.0)
        pin = apin(pl, i)
        if not v:
            yb = bus_y - i * 30
            pts = [(cx, cy + th / 2 + 4), (cx, yb), (pin[0], yb), pin]
        else:
            yb = pin[1] + 80 + i * 30
            pts = [(cx, cy - th / 2 - 4), (cx, yb), (pin[0], yb), pin]
        flow_pulse(img, pts, lt + i * 0.4, k, col=(AMBER, GREEN, CYAN)[i])
        chip_at(img, kh, en, (cx, chip_y), lt, t0 + 0.2, size=32)
    heading(img, "ឧបករណ៍ចាប់សញ្ញា", "Analog sensors", lt)


# ================================================================ 13 PWM pins
def scene_pwm(img, lt, dur):
    v = vert()
    pl = place(0.62, 900, 600) if not v else place(0.72, 540, 640)
    draw_uno(img, pl)
    t0 = cue("pwm", "ប្រាំមួយ ជើង", dur)
    for j, n in enumerate(PWM):
        T.pin_ring(img, dpin(pl, n), lt, t0 + j * 0.15, col=AMBER, r=12)
    t1 = cue("pwm", "ភីដាប់បលយូអឹម", dur)
    xy = (S.W / 2, 1100) if v else (1650, 330)
    chip_at(img, "ជើង ~3 · 5 · 6 · 9 · 10 · 11", "PWM pins", xy if v else (1650, 760), lt, t0 + 0.5, size=32)
    chip_at(img, "ភីដាប់បលយូអឹម", "Pulse Width Modulation", (S.W / 2, 1240) if v else (1650, 330), lt, t1, size=36)
    t2 = cue("pwm", "ប្ដូរស្ថានភាព", dur)
    k = ease_out(seg(lt, t2, t2 + 0.5))
    if k > 0:
        T.scope(img, (140, 1340, 940, 1580) if v else (1450, 440, 1850, 640), lt, "square", k, AMBER, period=0.5)
    heading(img, "ភីដាប់បលយូអឹម", "PWM", lt)


# ================================================================ 14 duty cycle -> LED brightness / motor speed
def duty(lt):
    return 0.1 + 0.8 * (0.5 - 0.5 * math.cos(2 * math.pi * lt / 6.0))


def scene_pwm_duty(img, lt, dur):
    v = vert()
    dd = duty(lt)
    box = (120, 250, 1080, 700) if not v else (90, 260, 990, 700)
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 18, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
    paste_alpha(img, lay, (0, 0), 1)
    hi, lo, per = y0 + 110, y1 - 70, (x1 - x0 - 60) / 4
    pts = []
    for c in range(4):
        xs = x0 + 30 + c * per
        pts += [(xs, lo), (xs, hi), (xs + per * dd, hi), (xs + per * dd, lo), (xs + per, lo)]
    T._glow_line(img, pts, AMBER, 5, 1)
    draw_text(img, ((x0 + x1) / 2, y0 + 50), f"HIGH {round(dd * 100):d}%", mono(40), AMBER, 1, anchor="mm")
    T.note((x0 + 200, y0 + 20, x1 - 200, y0 + 80), "duty", 1)
    t_led = cue("pwm_duty", "កម្រិតពន្លឺ", dur)
    t_mot = cue("pwm_duty", "ល្បឿនរបស់ម៉ូទ័រ", dur)
    t_drv = cue("pwm_duty", "សៀគ្វីបញ្ជាម៉ូទ័រ", dur)
    lx, ly = (1330, 430) if not v else (300, 1000)
    mx, my = (1680, 430) if not v else (780, 1000)
    kl = ease_out(seg(lt, t_led, t_led + 0.5))
    if kl > 0:
        T.part(img, LED, lx, ly, 300, lt, t_led, key_white=True)
        glow(img, (lx, ly - 70), kl * dd, (255, 50, 50), 42, 3.2)
        chip_at(img, "កម្រិតពន្លឺ", "LED brightness", (lx, ly + 230), lt, t_led + 0.2, size=34)
    km = ease_out(seg(lt, t_mot, t_mot + 0.5))
    if km > 0:
        ang = 0.0
        steps = int(lt * 30)
        for i in range(0, steps, 3):            # integrate speed so the fan never jumps
            ang += duty(i / 30) * 0.9
        fan(img, (mx, my), 120, ang, km)
        chip_at(img, "ល្បឿនរបស់ម៉ូទ័រ", "Motor speed", (mx, my + 230), lt, t_mot + 0.2, size=34)
        chip_at(img, "+ សៀគ្វីបញ្ជាម៉ូទ័រ", "+ motor driver", (mx, my + 360), lt, t_drv, size=28)
    heading(img, "ពេលវេលា ហាយ", "Duty cycle", lt)


# ================================================================ 15-16 power
def scene_power(img, lt, dur):
    v = vert()
    pl = geo_main()
    draw_uno(img, pl)
    t_on = cue("power", "ថាមពលអគ្គិសនី", dur)
    glow(img, P(pl, "on"), ease_out(seg(lt, t_on, t_on + 0.3)), GREEN, 10)
    t5 = cue("power", "ប្រាំ វ៉ុល", dur)
    a5 = P(pl, "5V")
    callout(img, a5, (a5[0] + 330, a5[1] + 120) if not v else (a5[0], a5[1] + 230), "៥ វ៉ុល", "5 V operating voltage",
            lt, t5, size=38)
    heading(img, "ថាមពល", "Power", lt)


def scene_power_in(img, lt, dur):
    v = vert()
    pl = geo_main()
    draw_uno(img, pl)
    xy = {"usb": (300, 400), "jack": (300, 900), "reg": (300, 650)} if not v else \
        {"usb": (540, 1130), "jack": (300, 1300), "reg": (780, 1300)}
    items = [("usb", "រន្ធយូអេសប៊ី", "USB", "យូអេសប៊ី"), ("jack", "រន្ធភ្លើង", "Power Jack · 7–12 V", "ប្រាំពីរ ទៅ"),
             ("reg", "ឧបករណ៍គ្រប់គ្រងតង់ស្យុង", "Voltage Regulator", "ឧបករណ៍គ្រប់គ្រង")]
    for key, kh, en, ph in items:
        callout(img, P(pl, key), xy[key], kh, en, lt, cue("power_in", ph, dur), size=32)
    t_reg = cue("power_in", "ឧបករណ៍គ្រប់គ្រង", dur)
    k = ease_out(seg(lt, t_reg + 0.8, t_reg + 1.3))
    if k > 0:
        flow_pulse(img, [P(pl, "jack"), P(pl, "reg"), P(pl, "mcu")], lt, k, col=GREEN)
    glow(img, P(pl, "on"), 1, GREEN, 10)
    heading(img, "ប្រភពថាមពល", "Power input", lt)


# ================================================================ 17-18 Input -> Processing -> Output
IPO = [("ការបញ្ចូល", "Input"), ("ការដំណើរការ", "Processing"), ("ការបញ្ចេញ", "Output")]


def ipo_geo():
    if not vert():
        blocks = [(140, 300, 620, 480), (720, 300, 1200, 480), (1300, 300, 1780, 480)]
        icons = [[(260, 700), (380, 700), (500, 700)], [(960, 700)], [(1420, 700), (1560, 700), (1690, 700)]]
        return blocks, icons
    blocks = [(80, 280, 520, 480), (80, 790, 520, 990), (80, 1300, 520, 1500)]
    icons = [[(640, 380), (790, 380), (940, 380)], [(780, 890)], [(640, 1400), (790, 1400), (940, 1400)]]
    return blocks, icons


def ipo_scene(img, lt, dur, appear, active, lit):
    """appear: start time per block; active: index glowing now; lit: output icon k (LED, motor, LCD)."""
    blocks, icons = ipo_geo()
    v = vert()
    for i, ((kh, en), b) in enumerate(zip(IPO, blocks)):
        k = ease_out(seg(lt, appear[i], appear[i] + 0.5))
        on = i == active
        T.block(img, b, kh, en, k, AMBER if on else CYAN, glow=0.7 if on else 0.0, size=40)
        if i < 2 and k > 0:
            nb = blocks[i + 1]
            p0 = (b[2] + 10, (b[1] + b[3]) / 2) if not v else ((b[0] + b[2]) / 2, b[3] + 10)
            p1 = (nb[0] - 10, p0[1]) if not v else (p0[0], nb[1] - 10)
            ka = ease_out(seg(lt, appear[i + 1], appear[i + 1] + 0.5))
            T.arrow(img, p0, p1, ka, MUTED, 4, 16)
            if ka > 0 and active is not None and active > i:
                flow_pulse(img, [p0, p1], lt, ka, period=1.0)
        if k <= 0:
            continue
        if i == 0:
            for (x, y), src in zip(icons[0], (LDR, TEMP, SWITCH)):
                T.part(img, src, x, y, 165, lt, appear[0] + 0.2)
        elif i == 1:
            dip(img, (icons[1][0][0] - 150, icons[1][0][1] - 45, icons[1][0][0] + 150, icons[1][0][1] + 45),
                "ATmega328P", k)
        else:
            (x0, y0), (x1, y1), (x2, y2) = icons[2]
            T.part(img, LED, x0, y0, 170, lt, appear[2] + 0.2, key_white=True)
            glow(img, (x0, y0 - 40), lit[0], (255, 50, 50), 26, 2.6)
            fan(img, (x1, y1), 50, lt * 6 * lit[1], k)
            lcd(img, (x2 - 62, y2 - 34, x2 + 62, y2 + 34), "HI!" if lit[2] > 0.5 else "", k)


def scene_ipo(img, lt, dur):
    t0 = cue("ipo", "បីដំណាក់កាល", dur)
    t = [min(t0 + 0.4 * i, cue("ipo", ph, dur)) for i, ph in enumerate(("ការបញ្ចូល", "ការដំណើរការ", "និងការបញ្ចេញ"))]
    t1 = cue("ipo", "ដំណាក់កាលទីមួយ", dur)
    ipo_scene(img, lt, dur, t, 0 if lt > t1 else None, (0, 0, 0))
    heading(img, "បីដំណាក់កាល", "3 stages", lt)


def scene_ipo_proc(img, lt, dur):
    t3 = cue("ipo_proc", "ដំណាក់កាលទីបី", dur)
    lit = tuple(1.0 if lt > cue("ipo_proc", ph, dur) else 0.0 for ph in ("បើកអំពូលភ្លើង", "បង្វិលម៉ូទ័រ", "បង្ហាញព័ត៌មាន"))
    ipo_scene(img, lt, dur, (-9, -9, -9), 1 if lt < t3 else 2, lit)
    heading(img, "បីដំណាក់កាល", "3 stages", lt)


# ================================================================ 19-21 automatic light example
def rig_geo():
    """Auto-light circuit: LDR -> A0, pin 13 -> resistor -> LED. Wires as canvas polylines."""
    if not vert():
        pl = place(0.5, 760, 560)
        p13, a0 = dpin(pl, 13), apin(pl, 0)
        return dict(pl=pl, ldr=(1450, 770), led=(1560, 430), res=(1250, 230),
                    w_ldr=[(1450, 880), (1450, 930), (a0[0], 930), a0],
                    w_led=[p13, (p13[0], 230), (1170, 230)], w_led2=[(1330, 230), (1700, 230), (1700, 610), (1570, 610)],
                    chip_ldr=(1450, 1005), chip_led=(1250, 120))
    pl = place(0.66, 540, 600)
    p13, a0 = dpin(pl, 13), apin(pl, 0)
    return dict(pl=pl, ldr=(780, 1250), led=(300, 1300), res=(300, 1060),
                w_ldr=[(780, 1140), (780, 1000), (a0[0], 1000), a0],
                w_led=[p13, (p13[0], 220), (50, 220), (50, 1060), (220, 1060)],
                w_led2=[(380, 1060), (470, 1060), (470, 1475), (310, 1475)],
                chip_ldr=(780, 1420), chip_led=(300, 1560))


def draw_rig(img, lt, t_ldr=-9.0, t_led=-9.0, led_k=0.0, a=1.0):
    g = rig_geo()
    draw_uno(img, g["pl"], a=a)
    if lt > t_ldr:
        k = ease_out(seg(lt, t_ldr, t_ldr + 0.5)) * a
        T.wire_pulse(img, g["w_ldr"], lt, (lt % 1.4) / 1.4, AMBER, k)
        x, y = g["ldr"]
        T.part(img, LDR, x, y, 260, lt, t_ldr, a)
    if lt > t_led:
        k = ease_out(seg(lt, t_led, t_led + 0.5)) * a
        kp = (lt % 1.2) / 1.2 if led_k > 0 else -1
        T.wire_pulse(img, g["w_led"], lt, kp, CYAN, k)
        T.wire_pulse(img, g["w_led2"], lt, kp, CYAN, k)
        rx, ry = g["res"]
        T.part(img, RES, rx, ry, 95, lt, t_led, a, key_white=True, shadow=False)
        x, y = g["led"]
        T.part(img, LED, x, y, 300, lt, t_led + 0.2, a, key_white=True)
        glow(img, (x, y - 70), led_k * a, (255, 50, 50), 44, 3.0)
    return g


def scene_example(img, lt, dur):
    t_ldr = cue("example", "ឧបករណ៍ចាប់សញ្ញាពន្លឺ", dur)
    t_led = cue("example", "អិលអ៊ីឌី", dur)
    g = draw_rig(img, lt, t_ldr, t_led)
    chip_at(img, "ឧបករណ៍ចាប់សញ្ញាពន្លឺ", "Light sensor → A0", g["chip_ldr"], lt, t_ldr + 0.3, size=30)
    chip_at(img, "អិលអ៊ីឌី + រេស៊ីស្ទ័រ", "LED + resistor → pin 13", g["chip_led"], lt, t_led + 0.4, size=30)
    heading(img, "អំពូលបំភ្លឺស្វ័យប្រវត្តិ", "Automatic light", lt)


CODE = ["// Automatic light", "void setup() {", "  pinMode(13, OUTPUT);", "}", "", "void loop() {",
        "  int light = analogRead(A0);", "  if (light < 400) {", "    digitalWrite(13, HIGH);", "  } else {",
        "    digitalWrite(13, LOW);", "  }", "}"]


def light_level(lt):
    return 600 + 330 * math.sin(lt * 0.9)


def scene_threshold(img, lt, dur):
    v = vert()
    box = (120, 220, 1080, 780) if not v else (90, 250, 990, 760)
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 18, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
    paste_alpha(img, lay, (0, 0), 1)
    ymap = lambda val: y1 - 30 - (y1 - y0 - 60) * val / 1023
    pts = [(x0 + 30 + (x1 - x0 - 60) * i / 199, ymap(light_level(lt - 6 + 6 * i / 199))) for i in range(200)]
    T._glow_line(img, pts, AMBER, 4, 1)
    glow(img, pts[-1], 1, AMBER, 8, 1.2)
    t_th = cue("threshold", "ធ្រេសហូល", dur)
    k = ease_out(seg(lt, t_th, t_th + 0.6))
    if k > 0:
        y = ymap(400)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for xx in range(int(x0 + 30), int(x0 + 30 + (x1 - x0 - 60) * k), 26):
            d.line(((xx, y), (xx + 14, y)), fill=RED + (255,), width=4)
        paste_alpha(img, lay, (0, 0), 1)
        chip_at(img, "ធ្រេសហូល", "Threshold = 400", (x0 + 220, y + 70), lt, t_th + 0.3, size=30)
    caption(img, ((x0 + x1) / 2, y0 + 40), "តម្លៃពន្លឺ", "Light value (A0)", 1, size=30)
    cb = (1160, 250, 1830, 250 + panel_h(len(CODE), 24)) if not v else (90, 840, 990, 840 + panel_h(len(CODE), 26))
    t_read = cue("threshold", "អានទិន្នន័យ", dur)
    active = 6 if lt < t_th else 7
    code_panel(img, cb, CODE, lt, ease_out(seg(lt, t_read - 0.3, t_read + 0.3)), size=24 if not v else 26,
               active=active)
    heading(img, "ប្រៀបធៀប", "Compare", lt)


def scene_dark_light(img, lt, dur):
    v = vert()
    t_b = cue("dark_light", "ប៉ុន្តែប្រសិនបើ", dur)
    dark = lt < t_b
    g = draw_rig(img, lt, led_k=1.0 if dark else 0.0)
    kd = 1 - ease_io(seg(lt, t_b - 0.2, t_b + 0.4))
    if kd > 0:      # night: dim the bench, keep the LED glow on top
        ov = Image.new("RGBA", img.size, (0, 4, 20, int(150 * kd)))
        img.alpha_composite(ov)
        x, y = g["led"]
        glow(img, (x, y - 70), kd, (255, 50, 50), 44, 3.0)
    else:
        x, y = g["ldr"]
        glow(img, (x, y - 150), ease_out(seg(lt, t_b, t_b + 0.6)) * 0.8, (255, 220, 120), 22, 2.4)
    xy = (S.W / 2, 140) if not v else (S.W / 2, 1560)
    if dark:
        chip_at(img, "ងងឹត → បើកអំពូល", "Dark → LED ON", xy, lt, 0.4, size=40)
    else:
        chip_at(img, "ពន្លឺគ្រប់គ្រាន់ → បិទអំពូល", "Bright → LED OFF", xy, lt, t_b + 0.2, size=40)


# ================================================================ 22-24 programming
def scene_program(img, lt, dur):
    v = vert()
    t_ide = cue("program", "អាឌុយណូ អាយឌីអ៊ី", dur)
    t_c = cue("program", "ភាសា ស៊ី", dur)
    cb = (100, 180, 1100, 180 + panel_h(len(CODE), 30)) if not v else (60, 260, 1020, 260 + panel_h(len(CODE), 30))
    total = sum(len(x) for x in CODE)
    chars = total * clamp01((lt - t_ide) / max(dur - t_ide - 1.0, 1.0))
    code_panel(img, cb, CODE, lt, ease_out(seg(lt, t_ide - 0.4, t_ide + 0.2)), chars=chars, size=30)
    chip_at(img, "អាឌុយណូ អាយឌីអ៊ី", "Arduino IDE", (1480, 400) if not v else (300, 1250), lt, t_ide, size=40)
    chip_at(img, "ភាសា ស៊ី / ស៊ីផ្លាសផ្លាស", "C / C++", (1480, 620) if not v else (780, 1250), lt, t_c, size=40)
    q = cue("program", "យើងត្រូវសរសេរ", dur)
    kb = 1 - ease_io(seg(lt, t_ide - 0.5, t_ide))
    if kb > 0:
        pl = place(0.55, 960, 560) if not v else place(0.7, 540, 760)
        draw_uno(img, pl, a=kb)
        glow(img, P(pl, "L"), kb if (lt * 1.5) % 2 < 1 else 0, r=9)
    chip_at(img, "?", None, (S.W / 2, 160 if not v else 300), lt, 0.3, 1 - ease_io(seg(lt, q - 0.4, q)), size=60)
    if lt < t_ide:
        chip_at(img, "សេចក្ដីណែនាំ", "Instructions", (S.W / 2, 160 if not vert() else 300), lt, q, size=48)


def compile_geo():
    if not vert():
        return dict(code=(70, 330, 540, 330 + panel_h(6, 20)), comp=(620, 400, 940, 560), bits=(1020, 330, 1440, 630),
                    pl=place(0.27, 1680, 480), flash=(1680, 720))
    return dict(code=(140, 220, 940, 220 + panel_h(6, 26)), comp=(340, 600, 740, 760), bits=(140, 850, 940, 1110),
                pl=place(0.42, 540, 1405), flash=(780, 1545))


def scene_compile(img, lt, dur):
    g = compile_geo()
    v = vert()
    t_comp = cue("compile", "កុំផាយល័រ", dur)
    t_bits = cue("compile", "ភាសាម៉ាស៊ីន", dur)
    t_up = cue("compile", "បញ្ជូនកម្មវិធី", dur)
    t_fl = cue("compile", "អង្គចងចាំហ្វ្លាស", dur)
    code_panel(img, g["code"], CODE[5:11], lt, 1, size=20 if not v else 26, title="sketch")
    kc = ease_out(seg(lt, t_comp, t_comp + 0.5))
    T.block(img, g["comp"], "កុំផាយល័រ", "Compiler", kc, AMBER, glow=0.5 if t_comp < lt < t_bits + 1 else 0.0, size=36)
    kb = ease_out(seg(lt, t_bits, t_bits + 0.5))
    bits_panel(img, g["bits"], lt, kb)
    if kb > 0:
        b = g["bits"]
        caption(img, ((b[0] + b[2]) / 2, b[3] + 40), "ភាសាម៉ាស៊ីន", "Machine code", kb, size=30)
    c, m, b = g["code"], g["comp"], g["bits"]
    if not v:
        arrows = [((c[2] + 8, 480), (m[0] - 8, 480), t_comp), ((m[2] + 8, 480), (b[0] - 8, 480), t_bits)]
    else:
        arrows = [((540, c[3] + 8), (540, m[1] - 8), t_comp), ((540, m[3] + 8), (540, b[1] - 8), t_bits)]
    for p0, p1, t0 in arrows:
        ka = ease_out(seg(lt, t0, t0 + 0.4))
        T.arrow(img, p0, p1, ka, MUTED, 4, 16)
        flow_pulse(img, [p0, p1], lt, ka, period=0.9)
    ku = ease_out(seg(lt, t_up, t_up + 0.5))
    if ku > 0:
        pl = draw_uno(img, g["pl"], lt, t_up)
        usb = P(pl, "usb")
        p0 = (b[2] + 8, (b[1] + b[3]) / 2) if not v else ((b[0] + b[2]) / 2, b[3] + 80)
        flow_pulse(img, [p0, (usb[0] - 20, p0[1]) if not v else (p0[0], usb[1] - 60), usb], lt, ku, period=0.9)
        kf = ease_out(seg(lt, t_fl, t_fl + 0.4))
        if kf > 0:
            T.pin_ring(img, P(pl, "mcu"), lt, t_fl, col=GREEN, r=26)
            chip_at(img, "អង្គចងចាំហ្វ្លាស", "Flash Memory", g["flash"], lt, t_fl, size=32)
    heading(img, "ពីកូដ ទៅបន្ទះ", "Code → board", lt)


def scene_standalone(img, lt, dur):
    v = vert()
    pl = place(0.55, 1050, 520) if not v else place(0.6, 600, 700)
    draw_uno(img, pl)
    t_un = cue("standalone", "ដោយមិនចាំបាច់", dur)
    t_pw = cue("standalone", "ដរាបណា", dur)
    usb, jack = P(pl, "usb"), P(pl, "jack")
    out = ease_io(seg(lt, t_un, t_un + 1.0))
    a_cab = 1 - out
    if a_cab > 0:
        dx = -500 * out
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.line(((-10, usb[1] + 40), (usb[0] - 110 + dx, usb[1] + 40), (usb[0] - 60 + dx, usb[1])), fill=(40, 60, 140, 255), width=22)
        d.rounded_rectangle((usb[0] - 70 + dx, usb[1] - 34, usb[0] - 10 + dx, usb[1] + 34), 8, fill=(200, 205, 210, 255))
        paste_alpha(img, lay, (0, 0), a_cab)
    kb = ease_out(seg(lt, t_pw, t_pw + 0.6))
    if kb > 0:
        bx, by = (420, 760) if not v else (230, 1250)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.line(((bx, by - 60), (bx, jack[1]), (jack[0] - 60, jack[1])), fill=(200, 40, 40, 255), width=8)
        d.rounded_rectangle((bx - 70, by - 60, bx + 70, by + 120), 14, fill=(30, 30, 34, 255), outline=AMBER + (255,), width=3)
        d.rectangle((bx - 70, by - 60, bx + 70, by - 10), fill=AMBER + (255,))
        paste_alpha(img, lay, (0, 0), kb)
        draw_text(img, (bx, by + 40), "9V", font(48, "Medium"), WHITE, kb, anchor="mm")
        T.note((bx - 70, by - 60, bx + 70, by + 120), "battery", kb)
    glow(img, P(pl, "L"), 1.0 if (lt * 1.5) % 2 < 1 else 0.0, r=9)
    glow(img, P(pl, "on"), 1 if (a_cab > 0.5 or kb > 0.5) else 0.25, GREEN, 9)
    t_ind = cue("standalone", "ដោយឯករាជ្យ", dur)
    chip_at(img, "ដំណើរការដោយឯករាជ្យ", "Runs on its own", (1050, 920) if not v else (600, 1480), lt, t_ind, size=40)


# ================================================================ 25 applications
APPS = [("មនុស្សយន្ត", "Robots", "មនុស្សយន្ត"), ("ស្រោចទឹកស្វ័យប្រវត្តិ", "Auto watering", "ប្រព័ន្ធស្រោចទឹក"),
        ("ផ្ទះឆ្លាតវៃ", "Smart home", "ផ្ទះឆ្លាតវៃ"), ("ត្រួតពិនិត្យបរិស្ថាន", "Environment monitor", "ត្រួតពិនិត្យបរិស្ថាន")]


def scene_apps(img, lt, dur):
    v = vert()
    if not v:
        card(img, R_APPS_H, (210, 90, 1710, 934), lt, dur, zoom=(1.08, 1.0))
    else:
        card(img, R_APPS_V, (140, 170, 940, 1590), lt, dur, zoom=(1.08, 1.0))
    for i, (kh, en, ph) in enumerate(APPS):
        xy = (S.W / 2 + (i - 1.5) * 400, 960) if not v else (S.W / 2 + (-210 if i % 2 == 0 else 210), 1330 + (i // 2) * 140)
        chip_at(img, kh, en, xy, lt, cue("apps", ph, dur), size=32)


# ================================================================ 26 summary: the bridge
def scene_summary(img, lt, dur):
    v = vert()
    if not v:
        cb, pl, icons, chip_xy = (80, 330, 620, 330 + panel_h(6, 22)), place(0.4, 960, 520), [(1440, 520), (1620, 520), (1780, 520)], (960, 900)
    else:
        cb, pl, icons, chip_xy = (140, 220, 940, 220 + panel_h(6, 26)), place(0.55, 540, 900), [(300, 1350), (540, 1350), (780, 1350)], (540, 1560)
    code_panel(img, cb, CODE[5:11], lt, 1, size=22 if not v else 26, title="code")
    draw_uno(img, pl)
    for (x, y), src in zip(icons, (LED, MOTOR, LDR)):
        T.part(img, src, x, y, 150, lt, 0.3, key_white=(src == LED))
    t_b = cue("summary", "ស្ពានតភ្ជាប់", dur)
    k = ease_out(seg(lt, t_b, t_b + 0.6))
    if k > 0:
        mcu = P(pl, "mcu")
        p0 = (cb[2] + 10, (cb[1] + cb[3]) / 2) if not v else ((cb[0] + cb[2]) / 2, cb[3] + 10)
        flow_pulse(img, [p0, mcu], lt, k)
        for (x, y) in icons:
            flow_pulse(img, [mcu, (x, y - 90) if v else (x - 80, y)], lt + 0.3, k, col=GREEN)
        chip_at(img, "ស្ពានតភ្ជាប់", "Code ⇄ Physical world", chip_xy, lt, t_b + 0.2, size=40)
    caption(img, ((cb[0] + cb[2]) / 2, cb[1] - 60), "ពិភពកូដ", "Code", 1, size=32)
    caption(img, (icons[1][0], icons[1][1] - 160 if not v else icons[1][1] + 110), "ពិភពរូបវន្ត", "Physical world", 1, size=32)


# ================================================================ 27 conclusion + end card
END_HOLD = 4.5        # seconds the end card stays after the voice (render adds it to the last scene)
END_CHIPS = [("អេឡិចត្រូនិក", "Electronics", "ផ្នែកអេឡិចត្រូនិក"), ("ការសរសេរកម្មវិធី", "Programming", "និងការសរសេរកម្មវិធី"),
             ("ដំណោះស្រាយ", "Real solutions", "ដំណោះស្រាយ")]


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def scene_end(img, lt, dur):
    v = vert()
    speak = dur - END_HOLD
    t_card = speak + 0.2
    ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
    if ka > 0:
        card(img, R_BOARD_H if not v else R_BOARD_V, (210, 90, 1710, 934) if not v else (140, 170, 940, 1590),
             lt, speak, a=ka)
        for i, (kh, en, ph) in enumerate(END_CHIPS):
            t0 = LEAD * 0 + (speak - PAD) * VO["end"].index(ph) / len(VO["end"])
            xy = (S.W / 2 + (i - 1) * 470, 960) if not v else (S.W / 2, 1300 + i * 130)
            chip_at(img, kh, en, xy, lt, t0, ka, size=36)
    if lt < t_card:
        return
    lt2 = lt - t_card
    cy = 330 if not v else 620
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(240 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(260).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 210
    CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    for i, ln in enumerate(lines[2:]):
        CT.blur_in(img, (S.W / 2, y + 190 + i * 70), ln, font(46), WHITE, lt2, 0.7 + i * 0.25)


SCENES = {"hook": scene_hook, "title": scene_title, "board": scene_board, "board_parts": scene_board_parts,
          "mcu": scene_mcu, "specs": scene_specs, "pins": scene_pins, "digital": scene_digital,
          "button_led": scene_button_led, "analog": scene_analog, "adc": scene_adc, "adc_scale": scene_adc_scale,
          "sensors": scene_sensors, "pwm": scene_pwm, "pwm_duty": scene_pwm_duty, "power": scene_power,
          "power_in": scene_power_in, "ipo": scene_ipo, "ipo_proc": scene_ipo_proc, "example": scene_example,
          "threshold": scene_threshold, "dark_light": scene_dark_light, "program": scene_program,
          "compile": scene_compile, "standalone": scene_standalone, "apps": scene_apps, "summary": scene_summary,
          "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"pins": "board", "power": "pwr", "power_in": "pwr", "ipo": "ipo", "ipo_proc": "ipo",
            "example": "rig", "dark_light": "rig2"}
HARD_CUT_INTO = set()
