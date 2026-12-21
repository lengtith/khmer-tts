"""Khmer Maly VO for the Resistor explainer — reuses the LDR chunked one-take pipeline.

cd ad_motion && ../.venv/bin/python resistor/res_vo.py [seed]     ONLY=2,4 to redo chunks
  CANDS=6  -> record 6 seeds per chunk and keep the take closest to TARGET (pitch, speed, level, no long stall)
Writes voices/maly/resistor/vo/<id>.wav
"""
import json, os, pathlib, sys

import numpy as np, soundfile as sf

D = pathlib.Path(__file__).parent
ROOT = D.parent
sys.path.insert(0, str(ROOT / "ldr"))
from ldr_vo import chunks, take_ok, write_lines  # noqa: E402

# the narration's own voice (median of the clean chunks 0, 2, 3, 4 of the first take)
TARGET = {"f0": 215.0, "cps": 12.7, "rms": -28.0}
TARGETS = {"maly": TARGET, "male": {"f0": 143.0, "cps": 12.7, "rms": -28.0},
           "coach": {"f0": 155.0, "cps": 13.0, "rms": -26.0}}   # coach = voices/coach/anchor.wav (style B, user pick)   # male = voices/male/anchor.wav
MAX_PAUSE = 0.8


def profile(w, sr, text):
    """Pitch (median f0), speed (chars/s), level (dB RMS) and longest internal pause of one take."""
    import librosa
    f0, _, _ = librosa.pyin(w, fmin=70, fmax=450, sr=sr, frame_length=2048)
    f = f0[~np.isnan(f0)]
    hop = int(0.01 * sr)
    fr = w[: len(w) // hop * hop].reshape(-1, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    loud = np.where(db >= db.max() - 35)[0]
    q = db[loud[0]:loud[-1] + 1] < db.max() - 35 if len(loud) else np.zeros(0, bool)
    longest = run = 0
    for v in q:
        run = run + 1 if v else 0
        longest = max(longest, run)
    return {"f0": float(np.median(f)) if len(f) else 0.0, "cps": len(text.replace(" ", "")) / (len(w) / sr),
            "rms": float(20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)), "max_pause": longest / 100}


def score(p, tgt=TARGET):
    """Lower = closer to the rest of the narration. Pitch and speed dominate; long stalls are punished."""
    return (abs(p["f0"] - tgt["f0"]) / 12 + abs(p["cps"] - tgt["cps"]) / 1.0 + abs(p["rms"] - tgt["rms"]) / 6
            + max(0.0, p["max_pause"] - MAX_PAUSE) * 6 + (100 if not take_ok(p["cps"]) else 0))


def pick(profiles, tgt=TARGET):
    return min(range(len(profiles)), key=lambda i: score(profiles[i], tgt))


def ref_wav(voice):
    """A real clip (reference.wav) if the voice has one, else its designed anchor."""
    d = ROOT / "voices" / voice
    return d / "reference.wav" if (d / "reference.wav").exists() else d / "anchor.wav"


def main(pkg=D, name="resistor", voice="maly", style=None):
    """Record pkg/script.json with `voice` into voices/<voice>/<name>/vo.

    Maly always goes through vo_style (a style is required: STYLE=tutorial|ads), chained chunks + auto re-takes.
    Other voices (male, coach) keep the old path below, with TARGET_* / REF_WAV overrides."""
    if voice == "maly":
        sys.path.insert(0, str(ROOT))
        from vo_style.record import record
        return record(pkg, name, style or os.environ.get("STYLE"), voice,
                      int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1234,
                      int(os.environ.get("CANDS") or 6))
    tgt = dict(TARGETS.get(voice, TARGET))
    if os.environ.get("TARGET_F0"):      # match a re-take to the rest of THIS narration (its median pitch)
        tgt["f0"] = float(os.environ["TARGET_F0"])
    for k in ("cps", "rms"):             # TARGET_CPS / TARGET_RMS: match a re-take to one chosen good chunk
        if os.environ.get(f"TARGET_{k.upper()}"):
            tgt[k] = float(os.environ[f"TARGET_{k.upper()}"])
    import torch
    from voxcpm import VoxCPM
    seed0 = int(sys.argv[1]) if len(sys.argv) > 1 else 1234
    only = set(os.environ["ONLY"].split(",")) if os.environ.get("ONLY") else None
    lines = json.loads((pkg / "script.json").read_text())
    ref = pathlib.Path(os.environ["REF_WAV"]) if os.environ.get("REF_WAV") else ref_wav(voice)   # e.g. the best chunk
    vo_out = ROOT / "voices" / voice / name / "vo"
    vo_out.mkdir(parents=True, exist_ok=True)
    model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
    sr = model.tts_model.sample_rate
    report = []
    for ci, sub in enumerate(chunks(lines)):
        if only is not None and str(ci) not in only:
            continue
        cdir = pkg / "out" / f"vo_chunk_{ci}"
        (cdir / "vo").mkdir(parents=True, exist_ok=True)
        (cdir / "script.json").write_text(json.dumps(sub, ensure_ascii=False))
        text = " ".join(l["vo"] for l in sub)
        chars = len(text.replace(" ", ""))
        ncand = int(os.environ.get("CANDS", 0))
        if ncand:        # several takes, keep the one that sounds most like the rest of the narration
            takes = []
            for attempt in range(ncand):
                seed = seed0 + attempt
                torch.manual_seed(seed); np.random.seed(seed)
                w = model.generate(text=text, reference_wav_path=str(ref), cfg_value=2.0,
                                   inference_timesteps=10, retry_badcase=True, max_len=4096)
                pr = profile(w, sr, text)
                sf.write(cdir / f"cand_{seed}.wav", w, sr)
                print(f"chunk {ci} seed {seed}: f0 {pr['f0']:.0f} cps {pr['cps']:.1f} rms {pr['rms']:.1f} "
                      f"pause {pr['max_pause']:.2f}  score {score(pr, tgt):.2f}", flush=True)
                takes.append((seed, w, pr))
            best = pick([t[2] for t in takes], tgt)
            seed, wav, _ = takes[best]
            cps = chars / (len(wav) / sr)
            print(f"chunk {ci}: picked seed {seed}", flush=True)
        else:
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
        if not take_ok(cps):         # never overwrite the lines with a take that failed the speed check
            sf.write(cdir / "rejected.wav", wav, sr)
            continue
        sf.write(cdir / "full.wav", wav, sr)
        write_lines(vo_out, sub, wav, sr, cdir)
    for r in report:
        print("chunk %d  seed %d  %.1fs  %.1f chars/s" % r, "" if take_ok(r[3]) else "  <-- REJECTED")
    bad = [r[0] for r in report if not take_ok(r[3])]
    if bad:
        raise SystemExit(f"chunks {bad} never produced a clean take (ONLY=...)")


if __name__ == "__main__":
    main()
