"""Contact sheets: every scene at 0.3 / 0.6 / 0.95 of its length (VERTICAL=1, review's second call: 0.0 / 0.45 / 0.8), 16:9 only
-> css/lesson4/background/out/sheet/. Six scenes per sheet; scenes are drawn in parallel."""
import json, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from PIL import Image

TW, TH, ROWS = 640, 360, 6


def row(job):
    i, times = job
    import render_background as RC, soundfile as sf
    R = RC.R
    lines = json.loads((D / "script.json").read_text(encoding="utf-8"))
    durs = R.durations(lines, [sf.info(str(R.VO_DIR / f"{l['id']}.wav")).duration for l in lines])
    R.set_vertical(False); R.load(lines, durs)
    im = Image.new("RGB", (TW * 3, TH))
    for c, f in enumerate(times):
        lt = durs[i] * f
        im.paste(R.render_frame(i, lt, durs[i], R.STARTS[i] + lt).convert("RGB").resize((TW, TH), Image.LANCZOS), (c * TW, 0))
    return im


def main():
    second = os.environ.get("VERTICAL") == "1"
    lines = json.loads((D / "script.json").read_text(encoding="utf-8"))
    os.environ["VERTICAL"] = "0"                      # the scenes are 16:9 only
    ids = sys.argv[1:] or [l["id"] for l in lines]
    idx = [i for i, l in enumerate(lines) if l["id"] in ids]
    out = D / "out" / "sheet"; out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
        rows = list(ex.map(row, [(i, (0.0, 0.45, 0.8) if second else (0.3, 0.6, 0.95)) for i in idx]))
    for a in range(0, len(rows), ROWS):
        part = rows[a:a + ROWS]
        sheet = Image.new("RGB", (TW * 3, TH * len(part)))
        for r, im in enumerate(part):
            sheet.paste(im, (0, r * TH))
        p = out / f"{'b' if second else 'a'}_{lines[idx[a]]['id']}.png"
        sheet.save(p); print(p)


if __name__ == "__main__":
    main()
