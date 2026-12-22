"""cd ad_motion && ../.venv/bin/python iinvited_brand/test_iinvited_brand.py"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import brand_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import brand_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES)


def test_vo_rules():
    for l in LINES:
        assert not re.search(r"[0-9០-៩A-Za-z]", l["vo"]), l["id"]
        assert len(l["vo"]) <= 400 and "៖" not in l["vo"], l["id"]
        assert "ធៀបឌីជីថល" not in l["vo"], l["id"]                  # say សំបុត្រឌីជីថល (user 2026-12-21)


def test_titles_fit():
    import brand_scenes as S, sync_theme as T
    for k in ("gallery", "app", "end_a", "end_b"):
        im = S.brand_text(tuple(S.TITLES[k]), 92); assert im.width * min(1.0, 1000 / im.width) <= 1000, k
        assert im.width < 1250, (k, im.width)                       # never shrunk below ~80 %
    for nm in ("pill_design", "pill_font", "pill_media", "wave"): assert (S.UI / f"{nm}.png").exists(), nm


def test_end_card_rules():
    import brand_scenes as S
    src = (D / "brand_scenes.py").read_text() + (D / "render_brand.py").read_text()
    assert S.TITLES["url"] == "iinvited.io"
    shown = json.dumps(S.TITLES, ensure_ascii=False)
    assert "app." not in shown and "localhost" not in shown and "$" not in shown
    assert "app.iinvited" not in src and "contact.PHONE" not in src
    assert "អែបស្ទអ័រ" in LINES[-1]["vo"] and "ផ្លេ ស្ទអ័រ" in LINES[-1]["vo"] and "ដត អាយអូ" in LINES[-1]["vo"]


def test_thumbnail_rules():
    """BNI + Kenor Cafe never loaded; burned / cover-only / typo designs never in front or as heroes; counts are real."""
    import brand_scenes as S
    ns = S.names()
    assert not (set(ns) & S.EXCLUDE) and len(ns) == 74, len(ns)
    heroes = {n for v in S.HERO.values() for n in v}
    assert heroes <= set(ns) and not (heroes & S.BACK_ONLY)
    assert all(f["layer"] == 0 for f in S._float_cards() if f["name"] in S.BACK_ONLY)
    for tab in S.COUNTS: assert not (set(S._tab_cards(tab)) & S.BACK_ONLY), tab
    assert S.COUNTS == {"All": 76, "Wedding": 52, "Engagement": 2, "Birthday": 7, "House": 4}
    assert list(S.HERO) == S.CUES["00"][1:]


def test_no_prices_or_feature_claims():
    import brand_scenes as S
    said = " ".join(l["vo"] for l in LINES) + json.dumps(S.TITLES, ensure_ascii=False)
    for bad in ("$", "Free", "ឥតគិតថ្លៃ", "AI", "អេអាយ", "បំផុត", "លេខ១", "ចិតសិប", "៧០", "70", "76"):  # "many", no count (user 2026-12-22)
        assert bad not in said, bad


def test_first_frame_not_black():
    import numpy as np, render_brand as P
    tl, _ = P.timeline(P.load_vo())
    f0 = np.asarray(P.frame_at(0.0, tl)).mean(); f1 = np.asarray(P.frame_at(0.5, tl)).mean()
    assert f0 > 150 and abs(f0 - f1) < 12, (f0, f1)       # bright ivory gallery from frame 0


def test_sound_cues_valid():
    """Every SFX cue phrase is a known cue of its line (a stale phrase only failed at final render before)."""
    import render_brand as P
    tl, _ = P.timeline(P.load_vo())
    assert all(0 <= t <= tl[-1]["start"] + tl[-1]["dur"] for t, _, _ in P.cues(tl))


def test_every_scene_renders():
    import render_brand as P
    tl, _ = P.timeline(P.load_vo())
    for c in tl:
        for f in (0.0, 0.5, 0.999): P.frame_at(c["start"] + c["dur"] * f, tl)


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
