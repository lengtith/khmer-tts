"""Tests for screencast/sc_theme.py.   cd ad_motion && ../.venv/bin/python screencast/test_sc_theme.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "lab"), str(ROOT / "clean"), str(ROOT / "ldr"), str(ROOT / "margin"),
                str(ROOT / "resistor"), str(ROOT / "microcontroller")]
from screencast import sc_theme as SC  # noqa: E402
import style as S  # noqa: E402

PAGE = (1920, 1080)
EV = [{"t0": 1.0, "t1": 2.0, "do": "category", "rect": {"x": 432, "y": 345, "w": 200, "h": 40}, "show": {"zoom": True}},
      {"t0": 3.0, "t1": 6.0, "do": "drag", "rect": {"x": 854, "y": 102, "w": 195, "h": 209},
       "src": {"x": 646, "y": 276, "w": 181, "h": 166}, "show": {"zoom": True}},
      {"t0": 7.0, "t1": 8.0, "do": "press", "rect": {"x": 16, "y": 80, "w": 390, "h": 320}, "show": {}}]


def _inside(inner, crop):
    x0, y0, x1, y1 = crop
    return inner["x"] >= x0 - 1 and inner["y"] >= y0 - 1 and inner["x"] + inner["w"] <= x1 + 1 and inner["y"] + inner["h"] <= y1 + 1


def test_camera_contains_focus_both_orientations():
    for aspect in (16 / 9, 9 / 16):
        for e in EV:
            c = SC.camera(e["rect"], PAGE, aspect, zoom=True)
            assert _inside(e["rect"], c), (aspect, e["do"], c)
            assert abs((c[2] - c[0]) / (c[3] - c[1]) - aspect) < 0.01


def test_camera_clamps_at_edges():
    for aspect in (16 / 9, 9 / 16):
        c = SC.camera({"x": 0, "y": 0, "w": 40, "h": 40}, PAGE, aspect, zoom=True)
        assert c[0] >= 0 and c[1] >= 0 and c[2] <= PAGE[0] and c[3] <= PAGE[1], c
        c = SC.camera({"x": 1880, "y": 1040, "w": 40, "h": 40}, PAGE, aspect, zoom=True)
        assert c[0] >= 0 and c[1] >= 0 and c[2] <= PAGE[0] + 0.01 and c[3] <= PAGE[1] + 0.01, c


def test_vertical_zoom_keeps_text_readable():
    c = SC.camera({"x": 900, "y": 300, "w": 100, "h": 40}, PAGE, 9 / 16, zoom=False)
    assert (c[2] - c[0]) <= PAGE[0] / 1.6


def test_wide_shot_in_16x9_without_zoom():
    c = SC.camera({"x": 900, "y": 300, "w": 100, "h": 40}, PAGE, 16 / 9, zoom=False)
    assert c == (0, 0, PAGE[0], PAGE[1])


def test_camera_at_follows_events_and_is_smooth():
    a = SC.camera_at(EV, 0.0, PAGE, 16 / 9)
    b = SC.camera_at(EV, 1.5, PAGE, 16 / 9)
    assert a == (0, 0, 1920, 1080) and _inside(EV[0]["rect"], b)
    d = SC.camera_at(EV, 4.5, PAGE, 9 / 16)            # mid-drag: source and target both in frame
    assert _inside(EV[1]["src"], d) and _inside(EV[1]["rect"], d), d
    prev = None
    for i in range(0, 90):
        c = SC.camera_at(EV, i * 0.1, PAGE, 16 / 9)
        if prev:
            assert max(abs(c[k] - prev[k]) for k in range(4)) < 220, (i, prev, c)
        prev = c


def test_zoom_holds_after_a_short_action():
    ev = [{"t0": 1.0, "t1": 1.4, "do": "point", "rect": {"x": 900, "y": 120, "w": 140, "h": 90}, "show": {"zoom": True}},
          {"t0": 2.2, "t1": 3.0, "do": "category", "rect": {"x": 432, "y": 345, "w": 200, "h": 40}, "show": {}}]
    zoomed = SC.camera(ev[0]["rect"], PAGE, 16 / 9, True)
    assert SC.camera_at(ev, 1.4 + 0.5, PAGE, 16 / 9) == tuple(round(v, 2) for v in zoomed)


def test_non_zoom_action_keeps_shot_when_target_visible():
    ev = [{"t0": 1.0, "t1": 1.4, "do": "drag", "rect": {"x": 700, "y": 300, "w": 300, "h": 200}, "show": {"zoom": True}},
          {"t0": 4.0, "t1": 4.5, "do": "category", "rect": {"x": 760, "y": 360, "w": 100, "h": 40}, "show": {}}]
    a = SC.camera_at(ev, 3.0, PAGE, 16 / 9)
    b = SC.camera_at(ev, 4.4, PAGE, 16 / 9)
    assert a == b and a != (0, 0, 1920, 1080)


def test_square_panel_never_squashes_the_page():
    for zoom in (False, True):
        c = SC.camera({"x": 900, "y": 300, "w": 100, "h": 40}, PAGE, 1.08, zoom=zoom)
        assert abs((c[2] - c[0]) / (c[3] - c[1]) - 1.08) < 0.01, (zoom, c)
    ev = [{"t0": 1.0, "t1": 2.0, "do": "category", "rect": {"x": 432, "y": 345, "w": 200, "h": 40}, "show": {}}]
    c = SC.camera_at(ev, 1.5, PAGE, 1.08)
    assert abs((c[2] - c[0]) / (c[3] - c[1]) - 1.08) < 0.01 and (c[2] - c[0]) < 1200, c


def test_no_camera_move_from_next_line_during_a_held_line_end():
    """Review #2: a line's footage ends (and is held) before the next line's move may start."""
    ev = [{"t0": 1.0, "t1": 3.0, "line": "01", "do": "drag", "rect": {"x": 800, "y": 120, "w": 200, "h": 150},
           "src": {"x": 640, "y": 300, "w": 180, "h": 40}, "show": {"zoom": True}},
          {"t0": 4.0, "t1": 5.0, "line": "02", "do": "category", "rect": {"x": 432, "y": 345, "w": 200, "h": 40},
           "show": {"zoom": True}}]
    starts = {"01": 0.0, "02": 4.0 - 0.8}
    for aspect in (16 / 9, 1.08):
        end_a = SC.camera_at(ev, starts["02"] - 0.01, PAGE, aspect, starts)
        settled = SC.camera_at(ev, 3.05, PAGE, aspect, starts)
        assert end_a == settled, (aspect, end_a, settled)


def test_circle_progress_monotonic():
    pts = [len(SC.circle_points((100, 100, 300, 160), k)) for k in (0.1, 0.4, 0.8, 1.0)]
    assert pts == sorted(pts) and pts[0] > 1


def test_stickers_exist_and_transparent():
    for n in ("thinking", "wow", "idea", "oops", "check"):
        im = SC.sticker_image(n)
        assert im.mode == "RGBA" and im.getpixel((0, 0))[3] == 0 and im.width >= 200, n


def test_badge_in_safe_area():
    for vert in (False, True):
        S.W, S.H = (1080, 1920) if vert else (1920, 1080)
        x, y, h = SC.badge_box()
        assert x + h <= S.W - 20 and y >= (150 if vert else 20), (vert, x, y)
    S.W, S.H = 1920, 1080


def test_to_out_maps_crop_corners():
    crop = (100, 50, 900, 500)
    assert SC.to_out((100, 50), crop, (1920, 1080)) == (0, 0)
    assert SC.to_out((900, 500), crop, (1920, 1080)) == (1920, 1080)


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
