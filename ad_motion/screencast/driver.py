"""Shared driver pieces for style 5 `screencast` (MakeCode now; Tinkercad and Scratch drivers use the same interface).

A driver performs steps.json actions in a real web editor with a visible injected cursor and returns, for every
action, the screen rect the camera should frame and the point the cursor ended on.
"""
import math, re

NOTCH_X = 16            # statement blocks attach this far in from the left edge of the C-shape (CSS px)
CURSOR_JS = """() => {
  if (document.getElementById('sc-cursor')) return;
  const c = document.createElement('div'); c.id = 'sc-cursor';
  c.innerHTML = '<svg width="30" height="38" viewBox="0 0 30 38"><path d="M2 2 L2 30 L9 23 L14 35 L19 33 L14 21 L24 21 Z"'
    + ' fill="white" stroke="black" stroke-width="2" stroke-linejoin="round"/></svg>';
  Object.assign(c.style, {position: 'fixed', left: '0px', top: '0px', zIndex: 2147483647, pointerEvents: 'none',
    transform: 'translate(-2px,-2px)', filter: 'drop-shadow(1px 2px 2px rgba(0,0,0,.45))'});
  document.body.appendChild(c);
  const r = document.createElement('div'); r.id = 'sc-ripple';
  Object.assign(r.style, {position: 'fixed', width: '36px', height: '36px', marginLeft: '-18px', marginTop: '-18px',
    borderRadius: '50%', border: '3px solid rgba(255,80,60,.9)', opacity: 0, pointerEvents: 'none',
    zIndex: 2147483646, transition: 'opacity .35s, transform .35s'});
  document.body.appendChild(r);
  addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
  addEventListener('mousedown', e => { r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    r.style.transition = 'none'; r.style.opacity = 1; r.style.transform = 'scale(.4)';
    requestAnimationFrame(() => { r.style.transition = 'opacity .45s, transform .45s'; r.style.opacity = 0;
      r.style.transform = 'scale(1.4)'; }); }, true);
}"""


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def ease_path(p0, p1, n=24):
    """n+1 points from p0 to p1: smoothstep speed (slow-fast-slow) and a slight arc, like a hand on a mouse."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / dist, dx / dist                  # unit normal
    bend = min(60.0, dist * 0.06)
    pts = []
    for i in range(n + 1):
        u = i / n
        s = u * u * (3 - 2 * u)
        off = math.sin(math.pi * s) * bend
        pts.append((x0 + dx * s + nx * off, y0 + dy * s + ny * off))
    pts[0], pts[-1] = (x0, y0), (x1, y1)
    return pts


def pick_block(blocks, text):
    """First block (list order = top to bottom) whose normalised label equals text; 'label@n' = the n-th (1-based)."""
    name, _, nth = text.rpartition("@")
    if not (name and nth.isdigit()):
        name, nth = text, "1"
    want = norm(name)
    if "*" in want:                                  # '*' = any one value (Scratch fills x/y with the sprite's position)
        rx = re.compile("^" + r"\S+".join(re.escape(p) for p in want.split("*")) + "$")
        hits = [b for b in blocks if rx.match(norm(b["label"]))]
    else:
        hits = [b for b in blocks if norm(b["label"]) == want]
    if len(hits) >= int(nth):
        return hits[int(nth) - 1]
    raise LookupError(f"block '{text}' not found; have: {[norm(b['label']) for b in blocks]}")


def statement_drop(block, label):
    """Top-left point where a statement block must land to go into the C-slot under `label`'s row."""
    row_half = (label["y"] + label["h"] / 2) - block["y"] if label["y"] - block["y"] < 40 else 22
    return block["x"] + NOTCH_X, label["y"] + label["h"] / 2 + row_half


def value_drop(slot):
    """Left edge of a value slot (e.g. the `true` placeholder in `if`)."""
    return slot["x"], slot["y"]


def move(page, p0, p1, n=24, step_ms=16):
    for x, y in ease_path(p0, p1, n)[1:]:
        page.mouse.move(x, y)
        page.wait_for_timeout(step_ms)


class Driver:
    """Interface every tool driver implements (MakeCode, Tinkercad, Scratch)."""
    page = None
    pos = (960, 540)

    def setup(self):
        raise NotImplementedError

    def goto(self, xy, n=24):
        move(self.page, self.pos, xy, n)
        self.pos = xy

    def click(self, xy, n=24):
        self.goto(xy, n)
        self.page.mouse.down(); self.page.wait_for_timeout(90); self.page.mouse.up()

    def category(self, name):
        raise NotImplementedError

    def drag(self, block, to):
        raise NotImplementedError

    def set_field(self, block, field, value):
        raise NotImplementedError

    def run(self):
        raise NotImplementedError

    def press(self, input):
        raise NotImplementedError

    def get_code(self):
        raise NotImplementedError
