"""Real browser pictures for part 2 -> assets/site/ (not in git: run once on a new PC, and again when css/simple_project
changes).   cd ad_motion && ../.venv/bin/python css/project_Demo/part2/make_assets.py
One picture of the page after every step of the voice, made from the project's own CSS values:
  desktop_<state>.png (1440 x 810)   panel_<state>.png (1160 x 1000, for the small browser)   boxes.json (CSS px)
"""
import json, pathlib, re

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project"
VIEWS = {"desktop": (1440, 810, 2.0), "panel": (1160, 1000, 1.25)}
CSS = (SITE / "styles.css").read_text(encoding="utf-8")
CSS = CSS[:CSS.index("/* about section */")]
RULES = {s.strip(): [tuple(x.strip() for x in q.split(":", 1)) for q in b.split(";") if q.strip()] for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS)}
HERO, TEXT, H4, NAME, PARA, BTN, PHOTO, IMG = SEL = (".hero-section", ".hero-content", ".hero-content h4", ".hero-content h4 span", ".hero-content p", ".btn", ".img-profile", ".img-profile img")
BOX = [("width", "450px"), ("height", "450px")]
GREEN = [("background-color", "green"), ("width", "100%"), ("height", "100vh")]
RED, BLUE = [("background-color", "red")] + BOX, [("background-color", "blue")] + BOX
FLEX = [q for q in RULES[HERO] if q[0] in ("display", "justify-content", "align-items")]
URL = 'url("images/img-background.jpg")'
SHADE = re.search(r"rgba\([^)]*\)", dict(RULES[HERO])["background"]).group()
# two colour stops: linear-gradient() with one colour does not work in older browsers; the picture is the same
OVERLAY = f"linear-gradient({SHADE}, {SHADE}), {URL}"
MORE = [q for q in RULES[HERO] if q[0] in ("background-repeat", "background-size")]


def hero(bg, more=2):
    return ([("background", bg)] if bg else []) + MORE[:more] + GREEN[1:] + FLEX


def states():
    """(name, html level, {selector: declarations}) in the order of the voice."""
    out = [("start", "start", {}), ("blank", "divs", {}), ("green", "divs", {HERO: GREEN}), ("red", "divs", {HERO: GREEN, TEXT: RED})]
    c = {HERO: GREEN, TEXT: RED, PHOTO: BLUE}
    add = lambda n, h, **k: out.append((n, h, dict(c)))
    add("blue", "divs")
    for i in (1, 2, 3):
        c[HERO] = GREEN + FLEX[:i]; add(f"flex{i}", "divs")
    for n, bg, m in (("nobg", "", 0), ("url", URL, 0), ("norepeat", URL, 1), ("cover", URL, 2), ("overlay", OVERLAY, 2)):
        c[HERO] = hero(bg, m); add(n, "divs")
    for h in ("welcome", "name", "para", "btn"):
        add("raw_" + h, h)
    c[TEXT] = []; add("nobox", "btn")
    c[TEXT] = RULES[TEXT]; add("max", "btn")
    for s, n in ((H4, "h4"), (NAME, "span"), (PARA, "p"), (BTN, "btn")):
        for i in range(1, len(RULES[s]) + 1):
            c[s] = RULES[s][:i]; add(f"{n}{i}", "btn")
    add("img", "img")
    for i in range(2, len(RULES[PHOTO]) + 1):
        c[PHOTO] = RULES[PHOTO][:i]; add(f"photo{i}", "img")
    for i in range(1, len(RULES[IMG]) + 1):
        c[IMG] = RULES[IMG][:i]; add(f"fit{i}", "img")
    return out


def html(level):
    if level == "start":
        return "<p>Welcome to My Portfolio</p>"
    page = (SITE / "index.html").read_text(encoding="utf-8")
    g = lambda q: re.search(q, page, re.S).group()
    n = ("divs", "welcome", "name", "para", "btn", "img").index(level)
    h4 = ("", "<h4>Welcome to</h4>", g(r"<h4>Welcome.*?</h4>"))[min(n, 2)]
    text = h4 + (g(r"<p>.*?</p>") if n > 2 else "") + (g(r'<button class="btn">.*?</button>') if n > 3 else "")
    img = '<img src="images/img-profile.jpg" alt="Profile picture">' if n > 4 else ""
    return f'<section class="hero-section"><div class="hero-content">{text}</div><div class="img-profile">{img}</div></section>'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp, boxes = OUT / "page.html", {}
    base = "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in RULES[s])}}}" for s in ("*", "body"))
    parts = dict(text=TEXT, h4=H4, name=NAME, p=PARA, btn=BTN, photo=PHOTO, img=IMG)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for v, (w, h, q) in VIEWS.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=q)
            for n, level, css in states():
                style = base + "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in d)}}}" for s, d in css.items())
                tmp.write_text(f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><base href="{SITE.as_uri()}/"><style>{style}</style></head><body>{html(level)}</body></html>', encoding="utf-8")
                pg.goto(tmp.as_uri(), wait_until="load")
                pg.screenshot(path=str(OUT / f"{v}_{n}.png"))
                boxes[f"{v}_{n}"] = pg.evaluate("""q => Object.fromEntries(Object.entries(q).map(([n, s]) => { const e = document.querySelector(s);
                    if (!e) return [n, null]; const r = e.getBoundingClientRect(); return [n, [r.left, r.top, r.right, r.bottom]] }))""", parts)
        b.close()
    tmp.unlink()
    (OUT / "boxes.json").write_text(json.dumps(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
