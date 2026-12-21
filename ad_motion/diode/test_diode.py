"""Plain-assert tests for the Diode explainer.   cd ad_motion && ../.venv/bin/python diode/test_diode.py"""
import hashlib, json, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "led"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons


def _canvas(vert):
    import render_diode as R
    R.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(16)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "LED" not in l["vo"], l["id"]          # VO spells it អិលអ៊ីឌី so Maly reads it
        assert "Diode" not in l["vo"] and "diode" not in l["vo"], l["id"]
        assert "៖" not in l["vo"], l["id"]            # the Khmer colon makes Maly stall ~1.2 s
        assert "ធន់" not in l["vo"], l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import diode_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def test_estimated_length_under_two_minutes():
    import render_diode as R
    est = [len(l["vo"]) / 13.7 for l in LINES]
    assert sum(R.durations(LINES, est)) < 118


def test_glyphs():
    import style as S, diode_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_kit_figures_untouched():
    """Kit figures are the site's files byte-for-byte and are only ever fitted whole (never cropped)."""
    import diode_scenes as sc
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
    import style as S, diode_scenes as sc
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
    import style as S, diode_scenes as sc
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
    import render_diode as R
    assert R.R.VO_DIR.parts[-3:] == ("maly", "diode", "vo")
    assert R.out_path(False).name == "Diode_KH.mp4" and R.out_path(True).name == "Diode_KH_9x16.mp4"


def test_khmer_terms():
    """Hole = ចន្លោះទំនេរ (never រន្ធ); p / n spoken ភី / អិន; no Latin in the VO except Tinkercad."""
    import re, diode_scenes as sc
    for l in LINES:
        assert "រន្ធ" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z]", l["vo"].replace("Tinkercad", "")), l["id"]
    assert not any("រន្ធ" in s for s in sc.ON_SCREEN)
    assert sc.HOLE in sc.ON_SCREEN


def test_wrong_kit_figures_not_used():
    """Fig 14 has wrong carrier labels; the types table has a Zener symbol labelled Standard and duplicate rows."""
    import diode_scenes as sc
    assert "Figure-14" not in sc.KIT_USED and "Figure-17-type-diode" not in sc.KIT_USED


def test_forward_shrinks_reverse_widens():
    """The barrier gets thinner in forward bias and wider in reverse bias (measured by its purple band)."""
    import numpy as np
    import style as S, diode_scenes as sc

    def band(scene, lt):
        img = S.background(0)
        sc.SCENES[scene](img, lt, 6.0)
        x0, y0, x1, y1 = sc._bias_layout()["jbox"]
        row = np.asarray(img.convert("RGB"))[int(y1) - 12, int(x0) + 30:int(x1) - 30].astype(int)
        return int((np.abs(row - np.array(sc.DEP_COL)).sum(1) < 30).sum())

    for vert in (False, True):
        _canvas(vert)
        try:
            f0, f1 = band("forward", 1.0), band("forward", 5.8)
            r0, r1 = band("reverse", 1.0), band("reverse", 5.8)
            assert f1 < f0 * 0.5, (vert, f0, f1)
            assert r1 > r0 * 1.5, (vert, r0, r1)
        finally:
            _canvas(False)


def test_threshold_curve():
    import diode_scenes as sc
    assert sc.iv(0.3) == 0 and sc.iv(0.65) < 0.5 and sc.iv(0.8) > 3 and sc.iv(1.0) <= 12.01
    assert sc.threshold_v(0, 6) == 0 and abs(sc.threshold_v(6, 6) - 1.0) < 1e-6


def test_experiment_numbers_match_kit():
    """The on-screen readings are the ones printed in the kit's Tinkercad screenshots."""
    import diode_scenes as sc
    assert "1.46 mA" in sc.ON_SCREEN and "0.00 A" in sc.ON_SCREEN


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    for n in sys.argv[1:] or TESTS:
        print(n, flush=True)
        globals()[n]()
    print("ok")
