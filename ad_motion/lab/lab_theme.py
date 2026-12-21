"""Motion style 4 `lab` (real hardware) for the LDR engine: apply(R) once in a render_<video>.py.

Look: dark charcoal-teal workbench mat with a faint grid and a soft key-light pool; REAL part images (kit site /
pptx photos) with contact shadows, never drawn above native size; thin cyan leader-line callouts that land on the
real feature; pulsing pin rings; glowing pulses along wires; a scope inset for waveforms; a "monitor" panel for
Tinkercad simulation footage (simulation rule in CLAUDE.md). Slow push-in per scene, plain cross-dissolve.
All helpers lay out from S.W / S.H, so 16:9 and 9:16 both work.
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "clean"), str(D.parent / "ldr"), str(D.parent / "margin")]
import style as S  # noqa: E402
from style import font, clamp01, draw_text, text_w, paste_alpha  # noqa: E402
import clean_theme as CT  # noqa: E402
from clean_theme import ease_out, ease_io, seg, bloom, light_layer  # noqa: E402,F401

BENCH = (16, 22, 26)
MAT = (22, 40, 42)
WHITE = (255, 255, 255)
CYAN = (90, 220, 255)
MUTED = (150, 170, 180)
AMBER = (255, 190, 80)
GREEN = (90, 230, 140)
RED = (255, 80, 90)
PUSH = 0.03
SUBTITLES = False   # rule (user 2026-12-11): lab videos have no subtitle bar; a package may set R.SUBTITLES = True
XF = 0.8            # scene cross-fade (s): long enough to read as a transition, not a drop
UPSCALE_MAX = 1.8   # parts may be enlarged up to 1.8x (Lanczos + unsharp keeps the pptx/kit images crisp; checked 2x)


def vert():
    return S.H > S.W


# ---------------------------------------------------------------- label bookkeeping (for layout tests)
LABELS = []          # (x0, y0, x1, y1, name) of every visible text label drawn this frame


def note(box, name, a=1.0):
    if a > 0.3:
        LABELS.append((float(box[0]), float(box[1]), float(box[2]), float(box[3]), name))


def label_problems(margin=12, pad=3):
    """Labels outside the canvas or overlapping each other (boxes shrunk by `pad`)."""
    out = []
    for b in LABELS:
        if b[0] < margin or b[1] < margin or b[2] > S.W - margin or b[3] > S.H - margin:
            out.append(("off-canvas", b[4], tuple(round(v) for v in b[:4])))
    for i in range(len(LABELS)):
        for j in range(i + 1, len(LABELS)):
            a, b = LABELS[i], LABELS[j]
            if a[0] + pad < b[2] - pad and b[0] + pad < a[2] - pad and a[1] + pad < b[3] - pad and b[1] + pad < a[3] - pad:
                out.append(("overlap", a[4], b[4]))
    return out


# ---------------------------------------------------------------- bench
@functools.lru_cache(maxsize=None)
def _bench(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # key-light pool, upper middle
    r = np.sqrt(((xx - W * 0.5) / (W * 0.55)) ** 2 + ((yy - H * 0.42) / (H * 0.6)) ** 2)
    k = np.clip(1 - r, 0, 1)[..., None] ** 1.5
    arr = np.array(BENCH, np.float32) * (1 - k) + np.array(MAT, np.float32) * k
    # faint mat grid
    g = ((xx % 40) < 1.2) | ((yy % 40) < 1.2)
    arr += g[..., None] * np.array((10, 16, 16), np.float32) * (0.35 + 0.65 * k)
    # vignette baked in
    rv = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr *= (1 - np.clip((rv - 0.75) / 0.7, 0, 1) ** 1.6 * 0.6)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def background(t):
    return _bench(S.W, S.H).copy()


def vignette(img):
    pass  # baked into the bench


# ---------------------------------------------------------------- real parts
@functools.lru_cache(maxsize=32)
def sprite(path, key_white=False):
    """RGBA part image. key_white: cut the white photo background (flood from the edges, inner whites kept)."""
    im = Image.open(path).convert("RGBA")
    if not key_white:
        return im
    rgb = np.asarray(im.convert("RGB"), np.int16)
    white = (rgb.min(axis=2) > 232).astype(np.uint8) * 255
    m = Image.fromarray(white, "L").copy()  # fromarray shares a read-only buffer; floodfill needs its own
    w, h = m.size
    for x, y in [(x, 0) for x in range(0, w, 8)] + [(x, h - 1) for x in range(0, w, 8)] + \
                [(0, y) for y in range(0, h, 8)] + [(w - 1, y) for y in range(0, h, 8)]:
        if m.getpixel((x, y)) == 255:
            ImageDraw.floodfill(m, (x, y), 128)
    bg = np.asarray(m) == 128
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = np.asarray(Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(0.8)))
    out = np.asarray(im).copy()
    out[..., 3] = alpha
    return Image.fromarray(out, "RGBA")


def _scaled(sp, s):
    if abs(s - 1) < 1e-3:
        return sp
    im = sp.resize((max(1, round(sp.width * s)), max(1, round(sp.height * s))), Image.LANCZOS)
    if s > 1.05:
        im = im.filter(ImageFilter.UnsharpMask(2, int(60 + 30 * min(1.0, s - 1)), 2))
    return im


def part(img, src, cx, cy, h, lt, delay=0.0, a=1.0, max_scale=1.0, key_white=False, shadow=True):
    """Real part fitted to height h (scale <= max_scale <= UPSCALE_MAX), contact shadow, float-in. -> (x0, y0, scale)."""
    sp = src if isinstance(src, Image.Image) else sprite(str(src), key_white)
    s = min(h / sp.height, max_scale, UPSCALE_MAX)
    w2, h2 = sp.width * s, sp.height * s
    x0, y0 = cx - w2 / 2, cy - h2 / 2
    k = ease_out(seg(lt, delay, delay + 0.6))
    if k <= 0 or a <= 0:
        return (x0, y0, s)
    if shadow:
        lay = light_layer(img)
        ImageDraw.Draw(lay).ellipse((cx - w2 * 0.46, y0 + h2 * 0.9, cx + w2 * 0.46, y0 + h2 * 1.06), fill=(0, 0, 0, 170))
        paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(18)), (0, 0), k * a)
    z = 0.96 + 0.04 * k
    im = _scaled(sp, s * z)
    paste_alpha(img, im, (cx - im.width / 2, cy - im.height / 2 + 24 * (1 - k)), k * a)
    return (x0, y0, s)


def to_canvas(place, xy):
    x0, y0, s = place
    return (x0 + xy[0] * s, y0 + xy[1] * s)


# ---------------------------------------------------------------- annotations
def _glow_line(img, pts, col, w, a):
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=tuple(col) + (255,), width=w, joint="curve")
    bloom(img, lay, 8, 0.6 * a)
    paste_alpha(img, lay, (0, 0), a)


def chip(kh, en=None, size=38):
    """Dark glass chip: Khmer on top, small English under it."""
    fk, fe = font(size), font(int(size * 0.55), "Medium")
    w = int(max(text_w(kh, fk), text_w(en or "", fe))) + 48
    h = int(size * 1.6 + (size * 0.8 if en else 0)) + 10
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=(10, 18, 22, 215), outline=CYAN + (150,), width=2)
    d.text((w / 2, size * 0.9 + 4), kh, font=fk, fill=WHITE, anchor="mm")
    if en:
        d.text((w / 2, size * 1.6 + size * 0.45 + 4), en, font=fe, fill=MUTED, anchor="mm")
    return im


def callout(img, anchor, label_xy, kh, en, lt, delay=0.0, a=1.0, size=38):
    """Dot on the real feature -> leader line draws on -> chip at label_xy (chip edge faces the anchor)."""
    if a <= 0:
        return
    kd = ease_out(seg(lt, delay, delay + 0.25))
    kl = ease_out(seg(lt, delay + 0.1, delay + 0.5))
    kc = ease_out(seg(lt, delay + 0.4, delay + 0.8))
    if kd <= 0:
        return
    ax, ay = anchor
    lx, ly = label_xy
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    r = 9 * kd
    d.ellipse((ax - r, ay - r, ax + r, ay + r), outline=CYAN + (255,), width=3)
    d.ellipse((ax - 4, ay - 4, ax + 4, ay + 4), fill=WHITE + (255,))
    bloom(img, lay, 6, 0.8 * a)
    paste_alpha(img, lay, (0, 0), kd * a)
    if kl > 0:
        _glow_line(img, [(ax, ay), (ax + (lx - ax) * kl, ay + (ly - ay) * kl)], CYAN, 3, a)
    if kc > 0:
        c = chip(kh, en, size)
        cx = lx - c.width / 2 if abs(lx - ax) < 1 else (lx if lx > ax else lx - c.width)
        if abs(lx - ax) < 1:  # vertical leader: chip above/below
            cy = ly - c.height if ly < ay else ly
        else:
            cy = ly - c.height / 2
        paste_alpha(img, c, (cx, cy + 10 * (1 - kc)), kc * a)
        note((cx, cy, cx + c.width, cy + c.height), kh, kc * a)


def pin_ring(img, xy, lt, delay=0.0, col=CYAN, a=1.0, r=16):
    k = ease_out(seg(lt, delay, delay + 0.4))
    if k <= 0 or a <= 0:
        return
    p = ((lt - delay) % 1.2) / 1.2
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), outline=tuple(col) + (255,), width=4)
    rr = r + 22 * p
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=tuple(col) + (int(200 * (1 - p)),), width=3)
    bloom(img, lay, 8, 0.9 * k * a)
    paste_alpha(img, lay, (0, 0), k * a)


def _poly_point(pts, k):
    seglens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(seglens) * clamp01(k)
    for i, sl in enumerate(seglens):
        if L <= sl or i == len(seglens) - 1:
            f = 0 if sl == 0 else min(1, L / sl)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        L -= sl


def wire_pulse(img, pts, lt, k, col=CYAN, a=1.0, reverse=False, w=5):
    """Wire (dim) + a glowing pulse at fraction k along it (k<0: wire only)."""
    if a <= 0:
        return
    lay = light_layer(img)
    ImageDraw.Draw(lay).line(pts, fill=(120, 140, 150, 200), width=w, joint="curve")
    paste_alpha(img, lay, (0, 0), a)
    if 0 <= k <= 1:
        x, y = _poly_point(list(reversed(pts)) if reverse else pts, k)
        g = light_layer(img)
        gd = ImageDraw.Draw(g)
        gd.ellipse((x - 10, y - 10, x + 10, y + 10), fill=tuple(col) + (255,))
        bloom(img, g, 14, 1.4 * a)
        paste_alpha(img, g, (0, 0), a)


def scope(img, box, lt, kind, a=1.0, col=GREEN, period=1.6):
    """Scope inset: dark screen, graticule, scrolling square or sine trace."""
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(6, 14, 12, 235), outline=(70, 90, 90, 255), width=3)
    for i in range(1, 8):
        x = x0 + (x1 - x0) * i / 8
        d.line(((x, y0 + 8), (x, y1 - 8)), fill=(40, 80, 60, 160), width=1)
    for i in range(1, 4):
        y = y0 + (y1 - y0) * i / 4
        d.line(((x0 + 8), y, (x1 - 8), y), fill=(40, 80, 60, 160), width=1)
    paste_alpha(img, lay, (0, 0), a)
    n, amp, mid = 220, (y1 - y0) * 0.3, (y0 + y1) / 2
    pts = []
    for i in range(n):
        u = i / (n - 1)
        ph = (u * 2.5 - lt / period) % 1.0
        v = (1 if ph < 0.5 else -1) if kind == "square" else math.sin(2 * math.pi * ph)
        pts.append((x0 + 16 + (x1 - x0 - 32) * u, mid - amp * v))
    _glow_line(img, pts, col, 4, a)


def bits(img, xy, lt, a=1.0, text="1010110", size=40, delay=0.0, col=CYAN, backing=True):
    """Monospaced bits ticking in one by one (on a dark pill so they read over a board)."""
    from res_scenes import numfont
    n = int(len(text) * clamp01((lt - delay) / 0.8))
    if n <= 0 or a <= 0:
        return
    f = numfont(size)
    if backing:
        w = text_w(text, f)
        lay = light_layer(img)
        ImageDraw.Draw(lay).rounded_rectangle((xy[0] - 14, xy[1] - size * 0.75, xy[0] + w + 14, xy[1] + size * 0.75), 12,
                                              fill=(8, 14, 18, 235), outline=tuple(col) + (160,), width=2)
        paste_alpha(img, lay, (0, 0), a)
    draw_text(img, xy, text[:n], f, col, a, anchor="lm")


def title_chip(img, kh, en, lt, a=1.0):
    c = chip(kh, en, 40)
    x, y = (80, 60) if not vert() else (60, 180)
    k = ease_out(seg(lt, 0.0, 0.5))
    paste_alpha(img, c, (x - 20 * (1 - k), y), k * a)
    note((x, y, x + c.width, y + c.height), "title:" + kh, k * a)


def block(img, box, kh, en, a=1.0, col=CYAN, glow=0.0, size=34, top=False):
    """Labelled rounded block (inside-the-chip panel, ADC/DAC, steps)."""
    if a <= 0:
        return
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 16, fill=(12, 24, 28, 235), outline=tuple(col) + (255,), width=3)
    if glow > 0:
        g = light_layer(img)
        ImageDraw.Draw(g).rounded_rectangle(box, 16, outline=tuple(col) + (255,), width=8)
        bloom(img, g, 16, glow * a)
    paste_alpha(img, lay, (0, 0), a)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    if top:
        cy = box[1] + size * 1.1
    if en:
        draw_text(img, (cx, cy - size * 0.35), kh, font(size), WHITE, a, anchor="mm")
        draw_text(img, (cx, cy + size * 0.65), en, font(int(size * 0.6), "Medium"), MUTED, a, anchor="mm")
    else:
        draw_text(img, (cx, cy), kh, font(size), WHITE, a, anchor="mm")


def arrow(img, p0, p1, a=1.0, col=CYAN, w=4, head=16):
    if a <= 0:
        return
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.line((p0, p1), fill=tuple(col) + (255,), width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = [p1, (p1[0] - head * math.cos(ang - 0.45), p1[1] - head * math.sin(ang - 0.45)),
           (p1[0] - head * math.cos(ang + 0.45), p1[1] - head * math.sin(ang + 0.45))]
    d.polygon(pts, fill=tuple(col) + (255,))
    paste_alpha(img, lay, (0, 0), a)


# ---------------------------------------------------------------- step flow (language-neutral program)
def flow_box():
    return (120, 640, S.W - 120, 900) if not vert() else (140, 300, S.W - 140, 1600)


def step_flow(img, steps, active, box, lt, a=1.0, loop_arrow=True, reveal=None, horiz=None):
    """Chain of step blocks, left->right (16:9) or top->bottom (9:16); `active` glows; loop arrow back to step 1.
    reveal: how many steps are visible (default all)."""
    if a <= 0:
        return
    n = len(steps)
    shown = n if reveal is None else max(0, min(n, int(reveal)))
    x0, y0, x1, y1 = box
    if horiz is None:
        horiz = not vert()
    gap = 36
    rects = []
    if horiz:
        bw = (x1 - x0 - gap * (n - 1)) / n
        bh = min(y1 - y0 - 60, 150)
        for i in range(n):
            bx = x0 + i * (bw + gap)
            rects.append((bx, y0, bx + bw, y0 + bh))
    else:
        bh = min((y1 - y0 - 60 - gap * (n - 1)) / n, 150)
        for i in range(n):
            by = y0 + i * (bh + gap)
            rects.append((x0, by, x1, by + bh))
    for i, (kh, en) in enumerate(steps[:shown]):
        on = i == active
        block(img, rects[i], kh, en, a, AMBER if on else CYAN, glow=1.2 if on else 0.0, size=30 if horiz else 36)
        if i < shown - 1:
            r0, r1 = rects[i], rects[i + 1]
            if horiz:
                arrow(img, (r0[2] + 4, (r0[1] + r0[3]) / 2), (r1[0] - 4, (r1[1] + r1[3]) / 2), a, MUTED, 3, 12)
            else:
                arrow(img, ((r0[0] + r0[2]) / 2, r0[3] + 4), ((r1[0] + r1[2]) / 2, r1[1] - 4), a, MUTED, 3, 12)
    if loop_arrow and shown == n and n > 2:
        f, l = rects[1], rects[-1]   # loop from last back to step 2 (step 1 = setup runs once)
        lay = light_layer(img)
        d = ImageDraw.Draw(lay)
        if horiz:
            yb = l[3] + 34
            pts = [((l[0] + l[2]) / 2, l[3] + 4), ((l[0] + l[2]) / 2, yb), ((f[0] + f[2]) / 2, yb)]
            d.line(pts, fill=AMBER + (255,), width=4, joint="curve")
            paste_alpha(img, lay, (0, 0), a)
            arrow(img, ((f[0] + f[2]) / 2, yb), ((f[0] + f[2]) / 2, f[3] + 6), a, AMBER, 4, 14)
        else:
            xr = l[2] + 40
            pts = [(l[2] + 4, (l[1] + l[3]) / 2), (xr, (l[1] + l[3]) / 2), (xr, (f[1] + f[3]) / 2)]
            d.line(pts, fill=AMBER + (255,), width=4, joint="curve")
            paste_alpha(img, lay, (0, 0), a)
            arrow(img, (xr, (f[1] + f[3]) / 2), (f[2] + 6, (f[1] + f[3]) / 2), a, AMBER, 4, 14)
    return rects


# ---------------------------------------------------------------- monitor (Tinkercad simulation footage)
def monitor(img, box, frame, lt, a=1.0, delay=0.0, tag=("ការក្លែងធ្វើ", "Tinkercad simulation")):
    """Footage frame fitted inside box at scale <= 1, bezel + tag chip. -> scale used."""
    x0, y0, x1, y1 = box
    s = min((x1 - x0 - 36) / frame.width, (y1 - y0 - 36) / frame.height, 1.0)
    k = ease_out(seg(lt, delay, delay + 0.6))
    if k <= 0 or a <= 0:
        return s
    fw, fh = frame.width * s, frame.height * s
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bez = (cx - fw / 2 - 18, cy - fh / 2 - 18, cx + fw / 2 + 18, cy + fh / 2 + 18)
    lay = light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((bez[0], bez[1] + 14, bez[2], bez[3] + 26), 26, fill=(0, 0, 0, 160))
    paste_alpha(img, lay.filter(ImageFilter.GaussianBlur(16)), (0, 0), k * a)
    lay = light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(bez, 22, fill=(20, 26, 30, 255), outline=(80, 96, 104, 255), width=3)
    paste_alpha(img, lay, (0, 0), k * a)
    paste_alpha(img, _scaled(frame.convert("RGBA"), s), (cx - fw / 2, cy - fh / 2), k * a)
    c = chip(tag[0], tag[1], 28)
    ty = max(bez[1] - c.height / 2, 28)          # never hug the top edge of the frame
    paste_alpha(img, c, (bez[0] + 24, ty), k * a)
    note((bez[0] + 24, ty, bez[0] + 24 + c.width, ty + c.height), "tag:" + tag[0], k * a)
    return s


# ---------------------------------------------------------------- subtitles (Khmer, bottom band)
def sub_band():
    return (950, 1062) if not vert() else (1450, 1630)


def _sub_parts(text, f, maxw):
    """Sentence pieces (split at ។), each wrapped into <= 2 rows that fit maxw."""
    sents = [p.strip() + "។" for p in text.split("។") if p.strip()]
    if not text.strip().endswith("។") and sents:
        sents[-1] = sents[-1][:-1]
    parts = []
    for sent in sents:
        rows, cur = [], ""
        for w in sent.split(" "):
            cand = (cur + " " + w).strip()
            if cur and text_w(cand, f) > maxw:
                rows.append(cur); cur = w
            else:
                cur = cand
        rows.append(cur)
        for i in range(0, len(rows), 2):
            parts.append(rows[i:i + 2])
    return parts


SUB_FADE = 0.18      # s: subtitle pieces fade into each other instead of swapping in one frame


def _sub_pieces(text, dur):
    """[(rows, t_start, t_end)] for a line: sentence pieces timed by length."""
    size = 40 if not vert() else 44
    f = font(size)
    parts = _sub_parts(text, f, S.W - 200)
    lens = [sum(len(r) for r in p) for p in parts]
    tot = max(1, sum(lens))
    out, acc = [], 0.0
    for p, n in zip(parts, lens):
        out.append((p, acc, acc + n / tot * dur))
        acc += n / tot * dur
    return out, f, size


def _draw_rows(img, rows, f, size, a):
    if a <= 0.003:
        return
    y0, y1 = sub_band()
    lh = size * 1.55
    bw = max(text_w(r, f) for r in rows) + 64
    bh = lh * len(rows) + 26
    cy = (y0 + y1) / 2
    box = (S.W / 2 - bw / 2, cy - bh / 2, S.W / 2 + bw / 2, cy + bh / 2)
    lay = light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(box, 16, fill=(6, 10, 12, 200))
    paste_alpha(img, lay, (0, 0), a)
    for j, r in enumerate(rows):
        draw_text(img, (S.W / 2, box[1] + 13 + lh * (j + 0.5)), r, f, WHITE, a, anchor="mm")


def subtitle(img, text, lt, dur, a=1.0, fade_in=False, fade_out=False):
    """Show the line's text piece by piece; neighbouring pieces crossfade over SUB_FADE.
    fade_in / fade_out also fade the line's first / last piece (used only when no line crossfade covers it)."""
    if not text or a <= 0:
        return
    pieces, f, size = _sub_pieces(text, dur)
    h = SUB_FADE / 2
    for k, (rows, t0, t1) in enumerate(pieces):
        ka = 1.0
        if k > 0 or fade_in:
            ka = min(ka, clamp01((lt - (t0 - h)) / SUB_FADE))
        if k < len(pieces) - 1 or fade_out:
            ka = min(ka, clamp01(((t1 + h) - lt) / SUB_FADE))
        if lt < t0 - h or lt > t1 + h:
            continue
        _draw_rows(img, rows, f, size, ka * a)


# ---------------------------------------------------------------- engine hooks
def zoom_at(R, i, lt):
    """Camera push-in for scene i at local time lt. Scenes in one R.GROUP_OF group share one continuous push-in,
    so cutting between same-layout scenes never snaps the zoom back."""
    groups = getattr(R, "GROUP_OF", {}) or {}
    scenes = [l["scene"] for l in R.LINES]
    g = groups.get(scenes[i])
    a = b = i
    if g is not None:
        while a > 0 and groups.get(scenes[a - 1]) == g:
            a -= 1
        while b < len(scenes) - 1 and groups.get(scenes[b + 1]) == g:
            b += 1
    t0, t1 = R.STARTS[a], R.STARTS[b] + R.DURS[b]
    return 1 + PUSH * ease_io((R.STARTS[i] + lt - t0) / max(t1 - t0, 1e-6))


def apply(R):
    """Switch a render module (render_ldr as R) to the lab look."""
    S.background = background
    S.vignette = vignette
    S.keyword = CT.keyword
    S.put_keyword = CT.put_keyword
    R.XF = XF
    base_draw = R._draw

    def _draw(i, lt, dur, t):
        img = base_draw(i, lt, dur, t)
        z = zoom_at(R, i, lt) if hasattr(R, "STARTS") and hasattr(R, "LINES") else 1 + PUSH * ease_io(lt / max(dur, 1e-6))
        if z > 1.0005:
            W, H = img.size
            w, h = W / z, H / z
            img = img.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        return img

    def render_frame(i, lt, dur, t):
        img = _draw(i, lt, dur, t)
        hard = getattr(R, "HARD_CUT_INTO", set())
        if i > 0 and lt < R.XF and R.LINES[i].get("scene") not in hard:
            prev = _draw(i - 1, R.DURS[i - 1], R.DURS[i - 1], t)
            k = ease_io(lt / R.XF)
            if k < 0.97:            # the old picture softens and dims while it leaves
                prev = prev.filter(ImageFilter.GaussianBlur(6 * k))
            img = Image.blend(prev, img, k)
        lines = getattr(R, "LINES", None)
        if lines and getattr(R, "SUBTITLES", SUBTITLES):   # off by default for lab videos
            xf = 0.35           # subtitles swap quicker than the picture (no long double text)
            if i > 0 and lt < xf:
                k = ease_io(lt / xf)
                subtitle(img, lines[i - 1]["vo"], R.DURS[i - 1], R.DURS[i - 1], 1 - k)
                subtitle(img, lines[i]["vo"], lt, dur, k)
            else:
                subtitle(img, lines[i]["vo"], lt, dur)
        return img

    R._draw = _draw
    R.render_frame = render_frame
