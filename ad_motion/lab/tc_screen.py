"""Real Tinkercad screen in a lab video: the whole page in a browser frame, then a zoom onto the part the lesson
reads (Serial Monitor text or the Uno board), handing over to the usual cropped monitor panel.

Record:  ../.venv/bin/python lab/tc_serial.py <ino> <sec> raw.mp4        (writes raw.json: monitor rect, CSS px)
Ingest:  ../.venv/bin/python lab/tc_screen.py ingest raw.mp4 <pkg>/assets/sim/<name>_screen.mp4 [--board]
         -> page-size mp4 (1512 wide, CSS px) + <name>_screen.json {"monitor": [x, y, w, h], "board": [...]}
Use in a scene:
    scr = tc_screen.Screen(A / "sim" / "fn_screen.mp4")
    a = tc_screen.establish(img, lt, scr, t_clip, mon_box, frame, scr.monitor_target(130, 108))
    T.monitor(img, mon_box, frame, lt, a=a, delay=...)
"""
import functools, json, pathlib, subprocess, sys

from PIL import Image, ImageDraw

LAB = pathlib.Path(__file__).resolve().parent
ROOT = LAB.parent
sys.path[:0] = [str(LAB), str(ROOT / "clean"), str(ROOT / "resistor"), str(ROOT / "ldr"), str(ROOT),
                str(ROOT / "margin"), str(ROOT / "microcontroller")]
import style as S  # noqa: E402
from style import font, paste_alpha, draw_text  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg, MUTED, WHITE  # noqa: E402

FPS = 15
URL = "tinkercad.com · Circuit design Arduino Uno"


class Screen:
    def __init__(self, mp4, fps=FPS):
        self.path = pathlib.Path(mp4)
        self.fps = fps
        self.meta = json.loads(self.path.with_suffix(".json").read_text())
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(self.path)], capture_output=True, text=True).stdout
        self.length = float(out.strip())

    @functools.cached_property
    def cache(self):
        d = self.path.parent.parent.parent / "out" / "cache" / ("screen_" + self.path.stem)
        stale = d.exists() and (d / "0001.jpg").exists() and (d / "0001.jpg").stat().st_mtime < self.path.stat().st_mtime
        if stale:                                    # clip re-recorded: drop the old frames
            for f in d.glob("*.jpg"):
                f.unlink()
        if not d.exists() or len(list(d.glob("*.jpg"))) < int(self.length * self.fps) - 2:
            d.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.path), "-vf", f"fps={self.fps}", "-q:v", "2",
                            str(d / "%04d.jpg")], check=True)
        return d

    def frame(self, t):
        n = min(int(self.length * self.fps) - 1, int(max(0.0, t) * self.fps)) + 1
        return _load(str(self.cache / f"{n:04d}.jpg"))

    def monitor_target(self, w, h, dx=0.0, dy=0.0):
        """Screen rect (CSS px) shown by a monitor crop of w x h CSS px starting at the Serial Monitor text."""
        x, y = self.meta["monitor"][:2]
        return (x + dx, y + dy, x + dx + w, y + dy + h)

    def board_target(self):
        x, y, w, h = self.meta["board"]
        return (x, y, x + w, y + h)


@functools.lru_cache(maxsize=48)
def _load(p):
    return Image.open(p).convert("RGB")


def big_rect(aspect):
    """Where the whole Tinkercad page sits at the start (browser frame drawn around it), fitted in a safe region."""
    x0, y0, x1, y1 = (150, 140, 1770, 935) if S.H <= S.W else (40, 905, 1040, 1425)
    w = min(x1 - x0, (y1 - y0) * aspect)
    h = w / aspect
    cx = (x0 + x1) / 2
    return (cx - w / 2, y0, cx + w / 2, y0 + h)


def fit_rect(box, fw, fh):
    """Same placement as lab_theme.monitor: frame fitted in box at scale <= 1, centred."""
    x0, y0, x1, y1 = box
    s = min((x1 - x0 - 36) / fw, (y1 - y0 - 36) / fh, 1.0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return (cx - fw * s / 2, cy - fh * s / 2, cx + fw * s / 2, cy + fh * s / 2)


def lerp(a, b, p):
    return tuple(x + (y - x) * p for x, y in zip(a, b))


def zoom_state(lt, t_zoom, dz=1.0):
    """-> (p zoom progress 0..1, q hand-over to the normal monitor 0..1)."""
    p = ease_io(seg(lt, t_zoom, t_zoom + dz))
    q = ease_out(seg(lt, t_zoom + dz * 0.75, t_zoom + dz))
    return p, q


def establish(img, lt, scr, t_clip, box, final_frame, target, t_zoom=1.6, dz=1.0, delay=0.0):
    """Draw the Tinkercad page at clip time t_clip zooming onto `target`; returns the alpha for the normal monitor."""
    k = ease_out(seg(lt, delay, delay + 0.5))
    p, q = zoom_state(lt, t_zoom, dz)
    a = k * (1 - q)
    if a <= 0:
        return q
    fr = scr.frame(t_clip)
    W, H = fr.size
    src = lerp((0, 0, W, H), target, p)
    dst = lerp(big_rect(W / H), fit_rect(box, final_frame.width, final_frame.height), p)
    # browser frame (fades as we zoom in)
    bar = 46 * (1 - p)
    fa = a * (1 - p)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((dst[0] - 10, dst[1] - 10 - bar, dst[2] + 10, dst[3] + 10), 16, fill=(30, 36, 40, 255),
                        outline=(90, 104, 112, 255), width=2)
    paste_alpha(img, lay, (0, 0), fa)
    if bar > 8:
        for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            dots = T.light_layer(img)
            cy = dst[1] - 10 - bar / 2
            ImageDraw.Draw(dots).ellipse((dst[0] + 14 + i * 24, cy - 7, dst[0] + 28 + i * 24, cy + 7), fill=c + (255,))
            paste_alpha(img, dots, (0, 0), fa)
        draw_text(img, (dst[0] + 110, dst[1] - 10 - bar / 2), URL, font(22, "Medium"), MUTED, fa, anchor="lm")
    sw, sh = max(1, int(dst[2] - dst[0])), max(1, int(dst[3] - dst[1]))
    crop = fr.crop(tuple(int(round(v)) for v in src)).resize((sw, sh), Image.LANCZOS)
    paste_alpha(img, crop.convert("RGBA"), (dst[0], dst[1]), a)
    return q


def ingest(raw, out, board=False):
    raw, out = pathlib.Path(raw), pathlib.Path(out)
    meta = json.loads(raw.with_suffix(".json").read_text())
    if board:
        meta["board"] = board_rect(raw, meta["page"][0])
    # keep the page up to the right edge of the code panel (the rest of the window is empty)
    mx, _my, mw, _mh = meta["monitor"]
    cw = int(min(meta["page"][0], mx + mw + 8)) // 2 * 2
    k = _width(raw) / meta["page"][0]
    meta["page"] = [cw, meta["page"][1]]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf",
                    f"crop={int(cw * k)}:ih:0:0,scale={cw}:-2",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(out)], check=True)
    out.with_suffix(".json").write_text(json.dumps(meta))
    print(out, meta)


def board_rect(raw, page_w, t=1.0):
    """Uno crop rect (CSS px) in the page: the blue PCB's bounding box, grown to the same framing as the board clips
    (lab/tc_crop.py: PCB spans x 30..980 of 1004 and y 12..750 of 756 in those crops)."""
    import io
    import numpy as np
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(raw), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
    pcb = (abs(a[..., 0] - 66) < 22) & (abs(a[..., 1] - 108) < 22) & (abs(a[..., 2] - 150) < 26)
    ys, xs = np.where(pcb)
    assert len(xs) > 10000, "board not found"
    x0, x1 = np.percentile(xs, [0.5, 99.5])
    y0, y1 = np.percentile(ys, [0.5, 99.5])
    sx, sy = (x1 - x0) / 950, (y1 - y0) / 738
    k = page_w / a.shape[1]
    return [float((x0 - 30 * sx) * k), float((y0 - 12 * sy) * k), float(1004 * sx * k), float(756 * sy * k)]


def _width(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width",
                               "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    if sys.argv[1] == "ingest":
        ingest(sys.argv[2], sys.argv[3], board="--board" in sys.argv)
