"""Plain-assert tests for the L298N motor driver lesson (16:9 only).   cd ad_motion && ../.venv/bin/python l298n_driver/test_l298n_driver.py"""
import inspect, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())["additional_section"]


def _canvas():
    import render_l298n_driver as RA
    RA.set_vertical(False)


def dur_of(l):
    import l298n_scenes as sc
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
        for bad in ("ធន់", "រន្ធ", "ហ្វូតុង"):
            assert bad not in l["vo"], (l["id"], bad)
    assert max(by.values()) <= 400, by
    chunks = [l["chunk"] for l in LINES]
    assert chunks == sorted(chunks)


def test_user_text_kept():
    """Every user scene's Khmer words (outside the English terms) still appear in our VO, in order."""
    ours = " ".join(l["vo"] for l in LINES)
    for sc in BRIEF["script_scenes"]:
        for part in re.split(r"[A-Za-z0-9][A-Za-z0-9 \-]*|[០-៩]+|៖|[។?]", sc["voice_over_khmer"]):
            for w in part.split():
                if len(w) >= 4:
                    assert w in ours, (sc["scene_number"], w)


def test_all_scenes_exist_and_cues_found():
    import l298n_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    src = inspect.getsource(sc)
    for scene, phrase in re.findall(r'cue\("(\w+)", "([^"]+)"', src):
        assert phrase in sc.VO[scene], (scene, phrase)
    for kh, en, fx, ph in sc.TRIO:
        assert ph in sc.VO["intro"], ph
    for row in sc.PIN_ROWS:
        assert row[5] in sc.VO[row[4]], row
    for txt, ph in sc.WIRE_ROWS:
        assert ph in sc.VO["wiring"], ph
    for kh, en, ph, anc in sc.NOTES:
        assert ph in sc.VO["setup_notes"], ph
    assert "ទុកពេល" in sc.VO["end"] and "អាស្រ័យ" in sc.VO["end"]


def test_facts_match_brief():
    import l298n_scenes as sc
    ex = BRIEF["arduino_example"]
    assert sc.CODE == ex["code_lines"]
    w = ex["wiring"]
    assert (w["Arduino_D5"], w["Arduino_D7"], w["Arduino_D8"]) == ("ENA", "IN1", "IN2")
    assert [r[0] for r in sc.WIRE_ROWS[:3]] == ["D5 → ENA", "D7 → IN1", "D8 → IN2"]
    assert "OUT1" in sc.WIRE_ROWS[3][0] and "OUT2" in sc.WIRE_ROWS[3][0]
    tt = BRIEF["script_scenes"][4]["truth_table"]
    for row, mine in zip(tt, sc.TRUTH):
        assert (row["ENA"], row["IN1"], row["IN2"]) == mine[:3], (row, mine)
    pw = {r["duty_cycle_percent"]: r["arduino_pwm_value"] for r in BRIEF["script_scenes"][5]["pwm_examples"]}
    for pc, val, _ in sc.DUTY:
        assert pw[pc] == val and round(255 * pc / 100) == val
    # code lines the highlight points at
    assert all("pinMode" in sc.CODE[i] or "analogWrite(ENA, 0)" in sc.CODE[i] for i in sc.CODE_ACTIVE["setup"])
    assert "IN1, HIGH" in sc.CODE[12] and "IN1, LOW" in sc.CODE[20]
    assert all("180" in sc.CODE[i] for i in sc.CODE_ACTIVE["speed"])
    assert sc.HEADER_NAMES == ["ENA", "IN1", "IN2", "IN3", "IN4", "ENB"]
    # forward path: Q1 (top-left) + Q4 (bottom-right) = a diagonal pair
    assert sc.SW["Q1"][0] == sc.FWD[1][0] and sc.SW["Q4"][0] == sc.FWD[-2][0] and sc.SW["Q1"][1] < sc.SW["Q4"][1]


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, l298n_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_is_a_full_shot():
    import numpy as np
    import style as S, l298n_scenes as sc
    _canvas()
    base = np.asarray(S.background(0).convert("RGB")).astype(int)
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
    assert diff.mean() > 0.5, diff.mean()


def test_glyphs():
    import style as S, l298n_scenes as sc
    texts = [s for l in LINES for kw in l["keywords"] for s in kw]
    texts += [s for t in (sc.TRIO, sc.PIN_ROWS, sc.TRUTH, sc.NOTES) for row in t for s in row if isinstance(s, str)]
    texts += [r[0] for r in sc.WIRE_ROWS] + sc.end_lines()
    src = inspect.getsource(sc)
    texts += re.findall(r'"([^"]*[ក-៿][^"]*)"', src)
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, l298n_scenes as sc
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
