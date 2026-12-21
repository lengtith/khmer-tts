"""Plain-assert tests for the Microcontroller lesson.   cd ad_motion && ../.venv/bin/python microcontroller/test_microcontroller.py"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640      # 9:16: clear of FB's top bar and caption/buttons


def _canvas(vert):
    import render_microcontroller as RM
    RM.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(19)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"], l["id"]
        assert not re.search(r"[A-Za-z]", l["vo"]), l["id"]          # English on screen only
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import mc_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def test_every_scene_both_canvases():
    import style as S, mc_scenes as sc
    for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
        _canvas(vert)
        try:
            for l in LINES:
                for lt in (0.0, 1.5, 5.7):
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    assert img.size == size, (l["scene"], img.size)
        finally:
            _canvas(False)


def test_no_see_through_pixels():
    import numpy as np
    import style as S, mc_scenes as sc
    for vert in (False, True):
        _canvas(vert)
        try:
            for l in LINES:
                img = S.background(0)
                sc.SCENES[l["scene"]](img, 4.5, 6.0)
                assert np.asarray(img)[..., 3].min() == 255, (vert, l["scene"])
        finally:
            _canvas(False)


def test_vertical_safe_area():
    import numpy as np
    import style as S, mc_scenes as sc
    _canvas(True)
    try:
        for l in LINES:
            for lt in (1.5, 5.0):
                base = np.asarray(S.background(0).convert("RGB")).astype(int)
                img = S.background(0)
                sc.SCENES[l["scene"]](img, lt, 6.0)
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.min() >= SAFE_TOP - 30 and rows.max() <= SAFE_BOTTOM, (l["scene"], lt, rows.min(), rows.max())
    finally:
        _canvas(False)


def test_pin_points_inside_sprite():
    import mc_scenes as sc
    from PIL import Image
    eb = Image.open(sc.ASSETS / "extension_board.png")
    mb = Image.open(sc.ASSETS / "microbit.png")
    for name, (x, y) in sc.PIN_XY.items():
        assert 0 <= x < eb.width and 0 <= y < eb.height, name
    for name, (x, y) in sc.MB_XY.items():
        assert 0 <= x < mb.width and 0 <= y < mb.height, name
    assert sc.PIN_XY["P0"][0] > sc.PIN_XY["P1"][0] > sc.PIN_XY["P2"][0]   # P0 is the right-most header


def test_parts_upscale_capped_and_big_enough():
    import mc_scenes as sc, lab_theme as T, style as S
    for vert in (False, True):
        _canvas(vert)
        try:
            for geo in (sc.solo_geo(), sc.dock_geo()):
                assert all(1.0 <= s <= T.UPSCALE_MAX for s in geo["scales"]), (vert, geo)
            assert 474 * sc.solo_geo()["s"] >= (0.35 if not vert else 0.7) * S.W     # hero reads at a glance
        finally:
            _canvas(False)


def test_scene_content_above_subtitles():
    import numpy as np
    import style as S, mc_scenes as sc, lab_theme as T
    for vert in (False, True):
        _canvas(vert)
        try:
            y_sub = T.sub_band()[0]
            for l in LINES:
                for lt in (1.5, 5.0):
                    base = np.asarray(S.background(0).convert("RGB")).astype(int)
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                    rows = np.where(diff.any(1))[0]
                    if len(rows):
                        assert rows.max() < y_sub, (vert, l["scene"], lt, rows.max(), y_sub)
        finally:
            _canvas(False)


def test_glyphs():
    import style as S, mc_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_timing_scales():
    import style as S, mc_scenes as sc
    _canvas(False)
    for name in ("gpio", "blink_steps"):
        for dur in (3.0, 9.0, 18.0):
            for f in (0.1, 0.5, 0.99):
                img = S.background(0)
                sc.SCENES[name](img, dur * f, dur)


def _inside(inner, outer):
    return inner[0] >= outer[0] and inner[1] >= outer[1] and inner[2] <= outer[2] and inner[3] <= outer[3]


def _overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def test_adc_inside_dac_outside():
    """micro:bit has a built-in ADC but NO DAC: ADC drawn on the board, DAC as a separate external block."""
    import mc_scenes as sc
    for vert in (False, True):
        _canvas(vert)
        try:
            assert _inside(sc.adc_box(), sc.mb_box()), (vert, sc.adc_box(), sc.mb_box())
            assert not _overlap(sc.dac_box(), sc.mb_box()), (vert, sc.dac_box(), sc.mb_box())
        finally:
            _canvas(False)


def test_blink_led_follows_steps():
    """Steps: 0 set P0 output, 1 ON, 2 wait, 3 OFF, 4 wait. LED is lit through ON + its wait, dark otherwise."""
    import mc_scenes as sc
    for dur in (9.0, 14.0, 20.0):
        n = 0
        for i in range(400):
            lt = dur * i / 400
            st = sc.blink_step(lt, dur)
            assert st in (0, 1, 2, 3, 4)
            assert sc.led_on(lt, dur) == (st in (1, 2)), (dur, lt, st)
            n += st == 1
        assert n > 0


def test_loop_blinks_like_the_program():
    """Loop phase: LED on 0.5 s, off 0.5 s (ON + wait, OFF + wait), like pins.digital_write_pin + pause(500)."""
    import mc_scenes as sc
    dur = 14.0
    t = sc.LOOP_START * dur + 0.01
    assert [sc.blink_step(t + k * 0.25, dur) for k in range(5)] == [1, 2, 3, 4, 1]
    assert sc.led_on(t, dur) and sc.led_on(t + 0.4, dur) and not sc.led_on(t + 0.6, dur) and sc.led_on(t + 1.0, dur)


def test_sim_clip_in_sync_with_steps():
    """The Tinkercad clip (LED first ON at SIM_T0, then every 1.0 s for 0.5 s) shows the same LED state."""
    import mc_scenes as sc
    def clip_on(t):
        return t >= sc.SIM_T0 and ((t - sc.SIM_T0) % 1.0) < 0.5
    for dur in (9.0, 14.0, 20.0):
        for i in range(1, 400):
            lt = dur * i / 400
            st = sc.sim_time(lt, dur)
            assert 0 <= st < sc.SIM_LEN, st
            e = (st - sc.SIM_T0) % 0.5
            if min(e, 0.5 - e) > 0.05:                         # skip frames right on an edge
                assert clip_on(st) == sc.led_on(lt, dur), (dur, lt, st)


def test_end_card_uses_tech_contact():
    import mc_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.PHONE in txt and contact.EMAIL not in txt


def test_layout_groups_cover_same_layout_scenes():
    import mc_scenes as sc
    g = sc.GROUP_OF
    for a, b in [("hook", "title"), ("title", "processor"), ("processor", "memory"), ("memory", "flash"), ("flash", "ram"), ("pins", "gpio"),
                 ("output", "input"), ("digital_out", "digital_in"), ("adc", "dac"), ("blink_intro", "blink_steps")]:
        assert g[a] == g[b], (a, b)


def test_flash_scene_ends_powered_like_ram_starts():
    import mc_scenes as sc
    assert sc.power_off("flash", 5.9, 6.0) == 0.0 and sc.power_off("ram", 0.0, 6.0) == 0.0
    assert sc.power_off("flash", 3.6, 6.0) == 1.0 and sc.power_off("ram", 3.6, 6.0) == 1.0


def test_ram_scene_does_not_refade_blocks():
    import mc_scenes as sc
    assert sc.blocks_alpha("ram", 0.0) == 1.0 and sc.blocks_alpha("flash", 0.0) == 0.0


def test_processor_starts_where_title_left_the_microbit():
    import mc_scenes as sc
    for vert in (False, True):
        _canvas(vert)
        try:
            a, b = sc.solo_geo()["place"], sc.processor_mb_place(0.0)
            assert all(abs(x - y) < 1e-6 for x, y in zip(a, b)), (vert, a, b)
            c = sc.chip_geo()["place"]
            assert all(abs(x - y) < 1e-6 for x, y in zip(c, sc.processor_mb_place(5.0))), (vert,)
        finally:
            _canvas(False)


def test_title_to_processor_is_a_hard_cut():
    import render_microcontroller as RM
    assert "processor" in RM.R.HARD_CUT_INTO


def test_gpio_note_is_accurate():
    """micro:bit V2: P0/P1/P2 are digital I/O AND analog inputs (ADC); no true analog output (PWM only)."""
    import mc_scenes as sc
    kh, en = sc.GPIO_NOTE
    assert en == "P0 · P1 · P2: Digital + Analog in" and "អាណាឡូក" in kh and "ឌីជីថល" in kh
    assert set(sc.GPIO_NOTE) <= set(sc.ON_SCREEN)


def test_outputs_and_vo_dir():
    import render_microcontroller as RM
    assert str(RM.out_path(False)).endswith("Video_Tutorials/Microcontroller_Video/Microcontroller_KH.mp4")
    assert str(RM.out_path(True)).endswith("Video_Tutorials/Microcontroller_Video/Microcontroller_KH_9x16.mp4")
    assert str(RM.R.VO_DIR).endswith("voices/maly/microcontroller/vo")


def test_lab_theme_applied():
    import render_microcontroller as RM, style as S, lab_theme as T
    assert S.background is T.background and RM.R.XF == T.XF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import mc_scenes as sc
    probs = []
    try:
        for vert in (False, True):
            _canvas(vert)
            for l in LINES:
                for lt in (1.0, 2.5, 4.0, 5.5):
                    T.LABELS.clear()
                    img = S.background(0)
                    sc.SCENES[l["scene"]](img, lt, 6.0)
                    for p in T.label_problems():
                        probs.append(("9:16" if vert else "16:9", l["scene"], lt) + p)
    finally:
        _canvas(False)
    assert not probs, "\n".join(map(str, sorted(set(probs))[:40]))


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, type(e).__name__, str(e)[:200])
    print("passed" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
