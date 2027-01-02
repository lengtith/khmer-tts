---
name: css-portfolio
description: The "Build a Portfolio Website with HTML & CSS" video series in css/project_Demo/partN, one video per website section, all building towards the finished site in css/simple_project. Use whenever the user talks about the portfolio project, project_Demo, simple_project, part1 / part2 / part N, or a video on the Hero, About, Skills or Footer section, or asks to check, build, continue or render one of these parts.
---

# Portfolio website series (CSS project videos)

CLAUDE.md holds the rules and wins over this file. The `khmer-video` skill holds the order of work (script, scenes, review,
voice, render). This skill holds only what is special about this series.

## Where things are
- `css/simple_project/` = the FINISHED website, made by the user: `index.html`, `styles.css`, `images/`. Never change it
  without the user's OK.
- `css/project_Demo/partN/script.json` = the script of each video, written by the user.

## Start every part like this
1. Read `simple_project/index.html` and `styles.css` again: the user may have changed them.
2. Take fresh pictures and look at them (from `ad_motion/`, saved in the folder you name, outside `simple_project`):
   `../.venv/Scripts/python css/.claude/skills/css-portfolio/scripts/shots.py <out folder>`
   -> full page + each section at desktop, tablet and mobile size. It also prints the page title and section sizes.
   The Footer icons come from the internet (Font Awesome); offline they are missing.
3. Read that part's `script.json`, compare it with the real code, and tell the user what differs. Do not fix it silently.

## The parts
| Part | Video | State of the website at the end |
|---|---|---|
| 1 | Project setup (video done 2026-12-30, 5:11) | White "Welcome to My Portfolio" at the top left of a midnightblue page |
| 2 | Hero section (video rendered 2026-12-31, 7:36) | Name, text, button, round photo, blue tech background |
| 3 | Hero responsive, tablet + mobile (video rendered 2026-12-31, 4:16) | Below 1024px: photo on top, centred text below |
| 4 | About section, desktop (video rendered 2026-12-31, 6:51) | Photo, "About Me", 3 cards: Experience, Projects, Client |
| 5 | About responsive, tablet + mobile (video rendered 2026-12-31, 2:54) | Photo on top, centred text, 3 full-width cards stacked |
| 6 | Skills section (script corrected 2026-12-31, to approve) | "Technical Excellence", 3 cards: HTML, CSS, Javascript |
| then | Footer section | Name, 3 social icons, copyright |

The user said "one video per section" (2026-12-30). Parts 1 to 6 have scripts.
The part 2 script ends with "next video: Responsive Design" (tablet + mobile), and part 3 is that video; its outro promises the About Section. Part 4's outro says the video after it is Responsive About Section.

## Rules for the scenes
- Show only what has been built up to that moment. The finished website appears only as a preview (opening, next lesson).
- Finished-site previews use real pictures from `shots.py`, not a drawing of the site.
- Code on screen is the user's real code for that section, in the same order as the voice explains it. After new code,
  show its result in the browser.
- Same look as CSS lessons 11-16: motion style 1 `clean`, Maly `tutorial`, 16:9. Package to copy: `css/project_Demo/part1/`
  (`portfolio1_scenes.py`: `vscode`, `editor`, `browser` with a tab, `part` = the real site scrolled, `result` = page states, `files`, `key`).
  Its helpers come from lessons 1-16, so keep those.
- `partN/make_assets.py` takes the real browser pictures (finished site + the page after each step) into `assets/site/` (not in git).
- No background sound: voice only, no music and no whooshes (user 2026-12-31, part 3): `build_audio` in `part3/render_part3.py`.
- Newest package to copy for responsive parts: `part3/` (`make_assets.py` adds the CSS rules one by one; `resized` = browser window being
  dragged, `device` = tablet / phone, `media` + `editor` = the real @media code with folded rules and real line numbers).
- Newest package to copy for "build it step by step" parts: `part2/` (`css(...)` = the project's rules with real line numbers, `page(...)` =
  index.html as it grows, `live` = the browser after each step, `spot` = where an element is in the picture, `inline` = ring inside a line).
- Responsive lessons: copy `part5/` (`shot(view, state, w, h, y)` with y = 0 at the top of the section, `spot` cuts marks to the screen,
  `resized` = real window at every width, `media(..., hero=True)` = the @media block with its real line numbers).
- Newest desktop lesson: `part4/` (parts 2 + 3 helpers; `css(...)` with a number = lines scrolled away, `diagram` = boxes inside each other,
  `whole` = finished section under the end of the Hero, `put_emoji` = the real icons in the code; tests compare every CSS line and line number with the project).
- `project_Demo/fast.py` makes drawing about 2x faster with the same pixels (tested in `part2/test_part2.py`; `SLOW=1` turns it off).
  Use it in new parts: `fast.apply()` after `clean_theme.apply(R)` in `render_partN.py`.
- `look.py` of khmer-video does not work with a series folder; import `render_partN` and call `R.render_frame` instead.
- Voice files: `voices/maly1/css/project_demo/partN/vo`. The user's own screen recordings of the parts (`~/Downloads/part1.mp4`,
  `part2.mp4`) show the real order of the steps: look at them first.
- Screen text is English with only a few small Khmer lines; no emoji or "!" in the voice text.
- Edit `script.json` directly, no `_v1` copies. "Check the script" means the script only, no scenes.
- Output: `CSS/Portfolio/PartN/Portfolio_PartN_KH.mp4` (chosen by Claude for part 1; the user may rename it).

## Differences seen on 2026-12-30 (check again, they may be fixed)
- CSS file: project `styles.css`, part 1 script `style.css`.
- Image folder: project `images`, part 1 script `Image`.
- Page title: none in the project, `My Portfolio` in part 1.
- Skill cards all say 95%, but the bars are 95%, 90% and 85%. `make_assets.py` writes the bar's number in the picture only
  (the user's own recording also shows 95 / 90 / 85); the project file is not changed.
- Part 1 on screen follows the script: `style.css`, `Image`, `My Portfolio`.

- Part 2 script `screen` against the project: overlay 0.6 (project 0.5), name shadow 0.7 (project 0.4), photo border
  `rgb(0, 191, 255)` (project `rgba(56, 189, 248, 0.3)`). The voice says no numbers for these, so either works. The part 2 video shows
  the PROJECT's values, so parts 1-3 look the same. On screen: `style.css`, folder `Image` (as in part 1).
- `styles.css` has `linear-gradient(rgba(0, 0, 0, 0.5))` with ONE color: older browsers drop the whole background. The part 2 video shows two
  colors. Project file not changed (user told 2026-12-31).

- Part 4 (checked in a browser 2026-12-31): fixed with the user's OK: `.card:hover` background 0.1 added to the project, red background
  removed from `.about-img img` (script scene 11 + project). Still open: "About Me" is left-aligned at the end of part 4, but centred in the finished
  site (the Skills CSS changes `.section-title`); in scene 16 the card text is white on white until scene 17 (the video says so on screen).

## Spoken forms (part 2, new ones marked *)
`.btn` = ប៊ី ធី អិន*, `src` = អេស អរ ស៊ី*, `100vh` = មួយរយ វី អេច*, `h4` = អេចបួន, `img-profile` = Image-profile*,
`max-width` = ម៉ាក់ វីត, px = ភីកសែល, 1.6 = មួយក្បៀសប្រាំមួយ. The name on the site is Heng Rotha.
Part 3: the user wanted only Khmer word corrections, own sentences kept (2026-12-30). `@` is spoken អែត (user's spelling): `@media` = អែត Media. rem = អរអ៊ីអឹម (user, parts 2-4). File styles.css = ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស (user, part 3; parts 1-2 say ហ្វាល់ Style ដត CSS). Numbers, Width and Height were later changed to Khmer words too, like parts 4 and 5; its CSS file is `styles.css` (parts 1-2: `style.css`).

Linear Gradient = លីនៀរ Gradient (part 2; Claude's spelling, user has not confirmed it yet).
User's own spellings in part 2 (2026-12-30): Button = ប៊ូតុង, Profile = ប្រូហ្វាល់, HTML = អេចធីអឹមអិល (one word).
Part 4: File index.html = ហ្វាល់ Index ដោត អេច ធីអឹមអិល; about-img = About-image; Width = វីត, Height = ហៃ, Max Width = ម៉ាក់ វីត (user; Line Height stays English); -10px = ដក ដប់ ភីកសែល; numbers in Khmer words (the user asked to correct them after the first check).

Part 5: Min Width = មីន វីត.
Part 7 (script corrected 2026-12-31; Claude's spellings, user has not confirmed them yet): CDN = ស៊ីឌីអិន, cdnjs = ស៊ីឌីអិន ជេអេស, all.min.css = All ដោត Min ដោត ស៊ីអេសអេស.

When the user says "check and correct" a script: keep their meaning, order and `screen`; fix wrong or unclear Khmer, use the spellings above, write numbers and symbols as Khmer words (as in parts 4 and 5).

## After each part
Update the table and the "not decided" / "differences" notes here, so the next part starts from the right place.
