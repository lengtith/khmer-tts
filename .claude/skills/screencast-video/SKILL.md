---
name: screencast-video
description: Use when making a Seksaa video that records a web tool's screen - MakeCode micro:bit, Scratch, or a Tinkercad build tutorial (motion style 5 `screencast`, "like Logic With Microbit / Jumping Game"). Automatic: Playwright builds the project from steps.json with a visible cursor, the renderer adds zoom, red circles, stickers, logo, Maly voice, 16:9.
---

# Style 5 `screencast` (real editor screen recording)

Use for block-coding / tool tutorials where the real editor IS the video (MakeCode + Scratch built; Tinkercad driver
next, same interface). C/C++ lessons stay style 4 `lab` with Tinkercad clips.
Reference look: `ad_motion/Logic With Microbit.mp4`, `ad_motion/Jumping Game.mp4`. Pilot packages: `ad_motion/mk_logic/` (MakeCode), `ad_motion/sc_jump/` (Scratch).

## Rules
- Same browser profile + Seksaa account for every tool (seksaathinkercatseksaa@gmail.com); MakeCode/Scratch need no
  sign-in to record. Never type/store passwords; never "Sign in with Google" in the automated window.
- Workflow (CLAUDE.md): script.json + steps.json shown to the user and accepted -> recording -> `lab/review.py <pkg>`
  PASS (look at the sheets) -> Maly VO (`khmer-vo`, style tutorial) -> render 16:9 only (user 2026-12-24; 9:16 only if asked).
- Editor stays English; Maly says block/category names in Khmer letters (forever = ហ្វរអេវើ, Logic = ឡូជីក,
  Input = អ៊ីនផុត, Basic = បេស៊ិក, show icon = សូ អាយខន, if/else = អ៊ីហ្វ/អែលស៍, simulator = ម៉ាស៊ីនក្លែងធ្វើ).
- No subtitles. Stickers only from our own set (thinking, wow, idea, oops, check).

## Package recipe (copy mk_logic/)
1. `script.json`: lines `{id, scene, chunk, vo, keywords}`; scene = `intro` (finished program running, first line),
   `build` (one per step group), `outro` (last line, end card). Chunk <= 400 chars, no ៖, no Latin.
2. `steps.json`: `{"tool": "makecode", "project": ..., "expect_js": "<exact MakeCode JS>", "intro": [...], "steps": [...]}`.
   Actions (`do`): `category {name}`, `drag {block, to}` (to = `"<block label>.<body|condition|then|else>"`),
   `set_field {block, field, value}` (block may be `"show icon@2"`; value = picker title or data-value like
   `IconNames.SmallHeart`), `point {block}` (explain an existing block), `run`, `press {input: A|B|logo|shake}`,
   `wait {s}`. Per step `show`: `zoom`, `circle`, `sticker`. Every build line needs a recorded step.
   Block labels = the block's own texts in reading order, e.g. `if true then else`, `logo is pressed`, `show icon`.
   Scratch (`"tool": "scratch"`, `"expect_code"` = JSON from the driver's get_code, copy it from a live build):
   extra actions `backdrop {name}`, `sprite_add {name}`, `sprite_select {name}`, `sprite_delete {name}`;
   drag `to` = `"<block>.next"` (end of that stack), `"<block>.body"`, `"<block>.condition"`, or `"workspace@x,y"`
   (hat blocks; CSS px); `set_field {block, field: <index>, value}` (numbers typed, menus chosen by text);
   `run` = green flag; `press {input: space|up|...}`. Labels may use `*` for a value Scratch fills in
   (`go to x: * y: *`); name dropdown blocks exactly (`touching mouse-pointer ?`, not `touching * ?`).
   Live check: `../.venv/bin/python screencast/live_scratch_driver.py <outdir>` (builds Jumping Game).
3. Copy `render_mk_logic.py`, `mk_logic_vo.py`, `sheet.py`, `test_mk_logic.py`, `chain.sh`; rename; set output dir
   `Video_Tutorials/<Name>_Video/<Name>_KH(.|_9x16).mp4` (the render file creates the folder).

## Commands (from ad_motion/)
```
../.venv/bin/python screencast/steps.py                     # (validate via the package test)
../.venv/bin/python screencast/mk_record.py <pkg> --intro   # live: build.mp4/json + intro.mp4/json; fails if JS != expect_js
../.venv/bin/python <pkg>/test_<pkg>.py
../.venv/bin/python lab/review.py <pkg>                     # look at the h_ sheets
<pkg>/chain.sh                                              # VO (tutorial) -> render 16:9 (stops on STILL OFF);
                                                            # older chain.sh files also render 9:16: drop the VERTICAL=1 line in new ones
```
Live driver check: `../.venv/bin/python screencast/live_mk_driver.py <outdir>` (builds the logic program, prints JS).

## How it works (when something breaks)
- `screencast/mk_driver.py` (+ `mk_dom.js`): no Blockly API on the page; block rects/labels from the SVG DOM, drops
  verified by DOM parent; toolbox scrolled until the block is visible; CDP layout 1920x1080; dialog check before rec.
- `mk_record.py`: one take; events `{t0, t1, line, do, rect, src, show}`; PAUSE 0.9 s after each action.
- `timeline.py`: each build line = footage from its first action - 0.8 s; plays <= 2x, else the line lengthens.
- `sc_theme.py`: camera (16:9 wide unless zoom; panels always follow; holds 0.6 s; moves never start before their line),
  circle, stickers, badge. 9:16 = action panel (top) + simulator panel (bottom).
- `sc_scenes.py`: intro/build/outro scenes; frame cache keyed on the clip (re-record is safe).
- Tests: `screencast/test_*.py` (pure) + package test. Ledger of decisions: `screencast/LEDGER.md`.
