"""Generate AI B-roll and lip-synced presenter clips for a package from <pkg>/ai_shots.json.

  yarn ai:gen <pkg> --dry                 plan: where each shot runs (4090 / fal.ai) and what it costs
  yarn ai:gen <pkg>                       run (stops before spending more than AI_BUDGET_USD, default 5)
  yarn ai:gen <pkg> --only a,b --takes 2 --force --model ltx2 --yes
  yarn ai:check ltx2_t2v.json [--mode i2v|s2v]     yarn ai:ping     yarn ai:probe kling3

Backends: "comfy" models run on the GPU PC (COMFY_URL), "fal" models on fal.ai (FAL_KEY). Clips land in
<pkg>/assets/ai/<id>_t<n>.mp4, always silent (our Khmer VO is the only voice). Lip-sync shots also get
<id>_t<n>_preview.mp4 with the VO, to check the mouth by eye. Every clip is logged in assets/ai/ai_log.json and
assets/SOURCES.txt. Look at every take before using it.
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

from ai_video import audio as A  # noqa: E402
from ai_video import fal as F  # noqa: E402
from ai_video import workflow as W  # noqa: E402
from ai_video.comfy import Comfy, ComfyError  # noqa: E402

AD_MOTION = pathlib.Path(__file__).resolve().parent.parent
ROOT = AD_MOTION.parent
KHMER = re.compile(r"[\u1780-\u17FF\u19E0-\u19FF]")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_]*$")
IMAGE_KEYS = ("image_url", "start_image_url", "first_frame_url", "input_image_url")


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
    return int(hashlib.sha1(shot_id.encode()).hexdigest()[:8], 16) % 2_000_000_000


# ---------- shot list ----------
def read_shots(pkg_dir):
    path = pkg_dir / "ai_shots.json"
    if not path.exists():
        raise SystemExit(f"{path} not found (see ai_video/README.md for the format)")
    data = json.loads(path.read_text())
    return (data, data["shots"]) if isinstance(data, dict) else ({}, data)


def vo_dir(pkg_dir, data):
    """Folder with the package's per-line VO wavs (<id>.wav)."""
    if data.get("vo"):
        return (AD_MOTION / data["vo"]).resolve()
    found = sorted(p for p in (AD_MOTION / "voices").glob(f"*/{pkg_dir.name}/vo") if p.is_dir())
    if len(found) == 1:
        return found[0]
    if not found:
        return None
    raise SystemExit(f"several VO folders for {pkg_dir.name}: {[str(p.relative_to(AD_MOTION)) for p in found]}; "
                     'set "vo": "voices/<voice>/<name>/vo" in ai_shots.json')


def audio_for(shot, pkg_dir, vdir):
    if shot.get("audio"):
        return pkg_dir / shot["audio"]
    if shot.get("line") is not None:
        if vdir is None:
            return None
        return vdir / f"{shot['line']}.wav"
    return None


def mode_of(m, shot):
    if m.get("lipsync"):
        return "s2v"
    return "i2v" if shot.get("image") else "t2v"


def validate(shots, pkg_dir, vdir=None, model_override=None):
    errs, seen = [], set()
    for i, s in enumerate(shots):
        sid = s.get("id", f"#{i}")
        if not ID_RE.match(str(sid)):
            errs.append(f"{sid}: id must be lowercase letters/digits/_")
        if sid in seen:
            errs.append(f"{sid}: duplicate id")
        seen.add(sid)
        model = model_override or s.get("model")
        if model not in W.MODELS:
            errs.append(f"{sid}: model {model!r} not in {sorted(W.MODELS)}")
            continue
        m = W.MODELS[model]
        if s.get("talk") and not m.get("lipsync"):
            errs.append(f"{sid}: talking shot needs a lip-sync model "
                        f"({', '.join(k for k, v in W.MODELS.items() if v.get('lipsync'))})")
        if m.get("lipsync"):
            if not s.get("image"):
                errs.append(f"{sid}: lip-sync needs \"image\" (the presenter photo)")
            if s.get("line") is None and not s.get("audio"):
                errs.append(f"{sid}: lip-sync needs \"line\" (VO line id) or \"audio\"")
        if m["backend"] == "comfy" and s.get("aspect", "16:9") not in m["sizes"]:
            errs.append(f"{sid}: aspect {s.get('aspect')!r} not in {sorted(m['sizes'])}")
        if m["backend"] == "fal" and s.get("aspect", "16:9") not in ("16:9", "9:16", "1:1"):
            errs.append(f"{sid}: aspect {s.get('aspect')!r} must be 16:9, 9:16 or 1:1")
        if "seconds" in s and not m.get("lipsync") and not (0 < s["seconds"] <= m["max_seconds"]):
            errs.append(f"{sid}: seconds {s['seconds']} must be 0..{m['max_seconds']} for {model} "
                        "(cut longer shots in two)")
        p = s.get("prompt", "")
        if not m.get("lipsync") and len(p.strip()) < 20:
            errs.append(f"{sid}: prompt too short - describe subject, action, camera, light")
        if KHMER.search(p + s.get("negative", "")):
            errs.append(f"{sid}: write prompts in English; Khmer text is added by our renderer, never by the model")
        if s.get("image") and not (pkg_dir / s["image"]).exists():
            errs.append(f"{sid}: image {s['image']} not found in {pkg_dir.name}/")
        if s.get("line") is not None or s.get("audio"):
            a = audio_for(s, pkg_dir, vdir)
            if a is None:
                errs.append(f"{sid}: no VO folder found for line {s['line']} (record the VO first, or set \"vo\")")
            elif not a.exists():
                errs.append(f"{sid}: audio {a} not found")
    return errs


def plan(pkg_dir, shots, vdir, takes=None, model_override=None):
    """One entry per take: where it runs, its length and its cost."""
    jobs = []
    for s in shots:
        model = model_override or s["model"]
        m = W.MODELS[model]
        mode = mode_of(m, s)
        a = audio_for(s, pkg_dir, vdir)
        note = ""
        if m.get("lipsync"):
            sec = A.duration(a)
        elif a is not None:
            d = A.duration(a)
            sec = min(d, m["max_seconds"])
            if d > m["max_seconds"]:
                note = f"line is {d:.1f}s, clip {sec:.0f}s: add more shots for this line"
        else:
            sec = s.get("seconds", 5)
        res = s.get("resolution", m.get("resolution"))
        bill = max(sec, m.get("min_audio_seconds", 0)) if m.get("lipsync") else sec
        if m.get("durations") and not m.get("lipsync"):   # endpoint only takes fixed lengths: billed rounded up
            bill = next((d for d in m["durations"] if d >= sec - 1e-6), m["durations"][-1])
        n = takes or s.get("takes", 1)
        base = s.get("seed", default_seed(s["id"]))
        for t in range(1, n + 1):
            jobs.append({"shot": s, "model": model, "mode": mode, "take": t, "seed": base + t - 1,
                         "seconds": round(sec, 2), "audio": a, "resolution": res,
                         "cost": F.cost(m, bill, res), "note": note})
    return jobs


# ---------- output ----------
def ffmpeg_silent(src, dst, seconds=None):
    """Video only (no audio), H.264 mp4; trimmed to `seconds` when given."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src)]
    if seconds:
        cmd += ["-t", f"{seconds:.3f}"]
    if src.suffix.lower() == ".mp4" and not seconds:
        cmd += ["-an", "-c:v", "copy", str(dst)]
    else:
        cmd += ["-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(dst)]
    subprocess.run(cmd, check=True)


def mux_preview(video, audio_path, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio_path), "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", str(dst)], check=True)


def concat(parts, dst):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f.name, "-an",
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(dst)], check=True)
    os.unlink(f.name)


def log_clip(pkg_dir, entry):
    ai_dir = pkg_dir / "assets" / "ai"
    log = ai_dir / "ai_log.json"
    items = json.loads(log.read_text()) if log.exists() else []
    items.append(entry)
    log.write_text(json.dumps(items, ensure_ascii=False, indent=2))
    m = W.MODELS[entry["model"]]
    where = "fal.ai" if m["backend"] == "fal" else "ComfyUI (local)"
    what = "AI lip-sync of our VO line " + str(entry.get("line")) if m.get("lipsync") else "AI-generated"
    line = (f"ai/{entry['file']}: {what}, {m['label']} via {where}, license {m['license']}, seed {entry['seed']}, "
            f"{entry['date']}. Prompt: {entry['prompt'] or '-'}\n")
    with (pkg_dir / "assets" / "SOURCES.txt").open("a") as f:
        f.write(line)


# ---------- backends ----------
def run_comfy(job, pkg, pkg_dir, client, tmp, log):
    s, m, model, mode = job["shot"], W.MODELS[job["model"]], job["model"], job["mode"]
    tpl = W.template_path(model, mode)
    if not tpl.exists():
        raise SystemExit(f"{s['id']}: workflow ai_video/workflows/{tpl.name} missing - export it from ComfyUI "
                         "(see ai_video/README.md)")
    wf = W.load(tpl)
    errs = W.check(wf, mode)
    if errs:
        raise SystemExit(f"{tpl.name}: " + "; ".join(errs))
    w, h = W.size_for(model, s.get("aspect", "16:9"))
    image = client.upload_image(pkg_dir / s["image"]) if s.get("image") else None

    def one(seconds, audio_name, prefix):
        frames = W.frames_for(seconds, m["fps"], m["frame_step"])
        job_wf = W.patch(wf, prompt=s.get("prompt", ""), negative=s.get("negative", ""), seed=job["seed"],
                         width=w, height=h, frames=frames, fps=m["fps"], image=image, audio=audio_name,
                         prefix=prefix)
        hist = client.wait(client.queue(job_wf), log=log)
        vids = client.videos(hist)
        if not vids:
            raise ComfyError(f"{s['id']}: finished but no video output (is @save a video node?)")
        fn, sub, typ = vids[-1]
        raw = tmp / f"{prefix.replace('/', '_')}_{fn.replace('/', '_')}"
        raw.write_bytes(client.download(fn, sub, typ))
        return raw

    prefix = f"seksaa/{pkg}_{s['id']}_t{job['take']}"
    if mode != "s2v":
        return one(job["seconds"], None, prefix)
    # lip-sync: split the VO line at quiet points into pieces the model can do, then join them
    total = A.duration(job["audio"])
    cuts = A.split_points(A.rms_frames(job["audio"]), total, m["max_seconds"])
    parts = []
    for k, (a0, a1) in enumerate(A.segments(total, cuts)):
        seg = tmp / f"seg{k}.wav"
        A.extract(job["audio"], seg, a0, a1)
        log(f"    piece {k + 1}/{len(cuts) + 1}: {a0:.1f}-{a1:.1f}s")
        raw = one(a1 - a0, client.upload_image(seg), f"{prefix}_p{k}")
        fixed = tmp / f"part{k}.mp4"
        ffmpeg_silent(raw, fixed, a1 - a0)
        parts.append(fixed)
    joined = tmp / "joined.mp4"
    concat(parts, joined)
    return joined


def run_fal(job, pkg_dir, client, tmp, log):
    s, m, mode = job["shot"], W.MODELS[job["model"]], job["mode"]
    endpoint = m["endpoints"].get(mode)
    if not endpoint:
        raise SystemExit(f"{s['id']}: {job['model']} has no {mode} endpoint")
    if not m.get("verified", {}).get(mode, False):
        log(f"    note: {endpoint} is not verified yet; checking its schema first")
    props, required = F.input_schema(endpoint)
    wanted = dict(m.get("fixed", {}))
    wanted.update({"prompt": s.get("prompt") or None, "negative_prompt": s.get("negative") or None,
                   "aspect_ratio": s.get("aspect", "16:9"), "seed": job["seed"], "resolution": job["resolution"]})
    if mode != "s2v":
        wanted["duration"] = str(int(round(job["seconds"])))
    if s.get("image"):
        key = next((k for k in IMAGE_KEYS if k in props), None)
        if key is None:
            raise SystemExit(f"{s['id']}: {endpoint} has no image input (fields: {sorted(props)})")
        wanted[key] = "__IMAGE__"
    if mode == "s2v":
        wanted["audio_url"] = "__AUDIO__"
    args, dropped, missing = F.fit_args(wanted, props, required)
    if missing:
        raise SystemExit(f"{s['id']}: {endpoint} needs {missing} which we do not send (fields: {sorted(props)})")
    if dropped:
        log(f"    ({endpoint} has no {', '.join(dropped)}; not sent)")
    real = A.duration(job["audio"]) if mode == "s2v" else None
    try:
        for k, v in list(args.items()):
            if v == "__IMAGE__":
                args[k] = client.upload(pkg_dir / s["image"])
            elif v == "__AUDIO__":
                src = job["audio"]
                if real < m.get("min_audio_seconds", 0):
                    src = tmp / "padded.wav"
                    A.pad_to(job["audio"], src, m["min_audio_seconds"])
                args[k] = client.upload(src)
        result = client.wait(client.submit(endpoint, args))
        raw = tmp / "fal_out.mp4"
        raw.write_bytes(client.download(F.Fal.video_url(result)))
    finally:
        client.cleanup()
    if real is not None:
        fixed = tmp / "fal_trim.mp4"
        ffmpeg_silent(raw, fixed, real)
        return fixed
    return raw


# ---------- main flow ----------
def generate(pkg, *, only=None, takes=None, force=False, dry=False, yes=False, model=None, client=None,
             fal_client=None, budget=None, log=print):
    pkg_dir = (AD_MOTION / pkg).resolve()
    if not pkg_dir.is_dir():
        raise SystemExit(f"package {pkg} not found in {AD_MOTION}")
    data, shots = read_shots(pkg_dir)
    vdir = vo_dir(pkg_dir, data) if any(s.get("line") is not None for s in shots) else None
    errs = validate(shots, pkg_dir, vdir, model)
    if errs:
        raise SystemExit("ai_shots.json problems:\n  " + "\n  ".join(errs))
    if only:
        want = set(only)
        missing = want - {s["id"] for s in shots}
        if missing:
            raise SystemExit(f"--only: unknown ids {sorted(missing)}")
        shots = [s for s in shots if s["id"] in want]
    ai_dir = pkg_dir / "assets" / "ai"
    jobs = plan(pkg_dir, shots, vdir, takes, model)
    todo = [j for j in jobs if force or not (ai_dir / f"{j['shot']['id']}_t{j['take']}.mp4").exists()]

    total, unknown = 0.0, []
    for j in jobs:
        m = W.MODELS[j["model"]]
        out = f"{j['shot']['id']}_t{j['take']}"
        state = "run " if j in todo else "have"
        where = "4090" if m["backend"] == "comfy" else "fal "
        c = j["cost"]
        price = "free" if m["backend"] == "comfy" else ("$ ?  " if c is None else f"${c:.2f}")
        log(f"  {state} {out:<24} {j['model']:<12} {where} {j['mode']} {j['seconds']:>6.1f}s  {price}"
            + (f"   ({j['note']})" if j["note"] else ""))
        if j in todo:
            if c is None:
                unknown.append(out)
            else:
                total += c
    budget = float(os.environ.get("AI_BUDGET_USD", "5")) if budget is None else budget
    log(f"  estimate for this run: ${total:.2f}" + (f" + unknown price for {unknown}" if unknown else "")
        + f"   (budget ${budget:.2f})")
    if dry:
        return []
    if (total > budget or unknown) and not yes:
        raise SystemExit("over budget or unknown price: re-run with --yes to spend it, or raise AI_BUDGET_USD in .env")

    ai_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for j in todo:
        s, m = j["shot"], W.MODELS[j["model"]]
        out = ai_dir / f"{s['id']}_t{j['take']}.mp4"
        log(f"  {out.name}: {j['model']} {j['mode']} seed {j['seed']}")
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            if m["backend"] == "comfy":
                client = client or Comfy(os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
                raw = run_comfy(j, pkg, pkg_dir, client, tmp, log)
            else:
                fal_client = fal_client or F.Fal(log=log)
                raw = run_fal(j, pkg_dir, fal_client, tmp, log)
            ffmpeg_silent(raw, out)
        if m.get("lipsync"):
            mux_preview(out, j["audio"], ai_dir / f"{s['id']}_t{j['take']}_preview.mp4")
        log_clip(pkg_dir, {"file": out.name, "shot": s["id"], "model": j["model"], "mode": j["mode"],
                           "seed": j["seed"], "seconds": j["seconds"], "line": s.get("line"),
                           "prompt": s.get("prompt", ""), "negative": s.get("negative", ""),
                           "image": s.get("image"), "cost_usd": j["cost"],
                           "date": datetime.date.today().isoformat()})
        made.append(out)
        log(f"    -> {out.relative_to(AD_MOTION) if out.is_relative_to(AD_MOTION) else out}")
    return made


def probe(model):
    m = W.MODELS[model]
    if m["backend"] != "fal":
        raise SystemExit(f"{model} runs on ComfyUI; use yarn ai:check <workflow>")
    for mode, ep in m["endpoints"].items():
        try:
            props, req = F.input_schema(ep)
        except F.FalError as e:
            print(f"{mode}: {ep}\n   NOT AVAILABLE: {e}")
            continue
        print(f"{mode}: {ep}")
        for k, p in props.items():
            ch = F.enum_of(p)
            print(f"   {'*' if k in req else ' '} {k}" + (f"  {ch}" if ch else ""))


def main(argv=None):
    load_env()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pkg", nargs="?")
    ap.add_argument("--only", help="comma-separated shot ids")
    ap.add_argument("--takes", type=int)
    ap.add_argument("--model", help="use this model for every shot in this run")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry", action="store_true", help="plan and cost only, nothing is generated")
    ap.add_argument("--yes", action="store_true", help="allow spending over AI_BUDGET_USD / unknown prices")
    ap.add_argument("--check", metavar="WORKFLOW_JSON")
    ap.add_argument("--mode", default="t2v", choices=["t2v", "i2v", "s2v"])
    ap.add_argument("--ping", action="store_true")
    ap.add_argument("--probe", metavar="MODEL", help="show a fal model's live input fields")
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
    if a.probe:
        probe(a.probe)
        return 0
    if not a.pkg:
        ap.error("give a package, --check, --ping or --probe")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found on PATH")
    made = generate(a.pkg, only=a.only.split(",") if a.only else None, takes=a.takes, force=a.force, dry=a.dry,
                    yes=a.yes, model=a.model)
    if not a.dry:
        print(f"{len(made)} clip(s) made. Look at every take (hands, faces, mouth sync, fake logos/text).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
