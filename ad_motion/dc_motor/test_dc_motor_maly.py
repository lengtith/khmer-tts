"""Plain-assert tests for the DC Motor 6V lesson (16:9 only).   cd ad_motion && ../.venv/bin/python dc_motor/test_dc_motor.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())


def _canvas():
    import render_dc_motor as RD
    RD.set_vertical(False)


def dur_of(l):
    import dc_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["scene"] == "end" else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(len(LINES))]
    by, n = {}, {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        n[l["chunk"]] = n.get(l["chunk"], 0) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]), ("Latin/digits in VO", l["id"])
        assert "ធន់" not in l["vo"], l["id"]
    assert max(by.values()) <= 400, by
    assert max(n.values()) <= 2, n
    assert [l["chunk"] for l in LINES] == sorted(l["chunk"] for l in LINES)


def test_voice_covers_the_brief():
    """Every brief scene's sentences are in the voice (only spellings changed): compare Khmer-only words."""
    vo = " ".join(l["vo"] for l in LINES)
    kh = lambda s: re.findall(r"[ក-៓៝]+", s)
    words = set(kh(vo))
    for sc in BRIEF["script_scenes"]:
        miss = [w for w in kh(sc["voice_over_khmer"]) if w not in words and not re.search(r"[០-៩]", w)]
        assert not miss, (sc["scene_number"], miss)


# the ONLY voice changes from the user's text (see CHANGES.md): Latin -> Khmer spelling, digits -> words
SUBS = [("Direct Current Motor", "ដាយរ៉េក ខើរ៉ិន ម៉ូទ័រ"), ("Brushed DC Motor", "ប្រ៊ាស ឌីស៊ី ម៉ូទ័រ"), ("DC Motor", "ឌីស៊ី ម៉ូទ័រ"),
        ("Stator", "ស្តាទ័រ"), ("Rotor", "រ៉ូទ័រ"), ("Brushes", "ប្រ៊ាស"), ("Commutator", "កុំមុយតាទ័រ"), ("Shaft", "ស្ហាហ្វ"),
        ("Torque", "ថក"), ("Arduino", "អាឌុយណូ"), ("GPIO Pin", "ជីភីអាយអូ ព្រិន"), ("Motor Driver", "ម៉ូទ័រ ដ្រាយវ័រ"),
        ("PWM", "ភីដាប់បលយូអឹម"), ("Pulse Width Modulation", "ផលស៍ វីដ ម៉ូឌុយឡេសិន"), ("H-Bridge", "អេច ប្រ៊ីជ"),
        ("Microcontroller", "មីក្រូកុងត្រូល័រ"),
        ("Seksaa Tech Academy — Right Start, Right Future", "សិក្សាថិច អាខាដឺមី រ៉ាយ ស្តាត រ៉ាយ ហ្វ្យូចឺ"),
        ("១.៥", "មួយក្បៀសប្រាំ"), ("៤.៥", "បួនក្បៀសប្រាំ"), ("០.៥", "សូន្យក្បៀសប្រាំ"), ("៦", "ប្រាំមួយ"), ("៣", "បី")]
FIRST = {"hook": 1, "what": 2, "parts": 3, "principle": 4, "rated": 5, "v_low": 6, "polarity": 7, "no_load": 8, "power": 9,
         "arduino": 10, "safety1": 11, "summary": 12}


def test_voice_is_the_users_text():
    """Lines of each brief scene, joined, = the user's voice_over_khmer after SUBS (whitespace ignored)."""
    norm = lambda s: re.sub(r"\s+", "", s)
    groups, cur = {}, None
    for l in LINES:
        cur = FIRST.get(l["scene"], cur)
        groups.setdefault(cur, []).append(l["vo"])
    for sc in BRIEF["script_scenes"]:
        t = sc["voice_over_khmer"]
        for a, b in SUBS:
            t = t.replace(a, b)
        assert norm(t) == norm("".join(groups[sc["scene_number"]])), sc["scene_number"]


def test_all_scenes_exist_and_cues_found():
    import dc_scenes as sc, inspect
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    assert set(sc.SCENES) == {l["scene"] for l in LINES}
    src = inspect.getsource(sc)
    cues = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(cues) > 60
    for scene, phrase in cues:
        assert phrase in sc.VO[scene], (scene, phrase)
    for table, scene in ((sc.USES, "uses"), (sc.TRIO, "no_load"), (sc.RECAP, "summary"), (sc.END_CHIPS, "end")):
        for row in table:
            assert row[2] in sc.VO[scene], (scene, row[2])
    for txt, _, ph in sc.V4:
        assert ph is None or ph in sc.VO["v_up"], ph


def test_facts():
    import dc_scenes as sc
    assert 4 * 1.5 == 6 and 6 * 0.5 == 3
    assert [p[2] for p in sc.PARTS] == ["Stator", "Rotor", "Copper Winding", "Brushes", "Commutator", "Shaft"]
    # force direction: B points N(left) -> S(right); current out of page on the left -> F = I L x B points up
    import numpy as np
    F = np.cross([0, 0, 1], [1, 0, 0])          # math axes, y up
    assert F[1] > 0


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, dc_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_is_a_full_shot():
    """No fade-in from black (user rule 2026-12-16): frame 0 already shows the hook picture."""
    import numpy as np
    import style as S, dc_scenes as sc
    _canvas()
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    assert np.asarray(img.convert("L")).mean() > 60


def test_glyphs():
    import style as S, dc_scenes as sc
    texts = [s for l in LINES for kw in l["keywords"] for s in kw]
    texts += [s for t in (sc.USES, sc.TRIO, sc.END_CHIPS) for row in t for s in row[:2]]
    texts += [s for p in sc.PARTS for s in p[1:]] + [s for r in sc.SAFETY for s in r[2:]] + [r[0] for r in sc.RECAP]
    texts += sc.end_lines()
    for s in texts:
        assert not S.missing_glyphs(s), (s, S.missing_glyphs(s))


def test_tile_texts_fit():
    """Safety tile / parts list text stays inside its box."""
    import style as S, dc_scenes as sc
    for _, _, kh, en in sc.SAFETY:
        assert S.text_w(kh, S.font(34)) <= 430, kh
        for ln in en.replace(" (", "\n(").split("\n"):
            assert S.text_w(ln, S.font(22, "Medium")) <= 430, ln
    for i, (_, kh, en) in enumerate(sc.PARTS):
        assert S.text_w(f"{i + 1}. {kh}", S.font(32)) <= 400, kh


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, dc_scenes as sc
    probs = []
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.3, 0.6, 0.8, 0.97):
            T.LABELS.clear()
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            for p in T.label_problems():
                probs.append((l["id"], l["scene"], f) + p)
    assert not probs, "\n".join(map(str, sorted(set(probs))[:60]))


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:3000])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
