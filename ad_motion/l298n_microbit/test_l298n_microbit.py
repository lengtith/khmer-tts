"""Plain-assert tests for the L298N + micro:bit (MicroPython) lesson (16:9 only).
cd ad_motion && ../.venv/bin/python l298n_microbit/test_l298n_microbit.py"""
import inspect, json, os, pathlib, re, subprocess, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"),
                str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())


def _canvas():
    import render_l298n_microbit as RD
    RD.set_vertical(False)


def dur_of(l):
    import l298n_microbit_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["id"] == LINES[-1]["id"] else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(len(LINES))]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]), ("Latin/digits in VO", l["id"])
        for bad in ("ព្រិន", "ធន់", "រន្ធ", "Pin"):
            assert bad not in l["vo"], (l["id"], bad)
    assert max(by.values()) <= 400, by
    chunks = [l["chunk"] for l in LINES]
    assert chunks == sorted(chunks)
    assert max(chunks.count(c) for c in set(chunks)) <= 2, "1-2 lines per chunk"


def test_user_text_kept():
    """Every Khmer word (>= 4 chars) of the approved scenes is still in our VO."""
    ours = " ".join(l["vo"] for l in LINES)
    for sc in BRIEF["script_scenes"]:
        for part in re.split(r"[A-Za-z0-9_:][A-Za-z0-9_: \-]*|[០-៩.]+|៖|[។?!]", sc["voice_over_khmer"]):
            for w in part.split():
                if len(w) >= 4:
                    assert w in ours, (sc["scene_number"], w)


def test_all_scenes_exist_and_cues_found():
    import l298n_microbit_scenes as sc
    assert set(sc.SCENES) == {l["scene"] for l in LINES}
    src = inspect.getsource(sc)
    cues = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(cues) >= 40, len(cues)
    for scene, phrase in cues:
        assert phrase in sc.VO[scene], (scene, phrase)
    for kh, en, xy, ph in sc.TRIO:
        assert ph in sc.VO["intro"], ph
    for nm, ph in sc.PAD_PH.items():
        assert ph in sc.VO["edge_pins"], ph
    for src_, (line, ph) in sc.WIRE_PH.items():
        assert ph in sc.VO[line], (src_, ph)
    for kh, en, ph in sc.CHECKS:
        assert ph in sc.VO["end"], ph


def test_wiring_matches_brief():
    import l298n_microbit_scenes as sc
    w = BRIEF["script_scenes"][4]["wiring"]
    assert w["micro:bit P2"].startswith("ENA") and "jumper removed" in w["micro:bit P2"]
    assert (w["micro:bit P8"], w["micro:bit P16"], w["micro:bit GND"]) == ("IN1", "IN2", "L298N GND")
    assert [(r[0], r[1], r[2]) for r in sc.WIRES] == [("P2 → ENA", "P2", "ena"), ("P8 → IN1", "P8", "in1"),
                                                     ("P16 → IN2", "P16", "in2")]
    assert w["Motor"] == "OUT1 / OUT2" and "motor_routes" in inspect.getsource(sc.wiring)
    src = inspect.getsource(sc.motor_routes)
    assert 'MP(mpl, "out1")' in src and 'MP(mpl, "out2")' in src and "out3" not in src and "out4" not in src
    # header + terminal names on the drawn module; module pins the wires land on
    assert sc.HEADER_NAMES == ["ENA", "IN1", "IN2", "IN3", "IN4", "ENB"]
    assert sc.TERM_NAMES == ["12V", "GND", "5V"]
    for nm, x in zip(("ena", "in1", "in2"), sc.HEADER_X):
        assert sc.MXY[nm][0] == x
    # breakout pins: the board's printed order runs P0 (right) ... P16 (left), pitch ~23.5 px
    assert sc.EB_PIN["P0"][0] > sc.EB_PIN["P2"][0] > sc.EB_PIN["P8"][0] > sc.EB_PIN["P16"][0]
    for nm, idx in (("P2", 2), ("P8", 8), ("P16", 16)):
        assert abs(sc.EB_PIN[nm][0] - (478 - 23.5 * idx)) < 4, nm
    # every wire ends exactly on its pin
    routes = sc.wiring_routes()
    for name, src, dst, col, line in sc.WIRES:
        assert routes[src][0] == sc.T.to_canvas(sc.BOARD, sc.EB_PIN[src])
        assert routes[src][-1] == sc.MP(sc.MPL, dst)
    assert routes["GND"][0] == sc.T.to_canvas(sc.BOARD, sc.EB_GND)
    g = sc.MP(sc.MPL, "gnd")
    assert abs(routes["GND"][-1][0] - g[0]) < 20 and abs(routes["GND"][-1][1] - g[1]) < 30
    # the ENA jumper is off in every wiring frame; the 5 V warning keeps the 3V pad
    assert "ena_jumper=0.0" in inspect.getsource(sc.wiring)
    assert list(sc.FRONT_PADS) == ["P0", "P1", "P2", "3V", "GND"]
    assert "3.6" in inspect.getsource(sc.scene_warn_5v)


def test_truth_table_matches_brief():
    import l298n_microbit_scenes as sc
    tt = BRIEF["script_scenes"][6]["truth_table"]
    assert (tt[0]["P8 (IN1)"], tt[0]["P16 (IN2)"], tt[0]["motor"]) == (sc.TRUTH[0][0], sc.TRUTH[0][1], sc.TRUTH[0][4])
    assert (tt[1]["P8 (IN1)"], tt[1]["P16 (IN2)"], tt[1]["motor"]) == (sc.TRUTH[1][0], sc.TRUTH[1][1], sc.TRUTH[1][4])
    assert (tt[2]["P2 (ENA)"], tt[2]["motor"]) == (sc.TRUTH[2][2], sc.TRUTH[2][4])
    # the code does the same: forward drive(1, 0), reverse drive(0, 1), stop = pin2.write_analog(0)
    assert sc.CODE[28].strip() == "drive(1, 0)" and sc.CODE[31].strip() == "drive(0, 1)"
    assert sc.CODE[10].strip() == "pin8.write_digital(in1)" and sc.CODE[11].strip() == "pin16.write_digital(in2)"
    assert sc.CODE[5].strip() == "pin2.write_analog(0)" and sc.CODE[12].strip() == "pin2.write_analog(SPEED)"


def test_code_text():
    import l298n_microbit_scenes as sc
    assert sc.CODE == BRIEF["microbit_example"]["code"]
    assert sc.CODE[0] == "from microbit import *" and len(sc.CODE) == 38
    src = "\n".join(sc.CODE)
    compile(src, "main.py", "exec")
    for i in sc.CODE_ACTIVE["fwd"]:
        assert any(k in sc.CODE[i] for k in ("elif a", '"fwd"', "drive(1, 0)", "ARROW_N")), sc.CODE[i]
    for i in sc.CODE_ACTIVE["rev"]:
        assert any(k in sc.CODE[i] for k in ("elif b", '"rev"', "drive(0, 1)", "ARROW_S")), sc.CODE[i]
    for i in sc.CODE_ACTIVE["stop"]:
        assert any(k in sc.CODE[i] for k in ("a and b", '"stop"', "else", "stop()", "Image.NO")), sc.CODE[i]
    assert [sc.CODE[i].strip() for i in sc.CODE_ACTIVE["pause"]] == ["stop()", "sleep(300)"]
    assert all("write_analog" in sc.CODE[i] for i in sc.CODE_ACTIVE["analog"])
    assert all("write_digital" in sc.CODE[i] for i in sc.CODE_ACTIVE["digital"])
    # LED images = MicroPython's built-ins
    assert sc.ARROW_N == "00900:09990:90909:00900:00900" and sc.ARROW_S == "00900:00900:90909:09990:00900"
    assert sc.IMG_NO == "90009:09090:00900:09090:90009"
    # PWM numbers on screen = brief scene 8
    assert [d[0] for d in sc.DUTY] == [512, 1023] and [d[2] for d in sc.DUTY] == [0.5, 1.0]
    assert abs(512 / 1023 - 0.5) < 0.01


def test_voice_dir_is_dara_and_16x9_only():
    import render_l298n_microbit as RD
    if not os.environ.get("VO_DIR") and not os.environ.get("VOICE"):
        assert RD.R.VO_DIR == D.parent / "voices" / "dara" / "l298n_microbit" / "vo", RD.R.VO_DIR
    if not os.environ.get("OUT"):
        assert RD.R.OUT.name == "L298N_Microbit_KH.mp4" and RD.R.OUT.parent.name == "L298N_Microbit_Video"
    r = subprocess.run([sys.executable, str(D / "render_l298n_microbit.py")], cwd=D.parent, capture_output=True, text=True,
                       env={**os.environ, "VERTICAL": "1", "OUT": "/dev/null/x.mp4"})
    assert r.returncode != 0 and "16:9 only" in r.stderr, r.stderr[-300:]


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, l298n_microbit_scenes as sc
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
    import style as S, l298n_microbit_scenes as sc
    _canvas()
    base = np.asarray(S.background(0).convert("RGB")).astype(int)
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
    assert diff.mean() > 0.15, diff.mean()
    # all three parts are there at frame 0 (no pop-in)
    a = np.asarray(img.convert("RGB")).astype(int) - base
    for x in (400, 960, 1540):
        assert (np.abs(a[300:640, x - 60:x + 60]).sum(2) > 40).mean() > 0.3, x


def test_glyphs():
    import style as S, l298n_microbit_scenes as sc
    texts = [s for t in (sc.TRIO, sc.TRUTH, sc.CHECKS, sc.TEST_ROWS) for row in t for s in row if isinstance(s, str)]
    texts += [r[0] for r in sc.WIRES] + sc.end_lines()
    src = inspect.getsource(sc)
    texts += re.findall(r'"([^"]*[ក-៿→≈·–−↔][^"]*)"', src)
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, l298n_microbit_scenes as sc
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
