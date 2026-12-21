"""Programming lesson 3: literals, variables and data types (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

Reuses the lesson-2 editor panel (prog_syntax/ps_scenes.py). Real Tinkercad clips: assets/sim/once.mp4
(LED = 12 at the end of loop -> one blink) and assets/sim/serial.mp4 (Serial Monitor printing 42g).
"""
import functools, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_syntax"), str(D.parent / "microcontroller"), str(D.parent / "lab"),
                str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
import tc_screen as TS  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import mc_scenes as M  # noqa: E402
import ps_scenes as P  # noqa: E402
from ps_scenes import Ed, editor, chip, point, mark, k_at, slot, mono, ed_geo  # noqa: E402

A = D / "assets"
UNO = A / "uno.png"
CLIPS = {"once": (A / "sim" / "once.mp4", 8.0), "serial": (A / "sim" / "serial.mp4", 15.0)}
CLIP_FPS = 15

# Arduino Uno (AVR) sizes: (bytes, min, max, example)
TYPES = {"int": (2, -32768, 32767, "42"), "float": (4, -3.4e38, 3.4e38, "3.14"), "char": (1, 0, 255, "'A'")}
ASCII = [("A", 65), ("B", 66), ("a", 97), ("0", 48), ("!", 33), (" ", 32)]
SCI = "1.602e-19"
KEYWORDS = {"char", "int", "float", "void", "bool", "if", "for", "while", "return"}
NAMES = [("my_LED", True), ("LED2", True), ("my LED", False), ("char", False)]
LITERALS = [("42", "ចំនួនគត់", "Integer"), ("3.14", "ចំនួនទសភាគ", "Decimal"), ("'A'", "តួអក្សរមួយ", "Character"),
            ('"Hello"', "ខ្សែអក្សរ", "String"), ("true  false", "ពិត ឬ មិនពិត", "Boolean")]
VAR_BLINK = ["int LED = 13;", "", "void setup()", "{", "  pinMode(LED, OUTPUT);", "}", "", "void loop()", "{",
             "  digitalWrite(LED, HIGH);", "  delay(1000);", "  digitalWrite(LED, LOW);", "  delay(1000);",
             "  LED = 12;", "}"]
SERIAL = ["int a = 42;", "char b = 'g';", "", "void setup()", "{", "  Serial.begin(9600);", "}", "", "void loop()",
          "{", "  Serial.print(a);", "  Serial.println(b);", "  delay(1000);", "}"]

GROUP_OF = {"int": "tc", "float": "tc", "char": "tc"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


def valid_name(n):
    return bool(re.fullmatch(r"[A-Za-z_]\w*", n)) and n not in KEYWORDS


# ---------------------------------------------------------------- clips (measured)
def once_led(t):
    """L LED in once.mp4: one blink 2.43 .. 3.53 s, dark otherwise."""
    return 2.43 <= t < 3.53


def serial_lines(t):
    """42g lines visible in serial.mp4 at clip time t (first at ~0.9 s, then one per second, 7 fill the panel)."""
    return 0 if t < 0.9 else min(7, int(t - 0.9) + 1)


@functools.lru_cache(maxsize=4)
def _clip_dir(name):
    path, ln = CLIPS[name]
    out = D / "out" / "cache" / name
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(ln * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=64)
def clip_frame(name, t):
    n = min(int(CLIPS[name][1] * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1
    return Image.open(_clip_dir(name) / f"{n:04d}.jpg").convert("RGB")


# ---------------------------------------------------------------- small drawing helpers
def sci_text(img, xy, mant, exp, size, col, a, anchor="mm"):
    """'1.602 × 10' with a raised exponent (no superscript glyphs needed)."""
    f, fe = mono(size), mono(int(size * 0.55))
    base = f"{mant} × 10"
    w = f.getlength(base) + fe.getlength(exp) + 4
    x = xy[0] - w / 2 if anchor == "mm" else xy[0]
    draw_text(img, (x, xy[1]), base, f, col, a, anchor="lm")
    draw_text(img, (x + f.getlength(base) + 4, xy[1] - size * 0.42), exp, fe, col, a, anchor="lm")
    T.note((x, xy[1] - size * 0.8, x + w, xy[1] + size * 0.6), "sci:" + mant, a)


def panel(img, box, a, col=CYAN, fill=(12, 24, 28, 235), r=16, w=3):
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=tuple(col) + (255,), width=w)
    paste_alpha(img, lay, (0, 0), a)


def cells(img, x0, y0, n, cw, ch, k, col=CYAN, bits=None, per_row=None):
    """A row (or rows) of memory cells, filling left to right with k; optional bit text."""
    per_row = per_row or n
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    shown = k * n
    for i in range(n):
        r, c = divmod(i, per_row)
        x, y = x0 + c * (cw + 4) + (r and 0), y0 + r * (ch + 8)
        on = i < shown
        d.rounded_rectangle((x, y, x + cw, y + ch), 5, fill=tuple(col) + ((150 if on else 25),),
                            outline=tuple(col) + (200,), width=2)
    paste_alpha(img, lay, (0, 0), 1.0)
    if bits:
        f = mono(int(ch * 0.6))
        for i, b in enumerate(bits[: int(shown)]):
            r, c = divmod(i, per_row)
            draw_text(img, (x0 + c * (cw + 4) + cw / 2, y0 + r * (ch + 8) + ch / 2), b, f, WHITE, 1.0, anchor="mm")
    rows = (n + per_row - 1) // per_row
    T.note((x0, y0, x0 + per_row * (cw + 4), y0 + rows * (ch + 8)), "cells", 1.0 if k > 0 else 0.0)


def cup(img, cx, cy, s, name, typ, val, k, col=CYAN, val_k=1.0, val_dy=0.0, val_col=WHITE):
    """A labelled glass cup (a variable): tag 'name : type' above, value inside."""
    if k <= 0:
        return
    wt, wb, h = 230 * s, 170 * s, 250 * s
    pts = [(cx - wt / 2, cy - h / 2), (cx + wt / 2, cy - h / 2), (cx + wb / 2, cy + h / 2), (cx - wb / 2, cy + h / 2)]
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.polygon(pts, fill=tuple(col) + (40,))
    d.line(pts[1:] + pts[:1], fill=tuple(col) + (255,), width=5)
    d.ellipse((cx - wt / 2, cy - h / 2 - 14 * s, cx + wt / 2, cy - h / 2 + 14 * s), outline=tuple(col) + (255,), width=4)
    paste_alpha(img, lay, (0, 0), k)
    tag = f"{name} : {typ}"
    f = mono(int(36 * s))
    tw = f.getlength(tag)
    tb = (cx - tw / 2 - 16, cy - h / 2 - 92 * s, cx + tw / 2 + 16, cy - h / 2 - 34 * s)
    panel(img, tb, k, AMBER, r=12)
    draw_text(img, (cx, (tb[1] + tb[3]) / 2), tag, f, WHITE, k, anchor="mm")
    T.note(tb, "cup:" + name, k)
    if val and val_k > 0:
        draw_text(img, (cx, cy + 20 * s + val_dy), val, mono(int(72 * s)), val_col, k * val_k, anchor="mm")


def tip(ed, row, line):
    """Arrow target just after the end of a code line, so the arrow never strikes through code."""
    x, y = ed.xy(row, len(line))
    return x + 14, y + ed.lh / 2 - 6


# ================================================================ 00 hook
def scene_hook(img, lt, dur):
    v = vert()
    if not v:
        T.part(img, UNO, 620, 540, 400, lt, 0.0, max_scale=1.0)
        xs = [(1420, 330), (1420, 540), (1420, 750)]
    else:
        T.part(img, UNO, S.W / 2, 560, 360, lt, 0.0, max_scale=1.0)
        xs = [(S.W / 2, 1000), (S.W / 2, 1130), (S.W / 2, 1260)]
    for i, (kh, en) in enumerate([("លេខព្រិន", "Pin number = 13"), ("ចំនួនដង", "Count = 7"),
                                  ("តម្លៃពីសេនស័រ", "Sensor value = 512")]):
        chip(img, kh, en, xs[i], lt, 0.6 + i * 0.5)


# ================================================================ 01 literal
def scene_literal(img, lt, dur):
    ed = ed_geo(12)
    t1, t2 = dur * 0.12, dur * 0.55
    k1, k2 = k_at(lt, t1), k_at(lt, t2)
    hl = [(2, 10, 12, AMBER, k1), (7, 15, 17, AMBER, k1), (9, 15, 17, AMBER, k1)]
    editor(img, ed, P.BLINK, lt, 0.0, hl=hl)
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "តម្លៃថេរ", "Literal", xy0, lt, t1)
    point(img, xy0, c, tip(ed, 2, P.BLINK[2]), k1)
    chip(img, "មិនប្រែប្រួល", "Never changes", xy1, lt, t2)


# ================================================================ 02 kinds of literal
def scene_literal_kinds(img, lt, dur):
    v = vert()
    step = max(0.35, dur * 0.75 / len(LITERALS))
    for i, (code, kh, en) in enumerate(LITERALS):
        t = 0.2 + i * step
        if not v:
            ed = Ed(260, 190 + i * 150, 760, 1, 34, status=False)
            xy = (1400, 190 + i * 150 + 62)
        else:
            ed = Ed(60, 300 + i * 220, 520, 1, 34, status=False)
            xy = (810, 300 + i * 220 + 62)
        editor(img, ed, [code], lt, t, title="")
        chip(img, kh, en, xy, lt, t + 0.2, size=34)


# ================================================================ 03 scientific notation
def scene_sci(img, lt, dur):
    v = vert()
    cx = S.W / 2
    y0 = 420 if not v else 620
    k = k_at(lt, 0.2)
    if k > 0:
        f = mono(110 if not v else 90)
        w = f.getlength(SCI)
        x = cx - w / 2
        ke = k_at(lt, dur * 0.3)
        if ke > 0:
            xe = x + f.getlength("1.602")
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).rounded_rectangle((xe - 8, y0 - 70, x + w + 8, y0 + 70), 14,
                                                  fill=AMBER + (int(60 * ke),), outline=AMBER + (int(255 * ke),), width=4)
            paste_alpha(img, lay, (0, 0), 1.0)
        draw_text(img, (x, y0), SCI, f, WHITE, k, anchor="lm")
        T.note((x, y0 - 70, x + w, y0 + 70), "sci", k)
    k2 = k_at(lt, dur * 0.5)
    if k2 > 0:
        sci_text(img, (cx, y0 + (210 if not v else 200)), "= 1.602", "-19", 90 if not v else 72, GREEN, k2)
    chip(img, "ស្វ័យគុណនៃ ១០", "Power of 10", (cx, y0 + (390 if not v else 380)), lt, dur * 0.35)
    T.title_chip(img, "ទម្រង់វិទ្យាសាស្ត្រ", "Scientific notation", lt)


# ================================================================ 04 data types, void
TYPE_ROW = [("void", "គ្មានតម្លៃ"), ("int", "ចំនួនគត់"), ("float", "ចំនួនទសភាគ"), ("char", "តួអក្សរ"), ("bool", "ពិត · មិនពិត")]


def scene_types(img, lt, dur):
    v = vert()
    tv = dur * 0.5
    kv = k_at(lt, tv)
    for i, (en, kh) in enumerate(TYPE_ROW):
        k = k_at(lt, 0.2 + i * 0.25)
        if not v:
            b = (150 + i * 330, 230, 150 + i * 330 + 300, 420)
        else:
            b = (240, 290 + i * 130, 840, 290 + i * 130 + 110)
        on = i == 0 and kv > 0
        panel(img, b, k, AMBER if on else CYAN)
        if on:
            g = T.light_layer(img)
            ImageDraw.Draw(g).rounded_rectangle(b, 16, outline=AMBER + (255,), width=8)
            T.bloom(img, g, 14, kv)
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if not v:
            draw_text(img, (cx, cy - 30), en, mono(52), WHITE, k, anchor="mm")
            draw_text(img, (cx, cy + 50), kh, font(34), MUTED, k, anchor="mm")
        else:
            draw_text(img, (b[0] + 40, cy), en, mono(48), WHITE, k, anchor="lm")
            draw_text(img, (b[2] - 40, cy), kh, font(34), MUTED, k, anchor="rm")
        T.note(b, "type:" + en, k)
    ed = Ed(560, 540, 800, 1, 36, status=False) if not v else Ed(60, 980, 960, 1, 36, status=False)
    editor(img, ed, ["void setup() { ... }"], lt, tv - 0.3, hl=[(0, 0, 4, AMBER, kv)], title="")
    chip(img, "void = គ្មានតម្លៃ", "No value", (S.W / 2, 800) if not v else (S.W / 2, 1230), lt, tv + 0.3)
    T.title_chip(img, "ប្រភេទទិន្នន័យ", "Data type", lt)


# ================================================================ 05-07 int, float, char
def type_geo():
    if not vert():
        return dict(name=(S.W / 2, 250), cells=400, chip=560, rng=700, extra=830)
    return dict(name=(S.W / 2, 330), cells=470, chip=700, rng=840, extra=1000)


def _type_card(img, lt, dur, key, kh):
    v = vert()
    g = type_geo()
    n, lo, hi, ex = TYPES[key]
    k = k_at(lt, 0.0)
    draw_text(img, g["name"], key, mono(110 if not v else 96), CYAN, k, anchor="mm")
    nb = font(30).getlength(kh)
    T.note((g["name"][0] - 160, g["name"][1] - 60, g["name"][0] + 160, g["name"][1] + 60), "tname", k)
    nc = 8 * n
    per = nc if not v or nc <= 16 else 16
    cw = min(44 if n > 1 else 76, (S.W - 260) / per - 4)
    x0 = S.W / 2 - per * (cw + 4) / 2
    kc = ease_io(seg(lt, 0.4, 0.4 + 0.9))
    bits = None
    if key == "char":
        bits = format(65, "08b")
    cells(img, x0, g["cells"] - (12 if n == 1 else 0), nc, cw, 52 if n > 1 else 76, kc, CYAN, bits=bits, per_row=per)
    rows = (nc + per - 1) // per
    chip(img, f"{n} បៃ · {nc} ប៊ីត", f"{n} byte{'s' if n > 1 else ''} · {nc} bits", (S.W / 2, g["chip"] + (rows - 1) * 60),
         lt, 0.9, size=34)
    kr = k_at(lt, dur * 0.35)
    y = g["rng"] + (rows - 1) * 60
    if key == "int":
        draw_text(img, (S.W / 2, y), "-32,768  …  32,767", mono(56 if not v else 46), GREEN, kr, anchor="mm")
        T.note((S.W / 2 - 330, y - 40, S.W / 2 + 330, y + 40), "rng", kr)
    elif key == "float":
        sci_text(img, (S.W / 2, y), "± 3.4", "38", 60 if not v else 50, GREEN, kr)
        draw_text(img, (S.W / 2, y + 110), "3.14   0.5   -2.75", mono(44 if not v else 38), MUTED, k_at(lt, dur * 0.55),
                  anchor="mm")
        T.note((S.W / 2 - 300, y + 80, S.W / 2 + 300, y + 140), "ex", k_at(lt, dur * 0.55))
    else:
        if not v:
            y -= 50
        draw_text(img, (S.W / 2, y), "'A' = 65 = 01000001", mono(52 if not v else 42), GREEN, kr, anchor="mm")
        T.note((S.W / 2 - 330, y - 40, S.W / 2 + 330, y + 40), "rng", kr)
        ka = k_at(lt, dur * 0.55)
        if ka > 0:
            ya = y + (90 if not v else 150)
            per_r = len(ASCII) if not v else 3
            bw, gap = 150, 24
            xa = S.W / 2 - (per_r * bw + (per_r - 1) * gap) / 2
            for i, (c, num) in enumerate(ASCII):
                r, cc = divmod(i, per_r)
                b = (xa + cc * (bw + gap), ya + r * 120, xa + cc * (bw + gap) + bw, ya + r * 120 + 100)
                panel(img, b, ka, MUTED, r=12, w=2)
                draw_text(img, ((b[0] + b[2]) / 2, b[1] + 32), repr(c) if c != " " else "' '", mono(32), WHITE, ka,
                          anchor="mm")
                draw_text(img, ((b[0] + b[2]) / 2, b[1] + 72), str(num), mono(30), AMBER, ka, anchor="mm")
                T.note(b, "ascii" + str(i), ka)
            chip(img, "តារាងអាស្គី · ២៥៦ តួ", "ASCII · 256 characters",
                 (S.W / 2, ya + (290 if v else 155)), lt, dur * 0.6, size=32)
    T.title_chip(img, kh, key, lt)


def scene_int(img, lt, dur):
    _type_card(img, lt, dur, "int", "ចំនួនគត់")


def scene_float(img, lt, dur):
    _type_card(img, lt, dur, "float", "ចំនួនទសភាគ")


def scene_char(img, lt, dur):
    _type_card(img, lt, dur, "char", "តួអក្សរ")


# ================================================================ 08 bool
def scene_bool(img, lt, dur):
    v = vert()
    on = int(lt / 0.9) % 2 == 0
    cy = 420 if not v else 620
    for i, (txt, col) in enumerate((("true", GREEN), ("false", MUTED))):
        cx = S.W / 2 + (-260 if i == 0 else 260) * (1 if not v else 0.85)
        k = k_at(lt, 0.2 + i * 0.3)
        lit = (i == 0) == on
        b = (cx - 200, cy - 90, cx + 200, cy + 90)
        panel(img, b, k, col if lit else (70, 90, 96), fill=(12, 24, 28, 235), r=90, w=4)
        if lit:
            g = T.light_layer(img)
            ImageDraw.Draw(g).rounded_rectangle(b, 90, outline=tuple(col) + (255,), width=10)
            T.bloom(img, g, 16, k)
        draw_text(img, (cx, cy), txt, mono(72 if not v else 60), WHITE if lit else MUTED, k, anchor="mm")
        T.note(b, txt, k)
    chip(img, "អាឌុយណូស្គាល់", "Works in Arduino", (S.W / 2, cy + 240), lt, dur * 0.35)
    chip(img, "មិនមែនប្រភេទដើមនៃ C", "Not an original C type", (S.W / 2, cy + 370), lt, dur * 0.55)
    T.title_chip(img, "ប៊ូលីន", "bool", lt)


# ================================================================ 09 variable = named storage, a labelled cup
def scene_variable(img, lt, dur):
    v = vert()
    if not v:
        gx, gy, cw, chh, cols, rows = 150, 240, 120, 80, 5, 6
        cup_xy = (1350, 600)
    else:
        gx, gy, cw, chh, cols, rows = 140, 300, 150, 80, 5, 5
        cup_xy = (S.W / 2, 1140)
    sel = (2, 1)
    kg = k_at(lt, 0.1)
    ks = k_at(lt, dur * 0.25)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * (cw + 8), gy + r * (chh + 8)
            is_sel = (r, c) == sel
            col = AMBER if is_sel and ks > 0 else (60, 90, 96)
            d.rounded_rectangle((x, y, x + cw, y + chh), 8, fill=(12, 24, 28, 235),
                                outline=tuple(col) + (255,), width=4 if is_sel and ks > 0 else 2)
    paste_alpha(img, lay, (0, 0), kg)
    T.note((gx, gy, gx + cols * (cw + 8), gy + rows * (chh + 8)), "mem", kg)
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * (cw + 8), gy + r * (chh + 8)
            if (r, c) == sel and ks > 0:
                draw_text(img, (x + cw / 2, y + chh / 2), "13", mono(36), WHITE, ks, anchor="mm")
            else:
                draw_text(img, (x + cw / 2, y + chh / 2), "...", mono(24), (70, 90, 96), kg, anchor="mm")
    x, y = gx + sel[1] * (cw + 8), gy + sel[0] * (chh + 8)
    if ks > 0:
        f = mono(28)
        tb = (x + cw / 2 - 50, y - 40, x + cw / 2 + 50, y - 4)
        panel(img, tb, ks, AMBER, r=8, w=2)
        draw_text(img, (x + cw / 2, y - 22), "LED", f, WHITE, ks, anchor="mm")
    kc = k_at(lt, dur * 0.5)
    cup(img, cup_xy[0], cup_xy[1], 1.0 if not v else 0.95, "LED", "int", "13", kc)
    if not v:
        T.arrow(img, (gx + cols * (cw + 8) + 14, y + chh / 2), (cup_xy[0] - 150, cup_xy[1]), kc, MUTED, 3, 14)
    T.title_chip(img, "អថេរ", "Variable", lt)


# ================================================================ 10 cups a:int, b:char
def scene_cups(img, lt, dur):
    v = vert()
    (ax, ay), (bx, by) = ((680, 560), (1240, 560)) if not v else ((290, 780), (790, 780))
    s = 1.0 if not v else 0.9
    k = k_at(lt, 0.1)
    t_in, t_bad, t_swap = 0.6, dur * 0.3, dur * 0.6
    kin = ease_out(seg(lt, t_in, t_in + 0.6))
    # a: 3 -> 42 ; the 3 flies out
    if lt < t_swap:
        cup(img, ax, ay, s, "a", "int", "3", k, val_k=kin, val_dy=-200 * (1 - kin))
    else:
        ks = ease_io(seg(lt, t_swap, t_swap + 0.8))
        cup(img, ax, ay, s, "a", "int", "42", k, val_k=ks, val_dy=-200 * (1 - ks), val_col=GREEN)
        draw_text(img, (ax + 140 * ks, ay + 20 - 260 * ks), "3", mono(int(72 * s)), MUTED, 1 - ks, anchor="mm")
    cup(img, bx, by, s, "b", "char", "'y'", k, val_k=kin, val_dy=-200 * (1 - kin))
    # a wrong value bounces off b
    kb = seg(lt, t_bad, t_bad + 1.2)
    if 0 < kb < 1:
        yy = by - 330 * s + 120 * s * (1 - abs(1 - 2 * kb) ** 2)
        draw_text(img, (bx + 110 * s, yy), "3", mono(int(64 * s)), RED, 1 - kb ** 4, anchor="mm")
    mark(img, (bx + 170 * s, by - 160 * s), False, k_at(lt, t_bad + 0.5) * (1 - k_at(lt, t_swap - 0.3)), 50)
    mark(img, (ax + 170 * s, ay - 160 * s), True, k_at(lt, t_swap + 0.9), 50)
    chip(img, "មួយតម្លៃម្តង", "One value at a time", (S.W / 2, 900) if not v else (S.W / 2, 1180), lt, t_swap + 0.6)


# ================================================================ 11 declare
def scene_declare(img, lt, dur):
    t1 = dur * 0.45
    k13 = k_at(lt, 0.3)
    if lt < t1:
        ed = ed_geo(14)
        lines = P.BLINK + ["", ""]
        hl = [(2, 10, 12, RED, k13), (7, 15, 17, RED, k13), (9, 15, 17, RED, k13)]
        editor(img, ed, lines, lt, 0.0, hl=hl)
        xy = slot(0, 2)
        chip(img, "លេខ ១៣ បីដង", "13 written three times", xy, lt, 0.5)
    else:
        ed = ed_geo(14)
        lines = ["int LED;", ""] + P.BLINK
        kd = k_at(lt, t1)
        editor(img, ed, lines, lt, -1.0, hl=[(0, 0, 8, CYAN, kd)])
        xy0, xy1 = slot(0, 2), slot(1, 2)
        c = chip(img, "ប្រកាស", "Declare", xy0, lt, t1)
        point(img, xy0, c, ed.mid(0, 0, 8), kd, CYAN)
        chip(img, "ខាងក្រៅ setup និង loop", "Outside setup & loop", xy1, lt, t1 + 0.8, size=34)


# ================================================================ 12 names
def scene_names(img, lt, dur):
    v = vert()
    ed = Ed(100, 230, 820, len(NAMES), 44, status=False) if not v else Ed(60, 300, 960, len(NAMES), 44, status=False)
    step = max(0.4, dur * 0.6 / len(NAMES))
    shown = [n if lt > 0.3 + i * step else "" for i, (n, _) in enumerate(NAMES)]
    editor(img, ed, shown, lt, 0.0, title="names")
    for i, (n, ok) in enumerate(NAMES):
        x, y = ed.xy(i, 0)
        mark(img, (ed.box[2] - 60, y + ed.lh * 0.32), ok, k_at(lt, 0.5 + i * step), 40)
    if not v:
        xy0, xy1 = (1400, 360), (1400, 560)
    else:
        xy0, xy1 = (S.W / 2, 760), (S.W / 2, 890)
    chip(img, "អក្សរ · លេខ · _", "Letters · digits · _", xy0, lt, 0.4, size=34)
    chip(img, "គ្មានដកឃ្លា · គ្មានពាក្យគន្លឹះ", "No spaces · no keywords", xy1, lt, 0.4 + 2 * step, size=34)
    T.title_chip(img, "ឈ្មោះអថេរ", "Variable names", lt)


# ================================================================ 13 initialize, use the name
def scene_init(img, lt, dur):
    ed = ed_geo(14)
    t1, t2 = dur * 0.35, dur * 0.7
    body = [ln for i, ln in enumerate(VAR_BLINK) if i != 13]
    if lt < t1:
        lines = [ln.replace("(LED", "(13") if i > 0 else ln for i, ln in enumerate(body)]
    else:
        lines = body
    ki = k_at(lt, 0.3)
    ku = k_at(lt, t1)
    hl = [(0, 8, 12, AMBER, ki)] + [(r, c, c + 3, CYAN, ku) for r, c in ((4, 10), (9, 15), (11, 15))]
    editor(img, ed, lines, lt, 0.0, hl=hl, title="Blink.ino")
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "កំណត់តម្លៃដំបូង", "Initialize", xy0, lt, 0.3)
    point(img, xy0, c, tip(ed, 0, body[0]), ki)
    chip(img, "ប្តូរតែមួយបន្ទាត់", "Change one line", xy1, lt, t2)


# ================================================================ 14 change the value while running (sim: one blink)
def change_geo():
    if not vert():
        return dict(ed=Ed(60, 180, 760, 15, 24, status=False), mon=(860, 180, 1860, 920), chip=(440, 860))
    return dict(ed=Ed(60, 290, 960, 15, 24, status=False), mon=(140, 960, 940, 1430), chip=None)


def scene_change(img, lt, dur):
    g = change_geo()
    ed = g["ed"]
    editor(img, ed, VAR_BLINK, lt, 0.0, hl=[(13, 2, 11, AMBER, k_at(lt, 0.3))], title="Blink.ino")
    fr = clip_frame("once", lt - 0.4)
    scr = screen("once")
    a = TS.establish(img, lt, scr, max(0.0, lt - 0.4), g["mon"], fr, scr.board_target(), t_zoom=1.6)
    T.monitor(img, g["mon"], fr, lt, a=a, delay=0.2)
    if g["chip"]:
        chip(img, "ញាក់តែម្តង", "Blinks once", g["chip"], lt, dur * 0.55)


# ================================================================ 15-16 Serial Monitor
def scene_serial(img, lt, dur):
    ed = ed_geo(14)
    t1, t2 = dur * 0.3, dur * 0.6
    k1, k2 = k_at(lt, t1), k_at(lt, t2)
    editor(img, ed, SERIAL, lt, 0.0, hl=[(10, 2, 14, AMBER, k1), (11, 2, 16, CYAN, k2)], title="serial.ino")
    xy0, xy1, xy2 = slot(0, 3), slot(1, 3), slot(2, 3)
    chip(img, "ផ្ទាំងសៀរៀល", "Serial Monitor", xy0, lt, 0.3)
    c = chip(img, "print · បន្ទាត់ដដែល", "Same line", xy1, lt, t1, size=34)
    point(img, xy1, c, tip(ed, 10, SERIAL[10]), k1)
    c = chip(img, "println · ចុះបន្ទាត់ថ្មី", "Then a new line", xy2, lt, t2, size=34)
    point(img, xy2, c, tip(ed, 11, SERIAL[11]), k2, CYAN)


def serial_geo():
    if not vert():
        return dict(ed=Ed(60, 180, 700, 14, 24, status=False), mon=(820, 230, 1860, 720), chip=(1340, 840))
    return dict(ed=Ed(60, 290, 960, 14, 26, status=False), mon=(40, 930, 1040, 1250), chip=(S.W / 2, 1350))


def scene_serial_out(img, lt, dur):
    g = serial_geo()
    editor(img, g["ed"], SERIAL, lt, 0.0, active=10 if int(lt) % 2 == 0 else 11, title="serial.ino")
    fr = serial_zoom(lt)
    scr = screen("serial")
    a = TS.establish(img, lt, scr, lt, g["mon"], fr, scr.monitor_target(280, 138, 4, -2), t_zoom=1.6)
    T.monitor(img, g["mon"], fr, lt, a=a, delay=0.1)
    chip(img, "42g រៀងរាល់ ១ វិនាទី", "42g every second", g["chip"], lt, 1.5)


@functools.lru_cache(maxsize=64)
def _serial_zoom(n):
    fr = clip_frame("serial", n / CLIP_FPS).crop((0, 0, 560, 276))
    return fr.resize((int(560 * 1.6), int(276 * 1.6)), Image.LANCZOS)


@functools.lru_cache(maxsize=4)
def screen(name):
    """Whole Tinkercad page recording of the same sketch (lab/tc_screen.py)."""
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")


def serial_zoom(t):
    """Left part of the Serial Monitor (where 42g prints), enlarged 1.6x so the text reads at 1080p."""
    return _serial_zoom(int(max(0.0, t) * CLIP_FPS))


# ================================================================ 17 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        items = [("តម្លៃថេរ", "Literal"), ("អថេរ", "Variable"), ("ផ្ទាំងសៀរៀល", "Serial Monitor")]
        for i, (kh, en) in enumerate(items):
            xy = (S.W / 2 + (i - 1) * 520, 520) if not v else (S.W / 2, 620 + i * 180)
            chip(img, kh, en, xy, lt, 0.2 + i * 0.4, a, size=44)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "literal": scene_literal, "literal_kinds": scene_literal_kinds, "sci": scene_sci,
          "types": scene_types, "int": scene_int, "float": scene_float, "char": scene_char, "bool": scene_bool,
          "variable": scene_variable, "cups": scene_cups, "declare": scene_declare, "names": scene_names,
          "init": scene_init, "change": scene_change, "serial": scene_serial, "serial_out": scene_serial_out,
          "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s) + \
    ["Literal", "Variable", "Serial Monitor"]
