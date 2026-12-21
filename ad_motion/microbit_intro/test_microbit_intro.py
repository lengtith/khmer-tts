"""Plain-assert tests for the micro:bit intro (MicroPython) lesson (16:9 only).
cd ad_motion && ../.venv/bin/python microbit_intro/test_microbit_intro.py"""
import json, os, pathlib, re, subprocess, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
BRIEF = json.loads((D / "brief.json").read_text())


def _canvas():
    import render_microbit_intro as RD
    RD.set_vertical(False)


def dur_of(l):
    import microbit_intro_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["id"] == LINES[-1]["id"] else 0)


def test_brief_is_the_approved_source():
    src = D.parent.parent / "temp" / "microbit_intro" / "script.json"
    if src.exists():
        assert json.loads(src.read_text()) == BRIEF, "brief.json must stay a copy of the approved source"
    assert len(BRIEF["sections"]) == 13


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(26)]
    chunks = [l["chunk"] for l in LINES]
    assert chunks == sorted(chunks) and set(chunks) == set(range(14))
    by = {}
    for l in LINES:
        vo = l["vo"]
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(vo) + 1
        assert "៖" not in vo, l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩]", vo), ("Latin/digits in VO", l["id"])
        assert "ព្រិន" not in vo and "ធន់" not in vo, l["id"]          # pin = ភីន, resistance rule
        assert "រន្ធ" not in vo, l["id"]
    assert max(by.values()) <= 400, by
    assert sum(1 for c in set(chunks) if chunks.count(c) > 2) == 0, "keep 1-2 lines per chunk"
    allvo = " ".join(l["vo"] for l in LINES)
    for w in ("មីក្រូប៊ីត", "មីក្រូផៃថុន", "អិលអ៊ីឌី", "ភីន", "រេស៊ីស្ទ័រ"):
        assert w in allvo, w


def test_spoken_facts_match_v2():
    """Numbers spoken = micro:bit V2 facts (nRF52833, Cortex-M4 32-bit 64 MHz, 512 KB / 128 KB, 3.3 V, 0-1023, 0-255)."""
    vo = {l["scene"]: l["vo"] for l in LINES}
    assert "អិនអាអេហ្វ ប្រាំ ពីរ ប្រាំបី បី បី" in vo["mcu"]
    assert "សាមសិបពីរ ប៊ីត" in vo["mcu"] and "ហុកសិបបួន មេហ្គាហឺត" in vo["mcu"]
    assert "ប្រាំរយដប់ពីរ គីឡូបៃ" in vo["memory"] and "មួយរយម្ភៃប្រាំបី គីឡូបៃ" in vo["memory"]
    assert "បីក្បៀសបី វ៉ុល" in vo["power"] and "ពីរគ្រាប់" in vo["power"]
    assert "មួយពាន់ម្ភៃបី" in vo["analog"]
    assert "ពីររយហាសិបប្រាំ" in vo["night"] and "ហាសិប" in vo["night_code"]
    assert "ម្ភៃប្រាំ គ្រាប់" in vo["outputs"] and "ប្រាំ គុណ ប្រាំ" in vo["outputs"]


def test_on_screen_facts():
    import microbit_intro_scenes as sc
    assert (sc.MCU, sc.CPU, sc.BITS, sc.CLOCK, sc.FLASH, sc.RAM) == \
        ("nRF52833", "Arm Cortex-M4", "32-bit", "64 MHz", "512 KB", "128 KB")
    assert sc.ANALOG_IN == ("P0", "P1", "P2", "P3", "P4", "P10")
    assert (sc.ANALOG_MAX, sc.LIGHT_MAX, sc.THRESH, sc.LOGIC) == (1023, 255, 50, "3.3 V")
    assert [p[0] for p in sc.PADS] == ["P0", "P1", "P2", "3V", "GND"]          # front, left -> right
    assert sum(sc.HEART) == 16 and len(sc.HEART) == 25
    assert sc.CODE_FIRST == BRIEF["sections"][9]["code"] and sc.CODE_NIGHT == BRIEF["sections"][10]["code"]
    for code in (sc.CODE_FIRST, sc.CODE_NIGHT):
        compile("\n".join(code), "<code>", "exec")
    assert "display.read_light_level() < 50" in "\n".join(sc.CODE_NIGHT)
    assert sc.EDITOR_URL == BRIEF["sections"][8]["editor"]


def test_all_scenes_exist_and_cues_found():
    import microbit_intro_scenes as sc, inspect
    assert set(sc.SCENES) == {l["scene"] for l in LINES}
    src = inspect.getsource(sc)
    cues = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(cues) >= 60, len(cues)
    for scene, phrase in cues:
        assert phrase in sc.VO[scene], (scene, phrase)
    for _, _, ph in sc.APPS:
        assert ph in sc.VO["apps"], ph
    for row in sc.RECAP:
        assert row[2] in sc.VO["recap"], row[2]


def test_voice_dir_is_dara_and_16x9_only():
    import render_microbit_intro as RD
    if not os.environ.get("VO_DIR") and not os.environ.get("VOICE"):
        assert RD.R.VO_DIR == D.parent / "voices" / "dara" / "microbit_intro" / "vo", RD.R.VO_DIR
    if not os.environ.get("OUT"):
        assert RD.R.OUT.name == "Microbit_Intro_KH.mp4" and RD.R.OUT.parent.name == "Microbit_Intro_Video"
    r = subprocess.run([sys.executable, str(D / "render_microbit_intro.py")], cwd=D.parent, capture_output=True, text=True,
                       env={**os.environ, "VERTICAL": "1", "OUT": "/dev/null/x.mp4"})
    assert r.returncode != 0 and "16:9 only" in r.stderr, r.stderr[-300:]


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, microbit_intro_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_is_a_full_shot():
    """No fade-in from black, no pop-in (user rule 2026-12-16): frame 0 already shows the board, tiles and title."""
    import numpy as np
    import style as S, microbit_intro_scenes as sc
    _canvas()
    d = dur_of(LINES[0])
    f0, f1 = S.background(0), S.background(0)
    sc.SCENES[LINES[0]["scene"]](f0, 0.0, d)
    sc.SCENES[LINES[0]["scene"]](f1, 0.6, d)
    a0, a1 = np.asarray(f0.convert("L"), np.float32), np.asarray(f1.convert("L"), np.float32)
    bg = np.asarray(S.background(0).convert("L"), np.float32)
    assert np.abs(a0 - bg).mean() > 8, "frame 0 is (nearly) empty"
    assert np.abs(a0 - a1).mean() < 4, np.abs(a0 - a1).mean()


def test_glyphs():
    import style as S, microbit_intro_scenes as sc, inspect
    src = inspect.getsource(sc)
    texts = re.findall(r'"([^"\n]*[ក-៹][^"\n]*)"', src)
    texts += sc.end_lines() + ["0 – 255", "5 × 5", "↔", "→", "·"]
    for s in texts:
        assert not S.missing_glyphs(s), (s, S.missing_glyphs(s))


def test_end_card_contact():
    import contact, microbit_intro_scenes as sc
    ls = sc.end_lines()
    assert contact.EMAIL_TECH in ls and any(contact.PHONE in x for x in ls)


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, microbit_intro_scenes as sc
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
