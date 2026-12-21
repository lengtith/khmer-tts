"""Build a Tinkercad circuit by mouse in the open editor tab (parts from the Components panel, wires pin to pin).

cd ad_motion && ../.venv/bin/python lab/tc_build.py <cmd> ...   (see main)
Terminals are read from the editor's SVG (g.cgfx__terminal, name = next sibling text) in screen CSS px.
"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import tinkercad_rec as TR

VIEWPORT = (1920, 1080)

TERMS_JS = """() => [...document.querySelectorAll('svg[class^="cgfx__"]')].filter(s => !s.parentElement.closest('svg[class^="cgfx__"]'))
  .map((s, i) => ({part: s.getAttribute('class').split(' ')[0].replace('cgfx__', ''), idx: i,
     box: (b => [b.x, b.y, b.width, b.height])(s.getBoundingClientRect()),
     terms: [...s.querySelectorAll('g.cgfx__terminal')].map(t => { const l = t.querySelector('line');
        const pt = new DOMPoint(+l.getAttribute('x1'), +l.getAttribute('y1')).matrixTransform(t.getScreenCTM());
        return {name: t.querySelector('.cgfx__terminalname').textContent, x: pt.x, y: pt.y}; })}))"""


def viewport(pg):
    cdp = pg.context.new_cdp_session(pg)
    cdp.send("Emulation.setDeviceMetricsOverride", {"width": VIEWPORT[0], "height": VIEWPORT[1],
                                                    "deviceScaleFactor": 2, "mobile": False})
    return cdp


def parts(pg):
    return pg.evaluate(TERMS_JS)


def tile(pg, label):
    t = pg.locator(".js-tpl-target, [class*=component]").get_by_text(label, exact=True).locator("visible=true")
    if not t.count():
        t = pg.get_by_text(label, exact=True).locator("visible=true")
    b = t.first.bounding_box()
    return b["x"] + b["width"] / 2, b["y"] - 40


def add_part(pg, label, x, y):
    sx, sy = tile(pg, label)
    pg.mouse.move(sx, sy); pg.mouse.down()
    for k in range(1, 21):
        pg.mouse.move(sx + (x - sx) * k / 20, sy + (y - sy) * k / 20); pg.wait_for_timeout(15)
    pg.mouse.up(); pg.wait_for_timeout(800)


def term(pg, idx, name):
    for p in parts(pg):
        if p["idx"] == idx:
            for t in p["terms"]:
                if t["name"] == name:
                    return t["x"], t["y"]
    raise KeyError((idx, name))


def wire(pg, a, b):
    """a, b = (part idx, terminal name): click one terminal, then the other."""
    (x0, y0), (x1, y1) = term(pg, *a), term(pg, *b)
    pg.mouse.click(x0, y0); pg.wait_for_timeout(300)
    pg.mouse.move((x0 + x1) / 2, (y0 + y1) / 2); pg.wait_for_timeout(100)
    pg.mouse.click(x1, y1); pg.wait_for_timeout(500)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)


def set_resistance(pg, idx, ohms=220):
    """Select resistor part idx, type the value, unit Ω (the inspector's 'Resistance' row)."""
    p = next(q for q in parts(pg) if q["idx"] == idx)
    x, y, w, h = p["box"]
    pg.mouse.click(x + w / 2, y + h / 2); pg.wait_for_timeout(700)
    sel = pg.locator("select.js-unit_select").locator("visible=true").first
    opts = sel.evaluate("s => [...s.options].map(o => [o.value, o.text])")
    ohm = "none"                    # the plain-ohm option (its text uses U+2126)
    sel.select_option(ohm); pg.wait_for_timeout(300)
    inp = sel.locator("xpath=ancestor::*[.//input[contains(@class,'js-valueInput')]][1]").locator("input.js-valueInput").first
    inp.click(click_count=3); pg.keyboard.type(str(ohms)); pg.keyboard.press("Enter"); pg.wait_for_timeout(400)
    return opts, inp.input_value(), sel.input_value()


def select_part(pg, idx, fy=0.5):
    p = next(q for q in parts(pg) if q["idx"] == idx)
    x, y, w, h = p["box"]
    pg.mouse.click(x + w / 2, y + h * fy); pg.wait_for_timeout(700)


def set_led_color(pg, idx, color):
    select_part(pg, idx, fy=1 / 3)
    pg.locator("select.js-unit_select").locator("visible=true").first.select_option(color); pg.wait_for_timeout(400)


def wire_color(pg, a, b, color, frac=0.12):
    """Select the wire a->b by clicking on it (frac of the way from a), pick its colour in the toolbar menu."""
    (x0, y0), (x1, y1) = term(pg, *a), term(pg, *b)
    pg.mouse.click(x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac); pg.wait_for_timeout(600)
    def box():
        return pg.evaluate("""c => { const o = [...document.querySelectorAll('li.editor__dropdown__list__option')]
            .find(e => e.offsetParent && e.innerText.trim() === c); if (!o) return null;
            const b = o.getBoundingClientRect(); return b.width ? [b.x + b.width / 2, b.y + b.height / 2] : null; }""", color)
    if not box():
        pg.mouse.click(396, 73); pg.wait_for_timeout(500)        # wire-colour dropdown (1920x1080 layout)
    pg.mouse.click(*box())
    pg.wait_for_timeout(400)
    pg.keyboard.press("Escape")
