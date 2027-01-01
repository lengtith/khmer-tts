"""Plain-assert tests.   cd ad_motion && ../.venv/bin/python js_numbers/test_js_numbers.py"""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

os.environ.pop("VERTICAL", None)
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import numpy as np  # noqa: E402
import render_js_numbers as RC  # noqa: E402
import jsnm_scenes as sc, style as S  # noqa: E402

LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
DURS = RC.durations(LINES, [len(l["vo"]) / 14.0 for l in LINES])
VOICE_ONLY = ("អ៊ីនហ្វីនីធី", "ណាន់", "រ៉ោន", "ហ្វ្លរ", "ស៊ីល", "ធូហ្វីក", "ម៉ាក់", "អាប់", "រេនដម", "ផៅ", "ស្គ្វែរ", "ផាស", "ស្វីច", "ឡេង", "មេថូដ", "ធូអាប់", "ធូឡូវើ", "អ៊ីនក្លូដ", "អ៊ីនដិច", "រីផ្លេស", "ស្ព្លីត", "ទ្រីម", "អារេ", "ថេមផ្លេត", "ប៊ែកធីក", "ផៃថុន", "ហ្វាំងសិន", "ប៉ារ៉ាម៉ែត្រ", "អាគុយម៉ង់", "រីធើន", "ឌីហ្វល", "អែរ៉ូ", "ហេឡូ", "វើល", "លូប", "វ៉ាល", "ហ្វ័រ", "ខនធីញួ", "ធ្រូ", "ប្រេក", "ណល់", "ថែបអុស", "ស្ទ្រីង", "ប៊ូលៀន", "ប្រូក្រាម", "កូដ", "ចាវ៉ា", "ហ្គេម", "ប្រោស័រ", "ហ្វម", "ស្លាយ", "ឡុកអ៊ីន", "អេនជីន", "ឌីវេឡុប", "ខ្រូម")      # English words: on screen in English (user 2026-12-23)
LOGO = (sc.W - 124, 34, sc.W - 36, 122)


def hit(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 4 and min(a[3], b[3]) - max(a[1], b[1]) > 4


def check_scene(i):
    """Text inside the frame, not on other text or the logo, every glyph in the font, opaque pixels."""
    l, dur, probs = LINES[i], DURS[i], []
    for f in np.linspace(0, .99, 12):
        sc.NOTES.clear(); img = RC.B.background((sc.W, sc.H), 0)
        sc.SCENES[l["scene"]](img, float(dur * f), float(dur))
        w = f"{l['scene']} {f:.2f}"
        if img.size != (1920, 1080) or np.asarray(img)[..., 3].min() != 255: probs.append(f"{w}: size / see-through")
        seen = [(s, b, kd) for s, b, k, kd in sc.NOTES if k > .6]
        for n, (s, b, kd) in enumerate(seen):
            if b[0] < 30 or b[2] > sc.W - 30 or b[1] < 30 or b[3] > sc.H - 25: probs.append(f"{w}: '{s}' outside {[round(x) for x in b]}")
            if kd == "kh" and S.missing_glyphs(s): probs.append(f"{w}: '{s}' missing {S.missing_glyphs(s)}")
            if any(v in s for v in VOICE_ONLY): probs.append(f"{w}: '{s}' must be in English on screen")
            if l["scene"] != "outro" and hit(b, LOGO): probs.append(f"{w}: '{s}' on the logo")
            probs += [f"{w}: '{s}' overlaps '{s2}'" for s2, b2, _ in seen[n + 1:] if hit(b, b2)]
    bad = [c for c in sc.CUES if c[1] not in sc.VO[c[0]]["vo"]]
    return probs + [f"cue {c}" for c in bad]


def test_shaping():
    from PIL import features
    assert features.check("raqm") and features.check("fribidi"), "Pillow has no Khmer text shaping (FriBiDi missing)"


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(32)]
    assert [l["scene"] for l in LINES] == list(sc.SCENES)
    assert all(kh in l["vo"] for l in LINES for kh, _ in l["keywords"])
    assert all(p in sc.VO[s]["vo"] for s, ps in sc.POPS.items() for p in ps)


def test_layout():
    with ProcessPoolExecutor(6) as ex:
        probs = [p for r in ex.map(check_scene, range(len(LINES))) for p in r]
    assert not probs, "\n" + "\n".join(probs)


def test_first_frame_is_the_title():
    sc.NOTES.clear(); sc.s_title(RC.B.background((sc.W, sc.H), 0), 0.0, DURS[0])
    assert any(s == "Numbers & Math" and k >= .99 for s, _, k, _ in sc.NOTES)


def test_pops():
    """Silent except the pops."""
    RC.R.load(LINES, DURS)
    p = RC.pops(sum(DURS) + 1, 16000)
    assert 0 < (np.abs(p) > 1e-4).mean() < .03


def test_music_plays_and_fades_out():
    if not RC.MUSIC_FILE.exists():          # not in git
        return
    RC.R.load(LINES, DURS)
    m, end = RC.song(sum(DURS) + 1, 16000), int(sum(DURS) * 16000)
    assert (np.abs(m[:end - 32000]) > 1e-3).mean() > .8 and np.abs(m[end - 1600:]).max() < 1e-3


def test_outputs():
    assert RC.R.VO_DIR.parts[-3:] == ("maly", "js_numbers", "vo") and RC.R.OUT.name == "JS_12_Numbers_Math_KH.mp4"
    assert 240 < sum(DURS) < 420, sum(DURS)


if __name__ == "__main__":
    tests, bad = [n for n in dir() if n.startswith("test_")], 0
    for n in tests:
        try: globals()[n]()
        except Exception as e:
            bad += 1; print("FAIL", n, repr(e) if not isinstance(e, AssertionError) else e, flush=True)
    print(f"passed {len(tests) - bad}, failed {bad}, length {sum(DURS):.0f}s")
    sys.exit(1 if bad else 0)
