"""SeksaaHub promo scenes. Reuses margin/scenes.py primitives with SeksaaHub branding."""
import functools, math, os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "margin"))
import numpy as np
from PIL import Image, ImageDraw
import scenes as M
from scenes import (W, H, font, ease, ease_out, ease_out_back, clamp01, paste_alpha, draw_text, text_w,
                    card, pill, phone, header, count_text)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); from contact import PHONE, EMAIL, WEBSITE  # noqa: E402

# ---------------------------------------------------------------- brand (from seksaahub.com CSS)
NAVY = (15, 42, 84)        # #0F2A54
GOLD = (242, 183, 5)       # #F2B705
AMBER = (230, 168, 0)      # #E6A800
BLUE = (91, 141, 239)      # #5B8DEF
COPPER = (196, 118, 47)    # #C4762F
TEAL = (16, 150, 140)
RED = (239, 68, 68)        # #ef4444
CREAM = (250, 248, 243)    # #FAF8F3
MUTED = (110, 118, 135)
WHITE = (255, 255, 255)
CAP = {"teach": (1, BLUE), "assess": (2, AMBER), "track": (3, COPPER), "collaborate": (4, TEAL)}

M.LOGO = D / "assets" / "seksaahub_logo.png"
M.logo.cache_clear()
M.DARK = NAVY
M.CAPTION_BG = NAVY
M.BEZEL = NAVY
M.STEP_COLORS = {1: BLUE, 2: AMBER, 3: COPPER, 4: TEAL}
MARK = D / "assets" / "seksaahub_mark.png"
LANG = os.environ.get("PROMO_LANG", "kh")   # "en" → English on-screen text (LinkedIn)


def tr(kh, en):
    return en if LANG == "en" else kh


@functools.lru_cache(maxsize=None)
def mark(h):
    m = Image.open(MARK).convert("RGBA")
    return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def _base():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(CREAM) * (1 - g) + np.array((241, 237, 226)) * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def background(t):
    img = _base().copy()
    for i, (r, c, s, cx, cy, dr) in enumerate([
        (620, (170, 195, 245), 0.75, -60, 80, 40),
        (560, (250, 215, 120), 0.55, 1150, 950, 50),
        (420, (190, 205, 235), 0.45, 150, 1350, 35)]):
        dx = dr * math.sin(t * 0.35 + i * 2.1)
        dy = dr * math.cos(t * 0.28 + i * 1.3)
        img.alpha_composite(M._glow(r, c, s), (int(cx - r + dx), int(cy - r + dy)))
    return img


# ---------------------------------------------------------------- icons
def icon(kind, size, color):
    """Simple flat app icon: white glyph on a coloured rounded tile."""
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.26), fill=color + (255,))
    w = WHITE + (255,)
    u = s / 100
    if kind == "video":
        d.rounded_rectangle((20 * u, 32 * u, 64 * u, 68 * u), radius=int(7 * u), fill=w)
        d.polygon([(66 * u, 50 * u), (82 * u, 36 * u), (82 * u, 64 * u)], fill=w)
    elif kind == "chat":
        d.rounded_rectangle((20 * u, 24 * u, 80 * u, 64 * u), radius=int(12 * u), fill=w)
        d.polygon([(32 * u, 62 * u), (30 * u, 80 * u), (48 * u, 62 * u)], fill=w)
    elif kind == "sheet":
        d.rectangle((22 * u, 22 * u, 78 * u, 78 * u), outline=w, width=max(2, int(6 * u)))
        for k in (40.7, 59.3):
            d.line((22 * u, k * u, 78 * u, k * u), fill=w, width=max(2, int(5 * u)))
            d.line((k * u, 22 * u, k * u, 78 * u), fill=w, width=max(2, int(5 * u)))
    elif kind == "mail":
        d.rectangle((18 * u, 30 * u, 82 * u, 72 * u), fill=w)
        d.line((18 * u, 30 * u, 50 * u, 54 * u, 82 * u, 30 * u), fill=color + (255,), width=max(2, int(6 * u)))
    elif kind == "send":
        d.polygon([(18 * u, 48 * u), (82 * u, 22 * u), (66 * u, 80 * u), (46 * u, 60 * u)], fill=w)
        d.polygon([(46 * u, 60 * u), (82 * u, 22 * u), (40 * u, 76 * u)], fill=color + (255,))
    elif kind == "files":
        d.polygon([(18 * u, 30 * u), (40 * u, 30 * u), (46 * u, 38 * u), (82 * u, 38 * u), (82 * u, 74 * u), (18 * u, 74 * u)], fill=w)
    elif kind == "check":
        d.line((28 * u, 52 * u, 44 * u, 68 * u, 74 * u, 34 * u), fill=w, width=max(3, int(10 * u)), joint="curve")
    elif kind == "chart":
        for j, hh in enumerate((26, 42, 58)):
            d.rectangle(((22 + j * 20) * u, (78 - hh) * u, (36 + j * 20) * u, 78 * u), fill=w)
    elif kind == "spark":
        c, r = 50 * u, 30 * u
        d.polygon([(c, c - r), (c + 8 * u, c - 8 * u), (c + r, c), (c + 8 * u, c + 8 * u),
                   (c, c + r), (c - 8 * u, c + 8 * u), (c - r, c), (c - 8 * u, c - 8 * u)], fill=w)
    elif kind == "heart":
        d.ellipse((20 * u, 26 * u, 52 * u, 58 * u), fill=w); d.ellipse((48 * u, 26 * u, 80 * u, 58 * u), fill=w)
        d.polygon([(22 * u, 48 * u), (78 * u, 48 * u), (50 * u, 80 * u)], fill=w)
    elif kind == "cap":
        d.polygon([(50 * u, 24 * u), (86 * u, 40 * u), (50 * u, 56 * u), (14 * u, 40 * u)], fill=w)
        d.rectangle((32 * u, 48 * u, 68 * u, 68 * u), fill=w)
    elif kind == "school":
        d.polygon([(50 * u, 18 * u), (82 * u, 40 * u), (18 * u, 40 * u)], fill=w)
        d.rectangle((24 * u, 42 * u, 76 * u, 80 * u), fill=w)
        d.rectangle((44 * u, 58 * u, 56 * u, 80 * u), fill=color + (255,))
    elif kind == "board":
        d.rectangle((18 * u, 22 * u, 82 * u, 62 * u), outline=w, width=max(2, int(6 * u)))
        d.line((50 * u, 62 * u, 36 * u, 82 * u), fill=w, width=max(2, int(6 * u)))
        d.line((50 * u, 62 * u, 64 * u, 82 * u), fill=w, width=max(2, int(6 * u)))
    return img


# real tool names, generic icons (no third-party logos)
TOOLS = [("video", "Zoom", (45, 140, 255)), ("video", "Google Meet", (0, 137, 123)),
         ("send", "Telegram", (42, 171, 238)), ("sheet", "Excel", (33, 115, 70)),
         ("files", "Google Drive", (250, 170, 30))]
SCATTER = [(250, 520), (800, 480), (540, 700), (230, 900), (830, 900)]
RING = [(540 + 300 * math.sin(2 * math.pi * i / 5), 735 - 290 * math.cos(2 * math.pi * i / 5)) for i in range(5)]


def _tool_tile(img, i, cx, cy, alpha=1.0, scale=1.0, badge=None):
    kind, label, col = TOOLS[i]
    s = int(150 * scale)
    if s < 4:
        return
    ic = icon(kind, s, col)
    paste_alpha(img, ic, (cx - s / 2, cy - s / 2), alpha)
    if scale > 0.6:
        draw_text(img, (cx, cy + s / 2 + 26), label, font(28, "SemiBold"), NAVY, alpha, anchor="mm")
    if badge:
        b = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.ellipse((0, 0, 55, 55), fill=RED + (255,))
        bd.text((28, 28), badge, font=font(28, "Bold"), fill=WHITE, anchor="mm")
        paste_alpha(img, b, (cx + s / 2 - 34, cy - s / 2 - 22), alpha)


# ---------------------------------------------------------------- scenes
def scene_chaos(img, lt, dur):
    header(img, None, "YOUR STACK TODAY", NAVY, "Five apps. Five logins.", tr("កម្មវិធីប្រាំ • ចូលប្រាំដង", "Scattered across your stack"), RED, lt, 64)
    for i, (x, y) in enumerate(SCATTER):
        st = 0.2 + i * 0.25
        k = ease_out_back((lt - st) / 0.45)
        bob = 10 * math.sin(lt * 2.4 + i * 1.7)
        badge = str((i * 3 + int(lt * 1.5)) % 9 + 1) if lt > st + 0.8 else None
        _tool_tile(img, i, x, y + bob, clamp01((lt - st) / 0.25), max(0.01, k), badge)


def scene_broken(img, lt, dur):
    header(img, None, "HARD TO TRACK. HARD TO SET UP.", RED, "Your tools don't work together.", tr("ពិបាកតាមដាន • ពិបាកដំឡើង មែនទេ?", "Hard to track. Hard to set up. Right?"), RED, lt, 56)
    k = ease(clamp01(lt / 0.8))
    pos = [(SCATTER[i][0] + (RING[i][0] - SCATTER[i][0]) * k, SCATTER[i][1] + (RING[i][1] - SCATTER[i][1]) * k) for i in range(5)]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = clamp01((lt - 0.8) / 0.4)
    for i in range(5):
        x0, y0 = pos[i]; x1, y1 = pos[(i + 1) % 5]
        n = 9
        for j in range(n):  # dashed line
            if j % 2 == 0:
                d.line((x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, x0 + (x1 - x0) * (j + 1) / n,
                        y0 + (y1 - y0) * (j + 1) / n), fill=RED + (int(170 * a),), width=6)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        r = 16
        d.line((mx - r, my - r, mx + r, my + r), fill=RED + (int(255 * a),), width=8)
        d.line((mx - r, my + r, mx + r, my - r), fill=RED + (int(255 * a),), width=8)
    img.alpha_composite(lay)
    for i in range(5):
        _tool_tile(img, i, *pos[i], 1.0, 0.8)
    a2 = clamp01((lt - 1.2) / 0.4)
    c = card(300, 150)
    cd = ImageDraw.Draw(c)
    cd.text((180, 95), "Student data?", font=font(34, "Bold"), fill=NAVY, anchor="mm")
    cd.text((180, 140), tr("ព័ត៌មានសិស្ស?", "Scattered"), font=font(30, "Bold"), fill=RED, anchor="mm")
    shake = 6 * math.sin(lt * 30) * max(0, 1 - (lt - 1.2) / 0.8) if lt > 1.2 else 0
    paste_alpha(img, c, (540 - 180 + shake, 735 - 105), a2)


def scene_does(img, lt, dur):
    tq = dur * 0.5   # VO asks "why not one solution?" first, then names SeksaaHub
    if lt < tq:
        header(img, None, "WHY NOT ONE SOLUTION?", BLUE, "Why not one solution?", tr("ហេតុអ្វីមិនប្រើដំណោះស្រាយតែមួយ?", "With every tool you need"), BLUE, lt, 64)
        for i in range(5):
            _tool_tile(img, i, *RING[i], 1.0, 0.8 + 0.03 * math.sin(lt * 4 + i))
        return
    lt -= tq
    header(img, None, "THE SOLUTION", BLUE, "SEKSAAHUB does.", "One platform. Four capabilities.", BLUE, lt, 72)
    # tools fly into the hub
    k = ease(clamp01(lt / 0.9))
    for i in range(5):
        x = RING[i][0] + (540 - RING[i][0]) * k
        y = RING[i][1] + (560 - RING[i][1]) * k
        _tool_tile(img, i, x, y, 1 - clamp01((lt - 0.6) / 0.3), 0.8 * (1 - 0.7 * k))
    kh = ease_out_back((lt - 0.75) / 0.6)
    if lt > 0.75:
        hub = card(240, 240)
        hub.alpha_composite(mark(170), (30 + (240 - mark(170).width) // 2, 30 + 35))
        sz = max(1, int(hub.width * kh))
        hs = hub.resize((sz, sz), Image.LANCZOS)
        paste_alpha(img, hs, (540 - sz / 2, 560 - sz / 2), clamp01((lt - 0.75) / 0.2))
    for j, (name, (step, col)) in enumerate(CAP.items()):
        st = 1.3 + j * max(0.2, dur * 0.06)
        kk = ease_out_back((lt - st) / 0.45)
        a = clamp01((lt - st) / 0.2)
        cw, ch = 210, 200
        c = card(cw, ch)
        c.alpha_composite(icon({"teach": "video", "assess": "spark", "track": "chart", "collaborate": "chat"}[name], 90, col),
                          (30 + (cw - 90) // 2, 30 + 22))
        ImageDraw.Draw(c).text((30 + cw / 2, 30 + 160), name.capitalize(), font=font(32, "Bold"), fill=NAVY, anchor="mm")
        x = 540 - (4 * cw + 3 * 16) / 2 + j * (cw + 16)
        paste_alpha(img, c, (x - 30, 760 - 30 + (1 - kk) * 50), a)


def _cap_header(name, img, lt, title, sub):
    step, col = CAP[name]
    header(img, step, f"{step} · {name.upper()}", col, title, sub, col, lt, 72)
    return col


def scene_teach(img, lt, dur):
    col = _cap_header("teach", img, lt, "Live HD classes", tr("បង្រៀនផ្ទាល់ ក្នុងវេទិកាតែមួយ", "Right inside one platform"), )
    # big live-class window
    a = clamp01((lt - 0.1) / 0.3)
    k = ease_out_back((lt - 0.1) / 0.6)
    ww, wh = 940, 560
    win = card(ww, wh, fill=(18, 28, 48))
    wd = ImageDraw.Draw(win)
    ox, oy = 30, 30
    # teacher main tile
    wd.rounded_rectangle((ox + 20, oy + 20, ox + 640, oy + 420), radius=22, fill=(46, 66, 104, 255))
    wd.ellipse((ox + 270, oy + 110, ox + 390, oy + 230), fill=(240, 200, 160, 255))
    wd.rounded_rectangle((ox + 220, oy + 240, ox + 440, oy + 420), radius=60, fill=BLUE + (255,))
    wd.rounded_rectangle((ox + 36, oy + 372, ox + 236, oy + 408), radius=12, fill=(0, 0, 0, 140))
    wd.text((ox + 52, oy + 390), "Teacher · Dara", font=font(24, "SemiBold"), fill=WHITE, anchor="lm")
    # students grid
    for i in range(4):
        x0 = ox + 660 + (i % 2) * 135
        y0 = oy + 20 + (i // 2) * 135
        ki = clamp01((lt - 0.6 - i * 0.2) / 0.3)
        wd.rounded_rectangle((x0, y0, x0 + 125, y0 + 125), radius=16, fill=(46, 66, 104, int(255 * ki)))
        wd.ellipse((x0 + 40, y0 + 25, x0 + 85, y0 + 70), fill=((240, 200, 160), (210, 170, 130), (230, 190, 150), (200, 160, 120))[i] + (int(255 * ki),))
        wd.rounded_rectangle((x0 + 25, y0 + 78, x0 + 100, y0 + 125), radius=24, fill=((91, 141, 239), (242, 183, 5), (16, 150, 140), (196, 118, 47))[i] + (int(255 * ki),))
    wd.text((ox + 790, oy + 320), "+24 students", font=font(30, "Bold"), fill=WHITE, anchor="mm")
    # controls
    for j in range(4):
        cx = ox + 330 + (j - 1.5) * 90
        wd.ellipse((cx - 30, oy + 470, cx + 30, oy + 530), fill=((RED if j == 3 else (60, 80, 120)) + (255,)))
    # badges
    live = pill("● LIVE", RED, 26)
    win.alpha_composite(live, (ox + 36, oy + 36))
    win.alpha_composite(pill("HD", BLUE, 26), (ox + 36 + live.width + 10, oy + 36))
    if lt > 1.0:
        blink = 1 if int(lt * 2) % 2 == 0 else 0.35
        secs = int(lt * 7) + 754
        rec = pill(f"● REC {secs // 60:02d}:{secs % 60:02d}", (180, 30, 40), 24)
        rec.putalpha(rec.getchannel("A").point(lambda v: int(v * blink)))
        win.alpha_composite(rec, (ox + 640 - rec.width - 16, oy + 36))
    paste_alpha(img, win, (540 - ww / 2 - 30, 400 - 30 + (1 - k) * 60), a)
    # recorded card
    st = max(2.0, dur * 0.6)
    k2 = ease_out_back((lt - st) / 0.5)
    a2 = clamp01((lt - st) / 0.25)
    if a2 > 0:
        c = card(620, 110)
        cd = ImageDraw.Draw(c)
        c.alpha_composite(icon("check", 70, TEAL), (30 + 22, 30 + 20))
        cd.text((30 + 112, 30 + 38), "Recorded automatically", font=font(32, "Bold"), fill=NAVY, anchor="lm")
        cd.text((30 + 112, 30 + 80), tr("ថតទុក មើលឡើងវិញបានគ្រប់ពេល", "Students rewatch anytime"), font=font(28, "Bold"), fill=TEAL, anchor="lm")
        paste_alpha(img, c, (540 - 310 - 30, 925 - 30 + (1 - k2) * 40), a2)


def scene_assess(img, lt, dur):
    col = _cap_header("assess", img, lt, "AI quizzes in seconds", tr("AI បង្កើតសំណួរ និងដាក់ពិន្ទុ", "Generated and auto-graded"))

    def screen(s):
        d = ImageDraw.Draw(s)
        sw = s.width
        d.rounded_rectangle((18, 100, sw - 18, 170), radius=16, fill=WHITE + (255,))
        d.text((40, 135), "lesson-3.pdf", font=font(28, "SemiBold"), fill=NAVY, anchor="lm")
        k = clamp01((lt - 0.6) / 0.6)
        d.rounded_rectangle((sw - 150, 115, sw - 30, 155), radius=20, fill=AMBER + (int(255 * k),))
        d.text((sw - 90, 135), "AI", font=font(24, "Bold"), fill=WHITE + (int(255 * k),), anchor="mm")
        y = 190
        for i, q in enumerate(["Q1. What is a variable?", "Q2. True or False: 5 > 3", "Q3. Solve: 2x + 4 = 10"]):
            st = 1.0 + i * 0.45
            a = clamp01((lt - st) / 0.3)
            d.rounded_rectangle((18, y, sw - 18, y + 120), radius=16, fill=(255, 255, 255, int(255 * a)))
            d.text((36, y + 32), q, font=font(25, "SemiBold"), fill=NAVY + (int(255 * a),), anchor="lm")
            for j in range(2):
                d.rounded_rectangle((36 + j * 190, y + 62, 36 + j * 190 + 175, y + 102), radius=12, fill=(236, 240, 248, int(255 * a)))
            if lt > st + 1.6:
                d.ellipse((sw - 76, y + 14, sw - 36, y + 54), fill=TEAL + (255,))
                d.line((sw - 66, y + 34, sw - 58, y + 43, sw - 45, y + 24), fill=WHITE + (255,), width=5)
            y += 134
        if lt > 3.2:
            ka = clamp01((lt - 3.2) / 0.4)
            d.rounded_rectangle((18, y + 4, sw - 18, y + 74), radius=16, fill=AMBER + (int(255 * ka),))
            d.text((sw / 2, y + 39), "Auto-graded · 9/10", font=font(28, "Bold"), fill=WHITE + (int(255 * ka),), anchor="mm")

    k = ease_out_back((lt - 0.1) / 0.6)
    phone(img, (540, 728 + (1 - k) * 80), 0.86, screen, clamp01((lt - 0.1) / 0.3))


def scene_track(img, lt, dur):
    col = _cap_header("track", img, lt, "Every student, at a glance", tr("សៀវភៅពិន្ទុ • ផ្ទាំងវឌ្ឍនភាព", "Grade books • Progress dashboards"))

    def screen(s):
        d = ImageDraw.Draw(s)
        sw = s.width
        d.text((26, 112), "GRADE BOOK · CLASS 10A", font=font(22, "Bold"), fill=MUTED, anchor="lm")
        rows = [("Dara", 92), ("Sophea", 85), ("Vanna", 74), ("Kosal", 58), ("Malis", 88)]
        y = 140
        for i, (n, sc) in enumerate(rows):
            kk = ease_out(clamp01((lt - 0.5 - i * 0.2) / 0.9))
            colr = TEAL if sc >= 80 else (AMBER if sc >= 65 else RED)
            d.rounded_rectangle((18, y, sw - 18, y + 92), radius=16, fill=WHITE + (255,))
            d.ellipse((34, y + 22, 82, y + 70), fill=(220, 228, 245, 255))
            d.text((58, y + 46), n[0], font=font(24, "Bold"), fill=NAVY, anchor="mm")
            d.text((100, y + 30), n, font=font(26, "SemiBold"), fill=NAVY, anchor="lm")
            d.text((sw - 36, y + 30), f"{sc * kk:.0f}%", font=font(26, "Bold"), fill=colr, anchor="rm")
            d.rounded_rectangle((100, y + 58, sw - 36, y + 70), radius=6, fill=(232, 236, 244, 255))
            bw = (sw - 136) * sc / 100 * kk
            if bw > 2:
                d.rounded_rectangle((100, y + 58, 100 + max(12, bw), y + 70), radius=6, fill=colr + (255,))
            y += 102

    k = ease_out_back((lt - 0.1) / 0.6)
    phone(img, (540, 728 + (1 - k) * 80), 0.86, screen, clamp01((lt - 0.1) / 0.3))


def _bubble(d, x, y, w, text, f, fill, fg, right=False):
    lines, cur = [], ""
    for word in text.split(" "):
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) <= w - 40 or not cur:
            cur = t
        else:
            lines.append(cur); cur = word
    lines.append(cur)
    h = len(lines) * int(f.size * 1.45) + 30
    bw = max(d.textlength(l, font=f) for l in lines) + 40
    x0 = x + (w - bw if right else 0)
    d.rounded_rectangle((x0, y, x0 + bw, y + h), radius=22, fill=fill)
    for i, l in enumerate(lines):
        d.text((x0 + 20, y + 15 + i * int(f.size * 1.45)), l, font=f, fill=fg)
    return h


def scene_collaborate(img, lt, dur):
    col = _cap_header("collaborate", img, lt, "Support that never sleeps", tr("គ្រូជំនួយ AI 24/7 • ការជូនដំណឹង", "AI tutor 24/7 • Instant alerts"))

    def screen(s):
        d = ImageDraw.Draw(s)
        sw = s.width
        d.rounded_rectangle((18, 100, sw - 18, 160), radius=16, fill=TEAL + (255,))
        d.text((40, 130), "AI Tutor", font=font(28, "Bold"), fill=WHITE, anchor="lm")
        d.text((sw - 40, 130), "24/7", font=font(28, "Bold"), fill=WHITE, anchor="rm")
        f = font(25, "SemiBold")
        y = 190
        msgs = [("It's 11pm. How do I start Q3?", True), ("Let's go step by step. What do you need to get alone first?", False),
                ("2x?", True), ("Yes! So what can you subtract from both sides?", False)]
        for i, (m, me) in enumerate(msgs):
            st = 0.5 + i * max(0.6, dur * 0.12)
            if lt > st:
                h = _bubble(d, 18, y, sw - 36, m, f, (BLUE if me else WHITE) + (255,), WHITE if me else NAVY, right=me)
                y += h + 14

    k = ease_out_back((lt - 0.1) / 0.6)
    phone(img, (540, 728 + (1 - k) * 80), 0.86, screen, clamp01((lt - 0.1) / 0.3))
    # push notification drops in
    st = max(2.0, dur * 0.55)
    kn = ease_out_back((lt - st) / 0.5)
    if lt > st:
        c = card(700, 110)
        cd = ImageDraw.Draw(c)
        c.alpha_composite(mark(60), (30 + 24, 30 + 25))
        cd.text((30 + 120, 30 + 38), "SEKSAAHUB · now", font=font(24, "SemiBold"), fill=MUTED, anchor="lm")
        cd.text((30 + 120, 30 + 78), "New quiz posted: Algebra 3", font=font(30, "Bold"), fill=NAVY, anchor="lm")
        paste_alpha(img, c, (540 - 350 - 30, 395 - 30 - (1 - kn) * 120), clamp01((lt - st) / 0.2))


def scene_ai(img, lt, dur):
    header(img, None, "PLUS", GOLD, "AI that teaches with you", tr("មិនមែនជំនួសអ្នកទេ", "— not instead of you."),
           tr(BLUE, AMBER), lt, 64)
    if LANG != "en":  # English already says it in the subline
        draw_text(img, (70, 380), "— not instead of you.", font(44, "Bold"), AMBER, clamp01((lt - 0.4) / 0.4), anchor="lm")
    cols = [("AI handles", tr("AI ជួយ", "the busywork"), AMBER, ["Auto-grading", "Quiz drafts"]),
            ("You focus on", tr("អ្នកផ្តោតលើ", "what matters"), BLUE, ["Teaching", "Your students"])]
    for j, (t, kh, c_, items) in enumerate(cols):
        st = 0.6 + j * 0.4
        k = ease_out_back((lt - st) / 0.5)
        a = clamp01((lt - st) / 0.25)
        cw, ch = 440, 300
        c = card(cw, ch)
        cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((30, 30, 30 + cw, 30 + 80), radius=30, fill=c_ + (255,))
        cd.rectangle((30, 80, 30 + cw, 110), fill=c_ + (255,))
        cd.text((30 + cw / 2, 30 + 40), t, font=font(36, "Bold"), fill=WHITE, anchor="mm")
        cd.text((30 + cw / 2, 30 + 125), kh, font=font(30, "Bold"), fill=c_, anchor="mm")
        for i, it in enumerate(items):
            cd.ellipse((30 + 50, 30 + 175 + i * 60, 30 + 74, 30 + 199 + i * 60), fill=c_ + (255,))
            cd.text((30 + 92, 30 + 187 + i * 60), it, font=font(32, "SemiBold"), fill=NAVY, anchor="lm")
        paste_alpha(img, c, (90 + j * 460 - 30, 450 - 30 + (1 - k) * 50), a)
    st = max(2.2, dur * 0.55)
    a = clamp01((lt - st) / 0.3)
    k = ease_out_back((lt - st) / 0.5)
    if a > 0:
        cw, ch = 900, 250
        c = card(cw, ch)
        cd = ImageDraw.Draw(c)
        f = font(28, "SemiBold")
        h = _bubble(cd, 60, 50, cw - 60, "What's the answer to Q3?", f, BLUE + (255,), WHITE, right=True)
        _bubble(cd, 60, 60 + h, cw - 160, "Let's think it through: what do we know first?", f, (236, 240, 248, 255), NAVY)
        cd.text((30 + cw - 30, 30 + ch - 26), "Hints, not answers", font=font(24, "Bold"), fill=AMBER, anchor="rm")
        paste_alpha(img, c, (540 - cw / 2 - 30, 790 - 30 + (1 - k) * 40), a)


def _chip_xs(widths, gap=24):
    """Left x of each chip: laid out by real width, centred on the frame."""
    total = sum(widths) + gap * (len(widths) - 1)
    xs, x = [], W / 2 - total / 2
    for w in widths:
        xs.append(x); x += w + gap
    return xs


def scene_who(img, lt, dur):
    header(img, None, "BUILT FOR YOU", NAVY, "One stop for every educator", tr("សម្រាប់អង្គការរបស់អ្នក", "Built for your organization"), BLUE, lt, 60)
    tiles = [("heart", "NGOs", tr("អង្គការ NGO", "Community learning"), (230, 90, 110)), ("cap", "Universities", tr("សាកលវិទ្យាល័យ", "Higher education"), BLUE),
             ("school", "Schools", tr("សាលារៀន", "Primary & secondary"), TEAL), ("board", "Training Centers", tr("មជ្ឈមណ្ឌលបណ្តុះបណ្តាល", "Skills & upskilling"), AMBER)]
    cw, ch = 440, 220
    for i, (ik, en, kh, c_) in enumerate(tiles):
        st = 0.3 + i * max(0.2, dur * 0.09)
        k = ease_out_back((lt - st) / 0.5)
        a = clamp01((lt - st) / 0.25)
        c = card(cw, ch)
        cd = ImageDraw.Draw(c)
        c.alpha_composite(icon(ik, 96, c_), (30 + 30, 30 + 30))
        cd.text((30 + 150, 30 + 72), en, font=font(36 if len(en) < 14 else 31, "Bold"), fill=NAVY, anchor="lm")
        cd.text((30 + 30, 30 + 175), kh, font=font(30, "Bold"), fill=c_, anchor="lm")
        x = 90 + (i % 2) * (cw + 20)
        y = 400 + (i // 2) * (ch + 22)
        paste_alpha(img, c, (x - 30, y - 30 + (1 - k) * 50), a)
    chips = [pill(t, NAVY, 30) for t in [tr("ខ្មែរ + English", "Khmer + English"), "iOS + Android", "Web"]]
    for j, (p, x) in enumerate(zip(chips, _chip_xs([c.width for c in chips]))):
        st = max(1.6, dur * 0.6) + j * 0.2
        paste_alpha(img, p, (x, 905 + (1 - ease_out_back((lt - st) / 0.4)) * 30), clamp01((lt - st) / 0.2))


def scene_proof(img, lt, dur):
    header(img, None, "TRUSTED", NAVY, "Already in daily use", tr("កំពុងប្រើប្រាស់រួចហើយ", "And growing every month"), TEAL, lt, 64)
    stats = [(500, "Students", tr("សិស្ស", "learning"), BLUE), (50, "Educators", tr("អ្នកអប់រំ", "teaching"), TEAL), (10, "Partner orgs", tr("អង្គការដៃគូ", "on board"), AMBER)]
    for i, (v, en, kh, c_) in enumerate(stats):
        st = 0.3 + i * 0.3
        k = ease_out_back((lt - st) / 0.5)
        kc = ease_out(clamp01((lt - st) / 1.2))
        a = clamp01((lt - st) / 0.25)
        cw, ch = 290, 330
        c = card(cw, ch)
        cd = ImageDraw.Draw(c)
        cd.text((30 + cw / 2, 30 + 115), f"{v * kc:.0f}+", font=font(92, "Bold"), fill=c_, anchor="mm")
        cd.text((30 + cw / 2, 30 + 215), en, font=font(34, "Bold"), fill=NAVY, anchor="mm")
        cd.text((30 + cw / 2, 30 + 270), kh, font=font(32, "Bold"), fill=c_, anchor="mm")
        paste_alpha(img, c, (90 + i * 305 - 30, 430 - 30 + (1 - k) * 50), a)
    draw_text(img, (540, 870), "Used every day since 2024", font(36, "SemiBold"), MUTED, clamp01((lt - 1.4) / 0.4), anchor="mm")


def scene_endcard(img, lt, dur):
    k = ease_out_back(lt / 0.6)
    lg = M.logo(110)
    s = max(0.05, k)
    lgs = lg.resize((max(1, int(lg.width * s)), max(1, int(lg.height * s))), Image.LANCZOS)
    paste_alpha(img, lgs, ((W - lgs.width) / 2, 300 + (lg.height - lgs.height) / 2), clamp01(lt / 0.3))
    k1 = ease_out(clamp01((lt - 0.25) / 0.5))
    draw_text(img, (W / 2, 520 + (1 - k1) * 40), "Your tools. Together.", font(70, "Bold"), NAVY, clamp01((lt - 0.25) / 0.3), anchor="mm")
    draw_text(img, (W / 2, 605 + (1 - k1) * 40), "Teach • Assess • Track • Collaborate", font(38, "SemiBold"), BLUE,
              clamp01((lt - 0.4) / 0.3), anchor="mm")
    if lt > 0.7:
        k3 = ease_out_back((lt - 0.7) / 0.5)
        pulse = 1 + 0.035 * math.sin((lt - 1.2) * 2 * math.pi * 1.1) if lt > 1.2 else k3
        bw, bh = 640 * pulse, 140 * pulse
        b = Image.new("RGBA", img.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((W / 2 - bw / 2, 700, W / 2 + bw / 2, 700 + bh), radius=int(bh / 2), fill=GOLD + (255,))
        bd.text((W / 2, 700 + bh * 0.36), "Book a Demo  →", font=font(54, "Bold"), fill=NAVY, anchor="mm")
        bd.text((W / 2, 700 + bh * 0.72), tr("កក់ការបង្ហាញផលិតផល", "See SeksaaHub live"), font=font(32, "Bold"), fill=NAVY, anchor="mm")
        img.alpha_composite(b)
    for j, t in enumerate([WEBSITE, EMAIL, PHONE + "  •  Telegram"]):
        draw_text(img, (W / 2, 925 + j * 62), t, font(44 if j == 0 else 38, "Bold" if j == 0 else "SemiBold"),
                  NAVY if j == 0 else MUTED, clamp01((lt - 1.0 - j * 0.15) / 0.4), anchor="mm")


SCENES = {
    "chaos": scene_chaos, "broken": scene_broken, "does": scene_does,
    "teach": scene_teach, "assess": scene_assess, "track": scene_track, "collaborate": scene_collaborate,
    "ai": scene_ai, "who": scene_who, "proof": scene_proof, "endcard": scene_endcard,
}
