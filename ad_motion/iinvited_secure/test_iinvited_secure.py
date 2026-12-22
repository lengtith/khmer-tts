"""cd ad_motion && ../.venv/bin/python iinvited_secure/test_iinvited_secure.py"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import secure_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import secure_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES)


def test_vo_rules():
    for l in LINES:
        assert not re.search(r"[0-9០-៩A-Za-z]", l["vo"]), l["id"]
        assert len(l["vo"]) <= 400 and "៖" not in l["vo"], l["id"]
        assert "ធៀបឌីជីថល" not in l["vo"], l["id"]                  # say សំបុត្រឌីជីថល (user 2026-12-21)


def test_titles_fit():
    import secure_scenes as S, sync_theme as T
    for k, v in S.TITLES.items():
        for s in (v if isinstance(v, list) else [v]):
            for ln in T.wrap(s, 74, 960): assert T.text(ln, 74).width < 1000, (k, ln)


def test_end_card_rules():
    import secure_scenes as S
    src = (D / "secure_scenes.py").read_text() + (D / "render_secure.py").read_text()
    assert S.TITLES["url"] == "iinvited.io"
    shown = json.dumps([S.TITLES, S.PLACEHOLDER], ensure_ascii=False)      # every string drawn on screen
    assert "app." not in shown and "localhost" not in shown and "$" not in shown
    assert "contact.PHONE" not in src and "app.iinvited" not in src


def test_only_confirmed_claims():
    """Security facts from the e-invitation session (2026-12-21): never claim what iInvited does not do."""
    import secure_scenes as S
    said = " ".join(l["vo"] for l in LINES) + json.dumps(S.TITLES, ensure_ascii=False)
    for bad in ("ពាក្យសម្ងាត់", "លេខសម្ងាត់", "ផុតកំណត់", "ឆែកអ៊ីន", "AI", "អេអាយ", "password", "PIN", "check-in",
                "ភ្លាមៗ"):                    # password/PIN, expiring links, check-in, AI; read alerts are bundled (not instant)
        assert bad not in said, bad
    assert "អែបស្ទអ័រ" in LINES[-1]["vo"] and "ផ្លេ ស្ទអ័រ" in LINES[-1]["vo"]


def test_first_frame_not_black():
    import numpy as np, render_secure as P
    tl, _ = P.timeline(P.load_vo())
    f0 = np.asarray(P.frame_at(0.0, tl)).mean(); f1 = np.asarray(P.frame_at(0.5, tl)).mean()
    assert f0 > 40 and abs(f0 - f1) < 12, (f0, f1)        # dark threat background on purpose; black would be < 10


def test_sound_cues_valid():
    """Every SFX cue phrase is a known cue of its line (a stale phrase only failed at final render before)."""
    import render_secure as P
    tl, _ = P.timeline(P.load_vo())
    assert all(0 <= t <= tl[-1]["start"] + tl[-1]["dur"] for t, _, _ in P.cues(tl))


def test_every_scene_renders():
    import render_secure as P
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
