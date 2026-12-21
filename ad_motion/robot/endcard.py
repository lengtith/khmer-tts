"""Render the contact end card (1080x1920) matching the robot-soccer video style.

python robot/endcard.py  -> robot/endcard_bg.png, robot/endcard_fg.png
"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from contact import PHONE, EMAIL_TECH as EMAIL, PHONE_LABEL_KH  # noqa: E402

D = pathlib.Path(__file__).parent
FONT = str(D.parent / "fonts" / "KantumruyPro.ttf")
W, H = 1080, 1920
ORANGE, GREEN, WHITE, MUTED = (247, 127, 34), (46, 204, 113), (255, 255, 255), (190, 198, 210)
PANEL = (255, 255, 255, 28)


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def center(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


# background: blurred, darkened team shot from the video
bg = Image.open(D / "bg.png").convert("RGB").resize((W, H))
bg = bg.filter(ImageFilter.GaussianBlur(18))
bg = ImageEnhance.Brightness(bg).enhance(0.35)
shade = Image.new("RGB", (W, H), (12, 20, 34))
bg = Image.blend(bg, shade, 0.45)
bg.save(D / "endcard_bg.png")

fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(fg)

# logo on white badge
logo = Image.open(D.parent / "assets" / "seksaa_logo.jpg").convert("RGB").resize((230, 230), Image.LANCZOS)
cx, cy, r = W // 2, 330, 150
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
mask = Image.new("L", (230, 230), 0)
ImageDraw.Draw(mask).ellipse((0, 0, 230, 230), fill=255)
fg.paste(logo, (cx - 115, cy - 115), mask)

center(d, 520, "SEKSAA TECH  •  សិក្សាថិច", font(40, "SemiBold"), MUTED)

# headline
center(d, 620, "ចុះឈ្មោះឥឡូវនេះ!", font(104), ORANGE)
center(d, 790, "Enroll your child today", font(52, "SemiBold"), WHITE)
d.rounded_rectangle((W / 2 - 60, 880, W / 2 + 60, 888), 4, fill=ORANGE)

# age pill
pill = "សិស្សអាយុ ៧–១៥ ឆ្នាំ  |  Ages 7–15"
pf = font(40, "SemiBold")
pw = d.textlength(pill, font=pf) + 80
d.rounded_rectangle(((W - pw) / 2, 935, (W + pw) / 2, 1025), 45, fill=GREEN)
center(d, 950, pill, pf, (10, 40, 25))


def contact(y, tag, value, vsize):
    x0, x1 = 90, W - 90
    d.rounded_rectangle((x0, y, x1, y + 230), 34, fill=PANEL, outline=(255, 255, 255, 60), width=2)
    tf = font(36, "SemiBold")
    tw = d.textlength(tag, font=tf) + 56
    d.rounded_rectangle(((W - tw) / 2, y + 30, (W + tw) / 2, y + 92), 31, fill=ORANGE)
    center(d, y + 36, tag, tf, WHITE)
    center(d, y + 112, value, font(vsize), WHITE)


contact(1110, "ទូរស័ព្ទ / Telegram", PHONE, 84)
contact(1385, "អ៊ីមែល / Email", EMAIL, 70)

center(d, 1690, "សាកសួរព័ត៌មានបន្ថែម  •  Contact us for more info", font(36, "Medium"), MUTED)

fg.save(D / "endcard_fg.png")
Image.alpha_composite(bg.convert("RGBA"), fg).convert("RGB").save(D / "endcard_preview.png")
print("ok")
