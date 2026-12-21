import pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import scenes as S
import render_margin as R

def test_timeline_under_limit():
    assert abs(R.total_len(R.build_timeline([9.0] * 12)) - (0.3 + 108 + 1.6)) < 1e-9
    try:
        R.check_length(R.build_timeline([11.0] * 12))
    except SystemExit:
        pass
    else:
        raise AssertionError("expected SystemExit for >118s")

def test_build_timeline_contiguous():
    tl = R.build_timeline([3.0, 4.0, 5.0])
    for (s0, d0), (s1, _) in zip(tl, tl[1:]):
        assert abs(s0 + d0 - s1) < 1e-9

def test_all_scenes_draw():
    keys = ("hook formula shop gross gross_kpi contrib contrib_kpi ebitda operating net net_kpi cltv "
            "recap app endcard").split()
    assert sorted(S.SCENES) == sorted(keys)
    for k in keys:
        for lt in (0, 3, 6):
            img = S.background(0)
            S.SCENES[k](img, lt, 6.0)
            assert img.size == (1080, 1350), k

def test_waterfall_numbers():
    want = {"gross": (3250, 65), "contrib": (2750, 55), "ebitda": (550, 11), "operating": (450, 9), "net": (250, 5)}
    for k, (kept, pct) in want.items():
        assert S.kept_after(k) == kept, (k, S.kept_after(k))
        assert round(100 * S.kept_after(k) / S.NUMBERS["sales"]) == pct
    assert sum(c[1] for c in S.CUTS) == 4750


def test_recap_and_app_cover_six():
    assert [m[0] for m in S.MARGINS] == ["Gross", "Contribution", "EBITDA", "Operating", "Net", "CLTV"]
    assert [m[1] for m in S.MARGINS] == [65, 55, 11, 9, 5, 90]


def test_match_level_equalises_lines():
    import numpy as np
    t = np.linspace(0, 1, 16000, endpoint=False)
    quiet = (0.02 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
    loud = (0.3 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
    a, b = R.active_db(R.match_level(quiet)), R.active_db(R.match_level(loud))
    assert abs(a - b) < 0.5 and abs(a - R.TARGET_DB) < 0.5, (a, b)


def test_operating_wording():
    assert S.STAGES["operating"][2] == "ក្រោយចំណាយប្រតិបត្តិការទាំងអស់"
    assert S.KPI["operating"][2] == "All operating costs, before interest & tax."


for name, fn in list(globals().items()):
    if name.startswith("test_"):
        fn()
print("ok")
