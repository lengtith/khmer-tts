"""Programming Week 8 mini-project: LED Pattern Player (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

Real Tinkercad clip assets/sim/pattern_screen.mp4 (whole page, 1920x1080 CSS px, design "LED Pattern Player":
red/yellow/green LEDs on D13/D12/D11 with 220 ohm, built by lab/tc_build.py). Measured: chase rounds start 2.65 s,
Serial lines at 4.45 / 6.6 / 9.4 / 11.6 s ("Mode 1 ... 9", "Mode 2 ... 6" alternating).
"""
import functools, pathlib, re, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_fn"), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"),
                str(D.parent / "prog_math"), str(D.parent / "prog_if"), str(D.parent / "prog_loops"),
                str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import paste_alpha, draw_text, font  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import mc_scenes as M  # noqa: E402
from ps_scenes import Ed, editor, chip, k_at, mono, ed_geo, slot, mark  # noqa: E402
from pv_scenes import panel  # noqa: E402
from pm_scenes import eq_row  # noqa: E402
from pfn_scenes import code_line  # noqa: E402
import tc_screen as TS  # noqa: E402
TS.URL = "tinkercad.com · Circuit design LED Pattern Player"

A = D / "assets"
INO = (A / "sim" / "pattern.ino").read_text().splitlines()
TITLE = "pattern.ino"
YELLOW = (240, 210, 70)

SETUP = INO[0:10]           # globals + setup()
LOOP_IF = INO[11:23]        # loop() up to the else branch
REPORT = INO[23:29]         # println, mode + 1, wrap, delay
CHASE = INO[31:44]
BLINK = INO[45:59]

SERIAL_AT = [4.45, 6.6, 9.4, 11.6]          # clip times of the Serial lines (measured)
CHASE_AT = 2.65                              # first chase step in the clip
RUN_FROM = 2.3                               # run scene starts the clip here (just before the LEDs)
CIRCUIT = (420, 150, 1000, 760)              # LEDs + resistors + top of the Uno (CSS px)
MON = (1305, 905, 1585, 985)                 # Serial Monitor text, 4 lines (CSS px)

GROUP_OF = {"chase": "fns", "blink_all": "fns", "report": "tail", "next_mode": "tail"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


def report_line(mode):
    """Serial Monitor line printed by one loop() pass (model of pattern.ino)."""
    return (f"Mode 1: chase x3, total blinks: {3 * 3}" if mode == 1
            else f"Mode 2: blinkAll x2, total blinks: {2 * 3}")


def serial_lines(t):
    """Serial Monitor text at clip time t."""
    return [report_line(1 if i % 2 == 0 else 2) for i, s in enumerate(SERIAL_AT) if t >= s]


# ---------------------------------------------------------------- real Tinkercad clip
@functools.lru_cache(maxsize=1)
def screen():
    return TS.Screen(A / "sim" / "pattern_screen.mp4")


@functools.lru_cache(maxsize=64)
def _crop(n, rect, scale):
    scr = screen()
    fr = TS._load(str(scr.cache / f"{n:04d}.jpg")).crop(rect)
    return fr.resize((int(fr.width * scale), int(fr.height * scale)), Image.LANCZOS)


def clip_crop(t, rect, scale=1.0):
    scr = screen()
    n = min(int(scr.length * scr.fps) - 1, int(max(0.0, t) * scr.fps)) + 1
    return _crop(n, rect, scale)


def circuit_box():
    return (60, 170, 900, 930) if not vert() else (110, 250, 970, 1060)


def serial_box():
    return (960, 360, 1880, 680) if not vert() else (40, 1100, 1040, 1420)


def circuit(img, lt, t_clip, delay=0.0, zoom=None):
    """Circuit panel (real Tinkercad crop). zoom=t: open on the whole page and zoom onto the circuit at t."""
    box = circuit_box()
    fr = clip_crop(t_clip, CIRCUIT, 1.15 if not vert() else 1.3)
    a = 1.0
    if zoom is not None:
        a = TS.establish(img, lt, screen(), t_clip, box, fr, CIRCUIT, t_zoom=zoom, delay=delay)
    T.monitor(img, box, fr, lt, a=a, delay=delay + (0.2 if zoom is None else 0.0))


def serial(img, lt, t_clip, delay=0.0):
    fr = clip_crop(t_clip, MON, 2.9 if not vert() else 3.3)
    T.monitor(img, serial_box(), fr, lt, delay=delay, tag=("ផ្ទាំងសៀរៀល", "Serial Monitor"))


# ---------------------------------------------------------------- LED row (drawn model of the three LEDs)
LEDS = [("11", GREEN), ("12", YELLOW), ("13", RED)]


def chase_on(t, step=0.35):
    """Index of the lit LED (0 = pin 11) while chase() runs, None in the gap after pin 13."""
    i = int(max(0.0, t) / step) % 4
    return i if i < 3 else None


def blink_on(t, period=0.8):
    return (max(0.0, t) % period) < period / 2


def led_row(img, center, lit, k, r=46, gap=170):
    """Three LEDs (pins 11, 12, 13) with pin labels; lit = set of indexes."""
    if k <= 0:
        return
    cx, cy = center
    for i, (pin, col) in enumerate(LEDS):
        x = cx + (i - 1) * gap
        on = i in lit
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        body = col if on else tuple(int(c * 0.32) for c in col)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=body + (255,), outline=tuple(col) + (255,), width=4)
        if on:
            T.bloom(img, lay, 22, 0.9 * k)
        paste_alpha(img, lay, (0, 0), k)
        draw_text(img, (x, cy + r + 36), pin, mono(34), MUTED, k, anchor="mm")
    T.note((cx - gap - r, cy - r, cx + gap + r, cy + r + 60), "leds", k)


# ================================================================ 00 hook
SKILLS = [("អថេរ", "Variables"), ("ការគណនា", "Math"), ("អ៊ីហ្វ · អែលស៍", "if / else"), ("រង្វិលជុំ", "Loops"),
          ("អនុគមន៍", "Functions")]


def scene_hook(img, lt, dur):
    v = vert()
    for i, (kh, en) in enumerate(SKILLS):
        if not v:
            xy = (250 + i * 355, 360)
        else:
            xy = (S.W / 2, 320 + i * 150)
        chip(img, kh, en, xy, lt, 0.2 + i * 0.35, size=34)
    t1 = dur * 0.55
    k = k_at(lt, t1)
    if k > 0:
        y0 = 520 if not v else 1080
        for i in range(5):
            x = (250 + i * 355) if not v else S.W / 2
            if not v:
                T.arrow(img, (x, 420), (S.W / 2 + (x - S.W / 2) * 0.25, y0 + 10), k, MUTED, 3, 12)
        led_row(img, (S.W / 2, y0 + 120 if not v else y0 + 70), {0, 1, 2} if blink_on(lt - t1) else set(), k)
    xy = (S.W / 2, 840) if not v else (S.W / 2, 1320)
    chip(img, "គម្រោងតូច · កម្មវិធីលេងលំនាំភ្លើង", "Mini-Project · LED Pattern Player", xy, lt, t1 + 0.3, size=40)


# ================================================================ 01 requirements
REQS = [("លំនាំពីរ ជាអនុគមន៍", "2 patterns as functions"), ("មូដ ជ្រើសលំនាំ ដោយ អ៊ីហ្វ · អែលស៍", "mode picks with if / else"),
        ("របាយការណ៍ ក្នុងផ្ទាំងសៀរៀល", "Report in the Serial Monitor")]


def scene_requirements(img, lt, dur):
    v = vert()
    step = dur * 0.25
    for i, (kh, en) in enumerate(REQS):
        t = 0.4 + i * step
        if not v:
            mx, xy = 470, (1000, 330 + i * 200)
        else:
            mx, xy = 120, (S.W / 2 + 50, 420 + i * 220)
        c = chip(img, kh, en, xy, lt, t, size=36)
        if c is not None:
            mxy = (xy[0] - c.width / 2 - 60, xy[1]) if not v else (mx, xy[1])
            mark(img, mxy, True, k_at(lt, t + 0.4), 50)
    T.title_chip(img, "តម្រូវការ", "Requirements", lt)


# ================================================================ 02 wiring (real Tinkercad)
def scene_wiring(img, lt, dur):
    v = vert()
    circuit(img, lt, 2.0, delay=0.1, zoom=1.4)       # sim running, LEDs still off
    if not v:
        chip(img, "ព្រិន 11 · 12 · 13", "Pins 11 · 12 · 13", (1400, 360), lt, 2.6, size=34)
        chip(img, "រេស៊ីស្ទ័រ 220 អូម × 3", "220 ohm resistor each", (1400, 560), lt, dur * 0.55, size=34)
        chip(img, "ជើងខ្លី → GND", "Short leg → GND", (1400, 760), lt, dur * 0.7, size=34)
    else:
        chip(img, "ព្រិន 11 · 12 · 13", "Pins 11 · 12 · 13", (S.W / 2, 1150), lt, 2.6, size=32)
        chip(img, "រេស៊ីស្ទ័រ 220 អូម × 3", "220 ohm resistor each", (S.W / 2, 1300), lt, dur * 0.55, size=32)


# ================================================================ 03 flowchart
def _diamond(img, c, w, h, k, col):
    lay = T.light_layer(img)
    x, y = c
    ImageDraw.Draw(lay).polygon([(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)],
                                fill=(12, 24, 28, 235), outline=tuple(col) + (255,), width=3)
    paste_alpha(img, lay, (0, 0), k)


def flow_geo():
    if not vert():
        cx, dx, ys, bw, bh = S.W / 2, 330, [230, 380, 540, 690, 840], 400, 84
    else:
        cx, dx, ys, bw, bh = S.W / 2, 250, [320, 520, 740, 960, 1170], 420, 104
    return cx, dx, ys, bw, bh


def scene_flowchart(img, lt, dur):
    cx, dx, ys, bw, bh = flow_geo()
    v = vert()
    f = mono(34 if not v else 32)
    ks = [k_at(lt, 0.3 + i * dur * 0.15) for i in range(5)]
    # 0 loop()
    b = (cx - bw / 2, ys[0] - bh / 2, cx + bw / 2, ys[0] + bh / 2)
    if ks[0] > 0:
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).ellipse(b, fill=(12, 24, 28, 235), outline=GREEN + (255,), width=3)
        paste_alpha(img, lay, (0, 0), ks[0])
        draw_text(img, (cx, ys[0]), "loop()", f, WHITE, ks[0], anchor="mm")
        T.note(b, "f:loop", ks[0])
    # 1 decision
    dw, dh = (440, 120) if not v else (520, 150)
    if ks[1] > 0:
        T.arrow(img, (cx, b[3] + 4), (cx, ys[1] - dh / 2 - 4), ks[1], MUTED, 3, 12)
        _diamond(img, (cx, ys[1]), dw, dh, ks[1], AMBER)
        draw_text(img, (cx, ys[1]), "mode == 1 ?", f, WHITE, ks[1], anchor="mm")
        T.note((cx - dw / 2, ys[1] - dh / 2, cx + dw / 2, ys[1] + dh / 2), "f:if", ks[1])
    # 2 branches
    bw2 = bw * 0.85 if not v else 400
    for sgn, txt, lab, col in ((-1, "chase() × 3", "yes", CYAN), (1, "blinkAll(2)", "no", CYAN)):
        x = cx + sgn * dx
        r = (x - bw2 / 2, ys[2] - bh / 2, x + bw2 / 2, ys[2] + bh / 2)
        if ks[2] > 0:
            T.arrow(img, (cx + sgn * dw / 2, ys[1]), (x, r[1] - 4), ks[2], MUTED, 3, 12)
            draw_text(img, (cx + sgn * (dw / 2 + 40), ys[1] - 30), lab, mono(28), GREEN if sgn < 0 else RED,
                      ks[2], anchor="mm")
            T.block(img, r, "", None, ks[2], col)
            draw_text(img, (x, ys[2]), txt, f, WHITE, ks[2], anchor="mm")
            T.note(r, "f:" + txt, ks[2])
    # 3 report, 4 mode + 1
    for i, txt in ((3, "Serial.println(blinks)"), (4, "mode = mode + 1")):
        w = bw * 1.35 if not v else 760
        r = (cx - w / 2, ys[i] - bh / 2, cx + w / 2, ys[i] + bh / 2)
        if ks[i] > 0:
            if i == 3:
                for sgn in (-1, 1):
                    T.arrow(img, (cx + sgn * dx, ys[2] + bh / 2 + 4), (cx + sgn * w / 4, r[1] - 4), ks[i], MUTED, 3, 12)
            else:
                T.arrow(img, (cx, ys[3] + bh / 2 + 4), (cx, r[1] - 4), ks[i], MUTED, 3, 12)
            T.block(img, r, "", None, ks[i], AMBER if i == 3 else GREEN)
            draw_text(img, (cx, ys[i]), txt, f, WHITE, ks[i], anchor="mm")
            T.note(r, "f:" + txt, ks[i])
    if not v:
        T.title_chip(img, "គំនូសតាងលំហូរ", "Flowchart", lt)


# ================================================================ 04 setup
def scene_setup(img, lt, dur):
    ed = ed_geo(len(SETUP), status=False)
    editor(img, ed, SETUP, lt, 0.0, title=TITLE,
           hl=[(5, 2, 22, CYAN, k_at(lt, 0.5)), (6, 2, 22, CYAN, k_at(lt, 0.7)), (7, 2, 22, CYAN, k_at(lt, 0.9)),
               (8, 2, 21, AMBER, k_at(lt, dur * 0.35)), (0, 0, 13, GREEN, k_at(lt, dur * 0.6)),
               (1, 0, 15, GREEN, k_at(lt, dur * 0.65))])
    chip(img, "ព្រិនទាំងបី ជាទិន្នផល", "3 pins as OUTPUT", slot(0, 3), lt, 0.5, size=32)
    chip(img, "ចាប់ផ្តើមផ្ទាំងសៀរៀល", "Start the Serial Monitor", slot(1, 3), lt, dur * 0.35, size=32)
    chip(img, "មូដ និងអថេររាប់ · ខាងក្រៅ", "mode + counter · global", slot(2, 3), lt, dur * 0.6, size=32)


# ================================================================ 05 chase
def _side_leds(img, lt, lit, t):
    xy = (1400, 470) if not vert() else (S.W / 2, 1150)
    led_row(img, xy, lit, k_at(lt, t), r=44 if not vert() else 40, gap=150)
    return xy


def scene_chase(img, lt, dur):
    ed = ed_geo(len(CHASE), status=False)
    t1 = dur * 0.3
    i = chase_on(lt - t1) if lt > t1 else None
    rows = {0: [2, 3], 1: [5, 6], 2: [8, 9]}.get(i, [])
    editor(img, ed, CHASE, lt, 0.0, title=TITLE, active=rows[0] if rows else None,
           hl=[(0, 5, 12, AMBER, k_at(lt, 0.4)), (11, 2, 22, GREEN, k_at(lt, dur * 0.75))])
    xy = _side_leds(img, lt, {i} if i is not None else set(), t1)
    if not vert():
        chip(img, "ម្តងមួយ · 11 → 12 → 13", "One at a time", (xy[0], 700), lt, t1 + 0.4, size=32)
        chip(img, "blinks + 3", None, (xy[0], 840), lt, dur * 0.75, size=34)
    else:
        chip(img, "blinks + 3", None, (S.W / 2, 1340), lt, dur * 0.75, size=32)
    T.title_chip(img, "ឆេស", "chase()", lt)


# ================================================================ 06 blinkAll
def scene_blink_all(img, lt, dur):
    ed = ed_geo(len(BLINK), status=False)
    t1 = dur * 0.45
    on = lt > t1 and blink_on(lt - t1) and lt - t1 < 1.6
    editor(img, ed, BLINK, lt, 0.0, title=TITLE,
           hl=[(0, 14, 23, GREEN, k_at(lt, dur * 0.2)), (2, 2, 36, CYAN, k_at(lt, t1)),
               (2, 22, 27, GREEN, k_at(lt, t1))])
    xy = _side_leds(img, lt, {0, 1, 2} if on else set(), t1)
    if not vert():
        chip(img, "ថាមស៍ · ចំនួនដង", "times · how many", (xy[0], 700), lt, dur * 0.2, size=32)
        chip(img, "blinkAll(2) → 2 ដង", "blinks twice", (xy[0], 840), lt, t1 + 0.3, size=32)
    else:
        chip(img, "ថាមស៍ · ចំនួនដង", "times · how many", (S.W / 2, 1340), lt, dur * 0.2, size=32)
    T.title_chip(img, "ប្លីងអល់", "blinkAll()", lt)


# ================================================================ 07 loop + if/else
def scene_loop_if(img, lt, dur):
    ed = (Ed(90, 190, 1080, len(LOOP_IF), 25, status=False) if not vert()
          else Ed(40, 290, 1000, len(LOOP_IF), 27, status=False))   # long Serial.print rows
    editor(img, ed, LOOP_IF, lt, 0.0, title=TITLE,
           hl=[(2, 2, 13, GREEN, k_at(lt, 0.5)), (3, 2, 16, AMBER, k_at(lt, dur * 0.3)),
               (4, 4, 33, CYAN, k_at(lt, dur * 0.45)), (8, 2, 8, RED, k_at(lt, dur * 0.7)),
               (9, 4, 15, CYAN, k_at(lt, dur * 0.75))])
    for i, (kh, en, t) in enumerate((("blinks = 0 · ចាប់ផ្តើមថ្មី", "Reset the counter", 0.5),
                                     ("មូដ 1 → ឆេស × 3", "mode 1 → chase × 3", dur * 0.45),
                                     ("ផ្សេងទៀត → ប្លីងអល់ 2", "else → blinkAll(2)", dur * 0.75))):
        xy = (1500, slot(i, 3)[1]) if not vert() else slot(i, 3)
        chip(img, kh, en, xy, lt, t, size=32)


# ================================================================ 08 report
def scene_report(img, lt, dur):
    v = vert()
    rows = [("chase() × 3", "3 × 3 = 9"), ("blinkAll(2)", "2 × 3 = 6")]
    for r, (left, right) in enumerate(rows):
        if not v:
            b = (240, 260 + r * 190, 1680, 400 + r * 190)
        else:
            b = (60, 330 + r * 200, 1020, 470 + r * 200)
        eq_row(img, b, left, right, lt, 0.5 + r * dur * 0.35, size=48 if not v else 40, col=AMBER)
    y = 740 if not v else 930
    k = k_at(lt, dur * 0.55)
    if k > 0:
        for i, mode in enumerate((1, 2)):
            line = report_line(mode)
            yy = y + i * (80 if not v else 90)
            code_line(img, (S.W / 2, yy), line, 34 if not v else 30, k_at(lt, dur * 0.55 + i * 0.4),
                      [(len(line) - 1, len(line), GREEN, k_at(lt, dur * 0.7 + i * 0.4))])
    T.title_chip(img, "របាយការណ៍", "Report", lt)


# ================================================================ 09 next mode
def scene_next_mode(img, lt, dur):
    v = vert()
    ed = ed_geo(len(REPORT), status=False)
    editor(img, ed, REPORT, lt, 0.0, title=TITLE,
           hl=[(1, 2, 18, GREEN, k_at(lt, 0.4)), (2, 2, 17, AMBER, k_at(lt, dur * 0.35)),
               (3, 4, 13, AMBER, k_at(lt, dur * 0.45))])
    t1 = dur * 0.55
    k = k_at(lt, t1)
    if k > 0:
        n = int(max(0.0, lt - t1) / 0.8)
        mode = 1 + n % 2
        xy = (1400, 470) if not v else (S.W / 2, 980)
        b = (xy[0] - 250, xy[1] - 90, xy[0] + 250, xy[1] + 90)
        T.block(img, b, "", None, k, CYAN if mode == 1 else AMBER, glow=0.3 * k)
        draw_text(img, xy, f"mode = {mode}", mono(64), WHITE, k, anchor="mm")
        T.note(b, "mode", k)
    xy = (1400, 760) if not v else (S.W / 2, 1260)
    chip(img, "1 → 2 → 1 → 2 …", "Patterns take turns", xy, lt, t1 + 0.3, size=34)


# ================================================================ 10 run (real Tinkercad)
def scene_run(img, lt, dur):
    t = min(RUN_FROM + lt, screen().length - 0.1)
    circuit(img, lt, t, delay=0.1, zoom=1.2)
    serial(img, lt, max(t, SERIAL_AT[0] + 0.1), delay=max(0.0, SERIAL_AT[0] - RUN_FROM))


# ================================================================ 11 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        items = [("បន្ថែមលំនាំទីបី", "Add a third pattern"), ("អថេរល្បឿន ជំនួស 200", "A speed variable for 200")]
        for i, (kh, en) in enumerate(items):
            xy = (S.W / 2, 400 + i * 200) if not v else (S.W / 2, 600 + i * 220)
            chip(img, kh, en, xy, lt, 0.2 + i * 0.5, a=a, size=40)
        T.title_chip(img, "សាកល្បង", "Challenges", lt, a=a)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "requirements": scene_requirements, "wiring": scene_wiring,
          "flowchart": scene_flowchart, "setup": scene_setup, "chase": scene_chase, "blink_all": scene_blink_all,
          "loop_if": scene_loop_if, "report": scene_report, "next_mode": scene_next_mode, "run": scene_run,
          "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s)
