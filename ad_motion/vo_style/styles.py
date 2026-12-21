"""Voice style presets (voices/<voice>/styles/<style>/) and the user's word -> style mapping."""
import json, pathlib, re
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent
STYLES = ("tutorial", "ads", "explainer", "documentary")   # explainer = Dara, documentary = Jukeleang (designed males)
KEYWORDS = {
    "tutorial": ("tutorial", "tutorials", "lesson", "lessons", "explainer", "explain", "kit", "មេរៀន"),
    "ads": ("ad", "ads", "advert", "promo", "promotion", "sale", "sales", "ផ្សាយពាណិជ្ជកម្ម"),
}


@dataclass
class Preset:
    voice: str
    style: str
    ref: pathlib.Path
    prompt_wav: "pathlib.Path | None"     # golden clip every chunk continues from (None = reference only)
    prompt_text: "str | None"
    f0: float
    cps: float
    rms: float
    st_sd: float
    st_range: float
    max_pause: float
    master: bool = False                  # vo_style.master.master() on the written lines
    pitch_match: bool = False             # shift each take to the golden clip's f0 (max +-2 st) - audible: avoid
    f0_praat: bool = False                # measure f0 with Praat instead of pyin (wide-intonation voices)
    max_breaks: float = 0.0               # voice cracks/min allowed (0 = not checked; needs f0_praat)


def style_for(text):
    """The style a request asks for, or None when it names neither or both (then ask the user)."""
    words = set(re.findall(r"\w+", text.lower()))
    hits = [s for s, kws in KEYWORDS.items() if any((k in words) if k.isascii() else (k in text) for k in kws)]
    return hits[0] if len(hits) == 1 else None


def style_dir(voice, style):
    return ROOT / "voices" / voice / "styles" / style


def load_preset(voice, style):
    d = style_dir(voice, style) if style in STYLES else None
    if d is None or not (d / "preset.json").exists():
        have = sorted(p.name for p in (ROOT / "voices" / voice / "styles").glob("*") if (p / "preset.json").exists())
        raise SystemExit(f"no voice style {style!r} for {voice}: choose one of {' | '.join(STYLES)} "
                         f"(built: {', '.join(have) or 'none - run vo_style/build_presets.py'})")
    p = json.loads((d / "preset.json").read_text())
    prompt = (d / "prompt.txt").read_text().strip() if (d / "prompt.txt").exists() else None
    pwav = d / "prompt.wav" if (d / "prompt.wav").exists() else d / "reference.wav"
    return Preset(voice=voice, style=style, ref=d / "reference.wav", prompt_wav=pwav if prompt else None,
                  prompt_text=prompt or None,
                  master=bool(p.get("master", False)), pitch_match=bool(p.get("pitch_match", False)),
                  f0_praat=bool(p.get("f0_praat", False)), max_breaks=float(p.get("max_breaks", 0.0)),
                  **{k: float(p[k]) for k in ("f0", "cps", "rms", "st_sd", "st_range", "max_pause")})
