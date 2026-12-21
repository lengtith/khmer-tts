"""English (LinkedIn) variant: script + no Khmer drawn on screen.  ../.venv/bin/python seksaahub/test_promo_en.py"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D)); sys.path.insert(0, str(D.parent / "margin"))
KEYS = "chaos broken does teach assess track collaborate ai who proof endcard".split()
KHMER = re.compile(r"[ក-៿]")
EN = D / "en" / "script.json"


def test_script_en():
    lines = json.loads(EN.read_text())
    assert [l["scene"] for l in lines] == KEYS
    assert [l["id"] for l in lines] == [f"{i:02d}" for i in range(len(KEYS))]
    for l in lines:
        assert not KHMER.search(l["vo"] + l["caption"]), l["id"]
    vo = " ".join(l["vo"] for l in lines)
    assert not re.search(r"[0-9]", vo), "VO spells numbers out"
    for banned in ("CRM", "payment", "parent"):  # CRM moved to Upvia
        assert banned.lower() not in (vo + " ".join(l["caption"] for l in lines)).lower(), banned
    v = {l["scene"]: l["vo"] for l in lines}
    for tool in ("Zoom", "Google Meet", "Telegram", "Excel"):
        assert tool in v["chaos"], tool
    assert "right?" in v["broken"] and "set up" in v["broken"]
    assert v["does"].startswith("So why not one")
    assert "Seksaa" in v["does"] and "demo" in v["endcard"].lower()


def test_no_khmer_drawn_in_en():
    from PIL import ImageDraw
    import seksaahub_scenes as P
    drawn = []
    orig = ImageDraw.ImageDraw.text
    def spy(self, xy, text, *a, **k):
        drawn.append(text); return orig(self, xy, text, *a, **k)
    ImageDraw.ImageDraw.text = spy
    try:
        P.LANG = "en"
        for k in KEYS:
            for lt in (0.5, 3, 6, 9):
                P.SCENES[k](P.background(0), lt, 10.0)
    finally:
        ImageDraw.ImageDraw.text = orig
        P.LANG = "kh"
    bad = sorted({t for t in drawn if KHMER.search(t)})
    assert not bad, bad


def test_captions_fit_en():
    import seksaahub_scenes  # noqa: brand override
    import scenes as M
    for l in json.loads(EN.read_text()):
        c = M.caption_bar(l["caption"])
        assert c.width <= 984 and c.height <= 2 * int(50 * 1.55) + 50, l["id"]  # two rows max


def test_chips_do_not_overlap():
    import seksaahub_scenes as P
    for ws in ([250, 230, 90], [180, 230, 90]):
        xs = P._chip_xs(ws)
        for (x0, w0), x1 in zip(zip(xs, ws), xs[1:]):
            assert x0 + w0 + 16 <= x1, (xs, ws)
        assert abs((xs[0] + xs[-1] + ws[-1]) / 2 - 540) < 1   # centred


for name, fn in list(globals().items()):
    if name.startswith("test_"):
        fn()
print("ok")
