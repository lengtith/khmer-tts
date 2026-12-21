"""iInvited vs web-page invitations — Khmer VO motion ad, 9:16 (TikTok / FB-IG Reels).

cd ad_motion && ../.venv/bin/python iinvited_secure/render.py [out.mp4]
  STILLS=1 → iinvited_secure/out/stills/<id>_<pct>.jpg (no video)
No music (the owner adds it). Light synthesized SFX + Maly VO, one clip per line.
Reuses the partner ad's look and helpers (../iinvited/render.py).
"""
import functools, importlib.util, json, math, os, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "iinvited"))
_spec = importlib.util.spec_from_file_location("irender", ROOT / "iinvited" / "render.py")
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
import sfx  # noqa: E402  (iinvited/sfx.py)

W, H, FPS = R.W, R.H, R.FPS
PINK, PINK_D, PINK_L, GOLD, GOLD_L = R.PINK, R.PINK_D, R.PINK_L, R.GOLD, R.GOLD_L
WHITE, INK, GREY, CREAM = R.WHITE, R.INK, R.GREY, R.CREAM
RED = (232, 52, 64); RED_D = (160, 20, 34); GREEN = (22, 163, 74)
cl, ease, eout, eback, spring, lerp = R.cl, R.ease, R.eout, R.eback, R.spring, R.lerp
put, rrect, glow, text_sprite, icon, logo = R.put, R.rrect, R.glow, R.text_sprite, R.icon, R.logo

REC = D / "rec"
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "iinvited_secure" / "lines"))
LINES = json.loads((D / "script.json").read_text())
LEAD, GAP, END_HOLD, XF = 0.35, 0.34, 2.6, 0.34
HEAD_Y, PHONE_Y, CAP_Y = 225, 1010, 1690
PHONE_IW = 540


# ---------------------------------------------------------------- recordings
class Clip:
    """Sequential reader of a sim recording (VFR → CFR), cropped and scaled."""

    def __init__(self, name, t0=0.0, t1=None, crop=(0, 0, 1206, 2622), out_w=600, speed=1.0):
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(REC / name)], capture_output=True, text=True).stdout)
        t1 = dur if t1 is None else min(t1, dur)
        self.args = (name, t0, t1, crop, speed)
        self.w = out_w; self.h = int(round(crop[3] * out_w / crop[2] / 2)) * 2
        self.len = (t1 - t0) / speed
        self.proc = None; self.idx = -1; self.last = None

    def _open(self):
        name, t0, t1, (x, y, cw, ch), sp = self.args
        vf = (f"fps={FPS * sp},crop={cw}:{ch}:{x}:{y},scale={self.w}:{self.h}:flags=lanczos,"
              f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}")
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(REC / name),
                                      "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.idx = -1

    def get(self, lt):
        want = max(0, int(lt * FPS))
        if self.proc is None or want < self.idx:
            if self.proc: self.proc.kill()
            self._open()
        fs = self.w * self.h * 3
        while self.idx < want:
            buf = self.proc.stdout.read(fs)
            if len(buf) < fs:
                break                                   # past the end: hold the last frame
            self.last = Image.frombuffer("RGB", (self.w, self.h), buf); self.idx += 1
        return self.last


@functools.lru_cache(maxsize=None)
def still(name, t, crop=(0, 0, 1206, 2622)):
    x, y, w, h = crop
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(REC / name)], capture_output=True, text=True).stdout)
    seek = ["-sseof", "-0.05"] if t < 0 else ["-ss", str(min(t, max(0.0, dur - 0.15)))]
    raw = subprocess.run(["ffmpeg", "-v", "error", *seek, "-i", str(REC / name), "-frames:v", "1",
                          "-vf", f"crop={w}:{h}:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return Image.frombuffer("RGB", (w, h), raw)


def phone_at(img, scr, cx=W / 2, cy=PHONE_Y, alpha=1.0, scale=1.0, iw=PHONE_IW, rot=0.0):
    if scr is None: return
    put(img, R.phone(scr, iw), cx, cy, alpha, scale, rot)


# ---------------------------------------------------------------- drawn bits
@functools.lru_cache(maxsize=None)
def fake_qr(size, seed, logo_mark=False, grey=False):
    """A QR-looking pattern (NOT scannable — an ad prop)."""
    n = 29; cell = size // (n + 4); q = cell * (n + 4)
    rng = np.random.default_rng(seed)
    grid = rng.random((n, n)) < 0.47
    fg = (150, 146, 150) if grey else (20, 16, 20)
    im = Image.new("RGBA", (q, q), WHITE + (255,)); d = ImageDraw.Draw(im)
    o = cell * 2
    for (cx, cy) in ((0, 0), (n - 7, 0), (0, n - 7)):
        grid[cy:cy + 8 if cy == 0 else n, cx:cx + 8 if cx == 0 else n] = False
    for y in range(n):
        for x in range(n):
            if grid[y, x]:
                d.rectangle([o + x * cell, o + y * cell, o + (x + 1) * cell - 1, o + (y + 1) * cell - 1], fill=fg)
    for (cx, cy) in ((0, 0), (n - 7, 0), (0, n - 7)):
        X, Y = o + cx * cell, o + cy * cell
        d.rectangle([X, Y, X + 7 * cell - 1, Y + 7 * cell - 1], fill=fg)
        d.rectangle([X + cell, Y + cell, X + 6 * cell - 1, Y + 6 * cell - 1], fill=WHITE)
        d.rectangle([X + 2 * cell, Y + 2 * cell, X + 5 * cell - 1, Y + 5 * cell - 1], fill=fg)
    if logo_mark:
        s = int(q * 0.22)
        d.rounded_rectangle([(q - s) // 2 - 8, (q - s) // 2 - 8, (q + s) // 2 + 8, (q + s) // 2 + 8], 18, fill=WHITE)
        lg = logo(s)
        if grey: lg = lg.convert("LA").convert("RGBA")
        im.alpha_composite(lg, ((q - s) // 2, (q - s) // 2))
    card = rrect(q + 60, q + 60, 36, WHITE, shadow=36).copy()
    m = 72
    card.alpha_composite(im, (m + 30, m + 30))
    return card


@functools.lru_cache(maxsize=None)
def sokha_qr(size):
    """The REAL personal QR of guest សុខា ចាន់ (dev test invitation), from the recording."""
    q = still("c_qr.mov", -1, (254, 1606, 696, 696)).resize((size, size), Image.LANCZOS).convert("RGBA")
    card = rrect(size + 60, size + 60, 36, WHITE, shadow=36).copy()
    card.alpha_composite(q, (72 + 30, 72 + 30))
    return card


@functools.lru_cache(maxsize=None)
def stamp_x(s, col=RED):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=col + (255,))
    w = S // 9; a = S * .3; b = S * .7
    d.line([(a, a), (b, b)], fill=WHITE + (255,), width=w); d.line([(a, b), (b, a)], fill=WHITE + (255,), width=w)
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def stamp_ok(s, col=GREEN):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=col + (255,))
    d.line([(S * .27, S * .52), (S * .44, S * .68), (S * .74, S * .34)], fill=WHITE + (255,), width=S // 10, joint="curve")
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def padlock(s, open_=False, col=WHITE, body=PINK):
    """A padlock. Open = the shackle lifted, its right leg still in the body."""
    S = s * 4; Hh = int(S * 1.3)
    im = Image.new("RGBA", (S, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    by = int(S * .58); bh = Hh - by - 2
    sw = S // 8; r = int(S * .27); cx = S // 2
    lift = int(S * .2) if open_ else 0
    top = by - int(S * .42) - lift                      # top of the shackle arc
    shc = (150, 150, 158, 255)                          # steel
    d.arc([cx - r, top, cx + r, top + 2 * r], 180, 360, fill=shc, width=sw)
    xl, xr = cx - r + sw // 2, cx + r - sw // 2
    d.line([(xr, top + r), (xr, by + sw)], fill=shc, width=sw)              # right leg into the body
    d.line([(xl, top + r), (xl, (top + r + int(S * .12)) if open_ else by + sw)], fill=shc, width=sw)
    d.rounded_rectangle([0, by, S - 1, by + bh], S // 7, fill=body + (255,))
    kh = S // 11
    d.ellipse([cx - kh, by + bh * .42 - kh, cx + kh, by + bh * .42 + kh], fill=col + (255,))
    d.rectangle([cx - kh // 3, by + bh * .42, cx + kh // 3, by + bh * .72], fill=col + (255,))
    return im.resize((s, int(s * 1.3)), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def shield(s):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(S * .5, S * .04), (S * .92, S * .2), (S * .86, S * .62), (S * .5, S * .96), (S * .14, S * .62), (S * .08, S * .2)],
              fill=GREEN + (255,))
    d.line([(S * .3, S * .52), (S * .45, S * .66), (S * .72, S * .36)], fill=WHITE + (255,), width=S // 11, joint="curve")
    return im.resize((s, s), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def eye_off(s, col=WHITE):
    S = s * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=PINK + (255,))
    w = S // 14
    d.arc([S * .18, S * .3, S * .82, S * .78], 200, 340, fill=col + (255,), width=w)
    d.arc([S * .18, S * .22, S * .82, S * .7], 20, 160, fill=col + (255,), width=w)
    d.ellipse([S * .41, S * .41, S * .59, S * .59], fill=col + (255,))
    d.line([(S * .24, S * .24), (S * .76, S * .76)], fill=col + (255,), width=w)
    return im.resize((s, s), Image.LANCZOS)


def chip(label, ic=None, size=44, fill=WHITE, fg=INK, icol=PINK):
    return R.chip(label, ic, size, fill, fg, icol)


@functools.lru_cache(maxsize=64)
def headline(text):
    """Scene title from the script's `caption` (1–2 lines), gold first line."""
    rows = []
    for r in text.split("\n"):
        rows += R.caption_chunks(r, 940, 64) if not rows else R.caption_chunks(r, 940, 50)
    sprites = [text_sprite(r, 64 if i == 0 else 50, GOLD_L if i == 0 else WHITE, "Bold" if i == 0 else "SemiBold")
               for i, r in enumerate(rows)]
    w = max(s.width for s in sprites); h = sum(s.height - 30 for s in sprites) + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for s in sprites:
        im.alpha_composite(s, ((w - s.width) // 2, y)); y += s.height - 30
    return im


def draw_head(img, lid, lt):
    t = cl(lt / 0.45)
    put(img, headline(IDX[lid]["caption"]), W / 2, HEAD_Y + (1 - eout(t)) * 40, eout(t))


# ---------------------------------------------------------------- web-page mock (no real brand)
@functools.lru_cache(maxsize=8)
def web_card(w, h):
    """A plain browser window; the address is masked and the lock is OPEN (not safe)."""
    bar = 70
    im = rrect(w, h + bar, 28, WHITE, shadow=44).copy(); m = 88; d = ImageDraw.Draw(im)
    for i, col in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse([m + 26 + i * 30, m + 27, m + 44 + i * 30, m + 45], fill=col)
    url = rrect(int(w * .62), 40, 20, (242, 238, 240))
    im.alpha_composite(url, (m + (w - url.width) // 2 - 36 + 20, m + 15 - 36))
    lk = padlock(22, True, (200, 40, 50), (200, 40, 50))
    im.alpha_composite(lk, (m + (w - int(w * .62)) // 2 + 38, m + 18))
    ts = text_sprite("••••••••••.com/rsvp", 24, (120, 110, 116), "Medium", shadow=False)
    im.alpha_composite(ts, (m + (w - ts.width) // 2 + 20, m + 35 - ts.height // 2))
    d.rectangle([m, m + bar, m + w, m + bar + 1], fill=(230, 226, 228))
    return im, bar, m


def web_page(img, cx, cy, w, h, body, alpha=1.0, scale=1.0):
    """body(canvas, w, h) draws into a white page; then the card is put centred."""
    card, bar, m = web_card(w, h)
    card = card.copy()
    page = Image.new("RGBA", (w, h), (250, 250, 250, 255))
    body(page, w, h)
    mk = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mk).rounded_rectangle([0, -80, w * 2 - 1, h * 2 - 1], 56, fill=255)
    page.putalpha(mk.resize((w, h), Image.LANCZOS))
    card.alpha_composite(page, (m, m + bar))
    put(img, card, cx, cy, alpha, scale)


# ---------------------------------------------------------------- scenes
class Scene:
    def draw(self, img, lt, d, vo): pass
    def cues(self, d, vo): return []


class Hook(Scene):            # 00 — a QR to a plain web page
    def draw(self, img, lt, d, vo):
        draw_head(img, "00_hook", lt)
        k = spring(lt / 0.9)

        def body(p, w, h):
            dd = ImageDraw.Draw(p)
            t = text_sprite("Wedding RSVP", 44, (60, 60, 60), "Bold", shadow=False)
            p.alpha_composite(t, ((w - t.width) // 2, 40))
            q = fake_qr(420, 11)
            p.alpha_composite(q, ((w - q.width) // 2, 150))
            # a scanner line
            y = 150 + 110 + int((math.sin(lt * 2.6) * .5 + .5) * 400)
            dd.rectangle([w // 2 - 230, y, w // 2 + 230, y + 6], fill=(255, 60, 90, 200))
        web_page(img, W / 2, PHONE_Y - 20, 700, 860, body, cl(lt / .3), 0.85 + 0.15 * k)
        if lt > 1.4:
            q = spring((lt - 1.4) / 0.8)
            put(img, text_sprite("?", 230, RED, "Bold", glow=RED), W / 2 + 300, PHONE_Y - 400, cl((lt - 1.4) / .2), 0.6 + 0.4 * q, 10)

    def cues(self, d, vo): return [(0.15, "pop", -10), (1.45, "stamp", -12)]


FAKE = [("Dara", 0.25), ("Dara", 0.95), ("Dara", 1.6), ("? ? ?", 2.25)]


class Anyone(Scene):          # 01 — anyone replies as anyone
    def draw(self, img, lt, d, vo):
        draw_head(img, "01_anyone", lt)

        def body(p, w, h):
            t = text_sprite("RSVP", 46, (60, 60, 60), "Bold", shadow=False)
            p.alpha_composite(t, ((w - t.width) // 2, 34))
            for i, (n, at) in enumerate(FAKE):
                if lt < at: continue
                k = eout((lt - at) / .3)
                row = rrect(w - 90, 120, 22, (238, 236, 238)).copy()
                nm = text_sprite(n, 46, INK, "SemiBold", shadow=False)
                row.alpha_composite(nm, (36, (row.height - nm.height) // 2))
                gs = text_sprite("Going", 34, GREEN, "SemiBold", shadow=False)
                row.alpha_composite(gs, (row.width - gs.width - 30, (row.height - gs.height) // 2))
                p.alpha_composite(row, (45 + int((1 - k) * 60), 160 + i * 150))
        web_page(img, W / 2, PHONE_Y - 20, 700, 820, body)
        for i, (n, at) in enumerate(FAKE):
            if lt > at + .3:
                s = spring((lt - at - .3) / .6)
                put(img, stamp_x(96), W / 2 + 330, PHONE_Y - 20 - 410 + 158 + 70 + 160 + i * 150 - 50, 1, 0.5 + 0.5 * s, -12)

    def cues(self, d, vo): return [(at + .3, "stamp", -11) for _, at in FAKE]


class NoClose(Scene):         # 02 — the link spreads and can't be closed
    def draw(self, img, lt, d, vo):
        draw_head(img, "02_noclose", lt)
        c = chip("••••••.com/rsvp", "plane", 44)
        put(img, c, W / 2, PHONE_Y - 200, 1, 0.9 + 0.1 * spring(lt / .7))
        for i in range(9):
            a = i / 9 * 2 * math.pi + .3
            k = eout(cl((lt - .25 - i * .07) / .7))
            r = 110 + 250 * k
            bub = rrect(150, 92, 40, (255, 255, 255) if i % 2 else (225, 240, 255), shadow=12)
            x, y = W / 2 + math.cos(a) * r * 1.15, PHONE_Y - 200 + math.sin(a) * r
            put(img, bub, x, y, cl(k * 2), 0.6 + 0.4 * k)
            put(img, icon("users", 40, (90, 120, 160)), x, y, cl(k * 2))
        if lt > 1.5:
            s = spring((lt - 1.5) / .7)
            put(img, glow(260, RED, .45), W / 2, PHONE_Y + 330, cl((lt - 1.5) / .3))
            put(img, padlock(170, True, WHITE, RED), W / 2, PHONE_Y + 320, 1, 0.5 + 0.5 * s)
            put(img, stamp_x(90), W / 2 + 110, PHONE_Y + 400, cl((lt - 1.8) / .2), 0.5 + 0.5 * spring((lt - 1.8) / .6))

    def cues(self, d, vo): return [(0.2, "whoosh", -14), (1.5, "impact", -14), (1.8, "stamp", -12)]


class Turn(Scene):            # 03 — with iInvited: one guest, one link, their name
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = Clip("c_qr.mov", 0.6, None, out_w=600, speed=0.95)
        put(img, glow(520, PINK, .35), W / 2, PHONE_Y, cl(lt / .4))
        draw_head(img, "03_turn", lt)
        k = eout(lt / .6)
        phone_at(img, self.c.get(lt), W / 2, PHONE_Y + (1 - k) * 300, k)
        if lt > 0.9:
            s = spring((lt - .9) / .8)
            tag = chip("សុខា ចាន់", "heart", 46)
            put(img, tag, W / 2 - 230, PHONE_Y - 300, cl((lt - .9) / .2), .6 + .4 * s, -6)

    def cues(self, d, vo): return [(0.05, "sparkle", -14), (0.95, "pop", -10)]


class OnlyMine(Scene):        # 04 — "Only my guests"
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = Clip("a_onlymine.mov", 0.0, None, out_w=600, speed=0.9)
        draw_head(img, "04_onlymine", lt)
        z = 1 + 0.16 * ease((lt - .2) / 1.0)
        phone_at(img, self.c.get(lt), W / 2, PHONE_Y + 260 * (z - 1), 1, z)
        at = self.c.len - 0.05
        if lt > at:
            s = spring((lt - at) / .7)
            put(img, glow(200, GREEN, .5), W / 2 + 330, PHONE_Y - 120, cl((lt - at) / .3))
            put(img, shield(190), W / 2 + 330, PHONE_Y - 120, 1, .4 + .6 * s, 8)

    def cues(self, d, vo):
        return [(0.35, "click", -10), (4.1 / 0.9, "ding", -14)]


class Remove(Scene):          # 05 — remove a guest, their QR/link closes
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = Clip("e_remove.mov", 1.0, None, out_w=600, speed=2.0)
        draw_head(img, "05_close", lt)
        phone_at(img, self.c.get(lt), W / 2, PHONE_Y)
        at = self.c.len - .2
        if lt > at:
            s = spring((lt - at) / .7)
            put(img, glow(220, PINK, .5), W / 2 + 320, PHONE_Y + 260, cl((lt - at) / .3))
            put(img, padlock(150, False, WHITE, PINK), W / 2 + 320, PHONE_Y + 260, 1, .5 + .5 * s, -8)

    def cues(self, d, vo): return [(0.3, "click", -11), (self.c_len() - .2, "stamp", -11)]

    def c_len(self): return (9.77 - 1.0) / 2.0


class NewQr(Scene):           # 05b — old QR stops working, send a new one
    def draw(self, img, lt, d, vo):
        draw_head(img, "05b_newqr", lt)
        old_x = W / 2 - 230 * ease((lt - 1.3) / .6)
        grey = lt > 0.9
        oq = sokha_qr(330)
        if grey:
            g = oq.convert("LA").convert("RGBA"); g.putalpha(oq.getchannel("A").point(lambda v: int(v * .55)))
            oq = g
        put(img, oq, old_x, PHONE_Y - 60, 1, 1 - 0.25 * ease((lt - 1.3) / .6))
        if lt > 0.9:
            s = spring((lt - .9) / .6)
            put(img, stamp_x(130), old_x, PHONE_Y - 60, 1, .5 + .5 * s, -10)
        if lt > 1.5:
            k = eout((lt - 1.5) / .6)
            nx = W / 2 + 230 + (1 - k) * 500
            put(img, glow(300, PINK, .45), nx, PHONE_Y - 60, k)
            put(img, fake_qr(330, 77, True), nx, PHONE_Y - 60, k, .8 + .2 * spring((lt - 1.5) / .8))
            if lt > 2.1:
                put(img, stamp_ok(110), nx + 150, PHONE_Y - 220, 1, .5 + .5 * spring((lt - 2.1) / .6))
        # what the old link now shows (real screen, cropped)
        if lt > 0.6:
            k = eout((lt - .6) / .5)
            strip = still("f_closed.mov", -1, (0, 560, 1206, 300)).resize((860, 214), Image.LANCZOS)
            card = rrect(880, 234, 28, (60, 20, 30), shadow=30).copy()
            mk = Image.new("L", (860, 214), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, 859, 213], 22, fill=255)
            s2 = strip.convert("RGBA"); s2.putalpha(mk)
            card.alpha_composite(s2, (60 + 10, 60 + 10))
            put(img, card, W / 2, PHONE_Y + 330 + (1 - k) * 60, k)

    def cues(self, d, vo): return [(0.9, "stamp", -11), (1.5, "whoosh", -15), (2.1, "ding", -15)]


class Live(Scene):            # 06 — replies arrive at once
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = Clip("b_list.mov", 0.6, None, out_w=600, speed=1.0)
        draw_head(img, "06_live", lt)
        phone_at(img, self.c.get(lt), W / 2, PHONE_Y + 40)
        if lt > .5:
            k = eout((lt - .5) / .45)
            n = rrect(900, 150, 36, WHITE, shadow=30).copy()
            n.alpha_composite(logo(84), (60 + 30, 60 + 33))
            t1 = text_sprite("iInvited · សុខា ចាន់", 34, INK, "Bold", shadow=False)
            t2 = text_sprite("ចូលរួម · ២ នាក់", 32, GREEN, "SemiBold", shadow=False)
            n.alpha_composite(t1, (60 + 140, 60 + 6)); n.alpha_composite(t2, (60 + 140, 60 + 62))
            put(img, n, W / 2, PHONE_Y - 470 + (1 - k) * -160, k)
        for i, (lab, col) in enumerate((("ចូលរួម 3", GREEN), ("មិនចូលរួម 1", RED), ("មិនទាន់ឆ្លើយ 1", GREY))):
            at = 1.4 + i * .3
            if lt > at:
                c = chip(lab, None, 34, WHITE, col)
                put(img, c, W - 30 - c.width / 2 + 60, PHONE_Y - 60 + i * 100, cl((lt - at) / .2), .6 + .4 * spring((lt - at) / .6))

    def cues(self, d, vo): return [(0.5, "ding", -12)] + [(1.4 + i * .3, "pop", -12) for i in range(3)]


class Wishes(Scene):          # 07 — the host decides which wishes show
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = Clip("d_wish.mov", 0.8, None, out_w=600, speed=1.9)
        draw_head(img, "07_wishes", lt)
        phone_at(img, self.c.get(lt), W / 2, PHONE_Y)
        at = 1.7
        if lt > at:
            put(img, eye_off(150), W / 2 + 330, PHONE_Y - 300, 1, .5 + .5 * spring((lt - at) / .6), 8)

    def cues(self, d, vo): return [(0.3, "click", -11), (1.7, "pop", -10)]


FEATS = [("ចន្ទគតិ", "spark", 21.0), ("តន្ត្រី", "music", 4.5), ("វីដេអូ", "camera", 34.0),
         ("ផែនទី", "pin", 44.0), ("QR ចងដៃ", "qr", 51.0)]


class More(Scene):            # 08 — and more, in one invitation
    def draw(self, img, lt, d, vo):
        draw_head(img, "08_more", lt)
        per = max(0.6, (d - .4) / len(FEATS))
        i = min(len(FEATS) - 1, int(lt / per))
        k = (lt - i * per) / per
        scr = still("h_kenor.mov", FEATS[i][2])
        phone_at(img, scr, W / 2, PHONE_Y - 20, 1, 1.0 + .03 * k)
        for j in range(i + 1):
            lab, ic, _ = FEATS[j]
            s = spring((lt - j * per) / .5)
            c = chip(lab, ic, 34)
            left = j % 2 == 0
            x = (40 + c.width / 2 - 60) if left else (W - 40 - c.width / 2 + 60)
            put(img, c, x, PHONE_Y - 300 + j * 130, 1, .6 + .4 * s)

    def cues(self, d, vo):
        per = max(0.6, (d - .4) / len(FEATS))
        return [(j * per, "pop", -12) for j in range(len(FEATS))]


class End(Scene):             # 09 — download today
    def draw(self, img, lt, d, vo):
        s = spring(lt / .9)
        put(img, glow(520, PINK, .5), W / 2, 760, cl(lt / .4))
        put(img, logo(300), W / 2, 700, cl(lt / .2), .5 + .5 * s)
        put(img, text_sprite("iInvited", 110, WHITE, "Bold", glow=PINK), W / 2, 960, cl((lt - .2) / .3))
        put(img, headline(IDX["09_cta"]["caption"]), W / 2, 1180, cl((lt - .4) / .4))
        for i, lab in enumerate(("App Store", "Google Play")):
            at = .9 + i * .2
            if lt > at:
                b = rrect(380, 110, 55, (14, 10, 14), outline=(90, 80, 90), ow=2, shadow=20).copy()
                t = text_sprite(lab, 40, WHITE, "SemiBold", shadow=False)
                b.alpha_composite(t, (40 + (380 - t.width) // 2, 40 + (110 - t.height) // 2))
                put(img, b, W / 2 + (i - .5) * 420, 1420, cl((lt - at) / .2), .7 + .3 * spring((lt - at) / .6))
        R.sparkle_field(img, lt, W / 2, 720, 420, 16, 5)

    def cues(self, d, vo): return [(0.05, "sparkle", -12), (0.9, "pop", -12), (1.1, "pop", -12)]


SCENES = {"00_hook": Hook(), "01_anyone": Anyone(), "02_noclose": NoClose(), "03_turn": Turn(),
          "04_onlymine": OnlyMine(), "05_close": Remove(), "05b_newqr": NewQr(), "06_live": Live(),
          "07_wishes": Wishes(), "08_more": More(), "09_cta": End()}
IDX = {l["id"]: l for l in LINES}
TRANS = {"03_turn": "zoom", "09_cta": "zoom"}


# ---------------------------------------------------------------- timeline / frames
def load_vo():
    out = []
    for l in LINES:
        w, sr = sf.read(VO_DIR / f"{l['id']}.wav", dtype="float32")
        w = w.mean(1) if w.ndim > 1 else w
        out.append((R.trim(w, sr), sr))
    return out


def timeline(clips):
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr
        vs = LEAD if i == 0 else 0.14
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vo_start=vs, vo=vo)); t += d
    return tl, t


def render_frame(si, gt, tl):
    seg = tl[si]; lid = LINES[si]["id"]; lt = max(0.0, gt - seg["start"])
    img = R.background(gt)
    SCENES[lid].draw(img, lt, seg["dur"], seg["vo"])
    vlt = lt - seg["vo_start"]
    chunks = R.caption_chunks(LINES[si]["vo"].replace("អាយអ៊ីនវ៉ៃធីត", "iInvited").replace("ឃ្យូអ", "QR"))
    lens = np.array([len(c.replace(" ", "")) for c in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * seg["vo"]])
    if -0.1 < vlt < seg["vo"] + 0.25:
        j = int(np.clip(np.searchsorted(bounds, max(0, vlt), side="right") - 1, 0, len(chunks) - 1))
        tj = vlt - bounds[j]
        put(img, R.caption_sprite(chunks[j]), W / 2, CAP_Y + (1 - eout(tj / .18)) * 14, cl((vlt + .1) / .12),
            .94 + .06 * eback(tj / .25))
    return img


def frame_at(gt, tl):
    si = max(i for i, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = render_frame(si, gt, tl).convert("RGB")
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - XF / 2 <= gt < bt + XF / 2:
            k = (gt - (bt - XF / 2)) / XF
            A = render_frame(b - 1, gt, tl).convert("RGB") if si == b else img
            B = img if si == b else render_frame(b, gt, tl).convert("RGB")
            img = R.transition(TRANS.get(LINES[b]["id"], "slide"), A, B, k)
    return img


def cues(tl):
    out = []
    for i, seg in enumerate(tl):
        lid = LINES[i]["id"]
        out += [(seg["start"] + t, n, g) for t, n, g in SCENES[lid].cues(seg["dur"], seg["vo"])]
        if i:
            out.append((seg["start"] - XF / 2, "whoosh" if TRANS.get(lid) == "zoom" else "swipe", -16))
    return out


def main():
    clips = load_vo()
    tl, total = timeline(clips)
    print(f"total {total:.2f}s")
    if os.environ.get("STILLS") == "1":
        out = D / "out" / "stills"; out.mkdir(parents=True, exist_ok=True)
        for i, seg in enumerate(tl):
            for pct in (0.3, 0.85):
                gt = seg["start"] + seg["dur"] * pct
                Image.fromarray(R.post(frame_at(gt, tl), 0)).save(out / f"{LINES[i]['id']}_{int(pct * 100)}.jpg", quality=85)
        print("stills ->", out); return
    OUT = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "iInvited_Secure_RSVP_9x16_KH.mp4")
    tmp = D / "out"; tmp.mkdir(exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), seg in zip(clips, tl):
        if sr != SR:
            import librosa
            w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        w = w * 10 ** ((-20 - R.active_db(w)) / 20)
        a = int((seg["start"] + seg["vo_start"]) * SR)
        vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    bus = sfx.render_bus(cues(tl), total)
    bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    n = min(len(vom), len(bus))
    sf.write(tmp / "vo_only.wav", vom[:n], SR)          # for the owner's own music mix
    sf.write(tmp / "mix.wav", vom[:n] + bus[:n], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", str(tmp / "master.wav"), "-map", "0:v", "-map", "1:a",
                            "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT],
                           stdin=subprocess.PIPE)
    nfr = int(round(total * FPS))
    for f in range(nfr):
        enc.stdin.write(R.post(frame_at(f / FPS, tl), f).tobytes())
        if f % 150 == 0: print(f"frame {f}/{nfr}", flush=True)
    enc.stdin.close(); enc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
