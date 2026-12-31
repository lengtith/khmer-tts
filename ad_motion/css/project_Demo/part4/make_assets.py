"""Real browser pictures for part 4 -> assets/site/ (not in git: run once on a new PC, and again when css/simple_project
changes).   cd ad_motion && ../.venv/bin/python css/project_Demo/part4/make_assets.py
The page is scrolled to the About Section. One picture after every step of the voice, made from the project's own CSS values:
  <view>_<state>.png   view = VIEWS     boxes.json = where the parts are (CSS px)     icon<n>.png = the icons of the cards
  hero.png (the end of part 3)     tablet.png, mobile.png (the next lesson)
"""
import json, pathlib, re
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project"
VIEWS = {"desktop": (1440, 900, 2.0), "panel": (1160, 1000, 1.5)}
FILE = (SITE / "styles.css").read_text(encoding="utf-8")
START = FILE.index("/* about section */")
LINE0 = FILE[:START].count("\n") + 1                             # line of the comment in styles.css
CSS = FILE[START:FILE.index("/* skills-section */")]
decls = lambda b: [tuple(re.sub(r"\s+", " ", x).strip() for x in q.split(":", 1)) for q in b.split(";") if q.strip()]
RULES = {s.strip(): decls(b) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", CSS))}
SEC, CON, IMG, CNT, TTL, SPAN, PARA, INFO, CARD, HOV, ICON, CH4, CP = SEL = tuple(RULES)
BOX = lambda c: [("background-color", c), ("width", "450px"), ("height", "450px")]
RED, GREEN = BOX("red"), BOX("green")
DIV = ".about-img"                                               # the selector until the picture gets its own rule
RED2 = [RED[0], *RULES[IMG][:2], RED[2]]                         # red, width: 100%, max-width: 500px, height: 450px
GREEN2 = GREEN + RULES[CNT]
WHITE = [("background-color", "white"), ("width", "150px"), ("height", "150px")]
HTML = ("boxes", "img", "h4", "para", "cls", "card1", "card2", "card3")


def states():
    """(name, html level, {selector: declarations}) in the order of the voice."""
    c, out, lv = {}, [("blank", "boxes", {})], ["boxes"]

    def add(n, **k):
        out.append((n, lv[0], dict(c)))
    c[SEC] = RULES[SEC][:1]; add("bg")
    c[DIV] = RED; add("red")
    c[CNT] = GREEN; add("green")
    for i in range(1, 5):
        c[CON] = RULES[CON][:i]; add(f"flex{i}")
    c[SEC] = RULES[SEC]; add("pad")
    c[CNT] = GREEN2; add("grow")
    for i, d in enumerate(([RED[0], RED2[1], RED[2]], RED2), 1):
        c[DIV] = d; add(f"wide{i}")
    lv[0] = "img"; add("img")
    del c[DIV]
    for n, d in (("sel", RED2), ("nored", RED2[1:]), ("nobox", RED2[1:3]), ("round", RULES[IMG])):
        c[IMG] = d; add(n)
    for h in ("h4", "para"):
        lv[0] = h; add(h)
    for i in (1, 3):
        c[CARD] = WHITE[:i]; add(f"white{i}")
    for i in (1, 2):
        c[INFO] = RULES[INFO][:i]; add(f"row{i}")
    c[CNT] = RULES[CNT]; add("nogreen")
    c[TTL], c[SPAN] = RULES[TTL], RULES[SPAN]
    lv[0] = "cls"; add("title")
    for i in range(1, 5):
        c[PARA] = RULES[PARA][:i]; add(f"para{i}")
    for i in (1, 2, 3):
        lv[0] = f"card{i}"; add(f"fill{i}")
    for i in range(len(RULES[CARD]) + 1):
        c[CARD] = RULES[CARD][:i]; add(f"glass{i}")
    out += [(f"hov{i}", lv[0], {**c, ".card:nth-child(1)": RULES[HOV][:i]}) for i in (1, 2, 3)]      # as with the mouse on card 1
    for s, n in ((ICON, "icon"), (CH4, "name"), (CP, "small")):
        for i in range(1, len(RULES[s]) + 1):
            c[s] = RULES[s][:i]; add(f"{n}{i}")
    out += [(f"over{i}", lv[0], {**c, f".card:nth-child({i})": RULES[HOV]}) for i in (1, 2, 3)]
    return out


PAGE = (SITE / "index.html").read_text(encoding="utf-8")
get = lambda q, s=PAGE: re.search(q, s, re.S).group()
ABOUT = get(r'<section class="about-section">.*?</section>')
CARDS = re.findall(r'<div class="card">(.*?)</div>', ABOUT, re.S)
ICONS = [get(r'(?<=<i class="icon">).*?(?=</i>)', s) for s in CARDS]
HTML0 = PAGE[:PAGE.index("<!-- about section -->")].count("\n") + 1  # line of the comment in index.html


def html(level):
    n = HTML.index(level)
    img = get(r"<img[^>]*>", ABOUT) if n > 0 else ""
    h4 = get(r"<h4 class=.*?</h4>", ABOUT) if n > 1 else ""
    if n < 4:
        h4 = h4.replace(' class="section-title"', "")
    p = get(r"<p>.*?</p>", ABOUT) if n > 2 else ""
    cards = "".join(f'<div class="card">{s if i < n - 4 else ""}</div>' for i, s in enumerate(CARDS))
    return f'<section class="about-section"><div class="about-container"><div class="about-img">{img}</div><div class="about-content">{h4}{p}<div class="card-info">{cards}</div></div></div></section>'


PARTS = dict(sec=SEC, con=CON, left=DIV, img=IMG, right=CNT, h4=".about-content > h4", span=".about-content > h4 span", p=".about-content > p", info=INFO,
             **{f"card{i}": f".card:nth-child({i})" for i in (1, 2, 3)},
             **{f"{t}{i}": f".card:nth-child({i}) {t}" for i in (1, 2, 3) for t in ("i", "h4", "p")})
style = lambda rules: "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in d)}}}" for s, d in rules)
doc = lambda css, body: f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><base href="{SITE.as_uri()}/"><style>{css}</style></head><body>{body}</body></html>'
BASE = FILE[:START]


def open_(b, name, size, q, text):
    pg = b.new_page(viewport=dict(zip(("width", "height"), size)), device_scale_factor=q)
    f = OUT / f"_{name}.html"

    def show(css, body):
        f.write_text(doc(css, body), encoding="utf-8")
        pg.goto(f.as_uri(), wait_until="load")
        return pg
    show(*text)
    return pg, show, f


def view(v):
    w, h, q = VIEWS[v]
    boxes = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg, show, f = open_(b, v, (w, h), q, ("", ""))
        for n, level, css in states():
            show(BASE + style(css.items()), html(level))
            pg.screenshot(path=str(OUT / f"{v}_{n}.png"))
            boxes[f"{v}_{n}"] = pg.evaluate("""q => Object.fromEntries(Object.entries(q).map(([n, s]) => { const e = document.querySelector(s);
                if (!e) return [n, null]; const r = e.getBoundingClientRect(); return [n, [r.left, r.top, r.right, r.bottom]] }))""", PARTS)
        b.close()
        f.unlink()
    return boxes


def extra():
    """The end of part 3, the next lesson and the icons."""
    with sync_playwright() as p:
        b = p.chromium.launch()
        hero = get(r'<section class="hero-section">.*?</section>')
        pg, _, f = open_(b, "x", (1440, 810), 2.0, (BASE, hero))
        pg.screenshot(path=str(OUT / "hero.png"))
        for n, size, q in (("tablet", (820, 1100), 1.0), ("mobile", (390, 844), 2.0)):
            m = FILE[FILE.index("/* tablet and mobile phone */"):]
            m = m[:m.index("  /* skills section */")] + "}"
            pg, _, f = open_(b, "x", size, q, (BASE + CSS + m, ABOUT))
            pg.screenshot(path=str(OUT / f"{n}.png"))
        for i, s in enumerate(ICONS, 1):
            pg, _, f = open_(b, "x", (200, 200), 1.0, ("body{margin:0;background:transparent}span{font-size:120px;line-height:1.3;display:inline-block}", f"<span>{s}</span>"))
            pg.locator("span").screenshot(path=str(OUT / f"icon{i}.png"), omit_background=True)
        b.close()
        f.unlink()
    return {}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        jobs = [ex.submit(view, v) for v in VIEWS] + [ex.submit(extra)]
        boxes = {k: q for j in jobs for k, q in j.result().items()}
    (OUT / "boxes.json").write_text(json.dumps(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
