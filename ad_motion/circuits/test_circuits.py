"""Plain-assert tests for the Circuits lesson.   cd ad_motion && ../.venv/bin/python circuits/test_circuits.py"""
import hashlib, json, pathlib, re, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "microcontroller"), str(D.parent / "lab"), str(D.parent / "clean"),
                str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent), str(D.parent / "margin")]

LINES = json.loads((D / "script.json").read_text())
SAFE_TOP, SAFE_BOTTOM = 150, 1640


def _canvas(vert):
    import render_circuits as RC
    RC.set_vertical(vert)


def test_script():
    assert [l["id"] for l in LINES] == [f"{i:02d}" for i in range(16)]
    by = {}
    for l in LINES:
        by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
        assert "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert max(by.values()) <= 400, by


def test_all_scenes_exist():
    import cc_scenes as sc
    for l in LINES:
        assert l["scene"] in sc.SCENES, l["scene"]


def _each_scene(vert, lts):
    import style as S, cc_scenes as sc
    _canvas(vert)
    for l in LINES:
        for lt in lts:
            img = S.background(0)
            sc.SCENES[l["scene"]](img, lt, 6.0)
            yield l["scene"], lt, img


def test_every_scene_both_canvases_opaque():
    import numpy as np
    try:
        for vert, size in [(False, (1920, 1080)), (True, (1080, 1920))]:
            for name, lt, img in _each_scene(vert, (0.0, 1.5, 4.5)):
                assert img.size == size, (name, img.size)
                assert np.asarray(img)[..., 3].min() == 255, (vert, name, lt)
    finally:
        _canvas(False)


def test_content_in_safe_area_and_above_subtitles():
    import numpy as np
    import style as S, lab_theme as T
    try:
        for vert in (False, True):
            _canvas(vert)
            base = np.asarray(S.background(0).convert("RGB")).astype(int)
            y_sub = T.sub_band()[0]
            for name, lt, img in _each_scene(vert, (1.5, 5.0)):
                diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
                rows = np.where(diff.any(1))[0]
                if len(rows):
                    assert rows.max() < y_sub, (vert, name, lt, rows.max())
                    if vert:
                        assert rows.min() >= SAFE_TOP - 30, (name, lt, rows.min())
    finally:
        _canvas(False)


def test_glyphs():
    import style as S, cc_scenes as sc
    for l in LINES:
        for kh, en in l["keywords"]:
            assert not S.missing_glyphs(kh) and not S.missing_glyphs(en or ""), (l["id"], kh, en)
    for s in sc.ON_SCREEN:
        assert not S.missing_glyphs(s), s


def test_assets_unmodified_and_bad_figures_unused():
    import cc_scenes as sc
    rows = [r for r in (D / "assets" / "SOURCES.txt").read_text().splitlines() if re.match(r"^[0-9a-f]{64}\s", r)]
    assert rows
    for r in rows:
        h, name = r.split(None, 1)
        assert hashlib.sha256((D / "assets" / name).read_bytes()).hexdigest() == h, name
    src = (D / "cc_scenes.py").read_text()
    for bad in ("figure_9", "figure_13", "figure_14"):
        assert bad not in src, bad


def test_sim_clips_match_the_story():
    """correct.mp4: LED lit; reversed.mp4: LED dark (pixel check on the LED head)."""
    import numpy as np, cc_scenes as sc
    lit = np.asarray(sc.clip_frame("correct", 2.0))[50:110, 450:520].astype(int)
    dark = np.asarray(sc.clip_frame("reversed", 2.0))[50:110, 1200 - 740:1270 - 740].astype(int)
    assert (lit[..., 0] - lit[..., 1]).mean() > (dark[..., 0] - dark[..., 1]).mean() + 15
    assert lit.mean() > dark.mean() + 15


def test_schematic_current_flows_plus_to_minus():
    """Dots start at the battery + terminal and end at its − terminal (conventional current)."""
    import cc_scenes as sc
    _canvas(False)
    loop = sc.schematic_loop(sc.schem_box())
    plus, minus = sc.battery_terminals(sc.schem_box())
    assert loop[0] == plus and loop[-1] == minus


def test_end_card_uses_tech_contact():
    import cc_scenes as sc, contact
    txt = " ".join(sc.end_lines())
    assert contact.EMAIL_TECH in txt and contact.EMAIL not in txt


def test_outputs_and_vo_dir():
    import render_circuits as RC
    assert str(RC.out_path(False)).endswith("Video_Tutorials/Circuits_Video/Circuits_KH.mp4")
    assert str(RC.out_path(True)).endswith("Video_Tutorials/Circuits_Video/Circuits_KH_9x16.mp4")
    assert str(RC.R.VO_DIR).endswith("voices/maly/circuits/vo")


def test_lab_theme_applied_with_groups():
    import render_circuits as RC, style as S, lab_theme as T, cc_scenes as sc
    assert S.background is T.background and RC.R.GROUP_OF is sc.GROUP_OF


def test_labels_inside_canvas_and_not_overlapping():
    """Every visible label (chips, callouts, title chip, monitor tag, badges) is fully on screen and no two overlap."""
    import style as S, lab_theme as T
    import cc_scenes as sc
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
