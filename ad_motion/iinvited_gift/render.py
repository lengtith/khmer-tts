"""iInvited gift-QR lock — Khmer VO motion ad, 9:16.

cd ad_motion && ../.venv/bin/python iinvited_gift/render.py [out.mp4]
  STILLS=1 → iinvited_gift/out/stills/
Built on ../iinvited_secure/render.py (same look, helpers, timeline and mix);
only the scenes are new. No music.

Claims checked against the app (e-invitation repo, gift-lock spec 2026-11-01):
the owner's one switch "Lock gift details" (GiftDrawer) → only the owner may
change the QR / bank details, enforced by the server (invitations/update.ts);
anyone else's attempt is dropped and the OWNER gets the push
"Gift details are locked: a change from {name} was not saved".
"""
import functools, importlib.util, json, math, os, pathlib, sys
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
ROOT = D.parent
_spec = importlib.util.spec_from_file_location("secure", ROOT / "iinvited_secure" / "render.py")
S = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S)
R = S.R

W, H = S.W, S.H
PINK, GOLD, GOLD_L, WHITE, INK, GREY = S.PINK, S.GOLD, S.GOLD_L, S.WHITE, S.INK, S.GREY
RED, GREEN = S.RED, S.GREEN
cl, ease, eout, spring = S.cl, S.ease, S.eout, S.spring
put, rrect, glow, text_sprite, logo = S.put, S.rrect, S.glow, S.text_sprite, S.logo
PY = S.PHONE_Y

# ---- point the shared engine at this ad
S.D = D
S.REC = D / "rec"
S.VO_DIR = ROOT / "voices" / "maly" / "iinvited_gift" / "lines"
S.LINES = json.loads((D / "script.json").read_text())
S.IDX = {l["id"]: l for l in S.LINES}
head = S.draw_head


# ---------------------------------------------------------------- props
@functools.lru_cache(maxsize=None)
def gift_card(name, seed, bad=False, w=520):
    """A KHQR-style gift card (made up, not scannable). bad = someone else's."""
    top = (200, 30, 40) if not bad else (60, 60, 66)
    h = int(w * 1.32)
    card = rrect(w, h, 34, WHITE, shadow=40).copy(); m = 80
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([m, m, m + w, m + 110], 34, fill=top + (255,)); d.rectangle([m, m + 60, m + w, m + 110], fill=top + (255,))
    t = text_sprite("KHQR", 46, WHITE, "Bold", shadow=False); card.alpha_composite(t, (m + (w - t.width) // 2, m + 55 - t.height // 2))
    n = text_sprite(name, 36, INK, "Bold", shadow=False); card.alpha_composite(n, (m + 34, m + 120))
    q = S.fake_qr(int(w * 0.7), seed)
    qi = q.crop((72, 72, q.width - 72, q.height - 72))
    card.alpha_composite(qi, (m + (w - qi.width) // 2, m + 200))
    return card


@functools.lru_cache(maxsize=None)
def guest_dot(s=110):
    b = rrect(s, s, s // 2, WHITE, shadow=16).copy()
    ic = R.icon("users", int(s * .5), (90, 120, 160))
    b.alpha_composite(ic, ((b.width - ic.width) // 2, (b.height - ic.height) // 2))
    return b


OURS = "សុខា & ដារ៉ា"
THIEF = "????????"


def coin_burst(img, lt, x0, y0, x1, y1, n=10, start=0.0, span=1.4):
    for i in range(n):
        t = (lt - start - i * span / n) / 0.7
        if 0 < t < 1:
            k = ease(t)
            x = x0 + (x1 - x0) * k + math.sin(i * 1.7) * 60 * (1 - k)
            y = y0 + (y1 - y0) * k - math.sin(k * math.pi) * 160
            put(img, R.coin(64), x, y, 1 - 0.3 * t)


# ---------------------------------------------------------------- scenes
class Hook(S.Scene):          # 00 — hundreds of guests scan the gift QR
    def draw(self, img, lt, d, vo):
        head(img, "00_hook", lt)
        scr = S.still("h_kenor.mov", 51.0)
        S.phone_at(img, scr, W / 2, PY, cl(lt / .3), .9 + .1 * eout(lt / .6))
        for i in range(8):
            a = i / 8 * 2 * math.pi + .4
            at = .4 + i * .12
            if lt > at:
                k = spring((lt - at) / .6)
                x, y = W / 2 + math.cos(a) * 440, PY - 60 + math.sin(a) * 520
                put(img, guest_dot(), x, y, 1, .5 + .5 * k)
        coin_burst(img, lt, W / 2, PY - 60, W / 2, PY - 60, 0)

    def cues(self, d, vo): return [(0.1, "pop", -12)] + [(.4 + i * .12, "tick", -16) for i in range(8)]


class Swap(S.Scene):          # 01 — someone swaps the QR for theirs
    def draw(self, img, lt, d, vo):
        head(img, "01_swap", lt)
        f = 1.3                                            # flip time
        k = cl((lt - f) / .5)
        sx = abs(math.cos(k * math.pi))
        card = gift_card(OURS, 3) if k < .5 else gift_card(THIEF, 99, True)
        c2 = card.resize((max(1, int(card.width * sx)), card.height), Image.BICUBIC)
        if k >= .5: put(img, glow(380, RED, .45), W / 2, PY - 40, cl((lt - f - .25) / .3))
        put(img, c2, W / 2, PY - 40)
        if lt > f + .2:
            put(img, R.chip("ប្តូរ QR", None, 40, RED, WHITE), W / 2 + 280, PY - 470, 1, .5 + .5 * spring((lt - f - .2) / .6), 8)

    def cues(self, d, vo): return [(1.3, "whoosh", -12), (1.55, "stamp", -11)]


class Back(S.Scene):          # 02 — money goes to them, then they swap back
    def draw(self, img, lt, d, vo):
        head(img, "02_back", lt)
        f = d * .62
        k = cl((lt - f) / .5)
        sx = abs(math.cos(k * math.pi))
        card = gift_card(THIEF, 99, True) if k < .5 else gift_card(OURS, 3)
        c2 = card.resize((max(1, int(card.width * sx)), card.height), Image.BICUBIC)
        put(img, c2, W / 2, PY - 40)
        coin_burst(img, lt, W / 2, PY + 700, W / 2 + 330, PY - 470, 12, 0.2, f - .6)
        if lt < f:
            wal = R.chip("គណនីគេ", None, 40, (60, 60, 66), WHITE)
            put(img, wal, W / 2 + 330, PY - 470, cl(lt / .3))

    def cues(self, d, vo):
        return [(0.3 + i * .18, "kaching" if i % 4 == 0 else "tick", -18) for i in range(8)] + [(d * .62, "whoosh", -13)]


class Unknown(S.Scene):       # 03 — you never know
    def draw(self, img, lt, d, vo):
        head(img, "03_unknown", lt)
        put(img, gift_card(OURS, 3), W / 2, PY - 40, 1)
        put(img, R.text_sprite("?", 260, GOLD_L, "Bold", glow=GOLD), W / 2 + 300, PY - 420, cl(lt / .3),
            .6 + .4 * spring(lt / .8), -8)

    def cues(self, d, vo): return [(0.1, "impact", -16)]


class Turn(S.Scene):          # 04 — "Lock gift details"
    def __init__(self): self.c = None

    def draw(self, img, lt, d, vo):
        if self.c is None: self.c = S.Clip("a_lock.mov", 0.4, None, out_w=600, speed=1.6)
        put(img, glow(520, PINK, .35), W / 2, PY, cl(lt / .4))
        head(img, "04_turn", lt)
        z = 1 + .14 * ease((lt - self.c.len + 1.4) / .8)
        S.phone_at(img, self.c.get(lt), W / 2, PY + 380 * (z - 1), 1, z)
        at = self.c.len - .4
        if lt > at:
            put(img, S.padlock(150, False, WHITE, PINK), W / 2 + 330, PY - 330, 1, .5 + .5 * spring((lt - at) / .6), 8)

    def cues(self, d, vo): return [(0.05, "sparkle", -14), (self.cl_() - .4, "stamp", -11)]

    def cl_(self): return (10.06 - .4) / 1.6


class OnlyYou(S.Scene):       # 05 — only you can change it
    def draw(self, img, lt, d, vo):
        head(img, "05_only", lt)
        put(img, gift_card(OURS, 3), W / 2, PY - 40)
        k = spring((lt - .2) / .8)
        put(img, glow(300, PINK, .5), W / 2, PY + 120, cl((lt - .2) / .3))
        put(img, S.padlock(230, False, WHITE, PINK), W / 2, PY + 130 - (1 - cl(k)) * 200, cl((lt - .2) / .2), .6 + .4 * k)
        if lt > 1.2:
            put(img, R.chip("មានតែអ្នក", "heart", 44), W / 2, PY + 470, 1, .5 + .5 * spring((lt - 1.2) / .6))

    def cues(self, d, vo): return [(0.3, "stamp", -10), (1.2, "pop", -12)]


class Others(S.Scene):        # 06 — partners and helpers can't
    def draw(self, img, lt, d, vo):
        head(img, "06_partner", lt)
        put(img, gift_card(OURS, 3), W / 2, PY - 40)
        put(img, S.padlock(150, False, WHITE, PINK), W / 2, PY + 200)
        for i, lab in enumerate(("ដៃគូ", "អ្នកជួយរៀបចំ")):
            side = -1 if i == 0 else 1
            t = cl((lt - .2 - i * .35) / .9)
            hit = .55
            if t < hit: p = ease(t / hit)
            else: p = 1 - .35 * eout((t - hit) / (1 - hit))
            x = W / 2 + side * (520 - 300 * p)
            y = PY - 200 + i * 300
            put(img, R.chip(lab, "users", 40), x, y, cl(t * 4))
            if t > hit:
                put(img, S.stamp_x(84), x + side * -10, y - 70, 1, .5 + .5 * spring((t - hit) / .5))

    def cues(self, d, vo): return [(.2 + .55 * .9, "stamp", -12), (.55 + .55 * .9, "stamp", -12)]


class Alert(S.Scene):         # 07 — the owner is told at once
    def draw(self, img, lt, d, vo):
        head(img, "07_alert", lt)
        scr = S.still("a_lock.mov", -1)
        S.phone_at(img, scr, W / 2, PY + 60)
        if lt > .4:
            k = eout((lt - .4) / .45)
            n = rrect(940, 190, 38, WHITE, shadow=34).copy()
            n.alpha_composite(logo(90), (68 + 30, 68 + 48))
            t0 = text_sprite("iInvited", 30, GREY, "SemiBold", shadow=False)
            t1 = text_sprite("Gift details are locked:", 34, INK, "Bold", shadow=False)
            t2 = text_sprite("a change from Dara was not saved", 32, INK, "Medium", shadow=False)
            n.alpha_composite(t0, (68 + 145, 68 + 2)); n.alpha_composite(t1, (68 + 145, 68 + 46)); n.alpha_composite(t2, (68 + 145, 68 + 94))
            put(img, n, W / 2, PY - 420 + (1 - k) * -200, k)

    def cues(self, d, vo): return [(0.4, "ding", -10)]


class End(S.Scene):           # 08 — download today
    def draw(self, img, lt, d, vo):
        s = spring(lt / .9)
        put(img, glow(520, PINK, .5), W / 2, 760, cl(lt / .4))
        put(img, logo(300), W / 2, 700, cl(lt / .2), .5 + .5 * s)
        put(img, text_sprite("iInvited", 110, WHITE, "Bold", glow=PINK), W / 2, 960, cl((lt - .2) / .3))
        put(img, S.headline(S.IDX["08_cta"]["caption"]), W / 2, 1180, cl((lt - .4) / .4))
        for i, lab in enumerate(("App Store", "Google Play")):
            at = .9 + i * .2
            if lt > at:
                b = rrect(380, 110, 55, (14, 10, 14), outline=(90, 80, 90), ow=2, shadow=20).copy()
                t = text_sprite(lab, 40, WHITE, "SemiBold", shadow=False)
                b.alpha_composite(t, (40 + (380 - t.width) // 2, 40 + (110 - t.height) // 2))
                put(img, b, W / 2 + (i - .5) * 420, 1420, cl((lt - at) / .2), .7 + .3 * spring((lt - at) / .6))
        R.sparkle_field(img, lt, W / 2, 720, 420, 16, 5)

    def cues(self, d, vo): return [(0.05, "sparkle", -12), (0.9, "pop", -12), (1.1, "pop", -12)]


S.SCENES = {"00_hook": Hook(), "01_swap": Swap(), "02_back": Back(), "03_unknown": Unknown(),
            "04_turn": Turn(), "05_only": OnlyYou(), "06_partner": Others(), "07_alert": Alert(), "08_cta": End()}
S.TRANS = {"04_turn": "zoom", "08_cta": "zoom"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.argv.append(str(ROOT / "iInvited_Gift_Lock_9x16_KH.mp4"))
    S.main()
