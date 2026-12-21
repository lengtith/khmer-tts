"""Render the SeksaaHub promo.  cd ad_motion && ../.venv/bin/python seksaahub/render_promo.py [out.mp4]
STILLS=1 → seksaahub/out/stills/. VO from voices/maly/seksaahub/vo (override VO_DIR)."""
import os, pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D)); sys.path.insert(0, str(D.parent / "margin"))
import seksaahub_scenes as P  # PROMO_LANG=en → English on-screen text  # applies SeksaaHub branding to shared primitives
import render_margin as R

if __name__ == "__main__":
    R.main(script=pathlib.Path(os.environ.get("PROMO_SCRIPT", D / "script.json")), sc=P,
           vo_dir=os.environ.get("VO_DIR", D.parent / "voices" / "maly" / "seksaahub" / "vo"),
           out=sys.argv[1] if len(sys.argv) > 1 else str(D.parent / "SeksaaHub_Promo_4x5_KH.mp4"),
           stills_dir=D / "out" / "stills")
