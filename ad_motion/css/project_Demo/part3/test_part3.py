"""Plain-assert tests for the Portfolio project, part 3.   cd ad_motion && ../.venv/bin/python css/project_Demo/part3/test_part3.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part3 as R  # noqa: E402
import portfolio3_scenes as sc, style as S  # noqa: E402

LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
DURS = R.durations(LINES, [R.vo_secs(l) for l in LINES])


TIMES = (0.0, 0.2, 0.45, 0.7, 0.97)


def _scene(i):
    """One scene at every time, run in a worker: (time, size, lowest alpha, notes)."""
    out = []
    for f in TIMES:
        sc.NOTES.clear()
        img = S.background(0)
        sc.SCENES[LINES[i]["scene"]](img, np.float64(DURS[i] * f), np.float64(DURS[i]))    # the engine passes numpy floats
        out.append((f, img.size, int(np.asarray(img)[..., 3].min()), list(sc.NOTES)))
    return LINES[i]["scene"], out, set(sc.CUES)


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
    assert max(by.values()) <= 400, by
    assert len({l["scene"] for l in LINES}) == len(LINES)      # cues are looked up by scene


def test_layout():
    """Every scene, 16:9: opaque frame, text inside the canvas, no text on other text,
    every character in its font."""
    probs, cues = [], set()
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 7))) as ex:
        res = list(ex.map(_scene, range(len(LINES))))
    for name, shots, _ in res:
        cues |= _
    for name, f, size, alpha, notes in ((n, *s) for n, shots, _ in res for s in shots):
        assert size == (1920, 1080)
        where = f"{name} {f}"
        if alpha != 255:
            probs.append(f"{where}: see-through pixels")
        top, bottom = 40, 1040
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
    for scene, phrase in cues:
        assert phrase in sc.VO[scene]["vo"], (scene, phrase)


def test_first_frame_is_visible():
    """No fade-in from black: the title and the website are complete on frame 0."""
    sc.NOTES.clear()
    img = S.background(0)
    sc.s00(img, 0.0, 18.0)
    assert {"Responsive Hero Section", "គម្រោង Portfolio · Part 3"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.shot("desktop", "before", 1044, 585).convert("RGB").getpixel((760, 250))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((63 + 760, 412 + 250)), want)) < 30


def test_code_on_screen():
    """The code in the video is the project's own @media block, with its real line numbers."""
    rows, nums = sc.media(4)
    lines = ["".join(t for _, t, _ in r).rstrip() for r in rows]
    assert lines == sc.M.MEDIA.splitlines(), lines
    assert nums == list(range(nums[0], nums[0] + len(rows)))
    assert sc.media(4, range(4))[1][-1] == nums[-1]
    assert "/* tablet and mobile phone */" in sc.VO["04"]["screen"] and "@media (max-width: 1023px)" in sc.VO["04"]["screen"]


def test_pictures():
    """The pages behave as the voice says: photo on top below 1024px, beside the text on a desktop."""
    b = sc.boxes()
    for v in ("tablet", "mobile", "panel"):
        assert b[f"{v}_after"]["photo"][3] <= b[f"{v}_after"]["content"][1] and b[f"{v}_before"]["photo"][0] >= b[f"{v}_before"]["content"][2] - 1
    assert b["desktop_after"] == b["desktop_before"] and b["desktop_after"]["photo"][0] > b["desktop_after"]["content"][2]


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part3", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part3_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 225 < sum(DURS) < 290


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
