"""cd ad_motion && ../.venv/bin/python iinvited_web/test_iinvited_web.py"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import web_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import web_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES)


def test_vo_rules():
    for l in LINES:
        assert not re.search(r"[0-9០-៩A-Za-z]", l["vo"]), l["id"]
        assert len(l["vo"]) <= 400 and "៖" not in l["vo"], l["id"]
        assert "ធៀបឌីជីថល" not in l["vo"], l["id"]                  # say សំបុត្រឌីជីថល (user 2026-12-21)


def test_titles_fit():
    import web_scenes as S, sync_theme as T
    for k, v in S.TITLES.items():
        for s in (v if isinstance(v, list) else [v]):
            for ln in T.wrap(s, 74, 960): assert T.text(ln, 74).width < 1000, (k, ln)


def test_end_card_rules():
    import web_scenes as S
    src = (D / "web_scenes.py").read_text() + (D / "render_web.py").read_text()
    assert S.TITLES["url"] == "iinvited.io"
    shown = json.dumps([S.TITLES, S.PLACEHOLDER], ensure_ascii=False)      # every string drawn on screen
    assert "app." not in shown and "localhost" not in shown and "$" not in shown
    assert "contact.PHONE" not in src and "app.iinvited" not in src


def test_layouts_continuous():
    """Each scene starts where the previous one ended: no device jumps at scene boundaries."""
    import web_scenes as S, render_web as P
    tl, _ = P.timeline(P.load_vo())
    for i in range(1, len(tl)):
        a = S.layout(LINES[i - 1]["scene"], tl[i - 1]["dur"], tl[i - 1]); b = S.layout(LINES[i]["scene"], 0.0, tl[i])
        for n in a:
            for j in range(4): assert abs(a[n][j] - b[n][j]) < 1e-6, (i, n, a[n], b[n])


def test_first_frame_not_black():
    import numpy as np, render_web as P
    tl, _ = P.timeline(P.load_vo())
    f0 = np.asarray(P.frame_at(0.0, tl)).mean(); f1 = np.asarray(P.frame_at(0.5, tl)).mean()
    assert f0 > 150 and abs(f0 - f1) < 12, (f0, f1)


def test_every_scene_renders():
    import render_web as P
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
