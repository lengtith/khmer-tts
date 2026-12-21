"""Scenes for a style 5 `screencast` package, built from its recording (assets/rec/build.json + intro.json).

Script scenes: `intro` (finished program running), `build` (one continuous take, sliced per line by timeline.plan),
`outro` (last build frame, then the Seksaa end card). sc_theme.apply's frame loop sets STATE["i"] (current line)
before calling a scene, so one `build` function serves every build line.
"""
import functools, json, os, pathlib, shutil, subprocess, sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "lab"), str(ROOT / "microcontroller"), str(ROOT / "clean"), str(ROOT / "ldr"),
                str(ROOT / "margin"), str(ROOT / "resistor"), str(ROOT)]
import style as S  # noqa: E402
from style import paste_alpha  # noqa: E402
import lab_theme as T  # noqa: E402
from lab_theme import ease_out, ease_io, seg  # noqa: E402
import mc_scenes as M  # noqa: E402
from screencast import sc_theme as SC, timeline as TL  # noqa: E402

STATE = {"i": 0}
CACHE_FPS = 30


class Package:
    def __init__(self, pkg_dir, R):
        self.dir = pathlib.Path(pkg_dir)
        self.R = R
        rec = self.dir / "assets" / "rec"
        self.build = json.loads((rec / "build.json").read_text())
        self.intro = json.loads((rec / "intro.json").read_text()) if (rec / "intro.json").exists() else None
        self.page = tuple(self.build["viewport"])
        self.clips = {"build": rec / "build.mp4", "intro": rec / "intro.mp4"}
        self.lens = {k: _length(p) for k, p in self.clips.items() if p.exists()}
        self._dirs                                  # build frame caches now (main process, before any worker)

    # ------------------------------------------------------------ timing
    def slots(self, durs):
        return TL.plan(self.R.LINES or json.loads((self.dir / "script.json").read_text()), durs,
                       self.build["events"], self.lens["build"], self.lens.get("intro"))

    def durations(self, base):
        def durations(lines, vo_secs):
            d = base(lines, vo_secs)
            return [s["dur"] for s in TL.plan(lines, d, self.build["events"], self.lens["build"],
                                              self.lens.get("intro"))]
        return durations

    @functools.lru_cache(maxsize=4)
    def _slots_for(self, durs):
        return self.slots(list(durs))

    def slot(self, i):
        return self._slots_for(tuple(self.R.DURS))[i]

    @property
    def line_starts(self):
        """{line id: footage start} of build lines (camera moves never start before their line)."""
        return {s["line"]: s["src0"] for s in self._slots_for(tuple(self.R.DURS)) if s["clip"] == "build"}

    # ------------------------------------------------------------ frames
    @functools.cached_property
    def _dirs(self):
        return {k: frame_cache(p, self.dir / "out" / "cache" / k) for k, p in self.clips.items() if p.exists()}

    def frame(self, clip, t):
        n = min(int(self.lens[clip] * CACHE_FPS) - 1, int(max(0.0, t) * CACHE_FPS)) + 1
        return _load(str(self._dirs[clip] / f"{n:05d}.jpg"))

    # ------------------------------------------------------------ scenes
    def scene_build(self, img, lt, dur):
        sl = self.slot(STATE["i"])
        t = TL.src_time(sl, lt)
        self._footage(img, "build", t, self.build["events"])
        self._overlays(img, t, [e for e in self.build["events"] if e["line"] == sl["line"]], lt, dur)
        SC.logo_badge(img)

    def scene_intro(self, img, lt, dur):
        sl = self.slot(STATE["i"])
        t = TL.src_time(sl, lt)
        ev = self.intro["events"] if self.intro else []
        self._footage(img, "intro", t, ev, zoom_all=True)
        kw = self.R.LINES[STATE["i"]].get("keywords") or []
        if kw:
            T.title_chip(img, kw[0][0], kw[0][1], lt)
        SC.logo_badge(img)

    def scene_outro(self, img, lt, dur):
        t_end = dur * 0.35
        if lt < t_end + 0.6:
            self._footage(img, "build", self.lens["build"] - 0.05, self.build["events"])
            SC.logo_badge(img)
        if lt > t_end:
            sub = T.background(lt)
            M.scene_end(sub, lt - t_end, dur - t_end)
            paste_alpha(img, sub, (0, 0), ease_io(seg(lt, t_end, t_end + 0.6)))

    def _footage(self, img, clip, t, events, zoom_all=False):
        """16:9: the page fills the frame. 9:16: action panel on top + simulator panel below."""
        if zoom_all:
            events = [dict(e, show=dict(e.get("show", {}), zoom=True)) for e in events]
        frame = self.frame(clip, t)
        if S.H <= S.W:
            crop = SC.camera_at(events, t, self.page, S.W / S.H, self.line_starts) if events else (0, 0) + self.page
            SC.draw_footage(img, frame, crop, self.page)
            self._crop, self._box = crop, (0, 0, S.W, S.H)
            return
        main, simb = SC.vertical_boxes()
        aspect = (main[2] - main[0]) / (main[3] - main[1])
        crop = (SC.camera_at(events, t, self.page, aspect, self.line_starts) if events
                else SC.camera(self.sim_rect, self.page, aspect))
        SC.draw_footage_box(img, frame, crop, self.page, main)
        self._crop, self._box = crop, main
        if not SC._contains(crop, self.sim_rect, pad=-40):          # simulator not already in the top panel
            SC.draw_footage_box(img, frame, _tight(self.sim_rect, simb, self.page), self.page, simb)

    @functools.cached_property
    def sim_rect(self):
        for e in self.build["events"]:
            if e["do"] in ("run", "press"):
                return e["rect"]
        return {"x": 16, "y": 80, "w": 390, "h": 320}

    def _overlays(self, img, t, events, lt, dur):
        out = (S.W, S.H)
        for e in events:
            show = e.get("show", {})
            on = overlay_alpha(e, t, lt, dur)
            if on <= 0:
                continue
            box = SC.box_out(e["rect"], self._crop, self._box)
            if show.get("circle"):
                SC.circle(img, box, ease_out(seg(t, e["t0"] - 0.1, e["t0"] + 0.5)), on)
            if show.get("sticker"):
                r = {"x": box[0], "y": box[1], "w": box[2] - box[0], "h": box[3] - box[1]}
                SC.sticker(img, show["sticker"], SC.sticker_xy(r, out),
                           ease_out(seg(t, e["t0"] + 0.2, e["t0"] + 0.7)) * on)

    def scenes(self):
        return {"intro": self.scene_intro, "build": self.scene_build, "outro": self.scene_outro}


def overlay_alpha(e, t, lt, dur):
    """Circle/sticker opacity: in with the action, out 1.2 s after it, and always gone by the end of the line."""
    a = ease_out(seg(t, e["t0"] - 0.1, e["t0"] + 0.4)) * (1 - ease_io(seg(t, e["t1"] + 1.2, e["t1"] + 1.6)))
    return a * (1 - ease_io(seg(lt, dur - 0.45, dur - 0.05)))


def frame_cache(clip, cache, fps=CACHE_FPS):
    """JPG frames of a clip in a folder named after the clip's size + mtime (a re-record never reuses old frames);
    written to a temp folder and renamed, so a parallel reader never sees half-written frames."""
    st = clip.stat()
    d = cache.parent / f"{cache.name}_{st.st_size}_{int(st.st_mtime)}"
    if d.exists():
        return d
    tmp = d.with_name(d.name + f".tmp{os.getpid()}")
    tmp.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", f"fps={fps}", "-q:v", "3",
                    str(tmp / "%05d.jpg")], check=True)
    try:
        tmp.rename(d)
    except OSError:                                 # another process won the race: use its folder
        shutil.rmtree(tmp, ignore_errors=True)
    return d


def _tight(r, box, page):
    """Crop around a page rect with the box's aspect (a little margin), clamped to the page."""
    aspect = (box[2] - box[0]) / (box[3] - box[1])
    w = max(r["w"] * 1.06, r["h"] * 1.06 * aspect)
    h = w / aspect
    cx, cy = r["x"] + r["w"] / 2, r["y"] + r["h"] / 2
    x0 = min(max(cx - w / 2, 0), page[0] - w)
    y0 = min(max(cy - h / 2, 0), page[1] - h)
    return (x0, y0, x0 + w, y0 + h)


@functools.lru_cache(maxsize=4)                    # 4K frames: current + cross-fade only (memory per worker)
def _load(p):
    return Image.open(p).convert("RGB")


def _length(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout
    return float(out.strip())
