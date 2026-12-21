"""Record a MakeCode build from <pkg>/steps.json (style 5 `screencast`).

cd ad_motion && ../.venv/bin/python screencast/mk_record.py <pkg> [--intro]
 -> <pkg>/assets/rec/build.mp4 + build.json   {"fps", "viewport", "events": [{t0, t1, line, do, args, show, rect,
    point}], "js"}; build fails (no files kept) when the program's JavaScript differs from steps.json expect_js.
 --intro -> also intro.mp4 + intro.json: the finished program built off camera, then recorded running (presses).
"""
import json, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "lab")]
from screencast.steps import load_steps, validate  # noqa: E402

VIEWPORT = (1920, 1080)
FPS = 30
LEAD, TAIL = 1.0, 1.5            # seconds of still footage before the first and after the last action
PAUSE = 0.9                      # > timeline.PRE: a line's footage never cuts the end of the previous action


def same_js(a, b):
    return re.sub(r"\s+", "", a or "") == re.sub(r"\s+", "", b or "")


def same_code(tool, a, b):
    """MakeCode: JavaScript equal ignoring whitespace. Scratch: same program JSON (sprites, scripts, backdrop)."""
    if tool == "scratch":
        try:
            return json.loads(a) == json.loads(b)
        except (TypeError, ValueError):
            return False
    return same_js(a, b)


def check_events(doc, line_order):
    errs = []
    w, h = doc.get("viewport", VIEWPORT)
    ev = doc["events"]
    for i, e in enumerate(ev):
        r = e["rect"]
        if r["x"] < -2 or r["y"] < -2 or r["x"] + r["w"] > w + 2 or r["y"] + r["h"] > h + 2:
            errs.append(f"event {i} ({e['do']}) rect outside the page: {r}")
        if e["t1"] < e["t0"]:
            errs.append(f"event {i} ends before it starts")
        if i and e["t0"] < ev[i - 1]["t0"]:
            errs.append(f"event {i} out of time order")
    pos = [line_order.index(e["line"]) for e in ev if e["line"] in line_order]
    if pos != sorted(pos):
        errs.append("events out of script line order")
    return errs


def _act(mk, s):
    """Run one steps.json action on the tool's driver (method name = action, keyword args = args)."""
    a, do = s["args"], s["do"]
    if do == "wait":
        mk.page.wait_for_timeout(int(float(a["s"]) * 1000))
        return {"rect": mk.sim_rect(), "point": mk.pos}
    if do == "new_project":
        return {"rect": {"x": 0, "y": 0, "w": VIEWPORT[0], "h": VIEWPORT[1]}, "point": mk.pos}
    return getattr(mk, do)(**a)


def driver_for(tool):
    if tool == "scratch":
        from screencast.scratch_driver import Scratch
        return Scratch
    from screencast.mk_driver import MakeCode
    return MakeCode


def run_steps(mk, steps, sc=None):
    events = []
    for s in steps:
        t0 = sc.now() if sc else 0.0
        r = _act(mk, s)
        t1 = sc.now() if sc else 0.0
        mk.page.wait_for_timeout(int(PAUSE * 1000))     # a beat after each action: camera settles, next line's
                                                        # footage (timeline.PRE before its action) starts after this
        events.append({"t0": round(t0, 3), "t1": round(t1, 3), "line": s["line"], "do": s["do"], "args": s["args"],
                       "show": s["show"], "rect": {k: round(v, 1) for k, v in r["rect"].items()},
                       "point": [round(v, 1) for v in r["point"]],
                       **({"src": {k: round(v, 1) for k, v in r["src"].items()}} if r.get("src") else {})})
    return events


def record(pkg, intro=False):
    from playwright.sync_api import sync_playwright
    import tinkercad_rec as TR
    from screencast.steps import TOOL
    pdir = ROOT / pkg
    doc = load_steps(pdir / "steps.json")
    lines = json.loads((pdir / "script.json").read_text())
    errs = validate(doc, lines)
    if errs:
        raise SystemExit("steps.json: " + "; ".join(errs))
    tool = doc.get("tool", "makecode")
    Drv = driver_for(tool)
    expect = doc[TOOL[tool]["expect"]]
    out = pdir / "assets" / "rec"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br, pg0 = TR.page(p)
        pg = pg0.context.new_page()
        mk = Drv(pg, doc.get("project", pkg))
        mk.setup(viewport=VIEWPORT)
        sc = TR.Screencast(pg).start()
        pg.wait_for_timeout(int(LEAD * 1000))
        events = run_steps(mk, [s for s in doc["steps"] if s["do"] != "new_project"], sc)
        pg.wait_for_timeout(int(TAIL * 1000))
        sc.stop()
        js = mk.get_code()
        if not same_code(tool, js, expect):
            raise SystemExit(f"program differs from {TOOL[tool]['expect']}:\n{js}")
        build = {"fps": FPS, "viewport": list(VIEWPORT), "events": events, "js": js, "recorded": time.strftime("%F %T")}
        errs = check_events(build, [l["id"] for l in lines])
        if errs:
            raise SystemExit("events: " + "; ".join(errs))
        sc.write(out / "build.mp4", FPS)
        (out / "build.json").write_text(json.dumps(build, indent=1))
        if intro:
            # finished program built off camera, then recorded running with the presses from steps.json
            mk2 = Drv(pg, doc.get("project", pkg) + " demo")
            mk2.setup(viewport=VIEWPORT)
            run_steps(mk2, [s for s in doc["steps"] if s["do"] not in ("new_project", "press", "run", "wait")])
            sc2 = TR.Screencast(pg).start()
            pg.wait_for_timeout(1500)
            intro_steps = [{"args": {}, "show": {}, "line": "intro", **s} for s in doc.get("intro", [])]
            ev2 = run_steps(mk2, intro_steps or [s for s in doc["steps"] if s["do"] == "press"], sc2)
            pg.wait_for_timeout(1500)
            sc2.stop()
            sc2.write(out / "intro.mp4", FPS)
            (out / "intro.json").write_text(json.dumps({"fps": FPS, "viewport": list(VIEWPORT), "events": ev2},
                                                       indent=1))
        pg.close()
    print("recorded", out)


if __name__ == "__main__":
    record(sys.argv[1], intro="--intro" in sys.argv)
