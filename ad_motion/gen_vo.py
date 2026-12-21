"""Consistent Khmer voiceover with VoxCPM2.

Step 1 makes ONE anchor clip per voice from a style description (voice design).
Step 2 generates every script line by cloning that anchor
(reference_wav_path + prompt continuation), with a fixed seed, so timbre,
tone and pace stay the same across lines.

python gen_vo.py <voice_name> [line ids...]       e.g.  python gen_vo.py female 03 05
If voices/<voice_name>/reference.wav exists (a real voice clip), lines are cloned from it directly.
Outputs: voices/<voice_name>/anchor.wav, voices/<voice_name>/vo/<id>.wav
"""
import json, pathlib, sys
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM

D = pathlib.Path(__file__).parent
VOICES = {
    "female": "A young Cambodian woman narrator, warm, friendly and bright, clear articulation, steady medium pace, even consistent tone",
    "male": "A young Cambodian man narrator, warm and confident, clear articulation, steady medium pace, even consistent tone",
    "teacher": "A gentle Cambodian female teacher, calm and caring, clear articulation, slightly slow steady pace, even consistent tone",
}
ANCHOR_TEXT = "សួស្តី! ថ្ងៃនេះ យើងនឹងស្វែងយល់ពីរបៀបដែលកុមារ រៀនសរសេរកូដ ដោះស្រាយបញ្ហា និងបង្កើតអ្វីដែលថ្មីៗ ដោយខ្លួនឯង។"
SEED = 1234


def seed(n):
    torch.manual_seed(n)
    np.random.seed(n)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "female"
    only = sys.argv[2:]
    out = D / "voices" / name
    (out / "vo").mkdir(parents=True, exist_ok=True)
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate

    ref = out / "reference.wav"  # real-voice clip, no transcript -> reference-only cloning
    if ref.exists():
        for ln in json.loads((D / "script.json").read_text()):
            if only and ln["id"] not in only:
                continue
            seed(SEED)
            wav = model.generate(text=ln["vo"], reference_wav_path=str(ref),
                                 cfg_value=2.0, inference_timesteps=10, retry_badcase=True)
            sf.write(out / "vo" / f"{ln['id']}.wav", wav, sr)
            print(ln["id"], f"{len(wav)/sr:.2f}s", flush=True)
        return

    anchor = out / "anchor.wav"
    if not anchor.exists():
        seed(SEED)
        wav = model.generate(text=f"({VOICES[name]}){ANCHOR_TEXT}", cfg_value=2.0,
                             inference_timesteps=10, retry_badcase=True)
        sf.write(anchor, wav, sr)
        print(f"anchor {len(wav)/sr:.2f}s", flush=True)

    for ln in json.loads((D / "script.json").read_text()):
        if only and ln["id"] not in only:
            continue
        seed(SEED)
        wav = model.generate(
            text=ln["vo"],
            reference_wav_path=str(anchor),
            prompt_wav_path=str(anchor), prompt_text=ANCHOR_TEXT,
            cfg_value=2.0, inference_timesteps=10, retry_badcase=True,
        )
        sf.write(out / "vo" / f"{ln['id']}.wav", wav, sr)
        print(ln["id"], f"{len(wav)/sr:.2f}s", flush=True)


if __name__ == "__main__":
    main()
