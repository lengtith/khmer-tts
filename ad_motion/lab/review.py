"""Auto review, run AFTER the user accepts the script and BEFORE recording the voice (CLAUDE.md workflow rule).

cd ad_motion && ../.venv/bin/python lab/review.py <pkg>
  1. lint script.json (ids, chunk <= 400, no ៖, no Latin in VO unless the word is a keyword of the line, e.g. ["Login", "Login"], Khmer term rules, scenes exist)
  2. run <pkg>/test_<pkg>.py (layout, labels in canvas / not overlapping, glyphs, ...)
  3. contact sheets of every scene, 16:9 + 9:16 (<pkg>/sheet.py) -> Claude looks at each one
Writes <pkg>/out/review.txt; exit 1 if anything failed.
"""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable      # the .venv python running this file (bin/python, or Scripts/python.exe on Windows)
MAX_CHUNK = 400
# wrong word -> word to use (CLAUDE.md "Khmer terms in voice text")
SOCKET = r"រន្ធ ?(យូអេសប៊ី|ភ្លើង|ដោត)"   # រន្ធ = socket/port is fine; the rule is about semiconductor holes
TERMS = {"តម្លៃធន់": "រេស៊ីស្តង់", "ភាពធន់": "រេស៊ីស្តង់", "ហ្វូតុង": "ភូតុង", "រន្ធ": "ចន្លោះទំនេរ (Hole)",
         "ធៀបឌីជីថល": "សំបុត្រឌីជីថល",
         "អេបស្តរ": "អែបស្ទអ័រ", "ផ្លេស្តរ": "ផ្លេ ស្ទអ័រ", "ផ្លេស្ទអ័រ": "ផ្លេ ស្ទអ័រ", "អែប ស្ទរ័": "អែបស្ទអ័រ", "ផ្លេ ស្ទរ័": "ផ្លេ ស្ទអ័រ", "ខេអេចឃ្យូអា": "ខេអេចឃ្យូអរ"}


def lint(lines, scenes=None):
    probs = []
    ids = [l["id"] for l in lines]
    if ids != [f"{i:02d}" for i in range(len(ids))]:
        probs.append(f"ids not 00..{len(ids) - 1:02d} in order: {ids}")
    size = {}
    for l in lines:
        vo = l["vo"]
        size[l["chunk"]] = size.get(l["chunk"], 0) + len(vo) + 1
        if "៖" in vo:
            probs.append(f"{l['id']}: ៖ in voice text (Maly stalls)")
        spoken_en = {w for k in l.get("keywords") or [] for w in re.findall(r"[A-Za-z]+", k[0])}   # chosen on purpose
        if set(re.findall(r"[A-Za-z]+", vo)) - spoken_en:
            probs.append(f"{l['id']}: Latin letters in voice text (English goes on screen only)")
        for bad, good in TERMS.items():
            hit = re.sub(SOCKET, "", vo) if bad == "រន្ធ" else vo
            if bad in hit:
                probs.append(f"{l['id']}: '{bad}' -> say '{good}'")
        if scenes is not None and l["scene"] not in scenes:
            probs.append(f"{l['id']}: scene '{l['scene']}' not defined")
    for c, n in sorted(size.items()):
        if n > MAX_CHUNK:
            probs.append(f"chunk {c}: {n} chars > {MAX_CHUNK}")
    return probs


def main(pkg):
    D = ROOT / pkg
    out = D / "out"; out.mkdir(parents=True, exist_ok=True)
    rep, ok = [f"# auto review: {pkg}"], True
    lines = json.loads((D / "script.json").read_text())
    scenes = None
    sc = next(iter(D.glob("*_scenes.py")), None)
    if sc:
        sys.path[:0] = [str(D), str(ROOT / "microcontroller"), str(ROOT / "lab"), str(ROOT / "clean"),
                        str(ROOT / "resistor"), str(ROOT / "ldr"), str(ROOT), str(ROOT / "margin"), str(ROOT / "quantum")]
        scenes = set(__import__(sc.stem).SCENES)
    probs = lint(lines, scenes)
    ok &= not probs
    rep += ["## script", *(probs or ["OK"])]
    test = D / f"test_{D.name}.py"      # <pkg> may be a series folder: css/lesson1 -> test_lesson1.py
    if test.exists():
        r = subprocess.run([PY, str(test)], cwd=ROOT, capture_output=True, text=True)
        ok &= r.returncode == 0
        rep += ["## tests", *[x for x in r.stdout.splitlines() if x.startswith(("FAIL", "passed")) or "failed" in x]]
    sheets = []
    if (D / "sheet.py").exists():
        for v in ("0", "1"):
            r = subprocess.run([PY, str(D / "sheet.py")], cwd=ROOT, capture_output=True, text=True,
                               env={**os.environ, "VERTICAL": v})
            ok &= r.returncode == 0
            sheets += [x for x in r.stdout.splitlines() if x.endswith(".png")] or [f"sheet failed: {r.stderr[-300:]}"]
        rep += ["## sheets (look at every frame)", *sheets]
    rep.append("RESULT: " + ("PASS" if ok else "FIX BEFORE RECORDING"))
    (out / "review.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
