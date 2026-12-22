"""iInvited Web + live-sync ad: scenes.  9:16 only, motion style 7 `sync`, jukeleang_ref voice, no subtitles, no music.
Spec: docs/superpowers/specs/2026-12-21-iinvited-web-sync-ad-design.md.  render_web.py wires these into the engine.

Devices glide between per-scene layouts (layout()); screens come from real recordings (CLIPS) and fall back to a
labelled placeholder until the e-invitation session delivers them (never fake UI).
"""
import functools, json, os, pathlib, subprocess, sys

os.environ.pop("HORIZONTAL", None)                       # 9:16 only (user 2026-12-21)
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "sync"), str(ROOT)]
import sync_theme as T  # noqa: E402
from sync_theme import put, seg, ease_io, ease_out, PINK, INK, WHITE, MUTED  # noqa: E402

W, H, FPS = 1080, 1920, 30
LINES = json.loads((D / "script.json").read_text())
TITLE_Y = 500                                            # below the gold kbach ornament of bg_khmer_frame (FB safe 230..1580)
TITLE_Y_END = 330                                        # end card on the sunset (no ornament)

REC_WEB = pathlib.Path(os.environ.get("WEB_REC", pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/websync"))
REC_PROMO = pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec/promo"
CACHE = D / "out" / "clips"
# s1 (2026-12-21, e-invitation session, QA account, both files start together, offset ~0 s): real edits used as beats
S1_FROM, S1_TO = 36.0, 92.0
S1_W2P = (40.6, 42.2)                  # web: page background brown -> deep red; appears on the phone at 42.2 s
S1_P2W = (77.0, 78.1)                  # phone: bride name លក្ខណា -> white; appears on the web at 78.1 s
# key -> (folder, file, t0, t1, speed, blur boxes (screen fractions)).  websync = localhost:3000 recordings (address
# bar hidden; any localhost text / amounts / QA names get a box once the files are in).
CLIPS = {
    "phone_edit": (REC_PROMO, "p03c_style.mov", 10.0, 19.5, 1.6, []),   # released phone app: text grows, colour -> gold
    "phone_pay": (REC_PROMO, "p05_pay.mov", 2.0, 8.0, 1.0, [(0.25, 0.715, 0.75, 0.775)]),  # released app: Publish -> pay sheet (dev price blurred)
    "web_edit": (REC_WEB, "w1_web_editor.mp4", 0.0, 28.0, 2.0, []),     # pages Announcement > Date & Time > ... > Cover
    "web_preview": (REC_WEB, "w1_web_editor.mp4", 30.0, 52.0, 1.0, []), # Preview turning the pages (stand-in: no KHQR recording)
    "sync_web": (REC_WEB, "s1_web.mp4", S1_FROM, S1_TO, 1.0, []),
    "sync_phone": (REC_WEB, "s1_phone.mp4", S1_FROM, S1_TO, 1.0, []),
}
VF = {"sync_phone": "crop=iw:ih-100:0:100"}                 # drop the Android status bar (time / icons)
PLACEHOLDER = {"phone_pay": "PAY SHEET", "web_edit": "WEB EDITOR  (w1)", "web_preview": "WEB PREVIEW (w1)", "sync_web": "SYNC: WEB  (s1)",
               "sync_phone": "SYNC: PHONE (s1)", "phone_edit": "PHONE"}

# every Khmer phrase a scene times something on (the test asserts each one is in its line's VO)
CUES = {
    "00": ["ស្គ្រីនតូច", "ពិបាកបង់ប្រាក់", "អែបស្ទអ័រ", "ដើម្បីដោះស្រាយ", "មុខងារថ្មី"],
    "01": ["អេក្រង់ធំ", "អក្សរ", "រូបភាព", "តន្ត្រី", "អេវហ្វេក", "ចលនា", "ស្អាត", "សាមញ្ញ", "ងាយប្រើ", "ដោយខ្លួនឯង"],
    "02": ["បង់ប្រាក់លើវេប", "អេប៊ីអេ"],
    "03": ["កែលើកុំព្យូទ័រ", "កែលើទូរស័ព្ទ", "បច្ចេកវិទ្យាទំនើប", "ផលិតដោយកូនខ្មែរ"],
    "04": ["ទាំងលើវេប", "ទាញយក", "អែបស្ទអ័រ", "ផ្លេ ស្ទអ័រ"],
}
# on-screen titles (Khmer; English only for product names)
TITLES = {
    "before_a": "អេក្រង់តូច ពិបាកកែ?",
    "before_p": "ពិបាកបង់ប្រាក់?",
    "before_b": "ឥឡូវ មានលើកុំព្យូទ័រ",
    "web": "រចនាលើអេក្រង់ធំ",
    "pills": ["ស្អាត", "សាមញ្ញ", "ងាយប្រើ"],
    "tools": ["អក្សរ", "រូបភាព", "តន្ត្រី", "បែបផែន", "ចលនា"],
    "start": "ចាប់ផ្តើមបានភ្លាមៗ",
    "khqr": "បង់ប្រាក់ងាយៗលើវេប",
    "sync_a": "កែម្ខាង  ប្តូរទាំងពីរ",
    "sync_b": "បច្ចេកវិទ្យាទំនើប",
    "sync_c": "ផលិតដោយកូនខ្មែរ",
    "cta_a": "ទាំងលើវេប និងទូរស័ព្ទ",
    "cta_b": "ទាញយកកម្មវិធីថ្ងៃនេះ",
    "url": "iinvited.io",
}
LINE = {l["scene"]: l for l in LINES}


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
        width = 1280 if k.startswith(("web", "sync_web")) else 560
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(folder / f), "-vf",
                        ",".join(x for x in (VF.get(k, ""), f"setpts=PTS/{sp},fps={FPS},scale={width}:-2:flags=lanczos") if x), "-q:v", "3", str(d / "%04d.jpg")], check=True)
        if boxes:
            for p in sorted(d.glob("*.jpg")): _blur(Image.open(p).convert("RGB"), boxes).save(p, quality=92)


@functools.lru_cache(maxsize=None)
def _frames(key): return sorted((CACHE / key).glob("*.jpg"))


@functools.lru_cache(maxsize=64)
def _load(p): return Image.open(p).convert("RGB")


def screen(key, t, size):
    """Frame of clip `key` at clip time t (clamped), or the placeholder."""
    fr = _frames(key)
    if not fr: return T.placeholder(size, PLACEHOLDER[key])
    return _load(fr[max(0, min(len(fr) - 1, int(t * FPS)))])


# ---------------------------------------------------------------- backgrounds (user 2026-12-21: their two images)
BG_MAIN = D / "assets" / "bg_khmer_frame.png"           # gold kbach frame + Angkor, light pink centre: scenes 00-03
BG_END = D / "assets" / "bg_angkor_sunset.png"          # Angkor at sunset, pink sky: the couple / download end card


@functools.lru_cache(maxsize=4)
def _bg_img(path, zoom=1.0):
    return T.fit(Image.open(path), (int(W * zoom), int(H * zoom))).convert("RGBA")


def background(scene, lt, c):
    main = _bg_img(BG_MAIN).copy()
    if scene != "cta": return main
    k = ease_io(seg(lt, cta_split(c), cta_split(c) + 0.8))
    if k <= 0: return main
    z = 1.0 + 0.04 * ease_io(seg(lt, cta_split(c), c["dur"]))                # slow push-in on the sunset
    end = _bg_img(BG_END, 1.04); x = int((end.width - W * 1.04 / z) / 2)
    end = end.crop((x, int((end.height - H * 1.04 / z) / 2), x + int(W * 1.04 / z), int((end.height - H * 1.04 / z) / 2) + int(H * 1.04 / z))).resize((W, H), Image.BICUBIC)
    return Image.blend(main, end, k)


def shadow_text(txt, size, fill=WHITE, weight="SemiBold"):
    """White title with a soft dark-rose shadow, readable on the sunset sky / water."""
    t = T.text(txt, size, fill, weight); sh = T.text(txt, size, (120, 30, 70), weight)
    out = Image.new("RGBA", (t.width + 20, t.height + 20), (0, 0, 0, 0))
    m = sh.getchannel("A").point(lambda v: int(v * 0.6)); sh.putalpha(m)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (10, 14)); out.alpha_composite(t, (10, 10))
    return out


# ---------------------------------------------------------------- layouts: name -> (cx, cy, width, alpha)
L_PHONE_SOLO = {"phone": (540, 1100, 430, 1.0), "laptop": (540, 2500, 900, 0.0)}
L_ARRIVE = {"phone": (850, 1390, 270, 1.0), "laptop": (500, 950, 900, 1.0)}
L_WEB = {"phone": (1250, 1390, 270, 0.0), "laptop": (540, 960, 960, 1.0)}
L_SYNC = {"phone": (850, 1430, 290, 1.0), "laptop": (500, 940, 860, 1.0)}
L_CTA = {"phone": (790, 1080, 230, 1.0), "laptop": (500, 880, 740, 1.0)}
GLIDE = 0.9


def _mix(a, b, k):
    return {n: tuple(a[n][j] + (b[n][j] - a[n][j]) * k for j in range(4)) for n in a}


def layout(scene, lt, c):
    """Device layout of `scene` at local time lt; each scene starts where the previous one ended (glides, no pops)."""
    if scene == "before":
        k = ease_io(seg(lt, pt(c, "00", "ដើម្បីដោះស្រាយ") - 0.2, pt(c, "00", "ដើម្បីដោះស្រាយ") + 1.0))
        return _mix(L_PHONE_SOLO, L_ARRIVE, k)
    start, end = {"web": (L_ARRIVE, L_WEB), "khqr": (L_WEB, L_WEB), "sync": (L_WEB, L_SYNC), "cta": (L_SYNC, L_CTA)}[scene]
    return _mix(start, end, ease_io(seg(lt, 0.0, GLIDE)))


# ---------------------------------------------------------------- building blocks
def _title(img, txt, lt, t0, y=TITLE_Y, size=74, col=INK, t_out=None):
    k = ease_out(seg(lt, t0, t0 + 0.5))
    if t_out is not None: k *= 1 - ease_io(seg(lt, t_out, t_out + 0.35))
    if k <= 0.01: return
    lines = T.wrap(txt, size, 960)
    for j, ln in enumerate(lines):
        put(img, T.text(ln, size, col), W / 2, y + j * size * 1.35 + 24 * (1 - k), alpha=k)


def _devices(img, lay, scr_laptop, scr_phone):
    """Draw laptop then phone; returns their on-canvas screen rects (None when hidden)."""
    rects = {}
    cx, cy, w, a = lay["laptop"]
    if a > 0.01 and cy < H + 600:
        rects["laptop"] = T.place(img, T.laptop(scr_laptop, int(w)), cx, cy, 1.0, a)
    cx, cy, w, a = lay["phone"]
    if a > 0.01 and cx < W + 300:
        rects["phone"] = T.place(img, T.phone(scr_phone, int(w)), cx, cy, 1.0, a)
    return rects


def _tag(img, rect, txt, k):
    if rect and k > 0.01: put(img, T.tag(txt), (rect[0] + rect[2]) / 2, rect[1] - 8, alpha=k)


LAP_SCR, PH_SCR = (1280, 800), (560, 1213)


# ---------------------------------------------------------------- scenes
PAY_SHOW = 3.0                                           # phone_pay clip time where the pay sheet is about to slide up
# web editor left toolbar icons (screen fractions of the 1920x1080 recording): Tools, Upload, Music, Effects, Animate
TOOL_ICONS = {"អក្សរ": (0.023, 0.136), "រូបភាព": (0.023, 0.369), "តន្ត្រី": (0.023, 0.448), "បែបផែន": (0.023, 0.527),
              "ចលនា": (0.023, 0.606)}
SAID = {"បែបផែន": "អេវហ្វេក"}                           # on-screen chip -> word Dara says (user 2026-12-21: effect = អេវហ្វេក)
S1_EFFECTS = 56.0                                        # s1_web: Effects panel open, falling petals added at 57.5 s


def s_before(img, lt, c):
    lay = layout("before", lt, c)
    t_pay = pt(c, "00", "ពិបាកបង់ប្រាក់"); t_fix = pt(c, "00", "ដើម្បីដោះស្រាយ")
    ph = screen("phone_pay", PAY_SHOW + (lt - t_pay), PH_SCR) if lt >= t_pay - 0.2 else screen("phone_edit", lt * 0.9, PH_SCR)
    rects = _devices(img, lay, screen("web_edit", 0.0, LAP_SCR), ph)
    _title(img, TITLES["before_a"], lt, -1.0, t_out=t_pay - 0.35)               # on screen from frame 0 (no pop-in)
    _title(img, TITLES["before_p"], lt, t_pay, t_out=t_fix - 0.15)
    _title(img, TITLES["before_b"], lt, t_fix + 0.15, col=PINK)              # hand-over, no empty gap
    _tag(img, rects.get("phone"), "Mobile", 1 - seg(lt, t_fix - 0.3, t_fix))
    _tag(img, rects.get("laptop"), "Web", seg(lt, t_fix + 0.8, t_fix + 1.2))
    return img


def s_web(img, lt, c):
    lay = layout("web", lt, c)
    t_fx = pt(c, "01", "អេវហ្វេក")
    if t_fx - 0.1 <= lt < t_fx + 2.4:                    # the real Effects panel: falling petals being added
        scr = screen("sync_web", S1_EFFECTS + (lt - t_fx) - S1_FROM, LAP_SCR)
    else:
        scr = screen("web_edit", lt, LAP_SCR)
    rects = _devices(img, lay, scr, screen("phone_edit", 9.0, PH_SCR))
    la = rects.get("laptop")
    _title(img, TITLES["web"], lt, 0.2)
    n = len(TITLES["tools"]); xs = [W / 2 + (j - (n - 1) / 2) * 196 for j in range(n)]
    t_out = pt(c, "01", "ស្អាត") - 0.3
    for word, x in zip(TITLES["tools"], xs):
        t0 = pt(c, "01", SAID.get(word, word)); k = ease_out(seg(lt, t0, t0 + 0.3)) * (1 - ease_io(seg(lt, t_out, t_out + 0.3)))
        if k > 0.01: put(img, T.pill(word, 40, WHITE, PINK, outline=PINK), x, 1320 + 24 * (1 - ease_out(seg(lt, t0, t0 + 0.3))), alpha=k)
        if la:
            fx, fy = TOOL_ICONS[word]
            T.ring(img, la[0] + fx * (la[2] - la[0]), la[1] + fy * (la[3] - la[1]), seg(lt, t0, t0 + 0.9), r=34)
    xs3 = (250, 540, 830)
    for word, x in zip(TITLES["pills"], xs3):
        t0 = pt(c, "01", SAID.get(word, word)); k = ease_out(seg(lt, t0, t0 + 0.35))
        if k > 0.01: put(img, T.pill(word, 46), x, 1330 + 30 * (1 - k), alpha=k, scale=0.85 + 0.15 * k)
    t1 = pt(c, "01", "ដោយខ្លួនឯង"); k = ease_out(seg(lt, t1 - 0.2, t1 + 0.3))
    if k > 0.01: put(img, T.pill(TITLES["start"], 44, WHITE, PINK, outline=PINK), W / 2, 1460, alpha=k)
    return img


def s_khqr(img, lt, c):
    lay = layout("khqr", lt, c)
    rects = _devices(img, lay, screen("web_preview", lt, LAP_SCR),   # user 2026-12-21: keep line 02 over the web Preview (no KHQR recording: ABA blocked)
                      screen("phone_edit", 9.0, PH_SCR))
    _title(img, TITLES["khqr"], lt, 0.2)
    t0 = pt(c, "02", "អេប៊ីអេ"); k = ease_out(seg(lt, t0, t0 + 0.4))
    if k > 0.01: put(img, T.pill("ABA KHQR", 50), W / 2, 1440, alpha=k, scale=0.9 + 0.1 * k)
    return img


def sync_beats(c):
    """Local times of the two real edits: web edit lands right after 'កែលើកុំព្យូទ័រ', phone edit after 'កែលើទូរស័ព្ទ'."""
    return pt(c, "03", "កែលើកុំព្យូទ័រ") + 0.2, pt(c, "03", "កែលើទូរស័ព្ទ") + 0.2


def sync_src(c, lt):
    """s1 source time shown at local time lt: first the web edit, then (cut) the phone edit."""
    a, b = sync_beats(c)
    return S1_W2P[0] + (lt - a) if lt < b - 0.4 else S1_P2W[0] + (lt - b)


def pulses(c):
    """(start, duration, direction) of every sync pulse: from the edit to the moment it shows on the other device."""
    a, b = sync_beats(c)
    return [(a, S1_W2P[1] - S1_W2P[0], "w2p"), (b, S1_P2W[1] - S1_P2W[0], "p2w")]


def s_sync(img, lt, c):
    lay = layout("sync", lt, c)
    st = sync_src(c, lt) - S1_FROM
    rects = _devices(img, lay, screen("sync_web", st, LAP_SCR), screen("sync_phone", st, PH_SCR))
    tb = pt(c, "03", "បច្ចេកវិទ្យាទំនើប")
    _title(img, TITLES["sync_a"], lt, 0.3, col=INK, t_out=tb - 0.3)
    _title(img, TITLES["sync_b"], lt, tb, col=INK)
    _title(img, TITLES["sync_c"], lt, pt(c, "03", "ផលិតដោយកូនខ្មែរ"), y=TITLE_Y + 100, col=PINK)
    la, ph = rects.get("laptop"), rects.get("phone")
    if la and ph:
        p0 = (la[0] + (la[2] - la[0]) * 0.42, la[3] + 40)           # under the laptop screen, on the deck edge
        p1 = (ph[0] - 6, ph[1] + (ph[3] - ph[1]) * 0.35)             # phone's left edge
        ka = ease_io(seg(lt, 0.4, 1.0))
        active = [(lt - s) / d for s, d, _ in pulses(c) if 0 <= lt - s <= d]
        dirn = next((dd for s, d, dd in pulses(c) if 0 <= lt - s <= d), "w2p")
        T.link(img, p0, p1, pulse=ease_io(active[0]) if active else None, alpha=ka, reverse=(dirn == "p2w"))
        for s, d, dd in pulses(c):                                   # ring where the change lands
            tgt = ph if dd == "w2p" else la
            T.ring(img, (tgt[0] + tgt[2]) / 2, (tgt[1] + tgt[3]) / 2, seg(lt, s + d - 0.1, s + d + 0.7), r=90)
    _tag(img, la, "Web", 1.0); _tag(img, ph, "Mobile", 1.0)
    return img


COUPLE = D / "out" / "couple_comp"                       # make_couple.py: AI couple (fal kling3 t1) + REAL home screen
COUPLE_CROP = (360, 0, 1420, 1080)                       # source px: both of them, phone in the middle
CARD_W, CARD_CY = 780, 800


def cta_split(c):
    """Local time where the end card turns from 'web + phone' to the couple + download card."""
    return pt(c, "04", "ទាញយក") - 0.35


@functools.lru_cache(maxsize=1)
def _couple_frames(): return sorted(COUPLE.glob("*.jpg"))


@functools.lru_cache(maxsize=8)
def _card_mask(w, h):
    m = Image.new("L", (w * 3, h * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), 48 * 3, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def couple_card(t):
    """Rounded photo card of the couple clip at clip time t (holds the last frame)."""
    fr = _couple_frames()
    w = CARD_W; h = int(w * (COUPLE_CROP[3] - COUPLE_CROP[1]) / (COUPLE_CROP[2] - COUPLE_CROP[0]))
    if not fr: return T.placeholder((w, h), "COUPLE  (make_couple.py)").convert("RGBA")
    im = _load(fr[max(0, min(len(fr) - 1, int(t * 24)))]).crop(COUPLE_CROP).resize((w, h), Image.LANCZOS).convert("RGBA")
    im.putalpha(_card_mask(w, h))
    pad = 40; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    mk = Image.new("L", out.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), 48, fill=90)
    sh = Image.new("RGBA", out.size, (150, 70, 105, 0)); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(sh); out.alpha_composite(im, (pad, pad))
    return out


def s_cta(img, lt, c):
    ts = cta_split(c); kb = ease_io(seg(lt, ts, ts + 0.7))          # 0 = devices, 1 = couple card
    lay = layout("cta", lt, c)
    if kb < 0.99:
        lay = {n: (v[0], v[1] - 220 * kb, v[2], v[3] * (1 - kb)) for n, v in lay.items()}
        rects = _devices(img, lay, screen("sync_web", 99.0, LAP_SCR), screen("sync_phone", 99.0, PH_SCR))
        la, ph = rects.get("laptop"), rects.get("phone")
        if la and ph:
            p0 = (la[0] + (la[2] - la[0]) * 0.42, la[3] + 36); p1 = (ph[0] - 6, ph[1] + (ph[3] - ph[1]) * 0.35)
            T.link(img, p0, p1, pulse=(lt * 0.6) % 1.0, alpha=1.0 - kb)
        _title(img, TITLES["cta_a"], lt, 0.2, y=TITLE_Y, size=68, t_out=ts)
    if kb > 0.01:
        put(img, couple_card((lt - ts) * 0.85), W / 2, CARD_CY + 120 * (1 - kb), alpha=kb, scale=0.94 + 0.06 * kb)
        kt = ease_out(seg(lt, ts + 0.2, ts + 0.7))
        if kt > 0.01: put(img, shadow_text(TITLES["cta_b"], 74), W / 2, TITLE_Y_END + 24 * (1 - kt), alpha=kt)
        ku = ease_out(seg(lt, ts + 0.5, ts + 1.0))
        if ku > 0.01: put(img, shadow_text(TITLES["url"], 74, weight="Bold"), W / 2, 1455 + 16 * (1 - ku), alpha=ku)
        for j, (b, ph_) in enumerate(zip(store_badges(), ("អែបស្ទអ័រ", "ផ្លេ ស្ទអ័រ"))):
            t0 = pt(c, "04", ph_); kk = ease_out(seg(lt, t0 - 0.15, t0 + 0.3))
            if kk > 0.01: put(img, b, W / 2 + (j - 0.5) * 330, 1560, alpha=kk, scale=0.86 + 0.04 * kk)
    return img


@functools.lru_cache(maxsize=1)
def store_badges():
    """App Store + Google Play badges (cut from the real iInvited store screenshot, as in iinvited_lib)."""
    sys.path.insert(0, str(ROOT / "iinvited_lib"))
    import render_lib as RL
    return [b.resize((300, int(b.height * 300 / b.width)), Image.LANCZOS) for b in RL.badges()]


@functools.lru_cache(maxsize=4)
def logo(size):
    return Image.open(ROOT / "iinvited_lib" / "assets" / "logo.png").convert("RGBA").resize((size, size), Image.LANCZOS)


SCENES = {"before": s_before, "web": s_web, "khqr": s_khqr, "sync": s_sync, "cta": s_cta}
