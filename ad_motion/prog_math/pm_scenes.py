"""Programming lesson 4: arithmetic operators (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

Reuses the editor panel (prog_syntax/ps_scenes.py) and the cup (prog_vars/pv_scenes.py). Real Tinkercad clip:
assets/sim/math.mp4 = Serial Monitor printing every result of the lesson, one per second (MATH_LINES, measured).
"""
import functools, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "microcontroller"),
                str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
import tc_screen as TS  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import mc_scenes as M  # noqa: E402
from ps_scenes import Ed, editor, chip, mark, k_at, mono  # noqa: E402
from pv_scenes import cup, panel  # noqa: E402

A = D / "assets"
UNO = A / "uno.png"
CLIP, CLIP_LEN, CLIP_FPS = A / "sim" / "math.mp4", 12.0, 15

# (expression as in math.ino, value printed by Tinkercad, clip time the line appears)
MATH_LINES = [("3 + 4", "7", 3.67), ("a + 3", "10", 4.67), ("2 - 10", "-8", 5.67), ("3 * 5", "15", 6.67),
              ("10 / 3", "3", 7.67), ("10.0 / 3", "3.33", 8.67), ("10 % 3", "1", 9.67),
              ("4 * 3 / (2 + 4) + 1", "3", 10.7)]
ORDER_STEPS = ["4 * 3 / (2 + 4) + 1", "4 * 3 / 6 + 1", "12 / 6 + 1", "2 + 1", "3"]
ORDER_HL = [(14, 21), (0, 5), (0, 6), (0, 5), None]       # part worked out next (char span) in each step
COMPOUND = [("a++", "a = a + 1"), ("a--", "a = a - 1"), ("a += 2", "a = a + 2"), ("a -= 3", "a = a - 3"),
            ("a *= 4", "a = a * 4"), ("a /= 2", "a = a / 2"), ("a %= 2", "a = a % 2")]
OPS = [("=", "ផ្តល់តម្លៃ", "Assign"), ("+", "បូក", "Add"), ("-", "ដក", "Subtract"), ("*", "គុណ", "Multiply"),
       ("/", "ចែក", "Divide"), ("%", "សំណល់", "Remainder")]

GROUP_OF = {"compound": "cp", "compound2": "cp"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


# ---------------------------------------------------------------- Serial Monitor clip
@functools.lru_cache(maxsize=1)
def _clip_dir():
    out = D / "out" / "cache" / "math"
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(CLIP_LEN * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIP), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=64)
def _frame(n):
    fr = Image.open(_clip_dir() / f"{n:04d}.jpg").convert("RGB").crop((0, 44, 260, 262))   # just the printed lines
    return fr.resize((int(fr.width * 2.4), int(fr.height * 2.4)), Image.LANCZOS)


def clip_frame(t):
    n = min(int(CLIP_LEN * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1
    return _frame(n)


def line_time(i, lt, lead=1.2):
    """Clip time so that line i appears `lead` s into the scene, then holds."""
    t = MATH_LINES[i][2]
    return min(t - lead + lt, t + 0.9)


def mon_box():
    return (1200, 190, 1860, 760) if not vert() else (190, 900, 890, 1430)


def monitor(img, lt, i, lead=1.2, zoom=None):
    """zoom=t: open on the whole Tinkercad page, zoom onto the Serial Monitor at scene time t."""
    t = line_time(i, lt, lead)
    fr = clip_frame(t)
    a = 1.0
    if zoom is not None:
        scr = screen("math")
        a = TS.establish(img, lt, scr, t, mon_box(), fr, scr.monitor_target(130, 109, 4, 20), t_zoom=zoom)
    T.monitor(img, mon_box(), fr, lt, a=a, delay=0.2)

@functools.lru_cache(maxsize=4)
def screen(name):
    """Whole Tinkercad page recording of the same sketch (lab/tc_screen.py)."""
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")



# ---------------------------------------------------------------- helpers
def eq_row(img, box, left, right, lt, t, ok=None, hl=None, size=44, col=GREEN):
    """Code panel 'left' and, after t + 0.6, '→ right' (result) inside it; hl = (c0, c1, colour)."""
    k = k_at(lt, t)
    if k <= 0:
        return
    panel(img, box, k, (70, 96, 104), fill=(8, 13, 16, 242), r=14, w=2)
    f = mono(size)
    x0, cy = box[0] + 26, (box[1] + box[3]) / 2
    if hl:
        c0, c1, hc = hl
        cw = f.getlength("M")
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((x0 + c0 * cw - 4, cy - size * 0.62, x0 + c1 * cw + 4, cy + size * 0.62), 8,
                                              fill=tuple(hc) + (70,), outline=tuple(hc) + (255,), width=3)
        paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (x0, cy), left, f, WHITE, k, anchor="lm")
    kr = k_at(lt, t + 0.6)
    if right is not None and kr > 0:
        draw_text(img, (box[2] - (90 if ok is not None else 26), cy), "→ " + right, f, col, kr, anchor="rm")
    if ok is not None:
        mark(img, (box[2] - 46, cy), ok, k_at(lt, t + 0.9), 40)
    T.note(box, "row:" + left, k)


def left_col():
    """Area left of the monitor (16:9) / above it (9:16)."""
    return (100, 200, 1120, 920) if not vert() else (60, 300, 1020, 900)


def dots(img, cx, cy, n, group, lt, t, r=22, gap=12):
    """n dots, grouped `group` at a time (boxes), the remainder amber."""
    k = k_at(lt, t)
    if k <= 0:
        return
    groups = n // group
    rem = n - groups * group
    gw = group * (2 * r + gap) + 24
    total = groups * (gw + 30) + rem * (2 * r + gap)
    x = cx - total / 2
    kg = k_at(lt, t + 0.8)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for g in range(groups):
        gx = x + g * (gw + 30)
        d.rounded_rectangle((gx, cy - r - 14, gx + gw - 12, cy + r + 14), 16, outline=CYAN + (int(255 * kg),), width=3)
        for j in range(group):
            px = gx + 12 + j * (2 * r + gap) + r
            d.ellipse((px - r, cy - r, px + r, cy + r), fill=CYAN + (255,))
    rx = x + groups * (gw + 30)
    for j in range(rem):
        px = rx + j * (2 * r + gap) + r
        d.ellipse((px - r, cy - r, px + r, cy + r), fill=AMBER + (255,))
    paste_alpha(img, lay, (0, 0), k)
    T.note((x, cy - r - 14, x + total, cy + r + 14), "dots", k)
    return rx + r


# ================================================================ 00 hook
def scene_hook(img, lt, dur):
    v = vert()
    if not v:
        T.part(img, UNO, 520, 470, 360, lt, 0.0, max_scale=1.0)
        c1, c2, fx = (1220, 330), (1640, 330), (1430, 600)
    else:
        T.part(img, UNO, S.W / 2, 520, 340, lt, 0.0, max_scale=1.0)
        c1, c2, fx = (S.W / 2 - 230, 900), (S.W / 2 + 230, 900), (S.W / 2, 1100)
    chip(img, "វ៉ុលពីសេនស័រ", "Sensor voltage", c1, lt, 0.5, size=34)
    T.arrow(img, (c1[0] + 120, c1[1]), (c2[0] - 110, c2[1]), k_at(lt, 1.0), MUTED, 4, 16)
    chip(img, "សីតុណ្ហភាព", "Temperature", c2, lt, 1.1, size=34)
    k = k_at(lt, dur * 0.45)
    if k > 0:
        txt = "temp = (volts - 0.5) * 100;"
        f = mono(34 if not v else 32)
        w = f.getlength(txt)
        b = (fx[0] - w / 2 - 26, fx[1] - 40, fx[0] + w / 2 + 26, fx[1] + 40)
        panel(img, b, k, (70, 96, 104), fill=(8, 13, 16, 242), r=14, w=2)
        draw_text(img, fx, txt, f, WHITE, k, anchor="mm")
        T.note(b, "formula", k)


# ================================================================ 01 six operators
def scene_ops(img, lt, dur):
    v = vert()
    for i, (op, kh, en) in enumerate(OPS):
        k = k_at(lt, 0.3 + i * 0.35)
        if not v:
            r, c = divmod(i, 3)
            b = (360 + c * 420, 230 + r * 330, 360 + c * 420 + 360, 230 + r * 330 + 280)
        else:
            r, c = divmod(i, 2)
            b = (120 + c * 440, 300 + r * 360, 120 + c * 440 + 400, 300 + r * 360 + 310)
        panel(img, b, k, AMBER if i == 0 else CYAN)
        cx = (b[0] + b[2]) / 2
        draw_text(img, (cx, b[1] + 100), op, mono(110), WHITE, k, anchor="mm")
        draw_text(img, (cx, b[3] - 80), kh, font(40), WHITE, k, anchor="mm")
        draw_text(img, (cx, b[3] - 34), en, font(26, "Medium"), MUTED, k, anchor="mm")
        T.note(b, "op" + op, k)
    T.title_chip(img, "សញ្ញាប្រមាណវិធី", "Arithmetic operators", lt)


# ================================================================ 02 assignment
def scene_assign(img, lt, dur):
    v = vert()
    if not v:
        cx_code, cy_code, cup_xy, xy1, xy2 = 620, 420, (1380, 500), (620, 640), (620, 790)
    else:
        cx_code, cy_code, cup_xy, xy1, xy2 = S.W / 2, 420, (S.W / 2, 760), (S.W / 2, 1060), (S.W / 2, 1200)
    k = k_at(lt, 0.2)
    f = mono(120 if not v else 100)
    draw_text(img, (cx_code, cy_code), "a = 7;", f, WHITE, k, anchor="mm")
    w = f.getlength("a = 7;")
    T.note((cx_code - w / 2, cy_code - 70, cx_code + w / 2, cy_code + 70), "code", k)
    kv = ease_io(seg(lt, dur * 0.35, dur * 0.35 + 0.8))
    cup(img, cup_xy[0], cup_xy[1], 0.95, "a", "int", "7", k_at(lt, 0.4), val_k=kv, val_dy=-160 * (1 - kv))
    chip(img, "មិនមែន ស្មើ ក្នុងគណិតវិទ្យា", "Not the equals of math class", xy1, lt, 0.8, size=34)
    chip(img, "ដាក់តម្លៃចូលអថេរ", "Puts a value into a variable", xy2, lt, dur * 0.4, size=34)
    T.title_chip(img, "សញ្ញាផ្តល់តម្លៃ", "Assignment =", lt)


# ================================================================ 03 a = 3 + 4
def scene_add(img, lt, dur):
    x0, y0, x1, _ = left_col()
    eq_row(img, (x0, y0 + 20, x1, y0 + 130), "a = 3 + 4;", "7", lt, 0.3, hl=(4, 9, AMBER))
    eq_row(img, (x0, y0 + 170, x1, y0 + 280), "Serial.println(a);", None, lt, 0.8)
    if vert():
        chip(img, "ខាងស្តាំគណនាមុន", "The right side first", (S.W / 2, 700), lt, 1.4, size=34)
    else:
        chip(img, "ខាងស្តាំគណនាមុន", "The right side first", ((x0 + x1) / 2, y0 + 420), lt, 1.4, size=34)
    monitor(img, lt, 0, lead=dur * 0.6, zoom=max(1.4, dur * 0.6 - 1.0))


# ================================================================ 04 a = a + 3
def scene_a_plus(img, lt, dur):
    v = vert()
    x0, y0, x1, _ = left_col()
    t1, t2 = dur * 0.3, dur * 0.55
    eq_row(img, (x0, y0 + 20, x1, y0 + 130), "a = a + 3;", None, lt, 0.2, hl=(4, 9, AMBER) if lt > t1 else None)
    k1 = k_at(lt, t1)
    if k1 > 0:
        y = y0 + 200
        txt = "7 + 3  →  10"
        draw_text(img, ((x0 + x1) / 2 if not v else S.W / 2, y), txt, mono(56), GREEN, k1, anchor="mm")
        T.note(((x0 + x1) / 2 - 220 if not v else S.W / 2 - 220, y - 40, (x0 + x1) / 2 + 220 if not v else S.W / 2 + 220,
                y + 40), "calc", k1)
    ks = ease_io(seg(lt, t2, t2 + 0.8))
    cxy = ((x0 + x1) / 2, y0 + 520) if not v else (S.W / 2 - 250, y0 + 470)
    if not v:
        cup(img, cxy[0], cxy[1], 0.8, "a", "int", "7" if ks < 0.5 else "10", k_at(lt, 0.3),
            val_col=WHITE if ks < 0.5 else GREEN, val_k=1.0 if ks <= 0 else abs(1 - 2 * ks))
    else:
        chip(img, "a : 7 → 10", None, (S.W / 2, y0 + 400), lt, t2, size=40)
    monitor(img, lt, 1, lead=t2 + 0.4)


# ================================================================ 05 subtract, multiply
def scene_sub_mul(img, lt, dur):
    x0, y0, x1, _ = left_col()
    eq_row(img, (x0, y0 + 20, x1, y0 + 130), "a = 2 - 10;", "-8", lt, 0.3)
    eq_row(img, (x0, y0 + 170, x1, y0 + 280), "a = 3 * 5;", "15", lt, dur * 0.55)
    xy = ((x0 + x1) / 2, y0 + 420) if not vert() else (S.W / 2, 720)
    chip(img, "ចំនួនគត់អាចអវិជ្ជមាន", "Ints can be negative", xy, lt, 1.2, size=34)
    monitor(img, lt, 2 if lt < dur * 0.55 + 0.2 else 3, lead=1.2 if lt < dur * 0.55 + 0.2 else 0.6)


# ================================================================ 06 integer division
def scene_div_int(img, lt, dur):
    v = vert()
    cx = S.W / 2
    eq_row(img, (cx - 400, 220 if not v else 320, cx + 400, 330 if not v else 430), "a = 10 / 3;", "3", lt, 0.2)
    dots(img, cx, 520 if not v else 640, 10, 3, lt, 0.9, r=26 if not v else 20)
    chip(img, "៣ ក្រុម · ផ្នែកទសភាគបាត់", "3 groups · the fraction is dropped", (cx, 720 if not v else 820), lt,
         dur * 0.5, size=34)
    T.title_chip(img, "ចែកចំនួនគត់", "Integer division", lt)


# ================================================================ 07 float division
def scene_div_float(img, lt, dur):
    x0, y0, x1, _ = left_col()
    eq_row(img, (x0, y0 + 20, x1, y0 + 130), "float f = 10 / 3;", "3.00", lt, 0.3, ok=False, col=RED, size=38)
    eq_row(img, (x0, y0 + 170, x1, y0 + 280), "float f = 10.0 / 3;", "3.33", lt, dur * 0.5, ok=True, size=38,
           hl=(10, 14, AMBER))
    xy = ((x0 + x1) / 2, y0 + 420) if not vert() else (S.W / 2, 720)
    chip(img, "១០ និង ៣ ជាចំនួនគត់", "10 and 3 are ints", xy, lt, 1.2, size=34)
    monitor(img, lt, 5, lead=dur * 0.5 + 0.6)


# ================================================================ 08 float math costs more
def scene_float_cost(img, lt, dur):
    v = vert()
    x0 = 300 if not v else 120
    w = 1300 if not v else 840
    rows = [("int", 0.22, GREEN, "លឿន", "Fast"), ("float", 1.0, AMBER, "យឺត · ប្រើអង្គចងចាំច្រើន", "Slow · more memory")]
    for i, (name, frac, col, kh, en) in enumerate(rows):
        y = (330 + i * 260) if not v else (380 + i * 380)
        k = k_at(lt, 0.3 + i * 0.6)
        kb = ease_io(seg(lt, 0.5 + i * 0.6, 1.5 + i * 0.6)) * frac
        draw_text(img, (x0, y), name, mono(56), WHITE, k, anchor="lm")
        bx = x0 + 220 if not v else x0
        by = y - 30 if not v else y + 60
        bw = (w - 220) if not v else w
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((bx, by, bx + bw, by + 60), 14, outline=(70, 96, 104, 255), width=2)
        if kb > 0:
            d.rounded_rectangle((bx, by, bx + bw * kb, by + 60), 14, fill=tuple(col) + (220,))
        paste_alpha(img, lay, (0, 0), k)
        T.note((x0, by, bx + bw, by + 60), "bar" + name, k)
        cxy = (bx + bw / 2, by + 140) if not v else (S.W / 2, by + 150)
        chip(img, kh, en, cxy, lt, 1.4 + i * 0.6, size=32)
    chip(img, "ប្រើ int បើមិនចាំបាច់", "Use int unless you need decimals", (S.W / 2, 860 if not v else 1250), lt,
         dur * 0.6, size=34)


# ================================================================ 09 modulo
def scene_modulo(img, lt, dur):
    v = vert()
    x0, y0, x1, _ = left_col()
    eq_row(img, (x0, y0 + 20, x1, y0 + 130), "a = 10 % 3;", "1", lt, 0.3, hl=(7, 8, AMBER))
    cx = (x0 + x1) / 2 if not v else S.W / 2
    dots(img, cx, y0 + 280 if not v else y0 + 260, 10, 3, lt, 0.8, r=20 if not v else 18)
    xy = (cx, y0 + 440) if not v else (S.W / 2, 720)
    chip(img, "នៅសល់ ១", "Remainder 1", xy, lt, dur * 0.45, size=36)
    monitor(img, lt, 6, lead=dur * 0.45)
    T.title_chip(img, "សំណល់", "Modulo %", lt)


# ================================================================ 10 order of operations
def scene_order(img, lt, dur):
    v = vert()
    tiers = [("( )", "វង់ក្រចកមុន", "Parentheses first"), ("*  /  %", "ពីឆ្វេងទៅស្តាំ", "Left to right"),
             ("+  -", "ចុងក្រោយ · ពីឆ្វេងទៅស្តាំ", "Last · left to right")]
    step = max(0.5, dur * 0.25)
    for i, (ops, kh, en) in enumerate(tiers):
        k = k_at(lt, 0.4 + i * step)
        if not v:
            b = (340, 220 + i * 230, 1580, 220 + i * 230 + 180)
        else:
            b = (90, 330 + i * 330, 990, 330 + i * 330 + 270)
        panel(img, b, k, AMBER if i == 0 else CYAN)
        draw_text(img, (b[0] + 50, (b[1] + b[3]) / 2), f"{i + 1}", font(64), MUTED, k, anchor="lm")
        if not v:
            draw_text(img, (b[0] + 170, (b[1] + b[3]) / 2), ops, mono(72), WHITE, k, anchor="lm")
            draw_text(img, (b[2] - 50, (b[1] + b[3]) / 2 - 18), kh, font(40), WHITE, k, anchor="rm")
            draw_text(img, (b[2] - 50, (b[1] + b[3]) / 2 + 34), en, font(26, "Medium"), MUTED, k, anchor="rm")
        else:
            draw_text(img, (b[0] + 150, b[1] + 80), ops, mono(64), WHITE, k, anchor="lm")
            draw_text(img, (b[0] + 150, b[1] + 170), kh, font(36), WHITE, k, anchor="lm")
            draw_text(img, (b[0] + 150, b[1] + 218), en, font(24, "Medium"), MUTED, k, anchor="lm")
        T.note(b, "tier" + str(i), k)
    T.title_chip(img, "លំដាប់ប្រមាណវិធី", "Order of operations", lt)


# ================================================================ 11 worked example
def scene_order_ex(img, lt, dur):
    v = vert()
    x0, y0, x1, _ = left_col()
    n = len(ORDER_STEPS)
    step = max(0.7, (dur * 0.8) / n)
    for i, (expr, hl) in enumerate(zip(ORDER_STEPS, ORDER_HL)):
        t = 0.3 + i * step
        if lt < t:
            break
        h = 100 if not v else 96
        b = (x0, y0 + i * (h + 14), x1, y0 + i * (h + 14) + h)
        last = i == n - 1
        eq_row(img, b, expr, None, lt, t, hl=(hl[0], hl[1], AMBER) if hl and lt < t + step else None,
               size=40 if not v else 38)
        if last:
            mark(img, (b[2] - 50, (b[1] + b[3]) / 2), True, k_at(lt, t + 0.4), 40)
    monitor(img, lt, 7, lead=0.3 + (n - 1) * step + 0.3)


# ================================================================ 12-13 compound operators
def scene_compound(img, lt, dur, rows=COMPOUND[:2], first=True):
    v = vert()
    cx = S.W / 2
    step = max(0.5, (dur * 0.7) / len(rows))
    for i, (short, long) in enumerate(rows):
        t = 0.3 + i * step if first else -1.0
        if not v:
            b = (300, 210 + i * (110 if len(rows) > 2 else 150), 1620, 210 + i * (110 if len(rows) > 2 else 150) + 92)
        else:
            b = (60, 320 + i * 120, 1020, 320 + i * 120 + 100)
        k = k_at(lt, t)
        panel(img, b, k, (70, 96, 104), fill=(8, 13, 16, 242), r=14, w=2)
        f = mono(48 if not v else 40)
        cy = (b[1] + b[3]) / 2
        draw_text(img, (b[0] + 40, cy), short, f, AMBER, k, anchor="lm")
        draw_text(img, (b[0] + (360 if not v else 260), cy), "គឺ", font(40 if not v else 36), MUTED, k, anchor="lm")
        draw_text(img, (b[0] + (470 if not v else 340), cy), long, f, WHITE, k, anchor="lm")
        T.note(b, "cmp" + short, k)
    T.title_chip(img, "ប្រមាណវិធីខ្លី", "Compound operators", lt)


def scene_compound2(img, lt, dur):
    v = vert()
    rows = COMPOUND
    step = max(0.4, (dur * 0.6) / (len(rows) - 2))
    for i, (short, long) in enumerate(rows):
        t = -1.0 if i < 2 else 0.3 + (i - 2) * step
        if not v:
            b = (300, 200 + i * 100, 1620, 200 + i * 100 + 84)
        else:
            b = (60, 320 + i * 120, 1020, 320 + i * 120 + 100)
        k = k_at(lt, t)
        panel(img, b, k, AMBER if i == 0 else (70, 96, 104), fill=(8, 13, 16, 242), r=14, w=2)
        f = mono(44 if not v else 40)
        cy = (b[1] + b[3]) / 2
        draw_text(img, (b[0] + 40, cy), short, f, AMBER, k, anchor="lm")
        draw_text(img, (b[0] + (360 if not v else 260), cy), "គឺ", font(40 if not v else 36), MUTED, k, anchor="lm")
        draw_text(img, (b[0] + (470 if not v else 340), cy), long, f, WHITE, k, anchor="lm")
        T.note(b, "cmp" + short, k)
    xy = (S.W / 2, 930 if not v else 1250)
    if not v:
        xy = (1780, 250)
    chip(img, "++ ក្នុងរង្វិលជុំ", "++ in loops", xy, lt, dur * 0.7, size=32)
    T.title_chip(img, "ប្រមាណវិធីខ្លី", "Compound operators", lt)


# ================================================================ 14 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        for i, (op, kh, en) in enumerate(OPS):
            k = k_at(lt, 0.1 + i * 0.15) * a
            if not v:
                b = (230 + i * 250, 380, 230 + i * 250 + 210, 560)
            else:
                r, c = divmod(i, 3)
                b = (120 + c * 300, 500 + r * 260, 120 + c * 300 + 240, 500 + r * 260 + 210)
            panel(img, b, k, CYAN)
            draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 10), op, mono(96), WHITE, k, anchor="mm")
            T.note(b, "op" + op, k)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "ops": scene_ops, "assign": scene_assign, "add": scene_add, "a_plus": scene_a_plus,
          "sub_mul": scene_sub_mul, "div_int": scene_div_int, "div_float": scene_div_float,
          "float_cost": scene_float_cost, "modulo": scene_modulo, "order": scene_order, "order_ex": scene_order_ex,
          "compound": scene_compound, "compound2": scene_compound2, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s)
