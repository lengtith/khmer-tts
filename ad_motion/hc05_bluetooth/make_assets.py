"""Build assets/hc05_6pin.png from the user's top-down photo (assets/ref/hc05_top_photo.png).

The photo shows a 5-pin header; the common HC-05 (ZS-040) breakout has 6 pins. The header is rebuilt from the
photo's own middle pin segment, stacked 6x (top->bottom: EN, VCC, GND, TXD, RXD, STATE), and a red status LED is
drawn on the carrier. cd ad_motion && ../.venv/bin/python hc05_bluetooth/make_assets.py
"""
import pathlib
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
A = D / "assets"
SEG = (1362, 404, 1672, 497)        # the photo's 3rd pin: housing + pin + white background
TOP, STEP = 222, 80                 # new header: 6 segments of 80 px from y=222
PIN_Y = [round(TOP + STEP * i + STEP * (450 - SEG[1]) / (SEG[3] - SEG[1])) for i in range(6)]
LED = (1155, 665)                   # status LED position on the blue carrier


def main():
    im = Image.open(A / "ref" / "hc05_top_photo.png").convert("RGB")
    seg = im.crop(SEG).resize((SEG[2] - SEG[0], STEP), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((1462, 150, im.width, 760), fill=(255, 255, 255))     # old pins (beyond the board edge)
    for i in range(6):
        im.paste(seg, (SEG[0], TOP + STEP * i))
    x, y = LED
    d.rounded_rectangle((x - 22, y - 12, x + 22, y + 12), 3, fill=(205, 205, 200))
    d.rectangle((x - 12, y - 11, x + 12, y + 11), fill=(190, 40, 40))
    d.rectangle((x - 9, y - 7, x + 9, y - 2), fill=(240, 120, 120))
    im.save(A / "hc05_6pin.png")
    print(A / "hc05_6pin.png", PIN_Y)


if __name__ == "__main__":
    main()
