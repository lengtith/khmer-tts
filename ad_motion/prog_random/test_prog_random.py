"""Plain-assert tests for prog_random (16:9 only).   cd ad_motion && ../.venv/bin/python prog_random/test_prog_random.py"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c")]
import f2_test  # noqa: E402

if __name__ == "__main__":
    sys.exit(f2_test.run(D, "prog_random", "rn_scenes"))
