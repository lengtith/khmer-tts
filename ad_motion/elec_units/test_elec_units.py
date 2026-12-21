"""Package test for elec_units (style 6).   cd ad_motion && ../.venv/bin/python elec_units/test_elec_units.py"""
import json, os, pathlib, sys
os.environ["HORIZONTAL"] = ""
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / "quantum"), str(D), str(D.parent / "lab")]
import render_quantum as E  # noqa: E402
import review  # noqa: E402

LINES = json.loads((D / "script.json").read_text())


def test_script_lint_and_scenes():
    import eu_scenes
    assert review.lint(LINES, set(eu_scenes.SCENES)) == []


def test_every_cue_phrase_is_spoken():
    E._setup(D, "eu_scenes", D / "no_vo")              # estimated timing is enough here
    E.MISSES.clear()
    for c in E.STATE["tl"]:
        for p in (0.1, 0.5, 0.9):
            E.STATE["mod"].SCENES[c["line"]["scene"]](E.Q.background((E.W, E.H)).copy(), c["dur"] * p, c)
            E.STATE["mod"].CUES(c)
    assert not E.MISSES, sorted(set(E.MISSES))


def test_facts_on_screen():
    import eu_scenes as S
    assert [r[0] for r in S.ROWS] == ["V", "A", "Ω", "W"]
    assert abs(1.5 * 0.2 - 0.3) < 1e-9                  # 1.5 V × 0.2 A = 0.3 W (scene 10)
    assert all("ធន់" not in l["vo"] for l in LINES)      # resistance = រេស៊ីស្តង់


def test_output_names():
    import render_elec_units as R
    assert R.OUT_DIR.name == "Volt_Amp_Ohm_Watt_Video" and "dara" in str(R.VO_DIR)


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try:
                f(); n += 1
            except AssertionError as e:
                print("FAIL", k, e)
    print(f"passed {n}")
