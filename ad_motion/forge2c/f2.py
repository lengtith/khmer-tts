"""Forge2C (S4 C/C++ course, Weeks 1-6) shared scene kit: motion style 4 `lab`, 16:9 only, Dara voice.

A lesson package = script.json + <x>_scenes.py that builds SCENES from these factories:
  code_scene   editor panel with timed highlights + chips (+ compile error row)
  sim_scene    real Tinkercad recording (forge2c/rec.py): page in a browser frame -> zoom onto Serial Monitor /
               circuit, cropped panels after that
  chips_scene  a row/grid of Khmer + English chips (hook, summaries)
  end_scene    summary chips, then the Seksaa Tech end card (holds END_HOLD s after the last line)
Times: a str = when Dara says that phrase (cue), a float = fraction of the scene.
"""
import functools, json, pathlib, sys

from PIL import Image, ImageDraw

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "prog_syntax"), str(ROOT / "prog_vars"), str(ROOT / "l298n_driver"),
                str(ROOT / "arduino_uno"), str(ROOT / "microcontroller"), str(ROOT / "lab"), str(ROOT / "clean"),
                str(ROOT / "resistor"), str(ROOT / "ldr"), str(ROOT), str(ROOT / "margin")]
import style as S  # noqa: E402
from style import font, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, CYAN, AMBER, WHITE, MUTED, GREEN, RED  # noqa: E402
import clean_theme as CT  # noqa: E402
import tc_screen as TS  # noqa: E402
from ps_scenes import Ed, editor, k_at, mono  # noqa: E402
from mc_scenes import chip_at  # noqa: E402

LEAD, PAD = 0.5, 0.7
END_HOLD = 4.5
PURPLE = (190, 140, 255)


class Lesson:
    def __init__(self, pkg_dir, design_label):
        self.D = pathlib.Path(pkg_dir)
        self.A = self.D / "assets"
        self.lines = json.loads((self.D / "script.json").read_text())
        self.vo = {l["scene"]: l["vo"] for l in self.lines}
        TS.URL = "tinkercad.com · Circuit design " + design_label

    def t(self, scene, when, dur):
        """When (seconds into the scene): phrase -> when Dara says it; float -> fraction of the scene."""
        if when is None:
            return 0.0
        if isinstance(when, str):
            text = self.vo[scene]
            i = text.find(when)
            assert i >= 0, (scene, when)
            lead = LEAD if scene == self.lines[0]["scene"] else 0.0
            return lead + (dur - lead - PAD - (END_HOLD if scene == self.lines[-1]["scene"] else 0)) * i / len(text)
        return when * dur

    def ino(self, name):
        return (self.A / "sim" / f"{name}.ino").read_text().rstrip("\n").split("\n")

    @functools.lru_cache(maxsize=16)
    def screen(self, name):
        return TS.Screen(self.A / "sim" / f"{name}_screen.mp4")

    def sim_meta(self, name):
        return self.screen(name).meta


# ---------------------------------------------------------------- small helpers
def heading(img, kh, en, lt, a=1.0):
    T.title_chip(img, kh, en, lt, a)


def label(img, xy, text, size=40, col=WHITE, a=1.0, anchor="mm", name=None):
    if a <= 0:
        return
    f = mono(size)
    draw_text(img, xy, text, f, col, a, anchor=anchor)
    w = f.getlength(text)
    x = xy[0] - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    T.note((x, xy[1] - size * 0.6, x + w, xy[1] + size * 0.6), name or ("lbl:" + text), a)


def box(img, b, a=1.0, col=CYAN, fill=(12, 24, 28, 235), r=16, w=3):
    if a <= 0:
        return
    lay = T.light_layer(img)
    ImageDraw.Draw(lay).rounded_rectangle(b, r, fill=fill, outline=tuple(col) + (255,), width=w)
    paste_alpha(img, lay, (0, 0), a)


def chip_slots(n, x=1440, y0=260, y1=860):
    if n == 1:
        return [(x, (y0 + y1) / 2)]
    step = min(150, (y1 - y0) / (n - 1))
    top = (y0 + y1) / 2 - step * (n - 1) / 2
    return [(x, top + i * step) for i in range(n)]


def _span(code, row, c0, c1):
    ln = code[row]
    if c0 is None:
        c0 = len(ln) - len(ln.lstrip())
    if c1 is None:
        c1 = len(ln.rstrip())
    return c0, c1


def find_span(code, text, occurrence=0):
    """(row, c0, c1) of the n-th occurrence of `text` in the code."""
    n = 0
    for r, ln in enumerate(code):
        i = ln.find(text)
        while i >= 0:
            if n == occurrence:
                return r, i, i + len(text)
            n += 1
            i = ln.find(text, i + 1)
    raise KeyError(text)


def ed_for(code, x0=70, y0=150, w=1040, max_h=880, size=40):
    rows = len(code)
    s = min(size, int((max_h - 140) / (1.42 * rows)))
    longest = max(len(c) for c in code)
    s = min(s, int((w - 60) / (0.6 * longest)))
    return Ed(x0, y0, w, rows, s, status=True)


def resolve_hl(L, scene, code, hl, dur, lt):
    out = []
    for h in hl:
        if isinstance(h[0], str):            # ("text", col, when[, occurrence])
            r, c0, c1 = find_span(code, h[0], h[3] if len(h) > 3 else 0)
            col, when = h[1], h[2]
        else:                                # (row, c0, c1, col, when)
            r, c0, c1, col, when = h
            c0, c1 = _span(code, r, c0, c1)
        out.append((r, c0, c1, col, k_at(lt, L.t(scene, when, dur))))
    return out


# ---------------------------------------------------------------- factories
def code_scene(L, scene, code, title, hl=(), chips=(), head=None, err=None, ok=None, chip_x=1490, ed=None,
               extra=None, dim=None):
    """err=(row, message, when): red row + red status bar; ok=(message, when): green status bar."""
    code = L.ino(code) if isinstance(code, str) else code

    def fn(img, lt, dur):
        e = ed or (ed_for(code, y0=210, max_h=840) if head else ed_for(code))
        status, err_row = None, None
        if err and lt >= L.t(scene, err[2], dur):
            status, err_row = (err[1], RED), err[0]
        if ok and lt >= L.t(scene, ok[1], dur):
            status, err_row = (ok[0], GREEN), None
        editor(img, e, code, lt, 0.0, hl=resolve_hl(L, scene, code, hl, dur, lt), err=err_row, status=status,
               title=title, dim=dim)
        for (kh, en, when), xy in zip(chips, chip_slots(len(chips), chip_x)):
            chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=40)
        if head:
            heading(img, *head, lt)
        if extra:
            extra(img, lt, dur)
    return fn


def mon_rect(L, name, lines=6, w=210):
    x, y, _w, _h = L.sim_meta(name)["monitor"]
    return (x, y, x + w, y + 14 * lines + 10)


def crop(L, name, t, rect, scale):
    scr = L.screen(name)
    fr = scr.frame(t).crop(tuple(int(round(v)) for v in rect))
    return fr.resize((max(1, int(fr.width * scale)), max(1, int(fr.height * scale))), Image.LANCZOS)


def clip_t(L, name, lt, start, offset, speed=1.0):
    """Clip time: plays from the first Serial Monitor line (+offset), starting at scene time `start`, at `speed`
    (> 1 to fit a long sim into a short line)."""
    scr = L.screen(name)
    first = dict(scr.meta.get("events", [])).get("first", 1.0)
    return min(first + offset + max(0.0, lt - start) * speed, scr.length - 0.1)


def sim_scene(L, scene, name, code=None, title=None, hl=(), chips=(), head=None, establish=True, circuit=None,
              start=0.4, offset=0.0, mon_lines=7, mon_w=210, zoom_at=1.6, hold=None, speed=1.0):
    """Left: code panel (or the circuit crop when `circuit` is a CSS-px rect); right: the Serial Monitor crop.
    establish: open on the whole Tinkercad page and zoom onto the right panel (first sim of each sketch)."""
    code = L.ino(code) if isinstance(code, str) else code

    def fn(img, lt, dur):
        t = clip_t(L, name, lt, start, offset, speed)
        if hold is not None:
            t = min(t, dict(L.screen(name).meta["events"]).get("first", 1.0) + hold)
        rect = mon_rect(L, name, mon_lines, mon_w)
        mon = crop(L, name, t, rect, 3.3)
        mbox = (1120, 150, 1870, 150 + mon.height + 60)
        a = 1.0
        if circuit:
            cfr = crop(L, name, t, circuit, 1.0)
            cbox = (50, 230 if head else 150, 1040, 1010 if head else 960)
            if establish:
                a = TS.establish(img, lt, L.screen(name), t, cbox, cfr, circuit, t_zoom=zoom_at, delay=0.0)
            T.monitor(img, cbox, cfr, lt, a=a, delay=0.1)
            T.monitor(img, mbox, mon, lt, delay=(zoom_at + 0.8) if establish else 0.3,
                      tag=("ផ្ទាំងសៀរៀល", "Serial Monitor"))
        else:
            if code:
                ed = ed_for(code, 60, 210 if head else 150, 1010, 840 if head else 880, 36)
                editor(img, ed, code, lt, (zoom_at + 0.6) if establish else 0.0,
                       hl=resolve_hl(L, scene, code, hl, dur, lt), title=title or (name + ".ino"))
            if establish:
                a = TS.establish(img, lt, L.screen(name), t, mbox, mon, rect, t_zoom=zoom_at)
            T.monitor(img, mbox, mon, lt, a=a, delay=0.1 if establish else 0.3, tag=("ផ្ទាំងសៀរៀល", "Serial Monitor"))
        cy0 = mbox[3] + 90
        for (kh, en, when), xy in zip(chips, chip_slots(len(chips), 1495, cy0, 980)):
            chip_at(img, kh, en, xy, lt, max(L.t(scene, when, dur), (zoom_at + 1.0) if establish else 0.0), size=36)
        if head:
            heading(img, *head, lt)
    return fn


def chips_scene(L, scene, items, head=None, cols=None, y=540, size=40, gap=80, extra=None):
    """items: (kh, en, when). One row (or `cols` per row) centred."""
    def fn(img, lt, dur):
        n = len(items)
        c = cols or n
        rows = (n + c - 1) // c
        cws = [T.chip(kh, en, size).width for kh, en, _ in items]
        for r in range(rows):
            row = list(range(r * c, min(n, (r + 1) * c)))
            tw = sum(cws[i] for i in row) + gap * (len(row) - 1)
            x = S.W / 2 - tw / 2
            yy = y + (r - (rows - 1) / 2) * (size * 3.4)
            for i in row:
                kh, en, when = items[i]
                chip_at(img, kh, en, (x + cws[i] / 2, yy), lt, L.t(scene, when, dur), size=size)
                x += cws[i] + gap
        if head:
            heading(img, *head, lt)
        if extra:
            extra(img, lt, dur)
    return fn


def end_lines():
    import contact
    return ["សិក្សាថិច", "Seksaa Tech", f"{contact.PHONE_LABEL_KH}: {contact.PHONE}", contact.EMAIL_TECH]


def end_scene(L, scene, steps):
    """steps: (kh, en, phrase) summary chips joined by arrows, then the end card after the last line."""
    def fn(img, lt, dur):
        speak = dur - END_HOLD
        t_card = speak + 0.2
        ka = 1 - ease_io(seg(lt, t_card - 0.6, t_card))
        if ka > 0:
            n = len(steps)
            step = min(560, 1700 / n)
            x0 = S.W / 2 - step * (n - 1) / 2
            for i, (kh, en, ph) in enumerate(steps):
                t0 = L.t(scene, ph, dur)
                x = x0 + i * step
                chip_at(img, kh, en, (x, 540), lt, t0, ka, size=34)
            heading(img, "សរុបមក", "Summary", lt, ka)
        if lt < t_card:
            return
        lt2 = lt - t_card
        cy = 330
        k = ease_out(seg(lt2, 0.0, 0.7))
        sz = max(1, int(240 * (0.85 + 0.15 * k)))
        paste_alpha(img, S.logo_badge(260).resize((sz, sz)), (S.W / 2 - sz / 2, cy - sz / 2), k)
        lines = end_lines()
        y = cy + 210
        CT.blur_in(img, (S.W / 2, y), lines[0], font(84), WHITE, lt2, 0.3)
        CT.blur_in(img, (S.W / 2, y + 85), lines[1], font(40, "Medium"), CYAN, lt2, 0.4)
        for i, ln in enumerate(lines[2:]):
            CT.blur_in(img, (S.W / 2, y + 190 + i * 70), ln, font(46), WHITE, lt2, 0.7 + i * 0.25)
    return fn


# ---------------------------------------------------------------- diagrams
def cells_row(img, x0, y, values, k=1.0, cw=120, ch=110, col=CYAN, hi=None, idx=True, idx_col=MUTED, size=44,
              name="cell"):
    """Array boxes: values (str), optional highlight {i: (col, k)}, index numbers under each box."""
    if k <= 0:
        return
    hi = hi or {}
    for i, v in enumerate(values):
        x = x0 + i * (cw + 10)
        c, kk = hi.get(i, (col, 0.0))
        b = (x, y, x + cw, y + ch)
        lay = T.light_layer(img)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle(b, 14, fill=tuple(int(q * 0.18) for q in c) + (240,), outline=tuple(c) + (255,),
                            width=4 if kk > 0.5 else 2)
        if kk > 0:
            T.bloom(img, lay, 10, 0.5 * kk)
        paste_alpha(img, lay, (0, 0), k)
        if v != "":
            draw_text(img, (x + cw / 2, y + ch / 2), str(v), mono(size), WHITE, k, anchor="mm")
        if idx:
            draw_text(img, (x + cw / 2, y + ch + 34), str(i), mono(30), idx_col, k, anchor="mm")
        T.note(b, f"{name}{i}", k)


def counter_text(img, xy, text, size, col, k, name="value"):
    if k <= 0:
        return
    label(img, xy, text, size, col, k, name=name)


def bar(img, b, frac, col, k, text=None, size=30):
    """Horizontal capacity bar (frac of its width filled)."""
    if k <= 0:
        return
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(b, 12, fill=(16, 24, 28, 240), outline=(80, 96, 104, 255), width=2)
    w = (b[2] - b[0] - 8) * max(0.0, min(1.0, frac))
    if w > 2:
        d.rounded_rectangle((b[0] + 4, b[1] + 4, b[0] + 4 + w, b[3] - 4), 10, fill=tuple(col) + (230,))
    paste_alpha(img, lay, (0, 0), k)
    if text:
        draw_text(img, (b[0] + 18, (b[1] + b[3]) / 2), text, mono(size), WHITE, k, anchor="lm")
    T.note(b, "bar:" + (text or ""), k)


def big_title(kh, en, y=300):
    """Lesson title for the opening shot: fully visible from frame 0 (no fade-in, user rule 2026-12-16)."""
    def fn(img, lt, dur):
        f1, f2_ = font(76), font(40, "Medium")
        draw_text(img, (S.W / 2, y), kh, f1, WHITE, 1.0, anchor="mm")
        draw_text(img, (S.W / 2, y + 80), en, f2_, CYAN, 1.0, anchor="mm")
        w = max(f1.getlength(kh), f2_.getlength(en))
        T.note((S.W / 2 - w / 2, y - 50, S.W / 2 + w / 2, y + 110), "bigtitle", 1.0)
    return fn


@functools.lru_cache(maxsize=16)
def _circuit_rect(path, t, pad, aspect):
    """Bounding box (CSS px) of the circuit drawn on the Tinkercad canvas (left of the code panel), grown to `aspect`."""
    import numpy as np
    scr = TS.Screen(path)
    a = np.asarray(scr.frame(t)).astype(int)
    mx = int(scr.meta["monitor"][0]) - 12
    area = a[110:, :mx]
    bg = np.array([243, 244, 246])
    m = np.abs(area - bg).sum(2) > 40
    ys, xs = np.where(m)
    x0, x1 = np.percentile(xs, [0.2, 99.8]); y0, y1 = np.percentile(ys, [0.2, 99.8])
    x0, x1, y0, y1 = x0 - pad, x1 + pad, y0 + 110 - pad, y1 + 110 + pad
    w, h = x1 - x0, y1 - y0
    if w / h < aspect:
        c = (x0 + x1) / 2; w = h * aspect; x0, x1 = c - w / 2, c + w / 2
    else:
        c = (y0 + y1) / 2; h = w / aspect; y0, y1 = c - h / 2, c + h / 2
    return (max(0.0, x0), max(0.0, y0), min(float(mx), x1), min(float(a.shape[0]), y1))


def circuit_rect(L, name, t=2.0, pad=30, aspect=1.2):
    return _circuit_rect(str(L.A / "sim" / f"{name}_screen.mp4"), t, pad, aspect)
