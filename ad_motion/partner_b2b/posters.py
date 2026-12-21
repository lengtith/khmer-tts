"""Partner campaign posters (cinematic look): A, B, C and the D success-story TEMPLATE, at 1080x1350 (FB feed) and
1080x1920 (story / Telegram).   cd ad_motion && ../.venv/bin/python partner_b2b/posters.py
Output: ~/Documents/Videos/iInvited/partner-b2b/posters/iInvited_Partner_<X>_<size>.png
"""
import pathlib, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import render_partner as P  # noqa: E402
from render_partner import C, R, title, put, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW, PINK_TXT, URL, contact  # noqa: E402

OUT = P.OUT_DIR / "posters"


def t(img, txt, y, size, col=WARM_WHITE, glow=0.9, gcol=PINK_GLOW, weight="Bold", x=None, tracking=0.0):
    put(img, title(txt, size, col, weight, tracking, glow, gcol), x or img.width / 2, y)


def chips(img, items, y, size=34):
    sprs = []
    for s in items:
        tx = title(s, size, WARM_WHITE, "SemiBold")
        w, h = tx.width - int(size * 0.8), int(size * 1.9)
        b = Image.new("RGBA", (w + 40, h), (0, 0, 0, 0))
        ImageDraw.Draw(b).rounded_rectangle((0, 0, w + 39, h - 1), h // 2, fill=(60, 25, 45, 230), outline=GOLD + (200,), width=2)
        b.alpha_composite(tx, ((b.width - tx.width) // 2, (h - tx.height) // 2)); sprs.append(b)
    gap = 18; total = sum(s.width for s in sprs) + gap * (len(sprs) - 1)
    rows = [sprs] if total < img.width - 80 else [sprs[: (len(sprs) + 1) // 2], sprs[(len(sprs) + 1) // 2:]]
    for r, row in enumerate(rows):
        x = (img.width - (sum(s.width for s in row) + gap * (len(row) - 1))) / 2
        for s in row: put(img, s, x + s.width / 2, y + r * (s.height + 14)); x += s.width + gap


def cta(img, y):
    t(img, "ចុះឈ្មោះជាដៃគូ ឥតគិតថ្លៃ", y, 54)
    t(img, URL, y + 80, 58, PINK_TXT, 1.4, PINK_GLOW, "SemiBold", tracking=0.02)
    t(img, f"{contact.PHONE_LABEL.upper()}  {contact.PHONE}", y + 150, 24, CHAMPAGNE, 0, weight="Regular", tracking=0.25)
    put(img, R.logo(90), 90, img.height - 90)


def phone_spr(frame, w): return C.with_reflection(C.phone(frame, w, 0.55), 8, 0.2, 0.16)


def base(size):
    img = C.background(size, 3.0)
    return C.light_leak(img, 4.0, 9.0, (255, 120, 60), 0.25)


def finish(img): return Image.fromarray(C.finish(img.convert("RGB"), 0, letterbox=False))


def poster(piece, size):
    W, H = size; tall = H > 1500; img = base(size)
    top = 120 if tall else 90
    if piece == "A":
        t(img, "FOR PRINT SHOPS", top, 26, CHAMPAGNE, 0, weight="Regular", tracking=0.3)
        t(img, "លក់ធៀបការវីដេអូ", top + 110, 86 if tall else 78, gcol=GOLD)
        t(img, "ក្នុងតម្លៃរបស់អ្នក", top + 220, 86 if tall else 78, GOLD, 1.2, GOLD)
        cy = 860 if tall else 690
        img = C.glow_spot(img, W / 2, cy, 420, (170, 30, 90), 0.5)
        fr = P.clip_frame("p1", 40); fr = fr.crop((0, int(fr.height * 0.25), fr.width, int(fr.height * 0.98)))
        win, bar = P.browser_chrome(820, int(820 * fr.height / fr.width)); win = win.copy()
        win.paste(fr.resize((820, int(820 * fr.height / fr.width)), Image.LANCZOS), (8, bar + 8))
        put(img, win, W / 2 - 60, cy - (20 if tall else 40), 1.0, 1.0, -2)
        put(img, phone_spr(P.clip_frame("tour", 60), 250 if tall else 210), W - 230, cy + (130 if tall else 90))
        y = 1330 if tall else 990
        chips(img, ["ទិញក្នុងតម្លៃដៃគូ", "តម្លៃលក់ អ្នកសម្រេច", "ប្រាក់ចំណេញជារបស់អ្នក"], y, 30)
        if tall: chips(img, ["មិនបាច់ស្តុកក្រដាស", "មិនបាច់ទឹកថ្នាំ", "តន្ត្រី · ផែនទី · RSVP"], y + 150, 26)
        cta(img, H - (300 if tall else 230) + (0 if tall else 20))
    elif piece == "B":
        t(img, "PAPER  +  VIDEO", top, 26, CHAMPAGNE, 0, weight="Regular", tracking=0.3)
        t(img, "មួយការ លក់បានពីរដង", top + 120, 88 if tall else 80, gcol=GOLD)
        t(img, "ធៀបការក្រដាស ដូចសព្វដង + កូដ QR → ធៀបការវីដេអូ", top + 220, 34, CHAMPAGNE, 0.3)
        cy = 900 if tall else 700
        img = C.glow_spot(img, W / 2, cy, 440, (170, 120, 30), 0.45)
        card, _, _ = P.paper_card(440 if tall else 360)
        put(img, card, W / 2 - 190, cy, 1.0, 1.0, -6)
        put(img, phone_spr(P.clip_frame("intro", 75), 300 if tall else 240), W / 2 + 230, cy - 10)
        chips(img, ["ធៀបក្រដាស", "+ QR", "ធៀបវីដេអូ", "តន្ត្រី · ផែនទី · RSVP"], 1400 if tall else 1060, 30)
        cta(img, H - (300 if tall else 230) + (0 if tall else 20))
    elif piece == "C":
        t(img, "DESIGNED BY YOUR SHOP", top, 26, CHAMPAGNE, 0, weight="Regular", tracking=0.3)
        t(img, "ឈ្មោះហាងអ្នក", top + 110, 88 if tall else 80, gcol=GOLD)
        t(img, "លើទូរស័ព្ទភ្ញៀវរាប់រយនាក់", top + 220, 66 if tall else 58, GOLD, 1.0, GOLD)
        cy = 900 if tall else 670
        mini = C.phone(P.designed_by_page(160), 90)
        for r in range(5 if tall else 3):
            for q in range(7):
                put(img, mini, W / 2 + (q - 3) * 140, cy - (2 if tall else 1) * 230 + r * 230, 1.0, 0.28)
        img = C.glow_spot(img, W / 2, cy, 380, (170, 120, 30), 0.55)
        put(img, phone_spr(P.designed_by_page(620), 330 if tall else 270), W / 2, cy + 40)
        t(img, "«Designed by [ឈ្មោះហាង]» នៅទំព័រចុងក្រោយ", 1430 if tall else 1035, 32, CHAMPAGNE, 0.4)
        cta(img, H - (300 if tall else 230) + (0 if tall else 20))
    else:   # D: success-story TEMPLATE (placeholders only: no real shop until the owner asks them)
        t(img, "PARTNER STORY  ·  TEMPLATE", top, 26, CHAMPAGNE, 0, weight="Regular", tracking=0.3)
        cy = 640 if tall else 420; g = 1.0 if tall else 0.88
        ph = Image.new("RGBA", (520, 380), (70, 40, 55, 255)); d = ImageDraw.Draw(ph)
        d.rounded_rectangle((0, 0, 519, 379), 24, outline=GOLD + (255,), width=3)
        lab = title("[ រូបថតហាង · ដោយមានការយល់ព្រម ]", 28, CHAMPAGNE, "SemiBold"); ph.alpha_composite(lab, ((520 - lab.width) // 2, 170))
        put(img, ph, W / 2, cy)
        t(img, "«[ពាក្យសម្ដីរបស់ម្ចាស់ហាង]»", cy + 300 * g, 58, WARM_WHITE, 0.8)
        t(img, "[ឈ្មោះហាង] · [ខេត្ត]", cy + 390 * g, 34, CHAMPAGNE, 0.3, weight="SemiBold")
        t(img, "[ចំនួន] ការ ក្នុង [ចំនួន] ខែ", cy + 500 * g, 70, GOLD, 1.2, GOLD)
        t(img, "ហាងរបស់អ្នក ក៏អាចធ្វើបានដែរ", cy + 600 * g, 40, WARM_WHITE, 0.4)
        cta(img, H - (300 if tall else 230) + (0 if tall else 20))
    return finish(img)


def main():
    P.ensure_clips(); OUT.mkdir(parents=True, exist_ok=True)
    for piece in "ABCD":
        for size in ((1080, 1350), (1080, 1920)):
            p = OUT / f"iInvited_Partner_{piece}_{size[0]}x{size[1]}.png"
            poster(piece, size).save(p); print(p)


if __name__ == "__main__":
    main()
