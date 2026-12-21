"""cd ad_motion && ../.venv/bin/python -m pytest -q planit_dispin/test_planit_dispin.py"""
import json, pathlib, re, sys

import numpy as np

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_dispin as P  # noqa: E402
S = P.S
LINES = {l["id"]: l for l in json.loads((D / "script.json").read_text())}
BRIEF = json.loads((D / "brief.json").read_text())


def test_vo_is_the_validated_brief_word_for_word():
    assert [l["vo"] for l in LINES.values()] == [s["voiceover_khmer"] for s in BRIEF["scenes"]]


def test_cue_phrases_in_vo():
    for lid, phrases in S.CUES.items():
        for ph in phrases: assert ph.replace(" ", "") in LINES[lid]["vo"].replace(" ", ""), (lid, ph)


def test_no_latin_or_colon_in_vo():
    for l in LINES.values():
        assert not re.search(r"[A-Za-z]", l["vo"]) and "៖" not in l["vo"] and len(l["vo"]) <= 400


def test_scenes_exist():
    assert {l["scene"] for l in LINES.values()} <= set(S.SCENES)


def test_assets_and_real_screens():
    for n in ("hook", "bridge_start", "bridge_walk", "writing", "phone"): assert (S.PHOTOS / f"{n}.png").exists()
    for n in ("tasks", "pomodoro", "review"): assert S.nframes(n) > 60, n
    assert (D / "assets" / "phone_screen.json").exists() and (D / "assets" / "phone_mask.png").exists()


def test_no_fade_from_black_at_start():
    tl, _ = P.R.timeline(P.load_vo())
    a = np.asarray(P.frame_at(0.0, tl), np.float32).mean(); b = np.asarray(P.frame_at(0.6, tl), np.float32).mean()
    assert a > 15 and a > 0.8 * b, (a, b)


def test_titles_fit():
    for txt, size in [("វិន័យ គឺជាស្ពានតភ្ជាប់", 64), ("រវាងគោលដៅ និងសមិទ្ធផល", 64), ("វិន័យថ្ងៃនេះ សមិទ្ធផលថ្ងៃស្អែក", 62)]:
        assert S._trim(S.runs(txt, size)).width < 1000
    for l in LINES.values():
        for s in S.sentences(l["vo"]):
            assert len(S.wrap(s, 46, 940)) <= 2, s


def test_every_scene_renders():
    tl, _ = P.R.timeline(P.load_vo())
    for c in tl:
        for p in (0.1, 0.5, 0.9): assert P.frame_at(c["start"] + c["dur"] * p, tl).size == (1080, 1920)
