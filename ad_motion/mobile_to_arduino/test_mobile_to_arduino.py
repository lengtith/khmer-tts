"""Plain-assert tests for the Mobile -> Arduino lesson (16:9 only).
cd ad_motion && ../.venv/bin/python mobile_to_arduino/test_mobile_to_arduino.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())


def _canvas():
    import render_mobile_to_arduino as RM
    RM.set_vertical(False)


def dur_of(l):
    import mta_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["scene"] == "end" else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(len(LINES))]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]), l["id"]     # English + digits spelled out for Maly
        assert "ធន់" not in l["vo"], l["id"]
    assert max(by.values()) <= 400, by
    chunks = [l["chunk"] for l in LINES]
    assert chunks == sorted(chunks) and set(chunks) == set(range(max(chunks) + 1)), chunks


def test_every_brief_scene_is_voiced():
    """Each user scene's text is covered (in order) by our lines: compare the Khmer words left after removing Latin."""
    ours = "".join(l["vo"] for l in LINES)
    for sc in BRIEF["script_scenes"]:
        for word in re.findall(r"[ក-៿]{6,}", sc["voice_over_khmer"]):
            if re.search("[០-៩]", word):
                continue
            assert word in ours, (sc["scene_number"], word)


def test_all_scenes_exist_and_cues_found():
    import mta_scenes as sc, inspect
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]
    src = inspect.getsource(sc)
    found = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(found) > 40, len(found)
    for scene, phrase in found:
        assert phrase in sc.VO[scene], (scene, phrase)
    for table, scene in ((sc.HOOK, "hook"), (sc.PHONE_FEAT, "remote"), (sc.SENS, "sensors"), (sc.CHAIN, "chain"),
                         (sc.SUMMARY, "summary")):
        for row in table:
            ph = row[2]
            assert ph in sc.VO[scene], (scene, ph)
    for ph, _, _ in sc.LOOP_STEPS:
        assert ph in sc.VO["code_loop"], ph


def test_facts():
    import mta_scenes as sc
    assert sc.CODE == BRIEF["arduino_example"]["code_lines"]          # the user's sketch, verbatim
    assert ord("F") == 70 and format(ord("F"), "08b") == "01000110"
    assert abs(5 * 2 / (1 + 2) - 3.33) < 0.01                            # 1k / 2k divider: 5 V -> 3.3 V
    w = {r["hc05"]: r["arduino"] for r in BRIEF["script_scenes"][3]["wiring"]}
    assert w == {"VCC": "5V", "GND": "GND", "TXD": "D10", "RXD": "D11"}
    g = sc.wiring_geo()
    # TXD wire ends on D10, RXD wire on D11, through the 1k (on the RX line) with 2k from the node to GND
    assert g["tx"][-1] == sc.dpin(g["pl"], 10) and g["tx"][0] == g["pins"]["TXD"]
    assert g["rx"][-1] == sc.dpin(g["pl"], 11) and g["rx"][0] == g["pins"]["RXD"]
    assert g["div"][0] == g["node"] and g["div"][-1] == sc.T.to_canvas(g["pl"], sc.UNO_TOP_GND)
    assert g["gnd"][0] == g["pins"]["GND"] and g["vcc"][0] == g["pins"]["VCC"]
    assert sc.BANDS["1kΩ"][:3] == [(140, 80, 30), (20, 20, 20), (210, 40, 40)]      # brown black red
    assert sc.BANDS["2kΩ"][:3] == [(210, 40, 40), (20, 20, 20), (210, 40, 40)]      # red black red
    assert sc.BANDS["220Ω"][:3] == [(210, 40, 40), (210, 40, 40), (140, 80, 30)]    # red red brown
    assert [c[0] for c in [("F",), ("B",), ("L",), ("R",), ("S",)]] == [r["command"] for r in BRIEF["script_scenes"][10]["robot_commands"]]


def _segs(pts):
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def _cross(s, t):
    (a, b), (c, d) = s, t
    def o(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-6 else (1 if v > 0 else -1)
    if {a, b} & {c, d}:
        return False
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def test_wires_do_not_cross():
    import mta_scenes as sc
    _canvas()
    for g, names in ((sc.wiring_geo(), ["rx", "tx", "div", "gnd", "vcc"]), (sc.link_geo(), ["rx", "tx"]),
                     (sc.rig_geo(), ["rx", "tx", "w13", "w13b"])):
      for i in range(len(names)):
        for j in range(i + 1, len(names)):
            for s in _segs(g[names[i]]):
                for t in _segs(g[names[j]]):
                    assert not _cross(s, t), (names[i], names[j], s, t)
    r = sc.rig_geo()                                   # LED really hangs off D13, serial wires on D10 / D11
    assert r["w13"][0] == sc.dpin(r["pl"], 13) and r["tx"][-1] == sc.dpin(r["pl"], 10) and r["rx"][-1] == sc.dpin(r["pl"], 11)


def test_every_scene_opaque_and_sized():
    import numpy as np
    import style as S, mta_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_frame0_is_a_full_shot():
    """No fade-in from black: the first frame already shows the picture (user rule 2026-12-16)."""
    import numpy as np
    import style as S, mta_scenes as sc
    _canvas()
    base = np.asarray(S.background(0).convert("RGB")).astype(int)
    img = S.background(0)
    sc.SCENES[LINES[0]["scene"]](img, 0.0, dur_of(LINES[0]))
    diff = (np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40).mean()
    assert diff > 0.08, diff


def test_glyphs():
    import style as S, mta_scenes as sc
    texts = [kh for l in LINES for kh, en in l["keywords"]] + [en for l in LINES for kh, en in l["keywords"]]
    for t in (sc.HOOK, sc.PHONE_FEAT, sc.SENS, sc.CHAIN, sc.SUMMARY, sc.STEPS, sc.LOOP_STEPS):
        texts += [s for row in t for s in row[:2] if isinstance(s, str)]
    texts += sc.end_lines() + ["≈", "→", "↔", "°C", "×", "…"]   # Ω ✓ ■ are drawn with Menlo (mono), see MONO_ONLY
    import inspect
    src = inspect.getsource(sc)
    for m in re.finditer(r"chip_at\(img, \"([^\"]*)\", \"([^\"]*)\"", src):
        texts += [m.group(1), m.group(2)]
    for s in texts:
        assert not S.missing_glyphs(s), s


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, mta_scenes as sc
    _canvas()
    probs = []
    for l in LINES:
        d = dur_of(l)
        for f in (0.15, 0.3, 0.45, 0.6, 0.8, 0.97):
            T.LABELS.clear()
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            for p in T.label_problems(margin=24):
                probs.append((l["scene"], f) + p)
    assert not probs, "\n".join(map(str, sorted(set(probs))[:40]))


def test_render_is_16x9_only():
    import render_mobile_to_arduino as RM
    assert RM.out_path().name == "Mobile_to_Arduino_KH.mp4"
    assert "VERTICAL" in pathlib.Path(RM.__file__).read_text()          # refuses VERTICAL=1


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
