"""Plain-assert tests for the CSS lesson.   cd ad_motion && ../.venv/bin/python css/lesson2/test_lesson2.py"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent.parent)]
import numpy as np  # noqa: E402
import render_lesson2 as R  # noqa: E402
import integration_scenes as sc, style as S  # noqa: E402

LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons
DURS = R.durations(LINES, [len(l["vo"]) / 14.0 for l in LINES])


def _each(times):
    for vert in (False, True):
        R.set_vertical(vert)
        try:
            for l, dur in zip(LINES, DURS):
                for f in times:
                    sc.NOTES.clear()
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, np.float64(dur * f), np.float64(dur))    # the engine passes numpy floats
                    yield vert, l["scene"], f, img, list(sc.NOTES)
        finally:
            R.set_vertical(False)


def test_khmer_shaping():
    """Without Raqm + FriBiDi, Pillow draws Khmer vowels and subscripts in the wrong place."""
    from PIL import features
    assert features.check("raqm") and features.check("fribidi"), "Pillow has no Khmer text shaping (FriBiDi missing)"


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(15)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert l["scene"] in sc.SCENES, l["scene"]
        assert all(kh in l["vo"] for kh, _ in l["keywords"]), l["id"]
    assert max(by.values()) <= 400, by
    assert len({l["scene"] for l in LINES}) == len(LINES)      # cues are looked up by scene


def test_layout():
    """Every scene, both formats: opaque frame, text inside the canvas / FB safe area, no text on other text,
    every character in its font."""
    probs = []
    for vert, name, f, img, notes in _each((0.0, 0.2, 0.45, 0.7, 0.97)):
        assert img.size == ((1080, 1920) if vert else (1920, 1080))
        where = f"{'9:16' if vert else '16:9'} {name} {f}"
        if np.asarray(img)[..., 3].min() != 255:
            probs.append(f"{where}: see-through pixels")
        top, bottom = (SAFE_TOP, SAFE_BOTTOM) if vert else (40, 1040)
        seen = [(s, b) for s, b, k in notes if k > 0.6]
        for s, b in seen:
            if b[0] < 30 or b[2] > S.W - 30 or b[1] < top or b[3] > bottom:
                probs.append(f"{where}: '{s}' outside {[round(x) for x in b]}")
            if S.missing_glyphs(s):
                probs.append(f"{where}: '{s}' missing glyphs {S.missing_glyphs(s)}")
        for i, (s, a) in enumerate(seen):
            for s2, b in seen[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > 4 and min(a[3], b[3]) - max(a[1], b[1]) > 4:
                    probs.append(f"{where}: '{s}' overlaps '{s2}'")
    assert not probs, "\n" + "\n".join(probs)
    for scene, phrase in sc.CUES:
        assert phrase in sc.VO[scene]["vo"], (scene, phrase)


def test_first_frame_is_visible():
    """No fade-in from black: the title is complete on frame 0."""
    sc.NOTES.clear()
    sc.s_introduction(S.background(0), 0.0, 14.0)
    assert {"HTML & CSS Integration", "HTML", "CSS"} <= {s for s, _, k in sc.NOTES if k >= 1}


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-4:] == ("maly1", "css", "lesson2", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Lesson2_KH.mp4" and R.out_path(True).name.endswith("_9x16.mp4")
    assert 120 < sum(DURS) < 240


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    bad = 0
    for n in sys.argv[1:] or TESTS:
        try:
            globals()[n]()
        except Exception as e:
            bad += 1
            print("FAIL", n, repr(e) if not isinstance(e, AssertionError) else e, flush=True)
    print(f"passed {len(sys.argv[1:] or TESTS) - bad}, failed {bad}")
    sys.exit(1 if bad else 0)
