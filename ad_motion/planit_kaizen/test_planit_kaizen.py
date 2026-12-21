"""cd ad_motion && ../.venv/bin/python planit_kaizen/test_planit_kaizen.py"""
import json, os, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import planit_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import planit_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES), [l["scene"] for l in LINES]


def test_real_planit_recordings():
    rec = D / "assets" / "rec"
    for name, evs in (("create", ("tap_title", "tap_due", "tap_tomorrow")), ("tasks", ("tick_read", "drag_push")), ("streak", ())):
        assert len(list((rec / name).glob("*.png"))) >= 1, name
        ev = json.loads((rec / f"{name}.json").read_text())["events"]
        for e in evs: assert e in ev, (name, e)


def test_vo_khmer_only_and_brand_spoken():
    for l in LINES:
        assert not re.search(r"[A-Za-z]", l["vo"]) and "៖" not in l["vo"], l["id"]
    assert sum("ផ្លែនអ៊ីត" in l["vo"] for l in LINES) >= 2


def test_no_claims_the_app_lacks():
    """PlanIt has no Kanban board / Done column / time slots (checked in labs97/plan-it, 2026-12-15)."""
    src = (D / "planit_scenes.py").read_text() + " ".join(l["screen"] for l in LINES)
    for bad in ("Kanban", "Non-Negotiables", "Done column", "morning slot", "afternoon slot"):
        assert bad not in src, bad


def test_titles_fit():
    for h in ("1", ""):
        if h: os.environ["HORIZONTAL"] = "1"
        else: os.environ.pop("HORIZONTAL", None)
        import importlib, planit_scenes as S
        importlib.reload(S.R); importlib.reload(S)
        lim = S.W - 80
        for spr in (S.kh("តាំងចិត្តខ្លាំង តែធ្វើបានតែ ៣ ថ្ងៃ?", 64, em="😩"), S.kh("ដាក់គោលដៅធំពេក = ឆាប់បោះបង់", 62),
                    S.kh("ចាប់ផ្តើមពីជំហានតូចបំផុតថ្ងៃនេះ!", 48), S.kh("ប្រើ PlanIt រៀបចំទម្លាប់តូចៗ", 54)):
            assert spr.width < (lim if not h else 1000), (h, spr.width)


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
