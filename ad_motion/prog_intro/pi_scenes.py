"""Programming course intro (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur), 16:9 + 9:16.

Story: machine code -> assembly -> high-level languages -> compiler / interpreter -> C, C++, Python, JavaScript/Node, C#
-> "Hello" in each -> what this course covers. Real hardware: Arduino Uno (Tinkercad render) + micro:bit.
Language names are plain text chips (no trademark logos). Dates/people are in FACTS (tested).
"""
import functools, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import mc_scenes as M  # noqa: E402

A = D / "assets"
UNO, MB = A / "uno.png", A / "microbit.png"          # 1389x989, 474x381

FACTS = {"C": ("1972", "Bell Labs · Dennis Ritchie"), "C++": ("1983", "Bjarne Stroustrup"),
         "Python": ("1991", "Guido van Rossum"), "JavaScript": ("1995", "Brendan Eich"),
         "Node.js": ("2009", "Ryan Dahl"), "C#": ("2000", "Microsoft")}
EARLY = [("FORTRAN", "1957"), ("LISP", "1958"), ("COBOL", "1959")]
HELLO = [("C", 'printf("Hello\\n");'), ("C++", 'std::cout << "Hello";'), ("Python", 'print("Hello")'),
         ("JavaScript", 'console.log("Hello");'), ("C#", 'Console.WriteLine("Hello");'),
         ("Arduino", 'Serial.println("Hello");')]
ASM = [("6502", ["LDA #$01", "ADC #$02", "STA $0200"]), ("ARM", ["MOV R0, #1", "ADD R0, R0, #2", "STR R0, [R1]"]),
       ("x86", ["mov eax, 1", "add eax, 2", "mov [ebx], eax"])]
COURSE = [("អថេរ", "Variables"), ("ការគណនា", "Math"), ("លក្ខខណ្ឌ", "If / else"), ("រង្វិលជុំ", "Loops"),
          ("អនុគមន៍", "Functions")]

GROUP_OF = {"hook": "boards", "title": "boards", "assembly": "asm", "asm_problem": "asm", "compiler": "tr",
            "interpreter": "tr", "lang_c": "lang", "lang_cpp": "lang", "lang_python": "lang", "lang_js": "lang",
            "lang_cs": "lang"}
HARD_CUT_INTO = set()

ON_SCREEN = ["ភាសាសរសេរកម្មវិធី", "Programming language", "កូដម៉ាស៊ីន", "Machine code", "ភាសាអាសិមប្លី",
             "Assembly language", "អាសិមប្លឺរ", "Assembler", "ពិបាកអាន", "Hard to read", "ខុសគ្នាតាមកុំព្យូទ័រ",
             "Different on every CPU", "ភាសាកម្រិតខ្ពស់", "High-level language", "កុំផាយល័រ", "Compiler",
             "បកប្រែទាំងមូល មុនដំណើរការ", "Whole program, before running", "អ៊ីនធើព្រីតទ័រ", "Interpreter",
             "ម្តងមួយបន្ទាត់", "Line by line", "ប្រព័ន្ធប្រតិបត្តិការ", "Operating systems", "មីក្រូកុងត្រូល័រ",
             "Microcontrollers", "ក្លាស និងអូប៊ជិច", "Classes & objects", "អាឌុយណូ", "Arduino",
             "បញ្ញាសិប្បនិម្មិត", "AI", "ទិន្នន័យ", "Data", "MicroPython", "micro:bit", "គេហទំព័រ", "Web",
             "ម៉ាស៊ីនមេ", "Servers", "កម្មវិធីវីនដូ", "Windows apps", "ហ្គេម Unity", "Unity games",
             "សួស្តី", "Hello", "វគ្គសិក្សានេះ", "This course", "រង់ចាំបញ្ជា", "Waiting for instructions",
             "កុំព្យូទ័រ + បន្ទះ", "Computer + board", "សិក្សាថិច", "Seksaa Tech"] + \
            [k for k, _ in COURSE] + [e for _, e in COURSE]


def vert():
    return S.H > S.W


@functools.lru_cache(maxsize=8)
def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size)


# ---------------------------------------------------------------- code editor panel
def code_panel(img, box, lines, lt, delay=0.0, a=1.0, typing=True, active=None, title=None, size=30, col=WHITE):
    """Dark editor panel; lines type in one by one (typing) or appear at once; `active` line highlighted."""
    k = ease_out(seg(lt, delay, delay + 0.4))
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(8, 13, 16, 240), outline=(70, 96, 104, 255), width=2)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x0 + 20 + i * 26, y0 + 16, x0 + 34 + i * 26, y0 + 30), fill=c + (255,))
    paste_alpha(img, lay, (0, 0), k * a)
    if title:
        draw_text(img, (x1 - 20, y0 + 23), title, font(22, "Medium"), MUTED, k * a, anchor="rm")
    f = mono(size)
    lh = size * 1.45
    shown = len(lines) if not typing else clamp01((lt - delay - 0.2) / max(0.4, 0.35 * len(lines))) * len(lines)
    for i, ln in enumerate(lines):
        if i >= shown:
            break
        frac = 1.0 if not typing else clamp01(shown - i)
        txt = ln[: max(1, int(len(ln) * frac))]
        y = y0 + 56 + i * lh
        if active is not None and i == active:
            hl = T.light_layer(img)
            ImageDraw.Draw(hl).rectangle((x0 + 8, y - 4, x1 - 8, y + lh - 6), fill=AMBER + (60,))
            paste_alpha(img, hl, (0, 0), k * a)
        draw_text(img, (x0 + 26, y), txt, f, col, k * a, anchor="lt")
    T.note(box, "code:" + (title or ""), k * a)


def bits_panel(img, box, lt, delay=0.0, a=1.0, rows=6, speed=1.6):
    """Memory panel: rows of bits scrolling slowly."""
    k = ease_out(seg(lt, delay, delay + 0.4))
    if k <= 0 or a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 16, fill=(8, 18, 20, 235), outline=CYAN + (170,), width=2)
    paste_alpha(img, lay, (0, 0), k * a)
    f = mono(28)
    pat = "0100100001100101011011000110110001101111001000000101011101101111"
    n = int((x1 - x0 - 40) / text_w("0", f))
    lh = (y1 - y0 - 30) / rows
    for r in range(rows):
        off = int(lt * speed * (1 + r % 3)) + r * 7
        line = (pat[off % len(pat):] + pat)[:n]
        draw_text(img, (x0 + 20, y0 + 18 + r * lh), line, f, CYAN, k * a * (0.55 + 0.45 * (r % 2)), anchor="lt")
    T.note(box, "bits", k * a)


def arrow_to(img, p, q, k, col=MUTED):
    T.arrow(img, p, q, k, col, 4, 16)


# ================================================================ 00-01 boards wait for instructions
def boards_geo():
    if not vert():
        return dict(uno=(640, 420, 380), mb=(1330, 420, 1.0))
    return dict(uno=(S.W / 2, 560, 420), mb=(S.W / 2, 1120, 1.1))


def draw_boards(img, lt, delay=0.0, a=1.0):
    g = boards_geo()
    ux, uy, uh = g["uno"]
    T.part(img, UNO, ux, uy, uh, lt, delay, a, max_scale=1.0)
    mx, my, ms = g["mb"]
    T.part(img, MB, mx, my, 381 * ms, lt, delay + 0.3, a, max_scale=ms)
    return g


def scene_hook(img, lt, dur):
    v = vert()
    g = draw_boards(img, lt)
    t = dur * 0.45
    k = ease_out(seg(lt, t, t + 0.5))
    if k > 0:                    # a blinking cursor: waiting for instructions
        cx, cy = (S.W / 2, 780) if not v else (S.W / 2, 1330)
        M.chip_at(img, "រង់ចាំបញ្ជា", "Waiting for instructions", (cx, cy), lt, t, size=38)


def scene_title(img, lt, dur):
    v = vert()
    draw_boards(img, 9.0, a=0.35)
    lay = T.light_layer(img)
    cx, cy = (S.W / 2, 430) if not v else (S.W / 2, 840)
    ImageDraw.Draw(lay).rounded_rectangle((cx - 560 if not v else 70, cy - 120, cx + 560 if not v else S.W - 70, cy + 150),
                                          30, fill=(8, 14, 18, 225))
    paste_alpha(img, lay, (0, 0), ease_out(seg(lt, 0.1, 0.6)))
    CT.title(img, "ភាសាសរសេរកម្មវិធី", "Programming language", cx, cy - 10, lt, 0.3, 92 if not v else 80)


# ================================================================ 02 machine code
def scene_machine(img, lt, dur):
    v = vert()
    if not v:
        T.part(img, UNO, 470, 430, 330, 9.0, max_scale=1.0)
        box = (900, 230, 1800, 640)
        chip_xy = (1350, 720)
    else:
        T.part(img, UNO, S.W / 2, 440, 330, 9.0, max_scale=1.0)
        box = (80, 700, 1000, 1110)
        chip_xy = (S.W / 2, 1220)
    bits_panel(img, box, lt, 0.3)
    T.title_chip(img, "កូដម៉ាស៊ីន", "Machine code", lt)
    M.chip_at(img, "ពិបាកអាន", "Hard to read", chip_xy, lt, dur * 0.7, size=36)


# ================================================================ 03-04 assembly
def asm_geo():
    if not vert():
        return dict(src=(110, 260, 680, 560), blk=(780, 360, 1080, 460), out=(1180, 260, 1820, 560))
    return dict(src=(140, 300, 940, 580), blk=(390, 680, 690, 780), out=(140, 880, 940, 1180))


def scene_assembly(img, lt, dur):
    g = asm_geo()
    code_panel(img, g["src"], ["MOV R0, #1", "ADD R0, R0, #2", "STR R0, [R1]"], lt, 0.3, title="assembly")
    k = ease_out(seg(lt, dur * 0.45, dur * 0.45 + 0.5))
    T.block(img, g["blk"], "អាសិមប្លឺរ", "Assembler", k, AMBER, glow=0.8 * k, size=34)
    b = g["blk"]
    if not vert():
        arrow_to(img, (g["src"][2] + 10, (b[1] + b[3]) / 2), (b[0] - 10, (b[1] + b[3]) / 2), k)
        arrow_to(img, (b[2] + 10, (b[1] + b[3]) / 2), (g["out"][0] - 10, (b[1] + b[3]) / 2), k)
    else:
        arrow_to(img, ((b[0] + b[2]) / 2, g["src"][3] + 10), ((b[0] + b[2]) / 2, b[1] - 10), k)
        arrow_to(img, ((b[0] + b[2]) / 2, b[3] + 10), ((b[0] + b[2]) / 2, g["out"][1] - 10), k)
    bits_panel(img, g["out"], lt, dur * 0.6, rows=4)
    T.title_chip(img, "ភាសាអាសិមប្លី", "Assembly language", lt)


def scene_asm_problem(img, lt, dur):
    v = vert()
    for i, (cpu, lines) in enumerate(ASM):
        t0 = 0.2 + i * dur * 0.18
        if not v:
            box = (110 + i * 580, 300, 110 + i * 580 + 520, 560)
        else:
            box = (140, 300 + i * 340, 940, 300 + i * 340 + 270)
        code_panel(img, box, lines, lt, t0, typing=False, title=cpu, size=28)
    xy = (S.W / 2, 700) if not v else (S.W / 2, 1360)
    M.chip_at(img, "ខុសគ្នាតាមកុំព្យូទ័រ", "Different on every CPU", xy, lt, dur * 0.65, size=36)
    T.title_chip(img, "ភាសាអាសិមប្លី", "Assembly language", lt)


# ================================================================ 05 high-level languages (timeline)
def scene_highlevel(img, lt, dur):
    v = vert()
    if not v:
        y, xs = 520, [500, 960, 1420]
    else:
        y, xs = 800, None
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    k = ease_out(seg(lt, 0.2, 0.9))
    if not v:
        d.line(((200, y), (200 + 1520 * k, y)), fill=(120, 140, 150, 255), width=4)
    else:
        d.line(((200, 380), (200, 380 + 900 * k)), fill=(120, 140, 150, 255), width=4)
    paste_alpha(img, lay, (0, 0), 1.0)
    for i, (name, year) in enumerate(EARLY):
        t0 = dur * 0.35 + i * dur * 0.15
        kk = ease_out(seg(lt, t0, t0 + 0.4))
        if kk <= 0:
            continue
        if not v:
            px, py = xs[i], y
            M.chip_at(img, name, year, (px, py - 90), lt, t0, size=40)
        else:
            px, py = 200, 470 + i * 300
            M.chip_at(img, name, year, (px + 300, py), lt, t0, size=40)
        dl = T.light_layer(img)
        ImageDraw.Draw(dl).ellipse((px - 12, py - 12, px + 12, py + 12), fill=AMBER + (255,))
        paste_alpha(img, dl, (0, 0), kk)
    T.title_chip(img, "ភាសាកម្រិតខ្ពស់", "High-level language", lt)


# ================================================================ 06-07 compiler / interpreter
def tr_geo():
    if not vert():
        return dict(src=(110, 250, 760, 600), blk=(840, 375, 1140, 475), out=(1220, 250, 1820, 600))
    return dict(src=(140, 300, 940, 620), blk=(390, 700, 690, 800), out=(140, 880, 940, 1230))


def scene_compiler(img, lt, dur):
    g = tr_geo()
    src = ["int a = 2;", "int b = 3;", "int sum = a + b;"]
    code_panel(img, g["src"], src, lt, 0.3, title="C")
    k = ease_out(seg(lt, dur * 0.35, dur * 0.35 + 0.5))
    T.block(img, g["blk"], "កុំផាយល័រ", "Compiler", k, AMBER, glow=0.8 * k, size=34)
    b = g["blk"]
    if not vert():
        arrow_to(img, (g["src"][2] + 10, (b[1] + b[3]) / 2), (b[0] - 10, (b[1] + b[3]) / 2), k)
        arrow_to(img, (b[2] + 10, (b[1] + b[3]) / 2), (g["out"][0] - 10, (b[1] + b[3]) / 2), k)
        cxy = (S.W / 2, 720)
    else:
        arrow_to(img, ((b[0] + b[2]) / 2, g["src"][3] + 10), ((b[0] + b[2]) / 2, b[1] - 10), k)
        arrow_to(img, ((b[0] + b[2]) / 2, b[3] + 10), ((b[0] + b[2]) / 2, g["out"][1] - 10), k)
        cxy = (S.W / 2, 1330)
    bits_panel(img, g["out"], lt, dur * 0.55, rows=5)
    M.chip_at(img, "បកប្រែទាំងមូល មុនដំណើរការ", "Whole program, before running", cxy, lt, dur * 0.7, size=34)
    T.title_chip(img, "កុំផាយល័រ", "Compiler", lt)


def scene_interpreter(img, lt, dur):
    v = vert()
    g = tr_geo()
    src = ["a = 2", "b = 3", "print(a + b)"]
    n = len(src)
    act = min(n - 1, int(max(0.0, lt - 0.8) / max(0.6, (dur - 1.2) / n)))
    code_panel(img, g["src"], src, lt, 0.2, typing=False, active=act, title="Python")
    T.block(img, g["blk"], "អ៊ីនធើព្រីតទ័រ", "Interpreter", 1.0, CYAN, glow=0.5, size=32)
    b = g["blk"]
    k = 1.0
    if not v:
        arrow_to(img, (g["src"][2] + 10, (b[1] + b[3]) / 2), (b[0] - 10, (b[1] + b[3]) / 2), k)
        arrow_to(img, (b[2] + 10, (b[1] + b[3]) / 2), (g["out"][0] - 10, (b[1] + b[3]) / 2), k)
        cxy = (S.W / 2, 720)
    else:
        arrow_to(img, ((b[0] + b[2]) / 2, g["src"][3] + 10), ((b[0] + b[2]) / 2, b[1] - 10), k)
        arrow_to(img, ((b[0] + b[2]) / 2, b[3] + 10), ((b[0] + b[2]) / 2, g["out"][1] - 10), k)
        cxy = (S.W / 2, 1330)
    outs = ["ok", "ok", "5"][: act + 1]
    code_panel(img, g["out"], ["> " + o for o in outs], lt, 0.4, typing=False, title="output", col=GREEN)
    M.chip_at(img, "ម្តងមួយបន្ទាត់", "Line by line", cxy, lt, 0.8, size=34)
    T.title_chip(img, "អ៊ីនធើព្រីតទ័រ", "Interpreter", lt)


# ================================================================ 08-12 language cards
CARD = {
    "lang_c": ("C", [("ប្រព័ន្ធប្រតិបត្តិការ", "Operating systems"), ("មីក្រូកុងត្រូល័រ", "Microcontrollers")], UNO,
               ["int main(void) {", '  printf("Hello\\n");', "}"]),
    "lang_cpp": ("C++", [("ក្លាស និងអូប៊ជិច", "Classes & objects"), ("អាឌុយណូ", "Arduino")], UNO,
                 ["void loop() {", "  digitalWrite(13, HIGH);", "}"]),
    "lang_python": ("Python", [("បញ្ញាសិប្បនិម្មិត", "AI"), ("ទិន្នន័យ", "Data"), ("MicroPython", "micro:bit")], MB,
                    ["from microbit import *", "display.scroll('Hi')"]),
    "lang_js": ("JavaScript", [("គេហទំព័រ", "Web"), ("ម៉ាស៊ីនមេ", "Servers"), ("micro:bit", None)], MB,
                ["console.log('Hello');", "// Node.js: servers"]),
    "lang_cs": ("C#", [("កម្មវិធីវីនដូ", "Windows apps"), ("ហ្គេម Unity", "Unity games")], None,
                ["Console.WriteLine(", '  "Hello");']),
}


def card_geo():
    if not vert():
        return dict(name=(300, 300), fact=(300, 420), uses=(300, 640), code=(860, 230, 1810, 520), hw=(1335, 760))
    return dict(name=(S.W / 2, 330), fact=(S.W / 2, 450), uses=(S.W / 2, 1270), code=(120, 640, 960, 920),
                hw=(S.W / 2, 1075))


def _card(img, lt, dur, key):
    v = vert()
    name, uses, hw, code = CARD[key]
    g = card_geo()
    k = ease_out(seg(lt, 0.1, 0.6))
    big = font(130 if not v else 120, "Medium")
    draw_text(img, (g["name"][0], g["name"][1] + 20 * (1 - k)), name if name != "JavaScript" else "JavaScript",
              big if name != "JavaScript" else font(96, "Medium"), WHITE, k, anchor="mm")
    nm_w = text_w(name, big if name != "JavaScript" else font(96, "Medium"))
    T.note((g["name"][0] - nm_w / 2, g["name"][1] - 70, g["name"][0] + nm_w / 2, g["name"][1] + 70), "name", k)
    facts = [FACTS[name]] if name != "JavaScript" else [FACTS["JavaScript"]]
    year, who = facts[0]
    M.chip_at(img, year, who, g["fact"], lt, 0.5, size=40)
    if name == "JavaScript":
        y2, w2 = FACTS["Node.js"]
        nxy = (g["fact"][0], g["fact"][1] + 110)
        M.chip_at(img, "Node.js · " + y2, w2, nxy, lt, dur * 0.45, size=34)
    code_panel(img, g["code"], code, lt, 0.8, title=name)
    if hw is not None:
        hx, hy = g["hw"]
        if hw == UNO:
            T.part(img, UNO, hx, hy, 230 if not v else 250, lt, 1.0, max_scale=1.0)
        else:
            T.part(img, MB, hx, hy, 230 if not v else 250, lt, 1.0, max_scale=1.0)
    n = len(uses)
    for i, (kh, en) in enumerate(uses):
        t0 = dur * 0.4 + i * dur * 0.12
        if not v:
            ux = g["uses"][0]
            uy = g["uses"][1] + i * 95
        else:
            ux = S.W / 2 + (i - (n - 1) / 2) * (300 if n == 3 else 380)
            uy = g["uses"][1] + (60 if name == "JavaScript" else 0)
        M.chip_at(img, kh, en, (ux, uy), lt, t0, size=32 if n == 3 and v else 34)


def scene_lang_c(img, lt, dur):
    _card(img, lt, dur, "lang_c")


def scene_lang_cpp(img, lt, dur):
    _card(img, lt, dur, "lang_cpp")


def scene_lang_python(img, lt, dur):
    _card(img, lt, dur, "lang_python")


def scene_lang_js(img, lt, dur):
    _card(img, lt, dur, "lang_js")


def scene_lang_cs(img, lt, dur):
    _card(img, lt, dur, "lang_cs")


ON_SCREEN += [y for y, _ in FACTS.values()] + [w for _, w in FACTS.values()] + ["Node.js · 2009"]


# ================================================================ 13 hello in every language
def scene_hello(img, lt, dur):
    v = vert()
    for i, (name, line) in enumerate(HELLO):
        t0 = 0.3 + i * max(0.35, dur * 0.11)
        if not v:
            col, row = i % 2, i // 2
            box = (100 + col * 880, 200 + row * 240, 100 + col * 880 + 840, 200 + row * 240 + 190)
        else:
            box = (80, 290 + i * 190, 1000, 290 + i * 190 + 160)
        code_panel(img, box, [line], lt, t0, title=name, size=30 if not v else 28)
    T.title_chip(img, "សួស្តី", "Hello", lt)


# ================================================================ 14 this course
def scene_course(img, lt, dur):
    v = vert()
    steps = [(kh, en) for kh, en in COURSE]
    box = (120, 400, S.W - 120, 560) if not v else (190, 330, S.W - 190, 1300)
    k = ease_out(seg(lt, 0.2, 0.6))
    reveal = clamp01((lt - 0.4) / max(1.0, dur * 0.7)) * len(steps) + 0.999
    T.step_flow(img, steps, min(len(steps) - 1, int(reveal) - 1), box, lt, a=k, loop_arrow=False, reveal=reveal)
    T.title_chip(img, "វគ្គសិក្សានេះ", "This course", lt)


# ================================================================ 15 outro + end card
end_lines = M.end_lines


def scene_outro(img, lt, dur):
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        sub = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw_boards(sub, 9.0)
        paste_alpha(img, sub, (0, 0), a * ease_out(seg(lt, 0.0, 0.5)))
        if a > 0.05:
            xy = (S.W / 2, 780) if not vert() else (S.W / 2, 1330)
            M.chip_at(img, "កុំព្យូទ័រ + បន្ទះ", "Computer + board", xy, lt, 0.4, a, size=38)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "title": scene_title, "machine": scene_machine, "assembly": scene_assembly,
          "asm_problem": scene_asm_problem, "highlevel": scene_highlevel, "compiler": scene_compiler,
          "interpreter": scene_interpreter, "lang_c": scene_lang_c, "lang_cpp": scene_lang_cpp,
          "lang_python": scene_lang_python, "lang_js": scene_lang_js, "lang_cs": scene_lang_cs, "hello": scene_hello,
          "course": scene_course, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
