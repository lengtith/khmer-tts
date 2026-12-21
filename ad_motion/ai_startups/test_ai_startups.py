"""cd ad_motion && ../.venv/bin/python ai_startups/test_ai_startups.py"""
import json, pathlib, re, sys

import numpy as np

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_ai as P  # noqa: E402
K = P.K
LINES = {l["id"]: l for l in json.loads((D / "script.json").read_text())}
BRIEF = json.loads((D / "brief.json").read_text())["script_scenes"]
SPOKEN = {"Update": "អាប់ដេត", "AI": "អេអាយ", "Startup": "ស្តាតអាប់", "OpenAI": "អូផិនអេអាយ", "Google": "ហ្គូហ្គល",
          "Anthropic": "អែនត្រូពិក", "Feature Bundling": "ហ្វីចឺ បាន់ឌ្លីង", "Platform": "ផ្លាតហ្វម", "ChatGPT": "ឆាតជីភីធី",
          "Gemini": "ជែមិណាយ", "Competitive Moat": "ខមភេទីធីវ មូត"}


def _norm(s):
    return re.sub(r"\s+", "", s)


def test_vo_is_the_brief_with_only_the_approved_fixes():
    for l, s in zip(LINES.values(), BRIEF):
        exp = s["dialogue_kh"].replace("៖", "").replace("«", "").replace("»", "")
        for en in sorted(SPOKEN, key=len, reverse=True): exp = exp.replace(en, SPOKEN[en])
        assert _norm(l["vo"]) == _norm(exp.replace(",", "")), l["id"]


def test_vo_rules():
    for l in LINES.values():
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]) and "៖" not in l["vo"] and len(l["vo"]) <= 400, l["id"]


def test_cue_phrases_in_vo():
    for lid, phrases in P.CUES.items():
        for ph in phrases: assert ph in LINES[lid]["vo"], (lid, ph)


def test_images_and_scenes():
    for sc, (f, *_r) in P.IMG.items(): assert (P.A / f).exists(), f
    assert {l["scene"] for l in LINES.values()} == set(P.IMG)


def test_pills_fit():
    for args in [("បើក្រុមហ៊ុនយក្សធ្វើដូចគ្នា សប្តាហ៍ក្រោយ?", "What if a giant ships it next week?", 40),
                 ("ចុះអ្នកវិញ យល់យ៉ាងណាដែរ?", "Tell us in the comments", 38)] + [(m[1], m[2], 36) for m in P.MOAT]:
        assert P.pill(*args).width < 1000, args
    for txt, size in [("អាចបញ្ចប់ Startup មួយ?", 66), ("ការប្រកួតប្រជែងក្នុងសម័យ AI", 60), ("តើអ្នកកំពុងបង្កើតមុខងារ", 60),
                      ("របាំងការពារភាពប្រកួតប្រជែង", 58), ("ភាពច្នៃប្រឌិត និងនិរន្តរភាព", 60)]:
        assert P.T(txt, size).width < 1000, txt


def test_contact_from_contact_py():
    src = (D / "render_ai.py").read_text()
    assert "contact.PHONE" in src and "contact.EMAIL_TECH" in src and "012" not in src


def test_no_fade_from_black_and_frames_render():
    tl, _ = K.timeline(P.load_vo())
    a = np.asarray(P.frame_at(0.0, tl), np.float32).mean(); b = np.asarray(P.frame_at(0.6, tl), np.float32).mean()
    assert a > 15 and a > 0.8 * b, (a, b)
    for c in tl:
        for p in (0.1, 0.5, 0.9): assert P.frame_at(c["start"] + c["dur"] * p, tl).size == (1080, 1920)


if __name__ == "__main__":
    bad = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try: f(); print("ok", k)
            except Exception as e: bad += 1; print("FAIL", k, repr(e)[:300])
    print("failed" if bad else "passed", bad)
