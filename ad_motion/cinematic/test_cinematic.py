"""Plain-assert tests for the cinematic theme.   cd ad_motion && ../.venv/bin/python cinematic/test_cinematic.py"""
import pathlib, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cinematic_theme as C


def test_curves_are_plain_floats_for_numpy_times():
    t = np.float64(0.4)
    for v in (C.seg(t, 0, 1), C.ease_out(t), C.ease_io(t), C.ease_slow(t)): assert type(v) is float


def test_tilt_never_grows_past_canvas():
    spr = Image.new("RGBA", (200, 400), (255, 0, 0, 255))
    for yaw in (-8, 8):
        a = np.asarray(C.tilt(spr, yaw))[..., 3]
        assert a[:, 0].max() == 0 or a[:, -1].max() == 0       # one side pulled in, nothing cut at both edges
        assert a[200, 100] == 255                                 # centre still there


def test_background_and_finish_shapes():
    img = C.background((320, 180), 1.2)
    assert img.size == (320, 180) and img.mode == "RGBA"
    out = C.finish(img, 3)
    assert out.shape == (180, 320, 3) and out[:5].max() == 0      # landscape gets letterbox bars
    assert C.finish(C.background((180, 320), 0), 0)[:5].max() > 0  # portrait does not


def test_dissolve_endpoints():
    a = Image.new("RGB", (40, 30), (0, 0, 0)); b = Image.new("RGB", (40, 30), (200, 200, 200))
    assert C.dissolve(a, b, 0.0, 0).getpixel((20, 15)) == (0, 0, 0)
    assert C.dissolve(a, b, 1.0, 0).getpixel((20, 15)) == (200, 200, 200)


def test_sparks_outside_window_returns_same_image():
    img = C.background((100, 100), 0)
    assert C.sparks(img, 0.0, 1.0, 50, 50) is img


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): print(n, flush=True); f()
    print("ok")
