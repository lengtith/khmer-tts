"""Tests for screencast/timeline.py.   cd ad_motion && ../.venv/bin/python screencast/test_timeline.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from screencast import timeline as TL  # noqa: E402

LINES = [{"id": "00", "scene": "intro"}, {"id": "01", "scene": "build"}, {"id": "02", "scene": "build"},
         {"id": "03", "scene": "build"}, {"id": "04", "scene": "outro"}]
EV = [{"t0": 1.0, "t1": 2.0, "line": "01"}, {"t0": 3.0, "t1": 6.0, "line": "01"},
      {"t0": 6.4, "t1": 8.0, "line": "02"}, {"t0": 8.4, "t1": 30.0, "line": "03"}]
VO = [4.0, 6.0, 5.0, 4.0, 5.0]


def slots():
    return TL.plan(LINES, VO, EV, footage_len=31.0, intro_len=6.0)


def test_intro_slot_first():
    s = slots()
    assert s[0]["clip"] == "intro" and s[0]["src0"] == 0 and s[0]["src1"] == 6.0
    assert s[-1]["clip"] is None                      # outro: no footage


def test_slots_cover_footage_in_order():
    b = [x for x in slots() if x["clip"] == "build"]
    assert b[0]["src0"] == 0.0 and b[-1]["src1"] == 31.0
    for p, q in zip(b, b[1:]):
        assert p["src1"] == q["src0"]
    assert b[1]["src0"] == 6.4 - TL.PRE


def test_speed_capped_at_2():
    assert all(1.0 <= x["speed"] <= 2.0 for x in slots())


def test_long_action_pushes_next_line():
    s = {x["line"]: x for x in slots()}
    span = s["03"]["src1"] - s["03"]["src0"]          # 22+ s of footage for a 4 s voice line
    assert s["03"]["speed"] == 2.0 and abs(s["03"]["dur"] - span / 2) < 1e-6 and s["03"]["dur"] > VO[3]


def test_short_action_holds_last_frame():
    s = {x["line"]: x for x in slots()}["02"]
    assert s["speed"] == 1.0 and s["dur"] >= VO[2]
    assert TL.src_time(s, s["dur"] - 0.01) == s["src1"]
    assert TL.src_time(s, 0.5) == s["src0"] + 0.5


def test_line_without_events_holds_instead_of_rewinding():
    """Review #4: a build line with no recorded event must not restart the footage at 0."""
    lines = LINES[:3] + [{"id": "02b", "scene": "build"}] + LINES[3:]
    s = TL.plan(lines, VO[:3] + [3.0] + VO[3:], EV, footage_len=31.0, intro_len=6.0)
    b = [x for x in s if x["clip"] == "build"]
    for p, q in zip(b, b[1:]):
        assert p["src1"] == q["src0"] and q["src0"] >= p["src0"], (p, q)


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
