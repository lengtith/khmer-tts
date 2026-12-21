"""Best-of-N VO per section for tone consistency.

cd ad_motion && ../.venv/bin/python margin/gen_vo_best.py <out_name>
Each section = one continuous take (Maly ref, STYLE hint, CFG). N seeds per section;
keep the take closest to the TARGET pitch / pitch-range / pace. Writes voices/maly/<out_name>/vo/<id>.wav
"""
import json, os, pathlib, subprocess, sys, shutil
import numpy as np, soundfile as sf, torch, librosa
from voxcpm import VoxCPM

D = pathlib.Path(__file__).parent
ROOT = D.parent
CHUNKS = (json.loads(os.environ["CHUNKS"]) if os.environ.get("CHUNKS") else
          [["00", "01", "02"], ["03", "04"], ["05", "06"], ["07", "08"], ["09", "10"], ["11"], ["12", "13", "14"]])
SCRIPT_DIR = pathlib.Path(os.environ.get("SCRIPT_DIR", D)).resolve()
STYLE = os.environ.get("STYLE", "(Confident, energetic, powerful female presenter; clear, strong emphasis on key numbers)")
CFG = float(os.environ.get("CFG", 2.5))
N = int(os.environ.get("N", 3))
STEPS = int(os.environ.get("STEPS", 10))
PROMPT_TEXT = os.environ.get("PROMPT_TEXT")  # set → continuation mode: reference.wav is also the prompt, this is its transcript
TARGET = dict(zip(("f0", "rng", "pace"), map(float, os.environ.get("TARGET", "205,110,14").split(","))))
PACE = tuple(map(float, os.environ.get("PACE", "10.5,19").split(",")))
VOICE = os.environ.get("VOICE", "maly")   # voices/<VOICE>/reference.wav; output goes there too
name = sys.argv[1]


def stats(wav, sr, chars):
    y = librosa.resample(wav, orig_sr=sr, target_sr=16000)
    f0, v, _ = librosa.pyin(y, fmin=120, fmax=450, sr=16000, frame_length=1024)
    f0 = f0[v & ~np.isnan(f0)]
    return dict(f0=float(np.median(f0)), rng=float(np.percentile(f0, 90) - np.percentile(f0, 10)),
                pace=chars / (len(wav) / sr))


def score(s):
    if not PACE[0] <= s["pace"] <= PACE[1]:
        return 99.0
    return (abs(s["f0"] - TARGET["f0"]) / 10 + abs(s["rng"] - TARGET["rng"]) / 40
            + abs(s["pace"] - TARGET["pace"]) / 2)


lines = {l["id"]: l for l in json.loads((SCRIPT_DIR / "script.json").read_text())}
ref = ROOT / "voices" / VOICE / "reference.wav"
vo_out = ROOT / "voices" / VOICE / name / "vo"
vo_out.mkdir(parents=True, exist_ok=True)
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
sr = model.tts_model.sample_rate
ONLY = {int(x) for x in os.environ["ONLY"].split(",")} if os.environ.get("ONLY") else None
for ci, ids in enumerate(CHUNKS):
    if ONLY is not None and ci not in ONLY:
        continue
    cdir = SCRIPT_DIR / "out" / name / f"chunk_{ci}"
    (cdir / "vo").mkdir(parents=True, exist_ok=True)
    sub = [lines[i] for i in ids]
    (cdir / "script.json").write_text(json.dumps(sub, ensure_ascii=False))
    text = " ".join(l["vo"] for l in sub)
    chars = len(text.replace(" ", ""))
    best = None
    for k in range(N + 2):  # up to 2 extra tries if takes fail the pace check
        seed = int(os.environ.get("SEED0", 1234)) + k * 1000
        torch.manual_seed(seed); np.random.seed(seed)
        cont = dict(prompt_wav_path=str(ref), prompt_text=PROMPT_TEXT) if PROMPT_TEXT else {}
        wav = model.generate(text=STYLE + text, reference_wav_path=str(ref), cfg_value=CFG,
                             inference_timesteps=STEPS, retry_badcase=True, max_len=4096, **cont)
        s = stats(wav, sr, chars); sc = score(s)
        print(f"chunk {ci} seed {seed}: {len(wav)/sr:.1f}s f0 {s['f0']:.0f} rng {s['rng']:.0f} "
              f"pace {s['pace']:.1f} score {sc:.2f}", flush=True)
        if best is None or sc < best[0]:
            best = (sc, wav)
        if k + 1 >= N and best[0] < 99:
            break
    sf.write(cdir / "full.wav", best[1], sr)
    if len(ids) == 1:
        shutil.copy(cdir / "full.wav", cdir / "vo" / f"{ids[0]}.wav")
    else:
        subprocess.run([sys.executable, str(ROOT / "split_vo.py"), str(cdir)], check=True,
                       env={**os.environ, "SCRIPT": str(cdir.relative_to(ROOT) / "script.json")})
    for i in ids:
        shutil.copy(cdir / "vo" / f"{i}.wav", vo_out / f"{i}.wav")
print("done")
