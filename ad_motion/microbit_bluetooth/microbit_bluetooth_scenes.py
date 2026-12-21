"""micro:bit built-in Bluetooth lesson scenes (Electronics & Robotics series), motion style 4 `lab`. fn(img, lt, dur), 16:9.

Everything is code-drawn on the lab workbench except the real micro:bit (back, BLE antenna) photo, the HC-05 photo and the
kit motor icon (assets/SOURCES.txt). Our own drawings: the micro:bit FRONT (5x5 LED screen, buttons A/B, edge connector),
a MakeCode-style editor (simulator, toolbox, block workspace, Extensions dialog, Project Settings page) with blocks drawn
in the MakeCode block shapes/colours, and generic BLE-UART phone screens labelled "Bluefruit Connect" as text only (no app
logo, no screenshots). Phones / radio arcs / L298N / ticks are reused from hc05_bluetooth/hc05_scenes.py.
Timing: cue(scene, phrase, dur) = when Dara says the phrase (the test checks every phrase is in that line's vo).
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "hc05_bluetooth"), str(D.parent / "arduino_uno"), str(D.parent / "lab"),
                str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, paste_alpha, draw_text, text_w  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import au_scenes as AU  # noqa: E402
from au_scenes import chip_at, heading, caption, mono, place, draw_uno  # noqa: E402
import hc05_scenes as HC  # noqa: E402  (helpers only: phone, radio, mark, token, l298n, wire, bt_logo)

A = D / "assets"
MB_BACK = A / "microbit.png"        # 474x381, BACK of a micro:bit V2 (printed BLE ANTENNA label)
MB_ANT = (70, 82)                    # BLE antenna zig-zag on microbit.png (source px)
HC05 = A / "hc05_6pin.png"           # 1774x887
MOTOR_PNG = A / "DC-Motor_crop.png"  # 276x242

LINES = json.loads((D / "script.json").read_text())
VO = {l["scene"]: l["vo"] for l in LINES}
BRIEF = json.loads((D / "brief.json").read_text())
LEAD, PAD = 0.5, 0.7
END_HOLD = 5.0                       # end card holds after the last line (render adds it to the last scene)
DARK = (34, 38, 46)                  # text on the light editor
BT = (0, 130, 251)                   # MakeCode-style category colours (our drawing)
BLK = {"basic": (30, 144, 255), "input": (212, 0, 212), "bt": BT, "logic": (0, 164, 166), "var": (220, 20, 60),
       "music": (230, 48, 34), "led": (92, 45, 145), "radio": (227, 0, 140), "loops": (0, 170, 0), "math": (148, 0, 211)}


def cue(scene, phrase, dur):
    """Seconds into the scene when the phrase starts (characters spread evenly over the spoken part)."""
    text = VO[scene]
    lead = LEAD if scene == LINES[0]["scene"] else 0.0
    speak = dur - (END_HOLD if scene == LINES[-1]["scene"] else 0.0)
    return lead + (speak - lead - PAD) * text.index(phrase) / len(text)


def label(img, xy, text, size=30, col=WHITE, a=1.0, anchor="mm", weight="Medium", note=True):
    if a <= 0:
        return
    f = font(size, weight)
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    if note:
        w = text_w(text, f)
        x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
        T.note((x, xy[1] - size * 0.6, x + w, xy[1] + size * 0.6), "lbl:" + text, a)


def layer_draw(img, fn, a=1.0, blur=0):
    lay = T.light_layer(img)
    fn(ImageDraw.Draw(lay))
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    paste_alpha(img, lay, (0, 0), a)


def cursor(img, xy, a=1.0, click=0.0):
    """Mouse pointer; click in 0..1 draws an expanding ring at the tip."""
    if a <= 0:
        return
    x, y = xy
    if 0 < click < 1:
        r = 14 + 30 * click
        layer_draw(img, lambda d: d.ellipse((x - r, y - r, x + r, y + r), outline=AMBER + (int(230 * (1 - click)),),
                                            width=4), a)
    pts = [(x, y), (x, y + 38), (x + 10, y + 29), (x + 17, y + 44), (x + 24, y + 41), (x + 17, y + 26), (x + 30, y + 26)]
    layer_draw(img, lambda d: d.polygon(pts, fill=(255, 255, 255, 255), outline=(20, 20, 20, 255)), a)


def click_k(lt, t):
    return clamp01((lt - t) / 0.5) if t <= lt < t + 0.5 else 0.0


# ================================================================ micro:bit front (our drawing)
ICONS = {   # 5x5, rows top -> bottom, MakeCode IconNames / ArrowNames
    "Heart": ".#.#.|#####|#####|.###.|..#..",
    "Yes": ".....|....#|...#.|#.#..|.#...",
    "No": "#...#|.#.#.|..#..|.#.#.|#...#",
    "North": "..#..|.###.|#.#.#|..#..|..#..",
    "South": "..#..|..#..|#.#.#|.###.|..#..",
    "Clear": ".....|.....|.....|.....|.....",
}
# front edge connector, left -> right (big pads 0, 1, 2, 3V, GND; small strips in between)
EDGE = ["3", "0", "4", "5", "6", "7", "1", "8", "9", "10", "11", "12", "2", "13", "14", "15", "16",
        "3V", "3V", "3V", "19", "20", "GND", "GND", "GND"]
BIG = {1, 6, 12, 18, 23}


def grid(name):
    return [[c == "#" for c in row] for row in ICONS[name].split("|")]


def edge_slots(cx, w):
    """(x0, x1) of every edge strip for a board of width w centred on cx."""
    units = [3 if i in BIG else 1 for i in range(len(EDGE))]
    span = w * 0.94
    u = span / sum(units)
    x, out = cx - span / 2, []
    for n in units:
        out.append((x + u * 0.12, x + n * u - u * 0.12))
        x += n * u
    return out


def mb_front(img, cx, cy, h, icon="Clear", a=1.0, led_k=1.0, press=None, pin_labels=False):
    """micro:bit front at height h: LED screen showing `icon`, buttons A/B, edge connector. -> geometry dict."""
    w = h * 1.24
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    ey = y1 - h * 0.17
    slots = edge_slots(cx, w)
    p = h * 0.105
    gx, gy = cx, cy - h * 0.1
    ax, bx, by = cx - w * 0.36, cx + w * 0.36, cy - h * 0.1
    geo = {"A": (ax, by), "B": (bx, by), "leds": (gx, gy), "pins": {}, "box": (x0, y0, x1, y1)}
    for i, (sx0, sx1) in enumerate(slots):
        key = "P" + EDGE[i] if EDGE[i].isdigit() else EDGE[i]
        if key not in geo["pins"] or i in BIG:
            geo["pins"][key] = ((sx0 + sx1) / 2, y1)
    if a <= 0:
        return geo
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + 10, y0 + 24, x1 + 10, y1 + 28), h * 0.07, fill=(0, 0, 0, 170)),
               a, blur=16)

    def body(d):
        d.rounded_rectangle((x0, y0, x1, y1), h * 0.07, fill=(26, 27, 32, 255), outline=(78, 80, 90, 255), width=3)
        for i, (sx0, sx1) in enumerate(slots):
            top = ey - (h * 0.035 if i in BIG else 0)
            d.rectangle((sx0, top, sx1, y1 - 2), fill=(212, 172, 62, 255))
            if i in BIG:
                r = (sx1 - sx0) * 0.3
                mx = (sx0 + sx1) / 2
                d.ellipse((mx - r, top + h * 0.03, mx + r, top + h * 0.03 + 2 * r), fill=(26, 27, 32, 255),
                          outline=(240, 205, 100, 255), width=2)
        for bxx in (ax, bx):
            s = h * 0.085
            d.rounded_rectangle((bxx - s, by - s, bxx + s, by + s), 6, fill=(58, 60, 68, 255))
            d.ellipse((bxx - s * 0.6, by - s * 0.6, bxx + s * 0.6, by + s * 0.6), fill=(14, 14, 16, 255))
        for r in range(5):
            for c in range(5):
                lx, ly = gx + (c - 2) * p, gy + (r - 2) * p
                d.rectangle((lx - p * 0.13, ly - p * 0.24, lx + p * 0.13, ly + p * 0.24), fill=(70, 46, 46, 255))
    layer_draw(img, body, a)
    fs = max(14, int(h * 0.075))
    draw_text(img, (ax, by - h * 0.15), "A", font(fs, "Medium"), WHITE, a, anchor="mm")
    draw_text(img, (bx, by - h * 0.15), "B", font(fs, "Medium"), WHITE, a, anchor="mm")
    g = grid(icon)
    k = led_k * a
    if k > 0 and any(any(r) for r in g):
        def leds(d):
            for r in range(5):
                for c in range(5):
                    if g[r][c]:
                        lx, ly = gx + (c - 2) * p, gy + (r - 2) * p
                        d.rectangle((lx - p * 0.16, ly - p * 0.27, lx + p * 0.16, ly + p * 0.27), fill=(255, 52, 40, 255))
        lay = T.light_layer(img)
        leds(ImageDraw.Draw(lay))
        T.bloom(img, lay, p * 0.5, 1.5 * k)
        paste_alpha(img, lay, (0, 0), k)
    if press in ("A", "B"):
        T.pin_ring(img, geo[press], 99.0, 0.0, AMBER, a, r=int(h * 0.1))
    return geo


def mb_back(img, cx, cy, h, lt=99.0, delay=0.0, a=1.0):
    """Real micro:bit photo (back, BLE antenna). -> placement for T.to_canvas."""
    return T.part(img, MB_BACK, cx, cy, h, lt, delay, a, max_scale=1.8)


def mini_icon(img, xy, name, cell=9, a=1.0, col=(255, 52, 40), back=(255, 255, 255)):
    """5x5 icon thumbnail (as in a show icon block / a chip)."""
    if a <= 0:
        return
    g = grid(name)
    x, y = xy

    def dr(d):
        s = cell * 5 + 10
        d.rounded_rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), 6, fill=tuple(back) + (255,))
        for r in range(5):
            for c in range(5):
                cx, cy = x + (c - 2) * cell, y + (r - 2) * cell
                fill = tuple(col) + (255,) if g[r][c] else (205, 205, 212, 255)
                d.rectangle((cx - cell * 0.38, cy - cell * 0.38, cx + cell * 0.38, cy + cell * 0.38), fill=fill)
    layer_draw(img, dr, a)


# ================================================================ MakeCode-style blocks (our drawing)
BF = 24          # block font size
RH = 54          # statement row height
AW = 22          # C-block arm width
BB = 22          # C-block bottom bar
NO, ND = 18, 7   # notch offset / depth


def _f(s=1.0):
    return font(int(BF * s), "Medium")


def tok_w(t, s=1.0):
    f = _f(s)
    if isinstance(t, str):
        return text_w(t, f)
    kind = t[0]
    if kind in ("dd", "var"):
        return text_w(t[1], f) + (40 if kind == "dd" else 26) * s
    if kind in ("str", "num"):
        return text_w(t[1], f) + (34 if kind == "str" else 26) * s
    if kind == "icon":
        return 64 * s
    if kind == "pill":
        return sum(tok_w(x, s) for x in t[2]) + 12 * s * (len(t[2]) - 1) + 28 * s
    return 0


def row_w(toks, s=1.0):
    return sum(tok_w(t, s) for t in toks) + 12 * s * (len(toks) - 1) + 30 * s


def draw_toks(img, d, texts, x, cy, toks, col, s=1.0):
    f = _f(s)
    for t in toks:
        w = tok_w(t, s)
        if isinstance(t, str):
            texts.append(((x, cy), t, f, WHITE))
        elif t[0] == "dd":
            dark = tuple(max(0, int(c * 0.78)) for c in col)
            d.rounded_rectangle((x, cy - 17 * s, x + w, cy + 17 * s), 8 * s, fill=dark + (255,))
            texts.append(((x + 10 * s, cy), t[1], f, WHITE))
            tx = x + w - 16 * s
            d.polygon([(tx - 6 * s, cy - 3 * s), (tx + 6 * s, cy - 3 * s), (tx, cy + 5 * s)], fill=(255, 255, 255, 255))
        elif t[0] == "var":
            d.rounded_rectangle((x, cy - 17 * s, x + w, cy + 17 * s), 17 * s, fill=BLK["var"] + (255,),
                                outline=(150, 10, 40, 255), width=2)
            texts.append(((x + 13 * s, cy), t[1], f, WHITE))
        elif t[0] in ("str", "num"):
            d.rounded_rectangle((x, cy - 17 * s, x + w, cy + 17 * s), 17 * s if t[0] == "num" else 8 * s,
                                fill=(255, 255, 255, 255))
            txt = f'"{t[1]}"' if t[0] == "str" else t[1]
            texts.append(((x + (8 if t[0] == "str" else 13) * s, cy), txt, f, DARK))
        elif t[0] == "icon":
            d.rounded_rectangle((x, cy - 20 * s, x + w, cy + 20 * s), 8 * s, fill=tuple(max(0, int(c * 0.78)) for c in col) + (255,))
            texts.append(("icon", (x + 26 * s, cy), t[1], s))
        elif t[0] == "pill":
            pc = BLK[t[1]]
            d.polygon([(x, cy), (x + 14 * s, cy - 20 * s), (x + w - 14 * s, cy - 20 * s), (x + w, cy),
                       (x + w - 14 * s, cy + 20 * s), (x + 14 * s, cy + 20 * s)], fill=pc + (255,))
            draw_toks(img, d, texts, x + 14 * s, cy, t[2], pc, s)
        x += w + 12 * s
    return x


def _stmt_poly(x, y, w, h, s=1.0):
    no, nd = NO * s, ND * s
    return [(x, y), (x + no, y), (x + no + 6 * s, y + nd), (x + no + 22 * s, y + nd), (x + no + 28 * s, y), (x + w, y),
            (x + w, y + h), (x + no + 28 * s, y + h), (x + no + 22 * s, y + h + nd), (x + no + 6 * s, y + h + nd),
            (x + no, y + h), (x, y + h)]


def stack_h(items, s=1.0):
    return sum(item_h(it, s) for it in items)


def item_h(it, s=1.0):
    if "body" not in it:
        return RH * s
    h = RH * s + max(RH * 0.7 * s, stack_h(it["body"], s))
    for _, body in it.get("elifs", []):
        h += RH * s + max(RH * 0.7 * s, stack_h(body, s))
    return h + BB * s


def item_w(it, s=1.0):
    w = row_w(it["toks"], s)
    for b in [it.get("body", [])] + [bd for _, bd in it.get("elifs", [])]:
        for c in b:
            w = max(w, AW * s + item_w(c, s))
    for tk, _ in it.get("elifs", []):
        w = max(w, row_w(tk, s))
    return w


def draw_item(img, d, texts, it, x, y, s=1.0, hat=False):
    col = BLK[it["col"]]
    dark = tuple(max(0, int(c * 0.72)) for c in col)
    w = row_w(it["toks"], s)
    if "body" not in it:
        d.polygon(_stmt_poly(x, y + 3, w, RH * s), fill=dark + (255,))
        d.polygon(_stmt_poly(x, y, w, RH * s), fill=col + (255,))
        draw_toks(img, d, texts, x + 15 * s, y + RH * s / 2, it["toks"], col, s)
        return RH * s
    W = max(w, row_w(it["toks"], s))
    rows = [(it["toks"], it["body"])] + list(it.get("elifs", []))
    yy = y
    for i, (tk, body) in enumerate(rows):
        rw = max(row_w(tk, s), 200 * s)
        top = yy
        if i == 0 and hat:
            d.rounded_rectangle((x, yy - 10 * s, x + rw, yy + RH * s), 16 * s, fill=col + (255,))
        else:
            d.polygon(_stmt_poly(x, yy, rw, RH * s), fill=col + (255,)) if i == 0 else \
                d.rectangle((x, yy, x + rw, yy + RH * s), fill=col + (255,))
        draw_toks(img, d, texts, x + 15 * s, yy + RH * s / 2, tk, col, s)
        yy += RH * s
        bh = max(RH * 0.7 * s, stack_h(body, s))
        d.rectangle((x, yy, x + AW * s, yy + bh), fill=col + (255,))
        cy = yy
        for c in body:
            cy += draw_item(img, d, texts, c, x + AW * s, cy, s)
        yy += bh
        del top
    d.rectangle((x, yy, x + max(160 * s, AW * s + 60 * s), yy + BB * s), fill=col + (255,))
    d.rectangle((x, yy + BB * s, x + max(160 * s, AW * s + 60 * s), yy + BB * s + 3), fill=dark + (255,))
    return yy + BB * s - y


def blocks(img, x, y, it, a=1.0, s=1.0, hat=True):
    """Draw one top-level block stack at (x, y). -> height."""
    if a <= 0:
        return item_h(it, s)
    texts = []
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    h = draw_item(img, d, texts, it, x, y, s, hat)
    paste_alpha(img, lay, (0, 0), a)
    for t in texts:
        if t[0] == "icon":
            mini_icon(img, t[1], t[2], int(7 * t[3]), a)
        else:
            draw_text(img, t[0], t[1], t[2], t[3], a, anchor="lm")
    return h


HASH = ("dd", "#")
B_START = {"col": "basic", "toks": ["on start"], "body": [{"col": "bt", "toks": ["bluetooth uart service"]}]}
B_CONN = {"col": "bt", "toks": ["on bluetooth connected"], "body": [{"col": "basic", "toks": ["show icon", ("icon", "Yes")]}]}
B_DISC = {"col": "bt", "toks": ["on bluetooth disconnected"],
          "body": [{"col": "basic", "toks": ["show icon", ("icon", "No")]}]}
B_READ = {"col": "var", "toks": ["set", ("dd", "cmd"), "to", ("pill", "bt", ["bluetooth uart read until", HASH])]}
B_IF = {"col": "logic", "toks": ["if", ("pill", "logic", [("var", "cmd"), "=", ("str", "1")]), "then"],
        "body": [{"col": "basic", "toks": ["show icon", ("icon", "Heart")]}],
        "elifs": [(["else if", ("pill", "logic", [("var", "cmd"), "=", ("str", "0")]), "then"],
                   [{"col": "basic", "toks": ["clear screen"]}])]}
B_RECV = {"col": "bt", "toks": ["on bluetooth uart data received", HASH], "body": [B_READ]}
B_RECV_IF = {"col": "bt", "toks": ["on bluetooth uart data received", HASH], "body": [B_READ, B_IF]}
B_BTN = {"col": "input", "toks": ["on button", ("dd", "A"), "pressed"],
         "body": [{"col": "bt", "toks": ["bluetooth uart write string", ("str", "A")]}]}


# ================================================================ MakeCode-style editor (our drawing)
ED = (60, 180, 1860, 1010)
TOP_H = 62
SIM_W, TB_W = 330, 230
CATS_RADIO = [("Basic", "basic"), ("Input", "input"), ("Music", "music"), ("Led", "led"), ("Radio", "radio"),
              ("Loops", "loops"), ("Logic", "logic"), ("Variables", "var"), ("Math", "math")]
CATS_BT = [("Basic", "basic"), ("Input", "input"), ("Music", "music"), ("Led", "led"), ("Bluetooth", "bt"),
           ("Loops", "loops"), ("Logic", "logic"), ("Variables", "var"), ("Math", "math")]


def ed_geo():
    x0, y0, x1, y1 = ED
    by = y0 + TOP_H
    rows = {name: (x0 + SIM_W + 20, by + 34 + i * 58) for i, (name, _) in enumerate(CATS_BT + [("Radio", "radio")])}
    rows["Radio"] = rows["Bluetooth"]
    rows["Extensions"] = (x0 + SIM_W + 20, by + 34 + 9 * 58 + 30)
    return {"sim": (x0 + SIM_W / 2, by + 230), "ws": (x0 + SIM_W + TB_W, by, x1, y1), "rows": rows,
            "gear": (x1 - 46, y0 + TOP_H / 2)}


def editor(img, cats=CATS_BT, a=1.0, sim_icon="Clear", sim_k=1.0, hl=None, strike=0.0, page=False, press=None):
    """MakeCode-style editor frame: simulator | toolbox | workspace. page=True: plain page (Project Settings)."""
    if a <= 0:
        return ed_geo()
    x0, y0, x1, y1 = ED
    g = ed_geo()
    by = y0 + TOP_H
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + 12, y0 + 22, x1 + 12, y1 + 26), 22, fill=(0, 0, 0, 160)), a, 20)

    def frame(d):
        d.rounded_rectangle(ED, 18, fill=(243, 244, 248, 255))
        d.rounded_rectangle((x0, y0, x1, by + 18), 18, fill=(72, 52, 128, 255))
        d.rectangle((x0, by, x1, by + 18), fill=(243, 244, 248, 255))
        if not page:
            d.rectangle((x0, by, x0 + SIM_W, y1 - 18), fill=(222, 226, 236, 255))
            d.rounded_rectangle((x0, y1 - 40, x0 + SIM_W, y1), 18, fill=(222, 226, 236, 255))
            d.rectangle((x0 + SIM_W, by, x0 + SIM_W + TB_W, y1 - 2), fill=(255, 255, 255, 255))
            wx0, wy0, wx1, wy1 = g["ws"]
            for yy in range(int(wy0) + 30, int(wy1) - 10, 34):
                for xx in range(int(wx0) + 26, int(wx1) - 10, 34):
                    d.ellipse((xx - 1.5, yy - 1.5, xx + 1.5, yy + 1.5), fill=(208, 212, 222, 255))
        gx, gy = g["gear"]
        for k in range(8):
            ang = k * math.pi / 4
            d.line(((gx, gy), (gx + 17 * math.cos(ang), gy + 17 * math.sin(ang))), fill=(255, 255, 255, 255), width=7)
        d.ellipse((gx - 12, gy - 12, gx + 12, gy + 12), fill=(255, 255, 255, 255))
        d.ellipse((gx - 5, gy - 5, gx + 5, gy + 5), fill=(72, 52, 128, 255))
    layer_draw(img, frame, a)
    draw_text(img, (x0 + 30, y0 + TOP_H / 2), "MakeCode", font(30, "Medium"), WHITE, a, anchor="lm")
    draw_text(img, (x0 + 230, y0 + TOP_H / 2), "micro:bit", font(24, "Medium"), (205, 195, 235), a, anchor="lm")
    draw_text(img, (x1 - 90, y0 + TOP_H / 2), "Bluetooth UART commands" if not page else "",
              font(22, "Medium"), (205, 195, 235), a, anchor="rm")
    if page:
        return g
    mb_front(img, g["sim"][0], g["sim"][1], 236, sim_icon, a, sim_k, press=press)
    for i, (name, ck) in enumerate(cats):
        x, y = g["rows"][name] if name in g["rows"] else (x0 + SIM_W + 20, by + 34 + i * 58)
        y = by + 34 + i * 58
        on = hl == name
        if on:
            layer_draw(img, lambda d, y=y: d.rectangle((x0 + SIM_W + 4, y - 24, x0 + SIM_W + TB_W - 4, y + 24),
                                                        fill=BLK[ck] + (60,)), a)
        layer_draw(img, lambda d, x=x, y=y, ck=ck: d.rounded_rectangle((x, y - 12, x + 24, y + 12), 5,
                                                                         fill=BLK[ck] + (255,)), a)
        draw_text(img, (x + 38, y), name, font(25, "Medium"), DARK, a, anchor="lm")
        if name == "Radio" and strike > 0:
            layer_draw(img, lambda d, x=x, y=y: d.line(((x - 4, y), (x - 4 + 170 * strike, y)), fill=RED + (255,), width=5), a)
    ex, ey = g["rows"]["Extensions"]
    on = hl == "Extensions"
    layer_draw(img, lambda d: d.rounded_rectangle((ex - 8, ey - 24, ex + 196, ey + 24), 10,
                                                  fill=(230, 232, 240, 255) if not on else (255, 226, 160, 255),
                                                  outline=(170, 175, 190, 255), width=2), a)
    draw_text(img, (ex + 14, ey), "+  Extensions", font(25, "Medium"), DARK, a, anchor="lm")
    return g


def dialog(img, box, title, lines, buttons, a=1.0, hl=None):
    """Light modal dialog over the editor. -> {button: centre}."""
    out = {}
    if a <= 0:
        return out
    x0, y0, x1, y1 = box
    layer_draw(img, lambda d: d.rectangle(ED, fill=(0, 0, 0, 90)), a)
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + 8, y0 + 16, x1 + 8, y1 + 20), 18, fill=(0, 0, 0, 150)), a, 14)
    layer_draw(img, lambda d: d.rounded_rectangle(box, 18, fill=(255, 255, 255, 255), outline=(200, 204, 214, 255), width=2), a)
    draw_text(img, (x0 + 36, y0 + 52), title, font(34, "Medium"), DARK, a, anchor="lm")
    for i, ln in enumerate(lines):
        draw_text(img, (x0 + 36, y0 + 118 + i * 46), ln, font(27, "Medium"), (70, 76, 90), a, anchor="lm")
    bx = x1 - 30
    for name in reversed(buttons):
        w = text_w(name, font(26, "Medium")) + 50
        prim = name == buttons[-1]
        fill = (72, 52, 128, 255) if prim else (232, 234, 240, 255)
        layer_draw(img, lambda d, bx=bx, w=w, fill=fill: d.rounded_rectangle((bx - w, y1 - 86, bx, y1 - 30), 10, fill=fill), a)
        draw_text(img, (bx - w / 2, y1 - 58), name, font(26, "Medium"), WHITE if prim else DARK, a, anchor="mm")
        out[name] = (bx - w / 2, y1 - 58)
        bx -= w + 20
    return out


# ================================================================ phones + generic BLE UART app (our drawing)
APP = "Bluefruit Connect"
APP_BAR = (24, 52, 92)


def phone(img, cx, cy, h, kind="android", a=1.0):
    """Phone body (hc05 drawing) + camera cut-out: iPhone = pill, Android = punch hole. -> screen box."""
    sb = HC.phone(img, cx, cy, h, a)
    if a > 0:
        x0, y0, x1, y1 = sb
        w = x1 - x0
        if kind == "iphone":
            layer_draw(img, lambda d: d.rounded_rectangle((cx - w * 0.16, y0 + w * 0.03, cx + w * 0.16, y0 + w * 0.1),
                                                          w * 0.035, fill=(0, 0, 0, 255)), a)
        else:
            layer_draw(img, lambda d: d.ellipse((cx - w * 0.035, y0 + w * 0.03, cx + w * 0.035, y0 + w * 0.1),
                                                fill=(0, 0, 0, 255)), a)
    return sb


def app_bar(img, sb, title, a=1.0, sub=None):
    x0, y0, x1, y1 = sb
    w = x1 - x0
    layer_draw(img, lambda d: d.rectangle((x0, y0 + w * 0.13, x1, y0 + w * 0.33), fill=APP_BAR + (255,)), a)
    draw_text(img, (x0 + w * 0.06, y0 + w * 0.23), title, font(int(w * 0.075), "Medium"), WHITE, a, anchor="lm")
    if sub:
        draw_text(img, (x1 - w * 0.05, y0 + w * 0.23), sub, font(int(w * 0.055), "Medium"), GREEN, a, anchor="rm")
    return y0 + w * 0.33


def scr_scan(img, sb, a=1.0, hl=0.0, press=0.0):
    """Scanner list: BBC micro:bit with a Connect button + two unnamed devices."""
    if a <= 0:
        return None
    x0, y0, x1, y1 = sb
    w = x1 - x0
    top = app_bar(img, sb, APP, a)
    fs = int(w * 0.062)
    rows = [("BBC micro:bit", True), ("Unnamed", False), ("Unnamed", False)]
    btn = None
    for i, (name, mb) in enumerate(rows):
        ry = top + w * 0.1 + i * w * 0.26
        if mb and hl > 0:
            layer_draw(img, lambda d, ry=ry: d.rectangle((x0, ry - w * 0.11, x1, ry + w * 0.11), fill=CYAN + (50,)), a * hl)
        layer_draw(img, lambda d, ry=ry: d.line(((x0 + w * 0.05, ry + w * 0.13), (x1 - w * 0.05, ry + w * 0.13)),
                                               fill=(60, 74, 90, 255), width=1), a)
        HC.bt_logo(img, (x0 + w * 0.1, ry), w * 0.045, a)
        draw_text(img, (x0 + w * 0.19, ry), name, font(fs, "Medium"), WHITE if mb else MUTED, a, anchor="lm")
        if mb:
            bw = w * 0.3
            bx = x1 - w * 0.05
            fill = (CYAN if press > 0 else (40, 110, 190))
            layer_draw(img, lambda d, ry=ry: d.rounded_rectangle((bx - bw, ry - w * 0.06, bx, ry + w * 0.06), w * 0.03,
                                                                fill=tuple(fill) + (255,)), a)
            draw_text(img, (bx - bw / 2, ry), "Connect", font(int(w * 0.05), "Medium"), (10, 20, 30) if press > 0 else WHITE,
                      a, anchor="mm")
            btn = (bx - bw / 2, ry)
    return btn


MODULES = ["Info", "UART", "Plotter", "Controller"]


def scr_modules(img, sb, a=1.0, hl=None):
    if a <= 0:
        return {}
    x0, y0, x1, y1 = sb
    w = x1 - x0
    top = app_bar(img, sb, "BBC micro:bit", a, "Connected")
    out = {}
    for i, m in enumerate(MODULES):
        ry = top + w * 0.14 + i * w * 0.22
        on = m == hl
        layer_draw(img, lambda d, ry=ry, on=on: d.rounded_rectangle((x0 + w * 0.05, ry - w * 0.08, x1 - w * 0.05, ry + w * 0.08),
                                                                     w * 0.03, fill=(CYAN + (255,)) if on else (28, 40, 54, 255)), a)
        draw_text(img, (x0 + w * 0.12, ry), m, font(int(w * 0.065), "Medium"), (10, 20, 30) if on else WHITE, a, anchor="lm")
        out[m] = (x1 - w * 0.15, ry)
    return out


def scr_uart(img, sb, a=1.0, msgs=(), typed="", press=0.0):
    """UART console: msgs = [(text, sent?)], input field with `typed` + Send button. -> Send button centre."""
    if a <= 0:
        return None
    x0, y0, x1, y1 = sb
    w = x1 - x0
    top = app_bar(img, sb, "UART", a, "Connected")
    f = mono(max(12, int(w * 0.085)))
    for i, (txt, sent) in enumerate(msgs[-6:]):
        ry = top + w * 0.14 + i * w * 0.17
        col = CYAN if sent else AMBER
        tag = ("sent " if sent else "recv ") + txt
        draw_text(img, (x1 - w * 0.06 if sent else x0 + w * 0.06, ry), tag, f, col, a, anchor="rm" if sent else "lm")
    fy = y1 - w * 0.16
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + w * 0.04, fy - w * 0.08, x1 - w * 0.33, fy + w * 0.08), w * 0.03,
                                                  fill=(232, 236, 242, 255)), a)
    draw_text(img, (x0 + w * 0.08, fy), typed, f, DARK, a, anchor="lm")
    bx0 = x1 - w * 0.3
    fill = AMBER if press > 0 else (40, 110, 190)
    layer_draw(img, lambda d: d.rounded_rectangle((bx0, fy - w * 0.08, x1 - w * 0.04, fy + w * 0.08), w * 0.03,
                                                  fill=tuple(fill) + (255,)), a)
    draw_text(img, ((bx0 + x1 - w * 0.04) / 2, fy), "Send", font(int(w * 0.06), "Medium"), WHITE, a, anchor="mm")
    return ((bx0 + x1 - w * 0.04) / 2, fy)


def scr_home(img, sb, a=1.0, k_inst=1.0, bt_on=0.0):
    """Home screen: Bluetooth toggle row + the app tile (plain text name, generic icon) installing."""
    if a <= 0:
        return None
    x0, y0, x1, y1 = sb
    w = x1 - x0
    ty = y0 + w * 0.3
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + w * 0.05, ty - w * 0.1, x1 - w * 0.05, ty + w * 0.1), w * 0.04,
                                                  fill=(28, 40, 54, 255)), a)
    HC.bt_logo(img, (x0 + w * 0.15, ty), w * 0.05, a)
    draw_text(img, (x0 + w * 0.25, ty), "Bluetooth", font(int(w * 0.065), "Medium"), WHITE, a, anchor="lm")
    sx = x1 - w * 0.2
    on = bt_on > 0.5

    def sw(d):
        d.rounded_rectangle((sx - w * 0.08, ty - w * 0.045, sx + w * 0.08, ty + w * 0.045), w * 0.045,
                            fill=(GREEN + (255,)) if on else (90, 96, 106, 255))
        kx = sx - w * 0.04 + w * 0.08 * clamp01(bt_on)
        d.ellipse((kx - w * 0.04, ty - w * 0.04, kx + w * 0.04, ty + w * 0.04), fill=(255, 255, 255, 255))
    layer_draw(img, sw, a)
    ix, iy, s = (x0 + x1) / 2, y0 + (y1 - y0) * 0.55, w * 0.34

    def tile(d):
        d.rounded_rectangle((ix - s / 2, iy - s / 2, ix + s / 2, iy + s / 2), s * 0.22, fill=APP_BAR + (255,),
                            outline=(90, 140, 200, 255), width=2)
        for k in range(3):
            r = s * (0.12 + 0.1 * k)
            d.arc((ix - r, iy - r + s * 0.12, ix + r, iy + r + s * 0.12), 225, 315, fill=(140, 210, 255, 255), width=4)
        if k_inst < 1:
            d.rounded_rectangle((ix - s / 2, iy + s * 0.62, ix + s / 2, iy + s * 0.7), 4, fill=(60, 70, 84, 255))
            d.rounded_rectangle((ix - s / 2, iy + s * 0.62, ix - s / 2 + s * clamp01(k_inst), iy + s * 0.7), 4,
                                fill=CYAN + (255,))
    layer_draw(img, tile, a)
    draw_text(img, (ix, iy + s * 0.92), APP, font(int(w * 0.06), "Medium"), WHITE, a, anchor="mm")
    return (ix, iy)


def link(img, p0, p1, lt, a=1.0, col=CYAN, dashed=False):
    """Wireless link: dotted line with travelling dots."""
    if a <= 0:
        return
    L = math.dist(p0, p1)
    n = int(L / 26)

    def dr(d):
        for i in range(n):
            u = i / max(1, n - 1)
            if dashed and i % 2:
                continue
            x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
            ph = (u - lt * 0.8) % 1.0
            r = 4 if dashed else (4 + 4 * max(0.0, 1 - abs(ph - 0.5) * 8))
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(col) + (230,))
    layer_draw(img, dr, a)


def radio_icon(img, xy, s, a=1.0, crossed=0.0):
    """micro:bit Radio feature icon: mast + arcs, optional red cross."""
    if a <= 0:
        return
    x, y = xy

    def dr(d):
        d.line(((x, y - s * 0.1), (x, y + s * 0.45)), fill=(225, 0, 140, 255), width=max(3, int(s * 0.07)))
        d.ellipse((x - s * 0.07, y - s * 0.17, x + s * 0.07, y - s * 0.03), fill=(225, 0, 140, 255))
        for k in (1, 2):
            r = s * 0.22 * k
            for a0, a1 in ((200, 250), (290, 340)):
                d.arc((x - r, y - 0.1 * s - r, x + r, y - 0.1 * s + r), a0, a1, fill=(225, 0, 140, 255), width=max(3, int(s * 0.06)))
    layer_draw(img, dr, a)
    if crossed > 0:
        HC.mark(img, (x + s * 0.4, y - s * 0.35), False, int(s * 0.2), a * crossed)


# ================================================================ 00 hook: before (HC-05 + Arduino) -> built-in
def scene_hook(img, lt, dur):
    tb = cue("hook", "ប៉ុន្តែ មីក្រូប៊ីត", dur)
    ko = 1 - ease_io(seg(lt, tb - 0.2, tb + 0.4))          # old setup leaves
    kn = ease_out(seg(lt, tb + 0.1, tb + 0.8))               # micro:bit arrives
    sb = phone(img, 330, 560, 640, "android")
    scr_uart(img, sb, 1.0, [("1#", True)], "")
    if ko > 0:
        T.part(img, HC05, 860, 560, 200, 99.0, 0.0, ko, max_scale=0.5, key_white=True)
        pl = place(0.4, 1440, 560)
        draw_uno(img, pl, a=ko)
        s5 = 200 / 887                                   # HC-05 photo scale; TXD -> D10 only (the RXD line needs the
        for pin_y, dn, col, xo in ((502, 10, (90, 200, 120), 1085),):     # divider of the HC-05 video: not drawn here)
            tip = (860 - 1774 * s5 / 2 + 1650 * s5, 560 - 887 * s5 / 2 + pin_y * s5)
            dp = AU.dpin(pl, dn)
            HC.wire(img, [tip, (xo, tip[1]), (xo, dp[1] - 40 - (xo - 1085)), (dp[0], dp[1] - 40 - (xo - 1085)), dp],
                    col, ko, 4)
        HC.radio(img, (520, 470), 0, lt, ko, rmax=300, spread=22)
        chip_at(img, "វីដេអូមុន: HC-05 + Arduino", "Previous videos", (1150, 200), lt, -1.0, ko, size=36)
    if kn > 0:
        g = mb_front(img, 1220, 540, 420, "Heart", kn)
        HC.radio(img, (520, 470), -4, lt, kn, rmax=420, spread=20)
        T.pin_ring(img, (g["box"][0] + 90, g["box"][1] + 50), lt, tb + 0.6, CYAN, kn, r=24)
        chip_at(img, "Bluetooth នៅលើបន្ទះស្រាប់", "Built-in Bluetooth", (1220, 880), lt, tb + 0.5, kn, size=36)


# ================================================================ 01 title: phone -> heart, no extra module
def scene_title(img, lt, dur):
    ts = 0.6
    tm = cue("title", "ដោយមិនចាំបាច់", dur)
    sb = phone(img, 330, 600, 620, "android")
    sent = lt > ts + 0.4
    btn = scr_uart(img, sb, 1.0, [("1#", True)] if sent else [], "" if sent else "1#", click_k(lt, ts))
    cursor(img, (btn[0] + 6, btn[1] + 6), 1 - ease_io(seg(lt, ts + 0.8, ts + 1.2)), click_k(lt, ts))
    HC.radio(img, (520, 520), -6, lt, ease_out(seg(lt, ts, ts + 0.4)), rmax=380, spread=22)
    mb_front(img, 1080, 440, 400, "Heart", 1.0, ease_out(seg(lt, ts + 0.5, ts + 0.9)))
    CT.blur_in(img, (1080, 790), "បញ្ជា micro:bit ពីទូរស័ព្ទដៃ", font(66), WHITE, lt, 0.2)
    CT.blur_in(img, (1080, 880), "Control micro:bit from your phone with its built-in Bluetooth", font(32, "Medium"),
               CYAN, lt, 0.35)
    if lt > 0.5:
        T.note((640, 740, 1520, 910), "title", 1)
    chip_at(img, "គ្មានម៉ូឌុលបន្ថែម", "No extra module", (1655, 300), lt, tm, size=34)
    chip_at(img, "Android + iPhone", None, (1655, 450), lt, tm + 0.8, size=34)


# ================================================================ 02 Bluetooth Low Energy
def scene_ble(img, lt, dur):
    tl = cue("ble", "ប៊្លូធូស ឡូ អេនើជី", dur)
    tp = cue("ble", "ប្រើថាមពលតិច", dur)
    pl = mb_back(img, 960, 600, 540, 99.0)
    ant = T.to_canvas(pl, MB_ANT)
    T.pin_ring(img, ant, lt, 0.4, CYAN, r=34)
    HC.radio(img, ant, -135, lt, ease_out(seg(lt, tl, tl + 0.5)), rmax=260, spread=30)
    T.callout(img, ant, (520, 250), "ប៊្លូធូសថាមពលទាប", "Bluetooth Low Energy (BLE)", lt, tl, size=36)
    chip_at(img, "ប្រើថាមពលតិច", "Low power", (1560, 470), lt, tp, size=36)
    kb = ease_out(seg(lt, tp, tp + 0.5))
    if kb > 0:
        HC.battery(img, (1560, 640), 170, 66, kb)
    heading(img, "ប៊្លូធូសនៅលើ micro:bit", "Built-in Bluetooth", lt)


# ================================================================ 03 Android + iPhone (unlike HC-05)
def scene_phones(img, lt, dur):
    ta = cue("phones", "អេនដ្រយ និង", dur)
    ti = cue("phones", "អាយហ្វូន", dur)
    th = cue("phones", "ខុសពី អេចស៊ី", dur)
    pl = mb_back(img, 960, 470, 280, 99.0)
    ant = T.to_canvas(pl, MB_ANT)
    for x, kind, name, t0 in ((420, "android", "Android", ta), (1500, "iphone", "iPhone", ti)):
        k = ease_out(seg(lt, t0, t0 + 0.6))
        if k <= 0:
            continue
        sb = phone(img, x, 500, 560, kind, k)
        scr_scan(img, sb, k)
        link(img, (x + (150 if x < 960 else -150), 470), (ant[0] if x < 960 else 1150, 470), lt, k)
        HC.mark(img, (x + 120, 250), True, 30, k)
        caption(img, (x, 840), name, None, k, size=40)
    chip_at(img, "HC-05 ភាគច្រើនប្រើបានតែ Android", "HC-05: mostly Android only", (960, 950), lt, th, size=32)
    heading(img, "ទូរស័ព្ទទាំងពីរប្រភេទ", "Android + iPhone", lt)


# ================================================================ 04-05 MicroPython vs MakeCode
LANG_L, LANG_R = (110, 220, 900, 860), (1020, 220, 1810, 860)


def lang_panel(img, box, title, a=1.0, ok=True, glow=0.0):
    if a <= 0:
        return
    T.block(img, box, "", None, a, GREEN if ok else RED, glow)
    draw_text(img, ((box[0] + box[2]) / 2, box[1] + 60), title, font(48, "Medium"), WHITE, a, anchor="mm")


def scene_no_python(img, lt, dur, right=0.0, t_right=99.0):
    tm = cue("no_python", "ព្រោះអង្គចងចាំ", dur) if right == 0 else -9
    tb = cue("no_python", "មិនគាំទ្រ ប៊្លូធូស", dur) if right == 0 else -9
    lang_panel(img, LANG_L, "MicroPython", 1.0, False)
    cx = (LANG_L[0] + LANG_L[2]) / 2
    kb = ease_out(seg(lt, tb, tb + 0.5))
    HC.bt_logo(img, (cx, 420), 95)
    HC.mark(img, (cx + 95, 345), False, 40, kb)
    km = ease_out(seg(lt, tm, tm + 1.0))
    bx0, bx1, byy = LANG_L[0] + 90, LANG_L[2] - 90, 610
    layer_draw(img, lambda d: d.rounded_rectangle((bx0, byy - 26, bx1, byy + 26), 12, fill=(30, 40, 46, 255),
                                                  outline=(90, 110, 120, 255), width=2))
    fillw = (bx1 - bx0) * (0.55 + 0.45 * km)
    layer_draw(img, lambda d: d.rounded_rectangle((bx0 + 4, byy - 22, bx0 + fillw - 4, byy + 22), 10,
                                                  fill=(RED if km > 0.6 else AMBER) + (255,)))
    label(img, (cx, 680), "Memory (RAM)", 28, MUTED)
    chip_at(img, "MicroPython: គ្មាន Bluetooth", "MicroPython: no Bluetooth", (cx, 780), lt, tb, size=32)
    chip_at(img, "អង្គចងចាំមិនគ្រប់គ្រាន់", "Not enough memory", (cx, 950), lt, tm, 1 - right, size=32)
    if right > 0:
        makecode_panel(img, lt, t_right, right)
    heading(img, "ហេតុអ្វីប្រើ MakeCode", "Why MakeCode for this lesson", lt)


def makecode_panel(img, lt, t0, a=1.0):
    k = ease_out(seg(lt, t0, t0 + 0.6)) * a
    if k <= 0:
        return
    lang_panel(img, LANG_R, "MakeCode", k, True, 0.4 * k)
    x = LANG_R[0] + 70
    blocks(img, x, 340, B_START, k, 1.25)
    blocks(img, x, 560, {"col": "bt", "toks": ["on bluetooth connected"], "body": []}, k, 1.25)
    HC.mark(img, (LANG_R[2] - 70, 290), True, 34, k)
    cx = (LANG_R[0] + LANG_R[2]) / 2
    chip_at(img, "MakeCode: មាន Bluetooth", "Bluetooth extension", (cx, 780), lt, t0 + 0.3, a, size=32)


def scene_makecode(img, lt, dur):
    tx = cue("makecode", "មេកខូដ", dur)
    scene_no_python(img, lt, dur, 1.0, tx)


# ================================================================ 06-07 Extensions -> bluetooth (radio removed)
EXT_BOX = (720, 290, 1760, 930)


def ext_dialog(img, lt, a, t_pick):
    if a <= 0:
        return None
    x0, y0, x1, y1 = EXT_BOX
    layer_draw(img, lambda d: d.rectangle(ED, fill=(0, 0, 0, 90)), a)
    layer_draw(img, lambda d: d.rounded_rectangle(EXT_BOX, 18, fill=(255, 255, 255, 255), outline=(200, 204, 214, 255),
                                                  width=2), a)
    draw_text(img, (x0 + 36, y0 + 50), "Extensions", font(36, "Medium"), DARK, a, anchor="lm")
    layer_draw(img, lambda d: d.rounded_rectangle((x0 + 36, y0 + 96, x1 - 36, y0 + 156), 10, fill=(240, 242, 246, 255),
                                                  outline=(190, 196, 208, 255), width=2), a)
    draw_text(img, (x0 + 60, y0 + 126), "bluetooth", font(30, "Medium"), DARK, a, anchor="lm")
    tiles = []
    for i in range(3):
        tx0 = x0 + 36 + i * 330
        ty0 = y0 + 200
        on = i == 0
        pk = ease_out(seg(lt, t_pick, t_pick + 0.4)) if on else 0
        layer_draw(img, lambda d, tx0=tx0, ty0=ty0, on=on, pk=pk: d.rounded_rectangle(
            (tx0, ty0, tx0 + 300, ty0 + 360), 14, fill=(250, 251, 253, 255),
            outline=(AMBER + (255,)) if pk > 0.5 else (200, 204, 214, 255), width=5 if pk > 0.5 else 2), a)
        col = BT if on else (200, 204, 214)
        layer_draw(img, lambda d, tx0=tx0, ty0=ty0, col=col: d.rounded_rectangle((tx0 + 12, ty0 + 12, tx0 + 288, ty0 + 200),
                                                                                  10, fill=tuple(col) + (255,)), a)
        if on:
            HC.bt_logo(img, (tx0 + 150, ty0 + 106), 54, a)
            draw_text(img, (tx0 + 24, ty0 + 240), "bluetooth", font(30, "Medium"), DARK, a, anchor="lm")
            draw_text(img, (tx0 + 24, ty0 + 290), "BLE services", font(24, "Medium"), (110, 116, 130), a, anchor="lm")
            tiles.append((tx0 + 150, ty0 + 180))
        else:
            for j in range(2):
                layer_draw(img, lambda d, tx0=tx0, ty0=ty0, j=j: d.rounded_rectangle(
                    (tx0 + 24, ty0 + 228 + j * 50, tx0 + 230 - j * 70, ty0 + 252 + j * 50), 8, fill=(225, 228, 236, 255)), a)
    return tiles[0]


def scene_extension(img, lt, dur):
    te = cue("extension", "យើងចុចលើ", dur)
    tb = cue("extension", "ជ្រើសរើស ប៊្លូធូស", dur)
    g = editor(img, CATS_RADIO, hl="Extensions" if lt > te else None)
    ex, ey = g["rows"]["Extensions"]
    kd = ease_out(seg(lt, te + 0.5, te + 0.9))
    tile = ext_dialog(img, lt, kd, tb + 0.3)
    if kd < 1:
        cursor(img, (ex + 120, ey + 4), 1 - kd if lt > te - 0.6 else ease_out(seg(lt, te - 0.6, te)), click_k(lt, te))
    if tile and lt > tb - 0.4:
        cursor(img, (tile[0], tile[1] - 40), 1.0, click_k(lt, tb + 0.3))
    chip_at(img, "Extensions → bluetooth", None, (1240, 975), lt, te, size=30)
    heading(img, "បន្ថែម Extension ប៊្លូធូស", "Add the bluetooth extension", lt)


def scene_radio_off(img, lt, dur):
    tr = cue("radio_off", "វានឹងដក", dur)
    tn = cue("radio_off", "ព្រោះ ប៊្លូធូស", dur)
    ty = cue("radio_off", "យើងចុចយល់ព្រម", dur)
    done = ease_out(seg(lt, ty + 0.5, ty + 0.9))
    strike = ease_out(seg(lt, tr, tr + 0.6))
    cats = CATS_RADIO if lt < ty + 0.7 else CATS_BT
    editor(img, cats, hl="Bluetooth" if done > 0.5 else None, strike=strike if cats is CATS_RADIO else 0.0)
    kd = 1 - done
    if kd > 0:
        btns = dialog(img, (720, 330, 1760, 690), "Some extensions will be removed",
                      ["bluetooth and radio can't be used together", "in one program, so radio will be removed."],
                      ["Cancel", "OK"], kd)
        if lt > ty - 0.5:
            ok = btns["OK"]
            cursor(img, (ok[0] + 4, ok[1] + 4), kd, click_k(lt, ty))
    radio_icon(img, (1660, 790), 100, 1.0, ease_out(seg(lt, tr, tr + 0.4)))
    chip_at(img, "Radio ត្រូវបានដកចេញ", "Radio is removed", (1060, 800), lt, tr, size=32)
    chip_at(img, "Bluetooth និង Radio មិនអាចប្រើព្រមគ្នា", "Not both in one program", (1240, 930), lt, tn, size=30)
    heading(img, "បន្ថែម Extension ប៊្លូធូស", "Add the bluetooth extension", lt)


# ================================================================ 08-09 Project Settings: No Pairing Required
PAIR_OPTS = [("No Pairing Required:", "Anyone can connect via Bluetooth."),
             ("JustWorks pairing (default):", "Pairing is automatic once the pairing is initiated."),
             ("Passkey pairing:", "Pairing requires 6 digit key to pair.")]
MENU = ["Project Settings", "Extensions", "Language", "About"]
OPT_Y0 = 560


def settings_page(img, lt, a, t_sel, narrow=False):
    if a <= 0:
        return None
    x0, y0, x1, y1 = ED
    px0 = x0 + 60
    draw_text(img, (px0, y0 + TOP_H + 70), "Project Settings", font(44, "Medium"), DARK, a, anchor="lm")
    draw_text(img, (px0, y0 + TOP_H + 150), "Name", font(26, "Medium"), (110, 116, 130), a, anchor="lm")
    fx1 = px0 + (780 if narrow else 900)
    layer_draw(img, lambda d: d.rounded_rectangle((px0, y0 + TOP_H + 180, fx1, y0 + TOP_H + 236), 8,
                                                  fill=(255, 255, 255, 255), outline=(190, 196, 208, 255), width=2), a)
    draw_text(img, (px0 + 20, y0 + TOP_H + 208), "Bluetooth UART commands", font(26, "Medium"), DARK, a, anchor="lm")
    ks = ease_out(seg(lt, t_sel, t_sel + 0.3))
    first = None
    for i, (head, rest) in enumerate(PAIR_OPTS):
        y = OPT_Y0 + i * 120
        sel = (i == 0 and ks > 0.5) or (i == 1 and ks <= 0.5)
        layer_draw(img, lambda d, y=y, sel=sel: d.ellipse((px0, y - 16, px0 + 32, y + 16), fill=(255, 255, 255, 255),
                                                          outline=((72, 52, 128) if sel else (150, 156, 170)) + (255,), width=3), a)
        if sel:
            layer_draw(img, lambda d, y=y: d.ellipse((px0 + 8, y - 8, px0 + 24, y + 8), fill=(72, 52, 128, 255)), a)
        draw_text(img, (px0 + 52, y - 16), head, font(28, "Medium"), DARK, a, anchor="lm")
        draw_text(img, (px0 + 52, y + 22), rest, font(24, "Medium"), (100, 106, 120), a, anchor="lm")
        if i == 0:
            first = (px0 + 16, y)
            if ks > 0:
                layer_draw(img, lambda d, y=y: d.rounded_rectangle((px0 - 16, y - 48, px0 + (700 if narrow else 860), y + 52),
                                                                   12, outline=AMBER + (255,), width=4), a * ks)
    return first


def scene_settings(img, lt, dur):
    tg = cue("settings", "យើងចូលទៅ", dur)
    tp = cue("settings", "ប្រូជែក សិតធីង", dur)
    tn = cue("settings", "ណូ ភែរីង", dur)
    page = lt > tp + 0.5
    g = editor(img, CATS_BT, page=page)
    gx, gy = g["gear"]
    if not page:
        km = ease_out(seg(lt, tg + 0.4, tg + 0.7))
        if km > 0:
            mx0, my0 = gx - 330, gy + 40
            layer_draw(img, lambda d: d.rounded_rectangle((mx0, my0, gx + 20, my0 + 4 * 64 + 20), 12,
                                                          fill=(255, 255, 255, 255), outline=(190, 196, 208, 255), width=2), km)
            for i, m in enumerate(MENU):
                y = my0 + 42 + i * 64
                if i == 0 and lt > tp:
                    layer_draw(img, lambda d, y=y: d.rectangle((mx0 + 4, y - 28, gx + 16, y + 28), fill=(255, 226, 160, 255)), km)
                draw_text(img, (mx0 + 30, y), m, font(28, "Medium"), DARK, km, anchor="lm")
        tgt = (gx, gy) if lt < tp - 0.3 else (gx - 200, gy + 82)
        cursor(img, (tgt[0] + 4, tgt[1] + 4), 1.0, click_k(lt, tg) or click_k(lt, tp))
    else:
        first = settings_page(img, lt, 1.0, tn + 0.3)
        cursor(img, (first[0] + 6, first[1] + 6), 1 - ease_io(seg(lt, tn + 1.2, tn + 1.6)), click_k(lt, tn + 0.3))
    chip_at(img, "Project Settings", "Settings (gear)", (1080, 640), lt, tp, 1.0 if not page else 0.0, size=32)
    chip_at(img, "No Pairing Required", "Anyone can connect", (1450, 940),
            lt, tn, size=32)
    heading(img, "មិនចាំបាច់ផ្គូផ្គង", "No Pairing Required", lt)


def scene_no_pair(img, lt, dur):
    tc = cue("no_pair", "អនុញ្ញាតឱ្យទូរស័ព្ទ", dur)
    tm = cue("no_pair", "ដោយមិនចាំបាច់ផ្គូផ្គង", dur)
    te = cue("no_pair", "វាងាយស្រួល", dur)
    editor(img, CATS_BT, page=True)
    settings_page(img, lt, 1.0, -9, narrow=True)
    kc = ease_out(seg(lt, tc, tc + 0.6))
    sb = phone(img, 1300, 560, 520, "iphone", kc)
    if kc > 0:
        scr_modules(img, sb, kc)
    mb_front(img, 1660, 420, 220, "Yes", kc, ease_out(seg(lt, tc + 0.8, tc + 1.2)))
    link(img, (1440, 430), (1520, 430), lt, kc)
    chip_at(img, "មិនចាំបាច់ផ្គូផ្គងជាមុន", "No pairing step first", (1560, 760), lt, tm, size=30)
    chip_at(img, "ងាយស្រួលសម្រាប់ការរៀន", "Easy for learning", (1560, 900), lt, te, size=30)
    heading(img, "មិនចាំបាច់ផ្គូផ្គង", "No Pairing Required", lt)


# ================================================================ 10-14 blocks
WS_X, WS_Y = 680, 270
BS = 1.35            # block scale in the editor scenes


def scene_uart(img, lt, dur):
    tb = cue("uart", "យើងដាក់ប្លុក", dur)
    ts = cue("uart", "យូអាត សឺវិស អនុញ្ញាត", dur)
    editor(img, CATS_BT, hl="Bluetooth" if tb - 0.5 < lt < tb + 1.5 else None)
    blocks(img, WS_X, WS_Y, {"col": "basic", "toks": ["on start"], "body": []}, 1.0 - ease_out(seg(lt, tb, tb + 0.3)), s=BS)
    blocks(img, WS_X, WS_Y, B_START, ease_out(seg(lt, tb, tb + 0.4)), s=BS)
    k = ease_out(seg(lt, ts, ts + 0.6))
    if k > 0:
        sb = phone(img, 1000, 700, 420, "android", k)
        scr_uart(img, sb, k, [("hello", True), ("A", False)][: 1 + int(lt > ts + 1.2)], "")
        mb_front(img, 1560, 650, 220, "Clear", k)
        p = ((lt - ts) % 1.6) / 1.6
        HC.token(img, (1140 + 290 * p, 580), "abc", k, CYAN, 30)
        HC.token(img, (1430 - 290 * p, 720), "A", k, AMBER, 30)
    chip_at(img, "bluetooth uart service", "UART Service", (1560, 330), lt, tb + 0.3, size=30)
    chip_at(img, "ផ្ញើអក្សរទៅវិញទៅមក", "Text both ways", (1560, 930), lt, ts, size=30)
    heading(img, "ចាប់ផ្តើម UART Service", "Start the UART Service", lt)


def scene_status(img, lt, dur):
    tc = cue("status", "ខនណិកធីត ឱ្យបង្ហាញ", dur)
    td = cue("status", "ឌីសខនណិកធីត", dur)
    icon = "Clear" if lt < tc + 0.6 else ("Yes" if lt < td + 0.6 else "No")
    editor(img, CATS_BT, sim_icon=icon)
    blocks(img, WS_X, WS_Y, B_START, s=BS)
    blocks(img, WS_X, WS_Y + 230, B_CONN, ease_out(seg(lt, tc - 0.6, tc - 0.2)), s=BS)
    blocks(img, WS_X + 560, WS_Y + 230, B_DISC, ease_out(seg(lt, td - 0.4, td)), s=BS)
    for x, ok, kh, en, t0 in ((990, True, "ភ្ជាប់បាន", "connected", tc + 0.6), (1500, False, "ផ្តាច់", "disconnected",
                                                                                   td + 0.6)):
        k = ease_out(seg(lt, t0, t0 + 0.4))
        HC.mark(img, (x - 150, 760), ok, 34, k)
        chip_at(img, kh, en, (x + 30, 760), lt, t0, size=32)
    heading(img, "ចាប់ផ្តើម UART Service", "Start the UART Service", lt)


def scene_receive(img, lt, dur):
    tb = cue("receive", "យើងប្រើប្លុក", dur)
    th = cue("receive", "ហើយជ្រើសរើសសញ្ញាហាស", dur)
    editor(img, CATS_BT)
    blocks(img, WS_X, WS_Y, B_RECV, ease_out(seg(lt, tb, tb + 0.5)), s=BS)
    if lt > th:
        T.pin_ring(img, (WS_X + row_w(["on bluetooth uart data received", HASH], BS) - 30 * BS, WS_Y + RH * BS / 2), lt, th, AMBER,
                   r=30)
    k = ease_out(seg(lt, th, th + 0.5))
    if k > 0:
        for i, ch in enumerate("1#"):
            HC.token(img, (1240 + i * 120, 680), ch, k, AMBER if ch == "#" else CYAN, 60)
    chip_at(img, "# = ចំណុចបញ្ចប់នៃពាក្យបញ្ជា", "# marks the end of a command", (1300, 850), lt, th + 0.3, size=32)
    heading(img, "ទទួលពាក្យបញ្ជា", "Receive Commands", lt)


def scene_check(img, lt, dur):
    tr = cue("check", "អានអក្សររហូតដល់", dur)
    t1 = cue("check", "រូបបេះដូង", dur)
    t0 = cue("check", "អេក្រង់រលត់", dur)
    icon = "Heart" if t1 <= lt < t0 else "Clear"
    editor(img, CATS_BT, sim_icon=icon)
    blocks(img, WS_X, WS_Y, B_RECV_IF, 1.0, s=BS)
    if tr <= lt < t1:
        T.pin_ring(img, (WS_X + item_w(B_READ, BS) - 20 * BS, WS_Y + RH * BS * 1.5), lt, tr, AMBER, r=30)
    x = 1690
    k1 = ease_out(seg(lt, t1, t1 + 0.4))
    if k1 > 0:
        HC.token(img, (x - 100, 520), "1#", k1, CYAN, 44)
        mini_icon(img, (x + 80, 520), "Heart", 11, k1)
    chip_at(img, "1# = បេះដូង", "1# = Heart", (x, 640), lt, t1, size=30)
    k0 = ease_out(seg(lt, t0, t0 + 0.4))
    if k0 > 0:
        HC.token(img, (x - 100, 800), "0#", k0, CYAN, 44)
        mini_icon(img, (x + 80, 800), "Clear", 11, k0)
    chip_at(img, "0# = រលត់", "0# = clear", (x, 920), lt, t0, size=30)
    heading(img, "ទទួលពាក្យបញ្ជា", "Receive Commands", lt)


def scene_send_back(img, lt, dur):
    tw = cue("send_back", "ទាំងពីរទិស", dur)
    ta = cue("send_back", "ប៊ូតុង អេ", dur)
    tb = cue("send_back", "យើងប្រើប្លុក", dur)
    tp = cue("send_back", "ដើម្បីផ្ញើអក្សរ", dur)
    editor(img, CATS_BT, press="A" if ta < lt < ta + 1.2 or lt > tp else None)
    blocks(img, WS_X, WS_Y, B_BTN, ease_out(seg(lt, tb - 0.4, tb)), s=BS)
    sb = phone(img, 1560, 650, 520, "iphone")
    got = lt > tp + 1.0
    scr_uart(img, sb, 1.0, [("1#", True)] + ([("A", False)] if got else []), "")
    kp = clamp01((lt - tp) / 1.0)
    if 0 < kp < 1:
        HC.token(img, (420 + (1420 - 420) * kp, 560 - 120 * math.sin(math.pi * kp)), "A", 1.0, AMBER, 40)
    k = ease_out(seg(lt, tw, tw + 0.5))
    if k > 0:
        T.arrow(img, (900, 880), (1240, 880), k, CYAN, 5, 18)
        T.arrow(img, (1240, 940), (900, 940), k, AMBER, 5, 18)
        label(img, (1070, 845), "phone → micro:bit", 26, (0, 100, 190), k)
        label(img, (1070, 978), "micro:bit → phone", 26, (180, 100, 0), k)
    chip_at(img, "ប៊ូតុង A → ទូរស័ព្ទ", "button A → phone", (1000, 700), lt, tp, size=30)
    heading(img, "ផ្ញើទៅទូរស័ព្ទ", "Send to the Phone", lt)


# ================================================================ 15-16 the phone app
def scene_app(img, lt, dur):
    ti = cue("app", "យើងដំឡើងកម្មវិធី", dur)
    tb = cue("app", "បើក ប៊្លូធូស", dur)
    to = cue("app", "ហើយបើកកម្មវិធី", dur)
    for x, kind, name in ((640, "android", "Android"), (1280, "iphone", "iPhone")):
        sb = phone(img, x, 540, 660, kind)
        if lt < to + 0.4:
            scr_home(img, sb, 1.0, clamp01((lt - ti) / 1.6), ease_io(seg(lt, tb + 0.3, tb + 0.7)))
        else:
            scr_scan(img, sb, 1.0)
        HC.mark(img, (x + 150, 240), True, 28, ease_out(seg(lt, ti + 0.6, ti + 1.0)))
        caption(img, (x, 920), name, None, 1.0, size=38)
    chip_at(img, "Bluefruit Connect", "Android + iPhone", (1680, 400), lt, ti + 0.3, size=34)
    chip_at(img, "បើក Bluetooth", "Bluetooth on", (1680, 620), lt, tb, size=32)
    heading(img, "ភ្ជាប់ជាមួយកម្មវិធី", "Connect with the App", lt)


def scene_connect(img, lt, dur):
    tn = cue("connect", "ប៊ីប៊ីស៊ី", dur)
    tc = cue("connect", "ចុចភ្ជាប់", dur)
    tu = cue("connect", "ជ្រើសរើស យូអាត", dur)
    tt = cue("connect", "វាយ មួយ", dur)
    ts = cue("connect", "រួចចុចផ្ញើ", dur)
    th = cue("connect", "បង្ហាញរូបបេះដូង", dur)
    sb = phone(img, 560, 560, 760, "android")
    icon = "Clear"
    if lt < tc + 0.6:
        btn = scr_scan(img, sb, 1.0, ease_out(seg(lt, tn, tn + 0.4)), click_k(lt, tc))
        cursor(img, (btn[0] + 6, btn[1] + 6), ease_out(seg(lt, tn, tn + 0.4)), click_k(lt, tc))
    elif lt < tt:
        icon = "Yes"
        rows = scr_modules(img, sb, 1.0, "UART" if lt > tu else None)
        cursor(img, (rows["UART"][0], rows["UART"][1] + 6), 1.0, click_k(lt, tu))
    else:
        icon = "Yes" if lt < ts + 0.6 else "Heart"
        n = int(2 * clamp01((lt - tt) / 0.8))
        sent = lt > ts + 0.3
        btn = scr_uart(img, sb, 1.0, [("1#", True)] if sent else [], "" if sent else "1#"[:n], click_k(lt, ts))
        cursor(img, (btn[0] + 6, btn[1] + 6), 1.0, click_k(lt, ts))
    if lt > tc + 0.2:
        link(img, (760, 450), (1080, 450), lt)
    mb_front(img, 1380, 470, 400, icon)
    chip_at(img, "BBC micro:bit", "device name", (1380, 790), lt, tn, 1 - ease_io(seg(lt, tu - 0.3, tu)), size=30)
    chip_at(img, "UART", None, (1380, 790), lt, tu, 1 - ease_io(seg(lt, tt - 0.3, tt)), size=34)
    chip_at(img, "ផ្ញើ 1#", "Send 1#", (1380, 790), lt, tt, 1.0, size=34)
    if lt > th:
        T.pin_ring(img, (1380, 430), lt, th, (255, 80, 70), r=70)
    heading(img, "ភ្ជាប់ជាមួយកម្មវិធី", "Connect with the App", lt)


# ================================================================ 17-18 motor through the L298N
CMDS = [("F", "North", "ទៅមុខ", "F# = Forward"), ("B", "South", "ថយក្រោយ", "B# = Backward"), ("S", "No", "ឈប់", "S# = Stop")]
PINS = [("P2", "ENA"), ("P8", "IN1"), ("P16", "IN2")]          # same wiring as the L298N video
DRIVE = {"F": (1, 0), "B": (0, 1), "S": None}                    # IN1, IN2 per command (code: drive(1, 0) / drive(0, 1))


def motor_spin(img, c, r, lt, d, a=1.0):
    """Rotation indicator around the motor: d = +1 clockwise, -1 counter-clockwise, 0 stopped."""
    if a <= 0 or d == 0:
        return
    ph = (lt * 220 * d) % 360
    col = GREEN if d > 0 else AMBER

    def dr(dd):
        dd.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), ph, ph + 250, fill=col + (255,), width=7)
        e = math.radians(ph + 250 if d > 0 else ph)
        hx, hy = c[0] + r * math.cos(e), c[1] + r * math.sin(e)
        tx, ty = -math.sin(e) * d, math.cos(e) * d
        dd.polygon([(hx + tx * 22, hy + ty * 22), (hx - ty * 13, hy + tx * 13), (hx + ty * 13, hy - tx * 13)], fill=col + (255,))
    layer_draw(img, dr, a)


def scene_motor(img, lt, dur):
    tl = cue("motor", "តាមរយៈ អិល", dur)
    ts = [cue("motor", p, dur) for p in ("ផ្ញើ អែហ្វ", "ផ្ញើ ប៊ី", "ផ្ញើ អេស")]
    cur = None
    for (c, *_), t in zip(CMDS, ts):
        if lt >= t:
            cur = c
    sb = phone(img, 260, 560, 600, "android")
    msgs = [(c + "#", True) for (c, *_), t in zip(CMDS, ts) if lt >= t]
    scr_uart(img, sb, 1.0, msgs, "")
    icon = {"F": "North", "B": "South", "S": "No"}.get(cur, "Clear")
    g = mb_front(img, 780, 470, 300, icon)
    kl = ease_out(seg(lt, tl, tl + 0.6))
    HC.l298n(img, (1250, 470), 260, kl)
    T.part(img, MOTOR_PNG, 1650, 470, 220, lt, tl + 0.3, max_scale=1.4)
    for p0, p1, col in (((g["box"][2] - 40, g["box"][3] - 10), (1120, 560), (230, 200, 60)),
                        ((1380, 470), (1540, 470), RED)):
        HC.wire(img, [p0, ((p0[0] + p1[0]) / 2, p0[1]), ((p0[0] + p1[0]) / 2, p1[1]), p1], col, kl, 5)
    d = {"F": 1, "B": -1}.get(cur, 0)
    motor_spin(img, (1650, 470), 150, lt, d, kl)
    if cur:
        link(img, (430, 400), (600, 400), lt)
    for i, ((c, _, kh, en), t) in enumerate(zip(CMDS, ts)):
        chip_at(img, f"{c}# {kh}", en, (720 + i * 420, 860), lt, t, size=32)
    heading(img, "បញ្ជាម៉ូទ័រ", "Control a Motor", lt)


def scene_motor_pins(img, lt, dur):
    ts = [cue("motor_pins", p, dur) for p in ("ភី ពីរ", "ភី ប្រាំបី", "ភី ដប់ប្រាំមួយ")]
    g = mb_front(img, 560, 400, 440, "North")
    lx, ly = 1440, 380
    HC.l298n(img, (lx, ly), 320)
    hy = ly + 260                                   # input header under the driver: ENA, IN1, IN2
    hx = [lx - 80, lx, lx + 80]
    layer_draw(img, lambda d: d.rounded_rectangle((hx[0] - 36, hy - 22, hx[-1] + 36, hy + 22), 8, fill=(20, 20, 24, 255),
                                                  outline=(110, 110, 120, 255), width=2))
    cols = [(255, 160, 60), (90, 200, 120), (90, 170, 255)]
    for i, ((pn, ln), t, col) in enumerate(zip(PINS, ts, cols)):
        k = ease_out(seg(lt, t, t + 0.6))
        px, py = g["pins"][pn]
        layer_draw(img, lambda d, x=hx[i]: d.ellipse((x - 10, hy - 10, x + 10, hy + 10), fill=(212, 172, 62, 255)))
        label(img, (hx[i], hy - 48), ln, 30, WHITE)
        yb = 740 + i * 80
        if k > 0:
            HC.wire(img, [(px, py), (px, yb), (hx[i], yb), (hx[i], hy)], col, k, 6)
            T.pin_ring(img, (px, py), lt, t, col, k, r=14)
            label(img, (1600, yb), f"{pn} → {ln}", 40, col, k, anchor="lm")
    chip_at(img, "ភីនដូចក្នុងវីដេអូ L298N", "Same pins as the L298N video", (1440, 130), lt, 0.3, size=32)
    heading(img, "បញ្ជាម៉ូទ័រ", "Control a Motor", lt)


# ================================================================ 19-20 limits
def scene_limits(img, lt, dur):
    to = cue("limits", "ភ្ជាប់បានតែទូរស័ព្ទមួយ", dur)
    tr = cue("limits", "យើងមិនអាចប្រើ", dur)
    mb_front(img, 960, 470, 300, "Yes")
    ko = ease_out(seg(lt, to, to + 0.6))
    sa = phone(img, 420, 500, 520, "android")
    scr_uart(img, sa, 1.0, [("1#", True)], "")
    link(img, (560, 470), (760, 470), lt)
    HC.mark(img, (540, 250), True, 30, ko)
    sb = phone(img, 1500, 500, 520, "iphone", 0.45 * ko)
    scr_scan(img, sb, 0.45 * ko)
    link(img, (1160, 470), (1360, 470), lt, 0.5 * ko, MUTED, dashed=True)
    HC.mark(img, (1620, 250), False, 30, ko)
    chip_at(img, "ទូរស័ព្ទមួយក្នុងពេលតែមួយ", "One phone at a time", (960, 160), lt, to, size=34)
    kr = ease_out(seg(lt, tr, tr + 0.5))
    if kr > 0:
        radio_icon(img, (700, 900), 110, kr, kr)
        HC.bt_logo(img, (880, 900), 40, kr)
    chip_at(img, "Radio + Bluetooth មិនព្រមគ្នា", "No Radio with Bluetooth", (1300, 900), lt, tr, size=32)
    heading(img, "ចំណុចត្រូវចងចាំ", "Limits", lt)


def scene_range(img, lt, dur):
    te = cue("range", "អាស្រ័យលើបរិស្ថាន", dur)
    tc = cue("range", "គួរនៅជិតៗ", dur)
    c = (330, 520)
    mb_front(img, c[0], c[1], 260, "Heart")
    for k in range(5):
        p = ((lt / 2.4) + k / 5) % 1
        r = 120 + 1100 * p
        layer_draw(img, lambda d, r=r, p=p: d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), -40, 40,
                                                  fill=CYAN + (int(220 * (1 - p) ** 1.6),), width=5))
    move = ease_io(seg(lt, tc, tc + 1.6))
    px = 1580 - 520 * move
    sb = phone(img, px, 540, 460, "android")
    scr_uart(img, sb, 1.0, [("1#", True)], "")
    bars = 1 + int(3 * move)

    def sig(d):
        for i in range(4):
            x = px - 60 + i * 34
            hgt = 20 + i * 16
            d.rectangle((x, 250 - hgt, x + 22, 250), fill=(GREEN if i < bars else (70, 80, 90)) + (255,))
    layer_draw(img, sig)
    chip_at(img, "ចម្ងាយអាស្រ័យលើបរិស្ថាន", "Range depends on the surroundings", (1180, 880), lt, te, size=32)
    chip_at(img, "នៅជិតៗ micro:bit", "Stay close", (1180, 1000), lt, tc, size=30)
    heading(img, "ចំណុចត្រូវចងចាំ", "Limits", lt)


# ================================================================ 21-22 summary + end card
CHAIN_X = [250, 720, 1200, 1660]
CHAIN_Y = 440
ROLES = [("ទូរស័ព្ទ", "Phone"), ("micro:bit", "built-in Bluetooth"), ("L298N", "motor driver"), ("ម៉ូទ័រ", "Motor")]


def chain(img, lt, ts, a=1.0, flow=False):
    ks = [ease_out(seg(lt, t, t + 0.5)) * a for t in ts]
    x = CHAIN_X
    if ks[0] > 0:
        sb = phone(img, x[0], CHAIN_Y, 340, "android", ks[0])
        scr_uart(img, sb, ks[0], [("F#", True)], "")
    if ks[1] > 0:
        mb_front(img, x[1], CHAIN_Y, 220, "North", ks[1])
    if ks[2] > 0:
        HC.l298n(img, (x[2], CHAIN_Y), 210, ks[2])
    if ks[3] > 0:
        T.part(img, MOTOR_PNG, x[3], CHAIN_Y, 200, 99.0, 0.0, ks[3], max_scale=1.4)
        motor_spin(img, (x[3], CHAIN_Y), 140, lt, 1, ks[3])
    for i in range(3):
        ka = min(ks[i], ks[i + 1])
        p0, p1 = (x[i] + (110 if i == 0 else 150), CHAIN_Y), (x[i + 1] - (150 if i < 2 else 130), CHAIN_Y)
        if i == 0:
            link(img, p0, p1, lt, ka)
        else:
            T.arrow(img, p0, p1, ka, MUTED, 4, 14)
            if flow and ka > 0:
                AU.flow_pulse(img, [p0, p1], lt + i * 0.3, ka, period=1.0)
    for i, (kh, en) in enumerate(ROLES):
        caption(img, (x[i], 660), kh, en, ks[i], size=34)


def scene_summary(img, lt, dur):
    tr = cue("summary", "អាចទទួល", dur)
    ta = cue("summary", "ទាំង អេនដ្រយ", dur)
    tm = cue("summary", "ដោយមិនចាំបាច់", dur)
    chain(img, lt, [0.2, 0.5, tr, tr + 0.4], flow=lt > tr)
    chip_at(img, "Android + iPhone", None, (560, 900), lt, ta, size=34)
    chip_at(img, "គ្មានម៉ូឌុលបន្ថែម", "No extra module", (1360, 900), lt, tm, size=34)
    heading(img, "សង្ខេប", "Summary", lt)


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech Academy", "Right Start, Right Future",
            f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def end_card(img, lt2):
    cy = 260
    k = ease_out(seg(lt2, 0.0, 0.7))
    sz = max(1, int(220 * (0.85 + 0.15 * k)))
    paste_alpha(img, S.logo_badge(240).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
    lines = end_lines()
    y = cy + 200
    CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt2, 0.3)
    CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
    CT.blur_in(img, (S.W / 2, y + 150), lines[2], font(34, "Medium"), AMBER, lt2, 0.55)
    for i, ln in enumerate(lines[3:]):
        CT.blur_in(img, (S.W / 2, y + 250 + i * 70), ln, font(46), WHITE, lt2, 0.8 + i * 0.25)


def scene_end(img, lt, dur):
    speak = dur - END_HOLD
    tr = cue("end", "បង្កើតរ៉ូបូត", dur)
    ka = 1 - ease_io(seg(lt, speak - 0.2, speak + 0.4))
    if ka > 0:
        chain(img, lt, [-9, -9, -9, -9], ka, flow=True)
        chip_at(img, "រ៉ូបូត និងឧបករណ៍ឆ្លាតវៃ", "Remote-controlled robots & smart devices", (960, 900), lt, tr, ka, size=34)
        heading(img, "ជំហានដំបូង", "A first step", lt, ka)
    if lt >= speak:
        end_card(img, lt - speak)


SCENES = {"hook": scene_hook, "title": scene_title, "ble": scene_ble, "phones": scene_phones,
          "no_python": scene_no_python, "makecode": scene_makecode, "extension": scene_extension,
          "radio_off": scene_radio_off, "settings": scene_settings, "no_pair": scene_no_pair, "uart": scene_uart,
          "status": scene_status, "receive": scene_receive, "check": scene_check, "send_back": scene_send_back,
          "app": scene_app, "connect": scene_connect, "motor": scene_motor, "motor_pins": scene_motor_pins,
          "limits": scene_limits, "range": scene_range, "summary": scene_summary, "end": scene_end}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"no_python": "lang", "makecode": "lang", "extension": "ed", "radio_off": "ed", "settings": "set",
            "no_pair": "set", "uart": "blk", "status": "blk", "receive": "blk", "check": "blk", "send_back": "blk",
            "summary": "sum", "end": "sum"}
HARD_CUT_INTO = set()
