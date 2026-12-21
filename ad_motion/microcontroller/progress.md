# SDD ledger — plan: docs/superpowers/plans/2026-12-11-microcontroller-lesson.md
Ruling: no git repo — ledger lives here (microcontroller/progress.md), no commit steps; tests are plain-assert scripts as in capacitor/ — cost if wrong: none
Task 1: complete (assets copied, SOURCES.txt sha256; extension_board is RGB white bg -> part(key_white=True))
Task 2: complete (lab/test_lab_theme.py 7/7 passed). Ruling: step_flow loop arrow returns to step 2 (setup step runs once) — matches spec 'set P0 then repeat on/off' — cost if wrong: arrow redraw
Task 3: Ruling: parts may be enlarged up to 1.8x (lab_theme.UPSCALE_MAX, Lanczos + unsharp) — at native size the 474px micro:bit filled 25% of the frame; 2x crops checked and stay crisp — cost if wrong: soft boards; revert to 1.0 and accept small hardware. SPEC DEVIATION: flagged to user at checkpoint.
Task 3: Ruling: added Khmer subtitle bar to lab_theme (render_ldr has none; spec asks for one): line text split at ។, wrapped to ≤2 rows, timed by length; scenes keep content above sub_band() — cost if wrong: remove from apply().
Task 3: Ruling: micro:bit docks flipped 180° from below into the extension board slot (real orientation of the edge connector) — its printed labels read upside down in dock scenes; solo scenes show it upright.
Task 3: Ruling: 9:16 pins scene has no leader callout (board fills the width); the title chip names the pins.
Task 3: test frames rendered (out/test_frame_{h,v}_{title,pins,gpio}.png); lab 8/8, package 12/12 passed. CHECKPOINT: waiting for user approval of the look.
Task 4: complete (19 scenes; package 16/16, lab 8/8 passed; contact sheets h+v read and fixed: Flash/RAM titles on top, bits on dark pills, bigger parts, 9:16 spacing).
Task 4: Ruling: lesson has its own end card with contact.EMAIL_TECH — the shared res_scenes/lab.py end card shows EMAIL (SeksaaHub) + seksaahub.com — cost if wrong: none (test pins it).
Task 4: Ruling: LED lit during ON + following Wait steps (real blink), plan said "exactly in ON step" — cost if wrong: test change only.
Task 4: Ruling: step_flow orientation follows the canvas (horizontal 16:9, vertical 9:16), not the box shape.
User 2026-12-11: info@seksaatech.com correct for this lesson; leave earlier kit videos as they are (no re-render).
Task 4b: user drew the 3 wires by hand (micro:bit wire terminals sit at the BOTTOM EDGE of each gold pad, y≈pad+30px, not the hole — scripted clicks on the hole never snapped). Circuit: P0→220Ω→LED anode, cathode→GND.
Task 4b: complete — Tinkercad design 'micro:bit blink P0' (https://www.tinkercad.com/things/h5MNDiM7pau), Python text code hidden; 12 s clip -> assets/sim/blink.mp4 (crop 860x800, LED ON at 1.3 s + k). Ruling: blink loop step 0.25 s so LED is 0.5 s on / 0.5 s off like pause(500); 9:16 shows the sim instead of the photo rig. Tests 18/18.
Task 5: complete — vo_report: all chunks match the style (no STILL OFF).
Task 6: complete — Microcontroller_KH.mp4 (1920x1080) + _9x16.mp4 (1080x1920), both 2:15.3, audio mean -16 dB / max -1.4 dB; frame sheets every 8 s read. CLAUDE.md style 4 + memories updated. Final review: self-review (not a git repo; review-package needs git).
Fix 2026-12-11 (user: 0:33 transition not smooth): same-layout scenes share one push-in (lab_theme.zoom_at + GROUP_OF), RAM doesn't re-fade blocks, Flash re-powers before its cut, Title->Processor is a hard cut with in-scene glide (HARD_CUT_INTO). Added GPIO note 'P0 · P1 · P2: Digital + Analog in' (user asked; P3/P4/P10 also AIN; analog out = PWM only). Tests: lab 10/10, package 25/25.
Fix 2 (user: still flickering): subtitles moved out of scene draw into render_frame with their own 0.3 s line crossfade (also across hard cuts) + 0.18 s crossfade between sentence pieces; old render killed. Cut scan: no single-frame spikes left.
Fix 3 (user: labels off-screen/overlap, cuts 'drop'): label bookkeeping + test_labels_inside_canvas_and_not_overlapping in both lessons; monitor tag clamped; 9:16 flow/circuit labels moved; XF 0.45->0.8 with outgoing blur, subtitles 0.35 s.
