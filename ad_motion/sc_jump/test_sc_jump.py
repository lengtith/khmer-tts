"""Plain-assert tests for sc_jump (style 5 screencast pilot).   cd ad_motion && ../.venv/bin/python sc_jump/test_sc_jump.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent), str(D.parent / "lab"), str(D.parent / "microcontroller"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP = 150


def _canvas(vert):
    import render_sc_jump as RC
    RC.set_vertical(vert)
    return RC


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(14)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by
    assert LINES[0]["scene"] == "intro" and LINES[-1]["scene"] == "outro"


def test_steps_valid():
    from screencast.steps import load_steps, validate
    assert validate(load_steps(D / "steps.json"), LINES) == []


def test_recording_matches_steps():
    rec = json.loads((D / "assets" / "rec" / "build.json").read_text())
    steps = json.loads((D / "steps.json").read_text())
    assert [e["do"] for e in rec["events"]] == [s["do"] for s in steps["steps"]]
    from screencast.mk_record import same_code
    assert same_code("scratch", rec["js"], steps["expect_code"])


def _frames(vert, lts=(0.6, 0.5, 0.95)):
    RC = _canvas(vert)
    R = RC.R
    durs = R.durations(LINES, [len(l["vo"]) / 14.0 for l in LINES])
    R.load(LINES, durs)
    for i, l in enumerate(LINES):
        for f in lts:
            lt = durs[i] * f
            yield l, lt, R.render_frame(i, lt, durs[i], R.STARTS[i] + lt)


def test_every_line_renders_both_canvases():
    try:
        for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
            for l, lt, img in _frames(vert, (0.5,)):
                assert img.size == size, (l["id"], img.size)
    finally:
        _canvas(False)


def test_badge_and_stickers_in_safe_area_9x16():
    import style as S
    from screencast import sc_theme as SC
    try:
        _canvas(True)
        x, y, h = SC.badge_box()
        assert y >= SAFE_TOP and x + h <= S.W
        for name, (sx, sy) in [(n, SC.sticker_xy({"x": 0, "y": 0, "w": 10, "h": 10}, (S.W, S.H)))
                               for n in ("wow", "thinking")]:
            assert SAFE_TOP + 120 <= sy <= S.H - 380 and 120 <= sx <= S.W - 120, (name, sx, sy)
    finally:
        _canvas(False)


def test_vertical_layout_uses_the_frame():
    """9:16: action panel on top + simulator panel below, both inside the safe area (150..1640)."""
    from screencast import sc_theme as SC
    try:
        _canvas(True)
        main, sim = SC.vertical_boxes()
        assert main[1] >= SAFE_TOP and sim[3] <= 1640 and main[3] < sim[1], (main, sim)
        assert (main[3] - main[1]) >= 900 and (sim[2] - sim[0]) >= 480
    finally:
        _canvas(False)


def test_durations_fit_footage_at_most_2x():
    from screencast import timeline as TL
    RC = _canvas(False)
    R = RC.R
    vo = [len(l["vo"]) / 14.0 for l in LINES]
    durs = R.durations(LINES, vo)
    for s, d, v in zip(RC.slots(durs), durs, vo):
        assert d >= v and 1.0 <= s["speed"] <= TL.SPEED_MAX, (s, d)


def test_end_card_uses_tech_contact():
    import mc_scenes as M, contact
    txt = " ".join(M.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_sc_jump as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Scratch_Jumping_Video/Scratch_Jumping_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Scratch_Jumping_Video/Scratch_Jumping_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/sc_jump/vo")


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:200])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
