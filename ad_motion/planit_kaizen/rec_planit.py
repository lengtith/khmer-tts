"""Record REAL PlanIt mobile screens from the app's own Storybook (labs97/plan-it, no account, no backend):
the Tasks page with our 3 small habits (args injected), and the Productivity Review "High Streak" page.

Start Storybook first:  cd ~/Projects/labs97/plan-it/apps/storybook && yarn storybook dev -p 6106 --no-open --ci
cd ad_motion && ../.venv/bin/python planit_kaizen/rec_planit.py [create|tasks|streak|all]
-> planit_kaizen/assets/rec/<name>/0001.png ... (30 fps, 780x1696 = 390x848 @2x) + <name>.json (event times)
Frames come from CDP screencast (device pixels); a soft touch dot is drawn in the page where the finger taps.
"""
import base64, datetime as dt, json, pathlib, sys, time

from PIL import Image
import io

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "rec"
SB = "http://localhost:6106/iframe.html?id={}&viewMode=story"
VW, VH, FPS = 390, 848, 30

TOUCH_JS = """
(() => { if (window.__touch) return; const d = document.createElement('div'); window.__touch = d;
  Object.assign(d.style, {position:'fixed', width:'44px', height:'44px', margin:'-22px 0 0 -22px', borderRadius:'50%',
    background:'rgba(120,120,140,.35)', border:'2px solid rgba(255,255,255,.8)', boxShadow:'0 2px 10px rgba(0,0,0,.25)',
    pointerEvents:'none', zIndex:99999, opacity:0, transition:'opacity .15s, transform .15s', left:'-100px', top:'-100px'});
  document.body.appendChild(d);
  window.__touchAt = (x, y, on) => { d.style.left = x + 'px'; d.style.top = y + 'px'; d.style.opacity = on ? 1 : 0;
    d.style.transform = on ? 'scale(1)' : 'scale(1.4)'; };
})();
"""


def iso(h, m=0):
    d = dt.datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
    return d.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


TASKS = [
    # same priority + time: the page sorts by priority then date, so only then does a drag keep the new order
    {"id": "a", "title": "Read 5 pages", "status": False, "priority": "MEDIUM", "dueDate": iso(21)},
    {"id": "b", "title": "Code 20 mins", "status": False, "priority": "MEDIUM", "dueDate": iso(21)},
    {"id": "c", "title": "15 push-ups", "status": False, "priority": "MEDIUM", "dueDate": iso(21)},
]


class Rec:
    """CDP screencast -> constant 30 fps PNG frames (each frame = latest screencast image at that time)."""

    def __init__(self, pg, name):
        self.pg, self.dir = pg, OUT / name
        self.dir.mkdir(parents=True, exist_ok=True)
        for f in self.dir.glob("*.png"): f.unlink()
        self.cdp = pg.context.new_cdp_session(pg)
        self.shots, self.events, self.t0 = [], {}, None
        self.cdp.on("Page.screencastFrame", self._frame)
        self.cdp.send("Page.startScreencast", {"format": "png", "maxWidth": VW * 2, "maxHeight": VH * 2, "everyNthFrame": 1})

    def _frame(self, e):
        t = time.time()
        if self.t0 is None: self.t0 = t
        self.shots.append((t - self.t0, e["data"]))
        self.cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})

    def mark(self, k): self.events[k] = round(time.time() - (self.t0 or time.time()), 3)

    def wait(self, ms):          # keep pumping events while waiting
        self.pg.wait_for_timeout(ms)

    def stop(self):
        self.cdp.send("Page.stopScreencast")
        dur = self.shots[-1][0] + 0.5
        j, img = 0, None
        for n in range(int(dur * FPS)):
            t = n / FPS
            while j + 1 < len(self.shots) and self.shots[j + 1][0] <= t: j += 1
            im = Image.open(io.BytesIO(base64.b64decode(self.shots[j][1]))).convert("RGB")
            if im.size != (VW * 2, VH * 2): im = im.resize((VW * 2, VH * 2), Image.LANCZOS)
            im.save(self.dir / f"{n + 1:04d}.png")
        (self.dir.parent / f"{self.dir.name}.json").write_text(json.dumps({"frames": int(dur * FPS), "events": self.events}, indent=1))
        print(self.dir.name, f"{dur:.1f}s", len(self.shots), "screencast frames", self.events)


def tap(pg, R, loc, key):
    box = loc.bounding_box(); x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.evaluate("([x,y]) => window.__touchAt(x,y,true)", [x, y]); R.wait(250)
    R.mark(key); loc.click(force=True); R.wait(200)
    pg.evaluate("([x,y]) => window.__touchAt(x,y,false)", [x, y])


def drag(pg, R, src, dst, key, steps=28):
    a, b = src.bounding_box(), dst.bounding_box()
    x0, y0 = a["x"] + a["width"] * 0.55, a["y"] + a["height"] / 2
    x1, y1 = x0, b["y"] + b["height"] * 0.25
    pg.evaluate("([x,y]) => window.__touchAt(x,y,true)", [x0, y0])
    pg.mouse.move(x0, y0); R.wait(200); pg.mouse.down(); R.wait(350); R.mark(key)
    for i in range(1, steps + 1):
        k = i / steps; k = k * k * (3 - 2 * k)
        x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        pg.mouse.move(x, y); pg.evaluate("([x,y]) => window.__touchAt(x,y,true)", [x, y]); R.wait(30)
    R.wait(250); pg.mouse.up(); R.mark(key + "_drop")
    pg.evaluate("([x,y]) => window.__touchAt(x,y,false)", [x1, y1])


def open_story(pg, sid, args=None):
    pg.goto(SB.format(sid), wait_until="networkidle"); pg.wait_for_timeout(1500)
    if args:
        pg.evaluate("([sid, a]) => window.__STORYBOOK_PREVIEW__.channel.emit('updateStoryArgs', {storyId: sid, updatedArgs: a})",
                    [sid, args])
        pg.wait_for_timeout(1000)
    pg.add_script_tag(content=TOUCH_JS)


def rec_tasks(pg):
    sid = "features-taskmanagement-tasks--default"
    open_story(pg, sid, {"tasks": TASKS})
    R = Rec(pg, "tasks")
    R.wait(1500)
    cards = lambda t: pg.locator("div", has_text=t).filter(has=pg.get_by_label("Mark as complete")).last
    tap(pg, R, cards("Read 5 pages").get_by_label("Mark as complete"), "tick_read")
    R.wait(500)                       # the story has no backend: persist the tick like the app's API would
    done = [dict(t, status=True) if t["id"] == "a" else t for t in TASKS]
    pg.evaluate("([sid, a]) => window.__STORYBOOK_PREVIEW__.channel.emit('updateStoryArgs', {storyId: sid, updatedArgs: a})",
                [sid, {"tasks": done}])
    R.wait(2200)
    push, code = cards("15 push-ups"), cards("Code 20 mins")
    drag(pg, R, push, code, "drag_push")
    R.wait(2000)
    R.stop()


def rec_create(pg):
    open_story(pg, "features-taskmanagement-addtask--default")
    R = Rec(pg, "create")
    R.wait(1000)
    t = pg.get_by_placeholder("Task title")
    tap(pg, R, t, "tap_title")
    R.mark("type"); t.type("Read 5 pages", delay=110); R.wait(900)
    tap(pg, R, pg.get_by_text("Due date", exact=True), "tap_due")
    R.wait(1300)
    tomorrow = str((dt.date.today() + dt.timedelta(days=1)).day)
    tap(pg, R, pg.get_by_text(tomorrow, exact=True).first, "tap_tomorrow")
    R.wait(1800)
    R.stop()


def rec_streak(pg):
    open_story(pg, "features-achievement-productivityreview--high-streak")
    R = Rec(pg, "streak")
    R.wait(3000)
    R.stop()


def main(which):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": VW, "height": VH}, device_scale_factor=2, has_touch=False)
        if which in ("tasks", "all"): rec_tasks(pg)
        if which in ("create", "all"): rec_create(pg)
        if which in ("streak", "all"): rec_streak(pg)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
