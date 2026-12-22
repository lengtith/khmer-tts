"""iInvited security ad: scenes.  9:16 only, motion style 7 `sync`, Maly `ads` voice, no subtitles, no music.

Facts (e-invitation session, 2026-12-21, origin/main): per-guest personal link + QR (PNG with the iInvited logo);
reset a guest's link -> old link + QR stop working; invitation code random (unguessable), noindex (not on search);
link preview in Telegram/Facebook carries og:site_name "iInvited"; owner notified "<guest> read the invitation"
(personal links, first open, bundled) and RSVP "<guest> is attending". NOT true -> never shown: passwords/PIN,
expiring links, private photo storage, check-in, AI.  The web-app domain is never shown: "/i/" only.

Screens come from the e-invitation recordings (CLIPS, rec/secure/) and fall back to a labelled placeholder until they
arrive (never fake iInvited UI). Drawn graphics are generic icons only (shield, padlock, eyes, search box, code chips).
"""
import functools, json, math, os, pathlib, random, subprocess, sys

os.environ.pop("HORIZONTAL", None)                       # 9:16 only (user 2026-12-21)
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "sync"), str(ROOT)]
import sync_theme as T  # noqa: E402
from sync_theme import put, seg, ease_io, ease_out, PINK, INK, WHITE, MUTED  # noqa: E402

W, H, FPS = 1080, 1920, 30
LINES = json.loads((D / "script.json").read_text())
TITLE_Y = 500                                            # below the gold kbach ornament (FB safe 230..1580)
TITLE_Y_END = 330
RED = (214, 48, 64)
PINK_L = (255, 150, 200)                                 # accent titles on the dark backgrounds
RED_L = (255, 120, 130)
GREEN = (40, 170, 110)

REC = pathlib.Path(os.environ.get("SEC_REC", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/secure"))
CACHE = D / "out" / "clips"
# key -> (folder, file, t0, t1, speed, blur boxes (screen fractions)); times set once the recordings arrive
CLIPS = {
    "guest_qr": (REC, "sec01_guest_qr.mp4", 15.5, 21.9, 1.0, [(0.03, 0.475, 0.97, 0.512)]),  # send sheet + QR; dev link row blurred
    "scan_open": (REC.parent / "promo", "p00_hero.mov", 4.0, 12.9, 2.6, []),  # invitation opens: green Khmer curtain -> Angkor
    # (was sec02 = maroon "SN" Nosantra: burned, user 2026-12-21; see iinvited_lib/TEMPLATES_USED.md)
    "reply_form": (REC, "sec04_notifications.mp4", 0.0, 3.5, 0.5, []),  # guest reply form, her name prefilled
    "only_guests": (REC, "sec01_guest_qr.mp4", 0.0, 2.0, 0.4, []),     # Guests tab: "Who can reply: Only my guests"
    "notify": (REC, "sec04_notifications.mp4", 41.0, 54.0, 1.0, [(0.0, 0.335, 1.0, 1.0)]),  # in-app list: top 2 rows only
    # (row 3 = "QA Test Partner made 5 changes", rows below = other invitations -> blurred)
    "preview": (REC, "sec05_preview.png", 0.0, 0.0, 1.0, []),           # real chat link preview (og:site_name iInvited)
}
VF = {"scan_open": "crop=iw:ih*0.97:0:ih*0.03", "reply_form": "crop=iw:ih*0.88:0:ih*0.12"}           # drop the browser bar (dev domain) + store banner
PLACEHOLDER = {"guest_qr": "GUEST QR  (sec01)", "scan_open": "GUEST LINK  (sec02)", "reply_form": "REPLY FORM  (sec04)", "only_guests": "ONLY MY GUESTS  (sec01)",
               "notify": "NOTIFICATIONS  (sec04)", "preview": "CHAT PREVIEW  (sec05)"}

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["សុវត្ថិភាពត្រឹមត្រូវ", "វេបឥតគិតថ្លៃ", "នរណាក៏អាចបើកមើលបាន", "ជាមួយ"],
    "01": ["ឃ្យូអរ កូដ", "លីងផ្ទាល់ខ្លួន", "ឈ្មោះរបស់គាត់", "អាចកំណត់", "ភ្ញៀវដែលអ្នកអញ្ជើញ"],
    "02": ["កូដចៃដន្យ", "ទាយត្រូវ", "ហ្គូហ្គល", "តេឡេក្រាម", "រូបភាពស្អាតៗ"],
    "03": ["បើកអានសំបុត្រ", "ឆ្លើយតប", "ការជូនដំណឹង", "ភ្ញៀវណាខ្លះបានអាន", "មកចូលរួម"],
    "04": ["ស្អាត និងមានសុវត្ថិភាព", "ទាញយក", "អែបស្ទអ័រ", "ផ្លេ ស្ទអ័រ"],
}
TITLES = {
    "hook_a": "សំបុត្ររបស់អ្នក មានសុវត្ថិភាពទេ?",
    "hook_b": "នរណាក៏អាចបើកមើលបាន?",
    "hook_c": "សុវត្ថិភាពជាមួយ iInvited",
    "qr": "QR Code ផ្ទាល់ខ្លួន",
    "qr_pills": ["QR Code", "លីងផ្ទាល់ខ្លួន"],
    "qr_name": "ឈ្មោះភ្ញៀវ បង្ហាញស្រាប់",
    "qr_only": "តែភ្ញៀវដែលអ្នកអញ្ជើញ",
    "link": "លីងសុវត្ថិភាព",
    "link_rand": "កូដចៃដន្យ ទាយមិនត្រូវ",
    "link_search": "មិនបង្ហាញលើ Google",
    "link_preview": "រូបភាពស្អាត ពេលផ្ញើ",
    "read": "ដឹងថាអ្នកណាបានអាន",
    "read_pills": ["បានអាន", "នឹងមកចូលរួម"],
    "cta_a": "ស្អាត និងមានសុវត្ថិភាព",
    "cta_b": "ទាញយកកម្មវិធីថ្ងៃនេះ",
    "url": "iinvited.io",
}


def phrase_t(lid, phrase, vo):
    """Seconds after VO start where `phrase` is spoken (by character position)."""
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    i = txt.find(phrase.replace(" ", ""))
    return max(0.0, i / max(1, len(txt)) * vo) if i >= 0 else 0.0


def pt(c, lid, phrase):
    assert phrase in CUES[lid], (lid, phrase)
    return c["vs"] + phrase_t(lid, phrase, c["vo"])


# ---------------------------------------------------------------- footage
def _blur(im, boxes):
    W_, H_ = im.size
    for b in boxes:
        x0, y0, x1, y1 = int(b[0] * W_), int(b[1] * H_), int(b[2] * W_), int(b[3] * H_)
        im.paste(im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(16)), (x0, y0))
    return im


def have(key):
    folder, f, *_ = CLIPS[key]
    return (folder / f).exists()


def ensure_clips():
    for k, (folder, f, t0, t1, sp, boxes) in CLIPS.items():
        d = CACHE / k
        if (d.exists() and any(d.iterdir())) or not (folder / f).exists(): continue
        d.mkdir(parents=True, exist_ok=True)
        if f.endswith(".png"):
            _blur(Image.open(folder / f).convert("RGB"), boxes).save(d / "0001.jpg", quality=92); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(folder / f), "-vf",
                        ",".join(x for x in (VF.get(k, ""), f"setpts=PTS/{sp},fps={FPS},scale=560:-2:flags=lanczos") if x),
                        "-q:v", "3", str(d / "%04d.jpg")], check=True)
        if boxes:
            for p in sorted(d.glob("*.jpg")): _blur(Image.open(p).convert("RGB"), boxes).save(p, quality=92)


@functools.lru_cache(maxsize=None)
def _frames(key): return sorted((CACHE / key).glob("*.jpg"))


@functools.lru_cache(maxsize=64)
def _load(p): return Image.open(p).convert("RGB")


def screen(key, t, size=None):
    fr = _frames(key)
    if not fr: return T.placeholder(size or PH_SCR, PLACEHOLDER[key])
    return _load(fr[max(0, min(len(fr) - 1, int(t * FPS)))])


PH_SCR = (560, 1213)

# ---------------------------------------------------------------- backgrounds: NEW for this ad (fal kling3, 2026-12-21)
# never the web ad's backgrounds (user: all ads would look the same). 10 s clips, 24 fps, ping-pong looped.
BG = {"threat": D / "assets/ai/bg_threat_t1.mp4", "secure": D / "assets/ai/bg_secure_t1.mp4",
      "end": D / "assets/ai/bg_end_t1.mp4"}            # bg_secure_t2 rejected: fake Chinese text appears near its end
BG_FPS = 24


def ensure_bgs():
    for k, f in BG.items():
        d = CACHE / f"bg_{k}"
        if (d.exists() and any(d.iterdir())) or not f.exists(): continue
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"scale={W}:{H}:flags=lanczos", "-q:v", "3",
                        str(d / "%04d.jpg")], check=True)


def bg_frame(key, t, slow=0.8):
    """Background clip `key` at time t (played at `slow` speed, ping-pong so a long scene never jumps)."""
    fr = _frames(f"bg_{key}")
    if not fr: return Image.new("RGBA", (W, H), {"threat": (34, 26, 40), "secure": (90, 20, 80), "end": (220, 130, 110)}[key] + (255,))
    n = len(fr); i = int(t * slow * BG_FPS) % (2 * n - 2); i = i if i < n else 2 * n - 2 - i
    return _load(fr[i]).convert("RGBA")


def background(scene, lt, c, gt=0.0):
    if scene == "hook":
        t_fix = pt(c, "00", "ជាមួយ"); k = ease_io(seg(lt, t_fix, t_fix + 0.8))
        a = bg_frame("threat", lt)
        return a if k <= 0 else Image.blend(a, bg_frame("secure", lt), k)
    if scene == "cta": return bg_frame("end", lt, slow=1.0)
    return bg_frame("secure", gt)                                   # one continuous clip across the feature scenes


def shadow_text(txt, size, fill=WHITE, weight="SemiBold"):
    t = T.text(txt, size, fill, weight); sh = T.text(txt, size, (120, 30, 70), weight)
    out = Image.new("RGBA", (t.width + 20, t.height + 20), (0, 0, 0, 0))
    sh.putalpha(sh.getchannel("A").point(lambda v: int(v * 0.6)))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (10, 14)); out.alpha_composite(t, (10, 10))
    return out


# ---------------------------------------------------------------- the user's transparent 3D assets (temp/Digital security identity)
ASSET3D = {k: D / "assets/3d" / f"{k}.png" for k in ("lock_pink", "shield_pink", "shield_cracked", "qr_scan_frame", "lock_open_red")}


@functools.lru_cache(maxsize=32)
def a3d(name, w):
    im = Image.open(ASSET3D[name]).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def float_put(img, name, w, x, y, lt, k=1.0, t0=0.0, tilt=3.0, bob=10.0):
    """3D asset with a soft float (bob + slight tilt) and pop-in scale k."""
    if k <= 0.01: return
    im = a3d(name, w)
    ang = tilt * math.sin((lt - t0) * 1.6)
    if abs(ang) > 0.2: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    put(img, im, x, y + bob * math.sin((lt - t0) * 2.1), alpha=min(1, k), scale=0.6 + 0.4 * k)


# ---------------------------------------------------------------- generic icons (drawn at 3x, downsampled)
def _ss(size, draw):
    im = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), size * 3)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(maxsize=16)
def shield(size, ok=True, broken=False):
    """Shield badge: pink with a white tick (iInvited) or grey and cracked (unprotected)."""
    def dr(d, s):
        col = PINK if ok else (176, 168, 176)
        pts = [(s * .5, s * .04), (s * .9, s * .18), (s * .86, s * .56), (s * .5, s * .96), (s * .14, s * .56), (s * .1, s * .18)]
        d.polygon(pts, fill=col + (255,))
        d.polygon([(x * .86 + s * .07, y * .86 + s * .06) for x, y in pts], outline=(255, 255, 255, 200), width=int(s * .025))
        if ok:
            d.line([(s * .32, s * .5), (s * .45, s * .63), (s * .7, s * .36)], fill=WHITE + (255,), width=int(s * .08), joint="curve")
        if broken:
            d.line([(s * .52, s * .08), (s * .44, s * .36), (s * .58, s * .5), (s * .47, s * .9)], fill=(250, 246, 248, 255), width=int(s * .05))
    return _ss(size, dr)


@functools.lru_cache(maxsize=16)
def padlock(size, open_=True, col=RED):
    def dr(d, s):
        bw = s * .62; x0 = (s - bw) / 2; y0 = s * .44
        sx = x0 + bw * .2 + (s * .16 if open_ else 0); sy = s * .1 - (s * .08 if open_ else 0)
        d.arc((sx, sy, sx + bw * .6, sy + s * .62), 180, 360, fill=col + (255,), width=int(s * .09))
        d.line([(sx + s * .045, sy + s * .31), (sx + s * .045, y0 + s * .04)], fill=col + (255,), width=int(s * .09))
        if not open_:
            d.line([(sx + bw * .6 - s * .045, sy + s * .31), (sx + bw * .6 - s * .045, y0 + s * .04)], fill=col + (255,), width=int(s * .09))
        d.rounded_rectangle((x0, y0, x0 + bw, s * .94), int(s * .08), fill=col + (255,))
        d.ellipse((s * .45, s * .6, s * .55, s * .7), fill=WHITE + (255,)); d.rectangle((s * .48, s * .66, s * .52, s * .8), fill=WHITE + (255,))
    return _ss(size, dr)


@functools.lru_cache(maxsize=8)
def eye(size):
    def dr(d, s):
        d.ellipse((0, 0, s - 1, s - 1), fill=WHITE + (255,), outline=(232, 200, 214, 255), width=int(s * .04))
        d.chord((s * .14, s * .3, s * .86, s * .7), 0, 360, fill=(70, 66, 84, 255))
        d.ellipse((s * .38, s * .36, s * .62, s * .64), fill=WHITE + (255,)); d.ellipse((s * .44, s * .42, s * .56, s * .58), fill=(70, 66, 84, 255))
    return _ss(size, dr)


@functools.lru_cache(maxsize=4)
def generic_invite(size):
    """Plain, unbranded invitation page (the 'other invitation' in the hook): grey blocks, no logo, no real UI."""
    w, h = size; im = Image.new("RGB", (w, h), (246, 244, 246)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, int(h * .07)), fill=(226, 224, 230))
    d.rounded_rectangle((int(w * .2), int(h * .02), int(w * .8), int(h * .05)), 12, fill=(250, 250, 252))
    d.rounded_rectangle((int(w * .1), int(h * .12), int(w * .9), int(h * .5)), 24, fill=(222, 218, 226))
    for j, (a, b) in enumerate([(.2, .8), (.3, .7), (.15, .85), (.25, .75)]):
        y = int(h * (.56 + j * .06)); d.rounded_rectangle((int(w * a), y, int(w * b), y + 22), 11, fill=(214, 210, 218))
    return im


def code_chip(txt, size=60):
    """Monospace-ish link chip  /i/xxxxxxxx  (generic: no domain shown)."""
    t = T.text(txt, size, INK, "Bold")
    out = Image.new("RGBA", (t.width + 70, t.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), out.height // 2, fill=(255, 255, 255, 240),
                                          outline=PINK + (255,), width=4)
    out.alpha_composite(t, (35, 20)); return out


@functools.lru_cache(maxsize=2)
def search_box(w=760):
    h = 110; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 245), outline=(220, 200, 210, 255), width=3)
    d.ellipse((38, 30, 82, 74), outline=MUTED + (255,), width=6); d.line([(76, 70), (96, 90)], fill=MUTED + (255,), width=7)
    im.alpha_composite(T.text("…/i/ ••••••••", 40, MUTED), (120, 26)); return im


# ---------------------------------------------------------------- building blocks
def _title(img, txt, lt, t0, y=TITLE_Y, size=74, col=WHITE, t_out=None):
    """Titles sit on dark video backgrounds: white (or light accent) with a soft shadow."""
    k = ease_out(seg(lt, t0, t0 + 0.5))
    if t_out is not None: k *= 1 - ease_io(seg(lt, t_out, t_out + 0.35))
    if k <= 0.01: return
    for j, ln in enumerate(T.wrap(txt, size, 960)):
        put(img, shadow_text(ln, size, fill=col), W / 2, y + j * size * 1.35 + 24 * (1 - k), alpha=k)


def _phone(img, scr, cx=540, cy=1115, w=380, a=1.0):
    return T.place(img, T.phone(scr, int(w)), cx, cy, 1.0, a)


def zoom_card(scr, box, w=920):
    """Magnified, rounded crop of the REAL screen (box = screen fractions) so small UI text is readable."""
    x0, y0, x1, y1 = (int(b * d) for b, d in zip(box, (scr.width, scr.height, scr.width, scr.height)))
    im = scr.crop((x0, y0, x1, y1)); h = int(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 56, fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS))
    pad = 30; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (20, 0, 20, 0)); mk = Image.new("L", out.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((pad, pad + 12, pad + w, pad + h + 12), 28, fill=120); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(sh); out.alpha_composite(im, (pad, pad))
    ImageDraw.Draw(out).rounded_rectangle((pad, pad, pad + w - 1, pad + h - 1), 28, outline=PINK_L + (255,), width=4)
    return out


def _pop(img, im, x, y, lt, t0, t_out=None, s0=0.6):
    k = ease_out(seg(lt, t0, t0 + 0.35))
    if t_out is not None: k *= 1 - ease_io(seg(lt, t_out, t_out + 0.3))
    if k > 0.01: put(img, im, x, y, alpha=k, scale=s0 + (1 - s0) * k)


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    t_free, t_any, t_fix = pt(c, "00", "វេបឥតគិតថ្លៃ"), pt(c, "00", "នរណាក៏អាចបើកមើលបាន"), pt(c, "00", "ជាមួយ")
    k = ease_io(seg(lt, t_fix, t_fix + 0.6))                               # generic page -> real iInvited invitation
    scr = generic_invite(PH_SCR) if k < 0.5 else screen("scan_open", (lt - t_fix) * 0.8)
    r = _phone(img, scr)
    _title(img, TITLES["hook_a"], lt, -1.0, t_out=t_any - 0.3)             # on screen from frame 0 (no pop-in)
    _title(img, TITLES["hook_b"], lt, t_any, t_out=t_fix - 0.15)
    _title(img, TITLES["hook_c"], lt, t_fix + 0.15, col=PINK_L)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    if k < 1:                                                              # unprotected: grey cracked shield + open padlock
        a = 1 - k
        kb = ease_out(seg(lt, t_free - 0.2, t_free + 0.3))
        shake = 6 * math.sin(lt * 40) * (1 - seg(lt, t_free, t_free + 0.6))
        float_put(img, "shield_cracked", 300, cx + shake, cy - 40, lt, kb * a, t0=t_free)
        kp = ease_out(seg(lt, t_free + 0.4, t_free + 0.8))
        float_put(img, "lock_open_red", 190, r[2] + 20, r[1] + 110, lt, kp * a, t0=t_free, tilt=6)
        for j, (dx, dy) in enumerate([(-300, -260), (300, -120), (-320, 160), (310, 300)]):   # strangers looking in
            t0 = t_any + j * 0.22; ke = ease_out(seg(lt, t0, t0 + 0.3))
            if ke > 0.01: put(img, eye(96), cx + dx, cy + dy + 6 * math.sin(lt * 3 + j), alpha=ke * a, scale=0.6 + 0.4 * ke)
    if k > 0:
        ks = ease_out(seg(lt, t_fix + 0.1, t_fix + 0.55)) * (1 - ease_io(seg(lt, t_fix + 1.8, t_fix + 2.4)))
        float_put(img, "shield_pink", 340, cx, cy - 30, lt, ks, t0=t_fix)
        float_put(img, "lock_pink", 190, r[2] + 20, r[1] + 110, lt, ease_out(seg(lt, t_fix + 0.3, t_fix + 0.7)), t0=t_fix, tilt=4)
    return img


QR_PILL_Y = 625                                          # under the title, clear of the gold kbach


def s_qr(img, lt, c):
    t_qr, t_link, t_name, t_set, t_only = (pt(c, "01", p) for p in CUES["01"])
    if lt < t_name - 0.3: scr = screen("guest_qr", lt)
    elif lt < t_set - 0.2: scr = screen("guest_qr", lt)               # the SN-styled form shows only as the zoom card
    else: scr = screen("only_guests", lt - t_set + 0.2)
    r = _phone(img, scr)
    cx = (r[0] + r[2]) / 2
    _title(img, TITLES["qr"], lt, 0.2, t_out=t_name - 0.3)
    _title(img, TITLES["qr_name"], lt, t_name - 0.15, col=PINK_L, t_out=t_set - 0.3)
    _title(img, TITLES["qr_only"], lt, t_set - 0.15, col=PINK_L)
    for j, (word, t0) in enumerate(zip(TITLES["qr_pills"], (t_qr, t_link))):
        _pop(img, T.pill(word, 44), W / 2 + (j - 0.5) * 380, QR_PILL_Y, lt, t0, t_out=t_name - 0.3)
    ksc = ease_out(seg(lt, t_qr - 0.1, t_qr + 0.3)) * (1 - ease_io(seg(lt, t_name - 0.6, t_name - 0.3)))   # scan frame over the QR
    if ksc > 0.01:
        qy = r[1] + (r[3] - r[1]) * 0.83                              # the QR sits low in the send sheet (sec01)
        put(img, a3d("qr_scan_frame", 330), cx, qy, alpha=ksc)
        ly = qy + 75 * math.sin((lt - t_qr) * 2.4)                     # laser sweep
        put(img, Image.new("RGBA", (220, 6), PINK_L + (230,)).filter(ImageFilter.GaussianBlur(2)), cx, ly, alpha=ksc)
    if t_name - 0.3 <= lt < t_set - 0.2:                               # ring on the prefilled name field
        _pop(img, zoom_card(screen("reply_form", lt - t_name + 0.3), NAME_BOX, w=760), W / 2, 1480, lt, t_name + 0.1, t_out=t_set - 0.35, s0=0.85)
    if lt >= t_set - 0.2:                                              # ring on "Only my guests" + pink lock
        T.ring(img, cx, r[1] + (r[3] - r[1]) * ONLY_Y, seg(lt, t_only - 0.2, t_only + 0.7), r=130)
        float_put(img, "lock_pink", 190, r[2] + 20, r[1] + 110, lt, ease_out(seg(lt, t_only, t_only + 0.35)), t0=t_only, tilt=4)
        _pop(img, zoom_card(screen("only_guests", lt - t_set + 0.2), ONLY_BOX, w=820), W / 2, 1490, lt, t_set + 0.2, s0=0.85)
    return img


NAME_Y, ONLY_Y = 0.28, 0.37                              # screen fractions: prefilled name field (sec04), "Only my guests" (sec01)
NOTE_Y = 0.25                                            # the two real notifications (sec04 list)
PREVIEW_BOX = (0.15, 0.32, 0.94, 0.63)                  # zoom crop: Telegram preview card ("iInvited" + picture card; names blurred)
NOTE_BOX = (0.0, 0.17, 1.0, 0.335)
ONLY_BOX = (0.02, 0.17, 0.98, 0.425)                     # zoom crop: "Who can reply" card with "Only my guests" on                       # zoom crop: exactly the two rows (row 3 = QA Test Partner: never)
NAME_BOX = (0.03, 0.20, 0.97, 0.405)                      # zoom crop: "Your name: វណ្ណា ខៀវ" + Going (reply form, browser bar cropped)


def _rand_code(lt, settle):
    rnd = random.Random(int(lt * 12) if lt < settle else 7)
    return "".join(rnd.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8))


def s_link(img, lt, c):
    t_rand, t_guess, t_goog, t_tg = pt(c, "02", "កូដចៃដន្យ"), pt(c, "02", "ទាយត្រូវ"), pt(c, "02", "ហ្គូហ្គល"), pt(c, "02", "តេឡេក្រាម")
    _title(img, TITLES["link"], lt, 0.2, t_out=t_tg - 0.3)
    _title(img, TITLES["link_preview"], lt, t_tg, col=PINK_L)
    k_out = 1 - ease_io(seg(lt, t_tg - 0.4, t_tg))
    if k_out > 0.01:
        k = ease_out(seg(lt, t_rand - 0.1, t_rand + 0.3))
        put(img, code_chip("/i/" + _rand_code(lt, t_guess + 0.3)), W / 2, 900, alpha=k * k_out, scale=0.85 + 0.15 * k)
        _pop(img, T.pill(TITLES["link_rand"], 44), W / 2, 1040, lt, t_guess, t_out=t_tg - 0.4)
        kg = ease_out(seg(lt, t_goog - 0.2, t_goog + 0.3))
        if kg > 0.01:
            put(img, search_box(), W / 2, 1260, alpha=kg * k_out)
            put(img, T.pill(TITLES["link_search"], 42, WHITE, RED, outline=RED), W / 2, 1400, alpha=kg * k_out)
    kp = ease_out(seg(lt, t_tg - 0.2, t_tg + 0.4))
    if kp > 0.01:
        _phone(img, screen("preview", 0), cy=1115 + 80 * (1 - kp), a=kp)
        _pop(img, zoom_card(screen("preview", 0), PREVIEW_BOX, w=760), W / 2, 1230, lt, t_tg + 0.4, s0=0.85)   # stays above FB bottom bar (1580)
    return img


def s_read(img, lt, c):
    t_open, t_rsvp, t_note, t_who, t_come = (pt(c, "03", p) for p in CUES["03"])
    r = _phone(img, screen("notify", lt))
    _title(img, TITLES["read"], lt, 0.2)
    for j, (word, t0, col) in enumerate(zip(TITLES["read_pills"], (t_who, t_come), (PINK, GREEN))):
        _pop(img, T.pill(word, 44, col), W / 2 + (j - 0.5) * 380, QR_PILL_Y, lt, t0)
    T.ring(img, (r[0] + r[2]) / 2, r[1] + (r[3] - r[1]) * NOTE_Y, seg(lt, t_note, t_note + 0.9), r=150)
    _pop(img, zoom_card(screen("notify", lt), NOTE_BOX), W / 2, 1480, lt, t_note - 0.1, s0=0.85)
    return img


def s_cta(img, lt, c):
    _title_sh = lambda txt, t0, y, size=74, weight="SemiBold": (
        put(img, shadow_text(txt, size, weight=weight), W / 2, y + 24 * (1 - ease_out(seg(lt, t0, t0 + 0.5))),
            alpha=ease_out(seg(lt, t0, t0 + 0.5))) if seg(lt, t0, t0 + 0.5) > 0 else None)
    float_put(img, "shield_pink", 400, W / 2, 880, lt, ease_out(seg(lt, 0.2, 0.7)), tilt=2.5, bob=12)
    _title_sh(TITLES["cta_a"], pt(c, "04", "ស្អាត និងមានសុវត្ថិភាព") - 0.2, TITLE_Y_END)
    _title_sh(TITLES["cta_b"], pt(c, "04", "ទាញយក") - 0.2, TITLE_Y_END + 110, size=66)
    _title_sh(TITLES["url"], pt(c, "04", "ទាញយក"), 1455, weight="Bold")
    for j, (b, ph_) in enumerate(zip(store_badges(), ("អែបស្ទអ័រ", "ផ្លេ ស្ទអ័រ"))):
        t0 = pt(c, "04", ph_); kk = ease_out(seg(lt, t0 - 0.15, t0 + 0.3))
        if kk > 0.01: put(img, b, W / 2 + (j - 0.5) * 330, 1560, alpha=kk, scale=0.86 + 0.04 * kk)
    return img


@functools.lru_cache(maxsize=1)
def store_badges():
    sys.path.insert(0, str(ROOT / "iinvited_lib"))
    import render_lib as RL
    return [b.resize((300, int(b.height * 300 / b.width)), Image.LANCZOS) for b in RL.badges()]


@functools.lru_cache(maxsize=4)
def logo(size):
    return Image.open(ROOT / "iinvited_lib" / "assets" / "logo.png").convert("RGBA").resize((size, size), Image.LANCZOS)


SCENES = {"hook": s_hook, "qr": s_qr, "link": s_link, "read": s_read, "cta": s_cta}
