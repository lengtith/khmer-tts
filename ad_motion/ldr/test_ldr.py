"""cd ad_motion && ../.venv/bin/python ldr/test_ldr.py  -> prints ok"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D)); sys.path.insert(0, str(D.parent)); sys.path.insert(0, str(D.parent / "margin"))
import numpy as np


def test_style():
    import style as S
    a, b = S.background(0), S.background(1.0)
    assert a.size == (1920, 1080)
    assert np.abs(np.asarray(a).astype(int) - np.asarray(b).astype(int)).sum() > 0, "particles move"
    chip = S.keyword("ធន់", "Resistance")
    assert 0 < chip.width <= 900
    assert S.keyword("ពន្លឺ").width > 0
    for lt in (0, 0.5, 3):
        img = S.background(lt)
        S.chapter_card(img, "I", "តើ LDR ជាអ្វី?", "What is an LDR?", lt)
        S.step_card(img, 3, 8, "ដាក់ LDR", lt)
        S.gold_ring(img, (900, 500), lt)
        S.vignette(img)
        assert img.size == (1920, 1080)
    assert S.logo_badge(120).height >= 120


SCENE_KEYS = ("cold_open title outline what module anatomy symbol dark light back uses ch3 parts pins "
              "tc_new tc_microbit tc_ldr tc_resistor tc_led tc_signal tc_power code sim recap endcard").split()
FOOTAGE_KEYS = "tc_new tc_microbit tc_ldr tc_resistor tc_led tc_signal tc_power sim".split()


def load_script():
    return json.loads((D / "script.json").read_text())


def test_script():
    import contact
    lines = load_script()
    assert [l["scene"] for l in lines] == SCENE_KEYS
    assert [l["id"] for l in lines] == [f"{i:02d}" for i in range(len(SCENE_KEYS))]
    ch = [l["chunk"] for l in lines]
    assert ch == sorted(ch) and set(ch) == set(range(max(ch) + 1))
    for l in lines:
        assert not re.search(r"[0-9]", l["vo"]), l["id"]
        latin = set(re.findall(r"[A-Za-z][A-Za-z:]*", l["vo"]))
        assert latin <= {"Tinkercad", "micro:bit"}, (l["id"], latin)
        for kw in l["keywords"]:
            assert len(kw) == 2 and kw[0]
    v = {l["scene"]: l["vo"] for l in lines}
    assert contact.VO_KH in v["endcard"]
    assert "ងងឹត" in v["sim"] and "ភ្លឺ" in v["sim"]


def _crop_box(seg, ts):
    import footage as F
    cx, cy, z = F.cam(seg, ts)
    w, h = 2560 / z, 1440 / z
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, z


def test_edl():
    import footage as F
    assert list(F.EDL) == FOOTAGE_KEYS
    prev = 0
    for k, seg in F.EDL.items():
        assert 140 <= seg.src_in < seg.src_out <= 290.6, k
        assert seg.src_in >= prev - 1e-6, k
        prev = seg.src_in
        assert F.seg_length(seg) > 0, k
        for (a, b, f) in seg.speed:
            assert seg.src_in <= a < b <= seg.src_out and f > 0, (k, a, b)
        steps = [seg.src_in + i * 0.1 for i in range(int((seg.src_out - seg.src_in) * 10) + 1)]
        for ts in steps:
            x0, y0, x1, y1, z = _crop_box(seg, ts)
            assert z >= 1 and x0 >= -1 and x1 <= 2561 and y1 <= 1441, (k, ts, (x0, y0, x1, y1))
            assert y0 >= 195, ("browser chrome visible", k, ts, y0)
        for (rt, x, y) in seg.rings:
            x0, y0, x1, y1, z = _crop_box(seg, rt)
            assert x0 + 20 < x < x1 - 20 and y0 + 20 < y < y1 - 20, ("ring outside crop", k, rt)
            assert z >= 1.8, ("too wide to read at ring", k, rt, z)


def test_footage_render():
    from PIL import Image
    import footage as F
    F.FRAME_SOURCE = lambda t: Image.new("RGB", (2560, 1440), "white")
    for k, seg in F.EDL.items():
        L = F.seg_length(seg)
        assert F.out_to_src(seg, L + 2) == (seg.src_out, True), k
        assert F.out_to_src(seg, 0)[0] == seg.src_in
        for lt in (0, L / 2, L + 2):
            import style as S
            img = S.background(0)
            F.SCENES[k](img, lt, L + 2)
            assert img.size == (1920, 1080), k


def test_glyphs():
    import style as S, footage as F
    texts = [kw for l in load_script() for pair in l["keywords"] for kw in pair if kw]
    texts += [seg.step[1] for seg in F.EDL.values() if seg.step] + [lab for _, lab in F.LEGEND]
    texts += F.ON_SCREEN
    for t in texts:
        assert not S.missing_glyphs(t), (t, S.missing_glyphs(t))


SCIENCE_KEYS = "cold_open title outline what module anatomy symbol dark light back uses ch3".split()


def test_science():
    import style as S, science as SC
    assert set(SCIENCE_KEYS) <= set(SC.SCENES)
    for k in SCIENCE_KEYS:
        for lt in (0, 1.5, 5):
            img = S.background(lt)
            SC.SCENES[k](img, lt, 8.0)
            assert img.size == (1920, 1080), k
    assert SC.gauge_ohms("light", 4) < SC.gauge_ohms("dark", 4)
    assert SC.gauge_ohms("back", 6) > SC.gauge_ohms("light", 6)
    art = SC.ldr_art(1.0, 0.0, 0.5)
    assert art.mode == "RGBA" and art.width > 100
    for t in SC.ON_SCREEN:
        assert not S.missing_glyphs(t), t


def test_lab():
    import style as S, lab as LB, contact
    code = "".join(t for _, t in LB.CODE)
    for must in ("P0", "≥ 200", "P1", "HIGH", "LOW", "on start", "forever", "show icon"):
        assert must in code, must
    assert [i for i, _ in LB.CODE] == [0, 1, 0, 1, 2, 1, 2]
    assert LB.PINS[0][1] == "P0" and LB.PINS[1][1] == "P1"
    lines = LB.endcard_lines()
    assert contact.PHONE in " ".join(lines) and contact.EMAIL in " ".join(lines)
    for k in ("parts", "pins", "code", "recap", "endcard"):
        for lt in (0, 2, 6):
            img = S.background(lt)
            LB.SCENES[k](img, lt, 8.0)
            assert img.size == (1920, 1080), k
    for t in LB.ON_SCREEN + [t for _, t in LB.CODE] + lines:
        assert not S.missing_glyphs(t), t


def test_render():
    import numpy as np
    import render_ldr as R, footage as F, music as M
    lines = load_script()
    assert sorted(R.SCENES) == sorted(SCENE_KEYS)
    by = {l["scene"]: i for i, l in enumerate(lines)}
    vo = [7.0] * len(lines)
    vo[by["tc_signal"]] = 2.0
    d = R.durations(lines, vo)
    assert abs(d[by["tc_signal"]] - max(2.0 + R.PAD, F.seg_length(F.EDL["tc_signal"]))) < 1e-6
    assert abs(d[by["what"]] - (7.0 + R.PAD)) < 1e-6
    assert R.durations(lines, [None] * len(lines))[by["what"]] == 6.0
    b = M.bed(3, 48000)
    assert len(b) == 144000 and np.abs(b).max() <= 0.9
    F.FRAME_SOURCE = lambda t: __import__("PIL.Image", fromlist=["Image"]).new("RGB", (2560, 1440), "white")
    R.load(lines, [6.0] * len(lines))
    a0 = np.asarray(R.render_frame(1, 0.0, 6.0, 6.0)).astype(int)
    a1 = np.asarray(R.render_frame(1, 1.0, 6.0, 7.0)).astype(int)
    assert np.abs(a0 - a1).sum() > 0
    assert R.render_frame(0, 0.0, 6.0, 0.0).size == (1920, 1080)


def test_vo_chunks():
    import ldr_vo as G
    lines = load_script()
    ch = G.chunks(lines)
    assert [l["id"] for c in ch for l in c] == [l["id"] for l in lines]
    for c in ch:
        chars = len(" ".join(l["vo"] for l in c).replace(" ", ""))
        assert chars <= 400, ("chunk too long for one clean take (skips words)", c[0]["id"], chars)


def test_photos():
    import style as S, lab as LB
    names = ["microbit", "extension_board", "resistor", "breadboard", "ldr", "led", "ldr_and_module"]
    for n in names:
        assert (S.PHOTOS / f"{n}.png").exists(), n
    assert len(LB.PART_PHOTOS) == len(LB.PARTS) == 6
    plate = S.photo_plate("microbit", 440, 220)
    assert plate.size == (440, 220) and plate.mode == "RGBA"
    cut = S.photo("ldr", 500)
    assert cut.width == 500 and cut.mode == "RGBA"


def test_vo_single_line_chunk():
    import tempfile, soundfile as sf, ldr_vo as G
    sr = 16000
    wav = np.concatenate([np.zeros(sr), 0.3 * np.sin(np.arange(2 * sr) / 5), np.zeros(sr)]).astype(np.float32)
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td)
        G.write_lines(out, [{"id": "24"}], wav, sr)
        w, _ = sf.read(out / "24.wav")
        assert 1.9 * sr < len(w) < 2.6 * sr     # leading/trailing silence trimmed, voice kept
    assert G.MAX_CPS <= 15.0


def test_split_cues():
    import render_ldr as R
    sr = 16000
    tone = lambda sec: (0.3 * np.sin(np.arange(int(sec * sr)) / 4)).astype(np.float32)
    gap = lambda sec: np.zeros(int(sec * sr), np.float32)
    w = np.concatenate([tone(1.0), gap(0.15), tone(0.8), gap(0.5), tone(1.5), gap(0.6), tone(0.7)])
    segs = R.split_cues(w, sr, 3)          # must cut at the two LONGEST pauses, in order
    assert len(segs) == 3
    lens = [len(x) / sr for x in segs]
    assert 1.9 < lens[0] < 2.3 and 1.8 < lens[1] < 2.3 and 0.8 < lens[2] < 1.2, lens
    assert abs(sum(len(x) for x in segs) - len(w)) < sr * 0.01


def test_cued_lines_fit():
    """Sentences placed at cue times never overlap and end inside their scene (needs real VO)."""
    import soundfile as sf, render_ldr as R, footage as F
    lines = load_script()
    cued = [l for l in lines if l.get("cues")]
    assert {l["scene"] for l in cued} >= {"sim", "tc_power"}
    for l in cued:
        p = R.VO_DIR / f"{l['id']}.wav"
        if not p.exists():
            continue
        w, sr = sf.read(p, dtype="float32")
        segs = R.split_cues(w, sr, len(l["cues"]))
        dur = F.seg_length(F.EDL[l["scene"]])
        end = 0.0
        for c, sg in zip(l["cues"], segs):
            assert c >= end - 1e-6, (l["scene"], "overlap at cue", c, end)
            end = c + len(sg) / sr
        assert end <= dur, (l["scene"], end, dur)


def test_vo_rejects_fast_take():
    import ldr_vo as G
    assert G.take_ok(13.0) and not G.take_ok(15.6)


def test_resistance_word():
    """User decision 2026-12-07: 'resistance' is រេស៊ីស្តង់ (not ធន់ / តម្លៃធន់), in VO and on screen."""
    import science as SC, lab as LB
    lines = load_script()
    texts = [l["vo"] for l in lines] + [k for l in lines for kw in l["keywords"] for k in kw if k]
    texts += SC.ON_SCREEN + LB.ON_SCREEN + LB.RECAP
    for t in texts:
        assert "ធន់" not in t, t
    for i in ("03", "07", "08", "09", "23"):
        assert "រេស៊ីស្តង់" in next(l["vo"] for l in lines if l["id"] == i), i


def test_photos_uncropped():
    """User rule: never crop or distort the original pictures. Every photo asset is a byte-identical copy of a
    slide-deck image, and plates show the whole image at its original aspect ratio."""
    import hashlib, style as S
    from PIL import Image
    media = D / "assets" / "pptx" / "ppt" / "media"
    originals = {hashlib.md5(f.read_bytes()).hexdigest() for f in media.iterdir()}
    for f in sorted(S.PHOTOS.glob("*.png")):
        assert hashlib.md5(f.read_bytes()).hexdigest() in originals, f"{f.name} is not an unmodified slide image"
        src = Image.open(f)
        plate = S.photo_plate(f.stem, 600, 400)
        assert plate.size == (600, 400)
        k = min((600 - 36) / src.width, (400 - 36) / src.height)
        assert int(src.width * k) <= 600 - 36 + 1 and int(src.height * k) <= 400 - 36 + 1   # fits whole, no crop
        cut = S.photo(f.stem, 300)
        assert abs(cut.height - src.height * 300 / src.width) <= 1, f.name                 # aspect kept


VW, VH, SAFE_BOTTOM, SAFE_TOP = 1080, 1920, 1660, 110


def _vertical_on():
    import style as S, footage as F
    S.set_canvas(VW, VH); F.set_layout("v")


def _vertical_off():
    import style as S, footage as F
    S.set_canvas(1920, 1080); F.set_layout("h")


def test_vertical_canvas():
    import style as S
    _vertical_on()
    try:
        assert S.background(0).size == (VW, VH)
        img = S.background(1); S.vignette(img); S.step_card(img, 3, 8, "ដោត LDR", 1.0)
        assert img.size == (VW, VH)
    finally:
        _vertical_off()
    assert S.background(0).size == (1920, 1080)


def test_vertical_scenes_safe_area():
    """Every non-footage scene has a vertical layout; nothing important in FB's bottom UI band or top bar."""
    import style as S, vertical as V
    _vertical_on()
    try:
        for k in SCENE_KEYS:
            if k in FOOTAGE_KEYS:
                continue
            assert k in V.SCENES, k
            for lt in (0, 2, 6):
                img = S.background(3); V.SCENES[k](img, lt, 8.0)
                assert img.size == (VW, VH), k
            if k in V.FULL_BLEED:      # full-frame scenery (sky/road); its text/keywords sit inside the band
                continue
            ref = np.asarray(S.background(3).convert("RGB")).astype(int)
            img = S.background(3); V.SCENES[k](img, 6.0, 8.0)
            diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - ref).sum(2) > 60
            rows = np.where(diff.mean(1) > 0.01)[0]
            assert rows.max() <= SAFE_BOTTOM and rows.min() >= SAFE_TOP, (k, rows.min(), rows.max())
    finally:
        _vertical_off()


def test_vertical_footage():
    from PIL import Image
    import style as S, footage as F
    _vertical_on()
    try:
        F.FRAME_SOURCE = lambda t: Image.new("RGB", (2560, 1440), "white")
        wx0, wy0, wx1, wy1 = F.WIN
        assert wy1 <= SAFE_BOTTOM and wy0 >= SAFE_TOP
        aspect = (wx1 - wx0) / (wy1 - wy0)
        for k, seg in F.EDL.items():
            for i in range(int((seg.src_out - seg.src_in) * 10) + 1):
                ts = seg.src_in + i * 0.1
                x0, y0, x1, y1 = F.crop_box(seg, ts)
                assert abs((x1 - x0) / (y1 - y0) - aspect) < 0.01, (k, ts)
                assert x0 >= -1 and x1 <= 2561 and y0 >= 199 and y1 <= 1441, (k, ts, (x0, y0, x1, y1))
            for (rt, x, y) in seg.rings:
                x0, y0, x1, y1 = F.crop_box(seg, rt)
                assert x0 + 20 < x < x1 - 20 and y0 + 20 < y < y1 - 20, ("ring outside vertical crop", k, rt)
            img = S.background(0); F.SCENES[k](img, 1.0, 20.0)
            assert img.size == (VW, VH)
    finally:
        _vertical_off()


CIRCUIT = (690, 360, 1460, 1200)   # micro:bit top .. breadboard wiring rows (source px)


def test_vertical_shows_whole_circuit():
    import footage as F
    _vertical_on()
    try:
        for k in ("tc_signal", "tc_power", "sim"):
            seg = F.EDL[k]
            for i in range(int((seg.src_out - seg.src_in) * 10) + 1):
                x0, y0, x1, y1 = F.crop_box(seg, seg.src_in + i * 0.1)
                assert x0 <= CIRCUIT[0] and y0 <= CIRCUIT[1] and x1 >= CIRCUIT[2] and y1 >= CIRCUIT[3], (k, i)
    finally:
        _vertical_off()


def test_chip_rows_wrap():
    import style as S, render_ldr as R
    chips = [S.keyword("សារធាតុប្រែប្រួលនឹងពន្លឺ", "Photoconductive track")] * 3
    rows = R.chip_rows(chips, 1000)
    assert sum(len(r) for r in rows) == 3
    for r in rows:
        assert sum(c.width for c in r) + 30 * (len(r) - 1) <= 1000


TESTS = [n for n in dir() if n.startswith("test_")]
if __name__ == "__main__":
    only = sys.argv[1:] or TESTS
    for n in only:
        globals()[n]()
    print("ok")
