// One-shot project setup, run by `yarn install` (postinstall). Safe to re-run: skips what is already done.
//
//   yarn install              full setup: .venv (Python 3.11) + requirements.txt + Playwright Chromium + .env
//   SETUP=light yarn install  only .venv + .env (enough for ai_video on the ComfyUI PC: stdlib only)
//   yarn setup:force          reinstall Python packages even if requirements.txt did not change
//
// Settings may also live in .env: SETUP=light, PYTHON=<path to python 3.11>,
// TORCH_INDEX=https://download.pytorch.org/whl/<cuXXX> (Windows/Linux NVIDIA builds of torch).
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, readFileSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const WIN = process.platform === "win32";
const FORCE = process.argv.includes("--force");
const VENV = join(ROOT, ".venv");
const VPY = WIN ? join(VENV, "Scripts", "python.exe") : join(VENV, "bin", "python");
const REQ = join(ROOT, "requirements.txt");
const STAMP = join(VENV, ".requirements.sha1");
const WANT = [3, 11];

const say = (m) => console.log(`\x1b[36m[setup]\x1b[0m ${m}`);
const warn = (m) => console.log(`\x1b[33m[setup] WARN\x1b[0m ${m}`);
const die = (m) => {
  console.error(`\x1b[31m[setup] FAILED\x1b[0m ${m}`);
  process.exit(1);
};
const run = (cmd, args, opts = {}) => spawnSync(cmd, args, { stdio: "inherit", cwd: ROOT, ...opts });
const out = (cmd, args) => {
  const r = spawnSync(cmd, args, { encoding: "utf8" });
  return r.status === 0 ? (r.stdout + r.stderr).trim() : null;
};

// --- 1. .env (never committed) ---
const envFile = join(ROOT, ".env");
if (!existsSync(envFile) && existsSync(join(ROOT, ".env.example"))) {
  copyFileSync(join(ROOT, ".env.example"), envFile);
  say("created .env from .env.example (edit COMFY_URL etc.)");
}
const env = { ...process.env };
if (existsSync(envFile)) {
  for (const line of readFileSync(envFile, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if (m && !(m[1] in env)) env[m[1]] = m[2].replace(/^["']|["']$/g, "");
  }
}
const LIGHT = (env.SETUP || "").toLowerCase() === "light";

// --- 2. find Python 3.11 ---
function pyVersion(cmd, pre = []) {
  const v = out(cmd, [...pre, "-c", "import sys;print('%d.%d'%sys.version_info[:2])"]);
  return v && /^\d+\.\d+$/.test(v) ? v.split(".").map(Number) : null;
}
function findPython() {
  const cands = [];
  if (env.PYTHON) cands.push([env.PYTHON, []]);
  if (WIN) cands.push(["py", ["-3.11"]], ["python", []], ["python3", []]);
  else cands.push(["python3.11", []], ["/opt/homebrew/bin/python3.11", []], ["/usr/local/bin/python3.11", []], ["python3", []]);
  for (const [cmd, pre] of cands) {
    const v = pyVersion(cmd, pre);
    if (v && v[0] === WANT[0] && v[1] === WANT[1]) return [cmd, pre];
  }
  return null;
}

if (!existsSync(VPY)) {
  const py = findPython();
  if (!py)
    die(
      "Python 3.11 not found. Install it first:\n" +
        (WIN
          ? "  winget install Python.Python.3.11\n"
          : process.platform === "linux"
            ? "  sudo add-apt-repository ppa:deadsnakes/ppa && sudo apt update\n" +
              "  sudo apt install python3.11 python3.11-venv python3.11-dev\n"
            : "  brew install python@3.11\n") +
        "or set PYTHON=<path to python3.11> in .env, then run yarn install again."
    );
  say(`creating .venv with ${[py[0], ...py[1]].join(" ")}`);
  if (run(py[0], [...py[1], "-m", "venv", VENV]).status !== 0) die("python -m venv failed");
} else {
  const v = pyVersion(VPY);
  if (!v) die(".venv is broken: delete the .venv folder and run yarn install again");
  if (v[1] !== WANT[1]) warn(`.venv is Python ${v.join(".")}, project expects ${WANT.join(".")}`);
  say(`.venv ok (Python ${v.join(".")})`);
}

// --- 3. Python packages (skipped when requirements.txt is unchanged) ---
if (LIGHT) {
  say("SETUP=light: skipping requirements.txt (ai_video needs only the standard library + ffmpeg)");
} else {
  const hash = createHash("sha1").update(readFileSync(REQ)).digest("hex");
  const done = existsSync(STAMP) && readFileSync(STAMP, "utf8").trim() === hash;
  if (done && !FORCE) {
    say("Python packages up to date");
  } else {
    say("installing Python packages (first time takes a while: torch, VoxCPM, ...)");
    run(VPY, ["-m", "pip", "install", "--upgrade", "pip", "--quiet"]);
    const extra = [];
    if (env.TORCH_INDEX) extra.push("--extra-index-url", env.TORCH_INDEX);
    else if (!process.platform.startsWith("darwin") && out("nvidia-smi", ["-L"]))
      warn("NVIDIA GPU found but TORCH_INDEX is not set: torch may install as a CPU build. " +
           "Set TORCH_INDEX=https://download.pytorch.org/whl/<cuXXX> in .env and run yarn setup:force.");
    if (run(VPY, ["-m", "pip", "install", "--quiet", "-r", REQ, ...extra]).status !== 0)
      die("pip install failed (see above). Fix it, then run: yarn setup:force");
    writeFileSync(STAMP, hash + "\n");
  }

  // --- 4. Playwright browser (Tinkercad / MakeCode / Scratch recording) ---
  const pw = out(VPY, ["-c", "import playwright;print('ok')"]);
  if (pw) {
    say("Playwright Chromium");
    if (run(VPY, ["-m", "playwright", "install", "chromium"]).status !== 0) warn("playwright install chromium failed");
  }
}

// --- 5. tools on PATH ---
if (!out("ffmpeg", ["-version"]))
  warn("ffmpeg not found: " + (WIN ? "winget install Gyan.FFmpeg" : "brew install ffmpeg") + " (needed for every render)");

// --- 6. things git does not carry ---
const missing = ["ad_motion/voices/maly", "ad_motion/voices/dara", "ad_motion/voices/jukeleang_ref"].filter(
  (p) => !existsSync(join(ROOT, p, "styles"))
);
if (!LIGHT && missing.length)
  warn("voice reference clips are not in git; copy ad_motion/voices/ from the main Mac to record VO (" +
       missing.join(", ") + ")");

say("done. Try: yarn test   |   yarn ai:ping   |   yarn ai:gen <pkg> --dry");
