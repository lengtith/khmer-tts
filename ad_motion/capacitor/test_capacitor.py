"""Plain-assert tests for the Capacitor explainer.   cd ad_motion && ../.venv/bin/python capacitor/test_capacitor.py"""
import hashlib, json, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons


def _canvas(vert):
    import render_capacitor as R
    R.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(16)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "LED" not in l["vo"], l["id"]          # spoken អិលអ៊ីឌី
        assert "៖" not in l["vo"], l["id"]
        assert "ធន់" not in l["vo"], l["id"]
    assert max(by.values()) <= 400, by


def test_khmer_terms():
    """capacitor = កុងដង់, dielectric = ស្រទាប់អ៊ីសូឡង់; no Latin in the VO except Tinkercad."""
    import re
    vo = " ".join(l["vo"] for l in LINES)
    assert "កុងដង់" in vo and "ស្រទាប់អ៊ីសូឡង់" in vo
    for l in LINES:
        assert not re.search(r"[A-Za-z]", l["vo"].replace("Tinkercad", "")), l["id"]


def test_all_scenes_exist():
    import cap_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def test_estimated_length_under_two_minutes():
    import render_capacitor as R
    est = [len(l["vo"]) / 13.7 for l in LINES]
    assert sum(R.durations(LINES, est)) < 118


def test_glyphs():
    """Khmer-font text has every glyph; unit strings (Ω µ) are drawn with numfont, never the Khmer font."""
    import style as S, cap_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        if s not in ("1kΩ", "1000µF"):
            assert not S.missing_glyphs(s), s
    src = (D / "cap_scenes.py").read_text()
    for unit in ('"1kΩ"', '"1000µF"'):
        line = [ln for ln in src.splitlines() if unit in ln and "draw_text" in ln]
        assert line and all("numfont" in ln for ln in line), unit


def test_kit_figures_untouched():
    import cap_scenes as sc
    src = D / "assets" / "kit"
    for row in filter(None, (src / "SHA256SUMS").read_text().split("\n")):
        h, name = row.split(None, 1)
        assert hashlib.sha256((src / name).read_bytes()).hexdigest() == h, name
    for name in sc.KIT_USED:
        im = sc.kit(name)
        for w, h in [(700, 500), (400, 900)]:
            assert sc.plate(name, w, h).size == (w, h)
    assert "Figure-6" not in sc.KIT_USED          # misspelled 'Dialectric' + third-party watermark: redrawn


def test_every_scene_both_canvases():
    import style as S, cap_scenes as sc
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


def test_no_see_through_pixels():
    """Every pixel stays opaque: half-transparent shapes drawn straight onto the frame turn white in the video."""
    import numpy as np
    import style as S, cap_scenes as sc
    for vert in (False, True):
        _canvas(vert)
        try:
            for l in LINES:
                for lt in (1.5, 4.5):
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    assert np.asarray(img)[..., 3].min() == 255, (vert, l["scene"], lt)
        finally:
            _canvas(False)


def test_vertical_safe_area():
    import numpy as np
    import style as S, cap_scenes as sc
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


def test_clean_theme_applied():
    import render_capacitor as R, style as S, clean_theme as T
    assert S.background is T.background and S.keyword is T.keyword and R.R.XF == T.XF


def test_physics():
    """Charging follows 1 - e^-t/τ; the LED fades exponentially after the switch opens (kit Fig 7 B)."""
    import cap_scenes as sc
    assert sc.charge_level(0.5, 1.0, 1.0) == 0 and abs(sc.charge_level(2.0, 1.0, 1.0) - (1 - 2.718281828 ** -1)) < 1e-6
    assert sc.led_fade(0.5, 0.8, 1.0) == 1.0 and sc.led_fade(1.8, 0.8, 1.0) < 0.4 and sc.led_fade(6, 0.8, 1.0) < 0.01


def test_numpy_times():
    """The engine passes numpy floats (cumsum of durations): every scene must accept them."""
    import numpy as np
    import style as S, cap_scenes as sc
    for l in LINES:
        for lt in (np.float64(0.9), np.float64(3.3)):
            sc.SCENES[l["scene"]](S.background(np.float64(1.0)), lt, np.float64(6.0))


def test_vo_dir_and_outputs():
    import render_capacitor as R
    assert R.R.VO_DIR.parts[-3:] == ("maly", "capacitor", "vo")
    assert R.out_path(False).name == "Capacitor_KH.mp4" and R.out_path(True).name == "Capacitor_KH_9x16.mp4"


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    for n in sys.argv[1:] or TESTS:
        print(n, flush=True)
        globals()[n]()
    print("ok")
