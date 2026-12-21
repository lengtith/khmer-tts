"""One VoxCPM2 take PER LINE, cloned from voices/maly/reference.wav, fixed seed.
cd ad_motion && ../.venv/bin/python iinvited_secure/gen_vo_lines.py [ids...]
Writes voices/maly/iinvited_secure/lines/<id>.wav
"""
import json, pathlib, sys
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
D = pathlib.Path(__file__).parent; ROOT = D.parent
ref = ROOT / "voices" / "maly" / "reference.wav"
out = ROOT / "voices" / "maly" / "iinvited_secure" / "lines"; out.mkdir(parents=True, exist_ok=True)
only = sys.argv[1:]
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
sr = model.tts_model.sample_rate
for ln in json.loads((D / "script.json").read_text()):
    if only and ln["id"] not in only: continue
    torch.manual_seed(1234); np.random.seed(1234)
    wav = model.generate(text=ln["vo"], reference_wav_path=str(ref), cfg_value=2.0,
                         inference_timesteps=10, retry_badcase=True)
    sf.write(out / f"{ln['id']}.wav", wav, sr)
    print(ln["id"], f"{len(wav)/sr:.2f}s", len(ln["vo"]), "chars", flush=True)
