"""Plain-assert tests for the Portfolio project, part 7.   cd ad_motion && ../.venv/bin/python css/project_Demo/part7/test_part7.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part7 as R  # noqa: E402
import portfolio7_scenes as sc, style as S  # noqa: E402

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
    """No fade-in from black: the title and both pages are complete on frame 0."""
    sc.NOTES.clear()
    img = S.background(0)
    sc.s00(img, 0.0, 17.0)
    assert {"Build the Footer Section", "គម្រោង Portfolio · Part 7", "Part 7: Footer Section"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.shot("copy2", 984, 547, *sc.NEXT).convert("RGB").getpixel((492, 300))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((873 + 492, 465 + 300)), want)) < 30


def test_css_on_screen():
    """The CSS is the project's own, with the line numbers of styles.css."""
    file = (sc.M.SITE / "styles.css").read_text(encoding="utf-8").splitlines()
    assert file[sc.M.LINE0 - 1].strip() == "/* footer section */"
    for r in range(7):
        rows, nums = sc.css(sc.above(r), (r, sc.FINAL[r]))
        mine = ["".join(t for _, t, _ in q).strip() for q in rows]
        assert mine == [file[n - 1].strip() for n in nums], (r, mine)
    rows, nums = sc.css(*[(r, "fold") for r in range(7)])
    assert [file[n - 1].split(" {")[0] for n in nums] == list(sc.M.SEL)
    assert len(sc.M.HOV0) == len(sc.FINAL[sc.HOV]) - 1          # only the transform comes later


def test_html_on_screen():
    """The finished code of scene 05 is index.html, line by line."""
    file = (sc.M.SITE / "index.html").read_text(encoding="utf-8").splitlines()
    rows, nums = sc.footer(3, 3, True, (True,) * 3)
    for q, n in zip(rows, nums):
        mine = "".join(t for _, t, _ in q).strip()
        assert file[n - 1].strip() == mine or file[n - 1].strip().startswith(mine.split(" ... ")[0]) and "..." in mine, (n, mine)
    assert file[6].strip().startswith('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/7.0.1/css/all.min.css"')


def test_steps_match_the_voice():
    """What the voice says about the pictures is true."""
    b = sc.boxes()
    w = lambda s, q: b[s][q][2] - b[s][q][0]
    assert b["foot1"]["p"][0] == 0 and abs(b["foot2"]["p"][0] + b["foot2"]["p"][2] - 1040) < 1      # left, then centred
    assert abs(b["foot3"]["logo"][1] - b["foot3"]["foot"][1] - 60) < 3
    assert [round(w("link11", f"a{i}")) for i in (1, 2, 3)] == [45] * 3
    assert abs(b["soc3"]["a2"][0] - b["soc3"]["a1"][2] - 15) < 0.1
    assert all(abs(b["on1"][f"a{i}"][1] - b[f"lift{i}"][f"a{i}"][1] - 5) < 0.1 for i in (1, 2, 3))
    assert all(v[3] <= 0.5 for s in b if s != "full" for v in b[s].values() if v)                     # the page ends at the window


def test_fast_drawing_is_the_same():
    """fast.py must not change a frame."""
    import subprocess
    code = "import sys,hashlib;sys.path.insert(0,sys.argv[1]);import render_part7 as R,portfolio7_scenes as s,style as S\nfor i,t in ((0,3.),(2,9.),(3,10.),(9,11.2),(12,12.),(13,14.)):\n im=S.background(0);s.SCENES[s.LINES[i]['scene']](im,t,18.);print(hashlib.md5(im.tobytes()).hexdigest())"
    out = [subprocess.Popen([sys.executable, "-c", code, str(D)], stdout=subprocess.PIPE, env={**os.environ, "SLOW": s}) for s in "01"]
    a, b = [p.communicate()[0].split() for p in out]
    assert len(a) == 6 and a == b, "fast.py changes the picture"


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part7", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part7_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 270 < sum(DURS) < 300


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
