"""Live smoke test of the MakeCode driver (opens makecode.microbit.org).   ../.venv/bin/python screencast/live_mk_driver.py"""
import pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).parent.parent), str(pathlib.Path(__file__).parent.parent / "lab")]
import tinkercad_rec as TR  # noqa: E402
from screencast.mk_driver import MakeCode  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp")


def main():
    with sync_playwright() as p:
        br, pg0 = TR.page(p)
        pg = pg0.context.new_page()
        mk = MakeCode(pg, "smoke")
        mk.setup()
        log = []
        log.append(mk.category("Logic"))
        log.append(mk.drag("if true then else", "forever.body"))
        log.append(mk.category("Input"))
        log.append(mk.drag("logo is pressed", "if.condition"))
        log.append(mk.category("Basic"))
        log.append(mk.drag("show icon", "if.then"))
        log.append(mk.category("Basic"))
        log.append(mk.drag("show icon", "if.else"))
        log.append(mk.set_field("show icon@2", "icon", "IconNames.SmallHeart"))
        log.append(mk.run())
        log.append(mk.press("logo"))
        pg.screenshot(path=str(OUT / "smoke.png"))
        js = mk.get_code()
        print(js)
        for e in log:
            print({k: (round(v) if isinstance(v, float) else v) for k, v in e["rect"].items()})
        assert "input.logoIsPressed()" in js and "IconNames.Heart" in js and "IconNames.SmallHeart" in js, js
        print("LIVE SMOKE OK")
        pg.close()


if __name__ == "__main__":
    main()
