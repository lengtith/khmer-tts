"""Plain-assert tests for the Resistor explainer.   cd ad_motion && ../.venv/bin/python resistor/test_res.py"""
import hashlib, json, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons


def _canvas(vert):
    import render_res as R
    R.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(16)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "ធន់" not in l["vo"], l["id"]          # resistance = រេស៊ីស្តង់
        assert "LED" not in l["vo"], l["id"]          # VO spells it អិលអ៊ីឌី so Maly reads it
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import res_scenes as scenes
    for l in LINES:
        assert l["scene"] in scenes.SCENES, l["scene"]


def test_estimated_length_under_two_minutes():
    import render_res as R
    est = [len(l["vo"]) / 13.7 for l in LINES]
    assert sum(R.durations(LINES, est)) < 118


def test_units():
    import res_scenes as scenes
    assert scenes.fmt_current(3.11e-3) == "3.11 mA"
    assert scenes.fmt_current(323e-6) == "323 µA"
    assert scenes.fmt_ohm(1000) == "1 kΩ" and scenes.fmt_ohm(10000) == "10 kΩ"
    # the 1k -> 10k sweep stays monotonic and lands exactly on the kit's readings
    vals = [scenes.exp_current(k / 20) for k in range(21)]
    assert vals[0] == 3.11e-3 and abs(vals[-1] - 323e-6) < 1e-9
    assert all(a >= b for a, b in zip(vals, vals[1:]))


def test_glyphs():
    import style as S, res_scenes as scenes
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in scenes.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_kit_figures_untouched():
    """Kit figures are the site's files byte-for-byte and are only ever fitted whole (never cropped)."""
    import res_scenes as scenes
    src = D / "assets" / "kit"
    sums = (src / "SHA256SUMS").read_text().split("\n")
    for row in filter(None, sums):
        h, name = row.split()
        assert hashlib.sha256((src / name).read_bytes()).hexdigest() == h, name
    for name in scenes.KIT_USED:
        for w, h in [(700, 500), (1000, 300), (400, 900)]:
            plate = scenes.kit_plate(name, w, h)
            im = scenes.kit_src(name)
            k = min((w - 36) / im.width, (h - 36) / im.height)
            assert plate.size == (w, h) and k > 0


def test_every_scene_both_canvases():
    import style as S, res_scenes as scenes
    for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
        _canvas(vert)
        try:
            for l in LINES:
                for lt in (0.0, 1.5, 6.0):
                    img = S.background(0)
                    scenes.SCENES[l["scene"]](img, lt, 6.0)
                    assert img.size == size, (l["scene"], img.size)
        finally:
            _canvas(False)


def test_vertical_safe_area():
    """9:16: nothing drawn above SAFE_TOP or below SAFE_BOTTOM (except full-bleed background)."""
    import numpy as np
    import style as S, res_scenes as scenes
    _canvas(True)
    try:
        for l in LINES:
            for lt in (1.5, 5.0):
                base = np.asarray(S.background(0).convert("RGB")).astype(int)
                img = S.background(0)
                scenes.SCENES[l["scene"]](img, lt, 6.0)
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.min() >= SAFE_TOP - 30 and rows.max() <= SAFE_BOTTOM, (l["scene"], lt, rows.min(), rows.max())
    finally:
        _canvas(False)


def test_vo_dir_and_outputs():
    import render_res as R
    assert R.R.VO_DIR.parts[-3:] == ("maly", "resistor", "vo")
    assert R.out_path(False).name == "Resistor_KH.mp4" and R.out_path(True).name == "Resistor_KH_9x16.mp4"


def test_take_profile_and_pick():
    import numpy as np
    import res_vo as V
    sr = 16000
    t = np.arange(int(sr * 3.0)) / sr
    def tone(f0, gap=0.0, amp=0.3):
        w = amp * np.sin(2 * np.pi * f0 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t) ** 2)
        if gap:
            a = int(sr * 1.0); w[a:a + int(sr * gap)] = 0
        return w.astype(np.float32)
    text = "ក" * 36                                   # 12 chars/s over 3 s
    good, low, gappy = (V.profile(tone(215), sr, text), V.profile(tone(180), sr, text),
                        V.profile(tone(215, gap=1.2), sr, text))
    assert abs(good["f0"] - 215) < 10 and abs(low["f0"] - 180) < 10
    assert gappy["max_pause"] >= 1.1 and good["max_pause"] < 0.3
    tgt = V.TARGET
    assert V.score(good, tgt) < V.score(low, tgt) and V.score(good, tgt) < V.score(gappy, tgt)
    assert V.pick([low, good, gappy], tgt) == 1


def test_led_uses_user_picture_whole():
    """The LED is the user's picture (assets/led.png): scaled/rotated whole, never cropped or squashed."""
    from PIL import Image
    import res_scenes as scenes
    src = Image.open(D / "assets" / "led.png").convert("RGBA")
    sb = src.getchannel("A").getbbox()
    for rot in (0, 90):
        sp = scenes.led_sprite(120, rot, 1.0, False)
        b = sp.getchannel("A").getbbox()
        w, h = b[2] - b[0], b[3] - b[1]
        if rot:
            w, h = h, w
        assert abs(w / h - (sb[2] - sb[0]) / (sb[3] - sb[1])) < 0.03, (rot, w, h)
    dim, bright = scenes.led_sprite(120, 0, 0.2, False), scenes.led_sprite(120, 0, 1.0, False)
    import numpy as np
    assert np.asarray(dim)[..., :3].mean() < np.asarray(bright)[..., :3].mean()


def test_wire_is_cut_between_led_legs():
    """Current must go through the LED: no wire (and no electrons) between its legs, wire everywhere else."""
    import numpy as np
    import style as S, res_scenes as sc

    def is_wire(img, x, y):
        r, g, b = np.asarray(img.convert("RGB"))[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3].reshape(-1, 3).mean(0)
        return g > 140 and b > 180          # wire (205,215,230) or an electron (90,170,255); the gap is navy (+ red glow)

    for vert in (False, True):
        _canvas(vert)
        try:
            for scene, lt, dur, where in [("hook", 1.0, 7.0, "hook"), ("hook_q", 3.0, 4.0, "hook"),
                                          ("uses_led", 3.0, 5.0, "uses_led"), ("exp_1k", 6.0, 8.0, "exp"),
                                          ("exp_10k", 8.0, 9.0, "exp")]:
                img = S.background(0)
                sc.SCENES[scene](img, lt, dur)
                for (x, y), wire in sc.led_wire_probes(where):
                    assert is_wire(img, x, y) == wire, (vert, scene, (x, y), "expected wire" if wire else "expected gap")
        finally:
            _canvas(False)


def test_vo_text_has_no_colon_pause():
    for l in LINES:
        assert "៖" not in l["vo"], l["id"]          # the Khmer colon makes Maly stop ~1.2 s


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    for n in sys.argv[1:] or TESTS:
        globals()[n]()
    print("ok")
