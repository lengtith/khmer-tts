"""Plain-assert tests for the prog_fn.   cd ad_motion && ../.venv/bin/python prog_intro/test_prog_intro.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"), str(D.parent / "prog_math"), str(D.parent / "prog_if"), str(D.parent / "prog_loops"), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640


def _canvas(vert):
    import render_prog_fn as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(16)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import pfn_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, pfn_scenes as sc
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
    import style as S, pfn_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified():
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert len(rows) >= 2   # uno.png + the Serial Monitor clip
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name


def test_is_even_matches_c():
    import pfn_scenes as sc
    for n in range(-5, 20):
        assert sc.is_even(n) == (1 if n % 2 == 0 else 0)


def test_monitor_model_matches_clip_timing():
    import pfn_scenes as sc
    assert sc.monitor_lines("fn", 1.0) == []
    assert sc.monitor_lines("fn", 2.6) == ["0: even", "1: odd"]
    assert sc.monitor_lines("hi", 1.2) == ["hi", "0: even"]


def test_sketches_match_the_code_on_screen():
    import pfn_scenes as sc
    fn = (D / "assets" / "sim" / "fn.ino").read_text()
    hi = (D / "assets" / "sim" / "hi.ino").read_text()
    for row in sc.LOOP + sc.BODY_FULL:
        assert row.strip() in fn, row
    for row in sc.SAYHI:
        assert row.strip() in hi, row
    assert "sayHi" not in fn


def test_monitor_never_blank():
    import pfn_scenes as sc
    for name in sc.CLIPS:
        assert sc.monitor_lines(name, sc.FIRST_LINE[name] + 0.05)


def test_template_and_many_param_spans():
    import pfn_scenes as sc
    got = [sc.TEMPLATE[r][c0:c1] for r, c0, c1, *_ in sc.TEMPLATE_PARTS]
    assert got == ["returnType", "name", "type param", "// body", "return value;"], got
    assert all(p in sc.MANY_HDR for p, _a, _c in sc.MANY_PAIRS)
    assert all(a in sc.MANY_CALL for _p, a, _c in sc.MANY_PAIRS)


def test_end_card_uses_tech_contact():
    import pfn_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_prog_fn as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Programming_Functions_Video/Programming_Functions_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Programming_Functions_Video/Programming_Functions_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/prog_fn/vo")


def test_lab_theme_applied_with_groups():
    import render_prog_fn as RC, style as S, lab_theme as T, pfn_scenes as sc
    assert S.background is T.background and RC.R.GROUP_OF is sc.GROUP_OF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import pfn_scenes as sc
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
