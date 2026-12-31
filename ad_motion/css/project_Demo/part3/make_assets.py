"""Real browser pictures for part 3 -> assets/site/ (not in git: run once on a new PC, and again when css/simple_project
changes).   cd ad_motion && ../.venv/bin/python css/project_Demo/part3/make_assets.py
The page is the Hero Section only (nothing else is built yet) with the project's own CSS; the rules of this video are added
one by one, in the order of the voice.
  <view>_<state>.png   view = VIEWS, state = STATES     boxes.json = where the photo, heading... are (CSS px)
  drag_<before|after>_<width>.png   the browser window while it is resized
  about.png            the About Section as it looks at the end of part 4 (next lesson)
"""
import json, pathlib, re

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project"
VIEWS = {"desktop": (1440, 810, 1.0), "tablet": (820, 1100, 1.0), "mobile": (390, 844, 2.0), "panel": (900, 775, 1.0)}
CSS = (SITE / "styles.css").read_text(encoding="utf-8")
BASE = CSS[:CSS.index("/* about section */")].rstrip()          # styles.css at the end of part 2
_M = CSS[CSS.index("/* tablet and mobile phone */"):]
MEDIA = _M[:_M.index("  /* about section */")].rstrip() + "\n}"  # what this video writes
# (selector, declarations) of every rule inside @media
RULES = [(s.strip(), [tuple(x.strip() for x in q.split(":", 1)) for q in b.split(";") if q.strip()])
         for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", MEDIA[MEDIA.index("{") + 1:])]
# state -> how many declarations of each rule are written
STATES = {"before": (), "column": (1,), "justify": (2,), "text": (3,), "padding": (4,), "hero": (6,), "margin": (6, 1),
          "heading": (6, 1, 1), "para": (6, 1, 1, 1), "after": (6, 1, 1, 1, 2)}
DRAG = range(390, 1441, 15)
PARTS = {"photo": ".img-profile", "content": ".hero-content", "h4": ".hero-content h4", "p": ".hero-content p", "btn": ".btn", "hero": ".hero-section"}


def css(state):
    body = "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in d[:n])}}}" for (s, d), n in zip(RULES, STATES[state]))
    return BASE + (f"@media (max-width: 1023px){{{body}}}" if body else "")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    html = (SITE / "index.html").read_text(encoding="utf-8")
    hero = re.search(r'<section class="hero-section">.*?</section>', html, re.S).group()
    about = re.search(r'<section class="about-section">.*?</section>', html, re.S).group()
    boxes = {}
    tmp = OUT / "page.html"

    def show(pg, body, style):
        tmp.write_text(f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">'
                       f'<base href="{SITE.as_uri()}/"><style>{style}</style></head><body>{body}</body></html>', encoding="utf-8")
        pg.goto(tmp.as_uri(), wait_until="load")
        assert pg.evaluate("[...document.images].every(i => i.naturalWidth > 0)")

    with sync_playwright() as p:
        b = p.chromium.launch()
        for v, (w, h, q) in VIEWS.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=q)
            for s in STATES:
                show(pg, hero, css(s))
                pg.screenshot(path=str(OUT / f"{v}_{s}.png"), full_page=True)
                boxes[f"{v}_{s}"] = pg.evaluate("""q => Object.fromEntries(Object.entries(q).map(([n, s]) => {
                    const r = document.querySelector(s).getBoundingClientRect(); return [n, [r.left, r.top, r.right, r.bottom]] }))""", PARTS)
        pg = b.new_page(viewport={"width": 1440, "height": 840})
        for s in ("before", "after"):
            show(pg, hero, css(s))
            for w in DRAG:
                pg.set_viewport_size({"width": w, "height": 840})
                pg.screenshot(path=str(OUT / f"drag_{s}_{w}.png"))
        pg = b.new_page(viewport={"width": 1440, "height": 640})
        show(pg, about, CSS + ".section-title{text-align:left;margin-bottom:10px}")
        pg.screenshot(path=str(OUT / "about.png"))
        b.close()
    tmp.unlink()
    (OUT / "boxes.json").write_text(json.dumps(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
