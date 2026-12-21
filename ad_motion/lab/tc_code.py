"""Set the Arduino code of the open Tinkercad design (Text mode) and restart the simulation.

cd ad_motion && ../.venv/bin/python lab/tc_code.py <file.ino> [--no-start]   (code panel is closed again afterwards)
Types the code with real keystrokes: CodeMirror setValue / insert_text only changed the screen, Tinkercad kept\ncompiling its saved code (checked 2026-12-11 by reloading).
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tinkercad_rec as TR


def set_code(code, start=True):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = TR.page(p)
        if TR.sim_button(pg, "Stop Simulation"):
            pg.wait_for_timeout(800)
        pg.reload(); pg.wait_for_timeout(8000)   # after a recording the editor can ignore keys until reloaded
        if not pg.locator(".CodeMirror:visible").count():
            pg.get_by_text("Code", exact=True).first.click(); pg.wait_for_timeout(1200)
        blocks = pg.get_by_text("Blocks", exact=True).locator("visible=true")
        if blocks.count():      # design saved in Blocks mode: switch to Text first
            blocks.first.click(); pg.wait_for_timeout(800)
            pg.get_by_text("Text", exact=True).first.click(); pg.wait_for_timeout(1000)
            pg.get_by_text("Continue", exact=True).first.click(); pg.wait_for_timeout(1500)
        pg.locator(".CodeMirror:visible .CodeMirror-code").first.click()
        pg.keyboard.press("Meta+A"); pg.keyboard.press("Delete")
        for ln in code.strip().splitlines():        # real keystrokes: Tinkercad only saves/compiles typed edits;
            pg.keyboard.type(ln.strip(), delay=5)   # the editor re-indents each line itself
            pg.keyboard.press("Enter")
        pg.wait_for_timeout(2000)
        got = pg.evaluate("() => document.querySelector('.CodeMirror').CodeMirror.getValue()")
        assert [l.strip() for l in got.split()] == [l.strip() for l in code.split()], got
        pg.get_by_text("Code", exact=True).first.click(); pg.wait_for_timeout(1000)
        if start:
            TR.sim_button(pg, "Start Simulation"); pg.wait_for_timeout(2500)
        print("code set" + (", simulation started" if start else ""))


if __name__ == "__main__":
    set_code(pathlib.Path(sys.argv[1]).read_text(), start="--no-start" not in sys.argv)
