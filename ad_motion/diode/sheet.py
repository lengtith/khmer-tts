"""Contact sheet: every scene at 3 moments, 16:9 and 9:16.  cd ad_motion && ../.venv/bin/python diode/sheet.py [scene ...]"""
import json, pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
import render_diode as RD  # noqa: E402
import style as S, diode_scenes as sc  # noqa: E402
from PIL import Image

lines = json.loads((D / "script.json").read_text())
only = set(sys.argv[1:])
out = D / "out" / "sheet"; out.mkdir(parents=True, exist_ok=True)
for vert in (False, True):
    RD.set_vertical(vert)
    for l in lines:
        if only and l["scene"] not in only:
            continue
        dur = 6.0
        frames = []
        for f in (0.3, 0.6, 0.95):
            img = S.background(0)
            sc.SCENES[l["scene"]](img, f * dur, dur)
            frames.append(img.convert("RGB").resize((img.width // 3, img.height // 3)))
        w, h = frames[0].size
        sheet = Image.new("RGB", (w * 3 + 20, h), (255, 255, 255))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * (w + 10), 0))
        sheet.save(out / f"{l['id']}_{l['scene']}_{'v' if vert else 'h'}.png")
print("ok", out)
