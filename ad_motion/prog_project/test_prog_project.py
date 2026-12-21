"""Plain-assert tests for prog_project.   cd ad_motion && ../.venv/bin/python prog_project/test_prog_project.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "prog_fn"), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"),
                str(D.parent / "prog_math"), str(D.parent / "prog_if"), str(D.parent / "prog_loops"),
                str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP = 150


def _canvas(vert):
    import render_prog_project as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(12)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import pp_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, pp_scenes as sc
    _canvas(vert)
    for l in LINES:
        for lt in lts:
            img = S.background(0)
            sc.SCENES[l["scene"]](img, lt, 7.0)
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
    import style as S, pp_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified():
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert rows
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name


def test_code_panels_come_from_the_sketch():
    import pp_scenes as sc
    ino = (D / "assets" / "sim" / "pattern.ino").read_text()
    assert sc.SETUP[0] == "int mode = 1;" and sc.SETUP[-1] == "}"
    assert sc.LOOP_IF[0] == "void loop()" and sc.LOOP_IF[-2].strip().startswith("Serial.print(\"Mode 2")
    assert sc.CHASE[0] == "void chase()" and sc.CHASE[-1] == "}"
    assert sc.BLINK[0] == "void blinkAll(int times)" and sc.BLINK[-1] == "}"
    assert sc.REPORT[0].strip() == "Serial.println(blinks);" and sc.REPORT[-1].strip() == "delay(1000);"
    for rows in (sc.SETUP, sc.LOOP_IF, sc.CHASE, sc.BLINK, sc.REPORT):
        for r in rows:
            assert r in ino


def test_report_model_matches_sketch_and_clip():
    import pp_scenes as sc
    ino = (D / "assets" / "sim" / "pattern.ino").read_text()
    assert sc.report_line(1) == "Mode 1: chase x3, total blinks: 9"
    assert sc.report_line(2) == "Mode 2: blinkAll x2, total blinks: 6"
    for m in (1, 2):
        assert sc.report_line(m).rsplit(" ", 1)[0] + " " in ino
    assert sc.serial_lines(4.0) == [] and sc.serial_lines(7.0) == [sc.report_line(1), sc.report_line(2)]


def test_chase_and_blink_models():
    import pp_scenes as sc
    assert [sc.chase_on(t) for t in (0.1, 0.4, 0.8, 1.2, 1.5)] == [0, 1, 2, None, 0]
    assert sc.blink_on(0.1) and not sc.blink_on(0.5)


def test_end_card_uses_tech_contact():
    import pp_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_prog_project as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/LED_Pattern_Player_Video/LED_Pattern_Player_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/LED_Pattern_Player_Video/LED_Pattern_Player_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/prog_project/vo")


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T
    import pp_scenes as sc
    probs = []
    try:
        for vert in (False, True):
            _canvas(vert)
            for l in LINES:
                for lt in (1.0, 2.5, 4.0, 5.5, 6.8):
                    T.LABELS.clear()
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 7.0)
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
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:600])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
