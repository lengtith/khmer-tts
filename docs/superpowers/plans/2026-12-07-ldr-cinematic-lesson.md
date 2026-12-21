# LDR Cinematic Lesson Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Re-make the Seksaa LDR Sensor lesson as a 16:9 cinematic science video with a Khmer Maly VO, our own animations, and a re-edited, readable Tinkercad walkthrough.

**Architecture:** A new `ad_motion/ldr/` package in the existing PIL-frames → ffmpeg style. Each script line names a scene. Each scene is `fn(img, lt, dur)` drawing onto a 1920×1080 RGBA frame. Footage scenes read pre-extracted frames of the source recording and crop and zoom them from an edit list (EDL). The renderer times each scene to its VO clip, crossfades between scenes, and mixes VO, a synthesized music bed and whooshes.

**Tech Stack:** Python (`../.venv/bin/python`), Pillow with RAQM, numpy, soundfile, VoxCPM2 (already set up), ffmpeg. No cv2, Blender or Manim.

**Spec:** `docs/superpowers/specs/2026-12-07-ldr-cinematic-lesson-design.md`

## Global Constraints
- Output 1920×1080, 30 fps, H.264 + AAC. Final file: `/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/1_LDR_Sensor_Video/LDR_Sensor_Cinematic_KH.mp4`.
- Source footage: `/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/1_LDR_Sensor_Video/lastest_LDR_Sensor.mp4` (2560×1440). Nothing from source 0:00–2:20 appears in the output. The borrowed clip (1:00–1:40) and the slides are replaced.
- Brand: navy `#082B51` (8,43,81), gold `#E9A230` (233,162,48), logo `ad_motion/assets/seksaa_logo.jpg` on a white badge, Khmer brand name សិក្សាថិច, font `ad_motion/fonts/KantumruyPro.ttf`.
- Contact on the end card comes from `ad_motion/contact.py` (`PHONE`, `EMAIL`, `VO_KH`). Never hard-code it.
- On-screen text is **key words and labels only**, with no full subtitles.
- VO: Maly clone (`voices/maly/reference.wav`). Generate in one take, or in chapter chunks if needed, with the same reference and seed. **Never per line.** Write numbers in words; no digits in `vo`.
- **Gate:** no VO generation until the user approves `ldr/script.json`.
- Code shown (exactly): `on start: show icon` / `forever: if read analog pin P0 ≥ 200 then digital write pin P1 to HIGH else digital write pin P1 to LOW`.
- Circuit behaves like a night light (LED on in dark). Narration must match.
- Not a git repo: no commit steps. Tests are plain-assert scripts that print `ok` (project convention). Run: `cd ad_motion && ../.venv/bin/python ldr/test_ldr.py`.

## Review Focus
1. Gold ring or zoom lands off the actual click target: a student copies the wrong hole. Test: every ring point lies inside the crop window at its time; still-frame review in Task 3.
2. Pins and holes unreadable during a freeze-hold. Test: crop zoom ≥ 1.8 at every ring time (Task 3).
3. One-take VO silently skips words. Test: reject any chunk faster than `MAX_CPS = 19.0` chars/s and retry with the next seed (Task 7).
4. VO longer than the footage edit, so the footage cuts off or the timing drifts. Test: footage scene duration = max(VO + pad, edited length), with a freeze on the last frame (Task 6).
5. Khmer key-word chips clip or overflow. Test: every chip ≤ 900 px wide and every glyph renders, so the chip width is > 0 for Khmer-only text (Task 1).

---

### Task 1: Style primitives (16:9 brand kit)

**Files:**
- Create: `ad_motion/ldr/__init__.py` (empty), `ad_motion/ldr/style.py`, `ad_motion/ldr/test_ldr.py`

**Interfaces:**
- Produces (in `style.py`): `W, H, FPS = 1920, 1080, 30`; colours `NAVY, GOLD, INK=(4,18,38), ELECTRON=(90,170,255), WHITE`; re-exports `font, ease, ease_out, ease_out_back, clamp01, paste_alpha, draw_text, text_w` from `margin/scenes.py`; and
  - `background(t: float) -> Image` (RGBA W×H): INK→NAVY radial gradient, slow drifting dust particles that depend only on `t`
  - `keyword(kh: str, en: str | None = None) -> Image`: gold-edged chip, Khmer over a smaller English label
  - `chapter_card(img, num: str, kh: str, en: str, lt: float) -> None`: roman numeral, gold light sweep
  - `step_card(img, n: int, total: int, kh: str, lt: float) -> None`: top-left `ជំហាន {n} / {total}` plus label
  - `gold_ring(img, xy: tuple[float, float], lt: float, r: int = 46) -> None`: pulsing ring with an outer glow
  - `logo_badge(h: int) -> Image`, `vignette(img) -> None`

- [ ] **Step 1: Write the failing tests** in `test_ldr.py`, as `test_style()`:
  - `background(0).size == (1920, 1080)`
  - `background(1.0)` differs from `background(0)` (particles move)
  - `keyword("ធន់", "Resistance").width <= 900` and `> 0`
  - `step_card` and `chapter_card` run on a background without error at `lt` = 0, 0.5 and 3
- [ ] **Step 2: Run it.** Expect: ImportError for `ldr.style`.
- [ ] **Step 3: Implement `style.py`.** Insert `margin/` into the import path, the same way `seksaahub_scenes.py` does.
- [ ] **Step 4: Run the tests.** Expect: `ok`.
- [ ] **Step 5: Visual check.** Save `ldr/out/stills/style.png` (background + a chapter card + a step card + a ring + three chips) and look at it: Khmer renders, nothing clips, and it reads as dark and cinematic.

### Task 2: Khmer narration script (gate)

**Files:**
- Create: `ad_motion/ldr/script.json`
- Modify: `ad_motion/ldr/test_ldr.py` (add `test_script`)

**Interfaces:**
- Produces: list of `{"id": "00".., "scene": str, "chunk": int, "vo": str, "keywords": [[kh, en|null], ...]}`. Scene keys, in order (fixed here; Tasks 3–5 implement exactly these):
  `cold_open, title, outline, what, module, anatomy, symbol, dark, light, back, uses, ch3, parts, pins, tc_new, tc_microbit, tc_ldr, tc_resistor, tc_led, tc_signal, tc_power, code, sim, recap, endcard`
  Chunks (chapter takes): 0 = `cold_open..outline`, 1 = `what..uses`, 2 = `ch3..tc_power`, 3 = `code..endcard`.

- [ ] **Step 1: Write `test_script`.** It asserts:
  - the scene list equals the list above, and ids run `00`..`24` in order
  - `chunk` values are non-decreasing and use 0–3
  - `vo` has no digits (`re.search(r"[0-9]", vo)` is None)
  - ASCII words in `vo` come only from `{"Tinkercad", "micro:bit"}`. Latin acronyms are spelled in Khmer (LDR → អិលឌីអរ, P0 → ភីសូន្យ)
  - the `endcard` line's `vo` contains `contact.VO_KH`
  - the `sim` line's `vo` says the LED turns on when it gets dark (contains ងងឹត and ភ្លឺ)
- [ ] **Step 2: Run it.** Expect: FileNotFoundError.
- [ ] **Step 3: Write `script.json`.** Use kid-friendly Khmer (ages 7–15), covering the spec's sections in order, with one line per scene. Facts come from the original slides:
  - LDR = Light-Dependent Resistor. Bright light makes its resistance drop to a very low value; in the dark it returns high.
  - Anatomy: electrodes, photoconductive track, ceramic base, clear coating, wire leads.
  - Parts: micro:bit, extension board, resistor 1 kΩ, breadboard, LDR, LED.
  - Pins: LDR junction → P0 analog in; LED → P1 digital out; 3.3V power; GND.
  - The Tinkercad lines name exactly what is clicked.
  - The recap asks the viewer to try changing 200 to see the effect.
- [ ] **Step 4: Run the tests.** Expect: `ok`.
- [ ] **Step 5: GATE.** Send the script to the user: Khmer VO plus an English gloss per line. Stop until they approve or edit it. Apply any edits and re-run the tests.

### Task 3: Footage edit list and footage scenes

**Files:**
- Create: `ad_motion/ldr/footage.py`, `ad_motion/ldr/prep_footage.py`
- Modify: `ad_motion/ldr/test_ldr.py` (add `test_edl`, `test_footage_render`)

**Interfaces:**
- Consumes: `style.*`
- Produces:
  - `Seg` dataclass: `src_in: float, src_out: float, speed: list[tuple[float, float, float]]` (src_a, src_b, factor), `keys: list[tuple[float, float, float, float]]` (src_t, cx, cy, zoom, in source px; crop = 2560/zoom × 1440/zoom), `rings: list[tuple[float, float, float]]` (src_t, x, y), `holds: list[float]` (src_t to freeze 1.0 s), `step: tuple[int, str] | None`, `legend: bool`
  - `EDL: dict[str, Seg]` for scenes `tc_new, tc_microbit, tc_ldr, tc_resistor, tc_led, tc_signal, tc_power, sim`
  - `seg_length(seg) -> float` (output seconds, including holds); `out_to_src(seg, t) -> tuple[float, bool]` (src time, frozen?)
  - `FRAME_SOURCE: Callable[[float], Image]`. The default reads `ldr/out/cache/%06d.jpg` (frame = round(src_t × 30)); tests swap it.
  - `SCENES: dict[str, Callable[[Image, float, float], None]]`: draws the cropped footage into a rounded 1800×1012 window with a shadow on `background`, plus rings, the step card (total 8; `code` is step 8, drawn by Task 5) and the wire-colour legend (green = signal, black = GND, red = 3.3V, orange as found in Step 1). After `seg_length` it freezes on the last frame. `sim` also adds a 0.5× slow-motion span around each moment the LED switches, plus an inset panel (bottom-right) with a light→Ω gauge and the P0 value crossing 200. The values are animated, keyed to the slider position measured in Step 1.
  - `prep_footage.py`: extracts source 140–292 s at 30 fps to `ldr/out/cache/` as JPEG `-q:v 2` at full 2560×1440.

- [ ] **Step 1: Measure the EDL.** Run `prep_footage.py`, then make 1-s contact sheets per step. For each step, find the exact src in/out, every click moment (ring t, x, y), and zoom keys that frame the action with no browser chrome or bookmarks bar. Starting estimates from the spec (source s):
  - new circuit 144–160
  - micro:bit + breadboard 160–168
  - LDR 168–176
  - resistor and set 1 kΩ 176–188
  - LED 188–192
  - green wires 192–208
  - power wires (black / red / orange) 208–250
  - sim 255–290

  Also find what the orange wire connects.
- [ ] **Step 2: Write the failing tests** `test_edl`:
  - segments in order, within 140–292
  - every crop window inside 2560×1440 with zoom ≥ 1
  - every ring point inside the crop window interpolated at its time, with zoom ≥ 1.8 there
  - `seg_length > 0`
  - search and drag spans have `factor` ≥ 2

  And `test_footage_render`: with `FRAME_SOURCE = lambda t: Image.new("RGB", (2560, 1440), "white")`, every footage scene renders to (1920, 1080) at `lt` = 0, mid and `seg_length + 2`, and `out_to_src(seg, seg_length(seg) + 2) == (seg.src_out, True)`.
- [ ] **Step 3: Run them.** Expect: ImportError.
- [ ] **Step 4: Implement `footage.py`** with the measured EDL. Interpolate the keys with `ease` (smoothstep), and scale the crop with LANCZOS.
- [ ] **Step 5: Run the tests.** Expect: `ok`.
- [ ] **Step 6: Visual check.** Save one still at every ring time to `ldr/out/stills/rings/` and look at each one: the ring sits on the real hole or pin and the pin labels are readable. Fix the EDL until they all pass.

### Task 4: Science scenes (cold open → uses)

**Files:**
- Create: `ad_motion/ldr/science.py`
- Modify: `ad_motion/ldr/test_ldr.py` (add to `test_scenes`)

**Interfaces:**
- Consumes: `style.*`
- Produces: `SCENES` for `cold_open, title, outline, what, module, anatomy, symbol, dark, light, back, uses, ch3`, plus `ldr_art(scale: float, light: float, tilt: float) -> Image` (pseudo-3D LDR: orange ceramic disc, dark CdS zig-zag track, two leads; `light` 0–1 brightens the track glow). `lab.py` reuses it.
  - `cold_open`: dusk street, the sky darkens and the streetlight flickers on; key word "?"
  - `title`: logo badge + "LDR Sensor" + Khmer subtitle, with a light sweep
  - `outline`: chapter_card ×3 staggered
  - `what` / `module`: rotating `ldr_art` with drawn-on labels; module board with the LDR
  - `anatomy`: push-in on `ldr_art`, five labels drawn one by one
  - `symbol`: two schematic symbols drawn as strokes
  - `dark` / `light` / `back`: macro slab with electrons bound (dark) or freed and flowing (light); photons as gold streaks; an Ω gauge needle (high → low → high)
  - `uses`: three stylised vignettes (streetlight, phone brightness, garden light), each with a gauge
  - `ch3`: chapter_card III
- [ ] **Step 1: Extend `test_scenes`.** Every key above renders to (1920, 1080) at `lt` ∈ {0, 1.5, 5}. In `light` at lt = 4, the gauge value `science.gauge_ohms("light", 4) < science.gauge_ohms("dark", 4)`. Expose `gauge_ohms(scene: str, lt: float) -> float`.
- [ ] **Step 2: Run it.** Expect: failure (no module).
- [ ] **Step 3: Implement `science.py`.**
- [ ] **Step 4: Run the tests.** Expect: `ok`.
- [ ] **Step 5: Visual check.** Write a still per scene at `lt` = 0.3 dur and 0.7 dur, plus a 10-second test clip of `dark → light → back`, and watch it for smooth motion and the cinematic look.

### Task 5: Lab scenes (parts, pins, code, recap, end card)

**Files:**
- Create: `ad_motion/ldr/lab.py`
- Modify: `ad_motion/ldr/test_ldr.py`

**Interfaces:**
- Consumes: `style.*`, `science.ldr_art`, `contact.PHONE`, `contact.EMAIL`
- Produces: `SCENES` for `parts, pins, code, recap, endcard`, plus:
  - `CODE: list[tuple[int, str]]` (indent, text), exactly: `(0,"on start")`, `(1,"show icon")`, `(0,"forever")`, `(1,"if read analog pin P0 ≥ 200 then")`, `(2,"digital write pin P1 to HIGH")`, `(1,"else")`, `(2,"digital write pin P1 to LOW")`
  - `PINS: list[tuple[str, str, str]]`: `("LDR","P0","Analog Input")`, `("LED","P1","Digital Output")`, `("Power","3.3V","Power")`, `("Ground","GND","Ground")`
  - `endcard_lines() -> list[str]` (includes `PHONE` and `EMAIL`)

  Scene details:
  - `parts`: six parts drop in one by one with kh + en chips
  - `pins`: lines draw from the parts to the micro:bit pin strip
  - `code`: MakeCode-coloured blocks (event yellow/orange, logic cyan, pins red) assemble block by block at large size; the step card shows 8/8
  - `recap`: three ticks; then the challenge to change 200
  - `endcard`: logo, សិក្សាថិច, contact
- [ ] **Step 1: Write the failing tests.**
  - `"".join(t for _, t in CODE)` contains `P0`, `≥ 200`, `P1`, `HIGH` and `LOW`
  - `PINS[0][1] == "P0"`
  - `PHONE in endcard_lines()` and `EMAIL in endcard_lines()`
  - every scene renders to size at lt ∈ {0, 2, 6}
- [ ] **Step 2: Run them.** Expect: failure.
- [ ] **Step 3: Implement `lab.py`.**
- [ ] **Step 4: Run the tests.** Expect: `ok`.
- [ ] **Step 5: Visual check.** Save stills, and check that the code is readable at 1080p from a phone-sized thumbnail (scale to 640 wide and look).

### Task 6: Renderer, timeline, music and mix

**Files:**
- Create: `ad_motion/ldr/render_ldr.py`, `ad_motion/ldr/music.py`
- Modify: `ad_motion/ldr/test_ldr.py`

**Interfaces:**
- Consumes: `style`, `science.SCENES`, `lab.SCENES`, `footage.SCENES` / `EDL` / `seg_length`, `ldr/script.json`, VO clips `voices/maly/ldr/vo/<id>.wav`
- Produces:
  - `SCENES` = union of the three dicts (asserted to have no duplicate keys and to equal the script's scene list)
  - `durations(lines, vo_secs: list[float | None]) -> list[float]`: `max(vo + PAD, seg_length)` for footage scenes; `vo + PAD` otherwise; `6.0` when VO is missing (stills mode). `PAD = 0.45`
  - `render_frame(i: int, lt: float, dur: float, t: float) -> Image`: crossfades over the first `XF = 0.4 s` from the previous scene's last frame (no fade on the first scene)
  - `music.bed(seconds: float, sr: int) -> np.ndarray`: ambient pad, two chords, slow filter swell, peak ≤ 0.9. `MUSIC=<path>` env overrides it with a file
  - `main()`: env `STILLS=1` writes `ldr/out/stills/<id>_<scene>.png` at 0.7 dur; otherwise pipes rgb24 to ffmpeg; the VO is level-matched; music at about −24 LUFS, ducked under the VO (sidechaincompress); a whoosh on each chapter card; final loudness `loudnorm I=-16`. Writes the final file from Global Constraints
- [ ] **Step 1: Write the failing tests.**
  - `durations` for `tc_signal` with vo = 2.0 gives `seg_length(EDL["tc_signal"])` when that is larger
  - `durations` for `what` with vo = 7.0 gives 7.45
  - `bed(3, 48000)` has length 144000 and `max(abs) ≤ 0.9`
  - `render_frame(1, 0.0, 5, 10)` differs from `render_frame(1, 1.0, 5, 11)` (the crossfade happens)
- [ ] **Step 2: Run them.** Expect: failure.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the tests.** Expect: `ok`.
- [ ] **Step 5: Run `STILLS=1`** and look at all 25 stills in sequence for flow and consistency.

### Task 7: Khmer VO generation (only after the Task 2 gate)

**Files:**
- Create: `ad_motion/ldr/gen_vo.py` (adapted from `margin/gen_vo_chunks.py`)

**Interfaces:**
- Consumes: `ldr/script.json` (`chunk` field), `voices/maly/reference.wav`, `split_vo.py` (`SCRIPT` env)
- Produces: `voices/maly/ldr/vo/<id>.wav` for all 25 ids

- [ ] **Step 1: Try a single full take** (`MODE=full`). If the take is longer than `max_len` allows, or its chars/s exceeds `MAX_CPS = 19.0`, switch to `MODE=chunks`: one take per `chunk`, same seed, and on rejection retry with seed + 1.
- [ ] **Step 2: Verify.** All 25 clips exist; each chunk's chars/s ≤ 19; listen to the chunk joins for tone jumps. Report each chunk's duration and seed.

### Task 8: Final render and review

- [ ] **Step 1: Render.** Run `cd ad_motion && ../.venv/bin/python ldr/render_ldr.py`. Expect: the file is written, and its `total` length is printed.
- [ ] **Step 2: Verify the output.**
  - `ffprobe` shows 1920×1080, 30 fps, AAC
  - `ffmpeg -af ebur128` integrated loudness is −16 ±1 LUFS
  - duration is 3:45–5:00
- [ ] **Step 3: Review.** Make a contact sheet every 5 s. Check that there are no frames from source 0:00–2:20 and no browser chrome, and that every step card from 1/8 to 8/8 appears.
- [ ] **Step 4: Hand off.** Give the user the file path plus a list of anything that should be re-recorded (Approach C fallback), if some footage step is still too soft.
