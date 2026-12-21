"""4:5 cover (1080x1350) for the "Why iInvited" partner ad; key content kept inside the centre 1:1 square (y 135..1215).
cd ad_motion && ../.venv/bin/python partner_why/cover.py
"""
import os, pathlib, sys
os.environ.pop("HORIZONTAL", None)
D = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parent / "partner_b2b")]
import render_why as Wy  # noqa: E402
import posters as PO  # noqa: E402
from render_partner import C, R, put, GOLD, CHAMPAGNE, WARM_WHITE, PINK_GLOW, PINK_TXT, URL  # noqa: E402

def cover():
    Wy.P.ensure_clips()
    img = PO.base((1080, 1350))
    img = C.glow_spot(img, 540, 640, 430, (170, 120, 30), 0.5)
    PO.t(img, "FOR PRINT SHOPS", 175, 26, CHAMPAGNE, 0, weight="Regular", tracking=0.3)
    PO.t(img, "ធៀបក្រដាស + ធៀបឌីជីថល", 265, 72, gcol=GOLD)
    put(img, Wy.envelope_card(0.85, 400), 370, 640, 0.8, 1.0, -4)
    put(img, PO.phone_spr(Wy.P.clip_frame("tour", 60), 230), 750, 640)
    PO.t(img, "ងាយៗ ជាមួយ iInvited", 1075, 64, GOLD, 1.2, GOLD)
    PO.t(img, "RSVP  ·  បញ្ជីភ្ញៀវ  ·  ភ្ញៀវរហូតដល់ ១,០០០ នាក់", 1160, 30, CHAMPAGNE, 0.3)
    PO.t(img, URL, 1262, 44, PINK_TXT, 1.2, PINK_GLOW, "SemiBold", tracking=0.02)
    put(img, R.logo(80), 85, 1265)
    return PO.finish(img)

if __name__ == "__main__":
    out = Wy.P.OUT_DIR / "iInvited_Partner_WhyiInvited_cover_1080x1350.png"
    cover().save(out); print(out)
