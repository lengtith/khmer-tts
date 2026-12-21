"""Plain-assert tests for the Programming variables lesson.   cd ad_motion && ../.venv/bin/python prog_intro/test_prog_intro.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "prog_syntax"), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640


def _canvas(vert):
    import render_prog_vars as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(18)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import pv_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, pv_scenes as sc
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
    import style as S, pv_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified():
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert len(rows) >= 3   # uno.png + sim/once.mp4 + sim/serial.mp4
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name


def test_type_facts():
    """Arduino Uno (AVR): int 2 bytes -32768..32767, float 4 bytes up to about 3.4e38, char 1 byte (256), ASCII 'A' = 65."""
    import pv_scenes as sc
    assert sc.TYPES["int"][:3] == (2, -32768, 32767) and -2 ** 15 == -32768 and 2 ** 15 - 1 == 32767
    assert sc.TYPES["float"][0] == 4 and sc.TYPES["float"][2] == 3.4e38
    assert sc.TYPES["char"][0] == 1 and 2 ** (8 * sc.TYPES["char"][0]) == 256
    assert all(ord(c) == n for c, n in sc.ASCII)
    assert float(sc.SCI) == 1.602e-19


def test_variable_names():
    import pv_scenes as sc
    for name, ok in sc.NAMES:
        assert sc.valid_name(name) == ok, name
    assert ("my LED", False) in sc.NAMES and ("char", False) in sc.NAMES


def test_code_listings():
    """Sketches on screen are the ones that ran in Tinkercad (assets/sim/*.ino)."""
    import pv_scenes as sc
    once = (D / "assets" / "sim" / "once.ino").read_text().split()
    assert "".join(sc.VAR_BLINK).split() == once or [w for l in sc.VAR_BLINK for w in l.split()] == once
    ser = (D / "assets" / "sim" / "serial.ino").read_text().split()
    assert [w for l in sc.SERIAL for w in l.split()] == ser


def test_once_clip_sync():
    """once.mp4 (measured): L LED on 2.43 s .. 3.53 s, dark before and after."""
    import pv_scenes as sc
    for t, on in [(1.0, False), (2.6, True), (3.4, True), (3.7, False), (7.5, False)]:
        assert sc.once_led(t) == on, t


def test_serial_lines():
    """serial.mp4 (measured): first 42g at ~0.9 s, then one more each second, panel full at 7 lines."""
    import pv_scenes as sc
    assert sc.serial_lines(0.5) == 0 and sc.serial_lines(1.2) == 1 and sc.serial_lines(3.2) == 3
    assert sc.serial_lines(30) == 7


def test_end_card_uses_tech_contact():
    import pv_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_prog_vars as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Programming_Variables_Video/Programming_Variables_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Programming_Variables_Video/Programming_Variables_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/prog_vars/vo")


def test_lab_theme_applied_with_groups():
    import render_prog_vars as RC, style as S, lab_theme as T, pv_scenes as sc
    assert S.background is T.background and RC.R.GROUP_OF is sc.GROUP_OF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import pv_scenes as sc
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
