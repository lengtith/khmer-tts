"""Render "LLM 01 - Introduction" (Seksaa Tech, 16:9 lesson + 9:16 FB): motion style 1 `clean` in the Seksaa Tech
colours (navy + gold), LDR engine, Dara `explainer` VO (was Maly tutorial).

cd ad_motion && ../.venv/bin/python llm_intro/render_llm.py            -> LLM_01_Introduction_KH.mp4
              VERTICAL=1 ../.venv/bin/python llm_intro/render_llm.py -> LLM_01_Introduction_KH_9x16.mp4
VO: STYLE=tutorial ../.venv/bin/python llm_intro/llm_vo.py
"""
import os, pathlib, sys, types

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D), str(D.parent / "clean"), str(D.parent / "resistor"), str(D.parent / "ldr"), str(D.parent),
                str(D.parent / "margin")]
import render_ldr as R  # noqa: E402
import clean_theme  # noqa: E402
import llm_scenes as scenes  # noqa: E402
import style as S  # noqa: E402

_DIR = pathlib.Path.home() / "Documents/Videos/seksaahub/Video_Tutorials/LLM_01_Introduction"


VOICE = os.environ.get("VOICE", "dara")
_TAG = {"dara": "", "maly": "_Maly", "jukeleang_ref": "_Jukeleang"}.get(VOICE, "_" + VOICE)   # Dara = main file


def out_path(vert):
    return _DIR / (f"LLM_01_Introduction_KH_9x16{_TAG}.mp4" if vert else f"LLM_01_Introduction_KH{_TAG}.mp4")


clean_theme.apply(R)
def overlay(img, i, lt):
    """Corner badge on the finished frame (clean_theme R.OVERLAY hook): fixed, sharp, never doubled. Fades out into
    the end card, which has the big logo."""
    a = 0.9 * (max(0.0, 1 - lt / R.XF) if R.LINES[i]["scene"] == "follow" else 1.0)
    if a > 0:
        scenes.brand_corner(img, a)


R.OVERLAY = overlay
S.background = scenes.background          # Seksaa Tech navy + gold instead of the default clean navy/violet
R.D = D
R.SCENES = scenes.SCENES
R.FOOTAGE = set()
R.vertical = types.SimpleNamespace(SCENES=scenes.SCENES)
R.science = types.SimpleNamespace(OWN_KEYWORDS=scenes.OWN_KEYWORDS)
R.CHAPTER_WHOOSH = {"ai_llm", "next_word", "tokens", "training", "models", "scaling", "daily", "verify", "follow"}
R.VO_DIR = pathlib.Path(os.environ.get("VO_DIR", D.parent / "voices" / VOICE / "llm_intro" / "vo"))


def studio_audio(clips, sr, total, tmp):
    """jukeleang_ref template (CLAUDE.md): lines are already studio-mastered; mix with vo_style.master.studio_mix
    (plain gain to -16 LUFS + one clean limiter). No loudnorm / sidechain compressor (they cracked this voice)."""
    import numpy as np, soundfile as sf
    from vo_style.master import studio_mix
    n = int((total + 1) * sr); vo = np.zeros(n, np.float32)
    for i, ((w, _), st) in enumerate(zip(clips, R.STARTS)):
        if w is None:
            continue
        a = int((st + (R.LEAD if i == 0 else 0.0)) * sr); vo[a:a + len(w)] += w[: max(0, n - a)]
    bus = R.music.bed(n / sr, sr); wh = R.music.whoosh(sr)
    for st, l in zip(R.STARTS, R.LINES):
        if l["scene"] in R.CHAPTER_WHOOSH:
            a = max(0, int((st - 0.5) * sr)); bus[a:a + len(wh)] += wh[: max(0, n - a)] * 0.8
    _, mix = studio_mix(vo, bus, sr, bus_db=-22.0)
    sf.write(tmp / "mix.wav", mix, sr)
    return tmp / "mix.wav"


if VOICE == "jukeleang_ref":
    R.build_audio = studio_audio
R.OUT = pathlib.Path(os.environ.get("OUT", out_path(R.VERTICAL)))
R.OUT.parent.mkdir(parents=True, exist_ok=True)
set_vertical = R.set_vertical
durations = R.durations

if __name__ == "__main__":
    R.main()
