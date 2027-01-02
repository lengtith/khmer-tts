"""Real browser pictures for part 7 -> assets/site/ (not in git: run once on a new PC, and again when css/simple_project
changes; needs the internet: Font Awesome).   cd ad_motion && ../.venv/bin/python css/project_Demo/part7/make_assets.py
The page is scrolled to its end. One picture after every step of the voice, made from the project's own CSS values:
  <state>.png   the last TALL CSS px (About, Skills, Footer) of a 1040 px wide window     boxes.json = where the parts are; y = 0 is the END of the page
  full_<desktop|tablet|mobile>.png = the finished website, boxes.json "full" = top of each section
  web_cdnjs.png, web_<icon>.png = the real cdnjs.com and fontawesome.com pages (kept once taken; delete to take them again)
"""
import json, pathlib, re
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project"
WIDE, TALL, Q = 1040, 900, 2.5
FULL = {"desktop": (1440, 810, 1.5), "tablet": (820, 1100, 1.5), "mobile": (390, 844, 2.0)}
ICONS = ("facebook", "linkedin", "github")
FILE = (SITE / "styles.css").read_text(encoding="utf-8")
START = FILE.index("/* footer section */")
LINE0 = FILE[:START].count("\n") + 1                             # line of the comment in styles.css
CSS = FILE[START:FILE.index("/* tablet and mobile phone */")]
decls = lambda b: [tuple(re.sub(r"\s+", " ", x).strip() for x in q.split(":", 1)) for q in b.split(";") if q.strip()]
RULES = {s.strip(): decls(b) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", CSS))}
FOOT, LOGO, NAME, SOC, LINK, HOV, COPY = SEL = tuple(RULES)
HOV0 = [d for d in RULES[HOV] if d[0] != "transform"]            # scene 10: the lift comes in scene 12

PAGE = (SITE / "index.html").read_text(encoding="utf-8")
LINES = PAGE.splitlines()
where = lambda s: next(i for i, l in enumerate(LINES, 1) if s in l)
HTML0, SKILLS0, FA = where("<!-- footer section -->"), where('<section class="skills-section">'), where("font-awesome")
get = lambda q: re.search(q, PAGE, re.S).group()
ABOUT, SKILLS, FOOTER = get(r'<section class="about-section">.*?</section>'), get(r'<section class="skills-section">.*?</section>'), get(r"<footer.*?</footer>")
for _n in ("95%", "90%", "85%"):                                 # the labels show the number of their bar
    SKILLS = SKILLS.replace('<span class="skill-percent">95%</span>', f'<span class="skill-percent" >{_n}</span>', 1)
LIB = LINES[FA - 1].strip()


def html(level):
    """none, struct (h2 + empty div), i0..i3 (links with icons), copy (+ paragraph), cls (+ classes)."""
    if level == "none":
        return ""
    s = FOOTER
    if level != "cls":
        s = re.sub(r' class="(footer|footer-logo|social-links)"', "", s)
    if level not in ("cls", "copy"):
        s = re.sub(r"<p>.*?</p>", "", s)
    if level == "struct":
        s = re.sub(r"<a .*?</a>", "", s)
    elif level[0] == "i":
        n = [0]

        def one(m):
            n[0] += 1
            return m.group() if n[0] <= int(level[1]) else '<a href=""></a>'
        s = re.sub(r"<a .*?</a>", one, s)
    return s


def states():
    """(name, html level, {selector: declarations}) in the order of the voice."""
    out = [(s, s, {}) for s in ("none", "struct", "i0", "i1", "i2", "i3", "copy")]
    c = {}
    for sel, name in ((FOOT, "foot"), (LOGO, "logo"), (NAME, "name"), (SOC, "soc"), (LINK, "link")):
        for i in range(1, len(RULES[sel]) + 1):
            c[sel] = RULES[sel][:i]; out.append((f"{name}{i}", "cls", dict(c)))
    hover = lambda i: f".social-links a:nth-child({i})"              # as with the mouse on icon i
    out += [(f"hov{i}", "cls", {**c, hover(1): HOV0[:i]}) for i in range(1, len(HOV0) + 1)]
    for i in (1, 2):
        c[COPY] = RULES[COPY][:i]; out.append((f"copy{i}", "cls", dict(c)))
    out += [(f"on{i}", "cls", {**c, hover(i): HOV0}) for i in (1, 2, 3)]
    out += [(f"lift{i}", "cls", {**c, hover(i): RULES[HOV]}) for i in (1, 2, 3)]
    return out


PARTS = dict(foot="footer", logo="footer h2", name="footer h2 span", soc="footer div", p="footer p",
             **{f"a{i}": f"footer a:nth-child({i})" for i in (1, 2, 3)}, **{f"i{i}": f"footer a:nth-child({i}) i" for i in (1, 2, 3)})
style = lambda rules: "".join(f"{s}{{{''.join(f'{p}:{v};' for p, v in d)}}}" for s, d in rules)
JS = """q => { const H = document.documentElement.scrollHeight; return [H, Object.fromEntries(Object.entries(q).map(([n, s]) => {
    const e = document.querySelector(s); if (!e) return [n, null]; const r = document.createRange(); r.selectNodeContents(e);
    const b = (['logo', 'p'].includes(n) ? r : e).getBoundingClientRect(); return [n, [b.left, b.top + scrollY - H, b.right, b.bottom + scrollY - H]] }))] }"""


def go(pg, f, css, body):
    f.write_text(f'<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">'
                 f'<base href="{SITE.as_uri()}/">{LIB}<style>{css}</style></head><body>{body}</body></html>', encoding="utf-8")
    pg.goto(f.as_uri(), wait_until="load")
    if "fa-brands" in body:
        assert pg.evaluate("document.fonts.load('16px \"Font Awesome 7 Brands\"').then(f => f.length)"), "Font Awesome did not load"
        pg.evaluate("document.fonts.ready.then(() => true)")


def steps(k):
    boxes, f = {}, OUT / f"_s{k}.html"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": WIDE, "height": TALL}, device_scale_factor=Q)
        for n, level, css in states()[k::4]:
            go(pg, f, FILE[:START] + style(css.items()), ABOUT + SKILLS + html(level))
            H, boxes[n] = pg.evaluate(JS, PARTS)
            pg.screenshot(path=str(OUT / f"{n}.png"), full_page=True, clip={"x": 0, "y": H - TALL, "width": WIDE, "height": TALL})
        b.close()
    f.unlink()
    return boxes


def full(_):
    out, f = {}, OUT / "_full.html"
    body = get(r"(?<=<body>).*(?=</body>)").replace(get(r'<section class="skills-section">.*?</section>'), SKILLS)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n, (w, h, q) in FULL.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=q)
            go(pg, f, FILE, body)
            assert pg.evaluate("[...document.images].every(i => i.naturalWidth > 0)")
            out[n] = pg.evaluate("[...document.querySelectorAll('body > section, body > footer')].map(e => e.getBoundingClientRect().top + scrollY).concat(document.documentElement.scrollHeight)")
            pg.screenshot(path=str(OUT / f"full_{n}.png"), full_page=True)
        b.close()
    f.unlink()
    return {"full": out}


def web(_):
    jobs = [("cdnjs", "https://cdnjs.com/libraries/font-awesome/7.0.1")] + [(n, f"https://fontawesome.com/icons/{n}?f=brands") for n in ICONS]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n, u in jobs:
            f = OUT / f"web_{n}.png"
            if not f.exists():
                pg = b.new_page(viewport={"width": 1180, "height": 1000}, device_scale_factor=1.5)
                assert pg.goto(u, wait_until="domcontentloaded", timeout=40000).ok, u
                pg.wait_for_timeout(5000)
                pg.screenshot(path=str(f))
                pg.close()
        b.close()
    return {}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        jobs = [ex.submit(steps, k) for k in range(4)] + [ex.submit(full, 0), ex.submit(web, 0)]
        boxes = {k: q for j in jobs for k, q in j.result().items()}
    (OUT / "boxes.json").write_text(json.dumps(boxes), encoding="utf-8")


if __name__ == "__main__":
    main()
