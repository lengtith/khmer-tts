"""Render a 4:5 (1080x1350) motion ad from the source video + Khmer VO.

python render.py <source.mp4> <out.mp4>
Needs vo/<id>.wav from gen_vo.py.
"""
import json, math, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from contact import PHONE, EMAIL, WEBSITE  # noqa: E402

D = pathlib.Path(__file__).parent
SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else str(D / "ad_4x5.mp4")
W, H, FPS = 1080, 1350, 30
SW, SH = 1280, 720
VO_DIR = pathlib.Path(__import__("os").environ.get("VO_DIR", D / "vo"))
FONT = str(D / "fonts" / "KantumruyPro.ttf")
ACCENT = (233, 162, 48)      # Seksaa gold
ACCENT2 = (8, 43, 81)        # Seksaa navy
LOGO = D / "assets" / "seksaa_logo.jpg"
PAD_AFTER = float(__import__("os").environ.get("PAD_AFTER", 0.35))  # 0 for continuous takes

# (cx, cy, crop_h) start -> end, in source pixels. crop_w = crop_h * 0.8
FRAMING = {  # keyed by clip preset name (script.json "clip"[1])
    "t2": ((560, 360, 720), (560, 340, 620)),
    "t32": ((620, 360, 720), (610, 340, 620)),
    "t52": ((640, 360, 720), (625, 320, 570)),
    "t18": ((690, 400, 600), (670, 395, 470)),
    "t26": ((555, 360, 720), (565, 345, 620)),
    "t80": ((730, 360, 720), (700, 320, 430)),
    "t96": ((760, 360, 720), (760, 350, 600)),
    "t58": ((690, 360, 720), (670, 330, 590)),
    "endcard": ((760, 360, 720), (760, 360, 660)),
}


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def ease(t):  # easeInOutSine
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))


def ease_out_back(t, s=1.6):
    t = max(0, min(1, t)) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def wrap(draw, text, f, maxw):
    if "\n" in text:  # manual line breaks win
        return [l for part in text.split("\n") for l in wrap(draw, part.strip(), f, maxw)]
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=f) <= maxw or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def caption_card(text, size=66):
    """Rounded dark card, white Khmer text, yellow accent bar."""
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    f = font(size)
    if "\n" in text:  # shrink so each manual line fits on one row
        while size > 46 and max(tmp.textlength(l.strip(), font=f) for l in text.split("\n")) > 900:
            size -= 2
            f = font(size)
    lines = wrap(tmp, text, f, 900)
    lh = int(size * 1.55)
    tw = max(int(tmp.textlength(l, font=f)) for l in lines)
    cw, ch = tw + 80, lh * len(lines) + 50
    img = Image.new("RGBA", (cw, ch + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 6, cw, ch + 6), radius=28, fill=(8, 30, 58, 220))
    d.rounded_rectangle((0, 6, 12, ch + 6), radius=6, fill=ACCENT + (255,))
    y = 25
    for l in lines:
        lw = d.textlength(l, font=f)
        d.text(((cw - lw) / 2 + 6, y + 6), l, font=f, fill=(255, 255, 255, 255))
        y += lh
    return img


def logo_badge(size):
    """White rounded badge with the Seksaa logo (logo is navy-on-white JPG)."""
    lg = Image.open(LOGO).convert("RGB")
    inner = int(size * 0.84)
    lg = lg.resize((inner, inner), Image.LANCZOS)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.24), fill=255)
    bg = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    bg.paste(lg, ((size - inner) // 2, (size - inner) // 2))
    img.paste(bg, (0, 0), m)
    return img


def pill(text, size=34, fg=(255, 255, 255), bg=ACCENT2 + (235,)):
    f = font(size, "SemiBold")
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(tmp.textlength(text, font=f))
    img = Image.new("RGBA", (tw + 56, int(size * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=img.height // 2, fill=bg)
    d.text((28, size * 0.3), text, font=f, fill=fg)
    return img


def gradient(h, top_alpha, bottom_alpha):
    a = np.linspace(top_alpha, bottom_alpha, h).astype(np.uint8)
    arr = np.zeros((h, W, 4), np.uint8)
    arr[..., 3] = a[:, None]
    return Image.fromarray(arr, "RGBA")


def frames_from(ss, dur):
    cmd = ["ffmpeg", "-v", "quiet", "-ss", str(ss), "-t", str(dur), "-i", SRC,
           "-vf", f"fps={FPS},scale={SW}:{SH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = SW * SH * 3
    last = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        last = Image.frombuffer("RGB", (SW, SH), b)
        yield last
    while last is not None:  # pad if source runs short
        yield last


def crop_frame(img, a, b, t):
    k = ease(t)
    cx, cy, ch = (a[i] + (b[i] - a[i]) * k for i in range(3))
    cw = ch * W / H
    x0 = min(max(cx - cw / 2, 0), SW - cw)
    y0 = min(max(cy - ch / 2, 0), SH - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def paste_alpha(base, over, xy, alpha):
    if alpha <= 0:
        return
    if alpha < 1:
        over = over.copy()
        over.putalpha(over.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(over, (int(xy[0]), int(xy[1])))


def main():
    lines = json.loads((D / "script.json").read_text())
    # --- timeline from VO durations
    t = 0.3
    timeline, audio = [], []
    for ln in lines:
        wav, sr = sf.read(VO_DIR / f"{ln['id']}.wav", dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(1)
        dur = len(wav) / sr + PAD_AFTER
        if ln["clip"][1] == "endcard":
            dur += 1.6  # hold end card
        timeline.append((ln, t, dur))
        audio.append((t, wav, sr))
        t += dur
    total = t
    print(f"total {total:.2f}s")

    # --- mix VO track (original audio is ducked in ffmpeg)
    sr = audio[0][2]
    mix = np.zeros(int((total + 0.5) * sr), np.float32)
    for st, wav, _ in audio:
        i = int(st * sr)
        mix[i:i + len(wav)] += wav
    mix /= max(1e-6, np.abs(mix).max()) / 0.92
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(sr),
                          "-af", "highpass=f=120", "-f", "f32le", "-"], capture_output=True).stdout
    amb = np.frombuffer(raw, np.float32)
    amb = amb / max(1e-6, np.abs(amb).max())
    for si, (ln, st, dur) in enumerate(timeline):
        s0 = 0 if si == 0 else st
        a0 = int(ln["clip"][0] * sr)
        seg = amb[a0:a0 + int((st + dur - s0) * sr)].copy()
        fade = min(len(seg) // 2, int(0.05 * sr))
        if fade:
            seg[:fade] *= np.linspace(0, 1, fade)
            seg[-fade:] *= np.linspace(1, 0, fade)
        i = int(s0 * sr)
        seg = seg[:len(mix) - i]
        mix[i:i + len(seg)] += 0.10 * seg
    vo_path = VO_DIR / "vo_mix.wav"
    sf.write(vo_path, mix, sr)

    # --- static overlays
    top_grad = gradient(260, 170, 0)
    bot_grad = gradient(620, 0, 210)
    tag = pill("CODING  •  AI  •  KIDS")
    badge_small = logo_badge(132)
    tag_kh = pill("រៀនភាសាឌីជីថល", size=32, fg=(20, 16, 40), bg=ACCENT + (240,))
    cards = {ln["id"]: caption_card(ln["caption"]) for ln in lines}

    enc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(vo_path),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-map", "0:v", "-map", "1:a", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", OUT,
    ], stdin=subprocess.PIPE)

    # lead-in frames (black -> first scene) are covered by scene 1 starting at 0
    gframe = 0
    nscenes = len(timeline)
    for si, (ln, st, dur) in enumerate(timeline):
        sid = ln["id"]
        a, b = FRAMING[ln["clip"][1]]
        src_t = ln["clip"][0]
        scene_start = 0 if si == 0 else st
        scene_end = st + dur
        nfr = int(round(scene_end * FPS)) - int(round(scene_start * FPS))
        is_end = ln["clip"][1] == "endcard"
        gen = frames_from(src_t, nfr / FPS + 0.5)
        for fi in range(nfr):
            src = next(gen)
            lt = fi / FPS                        # local time in scene
            gt = scene_start + lt                # global time
            frame = crop_frame(src, a, b, fi / max(1, nfr - 1))
            # punch-in on scene start
            if si > 0 and lt < 0.3:
                s = 1 + 0.07 * (1 - ease(lt / 0.3))
                cw, ch = W / s, H / s
                frame = frame.resize((W, H), Image.BICUBIC,
                                     box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
            if is_end:
                k = ease(lt / 0.6)
                blurred = frame.filter(ImageFilter.GaussianBlur(18 * k))
                dark = Image.new("RGB", (W, H), (6, 30, 58))
                frame = Image.blend(blurred, dark, 0.55 * k)
            frame = frame.convert("RGBA")
            frame.alpha_composite(top_grad, (0, 0))
            if not is_end:
                frame.alpha_composite(bot_grad, (0, H - bot_grad.height))

            if not is_end:
                kb = ease_out_back(gt / 0.7)
                paste_alpha(frame, badge_small, (W - 48 - badge_small.width + (1 - kb) * 300, 44), min(1, gt / 0.4))
            # progress bar
            d = ImageDraw.Draw(frame)
            d.rectangle((0, 0, W, 8), fill=(255, 255, 255, 60))
            d.rectangle((0, 0, int(W * gt / total), 8), fill=ACCENT + (255,))

            # top tags (slide in at start)
            k = ease_out_back(gt / 0.6)
            paste_alpha(frame, tag, (48 - (1 - k) * 300, 50), min(1, gt / 0.4))
            k2 = ease_out_back((gt - 0.25) / 0.6)
            paste_alpha(frame, tag_kh, (48 - (1 - k2) * 400, 50 + tag.height + 14), min(1, max(0, gt - 0.25) / 0.4))

            if not is_end:
                card = cards[sid]
                ct = gt - st  # caption timed to VO start
                k = ease_out_back(ct / 0.45)
                alpha = min(1, max(0, ct) / 0.25)
                out_t = scene_end - gt
                if out_t < 0.18 and si < nscenes - 1:
                    alpha *= out_t / 0.18
                y = H - 330 - card.height / 2 + (1 - k) * 80
                paste_alpha(frame, card, ((W - card.width) / 2, y), alpha)
            else:
                draw_endcard(frame, lt)

            # flash between scenes
            if si > 0 and lt < 0.12:
                fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lt / 0.12))))
                frame.alpha_composite(fl)
            enc.stdin.write(frame.convert("RGB").tobytes())
            gframe += 1
        gen.close()
        print(f"scene {sid}: {nfr} frames", flush=True)
    enc.stdin.close()
    enc.wait()
    print("wrote", OUT)


_END = {}


def draw_endcard(frame, lt):
    if not _END:
        _END["h1"] = font(84)
        _END["h2"] = font(50, "SemiBold")
        _END["btn"] = font(60)
        _END["small"] = font(34, "Medium")
        _END["brand"] = font(64, "Bold")
        _END["contact"] = font(46, "SemiBold")
    d = ImageDraw.Draw(frame)
    cx = W / 2

    def center(text, f, y, fill, a):
        if a <= 0:
            return
        tw = d.textlength(text, font=f)
        layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((cx - tw / 2, y), text, font=f, fill=fill + (int(255 * a),))
        frame.alpha_composite(layer)

    k1 = ease_out_back((lt - 0.2) / 0.5)
    if "logo" not in _END:
        _END["logo"] = logo_badge(300)
    kl = ease_out_back(lt / 0.55)
    lg = _END["logo"]
    if kl > 0:
        sz = max(1, int(lg.width * kl))
        lgs = lg.resize((sz, sz), Image.LANCZOS)
        paste_alpha(frame, lgs, (cx - sz / 2, 250 + (lg.width - sz) / 2), min(1, lt / 0.3))
    center("SEKSAA TECH", _END["brand"], 570, (255, 255, 255), min(1, max(0, lt - 0.15) / 0.3))
    center("មិនត្រឹមតែបង្ហាញលទ្ធផល", _END["h2"], 680 + (1 - k1) * 60, (255, 255, 255), min(1, max(0, lt - 0.2) / 0.3))
    k2 = ease_out_back((lt - 0.45) / 0.5)
    center("តែយល់ដឹងពីមូលដ្ឋាន", _END["h1"], 760 + (1 - k2) * 60, ACCENT, min(1, max(0, lt - 0.45) / 0.3))

    # CTA button with pulse
    k3 = ease_out_back((lt - 0.8) / 0.5)
    if lt > 0.8:
        pulse = 1 + 0.04 * math.sin((lt - 1.3) * 2 * math.pi * 1.2) if lt > 1.3 else k3
        bw, bh = 680 * pulse, 140 * pulse
        by = 930
        btn = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(btn)
        bd.rounded_rectangle((cx - bw / 2, by, cx + bw / 2, by + bh), radius=int(bh / 2), fill=ACCENT + (255,))
        t = "ចុះឈ្មោះឥឡូវនេះ"
        tw = bd.textlength(t, font=_END["btn"])
        bd.text((cx - tw / 2, by + bh / 2 - 48), t, font=_END["btn"], fill=(20, 16, 40, 255))
        frame.alpha_composite(btn)
    center(f"{PHONE}  •  Telegram", _END["contact"], 1110, (255, 255, 255),
           min(1, max(0, lt - 1.1) / 0.4))
    center(EMAIL, _END["small"], 1180, (220, 228, 245),
           min(1, max(0, lt - 1.25) / 0.4))
    center("Coding  •  Computational Thinking  •  AI", _END["small"], 1250, ACCENT,
           min(1, max(0, lt - 1.2) / 0.4))


if __name__ == "__main__":
    main()
