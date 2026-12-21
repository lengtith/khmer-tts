"""Plain-assert tests for prog_scope (16:9 only).   cd ad_motion && ../.venv/bin/python prog_scope/test_prog_scope.py"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c")]
import f2_test  # noqa: E402

if __name__ == "__main__":
    sys.exit(f2_test.run(D, "prog_scope", "sc_scenes"))
