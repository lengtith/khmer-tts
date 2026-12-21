"""Programming lesson 10: loops (Seksaa Tech), motion style 4 `lab`. fn(img, lt, dur).

while / for / do-while / break / continue. Real Tinkercad clip assets/sim/loops.mp4: the Serial Monitor running
loops.ino (each loop in turn, then a never-ending while). SEG = clip time window of each block (measured).
"""
import functools, pathlib, re, subprocess, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "prog_math"),
                str(D.parent / "prog_if"), str(D.parent / "microcontroller"), str(D.parent / "lab"),
                str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
import tc_screen as TS  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import mc_scenes as M  # noqa: E402
from ps_scenes import Ed, editor, chip, mark, k_at, mono, ed_geo  # noqa: E402
from pv_scenes import panel  # noqa: E402
from pm_scenes import eq_row  # noqa: E402
from pf_scenes import diamond, box, label  # noqa: E402

A = D / "assets"
CLIP, CLIP_LEN, CLIP_FPS = A / "sim" / "loops.mp4", 24.0, 15
SEG = {"while": (2.8, 5.8), "for": (6.0, 8.3), "do": (8.6, 9.7), "break": (9.8, 11.5), "continue": (11.8, 13.6),
       "forever": (14.6, 17.0)}
PRINTS = {"while": 3, "for": 3, "do": 1, "break": 2, "continue": 4}
TRACE = [(0, True), (1, True), (2, True), (3, False)]

HELLO = '    Serial.println("Hello world");'
WHILE0 = ["int i = 0;", "", "void setup()", "{", "  Serial.begin(9600);", "  while (i < 3) {", HELLO, "  }", "}"]
WHILE1 = ["int i = 0;", "", "void setup()", "{", "  Serial.begin(9600);", "  while (i < 3) {", HELLO, "    i = i + 1;",
          "  }", '  Serial.println("done");', "}"]
FOR_HDR = "for (i = 0; i < 3; i++) {"
FOR_PARTS = [(FOR_HDR.find("i = 0"), FOR_HDR.find("i = 0") + 5, "តម្លៃដំបូង · ម្តង", "Start value · once"),
             (FOR_HDR.find("i < 3"), FOR_HDR.find("i < 3") + 5, "លក្ខខណ្ឌ", "Condition"),
             (FOR_HDR.find("i++"), FOR_HDR.find("i++") + 3, "បង្កើន · ក្រោយជុំនីមួយៗ", "Step · after each pass")]
FOR_CODE = ["int i;", "", "void setup()", "{", "  Serial.begin(9600);", "  " + FOR_HDR, HELLO, "  }",
            '  Serial.println("done");', "}"]
DO_CODE = ["int i = 0;", "", "  do {", HELLO, "  } while (i != 0);", '  Serial.println("done");']
BREAK_CODE = ["  while (i < 3) {", "    if (a == 2) {", "      break;", "    }", HELLO, "    a++;", "    i++;", "  }"]
CONT_CODE = ["  while (i < 3) {", HELLO, "    a++;", "    if (a == 2) {", "      continue;", "    }", "    i++;", "  }"]

GROUP_OF = {"while": "wh", "while_cond": "wh", "for": "for", "for_parts": "for"}
HARD_CUT_INTO = set()


def vert():
    return S.H > S.W


def end_lines():
    return M.end_lines()


# ---------------------------------------------------------------- Serial Monitor clip
@functools.lru_cache(maxsize=1)
def _clip_dir():
    out = D / "out" / "cache" / "loops"
    if not out.exists() or len(list(out.glob("*.jpg"))) < int(CLIP_LEN * CLIP_FPS) - 2:
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CLIP), "-vf", f"fps={CLIP_FPS}", "-q:v", "2",
                        str(out / "%04d.jpg")], check=True)
    return out


@functools.lru_cache(maxsize=96)
def _frame(n):
    fr = Image.open(_clip_dir() / f"{n:04d}.jpg").convert("RGB").crop((0, 0, 260, 216))
    return fr.resize((int(fr.width * 2.4), int(fr.height * 2.4)), Image.LANCZOS)


def clip_frame(t):
    return _frame(min(int(CLIP_LEN * CLIP_FPS) - 1, int(max(0.0, t) * CLIP_FPS)) + 1)


def mon_box():
    return (1200, 190, 1860, 760) if not vert() else (190, 920, 890, 1430)


def monitor(img, lt, key, start=0.4, zoom=None):
    """zoom=t: open on the whole Tinkercad page, zoom onto the Serial Monitor at scene time t."""
    a, b = SEG[key]
    t = min(a + max(0.0, lt - start), b)
    fr = clip_frame(t)
    al = 1.0
    if zoom is not None:
        scr = screen("loops")
        al = TS.establish(img, lt, scr, t, mon_box(), fr, scr.monitor_target(130, 108, 4, -2), t_zoom=zoom)
    T.monitor(img, mon_box(), fr, lt, a=al, delay=0.2)

@functools.lru_cache(maxsize=4)
def screen(name):
    """Whole Tinkercad page recording of the same sketch (lab/tc_screen.py)."""
    return TS.Screen(A / "sim" / f"{name}_screen.mp4")



def left_ed(rows, size=None):
    if not vert():
        return Ed(60, 190, 1080, rows, size or 28, status=False)
    return Ed(60, 290, 960, rows, size or 28, status=False)


# ================================================================ 00 hook
def scene_hook(img, lt, dur):
    v = vert()
    ed = Ed(100, 220, 1100, 3, 34, status=False) if not v else Ed(60, 320, 960, 3, 30, status=False)
    rows = [HELLO.strip() if lt > 0.3 + i * 0.5 else "" for i in range(3)]
    editor(img, ed, rows, lt, 0.0, title="setup()")
    k = k_at(lt, dur * 0.45)
    if k > 0:
        n = int(3 + (997 * ease_io(seg(lt, dur * 0.45, dur * 0.8))))
        xy = (1500, 330) if not v else (S.W / 2, 760)
        draw_text(img, xy, f"× {n}", mono(110 if not v else 96), AMBER, k, anchor="mm")
        T.note((xy[0] - 220, xy[1] - 70, xy[0] + 220, xy[1] + 70), "count", k)
    chip(img, "រង្វិលជុំ", "Loops", (1500, 560) if not v else (S.W / 2, 960), lt, dur * 0.7, size=44)


# ================================================================ 01 not the loop() function
def scene_not_loop_fn(img, lt, dur):
    v = vert()
    items = [("void loop() { ... }", "អនុគមន៍ loop របស់អាឌុយណូ", "Arduino's loop() function", MUTED),
             ("while · for · do", "រង្វិលជុំក្នុងកូដ", "Loop statements", AMBER)]
    for i, (code, kh, en, col) in enumerate(items):
        t = 0.3 + i * dur * 0.35
        k = k_at(lt, t)
        if not v:
            b = (180 + i * 820, 330, 180 + i * 820 + 740, 500)
            xy = ((b[0] + b[2]) / 2, 600)
        else:
            b = (90, 360 + i * 460, 990, 360 + i * 460 + 170)
            xy = (S.W / 2, b[3] + 90)
        panel(img, b, k, col)
        draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), code, mono(54 if not v else 52), WHITE, k, anchor="mm")
        T.note(b, code, k)
        chip(img, kh, en, xy, lt, t + 0.3, size=34)
    if not v:
        draw_text(img, (S.W / 2, 415), "≠", mono(90), RED, k_at(lt, dur * 0.35), anchor="mm")


# ================================================================ 02-03 while
def scene_while(img, lt, dur):
    ed = ed_geo(9)
    t1, t2 = dur * 0.2, dur * 0.55
    editor(img, ed, WHILE0, lt, 0.0, hl=[(0, 0, 10, CYAN, k_at(lt, t1)), (5, 2, 15, AMBER, k_at(lt, t2))], title="loop.ino")
    v = vert()
    xy0, xy1 = ((1420, 330), (1420, 540)) if not v else ((S.W / 2, 1020), (S.W / 2, 1150))
    chip(img, "អថេររាប់ · i = 0", "Counter · i = 0", xy0, lt, t1, size=34)
    chip(img, "while (លក្ខខណ្ឌ)", "while (condition)", xy1, lt, t2, size=34)


def scene_while_cond(img, lt, dur):
    ed = ed_geo(9)
    k = k_at(lt, 0.3)
    editor(img, ed, WHILE0, lt, -1.0, hl=[(5, 8, 15, AMBER, 1.0), (6, 4, 33, CYAN, k)], title="loop.ino")
    v = vert()
    xy = (1420, 450) if not v else (S.W / 2, 1080)
    chip(img, "ម្តងហើយម្តងទៀត ដរាបណាពិត", "Again and again while true", xy, lt, 0.4, size=34)


# ================================================================ 04 forever (sim)
def scene_forever(img, lt, dur):
    ed = left_ed(9, 26)
    editor(img, ed, WHILE0, lt, 0.0, hl=[(5, 8, 15, RED, k_at(lt, 0.4))], title="loop.ino")
    monitor(img, lt, "forever", zoom=1.6)
    v = vert()
    xy = (570, 760) if not v else (S.W / 2, 860)
    if not v:
        chip(img, "i នៅតែ 0 · មិនចេះឈប់", "i stays 0 · never stops", xy, lt, dur * 0.35, size=34)
    T.title_chip(img, "រង្វិលជុំគ្មានទីបញ្ចប់", "Infinite loop", lt)


# ================================================================ 05 increment (sim)
def scene_increment(img, lt, dur):
    ed = left_ed(11, 26)
    editor(img, ed, WHILE1, lt, 0.0, hl=[(7, 4, 14, GREEN, k_at(lt, 0.4)), (9, 2, 25, CYAN, k_at(lt, dur * 0.6))],
           title="loop.ino")
    monitor(img, lt, "while", start=dur * 0.3)


# ================================================================ 06 trace
def scene_trace(img, lt, dur):
    v = vert()
    x0, x1 = (300, 1620) if not v else (60, 1020)
    step = max(0.7, dur * 0.8 / len(TRACE))
    for r, (i, ok) in enumerate(TRACE):
        t = 0.3 + r * step
        y0 = (200 + r * 160) if not v else (320 + r * 200)
        right = "print Hello world" if ok else "exit loop"
        eq_row(img, (x0, y0, x1, y0 + 120), f"i = {i}:  {i} < 3", right, lt, t, ok=ok, size=40 if not v else 32,
               col=GREEN if ok else RED)
    xy = (S.W / 2, 890) if not v else (S.W / 2, 1200)
    chip(img, "បោះពុម្ពបីដង", "Printed three times", xy, lt, 0.3 + 3.5 * step, size=34)


# ================================================================ 07 flowchart
def scene_flowchart(img, lt, dur):
    v = vert()
    cx = 760 if not v else 420
    ys = [230, 360, 540, 760] if not v else [340, 480, 680, 920]
    kk = [k_at(lt, 0.2 + i * 0.3) for i in range(5)]
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).ellipse((cx - 130, ys[0] - 40, cx + 130, ys[0] + 40), fill=(12, 24, 28, 235),
                                outline=GREEN + (255,), width=3)
    paste_alpha(img, lay, (0, 0), kk[0])
    draw_text(img, (cx, ys[0]), "ចាប់ផ្តើម", font(30), WHITE, kk[0], anchor="mm")
    T.note((cx - 130, ys[0] - 40, cx + 130, ys[0] + 40), "start", kk[0])
    box(img, (cx - 140, ys[1] - 40, cx + 140, ys[1] + 40), "i = 0", kk[1])
    ph = (lt * 0.8) % 2.0
    in_loop = lt < dur * 0.75
    diamond(img, cx, ys[2], 330, 150, "i < 3 ?", kk[2], glow=1.0 if (in_loop and ph < 1.0) else 0.0)
    bw = 230 if not v else 210
    box(img, (cx - bw, ys[3] - 60, cx + bw, ys[3] + 60), "print · i = i + 1", kk[3], CYAN, size=28,
        glow=1.0 if (in_loop and ph >= 1.0) else 0.0)
    for a_, b_ in ((ys[0] + 40, ys[1] - 40), (ys[1] + 40, ys[2] - 75), (ys[2] + 75, ys[3] - 60)):
        T.arrow(img, (cx, a_ + 4), (cx, b_ - 4), kk[1], MUTED, 3, 12)
    label(img, (cx + 36, ys[2] + 100), "ពិត", kk[3], GREEN, 26)
    # back edge: box left -> up -> diamond left
    k = kk[4]
    if k > 0:
        xl = cx - bw - 50
        lay = T.light_layer(img)
        ImageDraw.Draw(lay).line(((cx - bw - 4, ys[3]), (xl, ys[3]), (xl, ys[2])), fill=AMBER + (255,), width=4)
        paste_alpha(img, lay, (0, 0), k)
        T.arrow(img, (xl, ys[2]), (cx - 169, ys[2]), k, AMBER, 4, 14)
        rx = cx + 165
        T.arrow(img, (rx + 4, ys[2]), (rx + 130, ys[2]), k, MUTED, 3, 12)
        label(img, (rx + 66, ys[2] - 24), "មិនពិត", k, RED, 24)
        box(img, (rx + 134, ys[2] - 40, rx + 134 + 220, ys[2] + 40), '"done"', k, GREEN, size=28,
            glow=0.0 if in_loop else 1.0)
    T.title_chip(img, "គំនូសតាងលំហូរ", "Flowchart · while", lt)


# ================================================================ 08-09 for
def _for_line(img, lt, parts_k, enter):
    v = vert()
    size = 64 if not v else 44
    f = mono(size)
    w = f.getlength(FOR_HDR)
    x = S.W / 2 - w / 2
    y = 330 if not v else 520
    b = (x - 30, y - 70, x + w + 30, y + 70)
    k = k_at(lt, enter)
    panel(img, b, k, (70, 96, 104), fill=(8, 13, 16, 242), r=16, w=2)
    cw = f.getlength("M")
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    for (c0, c1, _kh, _en), pk, col in zip(FOR_PARTS, parts_k, (CYAN, AMBER, GREEN)):
        if pk > 0:
            d.rounded_rectangle((x + c0 * cw - 6, y - size * 0.62, x + c1 * cw + 6, y + size * 0.62), 10,
                                fill=tuple(col) + (int(70 * pk),), outline=tuple(col) + (int(255 * pk),), width=3)
    paste_alpha(img, lay, (0, 0), k)
    draw_text(img, (x, y), FOR_HDR, f, WHITE, k, anchor="lm")
    T.note(b, "forhdr", k)
    return x, y, cw


def scene_for(img, lt, dur):
    x, y, cw = _for_line(img, lt, (0, 0, 0), 0.2)
    k = k_at(lt, dur * 0.45)
    if k > 0:
        for c in (FOR_HDR.find(";"), FOR_HDR.rfind(";")):
            draw_text(img, (x + c * cw + cw / 2, y + 90), "↑", mono(40), AMBER, k, anchor="mm")
    chip(img, "បីផ្នែក ខណ្ឌដោយ ;", "Three parts, split by ;", (S.W / 2, y + 230), lt, dur * 0.45, size=36)
    T.title_chip(img, "រង្វិលជុំ for", "for loop", lt)


def scene_for_parts(img, lt, dur):
    v = vert()
    ts = [dur * (0.05 + 0.3 * i) for i in range(3)]
    ks = [k_at(lt, t) for t in ts]
    x, y, cw = _for_line(img, lt, ks, -1.0)
    for i, ((c0, c1, kh, en), t) in enumerate(zip(FOR_PARTS, ts)):
        if not v:
            xy = (x + (c0 + c1) / 2 * cw, y + 170 + (i % 2) * 140)
        else:
            xy = (S.W / 2, y + 170 + i * 130)
        chip(img, kh, en, xy, lt, t, size=32)
    T.title_chip(img, "រង្វិលជុំ for", "for loop", lt)


def scene_for_run(img, lt, dur):
    ed = left_ed(10, 26)
    editor(img, ed, FOR_CODE, lt, 0.0, hl=[(5, 2, 2 + len(FOR_HDR) - 2, AMBER, k_at(lt, 0.3))], title="loop.ino")
    monitor(img, lt, "for")


# ================================================================ 11 do while
def scene_do_while(img, lt, dur):
    ed = left_ed(6, 30)
    editor(img, ed, DO_CODE, lt, 0.0, hl=[(2, 2, 6, CYAN, k_at(lt, 0.3)), (4, 4, 19, AMBER, k_at(lt, dur * 0.35))],
           title="loop.ino")
    monitor(img, lt, "do", start=dur * 0.45)
    v = vert()
    xy = (570, 640) if not v else (S.W / 2, 700)
    chip(img, "យ៉ាងហោចណាស់ម្តង", "Runs at least once", xy, lt, dur * 0.55, size=36)
    T.title_chip(img, "រង្វិលជុំ do-while", "do-while loop", lt)


# ================================================================ 12-13 break, continue
def _jump(img, lt, dur, code, rows_hl, key, kh, en, tkh, ten):
    ed = left_ed(len(code), 28)
    editor(img, ed, code, lt, 0.0, hl=[(r, c0, c1, AMBER, k_at(lt, 0.3)) for r, c0, c1 in rows_hl], title="loop.ino")
    monitor(img, lt, key, start=dur * 0.3)
    v = vert()
    xy = (570, 760) if not v else (S.W / 2, 860)
    if not v:
        chip(img, kh, en, xy, lt, dur * 0.6, size=36)
    T.title_chip(img, tkh, ten, lt)


def scene_break(img, lt, dur):
    _jump(img, lt, dur, BREAK_CODE, [(1, 4, 17), (2, 6, 12)], "break", "បោះពុម្ពតែពីរដង", "Printed only twice",
          "ចេញពីរង្វិលជុំ", "break")


def scene_continue(img, lt, dur):
    _jump(img, lt, dur, CONT_CODE, [(3, 4, 17), (4, 6, 15)], "continue", "បោះពុម្ពបួនដង", "Printed four times",
          "លោតទៅខាងលើ", "continue")


# ================================================================ 14 outro
def scene_outro(img, lt, dur):
    v = vert()
    t_end = dur * 0.5
    if lt < t_end + 0.6:
        a = 1 - ease_io(seg(lt, t_end, t_end + 0.6))
        for i, w in enumerate(("while", "for", "do-while")):
            k = k_at(lt, 0.1 + i * 0.25) * a
            b = (260 + i * 480, 400, 260 + i * 480 + 420, 560) if not v else (190, 480 + i * 240, 890, 480 + i * 240 + 180)
            panel(img, b, k, CYAN)
            draw_text(img, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), w, mono(64), WHITE, k, anchor="mm")
            T.note(b, "o" + w, k)
    if lt > t_end:
        sub = T.background(lt)
        M.scene_end(sub, lt - t_end, dur - t_end)
        paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))


SCENES = {"hook": scene_hook, "not_loop_fn": scene_not_loop_fn, "while": scene_while, "while_cond": scene_while_cond,
          "forever": scene_forever, "increment": scene_increment, "trace": scene_trace, "flowchart": scene_flowchart,
          "for": scene_for, "for_parts": scene_for_parts, "for_run": scene_for_run, "do_while": scene_do_while,
          "break": scene_break, "continue": scene_continue, "outro": scene_outro}
OWN_KEYWORDS = set(SCENES)
ON_SCREEN = sorted(s for s in set(re.findall(r'"([^"\n]*[ក-៿][^"\n]*)"', pathlib.Path(__file__).read_text()))
                   if "[" not in s)
