"""Plain-assert tests for the Portfolio project, part 5.   cd ad_motion && ../.venv/bin/python css/project_Demo/part5/test_part5.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part5 as R  # noqa: E402
import portfolio5_scenes as sc, style as S  # noqa: E402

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
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(10)]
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
    sc.s00(img, 0.0, 15.0)
    assert {"Responsive About Section", "គម្រោង Portfolio · Part 5"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.shot("desktop", "after", 1044, 585, sc.last("desktop", "after", 1044, 585)).convert("RGB").getpixel((300, 300))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((63 + 300, 412 + 300)), want)) < 30


def test_code_on_screen():
    """The code is the project's own @media block; the numbers are the lines of styles.css at the end of this video."""
    now = sc.M.NOW.splitlines()
    for hero in (True, False):
        rows, nums = sc.media(3, hero=hero)
        for r, n in zip(rows, nums):
            s = "".join(t for _, t, _ in r).rstrip()
            assert now[n - 1].startswith(s.replace(" ... }", "")), (n, s)
        assert nums[-1] == len(now)
    file = (sc.M.SITE / "styles.css").read_text(encoding="utf-8")
    assert sc.M.NEW in file and sc.M.OLD in file and sc.M.BASE in file
    assert "60px 5%" in sc.VO["03"]["screen"] and "min-width: 100%" in sc.VO["06"]["screen"]


def test_steps_match_the_voice():
    """What the voice and the labels say about the pictures is true."""
    b = sc.boxes()
    w = lambda s, q: b[s][q][2] - b[s][q][0]
    assert round(w("tablet_before", "img")) == 168 and w("mobile_before", "img") == 0
    for v in ("tablet", "mobile"):
        assert b[f"{v}_before"]["right"][0] >= b[f"{v}_before"]["img"][2]                   # side by side
        a = b[f"{v}_after"]
        assert a["img"][3] < a["h4"][1] < a["p"][1] < a["card1"][1] < a["card2"][1] < a["card3"][1]
        assert abs(w(f"{v}_after", "card1") - w(f"{v}_after", "info")) < 1                   # a card is as wide as its row
    assert round(b["tablet_text"]["right"][1] - b["tablet_stack"]["right"][1]) == 40         # gap 80 -> 40
    assert b["mobile_stack"]["info"][2] > 390                                               # the cards do not fit
    assert b["mobile_wrap"]["card3"][1] > b["mobile_wrap"]["card1"][3]                       # the third card goes down
    assert b["desktop_after"] == b["desktop_before"]


def test_fast_drawing_is_the_same():
    """fast.py must not change a frame."""
    import subprocess
    code = "import sys,hashlib;sys.path.insert(0,sys.argv[1]);import render_part5 as R,portfolio5_scenes as s,style as S\nfor i,t in ((0,3.),(2,9.),(4,12.3),(5,11.2),(6,12.),(7,6.1)):\n im=S.background(0);s.SCENES[s.LINES[i]['scene']](im,t,18.);print(hashlib.md5(im.tobytes()).hexdigest())"
    out = [subprocess.Popen([sys.executable, "-c", code, str(D)], stdout=subprocess.PIPE, env={**os.environ, "SLOW": s}) for s in "01"]
    a, b = [p.communicate()[0].split() for p in out]
    assert len(a) == 6 and a == b, "fast.py changes the picture"


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part5", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part5_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 160 < sum(DURS) < 185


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
