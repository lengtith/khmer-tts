"""Forge2C Tinkercad designs: create a NEW circuit design per lesson (CLAUDE.md) and build its circuit by mouse.

cd ad_motion && ../.venv/bin/python forge2c/tc_new.py new "<Design name>"     -> prints the editor URL
               ../.venv/bin/python forge2c/tc_new.py build <lesson>             (open editor tab, see BUILDS)
               ../.venv/bin/python forge2c/tc_new.py parts                      (list parts + terminal names)
               ../.venv/bin/python forge2c/tc_new.py shot out.png
Needs the signed-in window from lab/tinkercad_rec.py launch (seksaathinkercatseksaa account). Never types passwords.
"""
import json, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent / "lab"))
import tinkercad_rec as TR, tc_build as B  # noqa: E402

DESIGNS = D / "designs.json"          # lesson -> {"name", "url"}


def _designs():
    return json.loads(DESIGNS.read_text()) if DESIGNS.exists() else {}


def new(name, lesson=None):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = TR.page(p)
        if "/dashboard/" not in pg.url.split("?")[0]:
            pg.goto("https://www.tinkercad.com/dashboard/designs/circuits"); pg.wait_for_timeout(6000)
        pg.get_by_text("Create", exact=True).first.click(); pg.wait_for_timeout(1200)
        items = pg.get_by_text("Circuits", exact=True).locator("visible=true")
        i = max(range(items.count()), key=lambda j: items.nth(j).bounding_box()["x"])   # the dropdown item
        items.nth(i).click(); pg.wait_for_timeout(10000)
        ed = pg.context.pages[-1]
        B.viewport(ed); ed.wait_for_timeout(1500)
        rename(ed, name)
        url = ed.url.split("?")[0]
        print(url)
        if lesson:
            d = _designs(); d[lesson] = {"name": name, "url": url}
            DESIGNS.write_text(json.dumps(d, indent=1))
        return url


def rename(pg, name):
    s = pg.get_by_placeholder("Search").locator("visible=true")
    if s.count():
        s.first.fill("")                          # an earlier mistyped name can sit in the parts search
    pg.mouse.click(150, 24); pg.wait_for_timeout(500)   # design title (top left, 1920x1080 layout)
    pg.keyboard.press("Meta+A"); pg.keyboard.type(name, delay=10); pg.keyboard.press("Enter")
    pg.wait_for_timeout(1200)
    pg.mouse.click(900, 700); pg.wait_for_timeout(300)


def close_toasts(pg):
    pg.add_style_tag(content=".new-feature-details-toast-theme, .tippy-popper { display: none !important; }")


def search_part(pg, label):
    """Type in the Components search so any part (also outside 'Basic') has a tile."""
    s = pg.get_by_placeholder("Search").locator("visible=true").first
    s.click(); pg.keyboard.press("Meta+A"); pg.keyboard.type(label, delay=10); pg.wait_for_timeout(1500)


def add(pg, label, x, y, search=None):
    before = len(B.parts(pg))
    if search:
        search_part(pg, search)
    B.add_part(pg, label, x, y)
    ps = B.parts(pg)
    assert len(ps) == before + 1, (label, len(ps), before)
    return ps[-1]["idx"]


def find(pg, kind, n=0):
    return [q for q in B.parts(pg) if kind in q["part"]][n]["idx"]


# ---------------------------------------------------------------- circuits (1920x1080 CSS layout)
def build_scope(pg):
    """W1: Uno + pushbutton D2 -> GND (INPUT_PULLUP, no resistor)."""
    uno = add(pg, "Arduino Uno R3", 640, 640)
    btn = add(pg, "Pushbutton", 1150, 330)
    B.wire(pg, (uno, "D2"), (btn, "Terminal 1b"))
    B.wire(pg, (btn, "Terminal 2b"), (uno, "GND"))
    return uno, btn


def fit(pg):
    pg.mouse.click(24, 121); pg.wait_for_timeout(1300)        # zoom-to-fit button (1920x1080 layout)


def empty_spot(pg):
    """A canvas point with no part, wire or panel under it."""
    for x, y in ((1150, 1040), (900, 1040), (60, 1040), (1150, 160), (60, 160), (700, 160)):
        if pg.evaluate("""([x, y]) => { const e = document.elementFromPoint(x, y);
                return !!e && e.tagName === 'svg'; }""", [x, y]):
            return x, y
    raise RuntimeError("no empty canvas spot")


def close_code(pg):
    if pg.locator(".CodeMirror:visible").count():
        pg.mouse.click(1610, 72); pg.wait_for_timeout(1500)        # toolbar "Code" toggle (1920x1080 layout)


def clear_all(pg, keep=("uno",)):
    """Delete every part of the open design except `keep` kinds (only for a design this project made): click part,
    toolbar trash. (Select-all keys and Delete do nothing here, dragging on the canvas pans it, and Tinkercad will
    not delete the last Uno.)"""
    close_code(pg)
    left = lambda: [q for q in B.parts(pg) if not any(k in q["part"] for k in keep)]
    for _ in range(80):
        if not left():
            return
        fit(pg)
        ps = left()                                              # positions AFTER the zoom-to-fit
        q = min(ps, key=lambda q: q["box"][2] * q["box"][3])     # small parts first, the Uno last
        x, y, w, h = q["box"]
        for fx, fy in ((0.5, 0.35), (0.5, 0.5), (0.5, 0.2), (0.3, 0.5), (0.7, 0.5), (0.5, 0.8)) * 3:
            pg.mouse.click(x + w * fx, y + h * fy); pg.wait_for_timeout(1100)
            pg.mouse.click(119, 72); pg.wait_for_timeout(1100)     # trash
            if len(left()) < len(ps):
                break
        else:
            raise AssertionError(("not deleted", q["part"]))
    raise RuntimeError("clear_all: parts left")


def frame_uno(pg, width=580, center=(620, 820)):
    """Zoom (mouse wheel) until the Uno is ~`width` px wide, then pan (drag empty canvas) its centre to `center`."""
    for _ in range(40):
        x, y, w, h = [q for q in B.parts(pg) if "uno" in q["part"]][0]["box"]
        if abs(w - width) < 40:
            break
        pg.mouse.move(*empty_spot(pg)); pg.mouse.wheel(0, 120 if w > width else -120); pg.wait_for_timeout(300)
    x, y, w, h = [q for q in B.parts(pg) if "uno" in q["part"]][0]["box"]
    sx, sy = empty_spot(pg)
    dx, dy = center[0] - (x + w / 2), center[1] - (y + h / 2)
    pg.mouse.move(sx, sy); pg.mouse.down()
    for k in range(1, 21):
        pg.mouse.move(sx + dx * k / 20, sy + dy * k / 20); pg.wait_for_timeout(20)
    pg.mouse.up(); pg.wait_for_timeout(500)
    return [q for q in B.parts(pg) if "uno" in q["part"]][0]["box"]


def delete_part(pg, idx):
    n = len(B.parts(pg))
    x, y, w, h = [q for q in B.parts(pg) if q["idx"] == idx][0]["box"]
    pg.mouse.click(x + w / 2, y + h * 0.3); pg.wait_for_timeout(400)
    pg.keyboard.press("Delete"); pg.wait_for_timeout(700)
    assert len(B.parts(pg)) == n - 1, ("not deleted", idx)


def wire_c(pg, a, b, color):
    B.wire(pg, a, b)
    B.wire_color(pg, a, b, color)


def tpos(pg, idx, name, k=0):
    return [(t["x"], t["y"]) for q in B.parts(pg) if q["idx"] == idx for t in q["terms"] if t["name"] == name][k]


def click_wire(pg, a, b):
    """Wire between two screen points (start may be a busy terminal; the END must be a free one)."""
    (x0, y0), (x1, y1) = a, b
    pg.mouse.click(x0, y0); pg.wait_for_timeout(300)
    pg.mouse.move((x0 + x1) / 2, (y0 + y1) / 2); pg.wait_for_timeout(100)
    pg.mouse.click(x1, y1); pg.wait_for_timeout(500)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)


def color_at(pg, a, b, color, frac=0.3):
    """Recolour the wire running from point a to point b (clicked `frac` of the way along)."""
    pg.mouse.click(a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac); pg.wait_for_timeout(600)
    find_opt = """c => { const o = [...document.querySelectorAll('li.editor__dropdown__list__option')]
        .find(e => e.offsetParent && e.innerText.trim() === c); if (!o) return null;
        const r = o.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }"""
    if not pg.evaluate(find_opt, color):
        pg.mouse.click(396, 73); pg.wait_for_timeout(500)
    xy = pg.evaluate(find_opt, color)
    if xy:
        pg.mouse.click(*xy); pg.wait_for_timeout(400)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)


def build_arrays(pg, pins=(7, 6, 5, 4, 3, 2), piezo=True):
    """Also W4 (pins=(13,)): one LED on D13 + piezo on D8.
    W2: Uno; six LEDs straight above D7..D2 (left to right), cathode -> 220 ohm -> GND rail -> top GND;
    piezo D8 -> GND. Order matters: a wire cannot END on a terminal that already has a wire, and later wires crossing
    a terminal steal its clicks, so the rail is wired first and every wire ends on a free terminal."""
    clear_all(pg)
    if not [q for q in B.parts(pg) if "uno" in q["part"]]:
        add(pg, "Arduino Uno R3", 700, 760)
    print("uno", frame_uno(pg))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(800)
    pg.get_by_placeholder("Search").locator("visible=true").first.fill(""); pg.wait_for_timeout(1200)
    uno = find(pg, "uno")
    px = [tpos(pg, uno, f"D{n}")[0] for n in pins]
    mid = sum(px) / len(px)
    leds, res = [], []
    for k in range(len(pins)):
        x = mid + (k - (len(pins) - 1) / 2) * 80
        leds.append(add(pg, "LED", x, 240))
        res.append(add(pg, "Resistor", x - 8, 390))
    pg.get_by_placeholder("Search").locator("visible=true").first.fill("")
    pz = add(pg, "Piezo", 1250, 330, search="Piezo") if piezo else None
    pg.get_by_placeholder("Search").locator("visible=true").first.fill(""); pg.wait_for_timeout(800)
    for r in res:
        B.set_resistance(pg, r, 220)
    pg.mouse.click(*empty_spot(pg)); pg.keyboard.press("Escape")
    for k in range(len(res) - 1):                           # GND rail, left to right
        click_wire(pg, tpos(pg, res[k + 1], "Terminal 1"), tpos(pg, res[k], "Terminal 1")) if k == 0 else \
            click_wire(pg, tpos(pg, res[k], "Terminal 1"), tpos(pg, res[k + 1], "Terminal 1"))
    click_wire(pg, tpos(pg, uno, "GND", 0), _busy(tpos(pg, res[0], "Terminal 1")))   # busy end: a few px up the lead
    for k in range(len(pins)):
        click_wire(pg, tpos(pg, leds[k], "Cathode"), tpos(pg, res[k], "Terminal 2"))
    for k, n in enumerate(pins):
        click_wire(pg, tpos(pg, leds[k], "Anode"), tpos(pg, uno, f"D{n}"))
    P = lambda *a: tpos(pg, *a)
    if piezo:
        click_wire(pg, P(pz, "Positive"), P(uno, "D8"))
        click_wire(pg, P(pz, "Negative"), P(uno, "GND", 1))
        color_at(pg, P(pz, "Positive"), P(uno, "D8"), "Red")
        color_at(pg, P(pz, "Negative"), P(uno, "GND", 1), "Black")
    for k, n in enumerate(pins):
        color_at(pg, P(leds[k], "Anode"), P(uno, f"D{n}"), "Orange")
    for k in range(len(res) - 1):
        color_at(pg, P(res[k], "Terminal 1"), P(res[k + 1], "Terminal 1"), "Black", 0.5)
    color_at(pg, P(res[0], "Terminal 1"), P(uno, "GND", 0), "Black")
    return uno, leds, res, pz


def build_string(pg):
    """W3: photoresistor 5V -> A0, 10 kohm A0 -> GND (voltage divider; more light = higher reading).
    Expects the Uno, LDR (idx 1) and resistor (idx 2) already placed; every wire starts on a free terminal."""
    uno, ldr, r = find(pg, "uno"), find(pg, "resistor-ldr"), [q["idx"] for q in B.parts(pg) if q["part"] == "resistor"][0]
    B.set_resistance(pg, r, 10000)
    pg.mouse.click(*empty_spot(pg)); pg.keyboard.press("Escape")
    P = lambda *a: tpos(pg, *a)
    click_wire(pg, P(uno, "5V"), P(ldr, "Terminal 1"))
    click_wire(pg, P(uno, "A0"), P(ldr, "Terminal 2"))
    click_wire(pg, P(r, "Terminal 2"), P(ldr, "Terminal 2"))
    click_wire(pg, P(uno, "GND", 1), P(r, "Terminal 1"))
    color_at(pg, P(uno, "5V"), P(ldr, "Terminal 1"), "Red")
    color_at(pg, P(uno, "A0"), P(ldr, "Terminal 2"), "Yellow")
    color_at(pg, P(uno, "GND", 1), P(r, "Terminal 1"), "Black")
    return uno, ldr, r


def build_random(pg):
    """W5: Uno; LED above D13 -> 220 ohm -> top GND; pushbutton to the right, D2 -> Terminal 1b, Terminal 2b -> GND
    (power header). Expects only the Uno, framed with frame_uno."""
    pg.get_by_placeholder("Search").locator("visible=true").first.fill(""); pg.wait_for_timeout(1000)
    uno = find(pg, "uno")
    x13 = tpos(pg, uno, "D13")[0]
    led = add(pg, "LED", x13, 240)
    res = add(pg, "Resistor", x13 - 8, 390)
    btn = add(pg, "Pushbutton", x13 + 420, 330)
    B.set_resistance(pg, res, 220)
    pg.mouse.click(*empty_spot(pg)); pg.keyboard.press("Escape")
    P = lambda *a: tpos(pg, *a)
    click_wire(pg, P(uno, "GND", 0), P(res, "Terminal 1"))
    click_wire(pg, P(led, "Cathode"), P(res, "Terminal 2"))
    click_wire(pg, P(led, "Anode"), P(uno, "D13"))
    click_wire(pg, P(uno, "D2"), P(btn, "Terminal 1b"))
    click_wire(pg, P(btn, "Terminal 2b"), P(uno, "GND", 1))
    color_at(pg, P(led, "Anode"), P(uno, "D13"), "Orange")
    color_at(pg, P(res, "Terminal 1"), P(uno, "GND", 0), "Black")
    color_at(pg, P(uno, "D2"), P(btn, "Terminal 1b"), "Blue")
    color_at(pg, P(btn, "Terminal 2b"), P(uno, "GND", 1), "Black")
    return uno, led, res, btn


def _busy(pt, dy=-4):
    """Point a few px along a lead from a terminal that already has a wire (a click exactly on it grabs that wire)."""
    return pt[0], pt[1] + dy


def build_simon(pg, inputs_only=False):
    """Color Memory Game: LEDs red/green/blue/yellow on D5..D2 (left to right) with 220 ohm to a GND rail (top GND);
    four pushbuttons left of the LEDs above D11..D8 (pin -> Terminal 1b); button GND rail hops 2b -> next 2a (2a/2b
    are joined inside the part, so every wire starts and ends on a free terminal) -> LED rail; piezo at the far left,
    + -> D12, - -> first button 2a. Expects only the framed Uno (inputs_only: LEDs already built)."""
    P = lambda *a: tpos(pg, *a)
    if inputs_only:
        uno = find(pg, "uno")
        leds = [q["idx"] for q in B.parts(pg) if q["part"] == "led"]
        res = [q["idx"] for q in B.parts(pg) if q["part"] == "resistor"]
    else:
        uno, leds, res, _ = build_arrays(pg, pins=(5, 4, 3, 2), piezo=False)
        for k, c in enumerate(("Red", "Green", "Blue", "Yellow")):
            B.set_led_color(pg, leds[k], c)
        pg.mouse.click(*empty_spot(pg)); pg.keyboard.press("Escape")
    pg.get_by_placeholder("Search").locator("visible=true").first.fill(""); pg.wait_for_timeout(800)
    x0 = P(leds[0], "Anode")[0]
    btns = [add(pg, "Pushbutton", x0 - 400 + k * 90, 330) for k in range(4)]
    pg.get_by_placeholder("Search").locator("visible=true").first.fill("")
    pz = add(pg, "Piezo", x0 - 520, 330, search="Piezo")
    pg.get_by_placeholder("Search").locator("visible=true").first.fill(""); pg.wait_for_timeout(800)
    pg.mouse.click(*empty_spot(pg)); pg.keyboard.press("Escape")
    for k in range(3):                                           # button GND rail: 2b -> next 2a
        click_wire(pg, P(btns[k], "Terminal 2b"), P(btns[k + 1], "Terminal 2a"))
    click_wire(pg, P(btns[3], "Terminal 2b"), _busy(P(res[0], "Terminal 1")))
    click_wire(pg, P(pz, "Negative"), P(btns[0], "Terminal 2a"))
    for k, n in enumerate((11, 10, 9, 8)):
        click_wire(pg, P(uno, f"D{n}"), P(btns[k], "Terminal 1b"))
    click_wire(pg, P(uno, "D12"), P(pz, "Positive"))
    for k, n in enumerate((11, 10, 9, 8)):
        color_at(pg, P(uno, f"D{n}"), P(btns[k], "Terminal 1b"), "Blue")
    color_at(pg, P(uno, "D12"), P(pz, "Positive"), "Red")
    color_at(pg, P(pz, "Negative"), P(btns[0], "Terminal 2a"), "Black", 0.5)
    for k in range(3):
        color_at(pg, P(btns[k], "Terminal 2b"), P(btns[k + 1], "Terminal 2a"), "Black", 0.5)
    color_at(pg, P(btns[3], "Terminal 2b"), P(res[0], "Terminal 1"), "Black", 0.5)
    return uno, leds, res, btns, pz


BUILDS = {"simon": build_simon, "scope": build_scope, "random": build_random, "arrays": build_arrays, "string": build_string}


def main():
    cmd = sys.argv[1]
    from playwright.sync_api import sync_playwright
    if cmd == "new":
        new(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
        return
    with sync_playwright() as p:
        br, pg = TR.page(p)
        B.viewport(pg); pg.wait_for_timeout(1000)
        if cmd == "parts":
            for q in B.parts(pg):
                print(q["idx"], q["part"], [round(v) for v in q["box"]], [t["name"] for t in q["terms"]])
        elif cmd == "build":
            close_toasts(pg)
            print(BUILDS[sys.argv[2]](pg))
            pg.keyboard.press("Escape")
        elif cmd == "shot":
            pg.screenshot(path=sys.argv[2])


if __name__ == "__main__":
    main()


def design_page(p, lesson):
    """The tab of `lesson`'s own design (by its id in designs.json); opens it if no tab has it. Never another design."""
    url = _designs()[lesson]["url"]
    key = url.split("/things/")[1].split("/")[0]
    br = p.chromium.connect_over_cdp(TR.CDP)
    ctx = br.contexts[0]
    pages = [q for q in ctx.pages if key in q.url]
    if pages:
        pg = pages[-1]
    else:
        pg = ctx.pages[-1]
        pg.goto(url); pg.wait_for_timeout(9000)
    pg.bring_to_front()
    assert key in pg.url, (key, pg.url)
    return br, pg
