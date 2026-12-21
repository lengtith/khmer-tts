"""Re-design Dara SMOOTH (user 2026-12-12: dara_A_42 sounded breathless/choppy - its anchor had long pauses).
Same kind of voice as A_42, description asks for continuous delivery. Scored like vo_style/dara_smooth_audition.
cd ad_motion && ../.venv/bin/python voices/dara2_audition.py
-> voices/dara2_<seed>/anchor.wav, ~/Documents/Videos/seksaahub/voice_samples/dara/dara2_<seed>.wav, voices/dara2_scores.json
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from voices.dara_audition import ANCHOR_TEXT, SAMPLE, OUT  # noqa: E402
from vo_style.dara_smooth_audition import score  # noqa: E402

DESC = ("A young Cambodian man presenting a science explainer, warm mid-low voice, confident and friendly, "
        "smooth continuous flowing delivery, steady relaxed breathing, even volume, natural medium pace, "
        "no long pauses, not breathless")
SEEDS = [42, 7, 101, 202, 303, 404]


def main():
    import librosa
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    res = []
    for s in SEEDS:
        d = ROOT / "voices" / f"dara2_{s}"; d.mkdir(parents=True, exist_ok=True)
        torch.manual_seed(s); np.random.seed(s)
        a = m.generate(text=f"({DESC}){ANCHOR_TEXT}", cfg_value=2.0, inference_timesteps=10, retry_badcase=True)
        sf.write(d / "anchor.wav", a, sr)
        (d / "SOURCE.txt").write_text(f"Designed voice (no clone): {DESC!r}, seed {s}\n")
        torch.manual_seed(1234); np.random.seed(1234)
        w = m.generate(text=SAMPLE, reference_wav_path=str(d / "anchor.wav"), cfg_value=2.0, inference_timesteps=10,
                       retry_badcase=True, max_len=4096)
        sf.write(OUT / f"dara2_{s}.wav", np.concatenate([a, np.zeros(int(sr * 0.6)), w]), sr)
        y = librosa.resample(w.astype(np.float32), orig_sr=sr, target_sr=16000)
        f0, _, _ = librosa.pyin(y, fmin=70, fmax=400, sr=16000)
        sa, sw = score(a, sr, ANCHOR_TEXT), score(w, sr, SAMPLE)
        r = dict(seed=s, f0=round(float(np.nanmedian(f0))), anchor=sa, sample=sw,
                 total=round(sa["score"] + sw["score"] + abs(np.nanmedian(f0) - 147) / 15, 2))
        res.append(r); print(r, flush=True)
    res.sort(key=lambda r: r["total"])
    (ROOT / "voices" / "dara2_scores.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
