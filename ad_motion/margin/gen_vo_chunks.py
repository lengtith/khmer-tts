"""Generate margin VO as a few one-take chunks (one take for the whole script skipped text).

cd ad_motion && ../.venv/bin/python margin/gen_vo_chunks.py [seed]
Each chunk is one continuous take (same voice ref + seed), split at pauses by split_vo.py.
Rejects and retries (next seed) a chunk spoken faster than MAX_CPS chars/s (= skipped words).
Writes voices/maly/margin/vo/<id>.wav
"""
import json, os, pathlib, subprocess, sys, shutil
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM

D = pathlib.Path(__file__).parent
ROOT = D.parent
CHUNKS = [["00", "01", "02"], ["03", "04"], ["05", "06"], ["07", "08"], ["09", "10", "11"]]
MAX_CPS = 19.0
seed0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1234
only = os.environ.get("ONLY")  # e.g. ONLY=2 to redo chunk index 2

lines = {l["id"]: l for l in json.loads((D / "script.json").read_text())}
ref = ROOT / "voices" / "maly" / "reference.wav"
vo_out = ROOT / "voices" / "maly" / "margin" / "vo"
vo_out.mkdir(parents=True, exist_ok=True)
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
sr = model.tts_model.sample_rate

for ci, ids in enumerate(CHUNKS):
    if only is not None and str(ci) != only:
        continue
    cdir = D / "out" / f"chunk_{ci}"
    (cdir / "vo").mkdir(parents=True, exist_ok=True)
    sub = [lines[i] for i in ids]
    (cdir / "script.json").write_text(json.dumps(sub, ensure_ascii=False))
    text = " ".join(l["vo"] for l in sub)
    chars = len(text.replace(" ", ""))
    for attempt in range(4):
        seed = seed0 + attempt * 1000
        torch.manual_seed(seed); np.random.seed(seed)
        wav = model.generate(text=text, reference_wav_path=str(ref), cfg_value=2.0,
                             inference_timesteps=10, retry_badcase=True, max_len=4096)
        cps = chars / (len(wav) / sr)
        print(f"chunk {ci} seed {seed}: {len(wav)/sr:.1f}s {cps:.1f} chars/s", flush=True)
        if cps <= MAX_CPS:
            break
    sf.write(cdir / "full.wav", wav, sr)
    subprocess.run([sys.executable, str(ROOT / "split_vo.py"), str(cdir)], check=True,
                   env={**os.environ, "SCRIPT": str(cdir.relative_to(ROOT) / "script.json")})
    for i in ids:
        shutil.copy(cdir / "vo" / f"{i}.wav", vo_out / f"{i}.wav")
