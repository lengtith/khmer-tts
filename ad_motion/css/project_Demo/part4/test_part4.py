"""Plain-assert tests for the Portfolio project, part 4.   cd ad_motion && ../.venv/bin/python css/project_Demo/part4/test_part4.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2])]
import numpy as np  # noqa: E402
import render_part4 as R  # noqa: E402
import portfolio4_scenes as sc, style as S  # noqa: E402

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
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(23)]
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
    sc.s00(img, 0.0, 9.0)
    assert {"Build the About Section", "គម្រោង Portfolio · Part 4", "Part 4: About Section"} <= {s for s, _, k in sc.NOTES if k >= 1}
    want = sc.whole(984, 547).convert("RGB").getpixel((300, 250))
    assert max(abs(a - b) for a, b in zip(img.convert("RGB").getpixel((873 + 300, 462 + 250)), want)) < 30


def test_css_on_screen():
    """The CSS is the project's own, with the line numbers of styles.css."""
    file = (sc.M.SITE / "styles.css").read_text(encoding="utf-8").splitlines()
    for r in range(13):
        rows, nums = sc.css(sc.above(r), (r, sc.FINAL[r]))
        mine = ["".join(t for _, t, _ in q).strip() for q in rows]
        assert mine == [file[n - 1].strip() for n in nums], (r, mine)
    rows, nums = sc.css(*[x for r in range(13) for x in ([1] if r == sc.INFO else []) + [(r, "fold")]])
    assert [file[n - 1].split(" {")[0] for n in nums] == list(sc.M.SEL)


def test_html_on_screen():
    """Line numbers and texts of index.html."""
    file = (sc.M.SITE / "index.html").read_text(encoding="utf-8").splitlines()
    rows, nums = sc.text_rows(True)
    show = ["".join(t for _, t, _ in q).strip() for q in rows]
    for s, n in zip(show, nums):
        assert file[n - 1].strip().startswith(s.split("I am")[0].split(" ... ")[0]), (n, s)
    assert file[sc.M.HTML0 - 1].strip() == "<!-- about section -->" and file[sc.M.HTML0 + 14].strip() == '<div class="card-info">'
    text = " ".join(file)
    for h, p in sc.WORDS:
        assert f"<h4>{h}</h4>" in text and f"<p>{p}</p>" in text


def test_steps_match_the_voice():
    """What the voice says about the pictures is true."""
    b = sc.boxes()
    w = lambda s, q, v="desktop": b[f"{v}_{s}"][q][2] - b[f"{v}_{s}"][q][0]
    assert b["panel_green"]["right"][1] == b["panel_green"]["left"][3]                 # one above the other
    assert b["panel_flex3"]["right"][0] - b["panel_flex3"]["left"][2] == 80
    assert w("wide2", "right") > w("wide2", "left") == 500                             # the content is bigger
    assert w("img", "img") > w("img", "left")                                          # the image is bigger than its box
    assert b["desktop_glass8"]["card1"][1] - b["desktop_hov1"]["card1"][1] == 10
    assert len({round(w("glass8", f"card{i}")) for i in (1, 2, 3)}) == 1


def test_fast_drawing_is_the_same():
    """fast.py must not change a frame."""
    import subprocess
    code = "import sys,hashlib;sys.path.insert(0,sys.argv[1]);import render_part4 as R,portfolio4_scenes as s,style as S\nfor i,t in ((0,3.),(4,9.),(9,12.3),(16,11.2),(17,12.),(21,6.1)):\n im=S.background(0);s.SCENES[s.LINES[i]['scene']](im,t,18.);print(hashlib.md5(im.tobytes()).hexdigest())"
    out = [subprocess.Popen([sys.executable, "-c", code, str(D)], stdout=subprocess.PIPE, env={**os.environ, "SLOW": s}) for s in "01"]
    a, b = [p.communicate()[0].split() for p in out]
    assert len(a) == 6 and a == b, "fast.py changes the picture"


def test_outputs():
    import clean_theme as T
    assert R.R.VO_DIR.parts[-5:] == ("maly1", "css", "project_demo", "part4", "vo") and R.R.XF == T.XF
    assert R.out_path(False).name == "Portfolio_Part4_KH.mp4"
    assert not [l["id"] for l in LINES if not (R.R.VO_DIR / f"{l['id']}.wav").exists()]
    assert 385 < sum(DURS) < 415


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
