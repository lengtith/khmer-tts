"""Find a SMOOTH golden clip for Dara (user 2026-12-12: the explainer clip sounded breathless/choppy/uneven).
Same identity (voices/dara/styles/explainer/reference.wav); candidates = plain clone vs clone with a smooth-delivery
instruction, several seeds; scored on pauses (count/length), loudness steadiness and pace.
cd ad_motion && ../.venv/bin/python vo_style/dara_smooth_audition.py
-> voices/dara/smooth_cands/<tag>.wav + scores.json (best first)
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from voices.dara_audition import SAMPLE  # noqa: E402

REF = ROOT / "voices/dara/styles/explainer/reference.wav"
OUT = ROOT / "voices/dara/smooth_cands"
TEXT = SAMPLE + " " + "ពេលបើករ៉ូបីនេ ទឹកហូរពីធុងខ្ពស់ ទៅធុងទាប ហើយធ្វើឲ្យរហាត់ទឹកវិល។"
STYLE = ("(A calm, confident Cambodian male presenter, smooth and steady flowing speech, relaxed even breathing, "
         "consistent volume, warm and clear, natural medium pace, no gasping)")


def score(w, sr, text):
    hop = int(.01 * sr)
    e = 20 * np.log10(np.sqrt((w[:len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    sil = e < e.max() - 30
    runs, c = [], 0
    for v in sil[10:-10]:
        if v:
            c += 1
        else:
            if c >= 15: runs.append(c / 100)
            c = 0
    dur = len(w) / sr
    cps = len(text.replace(" ", "")) / dur
    sd = float(np.std(e[~sil]))
    s = len(runs) / dur * 2 + (np.mean(runs) if runs else 0) * 4 + max(0, max(runs or [0]) - 0.45) * 6 \
        + abs(cps - 13.0) * 0.8 + max(0, sd - 6.5) * 0.5
    return dict(dur=round(dur, 1), pauses=len(runs), mean_pause=round(float(np.mean(runs)) if runs else 0, 2),
                max_pause=round(max(runs or [0]), 2), cps=round(cps, 1), loud_sd=round(sd, 1), score=round(float(s), 2))


def main():
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    OUT.mkdir(parents=True, exist_ok=True)
    res = []
    for kind, txt in (("plain", TEXT), ("smooth", STYLE + TEXT)):
        for seed in (11, 22, 33, 44):
            torch.manual_seed(seed); np.random.seed(seed)
            w = m.generate(text=txt, reference_wav_path=str(REF), cfg_value=2.0, inference_timesteps=10,
                           retry_badcase=True, max_len=4096)
            tag = f"{kind}_{seed}"
            sf.write(OUT / f"{tag}.wav", w, sr)
            r = dict(tag=tag, **score(w, sr, TEXT)); res.append(r); print(r, flush=True)
    res.sort(key=lambda r: r["score"])
    (OUT / "scores.json").write_text(json.dumps(res, indent=1))
    print("best", res[:3])


if __name__ == "__main__":
    main()
