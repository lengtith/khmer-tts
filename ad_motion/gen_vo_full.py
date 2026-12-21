"""Generate the WHOLE script as one continuous VoxCPM2 take (consistent tone),
then split it at sentence pauses so render.py can time scenes to each line.

python gen_vo_full.py <voice_name> [seed]
Uses voices/<voice_name>/reference.wav (or anchor.wav) for cloning.
Writes voices/<voice_name>/full/full.wav and voices/<voice_name>/full/vo/<id>.wav
"""
import json, pathlib, sys
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM

D = pathlib.Path(__file__).parent
name = sys.argv[1] if len(sys.argv) > 1 else "maly"
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1234
vdir = D / "voices" / name
import os
SCRIPT = os.environ.get("SCRIPT", "script.json")
out = vdir / ("full" if SCRIPT == "script.json" else pathlib.Path(SCRIPT).parent.name)
(out / "vo").mkdir(parents=True, exist_ok=True)
lines = json.loads((D / SCRIPT).read_text())

ref = vdir / "reference.wav"
if not ref.exists():
    ref = vdir / "anchor.wav"
text = " ".join(l["vo"] for l in lines)

torch.manual_seed(seed); np.random.seed(seed)
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
sr = model.tts_model.sample_rate
wav = model.generate(text=text, reference_wav_path=str(ref), cfg_value=2.0,
                     inference_timesteps=10, retry_badcase=True, max_len=4096)
sf.write(out / "full.wav", wav, sr)
total = len(wav) / sr
print(f"full take {total:.2f}s", flush=True)

import subprocess
subprocess.run([sys.executable, str(D / "split_vo.py"), str(out)], check=True)
