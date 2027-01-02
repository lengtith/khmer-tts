"""Real browser pictures for part 5 -> assets/site/ (not in git: run once on a new PC, and again when css/simple_project
changes).   cd ad_motion && ../.venv/bin/python css/project_Demo/part5/make_assets.py
The page is the Hero Section (responsive since part 3) and the About Section with the project's own CSS; the @media rules of
this video are added one declaration at a time, in the order of the voice.
  <view>_<state>.png   the whole page     boxes.json = where the parts are, y = 0 at the top of the About Section (CSS px)
  drag_<before|after>_<width>.png   the browser window while it is resized     skills.png = the next lesson
"""
import json, pathlib, re
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project"
VIEWS = {"desktop": (1440, 810, 1.0), "tablet": (820, 1100, 1.5), "mobile": (390, 844, 2.0)}
FILE = (SITE / "styles.css").read_text(encoding="utf-8")
BASE = FILE[:FILE.index("/* skills-section */")].rstrip()        # styles.css at the end of part 4, without @media
_M = FILE[FILE.index("/* tablet and mobile phone */"):]
OLD = _M[:_M.index("  /* about section */")].rstrip()            # @media of part 3, still open
NEW = _M[_M.index("  /* about section */"):_M.index("  /* skills section */")].rstrip()    # what this video writes
NOW = f"{BASE}\n\n{OLD}\n{NEW}\n}}\n"                             # styles.css at the end of this video
decls = lambda b: [tuple(x.strip() for x in q.split(":", 1)) for q in b.split(";") if q.strip()]
rules = lambda t: [(s.strip(), decls(b)) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", t))]
HERO_RULES, RULES = rules(OLD[OLD.index("{") + 1:]), rules(NEW)
# state -> how many declarations of each rule are written
STATES = {"before": (), "pad": (1,), "col": (1, 1), "text": (1, 2), "stack": (1, 3), "wrap": (1, 3, 1), "just": (1, 3, 2), "gap": (1, 3, 3), "after": (1, 3, 3, 1)}
DRAG = range(390, 1441, 15)
PARTS = {"sec": ".about-section", "con": ".about-container", "img": ".about-img img", "right": ".about-content", "h4": ".about-content > h4", "p": ".about-content > p",
         "info": ".card-info", **{f"card{i}": f".card:nth-child({i})" for i in (1, 2, 3)}}
PAGE = (SITE / "index.html").read_text(encoding="utf-8")
part = lambda c: re.search(rf'<section class="{c}">.*?</section>', PAGE, re.S).group()


def css(state):
    return f"{BASE}\n{OLD}\n" + "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in d[:n])}}}" for (s, d), n in zip(RULES, STATES[state])) + "}"


def open_page(b, name, size, q, style, body):
    pg = b.new_page(viewport=dict(zip(("width", "height"), size)), device_scale_factor=q)
    f = OUT / f"_{name}.html"
    f.write_text(f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">'
                 f'<base href="{SITE.as_uri()}/"><style>{style}</style></head><body>{body}</body></html>', encoding="utf-8")
    pg.goto(f.as_uri(), wait_until="load")
    f.unlink()
    assert pg.evaluate("[...document.images].every(i => i.naturalWidth > 0)")
    return pg


def job(kind):
    boxes, body = {}, part("hero-section") + part("about-section")
    with sync_playwright() as p:
        b = p.chromium.launch()
        if kind in VIEWS:
            w, h, q = VIEWS[kind]
            for s in STATES:
                pg = open_page(b, kind, (w, h), q, css(s), body)
                k = pg.evaluate("""q => { const t = document.querySelector('.about-section').getBoundingClientRect().top;
                    return [t, Object.fromEntries(Object.entries(q).map(([n, s]) => { const r = document.querySelector(s).getBoundingClientRect(); return [n, [r.left, r.top - t, r.right, r.bottom - t]] }))] }""", PARTS)
                pg.screenshot(path=str(OUT / f"{kind}_{s}.png"), full_page=True, clip={"x": 0, "y": 0, "width": w, "height": k[0] + k[1]["sec"][3]})
                boxes[f"{kind}_{s}"] = {**k[1], "top": k[0]}
                pg.close()
        elif kind == "skills":
            fix = part("skills-section")                         # the labels show the number of their bar (95, 90, 85)
            for n in ("95%", "90%", "85%"):
                fix = fix.replace('<span class="skill-percent">95%</span>', f'<span class="skill-percent" >{n}</span>', 1)
            pg = open_page(b, kind, (1440, 700), 1.0, FILE, fix)
            pg.screenshot(path=str(OUT / "skills.png"))
        else:                                                    # the window while it gets smaller, scrolled to the About Section
            pg = open_page(b, "drag" + kind, (1440, 840), 1.0, css(kind), body)
            for w in DRAG:
                pg.set_viewport_size({"width": w, "height": 840})
                pg.evaluate("document.querySelector('.about-section').scrollIntoView()")
                pg.screenshot(path=str(OUT / f"drag_{kind}_{w}.png"))
        b.close()
    return boxes


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        boxes = {k: v for r in ex.map(job, [*VIEWS, "before", "after", "skills"]) for k, v in r.items()}
    (OUT / "boxes.json").write_text(json.dumps(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
