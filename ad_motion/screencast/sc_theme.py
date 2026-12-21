"""Motion style 5 `screencast`: the real editor recording through a camera that follows the logged actions, plus
red hand-drawn circles, our own stickers, the Seksaa badge. Coordinates: `page` = CSS px of the recorded page
(1920x1080); footage frames are 2x that (DPR 2). Works for 16:9 and 9:16 (S.W / S.H).
"""
import functools, math, pathlib, sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "lab"), str(ROOT / "clean"), str(ROOT / "ldr"), str(ROOT / "margin")]
import style as S  # noqa: E402
from style import font, paste_alpha  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg  # noqa: E402

RED = (232, 44, 44)
ZOOM_MAX = 2.2              # 16:9 punch-in limit
LEAD = 1.0                  # camera starts moving this long before an action
XF = 0.45                   # cross-fade only into/out of the intro and outro; build lines are one continuous take


# ---------------------------------------------------------------- camera
def _union(a, b):
    x0, y0 = min(a["x"], b["x"]), min(a["y"], b["y"])
    x1, y1 = max(a["x"] + a["w"], b["x"] + b["w"]), max(a["y"] + a["h"], b["y"] + b["h"])
    return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}


def full_frame(page, aspect):
    """True when the output has the page's own shape (16:9 canvas): only then is a wide shot the whole page."""
    return abs(aspect - page[0] / page[1]) < 0.02


def camera(focus, page, aspect, zoom=True):
    """Crop rect (x0, y0, x1, y1) in page px with the output aspect, containing `focus`, clamped to the page."""
    W, H = page
    if full_frame(page, aspect):
        if not zoom:
            return (0, 0, W, H)
        cw = max(focus["w"] * 1.8, focus["h"] * 1.8 * aspect, W / ZOOM_MAX)
    else:                       # panels of another shape (9:16 canvas, square panel): always follow the action
        fit = min(W, H * aspect)
        cw = fit if not zoom else max(focus["w"] * 1.35, focus["h"] * 1.35 * aspect, fit * 0.6)
    cw = min(cw, W, H * aspect)
    ch = cw / aspect
    cx = focus["x"] + focus["w"] / 2
    cy = focus["y"] + focus["h"] / 2
    x0 = min(max(cx - cw / 2, 0), W - cw)
    y0 = min(max(cy - ch / 2, 0), H - ch)
    return (x0, y0, x0 + cw, y0 + ch)


def _lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


HOLD = 0.6                  # a shot stays at least this long after its action ends
MOVE_MIN = 0.5              # shortest camera move


def _contains(crop, r, pad=12):
    return (r["x"] - pad >= crop[0] and r["y"] - pad >= crop[1] and r["x"] + r["w"] + pad <= crop[2]
            and r["y"] + r["h"] + pad <= crop[3])


def keyframes(events, page, aspect, line_starts=None):
    """[(move_start, arrive, crop)]. A move starts LEAD before its action, but never before the previous shot has
    been held HOLD after its action; non-zoom actions (16:9) keep the shot if their target is already visible."""
    W, H = page
    wide = (0, 0, W, H)
    first = events[0] if events else None
    full = full_frame(page, aspect)
    cur = wide if full or not first else camera(first["rect"], page, aspect, False)
    kf = [(-1e9, -1e9, cur)]
    prev_end = -1e9
    for e in events:
        z = bool(e.get("show", {}).get("zoom")) or not full
        focus = _union(e["src"], e["rect"]) if e.get("src") else e["rect"]
        if z:
            crop = camera(focus, page, aspect, True)
        else:
            crop = cur if _contains(cur, focus) else wide
        start = max(e["t0"] - LEAD, prev_end + HOLD)
        if line_starts and e.get("line") in line_starts:   # a held line end never shows the next line's move
            start = max(start, line_starts[e["line"]])
        arrive = max(e["t0"], start + MOVE_MIN)
        if crop != cur:
            kf.append((start, arrive, crop))
            cur = crop
        if e.get("src") and not full:                 # after the drop: settle on the target
            crop2 = camera(e["rect"], page, aspect, True)
            kf.append((max(e["t0"], e["t1"] - 0.5), e["t1"], crop2))
            cur = crop2
        prev_end = e["t1"]
    return kf


def camera_at(events, t, page, aspect, line_starts=None):
    kf = keyframes(events, page, aspect, line_starts)
    cur = kf[0][2]
    for ts, te, crop in kf[1:]:
        if t < ts:
            break
        k = ease_io(min(1.0, (t - ts) / max(te - ts, 1e-6)))
        cur = _lerp(cur, crop, k) if k < 1 else crop
    return tuple(round(v, 2) for v in cur)


def to_out(p, crop, out):
    x0, y0, x1, y1 = crop
    return (round((p[0] - x0) * out[0] / (x1 - x0), 3), round((p[1] - y0) * out[1] / (y1 - y0), 3))


def rect_out(r, crop, out):
    a = to_out((r["x"], r["y"]), crop, out)
    b = to_out((r["x"] + r["w"], r["y"] + r["h"]), crop, out)
    return (a[0], a[1], b[0], b[1])


def draw_footage(img, frame, crop, page):
    """Paste the footage frame (2x page px) cropped to `crop` and scaled to the canvas."""
    k = frame.width / page[0]
    box = tuple(v * k for v in crop)
    img.paste(frame.resize(img.size, Image.LANCZOS, box=box).convert(img.mode), (0, 0))


def vertical_boxes():
    """9:16 layout: (main action panel, simulator panel) in canvas px."""
    return (0, 190, S.W, 1190), (290, 1235, 790, 1640)


def draw_footage_box(img, frame, crop, page, box, radius=26):
    """Footage cropped to `crop`, scaled into `box` with rounded corners (9:16 panels)."""
    k = frame.width / page[0]
    w, h = int(box[2] - box[0]), int(box[3] - box[1])
    pic = frame.resize((w, h), Image.LANCZOS, box=tuple(v * k for v in crop)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    pic.putalpha(m)
    paste_alpha(img, pic, (box[0], box[1]), 1.0)


def box_out(r, crop, box):
    """Page rect -> canvas rect inside a panel box."""
    x0, y0, x1, y1 = rect_out(r, crop, (box[2] - box[0], box[3] - box[1]))
    return (x0 + box[0], y0 + box[1], x1 + box[0], y1 + box[1])


# ---------------------------------------------------------------- red hand-drawn circle
def circle_points(box, k, loops=1.18, n=90):
    """Points of a hand-drawn ellipse around box (x0, y0, x1, y1), drawn on up to fraction k."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 + 22, (y1 - y0) / 2 + 18
    m = max(2, int(n * loops * max(0.0, min(1.0, k))))
    pts = []
    for i in range(m):
        a = -2.4 + 2 * math.pi * i / n
        wob = 1 + 0.045 * math.sin(3 * a + 0.7) + 0.02 * math.sin(7 * a)
        grow = 1 + 0.06 * i / (n * loops)
        pts.append((cx + rx * wob * grow * math.cos(a), cy + ry * wob * grow * math.sin(a)))
    return pts


def circle(img, box, k, a=1.0, width=7):
    if k <= 0 or a <= 0:
        return
    pts = circle_points(box, k)
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).line(pts, fill=RED + (255,), width=width, joint="curve")
    sh = lay.filter(ImageFilter.GaussianBlur(3))
    paste_alpha(img, sh, (2, 3), 0.35 * a)
    paste_alpha(img, lay, (0, 0), a)


# ---------------------------------------------------------------- stickers (our own drawings)
YEL, INK = (255, 205, 60), (40, 30, 20)


def _face(d, s, c=YEL):
    d.ellipse((20, 20, s - 20, s - 20), fill=c + (255,), outline=INK + (255,), width=8)


@functools.lru_cache(maxsize=None)
def sticker_image(name, s=300):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if name == "thinking":
        _face(d, s)
        d.ellipse((95, 105, 125, 140), fill=INK + (255,)); d.ellipse((180, 100, 210, 135), fill=INK + (255,))
        d.line((90, 85, 130, 95), fill=INK + (255,), width=8); d.line((175, 75, 215, 70), fill=INK + (255,), width=8)
        d.line((115, 200, 190, 190), fill=INK + (255,), width=9)
        d.rounded_rectangle((60, 205, 150, 275), 28, fill=(255, 180, 40, 255), outline=INK + (255,), width=7)
        d.text((215, 10), "?", font=font(110), fill=(90, 170, 255, 255), stroke_width=6, stroke_fill=INK + (255,))
    elif name == "wow":
        pts = [(s / 2 + (140 if i % 2 == 0 else 85) * math.cos(i * math.pi / 8), s / 2 + (140 if i % 2 == 0 else 85)
                * math.sin(i * math.pi / 8)) for i in range(16)]
        d.polygon(pts, fill=(255, 90, 70, 255), outline=INK + (255,))
        d.line(pts + [pts[0]], fill=INK + (255,), width=7)
        d.text((s / 2, s / 2), "WOW!", font=font(74), fill=(255, 255, 255, 255), anchor="mm", stroke_width=6,
               stroke_fill=INK + (255,))
    elif name == "idea":
        for i in range(8):
            a = -math.pi / 2 + (i - 3.5) * 0.38
            d.line((150 + 105 * math.cos(a), 125 + 105 * math.sin(a), 150 + 140 * math.cos(a), 125 + 140 * math.sin(a)),
                   fill=YEL + (255,), width=10)
        d.ellipse((80, 55, 220, 195), fill=(255, 235, 120, 255), outline=INK + (255,), width=8)
        d.rectangle((115, 190, 185, 250), fill=(170, 180, 190, 255), outline=INK + (255,), width=7)
        d.line((115, 212, 185, 212), fill=INK + (255,), width=5); d.line((115, 232, 185, 232), fill=INK + (255,), width=5)
    elif name == "oops":
        _face(d, s)
        d.ellipse((95, 110, 125, 140), fill=INK + (255,)); d.ellipse((175, 110, 205, 140), fill=INK + (255,))
        d.arc((105, 180, 195, 250), 200, 340, fill=INK + (255,), width=9)
        d.polygon([(235, 60), (215, 110), (255, 110)], fill=(90, 180, 255, 255))
        d.ellipse((213, 95, 257, 135), fill=(90, 180, 255, 255), outline=INK + (255,), width=4)
    elif name == "check":
        d.ellipse((20, 20, s - 20, s - 20), fill=(60, 200, 110, 255), outline=INK + (255,), width=8)
        d.line((85, 155, 130, 205, 220, 100), fill=(255, 255, 255, 255), width=26, joint="curve")
    else:
        raise KeyError(name)
    return im


def sticker(img, name, xy, k, size=240):
    """Pop in with a small overshoot (k 0..1 from ease_out of the reveal)."""
    if k <= 0:
        return
    sc = size * (0.55 + 0.45 * k + 0.12 * math.sin(math.pi * k))
    im = sticker_image(name).resize((int(sc), int(sc)), Image.LANCZOS)
    paste_alpha(img, im, (xy[0] - sc / 2, xy[1] - sc / 2), min(1.0, k * 1.4))


def sticker_xy(r, out):
    """Sticker centre next to an on-screen rect (right of it, else left), kept inside the safe area."""
    W, H = out
    vert = H > W
    x = r["x"] + r["w"] + 150 if r["x"] + r["w"] + 270 < W else r["x"] - 150
    y = r["y"] + r["h"] / 2
    ylo, yhi = (270, H - 380) if vert else (150, H - 150)
    return (min(max(x, 120), W - 120), min(max(y, ylo), yhi))


# ---------------------------------------------------------------- Seksaa badge
def badge_box():
    if S.H <= S.W:
        h = 104
        return S.W - h - 36, 26, h
    h = 120
    return S.W - h - 40, 170, h


def logo_badge(img, a=1.0):
    x, y, h = badge_box()
    paste_alpha(img, S.logo_badge(h), (x, y), a)


# ---------------------------------------------------------------- engine hook
def apply(R, state=None):
    """Lab look for the end card; screencast lines draw footage only (no push-in). Cross-fade only where the clip
    changes (intro -> build -> outro); build lines are one continuous take, so they cut. `state["i"]` = line."""
    T.apply(R)
    R.XF = XF
    state = state if state is not None else {}

    def _draw(i, lt, dur, t):
        img = S.background(t)
        state["i"] = i
        R.SCENES[R.LINES[i]["scene"]](img, lt, dur)
        return img

    def render_frame(i, lt, dur, t):
        img = _draw(i, lt, dur, t)
        if i > 0 and lt < R.XF and R.LINES[i]["scene"] != R.LINES[i - 1]["scene"]:
            prev = _draw(i - 1, R.DURS[i - 1], R.DURS[i - 1], t)
            state["i"] = i
            img = Image.blend(prev, img, ease_io(lt / R.XF))
        return img

    R._draw = _draw
    R.render_frame = render_frame
