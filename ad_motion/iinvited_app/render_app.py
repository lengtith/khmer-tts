"""iInvited "why install the app" ad: Khmer VO (Maly, ads), motion style 2 `bright`, NO captions, 9:16 + 16:9.

cd ad_motion && ../.venv/bin/python iinvited_app/render_app.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python iinvited_app/render_app.py -> 16:9
  STILLS=1 [ONLY=00,03] [PCTS=0.3,0.8] -> iinvited_app/out/stills_<fmt>/
Real simulator footage plays inside the cartoon phone (QA/DEV account only):
  ~/Documents/Videos/iInvited/app-promo/rec/  (a_animate, c_rsvp, c_rsvp_confirm, d_overview; recorded 2026-12-10)
  iinvited_secure/rec/                        (h_kenor template tour, c_qr send sheet; recorded 2026-12-08)
Reuses iinvited_lib/render_lib (bright helpers, timeline, VO trim, chunked render) via module overrides.
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "iinvited_lib")]
import render_lib as R  # noqa: E402
import contact  # noqa: E402
from render_lib import B, sfx, put, pop, seg, ease_out, ease_io, back, INK, WHITE, GOLD, MINT, SKY, LILAC, ORANGE, PINK  # noqa: E402

HORIZ, W, H, FPS = R.HORIZ, R.W, R.H, R.FPS
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "iinvited_app" / "vo"))
R.END_HOLD = 2.6
R.draw_caption = lambda *a, **k: None                       # user: no captions on this video
OUT_DIR = pathlib.Path.home() / "Documents/Videos/iInvited/ads"
OUT_NAME = "iInvited_WhyApp"
REC_NEW = pathlib.Path.home() / "Documents/Videos/iInvited/app-promo/rec"
REC_OLD = ROOT / "iinvited_secure" / "rec"
CACHE = D / "out" / "clips"
GREEN = (40, 170, 90)

PH, PW = R.PH, R.PW
if HORIZ:
    HEAD = (1330, 190); COL = 1330
else:
    HEAD = (540, 215); COL = 540

# ---------------------------------------------------------------- footage
# key: (file, t0, t1, speed)
CLIPS = {   # guest-side shots: the green/gold "Curtain Green" template (owner's pick, recorded 2026-12-10, QA draft preview)
    "browse": (REC_NEW / "g_intro.mov", 0.6, 4.0, 1.0),                 # intro emblem + "open the invitation" button
    "map": (REC_NEW / "g_map.mov", 2.3, 6.5, 1.0),
    "aba": (REC_NEW / "g_gift.mov", 2.3, 7.0, 1.0),                    # template KHQR card: QR blurred in clip_frame
    "wish": (REC_NEW / "g_wishes.mov", 2.3, 7.6, 1.2),
    "named": (REC_NEW / "g_intro.mov", 15.6, 20.8, 1.0),               # cover with the guest's name pill
    "send": (REC_OLD / "c_qr.mov", 0.3, 5.7, 1.3),
    "animate": (REC_NEW / "g_animate.mov", 0.3, 6.0, 2.2),             # editor: Animate -> Pop -> done
    "animate2": (REC_NEW / "g_intro.mov", 6.8, 16.0, 2.8),             # light reveal -> Angkor -> couple
    "rsvp": (REC_NEW / "c_rsvp.mov", 0.3, 13.3, 4.0),
    "confirm": (REC_NEW / "c_rsvp_confirm.mov", 0.0, 2.9, 1.0),
    "overview": (REC_NEW / "d_overview.mov", 2.2, 9.5, 1.6),
}
NAME_PILL = (0.5, 0.79, 0.40)          # guest-name pill on the cover: x, y (screen fraction), half-width (x PW)
QR_BOX = (0.22, 0.52, 0.78, 0.79)      # gift page QR area (screen fraction) -> blurred


def ensure_clips():
    for k, (f, t0, t1, sp) in CLIPS.items():
        d = CACHE / k
        if d.exists() and any(d.iterdir()): continue
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(f), "-vf",
                        f"setpts=PTS/{sp},fps={FPS},scale=620:-2:flags=lanczos", "-q:v", "3", str(d / "%04d.jpg")], check=True)


@functools.lru_cache(maxsize=None)
def nframes(k): return len(list((CACHE / k).glob("*.jpg")))


@functools.lru_cache(maxsize=48)
def clip_frame(k, i):
    i = int(max(0, min(nframes(k) - 1, i)))
    im = Image.open(CACHE / k / f"{i + 1:04d}.jpg").convert("RGB")
    if k == "aba":                                   # never show a scannable QR in an ad
        from PIL import ImageFilter
        x0, y0, x1, y1 = (int(QR_BOX[0] * im.width), int(QR_BOX[1] * im.height), int(QR_BOX[2] * im.width), int(QR_BOX[3] * im.height))
        im.paste(im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(14)), (x0, y0))
    return im


def clip_dur(k): return nframes(k) / FPS


def phone_at(img, lt, segs, k_in=1.0, dx=0.0, scale=1.0):
    """segs: [(clip key, local start)] played in order; the last one started is shown (freezes on its last frame)."""
    key, st = segs[0]
    for kk, s in segs:
        if lt >= s: key, st = kk, s
    scr = clip_frame(key, (lt - st) * FPS)
    ph = B.phone(scr, PW)
    put(img, ph, PH[0] + dx, PH[1] + R.float_y(lt, 0, 6), scale=scale * (0.85 + 0.15 * k_in), alpha=min(1.0, k_in * 1.5))


def screen_xy(fx, fy):
    """Canvas position of a point given as a fraction of the phone screen."""
    ih = PW * 2622 / 1206
    return PH[0] + (fx - 0.5) * PW, PH[1] + (fy - 0.5) * ih


def pt(c, lid, phrase):
    return c["vs"] + R.phrase_t(lid, phrase, c["vo"])


def head(img, lt, t0, label, fill=PINK, fg=WHITE, icon=None, xy=None, size=None):
    k = pop(lt, t0)
    put(img, B.pill(label, size or (46 if HORIZ else 50), fill, fg, icon), *(xy or HEAD), scale=k, rot=-2 * (1 - k))


def chip(img, lt, t0, label, x, y, fill=WHITE, fg=INK, icon=None, size=38, rot=0):
    k = pop(lt, t0)
    put(img, B.pill(label, size, fill, fg, icon), x, y + R.float_y(lt, int(x + y) % 7, 5), scale=k, rot=rot * k)
    return k


def side_slots(n):
    """Chip positions around the phone (9:16: alternate left/right of the phone; 16:9: grid in the text column)."""
    if HORIZ:
        return [(COL + (-220 if i % 2 == 0 else 220), 360 + (i // 2) * 150) for i in range(n)]
    return [((175 if i % 2 == 0 else 905), 470 + i * 170) for i in range(n)]


# ---------------------------------------------------------------- end-card photo (user's couple-with-phone image)
COUPLE = D / "couple_endcard.png"
PHONE_PT = (815, 460)                                        # the phone in the photo (source pixels)
PHOTO_H = 1150                                              # 9:16: photo fills the top, CTA below


@functools.lru_cache(maxsize=1)
def couple_src(): return Image.open(COUPLE).convert("RGB")


def couple_layer(lt, dur, edge=(255, 244, 224)):
    """Photo with a slow push-in toward the phone; 9:16 = top PHOTO_H px fading into `edge` colour below."""
    src = couple_src(); z = 1.0 + 0.07 * ease_io(min(1.0, lt / max(1.0, dur)))
    bw, bh = (W, H) if HORIZ else (W, PHOTO_H)
    s = max(bw / src.width, bh / src.height) * z
    vw, vh = bw / s, bh / s
    cx = min(max(PHONE_PT[0] if not HORIZ else src.width / 2 + (PHONE_PT[0] - src.width / 2) * (z - 1) / 0.07 * 0.5, vw / 2), src.width - vw / 2)
    cy = min(max(src.height / 2 + (PHONE_PT[1] - src.height / 2) * 0.4, vh / 2), src.height - vh / 2)
    im = src.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((bw, bh), Image.LANCZOS)
    out = Image.new("RGB", (W, H), edge); out.paste(im, (0, 0))
    if not HORIZ:                                           # soft fade from photo into the CTA panel
        f = 160; ramp = np.linspace(0, 1, f)[:, None, None]
        a = np.asarray(out, np.float32); y0 = bh - f
        a[y0:bh] = a[y0:bh] * (1 - ramp) + np.array(edge, np.float32) * ramp
        out = Image.fromarray(a.astype(np.uint8))
    return out.convert("RGBA")


def bottom_fade(img, y0, y1, col, amax):
    """Darken/lighten the bottom of the frame (for text over the photo)."""
    a = np.asarray(img, np.float32)
    ramp = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None] * amax
    a[..., :3] = a[..., :3] * (1 - ramp[..., None][:, :, 0:1]) + np.array(col, np.float32) * ramp[..., None][:, :, 0:1]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    tm, tq, tw, tb = pt(c, lid, "ផែនទី"), pt(c, lid, "ឃ្យូអា"), pt(c, lid, "ការជូនពរ"), pt(c, lid, "អាយអ៊ីនវ៉ៃធីត")
    phone_at(img, lt, [("browse", 0), ("named", pt(c, lid, "ផ្ញើ")), ("map", tm - 0.1), ("aba", tq - 0.1), ("wish", tw - 0.1)],
             k_in=pop(lt, 0.15, 0.6))
    head(img, lt, pt(c, lid, "រៀបការ"), "Wedding or party?", PINK)
    items = [("Design", "ធ្វើសំបុត្រ", PINK, "spark"), ("Send", "ផ្ញើ", SKY, "link"), ("RSVP", "ដឹងថា", MINT, "check"),
             ("Map", "ផែនទី", ORANGE, None), ("Gift QR", "ឃ្យូអា", GOLD, None), ("Wishes", "ការជូនពរ", LILAC, "heart")]
    for (lab, ph, col, ic), (x, y) in zip(items, side_slots(6)):
        chip(img, lt, pt(c, lid, ph), lab, x, y, col, INK if col == GOLD else WHITE, ic, rot=(-4 if x < W / 2 else 4))
    kb = pop(lt, tb, 0.5)
    if kb > 0:
        lx, ly = ((COL, 830) if HORIZ else (540, 1620))
        put(img, B.with_shadow(R.logo(120), 8), lx - (170 if HORIZ else 160), ly, scale=kb)
        put(img, B.text("iInvited", 90, PINK), lx + 60, ly, scale=kb)
        B.confetti(img, lt, tb, lx, ly, n=18, spread=0.6, seed=3)


def s_animate(img, lt, c):
    lid = "01"
    phone_at(img, lt, [("animate", 0), ("animate2", clip_dur("animate"))])
    head(img, lt, 0.15, "One-tap Animate", PINK, WHITE, "spark")
    if HORIZ:
        chip(img, lt, pt(c, lid, "សំបុត្រទាំងមូល"), "The whole invitation moves", COL, 380, WHITE, INK, None, 40)
        chip(img, lt, pt(c, lid, "តន្ត្រី"), "Music", COL - 230, 540, MINT, WHITE, "music")
        chip(img, lt, pt(c, lid, "ផ្កាធ្លាក់"), "Petals", COL, 540, ORANGE, WHITE, "heart")
        chip(img, lt, pt(c, lid, "មេអំបៅ"), "Butterflies", COL + 250, 540, LILAC, WHITE, "spark")
    else:
        chip(img, lt, pt(c, lid, "សំបុត្រទាំងមូល"), "The whole invitation moves", 540, 1610, WHITE, INK, None, 40)
        for (lab, ph, col, ic), (x, y) in zip((("Music", "តន្ត្រី", MINT, "music"), ("Petals", "ផ្កាធ្លាក់", ORANGE, "heart"),
                                               ("Butterflies", "មេអំបៅ", LILAC, "spark")), ((170, 700), (910, 900), (170, 1100))):
            chip(img, lt, pt(c, lid, ph), lab, x, y, col, WHITE, ic, rot=(-4 if x < 540 else 4))
    # the tap on Animate (bottom toolbar of the editor, ~2nd icon) at clip ~1.4 s
    tt = 0.45
    kt = seg(lt, tt, tt + 0.5)
    if 0 < kt < 1:
        x, y = screen_xy(0.21, 0.935)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = 20 + 50 * kt
        d.ellipse((x - r, y - r, x + r, y + r), outline=PINK + (int(255 * (1 - kt)),), width=8); img.alpha_composite(lay)
    B.confetti(img, lt, pt(c, lid, "ផ្កាធ្លាក់"), PH[0], PH[1] - 200, n=22, spread=0.7, seed=11)


def s_personal(img, lt, c):
    lid = "02"
    tn = pt(c, lid, "មានឈ្មោះ")
    phone_at(img, lt, [("send", 0), ("named", tn - 0.2)])
    head(img, lt, 0.15, "A link for every guest", PINK, WHITE, "link")
    kn = pop(lt, tn + 0.3)
    if kn > 0:                                     # glow ring on the guest-name pill of the cover (~y 0.71)
        x, y = screen_xy(NAME_PILL[0], NAME_PILL[1])
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        w2, h2 = PW * NAME_PILL[2], PW * 0.075
        d.rounded_rectangle((x - w2, y - h2, x + w2, y + h2), int(h2), outline=GOLD + (255,), width=7)
        img.alpha_composite(lay)
        if HORIZ: chip(img, lt, tn + 0.3, "Their name on it", COL, 380, GOLD, INK, "user", 42)
        else: chip(img, lt, tn + 0.3, "Their name on it", 540, y - 120, GOLD, INK, "user", 40)
    tt = pt(c, lid, "តេឡេក្រាម"); tf = pt(c, lid, "ហ្វេសប៊ុក"); tna = pt(c, lid, "ដោយមិនចាំបាច់")
    if HORIZ:
        chip(img, lt, tt, "Telegram", COL - 200, 540, SKY, WHITE, "link")
        chip(img, lt, tf, "Facebook", COL + 200, 540, (60, 90, 200), WHITE, "link")
        chip(img, lt, tna, "No app needed", COL, 700, MINT, WHITE, "check", 44)
    else:
        chip(img, lt, tt, "Telegram", 175, 560, SKY, WHITE, "link", rot=-4)
        chip(img, lt, tf, "Facebook", 905, 760, (60, 90, 200), WHITE, "link", rot=4)
        chip(img, lt, tna, "No app needed", 540, 1610, MINT, WHITE, "check", 44)
    B.confetti(img, lt, tna, *((COL, 700) if HORIZ else (540, 1610)), n=14, spread=0.4, seed=5)


def s_rsvp(img, lt, c):
    lid = "03"
    t_conf = clip_dur("rsvp"); t_ov = t_conf + 0.9
    phone_at(img, lt, [("rsvp", 0), ("confirm", t_conf), ("overview", t_ov)])
    head(img, lt, 0.15, "Online RSVP", MINT, WHITE, "check")
    kx = chip(img, lt, t_conf, "Going · 2 people", *((COL, 380) if HORIZ else (800, 640)), GREEN, WHITE, "check", 40, rot=0 if HORIZ else 4)
    if kx > 0: B.confetti(img, lt, t_conf, *((COL, 380) if HORIZ else (800, 640)), n=12, spread=0.35, seed=7)
    # head-count counter ticks up to the Overview's 17 coming
    k = seg(lt, t_ov, t_ov + 1.2)
    if lt >= t_ov:
        n = int(round(17 * ease_out(k)))
        chip(img, lt, t_ov, f"{n} coming", *((COL, 540) if HORIZ else (175, 900)), PINK, WHITE, "user", 44, rot=0 if HORIZ else -4)
    chip(img, lt, pt(c, lid, "មិនបាច់តេ"), "No more phone calls", *((COL, 700) if HORIZ else (540, 1610)), WHITE, INK, None, 40)


def s_gift(img, lt, c):
    lid = "04"
    phone_at(img, lt, [("aba", 0)])
    head(img, lt, 0.15, "Gift QR on the invitation", GOLD, INK)
    for (lab, col), (x, y) in zip((("KHQR", (200, 30, 45)), ("ABA", (0, 90, 130)), ("Wing", (120, 190, 40)), ("Bakong", (190, 30, 50))),
                                  side_slots(4)):
        chip(img, lt, pt(c, lid, "ស្កេន") + 0.12 * ("KHQR ABA Wing Bakong".split().index(lab)), lab, x, y, col, WHITE, None, 40,
             rot=(-4 if x < W / 2 else 4) if not HORIZ else 0)
    ts = pt(c, lid, "សុវត្ថិភាព")
    chip(img, lt, ts, "Safe", *((COL, 700) if HORIZ else (540, 1610)), MINT, WHITE, "shield", 44)
    B.confetti(img, lt, ts, *((COL, 700) if HORIZ else (540, 1610)), n=12, spread=0.4, seed=9)


def s_close(img, lt, c):
    lid = "05"
    td = pt(c, lid, "ទាញយក")
    k = ease_io(seg(lt, 0.0, 0.6))
    bg = couple_layer(lt, c["dur"])
    if HORIZ: bg = bottom_fade(bg, 600, 980, (255, 244, 224), 0.92)
    img.alpha_composite(Image.blend(img.convert("RGB"), bg.convert("RGB"), k).convert("RGBA"))
    if HORIZ:
        put(img, B.pill("Free templates to start", 40, MINT, WHITE, "check"), 300, 120, scale=pop(lt, 0.3))
        put(img, B.with_shadow(R.logo(130), 8), 150, 850, scale=pop(lt, td - 0.2))
        put(img, B.text("iInvited", 110, PINK), 420, 850, scale=pop(lt, td - 0.1))
        pos = [(1180, 850), (1560, 850)]; bw = 340
        cxy = (W / 2, 1010)
    else:
        put(img, B.pill("Free templates to start", 40, MINT, WHITE, "check"), 540, 1110, scale=pop(lt, 0.3))
        put(img, B.with_shadow(R.logo(140), 8), 290, 1270, scale=pop(lt, td - 0.2))
        put(img, B.text("iInvited", 120, PINK), 610, 1270, scale=pop(lt, td - 0.1))
        pos = [(540, 1430), (540, 1560)]; bw = 360
        cxy = (540, 1680)
    for i, bd in enumerate(R.badges()):
        kb = pop(lt, td + 0.2 + i * 0.15)
        b2 = B.box(bw + 20, int(bw * bd.height / bd.width) + 20, 22, (0, 0, 0)).copy()
        b2.alpha_composite(bd.convert("RGBA").resize((bw, int(bw * bd.height / bd.width))), (10, 10))
        put(img, b2, *pos[i], scale=kb)
    B.confetti(img, lt, td, *((420, 850) if HORIZ else (610, 1270)), n=26, spread=0.9, seed=21)
    kc = seg(lt, td + 0.6, td + 1.0)
    if kc > 0:
        ct = B.text(f"{contact.PHONE_LABEL}: {contact.PHONE}   ·   {contact.EMAIL}", 30, INK, "SemiBold")
        put(img, ct, *cxy, alpha=kc)


SCENES = {"hook": s_hook, "animate": s_animate, "personal": s_personal, "rsvp": s_rsvp, "gift": s_gift, "close": s_close}
TRANS = {1: "wipe", 2: "slide", 3: "wipe", 4: "slide", 5: "wipe"}
R.SCENES, R.TRANS = SCENES, TRANS


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph: s0 + pt(c, lid, ph)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh" if TRANS[i] == "wipe" else "swipe", -12))
        if sc == "hook":
            out += [(s0 + 0.15, "whoosh", -14)] + [(at(p), "pop", -11) for p in ("ធ្វើសំបុត្រ", "ផ្ញើ", "ដឹងថា", "ផែនទី", "ឃ្យូអា", "ការជូនពរ")]
            out += [(at("អាយអ៊ីនវ៉ៃធីត"), "sparkle", -10)]
        elif sc == "animate":
            out += [(s0 + 0.15, "pop", -10), (s0 + 0.45, "click", -8), (at("ផ្កាធ្លាក់"), "sparkle", -11),
                    (at("តន្ត្រី"), "pop", -12), (at("មេអំបៅ"), "pop", -12)]
        elif sc == "personal":
            out += [(s0 + 0.15, "pop", -10), (at("មានឈ្មោះ") + 0.3, "ding", -12), (at("តេឡេក្រាម"), "pop", -11),
                    (at("ហ្វេសប៊ុក"), "pop", -11), (at("ដោយមិនចាំបាច់"), "stamp", -9)]
        elif sc == "rsvp":
            tc = s0 + 0 + 0
            out += [(s0 + 0.15, "pop", -10), (s0 + 2.1, "click", -9), (s0 + clip_dur("rsvp"), "ding", -10),
                    (s0 + clip_dur("rsvp") + 0.9, "whoosh", -15)] + [(s0 + clip_dur("rsvp") + 0.9 + 0.07 * k, "tick", -16) for k in range(12)]
            out += [(at("មិនបាច់តេ"), "pop", -11)]
        elif sc == "gift":
            out += [(s0 + 0.15, "pop", -10)] + [(at("ស្កេន") + 0.12 * k, "pop", -12) for k in range(4)] + [(at("សុវត្ថិភាព"), "ding", -11)]
        elif sc == "close":
            out += [(s0 + 0.1, "pop", -9), (s0 + 0.3, "pop", -11), (at("ទាញយក"), "sparkle", -9), (at("ទាញយក") + 0.2, "pop", -11)]
    return out


R.cues = cues


def main():
    ensure_clips()
    clips = R.load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else "9x16"
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: R.frame_at(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
        print("stills ->", out); return
    if any(w is None for w, _ in clips): raise SystemExit(f"missing VO in {R.VO_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outp = OUT_DIR / f"{OUT_NAME}_{tag}_KH.mp4"
    tmp = D / "out" / tag; tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    vo = np.zeros(int((total + 1) * SR), np.float32)
    for (w, sr), c in zip(clips, tl):
        if sr != SR:
            import librosa; w = librosa.resample(w, orig_sr=sr, target_sr=SR)
        n_ = 320; fr = w[: len(w) // n_ * n_].reshape(-1, n_); rms = np.sqrt((fr ** 2).mean(1))
        db = 20 * np.log10(rms[rms > rms.max() * 0.1].mean() + 1e-9); w = w * 10 ** ((-20 - db) / 20)
        a = int((c["start"] + c["vs"]) * SR); vo[a:a + len(w)] += w[: len(vo) - a]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    sf.write(tmp / "vo_raw.wav", vo[: int(total * SR)], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-15:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32")
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-8 / 20)
    n = min(len(vom), len(bus)); sf.write(tmp / "mix.wav", vom[:n] + bus[:n], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(R._render_chunk, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
