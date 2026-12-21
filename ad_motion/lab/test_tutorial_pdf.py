"""Tests for lab/tutorial_pdf.py (English lesson PDF next to the videos).
Run: ../.venv/bin/python lab/test_tutorial_pdf.py"""
import json, pathlib, sys, tempfile

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import tutorial_pdf as T  # noqa: E402

ROOT = D.parent
PKGS = ["prog_intro", "prog_syntax", "prog_vars", "prog_math", "prog_if", "prog_loops", "prog_fn", "prog_project"]


def test_pdf_path_sits_next_to_videos():
    p = T.pdf_path("prog_loops")
    assert p.parent.name == "Programming_Loops_Video", p
    assert p.name == "Programming_Loops_EN.pdf", p


def test_inline_markup_escapes_and_codes():
    assert T.inline("a < b & `x++`") == "a &lt; b &amp; <code>x++</code>"
    assert T.inline("**bold**") == "<b>bold</b>"


def test_ino_lines_are_sliced_from_real_sketch():
    src = T.code_text("prog_loops", {"ino": "sim/loops.ino", "lines": [9, 14]})
    assert src.splitlines()[0].strip() == "i = 0;", src
    assert "while (i < 3)" in src


def test_html_contains_sections_code_and_no_khmer():
    with tempfile.TemporaryDirectory() as td:
        h = {"lesson": 99, "title": "Test", "subtitle": "Sub", "objectives": ["Learn `if`"],
             "sections": [{"h": "Part", "blocks": [{"p": "x < 5"}, {"code": "int a = 3;"},
                                                   {"output": ["7", "10"]}, {"tip": "check ="},
                                                   {"table": [["a", "b"], ["1", "2"]]},
                                                   {"list": ["one", "two"]}]}],
             "summary": ["s"], "exercises": ["e"]}
        html = T.build_html("prog_loops", h, pathlib.Path(td))
    for s in ("Lesson 99", "Part", "x &lt; 5", "int a = 3;", "check =", "<table", "info@seksaatech.com"):
        assert s in html, s
    assert not T.KHMER.search(html)


def test_every_lesson_handout_is_valid():
    for pkg in PKGS:
        h = json.loads((ROOT / pkg / "handout.json").read_text())
        errs = T.validate(pkg, h)
        assert not errs, (pkg, errs)


def test_validate_catches_bad_frame_and_khmer():
    h = {"lesson": 1, "title": "t", "objectives": ["o"], "summary": ["s"],
         "sections": [{"h": "x", "blocks": [{"img": "sim/nope.mp4", "t": 1}, {"p": "សួស្តី"}]}]}
    errs = T.validate("prog_loops", h)
    assert any("nope.mp4" in e for e in errs), errs
    assert any("Khmer" in e for e in errs), errs


if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS", n)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", n, repr(e))
    sys.exit(1 if fails else 0)
