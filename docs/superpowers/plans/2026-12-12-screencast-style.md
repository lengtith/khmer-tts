# Screencast Style (Tinkercad, MakeCode, Scratch) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Scope (user 2026-12-12):** ONE style 5 `screencast` for all three third-party tools; shared recorder/camera/
effects/timeline + one driver per tool with the same action interface. Order: MakeCode pilot (builds the shared
parts) -> Tinkercad driver -> Scratch driver.

**Goal:** Generate MakeCode micro:bit tutorial videos automatically in the look of `Logic With Microbit.mp4`
(real editor screencast, zooms, red circles, stickers, logo), with Maly's voice, in 16:9 and 9:16.

**Architecture:** A Playwright driver performs `steps.json` in the real MakeCode editor with a visible injected
cursor and logs every action (time + screen rect) while the page is screencast at 1920x1080. A timeline maps each
script line to its slice of footage (sped up <= 2x or held) and the renderer turns each script line into a scene for
the existing `render_ldr` engine (VO mix, cross-fades, both formats), drawing the footage through a camera that
follows the logged rects, plus circles/stickers/logo from a new `screencast` theme.

**Tech Stack:** Python 3.11 (`../.venv`), Playwright (persistent profile via `lab/tinkercad_rec.page`), CDP
screencast, ffmpeg, PIL, numpy, `ldr/render_ldr.py`, `vo_style`.

**Spec:** `docs/superpowers/specs/2026-12-12-screencast-style-design.md`

## Global Constraints
- Work from `ad_motion/`; Python is `../.venv/bin/python`; outputs to `~/Documents/Videos/seksaahub/Video_Tutorials/<Name>_Video/`.
- Voice: Maly via `vo_style`, style `tutorial`; each chunk <= 400 chars; no ៖; no Latin letters in VO text.
- Workflow: script (+ steps.json) shown to the user and accepted -> `lab/review.py <pkg>` PASS -> record VO -> render.
- Both 16:9 and 9:16; no subtitles; contact only from `contact.py` (`EMAIL_TECH`).
- Editor language English; block names spoken as Khmer transliteration (term list per package).
- Recording viewport 1920x1080 (CSS px); record 30 fps; footage speed-up at most 2x.
- Stickers are our own drawings (no third-party meme images).
- Not a git repo: no commit steps; progress goes in `<pkg>/progress.md` and the ledger.

## Review Focus
1. A block text that appears twice in a flyout (e.g. two `show icon` variants) -> the driver must pick the first visible exact match and fail loudly if none, never drag the wrong block. (Task 2 test `test_pick_block_exact_first`.)
2. Workspace scroll/auto-arrange moves blocks after a drop -> targets must be re-measured before every drag, never cached. (Task 2 test `test_targets_remeasured_each_step`, live.)
3. MakeCode shows a dialog on load (tour / "new project" / cookie banner) -> setup dismisses it or the run fails before recording. (Task 3 live smoke.)
4. A step action longer than 2x its VO slot -> timeline must hold the NEXT line, never cut the action. (Task 5 test `test_long_action_pushes_next_line`.)
5. Focus rect near the frame edge in 9:16 -> camera clamps inside the source page without letterboxing. (Task 4 test `test_camera_clamps_at_edges`.)

---

### Task 1: steps.json format

**Files:**
- Create: `ad_motion/screencast/steps.py`, `ad_motion/screencast/__init__.py`
- Test: `ad_motion/screencast/test_steps.py`

**Interfaces:**
- Produces: `load_steps(path) -> dict` with keys `expect_js: str`, `steps: list[Step]`; `Step` = dict
  `{"line": str, "do": str, "args": dict, "show": dict}`; `validate(steps_doc, script_lines) -> list[str]` (errors).
- Actions (`do`): `new_project`, `category {name}`, `drag {block, to}` (`to` = `"<block text>.<input>"`, inputs
  `body|condition|then|else`), `set_field {block, field, value}`, `add_else {block}`, `run`, `press {input: A|B|logo|shake}`,
  `wait {s}`. `show` keys: `zoom: bool`, `circle: bool`, `sticker: thinking|wow|idea|oops|check`.

- [ ] **Step 1:** Write tests: `test_valid_doc_passes` (pilot-like doc, 0 errors); `test_unknown_action_rejected`;
  `test_line_must_exist_in_script` (step line "99" -> error naming it); `test_drag_needs_target_with_input`
  (`to: "forever"` -> error); `test_sticker_name_checked`; `test_every_script_line_has_at_least_one_step_or_wait`.
- [ ] **Step 2:** Run `../.venv/bin/python screencast/test_steps.py` -> FAIL (module missing).
- [ ] **Step 3:** Implement `load_steps` / `validate` in `screencast/steps.py`.
- [ ] **Step 4:** Run tests -> all PASS.

### Task 2: Shared driver interface + MakeCode driver

Shared interface (`ad_motion/screencast/driver.py`): `class Driver` with `setup()`, `category(name)`,
`drag(block, to)`, `set_field(block, field, value)`, `run()`, `press(input)`, `get_code() -> str`, and the cursor
helpers (`inject_cursor(page)`, `move(page, p0, p1)` using `ease_path`). `mk_driver.MakeCode(Driver)` implements it;
`get_js` = `get_code`.

**Files:**
- Create: `ad_motion/screencast/mk_driver.py`
- Test: `ad_motion/screencast/test_mk_driver.py` (pure) and `ad_motion/screencast/live_mk_driver.py` (live smoke)

**Interfaces:**
- Consumes: `lab/tinkercad_rec.page(p)` (persistent browser), Task 1 `Step`.
- Produces:
  - `ease_path(p0, p1, n=24) -> list[tuple[float, float]]` (eased, slightly curved, human speed; endpoints exact)
  - `pick_block(blocks: list[dict], text: str) -> dict` (blocks = `{"text","x","y","w","h"}`; first exact match on
    normalised text; raises `LookupError` if none)
  - `drop_point(target_rect: dict, input: str) -> tuple[float, float]` (where the dragged block's top-left must land)
  - class `MakeCode(page)`: `setup()` (viewport 1920x1080, open new project, dismiss dialogs, inject cursor),
    `flyout_blocks() -> list[dict]`, `workspace_blocks() -> list[dict]`, `input_rect(block_text, input) -> dict`,
    `category(name)`, `drag(block, to) -> dict` (returns rects used), `set_field(block, field, value)`,
    `add_else(block)`, `run()`, `press(input)`, `get_js() -> str`. Each action moves the injected cursor along
    `ease_path` and returns `{"rect": {...}, "point": (x, y)}` for the event log.
- Approach: DOM `.blocklyFlyout .blocklyDraggable` / `.blocklyBlockCanvas > .blocklyDraggable` (top-level only, text
  normalised by collapsing whitespace) for blocks; statement input rect from the block's SVG path notch; cursor = an
  absolutely positioned arrow `<div>` moved on `mousemove` (CSS injected in `setup`); `get_js` via the JavaScript tab
  (Monaco model value) then back to Blocks. Re-measure rects before every action.

- [ ] **Step 1:** Pure tests: `test_ease_path_endpoints_and_monotonic_time`; `test_pick_block_exact_first`
  (two blocks "show icon" + "show icon ♥" variants -> first exact); `test_pick_block_missing_raises`;
  `test_drop_point_inside_body_notch` (target rect x0+16, y0+header).
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement. **Step 4:** Run -> PASS.
- [ ] **Step 5:** Live smoke `live_mk_driver.py`: setup, `category Logic`, drag `if true then else` into
  `forever.body`, `category Input`, drag `logo is pressed` into `if.condition`, `get_js()` contains
  `if (input.logoIsPressed())`; screenshot saved to scratchpad and looked at. Includes
  `test_targets_remeasured_each_step` (drop two blocks in a row after a workspace scroll; both land).

### Task 3: Recorder + event log

**Files:**
- Create: `ad_motion/screencast/mk_record.py`
- Test: `ad_motion/screencast/test_mk_record.py`

**Interfaces:**
- Consumes: Task 1 `load_steps`, Task 2 `MakeCode`, `lab/tinkercad_rec.record(seconds, out, viewport, prep)` pattern
  (refactor its screencast loop into `tinkercad_rec.screencast(pg, out, fps, run)` that records while `run(pg)` executes;
  `record()` keeps its behaviour by calling it).
- Produces: CLI `mk_record.py <pkg> [--intro]` -> `<pkg>/assets/rec/build.mp4` + `build.json`
  (`{"fps":30,"events":[{"t":float,"line":str,"do":str,"rect":{...},"point":[x,y]}...],"js":str}`), and with
  `--intro`, `intro.mp4` + `intro.json` (finished program loaded from `expect_js`, run, inputs pressed).
  Fails (non-zero, no output) if `js` != `expect_js` after normalising whitespace.

- [ ] **Step 1:** Tests: `test_events_sorted_and_inside_viewport` and `test_line_order_matches_steps` on a fixture
  `build.json`; `test_js_mismatch_is_fatal` (pure compare helper `same_js(a, b)`).
- [ ] **Step 2:** FAIL. **Step 3:** Implement (refactor `tinkercad_rec` screencast loop; run `lab/test_*` afterwards).
- [ ] **Step 4:** PASS; run `lab/tc_serial.py` once on a sketch to prove Tinkercad recording still works.
- [ ] **Step 5:** Live: record the pilot steps once; look at 6 frames; confirm cursor visible and smooth.

### Task 4: Screencast theme (camera + overlays)

**Files:**
- Create: `ad_motion/screencast/sc_theme.py`, `ad_motion/screencast/stickers/*.png` (drawn by code in
  `sc_theme.make_stickers()`), uses `assets/seksaa_logo.jpg`
- Test: `ad_motion/screencast/test_sc_theme.py`

**Interfaces:**
- Produces: `apply(R)` (background + lab-like defaults, `SUBTITLES=False`); `camera(focus_rect, page_size, out_size,
  zoom) -> crop_rect` (16:9: zoom 1.0 .. 2.2; 9:16: always >= 1.6 so code text is >= 18 px tall on 1080x1920);
  `camera_at(events, t) -> crop_rect` (eased between event rects, holds 0.4 s before each action);
  `draw_footage(img, frame, crop_rect)`; `circle(img, rect, k)` (red hand-drawn, draws on over 0.5 s, 2 wobbly
  loops); `sticker(img, name, xy, k)` (pop with overshoot); `logo_badge(img)` (top-right, inside safe area);
  `end_card(img, lt, dur)` (reuse `mc_scenes.scene_end`).

- [ ] **Step 1:** Tests: `test_camera_contains_focus_both_orientations`; `test_camera_clamps_at_edges` (focus at page
  corner -> crop inside page, aspect = out aspect); `test_vertical_zoom_keeps_text_readable` (crop width <= page
  width / 1.6); `test_circle_progress_monotonic`; `test_stickers_exist_and_transparent`; `test_badge_in_safe_area`
  (9:16 y >= 150).
- [ ] **Step 2:** FAIL. **Step 3:** Implement. **Step 4:** PASS; render one frame per overlay to scratchpad and look.

### Task 5: Timeline

**Files:**
- Create: `ad_motion/screencast/timeline.py`
- Test: `ad_motion/screencast/test_timeline.py`

**Interfaces:**
- Consumes: `build.json` events, per-line VO seconds.
- Produces: `plan(lines, vo_secs, events, footage_len) -> list[Slot]`, `Slot` = `{"line", "src0", "src1", "dur",
  "speed"}` (speed in [1, 2]; when an action needs more than 2x, `dur` grows and the line's VO is followed by silence);
  `src_time(slot, lt) -> float` (holds the last frame when footage is shorter than the slot).

- [ ] **Step 1:** Tests: `test_slots_cover_footage_in_order`; `test_speed_capped_at_2`;
  `test_long_action_pushes_next_line`; `test_short_action_holds_last_frame`; `test_intro_slot_first`.
- [ ] **Step 2:** FAIL. **Step 3:** Implement. **Step 4:** PASS.

### Task 6: Renderer glue + pilot package skeleton

**Files:**
- Create: `ad_motion/screencast/sc_scenes.py` (builds `SCENES` from slots: one scene fn per script line that draws
  footage through `camera_at`, circles/stickers from `show`, logo badge; intro scene; outro scene)
- Create: `ad_motion/mk_logic/` with `script.json`, `steps.json`, `render_mk_logic.py`, `mk_logic_vo.py`, `sheet.py`,
  `test_mk_logic.py`, `progress.md` (same patterns as `prog_fn/`; output `Video_Tutorials/MakeCode_Logic_Video/
  MakeCode_Logic_KH(.|_9x16).mp4`)
- Modify: `lab/review.py` only if it needs a hook for `steps.json` validation (call `screencast.steps.validate`).

**Interfaces:**
- Consumes: Tasks 1-5.
- Produces: `sc_scenes.build(pkg_dir) -> (SCENES, GROUP_OF, HARD_CUT_INTO, OWN_KEYWORDS, ON_SCREEN)`.

- [ ] **Step 1:** Write `mk_logic/script.json` (Khmer, ~2 min: result first, forever, Logic -> if/else, Input -> logo
  is pressed, show icon heart, else small heart, run + press logo, outro) and `steps.json`; SHOW BOTH TO THE USER
  AND WAIT FOR ACCEPTANCE (CLAUDE.md workflow). Expected JS:
  `basic.forever(function () { if (input.logoIsPressed()) { basic.showIcon(IconNames.Heart) } else { basic.showIcon(IconNames.SmallHeart) } })`.
- [ ] **Step 2:** Package tests (copy `prog_fn/test_prog_fn.py` generic checks: script rules, scenes exist, both
  canvases, safe area, labels, end card contact, outputs) + `test_steps_valid`. FAIL first.
- [ ] **Step 3:** Implement `sc_scenes.build` + package files. **Step 4:** PASS.
- [ ] **Step 5:** `mk_record.py mk_logic --intro` (live), then `lab/review.py mk_logic` -> PASS; look at every sheet frame.

### Task 7: Voice, render, check

- [ ] **Step 1:** `STYLE=tutorial ../.venv/bin/python mk_logic/mk_logic_vo.py` (background); read `out/vo_report.txt`;
  no STILL OFF (else `ONLY=k`).
- [ ] **Step 2:** Render 16:9 and 9:16; 0 Tracebacks; durations equal; audio mean about -16 dB.
- [ ] **Step 3:** Contact sheet every 6 s of both files; check zoom framing, circles on target, cursor visible, text
  readable in 9:16, simulator result visible.

### Task 8: Tinkercad driver (follow-up)

**Files:** Create `ad_motion/screencast/tc_driver.py` (`Tinkercad(Driver)`: reuses `lab/tc_code.set_code` typing,
`lab/tc_serial.prep` layout; adds `drag` for parts from the components panel and `wire(pin_a, pin_b)`); a pilot
package "LED circuit" through the same timeline/renderer. Tests mirror Task 2 (pure + live smoke).

### Task 9: Scratch driver (follow-up)

**Files:** Create `ad_motion/screencast/scratch_driver.py` (`Scratch(Driver)`: scratch.mit.edu editor, blocks in the
palette by text, drop targets from the scripts area, `run` = green flag, `press` = key on the stage); pilot "Jumping
Game". Tests mirror Task 2.

### Task 10: Skill + rules

**Files:**
- Create: `.claude/skills/screencast-video/SKILL.md` (when to use: tinkercad tutorial / makecode / scratch / block coding / screencast;
  the package recipe; steps.json action list; commands; checks)
- Modify: `CLAUDE.md` (motion style 5 `screencast` line + keyword pick), memory `motion-styles.md`

- [ ] **Step 1:** Write the skill from what the pilot actually needed (commands that worked, failure fixes).
- [ ] **Step 2:** Dry-run the skill text against a second tiny example (`steps.json` for "show number 5 on button A")
  through `validate` only.
