"""What is JavaScript? (JavaScript course, lesson 2, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase.
Drawing helpers come from lesson 1 (js_programming/jsp_scenes.py), so the course looks like one series.
Browsers are shown by name only (no logos of other companies).
"""
import functools, json, math, pathlib, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).resolve().parent
sys.path.append(str(D.parent / "js_programming"))
import jsp_scenes as K  # noqa: E402
from jsp_scenes import (B, CCOL, DARK, GREY, LEAD, NAVY, P, PAD, RED, STEEL, YEL, H, W, arrow, art, badge, bits, bob, code,  # noqa: E402
                        corner, face, gear, ghost, heading, logo, monitor, panel, person, pill, table, txt, window)
from bright_theme import GOLD, INK, LILAC, MINT, ORANGE, SKY, WHITE, ease_io, ease_out, pop, put, seg  # noqa: E402,F401

HOLD = {"what": .5, "action": .9, "can_do": .8, "no_reload": .8, "login": 1.1, "login_how": 1.0, "browsers": .6, "engine": .8,
        "result": .9, "why": .4, "build": .5, "future": .7, "summary": .8, "outro": .7}   # extra seconds after the voice
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES, CUES = K.NOTES, set()     # read by the tests
PALE, FIELD, OKGREEN = (238, 242, 250), (246, 248, 252), (60, 175, 110)


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- website parts
def rect(img, x, y, w, h, fill, r=14, ow=5, k=1.0, out=INK):
    if k > .01 and w >= 1 and h >= 1: put(img, B.box(int(w), int(h), r, fill, out, ow, 0), x, y, k)


def reload_icon(img, x, y, r=17, col=NAVY, rot=0.0):
    p = P(2 * r + 16, 2 * r + 16); c = r + 8
    p.arc((c - r, c - r, c + r, c + r), 20, 310, col, 5)
    a = math.radians(310); ex, ey = c + r * math.cos(a), c + r * math.sin(a)
    p.poly([(ex - 10, ey - 6), (ex + 9, ey - 9), (ex + 4, ey + 11)], col, 0)
    put(img, p.done(), x, y, rot=rot)


def browser(img, x, y, w, h, k=1.0, url="my-website", bar=SKY):
    """Browser window, centre (x, y). The page area starts 80 px under its top edge."""
    if k <= .01: return
    s = B.box(int(w), int(h), 30, WHITE).copy(); d = ImageDraw.Draw(s)
    top = B.box(int(w), 110, 30, bar, shadow=0).crop((0, 0, int(w), 76)); s.alpha_composite(top, (0, 0))
    d.rectangle((3, 74, w - 4, 80), fill=INK + (255,))
    for i, c in enumerate((RED, GOLD, MINT)): s.alpha_composite(B.box(24, 24, 12, c, ow=3, shadow=0), (28 + i * 34, 27))
    s.alpha_composite(B.box(int(w - 260), 44, 22, WHITE, ow=4, shadow=0), (200, 17))
    put(s, B.text(url, 26, NAVY, "Medium"), 200 + (w - 260) / 2, 38)
    put(img, s, x + B.SHADOW / 2, y + B.SHADOW / 2, k)
    if k > .95: reload_icon(img, x + (160 - w / 2) * k, y + (39 - h / 2) * k)


def button(img, x, y, w, h, s, fill=ORANGE, fg=WHITE, press=0.0, k=1.0, size=40):
    kk = k * (1 - .08 * press); panel(img, x, y, w, h, kk, fill, int(h * .32)); txt(img, s, x, y, size, fg, kk)


def cursor(img, lt, keys, clicks=()):
    """Mouse arrow moving through keys (t, x, y); a ring opens at every click time."""
    if lt < keys[0][0]: return
    x, y = keys[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if lt >= t0:
            e = ease_io(seg(lt, t0, t1)); x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    down = 1.0
    for c in clicks:
        q = seg(lt, c, c + .45)
        if 0 < q < 1:
            r = 16 + 60 * q; p = P(160, 160); p.el(80, 80, r, fill=None, ow=7, out=(254, 16, 112)); put(img, p.done(), x, y, 1, 1 - q)
        if abs(lt - c) < .12: down = .85
    p = P(80, 100)
    p.poly([(8, 8), (8, 74), (25, 59), (37, 88), (50, 82), (38, 54), (60, 52)], WHITE, 6)
    put(img, p.done(), x + 32 * down, y + 42 * down, down)


def press(lt, t): return max(0.0, 1 - abs(lt - t) / .14)


def typed(s, lt, t0, t1): return s[:int(round(len(s) * seg(lt, t0, t1)))]


def picture(w, h, live, lt):
    """Landscape: grey and still, or in colour with the sun and a cloud moving."""
    p = P(int(w), int(h)); g = lambda c, s: c if live else s  # noqa: E731
    p.rr((3, 3, w - 3, h - 3), 16, g((190, 225, 255), GREY), 0)
    sy = h * (.32 + (.05 * math.sin(lt * 2.4) if live else 0)); p.el(w * .78, sy, h * .13, fill=g(GOLD, (205, 212, 224)), ow=0)
    cx = w * (.3 + (.13 * math.sin(lt * 1.3) if live else 0))
    for dx, r in ((-.07, .07), (0, .1), (.07, .07)): p.el(cx + dx * w, h * .25, h * r, fill=g(WHITE, (238, 241, 246)), ow=0)
    p.poly([(6, h - 6), (w * .33, h * .42), (w * .64, h - 6)], g(MINT, (190, 198, 212)), 0)
    p.poly([(w * .4, h - 6), (w * .68, h * .55), (w - 6, h - 6)], g((60, 140, 110), (172, 182, 199)), 0)
    p.d.rounded_rectangle(p._s((3, 3, w - 3, h - 3)), 16 * P.Z, outline=INK, width=6 * P.Z)
    return p.done()


def site(img, x, y, w, h, live, lt, liked=0.0, t_live=0.0):
    """Simple web page inside browser(x, y, w, h). live = moves and has colour. liked = pop scale of the heart."""
    cy = y + 38; col = (lambda c: c) if live else (lambda c: (196, 203, 216))
    txt(img, "My Website", x - w * .27, y - h * .5 + 134, 42, NAVY if live else STEEL)
    for i in range(3): rect(img, x + w * (.16 + i * .12), y - h * .5 + 134, w * .09, 18, col((SKY, MINT, LILAC)[i]), 9, 0)
    iw, ih = w * .44, h * .52
    put(img, picture(iw, ih, live, lt), x - w * .24, cy + h * .1, 1 + (.05 * math.exp(-(lt - t_live) * 5) if live and lt > t_live else 0))
    for i, q in enumerate((1, .86, .94, .6)):
        g = (.5 + .5 * ease_out(seg(lt, t_live + i * .12, t_live + .5 + i * .12))) if live else 1
        L = w * .38 * q; rect(img, x + w * .05 + L * g / 2, cy - h * .13 + i * h * .075, L * g, 20, col((150, 165, 190)), 10, 0)
    bx, by = x + w * .24, cy + h * .27
    return bx, by


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "ចាវ៉ាស្គ្រីប", dur)
    put(img, B.starburst(345, 20, YEL), W / 2, 750, 1, rot=lt * 4)
    pill(img, "Introduction to JavaScript", W / 2, 120, 46, NAVY)
    txt(img, "តើ JavaScript ជាអ្វី?", W / 2, 290, 122, NAVY, B.squash(lt, q, .5, .14)[1])
    put(img, monitor("happy"), W / 2, 740 + bob(lt, 0, 5), .95)
    hop = 34 * abs(math.sin((lt - q) * 5)) * (1 - seg(lt, q + .6, q + 1.6)) if lt > q else 0
    for i, (s, x, y, c) in enumerate((("</>", 330, 560, SKY), ("{ }", 1590, 560, GOLD), ("let", 330, 840, MINT), ("( );", 1590, 840, LILAC))):
        yy = y + bob(lt, i, 14) - hop; panel(img, x, yy, 250, 170, 1, c); code(img, s, x, yy, 72, INK)
    for j, x in enumerate((420, 1500)): B.confetti(img, lt, q + j * .15, x, 520, 18, .8, 3 + j)


def s_what(img, lt, dur):
    t0, t1, t2 = at("what", "គេហទំព័រ", dur), at("what", "មានចលនា", dur), at("what", "ឆ្លើយតប", dur) + .3
    heading(img, "តើ JavaScript ជាអ្វី?", 1)
    live = lt > t1; x, y, w, h = W / 2, 545, 1240, 660
    browser(img, x, y, w, h, 1, bar=SKY if live else STEEL)
    bx, by = site(img, x, y, w, h, live, lt, t_live=t1)
    on = lt > t2
    button(img, bx, by, 300, 96, "Hello!" if on else "Click", (MINT if on else ORANGE) if live else STEEL, WHITE, press(lt, t2),
           1 + (.03 * math.sin(lt * 6) if live and not on else 0))
    pill(img, "JavaScript" if live else "Static Website", 330, 160, 40, GOLD if live else GREY, INK, pop(lt, t1) if live else 1)
    cursor(img, lt, [(t1 + .2, 1500, 960), (t2 - .1, bx + 40, by + 10), (t2 + 1, bx + 40, by + 10), (t2 + 1.8, bx + 170, by + 120)], (t2,))
    if on:
        for i in range(5):
            q = (lt - t2) * .55 - i * .13
            if 0 < q < 1: put(img, B.icon("heart", 60, (254, 16, 112)), bx - 130 + i * 62, by - 60 - 230 * q, 1, 1 - q)
    pill(img, "JavaScript = Interactive Websites", W / 2, 970, 52, NAVY, WHITE, pop(lt, t0))


def s_action(img, lt, dur):
    ts = [at("action", c, dur) for c in ("ចុចប៊ូតុង", "បំពេញ", "រំកិល")]; tj = at("action", "នោះមានន័យថា", dur)
    ts[0] -= .25; te = max(ts[2] + 1.6, tj)
    heading(img, "JavaScript ក្នុង Website", 1)
    xs, y = (340, 960, 1580), 530
    for i, (x, name) in enumerate(zip(xs, ("Button Click", "Form Input", "Slider Movement"))):
        k = pop(lt, ts[i] - .35)
        if k < 1: ghost(img, x, y, 560, 600, lt, 30)
        if k > .01:
            browser(img, x, y, 560, 600, k, bar=(SKY, GOLD, LILAC)[i]); txt(img, name, x, y + 238 * k, 44, NAVY, k)
    c1, c2 = ts[0] + .45, ts[0] + 1.0
    if pop(lt, ts[0] - .35) > .95:
        n = (lt > c1) + (lt > c2)
        code(img, str(n), xs[0], y - 100, 130, (STEEL, SKY, MINT)[n], 1 + .4 * max(press(lt, c1 + .1), press(lt, c2 + .1)))
        button(img, xs[0], y + 90, 300, 100, "Click", ORANGE, WHITE, max(press(lt, c1), press(lt, c2)))
    if pop(lt, ts[1] - .35) > .95:
        s = typed("Dara", lt, ts[1] + .15, ts[1] + .9); x = xs[1]
        rect(img, x, y + 90, 430, 96, FIELD, 18); code(img, s or " ", x - 190, y + 90, 48, INK, 1, True) if s else None
        if int(lt * 2.5) % 2 == 0: rect(img, x - 182 + len(s) * 29.5, y + 90, 5, 54, INK, 1, 0)
        if s: txt(img, f"Hello, {s}!", x, y - 90, 66, MINT)
        else: txt(img, "Name", x, y - 90, 60, STEEL)
    if pop(lt, ts[2] - .35) > .95:
        q = ease_io(seg(lt, ts[2] + .2, ts[2] + 1.3)); q = q if lt < te + .3 else .75 + .25 * math.cos((lt - te - .3) * 2)
        x = xs[2]; r = 40 + 70 * q; col = tuple(int(a + (b - a) * q) for a, b in zip(SKY, (254, 16, 112)))
        rect(img, x, y - 90, 2 * r, 2 * r, col, int(r), 6)
        rect(img, x, y + 110, 420, 26, PALE, 13); L = 420 * max(.07, q); rect(img, x - 210 + L / 2, y + 110, L, 26, LILAC, 13)
        kx = x - 195 + 390 * q; rect(img, kx, y + 110, 62, 62, WHITE, 31, 7)
    keys = [(ts[0] - .1, 620, 900), (c1 - .08, xs[0] + 40, y + 100), (ts[1] - .1, xs[0] + 40, y + 100), (ts[1] + .15, xs[1] + 150, y + 120),
            (ts[2] - .2, xs[1] + 150, y + 120), (ts[2] + .15, xs[2] - 195, y + 112)]
    if lt < ts[2] + .2: cursor(img, lt, keys, (c1, c2, ts[1] + .12))
    elif lt < te + .3: cursor(img, lt, [(0, kx, y + 112)])
    else: cursor(img, lt, [(0, kx, y + 112)])
    k = pop(lt, tj)
    if k > 0:
        pill(img, "JavaScript កំពុងធ្វើការ", W / 2, 965, 54, NAVY, WHITE, k)
        for s in (-1, 1): put(img, gear(56, GOLD if s < 0 else MINT), W / 2 + s * 480, 965, k, rot=s * lt * 80)


CAN = [("ប៊ូតុង", "Make Buttons Work", SKY), ("បង្ហាញ", "Show / Hide Information", GOLD), ("គណនា", "Calculate Results", MINT)]


def s_can_do(img, lt, dur):
    ts = [at("can_do", c[0], dur) - .15 for c in CAN]; ts[0] = .15
    n = sum(lt > t for t in ts) - 1
    heading(img, "តើ JavaScript អាចធ្វើអ្វីបាន?", 1)
    x, y, w, h = 560, 600, 900, 720; browser(img, x, y, w, h, 1, bar=CAN[max(0, n)][2])
    for i, (_, s, c) in enumerate(CAN):
        k = pop(lt, ts[i]); yy = 370 + i * 230
        if k < 1: ghost(img, 1450, yy, 760, 170, lt, 30)
        if k > .01:
            panel(img, 1450, yy, 760, 170, k, c, 30); txt(img, s, 1450, yy, 48, INK, k)
            put(img, badge("ok", 42), 1450 + 365, yy - 80, pop(lt, (ts[i + 1] if i < 2 else ts[2] + 1.3)))
    t = lt - ts[max(0, n)]; cy = y + 40
    if n <= 0:
        c = .85; on = t > c
        if on: put(img, B.starburst(190, 16, YEL), x, cy - 90, pop(t, c), rot=lt * 14)
        put(img, art("bulb") if on else _off_bulb(), x, cy - 80, 1.35)
        button(img, x, cy + 200, 330, 110, "ON" if on else "OFF", MINT if on else STEEL, WHITE, press(t, c), size=52)
        cursor(img, t, [(.05, x + 330, cy + 290), (c - .1, x + 60, cy + 215), (9, x + 60, cy + 215)], (c,))
    elif n == 1:
        span = max(1.2, ts[2] - ts[1]); show = seg(t, .15, .4) - seg(t, span * .68, span * .68 + .2)
        hid = t > span * .68 + .1
        button(img, x, cy - 220, 330, 100, "Show" if hid or t < .15 else "Hide", ORANGE, WHITE, max(press(t, .15), press(t, span * .68)), size=46)
        if show > .02:
            hh = int(340 * ease_out(show)); rect(img, x, cy - 130 + hh / 2, 700, max(30, hh), (255, 244, 205), 22, 6)
            if show > .9:
                put(img, picture(230, 200, True, lt), x - 190, cy + 40)
                for i, q in enumerate((1, .8, .92)): rect(img, x - 40 + 175 * q, cy - 15 + i * 55, 350 * q, 24, STEEL, 12, 0)
        else: rect(img, x, cy + 40, 700, 340, PALE, 22, 0)
        cursor(img, lt, [(0, x + 70, cy - 200)], (ts[1] + .15, ts[1] + span * .68))
    else:
        s = "12+8"; full = typed(s, t, .1, .7); eq = t > 1.0
        rect(img, x, cy - 200, 640, 130, DARK, 22, 6); code(img, "20" if eq else (full or "0"), x, cy - 198, 84, (150, 240, 205), 1 + .25 * press(t, 1.05))
        for i, c in enumerate("789+456-123=" ):
            bx, by = x - 240 + i % 4 * 160, cy - 60 + i // 4 * 120
            hot = (c == "=" and abs(t - 1.0) < .15) or any(c == s[j] and abs(t - .1 - .6 * (j + .5) / 4) < .09 for j in range(4))
            rect(img, bx, by, 138, 100, GOLD if hot else ORANGE if c in "+-=" else FIELD, 20, 5); code(img, c, bx, by, 50, INK)


def _off_bulb():
    p = P(260, 220); p.rr((104, 146, 156, 196), 10, STEEL).el(130, 92, 62, fill=GREY).line([(110, 100), (130, 120), (150, 100)], INK, 6)
    return p.line([(130, 120), (130, 148)], INK, 6).done()


def s_no_reload(img, lt, dur):
    t = max(.75, at("no_reload", "ភ្លាមៗ", dur) - .2); tr = at("no_reload", "ដោយមិនចាំបាច់", dur)
    heading(img, "ឆ្លើយតបភ្លាមៗ", 1)
    x, y, w, h = W / 2, 540, 1280, 640; browser(img, x, y, w, h, 1, bar=MINT)
    put(img, picture(600, 420, True, lt), x - 270, y + 42)
    on = lt > t; hx, hy = x + 330, y - 30
    put(img, B.icon("heart", 190, (254, 16, 112) if on else (205, 212, 224)), hx, hy, 1 + .35 * press(lt, t + .15))
    code(img, "100" if on else "99", hx, hy + 165, 92, INK, 1 + .25 * press(lt, t + .15))
    txt(img, "Likes", hx, hy + 250, 40, STEEL)
    cursor(img, lt, [(.1, x + 560, y + 330), (t - .12, hx + 30, hy + 20), (t + .7, hx + 30, hy + 20), (t + 1.3, hx + 170, hy + 170)], (t,))
    if on: B.confetti(img, lt, t, hx, hy, 14, .5)
    k = pop(lt, tr)
    if k > 0:                       # the reload button of the browser stays still
        rx, ry = x - w / 2 + 160, y - h / 2 + 39; q = P(170, 170); q.el(85, 85, 44 + 4 * math.sin(lt * 6), fill=None, ow=9, out=RED)
        put(img, q.done(), rx, ry, k); put(img, badge("no", 32), rx + 46, ry - 46, pop(lt, tr + .2))
        pill(img, "No Page Reload", W / 2, 965, 60, RED, WHITE, k)


def s_login(img, lt, dur):
    tc, te = at("login", "ខុស", dur), at("login", "បង្ហាញសារ", dur); te = max(te, tc + .45)
    err = lt > te
    heading(img, "ឧទាហរណ៍៖ Login", 1)
    put(img, person("confused" if err else "happy"), 330, 836 + bob(lt, 1, 4), 1.15)
    x, y, w, h = 1190, 600, 1080, 780
    shake = 14 * math.sin((lt - te) * 45) * max(0, 1 - (lt - te) / .45) if err else 0
    browser(img, x, y, w, h, 1, "my-website/login"); fx = x + shake
    txt(img, "Login", fx, y - 235, 72, NAVY)
    u, n = typed("user123", lt, .35, tc * .42), len(typed("12345678", lt, tc * .5, tc - .25))
    for lab, yy, act in (("Username", y - 130, lt < tc * .46), ("Password", y + 15, tc * .46 <= lt < tc)):
        txt(img, lab, fx - 290, yy, 40, INK); bad = err and lab == "Password"
        rect(img, fx + 110, yy, 520, 94, (255, 232, 232) if bad else FIELD, 18, 6, 1, RED if bad else SKY if act else INK)
    if u: code(img, u, fx - 120, y - 130, 46, INK, 1, True)
    for i in range(n): rect(img, fx - 105 + i * 38, y + 15, 22, 22, INK, 11, 0)
    button(img, fx, y + 155, 380, 104, "Login", SKY, WHITE, press(lt, tc), size=50)
    k = pop(lt, te)
    if k > 0:
        rect(img, x, y + 292, 760, 108, (255, 226, 226), 24, 7, k, RED); put(img, badge("no", 34), x - 310 * k, y + 292, k)
        txt(img, "Password incorrect!", x + 35 * k, y + 292, 54, (200, 40, 50), k)
    cursor(img, lt, [(.1, 1500, 960), (.4, fx + 250, y - 110), (tc * .42, fx + 250, y - 110), (tc * .5, fx + 250, y + 35), (tc - .35, fx + 250, y + 35),
                     (tc - .05, x + 80, y + 170), (te + .2, x + 80, y + 170), (te + .7, x + 450, y + 200)], (tc,))


def server(k=1.0):
    p = P(300, 330)
    for i in range(3):
        p.rr((20, 10 + i * 104, 280, 104 + i * 104), 16, (120, 140, 175)).el(60, 57 + i * 104, 11, fill=(MINT, GOLD, MINT)[i], ow=4)
        p.line([(110, 57 + i * 104), (240, 57 + i * 104)], NAVY, 10)
    return p.done()


def packet(img, x, y, k, col, s):
    if k > .01: panel(img, x, y, 150, 96, k, col, 18); code(img, s, x, y, 46, INK, k)


def s_login_how(img, lt, dur):
    t1, t2, t3 = at("login_how", "បញ្ជូន", dur), at("login_how", "ពិនិត្យ", dur), at("login_how", "បង្ហាញលទ្ធផល", dur)
    heading(img, "JavaScript ជួយអ្វីខ្លះ?", 1); y = 500; xs = (340, 960, 1580)
    browser(img, xs[0], y, 500, 440, 1, "login"); done = lt > t3 + .75
    if done: txt(img, "Password", xs[0], y + 10, 50, (200, 40, 50)); txt(img, "incorrect!", xs[0], y + 75, 50, (200, 40, 50)); put(img, badge("no", 36), xs[0], y - 75, pop(lt, t3 + .75))
    else:
        rect(img, xs[0], y - 40, 380, 62, FIELD, 14); rect(img, xs[0], y + 45, 380, 62, FIELD, 14); button(img, xs[0], y + 142, 210, 74, "Login", SKY, WHITE, press(lt, t1), size=36)
        for i in range(8): rect(img, xs[0] - 160 + i * 28, y + 45, 16, 16, INK, 8, 0)
    k = pop(lt, .1); panel(img, xs[1], y, 400, 440, k, YEL, 44); busy = lt > t1 - .1
    if k > .7: put(img, gear(92), xs[1] - 45, y - 10, rot=-lt * (90 if busy else 25)); put(img, gear(58, MINT), xs[1] + 92, y + 78, rot=lt * (143 if busy else 40))
    put(img, server(), xs[2], y, pop(lt, .25) * 1.2)
    for x, s in zip(xs, ("Website", "JavaScript", "Server")): txt(img, s, x, 780, 56, NAVY)
    a1, a2 = ease_out(seg(lt, t1 - .1, t1 + .3)), ease_out(seg(lt, t1 + .4, t1 + .8)); b = ease_out(seg(lt, t3 - .1, t3 + .2)); b2 = ease_out(seg(lt, t3 + .3, t3 + .6))
    arrow(img, 610, y - 70, 740, y - 70, a1, SKY); arrow(img, 1180, y - 70, 1370, y - 70, a2, SKY)
    arrow(img, 1370, y + 90, 1180, y + 90, b, RED); arrow(img, 740, y + 90, 610, y + 90, b2, RED)
    ck = max(t2, t1 + 1.1)
    if ck < lt < t3 - .1: put(img, badge("q", 56), xs[2] + 150, y - 190, pop(lt, ck), rot=8 * math.sin(lt * 6))
    elif lt >= t3 - .1: put(img, badge("no", 56), xs[2] + 150, y - 190, pop(lt, t3 - .1))
    q = seg(lt, t1, t1 + 1.1)
    if 0 < q < 1: packet(img, xs[0] + (xs[2] - xs[0]) * ease_io(q), y - 190 - 60 * math.sin(q * math.pi), min(1, q * 6, (1 - q) * 6), SKY, "***")
    q = seg(lt, t3, t3 + .8)
    if 0 < q < 1: packet(img, xs[2] + (xs[0] - xs[2]) * ease_io(q), y - 190 - 60 * math.sin(q * math.pi), min(1, q * 6, (1 - q) * 6), (255, 170, 170), "No")
    pill(img, "បញ្ជូន", 960, 920, 46, SKY, INK, pop(lt, t1)); pill(img, "ពិនិត្យ", 1580, 920, 46, GOLD, INK, pop(lt, t2)); pill(img, "បង្ហាញលទ្ធផល", 340, 920, 46, RED, WHITE, pop(lt, t3))


BR = [("Chrome", "Chrome", (255, 214, 120)), ("Edge", "Microsoft Edge", (170, 225, 240)), ("Safari", "Safari", (190, 210, 255)),
      ("Firefox", "Firefox", (255, 190, 150))]


@functools.lru_cache(maxsize=None)
def _asleep():
    im = B.box(420, 500, 30, WHITE).copy(); im.alpha_composite(B.box(420, 110, 30, STEEL, shadow=0).crop((0, 0, 420, 76)), (0, 0))
    p = P(300, 220)
    for e in (-1, 1): p.arc((150 + e * 56 - 24, 60, 150 + e * 56 + 24, 96), 10, 170, INK, 7)
    p.line([(132, 128), (168, 128)], INK, 7); put(im, p.done(), 210, 280); return im


def s_browsers(img, lt, dur):
    heading(img, "JavaScript ដំណើរការនៅទីណា?", 1)
    tb = at("browsers", "ប្រោស័រ", dur); txt(img, "Browser", W / 2, 215, 64, (200, 60, 110), pop(lt, tb))
    for i, (cue, s, c) in enumerate(BR):
        x, y = 265 + i * 463, 600; t = at("browsers", cue, dur) - .1; k = pop(lt, t)
        if k <= .01:                # asleep until its name is said
            put(img, _asleep(), x + B.SHADOW / 2, y + bob(lt, i, 4), 1, .5); continue
        yy = y + bob(lt, i, 6); browser(img, x, yy, 420, 500, k, "", c)
        if k > .7:
            p = P(300, 220); face(p, 150, 80, 56, "happy"); put(img, p.done(), x, yy + 20, k)
        txt(img, s, x, yy + 178 * k, 48, NAVY, k)
        put(img, badge("ok", 40), x + 195, yy - 245, pop(lt, t + .35))
    pill(img, "JavaScript", W / 2, 960, 56, GOLD, INK, pop(lt, .1))


def s_engine(img, lt, dur):
    t1, t2, t3 = at("engine", "ចាវ៉ាស្គ្រីប Engine", dur), at("engine", "បកប្រែ", dur), at("engine", "កូដម៉ាស៊ីន", dur)
    heading(img, "JavaScript Engine ក្នុង Browser", 1); x, y = W / 2, 570
    browser(img, x, y, 1760, 700, 1, "Browser", MINT); yy = y + 0
    window(img, 400, yy, 540, 380, 1, "JavaScript Code")
    for i, (s, c) in enumerate((("let a = 2;", CCOL[0]), ("let b = 3;", CCOL[1]), ("alert(a + b);", CCOL[3]))): code(img, s, 165, yy - 55 + i * 78, 44, c, 1, True)
    km, k3 = pop(lt, t1 - .1), pop(lt, t3 - .1)
    if km < 1: ghost(img, 960, yy, 380, 380, lt, 50)
    if k3 < 1: ghost(img, 1530, yy, 520, 380, lt)
    panel(img, 960, yy, 380, 380, km, LILAC, 50); go = lt > t2
    if km > .7:
        sp = 110 if go else 30
        put(img, gear(90), 915, yy - 10, rot=-lt * sp); put(img, gear(56, MINT), 1048, yy + 72, rot=lt * sp * 1.6)
    panel(img, 1530, yy, 520, 380, k3, DARK)
    if k3 > .7: bits(img, 1530, yy, 470, 320, lt, 46)
    arrow(img, 685, yy, 755, yy, ease_out(seg(lt, t2 - .2, t2 + .1))); arrow(img, 1165, yy, 1255, yy, ease_out(seg(lt, t3 - .4, t3)))
    if go:
        for i in range(3):
            q = ((lt - t2) * .7 + i / 3) % 1; X = 640 + 260 * q; put(img, B.box(46, 30, 8, CCOL[i], ow=4, shadow=0), X, yy + 60 * math.sin(i * 2 + 1) * (1 - q), min(1, 5 * q, 5 * (1 - q)))
    txt(img, "JavaScript Engine", 960, yy + 255, 44, NAVY, km); txt(img, "Machine Code", 1530, yy + 255, 44, NAVY, k3)
    txt(img, "JavaScript Code", 400, yy + 255, 44, NAVY)
    pill(img, "លេខ 0 និង 1", 1530, 985, 42, NAVY, WHITE, pop(lt, t3 + .4))


def s_result(img, lt, dur):
    t1, t2 = at("result", "ដំណើរការ", dur), at("result", "បង្ហាញលទ្ធផល", dur); show = lt > t2
    heading(img, "Computer Executes Code", 1 if not show else 0); heading(img, "Display Result", pop(lt, t2) if show else 0)
    panel(img, 340, 580, 520, 460, 1, DARK, 44); bits(img, 340, 580, 460, 390, lt, 50); txt(img, "Machine Code", 340, 875, 48, NAVY)
    arrow(img, 640, 580, 850, 580, ease_out(seg(lt, .1, .6)))
    x, y = 1330, 640; put(img, monitor(None, WHITE if show else (214, 236, 255)), x, y, 1.25 * B.squash(lt, t2, .4, .08)[1]); sy = y - 81
    if not show:
        p = P(400, 260); face(p, 200, 100, 80, "idle"); put(img, p.done(), x, sy, 1)
        for i in range(3):
            g = seg(lt, t1 - .2 + i * .25, t1 + .1 + i * .25); rect(img, x - 90 + i * 90, sy + 150, 46, 46, MINT, 23, 5, g)
        for i in range(4):
            q = (lt * .8 + i / 4) % 1
            if lt > .5: code(img, "01"[i % 2], 660 + 200 * q, 520 + 26 * math.sin(i * 2), 50, GOLD if i % 2 else MINT, min(1, 5 * q, 5 * (1 - q)))
    else:
        k = pop(lt, t2 + .1); code(img, "alert(a + b);", x, sy - 165, 42, STEEL)
        panel(img, x, sy + 30, 440, 300, k, (255, 250, 236), 30); code(img, "5", x, sy - 20, 130, NAVY, k)
        button(img, x, sy + 118, 150, 72, "OK", SKY, WHITE, k=k, size=36); B.confetti(img, lt, t2 + .2, x, sy, 20, .9)


def s_why(img, lt, dur):
    t0, t1, t2 = at("why", "ពេញនិយម", dur), at("why", "គេហទំព័រ", dur), at("why", "កម្មវិធី", dur); th = at("why", "ព្រោះ", dur)
    heading(img, "ហេតុអ្វីគួររៀន JavaScript?", 1, 76)
    put(img, B.starburst(380, 18, YEL if lt < t0 else GOLD), W / 2, 630, 1 + .02 * math.sin(lt * 3), rot=lt * 5)
    put(img, person("happy"), W / 2, 610 + bob(lt, 0, 5), 1.2); table(img); put(img, art("laptop"), W / 2, 830, 1.7)
    if lt < th:
        for i, (x, y) in enumerate(((560, 420), (1360, 420), (430, 660), (1490, 660))): put(img, badge("q", 56), x, y + bob(lt, i, 12), pop(lt, .1 + i * .15), rot=10 * math.sin(lt * 3 + i))
    for i, (a, s, x, t) in enumerate((("web", "Website", 330, t1), ("apps", "Application", 1590, t2))):
        k = pop(lt, t - .1); y = 560 + bob(lt, i, 6)
        if lt >= th and k < 1: ghost(img, x, y, 460, 400, lt - th)
        if k > .01: panel(img, x, y, 460, 400, k, K.DCOL[i + 1]); put(img, art(a), x, y - 50, 1.2 * k); txt(img, s, x, y + 135 * k, 50, NAVY, k)
    pill(img, "ពេញនិយម (Popular)", W / 2, 970, 52, NAVY, WHITE, pop(lt, t0 - .1))


BUILD = [("គេហទំព័រ", "web", "Website", (214, 236, 255)), ("ហ្គេម", "game", "Game", (232, 222, 255)), ("កម្មវិធី", "apps", "Application", (210, 244, 236))]


def s_build(img, lt, dur):
    heading(img, "រៀន JavaScript ហើយបង្កើត...", 1)
    for i, (cue, a, s, c) in enumerate(BUILD):
        t = at("build", cue, dur) - .1; k = pop(lt, t); x, y = 350 + i * 610, 580
        if k < 1: ghost(img, x, y, 540, 640, lt, 44); put(img, art(a), x, y - 80 + bob(lt * 1.6, i, 14), 1.75, .3 * (1 - min(1, k)))
        if k <= .01: continue
        panel(img, x, y, 540, 640, k, c, 44); put(img, art(a), x, y - 80 + bob(lt * 1.6, i, 14), 1.75 * k); txt(img, s, x, y + 160 * k, 64, NAVY, k)
        if k > .95:
            q = ease_io(seg(lt, t + .3, t + 1.1)); rect(img, x, y + 250, 400, 34, WHITE, 17); rect(img, x - 200 + 200 * max(.09, q), y + 250, 400 * max(.09, q), 34, MINT, 17)
        put(img, badge("ok", 48), x + 240, y - 300, pop(lt, t + 1.1))


def s_future(img, lt, dur):
    td = at("future", "Developer", dur); t = [0.0, max(.7, td * .5), max(1.4, td)]
    heading(img, "Future Developer", pop(lt, t[2]) if lt > t[2] else 0, 84); heading(img, "ជំហានដំបូង", 1 if lt <= t[2] else 0)
    xs, tops = (400, 960, 1520), (820, 660, 500); i = sum(lt > a - .2 for a in t) - 1
    if lt > t[2]: put(img, B.starburst(250, 16, YEL), xs[2], 340, pop(lt, t[2]), rot=lt * 8)
    x, y = xs[max(i, 0)], tops[max(i, 0)]
    if i > 0:
        q = seg(lt, t[i] - .2, t[i] + .4); j = i - (q < .5)      # sinks behind one step, rises behind the next (a bust has no legs)
        x, y = xs[j], tops[j] + 350 * (1 - abs(2 * q - 1))
    put(img, person("happy"), x, y - 130 + bob(lt, 0, 3), .72)
    d = ImageDraw.Draw(img)
    for j, (sx, top, c, s) in enumerate(zip(xs, tops, (SKY, GOLD, MINT), ("Learn", "Build", "Developer"))):
        d.rectangle((sx - 280, top, sx + 280, H + 20), fill=c + (255,), outline=INK + (255,), width=8)
        txt(img, s, sx, top + 85, 68, INK); put(img, badge("ok", 40), sx, top + 190 if top + 230 < H - 20 else top + 185, pop(lt, t[j] + .45))
    for j, x in enumerate((1300, 1700)): B.confetti(img, lt, t[2] + .4 + j * .2, x, 300, 20, .8, 5 + j, 1.7)


def s_summary(img, lt, dur):
    t1, t2 = at("summary", "គេហទំព័រ", dur), at("summary", "មានជីវិត", dur); live = lt > t2
    x, y, w, h = 1310, 560, 1060, 700; hop = 22 * abs(math.sin((lt - t2) * 4)) * (1 - seg(lt, t2 + 1, t2 + 2.2)) if live else 0
    browser(img, x, y - hop, w, h, 1, bar=SKY if live else STEEL); bx, by = site(img, x, y - hop, w, h, live, lt, t_live=t2)
    button(img, bx, by, 270, 92, "Click", ORANGE if live else STEEL, WHITE, k=1 + (.04 * math.sin(lt * 6) if live else 0))
    txt(img, "សរុបមក", 390, 230, 60, INK, pop(lt, .05)); panel(img, 390, 420, 620, 200, pop(lt, .15), YEL, 44); txt(img, "JavaScript", 390, 420, 100, INK, pop(lt, .15))
    txt(img, "Makes Websites", 390, 620, 72, NAVY, pop(lt, t1)); k = pop(lt, t2); pill(img, "Interactive!", 390, 770, 76, (254, 16, 112), WHITE, k)
    if live:
        for i in range(4): put(img, B.icon("spark", 70, (GOLD, LILAC, MINT, SKY)[i]), (840, 1872, 860, 1790)[i], (190, 330, 930, 940)[i], pop(lt, t2 + .2 + i * .12) * (1 + .15 * math.sin(lt * 5 + i)), rot=lt * 30)


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur)
    if lt < t:
        pill(img, "មេរៀនបន្ទាប់", W / 2, 140, 54, NAVY); txt(img, "Let's Write JavaScript Code!", W / 2, 290, 92, NAVY, pop(lt, .1))
        window(img, W / 2, 660, 1240, 540, 1, "lesson.js"); s = 'alert("Hello!");'
        for i in range(3): txt(img, str(i + 1), 390, 520 + i * 110, 44, STEEL)
        a = typed("// JavaScript", lt, .3, 1.0); b = typed(s, lt, 1.1, max(1.8, t - .8))
        if a: code(img, a, 450, 520, 58, STEEL, 1, True)
        if b: code(img, b, 450, 630, 66, CCOL[3], 1, True)
        n, yy, cw = (len(b), 630, 39.8) if lt > 1.1 else (len(a), 520, 34.9)
        if int(lt * 3) % 2 == 0: rect(img, 462 + n * cw, yy, 6, 70, WHITE, 1, 0)
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


SCENES = {"title": s_title, "what": s_what, "action": s_action, "can_do": s_can_do, "no_reload": s_no_reload, "login": s_login,
          "login_how": s_login_how, "browsers": s_browsers, "engine": s_engine, "result": s_result, "why": s_why, "build": s_build,
          "future": s_future, "summary": s_summary, "outro": s_outro}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"what": NAVY, "can_do": GOLD, "login": MINT, "browsers": NAVY, "why": GOLD, "summary": SKY, "outro": GOLD}   # circle wipe
# soft pop when the voice reaches these phrases
POPS = {"action": ["ចុចប៊ូតុង", "បំពេញ", "រំកិល"], "can_do": ["បង្ហាញ", "គណនា"], "login": ["បង្ហាញសារ"], "browsers": [b[0] for b in BR],
        "engine": ["ចាវ៉ាស្គ្រីប Engine", "កូដម៉ាស៊ីន"], "result": ["បង្ហាញលទ្ធផល"], "why": ["ពេញនិយម", "គេហទំព័រ", "កម្មវិធី"],
        "build": [b[0] for b in BUILD], "future": ["Developer"], "summary": ["មានជីវិត"]}


def clicks(scene, dur):
    """Seconds into the scene of every mouse click on screen (the renderer adds a soft click sound)."""
    if scene == "what": return [at("what", "ឆ្លើយតប", dur) + .3]
    if scene == "action": t = at("action", "ចុចប៊ូតុង", dur) - .25; return [t + .45, t + 1.0]
    if scene == "can_do": return [1.0]
    if scene == "no_reload": return [max(.75, at("no_reload", "ភ្លាមៗ", dur) - .2)]
    if scene == "login": return [at("login", "ខុស", dur)]
    return []
