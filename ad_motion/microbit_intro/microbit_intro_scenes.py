"""micro:bit intro (with MicroPython) lesson scenes, motion style 4 `lab`, 16:9 ONLY. fn(img, lt, dur).

Hero: a code-drawn micro:bit V2 FRONT (5x5 LED matrix, buttons A/B, touch logo, microphone hole, gold edge connector
with the five big rings 0 / 1 / 2 / 3V / GND and the small strips) + the real V2 BACK image (assets/microbit_back.png:
processor, speaker, accelerometer/compass, microphone, antenna). Everything else is drawn here: bank card, nRF52833
close-up, spec blocks, breakout board (real image), power, Input -> Processing -> Output, the Python editor in a
browser, the two MicroPython programs (from brief.json), the night light (LED + resistor on P0), application tiles,
recap + Seksaa Tech end card. Timing: cue(scene, phrase, dur) = when Dara says the phrase.
Shared helpers (chip_at, heading, code_panel, mono) come from arduino_uno/au_scenes.py.
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
from au_scenes import chip_at, heading, code_panel, mono  # noqa: E402

A = D / "assets"
BACK = A / "microbit_back.png"           # 474 x 381, micro:bit V2 back (copy of microcontroller/assets/microbit.png)
BREAKOUT = A / "extension_board.png"     # 537 x 369, edge-connector breakout board
LED_PNG = A / "LED-icon.png"             # 408 x 612, kit LED icon
# features on microbit_back.png (source px, read off its own silkscreen labels)
BXY = {"processor": (118, 158), "speaker": (236, 185), "accel": (92, 258), "mic": (178, 104), "antenna": (70, 72),
       "usb": (236, 24), "battery": (393, 52)}

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
BRIEF = json.loads((D / "brief.json").read_text())
LEAD, PAD = 0.5, 0.7
END_HOLD = 5.0        # seconds the end card stays after the voice (render adds it to the last scene)

# ---- facts on screen (micro:bit V2; checked in test_microbit_intro.py)
MCU, CPU, BITS, CLOCK, FLASH, RAM = "nRF52833", "Arm Cortex-M4", "32-bit", "64 MHz", "512 KB", "128 KB"
ANALOG_IN = ("P0", "P1", "P2", "P3", "P4", "P10")
ANALOG_MAX, LIGHT_MAX, THRESH = 1023, 255, 50
LOGIC = "3.3 V"
CODE_FIRST = next(s["code"] for s in BRIEF["sections"] if s["id"] == 10)
CODE_NIGHT = next(s["code"] for s in BRIEF["sections"] if s["id"] == 11)
EDITOR_URL = "python.microbit.org"


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    speak = dur - (END_HOLD if scene == LINES[-1]["scene"] else 0.0)
    return lead + (speak - lead - PAD) * text.index(phrase) / len(text)


def kin(lt, t0, d=0.5):
    return ease_out(seg(lt, t0, t0 + d))


def label(img, xy, text, size=34, col=WHITE, a=1.0, f=None, anchor="mm", name=None):
    """Plain text label registered for the layout test."""
    if a <= 0:
        return
    f = f or font(size, "Medium")
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w = text_w(text, f)
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - size * 0.55, x + w, xy[1] + size * 0.55), name or ("lbl:" + text), a)


def panel(img, box, a=1.0, col=(70, 90, 90), fill=(8, 16, 18, 228), r=20, w=3):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=tuple(col) + (255,), width=w)
    paste_alpha(img, lay, (0, 0), a)


def soft_glow(img, xy, rx, ry, a, col=CYAN):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((xy[0] - rx / 2, xy[1] - ry / 2, xy[0] + rx / 2, xy[1] + ry / 2), fill=tuple(col) + (60,))
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(min(rx, ry) / 4)), (0, 0), a)


def poly(img, pts, col, w, a=1.0):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)


def waves(img, xy, lt, a=1.0, ang=0.0, spread=40, r0=30, r1=160, n=3, col=CYAN, w=5, period=1.2):
    """Expanding arcs (sound / radio) centred on angle `ang` (degrees, 0 = right, 90 = down)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = xy
    for j in range(n):
        p = ((lt / period) + j / n) % 1.0
        r = r0 + (r1 - r0) * p
        d.arc((x - r, y - r, x + r, y + r), ang - spread, ang + spread, fill=tuple(col) + (int(235 * (1 - p)),), width=w)
    paste_alpha(img, lay, (0, 0), a)


# ================================================================ the micro:bit V2 front (drawn)
BW, BH = 52.0, 42.0                       # mm (51.6 x 42 mm)
PADS = (("P0", "0", 4.6), ("P1", "1", 15.3), ("P2", "2", 26.0), ("3V", "3V", 36.7), ("GND", "GND", 47.4))
HOLE_Y = 37.4
MAT_C, MAT_P = (26.0, 19.0), 3.5
BTN = {"A": (6.0, 19.0), "B": (46.0, 19.0)}
LOGO = (26.0, 5.6)
GOLD = (222, 176, 74)
LED_RED = (255, 62, 48)


def fpt(pl, xy):
    return (pl[0] + xy[0] * pl[2], pl[1] + xy[1] * pl[2])


def led_xy(r, c):
    return (MAT_C[0] + (c - 2) * MAT_P, MAT_C[1] + (r - 2) * MAT_P)


def pad_xy(name):
    return (next(p[2] for p in PADS if p[0] == name), HOLE_Y)


@functools.lru_cache(maxsize=16)
def _front(s10):
    s = s10 / 10.0
    W, H = int(math.ceil(BW * s)) + 2, int(math.ceil(BH * s)) + 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def R(x0, y0, x1, y1):
        return (x0 * s, y0 * s, x1 * s, y1 * s)

    lw = max(1, int(0.16 * s))
    d.rounded_rectangle(R(0, 0, BW, BH), int(2.8 * s), fill=(24, 25, 29, 255), outline=(70, 72, 80, 255), width=lw)
    d.rounded_rectangle(R(1.4, 1.4, BW - 1.4, 31.0), int(1.6 * s), outline=(42, 44, 50, 255), width=max(1, int(0.1 * s)))
    for x in (0.0, BW):                                   # mounting slots in the sides
        d.ellipse(R(x - 1.4, 24.6, x + 1.4, 27.4), fill=(0, 0, 0, 0))
    g = GOLD + (255,)
    xs = [p[2] for p in PADS]
    for a_, b_ in zip(xs, xs[1:]):                        # small strips between the big rings
        x = a_ + 4.4
        while x < b_ - 4.2:
            d.rectangle(R(x - 0.32, 35.8, x + 0.32, BH - 0.05), fill=g)
            x += 1.27
    fl = font(max(8, int(2.1 * s)), "Bold")
    for name, lab, x in PADS:
        d.rounded_rectangle(R(x - 3.5, 33.6, x + 3.5, BH - 0.05), int(1.2 * s), fill=g)
        d.ellipse(R(x - 2.5, HOLE_Y - 2.5, x + 2.5, HOLE_Y + 2.5), fill=(255, 214, 130, 255))
        d.ellipse(R(x - 1.9, HOLE_Y - 1.9, x + 1.9, HOLE_Y + 1.9), fill=(0, 0, 0, 0))
        d.text((x * s, 31.9 * s), lab, font=fl, fill=(238, 238, 238, 255), anchor="mm")
    for k_, (bx, by) in BTN.items():
        d.rounded_rectangle(R(bx - 3.1, by - 3.1, bx + 3.1, by + 3.1), int(0.6 * s), fill=(176, 180, 188, 255),
                            outline=(120, 124, 132, 255), width=lw)
        d.ellipse(R(bx - 2.2, by - 2.2, bx + 2.2, by + 2.2), fill=(34, 34, 38, 255))
        d.ellipse(R(bx - 1.4, by - 1.7, bx + 0.5, by - 0.7), fill=(78, 78, 86, 255))
        d.text((bx * s, (by - 5.5) * s), k_, font=font(max(8, int(3.2 * s)), "Bold"), fill=(240, 240, 240, 255), anchor="mm")
    for r in range(5):
        for c in range(5):
            x, y = led_xy(r, c)
            d.rounded_rectangle(R(x - 0.62, y - 1.05, x + 0.62, y + 1.05), max(1, int(0.2 * s)), fill=(72, 62, 60, 255),
                                outline=(112, 100, 96, 255), width=1)
    lx, ly = LOGO
    d.rounded_rectangle(R(lx - 5.0, ly - 2.4, lx + 5.0, ly + 2.4), int(2.4 * s), outline=g, width=max(2, int(0.8 * s)))
    for dx in (-2.0, 2.0):
        d.ellipse(R(lx + dx - 0.8, ly - 0.8, lx + dx + 0.8, ly + 0.8), fill=g)
    d.ellipse(R(33.2, 4.9, 34.6, 6.3), fill=(6, 6, 8, 255))            # microphone hole
    d.rectangle(R(35.6, 5.0, 36.8, 6.2), fill=(72, 62, 60, 255))       # microphone LED
    return im


def mb_front(img, cx, cy, s, leds=None, a=1.0, press=None, touch=0.0, mic=0.0, shadow=True, pads=None):
    """Draw the V2 front centred at (cx, cy), s px per mm. leds: 25 brightness values (row-major). -> place."""
    s10 = int(round(s * 10))
    s = s10 / 10.0
    x0, y0 = cx - BW * s / 2, cy - BH * s / 2
    pl = (x0, y0, s)
    if a <= 0:
        return pl
    if shadow:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x0 + 10, y0 + 26, x0 + BW * s + 10, y0 + BH * s + 30), 30, fill=(0, 0, 0, 170))
        paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(22)), (0, 0), a)
    paste_alpha(img, _front(s10), (x0, y0), a)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    lit = False
    for key, k in (press or {}).items():
        if k > 0:
            bx, by = fpt(pl, BTN[key])
            r = 2.2 * s
            d.ellipse((bx - r, by - r, bx + r, by + r), fill=(16, 16, 18, int(255 * k)))
            d.ellipse((bx - r - 6, by - r - 6, bx + r + 6, by + r + 6), outline=AMBER + (int(255 * k),), width=4)
            lit = True
    if touch > 0:
        lx, ly = fpt(pl, LOGO)
        d.rounded_rectangle((lx - 5.6 * s, ly - 3.0 * s, lx + 5.6 * s, ly + 3.0 * s), int(3 * s),
                            outline=(255, 226, 140, int(255 * touch)), width=max(3, int(0.9 * s)))
        lit = True
    if mic > 0:
        mx, my = fpt(pl, (36.2, 5.6))
        d.rectangle((mx - 0.6 * s, my - 0.6 * s, mx + 0.6 * s, my + 0.6 * s), fill=LED_RED + (int(255 * mic),))
        lit = True
    if leds:
        for i, b in enumerate(leds):
            if b > 0.01:
                x, y = fpt(pl, led_xy(i // 5, i % 5))
                d.rounded_rectangle((x - 0.7 * s, y - 1.15 * s, x + 0.7 * s, y + 1.15 * s), max(1, int(0.25 * s)),
                                    fill=LED_RED + (int(255 * min(1.0, b)),))
                lit = True
    for name, k in (pads or {}).items():
        if k > 0:
            x, y = fpt(pl, pad_xy(name))
            r = 2.9 * s
            d.ellipse((x - r, y - r, x + r, y + r), outline=CYAN + (int(255 * k),), width=max(3, int(0.5 * s)))
            lit = True
    if lit:
        T.bloom(img, lay, max(4, s * 0.9), 1.1 * a)
        paste_alpha(img, lay, (0, 0), a)
    return pl


# ---- 5x5 LED font (micro:bit style) + images
FONT5 = {
    "A": [" ## ", "#  #", "####", "#  #", "#  #"], "D": ["### ", "#  #", "#  #", "#  #", "### "],
    "E": ["####", "#   ", "### ", "#   ", "####"], "H": ["#  #", "#  #", "####", "#  #", "#  #"],
    "I": ["###", " # ", " # ", " # ", "###"], "K": ["#  #", "# # ", "##  ", "# # ", "#  #"],
    "S": [" ###", "#   ", " ## ", "   #", "### "], "O": [" ## ", "#  #", "#  #", "#  #", " ## "],
    "e": ["    ", " ## ", "####", "#   ", " ###"], "l": ["#", "#", "#", "#", "#"],
    "o": ["    ", " ## ", "#  #", "#  #", " ## "], "7": ["####", "   #", "  # ", " #  ", " #  "],
    " ": ["  ", "  ", "  ", "  ", "  "],
}
HEART = [0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0]
SMALL_HEART = [0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]


def glyph(ch):
    g = FONT5[ch]
    w = len(g[0])
    pad = (5 - w) // 2
    out = [0] * 25
    for r in range(5):
        for c in range(w):
            if g[r][c] == "#":
                out[r * 5 + c + pad] = 1
    return out


@functools.lru_cache(maxsize=16)
def _cols(text):
    cols = [[0] * 5 for _ in range(5)]
    for ch in text:
        g = FONT5[ch]
        for c in range(len(g[0])):
            cols.append([1 if g[r][c] == "#" else 0 for r in range(5)])
        cols.append([0] * 5)
    cols += [[0] * 5 for _ in range(4)]
    return cols


def scroll_leds(text, t, speed=6.5, start_col=0, loop=True):
    """LED frame of `text` scrolling right -> left; t seconds after the scroll started."""
    cols = _cols(text)
    n = len(cols) - 4
    off = start_col + int(max(0.0, t) * speed)
    off = off % n if loop else min(off, n - 1)
    return [cols[off + c][r] for r in range(5) for c in range(5)]


# ================================================================ drawn props
def bank_card(img, cx, cy, s, a=1.0):
    """Generic bank card, 85.6 x 54 mm at s px/mm (no real brand)."""
    if a <= 0:
        return
    w, h = 85.6 * s, 54 * s
    x0, y0 = cx - w / 2, cy - h / 2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 + 10, y0 + 24, x0 + w + 10, y0 + h + 26), 30, fill=(0, 0, 0, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(20))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), int(3.2 * s), fill=(36, 84, 150, 255), outline=(120, 170, 230, 255), width=3)
    d.polygon([(x0 + w * 0.55, y0), (x0 + w, y0), (x0 + w, y0 + h * 0.7)], fill=(52, 108, 182, 255))
    d.rounded_rectangle((x0 + 9 * s, y0 + 18 * s, x0 + 20 * s, y0 + 27 * s), int(1.2 * s), fill=(226, 190, 100, 255))
    for i in range(4):
        d.rounded_rectangle((x0 + (9 + i * 18) * s, y0 + 36 * s, x0 + (23 + i * 18) * s, y0 + 39 * s), 4,
                            fill=(200, 220, 245, 150))
    paste_alpha(img, lay, (0, 0), a)


def qfn(img, cx, cy, size, a=1.0, lt=0.0, glow=0.0, title=MCU, sub="Nordic Semiconductor"):
    """Close-up of the nRF52833 package (7 x 7 mm QFN) drawn big."""
    if a <= 0:
        return
    h = size / 2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    n = 9
    for i in range(n):
        o = -h * 0.8 + 1.6 * h * i / (n - 1)
        pw = size * 0.035
        d.rectangle((cx + o - pw, cy - h - 16, cx + o + pw, cy - h + 2), fill=(196, 200, 206, 255))
        d.rectangle((cx + o - pw, cy + h - 2, cx + o + pw, cy + h + 16), fill=(196, 200, 206, 255))
        d.rectangle((cx - h - 16, cy + o - pw, cx - h + 2, cy + o + pw), fill=(196, 200, 206, 255))
        d.rectangle((cx + h - 2, cy + o - pw, cx + h + 16, cy + o + pw), fill=(196, 200, 206, 255))
    d.rounded_rectangle((cx - h, cy - h, cx + h, cy + h), 14, fill=(30, 32, 36, 255), outline=(84, 88, 96, 255), width=3)
    d.ellipse((cx - h + 18, cy - h + 18, cx - h + 36, cy - h + 36), fill=(18, 19, 22, 255))
    if glow > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).rounded_rectangle((cx - h, cy - h, cx + h, cy + h), 14, outline=CYAN + (255,), width=8)
        T.bloom(img, g, 18, glow * a)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (cx, cy - size * 0.06), title, font(int(size * 0.15), "Bold"), (225, 230, 235), a, anchor="mm")
    draw_text(img, (cx, cy + size * 0.14), sub, font(int(size * 0.065), "Medium"), MUTED, a, anchor="mm")
    T.note((cx - h - 16, cy - h - 16, cx + h + 16, cy + h + 16), "qfn", a)


def usb_plug(img, tip, a=1.0, length=420, ang=-90):
    """USB cable arriving at `tip` from direction `ang` (degrees; -90 = from above)."""
    if a <= 0:
        return
    tx, ty = tip
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    end = (tx + ux * length, ty + uy * length)
    base = (tx + ux * 70, ty + uy * 70)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((base, end), fill=(70, 74, 82, 255), width=22)
    d.line((base, end), fill=(110, 116, 126, 255), width=8)
    px, py = -uy, ux
    body = [(tx + ux * 70 + px * 26, ty + uy * 70 + py * 26), (tx + ux * 18 + px * 26, ty + uy * 18 + py * 26),
            (tx + ux * 18 - px * 26, ty + uy * 18 - py * 26), (tx + ux * 70 - px * 26, ty + uy * 70 - py * 26)]
    d.polygon(body, fill=(52, 55, 62, 255), outline=(120, 126, 136, 255))
    tipq = [(tx + ux * 18 + px * 14, ty + uy * 18 + py * 14), (tx + px * 14, ty + py * 14),
            (tx - px * 14, ty - py * 14), (tx + ux * 18 - px * 14, ty + uy * 18 - py * 14)]
    d.polygon(tipq, fill=(190, 194, 202, 255))
    paste_alpha(img, lay, (0, 0), a)


def battery_pack(img, cx, cy, a=1.0, wire_to=None):
    """2 x AAA holder with red / black leads (to the JST plug)."""
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    w, h = 300, 190
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 18, fill=(30, 31, 35, 255), outline=(90, 94, 102, 255), width=3)
    for i in range(2):
        yy = y0 + 30 + i * 72
        d.rounded_rectangle((x0 + 26, yy, x0 + w - 26, yy + 56), 22, fill=(214, 168, 56, 255))
        d.rounded_rectangle((x0 + w - 70, yy, x0 + w - 26, yy + 56), 22, fill=(40, 40, 44, 255))
        d.rectangle((x0 + w - 26, yy + 20, x0 + w - 18, yy + 36), fill=(190, 194, 202, 255))
    if wire_to:
        for j, col in enumerate(((220, 50, 50), (96, 98, 106))):
            p0 = (x0 + 20 + j * 22, y0)
            d.line([p0, (p0[0], p0[1] - 60), (wire_to[0] + j * 14 - 7, wire_to[1] - 80), (wire_to[0] + j * 14 - 7, wire_to[1])],
                   fill=col + (255,), width=8, joint="curve")
        d.rounded_rectangle((wire_to[0] - 24, wire_to[1] - 14, wire_to[0] + 24, wire_to[1] + 14), 4, fill=(240, 236, 220, 255))
    paste_alpha(img, lay, (0, 0), a)
    for i in range(2):
        draw_text(img, (x0 + w / 2 - 20, y0 + 58 + i * 72), "AAA 1.5 V", font(26, "Bold"), (40, 30, 10), a, anchor="mm")


def croc_clip(img, tip, a=1.0, col=(220, 50, 50), wire_end=None):
    """Alligator clip biting a ring from below, lead to wire_end."""
    if a <= 0:
        return
    x, y = tip
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    if wire_end:
        d.line([(x, y + 120), (x, y + 170), wire_end], fill=col + (255,), width=10, joint="curve")
    d.polygon([(x - 26, y + 130), (x - 18, y - 6), (x + 18, y - 6), (x + 26, y + 130)], fill=col + (255,))
    d.polygon([(x - 18, y - 6), (x - 8, y - 26), (x + 8, y - 26), (x + 18, y - 6)], fill=(200, 205, 212, 255))
    for i in range(4):
        d.line(((x - 14, y + 20 + i * 24), (x + 14, y + 20 + i * 24)), fill=(150, 30, 30, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)


def phone(img, cx, cy, h, a=1.0, lt=0.0, glow=0.0):
    if a <= 0:
        return
    w = h * 0.5
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, fill=(20, 22, 26, 255), outline=(120, 126, 136, 255), width=4)
    d.rounded_rectangle((cx - w / 2 + 12, cy - h / 2 + 30, cx + w / 2 - 12, cy + h / 2 - 30), 14, fill=(14, 40, 52, 255))
    d.rounded_rectangle((cx - 30, cy - h / 2 + 12, cx + 30, cy - h / 2 + 20), 4, fill=(60, 64, 70, 255))
    for i in range(3):
        yy = cy - h / 2 + 60 + i * 52
        d.rounded_rectangle((cx - w / 2 + 28, yy, cx + w / 2 - 28 - (i % 2) * 40, yy + 34), 12,
                            fill=CYAN + (int(90 + 120 * glow),))
    paste_alpha(img, lay, (0, 0), a)


def envelope(img, cx, cy, w, a=1.0):
    if a <= 0:
        return
    h = w * 0.66
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 6, fill=(250, 246, 236, 255), outline=(180, 170, 150, 255), width=2)
    d.line([(cx - w / 2 + 4, cy - h / 2 + 4), (cx, cy + 4), (cx + w / 2 - 4, cy - h / 2 + 4)], fill=(170, 160, 140, 255), width=3)
    paste_alpha(img, lay, (0, 0), a)


def finger(img, xy, a=1.0):
    """Fingertip touching from above."""
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 34, y - 220, x + 34, y + 10), 34, fill=(222, 170, 132, 255), outline=(170, 120, 90, 255), width=3)
    d.rounded_rectangle((x - 22, y - 30, x + 22, y + 2), 14, fill=(240, 205, 180, 255))
    paste_alpha(img, lay, (0, 0), a)


def compass_rose(img, cx, cy, r, ang, a=1.0):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(230, 226, 214, 255), outline=(120, 110, 90, 255), width=4)
    for i in range(8):
        t = math.radians(i * 45)
        r0 = r * (0.78 if i % 2 else 0.68)
        d.line(((cx + r0 * math.sin(t), cy - r0 * math.cos(t)), (cx + r * 0.92 * math.sin(t), cy - r * 0.92 * math.cos(t))),
               fill=(90, 84, 70, 255), width=3)
    t = math.radians(ang)
    ux, uy = math.sin(t), -math.cos(t)
    px, py = -uy, ux
    L, Wn = r * 0.75, r * 0.13
    d.polygon([(cx + ux * L, cy + uy * L), (cx + px * Wn, cy + py * Wn), (cx - px * Wn, cy - py * Wn)], fill=(210, 50, 50, 255))
    d.polygon([(cx - ux * L, cy - uy * L), (cx + px * Wn, cy + py * Wn), (cx - px * Wn, cy - py * Wn)], fill=(60, 64, 80, 255))
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(40, 40, 40, 255))
    paste_alpha(img, lay, (0, 0), a)


def robot_car(img, cx, cy, w, lt, a=1.0, roll=True):
    """Small robot car carrying a micro:bit (front view from the side)."""
    if a <= 0:
        return
    dx = 18 * math.sin(lt * 1.6) if roll else 0
    cx += dx
    h = w * 0.36
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 18, fill=(240, 186, 60, 255), outline=(150, 110, 30, 255), width=3)
    for sx in (-0.32, 0.32):
        wx, wy, r = cx + sx * w, cy + h / 2, w * 0.15
        d.ellipse((wx - r, wy - r, wx + r, wy + r), fill=(30, 30, 34, 255), outline=(90, 94, 100, 255), width=4)
        ang = lt * 5
        d.line(((wx, wy), (wx + r * 0.8 * math.cos(ang), wy + r * 0.8 * math.sin(ang))), fill=(150, 154, 160, 255), width=3)
    d.rounded_rectangle((cx - w * 0.2, cy - h / 2 - w * 0.2, cx + w * 0.2, cy - h / 2 + 4), 8, fill=(26, 27, 31, 255),
                        outline=(80, 84, 92, 255), width=2)
    for r_ in range(3):
        for c_ in range(3):
            if (r_ + c_) % 2 == 0:
                x = cx - w * 0.08 + c_ * w * 0.08
                y = cy - h / 2 - w * 0.15 + r_ * w * 0.045
                d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=LED_RED + (255,))
    paste_alpha(img, lay, (0, 0), a)


def footprints(img, x0, y0, n, lt, a=1.0, step=0.5):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for i in range(n):
        k = ease_out(seg(lt, i * step, i * step + 0.3))
        if k <= 0:
            continue
        x, y = x0 + i * 62, y0 + (0 if i % 2 else 34)
        d.ellipse((x - 14, y - 26, x + 14, y + 16), fill=(220, 230, 235, int(220 * k)))
        d.ellipse((x - 10, y + 20, x + 10, y + 40), fill=(220, 230, 235, int(220 * k)))
    paste_alpha(img, lay, (0, 0), a)


def plant(img, cx, cy, s, a=1.0, dry=1.0):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.polygon([(cx - 60 * s, cy), (cx + 60 * s, cy), (cx + 44 * s, cy + 90 * s), (cx - 44 * s, cy + 90 * s)],
              fill=(176, 92, 52, 255))
    d.rectangle((cx - 66 * s, cy - 14 * s, cx + 66 * s, cy + 4 * s), fill=(196, 106, 62, 255))
    green = (int(70 + 80 * dry), int(170 - 40 * dry), 70, 255)
    d.line(((cx, cy - 10 * s), (cx, cy - 110 * s)), fill=green, width=max(3, int(8 * s)))
    for sx, yy in ((-1, 60), (1, 85), (-1, 105)):
        lx, ly = cx + sx * 50 * s, cy - yy * s + 20 * dry * s
        d.ellipse((min(cx, lx) - 4, ly - 16 * s, max(cx, lx) + 4, ly + 16 * s), fill=green)
    paste_alpha(img, lay, (0, 0), a)


def water_drop(img, cx, cy, r, a=1.0, col=(90, 170, 255)):
    if a <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.polygon([(cx - r * 0.9, cy - r * 0.4), (cx, cy - r * 2.2), (cx + r * 0.9, cy - r * 0.4)], fill=col + (255,))
    paste_alpha(img, lay, (0, 0), a)


def red_x(img, xy, r, a=1.0):
    if a <= 0:
        return
    x, y = xy
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(((x - r, y - r), (x + r, y + r)), fill=RED + (255,), width=max(8, int(r * 0.28)))
    d.line(((x - r, y + r), (x + r, y - r)), fill=RED + (255,), width=max(8, int(r * 0.28)))
    T.bloom(img, lay, 10, 0.8 * a)
    paste_alpha(img, lay, (0, 0), a)


def resistor(img, p0, p1, a=1.0):
    """Horizontal resistor body between p0 and p1 (same y) with colour bands."""
    if a <= 0:
        return
    (x0, y), (x1, _) = p0, p1
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y - 20, x1, y + 20), 18, fill=(214, 190, 150, 255), outline=(150, 126, 90, 255), width=2)
    for i, col in enumerate(((150, 80, 30), (20, 20, 20), (150, 80, 30), (210, 170, 60))):
        bx = x0 + 22 + i * (x1 - x0 - 44) / 3.4
        d.rectangle((bx, y - 20, bx + 10, y + 20), fill=col + (255,))
    paste_alpha(img, lay, (0, 0), a)


# ================================================================ 00 hook
HOOK_BOARD = (650, 450, 11.0)


def scene_hook(img, lt, dur):
    """Frame 0 is the full shot: the board scrolling a name, the step-counter and robot tiles, the title."""
    cx, cy, s = HOOK_BOARD
    t_step = cue("hook", "រាប់ជំហាន", dur)
    t_bot = cue("hook", "បញ្ជារ៉ូបូត", dur)
    mb_front(img, cx, cy, s, scroll_leds("SEKSAA ", lt, start_col=5))
    chip_at(img, "បង្ហាញឈ្មោះ", "Show a name", (cx, 150), 99, 0, size=32)
    hi = lambda t0: 0.35 + 0.65 * ease_io(seg(lt, t0 - 0.2, t0 + 0.4))   # noqa: E731
    for i, (t0, kh, en) in enumerate(((t_step, "រាប់ជំហាន", "Count steps"), (t_bot, "បញ្ជារ៉ូបូត", "Control a robot"))):
        b = (1260, 150 + i * 400, 1780, 500 + i * 400)
        panel(img, b, 1.0, col=AMBER if lt > t0 - 0.2 else (70, 90, 90))
        cxx = (b[0] + b[2]) / 2
        if i == 0:
            footprints(img, b[0] + 70, b[1] + 120, 7, lt - t_step + 2.2, hi(t0))
            n = 1200 + int(max(0.0, lt - t_step + 2.0) * 7)
            draw_text(img, (cxx, b[1] + 215), f"{n:,}", font(64, "Bold"), AMBER, hi(t0), anchor="mm")
        else:
            robot_car(img, cxx, b[1] + 175, 250, lt, hi(t0), roll=lt > t0 - 0.2)
        draw_text(img, (cxx, b[3] - 62), kh, font(32), WHITE, 1.0, anchor="mm")
        draw_text(img, (cxx, b[3] - 26), en, font(22, "Medium"), MUTED, 1.0, anchor="mm")
        T.note((b[0] + 10, b[3] - 90, b[2] - 10, b[3] - 10), "tile:" + kh, 1)
    CT.blur_in(img, (cx, 830), "តើ micro:bit ជាអ្វី?", font(92), WHITE, 99, 0)
    CT.blur_in(img, (cx, 925), "What is the micro:bit?", font(44, "Medium"), CYAN, 99, 0)
    T.note((cx - 420, 770, cx + 420, 955), "title", 1)


# ================================================================ 01 title
def scene_title(img, lt, dur):
    t_mp = cue("title", "មីក្រូផៃថុន", dur)
    cx, cy, s = 700, 440, 12.0
    leds = HEART if (lt % 1.2) < 0.75 else SMALL_HEART
    mb_front(img, cx, cy, s, leds)
    k = kin(lt, t_mp - 0.3, 0.6)
    b = (1180, 250, 1800, 250 + 58 + 3 * 42.6 + 20)
    code_panel(img, b, ["from microbit import *", "", 'display.scroll("Hi")'], lt, k, title="main.py", size=30)
    chip_at(img, "ភាសា MicroPython", "Program it in MicroPython", (1490, 560), lt, t_mp, size=34)
    CT.blur_in(img, (960, 840), "micro:bit + MicroPython", font(84), WHITE, lt, 0.2)
    CT.blur_in(img, (960, 935), "What is the micro:bit? (with MicroPython)", font(40, "Medium"), CYAN, lt, 0.45)
    T.note((480, 780, 1440, 965), "title", 1)
    heading(img, "មេរៀនថ្មី", "New lesson", lt)


# ================================================================ 02 what is it: front + back, bank card
def scene_board(img, lt, dur):
    t_card = cue("board", "ប៉ុនកាតធនាគារ", dur)
    t_stu = cue("board", "សិស្សរៀន", dur)
    cx, cy, s = 560, 500, 8.5            # front and back at the same real size (back image: ~8.7 px/mm at 1x)
    kc = kin(lt, t_card - 0.4, 0.7)
    bank_card(img, cx, cy, s, kc)
    mb_front(img, cx, cy - 6, s, HEART)
    T.part(img, BACK, 1400, 494, 381 * 0.98, lt, 0.4, 1.0, max_scale=0.98)
    label(img, (cx, 760), "ខាងមុខ  Front", 30, MUTED, kin(lt, 0.2), name="front")
    label(img, (1400, 760), "ខាងក្រោយ  Back", 30, MUTED, kin(lt, 0.6), name="back")
    chip_at(img, "ប៉ុនកាតធនាគារ", "Bank-card size · 52 × 42 mm", (cx, 880), lt, t_card, size=34)
    chip_at(img, "សម្រាប់សិស្សរៀនកូដ និងអេឡិចត្រូនិក", "Made for students", (1400, 880), lt, t_stu, size=34)
    heading(img, "micro:bit ជាអ្វី?", "Microcontroller development board", lt)


# ================================================================ 03 everything on board
def scene_onboard(img, lt, dur):
    t_un = cue("onboard", "ខុសពី", dur)
    t_sen = cue("onboard", "ឧបករណ៍ចាប់សញ្ញា", dur)
    t_led = cue("onboard", "អេក្រង់", dur)
    t_btn = cue("onboard", "ប៊ូតុង", dur)
    t_bt = cue("onboard", "ប៊្លូធូស", dur)
    t_go = cue("onboard", "ដូច្នេះ", dur)
    cx, cy, s = 600, 560, 12.0
    leds = HEART if lt > t_led else None
    pl = mb_front(img, cx, cy, s, leds, press={"B": ease_io(seg(lt, t_btn, t_btn + 0.2)) - ease_io(seg(lt, t_btn + 0.6, t_btn + 0.8))})
    chip_at(img, "ខុសពី Arduino UNO", "Unlike the Arduino UNO", (1390, 200), lt, t_un, size=34)
    rows = [(t_sen, "ឧបករណ៍ចាប់សញ្ញា", "Sensors", None), (t_led, "អេក្រង់ LED", "LED screen", led_xy(1, 4)),
            (t_btn, "ប៊ូតុង", "Buttons", BTN["B"]), (t_bt, "Bluetooth", "Wireless", None)]
    for i, (t0, kh, en, anc) in enumerate(rows):
        y = 350 + i * 135
        if anc is None:
            chip_at(img, kh, en, (1390, y), lt, t0, size=34)
        else:
            T.callout(img, fpt(pl, anc), (1240, y), kh, en, lt, t0, 1.0, 34)
    k = kin(lt, t_go, 0.5)
    if k > 0:
        waves(img, fpt(pl, (BW - 2, 3)), lt, k * 0.8, ang=-45, r0=20, r1=110, col=CYAN, w=4)
    chip_at(img, "ចាប់ផ្តើមកូដបានភ្លាម · មិនចាំបាច់ភ្ជាប់ខ្សែ", "Start coding right away, no wiring", (960, 960), lt, t_go, size=34)
    heading(img, "មានស្រាប់នៅលើបន្ទះ", "All on the board", lt)


# ================================================================ 04-05 the microcontroller
def back_place(cx=520, cy=560, sc=1.55):
    return (cx - 474 * sc / 2, cy - 381 * sc / 2, sc)


def draw_back(img, lt, a=1.0, delay=0.0):
    pl = back_place()
    T.part(img, BACK, pl[0] + 474 * pl[2] / 2, pl[1] + 381 * pl[2] / 2, 381 * pl[2], lt, delay, a, max_scale=pl[2])
    return pl


def scene_mcu(img, lt, dur):
    t_v2 = cue("mcu", "ជំនាន់ទីពីរ", dur)
    t_mcu = cue("mcu", "មីក្រូកុងត្រូល័រ", dur)
    t_cpu = cue("mcu", "អាម", dur)
    t_bit = cue("mcu", "សាមសិបពីរ", dur)
    t_clk = cue("mcu", "ប្រេកង់", dur)
    pl = draw_back(img, lt)
    chip_at(img, "micro:bit ជំនាន់ទីពីរ", "micro:bit V2 · back", (520, 960), lt, t_v2, size=32)
    p = T.to_canvas(pl, BXY["processor"])
    T.pin_ring(img, p, lt, t_mcu - 0.3, AMBER, r=44)
    kz = kin(lt, t_mcu, 0.7)
    if kz > 0:
        poly(img, [p, (p[0] + (1180 - p[0]) * kz, p[1] + (400 - p[1]) * kz)], AMBER, 3, kz * 0.8)
    qfn(img, 1400, 400, 300, kz, lt, glow=0.6 * kz)
    chip_at(img, "ខួរក្បាលរបស់ micro:bit", "Microcontroller " + MCU, (1400, 640), lt, t_mcu + 0.4, size=32)
    chip_at(img, CPU, "អង្គដំណើរការ · CPU", (1400, 790), lt, t_cpu, size=34)
    chip_at(img, BITS, "៣២ ប៊ីត", (1230, 940), lt, t_bit, size=34)
    chip_at(img, CLOCK, "ប្រេកង់នាឡិកា · clock", (1570, 940), lt, t_clk, size=34)
    heading(img, "មីក្រូកុងត្រូល័រ", "Microcontroller", lt)


def scene_memory(img, lt, dur):
    t_fl = cue("memory", "អង្គចងចាំហ្វ្លាស", dur)
    t_ram = cue("memory", "រ៉េម", dur)
    t_bt = cue("memory", "បន្ទះឈីបនេះ", dur)
    pl = draw_back(img, 99)
    p = T.to_canvas(pl, BXY["processor"])
    T.pin_ring(img, p, lt, -1, AMBER, r=44)
    qfn(img, 1400, 300, 220, 1.0, lt, glow=0.4)
    for t0, box, kh, en, col in ((t_fl, (1050, 500, 1390, 680), "Flash " + FLASH, "ផ្ទុកកម្មវិធី · program", CYAN),
                                 (t_ram, (1430, 500, 1770, 680), "RAM " + RAM, "ទិន្នន័យបណ្តោះអាសន្ន · temporary", GREEN)):
        k = kin(lt, t0, 0.5)
        T.block(img, box, kh, en, k, col, glow=0.8 * (1 - seg(lt, t0 + 0.5, t0 + 2.0)), size=36)
        if k > 0:
            T.note(box, "blk:" + kh, k)
    kb = kin(lt, t_bt, 0.5)
    box = (1050, 730, 1770, 880)
    T.block(img, box, "វិទ្យុ Bluetooth នៅខាងក្នុង", "Built-in Bluetooth radio", kb, AMBER, size=36)
    if kb > 0:
        T.note(box, "blk:bt", kb)
        a = T.to_canvas(pl, BXY["antenna"])
        T.pin_ring(img, a, lt, t_bt, AMBER, r=40)
        waves(img, a, lt, kb, ang=-135, r0=40, r1=150, col=AMBER)
    heading(img, "អង្គចងចាំ", "Memory + radio", lt)


# ================================================================ 06 inputs: buttons + touch logo
def scene_inputs(img, lt, dur):
    t_a = cue("inputs", "ប៊ូតុង អេ", dur)
    t_b = cue("inputs", "ប៊ូតុង ប៊ី", dur)
    t_lg = cue("inputs", "ឡូហ្គោប៉ះ", dur)
    t_f = cue("inputs", "ប៉ះម្រាមដៃ", dur)
    cx, cy, s = 960, 610, 12.0

    def pulse(t0):
        return ease_io(seg(lt, t0 + 0.6, t0 + 0.8)) - ease_io(seg(lt, t0 + 1.3, t0 + 1.5))

    pa, pb = pulse(t_a), pulse(t_b)
    kf = ease_io(seg(lt, t_f - 0.5, t_f)) * (1 - ease_io(seg(lt, t_f + 1.6, t_f + 2.1)))
    leds = glyph("A") if pa > 0.5 else None
    if pb > 0.5:
        leds = _b_glyph()
    if kf > 0.6:
        leds = HEART
    pl = mb_front(img, cx, cy, s, leds, press={"A": pa, "B": pb}, touch=kf)
    T.callout(img, fpt(pl, BTN["A"]), (520, fpt(pl, BTN["A"])[1]), "ប៊ូតុង A", "Button A · press", lt, t_a, 1.0, 34)
    T.callout(img, fpt(pl, BTN["B"]), (1400, fpt(pl, BTN["B"])[1]), "ប៊ូតុង B", "Button B · press", lt, t_b, 1.0, 34)
    lg = fpt(pl, LOGO)
    T.callout(img, (lg[0] + 6.0 * s, lg[1]), (1400, 330), "ឡូហ្គោប៉ះ", "Touch logo", lt, t_lg, 1.0, 34)
    finger(img, (lg[0], lg[1] - 4), kf)
    chip_at(img, "ឧបករណ៍ទទួលព័ត៌មាន", "Inputs", (520, 330), lt, 0.3, size=34)
    heading(img, "អ៊ីនផុត", "Built-in inputs", lt)


def _b_glyph():
    g = ["### ", "#  #", "### ", "#  #", "### "]
    out = [0] * 25
    for r in range(5):
        for c in range(4):
            if g[r][c] == "#":
                out[r * 5 + c] = 1
    return out


# ================================================================ 07 sensors on the back
def scene_sensors(img, lt, dur):
    t_acc = cue("sensors", "អាក់សេឡេរ៉ូម៉ែត្រ", dur)
    t_cmp = cue("sensors", "ត្រីវិស័យ", dur)
    t_mic = cue("sensors", "មីក្រូហ្វូន", dur)
    t_lt = cue("sensors", "វាស់ពន្លឺ", dur)
    t_tmp = cue("sensors", "សីតុណ្ហភាព", dur)
    sc = 1.5
    cx, cy = 1230, 520
    tilt = 7 * math.sin(lt * 2.2) * ease_io(seg(lt, t_acc, t_acc + 0.5)) * (1 - ease_io(seg(lt, t_cmp, t_cmp + 0.4)))
    pl = (cx - 474 * sc / 2, cy - 381 * sc / 2, sc)
    sp = T.sprite(str(BACK))
    im = T._scaled(sp, sc)
    if abs(tilt) > 0.05:
        im = im.rotate(tilt, Image.BICUBIC, expand=False)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((cx - 330, cy + 250, cx + 330, cy + 320), fill=(0, 0, 0, 170))
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(18)), (0, 0), 1)
    paste_alpha(img, im, (cx - im.width / 2, cy - im.height / 2), 1)
    acc = T.to_canvas(pl, BXY["accel"])
    mic = T.to_canvas(pl, BXY["mic"])
    T.callout(img, acc, (700, 600), "Accelerometer", "ចលនា និងការផ្អៀង · motion & tilt", lt, t_acc, 1.0, 34)
    T.callout(img, (acc[0] - 4, acc[1] + 14), (700, 760), "ត្រីវិស័យ", "Compass · direction", lt, t_cmp, 1.0, 34)
    kc = kin(lt, t_cmp + 0.4)
    compass_rose(img, 160, 760, 70, 20 * math.sin(lt * 1.3) - 10, kc)
    T.callout(img, mic, (700, 380), "មីក្រូហ្វូន", "Microphone · sound", lt, t_mic, 1.0, 34)
    waves(img, mic, lt, kin(lt, t_mic + 0.4), ang=-90, spread=50, r0=26, r1=120, col=CYAN, w=4)
    chip_at(img, "ពន្លឺ", "Light level (LED screen)", (1050, 975), lt, t_lt, size=32)
    chip_at(img, "សីតុណ្ហភាព", "Temperature", (1490, 975), lt, t_tmp, size=32)
    heading(img, "ឧបករណ៍ចាប់សញ្ញា", "Built-in sensors", lt)


# ================================================================ 08 outputs: the LED screen
def scene_outputs(img, lt, dur):
    t_led = cue("outputs", "អេក្រង់", dur)
    t_25 = cue("outputs", "ម្ភៃប្រាំ", dur)
    t_55 = cue("outputs", "ការ៉េ", dur)
    t_txt = cue("outputs", "អក្សរ", dur)
    t_num = cue("outputs", "លេខ", dur)
    t_img = cue("outputs", "រូបភាព", dur)
    cx, cy, s = 700, 560, 14.0
    n = int(25 * clamp(lt - t_25, 0, 1.6) / 1.6) if lt < t_txt else 0
    if lt < t_txt:
        leds = [1 if i < n else 0 for i in range(25)] if lt >= t_25 else (HEART if lt > t_led else None)
    elif lt < t_num:
        leds = glyph("A")
    elif lt < t_img:
        leds = glyph("7")
    else:
        leds = HEART
    pl = mb_front(img, cx, cy, s, leds)
    k55 = kin(lt, t_55) * (1 - kin(lt, t_txt + 0.3))
    if k55 > 0:
        x0, y0 = fpt(pl, (MAT_C[0] - 2.5 * MAT_P, MAT_C[1] - 2.5 * MAT_P))
        x1, y1 = fpt(pl, (MAT_C[0] + 2.5 * MAT_P, MAT_C[1] + 2.5 * MAT_P))
        lay = T.light_layer(img)
        dd = ImageDraw.Draw(lay)
        for i in range(6):
            dd.line(((x0 + (x1 - x0) * i / 5, y0), (x0 + (x1 - x0) * i / 5, y1)), fill=CYAN + (150,), width=2)
            dd.line(((x0, y0 + (y1 - y0) * i / 5), (x1, y0 + (y1 - y0) * i / 5)), fill=CYAN + (150,), width=2)
        paste_alpha(img, lay, (0, 0), k55)
    chip_at(img, "អេក្រង់ LED ២៥ គ្រាប់", "25 LEDs", (1450, 330), lt, t_25, size=36)
    chip_at(img, "៥ × ៥", "a 5 × 5 grid", (1450, 500), lt, t_55, size=36)
    chip_at(img, "អក្សរ · លេខ · រូបភាព", "Letters · numbers · pictures", (1450, 670), lt, t_txt, size=36)
    heading(img, "អោតផុត", "Built-in outputs", lt)


def clamp(x, a, b):
    return max(a, min(b, x))


# ================================================================ 09 speaker + radio + Bluetooth
def scene_wireless(img, lt, dur):
    t_sp = cue("wireless", "ឧបករណ៍បំពងសំឡេង", dur)
    t_rd = cue("wireless", "វិទ្យុ", dur)
    t_ph = cue("wireless", "ទូរស័ព្ទដៃ", dur)
    k2 = ease_io(seg(lt, t_rd - 0.7, t_rd))
    a1 = 1 - k2
    if a1 > 0:
        pl = mb_front(img, 960, 500, 12.0, HEART, a1)
        c = fpt(pl, (BW / 2, BH / 2))
        ks = kin(lt, t_sp, 0.6) * a1
        waves(img, (c[0] - 330, c[1]), lt, ks, ang=180, spread=45, r0=30, r1=190, col=AMBER, w=6)
        waves(img, (c[0] + 330, c[1]), lt, ks, ang=0, spread=45, r0=30, r1=190, col=AMBER, w=6)
        chip_at(img, "ឧបករណ៍បំពងសំឡេង", "Speaker · sounds & music", (960, 900), lt, t_sp, a1, size=36)
    if k2 > 0:
        p1 = mb_front(img, 400, 520, 7.5, glyph("H"), k2)
        rx = ease_io(seg(lt, t_rd + 0.6, t_rd + 1.0))
        p2 = mb_front(img, 1080, 520, 7.5, HEART if rx > 0 else None, k2)
        c1, c2 = fpt(p1, (BW, BH / 2)), fpt(p2, (0, BH / 2))
        t = ((lt - t_rd) % 1.6) / 1.6
        envelope(img, c1[0] + 40 + (c2[0] - c1[0] - 80) * t, 420, 70, k2 * kin(lt, t_rd))
        waves(img, (c1[0] + 10, c1[1]), lt, k2, ang=0, spread=35, r0=20, r1=150, col=CYAN, w=5)
        chip_at(img, "វិទ្យុ", "Radio · micro:bit ↔ micro:bit", (740, 760), lt, t_rd, k2, size=34)
        kp = kin(lt, t_ph, 0.5) * k2
        phone(img, 1640, 500, 360, kp, lt, glow=0.5 + 0.5 * math.sin(lt * 3))
        if kp > 0:
            waves(img, (fpt(p2, (BW, BH / 2))[0] + 10, 520), lt, kp, ang=0, spread=35, r0=20, r1=130, col=AMBER, w=5)
        chip_at(img, "Bluetooth", "ទូរស័ព្ទដៃ · phone", (1500, 790), lt, t_ph, k2, size=34)
        chip_at(img, "ទំនាក់ទំនងឥតខ្សែ", "Wireless", (960, 940), lt, t_rd + 0.6, k2, size=34)
    heading(img, "សំឡេង និងឥតខ្សែ", "Speaker, radio, Bluetooth", lt)


# ================================================================ 10-12 edge connector
EDGE_BOARD = (960, 400, 17.0)


def scene_edge(img, lt, dur):
    t_e = cue("edge", "អេជ ខុនណិចទ័រ", dur)
    names = [("P0", "ភីសូន្យ"), ("P1", "ភីមួយ"), ("P2", "ភីពីរ"), ("3V", "បីវ៉ុល"), ("GND", "ជីអិនឌី")]
    t_clip = cue("edge", "ខ្សែក្ដាប់ក្រពើ", dur)
    cx, cy, s = EDGE_BOARD
    pads = {n: ease_io(seg(lt, cue("edge", ph, dur) - 0.1, cue("edge", ph, dur) + 0.3)) for n, ph in names}
    pl = mb_front(img, cx, cy, s, None, pads=pads)
    ke = kin(lt, t_e - 0.2, 0.6)
    if ke > 0:
        x0, y0 = fpt(pl, (0, 33.4))
        x1, y1 = fpt(pl, (BW, BH))
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), 14, outline=AMBER + (255,), width=4)
        T.bloom(img, lay, 10, 0.8 * ke)
        paste_alpha(img, lay, (0, 0), ke)
    chip_at(img, "ជើងមាស", "Edge Connector", (1640, 690), lt, t_e, size=34)
    for n, ph in names:
        t0 = cue("edge", ph, dur)
        x, _ = fpt(pl, pad_xy(n))
        k = kin(lt, t0, 0.4) * (1 - kin(lt, t_clip - 0.3, 0.3) if n == "P0" else 1)   # the clip takes P0's place
        label(img, (x, 860), n, 46, WHITE if n.startswith("P") else AMBER, k, f=font(46, "Bold"), name="pad:" + n)
    kc = kin(lt, t_clip, 0.6)
    if kc > 0:
        x, y = fpt(pl, pad_xy("P0"))
        croc_clip(img, (x, y + 4 + 60 * (1 - kc)), kc, wire_end=(x - 160, 1080))
    chip_at(img, "ខ្សែក្ដាប់ក្រពើ", "Crocodile clip", (300, 720), lt, t_clip + 0.3, size=32)
    heading(img, "ភីន", "Edge connector pins", lt)


def scene_breakout(img, lt, dur):
    t_bo = cue("breakout", "បន្ទះ", dur)
    t_dio = cue("breakout", "ឌីជីថល", dur)
    cx, cy, s = 470, 470, 10.0
    pl = mb_front(img, cx, cy, s)
    k = 0.5 + 0.5 * math.sin(lt * 4)
    lay = T.light_layer(img)
    dd = ImageDraw.Draw(lay)
    xs = [p[2] for p in PADS]
    for a_, b_ in zip(xs, xs[1:]):
        x0, y0 = fpt(pl, (a_ + 4.0, 35.6))
        x1, y1 = fpt(pl, (b_ - 4.0, BH))
        dd.rectangle((x0, y0, x1, y1), outline=AMBER + (255,), width=3)
    T.bloom(img, lay, 8, 0.6 + 0.4 * k)
    paste_alpha(img, lay, (0, 0), 1)
    label(img, (cx, 760), "ភីនតូចៗ  Small pins", 32, AMBER, 1, name="small")
    kb = kin(lt, t_bo - 0.3, 0.6)
    T.part(img, BREAKOUT, 1360, 460, 369 * 1.5, lt, t_bo - 0.3, 1.0, max_scale=1.5, key_white=True)
    if kb > 0:
        T.arrow(img, (760, 470), (900, 470), kb, AMBER, 6, 22)
    chip_at(img, "Edge Connector Breakout Board", "បន្ទះបំបែកជើង", (1360, 800), lt, t_bo + 0.3, size=34)
    kd = kin(lt, t_dio, 0.5)
    chip_at(img, "Digital Input", "ឌីជីថល អ៊ីនផុត", (760, 960), lt, t_dio, size=34)
    chip_at(img, "Digital Output", "ឌីជីថល អោតផុត", (1160, 960), lt, t_dio + 0.4, size=34)
    if kd > 0:
        T.bits(img, (1400, 960), lt, kd, "0 1 0 1 1", 38, t_dio + 0.6, CYAN)
    heading(img, "ភីនតូចៗ", "More pins: breakout board", lt)


def scene_analog(img, lt, dur):
    t_p = cue("analog", "ភីសូន្យ", dur)
    t_an = cue("analog", "អាណាឡូក", dur)
    t_rng = cue("analog", "សូន្យ ដល់", dur)
    t_pwm = cue("analog", "ភីដាប់បលយូអឹម", dur)
    cx, cy, s = 560, 470, 14.0
    kp = ease_io(seg(lt, t_p - 0.2, t_p + 0.3))
    pl = mb_front(img, cx, cy, s, pads={"P0": kp, "P1": kp, "P2": kp})
    for n in ("P0", "P1", "P2"):
        x, _ = fpt(pl, pad_xy(n))
        label(img, (x, 830), n, 44, CYAN, kin(lt, t_p), f=font(44, "Bold"), name="an:" + n)
    chip_at(img, "Analog in: " + ", ".join(ANALOG_IN), "ភីនអាណាឡូក (P0 P1 P2 ...)", (560, 960), lt, t_an, size=32)
    ka = kin(lt, t_an, 0.5)
    box = (1100, 200, 1800, 560)
    panel(img, box, ka)
    if ka > 0:
        v = int(round(ANALOG_MAX * (0.5 + 0.45 * math.sin((lt - t_an) * 1.3))))
        kr = kin(lt, t_rng, 0.5)
        draw_text(img, (1450, 250), "pin0.read_analog()", mono(32), MUTED, ka, anchor="mm")
        draw_text(img, (1450, 360), str(v), font(110, "Bold"), CYAN, ka, anchor="mm")
        bx0, bx1, by = 1160, 1740, 470
        lay = T.light_layer(img)
        dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle((bx0, by - 14, bx1, by + 14), 14, fill=(30, 50, 56, 255))
        dd.rounded_rectangle((bx0, by - 14, bx0 + (bx1 - bx0) * v / ANALOG_MAX, by + 14), 14, fill=CYAN + (255,))
        paste_alpha(img, lay, (0, 0), ka)
        draw_text(img, (bx0, 520), "0", font(30, "Bold"), WHITE, ka * kr, anchor="lm")
        draw_text(img, (bx1, 520), str(ANALOG_MAX), font(30, "Bold"), WHITE, ka * kr, anchor="rm")
        T.note(box, "analog panel", ka)
    kw = kin(lt, t_pwm, 0.5)
    T.scope(img, (1100, 620, 1800, 860), lt, "square", kw, GREEN, period=0.9)
    chip_at(img, "PWM", "សញ្ញា PWM · pulse-width modulation", (1450, 940), lt, t_pwm + 0.2, size=32)
    heading(img, "អាណាឡូក និង PWM", "Analog in (0–1023) + PWM out", lt)


# ================================================================ 13-14 power
POWER_BOARD = (760, 560, 12.0)


def scene_power(img, lt, dur):
    t_v = cue("power", "បីក្បៀសបី", dur)
    t_usb = cue("power", "យូអេសប៊ី", dur)
    t_bat = cue("power", "ប្រអប់ថ្ម", dur)
    t_3 = cue("power", "ផ្តល់តង់ស្យុង", dur)
    cx, cy, s = POWER_BOARD
    pl = mb_front(img, cx, cy, s, HEART)
    top = fpt(pl, (BW / 2, 0))
    ku = kin(lt, t_usb - 0.2, 0.6)
    usb_plug(img, (top[0], top[1] + 4 - 120 * (1 - ku)), ku, length=420)
    chip_at(img, "USB", "ខ្សែ USB", (top[0] - 250, 200), lt, t_usb, size=34)
    kb = kin(lt, t_bat, 0.6)
    jst = fpt(pl, (44.0, -0.5))
    battery_pack(img, 1540, 560, kb, wire_to=(jst[0], jst[1]) if kb > 0.5 else None)
    chip_at(img, "ថ្ម AAA ២ គ្រាប់ = 3 V", "2 × AAA battery pack", (1540, 780), lt, t_3, size=34)
    chip_at(img, "ប្រហែល " + LOGIC, "micro:bit works at about 3.3 V", (cx, 950), lt, t_v, size=36)
    heading(img, "ថាមពល", "Power supply", lt)


def scene_warning(img, lt, dur):
    t_w = cue("warning", "មិនត្រូវភ្ជាប់", dur)
    t_any = cue("warning", "ណាមួយ", dur)
    t_dmg = cue("warning", "ខូច", dur)
    cx, cy, s = 700, 470, 12.0
    pl = mb_front(img, cx, cy, s, None, pads={"3V": 0.6 + 0.4 * math.sin(lt * 6)} if lt > t_w else None)
    p3 = fpt(pl, pad_xy("3V"))
    kw = kin(lt, t_w - 0.4, 0.6)
    box = (1360, 680, 1700, 860)
    panel(img, box, kw, col=RED, fill=(40, 10, 12, 235))
    if kw > 0:
        draw_text(img, (1530, 750), "5 V", font(84, "Bold"), RED, kw, anchor="mm")
        draw_text(img, (1530, 825), "power supply", font(26, "Medium"), MUTED, kw, anchor="mm")
        T.note(box, "5v box", kw)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line([(1360, 770), (p3[0], 770), (p3[0], p3[1] + 20)], fill=(230, 70, 70, 255), width=8, joint="curve")
        paste_alpha(img, lay, (0, 0), kw)
    kx = kin(lt, t_w + 0.3, 0.4)
    red_x(img, ((p3[0] + 1360) / 2, 770), 70, kx)
    chip_at(img, "កុំភ្ជាប់ 5 V ទៅភីនណាមួយ!", "Never connect 5 V to 3V or any pin", (cx, 950), lt, t_any, size=36)
    chip_at(img, "អាចធ្វើឱ្យបន្ទះខូច", "It can damage the board", (1530, 300), lt, t_dmg, size=36)
    heading(img, "ប្រយ័ត្ន!", "Warning", lt)


# ================================================================ 15-16 Input -> Processing -> Output
IPO_BOX = [(150, 300, 630, 760), (720, 300, 1200, 760), (1290, 300, 1770, 760)]
IPO_TXT = [("អ៊ីនផុត", "Input"), ("ប្រូសេសស៊ីង", "Processing"), ("អោតផុត", "Output")]


def ipo(img, lt, active, shown=3, glow=1.0):
    for i, b in enumerate(IPO_BOX[:shown]):
        on = i == active
        col = AMBER if on else CYAN
        panel(img, b, 1.0, col=col, w=4 if on else 3)
        if on:
            g = T.light_layer(img)
            ImageDraw.Draw(g).rounded_rectangle(b, 20, outline=AMBER + (255,), width=10)
            T.bloom(img, g, 16, glow)
        cx = (b[0] + b[2]) / 2
        kh, en = IPO_TXT[i]
        draw_text(img, (cx, b[3] - 110), kh, font(46), WHITE, 1, anchor="mm")
        draw_text(img, (cx, b[3] - 55), en, font(30, "Medium"), MUTED, 1, anchor="mm")
        T.note((b[0] + 10, b[3] - 150, b[2] - 10, b[3] - 30), "ipo:" + en, 1)
        cy = b[1] + 170
        if i == 0:
            mb_front(img, cx - 80, cy, 3.6, None, press={"A": 1.0 if on and (lt % 1.2) < 0.4 else 0.0}, shadow=False)
            sun = T.light_layer(img)
            ImageDraw.Draw(sun).ellipse((cx + 70, cy - 40, cx + 150, cy + 40), fill=(255, 210, 90, 255))
            paste_alpha(img, sun, (0, 0), 1)
        elif i == 1:
            qfn(img, cx, cy, 170, 1.0, lt, glow=0.8 if on else 0.0, sub=CPU)
        else:
            mb_front(img, cx - 80, cy, 3.6, HEART if on or active is None else SMALL_HEART, shadow=False)
            waves(img, (cx + 70, cy), lt, 1.0 if on else 0.5, ang=0, spread=40, r0=10, r1=90, col=AMBER, w=5)
    for i in range(min(shown, 3) - 1):
        a, b = IPO_BOX[i], IPO_BOX[i + 1]
        pts = [(a[2] + 8, (a[1] + a[3]) / 2 - 60), (b[0] - 8, (a[1] + a[3]) / 2 - 60)]
        T.arrow(img, pts[0], pts[1], 1, MUTED, 5, 18)
        T.wire_pulse(img, pts, lt, ((lt * 0.9) % 1.0), CYAN, 1, w=1)


def scene_ipo(img, lt, dur):
    t_in = cue("ipo", "អ៊ីនផុត", dur)
    act = 0 if lt > t_in - 0.2 else None
    ipo(img, lt, act)
    chip_at(img, "បីដំណាក់កាល", "Three stages", (960, 900), lt, 0.4, size=36)
    heading(img, "របៀបដែល micro:bit ធ្វើការ", "How it works", lt)


def scene_ipo_out(img, lt, dur):
    t_out = cue("ipo_out", "អោតផុត", dur)
    act = 1 if lt < t_out - 0.2 else 2
    ipo(img, lt, act)
    chip_at(img, "តាមកម្មវិធីដែលយើងសរសេរ", "Follows our program", (960, 900), lt, 0.6, 1 - kin(lt, t_out - 0.3, 0.3), size=36)
    chip_at(img, "បំភ្លឺ LED · លេងសំឡេង", "Light LEDs · play sounds", (960, 900), lt, t_out, size=36)
    heading(img, "របៀបដែល micro:bit ធ្វើការ", "How it works", lt)


# ================================================================ 17-18 MicroPython + the editor
def browser(img, box, lt, a=1.0, send=0.0, progress=None):
    """Browser window with the micro:bit Python editor (address python.microbit.org)."""
    if a <= 0:
        return None
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(236, 239, 243, 250), outline=(150, 160, 170, 255), width=2)
    d.rounded_rectangle((x0, y0, x1, y0 + 64), 18, fill=(204, 210, 218, 255))
    d.rectangle((x0, y0 + 40, x1, y0 + 64), fill=(204, 210, 218, 255))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x0 + 20 + i * 28, y0 + 24, x0 + 36 + i * 28, y0 + 40), fill=c + (255,))
    d.rounded_rectangle((x0 + 130, y0 + 14, x1 - 30, y0 + 50), 18, fill=(250, 251, 252, 255))
    d.rectangle((x0, y0 + 64, x1, y0 + 120), fill=(36, 52, 110, 255))
    d.rectangle((x0, y0 + 120, x0 + 230, y1 - 18), fill=(226, 231, 238, 255))
    bx = (x0 + 20, y1 - 110, x0 + 330, y1 - 40)
    col = (60, 170, 90) if send > 0 else (90, 70, 170)
    d.rounded_rectangle(bx, 32, fill=col + (255,))
    if send > 0:
        d.rounded_rectangle((bx[0] - 6, bx[1] - 6, bx[2] + 6, bx[3] + 6), 36, outline=AMBER + (int(255 * send),), width=5)
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x0 + 150, y0 + 32), "https://" + EDITOR_URL, font(24, "Medium"), (60, 70, 80), a, anchor="lm")
    draw_text(img, (x0 + 30, y0 + 92), "micro:bit Python Editor", font(28, "Bold"), WHITE, a, anchor="lm")
    for i, t in enumerate(("Reference", "Ideas", "API")):
        draw_text(img, (x0 + 30, y0 + 170 + i * 56), t, font(26, "Medium"), (70, 80, 96), a, anchor="lm")
    draw_text(img, ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2), "Send to micro:bit", font(28, "Bold"), WHITE, a, anchor="mm")
    if progress is not None and progress > 0:
        lay = T.light_layer(img)
        dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle((bx[2] + 30, bx[1] + 26, x1 - 40, bx[1] + 44), 9, fill=(200, 206, 214, 255))
        dd.rounded_rectangle((bx[2] + 30, bx[1] + 26, bx[2] + 30 + (x1 - 70 - bx[2]) * min(1, progress), bx[1] + 44), 9,
                             fill=(60, 170, 90, 255))
        paste_alpha(img, lay, (0, 0), a)
    T.note(box, "browser", a)
    return (x0 + 250, y0 + 140, x1 - 20, y1 - 130)


def editor_code(img, area, lines, a=1.0, size=30, chars=None, active=None):
    """Code text inside the editor area (dark text on the light editor)."""
    x0, y0, x1, y1 = area
    f = mono(size)
    lh = size * 1.42
    left = 10 ** 9 if chars is None else int(chars)
    for i, ln in enumerate(lines):
        y = y0 + 10 + i * lh
        draw_text(img, (x0, y), f"{i + 1:>2}", f, (150, 160, 170), a, anchor="lt")
        if active is not None and i == active:
            hl = T.light_layer(img)
            ImageDraw.Draw(hl).rectangle((x0 + 60, y - 4, x1, y + lh - 6), fill=AMBER + (90,))
            paste_alpha(img, hl, (0, 0), a)
        txt = ln[:max(0, left)]
        left -= len(ln)
        if txt:
            draw_text(img, (x0 + 70, y), txt, f, (30, 40, 60), a, anchor="lt")


def scene_micropython(img, lt, dur):
    t_ed = cue("micropython", "យើងអាចសរសេរកូដ", dur)
    t_web = cue("micropython", "វេបប្រោស័រ", dur)
    t_inst = cue("micropython", "ដំឡើង", dur)
    k1 = 1 - ease_io(seg(lt, t_ed - 0.6, t_ed))
    if k1 > 0:
        CT.blur_in(img, (960, 360), "Python", font(110, "Bold"), MUTED, lt, 0.1)
        kk = kin(lt, 0.9, 0.7)
        T.arrow(img, (960, 450), (960, 540), k1 * kk, AMBER, 6, 22)
        CT.blur_in(img, (960, 640), "MicroPython", font(130, "Bold"), CYAN, lt, 1.0)
        qfn(img, 1540, 640, 170, k1 * kin(lt, 1.6), lt, glow=0.5, sub="microcontroller")
        T.note((560, 560, 1360, 720), "mp title", k1)
        chip_at(img, "Python ខ្នាតតូច", "A small Python for microcontrollers", (960, 860), lt, 1.4, k1, size=36)
    k2 = ease_io(seg(lt, t_ed - 0.4, t_ed + 0.3))
    if k2 > 0:
        area = browser(img, (180, 190, 1740, 900), lt, k2)
        editor_code(img, area, CODE_FIRST, k2, size=30)
        mb_front(img, 1470, 500, 5.6, scroll_leds("Hello", lt - t_ed), k2, shadow=False)     # the editor's simulator
        draw_text(img, (1470, 660), "Simulator", font(26, "Medium"), (70, 80, 96), k2, anchor="mm")   # inside the browser
        chip_at(img, "មិនចាំបាច់ដំឡើងអ្វីទាំងអស់", "Nothing to install", (1460, 980), lt, t_inst, k2, size=34)
        chip_at(img, EDITOR_URL, "នៅលើ Web Browser", (520, 980), lt, t_web, k2, size=34)
    heading(img, "MicroPython ជាអ្វី?", "What is MicroPython?", lt)


def scene_send(img, lt, dur):
    t_usb = cue("send", "យូអេសប៊ី", dur)
    t_btn = cue("send", "ចុចប៊ូតុង", dur)
    t_in = cue("send", "ដើម្បីបញ្ចូល", dur)
    pr = seg(lt, t_btn + 0.3, t_btn + 2.3)
    send = ease_io(seg(lt, t_btn, t_btn + 0.3)) * (1 - ease_io(seg(lt, t_btn + 2.3, t_btn + 2.8)))
    area = browser(img, (90, 190, 1150, 860), lt, 1.0, send=send, progress=pr if lt > t_btn else None)
    editor_code(img, area, CODE_FIRST, 1.0, size=24)
    done = lt > t_btn + 2.3
    pl = mb_front(img, 1530, 600, 10.0, scroll_leds("Hello", lt - t_btn - 2.3) if done else None)
    top = fpt(pl, (BW / 2, 0))
    ku = kin(lt, t_usb - 0.3, 0.6)
    pts = [(1150, 300), (1300, 300), (top[0], 300), (top[0], top[1] - 60)]
    if ku > 0:
        poly(img, pts, (70, 74, 82), 18, ku)
        usb_plug(img, (top[0], top[1] + 4), ku, length=60)
        if lt > t_btn + 0.3 and not done:
            T.wire_pulse(img, pts, lt, ((lt * 1.4) % 1.0), CYAN, 1.0, w=1)
    chip_at(img, "ខ្សែ USB", "USB cable", (1530, 200), lt, t_usb, size=34)
    chip_at(img, "Send to micro:bit", "ចុចប៊ូតុង Send", (620, 980), lt, t_btn, size=34)
    chip_at(img, "កម្មវិធីចូលទៅក្នុងបន្ទះ", "The program goes onto the board", (1450, 960), lt, t_in + 0.6, size=34)
    heading(img, "បញ្ចូលកម្មវិធី", "Send the program", lt)


# ================================================================ 19-20 first program
CODE_BOX = (90, 240, 1050, 240 + 58 + 10 * 30 * 1.42 + 20)


def scene_first_code(img, lt, dur):
    t_imp = cue("first_code", "ហ្វ្រម", dur)
    t_why = cue("first_code", "ដើម្បីនាំយក", dur)
    t_sc = cue("first_code", "ឌីសផ្លេ", dur)
    n1 = len(CODE_FIRST[0])
    typed = n1 * seg(lt, t_imp, t_imp + 1.2)
    if lt > t_sc:
        typed = n1 + len(CODE_FIRST[2]) * seg(lt, t_sc, t_sc + 1.4)
    act = 0 if lt < t_sc else 2
    code_panel(img, CODE_BOX, CODE_FIRST, lt, 1.0, chars=typed, title="main.py", size=30, active=act)
    run = lt > t_sc + 1.4
    mb_front(img, 1460, 560, 11.0, scroll_leds("Hello", lt - t_sc - 1.4) if run else None)
    chip_at(img, "នាំយកមុខងាររបស់ micro:bit", "import everything micro:bit can do", (570, 860), lt, t_why,
            1 - kin(lt, t_sc - 0.3, 0.3), size=32)
    chip_at(img, "បង្ហាញ Hello រំកិល", "display.scroll(\"Hello\")", (1460, 900), lt, t_sc + 1.2, size=32)
    heading(img, "កម្មវិធីដំបូង", "First program", lt)


def scene_first_loop(img, lt, dur):
    t_wh = cue("first_loop", "វ៉ាយល៍ ទ្រូ", dur)
    t_if = cue("first_loop", "ប្រសិនបើប៊ូតុង", dur)
    t_pr = cue("first_loop", "ត្រូវបានចុច", dur)
    t_ht = cue("first_loop", "បង្ហាញរូបបេះដូង", dur)
    act = 4 if lt < t_if else (5 if lt < t_ht else 6)
    if lt > t_ht + 1.6:
        act = 9 if (lt - t_ht) % 2.0 < 0.5 else 6
    code_panel(img, CODE_BOX, CODE_FIRST, lt, 1.0, title="main.py", size=30, active=act)
    pa = ease_io(seg(lt, t_pr, t_pr + 0.2))
    leds = HEART if lt > t_ht - 0.1 and pa > 0.5 else None
    pl = mb_front(img, 1460, 560, 11.0, leds, press={"A": pa})
    ba = fpt(pl, BTN["A"])
    T.callout(img, ba, (ba[0], 250), "ចុចប៊ូតុង A", "button_a.is_pressed()", lt, t_pr, 1.0, 32)
    kl = kin(lt, t_wh, 0.5)
    if kl > 0:
        x = CODE_BOX[0] + 14
        y0 = CODE_BOX[1] + 58 + 5 * 30 * 1.42 - 6
        y1 = CODE_BOX[1] + 58 + 10 * 30 * 1.42 - 10
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line([(x + 8, y0), (x, y0), (x, y1), (x + 8, y1)], fill=AMBER + (255,), width=4)
        paste_alpha(img, lay, (0, 0), kl)
    chip_at(img, "រង្វិលជុំ while True", "repeats forever", (570, 940), lt, t_wh, size=32)
    heading(img, "កម្មវិធីដំបូង", "First program", lt)


# ================================================================ 21-22 night light
NIGHT_BOARD = (560, 400, 11.0)
LED_AT = (560, 800, 250)          # LED icon centre + height


def night_rig(img, lt, dark, led_on, light):
    """Dark room overlay, board with the LED (+ resistor) on P0 -> GND, light-level gauge."""
    if dark > 0:
        lay = Image.new("RGBA", img.size, (2, 4, 16, int(175 * dark)))
        img.alpha_composite(lay)
    cx, cy, s = NIGHT_BOARD
    pl = mb_front(img, cx, cy, s)
    p0, gnd = fpt(pl, pad_xy("P0")), fpt(pl, pad_xy("GND"))
    lx, ly, lh = LED_AT
    sc = lh / 612
    leg_l, leg_r = (lx + (170 - 204) * sc, ly + (505 - 306) * sc), (lx + (237 - 204) * sc, ly + (505 - 306) * sc)
    yb = 990
    wire_a = [(p0[0], p0[1] + 30), (p0[0], yb), (leg_l[0], yb), leg_l]
    wire_b = [(gnd[0], gnd[1] + 30), (gnd[0], yb), (leg_r[0], yb), leg_r]
    poly(img, wire_a, (220, 70, 60), 7)
    poly(img, wire_b, (40, 40, 44), 9)
    poly(img, wire_b, (90, 94, 100), 5)
    resistor(img, (p0[0] + 50, yb), (p0[0] + 170, yb))
    T.part(img, LED_PNG, lx, ly, lh, 99, 0, 1.0, max_scale=sc, shadow=False)
    if led_on > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((lx - 60, ly - 120, lx + 60, ly + 10), fill=(255, 70, 50, 255))
        T.bloom(img, g, 60, 2.2 * led_on)
        paste_alpha(img, g, (0, 0), 0.35 * led_on)
    T.note((lx - 60, ly - lh / 2, lx + 60, ly + lh / 2), "led", 1)
    # gauge
    box = (1100, 170, 1820, 500)
    panel(img, box, 1.0)
    draw_text(img, (1460, 215), "display.read_light_level()", mono(30), MUTED, 1, anchor="mm")
    v = int(round(light))
    draw_text(img, (1340, 330), str(v), font(110, "Bold"), AMBER if v >= THRESH else CYAN, 1, anchor="mm")
    draw_text(img, (1600, 330), "0 – " + str(LIGHT_MAX), font(36, "Medium"), WHITE, 1, anchor="mm")
    bx0, bx1, by = 1150, 1770, 435
    lay = T.light_layer(img)
    dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle((bx0, by - 14, bx1, by + 14), 14, fill=(30, 50, 56, 255))
    dd.rounded_rectangle((bx0, by - 14, bx0 + (bx1 - bx0) * v / LIGHT_MAX, by + 14), 14, fill=AMBER + (255,))
    tx = bx0 + (bx1 - bx0) * THRESH / LIGHT_MAX
    dd.line(((tx, by - 30), (tx, by + 30)), fill=RED + (255,), width=4)
    paste_alpha(img, lay, (0, 0), 1)
    draw_text(img, (tx, by + 46), str(THRESH), font(24, "Bold"), RED, 1, anchor="mm")
    T.note(box, "gauge", 1)
    return pl


def scene_night(img, lt, dur):
    t_led = cue("night", "វាស់ពន្លឺ", dur)
    t_rng = cue("night", "សូន្យ ដល់", dur)
    dark = 0.75 * ease_io(seg(lt, 0.8, dur - 0.5))
    light = 210 - 150 * ease_io(seg(lt, 0.8, dur - 0.5))
    night_rig(img, lt, dark, 0.0, light)
    chip_at(img, "ភ្លើងពេលយប់ស្វ័យប្រវត្តិ", "Automatic night light", (1460, 620), lt, 0.3, size=36)
    chip_at(img, "LED screen វាស់ពន្លឺ", "The LED screen senses light", (1460, 770), lt, t_led, size=34)
    chip_at(img, "0 – 255", "light level", (1460, 910), lt, t_rng, size=34)
    heading(img, "ឧទាហរណ៍៖ ភ្លើងពេលយប់", "Example: night light", lt)


def scene_night_code(img, lt, dur):
    t_if = cue("night_code", "ប្រសិនបើពន្លឺ", dur)
    t_p0 = cue("night_code", "ភីសូន្យ", dur)
    t_day = cue("night_code", "ពេលភ្លឺវិញ", dur)
    day = ease_io(seg(lt, t_day, t_day + 1.0))
    dark = 0.75 * (1 - day)
    light = 60 - 18 * ease_io(seg(lt, 0, 1.0)) + 160 * day
    on = ease_io(seg(lt, t_p0 + 0.2, t_p0 + 0.5)) if light < THRESH else 0.0
    night_rig(img, lt, dark, on, light)
    act = 3 if lt < t_p0 else (4 if light < THRESH else 6)
    box = (1100, 560, 1820, 560 + 58 + 8 * 26 * 1.42 + 20)
    code_panel(img, box, CODE_NIGHT, lt, 1.0, title="night_light.py", size=26, active=act if lt > t_if - 0.2 else None)
    k = kin(lt, t_p0 + 0.3)
    if k > 0 and on > 0:
        p0 = fpt((NIGHT_BOARD[0] - BW * NIGHT_BOARD[2] / 2, NIGHT_BOARD[1] - BH * NIGHT_BOARD[2] / 2, NIGHT_BOARD[2]), pad_xy("P0"))
        T.wire_pulse(img, [(p0[0], p0[1] + 30), (p0[0], 990), (LED_AT[0] - 14, 990)], lt, ((lt * 0.8) % 1.0), AMBER, on, w=1)
    chip_at(img, "P0 = 1 → LED ភ្លឺ", "light < 50: LED on", (860, 110), lt, t_p0 + 0.3, on, size=30)
    heading(img, "ឧទាហរណ៍៖ ភ្លើងពេលយប់", "Example: night light", lt)


# ================================================================ 23 applications
APPS = [("ឧបករណ៍រាប់ជំហាន", "Step counter", "ឧបករណ៍រាប់ជំហាន"),
        ("ត្រីវិស័យឌីជីថល", "Digital compass", "ត្រីវិស័យឌីជីថល"),
        ("ដំណាំខ្វះទឹក", "Plant-water alarm", "ប្រព័ន្ធជូនដំណឹង"),
        ("ផ្ញើសារតាម Radio", "Radio messages", "ការផ្ញើសារ"),
        ("រថយន្តរ៉ូបូត", "Robot car", "រថយន្តរ៉ូបូត")]


def app_box(i):
    w, gap = 330, 24
    x0 = (1920 - (5 * w + 4 * gap)) / 2
    return (x0 + i * (w + gap), 250, x0 + i * (w + gap) + w, 780)


def scene_apps(img, lt, dur):
    for i, (kh, en, ph) in enumerate(APPS):
        t0 = cue("apps", ph, dur) - 0.2
        k = kin(lt, t0, 0.5)
        if k <= 0:
            continue
        b = app_box(i)
        panel(img, b, k, col=AMBER if lt < t0 + 1.5 else CYAN)
        cx, cy = (b[0] + b[2]) / 2, b[1] + 200
        if i == 0:
            mb_front(img, cx, cy - 20, 4.8, glyph("7"), k, shadow=False)
            footprints(img, b[0] + 50, cy + 110, 4, lt - t0, k, step=0.35)
        elif i == 1:
            compass_rose(img, cx, cy, 105, 30 * math.sin(lt * 0.9), k)
        elif i == 2:
            plant(img, cx - 30, cy + 20, 0.9, k, dry=0.5 + 0.5 * math.sin(lt * 1.2))
            water_drop(img, cx + 90, cy - 40, 22, k)
            red_x(img, (cx + 90, cy - 50), 34, k * (0.5 + 0.5 * math.sin(lt * 5)) * 0.6)
        elif i == 3:
            mb_front(img, b[0] + 70, cy, 2.4, HEART, k, shadow=False)
            mb_front(img, b[2] - 70, cy, 2.4, HEART if (lt % 1.6) > 1.2 else None, k, shadow=False)
            t = (lt % 1.6) / 1.6
            envelope(img, b[0] + 110 + (b[2] - b[0] - 220) * t, cy - 70, 54, k)
        else:
            robot_car(img, cx, cy + 20, 240, lt, k)
        draw_text(img, (cx, b[3] - 96), kh, font(32), WHITE, k, anchor="mm")
        draw_text(img, (cx, b[3] - 50), en, font(24, "Medium"), MUTED, k, anchor="mm")
        T.note((b[0] + 8, b[3] - 125, b[2] - 8, b[3] - 25), "app:" + kh, k)
    chip_at(img, "បង្កើតបានច្រើនជាមួយ micro:bit", "What can we build?", (960, 900), lt, 0.3, size=36)
    heading(img, "ការប្រើប្រាស់", "Real-world projects", lt)


# ================================================================ 24 recap, 25 outro + end card
RECAP = [("បន្ទះសៀគ្វីតូច", "A tiny board", "បន្ទះសៀគ្វីតូច", (330, 380)),
         ("ឧបករណ៍ចាប់សញ្ញា", "Sensors", "ឧបករណ៍ចាប់សញ្ញា", (330, 700)),
         ("អេក្រង់", "LED screen", "អេក្រង់", (1590, 380)),
         ("ឥតខ្សែ", "Radio + Bluetooth", "ការទំនាក់ទំនង", (1590, 700)),
         ("MicroPython · ឃើញលទ្ធផលភ្លាមៗ", "A few lines of code, results right away", "ជាមួយ", (960, 960))]


def scene_recap(img, lt, dur):
    mb_front(img, 960, 540, 11.0, scroll_leds("Hello", lt) if lt > 0.8 else HEART)
    for kh, en, ph, xy in RECAP:
        chip_at(img, kh, en, xy, lt, cue("recap", ph, dur), size=36)
    heading(img, "សង្ខេប", "Summary", lt)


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


def scene_outro(img, lt, dur):
    speak = dur - END_HOLD
    ka = 1 - ease_io(seg(lt, speak - 0.2, speak + 0.4))
    if ka > 0:
        mb_front(img, 560, 540, 12.0, HEART, ka)
        code_panel(img, (1000, 280, 1830, 280 + 58 + 10 * 28 * 1.42 + 20), CODE_FIRST, lt, ka, title="main.py", size=28)
        chip_at(img, "ចាប់ផ្តើមរៀនកូដ និងអេឡិចត្រូនិក", "A great place to start", (560, 920), lt, 0.6, ka, size=36)
        heading(img, "ចាប់ផ្តើមជាមួយ micro:bit", "Start with micro:bit", lt, ka)
    if lt >= speak:
        end_card(img, lt - speak)


SCENES = {"hook": scene_hook, "title": scene_title, "board": scene_board, "onboard": scene_onboard, "mcu": scene_mcu,
          "memory": scene_memory, "inputs": scene_inputs, "sensors": scene_sensors, "outputs": scene_outputs,
          "wireless": scene_wireless, "edge": scene_edge, "breakout": scene_breakout, "analog": scene_analog,
          "power": scene_power, "warning": scene_warning, "ipo": scene_ipo, "ipo_out": scene_ipo_out,
          "micropython": scene_micropython, "send": scene_send, "first_code": scene_first_code,
          "first_loop": scene_first_loop, "night": scene_night, "night_code": scene_night_code, "apps": scene_apps,
          "recap": scene_recap, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"mcu": "chip", "memory": "chip", "ipo": "ipo", "ipo_out": "ipo", "first_code": "code", "first_loop": "code",
            "night": "night", "night_code": "night"}
HARD_CUT_INTO = set()
