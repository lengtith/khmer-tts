"""Audition 'confident sales' male voices for the Why iInvited partner ad: design an anchor per description x seed,
then clone two ad lines (W0 + W4) from it.   cd ad_motion && ../.venv/bin/python partner_why/sales_voices.py
Writes voices/sales_<key>_<seed>/anchor.wav and ~/Documents/Videos/iInvited/partner-b2b/why-iinvited/voice_samples/sales_<key>_<seed>.wav
"""
import json, pathlib, sys
import numpy as np, soundfile as sf, torch

D = pathlib.Path(__file__).parent; ROOT = D.parent
OUT = pathlib.Path.home() / "Documents/Videos/iInvited/partner-b2b/why-iinvited/voice_samples"
STYLES = {
    "A": "A confident Cambodian businessman in his mid-thirties presenting a product in a TV commercial, warm and persuasive, "
         "strong clear stress on key selling words, medium-fast pace, energetic but trustworthy, professional voice-over",
    "B": "A Cambodian male sales presenter, rich warm baritone, confident and convincing, punchy emphasis on important words "
         "and numbers, short dramatic pauses, polished advertising voice-over",
}
SEEDS = [7, 31]
ANCHOR_TEXT = ("ម្ចាស់ហាងទាំងអស់គ្នា! ឥឡូវនេះ អ្នកអាចលក់ធៀបការឌីជីថល បានយ៉ាងងាយស្រួល។ "
               "ឆាប់ៗ ចុះឈ្មោះថ្ងៃនេះ ឥតគិតថ្លៃ!")


def main():
    from voxcpm import VoxCPM
    lines = {l["id"]: l["vo"] for l in json.loads((D / "script.json").read_text())}
    sample = lines["W0"] + " " + lines["W4"]
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[1:] or list(STYLES):
        for s in SEEDS:
            vdir = ROOT / "voices" / f"sales_{key}_{s}"; vdir.mkdir(parents=True, exist_ok=True)
            torch.manual_seed(s); np.random.seed(s)
            anchor = model.generate(text=f"({STYLES[key]}){ANCHOR_TEXT}", cfg_value=2.0, inference_timesteps=10, retry_badcase=True)
            sf.write(vdir / "anchor.wav", anchor, sr)
            (vdir / "SOURCE.txt").write_text(f"Designed by partner_why/sales_voices.py style {key} seed {s}: {STYLES[key]}\n")
            torch.manual_seed(1234); np.random.seed(1234)
            wav = model.generate(text=sample, reference_wav_path=str(vdir / "anchor.wav"), cfg_value=2.0,
                                 inference_timesteps=10, retry_badcase=True, max_len=4096)
            sf.write(OUT / f"sales_{key}_{s}.wav", wav, sr)
            print(f"sales_{key}_{s}: sample {len(wav) / sr:.1f}s {len(sample.replace(' ', '')) / (len(wav) / sr):.1f} cps", flush=True)


if __name__ == "__main__":
    main()
