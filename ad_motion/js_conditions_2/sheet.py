"""Contact sheets of every scene -> js_conditions_2/out/sheet/. 16:9 only, so lab/review.py's second (VERTICAL=1) call
gives more moments of the same 16:9 scenes instead of a 9:16 sheet. Args = line ids to show."""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

D = pathlib.Path(__file__).resolve().parent
second = os.environ.pop("VERTICAL", "0") == "1"
sys.path.insert(0, str(D))
from PIL import Image  # noqa: E402
import render_js_conditions_2 as RC  # noqa: E402

R = RC.R
FR = (0.12, 0.45, 0.8) if second else (0.3, 0.6, 0.95)
LINES = json.loads((D / "script.json").read_text(encoding="utf-8"))
R.load(LINES, R.durations(LINES, [len(l["vo"]) / 14.0 for l in LINES]))


def shot(a):
    i, f = a
    lt = R.DURS[i] * f
    return R.render_frame(i, lt, R.DURS[i], R.STARTS[i] + lt).convert("RGB").resize((640, 360), Image.LANCZOS)


def main():
    rows = [i for i, l in enumerate(LINES) if not sys.argv[1:] or l["id"] in sys.argv[1:]]
    out = D / "out" / "sheet"; out.mkdir(parents=True, exist_ok=True)
    jobs = [(i, f) for i in rows for f in FR]
    with ProcessPoolExecutor(6) as ex:
        ims = list(ex.map(shot, jobs))
    for p, a in enumerate(range(0, len(rows), 6)):          # 6 scenes per picture, big enough to read
        part = ims[a * 3:(a + 6) * 3]
        sheet = Image.new("RGB", (1920, 360 * (len(part) // 3)))
        for n, im in enumerate(part):
            sheet.paste(im, (n % 3 * 640, n // 3 * 360))
        f = out / f"h{'2' if second else '1'}_{p}.png"
        sheet.save(f); print(f)


if __name__ == "__main__":
    main()
