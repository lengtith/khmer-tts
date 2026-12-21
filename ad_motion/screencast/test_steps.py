"""Tests for screencast/steps.py.   cd ad_motion && ../.venv/bin/python screencast/test_steps.py"""
import json, pathlib, sys, tempfile
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent))
from screencast import steps as ST  # noqa: E402

LINES = [{"id": "00"}, {"id": "01"}, {"id": "02"}]


def doc(steps):
    return {"tool": "makecode", "expect_js": "basic.forever(function () {})", "steps": steps}


GOOD = [{"line": "00", "do": "new_project"},
        {"line": "01", "do": "category", "args": {"name": "Logic"}, "show": {"circle": True, "zoom": True}},
        {"line": "01", "do": "drag", "args": {"block": "if true then else", "to": "forever.body"}},
        {"line": "02", "do": "press", "args": {"input": "logo"}, "show": {"sticker": "wow"}}]


def test_valid_doc_passes():
    assert ST.validate(doc(GOOD), LINES) == []


def test_point_needs_block():
    assert ST.validate(doc(GOOD + [{"line": "02", "do": "point", "args": {"block": "if true then else"}}]), LINES) == []
    e = ST.validate(doc(GOOD + [{"line": "02", "do": "point"}]), LINES)
    assert any("point needs block" in x for x in e), e


def test_unknown_action_rejected():
    e = ST.validate(doc(GOOD + [{"line": "02", "do": "fly"}]), LINES)
    assert any("fly" in x for x in e), e


def test_line_must_exist_in_script():
    e = ST.validate(doc(GOOD + [{"line": "99", "do": "run"}]), LINES)
    assert any("99" in x for x in e), e


def test_drag_needs_target_with_input():
    e = ST.validate(doc(GOOD + [{"line": "02", "do": "drag", "args": {"block": "show icon", "to": "forever"}}]), LINES)
    assert any("forever" in x for x in e), e


def test_sticker_name_checked():
    e = ST.validate(doc(GOOD + [{"line": "02", "do": "run", "show": {"sticker": "cat"}}]), LINES)
    assert any("cat" in x for x in e), e


def test_every_script_line_has_at_least_one_step_or_wait():
    e = ST.validate(doc(GOOD), LINES + [{"id": "03"}])
    assert any("03" in x for x in e), e


def test_intro_and_outro_lines_need_no_step():
    lines = [{"id": "00", "scene": "intro"}] + LINES[1:] + [{"id": "09", "scene": "outro"}]
    good = [x for x in GOOD if x["line"] != "00"]
    assert ST.validate(doc(good), lines) == []


def test_build_line_with_only_new_project_rejected():
    lines = [{"id": "00", "scene": "build"}, {"id": "01", "scene": "build"}]
    d = doc([{"line": "00", "do": "new_project"}, {"line": "01", "do": "run"}])
    assert any("00" in x and "recorded" in x for x in ST.validate(d, lines))


def test_scratch_actions_and_targets():
    sc = {"tool": "scratch", "expect_code": "{}", "steps": [
        {"line": "00", "do": "backdrop", "args": {"name": "Jungle"}},
        {"line": "01", "do": "sprite_add", "args": {"name": "Rabbit"}},
        {"line": "01", "do": "drag", "args": {"block": "when space key pressed", "to": "workspace@560,160"}},
        {"line": "02", "do": "drag", "args": {"block": "go to x: * y: *", "to": "when space key pressed.next"}},
        {"line": "02", "do": "set_field", "args": {"block": "go to x: * y: *", "field": 0, "value": -170}},
        {"line": "02", "do": "press", "args": {"input": "space"}}]}
    assert ST.validate(sc, LINES) == [], ST.validate(sc, LINES)
    bad = dict(sc, steps=sc["steps"] + [{"line": "02", "do": "drag", "args": {"block": "x", "to": "forever.then"}}])
    assert any("forever.then" in e for e in ST.validate(bad, LINES))
    mk = doc(GOOD + [{"line": "02", "do": "backdrop", "args": {"name": "Jungle"}}])
    assert any("backdrop" in e for e in ST.validate(mk, LINES))   # scratch-only action in a makecode doc


def test_load_steps_reads_file():
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "steps.json"
        p.write_text(json.dumps(doc(GOOD)))
        d = ST.load_steps(p)
        assert d["expect_js"].startswith("basic.forever") and len(d["steps"]) == 4
        assert d["steps"][0]["args"] == {} and d["steps"][0]["show"] == {}


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
