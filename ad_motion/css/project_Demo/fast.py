"""Faster drawing for the portfolio videos: only the touched part of the frame is blended, the pixels stay the same
(test_part2.py compares both). `apply()` replaces the slow functions in every loaded module that imported them."""
import sys

from PIL import Image, ImageDraw, ImageFilter


def apply():
    import html_scenes as H
    old = {"shape": H.shape, "write": H.write}
    base_paste = H.paste_alpha

    def shape(img, k, draw):
        if k <= 0:
            return
        lay = H.light_layer(img)
        draw(ImageDraw.Draw(lay))
        b = lay.getbbox()
        if b:
            base_paste(img, lay.crop(b), b[:2], H.clamp01(k))

    def write(img, xy, s, f, fill=H.WHITE, k=1.0, anchor="mm", rise=18):
        if k <= 0:
            return
        x, y = xy[0], xy[1] + rise * (1 - k)
        b = ImageDraw.Draw(img).textbbox((x, y), s, font=f, anchor=anchor)
        m = 24
        w, h = int(b[2] - b[0]) + 2 * m, int(b[3] - b[1]) + 2 * m
        ox, oy = int(b[0]) - m, int(b[1]) - m
        lay = Image.new("RGBA", (w, h), tuple(fill[:3]) + (0,))
        ImageDraw.Draw(lay).text((x - ox, y - oy), s, font=f, fill=tuple(fill[:3]) + (255,), anchor=anchor)
        if k < 1:
            lay = lay.filter(ImageFilter.GaussianBlur(7 * (1 - k)))
        c = (max(0, -ox), max(0, -oy), min(w, img.width - ox), min(h, img.height - oy))
        if c[2] > c[0] and c[3] > c[1]:
            base_paste(img, lay.crop(c), (ox + c[0], oy + c[1]), k)
        H.NOTES.append((s, tuple(b), k))

    new = {"shape": shape, "write": write}
    for m in list(sys.modules.values()):
        for n, f in old.items():
            if getattr(m, "__dict__", {}).get(n) is f:
                setattr(m, n, new[n])
    return old, new
