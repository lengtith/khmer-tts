"""Plain-assert tests for the Potentiometer lesson (16:9 only).   cd ad_motion && ../.venv/bin/python potentiometer/test_potentiometer.py"""
import inspect, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "l298n_driver"), str(D.parent / "arduino_uno"), str(D.parent / "lab"),
                str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())


def _canvas():
    import render_potentiometer as RA
    RA.set_vertical(False)


def dur_of(l):
    import pot_scenes as sc
    d = len(l["vo"]) / 13.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["scene"] == "end" else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(len(LINES))]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9]", l["vo"]), l["id"]
        assert not re.search(r"[០-៩]", l["vo"]), ("digits must be words", l["id"])
        for bad in ("ធន់", "ព្រិន", "ជើង"):
            assert bad not in l["vo"], (l["id"], bad)
    assert max(by.values()) <= 400, by
    chunks = [l["chunk"] for l in LINES]
    assert chunks == sorted(chunks)
    assert len({l["scene"] for l in LINES}) == len(LINES), "one scene per line (cue() maps scene -> text)"


def test_all_scenes_exist_and_cues_found():
    import pot_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    src = inspect.getsource(sc)
    for scene, phrase in re.findall(r'cue\("(\w+)", "([^"]+)"', src):
        assert phrase in sc.VO[scene], (scene, phrase)
    for table, scene in ((sc.TYPES, "types"), (sc.USES, "uses")):
        for row in table:
            assert row[2] in sc.VO[scene], row
    for row in sc.DIV_STOPS:
        assert row[0] in sc.VO["divider_v"], row
    for row in sc.WIRES:
        assert row[3] in sc.VO["wiring"], row
    for ph, _ in sc.READ_STEPS:
        assert ph in sc.VO["code_read"], ph
    for ph, _ in sc.LED_STEPS:
        assert ph in sc.VO["code_led"], ph
    for ph in ("សរុបមក", "សៀគ្វីបែងចែកតង់ស្យុង", "អាឌុយណូ អានវា", "ដើម្បីបញ្ជា"):
        assert ph in sc.VO["end"], ph


def test_code_and_facts():
    import pot_scenes as sc
    for code, ino in ((sc.READ_CODE, "pot_read.ino"), (sc.LED_CODE, "pot_led.ino")):
        assert [c.strip() for c in code] == (D / "assets" / "sim" / ino).read_text().strip().splitlines()
    for _ph, rows in sc.READ_STEPS:
        assert rows[0] < len(sc.READ_CODE)
    assert "analogRead(A0)" in sc.READ_CODE[4] and "println" in sc.READ_CODE[5] and "delay(100)" in sc.READ_CODE[6]
    assert "map(value, 0, 1023, 0, 255)" in sc.LED_CODE[6] and "analogWrite(9" in sc.LED_CODE[7]
    assert 9 in [3, 5, 6, 9, 10, 11]
    assert round(512 * 5 / 1023, 1) == 2.5
    # Tinkercad wiring the scenes describe: end 1 -> 5V, wiper -> A0, end 2 -> GND
    assert [(w[0], w[1]) for w in sc.WIRES] == [(0, "5V"), (2, "GND"), (1, "A0")]


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, pot_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_shows_the_first_shot():
    """No fade-in from black: frame 0 already shows the knob, lamp and slider of the opening shot."""
    import numpy as np
    import style as S, pot_scenes as sc
    _canvas()
    base = np.asarray(S.background(0).convert("RGB")).astype(int)
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
    assert diff.mean() > 0.03, diff.mean()
    a = np.asarray(img.convert("RGB")).astype(int)
    assert a.mean() > base.mean() + 2


def test_glyphs():
    import style as S, pot_scenes as sc
    texts = [s for l in LINES for kw in l["keywords"] for s in kw] + sc.end_lines()
    texts += re.findall(r'"([^"]*[ក-៿][^"]*)"', inspect.getsource(sc))
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, pot_scenes as sc
    _canvas()
    probs = []
    for l in LINES:
        d = dur_of(l)
        for f in (0.15, 0.3, 0.45, 0.6, 0.8, 0.97):
            T.LABELS.clear()
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            for p in T.label_problems():
                probs.append((l["scene"], f) + p)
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
