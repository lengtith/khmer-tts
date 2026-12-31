"""Plain-assert tests for the Portfolio project, part 2.   cd ad_motion && ../.venv/bin/python css/project_Demo/part2/test_part2.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part2 as R  # noqa: E402
import portfolio2_scenes as sc, style as S  # noqa: E402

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
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(25)]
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
    """No fade-in from black: the title and both pages are complete on frame 0."""
    sc.NOTES.clear()
    img = S.background(0)
    sc.s00(img, 0.0, 15.0)
    assert {"Build the Hero Section", "គម្រោង Portfolio · Part 2", "Part 2: Hero Section"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.shot("fit3", 984, 547).convert("RGB").getpixel((720, 250))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((873 + 720, 462 + 250)), want)) < 30


def test_code_on_screen():
    """The CSS is the project's own, with the line numbers of the finished file (hero = 11, .img-profile img ends at 57)."""
    full = [(r, d) for r, d in enumerate(sc.FINAL)]
    rows, nums = sc.css(*full)
    assert nums[-1] == 57 and sc.css(*sc.folded(7), (7, sc.FINAL[7]))[1][-1] == 57
    for r in range(1, 8):                                    # a folded list never moves a rule
        a, b = sc.css(*sc.folded(r), (r, sc.FINAL[r])), sc.css(*full[:r + 1])
        assert a[1][-1] == b[1][-1], r
    assert "folded(IMG)" in (D / "portfolio2_scenes.py").read_text(encoding="utf-8")
    flat = lambda s: "".join(s.split()).replace("Image/", "images/")
    mine = flat("".join(t for r in rows for _, t, _ in r))
    theirs = flat(sc.M.CSS[sc.M.CSS.index(".hero-section"):])
    one, two = f"linear-gradient({flat(sc.M.SHADE)})", f"linear-gradient({flat(sc.M.SHADE)},{flat(sc.M.SHADE)})"
    assert mine == theirs.replace(one, two)
    html = ["".join(t for _, t, _ in r) for r in sc.page("img")[0]]
    assert html[1:9] == ['  <section class="hero-section">', '    <div class="hero-content">', "      <h4>Welcome to <span>Heng Rotha</span></h4>", f"      <p>{sc.INTRO}</p>",
                         '      <button class="btn">View My Work</button>', "    </div>", '    <div class="img-profile">', '      <img src="Image/img-profile.jpg" alt="Profile picture">'], html


def test_fast_drawing_is_the_same():
    """fast.py must not change a frame."""
    import subprocess
    code = "import sys,hashlib;sys.path.insert(0,sys.argv[1]);import render_part2 as R,portfolio2_scenes as s,style as S\nfor i,t in ((0,3.),(2,5.),(7,9.3),(10,8.2),(18,9.),(23,6.1)):\n im=S.background(0);s.SCENES[s.LINES[i]['scene']](im,t,16.);print(hashlib.md5(im.tobytes()).hexdigest())"
    out = [subprocess.Popen([sys.executable, "-c", code, str(D)], stdout=subprocess.PIPE, env={**os.environ, "SLOW": s}) for s in "01"]
    a, b = [p.communicate()[0].split() for p in out]
    assert len(a) == 6 and a == b, "fast.py changes the picture"


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part2", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part2_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 420 < sum(DURS) < 470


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
