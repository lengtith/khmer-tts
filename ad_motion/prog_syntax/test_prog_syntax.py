"""Plain-assert tests for the Programming syntax lesson.   cd ad_motion && ../.venv/bin/python prog_intro/test_prog_intro.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640


def _canvas(vert):
    import render_prog_syntax as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(18)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import ps_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, ps_scenes as sc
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
    import style as S, ps_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified():
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert len(rows) >= 2   # uno.png + sim/blink.mp4
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name


def test_blink_code_is_the_arduino_blink():
    """Pin 13, OUTPUT, HIGH/LOW, 1000 ms; every statement ends with ';', function lines do not."""
    import ps_scenes as sc
    code = "\n".join(sc.BLINK)
    for s in ("void setup() {", "pinMode(13, OUTPUT);", "void loop() {", "digitalWrite(13, HIGH);",
              "delay(1000);", "digitalWrite(13, LOW);"):
        assert s in code, s
    for ln in sc.BLINK:
        t = ln.split("//")[0].strip()
        if t and t not in ("}",) and not t.endswith("{"):
            assert t.endswith(";"), ln
    assert all(ln == ln.rstrip() for ln in sc.BLINK)
    assert all((len(ln) - len(ln.lstrip())) % 2 == 0 for ln in sc.BLINK)   # 2-space indents


def test_led_sync_matches_the_clip():
    """Measured in assets/sim/blink.mp4: LED on at start, off 1.1, on 2.0, off 3.1, on 4.0 ... (period 2 s)."""
    import ps_scenes as sc
    for t, on in [(0.5, True), (1.5, False), (2.5, True), (3.5, False), (6.3, True), (7.6, False)]:
        assert sc.led_on(t) == on, t


def test_flow_step_follows_the_led():
    """Active flowchart box: HIGH / wait while the LED is on, LOW / wait while it is off."""
    import ps_scenes as sc
    names = [en for _, en in sc.FLOW_BLINK]
    for t in (0.5, 2.6, 4.7, 6.2):
        assert names[sc.flow_step(t)] in ("pin 13 HIGH", "wait 1 s") and sc.led_on(t)
    for t in (1.5, 3.6, 5.8):
        assert names[sc.flow_step(t)] in ("pin 13 LOW", "wait 1 s") and not sc.led_on(t)


def test_error_text_matches_the_missing_semicolon():
    import ps_scenes as sc
    assert sc.ERR_LINE == "delay(1000) digitalWrite(13, LOW);"
    assert "expected ';' before 'digitalWrite'" in sc.ERR_MSG


def test_math_example():
    import ps_scenes as sc
    assert sc.MATH == "delay(2 * (100 + 400));" and eval(sc.MATH[5:-1]) == 1000


def test_end_card_uses_tech_contact():
    import ps_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_prog_syntax as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Programming_Syntax_Video/Programming_Syntax_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Programming_Syntax_Video/Programming_Syntax_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/prog_syntax/vo")


def test_lab_theme_applied_with_groups():
    import render_prog_syntax as RC, style as S, lab_theme as T, ps_scenes as sc
    assert S.background is T.background and RC.R.GROUP_OF is sc.GROUP_OF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import ps_scenes as sc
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
