"""cd ad_motion && ../.venv/bin/python iinvited_portal/test_iinvited_portal.py"""
import json, os, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
LINES = json.loads((D / "script.json").read_text())


def test_cue_phrases_in_vo():
    import portal_scenes as S
    vo = {l["id"]: l["vo"].replace(" ", "") for l in LINES}
    for lid, ps in S.CUES.items():
        for p in ps: assert p.replace(" ", "") in vo[lid], (lid, p)


def test_scenes_exist():
    import portal_scenes as S
    assert [l["scene"] for l in LINES] == list(S.SCENES), [l["scene"] for l in LINES]


def test_footage_files():
    import portal_scenes as S
    miss = [f for f, *_ in S.CLIPS.values() if not (S.REC / f).exists()]
    assert not miss, f"missing footage: {miss}"


def test_partner_logo_is_ours():
    import portal_scenes as S
    assert S.LOGO.exists() and S.LOGO.parent == D / "assets"


def test_contact_from_contact_py():
    import contact
    src = (D / "portal_scenes.py").read_text()
    assert "contact.EMAIL_TECH" in src and "contact.PHONE" in src and "012" not in src


def test_prices_match_app():
    import portal_scenes as S
    assert [p for _, p in S.TIERS] == ["$0.99", "$9.99", "$19.99"]


def test_no_unchecked_claims():
    txt = " ".join(l["vo"] for l in LINES) + (D / "portal_scenes.py").read_text().split("# ---------------------------------------------------------------- scenes")[1]
    for bad in (r"(?i)commission", r"(?i)reassign", r"(?i)one-time", r"(?i)training", "កម្រៃជើងសារ", r"\bAI\b"):
        assert not re.search(bad, txt), bad


def test_titles_fit():
    sys.path.insert(0, str(D.parent / "cinematic"))
    from cinematic_theme import title
    for s, n in (("Your own designs", 92), ("from $0.99", 124), ("No shop visit", 92), ("Your brand", 96),
                 ("BUILD FREE  ·  FROM $0.99 PER CLIENT", 38)):
        assert title(s, n, weight="SemiBold").width < 1000, s


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
