"""Scenes for ohm_law (V = I × R, P = V × I, 6 V / 3 Ω example), motion style 6 `quantum`.
Reuses the water-tank / circuit / layout helpers of elec_units/eu_scenes.py (K)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "elec_units"))
import eu_scenes as K  # noqa: E402
import quantum_theme as Q  # noqa: E402
from quantum_theme import seg, ease_out, ease_io, pop, put  # noqa: E402

title, chip_at, u = K.title, K.chip_at, K.u


def setup(state):
    K.setup(state)


def C(): return K.CX, K.CY


def HZ(): return K.HZ


# ---------------------------------------------------------------- 00 hook, 01 intro, 02 formula
TRIO = [("V = ?", Q.BLUE, "វ៉ុល"), ("A = ?", Q.PURPLE, "ចរន្ត"), ("Ω = ?", Q.TEAL, "រេស៊ីស្តង់")]


def s_hook(img, lt, c):
    cx, cy = C()
    title(img, lt, "ដឹងពីរ រកទីបី", size=60)
    known = {0: "V = 6", 1: "A = 2"}
    t_law = c.at("ច្បាប់អូម")
    for k, (lab, col, say) in enumerate(TRIO):
        x = cx + (k - 1) * (u(320) if not HZ() else 380)
        y = cy - u(200)
        t = c.at(say)
        txt = known.get(k, lab) if lt > t + 0.6 else lab
        if k == 2 and lt > t_law + 0.2:
            txt = "Ω = 3"
        chip_at(img, lt, Q.pill(txt, col, int(u(46)), fill=col if (k < 2 and lt > t + 0.6) or (k == 2 and lt > t_law + 0.2) else Q.WHITE), x, y, t - 0.1)
    if lt > t_law - 0.1:
        put(img, Q.pill("Ohm's Law · ច្បាប់អូម", Q.ORANGE, int(u(54)), fill=Q.ORANGE), cx, cy + u(60), scale=pop(lt, t_law - 0.1))
    dy, rot = Q.bob(lt, 0, 10)
    put(img, Q.resistor(int(u(260))), cx, cy + u(300) + dy, rot=rot * 2)
    K.guide(img, lt, point=(cx - u(320), cy - u(200)) if not HZ() else (cx - 380, cy - 200))


def triangle(img, lt, cx, cy, s, t0, alpha=1.0):
    """Ohm triangle: V on top, I × R below."""
    k = ease_out(seg(lt, t0, t0 + 0.5)) * alpha
    if k <= 0:
        return
    w, h = 520 * s, 420 * s
    lay = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = Q.ImageDraw.Draw(lay)
    pts = [(cx, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    d.polygon(pts, fill=Q.PANEL + (int(235 * k),), outline=Q.INK + (int(255 * k),), width=max(4, int(6 * s)))
    d.line((cx - w * 0.3, cy + h * 0.08, cx + w * 0.3, cy + h * 0.08), fill=Q.INK + (int(255 * k),), width=max(3, int(5 * s)))
    d.line((cx, cy + h * 0.08, cx, cy + h / 2), fill=Q.INK + (int(255 * k),), width=max(3, int(5 * s)))
    img.alpha_composite(lay)
    put(img, Q.text("V", int(90 * s), Q.BLUE), cx, cy - h * 0.12, alpha=k)
    put(img, Q.text("I", int(84 * s), Q.PURPLE), cx - w * 0.2, cy + h * 0.3, alpha=k)
    put(img, Q.text("R", int(84 * s), Q.TEAL), cx + w * 0.2, cy + h * 0.3, alpha=k)


def s_intro(img, lt, c):
    cx, cy = C()
    title(img, lt, "ច្បាប់អូម · Ohm's Law")
    triangle(img, lt, cx, cy - u(80), U(), 0.2)
    lab = [("តង់ស្យុង (V)", Q.BLUE, "តង់ស្យុង"), ("ចរន្ត (A)", Q.PURPLE, "ចរន្ត"), ("រេស៊ីស្តង់ (Ω)", Q.TEAL, "រេស៊ីស្តង់")]
    xs = [(-u(300), -u(330)), (-u(300), u(230)), (u(300), u(230))] if not HZ() else [(-480, -150), (-480, 150), (480, 150)]
    for (txt, col, say), (dx, dy) in zip(lab, xs):
        chip_at(img, lt, Q.pill(txt, col, int(u(32))), cx + dx, cy + dy, c.at(say))
    t_p = c.at("អានុភាព")
    chip_at(img, lt, Q.pill("P = V × I  (W)", Q.ORANGE, int(u(38)), fill=Q.ORANGE), cx + (u(250) if not HZ() else 480),
            cy - (u(330) if not HZ() else 150), t_p)


def U(): return 0.85 if HZ() else 1.0


def s_formula(img, lt, c):
    cx, cy = C()
    title(img, lt, "រូបមន្ត")
    sz = int(u(84) if not HZ() else 80)
    t0 = c.at("តង់ស្យុង")
    Q.eq_row(img, cx, cy - u(120), [("V", Q.BLUE), ("=", Q.INK), ("I", Q.PURPLE), ("×", Q.INK), ("R", Q.TEAL)], lt, t0, sz,
             gap=28, stagger=0.4)
    t1 = c.at("ឬសរសេរ")
    Q.eq_row(img, cx, cy + u(80), [("I", Q.PURPLE), ("=", Q.INK), ("V", Q.BLUE), ("÷", Q.INK), ("R", Q.TEAL)], lt, t1 + 0.4,
             sz, gap=28, stagger=0.35)
    chip_at(img, lt, Q.pill("ឬ · or", Q.GREY, int(u(30))), cx, cy - u(20), t1)
    K.guide(img, lt, point=(cx - u(250), cy - u(120)))


# ---------------------------------------------------------------- 03-05 symbol rows (tanks + table)
ROWS = [("V", Q.BLUE, "តង់ស្យុង · វ៉ុល (V)", "ទឹក · ភាពខុសគ្នានៃកម្ពស់ទឹក", "វ៉ុល"),
        ("I", Q.PURPLE, "ចរន្ត · អំពែរ (A)", "ទឹក · ទឹកហូរ ក្នុងមួយវិនាទី", "អំពែរ"),
        ("R", Q.TEAL, "រេស៊ីស្តង់ · អូម (Ω)", "ទឹក · បើករ៉ូបីនេតិច ទឹកហូរពិបាក", "អូម")]


def sym_scene(k):
    def s(img, lt, c):
        cx, cy = C()
        title(img, lt, ROWS[k][2].split(" · ")[0] + " · " + ROWS[k][0])
        st = 0.62 if not HZ() else 0.9
        tcx, tcy = (cx, cy - u(370)) if not HZ() else (520, cy + 10)
        if k == 0:
            K.tanks(img, lt, tcx, tcy, st, 0.85, 0.3, 0, 0, dh=0.6 + 0.4 * math.sin(lt * 5) ** 2)
        elif k == 1:
            K.tanks(img, lt, tcx, tcy, st, 0.8, 0.36, 1, 1)
        else:
            v = 1 - 0.6 * ease_io(seg(lt, 0.4, 1.4))
            K.tanks(img, lt, tcx, tcy, st, 0.8, 0.36, v, v * 0.6, thin=v)
        x0, y0, gap = (1390, 380, 150) if HZ() else (cx, cy - u(40), u(140))
        for j in range(k + 1):
            sym, col, l1, l2, say = ROWS[j]
            spr = Q.table_row(sym, col, l1, l2, int(u(940)) if not HZ() else 860, 28 if not HZ() else 26, j == k)
            if j == k:
                chip_at(img, lt, spr, x0, y0 + j * gap, c.at(say) - 0.2)
            else:
                put(img, spr, x0, y0 + j * gap, alpha=0.55, scale=0.92)
    return s


# ---------------------------------------------------------------- 06/07 change one thing
def arrow(img, x, y, up, col, size, k):
    if k <= 0:
        return
    put(img, Q.text("↑" if up else "↓", size, col), x, y, scale=pop(k, 0), alpha=min(1.0, k * 3))  # (unused)


def change_scene(which):
    def s(img, lt, c):
        cx, cy = C()
        title(img, lt, "I = V ÷ R")
        sz = int(u(72))
        ey = cy - u(380) if not HZ() else 300
        ex = cx if not HZ() else 1450
        Q.eq_row(img, ex, ey, [("I", Q.PURPLE), ("=", Q.INK), ("V", Q.BLUE), ("÷", Q.INK), ("R", Q.TEAL)], lt, 0.05, sz,
                 gap=26, stagger=0.0)
        gap = u(240) if not HZ() else 210
        px = {"I": ex - gap, "V": ex, "R": ex + gap}
        py = ey + u(105)
        if which == "V":
            t_up = c.at("បង្កើនវ៉ុល"); t_i = c.at("ចរន្តនឹងកើន")
            chip_at(img, lt, Q.pill("R ដដែល", Q.TEAL, int(u(30))), px["R"], py, c.at("រេស៊ីស្តង់នៅដដែល"))
            chip_at(img, lt, Q.pill("V ↑", Q.BLUE, int(u(34)), fill=Q.BLUE), px["V"], py, t_up)
            chip_at(img, lt, Q.pill("I ↑", Q.PURPLE, int(u(34)), fill=Q.PURPLE), px["I"], py, t_i)
            rise = ease_io(seg(lt, c.at("បង្កើនភាពខុសគ្នា"), c.at("បង្កើនភាពខុសគ្នា") + 1.2))
            hl, open_k, thin = 0.72 + 0.23 * rise, 1.0, 0.6 + 0.4 * rise
        else:
            t_up = c.at("បង្កើនរេស៊ីស្តង់"); t_i = c.at("ចរន្តនឹងថយ")
            chip_at(img, lt, Q.pill("V ដដែល", Q.BLUE, int(u(30))), px["V"], py, c.at("វ៉ុលនៅដដែល"))
            chip_at(img, lt, Q.pill("R ↑", Q.TEAL, int(u(34)), fill=Q.TEAL), px["R"], py, t_up)
            chip_at(img, lt, Q.pill("I ↓", Q.PURPLE, int(u(34)), fill=Q.PURPLE), px["I"], py, t_i)
            close = ease_io(seg(lt, c.at("បិទរ៉ូបីនេ"), c.at("បិទរ៉ូបីនេ") + 1.0))
            hl, open_k, thin = 0.85, 1 - 0.55 * close, 1 - 0.55 * close
        tcx, tcy = (cx, cy + u(60)) if not HZ() else (720, cy + 20)
        K.tanks(img, lt, tcx, tcy, 0.95 if not HZ() else 0.95, hl, 0.3, open_k, thin, thin=thin)
        K.guide(img, lt, point=(tcx - u(220), tcy - u(60)), x=None)
    return s


# ---------------------------------------------------------------- 08/09 power
def s_power(img, lt, c):
    cx, cy = C()
    title(img, lt, "វ៉ាត់ ចូលមកត្រង់ណា?")
    chip_at(img, lt, Q.pill("Where does the watt fit?", Q.ORANGE, int(u(34))), cx, cy - u(330), 0.2)
    t0 = c.at("អានុភាព ស្មើនឹង")
    Q.eq_row(img, cx, cy - u(120), [("P", Q.ORANGE), ("=", Q.INK), ("V", Q.BLUE), ("×", Q.INK), ("I", Q.PURPLE)], lt, t0,
             int(u(90) if not HZ() else 84), gap=30, stagger=0.4)
    chip_at(img, lt, Q.pill("អានុភាព · Power (W)", Q.ORANGE, int(u(36)), fill=Q.ORANGE), cx, cy + u(40), c.at("វាស់ជាវ៉ាត់"))
    dy, rot = Q.bob(lt, 2, 8)
    if not HZ():
        put(img, Q.bulb(int(u(150)), 0.8), cx, cy + u(300) + dy)
    K.guide(img, lt, point=(cx - u(260), cy - u(120)))


def s_power_why(img, lt, c):
    cx, cy = C()
    title(img, lt, "J/C × C/s = W")
    t1, t2 = c.at("វ៉ុល ប្រាប់"), c.at("អំពែរ ប្រាប់")
    tw = c.at("គុណទាំងពីរ")
    ey = cy - u(340) if not HZ() else 260
    ex = cx if not HZ() else 1340
    sz = int(u(56) if not HZ() else 50)
    Q.eq_row(img, ex, ey, [("V = J / C", Q.BLUE)], lt, t1, sz)
    Q.eq_row(img, ex, ey + u(90), [("A = C / s", Q.PURPLE)], lt, t2, sz)
    Q.eq_row(img, ex, ey + u(190), [("J / C", Q.BLUE), ("×", Q.INK), ("C / s", Q.PURPLE), ("=", Q.INK), ("J / s", Q.ORANGE),
                                     ("=", Q.INK), ("W", Q.ORANGE)], lt, tw, sz, gap=14, stagger=0.3)
    tcx, tcy = (cx, cy + u(240)) if not HZ() else (520, cy + 40)
    st = 0.62 if not HZ() else 0.85
    tr = c.at("រហាត់ទឹក")
    K.tanks(img, lt, tcx, tcy, st, 0.8, 0.36, 1, 1, wheel=ease_out(seg(lt, tr - 0.3, tr + 0.2)), wheel_spin=lt * 400)


# ---------------------------------------------------------------- 10/11 worked example
def ex_circuit(img, lt, cx, cy, heat=0.0):
    w, h = (u(620), u(380)) if not HZ() else (600, 330)
    pts = K.loop_pts(cx, cy, w, h)
    lay = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = Q.ImageDraw.Draw(lay)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d.line((*a, *b), fill=(150, 160, 182, 255), width=max(6, int(u(9))))
    img.alpha_composite(lay)
    Q.dots_along(img, pts, lt, speed=200, gap=u(56), r=u(9))
    put(img, Q.battery(int(u(280)), "6 V"), pts[0][0], cy)
    rx, ry = cx + w * 0.1, pts[0][1]
    if heat > 0:
        g = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
        r = u(150) * (0.7 + 0.3 * heat)
        Q.ImageDraw.Draw(g).ellipse((rx - r * 1.4, ry - r, rx + r * 1.4, ry + r), fill=(255, 110, 40, int(150 * heat)))
        img.alpha_composite(g.filter(Q.ImageFilter.GaussianBlur(u(40))))
        for k in range(3):                                   # rising heat waves
            ph = (lt * 0.8 + k / 3) % 1
            yy = ry - u(60) - ph * u(120)
            xx = rx + (k - 1) * u(70)
            lay2 = Q.Image.new("RGBA", img.size, (0, 0, 0, 0))
            dd = Q.ImageDraw.Draw(lay2)
            pts2 = [(xx + u(12) * math.sin(j * 0.9 + lt * 5), yy - j * u(8)) for j in range(8)]
            dd.line(pts2, fill=(240, 100, 40, int(255 * heat * (1 - ph))), width=max(3, int(u(5))))
            img.alpha_composite(lay2)
    put(img, Q.resistor(int(u(200))), rx, ry)
    put(img, Q.pill("3 Ω", Q.TEAL, int(u(30))), rx, ry - u(75))
    return pts


def s_ex_current(img, lt, c):
    cx, cy = C()
    title(img, lt, "ឧទាហរណ៍ · 6 V + 3 Ω")
    ccy = cy - u(170) if not HZ() else cy - 60
    ex_circuit(img, lt, cx if not HZ() else 700, ccy)
    t = c.at("ចរន្ត ស្មើនឹង")
    card_x, card_y = (cx, cy + u(250)) if not HZ() else (1450, cy - 60)
    chip_at(img, lt, Q.card((("ជំហាន ១ · Step 1", Q.PURPLE), ("I = V ÷ R", None), ("I = 6 ÷ 3 = 2 A", Q.PURPLE)),
                            int(u(600)) if not HZ() else 520, int(u(36)), Q.PURPLE), card_x, card_y, t)
    chip_at(img, lt, Q.pill("2 C / s", Q.PURPLE, int(u(32))), (cx if not HZ() else 700), ccy + u(230), c.at("មានន័យថា"))


def s_ex_power(img, lt, c):
    cx, cy = C()
    title(img, lt, "ឧទាហរណ៍ · 6 V + 3 Ω")
    ccy = cy - u(170) if not HZ() else cy - 60
    heat = ease_io(seg(lt, c.at("កម្តៅ") - 1.5, c.at("កម្តៅ")))
    ex_circuit(img, lt, cx if not HZ() else 700, ccy, heat)
    card_x, card_y = (cx, cy + u(250)) if not HZ() else (1450, cy - 60)
    chip_at(img, lt, Q.card((("ជំហាន ២ · Step 2", Q.ORANGE), ("P = V × I", None), ("P = 6 × 2 = 12 W", Q.ORANGE)),
                            int(u(600)) if not HZ() else 520, int(u(36)), Q.ORANGE), card_x, card_y, 0.15)
    chip_at(img, lt, Q.pill("12 J / s → កម្តៅ", Q.RED, int(u(32))), (cx if not HZ() else 1450),
            (cy + u(440)) if not HZ() else cy + 150, c.at("ដប់ពីរជូល"))


def s_outro(img, lt, c):
    cx, cy = C()
    title(img, lt, "សាកគណនាខ្លួនឯង!")
    chip_at(img, lt, Q.pill("ដឹងពីរ → រកទីបី", Q.TEAL, int(u(40)), fill=Q.TEAL), cx, cy - u(330), 0.1)
    t = c.at("សាកគណនា")
    chip_at(img, lt, Q.card((("Quiz", Q.BLUE), ("6 V · 6 Ω", None), ("I = ?", Q.BLUE)), int(u(520)), int(u(44)), Q.BLUE),
            cx + (u(60) if not HZ() else 0), cy - u(40), t)
    chip_at(img, lt, Q.pill("សរសេរចម្លើយខាងក្រោម ↓", Q.ORANGE, int(u(32))), cx, cy + u(220), c.at("សរសេរចម្លើយ"))
    K.guide(img, lt, wave=1.0 if lt > c.at("សរសេរចម្លើយ") else 0.0)


SCENES = {"hook": s_hook, "intro": s_intro, "formula": s_formula, "sym_v": sym_scene(0), "sym_i": sym_scene(1),
          "sym_r": sym_scene(2), "more_v": change_scene("V"), "more_r": change_scene("R"), "power": s_power,
          "power_why": s_power_why, "ex_current": s_ex_current, "ex_power": s_ex_power, "outro": s_outro}


def CUES(c):
    sc, out = c["line"]["scene"], []
    if sc == "hook":
        out += [(c.at(s) - 0.1, "pop", -11) for _, _, s in TRIO] + [(c.at("ច្បាប់អូម"), "ding", -13)]
    elif sc == "formula":
        out += [(c.at("តង់ស្យុង"), "pop", -11), (c.at("ឬសរសេរ") + 0.4, "pop", -11)]
    elif sc.startswith("sym_"):
        out += [(c.at(ROWS[["sym_v", "sym_i", "sym_r"].index(sc)][4]) - 0.2, "pop", -10)]
    elif sc == "more_v":
        out += [(c.at("ចរន្តនឹងកើន"), "pop", -10)]
    elif sc == "more_r":
        out += [(c.at("ចរន្តនឹងថយ"), "pop", -10)]
    elif sc == "ex_current":
        out += [(c.at("ចរន្ត ស្មើនឹង"), "pop", -10)]
    elif sc == "ex_power":
        out += [(c.at("ដប់ពីរជូល"), "ding", -14)]
    elif sc == "outro":
        out += [(c.at("សាកគណនា"), "pop", -10)]
    return out
