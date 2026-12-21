"""Shared plain-assert tests for Forge2C lesson packages (16:9 only). Called by <pkg>/test_<pkg>.py."""
import importlib, json, re, sys


def run(D, pkg, mod):
    sys.path.insert(0, str(D))
    lines = json.loads((D / "script.json").read_text())
    sc = importlib.import_module(mod)
    RC = importlib.import_module(f"render_{pkg}")
    RC.set_vertical(False)
    import style as S, lab_theme as T
    import numpy as np

    def dur_of(l):
        d = len(l["vo"]) / 13.0 + 0.7 + (0.5 if l["id"] == "00" else 0)
        return d + (sc.END_HOLD if l is lines[-1] else 0)

    def t_script():
        assert [l["id"] for l in lines] == [f"{i:02d}" for i in range(len(lines))]
        by = {}
        for l in lines:
            by[l["chunk"]] = by.get(l["chunk"], 0) + len(l["vo"]) + 1
            assert "៖" not in l["vo"], l["id"]
            assert not re.search(r"[A-Za-z0-9]", l["vo"]), ("Latin/digits in VO", l["id"])
            assert not re.search(r"[០-៩]", l["vo"]), ("digits must be words", l["id"])
            for bad in ("ធន់", "ព្រិន", "ស៊ីម៉ុន"):
                assert bad not in l["vo"], (l["id"], bad)
        assert max(by.values()) <= 400, by
        chunks = [l["chunk"] for l in lines]
        assert chunks == sorted(chunks)
        assert len({l["scene"] for l in lines}) == len(lines), "one scene per line (cues map scene -> text)"

    def t_scenes_and_cues():
        for l in lines:
            assert l["scene"] in sc.SCENES, l["scene"]

    def t_render_every_scene():
        for l in lines:
            d = dur_of(l)
            for f in (0.0, 0.4, 0.97):
                img = S.background(0)
                sc.SCENES[l["scene"]](img, d * f, d)        # also checks every cue phrase (L.t asserts)
                assert img.size == (1920, 1080), (l["scene"], img.size)
                assert np.asarray(img)[..., 3].min() == 255, l["scene"]

    def t_first_frame():
        base = np.asarray(S.background(0).convert("RGB")).astype(int)
        img = S.background(0)
        sc.SCENES[lines[0]["scene"]](img, 0.0, dur_of(lines[0]))
        diff = np.abs(np.asarray(img.convert("RGB")).astype(int) - base).sum(2) > 40
        assert diff.mean() > 0.01, ("frame 0 must show the first shot", diff.mean())

    def t_glyphs():
        import inspect
        texts = [s for l in lines for kw in l["keywords"] for s in kw]
        texts += re.findall(r'"([^"]*[ក-៿][^"]*)"', inspect.getsource(sc))
        for s in texts:
            assert not S.missing_glyphs(s), s

    def t_labels():
        probs = []
        for l in lines:
            d = dur_of(l)
            for f in (0.15, 0.3, 0.45, 0.6, 0.8, 0.97):
                T.LABELS.clear()
                img = S.background(0)
                sc.SCENES[l["scene"]](img, d * f, d)
                for p in T.label_problems():
                    probs.append((l["scene"], f) + p)
        assert not probs, "\n".join(map(str, sorted(set(probs))[:40]))

    fails = 0
    for name, fn in [("script", t_script), ("scenes", t_scenes_and_cues), ("render", t_render_every_scene),
                     ("first_frame", t_first_frame), ("glyphs", t_glyphs), ("labels", t_labels)]:
        try:
            fn(); print("ok  ", name)
        except Exception as e:  # noqa: BLE001
            fails += 1; print("FAIL", name, type(e).__name__, str(e)[:2500])
    print("passed" if not fails else f"{fails} failed")
    return 1 if fails else 0
