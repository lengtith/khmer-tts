import json, pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
from PIL import Image, ImageDraw
import scenes as S

def test_bar_fractions():
    f = S.bar_fractions()
    for k, v in {"gross": 0.65, "contrib": 0.55, "net": 0.05}.items():
        assert abs(f[k] - v) < 1e-9, (k, f[k])

def test_caption_fits():
    for l in json.loads((D / "script.json").read_text()):
        c = S.caption_bar(l["caption"])
        assert c.width <= 984, (l["id"], c.width)
        assert c.height <= 3 * int(44 * 1.55) + 50, (l["id"], c.height)

def test_mixed_script_renders():
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = S.font(52)
    assert d.textlength("Gross Margin ជាអ្វី?", font=f) > d.textlength("Gross Margin", font=f) > 0
    for w in ["Gross", "ជាអ្វី?", "ភាគរយ"]:
        assert d.textlength(w, font=f) > 0

def test_background_size():
    assert S.background(0).size == (1080, 1350)

for name, fn in list(globals().items()):
    if name.startswith("test_"):
        fn()
print("ok")
