"""Programming lesson 7: conditional statements (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

Editor panel (prog_syntax), eq rows (prog_math), drawn decision diamonds; real Tinkercad clip assets/sim/if.mp4
(Serial Monitor running if.ino: every case, the = bug, && and ||; line times measured -> CLIP_LINES).
"""
import functools, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "prog_math"),
                str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
import tc_screen as TS  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import mc_scenes as M  # noqa: E402
from ps_scenes import Ed, editor, chip, mark, k_at, mono, ed_geo  # noqa: E402
from pv_scenes import panel  # noqa: E402
from pm_scenes import eq_row  # noqa: E402

A = D / "assets"
UNO = A / "uno.png"
CLIP, CLIP_LEN, CLIP_FPS = A / "sim" / "if.mp4", 10.0, 15
CLIP_LINES = [("a = 3: less than 5", 3.83), ("a = 5: equal to 5", 4.83), ("a = 11: greater than 5", 5.83),
              ("a = 5 (bug): equal to 5 / now a = 5", 6.83), ("AND: false", 7.83), ("OR: true", 8.9)]
CASES = [(3, "less than 5"), (5, "equal to 5"), (11, "greater than 5")]
BUG_LINES = ["a = 5 (bug): equal to 5", "now a = 5"]
AND_RESULT, OR_RESULT = False, True
COMPARE = [("==", "ស្មើ", "Equal"), ("!=", "មិនស្មើ", "Not equal"), ("<", "តូចជាង", "Less than"),
           (">", "ធំជាង", "Greater than"), ("<=", "តូចជាងឬស្មើ", "Less or equal"), (">=", "ធំជាងឬស្មើ", "Greater or equal")]

IF_CODE = ["int a = 3;", "", "void setup()", "{", "  Serial.begin(9600);", "  if (a < 5) {",
           '    Serial.println("less than 5");', "  }", "}"]
ELSE_CODE = ["int a = 5;", "", "void setup()", "{", "  Serial.begin(9600);", "  if (a < 5) {",
             '    Serial.println("less than 5");', "  } else {", '    Serial.println(">= 5");', "  }", "}"]
ELSEIF_CODE = ["int a = 11;", "", "  if (a < 5) {", '    Serial.println("less than 5");', "  } else if (a == 5) {",
               '    Serial.println("equal to 5");', "  } else {", '    Serial.println("greater than 5");', "  }"]

GROUP_OF = {"if": "ifc", "if_false": "ifc", "bug": "bug", "bug_tip": "bug", "and": "bool", "or": "bool"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


# ---------------------------------------------------------------- Serial Monitor clip
@functools.lru_cache(maxsize=1)
def _clip_dir():
    out = D / "out" / "cache" / "if"
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(CLIP_LEN * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIP), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=64)
def _frame(n):
    fr = Image.open(_clip_dir() / f"{n:04d}.jpg").convert("RGB").crop((0, 0, 380, 214))      # the printed lines only
    return fr.resize((int(fr.width * 2.4), int(fr.height * 2.4)), Image.LANCZOS)


def clip_frame(t):
    return _frame(min(int(CLIP_LEN * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1)


def mon_box():
    return (1180, 200, 1860, 700) if not vert() else (110, 960, 970, 1420)


def monitor(img, lt, i, lead=1.2, zoom=None):
    """zoom=t: open on the whole Tinkercad page, zoom onto the Serial Monitor at scene time t."""
    t = CLIP_LINES[i][1]
    t_prev = CLIP_LINES[i - 1][1] + 0.3 if i > 0 else 0.0     # earlier lines stay visible: never a blank monitor
    tc = min(max(t - lead + lt, t_prev), t + 0.9)
    fr = clip_frame(tc)
    a = 1.0
    if zoom is not None:
        scr = screen("if")
        a = TS.establish(img, lt, scr, tc, mon_box(), fr, scr.monitor_target(190, 107, 4, -2), t_zoom=zoom)
    T.monitor(img, mon_box(), fr, lt, a=a, delay=0.2)

@functools.lru_cache(maxsize=4)
def screen(name):
    """Whole Tinkercad page recording of the same sketch (lab/tc_screen.py)."""
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")



def left_ed(rows, size=None):
    if not vert():
        return Ed(60, 190, 1060, rows, size or 28, status=False)
    return Ed(60, 290, 960, rows, size or 28, status=False)


# ---------------------------------------------------------------- decision diamond
def diamond(img, cx, cy, w, h, text, k, col=AMBER, size=34, glow=0.0):
    if k <= 0:
        return
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.polygon(pts, fill=(12, 24, 28, 235))
    d.line(pts + pts[:1], fill=tuple(col) + (255,), width=4)
    if glow > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).line(pts + pts[:1], fill=tuple(col) + (255,), width=9)
        T.bloom(img, g, 12, glow * k)
    paste_alpha(img, lay, (0, 0), k)
    f = mono(size) if text.isascii() else font(size)
    draw_text(img, (cx, cy), text, f, WHITE, k, anchor="mm")
    T.note((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), "dia:" + text, k)


def box(img, b, text, k, col=CYAN, size=30, glow=0.0):
    if k <= 0:
        return
    T.block(img, b, "", None, k, col, glow=glow)
    f = mono(size) if text.isascii() else font(size)
    draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), text, f, WHITE, k, anchor="mm")
    T.note(b, "box:" + text, k)


def label(img, xy, text, k, col=MUTED, size=28):
    if k > 0:
        draw_text(img, xy, text, font(size, "Medium"), col, k, anchor="mm")


# ================================================================ 00 hook: programs decide
def scene_hook(img, lt, dur):
    v = vert()
    rows = [("ក្តៅពេក?", "បើកកង្ហារ", "Fan on"), ("ងងឹត?", "បើកភ្លើង", "Light on")]
    for i, (q, kh, en) in enumerate(rows):
        t = 0.4 + i * dur * 0.3
        k = k_at(lt, t)
        if not v:
            cx, cy, ox = 620, 330 + i * 330, 1300
        else:
            cx, cy, ox = S.W / 2, 450 + i * 520, S.W / 2
        if not v:
            diamond(img, cx, cy, 420, 230, q, k, size=40)
            T.arrow(img, (cx + 220, cy), (ox - 180, cy), k_at(lt, t + 0.4), GREEN, 4, 16)
            label(img, ((cx + 220 + ox - 180) / 2, cy - 30), "បាទ / ចាស", k_at(lt, t + 0.4), GREEN)
            chip(img, kh, en, (ox, cy), lt, t + 0.6, size=40)
        else:
            diamond(img, cx, cy, 420, 230, q, k, size=40)
            T.arrow(img, (cx, cy + 120), (cx, cy + 210), k_at(lt, t + 0.4), GREEN, 4, 16)
            chip(img, kh, en, (ox, cy + 270), lt, t + 0.6, size=40)
    T.title_chip(img, "ឃ្លាលក្ខខណ្ឌ", "Conditional statements", lt)


# ================================================================ 01-02 if
def scene_if(img, lt, dur):
    ed = ed_geo(9)
    t1, t2 = dur * 0.2, dur * 0.55
    hl = [(5, 5, 12, AMBER, k_at(lt, t1)), (6, 4, 33, CYAN, k_at(lt, t2))]
    editor(img, ed, IF_CODE, lt, 0.0, hl=hl, title="if.ino")
    if not vert():
        xy0, xy1 = (1420, 340), (1420, 560)
    else:
        xy0, xy1 = (S.W / 2, 1030), (S.W / 2, 1160)
    chip(img, "លក្ខខណ្ឌ · ពិត ឬ មិនពិត", "Condition · true or false", xy0, lt, t1, size=34)
    chip(img, "ដំណើរការពេលពិត", "Runs only when true", xy1, lt, t2, size=34)


def scene_if_false(img, lt, dur):
    v = vert()
    ed = ed_geo(9)
    editor(img, ed, IF_CODE, lt, -1.0, title="if.ino")
    if not v:
        b1, b2 = (1080, 300, 1860, 400), (1080, 470, 1860, 570)
    else:
        b1, b2 = (60, 1000, 1020, 1100), (60, 1160, 1020, 1260)
    eq_row(img, b1, "a = 3", '"less than 5"', lt, 0.4, ok=True, size=34)
    eq_row(img, b2, "a = 5", "(nothing)", lt, dur * 0.45, ok=False, size=34, col=MUTED)


# ================================================================ 03 else
def scene_else(img, lt, dur):
    v = vert()
    ed = ed_geo(11)
    kk = k_at(lt, dur * 0.3)
    editor(img, ed, ELSE_CODE, lt, 0.0, hl=[(7, 4, 10, AMBER, kk), (8, 4, 25, CYAN, k_at(lt, dur * 0.5))], title="if.ino")
    b = (1080, 420, 1860, 520) if not v else (60, 1060, 1020, 1160)
    eq_row(img, b, "a = 5", '">= 5"', lt, dur * 0.55, ok=True, size=34)
    xy = (1470, 300) if not v else (S.W / 2, 1260)
    chip(img, "ពេលលក្ខខណ្ឌមិនពិត", "When the condition is false", xy, lt, dur * 0.3, size=32)


# ================================================================ 04 else if (+ sim)
def scene_else_if(img, lt, dur):
    ed = left_ed(9, 26)
    step = max(0.6, dur * 0.18)
    t0 = 0.6
    hl = [(2, 5, 12, RED, k_at(lt, t0)), (4, 13, 21, RED, k_at(lt, t0 + step)),
          (6, 4, 8, GREEN, k_at(lt, t0 + 2 * step)), (7, 4, 34, GREEN, k_at(lt, t0 + 2 * step))]
    editor(img, ed, ELSEIF_CODE, lt, 0.0, hl=hl, title="if.ino")
    monitor(img, lt, 2, lead=t0 + 2 * step + 0.3, zoom=max(1.4, t0 + 2 * step - 0.6))


# ================================================================ 05 = vs ==
def scene_double_eq(img, lt, dur):
    v = vert()
    rows = [("a = 5", "ផ្តល់តម្លៃ", "Assign: put 5 into a", CYAN), ("a == 5", "ប្រៀបធៀប", "Compare: is a 5?", AMBER)]
    for i, (code, kh, en, col) in enumerate(rows):
        t = 0.3 + i * dur * 0.35
        k = k_at(lt, t)
        if not v:
            b = (300, 250 + i * 300, 960, 250 + i * 300 + 200)
            xy = (1360, 250 + i * 300 + 100)
        else:
            b = (140, 340 + i * 420, 940, 340 + i * 420 + 190)
            xy = (S.W / 2, 340 + i * 420 + 275)
        panel(img, b, k, col)
        draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), code, mono(96), WHITE, k, anchor="mm")
        T.note(b, code, k)
        chip(img, kh, en, xy, lt, t + 0.3, size=36)
    T.title_chip(img, "ការប្រៀបធៀប", "Comparison ==", lt)


# ================================================================ 06-07 the = bug (+ sim)
def scene_bug(img, lt, dur):
    v = vert()
    x0, y0, x1 = (60, 190, 1100) if not v else (60, 300, 1020)
    eq_row(img, (x0, y0, x1, y0 + 100), "if (a = 5) {", None, lt, 0.2, hl=(6, 7, RED), size=40)
    steps = [("a = 5", "a ក្លាយជា 5", "a becomes 5"), ("5 ≠ 0  →  true", "លេខមិនមែនសូន្យ គឺពិត", "Non-zero means true")]
    for i, (code, kh, en) in enumerate(steps):
        t = dur * (0.25 + 0.22 * i)
        k = k_at(lt, t)
        y = y0 + 170 + i * 170
        draw_text(img, (x0 + 30, y), code, mono(48), AMBER if i == 0 else GREEN, k, anchor="lm")
        w = mono(48).getlength(code)
        T.note((x0 + 30, y - 34, x0 + 30 + w, y + 34), "bugstep" + str(i), k)
        if not v:
            chip(img, kh, en, (x0 + 30 + w + 230, y), lt, t + 0.2, size=30)
        else:
            chip(img, kh, en, (S.W / 2, y + 72), lt, t + 0.2, size=30)
    monitor(img, lt, 3, lead=dur * 0.7)


def scene_bug_tip(img, lt, dur):
    v = vert()
    x0, y0, x1 = (60, 190, 1100) if not v else (60, 300, 1020)
    eq_row(img, (x0, y0, x1, y0 + 100), "if (a == 5) {", None, lt, -1.0, hl=(6, 8, GREEN), size=40)
    mark(img, (x1 - 50, y0 + 50), True, k_at(lt, 0.3), 44)
    chip(img, "ពិនិត្យសញ្ញាស្មើ · ភាគច្រើន ==", "Check your equals signs · usually ==",
         ((x0 + x1) / 2, y0 + 260) if not v else (S.W / 2, y0 + 250), lt, 0.5, size=34)
    monitor(img, lt, 3, lead=-1.0)


# ================================================================ 08 flowchart
def scene_flowchart(img, lt, dur):
    v = vert()
    sc = 1.0 if not v else 0.9
    cx = 640 if not v else 400
    ys = [230, 360, 520, 700, 860] if not v else [330, 470, 650, 860, 1060]
    kk = [k_at(lt, 0.2 + i * 0.35) for i in range(5)]
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((cx - 130, ys[0] - 40, cx + 130, ys[0] + 40), fill=(12, 24, 28, 235),
                                outline=GREEN + (255,), width=3)
    paste_alpha(img, lay, (0, 0), kk[0])
    draw_text(img, (cx, ys[0]), "ចាប់ផ្តើម", font(30), WHITE, kk[0], anchor="mm")
    T.note((cx - 130, ys[0] - 40, cx + 130, ys[0] + 40), "start", kk[0])
    box(img, (cx - 150, ys[1] - 40, cx + 150, ys[1] + 40), "a = 11", kk[1])
    path = 0 if lt < dur * 0.4 else (1 if lt < dur * 0.6 else 2)
    diamond(img, cx, ys[2], 340 * sc, 150 * sc, "a < 5 ?", kk[2], glow=1.0 if path == 0 else 0.0)
    diamond(img, cx, ys[3], 340 * sc, 150 * sc, "a == 5 ?", kk[3], glow=1.0 if path == 1 else 0.0)
    box(img, (cx - 210, ys[4] - 40, cx + 210, ys[4] + 40), '"greater than 5"', kk[4], GREEN if path == 2 else CYAN,
        size=26, glow=1.0 if path == 2 else 0.0)
    for j, (a_, b_) in enumerate(((ys[0] + 40, ys[1] - 40), (ys[1] + 40, ys[2] - 75 * sc),
                                   (ys[2] + 75 * sc, ys[3] - 75 * sc), (ys[3] + 75 * sc, ys[4] - 40))):
        T.arrow(img, (cx, a_ + 4), (cx, b_ - 4), kk[j + 1], MUTED, 3, 12)      # arrow appears with its target
    for i, yy in enumerate((ys[2], ys[3])):
        label(img, (cx + 40, yy + 75 * sc + 22), "ទេ", kk[3], RED, 26)
        rx = cx + 170 * sc
        T.arrow(img, (rx + 4, yy), (rx + 120, yy), kk[3], MUTED, 3, 12)
        label(img, (rx + 60, yy - 22), "បាទ", kk[3], GREEN, 24)
        box(img, (rx + 124, yy - 36, rx + 124 + (330 if not v else 300), yy + 36),
            '"less than 5"' if i == 0 else '"equal to 5"', kk[3], CYAN, size=24)
    T.title_chip(img, "ការសម្រេចចិត្ត", "Decision", lt)


# ================================================================ 09 comparison operators
def scene_compare_ops(img, lt, dur):
    v = vert()
    for i, (op, kh, en) in enumerate(COMPARE):
        k = k_at(lt, 0.3 + i * 0.3)
        if not v:
            r, c = divmod(i, 3)
            b = (360 + c * 420, 230 + r * 330, 360 + c * 420 + 360, 230 + r * 330 + 280)
        else:
            r, c = divmod(i, 2)
            b = (120 + c * 440, 300 + r * 360, 120 + c * 440 + 400, 300 + r * 360 + 310)
        panel(img, b, k, AMBER if op == "==" else CYAN)
        cx = (b[0] + b[2]) / 2
        draw_text(img, (cx, b[1] + 100), op, mono(96), WHITE, k, anchor="mm")
        draw_text(img, (cx, b[3] - 80), kh, font(38), WHITE, k, anchor="mm")
        draw_text(img, (cx, b[3] - 34), en, font(26, "Medium"), MUTED, k, anchor="mm")
        T.note(b, "cmp" + op, k)
    T.title_chip(img, "សញ្ញាប្រៀបធៀប", "Comparison operators", lt)


# ================================================================ 10-11 && and || (+ sim)
def _bool_scene(img, lt, dur, op, res, i_clip, kh, en, first):
    v = vert()
    x0, y0, x1 = (60, 190, 1100) if not v else (60, 300, 1020)
    enter = 0.2 if first else -1.0
    eq_row(img, (x0, y0, x1, y0 + 90), "a = 11;  b = 2;", None, lt, enter, size=36)
    expr = f"(a != 5) {op} (b > 3)"
    eq_row(img, (x0, y0 + 120, x1, y0 + 220), expr, None, lt, enter + 0.3, size=40)
    steps = [f"true {op} false", "true" if res else "false"]
    for i, s in enumerate(steps):
        t = dur * (0.3 + 0.2 * i)
        k = k_at(lt, t)
        y = y0 + 300 + i * 100
        col = GREEN if (i == 1 and res) else (RED if i == 1 else WHITE)
        draw_text(img, ((x0 + x1) / 2, y), ("→ " if i else "") + s, mono(52), col, k, anchor="mm")
        w = mono(52).getlength(("→ " if i else "") + s)
        T.note(((x0 + x1) / 2 - w / 2, y - 36, (x0 + x1) / 2 + w / 2, y + 36), "bool" + str(i), k)
    xy = ((x0 + x1) / 2, y0 + 560) if not v else (S.W / 2, y0 + 570)
    chip(img, kh, en, xy, lt, dur * 0.15, size=34)
    monitor(img, lt, i_clip, lead=dur * 0.7)


def scene_and(img, lt, dur):
    _bool_scene(img, lt, dur, "&&", AND_RESULT, 4, "និង · ពិតតែពេលទាំងពីរពិត", "AND · true only if both are true", True)
    T.title_chip(img, "និង", "AND &&", lt)


def scene_or(img, lt, dur):
    _bool_scene(img, lt, dur, "||", OR_RESULT, 5, "ឬ · ពិតបើមួយពិត", "OR · true if either is true", False)
    T.title_chip(img, "ឬ", "OR ||", lt)


# ================================================================ 12 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        for i, w in enumerate(("if", "else if", "else")):
            k = k_at(lt, 0.1 + i * 0.25) * a
            b = (260 + i * 480, 400, 260 + i * 480 + 420, 560) if not v else (190, 480 + i * 240, 890, 480 + i * 240 + 180)
            panel(img, b, k, CYAN)
            draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), w, mono(72), WHITE, k, anchor="mm")
            T.note(b, "o" + w, k)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "if": scene_if, "if_false": scene_if_false, "else": scene_else, "else_if": scene_else_if,
          "double_eq": scene_double_eq, "bug": scene_bug, "bug_tip": scene_bug_tip, "flowchart": scene_flowchart,
          "compare_ops": scene_compare_ops, "and": scene_and, "or": scene_or, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s)
