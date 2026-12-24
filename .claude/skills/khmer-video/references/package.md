# Package files

`ad_motion/<pkg>/`, one short name used everywhere (folder, voice folder, Colab `PACKAGE`).

| File | What |
|---|---|
| `brief.*` | the user's text, never edited |
| `script.json` | the approved lines |
| `<x>_scenes.py` | one drawing function per scene; `SCENES` maps names to functions |
| `render_<pkg>.py` | hooks the scenes into the engine `ldr/render_ldr.py`; output path; durations |
| `sheet.py` | contact sheets for `lab/review.py` (called with `VERTICAL=0`, then `1`; prints `.png` paths) |
| `test_<pkg>.py` | layout and script tests |

## Copy from
| Want | Start from |
|---|---|
| style 1 clean | `html_tags/` (older, has 9:16 too: leave that part out) |
| style 2 bright, 16:9 only, song under the voice | `js_programming/` |
| style 4 lab | `prog_intro/`, `microcontroller/` |
| style 6 quantum | `elec_units/` (own engine) |
| style 7 sync | `iinvited_web/` |

Check that the folder still exists. Reuse helpers, but draw what this lesson needs.

## script.json
```json
{"id": "00", "scene": "title", "chunk": 0, "vo": "ខ្មែរ...", "screen": "what is shown", "keywords": [["ពាក្យ", "English"]]}
```
- ids `00`, `01`... in order; one scene per line, no scene used twice (cues are looked up by scene).
- Lines with the same `chunk` are recorded together: max 400 characters, one topic per chunk.
- `vo`: Khmer letters, no `៖`. On trial since `js_intro` (user 2026-12-24): a word that is hard to spell in Khmer may stay
  English if it is a keyword of that line, e.g. `["Login", "Login"]`; the review rejects any other English word. Each keyword's Khmer must appear in that line's `vo`.
- `screen`: write English terms in English here too; it is what the user approves.
- Length estimate: characters / 14 = seconds, plus 0.7 s per line and the scene's `HOLD`.

## Scenes
- `fn(img, lt, dur)`: `lt` = seconds into the scene. Draw from `lt` only, because frames are rendered in parallel.
- `at(scene, phrase, dur)` = when the voice says the phrase. Time every pop with it, never with fixed seconds: the length
  changes when the real voice arrives. The phrase must be in the line word for word.
- `HOLD[scene]` adds reading time after the voice (code, lists, logo).
- Frame 0 is the finished first shot: no fade, no pop-in.
- If a card waits for its word, show its empty place first, so the scene never starts blank.
- Write text through the helpers that fill `NOTES`; the tests use it to find overlaps, cut-off text and missing glyphs.
- English terms are drawn in English, never in their Khmer voice spelling (SKILL.md, step 2). `html_tags` is older than
  this rule and shows words like ថេក on screen: copy its code, not its labels.
- Khmer goes through `B.text` / `font` (Raqm). Code uses the mono font, which has no Khmer.
- Half-transparent shapes go on their own layer, then `alpha_composite`.
- The corner logo is drawn once on the finished frame by the renderer, not in a scene, and is hidden on the logo ending.
- Name languages and tools in text; do not draw other companies' logos.

## Render file
- The engine adds a music bed by default. For your own song, or none, replace `R.music` (see `bed()`, `song()`,
  `pops()` in `js_programming`; `NO_MUSIC=1` = pops only). The engine lowers it while the voice speaks. Log the song and its
  license in `assets/SOURCES.txt`. New sound on a finished video: `AUDIO_ONLY=1`, no new render.
- 16:9 only is the default (as in `js_programming`): stop with a clear message on the other `VERTICAL`, and let `sheet.py` use review's second call for other
  moments of the same scenes.
- Workers start fresh on Windows, so every engine override must run at import, not under `__main__`.
- `sheet.py` and slow tests: draw scenes in parallel with `ProcessPoolExecutor` (seconds instead of minutes).
