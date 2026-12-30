"""Plain-assert tests for the Portfolio project, part 1.   cd ad_motion && ../.venv/bin/python css/project_Demo/part1/test_part1.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part1 as R  # noqa: E402
import portfolio1_scenes as sc, style as S  # noqa: E402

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
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(22)]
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
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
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
    sc.s00(img, 0.0, 14.0)
    assert {"Build a Portfolio Website", "គម្រោង Portfolio · Part 1"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.part("desktop", 1014, 565, 0).convert("RGB").getpixel((300, 200))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((453 + 300, 407 + 200)), want)) < 30


def test_code_on_screen():
    """The code in the video is the code that made the browser pictures, and it matches the script."""
    import make_assets as M
    flat = lambda rows: "".join(t for r in rows for _, t, _ in r).replace(" ", "").replace(";}", "}")
    assert flat(sc.body_rows(3)).replace("body{", "body{", 1) == "*{margin:0;padding:0;box-sizing:border-box}body{font-family:sans-serif;background-color:midnightblue;color:white}"
    assert M.STEPS["white"].replace("}body{", ";", 3).replace("border-box;", "border-box}body{") == flat(sc.body_rows(3))
    html = ["".join(t for _, t, _ in r) for r in sc.index()]
    assert '  <link rel="stylesheet" href="style.css">' in html and "  <title>My Portfolio</title>" in html and "  <p>Welcome to My Portfolio</p>" in html
    assert html[0] == "<!DOCTYPE html>" and len(html) == 12
    assert '<link rel="stylesheet" href="style.css">' in sc.VO["14"]["screen"]


def test_sections_match_the_website():
    """Section names and heights drawn on the picture come from the user's page."""
    im = sc.site("desktop", 1440)
    assert abs(im.height - (sc.SECT[-1][2] + sc.SECT[-1][3])) <= 2, "simple_project changed: run make_assets.py and update SECT"
    page = (sc.CSS / "simple_project" / "index.html").read_text(encoding="utf-8")
    assert page.index("hero-section") < page.index("about-section") < page.index("skills-section") < page.index('class="footer"')


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part1", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part1_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 270 < sum(DURS) < 340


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
