"""cd ad_motion && ../.venv/bin/python llm_intro/test_llm_intro.py"""
import json, pathlib, re, sys, ast
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
LINES = json.loads((D / "script.json").read_text())
SRC = (D / "llm_scenes.py").read_text()


def test_scenes_exist():
    import llm_scenes as S
    assert all(l["scene"] in S.SCENES for l in LINES) and len({l["scene"] for l in LINES}) == len(LINES)


def test_vo_rules():
    for l in LINES:
        assert len(l["vo"]) <= 400 and "៖" not in l["vo"] and not re.search(r"[A-Za-z]", l["vo"]), l["id"]
    assert sum("សិក្សាថិច" in l["vo"] for l in LINES) == 1          # brand spoken as the user spells it


def test_seksaa_tech_colours_and_contact():
    import llm_scenes as S, contact
    assert S.NAVY == (8, 43, 81) and S.GOLD == (233, 162, 48)
    assert "contact.EMAIL_TECH" in SRC and "contact.PHONE" in SRC   # contact only from contact.py
    assert "@" not in "".join(re.findall(r'"[^"]*"', SRC.split("def s_follow")[1]))


def test_on_screen_glyphs():
    """Every literal drawn with the Khmer text font must have its glyphs (no tofu boxes)."""
    sys.path[:0] = [str(D.parent / "ldr"), str(D.parent / "margin")]
    import style
    tree = ast.parse(SRC)
    calls = ("txt", "pill", "bubble", "node", "heading", "draw_text", "token_row")
    bad = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) in calls:
            for a in n.args:
                for s in ([a.value] if isinstance(a, ast.Constant) and isinstance(a.value, str) else
                          [e.value for e in getattr(a, "elts", []) if isinstance(e, ast.Constant) and isinstance(e.value, str)]):
                    if not re.search(r"[\u1780-\u17FFA-Za-z0-9]", s): continue      # pure emoji = icon arg
                    m = style.missing_glyphs(s)
                    if m: bad.append((s, m))
    import llm_scenes as S
    for _, s in S.RECAP: assert not style.missing_glyphs(s), s
    assert not bad, bad


def test_every_scene_renders_at_any_time():
    """Scenes must survive any frame time (popping text passes size 0; crashed the 2026-12-16 render)."""
    sys.path[:0] = [str(D.parent / "ldr"), str(D.parent / "margin")]
    import style, llm_scenes as S
    for vert in (False, True):
        style.set_canvas(*((1080, 1920) if vert else (1920, 1080)))
        for name, fn in S.SCENES.items():
            for i in range(60):
                lt = i * 0.05 if i < 40 else 2 + (i - 40) * 0.7
                fn(S.background(lt), lt, 15.0)


def test_logo_badge_drawn_once_after_dissolve():
    """The corner badge lives in render_llm.render_frame only (per-scene badges showed double in transitions)."""
    assert "    brand_corner(img" not in SRC
    assert "R.OVERLAY = overlay" in (D / "render_llm.py").read_text()


if __name__ == "__main__":
    fails = 0
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            try: f(); print("ok", k)
            except AssertionError as e: fails += 1; print("FAIL", k, e)
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
