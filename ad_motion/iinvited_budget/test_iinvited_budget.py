"""cd ad_motion && ../.venv/bin/python iinvited_budget/test_iinvited_budget.py"""
import json, os, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent)]
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import budget_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import budget_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES)


def test_footage_and_assets():
    import budget_scenes as S
    miss = [f for f, *_ in S.CLIPS.values() if not (S.REC / f).exists()]
    assert not miss, f"missing footage: {miss}"
    for p in (S.PAPER, S.CTA, D / "assets" / "paper_rows.json"): assert p.exists(), p


def test_paper_list_matches_script():
    rows = json.loads((D / "assets" / "paper_rows.json").read_text())
    spec = json.loads((D.parent.parent / "temp/adds_pay/event_prepar.valid.script.json").read_text())
    exp = next(s for s in spec["scenes"] if "sample_expenses" in s)
    assert len(rows) == 13 and sum(r["amount"] for r in rows) == exp["total_expense"] == 25850
    assert [r["amount"] for r in rows] == [x["amount"] for x in exp["sample_expenses"]]
    assert any(r["item"] == "ថតរូប និងវីដេអូ" for r in rows)        # user's 13th item (2026-12-16)


def test_vo_numbers_spelled_and_no_latin():
    for l in LINES:
        assert not re.search(r"[0-9០-៩A-Za-z]", l["vo"]), l["id"]
        assert len(l["vo"]) <= 400 and "៖" not in l["vo"]


def test_contact_from_contact_py():
    src = (D / "budget_scenes.py").read_text()
    assert "contact.PHONE" in src and "012" not in src


def test_dev_link_blurred_and_no_dev_prices():
    import budget_scenes as S
    assert "send" in S.CLIPS and S.LINK_BOX[1] < 0.785 < S.LINK_BOX[3]
    assert "d9dbf13f" in (D / "make_cta.py").read_text()          # end card = photo with the REAL screen pasted in


def test_khmer_titles_fit():
    from cinematic_theme import title
    for s, size in (("គណនាសរុបដោយស្វ័យប្រវត្តិ", 56), ("ទាំងអស់ក្នុងកម្មវិធីតែមួយ", 68), ("ចុងភៅ ៥០ តុ   $10,000", 64),
                    ("ធៀប  ·  ភ្ញៀវ  ·  ចំណងដៃ  ·  ចំណាយ", 46)):
        assert title(s, size, weight="SemiBold").width < 1000, s


def test_every_scene_renders():
    import render_budget as P
    tl, _ = P.R.timeline(P.load_vo())
    for c in tl:
        for f in (0.0, 0.5, 0.999): P.frame_at(c["start"] + c["dur"] * f, tl)


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
