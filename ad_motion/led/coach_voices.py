"""Audition coach-style male voices: design an anchor per description × seed, then clone the same lesson lines from it.

cd ad_motion && ../.venv/bin/python led/coach_voices.py
Writes voices/coach_<key>_<seed>/anchor.wav and Video_Tutorials/LED_Video/voice_samples/coach_<key>_<seed>.wav
"""
import json, pathlib, sys

import numpy as np, soundfile as sf, torch

D = pathlib.Path(__file__).parent
ROOT = D.parent
OUT = pathlib.Path("/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/LED_Video/voice_samples")

STYLES = {
    "A": "A Cambodian male teacher coaching students in a classroom, friendly and encouraging, natural everyday speaking voice, "
         "clear stress on key words, medium pace, not dramatic, not an announcer",
    "B": "A Cambodian male STEM coach explaining electronics to kids, upbeat and lively, conversational, "
         "emphasises important words, smiles while talking, medium pace",
    "C": "A calm Cambodian male tutor, patient and clear, natural conversational tone, gentle emphasis on important words, "
         "relaxed medium pace, sounds like talking to a student",
}
SEEDS = [11, 22]
ANCHOR_TEXT = ("សួស្តីប្អូនៗ! ថ្ងៃនេះ យើងនឹងរៀនពីអំពូល អិលអ៊ីឌី។ ចាំមើលណា ជើងវែង គឺអាណូត ត្រូវភ្ជាប់ទៅបូក។ "
               "ងាយស្រួលណាស់ មែនទេ?")


def main():
    from voxcpm import VoxCPM
    lines = {l["id"]: l["vo"] for l in json.loads((D / "script.json").read_text())}
    sample = " ".join(lines[i] for i in ("04", "05", "06"))
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    OUT.mkdir(parents=True, exist_ok=True)
    keys = sys.argv[1:] or list(STYLES)
    for key in keys:
        for s in SEEDS:
            vdir = ROOT / "voices" / f"coach_{key}_{s}"
            vdir.mkdir(parents=True, exist_ok=True)
            torch.manual_seed(s); np.random.seed(s)
            anchor = model.generate(text=f"({STYLES[key]}){ANCHOR_TEXT}", cfg_value=2.0, inference_timesteps=10,
                                    retry_badcase=True)
            sf.write(vdir / "anchor.wav", anchor, sr)
            torch.manual_seed(1234); np.random.seed(1234)
            wav = model.generate(text=sample, reference_wav_path=str(vdir / "anchor.wav"), cfg_value=2.0,
                                 inference_timesteps=10, retry_badcase=True, max_len=4096)
            sf.write(OUT / f"coach_{key}_{s}.wav", wav, sr)
            print(f"coach_{key}_{s}: anchor {len(anchor) / sr:.1f}s, sample {len(wav) / sr:.1f}s "
                  f"{len(sample.replace(' ', '')) / (len(wav) / sr):.1f} cps", flush=True)


if __name__ == "__main__":
    main()
