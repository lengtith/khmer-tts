import json, pathlib, re, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D)); sys.path.insert(0, str(D.parent / "margin"))
KEYS = "chaos broken does teach assess track collaborate ai who proof endcard".split()


def test_script():
    lines = json.loads((D / "script.json").read_text())
    assert [l["scene"] for l in lines] == KEYS
    assert [l["id"] for l in lines] == [f"{i:02d}" for i in range(len(KEYS))]
    vo = " ".join(l["vo"] for l in lines)
    assert "សិក្សាហាប់" in vo and "SEKSAAHUB" not in vo.upper().replace("សិក្សាហាប់", "")
    assert not re.search(r"[0-9]", vo), "VO spells numbers out"
    for banned in ("CRM", "ការបង់ប្រាក់", "មាតាបិតា"):  # CRM moved to Upvia
        assert banned not in vo and not any(banned in l["caption"] for l in lines), banned
    cap = {l["scene"]: l["caption"] for l in lines}
    assert "SEKSAAHUB" in cap["does"]
    v = {l["scene"]: l["vo"] for l in lines}
    for tool in ("Zoom", "Google Meet", "Telegram", "Excel"):
        assert tool in v["chaos"], tool                     # name their real stack
    assert "មែនទេ?" in v["broken"] and "ពិបាកដំឡើង" in v["broken"]   # "hard to set up, right?"
    assert v["does"].startswith("ហេតុអ្វីមិន")               # "why not one solution..."


def test_scenes():
    import seksaahub_scenes as P
    import scenes as M
    assert sorted(P.SCENES) == sorted(KEYS)
    assert len(M.STEP_COLORS) == 4
    assert [t[1] for t in P.TOOLS] == ["Zoom", "Google Meet", "Telegram", "Excel", "Google Drive"]
    for k in KEYS:
        for lt in (0, 3, 6):
            img = P.background(0)
            P.SCENES[k](img, lt, 6.0)
            assert img.size == (1080, 1350), k
    for l in json.loads((D / "script.json").read_text()):
        c = M.caption_bar(l["caption"])
        assert c.width <= 984 and c.height <= 3 * int(44 * 1.55) + 50, l["id"]


def test_vertical_frame():
    import seksaahub_scenes as P
    import render_margin as R
    lines = json.loads((D / "script.json").read_text())
    img = R.render_scene(lines[3], 3.0, 6.0, 0.0, P, vertical=True)
    assert img.size == (1080, 1920)
    # Reels safe area: nothing important in the bottom 350px or the top 200px
    a = np.asarray(img.convert("RGB")).astype(int)
    bg = np.asarray(P.background(0).resize((1080, 1920)).convert("RGB")).astype(int)
    diff = np.abs(a - bg).sum(2) > 30
    rows = np.where(diff.any(1))[0]
    assert rows.min() >= 200 and rows.max() <= 1920 - 350, (rows.min(), rows.max())


import numpy as np
for name, fn in list(globals().items()):
    if name.startswith("test_"):
        fn()
print("ok")
