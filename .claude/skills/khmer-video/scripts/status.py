"""Which stage is a video package at? Reads only, changes nothing.
cd ad_motion && <python> ../.claude/skills/khmer-video/scripts/status.py <pkg> [voice=maly]"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
AD = ROOT / "ad_motion"


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else None


def main(pkg, voice="maly"):
    sys.stdout.reconfigure(encoding="utf-8")
    D, todo = AD / pkg, []

    def row(ok, name, info="", fix=""):
        print(f"[{'ok' if ok else '--'}] {name}{': ' + info if info else ''}")
        if not ok:
            todo.append(fix or name)

    try:
        from PIL import features
        ok = features.check("raqm") and features.check("fribidi")
        row(ok, "Khmer text shaping", "" if ok else "FriBiDi not found", "set PATH to FriBiDi (SKILL.md, step 0)")
    except ImportError:
        row(False, "Pillow", "not installed", "run with the .venv python")
    script = D / "script.json"
    if not script.exists():
        row(False, "script.json", "missing", "write the script and get it approved")
        print("NEXT:", todo[-1]); return
    lines = json.loads(script.read_text(encoding="utf-8"))
    row(True, "script", f"{len(lines)} lines, about {sum(len(l['vo']) / 14 + .7 for l in lines):.0f} s + holds "
                        "(approval is not recorded here: ask if unsure)")
    code = [*D.glob("*_scenes.py"), D / f"render_{pkg}.py"]
    has = len(code) > 1 and code[-1].exists()
    row(has, "scenes + render file", "", "build the scenes")
    rev = D / "out" / "review.txt"
    if has:
        passed = rev.exists() and "RESULT: PASS" in rev.read_text(encoding="utf-8")
        old = passed and rev.stat().st_mtime < max(p.stat().st_mtime for p in (script, *code))
        row(passed and not old, "review", "older than the script or scenes" if old else "PASS" if passed else "not passed",
            f"run lab/review.py {pkg} and look at the sheets")
    vo = AD / "voices" / voice / pkg / "vo"
    miss = [l["id"] for l in lines if not (vo / f"{l['id']}.wav").exists()]
    if len(miss) == len(lines):          # not recorded yet: Colab needs the script on GitHub
        path = f"ad_motion/{pkg}"
        dirty = git("status", "--short", "--", path)
        ahead = git("diff", "--name-only", "@{u}", "HEAD", "--", path)
        pushed = dirty == "" and ahead == ""
        row(pushed, "on GitHub (as last fetched)", "" if pushed else "not committed" if dirty else "not pushed, or no upstream",
            "ask the user, then commit and push (only needed for Colab)")
    row(not miss, f"voice ({voice})", "all lines" if not miss else "none" if len(miss) == len(lines) else f"missing {miss}",
        "record the voice" if len(miss) == len(lines) else f"record missing lines {miss}")
    rep = D / "out" / "vo_report.txt"
    if not miss:
        txt = rep.read_text(encoding="utf-8") if rep.exists() else ""
        bad = [w for w in ("MISSING WORDS", "STILL OFF", "NOT RECORDED") if w in txt]
        row(bool(txt) and not bad, "voice report", ", ".join(bad) or ("clean" if txt else "no vo_report.txt"), "read out/vo_report.txt")
        old = [l["id"] for l in lines if (vo / f"{l['id']}.wav").stat().st_mtime < script.stat().st_mtime]
        if old:
            print("     note: script.json is newer than the recording; check that no spoken word changed")
    print("NEXT:", todo[0] if todo else "render, then check the video")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(*sys.argv[1:3])
