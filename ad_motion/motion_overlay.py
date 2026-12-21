"""Add motion graphics to a finished 9:16 Seksaa video (keeps original footage + audio).

.venv/bin/python ad_motion/motion_overlay.py <in.mp4> <out.mp4> [9x16|4x5]
(4x5 centre-crops the 9:16 source to 1080x1350 for the Facebook feed.)

Adds: punch-zoom on scene cuts + slow push-in, kinetic hook headline, topic tags,
age badge, CTA bar, and a 2.5s branded end card. Timings in TIMELINE below.
"""
import math, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from contact import PHONE, EMAIL, WEBSITE  # noqa: E402

D = pathlib.Path(__file__).parent
SRC, OUT = sys.argv[1], sys.argv[2]
FMT = sys.argv[3] if len(sys.argv) > 3 else "9x16"
W, H, FPS = 1080, (1350 if FMT == "4x5" else 1920), 30
# y positions per format (top-left of each element incl. its 36px shadow pad)
L = {
    "9x16": dict(hook1=1080, hook2=1220, tag=1160, age=(W - 360, 230), future=1220, cta=1354,
                 e_logo=250, e_logo_sz=300, e_name=700, e_kh=790, e_head=870, e_chips=1000,
                 e_badge=1110, e_badge_sz=230, e_cta=1470),
    "4x5": dict(hook1=740, hook2=870, tag=820, age=(W - 360, 30), future=880, cta=1124,
                e_logo=50, e_logo_sz=230, e_name=390, e_kh=470, e_head=530, e_chips=650,
                e_badge=740, e_badge_sz=200, e_cta=1090),
}[FMT]
FONT = str(D / "fonts" / "KantumruyPro.ttf")
LOGO = D / "assets" / "seksaa_logo.jpg"
GOLD, NAVY, WHITE = (233, 162, 48), (8, 43, 81), (255, 255, 255)
END_DUR = 2.5

# scene cuts in the source (from ffmpeg scene detection), used for punch zooms
CUTS = [1.77, 3.5, 5.2, 6.73, 8.53, 11.5, 14.07, 17.3, 18.87, 19.93, 22.6,
        23.83, 26.4, 27.57, 29.57]


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def clamp(t):
    return max(0.0, min(1.0, t))


def ease_out(t):
    return 1 - (1 - clamp(t)) ** 3


def ease_out_back(t, s=1.7):
    t = clamp(t) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def shadow(img, blur=18, off=(0, 10), alpha=110):
    """Return img with a soft drop shadow (canvas padded)."""
    pad = blur * 2
    cv = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255))
    sh.putalpha(a)
    cv.alpha_composite(sh, (pad + off[0], pad + off[1]))
    cv = cv.filter(ImageFilter.GaussianBlur(blur))
    cv.alpha_composite(img, (pad, pad))
    return cv


def pill(text, size, fg, bg, padx=36, pady=18, radius=None, weight="Bold"):
    f = font(size, weight)
    l, t, r, b = f.getbbox(text)
    w, h = r - l + padx * 2, b - t + pady * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius or h // 2, fill=bg + (255,))
    d.text((padx - l, pady - t), text, font=f, fill=fg)
    return shadow(img)


def tag(title, sub):
    """Gold title pill stacked over a navy Khmer subtitle pill, left aligned."""
    a = pill(title, 78, NAVY, GOLD, padx=40, pady=16, radius=22)
    b = pill(sub, 46, WHITE, NAVY, padx=30, pady=16, radius=18)
    img = Image.new("RGBA", (max(a.width, b.width + 30), a.height + b.height - 70), (0, 0, 0, 0))
    img.alpha_composite(b, (30, a.height - 70))
    img.alpha_composite(a, (0, 0))
    return img


def age_badge(d=280):
    img = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    dr.ellipse((0, 0, d - 1, d - 1), fill=WHITE + (255,))
    dr.ellipse((9, 9, d - 10, d - 10), fill=GOLD + (255,))
    for txt, sz, y in (("សម្រាប់អាយុ", 34, 0.27), ("៧-១៥", 86, 0.52), ("ឆ្នាំ", 38, 0.78)):
        f = font(sz)
        dr.text((d / 2, d * y), txt, font=f, fill=NAVY, anchor="mm")
    return shadow(img)


def logo_badge(size):
    lg = Image.open(LOGO).convert("RGB").resize((int(size * 1.18),) * 2, Image.LANCZOS)
    off = (lg.width - size) // 2
    lg = lg.crop((off, off, off + size, off + size)).convert("RGBA")
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), size // 4, fill=255)
    lg.putalpha(m)
    return lg


def cta_bar():
    w, h = W - 112, 150
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=WHITE + (255,))
    btn = pill("ចុះឈ្មោះឥឡូវនេះ", 44, NAVY, GOLD, padx=30, pady=14, radius=18)
    img.alpha_composite(btn, (24 - 36, (h - btn.height) // 2))
    d.text((w - 34, 52), PHONE + "  •  Telegram", font=font(46), fill=NAVY, anchor="rm")
    d.text((w - 34, 106), EMAIL, font=font(32, "Medium"), fill=NAVY, anchor="rm")
    return shadow(img)


# ---------- timeline of overlay elements ----------
# (start, end, image, (x, y) top-left of final position, anim)
# anim: "pop" (scale bounce), "left" (slide from left), "up" (slide from below), "spin"
hook1 = pill("ឈប់ឱ្យកូនគ្រាន់តែលេងហ្គេម", 64, WHITE, NAVY, radius=26)
hook2 = pill("ឱ្យគេរៀន បង្កើត វិញ!", 84, NAVY, GOLD, radius=30)
TIMELINE = [
    (0.15, 3.35, hook1, ((W - hook1.width) // 2, L["hook1"]), "pop"),
    (0.85, 3.35, hook2, ((W - hook2.width) // 2, L["hook2"]), "pop"),
    (3.6, 8.4, tag("CODING", "រៀនសរសេរកូដ តាំងពីតូច"), (40, L["tag"]), "left"),
    (8.65, 14.0, age_badge(), L["age"], "spin"),
    (14.15, 18.75, tag("AI", "ស្គាល់បច្ចេកវិទ្យាអនាគត"), (40, L["tag"]), "left"),
    (19.0, 27.45, tag("ROBOTICS", "បង្កើត និងបញ្ជារ៉ូបូតដោយខ្លួនឯង"), (40, L["tag"]), "left"),
    (27.6, 29.5, pill("ត្រៀមខ្លួនសម្រាប់អនាគត", 58, NAVY, GOLD, radius=24), None, "pop"),
    (29.75, 99, cta_bar(), (56 - 36, L["cta"]), "up"),
]
# centre the "future" pill
s, e, im, _, an = TIMELINE[6]
TIMELINE[6] = (s, e, im, ((W - im.width) // 2, L["future"]), an)


def place(frame, img, pos, t, s, e, anim):
    dt_in, dt_out = t - s, e - t
    if dt_in < 0 or dt_out < 0:
        return
    fade = clamp(dt_out / 0.25)  # exit: fade + drop
    x, y = pos
    y += int((1 - fade) * 40)
    im = img
    if anim == "pop":
        k = max(0.01, ease_out_back(dt_in / 0.45))
        if k != 1:
            im = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BILINEAR)
            x += (img.width - im.width) // 2
            y += (img.height - im.height) // 2
        a_in = clamp(dt_in / 0.15)
    elif anim == "left":
        x = int(x - (1 - ease_out(dt_in / 0.45)) * (img.width + 80))
        a_in = 1
    elif anim == "up":
        y = int(y + (1 - ease_out(dt_in / 0.5)) * 260)
        a_in = clamp(dt_in / 0.3)
    elif anim == "spin":
        k = max(0.01, ease_out_back(dt_in / 0.6))
        ang = (1 - ease_out(dt_in / 0.6)) * 200 - 8 + math.sin(t * 2.2) * 4  # settle, then wobble
        im = img.resize((max(1, int(img.width * k)),) * 2, Image.BILINEAR).rotate(ang, Image.BICUBIC)
        x += (img.width - im.width) // 2
        y += (img.height - im.height) // 2
        a_in = clamp(dt_in / 0.2)
    a = a_in * fade
    if a <= 0:
        return
    if a < 1:
        im = im.copy()
        im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    frame.alpha_composite(im, (int(x), int(y)))


def zoom_for(t):
    """Punch-in on each cut (1.07 -> 1.0) plus slow push-in within the shot."""
    prev = max([c for c in [0.0] + CUTS if c <= t])
    since = t - prev
    punch = 0.07 * (1 - ease_out(since / 0.4))
    push = 0.012 * since
    return 1 + punch + min(push, 0.05)


def zoomed(arr, z):
    if z <= 1.0005:
        return Image.fromarray(arr)
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) / 2
    return Image.fromarray(arr).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def end_card(last, n):
    """Branded end card over a blurred, darkened last frame."""
    bg = last.filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), NAVY + (205,)))
    logo = shadow(logo_badge(L["e_logo_sz"]))
    name = font(84)
    head1 = pill("ផ្តល់ឱកាសឱ្យកូនៗ រៀន Technology", 52, NAVY, GOLD, radius=24)
    chips = pill("Coding  •  Robotics  •  AI", 46, WHITE, NAVY, radius=22)
    badge = age_badge(L["e_badge_sz"])
    cta = cta_bar()
    frames = []
    for i in range(n):
        t = i / FPS
        f = bg.copy()
        place(f, logo, ((W - logo.width) // 2, L["e_logo"]), t, 0.0, 99, "pop")
        if t > 0.25:
            d = ImageDraw.Draw(f)
            a = int(255 * clamp((t - 0.25) / 0.3))
            d.text((W / 2, L["e_name"]), "SEKSAA TECH", font=name, fill=(255, 255, 255, a), anchor="mm")
            d.text((W / 2, L["e_kh"]), "សិក្សាថិច", font=font(56), fill=GOLD + (a,), anchor="mm")
        place(f, head1, ((W - head1.width) // 2, L["e_head"]), t, 0.45, 99, "pop")
        place(f, chips, ((W - chips.width) // 2, L["e_chips"]), t, 0.65, 99, "pop")
        place(f, badge, ((W - badge.width) // 2, L["e_badge"]), t, 0.85, 99, "spin")
        place(f, cta, (20, L["e_cta"]), t, 1.0, 99, "up")
        frames.append(f.convert("RGB"))
    return frames


def main():
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC]))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:-2,crop={W}:{H},fps={FPS}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    total = dur + END_DUR
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", SRC, "-map", "0:v", "-map", "1:a?",
         "-af", f"apad,afade=t=out:st={dur - 0.3}:d={END_DUR + 0.3}", "-t", f"{total:.3f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    size = W * H * 3
    i, last = 0, None
    # 4:5 crop cuts off the source's corner watermark, so add our own logo badge
    corner = shadow(logo_badge(110), blur=10, off=(0, 5)) if FMT == "4x5" else None
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        t = i / FPS
        arr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        fr = zoomed(arr, zoom_for(t)).convert("RGBA")
        for s, e, img, pos, anim in TIMELINE:
            place(fr, img, pos, t, s, min(e, dur), anim)
        if corner is not None:
            place(fr, corner, (40 - 20, 40 - 20), t, 0.0, dur, "pop")
        out = fr.convert("RGB")
        enc.stdin.write(out.tobytes())
        last = Image.fromarray(arr)
        i += 1
        if i % 150 == 0:
            print(f"{t:.1f}s", flush=True)
    for f in end_card(last, int(END_DUR * FPS)):
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    enc.wait()
    print("done", OUT)


if __name__ == "__main__":
    main()
