"""Tinkercad screen-recording scenes: edit list (EDL), speed ramps, holds, camera, click rings.

All coordinates are SOURCE pixels (2560x1440); times are SOURCE seconds (see prep_footage.py cache).
"""
import functools, json, math, pathlib
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import style as S
from style import W, H, ease, clamp01, paste_alpha, font, draw_text, text_w, GOLD, GOLD_HI, WHITE, INK

D = pathlib.Path(__file__).parent
CACHE = D / "out" / "cache"
T0, NFRAMES, SFPS = 140.0, 4518, 30
SW, SH = 2560, 1440
CHROME_Y = 200            # browser tabs + address bar + bookmarks end here
RING_SHOW = 1.4            # seconds a click ring stays
HOLD = 1.0                # freeze length (output s) so kids can pause & copy
WIN_H = (100, 96, 1820, 1064)   # 16:9 lesson: 1720x968 window
WIN_V = (40, 330, 1040, 1630)   # 9:16 FB version: 1000x1300 window, clear of FB's top/bottom UI
WIN = WIN_H
LAYOUT = "h"
V_CIRCUIT = (1070, 868, 880)   # whole-circuit frame for 9:16 (cx, cy, width): x 630-1510, y 296-1440
V_CIRCUIT_SIM = (1070, 820, 954)   # sim: full height (y 200-1440) so the readout panel sits below the wiring
V_FOCUS_W = 954                 # vertical crop width in source px (≈ native sharpness, height fits below chrome)


def set_layout(layout):
    """'h' = 16:9 lesson (EDL keys drive the camera), 'v' = 9:16 (camera auto-follows the click rings)."""
    global WIN, LAYOUT, _MASK
    LAYOUT, WIN, _MASK = layout, (WIN_H if layout == "h" else WIN_V), None
TOTAL_STEPS = 8


@dataclass
class Seg:
    src_in: float
    src_out: float
    keys: list                      # (src_t, cx, cy, zoom)
    speed: list = field(default_factory=list)   # (src_a, src_b, factor)
    rings: list = field(default_factory=list)   # (src_t, x, y)
    holds: list = field(default_factory=list)   # src_t
    step: tuple = None              # (n, khmer label)
    legend: bool = False


WIRE = (1110, 860, 2.6)   # steady wiring view: pins row + breadboard + LED

EDL = {
    "tc_new": Seg(144.5, 149.5,
                  keys=[(144.5, 2000, 860, 1.95), (145.4, 2150, 900, 2.0), (146.8, 1700, 820, 1.4), (149.5, 1280, 820, 1.2)],
                  rings=[(144.8, 2385, 828), (145.05, 2300, 1012)],
                  step=(1, "បង្កើតសៀគ្វីថ្មី")),
    "tc_microbit": Seg(155.5, 167.5,
                       keys=[(155.5, 2050, 700, 1.6), (157.4, 2150, 640, 2.2), (158.6, 2000, 820, 1.9), (159.6, 1250, 760, 1.5),
                             (163.0, 1250, 760, 1.4), (163.9, 1700, 950, 1.8), (164.6, 1700, 950, 1.8), (166.5, 1110, 900, 1.9)],
                       speed=[(155.5, 156.8, 3.0), (161.0, 163.5, 2.0)],
                       rings=[(157.5, 2240, 568), (158.6, 2180, 910), (164.0, 2180, 1192)],
                       holds=[167.0],
                       step=(2, "micro:bit + Breadboard")),
    "tc_ldr": Seg(167.5, 176.0,
                  keys=[(167.5, 2200, 620, 2.4), (169.3, 1925, 725, 2.1), (170.5, 1110, 880, 2.6), (176.0, 1110, 880, 2.6)],
                  speed=[(167.5, 168.4, 2.0), (171.5, 174.0, 2.0)],
                  rings=[(168.8, 2215, 695), (174.5, 1067, 882)],
                  holds=[175.0],
                  step=(3, "ដោត LDR (Photoresistor)")),
    "tc_resistor": Seg(176.0, 188.0,
                       keys=[(176.0, 1650, 800, 1.8), (182.6, 1650, 800, 1.8), (183.3, 1120, 900, 2.6), (188.0, 1120, 900, 2.6)],
                       speed=[(176.6, 180.0, 2.0), (180.8, 183.0, 2.0), (186.2, 188.0, 2.0)],
                       rings=[(176.3, 2180, 630), (183.5, 1015, 970), (185.6, 1225, 947)],
                       holds=[184.0, 186.0],
                       step=(4, "រេស៊ីស្ទ័រ 1 kohm × 2")),
    "tc_led": Seg(188.0, 192.0,
                  keys=[(188.0, 1700, 820, 1.85), (189.9, 1700, 820, 1.85), (190.6, *WIRE), (192.0, *WIRE)],
                  rings=[(188.3, 2325, 640), (189.8, 1265, 853)],
                  holds=[190.8],
                  step=(5, "អំពូល LED ពណ៌ក្រហម")),
    "tc_signal": Seg(192.0, 205.0,
                     keys=[(192.0, *WIRE), (205.0, *WIRE)],
                     speed=[(194.2, 202.8, 2.0)],
                     rings=[(193.5, 998, 708), (203.5, 1177, 947)],
                     holds=[204.0],
                     step=(6, "ខ្សែបៃតង P1 → LED"), legend=True),
    "tc_power": Seg(205.0, 252.0,
                    keys=[(205.0, *WIRE), (252.0, *WIRE)],
                    speed=[(205.8, 208.2, 2.2), (210.2, 226.6, 2.2), (230.0, 241.6, 2.5), (245.0, 252.0, 2.5)],
                    rings=[(205.5, 1320, 780), (208.5, 903, 708), (209.6, 895, 777), (213.0, 1083, 970),
                           (227.0, 950, 708), (229.5, 965, 947), (242.0, 973, 708), (244.5, 1060, 947)],
                    holds=[210.0, 229.8, 244.8, 251.5],
                    step=(7, "ខ្សែ GND · 3V · P0"), legend=True),
    "sim": Seg(256.0, 290.5,
               keys=[(256.0, 900, 870, 1.6), (262.0, 900, 870, 1.6), (269.0, 1040, 1020, 2.4), (290.5, 1040, 1020, 2.4)],
               speed=[(257.0, 268.0, 2.5), (276.9, 278.1, 0.5), (281.3, 282.5, 0.5), (286.0, 290.5, 1.5)],
               rings=[(269.5, 1000, 1100)]),
}

# wire legend (green = signal, black = GND, red = 3V power, orange = P0 sensor)
LEGEND = [((40, 190, 80), "P1 → LED"), ((30, 30, 30), "GND"), ((220, 40, 40), "3V"), ((240, 140, 30), "P0 ← LDR")]

# simulation: where to read the slider and the LED (source px)
SLIDER_Y, SLIDER_X0, SLIDER_X1 = 1040, 880, 1130
LED_XY = (1217, 1067)


# ---------------------------------------------------------------- time mapping
@functools.lru_cache(maxsize=None)
def _pieces(key):
    """[(out_a, out_b, src_a, src_b)] — speed spans compress, holds insert frozen pieces."""
    seg = EDL[key] if isinstance(key, str) else key
    cuts = sorted({seg.src_in, seg.src_out, *[a for a, _, _ in seg.speed], *[b for _, b, _ in seg.speed],
                   *[h for h in seg.holds]})
    cuts = [c for c in cuts if seg.src_in <= c <= seg.src_out]
    out, t_out = [], 0.0
    for a, b in zip(cuts, cuts[1:]):
        if a in seg.holds:
            out.append((t_out, t_out + HOLD, a, a)); t_out += HOLD
        f = next((f for (sa, sb, f) in seg.speed if sa <= a and b <= sb), 1.0)
        d = (b - a) / f
        out.append((t_out, t_out + d, a, b)); t_out += d
    if seg.src_out in seg.holds:
        out.append((t_out, t_out + HOLD, seg.src_out, seg.src_out)); t_out += HOLD
    return tuple(out)


def _key(seg):
    return next(k for k, v in EDL.items() if v is seg) if any(v is seg for v in EDL.values()) else seg


def seg_length(seg):
    p = _pieces(_key(seg))
    return p[-1][1]


def out_to_src(seg, t):
    """Output seconds -> (source seconds, frozen?). Past the end it freezes on src_out."""
    p = _pieces(_key(seg))
    if t >= p[-1][1]:
        return seg.src_out, True
    for oa, ob, sa, sb in p:
        if t < ob:
            if sa == sb:
                return sa, True
            return sa + (t - oa) / (ob - oa) * (sb - sa), False
    return seg.src_out, True


def src_to_out(seg, s):
    for oa, ob, sa, sb in _pieces(_key(seg)):
        if sa <= s <= sb and sb > sa:
            return oa + (s - sa) / (sb - sa) * (ob - oa)
    return 0.0


# ---------------------------------------------------------------- camera
def cam(seg, s):
    """Eased camera (cx, cy, zoom) at source time s, clamped inside the frame and below browser chrome."""
    ks = seg.keys
    if s <= ks[0][0]:
        _, cx, cy, z = ks[0]
    elif s >= ks[-1][0]:
        _, cx, cy, z = ks[-1]
    else:
        for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(ks, ks[1:]):
            if ta <= s <= tb:
                k = ease((s - ta) / max(1e-6, tb - ta))
                cx, cy, z = xa + (xb - xa) * k, ya + (yb - ya) * k, za + (zb - za) * k
                break
    z = max(z, SH / (SH - CHROME_Y) + 1e-3)
    w, h = SW / z, SH / z
    cx = min(max(cx, w / 2), SW - w / 2)
    cy = min(max(cy, CHROME_Y + h / 2), SH - h / 2)
    return cx, cy, z


def _v_focus(seg, s):
    """Vertical camera target: glide from one click ring to the next (0.8 s before it), blended with the centroid."""
    if not seg.rings:
        return seg.keys[0][1], seg.keys[0][2]
    rs = sorted(seg.rings)
    cx = sum(r[1] for r in rs) / len(rs); cy = sum(r[2] for r in rs) / len(rs)
    if s <= rs[0][0]:
        fx, fy = rs[0][1], rs[0][2]
    elif s >= rs[-1][0]:
        fx, fy = rs[-1][1], rs[-1][2]
    else:
        for (ta, xa, ya), (tb, xb, yb) in zip(rs, rs[1:]):
            if ta <= s <= tb:
                k = ease((s - (tb - min(0.8, tb - ta))) / min(0.8, tb - ta))
                fx, fy = xa + (xb - xa) * k, ya + (yb - ya) * k
                break
    return 0.65 * fx + 0.35 * cx, 0.65 * fy + 0.35 * cy


def crop_box(seg, s):
    """Source rectangle (x0, y0, x1, y1) shown in the footage window at source time s."""
    if LAYOUT == "h":
        cx, cy, z = cam(seg, s)
        w, h = SW / z, SH / z
    else:
        wx0, wy0, wx1, wy1 = WIN
        asp = (wy1 - wy0) / (wx1 - wx0)
        fx, fy = _v_focus(seg, s)
        # wiring/sim view: lock on the whole circuit (micro:bit + breadboard) instead of chasing clicks
        k = 1.0 if seg is EDL["sim"] else ease(clamp01((cam(seg, s)[2] - 2.0) / 0.5))
        tx, ty, tw = V_CIRCUIT_SIM if seg is EDL["sim"] else V_CIRCUIT
        w = V_FOCUS_W + (tw - V_FOCUS_W) * k
        h = w * asp
        cx, cy = fx + (tx - fx) * k, fy + (ty - fy) * k
        for (rt, x, y) in seg.rings:            # the active ring must sit inside with a margin
            if rt - 0.25 <= s <= rt + RING_SHOW:
                cx = min(max(cx, x - w / 2 + 90), x + w / 2 - 90)
                cy = min(max(cy, y - h / 2 + 90), y + h / 2 - 90)
        cx = min(max(cx, w / 2), SW - w / 2)
        cy = min(max(cy, CHROME_Y + h / 2), SH - h / 2)
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2


# ---------------------------------------------------------------- frames
@functools.lru_cache(maxsize=48)
def _cached_frame(n):
    return Image.open(CACHE / f"{n:06d}.jpg").convert("RGB")


def _default_frame(s):
    n = int(round((s - T0) * SFPS)) + 1
    return _cached_frame(min(max(n, 1), NFRAMES))


FRAME_SOURCE = _default_frame


def _window_mask():
    x0, y0, x1, y1 = WIN
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=26, fill=255)
    return m


_MASK = None


def to_win(seg, s, x, y):
    bx0, by0, bx1, by1 = crop_box(seg, s)
    x0, y0, x1, y1 = WIN
    sc = (x1 - x0) / (bx1 - bx0)
    return x0 + (x - bx0) * sc, y0 + (y - by0) * sc


def draw_footage(img, seg, s):
    global _MASK
    if _MASK is None:
        _MASK = _window_mask()
    bx0, by0, bx1, by1 = crop_box(seg, s)
    x0, y0, x1, y1 = WIN
    fr = FRAME_SOURCE(s).crop((int(bx0), int(by0), int(bx1), int(by1)))
    fr = fr.resize((x1 - x0, y1 - y0), Image.LANCZOS).convert("RGBA")
    # shadow + gold hairline frame
    sh = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 - 4, y0 + 10, x1 + 4, y1 + 18), radius=30, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    img.paste(fr, (x0, y0), _MASK)
    ImageDraw.Draw(img).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=26, outline=GOLD + (150,), width=2)


def draw_legend(img, a=1.0):
    f = font(26)
    x, y = WIN[2] - 24, WIN[3] - 24
    items = []
    for col, label in LEGEND:
        items.append((col, label, int(text_w(label, f)) + 64))
    total = sum(i[2] for i in items) + 16
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x - total, y - 56, x, y), radius=16, fill=(6, 26, 52, 225))
    cx = x - total + 16
    for col, label, wdt in items:
        d.line((cx, y - 28, cx + 34, y - 28), fill=col + (255,), width=8)
        d.text((cx + 44, y - 28), label, font=f, fill=WHITE, anchor="lm")
        cx += wdt
    paste_alpha(img, layer, (0, 0), a)


def render(key, img, lt, dur):
    seg = EDL[key]
    s, frozen = out_to_src(seg, lt)
    draw_footage(img, seg, s)
    starts = [src_to_out(seg, rt) - 0.25 for (rt, _, _) in seg.rings]
    for i, (rt, x, y) in enumerate(seg.rings):
        rl = lt - starts[i]
        nxt = starts[i + 1] if i + 1 < len(starts) else 1e9
        if 0 <= rl <= RING_SHOW and lt < nxt:
            S.gold_ring(img, to_win(seg, s, x, y), rl)
    if frozen and lt < seg_length(seg):     # a hold: small "pause" hint
        draw_text(img, (WIN[0] + 30, WIN[3] - 40), PAUSE_TXT, font(30), GOLD_HI, 0.85, anchor="lm")
    if seg.step:
        S.step_card(img, seg.step[0], TOTAL_STEPS, seg.step[1], lt)
    if seg.legend:
        draw_legend(img, clamp01((lt - 0.4) / 0.4))
    if key == "sim":
        draw_sim_panel(img, s, lt)


# ---------------------------------------------------------------- simulation readout
SIM_JSON = D / "out" / "sim_measure.json"


def measure_sim():
    """Read slider handle position (0 = dark end, 1 = bright end) and LED brightness per source frame."""
    seg = EDL["sim"]
    rows = []
    s = seg.src_in
    while s <= seg.src_out:
        fr = np.asarray(_default_frame(s)).astype(int)
        line = fr[SLIDER_Y - 3:SLIDER_Y + 4, SLIDER_X0:SLIDER_X1].mean(0).mean(1)  # brightness along slider
        dark = np.where(line < 90)[0]
        handle = None
        if len(dark) > 6:
            handle = float(np.clip((dark.mean()) / (SLIDER_X1 - SLIDER_X0), 0, 1))
        lx, ly = LED_XY
        led = fr[ly - 6:ly + 6, lx - 6:lx + 6].astype(float)
        red = float((led[..., 0] - (led[..., 1] + led[..., 2]) / 2).mean())
        rows.append((round(s, 3), handle, red))
        s += 1 / SFPS
    SIM_JSON.write_text(json.dumps(rows))
    return rows


@functools.lru_cache(maxsize=1)
def sim_data():
    if SIM_JSON.exists():
        return json.loads(SIM_JSON.read_text())
    return []


def sim_state(s):
    rows = sim_data()
    if not rows:
        return None, None
    if s < SLIDER_FROM:
        return None, None
    i = min(range(len(rows)), key=lambda j: abs(rows[j][0] - s))
    handle = next((rows[j][1] for j in range(i, -1, -1) if rows[j][1] is not None and rows[j][0] >= SLIDER_FROM), None)
    return handle, rows[i][2]


LED_ON_RED = 115.0   # measured: off ≈ 91, on ≈ 140
SLIDER_FROM = 269.5  # slider only exists after the LDR is clicked


def draw_sim_panel(img, s, lt):
    handle, red = sim_state(s)
    if handle is None:
        return
    light = clamp01((handle - 0.15) / 0.5)   # handle 0.27 (dark side) … 0.51 (bright side) in this take
    on = red is not None and red > LED_ON_RED
    a = clamp01((lt - 0.2) / 0.4)
    pw, ph = 480, (260 if LAYOUT == "h" else 240)
    px, py = (WIN[2] - 520, WIN[3] - 300) if LAYOUT == "h" else ((WIN[0] + WIN[2] - pw) / 2, WIN[3] - ph - 12)
    layer = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((px, py, px + pw, py + ph), radius=22, fill=(6, 26, 52, 235), outline=GOLD + (255,), width=2)
    f1, f2 = font(30), font(34)
    # light bar
    d.text((px + 24, py + 40), "ពន្លឺ", font=f1, fill=WHITE, anchor="lm")
    bx0, bx1 = px + 140, px + pw - 30
    d.rounded_rectangle((bx0, py + 26, bx1, py + 54), radius=14, fill=(20, 40, 70))
    d.rounded_rectangle((bx0, py + 26, bx0 + (bx1 - bx0) * max(0.04, light), py + 54), radius=14, fill=GOLD_HI)
    # P0 reading (qualitative: dark -> high, bright -> low), threshold marker at 200
    d.text((px + 24, py + 108), "P0", font=f1, fill=WHITE, anchor="lm")
    p0 = 1 - light
    d.rounded_rectangle((bx0, py + 94, bx1, py + 122), radius=14, fill=(20, 40, 70))
    d.rounded_rectangle((bx0, py + 94, bx0 + (bx1 - bx0) * max(0.04, p0), py + 122), radius=14, fill=S.ELECTRON)
    # LED status
    col = (255, 70, 70) if on else (90, 40, 40)
    d.ellipse((px + 24, py + 160, px + 84, py + 220), fill=col)
    d.text((px + 110, py + 190), LED_ON_TXT if on else LED_OFF_TXT, font=f2, fill=WHITE, anchor="lm")
    paste_alpha(img, layer, (0, 0), a)
    if on:
        S.add_glow(img, (px + 54, py + 190), 70, (255, 60, 60), 0.6 * a)


PAUSE_TXT = "|| ផ្អាក ហើយធ្វើតាម"
LED_ON_TXT, LED_OFF_TXT = "LED ភ្លឺ  (P0 ≥ 200)", "LED រលត់  (P0 < 200)"
ON_SCREEN = [PAUSE_TXT, LED_ON_TXT, LED_OFF_TXT, "ពន្លឺ", "P0"]

SCENES = {k: (lambda key: (lambda img, lt, dur: render(key, img, lt, dur)))(k) for k in EDL}
