"""Audio helpers for lip-sync: duration, padding, splitting long VO lines at quiet points (ffmpeg + stdlib)."""
import array
import json
import subprocess

SR = 16000          # analysis sample rate
WIN = 0.05          # RMS window, seconds


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def rms_frames(path):
    """RMS per WIN-second window of the mono 16 kHz signal."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[: len(raw) // 2 * 2])
    n = int(SR * WIN)
    out = []
    for i in range(0, len(pcm), n):
        seg = pcm[i:i + n]
        out.append((sum(x * x for x in seg) / max(1, len(seg))) ** 0.5)
    return out


def split_points(rms, total, max_len, search=2.0):
    """Cut times (s) so no piece is longer than max_len; each cut sits at the quietest window in the last
    `search` seconds before the limit (pauses between phrases), never inside the first second of a piece."""
    cuts, start = [], 0.0
    while total - start > max_len:
        lo = start + max(1.0, max_len - search)
        hi = start + max_len
        i0, i1 = int(lo / WIN), max(int(lo / WIN) + 1, int(hi / WIN))
        window = rms[i0:i1] or [0.0]
        k = min(range(len(window)), key=lambda j: window[j])
        cut = round((i0 + k) * WIN + WIN / 2, 3)
        cut = min(cut, hi)
        cuts.append(cut)
        start = cut
    return cuts


def segments(total, cuts):
    edges = [0.0] + list(cuts) + [total]
    return [(edges[i], edges[i + 1]) for i in range(len(edges) - 1)]


def extract(src, dst, start, end):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
                    "-ac", "1", "-ar", "44100", str(dst)], check=True)


def pad_to(src, dst, seconds):
    """Copy as wav, padded with silence to at least `seconds` (some lip-sync models need >= 5 s)."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f"apad=whole_dur={seconds:.3f}",
                    "-ac", "1", "-ar", "44100", str(dst)], check=True)
