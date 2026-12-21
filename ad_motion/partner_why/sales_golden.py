"""Golden-clip candidates for a male 'ads' preset (voice sales_B_31): powerful promo, smooth and soft.
cd ad_motion && ../.venv/bin/python partner_why/sales_golden.py
Writes voices/sales_B_31/golden/cand_<n>.wav (+ a copy in why-iinvited/voice_samples/golden_<n>.wav) and prints pitch stats.
"""
import pathlib, shutil, sys
import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT)]
from vo_style.check import intonation, profile  # noqa: E402

V = ROOT / "voices" / "sales_B_31"; G = V / "golden"; G.mkdir(parents=True, exist_ok=True)
S = pathlib.Path.home() / "Documents/Videos/iInvited/partner-b2b/why-iinvited/voice_samples"
TEXT = (ROOT / "voices" / "maly" / "styles" / "ads" / "prompt.txt").read_text().strip()
import os
ROUND = os.environ.get("ROUND", "1")
INSTRS = {
 "1": ["A powerful yet smooth and soft male promotional voice-over, warm baritone, confident and persuasive, "
       "strong emphasis on key words with a gentle rising and falling melody, polished TV commercial delivery", None],
 "2": ["A powerful male TV advertisement announcer, full projected voice, high energy, punchy strong stress on every "
       "selling word and number, dynamic rising and falling pitch, exciting but smooth, persuasive commercial delivery",
       "An energetic Cambodian male sales promoter on a TV commercial, bold and powerful, emphatic stress on key words, "
       "lively melody with big rises on important words, confident, smooth warm tone, clear and punchy"],
}[ROUND]


def main():
    from voxcpm import VoxCPM
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    n = 0 if ROUND == "1" else 8
    for instr in INSTRS:
        for seed in ((101, 202, 303, 404) if ROUND == "1" else (515, 626, 737, 848)):
            torch.manual_seed(seed); np.random.seed(seed)
            txt = f"({instr}){TEXT}" if instr else TEXT
            w = model.generate(text=txt, reference_wav_path=str(V / "anchor.wav"), cfg_value=2.0 if ROUND == "1" else 2.6,
                               inference_timesteps=10, retry_badcase=True, max_len=4096)
            n += 1; f = G / f"cand_{n}.wav"; sf.write(f, w, sr); shutil.copy(f, S / f"golden_{n}.wav")
            p = profile(w, sr, TEXT); it = intonation(w, sr)
            print(f"cand_{n} instr={bool(instr)} seed={seed} f0 {p['f0']:.0f} cps {p['cps']:.1f} range {it['st_range']:.1f}st "
                  f"sd {it['st_sd']:.2f} pause {p['max_pause']:.2f} dur {len(w)/sr:.1f}s", flush=True)


if __name__ == "__main__":
    main()
