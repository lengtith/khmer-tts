"""Write the per-package boilerplate (renderer, sheet, VO, test) for a Forge2C lesson.

cd ad_motion && ../.venv/bin/python forge2c/make_pkg.py <pkg> <scenes_module> <OutName> "<chapter scenes>"
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

RENDER = '''"""Render S4 Forge2C {pkg} (motion style 4 `lab`, 16:9 ONLY, Dara voice) with the LDR engine.

cd ad_motion && ../.venv/bin/python {pkg}/render_{pkg}.py   -> {out}_KH.mp4
  STILLS=1 / PREVIEW=1 / JOBS as in render_ldr. No fade-in from black. No subtitles (lab rule).
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c"), str(D.parent / "prog_syntax"), str(D.parent / "prog_vars"),
                str(D.parent / "l298n_driver"), str(D.parent / "arduino_uno"), str(D.parent / "microcontroller"),
                str(D.parent / "lab"), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"),
                str(D.parent), str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import lab_theme  # noqa: E402
import {mod} as scenes  # noqa: E402

_DIR = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/{out}_Video")


def out_path(vert=False):
    return _DIR / "{out}_KH.mp4"     # 16:9 only (Arduino lesson series, user 2026-12-19)


lab_theme.apply(R)
R.D = D
R.SCENES = scenes.SCENES
R.GROUP_OF = scenes.GROUP_OF
R.HARD_CUT_INTO = scenes.HARD_CUT_INTO
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {chapters!r}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / os.environ.get("VOICE", "dara") / "{pkg}" / "vo"))
R.OUT = pathlib.Path(os.environ.get("OUT", out_path()))
_base_durations = R.durations


def durations(lines, vo_secs):
    out = _base_durations(lines, vo_secs)
    out[-1] += scenes.END_HOLD          # end card holds after the last line
    return out


R.durations = durations
set_vertical = R.set_vertical

if __name__ == "__main__":
    if R.VERTICAL:
        sys.exit("{pkg} is 16:9 only: run without VERTICAL=1")
    R.OUT.parent.mkdir(parents=True, exist_ok=True)
    R.main()
'''

SHEET = '''"""Contact sheets: every scene at 0.3 / 0.6 / 0.95 of its length -> {pkg}/out/sheet/. 16:9 only; VERTICAL=1 still
renders (lab/review.py asks for it) but is not checked."""
import json, os, pathlib, sys
D = pathlib.Path(__file__).parent
from PIL import Image


def main():
    vert = os.environ.get("VERTICAL") == "1"
    sys.path.insert(0, str(D))
    import render_{pkg} as RC
    R = RC.R
    lines = json.loads((D / "script.json").read_text())
    durs = R.durations(lines, [len(l["vo"]) / 14.0 for l in lines])
    R.set_vertical(vert); R.load(lines, durs)
    out = D / "out" / "sheet"; out.mkdir(parents=True, exist_ok=True)
    tw, th = (480, 270) if not vert else (270, 480)
    ids = sys.argv[1:] or [l["id"] for l in lines]
    rows = [i for i, l in enumerate(lines) if l["id"] in ids]
    sheet = Image.new("RGB", (tw * 3, th * len(rows)))
    for r, i in enumerate(rows):
        for c, f in enumerate((0.3, 0.6, 0.95)):
            lt = durs[i] * f
            im = R.render_frame(i, lt, durs[i], R.STARTS[i] + lt).convert("RGB").resize((tw, th))
            sheet.paste(im, (c * tw, r * th))
    p = out / (("v_" if vert else "h_") + "_".join(ids[:3]) + ("" if len(ids) <= 3 else f"_{{len(ids)}}") + ".png")
    sheet.save(p); print(p)


if __name__ == "__main__":
    main()
'''

VO = '''"""Dara VO (explainer style) for S4 Forge2C {pkg} (Arduino series voice rule, user 2026-12-19).

cd ad_motion && VOICE=dara CANDS=3 ../.venv/bin/python {pkg}/{pkg}_vo.py   ONLY=2,4 to redo chunks
Same as: -m vo_style.record {pkg} {pkg} explainer. Writes voices/dara/{pkg}/vo/<id>.wav + {pkg}/out/vo_report.txt
"""
import os, pathlib, sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parent))
from vo_style.record import record  # noqa: E402

if __name__ == "__main__":
    os.environ.setdefault("VOICE", "dara")
    record(D, "{pkg}", "explainer", os.environ["VOICE"], 1234, int(os.environ.get("CANDS") or 3))
'''


TEST = '''"""Plain-assert tests for {pkg} (16:9 only).   cd ad_motion && ../.venv/bin/python {pkg}/test_{pkg}.py"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "forge2c")]
import f2_test  # noqa: E402

if __name__ == "__main__":
    sys.exit(f2_test.run(D, "{pkg}", "{mod}"))
'''


def main(pkg, mod, out, chapters):
    P = ROOT / pkg
    ch = set(chapters.split())
    files = {f"render_{pkg}.py": RENDER.format(pkg=pkg, mod=mod, out=out, chapters=ch), "sheet.py": SHEET.format(pkg=pkg),
             f"{pkg}_vo.py": VO.format(pkg=pkg), f"test_{pkg}.py": TEST.format(pkg=pkg, mod=mod)}
    for n, s in files.items():
        (P / n).write_text(s)
        print(P / n)


if __name__ == "__main__":
    main(*sys.argv[1:5])
