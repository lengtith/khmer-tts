"""Plain-assert tests for the pre-recording auto review.   cd ad_motion && ../.venv/bin/python lab/test_review.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import review


def _l(i, vo, chunk=0, kw=()):
    return {"id": f"{i:02d}", "scene": "s", "chunk": chunk, "vo": vo, "keywords": [list(k) for k in kw]}


def test_clean_script_has_no_problems():
    assert review.lint([_l(0, "សួស្តី។"), _l(1, "តោះចាប់ផ្តើម។")]) == []


def test_lint_catches_each_rule():
    probs = review.lint([_l(0, "ក៖ខ"), _l(1, "LED ភ្លឺ"), _l(1, "ក" * 401, chunk=2), _l(5, "តម្លៃធន់")])
    txt = "\n".join(probs)
    assert "00" in txt and "៖" in txt
    assert "Latin" in txt
    assert "chunk 2" in txt
    assert "ids" in txt                      # 05 after 01: not consecutive
    assert "រេស៊ីស្តង់" in txt              # term rule from CLAUDE.md


def test_lint_flags_missing_scene_when_known():
    probs = review.lint([_l(0, "សួស្តី។")], scenes={"other"})
    assert any("scene" in p for p in probs)


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("ok  ", n)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", n, type(e).__name__, str(e)[:200])
    print("passed" if not fails else f"{fails} failed"); sys.exit(1 if fails else 0)
