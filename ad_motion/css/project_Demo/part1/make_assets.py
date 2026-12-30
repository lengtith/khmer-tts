"""Real browser pictures for part 1 -> assets/site/ (images are not in git: run this once on a new PC, and again when
css/simple_project changes).   cd ad_motion && ../.venv/bin/python css/project_Demo/part1/make_assets.py
  site_<desktop|tablet|mobile>.png  the finished website, full page (simple_project is only read; the percent under each skill
                                    bar is set to the length of its bar in the picture)
  step_<width>_<state>.png          the page of this video after each step
"""
import pathlib

from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
OUT = D / "assets" / "site"
SITE = D.parents[1] / "simple_project" / "index.html"
SIZES = {"desktop": (1440, 810, 1.5), "tablet": (820, 1100, 1), "mobile": (390, 844, 1.5)}
STEPS = {"default": "", "reset": "*{margin:0;padding:0;box-sizing:border-box}"}
STEPS["sans"] = STEPS["reset"] + "body{font-family:sans-serif}"
STEPS["blue"] = STEPS["sans"] + "body{background-color:midnightblue}"
STEPS["white"] = STEPS["blue"] + "body{color:white}"
WIDTHS = (240, 400)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n, (w, h, q) in SIZES.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=q)
            pg.on("requestfailed", lambda r: print("NOT LOADED:", r.url))
            pg.goto(SITE.as_uri(), wait_until="load")
            pg.evaluate("""() => { document.querySelectorAll('.skill-card').forEach(c => {
                const f = c.querySelector('.bar-fill'), t = c.querySelector('.skill-bar-mini');
                c.querySelector('.skill-percent').textContent = Math.round(100 * f.offsetWidth / t.offsetWidth) + '%'; }); }""")
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(OUT / f"site_{n}.png"), full_page=True)
            print(n, pg.evaluate("[...document.querySelectorAll('section,footer')].map(e => [Math.round(e.offsetTop), e.offsetHeight])"),
                  pg.evaluate("[...document.querySelectorAll('.skill-percent')].map(e => e.textContent)"))
        for w in WIDTHS:
            pg = b.new_page(viewport={"width": w, "height": 220}, device_scale_factor=4)
            for n, css in STEPS.items():
                pg.set_content(f"<!DOCTYPE html><html><head><style>{css}</style></head><body><p>Welcome to My Portfolio</p></body></html>")
                pg.screenshot(path=str(OUT / f"step_{w}_{n}.png"))
            pg.set_content("<!DOCTYPE html><p>Welcome to My Portfolio</p>")
            print(w, pg.evaluate("(() => { const r = document.querySelector('p').getBoundingClientRect(); return [r.x, r.y, r.width, r.height] })()"))
        b.close()


if __name__ == "__main__":
    main()
