// Run the project's .venv Python from ad_motion/ (Mac, Linux, Windows).
//   yarn py -m ai_video.gen <pkg>      yarn ai:gen <pkg>      yarn review <pkg>
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const py =
  process.platform === "win32" ? join(ROOT, ".venv", "Scripts", "python.exe") : join(ROOT, ".venv", "bin", "python");

if (!existsSync(py)) {
  console.error("No .venv yet. Run: yarn install");
  process.exit(1);
}
const r = spawnSync(py, process.argv.slice(2), {
  cwd: join(ROOT, "ad_motion"),
  stdio: "inherit",
  env: { ...process.env, PYTHONUTF8: "1" },
});
process.exit(r.status ?? 1);
