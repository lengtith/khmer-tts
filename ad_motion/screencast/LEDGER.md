# SDD ledger — plan: docs/superpowers/plans/2026-12-12-screencast-style.md
Ruling: no git repo — ledger kept here, no commit steps (plan Global Constraints says so) — cost if wrong: none.
Pre-flight: T2 drivers produce rects/points consumed by T3 events; T3 events consumed by T4 camera_at + T5 plan; T6 consumes all. Names checked consistent.
Task 1: complete (tests: screencast/test_steps.py → 7/7 PASS)
Task 2: complete (tests: screencast/test_driver.py → 8/8 PASS; live screencast/live_mk_driver.py → LIVE SMOKE OK, JS has logoIsPressed + Heart + SmallHeart)
Task 2: Ruling: page exposes no Blockly API — geometry from the SVG DOM + snap verified via DOM parent; JS read from Monaco — cost if wrong: brittle selectors when MakeCode updates (live smoke catches it).
Task 2: Ruling: set_viewport_size is ignored by the persistent window — driver sets a CDP metrics override 1920x1080 — cost: none.
Task 3: complete (tests: screencast/test_mk_record.py → 4/4 PASS; lab tests green after Screencast refactor; live fixtures/smoke build 31 s + intro recorded, JS == expect_js)
Task 4: complete (tests: screencast/test_sc_theme.py → 9/9 PASS; visual check on smoke footage both orientations)
Task 5: complete (tests: screencast/test_timeline.py → 5/5 PASS)
Task 5: Ruling: script scenes are 'intro' / 'build' / 'outro' (+ steps.validate exempts intro/outro lines) — the plan's timeline needed a way to mark which lines play which clip — cost if wrong: a rename in sc_scenes.
Task 6: in progress — Step 1 script.json + steps.json written (validate → 0 errors), waiting for user acceptance
Task 6: Ruling: added steps action 'point {block}' (cursor + camera on an existing block, for explaining lines) — needed by the pilot's explain lines — cost: none.
Task 6: complete (tests: mk_logic/test_mk_logic.py → 9/9 passed; screencast/test_sc_theme.py 12/12; lab/review.py mk_logic → PASS; sheets checked both orientations)
Task 6: Ruling: 9:16 uses two panels (action on top 1080x1000, simulator below) instead of one tall crop — a tall crop of the MakeCode page was half empty — cost if wrong: layout change in sc_scenes._footage only.
Task 6: Ruling: camera holds each shot >= 0.6 s after its action and non-zoom actions keep the shot when the target is visible — short point/run actions were never seen zoomed — cost: none.
Final review: fresh reviewer (opus). All Critical/Important fixed in one pass:
Final: fixed #1 stale/shared frame cache — test_frame_cache_rebuilt_when_clip_changes RED→GREEN (cache folder keyed on clip size+mtime, built in main process, temp+rename)
Final: fixed #2 9:16 camera frozen mid-move on held lines — test_no_camera_move_from_next_line_during_a_held_line_end RED→GREEN (moves never start before their line; drop-settle arrives by t1; PRE 0.8 + recorder PAUSE 0.9, pilot re-recorded)
Final: fixed #3 4K frame LRU memory — test_frame_lru_is_small RED→GREEN (maxsize 4)
Final: fixed #4 build line without events rewinding to 0 — test_line_without_events_holds_instead_of_rewinding + test_build_line_with_only_new_project_rejected RED→GREEN
Final: fixed #5 dialogs after setup — exact button names + raise if a modal/dimmer still covers the editor (live smoke OK)
Final: fixed #7 (re-graded Minor→Important: visible pop at cuts) — test_overlays_fade_out_before_the_line_ends RED→GREEN
Final: minor (deferred): #6 wait steps move the camera to the simulator
Final: minor (deferred): #8 pick order is DOM/connection order; target() no ambiguity check / no @n
Final: minor (deferred): #9 set_field ignores `field` (last editable field)
Final: minor (deferred): #10 intro program JS not compared with expect_js
Final: minor (deferred): #11 frame timestamps taken on receipt (small lag); PNG frames held in RAM
Final: minor (deferred): #12 _tight not capped to page; 9:16 sim panel appears in one frame
Suite after fix pass: steps 10/10, driver 8/8, mk_record 4/4, sc_theme 13/13, timeline 6/6, sc_scenes 3/3, mk_logic 9/9, review PASS
Task 9: in progress — scratch_driver.py built; live screencast/live_scratch_driver.py builds Jumping Game, code == expected; steps.py tool-aware (TOOL table), recorder tool-agnostic (driver_for, same_code); sc_jump script.json + steps.json written (validate 0 errors), waiting for user acceptance
Task 9: Ruling: Scratch program check reads the VM through React props (read-only) — Scratch has no JS view; build still 100% mouse/keyboard — cost: selector break if Scratch changes React tree (live smoke catches it).
Task 9: Ruling: '*' wildcard in block labels (Scratch fills x/y with the sprite position) — cost: none (pick fails loudly on 0 matches).
Task 9: complete (scratch_driver live build == expected; sc_jump tests passed; review PASS; VO 8/8 OK; renders 16:9 + 9:16 2:04.5, 0 Tracebacks, mean -16.7 dB)
Task 9: Ruling: backdrop/sprite_add events log the chosen library item as their rect (camera + circle land on it), not the stage — cost: none
Task 9: minor (deferred): 9:16 stage panel shows the library page for a moment while the library is open
