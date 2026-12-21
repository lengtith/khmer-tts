"""អង្កេត និងវិភាគ - "One Release, Game Over?" (AI startups, platform consolidation, competitive moat). 9:16 only.
Motion style 3 `cinematic` over the user's 6 reference stills (temp/ai_startups -> assets/ref; s4 with the ChatGPT logo
blurred), slow push-in per scene, blur-in Khmer titles, keyword pills on the VO cues. Voice jukeleang_ref (studio
template: lines mastered by the recorder, render = studio_mix). NO captions, NO music (user adds), NO fade from black.
End card: Seksaa Tech (contact.EMAIL_TECH).

cd ad_motion && ../.venv/bin/python ai_startups/render_ai.py
  STILLS=1 [PCTS=0.3,0.8] [ONLY=00,03] -> ai_startups/out/stills_9x16/
VO: ../.venv/bin/python ai_startups/ai_startups_vo.py
Reuses seksaa_kids7/render_kids7.py (timeline, render loop) by module overrides; spawned workers re-import this file as
__mp_main__, so they get the overrides too.
"""
import functools, json, os, pathlib, sys

os.environ.pop("HORIZONTAL", None)                      # 9:16 only (user 2026-12-17)
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "seksaa_kids7"), str(D.parent)]
import render_kids7 as K  # noqa: E402
from render_kids7 import C, put, blur_in, seg, ease_io, ease_out, title, WARM_WHITE, GOLD, NAVY, W, H, glow  # noqa: E402
import contact  # noqa: E402

assert (W, H) == (1080, 1920)
K.LINES = json.loads((D / "script.json").read_text())
K.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", K.ROOT / "voices" / "jukeleang_ref" / "ai_startups" / "vo"))
K.WORK = D / "out"
K.OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/analysis_series"
K.OUT_NAME = "AI_Startups_OneRelease"
K.END_HOLD = 6.0                                         # end card after the last line
LINES = K.LINES
BLUE = (37, 99, 235)                                     # brief palette #2563EB / #F59E0B / #0F172A
AMBER = (245, 158, 11)
INK = (15, 23, 42)
SOFT = (215, 222, 235)
A = D / "assets"

# scene -> (image, push-in focus (x, y in 0..1), zoom from, zoom to)
IMG = {
    "hook":        ("ref/s1_startup_giant.png", (0.62, 0.30), 1.00, 1.12),
    "observation": ("ref/s2_ecosystem.png", (0.50, 0.45), 1.04, 1.14),
    "bundling":    ("ref/s3_bundling.png", (0.50, 0.42), 1.00, 1.10),
    "scenario":    ("s4_translation_blur.png", (0.40, 0.50), 1.02, 1.10),
    "judges":      ("ref/s5_pitch.png", (0.70, 0.40), 1.00, 1.10),
    "moat":        ("ref/s6_moat.png", (0.50, 0.62), 1.10, 1.00),          # pull back: reveal every layer
    "ending":      ("ref/s1_startup_giant.png", (0.50, 0.50), 1.10, 1.16),  # blurred backdrop for the crossroads
}

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["អាប់ដេត", "លែងត្រូវការ", "តើអាជីវកម្ម"],
    "01": ["ស្តាតអាប់ តូចៗ", "អូផិនអេអាយ", "ហ្គូហ្គល", "អែនត្រូពិក"],
    "02": ["ការបកប្រែ", "ការសរសេរ", "ការបង្កើតរូបភាព", "ការសរសេរកូដ", "ប្រព័ន្ធតែមួយ", "ហ្វីចឺ"],
    "03": ["បង់ថ្លៃប្រចាំខែ", "ឆាតជីភីធី", "ដោយមិនគិតថ្លៃបន្ថែម", "សំណួរគឺ"],
    "04": ["ក្រៅពីវាយតម្លៃ", "សមត្ថភាពបច្ចេកវិទ្យា", "បើក្រុមហ៊ុនយក្ស"],
    "05": ["ខមភេទីធីវ", "ទិន្នន័យផ្តាច់មុខ", "ចំណេះដឹងស៊ីជម្រៅ", "បណ្តាញចែកចាយ", "ទំនាក់ទំនងជាមួយអតិថិជន",
           "ការរួមបញ្ចូលផលិតផល", "ពិបាកចម្លង"],
    "06": ["ប៉ុន្តែការកសាង", "តើអ្នកកំពុងបង្កើត", "ចុះអ្នកវិញ"],
}
PLATFORMS = [("អូផិនអេអាយ", "OpenAI"), ("ហ្គូហ្គល", "Google"), ("អែនត្រូពិក", "Anthropic")]
FEATURES = [("ការបកប្រែ", "ការបកប្រែ", "Translation"), ("ការសរសេរ", "ការសរសេរ", "Writing"),
            ("ការបង្កើតរូបភាព", "រូបភាព", "Images"), ("ការសរសេរកូដ", "កូដ", "Code")]
MOAT = [("ទិន្នន័យផ្តាច់មុខ", "ទិន្នន័យផ្តាច់មុខ", "Proprietary Data"),
        ("ចំណេះដឹងស៊ីជម្រៅ", "ចំណេះដឹងស៊ីជម្រៅក្នុងវិស័យ", "Domain Expertise"),
        ("បណ្តាញចែកចាយ", "បណ្តាញចែកចាយ", "Distribution Network"),
        ("ទំនាក់ទំនងជាមួយអតិថិជន", "ទំនាក់ទំនងជាមួយអតិថិជន", "Customer Relationships"),
        ("ការរួមបញ្ចូលផលិតផល", "ការរួមបញ្ចូលក្នុងដំណើរការការងារ", "Workflow Integration")]
Y_T = 300                                                # title band (FB safe area starts ~150)


def pt(i, c, phrase):
    assert phrase in CUES[LINES[i]["id"]], (LINES[i]["id"], phrase)
    return K.ph_t(i, c, phrase)


# text / sprites ---------------------------------------------------------------------------------------------------------
def _trim(spr):
    b = spr.getchannel("A").getbbox()
    return spr.crop(b) if b else spr


@functools.lru_cache(maxsize=256)
def T(txt, size, fill=WARM_WHITE, weight="SemiBold", glow_=0.9, gcol=(0, 0, 0)):
    return _trim(title(txt, size, fill, weight, 0.0, glow_, gcol))         # tracking 0: Khmer shaping


@functools.lru_cache(maxsize=64)
def pill(kh, en=None, size=40, edge=BLUE, fill=(10, 20, 40, 215), w_min=0, dot=None):
    a = T(kh, size, WARM_WHITE, "SemiBold", 0.0)
    b = T(en, int(size * 0.6), AMBER, "Medium", 0.0) if en else None
    pad = 40 + (34 if dot else 0)
    w = max(w_min, max(a.width, b.width if b else 0) + 2 * 40 + (34 if dot else 0))
    h = a.height + (b.height + 10 if b else 0) + 44
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), min(h // 2, 34), fill=fill, outline=edge + (230,), width=3)
    x = (w - max(a.width, b.width if b else 0)) // 2 + (17 if dot else 0)
    if dot:
        d.ellipse((30, h // 2 - 9, 48, h // 2 + 9), fill=dot + (255,))
    im.alpha_composite(a, (x + (max(a.width, b.width if b else 0) - a.width) // 2, 20))
    if b: im.alpha_composite(b, (x + (max(a.width, b.width) - b.width) // 2, 30 + a.height))
    _ = pad
    return im


def heading(img, lt, t0, lines, en=None, size=62, out=1.0, y=Y_T, hi=None):
    k = ease_io(seg(lt, t0, t0 + 0.9))
    if k <= 0: return img
    hgt = len(lines) * size * 1.5 + (60 if en else 0)
    img = K.scrim(img, y - 140, y + hgt + 50, 0.62 * k * out)
    for n, l in enumerate(lines):
        col = AMBER if hi is not None and n == hi else WARM_WHITE
        blur_in(img, T(l, size, col), W / 2, y + n * size * 1.5, ease_io(seg(lt, t0 + 0.12 * n, t0 + 0.9 + 0.12 * n)), alpha=out)
    if en: blur_in(img, T(en, 32, SOFT, "Regular", 1.0), W / 2, y + len(lines) * size * 1.5 + 2,
                   ease_io(seg(lt, t0 + 0.3, t0 + 1.2)), alpha=out)
    return img


# background stills (cached per worker) ----------------------------------------------------------------------------------
@functools.lru_cache(maxsize=8)
def still(name):
    """User still at 1.25x the frame (room for the push-in), mildly sharpened, graded toward the brief's navy palette."""
    im = Image.open(A / name).convert("RGB")
    s = max(W * 1.25 / im.width, H * 1.25 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2, 60, 3))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    return im


def layer(sc, lt, dur):
    name, (fx, fy), z0, z1 = IMG[sc]
    src = still(name)
    z = z0 + (z1 - z0) * ease_io(lt / max(dur, 1e-6))
    w, h = W * 1.25 / z, H * 1.25 / z                    # crop size in the 1.25x still
    w, h = min(w, src.width), min(h, src.height)
    x0 = float(np.clip(src.width * fx - w / 2, 0, src.width - w)); y0 = float(np.clip(src.height * fy - h / 2, 0, src.height - h))
    img = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    if sc == "ending": img = ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(18))).enhance(0.45)
    return img.convert("RGBA")


@functools.lru_cache(maxsize=4)
def crop_card(name, box, w):
    """A cropped piece of a user still as a rounded, edge-lit card (crossroads scene)."""
    im = Image.open(A / name).convert("RGB").crop(box)
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=255)
    im.putalpha(m)
    out = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w + 11, h + 11), 34, outline=AMBER + (220,), width=4)
    out.alpha_composite(im, (6, 6))
    return out


# scenes -----------------------------------------------------------------------------------------------------------------
def s_hook(img, lt, c, i, out):
    # series label + the question are on screen from the first frames (the photo is there from frame 0)
    put(img, pill("អង្កេត និងវិភាគ", None, 34, AMBER), W / 2, 205, 1.0, ease_io(seg(lt, 0.05, 0.5)) * out)
    img = heading(img, lt, 0.25, ["Update តែមួយ", "អាចបញ្ចប់ Startup មួយ?"], "One Release, Game Over?", 66, out, Y_T + 40, hi=0)
    tu = pt(i, c, "អាប់ដេត") - 0.1
    k = ease_out(seg(lt, tu, tu + 0.5))
    if k > 0:                                                           # the giant's release notification drops in
        n = pill("New Release  v2.0", "មុខងារ AI ថ្មី · built-in", 48, AMBER, (12, 18, 34, 235))
        put(img, n, W / 2, 1180 - 60 * (1 - k), 0.9 + 0.1 * K.back_ease(k), k * out)
        if lt > tu: img = C.sparks(img, lt, tu, W / 2, 1180, 22, 1.4, seed=5, col=AMBER, spread=0.8)
    tl_ = pt(i, c, "លែងត្រូវការ")
    kd = ease_io(seg(lt, tl_, tl_ + 1.2)) * (1 - ease_io(seg(lt, c["dur"] - 0.6, c["dur"])))
    if kd > 0:                                                          # the startup's app loses its users
        put(img, pill("Your app · 0 users", "អតិថិជនលែងត្រូវការ", 44, (200, 70, 60), (40, 12, 14, 225)),
            W / 2, 1360, 1.0, kd * out)
    return img


def s_observation(img, lt, c, i, out):
    img = heading(img, lt, 0.4, ["ការប្រកួតប្រជែងក្នុងសម័យ AI"], "AI Startup vs AI Platform", 60, out)
    ts = pt(i, c, "ស្តាតអាប់ តូចៗ") - 0.1
    put(img, pill("Startup", "តូច · Small", 34, AMBER), 230, 1230, 1.0, ease_out(seg(lt, ts, ts + 0.5)) * out)
    for n, (ph, en) in enumerate(PLATFORMS):
        t0 = pt(i, c, ph) - 0.1; k = ease_out(seg(lt, t0, t0 + 0.45))
        if k > 0: put(img, pill(en, None, 40, BLUE, w_min=280), 540 + (n - 1) * 0, 1180 + n * 130 - 20 * (1 - k) + 0, 0.9 + 0.1 * k, k * out)
    return img


def s_bundling(img, lt, c, i, out):
    img = heading(img, lt, 0.4, ["មុខងារច្រើន ក្នុងប្រព័ន្ធតែមួយ"], None, 60, out)
    tm = pt(i, c, "ប្រព័ន្ធតែមួយ") - 0.2
    km = ease_io(seg(lt, tm, tm + 1.0))
    pos = [(250, 1150), (830, 1150), (250, 1420), (830, 1420)]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for n, (ph, kh, en) in enumerate(FEATURES):
        t0 = pt(i, c, ph) - 0.1; k = ease_out(seg(lt, t0, t0 + 0.45))
        if k <= 0: continue
        x = pos[n][0] + (540 - pos[n][0]) * km; y = pos[n][1] + (1290 - pos[n][1]) * km
        put(img, pill(kh, en, 38, BLUE, w_min=300), x, y, (0.9 + 0.1 * K.back_ease(k)) * (1 - 0.6 * km), k * out * (1 - km))
    if km > 0:                                                          # merged: one platform core
        img = C.glow_spot(img, 540, 1290, 260, BLUE, 0.45 * km * out)
        tf = pt(i, c, "ហ្វីចឺ") - 0.15
        kf = ease_out(seg(lt, tf, tf + 0.6))
        put(img, pill("Feature Bundling", "ការបញ្ចូលមុខងារជាកញ្ចប់", 50, AMBER, (12, 18, 34, 235)), 540, 1290,
            0.9 + 0.1 * K.back_ease(kf), kf * out)
        if lt > tf: img = C.sparks(img, lt, tf, 540, 1290, 24, 1.6, seed=7, col=AMBER, spread=0.9)
    return glow(img, lay, 8, 0.6)


def s_scenario(img, lt, c, i, out):
    put(img, pill("ឧទាហរណ៍", "Hypothetical example", 34, AMBER), W / 2, 205, 1.0, ease_io(seg(lt, 0.2, 0.7)) * out)
    tq = pt(i, c, "សំណួរគឺ") - 0.2
    img = heading(img, lt, tq, ["ហេតុអ្វីអតិថិជន", "ត្រូវបង់ប្រាក់បន្ថែម?"], "Feature vs Platform", 62, out, Y_T + 60)
    t1 = pt(i, c, "បង់ថ្លៃប្រចាំខែ") - 0.1
    put(img, pill("Startup app", "$ / ខែ · Monthly fee", 38, AMBER, w_min=380), 280, 1330, 1.0,
        ease_out(seg(lt, t1, t1 + 0.5)) * out)
    t2 = pt(i, c, "ដោយមិនគិតថ្លៃបន្ថែម") - 0.1
    k2 = ease_out(seg(lt, t2, t2 + 0.5))
    put(img, pill("AI assistant", "ឥតគិតថ្លៃបន្ថែម · Included", 38, BLUE, w_min=380), 800, 1330, 0.9 + 0.1 * K.back_ease(k2), k2 * out)
    tv = pt(i, c, "ឆាតជីភីធី") - 0.1
    put(img, T("vs", 54, AMBER, "Bold", 1.2, (0, 0, 0)), 540, 1330, 1.0, ease_out(seg(lt, tv, tv + 0.4)) * out)
    return img


def s_judges(img, lt, c, i, out):
    img = heading(img, lt, 0.4, ["ភាពច្នៃប្រឌិត និងនិរន្តរភាព"], "Innovation vs Sustainability", 60, out)
    t1 = pt(i, c, "ក្រៅពីវាយតម្លៃ"); t2 = pt(i, c, "សមត្ថភាពបច្ចេកវិទ្យា")
    tq = pt(i, c, "បើក្រុមហ៊ុនយក្ស") - 0.2
    kq = ease_io(seg(lt, tq, tq + 0.8))
    put(img, pill("ភាពច្នៃប្រឌិត", "Innovation", 38, BLUE, w_min=360, dot=(80, 200, 120)), 290, 1180, 1.0,
        ease_out(seg(lt, t1, t1 + 0.5)) * out * (1 - 0.5 * kq))
    put(img, pill("បច្ចេកវិទ្យា", "Technology", 38, BLUE, w_min=360, dot=(80, 200, 120)), 790, 1180, 1.0,
        ease_out(seg(lt, t2, t2 + 0.5)) * out * (1 - 0.5 * kq))
    if kq > 0:
        q = pill("បើក្រុមហ៊ុនយក្សធ្វើដូចគ្នា សប្តាហ៍ក្រោយ?", "What if a giant ships it next week?", 40, AMBER, (12, 18, 34, 235))
        put(img, q, W / 2, 1380, 0.92 + 0.08 * K.back_ease(kq), kq * out)
    return img


def s_moat(img, lt, c, i, out):
    tm = pt(i, c, "ខមភេទីធីវ") - 0.2
    img = heading(img, lt, tm, ["របាំងការពារភាពប្រកួតប្រជែង"], "Competitive Moat", 58, out)
    tp = pt(i, c, "ពិបាកចម្លង")
    kp = ease_io(seg(lt, tp, tp + 0.8))
    for n, (ph, kh, en) in enumerate(MOAT):
        t0 = pt(i, c, ph) - 0.1; k = ease_out(seg(lt, t0, t0 + 0.45))
        if k <= 0: continue
        y = 1000 + n * 128
        lit = 1 - ease_io(seg(lt, t0 + 0.6, t0 + 1.4))
        put(img, pill(kh, en, 36, AMBER if (lit > 0.3 or kp > 0) else BLUE, w_min=640, dot=AMBER), W / 2,
            y + 18 * (1 - k), 0.94 + 0.06 * K.back_ease(k), k * out)
        if lit > 0 and lt > t0: img = C.glow_spot(img, W / 2, y, 200, AMBER, 0.18 * lit * out)
    return img


def s_ending(img, lt, c, i, out):
    """Crossroads: one feature (a single module) or a whole business (the protected ecosystem)."""
    tb = pt(i, c, "ប៉ុន្តែការកសាង") - 0.2
    ka = ease_out(seg(lt, 0.3, 1.0)); kb = ease_out(seg(lt, tb, tb + 0.8))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((540, 1600, 540, 1180), fill=AMBER + (int(200 * max(ka, kb) * out),), width=6)      # the fork in the road
    d.line((540, 1180, 270, 960), fill=SOFT + (int(170 * ka * out),), width=5)
    d.line((540, 1180, 810, 960), fill=AMBER + (int(230 * kb * out),), width=6)
    img = glow(img, lay, 10, 0.7)
    fe = crop_card("ref/s3_bundling.png", (20, 220, 320, 560), 330)
    bz = crop_card("ref/s6_moat.png", (40, 520, 900, 1500), 380)
    put(img, fe, 270, 760, 0.9 + 0.1 * ka, ka * out)
    put(img, pill("មុខងារ", "A feature", 36, SOFT), 270, 980, 1.0, ka * out)
    put(img, bz, 810, 740, 0.9 + 0.1 * kb, kb * out)
    put(img, pill("អាជីវកម្ម", "A business", 36, AMBER), 810, 1020, 1.0, kb * out)
    if kb > 0: img = C.glow_spot(img, 810, 740, 300, AMBER, 0.22 * kb * out)
    tq = pt(i, c, "តើអ្នកកំពុងបង្កើត") - 0.2
    img = heading(img, lt, 0.4, ["បង្កើតមុខងារ ងាយស្រួល", "កសាងអាជីវកម្ម ពិបាក"], "Features are easy. Businesses are hard.",
                  58, out * (1 - seg(lt, tq, tq + 0.5)), Y_T + 10, hi=1)
    img = heading(img, lt, tq, ["តើអ្នកកំពុងបង្កើតមុខងារ", "ឬកសាងអាជីវកម្ម?"], "Are you building a feature or a business?",
                  60, out, Y_T + 10, hi=1)
    ty = pt(i, c, "ចុះអ្នកវិញ") - 0.1
    ky = ease_out(seg(lt, ty, ty + 0.5))
    put(img, pill("ចុះអ្នកវិញ យល់យ៉ាងណាដែរ?", "Tell us in the comments", 38, AMBER, (12, 18, 34, 235)), W / 2, 1420,
        0.9 + 0.1 * K.back_ease(ky), ky * out)
    return img


SCENES = {"hook": s_hook, "observation": s_observation, "bundling": s_bundling, "scenario": s_scenario,
          "judges": s_judges, "moat": s_moat, "ending": s_ending}


def end_card(img, t):
    k = ease_io(seg(t, -0.4, 0.6))
    if k > 0.02: img = img.filter(ImageFilter.GaussianBlur(12 * k))
    a = np.asarray(img.convert("RGB"), np.float32)
    a = a * (1 - 0.85 * k) + np.array(INK, np.float32) * 0.85 * k
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    e = lambda t0: ease_io(seg(t, t0, t0 + 0.9))
    img = C.glow_spot(img, W / 2, 600, 300, BLUE, 0.35 * e(0.1))
    put(img, K.logo_badge(), W / 2, 600 + 20 * (1 - e(0.1)), 0.78 * (0.9 + 0.1 * e(0.1)), e(0.1))
    if t > 0.3: img = C.sparks(img, t, 0.3, W / 2, 600, 26, 1.8, seed=11, col=AMBER, spread=0.8)
    blur_in(img, T("សិក្សាថិច", 64, WARM_WHITE), W / 2, 830, e(0.35))
    blur_in(img, T("SEKSAA TECH", 40, AMBER, "SemiBold", 0.6), W / 2, 905, e(0.45))
    blur_in(img, pill("អង្កេត និងវិភាគ", "Observe & Analyze", 40, BLUE), W / 2, 1060, e(0.7))
    blur_in(img, T(f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", 36, WARM_WHITE, "Medium", 0.6), W / 2, 1230, e(1.0))
    blur_in(img, T(contact.EMAIL_TECH, 36, WARM_WHITE, "Medium", 0.6), W / 2, 1290, e(1.1))
    return img


# frames -----------------------------------------------------------------------------------------------------------------
def bg_at(gt, tl):
    """Scene still with a defocus dissolve into the next scene around each boundary."""
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    c = tl[i]; sc = LINES[i]["scene"]
    img = layer(sc, gt - c["start"], c["dur"])
    xf = K.XF
    if i + 1 < len(tl) and gt >= tl[i + 1]["start"] - xf / 2:
        n = tl[i + 1]; k = (gt - (n["start"] - xf / 2)) / xf
        img = C.dissolve(img, layer(LINES[i + 1]["scene"], gt - n["start"], n["dur"]), k, 14).convert("RGBA")
    if i > 0 and gt < c["start"] + xf / 2:
        p = tl[i - 1]; k = (gt - (c["start"] - xf / 2)) / xf
        img = C.dissolve(layer(LINES[i - 1]["scene"], gt - p["start"], p["dur"]), img, k, 14).convert("RGBA")
    return img


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    c = tl[i]; lt = gt - c["start"]; sc = LINES[i]["scene"]
    img = bg_at(gt, tl)
    img = C.light_leak(img, gt, 11.0, (90, 140, 255), 0.14).convert("RGBA")
    out = (1 - seg(lt, c["dur"] - 0.45, c["dur"] - 0.05)) * min(1.0, 0.0 + 1.0 if i == 0 else seg(lt, 0.0, 0.35))
    if sc == "ending":
        te = c["vs"] + c["vo"] + 0.3
        img = s_ending(img, lt, c, i, 1 - seg(lt, te - 0.5, te))
        if lt >= te - 0.4: img = end_card(img, lt - te)
    else:
        img = SCENES[sc](img, lt, c, i, out)
    img = img.convert("RGB")
    total = tl[-1]["start"] + tl[-1]["dur"]                  # no fade from black at the start; the end fades out
    if gt > total - 0.8: img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), ease_io((gt - (total - 0.8)) / 0.8))
    return Image.fromarray(C.finish(img, int(gt * K.FPS), letterbox=False))


def prepare(tl):
    return []                                                # stills only: no footage to extract


def load_vo():
    out = []
    for l in LINES:
        p = K.VO_DIR / f"{l['id']}.wav"
        if p.exists():
            w, sr = sf.read(p, dtype="float32"); out.append((w.mean(1) if w.ndim > 1 else w, sr))   # recorder trimmed
        else:
            out.append((None, 48000))
    return out


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; sc = LINES[i]["scene"]; at = lambda ph: s0 + pt(i, c, ph)
        if i > 0: out.append((s0 - K.XF / 2, "whoosh", -16))
        if sc == "hook": out += [(s0 + 0.25, "impact", -12), (at("អាប់ដេត"), "ding", -14), (at("លែងត្រូវការ"), "pop", -16)]
        if sc == "observation": out += [(at(p[0]) - 0.1, "tick", -14) for p in PLATFORMS]
        if sc == "bundling":
            out += [(at(f[0]) - 0.1, "pop", -15) for f in FEATURES] + [(at("ប្រព័ន្ធតែមួយ"), "whoosh", -18),
                                                                       (at("ហ្វីចឺ") - 0.1, "sparkle", -13)]
        if sc == "scenario": out += [(at("បង់ថ្លៃប្រចាំខែ") - 0.1, "pop", -15), (at("ដោយមិនគិតថ្លៃបន្ថែម") - 0.1, "pop", -15),
                                     (at("សំណួរគឺ"), "impact", -16)]
        if sc == "judges": out += [(at("ក្រៅពីវាយតម្លៃ"), "tick", -14), (at("សមត្ថភាពបច្ចេកវិទ្យា"), "tick", -14),
                                   (at("បើក្រុមហ៊ុនយក្ស") - 0.2, "pop", -14)]
        if sc == "moat": out += [(at("ខមភេទីធីវ") - 0.2, "sparkle", -14)] + [(at(m[0]) - 0.1, "tick", -13) for m in MOAT]
        if sc == "ending":
            te = s0 + c["vs"] + c["vo"] + 0.3
            out += [(at("តើអ្នកកំពុងបង្កើត") - 0.2, "impact", -16), (te + 0.1, "sparkle", -10), (te + 0.4, "ding", -15)]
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
K.prepare = prepare
K.load_vo = load_vo
K.cues = cues
K.mix = mix

if __name__ == "__main__":
    K.main()
