"""Chained VO: each chunk continues from the previous chunk's last line
(prompt_wav + prompt_text) so tone carries across sections; Maly ref for timbre.

cd ad_motion && STYLE="(...)" CFG=2.5 ../.venv/bin/python margin/gen_vo_chain.py <out_name> [seed]
Writes voices/maly/<out_name>/vo/<id>.wav
"""
import json, os, pathlib, subprocess, sys, shutil
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM

D = pathlib.Path(__file__).parent
ROOT = D.parent
CHUNKS = [["00", "01", "02"], ["03", "04"], ["05", "06"], ["07", "08"], ["09", "10", "11"]]
name = sys.argv[1]
seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1234
STYLE = os.environ.get("STYLE", "")
CFG = float(os.environ.get("CFG", 2.0))
PACE = (10.5, 19.0)   # chars/s outside this = skipped text or spoke the style prompt

lines = {l["id"]: l for l in json.loads((D / "script.json").read_text())}
ref = ROOT / "voices" / "maly" / "reference.wav"
vo_out = ROOT / "voices" / "maly" / name / "vo"
vo_out.mkdir(parents=True, exist_ok=True)
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
sr = model.tts_model.sample_rate
prev = None  # (wav path, text) of previous chunk's last line
for ci, ids in enumerate(CHUNKS):
    cdir = D / "out" / name / f"chunk_{ci}"
    (cdir / "vo").mkdir(parents=True, exist_ok=True)
    sub = [lines[i] for i in ids]
    (cdir / "script.json").write_text(json.dumps(sub, ensure_ascii=False))
    text = " ".join(l["vo"] for l in sub)
    chars = len(text.replace(" ", ""))
    kw = dict(reference_wav_path=str(ref), cfg_value=CFG, inference_timesteps=10,
              retry_badcase=True, max_len=4096)
    if prev:
        kw.update(prompt_wav_path=str(prev[0]), prompt_text=prev[1])
    for attempt in range(4):
        seed = seed0 + attempt * 1000
        torch.manual_seed(seed); np.random.seed(seed)
        wav = model.generate(text=STYLE + text, **kw)
        cps = chars / (len(wav) / sr)
        print(f"chunk {ci} seed {seed}: {len(wav)/sr:.1f}s {cps:.1f} chars/s", flush=True)
        if PACE[0] <= cps <= PACE[1]:
            break
    sf.write(cdir / "full.wav", wav, sr)
    subprocess.run([sys.executable, str(ROOT / "split_vo.py"), str(cdir)], check=True,
                   env={**os.environ, "SCRIPT": str(cdir.relative_to(ROOT) / "script.json")})
    for i in ids:
        shutil.copy(cdir / "vo" / f"{i}.wav", vo_out / f"{i}.wav")
    prev = (cdir / "vo" / f"{ids[-1]}.wav", lines[ids[-1]]["vo"])
