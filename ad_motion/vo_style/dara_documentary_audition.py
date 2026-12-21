"""Audition a DOCUMENTARY golden clip for Dara (user 2026-12-15: slow, deep, serious documentary tone; delivery
modelled on a reference video's prosody only - his voice is NOT cloned, Dara's designed identity is kept).
Same identity (voices/dara/styles/explainer/reference.wav); candidates = plain clone vs clone with a documentary
instruction, several seeds; scored on slow pace, low pitch, wide-but-controlled intonation, phrase pauses.
cd ad_motion && ../.venv/bin/python vo_style/dara_documentary_audition.py
-> voices/dara/doc_cands/<tag>.wav + scores.json (best first), top 3 copied to voice_samples/dara/documentary_*.wav
"""
import json, pathlib, shutil, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation  # noqa: E402

REF = ROOT / "voices/dara/styles/explainer/reference.wav"
OUT = ROOT / "voices/dara/doc_cands"
LISTEN = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/dara"
TEXT = ("នៅក្នុងភាពងងឹតនៃលំហអាកាស ផ្កាយរាប់ពាន់លានដួង កំពុងឆេះអស់រយៈពេលរាប់ពាន់លានឆ្នាំ។ "
        "ពន្លឺដែលយើងឃើញនៅយប់នេះ បានធ្វើដំណើរយ៉ាងយូរ មុនពេលមកដល់ភ្នែករបស់យើង។ "
        "ហើយរឿងរ៉ាវរបស់វា ទើបតែចាប់ផ្តើមប៉ុណ្ណោះ។")
STYLE = ("(A deep, serious Cambodian male documentary narrator, slow and deliberate pace, low resonant voice, "
         "calm gravity, strong stress on key words, short natural pauses between phrases, steady breathing, "
         "never rushed, never cheerful)")
# targets: slower than explainer (13.5 cps), deeper than 98 Hz, more pitch movement than explainer (3.1)
CPS, F0, ST_SD = 10.5, 90.0, 4.5


def score(w, sr, text):
    import librosa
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
    y = librosa.resample(w.astype(np.float32), orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=300, sr=16000)
    f0 = float(np.nanmedian(f0))
    it = intonation(w, sr)
    s = (abs(cps - CPS) * 0.8 + max(0, f0 - F0) / 6 + abs(it["st_sd"] - ST_SD) * 0.6
         + max(0, max(runs or [0]) - 0.9) * 6 + max(0, len(runs) / dur * 2 - 1.2))
    return dict(dur=round(dur, 1), cps=round(cps, 1), f0=round(f0), st_sd=round(it["st_sd"], 2),
                st_range=round(it["st_range"], 1), pauses=len(runs), max_pause=round(max(runs or [0]), 2),
                score=round(float(s), 2))


def main():
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    OUT.mkdir(parents=True, exist_ok=True)
    LISTEN.mkdir(parents=True, exist_ok=True)
    res = []
    for kind, txt in (("plain", TEXT), ("doc", STYLE + TEXT)):
        for seed in (11, 22, 33, 44, 55):
            if kind == "plain" and seed > 22:
                continue
            torch.manual_seed(seed); np.random.seed(seed)
            w = m.generate(text=txt, reference_wav_path=str(REF), cfg_value=2.0, inference_timesteps=10,
                           retry_badcase=True, max_len=4096)
            tag = f"{kind}_{seed}"
            sf.write(OUT / f"{tag}.wav", w, sr)
            r = dict(tag=tag, **score(w, sr, TEXT)); res.append(r); print(r, flush=True)
    res.sort(key=lambda r: r["score"])
    (OUT / "scores.json").write_text(json.dumps(res, indent=1))
    for i, r in enumerate(res[:3], 1):
        shutil.copy(OUT / f"{r['tag']}.wav", LISTEN / f"documentary_{i}_{r['tag']}.wav")
    print("best", res[:3])


if __name__ == "__main__":
    main()
