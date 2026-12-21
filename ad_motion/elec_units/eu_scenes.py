"""Scenes for elec_units (V / A / Ω / W with two water tanks), motion style 6 `quantum`.

Each scene: fn(img, lt, c); c.at("<Khmer phrase>") = local time Dara says it (same clock as the captions).
"""
import math

import quantum_theme as Q
from quantum_theme import seg, ease_out, ease_io, pop, put

S = {}
HZ = False
U = 1.0
CX, CY = 540, 900


def setup(state):
    global HZ, U, CX, CY
    S.update(state)
    HZ = state["horiz"]
    U = 1.0
    CX, CY = state["lay"]["stage"]


def u(v): return v * U


def title(img, lt, txt, t0=0.05, size=58):
    k = ease_out(seg(lt, t0, t0 + 0.35))
    x, y = S["lay"]["title"]
    put(img, Q.title(txt, int(size * (0.85 if HZ else 1))), x, y + 20 * (1 - k), alpha=k)


def chip_at(img, lt, spr, x, y, t0, out=None):
    if lt < t0:
        return
    a = 1.0 if out is None else 1 - seg(lt, out, out + 0.25)
    put(img, spr, x, y, scale=pop(lt, t0), alpha=a * ease_out(seg(lt, t0, t0 + 0.15)))


def guide(img, lt, point=None, wave=0.0, alpha=1.0, x=None):
    gx, gy, gh = S["lay"]["guide"]
    Q.guide(img, x if x is not None else gx, gy, gh * U, lt, point=point, wave=wave, alpha=alpha)


# ---------------------------------------------------------------- water system
def tanks(img, lt, cx, cy, s, hl, hr, open_k, flow, wheel=0.0, wheel_spin=0.0, dh=0.0, valve_x=0.0, thin=1.0):
    """Two glass tanks joined by a pipe at the bottom. s = scale; hl/hr = water levels 0..1; open_k valve 0..1;
    flow 0..1 moving water; wheel = wheel alpha; wheel_spin = degrees; dh = Δh bracket alpha."""
    tw, th = 230 * s, 360 * s
    lx, rx = cx - 230 * s, cx + 230 * s
    py = cy + th / 2 - 22 * s
    if s < 0.08:                                         # still popping in: nothing visible yet
        return py
    for x in (lx, rx):
        put(img, Q.soft_shadow(tw * 1.1, 34 * s), x, cy + th / 2 + 40 * s)
    Q.pipe(img, lx + tw * 0.4, rx - tw * 0.4, py, 34 * s * (0.55 + 0.45 * thin), flow=flow, t=lt)
    put(img, Q.tank(int(tw), int(th), int(round(hl * 200))), lx, cy)
    put(img, Q.tank(int(tw), int(th), int(round(hr * 200))), rx, cy)
    if wheel > 0:
        put(img, Q.water_wheel(int(140 * s), wheel_spin), cx - 40 * s, py - 62 * s, alpha=wheel, scale=0.7 + 0.3 * ease_out(wheel))
    put(img, Q.valve(int(84 * s), int(round(open_k * 100))), cx + 60 * s + valve_x, py)
    if dh > 0:                                          # Δh bracket between the two water lines
        e = tw * 0.18
        yl = cy - th / 2 + e / 2 + (th - 10) * (1 - hl)
        yr = cy - th / 2 + e / 2 + (th - 10) * (1 - hr)
        lay = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = Q.ImageDraw.Draw(lay)
        col = Q.ORANGE + (int(255 * dh),)
        bx = rx + tw / 2 + 26 * s
        d.line((lx + tw / 2, yl, bx + 12 * s, yl), fill=col, width=max(3, int(4 * s)))
        d.line((bx, yl, bx, yr), fill=col, width=max(4, int(6 * s)))
        d.line((bx - 12 * s, yr, bx + 12 * s, yr), fill=col, width=max(3, int(4 * s)))
        img.alpha_composite(lay)
        put(img, Q.pill("Δh = V", Q.ORANGE, int(30 * s)), bx + 4 * s, (yl + yr) / 2, alpha=dh)
    return py


def levels(lt, t_open, t_end, start=(0.85, 0.3), drift=0.12):
    """Water levels that slowly equalise once the valve opens."""
    k = ease_io(seg(lt, t_open, t_end)) if t_open is not None else 0.0
    return start[0] - drift * k, start[1] + drift * k


# ---------------------------------------------------------------- 00 hook
UNITS = [("Volt (V)", Q.BLUE), ("Ampere (A)", Q.PURPLE), ("Ohm (Ω)", Q.TEAL), ("Watt (W)", Q.ORANGE)]
SAY = ["វ៉ុល", "អំពែរ", "អូម", "វ៉ាត់"]


def s_hook(img, lt, c):
    title(img, lt, "V · A · Ω · W", size=66)
    for k, ((lab, col), say) in enumerate(zip(UNITS, SAY)):
        if HZ:
            x, y = CX + (k - 1.5) * 330, CY - 250
        else:
            x, y = CX + (-210 if k % 2 == 0 else 210), CY - 470 + (k // 2) * 110
        chip_at(img, lt, Q.qchip(k + 1, lab, col, int(36 * U)), x, y, c.at(say) - 0.1)
    dy, rot = Q.bob(lt, 0, 10)
    q = c.at("ធុងទឹកពីរ")
    on = ease_out(seg(lt, c.at("ខុសគ្នា"), c.at("ខុសគ្នា") + 0.4))
    ha = 1 - seg(lt, q - 0.1, q + 0.25)
    put(img, Q.soft_shadow(u(360), u(50)), CX + u(40), CY + u(330), alpha=ha)
    put(img, Q.battery(int(u(330))), CX - u(90), CY + u(80) + dy, rot=rot - 8, alpha=ha)
    put(img, Q.bulb(int(u(150)), on), CX + u(150), CY + u(110) - dy, rot=-rot, alpha=ha)
    if lt > q:                                           # two tanks teaser
        tanks(img, lt, CX + u(40), CY + u(80), 0.45 * U * ease_out(seg(lt, q, q + 0.4)) + 0.01, 0.85, 0.3, 0, 0)
    guide(img, lt, point=(CX - u(210), CY - u(470)) if not HZ else (CX - 500, CY - 250))


# ---------------------------------------------------------------- 01 volt definition
def s_volt_def(img, lt, c):
    title(img, lt, "វ៉ុល ជាអ្វី?")
    t_tank = c.at("ចូរស្រមៃ")
    a = 1 - seg(lt, t_tank - 0.2, t_tank + 0.2)
    if a > 0:
        put(img, Q.card((("Volt (V)", Q.BLUE), ("ថាមពល ក្នុងមួយឯកតាបន្ទុក", None), ("energy per unit charge", Q.GREY)),
                        int(u(820)), int(u(36)), Q.BLUE), CX, CY - u(260), alpha=a * ease_out(seg(lt, 0.2, 0.6)),
            scale=0.9 + 0.1 * pop(lt, 0.2))
        ax, bx, y = CX - u(300), CX + u(300), CY + u(120)
        for x, lab in ((ax, "A"), (bx, "B")):
            put(img, Q.pill(lab, Q.INK, int(u(40))), x, y + u(80), alpha=a)
            put(img, Q.soft_shadow(u(70), u(18)), x, y + u(40), alpha=a)
        k = ease_io(seg(lt, c.at("ផ្លាស់ទី"), c.at("ផ្លាស់ទី") + 1.4))
        x = Q.lerp(ax, bx, k)
        lay = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = Q.ImageDraw.Draw(lay)
        d.line((ax, y, bx, y), fill=(150, 160, 180, int(180 * a)), width=6)
        r = u(30)
        d.ellipse((x - r, y - r, x + r, y + r), fill=Q.YELLOW + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)
        img.alpha_composite(lay)
        put(img, Q.text("+", int(u(40)), Q.DARKTXT), x, y, alpha=a)
        if k > 0.6:
            put(img, Q.pill("+ energy", Q.ORANGE, int(u(28))), bx, y - u(80), alpha=a * seg(k, 0.6, 0.9))
    if lt > t_tank - 0.2:
        k = ease_out(seg(lt, t_tank - 0.2, t_tank + 0.4))
        tanks(img, lt, CX, CY + u(60) + (1 - k) * u(200), U, 0.85, 0.3, 0, 0)
        chip_at(img, lt, Q.pill("ធុងទឹកពីរ + បំពង់", Q.BLUE, int(u(34))), CX, CY - u(330), c.at("ធុងទឹកពីរ"))
        guide(img, lt, point=(CX - u(230), CY), alpha=k)


# ---------------------------------------------------------------- 02/03 tanks
def s_tanks_closed(img, lt, c):
    title(img, lt, "ស្រមៃពីធុងទឹកពីរ")
    tanks(img, lt, CX, CY, U, 0.85, 0.3, 0, 0, dh=ease_out(seg(lt, c.at("កម្ពស់ទឹក", after="ប៉ុន្តែ"), c.at("កម្ពស់ទឹក", after="ប៉ុន្តែ") + 0.4)))
    chip_at(img, lt, Q.pill("Valve closed · រ៉ូបីនេបិទ", Q.RED, int(u(32))), CX, CY - u(330), c.at("រ៉ូបីនេបិទ"))
    chip_at(img, lt, Q.pill("ខ្ពស់", Q.BLUE, int(u(30))), CX - u(230), CY - u(250), c.at("ខ្ពស់ជាង"))
    chip_at(img, lt, Q.pill("ទាប", Q.BLUE, int(u(30))), CX + u(230), CY - u(250), c.at("ខ្ពស់ជាង") + 0.3)
    guide(img, lt, point=(CX - u(230), CY - u(120)))


def s_tanks_open(img, lt, c):
    title(img, lt, "បើករ៉ូបីនេ")
    t0 = c.at("បើករ៉ូបីនេ")
    ok = ease_io(seg(lt, t0, t0 + 0.6))
    hl, hr = levels(lt, t0 + 0.3, c["dur"] + 1.5, drift=0.08)
    tw = c.at("រហាត់ទឹក")
    wheel = ease_out(seg(lt, tw, tw + 0.4))
    spin = max(0.0, lt - tw) * 260
    tanks(img, lt, CX, CY, U, hl, hr, ok, ok, wheel=wheel, wheel_spin=spin)
    chip_at(img, lt, Q.pill("Valve open · ទឹកហូរ", Q.GREEN, int(u(32))), CX, CY - u(330), t0 + 0.2)
    chip_at(img, lt, Q.pill("Water wheel · រហាត់ទឹក", Q.ORANGE, int(u(30))), CX, CY + u(300), tw + 0.1)
    guide(img, lt, point=(CX - u(40), CY + u(110)))


# ---------------------------------------------------------------- 04-07 table rows
ROWS = [("V", Q.BLUE, "ទឹក · ភាពខុសគ្នានៃកម្ពស់ទឹក", "សៀគ្វី · ថាមពល ក្នុងមួយឯកតាបន្ទុក"),
        ("A", Q.PURPLE, "ទឹក · ទឹកហូរ ក្នុងមួយវិនាទី", "សៀគ្វី · បន្ទុក ក្នុងមួយវិនាទី (ចរន្ត)"),
        ("Ω", Q.TEAL, "ទឹក · បើករ៉ូបីនេតិច ទឹកហូរតិច", "សៀគ្វី · រេស៊ីស្តង់ ទប់ការហូរនៃចរន្ត"),
        ("W", Q.ORANGE, "ទឹក · ថាមពលទៅរហាត់ទឹក ក្នុងមួយវិនាទី", "សៀគ្វី · ថាមពលឧបករណ៍ប្រើ ក្នុងមួយវិនាទី")]


def row_sprite(k, hi):
    sym, col, wat, cir = ROWS[k]
    return Q.table_row(sym, col, wat, cir, int(u(940)) if not HZ else 860, 28 if not HZ else 26, hi)


def table(img, lt, upto, t_new):
    """Rows 0..upto; earlier rows small + dim, the new row pops in at t_new."""
    if HZ:
        x0, y0, gap = 1390, 330, 132
    else:
        x0, y0, gap = CX, CY - u(60), u(132)
    for k in range(upto + 1):
        cur = k == upto
        spr = row_sprite(k, cur)
        y = y0 + k * gap
        if cur:
            chip_at(img, lt, spr, x0, y, t_new)
        else:
            put(img, spr, x0, y, alpha=0.55, scale=0.92)


def map_scene(k, title_txt):
    def s(img, lt, c):
        title(img, lt, title_txt)
        st = 0.62 if not HZ else 0.9
        tcx, tcy = (CX, CY - u(370)) if not HZ else (520, CY + 10)
        say = c.at(SAY[k])
        if k == 0:
            tanks(img, lt, tcx, tcy, st, 0.85, 0.3, 0, 0, dh=0.6 + 0.4 * math.sin(lt * 5) ** 2)
        elif k == 1:
            tanks(img, lt, tcx, tcy, st, 0.8, 0.36, 1, 1)
            chip_at(img, lt, Q.pill("ទឹកហូរ / វិនាទី", Q.PURPLE, int(u(28))), tcx, tcy - u(175) * st / 0.62, 0.3)
        elif k == 2:
            v = 1 - 0.6 * ease_io(seg(lt, 0.4, 1.4))
            tanks(img, lt, tcx, tcy, st, 0.8, 0.36, v, v * 0.6, thin=v)
        else:
            tanks(img, lt, tcx, tcy, st, 0.8, 0.36, 1, 1, wheel=1, wheel_spin=lt * 420)
        table(img, lt, k, say - 0.15)
    return s


# ---------------------------------------------------------------- 08 battery
def loop_pts(cx, cy, w, h):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def circuit(img, lt, cx, cy, wire_k, dots_k, bulb_on, w=None, h=None):
    w = w or u(620); h = h or u(420)
    pts = loop_pts(cx, cy, w, h)
    if wire_k > 0:
        lay = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = Q.ImageDraw.Draw(lay)
        per = 2 * (w + h); L = per * wire_k
        acc = 0.0
        for a, b in zip(pts, pts[1:] + pts[:1]):
            l = math.dist(a, b)
            if acc >= L:
                break
            f = min(1.0, (L - acc) / l)
            d.line((a[0], a[1], Q.lerp(a[0], b[0], f), Q.lerp(a[1], b[1], f)), fill=(150, 160, 182, 255), width=max(6, int(u(9))))
            acc += l
        img.alpha_composite(lay)
    if dots_k > 0:
        Q.dots_along(img, pts, lt, speed=170, gap=u(60), r=u(9), alpha=dots_k)
    put(img, Q.battery(int(u(300))), pts[0][0], cy, rot=0)
    put(img, Q.bulb(int(u(150)), bulb_on), pts[1][0], cy - u(20))


def s_battery(img, lt, c):
    title(img, lt, "ថ្ម និងអំពូល")
    t_wire = c.at("តសៀគ្វី")
    wk = ease_io(seg(lt, t_wire - 0.2, t_wire + 0.9))
    dots = ease_out(seg(lt, c.at("ចរន្តចាប់ផ្តើម"), c.at("ចរន្តចាប់ផ្តើម") + 0.4))
    if wk <= 0:
        dy, rot = Q.bob(lt, 1, 8)
        put(img, Q.soft_shadow(u(200), u(36)), CX, CY + u(250))
        put(img, Q.battery(int(u(380))), CX, CY + dy, rot=rot)
        chip_at(img, lt, Q.pill("1.5 V", Q.BLUE, int(u(40))), CX + u(200), CY - u(60), c.at("មួយក្បៀសប្រាំវ៉ុល"))
        chip_at(img, lt, Q.pill("+", Q.RED, int(u(34))), CX - u(150), CY - u(170), c.at("ប៉ូលបូក"))
        chip_at(img, lt, Q.pill("−", Q.INK, int(u(34))), CX - u(150), CY + u(170), c.at("ប៉ូលដក"))
        ti = c.at("វាដូចធុងទឹក")
        if lt > ti:
            ix, iy = (CX + 520, CY) if HZ else (CX, CY - u(390))
            tanks(img, lt, ix, iy, 0.42 * U * ease_out(seg(lt, ti, ti + 0.35)) + 0.01, 0.85, 0.3, 0, 0)
            chip_at(img, lt, Q.pill("Valve closed", Q.RED, int(u(26))), ix, iy - u(130), ti + 0.3)
    else:
        circuit(img, lt, CX, CY, wk, dots, 0.7 * dots)
        chip_at(img, lt, Q.pill("Closed circuit · សៀគ្វីបិទជុំ", Q.GREEN, int(u(32))), CX, CY - u(330), t_wire + 0.5)


# ---------------------------------------------------------------- 09 bulb math, 10 power, 11 why four, 12 outro
def s_bulb_math(img, lt, c, second=False):
    title(img, lt, "1.5 V · 0.2 A")
    cy = CY - (40 if HZ else u(150))
    circuit(img, lt, CX, cy, 1, 1, 1, w=u(560), h=u(300) if HZ else u(340))
    t_pill = 0.0 if second else c.at("សូន្យក្បៀសពីរអំពែរ")
    chip_at(img, lt, Q.pill("0.2 A", Q.PURPLE, int(u(34))), CX, cy - (150 if HZ else u(170)) - u(45), t_pill)
    yb = CY + u(230) if not HZ else CY + 250
    cw = int(u(440) if not HZ else 420)
    card1 = Q.card((("1.5 V", Q.BLUE), ("1 C → 1.5 J", None)), cw, int(u(34)), Q.BLUE)
    x1, x2 = CX - (u(235) if not HZ else 240), CX + (u(235) if not HZ else 240)
    if second:
        put(img, card1, x1, yb)
        chip_at(img, lt, Q.card((("0.2 A", Q.PURPLE), ("0.2 C / s", None)), cw, int(u(34)), Q.PURPLE), x2, yb,
                c.at("សូន្យក្បៀសពីរគូឡុំ"))
    else:
        chip_at(img, lt, card1, x1, yb, c.at("មួយក្បៀសប្រាំវ៉ុល", after="អំពែរ"))


def s_power(img, lt, c):
    title(img, lt, "អានុភាព · Power")
    on = 0.75 + 0.25 * math.sin(lt * 6)
    dy, _ = Q.bob(lt, 2, 8)
    bx, by = (CX - 470, CY + 20) if HZ else (CX, CY - u(250))
    ex, eq_y = (CX + 230, CY - 150) if HZ else (CX, CY + u(120))
    put(img, Q.soft_shadow(u(160), u(30)), bx, by + u(210))
    put(img, Q.bulb(int(u(200)), on), bx, by + dy)
    sz = int(u(62) if not HZ else 58)
    t0 = c.at("មួយក្បៀសប្រាំ")
    Q.eq_row(img, ex, eq_y, [("1.5 V", Q.BLUE), ("×", Q.INK), ("0.2 A", Q.PURPLE)], lt, t0, sz, stagger=0.45)
    t1 = c.at("ស្មើនឹង")
    Q.eq_row(img, ex, eq_y + u(100), [("=", Q.INK), ("0.3 J/s", Q.ORANGE)], lt, t1, sz)
    t2 = c.at("ឬសូន្យក្បៀសបីវ៉ាត់")
    chip_at(img, lt, Q.pill("= 0.3 W", Q.ORANGE, int(u(56)), fill=Q.ORANGE), ex, eq_y + u(220), t2)


CHECK = [("V · ផ្គូផ្គងថ្ម និងអំពូល", Q.BLUE, "វ៉ុល ជួយ"), ("A · អំពូលទាញចរន្តប៉ុន្មាន", Q.PURPLE, "អំពែរ ប្រាប់"),
         ("Ω · សមាសធាតុទប់ចរន្តកម្រិតណា", Q.TEAL, "អូម ប្រាប់"), ("W · ថាមពលប្រើក្នុងមួយវិនាទី", Q.ORANGE, "ហើយវ៉ាត់")]


def s_why_four(img, lt, c):
    title(img, lt, "ហេតុអ្វីវាស់ដាច់ពីគ្នា?")
    w = int(u(860) if not HZ else 900)
    for k, (lab, col, say) in enumerate(CHECK):
        t = c.at(say)
        y = CY - u(300) + k * u(150) if not HZ else 260 + k * 150
        x = CX + (u(60) if not HZ else 140)
        done = lt >= t + 0.25
        put(img, Q.check_row(lab, w, col, int(u(34)), done), x, y, alpha=0.45 + 0.55 * ease_out(seg(lt, t - 0.2, t)),
            scale=1.0 + 0.06 * (pop(lt, t + 0.25) - 1 if done else 0))
    guide(img, lt, point=(CX - u(300), CY - u(300) + min(3, sum(lt >= c.at(s) for _, _, s in CHECK)) * u(150)),
          x=S["lay"]["guide"][0] if HZ else 90)


def s_outro(img, lt, c):
    title(img, lt, "ថ្មមួយ ផ្គត់ផ្គង់បានប៉ុន្មាន?", size=52)
    dy, rot = Q.bob(lt, 3, 10)
    put(img, Q.soft_shadow(u(220), u(40)), CX, CY + u(260))
    put(img, Q.battery(int(u(400))), CX, CY + dy, rot=rot)
    chip_at(img, lt, Q.pill("Watt-hour (Wh) ?", Q.ORANGE, int(u(44))), CX, CY - u(320), c.at("វ៉ាត់ម៉ោង"))
    chip_at(img, lt, Q.pill("វីដេអូបន្ទាប់ →", Q.BLUE, int(u(34))), *((CX + 330, CY + 120) if HZ else (CX, CY + u(360))), c.at("ចាំមើល"))
    guide(img, lt, wave=1.0 if lt > c.at("ចាំមើល") else 0.0)


SCENES = {"hook": s_hook, "volt_def": s_volt_def, "tanks_closed": s_tanks_closed, "tanks_open": s_tanks_open,
          "map_volt": map_scene(0, "វ៉ុល · Volt"), "map_amp": map_scene(1, "អំពែរ · Ampere"),
          "map_ohm": map_scene(2, "អូម · Ohm"), "map_watt": map_scene(3, "វ៉ាត់ · Watt"),
          "battery": s_battery, "bulb_math": s_bulb_math,
          "bulb_math2": lambda img, lt, c: s_bulb_math(img, lt, c, second=True), "power": s_power, "why_four": s_why_four, "outro": s_outro}


def CUES(c):
    sc, out = c["line"]["scene"], []
    if sc == "hook":
        out += [(c.at(s) - 0.1, "pop", -11) for s in SAY]
    elif sc == "tanks_open":
        out += [(c.at("បើករ៉ូបីនេ"), "click", -9), (c.at("រហាត់ទឹក"), "whoosh", -16)]
    elif sc.startswith("map_"):
        k = ["map_volt", "map_amp", "map_ohm", "map_watt"].index(sc)
        out += [(c.at(SAY[k]) - 0.15, "pop", -10)]
    elif sc == "battery":
        out += [(c.at("មួយក្បៀសប្រាំវ៉ុល"), "pop", -11), (c.at("តសៀគ្វី") + 0.7, "click", -9)]
    elif sc == "power":
        out += [(c.at("ឬសូន្យក្បៀសបីវ៉ាត់"), "ding", -14)]
    elif sc == "why_four":
        out += [(c.at(s) + 0.25, "tick", -9) for _, _, s in CHECK]
    elif sc == "outro":
        out += [(c.at("វ៉ាត់ម៉ោង"), "pop", -10)]
    return out
