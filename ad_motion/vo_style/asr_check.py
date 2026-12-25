"""Did the take say the WHOLE line? Khmer speech-to-text (seanghay/whisper-small-khmer-v2, public HF model) + an
in-order character match against the script. User 2026-12-16: VoxCPM sometimes stops before the last words of a chunk
("cut ... not complete sentence"); silence checks cannot see it (the line can end cleanly, just early).

  tail  = share of the script's last TAIL_CHARS letters found, in order, near the end of the transcript (1.0 = ending said)
  cover = share of all script letters matched in order (low = skipped words in the middle)
cd ad_motion && ../.venv/bin/python -m vo_style.asr_check <pkg> <voice>     (report for voices/<voice>/<pkg>/vo)
"""
import difflib, functools, json, pathlib, re, sys

import numpy as np

MODEL = "seanghay/whisper-small-khmer-v2"
TAIL_CHARS = 10
_SKIP = re.compile(r"[\s។៕,\.!?​]")


def letters(s):
    return _SKIP.sub("", s)


def pick_device(torch):
    """NVIDIA GPU (Linux PC, Colab), then Apple GPU (Mac), then CPU."""
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


@functools.lru_cache(maxsize=1)
def _model():
    import torch
    from transformers import WhisperProcessor, WhisperForConditionalGeneration
    dev = pick_device(torch)
    return WhisperProcessor.from_pretrained(MODEL), WhisperForConditionalGeneration.from_pretrained(MODEL).to(dev).eval(), dev


WIN = 8.0     # s per window: Khmer costs many tokens per letter, Whisper stops at 448 tokens (25 s windows came back cut)


def _asr(seg):
    import torch
    proc, model, dev = _model()
    f = proc(seg, sampling_rate=16000, return_tensors="pt").input_features.to(dev)
    with torch.no_grad():
        ids = model.generate(f, max_new_tokens=440)
    return proc.batch_decode(ids, skip_special_tokens=True)[0]


def _cuts(w, n):
    """Window ends at the quietest 10 ms near every n samples, so words are not split between windows."""
    hop = 160; e = np.convolve(w ** 2, np.ones(hop) / hop, "same")
    cuts, a = [0], 0
    while len(w) - a > n * 1.25:
        lo, hi = a + int(n * 0.7), a + n
        b = lo + int(np.argmin(e[lo:hi])); cuts.append(b); a = b
    return cuts + [len(w)]


def transcribe(w, sr, last=None):
    """Khmer text of a take, in ~8 s windows cut at pauses. last=s: only the final s seconds (ending check)."""
    import librosa
    w = librosa.resample(np.asarray(w, dtype=np.float32), orig_sr=sr, target_sr=16000)
    if last:
        return _asr(w[-int(last * 16000):])
    c = _cuts(w, int(WIN * 16000))
    return " ".join(_asr(w[a:b]) for a, b in zip(c, c[1:]) if b - a > 8000)


def _matched(a, b):
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())


SPOKEN = {"llm": "អែលអែលអឹម", "ai": "អេអាយ", "led": "អិលអ៊ីឌី",   # the ASR writes Latin for what the VO spells in Khmer
          # words the script may write in English (user 2026-12-24): both sides become Khmer before comparing
          "firefox": "ហ្វាយអឺហ្វក់", "developer": "ឌីវេឡុបភ័រ", "slider": "ស្លាយឌ័រ",
          "login": "ឡុកអ៊ីន", "engine": "អេនជីន", "safari": "សាហ្វារី", "edge": "អេដ្ជ", "chrome": "ខ្រូម", "form": "ហ្វម",
          "variable": "វ៉ារីអេប៊ល", "let": "ឡេត", "const": "ខនស្ត", "name": "ណេម", "score": "ស្គ័រ",
          "console": "ខនសូល", "log": "ឡុក", "camel": "ខេមែល", "case": "ខេស", "camelcase": "ខេមែលខេស", "error": "អេរ័រ"}
CUT_TAIL = 0.75    # ending score below this = last words missing (llm_intro: cut endings 0.4-0.7, complete 0.8-1.0)


def compare(script, heard):
    script, heard = (re.sub(r"[A-Za-z]+", lambda m: SPOKEN.get(m.group(0).lower(), m.group(0)), t) for t in (script, heard))
    s, h = letters(script), letters(heard)
    tail = s[-TAIL_CHARS:]
    return {"tail": _matched(tail, h[-(TAIL_CHARS * 2 + 6):]) / max(1, len(tail)),
            "cover": _matched(s, h) / max(1, len(s)), "heard_end": heard[-40:]}


def check(w, sr, script, full=True):
    """Ending from the last 7 s on its own (clean window); cover from the whole take when full."""
    end = transcribe(w, sr, last=7.0)
    r = compare(script, end)
    if full:
        r["cover"] = compare(script, transcribe(w, sr))["cover"]
    return r


def main():
    import soundfile as sf
    pkg, voice = sys.argv[1], sys.argv[2]
    root = pathlib.Path(__file__).resolve().parent.parent
    lines = json.loads((root / pkg / "script.json").read_text())
    for l in lines:
        w, sr = sf.read(root / "voices" / voice / pkg / "vo" / f"{l['id']}.wav", dtype="float32")
        r = check(w, sr, l["vo"])
        print(f"{l['id']} tail {r['tail']:.2f} cover {r['cover']:.2f}  ...{r['heard_end']}", flush=True)


if __name__ == "__main__":
    main()
