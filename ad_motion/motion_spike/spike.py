"""THROWAWAY spike: one 10 s 'forward bias' moment in 3 motion styles, to pick a direction.

cd ad_motion && ../.venv/bin/python motion_spike/spike.py [clean|bright|cinematic ...]   (STILLS=1 -> pngs only)
"""
import math, os, pathlib, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).parent
FONT = str(D.parent / "fonts" / "KantumruyPro.ttf")
OUT = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/Motion_Style_Samples")
W, H, FPS, DUR = 1920, 1080, 30, 10.0

# ------------------------------------------------------------------ motion curves
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, t0, t1): return clamp((t - t0) / (t1 - t0))
def ease_out(x): return 1 - (1 - x) ** 3
def ease_io(x): return x * x * (3 - 2 * x)
def back(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def spring(x, f=1.6, d=5.5):
    """0 -> 1 with a natural overshoot and settle (x in seconds since start)."""
    if x <= 0: return 0.0
    return 1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x)

def font(sz): return ImageFont.truetype(FONT, sz)

# ------------------------------------------------------------------ shared story geometry
L, R, TOP, BOT = 560, 1360, 380, 760
DIODE = (960, BOT)          # on the bottom wire; current runs right -> left, stripe (cathode) on the left
LAMP = (960, TOP)
BATT = (L, (TOP + BOT) // 2)
# current path (conventional, from battery +): up the left wire, across the top, down the right, back along the bottom
PATH = [(L, BATT[1] - 70), (L, TOP), (R, TOP), (R, BOT), (L, BOT), (L, BATT[1] + 70)]
_seg = [math.dist(PATH[i], PATH[i + 1]) for i in range(len(PATH) - 1)]
_tot = sum(_seg)

def along(u):
    d = (u % 1.0) * _tot
    for i, s in enumerate(_seg):
        if d <= s:
            k = d / s; (x0, y0), (x1, y1) = PATH[i], PATH[i + 1]
            return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        d -= s
    return PATH[-1]

def partial(frac):
    """Polyline of the wire drawn up to frac of its length."""
    d, pts = frac * _tot, [PATH[0]]
    for i, s in enumerate(_seg):
        if d >= s: pts.append(PATH[i + 1]); d -= s
        else:
            k = d / s; (x0, y0), (x1, y1) = PATH[i], PATH[i + 1]
            pts.append((x0 + (x1 - x0) * k, y0 + (y1 - y0) * k)); break
    return pts

def gaps(pts, holes):
    """Split a polyline so it is not drawn through the parts (diode body, lamp, battery)."""
    out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = max(2, int(math.dist(pts[i], pts[i + 1]) / 6))
        cur = []
        for j in range(n + 1):
            p = (x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n)
            inside = any(abs(p[0] - hx) < hw and abs(p[1] - hy) < hh for hx, hy, hw, hh in holes)
            if inside:
                if len(cur) > 1: out.append(cur)
                cur = []
            else: cur.append(p)
        if len(cur) > 1: out.append(cur)
    return out

HOLES = [(DIODE[0], DIODE[1], 120, 60), (LAMP[0], LAMP[1], 52, 60), (BATT[0], BATT[1], 60, 70)]
def hidden(x, y): return any(abs(x - hx) < hw and abs(y - hy) < hh for hx, hy, hw, hh in HOLES)

# timeline (same story in every style)
T_TITLE, T_DIODE, T_WIRE0, T_WIRE1, T_FLOW, T_CAP = 0.3, 0.5, 1.4, 3.2, 3.6, 5.2
def flow_level(t): return ease_out(seg(t, T_FLOW, T_FLOW + 1.2))

KH_TITLE, EN_TITLE = "ភ្ជាប់ទិសត្រូវ", "FORWARD BIAS"
KH_CAP = "ចរន្តហូរពី អាណូត ទៅ កាតូត"

# ------------------------------------------------------------------ image helpers
def radial(w, h, cx, cy, r, c0, c1):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1)[..., None]
    return Image.fromarray((np.array(c0) * (1 - k) + np.array(c1) * k).astype(np.uint8), "RGB")

def add(base, layer, strength=1.0):
    """Additive blend (light): base RGB + layer RGB*alpha."""
    b = np.asarray(base, np.float32)
    l = np.asarray(layer, np.float32)
    rgb, a = l[..., :3], l[..., 3:4] / 255 if l.shape[2] == 4 else 1
    return Image.fromarray(np.clip(b + rgb * a * strength, 0, 255).astype(np.uint8), "RGB")

def bloom(base, layer, radius, strength):
    return add(base, layer.filter(ImageFilter.GaussianBlur(radius)), strength)

def camera(img, zoom, cx=W / 2, cy=H / 2, rot=0.0):
    """Zoom about (cx, cy) and keep the frame filled."""
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
    w, h = W / zoom, H / zoom
    x0, y0 = clamp(cx - w / 2, 0, W - w), clamp(cy - h / 2, 0, H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def text_layer(txt, sz, fill, tracking=0, anchor="mm", xy=(W / 2, 140)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font(sz)
    if tracking:
        tw = sum(d.textlength(ch, font=f) for ch in txt) + tracking * (len(txt) - 1)
        x = xy[0] - tw / 2
        for ch in txt:
            d.text((x, xy[1]), ch, font=f, fill=fill, anchor="lm"); x += d.textlength(ch, font=f) + tracking
    else:
        d.text(xy, txt, font=f, fill=fill, anchor=anchor)
    return lay

def fade(lay, a):
    if a >= 1: return lay
    r, g, b, al = lay.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * clamp(a)))))

def blur_in(lay, k, max_r=18, dy=40):
    """Text arriving: blur -> sharp, rising dy px, fading in."""
    k = clamp(k)
    if k <= 0: return None
    out = lay.filter(ImageFilter.GaussianBlur(max_r * (1 - k))) if k < 1 else lay
    out = out.transform(out.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy * (1 - k)), resample=Image.BICUBIC)
    return fade(out, k)

def cylinder(length, radius, body, stripe=None, stripe_x=(0.12, 0.26), light=(-0.35, -0.75), spec=0.9, rim=None):
    """A shaded 3D-looking cylinder (diode body) as RGBA, axis horizontal."""
    h, w = 2 * radius, length
    yy = (np.arange(h, dtype=np.float32) - radius + 0.5) / radius
    ny = yy; nz = np.sqrt(np.clip(1 - ny ** 2, 0, 1))
    lx, ly = light; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
    diff = np.clip(ny * ly + nz * lz, 0, 1)
    rv = 2 * diff * nz - lz                                         # reflection toward the viewer
    sp = np.clip(rv, 0, 1) ** 40 * spec
    col = np.zeros((h, w, 3), np.float32) + np.array(body, np.float32)
    if stripe:
        a, b = int(stripe_x[0] * w), int(stripe_x[1] * w)
        col[:, a:b] = stripe
    shade = (0.18 + 0.82 * diff)[:, None, None]
    img = col * shade + (sp[:, None, None] * 255)
    if rim:
        rimk = (np.clip(np.abs(ny) - 0.72, 0, 1) / 0.28) ** 2
        img += rimk[:, None, None] * np.array(rim, np.float32)
    xs = (np.arange(w, dtype=np.float32) + 0.5) / w                  # rounded-ish ends
    endk = np.clip(np.minimum(xs, 1 - xs) * w / (radius * 0.55), 0, 1)
    alpha = (np.clip(nz * 3, 0, 1)[:, None] * endk[None, :] ** 0.6 * 255)
    rgba = np.dstack([np.clip(img, 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")

def leads(d, col, width, y=BOT, x0=DIODE[0] - 230, x1=DIODE[0] + 230):
    d.line((x0, y, x1, y), fill=col, width=width)


# ================================================================== STYLE 1: CLEAN (Apple-style)
def frame_clean(t):
    bg = radial(W, H, W * 0.5, H * 0.42, 1250, (26, 34, 66), (5, 7, 16))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    # thin wire, drawn on with a soft lead
    wf = ease_io(seg(t, T_WIRE0, T_WIRE1))
    for part in gaps(partial(wf), HOLES):
        d.line(part, fill=(210, 222, 255, 230), width=4, joint="curve")
        g.line(part, fill=(90, 150, 255, 255), width=10, joint="curve")
    # battery: two plates
    bk = spring(t - T_WIRE0 + 0.2, 1.4, 6)
    if bk > 0:
        x, y = BATT
        s = bk
        d.line((x - 46 * s, y - 14, x + 46 * s, y - 14), fill=(235, 240, 255, 255), width=6)
        d.line((x - 26 * s, y + 14, x + 26 * s, y + 14), fill=(235, 240, 255, 255), width=10)
        d.text((x + 70, y - 20), "+", font=font(44), fill=(255, 210, 120, int(255 * clamp(bk))), anchor="mm")
        d.text((x + 70, y + 22), "−", font=font(44), fill=(150, 190, 255, int(255 * clamp(bk))), anchor="mm")
    # lamp
    fl = flow_level(t)
    lk = spring(t - T_WIRE1 + 0.3, 1.5, 6)
    if lk > 0:
        x, y = LAMP; r = 34 * lk
        d.ellipse((x - r, y - r, x + r, y + r), outline=(220, 230, 255, 255), width=4,
                  fill=(255, 214, 120, int(230 * fl)))
        if fl > 0:
            g.ellipse((x - 90, y - 90, x + 90, y + 90), fill=(255, 190, 90, int(255 * fl)))
    # diode: glossy black capsule, silver band, blue rim, scale-in on a spring
    dk = spring(t - T_DIODE, 1.3, 5)
    if dk > 0:
        leads(d, (200, 205, 215, 255), 6)
        cyl = cylinder(220, 46, (24, 24, 30), stripe=(205, 210, 220), rim=(60, 110, 255), spec=1.0)
        cw, ch = max(1, int(cyl.width * dk)), max(1, int(cyl.height * dk))
        lay.alpha_composite(cyl.resize((cw, ch), Image.BICUBIC), (int(DIODE[0] - cw / 2), int(DIODE[1] - ch / 2)))
        sh = seg(t, 1.0, 1.9)                                       # light sheen sweeps across once
        if 0 < sh < 1:
            sx = DIODE[0] - 140 + 280 * ease_io(sh)
            sheen = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sheen).polygon([(sx - 10, BOT - 46), (sx + 22, BOT - 46), (sx + 2, BOT + 46), (sx - 30, BOT + 46)],
                                          fill=(255, 255, 255, 120))
            mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle(
                (DIODE[0] - 110, BOT - 46, DIODE[0] + 110, BOT + 46), 40, fill=255)
            sheen.putalpha(Image.fromarray(np.minimum(np.asarray(sheen.split()[3]), np.asarray(mask))))
            lay.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(4)))
        if fl > 0:
            g.rounded_rectangle((DIODE[0] - 120, BOT - 52, DIODE[0] + 120, BOT + 52), 50, outline=(80, 140, 255, int(200 * fl)), width=8)
    # current: small cyan dots with fading trails
    if fl > 0:
        for i in range(16):
            for k, (dt, a) in enumerate(((0, 1.0), (0.012, 0.45), (0.024, 0.2))):
                x, y = along(i / 16 + 0.11 * (t - T_FLOW) - dt)
                if hidden(x, y): continue
                r = 7 - 2 * k
                d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 230, 255, int(255 * a * fl)))
                g.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(60, 170, 255, int(160 * a * fl)))
    img = bloom(bg, glow, 22, 0.9)
    img = img.convert("RGBA"); img.alpha_composite(lay)
    # titles: blur-in and rise
    for lay_t, k in ((text_layer(KH_TITLE, 76, (255, 255, 255, 255), xy=(W / 2, 150)), seg(t, T_TITLE, T_TITLE + 0.8)),
                     (text_layer(EN_TITLE, 26, (150, 175, 230, 255), tracking=10, xy=(W / 2, 228)), seg(t, T_TITLE + 0.25, T_TITLE + 1.05))):
        tl = blur_in(lay_t, ease_out(k), 16, 30)
        if tl: img.alpha_composite(tl)
    ck = seg(t, T_CAP, T_CAP + 0.7)
    if ck > 0:
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle((W / 2 - 330, 900, W / 2 + 330, 980), 40, fill=(255, 255, 255, 26), outline=(255, 255, 255, 60), width=2)
        cd.text((W / 2, 940), KH_CAP, font=font(40), fill=(235, 240, 255, 255), anchor="mm")
        img.alpha_composite(blur_in(cap, ease_out(ck), 12, 20))
    # slow, continuous push-in
    return camera(img.convert("RGB"), 1.0 + 0.08 * ease_io(t / DUR), W / 2, H * 0.55)


# ================================================================== STYLE 2: BRIGHT (colorful explainer)
INK = (30, 35, 64)
def frame_bright(t):
    img = Image.new("RGB", (W, H), (255, 244, 224))
    d0 = ImageDraw.Draw(img)
    # drifting soft blobs = depth layers (parallax: far ones move less)
    for (bx, by, br, col, sp) in ((170, 160, 150, (255, 226, 190), 6), (1760, 930, 190, (208, 238, 230), 10),
                                  (1720, 150, 110, (255, 214, 220), 14), (190, 950, 120, (222, 228, 255), 9)):
        x = bx + sp * math.sin(t * 0.6 + bx); y = by + sp * math.cos(t * 0.5 + by)
        d0.ellipse((x - br, y - br, x + br, y + br), fill=col)
    img = img.convert("RGBA")
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s = ImageDraw.Draw(shadow)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    OFF = 10                                                       # hard flat shadow offset
    # thick wire with rounded ends
    wf = ease_io(seg(t, T_WIRE0, T_WIRE1))
    for part in gaps(partial(wf), HOLES):
        s.line([(x + OFF, y + OFF) for x, y in part], fill=INK + (60,), width=16, joint="curve")
        d.line(part, fill=(32, 178, 170, 255), width=16, joint="curve")
    # battery: chunky, bounces in
    bk = back(seg(t, T_WIRE0 - 0.3, T_WIRE0 + 0.35))
    if bk > 0:
        x, y = BATT; w2, h2 = 58 * bk, 88 * bk
        s.rounded_rectangle((x - w2 + OFF, y - h2 + OFF, x + w2 + OFF, y + h2 + OFF), 18, fill=INK + (60,))
        d.rounded_rectangle((x - w2, y - h2, x + w2, y + h2), 18, fill=(255, 190, 40, 255), outline=INK + (255,), width=6)
        d.rounded_rectangle((x - w2, y - h2, x + w2, y - h2 * 0.25), 18, fill=(255, 120, 60, 255), outline=INK + (255,), width=6)
        d.text((x, y - h2 * 0.62), "+", font=font(int(52 * bk) + 1), fill=(255, 255, 255, 255), anchor="mm")
        d.text((x, y + h2 * 0.4), "−", font=font(int(52 * bk) + 1), fill=INK + (255,), anchor="mm")
    # lamp: pops, then shines with rotating rays
    fl = flow_level(t)
    lk = back(seg(t, T_WIRE1 - 0.2, T_WIRE1 + 0.3))
    if lk > 0:
        x, y = LAMP; r = 46 * lk
        if fl > 0:
            for k in range(10):
                a = k * math.pi / 5 + t * 0.8
                r0, r1 = 70, 70 + 46 * fl
                d.line((x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a)),
                       fill=(255, 170, 40, 255), width=10)
        s.ellipse((x - r + OFF, y - r + OFF, x + r + OFF, y + r + OFF), fill=INK + (60,))
        on = tuple(int(c0 + (c1 - c0) * fl) for c0, c1 in zip((235, 235, 240), (255, 222, 70)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=on + (255,), outline=INK + (255,), width=6)
    # diode: flat capsule, drops in with squash & stretch
    k = seg(t, T_DIODE, T_DIODE + 0.55)
    if k > 0:
        drop = (1 - ease_out(k)) * -260
        sq = 1 + 0.25 * math.sin(clamp((t - T_DIODE - 0.45) / 0.35) * math.pi) * (k >= 1 or t - T_DIODE > 0.45)
        w2, h2 = 120 * sq, 50 / sq
        cx, cy = DIODE[0], DIODE[1] + drop
        d.line((cx - 230, cy, cx - w2, cy), fill=(150, 155, 175, 255), width=12)
        d.line((cx + w2, cy, cx + 230, cy), fill=(150, 155, 175, 255), width=12)
        s.rounded_rectangle((cx - w2 + OFF, cy - h2 + OFF, cx + w2 + OFF, cy + h2 + OFF), 40, fill=INK + (60,))
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), 40, fill=(56, 64, 120, 255), outline=INK + (255,), width=6)
        d.rectangle((cx - w2 * 0.62, cy - h2 + 3, cx - w2 * 0.38, cy + h2 - 3), fill=(245, 245, 250, 255))
        d.ellipse((cx + w2 * 0.2, cy - h2 * 0.55, cx + w2 * 0.6, cy - h2 * 0.25), fill=(255, 255, 255, 90))
    # current: candy dots that squash along the wire
    if fl > 0:
        for i in range(12):
            x, y = along(i / 12 + 0.1 * (t - T_FLOW))
            if hidden(x, y): continue
            r = 13 * fl * (1 + 0.15 * math.sin(t * 9 + i))
            col = (255, 92, 138) if i % 2 else (255, 200, 40)
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=INK + (255,), width=4)
    img.alpha_composite(shadow); img.alpha_composite(lay)
    # title in a pill that pops (scale overshoot)
    pk = back(seg(t, T_TITLE, T_TITLE + 0.5), 2.2)
    if pk > 0:
        pill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); p = ImageDraw.Draw(pill)
        p.rounded_rectangle((W / 2 - 300 + 8, 96 + 8, W / 2 + 300 + 8, 204 + 8), 54, fill=INK + (255,))
        p.rounded_rectangle((W / 2 - 300, 96, W / 2 + 300, 204), 54, fill=(255, 92, 138, 255), outline=INK + (255,), width=6)
        p.text((W / 2, 150), KH_TITLE, font=font(64), fill=(255, 255, 255, 255), anchor="mm")
        p.text((W / 2, 248), EN_TITLE, font=font(30), fill=INK + (255,), anchor="mm")
        sc = max(0.01, pk)
        pill = pill.transform(pill.size, Image.AFFINE, (1 / sc, 0, W / 2 * (1 - 1 / sc), 0, 1 / sc, 160 * (1 - 1 / sc)),
                              resample=Image.BICUBIC)
        img.alpha_composite(pill)
    ck = back(seg(t, T_CAP, T_CAP + 0.45))
    if ck > 0:
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(cap)
        y0 = 1080 - 170 * ck
        c.rounded_rectangle((W / 2 - 360 + 8, y0 + 8, W / 2 + 360 + 8, y0 + 96), 30, fill=INK + (255,))
        c.rounded_rectangle((W / 2 - 360, y0, W / 2 + 360, y0 + 88), 30, fill=(255, 255, 255, 255), outline=INK + (255,), width=6)
        c.text((W / 2, y0 + 44), KH_CAP, font=font(42), fill=INK + (255,), anchor="mm")
        img.alpha_composite(cap)
    # opening circle wipe
    wk = ease_io(seg(t, 0, 0.6))
    if wk < 1:
        m = Image.new("L", (W, H), 0); r = 1200 * wk
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
        bgc = Image.new("RGBA", (W, H), (255, 92, 138, 255)); bgc.paste(img, (0, 0), m); img = bgc
    return camera(img.convert("RGB"), 1.03 + 0.025 * math.sin(t * 0.7), W / 2, H / 2)


# ================================================================== STYLE 3: CINEMATIC (3D look, film)
_rng = np.random.default_rng(7)
_BOKEH = [(_rng.uniform(0, W), _rng.uniform(0, H * 0.75), _rng.uniform(18, 60), _rng.uniform(0.2, 0.6)) for _ in range(26)]
def frame_cinematic(t):
    bg = radial(W, H, W * 0.62, H * 0.2, 1500, (48, 34, 30), (4, 4, 6))
    # out-of-focus background lights (bokeh) drifting slowly = depth of field
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = ImageDraw.Draw(bok)
    for i, (x, y, r, a) in enumerate(_BOKEH):
        x += 14 * t * (0.5 + a)
        col = (255, 170, 90) if i % 3 else (120, 170, 255)
        b.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(90 * a),))
    img = add(bg, bok.filter(ImageFilter.GaussianBlur(9)), 1.0).convert("RGBA")
    # glossy floor line + reflection space
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    wf = ease_io(seg(t, T_WIRE0, T_WIRE1))
    for part in gaps(partial(wf), HOLES):
        d.line(part, fill=(120, 95, 70, 255), width=7, joint="curve")          # copper
        d.line([(x, y - 2) for x, y in part], fill=(230, 180, 120, 160), width=2)
    bk = ease_out(seg(t, T_WIRE0 - 0.4, T_WIRE0 + 0.4))
    if bk > 0:
        bat = cylinder(150, 54, (40, 40, 44), stripe=(190, 120, 40), stripe_x=(0.0, 0.3), light=(-0.3, -0.8))
        bat = bat.rotate(90, expand=True)
        lay.alpha_composite(fade(bat, bk), (BATT[0] - bat.width // 2, BATT[1] - bat.height // 2))
    fl = flow_level(t)
    lk = ease_out(seg(t, T_WIRE1 - 0.4, T_WIRE1 + 0.4))
    if lk > 0:
        x, y = LAMP
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(int(60 + 195 * fl), int(50 + 150 * fl), int(40 + 60 * fl), int(255 * lk)),
                  outline=(200, 190, 170, int(200 * lk)), width=3)
        if fl > 0:
            g.ellipse((x - 85, y - 85, x + 85, y + 85), fill=(255, 150, 60, int(170 * fl)))
    # hero: the diode as a lit 3D object with a floor reflection
    dk = ease_out(seg(t, T_DIODE, T_DIODE + 1.4))
    if dk > 0:
        d.line((DIODE[0] - 260, BOT, DIODE[0] + 260, BOT), fill=(175, 175, 182, int(255 * dk)), width=8)
        cyl = cylinder(250, 54, (22, 22, 26), stripe=(196, 198, 206), stripe_x=(0.12, 0.24), light=(-0.45, -0.7), spec=1.2,
                       rim=(255, 150, 80))
        x0, y0 = DIODE[0] - cyl.width // 2, BOT - cyl.height // 2
        lay.alpha_composite(fade(cyl, dk), (x0, y0))
        refl = cyl.transpose(Image.FLIP_TOP_BOTTOM).resize((cyl.width, cyl.height // 2)).filter(ImageFilter.GaussianBlur(4))
        ramp = Image.linear_gradient("L").resize(refl.size).point(lambda v: int((255 - v) * 0.25 * dk))
        refl.putalpha(Image.fromarray(np.minimum(np.asarray(refl.split()[3]), np.asarray(ramp))))
        lay.alpha_composite(refl, (x0, y0 + cyl.height + 4))
        if fl > 0:
            g.rounded_rectangle((DIODE[0] - 130, BOT - 60, DIODE[0] + 130, BOT + 60), 60, fill=(255, 120, 40, int(120 * fl)))
    # current: hot sparks with motion streaks
    if fl > 0:
        for i in range(14):
            u = i / 14 + 0.12 * (t - T_FLOW)
            x, y = along(u); px, py = along(u - 0.014)
            if hidden(x, y) or hidden(px, py): continue
            d.line((px, py, x, y), fill=(255, 210, 150, int(230 * fl)), width=5)
            g.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(255, 140, 50, int(255 * fl)))
    img = bloom(img.convert("RGB"), glow, 30, 1.1).convert("RGBA")
    img.alpha_composite(lay)
    img = bloom(img.convert("RGB"), glow, 8, 0.5)
    # light leak drifting across
    lk2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lx = -300 + 2400 * (t / DUR)
    ImageDraw.Draw(lk2).ellipse((lx - 500, -400, lx + 500, 500), fill=(255, 120, 40, 70))
    img = add(img, lk2.filter(ImageFilter.GaussianBlur(160)), 1.0).convert("RGBA")
    # titles: wide-tracked, slow fade + blur
    for lay_t, k in ((text_layer(EN_TITLE, 30, (230, 205, 170, 255), tracking=22, xy=(W / 2, 262)), seg(t, 0.8, 2.2)),
                     (text_layer(KH_TITLE, 70, (255, 245, 230, 255), xy=(W / 2, 192)), seg(t, 0.4, 1.8))):
        tl = blur_in(lay_t, ease_io(k), 24, 0)
        if tl: img.alpha_composite(tl)
    ck = seg(t, T_CAP, T_CAP + 1.0)
    if ck > 0:
        tl = blur_in(text_layer(KH_CAP, 40, (240, 225, 200, 255), xy=(W / 2, 880)), ease_io(ck), 14, 0)
        img.alpha_composite(tl)
    # camera: slow dolly in toward the diode with a slight roll
    out = camera(img.convert("RGB"), 1.0 + 0.09 * ease_io(t / DUR), W / 2, H * 0.5 + 30 * ease_io(t / DUR),
                 rot=0.8 * math.sin(t * 0.35))
    # film grain, vignette, letterbox
    a = np.asarray(out, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.55 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.35, 0, 1)
    a = a * vig[..., None] + np.random.default_rng(int(t * FPS)).normal(0, 7, (H, W, 1))
    bar = int(H * 0.09)
    a[:bar] = 0; a[H - bar:] = 0
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


STYLES = {"clean": frame_clean, "bright": frame_bright, "cinematic": frame_cinematic}


def _render(args):
    style, i, tmp = args
    STYLES[style](i / FPS).save(f"{tmp}/{i:05d}.png")


def main():
    styles = [a for a in sys.argv[1:] if a in STYLES] or list(STYLES)
    OUT.mkdir(parents=True, exist_ok=True)
    for n, style in enumerate(styles, 1):
        if os.environ.get("STILLS"):
            for t in (1.0, 2.5, 4.5, 7.5):
                STYLES[style](t).save(D / f"still_{style}_{t}.png")
            continue
        num = list(STYLES).index(style) + 1
        with tempfile.TemporaryDirectory() as tmp:
            with ProcessPoolExecutor(8) as ex:
                list(ex.map(_render, [(style, i, tmp) for i in range(int(DUR * FPS))]))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(OUT / f"{num}_{style}.mp4")], check=True)
        print("wrote", OUT / f"{num}_{style}.mp4", flush=True)


if __name__ == "__main__":
    main()
