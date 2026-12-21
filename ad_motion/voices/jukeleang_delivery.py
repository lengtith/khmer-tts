"""Jukeleang step 2 (user 2026-12-15: seed 5, closer documentary delivery + mixing). Designed voice, no clone.
Reference = voices/jukeleang_5/anchor.wav, as-is ('orig') and pitched down 2 semitones ('deep', ~106 -> ~95 Hz).
Candidates read the documentary passage with a strong-stress narrator instruction; scored toward the measured
documentary delivery: pace ~10.5 cps, f0 ~95 Hz, pitch movement st_sd ~5.
cd ad_motion && ../.venv/bin/python voices/jukeleang_delivery.py
-> voices/jukeleang/cands/<tag>.wav (+ _mastered.wav), scores.json; top 3 mastered -> voice_samples/jukeleang/v2_*.wav
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation  # noqa: E402
from vo_style.dara_documentary_audition import TEXT, score as base_score  # noqa: E402
from vo_style.master import master  # noqa: E402

SRC = ROOT / "voices/jukeleang_5/anchor.wav"
OUT = ROOT / "voices/jukeleang/cands"
LISTEN = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/jukeleang"
STYLE = ("(A deep, serious Cambodian male documentary narrator, slow and deliberate, dramatic film-trailer delivery, "
         "strong stress and rising-falling intonation on key words, low resonant chest voice, weighty pauses between "
         "phrases, calm gravity, never rushed, never cheerful)")
CPS, F0, ST_SD = 10.5, 95.0, 5.0


def score(w, sr):
    b = base_score(w, sr, TEXT)
    s = (abs(b["cps"] - CPS) * 0.8 + abs(b["f0"] - F0) / 6 + abs(b["st_sd"] - ST_SD) * 0.8
         + max(0, b["max_pause"] - 1.0) * 6 + max(0, b["pauses"] / b["dur"] * 2 - 1.2))
    return {**b, "score": round(float(s), 2)}


def main():
    from pedalboard import Pedalboard, PitchShift
    from voxcpm import VoxCPM
    OUT.mkdir(parents=True, exist_ok=True); LISTEN.mkdir(parents=True, exist_ok=True)
    a, asr = sf.read(SRC, dtype="float32")
    sf.write(OUT / "ref_orig.wav", a, asr)
    sf.write(OUT / "ref_deep.wav", Pedalboard([PitchShift(semitones=-2)])(a, asr), asr)
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = m.tts_model.sample_rate
    res = []
    for ref in ("deep", "orig"):
        for seed in (3, 14, 27, 58):
            if ref == "orig" and seed > 14:
                continue
            torch.manual_seed(seed); np.random.seed(seed)
            w = m.generate(text=STYLE + TEXT, reference_wav_path=str(OUT / f"ref_{ref}.wav"), cfg_value=2.0,
                           inference_timesteps=10, retry_badcase=True, max_len=4096)
            tag = f"{ref}_{seed}"
            sf.write(OUT / f"{tag}.wav", w, sr)
            sf.write(OUT / f"{tag}_mastered.wav", master(w, sr), sr)
            r = dict(tag=tag, **score(w, sr)); res.append(r); print(r, flush=True)
    res.sort(key=lambda r: r["score"])
    (OUT / "scores.json").write_text(json.dumps(res, indent=1))
    for i, r in enumerate(res[:3], 1):
        (LISTEN / f"v2_{i}_{r['tag']}.wav").write_bytes((OUT / f"{r['tag']}_mastered.wav").read_bytes())
    print("best", res[:3])


if __name__ == "__main__":
    main()
