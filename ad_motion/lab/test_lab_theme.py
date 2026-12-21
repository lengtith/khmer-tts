"""Plain-assert tests for motion style 4 `lab`.   cd ad_motion && ../.venv/bin/python lab/test_lab_theme.py"""
import pathlib, sys, types

import numpy as np
from PIL import Image

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "clean"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402

MB = D.parent / "microcontroller" / "assets"


def _canvas(vert):
    S.set_canvas(1080, 1920) if vert else S.set_canvas(1920, 1080)


def test_background_size_and_dark():
    import lab_theme as T
    for vert in (False, True):
        _canvas(vert)
        bg = T.background(1.0)
        assert bg.size == (S.W, S.H), bg.size
        lum = np.asarray(bg.convert("L"), np.float32).mean()
        assert lum < 50, lum


def test_part_caps_upscale():
    import lab_theme as T
    _canvas(False)
    img = T.background(0.0)
    assert T.UPSCALE_MAX == 1.8
    x0, y0, s = T.part(img, MB / "microbit.png", 960, 540, 2000, lt=5.0, max_scale=5.0)
    assert abs(s - T.UPSCALE_MAX) < 1e-9, s
    x0, y0, s = T.part(img, MB / "microbit.png", 960, 540, 2000, lt=5.0)
    assert s == 1.0, s                                   # default: native


def test_part_keys_white_background():
    import lab_theme as T
    sp = T.sprite(MB / "extension_board.png", key_white=True)
    assert sp.mode == "RGBA" and sp.getpixel((0, 0))[3] == 0      # corner made transparent
    assert sp.getpixel((sp.width // 2, sp.height // 2))[3] == 255  # board body kept


def test_to_canvas_roundtrip():
    import lab_theme as T
    _canvas(False)
    img = T.background(0.0)
    place = T.part(img, MB / "microbit.png", 960, 540, 300, lt=5.0)
    assert T.to_canvas(place, (0, 0)) == (place[0], place[1])
    x, y = T.to_canvas(place, (474, 381))
    assert abs(x - (place[0] + 474 * place[2])) < 1e-6 and abs(y - (place[1] + 381 * place[2])) < 1e-6


def test_step_flow_inside_canvas():
    import lab_theme as T
    _canvas(True)
    img = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0))
    steps = [("កំណត់ P0 ជាបញ្ចេញ", "Set P0 OUTPUT"), ("បើក", "ON"), ("រង់ចាំ", "Wait 0.5 s"), ("បិទ", "OFF"),
             ("រង់ចាំ", "Wait 0.5 s"), ("ម្តងទៀត", "Repeat")]
    T.step_flow(img, steps, 2, T.flow_box(), lt=5.0)
    a = np.asarray(img)[..., 3]
    ys = np.nonzero(a.max(axis=1))[0]
    assert len(ys) and ys.min() >= 150 and ys.max() <= 1640, (ys.min(), ys.max())


def test_monitor_never_upscales():
    import lab_theme as T
    _canvas(False)
    img = T.background(0.0)
    frame = Image.new("RGB", (640, 360), (200, 200, 200))
    s = T.monitor(img, (100, 100, 1800, 1000), frame, lt=5.0)
    assert s <= 1.0, s


def test_subtitle_inside_band():
    import lab_theme as T
    text = "ដើម្បីអានសញ្ញាអាណាឡូក មីក្រូកុងត្រូល័រប្រើសៀគ្វីពិសេស ហៅថា អេឌីស៊ី។ វាប្តូររលក ទៅជាលេខ ដែលប្រូសេសស័រយល់។ មីក្រូប៊ីត មានអេឌីស៊ីនៅខាងក្នុងស្រាប់។"
    for vert in (False, True):
        _canvas(vert)
        img = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 255))
        T.subtitle(img, text, 2.0, 8.0)
        diff = np.asarray(img.convert("L")) > 0
        ys, xs = np.nonzero(diff)
        y0, y1 = T.sub_band()
        assert len(ys) and ys.min() >= y0 and ys.max() <= y1, (vert, ys.min(), ys.max(), (y0, y1))
        assert xs.min() >= 40 and xs.max() <= S.W - 40, (vert, xs.min(), xs.max())
    _canvas(False)


def test_apply_sets_hooks():
    import lab_theme as T
    _canvas(False)
    R = types.SimpleNamespace(DURS=[2.0, 2.0], _draw=lambda i, lt, dur, t: T.background(t), XF=0.0,
                              LINES=[{"vo": "សួស្តី"}, {"vo": "មីក្រូប៊ីត"}])
    T.apply(R)
    assert R.XF == T.XF and T.XF >= 0.75 and S.background is T.background
    im = R.render_frame(1, 0.2, 2.0, 2.2)
    assert im.size == (S.W, S.H)


def test_push_in_continues_within_a_group():
    """Scenes in one layout group share one camera push-in (no zoom reset at the cut); a new group starts fresh."""
    import lab_theme as T
    R = types.SimpleNamespace(LINES=[{"scene": "a"}, {"scene": "b"}, {"scene": "c"}], STARTS=[0.0, 4.0, 9.0],
                              DURS=[4.0, 5.0, 3.0], GROUP_OF={"a": "g", "b": "g"})
    assert abs(T.zoom_at(R, 0, 4.0) - T.zoom_at(R, 1, 0.0)) < 1e-9          # a -> b continuous
    assert T.zoom_at(R, 0, 0.0) == 1.0 and abs(T.zoom_at(R, 1, 5.0) - (1 + T.PUSH)) < 1e-9
    assert T.zoom_at(R, 2, 0.0) == 1.0                                         # c: own group


def test_hard_cut_into_scene_skips_dissolve():
    """A scene that continues the previous frame itself (R.HARD_CUT_INTO) is not blended with the old frame."""
    import lab_theme as T
    _canvas(False)
    red = Image.new("RGBA", (S.W, S.H), (200, 0, 0, 255))
    blue = Image.new("RGBA", (S.W, S.H), (0, 0, 200, 255))
    R = types.SimpleNamespace(DURS=[2.0, 2.0], XF=0.0, LINES=[{"vo": "", "scene": "a"}, {"vo": "", "scene": "b"}],
                              STARTS=[0.0, 2.0], _draw=lambda i, lt, dur, t: (red if i == 0 else blue).copy(),
                              HARD_CUT_INTO={"b"})
    T.apply(R)
    px = R.render_frame(1, 0.1, 2.0, 2.1).getpixel((S.W // 2, 100))
    assert px[0] < 20 and px[2] > 150, px


def _band_series(fn, ts):
    import lab_theme as T
    y0, y1 = T.sub_band()
    out = []
    for t in ts:
        img = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 255))
        fn(img, t)
        out.append(np.asarray(img.convert("L"), np.float32)[y0:y1])
    return [float(np.abs(out[k + 1] - out[k]).mean()) for k in range(len(out) - 1)]


def test_subtitle_pieces_fade_not_pop():
    """A long line shown in pieces changes gradually (no single-frame swap) at 30 fps."""
    import lab_theme as T
    _canvas(False)
    text = "ទីមួយ កំណត់ជើងភីសូន្យ ជាការបញ្ចេញ។ បន្ទាប់មក បើកអិលអ៊ីឌី រង់ចាំកន្លះវិនាទី។ រួចធ្វើម្តងទៀត ជារៀងរហូត។"
    d = _band_series(lambda img, t: T.subtitle(img, text, t, 9.0), [k / 30 for k in range(270)])
    assert max(d) < 6.0, max(d)


def test_hard_cut_keeps_subtitle_fade():
    """Even when the picture hard-cuts, the subtitle line crossfades."""
    import lab_theme as T
    _canvas(False)
    R = types.SimpleNamespace(DURS=[2.0, 2.0], XF=0.0, STARTS=[0.0, 2.0], HARD_CUT_INTO={"b"}, SUBTITLES=True,
                              LINES=[{"vo": "កុំព្យូទ័រតូចនេះ ហៅថា មីក្រូកុងត្រូល័រ។", "scene": "a"},
                                     {"vo": "បេះដូងរបស់វា គឺប្រូសេសស័រ។", "scene": "b"}],
                              _draw=lambda i, lt, dur, t: Image.new("RGBA", (S.W, S.H), (0, 0, 0, 255)))
    T.apply(R)
    def fn(img, t):
        i = 0 if t < 2.0 else 1
        img.paste(R.render_frame(i, t - R.STARTS[i], 2.0, t))
    d = _band_series(fn, [1.9 + k / 30 for k in range(20)])
    assert max(d) < 6.0, max(d)


def test_scene_change_is_gradual():
    """Across a cut the picture changes in small steps at 30 fps (no single-frame drop)."""
    import lab_theme as T
    _canvas(False)
    red = Image.new("RGBA", (S.W, S.H), (220, 40, 40, 255))
    blue = Image.new("RGBA", (S.W, S.H), (40, 40, 220, 255))
    R = types.SimpleNamespace(DURS=[3.0, 3.0], XF=0.0, STARTS=[0.0, 3.0], LINES=[{"vo": "", "scene": "a"}, {"vo": "", "scene": "b"}],
                              _draw=lambda i, lt, dur, t: (red if i == 0 else blue).copy())
    T.apply(R)
    fr = [np.asarray(R.render_frame(1, k / 30, 3.0, 3 + k / 30).convert("RGB"), np.float32) for k in range(0, 31)]
    steps = [float(np.abs(fr[k + 1] - fr[k]).mean()) for k in range(30)]
    assert max(steps) < 9, max(steps)           # red->blue is ~120 total: 0.45 s peaked at ~13 per frame


def test_lab_videos_have_no_subtitles_by_default():
    """Rule (user, 2026-12-11): lab-style videos carry no subtitle bar unless a package switches it on."""
    import lab_theme as T
    _canvas(False)
    R = types.SimpleNamespace(DURS=[3.0], XF=0.0, STARTS=[0.0], LINES=[{"vo": "បេះដូងរបស់វា គឺប្រូសេសស័រ។", "scene": "a"}],
                              _draw=lambda i, lt, dur, t: Image.new("RGBA", (S.W, S.H), (0, 0, 0, 255)))
    T.apply(R)
    y0, y1 = T.sub_band()
    band = np.asarray(R.render_frame(0, 1.5, 3.0, 1.5).convert("L"), np.float32)[y0:y1]
    assert band.max() == 0, band.max()


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, type(e).__name__, e)
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
