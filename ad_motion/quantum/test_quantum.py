"""Plain-assert tests for style 6 `quantum`.   cd ad_motion && ../.venv/bin/python quantum/test_quantum.py"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D)]
import quantum_theme as Q  # noqa: E402

VO = json.loads((D.parent / "elec_units" / "script.json").read_text())


def test_phrase_times_cover_the_line():
    for l in VO:
        t = Q.phrase_times(l["vo"], 7.0)
        assert len(t) == len(Q.phrases(l["vo"])) and t[0][0] == 0 and abs(t[-1][1] - 7.0) < 1e-6
        assert all(a < b for a, b in t) and all(t[i][1] == t[i + 1][0] for i in range(len(t) - 1))


def test_caption_pages_in_order_and_fit_two_rows():
    for size, maxw in ((40, 900), (40, 1500)):
        for l in VO:
            pages = Q.caption_pages(l["vo"], maxw, size)
            assert [i for p in pages for i in p] == list(range(len(Q.phrases(l["vo"])))), l["id"]
            ps = Q.phrases(l["vo"])
            for p in pages:
                spr = Q.caption_sprite(tuple(ps[k] for k in p), 0, maxw, size)
                assert spr.height < size * 6, (l["id"], spr.size)          # at most 2 rows
                assert spr.width <= maxw + size * 3


def test_draw_caption_highlights_current_phrase():
    from PIL import Image
    l = VO[0]
    im = Q.background((1080, 1920)).copy()
    Q.draw_caption(im, 0.2, l["vo"], 6.0, 540, 1500, 900)
    arr = __import__("numpy").asarray(im.convert("RGB"))[1350:1650]
    yellow = ((arr[..., 0] > 230) & (arr[..., 1] > 180) & (arr[..., 2] < 80)).sum()
    assert yellow > 200, yellow
    blank = Q.background((1080, 1920)).copy(); Q.draw_caption(blank, 9.0, l["vo"], 6.0, 540, 1500, 900)
    assert blank.tobytes() == Q.background((1080, 1920)).tobytes()          # nothing after the line


def test_sprites_render():
    assert Q.tank(220, 300, 140).size[0] == 220
    assert Q.valve(80, 50).mode == "RGBA" and Q.water_wheel(160, 30).mode == "RGBA"
    assert Q.battery(300).height > 300 and Q.bulb(160, 0.8).mode == "RGBA" and Q.resistor(200).mode == "RGBA"
    assert Q.pill("Volt (V)").mode == "RGBA" and Q.qchip(1, "Volt", Q.BLUE).mode == "RGBA"
    assert Q.check_row("V", 600).mode == "RGBA" and Q.handle_badge().mode == "RGBA"
    assert Q.background((1920, 1080)).size == (1920, 1080)


def test_dark_background_and_no_subtitles():
    """User 2026-12-12: style 6 uses a black background and no subtitles."""
    import numpy as np
    assert np.asarray(Q.background((1080, 1920)).convert("L")).mean() < 45
    assert sum(Q.INK) > 600 and sum(Q.PANEL) < 200            # light text on dark panels
    import render_quantum as E
    assert E.SUBTITLES is False


def test_tighten_shortens_long_pauses_only():
    import numpy as np
    import render_quantum as E
    sr = 16000
    tone = lambda s: 0.3 * np.sin(np.arange(int(s * sr)) * 2 * np.pi * 200 / sr)
    w = np.concatenate([tone(1), np.zeros(int(0.8 * sr)), tone(1), np.zeros(int(0.15 * sr)), tone(1)]).astype(np.float32)
    out = E.tighten(w, sr)
    assert abs(len(out) / sr - (3 + 0.2 + 0.15)) < 0.06, len(out) / sr      # 0.8 s gap -> 0.2 s, 0.15 s gap kept


def test_tiny_tank_does_not_crash():
    """A tank popping in from scale ~0 (hook teaser) must render, not raise."""
    for w in (1, 2, 5, 12):
        assert Q.tank(w, w * 2, 150).mode == "RGBA"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            f()
    print("ok")
