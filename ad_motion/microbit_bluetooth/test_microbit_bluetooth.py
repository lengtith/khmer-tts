"""Plain-assert tests for the micro:bit Bluetooth lesson (16:9 only).   cd ad_motion && ../.venv/bin/python microbit_bluetooth/test_microbit_bluetooth.py"""
import json, math, os, pathlib, re, subprocess, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "hc05_bluetooth"), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())


def _canvas():
    import render_microbit_bluetooth as RD
    RD.set_vertical(False)


def dur_of(l):
    import microbit_bluetooth_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["id"] == LINES[-1]["id"] else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(23)]
    assert [l["chunk"] for l in LINES] == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8, 9, 9, 10, 10, 11, 11]
    by, n = {}, {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        n[l["chunk"]] = n.get(l["chunk"], 0) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩#]", l["vo"]), ("Latin/digits in VO", l["id"])
        assert "ព្រិន" not in l["vo"], "pin = ភីន (user 2026-12-18)"
    assert max(by.values()) <= 400, by
    assert max(n.values()) <= 2, n                     # 1-2 lines per chunk (dense chunks made the voice skip)
    brief = json.loads((D / "brief.json").read_text())
    assert [l["user_scene"] for l in LINES][-1] == len(brief["script_scenes"]) == 12


def test_all_scenes_exist_and_cues_found():
    import microbit_bluetooth_scenes as sc, inspect
    assert set(sc.SCENES) == {l["scene"] for l in LINES}
    src = inspect.getsource(sc)
    cues = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    cues += [("motor", p) for p in ("ផ្ញើ អែហ្វ", "ផ្ញើ ប៊ី", "ផ្ញើ អេស")]
    cues += [("motor_pins", p) for p in ("ភី ពីរ", "ភី ប្រាំបី", "ភី ដប់ប្រាំមួយ")]
    assert len(cues) >= 50, len(cues)
    for scene, phrase in cues:
        assert phrase in sc.VO[scene], (scene, phrase)


def test_voice_dir_is_dara_and_16x9_only():
    import render_microbit_bluetooth as RD
    if not os.environ.get("VO_DIR") and not os.environ.get("VOICE"):
        assert RD.R.VO_DIR == D.parent / "voices" / "dara" / "microbit_bluetooth" / "vo", RD.R.VO_DIR
    assert RD.R.OUT.name == "Microbit_Bluetooth_KH.mp4" and RD.R.OUT.parent.name == "Microbit_Bluetooth_Video"
    r = subprocess.run([sys.executable, str(D / "render_microbit_bluetooth.py")], cwd=D.parent, capture_output=True, text=True,
                       env={**os.environ, "VERTICAL": "1", "OUT": "/dev/null/x.mp4"})
    assert r.returncode != 0 and "16:9 only" in r.stderr, r.stderr[-300:]


def test_facts_match_the_approved_code():
    """Blocks / screens drawn on screen say what microbit_example.javascript in brief.json does."""
    import microbit_bluetooth_scenes as sc
    js = "\n".join(json.loads((D / "brief.json").read_text())["microbit_example"]["javascript"])
    assert "bluetooth.startUartService()" in js and "uart service" in " ".join(sc.B_START["body"][0]["toks"])
    assert "onBluetoothConnected" in js and "IconNames.Yes" in js and sc.B_CONN["body"][0]["toks"][1] == ("icon", "Yes")
    assert "IconNames.No" in js and sc.B_DISC["body"][0]["toks"][1] == ("icon", "No")
    assert "Delimiters.Hash" in js and sc.B_RECV["toks"][1] == ("dd", "#")
    assert 'cmd == "1"' in js and "IconNames.Heart" in js and 'cmd == "0"' in js and "basic.clearScreen()" in js
    assert 'bluetooth.uartWriteString("A")' in js and ("str", "A") in sc.B_BTN["body"][0]["toks"]
    # motor: P2 = ENA (analog speed), P8 = IN1, P16 = IN2; F = drive(1, 0) + North, B = drive(0, 1) + South, S = stop + No
    assert "AnalogPin.P2" in js and "DigitalPin.P8, in1" in js and "DigitalPin.P16, in2" in js
    assert sc.PINS == [("P2", "ENA"), ("P8", "IN1"), ("P16", "IN2")]
    assert sc.DRIVE == {"F": (1, 0), "B": (0, 1), "S": None}
    assert 'cmd == "F"' in js and "drive(1, 0)" in js and "ArrowNames.North" in js
    assert 'cmd == "B"' in js and "drive(0, 1)" in js and "ArrowNames.South" in js
    assert [(c, icon) for c, icon, *_ in sc.CMDS] == [("F", "North"), ("B", "South"), ("S", "No")]
    assert sc.PAIR_OPTS[0][0].startswith("No Pairing Required")


def test_microbit_drawing():
    """LED icons are the MakeCode 5x5 images; edge connector: P8 right after pad 1, P2 = middle big pad, P16 just before 3V."""
    import microbit_bluetooth_scenes as sc
    heart = sc.grid("Heart")
    assert [sum(r) for r in heart] == [2, 5, 5, 3, 1]
    assert all(len(sc.grid(k)) == 5 and all(len(r) == 5 for r in sc.grid(k)) for k in sc.ICONS)
    e = sc.EDGE
    assert [e[i] for i in sorted(sc.BIG)] == ["0", "1", "2", "3V", "GND"]
    assert e.index("8") == e.index("1") + 1 and e.index("16") == e.index("3V") - 1
    g = sc.mb_front(None, 960, 540, 400, a=0)
    xs = [g["pins"][p][0] for p in ("P0", "P1", "P8", "P2", "P16", "3V", "GND")]
    assert xs == sorted(xs)
    assert abs(g["pins"]["P2"][0] - 960) < 1        # pad 2 sits in the middle of the edge


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, microbit_bluetooth_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_is_a_full_shot():
    """No fade-in from black, no pop-in (user rule 2026-12-16): frame 0 already shows the whole hook picture
    (dark lab bench, so: lots of pixels differ from the bare bench, and frame 0 ~= frame at 1 s)."""
    import numpy as np
    import style as S, microbit_bluetooth_scenes as sc
    _canvas()
    d = dur_of(LINES[0])
    f0, f1 = S.background(0), S.background(0)
    sc.SCENES[LINES[0]["scene"]](f0, 0.0, d)
    sc.SCENES[LINES[0]["scene"]](f1, 1.0, d)
    a0, a1 = np.asarray(f0.convert("L"), np.float32), np.asarray(f1.convert("L"), np.float32)
    bg = np.asarray(S.background(0).convert("L"), np.float32)
    assert (np.abs(a0 - bg) > 20).mean() > 0.08, "frame 0 must already show the phone + HC-05 + Uno shot"
    assert np.abs(a0 - a1).mean() < 3, np.abs(a0 - a1).mean()


def test_glyphs():
    import style as S, microbit_bluetooth_scenes as sc, inspect
    src = inspect.getsource(sc)
    texts = re.findall(r'"([^"\n]*[ក-៹][^"\n]*)"', src)
    texts += sc.end_lines()
    for s in texts:
        assert not S.missing_glyphs(s), (s, S.missing_glyphs(s))


def test_end_card_contact():
    import contact, microbit_bluetooth_scenes as sc
    ls = sc.end_lines()
    assert contact.EMAIL_TECH in ls and any(contact.PHONE in x for x in ls)


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, microbit_bluetooth_scenes as sc
    probs = []
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.3, 0.6, 0.8, 0.97):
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
