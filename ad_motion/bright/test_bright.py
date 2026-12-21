"""Plain-assert tests for the bright theme.   cd ad_motion && ../.venv/bin/python bright/test_bright.py"""
import sys, pathlib
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bright_theme as B


def test_curves_are_plain_floats_for_numpy_times():
    t = np.float64(0.3)
    for v in (B.seg(t, 0, 1), B.ease_out(t), B.ease_io(t), B.back(t), B.spring(t), B.pop(t, 0.1)):
        assert type(v) is float


def test_pop_starts_at_zero_and_settles_at_one():
    assert B.pop(0.0, 0.5) == 0.0 and abs(B.pop(5.0, 0.5) - 1.0) < 1e-9
    assert max(B.pop(0.5 + x / 100, 0.5) for x in range(60)) > 1.0      # overshoots


def test_box_body_is_opaque():
    im = B.box(200, 100, 20, B.WHITE)
    assert im.getpixel((100, 50))[3] == 255


def test_put_clips_offscreen_without_error():
    img = Image.new("RGBA", (100, 100))
    B.put(img, B.box(80, 80, 10), -30, 120)
    B.put(img, B.box(80, 80, 10), 500, 500)


def test_confetti_leaves_no_see_through_pixels():
    img = B.background((300, 300), 0.0)
    B.confetti(img, 0.5, 0.0, 150, 150)
    assert np.asarray(img)[..., 3].min() == 255


def test_circle_wipe_ends_on_b():
    a = Image.new("RGB", (64, 36), (0, 0, 0)); b = Image.new("RGB", (64, 36), (9, 9, 9))
    assert B.circle_wipe(a, b, 1.0).getpixel((32, 18)) == (9, 9, 9)
    assert B.circle_wipe(a, b, 0.0).getpixel((32, 18)) == (0, 0, 0)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): print(n, flush=True); f()
    print("ok")
