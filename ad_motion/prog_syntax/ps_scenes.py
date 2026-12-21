"""Programming lesson 2: syntax, program flow and comments (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

The Blink sketch in a code editor panel (the lesson is about C/C++, so code is on screen), callout chips beside it,
a drawn flowchart and the Tinkercad Uno simulation (built-in L LED on pin 13) synced to the flowchart.
"""
import functools, math, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
import tc_screen as TS  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import mc_scenes as M  # noqa: E402

A = D / "assets"
UNO = A / "uno.png"                    # 1389x989
CLIP = A / "sim" / "blink.mp4"         # 1004x756, 10 s, LED on at 0, off 1.1, on 2.0 ... (measured)
CLIP_LEN, CLIP_FPS = 10.0, 15
CLIP_LED = (417, 181)                  # clip px of the L LED
SIM_T0 = 1.4                           # flow_blink: setup box first, then the clip starts

BLINK = ["void setup() {",
         "  // runs once",
         "  pinMode(13, OUTPUT);",
         "}",
         "",
         "void loop() {",
         "  // runs over and over",
         "  digitalWrite(13, HIGH);",
         "  delay(1000);",
         "  digitalWrite(13, LOW);",
         "  delay(1000);",
         "}"]
ERR_LINE = "delay(1000) digitalWrite(13, LOW);"
ERR_MSG = "error: expected ';' before 'digitalWrite'"
HOOK_MSG = "error: expected ';' before '}' token"
GRAMMAR_CODE = "digitalWrite(13 HIGH);"
GRAMMAR_MSG = "error: expected ')' before 'HIGH'"
MATH = "delay(2 * (100 + 400));"
FLOW = [("ចាប់ផ្តើម", "Start"), ("setup()", "ម្តង · once"), ("loop()", "ម្តងហើយម្តងទៀត · forever")]
FLOW_BLINK = [("ចាប់ផ្តើម", "Start"), ("ព្រិន ១៣ ជាទិន្នផល", "pin 13 OUTPUT"), ("ព្រិន ១៣ បើក", "pin 13 HIGH"),
              ("រង់ចាំ ១ វិនាទី", "wait 1 s"), ("ព្រិន ១៣ បិទ", "pin 13 LOW"), ("រង់ចាំ ១ វិនាទី", "wait 1 s")]

# scenes sharing one layout: one continuous push-in, the editor does not re-enter at the cut
GROUP_OF = {"blink": "ed1", "function": "ed1", "whitespace": "ws", "indent": "ws", "comment": "cm",
            "comment_out": "cm", "semicolon": "sc", "semi_error": "sc"}
HARD_CUT_INTO = set()

CHIPS = [("ខុសតែមួយសញ្ញា", "One missing mark"), ("មិនដំណើរការ", "Won't compile"), ("វាក្យសម្ព័ន្ធ", "Syntax"),
         ("ច្បាប់នៃភាសា", "The rules of a language"), ("អ្នកស្តាប់នៅតែយល់", "People still understand"),
         ("កុំផាយល័របដិសេធ", "The compiler refuses"), ("ខ្ញុំ បាយ ញ៉ាំ", "me rice eat"),
         ("អនុគមន៍ setup", "Function"), ("អនុគមន៍ loop", "Function"), ("វង់ក្រចកអង្កាញ់", "Curly braces { }"),
         ("void = គ្មានតម្លៃត្រឡប់", "returns nothing"), ("អាឌុយណូហៅដោយខ្លួនឯង", "Called by Arduino"),
         ("ចន្លោះទទេ", "Whitespace"), ("ដកឃ្លា · ថេប · បន្ទាត់ទទេ", "Space · Tab · Blank line"),
         ("ដំណើរការដូចគ្នា", "Same program"), ("ការចូលបន្ទាត់", "Indent = 2 spaces"),
         ("ផ្ទៀងផ្ទាត់", "Verify"), ("បញ្ចូល", "Upload"), ("មិនទាន់បញ្ចូលទៅបន្ទះ", "Not uploaded yet"),
         ("ព័ត៌មានចូល", "Inputs"), ("លំដាប់គណនា", "Order of operations"),
         ("លក្ខខណ្ឌ និងរង្វិលជុំ", "Conditions & loops"), ("កំណត់ចំណាំ", "Comment //"),
         ("កុំផាយល័ររំលង", "The compiler skips it"), ("បិទកូដមួយបន្ទាត់", "Commenting out"),
         ("កំណត់ចំណាំច្រើនបន្ទាត់", "Block comment /* */"), ("សញ្ញាចុចក្បៀស", "Semicolon ;"),
         ("ឃ្លាបញ្ជា", "Statement"), ("ប្រយោគបញ្ចប់ដោយ ។", "A statement ends with ;"),
         ("គ្មាន ; ក្រោយ }", "No ; after }"), ("មួយបន្ទាត់ មួយឃ្លា", "One statement per line"),
         ("ម្តងមួយ ពីលើចុះក្រោម", "One at a time, top to bottom"), ("គំនូសតាងលំហូរ", "Flowchart"),
         ("ចំណុចចាប់ផ្តើម", "Start"), ("សកម្មភាព", "Action"), ("គូរមុន សរសេរកូដក្រោយ", "Draw it first, then code"),
         ("ការក្លែងធ្វើ", "Tinkercad simulation")]
ON_SCREEN = [s for kh, en in CHIPS + FLOW + FLOW_BLINK for s in (kh, en)] + ["សិក្សាថិច", "Seksaa Tech"]


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


@functools.lru_cache(maxsize=8)
def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size)


# ---------------------------------------------------------------- simulation sync
def led_on(t):
    """L LED state in the clip at clip time t (period 2 s, on for the first 1.08 s)."""
    return (t % 2.0) < 1.08


def flow_step(t):
    """Index in FLOW_BLINK of the box that is running at clip time t."""
    ph = t % 2.0
    if ph < 1.08:
        return 2 if ph < 0.3 else 3
    return 4 if ph < 1.38 else 5


@functools.lru_cache(maxsize=1)
def _clip_dir():
    out = D / "out" / "cache" / "blink"
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(CLIP_LEN * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIP), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=32)
def clip_frame(t):
    n = min(int(CLIP_LEN * CLIP_FPS) - 1, int(max(0.0, t) % CLIP_LEN * CLIP_FPS)) + 1
    return Image.open(_clip_dir() / f"{n:04d}.jpg").convert("RGB")


# ---------------------------------------------------------------- code editor
KW = {"void", "if", "for", "int", "return"}
CONST = {"HIGH", "LOW", "OUTPUT", "INPUT"}
FUNCS = {"setup", "loop", "pinMode", "digitalWrite", "delay"}
TOKEN = re.compile(r"//.*|/\*|\*/|[A-Za-z_]\w*|\d+|\s+|.")


def _colors(lines):
    """Per line: list of (text, color) tokens; tracks /* */ across lines."""
    out, block = [], False
    for ln in lines:
        toks = []
        for m in TOKEN.finditer(ln):
            s = m.group()
            if block:
                toks.append((s, MUTED))
                if s == "*/":
                    block = False
                continue
            if s == "/*":
                block = True
                toks.append((s, MUTED))
            elif s.startswith("//"):
                toks.append((s, MUTED))
            elif s in KW:
                toks.append((s, CYAN))
            elif s in CONST:
                toks.append((s, (120, 200, 255)))
            elif s in FUNCS:
                toks.append((s, AMBER))
            elif s.isdigit():
                toks.append((s, GREEN))
            else:
                toks.append((s, WHITE))
        out.append(toks)
    return out


class Ed:
    """Geometry of one editor panel: box, font size, char width, row height."""

    def __init__(self, x0, y0, w, rows, size, status=True):
        self.size, self.f = size, mono(size)
        self.cw = self.f.getlength("M")
        self.lh = size * 1.42
        self.status = status
        h = 62 + rows * self.lh + (70 if status else 18)
        self.box = (x0, y0, x0 + w, y0 + h)

    def xy(self, row, col):
        return self.box[0] + 28 + col * self.cw, self.box[1] + 58 + row * self.lh

    def span(self, row, c0, c1, pad=2):
        x0, y0 = self.xy(row, c0)
        x1, _ = self.xy(row, c1)
        return (x0 - pad, y0 - pad, x1 + pad, y0 + self.lh - 8)

    def mid(self, row, c0, c1):
        """Arrow target on the highlight's edge facing the chips (right edge 16:9, bottom edge 9:16)."""
        b = self.span(row, c0, c1)
        if not vert():
            return b[2] + 6, (b[1] + b[3]) / 2
        return (b[0] + b[2]) / 2, b[3] + 6


def ed_geo(rows=12, status=True):
    if not vert():
        return Ed(100, 190, 820, rows, 30 if rows <= 12 else 28, status)
    return Ed(60, 290, 960, rows, 33 if rows <= 12 else 31, status)


def editor(img, ed, lines, lt, delay=0.0, a=1.0, hl=(), active=None, err=None, status=None, dim=None,
           shift=None, ws=False, title="Blink.ino"):
    """Editor panel. hl: (row, c0, c1, color, k); active: highlighted row; err: red row; status: (text, color);
    dim: {row: alpha}; shift: {row: dx px}; ws: draw dots for spaces."""
    k = ease_out(seg(lt, delay, delay + 0.4))
    if k <= 0 or a <= 0:
        return
    a = k * a
    x0, y0, x1, y1 = ed.box
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(ed.box, 18, fill=(8, 13, 16, 242), outline=(70, 96, 104, 255), width=2)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((x0 + 20 + i * 26, y0 + 16, x0 + 34 + i * 26, y0 + 30), fill=c + (255,))
    paste_alpha(img, lay, (0, 0), a)
    draw_text(img, (x1 - 20, y0 + 23), title, font(22, "Medium"), MUTED, a, anchor="rm")
    shift = shift or {}
    rows = T.light_layer(img)
    d = ImageDraw.Draw(rows)
    if active is not None:
        _, ya = ed.xy(active, 0)
        d.rectangle((x0 + 8, ya - 5, x1 - 8, ya + ed.lh - 7), fill=AMBER + (55,))
    if err is not None:
        _, ye = ed.xy(err, 0)
        d.rectangle((x0 + 8, ye - 5, x1 - 8, ye + ed.lh - 7), fill=RED + (70,))
    for row, c0, c1, col, kk in hl:
        if kk > 0:
            b = ed.span(row, c0, c1)
            b = (b[0] + shift.get(row, 0), b[1], b[2] + shift.get(row, 0), b[3])
            d.rounded_rectangle(b, 8, fill=tuple(col) + (int(70 * kk),), outline=tuple(col) + (int(255 * kk),), width=3)
    paste_alpha(img, rows, (0, 0), a)
    for r, toks in enumerate(_colors(lines)):
        x, y = ed.xy(r, 0)
        x += shift.get(r, 0)
        ra = a * (dim or {}).get(r, 1.0)
        for s, col in toks:
            if s.strip():
                draw_text(img, (x, y), s, ed.f, col, ra, anchor="la")
            elif ws:
                dots = T.light_layer(img)
                dd = ImageDraw.Draw(dots)
                for j in range(len(s)):
                    cx = x + (j + 0.5) * ed.cw
                    dd.ellipse((cx - 4, y + ed.lh * 0.32 - 4, cx + 4, y + ed.lh * 0.32 + 4), fill=AMBER + (255,))
                paste_alpha(img, dots, (0, 0), ra)
            x += len(s) * ed.cw
    if status and ed.status:
        txt, col = status
        sb = (x0 + 2, y1 - 58, x1 - 2, y1 - 2)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle(sb, 14, fill=tuple(int(c * 0.28) for c in col) + (255,))
        paste_alpha(img, lay, (0, 0), a)
        draw_text(img, (x0 + 26, (sb[1] + sb[3]) / 2), txt, mono(max(18, ed.size - 8)), col, a, anchor="lm")
    T.note(ed.box, "code:" + title, a)


# ---------------------------------------------------------------- chips beside the editor
def slot(i, n=3):
    """Chip centre for the i-th chip beside the editor (right column 16:9, under the editor 9:16)."""
    if not vert():
        ys = {1: [540], 2: [400, 680], 3: [300, 540, 780], 4: [260, 430, 600, 770]}[n]
        return 1400, ys[i]
    ys = {1: [1250], 2: [1170, 1330], 3: [1120, 1250, 1380]}[n]
    return S.W / 2, ys[i]


def chip(img, kh, en, xy, lt, delay=0.0, a=1.0, size=36):
    return M.chip_at(img, kh, en, xy, lt, delay, a, size=size)


def point(img, xy, c, target, k, col=AMBER):
    """Arrow from a chip (centre xy, image c) to a target point."""
    if c is None or k <= 0 or vert():       # 9:16: chips sit under the code; an arrow would cut across it
        return
    T.arrow(img, (xy[0] - c.width / 2 - 10, xy[1]), target, k, col, 3, 14)


def mark(img, xy, ok, k, size=56):
    """Drawn check / cross (the Khmer font has no such glyphs)."""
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


def k_at(lt, t, d=0.45):
    return ease_out(seg(lt, t, t + d))


# ================================================================ 00 hook: one missing ';'
def scene_hook(img, lt, dur):
    v = vert()
    ed = ed_geo(12)
    t = dur * 0.35
    gone = lt > t
    lines = list(BLINK)
    if gone:
        lines[10] = "  delay(1000)"
    hl = [(10, 13, 14, RED, k_at(lt, t, 0.3))] if gone else [(10, 13, 14, AMBER, k_at(lt, dur * 0.15))]
    st = (HOOK_MSG, RED) if lt > t + 0.5 else None
    editor(img, ed, lines, lt, 0.0, hl=hl, err=10 if lt > t + 0.5 else None, status=st)
    if not v:
        T.part(img, UNO, 1450, 380, 300, lt, 0.2, max_scale=1.0)
        xy1, xy2 = (1150, ed.mid(10, 13, 14)[1]), (1500, 640)
    else:
        xy1, xy2 = slot(0), slot(2)
        T.part(img, UNO, S.W / 2, 1250, 150, lt, 0.2, a=0.0)
    c = chip(img, "ខុសតែមួយសញ្ញា", "One missing mark", xy1, lt, t + 0.2)
    point(img, xy1, c, ed.mid(10, 13, 14), k_at(lt, t + 0.2), RED)
    chip(img, "មិនដំណើរការ", "Won't compile", xy2, lt, t + 0.9)
    if not v:
        mark(img, (1450, 380), False, k_at(lt, t + 0.9), 90)
    else:
        mark(img, (S.W / 2, 1250), False, k_at(lt, t + 0.9), 80)


# ================================================================ 01 title: syntax
def scene_title(img, lt, dur):
    v = vert()
    ed = ed_geo(12)
    editor(img, ed, BLINK, 9.0, a=0.25)
    lay = T.light_layer(img)
    cx, cy = (S.W / 2, 470) if not v else (S.W / 2, 760)
    w = 560 if not v else 470
    ImageDraw.Draw(lay).rounded_rectangle((cx - w, cy - 130, cx + w, cy + 150), 30, fill=(8, 14, 18, 235))
    paste_alpha(img, lay, (0, 0), ease_out(seg(lt, 0.1, 0.6)))
    CT.title(img, "វាក្យសម្ព័ន្ធ", "Syntax", cx, cy - 10, lt, 0.3, 100 if not v else 86)
    chip(img, "ច្បាប់នៃភាសា", "The rules of a language", (cx, cy + 240 if not v else cy + 280), lt, dur * 0.45)


# ================================================================ 02 grammar: people forgive, compilers don't
def scene_grammar(img, lt, dur):
    v = vert()
    t2 = dur * 0.4
    if not v:
        b1, b2 = (160, 220, 1100, 440), None
        m1, c1 = (1220, 330), (1560, 330)
        e2 = Ed(160, 560, 940, 1, 34)
        m2, c2 = (1220, 650), (1560, 650)
    else:
        b1 = (90, 320, 990, 540)
        m1, c1 = (S.W / 2, 620), (S.W / 2, 720)
        e2 = Ed(60, 860, 960, 1, 32)
        m2, c2 = (S.W / 2, 1150), (S.W / 2, 1250)
    k1 = k_at(lt, 0.2, 0.5)
    T.block(img, b1, "", None, k1, CYAN)
    cx, cy = (b1[0] + b1[2]) / 2, (b1[1] + b1[3]) / 2
    draw_text(img, (cx, cy - 28), "ខ្ញុំ បាយ ញ៉ាំ", font(48), WHITE, k1, anchor="mm")
    draw_text(img, (cx, cy + 50), "me rice eat", font(28, "Medium"), MUTED, k1, anchor="mm")
    mark(img, m1, True, k_at(lt, 0.9))
    chip(img, "អ្នកស្តាប់នៅតែយល់", "People still understand", c1, lt, 1.0, size=32)
    st = (GRAMMAR_MSG, RED) if lt > t2 + 0.8 else None
    editor(img, e2, [GRAMMAR_CODE], lt, t2, hl=[(0, 15, 16, RED, k_at(lt, t2 + 0.6))], status=st, title="code")
    mark(img, m2, False, k_at(lt, t2 + 1.0))
    chip(img, "កុំផាយល័របដិសេធ", "The compiler refuses", c2, lt, t2 + 1.1, size=32)


# ================================================================ 03-04 Blink: functions, braces, void
def scene_blink(img, lt, dur):
    ed = ed_geo(12)
    t1, t2 = dur * 0.45, dur * 0.65
    hl = [(0, 5, 12, AMBER, k_at(lt, t1)), (5, 5, 11, AMBER, k_at(lt, t2))]
    editor(img, ed, BLINK, lt, 0.0, hl=hl)
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "អនុគមន៍ setup", "Function", xy0, lt, t1)
    point(img, xy0, c, ed.mid(0, 5, 12), k_at(lt, t1))
    c = chip(img, "អនុគមន៍ loop", "Function", xy1, lt, t2)
    point(img, xy1, c, ed.mid(5, 5, 11), k_at(lt, t2))


def scene_function(img, lt, dur):
    ed = ed_geo(12)
    t1, t2 = dur * 0.25, dur * 0.62
    kb, kv = k_at(lt, t1), k_at(lt, t2)
    hl = [(0, 13, 14, CYAN, kb), (3, 0, 1, CYAN, kb), (5, 12, 13, CYAN, kb), (11, 0, 1, CYAN, kb),
          (0, 0, 4, AMBER, kv), (5, 0, 4, AMBER, kv)]
    editor(img, ed, BLINK, lt, -1.0, hl=hl)
    if kb > 0:                                   # bracket bar: everything between { } belongs to setup
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        for r0, r1 in ((0, 3), (5, 11)):
            xa = ed.box[0] + 14
            _, ya = ed.xy(r0, 0)
            _, yb = ed.xy(r1, 0)
            d.line(((xa, ya + 6), (xa, yb + ed.lh - 12)), fill=CYAN + (255,), width=5)
        paste_alpha(img, lay, (0, 0), kb)
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "វង់ក្រចកអង្កាញ់", "Curly braces { }", xy0, lt, t1)
    point(img, xy0, c, ed.mid(0, 13, 14), kb, CYAN)
    c = chip(img, "void = គ្មានតម្លៃត្រឡប់", "returns nothing", xy1, lt, t2)
    point(img, xy1, c, ed.mid(5, 0, 4), kv)


# ================================================================ 05 Arduino calls setup + loop itself
def scene_auto_call(img, lt, dur):
    v = vert()
    if not v:
        T.part(img, UNO, 520, 520, 380, lt, 0.0, max_scale=1.0)
        bs = (1060, 260, 1600, 400)
        bl = (1060, 560, 1600, 700)
        src = (820, 520)
        cxy = (1330, 850)
    else:
        T.part(img, UNO, S.W / 2, 500, 340, lt, 0.0, max_scale=1.0)
        bs = (200, 800, 880, 940)
        bl = (200, 1060, 880, 1200)
        src = (S.W / 2, 700)
        cxy = (S.W / 2, 1360)
    ks, kl = k_at(lt, 0.5), k_at(lt, 1.1)
    T.block(img, bs, "setup()", "ម្តង · once", ks, CYAN, glow=0.6 * ks if lt < 2.5 else 0.0, size=40)
    on = lt > 2.5 and int((lt - 2.5) / 0.7) % 2 == 0
    T.block(img, bl, "loop()", "ម្តងហើយម្តងទៀត · forever", kl, AMBER, glow=1.0 * kl if on else 0.2 * kl, size=40)
    if not v:
        T.arrow(img, src, (bs[0] - 10, (bs[1] + bs[3]) / 2), ks, MUTED, 4, 16)
        T.arrow(img, ((bs[0] + bs[2]) / 2, bs[3] + 6), ((bl[0] + bl[2]) / 2, bl[1] - 6), kl, MUTED, 4, 16)
    else:
        T.arrow(img, src, (src[0], bs[1] - 10), ks, MUTED, 4, 16)
        T.arrow(img, ((bs[0] + bs[2]) / 2, bs[3] + 6), ((bl[0] + bl[2]) / 2, bl[1] - 6), kl, MUTED, 4, 16)
    _self_loop(img, bl, kl)
    chip(img, "អាឌុយណូហៅដោយខ្លួនឯង", "Called by Arduino", cxy, lt, 1.6)


def _self_loop(img, r, k, col=AMBER):
    if k <= 0:
        return
    xr = r[2] + 50
    y0, y1 = r[1] + (r[3] - r[1]) * 0.7, r[1] + (r[3] - r[1]) * 0.3
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(((r[2] + 4, y0), (xr, y0), (xr, y1)), fill=col + (255,), width=4, joint="curve")
    paste_alpha(img, lay, (0, 0), k)
    T.arrow(img, (xr, y1), (r[2] + 6, y1), k, col, 4, 14)


# ================================================================ 06-07 whitespace, indent
WS_ROWS = ["pinMode(13, OUTPUT);", "pinMode(13,OUTPUT);", "pinMode(  13 ,    OUTPUT  )  ;"]


def scene_whitespace(img, lt, dur):
    v = vert()
    ed = Ed(100, 230, 820, 3, 32) if not v else Ed(60, 290, 960, 3, 33)
    n = 1 + (lt > dur * 0.3) + (lt > dur * 0.5)
    rows = WS_ROWS[:n] + [""] * (3 - n)
    editor(img, ed, rows, lt, 0.0, ws=True, status=("Done compiling.", GREEN) if lt > 0.8 else None,
           title="pinMode")
    for i in range(n):
        x, y = ed.xy(i, 0)
        mark(img, (ed.box[2] - 50, y + ed.lh * 0.35), True, k_at(lt, [0.8, dur * 0.3 + 0.4, dur * 0.5 + 0.4][i]), 34)
    if not v:
        xy0, xy1, xy2 = (1400, 300), (1400, 480), (510, 720)
    else:
        xy0, xy1, xy2 = (S.W / 2, 840), (S.W / 2, 960), (S.W / 2, 1100)
    chip(img, "ចន្លោះទទេ", "Whitespace", xy0, lt, 0.4)
    chip(img, "ដកឃ្លា · ថេប · បន្ទាត់ទទេ", "Space · Tab · Blank line", xy1, lt, 0.8, size=32)
    chip(img, "ដំណើរការដូចគ្នា", "Same program", xy2, lt, dur * 0.6)


def scene_indent(img, lt, dur):
    ed = ed_geo(12)
    k = ease_io(seg(lt, dur * 0.3, dur * 0.3 + 0.9))
    flat = [ln.lstrip() for ln in BLINK]
    ind = {r: (1 - k) * -(len(BLINK[r]) - len(flat[r])) * ed.cw for r in range(len(BLINK))}
    hl = [(r, 0, 2, AMBER, k * k_at(lt, dur * 0.3 + 0.9)) for r in range(len(BLINK)) if BLINK[r].startswith("  ")]
    editor(img, ed, BLINK, lt, -1.0, shift=ind, hl=hl)
    xy = slot(0, 1)
    c = chip(img, "ការចូលបន្ទាត់", "Indent = 2 spaces", xy, lt, dur * 0.35 + 0.9)
    point(img, xy, c, ed.mid(7, 0, 2), k_at(lt, dur * 0.35 + 0.9))


# ================================================================ 08 Verify (check) vs Upload
def scene_verify(img, lt, dur):
    v = vert()
    if not v:
        ed = Ed(100, 300, 820, 12, 26)
        bar = (100, 190, 920, 280)
    else:
        ed = Ed(60, 400, 960, 12, 28)
        bar = (60, 290, 1020, 380)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(bar, 18, fill=(0, 120, 128, 255))
    paste_alpha(img, lay, (0, 0), k_at(lt, 0.0))
    cy = (bar[1] + bar[3]) / 2
    bv, bu = (bar[0] + 60, cy), (bar[0] + 140, cy)
    tc = dur * 0.3
    press = k_at(lt, tc, 0.2) * (1 - k_at(lt, tc + 0.3, 0.3))
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for (x, y), on in ((bv, True), (bu, False)):
        r = 30 + 4 * press * on
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255 if on else 110))
    d.line(((bv[0] - 13, bv[1]), (bv[0] - 3, bv[1] + 11), (bv[0] + 14, bv[1] - 11)), fill=(0, 110, 120, 255), width=7)
    d.line(((bu[0] - 14, bu[1]), (bu[0] + 12, bu[1])), fill=(0, 110, 120, 140), width=7)
    d.polygon(((bu[0] + 16, bu[1]), (bu[0] + 4, bu[1] - 12), (bu[0] + 4, bu[1] + 12)), fill=(0, 110, 120, 140))
    paste_alpha(img, lay, (0, 0), k_at(lt, 0.0))
    if press > 0:
        g = T.light_layer(img)
        ImageDraw.Draw(g).ellipse((bv[0] - 44, bv[1] - 44, bv[0] + 44, bv[1] + 44), outline=AMBER + (255,), width=6)
        T.bloom(img, g, 10, press)
    if lt < tc:
        st = None
    elif lt < tc + 1.2:
        n = int((lt - tc) / 1.2 * 12)
        st = ("Compiling sketch " + "█" * n, AMBER)
    else:
        st = ("Done compiling.", GREEN)
    editor(img, ed, BLINK, lt, 0.0, status=st)
    ytop = bar[1] - 85
    xyv, xyu = (bv[0] + 40, ytop), (bu[0] + 190, ytop)
    if not v:
        T.part(img, UNO, 1420, 520, 300, lt, 0.2, a=0.45, max_scale=1.0)
        xyn = (1420, 800)
    else:
        T.part(img, UNO, S.W / 2, 1230, 190, lt, 0.2, a=0.45, max_scale=1.0)
        xyn = (S.W / 2, 1390)
    c = chip(img, "ផ្ទៀងផ្ទាត់", "Verify", xyv, lt, tc - 0.4, size=30)
    if c is not None:
        T.arrow(img, (bv[0], ytop + c.height / 2 + 4), (bv[0], bv[1] - 36), k_at(lt, tc - 0.4), AMBER, 3, 12)
    c = chip(img, "បញ្ចូល", "Upload", xyu, lt, tc - 0.1, a=0.6, size=30)
    if c is not None:
        T.arrow(img, (xyu[0] - c.width / 2 - 6, ytop), (bu[0] + 8, bu[1] - 34), 0.6 * k_at(lt, tc - 0.1), MUTED, 3, 12)
    chip(img, "មិនទាន់បញ្ចូលទៅបន្ទះ", "Not uploaded yet", xyn, lt, tc + 1.4, size=32)


# ================================================================ 09 parentheses: inputs, math order, if / for
PAREN_ROWS = [("pinMode(13, OUTPUT);", [(7, 8), (19, 20)], ("ព័ត៌មានចូល", "Inputs")),
              (MATH, [(5, 6), (10, 11), (20, 21), (21, 22)], ("លំដាប់គណនា", "Order of operations")),
              ("if (count > 5) { ... }", [(3, 4), (13, 14)], ("លក្ខខណ្ឌ និងរង្វិលជុំ", "Conditions & loops"))]


def scene_parens(img, lt, dur):
    v = vert()
    ts = [0.3, dur * 0.3, dur * 0.72]
    for i, (code, ps, (kh, en)) in enumerate(PAREN_ROWS):
        if not v:
            ed = Ed(100, 200 + i * 250, 900, 1, 34, status=False)
            xy = (1440, 200 + i * 250 + 50)
        else:
            ed = Ed(60, 300 + i * 370, 960, 1, 34, status=False)
            xy = (S.W / 2, 300 + i * 370 + 190)
        kk = k_at(lt, ts[i] + 0.4)
        editor(img, ed, [code], lt, ts[i], hl=[(0, a0, a1, AMBER, kk) for a0, a1 in ps], title=str(i + 1))
        chip(img, kh, en, xy, lt, ts[i] + 0.4, size=34)
    k = k_at(lt, ts[1] + 1.2)               # evaluation note for the math row
    if k > 0:
        if not v:
            xy = (100 + 28, 200 + 250 + 150)
        else:
            xy = (S.W / 2, 300 + 370 + 260)
        draw_text(img, xy, "100 + 400 = 500  ->  2 * 500 = 1000", mono(28), GREEN, k,
                  anchor="lm" if not v else "mm")
        b = (xy[0] - 6, xy[1] - 22, xy[0] + 610, xy[1] + 22) if not v else (xy[0] - 305, xy[1] - 22, xy[0] + 305,
                                                                            xy[1] + 22)
        T.note(b, "math", k)


# ================================================================ 10-11 comments
def scene_comment(img, lt, dur):
    ed = ed_geo(12)
    t1, t2 = dur * 0.15, dur * 0.55
    kc, ks = k_at(lt, t1), k_at(lt, t2)
    hl = [(1, 2, 14, MUTED, kc), (6, 2, 23, MUTED, kc)]
    dim = {1: 1 - 0.65 * ks, 6: 1 - 0.65 * ks}
    editor(img, ed, BLINK, lt, 0.0, hl=hl, dim=dim)
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "កំណត់ចំណាំ", "Comment //", xy0, lt, t1)
    point(img, xy0, c, ed.mid(1, 2, 4), kc, MUTED)
    c = chip(img, "កុំផាយល័ររំលង", "The compiler skips it", xy1, lt, t2)
    point(img, xy1, c, ed.mid(6, 2, 4), ks, MUTED)


def scene_comment_out(img, lt, dur):
    ed = ed_geo(14)
    t1, t2 = dur * 0.12, dur * 0.5
    lines = BLINK[:9] + ["", ""] + BLINK[9:]
    lines[9 + 2] = "  " + "// "[: int(3 * clamp01((lt - t1) / 0.4))] + "digitalWrite(13, LOW);"
    kb = clamp01((lt - t2) / 0.9)
    blk = ["  /* wait one second", "     to keep the light off */"]
    lines[9] = blk[0][: int(len(blk[0]) * clamp01(kb * 2))]
    lines[10] = blk[1][: int(len(blk[1]) * clamp01(kb * 2 - 1))]
    k1 = k_at(lt, t1 + 0.3)
    hl = [(11, 2, 5, AMBER, k1), (9, 2, 4, CYAN, k_at(lt, t2 + 0.5)), (10, 26, 28, CYAN, k_at(lt, t2 + 1.0))]
    editor(img, ed, lines, lt, -1.0, hl=hl)
    if not vert():
        xy0, xy1 = (1400, 700), (1400, 420)
    else:
        xy0, xy1 = (S.W / 2, 1230), (S.W / 2, 1360)
    c = chip(img, "បិទកូដមួយបន្ទាត់", "Commenting out", xy0, lt, t1 + 0.3)
    point(img, xy0, c, ed.mid(11, 2, 5), k1)
    c = chip(img, "កំណត់ចំណាំច្រើនបន្ទាត់", "Block comment /* */", xy1, lt, t2 + 0.5)
    if not vert():
        point(img, xy1, c, ed.mid(9, 2, 4), k_at(lt, t2 + 0.5), CYAN)


# ================================================================ 12-13 semicolons
def scene_semicolon(img, lt, dur):
    ed = ed_geo(12)
    semis = [r for r, ln in enumerate(BLINK) if ln.endswith(";")]
    step = max(0.35, (dur * 0.5) / len(semis))
    hl = []
    for i, r in enumerate(semis):
        c = len(BLINK[r]) - 1
        hl.append((r, c, c + 1, AMBER, k_at(lt, 0.4 + i * step, 0.3)))
    ks = k_at(lt, dur * 0.55)
    hl.append((7, 2, len(BLINK[7]), CYAN, ks))
    editor(img, ed, BLINK, lt, 0.0, hl=hl)
    xy0, xy1, xy2 = slot(0, 3), slot(1, 3), slot(2, 3)
    c = chip(img, "សញ្ញាចុចក្បៀស", "Semicolon ;", xy0, lt, 0.5)
    point(img, xy0, c, ed.mid(2, 21, 22), k_at(lt, 0.5))
    c = chip(img, "ឃ្លាបញ្ជា", "Statement", xy1, lt, dur * 0.55)
    point(img, xy1, c, ed.mid(7, 14, 20), ks, CYAN)
    chip(img, "ប្រយោគបញ្ចប់ដោយ ។", "A statement ends with ;", xy2, lt, dur * 0.75, size=32)


def scene_semi_error(img, lt, dur):
    ed = ed_geo(12)
    tf, tb, to = dur * 0.35, dur * 0.55, dur * 0.8
    if lt < tf:
        lines = BLINK[:8] + ["  " + ERR_LINE, BLINK[10], "}", ""]
        editor(img, ed, lines, lt, -1.0, err=8, status=(ERR_MSG, RED) if lt > 0.5 else None,
               hl=[(8, 13, 14, RED, k_at(lt, 0.3))])
    else:
        st = ("Done compiling.", GREEN)
        hl = [(8, 13, 14, GREEN, 1 - k_at(lt, tf + 0.8)), (3, 0, 1, CYAN, k_at(lt, tb)),
              (11, 0, 1, CYAN, k_at(lt, tb))]
        editor(img, ed, BLINK, lt, -1.0, status=st, hl=hl)
    xy0, xy1 = slot(0, 2), slot(1, 2)
    c = chip(img, "គ្មាន ; ក្រោយ }", "No ; after }", xy0, lt, tb)
    point(img, xy0, c, ed.mid(3, 0, 1), k_at(lt, tb), CYAN)
    chip(img, "មួយបន្ទាត់ មួយឃ្លា", "One statement per line", xy1, lt, to)


# ================================================================ 14 sequence: one statement at a time
SEQ = [2, 7, 8, 9, 10]


def seq_row(lt):
    i = int(max(0.0, lt - 0.6) / 0.6)
    return SEQ[0] if i == 0 else SEQ[1 + (i - 1) % 4]


def scene_sequence(img, lt, dur):
    ed = ed_geo(12)
    r = seq_row(lt)
    editor(img, ed, BLINK, lt, 0.0, active=r if lt > 0.6 else None)
    if lt > 0.6:                     # play-head triangle
        x, y = ed.xy(r, 0)
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).polygon(((ed.box[0] - 30, y + 2), (ed.box[0] - 30, y + ed.lh - 14),
                                     (ed.box[0] - 8, y + ed.lh / 2 - 6)), fill=AMBER + (255,))
        paste_alpha(img, lay, (0, 0), k_at(lt, 0.6))
    if not vert():
        T.part(img, UNO, 1400, 470, 280, lt, 0.2, max_scale=1.0)
        xy = (1400, 760)
    else:
        xy = slot(1, 2)
    chip(img, "ម្តងមួយ ពីលើចុះក្រោម", "One at a time, top to bottom", xy, lt, 1.0, size=34)


# ================================================================ 15-16 flowcharts
def flowchart(img, nodes, box, lt, active=None, delay=0.0, a=1.0, loop_to=None, size=34, gap=36, glow_col=AMBER):
    """Vertical flowchart: node 0 is an oval (start), the rest boxes; loop arrow from the last box to `loop_to`."""
    x0, y0, x1, y1 = box
    n = len(nodes)
    bh = min((y1 - y0 - gap * (n - 1)) / n, 130)
    rects = [(x0, y0 + i * (bh + gap), x1, y0 + i * (bh + gap) + bh) for i in range(n)]
    for i, (kh, en) in enumerate(nodes):
        k = a * k_at(lt, delay + i * 0.25, 0.4)
        if k <= 0:
            continue
        r = rects[i]
        on = i == active
        col = glow_col if on else (GREEN if i == 0 else CYAN)
        if i == 0:
            lay = T.light_layer(img)
            ImageDraw.Draw(lay).ellipse(r, fill=(12, 24, 28, 235), outline=col + (255,), width=3)
            paste_alpha(img, lay, (0, 0), k)
            draw_text(img, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 - size * 0.3), kh, font(size), WHITE, k, anchor="mm")
            draw_text(img, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 + size * 0.6), en, font(int(size * 0.6), "Medium"),
                      MUTED, k, anchor="mm")
        else:
            T.block(img, r, kh, en, k, col, glow=1.2 if on else 0.0, size=size)
        if i > 0:
            p = rects[i - 1]
            T.arrow(img, ((p[0] + p[2]) / 2, p[3] + 4), ((r[0] + r[2]) / 2, r[1] - 4), k, MUTED, 3, 12)
    if loop_to is not None:
        k = a * k_at(lt, delay + n * 0.25, 0.4)
        if k > 0:
            l, f = rects[-1], rects[loop_to]
            if l is f:
                _self_loop(img, l, k)
            else:
                xr = l[2] + 44
                lay = T.light_layer(img)
                ImageDraw.Draw(lay).line(((l[2] + 4, (l[1] + l[3]) / 2), (xr, (l[1] + l[3]) / 2),
                                          (xr, (f[1] + f[3]) / 2)), fill=AMBER + (255,), width=4, joint="curve")
                paste_alpha(img, lay, (0, 0), k)
                T.arrow(img, (xr, (f[1] + f[3]) / 2), (f[2] + 6, (f[1] + f[3]) / 2), k, AMBER, 4, 14)
    T.note((x0, y0, x1 + 50, rects[-1][3]), "flow", a)
    return rects


def scene_flowchart(img, lt, dur):
    v = vert()
    box = (560, 200, 1100, 880) if not v else (250, 320, 830, 1000)
    flowchart(img, FLOW, box, lt, delay=0.2, loop_to=2, size=40)
    tl = dur * 0.5
    if not v:
        lx, ly = 1520, 380
        sh = [(lx - 230, ly - 40, lx - 130, ly + 40), (lx - 230, ly + 160, lx - 130, ly + 240)]
        cxy = [(lx + 120, ly), (lx + 120, ly + 200)]
    else:
        lx, ly = S.W / 2, 1150
        sh = [(lx - 330, ly - 40, lx - 230, ly + 40), (lx - 330, ly + 140, lx - 230, ly + 220)]
        cxy = [(lx + 60, ly), (lx + 60, ly + 180)]
    for i, (s, xy, (kh, en)) in enumerate(zip(sh, cxy, [("ចំណុចចាប់ផ្តើម", "Start"), ("សកម្មភាព", "Action")])):
        k = k_at(lt, tl + i * 0.6)
        if k <= 0:
            continue
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        (d.ellipse if i == 0 else d.rounded_rectangle)(s, outline=(GREEN if i == 0 else CYAN) + (255,), width=4,
                                                       **({} if i == 0 else {"radius": 10}))
        paste_alpha(img, lay, (0, 0), k)
        chip(img, kh, en, xy, lt, tl + i * 0.6, size=32)
    T.title_chip(img, "គំនូសតាងលំហូរ", "Flowchart", lt)


def flow_blink_geo():
    if not vert():
        return dict(flow=(150, 175, 690, 930), mon=(800, 175, 1840, 930))
    return dict(flow=(220, 300, 820, 860), mon=(40, 910, 1040, 1405))


@functools.lru_cache(maxsize=4)
def screen(name):
    """Whole Tinkercad page recording of the same sketch (lab/tc_screen.py)."""
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")


def scene_flow_blink(img, lt, dur):
    g = flow_blink_geo()
    st = lt - SIM_T0
    active = 0 if lt < 0.6 else (1 if st < 0 else flow_step(st))
    flowchart(img, FLOW_BLINK, g["flow"], lt, active=active, delay=0.0, loop_to=2,
              size=30 if not vert() else 28, gap=30 if not vert() else 22)
    fr = clip_frame(max(0.0, st)) if st > 0 else clip_frame(0.0).point(lambda p: p * 0.55)
    scr = screen("blink")
    a = TS.establish(img, lt, scr, max(0.0, st), g["mon"], fr, scr.board_target(), t_zoom=SIM_T0 + 1.2, delay=0.3)
    T.monitor(img, g["mon"], fr, lt, a=a, delay=0.2)


def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        box = (660, 200, 1260, 760) if not v else (250, 320, 830, 960)
        sub = Image.new("RGBA", img.size, (0, 0, 0, 0))
        flowchart(sub, FLOW, box, 9.0, size=36)
        paste_alpha(img, sub, (0, 0), a * ease_out(seg(lt, 0.0, 0.5)))
        if a > 0.05:
            xy = (S.W / 2, 850) if not v else (S.W / 2, 1150)
            chip(img, "គូរមុន សរសេរកូដក្រោយ", "Draw it first, then code", xy, lt, 0.4, a, size=38)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "title": scene_title, "grammar": scene_grammar, "blink": scene_blink,
          "function": scene_function, "auto_call": scene_auto_call, "whitespace": scene_whitespace,
          "indent": scene_indent, "verify": scene_verify, "parens": scene_parens, "comment": scene_comment,
          "comment_out": scene_comment_out, "semicolon": scene_semicolon, "semi_error": scene_semi_error,
          "sequence": scene_sequence, "flowchart": scene_flowchart, "flow_blink": scene_flow_blink,
          "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
