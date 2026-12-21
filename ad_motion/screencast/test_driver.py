"""Pure tests for screencast/driver.py.   cd ad_motion && ../.venv/bin/python screencast/test_driver.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from screencast import driver as DR  # noqa: E402


def test_ease_path_endpoints_and_smooth():
    pts = DR.ease_path((100, 100), (900, 500), 24)
    assert pts[0] == (100, 100) and pts[-1] == (900, 500) and len(pts) == 25
    d = [abs(pts[i + 1][0] - pts[i][0]) for i in range(24)]
    assert d[0] < d[12] and d[-1] < d[12]          # slow - fast - slow


def test_ease_path_is_slightly_curved():
    pts = DR.ease_path((0, 0), (1000, 0), 24)
    assert max(abs(y) for _, y in pts) > 5          # not a ruler-straight line


def test_label_normalised():
    assert DR.norm("  show\n  icon ") == "show icon"


def test_pick_block_exact_first():
    blocks = [{"label": "show icon ♥", "x": 0, "y": 10, "w": 9, "h": 9},
              {"label": "show icon", "x": 0, "y": 50, "w": 9, "h": 9},
              {"label": "show icon", "x": 0, "y": 90, "w": 9, "h": 9}]
    assert DR.pick_block(blocks, "show icon")["y"] == 50


def test_pick_block_nth_with_at():
    blocks = [{"label": "show icon", "x": 0, "y": 50, "w": 9, "h": 9},
              {"label": "show icon", "x": 0, "y": 90, "w": 9, "h": 9}]
    assert DR.pick_block(blocks, "show icon@2")["y"] == 90
    assert DR.pick_block(blocks, "show icon@1")["y"] == 50


def test_pick_block_wildcard():
    blocks = [{"label": "go to random position", "x": 0, "y": 10, "w": 9, "h": 9},
              {"label": "go to x: 85 y: -12", "x": 0, "y": 50, "w": 9, "h": 9},
              {"label": "glide 1 secs to x: 85 y: -12", "x": 0, "y": 90, "w": 9, "h": 9}]
    assert DR.pick_block(blocks, "go to x: * y: *")["y"] == 50
    assert DR.pick_block(blocks, "glide * secs to x: * y: *")["y"] == 90


def test_pick_block_missing_raises():
    try:
        DR.pick_block([{"label": "forever", "x": 0, "y": 0, "w": 1, "h": 1}], "show icon")
    except LookupError as e:
        assert "show icon" in str(e)
    else:
        raise AssertionError("no error")


def test_statement_drop_below_label_row():
    blk = {"x": 640, "y": 100, "w": 145, "h": 94}
    lab = {"x": 648, "y": 112, "w": 60, "h": 20}          # label centred in a 44 px header row
    x, y = DR.statement_drop(blk, lab)
    assert x == 640 + DR.NOTCH_X and y == 144


def test_value_drop_at_slot_left():
    slot = {"x": 700, "y": 120, "w": 50, "h": 30}
    assert DR.value_drop(slot) == (700, 120)


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
