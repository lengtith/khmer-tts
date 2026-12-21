"""Seksaa Tech Academy kids coding class: Facebook ad. 9:16 ONLY (1080x1920), about 55 s.
Motion style 2 `bright` (bright/bright_theme.py): cream background, thick ink outlines, flat colours, bounce/squash,
pop pills. Real class footage sits in rounded thick-outline photo cards, with bright code-drawn graphics around it.
Voice: Dara (VOICE=dara, style explainer). Light SFX, NO music (the user adds it). NO captions.
No fade-in from black: frame 0 is the first shot with its footage card fully visible (user 2026-12-16).

cd ad_motion && ../.venv/bin/python kids_coding_ad/render_kids_coding_ad.py
  STILLS=1 [PCTS=0.3,0.8] [ONLY=00,03]  -> kids_coding_ad/out/stills_9x16/
  OUT=/path/file.mp4 overrides the output (default ~/Documents/Videos/seksaahub/kids_coding_ad/...)
  VOICE=dara (default) -> voices/<VOICE>/kids_coding_ad/vo/<id>.wav;  TIGHTEN=0 keeps Dara's pauses as recorded
VO: ../.venv/bin/python kids_coding_ad/kids_coding_ad_vo.py
Footage: ~/Documents/Videos/KidsActivity + temp/future_creators. Each shot is cropped/graded/scaled once by ffmpeg
into out/shots/<key>/ (cached); see SHOTS.
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

if os.environ.get("HORIZONTAL"):
    raise SystemExit("kids_coding_ad is 9:16 only (user choice): unset HORIZONTAL")

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "bright"), str(ROOT / "iinvited")]
import contact  # noqa: E402
import sfx  # noqa: E402
import bright_theme as B  # noqa: E402
from bright_theme import INK, WHITE, PINK, GOLD, MINT, SKY, LILAC, ORANGE, CREAM, put, pop, seg, ease_out, ease_io  # noqa: E402

W, H = 1080, 1920
FPS = 30
TAG = "9x16"
NAVY = (8, 43, 81)                         # Seksaa brand navy / gold
BGOLD = (233, 162, 48)
LINES = json.loads((D / "script.json").read_text())
VOICE = os.environ.get("VOICE", "dara")
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / VOICE / "kids_coding_ad" / "vo"))
OUT = pathlib.Path(os.environ.get("OUT", pathlib.Path.home() / "Documents/Videos/seksaahub/kids_coding_ad"
                                  / "Seksaa_KidsCoding_Ad_9x16_KH.mp4"))
WORK = D / "out"
LOGO = ROOT / "assets" / "seksaa_logo.jpg"
LEAD, GAP, SCENE_GAP, TAIL, END_HOLD, XF = 0.3, 0.12, 0.3, 0.25, 2.6, 0.5
EST_CPS = 13.5                              # Dara explainer preset speed (estimate before the VO exists)
VOICE_FX = ("highpass=f=70,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
            "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=2")
GRADE = "eq=contrast=1.05:brightness=0.015:saturation=1.15"

# Facebook 9:16 safe area for TEXT (x0, y0, x1, y1); below RIGHT_Y the right edge is RIGHT_X (reel buttons)
SAFE = (70, 260, 1010, 1560)
RIGHT_Y, RIGHT_X = 1100, 990

# ---------------------------------------------------------------- footage
SRC = {"KA": pathlib.Path.home() / "Documents/Videos/KidsActivity", "FC": ROOT.parent / "temp" / "future_creators"}
# shot = (dir, file, src start s, inner w, inner h, crop centre x 0..1, crop centre y 0..1, crop zoom)
S = {
    "tablet":   ("KA", "IMG_3865.MOV", 1.0, 600, 800, 0.5, 0.62, 1.0),            # girl building a game on a tablet
    "room":     ("KA", "2026-12-01 12.20.21.mp4", 2.0, 720, 940, 0.5, 0.45, 1.0),  # whole class at laptops
    "makecode": ("KA", "2026-12-01 12.16.50.mp4", 15.5, 720, 940, 0.5, 0.5, 1.0),  # boy coding in MakeCode
    "scratch":  ("KA", "IMG_4032.MOV", 3.0, 360, 270, 0.5, 0.42, 1.0),            # Scratch blocks on a laptop
    "mb_heart": ("KA", "2026-12-01 12.18.03.mp4", 5.5, 880, 600, 0.5, 0.5, 1.0),   # kids' micro:bits show hearts
    "mb_hold":  ("KA", "2026-12-01 12.18.07.mp4", 2.5, 880, 600, 0.5, 0.5, 1.0),   # micro:bit in hand, MakeCode
    "wiring":   ("FC", "video.mp4", 27.0, 600, 820, 0.5, 0.5, 1.0),               # wiring breadboard + Arduino
    "robot":    ("KA", "video_.mp4", 21.0, 600, 820, 0.5, 0.55, 1.0),             # boy holds his robot car
    "present":  ("KA", "2026-12-01 12.18.34.mp4", 44.0, 880, 560, 0.5, 0.45, 1.0), # kids present MakeCode project
    "present2": ("KA", "2026-12-01 12.17.09.mp4", 79.0, 880, 560, 0.5, 0.45, 1.0), # boy presents micro:bit project
}
# scene -> [(shot, cue phrase in that scene's line where the shot starts or None = scene start)]
SHOTS = {
    "hook": [("tablet", None)],
    "class": [("room", None), ("makecode", ("02", "រៀនសរសេរកូដ"))],
    "blocks": [("scratch", None)],
    "microbit": [("mb_heart", None), ("mb_hold", ("04", "ប៊ូតុង"))],
    "electronics": [("wiring", None), ("robot", ("05", "ម៉ូទ័រ"))],
    "path": [],
    "benefits": [("present", None), ("present2", ("07", "ដោះស្រាយបញ្ហា"))],
    "end": [],
}
# every Khmer phrase a scene times something on (test: each is in its line's VO)
CUES = {
    "01": ["បង្កើតហ្គេម"],
    "02": ["សិក្សាថិច", "អាយុ", "រៀនសរសេរកូដ"],
    "03": ["អូសប្លុកកូដ", "រូបមានចលនា", "ហ្គេមផ្ទាល់ខ្លួន"],
    "04": ["អំពូល", "ប៊ូតុង", "ឧបករណ៍ចាប់សញ្ញា"],
    "05": ["សៀគ្វី", "ម៉ូទ័រ", "រ៉ូបូត", "អាឌុយណូ"],
    "06": ["ប្លុកកូដ", "មីក្រូផៃថុន", "ផៃថុន ស៊ី", "ស៊ី និង"],
    "07": ["គិតជាប្រព័ន្ធ", "ដោះស្រាយបញ្ហា", "ហ៊ានបង្កើត"],
    "08": ["អ្នកបង្កើតបច្ចេកវិទ្យា"],
    "09": ["ចុះឈ្មោះ"],
}
# on-screen text (brief on_screen labels, word for word)
ON = {
    "hook": ["ពីអ្នកលេងហ្គេម", "អ្នកបង្កើតហ្គេម"],          # brief: "ពីអ្នកលេងហ្គេម → អ្នកបង្កើតហ្គេម" (arrow drawn)
    "class": ["Seksaa Tech Academy", "ចាប់ពីអាយុ ៧ ឆ្នាំ"],
    "blocks": ["Drag & Drop Coding", "Animation", "Games"],
    "microbit": ["micro:bit"],
    "electronics": ["Basic Electronics", "Arduino", "Robots"],
    "path": ["Blocks", "MicroPython", "Python", "C/C++"],
    "benefits": ["គិតជាប្រព័ន្ធ", "ដោះស្រាយបញ្ហា", "ហ៊ានបង្កើត"],
    "end": ["ចុះឈ្មោះថ្ងៃនេះ", contact.PHONE, contact.EMAIL_TECH],
}


@functools.lru_cache(maxsize=None)
def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                   "-of", "csv=p=0", str(path)]).decode().strip().split(",")
    return int(out[0]), int(out[1])


def shot_path(name):
    s = S[name]; return SRC[s[0]] / s[1]


def shot_key(name):
    d, f, ss, w, h, fx, fy, z = S[name]
    return f"{name}_{ss:g}_{w}x{h}_{fx:g}_{fy:g}_{z:g}"


def extract(name, length):
    """Cropped (to the card aspect), graded, scaled (card size * 1.06 for the push-in) frames; cached."""
    d = WORK / "shots" / shot_key(name)
    n = int(math.ceil(length * FPS))
    if d.exists() and len(list(d.glob("*.jpg"))) >= n: return d
    d.mkdir(parents=True, exist_ok=True)
    _, f, ss, w, h, fx, fy, z = S[name]
    sw, sh = probe(shot_path(name))
    cw = min(sw, sh * w / h) / z; ch = cw * h / w
    x0 = (sw - cw) * fx; y0 = min(max(0, sh * fy - ch / 2), sh - ch)
    tw, th = int(w * 1.06) // 2 * 2, int(h * 1.06) // 2 * 2
    vf = (f"fps={FPS},crop={int(cw) // 2 * 2}:{int(ch) // 2 * 2}:{int(x0)}:{int(y0)},"
          f"scale={tw}:{th}:flags=lanczos,{GRADE}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.2f}", "-i", str(shot_path(name)), "-t", f"{length + 0.3:.2f}",
                    "-vf", vf, "-an", "-q:v", "2", str(d / "%05d.jpg")], check=True)
    return d


@functools.lru_cache(maxsize=64)
def _frames(name):
    return sorted((WORK / "shots" / shot_key(name)).glob("*.jpg"))


@functools.lru_cache(maxsize=96)
def shot_frame(name, idx):
    fs = _frames(name)
    if not fs: raise SystemExit(f"shot {name} not extracted (run prepare)")
    return Image.open(fs[max(0, min(len(fs) - 1, idx))]).convert("RGB")


def footage(name, ft, k=0.0):
    """Footage frame `ft` s into the shot, as the card's inner picture; k 0..1 = slow push-in."""
    fr = shot_frame(name, int(max(0.0, ft) * FPS)); w, h = S[name][3], S[name][4]
    z = 1.0 + 0.055 * ease_io(k)
    cw, ch = fr.width / z, fr.height / z
    x0, y0 = (fr.width - cw) / 2, (fr.height - ch) / 2
    return fr.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def card(name, ft, k=0.0, border=WHITE):
    return B.photo_card(footage(name, ft, k), S[name][3], border=border)


# ---------------------------------------------------------------- text (logged for the safe-area / label tests)
TEXT_LOG = []


def lab(img, spr, txt, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """put() a sprite that carries text and log its box (txt, x0, y0, x1, y1) when it is readable."""
    put(img, spr, cx, cy, scale, alpha, rot)
    if scale > 0.6 and alpha > 0.5:
        w, h = spr.width * scale, spr.height * scale
        TEXT_LOG.append((txt, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))


def pill_at(img, st, t0, txt, cx, cy, fill=PINK, fg=WHITE, size=46, icon=None, rot=0.0, out=1.0):
    k = pop(st, t0)
    if k <= 0: return
    lab(img, B.pill(txt, size, fill, fg, icon), txt, cx, cy, scale=k, alpha=out, rot=rot * k)


@functools.lru_cache(maxsize=None)
def mono(size):
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/SFNSMono.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return B.font(size, "Medium")


# ---------------------------------------------------------------- timing
def trim(w, sr, thr=-42):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr)[0]
    return w[max(on[0] - 2, 0) * hop: min(on[-1] + 8, len(e)) * hop] if len(on) else w


def tighten(w, sr, max_gap=0.32, keep=0.24, thr=30):
    """Shorten Dara's long inner pauses (> max_gap s) to `keep` s (copied from quantum/render_quantum.tighten)."""
    hop = int(0.01 * sr); n = len(w) // hop
    if n == 0: return w
    e = 20 * np.log10(np.sqrt((w[:n * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    sil = e < e.max() - thr
    out, i = [], 0
    while i < n:
        j = i
        while j < n and sil[j] == sil[i]: j += 1
        sg = w[i * hop:j * hop]
        if sil[i] and 0 < i and j < n and (j - i) / 100 > max_gap:
            k = int(keep * sr / 2); sg = np.concatenate([sg[:k], sg[-k:]])
        out.append(sg); i = j
    return np.concatenate(out + [w[n * hop:]])


def load_vo():
    out = []
    for l in LINES:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
            w = trim(w, sr)
            if os.environ.get("TIGHTEN", "1") != "0": w = tighten(w, sr)
            out.append((w, sr))
        else:
            out.append((None, 48000))
    return out


def est_vo(text):
    return max(1.8, len(text.replace(" ", "")) / EST_CPS)


def timeline(clips):
    """Per line: start (global), dur, vs (voice start in line), vo (voice length). Returns (lines, scenes, total)."""
    tl, t = [], 0.0
    for i, (w, sr) in enumerate(clips):
        vo = len(w) / sr if w is not None else est_vo(LINES[i]["vo"])
        first_of_scene = i == 0 or LINES[i - 1]["scene"] != LINES[i]["scene"]
        vs = LEAD if i == 0 else (SCENE_GAP if first_of_scene else GAP)
        last_of_scene = i == len(clips) - 1 or LINES[i + 1]["scene"] != LINES[i]["scene"]
        d = vs + vo + (END_HOLD if i == len(clips) - 1 else (TAIL if last_of_scene else 0.0))
        tl.append(dict(start=t, dur=d, vs=vs, vo=vo)); t += d
    scenes = []
    for i, l in enumerate(LINES):
        if not scenes or scenes[-1]["name"] != l["scene"]:
            scenes.append(dict(name=l["scene"], start=tl[i]["start"], lines={}))
        sc = scenes[-1]
        sc["lines"][l["id"]] = dict(vs=tl[i]["start"] - sc["start"] + tl[i]["vs"], vo=tl[i]["vo"], text=l["vo"])
        sc["dur"] = tl[i]["start"] + tl[i]["dur"] - sc["start"]
    return tl, scenes, t


def at(sc, lid, phrase):
    """Scene-local time when `phrase` is spoken in line `lid` (character position; spaces ignored)."""
    ln = sc["lines"][lid]; txt = ln["text"].replace(" ", ""); i = txt.find(phrase.replace(" ", ""))
    assert i >= 0, (lid, phrase)
    return ln["vs"] + i / max(1, len(txt)) * ln["vo"]


def shot_starts(sc):
    return [(nm, 0.0 if cue is None else at(sc, *cue) - 0.15) for nm, cue in SHOTS[sc["name"]]]


def cur_shot(sc, st):
    """(shot name, seconds into the shot, seconds since the cut) for scene-local time st."""
    ss = shot_starts(sc)
    nm, t0 = ss[0]
    for n_, t_ in ss:
        if st >= t_: nm, t0 = n_, t_
    return nm, st - t0 + XF / 2, st - t0


def bump(dt):
    """Card squash on a cut (dt s after it)."""
    return B.squash(dt, 0.0, 0.32, 0.08) if dt >= 0 else (1.0, 1.0)


# ---------------------------------------------------------------- drawn props
@functools.lru_cache(maxsize=32)
def code_block(txt, col, w=330, h=66):
    """Scratch-style command block: flat colour, ink outline, notch on top, tab below, white label."""
    S2 = 2; im = Image.new("RGBA", ((w + 8) * S2, (h + 22) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    nx = 34
    def shape(o, fill, outline):
        d.rounded_rectangle((o * S2, o * S2, (w + o) * S2, (h + o) * S2), 12 * S2, fill=fill, outline=outline, width=5 * S2)
        d.rounded_rectangle(((nx + o) * S2, (h + o - 6) * S2, (nx + 56 + o) * S2, (h + o + 12) * S2), 6 * S2, fill=fill,
                            outline=outline, width=5 * S2)
        d.rectangle(((nx + o + 5) * S2, (h + o - 8) * S2, (nx + 51 + o) * S2, (h + o + 2) * S2), fill=fill)
    shape(7, INK + (255,), INK + (255,))
    shape(0, col + (255,), INK + (255,))
    d.rounded_rectangle((nx * S2, -10 * S2, (nx + 56) * S2, 10 * S2), 6 * S2, fill=(0, 0, 0, 0))
    d.arc((nx * S2, -14 * S2, (nx + 56) * S2, 12 * S2), 0, 180, fill=INK + (255,), width=5 * S2)
    im = im.resize((im.width // S2, im.height // S2), Image.LANCZOS)
    t = B.text(txt, 30, WHITE, "Bold")
    im.alpha_composite(t, (22, (h - t.height) // 2))
    return im


@functools.lru_cache(maxsize=16)
def mascot(s, blink=False, col=SKY):
    """Flat cartoon robot kid (thick ink outline): round head with antenna, smile, body. s = height."""
    S2 = 3; Wm, Hm = int(s * 0.8), s
    im = Image.new("RGBA", (Wm * S2, Hm * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 5 * S2; ink = INK + (255,)
    u = lambda v: v * s * S2
    d.line((u(.4), u(.16), u(.4), u(.04)), fill=ink, width=o)
    d.ellipse((u(.35), u(.0), u(.45), u(.08)), fill=PINK + (255,), outline=ink, width=o // 2)
    d.rounded_rectangle((u(.18), u(.56), u(.62), u(.94)), u(.08), fill=col + (255,), outline=ink, width=o)          # body
    d.rounded_rectangle((u(.33), u(.66), u(.47), u(.8)), u(.03), fill=GOLD + (255,), outline=ink, width=o // 2)
    d.rounded_rectangle((u(.06), u(.14), u(.74), u(.6)), u(.16), fill=WHITE + (255,), outline=ink, width=o)        # head
    d.rounded_rectangle((u(.14), u(.22), u(.66), u(.52)), u(.1), fill=NAVY + (255,))
    for ex in (.29, .51):
        if blink: d.line((u(ex - .05), u(.36), u(ex + .05), u(.36)), fill=(120, 230, 255, 255), width=o)
        else: d.ellipse((u(ex - .05), u(.3), u(ex + .05), u(.42)), fill=(120, 230, 255, 255))
    d.arc((u(.32), u(.36), u(.48), u(.48)), 20, 160, fill=(120, 230, 255, 255), width=o // 2 + 1)
    return im.resize((Wm, Hm), Image.LANCZOS)


def star_shape(d, cx, cy, r, fill, ow=4):
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + math.pi * k / 5),
            cy + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + math.pi * k / 5)) for k in range(10)]
    d.polygon(pts, fill=fill + (255,), outline=INK + (255,), width=ow)


HEART = ["01010", "11111", "11111", "01110", "00100"]
SMILE = ["00000", "01010", "00000", "10001", "01110"]
ARROW_L = ["00100", "01000", "11111", "01000", "00100"]


def microbit(st, t_led, t_btn, t_tilt, w=470):
    """Flat micro:bit: black board, 5x5 red LEDs, buttons A/B, gold edge pads. Heart from t_led, button A press at
    t_btn (smile), tilt from t_tilt (arrow follows the tilt)."""
    h = int(w * 0.78); S2 = 2
    im = Image.new("RGBA", ((w + 12) * S2, (h + 12) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = INK + (255,)
    u = lambda v: int(v * S2)
    d.rounded_rectangle((u(12), u(12), u(w + 11), u(h + 11)), u(34), fill=ink)
    d.rounded_rectangle((0, 0, u(w), u(h)), u(34), fill=(38, 38, 48, 255), outline=ink, width=u(6))
    for k in range(5):                                                        # edge connector pads
        px = w * (0.14 + 0.18 * k); r = w * (0.06 if k in (0, 2, 4) else 0.03)
        d.rounded_rectangle((u(px - r), u(h * 0.8), u(px + r), u(h * 0.95)), u(8), fill=(222, 178, 70, 255), outline=ink, width=u(3))
        if k in (0, 2, 4): d.ellipse((u(px - r * 0.45), u(h * 0.83), u(px + r * 0.45), u(h * 0.92)), fill=(38, 38, 48, 255))
    pressed = 0 <= st - t_btn < 0.35
    for k, bx in enumerate((0.11, 0.89)):                                     # buttons A / B
        cx, cy = w * bx, h * 0.4; r = w * 0.055 * (0.82 if (pressed and k == 0) else 1.0)
        d.rounded_rectangle((u(cx - w * .075), u(cy - w * .075), u(cx + w * .075), u(cy + w * .075)), u(10), fill=(200, 200, 205, 255),
                            outline=ink, width=u(3))
        d.ellipse((u(cx - r), u(cy - r), u(cx + r), u(cy + r)), fill=(30, 30, 36, 255))
        t = B.text("AB"[k], 22, WHITE)
        im.alpha_composite(t.resize((t.width * S2, t.height * S2)), (u(cx - t.width / 2), u(cy - w * .075 - 34)))
    pat = None
    if st >= t_tilt: pat = ARROW_L
    elif st >= t_btn: pat = SMILE
    elif st >= t_led: pat = HEART
    on = [(r, q) for r in range(5) for q in range(5) if pat and pat[r][q] == "1"]
    g = w * 0.105; x0, y0 = w / 2 - 2 * g, h * 0.4 - 2 * g
    t_pat = t_tilt if pat is ARROW_L else (t_btn if pat is SMILE else t_led)
    for r in range(5):
        for q in range(5):
            x, y = x0 + q * g, y0 + r * g
            lit = (r, q) in on and seg(st, t_pat + on.index((r, q)) * 0.03, t_pat + on.index((r, q)) * 0.03 + 0.08) > 0.5
            if lit: d.ellipse((u(x - 17), u(y - 17), u(x + 17), u(y + 17)), fill=(255, 70, 50, 90))
            d.rounded_rectangle((u(x - 6), u(y - 11), u(x + 6), u(y + 11)), u(3), fill=(255, 64, 44, 255) if lit else (92, 40, 40, 255))
    return im.resize((w + 12, h + 12), Image.LANCZOS)


def gear(r, n=9, col=ORANGE):
    S2 = 2; R = r * S2; im = Image.new("RGBA", (2 * R + 8, 2 * R + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R + 4
    pts = []
    for k in range(n * 4):
        a = 2 * math.pi * k / (n * 4); rr = R if (k % 4) in (0, 1) else R * 0.78
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=col + (255,), outline=INK + (255,), width=5 * S2)
    d.ellipse((c - R * .3, c - R * .3, c + R * .3, c + R * .3), fill=CREAM + (255,), outline=INK + (255,), width=5 * S2)
    return im.resize((im.width // S2, im.height // S2), Image.LANCZOS)


def led_badge(lit):
    """Tiny circuit sticker: battery + wire loop + LED (glows when lit)."""
    w, h = 230, 170; im = B.box(w, h, 28, WHITE).copy(); d = ImageDraw.Draw(im); ink = INK + (255,)
    d.rounded_rectangle((26, 60, 70, 140), 8, fill=(80, 80, 90, 255), outline=ink, width=4)
    d.rectangle((38, 52, 58, 62), fill=ink)
    d.line((48, 58, 48, 30, 170, 30, 170, 62), fill=(220, 60, 60, 255), width=6, joint="curve")
    d.line((48, 140, 48, 152, 170, 152, 170, 120), fill=ink, width=6, joint="curve")
    col = (255, 70, 60) if lit else (150, 60, 60)
    if lit: d.ellipse((132, 46, 208, 122), fill=(255, 200, 120, 255))
    d.pieslice((148, 62, 192, 106), 180, 360, fill=col + (255,), outline=ink, width=4)
    d.rectangle((148, 84, 192, 112), fill=col + (255,), outline=ink, width=4)
    return im


@functools.lru_cache(maxsize=1)
def logo_badge(size=300):
    lg = Image.open(LOGO).convert("RGB").resize((size - 40, size - 40), Image.LANCZOS)
    out = B.box(size, size, size // 2, WHITE, ow=8, shadow=12).copy()
    ring = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((10, 10, size - 11, size - 11), outline=BGOLD + (255,), width=8)
    out.alpha_composite(ring)
    m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).ellipse((0, 0, lg.width - 1, lg.height - 1), fill=255)
    out.paste(lg, (20, 20), m)
    return out


def arrow_spr(w=86, h=56, col=GOLD):
    S2 = 2; im = Image.new("RGBA", ((w + 10) * S2, (h + 10) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, h * .3), (w * .55, h * .3), (w * .55, 0), (w, h / 2), (w * .55, h), (w * .55, h * .7), (0, h * .7)]
    d.polygon([((x + 8) * S2, (y + 8) * S2) for x, y in pts], fill=INK + (255,))
    d.polygon([(x * S2 + 6, y * S2 + 6) for x, y in pts], fill=col + (255,), outline=INK + (255,), width=5 * S2)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


def float_y(st, i, amp=8): return amp * math.sin(st * 2.2 + i * 1.7)


# ---------------------------------------------------------------- scenes: draw(img, st, sc); st = scene-local time
def s_hook(img, st, sc):
    """Kid builds a game on a tablet; on the 2nd question the frame freezes and code blocks burst out of it."""
    t1 = sc["lines"]["01"]["vs"]; tb = at(sc, "01", "បង្កើតហ្គេម")
    fz = t1 - 0.1                                                           # freeze
    ft = min(st, fz) + XF / 2
    ko = ease_out(seg(st, fz, fz + 0.55))
    cx, cy = 540, 990
    c = card("tablet", ft, seg(st, 0, fz))                                  # on screen from frame 0 (no pop)
    sx, sy = B.squash(st, fz, 0.35, 0.07)
    put(img, c, cx, cy + float_y(st, 0, 5) * (1 - ko), scale=1 - 0.14 * ko, rot=-3 + 5 * ko, sx=sx, sy=sy)
    if st >= fz:                                                            # freeze badge (pause bars)
        kp = pop(st, fz, 0.4)
        bd = B.box(96, 96, 48, PINK).copy(); dd = ImageDraw.Draw(bd)
        dd.rounded_rectangle((30, 26, 42, 70), 4, fill=WHITE + (255,)); dd.rounded_rectangle((54, 26, 66, 70), 4, fill=WHITE + (255,))
        put(img, bd, cx + 250, cy - 380, scale=kp * (1 - seg(st, fz + 1.2, fz + 1.5)))
    blocks = [("when clicked", GOLD, (-250, -390), -8), ("move 10 steps", SKY, (230, -250), 6),
              ("repeat 10", ORANGE, (-260, 330), 5), ("jump", LILAC, (250, 400), -6)]
    for i, (txt, col, (dx, dy), r) in enumerate(blocks):
        k = ease_out(seg(st, fz + 0.15 + i * 0.12, fz + 0.65 + i * 0.12))
        if k <= 0: continue
        put(img, code_block(txt, col), cx + dx * k, cy + dy * k + float_y(st, i + 1) * k, scale=0.4 + 0.6 * B.back(k), rot=r * k)
    # title: ពីអ្នកលេងហ្គេម -> អ្នកបង្កើតហ្គេម (drawn arrow)
    size = 40
    p1 = B.pill(ON["hook"][0], size, WHITE, INK); p2 = B.pill(ON["hook"][1], size, PINK, WHITE); ar = arrow_spr()
    gap = 14; tot = p1.width + p2.width + ar.width + 2 * gap
    x1f = 540 - tot / 2 + p1.width / 2
    k2 = ease_io(seg(st, tb - 0.35, tb + 0.05))
    x1 = 540 + (x1f - 540) * k2; y = 330
    k1 = pop(st, 0.15)
    if k1 > 0: lab(img, p1, ON["hook"][0], x1, y, scale=k1, rot=-2 * (1 - k1))
    ka = pop(st, tb - 0.1)
    if ka > 0: put(img, ar, x1f + p1.width / 2 + gap + ar.width / 2, y, scale=ka)
    kp = pop(st, tb, 0.5, 2.6)
    if kp > 0:
        lab(img, p2, ON["hook"][1], x1f + p1.width / 2 + 2 * gap + ar.width + p2.width / 2, y, scale=kp, rot=3 * (1 - kp))
        B.confetti(img, st, tb + 0.1, 540 + tot / 2 - p2.width / 2, y, n=16, spread=0.55, seed=4)


def s_class(img, st, sc):
    tl_ = at(sc, "02", "សិក្សាថិច"); ta = at(sc, "02", "អាយុ")
    nm, ft, dt = cur_shot(sc, st)
    k_in = pop(st, -0.05, 0.5, 1.6)
    sx, sy = bump(dt) if nm != "room" else (1.0, 1.0)
    put(img, card(nm, ft, seg(st, 0, sc["dur"])), 540, 1010, scale=k_in, rot=2 * k_in, sx=sx, sy=sy)
    # logo + academy pill
    pl = B.pill(ON["class"][0], 44, NAVY, WHITE); lg = 150; gap = 18
    tot = lg + gap + pl.width; x0 = 540 - tot / 2
    kl = pop(st, tl_ - 0.15, 0.5, 2.4)
    if kl > 0:
        put(img, logo_badge(), x0 + lg / 2, 340, scale=kl * lg / logo_badge().width, rot=-8 * (1 - kl))
        lab(img, pl, ON["class"][0], x0 + lg + gap + pl.width / 2, 340, scale=pop(st, tl_), rot=0)
    kb = pop(st, ta - 0.1, 0.55, 2.6)
    if kb > 0:
        put(img, B.starburst(105, 14, GOLD), 850, 560, scale=kb, rot=st * 20)
        lab(img, B.text("៧+", 76, INK), "៧+", 850, 552, scale=kb, rot=-8)
        B.confetti(img, st, ta, 850, 560, n=18, spread=0.6, seed=7)
    pill_at(img, st, ta + 0.2, ON["class"][1], 540, 1478, GOLD, INK, 46, rot=-2)


def s_blocks(img, st, sc):
    ta, tg = at(sc, "03", "រូបមានចលនា"), at(sc, "03", "ហ្គេមផ្ទាល់ខ្លួន")
    pill_at(img, st, 0.05, ON["blocks"][0], 540, 330, SKY, WHITE, 46, rot=-2)
    kp = pop(st, -0.05, 0.5, 1.5)
    if kp <= 0: return
    PW_, PH_ = 940, 640
    panel = B.box(PW_, PH_, 36, WHITE).copy(); d = ImageDraw.Draw(panel)
    sx0, sy0, sx1, sy1, gy = 470, 30, 910, PH_ - 30, PH_ - 120                  # stage + ground line
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 24, fill=(222, 238, 255, 255), outline=INK + (255,), width=5)
    d.rectangle((sx0 + 5, gy, sx1 - 5, sy1 - 5), fill=(150, 210, 120, 255)); d.line((sx0 + 5, gy, sx1 - 5, gy), fill=INK + (255,), width=5)
    d.rounded_rectangle((30, 30, 440, PH_ - 30), 24, fill=(246, 246, 250, 255), outline=(215, 215, 225, 255), width=3)
    lay = Image.new("RGBA", panel.size, (0, 0, 0, 0))
    blocks = [("when clicked", GOLD), ("forever", ORANGE), ("move 10 steps", SKY), ("if touching star", PINK), ("jump", LILAC)]
    nb = len(blocks); snap_t = [0.3 + i * (max(0.8, ta - 0.4) / nb) for i in range(nb)]
    for i, (txt, col) in enumerate(blocks):                                 # dragged in from below, snap into a stack
        t0 = snap_t[i]; k = ease_io(seg(st, t0 - 0.4, t0))
        if k <= 0: continue
        x, y = 50 + (1 - k) * 140, 60 + i * 104 + (1 - k) * 520
        sq = B.squash(st, t0, 0.25, 0.1)
        put(lay, code_block(txt, col, 370, 88), x + 190, y + 50, sx=sq[0], sy=sq[1])
        if k < 1:                                                           # hand cursor dragging
            put(lay, cursor_spr(), x + 300, y + 70)
    s_ = 170
    if st < ta: mx, my, flip = 600, gy - s_ / 2 + 6, False
    else:
        u = (st - ta) * 0.8; ph = (u % 2) / 2; tri = ph * 2 if ph < 0.5 else 2 - ph * 2
        mx = sx0 + 90 + (sx1 - sx0 - 180) * ease_io(tri); my = gy - s_ / 2 + 6 - abs(math.sin(u * math.pi * 3)) * 16
        flip = ph >= 0.5
    if st >= tg:                                                            # mini game: jump and collect stars
        dd = ImageDraw.Draw(lay)
        for k in range(3):
            got = st > tg + 0.55 + k * 0.6
            if not got: star_shape(dd, 560 + k * 130, 200 + 30 * math.sin(st * 3 + k), 32, GOLD)
            star_shape(dd, 520 + k * 54, 74, 22, GOLD if got else (225, 225, 230))
        if st < tg + 2.0: my -= 150 * abs(math.sin((st - tg) * math.pi / 0.6))
    m = mascot(s_, blink=(int(st * 10) % 31 == 0))
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    put(lay, m, mx, my)
    panel.alpha_composite(lay)
    put(img, panel, 540, 790, scale=kp)
    kc = pop(st, 0.5, 0.5)                                                  # real class footage: Scratch on a laptop
    if kc > 0: put(img, card("scratch", st - 0.5 + XF / 2, seg(st, 0.5, sc["dur"])), 300, 1345, scale=kc, rot=-4 * kc)
    pill_at(img, st, ta - 0.05, ON["blocks"][1], 760, 1265, MINT, WHITE, 46, "spark", rot=3)
    pill_at(img, st, tg - 0.05, ON["blocks"][2], 770, 1415, PINK, WHITE, 46, "heart", rot=-3)
    if st > tg: B.confetti(img, st, tg + 0.1, 770, 1415, n=14, spread=0.45, seed=12)


@functools.lru_cache(maxsize=1)
def cursor_spr():
    """Flat pointing-hand cursor (white glove, ink outline)."""
    S2 = 3; w, h = 56, 70; im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = INK + (255,)
    pts = [(18, 4), (26, 4), (26, 30), (44, 32), (50, 40), (48, 62), (16, 66), (6, 44), (10, 38), (18, 44)]
    d.polygon([(x * S2, y * S2) for x, y in pts], fill=WHITE + (255,), outline=ink, width=4 * S2)
    return im.resize((w, h), Image.LANCZOS)


def s_microbit(img, st, sc):
    tl_, tb, tt = (at(sc, "04", p) for p in ("អំពូល", "ប៊ូតុង", "ឧបករណ៍ចាប់សញ្ញា"))
    pill_at(img, st, 0.05, ON["microbit"][0], 540, 330, MINT, WHITE, 52, rot=-2)
    nm, ft, dt = cur_shot(sc, st)
    kc = pop(st, -0.05, 0.5, 1.5); sx, sy = bump(dt) if nm == "mb_hold" else (1.0, 1.0)
    put(img, card(nm, ft, seg(st, 0, sc["dur"])), 540, 735, scale=kc, rot=-2 * kc, sx=sx, sy=sy)
    km = pop(st, 0.25, 0.55)
    if km > 0:
        tilt = 0.0
        if st > tt: tilt = 14 * math.sin((st - tt) * 3.2) * math.exp(-max(0, st - tt - 1.5) * 1.5)
        put(img, microbit(st, tl_ - 0.1, tb - 0.05, tt), 540, 1300 + float_y(st, 2, 6), scale=km, rot=tilt)
        if 0 <= st - tb < 0.6:                                            # press ring on button A
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); r = 40 + 60 * seg(st, tb, tb + 0.6)
            bx, by = 540 - 470 * 0.39, 1300 - 367 * 0.5 + 367 * 0.4 + 6
            ImageDraw.Draw(lay).ellipse((bx - r, by - r, bx + r, by + r), outline=PINK + (int(255 * (1 - seg(st, tb, tb + 0.6))),), width=8)
            img.alpha_composite(lay)


def s_electronics(img, st, sc):
    tc, tm, tr, tarduino = (at(sc, "05", p) for p in ("សៀគ្វី", "ម៉ូទ័រ", "រ៉ូបូត", "អាឌុយណូ"))
    pill_at(img, st, 0.05, ON["electronics"][0], 540, 335, ORANGE, WHITE, 46, rot=-2)
    pa = B.pill(ON["electronics"][1], 42, SKY, WHITE); pr = B.pill(ON["electronics"][2], 42, PINK, WHITE)
    tot = pa.width + pr.width + 30; xa = 540 - tot / 2 + pa.width / 2; xr = 540 + tot / 2 - pr.width / 2
    pill_at(img, st, tarduino - 0.05, ON["electronics"][1], xa, 448, SKY, WHITE, 42, rot=2)
    pill_at(img, st, tr - 0.05, ON["electronics"][2], xr, 448, PINK, WHITE, 42, rot=-3)
    nm, ft, dt = cur_shot(sc, st)
    kc = pop(st, -0.05, 0.5, 1.5); sx, sy = bump(dt) if nm == "robot" else (1.0, 1.0)
    put(img, card(nm, ft, seg(st, 0, sc["dur"])), 540, 1010, scale=kc, rot=2 * kc, sx=sx, sy=sy)
    kl = pop(st, tc - 0.1, 0.5)
    if kl > 0: put(img, led_badge(st > tc + 0.2), 190, 1380 + float_y(st, 1), scale=kl, rot=-6)
    kg = pop(st, tm - 0.1, 0.5)
    if kg > 0:
        put(img, gear(70), 905, 1330, scale=kg, rot=-(st - tm) * 140)
        put(img, gear(44, 7, GOLD), 845, 1420, scale=kg, rot=(st - tm) * 220)


CODE = [None, ["from microbit import *", "display.show(Image.HEART)"],
        ["for i in range(3):", "    print('Hello!')"],
        ["void loop() {", "  digitalWrite(13, HIGH);", "}"]]
STEP_COL = [ORANGE, MINT, SKY, LILAC]


STEP_X, STEP_W, STEP_BASE, STEP_TOP0, STEP_RISE = 186, 226, 1500, 1400, 180


def step_top(k): return STEP_TOP0 - k * STEP_RISE


def s_path(img, st, sc):
    ts = [at(sc, "06", p) - 0.1 for p in CUES["06"]]
    ts[0] = min(ts[0], 0.25)
    cur = max([i for i, t in enumerate(ts) if st >= t] or [0])
    kw = pop(st, 0.0, 0.5, 1.6)                                             # code window (what each step looks like)
    if kw > 0:
        win = B.box(920, 330, 30, (30, 32, 46)).copy(); d = ImageDraw.Draw(win)
        for k, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): d.ellipse((28 + k * 34, 22, 50 + k * 34, 44), fill=col + (255,))
        if CODE[cur] is None:
            for i, (txt, col) in enumerate((("when clicked", GOLD), ("show heart", PINK), ("forever", ORANGE))):
                win.alpha_composite(code_block(txt, col, 330, 64), (60 + i * 24, 66 + i * 76))
        else:
            n = int(max(0, st - ts[cur] - 0.1) * 60); y = 76; f = mono(38)
            for line in CODE[cur]:
                shown = line[:max(0, n)]; n -= len(line)
                d.text((44, y), shown, font=f, fill=(235, 240, 255, 255))
                if shown != line:                                           # blinking caret after the typed text
                    if int(st * 3) % 2 == 0:
                        x = 44 + f.getlength(shown); d.rectangle((x + 2, y, x + 22, y + 44), fill=(235, 240, 255, 255))
                    break
                y += 62
        put(img, win, 540, 455, scale=kw)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for k in range(4):                                                      # stairs: ghost outline until the step rises
        x = STEP_X + k * 235; top = step_top(k); hgt = STEP_BASE - top
        kk = ease_out(seg(st, ts[k] - 0.3, ts[k] + 0.15)) if k > 0 else ease_out(seg(st, -0.1, 0.3))
        if kk < 1:
            for yy in range(int(top), STEP_BASE, 26):
                for xx in (x - STEP_W / 2, x + STEP_W / 2): dl.line((xx, yy, xx, min(STEP_BASE, yy + 13)), fill=INK + (90,), width=4)
            for xx in range(int(x - STEP_W / 2), int(x + STEP_W / 2), 26): dl.line((xx, top, min(x + STEP_W / 2, xx + 13), top), fill=INK + (90,), width=4)
        if kk <= 0: continue
        img.alpha_composite(lay); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        put(img, B.box(STEP_W, int(hgt), 22, STEP_COL[k]).copy(), x, STEP_BASE - hgt * kk / 2 + 5, sy=kk)
        if kk > 0.9: lab(img, B.text(ON["path"][k], 32, WHITE), ON["path"][k], x, top + 46, scale=pop(st, max(0, ts[k] - 0.1)))
    img.alpha_composite(lay)
    def spot(k): return STEP_X + k * 235, step_top(k) - 76
    p0 = spot(max(0, cur - 1)); p1 = spot(cur); kj = ease_io(seg(st, ts[cur], ts[cur] + 0.45)) if cur > 0 else 1.0
    mx = p0[0] + (p1[0] - p0[0]) * kj; my = p0[1] + (p1[1] - p0[1]) * kj - math.sin(kj * math.pi) * 130
    sq = B.squash(st, ts[cur] + 0.45, 0.3, 0.15) if cur > 0 else (1.0, 1.0)
    put(img, mascot(150), mx, my, sx=sq[0], sy=sq[1], scale=pop(st, 0.1, 0.45))
    if cur == 3:
        B.confetti(img, st, ts[3] + 0.5, *spot(3), n=22, spread=0.7, seed=33)
        put(img, B.starburst(46, 10, GOLD), spot(3)[0] - 90, spot(3)[1] - 60, scale=pop(st, ts[3] + 0.5), rot=st * 30)


BENEFITS = [("គិតជាប្រព័ន្ធ", SKY, "link"), ("ដោះស្រាយបញ្ហា", MINT, "check"), ("ហ៊ានបង្កើត", PINK, "spark")]


def s_benefits(img, st, sc):
    nm, ft, dt = cur_shot(sc, st)
    kc = pop(st, -0.05, 0.5, 1.5); sx, sy = bump(dt) if nm == "present2" else (1.0, 1.0)
    put(img, card(nm, ft, seg(st, 0, sc["dur"])), 540, 640, scale=kc, rot=-2 * kc, sx=sx, sy=sy)
    for i, (txt, col, ic) in enumerate(BENEFITS):
        t0 = at(sc, "07", txt) - 0.1
        pill_at(img, st, t0, txt, 540 + (-60, 50, -30)[i], 1100 + i * 150 + float_y(st, i, 4), col, WHITE, 50, ic,
                rot=(-3, 2, -2)[i])
    t3 = at(sc, "07", "ហ៊ានបង្កើត")
    B.confetti(img, st, t3 + 0.1, 510, 1400, n=22, spread=0.7, seed=17)
    kh = pop(st, 0.4)
    if kh > 0: put(img, B.starburst(40, 10, PINK), 920, 360 + float_y(st, 3), scale=kh, rot=st * 25)


def crop43(im):
    w, h = im.size
    if w / h > 4 / 3: cw = int(h * 4 / 3); return im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h))
    ch = int(w * 3 / 4); y0 = int((h - ch) * 0.4); return im.crop((0, y0, w, y0 + ch))


def s_end(img, st, sc):
    t9 = sc["lines"]["09"]["vs"]; tc = at(sc, "08", "អ្នកបង្កើតបច្ចេកវិទ្យា")
    k = pop(st, -0.05, 0.6, 2.2)
    put(img, logo_badge(), 540, 520 + float_y(st, 0, 6), scale=k * 0.95)
    lab(img, B.text("SEKSAA TECH ACADEMY", 54, NAVY), "SEKSAA TECH ACADEMY", 540, 745, scale=pop(st, 0.25))
    rs = B.pill("Right Start, Right Future", 38, NAVY, BGOLD)
    lab(img, rs, "Right Start, Right Future", 540, 845, scale=pop(st, 0.45), rot=-1.5)
    for i, (nm, fr, x, r) in enumerate((("robot", 2.0, 260, -6), ("mb_heart", 1.0, 540, 3), ("room", 1.5, 820, 7))):
        kp = pop(st, min(0.7, tc - 0.2) + i * 0.15, 0.5)
        if kp <= 0: continue
        im = crop43(footage(nm, fr)).resize((220, 165), Image.LANCZOS)
        put(img, B.photo_card(im, 220), x, 1060 + float_y(st, i, 5), scale=kp, rot=r)
    kr = pop(st, t9 - 0.05, 0.55, 2.6)
    if kr > 0:
        lab(img, B.pill(ON["end"][0], 58, PINK, WHITE, "check"), ON["end"][0], 540, 1262, scale=kr, rot=-2 * (1 - kr))
        B.confetti(img, st, t9 + 0.05, 540, 1262, n=26, spread=0.9, seed=21)
    kb = pop(st, t9 + 0.5, 0.5, 1.6)
    if kb > 0:
        bx = B.box(880, 190, 30, WHITE).copy()
        put(img, bx, 540, 1445, scale=kb)
        lab(img, B.text(f"{contact.PHONE_LABEL_KH}  {contact.PHONE}", 42, INK), f"{contact.PHONE_LABEL_KH}  {contact.PHONE}",
            540, 1400, scale=kb)
        lab(img, B.text(contact.EMAIL_TECH, 40, NAVY, "SemiBold"), contact.EMAIL_TECH, 540, 1480, scale=kb)


SCENES = {"hook": s_hook, "class": s_class, "blocks": s_blocks, "microbit": s_microbit, "electronics": s_electronics,
          "path": s_path, "benefits": s_benefits, "end": s_end}
WIPE = [PINK, SKY, MINT, GOLD, ORANGE, LILAC, PINK]                         # into scene i+1


# ---------------------------------------------------------------- frames
def scene_frame(j, gt, scenes):
    sc = scenes[j]
    img = B.background((W, H), gt)
    SCENES[sc["name"]](img, gt - sc["start"], sc)
    return img.convert("RGB")


def frame_at(gt, scenes):
    j = max(k for k, s in enumerate(scenes) if s["start"] <= gt + 1e-9)
    img = scene_frame(j, gt, scenes)
    for b in range(1, len(scenes)):                                         # circle wipe at each scene change
        bt = scenes[b]["start"]
        if bt - XF / 2 <= gt < bt + XF / 2:
            k = (gt - (bt - XF / 2)) / XF
            A_ = scene_frame(b - 1, gt, scenes) if j == b else img
            B_ = img if j == b else scene_frame(b, gt, scenes)
            img = B.circle_wipe(A_, B_, k, WIPE[(b - 1) % len(WIPE)])
    return img                                                              # no fade from/to black (frame 0 = shot)


def cues(scenes):
    out = []
    for j, sc in enumerate(scenes):
        s0 = sc["start"]; nm = sc["name"]; A = lambda lid, p: s0 + at(sc, lid, p)
        if j > 0: out.append((s0 - XF / 2, "whoosh", -14))
        if nm == "hook":
            fz = s0 + sc["lines"]["01"]["vs"] - 0.1
            out += [(s0 + 0.15, "pop", -12), (fz, "stamp", -14)] + [(fz + 0.15 + i * 0.12, "pop", -14) for i in range(4)]
            out += [(A("01", "បង្កើតហ្គេម"), "sparkle", -12)]
        elif nm == "class":
            out += [(A("02", "សិក្សាថិច") - 0.15, "pop", -11), (A("02", "អាយុ") - 0.1, "stamp", -12), (A("02", "អាយុ") + 0.2, "pop", -13)]
        elif nm == "blocks":
            ta = at(sc, "03", "រូបមានចលនា")
            out += [(s0 + 0.05, "pop", -12)] + [(s0 + 0.35 + i * (max(0.6, ta - 0.6) / 4), "click", -10) for i in range(4)]
            out += [(A("03", "រូបមានចលនា"), "pop", -12), (A("03", "ហ្គេមផ្ទាល់ខ្លួន"), "sparkle", -12)]
        elif nm == "microbit":
            out += [(s0 + 0.05, "pop", -12)] + [(A("04", "អំពូល") - 0.1 + i * 0.03, "tick", -22) for i in range(0, 16, 2)]
            out += [(A("04", "ប៊ូតុង") - 0.05, "click", -9), (A("04", "ឧបករណ៍ចាប់សញ្ញា"), "swipe", -12)]
        elif nm == "electronics":
            out += [(s0 + 0.05, "pop", -12), (A("05", "សៀគ្វី") + 0.2, "ding", -16), (A("05", "ម៉ូទ័រ") - 0.1, "pop", -12),
                    (A("05", "រ៉ូបូត") - 0.05, "pop", -12), (A("05", "អាឌុយណូ") - 0.05, "pop", -12)]
        elif nm == "path":
            for p in CUES["06"]: out.append((A("06", p) - 0.1, "pop", -12))
            for p in CUES["06"][1:]: out.append((A("06", p) + 0.05, "typing", -18))
            out.append((A("06", "ស៊ី និង") + 0.5, "sparkle", -12))
        elif nm == "benefits":
            for p, *_ in BENEFITS: out.append((A("07", p) - 0.1, "pop", -11))
            out.append((A("07", "ហ៊ានបង្កើត") + 0.1, "sparkle", -13))
        elif nm == "end":
            t9 = s0 + sc["lines"]["09"]["vs"]
            out += [(s0, "pop", -11), (A("08", "អ្នកបង្កើតបច្ចេកវិទ្យា"), "pop", -14), (t9, "stamp", -10), (t9 + 0.05, "sparkle", -12),
                    (t9 + 0.5, "ding", -15)]
    return out


def prepare(scenes):
    jobs = []
    for sc in scenes:
        ss = shot_starts(sc)
        for i, (nm, t0) in enumerate(ss):
            t1 = ss[i + 1][1] if i + 1 < len(ss) else sc["dur"]
            jobs.append((nm, max(t1 - t0, 0.5) + XF + 0.5))
    need = {}
    for nm, ln in jobs: need[nm] = max(need.get(nm, 0), ln)
    for nm in ("robot", "mb_heart", "room"): need[nm] = max(need.get(nm, 0), 3.0)    # end-card polaroids
    with ProcessPoolExecutor(6) as ex: list(ex.map(_extract_job, need.items()))
    _frames.cache_clear(); shot_frame.cache_clear()


def _extract_job(a):
    return extract(*a)


def mix(tl, scenes, total, tmp):
    """Dara VO (level-matched, voice EQ/comp, -16 LUFS) + light SFX bus. NO music (the user adds it)."""
    SR = 48000; vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(load_vo(), tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9); w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32"); n = len(vom)
    bus = sfx.render_bus(cues(scenes), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-12 / 20)
    m = min(n, len(bus)); sf.write(tmp / "mix.wav", vom[:m] + bus[:m], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)


def _render_chunk(args):
    f0, f1, scenes, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path],
                           stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_at(f / FPS, scenes)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


def main():
    clips = load_vo(); tl, scenes, total = timeline(clips)
    print(f"total {total:.2f}s ({TAG}){'' if all(w is not None for w, _ in clips) else ' (estimated, VO missing)'}")
    prepare(scenes)
    if os.environ.get("STILLS"):
        out = WORK / f"stills_{TAG}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: frame_at(c["start"] + c["dur"] * p, scenes).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=88)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {VO_DIR}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = WORK / TAG; tmp.mkdir(parents=True, exist_ok=True)
    mix(tl, scenes, total, tmp)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), scenes, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(_render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(OUT)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", OUT)


if __name__ == "__main__":
    main()
