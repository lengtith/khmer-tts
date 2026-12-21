"""Seksaa Tech "Building Cambodia's Future Creators Starts in Childhood" - indirect ad, 9:16 only.
Motion style 3 `cinematic` over the user's REAL class footage (temp/future_creators), voice jukeleang_ref (studio
template: lines mastered by the recorder, render = studio_mix, no loudnorm), Khmer subtitles with the brief's keywords
in gold, NO music (template default: user adds their own), NO fade from black at the start (user 2026-12-16).

cd ad_motion && ../.venv/bin/python future_creators/render_future.py
  STILLS=1 [PCTS=0.3,0.8] [ONLY=00,03] -> future_creators/out/stills_9x16/
VO: ../.venv/bin/python future_creators/future_creators_vo.py
Reuses seksaa_kids7/render_kids7.py (footage grade/cache, shot plan, dissolves, render loop) by module overrides; spawned
workers re-import this file as __mp_main__, so they get the overrides too.
"""
import functools, json, os, pathlib, sys

os.environ.pop("HORIZONTAL", None)                      # 9:16 only
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "seksaa_kids7"), str(D.parent)]
import render_kids7 as K  # noqa: E402
from render_kids7 import C, put, blur_in, seg, ease_io, ease_out, title, WARM_WHITE, GOLD, NAVY, W, H, glow  # noqa: E402
import contact  # noqa: E402

assert (W, H) == (1080, 1920)
K.SRC = D.parent.parent / "temp" / "future_creators"
K.LINES = json.loads((D / "script.json").read_text())
K.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", K.ROOT / "voices" / "jukeleang_ref" / "future_creators" / "vo"))
K.WORK = D / "out"
K.OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/future_creators"
K.OUT_NAME = "Seksaa_FutureCreators"
K.END_HOLD = 6.5                                         # end card after the last line (brief scene 6, no VO)
LINES = K.LINES
ORANGE = (240, 140, 40)
SOFT = (225, 228, 235)

A = "2026-12-16 21.32.04.mp4"        # children sketching robot designs
B = "2026-12-16 21.32.17.mp4"        # overhead: robot design sketch, hands explaining
M = "2026-12-16 21.34.09.mp4"        # kids coding micro:bit in MakeCode
V = "video.mp4"                      # boy wiring an Arduino + LEDs, then writing code
K.SHOTS = {
    "hook":    [(V, 100.0), (V, 25.0), (M, 2.0), (A, 1.0)],
    "simple":  [(A, 4.0), (B, 2.0), (A, 20.0), (B, 28.0)],
    "culture": [(B, 7.0), (M, 5.0), (V, 33.0), (M, 17.0), (V, 140.0)],
    "journey": [(A, 9.0), (B, 11.0), (M, 24.0), (V, 78.0)],
    "vision":  [(M, 11.0), (V, 42.0), (V, 113.0), (V, 58.0)],
}
K.TEXT = {sc: ("", "", []) for sc in K.SHOTS}
KEYWORDS = ["អ្នកបង្កើត", "វ័យកុមារ", "ផ្នត់គំនិត", "ស្រមើស្រមៃ", "សាកល្បង", "កែលម្អ", "អនាគតកម្ពុជា"]

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["តាមពិត"],
    "01": ["ត្រឹមតែ"],
    "02": ["ហេតុអ្វីបានជា", "តើមានវិធីផ្សេង", "ចុះបើកូន", "ហ៊ានសួរ", "ហ៊ានសាកល្បង", "ហ៊ានធ្វើខុស", "ចេះកែប្រែ"],
    "03": ["ដូច្នេះ"],
    "04": ["ការកសាងអ្នកបង្កើត"],
}
JOURNEY = [("ភាពចង់ដឹង", "Curiosity"), ("ភាពច្នៃប្រឌិត", "Creativity"), ("ការដោះស្រាយបញ្ហា", "Problem Solving"),
           ("នវានុវត្តន៍", "Innovation")]
QUESTIONS = [("ហេតុអ្វីបានជា", "ហេតុអ្វី?", "Why?"), ("តើមានវិធីផ្សេង", "តើមានវិធីផ្សេងទៀតដែរឬទេ?", "What else is possible?"),
             ("ចុះបើកូន", "ចុះបើសាកល្បងបែបនេះវិញ?", "What if?")]
STEPS = [("សួរ", "Ask", "ហ៊ានសួរ"), ("គិត", "Think", None), ("សាកល្បង", "Experiment", "ហ៊ានសាកល្បង"),
         ("កែលម្អ", "Improve", "ចេះកែប្រែ")]
Y_T = 330


def pt(i, c, phrase):
    assert phrase in CUES[LINES[i]["id"]], (LINES[i]["id"], phrase)
    return K.ph_t(i, c, phrase)


# text -----------------------------------------------------------------------------------------------------------------
def _trim(spr):
    b = spr.getchannel("A").getbbox()
    return spr.crop(b) if b else spr


@functools.lru_cache(maxsize=256)
def T(txt, size, fill=WARM_WHITE, weight="SemiBold", glow_=0.9, gcol=(0, 0, 0)):
    return _trim(title(txt, size, fill, weight, 0.0, glow_, gcol))         # tracking 0: Khmer shaping


@functools.lru_cache(maxsize=256)
def runs(txt, size, base=WARM_WHITE, hi=GOLD, weight="SemiBold", glow_=1.0):
    """One line with the brief's keywords in gold (word runs side by side)."""
    parts, i = [], 0
    while i < len(txt):
        k = min(((txt.find(w, i), w) for w in KEYWORDS if txt.find(w, i) >= 0), default=None)
        if k is None: parts.append((txt[i:], base)); break
        if k[0] > i: parts.append((txt[i:k[0]], base))
        parts.append((k[1], hi)); i = k[0] + len(k[1])
    sprs = [title(p, size, col, weight, 0.0, glow_, (0, 0, 0)) for p, col in parts if p]
    pad = int(size * 0.6)
    out = Image.new("RGBA", (sum(s.width - 2 * pad for s in sprs) + 2 * pad, sprs[0].height), (0, 0, 0, 0)); x = 0
    for s in sprs: out.alpha_composite(s, (x, 0)); x += s.width - 2 * pad
    return _trim(out)


def heading(img, lt, t0, lines, en=None, size=64, out=1.0, y=Y_T):
    k = ease_io(seg(lt, t0, t0 + 0.9))
    if k <= 0: return img
    hgt = len(lines) * size * 1.45 + (60 if en else 0)
    img = K.scrim(img, y - 130, y + hgt + 60, 0.6 * k * out)
    for n, l in enumerate(lines):
        blur_in(img, runs(l, size), W / 2, y + n * size * 1.45, ease_io(seg(lt, t0 + 0.12 * n, t0 + 0.9 + 0.12 * n)), alpha=out)
    if en: blur_in(img, T(en, 32, SOFT, "Regular", 1.0), W / 2, y + len(lines) * size * 1.45 + 4, ease_io(seg(lt, t0 + 0.3, t0 + 1.2)), alpha=out)
    return img


@functools.lru_cache(maxsize=16)
def bubble(kh, en):
    a = T(kh, 46, WARM_WHITE, "SemiBold", 0.0); b = T(en, 28, GOLD, "Medium", 0.0)
    w = max(a.width, b.width) + 90; h = a.height + b.height + 62
    im = Image.new("RGBA", (w, h + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(10, 24, 46, 200), outline=GOLD + (210,), width=3)
    d.polygon([(46, h - 2), (86, h - 2), (52, h + 24)], fill=(10, 24, 46, 200))
    im.alpha_composite(a, ((w - a.width) // 2, 22)); im.alpha_composite(b, ((w - b.width) // 2, 30 + a.height))
    return im


# scenes ---------------------------------------------------------------------------------------------------------------
def titles(img, lt, c, sc, i):
    out = 1 - seg(lt, c["dur"] - 0.5, c["dur"] - 0.05)
    if sc == "hook":
        img = heading(img, lt, 0.5, ["អ្នកបង្កើត ចាប់ផ្តើមពីណា?"], "Where do creators begin?", 66, out)
        t = pt(i, c, "តាមពិត")
        if lt > t: img = C.sparks(img, lt, t, W / 2, Y_T, 24, 1.6, seed=3, col=GOLD, spread=0.7)
        return img
    if sc == "simple":
        return heading(img, lt, 0.5, ["គំនិតច្នៃប្រឌិត", "មិនចាំបាច់ចាប់ផ្តើមពីឧបករណ៍ថ្លៃៗ"],
                       "Creativity starts with simple resources", 54, out)
    if sc == "culture":
        return culture(img, lt, c, i, out)
    if sc == "journey":
        return journey(img, lt, c, i, out)
    if sc == "vision":
        te = c["vs"] + c["vo"] + 0.2
        if lt >= te - 0.4: return end_card(img, lt - te)
        return heading(img, lt, 0.5, ["អនាគតកម្ពុជា", "ចាប់ផ្តើមពីការអប់រំថ្ងៃនេះ"],
                       "Cambodia's future begins with education today", 62, 1 - seg(lt, te - 1.0, te - 0.4))
    return img


def culture(img, lt, c, i, out):
    """Teacher questions pop as speech bubbles, then Ask • Think • Experiment • Improve lights up word by word."""
    ts = [pt(i, c, s[2]) if s[2] else None for s in STEPS]
    ts[1] = (ts[0] + ts[2]) / 2
    q_end = ts[0] - 0.6
    for n, (ph, kh, en) in enumerate(QUESTIONS):
        t0 = pt(i, c, ph) - 0.15
        k = ease_out(seg(lt, t0, t0 + 0.45)) * (1 - seg(lt, q_end - 0.4, q_end))
        if k <= 0: continue
        b = bubble(kh, en)
        img = K.scrim(img, 560 + n * 190 - 90, 560 + n * 190 + 110, 0.35 * k) if n == 0 else img
        put(img, b, W / 2 + (n - 1) * 60, 560 + n * 190, 0.85 + 0.15 * K.back_ease(k), k)
    k0 = ease_io(seg(lt, q_end - 0.2, q_end + 0.6))
    if k0 <= 0: return img
    img = K.scrim(img, Y_T - 130, Y_T + 210, 0.62 * k0 * out)
    sz = 54; sprs = [T(s[0], sz) for s in STEPS]; dot = T("•", 44, GOLD)
    gap = 16; tw = sum(s.width for s in sprs) + 3 * (dot.width + 2 * gap)
    assert tw < 980, tw
    x = W / 2 - tw / 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for n, s in enumerate(sprs):
        lit = ease_out(seg(lt, ts[n] - 0.1, ts[n] + 0.35))
        col_s = T(STEPS[n][0], sz, GOLD if lit > 0.5 else WARM_WHITE)
        cx = x + s.width / 2
        put(img, col_s, cx, Y_T, 1.0 + 0.08 * lit * (1 - seg(lt, ts[n] + 0.35, ts[n] + 0.8)), k0 * out * (0.55 + 0.45 * lit))
        e = T(STEPS[n][1], 24, GOLD if lit > 0.5 else SOFT, "Medium", 1.0)
        put(img, e, cx, Y_T + 62, 1.0, k0 * out * (0.5 + 0.5 * lit))
        if lit > 0: put(lay, T(STEPS[n][0], sz, GOLD, "SemiBold", 1.6, ORANGE), cx, Y_T, 1.0, 0.5 * lit * out)
        x += s.width
        if n < 3: put(img, dot, x + gap + dot.width / 2, Y_T, 1.0, k0 * out); x += dot.width + 2 * gap
    return glow(img, lay, 10, 0.6)


def journey(img, lt, c, i, out):
    """Creator journey: 4 stages along a timeline (one per footage shot), then the headline."""
    per = c["dur"] / 4; n = min(3, int(lt / per)); th = pt(i, c, "ដូច្នេះ") - 0.2
    k_head = ease_io(seg(lt, th, th + 0.8))
    img = K.scrim(img, Y_T - 130, Y_T + 300, 0.62 * out)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y_line = Y_T + 210; x0, x1 = 180, 900
    prog = min(1.0, (lt - 0.3) / (per * 3.2)) if lt > 0.3 else 0
    d.line((x0, y_line, x1, y_line), fill=(255, 255, 255, int(70 * out)), width=4)
    d.line((x0, y_line, x0 + (x1 - x0) * ease_io(prog), y_line), fill=GOLD + (int(255 * out),), width=6)
    for s in range(4):
        x = x0 + (x1 - x0) * s / 3; on = s <= n
        r = 13 if on else 9
        d.ellipse((x - r, y_line - r, x + r, y_line + r), fill=(GOLD if on else (120, 120, 130)) + (int(255 * out),))
        put(img, T(JOURNEY[s][1].upper(), 20, GOLD if s == n else SOFT, "Medium", 1.0), x, y_line + 40, 1.0, out * (1 if s == n else 0.6))
    img = glow(img, lay, 8, 0.8)
    if k_head < 1:                                                      # current stage name
        ks = ease_io(seg(lt, n * per + 0.15, n * per + 0.8))
        blur_in(img, T(JOURNEY[n][0], 72, WARM_WHITE, "SemiBold", 1.0, (0, 0, 0)), W / 2, Y_T + 20, ks, alpha=out * (1 - k_head))
    if k_head > 0:
        blur_in(img, runs("កុមារថ្ងៃនេះ អ្នកបង្កើតថ្ងៃស្អែក", 64), W / 2, Y_T + 20, k_head, alpha=out)
        blur_in(img, T("Today's Children. Tomorrow's Creators.", 30, SOFT, "Regular", 1.0), W / 2, Y_T + 105,
                ease_io(seg(lt, th + 0.3, th + 1.1)), alpha=out)
        if lt > th + 0.4: img = C.sparks(img, lt, th + 0.4, W / 2, Y_T + 20, 24, 1.6, seed=9, col=GOLD, spread=0.8)
    return img


def end_card(img, t):
    k = ease_io(seg(t, -0.4, 0.6))
    if k > 0.02: img = img.filter(ImageFilter.GaussianBlur(12 * k))
    a = np.asarray(img.convert("RGB"), np.float32)
    a = a * (1 - 0.82 * k) + np.array(NAVY, np.float32) * 0.5 * k
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    e = lambda t0: ease_io(seg(t, t0, t0 + 0.9))
    img = C.glow_spot(img, W / 2, 560, 300, GOLD, 0.3 * e(0.1))
    put(img, K.logo_badge(), W / 2, 560 + 20 * (1 - e(0.1)), 0.78 * (0.9 + 0.1 * e(0.1)), e(0.1))
    if t > 0.3: img = C.sparks(img, t, 0.3, W / 2, 560, 26, 1.8, seed=11, col=GOLD, spread=0.8)
    blur_in(img, T("SEKSAA TECH ACADEMY", 46, WARM_WHITE, "SemiBold", 0.6, GOLD), W / 2, 800, e(0.35))
    blur_in(img, T("Right Start, Right Future.", 34, GOLD, "Medium", 0.4, ORANGE), W / 2, 862, e(0.5))
    blur_in(img, runs("កុមារថ្ងៃនេះ អ្នកបង្កើតថ្ងៃស្អែក", 62), W / 2, 1010, e(0.8))
    blur_in(img, T("Today's Children. Tomorrow's Creators.", 32, SOFT, "Regular", 0.6), W / 2, 1090, e(0.95))
    pill = Image.new("RGBA", (760, 92), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((0, 0, 759, 91), 46, fill=ORANGE + (255,))
    s = T("Follow us for more educational insights", 32, (255, 255, 255), "SemiBold", 0.0)
    pill.alpha_composite(s, ((760 - s.width) // 2, (92 - s.height) // 2))
    blur_in(img, pill, W / 2, 1250, e(1.2), rise=16)
    blur_in(img, T(f"{contact.PHONE_LABEL}  {contact.PHONE}   ·   {contact.EMAIL_TECH}", 28, WARM_WHITE, "Regular", 0.6),
            W / 2, 1370, e(1.4))
    return img


# captions: Khmer subtitles synced to the VO, keywords in gold ---------------------------------------------------------
def draw_caption(img, lt, c, text):
    v = lt - c["vs"]
    if not (-0.1 < v < c["vo"] + 0.3): return
    chunks = K.caption_lines(text, 900, 44)
    lens = np.array([len(x.replace(" ", "")) for x in chunks], float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum() * c["vo"]])
    j = int(np.clip(np.searchsorted(bounds, max(0, v), side="right") - 1, 0, len(chunks) - 1))
    k = ease_io(seg(v - bounds[j], 0, 0.22)); out = 1 - seg(v, c["vo"] + 0.05, c["vo"] + 0.3)
    put(img, runs(chunks[j], 44, WARM_WHITE, GOLD, "Medium", 2.2), W / 2, 1540, 1.0, k * out, 6 * (1 - k))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    c = tl[i]; lt = gt - c["start"]; sc = LINES[i]["scene"]
    img = K.footage_at(gt).convert("RGBA")
    img = C.light_leak(img, gt, 11.0, (255, 150, 70), 0.18 + 0.1 * i / 4)       # warmer toward the hopeful end
    img = titles(img, lt, c, sc, i).convert("RGB")
    # no fade from black at the start (user 2026-12-16); the brief's end fades to black
    total = tl[-1]["start"] + tl[-1]["dur"]
    if gt > total - 0.8: img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), ease_io((gt - (total - 0.8)) / 0.8))
    out = Image.fromarray(C.finish(img, int(gt * K.FPS), letterbox=False)).convert("RGBA")
    if not (sc == "vision" and lt > c["vs"] + c["vo"]): draw_caption(out, lt, c, LINES[i]["vo"])
    return out.convert("RGB")


def load_vo():
    out = []
    for l in LINES:
        p = K.VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); out.append((w.mean(1) if w.ndim > 1 else w, sr))   # recorder trimmed (0.3 s tail)
        else:
            out.append((None, 48000))
    return out


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; sc = LINES[i]["scene"]; at = lambda ph: s0 + pt(i, c, ph)
        if i > 0: out.append((s0 - K.XF / 2, "whoosh", -16))
        if sc == "hook": out += [(s0 + 0.5, "sparkle", -15), (at("តាមពិត"), "sparkle", -13)]
        if sc == "culture":
            out += [(at(q[0]) - 0.15, "pop", -13) for q in QUESTIONS]
            out += [(at(s[2]) - 0.1, "tick", -12) for s in STEPS if s[2]]
        if sc == "journey":
            out += [(s0 + n * c["dur"] / 4 + 0.15, "tick", -14) for n in range(4)] + [(at("ដូច្នេះ"), "ding", -14)]
        if sc == "vision":
            te = s0 + c["vs"] + c["vo"] + 0.2
            out += [(te + 0.1, "sparkle", -10), (te + 0.4, "ding", -15)]
    return out


def mix(tl, total, tmp):
    """jukeleang_ref template: lines already mastered; plain gain -16 LUFS + SFX -14 dB + one peak limit. No music."""
    from vo_style.master import studio_mix
    SR = 48000; vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(load_vo(), tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo = vo[: int(total * SR)]
    _, m = studio_mix(vo, K.sfx.render_bus(cues(tl), total), SR, bus_db=-14)
    sf.write(tmp / "master.wav", m.astype(np.float32), SR, subtype="FLOAT")


K.frame_at = frame_at
K.load_vo = load_vo
K.cues = cues
K.mix = mix

if __name__ == "__main__":
    K.main()
