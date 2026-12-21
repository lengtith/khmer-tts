"""Plain-assert tests for the Arduino UNO lesson.   cd ad_motion && ../.venv/bin/python arduino_uno/test_arduino_uno.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons
FACTS = ["ATmega328P", "8-bit", "16 MHz", "Flash 32 KB", "SRAM 2 KB", "EEPROM 1 KB"]


def _canvas(vert):
    import render_arduino_uno as RA
    RA.set_vertical(vert)


def dur_of(l):
    import au_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["scene"] == "end" else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(28)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z]", l["vo"]), l["id"]
        assert "រេស៊ីស្តង់" not in l["vo"] or l["scene"] != "example", "resistor = រេស៊ីស្ទ័រ"
    assert max(by.values()) <= 400, by


def test_resistor_term():
    ex = next(l for l in LINES if l["scene"] == "example")
    assert "រេស៊ីស្ទ័រ" in ex["vo"]


def test_all_scenes_exist_and_cues_found():
    import au_scenes as sc, inspect
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    src = inspect.getsource(sc)
    for scene, phrase in re.findall(r'cue\("(\w+)", "([^"]+)"', src):
        assert phrase in sc.VO[scene], (scene, phrase)
    for table, scene in ((sc.HOOK, "hook"), (sc.PURPOSE, "board"), (sc.SENS, "sensors"), (sc.APPS, "apps"),
                         (sc.END_CHIPS, "end")):
        for row in table:
            assert row[-1] in sc.VO[scene], (scene, row[-1])
    for row in sc.SPECS:
        assert row[3] in sc.VO["specs"], row


def test_specs_are_uno_r3_facts():
    import au_scenes as sc
    shown = [r[0] for r in sc.SPECS]
    for f in FACTS[1:]:
        assert f in shown, f
    assert sc.PWM == [3, 5, 6, 9, 10, 11] and len(sc.DPIN) == 14 and len(sc.APIN) == 6


def test_every_scene_both_canvases_opaque():
    import numpy as np
    import style as S, au_scenes as sc
    for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
        _canvas(vert)
        try:
            for l in LINES:
                d = dur_of(l)
                for f in (0.0, 0.4, 0.97):
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, d * f, d)
                    assert img.size == size, (l["scene"], img.size)
                    assert np.asarray(img)[..., 3].min() == 255, (vert, l["scene"])
        finally:
            _canvas(False)


def test_vertical_safe_area():
    import numpy as np
    import style as S, au_scenes as sc
    _canvas(True)
    try:
        base = np.asarray(S.background(0).convert("RGB")).astype(int)
        for l in LINES:
            d = dur_of(l)
            for f in (0.5, 0.95):
                img = S.background(0)
                sc.SCENES[l["scene"]](img, d * f, d)
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.min() >= SAFE_TOP - 30 and rows.max() <= SAFE_BOTTOM, (l["scene"], f, rows.min(), rows.max())
    finally:
        _canvas(False)


def test_glyphs():
    import style as S, au_scenes as sc
    texts = [kh for l in LINES for kh, en in l["keywords"]] + [s for t in (sc.HOOK, sc.PURPOSE, sc.SENS, sc.APPS, sc.END_CHIPS, sc.IPO)
                                                             for row in t for s in row[:2]]
    texts += [s for h in sc.HELPERS for s in h[1:]] + [s for r in sc.SPECS for s in r[:3]]
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, au_scenes as sc
    probs = []
    try:
        for vert in (False, True):
            _canvas(vert)
            for l in LINES:
                d = dur_of(l)
                for f in (0.3, 0.6, 0.8, 0.97):
                    T.LABELS.clear()
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, d * f, d)
                    for p in T.label_problems():
                        probs.append(("9:16" if vert else "16:9", l["scene"], f) + p)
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
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:1500])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
