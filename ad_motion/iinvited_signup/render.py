"""iInvited partner sign-up how-to (Khmer hype VO + hard music), 4:5 for Facebook.

cd ad_motion && ../.venv/bin/python iinvited_signup/render.py [out.mp4]      STILLS=1 → stills only
Re-uses the drawing kit from iinvited/render.py. The email address in the recording is blurred.
"""
import functools, json, math, os, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "iinvited"))
import render as R          # noqa: E402  (drawing kit)
import sfx                  # noqa: E402
import contact              # noqa: E402

W, H, FPS = 1080, 1350, 30
R.H = H; R.BG = None        # kit draws onto a 4:5 canvas
from render import (put, text_sprite, chip, rrect, glow, icon, logo, lockup, browser, eout, eback, ease, cl, lerp,
                    spring, sparkle_field, ring, cta_button, contact_card, PINK, PINK_L, PINK_D, GOLD, GOLD_L, PLUM,
                    WHITE, INK, GREY, font, transition)

REC = R.REC / "signup.mp4"
MUSIC = pathlib.Path("/Users/sareuon/Documents/Videos/why-install-iinvited/iinvited-music-hard.wav")
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "iinvited_signup" / "vo"))
LINES = json.loads((D / "script.json").read_text())
IDX = {l["id"]: l for l in LINES}
LEAD, GAP, END_HOLD, XF = 0.45, 0.28, 2.2, 0.3
CAP_Y = 1262

# email blur boxes in ORIGINAL recording pixels, with the time range they apply
BLURS = [((772, 343, 1114, 383), 0.0, 22.6),      # email input on "Create a partner account"
         ((778, 366, 1078, 400), 21.5, 81.5)]     # "We sent a 6-digit code to <email>" on "Check your email"


def phrase_t(lid, phrase, vo):
    txt = IDX[lid]["vo"].replace(" ", ""); i = txt.find(phrase.replace(" ", ""))
    off = LEAD if lid == LINES[0]["id"] else 0.12
    return off + (max(0.0, i / len(txt) * vo) if i >= 0 else 0.0)


# ---------------------------------------------------------------- recording reader with privacy blur
class Seg:
    def __init__(self, t0, t1, crop, out_w):
        self.t0, self.t1, self.crop, self.ow = t0, t1, crop, out_w
        x, y, w, h = crop
        self.oh = int(round(h * out_w / w / 2)) * 2
        self.proc = None; self.idx = -1; self.last = None; self.speed = None

    def start(self, play_dur):
        self.speed = max(0.3, (self.t1 - self.t0) / max(0.5, play_dur))
        self.n = max(1, int((self.t1 - self.t0) / self.speed * FPS))

    def _open(self):
        x, y, w, h = self.crop
        vf = f"setpts=(PTS-STARTPTS)/{self.speed},fps={FPS}"
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(self.t0), "-t", str(self.t1 - self.t0),
                                      "-i", str(REC), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.idx = -1

    def get(self, lt):
        want = min(self.n - 1, max(0, int(lt * FPS)))
        if self.proc is None or want < self.idx:
            if self.proc: self.proc.kill()
            self._open()
        fs = 1280 * 800 * 3
        while self.idx < want:
            buf = self.proc.stdout.read(fs)
            if len(buf) < fs:
                self.n = self.idx + 1; break
            self.idx += 1
            src_t = self.t0 + self.idx / FPS * self.speed
            self.last = self._finish(Image.frombuffer("RGB", (1280, 800), buf).copy(), src_t)
        return self.last

    def _finish(self, im, src_t):
        for (x0, y0, x1, y1), a, b in BLURS:
            if a <= src_t <= b:
                box = (x0, y0, x1, y1)
                reg = im.crop(box)
                reg = reg.resize((max(1, reg.width // 10), max(1, reg.height // 10)), Image.BILINEAR).resize(reg.size, Image.NEAREST)
                im.paste(reg.filter(ImageFilter.GaussianBlur(3)), box)
        x, y, w, h = self.crop
        return im.crop((x, y, x + w, y + h)).resize((self.ow, self.oh), Image.LANCZOS)


# ---------------------------------------------------------------- music beats (for pulses)
@functools.lru_cache(maxsize=None)
def beats():
    import librosa
    y, sr = librosa.load(MUSIC, sr=22050, mono=True, duration=60)
    _, bt = librosa.beat.beat_track(y=y, sr=sr)
    return np.array(librosa.frames_to_time(bt, sr=sr))


def beat_pulse(gt):
    b = beats(); i = np.searchsorted(b, gt) - 1
    if i < 0: return 0.0
    return math.exp(-(gt - b[i]) * 7)


# ---------------------------------------------------------------- background (energetic, beat-reactive)
def background(gt):
    img = R.background(gt)
    p = beat_pulse(gt)
    put(img, glow(620, PINK, 0.18 + 0.22 * p), W / 2, 420, 1.0, 1.0 + 0.06 * p)
    return img


def step_head(img, lt, n, title):
    k = eback(lt / .4)
    put(img, chip(f"ជំហានទី {'១២៣'[n - 1]}", None, 34, PINK, WHITE, pad=26, h=70), W / 2, 92, cl(lt / .15), 0.6 + 0.4 * k)
    put(img, text_sprite(title, 66, WHITE, glow=PINK), W / 2, 178 + (1 - eout(lt / .4)) * 30, cl((lt - .08) / .25))


# ---------------------------------------------------------------- scenes
class Hook:
    def draw(self, img, lt, dur, vo, gt):
        k = spring(lt / 1.0, 1.6, 5)
        put(img, glow(300, PINK, .6), W / 2, 330, cl(lt / .2))
        put(img, logo(200), W / 2, 330, cl(lt / .1), 0.3 + 0.7 * k)
        put(img, text_sprite("ចុះឈ្មោះជាដៃគូ", 96, WHITE, glow=PINK), W / 2, 560, cl((lt - .25) / .2), 1.25 - 0.25 * eout((lt - .25) / .35))
        put(img, text_sprite("iInvited", 110, GOLD, glow=GOLD), W / 2, 690, cl((lt - .45) / .2), 1.25 - 0.25 * eout((lt - .45) / .35))
        t3 = phrase_t("00_hook", "បីជំហាន", vo) - 0.1
        for i in range(3):
            ti = t3 + i * 0.22
            kk = eback((lt - ti) / .4)
            put(img, step_bubble(i + 1), W / 2 + (i - 1) * 250, 900, cl((lt - ti) / .1), 0.4 + 0.6 * kk)
        put(img, text_sprite("ងាយៗ ក្នុង ៣ ជំហាន", 54, GOLD_L, "SemiBold"), W / 2, 1060, cl((lt - t3 - .6) / .3))

    def cues(self, dur, vo):
        t3 = phrase_t("00_hook", "បីជំហាន", vo) - 0.1
        return [(0.0, "impact", -6), (0.25, "whoosh", -10), (0.45, "pop", -8)] + [(t3 + i * .22, "pop", -7) for i in range(3)]


@functools.lru_cache(maxsize=None)
def step_bubble(n):
    b = rrect(180, 180, 90, PINK, shadow=24, grad=(PINK_L, PINK), outline=WHITE, ow=5).copy()
    R.put_local(b, text_sprite("១២៣"[n - 1], 96, WHITE, "Bold", shadow=False), b.width / 2, b.height / 2 + 4)
    return b


URL = "partner.iinvited.io/sign-up"


class Link:
    """Animated link: URL types into a big address bar, cursor clicks, the page 'opens'."""

    def draw(self, img, lt, dur, vo, gt):
        put(img, text_sprite("ចុចតំណភ្ជាប់", 84, WHITE, glow=PINK), W / 2, 200, cl(lt / .2), 1.2 - 0.2 * eout(lt / .3))
        put(img, text_sprite("ក្នុងប៉ុស្តិ៍នេះ", 56, GOLD_L, "SemiBold"), W / 2, 300, cl((lt - .15) / .2))
        n = int(cl((lt - 0.25) / 1.0) * len(URL))
        k = eback((lt - .1) / .4)
        put(img, url_bar(URL[:n], n < len(URL) and int(lt * 4) % 2 == 0), W / 2, 560, cl(lt / .15), 0.85 + 0.15 * k)
        # cursor arrives & clicks the button
        tc = 1.45
        btn_y = 790
        pulse = 1 + 0.05 * math.sin(max(0, lt - tc) * 9) * cl((lt - tc) / .2)
        put(img, glow(320, PINK, .5), W / 2, btn_y, cl((lt - .9) / .3))
        put(img, cta_button(), W / 2, btn_y, cl((lt - .9) / .15), (0.6 + 0.4 * eback((lt - .9) / .4)) * pulse)
        cx = lerp(900, W / 2 + 120, eout((lt - 1.0) / .45)); cy = lerp(1100, btn_y + 30, eout((lt - 1.0) / .45))
        if lt > 1.0:
            if lt > tc:
                ph = (lt - tc) % 0.9
                put(img, ring(), W / 2 + 110, btn_y + 20, 1 - ph / .9, 0.5 + ph * 1.4)
            put(img, cursor(), cx + 18, cy + 26, cl((lt - 1.0) / .15), 0.92 if tc < lt < tc + .12 else 1.0)
        # "link below" arrow bouncing
        ka = cl((lt - 1.7) / .3)
        put(img, down_arrow(), W / 2, 1010 + 14 * math.sin(lt * 8), ka)
        put(img, text_sprite("តំណភ្ជាប់នៅក្នុង Caption", 40, WHITE, "SemiBold"), W / 2, 1110, ka)

    def cues(self, dur, vo):
        return ([(0.0, "whoosh", -10), (0.25, "typing", -10), (0.75, "typing", -12), (0.9, "pop", -9),
                 (1.45, "click", -5), (1.47, "ding", -12), (1.7, "swipe", -12)])


@functools.lru_cache(maxsize=None)
def url_bar(text, caret):
    w, h = 900, 120
    b = rrect(w, h, 60, WHITE, shadow=28, outline=PINK, ow=4).copy(); m = 56
    lk = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lk)
    d.rounded_rectangle([14, 26, 46, 52], 5, fill=(30, 160, 90, 255)); d.arc([19, 8, 41, 36], 180, 360, fill=(30, 160, 90, 255), width=6)
    b.alpha_composite(lk, (m + 34, m + 30))
    ts = text_sprite(text or " ", 46, INK, "SemiBold", shadow=False)
    b.alpha_composite(ts, (m + 110 - 23, m + (h - ts.height) // 2))
    if caret:
        x = m + 110 + ts.width - 46 + 4
        ImageDraw.Draw(b).rectangle([x, m + 32, x + 4, m + h - 32], fill=PINK + (255,))
    return b


@functools.lru_cache(maxsize=None)
def cursor():
    S = 64 * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, 0), (0, S * .8), (S * .22, S * .62), (S * .36, S * .95), (S * .5, S * .88), (S * .37, S * .56), (S * .62, S * .56)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=14)
    return im.resize((64, 64), Image.LANCZOS)


@functools.lru_cache(maxsize=None)
def down_arrow():
    S = 90 * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([S * .4, S * .05, S * .6, S * .55], fill=GOLD + (255,))
    d.polygon([(S * .12, S * .5), (S * .88, S * .5), (S * .5, S * .95)], fill=GOLD + (255,))
    return im.resize((90, 90), Image.LANCZOS)


class Step:
    """Plays recording segments (sped to fit the VO) inside a browser card, with chips on key words."""

    def __init__(self, n, title, lid, segs, chips, card_w=600, card_y=735, extra=None):
        self.n, self.title, self.lid, self.segs_def, self.chips = n, title, lid, segs, chips
        self.card_w, self.card_y, self.extra = card_w, card_y, extra
        self.segs = None

    def build(self, dur):
        if self.segs is None:
            self.segs = [Seg(*s[:4]) for s in self.segs_def]
            total_src = sum(s[1] - s[0] for s in self.segs_def)
            play = dur - 0.35
            for s, d in zip(self.segs, self.segs_def):   # time share per segment: weight (5th item) or source length
                w = d[4] if len(d) > 4 else (d[1] - d[0]) / total_src
                s.start(play * w)

    def seg_at(self, lt):
        t = max(0.0, lt - 0.2)
        for i, s in enumerate(self.segs):
            d = s.n / FPS
            if t < d or i == len(self.segs) - 1:
                return i, s, t
            t -= d

    def draw(self, img, lt, dur, vo, gt):
        self.build(dur)
        step_head(img, lt, self.n, self.title)
        i, s, t = self.seg_at(lt)
        fr = s.get(t)
        k = eout((lt - .05) / .45)
        sc = 0.97 + 0.03 * ease(lt / max(1, dur)) + 0.012 * beat_pulse(gt)
        put(img, browser(fr, self.card_w), W / 2, lerp(1500, self.card_y, k), cl((lt - .05) / .2), sc)
        if i > 0:
            tcut = 0.2 + sum(x.n / FPS for x in self.segs[:i])
            f = 1 - cl((lt - tcut) / .15)
            if f > 0: put(img, glow(600, WHITE, .7 * f), W / 2, self.card_y)
        for j, (label, ic, phrase) in enumerate(self.chips):
            t0 = phrase_t(self.lid, phrase, vo)
            kk = eback((lt - t0) / .35)
            side = -1 if j % 2 == 0 else 1
            y = 470 + (j // 2) * 120 + (j % 2) * 60
            x = W / 2 + side * 330
            put(img, chip(label, ic, 40, h=92), x + (1 - eout((lt - t0) / .3)) * side * 200, y, cl((lt - t0) / .1), 0.7 + 0.3 * kk)
        if self.extra:
            self.extra(img, lt, dur, vo)

    def cues(self, dur, vo):
        self.build(dur)
        c = [(0.0, "whoosh", -10)]
        acc = 0.2
        for s in self.segs[:-1]:
            acc += s.n / FPS; c.append((acc, "swipe", -10))
        for _, _, ph in self.chips:
            c.append((phrase_t(self.lid, ph, vo), "pop", -9))
        return c


def privacy_tag(img, lt, dur, vo):
    put(img, chip("អ៊ីមែលត្រូវបានលាក់", "check", 28, (40, 30, 38), WHITE, icol=(30, 160, 90), pad=18, h=60), W / 2, 1180, cl((lt - .8) / .3) * 0.9)


class Done:
    def __init__(self):
        self.seg = Seg(120.0, 127.0, (0, 0, 1280, 800), 800)

    def draw(self, img, lt, dur, vo, gt):
        if self.seg.speed is None: self.seg.start(dur)
        fr = self.seg.get(max(0, lt - .1))
        k = eout(lt / .4)
        put(img, browser(fr, 800), W / 2, lerp(1300, 930, k), cl(lt / .2), 0.96 + 0.04 * ease(lt / dur))
        kk = spring((lt - .1) / 1.0, 1.6, 5)
        put(img, check_badge(), W / 2, 180, cl((lt - .1) / .1), 0.3 + 0.7 * kk)
        put(img, text_sprite("រួចរាល់!", 110, GOLD, glow=GOLD), W / 2, 365, cl((lt - .25) / .2), 1.2 - 0.2 * eout((lt - .25) / .3))
        put(img, text_sprite("អ្នកជាដៃគូ iInvited ហើយ", 52, WHITE), W / 2, 500, cl((lt - .5) / .3))
        confetti(img, lt, W / 2, 260)

    def cues(self, dur, vo):
        return [(0.0, "impact", -5), (0.08, "kaching", -8), (0.1, "sparkle", -10), (0.3, "hearts", -14)]


@functools.lru_cache(maxsize=None)
def check_badge():
    b = rrect(190, 190, 95, (30, 170, 95), shadow=26, outline=WHITE, ow=6).copy()
    R.put_local(b, icon("check", 120, WHITE), b.width / 2, b.height / 2)
    return b


def confetti(img, lt, cx, cy, n=46, seed=8):
    r = np.random.default_rng(seed)
    cols = [PINK, GOLD, PINK_L, (120, 200, 255), (130, 220, 160), WHITE]
    for i in range(n):
        a = r.uniform(-math.pi, 0); v = r.uniform(500, 1100); col = cols[i % len(cols)]
        sz = int(r.uniform(14, 26)); spin = r.uniform(-500, 500)
        t = lt - 0.05
        if t <= 0: continue
        x = cx + math.cos(a) * v * t; y = cy + math.sin(a) * v * t + 900 * t * t
        if y > H + 40: continue
        put(img, confetto(sz, col), x, y, cl(1.8 - t), 1.0, rot=spin * t)


@functools.lru_cache(maxsize=None)
def confetto(s, col):
    im = Image.new("RGBA", (s, int(s * .55)), col + (255,)); return im


class CTA:
    def draw(self, img, lt, dur, vo, gt):
        R.poster_bg(img, 1.0, 0.82, 1.06 - 0.05 * lt / max(dur, 1)) if hasattr(R, "poster_bg") else None
        p = beat_pulse(gt)
        k = spring((lt - .05) / 1.1, 1.3, 5)
        put(img, glow(300, PINK, .55 + .2 * p), W / 2, 230)
        put(img, logo(190), W / 2, 220, cl(lt / .12), (0.3 + 0.7 * k) * (1 + .04 * p))
        put(img, text_sprite("ចុះឈ្មោះឥតគិតថ្លៃ ថ្ងៃនេះ!", 72, GOLD_L, glow=GOLD), W / 2, 410, cl((lt - .2) / .3))
        n = int(cl((lt - 0.4) / 0.8) * len(URL))
        put(img, url_bar(URL[:n], n < len(URL) and int(lt * 4) % 2 == 0), W / 2, 560, cl((lt - .3) / .2), 0.85 + 0.15 * eback((lt - .3) / .4))
        pulse = 1 + 0.045 * math.sin(max(0, lt - 1.3) * 6.5)
        put(img, cta_button(), W / 2, 720, cl((lt - .9) / .15), (0.6 + 0.4 * eback((lt - .9) / .4)) * pulse)
        tap = (lt - 1.5) % 2.4
        if lt > 1.5 and tap < 0.6:
            put(img, ring(), W / 2 + 150, 745, 1 - tap / .6, 0.5 + tap * 1.6)
        kc = eout((lt - 1.2) / .5)
        put(img, contact_card(), W / 2, lerp(1080, 960, kc), cl((lt - 1.2) / .3))
        sparkle_field(img, lt, W / 2, 400, 420, 10, 31)

    def cues(self, dur, vo):
        c = [(0.0, "impact", -5), (0.3, "typing", -12), (0.9, "pop", -8), (1.2, "whoosh", -12)]
        t = 1.5
        while t < dur - .4:
            c.append((t, "click", -11)); t += 2.4
        return c


SCENES = {
    "00_hook": Hook(), "01_link": Link(),
    "02_step1": Step(1, "បង្កើតគណនី", "02_step1",
                     [(2.6, 21.6, (690, 50, 476, 680), 760)],
                     [("ឈ្មោះ", None, "ឈ្មោះ"), ("អ៊ីមែល", "mail", "អ៊ីមែល"), ("ពាក្យសម្ងាត់", None, "ពាក្យសម្ងាត់"),
                      ("Google / Apple", None, "ហ្គូហ្គល")], extra=privacy_tag),
    "03_step2": Step(2, "ផ្ទៀងផ្ទាត់អ៊ីមែល", "03_step2",
                     [(22.0, 26.0, (690, 120, 476, 560), 760, 0.35), (72.5, 80.5, (690, 120, 476, 560), 760, 0.65)],
                     [("លេខកូដ ៦ ខ្ទង់", "mail", "លេខកូដ"), ("ផ្ទៀងផ្ទាត់", "check", "ផ្ទៀងផ្ទាត់")], extra=privacy_tag),
    "04_step3": Step(3, "ព័ត៌មានហាង", "04_step3",
                     [(87.0, 120.5, (395, 120, 490, 600), 760)],
                     [("ឈ្មោះហាង", None, "ឈ្មោះហាង"), ("លេខទូរស័ព្ទ", "phone", "លេខទូរស័ព្ទ"), ("ទីតាំង", "pin", "ទីតាំង")]),
    "05_done": Done(), "06_cta": CTA(),
}
TRANS = ["zoom", "flash", "slide", "slide", "flash", "zoom"]


# ---------------------------------------------------------------- timeline / frames
def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 8, len(e)) * hop] if len(on) else w


def load():
    clips = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            clips.append((trim(w, sr), sr))
        else:
            clips.append((None, 48000))
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else 4.0
        vs = LEAD if i == 0 else 0.12
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else GAP)
        tl.append(dict(start=t, dur=d, vo_start=vs, vo=vo)); t += d
    return clips, tl, t


def caption(img, si, lt, seg):
    vlt = lt - seg["vo_start"]
    chunks = R.caption_chunks(LINES[si]["vo"], maxw=900)
    lens = np.array([len(c.replace(" ", "")) for c in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * seg["vo"]])
    if -0.1 < vlt < seg["vo"] + 0.25:
        j = int(np.clip(np.searchsorted(bounds, max(0, vlt), side="right") - 1, 0, len(chunks) - 1))
        tj = vlt - bounds[j]
        put(img, R.caption_sprite(chunks[j]), W / 2, CAP_Y + (1 - eout(tj / .18)) * 12, cl((vlt + .1) / .12), 0.94 + 0.06 * eback(tj / .25))


def render_frame(si, gt, tl):
    seg = tl[si]; lt = max(0.0, gt - seg["start"])
    img = background(gt)
    SCENES[LINES[si]["id"]].draw(img, lt, seg["dur"], seg["vo"], gt)
    caption(img, si, gt - seg["start"], seg)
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
            img = transition(TRANS[(b - 1) % len(TRANS)], A, B, k)
    return img


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.35 * np.clip((((_xx - W / 2) / (W * .75)) ** 2 + ((_yy - H / 2) / (H * .72)) ** 2) - 0.15, 0, 1))[..., None]
GRAIN = [np.random.default_rng(s).normal(0, 3.5, (H, W, 1)).astype(np.float32) for s in range(4)]


def post(img, f):
    return (np.asarray(img, np.float32) * VIG + GRAIN[f % 4]).clip(0, 255).astype(np.uint8)


def main():
    clips, tl, total = load()
    print(f"total {total:.2f}s")
    if os.environ.get("STILLS") == "1":
        out = D / "out" / "stills"; out.mkdir(parents=True, exist_ok=True)
        for i, seg in enumerate(tl):
            for pct in (0.3, 0.75):
                Image.fromarray(post(frame_at(seg["start"] + seg["dur"] * pct, tl), 0)).save(out / f"{LINES[i]['id']}_{int(pct*100)}.jpg", quality=88)
        print("stills ->", out); return
    if any(c[0] is None for c in clips):
        raise SystemExit("missing VO")
    OUT = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "iInvited_Partner_Signup_HowTo_4x5_KH.mp4")
    tmp = D / "out"; tmp.mkdir(exist_ok=True); SR = 48000
    import librosa
    # ---- VO
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), seg in zip(clips, tl):
        if sr != SR: w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        w = w * 10 ** ((-20 - R.active_db(w)) / 20)
        a = int((seg["start"] + seg["vo_start"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo = vo[: int(total * SR)]; vo /= np.abs(vo).max() / 0.9
    sf.write(tmp / "vo_raw.wav", vo, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af",
                    R.VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7", "-ar", str(SR), "-ac", "1", tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    # ---- music: level down to ~-21 LUFS, duck under the voice, fade out at the end
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MUSIC), "-t", f"{total:.3f}", "-af",
                    f"loudnorm=I=-21:TP=-3:LRA=11,afade=t=out:st={max(0, total - 2.5):.2f}:d=2.5", "-ar", str(SR), "-ac", "2",
                    tmp / "music.wav"], check=True)
    mus, _ = sf.read(tmp / "music.wav", dtype="float32")
    n = min(len(vom), len(mus))
    env = np.abs(vom[:n]); k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same"); env = env / (env.max() + 1e-9)
    duck = 1 - 0.45 * np.clip(env * 4, 0, 1)                       # up to -5 dB under speech
    mus = mus[:n] * duck[:, None]
    # ---- SFX
    cues = []
    for i, seg in enumerate(tl):
        for t, nm, g in SCENES[LINES[i]["id"]].cues(seg["dur"], seg["vo"]):
            cues.append((seg["start"] + t, nm, g))
        if i > 0:
            cues.append((seg["start"] - XF / 2, {"zoom": "whoosh", "slide": "swipe", "flash": "whoosh_down"}[TRANS[(i - 1) % len(TRANS)]], -12))
    bus = sfx.render_bus(cues, total)[:n]
    bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    mix = mus + (vom[:n] + bus)[:, None]
    sf.write(tmp / "mix.wav", mix, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(tmp / "master.wav"), "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    nfr = int(round(total * FPS))
    for f in range(nfr):
        enc.stdin.write(post(frame_at(f / FPS, tl), f).tobytes())
        if f % 300 == 0: print(f"frame {f}/{nfr}", flush=True)
    enc.stdin.close(); enc.wait(); print("wrote", OUT)


if __name__ == "__main__":
    main()
