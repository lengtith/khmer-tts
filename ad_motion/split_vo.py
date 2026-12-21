"""Split a continuous full-script take into per-line clips at the best pauses.

python split_vo.py voices/<name>/full
Chooses N-1 cuts (in order) among pause candidates, minimising distance to the
position expected from text length, and preferring longer/quieter pauses.
"""
import json, pathlib, sys
import numpy as np, soundfile as sf

D = pathlib.Path(__file__).parent
out = pathlib.Path(sys.argv[1])
import os
lines = json.loads((D / os.environ.get("SCRIPT", "script.json")).read_text())
wav, sr = sf.read(out / "full.wav", dtype="float32")
total = len(wav) / sr

hop = int(0.01 * sr)
fr = wav[: len(wav) // hop * hop].reshape(-1, hop)
db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
db = np.convolve(db, np.ones(5) / 5, mode="same")  # smooth 50 ms
peak = np.percentile(db, 98)

# candidates: every local energy minimum, scored by depth and pause length
cands = []
for i in range(5, len(db) - 5):
    if db[i] == db[i - 5:i + 6].min() and db[i] < peak - 25:
        j0 = i
        while j0 > 0 and db[j0] < peak - 30: j0 -= 1
        j1 = i
        while j1 < len(db) - 1 and db[j1] < peak - 30: j1 += 1
        cands.append(((j0 + j1) / 2 * 0.01, (j1 - j0) * 0.01, peak - db[i]))
# dedupe by centre
uniq = {}
for t, d, depth in cands:
    uniq[round(t, 1)] = max(uniq.get(round(t, 1), (t, d, depth)), (t, d, depth), key=lambda c: c[1])
cands = [c for c in sorted(uniq.values()) if 0.8 < c[0] < total - 1.0]  # skip lead-in/trailing silence

lens = np.array([len(l["vo"].replace(" ", "")) for l in lines], float)
expected = np.cumsum(lens)[:-1] / lens.sum() * total
K, M = len(expected), len(cands)

def cost(k, m):
    t, d, depth = cands[m]
    return 0.5 * abs(t - expected[k]) - 10.0 * min(d, 0.3) - 0.02 * depth

# DP: assign K cuts to increasing candidates, min gap 1.0 s
INF = 1e9
dp = np.full((K, M), INF); bp = np.zeros((K, M), int)
for m in range(M):
    dp[0, m] = cost(0, m)
for k in range(1, K):
    for m in range(M):
        best, arg = INF, -1
        for p in range(m):
            if cands[m][0] - cands[p][0] >= 1.0 and dp[k - 1, p] < best:
                best, arg = dp[k - 1, p], p
        if arg >= 0:
            dp[k, m] = best + cost(k, m); bp[k, m] = arg
m = int(dp[K - 1].argmin()); idx = [m]
for k in range(K - 1, 0, -1):
    m = bp[k, m]; idx.append(m)
cuts = [cands[i][0] for i in reversed(idx)]

bounds = [0.0] + cuts + [total]
for k, l in enumerate(lines):
    a, b = int(bounds[k] * sr), int(bounds[k + 1] * sr)
    sf.write(out / "vo" / f"{l['id']}.wav", wav[a:b], sr)
    pause = [c for c in cands if abs(c[0] - bounds[k + 1]) < 1e-6]
    print(l["id"], f"{bounds[k]:6.2f}-{bounds[k+1]:6.2f}  expected end {([*expected, total])[k]:6.2f}",
          f"pause {pause[0][1]:.2f}s" if pause else "")
