# CSS Lesson 2: continue here

**Update 2026-12-26, 14:40: the new video is made and checked. Only step 4 is left (user watches it with sound).**
To continue, tell Claude: "read ad_motion/css/lesson2/CONTINUE.md and continue".

## What changed
- `script.json`: small voice text edits in lines 00, 02, 04, 06, 10, 11 (commit 4cca30f).
- New voice: `ad_motion/voices/maly1/css/lesson2/vo/00.wav` to `14.wav` (all 15 are new, 131 s in total).

## Done
- [x] `lab/review.py css/lesson2`: PASS (5 tests passed, 0 failed). No scene cue needed a change.
- [x] All scenes looked at in 16:9, plus 8 stills timed to the new voice: no problems found.
- [x] Voice files: volume and format are normal.
- [x] Old video (24 Dec) copied to `Lesson2_KH_v1.mp4`.

## To do
- [x] **1. Check that every voice line is complete.** The check was stopped before it gave any result.
      Listen to the endings of 03, 10 and 11 first: their sound stops more suddenly than the others (may be normal).
      `out/vo_report.txt` is from the OLD voice (24 Dec): do not use it.
- [x] **2. Render 16:9** (about 2:38 long), only if step 1 is good. It starts again from the beginning.
- [x] **3. Check the video:** size 1920x1080, length, sound, first frame, last line not cut off.
- [ ] **4. User watches it once with sound.**

Results: all 15 voice lines complete (low scores on 01, 06, 08, 09 are only English words written differently);
video 1920x1080, 2:38, sound -16.3 LUFS, tests 5/5. `Lesson2_KH_v1.mp4` was missing, so it was made again before the render.
The voice check is slow because the model has `use_cache=False`; with `generation_config.use_cache = True` it takes about 7 min.

## Commands (Git Bash)
Wait until no other render is running (a lesson 1 render was running at 11:20): two together are slow and fill the memory.

```bash
cd /d/SeksaaTech/khmer-tts/ad_motion
export PATH="$HOME/khmer-tools/fribidi/Library/bin:$PATH" PYTHONUTF8=1

# 1. voice check: prints one result per line. Slow here (no NVIDIA GPU was found):
#    it ran over 50 min without finishing while renders were also running.
../.venv/Scripts/python -u -m vo_style.asr_check css/lesson2 maly1

# 2. render (replaces Lesson2_KH.mp4; the old video is safe in Lesson2_KH_v1.mp4)
JOBS=5 ../.venv/Scripts/python -u css/lesson2/render_lesson2.py

# 3. check the file
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of csv ~/Documents/Videos/seksaahub/Video_Tutorials/CSS/Lesson2/Lesson2_KH.mp4
```

Voice check result: `tail` below 0.75 means the last words may be missing. Listen to that line before re-recording,
because the check often writes English words differently (css, style) and gives a low score by mistake.

If a line is re-recorded, copy the new wav into the `vo` folder with the same name, then do steps 1 to 4 again.

## Files
- Video folder: `C:\Users\USER\Documents\Videos\seksaahub\Video_Tutorials\CSS\Lesson2\`
- Scenes: `integration_scenes.py`; render: `render_lesson2.py`; tests: `test_lesson2.py`
