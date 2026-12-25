---
name: khmer-video
description: Make a Khmer lesson or explainer video end to end in this project - from a lesson text to script.json, animated scenes, review, Maly/Dara voice and the final MP4. Use whenever the user wants to make, create, continue or fix a video, lesson, tutorial or explainer, gives a lesson text (often temp/*.md), says "read this script", "accept the script", "build the scenes", "I copied the voice", "render it", or asks what the next step of a video is - even if they never say "skill" or "video". For recording a web tool's screen (MakeCode, Scratch, Tinkercad) use screencast-video instead; for voice-only work use khmer-vo.
---

# Khmer video, from lesson text to MP4

CLAUDE.md holds the rules (terms, styles, formats, brands) and wins over this file. This skill is the order of work.
The user approves the script, listens to the voice and watches the video; everything between is your job.

## 0. Where are we?
Work from `ad_motion/`. If the package exists, start with its status; it prints the stage and what is missing:

```
<python> ../.claude/skills/khmer-video/scripts/status.py <pkg>
```

`<python>` is `../.venv/bin/python` (Mac/Linux) or `../.venv/Scripts/python` (Windows). On Windows put these in front of
every command, because without FriBiDi Khmer vowels are drawn in the wrong place and nothing reports an error:

```
export PATH="$HOME/khmer-tools/fribidi/Library/bin:$PATH" PYTHONUTF8=1
```

No `.venv` or FriBiDi: follow "Set up your PC" in README.md (four packages are enough, not the full `yarn install`).

## 1. Read the text and settle the choices
Summarise the lesson, then list what clashes with CLAUDE.md or is factually wrong. Ask only what the user has not said, in
one message, with a recommendation for each:
- motion style (1 clean, 2 bright, 3 cinematic, 4 lab, 6 quantum, 7 sync)
- voice (Maly `tutorial` is the default for lessons; Dara for Arduino / micro:bit)
- format: 16:9 only (user 2026-12-24). Do not ask; add 9:16 only if the user asks or a CLAUDE.md ad rule says so
- music (say what happens to pops and whooshes too)

An ad also needs `purpose.json` and a look no earlier ad used: read those CLAUDE.md sections first.

## 2. Script, then stop
- Keep the user's file unchanged as `<pkg>/brief.*`; write ours as `<pkg>/script.json` (format: references/package.md).
- Search older `*/script.json` for how a term was spelled before inventing one; the user approved those.
- **English words stay English on screen** (user 2026-12-23). When the voice text spells an English word in Khmer letters,
  the screen shows the English word itself, because students must recognise it in real code and tools:

  | Voice (`vo`) | Screen |
  |---|---|
  | ប្រូក្រាមមីង | Programming |
  | ចាវ៉ាស្គ្រីប | JavaScript |
  | កូដ / កូដម៉ាស៊ីន | Code / Machine Code |
  | អាទ្រីប៊ួត | Attribute |

  Never put the Khmer spelling on screen, not even beside the English. Real Khmer words stay Khmer (ការណែនាំ, គេហទំព័រ) and may
  have a small English label. So do everyday loanwords that are not lesson terms (នំសាំងវិច, ប៊័រ). Mixing is fine:
  "តើ Programming គឺជាអ្វី?". Unsure about a word: ask when you show the script.
- Show every line in a table (voice, screen) and list apart: new spellings, words you changed, facts you fixed.
- **Wait for the user to accept.** They often edit it, and a recording of a wrong script is wasted.

## 3. Scenes and review
Read references/package.md, copy the closest package, build the scenes, then:

```
<python> lab/review.py <pkg>
```

PASS only means that text fits and terms are right. Open every sheet and look, since most real faults are visual:
- a face, object or picture that says the wrong thing (a "confused" face that looks angry)
- a scene that starts or ends almost empty; bodies cut off in mid-air; text too small to read on a phone
- an English term written in Khmer letters on screen (step 2)
- facts in the art: code that would not run, wrong order, wrong part

Look closer at any moment (scene name @ share of its length), then fix and review again:

```
<python> ../.claude/skills/khmer-video/scripts/look.py <pkg> <out.png> title@0 define@0.6 outro@0.95
```

Tell the user the result, the estimated length, where the sheets are, and any on-screen text that was not in the script.
Do not render a video, not even a preview, until the voice exists, unless the user asks for one.

## 4. Voice
- **GPU here:** use the `khmer-vo` skill.
- **No GPU:** the user records in Colab (README step 3). Colab reads GitHub, so the package must be pushed first. Ask
  before committing or pushing; stage only `<pkg>/`. Give them the notebook link, `PACKAGE`, `VOICE`, `STYLE`, and the
  new spellings to listen for with `TAKES` = 1 before the full `TAKES` = 6.
- They copy `vo` to `voices/<voice>/<pkg>/vo` and the `out` files to `<pkg>/out`. An older `vo` is renamed `vo_v1` first.

If a word changes after this, the script, the scene cues and that chunk's recording must all change together.

## 5. Check the voice, then render
1. Run `status.py`, read `<pkg>/out/vo_report.txt`. MISSING WORDS, NOT RECORDED or a missing file: do not render; name the
   chunk to redo (`ONLY`, new `SEED`). STILL OFF: tell the user which chunk and let them decide.
2. Run `lab/review.py` again if anything changed. Scene timing now follows the real voice, so also run `look.py`.
3. Render in the background (it takes minutes): `<python> <pkg>/render_<pkg>.py`. This makes the 16:9 video;
   run it with `VERTICAL=1` as well only if the user asked for 9:16.
4. Check the file: `ffprobe` size, length and audio; frame 0 is the full first shot; a few frames across the video; the
   last line is not cut off.
5. Report the path, length, credits needed, and anything not checked. You cannot judge Khmer pronunciation: ask the user
   to watch it once with sound before posting.

C/C++ lessons (`prog_*`) also get the English PDF (CLAUDE.md, workflow step 4).
