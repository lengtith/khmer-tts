"""3D-look helpers for the Atom lesson (dark 3D look, our own drawing): lit glossy spheres, a rotating nucleus cluster,
a soft electron cloud (no planet-style orbits), glowing electrons, dark space background, glass label chips.

Pure helpers: every function takes sizes in pixels and returns PIL RGBA sprites, or draws onto an RGBA canvas.
Colours follow the usual school convention: proton red (+), neutron grey (0), electron blue (-).
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D.parent / "cinematic")]
import quantum_theme as Q  # noqa: E402  (text with symbol fallback, pill, put, easing)
import cinematic_theme as C  # noqa: E402  (blur_in, dissolve, film finish)

PROTON = (226, 58, 52)
NEUTRON = (168, 172, 182)
ELECTRON = (70, 150, 255)
COPPER = (214, 120, 64)
IRON = (140, 150, 166)
OXYGEN = (226, 70, 60)
HYDROGEN = (236, 238, 244)
CLOUD = (70, 130, 255)
CLOUD_EDGE = (150, 110, 255)
INK = (236, 240, 250)
DIM = (150, 160, 184)
GREEN = (60, 200, 120)
GOLD = (255, 196, 110)
BG_DEEP = (3, 4, 10)
BG_MID = (12, 18, 40)
LIGHT = np.array([-0.45, -0.6, 0.66]) / np.linalg.norm([-0.45, -0.6, 0.66])

clamp, seg, ease_out, ease_io, pop = Q.clamp, Q.seg, Q.ease_out, Q.ease_io, Q.pop


# ---------------------------------------------------------------- spheres
@functools.lru_cache(maxsize=512)
def sphere(r, col, gloss=1.0, rim=(90, 140, 255), dim=1.0):
    """Lit glossy sphere sprite of radius r (key light top-left, cool rim light, soft contact edge)."""
    r = max(2, int(r)); S = 2 * r + 4; ss = 2
    n = S * ss; c = n / 2; R = r * ss
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - c + 0.5) / R, (yy - c + 0.5) / R
    d2 = x * x + y * y
    inside = d2 <= 1.0
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lam = np.clip(x * LIGHT[0] + y * LIGHT[1] + z * LIGHT[2], 0, 1)
    h = np.array([LIGHT[0], LIGHT[1], LIGHT[2] + 1.0]); h /= np.linalg.norm(h)
    spec = np.clip(x * h[0] + y * h[1] + z * h[2], 0, 1) ** 40 * 0.9 * gloss
    rimk = np.clip(1 - z, 0, 1) ** 3 * np.clip(x * 0.3 + y * 0.6 + 0.6, 0, 1) * 0.55
    base = np.array(col, np.float32)
    rgb = base * (0.22 + 0.85 * lam)[..., None] * dim + np.array(rim, np.float32) * rimk[..., None] + 255 * spec[..., None]
    a = np.clip((1.0 - np.sqrt(d2)) * R, 0, 1)                    # 1-px antialiased edge
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA").resize((S, S), Image.LANCZOS)


@functools.lru_cache(maxsize=256)
def glow(r, col, strength=0.8):
    """Soft additive-looking halo sprite (alpha-composited on the dark background)."""
    r = max(2, int(r)); S = 4 * r
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2)
    a = np.clip(1 - d, 0, 1) ** 2.2 * 255 * strength
    out = np.dstack([np.full((S, S, 3), col, np.float32), a]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def electron(img, x, y, r, alpha=1.0, label=False):
    """Glowing electron: halo + small bright sphere (+ optional minus sign)."""
    Q.put(img, glow(r * 2.2, ELECTRON, 0.75), x, y, alpha=alpha)
    Q.put(img, sphere(r, ELECTRON, rim=(170, 210, 255)), x, y, alpha=alpha)
    if label:
        Q.put(img, Q.text("−", int(r * 1.5), INK), x, y - r * 0.05, alpha=alpha)


# ---------------------------------------------------------------- nucleus
@functools.lru_cache(maxsize=16)
def cluster(n_p, n_n, seed=3):
    """3D positions (unit = one nucleon radius) of a packed nucleus: relaxed ball, kinds 'p'/'n' mixed evenly."""
    n = n_p + n_n
    rng = np.random.default_rng(seed)
    P = rng.normal(size=(n, 3)) * 0.6
    for _ in range(400):                                   # repel to spacing 2 (touching), pull to the centre
        d = P[:, None, :] - P[None, :, :]
        dist = np.linalg.norm(d, axis=2) + np.eye(n)
        push = np.clip(1.9 - dist, 0, None) / dist
        P += 0.25 * (d * push[..., None]).sum(1) - 0.03 * P
    P -= P.mean(0)
    order = np.argsort(np.linalg.norm(P, axis=1))
    kinds = ["p" if (i * n_p) // n != ((i + 1) * n_p) // n else "n" for i in range(n)]   # spread p through n
    out = [None] * n
    for k, i in zip(kinds, order):
        out[i] = k
    return [tuple(p) for p in P], out


def _rot(P, ay, ax):
    cy, sy, cx, sx = math.cos(ay), math.sin(ay), math.cos(ax), math.sin(ax)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    x, z = x * cy + z * sy, -x * sy + z * cy
    y, z = y * cx - z * sx, y * sx + z * cx
    return np.stack([x, y, z], 1)


def nucleus(img, cx, cy, size, t, n_p=6, n_n=6, spin=0.35, marks=(0.0, 0.0), hi=(0.0, 0.0), alpha=1.0, seed=3):
    """Draw a rotating nucleus centred at (cx, cy); `size` = nucleon radius in px.
    marks=(proton_k, neutron_k) fades in '+' / '0' on the front nucleons; hi=(p, n) brightens that kind (glow)."""
    P, kinds = cluster(n_p, n_n, seed)
    P = _rot(np.array(P), t * spin + 0.6, 0.35 + 0.15 * math.sin(t * 0.4))
    order = np.argsort(P[:, 2])                            # far (negative z) first
    zmax = max(1e-6, np.abs(P[:, 2]).max())
    for i in order:
        x, y, z = P[i]
        persp = 1 + 0.06 * z
        px, py = cx + x * size * persp, cy + y * size * persp
        r = size * persp
        k = kinds[i]
        dim = 0.75 + 0.25 * (z / zmax + 1) / 2
        col = PROTON if k == "p" else NEUTRON
        h = hi[0] if k == "p" else hi[1]
        if h > 0.01:
            Q.put(img, glow(r * 1.6, col, 0.55), px, py, alpha=alpha * h)
        Q.put(img, sphere(r, col, dim=round(dim, 2)), px, py, alpha=alpha)
        mk = marks[0] if k == "p" else marks[1]
        if mk > 0.01 and z > -0.2 * zmax and r > 14:
            Q.put(img, Q.text("+" if k == "p" else "0", int(r * 1.15), (255, 255, 255)), px, py - r * 0.04, alpha=alpha * mk)


# ---------------------------------------------------------------- electron cloud
@functools.lru_cache(maxsize=12)
def cloud(R, seed=5):
    """Soft volumetric electron-cloud sprite (blue core, violet edge, lumpy like a probability density)."""
    R = int(R); S = int(R * 2.6)
    rng = np.random.default_rng(seed)
    lo = Image.fromarray((rng.random((48, 48)) * 255).astype(np.uint8), "L").resize((S, S), Image.BICUBIC)
    noise = np.asarray(lo.filter(ImageFilter.GaussianBlur(S / 40)), np.float32) / 255
    noise2 = np.asarray(Image.fromarray((rng.random((14, 14)) * 255).astype(np.uint8), "L").resize((S, S), Image.BICUBIC),
                        np.float32) / 255
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / R
    dens = np.exp(-(r ** 2) * 1.6) * (0.55 + 0.45 * noise) * (0.7 + 0.5 * noise2)
    dens *= np.clip(1.25 - r, 0, 1) ** 0.7
    dens = np.clip(dens / dens.max(), 0, 1)
    edge = np.clip(r * 1.2, 0, 1)[..., None]
    col = np.array(CLOUD, np.float32) * (1 - edge) + np.array(CLOUD_EDGE, np.float32) * edge
    col = col * (0.75 + 0.5 * dens[..., None])
    a = dens ** 1.15 * 210
    out = np.dstack([np.clip(col, 0, 255), a]).astype(np.uint8)
    return Image.fromarray(out, "RGBA").filter(ImageFilter.GaussianBlur(R / 60))


def electron_cloud(img, cx, cy, R, t, alpha=1.0, glow_k=0.0):
    """Two counter-rotating cloud layers + a breathing scale; glow_k brightens it (scene 04)."""
    R = int(R // 8 * 8 + 8)
    br = 1 + 0.025 * math.sin(t * 1.3)
    Q.put(img, cloud(R, 5), cx, cy, scale=br, alpha=alpha * 0.85, rot=(t * 4) % 360)
    Q.put(img, cloud(R, 9), cx, cy, scale=0.86 * br, alpha=alpha * 0.6, rot=(-t * 6) % 360)
    if glow_k > 0.01:
        Q.put(img, glow(R * 0.8, CLOUD, 0.5), cx, cy, alpha=alpha * glow_k)


def electron_paths(n, seed=11):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(0.35, 0.8), rng.uniform(0.6, 1.4), rng.uniform(0.5, 1.2), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
            for _ in range(n)]


def electron_pos(path, t, cx, cy, R):
    """A wandering spot inside the cloud (not a planet orbit): smooth 2D Lissajous with radius drift."""
    rad, f1, f2, p1, p2 = path
    rr = R * rad * (0.85 + 0.15 * math.sin(t * 0.7 + p2))
    return cx + rr * math.cos(t * f1 + p1), cy + rr * 0.92 * math.sin(t * f2 + p2)


# ---------------------------------------------------------------- background / finish / transition
@functools.lru_cache(maxsize=4)
def _bg(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    k = np.clip(r / 0.7, 0, 1)[..., None] ** 0.8
    base = np.array(BG_MID, np.float32) * (1 - k) + np.array(BG_DEEP, np.float32) * k
    rng = np.random.default_rng(2)
    a = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(a)
    for _ in range(int(W * H / 9000)):                     # faint dust / far stars
        x, y = rng.uniform(0, W), rng.uniform(0, H); v = int(rng.uniform(30, 90))
        d.point((x, y), fill=(v, v + 10, v + 30, 255))
    return a


def _bokeh(W, H, n=14, seed=4):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 90), rng.uniform(0.08, 0.2), rng.uniform(0.3, 1)) for _ in range(n)]


def background(size, t):
    W, H = size
    img = _bg(W, H).copy()
    for i, (x, y, r, a, sp) in enumerate(_bokeh(W, H)):
        x = (x + 10 * t * sp) % (W + 200) - 100; y = (y - 6 * t * sp + 10 * math.sin(t * 0.3 + i)) % (H + 200) - 100
        Q.put(img, glow(r, (90, 130, 255) if i % 3 else (150, 110, 255), 1.0), x, y, alpha=a)
    return img


@functools.lru_cache(maxsize=4)
def _vig(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.5 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.4, 0, 1)
    return v[..., None]


@functools.lru_cache(maxsize=6)
def _grain(W, H, s):
    return np.random.default_rng(s).normal(0, 3.5, (H, W, 1)).astype(np.float32)


def finish(img, frame):
    """Vignette + light grain (no letterbox: labels use the full frame). Returns PIL RGB."""
    W, H = img.size
    a = np.asarray(img.convert("RGB"), np.float32) * _vig(W, H) + _grain(W, H, frame % 6)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def transition(A, B, k):
    return C.dissolve(A, B, k, blur=10)


# ---------------------------------------------------------------- labels
@functools.lru_cache(maxsize=256)
def chip(label, col, size=34, sub=None):
    """Glass label: dark translucent panel, coloured left bar + border, white text (optional grey second line)."""
    t1 = Q.text(label, size, INK)
    t2 = Q.text(sub, int(size * 0.7), DIM, "Regular") if sub else None
    w = max(t1.width, t2.width if t2 else 0) + int(size * 1.4)
    h = t1.height + (t2.height + int(size * 0.2) if t2 else 0) + int(size * 0.8)
    ss = 2
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rad = int(size * 0.45) * ss
    d.rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), rad, fill=(14, 20, 40, 205), outline=col + (230,), width=3 * ss)
    d.rounded_rectangle((int(size * 0.3) * ss, int(size * 0.35) * ss, int(size * 0.45) * ss, h * ss - int(size * 0.35) * ss),
                        ss * 3, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS)
    im.alpha_composite(t1, (int(size * 0.85), int(size * 0.4)))
    if t2:
        im.alpha_composite(t2, (int(size * 0.85), int(size * 0.4) + t1.height + int(size * 0.2)))
    return im


def leader(img, a, b, col, k=1.0, width=3):
    """Thin line from a to b (drawn up to fraction k) with a dot at the target."""
    if k <= 0.01: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bx, by = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
    d.line((a[0], a[1], bx, by), fill=col + (220,), width=width)
    if k > 0.98:
        d.ellipse((b[0] - 6, b[1] - 6, b[0] + 6, b[1] + 6), fill=col + (255,))
    img.alpha_composite(lay)


def ring(img, cx, cy, r, col, k=1.0, width=3, alpha=1.0):
    """Dashed highlight ring drawn on with k."""
    if k <= 0.01: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    n = 48
    for i in range(int(n * k)):
        if i % 2: continue
        a0 = i / n * 360 - 90
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 360 / n, fill=col + (int(230 * alpha),), width=width)
    img.alpha_composite(lay)


def pop_chip(img, spr, x, y, lt, t0, anchor="c"):
    """Chip pops in at t0 (back-ease scale + fade). anchor 'l' = x is the left edge, 'r' = right edge."""
    if lt < t0: return 0.0
    k = pop(lt, t0, 0.45); a = ease_out(seg(lt, t0, t0 + 0.25))
    cx = x + spr.width / 2 if anchor == "l" else x - spr.width / 2 if anchor == "r" else x
    Q.put(img, spr, cx, y, scale=max(0.01, k), alpha=a)
    return a
