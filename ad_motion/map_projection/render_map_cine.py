"""Cinematic version (motion style 3) of the Seksaa Tech "Map Projection & Datum" explainer.

Same script, voice, timing and scene animation as render_map.py (bright), restyled through theme overrides:
dark bokeh stage, glass panels, glowing pills/text, lit globe, dissolve + flash transitions, light leak, slow dolly,
grain/vignette (+ letterbox and in-bar subtitles in 16:9).

cd ad_motion && ../.venv/bin/python map_projection/render_map_cine.py      [HORIZONTAL=1 | FOURFIVE=1 | COVER=1 | STILLS=1]
Output: ~/Documents/Videos/seksaahub/map_projection/SeksaaTech_MapProjection_Datum_cine_<fmt>_KH.mp4
"""
import functools, math, pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "cinematic")]
import render_map as M  # noqa: E402  (sets the render_lib overrides: lines, VO dir, cues)
import cinematic_theme as C  # noqa: E402

R, B = M.R, M.B
W, H, HORIZ = M.W, M.H, M.HORIZ
OLD_INK, OLD_WHITE = M.INK, M.WHITE
RIM = (228, 218, 208)
GLASS = (30, 20, 30)


def _lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def _lighten(c, k=0.62): return tuple(int(v + (255 - v) * k) for v in c)


# ---------------------------------------------------------------- theme overrides (bright helpers -> cinematic look)
_text = B.text


@functools.lru_cache(maxsize=1024)
def text(txt, size, fill=OLD_INK, weight="Bold"):
    if fill == OLD_INK: fill = C.WARM_WHITE
    elif _lum(fill) < 115: fill = _lighten(fill)
    return _text(txt, size, fill, weight)


_box = B.box


def box(w, h, r, fill=OLD_WHITE, outline=OLD_INK, ow=B.OUT_W, shadow=B.SHADOW):
    """Same geometry as bright box (w+shadow, h+shadow), but glass/colour fill, thin light rim, no hard shadow."""
    S = 2; im = Image.new("RGBA", ((w + shadow) * S, (h + shadow) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((shadow * S, shadow * S, (w + shadow) * S - 1, (h + shadow) * S - 1), r * S, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow * S * 0.6)))
    f = (GLASS + (225,)) if fill == OLD_WHITE else (fill + (255,))
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=f, outline=(255, 255, 255, 110) if outline else None, width=max(2, ow // 2) * S)
    sh2 = Image.new("RGBA", im.size, (0, 0, 0, 0))                                                      # top sheen (own layer)
    ImageDraw.Draw(sh2).rounded_rectangle((S * 4, S * 4, w * S - S * 4, h * S * 0.45), r * S, fill=(255, 255, 255, 16))
    im.alpha_composite(sh2)
    return im.resize((w + shadow, h + shadow), Image.LANCZOS)


_pill = B.pill


@functools.lru_cache(maxsize=256)
def pill(label, size=46, fill=B.PINK, fg=OLD_WHITE, icon_name=None, icol=None):
    if icon_name: return _pill(label, size, fill, fg, icon_name, icol)
    ts = text(label, size, C.WARM_WHITE if _lum(fill) > 170 and fill != OLD_WHITE else (fg if fg != OLD_INK else C.WARM_WHITE))
    h = int(size * 1.9); pad = int(size * 0.75); w = ts.width - int(size * 0.6) + 2 * pad; g = 26
    im = Image.new("RGBA", (w + 2 * g, h + 2 * g), (0, 0, 0, 0))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((g, g, g + w, g + h), h // 2, fill=fill + (150,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(g * 0.6)))
    d = ImageDraw.Draw(im); dark = tuple(int(v * 0.55) for v in fill)
    d.rounded_rectangle((g, g, g + w, g + h), h // 2, fill=dark + (235,), outline=_lighten(fill, 0.35) + (230,), width=3)
    sh2 = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rounded_rectangle((g + 6, g + 4, g + w - 6, g + h * 0.45), h // 2, fill=(255, 255, 255, 24))
    im.alpha_composite(sh2)
    im.alpha_composite(ts, (g + pad - int(size * 0.3), g + (h - ts.height) // 2))
    return im


B.text, B.box, B.pill = text, box, pill
B.background = lambda size, t: C.background(size, t).convert("RGBA")
M.INK = RIM                         # outlines drawn straight with ImageDraw (globe, pins, maps) become light rims


# lit globe: shade + specular + atmosphere on top of the flat cartoon globe
_globe = M.globe


@functools.lru_cache(maxsize=8)
def _globe_light(r):
    n = int(r * 2.5); c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (xx - c) / r, (yy - c) / r; rr = np.sqrt(dx * dx + dy * dy)
    inside = rr <= 1.0
    shade = np.clip((dx * 0.55 + dy * 0.65 + 0.15), 0, 1) ** 1.3 * 0.75
    spec = np.exp(-(((dx + 0.38) ** 2 + (dy + 0.42) ** 2) / 0.06)) * 0.55
    atm = np.clip(1 - np.abs(rr - 1.02) / 0.09, 0, 1) ** 1.5
    a = np.zeros((n, n, 4), np.float32)
    a[..., 3] = np.where(inside, shade * 255, 0)                                   # dark side
    lay = Image.fromarray(a.astype(np.uint8), "RGBA")
    s = np.zeros((n, n, 4), np.float32); s[..., :3] = 255; s[..., 3] = np.where(inside, spec * 255, 0)
    t = np.zeros((n, n, 4), np.float32); t[..., 0], t[..., 1], t[..., 2] = 120, 200, 255; t[..., 3] = atm * 200
    lay.alpha_composite(Image.fromarray(s.astype(np.uint8), "RGBA"))
    lay.alpha_composite(Image.fromarray(t.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(r * 0.03)))
    return lay


def globe(img, cx, cy, r, rot, alpha=1.0, grid=True, eq=None, pm=None, squash=1.0):
    P = _globe(img, cx, cy, r, rot, alpha, grid, eq, pm, squash)
    M.put(img, _globe_light(int(r)), cx, cy, alpha=alpha)
    return P


M.globe = globe


# subtitles: glass box in 9:16; glowing text inside the bottom letterbox bar in 16:9
@functools.lru_cache(maxsize=256)
def caption_sprite(txt):
    if HORIZ: return C.title(txt, 38, C.WARM_WHITE, "SemiBold", 0.0, 0.5)
    t = text(txt, 44, OLD_INK, "SemiBold")
    bx = box(t.width + 40, t.height + 16, 24, OLD_WHITE, shadow=7).copy(); bx.alpha_composite(t, (20, 8)); return bx


R.caption_sprite = caption_sprite
if HORIZ:
    R.CAP = (W / 2, 1040)
    M.HEAD = (960, 150)                     # clear of the top letterbox bar


# ---------------------------------------------------------------- frames
KEY = (40, 90, 170)


def scene_frame(i, gt, tl):
    c = tl[i]; lt = gt - c["start"]
    img = C.background((W, H), gt).convert("RGBA")
    img = C.glow_spot(img, W / 2, H * 0.45, min(W, H) * 0.65, KEY, 0.35)
    M.SCENES[M.LINES[i]["scene"]](img, lt, c)
    img = C.sparks(img, lt, max(0.25, c["vs"]), W / 2, H * (0.42 if HORIZ else 0.36), 22, 1.6, seed=i + 3, spread=0.7)
    if not HORIZ: R.draw_caption(img, lt, c, M.LINES[i]["vo"])
    img = C.light_leak(img, gt, 9.0, (255, 140, 80), 0.25)
    return C.camera(img.convert("RGB"), 1.0 + 0.04 * C.ease_io(lt / c["dur"]), W / 2, H / 2, rot=0.3 * math.sin(gt * 0.3))


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]
        if bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else scene_frame(b, gt, tl)
            img = C.dissolve(A_, B_, k, 16, 0.3)
    if gt < 0.8: img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, C.ease_io(gt / 0.8))
    out = Image.fromarray(C.finish(img, int(gt * M.FPS))).convert("RGBA")
    if HORIZ: R.draw_caption(out, gt - tl[i]["start"], tl[i], M.LINES[i]["vo"])     # subtitles inside the letterbox bar
    return out.convert("RGB")


M.frame_at = frame_at                      # used by frame_45 (4:5) and stills
R.frame_at = frame_at                      # used by render_lib._render_chunk (9:16 / 16:9)
M.SHOT = M.frame_45 if M.FOURFIVE else frame_at
M.OUT_NAME = "SeksaaTech_MapProjection_Datum_cine"
M.D = D / "cine"                           # stills / temp parts apart from the bright render

if __name__ == "__main__":
    M.main()
