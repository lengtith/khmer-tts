"""Tests for screencast/mk_record.py (pure parts).   cd ad_motion && ../.venv/bin/python screencast/test_mk_record.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from screencast import mk_record as MR  # noqa: E402

FIX = {"fps": 30, "viewport": [1920, 1080], "events": [
    {"t0": 1.0, "t1": 2.2, "line": "01", "do": "category", "rect": {"x": 432, "y": 345, "w": 200, "h": 40}, "point": [500, 365], "show": {}},
    {"t0": 2.4, "t1": 4.0, "line": "01", "do": "drag", "rect": {"x": 854, "y": 102, "w": 195, "h": 209}, "point": [900, 200], "show": {}},
    {"t0": 4.3, "t1": 5.1, "line": "02", "do": "press", "rect": {"x": 16, "y": 80, "w": 390, "h": 320}, "point": [200, 150], "show": {}}],
    "js": "x"}


def test_events_sorted_and_inside_viewport():
    assert MR.check_events(FIX, ["01", "02"]) == []


def test_line_order_matches_steps():
    bad = dict(FIX, events=list(reversed(FIX["events"])))
    errs = MR.check_events(bad, ["01", "02"])
    assert any("order" in e for e in errs), errs


def test_event_outside_viewport_reported():
    ev = [dict(FIX["events"][0], rect={"x": 1900, "y": 10, "w": 200, "h": 40})]
    errs = MR.check_events(dict(FIX, events=ev), ["01"])
    assert any("outside" in e for e in errs), errs


def test_same_js_ignores_whitespace_only():
    a = "basic.forever(function () {\n    if (input.logoIsPressed()) {\n        basic.showIcon(IconNames.Heart)\n    }\n})\n"
    b = "basic.forever(function () { if (input.logoIsPressed()) { basic.showIcon(IconNames.Heart) } })"
    assert MR.same_js(a, b)
    assert not MR.same_js(a, b.replace("Heart", "SmallHeart"))


def test_same_code_scratch_compares_programs():
    a = '{"Rabbit": ["event_whenkeypressed(space)"], "backdrop": "Jungle"}'
    b = '{"backdrop": "Jungle", "Rabbit": ["event_whenkeypressed(space)"]}'
    assert MR.same_code("scratch", a, b) and not MR.same_code("scratch", a, b.replace("Jungle", "Blue Sky"))
    assert MR.same_code("makecode", "a( )", "a()")


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
