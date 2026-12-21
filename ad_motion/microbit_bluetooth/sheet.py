"""Contact sheets: every scene at 0.3 / 0.6 / 0.95 of its length -> microbit_bluetooth/out/sheet/.  Args: line ids (default all).
Durations from the real VO when it exists (voices/dara/microbit_bluetooth/vo), else estimated from the text (14 chars/s).
The lesson is 16:9 only; VERTICAL=1 (lab/review.py asks for it) renders the same scenes on a 9:16 canvas, unreviewed."""
import json, os, pathlib, sys
D = pathlib.Path(__file__).parent
from PIL import Image


def vo_secs(R, lines):
    import soundfile as sf
    out = []
    for l in lines:
        p = R.VO_DIR / f"{l['id']}.wav"
        out.append(sf.info(str(p)).duration if p.exists() else len(l["vo"]) / 14.0)
    return out


def main():
    vert = os.environ.get("VERTICAL") == "1"
    sys.path.insert(0, str(D))
    import render_microbit_bluetooth as RC
    R = RC.R
    lines = json.loads((D / "script.json").read_text())
    durs = R.durations(lines, vo_secs(R, lines))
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
