---
name: khmer-vo
description: Use whenever making or fixing a Khmer voiceover or video in this project - tutorial, lesson, kit explainer, ads, ad, promo, sale video, re-recording a part, or the user says the voice/tone/stress sounds off or inconsistent. Picks the Maly voice style (tutorial or ads) and records every chunk from that style's golden clip.
---

# Khmer voiceover with Maly styles

## 1. Pick the style from the user's words
| User says | Style | Sound |
|---|---|---|
| tutorial, lesson, explainer, kit video, មេរៀន | `tutorial` | soft, calm, documentary explaining |
| ads, ad, promo, sale, ផ្សាយពាណិជ្ជកម្ម | `ads` | serious sales tone, strong stress |
| neither, or both ("ad for the LED kit") | ask the user | |
| male voice, Dara, style 6 explainer | `explainer` (voice `dara`) | brisk, energetic male explainer; `VOICE=dara` |
| documentary, Jukeleang, slow deep serious male narrator | `documentary` (voice `jukeleang`) | slow, deep, serious; lines auto-mastered (vo_style/master.py); `VOICE=jukeleang` |
| "like the reference", Jukeleang ref, "the PlanIt voice", voice template | `documentary` (voice `jukeleang_ref`) | LOCKED TEMPLATE (user-approved 2026-12-15, golden = PlanIt promo 0:52 take): livelier stress, ~14 cps. Recorder does it all: takes picked by Praat f0 (never pitch-shift), studio master (de-hiss, gentle comp, -20 LUFS, look-ahead limit, no clipping), pauses > 0.7 s trimmed. In the video render mix with `vo_style.master.studio_mix` (plain gain -16 LUFS, no loudnorm/alimiter). See voices/jukeleang_ref/TEMPLATE.md; `VOICE=jukeleang_ref` |

`vo_style.styles.style_for(text)` does this mapping; `None` means ask (no match or both styles).

## 2. Script rules (check before recording)
- `script.json`: lines with `id`, `vo`, `chunk`; each chunk <= 400 chars.
- No ៖. Khmer terms from CLAUDE.md (រេស៊ីស្តង់, ចន្លោះទំនេរ, ភី/អិន, អិលអ៊ីឌី). English only on screen.

## 3. Record (from ad_motion/)
```
STYLE=tutorial ../.venv/bin/python diode/diode_vo.py          # any <pkg>_vo.py (goes through res_vo.main)
../.venv/bin/python -m vo_style.record <pkg> <name> <style>    # direct
CANDS=6 (default) takes per chunk.   ONLY=4  redo only chunk 4 (others kept)
```
- Voice identity = the style's reference.wav; every chunk also continues from the style's golden clip + transcript (prompt.wav/prompt.txt), so all chunks share one tone anchor.
- Do NOT chain chunks from the previous chunk's last line: tested 2026-12-09, it rushed every take to 15-16 chars/s with no pauses.
- Each take is scored on pitch, speed, level, pauses AND intonation (semitone range/SD) against the style.
- Flagged (f0 > 6% off, range < 75% of style = flat, speed > ±12%, pause > 0.8 s, > 15 chars/s) -> up to 2 automatic re-records of that chunk, total extra takes <= one first pass.
- Every take is also checked for complete wording (user 2026-12-16: VoxCPM sometimes stops before the last words of a
  chunk; silence checks miss it). `vo_style/asr_check.py` transcribes the last 7 s with a Khmer speech-to-text model
  (seanghay/whisper-small-khmer-v2) and matches it to the script ending -> flag `missing end words` + auto re-record.
  Also `cut ending` (take stops mid-sound). Verify a finished package: `-m vo_style.asr_check <pkg> <voice>`
  (tail < 0.75 = words missing). ASR_CHECK=0 turns it off (unit tests only).
- Output: `voices/maly/<name>/vo/<id>.wav` (renderers unchanged) and `<pkg>/out/vo_report.txt`.
- Run long recordings in the background.

## 4. After recording
- Read `vo_report.txt`. If it says STILL OFF, tell the user which chunk (and its timestamp in the video) before rendering; offer `ONLY=<k>` with a new seed.
- The report ends with the words check on the FINISHED line files: `all lines say their whole text` or
  `MISSING WORDS: lines [...]`. Never render with MISSING WORDS: re-record that chunk (`ONLY=<chunk>`, new seed) first.
  After rendering, re-check anything doubtful with `-m vo_style.asr_check <pkg> <voice>` (tail >= 0.75 = complete).
- When the user names a part that sounds off, map the timestamp to its chunk and redo with `ONLY=<k>`.
- Back up an existing `voices/maly/<name>/vo` (copy to `vo_vN`) before re-recording a finished video.

## Don't
- Don't render a video whose report says MISSING WORDS or whose line files end mid-sound (user 2026-12-16: "make sure
  there are no more chopping without complete sentences"). Line gap in the LDR/clean engine is PAD 0.7 s.
- Don't use REF_WAV / TARGET_F0 / TARGET_CPS for Maly (that was the manual fix this replaces; still valid for male/coach only).
- Don't record line by line or per-line voice design: it changes the voice.
- New style? Add a golden clip + preset under `voices/maly/styles/<style>/` (see `vo_style/build_presets.py`) and add it to `STYLES`/`KEYWORDS`.
