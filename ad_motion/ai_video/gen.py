"""Generate AI B-roll for a package from <pkg>/ai_shots.json via ComfyUI.

  cd ad_motion
  COMFY_URL=http://<pc-ip>:8188 ../.venv/bin/python -m ai_video.gen <pkg> [--only id,id] [--takes N] [--force] [--dry]
  ../.venv/bin/python -m ai_video.gen --check workflows/ltx2_t2v.json [--mode i2v]
  ../.venv/bin/python -m ai_video.gen --ping

Clips land in <pkg>/assets/ai/<id>_t<n>.mp4, audio stripped (our VO is the only voice). Every clip is logged in
<pkg>/assets/ai/ai_log.json and <pkg>/assets/SOURCES.txt. Look at every take before using it.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    __package__ = "ai_video"

from ai_video import workflow as W  # noqa: E402
from ai_video.comfy import Comfy, ComfyError  # noqa: E402

AD_MOTION = pathlib.Path(__file__).resolve().parent.parent
ROOT = AD_MOTION.parent
KHMER = re.compile(r"[\u1780-\u17FF\u19E0-\u19FF]")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_]*$")


def load_env(path=ROOT / ".env"):
    """KEY=VALUE lines from the project .env; never overrides the real environment."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def default_seed(shot_id):
    return int(hashlib.sha1(shot_id.encode()).hexdigest()[:8], 16)


def load_shots(pkg_dir):
    path = pkg_dir / "ai_shots.json"
    if not path.exists():
        raise SystemExit(f"{path} not found (see ai_video/README.md for the format)")
    data = json.loads(path.read_text())
    shots = data["shots"] if isinstance(data, dict) else data
    errs = validate(shots, pkg_dir)
    if errs:
        raise SystemExit("ai_shots.json problems:\n  " + "\n  ".join(errs))
    return shots


def validate(shots, pkg_dir):
    errs, seen = [], set()
    for i, s in enumerate(shots):
        sid = s.get("id", f"#{i}")
        if not ID_RE.match(str(sid)):
            errs.append(f"{sid}: id must be lowercase letters/digits/_")
        if sid in seen:
            errs.append(f"{sid}: duplicate id")
        seen.add(sid)
        model = s.get("model")
        if model not in W.MODELS:
            errs.append(f"{sid}: model {model!r} not in {sorted(W.MODELS)}")
            continue
        m = W.MODELS[model]
        if s.get("aspect", "16:9") not in m["sizes"]:
            errs.append(f"{sid}: aspect {s.get('aspect')!r} not in {sorted(m['sizes'])}")
        sec = s.get("seconds", 5)
        if not (0 < sec <= m["max_seconds"]):
            errs.append(f"{sid}: seconds {sec} must be 0..{m['max_seconds']} for {model} (cut longer shots in two)")
        p = s.get("prompt", "")
        if len(p.strip()) < 20:
            errs.append(f"{sid}: prompt too short - describe subject, action, camera, light")
        if KHMER.search(p + s.get("negative", "")):
            errs.append(f"{sid}: write prompts in English; Khmer text is added by our renderer, never by the model")
        if s.get("image") and not (pkg_dir / s["image"]).exists():
            errs.append(f"{sid}: image {s['image']} not found in {pkg_dir.name}/")
    return errs


def ffmpeg_silent(src, dst):
    """Copy video without audio; re-encode to H.264 mp4 if the source isn't mp4."""
    if src.suffix.lower() == ".mp4":
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-an", "-c:v", "copy", str(dst)]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-an", "-c:v", "libx264", "-crf", "16",
               "-pix_fmt", "yuv420p", str(dst)]
    subprocess.run(cmd, check=True)


def log_clip(pkg_dir, entry):
    ai_dir = pkg_dir / "assets" / "ai"
    log = ai_dir / "ai_log.json"
    items = json.loads(log.read_text()) if log.exists() else []
    items.append(entry)
    log.write_text(json.dumps(items, ensure_ascii=False, indent=2))
    src = pkg_dir / "assets" / "SOURCES.txt"
    m = W.MODELS[entry["model"]]
    line = (f"ai/{entry['file']}: AI-generated, {m['label']} via ComfyUI (local), license {m['license']}, "
            f"seed {entry['seed']}, {entry['date']}. Prompt: {entry['prompt']}\n")
    with src.open("a") as f:
        f.write(line)


def generate(pkg, *, only=None, takes=None, force=False, dry=False, client=None, log=print):
    pkg_dir = (AD_MOTION / pkg).resolve()
    if not pkg_dir.is_dir():
        raise SystemExit(f"package {pkg} not found in {AD_MOTION}")
    shots = load_shots(pkg_dir)
    if only:
        want = set(only)
        missing = want - {s["id"] for s in shots}
        if missing:
            raise SystemExit(f"--only: unknown ids {sorted(missing)}")
        shots = [s for s in shots if s["id"] in want]
    ai_dir = pkg_dir / "assets" / "ai"
    ai_dir.mkdir(parents=True, exist_ok=True)
    client = client or Comfy(os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
    made = []
    for s in shots:
        model, mode = s["model"], ("i2v" if s.get("image") else "t2v")
        m = W.MODELS[model]
        tpl = W.template_path(model, mode)
        if not tpl.exists():
            raise SystemExit(f"{s['id']}: workflow {tpl.relative_to(AD_MOTION)} missing - export it from ComfyUI "
                             "(see ai_video/README.md)")
        wf = W.load(tpl)
        errs = W.check(wf, mode)
        if errs:
            raise SystemExit(f"{tpl.name}: " + "; ".join(errs))
        w, h = W.size_for(model, s.get("aspect", "16:9"))
        frames = W.frames_for(s.get("seconds", 5), m["fps"], m["frame_step"])
        n_takes = takes or s.get("takes", 1)
        base_seed = s.get("seed", default_seed(s["id"]))
        image_name = None
        for t in range(1, n_takes + 1):
            out = ai_dir / f"{s['id']}_t{t}.mp4"
            if out.exists() and not force:
                log(f"  {out.name}: exists, skip (--force to redo)")
                continue
            seed = base_seed + t - 1
            log(f"  {s['id']} take {t}: {model} {mode} {w}x{h} {frames}f@{m['fps']} seed {seed}")
            if dry:
                continue
            if s.get("image") and image_name is None:
                image_name = client.upload_image(pkg_dir / s["image"])
            job = W.patch(wf, prompt=s["prompt"], negative=s.get("negative", ""), seed=seed, width=w, height=h,
                          frames=frames, fps=m["fps"], image=image_name, prefix=f"seksaa/{pkg}_{s['id']}_t{t}")
            hist = client.wait(client.queue(job), log=log)
            vids = client.videos(hist)
            if not vids:
                raise ComfyError(f"{s['id']}: finished but no video output (is @save a video node?)")
            fn, sub, typ = vids[-1]
            with tempfile.TemporaryDirectory() as td:
                raw = pathlib.Path(td) / fn.replace("/", "_")
                raw.write_bytes(client.download(fn, sub, typ))
                ffmpeg_silent(raw, out)
            entry = {"file": out.name, "shot": s["id"], "model": model, "mode": mode, "seed": seed,
                     "size": [w, h], "frames": frames, "fps": m["fps"], "prompt": s["prompt"],
                     "negative": s.get("negative", ""), "image": s.get("image"),
                     "workflow": tpl.name, "date": datetime.date.today().isoformat()}
            log_clip(pkg_dir, entry)
            made.append(out)
            log(f"    -> {out.relative_to(AD_MOTION)}")
    return made


def main(argv=None):
    load_env()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pkg", nargs="?")
    ap.add_argument("--only", help="comma-separated shot ids")
    ap.add_argument("--takes", type=int)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry", action="store_true", help="validate and print the plan, no ComfyUI calls")
    ap.add_argument("--check", metavar="WORKFLOW_JSON")
    ap.add_argument("--mode", default="t2v", choices=["t2v", "i2v"])
    ap.add_argument("--ping", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        p = pathlib.Path(a.check)
        if not p.exists():
            p = W.WORKFLOWS / a.check
        if not p.exists():
            raise SystemExit(f"{a.check}: not found. Export it from ComfyUI into ai_video/workflows/ "
                             "(see ai_video/README.md)")
        errs = W.check(W.load(p), a.mode)
        print("OK" if not errs else "PROBLEMS:\n  " + "\n  ".join(errs))
        return 0 if not errs else 1
    if a.ping:
        url = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")
        st = Comfy(url).ping()
        for d in st.get("devices", []):
            print(f"{url}: {d.get('name')}  VRAM free {d.get('vram_free', 0) / 2**30:.1f} GB")
        return 0
    if not a.pkg:
        ap.error("give a package, --check or --ping")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found on PATH")
    made = generate(a.pkg, only=a.only.split(",") if a.only else None, takes=a.takes, force=a.force, dry=a.dry)
    if not a.dry:
        print(f"{len(made)} clip(s) made. Look at every take before using it (hands, faces, fake logos/text).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
