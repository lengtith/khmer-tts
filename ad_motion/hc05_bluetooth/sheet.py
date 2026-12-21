"""Contact sheets: every scene at 0.3 / 0.6 / 0.95 of its length -> hc05_bluetooth/out/sheet/.
Ids as args (default all). The lesson is 16:9 only; VERTICAL=1 (lab/review.py) still renders, unchecked."""
import json, os, pathlib, sys
D = pathlib.Path(__file__).parent
from PIL import Image


def main():
    vert = os.environ.get("VERTICAL") == "1"
    sys.path.insert(0, str(D))
    import render_hc05_bluetooth as RC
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
    p = out / (("v_" if vert else "h_") + "_".join(ids[:3]) + ("" if len(ids) <= 3 else f"_{len(ids)}") + ".png")
    sheet.save(p); print(p)


if __name__ == "__main__":
    main()
