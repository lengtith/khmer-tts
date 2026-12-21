"""Circuits lesson scenes (Seksaa Tech, course lesson 1.03), motion style 4 `lab`. fn(img, lt, dur), 16:9 + 9:16.

Real images: kit icons + kit figures 11/12 (checked; kit figures 9, 13, 14 are NOT used — label/number errors),
Tinkercad captures (breadboard hover views, LED polarity simulation). Schematic + water analogy are drawn.
"""
import functools, math, pathlib, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import mc_scenes as M  # noqa: E402  (shared helpers: put, chip_at, led_glow, end card)

A = D / "assets"
MB, EB = A / "microbit.png", A / "extension_board.png"
LED, RES, SWITCH = A / "LED-icon.png", A / "Resistor.png", A / "Electronic-Switch.png"
SONAR, TEMP, MOTOR = A / "Ultrasonic-Sensor.png", A / "Temperature-Sensor.png", A / "DC-Motor.png"
FIG11, FIG12 = A / "figure_11.png", A / "figure_12.png"
BB = {k: A / "tc" / f"bb_{k}.png" for k in ("plain", "row", "rail")}
CLIPS = {"correct": A / "sim" / "correct.mp4", "reversed": A / "sim" / "reversed.mp4"}
CLIP_LEN, CLIP_FPS = 4.0, 10
EB_JUMPER = (452, 150)        # red 3V3/VCC/5V jumper on the extension board (source px)

GROUP_OF = {"title": "tc", "circuit": "tc", "schematic": "schem", "flow": "schem", "voltage": "water",
            "current": "water", "breadboard": "bb", "strips": "bb", "rails": "bb", "levels": "volt",
            "warning": "volt", "jumper": "volt"}
HARD_CUT_INTO = set()

ON_SCREEN = ["សៀគ្វី", "Circuit", "សៀគ្វីពេញលេញ", "Complete circuit", "គំនូសសៀគ្វី", "Schematic", "ថ្ម", "Battery",
             "រេស៊ីស្ទ័រ", "Resistor", "អិលអ៊ីឌី", "LED", "+", "−", "ដី", "GND", "បូក → ដក (ដី)", "+ → − (GND)",
             "តង់ស្យុង", "Voltage", "ចរន្ត", "Current", "សម្ពាធទឹក", "Water pressure", "បិទ", "Closed", "បើក", "Open",
             "ប៉ូល", "Polarity", "ម្ខាងណាក៏បាន", "Either way", "ត្រូវប៉ូល", "Correct", "បញ្ច្រាស", "Reversed",
             "ប៊្រេដបត", "Breadboard", "រន្ធ", "Holes", "ជួរតែមួយ = ភ្ជាប់គ្នា", "Same row = connected",
             "បន្ទះលោហៈ", "Metal strip", "ជួរភ្លើង", "Power rails", "3.3V", "5V", "មីក្រូប៊ីត = 3.3V",
             "micro:bit = 3.3V", "អាចខូច", "Can damage", "មិនស្ថិរ", "Unstable", "សេនស័រ 5V", "5V sensor",
             "VCC: 3.3V / 5V", "ប្តូរភ្លើងសេនស័រ", "Sensor power", "ប៊ូតុង", "Button", "សេនស័រចម្ងាយ",
             "Distance sensor", "សេនស័រកម្តៅ", "Temperature", "ម៉ូទ័រ", "Motor", "ការក្លែងធ្វើ", "Tinkercad simulation",
             "សិក្សាថិច", "Seksaa Tech"]


def vert():
    return S.H > S.W


# ---------------------------------------------------------------- Tinkercad clips
@functools.lru_cache(maxsize=4)
def _clip_dir(name):
    out = D / "out" / "cache" / name
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(CLIP_LEN * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIPS[name]), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=16)
def clip_frame(name, t):
    n = min(int(CLIP_LEN * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1
    return Image.open(_clip_dir(name) / f"{n:04d}.jpg").convert("RGB")


@functools.lru_cache(maxsize=8)
def still(path):
    return Image.open(path).convert("RGB")


# clip px (740x1240) of the parts in the Tinkercad circuit
CLIP_XY = {"led": (480, 70), "resistor": (555, 375), "battery": (470, 900), "plus": (475, 600), "minus": (470, 1150)}


def monitor_clip(img, box, frame, lt, delay=0.0, a=1.0, tag=("ការក្លែងធ្វើ", "Tinkercad simulation")):
    """T.monitor + placement so callouts can target clip px. -> (x0, y0, scale) of the frame on canvas."""
    s = T.monitor(img, box, frame, lt, a=a, delay=delay, tag=tag)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return (cx - frame.width * s / 2, cy - frame.height * s / 2, s)


# ================================================================ 00 components
PARTS = [(SWITCH, "ប៊ូតុង", "Button"), (LED, "អិលអ៊ីឌី", "LED"), (RES, "រេស៊ីស្ទ័រ", "Resistor"),
         (SONAR, "សេនស័រចម្ងាយ", "Distance sensor"), (TEMP, "សេនស័រកម្តៅ", "Temperature"), (MOTOR, "ម៉ូទ័រ", "Motor")]


def scene_components(img, lt, dur):
    v = vert()
    cx, cy = (S.W / 2, 430) if not v else (S.W / 2, 760)
    T.part(img, MB, cx, cy, 381 * (1.0 if not v else 1.1), lt, 0.0, max_scale=1.0 if not v else 1.1)
    rx, ry = (640, 330) if not v else (400, 460)
    for i, (src, kh, en) in enumerate(PARTS):
        t0 = 0.4 + i * max(0.35, dur * 0.11)
        ang = -math.pi / 2 + i * 2 * math.pi / len(PARTS)
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        M.put(img, src, x, y, 150 if not v else 170, lt, t0)
        if ease_out(seg(lt, t0 + 0.3, t0 + 0.7)) > 0:
            M.chip_at(img, kh, en, (x, y + (105 if not v else 120)), lt, t0 + 0.3, size=26)


# ================================================================ 01-02 the circuit (Tinkercad)
def tc_box():
    return (560, 50, 1360, 900) if not vert() else (240, 200, 840, 1180)


def scene_title(img, lt, dur):
    v = vert()
    pl = monitor_clip(img, tc_box(), clip_frame("correct", 2.0), lt)
    tx, ty = ((tc_box()[2] + 260, 420) if not v else (S.W / 2, 1300))
    if not v:
        CT.title(img, "សៀគ្វី", "Circuit", 1640, 400, lt, 0.4, 110)
    else:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((S.W / 2 - 230, 1220, S.W / 2 + 230, 1420), 30, fill=(8, 14, 18, 230))
        paste_alpha(img, lay, (0, 0), ease_out(seg(lt, 0.3, 0.8)))
        CT.title(img, "សៀគ្វី", "Circuit", S.W / 2, 1290, lt, 0.4, 100)
    return pl


def scene_circuit(img, lt, dur):
    v = vert()
    pl = monitor_clip(img, tc_box(), clip_frame("correct", 2.0), 9.0)
    to = lambda k: T.to_canvas(pl, CLIP_XY[k])  # noqa: E731
    items = [("battery", "ថ្ម", "Battery"), ("resistor", "រេស៊ីស្ទ័រ", "Resistor"), ("led", "អិលអ៊ីឌី", "LED")]
    for i, (k, kh, en) in enumerate(items):
        t0 = 0.3 + i * dur * 0.15
        p = to(k)
        if not v:
            lab = (tc_box()[2] + 90, p[1]) if k != "battery" else (tc_box()[0] - 90, p[1])
        else:                      # 9:16: all labels in the free strip right of the monitor
            lab = (tc_box()[2] + 20, p[1] + (40 if k == "led" else 0))
        T.callout(img, p, lab, kh, en, lt, t0, size=34)
    t_done = 0.3 + 3 * dur * 0.15
    M.chip_at(img, "សៀគ្វីពេញលេញ", "Complete circuit",
              ((tc_box()[2] + 300, 820) if not v else (S.W / 2, 1360)), lt, t_done, size=40)
    M.led_glow(img, (to("led")[0] - 204 * 0.35, to("led")[1] - 150 * 0.35, 0.35), seg(lt, t_done, t_done + 0.4) * 0.6)


# ================================================================ 03-04 schematic
def schem_box():
    return (260, 150, 1060, 790) if not vert() else (170, 330, 910, 1130)


def battery_terminals(box):
    x0, y0, x1, y1 = box
    my = (y0 + y1) / 2
    return (x0, my - 40), (x0, my + 40)          # + on top plate, − below


def schematic_loop(box):
    """Conventional current path: battery + → up → resistor → right → LED → down → back to battery −."""
    x0, y0, x1, y1 = box
    plus, minus = battery_terminals(box)
    return [plus, (x0, y0), (x1, y0), (x1, y1), (x0, y1), minus]


def _poly_at(pts, k):
    return T._poly_point(pts, k)


def schematic(img, box, lt, a=1.0, show=3, flow=0.0, led=0.0, switch=None, labels=True):
    """Lab-style schematic: battery (left), resistor zig-zag (top), LED (right), optional switch (bottom).
    show: how many symbols are revealed (1 battery, 2 + resistor, 3 + LED). switch: None | 0 open … 1 closed."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    my = (y0 + y1) / 2
    W = (150, 170, 180)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    lw = 5
    rx0, rx1 = (x0 + x1) / 2 - 110, (x0 + x1) / 2 + 110
    ly0, ly1 = my - 70, my + 70
    sx0, sx1 = (x0 + x1) / 2 - 70, (x0 + x1) / 2 + 70
    # wires (gaps where symbols sit)
    segs = [((x0, y0), (x0, my - 40)), ((x0, my + 40), (x0, y1)), ((x0, y0), (rx0, y0)), ((rx1, y0), (x1, y0)),
            ((x1, y0), (x1, ly0)), ((x1, ly1), (x1, y1)), ((x1, y1), (sx1 if switch is not None else x0, y1))]
    if switch is not None:
        segs.append(((sx0, y1), (x0, y1)))
    for p, q in segs:
        d.line((p, q), fill=W + (255,), width=lw)
    # battery: long (+) and short (−) plates
    if show >= 1:
        d.line(((x0 - 46, my - 40), (x0 + 46, my - 40)), fill=WHITE + (255,), width=7)
        d.line(((x0 - 26, my + 40), (x0 + 26, my + 40)), fill=WHITE + (255,), width=11)
        d.line(((x0, my - 40), (x0, my - 30)), fill=W + (255,), width=lw)
    # resistor zig-zag
    if show >= 2:
        n, pts = 8, [(rx0, y0)]
        for i in range(1, n):
            pts.append((rx0 + (rx1 - rx0) * i / n, y0 + (-26 if i % 2 else 26)))
        pts.append((rx1, y0))
        d.line(pts, fill=WHITE + (255,), width=lw, joint="curve")
    else:
        d.line(((rx0, y0), (rx1, y0)), fill=W + (90,), width=2)
    # LED: triangle pointing down (+ at top), bar, two arrows
    if show >= 3:
        tri = [(x1 - 46, ly0 + 10), (x1 + 46, ly0 + 10), (x1, ly1 - 14)]
        d.polygon(tri, outline=WHITE + (255,), width=lw)
        d.line(((x1 - 46, ly1 - 14), (x1 + 46, ly1 - 14)), fill=WHITE + (255,), width=lw)
        d.line(((x1, ly0), (x1, ly0 + 10)), fill=W + (255,), width=lw)
        d.line(((x1, ly1 - 14), (x1, ly1)), fill=W + (255,), width=lw)
        for k in (0, 1):
            ax, ay = x1 + 60, my - 10 + k * 34
            d.line(((ax, ay), (ax + 36, ay - 26)), fill=WHITE + (255,), width=3)
            d.polygon([(ax + 36, ay - 26), (ax + 22, ay - 24), (ax + 32, ay - 14)], fill=WHITE + (255,))
    else:
        d.line(((x1, ly0), (x1, ly1)), fill=W + (90,), width=2)
    # switch on the bottom wire
    if switch is not None:
        ang = (1 - clamp01(switch)) * 0.55
        d.ellipse((sx1 - 7, y1 - 7, sx1 + 7, y1 + 7), fill=WHITE + (255,))
        d.ellipse((sx0 - 7, y1 - 7, sx0 + 7, y1 + 7), fill=WHITE + (255,))
        d.line(((sx0, y1), (sx0 + (sx1 - sx0) * math.cos(ang), y1 - (sx1 - sx0) * math.sin(ang))),
               fill=WHITE + (255,), width=lw)
    paste_alpha(img, lay, (0, 0), a)
    if labels:
        f = font(34, "Medium")
        if show >= 1:
            draw_text(img, (x0 - 70, my - 44), "+", font(44), RED, a, anchor="mm")
            draw_text(img, (x0 - 70, my + 44), "−", font(44), CYAN, a, anchor="mm")
            T.note((x0 - 90, my - 70, x0 - 50, my - 18), "sym:+", a)
            T.note((x0 - 90, my + 18, x0 - 50, my + 70), "sym:-", a)
    if led > 0 and show >= 3:
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((x1 - 60, my - 60, x1 + 60, my + 60), fill=(255, 70, 60, 255))
        T.bloom(img, g, 36, 1.3 * led * a)
    if flow > 0:
        pts = schematic_loop(box)
        g = T.light_layer(img)
        gd = ImageDraw.Draw(g)
        n = 14
        for i in range(n):
            k = ((i / n) + lt * 0.12) % 1.0
            px, py = _poly_at(pts, k)
            gd.ellipse((px - 8, py - 8, px + 8, py + 8), fill=AMBER + (255,))
        T.bloom(img, g, 10, 1.2 * flow * a)
        paste_alpha(img, g, (0, 0), flow * a)


def _schem_side(img, lt, keys_t):
    """16:9: the Tinkercad circuit small on the right for comparison."""
    if vert():
        return
    monitor_clip(img, (1240, 160, 1820, 800), clip_frame("correct", 2.0), 9.0, tag=("សៀគ្វីពិត", "Real circuit"))


ON_SCREEN += ["សៀគ្វីពិត", "Real circuit"]


def scene_schematic(img, lt, dur):
    box = schem_box()
    show = 1 + int(clamp01((lt - dur * 0.35) / (dur * 0.5)) * 2.99)
    schematic(img, box, lt, ease_out(seg(lt, 0.0, 0.5)), show=show)
    _schem_side(img, lt, None)
    x0, y0, x1, y1 = box
    my = (y0 + y1) / 2
    names = [((x0 - 70, my + 120), "ថ្ម", "Battery"), (((x0 + x1) / 2, y0 - 70), "រេស៊ីស្ទ័រ", "Resistor"),
             ((x1 + 20, my + 140), "អិលអ៊ីឌី", "LED")]
    for i, (xy, kh, en) in enumerate(names):
        if show > i:
            M.chip_at(img, kh, en, xy, lt, dur * 0.35 + i * dur * 0.17, size=28)
    T.title_chip(img, "គំនូសសៀគ្វី", "Schematic", lt)


def scene_flow(img, lt, dur):
    box = schem_box()
    schematic(img, box, lt, 1.0, show=3, flow=ease_out(seg(lt, 0.3, 1.0)), led=ease_out(seg(lt, 0.6, 1.2)))
    _schem_side(img, lt, None)
    plus, minus = battery_terminals(box)
    dx = -150 if not vert() else 140           # 9:16: inside the loop (left of the battery is off-screen)
    M.chip_at(img, "បូក", "+", (plus[0] + dx, plus[1] - 10), lt, 0.3, size=30)
    M.chip_at(img, "ដី", "GND", (minus[0] + dx, minus[1] + 20), lt, dur * 0.65, size=30)
    T.title_chip(img, "បូក → ដក (ដី)", "+ → − (GND)", lt)


# ================================================================ 05-06 water analogy
def water_geo():
    if not vert():
        return dict(tank=(150, 230, 470, 640), tap=(760, 560), pipe_y=600, out_x=980, schem=(1180, 260, 1720, 700))
    return dict(tank=(140, 250, 420, 590), tap=(690, 545), pipe_y=575, out_x=900, schem=(250, 860, 830, 1300))


def water(img, lt, open_k, a=1.0):
    g = water_geo()
    x0, y0, x1, y1 = g["tank"]
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), 18, outline=(170, 190, 200, 255), width=6)
    lvl = y0 + 70 + 20 * open_k
    d.rectangle((x0 + 6, lvl + 4 * math.sin(lt * 2), x1 - 6, y1 - 6), fill=(40, 140, 220, 230))
    py = g["pipe_y"]
    d.rectangle((x1, py - 18, g["out_x"], py + 18), fill=(120, 130, 140, 255))
    tx, ty = g["tap"]
    d.rectangle((tx - 30, py - 34, tx + 30, py + 34), fill=(150, 160, 170, 255))
    ang = open_k * math.pi / 2
    hx, hy = tx + 70 * math.cos(ang), py - 50 - 70 * math.sin(ang) * 0 - 10
    d.line(((tx, py - 34), (tx, py - 60)), fill=(200, 60, 60, 255), width=10)
    d.line(((tx - 50 * math.cos(ang), py - 60 - 50 * math.sin(ang) * 0.3),
            (tx + 50 * math.cos(ang), py - 60 + 50 * math.sin(ang) * 0.3)), fill=(220, 70, 70, 255), width=12)
    paste_alpha(img, lay, (0, 0), a)
    if open_k > 0.05:
        w = T.light_layer(img)
        wd = ImageDraw.Draw(w)
        for i in range(10):
            k = ((i / 10) + lt * 0.8) % 1.0
            x = x1 + (g["out_x"] - x1) * k
            wd.ellipse((x - 7, py - 7, x + 7, py + 7), fill=(120, 200, 255, 255))
        for i in range(8):
            k = ((i / 8) + lt * 1.2) % 1.0
            wd.ellipse((g["out_x"] + 10 - 6, py + 30 + 140 * k - 6, g["out_x"] + 10 + 6, py + 30 + 140 * k + 6),
                       fill=(120, 200, 255, 255))
        paste_alpha(img, w, (0, 0), open_k * a)


def scene_voltage(img, lt, dur):
    g = water_geo()
    water(img, lt, 0.0, ease_out(seg(lt, 0, 0.5)))
    schematic(img, g["schem"], lt, ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.5)), show=3, switch=0.0, labels=False)
    x0, y0, x1, y1 = g["tank"]
    M.chip_at(img, "សម្ពាធទឹក", "Water pressure", ((x0 + x1) / 2, y1 + 60), lt, 0.6, size=30)
    M.chip_at(img, "បិទ", "Closed", (g["tap"][0], g["pipe_y"] - 140), lt, dur * 0.35, size=30)
    T.title_chip(img, "តង់ស្យុង", "Voltage", lt)


def scene_current(img, lt, dur):
    g = water_geo()
    k = ease_io(seg(lt, 0.3, 1.1))
    water(img, lt, k)
    sx0, sy0, sx1, sy1 = g["schem"]
    schematic(img, g["schem"], lt, 1.0, show=3, switch=k, flow=k, led=k, labels=False)
    M.chip_at(img, "បើក", "Open", (g["tap"][0], g["pipe_y"] - 140), lt, 0.3, size=30)
    if lt > dur * 0.55:
        mx, my = (sx1 - 60, sy1 + 120) if not vert() else (sx1 + 60, sy0 - 60)
        pl = M.put(img, MOTOR, mx, my, 130, lt, dur * 0.55)
    T.title_chip(img, "ចរន្ត", "Current", lt)


# ================================================================ 07 polarity
def scene_polarity(img, lt, dur):
    v = vert()
    if not v:
        L, R_ = (560, 420), (1360, 420)
    else:
        L, R_ = (S.W / 2, 560), (S.W / 2, 1120)
    for side, (cx, cy) in (("res", L), ("led", R_)):
        t0 = 0.3 if side == "res" else dur * 0.45
        k = ease_out(seg(lt, t0, t0 + 0.5))
        if k <= 0:
            continue
        lay = T.light_layer(img)
        bw, bh = (620, 620) if not v else (760, 460)
        ImageDraw.Draw(lay).rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 26,
                                              fill=(10, 18, 22, 200), outline=(70, 90, 96, 255), width=2)
        paste_alpha(img, lay, (0, 0), k)
        if side == "res":
            for j, flip in enumerate((False, True)):
                sp = T.sprite(str(RES)).rotate(90 if not flip else -90, expand=True)
                T.part(img, sp, cx - 40, cy - 100 + j * 170, 150, lt, t0 + j * 0.2, shadow=False, max_scale=1.2)
                mark(img, (cx + 200, cy - 100 + j * 170), True, k)
            M.chip_at(img, "ម្ខាងណាក៏បាន", "Either way", (cx, cy + bh / 2 - 50), lt, t0 + 0.4, size=30)
        else:
            M.put(img, LED, cx - 120, cy - 10, 300, lt, t0)
            M.chip_at(img, "ត្រូវប៉ូល", "Correct", (cx + 110, cy - 70), lt, t0 + 0.4, size=30)
            mark(img, (cx + 250, cy - 70), True, ease_out(seg(lt, t0 + 0.6, t0 + 0.9)), 44)
            M.chip_at(img, "បញ្ច្រាស", "Reversed", (cx + 110, cy + 60), lt, t0 + 0.8, size=30)
            mark(img, (cx + 250, cy + 60), False, ease_out(seg(lt, t0 + 1.0, t0 + 1.3)), 44)
    T.title_chip(img, "ប៉ូល", "Polarity", lt)


ON_SCREEN += []


def mark(img, xy, ok, k, size=56):
    """Drawn ✓ / ✗ (the Khmer font has no check-mark glyphs)."""
    if k <= 0:
        return
    x, y = xy
    r = size / 2
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    if ok:
        d.line(((x - r, y), (x - r * 0.25, y + r * 0.7), (x + r, y - r * 0.8)), fill=GREEN + (255,), width=10,
               joint="curve")
    else:
        d.line(((x - r * 0.8, y - r * 0.8), (x + r * 0.8, y + r * 0.8)), fill=RED + (255,), width=10)
        d.line(((x - r * 0.8, y + r * 0.8), (x + r * 0.8, y - r * 0.8)), fill=RED + (255,), width=10)
    T.bloom(img, lay, 8, 0.6 * k)
    paste_alpha(img, lay, (0, 0), k)


# ================================================================ 08 simulation: correct vs reversed
def scene_sim(img, lt, dur):
    v = vert()
    half = dur * 0.5
    if not v:
        boxes = [(160, 50, 900, 810), (1020, 50, 1760, 810)]
    else:
        boxes = [(90, 230, 530, 1260), (550, 230, 990, 1260)]
    for i, name in enumerate(("correct", "reversed")):
        t0 = 0.2 if i == 0 else half
        if lt < t0:
            continue
        pl = monitor_clip(img, boxes[i], clip_frame(name, min(3.9, 0.5 + (lt - t0) % 3.4)), lt, t0)
        ok = name == "correct"
        bx0, by0, bx1, by1 = boxes[i]
        y = by1 + 55 if not v else by1 + 70
        M.chip_at(img, *(("ត្រូវប៉ូល", "Correct") if ok else ("បញ្ច្រាស", "Reversed")), ((bx0 + bx1) / 2, y), lt,
                  t0 + 0.6, size=34)
        mark(img, ((bx0 + bx1) / 2 + (170 if not v else 0), y - (0 if not v else 90)), ok,
             ease_out(seg(lt, t0 + 0.8, t0 + 1.1)), 60)


# ================================================================ 09-11 breadboard
def bb_box():
    return (330, 80, 1840, 900) if not vert() else (60, 420, 1020, 1120)


def _bb(img, key, lt, delay=0.0, a=1.0):
    return monitor_clip(img, bb_box(), still(BB[key]), lt, delay, a, tag=("ប៊្រេដបត", "Breadboard"))


# capture px (1872x1216 = css x2 from the hover points used in tinkercad capture)
BB_SRC = {"hole": (626, 800), "row_top": (626, 688), "rail_plus": (626, 1136), "rail_minus": (626, 1080)}


def scene_breadboard(img, lt, dur):
    pl = _bb(img, "plain", lt)
    p = T.to_canvas(pl, BB_SRC["hole"])
    lab = (p[0] + 380, p[1] - 160) if not vert() else (p[0] + 260, p[1] - 260)
    T.callout(img, p, lab, "រន្ធ", "Holes", lt, dur * 0.5, size=36)
    T.title_chip(img, "ប៊្រេដបត", "Breadboard", lt)


def scene_strips(img, lt, dur):
    v = vert()
    t_bb = dur * 0.5
    if lt < t_bb + 0.4:
        a = 1 - ease_io(seg(lt, t_bb, t_bb + 0.4))
        if not v:
            M.put(img, FIG11, 640, 400, 380, lt, 0.2, a)
            M.put(img, FIG12, 1380, 400, 330, lt, 0.8, a)
            M.chip_at(img, "បន្ទះលោហៈ", "Metal strip", (1380, 680), lt, 1.2, a, size=32)
        else:
            M.put(img, FIG11, S.W / 2, 560, 330, lt, 0.2, a)
            M.put(img, FIG12, S.W / 2, 1010, 300, lt, 0.8, a)
            M.chip_at(img, "បន្ទះលោហៈ", "Metal strip", (S.W / 2, 1250), lt, 1.2, a, size=32)
    if lt > t_bb:
        pl = _bb(img, "row", lt, t_bb)
        p = T.to_canvas(pl, BB_SRC["row_top"])
        lab = (p[0] + 420, p[1] - 150) if not v else (p[0] + 200, p[1] - 280)
        T.callout(img, p, lab, "ជួរតែមួយ = ភ្ជាប់គ្នា", "Same row = connected", lt, t_bb + 0.6, size=32)
    T.title_chip(img, "ជួរតែមួយ = ភ្ជាប់គ្នា", "Same row = connected", lt)


def scene_rails(img, lt, dur):
    v = vert()
    pl = _bb(img, "rail", lt)
    p = T.to_canvas(pl, BB_SRC["rail_plus"])
    m = T.to_canvas(pl, BB_SRC["rail_minus"])
    lab_p = (1640, p[1] + 10) if not v else (p[0] - 220, p[1] + 150)
    lab_m = (1640, m[1] - 120) if not v else (m[0] + 200, m[1] + 170)
    T.callout(img, p, lab_p, "បូក", "+", lt, 0.5, size=32)
    T.callout(img, m, lab_m, "ដក", "−", lt, 0.9, size=32)
    T.title_chip(img, "ជួរភ្លើង", "Power rails", lt)


ON_SCREEN += ["បូក", "ដក"]


# ================================================================ 12-14 3.3 V vs 5 V
def volt_geo():
    if not vert():
        return dict(mb=(620, 420), s=1.1, right=(1340, 420))
    return dict(mb=(S.W / 2, 560), s=1.2, right=(S.W / 2, 1150))


def badge(img, xy, text, col, lt, delay=0.0, size=64):
    k = ease_out(seg(lt, delay, delay + 0.4))
    if k <= 0:
        return
    from res_scenes import numfont
    f = numfont(size)
    w = T.text_w(text, f) + 60
    x, y = xy
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle((x - w / 2, y - size * 0.8, x + w / 2, y + size * 0.8), 22,
                                          fill=(10, 18, 22, 230), outline=tuple(col) + (255,), width=4)
    paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (x, y), text, f, col, k, anchor="mm")
    T.note((x - w / 2, y - size * 0.8, x + w / 2, y + size * 0.8), "badge:" + text, k)


def scene_levels(img, lt, dur):
    g = volt_geo()
    T.part(img, MB, *g["mb"], 381 * g["s"], 9.0, max_scale=g["s"])
    rx, ry = g["right"]
    if not vert():
        badge(img, (rx - 120, ry - 80), "3.3V", GREEN, lt, 0.4)
        badge(img, (rx + 160, ry - 80), "5V", AMBER, lt, 0.8)
        M.chip_at(img, "មីក្រូប៊ីត = 3.3V", "micro:bit = 3.3V", (rx + 20, ry + 120), lt, dur * 0.6, size=36)
    else:
        badge(img, (rx - 160, ry - 120), "3.3V", GREEN, lt, 0.4)
        badge(img, (rx + 160, ry - 120), "5V", AMBER, lt, 0.8)
        M.chip_at(img, "មីក្រូប៊ីត = 3.3V", "micro:bit = 3.3V", (rx, ry + 60), lt, dur * 0.6, size=36)
    T.title_chip(img, "3.3V · 5V", None, lt)


def scene_warning(img, lt, dur):
    v = vert()
    g = volt_geo()
    pl = T.part(img, MB, *g["mb"], 381 * g["s"], 9.0, max_scale=g["s"])
    p0 = M.pad(pl, "P0")
    rx, ry = g["right"]
    src = (rx - 160, ry - 120) if not v else (rx - 200, ry - 90)
    badge(img, src, "5V", RED, lt, 0.3)
    T.wire_pulse(img, [src, (src[0], p0[1] + 90), (p0[0], p0[1] + 90), p0], lt,
                 ((lt * 0.8) % 1.0) if lt > 0.6 else -1, RED, ease_out(seg(lt, 0.4, 0.8)))
    mark(img, (p0[0], p0[1] - 70), False, ease_out(seg(lt, 1.0, 1.3)), 70)
    M.chip_at(img, "អាចខូច", "Can damage", (src[0] + (220 if not v else 260), src[1]), lt, 1.1, size=32)
    t2 = dur * 0.5
    if lt > t2:
        sx, sy = (rx + 200, ry + 160) if not v else (rx + 230, ry + 40)
        M.put(img, SONAR, sx, sy, 170, lt, t2)
        M.chip_at(img, "សេនស័រ 5V", "5V sensor", (sx, sy + 130), lt, t2 + 0.3, size=28)
        M.chip_at(img, "មិនស្ថិរ", "Unstable", (sx, sy - 140), lt, t2 + 0.8, size=30)
    T.title_chip(img, "3.3V · 5V", None, lt)


def scene_jumper(img, lt, dur):
    v = vert()
    s = 1.3 if not v else 1.5
    cx, cy = (720, 450) if not v else (S.W / 2, 640)
    pl = T.part(img, EB, cx, cy, 369 * s, lt, 0.0, max_scale=s, key_white=True)
    p = T.to_canvas(pl, EB_JUMPER)
    T.pin_ring(img, p, lt, 0.6, AMBER, r=int(34 * s))
    lab = (p[0] + 330, p[1] - 40) if not v else (S.W / 2, cy + 369 * s / 2 + 110)
    T.callout(img, p, lab, "ប្តូរភ្លើងសេនស័រ", "Sensor power", lt, 0.9, size=34)
    M.chip_at(img, "VCC: 3.3V / 5V", None, ((p[0] + 470, p[1] + 110) if not v else (S.W / 2, cy + 369 * s / 2 + 250)),
              lt, 1.5, size=34)
    T.title_chip(img, "3.3V · 5V", None, lt)


# ================================================================ 15 outro + end card
end_lines = M.end_lines


def scene_outro(img, lt, dur):
    t_end = dur * 0.55
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        sub = Image.new("RGBA", img.size, (0, 0, 0, 0))
        scene_components(sub, 9.0, 6.0)
        paste_alpha(img, sub, (0, 0), a * ease_out(seg(lt, 0.0, 0.5)))
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"components": scene_components, "title": scene_title, "circuit": scene_circuit, "schematic": scene_schematic,
          "flow": scene_flow, "voltage": scene_voltage, "current": scene_current, "polarity": scene_polarity,
          "sim": scene_sim, "breadboard": scene_breadboard, "strips": scene_strips, "rails": scene_rails,
          "levels": scene_levels, "warning": scene_warning, "jumper": scene_jumper, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
