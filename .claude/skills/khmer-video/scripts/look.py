"""Close-up stills of chosen moments, to check a scene without rendering the video.
cd ad_motion && <python> ../.claude/skills/khmer-video/scripts/look.py <pkg> <out.png> scene@share [scene@share ...]
share = 0..1 of the scene's length. VERTICAL=1 for 9:16. Uses the real voice length when the wav exists."""
import importlib, json, os, pathlib, sys

AD = pathlib.Path(__file__).resolve().parents[4] / "ad_motion"


def main(pkg, out, *shots):
    if not shots:
        raise SystemExit(__doc__)
    from PIL import Image
    import soundfile as sf
    os.chdir(AD)
    sys.path[:0] = [str(AD / pkg), str(AD)]
    RC = importlib.import_module(f"render_{pkg}")
    R, vert = RC.R, os.environ.get("VERTICAL") == "1"
    lines = json.loads((AD / pkg / "script.json").read_text(encoding="utf-8"))
    wavs = [R.VO_DIR / f"{l['id']}.wav" for l in lines]
    R.set_vertical(vert)
    R.load(lines, R.durations(lines, [sf.info(str(w)).duration if w.exists() else len(l["vo"]) / 14 for w, l in zip(wavs, lines)]))
    index = {l["scene"]: i for i, l in enumerate(lines)}
    w, h, cols = (360, 640, 5) if vert else (960, 540, 2)
    cols = min(cols, len(shots))
    sheet = Image.new("RGB", (w * cols, h * -(-len(shots) // cols)))
    for n, s in enumerate(shots):
        name, _, share = s.partition("@")
        if name not in index:
            raise SystemExit(f"no scene '{name}'. Scenes: {', '.join(index)}")
        i = index[name]
        lt = R.DURS[i] * min(float(share or .5), .999)
        im = R.render_frame(i, lt, R.DURS[i], R.STARTS[i] + lt).convert("RGB").resize((w, h), Image.LANCZOS)
        sheet.paste(im, (n % cols * w, n // cols * h))
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    out = str(pathlib.Path(sys.argv[2]).resolve())
    main(sys.argv[1], out, *sys.argv[3:])
