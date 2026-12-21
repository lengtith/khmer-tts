"""Type a sketch into Tinkercad, clear the Serial Monitor and record it from power-on (page screencast).

cd ad_motion && ../.venv/bin/python lab/tc_serial.py <file.ino> <seconds> <raw.mp4>
Then crop the monitor panel from the raw recording (its place depends on the page layout: check a frame).
"""
import json, pathlib, subprocess, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import tinkercad_rec as TR
import tc_code


VIEWPORT = (1920, 1080)      # CSS px the page is laid out at while recording (same layout on any screen)


def prep(pg, out):
    """Code + Serial Monitor open, components panel shut, whole board in view, popups hidden; save panel rects."""
    def rect(sel):
        return pg.evaluate("s => { const e = document.querySelector(s); if (!e) return null;"
                           " const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }", sel)

    def code_open():            # a closed code panel is parked just off the right edge (still "visible")
        m = rect(".js-code_panel__serial__text")
        return m and m[0] + m[2] <= VIEWPORT[0]
    if not code_open():
        pg.get_by_text("Code", exact=True).first.click(); pg.wait_for_timeout(1500)
    assert code_open(), f"code panel did not open: {rect('.js-code_panel__serial__text')}"

    def monitor_open():         # a collapsed monitor keeps its Clear button below the window edge
        c = pg.get_by_text("Clear", exact=True).locator("visible=true")
        return c.count() and c.first.bounding_box()["y"] + 10 < VIEWPORT[1]
    if not monitor_open():
        pg.get_by_text("Serial Monitor", exact=True).locator("visible=true").first.click(); pg.wait_for_timeout(1200)
    assert monitor_open(), "Serial Monitor did not open"
    TR.sim_button(pg, "Clear")
    pg.mouse.click(700, 60); pg.keyboard.press("f"); pg.wait_for_timeout(1200)   # fit view (toolbar click keeps the code panel)
    assert code_open(), "fit view closed the code panel"
    pg.add_style_tag(content=".new-feature-details-toast-theme, .tippy-popper { display: none !important; }")
    pg.mouse.move(5, VIEWPORT[1] - 5); pg.wait_for_timeout(500)
    m = rect(".js-code_panel__serial__text")
    pathlib.Path(out).with_suffix(".json").write_text(json.dumps({"monitor": m, "page": list(VIEWPORT)}))


def main(ino, seconds, out):
    tc_code.set_code(pathlib.Path(ino).read_text(), start=False)
    TR.record(seconds, out, start_sim=True, viewport=VIEWPORT, prep=lambda pg: prep(pg, out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
