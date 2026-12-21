"""Tests for lab/tc_screen.py.   cd ad_motion && ../.venv/bin/python lab/test_tc_screen.py"""
import json, pathlib, subprocess, sys, tempfile
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import tc_screen as TS  # noqa: E402
import style as S  # noqa: E402


def _fake(td):
    p = pathlib.Path(td) / "sim" / "x_screen.mp4"
    p.parent.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=1512x806:d=2", "-r", "15",
                    "-pix_fmt", "yuv420p", str(p)], check=True)
    p.with_suffix(".json").write_text(json.dumps({"monitor": [630, 638, 607, 104], "page": [1512, 806]}))
    return TS.Screen(p)


def test_monitor_target_starts_at_monitor_text():
    with tempfile.TemporaryDirectory() as td:
        scr = _fake(td)
        assert scr.monitor_target(130, 108) == (630, 638, 760, 746)
        assert scr.frame(1.0).size == (1512, 806)


def test_zoom_ends_exactly_on_the_monitor_panel():
    box = (1200, 190, 1860, 760)
    r = TS.fit_rect(box, 624, 518)
    assert r == (1218.0, 216.0, 1842.0, 734.0)
    p, q = TS.zoom_state(5.0, 1.6)
    assert p == 1.0 and q == 1.0
    p, q = TS.zoom_state(0.5, 1.6)
    assert p == 0.0 and q == 0.0


def test_big_rect_inside_canvas_both_orientations():
    import render_ldr as R  # noqa: F401
    for vert in (False, True):
        S.W, S.H = (1080, 1920) if vert else (1920, 1080)
        b = TS.big_rect(1652 / 1080)
        assert b[0] >= 0 and b[2] <= S.W and b[1] - 60 >= 0 and b[3] <= S.H - 40, (vert, b)
    S.W, S.H = 1920, 1080


def test_establish_hands_over_and_draws():
    from PIL import Image
    import lab_theme as T
    with tempfile.TemporaryDirectory() as td:
        scr = _fake(td)
        S.W, S.H = 1920, 1080
        img = T.background(0)
        fin = Image.new("RGB", (624, 518))
        a0 = TS.establish(img, 0.8, scr, 1.0, (1200, 190, 1860, 760), fin, scr.monitor_target(130, 108))
        assert a0 == 0.0
        a1 = TS.establish(T.background(0), 4.0, scr, 1.0, (1200, 190, 1860, 760), fin, scr.monitor_target(130, 108))
        assert a1 == 1.0


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(e))
    sys.exit(1 if fails else 0)
