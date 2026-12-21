"""iInvited Budget ad (paper list -> real Budget tab -> all-in-one -> download).  9:16 only, motion style 3 `cinematic`,
Jukeleang (jukeleang_ref template) voice, NO subtitles.  Footage: QA consumer account, invitation "Dara & Sokha",
recorded by the e-invitation session 2026-12-16 (~/Documents/Videos/iInvited/app-promo/rec/budget).
Scenes only; render_budget.py wires them into render_lib and renders.
"""
import functools, json, os, pathlib, subprocess, sys

os.environ.pop("HORIZONTAL", None)                       # this ad is 9:16 only (user 2026-12-16)
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "iinvited_app"), str(ROOT / "cinematic")]
import render_app as A  # noqa: E402  (render_lib R: logo, badges, timing)
import cinematic_theme as C  # noqa: E402
from cinematic_theme import put, blur_in, seg, ease_io, ease_slow, title, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW  # noqa: E402
import contact  # noqa: E402

R = A.R
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
W, H, FPS = A.W, A.H, A.FPS
assert (W, H) == (1080, 1920)

REC = pathlib.Path(os.environ.get("BUDGET_REC", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/budget"))
CACHE = D / "out" / "clips"
# key -> (file, t0, t1, speed); cut points from 1-fps timestamp sheets of the 2026-12-16 recordings
CLIPS = {
    "rent": ("b1_add_expense.mov", 3.0, 21.0, 2.4),         # New record -> ជួលរោង 4000 Venue Paid Shared -> Create
    "chef": ("b2_add_big.mov", 7.5, 20.5, 2.6),             # ចុងភៅ ៥០ តុ 10000 Food Paid -> Create
    "total": ("b3_total_paid_filter.mov", 29.5, 37.0, 1.6),  # Paid list scrolls back up to PAID OUT $25,850.00
    "cover": ("b5_tour.mov", 0.0, 5.5, 1.0),               # the Dara & Sokha invitation (Nosantra template)
    "send": ("b5_tour.mov", 9.6, 13.6, 1.2),               # Send invitation sheet (dev link row blurred)
    "guests": ("b5_tour.mov", 14.0, 19.5, 1.6),            # guest list, Khmer names
    "gifts": ("b4_gifts.mov", 17.5, 23.1, 1.6),            # Create gift ហេង ស្រីនាង -> 4 Khmer gifts
    "summary": ("b3_total_paid_filter.mov", 36.0, 41.4, 1.0),  # summary cards
}
LINK_BOX = (0.02, 0.765, 0.98, 0.805)   # send sheet: DEV link host app.iinvite.click -> blurred (prod is iinvited.io)
PAID_CARD = (0.02, 0.305, 0.27, 0.355)  # PAID OUT card in the summary (screen fractions)

PH = (540, 905); PW = 470
IH = int(PW * 2622 / 1206)
Y_TOP = 300; Y_BIG = 1490; Y_L = 1575          # FB Reels safe area: text between y 230 and 1580
PINK_TXT = (255, 90, 160)
PAPER = D / "assets" / "paper_list.png"
ROWS = json.loads((D / "assets" / "paper_rows.json").read_text())
CTA = D / "assets" / "cta_plate.png"

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["ពិធីមង្គលការ", "តែម្តងគត់", "ដូច្នេះ"],
    "01": ["ផែនការថវិកា", "ថ្លៃរោង", "ថ្លៃសម្អាង", "ថ្លៃចុងភៅ", "ទុកជាមុន"],
    "02": ["ឥឡូវនេះ", "ថ្លៃរោង", "ថ្លៃសម្អាង", "ថ្លៃចុងភៅ", "គណនាចំណាយសរុប"],
    "03": ["ធៀបឌីជីថល", "ផ្ញើធៀប", "បញ្ជីឈ្មោះភ្ញៀវ", "ចំណងដៃ", "ប្រមូលផ្តុំ", "តែមួយ"],
    "04": ["កាត់បន្ថយ", "ទាញយក"],
}
WEDDING = [  # (photo, crop box in source px) - the Khmer wedding props of the user's photos, phones cropped out
    (ROOT.parent / "temp/adds_pay/d9dbf13f-a307-4d41-ad16-d283c1f4256e.png", (0, 820, 360, 1460)),       # left of the AI phone (x < 380)
    (ROOT.parent / "temp/adds_pay/e7b0bc04-dc3c-474e-bad1-58e577a03098.png", (0, 1000, 375, 1667)),      # urn + garland + silk, left of the phone
]


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


# ---------------------------------------------------------------- footage
def ensure_clips():
    for k, (f, t0, t1, sp) in CLIPS.items():
        d = CACHE / k
        if d.exists() and any(d.iterdir()): continue
        src = REC / f
        if not src.exists(): raise SystemExit(f"missing footage {src}")
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(src), "-vf",
                        f"setpts=PTS/{sp},fps={FPS},scale=620:-2:flags=lanczos", "-q:v", "3", str(d / "%04d.jpg")], check=True)
        if k == "send":
            for p in sorted(d.glob("*.jpg")):
                im = Image.open(p).convert("RGB"); blur_box(im, LINK_BOX, 14).save(p, quality=92)


def blur_box(im, box, r):
    w, h = im.size; b = (int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))
    im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(r)), b[:2]); return im


@functools.lru_cache(maxsize=None)
def nframes(k): return len(list((CACHE / k).glob("*.jpg")))


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    n = nframes(k)
    if n == 0:
        im = Image.new("RGB", (620, int(620 * 2622 / 1206)), (40, 30, 36))
        ImageDraw.Draw(im).text((40, 600), k.upper(), fill=(200, 200, 200)); return im
    return Image.open(CACHE / k / f"{int(max(0, min(n - 1, i))) + 1:04d}.jpg").convert("RGB")


@functools.lru_cache(maxsize=2)
def plate(path):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS), s


# ---------------------------------------------------------------- helpers
def kh(img, lt, t0, txt, y, size=60, col=WARM_WHITE, x=540, out_t=None, glow=1.0, gcol=PINK_GLOW, weight="SemiBold"):
    """Khmer title (no letter tracking: it would break the shaping), blur-in."""
    k = ease_io(seg(lt, t0, t0 + 0.8))
    if out_t is not None: k *= 1 - ease_io(seg(lt, out_t, out_t + 0.4))
    if k > 0: blur_in(img, title(txt, size, col, weight, 0.0, glow, gcol), x, y, k, 18, 22)


def phone_at(img, lt, segs, k_in=1.0, scale=1.0):
    key, st = segs[0]
    for kk, s in segs:
        if lt >= s: key, st = kk, s
    spr = C.phone(clip_frame(key, (lt - st) * FPS), int(PW * scale), (lt * 0.18) % 1.6)
    full = C.with_reflection(spr, 8, 0.22, 0.18)
    put(img, full, PH[0], PH[1] + (full.height - spr.height) / 2 + (1 - k_in) * 90, 1.0, k_in)
    return key


def lead_in(img, lt, col=(150, 20, 80), s=0.5):
    k = ease_slow(seg(lt, 0.0, 1.2))
    return C.glow_spot(img, PH[0], PH[1] - IH * 0.1, PW * 1.3, col, s * k), k


def ring_box(img, lt, t0, box, col=(255, 200, 90), dur=None):
    """Glowing rounded box around a screen area (fractions of the phone screen) from t0 (for dur s)."""
    k = ease_io(seg(lt, t0, t0 + 0.5))
    if dur is not None: k *= 1 - ease_io(seg(lt, t0 + dur, t0 + dur + 0.4))
    if k <= 0: return img
    x0, y0 = PH[0] + (box[0] - 0.5) * PW, PH[1] + (box[1] - 0.5) * IH
    x1, y1 = PH[0] + (box[2] - 0.5) * PW, PH[1] + (box[3] - 0.5) * IH
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 16, outline=col + (int(255 * k),), width=5)
    glow = lay.filter(ImageFilter.GaussianBlur(10))
    return C.add(C.add(img, glow, 1.4), lay, 1.0)


def money(v): return f"${v:,.0f}"


# ---------------------------------------------------------------- scenes
@functools.lru_cache(maxsize=2)
def wedding_shot(i):
    path, box = WEDDING[i]
    im = Image.open(path).convert("RGB").crop(box)
    im = im.resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    return im


def s_wedding(img, lt, c):
    lid = "00"
    t2 = pt(c, lid, "ដូច្នេះ") - 0.4
    for i, (t0, t1) in enumerate(((-1.0, t2 + 0.8), (t2, c["dur"] + 1))):
        a = ease_io(seg(lt, t0, t0 + 0.8)) * (1 - ease_io(seg(lt, t1 - 0.8, t1)))
        if a <= 0: continue
        sh = wedding_shot(i); u = seg(lt, max(0, t0), t1)
        z = 1.0 + 0.07 * u                                         # slow push + drift
        w, h = int(W * z), int(H * z)
        fr = sh.resize((w, h), Image.BICUBIC)
        ox = (fr.width - W) * (0.3 + 0.4 * u) if i == 0 else (fr.width - W) * (0.7 - 0.4 * u)
        fr = fr.crop((int(ox), int((fr.height - H) * 0.5), int(ox) + W, int((fr.height - H) * 0.5) + H))
        img.paste(Image.blend(img.convert("RGB"), fr, a))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
    for y in range(0, 760):
        sd.line((0, y, W, y), fill=(36, 6, 22, int(205 * (1 - y / 760) ** 1.0)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shade))
    tt = pt(c, lid, "តែម្តងគត់")
    kh(img, lt, pt(c, lid, "ពិធីមង្គលការ") + 0.2, "ពិធីមង្គលការ", Y_TOP + 20, 80, col=(255, 214, 120), gcol=GOLD, glow=1.2)
    kh(img, lt, tt, "តែម្តងក្នុងមួយជីវិត", Y_TOP + 135, 58, col=WARM_WHITE, glow=0.6)
    img = C.sparks(img, lt, tt, 540, Y_TOP + 135, 22, 1.8, seed=3, spread=0.7)
    return img


def s_plan(img, lt, c):
    lid = "01"
    src, s = plate(str(PAPER))
    z = 1.0 + 0.10 * ease_io(min(1.0, lt / c["dur"]))          # slow push-in on the list
    fx, fy = 470 * s, 1050 * s                                  # toward the middle of the list
    big = src.resize((round(src.width * z), round(src.height * z)), Image.BICUBIC)
    ox = max(0, min(big.width - W, (big.width - W) / 2 + (fx * z - big.width / 2) * 0.6))
    oy = max(0, min(big.height - H, (big.height - H) / 2 + (fy * z - big.height / 2) * 0.6))
    frame = big.crop((round(ox), round(oy), round(ox) + W, round(oy) + H)).convert("RGBA")

    def to_canvas(p): return p[0] * s * z - ox, p[1] * s * z - oy
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for ph, row in (("ថ្លៃរោង", 0), ("ថ្លៃសម្អាង", 1), ("ថ្លៃចុងភៅ", 9)):   # a marker sweeps each row as it is spoken
        u = ease_io(seg(lt, pt(c, lid, ph) - 0.1, pt(c, lid, ph) + 0.45))
        if u <= 0: continue
        (x0, y0), (x1, y1) = to_canvas(ROWS[row]["left"]), to_canvas(ROWS[row]["right"])
        xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        d.line((x0, y0, xe, ye), fill=(255, 196, 60, 95), width=int(46 * s * z))
    frame = Image.alpha_composite(frame, lay)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
    for y in range(0, 640):                                      # soft dark top for the titles
        sd.line((0, y, W, y), fill=(20, 8, 4, int(200 * (1 - y / 640) ** 1.1)))
    frame = Image.alpha_composite(frame, shade)
    img.paste(frame, (0, 0))
    kh(img, lt, pt(c, lid, "ផែនការថវិកា"), "ផែនការថវិកា", Y_TOP + 40, 76, col=(255, 214, 120), gcol=GOLD)
    kh(img, lt, pt(c, lid, "ទុកជាមុន") - 0.3, "រៀបចំទុកជាមុន", Y_TOP + 145, 60)
    return img


def s_budget(img, lt, c):
    lid = "02"
    img, k = lead_in(img, lt, (170, 30, 90), 0.5)
    tr, ts, tc, tt = (pt(c, lid, p) for p in ("ថ្លៃរោង", "ថ្លៃសម្អាង", "ថ្លៃចុងភៅ", "គណនាចំណាយសរុប"))
    phone_at(img, lt, [("rent", 0.0), ("chef", tc - 2.4), ("total", tt - 2.2)], k)
    kh(img, lt, 0.3, "កត់ត្រាចំណាយ", Y_TOP, 58, col=CHAMPAGNE, glow=0.6, gcol=GOLD, out_t=tt - 0.3, weight="Regular")
    kh(img, lt, tt, "គណនាសរុបដោយស្វ័យប្រវត្តិ", Y_TOP, 56, col=CHAMPAGNE, glow=0.6, gcol=GOLD, weight="Regular")
    items = [(tr, "ជួលរោង", 4000), (ts, "សម្អាង", 5000), (tc, "ចុងភៅ ៥០ តុ", 10000)]
    for i, (t0, name, amt) in enumerate(items):                  # current amount as the big line under the phone
        nxt = items[i + 1][0] if i + 1 < len(items) else tt
        kh(img, lt, t0, f"{name}   {money(amt)}", Y_BIG, 64, out_t=nxt - 0.25)
    u = ease_io(seg(lt, tt + 0.2, tt + 1.8))                     # total counts up to the real PAID OUT figure
    if u > 0:
        kh(img, lt, tt + 0.1, money(round(25850 * u / 10) * 10 if u < 1 else 25850), Y_BIG, 104,
           col=(255, 214, 120), gcol=GOLD, glow=1.4)
        kh(img, lt, tt + 0.4, "ចំណាយសរុប", Y_L + 10, 44, col=CHAMPAGNE, glow=0.4, weight="Regular")
        img = ring_box(img, lt, tt + 0.6, PAID_CARD)
        img = C.sparks(img, lt, tt + 1.8, 540, Y_BIG, 26, 1.8, seed=5, spread=0.7)
    return img


FEATS = [("cover", "ធៀបឌីជីថល", "ធៀបឌីជីថល"), ("send", "ផ្ញើធៀប", "ផ្ញើធៀប"), ("guests", "បញ្ជីឈ្មោះភ្ញៀវ", "បញ្ជីភ្ញៀវ"),
         ("gifts", "ចំណងដៃ", "ចំណងដៃ")]


def s_allinone(img, lt, c):
    lid = "03"
    img, k = lead_in(img, lt, (120, 30, 110), 0.5)
    ts = [pt(c, lid, p) - 0.3 for _, p, _ in FEATS]; ts[0] = 0.0
    t1 = pt(c, lid, "ប្រមូលផ្តុំ") - 0.3
    phone_at(img, lt, [(key, t) for (key, _, _), t in zip(FEATS, ts)] + [("summary", t1 - 1.2)], k)
    for i, ((_, _, lab), t) in enumerate(zip(FEATS, ts)):     # 2x2 chips under the phone, gold when current
        x, y = 540 + (-230 if i % 2 == 0 else 230), Y_BIG - 20 + (i // 2) * 90
        on = lt >= t and (i + 1 >= len(ts) or lt < ts[i + 1])
        kh(img, lt, t + 0.15, lab, y, 50, x=x, col=(255, 214, 120) if on else WARM_WHITE,
           glow=0.9 if on else 0.3, gcol=GOLD, weight="Regular", out_t=t1 - 0.4)
    kh(img, lt, t1, "ទាំងអស់ក្នុងកម្មវិធីតែមួយ", Y_BIG + 30, 68, col=(255, 214, 120), gcol=GOLD, glow=1.3)
    kh(img, lt, 0.3, "ធៀប  ·  ភ្ញៀវ  ·  ចំណងដៃ  ·  ចំណាយ", Y_TOP, 46, col=CHAMPAGNE, glow=0.4, weight="Regular")
    img = C.sparks(img, lt, t1, 540, Y_BIG + 30, 28, 1.8, seed=9, spread=0.8)
    return img


def s_cta(img, lt, c):
    lid = "04"
    td = pt(c, lid, "ទាញយក")
    src, s = plate(str(CTA))
    z = 1.0 + 0.05 * ease_io(min(1.0, lt / c["dur"]))
    big = src.resize((round(src.width * z), round(src.height * z)), Image.BICUBIC)
    ox, oy = (big.width - W) * 0.65, (big.height - H) * 0.4
    frame = big.crop((round(ox), round(oy), round(ox) + W, round(oy) + H)).convert("RGBA")
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
    for y in range(1250, H):                                     # dark floor under the badges
        sd.line((0, y, W, y), fill=(26, 6, 16, int(230 * min(1, (y - 1250) / 230))))
    for y in range(0, 780):                                      # darker sky behind the titles (contrast on pink)
        sd.line((0, y, W, y), fill=(36, 6, 22, int(225 * (1 - y / 780) ** 0.9)))
    img.paste(Image.alpha_composite(frame, shade), (0, 0))
    kh(img, lt, 0.3, "រៀបចំមង្គលការ", Y_TOP + 10, 64, out_t=td - 0.3)
    kh(img, lt, 0.6, "លែងស្មុគស្មាញ", Y_TOP + 110, 78, col=(255, 214, 120), gcol=GOLD, out_t=td - 0.3)
    kh(img, lt, td - 0.1, "ទាញយកឥឡូវនេះ", Y_TOP + 10, 60, col=CHAMPAGNE, glow=0.5, weight="Regular")
    k = ease_io(seg(lt, td, td + 1.0))
    if k > 0:
        blur_in(img, title("iInvited", 120, WARM_WHITE, "SemiBold", 0.02, 1.0, PINK_GLOW), 610, Y_TOP + 130, k, 22, 20)
        put(img, R.logo(130), 330, Y_TOP + 130, 1.0, ease_slow(seg(lt, td - 0.2, td + 0.8)))
    for i, (bd, x) in enumerate(zip(R.badges(), (360, 720))):    # side by side, above the FB bottom bar
        kb = ease_slow(seg(lt, td + 0.3 + i * 0.2, td + 1.2 + i * 0.2))
        put(img, bd.convert("RGBA").resize((320, int(320 * bd.height / bd.width))), x, 1420, 1.0, kb, 8 * (1 - kb))
    kh(img, lt, td + 0.9, f"{contact.PHONE_LABEL_KH}  {contact.PHONE}", 1530, 36, col=WARM_WHITE, glow=0.3, weight="Regular")
    img = C.sparks(img, lt, td, 610, Y_TOP + 130, 30, 2.0, seed=21, spread=0.8)
    return img


SCENES = {"wedding": s_wedding, "plan": s_plan, "budget": s_budget, "allinone": s_allinone, "cta": s_cta}
