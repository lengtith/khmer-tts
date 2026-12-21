"""Record a script with a voice STYLE: every chunk continues from the style's golden clip, so all chunks share
one tone anchor. (Continuing from the previous chunk's last line was tried and rushed every take: 15-16 cps.)

cd ad_motion && ../.venv/bin/python vo_style/record.py <pkg_dir> <name> <tutorial|ads> [seed]
  (or STYLE=tutorial ../.venv/bin/python diode/diode_vo.py - every *_vo.py goes through res_vo.main)
  CANDS=6   takes per chunk (default 6)
  ONLY=4    redo only chunk 4 (comma list); the other chunks are kept
Writes voices/<voice>/<name>/vo/<id>.wav and <pkg>/out/vo_report.txt
"""
import json, os, pathlib, sys

import numpy as np, soundfile as sf

from .styles import ROOT, load_preset
from .check import flags, measure, score
from .rerecord import next_action

sys.path[:0] = [str(ROOT / "ldr")]
from ldr_vo import chunks, take_ok, write_lines  # noqa: E402


def match_pitch(w, sr, target_f0, f0, max_st=2.0):
    """Shift a take so its median pitch sits on the style's (intonation inside the take is kept)."""
    if not f0 or not target_f0:
        return w
    st = float(np.clip(12 * np.log2(target_f0 / f0), -max_st, max_st))
    if abs(st) < 0.15:
        return w
    from pedalboard import PitchShift
    return PitchShift(semitones=st)(np.asarray(w, dtype=np.float32), sr).astype(np.float32)


def continuation_inputs(preset):
    """generate() kwargs that make a take continue from the style's golden clip ({} if it has no transcript)."""
    if not preset.prompt_text or preset.prompt_wav is None:
        return {}
    return {"prompt_wav_path": str(preset.prompt_wav), "prompt_text": preset.prompt_text}


class _Recorder:
    def __init__(self, preset, pkg, vo_out, subs):
        import torch
        from voxcpm import VoxCPM
        self.torch, self.preset, self.pkg, self.vo_out, self.subs = torch, preset, pkg, vo_out, subs
        self.model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False)
        self.sr = self.model.tts_model.sample_rate

    def cdir(self, ci):
        d = self.pkg / "out" / f"vo_chunk_{ci}"
        (d / "vo").mkdir(parents=True, exist_ok=True)
        (d / "script.json").write_text(json.dumps(self.subs[ci], ensure_ascii=False))
        return d

    def take(self, ci, seeds):
        """Best of len(seeds) takes of chunk ci, continuing from the style's golden clip."""
        sub, p = self.subs[ci], self.preset
        text = " ".join(l["vo"] for l in sub)
        kw = dict(text=text, reference_wav_path=str(p.ref), cfg_value=2.0, inference_timesteps=10,
                  retry_badcase=True, max_len=4096, **continuation_inputs(p))
        cd, best = self.cdir(ci), None
        for s in seeds:
            self.torch.manual_seed(s); np.random.seed(s)
            w = self.model.generate(**kw)
            if p.pitch_match:                     # e.g. jukeleang_ref: its clone drifts 101-138 Hz between takes
                w = match_pitch(w, self.sr, p.f0, measure(w, self.sr, text, p.f0_praat)["f0"])
            m = measure(w, self.sr, text, p.f0_praat)
            t = {"seed": s, "wav": w, "m": m, "score": score(m, p), "flags": flags(m, p)}
            sf.write(cd / f"cand_{s}.wav", w, self.sr)
            print(f"chunk {ci} seed {s}: f0 {m['f0']:.0f} cps {m['cps']:.1f} range {m['st_range']:.1f}st "
                  f"pause {m['max_pause']:.2f} score {t['score']:.2f} {' '.join(t['flags'])}", flush=True)
            if best is None or t["score"] < best["score"]:
                best = t
        return best

    def commit(self, ci, t):
        """Write the take's lines. A too-fast take (skipped words) never replaces lines: rejected.wav only."""
        cd = self.cdir(ci)
        if not take_ok(t["m"]["cps"]):
            sf.write(cd / "rejected.wav", t["wav"], self.sr)
            return False
        sf.write(cd / "full.wav", t["wav"], self.sr)             # raw take (measured / kept for ONLY= runs)
        write_lines(self.vo_out, self.subs[ci], t["wav"], self.sr, cd)
        if self.preset.master:              # e.g. Jukeleang: documentary mix on each written line (split_vo reads the
            from .master import master, trim_pauses   # raw full.wav, so mastering must come after the split)
            for l in self.subs[ci]:
                f = self.vo_out / f"{l['id']}.wav"
                w, sr = sf.read(f, dtype="float32")
                sf.write(f, trim_pauses(master(w, sr), sr), sr)   # template: no stalls > 0.7 s
        return True

    def existing(self, ci):
        """A chunk kept from an earlier run (ONLY=...): measure its full.wav."""
        w, sr = sf.read(self.pkg / "out" / f"vo_chunk_{ci}" / "full.wav", dtype="float32")
        text = " ".join(l["vo"] for l in self.subs[ci])
        m = measure(w, sr, text, self.preset.f0_praat)
        return {"seed": -1, "wav": w, "m": m, "score": score(m, self.preset), "flags": flags(m, self.preset)}


def check_only(only, n, pkg):
    """ONLY=... must name real chunks, and every kept chunk needs its earlier take (out/vo_chunk_k/full.wav)."""
    bad = sorted(k for k in only if not 0 <= k < n)
    if bad:
        raise SystemExit(f"ONLY={','.join(map(str, bad))}: this script has chunks 0-{n - 1}")
    missing = [k for k in range(n) if k not in only and not (pkg / "out" / f"vo_chunk_{k}" / "full.wav").exists()]
    if missing:
        raise SystemExit(f"chunks {missing} have no earlier take (out/vo_chunk_k/full.wav): add them to ONLY")


def words_check(vo_out, script_lines):
    """Final gate on the FINISHED line files (after split/trim/master): does every line end with its script's last
    words? Khmer speech-to-text (vo_style.asr_check). User 2026-12-16: never render a cut-off sentence.
    Returns report lines; 'MISSING WORDS' = re-record that line's chunk (ONLY=k) before rendering."""
    if os.environ.get("ASR_CHECK", "1") == "0":
        return ["words check skipped (ASR_CHECK=0)"]
    from .asr_check import check as said, CUT_TAIL
    bad, out = [], []
    for l in script_lines:
        f = vo_out / f"{l['id']}.wav"
        if not f.exists():
            continue
        w, sr = sf.read(f, dtype="float32")
        r = said(w, sr, l["vo"], full=False)
        if r["tail"] < CUT_TAIL:
            bad.append(l["id"]); out.append(f"line {l['id']} chunk {l['chunk']}: ending {r['tail']:.2f}  heard ...{r['heard_end']}")
    return out + ([f"MISSING WORDS: lines {bad} (re-record with ONLY=<chunk>)"] if bad else ["all lines say their whole text"])


def record(pkg, name, style, voice="maly", seed0=1234, cands=6):
    preset = load_preset(voice, style)              # fails loudly (no style / unknown) before the model loads
    pkg = (ROOT / pkg).resolve() if not pathlib.Path(pkg).is_absolute() else pathlib.Path(pkg)
    subs = chunks(json.loads((pkg / "script.json").read_text()))
    n = len(subs)
    only = {int(x) for x in os.environ["ONLY"].split(",")} if os.environ.get("ONLY") else set(range(n))
    check_only(only, n, pkg)                         # before the model loads
    vo_out = ROOT / "voices" / voice / name / "vo"
    vo_out.mkdir(parents=True, exist_ok=True)
    R = _Recorder(preset, pkg, vo_out, subs)
    seeds = lambda ci, extra=0: [seed0 + ci * 100 + extra + k for k in range(cands)]   # noqa: E731

    takes, rounds = {}, [0] * n
    for ci in range(n):                              # first pass
        if ci not in only:
            takes[ci] = R.existing(ci)
            continue
        takes[ci] = R.take(ci, seeds(ci))
        R.commit(ci, takes[ci])
    first = gens = len(only) * cands

    while True:                                      # re-record drifting chunks, within the budget
        flagged = [ci in only and bool(takes[ci]["flags"]) for ci in range(n)]
        k = next_action(flagged, rounds, gens, first, cands)
        if k is None:
            break
        rounds[k] += 1
        print(f"re-recording chunk {k} (round {rounds[k]}): {' '.join(takes[k]['flags'])}", flush=True)
        new = R.take(k, seeds(k, 1000 * rounds[k]))
        gens += cands
        if new["score"] < takes[k]["score"]:         # chunks are independent: only this one changes
            takes[k] = new
            R.commit(k, new)

    rows = [{"chunk": ci, "seed": t["seed"], "f0": round(t["m"]["f0"]), "cps": round(t["m"]["cps"], 1),
             "st_range": round(t["m"]["st_range"], 1), "flags": t["flags"], "rounds": rounds[ci]}
            for ci, t in sorted(takes.items())]
    lines = [f"style {style}: f0 {preset.f0:.0f} cps {preset.cps:.1f} range {preset.st_range:.1f}st"]
    lines += [f"chunk {r['chunk']}  seed {r['seed']}  f0 {r['f0']}  cps {r['cps']}  range {r['st_range']}st  "
              f"rounds {r['rounds']}  {'OK' if not r['flags'] else 'OFF: ' + ', '.join(r['flags'])}" for r in rows]
    off = [r["chunk"] for r in rows if r["flags"]]
    lines.append(f"STILL OFF: chunks {off}" if off else "all chunks match the style")
    lines += words_check(vo_out, [l for sub in subs for l in sub])
    (pkg / "out" / "vo_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3:
        raise SystemExit(__doc__)
    record(a[0], a[1], a[2], os.environ.get("VOICE", "maly"), int(a[3]) if len(a) > 3 else 1234,
           int(os.environ.get("CANDS") or 6))
