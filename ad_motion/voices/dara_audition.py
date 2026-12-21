"""Audition a NEW designed male explainer voice ("Dara"): an anchor per description x seed (VoxCPM2 voice design,
no cloning of any real person), then the same explainer sample cloned from each anchor.

cd ad_motion && ../.venv/bin/python voices/dara_audition.py [A B C]
Writes voices/dara_<key>_<seed>/anchor.wav and ~/Documents/Videos/seksaahub/voice_samples/dara/dara_<key>_<seed>.wav
"""
import pathlib, sys

import numpy as np, soundfile as sf, torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path.home() / "Documents/Videos/seksaahub/voice_samples/dara"

STYLES = {
    "A": "A young Cambodian man presenting a fast science explainer for social media, energetic and confident, "
         "curious, clear stress on key words, quick pace with short pauses, warm mid-low voice",
    "B": "A Cambodian male science storyteller, lively and intriguing, natural and conversational, "
         "emphasises surprising facts, brisk pace, friendly smile in the voice",
    "C": "A calm confident Cambodian male documentary narrator, deep warm voice, clear and engaging, "
         "moderately fast pace, not an announcer",
}
SEEDS = [7, 42]
ANCHOR_TEXT = ("តើអ្នកដឹងទេថា កុំព្យូទ័រមួយប្រភេទ អាចគិតលឿនជាងកុំព្យូទ័រធម្មតារាប់លានដង? "
               "ថ្ងៃនេះ យើងនឹងស្វែងយល់ថាវាជាអ្វី ហើយវាដំណើរការយ៉ាងដូចម្តេច។")
SAMPLE = ("កុំព្យូទ័រធម្មតា ប្រើប៊ីត ដែលមានតែលេខសូន្យ ឬលេខមួយ។ ប៉ុន្តែកុំព្យូទ័រកង់ទិច ប្រើគីប៊ីត "
          "ដែលអាចជាសូន្យ និងមួយក្នុងពេលតែមួយ។ នេះហើយ ជាអាថ៌កំបាំងនៃល្បឿនដ៏អស្ចារ្យរបស់វា!")


def main():
    from voxcpm import VoxCPM
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[1:] or list(STYLES):
        for s in SEEDS:
            vdir = ROOT / "voices" / f"dara_{key}_{s}"
            vdir.mkdir(parents=True, exist_ok=True)
            torch.manual_seed(s); np.random.seed(s)
            anchor = model.generate(text=f"({STYLES[key]}){ANCHOR_TEXT}", cfg_value=2.0, inference_timesteps=10,
                                    retry_badcase=True)
            sf.write(vdir / "anchor.wav", anchor, sr)
            (vdir / "SOURCE.txt").write_text(f"Designed voice (no clone): style {key} {STYLES[key]!r}, seed {s}\n")
            torch.manual_seed(1234); np.random.seed(1234)
            wav = model.generate(text=SAMPLE, reference_wav_path=str(vdir / "anchor.wav"), cfg_value=2.0,
                                 inference_timesteps=10, retry_badcase=True, max_len=4096)
            both = np.concatenate([anchor, np.zeros(int(sr * 0.6)), wav])
            sf.write(OUT / f"dara_{key}_{s}.wav", both, sr)
            print(f"dara_{key}_{s}: anchor {len(anchor) / sr:.1f}s, sample {len(wav) / sr:.1f}s "
                  f"{len(SAMPLE.replace(' ', '')) / (len(wav) / sr):.1f} cps", flush=True)


if __name__ == "__main__":
    main()
