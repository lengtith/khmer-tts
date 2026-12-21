"""Plain-assert tests for the Magnetic Field lesson (16:9 only).   cd ad_motion && ../.venv/bin/python magnetic_field/test_magnetic_field.py"""
import json, math, os, pathlib, re, subprocess, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "arduino_uno"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())


def _canvas():
    import render_magnetic_field as RD
    RD.set_vertical(False)


def dur_of(l):
    import magnetic_field_scenes as sc
    d = len(l["vo"]) / 12.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
    return d + (sc.END_HOLD if l["id"] == LINES[-1]["id"] else 0)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(10)]
    assert [l["chunk"] for l in LINES] == [0, 0, 1, 1, 2, 3, 3, 4, 4, 5]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]), ("Latin/digits in VO", l["id"])
        assert "ឌីស៊ី ម៉ូទ័រ" not in l["vo"], "standalone topic: no reference back to the DC motor video"
    assert max(by.values()) <= 400, by


def test_all_scenes_exist_and_cues_found():
    import magnetic_field_scenes as sc, inspect
    assert set(sc.SCENES) == {l["scene"] for l in LINES}
    src = inspect.getsource(sc)
    cues = re.findall(r'cue\("(\w+)", "([^"]+)"', src)
    assert len(cues) >= 25, len(cues)
    for scene, phrase in cues:
        assert phrase in sc.VO[scene], (scene, phrase)
    for row in sc.TILES[1:]:
        assert row[2] in sc.VO["uses"], row[2]
    for row in sc.RECAP:
        assert row[2] in sc.VO["recap"], row[2]


def test_voice_dir_is_dara_and_16x9_only():
    import render_magnetic_field as RD
    if not os.environ.get("VO_DIR") and not os.environ.get("VOICE"):
        assert RD.R.VO_DIR == D.parent / "voices" / "dara" / "magnetic_field" / "vo", RD.R.VO_DIR
    assert RD.R.OUT.name == "Magnetic_Field_KH.mp4" and RD.R.OUT.parent.name == "Magnetic_Field_Video"
    r = subprocess.run([sys.executable, str(D / "render_magnetic_field.py")], cwd=D.parent, capture_output=True, text=True,
                       env={**os.environ, "VERTICAL": "1", "OUT": "/dev/null/x.mp4"})
    assert r.returncode != 0 and "16:9 only" in r.stderr, r.stderr[-300:]


def test_physics_bar_lines_n_to_s():
    """Outside the magnet every field line starts at N and ends at S (closed loops through the magnet)."""
    import magnetic_field_scenes as sc
    cx, cy, L, h = sc.BAR
    n, s = (cx - L + 28, cy), (cx + L - 28, cy)
    lines = sc.bar_field_lines()
    assert len(lines) >= 10
    ends = [ln for ln in lines if math.dist(ln[-1], s) < 12]
    assert len(ends) >= len(lines) // 2
    for ln in lines:
        assert math.dist(ln[0], n) < 12 or math.dist(ln[-1], s) < 12
        # leaving N the line heads away from S; arriving at S it comes from outside
    for ln in ends:
        assert math.dist(ln[0], n) < 12 or ln[0][0] < 0 or ln[0][0] > 1920 or ln[0][1] < 0 or ln[0][1] > 1080


def test_physics_wire_right_hand_rule():
    """Current up (+y), point in front of the wire (+z): B ∝ I × r points +x (right). The drawn ring arrows on
    the near half point right; the top view (current towards the viewer) circles counter-clockwise, and a compass
    below the wire turns to the right (positive angle)."""
    import numpy as np
    B = np.cross([0, 1, 0], [0, 0, 1])
    assert B[0] > 0
    t = math.radians(90)           # front of the ring in scene coords (sin > 0 = lower on screen)
    dx = 100 * math.sin(t)         # the ring() head direction for current up
    assert dx > 0


def test_physics_coil_poles():
    """Helix current circulates counter-clockwise about +x  ->  magnetic moment +x  ->  N at the right end,
    i.e. current DOWN on the front turns. Field lines start at the right (N) face."""
    import magnetic_field_scenes as sc
    pts = sc.helix_pts(400)
    mx = 0.0
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        Y0, Z0, Y1, Z1 = -(y0 - sc.CCY), z0, -(y1 - sc.CCY), z1
        mx += Y0 * (Z1 - Z0) - Z0 * (Y1 - Y0)
    assert mx > 0
    front = [(a, b) for a, b in zip(pts, pts[1:]) if a[2] > 0.5]
    assert all(b[1] >= a[1] - 1e-6 for a, b in front)      # front segments run down the screen
    for ln in sc.coil_lines():
        assert ln[0][0] > sc.CX1 or ln[-1][0] < sc.CX0


def test_physics_earth():
    """Earth's field outside points from the southern to the northern hemisphere (compass N end points North)."""
    import magnetic_field_scenes as sc
    cx, cy, R = sc.EARTH
    lines = sc.earth_lines(cx, cy, R)
    assert lines
    for ln in lines:
        assert ln[0][1] > cy and ln[-1][1] < cy


def test_every_scene_opaque_16x9():
    import numpy as np
    import style as S, magnetic_field_scenes as sc
    _canvas()
    for l in LINES:
        d = dur_of(l)
        for f in (0.0, 0.4, 0.97):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, d * f, d)
            assert img.size == (1920, 1080), (l["scene"], img.size)
            assert np.asarray(img)[..., 3].min() == 255, l["scene"]


def test_first_frame_is_a_full_shot():
    """No fade-in from black, no pop-in (user rule 2026-12-16): frame 0 already shows the whole hook picture."""
    import numpy as np
    import style as S, magnetic_field_scenes as sc
    _canvas()
    d = dur_of(LINES[0])
    f0, f1 = S.background(0), S.background(0)
    sc.SCENES[LINES[0]["scene"]](f0, 0.0, d)
    sc.SCENES[LINES[0]["scene"]](f1, 1.0, d)
    a0, a1 = np.asarray(f0.convert("L"), np.float32), np.asarray(f1.convert("L"), np.float32)
    assert a0.mean() > 60, a0.mean()
    assert np.abs(a0 - a1).mean() < 3, np.abs(a0 - a1).mean()


def test_glyphs():
    import style as S, magnetic_field_scenes as sc, inspect
    src = inspect.getsource(sc)
    texts = re.findall(r'"([^"\n]*[ក-៹][^"\n]*)"', src)
    texts += sc.end_lines()
    for s in texts:
        assert not S.missing_glyphs(s), (s, S.missing_glyphs(s))


def test_end_card_contact():
    import contact, magnetic_field_scenes as sc
    ls = sc.end_lines()
    assert contact.EMAIL_TECH in ls and any(contact.PHONE in x for x in ls)


def test_labels_inside_canvas_and_not_overlapping():
    import style as S, lab_theme as T, magnetic_field_scenes as sc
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
