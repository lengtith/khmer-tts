"""What is Programming? (JavaScript course, lesson 1, Seksaa Tech): motion style 2 `bright`, 16:9 only.
Scenes fn(img, lt, dur), one per script line. at(scene, phrase, dur) = when the voice reaches that phrase
(its place in the line), so every pop follows the VO. All art is drawn here (no brand logos except Seksaa's).
"""
import functools, json, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "bright"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
import bright_theme as B  # noqa: E402
from bright_theme import INK, WHITE, GOLD, MINT, SKY, LILAC, ORANGE, put, pop, seg, ease_io, ease_out  # noqa: E402

W, H = 1920, 1080
NAVY, RED, YEL = (8, 43, 81), (235, 80, 80), (255, 224, 130)
GREY, STEEL, SKIN = (225, 230, 240), (150, 165, 190), (244, 190, 150)
BREAD, CRUST, BUTTER, JAM = (250, 218, 160), (205, 135, 70), (255, 226, 90), (215, 50, 90)
LEAD, PAD = 0.5, 0.7             # same as the engine: silence before the first line / after every line
HOLD = {"devices": 0.4, "program": 0.6, "steps": 0.8, "same": 0.8, "languages": 1.0, "translate": 0.8, "everyday": 0.6,
        "summary": 0.8, "anyone": 0.6, "outro": 3.0}      # extra seconds after the voice (reading time)
VO = {l["scene"]: l for l in json.loads((D / "script.json").read_text(encoding="utf-8"))}
NOTES = []                       # (text, box, scale, font kind) of the last frame: read by the tests
CUES = set()                     # (scene, phrase) used: read by the tests


def at(scene, phrase, dur):
    """Seconds into the scene when the voice says `phrase` (share of the letters before it)."""
    CUES.add((scene, phrase))
    vo, lead = VO[scene]["vo"], LEAD if VO[scene]["id"] == "00" else 0.0
    return lead + vo.index(phrase) / len(vo) * max(0.5, dur - lead - PAD - HOLD.get(scene, 0.0))


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=64)
def mono(size):
    import matplotlib
    return ImageFont.truetype(str(pathlib.Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSansMono-Bold.ttf"), int(size))


def note(s, x, y, w, h, k, kind="kh"):
    NOTES.append((s, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), k, kind))


def txt(img, s, x, y, size, col=INK, k=1.0, weight="Bold"):
    if k <= 0.01: return
    t = B.text(s, size, col, weight)
    put(img, t, x, y, k)
    p = 2 * int(size * 0.3)
    note(s, x, y, (t.width - p) * k, (t.height - p) * k, k)


@functools.lru_cache(maxsize=256)
def code_spr(s, size, col):
    f = mono(size); l, t, r, b = f.getbbox(s, anchor="ls")
    asc = int(size); im = Image.new("RGBA", (int(r - min(l, 0)) + 8, int(size * 1.4)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, asc), s, font=f, fill=col + (255,), anchor="ls")
    return im


def code(img, s, x, y, size, col=INK, k=1.0, left=False):
    if k <= 0.01: return
    c = code_spr(s, size, col)
    if left: x = x + c.width / 2
    put(img, c, x, y, k)
    note(s, x, y, c.width * k, size * 0.9 * k, k, "mono")


def pill(img, s, x, y, size=46, fill=NAVY, fg=WHITE, k=1.0):
    if k <= 0.01: return
    p = B.pill(s, size, fill, fg)
    put(img, p, x, y, k)
    note(s, x, y, p.width * k, p.height * k, k)


def heading(img, s, k=1.0, size=68):
    txt(img, s, W / 2, 110, size, NAVY, k)


def panel(img, x, y, w, h, k=1.0, fill=WHITE, r=34):
    put(img, B.box(int(w), int(h), r, fill), x + B.SHADOW / 2, y + B.SHADOW / 2, k)


# ---------------------------------------------------------------- drawing (3x, then downsampled)
class P:
    Z = 3

    def __init__(self, w, h):
        self.size = (w, h)
        self.im = Image.new("RGBA", (w * self.Z, h * self.Z), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def _s(self, v): return [c * self.Z for c in v]

    def rr(self, b, r, fill, ow=6, out=INK):
        self.d.rounded_rectangle(self._s(b), r * self.Z, fill=fill, outline=out if ow else None, width=ow * self.Z); return self

    def el(self, x, y, rx, ry=None, fill=WHITE, ow=6, out=INK):
        ry = ry or rx
        self.d.ellipse(self._s((x - rx, y - ry, x + rx, y + ry)), fill=fill, outline=out if ow else None, width=ow * self.Z)
        return self

    def poly(self, pts, fill, ow=6, out=INK):
        q = [tuple(self._s(p)) for p in pts]
        self.d.polygon(q, fill=fill)
        if ow: self.line(pts + [pts[0], pts[1]], out, ow)
        return self

    def line(self, pts, col=INK, w=6):
        self.d.line([tuple(self._s(p)) for p in pts], fill=col, width=w * self.Z, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = w / 2; self.d.ellipse(self._s((x - r, y - r, x + r, y + r)), fill=col)
        return self

    def arc(self, b, a0, a1, col=INK, w=6):
        self.d.arc(self._s(b), a0, a1, fill=col, width=w * self.Z); return self

    def done(self): return self.im.resize(self.size, Image.LANCZOS)


def face(p, x, y, s, mood):
    """Eyes and mouth centred at (x, y); s = half distance between the eyes."""
    for e in (-1, 1): p.el(x + e * s, y, s * .2, s * .28, INK, 0)
    if mood == "happy": p.arc((x - s * .7, y - s * .1, x + s * .7, y + s * .95), 15, 165, INK, 7)
    elif mood == "confused":
        p.line([(x - s * .5, y + s * .7), (x - s * .15, y + s * .52), (x + s * .2, y + s * .72), (x + s * .5, y + s * .55)], INK, 7)
        p.line([(x - s * 1.4, y - s * .5), (x - s * .6, y - s * .82)], INK, 7)
        p.line([(x + s * .6, y - s * .82), (x + s * 1.4, y - s * .5)], INK, 7)
    else: p.line([(x - s * .4, y + s * .62), (x + s * .4, y + s * .62)], INK, 7)


@functools.lru_cache(maxsize=None)
def art(name):
    """Small pictures on a 260 x 220 board."""
    p = P(260, 220)
    if name == "desktop":
        p.rr((30, 14, 230, 146), 14, NAVY).rr((44, 28, 216, 132), 6, SKY, 0).poly([(112, 146), (148, 146), (158, 186), (102, 186)], STEEL)
        p.rr((76, 182, 184, 202), 8, GREY).line([(62, 56), (120, 56)], WHITE, 8).line([(62, 80), (160, 80)], WHITE, 8)
    elif name == "laptop":
        p.rr((48, 30, 212, 150), 14, NAVY).rr((62, 44, 198, 138), 6, MINT, 0).poly([(40, 150), (220, 150), (248, 188), (12, 188)], GREY)
        p.line([(80, 66), (130, 66)], WHITE, 8).line([(80, 90), (165, 90)], WHITE, 8)
    elif name == "phone":
        p.rr((82, 8, 178, 212), 20, NAVY).rr((94, 30, 166, 186), 6, LILAC, 0).el(130, 199, 5, fill=WHITE, ow=0)
        for i in range(6): p.rr((102 + i % 2 * 32, 40 + i // 2 * 34, 126 + i % 2 * 32, 64 + i // 2 * 34), 6, (GOLD, WHITE)[i % 2], 0)
    elif name == "car":
        p.poly([(62, 106), (92, 52), (172, 52), (206, 106)], SKY).line([(132, 54), (132, 104)])
        p.rr((18, 102, 242, 164), 24, RED).el(230, 128, 8, 10, YEL, 4)
        for x in (74, 188): p.el(x, 166, 27, fill=INK, ow=0).el(x, 166, 12, fill=GREY, ow=0)
    elif name == "watch":
        p.rr((98, 6, 162, 214), 14, ORANGE).rr((74, 50, 186, 168), 28, NAVY).rr((88, 64, 172, 154), 16, WHITE, 0)
        p.line([(130, 84), (130, 112), (150, 122)], INK, 7).rr((186, 96, 198, 122), 4, STEEL, 4)
    elif name == "fridge":
        p.rr((74, 6, 186, 206), 16, WHITE).line([(76, 84), (184, 84)]).line([(94, 36), (94, 66)], INK, 8).line([(94, 104), (94, 146)], INK, 8)
        p.rr((122, 26, 168, 60), 6, SKY, 4)
    elif name == "apps":
        for i in range(4): p.rr((62 + i % 2 * 74, 42 + i // 2 * 74, 124 + i % 2 * 74, 104 + i // 2 * 74), 16, (SKY, GOLD, MINT, LILAC)[i])
    elif name == "web":
        p.rr((30, 34, 230, 190), 16, WHITE).rr((30, 34, 230, 72), 16, SKY)
        for i in range(3): p.el(52 + i * 20, 53, 6, fill=WHITE, ow=0)
        p.rr((50, 90, 122, 168), 6, YEL, 0).line([(142, 98), (208, 98)], STEEL, 9).line([(142, 128), (208, 128)], STEEL, 9).line([(142, 158), (184, 158)], STEEL, 9)
    elif name == "game":
        p.rr((28, 60, 232, 168), 54, LILAC).line([(82, 94), (82, 134)], INK, 14).line([(62, 114), (102, 114)], INK, 14)
        p.el(166, 128, 12, fill=GOLD, ow=4).el(194, 100, 12, fill=RED, ow=4)
    elif name == "bank":
        p.poly([(34, 88), (130, 28), (226, 88)], GOLD)
        for x in (62, 116, 170): p.rr((x, 90, x + 28, 162), 4, WHITE)
        p.rr((36, 160, 224, 188), 6, GREY)
    elif name == "bulb":
        p.rr((104, 146, 156, 196), 10, STEEL).el(130, 92, 62, fill=YEL).line([(110, 100), (130, 120), (150, 100)], INK, 6).line([(130, 120), (130, 148)], INK, 6)
    elif name == "smart":
        p.rr((66, 82, 194, 194), 16, WHITE).el(130, 142, 22, fill=MINT)
        for i, r in enumerate((20, 42, 64)): p.arc((130 - r, 76 - r, 130 + r, 76 + r), 218, 322, INK, 8)
    elif name == "list":
        p.rr((58, 14, 202, 206), 14, WHITE)
        for i, c in enumerate((SKY, GOLD, MINT)): p.el(88, 58 + i * 52, 14, fill=c, ow=4).line([(116, 58 + i * 52), (178, 58 + i * 52)], INK, 8)
    elif name == "write":
        p.rr((28, 60, 232, 176), 16, NAVY)
        for r in range(3):
            for c in range(6 - (r == 2) * 6): p.rr((44 + c * 30, 76 + r * 30, 66 + c * 30, 98 + r * 30), 5, WHITE, 0)
        p.rr((84, 140, 176, 160), 5, GOLD, 0)
    elif name == "butter":
        p.rr((24, 160, 236, 184), 10, GREY).poly([(52, 160), (52, 100), (92, 70), (212, 70), (212, 130), (172, 160)], BUTTER)
        p.line([(52, 100), (172, 100), (172, 160)]).line([(172, 100), (212, 70)])
    elif name == "jam":
        p.rr((72, 56, 188, 200), 22, JAM).rr((64, 28, 196, 64), 10, GOLD).rr((84, 100, 176, 158), 8, WHITE, 4)
        p.el(130, 130, 16, fill=RED, ow=0).line([(130, 114), (138, 106)], MINT, 6)
    elif name == "bread":
        for dx in (34, 0):
            p.rr((52 + dx, 60, 176 + dx, 196), 16, CRUST).el(82 + dx, 66, 38, 34, CRUST).el(146 + dx, 66, 38, 34, CRUST)
            p.rr((64 + dx, 66, 164 + dx, 184), 10, BREAD, 0).el(84 + dx, 70, 27, 23, BREAD, 0).el(144 + dx, 70, 27, 23, BREAD, 0)
            p.rr((80 + dx, 50, 148 + dx, 90), 4, BREAD, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def monitor(mood=None, screen=(214, 236, 255)):
    """The computer hero, 700 x 560; screen area = 620 x 350 centred at (350, 215). mood draws a face on it."""
    p = P(700, 560)
    p.poly([(300, 420), (400, 420), (424, 505), (276, 505)], STEEL).rr((200, 498, 500, 540), 16, GREY)
    p.rr((10, 10, 690, 430), 34, NAVY, 7).rr((40, 40, 660, 390), 16, screen, 5)
    if mood: face(p, 350, 195, 78, mood)
    return p.done()


@functools.lru_cache(maxsize=None)
def person(mood="happy", shirt=ORANGE):
    """Student bust, 380 x 480 (head centre 190, 170)."""
    p = P(380, 480)
    p.rr((50, 312, 330, 600), 90, shirt, 7).rr((156, 270, 224, 340), 20, SKIN, 6)
    p.el(190, 160, 122, 126, INK, 0).el(76, 190, 20, 26, SKIN).el(304, 190, 20, 26, SKIN)
    p.rr((84, 96, 296, 296), 92, SKIN, 6)
    p.poly([(82, 160), (100, 76), (190, 40), (284, 76), (298, 160), (240, 116), (150, 128)], INK, 0)
    face(p, 190, 200, 46, mood)
    return p.done()


@functools.lru_cache(maxsize=None)
def sand(name):
    """Sandwich layers seen from the side, 560 wide."""
    p = P(560, 110)
    if name == "top": p.rr((20, 14, 540, 84), 16, CRUST, 7).rr((36, 30, 524, 68), 8, BREAD, 0)
    elif name == "bottom": p.rr((20, 14, 540, 84), 16, CRUST, 7).rr((36, 30, 524, 68), 8, BREAD, 0)
    elif name == "butter": p.rr((34, 34, 526, 66), 15, BUTTER, 6)
    elif name == "jam": p.rr((28, 30, 532, 66), 17, JAM, 6).rr((110, 50, 146, 96), 17, JAM, 6).rr((370, 50, 410, 86), 17, JAM, 6).rr((60, 38, 500, 59), 8, JAM, 0)
    elif name == "plate": p.el(280, 55, 272, 34, WHITE, 7).el(280, 48, 190, 18, GREY, 0)
    return p.done()


@functools.lru_cache(maxsize=None)
def badge(kind, r=34):
    p = P(2 * r + 4, 2 * r + 4); c = r + 2
    p.el(c, c, r, fill={"ok": MINT, "no": RED, "q": GOLD}[kind], ow=5)
    if kind == "ok": p.line([(c - r * .42, c + r * .04), (c - r * .1, c + r * .36), (c + r * .45, c - r * .32)], WHITE, 8)
    elif kind == "no": p.line([(c - r * .35, c - r * .35), (c + r * .35, c + r * .35)], WHITE, 8).line([(c + r * .35, c - r * .35), (c - r * .35, c + r * .35)], WHITE, 8)
    im = p.done()
    if kind == "q": put(im, B.text("?", int(r * 1.25), INK), c, c)
    return im


@functools.lru_cache(maxsize=None)
def bubble(right=False):
    p = P(400, 230)
    p.poly([(90, 150), (170, 150), (70, 222)], WHITE, 7).rr((8, 8, 392, 168), 50, WHITE, 7).poly([(100, 140), (160, 140), (124, 164)], WHITE, 0)
    im = p.done()
    return im.transpose(Image.FLIP_LEFT_RIGHT) if right else im


@functools.lru_cache(maxsize=None)
def gear(r, col=GOLD):
    p = P(2 * r + 20, 2 * r + 20); c = r + 10; n = 8; pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for da, q in ((-.24, .76), (-.17, 1), (.17, 1), (.24, .76)): pts.append((c + r * q * math.cos(a + da), c + r * q * math.sin(a + da)))
    p.poly(pts, col).el(c, c, r * .3, fill=WHITE)
    return p.done()


@functools.lru_cache(maxsize=16)
def _ghost(w, h, r):
    p = P(w, h); p.rr((4, 4, w - 4, h - 4), r, (255, 255, 255, 120), 5, (190, 170, 160, 150)); return p.done()


def ghost(img, x, y, w, h, lt, r=34):
    """Empty place where a card will land, so no scene starts blank."""
    put(img, _ghost(w, h, r), x, y, 1, ease_out(seg(lt, 0, .3)))


def arrow(img, x0, y0, x1, y1, k, col=INK, w=12):
    """Arrow growing from p0 to p1."""
    if k <= 0.02: return
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); n = max(40, int(L * k))
    p = P(n + 20, 70)
    p.line([(8, 35), (n - 6, 35)], col, w).poly([(n - 30, 9), (n + 12, 35), (n - 30, 61)], col, 4, col)
    put(img, p.done(), x0 + math.cos(a) * n / 2, y0 + math.sin(a) * n / 2, rot=-math.degrees(a))


def bob(lt, i=0, amp=8): return amp * math.sin(lt * 1.8 + i * 1.7)


def bits(img, x, y, w, h, lt, size=40, col=MINT, k=1.0):
    """0s and 1s scrolling to the left, clipped to the (x, y, w, h) area (centre, size)."""
    lay = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); cw = size * .95; n = int(w / cw) + 3
    for r in range(int(h / (size * 1.3)) + 1):
        off = lt * (40 + r % 3 * 25); base = int(off // cw)
        for c in range(n):
            j = base + c
            s = "01"[(j * 7 + r * 5 + j * j // 3 + r * j) % 2]
            put(lay, code_spr(s, size, col if (j + r) % 4 else GOLD), c * cw - off % cw + cw / 2, (r + .5) * size * 1.3 + 4)
    put(img, lay, x, y, 1, k)


# ================================================================ scenes
def s_title(img, lt, dur):
    """Frame 0 is the finished title (no fade-in, no pop-in)."""
    q = at("title", "តើ ប្រូក្រាមមីង", dur)
    pill(img, "មេរៀន Programming", W / 2, 130, 46, NAVY)
    sx, sy = B.squash(lt, q, .5, .12)
    txt(img, "តើ Programming គឺជាអ្វី?", W / 2, 300, 118, NAVY, sy)
    m = "happy" if lt < q else "idle"
    put(img, monitor(m), W / 2, 740 + bob(lt, 0, 5), 0.95)
    for i, (s, x, y, c) in enumerate(((("</>"), 330, 560, SKY), ("{ }", 1590, 560, GOLD), ("0 1", 330, 840, MINT), ("( )", 1590, 840, LILAC))):
        yy = y + bob(lt, i, 14)
        panel(img, x, yy, 250, 170, 1, c)
        code(img, s, x, yy, 76, INK)
    k = pop(lt, q)
    if k > 0: put(img, badge("q", 84), 1270, 480, k, rot=6 * math.sin(lt * 5))


DEV = [("desktop", "កុំព្យូទ័រលើតុ", "Desktop"), ("laptop", "កុំព្យូទ័រយួរដៃ", "Laptop"), ("phone", "ទូរស័ព្ទដៃ", "Smartphone"),
       ("car", "រថយន្ត", "Car"), ("watch", "នាឡិកាឆ្លាតវៃ", "Smartwatch"), ("fridge", "ទូរទឹកកក", "Refrigerator")]
DCOL = [(214, 236, 255), (210, 244, 236), (232, 222, 255), (255, 222, 216), (255, 232, 206), (222, 232, 248)]


def dev_xy(i): return 400 + i % 3 * 560, 395 + i // 3 * 390


def device(img, i, k, lt):
    if k <= 0.01: return
    a, kh, en = DEV[i]; x, y = dev_xy(i)
    panel(img, x, y, 470, 350, k, DCOL[i])
    put(img, art(a), x, y - 55 + bob(lt, i, 4), k * .98)
    txt(img, kh, x, y + 92, 40, INK, k); txt(img, en, x, y + 142, 30, NAVY, k, "Medium")


def s_devices(img, lt, dur):
    heading(img, "កុំព្យូទ័រមាននៅគ្រប់ទីកន្លែង!", pop(lt, 0.05))
    for i in range(6): ghost(img, *dev_xy(i), 470, 350, lt)
    for i, (_, kh, _) in enumerate(DEV): device(img, i, pop(lt, at("devices", kh, dur) - .1), lt)


def s_waiting(img, lt, dur):
    t = at("waiting", "ការណែនាំ", dur)
    heading(img, "ម៉ាស៊ីនត្រូវការការណែនាំច្បាស់លាស់")
    for i in range(6): device(img, i, 1, lt)
    for i in range(6):
        x, y = dev_xy(i); t0 = t + i * .16; bx, by = x + 205, y - 140
        if lt < t0 + .5: put(img, badge("q", 40), bx, by, pop(lt, .25 + i * .07), rot=8 * math.sin(lt * 5 + i))
        else: put(img, badge("ok", 40), bx, by, pop(lt, t0 + .5))
        k = ease_io(seg(lt, t0, t0 + .5))
        if 0 < k < 1: put(img, instr_card(i % 3, 200), W / 2 + (bx - W / 2) * k, 190 + (by - 190) * k, .7, rot=10 * (1 - k))


INSTR = [("បង្ហាញរូបភាព", SKY), ("ចាក់តន្ត្រី", GOLD), ("គណនា 2 + 3", MINT)]


@functools.lru_cache(maxsize=None)
def instr_card(i, w=440):
    """Instruction card; narrow ones carry only lines."""
    if w < 300:
        im = B.box(w, 120, 20, INSTR[i][1]).copy(); d = ImageDraw.Draw(im)
        for y, x in ((38, 160), (62, 130), (86, 150)): d.line((34, y, x, y), fill=INK, width=8)
        return im
    im = B.box(w, 130, 26, INSTR[i][1]).copy()
    c = B.box(72, 72, 36, WHITE, ow=5, shadow=0)
    im.alpha_composite(c, (24, 29)); put(im, B.text("១២៣"[i], 40, INK), 60, 65); put(im, B.text(INSTR[i][0], 42, INK), 265, 65)
    return im


def s_define(img, lt, dur):
    heading(img, "Programming = ការផ្ដល់ការណែនាំឱ្យកុំព្យូទ័រ", pop(lt, .05), 64)
    t = at("define", "ការផ្ដល់", dur); step = max(.7, (dur - PAD - t - .9) / 3)
    got = lt > t + .9
    put(img, person("happy"), 300, 836 + bob(lt, 1, 4), 1.1)
    put(img, monitor("happy" if got else "idle"), 1480, 640, B.squash(lt, t + .9)[1])
    txt(img, "យើង", 300, 540, 46, NAVY); txt(img, "កុំព្យូទ័រ", 1480, 975, 42, NAVY)
    for i in range(3):
        k = ease_io(seg(lt, t + i * step, t + i * step + 1.1))
        if 0 < k < 1:
            x, y = 560 + 700 * k, 620 - 170 * math.sin(k * math.pi)
            put(img, instr_card(i), x, y, min(1, k * 5, (1 - k) * 4), rot=6 * (1 - 2 * k))
    arrow(img, 560, 800, 1080, 800, ease_out(seg(lt, .4, 1.1)))
    for i in range(3):          # one tick per delivered instruction
        ghost(img, 1360 + i * 120, 330, 76, 76, lt, 34); put(img, badge("ok", 36), 1360 + i * 120, 330, pop(lt, t + i * step + 1.05))


def result(img, i, x, y, k):
    """What the computer does with instruction i (drawn on its screen)."""
    if i == 0:
        p = P(300, 210); p.rr((8, 8, 292, 202), 14, SKY).el(226, 62, 24, fill=GOLD, ow=0)
        p.poly([(20, 190), (110, 80), (180, 190)], MINT, 0).poly([(130, 190), (200, 116), (270, 190)], (60, 140, 110), 0)
        put(img, p.done(), x, y, k)
    elif i == 1: put(img, B.icon("music", 210, NAVY), x, y, k)
    else: code(img, "2+3=5", x, y, 120, NAVY, k)


def s_program(img, lt, dur):
    t0, t1 = at("program", "មួយជំហាន", dur), at("program", "សំណុំ", dur)
    kp = pop(lt, t1)
    if kp > 0: panel(img, 520, 610, 620, 640, kp, (255, 250, 236), 44)
    n = min(2, int(max(0, lt - t0 * .4) / max(.5, (t1 - t0 * .4) / 3)))
    ys = [430, 610, 790]
    for i in range(3):
        on = i == n and lt < t1
        put(img, instr_card(i), 520 + (30 * math.sin(seg(lt, 0, .3) * math.pi / 2) if on else 0), ys[i], 1.1 if on else 1.0)
        note(INSTR[i][0], 560, ys[i], 300, 60, 1)
        if i < n or lt >= t1: put(img, badge("ok", 32), 745, ys[i] - 55)
    heading(img, "កុំព្យូទ័រធ្វើតាមមួយជំហានម្ដងៗ", 1 if lt < t1 else 0)
    heading(img, "Program = សំណុំនៃការណែនាំ", kp)
    pill(img, "Program", 520, 262, 48, NAVY, WHITE, pop(lt, at("program", "ប្រូក្រាម", dur) - .1))
    if lt < t1: arrow(img, 860, 610, 1030, 610, 1, INK)
    else: arrow(img, 870, 610, 1030, 610, 1, INK)
    put(img, monitor(), 1430, 640)
    t_n = 0 if n == 0 else t0 * .4 + n * max(.5, (t1 - t0 * .4) / 3)
    result(img, n, 1430, 575, pop(lt, t_n, .35))


def table(img):
    ImageDraw.Draw(img).rectangle((0, 850, W, H), fill=(226, 170, 110, 255)); ImageDraw.Draw(img).rectangle((0, 850, W, 858), fill=INK + (255,))


def s_sandwich(img, lt, dur):
    t1, t2 = at("sandwich", "ធ្វើទៅ", dur), at("sandwich", "យើងត្រូវប្រាប់", dur)
    k2 = pop(lt, t2)
    heading(img, "ឧទាហរណ៍៖ ធ្វើនំសាំងវិច", 1 if k2 <= 0 else 0)
    heading(img, "ត្រូវប្រាប់ជាជំហានៗ", k2)
    put(img, person("happy"), 270, 640 + bob(lt, 0, 4), 1.05)
    put(img, person("confused" if t1 + .4 < lt < t2 + .3 else "happy", SKY), 1650, 640 + bob(lt, 2, 4), 1.05)
    table(img)
    for i, a in enumerate(("bread", "butter", "jam")): put(img, art(a), 690 + i * 270, 815, 1.15 * pop(lt, .3 + i * .3))
    k1 = pop(lt, t1 - .15)
    if k1 > 0 and k2 <= 0:
        put(img, bubble(), 610, 370, k1); txt(img, "ធ្វើទៅ!", 610, 345, 64, INK, k1)
        for i in range(3): put(img, badge("q", 38), 1520 + i * 130, 330 + abs(i - 1) * 40 + bob(lt, i, 10), pop(lt, t1 + .4 + i * .12))
    if k2 > 0:
        for i in range(4):
            x, k = 510 + i * 300, pop(lt, t2 + .2 + i * .15)
            panel(img, x, 400, 130, 130, k, (SKY, GOLD, MINT, LILAC)[i], 65); txt(img, "១២៣៤"[i], x, 400, 64, INK, k)
            if i < 3: arrow(img, x + 85, 400, x + 210, 400, ease_out(seg(lt, t2 + .4 + i * .15, t2 + .7 + i * .15)), INK, 9)


STEPS = [("យកនំប៉័ងពីរចំណិត", "Get 2 slices of bread", SKY), ("លាបប៊័រ", "Spread butter", BUTTER),
         ("លាបដំណាប់ផ្លែឈើ", "Spread jam", (255, 170, 190)), ("បិទនំប៉័ងទាំងពីរចូលគ្នា", "Put them together", MINT)]


def step_card(img, i, x, y, k, w=840):
    if k <= 0.01: return
    kh, en, c = STEPS[i]
    panel(img, x, y, w, 160, k, c)
    put(img, B.box(96, 96, 48, WHITE, ow=5, shadow=0), x - (w / 2 - 80) * k, y, k); txt(img, "១២៣៤"[i], x - (w / 2 - 80) * k, y, 54, INK, k)
    txt(img, kh, x + 60 * k, y - 26 * k, 48, INK, k); txt(img, en, x + 60 * k, y + 42 * k, 32, NAVY, k, "Medium")


def stack(img, x, y, ks, close, s=1.0, sq=1.0):
    """Sandwich on a plate; ks = 0..1 drop of bottom, butter, jam; close = 0..1 of the top slice (None = not there)."""
    put(img, sand("plate"), x, y + 46 * s, 1.1 * s)
    for n, dy, k in zip(("bottom", "butter", "jam"), (0, -42, -66), ks):
        if k > 0: put(img, sand(n), x, y + dy * s - 260 * (1 - k) * s, s, min(1, k * 3))
    if close is not None: put(img, sand("top"), x, y + (-116 - 190 * (1 - close)) * s, s, sy=sq)


def s_steps(img, lt, dur):
    heading(img, "ធ្វើនំសាំងវិច ជាជំហានៗ")
    ts = [at("steps", w, dur) for w in ("ទីមួយ", "ទីពីរ", "ទីបី", "ទីបួន")]; ts[0] = .1
    for i in range(4): step_card(img, i, 540, 280 + i * 190, pop(lt, ts[i]))
    def dr(t0): return ease_io(seg(lt, t0, t0 + .45))
    c = dr(ts[3] + .4)
    stack(img, 1450, 760, (dr(ts[0] + .3), dr(ts[1] + .3), dr(ts[2] + .3)), c if lt > ts[0] + .5 else None, 1.1, B.squash(lt, ts[3] + .85)[1])
    if lt > ts[3] + .9: B.confetti(img, lt, ts[3] + .9, 1450, 620, 16, .8)


def window(img, x, y, w, h, k, title):
    panel(img, x, y, w, h, k, (28, 40, 66))
    if k < .7: return
    for i, c in enumerate((RED, GOLD, MINT)): put(img, B.box(20, 20, 10, c, ow=0, shadow=0), x - w / 2 + 40 + i * 32, y - h / 2 + 36)
    txt(img, title, x, y - h / 2 + 36, 28, WHITE, 1, "Medium")


JS4 = ["getBread(2);", "spreadButter();", "spreadJam();", "closeSandwich();"]
CCOL = [(150, 205, 255), (255, 226, 120), (255, 170, 190), (130, 230, 200)]


def s_same(img, lt, dur):
    t1, t2 = at("same", "ច្បាស់លាស់", dur), at("same", "លំដាប់លំដោយ", dur)
    heading(img, "Programming ក៏ដូចគ្នាដែរ", pop(lt, .05))
    stack(img, 430, 610, (1, 1, 1), 1, 1.05)
    arrow(img, 790, 560, 940, 560, ease_out(seg(lt, .3, .8)))
    window(img, 1400, 530, 820, 540, pop(lt, .25), "Program")
    for i, s in enumerate(JS4):
        k = pop(lt, .7 + i * .3)
        if k > 0: txt(img, str(i + 1), 1050, 380 + i * 105, 40, STEEL, k); code(img, s, 1100, 380 + i * 105, 54, CCOL[i], k, True)
    pill(img, "ច្បាស់លាស់ (Clear)", 620, 930, 48, SKY, INK, pop(lt, t1 - .1))
    pill(img, "តាមលំដាប់ (In order)", 1300, 930, 48, GOLD, INK, pop(lt, t2 - .1))


DARK = (20, 32, 56)


def s_binary(img, lt, dur):
    t1, t2, t3 = (at("binary", w, dur) for w in ("ភាសាខ្មែរ", "ភាសាអង់គ្លេស", "កូដម៉ាស៊ីន"))
    t0, tn = at("binary", "លេខសូន្យ", dur), at("binary", "លេខមួយ", dur)
    mc = lt > t3 - .1
    heading(img, "កុំព្យូទ័រយល់ភាសាអ្វី?", 0 if mc else pop(lt, .05))
    heading(img, "Machine Code = លេខ 0 និង 1", pop(lt, t3 - .1))
    if mc:
        put(img, monitor(None, DARK), W / 2, 620, 1.1); bits(img, W / 2, 549, 660, 360, lt, 44, k=seg(lt, t3 - .1, t3 + .3))
        for s, x, t, c in (("0", 290, t0, SKY), ("1", 1630, tn, GOLD)):
            k = pop(lt, t - .1); panel(img, x, 580, 300, 340, k, c, 50); code(img, s, x, 580, 220, INK, k)
        return
    put(img, monitor("confused" if lt > t1 + .5 else "idle"), W / 2, 640, 1.0)
    for s, x, t, r in (("សួស្ដី!", 330, t1, False), ("Hello!", 1590, t2, True)):
        k = pop(lt, t - .1)
        if k > 0:
            put(img, bubble(not r), x, 420, k * 1.05); txt(img, s, x, 392, 68, INK, k)
            put(img, badge("no", 44), x + (165 if not r else -165), 310, pop(lt, t + .45))


def s_hard(img, lt, dur):
    panel(img, W / 2, 610, 1760, 760, 1, DARK, 44)
    bits(img, W / 2, 610, 1690, 690, lt, 52, (70, 120, 140))
    heading(img, "ពិបាកណាស់សម្រាប់មនុស្ស!", pop(lt, .15))
    put(img, B.starburst(330, 16, GOLD), W / 2, 690, pop(lt, .1), rot=lt * 4)
    put(img, person("confused"), W / 2 + 8 * math.sin(lt * 2.4), 832, 1.15)
    for i, (x, y) in enumerate(((560, 430), (1360, 430), (480, 760), (1440, 760))):
        put(img, badge("q", 56), x, y + bob(lt, i, 12), pop(lt, .5 + i * .2), rot=10 * math.sin(lt * 3 + i))


LANG = [("JavaScript", "ចាវ៉ាស្គ្រីប", 'console.log("Hello");', YEL), ("Python", "ផៃថុន", 'print("Hello")', (190, 220, 255)),
        ("Java", "និងចាវ៉ា", 'System.out.println("Hello");', (255, 205, 180))]


def s_languages(img, lt, dur):
    heading(img, "ភាសាសរសេរកម្មវិធី", pop(lt, .05)); txt(img, "Programming Languages", W / 2, 200, 42, INK, pop(lt, .2), "Medium")
    for i, (en, cue, c, col) in enumerate(LANG):
        size = (38, 50, 29)[i]
        k = pop(lt, at("languages", cue, dur) - .1); x = 335 + i * 625
        if k < 1: ghost(img, x, 580, 570, 500, lt, 44)
        if k <= .01: continue
        panel(img, x, 580 + bob(lt, i, 5), 570, 500, k, col, 44)
        txt(img, en, x, 430 + bob(lt, i, 5), 78, INK, k)
        put(img, B.box(530, 170, 22, (28, 40, 66), ow=5, shadow=0), x, 640 + bob(lt, i, 5), k)
        code(img, c, x, 640 + bob(lt, i, 5), size, (150, 240, 205), k)
    pill(img, "ងាយស្រួលសរសេរជាងលេខ 0 និង 1", W / 2, 950, 46, NAVY, WHITE, pop(lt, at("languages", "ងាយស្រួល", dur) - .1))


def s_translate(img, lt, dur):
    t1, t2, t3 = (at("translate", w, dur) for w in ("កម្មវិធីពិសេស", "កូដរបស់យើង", "កូដម៉ាស៊ីន"))
    heading(img, "បកប្រែ Code ទៅជា Machine Code", pop(lt, .05))
    y = 560; k1 = pop(lt, .15); km = pop(lt, t1 - .1); k3 = pop(lt, t3 - .1)
    window(img, 350, y, 560, 400, k1, "Code")
    for i, (s, c) in enumerate((("let a = 2;", CCOL[0]), ("let b = 3;", CCOL[1]), ("a + b;", CCOL[3]))): code(img, s, 120, 500 + i * 80, 46, c, k1, True)
    panel(img, 960, y, 400, 400, km, LILAC, 50)
    if km > .7: put(img, gear(92), 915, y - 10, rot=-lt * 70); put(img, gear(58, MINT), 1052, y + 72, rot=lt * 111)
    panel(img, 1570, y, 560, 400, k3, DARK)
    if k3 > .7: bits(img, 1570, y, 500, 340, lt, 48)
    arrow(img, 645, y, 750, y, ease_out(seg(lt, t2 - .1, t2 + .3))); arrow(img, 1175, y, 1280, y, ease_out(seg(lt, t3 - .4, t3)))
    txt(img, "Code របស់យើង", 350, 830, 46, INK, pop(lt, t2 - .1)); txt(img, "កម្មវិធីបកប្រែ", 960, 830, 46, INK, km); txt(img, "Machine Code", 1570, 830, 46, INK, k3)
    txt(img, "Translator", 960, 895, 34, NAVY, km, "Medium"); txt(img, "លេខ 0 និង 1", 1570, 895, 34, NAVY, k3, "Medium")


EVERY = [("apps", "កម្មវិធីទូរស័ព្ទ", "Apps", 380, 390), ("web", "គេហទំព័រ", "Websites", 960, 345), ("game", "ហ្គេម", "Games", 1540, 390),
         ("bank", "ប្រព័ន្ធធនាគារ", "Banking Systems", 520, 830), ("smart", "ឧបករណ៍ឆ្លាតវៃ", "Smart Devices", 1400, 830)]


def s_everyday(img, lt, dur):
    heading(img, "Programming នៅជុំវិញខ្លួនយើង", pop(lt, .05))
    cx, cy = W / 2, 690; d = ImageDraw.Draw(img); ks = [pop(lt, at("everyday", e[1], dur) - .1) for e in EVERY]
    for i, (_, _, _, x, y) in enumerate(EVERY):
        k = ease_out(ks[i])
        if k <= 0: continue
        d.line((cx, cy, cx + (x - cx) * k, cy + (y - cy) * k), fill=INK + (255,), width=10)
        q = (lt * .6 + i * .2) % 1; px, py = cx + (x - cx) * q, cy + (y - cy) * q
        if k >= .99: d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=GOLD + (255,), outline=INK + (255,), width=5)
    k0 = pop(lt, .3) * (1 + .03 * math.sin(lt * 4))
    panel(img, cx, cy, 250, 250, k0, GOLD, 125); code(img, "</>", cx, cy, 84, INK, k0)
    for i, (a, kh, en, x, y) in enumerate(EVERY):
        k = ks[i]
        if k <= .01: continue
        panel(img, x, y, 440, 310, k, DCOL[i]); put(img, art(a), x, y - 55 * k, k * .82)
        if a == "game": txt(img, en, x, y + 92 * k, 46, INK, k); continue      # ហ្គេម = English word: English only
        txt(img, kh, x, y + 72 * k, 42, INK, k); txt(img, en, x, y + 122 * k, 30, NAVY, k, "Medium")


SUM = [("bulb", "ការគិត", "គិត", "Think", YEL), ("list", "ការរៀបចំ", "រៀបចំ", "Organize", (190, 220, 255)),
       ("write", "ការសរសេរការណែនាំ", "សរសេរការណែនាំ", "Write Instructions", (200, 242, 230))]


def s_summary(img, lt, dur):
    heading(img, "សរុបមក៖ Programming គឺ", pop(lt, .05))
    for i, (a, cue, kh, en, c) in enumerate(SUM):
        t = at("summary", cue, dur) - .1; k = pop(lt, t); x = 350 + i * 610
        if k < 1: ghost(img, x, 520, 500, 520, lt, 44)
        if k <= .01: continue
        panel(img, x, 520, 500, 520, k, c, 44); put(img, art(a), x, 430, k * 1.15)
        txt(img, kh, x, 625, 56, INK, k); txt(img, en, x, 705, 36, NAVY, k, "Medium")
        put(img, badge("ok", 48), x + 220, 285, pop(lt, t + .4))
        if i: txt(img, "+", x - 305, 520, 90, INK, k)
    pill(img, "ដើម្បីដោះស្រាយបញ្ហា", W / 2, 920, 54, NAVY, WHITE, pop(lt, at("summary", "ដើម្បីដោះស្រាយ", dur) - .1))


def s_anyone(img, lt, dur):
    t = at("anyone", "អ្នកណា", dur)
    put(img, B.starburst(400, 18, YEL), W / 2, 640, 1 + .02 * math.sin(lt * 3), rot=lt * 5)
    heading(img, "មិនពិបាកពេកទេ!", pop(lt, .1) if lt < t - .1 else 0, 76); heading(img, "អ្នកណាក៏អាចរៀនបាន!", pop(lt, t - .1), 84)
    hop = 26 * abs(math.sin((lt - t) * 5)) if lt > t else 0
    put(img, person("happy"), W / 2, 590 - hop, 1.25)
    table(img); put(img, art("laptop"), W / 2, 830, 1.7)
    for i, (s, c, x) in enumerate((("</>", SKY, 370), ("{ }", GOLD, 1550))):
        k = pop(lt, .4 + i * .2); panel(img, x, 560 + bob(lt, i, 14), 270, 190, k, c); code(img, s, x, 560 + bob(lt, i, 14), 84, INK, k)
    for j, x in enumerate((460, 1460, 960)): B.confetti(img, lt, t + j * .25, x, 380, 22, 1.0, 3 + j, 1.8)


def logo(h): return S.logo_badge(int(h))


def s_outro(img, lt, dur):
    t = at("outro", "ជួបគ្នា", dur); js = at("outro", "ចាវ៉ាស្គ្រីប", dur)
    if lt < t:
        pill(img, "មេរៀនបន្ទាប់", W / 2, 230, 58, NAVY, WHITE, pop(lt, .05))
        k = pop(lt, min(js - .3, .35))
        panel(img, W / 2, 580, 1060, 420, k, YEL, 60); txt(img, "JavaScript", W / 2, 540, 160, INK, k)
        txt(img, "Introduction to JavaScript", W / 2, 690, 52, NAVY, k, "Medium")
        return
    k = pop(lt, t)
    put(img, B.starburst(330, 18, GOLD), W / 2, 420, k, rot=lt * 5); put(img, logo(380), W / 2, 420, k)
    txt(img, "Seksaa Tech", W / 2, 830, 104, NAVY, pop(lt, t + .2)); txt(img, "ជួបគ្នាវីដេអូក្រោយ!", W / 2, 960, 60, INK, pop(lt, t + .4))


def corner(img): put(img, logo(84), W - 80, 78)


SCENES = {"title": s_title, "devices": s_devices, "waiting": s_waiting, "define": s_define, "program": s_program,
          "sandwich": s_sandwich, "steps": s_steps, "same": s_same, "binary": s_binary, "hard": s_hard,
          "languages": s_languages, "translate": s_translate, "everyday": s_everyday, "summary": s_summary,
          "anyone": s_anyone, "outro": s_outro}
OWN_KEYWORDS = set(SCENES)
CHAPTERS = {"devices": NAVY, "define": GOLD, "sandwich": MINT, "binary": NAVY, "languages": GOLD, "everyday": SKY,
            "summary": MINT, "outro": GOLD}        # circle-wipe colour; the other scenes dissolve
# soft pop sound when the voice reaches these phrases
POPS = {"devices": [d[1] for d in DEV], "steps": ["ទីមួយ", "ទីពីរ", "ទីបី", "ទីបួន"], "binary": ["លេខសូន្យ", "លេខមួយ"],
        "languages": [l[1] for l in LANG], "everyday": [e[1] for e in EVERY], "summary": [s[1] for s in SUM]}
