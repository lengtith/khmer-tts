"""Record the potentiometer Tinkercad sims (design "Potentiometer Lesson", https://www.tinkercad.com/things/4RBJxzZ8M12).

cd ad_motion && ../.venv/bin/python potentiometer/record_sim.py read|led
Types the sketch (lab/tc_code.py), opens code + Serial Monitor (lab/tc_serial.prep), starts the simulation inside the
recording, then turns the knob by mouse: min -> max -> min. Writes out/<name>_raw.mp4 (+ .json with the monitor rect
and the pot / circuit rects in CSS px). Then: lab/tc_screen.py ingest out/<name>_raw.mp4 assets/sim/<name>_screen.mp4
"""
import json, math, pathlib, sys, time

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "lab"))
import tinkercad_rec as TR, tc_build as B, tc_serial as TS, tc_code  # noqa: E402

SKETCH = {"read": "pot_read.ino", "led": "pot_led.ino"}
A_MIN, A_MAX = -80.0, 245.0          # knob angles (deg, math convention) past both ends: reads 0 and 1023


def knob_geo(pg):
    pot = next(q for q in B.parts(pg) if "potentiometer" in q["part"])
    x, y, w, h = pot["box"]
    return x + w / 2, y + h * 0.42, w * 0.32, pot["box"]


def turn(pg, geo, a_from, a_to, secs):
    cx, cy, r, _ = geo
    n = max(2, int(secs / 0.05))
    pt = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    pg.mouse.move(*pt(a_from)); pg.mouse.down()
    for k in range(1, n + 1):
        u = k / n; u = u * u * (3 - 2 * u)                  # ease in/out
        pg.mouse.move(*pt(a_from + (a_to - a_from) * u)); pg.wait_for_timeout(50)
    pg.mouse.up()


def main(name, seconds=18.5):
    tc_code.set_code((D / "assets" / "sim" / SKETCH[name]).read_text(), start=False)
    out = D / "out" / f"{name}_raw.mp4"
    out.parent.mkdir(exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = TR.page(p)
        sc = TR.Screencast(pg)
        sc.cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1920, "height": 1080, "deviceScaleFactor": 2,
                                                           "mobile": False})
        pg.wait_for_timeout(2000)
        TS.prep(pg, out)
        geo = knob_geo(pg)       # never drag the knob before the simulation runs: that moves the whole part
        parts = {q["part"]: q["box"] for q in B.parts(pg)}
        sc.start(); t0 = time.time(); log = []
        pg.wait_for_timeout(400)
        assert TR.sim_button(pg, "Start Simulation"), "no Start Simulation button"
        log.append(("start", time.time() - t0))
        mon = pg.locator(".js-code_panel__serial__text").first
        while not mon.inner_text().strip() and time.time() - t0 < 12:   # compiling: wait for the first line
            pg.wait_for_timeout(100)
        log.append(("running", time.time() - t0)); pg.wait_for_timeout(700)
        turn(pg, geo, 90, A_MIN, 1.4); pg.wait_for_timeout(900)          # to the 0 end
        log.append(("up", time.time() - t0)); turn(pg, geo, A_MIN, A_MAX, 5.5)
        log.append(("top", time.time() - t0)); pg.wait_for_timeout(1500)
        log.append(("down", time.time() - t0)); turn(pg, geo, A_MAX, 90, 3.0)
        log.append(("middle", time.time() - t0)); pg.wait_for_timeout(1500)
        pg.mouse.move(5, 1075)
        while time.time() - t0 < seconds:
            pg.wait_for_timeout(50)
        sc.stop()
        text = pg.locator(".js-code_panel__serial__text").first.inner_text()
        TR.sim_button(pg, "Stop Simulation")
        sc.cdp.send("Emulation.clearDeviceMetricsOverride")
    sc.write(out, 30, seconds, from_first_frame=True)
    meta = json.loads(out.with_suffix(".json").read_text())
    meta.update(pot=geo[3], parts=parts, events=log)
    out.with_suffix(".json").write_text(json.dumps(meta))
    vals = text.split(); print("min", min(int(v) for v in vals if v.isdigit()), "max", max(int(v) for v in vals if v.isdigit()))
    import itertools; print("runs", [(k, len(list(g))) for k, g in itertools.groupby(vals)])
    print(name, "serial lines", len(vals), "first", vals[:3], "max/last", vals[-12:])
    print("events", log)


if __name__ == "__main__":
    main(sys.argv[1])
