"""cd ad_motion && ../.venv/bin/python future_creators/test_future_creators.py"""
import json, pathlib, re, sys

import numpy as np

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_future as P  # noqa: E402
K = P.K
LINES = {l["id"]: l for l in json.loads((D / "script.json").read_text())}
BRIEF = json.loads((D / "brief.json").read_text())["video_script"]["scenes"]


def test_vo_is_the_brief_with_only_the_two_recorder_fixes():
    for l, s in zip(LINES.values(), BRIEF):
        exp = s["voiceover"].replace("សួរពួកគេថា៖", "សួរពួកគេថា").replace("១៥ ទៅ ២០ ឆ្នាំ", "ដប់ប្រាំ ទៅ ម្ភៃ ឆ្នាំ")
        assert l["vo"] == exp, l["id"]


def test_vo_rules():
    for l in LINES.values():
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]) and "៖" not in l["vo"] and len(l["vo"]) <= 400, l["id"]


def test_cue_phrases_in_vo():
    for lid, phrases in P.CUES.items():
        for ph in phrases: assert ph in LINES[lid]["vo"], (lid, ph)


def test_footage_and_scenes():
    for sc, shots in K.SHOTS.items():
        for f, s in shots: assert (K.SRC / f).exists(), f
    assert {l["scene"] for l in LINES.values()} == set(K.SHOTS)


def test_titles_fit():
    for txt, size in [("អ្នកបង្កើត ចាប់ផ្តើមពីណា?", 66), ("មិនចាំបាច់ចាប់ផ្តើមពីឧបករណ៍ថ្លៃៗ", 54),
                      ("កុមារថ្ងៃនេះ អ្នកបង្កើតថ្ងៃស្អែក", 64), ("ចាប់ផ្តើមពីការអប់រំថ្ងៃនេះ", 62)]:
        assert P.runs(txt, size).width < 1000, txt
    for kh, en in [(q[1], q[2]) for q in P.QUESTIONS]: assert P.bubble(kh, en).width < 1000


def test_contact_from_contact_py():
    src = (D / "render_future.py").read_text()
    assert "contact.PHONE" in src and "contact.EMAIL_TECH" in src and "012" not in src


def test_no_fade_from_black_and_frames_render():
    tl, _ = K.timeline(P.load_vo()); K.prepare(tl)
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
