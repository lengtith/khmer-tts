"""JUKELEANG_REF: clone of the reference video's narrator (user 2026-12-15: it is an AI/TTS voice, not a human; user takes
responsibility for using it). Separate voice: `jukeleang` (designed) stays unchanged.
Reference = demucs vocals of ad_motion/AQOwpe….mp4, 88.6-102.6 s (cleanest window, music ~18 dB under the voice).
Candidates read the documentary passage cloned from that reference (no transcript -> reference-only), several seeds;
scored toward the reference's own measured delivery.
cd ad_motion && ../.venv/bin/python vo_style/jukeleang_ref_audition.py <vocals.wav>
-> voices/jukeleang_ref/cands/<seed>.wav (+_mastered), scores.json; top 3 mastered -> voice_samples/jukeleang_ref/
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.dara_documentary_audition import TEXT, score as base_score  # noqa: E402
from vo_style.master import master  # noqa: E402

OUT = ROOT / "voices/jukeleang_ref/cands"
LISTEN = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/jukeleang_ref"
START, END = 88.6, 102.6
F0, ST_SD, CPS = 105.0, 5.5, 11.5          # reference measured 105 Hz / SD 6.8 (pyin over-reads a little)


def score(w, sr):
    b = base_score(w, sr, TEXT)
    s = (abs(b["cps"] - CPS) * 0.8 + abs(b["f0"] - F0) / 6 + abs(b["st_sd"] - ST_SD) * 0.6
         + max(0, b["max_pause"] - 1.0) * 6)
    return {**b, "score": round(float(s), 2)}


def main(vocals):
    from voxcpm import VoxCPM
    OUT.mkdir(parents=True, exist_ok=True); LISTEN.mkdir(parents=True, exist_ok=True)
    w, sr0 = sf.read(vocals, dtype="float32")
    w = w.mean(1) if w.ndim > 1 else w
    ref = w[int(START * sr0):int(END * sr0)]
    ref = ref / (np.abs(ref).max() + 1e-9) * 0.8
    sf.write(OUT / "reference.wav", ref, sr0)
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    res = []
    for seed in (3, 14, 27, 58, 71, 96):
        torch.manual_seed(seed); np.random.seed(seed)
        g = m.generate(text=TEXT, reference_wav_path=str(OUT / "reference.wav"), cfg_value=2.0,
                       inference_timesteps=10, retry_badcase=True, max_len=4096)
        sf.write(OUT / f"{seed}.wav", g, sr)
        sf.write(OUT / f"{seed}_mastered.wav", master(g, sr), sr)
        r = dict(seed=seed, **score(g, sr)); res.append(r); print(r, flush=True)
    res.sort(key=lambda r: r["score"])
    (OUT / "scores.json").write_text(json.dumps(res, indent=1))
    (LISTEN / "0_reference_clip.wav").write_bytes((OUT / "reference.wav").read_bytes())
    for i, r in enumerate(res[:3], 1):
        (LISTEN / f"{i}_seed{r['seed']}.wav").write_bytes((OUT / f"{r['seed']}_mastered.wav").read_bytes())
    print("best", res[:3])


if __name__ == "__main__":
    main(sys.argv[1])
