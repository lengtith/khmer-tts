"""Khmer Maly VO for the LDR lesson — one continuous take per chapter chunk (never per line).

cd ad_motion && ../.venv/bin/python ldr/ldr_vo.py [seed]      ONLY=3,4 to redo chunks
Chunks come from script.json "chunk". A take spoken faster than MAX_CPS chars/s means skipped words:
it is rejected and retried with the next seed. Writes voices/maly/ldr/vo/<id>.wav
"""
import json, os, pathlib, shutil, subprocess, sys

import numpy as np, soundfile as sf

D = pathlib.Path(__file__).parent
ROOT = D.parent
MAX_CPS = 15.0   # clean Khmer takes here run 11–14 chars/s; faster = skipped words


def chunks(lines):
    out = {}
    for l in lines:
        out.setdefault(l["chunk"], []).append(l)
    return [out[k] for k in sorted(out)]


def take_ok(cps):
    return cps <= MAX_CPS


def trim(wav, sr, thresh_db=-50, keep=0.12, tail=0.3, fade_in=0.015, fade_out=0.04):
    """Cut leading/trailing silence. The tail keeps `tail` s after the last sound and fades out, so a soft final
    syllable is never clipped (2026-12-16: 0.12 s at -40 dB chopped line ends -> next line seemed to cut in)."""
    hop = int(0.01 * sr)
    fr = wav[: len(wav) // hop * hop].reshape(-1, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    loud = np.where(db > db.max() + thresh_db)[0]
    if not len(loud):
        return wav
    a = max(0, loud[0] * hop - int(keep * sr))
    b = min(len(wav), (loud[-1] + 1) * hop + int(tail * sr))
    w = np.array(wav[a:b], dtype=np.float32)
    fi, fo = min(len(w), int(fade_in * sr)), min(len(w), int(fade_out * sr))
    w[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    w[len(w) - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
    return w


def write_lines(vo_dir, sub, wav, sr, cdir=None):
    """One-line chunk: the take IS the line (trimmed). Otherwise split at pauses with split_vo.py."""
    vo_dir = pathlib.Path(vo_dir)
    if len(sub) == 1:
        sf.write(vo_dir / f"{sub[0]['id']}.wav", trim(wav, sr), sr)
        return
    subprocess.run([sys.executable, str(ROOT / "split_vo.py"), str(cdir)], check=True,
                   env={**os.environ, "SCRIPT": str(cdir.relative_to(ROOT) / "script.json")})
    for l in sub:
        shutil.copy(cdir / "vo" / f"{l['id']}.wav", vo_dir / f"{l['id']}.wav")


def main():
    import torch
    from voxcpm import VoxCPM
    seed0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1234
    only = set(os.environ["ONLY"].split(",")) if os.environ.get("ONLY") else None   # e.g. ONLY=3,4,5
    lines = json.loads((D / "script.json").read_text())
    ref = ROOT / "voices" / "maly" / "reference.wav"
    vo_out = ROOT / "voices" / "maly" / "ldr" / "vo"
    vo_out.mkdir(parents=True, exist_ok=True)
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    report = []
    for ci, sub in enumerate(chunks(lines)):
        if only is not None and str(ci) not in only:
            continue
        cdir = D / "out" / f"vo_chunk_{ci}"
        (cdir / "vo").mkdir(parents=True, exist_ok=True)
        (cdir / "script.json").write_text(json.dumps(sub, ensure_ascii=False))
        text = " ".join(l["vo"] for l in sub)
        chars = len(text.replace(" ", ""))
        for attempt in range(5):
            seed = seed0 + attempt
            torch.manual_seed(seed); np.random.seed(seed)
            wav = model.generate(text=text, reference_wav_path=str(ref), cfg_value=2.0,
                                 inference_timesteps=10, retry_badcase=True, max_len=4096)
            cps = chars / (len(wav) / sr)
            print(f"chunk {ci} seed {seed}: {len(wav) / sr:.1f}s {cps:.1f} chars/s", flush=True)
            if take_ok(cps):
                break
        report.append((ci, seed, len(wav) / sr, cps))
        sf.write(cdir / "full.wav", wav, sr)
        write_lines(vo_out, sub, wav, sr, cdir)
    for r in report:
        print("chunk %d  seed %d  %.1fs  %.1f chars/s" % r, "" if take_ok(r[3]) else "  <-- REJECTED: too fast, words skipped")
    bad = [r[0] for r in report if not take_ok(r[3])]
    if bad:
        raise SystemExit(f"chunks {bad} never produced a clean take — shorten them or try other seeds (ONLY=...)")


if __name__ == "__main__":
    main()
