"""cd ad_motion && ../.venv/bin/python iinvited_promo/test_iinvited_promo.py"""
import json, os, pathlib, sys
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import promo_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import promo_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES), [l["scene"] for l in LINES]


def test_footage_files():
    import promo_scenes as S
    miss = [f for f, *_ in S.CLIPS.values() if not (S.REC / f).exists()]
    assert not miss, f"missing footage: {miss}"


def test_contact_from_contact_py():
    import contact
    src = (D / "promo_scenes.py").read_text()
    assert "contact.EMAIL_TECH" in src and "contact.PHONE" in src and "012" not in src
    assert contact.EMAIL_TECH == "info@seksaatech.com"


def test_no_unchecked_claims():
    txt = " ".join(l["vo"] for l in LINES) + (D / "promo_scenes.py").read_text()
    import re
    for bad in (r"\bAI\b", r"(?i)check-in", r"\$", r"(?i)reminder", "បញ្ញាសិប្បនិម្មិត"):
        assert not re.search(bad, txt), bad


def test_titles_fit():
    for h in ("1", ""):
        if h: os.environ["HORIZONTAL"] = "1"
        else: os.environ.pop("HORIZONTAL", None)
    from cinematic_theme import title
    for s in ("No learning needed.", "Pay when you love it", "Run your event", "Use Template", "Made by Khmer."):
        assert title(s, 84, weight="SemiBold").width < 1000, s


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
