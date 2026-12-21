"""Tinkercad Circuits simulation capture for motion style 4 `lab` (simulation rule in CLAUDE.md).

A real Chromium window with its own persistent profile (lab/.tinkercad_profile) and a CDP port, so:
  1. `launch`   opens the window on tinkercad.com — the USER signs in by hand (never type or store their password).
  2. Claude drives the same window over CDP (connect_over_cdp) to build/open the circuit and start the simulation.
  3. `shot`     saves a screenshot of the current page.
  4. `record`   captures the page with CDP screencast for N seconds -> mp4 (browser chrome is never in the frames).

cd ad_motion && ../.venv/bin/python lab/tinkercad_rec.py launch
               ../.venv/bin/python lab/tinkercad_rec.py shot out.png
               ../.venv/bin/python lab/tinkercad_rec.py record 12 microcontroller/assets/sim/blink.mp4 [--start]
"""
import base64, pathlib, shutil, subprocess, sys, tempfile, time

D = pathlib.Path(__file__).parent
PROFILE = D / ".tinkercad_profile"
PORT = 9333
CDP = f"http://127.0.0.1:{PORT}"
VIEW = (1920, 1080)


def _chrome():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        return p.chromium.executable_path


def launch(url="https://www.tinkercad.com/login"):
    PROFILE.mkdir(exist_ok=True)
    args = [_chrome(), f"--user-data-dir={PROFILE}", f"--remote-debugging-port={PORT}",
            f"--window-size={VIEW[0]},{VIEW[1] + 140}", "--no-first-run", "--no-default-browser-check", url]
    subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print("window opened; sign in by hand")


def page(p):
    """The active Tinkercad tab of the running window."""
    br = p.chromium.connect_over_cdp(CDP)
    ctx = br.contexts[0]
    pages = [pg for pg in ctx.pages if "tinkercad" in pg.url] or ctx.pages
    return br, pages[-1]


def sim_button(pg, label):
    """Click Start/Stop Simulation by its button text in JS (tooltips and the scrolled code panel cover it)."""
    return pg.evaluate("""l => { const b = [...document.querySelectorAll('button, [role=button], a, div')]
        .filter(e => e.children.length < 4 && e.innerText && e.innerText.trim() === l);
        if (!b.length) return false; b[b.length - 1].click(); return true; }""", label)


def shot(out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = page(p)
        pg.screenshot(path=out)
        print(pg.url)


class Screencast:
    """CDP screencast of one page (no browser chrome). start() -> do things -> stop() -> write(out).
    Frame times use time.time(); `t_start` is the clock all event logs are relative to."""

    def __init__(self, pg):
        self.pg = pg
        self.cdp = pg.context.new_cdp_session(pg)
        self.frames = []
        self.t_start = None

    def start(self):
        def on_frame(ev):
            self.frames.append((time.time(), base64.b64decode(ev["data"])))
            self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        self.cdp.on("Page.screencastFrame", on_frame)
        self.t_start = time.time()
        self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
        return self

    def now(self):
        return time.time() - self.t_start

    def stop(self):
        self.cdp.send("Page.stopScreencast")
        self.t_end = time.time()

    def write(self, out, fps=30, seconds=None, from_first_frame=False):
        """Resample to a constant fps (screencast only sends frames when pixels change) -> H.264 mp4."""
        if not self.frames:
            raise SystemExit("no frames captured")
        t0 = self.frames[0][0] if from_first_frame else self.t_start
        seconds = float(seconds) if seconds is not None else self.t_end - t0
        tmp = pathlib.Path(tempfile.mkdtemp())
        j = 0
        for i in range(int(seconds * fps)):
            t = t0 + i / fps
            while j + 1 < len(self.frames) and self.frames[j + 1][0] <= t:
                j += 1
            (tmp / f"{i:05d}.png").write_bytes(self.frames[j][1])
        out = pathlib.Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"),
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], check=True)
        shutil.rmtree(tmp)
        print(out, len(self.frames), "source frames")


def record(seconds, out, fps=30, start_sim=False, viewport=None, prep=None):
    """CDP screencast of the page only (no browser chrome) -> H.264 mp4 at a constant fps.
    viewport=(w, h): lay the page out at this CSS size for the recording (same layout on any screen);
    prep(pg): runs after that, before the screencast starts (fit view, hide popups, measure panels)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = page(p)
        sc = Screencast(pg)
        if viewport:
            sc.cdp.send("Emulation.setDeviceMetricsOverride", {"width": viewport[0], "height": viewport[1],
                                                               "deviceScaleFactor": 2, "mobile": False})
            pg.wait_for_timeout(2000)
        if prep:
            prep(pg)
        sc.start()
        if start_sim:                      # click Start inside the recording: the clip begins at power-on
            pg.wait_for_timeout(400)
            assert sim_button(pg, "Start Simulation"), "no Start Simulation button"
        t_end = time.time() + float(seconds)
        while time.time() < t_end:
            pg.wait_for_timeout(50)
        sc.stop()
        if viewport:
            sc.cdp.send("Emulation.clearDeviceMetricsOverride")
    sc.write(out, fps, seconds, from_first_frame=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "launch":
        launch(*sys.argv[2:3])
    elif cmd == "shot":
        shot(sys.argv[2])
    elif cmd == "record":
        record(sys.argv[2], sys.argv[3], start_sim="--start" in sys.argv)
    else:
        print(__doc__)
