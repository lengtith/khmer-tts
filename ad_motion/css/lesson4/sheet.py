"""Contact sheets: every scene at 0.3 / 0.6 / 0.95 of its length, 16:9 -> css/lesson4/out/sheet/."""
import json, os, pathlib, subprocess, sys
D = pathlib.Path(__file__).parent
from PIL import Image

def main():
    vert = os.environ.get("VERTICAL") == "1"
    sys.path.insert(0, str(D))
    import render_lesson4 as RC, soundfile as sf
    R = RC.R
    lines = json.loads((D / "script.json").read_text(encoding="utf-8"))
    durs = R.durations(lines, [sf.info(str(RC.R.VO_DIR / f"{l['id']}.wav")).duration for l in lines])
    R.set_vertical(vert); R.load(lines, durs)
    out = D / "out" / "sheet"; out.mkdir(parents=True, exist_ok=True)
    tw = 480 if not vert else 270
    th = 270 if not vert else 480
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
