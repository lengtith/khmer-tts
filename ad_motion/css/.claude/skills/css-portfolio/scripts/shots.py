"""Pictures of the finished portfolio site (css/simple_project): full page + every section at three screen sizes.
Usage: python shots.py <out folder>"""
import pathlib, sys
from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[4] / "simple_project" / "index.html"
SIZES = {"desktop": (1440, 810), "tablet": (820, 1100), "mobile": (390, 844)}

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h) in SIZES.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.on("requestfailed", lambda r: print("NOT LOADED:", r.url))
        pg.goto(SITE.as_uri(), wait_until="load")
        pg.evaluate("document.fonts.ready.then(() => true)")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / f"{name}_full.png"), full_page=True)
        print(f"{name} {w}x{h}  title={pg.title()!r}")
        for el in pg.query_selector_all("body > section, body > footer"):
            cls = (el.get_attribute("class") or el.evaluate("e => e.tagName.toLowerCase()")).split()[0]
            top, height = el.evaluate("e => { const r = e.getBoundingClientRect(); return [r.top + scrollY, r.height] }")
            el.screenshot(path=str(out / f"{name}_{cls}.png"))
            print(f"   {cls}: top {top:.0f}, height {height:.0f}")
    b.close()
