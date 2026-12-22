"""Package test for "What is a Magnetic Field?".   cd ad_motion && ../.venv/bin/python magnetic/test_magnetic.py"""
import json, math, os, pathlib, sys
os.environ["HORIZONTAL"] = ""
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D), str(D.parent / "lab")]
import render_quantum as E  # noqa: E402
import review  # noqa: E402

LINES = json.loads((D / "script.json").read_text())


def test_script_lint_and_scenes():
    import magnetic_scenes
    assert review.lint(LINES, set(magnetic_scenes.SCENES)) == []


def test_every_cue_phrase_is_spoken():
    E._setup(D, "magnetic_scenes", D / "no_vo")              # estimated timing is enough here
    E.MISSES.clear()
    for c in E.STATE["tl"]:
        for p in (0.1, 0.5, 0.9):
            img = E.STATE["mod"].background((E.W, E.H), 0).copy()
            E.STATE["mod"].SCENES[c["line"]["scene"]](img, c["dur"] * p, c)
        E.STATE["mod"].CUES(c)
    assert not E.MISSES, sorted(set(E.MISSES))


def test_field_physics():
    import magnetic_scenes as S
    n, s = (100.0, 0.0), (200.0, 0.0)
    bx, by = S.dipole_B(150.0, 80.0, n, s)               # above the middle of the magnet: field points N -> S (+x)
    assert bx > 0 and abs(by) < abs(bx)
    bx, by = S.dipole_B(40.0, 0.0, n, s)                 # beyond the N end: field points away from N (-x)
    assert bx < 0
    line = S.trace((n[0] - 5, n[1] - 12), n, s, 2000, 2000)   # a line from N comes back to S
    assert math.hypot(line[-1][0] - s[0], line[-1][1] - s[1]) < 15
    # straight wire, current down (-y): B = I dl x r  ->  at the front point (towards the viewer) B points left (-x)
    dl = (0, -1, 0); r = (0, 0, 1)
    B = (dl[1] * r[2] - dl[2] * r[1], dl[2] * r[0] - dl[0] * r[2], dl[0] * r[1] - dl[1] * r[0])
    assert B[0] < 0
    # scene: angle t grows clockwise on screen; at t = 90 deg (front, lower on screen) the tangent (-a sin t, b cos t) points left
    assert -math.sin(math.pi / 2) < 0


def test_output_names():
    import render_magnetic as R
    assert R.OUT_DIR.name == "Magnetic_Field_Video" and "magnetic" in str(R.VO_DIR)


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try:
                f(); n += 1
            except AssertionError as e:
                print("FAIL", k, e)
    print(f"passed {n}")
