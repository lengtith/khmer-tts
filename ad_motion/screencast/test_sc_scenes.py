"""Tests for screencast/sc_scenes.py (pure parts).   cd ad_motion && ../.venv/bin/python screencast/test_sc_scenes.py"""
import os, pathlib, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "lab"), str(ROOT / "clean"), str(ROOT / "ldr"), str(ROOT / "margin"),
                str(ROOT / "resistor"), str(ROOT / "microcontroller")]
from screencast import sc_scenes as SS  # noqa: E402


def _clip(p, color, d=1):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={color}:s=64x36:d={d}", "-r", "30",
                    "-pix_fmt", "yuv420p", str(p)], check=True)


def test_frame_cache_rebuilt_when_clip_changes():
    """Review #1: a re-recorded clip of the same length must not reuse the old frames."""
    with tempfile.TemporaryDirectory() as td:
        clip, cache = pathlib.Path(td) / "build.mp4", pathlib.Path(td) / "cache"
        _clip(clip, "red")
        d1 = SS.frame_cache(clip, cache)
        assert SS._load.__wrapped__(str(sorted(d1.glob("*.jpg"))[0])).getpixel((5, 5))[0] > 200
        time.sleep(1.1)
        _clip(clip, "blue")
        d2 = SS.frame_cache(clip, cache)
        assert SS._load.__wrapped__(str(sorted(d2.glob("*.jpg"))[0])).getpixel((5, 5))[2] > 200


def test_frame_lru_is_small():
    """Review #3: 4K frames, keep only a few per worker."""
    assert SS._load.cache_info().maxsize <= 4


def test_overlays_fade_out_before_the_line_ends():
    """Review #7: an overlay still on at the end of a held line fades instead of popping off at the cut."""
    e = {"t0": 1.0, "t1": 1.5}
    assert SS.overlay_alpha(e, t=2.0, lt=2.0, dur=6.0) == 1.0
    assert SS.overlay_alpha(e, t=2.0, lt=5.99, dur=6.0) < 0.05
    assert 0.3 < SS.overlay_alpha(e, t=2.0, lt=5.75, dur=6.0) < 0.9


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as ex:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(ex))
    sys.exit(1 if fails else 0)
