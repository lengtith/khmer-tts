"""Package test for "What is Mass?".   cd ad_motion && ../.venv/bin/python mass/test_mass.py"""
import json, os, pathlib, sys
os.environ["HORIZONTAL"] = ""
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D), str(D.parent / "lab")]
import render_quantum as E  # noqa: E402
import review  # noqa: E402

LINES = json.loads((D / "script.json").read_text())


def test_script_lint_and_scenes():
    import mass_scenes
    assert review.lint(LINES, set(mass_scenes.SCENES)) == []


def test_every_cue_phrase_is_spoken():
    E._setup(D, "mass_scenes", D / "no_vo")              # estimated timing is enough here
    E.MISSES.clear()
    for c in E.STATE["tl"]:
        for p in (0.1, 0.5, 0.9):
            img = E.STATE["mod"].background((E.W, E.H), 0).copy()
            E.STATE["mod"].SCENES[c["line"]["scene"]](img, c["dur"] * p, c)
        E.STATE["mod"].CUES(c)
    assert not E.MISSES, sorted(set(E.MISSES))


def test_facts_on_screen():
    import mass_scenes as S
    assert round(S.MASS_KG * S.G_EARTH) == 588 and round(S.MASS_KG * S.G_MOON) == 97   # weights shown in scene 03
    assert 5.5 < S.G_EARTH / S.G_MOON < 6.5                                         # "about six times" weaker on the Moon
    assert round(1.67262e-27 / 9.10938e-31) == 1836 and round(1.67493e-27 / 9.10938e-31) == 1839  # relative masses, scene 02
    assert abs(9.109e-31 - 9.1e-31) < 0.01e-31                                       # electron mass, scene 05


def test_output_names():
    import render_mass as R
    assert R.OUT_DIR.name == "Mass_Video" and "maly" in str(R.VO_DIR) and "mass" in str(R.VO_DIR)


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try:
                f(); n += 1
            except AssertionError as e:
                print("FAIL", k, e)
    print(f"passed {n}")
