"""Design JUKELEANG: a new male documentary voice (user 2026-12-15: slow, deep, serious documentary tone; keep Dara
unchanged, new name). DESIGNED with VoxCPM from a text description - not a clone of anyone (delivery targets were
measured from a reference video's prosody only).
cd ad_motion && ../.venv/bin/python voices/jukeleang_audition.py
-> voices/jukeleang_<seed>/anchor.wav + SOURCE.txt, voices/jukeleang_scores.json (best first),
   ~/Documents/Videos/seksaahub/voice_samples/jukeleang/<rank>_seed<seed>.wav (anchor + 0.6 s + documentary sample)
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.dara_documentary_audition import STYLE, TEXT, score  # noqa: E402

DESC = ("A mature Cambodian man, deep low resonant bass voice, serious and calm documentary narrator, "
        "slow deliberate pace, clear articulation, steady breathing, gravitas, never cheerful")
ANCHOR_TEXT = "ប្រទេសកម្ពុជា ជាទឹកដីដែលមានប្រវត្តិសាស្ត្រដ៏យូរលង់ ហើយរឿងរ៉ាវរបស់វា នៅតែរង់ចាំឲ្យយើងស្វែងយល់។"
SEEDS = [5, 17, 29, 61, 88, 123]
LISTEN = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/jukeleang"


def main():
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    LISTEN.mkdir(parents=True, exist_ok=True)
    res = []
    for s in SEEDS:
        d = ROOT / "voices" / f"jukeleang_{s}"; d.mkdir(parents=True, exist_ok=True)
        torch.manual_seed(s); np.random.seed(s)
        a = m.generate(text=f"({DESC}){ANCHOR_TEXT}", cfg_value=2.0, inference_timesteps=10, retry_badcase=True)
        sf.write(d / "anchor.wav", a, sr)
        (d / "SOURCE.txt").write_text(f"Designed voice (no clone): {DESC!r}, seed {s}\n")
        torch.manual_seed(1234); np.random.seed(1234)
        w = m.generate(text=STYLE + TEXT, reference_wav_path=str(d / "anchor.wav"), cfg_value=2.0,
                       inference_timesteps=10, retry_badcase=True, max_len=4096)
        sf.write(d / "documentary.wav", w, sr)
        r = dict(seed=s, **score(w, sr, TEXT)); res.append(r); print(r, flush=True)
        sf.write(d / "audition.wav", np.concatenate([a, np.zeros(int(sr * 0.6)), w]), sr)
    res.sort(key=lambda r: r["score"])
    (ROOT / "voices" / "jukeleang_scores.json").write_text(json.dumps(res, indent=1))
    for i, r in enumerate(res, 1):
        src = ROOT / "voices" / f"jukeleang_{r['seed']}" / "audition.wav"
        (LISTEN / f"{i}_seed{r['seed']}.wav").write_bytes(src.read_bytes())
    print("best", res[:3])


if __name__ == "__main__":
    main()
