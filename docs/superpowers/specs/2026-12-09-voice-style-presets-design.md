# Voice style presets + chained chunks (Maly VO) — design

**Approved approach:** A (chosen in chat 2026-12-09). B (per-line written director notes) is an optional later experiment.

## Intent
Two problems with Maly's Khmer voiceover, as the user put them:
1. **The voice is not consistent from part to part.** Each ≤400-char chunk is recorded fresh from the same reference, so the tone can reset. For example, the Diode video "broke" at 01:27 because one chunk came out high and flat.
2. **Each kind of video needs its own delivery.**
   - When the user says **"tutorial"**, Maly should sound soft and calm, like a documentary or someone explaining.
   - When the user says **"ads"**, Maly should sound serious and sales-like, with strong stress.
   - The user should not have to tune this by hand each time.

Success means:
- the user listens to a new video once and does not hear any part where the tone jumps;
- the delivery matches the word they used.

## Goals
- A named **style preset** for each kind of video. Each preset has:
  - a golden Maly reference clip in that style;
  - target numbers: median pitch, pitch spread (semitone SD and 5–95% range), speed in chars/s, level, and maximum pause.
- **Chained chunks.** Every chunk after the first continues from the previous chunk's audio, using VoxCPM2 continuation mode (`prompt_wav_path` + `prompt_text`), so the tone carries across chunk boundaries.
- **Whole-video consistency check** after recording:
  - every chunk is measured against the preset and against the rest of the narration;
  - a drifting chunk is re-recorded automatically, with a bounded number of rounds;
  - a short report says what was redone and what still looks off.
- A **project skill** that maps the user's words to a preset, so "make a tutorial…" or "make an ad…" picks the right style without being asked:
  - tutorial / lesson / explainer → `tutorial`;
  - ads / ad / promo / sale → `ads`.

- **Loads automatically in every new Claude session in this project.** The user must never have to re-explain it (user requirement, 2026-12-09). Three pieces make this work:
  - **Project `CLAUDE.md` (new)** at `/Users/sareuon/Projects/khmer-tts/CLAUDE.md`. It is read at every session start and holds the standing VO rules:
    - always record through the style pipeline;
    - which word maps to which style;
    - ≤400-char chunks;
    - the Khmer term rules (resistance, hole, photon, p/n, LED);
    - no ៖;
    - always produce 16:9 and 9:16;
    - read the contact info from `contact.py`.
    - It links to the skill and to this spec.
  - **Project skill** at `.claude/skills/khmer-vo/SKILL.md`. Claude Code discovers it at startup. Its description triggers on making a video or voiceover, tutorial, lesson, ads or promo.
  - **Auto-memory.** The existing `maly-voice-reference` memory is updated to point at the presets, so it no longer prescribes the manual REF_WAV/TARGET_* steps.

## Non-goals
- No change to how scenes are drawn or rendered. Scene management is a separate, later piece of work.
- No new TTS engine. Azure Khmer neural voices were rejected because they sound robotic and are not Maly.
- No per-line written style notes. That is approach B.

## Anti-goals
These outcomes count as failure even if the code works:
- Maly stops sounding like Maly. A style must change delivery, not identity.
- Continuation causes skipped or repeated words. The existing speed guard (reject >15 chars/s) and the stall guard must still apply.
- The user has to set environment variables by hand to get a consistent result. The REF_WAV/TARGET_* dance from the Diode fix is exactly what this replaces.

## Constraints
These are carried over from earlier videos:
- Keep each continuous take ≤ ~400 chars.
- Keep CANDS candidate picking.
- Keep fixed seeds, so runs are reproducible.
- Output stays per-line wavs in `voices/<voice>/<name>/vo/<id>.wav`, so the LDR/resistor/LED/diode renderers don't change.
- No ៖ in the voice text.
- Existing scripts (`script.json` with chunk grouping) must keep working.

## Approaches considered
- **A. Style presets plus chained chunks plus an automatic consistency check (chosen).**
  - Uses features the model already has, keeps Maly's identity, and replaces manual re-take tuning.
  - Recording is a bit slower, because chunks are recorded one after another.
- **B. A plus per-line director notes such as "(calm, explaining)".**
  - Earlier tests showed VoxCPM2 text style prompts change the voice itself.
  - Deferred as an experiment.
- **C. Switch to Azure km-KH (Sreymom/Piseth) with SSML.**
  - It is consistent and controllable, but robotic and not Maly.
  - Rejected.

## Decisions
- **Tutorial golden clip:** the Diode 01:10 chunk (`diode/out/ref_chunk5.wav`, 16.8 s). The user named it "clean and best".
  - Its transcript is known (Diode `script.json`, chunk 5).
  - Targets: f0 ≈198 Hz, 13.9 cps, rms ≈−26 dB, semitone range ≈12.3.
- **Ads golden clip:** the original Maly ad clip (`voices/maly/reference.wav`, 17 s, from the Upvia ad).
  - Its targets are measured from the clip itself.
  - There is no transcript, so it is reference-only.
- Golden clips are copied into one place (`voices/maly/styles/<style>/`) together with the preset numbers, so presets don't depend on video folders.
- **Chaining:**
  - Chunk 0 is cloned from the preset reference only.
  - Chunk n>0 uses the preset reference plus continuation from the **last line** of chunk n−1 (its wav and text), not the whole chunk, to keep the prompt short.
  - The chosen take of chunk n−1 must be final before chunk n is recorded.
- **Consistency check (my calls, tune if needed):** a chunk is flagged when any of these is true:
  - median f0 is more than 6% from the narration median;
  - its semitone range is below 75% of the preset range (too flat);
  - its speed is outside ±12% of the target;
  - a pause is longer than 0.8 s.
- **Re-recording:**
  - Up to 2 automatic re-record rounds per flagged chunk.
  - A re-recorded chunk invalidates every later chunk's continuation, so later chunks are re-recorded too.
  - What still fails after that is listed in the report for the user.
- **Candidate score:** the existing pitch/speed/level/stall score, plus an intonation term (semitone SD and range distance to the preset). The Diode fix showed the auto pick needs this.
- **Existing videos are not re-recorded.** The new presets apply from the next video on.

## Calls settled after the builder check (Claude's calls, user may override)
- **Ads speed and pause targets.** The Maly ad clip has no transcript, so its speed can't be measured directly.
  - Take pitch, pitch spread and level from the clip.
  - Take speed and pause from the iInvited ad VO takes (`voices/maly/iinvited*/`), whose script text is known.
- **Presets are keyed by voice + style** (`voices/<voice>/styles/<style>/`).
  - Only `maly/tutorial` and `maly/ads` exist for now.
  - Other voices (`male`, `coach`) keep the current path until they get presets. The old `TARGETS` and env overrides stay for them only.
- **A style is required.**
  - The shared entry point fails loudly when no style is given.
  - The skill asks the user when their words match neither keyword list. Kit explainers count as `tutorial`.
- **The preset is the anchor.**
  - Each chunk's median f0, range and speed are checked against the preset targets, not only against the narration's own median.
  - This way a whole narration that drifts off-style is caught too.
- **Re-recording budget.**
  - A flagged chunk gets up to 2 rounds.
  - Later chunks that are redone because of it get one normal CANDS pass each, with no rounds of their own.
  - If a chunk still fails, its best take is kept, later chunks continue from it, and it is listed in the report.
  - Total extra recording is capped at about 2× the first pass.

## Left to the builder
- Module layout under `ad_motion/`. Either:
  - a shared `vo_style/` package that `res_vo.main` delegates to; or
  - an extension of `res_vo`. Prefer one shared entry point that every video package calls with a style name.
- Exact score weights.
- The exact wording of CLAUDE.md and the skill. Keep CLAUDE.md short, since it loads every session; put the details in the skill.
- Tests: preset loading, keyword→style mapping, the flagging rules on synthetic profiles, and that continuation inputs are the previous chunk's last line.

## Change after building (2026-12-09)
- **What failed:** chaining from the previous chunk's last line failed the end-to-end test.
  - Every chained take rushed to 15–16.6 chars/s with almost no pauses.
  - 4 of the 7 chunks were still off after re-records.
- **What replaced it:** every chunk continues from the **style's golden clip and its transcript**.
  - Measured on 3 seeds of chunk 3, pitch stayed at 189–197 Hz and speed at 13.2–13.9 cps.
  - Reference-only takes spread from 188 to 207 Hz.
- **What follows from that:**
  - All chunks share one tone anchor and are independent of each other.
  - A re-record redoes only the flagged chunk, and `ONLY=k` redoes only chunk k.
- **Ads golden clip:** the shipped iInvited "secure" ad lines 00–03 (`lines/`, text known), joined into about 18 s.
  - Its targets are f0 201, 13.5 cps and 10.2 st range.
  - The Upvia Maly clip stays as the voice-identity reference.
  - That ad's one-take `vo/` split was not used, because the take skipped words (about 23 cps).
