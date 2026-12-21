# SDD ledger — plan: /Users/sareuon/Projects/khmer-tts/docs/superpowers/plans/2026-12-07-ldr-cinematic-lesson.md
Setup: Ruling: no git repo — ledger lives here, no commits/BASE — cost if wrong: none (no history to lose).
Setup: Ruling: script gate (Task 2 step 5) is presented together with the stills after Task 6, not mid-run — keeps execution continuous; VO (Task 7) still waits for approval — cost if wrong: script edits may shift some visuals.
Pre-flight: T3/T4/T5 consume style.* (T1); T5 consumes science.ldr_art (T4); T6 consumes all SCENES + footage.seg_length — consistent.
Task 1: complete (tests: ../.venv/bin/python ldr/test_ldr.py → ok; still ldr/out/style.png reviewed)
Task 2: steps 1-4 complete (test_script ok); step 5 gate pending — presented with stills
Task 3: Ruling: added footage.cam(seg, s) (clamped eased camera) + src_to_out; rings shown 1.4 s and hidden once the next ring starts — stale rings confused the target — cost if wrong: rings feel brief.
Task 3: Ruling: circuit has TWO 1 kohm resistors (LDR divider + LED); wiring = 3V→R1→junction→LDR→GND, junction→P0 (orange), P1→R2→LED→GND; script tc_resistor/tc_power/pins rewritten to match — spec said one resistor; footage is truth.
Task 3: Ruling: font lacks Ω ❚ ✓ — on-screen uses "kohm", "||"; test_glyphs guards all strings — cost: "kohm" less elegant than Ω.
Task 3: Ruling: sim panel shows qualitative light/P0 bars + measured LED state (no invented numeric P0) — honest to footage — cost: less "numeric".
Task 3: complete (tests: ../.venv/bin/python ldr/test_ldr.py → ok; ring sheet reviewed twice)
Task 4: Ruling: chapter cards I and II open the `what` and `dark` scenes (first ~1.6 s) rather than separate script lines — keeps the 25-line script — cost: those VO lines start under a card.
Task 4: Ruling: scenes in science.OWN_KEYWORDS place their own labels; the renderer auto-draws keyword chips for other non-footage scenes.
Task 4: Ruling: motion smoothness check of dark→light→back deferred to the Task 6 STILLS/preview render (same renderer) — avoids a throwaway clip.
Task 4: complete (tests: ../.venv/bin/python ldr/test_ldr.py → ok; science_sheet.jpg reviewed)
Task 5: Ruling: GND wires drawn light grey (not black) in the pin map — black is invisible on navy — matches legend semantics, not Tinkercad colour.
Task 5: complete (tests: ../.venv/bin/python ldr/test_ldr.py → ok; lab_sheet.jpg reviewed)
Task 7: Ruling: VO script named ldr/ldr_vo.py (ad_motion/gen_vo.py shadows gen_vo); chunk mode used directly (margin history: full takes skip text) — cost: possible tone shift at the 3 chapter joins (masked by whooshes).
Task 2: step 5 — user approved script.json (2026-12-07)
Change (user request 2026-12-07): use real photos from Slide_LDR_Sensor.pptx where available — parts cards (6 photos on white plates), what (LDR photo), module (LDR photo + LDR module photo crop). Anatomy/how-it-works stay animated (pptx has diagrams, not photos). test_photos added (RED→GREEN).
Ruling: slide code screenshot uses "≥ 400" but the Tinkercad recording uses "≥ 200" — kept 200 to match what students watch being built — cost if wrong: mismatch with the slide handout.
Task 7: Ruling: chapter takes of ~800 chars skipped words (21 cps vs ~11 normal, 4 seeds rejected) — re-chunked to ≤400 chars (9 takes, joins only at scene boundaries); test_vo_chunks now enforces ≤400 — cost: more joins where tone could shift.
Task 7: Ruling: MAX_CPS lowered 19→15 for this lesson (clean takes 10.9–13.9; a 15.6 take was suspect) and one-line chunks are trimmed instead of split (split_vo.py crashed on K=0) — test_vo_single_line_chunk RED→GREEN.
Task 7: complete — 9 takes, seeds: chunk3=1236, all others 1234; chunk cps 10.9–15.0; total VO 191.3 s.
Task 8: complete — final 1920x1080@30, AAC, -16.8 LUFS, 4:16; contact sheet reviewed (steps 1–8 present, no slide/browser-chrome frames). tests: ldr/test_ldr.py → ok
Final: fixed VO ahead of footage in sim/tc_power — lines split at sentence pauses and placed at cue times (script "cues"); test_split_cues + test_cued_lines_fit RED→GREEN, suite ok; audio re-muxed (AUDIO_ONLY=1), video frames unchanged, -16.8 LUFS.
Final: fixed ldr_vo silently accepting a too-fast take — take_ok() + SystemExit listing rejected chunks; test_vo_rejects_fast_take RED→GREEN, suite ok.
Final: minor (deferred): tc_new/tc_resistor/tc_led first ring starts at 0.05 s inside the 0.4 s crossfade (tc_new "Create" ring visible only ~0.25 s).
Final: minor (deferred): tc_microbit ring 1 and tc_ldr ring 0 drift outside the footage window during pans (rings not clipped; test_edl checks only the click instant).
Final: minor (deferred): tc_microbit VO (4.4 s) ends before the breadboard ring at 6.1 s.
Change (user 2026-12-07): "resistance" = រេស៊ីស្តង់ everywhere (test_resistance_word); user rewrote lines 07, 08, 09 (typos ពន្លី→ពន្លឺ, មមក→មក fixed and flagged); chunk 06–09 split into 06–07 / 08–09 (395 chars was at the limit).
Change (user 2026-12-07): never crop original pictures — ldr_module crop replaced by the uncropped slide image (ldr_and_module.png); test_photos_uncropped enforces byte-identical assets + whole-image plates. Tinkercad footage zoom is an edit of the screen recording, not a photo.
Re-render 2026-12-07: chunks 1,2,3,8 re-recorded (seed 1234, 11.8–13.7 cps); suite ok; final 4:22, -16.7 LUFS, 1920x1080@30.
9:16 FB version (user 2026-12-07, full 4:22): style.set_canvas, footage.set_layout('v') with ring-following camera (954 px crop ≈ native), vertical.py layouts for 17 scenes, chip wrapping; tests test_vertical_* + test_chip_rows_wrap RED→GREEN. Ruling: cold_open exempt from the safe-area pixel test (full-bleed scenery) — labels still inside.
9:16 render complete: 1080x1920@30, 4:22, -16.7 LUFS, 37 MB; contact sheet reviewed.

## 9:16 fix (2026-12-07): circuit cut off in Tinkercad steps
- User: vertical Tinkercad view cut off important parts of the circuit.
- crop_box (vertical) now blends to a fixed whole-circuit frame V_CIRCUIT (1070,868,w880) when the 16:9 cam zoom >= 2.0..2.5 (wiring view); sim uses V_CIRCUIT_SIM (1070,820,w954, y 200-1440) so the readout panel (ph 240, 12 px from bottom) sits below the wiring rows.
- Test: test_vertical_shows_whole_circuit (RED -> GREEN), suite ok.
