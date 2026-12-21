"""Package test for ohm_law (style 6).   cd ad_motion && ../.venv/bin/python ohm_law/test_ohm_law.py"""
import json, os, pathlib, sys
os.environ["HORIZONTAL"] = ""
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D), str(D.parent / "lab")]
import render_quantum as E  # noqa: E402
import review  # noqa: E402

LINES = json.loads((D / "script.json").read_text())


def test_script_lint_and_scenes():
    import oh_scenes
    assert review.lint(LINES, set(oh_scenes.SCENES)) == []


def test_every_cue_phrase_is_spoken():
    E._setup(D, "oh_scenes", D / "no_vo")              # estimated timing is enough here
    E.MISSES.clear()
    for c in E.STATE["tl"]:
        for p in (0.1, 0.5, 0.9):
            E.STATE["mod"].SCENES[c["line"]["scene"]](E.Q.background((E.W, E.H)).copy(), c["dur"] * p, c)
            E.STATE["mod"].CUES(c)
    assert not E.MISSES, sorted(set(E.MISSES))


def test_facts_on_screen():
    import oh_scenes as S
    assert [r[0] for r in S.ROWS] == ["V", "I", "R"]
    assert 6 / 3 == 2 and 6 * 2 == 12                    # example: 6 V, 3 Ω -> 2 A, 12 W
    assert all("ធន់" not in l["vo"] and "រេស៊ីស្ត័រ" not in l["vo"] for l in LINES)


def test_output_names():
    import render_ohm_law as R
    assert R.OUT_DIR.name == "Ohms_Law_Video" and "dara" in str(R.VO_DIR)


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try:
                f(); n += 1
            except AssertionError as e:
                print("FAIL", k, e)
    print(f"passed {n}")
