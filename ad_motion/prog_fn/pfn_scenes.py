"""Programming lesson 13: writing functions (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

isEven(i) returns 1 / 0, prints "i: even/odd"; sayHi() is a void function. Real Tinkercad clips:
assets/sim/fn.mp4 (fn.ino, first line 1.97 s then one every 0.5 s) and assets/sim/hi.mp4 (hi.ino, "hi" + "0: even"
at 1.07 s). Both are Serial Monitor crops (544x216).
"""
import functools, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "prog_math"),
                str(D.parent / "prog_if"), str(D.parent / "prog_loops"), str(D.parent / "microcontroller"),
                str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import mc_scenes as M  # noqa: E402
from ps_scenes import Ed, editor, chip, k_at, mono, ed_geo, slot  # noqa: E402
from pv_scenes import panel  # noqa: E402
from pm_scenes import eq_row  # noqa: E402
import tc_screen as TS  # noqa: E402

A = D / "assets"
CLIPS = {"fn": (A / "sim" / "fn.mp4", 11.0), "hi": (A / "sim" / "hi.mp4", 8.0)}
CLIP_FPS = 15
FIRST_LINE = {"fn": 1.97, "hi": 1.07}       # first Serial Monitor line (measured)
LINE_STEP = 0.5                               # delay(500)
HI_HOLD = 3.1                                 # hi.mp4 time where "hi" is still the top line

COUNTER = ["int i = 0;", "", "void setup()", "{", "  Serial.begin(9600);", "}", "", "void loop()", "{", "  i++;", "}"]
CALL = ["int i = 0;", "int e;", "", "void loop()", "{", "  e = isEven(i);", "  i++;", "}"]
LOOP = ["void loop()", "{", "  e = isEven(i);", "  Serial.print(i);", '  Serial.print(": ");', "  if (e == 1) {",
        '    Serial.println("even");', "  } else {", '    Serial.println("odd");', "  }", "  i++;", "  delay(500);", "}"]
DEFINE = ["void loop()", "{", "  e = isEven(i);", "  ...", "}", "", "int isEven(int a)", "{", "", "}"]
BODY = ["int isEven(int a)", "{", "  if (a % 2 == 0) {", "    return 1;", "  }", "}"]
BODY_FULL = ["int isEven(int a)", "{", "  if (a % 2 == 0) {", "    return 1;", "  } else {", "    return 0;", "  }", "}"]
SAYHI = ["void setup()", "{", "  Serial.begin(9600);", "  sayHi();", "}", "", "void sayHi()", "{",
         '  Serial.println("hi");', "}"]
TEMPLATE = ["returnType name(type param)", "{", "  // body", "  return value;", "}"]
TEMPLATE_PARTS = [(0, 0, 10, "ប្រភេទតម្លៃត្រឡប់", "Return type", AMBER),
                  (0, 11, 15, "ឈ្មោះអនុគមន៍", "Function name", CYAN),
                  (0, 16, 26, "ប៉ារ៉ាម៉ែត្រ", "Parameters", GREEN),
                  (2, 2, 9, "តួអនុគមន៍", "Function body", MUTED),
                  (3, 2, 15, "បញ្ជូនតម្លៃត្រឡប់", "Return a value", RED)]
MANY_HDR = "int f(int a, char c, float x)"
MANY_CALL = "f(3, 'y', 2.5);"
MANY_PAIRS = [("int a", "3", CYAN), ("char c", "'y'", AMBER), ("float x", "2.5", GREEN)]
MOD_ROWS = [(6, 0), (7, 1)]

GROUP_OF = {"call_first": "call", "return_relay": "call", "define": "def", "param_decl": "def",
            "body_mod": "body", "return_else": "body"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


def is_even(n):
    """Python model of isEven() in fn.ino."""
    return 1 if n % 2 == 0 else 0


def monitor_lines(name, t):
    """Serial Monitor text at clip time t (model of the sketch + measured timing)."""
    if t < FIRST_LINE[name]:
        return []
    n = int((t - FIRST_LINE[name]) / LINE_STEP) + 1
    rows = [f"{k}: {'even' if is_even(k) else 'odd'}" for k in range(n)]
    return (["hi"] if name == "hi" else []) + rows


# ---------------------------------------------------------------- Serial Monitor clips
@functools.lru_cache(maxsize=2)
def _clip_dir(name):
    src, ln = CLIPS[name]
    out = D / "out" / "cache" / name
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(ln * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=96)
def _frame(name, n):
    fr = Image.open(_clip_dir(name) / f"{n:04d}.jpg").convert("RGB").crop((0, 0, 260, 216))
    return fr.resize((int(fr.width * 2.4), int(fr.height * 2.4)), Image.LANCZOS)


def clip_frame(name, t):
    ln = CLIPS[name][1]
    return _frame(name, min(int(ln * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1)


def mon_box():
    return (1200, 190, 1860, 760) if not vert() else (190, 920, 890, 1430)


@functools.lru_cache(maxsize=2)
def screen(name):
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")


SCREEN_CROP = (130, 108, 4, -2)     # monitor crop (260x216 raw px) in CSS px + offset from the monitor text box


def monitor(img, lt, name, start=0.4, t_max=None, zoom=None):
    """Clip starts at its first printed line (never a blank panel) and plays in real time, held at t_max.
    zoom=t: open on the whole Tinkercad page and zoom onto the Serial Monitor at scene time t."""
    t0 = FIRST_LINE[name] + 0.05
    t_max = t_max or CLIPS[name][1] - 0.1
    t = min(t0 + max(0.0, lt - start), t_max)
    fr = clip_frame(name, t)
    a = 1.0
    if zoom is not None:
        scr = screen(name)
        a = TS.establish(img, lt, scr, t, mon_box(), fr, scr.monitor_target(*SCREEN_CROP), t_zoom=zoom,
                            delay=max(0.0, start - 0.5))
    T.monitor(img, mon_box(), fr, lt, a=a, delay=0.2)


def left_ed(rows, size=None):
    if not vert():
        return Ed(60, 190, 1080, rows, size or 28, status=False)
    return Ed(60, 290, 960, rows, size or 28, status=False)


def code_line(img, xy, text, size, k, spans=(), anchor_x="m"):
    """One big code line in a panel; spans: (c0, c1, colour, k). -> (x0, y, char width)."""
    f = mono(size)
    w = f.getlength(text)
    x = xy[0] - w / 2 if anchor_x == "m" else xy[0]
    y = xy[1]
    b = (x - 30, y - size * 1.0, x + w + 30, y + size * 1.0)
    panel(img, b, k, (70, 96, 104), fill=(8, 13, 16, 242), r=16, w=2)
    cw = f.getlength("M")
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for c0, c1, col, kk in spans:
        if kk > 0:
            d.rounded_rectangle((x + c0 * cw - 6, y - size * 0.62, x + c1 * cw + 6, y + size * 0.62), 10,
                                fill=tuple(col) + (int(70 * kk),), outline=tuple(col) + (int(255 * kk),), width=3)
    paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (x, y), text, f, WHITE, k, anchor="lm")
    T.note(b, "line:" + text, k)
    return x, y, cw


# ================================================================ 00 hook
def scene_hook(img, lt, dur):
    v = vert()
    items = [("void setup()", MUTED, 0.2), ("void loop()", MUTED, 0.6), ("int isEven(int a)", AMBER, dur * 0.4)]
    for i, (code, col, t) in enumerate(items):
        k = k_at(lt, t)
        if not v:
            w = 560
            b = (110 + i * 580, 380, 110 + i * 580 + w, 540)
        else:
            b = (140, 330 + i * 230, 940, 330 + i * 230 + 160)
        panel(img, b, k, col)
        draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), code, mono(44 if not v else 50), WHITE, k, anchor="mm")
        T.note(b, code, k)
    kg = k_at(lt, 0.9)
    if not v:
        chip(img, "អាឌុយណូផ្តល់ឲ្យ", "Given by Arduino", (690, 640), lt, 0.9, size=32)
        chip(img, "សរសេរខ្លួនឯង", "Your own", (1550, 640), lt, dur * 0.4 + 0.3, size=32)
    _ = kg
    xy = (S.W / 2, 840) if not v else (S.W / 2, 1150)
    chip(img, "អនុគមន៍", "Functions", xy, lt, dur * 0.6, size=48)


# ================================================================ 01 counter
def scene_counter(img, lt, dur):
    ed = ed_geo(11, status=False)
    editor(img, ed, COUNTER, lt, 0.0, hl=[(0, 0, 10, CYAN, k_at(lt, 0.5)), (9, 2, 6, AMBER, k_at(lt, dur * 0.35))],
           title="functions.ino")
    k = k_at(lt, dur * 0.5)
    if k > 0:
        n = int(max(0.0, lt - dur * 0.5) * 4)
        xy = (1420, 480) if not vert() else (S.W / 2, 1250)
        draw_text(img, xy, f"i = {n}", mono(96 if not vert() else 84), AMBER, k, anchor="mm")
        T.note((xy[0] - 260, xy[1] - 60, xy[0] + 260, xy[1] + 60), "count", k)


# ================================================================ 02 goal: isEven as a box
def _fn_box(img, lt, dur, t, n=None):
    v = vert()
    cx, cy = (S.W / 2, 450) if not v else (S.W / 2, 700)
    bw, bh = (420, 170) if not v else (440, 170)
    k = k_at(lt, t)
    T.block(img, (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), "isEven", None, k, AMBER, glow=0.4 * k, size=56)
    T.note((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), "fnbox", k)
    return cx, cy, bw, bh, k


def scene_goal(img, lt, dur):
    v = vert()
    cx, cy, bw, bh, k = _fn_box(img, lt, dur, 0.2)
    n = int(max(0.0, lt - 1.0) / 1.2) % 10
    r = is_even(n)
    if not v:
        p_in, p_out = (cx - bw / 2 - 330, cy), (cx + bw / 2 + 330, cy)
        T.arrow(img, (p_in[0] + 90, cy), (cx - bw / 2 - 10, cy), k, CYAN, 4, 16)
        T.arrow(img, (cx + bw / 2 + 10, cy), (p_out[0] - 90, cy), k, GREEN if r else RED, 4, 16)
    else:
        p_in, p_out = (cx, cy - bh / 2 - 220), (cx, cy + bh / 2 + 220)
        T.arrow(img, (cx, p_in[1] + 80), (cx, cy - bh / 2 - 10), k, CYAN, 4, 16)
        T.arrow(img, (cx, cy + bh / 2 + 10), (cx, p_out[1] - 80), k, GREEN if r else RED, 4, 16)
    ki = k_at(lt, 1.0)
    draw_text(img, p_in, f"i = {n}", mono(64), CYAN, ki, anchor="mm")
    T.note((p_in[0] - 150, p_in[1] - 45, p_in[0] + 150, p_in[1] + 45), "in", ki)
    draw_text(img, p_out, str(r), mono(84), GREEN if r else RED, ki, anchor="mm")
    T.note((p_out[0] - 60, p_out[1] - 55, p_out[0] + 60, p_out[1] + 55), "out", ki)
    if not v:
        chip(img, "លេខគូ → 1", "even → 1", (S.W / 2 - 300, 790), lt, dur * 0.45, size=34)
        chip(img, "លេខសេស → 0", "odd → 0", (S.W / 2 + 300, 790), lt, dur * 0.6, size=34)
    else:
        chip(img, "លេខគូ → 1", "even → 1", (S.W / 2, 1230), lt, dur * 0.45, size=34)
        chip(img, "លេខសេស → 0", "odd → 0", (S.W / 2, 1370), lt, dur * 0.6, size=34)


# ================================================================ 03 call first
def scene_call_first(img, lt, dur):
    ed = ed_geo(8, status=False)
    editor(img, ed, CALL, lt, 0.0, hl=[(5, 2, 15, AMBER, k_at(lt, dur * 0.4)), (1, 0, 6, CYAN, k_at(lt, dur * 0.6))],
           title="functions.ino")
    chip(img, "ហៅមុន សរសេរក្រោយ", "Call it first, write it later", slot(0, 2), lt, 0.3, size=32)
    chip(img, "e = isEven(i);", None, slot(1, 2), lt, dur * 0.4, size=34)


# ================================================================ 04 return value: relay baton
def scene_return_relay(img, lt, dur):
    v = vert()
    ed = ed_geo(8, status=False)
    editor(img, ed, CALL, lt, -1.0, hl=[(5, 2, 15, AMBER, 1.0)], title="functions.ino")
    if not v:
        a, b = (1150, 470), (1700, 470)
    else:
        a, b = (230, 1000), (850, 1000)
    k = k_at(lt, 0.3)
    for (x, y), name, col in ((a, "isEven", AMBER), (b, "e", CYAN)):
        bx = (x - 130, y - 60, x + 130, y + 60)
        T.block(img, bx, name, None, k, col, size=40)
        T.note(bx, "relay:" + name, k)
    T.arrow(img, (a[0] + 140, a[1]), (b[0] - 140, b[1]), k, MUTED, 3, 14)
    p = ease_io(seg(lt, dur * 0.25, dur * 0.6))
    kb = k_at(lt, dur * 0.2)
    if kb > 0:
        x = a[0] + (b[0] - a[0]) * p
        y = a[1] - 110
        bb = (x - 46, y - 34, x + 46, y + 34)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(bb, 16, fill=AMBER + (255,))
        T.bloom(img, lay, 10, 0.5 * kb)
        paste_alpha(img, lay, (0, 0), kb)
        draw_text(img, (x, y), "1", mono(46), (20, 20, 20), kb, anchor="mm")
        T.note(bb, "baton", kb)
    xy = ((a[0] + b[0]) / 2, 680) if not v else (S.W / 2, 1200)
    chip(img, "តម្លៃត្រឡប់", "Return value", xy, lt, dur * 0.35, size=36)


# ================================================================ 05 argument / parameter
def scene_param_arg(img, lt, dur):
    v = vert()
    size = 60 if not v else 50
    call, hdr = "e = isEven(i);", "int isEven(int a)"
    y1, y2 = (300, 640) if not v else (420, 900)
    ka, kp = k_at(lt, dur * 0.35), k_at(lt, dur * 0.65)
    x1, _, cw1 = code_line(img, (S.W / 2, y1), call, size, k_at(lt, 0.2), [(11, 12, CYAN, ka)])
    x2, _, cw2 = code_line(img, (S.W / 2, y2), hdr, size, k_at(lt, dur * 0.5), [(11, 16, GREEN, kp)])
    if not v:   # 9:16: chips sit under the lines, an arrow would cut through them
        T.arrow(img, (x1 + 11.5 * cw1, y1 + size * 0.75), (x2 + 13.5 * cw2, y2 - size * 0.75), kp, MUTED, 3, 14)
        chip(img, "អាគុយម៉ង់ · ទិន្នន័យបញ្ជូនចូល", "Argument · data passed in", (S.W / 2 - 330, y1 + 150), lt, dur * 0.35, size=32)
        chip(img, "ប៉ារ៉ាម៉ែត្រ · អថេរទទួល", "Parameter · receives it", (S.W / 2 + 330, y2 + 150), lt, dur * 0.65, size=32)
    else:
        chip(img, "អាគុយម៉ង់", "Argument", (S.W / 2, y1 + 140), lt, dur * 0.35, size=34)
        chip(img, "ប៉ារ៉ាម៉ែត្រ", "Parameter", (S.W / 2, y2 + 140), lt, dur * 0.65, size=34)


# ================================================================ 06 print the result
def scene_print_code(img, lt, dur):
    ed = ed_geo(13, status=False)
    t1, t2, t3 = 0.3, dur * 0.3, dur * 0.7
    editor(img, ed, LOOP, lt, 0.0, hl=[(3, 2, 18, CYAN, k_at(lt, t1)), (4, 2, 21, CYAN, k_at(lt, t1)),
                                     (5, 2, 15, AMBER, k_at(lt, t2)), (11, 2, 13, GREEN, k_at(lt, t3))],
           title="functions.ino")
    chip(img, "លេខ និង :", "Number and :", slot(0, 3), lt, t1, size=32)
    chip(img, "1 → even · 0 → odd", None, slot(1, 3), lt, t2, size=32)
    chip(img, "រង់ចាំកន្លះវិនាទី", "Wait half a second", slot(2, 3), lt, t3, size=32)


# ================================================================ 07-08 define
def scene_define(img, lt, dur):
    ed = ed_geo(10, status=False)
    editor(img, ed, DEFINE, lt, 0.0, hl=[(6, 0, 17, CYAN, k_at(lt, 0.4)), (6, 0, 3, AMBER, k_at(lt, dur * 0.35))],
           title="functions.ino")
    chip(img, "ក្រោយលូប", "After loop()", slot(0, 3), lt, 0.4, size=32)
    chip(img, "ប្រភេទតម្លៃត្រឡប់", "Return type", slot(1, 3), lt, dur * 0.35, size=32)
    chip(img, "តម្លៃតែមួយប៉ុណ្ណោះ", "Only one value", slot(2, 3), lt, dur * 0.65, size=32)


def scene_param_decl(img, lt, dur):
    ed = ed_geo(10, status=False)
    editor(img, ed, DEFINE, lt, -1.0, hl=[(6, 11, 16, GREEN, k_at(lt, 0.3)), (2, 13, 14, CYAN, k_at(lt, dur * 0.3))],
           title="functions.ino")
    chip(img, "int a · ប៉ារ៉ាម៉ែត្រ", "int a · parameter", slot(0, 3), lt, 0.3, size=32)
    chip(img, "ប្រភេទដូចអាគុយម៉ង់", "Same type as the argument", slot(1, 3), lt, dur * 0.3, size=32)
    chip(img, "កុំប្រើឈ្មោះ i ឬ e", "Don't reuse i or e", slot(2, 3), lt, dur * 0.6, size=32)


# ================================================================ 09 many parameters
def scene_many_params(img, lt, dur):
    v = vert()
    size = 54 if not v else 40
    y1, y2 = (300, 600) if not v else (460, 800)
    ks = [k_at(lt, dur * (0.2 + 0.15 * i)) for i in range(3)]
    spans1, spans2 = [], []
    for (p, a_, col), kk in zip(MANY_PAIRS, ks):
        c0 = MANY_HDR.find(p)
        spans1.append((c0, c0 + len(p), col, kk))
        c0 = MANY_CALL.find(a_)
        spans2.append((c0, c0 + len(a_), col, kk))
    code_line(img, (S.W / 2, y1), MANY_HDR, size, k_at(lt, 0.2), spans1)
    code_line(img, (S.W / 2, y2), MANY_CALL, size, k_at(lt, dur * 0.55), spans2)
    xy = (S.W / 2, 850) if not v else (S.W / 2, 1100)
    chip(img, "ប៉ារ៉ាម៉ែត្របី → អាគុយម៉ង់បី", "3 parameters → 3 arguments", xy, lt, dur * 0.6, size=36)
    T.title_chip(img, "ប៉ារ៉ាម៉ែត្រច្រើន", "Many parameters", lt)


# ================================================================ 10-11 body
def scene_body_mod(img, lt, dur):
    v = vert()
    ed = ed_geo(8, status=False)
    editor(img, ed, BODY, lt, 0.0, hl=[(2, 6, 16, AMBER, k_at(lt, dur * 0.3)), (3, 4, 13, GREEN, k_at(lt, dur * 0.6))],
           title="functions.ino")
    for r, (n, rem) in enumerate(MOD_ROWS):
        if not v:
            b = (1060, 330 + r * 170, 1820, 450 + r * 170)
        else:
            b = (90, 900 + r * 160, 990, 1020 + r * 160)
        word = "even" if rem == 0 else "odd"
        eq_row(img, b, f"{n} % 2 = {rem}", word, lt, dur * 0.35 + r * 0.5, size=40, col=GREEN if rem == 0 else RED)
    xy = (1440, 780) if not v else (S.W / 2, 1290)
    chip(img, "ចែកដាច់នឹងពីរ → return 1", "Divisible by 2 → return 1", xy, lt, dur * 0.6, size=30)


def scene_return_else(img, lt, dur):
    ed = ed_geo(8, status=False)
    editor(img, ed, BODY_FULL, lt, -1.0, hl=[(4, 2, 8, AMBER, k_at(lt, 0.4)), (5, 4, 13, RED, k_at(lt, dur * 0.4))],
           title="functions.ino")
    chip(img, "តែងតែបញ្ជូនតម្លៃ", "Always return a value", slot(0, 2), lt, 0.3, size=32)
    chip(img, "លេខសេស → return 0", "Odd → return 0", slot(1, 2), lt, dur * 0.4, size=32)


# ================================================================ 12 run (sim)
def scene_run(img, lt, dur):
    ed = left_ed(13, 25)
    editor(img, ed, LOOP, lt, 0.0, hl=[(2, 2, 15, AMBER, k_at(lt, 0.4))], title="functions.ino")
    monitor(img, lt, "fn", start=0.5, zoom=1.8)
    T.title_chip(img, "ដំណើរការ", "Run", lt)


# ================================================================ 13 void function (sim)
def scene_void_fn(img, lt, dur):
    ed = left_ed(10, 28)
    editor(img, ed, SAYHI, lt, 0.0, hl=[(6, 0, 4, AMBER, k_at(lt, 0.4)), (3, 2, 10, CYAN, k_at(lt, dur * 0.45))],
           title="functions.ino")
    monitor(img, lt, "hi", start=dur * 0.3, t_max=HI_HOLD, zoom=dur * 0.3 + 1.2)
    if not vert():
        chip(img, "គ្មានតម្លៃត្រឡប់ · គ្មាន return", "No return value · no return", (600, 760), lt, dur * 0.3 + 2.4, size=30)
    T.title_chip(img, "អនុគមន៍ void", "void function", lt)


# ================================================================ 14 template
def scene_template(img, lt, dur):
    v = vert()
    ed = Ed(100, 220, 900, 5, 40, status=False) if not v else Ed(60, 300, 960, 5, 36, status=False)
    step = dur * 0.75 / len(TEMPLATE_PARTS)
    hl = [(r, c0, c1, col, k_at(lt, 0.4 + i * step)) for i, (r, c0, c1, _kh, _en, col) in enumerate(TEMPLATE_PARTS)]
    editor(img, ed, TEMPLATE, lt, 0.0, hl=hl, title="template")
    for i, (_r, _c0, _c1, kh, en, _col) in enumerate(TEMPLATE_PARTS):
        xy = (1440, 220 + i * 140) if not v else (S.W / 2, 760 + i * 140)
        chip(img, kh, en, xy, lt, 0.4 + i * step, size=30)
    T.title_chip(img, "គំរូអនុគមន៍", "Function template", lt)


# ================================================================ 15 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        for i, w in enumerate(("int isEven(int a)", "void sayHi()")):
            k = k_at(lt, 0.1 + i * 0.3) * a
            b = (210 + i * 780, 400, 210 + i * 780 + 720, 560) if not v else (140, 560 + i * 260, 940, 560 + i * 260 + 180)
            panel(img, b, k, CYAN)
            draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), w, mono(48), WHITE, k, anchor="mm")
            T.note(b, "o" + w, k)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "counter": scene_counter, "goal": scene_goal, "call_first": scene_call_first,
          "return_relay": scene_return_relay, "param_arg": scene_param_arg, "print_code": scene_print_code,
          "define": scene_define, "param_decl": scene_param_decl, "many_params": scene_many_params,
          "body_mod": scene_body_mod, "return_else": scene_return_else, "run": scene_run, "void_fn": scene_void_fn,
          "template": scene_template, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s)
