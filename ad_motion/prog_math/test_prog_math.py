"""Plain-assert tests for the Programming math lesson.   cd ad_motion && ../.venv/bin/python prog_intro/test_prog_intro.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640


def _canvas(vert):
    import render_prog_math as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(15)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import pm_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, pm_scenes as sc
    _canvas(vert)
    for l in LINES:
        for lt in lts:
            img = S.background(0)
            sc.SCENES[l["scene"]](img, lt, 6.0)
            yield l["scene"], lt, img


def test_every_scene_both_canvases_opaque():
    import numpy as np
    try:
        for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
            for name, lt, img in _each_scene(vert, (0.0, 1.5, 4.5)):
                assert img.size == size, (name, img.size)
                assert np.asarray(img)[..., 3].min() == 255, (vert, name, lt)
    finally:
        _canvas(False)


def test_content_in_safe_area_and_above_subtitles():
    import numpy as np
    import style as S, lab_theme as T
    try:
        for vert in (False, True):
            _canvas(vert)
            base = np.asarray(S.background(0).convert("RGB")).astype(int)
            y_sub = T.sub_band()[0]
            for name, lt, img in _each_scene(vert, (1.5, 5.0)):
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.max() < y_sub, (vert, name, lt, rows.max())
                    if vert:
                        assert rows.min() >= SAFE_TOP - 30, (name, lt, rows.min())
    finally:
        _canvas(False)


def test_glyphs():
    import style as S, pm_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified():
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert len(rows) >= 2   # uno.png + sim/math.mp4
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name


def _c(expr):
    """Evaluate like C on ints: / truncates toward zero, % keeps the dividend's sign; floats if a '.' appears."""
    import re
    py = re.sub(r"(\d+(?:\.\d+)?)", r"\1", expr)
    if "." in expr:
        return eval(py)
    class I(int):
        def __truediv__(s, o): return I(int(int(s) / int(o)))
        def __mod__(s, o): return I(int(s) - int(int(s) / int(o)) * int(o))
        def __mul__(s, o): return I(int(s) * int(o))
        def __add__(s, o): return I(int(s) + int(o))
        def __sub__(s, o): return I(int(s) - int(o))
    return eval(re.sub(r"(\d+)", r"I(\1)", py), {"I": I})


def test_results_on_screen_are_c_results():
    import pm_scenes as sc
    a = None
    for expr, shown, _t in sc.MATH_LINES:
        val = _c(expr.replace("a", str(a))) if "a" in expr else _c(expr)
        if isinstance(val, float):
            assert f"{val:.2f}" == shown, (expr, val, shown)
        else:
            assert str(val) == shown, (expr, val, shown)
            a = val


def test_clip_times_increase_and_sketch_matches():
    """math.mp4 (measured): lines at 3.67, 4.67 ... 10.7 s; the sketch prints MATH_LINES in order."""
    import pm_scenes as sc
    ts = [t for _e, _s, t in sc.MATH_LINES]
    assert ts == sorted(ts) and abs(ts[0] - 3.67) < 0.05 and abs(ts[-1] - 10.7) < 0.05
    ino = (D / "assets" / "sim" / "math.ino").read_text()
    for expr, _s, _t in sc.MATH_LINES:
        assert expr in ino, expr


def test_order_steps_reduce_correctly():
    import pm_scenes as sc
    vals = {_c(s.replace(" ", "")) for s in sc.ORDER_STEPS}
    assert vals == {3}, vals


def test_compound_meanings():
    import pm_scenes as sc
    for short, long in sc.COMPOUND:
        a = 10
        ns1, ns2 = {"a": a}, {"a": a}
        exec(short.replace("a++", "a += 1").replace("a--", "a -= 1").replace("/=", "//="), {}, ns1)
        exec(long.replace("/", "//"), {}, ns2)
        assert ns1["a"] == ns2["a"], (short, long)


def test_end_card_uses_tech_contact():
    import pm_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_prog_math as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Programming_Math_Video/Programming_Math_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Programming_Math_Video/Programming_Math_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/prog_math/vo")


def test_lab_theme_applied_with_groups():
    import render_prog_math as RC, style as S, lab_theme as T, pm_scenes as sc
    assert S.background is T.background and RC.R.GROUP_OF is sc.GROUP_OF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import pm_scenes as sc
    probs = []
    try:
        for vert in (False, True):
            _canvas(vert)
            for l in LINES:
                for lt in (1.0, 2.5, 4.0, 5.5):
                    T.LABELS.clear()
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    for p in T.label_problems():
                        probs.append(("9:16" if vert else "16:9", l["scene"], lt) + p)
    finally:
        _canvas(False)
    assert not probs, "\n".join(map(str, sorted(set(probs))[:40]))


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:200])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
