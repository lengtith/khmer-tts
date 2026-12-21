"""Scratch 3 driver for style 5 `screencast` (scratch.mit.edu/projects/editor, English, no sign-in).

Same interface as mk_driver.MakeCode. Blocks are read from the Blockly SVG (mk_dom.js works for scratch-blocks too);
the Scratch VM is reached read-only through React (scratch_vm.js) to verify the finished program (get_code).
Targets for drag `to`: "<block>.next" (end of that block's stack), "<block>.body" (inside a C-block),
"<block>.condition" (empty hexagon slot), "workspace@x,y" (CSS px on the page, for hat blocks).
"""
import pathlib, re

from screencast.driver import Driver, CURSOR_JS, norm, pick_block, statement_drop

HERE = pathlib.Path(__file__).parent
DOM_JS = (HERE / "mk_dom.js").read_text()
VM_JS = (HERE / "scratch_vm.js").read_text()
EDITOR = "https://scratch.mit.edu/projects/editor/"
GRAB = (14, 14)

CODE_JS = """() => {
  const vm = window.__scVM, rt = vm.runtime;
  const val = (blocks, id) => {                       // value of an input (shadow field or reporter block)
    const b = blocks.getBlock(id); if (!b) return '';
    if (b.shadow || Object.keys(b.inputs).length === 0) {
      const f = Object.values(b.fields)[0]; if (f) return String(f.value);
    }
    return blk(blocks, id);
  };
  const blk = (blocks, id) => {
    const b = blocks.getBlock(id);
    const args = [];
    for (const [k, f] of Object.entries(b.fields)) args.push(String(f.value));
    for (const [k, inp] of Object.entries(b.inputs)) {
      if (k.startsWith('SUBSTACK')) continue;
      args.push(inp.block ? val(blocks, inp.block) : '');
    }
    let s = b.opcode + '(' + args.join(',') + ')';
    for (const k of ['SUBSTACK', 'SUBSTACK2']) if (b.inputs[k]) s += '{' + chain(blocks, b.inputs[k].block) + '}';
    return s;
  };
  const chain = (blocks, id) => { const out = []; while (id) { out.push(blk(blocks, id)); id = blocks.getBlock(id).next; }
    return out.join(';'); };
  const res = {};
  for (const t of rt.targets) {
    if (!t.isOriginal) continue;
    const bl = t.blocks, tops = bl.getScripts().filter(id => !bl.getBlock(id).shadow);
    const name = t.isStage ? 'Stage' : t.getName();
    res[name] = tops.map(id => chain(bl, id)).sort();
    if (t.isStage) res.backdrop = t.getCostumes()[t.currentCostume].name;
  }
  return JSON.stringify(res);
}"""


def _rect(b):
    return {k: float(b[k]) for k in ("x", "y", "w", "h")}


def _union(*rs):
    x0 = min(r["x"] for r in rs); y0 = min(r["y"] for r in rs)
    x1 = max(r["x"] + r["w"] for r in rs); y1 = max(r["y"] + r["h"] for r in rs)
    return {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}


def _box(bb):
    return {"x": bb["x"], "y": bb["y"], "w": bb["width"], "h": bb["height"]}


class Scratch(Driver):
    def __init__(self, page, project="Seksaa Tech"):
        self.page = page
        self.project = project
        self.pos = (900, 600)

    # ------------------------------------------------------------------ setup
    def setup(self, viewport=(1920, 1080), keep_cat=True):
        pg = self.page
        self.cdp = pg.context.new_cdp_session(pg)
        self.cdp.send("Emulation.setDeviceMetricsOverride", {"width": viewport[0], "height": viewport[1],
                                                             "deviceScaleFactor": 2, "mobile": False})
        pg.goto(EDITOR, wait_until="domcontentloaded")
        pg.wait_for_selector(".blocklyFlyout", timeout=90000)
        pg.wait_for_timeout(4000)
        for label in ("Close", "Got it", "OK"):
            b = pg.get_by_role("button", name=label, exact=True)
            if b.count() and b.first.is_visible():
                b.first.click(); pg.wait_for_timeout(500)
        cover = pg.evaluate("""() => [...document.querySelectorAll('[role=dialog], .ReactModal__Overlay')]
            .filter(e => { const r = e.getBoundingClientRect(); return r.width > 40 && r.height > 40; })
            .map(e => String(e.className).slice(0, 60))""")
        if cover:
            raise RuntimeError(f"Scratch shows a dialog after setup: {cover}")
        assert pg.evaluate(VM_JS), "Scratch VM not found"
        pg.evaluate(CURSOR_JS)
        pg.mouse.move(*self.pos)

    # ------------------------------------------------------------------ reading
    def blocks(self, scope):
        return self.page.evaluate(DOM_JS, scope)

    def _ancestors(self, bid, blocks):
        par = {b["id"]: b["parent"] for b in blocks}
        out, cur = [], par.get(bid)
        while cur:
            out.append(cur)
            cur = par.get(cur)
        return out

    def flyout_block(self, block):
        last = None
        for _ in range(16):
            src = pick_block([b for b in self.blocks("flyout") if b["top"]], block)
            fx, fy, fw, fh = self.page.evaluate(
                "() => { const r = [...document.querySelectorAll('.blocklyFlyout')]"
                ".find(f => f.getBoundingClientRect().width > 0).getBoundingClientRect();"
                " return [r.x, r.y, r.width, Math.min(r.height, innerHeight - r.y)]; }")
            if src["y"] >= fy + 8 and src["y"] + src["h"] <= fy + fh - 8:
                return src
            if last is not None and abs(src["y"] - last) < 1:
                break
            last = src["y"]
            self.goto((fx + fw / 2, fy + fh / 2), n=10)
            dy = (src["y"] + src["h"] / 2) - (fy + fh / 2)
            self.page.mouse.wheel(0, max(-500, min(500, dy)))
            self.page.wait_for_timeout(450)
        raise LookupError(f"could not scroll '{block}' into view")

    def target(self, spec):
        """-> (target block or None, input, drop point for the dragged block's top-left)."""
        if spec.startswith("workspace@"):
            x, y = (float(v) for v in spec.split("@", 1)[1].split(","))
            return None, "workspace", (x, y)
        name, _, inp = spec.rpartition(".")
        ws = [b for b in self.blocks("ws") if not b["shadow"]]
        blk = pick_block(ws, name) if ("@" in name or "*" in name) else next(
            (b for b in ws if norm(b["label"]) == norm(name) or norm(b["label"]).startswith(norm(name) + " ")), None)
        if blk is None:
            raise LookupError(f"target '{name}' not in workspace: {[b['label'] for b in ws]}")
        if inp == "next":
            return blk, inp, (blk["x"], blk["y"] + blk["h"] - 8)
        if inp == "body":
            return blk, inp, statement_drop(blk, blk["texts"][0])
        if inp == "condition":                      # empty hexagon right after the block's first label
            lab = blk["texts"][0]
            return blk, inp, (lab["x"] + lab["w"] + 10, lab["y"] - 4)
        raise ValueError(f"unknown input {inp}")

    # ------------------------------------------------------------------ actions
    def category(self, name):
        cat = self.page.locator(".blocklyToolboxCategory", has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")).first
        r = cat.bounding_box()
        xy = (r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
        self.click(xy)
        self.page.wait_for_timeout(800)
        return {"rect": _box(r), "point": xy}

    def drag(self, block, to):
        src = self.flyout_block(block)
        tgt, inp, (dx, dy) = self.target(to)
        before = {b["id"] for b in self.blocks("ws")}
        self.goto((src["x"] + GRAB[0], src["y"] + GRAB[1]))
        self.page.mouse.down(); self.page.wait_for_timeout(120)
        self.goto((dx + GRAB[0], dy + GRAB[1]), n=36)
        self.page.wait_for_timeout(150)
        self.page.mouse.up()
        self.page.wait_for_timeout(700)
        ws = self.blocks("ws")
        new = [b for b in ws if b["id"] not in before and not b["shadow"]]
        try:
            placed = pick_block([b for b in new if b["top"] or True], block)
        except LookupError:
            placed = None
        ok = placed is not None and (tgt is None and placed["top"] or
                                     tgt is not None and tgt["id"] in self._ancestors(placed["id"], ws))
        if not ok:
            raise RuntimeError(f"drag '{block}' -> '{to}' did not snap: drop {(round(dx), round(dy))}, "
                               f"new {[(b['label'], b['parent']) for b in new]}")
        rect = _union(_rect(tgt), _rect(placed)) if tgt else _rect(placed)
        return {"rect": rect, "src": _rect(src), "point": self.pos}

    def _fields(self, block):
        """Editable fields (number/text inputs and dropdowns) of a workspace block, in reading order."""
        b = pick_block([x for x in self.blocks("ws") if not x["shadow"]], block)
        return b, self.page.evaluate("""id => {
            const g = [...document.querySelectorAll('.blocklyBlockCanvas g[data-id]')]
              .filter(e => e.getAttribute('data-id') === id).find(e => e.getBoundingClientRect().width > 0);
            const own = e => { const o = e.closest('g[data-id]'); return o === g ||
              (o.classList.contains('blocklyShadow') && o.parentElement.closest('g[data-id]') === g); };
            const f = [...g.querySelectorAll('g.blocklyEditableField')].filter(own)
              .map(e => (e.closest('g.blocklyShadow') && e.closest('g.blocklyShadow') !== g
                         ? e.closest('g.blocklyShadow') : e).getBoundingClientRect())
              .filter(q => q.width > 4)
              .map(q => ({x: q.x, y: q.y, w: q.width, h: q.height}));
            return f.sort((a, b) => (Math.round(a.y / 10) - Math.round(b.y / 10)) || (a.x - b.x)); }""", b["id"])

    def set_field(self, block, field, value):
        """field = 0-based index of the editable field in reading order (e.g. go to x: [0] y: [1])."""
        b, fs = self._fields(block)
        f = fs[int(field)]
        self.click((f["x"] + f["w"] / 2, f["y"] + f["h"] / 2))
        self.page.wait_for_timeout(500)
        inp = self.page.locator("input.blocklyHtmlInput")
        if inp.count() and inp.first.is_visible():
            self.page.keyboard.press("ControlOrMeta+a")
            self.page.keyboard.type(str(value), delay=90)
            self.page.wait_for_timeout(250)
            self.page.keyboard.press("Enter")
        else:
            item = self.page.locator(".blocklyDropDownDiv .blocklyMenuItem, .blocklyDropDownDiv [role=option]",
                                     has_text=re.compile(rf"^\s*{re.escape(str(value))}\s*$")).first
            r = item.bounding_box()
            self.click((r["x"] + r["width"] / 2, r["y"] + r["height"] / 2))
        self.page.wait_for_timeout(500)
        return {"rect": _rect(b), "point": self.pos}

    def point(self, block):
        b = pick_block([x for x in self.blocks("ws") if not x["shadow"]], block)
        self.goto((b["x"] + 24, b["y"] + 18))
        self.page.wait_for_timeout(300)
        return {"rect": _rect(b), "point": self.pos}

    def stage_rect(self):
        return _box(self.page.locator("[class*=stage_stage-wrapper]").first.bounding_box())

    sim_rect = stage_rect

    def run(self):
        r = self.page.locator("[class*=green-flag_green-flag]").first.bounding_box()
        self.click((r["x"] + r["width"] / 2, r["y"] + r["height"] / 2))
        self.page.wait_for_timeout(800)
        return {"rect": self.stage_rect(), "point": self.pos}

    def press(self, input):
        """Press a key for the stage (e.g. 'space'); the cursor rests on the stage."""
        st = self.stage_rect()
        self.goto((st["x"] + st["w"] * 0.8, st["y"] + st["h"] * 0.85))
        key = {"space": " ", "up": "ArrowUp", "down": "ArrowDown", "left": "ArrowLeft", "right": "ArrowRight"}.get(
            input, input)
        self.page.keyboard.down(key); self.page.wait_for_timeout(250); self.page.keyboard.up(key)
        self.page.wait_for_timeout(1800)
        return {"rect": st, "point": self.pos}

    def _library(self, button_label, name):
        btn = self.page.locator(f'[aria-label="{button_label}"]').first
        r = btn.bounding_box()
        self.click((r["x"] + r["width"] / 2, r["y"] + r["height"] / 2))
        self.page.wait_for_timeout(1500)
        search = self.page.locator("input[class*=filter_filter-input], input[placeholder='Search']").first
        s = search.bounding_box()
        self.click((s["x"] + 40, s["y"] + s["height"] / 2))
        self.page.keyboard.type(name, delay=110)
        self.page.wait_for_timeout(1200)
        item = self.page.locator("[class*=library-item_library-item]",
                                 has=self.page.locator("span", has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"))).first
        ir = item.bounding_box()
        rect = _box(ir)
        self.click((ir["x"] + ir["width"] / 2, ir["y"] + ir["height"] / 2))
        self.page.wait_for_timeout(2000)
        return rect

    def backdrop(self, name):
        rect = self._library("Choose a Backdrop", name)
        return {"rect": rect, "point": self.pos}          # the chosen library item (camera + circle land on it)

    def sprite_add(self, name):
        rect = self._library("Choose a Sprite", name)
        return {"rect": rect, "point": self.pos}

    def _tile(self, name):
        t = self.page.locator("[class*=sprite-selector-item_sprite-selector-item]",
                              has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")).first
        return _box(t.bounding_box())

    def sprite_select(self, name):
        r = self._tile(name)
        self.click((r["x"] + r["w"] / 2, r["y"] + r["h"] / 2))
        self.page.wait_for_timeout(900)
        return {"rect": r, "point": self.pos}

    def sprite_delete(self, name):
        self.sprite_select(name)
        r = self._tile(name)
        d = self.page.locator("[class*=delete-button_delete-button]").first.bounding_box()
        self.click((d["x"] + d["width"] / 2, d["y"] + d["height"] / 2))
        self.page.wait_for_timeout(900)
        yes = self.page.get_by_role("button", name=re.compile(r"^\s*yes\s*$", re.I))
        if yes.count() and yes.first.is_visible():          # "Are you sure you want to delete this sprite?"
            y = yes.first.bounding_box()
            self.click((y["x"] + y["width"] / 2, y["y"] + y["height"] / 2))
            self.page.wait_for_timeout(1200)
        names = self.page.evaluate("() => __scVM.runtime.targets.filter(t => t.isOriginal).map(t => t.getName())")
        if name in names:
            raise RuntimeError(f"sprite {name} was not deleted")
        return {"rect": r, "point": self.pos}

    def get_code(self):
        self.page.evaluate(VM_JS)
        return self.page.evaluate(CODE_JS)
