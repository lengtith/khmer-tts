"""Microcontroller lesson scenes, motion style 4 `lab`. fn(img, lt, dur), laid out from S.W / S.H (16:9 + 9:16).

Hero hardware: micro:bit V2 (back view, printed labels) + GPIO extension board (photos from the LDR pptx).
Parts: kit.seksaatech.com image icons. Language-agnostic: no code on screen.
"""
import functools, math, pathlib, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED  # noqa: E402
import clean_theme as CT  # noqa: E402

ASSETS = D / "assets"
MB = ASSETS / "microbit.png"          # 474x381
EB = ASSETS / "extension_board.png"   # 537x369, white bg keyed

# feature points in SOURCE pixels (measured on a grid overlay)
MB_XY = {"processor": (118, 160), "speaker": (232, 182), "P0": (50, 300), "P1": (138, 300), "P2": (232, 300),
         "reset": (310, 45), "usb": (235, 40), "edge": (237, 330)}
PIN_XY = {"P0": (478, 246), "P1": (454, 246), "P2": (431, 246)}
ROW_XY = {"GND": (240, 196), "VCC": (240, 220), "PIN": (240, 246)}
SLOT_Y = 300                          # extension-board y where the micro:bit edge sits in the slot
MB_EDGE_IN = 70                       # px of the micro:bit's gold edge hidden inside the slot (source px)

HOOK_THINGS = [("ម៉ាស៊ីនបោកខោអាវ", "Washing machine"), ("ឡមីក្រូវ៉េវ", "Microwave"), ("រ៉ូបូតប្រដាប់ក្មេងលេង", "Toy robot")]
ON_SCREEN = [k for k, _ in HOOK_THINGS] + [e for _, e in HOOK_THINGS] + [
    "មីក្រូកុងត្រូល័រ", "Microcontroller", "កុំព្យូទ័រតូច", "Tiny computer", "ជើងភ្ជាប់", "Pins", "GPIO",
    "បញ្ចូល ឬ បញ្ចេញ", "Input or Output", "P0", "P1", "P2", "P0 · P1 · P2", "GND", "VCC", "PIN", "ការក្លែងធ្វើ", "Tinkercad simulation"]
# every scene places its own chips/callouts
OWN_KEYWORDS = {"hook", "title", "processor", "memory", "flash", "ram", "pins", "gpio", "output", "input", "digital_out",
                "digital_in", "analog", "adc", "dac", "blink_intro", "blink_steps", "outro", "end"}


def vert():
    return S.H > S.W


@functools.lru_cache(maxsize=4)
def mb_flipped():
    return T.sprite(str(MB)).rotate(180)


# ---------------------------------------------------------------- geometry
def solo_geo():
    """micro:bit alone, centred in the upper stage (above the subtitle band)."""
    if not vert():
        s, cx, cy = 1.45, S.W / 2, 390
    else:
        s, cx, cy = 1.75, S.W / 2, 680
    return dict(mb=(cx, cy), s=s, h=381 * s, place=(cx - 474 * s / 2, cy - 381 * s / 2, s), scales=[s],
                bottom=cy + 381 * s / 2)


def dock_geo():
    """Extension board on top, micro:bit (flipped, edge up) pushed into its slot from below."""
    if not vert():
        s = 1.1
        bx, by = 520, 92                                     # board top-left
    else:
        s = 1.45
        bx, by = (S.W - 537 * s) / 2, 300
    board = (bx, by, s)
    mx = bx + (537 - 474) / 2 * s
    my = by + (SLOT_Y - MB_EDGE_IN) * s                      # flipped sprite top (edge) tucked into the slot
    return dict(board=board, mb_place=(mx, my, s), s=s, scales=[s, s],
                bottom=my + 381 * s, right=bx + 537 * s, left=bx)


def flip_xy(xy):
    """Source point on the unflipped micro:bit -> point on the 180°-rotated sprite."""
    return (474 - xy[0], 381 - xy[1])


def draw_dock(img, lt, rise=1.0, a=1.0, delay=0.0):
    """Draw docked hardware; rise 0 -> micro:bit 260 px below, 1 -> fully in the slot. -> geo."""
    g = dock_geo()
    mx, my, s = g["mb_place"]
    off = 260 * (1 - ease_io(rise))
    T.part(img, mb_flipped(), mx + 474 * s / 2, my + off + 381 * s / 2, 381 * s, lt, delay, a * clamp01(0.3 + rise),
           max_scale=s, shadow=False)
    bx, by, _ = g["board"]
    T.part(img, EB, bx + 537 * s / 2, by + 369 * s / 2, 369 * s, lt, delay, a, max_scale=s, key_white=True)
    return g


def board_pt(g, name):
    return T.to_canvas(g["board"], PIN_XY.get(name) or ROW_XY[name])


def finish(img):
    pass


def side_label(anchor, dx=360, dy=-60):
    """Label position for a callout: to the side in 16:9, above/below in 9:16 (kept inside the canvas)."""
    x, y = anchor
    if not vert():
        return (x + dx if x + dx < S.W - 300 else x - abs(dx), y + dy)
    return (x, y + dy)


# ================================================================ 00 hook
def scene_hook(img, lt, dur):
    v = vert()
    g = solo_geo()
    # the three everyday things appear, then fade as the micro:bit lands
    k_out = ease_io(seg(lt, dur * 0.62, dur * 0.8))
    for i, (kh, en) in enumerate(HOOK_THINGS):
        t0 = 0.3 + i * dur * 0.16
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        c = T.chip(kh, en, 58)
        if not v:
            x = S.W / 2 + (i - 1) * 580 - c.width / 2
            y = 400 - c.height / 2
        else:
            x = S.W / 2 - c.width / 2
            y = 480 + i * 260
        paste_alpha(img, c, (x, y + 20 * (1 - k)), k * (1 - k_out))
    t_mb = dur * 0.66
    if lt > t_mb:
        cx, cy = g["mb"]
        T.part(img, MB, cx, cy, g["h"], lt, t_mb, max_scale=g["s"])
        CT.blur_in(img, (cx, g["bottom"] + 70), "កុំព្យូទ័រតូច", font(60), WHITE, lt, t_mb + 0.4)
    finish(img)


# ================================================================ 01 title
def scene_title(img, lt, dur):
    v = vert()
    g = solo_geo()
    cx, cy = g["mb"]
    pl = T.part(img, MB, cx, cy, g["h"], 9.0, max_scale=g["s"])
    proc = T.to_canvas(pl, MB_XY["processor"])
    T.pin_ring(img, proc, lt, 0.3, AMBER, r=int(52 * g["s"]))
    ty = g["bottom"] + (85 if not v else 110)
    CT.title(img, "មីក្រូកុងត្រូល័រ", "Microcontroller", cx, ty, lt, 0.6, 96 if not v else 104)
    finish(img)


# ================================================================ 06 pins
def scene_pins(img, lt, dur):
    v = vert()
    rise = seg(lt, 0.4, 0.4 + max(1.2, dur * 0.35))
    g = draw_dock(img, lt, rise)
    T.title_chip(img, "ជើងភ្ជាប់", "Pins", lt)
    t_rows = 0.6 + max(1.2, dur * 0.35)
    for i, row in enumerate(("GND", "VCC", "PIN")):
        k = ease_out(seg(lt, t_rows + i * 0.35, t_rows + i * 0.35 + 0.4))
        if k <= 0:
            continue
        x0, y0 = board_pt(g, row)
        bx, by, s = g["board"]
        lay = T.light_layer(img)
        col = {"GND": (200, 200, 200), "VCC": (255, 90, 90), "PIN": CYAN}[row]
        ImageDraw.Draw(lay).rounded_rectangle((bx + 40 * s, y0 - 11 * s, bx + 492 * s, y0 + 11 * s), 10,
                                              outline=col + (255,), width=3)
        T.bloom(img, lay, 8, 0.8 * k)
        paste_alpha(img, lay, (0, 0), k)
    pin_row = board_pt(g, "PIN")
    if not v:   # 9:16: the board fills the width; the title chip names the pins
        T.callout(img, (g["right"] - 30, pin_row[1]), (g["right"] + 160, pin_row[1] + 150), "ជើងភ្ជាប់", "Pins",
                  lt, t_rows + 1.0, size=46)
    finish(img)


# ================================================================ 07 gpio
# micro:bit V2: P0, P1, P2 (also P3, P4, P10 — "AIN" on the extension board) read analog; no pin outputs true analog
GPIO_NOTE = ("P0 · P1 · P2 = ឌីជីថល + អាណាឡូក", "P0 · P1 · P2: Digital + Analog in")
ON_SCREEN += list(GPIO_NOTE)


def scene_gpio(img, lt, dur):
    v = vert()
    g = draw_dock(img, 9.0, 1.0)
    T.title_chip(img, "ជីភីអាយអូ", "GPIO", lt)
    step = max(0.5, dur * 0.12)
    s = g["s"]
    for i, p in enumerate(("P0", "P1", "P2")):
        t0 = 0.4 + i * step
        xy = board_pt(g, p)
        col = AMBER if p == "P0" else CYAN
        T.pin_ring(img, xy, lt, t0, col, r=int(12 * s))
        if not v:   # chips fan out to the right of the board
            lab = (g["right"] + 150, xy[1] - 170 + i * 110)
            T.callout(img, xy, lab, p, None, lt, t0, size=40)
    if v:           # one chip for the three numbered pins, above-left of the header row
        k = ease_out(seg(lt, 0.4 + 2 * step, 0.8 + 2 * step))
        if k > 0:
            c = T.chip("P0 · P1 · P2", None, 44)
            p1 = board_pt(g, "P1")
            paste_alpha(img, c, (p1[0] - c.width - 40, g["board"][1] - c.height - 16), k)
            T.arrow(img, (p1[0] - 40, g["board"][1] - 16), (p1[0] - 4, p1[1] - 16 * s), k, CYAN, 3, 12)
    t_io = 0.6 + 3 * step
    k = ease_out(seg(lt, t_io, t_io + 0.5))
    if k > 0:
        if not v:
            x0, y = g["right"] + 60, board_pt(g, "P0")[1] + 230
            T.arrow(img, (x0, y - 18), (x0 + 190, y - 18), k, AMBER, 5, 18)
            T.arrow(img, (x0 + 190, y + 18), (x0, y + 18), k, CYAN, 5, 18)
            c = T.chip("បញ្ចូល ឬ បញ្ចេញ", "Input or Output", 46)
            paste_alpha(img, c, (x0 + 220, y - c.height / 2), k)
            chip_at(img, *GPIO_NOTE, (x0, y + 130), lt, t_io + 0.8, size=34, anchor="lm")
        else:
            y0 = g["bottom"] + 20
            T.arrow(img, (S.W / 2 - 260, y0 + 20), (S.W / 2 - 120, y0 + 20), k, AMBER, 5, 18)
            T.arrow(img, (S.W / 2 - 120, y0 + 60), (S.W / 2 - 260, y0 + 60), k, CYAN, 5, 18)
            c = T.chip("បញ្ចូល ឬ បញ្ចេញ", "Input or Output", 44)
            paste_alpha(img, c, (S.W / 2 - 90, y0 + 40 - c.height / 2), k)
            chip_at(img, *GPIO_NOTE, (S.W / 2, y0 + 165), lt, t_io + 0.8, size=34)
    finish(img)


# ================================================================ shared bits
LED = ASSETS / "LED-icon.png"                 # 408x612, dome centre ~ (204, 150)
SWITCH = ASSETS / "Electronic-Switch.png"     # 423x522
TEMP = ASSETS / "Temperature-Sensor.png"      # 500x500
MOTOR = ASSETS / "DC-Motor.png"               # 407x461
POT = ASSETS / "Potentiometer.png"            # 612x408
LED_HEAD = (204, 150)
WIRE = {"P0": (255, 200, 70), "P1": (90, 230, 140), "P2": (255, 120, 90)}


def put(img, src, cx, cy, h, lt, delay=0.0, a=1.0):
    sp = T.sprite(str(src))
    return T.part(img, src, cx, cy, h, lt, delay, a, max_scale=min(T.UPSCALE_MAX, h / sp.height))


def led_glow(img, place, on, a=1.0):
    if on <= 0 or a <= 0:
        return
    x, y = T.to_canvas(place, LED_HEAD)
    lay = T.light_layer(img)
    r = 90 * place[2]
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=(255, 60, 50, 255))
    T.bloom(img, lay, 40, 1.6 * on * a)
    T.bloom(img, lay, 12, 0.6 * on * a)


def board_left_geo():
    """Upright micro:bit on the left (16:9) / top (9:16) with room for parts beside/below it."""
    if not vert():
        s, cx, cy = 1.15, 520, 400
    else:
        s, cx, cy = 1.35, S.W / 2, 545
    return dict(mb=(cx, cy), s=s, h=381 * s, place=(cx - 474 * s / 2, cy - 381 * s / 2, s))


def draw_board(img, g, lt=9.0, a=1.0):
    return T.part(img, MB, *g["mb"], g["h"], lt, a=a, max_scale=g["s"])


def pad(place, p):
    return T.to_canvas(place, MB_XY[p])


def route(p0, p1, i, v):
    """Wire from a micro:bit edge pad down and across to a part."""
    if not v:
        y = p0[1] + 90 + i * 40
        return [p0, (p0[0], y), (p1[0] - 120, y), (p1[0] - 120, p1[1]), p1]
    y = p0[1] + 110 + i * 40
    return [p0, (p0[0], y), (p1[0], y), p1]


def chip_at(img, kh, en, xy, lt, delay=0.0, a=1.0, size=40, anchor="mm"):
    k = ease_out(seg(lt, delay, delay + 0.45))
    if k <= 0 or a <= 0:
        return None
    c = T.chip(kh, en, size)
    x = xy[0] - c.width / 2 if anchor[0] == "m" else (xy[0] if anchor[0] == "l" else xy[0] - c.width)
    paste_alpha(img, c, (x, xy[1] - c.height / 2 + 10 * (1 - k)), k * a)
    T.note((x, xy[1] - c.height / 2, x + c.width, xy[1] + c.height / 2), kh, k * a)
    return c


# scenes that share one layout: one continuous camera push-in (lab_theme.zoom_at), no re-entrance at the cut
GROUP_OF = {"hook": "chip", "title": "chip", "processor": "chip", "memory": "chip", "flash": "chip", "ram": "chip",
            "pins": "dock", "gpio": "dock", "output": "io", "input": "io", "digital_out": "digital",
            "digital_in": "digital", "adc": "conv", "dac": "conv", "blink_intro": "blink", "blink_steps": "blink"}


HARD_CUT_INTO = {"processor"}   # starts on the title's last frame: board glides, title text fades out in-scene


# ================================================================ 02-05 inside the chip
def chip_geo():
    if not vert():
        s, mb = 1.0, (420, 430)
        panel = (800, 140, 1820, 880)
    else:
        s, mb = 1.2, (S.W / 2, 450)
        panel = (90, 800, 990, 1420)
    return dict(s=s, mb=mb, panel=panel, place=(mb[0] - 474 * s / 2, mb[1] - 381 * s / 2, s))


def processor_mb_place(lt):
    """micro:bit glides from where the title scene left it to its place beside the x-ray panel."""
    a, b = solo_geo()["place"], chip_geo()["place"]
    k = ease_io(seg(lt, 0.0, 0.9))
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def _xray(img, g, lt, a=1.0, glide=False):
    """micro:bit + lines from its processor opening into a glass panel."""
    if glide:
        x0, y0, s = processor_mb_place(lt)
        pl = T.part(img, MB, x0 + 237 * s, y0 + 190.5 * s, 381 * s, 9.0, max_scale=s)
        lt = lt - 0.7            # panel opens once the board has arrived
    else:
        pl = T.part(img, MB, *g["mb"], 381 * g["s"], 9.0, max_scale=g["s"])
    proc = T.to_canvas(pl, MB_XY["processor"])
    T.pin_ring(img, proc, max(lt, 0.4), 0.0, AMBER, r=int(40 * pl[2]))
    k = ease_out(seg(lt, 0.2, 0.8))
    x0, y0, x1, y1 = g["panel"]
    if k > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for cx, cy in ((x0, y0), (x0, y1)) if not vert() else ((x0, y0), (x1, y0)):
            d.line((proc, (proc[0] + (cx - proc[0]) * k, proc[1] + (cy - proc[1]) * k)), fill=AMBER + (150,), width=2)
        paste_alpha(img, lay, (0, 0), a)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(g["panel"], 26, fill=(10, 18, 22, 230), outline=AMBER + (170,), width=2)
        paste_alpha(img, lay, (0, 0), k * a)
    return k


def _panel_boxes(g):
    x0, y0, x1, y1 = g["panel"]
    w, h = x1 - x0, y1 - y0
    if not vert():
        proc = (x0 + 60, y0 + 70, x0 + w * 0.42, y1 - 70)
        mem = (x0 + w * 0.56, y0 + 70, x1 - 60, y1 - 70)
    else:
        proc = (x0 + 50, y0 + 40, x1 - 50, y0 + h * 0.4)
        mem = (x0 + 50, y0 + h * 0.55, x1 - 50, y1 - 40)
    return proc, mem


def _split(mem):
    x0, y0, x1, y1 = mem
    if not vert():
        m = (y0 + y1) / 2
        return (x0, y0, x1, m - 14), (x0, m + 14, x1, y1)
    m = (x0 + x1) / 2
    return (x0, y0, m - 14, y1), (m + 14, y0, x1, y1)


def _steps_ticker(img, box, lt, a=1.0):
    """Three program steps lighting in turn inside the processor block."""
    x0, y0, x1, y1 = box
    n = 3
    active = int(lt / 0.6) % n
    bw = (x1 - x0 - 60) / n
    for i in range(n):
        bx = x0 + 30 + i * bw
        r = (bx + 6, y1 - 90, bx + bw - 6, y1 - 30)
        T.block(img, r, "១២៣"[i], None, a, AMBER if i == active else MUTED, glow=0.8 if i == active else 0, size=30)


def _mem_bits(img, box, lt, a=1.0, fill=1.0, col=CYAN, seed=0):
    """Rows of bits inside a memory block; fill 0 -> empty."""
    if fill <= 0 or a <= 0:
        return
    from res_scenes import numfont
    x0, y0, x1, y1 = box
    rows = 3
    f = numfont(26)
    pat = "1011001110100101101001110010110"
    for r in range(rows):
        y = y1 - 30 - (rows - r) * 32
        txt = pat[(r * 7 + seed) % 11:][: int((x1 - x0 - 40) / 17)]
        draw_text(img, ((x0 + x1) / 2, y), txt, f, col, a * fill * 0.85, anchor="mm")


def scene_processor(img, lt, dur):
    a = 1 - ease_io(seg(lt, 0.0, 0.4))
    if a > 0:                    # the title scene's words leave first (hard cut, no dissolve)
        sg = solo_geo()
        ty = sg["bottom"] + (85 if not vert() else 110)
        size = 96 if not vert() else 104
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        CT.title(lay, "មីក្រូកុងត្រូល័រ", "Microcontroller", sg["mb"][0], ty, 9.0, 0.6, size)   # same as scene_title
        paste_alpha(img, lay, (0, 0), a)
    g = chip_geo()
    k = _xray(img, g, lt, glide=True)
    proc, _ = _panel_boxes(g)
    if k > 0.3:
        T.block(img, proc, "ប្រូសេសស័រ", "Processor", k, AMBER, glow=0.6, size=44, top=True)
        _steps_ticker(img, proc, lt, k)
    T.title_chip(img, "ប្រូសេសស័រ", "Processor", lt)


def scene_memory(img, lt, dur):
    g = chip_geo()
    _xray(img, g, 9.0)
    proc, mem = _panel_boxes(g)
    T.block(img, proc, "ប្រូសេសស័រ", "Processor", 1.0, AMBER, size=44, top=True)
    _steps_ticker(img, proc, lt)
    k = ease_out(seg(lt, 0.4, 1.0))
    if k > 0:
        T.block(img, mem, "អង្គចងចាំ", "Memory", k, CYAN, glow=0.5, size=44, top=True)
        _mem_bits(img, mem, lt, k * (1 - 0.75 * seg(lt, dur * 0.3, dur * 0.35)))   # dim under the chips
        if not vert():
            ym = (proc[1] + proc[3]) / 2
            T.arrow(img, (proc[2] + 10, ym - 16), (mem[0] - 10, ym - 16), k, MUTED, 3, 12)
            T.arrow(img, (mem[0] - 10, ym + 16), (proc[2] + 10, ym + 16), k, MUTED, 3, 12)
        else:
            xm = (proc[0] + proc[2]) / 2
            T.arrow(img, (xm - 16, proc[3] + 8), (xm - 16, mem[1] - 8), k, MUTED, 3, 12)
            T.arrow(img, (xm + 16, mem[1] - 8), (xm + 16, proc[3] + 8), k, MUTED, 3, 12)
    if dur > 3:
        c1 = ("កម្មវិធី", "Program")
        c2 = ("ក្រដាសព្រាង", "Scratchpad")
        cx = (mem[0] + mem[2]) / 2
        y = (mem[1] + mem[3]) / 2 - 40
        if not vert():
            chip_at(img, *c1, (cx - 150, y + 70), lt, dur * 0.35, size=30)
            chip_at(img, *c2, (cx + 150, y + 70), lt, dur * 0.6, size=30)
        else:
            chip_at(img, *c1, (cx - 190, y + 60), lt, dur * 0.35, size=30)
            chip_at(img, *c2, (cx + 190, y + 60), lt, dur * 0.6, size=30)
    T.title_chip(img, "អង្គចងចាំ", "Memory", lt)


def _power_chip(img, g, lt, off_k):
    """Power indicator under the micro:bit: green ON -> red OFF."""
    pl = g["place"]
    x = g["mb"][0]
    y = pl[1] + 381 * pl[2] + (60 if not vert() else 50)
    if off_k < 0.5:
        chip_at(img, "មានភ្លើង", "Power ON", (x, y), 9.0, size=34)
    else:
        c = T.chip("ដាច់ភ្លើង", "Power OFF", 34)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x - c.width / 2 - 4, y - c.height / 2 - 4, x + c.width / 2 + 4,
                                               y + c.height / 2 + 4), 20, outline=T.RED + (255,), width=4)
        paste_alpha(img, lay, (0, 0), 1.0)
        paste_alpha(img, c, (x - c.width / 2, y - c.height / 2), 1.0)


def blocks_alpha(focus, lt):
    """Flash/RAM blocks appear in the Flash scene; the RAM scene continues with them already on screen."""
    return 1.0 if focus == "ram" else ease_out(seg(lt, 0.2, 0.8))


def power_off(focus, lt, dur):
    """0 = powered, 1 = unplugged. Power cuts at half-time; the Flash scene plugs back in before its cut, so the
    RAM scene (which starts powered) follows on without a jump."""
    t_off = dur * 0.5
    off = seg(lt, t_off, t_off + 0.3)
    if focus == "flash":
        off *= 1 - seg(lt, dur * 0.85, dur * 0.85 + 0.2)
    return off


def _flash_ram(img, lt, dur, focus):
    g = chip_geo()
    _xray(img, g, 9.0)
    proc, mem = _panel_boxes(g)
    fl, ram = _split(mem)
    t_off = dur * 0.5
    off = power_off(focus, lt, dur)
    dim = 1 - 0.55 * off * (1 - seg(lt, t_off + 1.2, t_off + 1.6))      # power flicker
    T.block(img, proc, "ប្រូសេសស័រ", "Processor", 0.5 * dim + 0.2, MUTED, size=40, top=True)
    ka = blocks_alpha(focus, lt)
    T.block(img, fl, "ហ្វ្លាស", "Flash · 512 KB", ka, AMBER, glow=0.9 if focus == "flash" else 0.0, size=40, top=True)
    _mem_bits(img, fl, lt, ka, 1.0, AMBER, 3)
    ram_fill = 1.0 if focus == "flash" else 1 - ease_io(seg(lt, t_off + 0.2, t_off + 1.2))
    T.block(img, ram, "រ៉េម", "RAM · 128 KB", ka * (dim if focus == "ram" else 1), CYAN,
            glow=0.9 if focus == "ram" else 0.0, size=40, top=True)
    _mem_bits(img, ram, lt, ka, ram_fill, CYAN, 5)
    _power_chip(img, g, lt, off)
    if lt > t_off + 0.6:
        box = fl if focus == "flash" else ram
        kh, en, col = (("រក្សាទុក", "Kept", T.GREEN) if focus == "flash" else ("លុបចោល", "Erased", T.RED))
        cx = (box[0] + box[2]) / 2
        chip_at(img, kh, en, (cx, box[3] - 70), lt, t_off + 0.6, size=34)
    T.title_chip(img, *(("ហ្វ្លាស", "Flash") if focus == "flash" else ("រ៉េម", "RAM")), lt)


def scene_flash(img, lt, dur):
    _flash_ram(img, lt, dur, "flash")


def scene_ram(img, lt, dur):
    _flash_ram(img, lt, dur, "ram")


# ================================================================ 08-09 outputs / inputs
def _parts_layout(n):
    if not vert():
        ys = [240, 600] if n == 2 else [170, 440, 710]
        return [(1300, y) for y in ys], (300 if n == 2 else 240)
    xs = [200, 540, 880] if n == 3 else [300, 780]
    return [(x, 1180) for x in xs], 250


def _io_scene(img, lt, dur, items, inp):
    v = vert()
    g = board_left_geo()
    pl = draw_board(img, g)
    pos, h = _parts_layout(len(items))
    pads = ["P0", "P1", "P2"]
    for i, (src, kh, en) in enumerate(items):
        t0 = 0.3 + i * dur * 0.18
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        cx, cy = pos[i]
        ppl = put(img, src, cx, cy, h, lt, t0)
        pw = T.sprite(str(src)).width * ppl[2]
        p0 = pad(pl, pads[i])
        end = (cx - pw / 2 - 10, cy) if not v else (cx, cy - h / 2 - 10)
        pts = route(p0, end, i, v)
        ph = ((lt - t0) / 1.4) % 1.0
        T.wire_pulse(img, pts, lt, ph if lt > t0 + 0.5 else -1, WIRE[pads[i]], k, reverse=inp)
        lab = (cx + pw / 2 + 20, cy) if not v else (cx, cy + h / 2 + 40)
        chip_at(img, kh, en, lab, lt, t0 + 0.3, size=32, anchor="lm" if not v else "mm")
        if src == LED:
            led_glow(img, ppl, 0.5 + 0.5 * math.sin(lt * 5), k)
    T.title_chip(img, *(("ការបញ្ចូល", "Input") if inp else ("ការបញ្ចេញ", "Output")), lt)
    return pl


def scene_output(img, lt, dur):
    pl = _io_scene(img, lt, dur, [(LED, "អិលអ៊ីឌី", "LED"), (MOTOR, "ម៉ូទ័រ", "Motor")], False)
    t_sp = dur * 0.5
    spk = pad(pl, "speaker")
    lab = (spk[0], spk[1] - 230) if not vert() else (spk[0] - 260, spk[1] - 150)
    T.callout(img, spk, lab, "ឧបាល័រ", "Speaker", lt, t_sp, size=34)


def scene_input(img, lt, dur):
    _io_scene(img, lt, dur, [(SWITCH, "កុងតាក់", "Switch"), (TEMP, "សេនស័រកម្តៅ", "Temperature sensor"),
                             (POT, "ប៉ូតង់ស្យូម៉ែត្រ", "Potentiometer")], True)


# ================================================================ 10-11 digital
def _digital_geo():
    if not vert():
        return dict(board=dict(mb=(420, 400), s=1.0, h=381, place=(420 - 237, 400 - 190.5, 1.0)),
                    part=(960, 400), ph=330, scope=(1230, 230, 1820, 560), state=(1525, 650))
    return dict(board=dict(mb=(S.W / 2, 500), s=1.2, h=457, place=(S.W / 2 - 284.4, 500 - 228.6, 1.2)),
                part=(260, 1040), ph=330, scope=(450, 880, 1010, 1180), state=(730, 1290))


def scene_digital_out(img, lt, dur):
    v = vert()
    g = _digital_geo()
    pl = draw_board(img, g["board"])
    on = 1.0 if (lt % 1.2) < 0.6 else 0.0
    lp = put(img, LED, *g["part"], g["ph"], 9.0)
    p0 = pad(pl, "P0")
    end = (g["part"][0] - 70, g["part"][1] + 40) if not v else (g["part"][0], g["part"][1] - g["ph"] / 2 - 10)
    pts = [p0, (p0[0], p0[1] + 70), (end[0], p0[1] + 70), end] if not v else [p0, (p0[0], p0[1] + 100), (end[0], p0[1] + 100), end]
    T.wire_pulse(img, pts, lt, 0.5 if on else -1, WIRE["P0"])
    T.pin_ring(img, p0, lt, 0.2, AMBER, r=24)
    led_glow(img, lp, on)
    T.scope(img, g["scope"], lt, "square", period=1.2)
    kh, en = ("បើក", "ON") if on else ("បិទ", "OFF")
    chip_at(img, kh, en, g["state"], 9.0, size=40)
    chip_at(img, "P0", None, (p0[0] - (60 if not v else 70), p0[1] + 10), 9.0, size=30)
    T.title_chip(img, "ការបញ្ចេញឌីជីថល", "Digital Output", lt)


def scene_digital_in(img, lt, dur):
    v = vert()
    g = _digital_geo()
    pl = draw_board(img, g["board"])
    pressed = (lt % 1.6) < 0.8
    sp = put(img, SWITCH, *g["part"], g["ph"] * (0.95 if pressed else 1.0), 9.0)
    p1 = pad(pl, "P1")
    end = (g["part"][0] - 90, g["part"][1] + 40) if not v else (g["part"][0], g["part"][1] - g["ph"] / 2 - 10)
    pts = [p1, (p1[0], p1[1] + 70), (end[0], p1[1] + 70), end] if not v else [p1, (p1[0], p1[1] + 100), (end[0], p1[1] + 100), end]
    T.wire_pulse(img, pts, lt, ((lt % 1.6) / 0.8) if pressed else -1, WIRE["P1"], reverse=True)
    T.pin_ring(img, p1, lt, 0.2, CYAN, r=24)
    T.scope(img, g["scope"], lt, "square", period=1.6)
    kh, en = ("ចុច", "Pressed") if pressed else ("មិនចុច", "Released")
    chip_at(img, kh, en, g["state"], 9.0, size=40)
    chip_at(img, "P1", None, (p1[0] + (0 if not v else 0), p1[1] + 60), 9.0, size=30)
    T.title_chip(img, "ការបញ្ចូលឌីជីថល", "Digital Input", lt)


# ================================================================ 12 analog
def scene_analog(img, lt, dur):
    v = vert()
    if not v:
        tp, th, bar, scope, chipxy = (480, 360), 440, (220, 680, 740, 726), (960, 170, 1820, 640), (1390, 760)
    else:
        tp, th, bar, scope, chipxy = (S.W / 2, 450), 330, (200, 720, 880, 760), (110, 860, 970, 1200), (S.W / 2, 1310)
    put(img, TEMP, *tp, th, lt)
    # smooth temperature bar: blue -> red with a gliding marker
    k = ease_out(seg(lt, 0.4, 0.9))
    if k > 0:
        x0, y0, x1, y1 = bar
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for i in range(int(x1 - x0)):
            u = i / (x1 - x0)
            d.line(((x0 + i, y0), (x0 + i, y1)), fill=(int(60 + 195 * u), int(140 - 60 * u), int(255 - 205 * u), 255))
        paste_alpha(img, lay, (0, 0), k)
        u = 0.5 + 0.42 * math.sin(lt * 1.3)
        mx = x0 + (x1 - x0) * u
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).polygon([(mx, y0 - 6), (mx - 14, y0 - 30), (mx + 14, y0 - 30)], fill=WHITE + (255,))
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x0, y1 + 34), "ត្រជាក់", font(30), (120, 170, 255), k, anchor="lm")
        draw_text(img, (x1, y1 + 34), "ក្តៅ", font(30), (255, 120, 90), k, anchor="rm")
    T.scope(img, scope, lt, "sine", a=ease_out(seg(lt, dur * 0.35, dur * 0.35 + 0.5)), col=T.AMBER, period=2.4)
    chip_at(img, "ប្រែប្រួលជានិច្ច", "Analog", chipxy, lt, dur * 0.7, size=40)
    T.title_chip(img, "អាណាឡូក", "Analog", lt)


# ================================================================ 13-14 ADC / DAC
def conv_geo():
    if not vert():
        s, mb = 1.3, (720, 400)
    else:
        s, mb = 1.5, (S.W / 2, 520)
    return dict(s=s, mb=mb, place=(mb[0] - 474 * s / 2, mb[1] - 381 * s / 2, s))


def mb_box():
    g = conv_geo()
    x0, y0, s = g["place"]
    return (x0, y0, x0 + 474 * s, y0 + 381 * s)


def adc_box():
    g = conv_geo()
    cx, cy = T.to_canvas(g["place"], (300, 160))
    return (cx - 95, cy - 42, cx + 95, cy + 42)


def dac_box():
    x0, y0, x1, y1 = mb_box()
    if not vert():
        return (x1 + 80, (y0 + y1) / 2 - 45, x1 + 300, (y0 + y1) / 2 + 45)
    return (S.W / 2 - 110, y1 + 50, S.W / 2 + 110, y1 + 140)


def scene_adc(img, lt, dur):
    v = vert()
    g = conv_geo()
    T.part(img, MB, *g["mb"], 381 * g["s"], 9.0, max_scale=g["s"])
    ab = adc_box()
    k = ease_out(seg(lt, 0.3, 0.8))
    T.block(img, ab, "ADC", None, k, AMBER, glow=0.9, size=40)
    if not v:
        sc_box = (1300, 200, 1840, 470)
        tp = (1570, 680)
    else:
        sc_box = (140, 1000, 940, 1260)
        tp = None
    T.scope(img, sc_box, lt, "sine", a=k, col=AMBER, period=2.4)
    if tp:
        put(img, TEMP, *tp, 260, lt, 0.2)
        T.arrow(img, (tp[0], tp[1] - 140), (tp[0], sc_box[3] + 16), k, MUTED, 3, 12)
    ka = ease_out(seg(lt, dur * 0.3, dur * 0.3 + 0.6))
    if not v:
        T.arrow(img, (sc_box[0] - 16, (sc_box[1] + sc_box[3]) / 2), (ab[2] + 12, (ab[1] + ab[3]) / 2), ka, AMBER, 5, 18)
        bx = (ab[0] - 10, ab[3] + 40)
    else:
        T.arrow(img, ((sc_box[0] + sc_box[2]) / 2, sc_box[1] - 16), ((ab[0] + ab[2]) / 2, mb_box()[3] + 14), ka, AMBER, 5, 18)
        bx = (ab[0] - 10, ab[3] + 40)
    T.bits(img, bx, lt, ka, "1010110", 40, dur * 0.45, CYAN)
    chip_at(img, "មានស្រាប់ក្នុងមីក្រូប៊ីត", "Built into micro:bit",
            ((mb_box()[0] + mb_box()[2]) / 2, mb_box()[1] - 40) if not v else (790, mb_box()[3] + 90), lt, dur * 0.7,
            size=32)
    T.title_chip(img, "អាណាឡូក → លេខ", "ADC", lt)


def scene_dac(img, lt, dur):
    v = vert()
    g = conv_geo()
    T.part(img, MB, *g["mb"], 381 * g["s"], 9.0, max_scale=g["s"])
    x0, y0, x1, y1 = mb_box()
    db = dac_box()
    k = ease_out(seg(lt, 0.3, 0.8))
    if not v:
        T.bits(img, (x1 - 230, (y0 + y1) / 2 - 70), lt, k, "1010110", 36, 0.2, CYAN)
        T.arrow(img, (x1 - 20, (y0 + y1) / 2), (db[0] - 12, (y0 + y1) / 2), k, CYAN, 5, 18)
        sc_box = (db[0] - 60, db[3] + 90, 1840, db[3] + 360)
        T.arrow(img, ((db[0] + db[2]) / 2, db[3] + 10), ((db[0] + db[2]) / 2, sc_box[1] - 10), k, AMBER, 4, 16)
    else:
        T.arrow(img, (S.W / 2, y1 - 20), (S.W / 2, db[1] - 10), k, CYAN, 5, 18)
        sc_box = (140, db[3] + 60, 940, db[3] + 300)
        T.arrow(img, (S.W / 2, db[3] + 6), (S.W / 2, sc_box[1] - 8), k, AMBER, 4, 16)
    # dashed outline = a separate chip, outside the board
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    bx0, by0, bx1, by1 = db[0] - 18, db[1] - 18, db[2] + 18, db[3] + 18
    for i in range(0, int(bx1 - bx0), 22):
        d.line(((bx0 + i, by0), (min(bx1, bx0 + i + 12), by0)), fill=MUTED + (200,), width=2)
        d.line(((bx0 + i, by1), (min(bx1, bx0 + i + 12), by1)), fill=MUTED + (200,), width=2)
    paste_alpha(img, lay, (0, 0), k)
    T.block(img, db, "DAC", None, k, AMBER, glow=0.9, size=40)
    T.scope(img, sc_box, lt, "sine", a=k, col=AMBER, period=2.4)
    cy = sc_box[3] + 50
    chip_at(img, "សំឡេង", "Sound", ((sc_box[0] + sc_box[2]) / 2, cy) if not v else (S.W / 2, cy), lt, dur * 0.3, size=32)
    note = ("បន្ទះខ្លះមាននៅខាងក្នុង · ខ្លះប្រើឈីបខាងក្រៅ", "Built in on some boards · a separate chip on others")
    nxy = ((x0 + x1) / 2, y1 + 70) if not v else (S.W / 2, sc_box[3] + 130)
    chip_at(img, *note, nxy, lt, dur * 0.5, size=30)
    T.title_chip(img, "លេខ → អាណាឡូក", "DAC", lt)


# ================================================================ 15-16 blink
STEPS = [("កំណត់ P0 ជាបញ្ចេញ", "Set P0 as OUTPUT"), ("បើក", "ON"), ("រង់ចាំ ០.៥ វិ", "Wait 0.5 s"), ("បិទ", "OFF"),
         ("រង់ចាំ ០.៥ វិ", "Wait 0.5 s")]
REVEAL_END = 0.62     # first pass: steps shown one by one with the voice
LOOP_START = REVEAL_END


LOOP_STEP = 0.25      # ON+wait = 0.5 s lit, OFF+wait = 0.5 s dark (pause(500) in the program)
SIM = ASSETS / "sim" / "blink.mp4"   # Tinkercad recording, 860x800, LED first ON at SIM_T0 then every 1 s
SIM_T0, SIM_LEN, SIM_FPS = 1.3, 12.0, 10


def blink_step(lt, dur):
    """Active step: 0..4. Voice pass reveals 0..4 in order, then loops 1..4 in real time."""
    if lt < LOOP_START * dur:
        return min(4, int(lt / (LOOP_START * dur) * 5))
    return 1 + int((lt - LOOP_START * dur) / LOOP_STEP) % 4


def sim_time(lt, dur):
    """Clip time showing the same LED state: in sync during the loop, a held lit/dark moment before it."""
    L = LOOP_START * dur
    if lt >= L:
        return SIM_T0 + ((lt - L) % 10.0)
    return SIM_T0 + 0.25 if led_on(lt, dur) else SIM_T0 + 0.75


@functools.lru_cache(maxsize=1)
def _sim_dir():
    import subprocess
    out = D / "out" / "cache" / "sim"
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(SIM_LEN * SIM_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SIM), "-vf", f"fps={SIM_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=32)
def sim_frame(t):
    n = min(int(SIM_LEN * SIM_FPS) - 1, int(t * SIM_FPS)) + 1
    return Image.open(_sim_dir() / f"{n:04d}.jpg").convert("RGB")


def led_on(lt, dur):
    return blink_step(lt, dur) in (1, 2)


def blink_geo():
    if not vert():
        return dict(board=dict(mb=(400, 330), s=1.0, h=381, place=(400 - 237, 330 - 190.5, 1.0)),
                    led=(790, 330), lh=300, flow=(120, 650, S.W - 120, 800), monitor=(1020, 50, 1840, 610))
    return dict(board=dict(mb=(400, 470), s=1.0, h=381, place=(400 - 237, 470 - 190.5, 1.0)),
                led=(860, 470), lh=280, flow=(150, 760, S.W - 190, 1420), monitor=(110, 250, 970, 730))


def _blink_rig(img, lt, on):
    g = blink_geo()
    pl = draw_board(img, g["board"])
    lp = put(img, LED, *g["led"], g["lh"], 9.0)
    p0 = pad(pl, "P0")
    end = (g["led"][0] - 60, g["led"][1] + 60)
    T.wire_pulse(img, [p0, (p0[0], p0[1] + 60), (end[0] - 40, p0[1] + 60), (end[0] - 40, end[1]), end], lt,
                 0.5 if on else -1, WIRE["P0"])
    led_glow(img, lp, 1.0 if on else 0.0)
    chip_at(img, "P0", None, (p0[0] - 56, p0[1] + 10), 9.0, size=30)
    return g


def scene_blink_intro(img, lt, dur):
    g = _blink_rig(img, lt, False)
    x0, y0, x1, y1 = g["flow"]
    chip_at(img, "ភ្លឹបអិលអ៊ីឌី ?", "Blink an LED?", ((x0 + x1) / 2, (y0 + y1) / 2), lt, 0.4, size=50)
    T.title_chip(img, "ភ្លឹប", "Blink", lt)


def scene_blink_steps(img, lt, dur):
    on = led_on(lt, dur)
    if not vert():
        g = _blink_rig(img, lt, on)
    else:                     # 9:16: the Tinkercad simulation takes the rig's place
        g = blink_geo()
    T.monitor(img, g["monitor"], sim_frame(round(sim_time(lt, dur), 2)), lt, delay=0.3)
    st = blink_step(lt, dur)
    reveal = 5 if lt >= LOOP_START * dur else st + 1
    T.step_flow(img, STEPS, st, g["flow"], lt, loop_arrow=True, reveal=reveal)
    T.title_chip(img, "ភ្លឹប", "Blink", lt)


# ================================================================ 17 outro
LANGS = [("ប្លុក", "Blocks"), ("MicroPython", None), ("C++", None), ("JavaScript", None)]


def scene_outro(img, lt, dur):
    v = vert()
    flow = (120, 470, S.W - 120, 620) if not v else (150, 700, S.W - 190, 1400)
    for i, (kh, en) in enumerate(LANGS):
        t0 = 0.2 + i * 0.35
        if not v:
            xy = (S.W / 2 + (i - 1.5) * 380, 230)
        else:
            xy = (S.W / 2 + (-200 if i % 2 == 0 else 200), 340 + (i // 2) * 140)
        c = chip_at(img, kh, en, xy, lt, t0, size=42)
        if c is not None:
            tgt = ((flow[0] + flow[2]) / 2, flow[1] - 12)
            T.arrow(img, (xy[0], xy[1] + c.height / 2 + 8), (tgt[0] + (xy[0] - tgt[0]) * 0.35, tgt[1] - 20),
                    ease_out(seg(lt, t0 + 0.4, t0 + 0.9)) * 0.7, MUTED, 2, 10)
    ka = ease_out(seg(lt, 1.6, 2.2))
    if ka > 0:
        st = 1 + int(lt / 0.5) % 4
        T.step_flow(img, STEPS, st, flow, lt, a=ka, loop_arrow=True)
    T.title_chip(img, "ជំហានដដែល", "Same steps", lt)


# ================================================================ 18 end card (Seksaa Tech contact)
def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def scene_end(img, lt, dur):
    v = vert()
    cy = 330 if not v else 560
    k = ease_out(seg(lt, 0.0, 0.7))
    sz = max(1, int(240 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(260).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 210
    CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt, 0.4)
    CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), T.CYAN, lt, 0.5)
    for i, ln in enumerate(lines[2:]):
        CT.blur_in(img, (S.W / 2, y + 190 + i * 70), ln, font(46), WHITE, lt, 0.9 + i * 0.25)


SCENES = {"hook": scene_hook, "title": scene_title, "processor": scene_processor, "memory": scene_memory,
          "flash": scene_flash, "ram": scene_ram, "pins": scene_pins, "gpio": scene_gpio, "output": scene_output,
          "input": scene_input, "digital_out": scene_digital_out, "digital_in": scene_digital_in,
          "analog": scene_analog, "adc": scene_adc, "dac": scene_dac, "blink_intro": scene_blink_intro,
          "blink_steps": scene_blink_steps, "outro": scene_outro, "end": scene_end}

ON_SCREEN += [s for pair in STEPS + LANGS for s in pair if s] + [
    "ប្រូសេសស័រ", "Processor", "អង្គចងចាំ", "Memory", "កម្មវិធី", "Program", "ក្រដាសព្រាង", "Scratchpad", "១២៣",
    "ហ្វ្លាស", "Flash", "Flash · 512 KB", "រ៉េម", "RAM", "RAM · 128 KB", "មានភ្លើង", "Power ON", "ដាច់ភ្លើង",
    "Power OFF", "រក្សាទុក", "Kept", "លុបចោល", "Erased", "ការបញ្ចេញ", "Output", "ការបញ្ចូល", "Input", "អិលអ៊ីឌី", "LED",
    "ម៉ូទ័រ", "Motor", "ឧបាល័រ", "Speaker", "កុងតាក់", "Switch", "សេនស័រកម្តៅ", "Temperature sensor",
    "ប៉ូតង់ស្យូម៉ែត្រ", "Potentiometer", "បើក", "ON", "បិទ", "OFF", "ចុច", "Pressed", "មិនចុច", "Released",
    "ការបញ្ចេញឌីជីថល", "Digital Output", "ការបញ្ចូលឌីជីថល", "Digital Input", "ត្រជាក់", "ក្តៅ", "ប្រែប្រួលជានិច្ច",
    "Analog", "អាណាឡូក", "ADC", "DAC", "1010110", "អាណាឡូក → លេខ", "លេខ → អាណាឡូក", "មានស្រាប់ក្នុងមីក្រូប៊ីត",
    "Built into micro:bit", "សំឡេង", "Sound", "បន្ទះខ្លះមាននៅខាងក្នុង · ខ្លះប្រើឈីបខាងក្រៅ",
    "Built in on some boards · a separate chip on others", "ភ្លឹប", "Blink", "ភ្លឹបអិលអ៊ីឌី ?", "Blink an LED?",
    "ជំហានដដែល", "Same steps", "សិក្សាថិច", "Seksaa Tech"]
