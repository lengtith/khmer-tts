"""MakeCode micro:bit driver for style 5 `screencast` (makecode.microbit.org, English editor).

Block geometry comes from the Blockly SVG (mk_dom.js); the page exposes no Blockly API. Every action moves the
injected cursor along an eased path and returns {"rect": {...}, "point": (x, y)} for the event log.
"""
import pathlib, re

from screencast.driver import (Driver, CURSOR_JS, norm, pick_block, statement_drop, value_drop)

DOM_JS = (pathlib.Path(__file__).parent / "mk_dom.js").read_text()
HOME = "https://makecode.microbit.org/"
GRAB = (14, 14)                  # where we grab a block, from its top-left


def _rect(b):
    return {k: float(b[k]) for k in ("x", "y", "w", "h")}


def _union(*rs):
    x0 = min(r["x"] for r in rs); y0 = min(r["y"] for r in rs)
    x1 = max(r["x"] + r["w"] for r in rs); y1 = max(r["y"] + r["h"] for r in rs)
    return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}


class MakeCode(Driver):
    def __init__(self, page, project="Seksaa Tech"):
        self.page = page
        self.project = project
        self.pos = (1200, 600)

    # ------------------------------------------------------------------ setup
    def setup(self, keep_on_start=False, viewport=(1920, 1080)):
        """Fresh project at a fixed CSS layout (CDP override: the persistent window ignores set_viewport_size)."""
        pg = self.page
        self.cdp = pg.context.new_cdp_session(pg)
        self.cdp.send("Emulation.setDeviceMetricsOverride", {"width": viewport[0], "height": viewport[1],
                                                             "deviceScaleFactor": 2, "mobile": False})
        pg.goto(HOME, wait_until="domcontentloaded")
        pg.locator(".newprojectcard").first.click(timeout=60000)
        pg.wait_for_timeout(1500)
        box = pg.locator("input[type=text]:visible").first
        box.fill(self.project)
        pg.get_by_role("button", name=re.compile("^Create")).first.click()
        pg.wait_for_selector(".blocklyBlockCanvas g[data-id]", timeout=60000)
        pg.wait_for_timeout(3000)
        for label in ("Close", "Got it", "OK"):          # tours / notices if any
            b = pg.get_by_role("button", name=label, exact=True)
            if b.count() and b.first.is_visible():
                b.first.click(); pg.wait_for_timeout(500)
        cover = pg.evaluate("""() => [...document.querySelectorAll('.ui.modal.visible, .ui.dimmer.active, [role=dialog]')]
            .filter(e => { const r = e.getBoundingClientRect(); return r.width > 40 && r.height > 40
                           && getComputedStyle(e).visibility !== 'hidden'; })
            .map(e => (e.className || e.getAttribute('role')) + ': ' + (e.innerText || '').slice(0, 60))""")
        if cover:                                          # never record a dialog or start with one covering the editor
            raise RuntimeError(f"MakeCode shows a dialog after setup: {cover}")
        pg.evaluate(CURSOR_JS)
        if not keep_on_start:
            self._delete("on start")
        pg.mouse.move(*self.pos)

    def _delete(self, label):
        """Drag a top-level workspace block onto the toolbox (deletes it), without logging."""
        b = pick_block([x for x in self.blocks("ws") if x["top"]], label)
        tb = self.page.locator(".blocklyTreeRow[data-ns=basic]").bounding_box()
        self.page.mouse.move(b["x"] + GRAB[0], b["y"] + GRAB[1]); self.page.mouse.down()
        self.page.mouse.move(tb["x"] + 60, tb["y"] + 200, steps=12); self.page.mouse.up()
        self.page.wait_for_timeout(800)

    # ------------------------------------------------------------------ reading the page
    def blocks(self, scope):
        """scope 'ws' (workspace) or 'flyout' -> list of block dicts (label, x, y, w, h, top, parent, texts, id)."""
        return self.page.evaluate(DOM_JS, scope)

    def flyout_block(self, block):
        """Find a block in the open flyout, scrolling the flyout (mouse wheel, visible) until it is fully on screen."""
        last = None
        for _ in range(12):
            src = pick_block([b for b in self.blocks("flyout") if b["top"]], block)
            fx, fy, fw, fh = self.page.evaluate(
                "() => { const r = [...document.querySelectorAll('.blocklyFlyout')]"
                ".find(f => f.getBoundingClientRect().width > 0).getBoundingClientRect();"
                " return [r.x, r.y, r.width, Math.min(r.height, innerHeight - r.y)]; }")
            if src["y"] >= fy + 8 and src["y"] + src["h"] <= fy + fh - 8:
                return src
            if last is not None and abs(src["y"] - last) < 1:
                break                                    # flyout cannot scroll further
            last = src["y"]
            self.goto((fx + fw / 2, fy + fh / 2), n=10)
            dy = (src["y"] + src["h"] / 2) - (fy + fh / 2)
            self.page.mouse.wheel(0, max(-400, min(400, dy)))
            self.page.wait_for_timeout(450)
        raise LookupError(f"could not scroll '{block}' into view")

    def target(self, spec):
        """'forever.body' / 'if.condition' / 'if.then' / 'if.else' -> (block dict, input, drop point)."""
        name, _, inp = spec.rpartition(".")
        want = norm(name)
        ws = [b for b in self.blocks("ws") if not b["shadow"]]
        cand = [b for b in ws if norm(b["label"]) == want or norm(b["label"]).startswith(want + " ")]
        if not cand:
            raise LookupError(f"target block '{name}' not in workspace: {[b['label'] for b in ws]}")
        blk = cand[0]
        if inp == "condition":
            slots = [b for b in self.blocks("ws") if b["shadow"] and b["parent"] == blk["id"]]
            if not slots:
                raise LookupError(f"'{name}' has no empty value slot")
            return blk, inp, value_drop(slots[0])
        row = {"body": blk["texts"][0]["t"], "then": "then", "else": "else"}[inp]
        lab = next((t for t in blk["texts"] if norm(t["t"]) == norm(row)), None)
        if lab is None:
            raise LookupError(f"'{name}' has no '{row}' row")
        return blk, inp, statement_drop(blk, lab)

    # ------------------------------------------------------------------ actions
    def category(self, name):
        row = self.page.locator(f'.blocklyTreeRow[data-ns="{name.lower()}"]').first
        r = row.bounding_box()
        xy = (r["x"] + 70, r["y"] + r["height"] / 2)
        self.click(xy)
        self.page.wait_for_timeout(700)
        return {"rect": {"x": r["x"], "y": r["y"], "w": r["width"], "h": r["height"]}, "point": xy}

    def drag(self, block, to):
        src = self.flyout_block(block)
        tgt, inp, (dx, dy) = self.target(to)
        before = {b["id"] for b in self.blocks("ws")}
        grab = (src["x"] + GRAB[0], src["y"] + GRAB[1])
        self.goto(grab)
        self.page.mouse.down(); self.page.wait_for_timeout(120)
        self.goto((dx + GRAB[0], dy + GRAB[1]), n=36)
        self.page.wait_for_timeout(150)
        self.page.mouse.up()
        self.page.wait_for_timeout(700)
        new = [b for b in self.blocks("ws") if b["id"] not in before and not b["shadow"]]
        placed = next((b for b in new if norm(b["label"]) == norm(block)), None)
        if placed is None or placed["parent"] != tgt["id"]:
            raise RuntimeError(f"drag '{block}' -> '{to}' did not snap: target {tgt['id']} {tgt['label']!r}, drop "
                               f"{(round(dx), round(dy))}, new {[(b['label'], b['parent'], round(b['x']), round(b['y'])) for b in new]}")
        return {"rect": _union(_rect(tgt), _rect(placed)), "src": _rect(src), "point": self.pos}

    def point(self, block):
        """Move the cursor onto a workspace block (to explain it); camera frames the block."""
        b = pick_block([x for x in self.blocks("ws") if not x["shadow"]], block)
        self.goto((b["x"] + 24, b["y"] + 18))
        self.page.wait_for_timeout(300)
        return {"rect": _rect(b), "point": self.pos}

    def field_rect(self, block, index=-1):
        """Rect of a clickable field (dropdown/icon) inside a workspace block."""
        b = pick_block([x for x in self.blocks("ws") if not x["shadow"]], block)
        r = self.page.evaluate("""id => { const g = [...document.querySelectorAll('.blocklyBlockCanvas g[data-id]')]
              .filter(e => e.getAttribute('data-id') === id)
              .find(e => e.getBoundingClientRect().width > 0);         // skip hidden copies (drag surface)
            const f = [...g.querySelectorAll('.blocklyEditableField, .blocklyEditableText')]
              .filter(e => e.closest('g[data-id]') === g || e.closest('g[data-id]').classList.contains('blocklyShadow'))
              .map(e => e.getBoundingClientRect()).filter(q => q.width > 4);
            return f.map(q => ({x: q.x, y: q.y, w: q.width, h: q.height})); }""", b["id"])
        if not r:
            raise LookupError(f"'{block}' has no editable field")
        return r[index]

    def set_field(self, block, field, value):
        """Open the block's field picker and choose `value` (option title like 'small heart' or value like
        'IconNames.SmallHeart'). `block` may be 'show icon@2'."""
        f = self.field_rect(block)
        self.click((f["x"] + f["w"] / 2, f["y"] + f["h"] / 2))
        self.page.wait_for_timeout(700)
        opt = self.page.locator(f'.blocklyDropDownDiv div[data-value="{value}"], .blocklyDropDownDiv div[title="{value}"]').first
        o = opt.bounding_box()
        self.click((o["x"] + o["width"] / 2, o["y"] + o["height"] / 2))
        self.page.wait_for_timeout(700)
        return {"rect": _union(f, {"x": o["x"], "y": o["y"], "w": o["width"], "h": o["height"]}), "point": self.pos}

    def add_else(self, block):
        raise NotImplementedError("use the 'if true then else' block from Logic")

    def run(self):
        """The simulator restarts by itself after every edit; this just frames it."""
        r = self.sim_rect()
        self.goto((r["x"] + r["w"] / 2, r["y"] + r["h"] + 40))
        return {"rect": r, "point": self.pos}

    def sim_rect(self):
        r = self.page.locator('iframe[id^="sim-frame"]').first.bounding_box()
        return {"x": r["x"], "y": r["y"], "w": r["width"], "h": r["height"]}

    def press(self, input):
        """Hold the input on the simulator for 1.2 s (A, B, logo); shake = click the SHAKE button."""
        fr = self.page.frame_locator('iframe[id^="sim-frame"]').first
        sel = {"A": 'g.sim-button-group[aria-label="A"]', "B": 'g.sim-button-group[aria-label="B"]',
               "logo": "g.sim-head", "shake": ".sim-shake, [aria-label*='shake' i]"}[input]
        el = fr.locator(sel).first
        b = el.bounding_box()
        xy = (b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        self.goto(xy)
        self.page.mouse.down(); self.page.wait_for_timeout(1200); self.page.mouse.up()
        return {"rect": self.sim_rect(), "point": xy}

    def get_code(self):
        pg = self.page
        pg.get_by_text("JavaScript", exact=True).first.click(); pg.wait_for_timeout(2500)
        js = pg.evaluate("() => (window.monaco && monaco.editor.getModels().length) ? monaco.editor.getModels()[0].getValue()"
                         " : [...document.querySelectorAll('.monaco-editor .view-line')].map(l => l.innerText).join('\\n')")
        pg.get_by_text("Blocks", exact=True).first.click(); pg.wait_for_timeout(2500)
        return js.replace(" ", " ")
