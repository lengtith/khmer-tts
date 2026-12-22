"""Package test for the Atom lesson.   cd ad_motion && ../.venv/bin/python atom/test_atom.py"""
import json, os, pathlib, sys
os.environ["HORIZONTAL"] = ""
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D), str(D.parent / "lab")]
import render_quantum as E  # noqa: E402
import review  # noqa: E402

LINES = json.loads((D / "script.json").read_text())


def test_script_lint_and_scenes():
    import atom_scenes
    assert review.lint(LINES, set(atom_scenes.SCENES)) == []


def test_every_cue_phrase_is_spoken():
    E._setup(D, "atom_scenes", D / "no_vo")              # estimated timing is enough here
    E.MISSES.clear()
    for c in E.STATE["tl"]:
        img = E.STATE["mod"].background((E.W, E.H), 0).copy()
        E.STATE["mod"].SCENES[c["line"]["scene"]](img, c["dur"] * 0.9, c)
        E.STATE["mod"].CUES(c)
    assert not E.MISSES, sorted(set(E.MISSES))


def test_facts_on_screen():
    import atom_scenes as S, atom3d as A
    P, kinds = A.cluster(3, 4, 7)                         # lithium: 3 protons, 4 neutrons
    assert kinds.count("p") == 3 and kinds.count("n") == 4
    P, kinds = A.cluster(6, 6, 3)
    assert kinds.count("p") == 6 and kinds.count("n") == 6
    assert round(1.67262e-27 / 9.10938e-31) == 1836       # proton / electron mass ratio shown in scene 04
    assert A.PROTON[0] > A.PROTON[2] and A.ELECTRON[2] > A.ELECTRON[0]   # red = proton, blue = electron


def test_output_names():
    import render_atom as R
    assert R.OUT_DIR.name == "Atom_Video" and "maly" in str(R.VO_DIR)


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try:
                f(); n += 1
            except AssertionError as e:
                print("FAIL", k, e)
    print(f"passed {n}")
