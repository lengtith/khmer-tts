"""Live smoke test of the Scratch driver: builds Jumping Game.   ../.venv/bin/python screencast/live_scratch_driver.py <outdir> [upto]"""
import json, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).parent.parent), str(pathlib.Path(__file__).parent.parent / "lab")]
import tinkercad_rec as TR  # noqa: E402
from screencast.scratch_driver import Scratch  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp")
UPTO = int(sys.argv[2]) if len(sys.argv) > 2 else 999
STEPS = [
    ("backdrop", ("Jungle",)), ("sprite_add", ("Rabbit",)), ("sprite_add", ("Rocks",)), ("sprite_delete", ("Sprite1",)),
    ("sprite_select", ("Rabbit",)),
    ("category", ("Events",)), ("drag", ("when space key pressed", "workspace@560,160")),
    ("category", ("Motion",)), ("drag", ("go to x: * y: *", "when space key pressed.next")),
    ("set_field", ("go to x: * y: *", 0, -170)), ("set_field", ("go to x: * y: *", 1, -120)),
    ("category", ("Sound",)), ("drag", ("start sound *", "when space key pressed.next")),
    ("category", ("Control",)), ("drag", ("repeat 10", "when space key pressed.next")),
    ("category", ("Motion",)), ("drag", ("change y by 10", "repeat 10.body")),
    ("set_field", ("change y by 10", 0, 15)),
    ("category", ("Control",)), ("drag", ("repeat 10", "when space key pressed.next")),
    ("category", ("Motion",)), ("drag", ("change y by 10", "repeat 10@2.body")),
    ("set_field", ("change y by 10", 0, -15)),
    ("sprite_select", ("Rocks",)),
    ("category", ("Events",)), ("drag", ("when clicked", "workspace@560,160")),
    ("category", ("Control",)), ("drag", ("forever", "when clicked.next")),
    ("category", ("Motion",)), ("drag", ("go to x: * y: *", "forever.body")),
    ("set_field", ("go to x: * y: *", 0, 200)), ("set_field", ("go to x: * y: *", 1, -150)),
    ("drag", ("glide * secs to x: * y: *", "go to x: * y: *.next")),
    ("set_field", ("glide * secs to x: * y: *", 0, 2)), ("set_field", ("glide * secs to x: * y: *", 1, -190)),
    ("set_field", ("glide * secs to x: * y: *", 2, -150)),
    ("category", ("Events",)), ("drag", ("when clicked", "workspace@560,460")),
    ("category", ("Control",)), ("drag", ("wait until", "when clicked@2.next")),
    ("category", ("Sensing",)), ("drag", ("touching mouse-pointer ?", "wait until.condition")),
    ("set_field", ("touching mouse-pointer ?", 0, "Rabbit")),
    ("category", ("Control",)), ("drag", ("stop all", "wait until.next")),
    ("run", ()), ("press", ("space",)),
]


def main():
    with sync_playwright() as p:
        br, pg0 = TR.page(p)
        pg = pg0.context.new_page()
        sc = Scratch(pg)
        sc.setup()
        try:
            for i, (do, args) in enumerate(STEPS[:UPTO]):
                r = getattr(sc, do)(*args)
                print(i, do, args, {k: round(v) for k, v in r["rect"].items()})
        finally:
            pg.screenshot(path=str(OUT / "scratch_smoke.png"))
            print(json.dumps(json.loads(sc.get_code()), indent=1))
            pg.close()


if __name__ == "__main__":
    main()
