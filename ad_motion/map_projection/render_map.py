"""Seksaa Tech "Map Projection & Datum" explainer: Khmer VO (Maly, tutorial), motion style 2 `bright`.

cd ad_motion && ../.venv/bin/python map_projection/render_map.py              -> 9:16
              HORIZONTAL=1 ../.venv/bin/python map_projection/render_map.py -> 16:9
  STILLS=1 [ONLY=03,04] [PCTS=0.3,0.8] -> map_projection/out/stills_<fmt>/<id>_<pct>.jpg
Source: Notion page "Map ផែនទី" (R&D). Script (user-updated v1): ~/Documents/Videos/seksaahub/map_projection/MapProjection_Datum_Script_KH.md
Facts: Greenland ~2.17 M km2 vs Africa ~30.4 M km2 (~14x); Phnom Penh 11.56 N 104.92 E; Cambodia (102.3-107.6 E) lies in UTM zone 48N.
FOURFIVE=1 -> 4:5; COVER=1 -> cover PNG.
"""
import functools, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

D = pathlib.Path(__file__).resolve().parent
ROOT = D.parent
sys.path[:0] = [str(ROOT), str(ROOT / "iinvited_lib"), str(ROOT / "ldr")]
import render_lib as R  # noqa: E402
import contact  # noqa: E402
import music  # noqa: E402
from render_lib import B, sfx, put, pop, seg, ease_out, ease_io, INK, WHITE, GOLD, MINT, SKY, LILAC, ORANGE, PINK  # noqa: E402

HORIZ, W, H, FPS = R.HORIZ, R.W, R.H, R.FPS
NAVY = (8, 43, 81)
BRAND_GOLD = (233, 162, 48)
RED = (235, 70, 60)
GREEN = (40, 170, 100)
GREY = (200, 192, 185)
BUBBLE = (120, 200, 255)
LINES = json.loads((D / "script.json").read_text())
R.LINES = LINES
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", ROOT / "voices" / "maly" / "map_projection" / "vo"))
R.END_HOLD = 3.2
OUT_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/map_projection"
OUT_NAME = "SeksaaTech_MapProjection_Datum"
LOGO = ROOT / "assets" / "seksaa_logo.jpg"

if HORIZ:
    HEAD = (960, 120); SC = (960, 540)
else:
    HEAD = (540, 330); SC = (540, 960)
CX = W / 2


# ---------------------------------------------------------------- timing / small helpers
def pt(c, lid, phrase, after=None):
    """Local time when `phrase` is spoken (char-proportional); `after` = search only after that phrase."""
    txt = next(l for l in LINES if l["id"] == lid)["vo"].replace(" ", "")
    s = 0
    if after:
        j = txt.find(after.replace(" ", ""))
        s = j + len(after.replace(" ", "")) if j >= 0 else 0
    i = txt.find(phrase.replace(" ", ""), s)
    return c["vs"] + (i / max(1, len(txt)) * c["vo"] if i >= 0 else 0.0)


def fade_out(lt, t0, d=0.35): return 1 - seg(lt, t0, t0 + d)
def bob(lt, i, amp=6): return amp * math.sin(lt * 2.2 + i * 1.3)


def head(img, lt, t0, txt, fill, fg=WHITE, xy=None, size=None, alpha=1.0):
    k = pop(lt, t0)
    put(img, B.pill(txt, size or (50 if HORIZ else 52), fill, fg), *(xy or HEAD), scale=k, rot=-2 * (1 - k), alpha=alpha)


@functools.lru_cache(maxsize=128)
def label(txt, size=34, fill=INK, weight="Bold"): return B.text(txt, size, fill, weight)


@functools.lru_cache(maxsize=64)
def card(lines, w, fill=WHITE, size=40, sub=None, sub_size=30, icon_key=None, pad=28):
    """White rounded card with ink outline: optional icon on the left (icon_key = ('num', n, col) or (name, s, col))."""
    icon_spr = None
    if icon_key is not None:
        icon_spr = num_badge(*icon_key[1:]) if icon_key[0] == "num" else icon_tile(*icon_key)
    ts = [B.text(t, size, INK) for t in lines]
    ss = B.text(sub, sub_size, (110, 90, 100), "SemiBold") if sub else None
    th = sum(t.height for t in ts) + (ss.height + 4 if ss else 0)
    ih = icon_spr.height if icon_spr is not None else 0
    h = max(th, ih) + 2 * pad
    bx = B.box(w, h, 30, fill).copy()
    x = pad + (icon_spr.width + 22 if icon_spr is not None else 0)
    if icon_spr is not None: bx.alpha_composite(icon_spr, (pad, (h - icon_spr.height) // 2))
    y = (h - th) // 2
    for t in ts: bx.alpha_composite(t, (x, y)); y += t.height
    if ss: bx.alpha_composite(ss, (x, y + 4))
    return bx


@functools.lru_cache(maxsize=8)
def num_badge(n, col):
    num = B.box(110, 110, 55, col).copy(); t = B.text(n, 60, WHITE); num.alpha_composite(t, ((110 - t.width) // 2, (110 - t.height) // 2 - 4))
    return num


@functools.lru_cache(maxsize=4)
def logo_spr(s):
    lg = Image.open(LOGO).convert("RGB").resize((s, s), Image.LANCZOS)
    bx = B.box(s + 30, s + 30, 34, WHITE).copy(); bx.paste(lg, (15, 15)); return bx


# ---------------------------------------------------------------- sprites
@functools.lru_cache(maxsize=64)
def bubble(r, empty=False, txt=None, tsize=40):
    """Glossy soap bubble: light-blue fill, ink outline, white highlight; optional label inside."""
    S = 2; R_ = int(r * S); n = 2 * R_ + 20
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    d.ellipse((c - R_, c - R_, c + R_, c + R_), fill=BUBBLE + (110 if empty else 170,), outline=INK + (255,), width=6 * S)
    d.arc((c - R_ * 0.72, c - R_ * 0.72, c + R_ * 0.72, c + R_ * 0.72), 200, 250, fill=(255, 255, 255, 230), width=int(R_ * 0.09))
    d.ellipse((c - R_ * 0.55, c - R_ * 0.62, c - R_ * 0.38, c - R_ * 0.45), fill=(255, 255, 255, 240))
    im = im.resize((n // S, n // S), Image.LANCZOS)
    if txt:
        t = B.text(txt, tsize, INK); im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


@functools.lru_cache(maxsize=16)
def coin_box(s, txt="$"):
    bx = B.box(s, s, s // 6, GOLD).copy()
    t = B.text(txt, int(s * 0.5), INK); bx.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 - 4))
    return bx


@functools.lru_cache(maxsize=16)
def pop_burst(r):
    """Cartoon 'POP!' splash: starburst + droplets."""
    im = B.starburst(r, n=12, fill=WHITE, inner=0.62).copy()
    t = B.text("POP!", int(r * 0.48), RED); im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


@functools.lru_cache(maxsize=32)
def icon_tile(name, s, fill):
    bx = B.box(s, s, s // 4, fill).copy()
    S = s * 3; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255); lw = S // 18
    if name == "chip":
        d.rounded_rectangle((S * .26, S * .26, S * .74, S * .74), S * .06, outline=w, width=lw)
        d.rectangle((S * .38, S * .38, S * .62, S * .62), fill=w)
        for k in range(3):
            o = S * (.34 + .16 * k)
            for a, b in (((o, S * .1), (o, S * .26)), ((o, S * .74), (o, S * .9)), ((S * .1, o), (S * .26, o)), ((S * .74, o), (S * .9, o))):
                d.line((a, b), fill=w, width=lw)
    elif name == "server":
        for k in range(3):
            y = S * (.16 + .24 * k); d.rounded_rectangle((S * .18, y, S * .82, y + S * .19), S * .04, outline=w, width=lw)
            d.ellipse((S * .66, y + S * .07, S * .72, y + S * .13), fill=w)
    elif name == "debt":
        d.ellipse((S * .2, S * .3, S * .8, S * .9), fill=w); d.polygon([(S * .36, S * .32), (S * .5, S * .1), (S * .64, S * .32)], fill=w)
        t = B.text("$", int(S * .34), fill); im.alpha_composite(t, (int(S * .5 - t.width / 2), int(S * .6 - t.height / 2)))
    elif name == "bank":
        d.polygon([(S * .5, S * .1), (S * .9, S * .32), (S * .1, S * .32)], fill=w)
        for x in (.22, .42, .58, .78): d.rectangle((S * (x - .05), S * .38, S * (x + .05), S * .74), fill=w)
        d.rectangle((S * .1, S * .78, S * .9, S * .88), fill=w)
    elif name == "house":
        d.polygon([(S * .5, S * .12), (S * .9, S * .48), (S * .1, S * .48)], fill=w); d.rectangle((S * .22, S * .48, S * .78, S * .86), fill=w)
        d.rectangle((S * .44, S * .62, S * .56, S * .86), fill=fill + (255,))
    elif name == "globe":
        d.ellipse((S * .12, S * .12, S * .88, S * .88), outline=w, width=lw); d.ellipse((S * .34, S * .12, S * .66, S * .88), outline=w, width=lw // 1)
        d.line((S * .12, S * .5, S * .88, S * .5), fill=w, width=lw)
    elif name == "ai":
        t = B.text("AI", int(S * .46), (255, 255, 255)); im.alpha_composite(t, (int(S * .5 - t.width / 2), int(S * .5 - t.height / 2)))
    elif name == "up":
        d.line((S * .2, S * .78, S * .46, S * .5, S * .6, S * .62, S * .84, S * .26), fill=w, width=lw * 2, joint="curve")
        d.polygon([(S * .88, S * .18), (S * .9, S * .42), (S * .68, S * .26)], fill=w)
    elif name == "down":
        d.line((S * .16, S * .22, S * .42, S * .5, S * .56, S * .38, S * .84, S * .74), fill=w, width=lw * 2, joint="curve")
        d.polygon([(S * .9, S * .84), (S * .66, S * .82), (S * .86, S * .6)], fill=w)
    elif name == "crowd":
        for x, y, r in ((.3, .36, .12), (.7, .36, .12), (.5, .3, .14)):
            d.ellipse((S * (x - r), S * (y - r), S * (x + r), S * (y + r)), fill=w)
            d.pieslice((S * (x - r * 1.8), S * (y + r * 1.2), S * (x + r * 1.8), S * (y + r * 5)), 180, 360, fill=w)
    else:
        ic = B.icon(name, int(S * .7), (255, 255, 255)); im.alpha_composite(ic, ((S - ic.width) // 2, (S - ic.height) // 2))
    im = im.resize((int(s * .78), int(s * .78)), Image.LANCZOS)
    bx.alpha_composite(im, ((s - im.width) // 2 - 3, (s - im.height) // 2 - 3))
    return bx


# ---------------------------------------------------------------- geography helpers
OCEAN = (110, 185, 245); LAND = (120, 200, 120); ORANGE_F = (255, 150, 40)
AFRICA = [(-17, 21), (-10, 30), (-5, 36), (10, 37), (20, 33), (32, 31), (35, 28), (43, 12), (51, 12), (40, -5), (40, -15),
          (35, -25), (27, -34), (18, -35), (12, -18), (9, -2), (5, 5), (-8, 5), (-17, 14)]
GREENLAND = [(-73, 78), (-60, 82), (-40, 83.5), (-20, 82), (-18, 77), (-22, 70), (-32, 66), (-43, 60), (-50, 64), (-55, 70),
             (-60, 76), (-70, 77)]
CAMBODIA = [(102.3, 13.6), (102.6, 14.4), (103.5, 14.4), (104.8, 14.4), (105.6, 14.4), (106.0, 14.3), (106.5, 14.6),
            (107.5, 14.5), (107.6, 13.5), (107.5, 12.3), (106.4, 11.7), (105.9, 11.1), (105.0, 10.9), (104.4, 10.4),
            (103.6, 10.5), (103.0, 11.3), (102.9, 11.8), (102.5, 12.5)]
BLOBS = [(-100, 45, 32, 18), (-60, -15, 18, 22), (20, 5, 22, 26), (90, 45, 45, 18), (135, -25, 16, 10), (10, 52, 14, 8)]


def merc(lat): return math.log(math.tan(math.pi / 4 + math.radians(max(-85, min(85, lat))) / 2))
def eqa(lat): return math.sin(math.radians(lat))


def globe(img, cx, cy, r, rot, alpha=1.0, grid=True, eq=None, pm=None, squash=1.0):
    """Orthographic cartoon globe: ocean disc, land blobs, lat/lon grid; rot = central longitude (deg)."""
    S = 2; R_ = int(r * S); n = 2 * R_ + 40
    lay = Image.new("RGBA", (n, int(n * squash) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = n / 2; cyy = lay.height / 2
    def P(lon, lat):
        lam = math.radians(lon - rot); ph = math.radians(lat)
        z = math.cos(ph) * math.cos(lam)
        return (c + R_ * math.cos(ph) * math.sin(lam), cyy - R_ * squash * math.sin(ph)), z
    d.ellipse((c - R_, cyy - R_ * squash, c + R_, cyy + R_ * squash), fill=OCEAN + (255,))
    for lon0, lat0, w, h in BLOBS:
        pts = []; vis = True
        for k in range(24):
            a = 2 * math.pi * k / 24
            (x, y), z = P(lon0 + w * math.cos(a), lat0 + h * math.sin(a) * (1 + 0.15 * math.sin(3 * a)))
            if z < 0: vis = False
            pts.append((x, y))
        if vis: d.polygon(pts, fill=LAND + (255,))
    for poly, col in ((AFRICA, LAND), (GREENLAND, (235, 245, 250))):
        pts = [P(lo, la) for lo, la in poly]
        if all(z > 0 for _, z in pts): d.polygon([p for p, _ in pts], fill=col + (255,), outline=INK + (180,))
    if grid:
        for lat in range(-60, 90, 30):
            seg_ = [P(lo, lat) for lo in range(-180, 181, 5)]
            d.line([p for p, z in seg_ if z > 0], fill=(255, 255, 255, 150), width=2 * S)
        for lon in range(-180, 180, 30):
            seg_ = [P(lon, la) for la in range(-90, 91, 5)]
            d.line([p for p, z in seg_ if z > 0], fill=(255, 255, 255, 150), width=2 * S)
    if eq is not None and eq > 0:
        seg_ = [P(lo, 0) for lo in range(-180, 181, 3)]
        d.line([p for p, z in seg_ if z > 0], fill=RED + (int(255 * eq),), width=5 * S)
    if pm is not None and pm > 0:
        seg_ = [P(0, la) for la in range(-90, 91, 3)]
        d.line([p for p, z in seg_ if z > 0], fill=GOLD + (int(255 * pm),), width=5 * S)
    d.ellipse((c - R_, cyy - R_ * squash, c + R_, cyy + R_ * squash), outline=INK + (255,), width=6 * S)
    lay = lay.resize((lay.width // S, lay.height // S), Image.LANCZOS)
    put(img, lay, cx, cy, alpha=alpha)
    return lambda lon, lat: ((lambda p: (cx + (p[0][0] / S - lay.width / 2), cy + (p[0][1] / S - lay.height / 2), p[1]))(P(lon, lat)))


def blob_shape(img, cx, cy, r, k_lumpy, col=LAND, axes=0.0, sq=0.86, txt=None):
    """Geoid (lumpy) -> Ellipsoid (smooth, flattened) as k_lumpy goes 1 -> 0; axes = alpha of a/b axis lines."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); pts = []
    for k in range(120):
        a = 2 * math.pi * k / 120
        rr = r * (1 + k_lumpy * (0.07 * math.sin(5 * a) + 0.05 * math.cos(3 * a + 1) + 0.03 * math.sin(9 * a)))
        pts.append((cx + rr * math.cos(a), cy + rr * sq * math.sin(a)))
    d.polygon(pts, fill=col + (255,), outline=INK + (255,), width=7)
    if axes > 0:
        a8 = int(255 * axes)
        d.line((cx, cy, cx + r, cy), fill=RED + (a8,), width=6); d.line((cx, cy, cx, cy - r * sq), fill=NAVY + (a8,), width=6)
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=INK + (a8,))
    img.alpha_composite(lay)


def pin(img, x, y, col, k=1.0, txt=None, size=34):
    if k <= 0: return
    s = 70; im = Image.new("RGBA", (s * 2, int(s * 2.8)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 2 * s - 10, 2 * s - 10), fill=col + (255,), outline=INK + (255,), width=8)
    d.polygon([(28, s + 40), (2 * s - 28, s + 40), (s, int(s * 2.7))], fill=col + (255,), outline=INK + (255,))
    d.ellipse((10, 10, 2 * s - 10, 2 * s - 10), fill=col + (255,), outline=INK + (255,), width=8)
    d.ellipse((s - 22, s - 22, s + 22, s + 22), fill=WHITE + (255,))
    im = im.resize((s, int(s * 1.4)), Image.LANCZOS)
    put(img, im, x, y - im.height / 2 + 6, scale=k)
    if txt: put(img, B.pill(txt, size, col), x, y - im.height - 30, scale=k)


@functools.lru_cache(maxsize=4)
def padlock(s):
    S = s * 3; im = Image.new("RGBA", (S, int(S * 1.25)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ow = S // 18
    d.arc((S * .22, S * .02, S * .78, S * .6), 180, 360, fill=INK + (255,), width=ow * 2)
    d.line((S * .22, S * .3, S * .22, S * .5), fill=INK + (255,), width=ow * 2); d.line((S * .78, S * .3, S * .78, S * .5), fill=INK + (255,), width=ow * 2)
    d.rounded_rectangle((S * .1, S * .45, S * .9, S * 1.2), S * .1, fill=GOLD + (255,), outline=INK + (255,), width=ow)
    d.ellipse((S * .43, S * .7, S * .57, S * .84), fill=INK + (255,)); d.rectangle((S * .47, S * .8, S * .53, S * .98), fill=INK + (255,))
    return im.resize((s, int(s * 1.25)), Image.LANCZOS)


def world_map(img, lt, x0, y0, s, morph, lon0=-80, lon1=62, latmin=-38, latmax=84, hl=0.0):
    """Cylindrical map of Greenland + Africa: morph 0 = Mercator, 1 = equal-area (Lambert cylindrical). s px/rad."""
    def Y(lat): return (1 - morph) * merc(lat) + morph * eqa(lat)
    ytop, ybot = Y(latmax), Y(latmin)
    w = math.radians(lon1 - lon0) * s; h = (ytop - ybot) * s
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 - 14, y0 - 14, x0 + w + 14, y0 + h + 14), 20, fill=OCEAN + (255,), outline=INK + (255,), width=6)
    for lat in (-30, 0, 30, 60):
        y = y0 + (ytop - Y(lat)) * s; d.line((x0, y, x0 + w, y), fill=(255, 255, 255, 120), width=2)
    def P(lo, la): return (x0 + math.radians(lo - lon0) * s, y0 + (ytop - Y(la)) * s)
    for poly, col in ((AFRICA, LAND), (GREENLAND, (240, 248, 252))):
        d.polygon([P(*q) for q in poly], fill=col + (255,), outline=(RED if hl > 0 else INK) + (255,), width=6 if hl > 0 else 4)
    img.alpha_composite(lay)
    return P, w, h


# ---------------------------------------------------------------- scenes
def s_hook(img, lt, c):
    lid = "00"
    gx, gy = (CX - 450, SC[1] - 40) if HORIZ else (CX, SC[1] - 340)
    globe(img, gx, gy + bob(lt, 0, 6), 210 if HORIZ else 230, 20 + lt * 18, alpha=pop(lt, 0.3))
    tf = pt(c, lid, "សំប៉ែត")
    k = pop(lt, tf)
    mx, my = (CX + 330, SC[1] - 40) if HORIZ else (CX, SC[1] + 150)
    if k > 0:
        mp = B.box(520, 300, 24, OCEAN).copy(); dd = ImageDraw.Draw(mp)
        for lon0, lat0, w, h in BLOBS:
            x = 260 + lon0 * 1.35; y = 150 - lat0 * 1.5
            dd.ellipse((x - w * 1.3, y - h * 1.4, x + w * 1.3, y + h * 1.4), fill=LAND + (255,))
        for i in range(1, 6): dd.line((i * 86, 6, i * 86, 294), fill=(255, 255, 255, 120), width=2)
        put(img, mp, mx, my, scale=k, rot=-3 * (1 - k))
        put(img, label("→" if HORIZ else "↓", 90, INK), *((CX - 140, SC[1] - 40) if HORIZ else (CX, SC[1] - 70)), scale=k)
    tq = pt(c, lid, "ឃ្លាត")
    if lt > tq:
        pin(img, mx - 60, my + 10, RED, pop(lt, tq)); pin(img, mx + 60, my - 20, NAVY, pop(lt, tq + 0.25))
        put(img, B.pill("? m", 40, GOLD, INK), mx, my + 110, scale=pop(lt, tq + 0.4))
    tt = pt(c, lid, "ថ្ងៃនេះ")
    put(img, B.pill("Map Projection & Datum", 56 if HORIZ else 52, PINK), CX, (880 if HORIZ else SC[1] + 470), scale=pop(lt, tt))


def s_shape(img, lt, c):
    lid = "01"
    head(img, lt, 0.2, "Shape of the Earth", NAVY)
    te = pt(c, lid, "អេលីបសូអ៊ីដ"); tb = pt(c, lid, "ប៉ោង"); tg = pt(c, lid, "ជីអូអ៊ីដ")
    cx, cy, r = (CX, SC[1] - 20, 300) if HORIZ else (CX, SC[1] - 120, 330)
    lumpy = 1 - ease_io(seg(lt, te, te + 1.2))
    sq = 1 - 0.14 * ease_io(seg(lt, tb, tb + 0.8))
    blob_shape(img, cx, cy, r * pop(lt, 0.4), lumpy, axes=ease_io(seg(lt, te + 1.0, te + 1.6)), sq=sq)
    if lt > tb and lt < te + 0.5:
        k = pop(lt, tb) * fade_out(lt, te)
        put(img, label("←", 80, RED), cx - r - 60, cy, scale=k); put(img, label("→", 80, RED), cx + r + 60, cy, scale=k)
    if tg <= lt < te + 0.3: put(img, B.pill("Geoid · រាងពិត", 44, ORANGE, INK), cx, cy + r + (40 if HORIZ else 70), scale=pop(lt, tg) * fade_out(lt, te))
    if lt >= te: put(img, B.pill("Ellipsoid · គំរូគណិតវិទ្យា", 44, MINT), cx, cy + r * sq + (40 if HORIZ else 70), scale=pop(lt, te))
    ka = ease_io(seg(lt, te + 1.2, te + 1.7))
    if ka > 0:
        put(img, label("a", 50, RED), cx + r / 2, cy - 34, alpha=ka); put(img, label("b", 50, NAVY), cx + 34, cy - r * sq / 2, alpha=ka)


def s_latlon(img, lt, c):
    lid = "02"
    head(img, lt, 0.2, "Latitude & Longitude", NAVY)
    teq = pt(c, lid, "អេក្វាទ័រ"); tpm = pt(c, lid, "មេរីឌានដើម"); tpp = pt(c, lid, "ភ្នំពេញ")
    rot = 40 * (1 - ease_io(seg(lt, tpm - 0.6, tpm + 0.4))) + 0 + 105 * ease_io(seg(lt, tpp - 0.8, tpp + 0.6))
    gx, gy, r = (CX - 300, SC[1] + 10, 330) if HORIZ else (CX, SC[1] - 120, 360)
    P = globe(img, gx, gy, r, rot - 0.0, eq=ease_io(seg(lt, teq, teq + 0.5)), pm=ease_io(seg(lt, tpm, tpm + 0.5)) * fade_out(lt, tpp - 0.5))
    lx, ly = (CX + 420, SC[1] - 180) if HORIZ else (CX, SC[1] + 330)
    put(img, B.pill("Latitude · រយៈទទឹង", 40, RED), lx, ly, scale=pop(lt, teq))
    put(img, B.pill("Longitude · រយៈបណ្ដោយ", 40, GOLD, INK), lx, ly + 110, scale=pop(lt, tpm))
    if tpm < lt < tpp:
        x, y, z = P(0, 51.5); pin(img, x, y, GOLD, pop(lt, tpm + 0.3), "Greenwich", 30)
    if lt >= tpp:
        x, y, z = P(104.9, 11.6); pin(img, x, y, PINK, pop(lt, tpp + 0.3), "Phnom Penh", 30)
        put(img, B.pill("11.56° N · 104.92° E", 40, NAVY), lx, ly + 220, scale=pop(lt, tpp + 0.6))


def s_datum(img, lt, c):
    lid = "03"
    head(img, lt, 0.2, "Datum", PINK)
    tl_ = pt(c, lid, "ចាក់សោ"); t0 = pt(c, lid, "លេខសូន្យ")
    cx, cy, r = (CX - 220, SC[1] + 10, 300) if HORIZ else (CX, SC[1] - 120, 330)
    blob_shape(img, cx, cy, r, 1.0, (150, 210, 140))
    drop = 1 - ease_out(seg(lt, 0.6, tl_ + 0.2))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = cx + 160 * drop, cy - 260 * drop
    d.ellipse((ox - r * 1.02, oy - r * 0.88, ox + r * 1.02, oy + r * 0.88), outline=NAVY + (255,), width=9)
    img.alpha_composite(lay)
    put(img, label("Ellipsoid", 40, NAVY), ox, oy - r * 0.88 - 40)
    put(img, padlock(110), cx + r * 0.95, cy - r * 0.7, scale=pop(lt, tl_ + 0.2), rot=-8)
    if lt > t0:
        put(img, B.box(26, 26, 13, RED, shadow=0), cx, cy, scale=pop(lt, t0))
        put(img, B.pill("0 · origin", 38, RED), cx, cy + 70, scale=pop(lt, t0 + 0.15))
    put(img, B.pill("Datum = ellipsoid + where it sits", 36, NAVY), *((CX + 420, SC[1] + 300) if HORIZ else (CX, SC[1] + 370)), scale=pop(lt, tl_ + 0.6))


def s_dtypes(img, lt, c):
    lid = "04"
    head(img, lt, 0.2, "Local vs Global datum", NAVY)
    tl_ = pt(c, lid, "ដាទុំក្នុងតំបន់"); tg = pt(c, lid, "ដាទុំសកល")
    for j, (t, ttl, sub, col, off, rr) in enumerate(((tl_, "Local Datum", "Indian 1960 · old Cambodia maps", ORANGE, (60, -40), 0.72),
                                                    (tg, "Global Datum", "WGS84 · GPS", MINT, (0, 0), 1.0))):
        k = pop(lt, t)
        if k <= 0: continue
        cx, cy = ((CX - 430 + 860 * j, SC[1] - 30) if HORIZ else (CX, SC[1] - 300 + 520 * j)); r = 190 if HORIZ else 170
        blob_shape(img, cx, cy, r * k, 1.0, (170, 215, 160))
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        ex, ey, er = cx + off[0], cy + off[1], r * rr
        d.ellipse((ex - er * 1.03, ey - er * 0.88, ex + er * 1.03, ey + er * 0.88), outline=col + (int(255 * k),), width=9)
        img.alpha_composite(lay)
        put(img, B.pill(ttl, 40, col, INK if col == ORANGE else WHITE), cx, cy + r + (50 if HORIZ else 40), scale=k)
        put(img, label(sub, 32, INK, "SemiBold"), cx, cy + r + (125 if HORIZ else 110), scale=k)


def s_shift(img, lt, c):
    lid = "05"
    head(img, lt, 0.2, "Same place, two datums", NAVY)
    tfix = pt(c, lid, "បម្លែង")
    w, h = (1100, 560) if HORIZ else (900, 800)
    mx, my = CX, SC[1] + (10 if HORIZ else -110)
    mp = B.box(w, h, 30, (240, 236, 226)).copy(); d = ImageDraw.Draw(mp)
    for i in range(1, 8): d.line((i * w / 8, 0, i * w / 8 - 40, h), fill=(255, 255, 255, 255), width=18)
    for i in range(1, 5): d.line((0, i * h / 5, w, i * h / 5 + 30), fill=(255, 255, 255, 255), width=18)
    d.ellipse((w * .58, h * .18, w * .82, h * .42), fill=(150, 210, 140, 255))
    put(img, mp, mx, my, scale=pop(lt, 0.3))
    ax, ay = mx - w * 0.18, my + h * 0.08; bx_, by_ = mx + w * 0.16, my - h * 0.12
    u = ease_io(seg(lt, tfix + 0.3, tfix + 1.3))
    pin(img, ax + (bx_ - ax) * u, ay + (by_ - ay) * u, ORANGE, pop(lt, 0.8), "Indian 1960", 30)
    pin(img, bx_, by_, MINT, pop(lt, 1.1), "WGS84", 30)
    if u < 0.5:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line((ax, ay + 10, bx_, by_ + 10), fill=RED + (255,), width=6)
        a = pop(lt, 1.5) * (1 - u * 2); img.alpha_composite(Image.fromarray((np.asarray(lay, np.float32) * [1, 1, 1, a]).astype(np.uint8), "RGBA"))
        put(img, B.pill("~ hundreds of metres", 36, RED), mx, my + h / 2 + 10, scale=pop(lt, 1.5) * (1 - u))
    put(img, B.pill("Datum transformation ✓".replace(" ✓", ""), 40, MINT, WHITE), mx, my + h / 2 + 10, scale=pop(lt, tfix + 1.3))


def s_project(img, lt, c):
    lid = "06"
    head(img, lt, 0.2, "Map Projection", PINK)
    to = pt(c, lid, "សំបកក្រូច"); tf = pt(c, lid, "សង្កត់")
    cy = SC[1] - (10 if HORIZ else 120)
    if lt < to:
        globe(img, CX, cy, 280 if HORIZ else 320, 10 + lt * 20, alpha=pop(lt, 0.4))
        put(img, label("3D → 2D", 70, NAVY), CX, cy + (330 if HORIZ else 400), scale=pop(lt, pt(c, lid, "ផ្ទៃរាបស្មើ")))
        return
    u = ease_io(seg(lt, tf, tf + 1.6)); n = 8; R0 = 280 if HORIZ else 300
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    gw = (2 * math.pi * R0 * 0.62) / n
    for i in range(n):
        pts = []
        for side in (-1, 1):
            rng_ = range(-90, 91, 6) if side == -1 else range(90, -91, -6)
            for la in rng_:
                ph = math.radians(la)
                lon = (-90 + 180 * (i + (0.5 + side * 0.5)) / n)            # sphere (front half) slice edges
                sx = CX + R0 * math.cos(ph) * math.sin(math.radians(lon)); sy = cy - R0 * math.sin(ph)
                fx = CX + (i - (n - 1) / 2) * gw * 1.05 + side * gw / 2 * math.cos(ph); fy = cy - R0 * 0.95 * ph / (math.pi / 2)
                pts.append((sx + (fx - sx) * u, sy + (fy - sy) * u))
        d.polygon(pts, fill=ORANGE_F + (255,), outline=INK + (255,), width=5)
    img.alpha_composite(lay)
    put(img, B.pill("rips & stretches", 42, RED), CX, cy + (330 if HORIZ else 380), scale=pop(lt, tf + 1.2))


def s_distort(img, lt, c):
    lid = "07"
    head(img, lt, 0.2, "Every flat map distorts", NAVY)
    items = (("ទំហំ", "Area", SKY), ("រាង", "Shape", PINK), ("ចម្ងាយ", "Distance", MINT), ("ទិសដៅ", "Direction", ORANGE))
    for i, (w, en, col) in enumerate(items):
        k = pop(lt, pt(c, lid, w) - 0.1)
        x, y = ((CX - 600 + i * 400, SC[1] - 120) if HORIZ else (CX - 220 + (i % 2) * 440, SC[1] - 330 + (i // 2) * 300))
        if k <= 0.01:
            put(img, B.box(150, 150, 75, col), x, y, scale=pop(lt, 0.4 + 0.15 * i), alpha=0.3); continue
        st = 1 + 0.5 * ease_io(seg(lt, pt(c, lid, w), pt(c, lid, w) + 0.8))
        circ = B.box(150, 150, 75, col).copy()
        put(img, circ, x, y, scale=k, sx=st, sy=1 / st)
        put(img, label(en, 40, INK), x, y + 130, scale=k)
    put(img, B.pill("No flat map is perfect", 44, RED), CX, (SC[1] + 260 if HORIZ else SC[1] + 360), scale=pop(lt, pt(c, lid, "គ្មាន")))


def s_ptypes(img, lt, c):
    lid = "08"
    tm = pt(c, lid, "មឺកាទ័រ"); tg = pt(c, lid, "ហ្គ្រីនឡែន"); t14 = pt(c, lid, "ដប់បួនដង")
    tea = pt(c, lid, "ប្លង់រក្សាផ្ទៃក្រឡា"); ted = pt(c, lid, "ប្លង់រក្សាចម្ងាយ")
    morph = ease_io(seg(lt, tea, tea + 1.4))
    title = "Mercator · keeps shape" if lt < tea else ("Equal-area · keeps size" if lt < ted else "Equidistant · keeps distance")
    head(img, lt, 0.2 if lt < tea else (tea if lt < ted else ted), title, NAVY if lt < tea else (MINT if lt < ted else ORANGE))
    s = 165 if HORIZ else 250
    def Y(lat): return (1 - morph) * merc(lat) + morph * eqa(lat)
    h = (Y(84) - Y(-38)) * s; w = math.radians(142) * s
    x0 = (CX - 520 if HORIZ else CX - w / 2); y0 = (SC[1] - h / 2 + 10 if HORIZ else SC[1] - 60 - h / 2)
    if lt < ted:
        P, w, h = world_map(img, lt, x0, y0, s, morph, hl=pop(lt, tg))
        if lt > tg:
            gx, gy = P(-42, 74); ax, ay = P(20, 5)
            put(img, B.pill("Greenland", 34, NAVY), gx, gy, scale=pop(lt, tg)); put(img, B.pill("Africa", 34, GREEN), ax, ay, scale=pop(lt, tg + 0.2))
        if lt > t14:
            put(img, B.pill("Africa ≈ 14 × Greenland".replace("≈", "~"), 40, RED), *((CX + 520, SC[1]) if HORIZ else (CX, y0 + h + 90)), scale=pop(lt, t14))
    else:
        k = pop(lt, ted); cx_, cy_ = CX, SC[1] - (20 if HORIZ else 120)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, rr in enumerate((90, 180, 270, 360)):
            rr *= k * (0.8 if HORIZ else 1.0); d.ellipse((cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr), outline=(ORANGE if i % 2 else SKY) + (255,), width=7)
        img.alpha_composite(lay)
        put(img, B.box(36, 36, 18, RED, shadow=0), cx_, cy_, scale=k)
        put(img, B.pill("true distance from the centre", 38, ORANGE, INK), CX, cy_ + (330 if HORIZ else 420), scale=pop(lt, ted + 0.3))


def s_utm(img, lt, c):
    lid = "09"
    head(img, lt, 0.2, "UTM · 60 zones × 6°", NAVY)
    t48 = pt(c, lid, "សែសិបប្រាំបី"); tw = pt(c, lid, "ដាប់ប៊លយូ")
    w, h = (1500, 560) if HORIZ else (1000, 520)
    x0, y0 = CX - w / 2, (SC[1] - h / 2 - 60 if HORIZ else SC[1] - 520)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=OCEAN + (255,), outline=INK + (255,), width=6)
    nz = int(60 * ease_io(seg(lt, 0.6, 2.4)))
    st = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    for z in range(1, nz):
        x = x0 + z * w / 60
        ds.line((x, y0, x, y0 + h), fill=(255, 255, 255, 140), width=2)
    img.alpha_composite(lay); lay = st; d = ds
    for lon0, lat0, bw, bh in BLOBS + [(105, 15, 8, 8), (22, 5, 22, 26)]:
        x = x0 + (lon0 + 180) / 360 * w; y = y0 + (90 - lat0) / 180 * h
        d.ellipse((x - bw / 360 * w * 1.2, y - bh / 180 * h * 1.2, x + bw / 360 * w * 1.2, y + bh / 180 * h * 1.2), fill=LAND + (255,))
    k48 = ease_io(seg(lt, t48, t48 + 0.4))
    if k48 > 0:
        zx = x0 + 47 * w / 60
        hl = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rectangle((zx, y0, zx + w / 60, y0 + h), fill=PINK + (int(200 * k48),), outline=INK + (255,), width=3)
        lay.alpha_composite(hl)
    img.alpha_composite(lay)
    if k48 > 0:
        bx, by = (CX - 480, SC[1] + 120) if HORIZ else (CX, SC[1] + 250)
        bw, bh = (380, 270) if HORIZ else (560, 400)
        box = B.box(bw, bh, 24, WHITE).copy(); dd = ImageDraw.Draw(box)
        def Q(lo, la): return (20 + (lo - 102) / 6 * (bw - 40), bh - 30 - (la - 9.5) / 6 * (bh - 60))
        dd.rectangle((20, 10, bw - 20, bh - 20), fill=(255, 200, 220, 255))
        dd.polygon([Q(*p) for p in CAMBODIA], fill=GOLD + (255,), outline=INK + (255,))
        t = B.text("102°E", 24, INK, "SemiBold"); box.alpha_composite(t, (24, bh - 50)); t = B.text("108°E", 24, INK, "SemiBold"); box.alpha_composite(t, (bw - 24 - t.width, bh - 50))
        put(img, box, bx, by, scale=pop(lt, t48 + 0.2))
        put(img, B.pill("Cambodia · Zone 48N", 40, PINK), bx, by - bh / 2 - 30, scale=pop(lt, t48 + 0.4))
        put(img, B.pill("WGS84", 40, MINT), bx + bw / 2 - 40, by + bh / 2 + 10, scale=pop(lt, tw))


def s_recap(img, lt, c):
    lid = "10"
    head(img, lt, 0.2, "Recap", GOLD, INK)
    L = (("អេលីបសូអ៊ីដ", "Ellipsoid", "គំរូរាងផែនដី", SKY), ("ដាទុំ", "Datum", "ភ្ជាប់ទៅផែនដីពិត", PINK),
         ("ប្លង់ផែនទី", "Map Projection", "មូល → សំប៉ែត", MINT))
    for i, (w, en, kh, col) in enumerate(L):
        k = pop(lt, pt(c, lid, w) - 0.1)
        y = SC[1] - (250 if HORIZ else 400) + i * (180 if HORIZ else 220)
        put(img, card((en,), 1000 if HORIZ else 860, WHITE, 46, kh, 32, ("num", str(i + 1), col)), CX - (180 if HORIZ else 0), y, scale=k)
    tg = pt(c, lid, "ជីភីអេស")
    px, py = (CX + 560, SC[1] - 60) if HORIZ else (CX, SC[1] + 330)
    k = pop(lt, tg)
    if k > 0:
        ph = B.box(170, 300, 30, WHITE).copy(); dd = ImageDraw.Draw(ph)
        dd.rectangle((14, 30, 156, 270), fill=OCEAN + (255,)); dd.ellipse((40, 90, 130, 170), fill=LAND + (255,))
        put(img, ph, px, py, scale=k); pin(img, px, py - 20, PINK, pop(lt, tg + 0.3))


def s_cta(img, lt, c):
    k = pop(lt, 0.1, 0.6, 2.4)
    lx, ly = ((560, 470) if HORIZ else (540, 620))
    put(img, B.with_shadow(logo_spr(300 if HORIZ else 330), 0), lx, ly + bob(lt, 0, 8), scale=k)
    put(img, B.text("Follow", 70, INK), *((1300, 330) if HORIZ else (540, 940)), scale=pop(lt, 0.3))
    put(img, B.text("Seksaa Tech", 120, NAVY), *((1300, 470) if HORIZ else (540, 1080)), scale=pop(lt, 0.6))
    put(img, B.pill("រៀនបច្ចេកវិទ្យាថ្មីៗ ជារៀងរាល់សប្តាហ៍", 38, BRAND_GOLD, INK), *((1300, 620) if HORIZ else (540, 1240)), scale=pop(lt, 0.9))
    kc = seg(lt, 1.2, 1.6)
    if kc > 0:
        ct = B.text(f"{contact.PHONE_LABEL}: {contact.PHONE}   ·   {contact.EMAIL_TECH}", 34 if HORIZ else 30, INK, "SemiBold")
        put(img, ct, *((W / 2, 860) if HORIZ else (540, 1400)), alpha=kc)
    B.confetti(img, lt, 0.7, *((1300, 470) if HORIZ else (540, 1080)), n=26, spread=0.9, seed=21)


SCENES = {"hook": s_hook, "shape": s_shape, "latlon": s_latlon, "datum": s_datum, "dtypes": s_dtypes, "shift": s_shift,
          "project": s_project, "distort": s_distort, "ptypes": s_ptypes, "utm": s_utm, "recap": s_recap, "cta": s_cta}
TRANS = {1: "wipe", 2: "slide", 3: "wipe", 4: "slide", 5: "slide", 6: "wipe", 7: "slide", 8: "wipe", 9: "slide", 10: "wipe", 11: "wipe"}
R.SCENES, R.TRANS = SCENES, TRANS


def frame_at(gt, tl):
    i = max(j for j, s in enumerate(tl) if s["start"] <= gt + 1e-9)
    img = R.scene_frame(i, gt, tl)
    for b in range(1, len(tl)):
        bt = tl[b]["start"]; kind = TRANS.get(b, "wipe")
        if kind != "none" and bt - R.XF / 2 <= gt < bt + R.XF / 2:
            k = (gt - (bt - R.XF / 2)) / R.XF
            A_ = R.scene_frame(b - 1, gt, tl) if i == b else img
            B_ = img if i == b else R.scene_frame(b, gt, tl)
            col = (SKY, MINT, PINK, GOLD)[b % 4]
            img = B.circle_wipe(A_, B_, k, col) if kind == "wipe" else B.slide_push(A_, B_, k)
    if gt < 0.5:
        m = Image.new("L", img.size, 0); r = math.hypot(W, H) / 2 * ease_io(gt / 0.5)
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
        bg = Image.new("RGB", img.size, NAVY); bg.paste(img, (0, 0), m); img = bg
    return B.camera(img, 1.02 + 0.012 * math.sin(gt * 0.7))


R.frame_at = frame_at

# ---------------------------------------------------------------- 4:5 feed version (FOURFIVE=1): 9:16 content band on a 1080x1350 canvas
FOURFIVE = bool(os.environ.get("FOURFIVE")) and not HORIZ
BAND = (250, 1730)


def frame_45(gt, tl):
    f = frame_at(gt, tl)
    band = f.crop((0, BAND[0], W, BAND[1]))
    s = 1350 / band.height; bw = int(W * s)
    bg = B.background((1080, 1350), gt).convert("RGB")
    fg = band.resize((bw, 1350), Image.LANCZOS)
    m = Image.new("L", fg.size, 255); d = ImageDraw.Draw(m)
    for x in range(30): d.line([(x, 0), (x, 1350)], fill=int(255 * x / 30)); d.line([(bw - 1 - x, 0), (bw - 1 - x, 1350)], fill=int(255 * x / 30))
    bg.paste(fg, ((1080 - bw) // 2, 0), m)
    return bg


def render_chunk_45(args):
    f0, f1, tl, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1350", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in range(f0, f1): enc.stdin.write(np.asarray(frame_45(f / FPS, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    return path


SHOT = frame_45 if FOURFIVE else frame_at          # stills
CHUNK = render_chunk_45 if FOURFIVE else R._render_chunk


def cover():
    """1080x1350 feed cover; key content inside the centre 1:1 square (y 135..1215)."""
    img = B.background((1080, 1350), 2.0)
    put(img, B.pill("Seksaa Tech · Explainer", 34, NAVY), 540, 190)
    globe(img, 330, 560, 200, 60)
    mp = B.box(380, 250, 22, OCEAN).copy(); dd = ImageDraw.Draw(mp)
    for lon0, lat0, w, h in BLOBS:
        x = 190 + lon0 * 1.0; y = 125 - lat0 * 1.2; dd.ellipse((x - w, y - h, x + w, y + h), fill=LAND + (255,))
    for i in range(1, 5): dd.line((i * 76, 6, i * 76, 244), fill=(255, 255, 255, 120), width=2)
    put(img, label("→", 80, INK), 560, 560)
    put(img, mp, 790, 560, rot=-3)
    pin(img, 790, 540, PINK)
    put(img, B.pill("Map Projection & Datum", 60, PINK), 540, 880, rot=-2)
    put(img, label("ប្លង់ផែនទី និង ដាទុំ ពន្យល់ងាយៗ", 50, INK), 540, 1010)
    put(img, B.pill("Ellipsoid · WGS84 · UTM", 32, GOLD, INK), 540, 1110)
    put(img, B.with_shadow(logo_spr(120), 0), 120, 1240)
    put(img, label("Seksaa Tech", 46, NAVY), 360, 1240)
    return img.convert("RGB")


def cues(tl):
    out = []
    for i, c in enumerate(tl):
        s0 = c["start"]; lid, sc = LINES[i]["id"], LINES[i]["scene"]
        at = lambda ph, after=None: s0 + pt(c, lid, ph, after)
        if i > 0: out.append((s0 - R.XF / 2, "whoosh" if TRANS.get(i) == "wipe" else "swipe", -14))
        if sc == "hook": out += [(s0 + 0.3, "pop", -11), (at("សំប៉ែត"), "swipe", -14), (at("ឃ្លាត"), "pop", -11), (at("ថ្ងៃនេះ"), "ding", -14)]
        elif sc == "shape": out += [(at("ប៉ោង"), "pop", -12), (at("ជីអូអ៊ីដ"), "pop", -11), (at("អេលីបសូអ៊ីដ"), "sparkle", -13)]
        elif sc == "latlon": out += [(at("អេក្វាទ័រ"), "click", -11), (at("មេរីឌានដើម"), "click", -11), (at("ភ្នំពេញ"), "ding", -14)]
        elif sc == "datum": out += [(at("ចាក់សោ") + 0.2, "stamp", -10), (at("លេខសូន្យ"), "pop", -11)]
        elif sc == "dtypes": out += [(at("ដាទុំក្នុងតំបន់"), "pop", -11), (at("ដាទុំសកល"), "pop", -11)]
        elif sc == "shift": out += [(s0 + 0.8, "pop", -12), (s0 + 1.1, "pop", -12), (at("បម្លែង") + 0.3, "whoosh", -15), (at("បម្លែង") + 1.3, "ding", -14)]
        elif sc == "project": out += [(at("សំបកក្រូច"), "pop", -11), (at("សង្កត់"), "swipe", -12)]
        elif sc == "distort": out += [(at(w) - 0.1, "pop", -11) for w in ("ទំហំ", "រាង", "ចម្ងាយ", "ទិសដៅ")] + [(at("គ្មាន"), "impact", -16)]
        elif sc == "ptypes": out += [(at("ហ្គ្រីនឡែន"), "ding", -15), (at("ដប់បួនដង"), "pop", -10), (at("ប្លង់រក្សាផ្ទៃក្រឡា"), "whoosh", -14), (at("ប្លង់រក្សាចម្ងាយ"), "pop", -11)]
        elif sc == "utm": out += [(s0 + 0.6 + 0.03 * k, "tick", -20) for k in range(0, 60, 6)] + [(at("សែសិបប្រាំបី"), "ding", -14)]
        elif sc == "recap": out += [(at(w) - 0.1, "pop", -10) for w in ("អេលីបសូអ៊ីដ", "ដាទុំ", "ប្លង់ផែនទី")] + [(at("ជីភីអេស"), "sparkle", -13)]
        elif sc == "cta": out += [(s0 + 0.1, "pop", -9), (s0 + 0.7, "sparkle", -10)]
    return out


R.cues = cues


def main():
    if os.environ.get("COVER"):
        OUT_DIR.mkdir(parents=True, exist_ok=True); p = OUT_DIR / f"{OUT_NAME}_cover_1080x1350.png"; cover().save(p); print("->", p); return
    clips = R.load_vo(); tl, total = R.timeline(clips)
    tag = "16x9" if HORIZ else ("4x5" if FOURFIVE else "9x16")
    print(f"total {total:.2f}s ({tag})")
    if os.environ.get("STILLS"):
        out = D / "out" / f"stills_{tag}"; out.mkdir(parents=True, exist_ok=True)
        pcts = [float(p) for p in os.environ.get("PCTS", "0.3,0.8").split(",")]
        for i, c in enumerate(tl):
            if os.environ.get("ONLY") and LINES[i]["id"] not in os.environ["ONLY"].split(","): continue
            for p in pcts: SHOT(c["start"] + c["dur"] * p, tl).save(out / f"{LINES[i]['id']}_{int(p * 100)}.jpg", quality=85)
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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "vo_raw.wav", "-af", R.VOICE_FX + ",loudnorm=I=-16:TP=-2:LRA=7",
                    "-ar", str(SR), tmp / "vo_m.wav"], check=True)
    vom, _ = sf.read(tmp / "vo_m.wav", dtype="float32"); n = len(vom)
    bed = music.bed(n / SR, SR)[:n]
    env = np.abs(vom); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode="same"); env /= env.max() + 1e-9
    duck = 10 ** ((-22 - 8 * np.clip(env * 4, 0, 1)) / 20)
    tail = int((tl[-1]["start"] + tl[-1]["vs"] + tl[-1]["vo"]) * SR)
    if tail < n: duck[tail:] = np.linspace(duck[tail], 10 ** (-13 / 20), n - tail)
    bus = sfx.render_bus(cues(tl), total); bus = bus / (np.abs(bus).max() + 1e-9) * 10 ** (-10 / 20)
    m = min(n, len(bus)); sf.write(tmp / "mix.wav", vom[:m] + bed[:m] * duck[:m] + bus[:m], SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.9",
                    "-ar", str(SR), tmp / "master.wav"], check=True)
    nfr = int(round(total * FPS)); jobs = int(os.environ.get("JOBS", 8)); step = math.ceil(nfr / jobs)
    parts = [(a, min(nfr, a + step), tl, str(tmp / f"part{a:05d}.mp4")) for a in range(0, nfr, step)]
    with ProcessPoolExecutor(jobs) as ex: paths = list(ex.map(CHUNK, parts))
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "parts.txt", "-i", tmp / "master.wav",
                    "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(outp)], check=True)
    for p in paths: pathlib.Path(p).unlink()
    print("->", outp)


if __name__ == "__main__":
    main()
