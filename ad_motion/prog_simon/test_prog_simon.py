"""Plain-assert tests for prog_simon (16:9 only).   cd ad_motion && ../.venv/bin/python prog_simon/test_prog_simon.py"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c")]
import f2_test  # noqa: E402

if __name__ == "__main__":
    sys.exit(f2_test.run(D, "prog_simon", "sm_scenes"))
