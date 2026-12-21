# Voice Style Presets + Chained Chunks Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Record Maly voiceovers with a named style. `tutorial` sounds soft and explaining; `ads` sounds serious and sales-like. Each chunk continues from the previous chunk's audio, and drifting chunks are re-recorded automatically. All of this loads automatically in every Claude session in this project.

**Architecture:** A new package `ad_motion/vo_style/` has four modules:
- `styles.py`: presets and keyword → style mapping.
- `check.py`: intonation measurement, flags and score.
- `rerecord.py`: the pure re-record planner.
- `record.py`: the chained VoxCPM2 recorder.

Presets live on disk in `voices/<voice>/styles/<style>/`, made once by `build_presets.py`. `record.py` writes the same per-line wavs as today (`voices/<voice>/<name>/vo/<id>.wav`), so the renderers don't change. The project `CLAUDE.md` and the `khmer-vo` skill make Claude use this automatically.

**Tech Stack:** Python (`../.venv/bin/python`), VoxCPM2 (`reference_wav_path` + `prompt_wav_path`/`prompt_text`), librosa pyin, soundfile, numpy. Tests are plain-assert scripts, as in `diode/test_diode.py`.

**Spec:** `docs/superpowers/specs/2026-12-09-voice-style-presets-design.md`

## Global Constraints
- Each continuous take is ≤ ~400 chars. Reject takes > 15 chars/s (`ldr_vo.take_ok`).
- Keep CANDS candidate picking. Seeds are fixed, so runs are reproducible.
- Output is per-line wavs in `voices/<voice>/<name>/vo/<id>.wav`, written with `ldr_vo.write_lines`.
- No ៖ in voice text.
- Only `maly/tutorial` and `maly/ads` presets exist.
  - `male` and `coach` keep the old `res_vo` path, including `TARGETS` and the `TARGET_*`/`REF_WAV` env vars.
- A style is required for Maly. With no style, fail loudly with a message naming `tutorial|ads`.
- Flag rules: a chunk is flagged when any of these holds:
  - median f0 is more than 6% from the preset f0;
  - its semitone range is below 75% of the preset range;
  - its speed is outside ±12% of the preset cps;
  - max pause > 0.8 s;
  - `take_ok` is false.
- Re-record budget:
  - a flagged chunk gets ≤ 2 rounds;
  - later chunks get 1 CANDS pass each after an earlier chunk changes;
  - total generations ≤ 2× the first pass;
  - a chunk that still fails keeps its best take and is listed in the report.
- Chaining:
  - chunk 0 uses the preset reference only;
  - chunk n>0 uses the reference plus continuation from the final per-line wav and text of the **last line** of chunk n−1.
- Existing videos are not re-recorded.
- This is not a git repo, so there are no commit steps. Run the task's test file instead.

## Review Focus
1. **A chunk with one line, or a previous chunk with one line.** Continuation must still use that line's trimmed wav; `write_lines` has a single-line branch. The test goes in Task 3: `test_continuation_one_line_chunk`.
2. **A preset reference with no transcript (ads).** Chunk 0 must not pass `prompt_text`, and a missing `prompt.txt` must not crash. The test goes in Task 1: `test_ads_preset_has_no_prompt`.
3. **The keyword "ad" inside other words**, such as "add", "made" or "lead". It must not map to `ads`; whole-word match only. The test goes in Task 1.
4. **A take where pyin finds almost no voiced frames** (silence or noise). `intonation` must return zeros and the take must be flagged, not crash. The test goes in Task 2.
5. **The budget runs out while a chunk is still flagged.** The loop must stop, keep the best takes, and report. The test goes in Task 3: `test_plan_stops_at_budget`.

---

### Task 1: Style presets and keyword mapping

**Files:**
- Create: `ad_motion/vo_style/__init__.py` (empty), `ad_motion/vo_style/styles.py`, `ad_motion/vo_style/build_presets.py`
- Create (by running build_presets): `voices/maly/styles/tutorial/{reference.wav,prompt.txt,preset.json}` and `voices/maly/styles/ads/{reference.wav,preset.json}`
- Test: `ad_motion/vo_style/test_vo_style.py`

**Interfaces:**
- Produces:
  - `Preset` (dataclass): `voice:str, style:str, ref:Path, prompt_text:str|None, f0:float, cps:float, rms:float, st_sd:float, st_range:float, max_pause:float`.
  - `load_preset(voice:str, style:str) -> Preset`. Raises `SystemExit` for an unknown style or a missing folder; the message lists the available styles.
  - `style_for(text:str) -> str|None`.
  - `STYLES = ("tutorial", "ads")`.

- [ ] **Step 1: Write the failing tests** in `test_vo_style.py`, using a plain `if __name__ == "__main__"` runner that calls each `test_*` and prints "ok".

```python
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
    assert 190 <= t.f0 <= 206 and 13.0 <= t.cps <= 14.8 and 11 <= t.st_range <= 13.5
    assert t.prompt_text and "៖" not in t.prompt_text

def test_ads_preset_has_no_prompt():
    assert load_preset("maly", "ads").prompt_text is None

def test_unknown_style_fails_loudly():
    try: load_preset("maly", "documentary"); assert False
    except SystemExit as e: assert "tutorial" in str(e) and "ads" in str(e)
```

- [ ] **Step 2: Run them to check they fail.** Run `cd ad_motion && ../.venv/bin/python vo_style/test_vo_style.py`. Expected: ImportError.
- [ ] **Step 3: Implement `styles.py`.**
  - Keywords, matched case-insensitive and whole-word only:
    - `tutorial`: `tutorial, lesson, explainer, explain, kit, មេរៀន`
    - `ads`: `ad, ads, advert, promo, promotion, sale, sales, ផ្សាយពាណិជ្ជកម្ម`
  - Presets are read from `ROOT/voices/<voice>/styles/<style>/preset.json`, plus `prompt.txt` if it exists.
- [ ] **Step 4: Implement `build_presets.py`.** It runs once and needs `check.intonation` from Task 2, so run it after Task 2 Step 4.
  - **tutorial:**
    - Copy `diode/out/ref_chunk5.wav` to `reference.wav`.
    - `prompt.txt` = the Diode `script.json` chunk 5 lines joined with " ".
    - f0, cps, rms and max_pause come from `res_vo.profile`; st_sd and st_range come from `check.intonation`.
  - **ads:**
    - Copy `voices/maly/reference.wav`.
    - f0, rms, st_sd and st_range come from the clip.
    - cps and max_pause are the median over the `voices/maly/iinvited*/vo/*.wav` files whose stem equals an `id` in `iinvited/script.json`, using that line's `vo` text.
    - Fail if fewer than 4 files match.
  - Print both presets.
- [ ] **Step 5: Run `build_presets.py`, then run the tests.** Expected: the presets print and all tests pass with "ok".

### Task 2: Intonation, flags and score

**Files:**
- Create: `ad_motion/vo_style/check.py`
- Test: `ad_motion/vo_style/test_vo_style.py` (append)

**Interfaces:**
- Consumes: `Preset` (Task 1) and `res_vo.profile(w, sr, text) -> dict(f0, cps, rms, max_pause)`.
- Produces:
  - `intonation(w, sr) -> {"st_sd": float, "st_range": float}`. Semitones are relative to the median f0; the range is 5–95%. Return zeros when there are fewer than 20 voiced frames.
  - `measure(w, sr, text) -> dict`: the profile merged with the intonation.
  - `flags(m:dict, p:Preset) -> list[str]`: reasons such as `"f0 +8%"`, `"flat 8.4st<9.2"`, `"cps 15.2"`, `"pause 1.1s"`, `"too fast"`. An empty list means the chunk is OK.
  - `score(m:dict, p:Preset) -> float`: the `res_vo.score` terms against the preset, plus `abs(st_range−p.st_range)/2 + abs(st_sd−p.st_sd)/0.5`.

- [ ] **Step 1: Write the failing tests.** Use synthetic audio at 16 kHz with a sine whose frequency is set per segment.

```python
def _tone(hz_list, sr=16000, seg=0.25):
    import numpy as np
    return np.concatenate([0.3*np.sin(2*np.pi*h*np.arange(int(sr*seg))/sr) for h in hz_list]).astype("float32"), sr

def test_intonation_range():
    w, sr = _tone([200, 400] * 6)            # an octave apart → ~12 st range
    m = intonation(w, sr); assert 10.5 <= m["st_range"] <= 13
    w, sr = _tone([200] * 12); assert intonation(w, sr)["st_range"] < 1

def test_intonation_silence():
    import numpy as np
    assert intonation(np.zeros(16000, "float32"), 16000) == {"st_sd": 0.0, "st_range": 0.0}

def test_flags():
    p = load_preset("maly", "tutorial")
    ok = dict(f0=p.f0, cps=p.cps, rms=p.rms, max_pause=0.5, st_sd=p.st_sd, st_range=p.st_range)
    assert flags(ok, p) == []
    assert any("f0" in f for f in flags({**ok, "f0": p.f0 * 1.07}, p))
    assert any("flat" in f for f in flags({**ok, "st_range": p.st_range * 0.7}, p))
    assert any("cps" in f for f in flags({**ok, "cps": p.cps * 1.13}, p))
    assert any("pause" in f for f in flags({**ok, "max_pause": 0.9}, p))
    assert flags({**ok, "st_range": 0.0, "st_sd": 0.0}, p)          # silent take is flagged
    assert score(ok, p) < score({**ok, "st_range": p.st_range * 0.7}, p)
```

- [ ] **Step 2: Run the tests.** Expected: the new tests fail.
- [ ] **Step 3: Implement `check.py`.** Use pyin with `fmin=70, fmax=450`, as in `res_vo.profile`.
- [ ] **Step 4: Run the tests.** Expected: "ok". Now run Task 1 Step 5.

### Task 3: Chained recorder with automatic re-records

**Files:**
- Create: `ad_motion/vo_style/rerecord.py`, `ad_motion/vo_style/record.py`
- Modify: `ad_motion/resistor/res_vo.py` (`main`). Add `style=None`. For `voice == "maly"`, delegate to `vo_style.record.record(pkg, name, style or os.environ.get("STYLE"))`; that call raises the loud error when the style is missing. The old body stays for other voices. `diode_vo.py`/`led_vo.py` callers stay unchanged and pick the style up from `STYLE`.
- Test: `ad_motion/vo_style/test_vo_style.py` (append)

**Interfaces:**
- Consumes: Tasks 1 and 2, plus `ldr_vo.chunks, take_ok, write_lines`.
- Produces:
  - `continuation_inputs(prev_sub:list[dict], vo_out:Path) -> tuple[Path, str]`: the last line's wav path and its `vo` text.
  - `next_action(flagged:list[bool], rounds:list[int], gens_used:int, gens_first_pass:int, cands:int) -> int|None`: the earliest flagged chunk with `rounds < 2` whose re-record (1 + later chunks) × cands fits in `2*gens_first_pass − gens_used`. Return None otherwise.
  - `record(pkg:Path, name:str, style:str|None, voice:str="maly", seed0:int=1234, cands:int=6) -> list[dict]`: the report rows `{chunk, seed, f0, cps, st_range, flags, rounds}`.
  - CLI: `STYLE=tutorial ../.venv/bin/python <pkg>/<pkg>_vo.py`, or directly `../.venv/bin/python vo_style/record.py <pkg_dir> <name> <style>`.

- [ ] **Step 1: Write the failing tests.**

```python
def test_continuation_last_line(tmp=pathlib.Path("/tmp/vo_style_test")):
    tmp.mkdir(exist_ok=True)
    sub = [{"id": "03", "vo": "ក"}, {"id": "04", "vo": "ខ គ"}]
    assert continuation_inputs(sub, tmp) == (tmp / "04.wav", "ខ គ")

def test_continuation_one_line_chunk(tmp=pathlib.Path("/tmp/vo_style_test")):
    assert continuation_inputs([{"id": "07", "vo": "ឃ"}], tmp) == (tmp / "07.wav", "ឃ")

def test_plan_picks_earliest_flagged():
    assert next_action([False, True, True], [0, 0, 0], 18, 18, 6) == 1
    assert next_action([False, True, False], [0, 2, 0], 18, 18, 6) is None    # rounds used up
    assert next_action([False, False], [0, 0], 12, 12, 6) is None

def test_plan_stops_at_budget():
    # 7 chunks, first pass 42 gens; re-recording chunk 1 costs (1+5)*6=36 → fits once, not twice
    assert next_action([False, True] + [False]*5, [0]*7, 42, 42, 6) == 1
    assert next_action([False, True] + [False]*5, [0, 1] + [0]*5, 78, 42, 6) is None

def test_maly_without_style_fails():
    import res_vo
    try: res_vo.main(voice="maly", style=None); assert False
    except SystemExit as e: assert "tutorial" in str(e)
```

  Make sure `STYLE` is unset when the last test runs.

- [ ] **Step 2: Run the tests.** Expected: the new tests fail.
- [ ] **Step 3: Implement `rerecord.py`** (both pure functions).
- [ ] **Step 4: Implement `record.py`.**
  1. Load the preset first. This is the loud failure before the model loads.
  2. **First pass, in chunk order:**
     - For each chunk, generate `cands` seeds `seed0+ci*100+k`:
       - chunk 0: `reference_wav_path` = `preset.ref` only;
       - chunk n>0: also pass `prompt_wav_path`/`prompt_text` from `continuation_inputs(prev_sub, vo_out)`.
     - Measure each take and pick the lowest `score` among takes with `take_ok`.
     - Write `full.wav` and the lines through `write_lines`, so the next chunk's continuation exists.
  3. **Re-record loop:**
     - While `next_action(...)` returns k: re-record chunk k with fresh seeds (offset `+1000*round`). Keep the new pick only if its score is lower than the current one.
     - Then re-record each later chunk with one CANDS pass, since their continuation changed.
     - Recompute the flags.
  4. **Report:** write `<pkg>/out/vo_report.txt` (one line per chunk: seed, f0, cps, st_range, flags, rounds) and print it.
  5. **`ONLY=k`:** if `ONLY=k` (comma list) is set, keep existing takes of earlier chunks, re-record the listed chunks and every chunk after the first listed one, then run the same re-record loop. This is how the user asks to redo a part.
  6. **End:** exit 0, plus a printed "STILL OFF: chunks [...]" line when any chunk is still flagged.
- [ ] **Step 5: Run the tests.** Expected: "ok".
- [ ] **Step 6: End-to-end smoke test (real model, slow).** Run `cd ad_motion && STYLE=tutorial CANDS=3 ../.venv/bin/python vo_style/record.py diode diode_styletest tutorial`.
  - Expected: `voices/maly/diode_styletest/vo/00.wav … 15.wav` exist, and `diode/out/vo_report.txt` lists 7 chunks.
  - Every chunk's f0 is within 6% of the preset, or is listed under STILL OFF.
  - Compare against the old diode VO by ear for one boundary (chunk 5 → 6).
  - Then delete `voices/maly/diode_styletest`. The real diode VO is not touched.

### Task 4: Auto-load (CLAUDE.md, skill, memory)

**Files:**
- Create: `/Users/sareuon/Projects/khmer-tts/CLAUDE.md` (≤ 40 lines)
- Create: `/Users/sareuon/Projects/khmer-tts/.claude/skills/khmer-vo/SKILL.md`
- Modify: memory `maly-voice-reference.md`. Replace the "How to apply" steps that use REF_WAV/TARGET_* with: record through `vo_style` with a style; manual overrides are only for male/coach.
- Test: `ad_motion/vo_style/test_vo_style.py` (append)

**Interfaces:**
- Consumes: the CLI from Task 3 and `STYLES` from Task 1.

- [ ] **Step 1: Write the failing test.**

```python
def test_autoload_files():
    root = pathlib.Path("/Users/sareuon/Projects/khmer-tts")
    md = (root / "CLAUDE.md").read_text(); sk = (root / ".claude/skills/khmer-vo/SKILL.md").read_text()
    for s in STYLES: assert s in md and s in sk
    assert "vo_style" in md and "khmer-vo" in md and len(md.splitlines()) <= 40
    assert sk.startswith("---") and "name: khmer-vo" in sk and "description:" in sk
    for term in ("រេស៊ីស្តង់", "ចន្លោះទំនេរ", "អិលអ៊ីឌី", "៖", "9:16", "contact.py"): assert term in md
```

- [ ] **Step 2: Run the test.** Expected: it fails because the files are missing.
- [ ] **Step 3: Write CLAUDE.md.** It holds these standing rules:
  - record Maly VO only through `vo_style` with a style;
  - tutorial/lesson/kit explainer → `tutorial` (soft, documentary); ads/promo/sale → `ads` (serious sales); ask when unclear;
  - chunks ≤ 400 chars, no ៖;
  - Khmer terms:
    - resistance = រេស៊ីស្តង់;
    - resistor = រេស៊ីស្ទ័រ;
    - hole = ចន្លោះទំនេរ;
    - photon = ភូតុង;
    - p/n are spoken ភី/អិន;
    - LED is spoken អិលអ៊ីឌី;
  - every video in 16:9 + 9:16;
  - contact info from `ad_motion/contact.py`;
  - venv `../.venv/bin/python` from `ad_motion`;
  - pointers to the skill and the spec.
- [ ] **Step 4: Write the skill.**
  - The frontmatter `description` triggers on: making a video or voiceover, tutorial, lesson, explainer, ads, promo, re-recording a part, or a tone/voice complaint.
  - The body covers:
    - picking the style;
    - the commands, including `ONLY` re-takes through `record.py`;
    - reading `vo_report.txt` and telling the user about STILL OFF chunks before rendering;
    - not using the REF_WAV/TARGET_* path for Maly.
- [ ] **Step 5: Run the full test file.** Expected: "ok".
- [ ] **Step 6: Update the memory file** as listed under Files.
