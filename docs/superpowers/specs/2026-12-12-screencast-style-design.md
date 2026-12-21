# Motion style 5 `screencast`: automatic MakeCode (then Scratch) tutorial videos

## Intent
Seksaa Tech will publish many short block-coding tutorials (MakeCode micro:bit first, Scratch later) for kids 7-15.
Two hand-made references exist: `ad_motion/Jumping Game.mp4` (Scratch, 3:06) and `ad_motion/Logic With Microbit.mp4`
(MakeCode, 2:22). The user wants that look as a reusable style so new videos are generated, not recorded by hand
(chosen 2026-12-12: approach A, fully automatic, MakeCode first).

## What the references do (the look to keep)
- Opens on the finished result running (rabbit jumping / micro:bit icons), then builds it step by step.
- Full-screen screencast of the real editor; punch-in zooms on the block being dragged or the category clicked.
- Hand-drawn red circles around what to click; playful stickers (thinking emoji, surprised cat) at "why?" moments.
- Seksaa logo badge top-right all the time; voice-over with 2-4 s pauses between steps; 16:9 only.
- Weak spots to fix: no 9:16, tiny text while zoomed out, idle mouse wandering, off-centre zooms.

## Goals
1. A package per video (`ad_motion/<pkg>/`) built from two approved texts: `script.json` (Khmer VO lines, Maly
   `tutorial` style, same rules as every video) and `steps.json` (what the editor does during each line).
2. A Playwright driver that performs the steps in the real MakeCode editor with a visible, smoothly moving cursor,
   records the page at a fixed 1920x1080 layout, and logs every action with its time and on-screen rect.
3. A renderer (new style 5 `screencast`) that cuts the recording to the VO timing and adds: auto zoom that follows the
   action rects, red hand-drawn circles, stickers, logo badge, result-first intro, end card (contact.EMAIL_TECH).
4. Both 16:9 and 9:16. In 9:16 the frame follows the focus rect at a readable zoom; the simulator is shown as an inset
   when it matters.
5. Checks: after each step the driver confirms the block is in the workspace; at the end the program's JavaScript
   (MakeCode's JS view) must equal the expected code in `steps.json`. `lab/review.py`-style review + contact sheets
   before recording VO.
6. A project skill `.claude/skills/screencast-video/` and CLAUDE.md entry: "style 5 screencast" keywords
   (scratch, makecode, block coding, screencast) and the workflow.

## Non-goals
- Scratch in the first version (phase 2, same step format with a Scratch driver).
- Editing human-recorded footage (approach B was not chosen).
- Subtitles (the references have none; same rule as lab videos).
- Real hardware footage.

## Anti-goals (a failure even if it runs)
- Robotic look: instant teleporting blocks, jittery or linear mouse moves, zooms that cut off the target.
- Text too small to read on a phone in 9:16.
- Wrong program: the code on screen must really run (simulator shows the claimed result).
- Third-party meme images (the cat in the reference): use our own sticker set (drawn/emoji-style, license-safe).

## Constraints
- Voice: Maly via `vo_style`, `tutorial` style; script accepted by the user, then auto review, then record (CLAUDE.md).
- Contact only from `ad_motion/contact.py` (EMAIL_TECH for Seksaa Tech kids videos).
- Reuse the persistent Playwright profile (`lab/tinkercad_rec.py page()`), the CDP screencast recorder
  (`record(..., viewport=(1920, 1080), prep=...)`) and the render engine conventions (render_ldr R, both formats).
- MakeCode is a public web app (makecode.microbit.org); no sign-in needed. Projects start from a clean "New Project".

## Approaches considered
- **A. Fully automatic driver + renderer (chosen).** No human recording; consistent; both formats. Cost: drag
  automation per editor. Feasibility checked 2026-12-12: real mouse drag of `show icon` from the Basic flyout into
  `forever` snaps correctly; flyout blocks and workspace blocks are readable from the DOM with their rects.
- B. Effects skill on human recordings: quick, but the user keeps recording every video.
- C. Real editor for the run, blocks drawn by our own animation: cheap but not a real screencast.

## Decided how
- `steps.json` actions (MakeCode): `new_project`, `category <name>`, `drag <block text> -> <target>` (target = a
  workspace block + input, e.g. `forever.body`, `if.condition`, `if.then`, `if.else`), `set_field <block> <field>
  <value>` (dropdowns, icon picker, numbers), `add_else`, `run`, `press <A|B|logo|shake>`, `wait <s>`, plus
  presentation hints per step: `zoom`, `circle`, `sticker <name>`. Each step belongs to a script line id.
- Cursor: injected DOM cursor that follows Playwright mouse moves (the screencast does not capture the OS cursor);
  moves are eased curves at human speed; a click ripple on press.
- Recording: one continuous take of the whole build; `events.json` logs t, action, rects. The renderer maps each
  script line to its events and stretches/holds the footage (freeze frames) to the VO length.
- Intro: a second short recording of the finished program running in the simulator (and pressing the input).

- Block names in the voice (my call, from the user's C/C++ spellings សេតអាប់ / លូប / វ៉យ / ព្រិន): the editor stays
  English; Maly says block and category names as Khmer transliteration (forever = ហ្វរអេវើ, show icon = សូអាយខន,
  logo is pressed = ឡូហ្គោត្រូវបានចុច…), and the meaning in Khmer when a block first appears. No captions: the
  English name is already on screen in the editor. Spellings go in a term list per package; the user edits the script.
- Other builder calls: editor language English; badge = Seksaa Tech logo (assets/seksaa_logo.jpg); when an action
  takes longer than its line the footage is sped up to 2x max, then the next line waits; record at 30 fps;
  reuse the Tinkercad Chrome profile; `steps.json` is shown to the user together with the script.

## Left to the builder
- Exact zoom curve and 9:16 framing rules (must pass the label/safe-area tests like lab videos).
- Sticker set design (5-8 stickers: thinking, wow, check, idea, oops), drawn in our style.
- How to resolve block/target rects robustly (DOM text + Blockly SVG), retries, and the JS equality check.
- Pilot: remake "Logic With Microbit" (forever + if logo is pressed then show icon heart else show icon small heart),
  ~2 min, both formats; then write the skill from what the pilot needed.
