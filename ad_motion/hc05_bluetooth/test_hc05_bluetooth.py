"""Plain-assert tests for the HC-05 lesson (16:9 only).   cd ad_motion && ../.venv/bin/python hc05_bluetooth/test_hc05_bluetooth.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())


def _canvas():
    import render_hc05_bluetooth as RH
    RH.set_vertical(False)


def dur_of(l):
    import hc05_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["scene"] == "end" else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(len(LINES))]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9]", l["vo"]), l["id"]
        assert not re.search(r"[០-៩]", l["vo"]), ("digits must be words", l["id"])
        assert "រេស៊ីស្តង់" not in l["vo"] and "ធន់" not in l["vo"], ("resistor = រេស៊ីស្ទ័រ", l["id"])
        for kh, en in l["keywords"]:
            assert kh in l["vo"], (l["id"], kh)
    assert max(by.values()) <= 400, by
    assert sorted(set(by)) == list(range(len(by)))
    assert len({l["scene"] for l in LINES}) == len(LINES), "one scene per line"


def test_covers_every_user_scene():
    assert {l["user_scene"] for l in LINES} == {s["scene_number"] for s in BRIEF["script_scenes"]}


def test_all_scenes_exist_and_cues_found():
    import hc05_scenes as sc, inspect
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    src = inspect.getsource(sc)
    found = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(found) > 60, len(found)
    for scene, phrase in found:
        assert phrase in sc.VO[scene], (scene, phrase)
    for name, (kh, en, ph) in sc.PIN_INFO.items():
        assert ph in sc.VO["pins_data"] or ph in sc.VO["pins_ctrl"], name
    for table, scene in ((sc.DEVICES, "bt_devices"), (sc.SUMMARY, "summary")):
        for row in table:
            assert row[-1] in sc.VO[scene], (scene, row[-1])
    for ph, _ in sc.AT_HL:
        assert ph in sc.VO["modes"], ph
    for ph in ("មូលដ្ឋានគ្រឹះ", "សិក្សាថិច"):
        assert ph in sc.VO["end"], ph


def test_facts():
    import hc05_scenes as sc
    ex = BRIEF["arduino_example"]
    assert sc.CODE == ex["code_lines"], "code panel = the brief's sketch, verbatim"
    assert "SoftwareSerial bluetooth(10, 11);" in sc.CODE          # RX = D10 (from HC-05 TXD), TX = D11 (to divider)
    assert sc.F_BITS == [(ord("F") >> i) & 1 for i in range(8)], "'F' sent LSB first"
    vd = [s for s in BRIEF["script_scenes"] if s["scene_number"] == 9][0]["voltage_divider"]
    assert (vd["R1_ohms"], vd["R2_ohms"]) == (1000, 2000)
    assert abs(5 * 2000 / 3000 - 3.333) < 0.01
    assert sc.HPINS == ["EN", "VCC", "GND", "TXD", "RXD", "STATE"] and len(sc.PIN_Y) == 6


def test_every_scene_opaque_and_frame0_full():
    import numpy as np
    import style as S, hc05_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]
    # frame 0 of the video is a full shot (no fade-in from black): phone + car already on screen
    base = np.asarray(S.background(0).convert("RGB")).astype(int)
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    diff = (np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40).mean()
    assert diff > 0.04, diff


def test_glyphs():
    import style as S, hc05_scenes as sc
    texts = [kh for l in LINES for kh, en in l["keywords"]]
    texts += [s for t in (sc.DEVICES, sc.SUMMARY) for row in t for s in row[2:4] if isinstance(s, str)]
    texts += [s for kh, en, ph in sc.PIN_INFO.values() for s in (kh, en)] + [s for r in sc.ROLES for s in r]
    texts += [s for r in sc.CMDS for s in r] + [s for v in sc.CMD_KH.values() for s in v]
    texts += ["ម៉ូឌុលប៊្លូធូស HC-05", "ប្រុងប្រយ័ត្នកម្រិតតង់ស្យុង", "5 V → 3.3 V", "ឡូជីក ≈ 3.3 V",
              "9600 bits / second · 1 bit ≈ 104 µs", "អាឌុយណូ + ប៊្លូធូស", "ធីអិច → អាអិច", "TX → RX (crossed)",
              "Vout = 5 V × 2k / (1k + 2k) ≈ 3.3 V", "+  −", "Right Start, Right Future", "GND រួម · Common GND"]
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, hc05_scenes as sc
    _canvas()
    probs = []
    for l in LINES:
        d = dur_of(l)
        for f in (0.2, 0.4, 0.6, 0.8, 0.97):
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
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:2500])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
