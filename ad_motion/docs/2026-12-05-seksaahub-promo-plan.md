# SeksaaHub Promo Implementation Plan

> **For agentic workers:** executed inline (superpowers:executing-plans). Not a git repo: no commits.

**Goal:** Render `ad_motion/SeksaaHub_Promo_4x5_KH.mp4` (~70s, 4:5, Khmer Maly VO) from the approved design.
**Architecture:** New `ad_motion/seksaahub/` (script.json, scenes.py, test_promo.py). Reuses `margin/scenes.py` primitives
(overriding brand globals: LOGO, colours, STEP_COLORS) and `margin/render_margin.py` (main() gets script/scenes/vo_dir/out params).
VO via `margin/gen_vo_best.py` with `SCRIPT_DIR` + `CHUNKS` env.
**Spec:** `ad_motion/docs/2026-12-05-seksaahub-promo-design.md`

## Global Constraints
- 1080×1350, 30fps, Maly best-of-3 per section, `match_level` + `VOICE_FX` mastering, total ≤ 118s.
- VO brand = "សិក្សាហាប់"; screen = "SEKSAAHUB". No CRM claims (moved to Upvia).
- Upvia margin video must still render unchanged (its tests stay green).

## Review Focus
1. Shared-primitive changes breaking the margin video → run all margin tests after every shared edit.
2. Downloaded logo (webp, possibly transparent/dark) → check on light and dark backgrounds.
3. Long Khmer lines (07 AI beat) → caption fits ≤3 rows (test).
4. Single-line VO chunk → copied without split (already handled).
5. Step dots with 4 steps instead of 6 → render check.

### Task 1: Brand assets: download logo to `seksaahub/assets/` (own dir), sample palette, make the primitives brand-pluggable
(`step_dots` count from `len(STEP_COLORS)`; render `main()` params; gen_vo_best `SCRIPT_DIR`/`CHUNKS`). Test: margin tests green.
### Task 2: `seksaahub/script.json` (11 lines, scene keys `chaos broken does teach assess track collaborate ai who proof endcard`) + test.
### Task 3: `seksaahub/scenes.py` scenes + `test_promo.py` (all scenes draw, captions fit, 4 step dots); stills review.
### Task 4: VO (chunks [00,01,02],[03,04],[05,06],[07],[08,09,10]) → render → contact sheet + loudness check → copy to
`/Users/sareuon/Documents/Videos/seksaahub/` + `seksaahub/fb_post.md`.
