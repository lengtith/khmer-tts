"""Plain-assert tests for the LED explainer.   cd ad_motion && ../.venv/bin/python led/test_led.py"""
import hashlib, json, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons


def _canvas(vert):
    import render_led as R
    R.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(17)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "LED" not in l["vo"], l["id"]          # VO spells it អិលអ៊ីឌី so Maly reads it
        assert "៖" not in l["vo"], l["id"]            # the Khmer colon makes Maly stall ~1.2 s
        assert "ធន់" not in l["vo"], l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import led_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def test_estimated_length_under_two_minutes():
    import render_led as R
    est = [len(l["vo"]) / 13.7 for l in LINES]
    assert sum(R.durations(LINES, est)) < 118


def test_glyphs():
    import style as S, led_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_kit_figures_untouched():
    """Kit figures are the site's files byte-for-byte and are only ever fitted whole (never cropped)."""
    import led_scenes as sc
    src = D / "assets" / "kit"
    for row in filter(None, (src / "SHA256SUMS").read_text().split("\n")):
        h, name = row.split(None, 1)
        assert hashlib.sha256((src / name).read_bytes()).hexdigest() == h, name
    for name in sc.KIT_USED:
        assert (src / f"{name}.png").exists(), name
        im = sc.kit(name)
        for w, h in [(700, 500), (1000, 300), (400, 900)]:
            plate = sc.plate(name, w, h)
            assert plate.size == (w, h)
            # the whole figure fits inside the plate
            k = min((w - 36) / im.width, (h - 36) / im.height)
            assert im.width * k <= w - 36 + 1 and im.height * k <= h - 36 + 1


def test_every_scene_both_canvases():
    import style as S, led_scenes as sc
    for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
        _canvas(vert)
        try:
            for l in LINES:
                for lt in (0.0, 1.5, 6.0):
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    assert img.size == size, (l["scene"], img.size)
        finally:
            _canvas(False)


def test_vertical_safe_area():
    """9:16: nothing drawn above SAFE_TOP or below SAFE_BOTTOM (except full-bleed background)."""
    import numpy as np
    import style as S, led_scenes as sc
    _canvas(True)
    try:
        for l in LINES:
            for lt in (1.5, 5.0):
                base = np.asarray(S.background(0).convert("RGB")).astype(int)
                img = S.background(0)
                sc.SCENES[l["scene"]](img, lt, 6.0)
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.min() >= SAFE_TOP - 30 and rows.max() <= SAFE_BOTTOM, (l["scene"], lt, rows.min(), rows.max())
    finally:
        _canvas(False)


def test_vo_dir_and_outputs():
    import render_led as R
    assert R.R.VO_DIR.parts[-3:] == ("maly", "led", "vo")      # user went back to the woman's voice (2026-12-08)
    assert R.out_path(False).name == "LED_KH.mp4" and R.out_path(True).name == "LED_KH_9x16.mp4"


def test_polarity_backwards_dark_then_lights():
    """Scene 06: first wired backwards (no current, LED dark), then the right way round (current, LED lit)."""
    import led_scenes as sc
    dur = 6.0
    fwd0, lvl0 = sc.polarity_state(0.8, dur)
    fwd1, lvl1 = sc.polarity_state(dur - 0.3, dur)
    assert not fwd0 and lvl0 == 0
    assert fwd1 and lvl1 > 0.5


def test_anode_leg_is_the_long_one():
    """The legs scene marks the long leg as anode (+): its tip is lower than the cathode's."""
    import led_scenes as sc
    (ax, ay), (kx, ky) = sc.leg_tips(500, 800, 120)
    assert ax < kx            # anode on the left, like kit Figure 27
    assert ay > ky + 20


def test_wire_is_cut_between_led_legs():
    """Current must go through the LED: no wire between its legs, wire on both sides."""
    import numpy as np
    import style as S, led_scenes as sc

    def is_wire(img, x, y):
        r, g, b = np.asarray(img.convert("RGB"))[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3].reshape(-1, 3).mean(0)
        return g > 140 and b > 180

    for vert in (False, True):
        _canvas(vert)
        try:
            for lt in (1.0, 5.5):
                img = S.background(0)
                sc.SCENES["polarity"](img, lt, 6.0)
                for (x, y), wire in sc.led_wire_probes():
                    assert is_wire(img, x, y) == wire, (vert, lt, (x, y), "expected wire" if wire else "expected gap")
        finally:
            _canvas(False)


def test_male_voice_reference():
    import res_vo
    assert res_vo.ref_wav("male").name == "anchor.wav" and res_vo.ref_wav("maly").name == "reference.wav"
    assert res_vo.TARGETS["male"]["f0"] < 160 < res_vo.TARGETS["maly"]["f0"]


def test_hole_wording():
    """User (2026-12-08): a hole is ចន្លោះទំនេរ (Hole), never រន្ធ; p / n are spoken as ភី / អិន."""
    import re, led_scenes as sc
    for l in LINES:
        assert "រន្ធ" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z]", l["vo"].replace("Tinkercad", "")), l["id"]
        for kh, en in l["keywords"]:
            assert "រន្ធ" not in kh, l["id"]
    assert not any("រន្ធ" in s for s in sc.ON_SCREEN)
    assert "ចន្លោះទំនេរ (Hole)" in sc.ON_SCREEN and "ភូតុង" in sc.ON_SCREEN


def test_resistor_still_ok():
    """The shared VO recorder was generalised (pkg, name); the resistor defaults are unchanged."""
    import inspect, res_vo
    sig = inspect.signature(res_vo.main)
    assert sig.parameters["name"].default == "resistor"


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    for n in sys.argv[1:] or TESTS:
        globals()[n]()
    print("ok")
