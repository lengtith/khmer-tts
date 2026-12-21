"""Place split VO lines on scene starts, append the contact end card, and mix over the original music.

python robot/mix_vo.py <video_in> <vo_dir> <video_out>
Lines with "skip": true are not placed. A line whose start >= the video length goes on the end card,
whose length is fitted to that line (min 6 s).
"""
import json, pathlib, subprocess, sys
import numpy as np, soundfile as sf

D = pathlib.Path(__file__).parent
video, vo_dir, out = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
lines = [l for l in json.loads((D / "script.json").read_text()) if not l.get("skip")]
LEAD, TAIL, MAX_SPEED, SR = 0.25, 0.25, 1.15, 48000
tmp = D / "_tmp"; tmp.mkdir(exist_ok=True)


def run(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def trim(w, sr, thr_db=-40):
    hop = int(0.01 * sr)
    e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    on = np.where(e > e.max() + thr_db)[0]
    return w[max(on[0] - 3, 0) * hop: min(on[-1] + 6, len(e)) * hop]


def load(l):
    w, sr = sf.read(vo_dir / f"{l['id']}.wav", dtype="float32")
    w = trim(w, sr)
    if sr != SR:
        sf.write(tmp / "in.wav", w, sr); run("-i", tmp / "in.wav", "-ar", SR, tmp / "rs.wav")
        w, _ = sf.read(tmp / "rs.wav", dtype="float32")
    return w


base = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "csv=p=0", video]))
clips = {l["id"]: load(l) for l in lines}
card_lines = [l for l in lines if l["start"] >= base - 0.01]
card = 0.0
if card_lines:
    need = LEAD + sum(len(clips[l["id"]]) / SR for l in card_lines) + 1.6
    card = max(6.0, round(need, 2))
    for l in card_lines:
        l["start"], l["end"] = base, base + card
total = base + card

# ---- video: original + end card (bg slow push-in, foreground fades in from black)
vid = video
if card:
    fr = int(card * 30)
    run("-loop", "1", "-i", D / "endcard_bg.png", "-loop", "1", "-i", D / "endcard_fg.png",
        "-filter_complex",
        f"[0:v]scale=1188:2112,zoompan=z='1+0.06*on/{fr}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={fr}:s=1080x1920:fps=30,"
        f"fade=in:st=0:d=0.6[b];[1:v]format=rgba,fade=in:st=0.35:d=0.6:alpha=1[f];"
        f"[b][f]overlay=0:0,format=yuv420p[v]",
        "-map", "[v]", "-t", card, "-r", 30, "-c:v", "libx264", "-crf", 18, "-pix_fmt", "yuv420p", tmp / "card.mp4")
    run("-i", video, "-an", "-c:v", "libx264", "-crf", 18, "-r", 30, "-pix_fmt", "yuv420p", tmp / "main.mp4")
    (tmp / "list.txt").write_text(f"file '{tmp / 'main.mp4'}'\nfile '{tmp / 'card.mp4'}'\n")
    run("-f", "concat", "-safe", 0, "-i", tmp / "list.txt", "-c", "copy", tmp / "full.mp4")
    vid = tmp / "full.mp4"

# ---- music: original track, extended under the card with a later section of the same music
run("-i", video, "-vn", "-ac", 2, "-ar", SR, tmp / "music_main.wav")
music, _ = sf.read(tmp / "music_main.wav", dtype="float32")
if card:
    run("-ss", 41.0, "-t", card, "-i", video, "-vn", "-ac", 2, "-ar", SR,
        "-af", f"afade=in:d=0.4,afade=out:st={card - 2.0}:d=2.0", tmp / "music_card.wav")
    ext, _ = sf.read(tmp / "music_card.wav", dtype="float32")
    music = np.concatenate([music, ext])
sf.write(tmp / "music.wav", music, SR)

# ---- VO track
track = np.zeros(int(total * SR) + SR, np.float32)
cursor = 0.0
for l in lines:
    w = clips[l["id"]]
    start = max(l["start"] + LEAD, cursor)
    room = l["end"] - TAIL - start
    dur, speed = len(w) / SR, 1.0
    if dur > room:
        speed = min(dur / room, MAX_SPEED)
        sf.write(tmp / "in.wav", w, SR); run("-i", tmp / "in.wav", "-af", f"atempo={speed:.4f}", tmp / "fast.wav")
        w, _ = sf.read(tmp / "fast.wav", dtype="float32"); dur = len(w) / SR
    a = int(start * SR)
    track[a:a + len(w)] += w[: len(track) - a]
    cursor = start + dur + 0.15
    flag = "  OVERRUN" if start + dur > l["end"] else ""
    print(f"{l['id']} {start:5.2f}-{start + dur:5.2f}  scene {l['start']:.1f}-{l['end']:.1f}  x{speed:.2f}{flag}")
track = track[: int(total * SR)]
track *= 10 ** (-1 / 20) / max(np.abs(track).max(), 1e-6)
sf.write(tmp / "vo.wav", track, SR)

# ---- duck music under voice, mix, loudness-normalise for social (-14 LUFS)
fc = ("[1:a]volume=0.55[m];[2:a]asplit[v][sc];"
      "[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
      "[duck][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
run("-i", vid, "-i", tmp / "music.wav", "-i", tmp / "vo.wav", "-filter_complex", fc,
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", total, out)
print(f"wrote {out}  ({total:.2f}s, end card {card:.2f}s)")
