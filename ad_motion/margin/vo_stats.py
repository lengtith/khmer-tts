"""Per-line tone stats: median pitch, pitch range, loudness, pace.
python margin/vo_stats.py [vo_dir]"""
import json, pathlib, sys
import numpy as np, librosa
D = pathlib.Path(__file__).parent
vo = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else D.parent / "voices/maly/margin/vo")
lines = json.loads((D / "script.json").read_text())
rows = []
for l in lines:
    y, sr = librosa.load(vo / f"{l['id']}.wav", sr=16000)
    f0, v, _ = librosa.pyin(y, fmin=120, fmax=450, sr=sr, frame_length=1024)
    f0 = f0[v & ~np.isnan(f0)]
    rms = librosa.feature.rms(y=y)[0]; act = rms[rms > rms.max() * 0.1]
    rows.append((l["id"], np.median(f0), np.percentile(f0, 90) - np.percentile(f0, 10),
                 20 * np.log10(np.mean(act)), len(l["vo"].replace(" ", "")) / (len(y) / sr)))
for r in rows:
    print("%s  F0 %5.0f Hz  range %4.0f  level %5.1f dB  pace %4.1f c/s" % r)
a = np.array([r[1:] for r in rows])
print("SPREAD  F0 sd %.1f Hz | level sd %.2f dB | pace sd %.2f" % (a[:, 0].std(), a[:, 2].std(), a[:, 3].std()))
