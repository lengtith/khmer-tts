"""Render the LDR cinematic lesson.

cd ad_motion && ../.venv/bin/python ldr/render_ldr.py
  STILLS=1   -> ldr/out/stills/<id>_<scene>.png (VO optional)
  PREVIEW=1  -> full render without VO, durations estimated from text (motion check)
  VO_DIR     -> default voices/maly/ldr/vo
  MUSIC      -> optional music file instead of the synthesized bed
  JOBS       -> parallel render workers (default 8)
"""
import json, math, os, pathlib, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from PIL import Image

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent), str(D.parent / "margin")]
import style as S  # noqa: E402
import science, lab, footage, music, vertical  # noqa: E402

VERTICAL = os.environ.get("VERTICAL") == "1"     # 9:16 Facebook version

SCENES = {**science.SCENES, **lab.SCENES, **footage.SCENES}
assert len(SCENES) == len(science.SCENES) + len(lab.SCENES) + len(footage.SCENES), "duplicate scene keys"
FOOTAGE = set(footage.SCENES)
PAD = 0.7           # silence after each VO line (0.45 sounded like lines cutting into each other, user 2026-12-16)
XF = 0.4            # crossfade between scenes
LEAD = 0.5          # first VO line starts this long into the video
_DIR = "/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/1_LDR_Sensor_Video/"
OUT = pathlib.Path(os.environ.get("OUT", _DIR + ("LDR_Sensor_Cinematic_KH_9x16.mp4" if VERTICAL else "LDR_Sensor_Cinematic_KH.mp4")))
VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "ldr" / "vo"))
CHAPTER_WHOOSH = {"title", "what", "dark", "ch3", "code", "endcard"}

LINES, DURS, STARTS = [], [], []


def durations(lines, vo_secs):
    """Scene length = VO (+ lead on the first line) + PAD; footage scenes never shorter than their edit."""
    out = []
    for i, (l, v) in enumerate(zip(lines, vo_secs)):
        if v is None:
            out.append(6.0)
            continue
        d = (LEAD if i == 0 else 0.0) + v + PAD
        if l["scene"] in FOOTAGE:
            d = max(d, footage.seg_length(footage.EDL[l["scene"]]))
        out.append(d)
    return out


def load(lines, durs):
    LINES[:], DURS[:] = lines, durs
    STARTS[:] = list(np.cumsum([0.0] + list(durs[:-1])))


def set_vertical(on):
    S.set_canvas(1080, 1920) if on else S.set_canvas(1920, 1080)
    footage.set_layout("v" if on else "h")


def chip_rows(chips, maxw):
    rows, cur, w = [], [], 0
    for c in chips:
        add = c.width + (30 if cur else 0)
        if cur and w + add > maxw:
            rows.append(cur); cur, w = [], 0
            add = c.width
        cur.append(c); w += add
    if cur:
        rows.append(cur)
    return rows


def _draw(i, lt, dur, t):
    l = LINES[i]
    img = S.background(t)
    vert = S.H > S.W
    scene = vertical.SCENES.get(l["scene"]) if vert and l["scene"] not in FOOTAGE else SCENES[l["scene"]]
    scene(img, lt, dur)
    if l["scene"] not in FOOTAGE and l["scene"] not in science.OWN_KEYWORDS and l["keywords"]:
        chips = [S.keyword(kh, en) for kh, en in l["keywords"]]
        rows = chip_rows(chips, S.W - 80)
        y = (975 if not vert else 1560) - (len(rows) - 1) * 150
        j = 0
        for row in rows:
            x = (S.W - (sum(c.width for c in row) + 30 * (len(row) - 1))) / 2
            for c in row:
                S.put_keyword(img, c, x + c.width / 2, y, lt, delay=0.6 + j * 0.25)
                x += c.width + 30; j += 1
            y += 150
    return img


def render_frame(i, lt, dur, t):
    img = _draw(i, lt, dur, t)
    if i > 0 and lt < XF:
        prev = _draw(i - 1, DURS[i - 1], DURS[i - 1], t)
        k = S.ease(lt / XF)
        img = Image.blend(prev, img, k)
    return img


# ---------------------------------------------------------------- video
def _worker(args):
    f0, f1, path = args
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.W}x{S.H}",
                            "-r", str(S.FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f / S.FPS
        i = max(j for j in range(len(STARTS)) if STARTS[j] <= t + 1e-9)
        lt = t - STARTS[i]
        enc.stdin.write(render_frame(i, lt, DURS[i], t).convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    return path


def _init(lines, durs, vert=False):
    set_vertical(vert)
    load(lines, durs)


# ---------------------------------------------------------------- audio
def split_cues(w, sr, n):
    """Split one VO line into n sentences at its n-1 longest internal pauses (kept in order)."""
    if n <= 1:
        return [w]
    hop = int(0.01 * sr)
    fr = w[: len(w) // hop * hop].reshape(-1, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    quiet = db < db.max() - 35
    runs, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if i > 0 and j < len(quiet):          # internal pauses only
                runs.append((j - i, (i + j) // 2))
            i = j
        else:
            i += 1
    if len(runs) < n - 1:
        raise ValueError(f"only {len(runs)} pauses for {n} cues")
    cuts = sorted(c for _, c in sorted(runs, reverse=True)[: n - 1])
    bounds = [0] + [c * hop for c in cuts] + [len(w)]
    return [w[a:b] for a, b in zip(bounds, bounds[1:])]


def build_audio(clips, sr, total, tmp):
    n = int((total + 1) * sr)
    vo = np.zeros(n, np.float32)
    for i, ((w, _), st) in enumerate(zip(clips, STARTS)):
        if w is None:
            continue
        cues = LINES[i].get("cues")
        if cues:        # each sentence lands when its action happens in the footage
            for c, sg in zip(cues, split_cues(w, sr, len(cues))):
                a = int((st + c) * sr)
                vo[a:a + len(sg)] += sg[: max(0, n - a)]
            continue
        a = int((st + (LEAD if i == 0 else 0.0)) * sr)
        vo[a:a + len(w)] += w[: max(0, n - a)]
    vo /= max(1e-6, np.abs(vo).max()) / 0.9
    if os.environ.get("MUSIC"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.environ["MUSIC"], "-ac", "1", "-ar", str(sr),
                        str(tmp / "m_in.wav")], check=True)
        mus, _ = sf.read(tmp / "m_in.wav", dtype="float32")
        mus = np.resize(mus, n)
    else:
        mus = music.bed(n / sr, sr)
    wh = music.whoosh(sr)
    for st, l in zip(STARTS, LINES):
        if l["scene"] in CHAPTER_WHOOSH:
            a = max(0, int((st - 0.5) * sr))
            mus[a:a + len(wh)] += wh[: max(0, n - a)] * 0.8
    sf.write(tmp / "vo.wav", vo, sr)
    sf.write(tmp / "music.wav", mus * 0.5, sr)
    mix = tmp / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "vo.wav"), "-i", str(tmp / "music.wav"), "-filter_complex",
                    "[1:a]volume=0.35[m];[0:a]asplit=2[v1][v2];"
                    "[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=500[md];"
                    "[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "48000", str(mix)], check=True)
    return mix


def match_level(w):
    rms = np.sqrt((w ** 2).mean()) or 1e-6
    return (w * (0.08 / rms)).astype(np.float32)


def main():
    lines = json.loads((D / "script.json").read_text())
    preview = os.environ.get("PREVIEW") == "1"
    clips, vo_secs = [], []
    for l in lines:
        p = VO_DIR / f"{l['id']}.wav"
        if p.exists() and not preview:
            w, sr = sf.read(p, dtype="float32")
            w = match_level(w.mean(1) if w.ndim > 1 else w)
            clips.append((w, sr)); vo_secs.append(len(w) / sr)
        else:
            clips.append((None, None)); vo_secs.append(len(l["vo"]) / 14.0 if preview else None)
    durs = durations(lines, vo_secs)
    set_vertical(VERTICAL)
    load(lines, durs)
    total = sum(durs)
    print(f"total {total:.1f}s  ({int(total // 60)}:{int(total % 60):02d})", flush=True)

    if os.environ.get("STILLS") == "1":
        out = D / "out" / ("stills_v" if VERTICAL else "stills"); out.mkdir(parents=True, exist_ok=True)
        for i, l in enumerate(lines):
            render_frame(i, durs[i] * 0.7, durs[i], STARTS[i] + durs[i] * 0.7).convert("RGB").save(out / f"{l['id']}_{l['scene']}.png")
        print("stills ->", out)
        return
    if not preview and any(c[0] is None for c in clips):
        raise SystemExit(f"missing VO clips in {VO_DIR} (run ldr/ldr_vo.py after the script is approved)")

    if os.environ.get("AUDIO_ONLY") == "1":      # timeline unchanged: rebuild the mix, re-mux onto the existing video
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mix = build_audio(clips, clips[0][1], total, tmp)
            out2 = OUT.with_name(OUT.stem + ".tmp.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT), "-i", str(mix), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out2)], check=True)
            out2.replace(OUT)
        print("audio re-muxed ->", OUT)
        return

    nframes = int(math.ceil(total * S.FPS))
    jobs = int(os.environ.get("JOBS", 8))
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        step = math.ceil(nframes / jobs)
        parts = [(a, min(a + step, nframes), str(tmp / f"part{k:02d}.mp4")) for k, a in enumerate(range(0, nframes, step))]
        with ProcessPoolExecutor(jobs, initializer=_init, initargs=(lines, durs, VERTICAL)) as ex:
            for p in ex.map(_worker, parts):
                print("done", pathlib.Path(p).name, flush=True)
        (tmp / "list.txt").write_text("".join(f"file '{p[2]}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-c", "copy",
                        str(tmp / "video.mp4")], check=True)
        out = OUT if not preview else D / "out" / ("preview_v.mp4" if VERTICAL else "preview.mp4")
        if preview:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "video.mp4"), "-c", "copy", str(out)], check=True)
        else:
            sr = clips[0][1]
            mix = build_audio(clips, sr, total, tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "video.mp4"), "-i", str(mix), "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
        print("->", out)


if __name__ == "__main__":
    main()
