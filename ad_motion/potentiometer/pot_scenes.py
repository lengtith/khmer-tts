"""Potentiometer lesson scenes (Arduino UNO series), motion style 4 `lab`, 16:9 only. fn(img, lt, dur).

Hero: the Seksaa kit potentiometer image (assets/Potentiometer.png, pins measured on the image). Code-drawn track +
wiper, voltage divider, ADC flow. Real Tinkercad clips (design "Potentiometer Lesson", built by lab/tc_build.py,
recorded by record_sim.py): assets/sim/read_screen.mp4 (pot_read.ino) and led_screen.mp4 (pot_led.ino).
Timing: cue(scene, phrase, dur) = when Dara says the phrase (characters spread evenly over the spoken part).
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "l298n_driver"), str(D.parent / "arduino_uno"), str(D.parent / "lab"),
                str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import tc_screen as TS  # noqa: E402
from au_scenes import mono, glow, chip_at, place, draw_uno, dpin, apin, P, panel_h, fan  # noqa: E402
import au_scenes as AU  # noqa: E402
from l298n_scenes import code_panel, label, panel, wire, dots, pwm_wave, end_lines  # noqa: E402

TS.URL = "tinkercad.com · Circuit design Potentiometer Lesson"

A = D / "assets"
POT = A / "Potentiometer.png"                 # 612x408 RGBA, Seksaa kit image
POT_PINS = [(302, 333), (356, 358), (410, 383)]   # pin tips (source px): end 1, wiper, end 2
POT_LEGS = [(302, 312), (356, 335), (410, 360)]   # leg middles (callout anchors)
LED_IMG, RES_IMG = A / "led.png", A / "resistor.png"

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
LEAD, PAD = 0.5, 0.7
BROWN = (190, 130, 80)
BLACK = (40, 44, 48)


def _code(name):
    """Sketch as typed into Tinkercad, shown with the editor's 2-space indent."""
    out, depth = [], 0
    for ln in (A / "sim" / name).read_text().strip().splitlines():
        ln = ln.strip()
        if ln.startswith("}"):
            depth -= 1
        out.append("  " * depth + ln)
        if ln.endswith("{"):
            depth += 1
    return out


READ_CODE = _code("pot_read.ino")
LED_CODE = _code("pot_led.ino")


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    return lead + (dur - lead - PAD) * text.index(phrase) / len(text)


def heading(img, kh, en, lt, a=1.0):
    T.title_chip(img, kh, en, lt, a)


# ================================================================ potentiometer image
def pot_part(img, cx, cy, h, lt=99.0, delay=-9.0, a=1.0):
    """Kit image; returns canvas points of the pin tips and leg middles."""
    x0, y0, s = T.part(img, POT, cx, cy, h, lt, delay, a, max_scale=1.8)
    tips = [(x0 + x * s, y0 + y * s) for x, y in POT_PINS]
    legs = [(x0 + x * s, y0 + y * s) for x, y in POT_LEGS]
    return tips, legs


def knob(img, c, r, ang, a=1.0, col=CYAN, ticks=True):
    """Code-drawn knob seen from the front: ang in degrees (math convention), 225 = min ... -45 = max."""
    if a <= 0:
        return
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    if ticks:
        for i in range(11):
            t = math.radians(225 - 27 * i)
            d.line(((x + (r + 14) * math.cos(t), y - (r + 14) * math.sin(t)),
                    (x + (r + 30) * math.cos(t), y - (r + 30) * math.sin(t))), fill=MUTED + (220,), width=4)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(28, 36, 42, 255), outline=(200, 206, 212, 255), width=5)
    d.ellipse((x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), fill=(44, 54, 62, 255))
    t = math.radians(ang)
    d.line(((x + r * 0.15 * math.cos(t), y - r * 0.15 * math.sin(t)),
            (x + r * 0.72 * math.cos(t), y - r * 0.72 * math.sin(t))), fill=tuple(col) + (255,), width=9)
    T.bloom(img, lay, 6, 0.5 * a)
    paste_alpha(img, lay, (0, 0), a)


def knob_angle(u):
    """u 0..1 (fraction of the turn) -> knob angle."""
    return 225 - 270 * clamp01(u)


def sweep(lt, period=6.0):
    """Smooth 0..1..0 turn used by the demo knobs."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * lt / period)


# ================================================================ 00 intro
def scene_intro(img, lt, dur):
    """Frame 0 = first shot fully visible: knob, lamp and the pot image are all on screen from the start."""
    u = sweep(lt + 1.5, 5.0)
    knob(img, (520, 470), 170, knob_angle(u))
    glow(img, (1400, 420), 0.15 + 0.85 * u, (255, 200, 90), 70, 3.0)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((1330, 350, 1470, 490), outline=(230, 220, 190, 255), width=5)
    paste_alpha(img, lay, (0, 0), 1)
    bar = (1180, 600, 1620, 640)
    panel(img, bar, 1, (70, 90, 90), (8, 16, 18, 235), 14)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((bar[0] + 8, bar[1] + 8, bar[0] + 8 + (bar[2] - bar[0] - 16) * u, bar[3] - 8),
                                          8, fill=AMBER + (255,))
    paste_alpha(img, lay, (0, 0), 1)
    t_pot = cue("intro", "ចម្លើយគឺ", dur)
    k = ease_io(seg(lt, t_pot, t_pot + 0.8))
    if k > 0:
        pot_part(img, 960, 800, 300 * k + 1, a=k)
    chip_at(img, "ប៉ូតង់ស្យូម៉ែត្រ", "Potentiometer", (960, 160), lt, t_pot + 0.3, size=48)
    chip_at(img, "+ អាឌុយណូ", "read it with Arduino", (1600, 860), lt, cue("intro", "អាឌុយណូ", dur), size=30)


# ================================================================ 01 what (3 pins)
def scene_what(img, lt, dur):
    tips, legs = pot_part(img, 700, 560, 640)
    t_var = cue("what", "រេស៊ីស្ទ័រមួយប្រភេទ", dur)
    chip_at(img, "រេស៊ីស្ទ័រអថេរ", "Variable resistor", (1450, 260), lt, t_var, size=40)
    t_pins = cue("what", "វាមានភីនចំនួនបី", dur)
    t_mid = cue("what", "ភីនកណ្តាលមួយ", dur)
    AU.callout(img, legs[0], (420, 930), "ភីនខាងចុង", "End pin 1", lt, t_pins)
    AU.callout(img, legs[2], (1240, 930), "ភីនខាងចុង", "End pin 2", lt, t_pins + 0.4)
    AU.callout(img, legs[1], (1450, 700), "ភីនកណ្តាល", "Wiper pin", lt, t_mid)
    heading(img, "ភីនបី", "3 pins", lt)


# ================================================================ 02-03 inside: track + wiper (code-drawn)
TRACK_C, TRACK_R = (760, 470), 250


def track_pt(u, r=TRACK_R):
    t = math.radians(knob_angle(u))
    return TRACK_C[0] + r * math.cos(t), TRACK_C[1] - r * math.sin(t)


def inside_drawing(img, lt, u, k_track=1.0, k_wiper=1.0, hi=None):
    """Arc track 225..-45 deg, end pins below, wiper arm from the centre; hi = 'a' / 'b' highlights one side."""
    cx, cy = TRACK_C
    pins = [(cx - 150, 900), (cx, 900), (cx + 150, 900)]
    if k_track > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        box = (cx - TRACK_R, cy - TRACK_R, cx + TRACK_R, cy + TRACK_R)
        d.arc(box, -225, 45, fill=BROWN + (255,), width=34)          # PIL angles: clockwise from +x
        if hi:
            a0 = -225 if hi == "a" else -225 + 270 * u
            a1 = -225 + 270 * u if hi == "a" else 45
            d.arc(box, a0, a1, fill=(AMBER if hi == "a" else GREEN) + (255,), width=34)
        e1, e2 = track_pt(0), track_pt(1)
        for e, p in ((e1, pins[0]), (e2, pins[2])):
            d.line((e, (e[0], p[1] - 120), (p[0], p[1] - 60), p), fill=(200, 205, 210, 255), width=8, joint="curve")
        d.line(((cx, cy + 60), pins[1]), fill=(200, 205, 210, 255), width=8)
        for p in pins:
            d.ellipse((p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12), fill=(220, 224, 228, 255))
        paste_alpha(img, lay, (0, 0), k_track)
        for p, n in zip(pins, ("1", "W", "2")):
            label(img, (p[0], p[1] + 44), n, 30, MUTED, k_track, name="pin" + n)
    if k_wiper > 0:
        wx, wy = track_pt(u, TRACK_R)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.line(((cx, cy), (wx, wy)), fill=CYAN + (255,), width=10)
        d.ellipse((wx - 18, wy - 18, wx + 18, wy + 18), fill=CYAN + (255,))
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(60, 70, 78, 255), outline=CYAN + (255,), width=5)
        d.line(((cx, cy + 30), (cx, cy + 60)), fill=CYAN + (255,), width=8)
        T.bloom(img, lay, 8, 0.8 * k_wiper)
        paste_alpha(img, lay, (0, 0), k_wiper)
    return pins


def scene_inside(img, lt, dur):
    t_w = cue("inside", "វ៉ាយភើ", dur)
    t_turn = cue("inside", "ពេលយើងមួល", dur)
    u = 0.5 + 0.35 * math.sin(max(0.0, lt - t_turn) * 1.4) * clamp01((lt - t_turn) / 0.6)
    inside_drawing(img, lt, u, 1.0, ease_out(seg(lt, t_w - 0.3, t_w + 0.3)))
    chip_at(img, "បន្ទះរេស៊ីស្តង់", "Resistive track", (1480, 300), lt, cue("inside", "បន្ទះរេស៊ីស្តង់", dur), size=36)
    chip_at(img, "វ៉ាយភើ", "Wiper (middle pin)", (1480, 520), lt, t_w, size=36)
    heading(img, "ខាងក្នុង", "Inside", lt)


def scene_inside_r(img, lt, dur):
    u = 0.5 + 0.4 * math.sin(lt * 0.9)
    t_var = cue("inside_r", "ប៉ុន្តែ", dur)
    hi = None if lt < t_var else ("a" if (lt - t_var) % 4 < 2 else "b")
    inside_drawing(img, lt, u, 1.0, 1.0, hi)
    ra = 10 * u
    rows = [("1 → 2", "10.0 kΩ", WHITE, "ថេរ", "fixed"),
            ("1 → W", f"{ra:4.1f} kΩ", AMBER, "ប្តូរ", "changes"),
            ("W → 2", f"{10 - ra:4.1f} kΩ", GREEN, "ប្តូរ", "changes")]
    for i, (pair, val, col, kh, en) in enumerate(rows):
        t0 = 0.3 if i == 0 else t_var + 0.3 * i
        k = ease_out(seg(lt, t0, t0 + 0.4))
        if k <= 0:
            continue
        y = 240 + i * 190
        panel(img, (1180, y, 1800, y + 140), k)
        label(img, (1220, y + 50), pair, 40, col, k, anchor="lm", name="pair" + pair)
        label(img, (1760, y + 50), val, 44, col, k, anchor="rm", name="val" + pair)
        draw_text(img, (1220, y + 108), f"{kh} · {en}", font(26, "Medium"), MUTED, k, anchor="lm")
        T.note((1220, y + 92, 1560, y + 124), "row" + pair, k)
    heading(img, "រេស៊ីស្តង់", "Resistance", lt)


# ================================================================ 04 value (10 kΩ, B10K)
def scene_value(img, lt, dur):
    pot_part(img, 640, 560, 640)
    t_mark = cue("value", "ប៊ី ដប់ខេ", dur)
    k = ease_out(seg(lt, t_mark, t_mark + 0.5))
    if k > 0:
        b = (1180, 330, 1720, 520)
        panel(img, b, k, AMBER, (30, 24, 10, 240))
        label(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), "B10K", 110, AMBER, k, name="B10K")
        label(img, (1450, 600), "B = linear   10K = 10 kΩ", 30, MUTED, k, name="b10k-note")
    chip_at(img, "ដប់គីឡូអូម", "10 kilo-ohms", (1450, 230), lt, cue("value", "ដប់គីឡូអូម", dur), size=44)
    heading(img, "តម្លៃ", "Value", lt)


# ================================================================ 05 types
def slide_pot(img, c, u, a=1.0):
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 190, y - 40, x + 190, y + 40), 14, fill=(28, 36, 42, 255), outline=(200, 206, 212, 255), width=5)
    d.line(((x - 160, y), (x + 160, y)), fill=(10, 12, 14, 255), width=10)
    sx = x - 150 + 300 * u
    d.rounded_rectangle((sx - 26, y - 64, sx + 26, y + 64), 10, fill=(220, 224, 228, 255))
    d.line(((sx, y - 50), (sx, y + 50)), fill=CYAN + (255,), width=6)
    paste_alpha(img, lay, (0, 0), a)


def trimmer(img, c, ang, a=1.0):
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 80, y - 80, x + 80, y + 80), 14, fill=(30, 70, 150, 255), outline=(200, 206, 212, 255), width=4)
    d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=(235, 235, 225, 255))
    t = math.radians(ang)
    dx, dy = 40 * math.cos(t), -40 * math.sin(t)
    d.line(((x - dx, y - dy), (x + dx, y + dy)), fill=(40, 44, 48, 255), width=12)
    d.line(((x + dy, y - dx), (x - dy, y + dx)), fill=(40, 44, 48, 255), width=12)
    paste_alpha(img, lay, (0, 0), a)


TYPES = [("ប្រភេទមួល", "Rotary", "ប្រភេទមួល"), ("ប្រភេទរុញ", "Slide", "ប្រភេទរុញ"),
         ("ប្រភេទតូច", "Trimmer (screwdriver)", "ប្រភេទតូច")]


def scene_types(img, lt, dur):
    for i, (kh, en, ph) in enumerate(TYPES):
        t0 = cue("types", ph, dur)
        k = ease_out(seg(lt, t0 - 0.2, t0 + 0.4))
        if k <= 0:
            continue
        cx, cy = 400 + i * 560, 520
        u = sweep(lt - t0, 4.0)
        if i == 0:
            knob(img, (cx, cy), 150, knob_angle(u), k)
        elif i == 1:
            slide_pot(img, (cx, cy), u, k)
        else:
            trimmer(img, (cx, cy), 90 + 200 * u, k)
        chip_at(img, kh, en, (cx, 820), lt, t0, size=38)
    heading(img, "ប្រភេទ", "Types", lt)


# ================================================================ 06-07 voltage divider
def divider(img, lt, u, a=1.0, show_v=True):
    """Vertical track 5V (top) .. GND (bottom), wiper arrow from the right, Vout readout."""
    x, y0, y1 = 760, 230, 850
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(((x, y0 - 60), (x, y0)), fill=RED + (255,), width=8)
    d.line(((x, y1), (x, y1 + 60)), fill=(200, 205, 210, 255), width=8)
    d.rounded_rectangle((x - 34, y0, x + 34, y1), 12, fill=BROWN + (255,))
    wy = y1 - (y1 - y0) * u
    d.line(((x + 46, wy), (x + 260, wy)), fill=CYAN + (255,), width=8)
    d.polygon([(x + 40, wy), (x + 70, wy - 18), (x + 70, wy + 18)], fill=CYAN + (255,))
    d.ellipse((x + 252, wy - 12, x + 276, wy + 12), fill=CYAN + (255,))
    for gx in (36, 24, 12):          # ground symbol
        gy = y1 + 60 + (36 - gx) * 0.6
        d.line(((x - gx, gy), (x + gx, gy)), fill=(200, 205, 210, 255), width=6)
    T.bloom(img, lay, 6, 0.6 * a)
    paste_alpha(img, lay, (0, 0), a)
    label(img, (x - 70, y0 - 60), "5V", 44, RED, a, anchor="rm", name="5V")
    label(img, (x - 70, y1 + 60), "GND", 40, MUTED, a, anchor="rm", name="GND")
    if show_v:
        v = 5 * u
        b = (1100, wy - 70, 1560, wy + 70)
        panel(img, b, a, CYAN, (8, 18, 22, 240))
        label(img, ((b[0] + b[2]) / 2, wy), f"{v:4.2f} V", 76, CYAN, a, name="vout")
    return wy


def scene_divider(img, lt, dur):
    t_div = cue("divider", "សៀគ្វីបែងចែកតង់ស្យុង", dur)
    t_out = cue("divider", "ភីនកណ្តាល", dur)
    u = 0.5 + 0.42 * math.sin(max(0.0, lt - t_out) * 1.2)
    divider(img, lt, u, 1.0, lt > t_out)
    chip_at(img, "សៀគ្វីបែងចែកតង់ស្យុង", "Voltage divider", (1450, 160), lt, t_div, size=34)
    chip_at(img, "សូន្យ ដល់ ប្រាំវ៉ុល", "Wiper: 0 – 5 V", (1330, 960), lt, cue("divider", "សូន្យ ដល់", dur), size=32)


DIV_STOPS = [("ជីអិនឌី យើងបាន", 0.0, "0 V"), ("ប្រាំវ៉ុល យើងបាន", 1.0, "5 V"), ("នៅចំកណ្តាល", 0.5, "≈ 2.5 V")]


def scene_divider_v(img, lt, dur):
    us, ts = [0.5], [0.0]
    for ph, u, _ in DIV_STOPS:
        ts.append(cue("divider_v", ph, dur)); us.append(u)
    u = us[0]
    for i in range(1, len(ts)):
        u = u + (us[i] - u) * ease_io(seg(lt, ts[i] - 0.6, ts[i]))
    divider(img, lt, u)
    for i, (ph, uu, txt) in enumerate(DIV_STOPS):
        k = ease_out(seg(lt, ts[i + 1], ts[i + 1] + 0.4))
        label(img, (1700, 300 + i * 120), txt, 40, AMBER if i == 2 else WHITE, k, name="stop" + txt)
    heading(img, "តង់ស្យុងចេញ", "Wiper voltage", lt)


# ================================================================ 08 ADC
def scene_adc(img, lt, dur):
    t_adc = cue("adc", "អេឌីស៊ី", dur)
    t_num = cue("adc", "ទៅជាលេខ", dur)
    u = sweep(lt, 6.0)
    pl = place(0.42, 960, 360)
    draw_uno(img, pl)
    t_pins = cue("adc", "អេសូន្យ ដល់", dur)
    for i in range(6):
        T.pin_ring(img, apin(pl, i), lt, t_pins + 0.08 * i, GREEN)
    chip_at(img, "អេសូន្យ ដល់ អេប្រាំ", "Analog pins A0 – A5", (960, 620), lt, t_pins + 0.3, size=32)
    vb = (180, 760, 640, 900)
    panel(img, vb)
    label(img, ((vb[0] + vb[2]) / 2, (vb[1] + vb[3]) / 2), f"{5 * u:4.2f} V", 70, GREEN, 1, name="vin")
    ka = ease_out(seg(lt, t_adc, t_adc + 0.5))
    if ka > 0:
        T.block(img, (820, 700, 1160, 960), "ADC", "Analog → Digital", ka, AMBER, glow=0.3 + 0.3 * math.sin(lt * 4) ** 2,
                size=46)
        T.wire_pulse(img, [(650, 830), (810, 830)], lt, (lt % 1.4) / 1.4, GREEN, ka)
    kn = ease_out(seg(lt, t_num, t_num + 0.5))
    if kn > 0:
        nb = (1320, 700, 1780, 960)
        panel(img, nb, kn, CYAN, (8, 14, 18, 240))
        label(img, ((nb[0] + nb[2]) / 2, 810), f"{round(u * 1023):4d}", 110, CYAN, kn, name="num")
        label(img, ((nb[0] + nb[2]) / 2, 915), "0 V → 0     5 V → 1023", 26, MUTED, kn, name="scale")
        T.wire_pulse(img, [(1170, 830), (1310, 830)], lt, (lt % 1.4) / 1.4, CYAN, kn)
    heading(img, "អានតង់ស្យុង", "analogRead", lt)


# ================================================================ 09 wiring (Uno + pot)
WIRES = [(0, "5V", RED, "ប្រាំវ៉ុល", "End pin → 5V"), (2, "GND", BLACK, "ជីអិនឌី", "End pin → GND"),
         (1, "A0", GREEN, "ភីនកណ្តាលទៅ", "Wiper → A0")]


def uno_point(pl, name):
    return apin(pl, 0) if name == "A0" else P(pl, name)


def pot_wiring(img, lt, k_of, pl, pot_c=(1420, 560), pot_h=420, show_pot=True):
    """Uno power header -> pot pins; k_of(i) = draw progress of wire i (0..1)."""
    tips, legs = pot_part(img, *pot_c, pot_h, a=1.0 if show_pot else 0.0)
    buses = {0: 930, 2: 890, 1: 850}
    for i, (pin, name, col, _ph, _en) in enumerate(WIRES):
        k = k_of(i)
        if k <= 0:
            continue
        h = uno_point(pl, name)
        tp = tips[pin]
        pts = [h, (h[0], buses[pin]), (tp[0], buses[pin]), tp]
        n = max(2, int(len(pts) * 1))
        tot = sum(math.dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1)) * k
        out = [pts[0]]
        for j in range(len(pts) - 1):
            seglen = math.dist(pts[j], pts[j + 1])
            if tot <= 0:
                break
            f = min(1.0, tot / seglen)
            out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f))
            tot -= seglen
        wire(img, out, col if col != BLACK else (70, 74, 80), 1, 7)
        T.pin_ring(img, h, lt, -9, col if col != BLACK else WHITE)
    return tips


def scene_wiring(img, lt, dur):
    pl = place(0.55, 620, 470)
    draw_uno(img, pl)
    ts = [cue("wiring", ph, dur) for _p, _n, _c, ph, _e in WIRES]
    pot_wiring(img, lt, lambda i: ease_io(seg(lt, ts[i] - 0.2, ts[i] + 0.8)), pl, (1460, 600), 440)
    for i, (_p, name, col, ph, en) in enumerate(WIRES):
        k = ease_out(seg(lt, ts[i], ts[i] + 0.4))
        label(img, (1520, 170 + i * 70), en, 32, col if col != BLACK else WHITE, k, name="w" + name)
    heading(img, "តភ្ជាប់", "Wiring", lt)


# ================================================================ 10 code: read
def code_box(lines, size=38):
    return (80, 200, 1040, 200 + panel_h(len(lines), size))


READ_STEPS = [("សេតអាប់", (1,)), ("លូប", (3,)), ("អាណាឡូករីដ", (4,)), ("បោះពុម្ព", (5,)), ("មួយរយមីលីវិនាទី", (6,))]


def active_at(scene, steps, lt, dur):
    act = ()
    for ph, rows in steps:
        if lt >= cue(scene, ph, dur):
            act = rows
    return act


def scene_code_read(img, lt, dur):
    total = sum(len(x) for x in READ_CODE)
    chars = total * clamp01(lt / 1.8)
    act = active_at("code_read", READ_STEPS, lt, dur) if chars >= total else ()
    code_panel(img, code_box(READ_CODE), READ_CODE, 1, chars=chars, title="pot_read.ino", size=38, active=act)
    t_ar = cue("code_read", "អាណាឡូករីដ", dur)
    t_pr = cue("code_read", "បោះពុម្ព", dur)
    u = sweep(lt - t_ar, 5.0) if lt > t_ar else 0.0
    knob(img, (1450, 330), 120, knob_angle(u), ease_out(seg(lt, t_ar, t_ar + 0.4)))
    chip_at(img, "អាណាឡូករីដ", "analogRead(A0) → 0 – 1023", (1450, 560), lt, t_ar, size=32)
    k = ease_out(seg(lt, t_pr, t_pr + 0.4))
    if k > 0:
        b = (1220, 680, 1680, 860)
        panel(img, b, k)
        label(img, (1450, 770), f"{round(u * 1023)}", 80, CYAN, k, name="printed")
        chip_at(img, "ផ្ទាំងសៀរៀល", "Serial.println(value)", (1450, 950), lt, t_pr, size=28)


# ================================================================ 11 / 16 real Tinkercad
CIRCUIT = (90, 200, 960, 990)          # Uno + LED + resistor + pot in the page (CSS px)
LED_ZOOM = (560, 200, 680, 290)        # the LED alone (inset: brightness easy to see)
MON = (1040, 912, 1260, 1012)          # Serial Monitor text (CSS px)
READ_FROM, LED_FROM = 3.0, 3.6         # clip time at scene start (knob already at 0)


@functools.lru_cache(maxsize=2)
def screen(name):
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")


@functools.lru_cache(maxsize=96)
def _crop(name, n, rect, scale):
    scr = screen(name)
    fr = TS._load(str(scr.cache / f"{n:04d}.jpg")).crop(rect)
    return fr.resize((int(fr.width * scale), int(fr.height * scale)), Image.LANCZOS)


def clip_crop(name, t, rect, scale=1.0):
    scr = screen(name)
    n = min(int(scr.length * scr.fps) - 1, int(max(0.0, t) * scr.fps)) + 1
    return _crop(name, n, rect, scale)


def sim_scene(img, lt, dur, name, t_from, mon_box=(1140, 330, 1880, 760)):
    t = min(t_from + lt, screen(name).length - 0.1)
    box = (60, 120, 1080, 1000)
    fr = clip_crop(name, t, CIRCUIT, 1.0)
    a = TS.establish(img, lt, screen(name), t, box, fr, CIRCUIT, t_zoom=1.2)
    T.monitor(img, box, fr, lt, a=a)
    mon = clip_crop(name, t, MON, 3.2)
    T.monitor(img, mon_box, mon, lt, delay=1.6, tag=("ផ្ទាំងសៀរៀល", "Serial Monitor"))
    return t


def scene_sim_read(img, lt, dur):
    sim_scene(img, lt, dur, "read", READ_FROM)
    t0 = cue("sim_read", "មួលអស់ម្ខាង", dur)
    chip_at(img, "សូន្យ … មួយពាន់ម្ភៃបី", "0 … 1023", (1510, 880), lt, t0, size=34)


def scene_sim_led(img, lt, dur):
    t = sim_scene(img, lt, dur, "led", LED_FROM, (1140, 120, 1880, 500))
    inset = clip_crop("led", t, LED_ZOOM, 3.0)
    T.monitor(img, (1240, 560, 1780, 940), inset, lt, delay=2.0, tag=("អិលអ៊ីឌី", "LED on pin 9"))
    chip_at(img, "ពីងងឹត ទៅភ្លឺពេញ", "Dim → full brightness", (1510, 1000), lt, cue("sim_led", "ពីងងឹត", dur), size=30)


# ================================================================ 12 volts
def scene_volts(img, lt, dur):
    t_f = cue("volts", "គុណនឹង", dur)
    t_ex = cue("volts", "ឧទាហរណ៍", dur)
    k = ease_out(seg(lt, t_f - 0.3, t_f + 0.3))
    b = (160, 260, 1760, 470)
    panel(img, b, k)
    label(img, (960, 365), "volts = value × 5.0 / 1023", 64, AMBER, k, name="formula")
    k2 = ease_out(seg(lt, t_ex, t_ex + 0.5))
    if k2 > 0:
        v = round(512 * ease_io(seg(lt, t_ex, t_ex + 1.2)))
        b2 = (360, 600, 1560, 800)
        panel(img, b2, k2, CYAN, (8, 18, 22, 240))
        label(img, (960, 700), f"{v} × 5.0 / 1023 = {v * 5 / 1023:.2f} V", 56, CYAN, k2, name="example")
    heading(img, "បម្លែងជាវ៉ុល", "Value → volts", lt)


# ================================================================ 13 LED wiring
LED_LEGS = [(147, 288), (163, 275)]       # led.png leg tips: anode (longer, left), cathode


def resistor_h(img, c, a=1.0, L=220):
    """Code-drawn 220 ohm resistor (red-red-brown-gold bands), horizontal; returns its two lead ends."""
    x, y = c
    if a > 0:
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.line(((x - L / 2 - 50, y), (x + L / 2 + 50, y)), fill=(190, 194, 198, 255), width=6)
        d.rounded_rectangle((x - L / 2, y - 26, x + L / 2, y + 26), 18, fill=(222, 196, 150, 255),
                            outline=(120, 100, 70, 255), width=3)
        for i, col in enumerate([(210, 40, 40), (210, 40, 40), (140, 80, 30), (212, 175, 55)]):
            u = -L * 0.3 + i * L * 0.17 + (L * 0.08 if i == 3 else 0)
            d.rectangle((x + u - 9, y - 25, x + u + 9, y + 25), fill=col + (255,))
        paste_alpha(img, lay, (0, 0), a)
    return (x - L / 2 - 50, y), (x + L / 2 + 50, y)


def led_rig(img, lt, pl, k_led=1.0, k_wire=1.0, bright=0.0):
    """D9 -> 220 ohm -> LED anode; LED cathode -> GND (top header, left of pin 13). Wires go round the board."""
    r_in, r_out = resistor_h(img, (1110, 250), k_led)
    lx, ly, lh = 1500, 420, 330
    x0, y0, s = T.part(img, LED_IMG, lx, ly, lh, lt, -9, k_led, key_white=True)
    an, ca = [(x0 + x * s, y0 + y * s) for x, y in LED_LEGS]
    glow(img, (lx, y0 + 70 * s), bright * k_led, (255, 50, 50), 46, 3.2)
    d9 = dpin(pl, 9)
    p13, p12 = dpin(pl, 13), dpin(pl, 12)
    gnd = (p13[0] - (p12[0] - p13[0]), p13[1])        # GND sits one pin left of 13
    if k_wire > 0:
        wire(img, [d9, (d9[0], r_in[1]), r_in], AMBER, k_wire)
        wire(img, [r_out, (1380, r_out[1]), (1380, 640), (an[0], 640), an], AMBER, k_wire)
        wire(img, [ca, (ca[0], 600), (1640, 600), (1640, 190), (gnd[0], 190), gnd], (70, 74, 80), k_wire)
        T.pin_ring(img, d9, lt, -9, AMBER)
        T.pin_ring(img, gnd, lt, -9, WHITE)
    return an, ca


def scene_led_wiring(img, lt, dur):
    pl = place(0.5, 600, 660)
    draw_uno(img, pl)
    t_led = cue("led_wiring", "ភ្ជាប់", dur)
    k = ease_out(seg(lt, t_led - 0.2, t_led + 0.5))
    led_rig(img, lt, pl, k, ease_io(seg(lt, t_led + 0.3, t_led + 1.2)), 0.6 * sweep(lt, 4.0))
    chip_at(img, "ពីររយម្ភៃអូម", "LED + 220-ohm resistor", (1110, 380), lt, cue("led_wiring", "ពីររយម្ភៃអូម", dur), size=32)
    chip_at(img, "ភីន ប្រាំបួន", "→ pin 9 (~PWM)", (1500, 860), lt, cue("led_wiring", "ភីន ប្រាំបួន", dur), size=34)
    heading(img, "បញ្ជាពន្លឺ", "Brightness control", lt)


# ================================================================ 14 PWM
def scene_pwm(img, lt, dur):
    pl = place(0.6, 580, 500)
    draw_uno(img, pl)
    t_t = cue("pwm", "សញ្ញារលក", dur)
    for i, n in enumerate(AU.PWM):
        T.pin_ring(img, dpin(pl, n), lt, t_t + 0.1 * i, AMBER)
    chip_at(img, "សញ្ញារលក", "~ pins: 3, 5, 6, 9, 10, 11", (580, 910), lt, t_t + 0.3, size=32)
    t_v = cue("pwm", "វាទទួលតម្លៃពី", dur)
    k = ease_out(seg(lt, t_v, t_v + 0.4))
    if k > 0:
        t_off = cue("pwm", "សូន្យ គឺបិទ", dur)
        t_full = cue("pwm", "គឺភ្លឺពេញ", dur)
        val = 128 + 127 * math.sin((lt - t_v) * 1.3)
        if lt > t_off:
            val = 0 if lt < t_full - 0.3 else 255
        duty = val / 255
        b = (1130, 220, 1820, 520)
        panel(img, b, k)
        pwm_wave(img, b, lt, max(duty, 0.0), k)
        label(img, (1475, 580), f"analogWrite(9, {round(val)})", 34, AMBER, k, name="aw")
        glow(img, (1475, 790), k * (0.08 + 0.92 * duty), (255, 50, 50), 60, 3.4)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).ellipse((1415, 730, 1535, 850), outline=(255, 120, 120, 255), width=5)
        paste_alpha(img, lay, (0, 0), k)
    heading(img, "ភីដាប់បលយូអឹម", "PWM", lt)


# ================================================================ 15 code: map + analogWrite
LED_STEPS = [("ម៉េប", (6,)), ("អាណាឡូករ៉ាយ", (7,))]


def scene_code_led(img, lt, dur):
    total = sum(len(x) for x in LED_CODE)
    chars = total * clamp01(lt / 2.0)
    act = active_at("code_led", LED_STEPS, lt, dur) if chars >= total else ()
    code_panel(img, (50, 150, 1060, 150 + panel_h(len(LED_CODE), 29)), LED_CODE, 1, chars=chars, title="pot_led.ino",
               size=29, active=act)
    t_map = cue("code_led", "ម៉េប", dur)
    k = ease_out(seg(lt, t_map, t_map + 0.5))
    if k > 0:
        u = sweep(lt - t_map, 5.0)
        for i, (top, txt, col) in enumerate(((330, "0 … 1023", CYAN), (630, "0 … 255", AMBER))):
            b = (1180, top, 1820, top + 70)
            panel(img, b, k)
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((b[0] + 10, b[1] + 10, b[0] + 10 + (b[2] - b[0] - 20) * u, b[3] - 10),
                                                  10, fill=col + (255,))
            paste_alpha(img, lay, (0, 0), k)
            label(img, (1180, top - 40), txt, 30, col, k, anchor="lm", name="bar" + txt)
            label(img, (1820, top - 40), f"{round(u * (1023 if i == 0 else 255))}", 34, col, k, anchor="rm",
                  name="v" + txt)
        T.wire_pulse(img, [(1500, 410), (1500, 620)], lt, (lt % 1.2) / 1.2, AMBER, k)
        chip_at(img, "ម៉េប", "map(value, 0, 1023, 0, 255)", (1500, 820), lt, t_map + 0.2, size=28)
    chip_at(img, "អាណាឡូករ៉ាយ", "analogWrite(9, brightness)", (1500, 960), lt, cue("code_led", "អាណាឡូករ៉ាយ", dur),
            size=28)


# ================================================================ 17 uses
USES = [("ប៊ូតុងសំឡេង", "Volume knob", "ប៊ូតុងសំឡេងវិទ្យុ"), ("ប៊ូតុងបន្ថយពន្លឺ", "Light dimmer", "ប៊ូតុងបន្ថយពន្លឺ"),
        ("ចយស្ទីក", "Joystick", "ចយស្ទីក"), ("ល្បឿនម៉ូទ័រ", "Motor speed", "ល្បឿនម៉ូទ័រ")]


def joystick(img, c, lt, a=1.0):
    x, y = c
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 110, y - 110, x + 110, y + 110), 24, fill=(28, 36, 42, 255), outline=(200, 206, 212, 255), width=5)
    jx, jy = x + 50 * math.cos(lt * 1.7), y + 50 * math.sin(lt * 2.3)
    d.line(((x, y), (jx, jy)), fill=(120, 126, 132, 255), width=18)
    d.ellipse((jx - 48, jy - 48, jx + 48, jy + 48), fill=(50, 56, 62, 255), outline=CYAN + (255,), width=5)
    paste_alpha(img, lay, (0, 0), a)


def scene_uses(img, lt, dur):
    for i, (kh, en, ph) in enumerate(USES):
        t0 = cue("uses", ph, dur)
        k = ease_out(seg(lt, t0 - 0.2, t0 + 0.4))
        if k <= 0:
            continue
        cx, cy = 300 + i * 440, 470
        u = sweep(lt - t0, 4.0)
        if i == 0:
            knob(img, (cx, cy), 110, knob_angle(u), k)
        elif i == 1:
            glow(img, (cx, cy), k * (0.1 + 0.9 * u), (255, 200, 90), 70, 3.0)
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).ellipse((cx - 80, cy - 80, cx + 80, cy + 80), outline=(230, 220, 190, 255), width=5)
            paste_alpha(img, lay, (0, 0), k)
        elif i == 2:
            joystick(img, (cx, cy), lt, k)
        else:
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=(14, 22, 26, 255),
                                        outline=(200, 205, 210, 255), width=5)
            paste_alpha(img, lay, (0, 0), k)
            fan(img, (cx, cy), 100, (lt - t0) * 4 * (0.3 + u), k)
        chip_at(img, kh, en, (cx, 740), lt, t0, size=32)
    heading(img, "ការប្រើប្រាស់", "Where it is used", lt)


# ================================================================ 18 summary + end card
END_HOLD = 4.5


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    t_card = speak + 0.2
    ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
    if ka > 0:
        steps = [("មួល", "Turn the knob", "សរុបមក"), ("០ – ៥ វ៉ុល", "Voltage divider: 0 – 5 V", "សៀគ្វីបែងចែកតង់ស្យុង"),
                 ("០ – ១០២៣", "analogRead(A0)", "អាឌុយណូ អានវា"), ("បញ្ជា", "Control LEDs, motors …", "ដើម្បីបញ្ជា")]
        for i, (kh, en, ph) in enumerate(steps):
            t0 = (speak - PAD) * VO["end"].index(ph) / len(VO["end"])
            x = 300 + i * 440
            chip_at(img, kh, en, (x, 540), lt, t0, ka, size=36)
            if i:
                k = ease_out(seg(lt, t0, t0 + 0.4)) * ka
                T.arrow(img, (x - 300, 540), (x - 160, 540), k, CYAN)
        heading(img, "សរុបមក", "Summary", lt, ka)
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


SCENES = {"intro": scene_intro, "what": scene_what, "inside": scene_inside, "inside_r": scene_inside_r,
          "value": scene_value, "types": scene_types, "divider": scene_divider, "divider_v": scene_divider_v,
          "adc": scene_adc, "wiring": scene_wiring, "code_read": scene_code_read, "sim_read": scene_sim_read,
          "volts": scene_volts, "led_wiring": scene_led_wiring, "pwm": scene_pwm, "code_led": scene_code_led,
          "sim_led": scene_sim_led, "uses": scene_uses, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"inside": "inside", "inside_r": "inside", "divider": "div", "divider_v": "div"}
HARD_CUT_INTO = set()
