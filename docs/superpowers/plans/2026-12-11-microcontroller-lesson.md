# Microcontroller Lesson + "Lab" Style Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A ~2:20 Khmer "What is a microcontroller?" lesson (micro:bit hero, real kit images) in a new reusable motion style 4 `lab`, rendered 16:9 + 9:16.

**Architecture:** Same engine as `capacitor/`: `render_ldr` (as `R`) drives timing/VO/subtitles/SFX; a theme module patches it via `apply(R)`; a package scenes module supplies `SCENES = {scene_name: fn(img, lt, dur)}` laid out from `S.W/S.H`. New theme `ad_motion/lab/lab_theme.py`, new package `ad_motion/microcontroller/`.

**Tech Stack:** Python 3 (`../.venv/bin/python`), Pillow, numpy, ffmpeg; Maly VO via `vo_style` (`res_vo.main`).

**Spec:** `docs/superpowers/specs/2026-12-11-microcontroller-lesson-design.md` (approved). Script approved: `ad_motion/microcontroller/script.json` (19 lines, ids 00–18, chunks 0–9).

## Global Constraints
- Work from `ad_motion/`; run with `../.venv/bin/python`. Not a git repo: no commit steps.
- Outputs: `~/Documents/Videos/seksaahub/Video_Tutorials/Microcontroller_Video/Microcontroller_KH.mp4` and `Microcontroller_KH_9x16.mp4`.
- 9:16 safe area: nothing important outside y ∈ [150, 1640] (same as `capacitor/test_capacitor.py`).
- VO: `STYLE=tutorial`, Maly only; chunk ≤ 400 chars; no ៖; English only on screen (VO contains no Latin letters).
- Part images are never drawn larger than native pixel size (micro:bit 474×381, extension board 537×369) — includes camera push-in.
- Never show or say that the micro:bit has a DAC. ADC drawn inside the micro:bit; DAC drawn as a separate external block.
- Contact on end card only via `contact.py` `EMAIL_TECH` (reuse `res_scenes.scene_endcard`, check it uses EMAIL_TECH; pass/patch if not).
- Kit images copied unmodified (byte hash checked), sources recorded in `microcontroller/assets/SOURCES.txt`.

## Review Focus
1. 9:16 layout: callout labels/leader lines running off-canvas or into FB bars when parts are re-stacked vertically → every scene renders inside safe area (test per scene).
2. Pin callouts landing on the wrong pin after scaling the extension board → `PIN_XY` points are in image coords and mapped through the same transform as the sprite (test: mapped point lies inside sprite box; visual check in test frame).
3. Upscale blur: push-in × layout scale exceeding native size on 16:9 → test asserts effective scale ≤ 1.0 for both canvases.
4. Khmer glyph gaps in new on-screen strings (→, ·, P0) → `style.missing_glyphs` test over `ON_SCREEN` + keywords; arrows/latin drawn with numfont.
5. Scene timing when real VO is longer than estimate (blink steps must stay in sync with spoken steps) → step times derived from `dur` fractions, not absolute seconds (test renders at 0.5× and 1.5× estimated dur).

---

### Task 1: Assets

**Files:**
- Create: `ad_motion/microcontroller/assets/{microbit.png, extension_board.png, LED-icon.png, Electronic-Switch.png, Temperature-Sensor.png, DC-Motor.png, Potentiometer.png, Oscilloscope.png, Jumper-wire.png}`, `assets/SOURCES.txt`

- [ ] Copy `ldr/assets/photos/microbit.png` + `extension_board.png`; download the 7 icons from `https://kit.seksaatech.com/assets/image-icon/<name>`.
- [ ] `SOURCES.txt`: one line per file with origin + sha256.
- [ ] Verify: `shasum -a 256 assets/*.png` matches SOURCES.txt; every icon opens as RGBA with transparent background (check corner alpha == 0; if a white background, note it — the theme cuts it with `part(..., key_white=True)`).

### Task 2: `lab_theme.py` (style 4)

**Files:**
- Create: `ad_motion/lab/lab_theme.py`, `ad_motion/lab/test_lab_theme.py`

**Interfaces — Produces** (all draw into an RGBA `img` at canvas size `S.W×S.H`, `lt` = local time, `a` = alpha):
- Colors: `BENCH=(16,22,26)`, `MAT=(22,40,42)`, `CYAN=(90,220,255)`, `WHITE`, `MUTED=(150,170,180)`, `AMBER=(255,190,80)`, `GREEN=(90,230,140)`, `RED=(255,80,90)`; `PUSH=0.03`, `XF=0.45`.
- `ease_out, ease_io, seg(t,t0,t1)` (re-export from `clean_theme`).
- `background(t) -> Image` — charcoal-teal bench, faint 40 px mat grid, soft key-light pool centred upper-middle, vignette baked.
- `vignette(img)`.
- `part(img, name_or_sprite, cx, cy, h, lt, delay=0.0, a=1.0, max_scale=1.0) -> (x0,y0,scale)` — sprite fit to height `h` but `scale ≤ max_scale`, contact shadow (blurred dark ellipse under base), float-in 0.6 s (rise 24 px, scale 0.96→1). Returns placement so callers can map image coords.
- `to_canvas(place, xy) -> (x,y)` — image pixel coords → canvas coords.
- `callout(img, anchor, label_xy, kh, en, lt, delay=0.0, a=1.0)` — dot on `anchor`, leader line draws on over 0.4 s, then a dark glass chip with Khmer (top, Kantumruy) + English (below, smaller, MUTED).
- `pin_ring(img, xy, lt, delay=0.0, col=CYAN, a=1.0)` — pulsing ring (period 1.2 s).
- `wire_pulse(img, pts, lt, k, col=CYAN, a=1.0, reverse=False)` — polyline wire (w=5, dim) + glowing pulse at fraction `k` along it.
- `scope(img, box, lt, kind, a=1.0)` — dark screen panel with green graticule; `kind ∈ {"square","sine"}` scrolling trace.
- `bits(img, xy, lt, a=1.0, text="1010110")` — monospaced (numfont) bits that tick in.
- `title_chip(img, kh, en, lt, a=1.0)` — top-left chip (16:9 at (80,70); 9:16 at (60,190)).
- `step_flow(img, steps:list[tuple[str,str]], active:int, box, lt, a=1.0, loop_arrow=True)` — horizontal (16:9) / vertical (9:16) chain of rounded step boxes with arrows; `active` box glows CYAN; loop arrow from last back to step 1.
- `apply(R)` — like `clean_theme.apply`: set `S.background/S.vignette`, `R.XF`, wrap `R._draw` with push-in `1+PUSH*ease_io(lt/dur)`, cross-dissolve (no blur, plain blend) between scenes.

- [ ] **Step 1: Write failing tests** (`test_lab_theme.py`, plain asserts like capacitor tests): `test_background_size_and_dark` (both canvases; mean luminance < 50); `test_part_never_upscales` (`part(..., h=2000)` returns `scale <= 1.0`); `test_to_canvas_roundtrip` (corner (0,0) of sprite maps to returned (x0,y0)); `test_step_flow_inside_canvas` (6 steps, 9:16: all non-transparent pixels drawn within y∈[150,1640]); `test_apply_sets_hooks` (fake R namespace with `_draw`, `DURS` → after `apply`, `R.XF == 0.45` and `R.render_frame` callable).
- [ ] **Step 2:** Run `../.venv/bin/python lab/test_lab_theme.py` → fails (module missing).
- [ ] **Step 3:** Implement the interfaces above.
- [ ] **Step 4:** Run tests → all pass.

### Task 3: Package skeleton + test-frame scenes — **CHECKPOINT: user approves look**

**Files:**
- Create: `microcontroller/render_microcontroller.py` (copy of `capacitor/render_capacitor.py` pattern: `lab_theme.apply(R)`, `R.SCENES`, `R.VO_DIR = voices/<VOICE>/microcontroller/vo`, `out_path(vert)` per Global Constraints, `R.CHAPTER_WHOOSH = {"title","processor","pins","digital_out","analog","blink_intro"}`)
- Create: `microcontroller/microcontroller_vo.py` (`res_vo.main(D, "microcontroller", VOICE)`), `microcontroller/sheet.py` (copy of capacitor's, importing `render_microcontroller`)
- Create: `microcontroller/mc_scenes.py` with `SCENES`, `ON_SCREEN`, `OWN_KEYWORDS`, geometry consts `MB_PROC_XY` (processor centre in microbit.png px), `PIN_XY = {"P0":…, "P1":…, "P2":…}` (extension board px, measured by opening the image), and scenes `hook`, `title`, `pins`, `gpio` fully built; all other scene names mapped to a placeholder (bench + title_chip) so the full timeline renders.
- Create: `microcontroller/test_microcontroller.py`

- [ ] **Step 1: Failing tests:** `test_script` (ids `00`–`18`, chunk sums ≤ 400, no ៖, no Latin letters in vo); `test_all_scenes_exist`; `test_every_scene_both_canvases` (each scene at lt = 0.3/0.95·dur renders without error, size correct); `test_vertical_safe_area` (pixels differing from bare background lie in y∈[150,1640]); `test_pin_points_inside_sprite` (each `PIN_XY`, `MB_PROC_XY` inside its image bounds); `test_glyphs` (keywords + ON_SCREEN have no missing glyphs; Latin-only strings drawn with numfont); `test_timing_scales` (gpio/blink scenes render at 0.5× and 1.5× estimated dur); `test_outputs_and_vo_dir` (paths as Global Constraints).
- [ ] **Step 2:** Run `../.venv/bin/python microcontroller/test_microcontroller.py` → fails.
- [ ] **Step 3:** Implement skeleton + the 4 scenes (hook: micro:bit floats onto bench + small `?`; title: callout "មីក្រូកុងត្រូល័រ / Microcontroller" on processor; pins: micro:bit slides down into extension board slot, pin rows highlight; gpio: rings on P0/P1/P2 with labels, IN/OUT ⇄ arrow).
- [ ] **Step 4:** Tests pass.
- [ ] **Step 5: Test frames:** `STILLS=1` for `title` and `gpio` at 0.8·dur in both orientations → `microcontroller/out/test_frame_{h,v}_*.png`; also `sheet.py title gpio` both orientations. Read every image; check pin rings sit on P0/P1/P2 and nothing is blurry/clipped.
- [ ] **Step 6: STOP — show the user the 16:9 + 9:16 frames; get approval or adjust theme before Task 4.**

### Task 4: Remaining scenes

**Files:** Modify `microcontroller/mc_scenes.py`, `microcontroller/test_microcontroller.py`

Scenes (layout from `S.W/S.H`, 9:16 stacks vertically):
- `processor`: callout → zoom-out "x-ray" glass panel from processor with one block "Processor" (step arrows ticking).
- `memory`: panel adds Memory block linked to Processor.
- `flash`: Memory splits → Flash (AMBER, lock icon, "512 KB") ; power plug unplugs, Flash stays lit.
- `ram`: RAM block ("128 KB") — power flicker / reset button press → RAM contents wipe (bits fade), Flash unchanged.
- `output`: board on left; wire_pulse board→ LED, DC-Motor, and callout on micro:bit's speaker label.
- `input`: wire_pulse reversed from Electronic-Switch, Temperature-Sensor, Potentiometer → board.
- `digital_out`: LED on P0 blinking + `scope(kind="square")`, chips ON/OFF.
- `digital_in`: switch on P1 toggles, square trace, "Up/Down".
- `analog`: temp sensor + `scope(kind="sine")`, speaker wave; chip "Analog".
- `adc`: sine → ADC block drawn ON the micro:bit (callout on processor) → `bits` into board. Test: `"ADC"` drawn inside micro:bit sprite box.
- `dac`: bits → separate DAC block placed **outside** the micro:bit box → sine → speaker; caption chip "ខ្លះនៅខាងក្នុង · ខ្លះនៅខាងក្រៅ". Test: DAC block box does not intersect micro:bit sprite box.
- `blink_intro`: board + LED on P0, step_flow fades in empty.
- `blink_steps`: `step_flow` 5 steps [("កំណត់ P0 ជាបញ្ចេញ","Set P0 OUTPUT"),("បើក","ON"),("រង់ចាំ ០.៥ វិ","Wait 0.5 s"),("បិទ","OFF"),("រង់ចាំ ០.៥ វិ","Wait 0.5 s")] + loop arrow; `active` advances on `dur` fractions; real LED state follows active step.
- `outro`: chips "Blocks · MicroPython · C++ …" converge onto the same step_flow.
- `end`: `res_scenes.scene_endcard` on lab background (Seksaa Tech logo + EMAIL_TECH).

- [ ] **Step 1:** Add failing tests `test_adc_inside_dac_outside` (geometry helpers `adc_box()`, `dac_box()`, `mb_box()` exported by mc_scenes) and `test_blink_led_follows_steps` (`led_on(lt, dur)` True exactly in the "ON" step window).
- [ ] **Step 2:** Run → fail. **Step 3:** Implement scenes. **Step 4:** All tests pass.
- [ ] **Step 5:** `sheet.py` for all scenes, both orientations; read the sheets; fix anything clipped, overlapping subtitles, or wrong.

### Task 4b: Tinkercad simulation capture (lab simulation rule)

**Files:**
- Create: `ad_motion/lab/tinkercad_rec.py` — `record(design_url: str, out: Path, seconds: float, hide_code=True) -> Path`
  (Python Playwright, `launch_persistent_context("lab/.tinkercad_profile", viewport 1920×1080, record_video_dir)`;
  `login()` mode opens the profile headed and waits for the user to sign in).
- Create: `microcontroller/assets/sim/blink.mp4`; Modify: `mc_scenes.py` (`blink_steps` adds `T.monitor(img, box, frame, lt)`), `lab_theme.py` (`monitor(...)`: bezel panel + "Tinkercad simulation" chip, scale ≤ 1.0).

- [ ] Install: `../.venv/bin/pip install playwright && ../.venv/bin/python -m playwright install chromium`.
- [ ] User signs in once: `../.venv/bin/python lab/tinkercad_rec.py login`.
- [ ] Circuit: micro:bit + LED (with resistor) on P0, blink 0.5 s on/off (built by whoever the user chooses).
- [ ] Record 12 s → webm → `ffmpeg` crop to the circuit canvas → `assets/sim/blink.mp4`; read 3 extracted frames.
- [ ] Test `test_monitor_never_upscales`; sheet of `blink_steps` both orientations.

### Task 5: Voice

- [ ] `cd ad_motion && STYLE=tutorial ../.venv/bin/python microcontroller/microcontroller_vo.py` in background.
- [ ] Read `microcontroller/out/vo_report.txt`; report any STILL OFF chunk (with its timestamp) to the user before rendering; redo with `ONLY=<k>` on request.

### Task 6: Render + wrap-up

- [ ] Render `../.venv/bin/python microcontroller/render_microcontroller.py` and `VERTICAL=1 …` (background, logs to `render_h.log` / `render_v.log`).
- [ ] Verify: both files exist; `ffprobe` durations equal and ≈ VO length; extract frames every 10 s into a sheet and read it (subtitles inside safe area, no blank scenes).
- [ ] Add style 4 `lab` to CLAUDE.md "Motion style" section (`ad_motion/lab/lab_theme.py`, first used by `microcontroller/`); update memories `motion-styles` and `kit-explainer-videos`.
