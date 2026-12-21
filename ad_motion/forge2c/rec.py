"""Record a Forge2C Tinkercad sim: type the sketch, open code + Serial Monitor, start the simulation inside the
recording, then do timed actions (press a button part, type into the Serial Monitor).

cd ad_motion && ../.venv/bin/python forge2c/rec.py <pkg> <name> <seconds> [press:<t>[:<part>[:<hold>]] ...] [type:<t>:<text> ...]
  sketch  <pkg>/assets/sim/<name>.ino, design from forge2c/designs.json[<pkg>] (opened if not the current tab)
  times   seconds after the first Serial Monitor line (or after Start if the sketch prints nothing at boot: wait:0)
  simon:<t>:<n>  play the Color Memory Game (reads the sequence from the monitor), lose in round n
  part    substring of the part kind (default "pushbutton"); n-th part: pushbutton#2
Writes <pkg>/out/<name>_raw.mp4 (+ .json: monitor rect, parts, events, final monitor text), then ingests it to
<pkg>/assets/sim/<name>_screen.mp4 (+ .json with "board").
"""
import json, pathlib, sys, time

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path[:0] = [str(ROOT / "lab"), str(D)]
import tinkercad_rec as TR, tc_build as B, tc_serial as TS, tc_code, tc_screen  # noqa: E402

MON_TEXT = ".js-code_panel__serial__text"


def open_design(pkg):
    url = json.loads((D / "designs.json").read_text())[pkg]["url"]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = TR.page(p)
        if url not in pg.url:
            pg.goto(url); pg.wait_for_timeout(9000)
    return url


def parse(args):
    acts = []
    for a in args:
        kind, rest = a.split(":", 1)
        if kind == "press":
            f = rest.split(":")
            acts.append((float(f[0]), "press", f[1] if len(f) > 1 and f[1] else "pushbutton", float(f[2]) if len(f) > 2 else 0.18))
        elif kind == "type":
            t, text = rest.split(":", 1)
            acts.append((float(t), "type", text, None))
        elif kind == "light":                   # light:<t>:<frac of the photoresistor slider>
            t, frac = rest.split(":")
            acts.append((float(t), "light", frac, None))
        elif kind == "simon":                   # simon:<t>:<round to lose> - play the Color Memory Game
            t, lose = rest.split(":")
            acts.append((float(t), "simon", lose, None))
        elif kind == "wait":
            acts.append((float(rest), "nowait", None, None))
    return sorted(acts, key=lambda x: x[0])


def part_center(pg, spec):
    kind, _, n = spec.partition("#")
    q = [p for p in B.parts(pg) if kind in p["part"]][int(n or 1) - 1]
    x, y, w, h = q["box"]
    return x + w / 2, y + h / 2


KNOB = """() => { const k=[...document.querySelectorAll('circle.cgfx__knob')].map(e=>e.getBoundingClientRect()).filter(r=>r.width)[0];
  const g=[...document.querySelectorAll('g.cgfx__slider-brightness')].map(e=>e.getBoundingClientRect()).filter(r=>r.width)[0];
  return k && g ? [k.x+k.width/2, k.y+k.height/2, g.x, g.width] : null; }"""


def set_light(pg, frac):
    """Select the photoresistor (its brightness slider appears above it) and drag the knob to frac of the slider."""
    if not pg.evaluate(KNOB):
        x, y = part_center(pg, "resistor-ldr"); pg.mouse.click(x, y - 8); pg.wait_for_timeout(700)
    kx, ky, gx, gw = pg.evaluate(KNOB)
    tx = gx + gw * float(frac)
    pg.mouse.move(kx, ky); pg.mouse.down()
    for k in range(1, 16):
        pg.mouse.move(kx + (tx - kx) * k / 15, ky); pg.wait_for_timeout(30)
    pg.mouse.up()


def play_simon(pg, mon, lose, t_end, t0):
    """Press any button to start, then each round: wait for "Your turn", read the round's sequence from the
    "Round N: a b c" line and press the matching buttons (pushbutton#1..#4 = colours 0..3). In round `lose` the
    last press is a wrong colour, so the game ends with its score."""
    def press(c):
        x, y = part_center(pg, f"pushbutton#{c + 1}")
        pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(350); pg.mouse.up(); pg.mouse.move(5, 1075)
        pg.wait_for_timeout(450)
    press(0)
    turns = 0
    while time.time() - t0 < t_end:
        lines = mon.inner_text().split("\n")
        if "Game over" in " ".join(lines):
            return
        if sum(1 for l in lines if l.strip() == "Your turn") > turns:
            turns += 1
            seq = [int(v) for v in [l for l in lines if l.startswith("Round ")][-1].split(":")[1].split()]
            for i, c in enumerate(seq):
                press((c + 1) % 4 if (len(seq) == int(lose) and i == len(seq) - 1) else c)
        pg.wait_for_timeout(100)


def serial_input(pg):
    """The Serial Monitor's send box (input next to the Send button)."""
    return pg.locator(".js-code_panel__serial__input, .code_panel__serial input, input[placeholder*='Serial' i]")\
        .locator("visible=true").first


def main(pkg, name, seconds, acts):
    P = ROOT / pkg
    open_design(pkg)
    tc_code.set_code((P / "assets" / "sim" / f"{name}.ino").read_text(), start=False)
    out = P / "out" / f"{name}_raw.mp4"
    out.parent.mkdir(exist_ok=True)
    wait_first = not any(a[1] == "nowait" for a in acts)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = TR.page(p)
        sc = TR.Screencast(pg)
        sc.cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1920, "height": 1080, "deviceScaleFactor": 2,
                                                           "mobile": False})
        pg.wait_for_timeout(2000)
        TS.prep(pg, out)
        parts = {f'{q["part"]}#{q["idx"]}': q["box"] for q in B.parts(pg)}
        centers = {a[2]: part_center(pg, a[2]) for a in acts if a[1] == "press"}
        sc.start(); t0 = time.time(); log = []
        pg.wait_for_timeout(400)
        assert TR.sim_button(pg, "Start Simulation"), "no Start Simulation button"
        log.append(("start", time.time() - t0))
        mon = pg.locator(MON_TEXT).first
        if wait_first:
            while not mon.inner_text().strip() and time.time() - t0 < 15:
                pg.wait_for_timeout(50)
        else:
            pg.wait_for_timeout(3000)
        tb = time.time() - t0
        log.append(("first", tb))
        for t, kind, arg, hold in acts:
            if kind == "nowait":
                continue
            while time.time() - t0 < tb + t:
                pg.wait_for_timeout(20)
            if kind == "press":
                x, y = centers[arg]
                pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(int(hold * 1000)); pg.mouse.up()
                pg.mouse.move(5, 1075)
            elif kind == "type":
                box = serial_input(pg)
                box.click(); pg.keyboard.type(arg, delay=60); pg.keyboard.press("Enter")
                pg.mouse.move(5, 1075)
            elif kind == "light":
                set_light(pg, arg)
            elif kind == "simon":
                play_simon(pg, mon, arg, seconds - 3, t0)
            log.append((kind + ":" + arg, time.time() - t0))
        while time.time() - t0 < seconds:
            pg.wait_for_timeout(50)
        sc.stop()
        text = mon.inner_text()
        TR.sim_button(pg, "Stop Simulation")
        sc.cdp.send("Emulation.clearDeviceMetricsOverride")
    sc.write(out, 30, seconds, from_first_frame=True)
    meta = json.loads(out.with_suffix(".json").read_text())
    meta.update(parts=parts, events=log, text=text)
    out.with_suffix(".json").write_text(json.dumps(meta))
    scr = P / "assets" / "sim" / f"{name}_screen.mp4"
    tc_screen.ingest(out, scr, board=True)
    m2 = json.loads(scr.with_suffix(".json").read_text())
    m2.update(events=log, text=text, parts=parts)
    scr.with_suffix(".json").write_text(json.dumps(m2))
    print(name, "events", log)
    print("monitor:", text.replace("\n", " | ")[:600])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), parse(sys.argv[4:]))
