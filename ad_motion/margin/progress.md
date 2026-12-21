# SDD ledger — plan: ad_motion/docs/2026-12-05-upvia-margin-video-plan.md
Ruling: no git repo — skip worktree/sdd scripts/commits; ledger kept here — cost if wrong: no rollback history (Seksaa files untouched by design).
Pre-flight: T1 script.json scene keys → T4 SCENES keys (match); T1 SCRIPT env/out dir → T3 VO_DIR voices/maly/margin/vo (match); T2 primitives → T4 (match).
Task 1: Ruling: palette sampled from jc20 frame: CREAM(247,246,245) GREEN(8,155,115) DARK(12,42,30) CAPTION_BG(30,58,46) BLUE(40,124,253) CORAL(240,95,90 from frame t=40) glows green(174,215,192) blue(176,201,236) — cost if wrong: slight colour mismatch.
Task 1: Ruling: logo 170x80 keyed from video frame (no source file) — endcard upscales it, may look soft; cost: replace with real logo file.
Task 1: complete (tests: margin/test_script.py → ok; logo checked on light+dark)
Task 2: Ruling: font has no ExtraBold → Bold; caption bar width 960 (JC frame) not 984 — within test limit.
Task 2: complete (tests: margin/test_scenes.py → ok; primitives.png compared to JC frame)
Task 3: Ruling: one-take for whole script skipped ~25% of text (22.7 chars/s, stopped at 248/4096 steps) → 5 one-take chunks per section, same seed/ref, pace check ≤19 chars/s (got 12–15) — cost if wrong: small tone shift at section boundaries (which coincide with scene changes).
Task 3: Ruling: video ~72s, not spec's 95–110s target — natural VO pace; still meets <2 min — cost: none expected.
Task 3: complete (5 chunks, cuts within 0.6s of expected)
Task 4: Ruling: fixed tofu ▲ (polygon) and phone overflow after stills review.
Task 4: complete (tests: test_render.py, test_scenes.py, test_script.py → ok; stills reviewed)
Task 5: complete (1080x1350 30fps, 71.7s, audio present; contact sheet reviewed)
Final review: self-review (no separate reviewer — visual output checked via stills + contact sheet)
v2: Ruling: chained continuation rejected (flattened pitch range to 28, level drift +7 dB) → best-of-3 per section + per-line loudness match + compression/EQ. Six margins per user. 99.3s.
v3: explanation fixes (waterfall wording 'ដកបន្ថែមទៀត', Operating = all operating costs before interest & tax, running-total captions, margin definition). Regenerated chunks 0,2,3,4 best-of-3. 105.6s.
