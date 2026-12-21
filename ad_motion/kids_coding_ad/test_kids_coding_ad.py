"""cd ad_motion && ../.venv/bin/python kids_coding_ad/test_kids_coding_ad.py"""
import json, os, pathlib, re, subprocess, sys

import numpy as np

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.pop("HORIZONTAL", None)
import render_kids_coding_ad as R  # noqa: E402
import contact  # noqa: E402

LINES = R.LINES
BRIEF = json.loads((D / "brief.json").read_text())["scenes"]
# brief text -> voice text (CHANGES.md)
REPL = [("នៅ Seksaa Tech Academy", "នៅសិក្សាថិច អាខាដឹមី"), ("អាយុ ៧ ឆ្នាំ", "អាយុ ប្រាំពីរ ឆ្នាំ"), ("LED", "អិលអ៊ីឌី"),
        ("micro:bit", "មីក្រូប៊ីត"), ("Arduino", "អាឌុយណូ"),
        ("MicroPython, Python និង C/C++", "មីក្រូផៃថុន ផៃថុន ស៊ី និងស៊ីផ្លាសផ្លាស"),
        ("០១២ ៥៥៥ ០៨០", "សូន្យ មួយ ពីរ ប្រាំ ប្រាំ ប្រាំ សូន្យ ប្រាំបី សូន្យ")]
_TL = {}


def tl():
    if not _TL:
        t, sc, total = R.timeline(R.load_vo()); R.prepare(sc); _TL.update(tl=t, sc=sc, total=total)
    return _TL["tl"], _TL["sc"], _TL["total"]


def test_vo_is_the_brief_with_only_the_listed_changes():
    for b in BRIEF:
        exp = b["vo"]
        for a, z in REPL: exp = exp.replace(a, z)
        got = " ".join(l["vo"] for l in LINES if l["brief_scene"] == b["n"])
        assert got == exp, (b["n"], got, exp)


def test_vo_rules():
    size = {}
    for l in LINES:
        assert not re.search(r"[A-Za-z0-9០-៩]", l["vo"]) and "៖" not in l["vo"], l["id"]
        size[l["chunk"]] = size.get(l["chunk"], 0) + len(l["vo"]) + 1
    assert max(size.values()) <= 400, size
    assert all(len([l for l in LINES if l["chunk"] == c]) <= 2 for c in size)


def test_cue_phrases_in_vo():
    by = {l["id"]: l["vo"] for l in LINES}
    for lid, ps in R.CUES.items():
        for p in ps: assert p in by[lid], (lid, p)
    for nm, shots in R.SHOTS.items():
        for _, cue in shots:
            if cue: assert cue[1] in by[cue[0]], cue


def test_footage_exists_and_scenes_defined():
    for nm in R.S: assert R.shot_path(nm).exists(), nm
    assert {l["scene"] for l in LINES} == set(R.SCENES) == set(R.SHOTS) == set(R.ON)
    assert not any("Digital_Discovery" in s[1] for s in R.S.values())


def test_labels_fit():
    for k, t in enumerate(R.ON["path"]):
        assert R.B.text(t, 32, R.WHITE).width < R.STEP_W - 6, t
    p1 = R.B.pill(R.ON["hook"][0], 40, R.WHITE, R.INK); p2 = R.B.pill(R.ON["hook"][1], 40, R.PINK, R.WHITE)
    assert p1.width + p2.width + R.arrow_spr().width + 28 < 920


def test_duration_budget():
    _, _, total = tl()
    assert 45 <= total <= 60, total


def test_first_frame_is_the_shot_no_fade():
    t, sc, _ = tl()
    a = np.asarray(R.frame_at(0.0, sc), np.float32); b = np.asarray(R.frame_at(0.5, sc), np.float32)
    assert a.mean() > 150 and abs(a.mean() - b.mean()) < 20, (a.mean(), b.mean())
    crop = a[990 - 300:990 + 300, 540 - 220:540 + 220]                     # footage card is there at frame 0
    assert crop.std() > 35 and np.abs(crop.mean((0, 1)) - np.array(R.CREAM)).max() > 30, crop.std()


def _all_text():
    t, sc, total = tl()
    R.TEXT_LOG.clear()
    for c in t:
        for p in np.linspace(0.05, 0.98, 12): R.frame_at(c["start"] + c["dur"] * p, sc)
    R.frame_at(total - 0.04, sc)
    return list(R.TEXT_LOG)


def test_every_on_screen_label_shown_inside_safe_area():
    log = _all_text(); shown = " | ".join(x[0] for x in log)
    for b in BRIEF:
        for lab in b["on_screen"]:
            for part in lab.split(" → "): assert part in shown, (b["n"], part)
    x0, y0, x1, y1 = R.SAFE
    for txt, a, b_, c, d in log:
        assert a >= x0 - 1 and b_ >= y0 - 1 and c <= x1 + 1 and d <= y1 + 1, (txt, a, b_, c, d)
        if d > R.RIGHT_Y: assert c <= R.RIGHT_X + 1, (txt, c, d)


def test_contact_from_contact_py():
    src = (D / "render_kids_coding_ad.py").read_text()
    assert "contact.PHONE" in src and "contact.PHONE_LABEL_KH" in src and "contact.EMAIL_TECH" in src
    assert "012" not in src and "seksaatech.com" not in src and "contact.EMAIL)" not in src
    t, sc, total = tl(); R.TEXT_LOG.clear(); R.frame_at(total - 0.1, sc)
    shown = " | ".join(x[0] for x in R.TEXT_LOG)
    assert contact.PHONE in shown and contact.PHONE_LABEL_KH in shown and contact.EMAIL_TECH in shown, shown


def test_refuses_16x9():
    r = subprocess.run([sys.executable, str(D / "render_kids_coding_ad.py")], env={**os.environ, "HORIZONTAL": "1"},
                       capture_output=True, text=True)
    assert r.returncode != 0 and "9:16 only" in r.stderr


if __name__ == "__main__":
    bad = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            try: f(); print("ok", k)
            except Exception as e: bad += 1; print("FAIL", k, repr(e)[:400])
    print("failed" if bad else "passed", bad)
