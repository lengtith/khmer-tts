"""Plain-assert tests for vo_style.   cd ad_motion && ../.venv/bin/python vo_style/test_vo_style.py"""
import os, pathlib, sys
os.environ.setdefault("ASR_CHECK", "0")   # unit tests: no speech-to-text model

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent), str(D.parent / "resistor"), str(D.parent / "ldr")]

from vo_style.styles import STYLES, load_preset, style_for  # noqa: E402


def test_style_for():
    assert style_for("make a tutorial about capacitor") == "tutorial"
    assert style_for("new kit explainer for the transistor") == "tutorial"
    assert style_for("lesson on LDR") == "tutorial"
    assert style_for("make an ads for iInvited") == "ads"
    assert style_for("promo video, sale tone") == "ads"
    assert style_for("add a scene and lead the viewer") is None   # 'ad' only as a whole word
    assert style_for("brand video") is None


def test_presets_load():
    t = load_preset("maly", "tutorial"); a = load_preset("maly", "ads")
    assert t.ref.exists() and a.ref.exists()
    assert 190 <= t.f0 <= 206 and 13.0 <= t.cps <= 14.8 and 11 <= t.st_range <= 13.5, t
    assert t.prompt_text and "៖" not in t.prompt_text


def test_ads_preset_has_its_own_prompt():
    a = load_preset("maly", "ads")
    assert a.prompt_text and a.prompt_wav.name == "prompt.wav" and a.prompt_wav.exists()
    assert a.ref.name == "reference.wav" and 12.5 <= a.cps <= 15


def test_dara_explainer_preset():
    d = load_preset("dara", "explainer")
    assert d.ref.exists() and d.prompt_wav.exists() and d.prompt_wav.name == "prompt.wav"
    assert d.prompt_text and "៖" not in d.prompt_text and "(" not in d.prompt_text   # no design text in the prompt
    assert 90 <= d.f0 <= 120 and 12.5 <= d.cps <= 14.8, d     # deep male, smooth (user pick dara2_404, 2026-12-12)


def test_jukeleang_documentary_preset():
    j = load_preset("jukeleang", "documentary")
    assert j.ref.exists() and j.prompt_wav.name == "prompt.wav" and j.prompt_wav.exists() and j.master
    assert j.prompt_text and "៖" not in j.prompt_text and "(" not in j.prompt_text
    assert 84 <= j.f0 <= 96 and 10.0 <= j.cps <= 11.6, j       # slow + deep (user pick deep_3, 2026-12-15)
    d = load_preset("dara", "explainer")
    assert not d.master and d.cps > j.cps + 2                   # Dara stays the brisk, unmastered explainer


def test_jukeleang_ref_preset_and_clean_gaps():
    import numpy as np, soundfile as sf
    r = load_preset("jukeleang_ref", "documentary")
    assert r.master and r.prompt_wav.exists() and r.st_sd > 4.5          # livelier than the designed Jukeleang
    assert load_preset("jukeleang", "documentary").prompt_wav != r.prompt_wav   # separate voices
    for f in (r.ref, r.prompt_wav):                                     # user: no noise in the anchors
        w, sr = sf.read(f, dtype="float32"); hop = int(.02 * sr)
        e = 20 * np.log10(np.sqrt((w[: len(w) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
        assert np.percentile(e, 5) < np.percentile(e, 90) - 70, f


def test_gate_silences_gaps_keeps_speech():
    import numpy as np
    from vo_style.clean import gate
    sr = 16000; t = np.arange(sr) / sr
    tone = 0.3 * np.sin(2 * np.pi * 150 * t); hiss = 0.0005 * np.random.default_rng(0).standard_normal(sr)
    w = np.concatenate([tone, hiss, tone]).astype("float32")
    y = gate(w, sr)
    assert np.abs(y[int(1.2 * sr):int(1.8 * sr)]).max() < 1e-5            # gap silenced
    assert np.allclose(y[int(.2 * sr):int(.8 * sr)], w[int(.2 * sr):int(.8 * sr)])   # speech untouched


def test_match_pitch_moves_f0_to_target():
    import numpy as np
    from vo_style.check import intonation  # noqa: F401
    from vo_style.record import match_pitch
    import librosa
    sr = 16000; t = np.arange(sr) / sr
    w = (0.3 * np.sin(2 * np.pi * 130 * t)).astype("float32")
    y = match_pitch(w, sr, 116.0, 130.0)
    f0, _, _ = librosa.pyin(y, fmin=70, fmax=300, sr=sr)
    assert abs(np.nanmedian(f0) - 116) < 4, np.nanmedian(f0)
    assert match_pitch(w, sr, 130.0, 130.5) is w                       # tiny offsets left alone
    # pitch shifting is audible (user 2026-12-15: only the unshifted chunk sounded right): jukeleang_ref no longer shifts,
    # it picks takes by Praat f0 instead
    r = load_preset("jukeleang_ref", "documentary")
    assert not r.pitch_match and r.f0_praat and not load_preset("jukeleang", "documentary").f0_praat
    from vo_style.check import praat_f0
    sr = 24000; t = np.arange(sr) / sr
    assert abs(praat_f0(0.3 * np.sin(2 * np.pi * 110 * t), sr) - 110) < 2


def test_master_loudness_and_peaks():
    import numpy as np, pyloudnorm as pyln
    from vo_style.master import master
    sr = 48000
    t = np.arange(sr * 3) / sr
    w = (0.05 * np.sin(2 * np.pi * 110 * t) * (1 + np.sin(2 * np.pi * 2 * t))).astype("float32")
    y = master(w, sr)
    assert len(y) == len(w) and y.dtype == np.float32
    # studio-clean: -20 LUFS by plain gain, peaks <= -3 dBFS, and no clipping/soft-clip (user: "សំលេងបែក")
    assert abs(pyln.Meter(sr).integrated_loudness(y) + 20) < 1.0 and np.abs(y).max() <= 10 ** (-3 / 20) + 1e-4
    loud = master((w * 12).astype("float32"), sr)           # a hot input must come out lower, never bent
    assert np.abs(loud).max() <= 10 ** (-3 / 20) + 1e-4


def test_unknown_style_fails_loudly():
    try:
        load_preset("maly", "documentary"); assert False
    except SystemExit as e:
        assert "tutorial" in str(e) and "ads" in str(e)


def _tone(hz_list, sr=16000, seg=0.25):
    import numpy as np
    return np.concatenate([0.3 * np.sin(2 * np.pi * h * np.arange(int(sr * seg)) / sr) for h in hz_list]).astype("float32"), sr


def test_intonation_range():
    from vo_style.check import intonation
    w, sr = _tone([200, 300] * 6)            # a fifth apart -> ~7 st range (an octave trips pyin's octave tracking)
    m = intonation(w, sr)
    assert 6 <= m["st_range"] <= 8, m
    w, sr = _tone([200] * 12)
    assert intonation(w, sr)["st_range"] < 1


def test_intonation_silence():
    import numpy as np
    from vo_style.check import intonation
    assert intonation(np.zeros(16000, "float32"), 16000) == {"st_sd": 0.0, "st_range": 0.0}


def test_flags():
    from vo_style.check import flags, score
    p = load_preset("maly", "tutorial")
    ok = dict(f0=p.f0, cps=p.cps, rms=p.rms, max_pause=0.5, st_sd=p.st_sd, st_range=p.st_range)
    assert flags(ok, p) == []
    assert any("f0" in f for f in flags({**ok, "f0": p.f0 * 1.07}, p))
    assert any("flat" in f for f in flags({**ok, "st_range": p.st_range * 0.7}, p))
    assert any("cps" in f for f in flags({**ok, "cps": p.cps * 1.13}, p))
    assert any("pause" in f for f in flags({**ok, "max_pause": 0.9}, p))
    assert flags({**ok, "st_range": 0.0, "st_sd": 0.0}, p)          # silent take is flagged
    assert score(ok, p) < score({**ok, "st_range": p.st_range * 0.7}, p)


def test_continuation_uses_golden_clip():
    from vo_style.record import continuation_inputs
    t = load_preset("maly", "tutorial")
    assert continuation_inputs(t) == {"prompt_wav_path": str(t.ref), "prompt_text": t.prompt_text}
    a = load_preset("maly", "ads")
    assert continuation_inputs(a)["prompt_wav_path"].endswith("ads/prompt.wav")


def test_continuation_without_transcript_is_reference_only():
    import dataclasses
    from vo_style.record import continuation_inputs
    p = dataclasses.replace(load_preset("maly", "ads"), prompt_text=None, prompt_wav=None)
    assert continuation_inputs(p) == {}


def test_plan_picks_earliest_flagged():
    from vo_style.rerecord import next_action
    assert next_action([False, True, True], [0, 0, 0], 18, 18, 6) == 1
    assert next_action([False, True, False], [0, 2, 0], 18, 18, 6) is None    # rounds used up
    assert next_action([False, False], [0, 0], 12, 12, 6) is None


def test_plan_stops_at_budget():
    from vo_style.rerecord import next_action
    # 7 chunks, first pass 42 takes; extra takes may not exceed another 42
    assert next_action([False, True] + [False] * 5, [0] * 7, 42, 42, 6) == 1
    assert next_action([False, True] + [False] * 5, [0, 1] + [0] * 5, 80, 42, 6) is None


def test_maly_without_style_fails():
    import os, res_vo
    os.environ.pop("STYLE", None)
    try:
        res_vo.main(voice="maly", style=None); assert False
    except SystemExit as e:
        assert "tutorial" in str(e)


def test_mixed_request_asks():
    assert style_for("make an ad for the LED kit") is None       # both styles named -> ask the user
    assert style_for("explain the promo") is None


def test_too_fast_take_never_overwrites_lines(tmp=pathlib.Path("/tmp/vo_style_commit")):
    import shutil, numpy as np
    from vo_style.record import _Recorder
    shutil.rmtree(tmp, ignore_errors=True); (tmp / "vo").mkdir(parents=True)
    R = _Recorder.__new__(_Recorder)
    R.pkg, R.vo_out, R.sr, R.subs = tmp, tmp / "vo", 16000, [[{"id": "00", "vo": "ក"}]]
    fast = {"wav": np.zeros(1600, np.float32), "m": {"cps": 16.0}}
    assert R.commit(0, fast) is False
    assert not (tmp / "vo" / "00.wav").exists() and (tmp / "out" / "vo_chunk_0" / "rejected.wav").exists()


def test_only_checks_before_model(tmp=pathlib.Path("/tmp/vo_style_only")):
    from vo_style.record import check_only
    (tmp / "out" / "vo_chunk_0").mkdir(parents=True, exist_ok=True)
    (tmp / "out" / "vo_chunk_0" / "full.wav").write_bytes(b"x")
    check_only({1}, 2, tmp)                                      # chunk 0 kept and present: fine
    for only in ({5}, {0}):                                      # out of range / kept chunk 1 missing
        try:
            check_only(only, 2, tmp); assert False, only
        except SystemExit as e:
            assert "ONLY" in str(e) or "chunk" in str(e)


def test_autoload_files():
    root = pathlib.Path("/Users/sareuon/Projects/khmer-tts")
    md = (root / "CLAUDE.md").read_text(); sk = (root / ".claude/skills/khmer-vo/SKILL.md").read_text()
    for s in STYLES:
        assert s in md and s in sk
    assert "vo_style" in md and "khmer-vo" in md and len(md.splitlines()) <= 100
    assert sk.startswith("---") and "name: khmer-vo" in sk and "description:" in sk
    for term in ("រេស៊ីស្តង់", "ចន្លោះទំនេរ", "អិលអ៊ីឌី", "៖", "9:16", "contact.py"):
        assert term in md, term


def test_cut_ending_flag_and_trim_keeps_tail():
    import numpy as np
    from vo_style.check import tail_silence, CUT_END
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "ldr"))
    from ldr_vo import trim
    sr = 16000; t = np.arange(sr) / sr
    tone = (0.3 * np.sin(2 * np.pi * 200 * t)).astype(np.float32)
    decay = (0.3 * np.sin(2 * np.pi * 200 * t[:3200]) * np.linspace(1, 0.004, 3200)).astype(np.float32)
    clean = np.concatenate([np.zeros(4000, np.float32), tone, decay, np.zeros(8000, np.float32)])
    assert tail_silence(clean, sr) > 0.3
    assert tail_silence(np.concatenate([np.zeros(4000, np.float32), tone]), sr) < CUT_END   # stops mid-sound
    tr = trim(clean, sr)
    assert len(tr) >= 4000 // 4000 * 0 + len(tone) + 3200 and abs(tr[-1]) < 1e-3          # soft decay kept, fades to 0


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_") and callable(f):
            f()
    print("ok")


def test_jukeleang_ref_template_locked():
    """User 2026-12-15: 'voice is good now, save it as template'. The golden clip must stay the approved one."""
    import hashlib, json
    from vo_style.styles import style_dir
    d = style_dir("jukeleang_ref", "documentary")
    j = json.loads((d / "preset.json").read_text())
    assert "template" in j and hashlib.sha256((d / "prompt.wav").read_bytes()).hexdigest() == j["golden_sha256"]
    p = load_preset("jukeleang_ref", "documentary")
    assert p.master and p.f0_praat and not p.pitch_match


def test_trim_pauses_and_studio_mix():
    import numpy as np, pyloudnorm as pyln
    from vo_style.master import trim_pauses, studio_mix
    sr = 48000; t = np.arange(sr) / sr
    tone = (0.3 * np.sin(2 * np.pi * 120 * t)).astype("float32")
    w = np.concatenate([tone, np.zeros(sr, "float32"), tone])            # a 1.0 s stall between two words
    y = trim_pauses(w, sr)
    assert abs(len(y) / sr - 2.55) < 0.03                               # stall -> 0.55 s, words kept
    short = np.concatenate([tone, np.zeros(int(sr * 0.5), "float32"), tone])
    assert len(trim_pauses(short, sr)) == len(short)                     # normal pauses untouched
    vo = np.tile(tone * 0.2, 4); vo[1000] = 0.99                         # one spike
    vom, mix = studio_mix(vo, np.zeros(len(vo), "float32") + 1e-3, sr)
    assert abs(pyln.Meter(sr).integrated_loudness(vom) + 16) < 0.5 and np.abs(mix).max() <= 10 ** (-1.5 / 20) + 1e-4


def test_voice_breaks_counts_cracks():
    import numpy as np
    from vo_style.check import voice_breaks
    sr = 24000; t = np.arange(sr * 2) / sr
    smooth = 0.3 * np.sin(2 * np.pi * 110 * t)
    f = np.where((t % 0.5) < 0.25, 110, 185)     # 9-semitone jump 4x per second = cracking (Praat reads an exact octave as one pitch)
    crack = 0.3 * np.sin(2 * np.pi * np.cumsum(f) / sr)
    assert voice_breaks(smooth, sr) < 5 and voice_breaks(crack, sr) > 60
    assert load_preset("jukeleang_ref", "documentary").max_breaks > 0


def test_cut_ending_flag_and_trim_keeps_tail():
    import numpy as np
    from vo_style.check import tail_silence, CUT_END
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "ldr"))
    from ldr_vo import trim
    sr = 16000; t = np.arange(sr) / sr
    tone = (0.3 * np.sin(2 * np.pi * 200 * t)).astype(np.float32)
    decay = (0.3 * np.sin(2 * np.pi * 200 * t[:3200]) * np.linspace(1, 0.004, 3200)).astype(np.float32)
    clean = np.concatenate([np.zeros(4000, np.float32), tone, decay, np.zeros(8000, np.float32)])
    assert tail_silence(clean, sr) > 0.3
    assert tail_silence(np.concatenate([np.zeros(4000, np.float32), tone]), sr) < CUT_END   # stops mid-sound
    tr = trim(clean, sr)
    assert len(tr) >= len(tone) + 3200 and abs(tr[-1]) < 1e-3          # soft decay kept, fades to 0


def test_asr_compare_catches_missing_end_words():
    from vo_style.asr_check import compare, CUT_TAIL
    script = "វាអាចជួយពន្យល់មេរៀន សង្ខេបអត្ថបទ ឬរៀបចំសេចក្តីព្រាងសារមួយឱ្យយើង។"
    assert compare(script, "វា អាច ជួយ ពន្យល់ មេរៀន សង្ខេប អត្ថបទ ឬ រៀបចំ សេចក្តីព្រាង សារ មួយ ឱ្យ យើង")["tail"] >= CUT_TAIL
    assert compare(script, "វា អាច ជួយ ពន្យល់ មេរៀន សង្ឃាប អត្ថបទ ឬ រៀបចំ សេចក្តីព្រៀងសារ មួយ")["tail"] < CUT_TAIL   # real cut
    assert compare("ចំណែក អែល អែល អឹម ជាប្រភេទមួយនៃ អេអាយ។", "ចំណែក llm ជា ប្រភាព មួយ នៃ ai")["tail"] >= CUT_TAIL
    for heard in ("ដូចជា chrome និង firefox", "ដូចជា ខ្រូម និង ហ្វាយអឺហ្វក់"):          # English word in the script
        assert compare("ដូចជា Chrome និង Firefox។", heard)["tail"] >= CUT_TAIL
    assert compare("ដូចជា Chrome និង Firefox។", "ដូចជា chrome")["tail"] < CUT_TAIL


def test_asr_device_prefers_cuda_then_mps():
    from types import SimpleNamespace as NS
    from vo_style.asr_check import pick_device
    fake = lambda cuda, mps: NS(cuda=NS(is_available=lambda: cuda),   # noqa: E731
                                backends=NS(mps=NS(is_available=lambda: mps)))
    assert pick_device(fake(True, False)) == "cuda"
    assert pick_device(fake(False, True)) == "mps"
    assert pick_device(fake(False, False)) == "cpu"


def test_missing_end_words_is_flagged():
    from vo_style.check import flags, score
    p = load_preset("maly", "tutorial")
    m = {"f0": p.f0, "st_range": p.st_range, "st_sd": p.st_sd, "cps": p.cps, "rms": p.rms, "max_pause": 0.3, "tail": 0.2}
    assert not flags(m, p)
    assert any("missing end words" in f for f in flags({**m, "said_end": 0.4}, p))
    assert score({**m, "said_end": 0.4}, p) > score(m, p) + 40


def test_words_check_flags_cut_lines(tmp_path=None):
    """Final gate in the recorder: finished line files are transcribed; a cut line is named in vo_report."""
    import tempfile, numpy as np, soundfile as sf
    import vo_style.record as rec, vo_style.asr_check as A
    d = pathlib.Path(tempfile.mkdtemp())
    for i in ("00", "01"):
        sf.write(d / f"{i}.wav", np.zeros(16000, "float32"), 16000)
    lines = [{"id": "00", "chunk": 0, "vo": "ក ខ គ"}, {"id": "01", "chunk": 1, "vo": "ឃ ង ច"}]
    old, env = A.check, os.environ.get("ASR_CHECK")
    try:
        os.environ["ASR_CHECK"] = "1"
        A.check = lambda w, sr, text, full=False: {"tail": 0.3 if "ច" in text else 1.0, "heard_end": "ឃ ង"}
        out = rec.words_check(d, lines)
        assert any("MISSING WORDS: lines ['01']" in o for o in out) and not any("line 00" in o for o in out)
        os.environ["ASR_CHECK"] = "0"
        assert rec.words_check(d, lines) == ["words check skipped (ASR_CHECK=0)"]
    finally:
        A.check = old
        os.environ["ASR_CHECK"] = env or "0"
